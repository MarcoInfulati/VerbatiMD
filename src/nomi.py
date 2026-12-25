"""nomi.py - propone e applica i nomi definitivi delle cartelle documento.

Formato del nome: cognome-anno-titolo-breve  (minuscolo, senza accenti, al massimo 40 caratteri)

Uso (con il Python dell'ambiente MinerU):
    python nomi.py proponi [cartella-lavoro]   -> scrive <cartella-lavoro>/nomi.csv con le proposte
    (si controlla e si corregge la colonna nome_proposto, anche con Excel)
    python nomi.py applica [cartella-lavoro]   -> rinomina cartelle e PDF, aggiorna index.md

Dati bibliografici: se il PDF ha un DOI in prima pagina o nei metadati, li chiede a Crossref
(api.crossref.org). Verso l'esterno esce SOLO il DOI. Senza DOI, i dati vengono dal testo convertito
e vanno completati a mano nell'elenco.
"""

import contextlib
import csv
import datetime
import os
import difflib
import json
import re
import subprocess
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

import pypdfium2 as pdfium

sys.path.insert(0, str(Path(__file__).resolve().parent))
import persona  # noqa: E402
from luoghi import LAVORO  # noqa: E402
PDF2MD = Path(__file__).with_name("pdf2md.py")
MAX_LEN = 40
SEGNO = "rinomina-da-finire.txt"   # in _raw: una rinomina cominciata e non finita
UA = "pdf2md-local/0.1"
# una parentesi fa parte del DOI se si chiude dentro di lui, come in «S0017-9310(02)00180-0»; quella che lo racchiude no
DOI_RE = re.compile(r"\b(10\.\d{4,9}/(?:[^\s\"<>\]\[(),;]|\([^\s\"<>\]\[(),;]*\))+)", re.I)

VUOTE = set("""a an the of on in for and to with by from at as or into onto via its their this that
under over between among toward towards using based""".split())
GENERICHE = set("""study studies approach new novel analysis investigation method methods characteristics
performance compare comparison determine determination effect effects experimental numerical review
evaluation assessment simulation modeling modelling system systems equipment device devices application
applications annual some""".split())
CAMPI = ["cartella", "doi", "primo_autore", "anno", "titolo", "nome_proposto", "note"]


def ascii_minuscolo(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def trova_doi(cartella: Path, pdf: Path) -> str | None:
    meta = pdfium.PdfDocument(str(pdf)).get_metadata_dict()
    for k in ("Subject", "Keywords", "Title"):
        m = DOI_RE.search(meta.get(k, "") or "")
        if m:
            return m.group(1).rstrip(".")
    middle = cartella / "_raw" / "mineru" / "middle_json.json"
    if middle.exists():
        j = json.loads(middle.read_text(encoding="utf-8"))
        for b in j["pages"][0]["blocks"]:  # solo la prima pagina, senza la bibliografia
            if b["type"] == "ref_text":
                continue
            s = json.dumps(b, ensure_ascii=False)
            s = s.replace("http://dx.doi.org/", "").replace("https://doi.org/", "")
            m = DOI_RE.search(s)
            if m:
                return m.group(1).rstrip(".")
    return None


def doi_nel_pdf(pdf: Path) -> tuple[str | None, str]:
    """Il DOI che il PDF porta da se', prima di ogni conversione: nei metadati, o nel testo della prima pagina.
    Restituisce anche quel testo, con cui chi chiama controlla che i dati di Crossref siano di questo documento:
    in prima pagina puo' stare anche il DOI di un altro lavoro."""
    doc = pdfium.PdfDocument(str(pdf))
    meta = doc.get_metadata_dict()
    try:
        testo = doc[0].get_textpage().get_text_range() if len(doc) else ""
    except Exception:  # noqa: BLE001 - una prima pagina che non si legge non ferma la ricerca nei metadati
        testo = ""
    for s in [meta.get(k, "") or "" for k in ("Subject", "Keywords", "Title")] + [testo]:
        m = DOI_RE.search(s.replace("http://dx.doi.org/", "").replace("https://doi.org/", ""))
        if m:
            return m.group(1).rstrip("."), testo
    return None, testo


def pagine_senza_testo(pdf: Path) -> tuple[int, int]:
    """Quante pagine del PDF non portano nessun carattere, e quante ne ha: in una scansione, nessuna ne porta."""
    doc = pdfium.PdfDocument(str(pdf))
    return sum(not doc[k].get_textpage().get_text_range().strip() for k in range(len(doc))), len(doc)


def titolo_nel_testo(titolo: str, testo: str) -> float:
    """Quanta parte delle parole del titolo, quelle di almeno quattro lettere, si ritrova nel testo: fra 0 e 1."""
    parole = [p for p in (ascii_minuscolo(x) for x in re.split(r"[\s\-/:,]+", titolo)) if len(p) >= 4]
    if not parole:
        return 0.0
    piatto = ascii_minuscolo(testo)
    return sum(p in piatto for p in parole) / len(parole)


def da_crossref(dati: dict) -> tuple[str, str, str, dict]:
    """Dai dati di Crossref: il cognome del primo autore, l'anno, il titolo, e la parte «crossref» della scheda."""
    autori = dati.get("author", [])
    cognome = autori[0].get("family", "") if autori else ""
    data = dati.get("published-print") or dati.get("published-online") or dati.get("issued") or {}
    anno = str((data.get("date-parts") or [[""]])[0][0])
    titolo = (dati.get("title") or [""])[0]
    return cognome, anno, titolo, {
        "autori": [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in autori],
        "titolo": titolo, "rivista": (dati.get("container-title") or [""])[0],
        "anno": anno, "volume": dati.get("volume", ""), "numero": dati.get("issue", ""),
        "pagine": dati.get("page", "") or dati.get("article-number", ""),
        "editore": dati.get("publisher", ""),
    }


def nome_da(cognome: str, anno: str, titolo: str) -> str:
    """Il nome cognome-anno-titolo-breve, nei MAX_LEN caratteri."""
    testa = f"{ascii_minuscolo(cognome) or 'autore'}-{anno or 'anno'}"
    return f"{testa}-{titolo_breve(titolo, MAX_LEN - len(testa) - 1)}"


def crossref(doi: str) -> dict | None:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["message"]
    except Exception as e:  # noqa: BLE001
        print(f"  Crossref non risponde per {doi}: {e}")
        return None


def titolo_breve(titolo: str, spazio: int) -> str:
    sigla = re.search(r"\(([A-Z]{2,})s?\)", titolo)
    t = re.sub(r"\([^)]*\)", " ", titolo)
    parole = [ascii_minuscolo(p) for p in re.split(r"[\s\-/:,]+", t)]
    utili = [p for p in parole if p and p not in VUOTE and p not in GENERICHE]
    scelte = utili[-2:]  # di solito il titolo finisce con l'oggetto dello studio
    if sigla:
        scelte = [utili[0], sigla.group(1).lower()] if utili else [sigla.group(1).lower()]
    nome = "-".join(scelte)
    while len(nome) > spazio and "-" in nome:
        nome = nome.rsplit("-", 1)[0]
    return nome[:spazio]


def proponi(lavoro: Path):
    righe = []
    for cartella in sorted(p for p in lavoro.iterdir() if p.is_dir()):
        pdfs = [p for p in cartella.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
        if not (cartella / "index.md").exists() or len(pdfs) != 1:
            continue
        if not (cartella / "testo.md").exists():
            continue  # un libro (un .md per sezione) non si rinomina da qui: lo decide la persona
        pdf = pdfs[0]
        print(f"- {cartella.name}")
        note = []
        doi = trova_doi(cartella, pdf)
        dati = crossref(doi) if doi else None
        scheda = {"nome_originale": pdf.name, "doi": doi}
        titolo_doc = (cartella / "index.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        altro_lavoro = False
        if dati:
            cognome, anno, titolo, parte = da_crossref(dati)
            somiglianza = difflib.SequenceMatcher(None, titolo.lower(), titolo_doc.lower()).ratio()
            if somiglianza < 0.8:
                altro_lavoro = True
                note.append(f"ATTENZIONE: il titolo di Crossref non coincide con quello del PDF ({somiglianza:.0%})")
            else:
                scheda["crossref"] = parte
            note.append("dati da Crossref")
        else:
            cognome, anno, titolo = "", "", titolo_doc
            note.append("nessun DOI: completare autore e anno" if not doi else "Crossref non disponibile")
        # da scheda.json pdf2md prende titolo, autori, DOI e nome d'arrivo di index.md, e editore.py il DOI.
        # Una scheda che c'e' non si riscrive: go.py l'ha scritta con il nome d'arrivo del PDF e senza il DOI
        # di un altro lavoro, e qui la cerca del DOI e Crossref possono dare meno, o il DOI che go.py ha
        # scartato. Una scheda che manca nasce, ma senza i dati di Crossref di un altro lavoro: nomi.csv li
        # mostra con la nota, perche' la persona decida il nome
        f_scheda = cartella / "_raw" / "scheda.json"
        if not f_scheda.exists():
            if altro_lavoro:
                scheda["doi"] = None
            (cartella / "_raw").mkdir(exist_ok=True)
            f_scheda.write_text(json.dumps(scheda, ensure_ascii=False, indent=1), encoding="utf-8")
        nome = nome_da(cognome, anno, titolo)
        righe.append({"cartella": cartella.name, "doi": doi or "", "primo_autore": cognome, "anno": anno,
                      "titolo": titolo, "nome_proposto": nome, "note": "; ".join(note)})

    nomi = [r["nome_proposto"] for r in righe]
    for r in righe:
        if nomi.count(r["nome_proposto"]) > 1:
            r["note"] += "; NOME DOPPIO: aggiungere -b"
    out = lavoro / "nomi.csv"
    conserva_nomi(out)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    print(f"Proposte scritte in {out}")


def cartella_della_riga(lavoro: Path, vecchio: str, n: str) -> Path | None:
    """La cartella da cui si lavora una riga di nomi.csv, o None. Quella vecchia, se c'e'; altrimenti quella
    nuova, ma solo se e' il frutto di questa rinomina: porta il segno di una rinomina a meta', oppure il suo
    PDF ha gia' il nome nuovo. Senza questo legame un refuso nella colonna cartella prenderebbe la cartella
    di un altro documento."""
    vecchia, nuova = lavoro / vecchio, lavoro / n
    if vecchia.exists():
        return vecchia
    if nuova.exists() and ((nuova / "_raw" / SEGNO).exists() or (nuova / f"{n}.pdf").is_file()):
        return nuova
    return None


def conserva_nomi(f: Path):
    """Un nomi.csv che c'e' gia' resta accanto, con la data e l'ora nel nome, prima che proponi lo riscriva: porta
    forse le correzioni della persona, che le proposte nuove cancellerebbero."""
    if f.exists():
        copia = f.with_name(f"{f.stem}-{datetime.datetime.now():%Y-%m-%d-%H%M%S}{f.suffix}")
        persona.riprova(f.replace, copia)
        print(f"AVVISO - nomi.csv c'era gia': resta in {copia.name}, con le correzioni che portava", flush=True)


def pdf_della_cartella(cartella: Path) -> list[Path]:
    """I PDF della cartella: solo file, non una cartella che si chiama .pdf. Una cartella documento ne ha uno
    solo, come vuole anche proponi: con due, quale sia l'articolo non lo dice l'ordine dei nomi."""
    return sorted(p for p in cartella.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")  # anche «.PDF»


def applica(lavoro: Path):
    if not (lavoro / "nomi.csv").exists():
        sys.exit("manca nomi.csv: si scrive con proponi")
    try:
        with open(lavoro / "nomi.csv", encoding="utf-8-sig", newline="") as f:
            lettore = csv.DictReader(f, delimiter=";")
            righe = list(lettore)
            colonne = lettore.fieldnames or []
    except UnicodeDecodeError:
        sys.exit("Da correggere in nomi.csv: il file non e' in UTF-8 (Excel: «Salva con nome», «CSV UTF-8»)")
    manca = [c for c in ("cartella", "nome_proposto") if c not in colonne]
    storte = [r.get("cartella") or "?" for r in righe if r.get("nome_proposto") is None or r.get("cartella") is None]
    if manca or storte:
        sys.exit("Da correggere in nomi.csv: " + (f"mancano le colonne {', '.join(manca)}" if manca else
                                                  f"righe senza tutte le colonne: {', '.join(storte[:5])}"))
    nomi = [r["nome_proposto"].strip() for r in righe]
    # su un disco che non distingue le maiuscole AMR.1 e amr.1 sono la stessa cartella
    cartelle = [r["cartella"].casefold() for r in righe]
    errori = []
    for r, n in zip(righe, nomi):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", n):
            errori.append(f"{r['cartella']}: nome non valido '{n}' (solo minuscole, cifre e trattini)")
        if len(n) > MAX_LEN:
            errori.append(f"{r['cartella']}: '{n}' supera {MAX_LEN} caratteri")
        if nomi.count(n) > 1:
            errori.append(f"{r['cartella']}: nome '{n}' usato due volte")
        # la colonna cartella nomina una cartella del lavoro, una sola volta: un percorso, «..» o una cella
        # vuota porterebbero fuori dal lavoro o sul lavoro stesso, e una cartella su due righe sarebbe
        # rinominata dalla prima e cercata invano dalla seconda, dopo una rinomina gia' fatta
        # su Windows uno spazio o un punto in coda nominano la stessa cartella senza: un nome cosi' e' un refuso
        if (r["cartella"] in ("", ".", "..") or Path(r["cartella"]).name != r["cartella"] or "\\" in r["cartella"]
                or r["cartella"] != r["cartella"].rstrip(" .")
                or ((lavoro / r["cartella"]).exists() and not (lavoro / r["cartella"]).is_dir())):
            errori.append(f"'{r['cartella']}': la colonna cartella vuole il nome di una cartella del lavoro")
            continue
        if cartelle.count(r["cartella"].casefold()) > 1:
            errori.append(f"{r['cartella']}: la cartella sta su due righe")
            continue
        if n.casefold() in cartelle and n.casefold() != r["cartella"].casefold():
            # il nome nuovo e' la colonna cartella di un'altra riga: dopo questa rinomina, quella riga lavorerebbe la
            # cartella di un altro documento
            errori.append(f"{r['cartella']}: il nome '{n}' e' la cartella di un'altra riga, e le rinomine si incrocerebbero")
            continue
        da = cartella_della_riga(lavoro, r["cartella"], n)
        if da is None:
            errori.append(f"{r['cartella']}: la cartella non c'e', e '{n}' non e' una sua rinomina")
        elif da == lavoro / r["cartella"] and n != r["cartella"] and (lavoro / n).exists() \
                and not os.path.samefile(da, lavoro / n):  # le sole maiuscole diverse: su Windows e' la stessa cartella
            errori.append(f"{r['cartella']}: esiste gia' una cartella '{n}'")
        elif len(pdf_della_cartella(da)) != 1:
            errori.append(f"{r['cartella']}: nella cartella ci sono {len(pdf_della_cartella(da))} PDF, e ne serve uno solo")
    if errori:
        print("Nessuna rinomina fatta. Da correggere in nomi.csv:\n  " + "\n  ".join(errori))
        sys.exit(1)

    a_meta = []
    for r, n in zip(righe, nomi):
        vecchia = cartella_della_riga(lavoro, r["cartella"], n)  # i controlli sopra dicono che c'e'
        pdf = pdf_della_cartella(vecchia)[0]  # i controlli sopra dicono che e' uno solo
        # il nome che la cartella ha sul disco: la colonna di nomi.csv puo' averla scritta con altre maiuscole
        nome_disco = next((x for x in os.listdir(vecchia.parent) if x.casefold() == vecchia.name.casefold()), vecchia.name)
        if pdf.name == f"{n}.pdf" and nome_disco == n and not (vecchia / "_raw" / SEGNO).exists():
            if vecchia.name.casefold() != r["cartella"].casefold():
                # la cartella della riga non c'e' piu', e quella con il nome nuovo e' a posto: la rinomina e' fatta, o la
                # colonna cartella ha un refuso e quella e' un altro documento; chi lancia lo deve poter vedere
                print(f"{r['cartella']}: la cartella non c'e' piu', e '{n}' ha gia' il suo nome: la riga risulta gia' fatta")
            continue  # gia' a posto: niente da rifare
        if not (vecchia / "testo.md").exists():
            print(f"{r['cartella']}: non e' un articolo (manca testo.md), non lo rinomino")
            continue
        # il segno dice che la rinomina e' cominciata e non e' finita: si toglie solo quando index.md e
        # testo.md sono rigenerati con il nome nuovo, e finche' c'e' il passo si rifa' al giro dopo
        try:
            (vecchia / "_raw").mkdir(exist_ok=True)
            (vecchia / "_raw" / SEGNO).write_text(f"rinomina in {n}: rigenerare index.md e testo.md\n", encoding="utf-8")
        except OSError as e:
            # senza il segno la rinomina non comincia: niente e' ancora cambiato
            a_meta.append(f"{r['cartella']} -> {n}: il segno della rinomina non si scrive, la riga non si lavora "
                          f"({type(e).__name__}: {e})")
            continue
        nuova = lavoro / n
        cartella_a_posto = nome_disco == n  # come testo: su Windows i due percorsi risultano uguali se cambiano le maiuscole
        try:
            # prima la cartella: un file aperto li' dentro da un altro programma la ferma, e allora niente ha ancora cambiato nome
            if not cartella_a_posto:
                persona.riprova(vecchia.rename, nuova)
                cartella_a_posto = True
            if pdf.name != f"{n}.pdf":
                persona.riprova((nuova / pdf.name).rename, nuova / f"{n}.pdf")
        except OSError as e:
            # la riga resta da finire, e il giro prosegue, perche' le rinomine a meta' delle righe prima vanno dette
            if not cartella_a_posto:
                with contextlib.suppress(OSError):  # se il segno resta, il giro dopo rifa' la riga lo stesso
                    (vecchia / "_raw" / SEGNO).unlink()
            che = "la cartella ha gia' il nome nuovo, il PDF no" if cartella_a_posto else "la rinomina non si fa, e niente e' cambiato"
            a_meta.append(f"{r['cartella']} -> {n}: {che} ({type(e).__name__}: {e}). Si finisce rilanciando nomi.py applica, "
                          f"quando nessun altro programma tiene aperta la cartella")
            continue
        # rigenera index.md e testo.md (riusa l'uscita di MinerU gia' presente)
        # -X utf8: con -I il figlio ignora PYTHONIOENCODING, e su Windows scriverebbe in cp1252 un percorso con «ł»
        esito = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(PDF2MD), str(nuova / f"{n}.pdf")])
        if esito.returncode != 0:
            a_meta.append(f"{r['cartella']} -> {n}: cartella e PDF rinominati, index.md e testo.md no. Si finisce "
                          f"rilanciando nomi.py applica, che rigenera e toglie il segno della rinomina")
            continue
        try:
            (nuova / "_raw" / SEGNO).unlink()
        except OSError as e:
            a_meta.append(f"{r['cartella']} -> {n}: rinominata e rigenerata, ma il segno della rinomina non si toglie "
                          f"({type(e).__name__}: {e}); il giro dopo la rifa'")
            continue
        print(f"{r['cartella']}  ->  {n}")
    if a_meta:
        print("RINOMINE A META':\n  " + "\n  ".join(a_meta))
        sys.exit(1)


if __name__ == "__main__":
    # un nome con «ł» stampato su un tubo, su Windows, in cp1252 fermerebbe il giro a meta'
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    azione = sys.argv[1] if len(sys.argv) > 1 else ""
    cartella = Path(sys.argv[2]) if len(sys.argv) > 2 else LAVORO
    if azione == "proponi":
        proponi(cartella)
    elif azione == "applica":
        applica(cartella)
    else:
        print(__doc__)

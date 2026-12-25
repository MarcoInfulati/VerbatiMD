"""Lettura E: il testo dell'editore (XML o sorgente LaTeX), quando si puo' avere.

Uso:
  python editore.py cerca   <pdf> [--archivi-aperti]   cerca e scarica il testo dell'editore in _raw/editore/
  python editore.py confronta <pdf>    confronta il .md con il testo dell'editore -> _raw/editore/confronto.md

Fonti, in quest'ordine (si ferma alla prima che risponde):
  1. Elsevier (chiave nel file che luoghi.py indica, mai copiata altrove)
  2. Europe PMC (articoli ad accesso aperto con testo completo in XML), solo con --archivi-aperti
  3. arXiv (sorgente LaTeX; si cerca per DOI e per titolo), solo con --archivi-aperti
  4. i collegamenti al testo completo in XML dichiarati dall'editore su Crossref

Europe PMC e arXiv non sono l'editore: chiederglielo fa uscire dalla macchina il DOI, e ad arXiv
anche le prime parole del titolo. Con le impostazioni di partenza escono soltanto il DOI verso Crossref
e la richiesta del testo all'editore (METODO X2), e i due archivi si interrogano solo se chi lancia lo
chiede con --archivi-aperti; ricerca.txt dice che sono rimasti spenti.

Si parte dal DOI scritto in _raw/scheda.json (lo trova nomi.py). Nessuna email viene mandata.
Il testo scaricato e' un dato: non si esegue nulla di quello che contiene.
"""
import argparse
import difflib
import gzip
import io
import json
import re
import sys
import tarfile
import zlib
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scritture  # noqa: E402, F401 - riscrive anche un file che un altro processo tiene per un istante
from luoghi import CHIAVE_ELSEVIER  # noqa: E402
AGENTE = "pdf2md-verifica/1.0 (uso personale di ricerca)"


def scarica(url: str, intestazioni: dict | None = None, limite: int = 60_000_000) -> tuple[int, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE, **(intestazioni or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read(limite), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""
    except Exception as e:  # rete assente, nome sconosciuto ...
        return 0, str(e).encode(), ""


def norm_titolo(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).lower()
    return " ".join(re.findall(r"[a-z0-9]+", s))


# ---------------------------------------------------------------- le fonti

def da_elsevier(doi: str):
    if not CHIAVE_ELSEVIER.exists():
        return None, "manca la chiave Elsevier"
    chiave = CHIAVE_ELSEVIER.read_text(encoding="utf-8").strip()
    st, dati, _ = scarica(f"https://api.elsevier.com/content/article/doi/{urllib.parse.quote(doi)}?httpAccept=text/xml",
                          {"X-ELS-APIKey": chiave})
    if st == 200 and b"<" in dati[:200]:
        return ("elsevier.xml", dati), "ok"
    return None, f"Elsevier ha risposto {st}"


def da_europepmc(doi: str):
    q = urllib.parse.quote(f'DOI:"{doi}"')
    st, dati, _ = scarica(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&resultType=lite")
    if st != 200:
        return None, f"Europe PMC ha risposto {st}"
    ris = json.loads(dati).get("resultList", {}).get("result", [])
    pmc = next((r.get("pmcid") for r in ris if r.get("pmcid") and r.get("isOpenAccess") == "Y"), None)
    if not pmc:
        return None, "non c'e' in Europe PMC ad accesso aperto"
    st, dati, _ = scarica(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML")
    if st == 200 and dati:
        return ("europepmc.xml", dati), "ok"
    return None, f"Europe PMC testo completo: {st}"


def da_arxiv(doi: str, titolo: str):
    cerche = [f'doi:"{doi}"'] if doi else []
    if titolo:
        parole = re.findall(r"[A-Za-z0-9]+", titolo)[:12]
        cerche.append('ti:"' + " ".join(parole) + '"')
    for c in cerche:
        st, dati, _ = scarica("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": c, "max_results": "5"}))
        if st != 200:
            continue
        ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
        for e in ET.fromstring(dati).findall("a:entry", ns):
            t = e.findtext("a:title", "", ns)
            d = e.findtext("x:doi", "", ns)
            if (doi and d.lower() == doi.lower()) or (titolo and norm_titolo(t) == norm_titolo(titolo)):
                ident = e.findtext("a:id", "", ns).rsplit("/abs/", 1)[-1]
                st, src, _ = scarica(f"https://arxiv.org/e-print/{ident}")
                if st == 200 and src:
                    return (f"arxiv-{ident.replace('/', '_')}.src", src), "ok"
    return None, "non trovato su arXiv"


def da_crossref(doi: str):
    st, dati, _ = scarica(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}")
    if st != 200:
        return None, f"Crossref ha risposto {st}"
    link = json.loads(dati).get("message", {}).get("link", [])
    for l in link:
        if "xml" in (l.get("content-type") or "") and "elsevier.com" not in l.get("URL", ""):
            st, x, tipo = scarica(l["URL"], {"Accept": l.get("content-type")})
            if st == 200 and x.lstrip()[:1] == b"<" and b"<html" not in x[:500].lower():
                return ("crossref.xml", x), "ok"
    return None, "nessun testo in XML tra i collegamenti di Crossref"


# ---------------------------------------------------------------- dal formato dell'editore ai paragrafi

# le formule a parte (JATS disp-formula, Elsevier ce:display): il .md le porta in un blocco $$ suo, fuori dal paragrafo
FORMULE_A_PARTE = {"disp-formula", "display"}


# una formula in linea: JATS inline-formula, con MathML (math) o LaTeX (tex-math), anche come alternative
FORMULE_IN_LINEA = {"inline-formula", "math", "tex-math"}
# i nodi che sono blocchi di testo: dentro una didascalia il titolo e il paragrafo non si incollano
BLOCCHI = {"p", "para", "simple-para", "title", "section-title", "label", "caption"}


def formula_compatta(s: str) -> str:
    """Una formula in linea come una parola sola: le sue lettere e cifre, senza i comandi LaTeX e senza spazi. Cosi' la
    stessa formula, scritta in LaTeX nel .md e in MathML dall'editore, da' la stessa parola: «\\frac{Q}{A}» e
    <mfrac><mi>Q</mi><mi>A</mi></mfrac> danno tutte e due «QA»."""
    s = re.sub(r"\\[a-zA-Z]+", "", unicodedata.normalize("NFKC", s))
    return " " + "".join(re.findall(r"[^\W_]+", s)) + " "


def testo_formula(e) -> str:
    """Il testo di una formula in linea, da una sola delle sue forme: MathML se c'e', altrimenti LaTeX."""
    if locale(e.tag) == "inline-formula":
        for nome in ("math", "tex-math"):
            forma = next((x for x in e.iter() if locale(x.tag) == nome), None)
            if forma is not None:
                return "".join(forma.itertext())
    return "".join(e.itertext())


def testo_nodo(n) -> str:
    """Il testo di un nodo, senza le formule a parte che sta dentro: il testo che le segue resta. Una formula in linea
    conta come una parola sola (formula_compatta), e due blocchi di testo dentro il nodo restano separati."""
    parti: list[str] = []

    def giro(e):
        nome = locale(e.tag)
        if nome in FORMULE_A_PARTE:
            return
        if nome in FORMULE_IN_LINEA:
            parti.append(formula_compatta(testo_formula(e)))
            return
        parti.append(e.text or "")
        for f in e:
            giro(f)
            if locale(f.tag) in BLOCCHI:
                parti.append(" ")
            parti.append(f.tail or "")
    giro(n)
    return re.sub(r"\s+", " ", "".join(parti)).strip()


def locale(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


# le figure e le tabelle, la cui etichetta (JATS label, Elsevier ce:label) sta accanto alla didascalia
CON_ETICHETTA = {"fig", "table-wrap", "figure", "table"}


def paragrafi_xml(dati: bytes) -> list[str]:
    radice = ET.fromstring(dati)
    # la bibliografia (porta anche lei degli article-title, quelli degli articoli citati), gli articoli annessi di JATS
    # (una lettera di decisione, un rapporto dei revisori, una risposta) e le formule a parte
    salta = {"ref-list", "bibliography", "references", "bib-reference", "sub-article", "response"} | FORMULE_A_PARTE
    # il testo dell'articolo: titolo, riassunto, corpo, e dal dorso i ringraziamenti, le appendici e le note,
    # che il .md porta anche loro (JATS: ack, app-group, fn-group, notes, glossary, e le didascalie di
    # floats-group; Elsevier: acknowledgment, appendices, e le didascalie di ce:floats)
    testo_articolo = {"body", "abstract", "article-title", "ack", "app-group", "fn-group", "notes", "glossary",
                      "acknowledgment", "appendices", "floats-group", "floats"}

    def raccogli(n, nel_dorso: bool = False) -> list:
        # non i dati di autori e rivista: si scende nell'albero saltando interi i rami della bibliografia. Le
        # didascalie stanno anche in floats-group; nel dorso ci sono anche sezioni libere (JATS back/sec: la
        # disponibilita' dei dati, i contributi degli autori, i conflitti d'interesse), che il .md porta
        nome = locale(n.tag)
        if nome in salta:
            return []
        if nome in testo_articolo or (nel_dorso and nome == "sec"):
            return [n]
        return [x for f in n for x in raccogli(f, nome == "back")]
    corpo = raccogli(radice)
    if not corpo:
        # senza corpo, riassunto ne' titolo la risposta porta solo i dati di autori e rivista: non e' il testo
        # dell'editore, e la ricerca passa alla fonte dopo
        raise ValueError("la risposta non porta il testo dell'articolo, solo i dati di autori e rivista")
    radice = ET.Element("x")
    radice.extend(corpo)
    out = []

    def giro(n):
        nome = locale(n.tag)
        if nome in salta:
            return
        if nome in CON_ETICHETTA:
            # la didascalia di una figura o di una tabella con la sua etichetta («Fig. 1»), come pdf2md la scrive
            figli = list(n)
            etichetta = " ".join(testo_nodo(f) for f in figli if locale(f.tag) == "label")
            for f in figli:
                if locale(f.tag) == "caption":
                    t = (etichetta + " " + testo_nodo(f)).strip()
                    if t:
                        out.append(t)
                elif locale(f.tag) != "label":
                    giro(f)
            return
        if nome in ("p", "para", "simple-para", "title", "section-title", "caption", "article-title"):
            t = testo_nodo(n)
            if t:
                out.append(t)
            return
        for f in n:
            giro(f)
    giro(radice)
    return out


def paragrafi_latex(dati: bytes) -> list[str]:
    """Il sorgente arXiv: un .tex solo (gzip) o un archivio tar. Si leggono solo i .tex, come testo."""
    try:
        dati = gzip.decompress(dati)
    except (OSError, EOFError, zlib.error):
        # non e' gzip, o e' un gzip troncato: si prova come tar, e poi come testo
        pass
    file_tex: dict[str, str] = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(dati)) as t:
            for m in t.getmembers():
                if m.isfile() and m.name.lower().endswith(".tex"):
                    file_tex[m.name] = t.extractfile(m).read().decode("utf-8", "replace")
    except (tarfile.TarError, EOFError, zlib.error):
        testo = dati.decode("utf-8", "replace")
        # una risposta che non e' un sorgente LaTeX (un PDF, una pagina d'errore) non e' il testo dell'articolo
        if "\\begin{" not in testo and "\\section" not in testo:
            raise ValueError("la risposta non e' un sorgente LaTeX")
        file_tex["principale.tex"] = testo
    senza_commenti = {k: re.sub(r"(?<!\\)%.*", "", v) for k, v in file_tex.items()}
    principale = next((v for v in senza_commenti.values() if "\\begin{document}" in v), "\n".join(senza_commenti.values()))

    def cerca_file(nome: str) -> str | None:
        nome = nome.strip()
        for k, v in senza_commenti.items():
            base = k.rsplit("/", 1)[-1]
            if k in (nome, nome + ".tex") or base in (nome, nome + ".tex", nome.rsplit("/", 1)[-1] + ".tex"):
                return v
        return None

    def includi(testo: str, profondita: int = 0) -> str:
        if profondita > 5:
            return testo
        return re.sub(r"\\(?:input|include)\{([^}]+)\}",
                      lambda m: includi(cerca_file(m.group(1)) or "", profondita + 1), testo)
    corpo = includi(principale.split("\\begin{document}", 1)[-1].split("\\end{document}", 1)[0])
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", corpo) if p.strip()]


# ---------------------------------------------------------------- confronto

def parole(s: str, md: bool = False) -> list[str]:
    """Le parole di un paragrafo: lettere e cifre, in minuscolo. Nel .md una formula in linea, fra due «$», e' una
    parola sola, come formula_compatta la fa dal testo dell'editore; il «$» scritto «\\$» e' un dollaro, non una formula."""
    if md:
        s = re.sub(r"(?<!\\)\$([^$]+?)(?<!\\)\$", lambda m: formula_compatta(m.group(1)), s)
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\\[a-zA-Z]+", " ", s)       # comandi LaTeX
    s = re.sub(r"[\-‐‑–](\s*\n\s*)?", "", s)  # trattini spezzati
    return re.findall(r"[^\W_]+", s.lower())


def paragrafi_md(md: str) -> list[tuple[int, str]]:
    out = []
    for i, b in enumerate(re.split(r"\n\s*\n", md)):
        b = b.strip()
        if not b or b.startswith(("$$", "|", "![", "[", "<!--", "#")):
            continue
        out.append((i, b))
    return out


def confronta(md: str, ed: list[str]) -> tuple[list[dict], dict]:
    ed_parole = [parole(p) for p in ed]
    indice: dict[tuple, set] = {}
    for j, w in enumerate(ed_parole):
        for k in range(len(w) - 2):
            indice.setdefault(tuple(w[k:k + 3]), set()).add(j)
    righe, conta = [], {"paragrafi": 0, "uguali": 0, "diversi": 0, "senza riscontro": 0, "dell'editore senza riscontro": 0}
    # le parole del .md a tre a tre, per vedere nell'altro verso un paragrafo dell'editore che il .md non porta
    # tutti i blocchi del .md, anche i titoli e le didascalie che il confronto per paragrafi salta: un titolo
    # dell'editore che il .md porta come titolo non e' un paragrafo perso
    tutte_md = [parole(b.strip().lstrip("#"), md=True) for b in re.split(r"\n\s*\n", md) if b.strip()]
    tri_md = {tuple(w_[k:k + 3]) for w_ in tutte_md for k in range(len(w_) - 2)}

    parole_par = [parole(p, md=True) for _, p in paragrafi_md(md)]

    presi = set()   # i paragrafi dell'editore che un paragrafo del .md ha preso per il confronto
    for pos, (i, p) in enumerate(paragrafi_md(md)):
        w = parole(p, md=True)
        # il paragrafo prima e quello dopo nel .md: dove sta il resto di un paragrafo dell'editore che il .md divide
        prima_md = parole_par[pos - 1] if pos > 0 else []
        dopo_md = parole_par[pos + 1] if pos + 1 < len(parole_par) else []
        if len(w) < 6:
            continue
        conta["paragrafi"] += 1
        voti: dict[int, int] = {}
        for k in range(len(w) - 2):
            for j in indice.get(tuple(w[k:k + 3]), ()):
                voti[j] = voti.get(j, 0) + 1
        if not voti or max(voti.values()) < max(2, (len(w) - 2) // 4):
            conta["senza riscontro"] += 1
            righe.append({"blocco": i, "esito": "senza riscontro", "md": p[:200]})
            continue
        # il paragrafo dell'editore puo' essere piu' lungo, o diviso in due o tre: si confronta con il piu' votato e con
        # le sue unioni al paragrafo prima e a quello dopo, e vale il confronto che lascia meno differenze
        j = max(voti, key=voti.get)
        diff, scelti = None, (j, j + 1)
        for da, a_ in ((j, j + 1), (j - 1, j + 1), (j, j + 2), (j - 1, j + 2)):
            if da < 0 or a_ > len(ed_parole):
                continue
            rif = [x for q in range(da, a_) for x in ed_parole[q]]
            sm = difflib.SequenceMatcher(None, rif, w, autojunk=False)
            op0 = sm.get_opcodes()
            d_ = [(op, " ".join(rif[a:b]), " ".join(w[c:d])) for op, a, b, c, d in op0 if op != "equal"]
            # quello che manca all'inizio o alla fine non conta solo se e' la coda del paragrafo prima o la testa di
            # quello dopo: il .md divide il testo diversamente dall'editore. Altrimenti e' testo perso
            if d_ and op0[0][0] == "delete":
                tolte = rif[op0[0][1]:op0[0][2]]
                if prima_md[-len(tolte):] == tolte:
                    d_ = d_[1:]
            if d_ and op0[-1][0] == "delete":
                tolte = rif[op0[-1][1]:op0[-1][2]]
                if dopo_md[:len(tolte)] == tolte:
                    d_ = d_[:-1]
            if diff is None or len(d_) < len(diff):
                diff, scelti = d_, (da, a_)
        presi |= set(range(*scelti))
        if diff:
            conta["diversi"] += 1
            righe.append({"blocco": i, "esito": "diverso", "md": p[:200], "differenze": diff[:20]})
        else:
            conta["uguali"] += 1
    # e nell'altro verso: un paragrafo dell'editore che nessun paragrafo del .md ha preso, e che il .md non porta
    for j, w in enumerate(ed_parole):
        tri = [tuple(w[k:k + 3]) for k in range(len(w) - 2)]
        if j not in presi and len(w) >= 6 and sum(t in tri_md for t in tri) * 2 < len(tri):
            conta["dell'editore senza riscontro"] += 1
            righe.append({"blocco": f"dell'editore {j + 1}", "esito": "dell'editore senza riscontro nel .md",
                          "md": ed[j][:200]})
    return righe, conta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("azione", choices=["cerca", "confronta"])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--archivi-aperti", action="store_true",
                    help="interroga anche Europe PMC e arXiv, che non sono l'editore: dalla macchina escono il DOI "
                         "e, verso arXiv, le prime parole del titolo")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    cart = a.pdf.resolve().parent
    raw = cart / "_raw"
    dove = raw / "editore"
    scheda = json.loads((raw / "scheda.json").read_text(encoding="utf-8-sig")) if (raw / "scheda.json").exists() else {}
    doi = scheda.get("doi") or ""
    titolo = (scheda.get("crossref") or {}).get("titolo") or ""

    if a.azione == "cerca":
        if not doi and not titolo:
            sys.exit("nessun DOI e nessun titolo in _raw/scheda.json")
        prove = []
        for nome, f in (("Elsevier", lambda: da_elsevier(doi) if doi.startswith("10.1016/") else (None, "non e' Elsevier")),
                        ("Europe PMC", lambda: (None, "spenta: non e' l'editore, si accende con --archivi-aperti")
                            if not a.archivi_aperti else da_europepmc(doi) if doi else (None, "manca il DOI")),
                        ("arXiv", lambda: (None, "spenta: non e' l'editore, si accende con --archivi-aperti")
                            if not a.archivi_aperti else da_arxiv(doi, titolo)),
                        ("Crossref", lambda: da_crossref(doi) if doi else (None, "manca il DOI"))):
            try:
                ris, msg = f()
            except (ValueError, ET.ParseError, KeyError, TypeError, AttributeError) as e:
                # un portale di accesso, un proxy, una pagina d'errore al posto dei dati: quella fonte non si legge, e
                # ricerca.txt lo dice
                ris, msg = None, f"la risposta non si legge ({type(e).__name__})"
            prove.append(f"{nome}: {msg}")
            print(f"{nome}: {msg}", flush=True)
            if ris:
                dove.mkdir(parents=True, exist_ok=True)
                (dove / ris[0]).write_bytes(ris[1])
                try:
                    par = paragrafi_latex(ris[1]) if ris[0].endswith(".src") else paragrafi_xml(ris[1])
                except (ET.ParseError, ValueError) as e:
                    # un testo che non si legge non ferma la ricerca: ricerca.txt dice comunque che cosa e' stato chiesto
                    prove.append(f"{nome}: il testo scaricato non si legge ({e}); salvato in {ris[0]}")
                    print(f"  il testo scaricato non si legge: {e}", flush=True)
                    continue
                (dove / "paragrafi.json").write_text(json.dumps({"fonte": nome, "file": ris[0], "paragrafi": par},
                                                                ensure_ascii=False, indent=0), encoding="utf-8")
                print(f"  {len(par)} paragrafi salvati in {dove}")
                break
        dove.mkdir(parents=True, exist_ok=True)
        (dove / "ricerca.txt").write_text("\n".join(prove) + "\n", encoding="utf-8")
        return

    f = dove / "paragrafi.json"
    if not f.exists():
        sys.exit("manca il testo dell'editore: prima 'cerca'")
    ed = json.loads(f.read_text(encoding="utf-8"))
    md_file = cart / json.loads((raw / "mappa.json").read_text(encoding="utf-8"))["file"]
    righe, conta = confronta(md_file.read_text(encoding="utf-8"), ed["paragrafi"])
    senza_md = conta["dell'editore senza riscontro"]  # fuori dalla f-string: lo stesso apice dentro vuole Python 3.12
    out = [f"# Confronto con il testo dell'editore ({ed['fonte']})", "",
           f"Paragrafi del .md confrontati: {conta['paragrafi']} — uguali: {conta['uguali']}, "
           f"con differenze: {conta['diversi']}, senza riscontro: {conta['senza riscontro']}; paragrafi dell'editore "
           f"che il .md non porta: {senza_md}.", "",
           "Si confrontano le parole (lettere e cifre), non la punteggiatura; una formula in linea conta come una "
           "parola sola, fatta delle sue lettere e cifre.", ""]
    for r in righe:
        out += [f"## blocco {r['blocco']} — {r['esito']}", "", f"> {r['md']}", ""]
        for op, e, m in r.get("differenze", []):
            out.append(f"- editore: «{e}» — .md: «{m}»")
        out.append("")
    (dove / "confronto.md").write_text("\n".join(out), encoding="utf-8")
    print(f"uguali {conta['uguali']}, diversi {conta['diversi']}, senza riscontro {conta['senza riscontro']}"
          f" -> {dove / 'confronto.md'}")


if __name__ == "__main__":
    main()

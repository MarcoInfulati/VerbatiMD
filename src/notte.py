"""notte.py - lavoro non presidiato: conversione, seconda lettura e verifica di tutto quello che c'e' da fare.

Uso (con il Python dell'ambiente MinerU), per esempio da un'attivita' pianificata di Windows:
    <python di MinerU> -I src/notte.py [<lavoro>] [--solo <cartella>]
    (--solo lavora una cartella sola: i PDF sciolti si mettono comunque nella loro cartella)

Per ogni documento nella cartella di lavoro:
  0. un PDF lasciato sciolto nella cartella di lavoro viene messo in una cartella con il suo nome
     (la rinomina cognome-anno-titolo resta da fare con nomi.py, che chiede conferma);
  1. lettura principale B (MinerU standard) e .md          -> pdf2md.py
  2. seconda lettura C (MinerU basic, solo ottica)        -> lettura_c.py
  3. verifica (A, B, C), rapporto, registro, campione     -> verifica.py
Per i libri si lavorano i capitoli gia' convertiti (_raw/capitoli.json) e quelli messi in coda in
_raw/capitoli-coda.json, nella forma {"02-conduction": "83-140", ...}. Se la coda non c'e', la si
scrive dall'indice (segnalibri) del PDF: una sezione per ogni voce di primo livello, comprese
copertina, prefazione, indice e indice analitico (capitoli_da_indice).

Regole:
  - un passo alla volta, mai due modelli insieme sulla scheda grafica;
  - una lettura gia' fatta non si rifa' (MinerU non riparte se la sua uscita c'e' gia'): se la notte si
    interrompe, la volta dopo si riparte da dove si era. La verifica invece gira ogni notte, perche'
    legge anche le risposte della persona e le regole nuove, e costa poco;
  - un documento che fallisce non ferma gli altri, nemmeno se e' rotta la sua cartella (un capitoli.json
    illeggibile, uno stato della verifica rotto): l'errore va nel riepilogo;
  - tutto in locale, con il blocco della rete per i modelli (HF_HUB_OFFLINE=1).
Alla fine scrive il riepilogo della notte in <cartella di lavoro>/notte-<data>-<ora>.md: uno per giro,
cosi' un secondo giro dello stesso giorno, anche con --solo, non cancella gli errori del primo. --solo
con un nome che non e' una cartella del lavoro lo dice nel riepilogo, ed esce con 1.
"""

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

QUI = Path(__file__).resolve().parent
PYTHON = sys.executable
sys.path.insert(0, str(QUI))
import persona  # noqa: E402
from luoghi import AMBIENTE_MINERU as AMBIENTE, LAVORO  # noqa: E402


def lancia(script: str, *argomenti: str, registro) -> tuple[bool, str]:
    """Lancia un programma vicino a questo, con l'ambiente giusto. Restituisce (riuscito, ultime righe)."""
    riuscito, uscita = esegui(script, *argomenti, registro=registro)
    ultime = [x for x in uscita.strip().splitlines() if x.strip()][-3:]
    return riuscito, " / ".join(ultime)


def esegui(script: str, *argomenti: str, registro) -> tuple[bool, str]:
    """Come lancia, ma restituisce (riuscito, uscita intera): go.py legge nell'uscita i conti di un passo."""
    # l'ambiente di VerbatiMD vince su quello di chi lancia: una cartella di MinerU, la rete o la
    # telemetria accese da un'altra installazione non devono arrivare a MinerU (METODO X2)
    env = dict(os.environ, **AMBIENTE)
    # -X utf8: con -I il figlio ignora PYTHONIOENCODING, e su Windows scriverebbe in cp1252 un percorso con «ł»
    cmd = [PYTHON, "-I", "-B", "-X", "utf8", str(QUI / script), *argomenti]
    t0 = time.time()
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    durata = time.time() - t0
    uscita = (r.stdout or "") + (r.stderr or "")
    registro.write(f"\n$ {' '.join(cmd)}\n(durata {durata:.0f} s, codice {r.returncode})\n{uscita[-4000:]}\n")
    registro.flush()
    return r.returncode == 0, uscita


def documenti(lavoro: Path, solo: str | None = None) -> list[tuple[Path, str | None, str | None]]:
    """(pdf, nome del capitolo, pagine) per ogni cosa da lavorare (solo: una cartella sola)."""
    out = []
    for cartella in sorted(p for p in lavoro.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))
                           and (solo is None or p.name == solo)):
        try:
            out += documenti_di(cartella)
        except Exception as e:  # noqa: BLE001 - una cartella rotta non ferma le altre
            NON_LETTE.append(f"{cartella.name}: la cartella non si legge ({type(e).__name__}: {e})")
    return out


def elenco_delle_sezioni(f: Path) -> dict:
    """capitoli.json o capitoli-coda.json: un oggetto JSON, o vuoto se il file manca. Un file che non si legge, o che
    non e' un oggetto (un elenco di coppie si leggerebbe lo stesso, in silenzio), ferma la cartella, e l'errore nomina
    il file."""
    if not f.exists():
        return {}
    try:
        dati = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"_raw/{f.name} non si legge ({type(e).__name__}: {e})") from None
    if not isinstance(dati, dict):
        raise ValueError(f"_raw/{f.name} non e' un elenco di sezioni (un oggetto JSON)")
    return dati


def documenti_di(cartella: Path) -> list[tuple[Path, str | None, str | None]]:
    """(pdf, nome del capitolo, pagine) per le cose da lavorare di una cartella documento."""
    out = []
    pdfs = [p for p in cartella.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]  # anche «.PDF», su ogni macchina
    if len(pdfs) != 1:
        # un PDF duplicato o tolto: la cartella non si lavora piu', e il riepilogo lo deve dire
        raise ValueError(f"nella cartella ci sono {len(pdfs)} PDF, e ne serve uno solo")
    pdf = pdfs[0]
    if (cartella / "testo.md").exists():
        # un articolo ha testo.md, e si lavora intero: un capitoli.json o una coda rimasti, anche rotti, non contano
        return [(pdf, None, None)]
    raw = cartella / "_raw"
    capitoli, coda = elenco_delle_sezioni(raw / "capitoli.json"), elenco_delle_sezioni(raw / "capitoli-coda.json")
    if not all(isinstance(c, dict) and "pagine" in c for c in capitoli.values()):
        raise ValueError("_raw/capitoli.json: ogni sezione vuole un oggetto con le sue pagine, {\"pagine\": \"1-9\"}")
    # e' un libro solo se ha capitoli veri: un .md per capitolo, oppure una coda di capitoli da fare
    capitoli = {n: c for n, c in capitoli.items() if (cartella / f"{n}.md").exists()}
    if not coda and pagine_pdf(pdf) > PAGINE_MAX_ARTICOLO:
        # libro: le sezioni si prendono dall'indice del PDF
        # una sezione gia' convertita si riconosce anche dalle pagine: con un altro nome sarebbe rifatta da capo
        pagine_fatte = {c.get("pagine") for c in capitoli.values() if isinstance(c, dict)}
        coda = {n: p for n, p in capitoli_da_indice(pdf).items() if n not in capitoli and p not in pagine_fatte}
        if coda:
            raw.mkdir(exist_ok=True)
            (raw / "capitoli-coda.json").write_text(json.dumps(coda, ensure_ascii=False, indent=1),
                                                     encoding="utf-8")
            DIVISI.append(f"{cartella.name}: {len(coda)} sezioni prese dall'indice del PDF "
                          f"(elenco in `_raw/capitoli-coda.json`, si può correggere a mano)")
    if capitoli or coda:
        tutti = {n: c["pagine"] for n, c in capitoli.items()}
        tutti.update(coda)
        out += [(pdf, n, pg) for n, pg in sorted(tutti.items())]
    elif pagine_pdf(pdf) <= PAGINE_MAX_ARTICOLO:
        out.append((pdf, None, None))
    else:
        # un PDF lungo senza indice: la divisione in capitoli la decide una persona
        out.append((pdf, "?", None))
    return out


PAGINE_MAX_ARTICOLO = 80
DIVISI: list[str] = []   # libri divisi in sezioni stanotte, per il riepilogo
NON_LETTE: list[str] = []   # cartelle che non si leggono, per il riepilogo
PAROLE_VUOTE = set("""a an the of on in for and to with by from at as or into via its between among over
under il lo la i gli le di
del della dei delle e ed per con su tra fra un una uno al alla agli ai""".split())


def pagine_pdf(pdf: Path) -> int:
    import pypdfium2 as pdfium
    return len(pdfium.PdfDocument(str(pdf)))


def breve(titolo: str, spazio: int = 34) -> str:
    """Il titolo di una sezione in minuscolo, senza accenti, con al massimo 3 parole utili."""
    import unicodedata
    t = re.sub(r"[‐‑‒–—]", "-", titolo)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    parole = [p for p in re.split(r"[^a-z0-9\-]+", t) if p and p not in PAROLE_VUOTE]
    nome = "-".join(parole[:3]) or "sezione"
    while len(nome) > spazio and "-" in nome:
        nome = nome.rsplit("-", 1)[0]
    return nome[:spazio]


CAPITOLO = re.compile(r"(?:chapter|capitolo|chapitre|kapitel|cap\.)\s*(\d+)\s*[:.\-–]?\s*(.*)", re.I)
APPENDICE = re.compile(r"(?:appendix|appendice|anhang|annexe)\s*([A-Z]|\d+)\b\s*[:.\-–]?\s*(.*)", re.I)
PARTE = re.compile(r"(?:part|parte|partie|teil)\b", re.I)


def capitoli_da_indice(pdf: Path) -> dict[str, str]:
    """Le sezioni di un libro secondo l'indice (segnalibri) del PDF: una per ogni voce di primo livello,
    dalla sua pagina fino alla pagina prima della voce seguente. Nomi: "NN-titolo" per i capitoli,
    "app-X-titolo" per le appendici, "00-titolo" per le parti prima dei capitoli (copertina, prefazione,
    indice, simboli: ognuna a se'), "99-titolo" per quelle dopo (indice analitico...).
    Se le voci di primo livello sono "Parti", i capitoli si prendono dal livello sotto.
    Restituisce {nome: "prima-ultima"} con le pagine contate da 1; {} se il PDF non ha indice."""
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(str(pdf))
    voci = []
    for t in doc.get_toc(max_depth=2):
        d = t.get_dest()
        if t.level <= 1 and d is not None and d.get_index() is not None:
            voci.append((t.level, re.sub(r"\s+", " ", t.get_title()).strip(), d.get_index()))
    primo = [v for v in voci if v[0] == 0]
    if not any(CAPITOLO.match(t) for _, t, _ in primo) and any(CAPITOLO.match(t) for lv, t, _ in voci if lv == 1):
        primo = [v for v in voci if (v[0] == 1 and (CAPITOLO.match(v[1]) or APPENDICE.match(v[1])))
                 or (v[0] == 0 and not PARTE.match(v[1]))]
    primo.sort(key=lambda v: v[2])
    out: dict[str, str] = {}
    dopo_capitoli = False
    for k, (_, titolo, p0) in enumerate(primo):
        p1 = primo[k + 1][2] - 1 if k + 1 < len(primo) else len(doc) - 1
        if p1 < p0:
            continue  # due voci sulla stessa pagina: la pagina va alla seconda
        m, a = CAPITOLO.match(titolo), APPENDICE.match(titolo)
        if m:
            nome = f"{int(m.group(1)):02d}-{breve(m.group(2))}"
            dopo_capitoli = True
        elif a:
            nome = f"app-{a.group(1).lower()}-{breve(a.group(2))}"
            dopo_capitoli = True
        else:
            nome = ("99-" if dopo_capitoli else "00-") + breve(titolo)
        base, n = nome, 2
        while nome in out:
            nome, n = f"{base}-{n}", n + 1
        out[nome] = f"{p0 + 1}-{p1 + 1}"
    return out


def stato(cartella: Path, nome: str | None) -> dict:
    f = cartella / "_raw" / f"stato-verifica{'-' + nome if nome else ''}.json"
    s = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    # il riepilogo legge campione e rilettura come oggetti con i loro conteggi, riga come testo, e calcola il limite
    # dell'errore sui conteggi: uno stato che non ha questa forma e' uno stato rotto, e chi lo chiama lo
    # mette fra gli errori invece di fermarsi a meta' del riepilogo
    if not forma_dello_stato(s):
        raise ValueError(f"{f.name} non ha la forma di uno stato della verifica")
    return s


def forma_dello_stato(s) -> bool:
    """Se uno stato ha la forma che verifica.py scrive. La guardano la notte e il mattino, perche' lo stesso file non sia buono per
    l'uno e rotto per l'altro."""
    if not isinstance(s, dict) or not isinstance(s.get("riga", ""), str):
        return False
    c, r = s.get("campione", {}), s.get("rilettura", {})
    if not isinstance(c, dict) or not isinstance(r, dict):
        return False
    conti = [c.get(p + k, 0) for p in ("", "giudici_") for k in ("estratti", "rivisti", "errori", "corretti", "corretti_dalla_persona",
                                                                "dall_assistente")] + [r.get(k, 0) for k in ("paragrafi", "letti", "da_chiedere")]
    if not all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in conti):
        return False
    # gli errori e i corretti sono voci riviste: insieme non possono superarle, in ciascuna delle due parti del
    # campione, gli elementi confermati e le chiusure dei giudici; e cosi' le voci guardate dall'assistente
    return all(errori_trovati(c, p) <= c.get(p + "rivisti", 0) and c.get(p + "dall_assistente", 0) <= c.get(p + "rivisti", 0)
               for p in ("", "giudici_"))


def errori_trovati(c: dict, parte: str = "") -> int:
    """Gli errori che il campione ha trovato, in una delle sue due parti: quelli ancora da correggere, quelli corretti con una regola
    generale e quelli corretti dalla persona. Un errore corretto dopo era sfuggito a tutte le letture come gli altri."""
    return sum(c.get(parte + k, 0) for k in ("errori", "corretti", "corretti_dalla_persona"))


def resta_della_rilettura(s: dict) -> tuple[int, int]:
    """Quante correzioni della rilettura aspettano la persona, e a quanti paragrafi manca una lettura sulle pagine. Niente, di un
    documento verificato; e un documento con un campione che nessuno ha cominciato a rileggere si chiude con quello."""
    r = s.get("rilettura") or {}
    letti, da_chiedere = r.get("letti", 0), r.get("da_chiedere", 0)
    if s.get("riga", "").startswith("verificato"):
        return 0, 0
    if not letti and not da_chiedere and not r.get("aspettano_l_altro") and (s.get("campione") or {}).get("estratti"):
        return 0, 0
    return da_chiedere, max(0, r.get("paragrafi", 0) - letti - da_chiedere)


def notte(lavoro: Path, solo: str | None = None):
    oggi = datetime.date.today().isoformat()
    inizio = datetime.datetime.now()
    f_registro = lavoro / "_controllo" / f"notte-{oggi}.log"
    f_registro.parent.mkdir(exist_ok=True)
    righe_doc = []
    errori = []
    spostati = []
    with open(f_registro, "a", encoding="utf-8") as registro:
        registro.write(f"\n===== notte del {inizio:%Y-%m-%d %H:%M} =====\n")
        # 0. PDF sciolti: ognuno nella sua cartella
        for pdf in sorted(p for p in lavoro.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"):
            cartella = lavoro / pdf.stem
            if pdf.stem.startswith(("_", ".")):
                # una cartella che comincia con «_» o con «.» non e' un documento: il PDF non si lavorerebbe, e nessuno
                # lo direbbe (anche i «._nome.pdf» che macOS lascia nelle cartelle condivise)
                errori.append(f"`{pdf.name}`: il nome comincia con «{pdf.stem[0]}», come le cartelle che non sono documenti; "
                              f"il PDF resta dov'e', e va rinominato")
                continue
            if cartella.exists():
                errori.append(f"`{pdf.name}`: esiste gia' una cartella `{pdf.stem}`, il PDF resta dov'e'")
                continue
            # un PDF aperto da un altro programma non si sposta: va fra gli errori, e la notte prosegue. Si
            # rinomina invece di copiare, cosi' un fallimento non lascia un doppione
            try:
                cartella.mkdir()
                persona.riprova(pdf.rename, cartella / pdf.name)
            except OSError as e:
                errori.append(f"`{pdf.name}`: non si mette nella sua cartella ({type(e).__name__}), resta dov'e'")
                # una cartella vuota che resta terrebbe fuori il PDF anche la notte dopo
                try:
                    persona.riprova(cartella.rmdir)
                except OSError:
                    pass
                continue
            spostati.append(f"{pdf.name} -> {pdf.stem}/")
        # --solo vuole il nome di una cartella documento, scritto com'e' (la barra finale si toglie prima): un nome
        # vuoto, «..», una cartella con «_» o con altre maiuscole non lavorano niente, e il riepilogo lo dice
        solo_manca = solo is not None and solo not in {p.name for p in lavoro.iterdir()
                                                       if p.is_dir() and not p.name.startswith(("_", "."))}
        if solo_manca:
            errori.append(f"--solo {solo}: non e' una cartella documento del lavoro, e stanotte non si e' lavorato niente")
        for pdf, nome, pagine in documenti(lavoro, solo):
            etich = f"{pdf.parent.name}" + (f" / {nome}" if nome else "")
            if nome == "?":
                try:
                    pagine = pagine_pdf(pdf)
                except Exception:  # noqa: BLE001 - un PDF che non si apre non ferma gli altri
                    pagine = "?"
                righe_doc.append((pdf.parent.name, f"non convertito: {pagine} pagine, sembra un libro. "
                                  "Scrivere i capitoli in _raw/capitoli-coda.json, per esempio "
                                  "{\"01-introduzione\": \"25-82\"}", {}))
                continue
            print(f"--- {etich}", flush=True)
            extra = ["--pagine", pagine, "--nome", nome] if nome else []
            passi = []
            ok = True
            try:
                raw = pdf.parent / "_raw"
                suff = f"-{nome}" if nome else ""
                if not (raw / f"mappa{suff}.json").exists() or not (pdf.parent / (f"{nome}.md" if nome else "testo.md")).exists():
                    ok, msg = lancia("pdf2md.py", str(pdf), *extra, registro=registro)
                    passi.append("B" if ok else f"B fallita: {msg}")
                if ok and not (raw / f"mineru-ocr{suff}" / "middle_json.json").exists():
                    ok, msg = lancia("lettura_c.py", str(pdf), *(["--nome", nome] if nome else []), registro=registro)
                    passi.append("C" if ok else f"C fallita: {msg}")
                if ok:
                    ok, msg = lancia("verifica.py", str(pdf), *(["--nome", nome] if nome else []), registro=registro)
                    passi.append("verifica" if ok else f"verifica fallita: {msg}")
            except Exception:  # noqa: BLE001 - un documento che fallisce non ferma gli altri
                ok = False
                passi.append("errore: " + traceback.format_exc(limit=1).strip().splitlines()[-1])
                registro.write(traceback.format_exc())
            try:
                s = stato(pdf.parent, nome)
            except Exception as e:  # noqa: BLE001 - uno stato rotto non ferma gli altri
                s = {}
                ok = False
                passi.append(f"stato della verifica illeggibile ({type(e).__name__})")
            if not ok:
                errori.append(f"{etich}: {'; '.join(passi)}")
            righe_doc.append((etich, ", ".join(passi) or "niente da rifare", s))
    errori += NON_LETTE
    fine = datetime.datetime.now()
    # riepilogo del mattino; i minuti contano anche i giorni: un primo archivio di libri puo' durare piu'
    # di 24 ore
    out = [f"# Lavoro della notte — {oggi}", "",
           f"Dalle {inizio:%H:%M} alle {fine:%H:%M} ({int((fine - inizio).total_seconds() // 60)} minuti). "
           f"Registro completo: `_controllo/{f_registro.name}`.", ""]
    if DIVISI:
        out += ["## Libri divisi in sezioni dall'indice del PDF", ""] + [f"- {x}" for x in DIVISI] + [""]
    if spostati:
        out += ["## PDF messi in una cartella", "",
                "Vanno ancora rinominati (cognome-anno-titolo) con `nomi.py proponi` e `nomi.py applica`; un libro, "
                "che non ha testo.md, nomi.py non lo propone, e si rinomina a mano.", ""]
        out += [f"- {x}" for x in spostati] + [""]
    if errori:
        out += ["## Errori", ""] + [f"- {e}" for e in errori] + [""]
    out += ["## Documenti", "", "| Documento | Passi fatti stanotte | Punti da guardare | Simboli da confermare | Campione | Stato |",
            "|---|---|---|---|---|---|"]
    tot_rivisti = tot_errori = tot_corretti = tot_persona = tot_assistente = g_assistente = 0
    # le chiusure dei giudici del campione si contano a parte: la stima dell'errore che sfugge a tutte le letture si
    # fa sui soli elementi confermati, e le chiusure dei giudici hanno la loro
    g_estratti = g_rivisti = g_errori = g_corretti = g_persona = 0
    for etich, passi, s in righe_doc:
        c = s.get("campione", {})
        tot_rivisti += c.get("rivisti", 0)
        tot_assistente += c.get("dall_assistente", 0)
        g_assistente += c.get("giudici_dall_assistente", 0)
        tot_errori += errori_trovati(c)
        tot_corretti += c.get("corretti", 0)
        tot_persona += c.get("corretti_dalla_persona", 0)
        g_estratti += c.get("giudici_estratti", 0)
        g_rivisti += c.get("giudici_rivisti", 0)
        g_errori += errori_trovati(c, "giudici_")
        g_corretti += c.get("giudici_corretti", 0)
        g_persona += c.get("giudici_corretti_dalla_persona", 0)
        giudici = f" · giudici {c.get('giudici_rivisti', 0)} / {c['giudici_estratti']}" if c.get("giudici_estratti") else ""
        st = "verificato" if s.get("riga", "").startswith("verificato") else ("in corso" if s else "—")
        out.append(f"| {cella(etich)} | {cella(passi)} | {s.get('punti_aperti', '—')} | {s.get('simboli_da_confermare', '—')} | "
                   f"{c.get('rivisti', 0)} / {c.get('estratti', 0)}{giudici} | {st} |")
    out += ["", "## Campione di controllo " + (f"della sola cartella {solo}" if solo is not None else "su tutto l'archivio"), ""]
    if tot_rivisti:
        lim = limite_superiore(tot_errori, tot_rivisti)
        out.append(f"Elementi confermati rivisti{'' if tot_assistente else ' da una persona'}: {tot_rivisti}"
                   f"{persona.chi_ha_guardato(tot_rivisti, tot_assistente)}; errori trovati: {tot_errori}"
                   + corretti_poi(tot_corretti, tot_persona) + ". "
                   f"Con una sicurezza del 95%, l'errore che sfugge a tutte le letture è sotto il {100 * lim:.2f}%.")
    else:
        out.append("Nessun elemento del campione è ancora stato rivisto: la stima dell'errore residuo non è disponibile.")
    if g_rivisti:
        lim = limite_superiore(g_errori, g_rivisti)
        out.append(f"Chiusure dei giudici del campione riviste{'' if g_assistente else ' da una persona'}: {g_rivisti} di "
                   f"{g_estratti}{persona.chi_ha_guardato(g_rivisti, g_assistente)}; errori trovati: "
                   f"{g_errori}" + corretti_poi(g_corretti, g_persona)
                   + f". Con una sicurezza del 95%, l'errore delle chiusure dei giudici è sotto il {100 * lim:.2f}%.")
    elif g_estratti:
        out.append(f"Nessuna delle {g_estratti} chiusure dei giudici del campione è ancora stata rivista: la stima del "
                   "loro errore non è disponibile.")
    senza_stato = sum(1 for _, _, s in righe_doc if not s)
    if NON_LETTE or senza_stato:
        # il conto vale per i documenti che si leggono: chi legge la stima deve sapere quanti ne restano fuori
        out.append(f"La stima non conta {len(NON_LETTE)} cartelle che non si leggono e {senza_stato} documenti senza uno "
                   "stato della verifica che si legga: sono fra gli errori qui sopra, o non ancora verificati.")
    # un riepilogo per giro: due giri nello stesso secondo prendono un numero in coda, e nessuno cancella l'altro
    f_riepilogo, k = lavoro / f"notte-{inizio:%Y-%m-%d-%H%M%S}.md", 2
    while f_riepilogo.exists():
        f_riepilogo, k = lavoro / f"notte-{inizio:%Y-%m-%d-%H%M%S}-{k}.md", k + 1
    f_riepilogo.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    if solo_manca:
        sys.exit(1)


def corretti_poi(con_una_regola: int, dalla_persona: int) -> str:
    """Quanti degli errori trovati nel campione sono gia' corretti, e come; niente se nessuno lo e'."""
    detti = [f"{n} corretti poi {come}" for n, come in ((con_una_regola, "con una regola generale"), (dalla_persona, "dalla persona")) if n]
    return f" (di cui {', '.join(detti)})" if detti else ""


def cella(testo: str) -> str:
    """Un testo dentro una cella di tabella: un «|» non protetto, come quelli delle barre di avanzamento
    nelle ultime righe di un passo fallito, sposterebbe le colonne."""
    return str(testo).replace("|", "\\|")


def limite_superiore(k: int, n: int, fiducia: float = 0.95) -> float:
    """Limite superiore (Clopper-Pearson, una coda) della frequenza d'errore, con k errori su n elementi."""
    from math import exp, lgamma, log, log1p

    def coda(p: float) -> float:  # probabilita' di vedere al massimo k errori se la frequenza vera e' p
        # in logaritmi: comb(n, i) per un archivio grande supera i numeri decimali, e il calcolo si
        # fermerebbe con il riepilogo della notte ancora da scrivere
        if p <= 0:
            return 1.0
        if p >= 1:
            return 1.0 if k >= n else 0.0
        lp, lq, ln = log(p), log1p(-p), lgamma(n + 1)
        return sum(exp(ln - lgamma(i + 1) - lgamma(n - i + 1) + i * lp + (n - i) * lq) for i in range(k + 1))

    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if coda(mid) > 1 - fiducia:
            lo = mid
        else:
            hi = mid
    return hi


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import argparse
    ap = argparse.ArgumentParser(description="La notte: conversione, seconda lettura e verifica.")
    ap.add_argument("lavoro", nargs="?", type=Path, default=LAVORO)
    ap.add_argument("--solo", help="lavora una cartella documento sola")
    a = ap.parse_args()
    notte(a.lavoro, a.solo.rstrip("/" + chr(92)) if a.solo is not None else None)

"""Banco di prova: rigenera tutti i documenti gia' fatti e mostra che cosa e' cambiato.

Uso (con il Python dell'ambiente MinerU, come pdf2md.py, che il banco lancia con lo stesso interprete):
      python banco.py [--solo cartella] [--verifica]

Per ogni documento (e ogni sezione dei libri) in <lavoro>:
  1. copia il .md attuale in <copie>/<data-ora>-banco/...
  2. rigenera il .md con pdf2md.py (MinerU non viene rilanciato: usa le letture gia' salvate)
  3. con --verifica rilancia anche verifica.py e confronta i punti aperti prima e dopo
  4. scrive <lavoro>/_controllo/banco-<data-ora>.md con ogni riga cambiata, tolta o aggiunta, e una riga
     per ogni cartella che non si lavora (nessun PDF o piu' d'uno, una mappa rotta, un errore); e accanto
     banco-<data-ora>.json, con le stesse cose per documento, perche' un programma le legga senza
     interpretare il Markdown

Serve a cambiare le regole dei programmi senza rompere quello che funzionava: ogni riga
cambiata va letta e deve essere un miglioramento.
"""
import argparse
import datetime
import difflib
import json
import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from luoghi import CONTROLLO, COPIE, LAVORO  # noqa: E402
import riscrivi  # noqa: E402


def sezioni_della_notte(c: Path) -> set[str] | None:
    """Le sezioni che la notte lavora in un libro: quelle di capitoli.json che hanno il loro .md, e quelle in coda;
    None se un elenco non si legge (la notte lo mette fra i suoi errori)."""
    sezioni = set()
    for f in ("capitoli.json", "capitoli-coda.json"):
        if not (c / "_raw" / f).exists():
            continue
        try:
            elenco = json.loads((c / "_raw" / f).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if not isinstance(elenco, dict) or (f == "capitoli.json" and not all(
                isinstance(v, dict) and "pagine" in v for v in elenco.values())):
            return None
        sezioni |= {n for n in elenco if f == "capitoli-coda.json" or (c / f"{n}.md").exists()}
    return sezioni


def documenti(solo: str | None):
    for d in sorted(LAVORO.iterdir()):
        # una cartella che comincia con «_» o con «.» (quella nascosta di un lettore Markdown) non e' un documento
        if not d.is_dir() or d.name.startswith(("_", ".")) or (solo is not None and d.name != solo):
            continue
        # un PDF solo per cartella, come per la notte: con due, quale sia il documento non lo dice il nome
        # «.pdf» o «.PDF»: su Linux glob distingue le maiuscole, e un documento non deve dipendere dalla macchina
        try:
            pdfs = sorted(p for p in d.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
        except OSError as e:
            # una cartella che non si elenca (chiusa, rinominata mentre il banco gira): una riga d'errore, e gli altri
            # documenti, e il rapporto, vanno avanti
            yield d, None, None, e
            continue
        if len(pdfs) != 1:
            # nel rapporto, non solo sullo schermo: chi lo legge deve sapere che la cartella non e' stata rifatta
            yield d, None, None, ValueError(f"nella cartella ci sono {len(pdfs)} PDF, e ne serve uno solo")
            continue
        pdf = pdfs[0]
        mappe = sorted((d / "_raw").glob("mappa*.json"))
        if (d / "testo.md").exists():
            mappe = [m for m in mappe if m.name == "mappa.json"]  # un articolo si rigenera intero, come per la notte
        else:
            # un libro si rigenera nelle sezioni che la notte lavora: una mappa rimasta di una sezione tolta, o del libro
            # intero, rimetterebbe nel lavoro la sezione, o farebbe del libro un articolo; senza sezioni da lavorare la
            # notte lavora il documento intero, e il banco rigenera quello
            sez = sezioni_della_notte(d)
            if sez is None:
                # la notte non lavora una cartella con un elenco che non si legge: il banco nemmeno, e lo dice
                yield d, pdf, None, ValueError("un elenco delle sezioni (capitoli.json o capitoli-coda.json) non si legge")
                continue
            if sez:
                mappe = [m for m in mappe if m.stem.startswith("mappa-") and m.stem[len("mappa-"):] in sez]
            else:
                mappe = [m for m in mappe if m.name == "mappa.json"]
        if not mappe:
            # un documento mai convertito non si rigenera, ma il rapporto lo nomina
            yield d, pdf, None, ValueError("nessuna mappa in _raw: il documento non e' mai stato convertito")
            continue
        for m in mappe:
            nome = m.stem[len("mappa-"):] if m.stem.startswith("mappa-") else None
            try:
                mappa = json.loads(m.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:  # una mappa rotta: l'errore lo dice il giro, nel rapporto
                mappa = e
            yield d, pdf, nome, mappa


def lancia(*args) -> tuple[bool, str]:
    # -X utf8: con -I il figlio ignora PYTHONIOENCODING, e su Windows scriverebbe in cp1252
    r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", *map(str, args)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode == 0, (r.stdout + r.stderr)[-2000:]


def senza_pypdfium2() -> bool:
    """Vero se questo interprete non ha pypdfium2: pdf2md.py, lanciato con lo stesso, si fermerebbe su ogni
    documento dopo che il banco ne ha gia' copiato il .md."""
    import importlib.util
    return importlib.util.find_spec("pypdfium2") is None


def aperti(d: Path, nome: str | None) -> int | None:
    f = d / "_raw" / f"stato-verifica{'-' + nome if nome else ''}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8")).get("punti_aperti")
    return None


def stile_fini_riga(dati: bytes) -> str:
    """Come finiscono le righe: «LF», «CRLF», «miste», o «nessuna» per un testo senza a capo."""
    n, crlf = dati.count(b"\n"), dati.count(b"\r\n")
    return "nessuna" if not n else "CRLF" if crlf == n else "LF" if not crlf else "miste"


def righe_cambiate(prima: str, dopo: str) -> list[str]:
    """Le righe tolte («-») e aggiunte («+») fra due testi di un .md, senza le intestazioni del diff e senza le righe
    «@@» che dicono dove: tutte le altre sono righe cambiate, anche quelle che cominciano con «--» o «++» (METODO X3).
    Le righe del .md finiscono con LF: splitlines andrebbe a capo anche su U+2028 e sugli altri separatori di Unicode
    che un testo del PDF puo' portare, e mostrerebbe pezzi di riga."""
    return [r for k, r in enumerate(difflib.unified_diff(prima.split("\n"), dopo.split("\n"), lineterm="", n=0))
            if k >= 2 and not r.startswith("@@")]


def main():
    # l'uscita va in un file o in un tubo, che su Windows non e' UTF-8: il nome di una cartella con «ł» non deve
    # far scrivere nel rapporto un errore per un documento rigenerato
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo")
    ap.add_argument("--verifica", action="store_true")
    a = ap.parse_args()
    if a.solo is not None:
        # il nome di una cartella documento, scritto com'e': la barra finale che la shell aggiunge si toglie; un
        # nome vuoto, «..», una cartella che comincia con «_» o scritta con altre maiuscole non lavorano niente, e
        # un rapporto vuoto si leggerebbe come una regola che non cambia nessuna riga
        a.solo = a.solo.rstrip("/" + chr(92))
        if a.solo not in {d.name for d in LAVORO.iterdir() if d.is_dir() and not d.name.startswith(("_", "."))}:
            sys.exit(f"BANCO - --solo {a.solo!r}: non e' una cartella documento di {LAVORO}")
    from lettura_c import intervalli

    # un nome per giro, con i secondi e un numero in coda: due giri nello stesso minuto non si cancellano la copia di
    # prima e il rapporto
    ora = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    k = 2
    while (COPIE / f"{ora}-banco").exists() or (CONTROLLO / f"banco-{ora}.md").exists():
        ora, k = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S") + f"-{k}", k + 1
    copie = COPIE / f"{ora}-banco"
    out = [f"# Banco di prova — {ora}", ""]
    tot_cambiate = 0
    riassunto = []
    # il rapporto per i programmi: una voce per documento, con le stesse cose della tabella e del diff
    per_programmi = []
    for d, pdf, nome, mappa in documenti(a.solo):
        # un errore in un documento non deve far perdere il rapporto di quelli gia' rigenerati (METODO X3)
        try:
            if isinstance(mappa, Exception):
                raise mappa
            if senza_pypdfium2():
                sys.exit("BANCO - questo Python non ha pypdfium2: il banco va lanciato con il Python dell'ambiente "
                         "di MinerU, perche' pdf2md.py gira con lo stesso interprete")
            md = d / mappa["file"]
            etichetta = d.name + (f" / {nome}" if nome else "")
            if riscrivi.e_la_fonte(d / "_raw", f"-{nome}" if nome else ""):
                # pdf2md non lo rigenera, e «0 righe cambiate» direbbe che le regole nuove vi sono state provate
                riassunto.append(f"| {etichetta} | non rigenerato: il .md e' la fonte | | |")
                per_programmi.append({"documento": d.name, "sezione": nome, "errore": None, "non_rigenerato": True})
                print(f"{etichetta}: non rigenerato, il .md e' la fonte", flush=True)
                continue
            dest = copie / d.name / mappa["file"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            prima = md.read_text(encoding="utf-8") if md.exists() else ""
            prima_b = md.read_bytes() if md.exists() else b""
            if md.exists():
                shutil.copy2(md, dest)
            try:
                ap_prima = aperti(d, nome)
            except (OSError, ValueError, AttributeError, TypeError) as e:
                # uno stato della verifica rotto non impedisce di rigenerare: pdf2md non lo legge
                ap_prima = f"illeggibile ({type(e).__name__})"
            extra = ["--pagine", intervalli(mappa["pagine"]), "--nome", nome] if nome else []
            ok, msg = lancia(QUI / "pdf2md.py", pdf, *extra)
            if not ok:
                riassunto.append(f"| {etichetta} | ERRORE pdf2md | | |")
                per_programmi.append({"documento": d.name, "sezione": nome, "errore": "pdf2md", "messaggio": msg,
                                      "punti_aperti_prima": ap_prima})
                out += [f"## {etichetta}", "", "pdf2md e' fallito:", "", "```", msg, "```", ""]
                continue
            # il .md rigenerato si legge subito: un errore della verifica, dopo, non deve far perdere le righe cambiate
            dopo = md.read_text(encoding="utf-8")
            dopo_b = md.read_bytes()
            ap_dopo = None
            if a.verifica:
                ok, msg = lancia(QUI / "verifica.py", pdf, *(["--nome", nome] if nome else []))
                try:
                    ap_dopo = aperti(d, nome) if ok else "ERRORE"
                except (OSError, ValueError, AttributeError, TypeError) as e:
                    ap_dopo, ok, msg = f"ERRORE ({type(e).__name__})", False, f"lo stato della verifica non si legge: {e}"
                if not ok:
                    out += [f"## {etichetta}: verifica fallita", "", "```", msg, "```", ""]
            diff = righe_cambiate(prima, dopo)
            n = len(diff)
            tot_cambiate += n
            # il testo letto traduce le fini riga: un cambio da LF a CRLF, o di altri byte che il testo non mostra, si
            # dice a parte, perche' il diff delle righe non lo vede
            fini = (stile_fini_riga(prima_b), stile_fini_riga(dopo_b))
            if fini[0] != fini[1] or (prima_b != dopo_b and not diff):
                resto = "le righe cambiate sono qui sotto" if diff else "il testo e' uguale riga per riga"
                out += [f"## {etichetta}: fini riga e byte", "",
                        f"Fini riga: {fini[0]} prima, {fini[1]} dopo; {resto}.", ""]
            segno = " e i byte" if prima_b != dopo_b and (fini[0] != fini[1] or not diff) else ""
            riassunto.append(f"| {etichetta} | {n}{segno} | {ap_prima if ap_prima is not None else ''} | "
                             f"{ap_dopo if ap_dopo is not None else ''} |")
            per_programmi.append({"documento": d.name, "sezione": nome, "errore": None, "righe_cambiate": diff,
                                  "byte_cambiati": prima_b != dopo_b, "fini_riga": list(fini),
                                  "punti_aperti_prima": ap_prima, "punti_aperti_dopo": ap_dopo,
                                  **({"verifica_fallita": msg} if a.verifica and not ok else {})})
            if diff:
                # le righe intere, senza tagli: un paragrafo sta su una riga sola, e il cambio puo' essere in coda; oltre
                # quattrocento righe il diff intero va nel file accanto al rapporto (METODO X3: ogni riga cambiata si legge)
                out += [f"## {etichetta}", "", "```diff", *diff[:400], "```", ""]
                if len(diff) > 400:
                    f_diff = CONTROLLO / f"banco-{ora}-{d.name}{'-' + nome if nome else ''}.diff"
                    CONTROLLO.mkdir(parents=True, exist_ok=True)
                    f_diff.write_text("\n".join(diff) + "\n", encoding="utf-8")
                if len(diff) > 400:
                    out += [f"(altre {len(diff) - 400} righe: il diff intero e' in `{f_diff.name}`)", ""]
            print(f"{etichetta}: {n} righe cambiate", flush=True)
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001
            riassunto.append(f"| {d.name}{' / ' + nome if nome else ''} | ERRORE ({type(e).__name__}) | | |")
            per_programmi.append({"documento": d.name, "sezione": nome, "errore": type(e).__name__,
                                  "messaggio": str(e)})
            out += [f"## {d.name}", "", f"il documento non si lavora: {type(e).__name__}: {e}", ""]
    out[2:2] = ["| Documento | Righe cambiate | Punti aperti prima | Punti aperti dopo |", "|---|---|---|---|",
                *riassunto, "", f"Copie di prima: `{copie}`", ""]
    CONTROLLO.mkdir(parents=True, exist_ok=True)  # su una cartella di lavoro nuova non c'e' ancora
    f = CONTROLLO / f"banco-{ora}.md"
    f.write_text("\n".join(out) + "\n", encoding="utf-8")
    (CONTROLLO / f"banco-{ora}.json").write_text(json.dumps(
        {"copie": str(copie), "righe_cambiate": tot_cambiate, "documenti": per_programmi}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"Rapporto: {f}  (righe cambiate in tutto: {tot_cambiate})")


if __name__ == "__main__":
    sys.path.insert(0, str(QUI))
    main()

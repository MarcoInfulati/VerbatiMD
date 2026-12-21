#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di banco.py: dove scrive il rapporto, con quale Python va lanciato, e che cosa il rapporto porta.

Perche' esiste. Il banco rigenera ogni .md e scrive il rapporto delle righe cambiate, che e' il suo
scopo: se la cartella dei rapporti non c'e', perde il rapporto dopo aver rigenerato tutto. E lancia
pdf2md.py con il proprio interprete: con un Python senza pypdfium2 ogni documento esce in errore,
dopo che il banco ne ha gia' copiato il .md. E il rapporto deve mostrare ogni riga cambiata, che
METODO X3 vuole letta. Le prove: il banco su una cartella di lavoro nuova, senza documenti, che deve
scrivere il rapporto; su un documento finto, in un processo dove pypdfium2 non si trova, che deve
fermarsi prima di cominciare; con pypdfium2, che deve lasciar passare; una mappa rotta accanto a un
documento sano; una riga tolta che comincia con «---», una regola che toglie soltanto, una cartella con
due PDF, che il rapporto deve portare, anche nel JSON accanto; --solo con un nome che non e' una cartella, che deve fermarsi.

Uso:  python -I prova_banco.py        esce con 1 se una prova non passa
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []

GUIDA = r"""
import sys
sys.modules["pypdfium2"] = None   # per importlib.util.find_spec il modulo non c'e'
sys.path.insert(0, sys.argv[1])
sys.argv = ["banco.py"]
import banco
banco.main()
"""


def ambiente(lavoro, copie):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro), VERBATIMD_COPIE=str(copie))
    return env


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio)


with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    lavoro.mkdir()
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "banco.py")], capture_output=True,
                       env=ambiente(lavoro, copie))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    esito("su una cartella di lavoro nuova il banco crea _controllo e vi scrive il rapporto",
          r.returncode == 0 and len(rapporti) == 1, f"uscita {r.returncode}, rapporti {rapporti}\n      {out.strip()}")

with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4\n")
    (doc / "testo.md").write_text("x\n", encoding="utf-8")
    (doc / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI)], capture_output=True, env=ambiente(lavoro, copie))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("con un Python senza pypdfium2 il banco si ferma prima di cominciare, e dice quale Python serve",
          r.returncode != 0 and "Python dell'ambiente di MinerU" in out and not copie.exists(),
          f"uscita {r.returncode}, copie scritte {copie.exists()}\n      {out.strip()}")

# un documento con la mappa rotta non fa perdere il rapporto di quello sano lavorato prima
GUIDA_LOTTO = ("import sys" + chr(10) + "sys.path.insert(0, sys.argv[1])" + chr(10) + "sys.argv = ['banco.py']" + chr(10)
               + "import banco" + chr(10) + "banco.lancia = lambda *a: (True, '')" + chr(10)
               + "banco.senza_pypdfium2 = lambda: False" + chr(10) + "banco.main()" + chr(10))
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    for nome, mappa in (("a-sano", json.dumps({"file": "testo.md", "pagine": [1]})), ("b-rotto", "<<<<<<< HEAD")):
        (lavoro / nome / "_raw").mkdir(parents=True)
        (lavoro / nome / (nome + ".pdf")).write_bytes(b"%PDF-1.4")
        (lavoro / nome / "testo.md").write_text("x" + chr(10), encoding="utf-8")
        (lavoro / nome / "_raw" / "mappa.json").write_text(mappa, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LOTTO, str(QUI)], capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("una mappa rotta va nel rapporto come errore, e il rapporto porta anche il documento sano",
          r.returncode == 0 and "| a-sano | 0 |" in testo and "| b-rotto | ERRORE" in testo,
          "uscita " + str(r.returncode) + "; " + (r.stdout + r.stderr).decode("utf-8", "replace").strip()[-500:])

# con un Python che ha pypdfium2 il controllo lascia passare: un pypdfium2 finto basta a farlo trovare
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "pypdfium2.py").write_text("", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2]); "
                        "import banco; print(banco.senza_pypdfium2())", str(QUI), t], capture_output=True,
                       env=ambiente(Path(t) / "lavoro", Path(t) / "copie"))
    esito("con pypdfium2 il controllo non ferma il banco", r.stdout.decode("utf-8", "replace").strip() == "False",
          (r.stdout + r.stderr).decode("utf-8", "replace").strip()[-300:])

# Le righe cambiate: una riga tolta che comincia con «---» resta una riga cambiata, e conta anche una regola
# che toglie soltanto; una cartella con due PDF ha la sua riga nel rapporto (METODO X3)
GUIDA_DOPO = r"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
dopo = json.loads(sys.argv[2])
sys.argv = ["banco.py"] + sys.argv[3:]
import banco
def lancia(script, pdf, *a):
    cartella = Path(pdf).parent
    if cartella.name in dopo:
        (cartella / "testo.md").write_text(dopo[cartella.name], encoding="utf-8")
    return True, ""
banco.lancia = lancia
banco.senza_pypdfium2 = lambda: False
banco.main()
"""
A = chr(10)
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    prima = {"a-riga": "a" + A + "---" + A + "b" + A, "b-riga": "a" + A + "c" + A}
    dopo = {"a-riga": "a" + A + "b" + A, "b-riga": "a" + A}
    for nome in ("a-riga", "b-riga", "c-due"):
        (lavoro / nome / "_raw").mkdir(parents=True)
        (lavoro / nome / "testo.md").write_text(prima.get(nome, "x" + A), encoding="utf-8")
        (lavoro / nome / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    for pdf in ("a-riga/a-riga.pdf", "b-riga/b-riga.pdf", "c-due/x.pdf", "c-due/y.pdf"):
        (lavoro / pdf).write_bytes(b"%PDF-1.4")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPO, str(QUI), json.dumps(dopo)], capture_output=True,
                       env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    dettaglio = "uscita " + str(r.returncode) + "; " + testo[-600:] + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:]
    esito("una riga tolta che comincia con «---» conta fra le righe cambiate, e il diff la mostra",
          r.returncode == 0 and "| a-riga | 1 |" in testo and A + "----" + A in testo, dettaglio)
    esito("una regola che toglie soltanto una riga ha una riga cambiata nella tabella",
          r.returncode == 0 and "| b-riga | 1 |" in testo, dettaglio)
    esito("una cartella con due PDF ha la sua riga nel rapporto, e dice perche' non si lavora",
          r.returncode == 0 and "| c-due | ERRORE" in testo and "ci sono 2 PDF" in testo, dettaglio)
    # accanto al rapporto in Markdown il banco scrive lo stesso in JSON, per i programmi che lo leggono
    accanto = [f.with_suffix(".json") for f in rapporti]
    try:
        dati = json.loads(accanto[0].read_text(encoding="utf-8")) if accanto else None
    except (OSError, ValueError):
        dati = None
    per_doc = {v["documento"]: v for v in dati["documenti"]} if isinstance(dati, dict) else {}
    esito("accanto al rapporto il banco scrive il JSON: le righe cambiate per documento, le fini riga e gli errori",
          bool(per_doc) and per_doc["a-riga"]["righe_cambiate"] == ["----"] and per_doc["a-riga"]["errore"] is None
          and len(set(per_doc["a-riga"]["fini_riga"])) == 1 and per_doc["b-riga"]["righe_cambiate"] == ["-c"]
          and per_doc["c-due"]["errore"] == "ValueError" and "2 PDF" in per_doc["c-due"]["messaggio"]
          and dati["righe_cambiate"] == 2,
          str(dati)[-600:])
    for solo in ("a-rig", "", "..", "_controllo", "A-RIGA"):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPO, str(QUI), "{}", "--solo", solo],
                           capture_output=True, env=ambiente(lavoro, copie))
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        esito(f"--solo {solo!r}, che non e' una cartella documento, si ferma e lo dice",
              r.returncode != 0 and "non e' una cartella documento" in out and "Traceback" not in out,
              "uscita " + str(r.returncode) + "; " + out[-400:])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPO, str(QUI), "{}", "--solo", "b-riga/"],
                       capture_output=True, env=ambiente(lavoro, copie))
    rapporti = sorted((lavoro / "_controllo").glob("banco-*.md"), key=lambda f: f.stat().st_mtime)
    testo = rapporti[-1].read_text(encoding="utf-8") if rapporti else ""
    esito("--solo con la barra finale, come la completa la shell, lavora la sola cartella",
          r.returncode == 0 and "| b-riga |" in testo and "| a-riga |" not in testo,
          "uscita " + str(r.returncode) + "; " + testo[-300:])

# Una cartella con il PDF e senza mappa, mai convertita, ha la sua riga nel rapporto
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "d-nuovo").mkdir(parents=True)
    (lavoro / "d-nuovo" / "d-nuovo.pdf").write_bytes(b"%PDF-1.4")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPO, str(QUI), "{}"], capture_output=True,
                       env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("una cartella mai convertita, senza mappa, ha la sua riga nel rapporto",
          r.returncode == 0 and "| d-nuovo | ERRORE" in testo and "nessuna mappa" in testo, "uscita " + str(r.returncode) + "; " + testo[-300:])

# Due giri di fila non si cancellano il rapporto; una cartella con il PDF del suo nome e un altro PDF non si lavora;
# il nome di una cartella con un carattere fuori dalla codifica della console non fa scrivere un errore
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    for nome in ("c-due", "łukasiewicz-2020"):
        (lavoro / nome / "_raw").mkdir(parents=True)
        (lavoro / nome / (nome + ".pdf")).write_bytes(b"%PDF-1.4")
        (lavoro / nome / "testo.md").write_text("x" + A, encoding="utf-8")
        (lavoro / nome / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    (lavoro / "c-due" / "altro.pdf").write_bytes(b"%PDF-1.4")
    # l'orologio fermo: i due giri cadono nello stesso secondo, e il secondo deve prendere un numero in coda
    fermo = GUIDA_DOPO.replace("import banco", "import banco, datetime" + chr(10)
        + "class Fermo(datetime.datetime):" + chr(10) + "    @classmethod" + chr(10)
        + "    def now(cls, tz=None): return datetime.datetime(2026, 1, 1, 22, 0, 0)" + chr(10)
        + "banco.datetime.datetime = Fermo")
    for _ in range(2):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", fermo, str(QUI), "{}"], capture_output=True,
                           env=ambiente(lavoro, copie))
    rapporti = sorted((lavoro / "_controllo").glob("banco-*.md"), key=lambda f: f.stat().st_mtime)
    testo = rapporti[-1].read_text(encoding="utf-8") if rapporti else ""
    dettaglio = "uscita " + str(r.returncode) + "; " + str([f.name for f in rapporti]) + " " + testo[-400:]
    esito("due giri di fila scrivono due rapporti", r.returncode == 0 and len(rapporti) == 2, dettaglio)
    esito("una cartella con il PDF del suo nome e un altro PDF non si lavora, e il rapporto lo dice",
          "| c-due | ERRORE" in testo and "ci sono 2 PDF" in testo, dettaglio)
    esito("una cartella con «ł» nel nome ha una riga sola, senza errore",
          testo.count("| łukasiewicz-2020 |") == 1 and "| łukasiewicz-2020 | 0 |" in testo, dettaglio)

# con --verifica, una verifica che lascia uno stato che non si legge non fa perdere le righe cambiate da pdf2md
GUIDA_STATO_ROTTO = GUIDA_DOPO.replace('''    if cartella.name in dopo:''', '''    if "verifica" in str(script):
        (cartella / "_raw" / "stato-verifica.json").write_text("[]", encoding="utf-8")
        return True, ""
    if cartella.name in dopo:''')
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    (lavoro / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "doc" / "testo.md").write_text("a" + A + "b" + A, encoding="utf-8")
    (lavoro / "doc" / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_STATO_ROTTO, str(QUI), json.dumps({"doc": "a" + A + "B" + A}),
                        "--verifica"], capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("una verifica con lo stato illeggibile non fa perdere le righe cambiate da pdf2md",
          r.returncode == 0 and "| doc | 2 |" in testo and "+B" in testo and "verifica fallita" in testo,
          "uscita " + str(r.returncode) + "; " + testo[-500:] + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# una riga lunga cambiata in coda si vede intera nel rapporto; uno stato della verifica rotto non impedisce di rigenerare
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    (lavoro / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4")
    lunga = "x" * 496 + " 12,5 kg"
    (lavoro / "doc" / "testo.md").write_text(lunga + A, encoding="utf-8")
    (lavoro / "doc" / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    (lavoro / "doc" / "_raw" / "stato-verifica.json").write_text("[]", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPO, str(QUI), json.dumps({"doc": lunga.replace("12,5", "12,6") + A})],
                       capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("una riga lunga cambiata in coda si vede intera, e uno stato rotto non impedisce di rigenerare",
          r.returncode == 0 and "12,6 kg" in testo and "| doc | 2 | illeggibile" in testo,
          "uscita " + str(r.returncode) + "; " + testo[-300:] + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# un .md che cambia le sole fini riga: il rapporto lo dice
GUIDA_BYTE = GUIDA_DOPO.replace('(cartella / "testo.md").write_text(dopo[cartella.name], encoding="utf-8")',
                                '(cartella / "testo.md").write_bytes(dopo[cartella.name].encode("utf-8"))')
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    (lavoro / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "doc" / "testo.md").write_bytes(b"a" + bytes([10]) + b"b" + bytes([10]))
    (lavoro / "doc" / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BYTE, str(QUI), json.dumps({"doc": "a" + chr(13) + A + "b" + chr(13) + A})],
                       capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("un cambio delle sole fini riga si vede nel rapporto",
          r.returncode == 0 and "Fini riga: LF prima, CRLF dopo" in testo and "| doc | 0 e i byte |" in testo,
          "uscita " + str(r.returncode) + "; " + testo[-400:] + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# un separatore di Unicode dentro una riga non spezza la riga nel diff
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    (lavoro / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "doc" / "testo.md").write_bytes(("x" + chr(0x2028) + "y z" + A).encode("utf-8"))
    (lavoro / "doc" / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BYTE, str(QUI), json.dumps({"doc": "x" + chr(0x2028) + "y w" + A})],
                       capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("un separatore di Unicode dentro una riga non la spezza nel diff",
          r.returncode == 0 and "-x" + chr(0x2028) + "y z" in testo and "+x" + chr(0x2028) + "y w" in testo and "| doc | 2 |" in testo,
          "uscita " + str(r.returncode) + "; " + testo[-400:] + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# oltre 400 righe il diff intero va nel suo file, e il rapporto lo nomina; la copia del .md di prima resta
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    (lavoro / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4")
    prima_md = "".join(f"riga {i} prima" + A for i in range(450))
    (lavoro / "doc" / "testo.md").write_bytes(prima_md.encode("utf-8"))
    (lavoro / "doc" / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BYTE, str(QUI),
                        json.dumps({"doc": "".join(f"riga {i} dopo" + A for i in range(450))})],
                       capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    diff = list((lavoro / "_controllo").glob("banco-*.diff"))
    pieno = diff[0].read_text(encoding="utf-8") if diff else ""
    copia = list(copie.rglob("testo.md"))
    esito("oltre 400 righe il diff intero va nel suo file, e la copia del .md di prima resta",
          r.returncode == 0 and len(diff) == 1 and diff[0].name in testo and "+riga 449 dopo" in pieno
          and "-riga 0 prima" in pieno and len(copia) == 1 and copia[0].read_bytes() == prima_md.encode("utf-8"),
          "uscita " + str(r.returncode) + "; " + str(diff) + str(copia) + testo[-300:])

# un figlio del banco stampa un carattere fuori da cp1252
with tempfile.TemporaryDirectory() as t:
    figlio = Path(t) / "stampa.py"
    figlio.write_text("print(chr(0x142))" + A, encoding="utf-8")
    codice = ("import sys" + A + "sys.path.insert(0, sys.argv[1])" + A + "import banco" + A
              + "ok, out = banco.lancia(sys.argv[2])" + A + "print('figlio:', ok, chr(0x142) in out)" + A)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", codice, str(QUI), str(figlio)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("un figlio del banco stampa un carattere fuori da cp1252", r.returncode == 0 and "figlio: True True" in out, out[-400:])

# un articolo con una mappa di sezione rimasta si rigenera intero; una cartella che comincia con «.» non e' un documento
GUIDA_CHIAMATE = r'''
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
sys.argv = ["banco.py"]
import banco
chiamate = []
def lancia(script, pdf, *a):
    chiamate.append([Path(pdf).parent.name, *map(str, a)])
    return True, ""
banco.lancia = lancia
banco.senza_pypdfium2 = lambda: False
banco.main()
print(json.dumps(chiamate))
'''
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    (lavoro / "art" / "_raw").mkdir(parents=True)
    (lavoro / "art" / "art.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "art" / "testo.md").write_text("x" + A, encoding="utf-8")
    (lavoro / "art" / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [0]}), encoding="utf-8")
    (lavoro / "art" / "_raw" / "mappa-vecchia.json").write_text(json.dumps({"file": "vecchia.md", "pagine": [3, 4]}), encoding="utf-8")
    (lavoro / ".lettore").mkdir()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CHIAMATE, str(QUI)], capture_output=True, env=ambiente(lavoro, copie))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        chiamate = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        chiamate = None
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("un articolo con una mappa di sezione rimasta si rigenera intero, e una cartella con il punto non e' un documento",
          r.returncode == 0 and chiamate == [["art"]] and ".lettore" not in testo, str(chiamate) + " " + out[-300:])

# una cartella che non si elenca: una riga d'errore, e il rapporto si scrive
GUIDA_CHIUSA = GUIDA_DOPO.replace("import banco", "import banco, pathlib" + chr(10) + "_vero = pathlib.Path.iterdir" + chr(10)
    + "def _finto(self):" + chr(10) + "    if self.name == 'b-chiuso':" + chr(10) + "        raise PermissionError('chiusa')" + chr(10)
    + "    return _vero(self)" + chr(10) + "pathlib.Path.iterdir = _finto", 1)
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    for nome in ("a-sano", "b-chiuso"):
        (lavoro / nome / "_raw").mkdir(parents=True)
        (lavoro / nome / f"{nome}.pdf").write_bytes(b"%PDF-1.4")
        (lavoro / nome / "testo.md").write_text("x" + A, encoding="utf-8")
        (lavoro / nome / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [1]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CHIUSA, str(QUI), json.dumps({"a-sano": "y" + A})],
                       capture_output=True, env=ambiente(lavoro, copie))
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("una cartella che non si elenca da' una riga d'errore, e il rapporto si scrive",
          r.returncode == 0 and "| b-chiuso | ERRORE" in testo and "| a-sano |" in testo,
          "uscita " + str(r.returncode) + "; " + testo[-300:] + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# un libro si rigenera nelle sole sezioni che la notte lavora
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "libro" / "libro.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "libro" / "01-a.md").write_text("x" + A, encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    for nome, f in (("mappa-01-a", "01-a.md"), ("mappa-02-b", "02-b.md"), ("mappa", "testo.md")):
        (raw / f"{nome}.json").write_text(json.dumps({"file": f, "pagine": [0]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CHIAMATE, str(QUI)], capture_output=True, env=ambiente(lavoro, copie))
    try:
        chiamate = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        chiamate = None
    esito("un libro si rigenera nelle sole sezioni che la notte lavora",
          r.returncode == 0 and isinstance(chiamate, list) and len(chiamate) == 1 and "01-a" in chiamate[0],
          str(chiamate) + " " + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# un libro le cui sezioni non hanno il loro .md: la notte lavora il documento intero, e il banco rigenera quello,
# non la mappa rimasta di una sezione
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "libro" / "libro.pdf").write_bytes(b"%PDF-1.4")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    for nome, f in (("mappa-01-a", "01-a.md"), ("mappa", "testo.md")):
        (raw / f"{nome}.json").write_text(json.dumps({"file": f, "pagine": [0]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CHIAMATE, str(QUI)], capture_output=True, env=ambiente(lavoro, copie))
    try:
        chiamate = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        chiamate = None
    esito("un libro senza sezioni da lavorare si rigenera intero, non nella sezione rimasta",
          r.returncode == 0 and isinstance(chiamate, list) and len(chiamate) == 1 and "01-a" not in str(chiamate[0]),
          str(chiamate) + " " + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# un libro con un elenco di sezioni che non si legge: una riga d'errore, e nessuna rigenerazione
with tempfile.TemporaryDirectory() as t:
    lavoro, copie = Path(t) / "lavoro", Path(t) / "copie"
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "libro" / "libro.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "libro" / "01-a.md").write_text("x" + A, encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    (raw / "capitoli-coda.json").write_text("<<<<<<< HEAD" + A + "{}" + A, encoding="utf-8")
    (raw / "mappa-01-a.json").write_text(json.dumps({"file": "01-a.md", "pagine": [0]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CHIAMATE, str(QUI)], capture_output=True, env=ambiente(lavoro, copie))
    try:
        chiamate = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        chiamate = None
    rapporti = list((lavoro / "_controllo").glob("banco-*.md"))
    testo = rapporti[0].read_text(encoding="utf-8") if rapporti else ""
    esito("un libro con un elenco che non si legge: nessuna rigenerazione, e una riga d'errore",
          r.returncode == 0 and chiamate == [] and "| libro | ERRORE" in testo, str(chiamate) + " " + testo[-300:])

print(f"PROVE DI BANCO: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

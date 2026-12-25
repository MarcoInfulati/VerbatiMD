#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di notte.py: con quale ambiente partono i passi, e che cosa ferma la notte.

Perche' esiste. La notte lancia uno dopo l'altro i programmi che chiamano MinerU, e cio' che ricevono
nell'ambiente decide quale installazione di MinerU usano, se scaricano modelli dalla rete e se
mandano la telemetria (METODO X2): una dichiarazione di VerbatiMD che perde contro l'ambiente di chi
lancia fa uscire dalla macchina cio' che chi usa crede spento. La prova chiama notte.lancia in un
processo con un ambiente che dichiara una cartella di MinerU per VerbatiMD e ne porta un'altra, piu'
la rete e la telemetria accese; al posto del programma lanciato c'e' una funzione che registra
l'ambiente che avrebbe ricevuto. Non serve MinerU.
Poi le prove sul giro della notte, sempre con i passi sostituiti, cosi' che nessun programma vero
parta: una cartella rotta non ferma le altre ne' il riepilogo; --solo si scrive come dice l'uso, e
lavora la sola cartella nominata; un secondo giro dello stesso giorno non cancella il riepilogo del
primo; --solo con un nome che non c'e' lo dice ed esce con 1; uno stato della verifica rotto, nelle sue
forme, va fra gli errori; un PDF sciolto che non si sposta va fra gli errori senza doppioni; una
barra di avanzamento non sposta le colonne della tabella, e la durata conta i giorni; la stima
dell'errore che sfugge conta anche gli errori corretti dopo, e dice chi ha guardato. E due prove
sulle funzioni: il limite dell'errore su un archivio grande, e la forma dello stato che verifica.py
scrive.

Uso:  python -I prova_notte.py        esce con 1 se una prova non passa
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []

GUIDA = r"""
import io, json, subprocess, sys
sys.path.insert(0, sys.argv[1])
import notte
visto = {}
class Esito:
    returncode, stdout, stderr = 0, "", ""
def finto(cmd, **kw):
    visto.update({k: kw["env"].get(k) for k in ("MINERU_HOME", "HF_HUB_OFFLINE", "MINERU_TELEMETRY_DISABLED")})
    return Esito()
notte.subprocess.run = finto
notte.lancia("pdf2md.py", registro=io.StringIO())
print(json.dumps(visto))
"""

with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    mia, altra = T / "mia", T / "altra"
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("VERBATIMD_") and k.upper() != "MINERU_HOME"}
    env.update(VERBATIMD_MINERU_HOME=str(mia), VERBATIMD_LAVORO=str(T / "lavoro"),
               MINERU_HOME=str(altra), HF_HUB_OFFLINE="0", MINERU_TELEMETRY_DISABLED="0")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        visto = json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = {}
    atteso = {"MINERU_HOME": str(mia), "HF_HUB_OFFLINE": "1", "MINERU_TELEMETRY_DISABLED": "1"}
    bene = visto == atteso
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ")
          + "i passi della notte ricevono la cartella di MinerU dichiarata per VerbatiMD, con la rete e la "
          "telemetria spente, anche se chi lancia ne porta altre")
    if not bene:
        print(f"      atteso {atteso}\n      visto  {visto}\n      {out.strip()}")


# Una cartella rotta non ferma la notte: il documento sano dopo di lei si lavora, e il riepilogo si scrive
GUIDA_NOTTE = r"""
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import notte
notte.lancia = lambda script, *a, registro: (True, "")
notte.notte(Path(sys.argv[2]))
"""


def cartelle(lavoro):
    rotta = lavoro / "a-rotto"
    (rotta / "_raw").mkdir(parents=True)
    (rotta / "a.pdf").write_bytes(b"%PDF-1.4\n")
    (rotta / "_raw" / "capitoli.json").write_text("<<<<<<< HEAD\n{}\n", encoding="utf-8")
    sana = lavoro / "b-buono"
    (sana / "_raw" / "mineru-ocr").mkdir(parents=True)
    (sana / "b.pdf").write_bytes(b"%PDF-1.4\n")
    (sana / "testo.md").write_text("x\n", encoding="utf-8")
    (sana / "_raw" / "mappa.json").write_text("{}", encoding="utf-8")
    (sana / "_raw" / "mineru-ocr" / "middle_json.json").write_text("{}", encoding="utf-8")


def riepilogo(lavoro):
    """Il riepilogo dell'ultimo giro: notte-<data>-<ora>.md, uno per giro."""
    tutti = sorted(lavoro.glob("notte-*.md"), key=lambda f: f.stat().st_mtime)
    return tutti[-1] if tutti else lavoro / "nessun-riepilogo.md"


with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "a-rotto: la cartella non si legge (ValueError: _raw/capitoli.json non si legge (JSONDecodeError" in testo and "| b-buono | verifica |" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una cartella rotta va fra gli errori, e il documento sano si lavora")
    if not bene:
        print(f"      uscita {r.returncode}\n      {(r.stdout + r.stderr).decode('utf-8', 'replace').strip()[-800:]}")

# --solo si scrive con lo spazio, come dice l'uso: notte.py si lancia come programma, con la riga di comando,
# ma i passi non partono - subprocess.run e' sostituito - e la verifica vera non gira
GUIDA_CLI = r"""
import runpy, subprocess, sys
class Esito:
    returncode, stdout, stderr = 0, "", ""
subprocess.run = lambda *a, **k: Esito()
programma = sys.argv[1] + "/notte.py"
sys.argv = ["notte.py"] + sys.argv[2:]
runpy.run_path(programma, run_name="__main__")
"""


def notte_cli(lavoro, *altro):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CLI, str(QUI), str(lavoro), *altro],
                       capture_output=True, env=env)
    f = riepilogo(lavoro)
    return r, (f.read_text(encoding="utf-8") if f.exists() else "")


with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    r, testo = notte_cli(lavoro, "--solo", "b-buono")
    bene = (r.returncode == 0 and "| b-buono | verifica |" in testo and "a-rotto" not in testo
            and "della sola cartella b-buono" in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "--solo con lo spazio lavora la sola cartella nominata, e il campione lo dice")
    if not bene:
        print(f"      uscita {r.returncode}\n      {(r.stdout + r.stderr).decode('utf-8', 'replace').strip()[-800:]}")
    # un secondo giro dello stesso giorno non cancella il riepilogo del primo
    r, testo = notte_cli(lavoro, "--solo", "b-buono")
    bene = r.returncode == 0 and len(list(lavoro.glob("notte-*.md"))) == 2
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un secondo giro dello stesso giorno scrive il suo riepilogo, e il primo resta")
    if not bene:
        print(f"      riepiloghi {sorted(f.name for f in lavoro.glob('notte-*.md'))}")

# due giri nello stesso secondo: il secondo riepilogo prende un numero in coda, e il primo resta
GUIDA_STESSO_SECONDO = GUIDA_NOTTE.replace("import notte", "import notte, datetime" + chr(10)
    + "class Fermo(datetime.datetime):" + chr(10)
    + "    @classmethod" + chr(10)
    + "    def now(cls, tz=None): return datetime.datetime(2026, 1, 1, 22, 0, 0)" + chr(10)
    + "notte.datetime.datetime = Fermo")
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    for _ in range(2):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_STESSO_SECONDO, str(QUI), str(lavoro)], capture_output=True, env=env)
    nomi = sorted(f.name for f in lavoro.glob("notte-*.md"))
    bene = r.returncode == 0 and nomi == ["notte-2026-01-01-220000-2.md", "notte-2026-01-01-220000.md"]
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "due giri nello stesso secondo scrivono due riepiloghi, il secondo con un numero in coda")
    if not bene:
        print("      " + str(nomi) + " " + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# --solo con un nome che non e' una cartella del lavoro lo dice nel riepilogo, ed esce con 1
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    r, testo = notte_cli(lavoro, "--solo", "b-buon")
    bene = r.returncode == 1 and "--solo b-buon: non e' una cartella documento" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "--solo con un nome che non c'e' lo dice nel riepilogo, ed esce con 1")
    if not bene:
        print(f"      uscita {r.returncode}\n      {testo[-400:]}")

# --solo con la barra finale lavora la cartella; un nome vuoto o «..» lo dice ed esce con 1
for solo, uscita in (("b-buono/", 0), ("", 1), ("..", 1), ("_controllo", 1)):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t) / "lavoro"
        cartelle(lavoro)
        (lavoro / "_controllo").mkdir()
        r, testo = notte_cli(lavoro, "--solo", solo)
        bene = r.returncode == uscita and (("| b-buono | verifica |" in testo) if uscita == 0 else "non e' una cartella documento" in testo)
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + f"--solo {solo!r}: " + ("lavora la cartella" if uscita == 0 else "lo dice ed esce con 1"))
        if not bene:
            print(f"      uscita {r.returncode}" + chr(10) + "      " + testo[-300:])

# una cartella con due PDF va fra gli errori del riepilogo
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "c-due").mkdir()
    (lavoro / "c-due" / "x.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "c-due" / "y.pdf").write_bytes(b"%PDF-1.4")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "c-due: la cartella non si legge" in testo and "ci sono 2 PDF" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una cartella con due PDF va fra gli errori del riepilogo")
    if not bene:
        print("      " + testo[-400:])

# la stima dell'errore che sfugge conta anche gli errori del campione corretti poi con una regola generale
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "b-buono" / "_raw" / "stato-verifica.json").write_text(json.dumps(
        {"riga": "verificato", "campione": {"estratti": 50, "rivisti": 50, "errori": 0, "corretti": 3}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "errori trovati: 3 (di cui 3 corretti" in testo and "sotto il 14.78%" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "la stima dell'errore che sfugge conta gli errori del campione corretti con una regola")
    if not bene:
        print("      " + testo[-400:])

# e quelli che la persona ha trovato e corretto; e dice quante voci ha guardato l'assistente, nelle due parti del campione
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "b-buono" / "_raw" / "stato-verifica.json").write_text(json.dumps(
        {"riga": "verificato", "campione": {"estratti": 60, "rivisti": 60, "errori": 0, "corretti": 1, "corretti_dalla_persona": 3, "dall_assistente": 20,
                                            "giudici_estratti": 10, "giudici_rivisti": 10, "giudici_corretti_dalla_persona": 2, "giudici_dall_assistente": 4}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and "Elementi confermati rivisti: 60 (20 dall'assistente, 40 da una persona); errori trovati: 4 (di cui 1 corretti poi con una "
            "regola generale, 3 corretti poi dalla persona). " in testo and "sotto il 14.61%" in testo
            and "Chiusure dei giudici del campione riviste: 10 di 10 (4 dall'assistente, 6 da una persona); errori trovati: 2 (di cui 2 corretti poi dalla persona)." in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "la stima dell'errore che sfugge conta anche gli errori che la persona ha trovato e corretto, e dice quante voci ha guardato l'assistente")
    if not bene:
        print("      " + testo[-700:])

# le chiusure dei giudici del campione si contano a parte: la stima dell'errore che sfugge alle letture resta sugli
# elementi confermati, e le chiusure dei giudici hanno la loro
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "b-buono" / "_raw" / "stato-verifica.json").write_text(json.dumps(
        {"riga": "in corso", "campione": {"estratti": 50, "rivisti": 50, "errori": 0, "corretti": 0, "giudici_estratti": 10,
                                          "giudici_rivisti": 10, "giudici_errori": 1, "giudici_corretti": 0}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and "| 50 / 50 · giudici 10 / 10 |" in testo and "errori trovati: 0." in testo
            and "Chiusure dei giudici del campione riviste da una persona: 10 di 10; errori trovati: 1." in testo
            and "l'errore delle chiusure dei giudici è sotto il" in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "le chiusure dei giudici del campione si contano a parte, con la loro stima")
    if not bene:
        print("      " + testo[-600:])

# un PDF sciolto il cui nome comincia con «_» resta dov'e', e il riepilogo lo dice
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "_bozza.pdf").write_bytes(b"%PDF-1.4")
    (lavoro / "._nome.pdf").write_bytes(b"%PDF-1.4")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and "_bozza.pdf`: il nome comincia con" in testo and (lavoro / "_bozza.pdf").exists()
            and not (lavoro / "_bozza").exists() and "._nome.pdf`: il nome comincia con" in testo
            and (lavoro / "._nome.pdf").exists() and not (lavoro / "._nome").exists())
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un PDF sciolto il cui nome comincia con «_» resta dov'e', e il riepilogo lo dice")
    if not bene:
        print("      " + testo[-400:])

# un capitoli.json con le sezioni senza le pagine: l'errore nomina il file e la forma; la stima dice chi resta fuori
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    libro = lavoro / "c-libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "c.pdf").write_bytes(b"%PDF-1.4")
    (libro / "01-a.md").write_text("x" + chr(10), encoding="utf-8")
    (libro / "_raw" / "capitoli.json").write_text(json.dumps({"01-a": "1-9"}), encoding="utf-8")
    (lavoro / "b-buono" / "_raw" / "stato-verifica.json").write_text(json.dumps({"riga": "in corso", "campione": {"rivisti": 2, "estratti": 2}}),
                                                                     encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and "_raw/capitoli.json: ogni sezione vuole un oggetto con le sue pagine" in testo
            and "La stima non conta 1 cartelle che non si leggono" in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un elenco con le sezioni senza le pagine si dice per nome, e la stima dice chi resta fuori")
    if not bene:
        print("      " + testo[-600:])

# un PDF sciolto va nella sua cartella, e il riepilogo lo dice
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "c-sciolto.pdf").write_bytes(b"%PDF-1.4")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and (lavoro / "c-sciolto" / "c-sciolto.pdf").exists() and not (lavoro / "c-sciolto.pdf").exists()
            and "c-sciolto.pdf -> c-sciolto/" in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un PDF sciolto va nella sua cartella, e il riepilogo lo dice")
    if not bene:
        print("      " + str(sorted(p.name for p in lavoro.iterdir())) + " " + testo[-400:])

# una coda scritta come elenco di coppie e' un errore, come per il mattino
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "b-buono" / "testo.md").unlink()
    (lavoro / "b-buono" / "_raw" / "capitoli-coda.json").write_text(json.dumps([["02-b", "10-20"]]), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "non e' un elenco di sezioni" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una coda scritta come elenco di coppie e' un errore")
    if not bene:
        print("      " + testo[-400:])

# un articolo con testo.md si lavora anche con un capitoli.json rimasto rotto
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "b-buono" / "_raw" / "capitoli.json").write_text("<<<<<<< HEAD" + chr(10) + "{}" + chr(10), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "non si legge" not in testo and "| b-buono | verifica |" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un articolo con testo.md si lavora anche con un capitoli.json rimasto rotto")
    if not bene:
        print("      " + testo[-400:])

# un figlio stampa un percorso con «ł» anche su Windows, dove con -I ignorerebbe PYTHONIOENCODING
GUIDA_FIGLIO = r'''
import io, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import notte
f = Path(sys.argv[2]) / "stampa.py"
f.write_text("print(chr(0x142))" + chr(10), encoding="utf-8")
ok, out = notte.lancia(str(f), registro=io.StringIO())
print("figlio:", ok, chr(0x142) in out)
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FIGLIO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    bene = r.returncode == 0 and "figlio: True True" in out
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un figlio della notte stampa un carattere fuori da cp1252")
    if not bene:
        print("      " + out.strip()[-400:])

# una sezione gia' convertita con un altro nome non torna in coda: si riconosce dalle pagine; e un PDF con
# l'estensione in maiuscolo e' un PDF
GUIDA_INDICE = r'''
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import notte
notte.capitoli_da_indice = lambda pdf: {"01-introduction": "25-82", "02-methods": "83-140"}
notte.pagine_pdf = lambda pdf: 300
print(json.dumps([[n, p] for _, n, p in notte.documenti_di(Path(sys.argv[2]))]))
'''
with tempfile.TemporaryDirectory() as t:
    libro = Path(t) / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "LIBRO.PDF").write_bytes(b"%PDF-1.4")
    (libro / "01-introduzione.md").write_text("x" + chr(10), encoding="utf-8")
    (libro / "_raw" / "capitoli.json").write_text(json.dumps({"01-introduzione": {"pagine": "25-82"}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_INDICE, str(QUI), str(libro)], capture_output=True, env=env)
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    bene = visto == [["01-introduzione", "25-82"], ["02-methods", "83-140"]]
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una sezione gia' convertita con un altro nome non torna in coda, e un .PDF e' un PDF")
    if not bene:
        print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# un passo fallito con una barra di avanzamento nelle ultime righe non sposta le colonne della tabella; e la
# durata conta anche i giorni
GUIDA_BARRA = r"""
import datetime, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import notte
ore = [datetime.datetime(2026, 1, 1, 22, 0), datetime.datetime(2026, 1, 2, 23, 0)]
class Orologio(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return ore.pop(0) if len(ore) > 1 else ore[0]
notte.datetime.datetime = Orologio
notte.lancia = lambda script, *a, registro: (False, "100%|#####| 5/5") if script == "pdf2md.py" else (True, "")
notte.notte(Path(sys.argv[2]))
"""
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "b-buono" / "_raw" / "mappa.json").unlink()
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BARRA, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    riga = next((x for x in testo.splitlines() if x.startswith("| b-buono |")), "")
    celle = len(riga.replace(chr(92) + "|", "").split("|")) - 2
    bene = r.returncode == 0 and celle == 6 and "(1500 minuti)" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una barra di avanzamento non sposta le colonne, e la durata conta i giorni")
    if not bene:
        print(f"      uscita {r.returncode}; celle {celle}; riga {riga!r}\n      {testo[:300]!r}\n      "
              f"{(r.stdout + r.stderr).decode('utf-8', 'replace').strip()[-400:]}")

# uno stato della verifica che non ha la forma attesa e' uno stato rotto: va fra gli errori
for stato_rotto, che in ("[]", "non e' un oggetto"), ('{"campione": []}', "campione non e' un oggetto"), \
        ('{"riga": 5}', "riga non e' un testo"), ('{"campione": {"rivisti": "3"}}', "un conteggio e' un testo"), \
        ('{"campione": {"rivisti": 2, "errori": 5}}', "gli errori superano i rivisti"), \
        ('{"campione": {"rivisti": 2, "corretti": "1"}}', "un corretto e' un testo"), \
        ('{"campione": {"rivisti": 2, "errori": 0, "corretti": 5}}', "i corretti superano i rivisti"), \
        ('{"campione": {"rivisti": 3.5}}', "un conteggio ha i decimali"), ('{"campione": {"rivisti": true}}', "un conteggio e' un vero"), \
        ('{"campione": {"giudici_rivisti": 1, "giudici_errori": 2}}', "gli errori dei giudici superano le loro riviste"), \
        ('{"campione": {"giudici_estratti": "10"}}', "un conteggio dei giudici e' un testo"), \
        ('{"campione": {"rivisti": 1, "dall_assistente": 2}}', "le voci dell'assistente superano le riviste"), \
        ('{"campione": {"giudici_rivisti": 1, "giudici_dall_assistente": 2}}', "le voci dell'assistente superano le riviste dei giudici"), \
        ('{"campione": {"rivisti": 2, "errori": 1, "corretti_dalla_persona": 2}}', "gli errori, con quelli corretti dalla persona, superano i rivisti"), \
        ('{"rilettura": []}', "rilettura non e' un oggetto"), ('{"rilettura": {"letti": "3"}}', "un conteggio della rilettura e' un testo"):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t) / "lavoro"
        cartelle(lavoro)
        shutil.rmtree(lavoro / "a-rotto")
        (lavoro / "b-buono" / "_raw" / "stato-verifica.json").write_text(stato_rotto, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(lavoro))
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTTE, str(QUI), str(lavoro)], capture_output=True, env=env)
        f = riepilogo(lavoro)
        testo = f.read_text(encoding="utf-8") if f.exists() else ""
        bene = r.returncode == 0 and "stato della verifica illeggibile" in testo
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + f"uno stato in cui {che} va fra gli errori, e il riepilogo si scrive")
        if not bene:
            print(f"      uscita {r.returncode}\n      {(r.stdout + r.stderr).decode('utf-8', 'replace').strip()[-800:]}")

# il limite dell'errore su un archivio grande si calcola, e vale quanto con i conti esatti dove questi reggono
r = subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import sys; sys.path.insert(0, sys.argv[1]); import notte; "
                    "print(round(notte.limite_superiore(2, 100), 6), round(notte.limite_superiore(200, 2000), 4), "
                    "round(notte.limite_superiore(300, 3000), 4))", str(QUI)],
                   capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
visti = r.stdout.decode("utf-8", "replace").split()
bene = r.returncode == 0 and visti[:2] == ["0.061619", "0.1117"] and len(visti) == 3 and 0.10 < float(visti[2]) < 0.12
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il limite dell'errore si calcola anche con 3000 rivisti e 300 errori")
if not bene:
    print(f"      visti {visti}\n      {r.stderr.decode('utf-8', 'replace').strip()[-400:]}")

# un PDF sciolto che non si sposta (aperto in un altro programma) va fra gli errori, e la notte prosegue
GUIDA_APERTO = GUIDA_NOTTE.replace("import notte", "import notte, pathlib" + chr(10)
    + "_rinomina = pathlib.Path.rename" + chr(10)
    + "def rinomina(self, d):" + chr(10)
    + "    if self.name == 'sciolto.pdf': raise PermissionError('aperto in un altro programma')" + chr(10)
    + "    return _rinomina(self, d)" + chr(10)
    + "pathlib.Path.rename = rinomina" + chr(10)
    + "_togli = pathlib.Path.rmdir" + chr(10)
    + "def togli(self, volte=[]):" + chr(10)
    + "    volte.append(1)" + chr(10)
    + "    if len(volte) == 1: raise PermissionError('la cartella vuota si rifiuta una volta')" + chr(10)
    + "    return _togli(self)" + chr(10)
    + "pathlib.Path.rmdir = togli")
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t) / "lavoro"
    cartelle(lavoro)
    shutil.rmtree(lavoro / "a-rotto")
    (lavoro / "sciolto.pdf").write_bytes(b"%PDF-1.4")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_APERTO, str(QUI), str(lavoro)], capture_output=True, env=env)
    f = riepilogo(lavoro)
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    # la notte dopo l'altro programma lo tiene per un istante solo
    r2 = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_APERTO.replace("if self.name == 'sciolto.pdf':", "if self.name == 'sciolto.pdf' and not sys.argv[3:] and not sys.argv.append(1):"),
                         str(QUI), str(lavoro)], capture_output=True, env=env)
    bene = (r.returncode == 0 and "sciolto.pdf`: non si mette nella sua cartella" in testo and "| b-buono | verifica |" in testo
            and r2.returncode == 0 and (lavoro / "sciolto" / "sciolto.pdf").exists() and not (lavoro / "sciolto.pdf").exists())
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un PDF sciolto che non si sposta va fra gli errori, senza doppioni, e la notte prosegue; tenuto per un istante solo, si sposta")
    if not bene:
        print("      uscita " + str(r.returncode) + "; " + (r.stdout + r.stderr).decode("utf-8", "replace").strip()[-600:])

# la forma dello stato accetta uno stato vero, come lo scrive verifica.py
r = subprocess.run([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import notte; "
                    "print(notte.forma_dello_stato({'data': '2026-01-01', 'elementi': 10, 'punti_aperti': 0, 'riga': 'verificato', "
                    "'campione': {'estratti': 5, 'rivisti': 5, 'errori': 0, 'corretti': 0}}), notte.forma_dello_stato({}))", str(QUI)],
                   capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
bene = r.stdout.decode("utf-8", "replace").split() == ["True", "True"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "uno stato nella forma che scrive verifica.py, e uno stato vuoto, sono accettati")

print(f"PROVE DI NOTTE: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

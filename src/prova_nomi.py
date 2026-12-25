#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di nomi.py applica: una rinomina che si ferma a meta' si vede, e si finisce.

Perche' esiste. applica rinomina la cartella e il PDF, e poi rigenera index.md e testo.md con il nome
nuovo: se la rigenerazione fallisce, il documento resta a meta' - index.md porta il nome vecchio del
PDF -, e al giro dopo, con il nome gia' a posto, nulla dice che manca un passo: lo dice il segno
che applica lascia finche' la rigenerazione non riesce. La prova copia nomi.py e luoghi.py in una
cartella temporanea, accanto a un pdf2md.py finto che la prima volta fallisce e la seconda scrive un
segno; lancia applica due volte e guarda che cosa dice e che cosa resta. Poi i casi di un lotto: una
riga finita e una a meta', un errore di rinomina in una riga dopo, un refuso nella colonna cartella,
una riga senza cartella, una cartella con due PDF, una cartella su due righe, e una colonna cartella
che non nomina una cartella del lavoro. E le prove di proponi su scheda.json, da cui pdf2md prende titolo,
autori, DOI e nome d'arrivo di index.md: i dati di Crossref di un altro lavoro restano fuori, e una scheda
che go.py ha gia' scritto resta com'e'.
nomi.py importa pypdfium2: la prova gli da' un modulo finto, perche' applica non apre il PDF. E dove la libreria vera c'e',
che cio' che nomi.py legge del PDF lo lasci libero: go.py lo rinomina subito dopo, e su Windows un file aperto non si sposta.
Una cartella che un altro programma tiene aperta: se la lascia entro poco la rinomina si fa, se la tiene resta tutto com'era.

Uso:  python -I prova_nomi.py        esce con 1 se una prova non passa
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import persona  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []

GUIDA = r"""
import os, runpy, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
src = sys.argv[1]
sys.argv = ["nomi.py", "applica", sys.argv[2]]
runpy.run_path(os.path.join(src, "nomi.py"), run_name="__main__")
"""

FALLISCE = "import sys\nsys.exit(1)\n"
RIESCE = "import sys\nfrom pathlib import Path\n(Path(sys.argv[1]).parent / 'rigenerato.txt').write_text('si')\n"


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio)


def scrivi_nomi(lavoro, cartella, nome):
    with open(lavoro / "nomi.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["cartella", "nome_proposto"], delimiter=";")
        w.writeheader()
        w.writerow({"cartella": cartella, "nome_proposto": nome})


with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    src, lavoro = T / "src", T / "lavoro"
    src.mkdir()
    for f in ("nomi.py", "luoghi.py", "persona.py", "scritture.py"):
        shutil.copy(QUI / f, src / f)
    doc = lavoro / "AMR.243"
    doc.mkdir(parents=True)
    (doc / "AMR.243.pdf").write_bytes(b"%PDF-1.4\n")
    (doc / "testo.md").write_text("x\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))

    (src / "pdf2md.py").write_text(FALLISCE, encoding="utf-8")
    scrivi_nomi(lavoro, "AMR.243", "rossi-2020-prova")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    nuova = lavoro / "rossi-2020-prova"
    esito("una rigenerazione che fallisce lascia il segno e lo dice: rinomina a meta', uscita 1",
          r.returncode == 1 and "RINOMINE A META'" in out and (nuova / "_raw" / "rinomina-da-finire.txt").exists(),
          f"uscita {r.returncode}\n      {out.strip()[-600:]}")

    (src / "pdf2md.py").write_text(RIESCE, encoding="utf-8")
    # nomi.csv resta com'e': e' il rimedio che il messaggio promette, «rilanciare nomi.py applica»
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("rilanciando applica con nomi.csv invariato, il passo mancato si rifa' e il segno se ne va",
          r.returncode == 0 and (nuova / "rigenerato.txt").exists()
          and not (nuova / "_raw" / "rinomina-da-finire.txt").exists(),
          f"uscita {r.returncode}\n      {out.strip()[-600:]}")

# Un lotto: pdf2md finto che fallisce sulle cartelle per cui c'e' un file fallisci-<nome> accanto a lui
SELETTIVO = ("import sys" + chr(10) + "from pathlib import Path" + chr(10) + "p = Path(sys.argv[1])" + chr(10)
             + "if (Path(__file__).parent / ('fallisci-' + p.parent.name)).exists():" + chr(10) + "    sys.exit(1)" + chr(10)
             + "(p.parent / 'rigenerato.txt').write_text('si')" + chr(10))


def lotto(T):
    src, lavoro = T / "src", T / "lavoro"
    src.mkdir()
    for f in ("nomi.py", "luoghi.py", "persona.py", "scritture.py"):
        shutil.copy(QUI / f, src / f)
    (src / "pdf2md.py").write_text(SELETTIVO, encoding="utf-8")
    for vecchio in ("AMR.1", "AMR.2"):
        (lavoro / vecchio).mkdir(parents=True)
        (lavoro / vecchio / (vecchio + ".pdf")).write_bytes(b"%PDF-1.4")
        (lavoro / vecchio / "testo.md").write_text("x", encoding="utf-8")
    with open(lavoro / "nomi.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["cartella", "nome_proposto"], delimiter=";")
        w.writeheader()
        w.writerow({"cartella": "AMR.1", "nome_proposto": "bianchi-2020-x"})
        w.writerow({"cartella": "AMR.2", "nome_proposto": "rossi-2020-y"})
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    return src, lavoro, env


with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (src / "fallisci-rossi-2020-y").write_text("")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    (src / "fallisci-rossi-2020-y").unlink()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("in un lotto con una riga finita e una a meta', il rilancio con nomi.csv invariato finisce la seconda",
          r.returncode == 0 and (lavoro / "rossi-2020-y" / "rigenerato.txt").exists()
          and not (lavoro / "rossi-2020-y" / "_raw" / "rinomina-da-finire.txt").exists(),
          "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (src / "fallisci-bianchi-2020-x").write_text("")
    # la rinomina del PDF della seconda riga non si puo' fare; il PDF si chiama zz.pdf, perche' la cartella
    # rossi-2020-y.pdf venga prima nell'ordine: il programma deve prendere il file, non la cartella
    persona.riprova((lavoro / "AMR.2" / "AMR.2.pdf").rename, lavoro / "AMR.2" / "zz.pdf")
    (lavoro / "AMR.2" / "rossi-2020-y.pdf").mkdir()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("un errore di rinomina in una riga dopo non nasconde la rinomina a meta' di una riga prima",
          r.returncode == 1 and "RINOMINE A META'" in out and "AMR.1 -> bianchi-2020-x" in out
          and "AMR.2 -> rossi-2020-y: la cartella ha gia' il nome nuovo, il PDF no" in out,
          "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# Un refuso nella colonna cartella non prende la cartella di un altro documento
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "rossi-2020-x").mkdir()
    (lavoro / "rossi-2020-x" / "altro.pdf").write_bytes(b"%PDF-1.4")
    with open(lavoro / "nomi.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["cartella", "nome_proposto"], delimiter=";")
        w.writeheader()
        w.writerow({"cartella": "AMR.9", "nome_proposto": "rossi-2020-x"})
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una cartella scritta male non prende la cartella di un altro documento: nessuna rinomina",
          r.returncode == 1 and "Nessuna rinomina fatta" in out and (lavoro / "rossi-2020-x" / "altro.pdf").exists(),
          "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# Una riga senza nessuna delle due cartelle si ferma nei controlli, prima di toccare qualcosa
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    with open(lavoro / "nomi.csv", "a", encoding="utf-8", newline="") as h:
        h.write("AMR.7;verdi-2020-z" + chr(13) + chr(10))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una riga senza cartella ferma il giro prima di cominciare, e lo dice",
          r.returncode == 1 and "AMR.7: la cartella non c'e'" in out and (lavoro / "AMR.1").exists()
          and "Traceback" not in out, "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# Una cartella con due PDF si ferma nei controlli: quale sia l'articolo non lo dice l'ordine dei nomi
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "AMR.1" / "a-supplemento.pdf").write_bytes(b"%PDF-1.4")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una cartella con due PDF ferma il giro prima di cominciare, e lo dice",
          r.returncode == 1 and "ci sono 2 PDF" in out and (lavoro / "AMR.1" / "AMR.1.pdf").exists(),
          "uscita " + str(r.returncode) + "; " + out.strip()[-600:])


def righe_nomi(lavoro, righe):
    with open(lavoro / "nomi.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["cartella", "nome_proposto"], delimiter=";")
        w.writeheader()
        for c, n in righe:
            w.writerow({"cartella": c, "nome_proposto": n})


# Una cartella su due righe: la prima la rinominerebbe, la seconda la cercherebbe invano dopo una rinomina
# gia' fatta. Si ferma nei controlli, prima di toccare qualcosa
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    righe_nomi(lavoro, [("AMR.1", "bianchi-2020-x"), ("AMR.1", "bianchi-2020-y")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una cartella su due righe ferma il giro prima di cominciare, e lo dice",
          r.returncode == 1 and "Nessuna rinomina fatta" in out and "su due righe" in out
          and (lavoro / "AMR.1" / "AMR.1.pdf").exists() and "Traceback" not in out,
          "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# La colonna cartella nomina una cartella del lavoro: «..», un percorso o una cella vuota si fermano nei controlli
for cartella in ("..", "", "AMR.1/sotto", "AMR.1.", "AMR.1 "):
    with tempfile.TemporaryDirectory() as t:
        src, lavoro, env = lotto(Path(t))
        righe_nomi(lavoro, [(cartella, "verdi-2020-z")])
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        esito(f"la colonna cartella '{cartella}' ferma il giro prima di cominciare, e lo dice",
              r.returncode == 1 and "Nessuna rinomina fatta" in out and "nome di una cartella del lavoro" in out
              and "Traceback" not in out, "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# La stessa cartella scritta con maiuscole diverse: su un disco che non le distingue e' la stessa, e si ferma
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    righe_nomi(lavoro, [("AMR.1", "bianchi-2020-x"), ("amr.1", "bianchi-2020-y")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("la stessa cartella scritta con maiuscole diverse su due righe ferma il giro prima di cominciare",
          r.returncode == 1 and "Nessuna rinomina fatta" in out and "su due righe" in out
          and (lavoro / "AMR.1" / "AMR.1.pdf").exists() and "Traceback" not in out,
          "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# La cartella che un altro programma non lascia rinominare, e il PDF, a cartella gia' rinominata: il messaggio dice com'e' rimasta la riga, e il
# rilancio la finisce
GUIDA_TENUTO = GUIDA.replace("import os, runpy, sys, types", "import os, pathlib, runpy, sys, types" + chr(10)
    + "_rinomina = pathlib.Path.rename" + chr(10)
    + "def rinomina(self, d):" + chr(10)
    + "    if self.TENUTO(): raise PermissionError('aperto in un altro programma')" + chr(10)
    + "    return _rinomina(self, d)" + chr(10)
    + "pathlib.Path.rename = rinomina")
for tenuto, detto, resta in (("is_dir", "la rinomina non si fa, e niente e' cambiato", ["AMR.1", "AMR.1.pdf", "_raw", "testo.md"]),
                             ("is_file", "la cartella ha gia' il nome nuovo, il PDF no", ["bianchi-2020-x", "AMR.1.pdf", "_raw", "_raw/rinomina-da-finire.txt", "testo.md"])):
    with tempfile.TemporaryDirectory() as t:
        src, lavoro, env = lotto(Path(t))
        righe_nomi(lavoro, [("AMR.1", "bianchi-2020-x")])
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TENUTO.replace("TENUTO", tenuto), str(src), str(lavoro)], capture_output=True, env=env)
        out, cart = (r.stdout + r.stderr).decode("utf-8", "replace"), lavoro / resta[0]
        rimasto = sorted(x.relative_to(cart).as_posix() for x in cart.rglob("*"))
        r2 = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
        nuova = lavoro / "bianchi-2020-x"
        esito(f"{detto}: il messaggio lo dice, e il rilancio finisce la rinomina",
              r.returncode == 1 and f"AMR.1 -> bianchi-2020-x: {detto} (PermissionError" in out and "rilanciando nomi.py applica" in out and rimasto == sorted(resta[1:])
              and r2.returncode == 0 and (nuova / "bianchi-2020-x.pdf").is_file() and (nuova / "rigenerato.txt").exists() and not (lavoro / "AMR.1").exists()
              and not (nuova / "_raw" / "rinomina-da-finire.txt").exists(), "uscita " + str(r.returncode) + "; " + out.strip()[-600:] + str(rimasto) + r2.stdout.decode("utf-8", "replace")[-300:])


# Un altro programma tiene davvero aperta la cartella, con un file suo, per un secondo da quando la rinomina comincia: poi la lascia, e si fa
def lascia_dopo(tenuto, segno: Path, secondi: float) -> None:
    fine = time.monotonic() + 60
    while not segno.exists() and time.monotonic() < fine:
        time.sleep(0.01)
    time.sleep(secondi)
    tenuto.close()


with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    righe_nomi(lavoro, [("AMR.1", "bianchi-2020-x")])
    altro = threading.Thread(target=lascia_dopo, args=(open(lavoro / "AMR.1" / "testo.md", "rb"), lavoro / "AMR.1" / "_raw" / "rinomina-da-finire.txt", 1))
    altro.start()
    # e il PDF, a cartella rinominata, si rifiuta due volte
    due_volte = GUIDA_TENUTO.replace("if self.TENUTO():", "if self.is_file() and len(sys.argv.append(1) or sys.argv) < 6:")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", due_volte, str(src), str(lavoro)], capture_output=True, env=env)
    altro.join()
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una cartella che un altro programma tiene aperta per un secondo si rinomina appena la lascia, e la riga e' finita",
          r.returncode == 0 and (lavoro / "bianchi-2020-x" / "bianchi-2020-x.pdf").is_file() and (lavoro / "bianchi-2020-x" / "rigenerato.txt").exists()
          and not (lavoro / "AMR.1").exists() and "RINOMINE A META'" not in out, "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# Il nome nuovo di una riga e' la colonna cartella di un'altra: le rinomine si incrocerebbero, e si ferma nei controlli
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    righe_nomi(lavoro, [("AMR.1", "amr.2"), ("AMR.2", "rossi-2020-y")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("il nome nuovo di una riga uguale alla cartella di un'altra ferma il giro prima di cominciare",
          r.returncode == 1 and "Nessuna rinomina fatta" in out and "si incrocerebbero" in out
          and (lavoro / "AMR.1" / "AMR.1.pdf").exists(), "uscita " + str(r.returncode) + "; " + out.strip()[-600:])

# Una rinomina che cambia le sole maiuscole si fa: su un disco che non le distingue la cartella e' la stessa
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    persona.riprova((lavoro / "AMR.2").rename, lavoro / "Rossi-2020-y")
    persona.riprova((lavoro / "Rossi-2020-y" / "AMR.2.pdf").rename, lavoro / "Rossi-2020-y" / "Rossi-2020-y.pdf")
    righe_nomi(lavoro, [("Rossi-2020-y", "rossi-2020-y")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una rinomina che cambia le sole maiuscole si fa", r.returncode == 0 and "rossi-2020-y" in os.listdir(lavoro)
          and "esiste gia'" not in out and "RINOMINE A META'" not in out and "Traceback" not in out,
          "uscita " + str(r.returncode) + "; " + str(os.listdir(lavoro)) + " " + out.strip()[-400:])

# la colonna cartella scritta con maiuscole diverse da quelle del disco: la cartella si rinomina lo stesso
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    persona.riprova((lavoro / "AMR.2").rename, lavoro / "Rossi-2020-y")
    persona.riprova((lavoro / "Rossi-2020-y" / "AMR.2.pdf").rename, lavoro / "Rossi-2020-y" / "Rossi-2020-y.pdf")
    righe_nomi(lavoro, [("rossi-2020-y" if os.path.normcase("A") == "a" else "Rossi-2020-y", "rossi-2020-y")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("con la colonna cartella in minuscolo e la cartella in maiuscolo sul disco, la cartella si rinomina",
          r.returncode == 0 and "rossi-2020-y" in os.listdir(lavoro) and "Rossi-2020-y" not in os.listdir(lavoro),
          "uscita " + str(r.returncode) + "; " + str(os.listdir(lavoro)) + " " + out.strip()[-400:])

# nomi.csv salvato in ANSI, o con una riga senza tutte le colonne: un messaggio, non un errore di Python
for nome_caso, contenuto, perche in (("salvato in ANSI", "cartella;nome_proposto" + chr(10) + "AMR.2;m\xfcller-2020-y" + chr(10),
                                      "non e' in UTF-8"),
                                     ("con una riga senza la colonna del nome", "cartella;nome_proposto" + chr(10) + "AMR.2" + chr(10),
                                      "righe senza tutte le colonne")):
    with tempfile.TemporaryDirectory() as t:
        src, lavoro, env = lotto(Path(t))
        (lavoro / "nomi.csv").write_bytes(contenuto.encode("cp1252"))
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        esito(f"nomi.csv {nome_caso}: un messaggio, e nessuna cartella toccata",
              r.returncode != 0 and "Da correggere in nomi.csv" in out and perche in out and "Traceback" not in out
              and "AMR.2" in os.listdir(lavoro),
              "uscita " + str(r.returncode) + "; " + out.strip()[-400:])

# la colonna cartella che nomina un file del lavoro: un messaggio, non un errore di Python
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "note.txt").write_text("x", encoding="utf-8")
    righe_nomi(lavoro, [("note.txt", "rossi-2020-x")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("la colonna cartella che nomina un file: un messaggio, senza un errore di Python",
          r.returncode != 0 and "la colonna cartella vuole il nome di una cartella del lavoro" in out and "Traceback" not in out,
          "uscita " + str(r.returncode) + "; " + out[-300:])

# un nome con «ł» stampato su un tubo non ferma il programma: l'uscita e' in UTF-8
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "nomi.csv").unlink()
    codice = GUIDA.replace('runpy.run_path(os.path.join(src, "nomi.py"), run_name="__main__")',
                           'try:' + chr(10) + '    runpy.run_path(os.path.join(src, "nomi.py"), run_name="__main__")' + chr(10)
                           + 'except SystemExit:' + chr(10) + '    pass' + chr(10) + "print(chr(0x142) + 'ukasiewicz')")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", codice, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("dopo l'avvio di nomi.py, un nome con «ł» si stampa su un tubo", r.returncode == 0 and chr(0x142) + "ukasiewicz" in out, out[-300:])

# il nome nuovo e' quello di un'altra cartella che esiste gia': applica si ferma prima di toccare qualcosa
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "rossi-2020-x").mkdir()
    righe_nomi(lavoro, [("AMR.2", "rossi-2020-x")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("il nome nuovo di un'altra cartella che esiste gia' ferma applica, senza toccare niente",
          r.returncode != 0 and "esiste gia' una cartella 'rossi-2020-x'" in out and "AMR.2" in os.listdir(lavoro)
          and (lavoro / "AMR.2" / "AMR.2.pdf").exists(), "uscita " + str(r.returncode) + "; " + out[-300:])

# una riga la cui cartella non c'e', con il nome nuovo di un documento gia' a posto: la riga si dice
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "rossi-2020-x").mkdir()
    (lavoro / "rossi-2020-x" / "rossi-2020-x.pdf").write_bytes(b"%PDF-1.4")
    righe_nomi(lavoro, [("AMR.9", "rossi-2020-x")])
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una riga che risulta gia' fatta perche' la sua cartella non c'e' piu' si dice",
          r.returncode == 0 and "AMR.9: la cartella non c'e' piu'" in out and "AMR.2" in os.listdir(lavoro),
          "uscita " + str(r.returncode) + "; " + out[-300:])

# applica senza nomi.csv lo dice a parole
with tempfile.TemporaryDirectory() as t:
    src, lavoro, env = lotto(Path(t))
    (lavoro / "nomi.csv").unlink()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(src), str(lavoro)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("applica senza nomi.csv lo dice, senza un errore di Python",
          r.returncode != 0 and "manca nomi.csv" in out and "Traceback" not in out, "uscita " + str(r.returncode) + "; " + out[-300:])

# proponi tiene accanto un nomi.csv che c'era gia', con le correzioni della persona
GUIDA_CONSERVA = r'''
import sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import nomi
f = Path(sys.argv[2]) / "nomi.csv"
f.write_text("cartella;nome_proposto" + chr(10) + "AMR.1;rossi-2020-microcanali" + chr(10), encoding="utf-8")
vera, tentativi = Path.replace, []
def tenuto(self, d):
    tentativi.append(1)
    if len(tentativi) < 3:
        raise PermissionError("nomi.csv aperto in un altro programma")
    return vera(self, d)
Path.replace = tenuto
nomi.conserva_nomi(f)
print([g.name[:5] for g in Path(sys.argv[2]).iterdir()], f.exists())
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CONSERVA, str(QUI), t], capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    copie = [g for g in Path(t).glob("nomi-*.csv") if "rossi-2020-microcanali" in g.read_text(encoding="utf-8")]
    esito("proponi tiene accanto il nomi.csv di prima, con le correzioni, anche se un altro programma lo tiene per un istante", r.returncode == 0 and len(copie) == 1
          and "AVVISO - nomi.csv c'era gia'" in out, out[-300:])

# proponi e scheda.json, da cui pdf2md prende titolo, autori, DOI e nome d'arrivo di index.md, e editore.py il DOI:
# i dati di Crossref di un altro lavoro restano fuori, con la nota in nomi.csv, e una scheda che go.py ha gia'
# scritto non perde niente e non prende il DOI che go.py ha scartato. Il DOI e Crossref sono finti: dalla prova
# non esce niente. Per ogni cartella: il DOI che trova_doi trova, il titolo che Crossref da' (None: non risponde),
# la scheda che c'e' gia' (None: nessuna)
QUESTO = "Heat transfer in rectangular microchannels"
ALTRO = "Corrosion of steel bridges in marine environments"
DI_GO = {"nome_originale": "arrivo.pdf", "doi": "10.1000/questo",
         "crossref": {"autori": ["Anna Rossi"], "titolo": QUESTO, "rivista": "J. Prova", "anno": "2020"}}
SCARTATO = {"nome_originale": "arrivo.pdf", "doi": None}
CASI = {"AMR.1": ("10.1000/altro", ALTRO, SCARTATO), "AMR.2": ("10.1000/altro", ALTRO, None),
        "AMR.3": ("10.1000/questo", QUESTO, None), "AMR.4": (None, None, DI_GO),
        "AMR.5": ("10.1000/questo", None, DI_GO), "AMR.6": ("10.1000/altro", None, SCARTATO),
        "AMR.7": ("10.1000/questo", QUESTO, DI_GO)}
GUIDA_PROPONI = r'''
import csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import nomi
lavoro = Path(sys.argv[2])
casi = json.loads(sys.argv[3])
cartella_ora = []
def trova_doi(cartella, pdf):
    cartella_ora[:] = [cartella.name]  # proponi chiede a Crossref il DOI della cartella che ha appena letto
    return casi[cartella.name][0]
def crossref(doi):
    titolo = casi[cartella_ora[0]][1]
    return {"title": [titolo], "author": [{"given": "Luca", "family": "Bianchi"}],
            "issued": {"date-parts": [[2019]]}} if titolo else None
nomi.trova_doi, nomi.crossref = trova_doi, crossref
for c, (doi, titolo, scheda) in casi.items():
    (lavoro / c / "_raw").mkdir(parents=True)
    (lavoro / c / (c + ".pdf")).write_bytes(b"%PDF-1.4")
    (lavoro / c / "index.md").write_text("# " + sys.argv[4] + chr(10), encoding="utf-8")
    (lavoro / c / "testo.md").write_text("x", encoding="utf-8")
    if scheda is not None:
        (lavoro / c / "_raw" / "scheda.json").write_text(json.dumps(scheda), encoding="utf-8")
nomi.proponi(lavoro)
with open(lavoro / "nomi.csv", encoding="utf-8-sig", newline="") as h:
    note = {r["cartella"]: r["note"] for r in csv.DictReader(h, delimiter=";")}
schede = {c: json.loads((lavoro / c / "_raw" / "scheda.json").read_text(encoding="utf-8")) for c in casi}
print("ESITO " + json.dumps({"note": note, "schede": schede}))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PROPONI, str(QUI), t, json.dumps(CASI), QUESTO],
                       capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    riga = next((x for x in out.splitlines() if x.startswith("ESITO ")), "")
    e = json.loads(riga[6:]) if riga else {"note": {}, "schede": {}}
    s = {c: e["schede"].get(c, {}) for c in CASI}
    dettaglio = "uscita " + str(r.returncode) + "; " + out[-600:]
    esito("proponi: con i dati di Crossref di un altro lavoro la scheda resta com'era, con doi null, e nomi.csv lo dice",
          r.returncode == 0 and s["AMR.1"] == SCARTATO and "ATTENZIONE" in e["note"].get("AMR.1", ""), dettaglio)
    esito("proponi: con i dati di Crossref di un altro lavoro e senza scheda, la scheda nasce senza DOI e senza Crossref",
          r.returncode == 0 and s["AMR.2"].get("doi", "manca") is None and "crossref" not in s["AMR.2"]
          and "ATTENZIONE" in e["note"].get("AMR.2", ""), dettaglio)
    esito("proponi: senza scheda, con i dati di Crossref di questo documento la scheda nasce con il DOI e i dati",
          r.returncode == 0 and s["AMR.3"].get("doi") == "10.1000/questo"
          and (s["AMR.3"].get("crossref") or {}).get("titolo") == QUESTO
          and "ATTENZIONE" not in e["note"].get("AMR.3", ""), dettaglio)
    esito("proponi: se trova_doi non trova il DOI che go.py ha trovato, la scheda di go.py non perde DOI e dati",
          r.returncode == 0 and s["AMR.4"] == DI_GO, dettaglio)
    esito("proponi: con Crossref che non risponde, la scheda di go.py non perde i dati di Crossref",
          r.returncode == 0 and s["AMR.5"] == DI_GO, dettaglio)
    esito("proponi: con Crossref che non risponde, la scheda di go.py non prende il DOI che go.py ha scartato",
          r.returncode == 0 and s["AMR.6"] == SCARTATO, dettaglio)
    esito("proponi: con i dati di Crossref che coincidono, la scheda di go.py tiene il nome d'arrivo del PDF",
          r.returncode == 0 and s["AMR.7"] == DI_GO, dettaglio)

# un DOI con le parentesi: quelle che si chiudono dentro di lui sono sue, quella che lo racchiude no
GUIDA_DOI = """import json, sys, types
sys.modules["pypdfium2"] = types.ModuleType("pypdfium2")
sys.path.insert(0, sys.argv[1])
import nomi
print(json.dumps([(nomi.DOI_RE.search(t) or [None, None])[1] for t in json.loads(sys.argv[2])]))
"""
TESTI_DOI = {"doi:10.1016/S0017-9310(02)00180-0, 2002": "10.1016/S0017-9310(02)00180-0", "(10.1000/182)": "10.1000/182",
             "(doi 10.1016/0017-9310(80)90177-5).": "10.1016/0017-9310(80)90177-5", "10.1021/acs.jpcb.7b01234 and": "10.1021/acs.jpcb.7b01234",
             "10.1002/(SICI)1097-0118(199604)21:4": "10.1002/(SICI)1097-0118(199604)21:4", "nessuno": None}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOI, str(QUI), json.dumps(list(TESTI_DOI))], capture_output=True)
try:
    avuti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    avuti = None
esito("un DOI con le parentesi si legge intero, e la parentesi che lo racchiude resta fuori", avuti == list(TESTI_DOI.values()),
      str(avuti) + r.stderr.decode("utf-8", "replace")[-400:])

# cio' che nomi.py legge del PDF prima che la cartella nasca, con la libreria vera: due pagine, la seconda senza testo
GUIDA_PDF = """import json, sys
from pathlib import Path
try:
    import pypdfium2.raw
except ImportError:
    sys.exit(print("manca"))
sys.path.insert(0, sys.argv[1])
import nomi
pdf = Path(sys.argv[2])
letto = [nomi.doi_nel_pdf(pdf)[0], *nomi.pagine_senza_testo(pdf)]
nomi.persona.riprova(pdf.rename, pdf.with_name("altro.pdf"))
print(json.dumps(letto))
"""


def pdf_di_due_pagine() -> bytes:
    testo = "BT /F1 12 Tf 72 700 Td (doi 10.1000/182) Tj ET"
    pagina = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 6 0 R >> >>{} >>"
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>", pagina.format(" /Contents 5 0 R"), pagina.format(""),
               f"<< /Length {len(testo)} >>" + chr(10) + "stream" + chr(10) + testo + chr(10) + "endstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, posti = "%PDF-1.4" + chr(10), []
    for n, o in enumerate(oggetti, 1):
        posti.append(len(out))
        out += f"{n} 0 obj" + chr(10) + o + chr(10) + "endobj" + chr(10)
    inizio = len(out)
    out += f"xref{chr(10)}0 {len(oggetti) + 1}{chr(10)}0000000000 65535 f {chr(10)}" + "".join(f"{x:010d} 00000 n {chr(10)}" for x in posti)
    return (out + f"trailer{chr(10)}<< /Size {len(oggetti) + 1} /Root 1 0 R >>{chr(10)}startxref{chr(10)}{inizio}{chr(10)}%%EOF{chr(10)}").encode("latin-1")


with tempfile.TemporaryDirectory() as t:
    (Path(t) / "uno.pdf").write_bytes(pdf_di_due_pagine())
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PDF, str(QUI), str(Path(t) / "uno.pdf")], capture_output=True)
    visto = r.stdout.decode("utf-8", "replace").strip()
    if visto == "manca":
        print("nota  la lettura del PDF non si prova: a questo Python manca pypdfium2")
    else:
        esito("il DOI e le pagine senza testo si leggono dal PDF, e poi il PDF e' libero: si rinomina subito",
              r.returncode == 0 and visto == '["10.1000/182", 1, 2]' and (Path(t) / "altro.pdf").is_file(), visto + r.stderr.decode("utf-8", "replace")[-600:])

print(f"PROVE DI NOMI: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

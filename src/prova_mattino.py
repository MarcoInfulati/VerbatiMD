#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di mattino.py: che cosa conta come chiuso dai giudici, e che cosa dicono le misure dei giudici.

Perche' esiste. Il file del mattino dice alla persona quanti punti hanno chiuso i giudici, e quindi
quanti ne puo' annullare: giudici.py li firma «giudici 3/3», e contano solo quelli dei punti di oggi.
Dice anche se i giudici sbagliano insieme sulle prove con errori inseriti, cioe' se possono chiudere
punti. La prova prepara in una cartella temporanea un documento, lancia mattino.py e cerca nel file
che scrive la riga della tabella o la misura. Le prove: un punto chiuso dai giudici e uno da una
persona; una riga di un punto che non c'e' piu'; --giudici nella forma dell'uso, con lo spazio; una
prova su cui i tre sbagliano insieme, che deve dire DA GUARDARE, e un punto vero, che non conta; un
giro che non c'e' e uno con esito.json rotto, che lo dicono senza togliere il file; uno stato rotto e
un errore a meta' del documento, che lasciano una riga sola; le correzioni della rilettura da approvare e i
paragrafi da rileggere, che senza punti aperti tengono il documento fra quelli da guardare; e che uno stato
e' rotto per il mattino quando lo e' per la notte.

Uso:  python -I prova_mattino.py        esce con 1 se una prova non passa
"""
import csv
import datetime
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []


def caso(nome, chi, chiusi):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        raw = lavoro / "doc" / "_raw"
        raw.mkdir(parents=True)
        (raw / "verifica.json").write_text(json.dumps(
            {"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
        with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=["id", "esito", "chi"], delimiter=";")
            w.writeheader()
            w.writerow({"id": "P1", "esito": "ok", "chi": chi})
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(lavoro))
        r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro)], capture_output=True, env=env)
        f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
        testo = f.read_text(encoding="utf-8") if f.exists() else ""
        bene = r.returncode == 0 and f"| doc | 0 | {chiusi} |" in testo
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + nome)
        if not bene:
            print(f"      uscita {r.returncode}\n      {(r.stdout + r.stderr).decode('utf-8', 'replace').strip()}")


caso("un punto chiuso da tre giudici conta fra i chiusi dai giudici", "giudici 3/3", 1)
caso("un punto chiuso da una persona non conta fra i chiusi dai giudici", "Persona Uno", 0)


# un documento senza punti aperti ma con errori del campione non corretti: il mattino non dice «Niente», e nomina le voci
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (raw / "stato-verifica.json").write_text(json.dumps(
        {"campione": {"estratti": 30, "rivisti": 30, "errori": 2, "corretti": 0, "errori_id": ["c1", "c2"]},
         "simboli_da_confermare": 0, "riga": "in corso"}), encoding="utf-8")
    with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
        csv.DictWriter(h, fieldnames=["id", "esito", "chi"], delimiter=";").writeheader()
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro)], capture_output=True, env=env)
    f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and "Niente:" not in testo and "2 errori trovati dalla persona" in testo
            and "`c1`, `c2`" in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "errori del campione non corretti, senza punti aperti: il mattino li "
          "dice dove guardare, e non scrive «Niente»")
    if not bene:
        print(f"      uscita {r.returncode}\n{testo[-800:]}{(r.stdout + r.stderr).decode('utf-8', 'replace')[-400:]}")

# --giudici si scrive con lo spazio, come dice l'uso
with tempfile.TemporaryDirectory() as t:
    lavoro, giro = Path(t) / "lavoro", Path(t) / "giro"
    lavoro.mkdir()
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([{"vero": False, "unanime": "md ok", "verita": "md ok"}]),
                                                 encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro), "--giudici", str(giro)],
                       capture_output=True, env=env)
    f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "## Le misure dei giudici" in testo and "1 prove, unanimi sbagliate 0" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "--giudici con lo spazio porta nel file le misure dei giudici")
    if not bene:
        print(f"      uscita {r.returncode}\n      {(r.stdout + r.stderr).decode('utf-8', 'replace').strip()[-600:]}")

# uno stato rotto non toglie il file del mattino: il documento dice stato illeggibile
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (raw / "stato-verifica.json").write_text("[]", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro)], capture_output=True, env=env)
    f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and "| doc | stato illeggibile" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "uno stato rotto non toglie il file del mattino: il documento dice stato illeggibile")

# un errore a meta' del documento non lascia una riga doppia nella tabella
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "pagina": 1}]}),
                                       encoding="utf-8")   # manca la nota: l'errore arriva dopo la riga della tabella
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro)], capture_output=True, env=env)
    f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = r.returncode == 0 and testo.count("| doc |") == 1 and "| doc | stato illeggibile" in testo
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un errore a meta' del documento lascia una riga sola, stato illeggibile")

def mattino(lavoro, *altro):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro), *altro],
                       capture_output=True, env=env)
    f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
    return r.returncode, (f.read_text(encoding="utf-8") if f.exists() else ""), (r.stdout + r.stderr).decode("utf-8", "replace")


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio[-600:])


# una riga del registro di un punto che non c'e' piu' resta come storia, e non conta fra i chiusi di oggi
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps(
        {"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
    with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["id", "esito", "chi"], delimiter=";")
        w.writeheader()
        w.writerow({"id": "P1", "esito": "ok", "chi": "giudici 3/3"})
        w.writerow({"id": "P9", "esito": "ok", "chi": "giudici 3/3"})
    rc, testo, out = mattino(lavoro)
    esito("la riga di un punto che non c'e' piu' non conta fra i chiusi dai giudici", rc == 0 and "| doc | 0 | 1 |" in testo,
          out + testo)

# le misure dei giudici: tre che sbagliano insieme su una prova dicono DA GUARDARE; un punto vero non e' una prova
with tempfile.TemporaryDirectory() as t:
    lavoro, giro = Path(t) / "lavoro", Path(t) / "giro"
    lavoro.mkdir()
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([
        {"vero": False, "unanime": "md ok", "verita": "md diverso"},
        {"vero": False, "unanime": "md ok", "verita": "md ok"},
        {"vero": True, "unanime": "md ok"}]), encoding="utf-8")
    rc, testo, out = mattino(lavoro, "--giudici", str(giro))
    esito("una prova su cui i tre sbagliano insieme dice DA GUARDARE, e un punto vero non conta fra le prove",
          rc == 0 and "2 prove, unanimi sbagliate 1" in testo and "DA GUARDARE" in testo, out + testo)

# un giro che non c'e', o con esito.json rotto, lo dice nella sua riga, e il file del mattino si scrive
with tempfile.TemporaryDirectory() as t:
    lavoro, giro = Path(t) / "lavoro", Path(t) / "giro"
    lavoro.mkdir()
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text("<<<<<<< HEAD" + chr(10) + "[]" + chr(10), encoding="utf-8")
    rc, testo, out = mattino(lavoro, "--giudici", str(giro) + "," + str(Path(t) / "manca"))
    esito("un giro con esito.json rotto e uno che non c'e' lo dicono, e il file del mattino si scrive",
          rc == 0 and "`giro`: `_segreto/esito.json` illeggibile" in testo and "la cartella non c'e'" in testo,
          out + testo)

# due punti che differiscono solo nelle cifre sono due differenze, due gruppi; il testo del .md non porta «\|»
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": [
        {"id": "P1", "tipo": "testo", "nota": "B legge 12,5, C legge 12,6", "pagina": 1, "md": "a | b"},
        {"id": "P2", "tipo": "testo", "nota": "B legge 47,1, C legge 41,1", "pagina": 2, "md": "c"}]}), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("due punti che differiscono solo nelle cifre stanno in due gruppi, e il .md si mostra com'e'",
          rc == 0 and testo.count("— 1 punto:") == 2 and "B legge 47,1" in testo and "`a | b`" in testo, out + testo)
    (raw / "stato-verifica.json").write_text(json.dumps({"riga": "verificato il 2026-01-01; una verifica successiva ha trovato 2 punti"}), encoding="utf-8")
    _, verificato, _ = mattino(lavoro)
    esito("i punti che una verifica successiva ha trovato in un documento verificato si elencano, e si dice che resta verificato",
          "Il documento resta verificato" in verificato and verificato.count("— 1 punto:") == 2 and "resta verificato" not in testo, verificato)

# un documento mai verificato ha la sua riga, e il file non dice che tutto e' chiuso; un apice inverso nel testo
# del .md non chiude il codice
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "nuovo" ).mkdir()
    (lavoro / "nuovo" / "nuovo.pdf").write_bytes(b"%PDF-1.4")
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": [
        {"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1, "md": "il comando `ls` elenca"}]}), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("un documento mai verificato ha la sua riga, e il testo con un apice inverso sta fra due delimitatori",
          rc == 0 and "| nuovo | mai verificato |" in testo and "`` il comando `ls` elenca ``" in testo, out + testo)
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "nuovo").mkdir()
    rc, testo, out = mattino(lavoro)
    esito("con un solo documento, mai verificato, il file non dice che tutti i punti sono chiusi",
          rc == 0 and "1 documenti non sono ancora verificati" in testo, out + testo)

# un documento con lo stato illeggibile: il file non dice che tutto e' chiuso; e una virgola in coda a --giudici
# non fa contare la cartella da cui si lancia
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}),
                                       encoding="utf-8")
    (raw / "stato-verifica.json").write_text("[]", encoding="utf-8")
    rc, testo, out = mattino(lavoro, "--giudici", str(lavoro / "manca") + ",")
    esito("un documento illeggibile: il file dice che i suoi punti non sono qui, e una virgola in coda non conta",
          rc == 0 and "1 documenti non si leggono" in testo and "- ``" not in testo, out + testo)

# un esito che verifica.py non sa applicare lascia il punto aperto anche nel file del mattino; la regola e' la stessa
# di verifica.esito_valido
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": i, "tipo": "testo", "nota": "n" + i, "pagina": 1}
                                                              for i in ("P1", "P2", "P3")]}), encoding="utf-8")
    with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["id", "prima", "dopo", "esito", "chi"], delimiter=";")
        w.writeheader()
        w.writerow({"id": "P1", "esito": "okk"})
        w.writerow({"id": "P2", "esito": "correggi"})
        w.writerow({"id": "P3", "esito": "ok"})
    rc, testo, out = mattino(lavoro)
    esito("un esito che verifica.py non sa applicare lascia il punto aperto nel file del mattino",
          rc == 0 and "| doc | 2 |" in testo, out + testo)
GUIDA_REGOLA = r'''
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import mattino, verifica
casi = [{"esito": e, "prima": p, "dopo": d} for e in ("ok", "OK", "originale", "correggi", "okk", "", "no", "x")
        for p in ("", "a") for d in ("", "b")]
print(json.dumps(all(mattino.esito_valido(r) == verifica.esito_valido(r) for r in casi)))
'''
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_REGOLA, str(QUI)], capture_output=True, env=env)
esito("la regola degli esiti del mattino e' quella di verifica.py", r.stdout.decode("utf-8", "replace").strip().endswith("true"),
      (r.stdout + r.stderr).decode("utf-8", "replace"))

# una sezione di un libro, in coda, senza il suo verifica-<sezione>.json ha la sua riga; e gli apici inversi nel testo
# e nella proposta non chiudono il codice
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica-01-a.json").write_text(json.dumps({"punti": [
        {"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1, "md": "il codice ``a`` qui",
         "proposta": {"dopo": "il comando `ls`"}}]}), encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    (lavoro / "libro" / "01-a.md").write_text("x" + chr(10), encoding="utf-8")  # una sezione convertita ha il suo .md
    (raw / "capitoli-coda.json").write_text(json.dumps({"02-b": "10-20"}), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("una sezione in coda senza verifica ha la sua riga, e gli apici inversi non chiudono il codice",
          rc == 0 and "| libro / 02-b | mai verificato |" in testo and "``` il codice ``a`` qui ```" in testo
          and "`` il comando `ls` ``" in testo, out + testo)

# una sezione di capitoli.json senza il suo .md non e' una sezione, come per la notte; un capitoli-coda.json e un
# registro con i marcatori di un conflitto si dicono illeggibili
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "articolo" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "articolo" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-prova": {"pagine": "1-2"}}), encoding="utf-8")
    raw2 = lavoro / "libro" / "_raw"
    raw2.mkdir(parents=True)
    (raw2 / "verifica-01-a.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}),
                                             encoding="utf-8")
    (raw2 / "capitoli-coda.json").write_text("<<<<<<< HEAD" + chr(10) + "{}" + chr(10), encoding="utf-8")
    raw3 = lavoro / "doc2" / "_raw"
    raw3.mkdir(parents=True)
    (lavoro / "doc2" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (raw3 / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
    (raw3 / "registro.csv").write_text("id;esito;chi" + chr(10) + "<<<<<<< HEAD" + chr(10) + "P1;;" + chr(10) + "=======" + chr(10)
                                       + "P1;ok;giudici 3/3" + chr(10) + ">>>>>>> altro" + chr(10), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("una sezione senza il suo .md non conta; i file con i marcatori di un conflitto si dicono illeggibili",
          rc == 0 and "articolo / 01-prova" not in testo and "`libro/_raw/capitoli-coda.json`" in testo
          and "| doc2 | stato illeggibile" in testo, out + testo)

# un elenco di sezioni che non si legge, o che non e' un oggetto JSON, si nomina sempre, anche con punti da
# guardare altrove; un documento con testo.md si lavora intero, e la sua coda non da' sezioni
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "a-doc" / "_raw").mkdir(parents=True)
    (lavoro / "a-doc" / "_raw" / "verifica.json").write_text(
        json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "libro" / "01-a.md").write_text("x" + chr(10), encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    (raw / "verifica-01-a.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (raw / "capitoli-coda.json").write_text("<<<<<<< HEAD" + chr(10) + json.dumps({"02-b": "10-20"}) + chr(10) + ">>>>>>> x"
                                            + chr(10), encoding="utf-8")
    (lavoro / "art" / "_raw").mkdir(parents=True)
    (lavoro / "art" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (lavoro / "art" / "_raw" / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (lavoro / "art" / "_raw" / "capitoli-coda.json").write_text(json.dumps({"01-x": "1-5"}), encoding="utf-8")
    (lavoro / "x" / "_raw").mkdir(parents=True)
    (lavoro / "x" / "_raw" / "capitoli-coda.json").write_text(json.dumps("ab"), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("un elenco di sezioni illeggibile si nomina sempre, e la coda di un documento con testo.md non conta",
          rc == 0 and "`libro/_raw/capitoli-coda.json`" in testo and "`x/_raw/capitoli-coda.json`" in testo
          and "art / 01-x" not in testo and "x / a" not in testo and "documenti non si leggono" not in testo, out + testo)

# un separatore di Unicode in un campo del registro non spezza la riga; la nota del punto si legge in codice
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica.json").write_text(json.dumps({"punti": [
        {"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1},
        {"id": "P2", "tipo": "formula", "nota": "solo nel PDF: 'x_{1} + y'  solo nel .md: 'x" + chr(92) + "_{1} + y'", "pagina": 2}]}),
        encoding="utf-8")
    (raw / "registro.csv").write_text("id;md;esito;chi" + chr(10) + "P1;a" + chr(0x2028) + "b;ok;giudici 3/3" + chr(10)
                                      + "P2;c;;" + chr(10), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("un separatore di Unicode nel registro non riapre un punto, e la nota si legge in codice",
          rc == 0 and "| doc | 1 | 1 |" in testo and "`solo nel PDF: 'x_{1} + y'  solo nel .md: 'x" + chr(92) + "_{1} + y'`" in testo,
          out + testo)

# una chiusura dei giudici si annulla con il comando, che cancella anche la loro data
with tempfile.TemporaryDirectory() as t:
    rc, testo, out = mattino(Path(t))
    esito("il mattino dice il comando che annulla una chiusura dei giudici, e che toglie anche `quando`",
          rc == 0 and "`revisione.py annulla <pdf> --id <punto> --chi \"Nome\" --perche \"...\"`" in testo
          and "toglie `esito`, `chi` e `quando`" in testo and "Il registro non si apre a mano per annullare" in testo,
          out + testo[:900])

# un documento con testo.md e senza verifica.json e' mai verificato, anche con un verifica-<sezione>.json rimasto
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "art" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "art" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (raw / "verifica-vecchia.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("un documento con testo.md senza verifica.json e' mai verificato, anche con una sezione rimasta",
          rc == 0 and "| art | mai verificato |" in testo and "art / vecchia" not in testo, out + testo)
with tempfile.TemporaryDirectory() as t:
    (Path(t) / ".lettore").mkdir()
    rc, testo, out = mattino(Path(t))
    esito("una cartella che comincia con «.» non e' un documento per il mattino", rc == 0 and ".lettore" not in testo, out + testo)

# in un libro una sezione che la notte non lavora piu' non conta; uno stato fuori forma e' illeggibile
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "libro" / "01-a.md").write_text("x" + chr(10), encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    (raw / "verifica-01-a.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (raw / "stato-verifica-01-a.json").write_text(json.dumps({"campione": {"rivisti": "3"}}), encoding="utf-8")
    (raw / "verifica-99-vecchia.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}),
                                                 encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("in un libro una sezione che la notte non lavora non conta, e uno stato fuori forma e' illeggibile",
          rc == 0 and "99-vecchia" not in testo and "| libro / 01-a | stato illeggibile" in testo, out + testo)

# uno stato con gli errori oltre i rivisti, o con la riga che non e' un testo, e' illeggibile; un documento senza
# sezioni e senza verifica.json e' mai verificato, anche con un verifica-<sezione>.json rimasto
for stato_rotto in ({"campione": {"rivisti": 2, "errori": 5}}, {"riga": 5, "campione": {"rivisti": 1, "estratti": 3}}):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        raw = lavoro / "doc" / "_raw"
        raw.mkdir(parents=True)
        (lavoro / "doc" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
        (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
        (raw / "stato-verifica.json").write_text(json.dumps(stato_rotto), encoding="utf-8")
        rc, testo, out = mattino(lavoro)
        esito(f"lo stato {json.dumps(stato_rotto)} e' illeggibile, come per la notte", rc == 0 and "| doc | stato illeggibile" in testo,
              out + testo)
# un documento senza punti aperti che aspetta la persona per le correzioni della rilettura, o i lettori: il mattino lo nomina; di uno
# verificato, o che ha un campione e che nessuno ha cominciato a rileggere, no
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    for nome, stato in {"da-approvare": {"rilettura": {"paragrafi": 40, "letti": 23, "da_chiedere": 17}},
                        "da-rileggere": {"rilettura": {"paragrafi": 40, "letti": 10, "da_chiedere": 0}},
                        "con-un-campione": {"rilettura": {"paragrafi": 40, "letti": 0, "da_chiedere": 0}, "campione": {"estratti": 30, "rivisti": 30}},
                        "col-campione-e-un-lettore": {"rilettura": {"paragrafi": 41, "letti": 0, "da_chiedere": 0, "aspettano_l_altro": 41}, "campione": {"estratti": 30, "rivisti": 30}},
                        "finito": {"riga": "verificato il 2026-01-01", "rilettura": {"paragrafi": 40, "letti": 5, "da_chiedere": 0}, "campione": {"estratti": 30, "rivisti": 30}}}.items():
        raw = lavoro / nome / "_raw"
        raw.mkdir(parents=True)
        (lavoro / nome / "testo.md").write_text("x" + chr(10), encoding="utf-8")
        (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
        (raw / "stato-verifica.json").write_text(json.dumps({"riga": "in corso", "simboli_da_confermare": 0, **stato}), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    dove = testo.split("## Dove guardare")[-1]
    esito("un documento senza punti aperti con correzioni della rilettura da approvare, o paragrafi da rileggere, si nomina in «Dove guardare», e la tabella dice quanti "
          "paragrafi sono riletti; uno verificato, o che si chiude con il campione, no",
          rc == 0 and "| da-approvare | 0 | 0 | 0 | 0 di 0 | 23 di 40 |" in testo and "Niente:" not in testo
          and "- **rilettura** — 17 correzioni già scritte, da approvare" in dove.split("### da-approvare")[-1].split("###")[0]
          and "- **rilettura** — 30 paragrafi su 40 non hanno ancora le due letture sulle pagine" in dove.split("### da-rileggere")[-1]
          and "- **rilettura** — 41 paragrafi su 41 non hanno" in dove.split("### col-campione-e-un-lettore")[-1].split("###")[0]
          and "con-un-campione" not in dove and "finito" not in dove, out + testo)

# chi ha guardato il campione: gli errori trovati dall'assistente non si dicono della persona; e uno stato che la notte dice fuori forma lo e'
# anche qui
for campione, atteso in (({"estratti": 5, "rivisti": 5, "errori": 2, "dall_assistente": 5}, "2 errori trovati in 5 voci riviste (5 dall'assistente, 0 da una persona)"),
                         ({"estratti": 3, "rivisti": 1, "errori": 0, "dall_assistente": 2}, "| doc | stato illeggibile")):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        raw = lavoro / "doc" / "_raw"
        raw.mkdir(parents=True)
        (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
        (raw / "stato-verifica.json").write_text(json.dumps({"riga": "in corso", "campione": campione}), encoding="utf-8")
        rc, testo, out = mattino(lavoro)
        esito(f"il campione {json.dumps(campione)}, con le voci guardate dall'assistente, da' {atteso!r}", rc == 0 and atteso in testo and "dalla persona" not in testo, out + testo)

# le chiusure dei giudici del campione si mostrano a parte; con i loro errori oltre le loro riviste lo stato e'
# illeggibile
for campione, atteso in (({"rivisti": 30, "estratti": 30, "giudici_rivisti": 3, "giudici_estratti": 10},
                          "| doc | 0 | 0 | — | 30 di 30 · giudici 3 di 10 |"),
                         ({"rivisti": 30, "estratti": 30}, "| doc | 0 | 0 | — | 30 di 30 |"),
                         ({"rivisti": 30, "estratti": 30, "giudici_rivisti": 1, "giudici_errori": 2, "giudici_estratti": 10},
                          "| doc | stato illeggibile")):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        raw = lavoro / "doc" / "_raw"
        raw.mkdir(parents=True)
        (lavoro / "doc" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
        (raw / "verifica.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
        (raw / "stato-verifica.json").write_text(json.dumps({"riga": "in corso", "campione": campione}), encoding="utf-8")
        rc, testo, out = mattino(lavoro)
        esito(f"il campione {json.dumps(campione)} si mostra come {atteso!r}", rc == 0 and atteso in testo, out + testo)
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (raw / "verifica-99-vecchia.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("un documento senza sezioni e senza verifica.json e' mai verificato", rc == 0 and "| libro | mai verificato |" in testo,
          out + testo)

# un libro con sezioni non mostra un verifica.json del libro intero; un libro con un elenco che non si legge non mostra
# sezioni e non e' «mai verificato»; una chiusura dei giudici annullata non conta fra le chiuse
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "libro" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "libro" / "01-a.md").write_text("x" + chr(10), encoding="utf-8")
    (raw / "capitoli.json").write_text(json.dumps({"01-a": {"pagine": "1-9"}}), encoding="utf-8")
    (raw / "verifica-01-a.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
    raw2 = lavoro / "rotto" / "_raw"
    raw2.mkdir(parents=True)
    (raw2 / "capitoli-coda.json").write_text("<<<<<<< HEAD" + chr(10), encoding="utf-8")
    (raw2 / "verifica-99-tolta.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}),
                                                 encoding="utf-8")
    raw3 = lavoro / "doc" / "_raw"
    raw3.mkdir(parents=True)
    (lavoro / "doc" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (raw3 / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
    (raw3 / "registro.csv").write_text("id;esito;chi;commento" + chr(10) + "P1;;giudici 3/3;non e' giusto" + chr(10), encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("un libro con sezioni non mostra il libro intero; un elenco illeggibile non da' sezioni ne' «mai verificato»; "
          "una chiusura annullata non conta", rc == 0 and "| libro | " not in testo and "| libro / 01-a |" in testo
          and "99-tolta" not in testo and "| rotto | mai verificato" not in testo and "`rotto/_raw/capitoli-coda.json`" in testo
          and "| doc | 1 | 0 |" in testo, out + testo)

# un capitoli.json con le sezioni senza pagine: la notte non lo lavora, e il mattino lo nomina fra le cartelle che la
# notte non lavora; un titolo sottolineato nel registro non e' un conflitto; un punto senza testo del .md non mostra
# due apici
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "l.pdf").write_bytes(b"%PDF-1.4")
    (libro / "01-a.md").write_text("x" + chr(10), encoding="utf-8")
    (libro / "_raw" / "capitoli.json").write_text(json.dumps({"01-a": "1-9"}), encoding="utf-8")
    (libro / "_raw" / "verifica-01-a.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}),
                                                       encoding="utf-8")
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "d.pdf").write_bytes(b"%PDF-1.4")
    (doc / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (doc / "_raw" / "verifica.json").write_text(json.dumps({"punti": [{"id": "P2", "tipo": "testo", "nota": "n", "pagina": 1}]}),
                                                encoding="utf-8")
    (doc / "_raw" / "registro.csv").write_text("id;md;esito" + chr(10) + 'P1;"Titolo' + chr(10) + '=======";ok' + chr(10) + "P2;;" + chr(10),
                                               encoding="utf-8")
    rc, testo, out = mattino(lavoro)
    esito("sezioni senza pagine: una cartella che la notte non lavora; un titolo sottolineato non e' un conflitto; "
          "un punto senza testo non mostra due apici",
          rc == 0 and "`libro/_raw/capitoli.json`" in testo and "| libro / 01-a |" not in testo and "| doc | 1 |" in testo
          and "``" not in testo.split("Dove guardare")[-1], out + testo)
    esito("«Dove guardare» manda le risposte al controllo in chat, l'annullamento di una chiusura e di un testo approvato ai loro comandi, e a mano "
          "nel registro niente", "nel controllo in chat" in testo and "Il registro non si scrive a mano, né con un foglio di calcolo" in testo
          and "colonna `esito`" not in testo and "Una chiusura si annulla con `revisione.py annulla`" in testo
          and "`riscrivi.py annulla`" in testo, testo[-1500:])

# un registro che non e' nella forma che i programmi riscrivono: il file del mattino dice il file e la ragione
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (lavoro / "doc" / "testo.md").write_text("x" + chr(10), encoding="utf-8")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "tipo": "testo", "nota": "n", "pagina": 1}]}), encoding="utf-8")
    (raw / "registro.csv").write_text('id;esito;chi;"mia' + chr(10) + 'nota"' + chr(10) + "P1;ok;Persona Due;da rileggere"
                                      + chr(10), encoding="utf-8-sig")
    rc, testo, out = mattino(lavoro)
    riga_doc = [x for x in testo.split(chr(10)) if x.startswith("| doc |")]
    esito("un registro con una colonna che i programmi non scrivono, dal nome su due righe: il documento e' illeggibile, e "
          "la riga della tabella dice il file e la ragione, restando una riga sola",
          rc == 0 and len(riga_doc) == 1 and "stato illeggibile (ValueError: registro.csv porta colonne" in riga_doc[0]
          and "(mia nota)" in riga_doc[0] and riga_doc[0].endswith("| | | |"), out + testo)

# il mattino annuncia i soli file che i programmi scrivono: un file di note della persona nella cartella del controllo
# nessun programma lo scrive, e chi lo cercasse dal mattino troverebbe note che nessuno aggiorna
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "_controllo").mkdir()
    (lavoro / "_controllo" / "note-della-persona.md").write_text(
        "# Le note della persona\n\n## doc — controllo-doc-1.json\n\n- `p:P1` (sbagliato: «x») — una\n- `c:C1` (corretto) — due\n",
        encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro))
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "mattino.py"), str(lavoro)], capture_output=True, env=env)
    f = lavoro / f"mattino-{datetime.date.today().isoformat()}.md"
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    bene = (r.returncode == 0 and bool(testo) and "note della persona" not in testo.lower()
            and "note-della-persona.md" not in testo)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "il mattino non annuncia le note della persona, che nessun programma scrive piu'")

print(f"PROVE DI MATTINO: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

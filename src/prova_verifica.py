#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di verifica.py: la riga della verifica in index.md.

Perche' esiste. La riga che la verifica scrive in index.md porta il nome di chi ha visto, testo libero
scritto dalla persona: usato come modello di sostituzione, una barra rovescia diventa un gruppo o un
errore, e la verifica si ferma dopo aver scritto una parte dei suoi file. La prova chiama
Verifica.aggiorna_indice su un index.md in una cartella temporanea, con un nome che porta barre
rovesce, e confronta la riga scritta con l'atteso. verifica.py vuole pypdfium2: la prova gli da' un
modulo finto, perche' aggiorna_indice non apre il PDF.
Le altre prove: l'etichetta nella lingua che index.md usa gia', un capitolo con la riga e uno senza, un
capitolo che index.md non porta, un index.md senza posto per la riga, un titolo del sommario che
comincia come la riga della verifica, un a capo nella riga, i nomi di chi ha visto raccolti su una riga
sola nella riga che stato() scrive, la verifica che non si ferma quando index.md manca, e la legatura scritta
con un codice privato che la seconda lettura legge con lo stesso testo ogni volta e che diventa una proposta, e la
correzione dalla tabella dei simboli dove il .md porta uno spazio o niente al posto di quella legatura, e non di un
segno che legatura non e'. E il campione con le chiusure dei giudici: quante ne entrano e quando, che restano le
stesse, che un campione gia' scritto non cambia, e che un loro errore tiene il documento in corso. E le correzioni
della tabella dei simboli rifatte a ogni giro con la regola di adesso, e il contesto che dice a pdf2md quale occorrenza
correggere di un pezzo della persona che compare piu' volte nella pagina, anche quando la correzione nasce da una voce
«correzione non applicata»; e due occorrenze dello stesso pezzo, una corretta dalla tabella e una dalla persona, che
restano corrette giro dopo giro. E i ritagli e le scatole dei punti, che restano finche' il registro ne porta la riga,
e che non si tolgono quando il registro non si legge. E in un libro la colonna rifiuti della tabella dei simboli: il
simbolo che la persona scrive per un capitolo vale li', una voce che non e' un simbolo scritto da qualcuno non entra
nel testo, il rapporto del capitolo dice che cosa vi vale, e le legature e le correzioni della tabella seguono il
valore del capitolo; e i conteggi e i file delle correzioni salvati con il segno iniziale, che si leggono. E la
punteggiatura del testo: un segno perso, cambiato o in piu' apre un punto, e cio' che le regole dicono innocuo no; e
il segno solo perso subito dopo una formula in linea, che una regola generale rimette, dalla nascita del punto al .md;
e lo spazio prima di una virgola o di un punto dopo una formula, che una regola generale toglie dove il PDF non lo porta;
e ogni altro spazio prima di una virgola o di un punto, che una regola fissa toglie anche dove il PDF lo porta, fuori
dalle formule e dal codice e anche nelle celle di una tabella, lasciando il posto alla proposta di un altro punto sugli
stessi caratteri, senza coprire un segno perso, e fino al .md per la via del registro.
E una lettera diversa in una zona senza testo nel PDF, che non ha proposta e non ferma la verifica.
E il numero dell'equazione, riconosciuto in un modo solo e reso per chi cerca, chi mostra e chi confronta; e la barra
di valutazione, che pdf2md.py apre con il delimitatore che non si vede, perche' la pagina non ha una barra a sinistra.
E il ritaglio del campione di un gruppo su due pagine, fatto dei due pezzi con la frase in giallo; e il testo di
un'altra frase, ricopiato dalla persona, che non diventa una correzione sulla frase del campione.
E --riga, che mostra il confronto di un blocco senza scrivere la tabella dei simboli ne' i suoi conteggi.
E un carattere che la tabella dei simboli non traduce - la riga non decisa, o assente in un font di simboli -,
che non entra in una proposta: il testo del PDF vi porta il codice del font, e la nota del punto dice il font e
lo stato della riga.

Uso:  python -I prova_verifica.py        esce con 1 se una prova non passa
"""
import csv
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
import sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
finto = types.SimpleNamespace(cartella=Path(sys.argv[2]), md=["The text of the article is in English."], suffisso="")
verifica.Verifica.aggiorna_indice(finto, sys.argv[3])
"""


def caso(nome, riga):
    with tempfile.TemporaryDirectory() as t:
        cart = Path(t)
        (cart / "index.md").write_text("# Doc\n\n- Converted: 2026-11-21\n- Verification: vecchia\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(cart))
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), str(cart), riga], capture_output=True, env=env)
        testo = (cart / "index.md").read_text(encoding="utf-8")
        bene = r.returncode == 0 and f"- Verification: {riga}\n" in testo and "vecchia" not in testo
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + nome)
        if not bene:
            print(f"      uscita {r.returncode}\n      {testo!r}\n      {(r.stdout + r.stderr).decode('utf-8', 'replace').strip()[-600:]}")


caso("un nome con una barra rovescia e una lettera si scrive com'e'", r"verificato il 2026-11-21 da M\Uno")
caso("un nome con una barra rovescia e una cifra si scrive com'e'", r"verificato il 2026-11-21 da A\1B")
caso("un nome senza barre rovesce si scrive com'e'", "verificato il 2026-11-21 da Persona Uno")

GUIDA2 = r"""
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
a = json.loads(sys.argv[3])
finto = types.SimpleNamespace(cartella=Path(sys.argv[2]), md=a["md"], suffisso=a["suffisso"])
print("RITORNO: " + json.dumps(verifica.Verifica.aggiorna_indice(finto, a["riga"])))
"""


def caso_indice(nome, indice, riga, ci_sono, non_ci_sono=(), avviso=False, suffisso="", md=None):
    """Un index.md, la riga dello stato, e che cosa index.md deve e non deve portare dopo aggiorna_indice;
    con avviso=True la riga non trova posto, e aggiorna_indice deve dirlo e restituire l'avviso, che
    scrivi() mette nel rapporto per le persone."""
    import json
    with tempfile.TemporaryDirectory() as t:
        cart = Path(t)
        (cart / "index.md").write_text(indice, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(cart))
        a = json.dumps({"md": md or ["The text of the article is in English."], "suffisso": suffisso, "riga": riga})
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA2, str(QUI), str(cart), a], capture_output=True, env=env)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        testo = (cart / "index.md").read_text(encoding="utf-8")
        ritorno = ('RITORNO: "index.md ' + (avviso if isinstance(avviso, str) else "non ha la riga")) if avviso else "RITORNO: null"
        bene = (r.returncode == 0 and all(x in testo for x in ci_sono) and not any(x in testo for x in non_ci_sono)
                and ("AVVISO" in out) == bool(avviso) and ritorno in out)
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + nome)
        if not bene:
            print("      uscita " + str(r.returncode) + "; " + repr(testo) + "; " + out.strip()[-400:])


A = chr(10)
caso_indice("etichette in italiano e testo in inglese: la riga vecchia si sostituisce, e l'etichetta resta quella di index.md",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: in corso" + A, "verificato",
            ["- Verifica: verificato" + A], ["in corso", "Verification"])
caso_indice("un capitolo con l'etichetta dell'altra lingua: uno stato solo sulla riga, nella lingua di index.md",
            "# Libro" + A + "- [cap1.md](cap1.md) · Verifica: in corso" + A, "verificato",
            ["- [cap1.md](cap1.md) · Verifica: verificato" + A], ["in corso", "Verification"], suffisso="-cap1")
caso_indice("un capitolo con l'etichetta di una lingua e il sommario dell'altra: uno stato solo, nella lingua del sommario",
            "# Libro" + A + A + "## Contents" + A + A + "- [cap1.md](cap1.md) — PDF p. 1-2 · Figures: 0 · Verifica: in corso" + A,
            "verificato", ["- [cap1.md](cap1.md) — PDF p. 1-2 · Figures: 0 · Verification: verificato" + A],
            ["in corso", "Verifica:"], suffisso="-cap1")
caso_indice("una testata con l'etichetta di una lingua e il sommario dell'altra: uno stato solo, nella lingua del sommario",
            "# Doc" + A + A + "- Converted: x" + A + "- Verification: in corso" + A + A + "## Sommario" + A + A
            + "- Introduzione" + A, "verificato", ["- Verifica: verificato" + A], ["in corso", "Verification"])
caso_indice("una riga senza segno iniziale sotto la riga dello stato resta, anche con le forme dello stato",
            "# Doc" + A + A + "- Converted: x" + A + "- Verification: verificato il 2026-11-20 da Persona" + A
            + "Uno. 10 elementi: 10 confermati" + A + A + "## Contents" + A, "in corso",
            ["- Converted: x" + A + "- Verification: in corso" + A + "Uno. 10 elementi: 10 confermati" + A], ["verificato il"])
caso_indice("una riga senza segno iniziale sotto la riga di un capitolo resta",
            "# Libro" + A + A + "## Contents" + A + A + "- [cap1.md](cap1.md) - PDF p. 1-2 · Verification: verificato da Persona" + A
            + "Uno. 10 elementi: 10 confermati" + A + "- [cap2.md](cap2.md) - PDF p. 3-4" + A, "in corso",
            ["- [cap1.md](cap1.md) - PDF p. 1-2 · Verification: in corso" + A + "Uno. 10 elementi: 10 confermati" + A
             + "- [cap2.md]"], ["verificato da"],
            suffisso="-cap1")
caso_indice("index.md senza un posto per la riga: resta com'era, e lo si dice",
            "# Doc" + A + "niente" + A, "verificato", ["niente"], ["verificato"], avviso=True)
caso_indice("un a capo nella riga non la spezza in due",
            "# Doc" + A + "- Converted: x" + A + "- Verification: vecchia" + A, "verificato da Persona" + A + "Uno",
            ["- Verification: verificato da Persona Uno" + A], ["vecchia"])
caso_indice("un titolo del sommario che comincia come la riga della verifica resta com'e', e la riga va nella testata",
            "# Doc" + A + A + "- Converted: x" + A + A + "## Contents" + A + A + "- Verification: method and results" + A,
            "in corso", ["- Converted: x" + A + "- Verification: in corso" + A,
                         "## Contents" + A + A + "- Verification: method and results" + A])
caso_indice("un capitolo senza la riga della verifica la riceve in coda, nella lingua del sommario di index.md",
            "# Libro" + A + A + "## Sommario" + A + A + "- [cap1.md](cap1.md) — PDF p. 1-2 · Figure: 0" + A,
            "verificato", ["- [cap1.md](cap1.md) — PDF p. 1-2 · Figure: 0 · Verifica: verificato" + A],
            ["Verification"], suffisso="-cap1")
caso_indice("un nome con una barra rovescia nella riga di un capitolo si scrive com'e'",
            "# Libro" + A + A + "## Contents" + A + A + "- [cap1.md](cap1.md) - PDF p. 1-2" + A, "verificato da M" + chr(92) + "Uno",
            ["- [cap1.md](cap1.md) - PDF p. 1-2 · Verification: verificato da M" + chr(92) + "Uno" + A], suffisso="-cap1")
caso_indice("un nome con una barra rovescia nella riga aggiunta dopo la conversione si scrive com'e'",
            "# Doc" + A + A + "- Converted: x" + A + A + "## Contents" + A, "verificato da A" + chr(92) + "1B",
            ["- Converted: x" + A + "- Verification: verificato da A" + chr(92) + "1B" + A])
caso_indice("un capitolo che index.md non porta: index.md resta com'era, e lo si dice",
            "# Libro" + A + A + "## Sommario" + A + A + "- [cap1.md](cap1.md) — PDF p. 1-2" + A,
            "verificato", ["- [cap1.md](cap1.md) — PDF p. 1-2" + A], ["verificato"], suffisso="-cap2", avviso=True)

# I nomi di chi ha visto, dove nasce la riga dello stato: stato() con un registro vero, non il suo sorgente.
# Uno scritto su due righe resta su una, i vuoti escono, i doppioni si uniscono.
GUIDA3 = r"""
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
cmp = json.loads(sys.argv[3])
punti = [{"id": k, "esito": "ok", "blocco_md": None} for k in "abcde"]
finto = types.SimpleNamespace(punti=punti, elementi=[], confrontabili=set(), righe_simboli={}, raw=Path(sys.argv[2]),
                              suffisso="", campione=lambda *_: cmp)
# la riga z e' di un punto che non c'e' piu': resta nel registro come storia, con la sua firma
registro = {"a": {"chi": "Persona" + chr(10) + "Uno"}, "b": {"chi": "  "}, "c": {"chi": None},
            "d": {"chi": "Persona  Due"}, "e": {"chi": "Persona Uno"}, "z": {"chi": "una firma di una riga di storia"}}
s = verifica.Verifica.stato(finto, registro)
print(json.dumps({"chi": s["chi"], "riga": s["riga"]}))
"""


def stato_finto(cmp):
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA3, str(QUI), t, json.dumps(cmp)], capture_output=True,
                           env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    try:
        return r, json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return r, None


r, visto = stato_finto({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
bene = (r.returncode == 0 and isinstance(visto, dict) and visto.get("chi") == ["Persona Due", "Persona Uno"]
        and " da Persona Due, Persona Uno. " in visto.get("riga", "") and A not in visto.get("riga", A))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "i nomi di chi ha visto i punti di oggi stanno su una riga, senza vuoti, doppioni ne' firme di storia")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

r, visto = stato_finto({"estratti": 0, "rivisti": 0, "errori": 0, "corretti": 0})
bene = (r.returncode == 0 and isinstance(visto, dict) and visto.get("riga", "").startswith("in corso")
        and "nessun elemento confermato da mettere nel campione" in visto.get("riga", ""))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un campione vuoto tiene il documento in corso, e la riga dello stato dice perche'")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# Un campione vuoto, estratto quando nessun elemento era confermato, si estrae di nuovo: altrimenti il documento
# non arriverebbe mai a «verificato». La pagina del PDF e' finta, ma ha cio' che campione() le chiede
GUIDA_CAMPIONE = r"""
import csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])
with open(raw / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
    csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";").writeheader()
class Ritaglio:
    def save(self, f):
        Path(f).write_bytes(b"png")
class Immagine:
    size = (100, 100)
    def crop(self, box):
        return Ritaglio()
class Pagina:
    def render(self, scale):
        return types.SimpleNamespace(to_pil=lambda: Immagine())
frase = "Questa frase del documento e' stata confermata dalle letture, e puo' entrare nel campione."
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=[], gruppi=[{"md": [0], "zone": []}],
                              elementi=[{"tipo": "testo"}], md=[frase], riga=[1], doc={0: Pagina()},
                              bbox_di=lambda zone: (0, (0.1, 0.1, 0.5, 0.5)), CAMPIONE=verifica.Verifica.CAMPIONE,
                              CAMPI_CAMPIONE=verifica.Verifica.CAMPI_CAMPIONE, cartella=raw.parent,
                              mappa={"file": "testo.md"})
print(json.dumps(verifica.Verifica.campione(finto)))
"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE, str(QUI), str(Path(t) / "doc" / "_raw")],
                       capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = r.returncode == 0 and isinstance(visto, dict) and visto.get("estratti") == 1
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un campione vuoto si estrae di nuovo quando un elemento e' confermato")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Il ritaglio di una voce del campione il cui gruppo va da una pagina all'altra: la frase puo' stare in una delle due
# pagine, o cominciare nella prima e finire nella seconda, e la persona deve vederla intera. Il ritaglio e' fatto dei
# due pezzi, uno sopra l'altro e separati dalla riga del taglio, con la frase in giallo nel pezzo, o nei pezzi, dove si
# ritrova; la riga porta la pagina che ne ha la parte piu' grande. Un gruppo su una pagina ha il ritaglio di sempre,
# senza giallo. PIL e' finto: ogni immagine tiene il registro di cio' che le si fa, e il file salvato e' quel registro
GUIDA_CAMPIONE_PAGINE = r"""
import csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
class Img:
    def __init__(self, size, log=None):
        self.size, self.log = tuple(size), log if log is not None else []
    def crop(self, box):
        return Img((box[2] - box[0], box[3] - box[1]))
    def convert(self, modo):
        return self
    def paste(self, altra, dove):
        if altra.log and altra.log[0] == "giallo":
            self.log.append(["giallo", list(dove), list(altra.size)])
        else:
            self.log.append(["pezzo", dove[1], list(altra.size), sum(1 for x in altra.log if x[0] == "giallo")])
    def save(self, f):
        Path(f).write_text(json.dumps({"size": list(self.size), "log": self.log}), encoding="utf-8")
class Disegno:
    def __init__(self, img):
        self.img = img
    def rectangle(self, xy, fill=None):
        self.img.log.append(["taglio", list(xy)])
PIL = types.ModuleType("PIL")
PIL.Image = types.SimpleNamespace(new=lambda modo, size, colore=None: Img(size))
PIL.ImageChops = types.SimpleNamespace(multiply=lambda a, b: Img(a.size, ["giallo"]))
PIL.ImageDraw = types.SimpleNamespace(Draw=Disegno)
sys.modules["PIL"] = PIL
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])
with open(raw / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
    csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";").writeheader()
class Pagina:
    def render(self, scale):
        return types.SimpleNamespace(to_pil=lambda: Img((1000, 1400)))
def testo_della_pagina(righe):
    pg = types.SimpleNamespace(ch=[], x0=[], x1=[], cy=[], alt=[])
    for testo, cy in righe:
        for j, c in enumerate(testo):
            pg.ch.append(c); pg.x0.append(0.1 + 0.008 * j); pg.x1.append(0.107 + 0.008 * j)
            pg.cy.append(cy); pg.alt.append(0.01)
    return pg
alfa = "Alpha sentence lies whole at the bottom of the first page here."
beta = "Beta sentence starts here and then ends on the second page after a long run of words."
gamma = "Gamma sentence stays on a single page of the document from start to end."
pagine = {0: testo_della_pagina([(alfa, 0.85), ("Beta sentence starts here", 0.88)]),
          1: testo_della_pagina([("and then ends on the second page after a long run of words.", 0.1), (gamma, 0.3)])}
BB = {(0, 3): (0.1, 0.8, 0.9, 0.95), (1, 0): (0.1, 0.05, 0.9, 0.2), (1, 1): (0.1, 0.25, 0.9, 0.35)}
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=[],
                              gruppi=[{"md": [0], "zone": [(0, 3, None), (1, 0, None)]}, {"md": [1], "zone": [(1, 1, None)]}],
                              elementi=[{"tipo": "testo"}, {"tipo": "testo"}], md=[alfa + " " + beta, gamma], riga=[1, 2],
                              doc={0: Pagina(), 1: Pagina()}, pagina=lambda q: pagine[q],
                              bbox_di=lambda zone: (zone[0][0], BB[(zone[0][0], zone[0][1])]),
                              CAMPIONE=verifica.Verifica.CAMPIONE, CAMPI_CAMPIONE=verifica.Verifica.CAMPI_CAMPIONE,
                              cartella=raw.parent, mappa={"file": "testo.md"})
cmp = verifica.Verifica.campione(finto)
with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
    righe = list(csv.DictReader(h, delimiter=";"))
voci = {}
for r in righe:
    rit = json.loads((raw / "campione-ritagli" / (r["id"] + ".png")).read_text(encoding="utf-8"))
    pezzi = [x for x in rit["log"] if x[0] == "pezzo"]
    tagli = sorted({(x[1][1], x[1][3]) for x in rit["log"] if x[0] == "taglio"})
    voci[r["nel_md"][:5]] = {"pagina": r["pagina"], "pezzi": [[x[1], x[2], x[3]] for x in pezzi], "tagli": tagli,
                             "alto": rit["size"][1], "gialli": sum(1 for x in rit["log"] if x[0] == "giallo")}
print(json.dumps({"estratti": cmp["estratti"], "voci": voci}))
"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE_PAGINE, str(QUI), str(Path(t) / "doc" / "_raw")],
                       capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
# i due pezzi del gruppo su due pagine: la zona della prima pagina (1108-1341 in altezza, 233 pixel) e quella della
# seconda (58-291, 233 pixel), con 24 pixel fra i due e la riga del taglio a meta'
DUE_PEZZI = {"alto": 233 + 24 + 233, "tagli": [[243, 246]]}
bene = (r.returncode == 0 and isinstance(visto, dict) and visto.get("estratti") == 3
        and visto["voci"].get("Alpha") == {**DUE_PEZZI, "pagina": "1", "pezzi": [[0, [820, 233], 1], [257, [820, 233], 0]],
                                           "gialli": 0}
        and visto["voci"].get("Beta ") == {**DUE_PEZZI, "pagina": "2", "pezzi": [[0, [820, 233], 1], [257, [820, 233], 1]],
                                           "gialli": 0}
        and visto["voci"].get("Gamma") == {"pagina": "2", "pezzi": [], "tagli": [], "alto": 163, "gialli": 0})
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una frase di un gruppo su due pagine entra nel campione con il ritaglio dei due "
      "pezzi, uno sopra l'altro e separati dalla riga del taglio, con la frase in giallo nel pezzo o nei pezzi dove sta, "
      "e la pagina che ne porta la parte piu' grande; un gruppo su una pagina ha il ritaglio della sua zona, senza giallo")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Nel ritaglio a due pezzi il giallo va sul solo pezzo che porta la frase: quasi tutta, o il suo inizio in fondo alla
# zona, o la sua fine in cima. Un'altra frase della zona che comincia o finisce con le stesse parole non si segna
GUIDA_RIGHE_DELLA_FRASE = GUIDA_CAMPIONE_PAGINE.split("alfa = ")[0] + r"""
uguale = "The heat flux at the wall is constant along the whole plate."
altra = "Another sentence closes the zone with different words in it."
frase = "The heat flux at the wall is measured with a sensor placed on the second page."
coda = "Some other value was read with a sensor placed on the second page."
def conta(righe, testo):
    pg = testo_della_pagina(righe)
    finto = types.SimpleNamespace(pagina=lambda q: pg)
    n, scatole = verifica.Verifica.righe_della_frase(finto, 0, (0.1, 0.05, 0.99, 0.95), testo)
    return [n, len(scatole)]
lettere = sum(1 for c in frase if c.isalnum())
print(json.dumps({
    "lettere": lettere,
    "intera": conta([(altra, 0.1), (frase, 0.2), (uguale, 0.3)], frase),
    "inizio in fondo": conta([(altra, 0.1), ("The heat flux at the wall is measured", 0.2)], frase),
    "fine in cima": conta([("with a sensor placed on the second page.", 0.1), (altra, 0.2)], frase),
    "stesso inizio nel mezzo": conta([(uguale, 0.1), (altra, 0.2)], frase),
    "stesso inizio in fondo": conta([(altra, 0.1), (uguale, 0.2)], frase),
    "stessa fine nel mezzo": conta([(altra, 0.1), (coda, 0.2), (uguale, 0.3)], frase),
    "stessa fine in cima": conta([(coda, 0.1), (altra, 0.2)], frase),
    "corta intera": conta([(altra, 0.1), ("Yes.", 0.2)], "Yes."),
}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RIGHE_DELLA_FRASE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
bene = (r.returncode == 0 and bool(visto) and visto["intera"] == [visto["lettere"], 1]
        and visto["inizio in fondo"] == [30, 1] and visto["fine in cima"] == [32, 1]
        and all(visto[k] == [0, 0] for k in ("stesso inizio nel mezzo", "stesso inizio in fondo",
                                             "stessa fine nel mezzo", "stessa fine in cima"))
        and visto["corta intera"] == [3, 1])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "nel ritaglio a due pezzi una zona porta la frase se l'ha quasi tutta, o se ne "
      "ha l'inizio in fondo o la fine in cima; un'altra frase della zona che comincia o finisce con le stesse parole, "
      "nel mezzo o al bordo, non si segna in giallo")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# L'impronta del PDF in index.md: senza index.md la verifica non si ferma e lo dice un punto; con l'impronta
# giusta tace; con un'impronta diversa lo dice
GUIDA4 = r"""
import collections, hashlib, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
cart = Path(sys.argv[2])
(cart / "x.pdf").write_bytes(b"%PDF-1.4 prova")
sha = hashlib.sha256(b"%PDF-1.4 prova").hexdigest()
if sys.argv[3] != "assente":
    (cart / "index.md").write_text("# Doc" + chr(10) * 2 + "- SHA-256: `" + (sha if sys.argv[3] == "uguale" else "0" * 64)
                                   + "`" + chr(10), encoding="utf-8")
punti = []
finto = types.SimpleNamespace(md=["<!-- p. 1 -->", "Testo."], cartella=cart, pdf=cart / "x.pdf",
                              mappa={"pagine": [0]}, stat=collections.Counter(), elementi=[], suffisso="",
                              punto=lambda *a: punti.append(a[-1]), serie=lambda *a: None, rimandi=lambda *a: None)
verifica.Verifica.struttura(finto)
print(json.dumps(punti))
"""


def caso_impronta(nome, indice, controlla):
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA4, str(QUI), t, indice], capture_output=True,
                           env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    bene = r.returncode == 0 and isinstance(visto, list) and controlla(visto)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])


caso_impronta("senza index.md la verifica non si ferma, e un punto dice che l'impronta non si confronta", "assente",
              lambda punti: any("index.md non c'e'" in p for p in punti))
caso_impronta("con l'impronta giusta in index.md nessun punto sull'impronta", "uguale",
              lambda punti: not any("SHA-256" in p or "index.md" in p for p in punti))
caso_impronta("con un'impronta diversa in index.md un punto lo dice", "diversa",
              lambda punti: any("l'impronta SHA-256 in index.md non e' quella del PDF" in p for p in punti))

# In un libro la tabella dei simboli e' una sola: la verifica di un capitolo non toglie le righe da confermare
# degli altri, e non le conta fra le sue
GUIDA_SIMBOLI = r"""
import collections, csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])
class Pagina:
    def __init__(self, ch, font, err):
        self.originale, self.ch, self.font, self.err = list(ch), list(ch), [font] * len(ch), [err] * len(ch)
    def contesto(self, n, a, b):
        return "".join(self.ch)
    def traduci(self, tabella):
        self.tabella = tabella
def capitolo(pagina, sezione):
    finto = types.SimpleNamespace(raw=raw, mappa={"pagine": [0]}, pagina=lambda p: pagina, foglie_c=lambda p: {},
                                  lettura_c={}, assegnati={0: ({}, [])}, foglie=lambda p: {}, stat=collections.Counter(),
                                  suffisso="-" + sezione)
    verifica.Verifica.simboli(finto)
    # il conto che stato() fa
    da_confermare = len(verifica.simboli_da_confermare(finto.righe_simboli, sezione, finto.presenti_simboli))
    with open(raw / "simboli.csv", encoding="utf-8-sig", newline="") as h:
        nel_file = sorted([r["font"], r["codice"], ",".join(sorted(json.loads(r["sezioni"])))]
                          for r in csv.DictReader(h, delimiter=";"))
    return {"da_confermare": da_confermare, "nel_file": nel_file}
passi = [capitolo(Pagina("a", "FontA", True), "A"), capitolo(Pagina("b", "FontB", True), "B"),
         capitolo(Pagina("bc", "FontB", False), "D"), capitolo(Pagina("b", "FontB", False), "B"),
         capitolo(Pagina("c", "FontC", True), "X"), capitolo(Pagina("c", "FontC", True), "Y"),
         capitolo(Pagina("c", "FontC", False), "X"),
         capitolo(Pagina("d", "FontD", True), "a,b"), capitolo(Pagina("d", "FontD", False), "a,b")]
print(json.dumps(passi))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    passi = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    passi = None
attesi = [
    # il capitolo A fa la sua riga
    {"da_confermare": 1, "nel_file": [["FontA", "U+0061", "A"]]},
    # il capitolo B fa la sua, lascia nel file quella di A e conta solo la sua
    {"da_confermare": 1, "nel_file": [["FontA", "U+0061", "A"], ["FontB", "U+0062", "B"]]},
    # il capitolo D ha lo stesso carattere di B senza farne una riga: la riga di B resta
    {"da_confermare": 0, "nel_file": [["FontA", "U+0061", "A"], ["FontB", "U+0062", "B"]]},
    # il capitolo B, verificato di nuovo, non la produce piu': esce
    {"da_confermare": 0, "nel_file": [["FontA", "U+0061", "A"]]},
    # due sezioni, X e Y, producono la stessa riga: il file le nomina tutte e due
    {"da_confermare": 1, "nel_file": [["FontA", "U+0061", "A"], ["FontC", "U+0063", "X"]]},
    {"da_confermare": 1, "nel_file": [["FontA", "U+0061", "A"], ["FontC", "U+0063", "X,Y"]]},
    # X non la produce piu': resta, perche' Y la produce ancora
    {"da_confermare": 0, "nel_file": [["FontA", "U+0061", "A"], ["FontC", "U+0063", "Y"]]},
    # una sezione con una virgola nel nome: la riga esce quando la sezione non la produce piu'
    {"da_confermare": 1, "nel_file": [["FontA", "U+0061", "A"], ["FontC", "U+0063", "Y"], ["FontD", "U+0064", "a,b"]]},
    {"da_confermare": 0, "nel_file": [["FontA", "U+0061", "A"], ["FontC", "U+0063", "Y"]]},
]
bene = r.returncode == 0 and passi == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "in un libro una riga della tabella dei simboli resta finche' una sezione la produce, anche con un carattere in comune")
if not bene:
    print("      " + str(passi) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# In un libro lo stato di un simbolo non dipende dall'ordine delle sezioni: un capitolo K, lavorato prima, legge
# quattro volte «|» per un codice privato; i capitoli L e M, lavorati dopo, hanno lo stesso codice e nessuna lettura.
# La riga resta la proposta «|» che la somma delle sezioni da', si applica anche alle pagine di L e M, e nomina le
# tre sezioni; con la riga ricalcolata sulle sole pagine dell'ultima sezione diventerebbe «segno incerto»
GUIDA_SIMBOLI_ORDINE = GUIDA_SIMBOLI.split("passi = [")[0] + r"""
(raw / verifica.CONTEGGI_SIMBOLI).write_text(json.dumps({"K": {"Symbol\tF8EF": {"n": 4, "e": 0, "C": {"|": 4}, "B": {}}}}),
                                              encoding="utf-8")
esiti = []
for sez in ("L", "M"):
    pg = Pagina("", "Symbol", False)
    capitolo(pg, sez)
    with open(raw / "simboli.csv", encoding="utf-8-sig", newline="") as h:
        r = next(x for x in csv.DictReader(h, delimiter=";") if x["codice"] == "U+F8EF")
    esiti.append([r["stato"], r["vale"], r["occorrenze"], sorted(json.loads(r["sezioni"])),
                  pg.tabella.get(("Symbol", ""))])
print(json.dumps(esiti))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI_ORDINE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    ordine = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    ordine = None
bene = r.returncode == 0 and ordine == [["proposta", "|", "6", ["K", "L"], "|"],
                                        ["proposta", "|", "8", ["K", "L", "M"], "|"]]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "in un libro la riga di un simbolo si decide sulla somma delle sezioni: le sezioni "
      "lavorate dopo, senza letture, non la riportano a «segno incerto», e la proposta vale anche sulle loro pagine")
if not bene:
    print("      " + str(ordine) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Un simbolo confermato nel capitolo K: nel capitolo M, dove compare e nessuno ne ha visto un esempio, si applica e
# chiede l'esempio; nel capitolo L, dove la persona ha rifiutato l'esempio senza scrivere il simbolo, non si applica
# e chiede quale simbolo si vede; nel K si applica e non chiede niente
GUIDA_SIMBOLI_ESEMPIO = GUIDA_SIMBOLI.split("passi = [")[0] + r"""
with open(raw / "simboli.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=verifica.CAMPI_SIMBOLI, delimiter=";")
    w.writeheader()
    w.writerow({"font": "Symbol", "codice": "U+F8EF", "vale": "|", "stato": "proposta", "conferma": "ok", "chi": "Ada",
                "sezioni": json.dumps(["K"]), "confermata_in": json.dumps(["K"]), "rifiutata_in": json.dumps(["L"])})
esiti = []
for sez in ("M", "L", "K"):
    pg = Pagina("", "Symbol", False)
    esiti.append([capitolo(pg, sez)["da_confermare"], pg.tabella.get(("Symbol", ""))])
print(json.dumps(esiti))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI_ESEMPIO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    esempio = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    esempio = None
bene = r.returncode == 0 and esempio == [[1, "|"], [1, None], [0, "|"]]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un simbolo confermato in un capitolo chiede un esempio in un capitolo nuovo, "
      "dove si applica; dove l'esempio e' rifiutato senza un simbolo non si applica e chiede quale simbolo si vede")
if not bene:
    print("      " + str(esempio) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Tre casi della tabella dei simboli in un libro, ognuno in una cartella sua:
# (1) una proposta che una sezione sola produce, K, si applica nel capitolo L, che non la produce: in L conta fra le
#     righe da confermare, perche' nessuna persona l'ha approvata; e una proposta che solo la somma di A e B produce
#     conta da confermare nel capitolo Z dove si applica, anche se nessuna sezione la nomina;
# (2) una riga confermata prima delle colonne confermata_in e rifiutata_in vale per le sezioni che nominava: nel
#     capitolo M, nuovo, chiede l'esempio al primo giro e al secondo, e confermata_in resta K; una riga confermata
#     che non nomina sezioni chiede l'esempio in ogni capitolo;
# (3) dove la persona ha rifiutato l'esempio vale il simbolo che vi ha scritto, solo in quel capitolo
GUIDA_SIMBOLI_CASI = GUIDA_SIMBOLI.split("passi = [")[0] + r"""
import os
base, esiti = raw, {}
def cartella(nome):
    global raw
    raw = base / nome
    raw.mkdir()
def conteggi(d):
    (raw / verifica.CONTEGGI_SIMBOLI).write_text(json.dumps(d), encoding="utf-8")
def tabella(righe, campi=verifica.CAMPI_SIMBOLI):
    with open(raw / "simboli.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
        w.writeheader()
        w.writerows(righe)
def riga(codice):
    with open(raw / "simboli.csv", encoding="utf-8-sig", newline="") as h:
        return next(x for x in csv.DictReader(h, delimiter=";") if x["codice"] == codice)
cartella("uno")
conteggi({"K": {"F\t0031": {"n": 4, "e": 0, "C": {"l": 4}, "B": {}}}})
pg = Pagina("11", "F", False)
esiti["sola K, in L"] = [capitolo(pg, "L")["da_confermare"], pg.tabella.get(("F", "1")), riga("U+0031")["sezioni"]]
cartella("somma")
conteggi({"A": {"F\t0031": {"n": 1, "e": 0, "C": {"l": 1}, "B": {}}},
          "B": {"F\t0031": {"n": 1, "e": 0, "C": {"l": 1}, "B": {}}}})
pg = Pagina("1", "F", False)
esiti["somma, in Z"] = [capitolo(pg, "Z")["da_confermare"], pg.tabella.get(("F", "1")), riga("U+0031")["sezioni"]]
cartella("prima")
tabella([{"font": "Symbol", "codice": "U+F8EF", "vale": "|", "stato": "proposta", "conferma": "ok", "chi": "Ada",
          "sezioni": json.dumps(["K"])}], [c for c in verifica.CAMPI_SIMBOLI if c not in ("confermata_in", "rifiutata_in", "rifiuti")])
giri = []
for _ in range(2):
    pg = Pagina("\uf8ef\uf8ef", "Symbol", False)
    giri.append(capitolo(pg, "M")["da_confermare"])
esiti["prima delle colonne, in M"] = giri + [riga("U+F8EF")["confermata_in"]]
esiti["prima delle colonne, in K"] = capitolo(Pagina("", "Symbol", False), "K")["da_confermare"]
cartella("a mano")
tabella([{"font": "Symbol", "codice": "U+F8EF", "vale": "|", "stato": "proposta", "conferma": "si",
          "sezioni": json.dumps(["K", "L"])}])
esiti["a mano, in K e L"] = [capitolo(Pagina("", "Symbol", False), sez)["da_confermare"] for sez in ("K", "L")]
cartella("senza sezioni")
tabella([{"font": "Symbol", "codice": "U+F8EF", "vale": "|", "stato": "proposta", "conferma": "ok", "chi": "Ada"}],
        [c for c in verifica.CAMPI_SIMBOLI if c not in ("sezioni", "confermata_in", "rifiutata_in", "rifiuti")])
esiti["senza sezioni, in M"] = capitolo(Pagina("\uf8ef", "Symbol", False), "M")["da_confermare"]
cartella("rifiutata")
tabella([{"font": "Symbol", "codice": "U+F8EF", "vale": "|", "stato": "proposta", "conferma": "ok", "chi": "Ada",
          "sezioni": json.dumps(["K"]), "confermata_in": json.dumps(["K", "N"]), "rifiutata_in": json.dumps(["L", "P"]),
          "rifiuti": json.dumps({"L": {"simbolo": "β.", "chi": "Bea"}, "P": ""})}])
for sez in ("L", "P", "N"):
    pg = Pagina("", "Symbol", False)
    esiti["rifiutata, in " + sez] = [capitolo(pg, sez)["da_confermare"], pg.tabella.get(("Symbol", ""))]
finto = types.SimpleNamespace(raw=raw, mappa={"pagine": [0]}, pagina=lambda p: Pagina("", "Symbol", False),
                              foglie_c=lambda p: {}, lettura_c={}, assegnati={0: ({}, [])}, foglie=lambda p: {},
                              stat=collections.Counter(), suffisso="-L")
verifica.Verifica.simboli(finto)
esiti["rifiutata, chi in L"] = [r.get("chi") for r in finto.righe_simboli.values()]
# il rapporto di ogni capitolo dice che cosa vale li': il simbolo del capitolo, il simbolo da scrivere, la riga com'e'
riga_r = riga("U+F8EF")
esiti["rifiutata, nel rapporto"] = [list(verifica.nel_rapporto(dict(riga_r, chi="Bea"), "L")),
                                    list(verifica.nel_rapporto(riga_r, "P")), list(verifica.nel_rapporto(riga_r, "N"))]
# una voce della colonna rifiuti che non e' un simbolo scritto da qualcuno non entra nel testo: il capitolo resta da
# confermare, come per una conferma che non si riconosce
for nome, voce in (("null", None), ("simbolo null", {"simbolo": None, "chi": "Bea"}),
                   ("parola", {"simbolo": "giusto", "chi": "Bea"}), ("spazi", {"simbolo": "  ", "chi": "Bea"}),
                   ("non un dizionario", "beta"), ("senza chi", {"simbolo": "β"}), ("chi vuoto", {"simbolo": "β", "chi": " "}),
                   ("una decisione", {"simbolo": "ok", "chi": "Bea"}), ("un no", {"simbolo": "No.", "chi": "Bea"}),
                   ("una domanda", {"simbolo": "β?", "chi": "Bea"}), ("con lo spazio", {"simbolo": "a b", "chi": "Bea"})):
    cartella("rifiuto " + nome)
    tabella([{"font": "Symbol", "codice": "U+F8EF", "vale": "|", "stato": "proposta", "conferma": "ok", "chi": "Ada",
              "sezioni": json.dumps(["K"]), "confermata_in": json.dumps(["K"]), "rifiutata_in": json.dumps(["L"]),
              "rifiuti": json.dumps({"L": voce})}])
    pg = Pagina("", "Symbol", False)
    esiti["rifiuto non valido: " + nome] = [capitolo(pg, "L")["da_confermare"], pg.tabella.get(("Symbol", "")),
                                           verifica.valore_qui(riga("U+F8EF"), "L")]
# i conteggi salvati con il segno iniziale, come li scrive un editor di Windows, si leggono
cartella("conteggi con il segno")
(raw / verifica.CONTEGGI_SIMBOLI).write_text(json.dumps({"K": {"F\t0031": {"n": 4, "e": 0, "C": {"l": 4}, "B": {}}}}),
                                            encoding="utf-8-sig")
try:
    pg = Pagina("11", "F", False)
    esiti["conteggi con il segno"] = [capitolo(pg, "L")["da_confermare"], pg.tabella.get(("F", "1"))]
except ValueError as e:
    esiti["conteggi con il segno"] = str(e)
cartella("rotto")
(raw / verifica.CONTEGGI_SIMBOLI).write_text('{"K": {"F' + chr(9) + '0031": {"n": 4', encoding="utf-8")
try:
    capitolo(Pagina("1", "F", False), "L")
    esiti["conteggi rotti"] = "non si ferma"
except ValueError as e:
    esiti["conteggi rotti"] = "fermo" if "non si legge" in str(e) else str(e)
try:
    verifica.Verifica.fermati_sui_conflitti(types.SimpleNamespace(raw=raw, suffisso="-L"))
    esiti["conteggi rotti, prima di scrivere"] = "non si ferma"
except SystemExit as e:
    esiti["conteggi rotti, prima di scrivere"] = "fermo" if "simboli-conteggi.json non si legge" in str(e) else str(e)
print(json.dumps(esiti))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI_CASI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    casi = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    casi = None
for chiave, atteso, detto in (
        ("sola K, in L", [1, "l", "[\"K\"]"], "una proposta che una sezione sola produce, applicata in un capitolo che "
                                              "non la produce, vi conta fra le righe da confermare"),
        ("somma, in Z", [1, "l", "[]"], "una proposta che solo la somma delle sezioni produce conta da confermare "
                                        "dove si applica"),
        ("prima delle colonne, in M", [1, 1, "[\"K\"]"], "una conferma scritta prima delle colonne nuove vale per le "
                                                         "sezioni che nominava: un capitolo nuovo chiede l'esempio, "
                                                         "anche al secondo giro"),
        ("prima delle colonne, in K", 0, "una conferma scritta prima delle colonne nuove non chiede l'esempio "
                                         "nelle sezioni che nominava"),
        ("a mano, in K e L", [1, 1], "una conferma scritta a mano in una tabella con la colonna confermata_in vuota "
                                 "chiede l'esempio anche nei capitoli che producono la riga"),
        ("conteggi rotti, prima di scrivere", "fermo", "la verifica si ferma sui conteggi che non si leggono prima di "
                                                      "scrivere, con il suo messaggio"),
        ("senza sezioni, in M", 1, "in un libro una conferma che non nomina sezioni chiede l'esempio nel capitolo"),
        ("rifiutata, in L", [0, "β"], "dove la persona ha rifiutato l'esempio scrivendo un simbolo, li' vale il suo, "
                                            "senza il punto in coda"),
        ("rifiutata, chi in L", ["Bea"], "il simbolo scritto per un capitolo entra a nome di chi l'ha scritto"),
        ("rifiutata, in P", [1, None], "dove la persona ha detto solo «no» all'esempio, il carattere non si sostituisce e "
                                       "si chiede quale simbolo si vede"),
        ("rifiutata, in N", [0, "|"], "un rifiuto vale per la sua sezione sola"),
        ("rifiutata, nel rapporto", [["β", "simbolo di questo capitolo, di Bea"],
                                     ["", "esempio rifiutato qui: il simbolo va scritto"], ["|", "ok"]],
         "il rapporto di un capitolo mostra il simbolo che vi vale, o che va scritto, e non quello confermato altrove"),
        *((f"rifiuto non valido: {n}", [1, None, None],
           f"una voce della colonna rifiuti che non e' un simbolo scritto ({n}) non entra nel testo, e il capitolo "
           f"resta da confermare")
          for n in ("null", "simbolo null", "parola", "spazi", "non un dizionario", "senza chi", "chi vuoto",
                    "una decisione", "un no", "una domanda", "con lo spazio")),
        ("conteggi con il segno", [1, "l"], "i conteggi salvati con il segno iniziale si leggono, e la verifica non "
                                            "si ferma"),
        ("conteggi rotti", "fermo", "un file dei conteggi che non si legge ferma la verifica, e non si riscrive con la "
                                    "sola sezione di oggi")):
    bene = r.returncode == 0 and isinstance(casi, dict) and casi.get(chiave) == atteso
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + detto)
    if not bene:
        print("      " + str((casi or {}).get(chiave)) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Un campione gia' estratto, e rivisto dalla persona, resta com'e': estrarlo di nuovo ne cancellerebbe gli esiti
GUIDA_CAMPIONE_PIENO = GUIDA_CAMPIONE.replace(
    'csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";").writeheader()',
    'w = csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";"); w.writeheader(); '
    'w.writerow({"id": "K1", "tipo": "frase", "pagina": 1, "riga": 1, "nel_md": "una frase gia\' rivista", '
    '"esito": "ok", "chi": "una persona", "quando": "", "commento": ""})')
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE_PIENO, str(QUI), str(Path(t) / "doc" / "_raw")],
                       capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    with open(Path(t) / "doc" / "_raw" / "campione.csv", encoding="utf-8-sig", newline="") as h:
        righe = list(csv.DictReader(h, delimiter=";"))
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (r.returncode == 0 and visto == {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0, "errori_id": [],
                                         "giudici_estratti": 0, "giudici_rivisti": 0, "giudici_errori": 0,
                                         "giudici_corretti": 0, "giudici_errori_id": [], "corretti_dalla_persona": 0,
                                         "giudici_corretti_dalla_persona": 0, "giri": 1}
        and [(x["id"], x["esito"], x["chi"]) for x in righe] == [("K1", "ok", "una persona")])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un campione gia' rivisto resta com'e', con gli esiti della persona")
if not bene:
    print("      " + str(visto) + " " + str(righe) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Gli esiti del registro: solo quelli che il programma sa applicare chiudono un punto; una battitura, o un «correggi»
# senza la correzione, lo lasciano aperto
GUIDA_ESITI = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
casi = [{"esito": "ok"}, {"esito": "Originale"}, {"esito": "correggi", "prima": "a", "dopo": "b"},
        {"esito": "corregi", "prima": "a", "dopo": "b"}, {"esito": "fix"}, {"esito": "correggi", "prima": "", "dopo": ""}]
print(json.dumps([verifica.esito_valido(r) for r in casi]))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ESITI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [True, True, True, False, False, False]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "chiudono un punto solo ok, originale e correggi con la correzione: una battitura no")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# Nel campione una crocetta non e' un «ok»: conta come errore
GUIDA_CAMPIONE_X = GUIDA_CAMPIONE_PIENO.replace('"esito": "ok", "chi": "una persona"', '"esito": "x", "chi": "una persona"')
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE_X, str(QUI), str(Path(t) / "doc" / "_raw")],
                       capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = r.returncode == 0 and isinstance(visto, dict) and visto.get("errori") == 1
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "nel campione una crocetta non e' un ok, e conta come errore")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# registro(): un esito che il programma non riconosce lascia il punto aperto, senza la data di una decisione, e
# lo dice; un esito valido lo chiude
GUIDA_REGISTRO = r'''
import csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])
campi = ["id", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota", "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
    w.writeheader()
    w.writerow({"id": "P1", "esito": "corregi", "chi": "una persona"})
    w.writerow({"id": "P2", "esito": "ok", "chi": "una persona"})
punti = [{"id": i, "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None}
         for i in ("P1", "P2")]
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti, REFUSO_L=verifica.Verifica.REFUSO_L,
                              CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
reg = verifica.Verifica.registro(finto)
print(json.dumps({"P1": [reg["P1"]["stato"], reg["P1"]["quando"], punti[0]["esito"]],
                  "P2": [reg["P2"]["stato"], punti[1]["esito"]], "ignoti": finto.esiti_ignoti}))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_REGISTRO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == {"P1": ["aperto", "", ""], "P2": ["visto", "ok"], "ignoti": [["P1", "corregi"]]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "nel registro un esito che non si riconosce lascia il punto aperto, senza data, e lo dice; ok lo chiude")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# correzioni(): un esito scritto nel registro, anche non riconosciuto, ferma la correzione automatica dalla tabella
GUIDA_CORREZIONI = r'''
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])
esiti = []
for esito in ("", "corregi"):
    for f in raw.glob("correzioni*.json"):
        f.unlink()
    punti = [{"id": "P1", "pagina": 1, "esito": "", "proposta": {"origine": "simboli", "prima": "a", "dopo": "b",
                                                                  "righe_simboli": ["F1 U+0061"]}}]
    finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti,
                                  righe_simboli={("F1", "a"): {"font": "F1", "codice": "U+0061", "vale": "b", "conferma": "ok", "chi": "p"}})
    aggiunte = verifica.Verifica.correzioni(finto, {"P1": {"id": "P1", "pagina": "1", "esito": esito, "prima": "", "dopo": ""}})
    esiti.append(len(aggiunte))
print(json.dumps(esiti))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CORREZIONI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [1, 0]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un esito scritto, anche non riconosciuto, ferma la correzione automatica dalla tabella dei simboli")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Una correzione annullata nel registro esce dal file delle correzioni, e lo stato dice che il .md la porta ancora
# finche' non si rigenera: senza, la persona annulla nel registro e pdf2md la riapplica a ogni rigenerazione
GUIDA_ANNULLATE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + """raw = Path(sys.argv[2])
f = raw / "correzioni.json"
f.write_text(json.dumps({"correzioni": [
    {"id": "A", "pagina": 1, "prima": "x", "dopo": "y", "origine": "registro"},
    {"id": "B", "pagina": 1, "prima": "u", "dopo": "v", "origine": "registro"},
    {"id": "C", "pagina": 1, "prima": "p", "dopo": "q", "origine": "registro"},
    {"id": "S", "pagina": 1, "prima": "zz", "dopo": "b", "origine": "simboli"}]}), encoding="utf-8")
registro = {"A": {"id": "A", "pagina": "1", "esito": "", "prima": "x", "dopo": "y",
                  "commento": "annullato: la persona l'ha giudicata sbagliata"},
            "B": {"id": "B", "pagina": "1", "esito": "correggi", "prima": "u", "dopo": "v"},
            "C": {"id": "C", "pagina": "1", "esito": "correggi", "prima": "p", "dopo": "r", "chi": "Ada"}}
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli={})
(raw / "correzioni-esito.json").write_text(json.dumps({"applicate": ["A", "B", "C", "S"], "non_applicate": []}),
                                           encoding="utf-8")
aggiunte = verifica.Verifica.correzioni(finto, registro)
dati = json.loads(f.read_text(encoding="utf-8"))
righe = []
punti = [{"id": "B", "esito": "correggi", "blocco_md": None}]
stato = types.SimpleNamespace(punti=punti, elementi=[], confrontabili=set(), righe_simboli={}, raw=raw, suffisso="",
                              campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
righe.append(verifica.Verifica.stato(stato, registro)["riga"])
esito_dopo = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))["applicate"]
# pdf2md rigenera il .md con le correzioni di adesso: applicate e tolte svuotate
import pdf2md
blocchi = ["the x and u and p here zz"]
pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], raw, "")
righe.append(verifica.Verifica.stato(stato, registro)["riga"])
dati_dopo = json.loads(f.read_text(encoding="utf-8"))
print(json.dumps({"tenute": [[c["id"], c["dopo"]] for c in dati["correzioni"]], "tolte": dati.get("tolte"),
                  "aggiunte": [[c["id"], c["dopo"]] for c in aggiunte], "righe": righe, "esito_dopo": esito_dopo,
                  "blocchi": blocchi, "tolte_dopo": dati_dopo.get("tolte")}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ANNULLATE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, dict) and visto["tenute"] == [["B", "v"], ["S", "b"], ["C", "r"]]
        and visto["tolte"] == ["A", "C"] and visto["aggiunte"] == [["C", "r"]])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione annullata nel registro esce dal file delle correzioni, una cambiata "
      "vi entra con il dopo nuovo, quella della tabella dei simboli resta")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])
righe = visto.get("righe") if isinstance(visto, dict) else None
bene = (isinstance(righe, list) and len(righe) == 2
        and "2 correzioni annullate da togliere dal .md con --aggiorna" in righe[0] and not righe[0].startswith("verificato")
        and righe[1].startswith("verificato") and visto["esito_dopo"] == ["B", "S"]
        and visto["blocchi"] == ["the x and v and r here b"] and visto["tolte_dopo"] is None)
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione annullata che il .md porta ancora tiene il documento in corso, "
      "finche' pdf2md non lo rigenera senza di lei e svuota le tolte")
if not bene:
    print("      " + str(visto))

# Una correzione della tabella dei simboli vale finche' le sue righe sono confermate: ritirata la conferma, esce dal
# file come una del registro annullata; e una correzione uscita che pdf2md non aveva mai applicato non va fra le
# tolte, perche' il .md non la porta e non c'e' niente da rigenerare
GUIDA_RITIRATE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + """raw = Path(sys.argv[2])
f = raw / "correzioni.json"
punti = [{"id": "P1", "pagina": 1, "esito": "", "proposta": {"origine": "simboli", "prima": "a", "dopo": "b",
                                                              "righe_simboli": ["F1 U+0061"]}}]
def tabella(conferma):
    return {("F1", "a"): {"font": "F1", "codice": "U+0061", "vale": "b", "conferma": conferma, "chi": "Bea"}}
# la persona conferma la riga: la correzione entra, con le righe della tabella che usa
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti, righe_simboli=tabella("si"))
entrate = [[c["id"], c.get("righe_simboli")] for c in verifica.Verifica.correzioni(finto, {})]
# pdf2md l'ha applicata, e il punto non c'e' piu'; la conferma resta: la correzione resta
(raw / "correzioni-esito.json").write_text(json.dumps({"applicate": ["P1"], "non_applicate": []}), encoding="utf-8")
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli=tabella("si"))
verifica.Verifica.correzioni(finto, {})
resta = [c["id"] for c in json.loads(f.read_text(encoding="utf-8"))["correzioni"]]
# la persona ritira la conferma: la correzione esce, e il .md la porta ancora
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli=tabella("no"))
verifica.Verifica.correzioni(finto, {})
dati = json.loads(f.read_text(encoding="utf-8"))
esito = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))["applicate"]
# una correzione del registro annullata prima che pdf2md l'applicasse: esce, e non c'e' niente da togliere dal .md
for g in raw.glob("correzioni*.json"):
    g.unlink()
f.write_text(json.dumps({"correzioni": [{"id": "A", "pagina": 1, "prima": "x", "dopo": "y", "origine": "registro"}]}),
             encoding="utf-8")
(raw / "correzioni-esito.json").write_text(json.dumps({"applicate": [], "non_applicate": []}), encoding="utf-8")
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli={})
registro = {"A": {"id": "A", "pagina": "1", "esito": "", "prima": "x", "dopo": "y"}}
verifica.Verifica.correzioni(finto, registro)
mai = json.loads(f.read_text(encoding="utf-8"))
stato = types.SimpleNamespace(punti=[], elementi=[], confrontabili=set(), righe_simboli={}, raw=raw, suffisso="",
                              campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
riga = verifica.Verifica.stato(stato, registro)["riga"]
print(json.dumps({"entrate": entrate, "resta": resta, "dopo": [c["id"] for c in dati["correzioni"]],
                  "tolte": dati.get("tolte"), "esito": esito, "mai": [c["id"] for c in mai["correzioni"]],
                  "mai_tolte": mai.get("tolte"), "riga": riga}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RITIRATE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, dict) and visto["entrate"] == [["P1", ["F1 U+0061"]]] and visto["resta"] == ["P1"]
        and visto["dopo"] == [] and visto["tolte"] == ["P1"] and visto["esito"] == [])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione della tabella dei simboli resta finche' le sue righe sono "
      "confermate, e ritirata la conferma esce dal file e va fra le tolte")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])
bene = (isinstance(visto, dict) and visto["mai"] == [] and visto["mai_tolte"] is None
        and visto["riga"].startswith("verificato"))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione annullata che pdf2md non aveva mai applicato esce dal file "
      "senza andare fra le tolte, e non tiene il documento in corso")
if not bene:
    print("      " + str(visto))

# Una correzione della tabella dei simboli regge in un capitolo solo se la riga vale li': nel capitolo dove la persona ha
# detto «no» all'esempio della riga confermata altrove, la correzione non entra; in un capitolo dove non l'ha rifiutata,
# si'
GUIDA_CAPITOLO = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + """raw = Path(sys.argv[2])
punti = [{"id": "P1", "pagina": 1, "esito": "", "proposta": {"origine": "simboli", "prima": "a", "dopo": "b",
                                                              "righe_simboli": ["F1 U+0061"]}}]
esiti = {}
for nome, rifiutata, conferma, voce in (("rifiutata qui", "L", "si", ""), ("rifiutata altrove", "M", "si", ""),
                                       ("simbolo del capitolo, riga poi no", "L", "no", {"simbolo": "b", "chi": "Bea"})):
    for g in raw.glob("correzioni*.json"):
        g.unlink()
    righe = {("F1", "a"): {"font": "F1", "codice": "U+0061", "vale": "b", "conferma": conferma, "chi": "Ada",
                           "confermata_in": json.dumps(["K"]), "rifiutata_in": json.dumps([rifiutata]),
                           "rifiuti": json.dumps({rifiutata: voce})}}
    finto = types.SimpleNamespace(raw=raw, suffisso="-L", punti=punti, righe_simboli=righe)
    esiti[nome] = [c["id"] for c in verifica.Verifica.correzioni(finto, {})]
# i file delle correzioni salvati con il segno iniziale, che fermati_sui_conflitti lascia passare, si leggono
(raw / "correzioni-L.json").write_text(json.dumps({"correzioni": []}), encoding="utf-8-sig")
(raw / "correzioni-esito-L.json").write_text(json.dumps({"applicate": [], "non_applicate": []}), encoding="utf-8-sig")
try:
    esiti["con il segno"] = [c["id"] for c in verifica.Verifica.correzioni(finto, {})]
except ValueError as e:
    esiti["con il segno"] = str(e)
# e cosi' in ogni altro punto che li legge: le correzioni applicate, che il rapporto conta, lo stato, e pdf2md, che le
# applica al .md
import pdf2md
(raw / "correzioni-L.json").write_text(json.dumps({"correzioni": [{"id": "A", "pagina": 1, "prima": "x", "dopo": "y"}]}),
                                       encoding="utf-8-sig")
(raw / "correzioni-esito-L.json").write_text(json.dumps({"applicate": ["A"], "non_applicate": []}), encoding="utf-8-sig")
try:
    esiti["con il segno, applicate"] = [c["id"] for c in verifica.Verifica.correzioni_applicate(finto)]
except ValueError as e:
    esiti["con il segno, applicate"] = str(e)
try:
    stato = types.SimpleNamespace(punti=[], elementi=[], confrontabili=set(), righe_simboli={}, raw=raw, suffisso="-L",
                                  campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
    esiti["con il segno, stato"] = verifica.Verifica.stato(stato, {})["riga"].split(" ")[0]
except ValueError as e:
    esiti["con il segno, stato"] = str(e)
blocchi = ["a x b"]
try:
    pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], raw, "-L")
    esiti["con il segno, pdf2md"] = blocchi[0]
except ValueError as e:
    esiti["con il segno, pdf2md"] = str(e)
print(json.dumps(esiti))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAPITOLO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = r.returncode == 0 and visto == {"rifiutata qui": [], "rifiutata altrove": ["P1"],
                                       "simbolo del capitolo, riga poi no": ["P1"], "con il segno": ["P1"],
                                       "con il segno, applicate": ["A"], "con il segno, stato": "verificato",
                                       "con il segno, pdf2md": "a y b"}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione della tabella dei simboli non regge nel capitolo dove la persona "
      "ha detto «no» all'esempio della riga confermata altrove, e regge in un capitolo dove non l'ha rifiutata, e dove "
      "ha scritto il suo simbolo anche se poi la riga e' diventata «no»; i file "
      "delle correzioni salvati con il segno iniziale si leggono, nella verifica e in pdf2md")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Una correzione confermata che pdf2md non ha ancora applicato tiene il documento in corso; applicata, no
GUIDA3_CORR = GUIDA3.replace("s = verifica.Verifica.stato(finto, registro)", '''import json as j
(finto.raw / "correzioni.json").write_text(j.dumps({"correzioni": [{"id": "a", "pagina": 1, "prima": "x", "dopo": "y"}]}), encoding="utf-8")
righe = [verifica.Verifica.stato(finto, registro)["riga"]]
(finto.raw / "correzioni-esito.json").write_text(j.dumps({"applicate": ["a"], "non_applicate": []}), encoding="utf-8")
righe.append(verifica.Verifica.stato(finto, registro)["riga"])
s = {"chi": [], "riga": righe}''')
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA3_CORR, str(QUI), t,
                        json.dumps({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])["riga"]
except (ValueError, IndexError, KeyError, TypeError):
    visto = None
bene = (isinstance(visto, list) and len(visto) == 2 and visto[0].startswith("in corso")
        and "1 correzioni confermate da applicare con --aggiorna" in visto[0] and visto[1].startswith("verificato"))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione confermata e non ancora applicata tiene il documento in corso")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# La colonna conferma della tabella dei simboli: si' e no scritti in piu' modi; una parola o una domanda non e' un
# carattere, non va nel .md, e la riga resta da confermare
GUIDA_CONFERMA = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
valori = {c: verifica.valore_attivo({"vale": "V", "stato": "proposta", "conferma": c})
          for c in ("yes", "si'", "Si.", "no.", "giusto", "ok?", "fi", "\u2212", "", "y", "n", "No,", "no grazie", "si, ok")}
punti = [{"id": "P1", "pagina": 1, "esito": "", "proposta": {"origine": "simboli", "prima": "a", "dopo": "b",
                                                              "righe_simboli": ["F1 U+0061"]}}]
aggiunte = []
for conf in ("yes", "confermo"):
    for f in raw.glob("correzioni*.json"):
        f.unlink()
    finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti,
                                  righe_simboli={("F1", "a"): {"font": "F1", "codice": "U+0061", "vale": "b", "conferma": conf, "chi": "p"}})
    aggiunte.append(len(verifica.Verifica.correzioni(finto, {})))
print(json.dumps({"valori": valori, "aggiunte": aggiunte}))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CONFERMA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == {"valori": {"yes": "V", "si'": "V", "Si.": "V", "no.": None, "giusto": None, "ok?": None, "fi": "fi",
                            "\u2212": "\u2212", "": "V", "y": "y", "n": "n", "No,": None, "no grazie": None,
                            "si, ok": None}, "aggiunte": [1, 0]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una conferma che non si riconosce non diventa testo del .md")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# index.md tiene le sue fini riga: con LF resta LF, anche su Windows
with tempfile.TemporaryDirectory() as t:
    cart = Path(t)
    (cart / "index.md").write_bytes(("# Doc" + A + "- Convertito: x" + A + "- Verifica: in corso" + A).encode("utf-8"))
    a = json.dumps({"md": ["Il testo e' in italiano."], "suffisso": "", "riga": "verificato"})
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA2, str(QUI), str(cart), a], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    dopo = (cart / "index.md").read_bytes()
bene = r.returncode == 0 and b"- Verifica: verificato" in dopo and chr(13).encode() not in dopo
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "index.md con le fini riga LF resta LF dopo la riga della verifica")
if not bene:
    print("      " + repr(dopo) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# Una conferma che non si riconosce, scritta su una riga del capitolo B, non tiene da confermare il capitolo A
GUIDA_IGNOTA = GUIDA_SIMBOLI.split("passi = [capitolo(")[0] + '''capitolo(Pagina("a", "FontA", True), "A")
capitolo(Pagina("b", "FontB", True), "B")
f = raw / "simboli.csv"
with open(f, encoding="utf-8-sig", newline="") as h:
    rd = csv.DictReader(h, delimiter=";")
    campi, righe = rd.fieldnames, list(rd)
for r in righe:
    if r["font"] == "FontB":
        r["conferma"] = "giusto"
with open(f, "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
    w.writeheader()
    w.writerows(righe)
print(json.dumps([capitolo(Pagina("a", "FontA", True), "A")["da_confermare"], capitolo(Pagina("b", "FontB", True), "B")["da_confermare"]]))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_IGNOTA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [1, 1]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una conferma non riconosciuta di un capitolo non tiene da confermare gli altri")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# le righe rientrate sotto la riga della verifica restano
caso_indice("le righe rientrate sotto la riga della verifica restano",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: vecchia" + A + "  nota della persona" + A, "verificato",
            ["- Verifica: verificato" + A + "  nota della persona" + A], ["vecchia"])
caso_indice("le voci rientrate sotto il capitolo restano",
            "# Libro" + A + "- [cap1.md](cap1.md) · Verifica: x" + A + "  - 1.1 Introduzione" + A, "verificato",
            ["- [cap1.md](cap1.md) · Verifica: verificato" + A + "  - 1.1 Introduzione" + A], [": x"], suffisso="-cap1")

# Gli elementi chiusi dai giudici o da una regola generale non sono «visti da una persona»; una riga corta del
# registro ferma la verifica, che riscritta intera la farebbe sembrare decisa; le sezioni scritte a mano; il salto
# del confronto dei segni si conta
GUIDA_VARIE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
import collections, csv
punti = [{"id": "a", "esito": "ok", "blocco_md": 0}, {"id": "b", "esito": "ok", "blocco_md": 1}]
finto = types.SimpleNamespace(punti=punti, elementi=[{"tipo": "testo", "fonti": [1]}] * 2, confrontabili={"testo"},
                              righe_simboli={}, raw=raw, suffisso="",
                              campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
riga = verifica.Verifica.stato(finto, {"a": {"chi": "giudici 3/3"}, "b": {"chi": "Persona Due"}})["riga"]
campi = ["id", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota", "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
(raw / "registro.csv").write_text(";".join(campi) + chr(10) + "P1" + chr(10), encoding="utf-8-sig")
pr = [{"id": "P1", "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None}]
f2 = types.SimpleNamespace(raw=raw, suffisso="", punti=pr, REFUSO_L=verifica.Verifica.REFUSO_L,
                           CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
try:
    stato_corta = verifica.Verifica.registro(f2)["P1"]["stato"]
except SystemExit as e:
    stato_corta = "fermo" if "meno campi dell'intestazione (P1)" in str(e) and "va sistemato a mano" in str(e) else str(e)
except Exception as e:
    stato_corta = type(e).__name__
sezioni = [sorted(verifica.leggi_sezioni({"sezioni": v})) for v in ("a,b", '["a", "b"]', "")]
f3 = types.SimpleNamespace(sostituzioni={"z": 1}, stat=collections.Counter())
verifica.Verifica.segni_testo(f3, {"zone": ["z"]}, {}, [], [])
(raw / "registro.csv").write_text(";".join(campi) + chr(10) + "P1;testo;1" + ";" * 12 + chr(10) + "Z9" + ";" * 14 + chr(10),
                                  encoding="utf-8-sig")
try:
    verifica.Verifica.registro(f2)
    f4 = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli={})
    verifica.Verifica.correzioni(f4, verifica.Verifica.registro(f2))
    storia = "ok"
except Exception as e:
    storia = type(e).__name__
vuota = {"vale": "", "stato": "da decidere", "conferma": "si", "sezioni": ""}
senza_valore = [verifica.valore_attivo(vuota), len(verifica.simboli_da_confermare({1: vuota}, "-"))]
firme = [verifica.chiuso_da_regola(c) for c in ("giudici 3/3", "Giudici Persona Due", "regola generale: la l", "Persona Due Giudici")]
print(json.dumps({"riga": riga, "corta": stato_corta, "sezioni": sezioni, "segni": sum(f3.stat.values()),
                  "storia": storia, "senza_valore": senza_valore, "firme": firme}))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_VARIE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, dict) and "1 visti da una persona, 1 chiusi dai giudici o da una regola generale" in visto["riga"]
        and visto["corta"] == "fermo" and visto["sezioni"] == [["a,b"], ["a", "b"], []] and visto["segni"] == 1
        and visto["storia"] == "ok" and visto["senza_valore"] == [None, 1] and visto["firme"] == [True, False, True, False])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "chiusi dai giudici non e' visti da una persona; una riga corta del registro; le sezioni; il salto dei segni")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# nel campione «Ok.» e «si'» sono un ok, e un errore si nomina nella riga dello stato
GUIDA_CAMPIONE_OKP = GUIDA_CAMPIONE_PIENO.replace('"esito": "ok", "chi": "una persona"', '"esito": "Ok.", "chi": "una persona"')
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE_OKP, str(QUI), str(Path(t) / "doc" / "_raw")],
                       capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
r2, visto2 = stato_finto({"estratti": 2, "rivisti": 2, "errori": 1, "corretti": 0, "errori_id": ["K7"]})
bene = (isinstance(visto, dict) and visto.get("errori") == 0 and isinstance(visto2, dict)
        and "1 errori trovati nel campione (da studiare: K7)" in visto2.get("riga", ""))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "nel campione «Ok.» e' un ok, e la riga dello stato nomina le righe con un errore")
if not bene:
    print("      " + str(visto) + " " + str(visto2))

# index.md in conflitto resta com'era; una voce «* » sotto la riga dello stato resta
caso_indice("index.md con i marcatori di un conflitto resta com'era, e lo si dice",
            "# Doc" + A + "<<<<<<< HEAD" + A + "- Verifica: a" + A + "=======" + A + "- Verifica: b" + A + ">>>>>>> altro" + A,
            "verificato", ["=======" + A, "- Verifica: a" + A], ["verificato"], avviso="porta i marcatori di un conflitto")
caso_indice("una nota della persona senza rientro sotto la riga della verifica resta",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: in corso" + A + "Nota: il capitolo 3 va riletto" + A, "verificato",
            ["- Verifica: verificato" + A + "Nota: il capitolo 3 va riletto" + A], ["in corso"])
caso_indice("una nota della persona con «elementi:» sotto la riga della verifica resta",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: vecchia" + A + "Nota: tre elementi: da rileggere a mano" + A,
            "verificato", ["- Verifica: verificato" + A + "Nota: tre elementi: da rileggere a mano" + A], ["vecchia"])
caso_indice("un titolo sottolineato non e' un conflitto, e la riga della verifica si scrive",
            "Documento" + A + "=========" + A + A + "- Convertito: x" + A + "- Verifica: vecchia" + A, "verificato",
            ["- Verifica: verificato" + A], ["vecchia"])
caso_indice("un titolo sottolineato con sette «=» non e' un conflitto",
            "Summary" + A + "=======" + A + A + "- Convertito: x" + A + "- Verifica: vecchia" + A, "verificato",
            ["- Verifica: verificato" + A], ["vecchia"])
caso_indice("una riga dentro un recinto di codice resta com'e', e si scrive la riga vera",
            "# Doc" + A + "```" + A + "- Verifica: esempio" + A + "```" + A + "- Convertito: x" + A + "- Verifica: vecchia" + A,
            "verificato", ["```" + A + "- Verifica: esempio" + A + "```", "- Verifica: verificato" + A], ["vecchia"])
caso_indice("due note della persona sotto la riga della verifica restano, anche con le forme dello stato",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: in corso" + A + "Nota: il capitolo 3 va riletto" + A
            + "Nota: 2 punti da guardare li controlla la persona" + A, "verificato",
            ["- Verifica: verificato" + A + "Nota: il capitolo 3 va riletto" + A + "Nota: 2 punti da guardare"], ["in corso"])
caso_indice("una riga dentro un recinto di tilde resta com'e', e si scrive la riga vera",
            "# Doc" + A + "~~~" + A + "- Verifica: esempio" + A + "~~~" + A + "- Convertito: x" + A + "- Verifica: vecchia" + A,
            "verificato", ["~~~" + A + "- Verifica: esempio" + A + "~~~", "- Verifica: verificato" + A], ["vecchia"])
for recinto in (("````", "```" + A, "````"), ("  ```", "", "  ```"), ("```", "```python" + A, "```")):
    caso_indice(f"una riga dentro il recinto «{recinto[0].strip()}» resta com'e', e si scrive la riga vera",
                "# Doc" + A + recinto[0] + A + recinto[1] + "- Verifica: esempio" + A + recinto[2] + A + "- Convertito: x" + A
                + "- Verifica: vecchia" + A, "verificato", ["- Verifica: esempio" + A, "- Verifica: verificato" + A], ["vecchia"])
caso_indice("un recinto mai chiuso vale fino alla fine: la riga citata resta, e manca il posto per la riga",
            "# Doc" + A + "```" + A + "- Verifica: esempio" + A + A + "- Convertito: x" + A + "- Verifica: vecchia" + A,
            "verificato", ["- Verifica: esempio" + A, "- Verifica: vecchia" + A], ["verificato"], avviso=True)
caso_indice("due righe della verifica nella testata: si aggiorna la prima, e le altre si dicono",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: in corso" + A + "- Verifica: verificato il 2026-01-01" + A,
            "verificato", ["- Verifica: verificato" + A, "- Verifica: verificato il 2026-01-01" + A], ["in corso"], avviso="porta 2 righe della verifica nella testata")
caso_indice("una riga che comincia con un codice in linea di tre apici inversi non apre un recinto",
            "# Doc" + A + "```x``` nota" + A + "- Convertito: x" + A + "- Verifica: vecchia" + A,
            "verificato", ["```x``` nota" + A, "- Verifica: verificato" + A], ["vecchia"])
caso_indice("una voce con l'asterisco sotto la riga della verifica resta",
            "# Doc" + A + "- Convertito: x" + A + "- Verifica: vecchia" + A + "* nota della persona" + A, "verificato",
            ["- Verifica: verificato" + A + "* nota della persona" + A], ["vecchia"])

# un registro o una tabella dei simboli con i marcatori di un conflitto fermano la verifica, e lo dicono
GUIDA_CONFLITTO = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
(raw / "registro.csv").write_text("id;esito" + chr(10) + "<<<<<<< HEAD" + chr(10) + "P1;ok" + chr(10) + "=======" + chr(10)
                                  + "P1;correggi" + chr(10) + ">>>>>>> altro" + chr(10), encoding="utf-8-sig")
try:
    verifica.Verifica.fermati_sui_conflitti(types.SimpleNamespace(raw=raw, suffisso=""))
    fermo = "non si ferma"
except SystemExit as e:
    fermo = str(e)
(raw / "simboli.csv").write_text("font;codice" + chr(10) + "<<<<<<< HEAD" + chr(10), encoding="utf-8-sig")
try:
    verifica.leggi_simboli(raw / "simboli.csv")
    simboli = "letta"
except ValueError as e:
    simboli = str(e)
pulito = Path(sys.argv[2]) / "pulito"
pulito.mkdir()
try:
    verifica.Verifica.fermati_sui_conflitti(types.SimpleNamespace(raw=pulito, suffisso=""))
    silenzio = "tace"
except SystemExit as e:
    silenzio = str(e)
altri = []
for nome in ("simboli.csv", "campione.csv", "correzioni.json", "correzioni-esito.json", "simboli-conteggi.json"):
    d = Path(sys.argv[2]) / ("c-" + nome)
    d.mkdir()
    (d / nome).write_text("<<<<<<< HEAD" + chr(10), encoding="utf-8")
    try:
        verifica.Verifica.fermati_sui_conflitti(types.SimpleNamespace(raw=d, suffisso=""))
        altri.append("non si ferma")
    except SystemExit as e:
        altri.append(str(e))
# il registro con una riga di storia scritta a mano non si svuota; il carattere con il punto in coda
(raw / "registro.csv").write_text("id;pagina;esito;chi" + chr(10) + "P1;1;ok;Persona Due" + chr(10) + "Z9;p. 4;ok;Persona Tre" + chr(10), encoding="utf-8-sig")
pr = [{"id": "P1", "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None}]
f2 = types.SimpleNamespace(raw=raw, suffisso="", punti=pr, REFUSO_L=verifica.Verifica.REFUSO_L,
                           CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
try:
    verifica.Verifica.registro(f2)
    t_reg = (raw / "registro.csv").read_text(encoding="utf-8-sig")
    storia = "p. 4" in t_reg and "Persona Tre" in t_reg and "Persona Due" in t_reg
except Exception as e:
    storia = type(e).__name__
punto = [verifica.valore_attivo({"vale": "V", "stato": "proposta", "conferma": c}) for c in ("ff.", "=.", ".")]
romani = [verifica.numero_di_pagina(t) for t in ("xii", "XIV", "12", "Civil", "MIX", "vivid", "Ill.")]
# una correzione con la pagina scritta a mano: dal numero che porta, o non si applica e lo si dice
f5 = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli={}, esiti_ignoti=[])
for g in raw.glob("correzioni*.json"):
    g.unlink()
reg = {"Z8": {"id": "Z8", "pagina": "p. 4", "esito": "correggi", "prima": "a", "dopo": "b"},
       "Z9": {"id": "Z9", "pagina": "", "esito": "correggi", "prima": "c", "dopo": "d"}}
try:
    corr = [[c["id"], c["pagina"]] for c in verifica.Verifica.correzioni(f5, reg)] + list(getattr(f5, "correzioni_senza_pagina", []))
except Exception as e:
    corr = type(e).__name__
setext = verifica.re.search(verifica.MARCATORE_CONFLITTO, "Doc" + chr(10) + "=========" + chr(10), verifica.re.M) is None
doppie = []
for nome, corpo in (("registro.csv", "id;esito;chi" + chr(10) + "P1;correggi;Persona Due" + chr(10) + "P1;ok;Persona Tre" + chr(10)),
                    ("simboli.csv", "font;codice;conferma" + chr(10) + "F;U+0061;no" + chr(10) + "F;U+0061;si" + chr(10)),
                    ("registro.csv", "id;esito;chi" + chr(10) + ";ok;Persona Due" + chr(10)),
                    ("registro.csv", "id;esito;chi" + chr(10) + "P1;ok;Persona Due;nota oltre l'intestazione" + chr(10)),
                    ("campione.csv", "id;tipo" + chr(10) + "3c81c99a;riga di tabella" + chr(10) + "3c81c99a;riga di tabella" + chr(10)),
                    ("registro.csv", "id;esito;chi;mia_nota" + chr(10) + "P1;ok;Persona Due;da rileggere" + chr(10)),
                    ("simboli.csv", "font;codice;conferma" + chr(10) + "FontZ;;si" + chr(10)),
                    ("campione.csv", "id;tipo;commento" + chr(10) + "ab12;testo;manca la virgola; e il punto" + chr(10)),
                    ("registro.csv", ("id;esito;chi" + chr(10) + "P1;ok;Niccol\xf2" + chr(10)).encode("cp1252"))):
    d = Path(sys.argv[2]) / ("d-" + nome + str(len(doppie)))
    d.mkdir()
    if isinstance(corpo, bytes):
        (d / nome).write_bytes(corpo)
    else:
        (d / nome).write_text(corpo, encoding="utf-8-sig")
    try:
        verifica.Verifica.fermati_sui_conflitti(types.SimpleNamespace(raw=d, suffisso=""))
        doppie.append("non si ferma")
    except SystemExit as e:
        doppie.append(str(e))
print(json.dumps([fermo, simboli, silenzio, altri, storia, punto, romani, corr, setext, doppie]))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CONFLITTO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, list) and "_raw/registro.csv porta i marcatori di un conflitto" in visto[0]
        and "simboli.csv porta i marcatori di un conflitto" in visto[1] and visto[2] == "tace"
        and all("porta i marcatori di un conflitto" in x for x in visto[3]) and visto[4] is True
        and visto[5] == ["ff", "=", "."] and visto[6] == [True, True, True, False, False, False, False]
        and visto[7] == [["Z8", 4], "Z9"] and visto[8] is True
        and "porta due righe con l'identificativo P1" in visto[9][0] and "porta due righe per F U+0061" in visto[9][1]
        and "porta una riga senza identificativo" in visto[9][2] and "piu' campi dell'intestazione" in visto[9][3] and visto[9][4] == "non si ferma"
        and "colonne che la verifica non scrive (mia_nota)" in visto[9][5] and "senza il loro codice" in visto[9][6]
        and "piu' campi dell'intestazione (ab12)" in visto[9][7] and "non e' in UTF-8" in visto[9][8])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "i file in conflitto fermano la verifica, e senza conflitti tace; il registro non si svuota; "
      "il punto in coda alla conferma; i numeri romani")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# index.md con le fini riga miste: ogni riga tiene la sua, e cambia la sola riga della verifica
with tempfile.TemporaryDirectory() as t:
    cart = Path(t)
    (cart / "index.md").write_bytes(b"# Doc" + bytes([13, 10]) + b"- Convertito: x" + bytes([10]) + b"- Verifica: in corso" + bytes([10])
                                    + bytes([10]) + b"Nota a mano" + bytes([10]))
    a = json.dumps({"md": ["Il testo e' in italiano."], "suffisso": "", "riga": "verificato"})
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA2, str(QUI), str(cart), a], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    dopo = (cart / "index.md").read_bytes()
atteso = (b"# Doc" + bytes([13, 10]) + b"- Convertito: x" + bytes([10]) + b"- Verifica: verificato" + bytes([10]) + bytes([10])
          + b"Nota a mano" + bytes([10]))
bene = r.returncode == 0 and dopo == atteso
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "index.md con le fini riga miste: ogni riga tiene la sua")
if not bene:
    print("      " + repr(dopo) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# index.md con le fini riga CRLF resta CRLF
with tempfile.TemporaryDirectory() as t:
    cart = Path(t)
    (cart / "index.md").write_bytes(("# Doc" + A + "- Convertito: x" + A + "- Verifica: in corso" + A).replace(A, chr(13) + A).encode("utf-8"))
    a = json.dumps({"md": ["Il testo e' in italiano."], "suffisso": "", "riga": "verificato"})
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA2, str(QUI), str(cart), a], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    dopo = (cart / "index.md").read_bytes()
bene = r.returncode == 0 and b"- Verifica: verificato" + bytes([13, 10]) in dopo and dopo.count(bytes([13, 10])) == 3
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "index.md con le fini riga CRLF resta CRLF dopo la riga della verifica")
if not bene:
    print("      " + repr(dopo) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# una riga di storia con un esito che non si riconosce si dice, e un esito da correggere tiene il documento in corso
GUIDA_STORIA = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
campi = ["id", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota", "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
(raw / "registro.csv").write_text(";".join(campi) + chr(10) + "P1;testo;1;;;;;;;;;ok;Persona Due;;" + chr(10)
                                  + "Z7;testo;3;;;;;;a;b;;corregi;Persona Due;;" + chr(10), encoding="utf-8-sig")
pr = [{"id": "P1", "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None}]
f2 = types.SimpleNamespace(raw=raw, suffisso="", punti=pr, REFUSO_L=verifica.Verifica.REFUSO_L,
                           CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
verifica.Verifica.registro(f2)
punti = [{"id": "P1", "esito": "ok", "blocco_md": None}]
f3 = types.SimpleNamespace(punti=punti, elementi=[], confrontabili=set(), righe_simboli={}, raw=raw, suffisso="",
                           campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0}, esiti_ignoti=f2.esiti_ignoti)
riga = verifica.Verifica.stato(f3, {"P1": {"chi": "Persona Due"}})["riga"]
print(json.dumps([[x[0] for x in f2.esiti_ignoti], riga, verifica.chiuso_da_regola("regola generale della l dentro un numero")]))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_STORIA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, list) and visto[0] == ["Z7"] and visto[1].startswith("in corso")
        and "1 righe del registro con un esito da correggere" in visto[1] and visto[2] is True)
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una riga di storia con un esito che non si riconosce si dice, e tiene il documento in corso")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# La riga dello stato vale per il .md su cui la verifica l'ha calcolata: pdf2md la rimette in index.md solo se il
# .md e' ancora quello; e index.md non si riscrive per intero: le righe della persona nella testata restano, e un
# index.md in conflitto resta com'era
GUIDA_INDICE_PDF2MD = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + """cart = Path(sys.argv[2])
raw = cart / "_raw"
raw.mkdir()
import pdf2md
A = chr(10)
md = cart / "testo.md"
md.write_text("Il testo verificato." + A, encoding="utf-8")
finto = types.SimpleNamespace(punti=[], elementi=[], confrontabili=set(), righe_simboli={}, raw=raw, suffisso="",
                              md_sha256=pdf2md.impronta_md(md),
                              campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
verifica.Verifica.stato(finto, {})
righe = [pdf2md.riga_verifica(raw, "", md)]
# le sole fini riga cambiano, come fra due macchine: il testo e' lo stesso, e la riga vale
md.write_bytes(b"Il testo verificato.\\r\\n")
righe.append(pdf2md.riga_verifica(raw, "", md))
# la lettura cambia e pdf2md rigenera il .md: la riga non dice piu' verificato
md.write_text("Il testo rigenerato." + A, encoding="utf-8")
righe.append(pdf2md.riga_verifica(raw, "", md))
# uno stato che non dice su quale .md e' calcolato non si ripete
f = raw / "stato-verifica.json"
s = json.loads(f.read_text(encoding="utf-8"))
del s["md_sha256"]
f.write_text(json.dumps(s), encoding="utf-8")
righe.append(pdf2md.riga_verifica(raw, "", md))
# index.md: le righe della persona nella testata restano dove stavano
nuovo = A.join(["# Doc", "", "- Original PDF: [a.pdf](a.pdf)", "- Converted: oggi", "- Verification: in corso", "",
                "## Contents", "", "- uno", ""])
vecchio = A.join(["# Doc", "", "Una nota sotto il titolo.", "", "- Original PDF: [a.pdf](a.pdf)", "- Pages: 3",
                  "- Converted: ieri", "- Verification: verificato", "Nota di Bea: la pagina 3 va riletta", "",
                  "```", "- Pages: 99", "## dentro un recinto", "<<<<<<< citato", "```", "",
                  "## Contents", "", "- vecchio", ""])
ind = cart / "index.md"
ind.write_text(vecchio, encoding="utf-8")
pdf2md.scrivi_indice(cart, nuovo)
una = ind.read_text(encoding="utf-8")
pdf2md.scrivi_indice(cart, nuovo)
due = ind.read_text(encoding="utf-8")
# un index.md senza righe della persona si riscrive com'e' quello nuovo
ind.write_text(nuovo.replace("in corso", "verificato"), encoding="utf-8")
pdf2md.scrivi_indice(cart, nuovo)
pulito = ind.read_text(encoding="utf-8") == nuovo
# un index.md in conflitto resta com'era, e l'avviso lo dice
conflitto = A.join(["# Doc", "<<<<<<< HEAD", "- Verification: a", "=======", "- Verification: b", ">>>>>>> altro", ""])
ind.write_text(conflitto, encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(cart, nuovo)
avvisi_conflitto = list(pdf2md.avvisi)
# il sommario si riscrive: una riga della persona in mezzo all'elenco si dice e si salva accanto, prima
def tolte(c):
    f = c / "index-righe-tolte.txt"
    return f.read_text(encoding="utf-8") if f.exists() else None
nota = "Nota di Bea nel sommario"
# in un libro la riga di una sezione la scrive pdf2md, e la verifica ne aggiorna la coda: si riscrive, e non si salva
sezione = "- [x.md](x.md) — PDF p. 1-2 · Verification: in corso"
libro = nuovo.replace("- uno", A.join(["- uno", "- [x.md](x.md) — PDF p. 1-2"]))
libro_ora = nuovo.replace("- uno", A.join(["- uno bis", sezione]))
due_c = cart / "due"
(due_c / "_raw").mkdir(parents=True)
pdf2md.scrivi_indice(due_c, libro)   # il primo giro lascia in _raw l'indice generato
(due_c / "index.md").write_text(nuovo.replace("- uno", A.join(["- uno", nota, sezione])), encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(due_c, libro_ora)
con = {"index": (due_c / "index.md").read_text(encoding="utf-8"), "tolte": tolte(due_c), "avvisi": list(pdf2md.avvisi)}
# un altro giro senza righe della persona: nessun avviso, e le righe salvate restano
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(due_c, libro_ora)
con["dopo"] = [tolte(due_c), list(pdf2md.avvisi)]
# un'altra riga, un altro giro: va in coda alle salvate
(due_c / "index.md").write_text(libro_ora + "Seconda nota" + A, encoding="utf-8")
pdf2md.scrivi_indice(due_c, libro_ora)
con["coda"] = tolte(due_c)
# la riga di una sezione che il programma non scrive, in un documento senza sezioni, e una nota in coda alla riga di
# una sezione sono della persona: si dicono e si salvano
quattro_c = cart / "quattro"
(quattro_c / "_raw").mkdir(parents=True)
pdf2md.scrivi_indice(quattro_c, nuovo)
appunti = "- [appunti.md](appunti.md) — PDF p. 3: la tabella va riletta con il PDF in mano"
(quattro_c / "index.md").write_text(nuovo.replace("- uno", A.join(["- uno", appunti])), encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(quattro_c, nuovo)
cinque_c = cart / "cinque"
(cinque_c / "_raw").mkdir(parents=True)
pdf2md.scrivi_indice(cinque_c, libro)
con_nota = sezione + " — NOTA: capitolo da rifare, mancano due pagine"
(cinque_c / "index.md").write_text(nuovo.replace("- uno", A.join(["- uno", con_nota])), encoding="utf-8")
avvisi_a = list(pdf2md.avvisi)
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(cinque_c, libro_ora)
forma = {"a": [tolte(quattro_c), avvisi_a], "b": [tolte(cinque_c), list(pdf2md.avvisi)]}
# il .md di una sezione e' cambiato dopo la verifica: la riga nuova dice «da rifare», e quella che la verifica aveva
# scritto, con la coda del suo stato, resta del programma
sei_c = cart / "sei"
(sei_c / "_raw").mkdir(parents=True)
(sei_c / "_raw" / "stato-verifica-x.json").write_text(json.dumps({"riga": "verificato il 2026-01-01 da Ada."}),
                                                     encoding="utf-8")
pdf2md.scrivi_indice(sei_c, libro)
(sei_c / "index.md").write_text(nuovo.replace("- uno", A.join(
    ["- uno", "- [x.md](x.md) — PDF p. 1-2 · Verification: verificato il 2026-01-01 da Ada."])), encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(sei_c, nuovo.replace("- uno", A.join(
    ["- uno", "- [x.md](x.md) — PDF p. 1-2 · Verification: da rifare: dopo l'ultima verifica il .md risulta cambiato"])))
forma["c"] = [tolte(sei_c), list(pdf2md.avvisi)]
# senza l'indice scritto l'ultima volta il confronto e' con le righe di ora, e l'avviso lo dice
tre_c = cart / "tre"
(tre_c / "_raw").mkdir(parents=True)
(tre_c / "index.md").write_text(nuovo.replace("- uno", A.join(["- vecchio", nota, "- uno"])), encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(tre_c, nuovo)
senza = {"index": (tre_c / "index.md").read_text(encoding="utf-8"), "tolte": tolte(tre_c), "avvisi": list(pdf2md.avvisi)}
print(json.dumps({"righe": righe, "una": una, "stabile": una == due, "pulito": pulito,
                  "conflitto": ind.read_text(encoding="utf-8") == conflitto, "avvisi": avvisi_conflitto,
                  "nuovo": nuovo, "libro_ora": libro_ora, "con": con, "senza": senza, "forma": forma}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_INDICE_PDF2MD, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
righe = visto.get("righe") if isinstance(visto, dict) else None
bene = (isinstance(righe, list) and len(righe) == 4 and righe[0].startswith("verificato") and righe[1] == righe[0]
        and righe[2].startswith("da rifare") and "cambiato" in righe[2]
        and righe[3].startswith("da rifare") and "non dice" in righe[3])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "pdf2md rimette in index.md la riga dello stato solo per il .md su cui la "
      "verifica l'ha calcolata, e per un altro .md dice che la verifica e' da rifare")
if not bene:
    print("      " + str(righe) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])
atteso = A.join(["# Doc", "", "Una nota sotto il titolo.", "", "- Original PDF: [a.pdf](a.pdf)", "- Converted: oggi",
                 "- Verification: in corso", "Nota di Bea: la pagina 3 va riletta", "",
                 "```", "- Pages: 99", "## dentro un recinto", "<<<<<<< citato", "```", "",
                 "## Contents", "", "- uno", ""])
bene = isinstance(visto, dict) and visto["una"] == atteso and visto["stabile"] is True and visto["pulito"] is True
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "pdf2md riscrive index.md tenendo nella testata le righe della persona, anche "
      "dentro un recinto di codice, e due giri danno lo stesso file")
if not bene:
    print("      " + repr(visto.get("una") if isinstance(visto, dict) else visto))
bene = (isinstance(visto, dict) and visto["conflitto"] is True
        and any("conflitto" in a and "resta com'era" in a for a in visto["avvisi"]))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "pdf2md lascia com'era un index.md che porta i marcatori di un conflitto, e lo dice")
if not bene:
    print("      " + str(visto))
con, senza = (visto.get("con"), visto.get("senza")) if isinstance(visto, dict) else (None, None)
nota = "Nota di Bea nel sommario"
bene = (isinstance(con, dict) and isinstance(senza, dict)
        and con["index"] == visto["libro_ora"] and con["tolte"] == nota + A
        and len(con["avvisi"]) == 1 and "index-righe-tolte.txt" in con["avvisi"][0] and nota in con["avvisi"][0]
        and ": 1, salvate" in con["avvisi"][0] and "manca l'indice" not in con["avvisi"][0]
        and con["dopo"] == [nota + A, []] and con["coda"] == nota + A + "Seconda nota" + A
        and senza["index"] == visto["nuovo"] and senza["tolte"] == "- vecchio" + A + nota + A
        and len(senza["avvisi"]) == 1 and ": 2, salvate" in senza["avvisi"][0] and "manca l'indice" in senza["avvisi"][0])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "pdf2md, prima di riscrivere il sommario di index.md, dice fra gli avvisi le "
      "righe che non sono sue e le salva in coda a un file accanto; le sue, e la riga di una sezione, no")
if not bene:
    print("      " + str(con) + " " + str(senza) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])
forma = visto.get("forma") if isinstance(visto, dict) else None
bene = (isinstance(forma, dict)
        and forma["a"][0] == "- [appunti.md](appunti.md) — PDF p. 3: la tabella va riletta con il PDF in mano" + A
        and any("index-righe-tolte.txt" in x for x in forma["a"][1])
        and forma["b"][0] == "- [x.md](x.md) — PDF p. 1-2 · Verification: in corso — NOTA: capitolo da rifare, mancano due "
                             "pagine" + A
        and any("index-righe-tolte.txt" in x for x in forma["b"][1]) and forma["c"] == [None, []])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una riga nella forma di una sezione che il programma non scrive, e una nota in "
      "coda alla riga di una sezione, sono della persona: pdf2md le dice e le salva; la coda che la verifica ha scritto "
      "l'ultima volta resta del programma anche quando il .md e' cambiato")
if not bene:
    print("      " + str(forma) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Il registro passa per persona.py: la regola generale sulla l non richiude una riga che una persona ha annullato o
# commentato; una riga sospetta - un valore tornato come un foglio di calcolo lo riscrive - si segnala e vale com'e':
# chiude il punto, e la sua correzione entra con il valore che il file porta. E il sommario di index.md: un recinto di
# codice scritto dalla persona si salva intero
GUIDA_PERSONA = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
import csv
A = chr(10)
CAMPI = verifica.Verifica.CAMPI_REGISTRO
def scrivi(righe):
    with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows([dict({k: "" for k in CAMPI}, **r) for r in righe])
def nel_file(rid):
    with open(raw / "registro.csv", encoding="utf-8-sig", newline="") as h:
        return next(r for r in csv.DictReader(h, delimiter=";") if r["id"] == rid)
def finto(punti):
    return types.SimpleNamespace(raw=raw, suffisso="", punti=punti, righe_simboli={}, REFUSO_L=verifica.Verifica.REFUSO_L,
                                 CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=CAMPI)
def punto(rid, tipo="testo", proposta=None):
    return {"id": rid, "tipo": tipo, "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": proposta}
visto = {"chi_l": verifica.Verifica.CHI_REGOLA_L}
# la regola generale sulla l: L1 senza niente si chiude; L2 con un commento della persona e L3 con il suo nome no
scrivi([{"id": "L1"}, {"id": "L2", "commento": "da riguardare con il PDF in mano"}, {"id": "L3", "chi": "Persona Due"}])
f = finto([punto(x, verifica.Verifica.REFUSO_L) for x in ("L1", "L2", "L3")])
try:
    reg = verifica.Verifica.registro(f)
    visto["regola_l"] = [[reg[x]["stato"], nel_file(x)["esito"], nel_file(x)["chi"], nel_file(x)["commento"][:20]] for x in ("L1", "L2", "L3")]
except BaseException as e:
    visto["regola_l"] = type(e).__name__ + ": " + str(e)
# una riga sospetta con un esito che il programma riconosce vale com'e': il punto e' visto, la correzione entra con
# il valore che il file porta, l'avviso lo dice, e non e' un esito ignoto
for g in raw.glob("*registro*"):
    g.unlink()
scrivi([{"id": "P1", "prima": "0.5O", "dopo": "0.5", "esito": "correggi", "chi": "Persona Due", "pagina": "1"}])
(raw / "confronto-registro.json").write_text(json.dumps({"righe": {"P1": {"prima": "0.5O", "dopo": "0.50", "persona": False}}}), encoding="utf-8")
f = finto([punto("P1", proposta={"prima": "0.5O", "dopo": "0.50", "origine": "lettura"})])
reg = verifica.Verifica.registro(f)
verifica.Verifica.correzioni(f, reg)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
visto["sospetta"] = [reg["P1"]["stato"], f.esiti_ignoti, [("«0.50»" in a and "«0.5»" in a) for a in f.avvisi_registro],
                     [(c["id"], c["dopo"]) for c in dati["correzioni"]], nel_file("P1")["dopo"]]
# il confronto c'e' e non porta la riga Z7, che ha un dopo senza esito: di lei non si sa chi l'ha scritto, e della
# riga P2, che il confronto dice della persona, si'
for g in raw.glob("*registro*"):
    g.unlink()
scrivi([{"id": "Z7", "prima": "AB", "dopo": "A-B", "pagina": "1"}, {"id": "P2", "prima": "AB", "dopo": "A:B", "pagina": "1"}])
(raw / "confronto-registro.json").write_text(json.dumps({"righe": {"P2": {"prima": "AB", "dopo": "A:B", "persona": True}}}), encoding="utf-8")
f = finto([punto(x, proposta={"prima": "AB", "dopo": "A/B", "origine": "lettura"}) for x in ("Z7", "P2")])
verifica.Verifica.registro(f)
visto["senza_riga"] = [f.dopo_senza_esito, f.dopo_al_primo_giro, nel_file("Z7")["dopo"],
                       A.join(verifica.Verifica.rapporto_sul_registro(f))]
# la testa del rapporto per le persone porta cio' che registro() ha trovato e il paragrafo su come si lavora
f.mappa, f.cartella = {"file": "testo.md"}, Path("doc")
st = {"riga": "in corso", "elementi": 2, "confermati": 0, "con_punti_aperti": 2, "visti": 0, "figure": 0, "punti_aperti": 2,
      "simboli_da_confermare": 0, "campione": {"rivisti": 0, "estratti": 0}}
visto["testa"] = A.join(verifica.Verifica.testa_del_rapporto(f, st, None))
# il sommario di index.md: un recinto di codice scritto dalla persona, con dentro una riga uguale a una del programma
import pdf2md
cart = raw / "doc"
(cart / "_raw").mkdir(parents=True)
nuovo = A.join(["# Doc", "", "- Converted: oggi", "", "## Contents", "", "- uno", ""])
pdf2md.scrivi_indice(cart, nuovo)
recinto = ["Nota mia: com'era l'elenco prima", "```", "- [old.md](old.md) — PDF p. 3-4 · Figures: 2", "- uno", "```"]
(cart / "index.md").write_text(nuovo + A.join(recinto) + A, encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(cart, nuovo)
visto["recinto"] = [(cart / "index-righe-tolte.txt").read_text(encoding="utf-8"), list(pdf2md.avvisi),
                    (cart / "index.md").read_text(encoding="utf-8") == nuovo, A.join(recinto) + A]
print(json.dumps(visto, ensure_ascii=False))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PERSONA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
coda_errore = r.stderr.decode("utf-8", "replace").strip()[-500:]
l = visto.get("regola_l")
bene = (isinstance(l, list) and l[0][:3] == ["visto", "originale", visto.get("chi_l")] and l[0][3].startswith("refuso")
        and l[1] == ["aperto", "", "", "da riguardare con il"] and l[2] == ["aperto", "", "Persona Due", ""])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la regola generale sulla l chiude la riga che nessuno ha toccato, e non richiude ne' "
      "riscrive quella senza esito che porta il commento o il nome di una persona: la verifica non si ferma")
if not bene:
    print("      " + str(l) + " " + coda_errore)
bene = visto.get("sospetta") == ["visto", [], [True], [["P1", "0.5"]], "0.5"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una riga con «correggi» il cui dopo e' tornato come un foglio di calcolo riscrive un "
      "numero si segnala, con il valore di prima e quello di adesso, e vale com'e': chiude il punto e la correzione entra")
if not bene:
    print("      " + str(visto.get("sospetta")) + " " + coda_errore)
sr = visto.get("senza_riga") or [None, None, None, ""]
bene = (sr[:3] == [["Z7", "P2"], ["Z7"], "A-B"] and "Di 1 non si sa chi le ha scritte" in sr[3]
        and "manca o non porta la loro riga" in sr[3] and "(Z7)" in sr[3])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "con il file di confronto che non porta una riga, del suo dopo senza esito il rapporto "
      "dice che non si sa chi l'ha scritto, e della riga che il confronto dice della persona no")
if not bene:
    print("      " + str(sr) + " " + coda_errore)
testa = visto.get("testa") or ""
bene = (testa.startswith("# Verifica di testo.md (doc)") and "correzioni scritte nel registro senza un esito**" in testa
        and "Z7" in testa and "Come si lavora:" in testa and testa.index("senza un esito") < testa.index("## Riepilogo")
        < testa.index("Come si lavora:"))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il rapporto per le persone porta in testa cio' che la verifica ha trovato nel "
      "registro, prima del riepilogo, e dopo il riepilogo il paragrafo su come si lavora")
if not bene:
    print("      " + testa[:600] + " " + coda_errore)
rec = visto.get("recinto") or ["", [], False, None]
bene = rec[0] == rec[3] and len(rec[1]) == 1 and ": 5, salvate" in rec[1][0] and rec[2] is True
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un recinto di codice che la persona ha scritto nel sommario di index.md si salva "
      "intero, anche le righe uguali a una del programma o nella forma della riga di una sezione")
if not bene:
    print("      " + str(rec) + " " + coda_errore)

# il rapporto sul registro dice quante sono le correzioni senza esito anche oltre le venti che nomina; e «Come si
# lavora» manda la correzione diversa da una proposta dei giudici a revisione.py, non al registro a mano
GUIDA_TRONCO = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
nomi = [f"P{n}" for n in range(1, 26)]
f = types.SimpleNamespace(avvisi_registro=[], dopo_senza_esito=nomi, dopo_al_primo_giro=nomi[:22], suffisso="")
righe = verifica.Verifica.rapporto_sul_registro(f)
print(json.dumps({"righe": righe, "lavora": verifica.Verifica.come_si_lavora(f)}))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TRONCO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
testo = " ".join(visto.get("righe", []))
bene = ("**25 correzioni scritte nel registro senza un esito**" in testo and "P20 e altre 5." in testo
        and "P21" not in testo and "Di 22 non si sa chi le ha scritte" in testo and "P20 e altre 2)" in testo
        and "registra anche il testo giusto quando la correzione proposta è sbagliata" in visto.get("lavora", "")
        and "una correzione diversa dalla proposta di un punto che `revisione.py` non mostra" in visto.get("lavora", "")
        and "`correggi` vale solo con il `prima`" in visto.get("lavora", ""))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il rapporto dice quante sono le correzioni senza esito oltre le venti che nomina, "
      "e come si lavora manda il testo giusto di una proposta dei giudici a revisione.py")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# le due prese di FuoriForma in registro(): un registro che il modulo non legge, e uno che non si lascia sostituire,
# fanno uscire la verifica con il messaggio che dice che cosa fare, non con un errore di Python
GUIDA_PRESE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
import persona
campi = ["id", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota", "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
pr = [{"id": "P1", "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None}]
f2 = types.SimpleNamespace(raw=raw, suffisso="", punti=pr, REFUSO_L=verifica.Verifica.REFUSO_L,
                           CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
visti = []
reg = raw / "registro.csv"
reg.write_text(";".join(campi) + chr(10) + "<<<<<<< HEAD" + chr(10), encoding="utf-8-sig")
try:
    verifica.Verifica.registro(f2)
    visti.append("scritto")
except SystemExit as e:
    visti.append(str(e))
reg.write_text(";".join(campi) + chr(10) + "P1;testo;1" + ";" * 12 + chr(10), encoding="utf-8-sig")
def rifiuta(*a, **k):
    raise persona.FuoriForma("non si lascia sostituire (PermissionError): un altro programma lo tiene aperto?")
persona.Registro._scrivi_file = rifiuta
try:
    verifica.Verifica.registro(f2)
    visti.append("scritto")
except SystemExit as e:
    visti.append(str(e))
print(json.dumps(visti))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PRESE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = []
bene = (len(visto) == 2 and visto[0].startswith("VERIFICA - _raw/registro.csv porta i marcatori di un conflitto")
        and visto[1].startswith("VERIFICA - _raw/registro.csv non si lascia sostituire (PermissionError)")
        and "Traceback" not in r.stderr.decode("utf-8", "replace"))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un registro che il modulo non legge, o che non si lascia sostituire, fa uscire la "
      "verifica con il messaggio, e non con un errore di Python")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

GUIDA_FERMATE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
import persona
campi = ["id", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota", "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
visti = {}
reg = raw / "registro.csv"
for nome, corpo in (("corta", ";".join(campi) + chr(10) + "P1;aperto;testo;1" + chr(10)), ("vuoto", "")):
    reg.write_text(corpo, encoding="utf-8-sig")
    try:
        verifica.Verifica.fermati_sui_conflitti(types.SimpleNamespace(raw=raw, suffisso=""))
        visti[nome] = "non si ferma"
    except SystemExit as e:
        visti[nome] = str(e)
pr = [{"id": "P1", "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None}]
f2 = types.SimpleNamespace(raw=raw, suffisso="", punti=pr, REFUSO_L=verifica.Verifica.REFUSO_L,
                           CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
try:
    verifica.Verifica.registro(f2)
    visti["vuoto_registro"] = "non si ferma"
except SystemExit as e:
    visti["vuoto_registro"] = str(e)
reg.write_text(";".join(campi) + chr(10) + "P1;testo;1" + ";" * 12 + chr(10), encoding="utf-8-sig")
persona.file_confronto(reg).write_text(json.dumps({"righe": {"P1": {"prima": "", "dopo": "", "persona": False}}}),
                                       encoding="utf-8")
vero = persona.Registro._scrivi_confronto
def solo_il_passaggio(self, righe):
    if not any("anche" in c for c in righe.values()) and self.f.exists() and getattr(self, "_passato", False):
        raise persona.FuoriForma("ha il file di confronto confronto-registro.json che non si lascia sostituire (PermissionError)")
    self._passato = True
    return vero(self, righe)
persona.Registro._scrivi_confronto = solo_il_passaggio
pr[0]["proposta"] = {"prima": "AB", "dopo": "A/B", "origine": "lettura"}
verifica.Verifica.registro(f2)
visti["avvisi"] = f2.avvisi_registro
print(json.dumps(visti))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FERMATE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
bene = ("meno campi dell'intestazione (P1)" in visto.get("corta", "") and "poi si rilancia la verifica" in visto.get("corta", "")
        and "e' vuoto, non porta nemmeno l'intestazione" in visto.get("vuoto", "")
        and "e' vuoto, non porta nemmeno l'intestazione" in visto.get("vuoto_registro", "")
        and any("resta quello di passaggio" in x for x in visto.get("avvisi", [])))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una riga corta o un registro vuoto fermano la verifica prima di ogni scrittura, e "
      "l'avviso del confronto rimasto di passaggio arriva al rapporto")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

GUIDA_SPAZI = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''raw = Path(sys.argv[2])
import pdf2md
campi = ["id", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota", "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
(raw / "registro.csv").write_text(";".join(campi) + chr(10) + "P1;testo;1;;;;;;AB;A/B;; ;;;" + chr(10), encoding="utf-8-sig")
pr = [{"id": "P1", "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n",
       "proposta": {"prima": "AB", "dopo": "A/B", "origine": "lettura"}}]
f2 = types.SimpleNamespace(raw=raw, suffisso="", punti=pr, REFUSO_L=verifica.Verifica.REFUSO_L,
                           CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
verifica.Verifica.registro(f2)
cart = raw / "indice"
(cart / "_raw").mkdir(parents=True)
(cart / "_raw" / "indice-scritto.md").write_bytes("# Doc".encode() + bytes([10]) + "- citt".encode() + bytes([0xE0, 10]))
(cart / "index.md").write_text("# Doc" + chr(10) + chr(10) + "## Contents" + chr(10) + chr(10) + "- uno" + chr(10)
                               + "Nota di Bea" + chr(10), encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(cart, "# Doc" + chr(10) + chr(10) + "## Contents" + chr(10) + chr(10) + "- uno" + chr(10))
print(json.dumps({"senza_esito": f2.dopo_senza_esito, "avvisi": list(pdf2md.avvisi)}))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SPAZI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
bene = (visto.get("senza_esito") == [] and any("c'e' e non si legge" in x for x in visto.get("avvisi", [])))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una riga con un esito di soli spazi e il dopo della proposta di oggi non e' fra le "
      "correzioni senza esito; l'indice scritto l'ultima volta che c'e' e non si legge si dice com'e'")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

GUIDA_NOTA_STATO = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + '''cart = Path(sys.argv[2])
import pdf2md
raw = cart / "_raw"
raw.mkdir()
A = chr(10)
(cart / "x.md").write_text("testo" + A, encoding="utf-8")
(raw / "stato-verifica-x.json").write_text(json.dumps({"riga": "in corso (2026-01-01): 2 punti", "data": "2026-01-01"}),
                                           encoding="utf-8")
(raw / "stato-verifica.json").write_text(json.dumps({"riga": "in corso (2026-01-01): 3 punti", "data": "2026-01-01"}),
                                         encoding="utf-8")
riga_x = "- [x.md](x.md) — PDF p. 1-2 · Verification: in corso (2026-01-01): 2 punti"
visti = {}
for nome, indice, suffisso, di_prima in (
    ("nota", "# Doc" + A + A + "## Contents" + A + A + riga_x + " — NOTA: capitolo da rifare" + A, "-x", True),
    ("ignota", "# Doc" + A + A + "## Contents" + A + A + "- [x.md](x.md) — PDF p. 1-2 · Verification: scritta a mano" + A,
     "-x", True),
    ("testata", "# Doc" + A + "- Converted: oggi" + A + "- Verification: in corso (2026-01-01): 3 punti, da Bea" + A,
     "", True),
):
    (cart / "index.md").write_text(indice, encoding="utf-8")
    (cart / "index-righe-tolte.txt").unlink(missing_ok=True)
    f = types.SimpleNamespace(cartella=cart, md=cart / "x.md", suffisso=suffisso, raw=raw)
    avviso = verifica.Verifica.aggiorna_indice(f, "verificato oggi", pdf2md.righe_di_stato(raw, suffisso))
    tolte = cart / "index-righe-tolte.txt"
    visti[nome] = [(cart / "index.md").read_text(encoding="utf-8"), avviso,
                   tolte.read_text(encoding="utf-8") if tolte.exists() else None]
print(json.dumps(visti))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTA_STATO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
nota, ignota, testata = visto.get("nota", [""] * 3), visto.get("ignota", [""] * 3), visto.get("testata", [""] * 3)
bene = ("· Verification: verificato oggi — NOTA: capitolo da rifare" in nota[0] and nota[1] is None and nota[2] is None
        and "· Verification: verificato oggi" in ignota[0] and "scritta a mano" not in ignota[0]
        and "index-righe-tolte.txt" in (ignota[1] or "") and "scritta a mano" in (ignota[2] or "")
        and "- Verification: verificato oggi, da Bea" in testata[0] and testata[2] is None)
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la verifica cambia in index.md la sola coda di stato che ha scritto lei: una nota "
      "della persona dopo la coda resta, e una coda che non riconosce si salva e si dice")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# una proposta non toglie un segno che il .md stacca dalla parola e il PDF le attacca, fuori dalla sua finestra: il
# punto che chiude la frase in «$0\mathrm{Wm}^{-2}$ . DT represents», nel PDF «m−2. ΔT represents»
GUIDA_BORDI = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
V = verifica.Verifica
s = "and the power was set to $0\\mathrm{Wm}^{-2}$ . DT represents the temperature difference"
pdf = "and the power was set to 0 W m−2. ΔT represents the temperature difference"
def allinea(pdf, s, parola_pdf, parola_md):
    i, j = pdf.index(parola_pdf) + 1, s.index(parola_md) + 1   # dopo la lettera che cambia
    return {i + d: j + d for d in range(len(parola_pdf) - 1) if pdf[i + d] != " "}
def proposta(s, pdf, parola_pdf, parola_md, allineato=True):
    pg = types.SimpleNamespace(font=[""] * len(pdf), originale=pdf, ch=pdf, tradotti=set())
    f = types.SimpleNamespace(md=[s], finestra=V.finestra, pagina=lambda p: pg,
                              testo_virtuale=lambda p, originale=False: (pdf, list(range(len(pdf) + 1))),
                              allineamento=([(1, i) for i in range(len(pdf))], [(0, j) for j in range(len(s))],
                                            allinea(pdf, s, parola_pdf, parola_md)) if allineato else None)
    f.proposta_in_finestra = lambda *x: V.proposta_in_finestra(f, *x)
    n, m = pdf.index(parola_pdf), s.index(parola_md)
    return V.proposta(f, 1, n, n + 1, 0, m, m + 1)
uscita = {
    "staccato": proposta(s, pdf, "ΔT represents", "DT represents"),
    "senza_punto_nel_pdf": proposta(s, pdf.replace("m−2.", "m−2"), "ΔT represents", "DT represents"),
    "funzione": [verifica.punteggiatura_ai_bordi(". DT represents", "ΔT represents", "set to 0 W m−2.", " the"),
                 verifica.punteggiatura_ai_bordi("(DT)", "(ΔT)", "the ", " between"),
                 verifica.punteggiatura_ai_bordi("DT is ,", "ΔT is", "the ", ", and"),
                 verifica.punteggiatura_ai_bordi(". DT", "ΔT", "set to 0 W m−2", " the")],
    "accenti": [verifica.ricomponi_accenti(x) for x in ("Dutourni´e", "Cuˇ ˇcek", "a ´ b", "x^2", "´")],
    "accento_staccato": proposta("34 A. Rossi, B. Bernié, C. Verdi", "34 A. Rossi, B. Berni´e, C. Verdi",
                                 "Berni´e, C.", "Bernié, C.", allineato=False),
    "due_differenze": proposta("34 A. Rossi, B. Bernié C. Verdi", "34 A. Rossi, B. Berni´e, C. Verdi",
                               "Berni´e, C.", "Bernié C.", allineato=False),
    "apostrofo": proposta("the Fishers model", "the Fisher´s model", "Fisher´s", "Fishers", allineato=False),
}
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(uscita, ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BORDI, str(QUI)], capture_output=True)
try:
    visto = json.loads(r.stdout.decode("utf-8"))
except ValueError:
    visto = None
bene = (visto is not None and (visto["staccato"] or {}).get("prima") == "DT represents"
        and (visto["staccato"] or {}).get("dopo") == "ΔT represents"
        and (visto["senza_punto_nel_pdf"] or {}).get("prima") == ". DT represents"
        and visto["funzione"] == ["DT represents", "(DT)", "DT is", ". DT"]
        and visto["accenti"] == ["Dutournié", "Cuˇ ček", "a ´ b", "x^2", "´"]
        and visto["accento_staccato"] is None
        and (visto["apostrofo"] or {}).get("dopo") == "the Fisher´s model"
        and (visto["due_differenze"] or {}).get("dopo") == "B. Bernié, C.")
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una proposta non toglie il segno che il .md stacca dalla parola e il PDF le "
      "attacca fuori dalla sua finestra, come il punto che chiude una frase; un segno che il PDF non ha si toglie; e un "
      "accento che il PDF scrive staccato, dove il .md porta la lettera composta, non fa una proposta; un «´» che fa da "
      "apostrofo resta com'e' nel dopo; con un'altra differenza nella finestra, l'accento che il .md porta resta unito")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# due punti dello stesso blocco con la stessa proposta si uniscono; ma se il registro non porta il punto unito e porta
# qualcuno dei punti da soli, quelli restano da soli, perche' uniti prenderebbero un identificativo nuovo, e la decisione
# della persona resterebbe alla storia; gli altri si uniscono fra loro
GUIDA_UNISCI = r"""
import json, sys, tempfile, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica, persona
V = verifica.Verifica
def punti(n=2):
    return [{"tipo": "testo", "pagina": 203, "pdf": "of 100 μm", "md": m, "nota": n, "blocco_md": 7,
             "proposta": {"prima": "100 m", "dopo": "100 µm", "origine": "lettura"}}
            for m, n in (("= 100 m", "solo nel PDF: 'μ'"), ("100 m =", "solo nel PDF: 'δ'"), ("(100 m", "solo nel .md: '('"))[:n]]
uscita = {}
with tempfile.TemporaryDirectory() as t:
    raw = Path(t)
    f = types.SimpleNamespace(raw=raw, suffisso="", punti=punti(), id_punto=V.id_punto)
    f.identificativi_nel_registro = lambda: V.identificativi_nel_registro(f)
    V.unisci_punti(f)
    uscita["nuovi"] = [p["id"] for p in f.punti]
    ids = [V.id_punto(p) for p in punti()]
    righe = [{k: "" for k in persona.CAMPI_REGISTRO} for _ in ids]
    for r, i in zip(righe, ids):
        r.update(id=i, stato="aperto", commento="annullato: la persona l'ha giudicata sbagliata")
    verifica.scrivi_csv_intero(raw / "registro.csv", list(persona.CAMPI_REGISTRO), righe)
    f.punti = punti()
    V.unisci_punti(f)
    uscita["noti"] = [p["id"] for p in f.punti]
    uscita["ids"] = ids
    # il registro porta il punto unito, deciso, e uno dei due punti da solo, come storia: si unisce come prima
    verifica.scrivi_csv_intero(raw / "registro.csv", list(persona.CAMPI_REGISTRO), righe[:1] + [
        dict(righe[1], id=uscita["nuovi"][0], esito="ok", chi="Bea Rossi")])
    f.punti = punti()
    V.unisci_punti(f)
    uscita["unito_noto"] = [p["id"] for p in f.punti]
    # il registro porta uno solo dei due punti: quello resta da solo, e l'altro e' un punto suo
    verifica.scrivi_csv_intero(raw / "registro.csv", list(persona.CAMPI_REGISTRO), righe[:1])
    f.punti = punti()
    V.unisci_punti(f)
    uscita["misto"] = [p["id"] for p in f.punti]
    # tre punti, il primo noto: resta da solo, e gli altri due si uniscono fra loro
    f.punti = punti(3)
    V.unisci_punti(f)
    tre = punti(3)
    uscita["tre"] = [p["id"] for p in f.punti]
    uscita["tre_attesi"] = [V.id_punto(tre[0]), V.id_punto(dict(tre[1], nota=tre[1]["nota"] + "; " + tre[2]["nota"]))]
print(json.dumps(uscita))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_UNISCI, str(QUI)], capture_output=True)
try:
    visto = json.loads(r.stdout.decode("utf-8"))
except ValueError:
    visto = None
bene = (visto is not None and len(visto["nuovi"]) == 1 and visto["nuovi"][0] not in visto["ids"]
        and visto["noti"] == visto["ids"] and visto["unito_noto"] == visto["nuovi"] and visto["misto"] == visto["ids"]
        and visto["tre"] == visto["tre_attesi"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "due punti nuovi dello stesso blocco con la stessa proposta si uniscono; due che il "
      "registro porta gia' restano due, con i loro identificativi; un punto unito che il registro porta si unisce come prima, "
      "anche se il registro porta uno dei due come storia; uno noto e uno nuovo restano due; di tre, il noto resta da solo e gli altri "
      "due si uniscono")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Un carattere a uso privato che la seconda lettura legge come piu' lettere (una legatura) restava «segno incerto», senza
# valore, e non si chiedeva in B. Se la seconda lettura gli da' lo stesso testo in tutte le occorrenze, quel testo e' la
# proposta e la riga va in B; con letture diverse resta com'era; una conferma della persona, anche una data quando la
# riga era un'altra, non cambia; e il punto che il .md con le lettere apre contro il PDF senza valore si chiude
GUIDA_LEGATURE = r"""
import collections, csv, json, re, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica, controllo
V = verifica.Verifica
raw = Path(sys.argv[2])
FT, FL, FI, ALT = "", "", "", ""
class Pagina(verifica.Pagina):
    def __init__(self, testo):
        self.originale, self.ch = list(testo), list(testo)
        self.font, self.err = ["F1"] * len(testo), [False] * len(testo)
        self.refusi_l, self.legature = [], {}
    def contesto(self, n, a, b):
        return "".join(self.ch)
# il PDF scrive le legature con codici privati; la seconda lettura legge ogni parola nella sua zona
pdf = f"a{FT}er so{FT} li{FT} {FL}ow {FL}at {FI}t {FI}x {ALT}a {ALT}b"
c = "after soft lift flow flat fit fx fta flb"
pg = Pagina(pdf)
parole = [m.span() for m in re.finditer(r"\S+", pdf)]
verifica.assegna_a = lambda pg, fc: ({k: list(range(*parole[k[0]])) for k in fc}, [])
def gira():
    f = types.SimpleNamespace(raw=raw, mappa={"pagine": [0]}, pagina=lambda p: pg, lettura_c={},
                              foglie_c=lambda p: {(i, None): {"blocco": {"content": w}, "tipo": "text"}
                                                  for i, w in enumerate(c.split())},
                              assegnati={0: ({}, [])}, foglie=lambda p: {}, stat=collections.Counter(), suffisso="")
    V.simboli(f)
    righe = {r["codice"]: r for r in f.righe_simboli.values()}
    in_b = sorted(r["codice"] for r in righe.values() if controllo.da_confermare(r))
    return {"righe": {k: [r["stato"], r["vale"], r["conferma"]] for k, r in righe.items()}, "in_b": in_b,
            "da_confermare": sorted(r["codice"] for r in verifica.simboli_da_confermare(f.righe_simboli, "-")),
            "attive": sorted(k for k, r in righe.items() if verifica.valore_attivo(r) is not None)}
def confronto(md):
    # le prime cinque parole, quelle delle due legature lette uguali: il .md porta le lettere
    indici = [n for a, b in parole[:5] for n in range(a, b)]
    a = "".join(x for x, _ in pg.forti(indici))
    b = "".join(x for x, _ in verifica.forti_di(md))
    return [[d["solo_a"], d["solo_b"]] for d in verifica.confronta_seq(a, b, [])]
uscita = {"prima": gira(), "punto_prima": confronto("after soft lift flow flat")}
# la persona conferma la «ft»; la «fl» l'aveva decisa con un «no» quando la riga era «segno incerto»
with open(raw / "simboli.csv", encoding="utf-8-sig", newline="") as h:
    righe = list(csv.DictReader(h, delimiter=";"))
campi = list(righe[0])
for r in righe:
    if r["codice"] == "U+E09D":
        r.update(conferma="si", chi="Bea Rossi")
    if r["codice"] == "U+E104":
        r.update(conferma="no", chi="Bea Rossi", stato="segno incerto", vale="")
verifica.scrivi_simboli(raw / "simboli.csv", {(r["font"], chr(int(r["codice"][2:], 16))): r for r in righe})
uscita["dopo"] = gira()
uscita["punto_dopo"] = confronto("after soft lift flow flat")
uscita["unica"] = [verifica.lettura_unica(collections.Counter({"ft": 3}), collections.Counter(), 4),
                   verifica.lettura_unica(collections.Counter({"((": 2}), collections.Counter(), 2),
                   verifica.lettura_unica(collections.Counter({"ft": 2}), collections.Counter({"fl": 3}), 2),
                   verifica.lettura_unica(collections.Counter({"ft": 2}), collections.Counter({"ft": 1}), 2)]
print(json.dumps(uscita))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LEGATURE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
attesi = {
    # le due legature lette uguali ogni volta diventano proposte con il loro testo, e vanno in B; la «fi» letta
    # «fi» e «f» resta da decidere senza valore, e la «ft»/«fl» letta in due modi resta «segno incerto»
    "prima": {"righe": {"U+E09D": ["proposta", "ft", ""], "U+E104": ["proposta", "fl", ""],
                        "U+E103": ["da decidere", "", ""], "U+E300": ["segno incerto", "", ""]},
              "in_b": ["U+E09D", "U+E103", "U+E104"], "da_confermare": ["U+E09D", "U+E103", "U+E104"],
              "attive": ["U+E09D", "U+E104"]},
    # il .md porta «ft» e «fl» dove il PDF ha il carattere privato: con la proposta applicata non c'e' punto
    "punto_prima": [],
    # la conferma resta, e la riga esce da B; il «no» dato alla «fl» resta con lo stato e il valore di allora
    "dopo": {"righe": {"U+E09D": ["proposta", "ft", "si"], "U+E104": ["segno incerto", "", "no"],
                       "U+E103": ["da decidere", "", ""], "U+E300": ["segno incerto", "", ""]},
             "in_b": ["U+E103"], "da_confermare": ["U+E103"], "attive": ["U+E09D"]},
    # la «ft» confermata chiude il suo punto; la «fl» che la persona ha detto no lo lascia aperto
    "punto_dopo": [["", "fl"], ["", "fl"]],
    # una lettura che manca in un'occorrenza, un testo senza lettere ne' cifre ne' segni, e una lettura delle formule
    # che dice altro non fanno una proposta
    "unica": ["", "", "", "ft"],
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un carattere privato che la seconda lettura legge con lo stesso testo in tutte le "
      "occorrenze diventa una proposta con quel testo e va in B; con letture diverse resta com'era; una conferma della "
      "persona non cambia; e con il carattere confermato il punto della legatura si chiude")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Dove MinerU ha perso una legatura il .md porta uno spazio o niente al posto del carattere privato del PDF («a er» per
# «after»): la correzione viene dalla sola tabella dei simboli anche cosi', ed entra nel .md con la conferma della riga
# da parte della persona; con la riga solo proposta resta proposta, con un «no» non c'e' correzione, e un tratto dove
# cambia anche un'altra lettera resta della lettura
GUIDA_LEGATURE_MD = r"""
import difflib, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica, pdf2md
V = verifica.Verifica
raw = Path(sys.argv[2])
FT, FI, DE = "", "", ""
VALE = {FT: "ft", FI: "fi", DE: "Δ"}
class Pagina(verifica.Pagina):
    def __init__(self, testo):
        self.originale, self.ch = list(testo), list(testo)
        self.font = ["F1"] * len(testo)
        self.tradotti, self.refusi_l, self.legature = set(), [], {}
def allinea(pdf, md):
    # le lettere che PDF e .md hanno in comune, come le allinea il confronto
    a2b = {}
    for i, j, n in difflib.SequenceMatcher(None, pdf, md, autojunk=False).get_matching_blocks():
        a2b.update({i + d: j + d for d in range(n) if not pdf[i + d].isspace()})
    return [(1, i) for i in range(len(pdf))], [(0, j) for j in range(len(md))], a2b
def caso(pdf, md, car, conferma, solo_pdf=True, capitolo=None):
    # capitolo: dove la riga e' confermata nel capitolo K e la persona ha rifiutato l'esempio nel capitolo L, la voce
    # della colonna rifiuti per L; la verifica gira allora sul capitolo L
    for g in raw.glob("correzioni*.json"):
        g.unlink()
    righe = {("F1", car): {"font": "F1", "codice": f"U+{ord(car):04X}", "vale": VALE[car], "stato": "proposta",
                           "conferma": conferma, "chi": "Bea Rossi" if conferma else ""}}
    qui, suffisso = "-", ""
    if capitolo is not None:
        qui, suffisso = "L", "-L"
        righe[("F1", car)].update(confermata_in=json.dumps(["K"]), rifiutata_in=json.dumps(["L"]),
                                  rifiuti=json.dumps({"L": capitolo}))
    pg = Pagina(pdf)
    pg.traduci({k: v for k, r in righe.items() if (v := verifica.valore_qui(r, qui)) is not None})
    f = types.SimpleNamespace(md=[md], finestra=V.finestra, pagina=lambda p: pg, allineamento=allinea(pdf, md),
                              righe_simboli=righe, raw=raw, suffisso=suffisso)
    f.testo_virtuale = lambda p, originale=False: V.testo_virtuale(f, p, originale)
    f.proposta_in_finestra = lambda *x: V.proposta_in_finestra(f, *x)
    n = pdf.index(car)
    m = next(j for j in range(len(md)) if j >= len(pdf) or md[j] != pdf[j])
    prop = V.proposta(f, 1, n, n + 1, 0, m, m + (0 if solo_pdf else 1))
    f.punti = [{"id": "P1", "pagina": 1, "esito": "", "proposta": prop}] if prop else []
    entrate = [[c["id"], c["origine"], c["dopo"]] for c in V.correzioni(f, {})]
    blocchi = [md]
    pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], raw, suffisso)
    return {"origine": prop and prop["origine"], "righe": prop and prop["righe_simboli"], "entrate": entrate,
            "md": blocchi[0]}
uscita = {
    "ft_si": caso(f"we see the a{FT}er was here", "we see the a er was here", FT, "si"),
    "fi_si": caso(f"a very signi{FI}cant gain", "a very signi cant gain", FI, "si"),
    "fi_niente": caso(f"a very signi{FI}cant gain", "a very signicant gain", FI, "si"),
    "ft_proposta": caso(f"we see the a{FT}er was here", "we see the a er was here", FT, ""),
    "ft_no": caso(f"we see the a{FT}er was here", "we see the a er was here", FT, "no"),
    "ft_altra_lettera": caso(f"we see the a{FT}er was here", "we see the a et was here", FT, "si", solo_pdf=False),
    "delta_si": caso(f"we see the {DE}T was here", "we see the  T was here", DE, "si"),
    # la legatura confermata nel capitolo K vale «ft»; nel capitolo L la persona vi vede «t», che legatura non e'
    "ft_capitolo_t": caso(f"we see the a{FT}er was here", "we see the a er was here", FT, "si",
                          capitolo={"simbolo": "t", "chi": "Bea Rossi"}),
    # nel capitolo L la persona ha detto «no» senza scrivere il simbolo: li' la riga non vale
    "ft_capitolo_no": caso(f"we see the a{FT}er was here", "we see the a er was here", FT, "si", capitolo=""),
    # la riga e' confermata altrove con il valore «t», una lettera sola (non «x», che nella colonna conferma e' un si');
    # nel capitolo L la persona vi vede la legatura «ft»: li' conta come legatura applicata, e la correzione della
    # tabella entra
    "ft_capitolo_ft": caso(f"we see the a{FT}er was here", "we see the a er was here", FT, "t",
                           capitolo={"simbolo": "ft", "chi": "Bea Rossi"}),
}
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(uscita, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LEGATURE_MD, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
attesi = {
    # con la riga confermata la correzione viene dalla tabella ed entra nel .md
    "ft_si": {"origine": "simboli", "righe": ["F1 U+E09D"], "entrate": [["P1", "simboli", "the after"]],
              "md": "we see the after was here"},
    "fi_si": {"origine": "simboli", "righe": ["F1 U+E103"], "entrate": [["P1", "simboli", "very significant"]],
              "md": "a very significant gain"},
    "fi_niente": {"origine": "simboli", "righe": ["F1 U+E103"], "entrate": [["P1", "simboli", "very significant gain"]],
                  "md": "a very significant gain"},
    # con la riga solo proposta la correzione viene dalla tabella ma resta proposta
    "ft_proposta": {"origine": "simboli", "righe": ["F1 U+E09D"], "entrate": [], "md": "we see the a er was here"},
    # con un «no» il carattere non vale niente, e non c'e' correzione
    "ft_no": {"origine": None, "righe": None, "entrate": [], "md": "we see the a er was here"},
    # una lettera che cambia oltre allo spazio: la correzione e' della lettura, e non entra da sola
    "ft_altra_lettera": {"origine": "lettura", "righe": [], "entrate": [], "md": "we see the a et was here"},
    # un segno che non e' una legatura, confermato, dove il .md ha uno spazio: la correzione resta della lettura
    "delta_si": {"origine": "lettura", "righe": [], "entrate": [], "md": "we see the  T was here"},
    # nel capitolo dove la persona vede «t» la legatura confermata altrove non vale: la correzione resta della lettura
    "ft_capitolo_t": {"origine": "lettura", "righe": [], "entrate": [], "md": "we see the a er was here"},
    # nel capitolo del «no» il carattere non vale niente, e non c'e' correzione
    "ft_capitolo_no": {"origine": None, "righe": None, "entrate": [], "md": "we see the a er was here"},
    # nel capitolo dove la persona vede «ft» la correzione viene dalla tabella ed entra nel .md
    "ft_capitolo_ft": {"origine": "simboli", "righe": ["F1 U+E09D"], "entrate": [["P1", "simboli", "the after"]],
                       "md": "we see the after was here"},
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "dove il .md porta uno spazio o niente al posto di una legatura del PDF («a er», "
      "«signi cant») la correzione viene dalla tabella dei simboli ed entra con la riga confermata; con la riga solo "
      "proposta resta proposta, con un «no» non c'e', e con un'altra lettera diversa resta della lettura; un segno "
      "come «Δ» che il .md non porta resta della lettura; in un capitolo dove la persona vede un altro simbolo, o ha detto «no», "
      "la legatura confermata altrove non vale; dove vi vede una legatura, la correzione entra dalla tabella")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# La correzione di una legatura persa si applica solo dove il suo prima sta una volta sola nei blocchi della pagina: la
# finestra si allarga con il contesto finche' e' unico, e un prima che non diventa unico resta della lettura; una
# correzione della tabella che pdf2md non ha potuto applicare esce, e il punto la riscrive. Dove il PDF va a capo con il
# trattino dopo la legatura («signi-», a capo, «cant») e il .md scrive «signi - cant» o «signi- cant», la
# correzione da' la parola intera se il dizionario del documento la dice spezzata, tiene il trattino se la dice
# composta, e resta della lettura se non la decide
GUIDA_LEGATURE_UNICHE = r"""
import difflib, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica, pdf2md
V = verifica.Verifica
raw = Path(sys.argv[2])
FI, FF = "", ""
righe = {("F1", c): {"font": "F1", "codice": f"U+{ord(c):04X}", "vale": v, "stato": "proposta", "conferma": "si",
                     "chi": "Bea Rossi"} for c, v in ((FI, "fi"), (FF, "ff"))}
class Pagina(verifica.Pagina):
    def __init__(self, testo):
        self.originale, self.ch = list(testo), list(testo)
        self.font = ["F1"] * len(testo)
        self.tradotti, self.refusi_l, self.legature = set(), [], {}
def nesimo(s, pezzo, i):
    j = -1
    for _ in range(i + 1):
        j = s.index(pezzo, j + 1)
    return j
def caso(pdf, blocchi, punti, vecchia=None):
    # punti: (occorrenza della legatura nel PDF, blocco, pezzo del .md, sua occorrenza, scarto dal suo inizio)
    for g in raw.glob("correzioni*.json"):
        g.unlink()
    if vecchia:
        (raw / "correzioni.json").write_text(json.dumps({"correzioni": [vecchia]}), encoding="utf-8")
        (raw / "correzioni-esito.json").write_text(json.dumps(
            {"applicate": [], "non_applicate": [dict(vecchia, motivo="testo trovato piu' volte")]}), encoding="utf-8")
    pg = Pagina(pdf)
    pg.traduci({k: v for k, r in righe.items() if (v := verifica.valore_attivo(r)) is not None})
    unito = " ".join(blocchi)
    b_pos = [(k, j) for k, b in enumerate(blocchi) for j in range(len(b) + 1)][:len(unito)]
    a2b = {}
    for i, j, n in difflib.SequenceMatcher(None, pdf, unito, autojunk=False).get_matching_blocks():
        a2b.update({i + d: j + d for d in range(n) if not pdf[i + d].isspace()})
    f = types.SimpleNamespace(md=list(blocchi), finestra=V.finestra, pagina=lambda p: pg, righe_simboli=righe, raw=raw,
                              suffisso="", mappa={"pagine": [0]}, elementi=[{"fonti": [{"p": 0}]} for _ in blocchi],
                              allineamento=([(0, i) for i in range(len(pdf))], b_pos, a2b))
    f.testo_virtuale = lambda p, originale=False: V.testo_virtuale(f, p, originale)
    f.proposta_in_finestra = lambda *x: V.proposta_in_finestra(f, *x)
    f.trattino_a_capo = lambda pg, n, tradotto=False: V.trattino_a_capo(f, pg, n, tradotto)
    f.dizionario = lambda: V.dizionario(f)
    f.dizionario_tradotto = lambda: V.dizionario_tradotto(f)
    f.punti, proposte = [], []
    for i, (occ, k, pezzo, volta, scarto) in enumerate(punti):
        n = [j for j, c in enumerate(pdf) if c in (FI, FF)][occ]
        m = nesimo(blocchi[k], pezzo, volta) + scarto
        prop = V.proposta(f, 0, n, n + 1, k, m, m)
        proposte.append(prop and [prop["origine"], prop["prima"], prop["dopo"]])
        f.punti.append({"id": f"P{i + 1}", "pagina": 1, "esito": "", "proposta": prop})
    entrate = [[c["id"], c["origine"], c["dopo"]] for c in V.correzioni(f, {})]
    fatti = list(blocchi)
    pdf2md.applica_correzioni(fatti, [{"fonti": [{"p": 0}]} for _ in fatti], raw, "")
    f_esito = raw / "correzioni-esito.json"
    esito = json.loads(f_esito.read_text(encoding="utf-8")) if f_esito.exists() else {"non_applicate": []}
    return {"proposte": proposte, "entrate": entrate, "md": fatti,
            "non_applicate": [c["id"] for c in esito["non_applicate"]]}
uscita = {
    "due_nella_riga": caso(f"we see a signi{FI}cant gain and a signi{FI}cant loss",
                           ["we see a signi cant gain and a signi cant loss"],
                           [(0, 0, "signi cant", 0, 5), (1, 0, "signi cant", 1, 5)]),
    "due_blocchi": caso(f"we see a signi{FI}cant gain. and a signi{FI}cant loss",
                        ["we see a signi cant gain.", "and a signi cant loss"],
                        [(0, 0, "signi cant", 0, 5), (1, 1, "signi cant", 0, 5)]),
    "non_unica": caso(f"a signi{FI}cant gain a signi{FI}cant gain", ["a signi cant gain", "a signi cant gain"],
                      [(0, 0, "signi cant", 0, 5)]),
    "riscritta": caso(f"we see a signi{FI}cant gain and a signi{FI}cant loss",
                      ["we see a signi cant gain and a signi cant loss"],
                      [(0, 0, "signi cant", 0, 5), (1, 0, "signi cant", 1, 5)],
                      vecchia={"id": "P1", "pagina": 1, "prima": "a signi cant", "dopo": "a significant",
                               "origine": "simboli", "righe_simboli": ["F1 U+E103"]}),
    "a_capo_staccata": caso(f"the signi{FI}cant part; heavy weight, and signi{FI}-\r\ncant consumption",
                            ["the significant part; heavy weight, and signi - cant consumption"],
                            [(1, 0, "signi - cant", 0, 5)]),
    "a_capo_attaccata": caso(f"the signi{FI}cant part; heavy weight, and signi{FI}-\r\ncant consumption",
                             ["the significant part; heavy weight, and signi- cant consumption"],
                             [(1, 0, "signi- cant", 0, 5)]),
    "a_capo_composta": caso(f"an o{FF}-line test; the o{FF}-\r\nline mode", ["an off-line test; the o - line mode"],
                            [(1, 0, "o - line", 0, 1)]),
    "a_capo_non_deciso": caso(f"heavy weight, and signi{FI}-\r\ncant consumption",
                              ["heavy weight, and signi - cant consumption"], [(0, 0, "signi - cant", 0, 5)]),
}
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(uscita, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LEGATURE_UNICHE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
due = {"proposte": [["simboli", "see a signi cant gain", "see a significant gain"],
                    ["simboli", "and a signi cant loss", "and a significant loss"]],
       "entrate": [["P1", "simboli", "see a significant gain"], ["P2", "simboli", "and a significant loss"]],
       "md": ["we see a significant gain and a significant loss"], "non_applicate": []}
attesi = {
    # «a signi cant» due volte nella riga: ogni correzione prende il contesto che la rende unica, ed entrano tutte e due
    "due_nella_riga": due,
    # due volte in due blocchi della stessa pagina: lo stesso
    "due_blocchi": {"proposte": [["simboli", "see a signi cant gain.", "see a significant gain."],
                                 ["simboli", "and a signi cant loss", "and a significant loss"]],
                    "entrate": [["P1", "simboli", "see a significant gain."], ["P2", "simboli", "and a significant loss"]],
                    "md": ["we see a significant gain.", "and a significant loss"], "non_applicate": []},
    # due blocchi uguali: il prima non diventa unico, la proposta resta della lettura e non entra da sola
    "non_unica": {"proposte": [["lettura", "a signi cant gain", "a significant gain"]], "entrate": [],
                  "md": ["a signi cant gain", "a signi cant gain"], "non_applicate": []},
    # la correzione di prima, troppo corta e non applicata, esce, e il punto la riscrive unica
    "riscritta": due,
    # il PDF va a capo con il trattino dopo la legatura e la parola unita sta altrove nel documento: la parola intera
    "a_capo_staccata": {"proposte": [["simboli", "and signi - cant", "and significant"]],
                        "entrate": [["P1", "simboli", "and significant"]],
                        "md": ["the significant part; heavy weight, and significant consumption"], "non_applicate": []},
    "a_capo_attaccata": {"proposte": [["simboli", "and signi- cant", "and significant"]],
                         "entrate": [["P1", "simboli", "and significant"]],
                         "md": ["the significant part; heavy weight, and significant consumption"], "non_applicate": []},
    # la parola composta sta altrove con il trattino: il trattino resta
    "a_capo_composta": {"proposte": [["simboli", "the o - line", "the off-line"]],
                        "entrate": [["P1", "simboli", "the off-line"]],
                        "md": ["an off-line test; the off-line mode"], "non_applicate": []},
    # il documento non dice se la parola e' spezzata o composta: la proposta resta della lettura
    "a_capo_non_deciso": {"proposte": [["lettura", "and signi - cant", "and significant"]], "entrate": [],
                          "md": ["heavy weight, and signi - cant consumption"], "non_applicate": []},
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la correzione di una legatura persa prende il contesto che rende unico il suo "
      "prima nella pagina («a signi cant» due volte nella riga da' due correzioni che entrano), un prima che non diventa "
      "unico resta della lettura, una correzione della tabella non applicata si riscrive; a fine riga «signi - cant» e "
      "«signi- cant» diventano «significant» se il PDF va a capo con il trattino in una parola unita, il trattino di una "
      "parola composta resta, e un trattino non deciso lascia la proposta alla lettura")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Le correzioni della tabella dei simboli vengono da una regola: a ogni giro si rifanno con la regola di adesso, sul
# testo della lettura prima delle correzioni. Una scritta dalla regola di prima, gia' applicata, che oggi darebbe
# un'altra proposta esce, e il punto la riscrive giusta; una che la regola scrive uguale resta; la stessa correzione
# decisa da una persona non si tocca. E una correzione della persona il cui pezzo compare piu' volte nella pagina prende
# il contesto dal punto da cui nasce, o dalla sua riga del registro, e si applica solo li'; dove l'occorrenza giusta non
# si sa resta non applicata. La pagina del PDF e' finta, e il confronto del gruppo e' quello vero
GUIDA_RICALCOLO = r"""
import collections, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica, pdf2md
V = verifica.Verifica
raw = Path(sys.argv[2])
FI = ""
class Pagina(verifica.Pagina):
    def __init__(self, testo):
        n = len(testo)
        self.originale, self.ch, self.font = list(testo), list(testo), ["F1"] * n
        self.tradotti, self.refusi_l, self.legature = set(), [], {}
        self.cx, self.cy, self.alt, self.taglia, self.w, self.h = [0.5] * n, [0.5] * n, [0.01] * n, [10.0] * n, 600, 800
def documento(pdf, md, conferma="si"):
    # una pagina sola, un blocco di testo solo: la verifica con il confronto vero, senza il PDF
    righe = {("F1", FI): {"font": "F1", "codice": "U+E103", "vale": "fi", "stato": "proposta", "conferma": conferma,
                          "chi": "Bea Rossi" if conferma else ""}}
    pg = Pagina(pdf)
    pg.traduci({k: v for k, r in righe.items() if (v := verifica.valore_attivo(r)) is not None})
    f = object.__new__(V)
    f.__dict__.update(md=[md], elementi=[{"tipo": "testo", "fonti": [{"p": 0, "i": 0, "s": None}]}], mappa={"pagine": [0]},
                      pagine_c={}, lettura_c={}, stat=collections.Counter(), ignoti=collections.Counter(), indizi=[],
                      punti=[], solo_riga=None, riga=[1], raw=raw, suffisso="", righe_simboli=righe,
                      gruppi=[{"md": [0], "zone": [(0, 0, None)]}],
                      assegnati={0: ({(0, None): list(range(len(pdf)))}, [])})
    f.pagina = lambda p: pg
    f.foglie = lambda p: {(0, None): {"bbox": [0.1, 0.1, 0.9, 0.9], "tipo": "text", "padre": None, "blocco": {}}}
    return f
def gira(f):
    f.punti = []
    for g in f.gruppi:
        f.gruppo_testo(g, f.assegnati)
    for p in f.punti:
        p["id"] = V.id_punto(p)
    return f
def scrivi(correzioni, applicate=(), non_applicate=()):
    for g in raw.glob("correzioni*.json"):
        g.unlink()
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": correzioni}), encoding="utf-8")
    (raw / "correzioni-esito.json").write_text(json.dumps(
        {"applicate": list(applicate), "non_applicate": [dict(c, motivo="testo trovato piu' volte") for c in non_applicate]}),
        encoding="utf-8")
def applica(lettura):
    blocchi = [lettura]
    pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], raw, "")
    es = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    return blocchi[0], es["applicate"], [c["id"] for c in es["non_applicate"]]
uscita = {}

# (1) la correzione della tabella scritta dalla regola di prima: applicata, il .md la porta. La regola di adesso, dal
# testo della lettura, scrive un'altra correzione: la vecchia esce e il punto la riscrive giusta
PDF1 = f"the signi{FI}cant part; heavy weight, and signi{FI}-\r\ncant consumption"
LETTURA1 = "the significant part; heavy weight, and signi - cant consumption"
vecchia = {"id": "S1", "pagina": 1, "prima": "and signi -", "dopo": "and signifi-", "chi": "tabella dei simboli (Bea Rossi)",
           "quando": "2026-01-01", "origine": "simboli", "righe_simboli": ["F1 U+E103"]}
f = gira(documento(PDF1, "the significant part; heavy weight, and signifi- cant consumption"))
scrivi([vecchia], applicate=["S1"])
aggiunte = V.correzioni(f, {})
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
md, fatte, non = applica(LETTURA1)
dopo = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
uscita["simboli_vecchia"] = {"punti_vivi": len(f.punti), "tolte": dati.get("tolte"),
                             "correzioni": [[c["origine"], c["prima"], c["dopo"]] for c in dati["correzioni"]],
                             "aggiunte": len(aggiunte), "md": md, "non_applicate": non,
                             "applicata": fatte == [c["id"] for c in dati["correzioni"]], "tolte_dopo": dopo.get("tolte")}

# (1b) la stessa correzione, che la regola di adesso scrive uguale: resta
giusta = dict(vecchia, prima=dati["correzioni"][0]["prima"] if dati["correzioni"] else "", dopo=dati["correzioni"][0]["dopo"] if dati["correzioni"] else "")
f = gira(documento(PDF1, LETTURA1.replace(giusta["prima"], giusta["dopo"])))
scrivi([giusta], applicate=["S1"])
V.correzioni(f, {})
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
uscita["simboli_giusta"] = {"tolte": dati.get("tolte"), "correzioni": [c["id"] for c in dati["correzioni"]]}

# (2) la stessa correzione sbagliata, decisa da una persona nel registro: non si tocca
della_persona = dict(vecchia, chi="Bea Rossi", origine="registro")
del della_persona["righe_simboli"]
f = gira(documento(PDF1, "the significant part; heavy weight, and signifi- cant consumption"))
scrivi([della_persona], applicate=["S1"])
reg = {"S1": {"id": "S1", "pagina": "1", "esito": "correggi", "prima": "and signi -", "dopo": "and signifi-", "chi": "Bea Rossi"}}
V.correzioni(f, reg)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
uscita["persona"] = {"tolte": dati.get("tolte"), "correzioni": dati["correzioni"]}

# (3) «a signi cant» due volte nella riga: la persona corregge il secondo; il pezzo che ha scritto compare due volte,
# la correzione prende il contesto dal suo punto e si applica solo li'
PDF3 = f"we provide a signi{FI}cant cost advantage that will not result in a signi{FI}cant cost increase"
MD3 = "we provide a signi cant cost advantage that will not result in a signi cant cost increase"
f = gira(documento(PDF3, MD3, conferma=""))
ids = [p["id"] for p in f.punti]
scrivi([])
reg = {ids[1]: {"id": ids[1], "pagina": "1", "riga": "1", "esito": "correggi", "prima": "a signi cant",
                "dopo": "a significant", "chi": "Bea Rossi", "md": f.punti[1]["md"]}}
aggiunte = V.correzioni(f, reg)
md, fatte, non = applica(MD3)
uscita["due_volte"] = {"punti": len(f.punti), "intorno": [c.get("intorno") for c in aggiunte], "md": md,
                       "applicate": fatte == [ids[1]], "non_applicate": non}

# (3b) le due correzioni della persona sulla stessa riga, ciascuna con il suo pezzo, che compare due volte: entrano
# tutte e due, ognuna al suo posto
reg = {ids[0]: {"id": ids[0], "pagina": "1", "riga": "1", "esito": "correggi", "prima": "a signi cant",
                "dopo": "a significant", "chi": "Bea Rossi", "md": f.punti[0]["md"]},
       ids[1]: {"id": ids[1], "pagina": "1", "riga": "1", "esito": "correggi", "prima": "signi cant cost",
                "dopo": "significant cost", "chi": "Bea Rossi", "md": f.punti[1]["md"]}}
scrivi([])
V.correzioni(f, reg)
uscita["due_correzioni"] = applica(MD3)[0]

# (3b') la stessa correzione della persona nei due posti: sono due correzioni, ciascuna con il suo contesto
reg = {i: {"id": i, "pagina": "1", "riga": "1", "esito": "correggi", "prima": "a signi cant", "dopo": "a significant",
           "chi": "Bea Rossi", "md": p["md"]} for i, p in zip(ids, f.punti)}
scrivi([])
V.correzioni(f, reg)
uscita["stessa_due_volte"] = applica(MD3)[0]

# (3b'') la stessa correzione di un'altra gia' nel file con il suo contesto, senza un posto suo: e' la stessa, e non
# entra
gia = {"id": "A1", "pagina": 1, "prima": "a signi cant", "dopo": "a significant", "chi": "Bea Rossi",
       "quando": "2026-01-01", "origine": "registro", "intorno": "in a signi cant cost"}
scrivi([gia])
punti_vivi, f.punti = f.punti, []
uscita["uguale_senza_posto"] = [c["id"] for c in V.correzioni(f, {
    "A1": {"id": "A1", "pagina": "1", "riga": "1", "esito": "correggi", "prima": "a signi cant", "dopo": "a significant"},
    "B1": {"id": "B1", "pagina": "1", "riga": "", "esito": "correggi", "prima": "a signi cant", "dopo": "a significant"}})]
f.punti = punti_vivi

# (3c) la correzione gia' nel file, non applicata perche' il pezzo compare due volte: riceve il contesto, e al giro
# dopo entra
vecchia3 = {"id": ids[1], "pagina": 1, "prima": "a signi cant", "dopo": "a significant", "chi": "Bea Rossi",
            "quando": "2026-01-01", "origine": "registro"}
reg = {ids[1]: dict(reg[ids[1]], prima="a signi cant", dopo="a significant")}
scrivi([vecchia3], non_applicate=[vecchia3])
V.correzioni(f, reg)
uscita["gia_nel_file"] = applica(MD3)

# (4) il punto non c'e' piu' e la riga del registro non dice quale delle due: la correzione resta non applicata
f.punti = []
reg = {"R9": {"id": "R9", "pagina": "1", "riga": "1", "esito": "correggi", "prima": "a signi cant",
              "dopo": "a significant", "chi": "Bea Rossi", "md": MD3}}
scrivi([])
aggiunte = V.correzioni(f, reg)
uscita["non_si_sa"] = {"intorno": [c.get("intorno") for c in aggiunte], "esito": applica(MD3)}

# (4b) il punto non c'e' piu', e il tratto del .md della riga del registro tocca una sola delle due: si applica li'
reg = {"R9": dict(reg["R9"], md="will not result in a signi cant cost incr")}
scrivi([])
aggiunte = V.correzioni(f, reg)
uscita["dal_registro"] = {"intorno": [c.get("intorno") for c in aggiunte], "esito": applica(MD3)}

sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(uscita, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RICALCOLO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
SECONDA = "we provide a signi cant cost advantage that will not result in a significant cost increase"
attesi = {
    # la vecchia «and signi -» -> «and signifi-» esce dal file e dal .md; la regola di adesso scrive la parola intera
    "simboli_vecchia": {"punti_vivi": 0, "tolte": ["S1"],
                        "correzioni": [["simboli", "signi - cant consumption", "significant consumption"]],
                        "aggiunte": 1, "md": "the significant part; heavy weight, and significant consumption",
                        "non_applicate": [], "applicata": True, "tolte_dopo": None},
    "simboli_giusta": {"tolte": None, "correzioni": ["S1"]},
    "persona": {"tolte": None, "correzioni": [{"id": "S1", "pagina": 1, "prima": "and signi -", "dopo": "and signifi-",
                                              "chi": "Bea Rossi", "quando": "2026-01-01", "origine": "registro"}]},
    "due_volte": {"punti": 2, "intorno": ["in a signi cant cost"], "md": SECONDA, "applicate": True, "non_applicate": []},
    "due_correzioni": "we provide a significant cost advantage that will not result in a significant cost increase",
    "stessa_due_volte": "we provide a significant cost advantage that will not result in a significant cost increase",
    "uguale_senza_posto": [],
    "gia_nel_file": [SECONDA, [None], []],
    "non_si_sa": {"intorno": [None], "esito": ["we provide a signi cant cost advantage that will not result in a signi "
                                               "cant cost increase", [], ["R9"]]},
    "dal_registro": {"intorno": ["in a signi cant cost"], "esito": [SECONDA, ["R9"], []]},
}
if isinstance(visto, dict) and isinstance(visto.get("gia_nel_file"), list) and len(visto["gia_nel_file"][1]) == 1:
    visto["gia_nel_file"][1] = [None]   # l'identificativo del punto: basta che sia l'unica applicata
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione della tabella dei simboli scritta dalla regola di prima esce e "
      "il punto la riscrive con la regola di adesso, una che la regola scrive uguale resta, una della persona non si "
      "tocca; il pezzo di una correzione della persona che compare due volte nella riga prende il contesto dal suo punto, "
      "o dalla riga del registro, e si applica solo li'; se l'occorrenza giusta non si sa resta non applicata")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Due occorrenze dello stesso pezzo nella stessa riga, una corretta da una correzione della tabella dei simboli e
# l'altra da una correzione della persona: restano corrette tutte e due, giro dopo giro, e non c'e' niente da togliere,
# anche se la regola di adesso, con l'altra occorrenza gia' corretta, prenderebbe un tratto piu' corto. E le correzioni
# della persona nate dalle voci «correzione non applicata», che nel registro non hanno riga, prendono il posto dalla
# correzione che la voce nomina, o da una riga gemella chiusa «correggi»: ciascuna entra al suo posto
GUIDA_DUE_POSTI = GUIDA_RICALCOLO.split("uscita = {}")[0] + r"""uscita = {}
PDF = f"we see a signi{FI}cant gain here and then a signi{FI}cant gain there"
LETTURA = "we see a signi cant gain here and then a signi cant gain there"
GIUSTO = "we see a significant gain here and then a significant gain there"
for g in raw.glob("correzioni*.json"):
    g.unlink()
registro, giri, md = {}, [], LETTURA
for giro in range(4):
    f = gira(documento(PDF, md))
    if giro == 0:
        # la persona corregge la prima occorrenza, con lo stesso pezzo che la regola scrive per la seconda quando la
        # prima e' gia' corretta; la seconda la corregge da sola la tabella dei simboli
        a = f.punti[0]
        registro[a["id"]] = {"id": a["id"], "pagina": "1", "riga": "1", "esito": "correggi", "prima": "signi cant gain",
                             "dopo": "significant gain", "chi": "Bea Rossi", "md": a["md"]}
    V.correzioni(f, registro)
    dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
    tolte = dati.get("tolte") or []
    md = applica(LETTURA)[0]
    giri.append({"md": md, "tolte": tolte, "correzioni": sorted([c["origine"], c["prima"]] for c in dati["correzioni"])})
uscita["due_posti"] = giri
# lo stato che la regola di prima lasciava: la correzione della tabella tolta, e la seconda occorrenza di nuovo
# sbagliata con il suo punto aperto. Il punto la riscrive, e si torna giusti
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
dati["correzioni"] = [c for c in dati["correzioni"] if c["origine"] == "registro"]
(raw / "correzioni.json").write_text(json.dumps(dati), encoding="utf-8")
md, rotto = applica(LETTURA)[0], []
for giro in range(2):
    f = gira(documento(PDF, md))
    V.correzioni(f, registro)
    tolte = json.loads((raw / "correzioni.json").read_text(encoding="utf-8")).get("tolte") or []
    md = applica(LETTURA)[0]
    rotto.append({"md": md, "tolte": tolte})
uscita["dallo_stato_rotto"] = rotto

MD3 = "we provide a signi cant cost advantage that will not result in a signi cant cost increase"
PDF3 = f"we provide a signi{FI}cant cost advantage that will not result in a signi{FI}cant cost increase"
NOTA = "il testo da correggere non si trova piu' nel .md (rigenerato?): va rivista la correzione "
f = gira(documento(PDF3, MD3, conferma=""))
# V1 nasce dalla voce che nomina D1, che ha la riga; V2 da una voce che nomina una correzione senza riga, e ha una
# gemella chiusa «correggi» con la riga
V1 = {"id": "V1", "pagina": 1, "prima": "a signi cant", "dopo": "a significant", "chi": "Bea Rossi",
      "quando": "2026-01-01", "origine": "registro"}
V2 = dict(V1, id="V2", prima="signi cant cost", dopo="significant cost")
registro = {
    "V1": {"id": "V1", "pagina": "1", "riga": "", "esito": "correggi", "prima": V1["prima"], "dopo": V1["dopo"],
           "md": V1["prima"], "nota": NOTA + "D1", "chi": "Bea Rossi"},
    "D1": {"id": "D1", "pagina": "1", "riga": "1", "esito": "", "prima": "a signi cant", "dopo": "a significant",
           "md": "we provide a signi cant cost advantage that", "nota": "solo nel PDF: 'fi'"},
    "V2": {"id": "V2", "pagina": "1", "riga": "", "esito": "correggi", "prima": V2["prima"], "dopo": V2["dopo"],
           "md": V2["prima"], "nota": NOTA + "D2", "chi": "Bea Rossi"},
    "T2": {"id": "T2", "pagina": "1", "riga": "1", "esito": "correggi", "prima": V2["prima"], "dopo": V2["dopo"],
           "md": "that will not result in a signi cant cost increase", "nota": "solo nel PDF: 'fi'", "chi": "Bea Rossi"},
}
scrivi([V1, V2], non_applicate=[V1, V2])
V.correzioni(f, registro)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
md, fatte, non = applica(MD3)
uscita["dalle_voci"] = {"intorno": {c["id"]: c.get("intorno") for c in dati["correzioni"]}, "md": md,
                        "applicate": sorted(fatte), "non_applicate": non}

# la gemella dice due posti: non si sa quale, e V2 resta non applicata
registro["T3"] = dict(registro["T2"], id="T3", md="we provide a signi cant cost advantage")
scrivi([V2], non_applicate=[V2])
V.correzioni(f, registro)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
uscita["gemelle_due_posti"] = {"intorno": {c["id"]: c.get("intorno") for c in dati["correzioni"]}}

sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(uscita, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DUE_POSTI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
GIUSTO = "we see a significant gain here and then a significant gain there"
attesi = {
    "due_posti": [{"md": GIUSTO, "tolte": [], "correzioni": c} for c in [[["registro", "signi cant gain"],
                                                                         ["simboli", "then a signi cant gain"]]] * 4],
    # T2, la gemella, cade nello stesso posto di V2: e' la stessa correzione, e non entra una seconda volta
    "dallo_stato_rotto": [{"md": GIUSTO, "tolte": []}] * 2,
    "dalle_voci": {"intorno": {"V1": "provide a signi cant cost", "V2": "a signi cant cost increase"},
                   "md": "we provide a significant cost advantage that will not result in a significant cost increase",
                   "applicate": ["V1", "V2"], "non_applicate": []},
    "gemelle_due_posti": {"intorno": {"V2": None, "V1": "provide a signi cant cost"}},
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "due occorrenze dello stesso pezzo nella riga, una corretta dalla tabella dei "
      "simboli e una dalla persona, restano corrette tutte e due per quattro giri, senza niente da togliere; le "
      "correzioni della persona nate dalle voci «correzione non applicata» prendono il posto dalla correzione che la "
      "voce nomina o da una gemella chiusa «correggi», ed entrano ciascuna al suo posto; con due gemelle in due posti "
      "il posto non si sa")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Il campione con i punti chiusi dai giudici: quando il documento non ha piu' punti aperti, oltre agli elementi
# confermati entrano 10 chiusure dei giudici, scelte a caso con un seme loro, o tutte se sono meno; una parte gia'
# estratta, e gli elementi gia' estratti, restano come sono; un punto aperto o uno stato di prima «verificato» non
# la fanno estrarre. La pagina del PDF e' finta, ma ha cio' che campione() le chiede
GUIDA_GIUDICI = r"""
import csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])
conf = json.loads(sys.argv[3])
class Ritaglio:
    def save(self, f):
        Path(f).write_bytes(b"png")
class Immagine:
    size = (100, 100)
    def crop(self, box):
        return Ritaglio()
class Pagina:
    def render(self, scale):
        return types.SimpleNamespace(to_pil=lambda: Immagine())
if conf.get("verificato_prima"):
    (raw / "stato-verifica.json").write_text(json.dumps({"riga": "verificato il 2026-01-01. ..."}), encoding="utf-8")
frasi = [f"La frase numero {k} del documento e' stata confermata dalle letture, e puo' entrare." for k in range(40)]
# i punti di oggi chiusi dai giudici, uno chiuso da una persona, uno aperto se la prova lo chiede, e due righe di
# storia: una correzione dei giudici entrata nel .md, che conta, e una conferma di un punto che non c'e' piu', che no
punti, registro = [], {}
for k in range(conf["giudici"]):
    i = f"G{k:02d}"
    punti.append({"id": i, "esito": "ok", "bbox": [0.1, 0.1, 0.5, 0.2], "pagina": 1, "blocco_md": None})
    registro[i] = {"id": i, "chi": "giudici 3/3", "esito": "ok", "md": f"testo confermato {i}", "pdf": "",
                   "pagina": "1", "riga": str(k + 1), "prima": "", "dopo": ""}
punti.append({"id": "P1", "esito": "ok", "bbox": None, "pagina": 1, "blocco_md": None})
registro["P1"] = {"id": "P1", "chi": "una persona", "esito": "ok", "md": "visto da una persona", "pagina": "1"}
if conf.get("aperto"):
    punti.append({"id": "A1", "esito": "", "bbox": None, "pagina": 1, "blocco_md": None})
    registro["A1"] = {"id": "A1", "chi": "", "esito": "", "md": "aperto", "pagina": "1"}
if conf.get("storia"):
    registro["S1"] = {"id": "S1", "chi": "giudici 3/3", "esito": "correggi", "md": "tesTo sbagliato", "pdf": "testo giusto",
                      "pagina": "1", "riga": "50", "prima": "tesTo sbagliato", "dopo": "testo giusto"}
    registro["S2"] = {"id": "S2", "chi": "giudici 3/3", "esito": "ok", "md": "un punto che non c'e' piu'", "pagina": "1"}
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti, gruppi=[{"md": [k], "zone": []} for k in range(40)],
                              elementi=[{"tipo": "testo"}] * 40, md=frasi, riga=list(range(1, 41)), doc={0: Pagina()},
                              bbox_di=lambda zone: (0, (0.1, 0.1, 0.5, 0.5)), CAMPIONE=verifica.Verifica.CAMPIONE,
                              CAMPI_CAMPIONE=verifica.Verifica.CAMPI_CAMPIONE, cartella=raw.parent,
                              mappa={"file": "testo.md"},
                              pagina=lambda p: types.SimpleNamespace(ch=[], x0=[], x1=[], cy=[], alt=[]))
esiti = []
for giro in range(conf.get("giri", 1)):
    if giro == 1:
        # al secondo giro la persona ha risposto a una voce dei giudici, e il registro puo' avere altre loro chiusure
        for k in range(conf["giudici"], conf["giudici"] + conf.get("poi", 0)):
            i = f"G{k:02d}"
            punti.append({"id": i, "esito": "ok", "bbox": [0.1, 0.1, 0.5, 0.2], "pagina": 1, "blocco_md": None})
            registro[i] = {"id": i, "chi": "giudici 3/3", "esito": "ok", "md": f"testo confermato {i}", "pdf": "",
                           "pagina": "1", "riga": str(k + 1), "prima": "", "dopo": ""}
        with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
            righe = list(csv.DictReader(h, delimiter=";"))
        for r in righe:
            if r["parte"] == "giudici":
                r["esito"], r["chi"] = conf.get("risposta", "ok"), "una persona"
                break
        with open(raw / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";")
            w.writeheader()
            w.writerows(righe)
    cmp = verifica.Verifica.campione(finto, registro)
    with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
        righe = list(csv.DictReader(h, delimiter=";"))
    esiti.append({"cmp": cmp, "righe": righe,
                  "ritagli": sorted(f.stem for f in (raw / "campione-ritagli").glob("*.png"))})
print(json.dumps(esiti))
"""


def campione_dei_giudici(conf, prima=None):
    """Lancia la guida in una cartella nuova; prima: le righe di un campione gia' scritto."""
    with tempfile.TemporaryDirectory() as t:
        raw = Path(t) / "doc" / "_raw"
        raw.mkdir(parents=True)
        if prima is not None:
            with open(raw / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
                w = csv.DictWriter(h, fieldnames=list(prima[0]), delimiter=";")
                w.writeheader()
                w.writerows(prima)
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_GIUDICI, str(QUI), str(raw), json.dumps(conf)],
                           capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    try:
        return r, json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return r, None


def dei_giudici(giro):
    return [x for x in giro["righe"] if x.get("parte") == "giudici"]


# con 12 chiusure dei giudici di oggi e una correzione dei giudici entrata nel .md: 30 + 10 voci, le 10 fra quelle
# 13 (non la conferma di un punto che non c'e' piu', non la chiusura di una persona), con il testo che i giudici hanno
# fatto entrare o confermato e il ritaglio; e due documenti uguali hanno le stesse 10
r, visto = campione_dei_giudici({"giudici": 12, "storia": True})
r2, visto2 = campione_dei_giudici({"giudici": 12, "storia": True})
pool = {f"G{k:02d}" for k in range(12)} | {"S1"}
testo_di = {f"G{k:02d}": f"testo confermato G{k:02d}" for k in range(12)} | {"S1": "testo giusto"}
g = dei_giudici(visto[0]) if visto else []
bene = (r.returncode == 0 and visto is not None and visto2 is not None
        and visto[0]["cmp"]["estratti"] == 30 and visto[0]["cmp"]["giudici_estratti"] == 10 and len(visto[0]["righe"]) == 40
        and len(g) == 10 and {x["punto"] for x in g} <= pool and len({x["punto"] for x in g}) == 10
        and all(x["tipo"] == "chiusura dei giudici" and x["nel_md"] == testo_di[x["punto"]] and x["id"] in visto[0]["ritagli"]
                for x in g)
        and all(x["parte"] == "" for x in visto[0]["righe"] if x not in g)
        and [x["punto"] for x in g] == [x["punto"] for x in dei_giudici(visto2[0])])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un documento con piu' di 10 chiusure dei giudici ha nel campione 30 + 10 voci, "
      "le 10 sono chiusure dei giudici, con il testo che hanno fatto entrare o confermato, e sono le stesse a ogni giro")
if not bene:
    print("      " + str(visto and visto[0]["cmp"]) + " " + str([x.get("punto") for x in g]) + " "
          + r.stderr.decode("utf-8", "replace").strip()[-400:])

# con 4 chiusure ne entrano 4
r, visto = campione_dei_giudici({"giudici": 4})
bene = (r.returncode == 0 and visto is not None and visto[0]["cmp"]["giudici_estratti"] == 4
        and sorted(x["punto"] for x in dei_giudici(visto[0])) == ["G00", "G01", "G02", "G03"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "con 4 chiusure dei giudici ne entrano 4")
if not bene:
    print("      " + str(visto and visto[0]["cmp"]) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# con un punto aperto, o con lo stato di prima «verificato», la parte dei giudici non si estrae
r, visto = campione_dei_giudici({"giudici": 12, "aperto": True})
r2, visto2 = campione_dei_giudici({"giudici": 12, "verificato_prima": True})
bene = (r.returncode == 0 and r2.returncode == 0 and visto is not None and visto2 is not None
        and visto[0]["cmp"]["giudici_estratti"] == 0 and visto2[0]["cmp"]["giudici_estratti"] == 0
        and visto[0]["cmp"]["estratti"] == 30 and visto2[0]["cmp"]["estratti"] == 30)
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "con un punto aperto, o in un documento gia' verificato, le chiusure dei giudici "
      "non entrano nel campione")
if not bene:
    print("      " + str(visto and visto[0]["cmp"]) + " " + str(visto2 and visto2[0]["cmp"]) + " "
          + (r.stderr + r2.stderr).decode("utf-8", "replace").strip()[-400:])

# un campione gia' scritto, nella forma di prima e rivisto in parte, tiene le sue righe e i loro esiti, e riceve la
# parte dei giudici; al giro dopo, con altre chiusure dei giudici nel registro, la parte gia' estratta resta com'e',
# con la risposta della persona
vecchio = [{"id": f"K{k}", "tipo": "frase", "pagina": "1", "riga": str(k), "nel_md": f"una frase del campione {k}",
            "esito": "ok" if k < 5 else "", "chi": "una persona" if k < 5 else "", "quando": "2026-01-01" if k < 5 else "",
            "commento": ""} for k in range(30)]
r, visto = campione_dei_giudici({"giudici": 12, "giri": 2, "poi": 20}, prima=vecchio)
chiave = (lambda x: (x["id"], x["tipo"], x["nel_md"], x["esito"], x["chi"], x["quando"]))
bene = (r.returncode == 0 and visto is not None
        and [chiave(x) for x in visto[0]["righe"] if x["parte"] == ""] == [chiave(dict(x, parte="", punto="")) for x in vecchio]
        and visto[0]["cmp"]["rivisti"] == 5 and visto[0]["cmp"]["giudici_estratti"] == 10
        and [x["punto"] for x in dei_giudici(visto[1])] == [x["punto"] for x in dei_giudici(visto[0])]
        and [x["id"] for x in visto[1]["righe"] if x["parte"] == ""] == [x["id"] for x in vecchio]
        and visto[1]["cmp"]["giudici_estratti"] == 10 and visto[1]["cmp"]["giudici_rivisti"] == 1
        and dei_giudici(visto[1])[0]["esito"] == "ok")
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un campione gia' scritto non cambia: riceve la parte dei giudici una volta sola, "
      "e la parte gia' estratta resta com'e', con le risposte della persona")
if not bene:
    print("      " + str(visto and [g["cmp"] for g in visto]) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# un errore su una voce dei giudici conta come gli errori del campione e si conta a parte; nella riga dello stato
# toglie il «verificato», come una voce dei giudici ancora da rivedere; tutte riviste senza errori, il documento e'
# verificato e la riga lo dice
r, visto = campione_dei_giudici({"giudici": 12, "giri": 2, "risposta": "errore: manca una virgola"})
r2, st_errore = stato_finto({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0, "errori_id": [],
                             "giudici_estratti": 2, "giudici_rivisti": 2, "giudici_errori": 1, "giudici_corretti": 0,
                             "giudici_errori_id": ["G7"]})
r3, st_da_rivedere = stato_finto({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0, "errori_id": [],
                                  "giudici_estratti": 2, "giudici_rivisti": 1, "giudici_errori": 0, "giudici_corretti": 0,
                                  "giudici_errori_id": []})
r4, st_fatto = stato_finto({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0, "errori_id": [],
                            "giudici_estratti": 2, "giudici_rivisti": 2, "giudici_errori": 0, "giudici_corretti": 0,
                            "giudici_errori_id": []})
bene = (r.returncode == 0 and visto is not None and visto[1]["cmp"]["giudici_errori"] == 1
        and visto[1]["cmp"]["errori"] == 0 and visto[1]["cmp"]["giudici_errori_id"] == [dei_giudici(visto[1])[0]["id"]]
        and isinstance(st_errore, dict) and st_errore["riga"].startswith("in corso")
        and "1 errori trovati fra le chiusure dei giudici del campione (da studiare: G7)" in st_errore["riga"]
        and isinstance(st_da_rivedere, dict) and st_da_rivedere["riga"].startswith("in corso")
        and "chiusure dei giudici del campione da rivedere (1 di 2)" in st_da_rivedere["riga"]
        and isinstance(st_fatto, dict) and st_fatto["riga"].startswith("verificato")
        and "Chiusure dei giudici nel campione: 2 riviste, 0 errori." in st_fatto["riga"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un errore su una voce dei giudici del campione toglie il «verificato», come una "
      "voce dei giudici da rivedere; riviste tutte senza errori, il documento e' verificato")
if not bene:
    print("      " + str(visto and visto[1]["cmp"]) + " " + str(st_errore) + " " + str(st_da_rivedere) + " " + str(st_fatto)
          + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Il delimitatore che non si vede: «\left.», «\right.» e «\big.» non lasciano un punto fra i caratteri della
# formula, e un punto vero, di un numero o dopo un altro comando, resta. Vale per i comandi di verifica.DELIMITATORI
GUIDA_DELIMITATORE = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8")
import collections, verifica
visibili = [verifica.latex_visibile(x) for x in json.loads(sys.argv[2])]
# ogni comando dell'insieme, uno per uno: il punto che lo segue non si scrive, e il comando non e' ignoto
storti = []
for c in sorted(verifica.DELIMITATORI):
    ignoti = collections.Counter()
    if verifica.latex_visibile(c + " . x", ignoti) != "x" or ignoti:
        storti.append(c)
print(json.dumps({"visibili": visibili, "storti": storti, "comandi": len(verifica.DELIMITATORI)}, ensure_ascii=False))
"""
CASI_DELIMITATORE = [
    (r"\left.\theta_{o} / \theta_{i}\right|_{x}\approx 0.64,\left. \theta_{o}\right|_{y}", "θo/θi|x≈0.64,θo|y"),
    (r"\left( a \right. = b", "(a=b"),
    (r"\left\{ a \middle. b \right\}", "{ab}"),
    (r"a = 0.5 \cdot b. \quad c", "a=0.5·b.c"),
    (r"\left| x \right|.", "|x|."),
    (r"\bigl. a \bigr| b", "a|b"),
    (r"\Big . x \Big)", "x)"),
    (r"\biggr. = 2 \Bigm. 3", "=23"),
    (r"\bigl( a \bigr).", "(a)."),
    (r"x = \alpha.", "x=α."),
    (r"\left. a \right\rangle.", "a⟩."),
    (r"a \biggm. b \Biggm . c", "abc"),
    (r"a \biggm| b \Biggm\vert c.", "a|b|c."),
    (r"a \quad. b", "a.b"),
    (r"\displaystyle. x", ".x"),
]
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DELIMITATORE, str(QUI),
                    json.dumps([c[0] for c in CASI_DELIMITATORE])], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = r.returncode == 0 and visto == {"visibili": [c[1] for c in CASI_DELIMITATORE], "storti": [], "comandi": 19}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ")
      + "latex_visibile: il punto che segue \\left, \\right, \\middle o un comando di grandezza non si scrive, anche "
        "dopo uno spazio, e questo vale per ognuno dei 19 comandi di DELIMITATORI, nessuno dei quali e' ignoto; il "
        "punto di un numero, quello che chiude la formula, quello dopo una barra o una parentesi chiusa e quello dopo "
        "un altro comando, anche senza segno, restano")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Un altro processo - chi controlla i file appena scritti, chi li indicizza - puo' tenere per un istante il file che
# scrivi_csv_intero sostituisce, e rifiutare la sostituzione: si riprova per la via di persona.sostituisci_file. Con un
# os.replace finto che rifiuta due volte e poi riesce il file nuovo si scrive; con uno che rifiuta sempre il file resta
# com'era, il file accanto si toglie, e l'errore passa a chi chiama
GUIDA_SOSTITUZIONE = r"""
import json, os, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import persona, verifica
persona.ATTESE_SOSTITUZIONE = (0, 0, 0)
f, rifiuti = Path(sys.argv[2]), int(sys.argv[3])
f.write_text("di prima", encoding="utf-8")
vero, tentativi = os.replace, []
def finto(a, b):
    tentativi.append(str(b))
    if len(tentativi) <= rifiuti:
        raise PermissionError(13, "Accesso negato")
    vero(a, b)
os.replace = finto
try:
    verifica.scrivi_csv_intero(f, ["a", "b"], [{"a": "1", "b": "2"}])
    errore = ""
except Exception as e:
    errore = type(e).__name__
print(json.dumps({"tentativi": len(tentativi), "errore": errore,
                  "testo": f.read_bytes().decode("utf-8-sig").replace("\r\n", "\n"),
                  "accanto": f.with_name(f.name + ".nuovo").exists()}))
"""
visti = []
with tempfile.TemporaryDirectory() as t:
    for rifiuti in (2, 99):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SOSTITUZIONE, str(QUI), str(Path(t) / "tabella.csv"),
                            str(rifiuti)], capture_output=True,
                           env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
        try:
            visti.append(json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1]))
        except (ValueError, IndexError):
            visti.append(r.stderr.decode("utf-8", "replace").strip()[-400:])
bene = visti == [{"tentativi": 3, "errore": "", "testo": "a;b\n1;2\n", "accanto": False},
                 {"tentativi": 4, "errore": "PermissionError", "testo": "di prima", "accanto": False}]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ")
      + "scrivi_csv_intero: una sostituzione rifiutata due volte si riprova e il file si scrive; rifiutata sempre, il "
        "file resta com'era, il file accanto si toglie e l'errore passa a chi chiama")
if not bene:
    print("      " + str(visti))

# I ritagli e le scatole dei punti: quelli di un punto che non c'e' piu' restano finche' il registro ne porta la riga,
# e gli altri si tolgono. Due giri di Verifica.ritagli su una cartella temporanea, con una pagina finta al posto del PDF
GUIDA_RITAGLI = r"""
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
raw = Path(sys.argv[2])


class Immagine:
    size = (1000, 1400)

    def crop(self, box):
        return self

    def save(self, f):
        Path(f).write_bytes(b"png")


class PaginaFinta:
    def render(self, scale):
        return types.SimpleNamespace(to_pil=lambda: Immagine())


def punto(i, y):
    return {"id": i, "pagina": 1, "bbox": [0.1, y, 0.4, y + 0.02]}


def giro(punti, noti, conflitto=False):
    if noti is None:
        (raw / "registro.csv").unlink(missing_ok=True)
    elif noti == "troncato":
        (raw / "registro.csv").write_bytes(b"")
    else:
        righe = ["id;esito"] + [i + ";ok" for i in noti]
        if conflitto:
            righe = righe[:1] + ["<<<<<<< HEAD"] + righe[1:] + ["=======", ">>>>>>> altro"]
        (raw / "registro.csv").write_text(chr(10).join(righe) + chr(10), encoding="utf-8-sig")
    finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti, doc=[PaginaFinta()])
    verifica.Verifica.ritagli(finto)
    cart = raw / "verifica-ritagli"
    return [sorted(f.name for f in cart.glob("*.png")),
            json.loads((cart / "_zone.json").read_text(encoding="utf-8"))]


primo = giro([punto("aaaa0001", 0.1), punto("bbbb0002", 0.3), punto("cccc0003", 0.5)], None)
(raw / "verifica-ritagli" / "bbbb0002-segno.png").write_bytes(b"png")
(raw / "verifica-ritagli" / "dddd0004.png").write_bytes(b"png")
# il registro porta i marcatori di un conflitto, e non si legge: non si toglie niente
rotto = giro([punto("aaaa0001", 0.1)], ["aaaa0001", "bbbb0002", "eeee0005"], conflitto=True)
# il registro c'e' e ha zero byte, un salvataggio troncato: non si toglie niente
troncato = giro([punto("aaaa0001", 0.1)], "troncato")
secondo = giro([punto("aaaa0001", 0.1)], ["aaaa0001", "bbbb0002", "eeee0005"])
print(json.dumps([primo, secondo, rotto, troncato]))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RITAGLI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
Z = {"aaaa0001.png": [1, 0.1, 0.1, 0.4, 0.12], "bbbb0002.png": [1, 0.1, 0.3, 0.4, 0.32],
     "cccc0003.png": [1, 0.1, 0.5, 0.4, 0.52]}
bene = r.returncode == 0 and visto == [
    [["aaaa0001.png", "bbbb0002.png", "cccc0003.png"], Z],
    [["aaaa0001.png", "bbbb0002.png"], {k: Z[k] for k in ("aaaa0001.png", "bbbb0002.png")}],
    [["aaaa0001.png", "bbbb0002-segno.png", "bbbb0002.png", "cccc0003.png", "dddd0004.png"], Z],
    [["aaaa0001.png", "bbbb0002-segno.png", "bbbb0002.png", "cccc0003.png", "dddd0004.png"], Z]]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ")
      + "ritagli: il ritaglio e la scatola di un punto che non c'e' piu' restano se il registro ne porta la riga; "
        "quelli di un punto che il registro non porta, un ritaglio segnato e un file che non e' di un punto si "
        "tolgono, e una riga del registro senza ritaglio non lascia una scatola; con un registro che non si legge, "
        "per i marcatori di un conflitto o perche' ha zero byte, non si toglie niente")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# la catena del giro vero: due correzioni sulla stessa riga, la prima cerca un testo che solo la seconda, dopo di lei
# nell'elenco, toglie; a giro finito la pagina porta il suo dopo e non il suo prima, e la prima e' fatta, non una voce
# da rivedere. Una che non trova il suo testo e non trova nemmeno il suo dopo resta non applicata
GUIDA_CATENA = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + r"""raw = Path(sys.argv[2])
import pdf2md
(raw / "correzioni.json").write_text(json.dumps({"correzioni": [
    {"id": "P", "pagina": 1, "prima": "(60-120 and 39.0-", "dopo": "27.5-35.0 C and 39.0-63.8%,", "origine": "registro"},
    {"id": "S", "pagina": 1, "prima": "27.5- -35.0 C and 39.0- -63.8%,", "dopo": "(60-120 and 39.0-", "origine": "registro"},
    {"id": "Q", "pagina": 1, "prima": "non c'e'", "dopo": "nemmeno questo", "origine": "registro"}]}), encoding="utf-8")
blocchi = ["varied between 27.5- -35.0 C and 39.0- -63.8%, respectively."]
pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], raw, "")
e = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
print(json.dumps({"blocchi": blocchi, "applicate": e["applicate"], "non": [c["id"] for c in e["non_applicate"]]}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CATENA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, dict) and visto["blocchi"] == ["varied between 27.5-35.0 C and 39.0-63.8%, respectively."]
        and sorted(visto["applicate"]) == ["P", "S"] and visto["non"] == ["Q"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione che non trova il suo testo perche' un'altra dopo di lei lo cambia, "
      "e a giro finito trova il suo dopo e non il suo prima, e' fatta; una che non trova ne' l'uno ne' l'altro no")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# una didascalia il .md la scrive in corsivo: le frasi del campione non si portano dietro l'asterisco che chiude, e
# restano pezzi del .md; in un testo l'asterisco di un corsivo dentro la frase resta
GUIDA_DIDASCALIA = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + r"""
import verifica
V = verifica.Verifica
did = "*Fig. 1. Water uptake of six test pieces, measured at 30 °C.*"
testo = "The *composite* sponge sits halfway between the other two. It works well enough here."
sigle = ("> E-mail address: [anna_neri@example.com](mailto:anna_neri@example.com) (A. Neri). "
         "As shown by Smith et al. (2005) in Fig. 3, the capacity grows. Then it falls again after the peak.")
print(json.dumps({"did": V.frasi_del_campione("didascalia", did), "testo": V.frasi_del_campione("testo", testo),
                  "sigle": V.frasi_del_campione("testo", sigle)}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DIDASCALIA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, dict)
        and visto["did"] == ["Water uptake of six test pieces, measured at 30 °C."]
        and visto["testo"] == ["The *composite* sponge sits halfway between the other two."]
        and visto["sigle"] == ["> E-mail address: [anna_neri@example.com](mailto:anna_neri@example.com) "
                               "(A. Neri).", "As shown by Smith et al. (2005) in Fig. 3, the capacity grows.",
                               "Then it falls again after the peak."])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "le frasi del campione di una didascalia in corsivo non portano l'asterisco "
      "che chiude; in un testo il corsivo dentro la frase resta; un'iniziale e un'abbreviazione non chiudono la frase")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# un punto di segni cambia solo i segni: la proposta che cambia le lettere e' presa in un altro posto e si scarta. Il
# caso vero: un paragrafo che continua sulla pagina dopo, e il pezzo del PDF preso attorno a un trattino uguale
GUIDA_SEGNI_LETTERE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + r"""
import verifica
s = verifica.stesse_lettere
print(json.dumps([s("27.5– -35.0 °C", "27.5–35.0 °C"), s("39.0– -63.8%, respectively.", "39.0–63.8%, respectively."),
                  s("27.5– -35.0 °C", "regeneration temperatures (60–120"), s("Čuček", "Cucek"), s("a-b", "ab c")]))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEGNI_LETTERE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [True, True, False, True, False]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una proposta di segni che cambia le lettere e' presa in un altro posto; una "
      "che cambia solo trattini, spazi e segni sopra le lettere no")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# il controllo della persona porta il documento a verificato: il testo che scrive al posto di una frase del campione
# diventa una correzione del solo tratto che cambia; la frase del .md come la legge chi legge dice che il .md e' giusto;
# un pezzo della frase esce dal campione; una frase con una formula, o il testo di un'altra frase, si chiede di nuovo;
# e quando ogni errore dell'ultimo giro e' corretto nel .md si estrae un giro nuovo
GUIDA_CAMPIONE_PERSONA = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + r"""
import verifica
V = verifica.Verifica
c = verifica.correzione_dal_campione
fr = "Thanks to its unique inner shape, the composite sponge sits halfway between the other two."
didascalia = "Water uptake of six test pieces.*"
riga_indirizzo = "> E-mail address: [anna_neri@example.com](mailto:anna_neri@example.com) (A. Neri)."
casi = {
    "asterisco": c(didascalia, "Water uptake of six test pieces."),
    "parola": c(fr, fr.replace("unique", "uniqe").replace("uniqe", "unique").replace("composite", "compound")),
    "giusto": c(fr, "  " + fr.replace(" ", "  ") + " "),
    "pezzo": c(fr, "Thanks to its unique inner shape, the composite sponge sits halfway between the other"),
    "formula": c("the value $x_1$ is large enough for all of us", "the value x1 is large enough for all of us"),
    "risposta": [verifica.testo_della_risposta("sbagliato: «abc def»"), verifica.testo_della_risposta("errore")],
    # la frase si mostra e si confronta come la legge chi legge: i segni del Markdown non si vedono, e una risposta
    # che non li porta non li toglie dal .md
    "visibile": verifica.testo_visibile(riga_indirizzo)[0],
    "tagliata": c(riga_indirizzo[:riga_indirizzo.index("(A.") + 3], "E-mail address: anna_neri@example.com (A.Neri)."),
    "intera giusta": c(riga_indirizzo, "E-mail address: anna_neri@example.com (A. Neri)."),
    "intera parola": c(riga_indirizzo, "E-mail address: anna_neri@example.com (A. Nerri)."),
    "collegamento": c(riga_indirizzo, "E-mail address: anna_neri@example.it (A. Neri)."),
    "corsivo": c("The *composite* sponge sits in the middle.",
                 "The compound sponge sits in the middle."),
    "attraverso un segno": c("The *composite* sponge sits in the middle.",
                             "The compound drying pad sits in the middle."),
    "a capo": c(fr, fr.replace("composite", "com" + chr(10) + "posite")),
    # la persona ricopia un'altra frase del ritaglio, o della pagina che il ritaglio mostra: non diventa una
    # correzione, che la metterebbe al posto di questa. Una sola parola cambiata, accanto, resta una correzione
    "altra frase": c("The boundary layer thickness grows with the distance from the leading edge of the plate.",
                     "The heat transfer coefficient decreases along the plate as the flow develops further."),
    "stesso inizio": c("The heat transfer coefficient decreases along the plate as the flow develops further.",
                       "The heat transfer coefficient increases with the Reynolds number of the incoming flow."),
    "una parola": c("The heat transfer coefficient decreases along the plate as the flow develops further.",
                    "The heat transfer coefficient decreases along the plate as the flow develops farther."),
    # la pagina mostra una chiusura dei giudici com'e' nel .md, segni compresi: la risposta di chi ricopia cio' che
    # vede non diventa una correzione, perche' i segni entrerebbero dentro i segni
    "giudici": V.correzione_della_riga({"tipo": V.TIPO_GIUDICI, "nel_md": "The *composite* desiccant.",
                                        "esito": "errore", "commento": "sbagliato: «The *compound* desiccant.»"}),
    "frase di testo": V.correzione_della_riga({"tipo": "frase", "nel_md": "The composite desiccant.",
                                               "esito": "errore", "commento": "sbagliato: «The compound desiccant.»"}),
}
r = lambda i, esito, giro="": {"id": i, "esito": esito, "giro": giro}
giri = {
    "corretto, ultimo giro": V.serve_un_giro_nuovo([r("a", "ok"), r("b", "errore")], {"b"}),
    "non ancora nel .md": V.serve_un_giro_nuovo([r("a", "ok"), r("b", "errore")], set()),
    "senza errori": V.serve_un_giro_nuovo([r("a", "ok"), r("b", "ok")], set()),
    "giro nuovo da rivedere": V.serve_un_giro_nuovo([r("a", "ok"), r("b", "errore"), r("c", "", "2")], {"b"}),
    "giro nuovo pulito": V.serve_un_giro_nuovo([r("a", "ok"), r("b", "errore"), r("c", "ok", "2")], {"b"}),
    "errore nel giro nuovo": V.serve_un_giro_nuovo([r("a", "ok"), r("b", "errore"), r("c", "errore", "2")], {"b", "c"}),
    "con una esclusa": V.serve_un_giro_nuovo([r("a", "esclusa"), r("b", "errore")], {"b"}),
    "solo una esclusa": V.serve_un_giro_nuovo([r("a", "esclusa"), r("b", "ok")], set()),
}
print(json.dumps({"casi": casi, "giri": giri}))  # le lettere accentate come codici: la pipe non le porta
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE_PERSONA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
casi = (visto or {}).get("casi") or {}
bene = (isinstance(visto, dict)
        and casi.get("asterisco") == ["correggi", "pieces.*", "pieces."]
        and casi.get("parola") == ["correggi", "composite", "compound"]
        and casi.get("giusto") == ["giusto"]
        and casi.get("pezzo") == ["esclusa", "il testo scritto è un pezzo della frase: il ritaglio non la mostra intera"]
        and casi.get("formula") == ["da richiedere",
                                    "la frase porta una formula, e la correzione la scrive chi conosce il LaTeX"]
        and casi.get("risposta") == ["abc def", None]
        and casi.get("visibile") == "E-mail address: anna_neri@example.com (A. Neri)."
        and casi.get("tagliata") == ["da richiedere", "il testo scritto va oltre la frase segnata: il programma non "
                                     "sa dove mettere ciò che è in più"]
        and casi.get("intera giusta") == ["giusto"]
        and casi.get("intera parola") == ["correggi", "Neri).", "Nerri)."]
        and casi.get("collegamento") == ["da richiedere", "la differenza sta nel testo di un collegamento, il cui "
                                         "indirizzo resterebbe com'è"]
        and casi.get("corsivo") == ["correggi", "composite", "compound"]
        and casi.get("attraverso un segno") == ["da richiedere", "la differenza tocca un segno del Markdown, che la "
                                                "pagina non mostra"]
        and casi.get("a capo") == ["da richiedere", "il programma non ritrova il tratto che cambia"]
        and casi.get("altra frase") == casi.get("stesso inizio") == [
            "da richiedere", "il testo scritto cambia più di metà della frase segnata: può essere un'altra frase del "
                             "ritaglio"]
        and casi.get("una parola") == ["correggi", "further.", "farther."]
        and "giudici" in casi and casi["giudici"] is None
        and casi.get("frase di testo") == ["correggi", "composite", "compound"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il testo che la persona scrive al posto di una frase del campione corregge il "
      "solo tratto che cambia; il testo del .md e' un si'; un pezzo della frase esce dal campione; una formula si chiede di "
      "nuovo; la frase si confronta come la legge chi legge, e la risposta non toglie i segni del Markdown ne' raddoppia "
      "il testo che va oltre la frase; il testo di un'altra frase non diventa una correzione su questa; e ognuna "
      "delle sei ragioni per cui una risposta resta da richiedere e' quella del suo caso, parola per parola; "
      "la risposta a una chiusura dei giudici, che la pagina mostra com'e' nel .md, "
      "resta da guardare, e quella a una frase di testo diventa la correzione")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])
giri = (visto or {}).get("giri") or {}
bene = giri == {"corretto, ultimo giro": True, "non ancora nel .md": False, "senza errori": False,
                "giro nuovo da rivedere": False, "giro nuovo pulito": False, "errore nel giro nuovo": True,
                "con una esclusa": True, "solo una esclusa": False}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un giro nuovo del campione si estrae quando ogni errore dell'ultimo giro e' "
      "corretto nel .md, e non quando il giro nuovo e' da rivedere o e' pulito")
if not bene:
    print("      " + str(giri))

# i segni che le lettere intorno non riconoscono si riconoscono dalla lettera allineata che segue: una formula in linea
# cambia le lettere intorno ai suoi segni, e senza le ancore il punto starebbe al primo segno del tratto - il ritaglio di
# una frase e il testo del .md di un'altra. E una proposta non toglie gli apici e i pedici che il .md porta
GUIDA_ANCORE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + r"""
import verifica
t = verifica.tratti_per_ancora
casi = {
    # il PDF ha un trattino a capo che non si decide, due segni in una formula e un altro segno; il .md ha due meno
    # in piu' in un'altra frase, e gli stessi tre segni
    "due posti": t(["ʔ", "−", "−", "−"], [(51, 300), (51, 480), (51, 480), (51, 700)],
                   ["−", "−", "−", "−", "−"], [(51, 420), (51, 437), (51, 480), (51, 480), (51, 700)]),
    "stesso posto": t(["+", "×"], [(3, 10), (3, 30)], ["−", "×"], [(3, 10), (3, 30)]),
    "vicini": t(["+", "×"], [(3, 10), (3, 90)], ["−", "×"], [(3, 14), (3, 90)]),
    "senza ancora": t(["+", "×"], [None, (3, 30)], ["−", "×"], [(3, 200), (3, 30)]),
    "altro blocco": t(["+"], [(3, 10)], ["−"], [(4, 10)]),
    "uguali": t(["−", "−"], [(3, 10), (3, 10)], ["−", "−"], [(3, 10), (3, 10)]),
}
p = verifica.apici_e_pedici_come_nel_md
pedici = [p("SiO2 · xH2O", "SiO₂ Æ xH₂O"), p("(H2O), m2 e H2O2", "la (H₂O), m² e H2O2"), p("H2O e CO2", "H2O e CO2")]
print(json.dumps({"casi": casi, "pedici": pedici}))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ANCORE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (visto or {}).get("casi") == {
    "due posti": [[0, 1, 0, 0], [1, 1, 0, 2]], "stesso posto": [[0, 1, 0, 1]], "vicini": [[0, 1, 0, 1]],
    "senza ancora": [[0, 1, 0, 1]], "altro blocco": [[0, 1, 0, 0], [1, 1, 0, 1]], "uguali": []}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "i segni di un tratto si riconoscono dalla lettera allineata che segue: una "
      "differenza resta al segno in piu', e un tratto con i segni in due posti si divide; nello stesso posto resta uno")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])
bene = (visto or {}).get("pedici") == ["SiO₂ · xH₂O", "(H₂O), m² e H2O2", "H2O e CO2"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una proposta tiene gli apici e i pedici che il .md porta, e cambia il resto")
if not bene:
    print("      " + str((visto or {}).get("pedici")))

# La punteggiatura del testo, nell'ordine: un segno perso, cambiato o in piu' apre un punto «punteggiatura», con la
# proposta dove il testo intorno non porta formule, e subito dopo una formula con quella della regola generale. Non contano gli spazi intorno a un segno, i segni dentro una formula,
# quelli al suo bordo da una parte o dall'altra dei «$», le virgolette e gli apostrofi, il markup di un collegamento, di
# un'immagine e di un commento e la barra che protegge un segno, i puntini scritti in un carattere o in tre, il punto fra
# due cifre. Accanto al markup del .md la proposta non si scrive. Il segno perso dopo una formula si vede anche quando il
# PDF ne scrive le lettere in un altro ordine, e i puntini centrati di «\cdots» non sono punteggiatura. Dove le lettere
# differiscono il punto della punteggiatura c'e', senza proposta; una proposta che cambia le lettere si scarta. Un segno
# che chiude, perso fra due blocchi, sta in fondo al primo, uno che apre in testa al secondo; una zona senza testo nel PDF
# non si confronta. La pagina del PDF e' finta, il confronto e' vero
GUIDA_PUNTEGGIATURA = r"""
import collections, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
V = verifica.Verifica
raw = Path(sys.argv[2])
class Pagina(verifica.Pagina):
    def __init__(self, testo):
        n = len(testo)
        self.originale, self.ch, self.font = list(testo), list(testo), ["F1"] * n
        self.tradotti, self.refusi_l, self.legature = set(), [], {}
        self.cx, self.cy, self.alt, self.taglia, self.w, self.h = [0.5] * n, [0.5] * n, [0.01] * n, [10.0] * n, 600, 800
        self.base, self.orx = [100.0] * n, [float(k) for k in range(n)]
        self.x0, self.x1 = [k / n for k in range(n)], [(k + 1) / n for k in range(n)]
def documento(pdf, md, proposta=None):
    # una pagina, una zona, uno o piu' blocchi del .md legati alla zona; proposta prende il posto di quella della verifica
    md = [md] if isinstance(md, str) else md
    pg = Pagina(pdf)
    f = object.__new__(V)
    f.__dict__.update(md=md, elementi=[{"tipo": "testo", "fonti": [{"p": 0, "i": 0, "s": None}]}] * len(md),
                      mappa={"pagine": [0]}, pagine_c={}, lettura_c={}, stat=collections.Counter(),
                      ignoti=collections.Counter(), indizi=[], punti=[], solo_riga=None,
                      riga=list(range(1, len(md) + 1)), raw=raw, suffisso="", righe_simboli={},
                      gruppi=[{"md": list(range(len(md))), "zone": [(0, 0, None)]}],
                      assegnati={0: ({(0, None): list(range(len(pdf)))}, [])})
    f.pagina = lambda p: pg
    f.foglie = lambda p: {(0, None): {"bbox": [0.1, 0.1, 0.9, 0.9], "tipo": "text", "padre": None, "blocco": {}}}
    if proposta:
        f.proposta = proposta
    for g in f.gruppi:
        f.gruppo_testo(g, f.assegnati)
    return f
def gira(pdf, md):
    return [[p["nota"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo")]
            for p in documento(pdf, md).punti if p["tipo"] == "punteggiatura"]
casi = {
    "perso": ("the flux is high. Then we go on", "the flux is high Then we go on"),
    "in fondo": ("this is the end.", "this is the end"),
    "cambiato": ("first part; second part", "first part, second part"),
    "parentesi": ("the term (a) is small", "the term a) is small"),
    "dopo una formula": ("it is m−2. Then T rises", "it is $m^{-2}$ Then T rises"),
    "spazi": ("the flux is high . Then we go", "the flux is high. Then we go"),
    "bordo dentro": ("the value x, then we go", "the value $x,$ then we go"),
    "bordo fuori": ("the value x, then we go", "the value $x$, then we go"),
    "dentro la formula": ("so f(x) = 1 holds", "so $f(x) = 1$ holds"),
    "virgolette": ("he said “word” and ‘it’s’ ok", "he said \"word\" and 'it's' ok"),
    "puntini": ("and so on… then", "and so on... then"),
    "collegamento": ("see the page here for more", "see the [page here](http://x.y/a.b) for more"),
    "fra cifre": ("a value of 3.5 m here", "a value of 3.5 m here"),
    "in piu'": ("the flux is high Then we go on", "the flux is high. Then we go on"),
    "barra che protegge": ("see [1] here", "see \\[1\\] here"),
    "commento": ("the flux is high", "the flux <!-- p. 3 --> is high"),
    "immagine": ("see Fig. 2 here", "see ![Fig. 2](f.png) here"),
    "collegamento automatico": ("see http://x.y/a.b for", "see <http://x.y/a.b> for"),
    "dopo una formula scritta in un altro ordine": ("it is given by ba. Then we go", "it is given by $ab$ Then we go"),
    "accanto a un collegamento": ("as said, see page here for more", "as said see [page here](http://x.y) for more"),
    "accanto a un grassetto": ("it is high. Then we go", "it is high **Then** we go"),
    "citazione": ("as shown in [3]. Then we go", "as shown in [3] Then we go"),
    "quadra persa": ("see the list [a] here", "see the list a] here"),
    "esclamativo e citazione": ("it works![3] and so", "it works![3] and so"),
    "due segni nello stesso posto": ("it is high.) Then we go", "it is high), Then we go"),
    "puntini centrati": ("the sum a + b + \u00b7 \u00b7 \u00b7 grows", "the sum $a + b + \\cdots$ grows"),
    "parentesi di una formula fuori ordine": ("Substituting and evaluating (/ uy) τµ ss =∂ ∂ , we also obtain",
                                              r"Substituting and evaluating $\tau_{s} = \mu (\partial u / \partial y)$ s , we also obtain"),
    "scambio accanto a una formula": ("it is (given by ab.) Then we go", "it is (given by $ab$). Then we go"),
    "virgola persa dopo una formula fuori ordine": ("Substituting and evaluating (/ uy) τµ ss =∂ ∂ , we also obtain",
                                                    r"Substituting and evaluating $\tau_{s} = \mu (\partial u / \partial y)$ s we also obtain"),
}
uscita = {k: gira(*v) for k, v in casi.items()}
# dove le lettere differiscono il punto delle lettere porta la proposta del tratto, e quello della punteggiatura si apre
# senza: il punto delle lettere puo' mancare, e il segno perso non deve restare senza nessuno che lo veda
lettere = {}
for nome, pdf, md in (("cifre", "values 1, 2 and 3 here", "values 1,2 and 3 here"),
                      ("frase persa", "It is high. Then we go. And so on", "It is high. And so on")):
    f = documento(pdf, md)
    lettere[nome] = [sorted(p["tipo"] for p in f.punti),
                     [p["proposta"] for p in f.punti if p["tipo"] == "punteggiatura"],
                     f.stat["punteggiatura senza proposta dove le lettere differiscono"]]
uscita["lettere"] = lettere
# una proposta che cambia le lettere ha preso il pezzo del PDF in un altro posto: si scarta
f = documento("the flux is high. Then we go on", "the flux is high Then we go on",
              proposta=lambda *a: {"prima": "high Then", "dopo": "hihg. Then", "origine": "lettura"})
uscita["proposta che cambia le lettere"] = [[p["proposta"] for p in f.punti if p["tipo"] == "punteggiatura"],
                                            f.stat["proposte di punteggiatura scartate: cambiavano le lettere"]]
# un segno che apre, perso fra due blocchi, sta in testa al secondo
f = documento("the flux is high (Then we go)", ["the flux is high", "Then we go)"])
uscita["parentesi fra due blocchi"] = [[p["blocco_md"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo")]
                                       for p in f.punti if p["tipo"] == "punteggiatura"]
# un segno che chiude, perso fra due blocchi del .md, sta in fondo al blocco prima
f = documento("the flux is high. Then we go on", ["the flux is high", "Then we go on"])
uscita["due blocchi"] = [[p["blocco_md"], p["nota"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo")]
                         for p in f.punti if p["tipo"] == "punteggiatura"]
# un gruppo con una zona senza testo nel PDF non si confronta, e i conteggi lo dicono
f3 = types.SimpleNamespace(sostituzioni={"z": 1}, stat=collections.Counter(), punti=[])
V.punteggiatura_testo(f3, {"zone": ["z"]}, {}, [], [], [])
uscita["zona senza testo"] = [f3.punti, f3.stat["gruppi senza il confronto della punteggiatura (una zona senza testo nel PDF)"]]
print(json.dumps(uscita))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PUNTEGGIATURA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
PERSO = "punteggiatura solo nel PDF: '{}'  solo nel .md: '{}'"
attesi = {
    "perso": [[PERSO.format(".", ""), "high Then we", "high. Then we"]],
    "in fondo": [[PERSO.format(".", ""), "the end", "the end."]],
    "cambiato": [[PERSO.format(";", ","), "first part, second", "first part; second"]],
    "parentesi": [[PERSO.format("(", ""), "term a) is", "term (a) is"]],
    # accanto a una formula la proposta della lettura non si scrive: il segno solo perso subito dopo la formula lo rimette
    # la regola generale, e ogni altra correzione la scrive la persona
    "dopo una formula": [[PERSO.format(".", ""), "$m^{-2}$ Then", "$m^{-2}$. Then"]],
    "spazi": [], "bordo dentro": [], "bordo fuori": [], "dentro la formula": [], "virgolette": [], "puntini": [],
    "collegamento": [], "fra cifre": [],
    "in piu'": [[PERSO.format("", "."), "is high. Then", "is high Then"]],
    "barra che protegge": [], "commento": [], "immagine": [], "collegamento automatico": [],
    # dentro una formula in linea le lettere del PDF stanno in un altro ordine, e nessun punto di lettere copre il tratto:
    # il punto perso dopo la formula si vede, e la regola generale lo rimette; accanto al markup del .md la proposta non
    # si scrive
    "dopo una formula scritta in un altro ordine": [[PERSO.format(".", ""), "$ab$ Then", "$ab$. Then"]],
    "accanto a un collegamento": [[PERSO.format(",", ""), None, None]],
    "accanto a un grassetto": [[PERSO.format(".", ""), None, None]],
    # una quadra che il PDF porta, o che e' il segno del punto, non e' markup: la proposta resta; «![3]» senza indirizzo
    # non e' un'immagine; due segni diversi nello stesso posto fanno un punto solo, con una proposta sola
    "citazione": [[PERSO.format(".", ""), "[3] Then we", "[3]. Then we"]],
    "quadra persa": [[PERSO.format("[", ""), "list a] here", "list [a] here"]],
    "esclamativo e citazione": [],
    "due segni nello stesso posto": [[PERSO.format(".", ","), "is high), Then", "is high.) Then"]],
    # i puntini centrati di «\cdots» non sono punteggiatura
    "puntini centrati": [],
    # una formula che lo strato di testo porta fuori ordine, con la parentesi aperta prima delle sue lettere e quella chiusa
    # fra le altre: gli stessi segni nella sua regione non fanno un punto; una virgola persa dopo, si'
    "parentesi di una formula fuori ordine": [],
    "virgola persa dopo una formula fuori ordine": [[PERSO.format(",", ""), None, None]],
    # i segni della prosa accanto a una formula si confrontano nell'ordine: uno scambio si vede
    "scambio accanto a una formula": [[PERSO.format(")", ")"), None, None]],
    "lettere": {"cifre": [["punteggiatura", "testo"], [None], 1], "frase persa": [["punteggiatura", "testo"], [None], 1]},
    "proposta che cambia le lettere": [[None], 1],
    "parentesi fra due blocchi": [[1, "Then we", "(Then we"]],
    "due blocchi": [[0, PERSO.format(".", ""), "is high", "is high."]],
    "zona senza testo": [[], 1],
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un segno di punteggiatura perso, cambiato o in piu' apre un punto, con la "
      "proposta dove il testo intorno non porta formule ne' markup, e subito dopo una formula con quella della regola "
      "generale; un segno al bordo di una formula conta come fuori, "
      "anche se il PDF scrive la formula in un altro ordine; non contano gli spazi intorno, i segni dentro una formula, "
      "i puntini centrati, le virgolette, il markup di un collegamento, di un'immagine, di un commento e la barra che "
      "protegge un segno, i puntini in un carattere, il punto fra due cifre; un collegamento automatico si legge; dove "
      "le lettere differiscono il punto della punteggiatura c'e', senza proposta; una proposta che cambia le lettere si "
      "scarta; un segno che chiude, perso fra due blocchi, sta in fondo al primo, uno che apre in testa al secondo; una "
      "zona senza testo nel PDF non si confronta; i segni di una formula che lo strato porta fuori ordine si contano nella "
      "sua regione, e uno perso dopo, o uno scambio della prosa accanto, si vede")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])


# La regola generale del segno dopo una formula in linea: un segno solo fra «. , ; :» perso subito dopo una formula, prima
# di una parola o in fondo al blocco, nasce con la correzione della regola, che mette il segno dopo il «$» che chiude la
# formula; il registro chiude il punto con il nome della regola, e la correzione arriva al .md anche quando il suo prima
# si ripete nella pagina. La forma si legge sulle finestre del punto, e non c'e' con il segno gia' al bordo della
# formula, con due posti o nessuno, con un segno in piu', cambiato o che non e' fra i quattro. Dove la forma c'e' e la
# pagina o il blocco non la confermano - il «$» apre una formula, il posto della differenza e' un altro, il segno della
# finestra non e' quello della differenza, il tratto va a capo - il punto resta senza proposta, e i conteggi dicono
# perche'; dove le lettere del tratto differiscono, o il punto ha gia' la proposta della lettura, la regola non si
# chiede. Una riga del registro che porta gia' un commento, un nome, un esito o il dopo di una persona la regola non la
# chiude
assert "casi = {" in GUIDA_PUNTEGGIATURA, "GUIDA_SEGNO prende la testa di GUIDA_PUNTEGGIATURA, fino a «casi = {»"
GUIDA_SEGNO = GUIDA_PUNTEGGIATURA.split("casi = {")[0] + r'''
import csv
import pdf2md
CAMPI = V.CAMPI_REGISTRO
def scrivi(righe):
    with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows([dict({k: "" for k in CAMPI}, **r) for r in righe])
def nel_file(rid):
    with open(raw / "registro.csv", encoding="utf-8-sig", newline="") as h:
        return next(r for r in csv.DictReader(h, delimiter=";") if r["id"] == rid)
def punti(f):
    return [[p["blocco_md"], p["nota"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo"),
             (p["proposta"] or {}).get("origine")] for p in f.punti if p["tipo"] == "punteggiatura"]
def conteggi(f):
    return {k: v for k, v in f.stat.items() if k.startswith("punteggiatura: ")}
casi = {
    "punto prima di una parola": ("the temperature is changed to Ts. For the exterior cases we then use it",
                                  "the temperature is changed to $T_{s}$ For the exterior cases we then use it"),
    "virgola prima di una parola": ("for a prescribed heat transfer rate qx, and we seek the distribution of it",
                                    "for a prescribed heat transfer rate $q_{x}$ and we seek the distribution of it"),
    "punto in fondo al blocco": ("the difference between T1 and T2. T2 L is what we then seek",
                                 ["the difference between $T_{1}$ and $T_{2}$", "$T_{2}$ $L$ is what we then seek"]),
    "in fondo al blocco, con uno spazio in coda": ("the difference between T1 and T2. T2 L is what we then seek",
                                                   ["the difference between $T_{1}$ and $T_{2}$ ", "$T_{2}$ $L$ is what we then seek"]),
    "due punti in fondo al blocco": ("an alternative expression for hm: \u03c1 is the density of it",
                                     ["an alternative expression for $h_{m}$", r"$\rho$ is the density of it"]),
    "fra due formule": ("the three half lengths of the solid are 2L1, 2L2, and 2L3. Then we go on",
                        "the three half lengths of the solid are $2L_{1}, 2L_{2}$ and $2L_{3}$ . Then we go on"),
    "il dollaro apre una formula": ("the value is small, Re grows with x here", "the value is small $Re$ grows with x here"),
    "il posto e' un altro": ("with y, and beta with x and gamma here", "with **y** and beta with $x$ and gamma here"),
    "un altro segno uguale": ("x, and so we go on with the value y, and more text",
                              "$x$ and so we go on with the value y, and more text"),
    "a capo": ("the temperature is changed to Ts. For the exterior cases",
               "the temperature is changed to $T_{s}$\nFor the exterior cases"),
    "il posto e' piu' avanti": ("we take the x and y, and more of it here for all",
                                "we take the $x$ and **y** and more of it here for all"),
    "in fondo al blocco, con la parola nel blocco dopo": ("the difference between T1 and T2. Then we go on with it",
                                                          ["the difference between $T_{1}$ and $T_{2}$", "Then we go on with it"]),
    "punto e virgola prima di una parola": ("the wall is kept at Ts; for the exterior it holds as well",
                                            "the wall is kept at $T_{s}$ for the exterior it holds as well"),
    "in un blocco di citazione": ("the temperature is changed to Ts. For the exterior cases we then use it",
                                  "> the temperature is changed to $T_{s}$ For the exterior cases we then use it"),
    "la proposta della lettura resta": ("alpha, and beta with x and gamma here", "alpha and beta with $x$ and gamma here"),
}
uscita = {"casi": {k: [punti(f), conteggi(f)] for k, v in casi.items() for f in [documento(*v)]}}
F = verifica.forma_segno_dopo_formula
uscita["forma"] = {
    "c'e'": F(".", "", "changed to Ts. For the exterior", "changed to $T_{s}$ For the exterior"),
    "in fondo": F(":", "", "expression for hm: \u03c1 is", "alternative expression for $h_{m}$"),
    "segno gia' al bordo": F(",", "", "which is the fin profile area, Ap, or the volume of the fin",
                             "which is the fin profile area, $A_{p},$ or the volume of the fin"),
    "due posti": F(",", "", "between T1, and T2 and then", "between $T_{1}$ and $T_{2}$ and then"),
    "nessun posto": F(",", "", "the value, and then", "the value and then"),
    "un segno in piu'": F("", ".", "it is Ts For the", "it is $T_{s}$. For the"),
    "un segno cambiato": F(";", ",", "it is Ts; for the", "it is $T_{s}$, for the"),
    "parentesi": F(")", "", "(it is 0.4 \u03a9/m) in a large", r"(it is $0.4 \mathrm{\Omega /m}$ in a large"),
    "due segni": F(".,", "", "it is Ts., for the", "it is $T_{s}$ for the"),
    "il segno non sta nella finestra": F(".", "", "changed to Ts For the", "changed to $T_{s}$ For the"),
    "un segno cambiato altrove": F(";", ",", "it is Ts; for the", "it is, $T_{s}$ for the"),
    "una lettera sola dopo il segno": F(",", "", "the value x, a new one", "the value $x$ a new one"),
    "la parola del .md e' piu' lunga": F(".", "", "it is Ts. For", "it is $T_{s}$ Formula one"),
    "a capo nel PDF fra il segno e la parola": F(".", "", "changed to Ts.\u25a1\u25a1For the exterior",
                                                 "changed to $T_{s}$ For the exterior"),
    "in fondo, con la parola che nel .md non segue": F(".", "", "between T1 and T2. Then we go", "between $T_{1}$ and $T_{2}$"),
}
# dove le lettere del tratto differiscono il punto della punteggiatura nasce senza proposta, e la regola non si chiede
f = documento("the difference between T1 and T2. Xhen we go on with it",
              ["the difference between $T_{1}$ and $T_{2}$", "Then we go on with it"])
uscita["lettere diverse"] = [punti(f), conteggi(f), f.stat["punteggiatura senza proposta dove le lettere differiscono"]]
# dalla nascita del punto al .md: il prima si ripete nel blocco, e la correzione porta il tratto intorno
f = documento("we use Ts. For the first case it holds, and it is then changed to Ts For the exterior cases",
              ["we use $T_{s}$ For the first case it holds, and it is then changed to $T_{s}$ For the exterior cases"])
for p in f.punti:
    p["id"] = V.id_punto(p)
i = f.punti[0]["id"]
scrivi([])
reg = V.registro(f)
V.correzioni(f, reg)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
blocchi = list(f.md)
pdf2md.applica_correzioni(blocchi, f.elementi, raw, "")
uscita["fino al .md"] = [len(f.punti), [reg[i]["stato"], nel_file(i)["esito"], nel_file(i)["chi"], nel_file(i)["commento"]],
                         [[c["prima"], c["dopo"], c["chi"], c["origine"], c.get("intorno")] for c in dati["correzioni"]],
                         blocchi]
# una riga che porta gia' un commento, un nome o il dopo di una persona la regola non la chiude
toccate = {}
for nome, riga, sua in (("commento", {"commento": "da riguardare con il PDF in mano"}, False),
                        ("nome", {"chi": "Persona Due"}, False),
                        ("esito", {"esito": "ok"}, False),
                        ("dopo della persona", {"prima": "$T_{s}$ For", "dopo": "$T_{s}$; For", "pagina": "1"}, True)):
    for g in raw.glob("*registro*"):
        g.unlink()
    scrivi([dict(riga, id=i)])
    if sua:
        (raw / "confronto-registro.json").write_text(json.dumps(
            {"righe": {i: {"prima": riga["prima"], "dopo": riga["dopo"], "persona": True}}}), encoding="utf-8")
    reg = V.registro(f)
    toccate[nome] = [reg[i]["stato"], nel_file(i)["esito"], nel_file(i)["chi"], nel_file(i)["dopo"]]
uscita["righe toccate"] = toccate
# in fondo al blocco il dopo e' il prima con il segno in coda: il commento dice quel segno
f = documento("an alternative expression for hm: \u03c1 is the density of it",
              ["an alternative expression for $h_{m}$", r"$\rho$ is the density of it"])
for p in f.punti:
    p["id"] = V.id_punto(p)
for g in raw.glob("*registro*"):
    g.unlink()
scrivi([])
uscita["in fondo, nel registro"] = [[r["esito"], r["chi"], "\u00ab:\u00bb" in r["commento"]] for r in V.registro(f).values()]
uscita["chi"] = V.CHI_REGOLA_SEGNO
print(json.dumps(uscita))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEGNO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
coda_errore = r.stderr.decode("utf-8", "replace").strip()[-600:]
REGOLA = {"punteggiatura: il segno dopo una formula, con la correzione della regola generale": 1}
SENZA = "punteggiatura: la forma del segno dopo una formula senza conferma ({})"
casi = visto.get("casi") or {}
attesi = {
    "punto prima di una parola": [[[0, PERSO.format(".", ""), "$T_{s}$ For", "$T_{s}$. For", "regola"]], REGOLA],
    "virgola prima di una parola": [[[0, PERSO.format(",", ""), "$q_{x}$ and", "$q_{x}$, and", "regola"]], REGOLA],
    # in fondo al blocco il prima e' la sola formula; la parola che segue il segno nel PDF sta nel blocco dopo
    "punto in fondo al blocco": [[[0, PERSO.format(".", ""), "$T_{2}$", "$T_{2}$.", "regola"]], REGOLA],
    "in fondo al blocco, con uno spazio in coda": [[[0, PERSO.format(".", ""), "$T_{2}$", "$T_{2}$.", "regola"]], REGOLA],
    "due punti in fondo al blocco": [[[0, PERSO.format(":", ""), "$h_{m}$", "$h_{m}$:", "regola"]], REGOLA],
    # la virgola dentro la prima formula non e' quella che manca: manca quella dopo il «$» che la chiude
    "fra due formule": [[[0, PERSO.format(",", ""), "$2L_{1}, 2L_{2}$ and", "$2L_{1}, 2L_{2}$, and", "regola"]], REGOLA],
    # la parola che segue il segno c'e', ma nel .md sta nel blocco dopo: il posto e' il «$» in fondo al blocco
    "in fondo al blocco, con la parola nel blocco dopo": [[[0, PERSO.format(".", ""), "$T_{2}$", "$T_{2}$.", "regola"]], REGOLA],
    "punto e virgola prima di una parola": [[[0, PERSO.format(";", ""), "$T_{s}$ for", "$T_{s}$; for", "regola"]], REGOLA],
    # il segno di citazione in testa al blocco sposta i posti: la formula si ritrova lo stesso
    "in un blocco di citazione": [[[0, PERSO.format(".", ""), "$T_{s}$ For", "$T_{s}$. For", "regola"]], REGOLA],
}
bene = r.returncode == 0 and {k: casi.get(k) for k in attesi} == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un segno solo fra «. , ; :» perso subito dopo una formula in linea nasce con la "
      "correzione della regola generale, che mette il segno dopo il «$» che chiude la formula: prima di una parola, in "
      "fondo al blocco, e fra due formule")
if not bene:
    print("      " + str({k: casi.get(k) for k in attesi}) + " " + coda_errore)
bene = visto.get("forma") == {
    "c'e'": [13, 17], "in fondo": [17, 33], "segno gia' al bordo": None, "due posti": None, "nessun posto": None,
    "un segno in piu'": None, "un segno cambiato": None, "parentesi": None, "due segni": None,
    "il segno non sta nella finestra": None, "un segno cambiato altrove": None, "una lettera sola dopo il segno": None,
    "la parola del .md e' piu' lunga": None, "a capo nel PDF fra il segno e la parola": [13, 17],
    "in fondo, con la parola che nel .md non segue": [17, 26]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la forma della regola del segno dopo una formula si legge sulle due finestre "
      "del punto, e non c'e' con il segno gia' al bordo della formula, con due posti o nessuno, con un segno in piu', "
      "cambiato, doppio o che non e' fra i quattro, con una lettera sola dopo il segno, con una parola piu' lunga nel .md; "
      "c'e' con un a capo fra il segno e la parola, e in fondo alla finestra quando la parola nel .md non segue")
if not bene:
    print("      " + str(visto.get("forma")) + " " + coda_errore)
senza = {
    "il dollaro apre una formula": "il «$» non chiude una formula in linea",
    "il posto e' un altro": "il posto della differenza non e' subito dopo la formula",
    "un altro segno uguale": "il segno della finestra non e' quello della differenza",
    "a capo": "il tratto va a capo",
    "il posto e' piu' avanti": "il posto della differenza non e' subito dopo la formula",
}
bene = all(casi.get(k) == [[[0, PERSO.format("." if k == "a capo" else ",", ""), None, None, None]], {SENZA.format(v): 1}]
           for k, v in senza.items()) \
    and visto.get("lettere diverse") == [[[0, PERSO.format(".", ""), None, None, None]], {}, 1] \
    and casi.get("la proposta della lettura resta") == [[[0, PERSO.format(",", ""), "alpha and beta", "alpha, and beta",
                                                          "lettura"]], {}]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "dove la forma c'e' e la pagina o il blocco non la confermano il punto resta "
      "senza proposta, e i conteggi dicono perche': il «$» apre una formula, il posto della differenza e' un altro, il "
      "segno della finestra non e' quello della differenza, il tratto va a capo; e dove le lettere del tratto "
      "differiscono, o il punto ha gia' la proposta della lettura, la regola non si chiede")
if not bene:
    print("      " + str({k: casi.get(k) for k in senza}) + " " + str(visto.get("lettere diverse")) + " " + coda_errore)
chi = visto.get("chi")
bene = (chi == "regola generale: segno dopo una formula"
        and visto.get("fino al .md") == [
            1,
            ["visto", "correggi", chi, "il testo del PDF porta «.» subito dopo la formula, e nella finestra del punto il posto e' uno "
                                       "solo, dopo il «$» che la chiude: regola generale sul segno dopo una formula"],
            [["$T_{s}$ For", "$T_{s}$. For", chi, "registro", "use $T_{s}$ For the"]],
            ["we use $T_{s}$. For the first case it holds, and it is then changed to $T_{s}$ For the exterior cases"]]
        and visto.get("righe toccate") == {"commento": ["aperto", "", "", "$T_{s}$. For"],
                                           "nome": ["aperto", "", "Persona Due", "$T_{s}$. For"],
                                           "esito": ["visto", "ok", "", "$T_{s}$. For"],
                                           "dopo della persona": ["aperto", "", "", "$T_{s}$; For"]}
        and visto.get("in fondo, nel registro") == [["correggi", chi, True]])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il registro chiude il punto «correggi» con il nome della regola e la prova nel "
      "commento, la correzione arriva al .md nel posto giusto anche quando il suo prima si ripete nella pagina, e una riga "
      "che porta gia' un commento, un nome, un esito o il dopo di una persona la regola non la chiude; in fondo al "
      "blocco il commento dice il segno che entra")
if not bene:
    print("      " + str(visto.get("fino al .md")) + " " + str(visto.get("righe toccate")) + " " + coda_errore)


# La regola generale dello spazio prima del segno dopo una formula in linea: una virgola o un punto che nel .md segue
# il «$» che chiude una formula dopo uno o piu' spazi, e che nel PDF segue il carattere prima senza spazio, perde gli
# spazi; il registro chiude il punto con il nome della regola e la prova nel commento, e la correzione arriva al .md nel
# posto giusto anche quando il suo prima si ripete nella pagina. La regola non tocca lo spazio che anche il PDF porta, il
# segno dentro una formula, il testo senza formula, il segno gia' attaccato alla formula, un segno che non e' virgola o
# punto, e il segno che il disegno della pagina non mette accanto al carattere prima: distante, su un'altra riga, o
# prima di lui. La pagina del PDF e' finta, il confronto e' vero
assert "casi = {" in GUIDA_SEGNO, "GUIDA_SPAZIO prende la testa di GUIDA_SEGNO, fino a «casi = {»"
GUIDA_SPAZIO = GUIDA_SEGNO.split("casi = {")[0] + r'''
def spazi(f):
    return [[p["blocco_md"], p["nota"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo"),
             (p["proposta"] or {}).get("origine")] for p in f.punti if p["tipo"] == V.SPAZIO_DOPO_FORMULA]
def conti(f):
    return {k: v for k, v in f.stat.items() if k.startswith("spazio prima del segno")}
PaginaVera = Pagina
def con_il_disegno(pdf, md, cambia):
    # la pagina finta mette i caratteri attaccati, sulla stessa riga: cambia sposta quelli del segno
    global Pagina
    class Spostata(PaginaVera):
        def __init__(self, testo):
            super().__init__(testo)
            cambia(self, testo)
    Pagina = Spostata
    try:
        return documento(pdf, md)
    finally:
        Pagina = PaginaVera
def lontano(pg, t):
    pg.x0[t.index(",")] += 3 / len(t)
def altra_riga(pg, t):
    pg.cy[t.index(",")] += 0.05
def prima_di_lui(pg, t):
    pg.x0[t.index(",") - 1] = pg.x0[t.index(",")] + 0.01
casi = {
    "virgola prima di una parola": ("the approximation cp(Tin − Tout), as discussed in Section",
                                    r"the approximation $c_p(T_{in} - T_{out})$ , as discussed in Section"),
    "punto prima di una parola": ("it is changed to Ts. Then we go on", "it is changed to $T_{s}$ . Then we go on"),
    "punto in fondo al blocco": ("it is changed to Ts.", "it is changed to $T_{s}$ ."),
    "due spazi": ("it is changed to Ts, then we go on", "it is changed to $T_{s}$  , then we go on"),
    "una formula dopo": ("the two values a, b and more", "the two values $a$ , $b$ and more"),
    "spazio vero nel PDF": ("the approximation cp(Tin − Tout) , as discussed in Section",
                            r"the approximation $c_p(T_{in} - T_{out})$ , as discussed in Section"),
    "virgola dentro la formula": ("the list a, b holds here", "the list $a , b$ holds here"),
    "virgola al bordo della formula": ("the value x, then we go", "the value $x ,$ then we go"),
    "testo senza formula": ("the flux is high, then we go", "the flux is high , then we go"),
    "segno gia' attaccato": ("it is changed to Ts, then we go on", "it is changed to $T_{s}$, then we go on"),
    "punto e virgola": ("it is changed to Ts; then we go on", "it is changed to $T_{s}$ ; then we go on"),
}
uscita = {"casi": {k: [spazi(f), conti(f)] for k, v in casi.items() for f in [documento(*v)]}}
DISEGNO = ("it is changed to Ts, then we go on", "it is changed to $T_{s}$ , then we go on")
uscita["disegno"] = {nome: [spazi(f), conti(f)] for nome, c in (("lontano", lontano), ("altra riga", altra_riga),
                                                                 ("prima di lui", prima_di_lui))
                     for f in [con_il_disegno(*DISEGNO, c)]}
# dalla nascita del punto al .md: il prima si ripete nel blocco, e solo la prima occorrenza ha il segno attaccato nel PDF
f = documento("we use Ts, for the first case it holds, and it is then changed to Ts , for the exterior cases",
              ["we use $T_{s}$ , for the first case it holds, and it is then changed to $T_{s}$ , for the exterior cases"])
for p in f.punti:
    p["id"] = V.id_punto(p)
punti_spazio = [p for p in f.punti if p["tipo"] == V.SPAZIO_DOPO_FORMULA]
i = punti_spazio[0]["id"]
for g in raw.glob("*registro*"):
    g.unlink()
scrivi([])
reg = V.registro(f)
V.correzioni(f, reg)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
blocchi = list(f.md)
pdf2md.applica_correzioni(blocchi, f.elementi, raw, "")
uscita["fino al .md"] = [len(punti_spazio), [reg[i]["stato"], nel_file(i)["esito"], nel_file(i)["chi"], nel_file(i)["commento"]],
                         [[c["prima"], c["dopo"], c["chi"], c["origine"], c.get("intorno")] for c in dati["correzioni"]],
                         blocchi]
# una riga che porta gia' un commento o un nome la regola non la chiude
toccate = {}
for nome, riga in (("commento", {"commento": "da riguardare con il PDF in mano"}), ("nome", {"chi": "Persona Due"})):
    for g in raw.glob("*registro*"):
        g.unlink()
    scrivi([dict(riga, id=i)])
    reg = V.registro(f)
    toccate[nome] = [reg[i]["stato"], nel_file(i)["esito"], nel_file(i)["chi"]]
uscita["righe toccate"] = toccate
uscita["chi"] = V.CHI_REGOLA_SPAZIO
print(json.dumps(uscita))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SPAZIO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
coda_errore = r.stderr.decode("utf-8", "replace").strip()[-600:]
TOLTO = {"spazio prima del segno dopo una formula, con la correzione della regola generale": 1}
NOTA = "spazio prima di '{}' dopo una formula: nel PDF il segno segue senza spazio"
attesi = {
    "virgola prima di una parola": [[[0, NOTA.format(","), r"$c_p(T_{in} - T_{out})$ , as",
                                      r"$c_p(T_{in} - T_{out})$, as", "regola"]], TOLTO],
    "punto prima di una parola": [[[0, NOTA.format("."), "$T_{s}$ . Then", "$T_{s}$. Then", "regola"]], TOLTO],
    "punto in fondo al blocco": [[[0, NOTA.format("."), "$T_{s}$ .", "$T_{s}$.", "regola"]], TOLTO],
    "due spazi": [[[0, NOTA.format(","), "$T_{s}$  , then", "$T_{s}$, then", "regola"]], TOLTO],
    # dopo il segno una formula: il prima finisce al segno
    "una formula dopo": [[[0, NOTA.format(","), "$a$ ,", "$a$,", "regola"]], TOLTO],
    "spazio vero nel PDF": [[], {"spazio prima del segno dopo una formula: c'e' anche nel PDF": 1}],
    "virgola dentro la formula": [[], {}],
    "virgola al bordo della formula": [[], {}],
    "testo senza formula": [[], {}],
    "segno gia' attaccato": [[], {}],
    "punto e virgola": [[], {}],
}
bene = r.returncode == 0 and visto.get("casi") == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una virgola o un punto che nel .md segue una formula in linea dopo uno spazio, e "
      "nel PDF senza spazio, nasce con la correzione della regola generale che toglie lo spazio; lo spazio che anche il "
      "PDF porta, il segno dentro o al bordo della formula, il testo senza formula, il segno gia' attaccato e il punto e "
      "virgola restano")
if not bene:
    print("      " + str(visto.get("casi")) + " " + coda_errore)
DISEGNO_NO = {"spazio prima del segno dopo una formula: senza conferma (il disegno della pagina)": 1}
bene = visto.get("disegno") == {"lontano": [[], DISEGNO_NO], "altra riga": [[], DISEGNO_NO], "prima di lui": [[], DISEGNO_NO]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "dove lo strato di testo non porta lo spazio e il disegno della pagina non mette "
      "il segno accanto al carattere prima - distante, su un'altra riga, prima di lui - la regola non toglie lo spazio, e i "
      "conteggi dicono perche'")
if not bene:
    print("      " + str(visto.get("disegno")) + " " + coda_errore)
chi = visto.get("chi")
bene = (chi == "regola generale: spazio prima del segno dopo una formula"
        and visto.get("fino al .md") == [
            1,
            ["visto", "correggi", chi, "lo strato di testo del PDF porta «,» senza spazio dopo il carattere che lo precede, e "
                                       "il disegno della pagina lo conferma: regola generale sullo spazio prima del segno "
                                       "dopo una formula"],
            [["$T_{s}$ , for", "$T_{s}$, for", chi, "registro", "use $T_{s}$ , for the"]],
            ["we use $T_{s}$, for the first case it holds, and it is then changed to $T_{s}$ , for the exterior cases"]]
        and visto.get("righe toccate") == {"commento": ["aperto", "", ""], "nome": ["aperto", "", "Persona Due"]})
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il registro chiude il punto dello spazio «correggi» con il nome della regola e la "
      "prova nel commento, la correzione arriva al .md nel posto giusto anche quando il suo prima si ripete nella pagina, "
      "e una riga che porta gia' un commento o un nome la regola non la chiude")
if not bene:
    print("      " + str(visto.get("fino al .md")) + " " + str(visto.get("righe toccate")) + " " + coda_errore)


# La regola fissa dello spazio prima di una virgola o di un punto: fuori dalle formule, dal codice e dagli indirizzi la
# virgola e il punto si attaccano al carattere che li precede, anche dove il PDF porta lo spazio. Per ogni posto nasce un
# punto con la correzione della regola, che la verifica apre a ogni giro, anche per un blocco solo (solo_blocchi, la
# prova con gli errori inseriti); il registro lo chiude «correggi» con il nome della regola fissa, e la correzione arriva
# al .md nel posto giusto anche quando il suo prima si ripete. La regola lascia il posto alla proposta di un altro punto
# sugli stessi caratteri - quella della regola generale dopo una formula, dove il PDF la conferma, o quella della lettura -
# e non toglie ne' copre un punto della punteggiatura: un segno perso o cambiato nello stesso blocco si vede lo stesso.
# Non guarda i blocchi di formula o di codice; in una tabella lavora nelle celle. Una riga del registro che porta gia' un
# commento, un nome o un esito della persona la regola non la chiude. La pagina del PDF e' finta, il confronto e' vero
assert "casi = {" in GUIDA_SEGNO, "GUIDA_FISSA prende la testa di GUIDA_SEGNO, fino a «casi = {»"
GUIDA_FISSA = GUIDA_SEGNO.split("casi = {")[0] + r'''
def fisso(pdf, md, tipi=None, gira=True):
    # come documento(), ma il controllo lo fa esegui, sui soli blocchi del .md, come nella prova con gli errori inseriti
    md = [md] if isinstance(md, str) else md
    pg = Pagina(pdf)
    f = object.__new__(V)
    f.__dict__.update(md=md, elementi=[{"tipo": t, "fonti": [{"p": 0, "i": 0, "s": None}]} for t in (tipi or ["testo"] * len(md))],
                      mappa={"pagine": [0]}, pagine_c={}, lettura_c={}, stat=collections.Counter(),
                      ignoti=collections.Counter(), indizi=[], punti=[], solo_riga=None,
                      riga=list(range(1, len(md) + 1)), raw=raw, suffisso="", righe_simboli={},
                      gruppi=[{"md": list(range(len(md))), "zone": [(0, 0, None)]}],
                      assegnati={0: ({(0, None): list(range(len(pdf)))}, [])}, pronto=True, foglie_pg={}, usate={},
                      confrontabili=set())
    f.pagina = lambda p: pg
    f.foglie = lambda p: {(0, None): {"bbox": [0.1, 0.1, 0.9, 0.9], "tipo": "text", "padre": None, "blocco": {}}}
    if gira:
        f.esegui(solo_blocchi=set(range(len(md))))
    return f
def fissi(f):
    return [[p["blocco_md"], p["pagina"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo"),
             (p["proposta"] or {}).get("origine"), p.get("posto_md")] for p in f.punti if p["tipo"] == V.SPAZIO_PRIMA_DEL_SEGNO]
def altri(f):
    return sorted([p["tipo"], (p["proposta"] or {}).get("prima")] for p in f.punti if p["tipo"] != V.SPAZIO_PRIMA_DEL_SEGNO)
def conti(f):
    return {k: v for k, v in f.stat.items() if "virgola o del punto" in k}
casi = {
    "spazio anche nel PDF": ("the flux is high , then we go", "the flux is high , then we go"),
    "spazio solo nel .md": ("the flux is high, then we go", "the flux is high , then we go"),
    "punto in fondo al blocco": ("so it ends here.", "so it ends here ."),
    "piu' spazi e non separabili": ("the flux is high, then we go", "the flux is high \u00a0\u202f, then we go"),
    "dopo una formula, spazio anche nel PDF": ("it is changed to Ts , then we go on", "it is changed to $T_{s}$ , then we go on"),
    "dopo una formula, senza spazio nel PDF": ("it is changed to Ts, then we go on", "it is changed to $T_{s}$ , then we go on"),
    "dentro la formula": ("the list a, b holds here", "the list $a , b$ holds here"),
    "proposta della lettura sullo stesso tratto": ("the flux is high; then we go", "the flux is high , then we go"),
    "segno perso nello stesso blocco": ("the flux, as said, is high.", "the flux , as said is high ."),
    "decimale ed estensione": ("it is .5 and the file .md here", "it is .5 and the file .md here"),
}
uscita = {"casi": {k: [fissi(f), altri(f), conti(f)] for k, v in casi.items() for f in [fisso(*v)]}}
uscita["codice"] = [fissi(fisso("x = a , b", "x = a , b", ["codice"])), fissi(fisso("x = a , b", "x = a , b", ["formula"], gira=False))]
f = fisso("x = a , b", "x = a , b", ["formula"], gira=False)
f.spazi_prima_del_segno(f.gruppi[0])
uscita["codice"].append(fissi(f))
TAB = "| a | b |\n|---|---|\n| x , y | , |\n| 3 ,5 | z . |"
f = fisso("a b x , y , 3 ,5 z .", TAB, ["tabella"], gira=False)
f.spazi_prima_del_segno(f.gruppi[0])
uscita["tabella"] = fissi(f)
# dalla nascita del punto al .md: il prima si ripete nel blocco, e il posto dice quale occorrenza
TESTO = "we use it , for the first case it holds, and it is then changed to it , for the other cases"
f = fisso(TESTO, TESTO)
for p in f.punti:
    p["id"] = V.id_punto(p)
nati = [p for p in f.punti if p["tipo"] == V.SPAZIO_PRIMA_DEL_SEGNO]
for g in raw.glob("*registro*"):
    g.unlink()
for g in raw.glob("correzioni*"):
    g.unlink()
scrivi([])
reg = V.registro(f)
V.correzioni(f, reg)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
blocchi = list(f.md)
pdf2md.applica_correzioni(blocchi, f.elementi, raw, "")
uscita["fino al .md"] = [len(nati), [[reg[p["id"]]["stato"], nel_file(p["id"])["esito"], nel_file(p["id"])["chi"],
                                      nel_file(p["id"])["commento"]] for p in nati],
                         sorted([c["prima"], c["dopo"], c["chi"], c["origine"], bool(c.get("intorno"))] for c in dati["correzioni"]),
                         blocchi, verifica.chiuso_da_regola(V.CHI_REGOLA_SPAZIO_SEGNO)]
i = nati[0]["id"]
toccate = {}
for nome, riga in (("commento", {"commento": "lo spazio qui lo voglio"}), ("nome", {"chi": "Persona Due"}),
                   ("esito", {"esito": "ok", "chi": "Persona Due"})):
    for g in raw.glob("*registro*"):
        g.unlink()
    scrivi([dict(riga, id=i)])
    reg = V.registro(f)
    toccate[nome] = [reg[i]["stato"], nel_file(i)["esito"], nel_file(i)["chi"]]
uscita["righe toccate"] = toccate
uscita["chi"] = V.CHI_REGOLA_SPAZIO_SEGNO
print(json.dumps(uscita))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FISSA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
coda_errore = r.stderr.decode("utf-8", "replace").strip()[-600:]
casi = visto.get("casi") or {}
FISSA = {"spazio prima della virgola o del punto, con la correzione della regola fissa": 1}
LASCIA = {"spazio prima della virgola o del punto: resta alla proposta di un altro punto sullo stesso tratto": 1}
bene = (r.returncode == 0
        and casi.get("spazio anche nel PDF") == [[[0, 1, "high , then", "high, then", "regola", [12, 23]]], [], FISSA]
        and casi.get("spazio solo nel .md") == casi.get("spazio anche nel PDF")
        and casi.get("punto in fondo al blocco") == [[[0, 1, "here .", "here.", "regola", [11, 17]]], [], FISSA]
        and casi.get("piu' spazi e non separabili") == [[[0, 1, "high \u00a0\u202f, then", "high, then", "regola", [12, 25]]],
                                                        [], FISSA])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "uno spazio prima di una virgola o di un punto, anche piu' spazi e quelli che non "
      "si separano, nasce con la correzione della regola fissa che lo toglie, anche dove il PDF porta lo spazio, e la "
      "verifica lo apre anche sul blocco solo")
if not bene:
    print("      " + str({k: casi.get(k) for k in list(casi)[:4]}) + " " + coda_errore)
bene = (casi.get("dopo una formula, spazio anche nel PDF") == [
            [[0, 1, "$T_{s}$ , then", "$T_{s}$, then", "regola", [17, 31]]], [],
            dict(FISSA)]
        and casi.get("dopo una formula, senza spazio nel PDF") == [
            [], [["spazio prima del segno", "$T_{s}$ , then"]], LASCIA]
        and casi.get("dentro la formula") == [[], [], {}])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "dopo una formula lo spazio lo toglie la regola generale dove il PDF lo conferma, e "
      "la regola fissa resta alla sua proposta, una correzione sola; dove il PDF porta lo spazio lo toglie la regola "
      "fissa; dentro la formula lo spazio resta")
if not bene:
    print("      " + str({k: casi.get(k) for k in ("dopo una formula, spazio anche nel PDF", "dopo una formula, senza spazio nel PDF",
                                                   "dentro la formula")}) + " " + coda_errore)
bene = (casi.get("proposta della lettura sullo stesso tratto") == [[], [["punteggiatura", "high , then"]], LASCIA]
        and casi.get("segno perso nello stesso blocco") == [
            [[0, 1, "flux , as", "flux, as", "regola", [4, 13]]],
            [["punteggiatura", "said is high"]], dict(FISSA, **LASCIA)])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la regola fissa non copre un errore di punteggiatura: un segno cambiato o perso "
      "nello stesso blocco apre il suo punto, con la sua proposta; la regola toglie lo spazio dove il suo prima non tocca "
      "quella proposta, e dove la tocca le resta")
if not bene:
    print("      " + str({k: casi.get(k) for k in ("proposta della lettura sullo stesso tratto", "segno perso nello stesso blocco")})
          + " " + coda_errore)
bene = (casi.get("decimale ed estensione") == [[], [], {}] and visto.get("codice") == [[], [], []]
        and visto.get("tabella") == [[0, 1, "x , y", "x, y", "regola", [22, 27]], [0, 1, "z .", "z.", "regola", [43, 46]]])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il punto che apre un numero o un'estensione resta, i blocchi di codice e di formula "
      "non si guardano, e in una tabella la regola lavora nelle celle, non attacca il segno alla barra e non tocca un "
      "numero")
if not bene:
    print("      " + str([casi.get("decimale ed estensione"), visto.get("codice"), visto.get("tabella")]) + " " + coda_errore)
chi = visto.get("chi")
COMMENTO = "regola fissa: «,» si attacca al carattere che lo precede, anche dove il PDF porta lo spazio"
bene = (chi == "regola fissa: spazio prima di una virgola o di un punto"
        and visto.get("fino al .md") == [
            2, [["visto", "correggi", chi, COMMENTO]] * 2,
            [["it , for", "it, for", chi, "registro", True]] * 2,
            ["we use it, for the first case it holds, and it is then changed to it, for the other cases"], True]
        and visto.get("righe toccate") == {"commento": ["aperto", "", ""], "nome": ["aperto", "", "Persona Due"],
                                           "esito": ["visto", "ok", "Persona Due"]})
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il registro chiude il punto «correggi» con il nome della regola fissa, che conta "
      "fra le chiusure di una regola, la correzione arriva al .md nel posto giusto anche quando il suo prima si ripete, "
      "e una riga che porta gia' un commento, un nome o un esito della persona la regola non la chiude")
if not bene:
    print("      " + str(visto.get("fino al .md")) + " " + str(visto.get("righe toccate")) + " " + coda_errore)

# Una zona senza testo nel PDF prende nel confronto la lettura di MinerU, e le sue lettere hanno il posto del primo
# carattere della zona, o il primo della pagina: non sono caratteri del PDF. Una lettera diversa in quella zona apre il
# punto «testo» senza proposta: in una pagina senza testo, una copertina fatta d'immagine, la verifica non cade cercando
# un carattere che non c'e'; in una pagina con testo altrove la proposta non prende il testo di un altro posto. Una zona
# con testo, nello stesso gruppo, ha la sua proposta come sempre
assert "casi = {" in GUIDA_PUNTEGGIATURA, "GUIDA_SENZA_TESTO prende la testa di GUIDA_PUNTEGGIATURA, fino a «casi = {»"
GUIDA_SENZA_TESTO = GUIDA_PUNTEGGIATURA.split("def documento(")[0] + r'''
def documento(pdf, zone, md):
    # zone: per ogni zona i caratteri della pagina che le appartengono e la lettura di MinerU; un blocco per zona
    pg = Pagina(pdf)
    f = object.__new__(V)
    f.__dict__.update(md=md, elementi=[{"tipo": "testo", "fonti": [{"p": 0, "i": i, "s": None}]} for i in range(len(md))],
                      mappa={"pagine": [0]}, pagine_c={}, lettura_c={}, stat=collections.Counter(),
                      ignoti=collections.Counter(), indizi=[], punti=[], solo_riga=None,
                      riga=list(range(1, len(md) + 1)), raw=raw, suffisso="", righe_simboli={},
                      gruppi=[{"md": list(range(len(md))), "zone": [(0, i, None) for i in range(len(zone))]}],
                      assegnati={0: ({(i, None): idx for i, (idx, _) in enumerate(zone)}, [])})
    f.pagina = lambda p: pg
    f.foglie = lambda p: {(i, None): {"bbox": [0.1, 0.1, 0.9, 0.9], "tipo": "text", "padre": None,
                                      "blocco": {"type": "text", "content": letto}} for i, (_, letto) in enumerate(zone)}
    for g in f.gruppi:
        f.gruppo_testo(g, f.assegnati)
    return f
def gira(*a):
    try:
        f = documento(*a)
    except Exception as e:
        return ["cade", type(e).__name__]
    return [[p["tipo"], p["proposta"] and [p["proposta"]["prima"], p["proposta"]["dopo"]]] for p in f.punti]
TITOLO = "Fundamentals of Heat and Mass Transfer"
SBAGLIATO = "Fundamentals of Heat and Mbss Transfer"
COPYRIGHT = "Copyright by the publisher"
uscita = {
    "pagina senza testo": gira("", [([], TITOLO)], [SBAGLIATO]),
    "testo altrove": gira(COPYRIGHT, [([], TITOLO)], [SBAGLIATO]),
    "zona con testo accanto": gira("the flux is high here", [(list(range(21)), ""), ([], TITOLO)],
                                   ["the flux is hihg here", SBAGLIATO]),
}
print(json.dumps(uscita))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SENZA_TESTO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
SOLO_IMMAGINE = ["letto solo dall'immagine", None]
bene = r.returncode == 0 and visto == {
    "pagina senza testo": [SOLO_IMMAGINE, ["testo", None]],
    "testo altrove": [SOLO_IMMAGINE, ["testo", None]],
    "zona con testo accanto": [SOLO_IMMAGINE, ["testo", ["is hihg here", "is high here"]], ["testo", ["hihg here", "high here"]],
                               ["testo", None]]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una lettera diversa in una zona senza testo nel PDF apre il punto senza "
      "proposta: in una pagina senza testo la verifica non cade, in una pagina con testo altrove la proposta non prende "
      "il testo di un altro posto; la zona con testo accanto ha la sua proposta")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])


# Il numero dell'equazione si riconosce in un modo solo: «\tag» o «\tag*», fra graffe anche con una graffa dentro, o di
# un carattere solo; mai un altro comando. Chi mostra lo vuole staccato e fra parentesi se e' semplice - anche un elenco
# di lettere, «8.77a,b», e con una lettera davanti, «A.1» -, senza parentesi il segno di risultato e il numero scritto
# rotto; chi cerca lo vuole tolto; chi confronta lo vuole come testo. E i numeri delle formule per la serie si leggono
# con lo stesso riconoscitore
GUIDA_NUMERO = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica as V
casi = ["$$ E = mc^2 \\tag{2} $$", "$a = b \\tag*{3.1}$", "$a=b \\tag{A_{1}}$", "$$ a = b \\tag 2 $$",
        "$$ a = b \\tagged x $$", "$$ a=b \\tag $$", "$$ x \\tag{8.77a,b} $$", "$$ x \\tag{\u25c0} $$", "$$ x \\tag{A.1} $$",
        "$$ x \\tag{\\triangle} $$", "the tag (2) here", "$$ x \\tag{\\text{3a}} $$"]
lv = lambda t: V.latex_visibile(t.replace("$", ""))
serie = "$$a \\tag{1}$$ $$b \\tag*{2}$$ $$c \\tag 3$$ $$d \\tag{4a}$$ $$e \\tag{A.1}$$ $$f \\tag{\u25c0}$$ $$g \\tag{5.2}$$"
print(json.dumps({"tolto": [lv(V.senza_numero(c)) for c in casi],
                  "mostrato": [V.visibile_con_il_numero(c, lv) for c in casi],
                  "come testo": [lv(V.numero_staccato(c)) for c in casi],
                  "serie": V.numeri_delle_formule(serie)}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NUMERO, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
attesi = {
    # «A_{1}» non e' un numero semplice: si mostra com'e', senza parentesi. Il testo senza formule passa qui
    # da latex_visibile, che ne toglie gli spazi: conta che nessun numero vi si inventi
    "tolto": ["E=mc2", "a=b", "a=b", "a=b", "a=bx", "a=b", "x", "x", "x", "x", "thetag(2)here", "x"],
    "mostrato": ["E=mc2 (2)", "a=b 3.1", "a=b A1", "a=b (2)", "a=bx", "a=b", "x (8.77a,b)", "x \u25c0", "x (A.1)", "x \u25b3",
                 "thetag(2)here", "x (3a)"],
    "come testo": ["E=mc2(2)", "a=b3.1", "a=bA1", "a=b(2)", "a=bx", "a=b", "x(8.77a,b)", "x\u25c0", "x(A.1)", "x\u25b3",
                   "thetag(2)here", "x(3a)"],
    # la serie delle formule prende ogni numero che il riconoscitore riconosce, senza la lettera, e non quelli che
    # non sono di sole cifre e punti
    "serie": ["1", "2", "3", "4", "5.2"],
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il numero dell'equazione si riconosce in un modo solo, anche con una graffa "
      "dentro o senza graffe e mai da un altro comando; chi mostra lo ha staccato, fra parentesi se e' semplice, chi "
      "cerca senza, chi confronta come testo")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# La barra di valutazione: MinerU apre con un «\left|» il gruppo chiuso dalla barra con i limiti, e sulla pagina quella
# barra a sinistra non c'e'. pdf2md.py la scrive «\left.»; un valore assoluto, il suo quadrato, un valore assoluto o una
# norma con un indice semplice restano. L'avviso lo dice una volta per formula, e una correzione confermata quando il
# .md aveva ancora la barra si applica al .md rigenerato
GUIDA_BARRE = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
casi = [
    r"\left| \frac {d}{d x} \left[ \int_{0}^{\delta} (u_{\infty} - u) u d y \right] = v \frac {\partial u}{\partial y} \right|_{y = 0}",
    r"\left| \int_{0}^{\delta} u d y + \left. u v \right|_{0}^{\delta} = v \frac {\partial u}{\partial y} \right|_{0}^{\delta}",
    r"\left| - k \frac {\partial T}{\partial x} \right|_{x = L} = h [ T (L, t) - T_{\infty} ]",
    r"\left| \frac {d f}{d \eta} \right|_{\eta = 0} = 0 \quad \text {and} \quad \left. \frac {d f}{d \eta} \right|_{\eta \rightarrow \infty} = 1",
    r"\left\vert \frac{dT}{dx} \right\vert^{L}_{x=0}",
    r"\left| q_{t} = h \left[ N A_{f} \right] \theta_{b} \right.",
    r"\left| x - y \right| < 1",
    r"\left| x \right|^{2} + y",
    r"a \left( b \right)_{i} + \left| c \right|",
    r"\left| x \right|_{p} + 1",
    r"\left| u \right|_{H^{1}(\Omega)}",
    r"\left| \frac{dT}{dx} \right|^{\delta_{1}}_{0}",
    r"\left| \frac {\partial T}{\partial x} \right|_{m - 1 / 2, n} \approx 0",
    r"\left| x \right|_{p}^{2} + 1",
    r"\left| u \right|_{m, p}",
    r"\left| u \right|_{1}^{2} \leq C",
    r"\left| \frac{d f}{d \eta} \right|_{\eta \rightarrow \infty} = 1",
    r"\left| a \right)_{x = 0}",
    r"\left\lvert \frac{dT}{dx} \right\rvert_{x = 0}",
    r"\left| u = 0 \right|",
    r"\left| \{ x : f(x) = 0 \} \right|_{1}",
    r"\left| \sum_{i = 1}^{n} a_{i} \right|_{p}^{2}",
    r"\left| f (x = 0) \right|_{1}^{2}",
    r"\left| \left[ a = b \right] \right|_{0}^{1}",
    r"\left| a = b \right|^{\delta}",
    r"\left| \left. g \right) (x = 0) \right|_{1}",
    r"\left| \lbrace x : f(x) = 0 \rbrace \right|_{1}",
    r"\left| \langle u, v = w \rangle \right|_{0}^{1}",
    r"\left| \left( a \right. = b \right|_{0}^{1}",
    r"\left| \left\{ a \right. \quad b = c \right|_{0}^{1}",
    r"\left| a ) ( b = c \right|_{0}^{1}",
    r"\left| a = b \right|_{1}",
    r"\left| a = b ) ( c \right|_{0}^{1}",
    r"\left| a = b ( c \right|_{0}^{1}",
    r"\left| a \text{ for } x = 0 \right|_{1}",
    r"\left| \lceil a = b \rceil \right|_{1}",
    r"\left| \lbrack a = b \rbrack \right|_{1}",
    r"\left| \lVert a = b \rVert \right|_{1}",
    r"\left| a \quad \textnormal{for} \quad x = 0 \right|_{1}",
    r"\left| a \hbox{for} x = 0 \right|_{1}",
    r"\left| a {\rm for} x = 0 \right|_{1}",
    r"\left| \Vert a = b \Vert \right|_{1}",
    r"\left| \| a = b \| \right|_{1}",
    r"\left| | a = b | \right|_{1}",
    r"\left| a ( b ] = c \right|_{0}^{1}",
    r"\left| \begin{array}{l} x = 1 \\ y = 2 \end{array} \right|_{0}^{1}",
    r"\left| a \mathit{for} x = 0 \right|_{1}",
    r"\left| \operatorname{for} x = 0 \right|_{1}",
    r"\left| a \fbox{for} x = 0 \right|_{1}",
    r"\left| a \intertext{for} x = 0 \right|_{1}",
    r"\left| a \mbox{for} x = 0 \right|_{1}",
    r"\left| a \mathrm{for} x = 0 \right|_{1}",
    r"\left| a {\it for} x = 0 \right|_{1}",
    r"\left| a {\bf for} x = 0 \right|_{1}",
    r"\left| a {\sf for} x = 0 \right|_{1}",
    r"\left| a {\tt for} x = 0 \right|_{1}",
    r"\left| a \mid b = c \right|_{1}",
    r"\left| \vert a = b \vert \right|_{1}",
    r"\left| \lvert a = b \rvert \right|_{1}",
    r"\left| \lfloor a = b \rfloor \right|_{1}",
    r"\left| \frac {T (0 , 0 , 3 \min) - T_{\infty}}{T_{i} - T_{\infty}} = \frac {T (0 , 3 \min) - T_{\infty}}{T_{i} - T_{\infty}} \right|_{\substack {\text {Plane}\\\text {wall}}} \cdot \left. \frac {T (0 , 3 \min) - T_{\infty}}{T_{i} - T_{\infty}} \right|_{\substack {\text {Infinite}\\\text {cylinder}}}\right|",
    r"\left| a = b\right|_{x = 0}\cdot c\Bigg|_{y = 1}\right|",
    r"\left| a \right|_{p} + b \right|",
    r"c + \left| a = b \right|_{x = 0} \right|",
    r"\left| a = b \right|_{x = 0} \right|_{y}",    r"$\left| a = b \right|_{x = 0} \right|$ with",
    r"\left. a = b \right|_{x = 0} \right|",
    r"\left| a = b \right|_{x = 0} \right\vert",
    r"\left| a = b \right|_{x = 0} \right\rvert",
    r"\left| a = b \right|_{x = 0} \right)",
    r"\left. a \right|_{p} \right|",
]
pdf2md.avvisi.clear()
pulita = pdf2md.pulisci_latex(r"\left| - k \frac{\partial T}{\partial x} \right| _ {x = L} = h")
avvisi = list(pdf2md.avvisi)
pdf2md.avvisi.clear()
in_fondo = pdf2md.pulisci_latex(r"\left| a = b \right|_{x = 0} \cdot c \right|")
avvisi_in_fondo = list(pdf2md.avvisi)
# una correzione confermata quando il .md portava ancora il «\left|»: il .md rigenerato porta «\left.», e la
# correzione vi si applica lo stesso
import tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as t:
    raw = Path(t)
    vecchio = r"$\left| - k \frac{\partial T}{\partial x} \right|_{x = L} = h$"
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "C1", "pagina": 1, "prima": vecchio,
        "dopo": vecchio.replace("= h$", "= h_{c}$"), "chi": "Bea Rossi"}]}), encoding="utf-8")
    blocchi = ["the flux " + pdf2md.pulisci_latex(vecchio.strip("$")).join("$$") + " at the wall"]
    pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], raw, "")
    esito = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    # un prima che compare due volte, con il tratto intorno scritto quando il .md portava la barra
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "C2", "pagina": 1, "prima": "q", "dopo": "q_{c}",
        "intorno": "q and $\\left| T \\right|_{x=0}$", "chi": "Bea Rossi"}]}), encoding="utf-8")
    blocchi2 = ["q and $\\left. T \\right|_{x=0}$ with q here"]
    pdf2md.applica_correzioni(blocchi2, [{"fonti": [{"p": 0}]}], raw, "")
    esito2 = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    # il ramo di senza_barre: le barre attorno a una formula in linea che il PDF non ha
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "C3", "pagina": 1,
        "prima": "area $\\left|A_{1}\\right|$ of", "dopo": "area $A_{2}$ of", "chi": "Bea Rossi"}]}), encoding="utf-8")
    blocchi3 = ["the area $A_{1}$ of fin"]
    pdf2md.applica_correzioni(blocchi3, [{"fonti": [{"p": 0}]}], raw, "")
    esito3 = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    # un prima che si ritrova, con un tratto intorno che non c'e' piu': il prima e il dopo restano quelli confermati, e
    # la correzione non tocca un'altra formula
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "C4", "pagina": 1,
        "prima": "$\\left|A\\right|$", "dopo": "$\\left|A_{1}\\right|$", "intorno": "The $\\left|A\\right|$ and",
        "chi": "Bea Rossi"}]}), encoding="utf-8")
    blocchi4 = ["the $\\left|A\\right|$ and $A$ here"]
    pdf2md.applica_correzioni(blocchi4, [{"fonti": [{"p": 0}]}], raw, "")
    esito4 = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    # un prima che nessuna pulizia cambia e che non si trova: la correzione torna alla persona, anche se il suo dopo,
    # ripulito, starebbe nel blocco
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "C5", "pagina": 1, "prima": "area $A$ off",
        "dopo": "area $\\left|A\\right|$ of", "chi": "Bea Rossi"}]}), encoding="utf-8")
    blocchi5 = ["the area $A$ of fin"]
    pdf2md.applica_correzioni(blocchi5, [{"fonti": [{"p": 0}]}], raw, "")
    e5 = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    esito5 = [blocchi5[0], e5["applicate"], [x["id"] for x in e5["non_applicate"]]]
print(json.dumps({"barre": [pdf2md.barre_di_valutazione(c) for c in casi], "pulita": pulita, "avvisi": avvisi,
                  "in fondo": [in_fondo, avvisi_in_fondo],
                  "corretto": blocchi[0], "applicate": esito["applicate"],
                  "intorno": [blocchi2[0], esito2["applicate"]], "senza_barre": [blocchi3[0], esito3["applicate"]],
                  "prima trovato": [blocchi4[0], esito4["applicate"]], "prima uguale": esito5}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BARRE, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
B = chr(92)
attesi = {
    "barre": [
        [B + r"left. \frac {d}{d x} \left[ \int_{0}^{\delta} (u_{\infty} - u) u d y \right] = v \frac {\partial u}{\partial y} \right|_{y = 0}", 1],
        # i due estremi non dicono dove si valuta, ma le barre racchiudono un'uguaglianza: non e' una norma
        [B + r"left. \int_{0}^{\delta} u d y + \left. u v \right|_{0}^{\delta} = v \frac {\partial u}{\partial y} \right|_{0}^{\delta}", 1],
        [B + r"left. - k \frac {\partial T}{\partial x} \right|_{x = L} = h [ T (L, t) - T_{\infty} ]", 1],
        [B + r"left. \frac {d f}{d \eta} \right|_{\eta = 0} = 0 \quad \text {and} \quad \left. \frac {d f}{d \eta} \right|_{\eta \rightarrow \infty} = 1", 1],
        [B + r"left. \frac{dT}{dx} \right\vert^{L}_{x=0}", 1],
        [B + r"left| q_{t} = h \left[ N A_{f} \right] \theta_{b} \right.", 0],
        [B + r"left| x - y \right| < 1", 0],
        [B + r"left| x \right|^{2} + y", 0],
        [r"a \left( b \right)_{i} + \left| c \right|", 0],
        [B + r"left| x \right|_{p} + 1", 0],
        [B + r"left| u \right|_{H^{1}(\Omega)}", 0],
        [B + r"left| \frac{dT}{dx} \right|^{\delta_{1}}_{0}", 0],
        # un punto della griglia non si distingue dagli indici di una norma: resta
        [B + r"left| \frac {\partial T}{\partial x} \right|_{m - 1 / 2, n} \approx 0", 0],
        [B + r"left| x \right|_{p}^{2} + 1", 0],
        [B + r"left| u \right|_{m, p}", 0],
        [B + r"left| u \right|_{1}^{2} \leq C", 0],
        # la freccia nel pedice dice dove si valuta; una barra chiusa da una parentesi non e' una valutazione
        [B + r"left. \frac{d f}{d \eta} \right|_{\eta \rightarrow \infty} = 1", 1],
        [B + r"left| a \right)_{x = 0}", 0],
        [B + r"left. \frac{dT}{dx} \right\rvert_{x = 0}", 1],
        # un'uguaglianza fra le barre: senza limiti le barre restano a questa regola; un «=» dentro un insieme, un
        # pedice, una parentesi o un gruppo fra «left» e «right» non e' un'uguaglianza fra le barre; con un limite solo, si'
        [B + r"left| u = 0 \right|", 0],
        [B + r"left| \{ x : f(x) = 0 \} \right|_{1}", 0],
        [B + r"left| \sum_{i = 1}^{n} a_{i} \right|_{p}^{2}", 0],
        [B + r"left| f (x = 0) \right|_{1}^{2}", 0],
        [B + r"left| \left[ a = b \right] \right|_{0}^{1}", 0],
        [B + r"left. a = b \right|^{\delta}", 1],
        # un gruppo fra «left» e «right» e' un livello solo, con qualunque delimitatore, anche uno che non si vede; una
        # graffa o una parentesi ad angolo scritta come comando apre un gruppo; un gruppo che si chiude senza essersi
        # aperto lascia la barra
        [B + r"left| \left. g \right) (x = 0) \right|_{1}", 0],
        [B + r"left| \lbrace x : f(x) = 0 \rbrace \right|_{1}", 0],
        [B + r"left| \langle u, v = w \rangle \right|_{0}^{1}", 0],
        [B + r"left. \left( a \right. = b \right|_{0}^{1}", 1],
        [B + r"left. \left\{ a \right. \quad b = c \right|_{0}^{1}", 1],
        [B + r"left| a ) ( b = c \right|_{0}^{1}", 0],
        # il solo pedice attorno a un'uguaglianza basta; un gruppo che non torna, prima o dopo il «=», lascia la barra,
        # e cosi' una parola scritta fra le barre, e un «=» dentro un gruppo scritto con un comando
        [B + r"left. a = b \right|_{1}", 1],
        [B + r"left| a = b ) ( c \right|_{0}^{1}", 0],
        [B + r"left| a = b ( c \right|_{0}^{1}", 0],
        [B + r"left| a \text{ for } x = 0 \right|_{1}", 0],
        [B + r"left| \lceil a = b \rceil \right|_{1}", 0],
        [B + r"left| \lbrack a = b \rbrack \right|_{1}", 0],
        [B + r"left| \lVert a = b \rVert \right|_{1}", 0],
        # dove la regola non legge la formula per intero la barra resta: una parola scritta con un comando qualunque,
        # anche dentro un gruppo; una barra sciolta fra le due; una parentesi chiusa da un'altra; un ambiente
        [B + r"left| a \quad \textnormal{for} \quad x = 0 \right|_{1}", 0],
        [B + r"left| a \hbox{for} x = 0 \right|_{1}", 0],
        [B + r"left| a {\rm for} x = 0 \right|_{1}", 0],
        [B + r"left| \Vert a = b \Vert \right|_{1}", 0],
        [B + r"left| \| a = b \| \right|_{1}", 0],
        [B + r"left| | a = b | \right|_{1}", 0],
        [B + r"left| a ( b ] = c \right|_{0}^{1}", 0],
        [B + r"left| \begin{array}{l} x = 1 \\ y = 2 \end{array} \right|_{0}^{1}", 0],
        # ogni voce delle tabelle di uguale_in_superficie ha il suo caso: tolta la voce, la barra cambierebbe
        [B + r"left| a \mathit{for} x = 0 \right|_{1}", 0],
        [B + r"left| \operatorname{for} x = 0 \right|_{1}", 0],
        [B + r"left| a \fbox{for} x = 0 \right|_{1}", 0],
        [B + r"left| a \intertext{for} x = 0 \right|_{1}", 0],
        [B + r"left| a \mbox{for} x = 0 \right|_{1}", 0],
        [B + r"left| a \mathrm{for} x = 0 \right|_{1}", 0],
        [B + r"left| a {\it for} x = 0 \right|_{1}", 0],
        [B + r"left| a {\bf for} x = 0 \right|_{1}", 0],
        [B + r"left| a {\sf for} x = 0 \right|_{1}", 0],
        [B + r"left| a {\tt for} x = 0 \right|_{1}", 0],
        [B + r"left| a \mid b = c \right|_{1}", 0],
        [B + r"left| \vert a = b \vert \right|_{1}", 0],
        [B + r"left| \lvert a = b \rvert \right|_{1}", 0],
        [B + r"left| \lfloor a = b \rfloor \right|_{1}", 0],
        # la barra in fondo con cui MinerU chiude la sua barra d'apertura se ne va con lei: i due casi veri del libro;
        # resta dove la barra d'apertura resta, dove quella cambiata non apre la formula, e dove porta un limite
        [r"\left. \frac {T (0 , 0 , 3 \min) - T_{\infty}}{T_{i} - T_{\infty}} = \frac {T (0 , 3 \min) - T_{\infty}}{T_{i} - T_{\infty}} \right|_{\substack {\text {Plane}\\\text {wall}}} \cdot \left. \frac {T (0 , 3 \min) - T_{\infty}}{T_{i} - T_{\infty}} \right|_{\substack {\text {Infinite}\\\text {cylinder}}}", 1],
        [r"\left. a = b\right|_{x = 0}\cdot c\Bigg|_{y = 1}", 1],
        [r"\left| a \right|_{p} + b \right|", 0],
        [r"c + \left. a = b \right|_{x = 0} \right|", 1],
        [r"\left. a = b \right|_{x = 0} \right|_{y}", 1],
        # la formula con i suoi «$» e il testo attorno, come nel tratto di una correzione; quella che il .md porta gia'
        # con «\left.»; la barra in fondo scritta con un comando; una parentesi in fondo resta, e cosi' la barra in fondo
        # di una formula la cui barra di valutazione non e' riconosciuta
        [r"$\left. a = b \right|_{x = 0}$ with", 1],
        [r"\left. a = b \right|_{x = 0}", 0],
        [r"\left. a = b \right|_{x = 0}", 1],
        [r"\left. a = b \right|_{x = 0}", 1],
        [r"\left. a = b \right|_{x = 0} \right)", 1],
        [r"\left. a \right|_{p} \right|", 0],
    ],
    "intorno": ["q_{c} and $" + B + r"left. T \right|_{x=0}$ with q here", ["C2"]],
    "senza_barre": ["the area $A_{2}$ of fin", ["C3"]],
    "prima trovato": ["the $" + B + r"left|A_{1}\right|$ and $A$ here", ["C4"]],
    "prima uguale": ["the area $A$ of fin", [], ["C5"]],
    # dentro pulisci_latex, dopo che gli spazi attorno al pedice sono tolti
    "pulita": B + r"left. - k \frac{\partial T}{\partial x} \right|_{x = L} = h",
    "avvisi": ["formula: barre di valutazione aperte senza barra a sinistra, 1: " + B
               + r"left. - k \frac{\partial T}{\partial x} \right|_{x = L} = h"],
    # la barra tolta in fondo ha il suo avviso, accanto a quello della barra d'apertura
    "in fondo": [B + r"left. a = b \right|_{x = 0} \cdot c",
                 ["formula: barre di valutazione aperte senza barra a sinistra, 1: " + B
                  + r"left. a = b \right|_{x = 0} \cdot c",
                  "formula: tolta la barra in fondo che chiudeva la barra d'apertura: " + B
                  + r"left. a = b \right|_{x = 0} \cdot c"]],
    "corretto": "the flux $" + B + r"left. - k \frac{\partial T}{\partial x} \right|_{x = L} = h_{c}$ at the wall",
    "applicate": ["C1"],
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una barra con il limite in basso, o con un limite qualunque attorno a "
      "un'uguaglianza, chiude un gruppo che MinerU apre con «\\left|»: pdf2md.py scrive «\\left.», e toglie la "
      "barra in fondo che lo chiudeva; un valore assoluto, il suo quadrato e una barra chiusa da «\\right.» restano")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])


# La lettera sosia al suo posto: il .md porta tre «v» e il testo del PDF due «v» e una «ν», fuori ordine come lo strato
# di testo porta una formula; la lettura C, in ordine, dice quale «v» e' la «ν». Il caso vero di p. 976, riga 39. Senza la
# lettura C, con una lettura C che porta due «ν», con una che non si allinea, e per le cifre sosia, nessuna proposta
GUIDA_SOSIA = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
sys.stdout.reconfigure(encoding="utf-8")
F = r"\left. \int_{0}^{\delta} u \frac {\partial u}{\partial x} d y + \left. u v \right|_{0}^{\delta} - \int_{0}^{\delta} u \frac {\partial v}{\partial y} d y = v \frac {\partial u}{\partial y} \right|_{0}^{\delta}"
C = "∫0δu∂u∂xdy+uv|0δ-∫0δu∂v∂ydy=ν∂u∂y|0δ"
T = r"\frac {d}{d x} \left[ \int_{0}^{\delta} (u_{\infty} - u) u d y \right] = v \frac {\partial u}{\partial y} \tag{G.3}"
p = verifica.proposta_sosia_al_suo_posto
print(json.dumps({"al suo posto": p(F, "ν", "v", C), "senza C": p(F, "ν", "v", ""), "due ν": p(F, "ν", "v", C.replace("uv|", "uν|")),
                  "non si allinea": p(F, "ν", "v", "abc"), "cifre": p("T_{m,0} 0.05 0", "o", "0", "Tm,o0.05o"),
                  "con il numero": p(T + " v", "ν", "v", "ddx[∫0δ(u∞-u)udy]=ν∂u∂yG.3v"),
                  "altri comandi": p(r"\null v x + v", "ν", "v", "vx+ν"),
                  "lettera che non si vede": p(r"\mathrm{dv} + \label{eq:v} v", "ν", "v", "dν+v")}, ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SOSIA, str(QUI)], capture_output=True)
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
B = chr(92)
atteso_posto = (B + r"left. \int_{0}^{\delta} u \frac {\partial u}{\partial x} d y + \left. u v \right|_{0}^{\delta} - "
                r"\int_{0}^{\delta} u \frac {\partial v}{\partial y} d y = \nu \frac {\partial u}{\partial y} \right|_{0}^{\delta}")
bene = (r.returncode == 0 and bool(visto) and visto["al suo posto"] == atteso_posto
        and all(visto[k] is None for k in ("senza C", "due ν", "non si allinea", "cifre"))
        and visto["con il numero"] is not None and visto["con il numero"].endswith(r"= \nu \frac {\partial u}{\partial y} \tag{G.3} v")
        and visto["altri comandi"] == r"\null v x + \nu"
        and visto["lettera che non si vede"] is None)
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la lettera sosia che il .md porta anche dove e' giusta: la lettura C, in ordine, "
      "dice quale cambiare, e solo se ogni lettera sosia del .md vi si allinea e quelle da cambiare sono tante quante le "
      "differenze; senza lettura C, con una che non torna, e per le cifre sosia, nessuna proposta")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])


# Con --riga la verifica mostra il confronto di un blocco e non scrive niente: la tabella dei simboli e i suoi conteggi
# si calcolano in memoria, e i file del documento restano com'erano. Senza --riga i conteggi si scrivono, e una tabella
# gia' scritta, con una riga che la sezione non produce, si riscrive nella forma del programma: con --riga resta byte
# per byte
GUIDA_RIGA = r"""
import collections, json, sys, tempfile, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
scritti = {}
TABELLA = "codice;font;carattere;vale\nU+0078;F1;x;x\n".encode("utf-8")
for riga in (None, 5):
    with tempfile.TemporaryDirectory() as t:
        raw = Path(t)
        (raw / "simboli.csv").write_bytes(TABELLA)
        f = object.__new__(verifica.Verifica)
        f.__dict__.update(raw=raw, suffisso="-sez", mappa={"pagine": []}, lettura_c={}, solo_riga=riga,
                          stat=collections.Counter(), md=[], riga=[], elementi=[], righe_simboli={})
        f.simboli()
        scritti[str(riga)] = [sorted(p.name for p in raw.iterdir()), (raw / "simboli.csv").read_bytes() == TABELLA]
print(json.dumps(scritti))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RIGA, str(QUI)], capture_output=True)
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = r.returncode == 0 and visto == {"None": [["simboli-conteggi.json", "simboli.csv"], False], "5": [["simboli.csv"], True]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "con --riga i conteggi della tabella dei simboli non si scrivono e una tabella gia' "
      "scritta resta byte per byte; senza, i conteggi si scrivono e la tabella si riscrive")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Una correzione libera registrata e non ancora applicata, o che pdf2md non ha potuto applicare, tiene il documento in
# corso, e la riga dello stato dice quante sono e perche'; applicata, non tiene niente: un documento verificato con
# un testo che la persona ha chiesto di correggere direbbe il falso. Una ritirata non tiene il documento in corso, se
# il .md non la porta; se la porta, lo tiene finche' pdf2md non la toglie
GUIDA_LIBERE = GUIDA_CORREZIONI.split("raw = Path(sys.argv[2])")[0] + """raw = Path(sys.argv[2])
import pdf2md
stato = types.SimpleNamespace(punti=[], elementi=[], confrontabili=set(), righe_simboli={}, raw=raw, suffisso="-L",
                              campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
righe = {"senza": verifica.Verifica.stato(stato, {})["riga"]}
c = {"id": "libera-1", "prima": "a signi cant gain", "dopo": "a significant gain", "pagine": [1], "cerca": "a signi cant",
     "chi": "Ada", "quando": "2026-01-01", "prova": "vista"}
(raw / "correzioni-libere-L.json").write_text(json.dumps({"correzioni": [c]}), encoding="utf-8")
righe["registrata"] = verifica.Verifica.stato(stato, {})["riga"]
origini = [{"fonti": [{"p": 0}]}, {"fonti": [{"p": 0}]}]
pdf2md.applica_correzioni_libere(["a signi cant gain", "and a signi cant gain"], origini, raw, "-L")
righe["non applicata"] = verifica.Verifica.stato(stato, {})["riga"]
righe["campi"] = [verifica.Verifica.stato(stato, {}).get(k) for k in ("correzioni_libere_non_applicate",
                                                                  "correzioni_libere_da_applicare")]
ritirata = {"correzioni": [c], "ritirate": [{"id": "libera-1", "chi": "Ada", "quando": "2026-01-02"}]}
(raw / "correzioni-libere-L.json").write_text(json.dumps(ritirata), encoding="utf-8")
righe["ritirata"] = verifica.Verifica.stato(stato, {})["riga"]
(raw / "correzioni-libere-L.json").write_text(json.dumps({"correzioni": [c]}), encoding="utf-8")
blocchi = ["a signi cant gain", "and more"]
pdf2md.applica_correzioni_libere(blocchi, origini, raw, "-L")
righe["applicata"] = verifica.Verifica.stato(stato, {})["riga"]
(raw / "correzioni-libere-L.json").write_text(json.dumps(ritirata), encoding="utf-8")
righe["ritirata nel testo"] = verifica.Verifica.stato(stato, {})["riga"]
pdf2md.applica_correzioni_libere(["a signi cant gain", "and more"], origini, raw, "-L")
righe["ritirata tolta"] = verifica.Verifica.stato(stato, {})["riga"]
(raw / "correzioni-libere-esito-L.json").write_text("{rotto", encoding="utf-8")
righe["esito illeggibile"] = verifica.Verifica.stato(stato, {})["riga"]
(raw / "correzioni-libere-L.json").write_text("{non e' json", encoding="utf-8")
righe["illeggibile"] = verifica.Verifica.stato(stato, {})["riga"]
print(json.dumps(righe))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = (isinstance(visto, dict) and visto["senza"].startswith("verificato")
        and visto["registrata"].startswith("in corso")
        and "1 correzioni libere registrate da applicare con --aggiorna" in visto["registrata"]
        and visto["non applicata"].startswith("in corso")
        and "1 correzioni libere non applicate (testo trovato piu' volte)" in visto["non applicata"]
        and visto["campi"] == [1, 0] and visto["applicata"].startswith("verificato")
        and visto["ritirata"].startswith("verificato") and visto["ritirata nel testo"].startswith("in corso")
        and "1 correzioni libere registrate da applicare" in visto["ritirata nel testo"]
        and visto["ritirata tolta"].startswith("verificato")
        # il file che non si legge e' nominato per nome: l'esito quando e' l'esito, il registro quando e' il registro
        and visto["esito illeggibile"].startswith("in corso")
        and "non si legge (correzioni-libere-esito-L.json: " in visto["esito illeggibile"]
        and "non si legge (correzioni-libere-L.json: " in visto["illeggibile"]
        and visto["illeggibile"].startswith("in corso")
        and "il registro delle correzioni libere non si legge" in visto["illeggibile"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione libera registrata e non applicata, o non applicabile, tiene il "
      "documento in corso con il numero e la ragione; applicata, non lo tiene; ritirata, lo tiene solo finche' il .md "
      "la porta")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Un carattere che la tabella dei simboli non traduce porta nel testo del PDF il suo codice, non il carattere stampato:
# la «D» del font Symbol e' Δ, la «a» e' α, la «m» e' μ, la «W» e' Ω, la «´» e' ×. Dove la sua riga non e' decisa -
# «da decidere», «segno incerto», una conferma che non si riconosce, un «sì» senza valore, l'esempio rifiutato nel
# capitolo senza il simbolo - o dove manca, in un font di simboli, la proposta non si fa: il dopo scriverebbe il codice
# nel .md («(Δt)» -> «(Dt)»). La nota del punto porta il font e lo stato della riga. Con il «no» della persona il
# carattere del PDF e' giusto e la proposta resta; e resta in un font di testo senza riga, e dove il carattere del font
# di simboli e' una cifra, che nella codifica del Symbol e' la stessa
GUIDA_SIMBOLI_IN_SOSPESO = r"""
import json, difflib, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
V = verifica.Verifica
raw = Path(sys.argv[2])
QUI = "01-introduction"
class Pagina(verifica.Pagina):
    def __init__(self, testo, n, font):
        self.originale, self.ch = list(testo), list(testo)
        self.font = [font if i == n else "Times-Bold" for i in range(len(testo))]
        self.tradotti, self.refusi_l, self.legature = set(), [], {}
def allinea(pdf, md):
    a2b = {}
    for i, j, n in difflib.SequenceMatcher(None, pdf, md, autojunk=False).get_matching_blocks():
        a2b.update({i + d: j + d for d in range(n) if not pdf[i + d].isspace()})
    return [(1, i) for i in range(len(pdf))], [(0, j) for j in range(len(md))], a2b
def caso(pdf, md, car, riga, font="Symbol", font_riga=None):
    # car: il carattere del font di simboli nel testo del PDF, al posto della differenza - il primo carattere diverso -
    # se e' quello, altrimenti la sua prima occorrenza
    n = next(i for i in range(len(pdf)) if i >= len(md) or md[i] != pdf[i])
    n_car = n if pdf[n] == car else pdf.index(car)
    righe = {}
    if riga is not None:
        fr = font_riga or font
        righe[(fr, car)] = dict(riga, font=fr, codice=f"U+{ord(car):04X}")
    pg = Pagina(pdf, n_car, font)
    pg.traduci({k: v for k, r in righe.items() if (v := verifica.valore_qui(r, QUI)) is not None})
    f = types.SimpleNamespace(md=[md], finestra=V.finestra, pagina=lambda p: pg, allineamento=allinea(pdf, md),
                              righe_simboli=righe, raw=raw, suffisso="-" + QUI)
    f.testo_virtuale = lambda p, originale=False: V.testo_virtuale(f, p, originale)
    f.proposta_in_finestra = lambda *x: V.proposta_in_finestra(f, *x)
    if hasattr(V, "simboli_in_sospeso"):
        f.simboli_in_sospeso = lambda *x: V.simboli_in_sospeso(f, *x)
    prop = V.proposta(f, 1, n, n + 1, 0, n, n + 1)
    marca = V.marca_dei_sospesi(f, prop) if hasattr(V, "marca_dei_sospesi") else ""
    # la marca si legge una volta sola: il punto dopo non la eredita
    ancora = V.marca_dei_sospesi(f, None) if hasattr(V, "marca_dei_sospesi") else ""
    return {"ch": pg.ch[n_car], "proposta": prop and [prop["prima"], prop["dopo"], prop["origine"]],
            "marca": marca, "ancora": ancora}
PDF = "Thermodynamics over a Time Interval (Dt) of the system"
MD = "Thermodynamics over a Time Interval (Δt) of the system"
R = {"vale": "Δ"}
uscita = {
    "nessuna riga": caso(PDF, MD, "D", None),
    "da decidere": caso(PDF, MD, "D", dict(R, stato="da decidere", conferma="")),
    "segno incerto": caso(PDF, MD, "D", dict(R, stato="segno incerto", conferma="")),
    "proposta": caso(PDF, MD, "D", dict(R, stato="proposta", conferma="")),
    "si": caso(PDF, MD, "D", dict(R, stato="proposta", conferma="si", chi="Bea Rossi")),
    "valore": caso(PDF, MD, "D", dict(R, stato="da decidere", conferma="Δ", chi="Bea Rossi")),
    "ignota": caso(PDF, MD, "D", dict(R, stato="proposta", conferma="sì, Δ", chi="Bea Rossi")),
    "si senza vale": caso(PDF, MD, "D", {"vale": "", "stato": "da decidere", "conferma": "si", "chi": "Bea Rossi"}),
    "rifiutata qui": caso(PDF, MD, "D", dict(R, stato="proposta", conferma="si", chi="Bea Rossi",
                                             confermata_in='["02-altro"]', rifiutata_in=json.dumps([QUI]),
                                             rifiuti=json.dumps({QUI: ""}))),
    "no": caso(PDF, MD, "D", dict(R, stato="proposta", conferma="no", chi="Bea Rossi")),
    "font di testo": caso(PDF, MD, "D", None, font="Times-Bold"),
    "Symbol,Bold": caso(PDF, MD, "D", dict(R, stato="da decidere", conferma="ok", chi="Bea Rossi",
                                          confermata_in=json.dumps([QUI])), font="Symbol,Bold", font_riga="Symbol"),
    "a": caso("the thermal diffusivity (a) is high", "the thermal diffusivity (α) is high", "a",
              {"vale": "α", "stato": "da decidere", "conferma": ""}),
    "m": caso("a thin film of 10 mm thickness", "a thin film of 10 μm thickness", "m", None),
    "W": caso("the resistance in (W) units", "the resistance in (Ω) units", "W", None),
    "´": caso("a grid of 3 \u00b4 4 cells", "a grid of 3 \u00d7 4 cells", "\u00b4", None),
    "cifra": caso("a gain of 1 colour unit", "a gain of 1 color unit", "1", None),
}
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(uscita, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI_IN_SOSPESO, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
_M = "carattere non tradotto dalla tabella dei simboli: "
_D = ["Interval (Δt) of", "Interval (Dt) of", "lettura"]


def _sospeso(stato, font="Symbol", codice="U+0044"):
    return {"proposta": None, "marca": f"; {_M}font {font}, {codice}, {stato}", "ancora": ""}


attesi = {
    # la riga non decisa, o assente in un font di simboli: nessuna proposta, e la nota dice il font e lo stato
    "nessuna riga": dict(_sospeso("senza riga"), ch="D"),
    "da decidere": dict(_sospeso("riga da decidere"), ch="D"),
    "segno incerto": dict(_sospeso("riga segno incerto"), ch="D"),
    "ignota": dict(_sospeso("conferma non riconosciuta"), ch="D"),
    "si senza vale": dict(_sospeso("sì senza valore"), ch="D"),
    "rifiutata qui": dict(_sospeso("esempio rifiutato qui senza simbolo"), ch="D"),
    # la riga applicata traduce la «D» in Δ: PDF e .md coincidono, e una proposta non c'e'
    "proposta": {"ch": "Δ", "proposta": None, "marca": "", "ancora": ""},
    "si": {"ch": "Δ", "proposta": None, "marca": "", "ancora": ""},
    "valore": {"ch": "Δ", "proposta": None, "marca": "", "ancora": ""},
    # con il «no» la persona ha detto che il carattere del PDF e' giusto: la proposta resta
    "no": {"ch": "D", "proposta": _D, "marca": "", "ancora": ""},
    # una «D» di un font di testo senza riga e' una lettera: la proposta della lettura resta
    "font di testo": {"ch": "D", "proposta": _D, "marca": "", "ancora": ""},
    # la riga confermata e' del font «Symbol», la «D» della pagina del font «Symbol,Bold»: la riga non la traduce
    "Symbol,Bold": dict(_sospeso("senza riga", font="Symbol,Bold"), ch="D"),
    "a": dict(_sospeso("riga da decidere", codice="U+0061"), ch="a"),
    "m": dict(_sospeso("senza riga", codice="U+006D"), ch="m"),
    "W": dict(_sospeso("senza riga", codice="U+0057"), ch="W"),
    "´": dict(_sospeso("senza riga", codice="U+00B4"), ch="\u00b4"),
    # una cifra del Symbol e' la stessa cifra: la proposta della parola accanto resta
    "cifra": {"ch": "1", "proposta": ["1 color unit", "1 colour unit", "lettura"], "marca": "", "ancora": ""},
}
bene = visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un carattere che la tabella dei simboli non traduce - riga non decisa, o "
      "assente in un font di simboli - non entra in una proposta, e la nota dice il font e lo stato della riga; con il "
      "«no» della persona, in un font di testo e con una cifra del Symbol la proposta resta")
if not bene:
    for k in attesi:
        if (visto or {}).get(k) != attesi[k]:
            print(f"      {k}: visto {(visto or {}).get(k)}  atteso {attesi[k]}")
    print("      " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# l'identificativo di un punto non porta la marca del carattere non tradotto: lo stato della riga della tabella dei
# simboli cambia quando una persona la decide, e il punto resta lo stesso
GUIDA_ID_SENZA_MARCA = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
M = verifica.MARCA_SIMBOLI
def pid(nota, md="Interval (Δt) of"):
    return verifica.Verifica.id_punto({"tipo": "testo", "pagina": 3, "pdf": "Interval (Dt) of", "md": md, "nota": nota})
nuda = "solo nel PDF: 'D'  solo nel .md: 'Δ'"
print(json.dumps({
    "senza": pid(nuda),
    "senza riga": pid(nuda + "; " + M + "font Symbol, U+0044, senza riga"),
    "da decidere": pid(nuda + "; " + M + "font Symbol, U+0044, riga da decidere"),
    "si senza valore": pid(nuda + "; " + M + "font Symbol,Bold, U+0044, sì senza valore"),
    "due marche": pid(nuda + "; " + M + "font Symbol, U+0044, senza riga; " + M + "font Symbol, U+0061, riga proposta"),
    "marca in mezzo": pid(nuda + "; " + M + "font Symbol, U+0044, senza riga; solo nel PDF: 'a'"),
    "altra nota in mezzo": pid(nuda + "; solo nel PDF: 'a'"),
    "altra nota": pid("solo nel PDF: 'W'  solo nel .md: 'Ω'; " + M + "font Symbol, U+0057, senza riga"),
    "altro md": pid(nuda + "; " + M + "font Symbol, U+0044, senza riga", md="Interval (δt) of"),
}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ID_SENZA_MARCA, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    ids = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    ids = {}
bene = (bool(ids) and len({ids[k] for k in ("senza", "senza riga", "da decidere", "si senza valore", "due marche")}) == 1
        and ids["marca in mezzo"] == ids["altra nota in mezzo"]
        and len({ids["senza"], ids["altra nota"], ids["altro md"], ids["altra nota in mezzo"]}) == 4)
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "l'identificativo di un punto non cambia con la marca del carattere non "
      "tradotto ne' con lo stato della riga che porta: e' quello della nota senza la marca, anche con due marche o con "
      "una marca in mezzo alla nota; il resto della nota, e il .md, lo cambiano come prima")
if not bene:
    print(f"      {ids}\n      " + r.stderr.decode("utf-8", "replace").strip()[-600:])

print(f"PROVE DI VERIFICA: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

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
lo stato della riga. E un codice che dice gia' un carattere leggibile, che una lettura ottica non cambia, e i font che
mentono, che si riconoscono ancora.
E l'altezza di un carattere, che dice la pagina e non la sua grandezza: un indice grande quasi come le lettere e il trattino di uno
ione non aprono un punto, una cifra in linea e un trattino che il PDF non ha si', e la riga aperta di un punto che non nasce piu' si
chiude da se'.
E una pagina vera, dalla lettura al registro: un posto letto due volte, due parentesi che la pagina disegna senza
scriverle, una lettera greca che la lettura ottica legge come una cifra, due correzioni che non trovano piu' il loro testo.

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
if len(sys.argv) > 4:
    import rilettura
    rilettura.conti = lambda *_: json.loads(sys.argv[4])
punti = [{"id": k, "esito": "ok", "blocco_md": None} for k in "abcde"]
finto = types.SimpleNamespace(punti=punti, elementi=[], confrontabili=set(), righe_simboli={}, raw=Path(sys.argv[2]),
                              suffisso="", campione=lambda *_: cmp)
# la riga z e' di un punto che non c'e' piu': resta nel registro come storia, con la sua firma
registro = {"a": {"chi": "Persona" + chr(10) + "Uno"}, "b": {"chi": "  "}, "c": {"chi": None},
            "d": {"chi": "Persona  Due"}, "e": {"chi": "Persona Uno"}, "z": {"chi": "una firma di una riga di storia"}}
s = verifica.Verifica.stato(finto, registro)
print(json.dumps({"chi": s["chi"], "riga": s["riga"]}))
"""


def stato_finto(cmp, *riletto):
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA3, str(QUI), t, json.dumps(cmp), *map(json.dumps, riletto)], capture_output=True,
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

# Il dopo di una proposta tiene i caratteri del .md dove i due portano due forme dello stesso carattere
GUIDA_VARIANTI = GUIDA3.split("cmp = json.loads")[0] + r'''
print(json.dumps([verifica.varianti_come_nel_md(d, p) for d, p in (
    ("W\u22c5m. Then we", "W\u00b7m Then we"), ("Friction factor f", "Friction factr \u0192"),
    ("Friction factr \u0192", "Friction factor f"),
    ("a \u2219 b, c", "a \u00b7 b c"), ("the hot wall", "the hat wall"), ("x2 and y", "x\u00b2 and z"),
    ("uguale", "uguale"), ("", "vuoto"))]))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_VARIANTI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == ["W\u00b7m. Then we", "Friction factor f", "Friction factr f", "a \u00b7 b, c", "the hot wall", "x\u00b2 and y", "uguale", ""]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il dopo di una proposta tiene il carattere del .md dove il PDF ne porta "
      "un'altra forma - un altro puntino centrato, un apice - e cambia tutto il resto: il segno che manca, la lettera "
      "diversa; la «ƒ» del .md non la tiene, e dove il PDF porta la «ƒ» tiene la «f» del .md")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# La data di «verificato il …»: un documento gia' verificato sullo stesso .md tiene la data di allora; un .md cambiato,
# uno stato di prima «in corso», senza impronta o con una data che non e' una data prendono quella del giorno
GUIDA3_DATA = GUIDA3.replace("s = verifica.Verifica.stato(finto, registro)", '''import datetime
raw = Path(sys.argv[2])
oggi = datetime.date.today().isoformat()
def giro(prima, impronta="aaa"):
    f = raw / "stato-verifica.json"
    if prima is None:
        f.unlink(missing_ok=True)
    else:
        f.write_text(json.dumps(prima), encoding="utf-8")
    finto.md_sha256 = impronta
    s = verifica.Verifica.stato(finto, registro)
    scritto = json.loads(f.read_text(encoding="utf-8"))
    return [s["data"], s["riga"][:25], scritto["data"]]
V = "verificato il 2001-02-03 da Persona Uno. 0 elementi"
date = {"oggi": oggi,
        "senza stato": giro(None),
        "stesso md": giro({"riga": V, "data": "2001-02-03", "md_sha256": "aaa"}),
        "md cambiato": giro({"riga": V, "data": "2001-02-03", "md_sha256": "bbb"}),
        "era in corso": giro({"riga": "in corso (2001-02-03): 1 punti da guardare", "data": "2001-02-03",
                              "md_sha256": "aaa"}),
        "senza impronta": giro({"riga": V, "data": "2001-02-03", "md_sha256": None}, None),
        "data rotta": giro({"riga": V, "data": "ieri", "md_sha256": "aaa"}),
        "stato rotto": giro(["non", "uno", "stato"])}
s = {"chi": [], "riga": json.dumps(date)}''')
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA3_DATA, str(QUI), t,
                        json.dumps({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    date = json.loads(json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])["riga"])
except (ValueError, IndexError, KeyError):
    date = {}
oggi_p = date.get("oggi", "?")
bene = (r.returncode == 0 and date.get("stesso md") == ["2001-02-03", "verificato il 2001-02-03 ", "2001-02-03"]
        and all(date.get(k) == [oggi_p, f"verificato il {oggi_p} ", oggi_p]
                for k in ("senza stato", "md cambiato", "era in corso", "senza impronta", "data rotta", "stato rotto")))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un documento che resta verificato sullo stesso .md tiene la data in cui lo e' "
      "diventato, nella riga e nello stato; con un .md cambiato, uno stato di prima in corso, senza impronta, con una "
      "data che non e' una data o con uno stato che non si legge la data e' quella del giorno")
if not bene:
    print("      " + str(date) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Un documento verificato resta verificato finche' il suo testo e' quello: cio' che si trova dopo si dice accanto, e lo riapre solo la persona
GUIDA3_RESTA = GUIDA3.replace("s = verifica.Verifica.stato(finto, registro)", '''raw = Path(sys.argv[2]) / "_raw"
raw.mkdir()
f, cert, finto.raw, veri = raw / "stato-verifica.json", raw.parent / "certificato.md", raw, finto.punti
IMPRONTA = "a" * 64
V = "verificato il 2001-02-03 da Persona Uno. 5 elementi ([rapporto](_raw/verifica.md))"
CHIUSO = {"riga": V, "data": "2001-02-03", "md_sha256": IMPRONTA}
CORSO = {"riga": "in corso (2001-02-04): 1 punti da guardare", "data": "2001-02-04", "md_sha256": IMPRONTA}
def giro(prima, nuovi=1, simboli=0, riapri=False, impronta=IMPRONTA, commento="", certificato="", **campione):
    """Lo stato dopo una verifica: prima e' quello che c'era, o None per quello del giro prima. Rende la riga, la data e se dice che la persona lo ha riaperto."""
    if prima is not None:
        f.write_text(json.dumps(prima), encoding="utf-8")
    cert.write_text(f"- **Testo:** SHA-256 del testo `{IMPRONTA}`" + chr(10) + f"- **Stato:** {certificato}" + chr(10), encoding="utf-8")
    finto.punti, finto.md_sha256, finto.riapri = veri + [{"id": f"n{k}", "blocco_md": None} for k in range(nuovi)], impronta, riapri
    finto.campione = lambda *_: {**cmp, **campione}
    verifica.simboli_da_confermare = lambda *_: [None] * simboli
    s = verifica.Verifica.stato(finto, {**registro, "n0": {"chi": "", "commento": commento}})
    return [s["riga"].replace(V, "V")[:90], s["data"], s.get("riaperto", False), s.get("gia_verificato", False)]
giri = {"un punto nuovo": giro(CHIUSO), "verificato ancora": giro(None), "piu' cose": giro(None, 2, 1), "non lo trova piu'": giro(None, 0),
        "la persona lo riguarda": giro(CHIUSO, riapri=True), "e poi una verifica a mano": giro(None, certificato=V),
        "lo riguarda, e niente da chiedere": giro(CHIUSO, 0, riapri=True, rivisti=0), "a mano, e niente da chiedere": giro(CHIUSO, 0, rivisti=0),
        "in corso scritto da una versione di prima": giro(CORSO, certificato=V), "in corso, e mai verificato": giro(CORSO, certificato=CORSO["riga"]),
        "un altro testo": giro(CHIUSO, impronta="b" * 64, certificato=V), "e un altro ancora": giro(None, impronta="c" * 64, certificato=V), "rimesso com'era": giro(None, certificato=V),
        "una risposta ritirata": giro(CHIUSO, commento="annullato da Persona Uno il 2001-02-04: la persona e' tornata indietro (era «ok»)"),
        "una voce che aspetta di nuovo lei": giro(CHIUSO, 0, da_richiedere=1, rivisti=0)}
s = {"chi": [], "riga": json.dumps(giri)}''')
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA3_RESTA, str(QUI), t, json.dumps({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    giri = json.loads(json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])["riga"])
except (ValueError, IndexError, KeyError):
    giri = {}
resta, in_corso = "V; una verifica successiva ha trovato ", {k: v for k, v in giri.items() if str(v[0]).startswith("in corso (")}
bene = (giri.get("un punto nuovo") == giri.get("verificato ancora") == giri.get("in corso scritto da una versione di prima") == giri.get("rimesso com'era")
        == [resta + "1 punti", "2001-02-03", False, True] and giri.get("piu' cose") == [resta + "2 punti, 1 simboli da confermare", "2001-02-03", False, True] and giri.get("non lo trova piu'", [""])[0].startswith("verificato il 2001-02-03 ")
        and giri.get("lo riguarda, e niente da chiedere") == giri.get("a mano, e niente da chiedere") == ["V", "2001-02-03", False, True]
        and {k: v[2:] for k, v in in_corso.items()} == {"la persona lo riguarda": [True, True], "e poi una verifica a mano": [True, True], "in corso, e mai verificato": [False, False],
                                                        "un altro testo": [False, True], "e un altro ancora": [False, True], "una risposta ritirata": [True, True],
                                                        "una voce che aspetta di nuovo lei": [True, True]})
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un documento verificato resta verificato, con la sua data, e cio' che una verifica successiva ci trova si dice accanto, anche dove una versione di prima "
      "aveva scritto «in corso»; torna in corso se il testo e' un altro, finche' non e' di nuovo quello, o se lo riapre la persona, che lo riguarda e ci trova qualcosa o ritira una "
      "risposta; e lo stato tiene che verificato lo e' gia' stato")
if not bene:
    print("      " + json.dumps(giri, ensure_ascii=False) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# un paragrafo che ha letto un lettore solo tiene il documento in corso, anche con il campione rivisto di una versione di prima
r, visto = stato_finto({"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0}, {"paragrafi": 5, "letti": 2, "da_chiedere": 0, "dall_assistente": 2, "corretti": 0, "aspettano_l_altro": 3})
bene = isinstance(visto, dict) and visto["riga"].startswith("in corso (") and "testo da rileggere sulle pagine (2 paragrafi letti su 5, e 3 da un lettore solo)" in visto["riga"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un paragrafo riletto da un lettore solo tiene il documento in corso, e la riga dello stato dice quanti sono")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

r, visto = stato_finto({"estratti": 0, "rivisti": 0, "errori": 0, "corretti": 0})
bene = (r.returncode == 0 and isinstance(visto, dict) and visto.get("riga", "").startswith("in corso")
        and "nessun paragrafo da rileggere" in visto.get("riga", ""))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "senza un campione rivisto e senza un paragrafo riletto il documento resta in corso, e la riga "
      "dello stato dice perche'")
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
filigrana = Pagina("e", "FontE", True)
filigrana.filigrana = {0}
print(json.dumps(passi + [capitolo(filigrana, "Z")]))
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
    # un carattere rovinato di una filigrana non e' testo, e non si chiede di confermarlo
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
                                         "giudici_corretti_dalla_persona": 0, "giri": 1, "dall_assistente": 0,
                                         "giudici_dall_assistente": 0}
        and [(x["id"], x["esito"], x["chi"]) for x in righe] == [("K1", "ok", "una persona")])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un campione gia' rivisto resta com'e', con gli esiti della persona")
if not bene:
    print("      " + str(visto) + " " + str(righe) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# un errore del campione e' corretto anche quando la sua frase l'ha cambiata una riscrittura approvata per un'altra ragione, come una
# correzione della rilettura; non lo e' se la riscrittura e' stata annullata, o se il .md porta ancora la frase. E un testo che
# l'assistente rilegge non fa estrarre un altro giro
GUIDA_RISCRITTE = GUIDA_CAMPIONE.replace(
    'csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";").writeheader()',
    'w = csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";"); w.writeheader(); '
    'w.writerows([{"id": i, "tipo": "frase", "pagina": 1, "riga": 9, "nel_md": x, "esito": e, "chi": "Ada"} for i, x, e in json.loads(sys.argv[3])])').replace(
    "print(json.dumps(verifica.Verifica.campione(finto)))", """
CAMBI = [{"blocco": 0, "prima": ["Il gel e' secco. " + frase], "dopo": ["Il gel e' umido. " + frase]}]
visti = {}
for nome, riscritture, riletto in (("riletto", [{"n": 1, "voci": ["t:x"], "cambi": CAMBI}], True), ("annullata", [{"n": 1, "voci": [], "cambi": CAMBI, "annullata": {"chi": "Ada"}}], True),
                                   ("non riletto", [{"n": 1, "voci": [], "cambi": CAMBI}], False)):
    (raw / "riscritture.json").write_text(json.dumps({"fonte_dal": "2026-01-01", "riscritture": riscritture}), encoding="utf-8")
    (raw / "rilettura.json").write_text("{}", encoding="utf-8") if riletto else (raw / "rilettura.json").unlink()
    c = verifica.Verifica.campione(finto)
    visti[nome] = [c["errori_id"], c["corretti_dalla_persona"], c["estratti"]]
print(json.dumps(visti))""")
visti = {}
for caso, voci_c in (("corretta", [["K1", "Il gel e' secco.", "errore"], ["K2", "Il gel", "ok"]]), ("resta", [["K1", "Il gel e' secco.", "errore"], ["K3", "puo' entrare nel campione.", "errore"]])):
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "doc" / "_raw").mkdir(parents=True)
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RISCRITTE, str(QUI), str(Path(t) / "doc" / "_raw"), json.dumps(voci_c)], capture_output=True,
                           env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    try:
        visti[caso] = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visti[caso] = r.stderr.decode("utf-8", "replace").strip()[-400:]
bene = visti == {"corretta": {"riletto": [[], 1, 2], "annullata": [["K1"], 0, 2], "non riletto": [[], 1, 3]},
                 "resta": {"riletto": [["K3"], 1, 2], "annullata": [["K1", "K3"], 0, 2], "non riletto": [["K3"], 1, 2]}}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un errore del campione la cui frase una riscrittura approvata ha cambiato, e che il .md non porta piu', e' corretto; uno la cui "
      "frase c'e' ancora, anche nel paragrafo riscritto, o con la riscrittura annullata, no; un altro giro si estrae solo se il testo non e' riletto")
if not bene:
    print("      " + str(visti))

# la frase in cui la persona ha trovato un errore cambia per un'altra correzione, e resta nel .md: che l'errore non ci sia piu' puo' dirlo solo lei.
# Il campione si rilegge a ogni passo, come fa la verifica; fra un passo e l'altro la guida scrive cio' che scrivono i programmi del controllo
GUIDA_TORNA = GUIDA_RISCRITTE.split("CAMBI = [")[0] + """
import riscrivi
PRIMA, ADESSO = ("I grani sono stati asciugati pesati e messi in una cella %s per giorni." % x for x in ("frdda", "fredda"))
CAMBI = [{"blocco": 0, "prima": [PRIMA + " " + frase], "dopo": [ADESSO + " " + frase]}]
def righe():
    with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h, delimiter=";"))
def passo(nome, testo, **campi):
    if campi:
        nuove = [dict(r, **campi) if r["id"] == "K1" else r for r in righe()]
        with open(raw / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";"); w.writeheader(); w.writerows(nuove)
    finto.md = [testo + " " + frase if testo else frase]
    c, k = verifica.Verifica.campione(finto), next(r for r in righe() if r["id"] == "K1")
    visti[nome] = [c["errori"], c["corretti_dalla_persona"], c.get("da_richiedere", 0), c["estratti"], k["esito"], k["nel_md"] == ADESSO, "manca una virgola" in k["commento"]]
def riscritte(**altro):
    (raw / "riscritture.json").write_text(json.dumps({"fonte_dal": "2026-01-01", "riscritture": [{"n": 1, "chi": "Ada", "quando": "2026-01-01T10:00:00", "voci": [], "cambi": CAMBI, **altro}]}), encoding="utf-8")
visti = {}
(raw / "rilettura.json").write_text("{}", encoding="utf-8")
riscritte()
passo("cambiata", ADESSO)
passo("ancora", ADESSO)
passo("giusta", ADESSO, esito="ok", chi="Ada", commento="")
riscritte(annullata={"chi": "Ada", "quando": "2026-01-02T10:00:00"})
passo("tornata com'era", PRIMA)
passo("sbagliata", PRIMA, esito="errore", chi="Ada", commento="descritto: manca una virgola")
riscritte()
passo("cambiata di nuovo", ADESSO)
passo("tolta", "")
(raw / "rilettura.json").unlink()
passo("un altro giro", ADESSO, esito="ok", chi="Ada", nel_md=ADESSO, commento="", correzione=verifica.ALTRA_CORREZIONE)
print(json.dumps(visti))"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TORNA, str(QUI), str(Path(t) / "doc" / "_raw"), json.dumps(
        [["K1", "I grani sono stati asciugati pesati e messi in una cella frdda per giorni.", "descritto: manca una virgola"]])], capture_output=True,
        env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = r.stderr.decode("utf-8", "replace").strip()[-900:]
# errori, corretti dalla persona, da richiedere, estratti; l'esito della voce, se porta la frase di adesso, e se dice ancora che cosa non andava
bene = visti == {"cambiata": [0, 0, 1, 1, "", True, True], "ancora": [0, 0, 1, 1, "", True, True], "giusta": [0, 1, 0, 1, "ok", True, False],
                 "tornata com'era": [0, 0, 1, 1, "", False, False], "sbagliata": [1, 0, 0, 1, "errore", False, True], "cambiata di nuovo": [0, 0, 1, 1, "", True, True],
                 "tolta": [0, 0, 0, 0, "esclusa", True, True], "un altro giro": [0, 1, 0, 3, "ok", True, False]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un errore del campione la cui frase cambia per un'altra correzione non e' corretto da solo: la voce torna alla persona con la frase di adesso e "
      "le sue parole; detta giusta e' un errore trovato e corretto, e fa estrarre un altro giro dove il testo non e' riletto; se la frase torna com'era torna anche la voce")
if not bene:
    print("      " + str(visti))

# una voce che ha guardato l'assistente e' rivista come le altre, e si conta a parte: la riga dello stato dice quante ne ha
# guardate lui e quante una persona, e non da' a una persona cio' che non ha visto
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAMPIONE_PIENO.replace('"chi": "una persona"', '"chi": "assistente"'),
                        str(QUI), str(Path(t) / "doc" / "_raw")], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
r2, st_misto = stato_finto({"estratti": 3, "rivisti": 3, "errori": 0, "corretti": 0, "dall_assistente": 2, "errori_id": [],
                            "giudici_estratti": 1, "giudici_rivisti": 1, "giudici_errori": 0, "giudici_corretti": 0,
                            "giudici_dall_assistente": 1, "giudici_errori_id": []})
r3, st_persona = stato_finto({"estratti": 3, "rivisti": 3, "errori": 0, "corretti": 0, "dall_assistente": 0, "errori_id": []})
bene = (visto.get("rivisti") == 1 and visto.get("dall_assistente") == 1 and visto.get("errori") == 0
        and "Campione: 3 elementi confermati rivisti (2 dall'assistente, 1 da una persona), 0 errori." in (st_misto or {}).get("riga", "")
        and "1 riviste (1 dall'assistente, 0 da una persona), 0 errori." in st_misto["riga"] and st_misto["riga"].startswith("verificato")
        and "Campione: 3 elementi confermati rivisti, 0 errori." in (st_persona or {}).get("riga", ""))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una voce guardata dall'assistente si conta fra le riviste, e lo stato dice quante ne ha "
      "guardate lui e quante una persona")
if not bene:
    print("      " + str(visto) + " " + str(st_misto) + " " + str(st_persona) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Una voce del campione registrata come errore e legata alla correzione libera che lo sistema (controllo.py correggi
# --libera): conta fra gli errori corretti dalla persona quando pdf2md ha applicato quella correzione, e non piu' fra
# gli errori da studiare; una correzione ritirata, o non ancora applicata, la lascia un errore
GUIDA_CAMPIONE_LEGATO = GUIDA_CAMPIONE.replace(
    'csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";").writeheader()',
    'w = csv.DictWriter(h, fieldnames=verifica.Verifica.CAMPI_CAMPIONE, delimiter=";"); w.writeheader(); '
    'w.writerow({"id": "K1", "tipo": "frase", "pagina": 1, "riga": 1, "nel_md": "una frase sbagliata", '
    '"esito": "errore", "chi": "una persona", "quando": "", "commento": "sbagliato: una frase giusta", '
    '"correzione": "libera-abc"})')
legato = {}
for caso, libere, esito_l in (
        ("applicata", {"correzioni": [{"id": "libera-abc", "prima": "sbagliata", "dopo": "giusta"}]},
         {"applicate": ["libera-abc"], "non_applicate": []}),
        ("ritirata", {"correzioni": [{"id": "libera-abc", "prima": "sbagliata", "dopo": "giusta"}],
                      "ritirate": [{"id": "libera-abc", "chi": "una persona"}]},
         {"applicate": ["libera-abc"], "non_applicate": []}),
        ("non applicata", {"correzioni": [{"id": "libera-abc", "prima": "sbagliata", "dopo": "giusta"}]},
         {"applicate": [], "non_applicate": [{"id": "libera-abc", "motivo": "testo non trovato"}]}),
        ("poi «ok»", {"correzioni": [{"id": "libera-abc", "prima": "sbagliata", "dopo": "giusta"}]},
         {"applicate": ["libera-abc"], "non_applicate": []})):
    with tempfile.TemporaryDirectory() as t:
        raw = Path(t) / "doc" / "_raw"
        raw.mkdir(parents=True)
        (raw / "correzioni-libere.json").write_text(json.dumps(libere), encoding="utf-8")
        (raw / "correzioni-libere-esito.json").write_text(json.dumps(esito_l), encoding="utf-8")
        guida_l = (GUIDA_CAMPIONE_LEGATO.replace('"esito": "errore", "chi": "una persona"', '"esito": "ok", "chi": "una persona"')
                   if caso == "poi «ok»" else GUIDA_CAMPIONE_LEGATO)
        r = subprocess.run([sys.executable, "-I", "-B", "-c", guida_l, str(QUI), str(raw)],
                           capture_output=True,
                           env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
        with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
            righe_l = list(csv.DictReader(h, delimiter=";"))
    try:
        legato[caso] = (json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1]),
                        [(x["id"], x["esito"], x.get("correzione")) for x in righe_l if x["id"] == "K1"])
    except (ValueError, IndexError):
        legato[caso] = (None, r.stderr.decode("utf-8", "replace").strip()[-400:])
bene = (all(v[0] is not None for v in legato.values())
        and legato["applicata"][0]["corretti_dalla_persona"] == 1 and legato["applicata"][0]["errori"] == 0
        and all(legato[k][0]["corretti_dalla_persona"] == 0 and legato[k][0]["errori"] == 1
                for k in ("ritirata", "non applicata"))
        and legato["poi «ok»"][0]["corretti_dalla_persona"] == 0 and legato["poi «ok»"][0]["errori"] == 0
        and all(legato[k][1] == [("K1", "errore", "libera-abc")] for k in ("applicata", "ritirata", "non applicata"))
        and legato["poi «ok»"][1] == [("K1", "ok", "libera-abc")])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una voce del campione legata alla correzione libera che la sistema conta fra "
      "gli errori corretti dalla persona quando la correzione e' applicata, e resta un errore se e' ritirata o non "
      "applicata; cambiata poi in «ok» non conta piu' come errore corretto; la colonna della correzione resta nel "
      "campione riscritto")
if not bene:
    print("      " + str(legato))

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

# un punto che la persona tiene approvando il testo si chiude con la prova di quell'approvazione, davanti al commento che la riga porta: con il
# solo commento di prima il certificato direbbe un'altra prova, e tornare indietro non troverebbe la riga. Una riga riaperta non si richiude
# con la stessa approvazione, e con una venuta dopo si'
GUIDA_TENUTI = GUIDA_REGISTRO.split("with open(raw")[0] + r'''
DETTA = "problema descritto da Ada il 2026-01-01: manca un segno"
RIAPERTA = "annullato da Ada il 2026-01-03: ripensata (era \u00abok\u00bb di Ada, 2026-01-02; il commento era \u00ab{}\u00bb)"
commenti = {"P1": DETTA, "P2": RIAPERTA.format("testo approvato dalla persona, riscrittura 1, detto"), "P3": RIAPERTA.format("testo approvato dalla persona, riscrittura 2, detto"),
            "P4": RIAPERTA.format(DETTA), "P5": "", "P6": RIAPERTA.format("testo approvato dalla persona, riscrittura 12, detto")}
with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
    w.writeheader()
    w.writerows([{"id": i, "commento": c} for i, c in commenti.items()])
(raw / "riscritture.json").write_text(json.dumps({"fonte_dal": "2026-01-01", "riscritture": [
    {"n": 2, "chi": "Bea", "quando": "2026-01-04T10:00:00", "tenuti": {i: "nel PDF c'e' una virgola" for i in commenti}}]}), encoding="utf-8")
punti = [{"id": i, "tipo": "testo", "pagina": 1, "riga_md": 1, "pdf": "a", "md": "b", "c": "", "nota": "n", "proposta": None} for i in commenti]
finto = types.SimpleNamespace(raw=raw, suffisso="", punti=punti, REFUSO_L=verifica.Verifica.REFUSO_L,
                              CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=verifica.Verifica.CAMPI_REGISTRO)
visti = []
for giro in (1, 2):
    reg = verifica.Verifica.registro(finto)
    visti.append({i: [r["stato"], r["chi"], r["quando"], r["commento"].startswith("testo approvato dalla persona, riscrittura 2,"), r["commento"].endswith(commenti[i])]
                  for i, r in reg.items()})
print(json.dumps([visti[0] == visti[1], visti[0], reg["P1"]["commento"]]))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TENUTI, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
CHIUSO_T, APERTO_T = ["visto", "Bea", "2026-01-04", True, True], ["aperto", "", "", False, True]
bene = visto == [True, {"P1": CHIUSO_T, "P2": CHIUSO_T, "P3": APERTO_T, "P4": APERTO_T, "P5": CHIUSO_T, "P6": CHIUSO_T},
                 "testo approvato dalla persona, riscrittura 2, dopo che le e' stato detto: nel PDF c'e' una virgola · problema descritto da Ada il 2026-01-01: manca un segno"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un punto che la persona tiene porta la prova di quell'approvazione davanti al commento di prima, che resta intero, e un altro giro non la "
      "riscrive; riaperto, non si richiude con la stessa approvazione, e nemmeno se non si sa quale fosse; con una venuta dopo si'")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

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

# Una correzione scritta da una regola, che pdf2md non trova piu' perche' un'altra regola ha cambiato quel testo, e' superata: esce da se',
# senza tenere il documento in corso, e la sua riga del registro, che resta come storia, non la rimette. Restano fra le non applicate
# quella di una persona, quella dei giudici, e quella di una regola il cui testo c'e' piu' volte. Rientrano quella che ha ancora il suo
# punto, e quella che il .md porta gia', se il file delle correzioni si e' perso
GUIDA_SUPERATE = GUIDA_CORREZIONI.split("esiti = []")[0] + r'''
import collections
V = verifica.Verifica
CHI = {"R": V.CHI_REGOLA_SPAZIO_SEGNO, "G": V.CHI_REGOLA_SEGNO, "P": "Ada", "J": "giudici 3/3", "D": V.CHI_REGOLA_F}
def scrivi(quali):
    c = [{"id": i, "pagina": 1, "prima": f"gel {i} ,", "dopo": f"gel {i},", "chi": CHI[i], "origine": "registro"} for i in quali]
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": c}), encoding="utf-8")
    (raw / "correzioni-esito.json").write_text(json.dumps({"applicate": [], "non_applicate": [
        dict(x, motivo="testo trovato piu' volte" if x["id"] == "D" else "testo non trovato") for x in c]}), encoding="utf-8")
    return {x["id"]: dict(x, pagina="1", esito="correggi") for x in c}
def giro(registro, punti=()):
    f = types.SimpleNamespace(raw=raw, suffisso="", punti=list(punti), righe_simboli={}, stat=collections.Counter(), elementi=[],
                              confrontabili=set(), campione=lambda *_: {"estratti": 1, "rivisti": 1, "errori": 0, "corretti": 0})
    V.togli_le_superate(f)
    rientrate = [c["id"] for c in V.correzioni(f, registro)]
    leggi = lambda nome, voce: "".join(c["id"] for c in json.loads((raw / nome).read_text(encoding="utf-8"))[voce])
    return [leggi("correzioni.json", "correzioni"), leggi("correzioni-esito.json", "non_applicate"), rientrate, V.stato(f, registro)["riga"].startswith("verificato ")]
tutte = scrivi("RGPJD")
out = [giro(tutte), giro(tutte), giro(tutte, [{"id": "R", "pagina": 1, "blocco_md": None}])[:3]]
sola = scrivi("R")
out += [giro(sola), giro(sola)]
(raw / "correzioni.json").unlink()
(raw / "correzioni-esito.json").write_text(json.dumps({"applicate": ["R"], "non_applicate": []}), encoding="utf-8")
print(json.dumps(out + [giro(sola)]))
'''
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SUPERATE, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [["PJD", "PJD", [], False]] * 2 + [["PJDR", "PJD", ["R"]]] + [["", "", [], True]] * 2 + [["R", "", ["R"], True]]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una correzione di una regola che non trova piu' il suo testo esce da se' e non rientra dal registro, e il documento "
      "non resta in corso per lei; quelle di una persona e dei giudici, e una con piu' posti, restano da rivedere; una che ha il suo punto, o che il "
      ".md porta gia', rientra")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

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

# un testo riletto per intero non ha bisogno del campione, ma un errore che una persona vi ha trovato, e che nessuno ha corretto, sta nel
# .md: il documento non e' verificato finche' c'e'
RILETTO = {"paragrafi": 3, "letti": 3, "da_chiedere": 0, "dall_assistente": 3, "corretti": 0}
CAMPIONE_DI_PRIMA = {"estratti": 3, "rivisti": 1, "errori": 0, "corretti": 0, "errori_id": [], "giri": 1}
righe_r = {k: ((stato_finto({**CAMPIONE_DI_PRIMA, **x}, RILETTO)[1]) or {}).get("riga", "") for k, x in {
    "senza errori": {}, "corretto dalla persona": {"corretti_dalla_persona": 1}, "un errore": {"errori": 1, "errori_id": ["K7"]},
    "un errore dei giudici": {"giudici_estratti": 1, "giudici_rivisti": 1, "giudici_errori": 1, "giudici_errori_id": ["G7"]}, "da richiedere": {"da_richiedere": 2}}.items()}
a_meta = (stato_finto({**CAMPIONE_DI_PRIMA, "errori": 1, "errori_id": ["K7"]}, RILETTO | {"letti": 1, "dall_assistente": 1})[1] or {}).get("riga", "")
bene = (righe_r["senza errori"].startswith("verificato") and "Campione: 1 elementi confermati rivisti, 0 errori." in righe_r["senza errori"]
        and righe_r["corretto dalla persona"].startswith("verificato") and "1 errori trovati e corretti dalla persona" in righe_r["corretto dalla persona"]
        and righe_r["un errore"].startswith("in corso") and "0 punti da guardare, 1 errori trovati nel campione (da studiare: K7)" in righe_r["un errore"]
        and "testo da rileggere sulle pagine (1 paragrafi letti su 3), 1 errori trovati nel campione (da studiare: K7)" in a_meta
        and righe_r["da richiedere"].startswith("in corso") and "0 punti da guardare, 2 voci del campione da richiedere alla persona (" in righe_r["da richiedere"]
        and righe_r["un errore dei giudici"].startswith("in corso") and "1 errori trovati fra le chiusure dei giudici del campione (da studiare: G7)" in righe_r["un errore dei giudici"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "con il testo riletto per intero un errore del campione, o fra le chiusure dei giudici, che nessuno ha corretto, o una voce che aspetta di nuovo la persona, tiene il "
      "documento in corso, e la riga lo nomina, anche con la lettura a meta'; corretto, o senza errori, il documento e' verificato anche con il campione rivisto a meta'")
if not bene:
    print("      " + str(righe_r) + a_meta)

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
# lavora» manda ogni risposta al controllo in chat, e a mano nel registro niente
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
        and "nel controllo in chat" in visto.get("lavora", "") and "non si scrive a mano" in visto.get("lavora", ""))
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il rapporto dice quante sono le correzioni senza esito oltre le venti che nomina, "
      "e come si lavora manda ogni risposta al controllo in chat")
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
def solo_il_passaggio(self, righe, prima=None):
    if not any("anche" in c for c in righe.values()) and self.f.exists() and getattr(self, "_passato", False):
        raise persona.FuoriForma("ha il file di confronto confronto-registro.json che non si lascia sostituire (PermissionError)")
    self._passato = True
    return vero(self, righe, prima)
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
# un timbro scritto di traverso, che la lettura ottica sbaglia sempre allo stesso modo, e lo stesso testo scritto dritto
def timbro(dritto):
    global pg, parole, c, raw
    pg, c, raw = Pagina("Air Act Aim"), "dir dct dim", Path(sys.argv[2]) / f"timbro-{dritto}"
    pg.dritto, parole = [dritto] * len(pg.ch), [m.span() for m in re.finditer(r"\S+", "Air Act Aim")]
    raw.mkdir()
    return gira()["righe"]
uscita["timbro"] = [timbro(True), timbro(False)]
# lo strato di testo di una scansione: un segno al posto di una lettera, e lo stesso segno fuori dalle parole
def segno_letto(testo, ottica, nome):
    global pg, parole, c, raw
    pg, c, raw = Pagina(testo), ottica, Path(sys.argv[2]) / nome
    parole = [m.span() for m in re.finditer(r"\S+", testo)]
    pg.taglia, pg.base = [10.0] * len(testo), [100.0] * len(testo)
    raw.mkdir()
    return gira()["righe"]
uscita["segno"] = [segno_letto("regenerat~on sol~d gel", "regeneration solid gel", "dentro"), segno_letto("a ~ b ~ c", "a i b i c", "fuori")]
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
    # una lettera che la lettura ottica legge sempre in un altro modo vale quello; in una scritta di traverso non e' una prova
    "timbro": [{"U+0041": ["proposta", "d", ""]}, {}],
    # un segno che sta dentro le parole e' la lettera che la lettura ottica vi vede; fuori, la proposta e' il segno del PDF
    "segno": [{"U+007E": ["da decidere", "i", ""]}, {"U+007E": ["da decidere", "~", ""]}],
}
bene = r.returncode == 0 and visto == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un carattere privato che la seconda lettura legge con lo stesso testo in tutte le "
      "occorrenze diventa una proposta con quel testo e va in B; con letture diverse resta com'era; una conferma della "
      "persona non cambia; e con il carattere confermato il punto della legatura si chiude")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

# Un codice che dice gia' un carattere leggibile vale piu' della lettura ottica, che un carattere raro lo legge come quello comune che gli
# somiglia: una lettera greca e un segno delle formule non fanno una riga, un altro carattere raro la fa con il codice del PDF. Restano i
# font che mentono: i primi 256 codici, quelli privati o di controllo e le lettere che un testo non ha, smentiti da letture concordi
GUIDA_CODICI = r"""
import collections, json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica
C = collections.Counter
def pagina(pezzi):
    pg = types.SimpleNamespace(originale=[], taglia=[], base=[])
    for testo, taglia, base in pezzi:
        for c in testo: pg.originale.append(c); pg.taglia.append(taglia); pg.base.append(base)
    return pg
casi, pagine = json.loads(sys.argv[2])
print(json.dumps([[verifica.stato_del_simbolo(ch, sum(ottica.values()), C(ottica), C(formule), rovinato, *parole) for ch, ottica, formule, rovinato, *parole in casi],
                  [[n for n in range(len(pg.originale)) if verifica.in_una_parola(pg, n)] for pg in map(pagina, pagine)]]))
"""
# il carattere del PDF, che cosa ne leggono la lettura ottica e quella delle formule, se il PDF lo segna rovinato, la riga che ne esce, e
# quante volte sta dentro una parola, se e' un segno
CASI_CODICI = {
    "una greca letta come una cifra": ("δ", {"8": 40}, {}, False, None),
    "una greca letta come la latina che le somiglia, anche nelle formule": ("ν", {"v": 20}, {"v": 12}, False, None),
    "un segno delle formule letto come una lettera, anche nelle formule": ("∫", {"T": 3}, {"T": 2}, False, None),
    "un segno delle formule letto come un altro segno": ("≈", {"=": 4}, {}, False, None),
    "una lettera letta senza l'accento": ("é", {"e": 6}, {}, False, None),
    "una lettera che la lettura delle formule conferma": ("l", {"1": 5}, {"l": 3}, False, None),
    "una barra letta come la lettera che le somiglia": ("|", {"I": 6}, {}, False, None),
    "un grado letto come una lettera": ("°", {"o": 6}, {}, False, None),
    "un segno letto come una lettera che non gli somiglia": ("¢", {"e": 6}, {}, False, ["da decidere", "¢"]),
    "una lettera rara letta come una comune": ("ø", {"o": 6}, {}, False, ["da decidere", "ø"]),
    "una lettera su cui le due letture non concordano": ("A", {"d": 3}, {"x": 2}, False, ["da decidere", "A"]),
    "un segno al posto di una greca": ("/", {"φ": 6}, {}, False, ["da decidere", "φ"]),
    "una lettera che sta per una greca": ("D", {"Δ": 5}, {}, False, ["proposta", "Δ"]),
    "una lettera che sta per un segno": ("þ", {"+": 9}, {}, False, ["proposta", "+"]),
    "una frazione che sta per un segno": ("¼", {"=": 9}, {"=": 4}, False, ["proposta", "="]),
    "una lettera che questi testi non hanno": ("Ϫ", {"−": 9}, {}, False, ["proposta", "−"]),
    "una lettera che le letture smentiscono": ("A", {"d": 3}, {"d": 2}, False, ["proposta", "d"]),
    "un codice di controllo": ("\x03", {"°": 3}, {}, False, ["proposta", "°"]),
    "una greca che il PDF segna rovinata": ("δ", {"8": 3}, {}, True, ["proposta", "8"]),
    "un segno che nelle parole sta al posto di una lettera": ("~", {"i": 2}, {}, False, ["da decidere", "i"], 2),
    "una barra che nelle parole sta al posto di una lettera": ("|", {"l": 4}, {}, False, ["da decidere", "l"], 3),
    "un segno che nelle parole sta solo a volte": ("/", {"l": 4}, {}, False, ["da decidere", "/"], 2),
    "un segno che nelle parole la lettura ottica dice una cifra": ("~", {"8": 2}, {}, False, ["da decidere", "~"], 2),
    "una barra che sta quasi sempre fuori dalle parole": ("|", {"l": 4}, {}, False, None, 1),
    "un segno dentro le parole che la lettura delle formule conferma": ("~", {"i": 2}, {"~": 1}, False, None, 2)}
# le pagine, a pezzi con la grandezza e la linea di base, e i posti dei segni che stanno dentro una parola
PAGINE = {"in mezzo e in fondo a una parola": ([["regenerat~on et a/. gel", 10, 100]], [9, 17]), "fra una cifra e una lettera, e fra due spazi": ([["5/kg a / b", 10, 100]], []),
          "un valore assoluto": ([["of |x| and", 10, 100]], []), "una barra fra due lettere": ([["sa|t", 10, 100]], [2]),
          "il richiamo di un nome": ([["Neri", 10, 100], ["*", 7, 104], [" and Bea", 10, 100]], []), "una parola, e una lettera di un'altra riga": ([["gel", 10, 100], ["/", 10, 80]], [])}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CODICI, str(QUI), json.dumps([[[*c[:4], *c[5:]] for c in CASI_CODICI.values()], [p for p, _ in PAGINE.values()]])],
                   capture_output=True)
try:
    visto, posti_ = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto, posti_ = [""] * len(CASI_CODICI), [""] * len(PAGINE)
storti = {k: (a, c[4]) for (k, c), a in zip(CASI_CODICI.items(), visto) if a != c[4]} | {k: (a, c[1]) for (k, c), a in zip(PAGINE.items(), posti_) if a != c[1]}
ESITI.append(not storti)
print(("ok    " if not storti else "FALLITA ") + "un carattere leggibile del PDF non lo cambia una lettura ottica che ne dice un altro, e un font che mente si "
      "riconosce ancora: " + ", ".join([*CASI_CODICI, *PAGINE]))
if storti:
    print("      " + str(storti) + " " + r.stderr.decode("utf-8", "replace").strip()[-600:])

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
        self.originale, self.ch, self.font, self.err, self.inchiostro, self.dritto = list(testo), list(testo), ["F1"] * n, [False] * n, {}, [True] * n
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
    # una frase con due parole sbagliate ai due capi: il tratto fra la prima e l'ultima differenza e' tutta la frase,
    # ma le parole sono tante quante e ognuna corretta somiglia alla sua. E' una correzione. Una parola che entra o
    # esce, o che non somiglia, la lascia da richiedere; cosi' le frasi vicine con la stessa ossatura
    "due capi": c("Haet flux increases furthr.", "Heat flux increases further."),
    # un refuso conta solo in una parola di almeno quattro lettere: due parole corte differiscono quasi sempre per un
    # carattere, e la frase vicina che definisce un'altra variabile ha la stessa ossatura
    "due capi con una parola corta": c("Tbe heat flux increases furthr.", "The heat flux increases further."),
    "parole corte 1": c("where a is the gap.", "where b is the cap."),
    "parole corte 2": c("The cat sat on a mat.", "The bat sat in a hat."),
    "due capi e una parola in piu'": c("Tbe heat flux increases furthr.", "The heat flux increases even further."),
    "due capi e una parola diversa": c("Tbe heat flux increases furthr.", "The mass flux increases further."),
    "ossatura 1": c("The temperature of the wall is measured at the center of the plate.",
                    "The temperature of the fluid is computed at the edge of the channel."),
    "ossatura 2": c("The results are shown in the table below for all cases.",
                    "The results are given in the figure above for each case."),
    "ossatura 3": c("The pressure drop increases with the velocity of the fluid.",
                    "The pressure loss decreases with the viscosity of the oil."),
    "ossatura 4": c("The model was validated against the experimental data of the first series.",
                    "The model was compared against the numerical results of the second series."),
    "ossatura 5": c("Heat is transferred from the wall to the fluid by convection.",
                    "Mass is transported from the surface to the air by diffusion."),
    # i numeri vicini si somigliano come lettere, ma un anno o una misura diversi sono un'altra frase
    "numeri": c("In 2018 the rate was 0.25.", "In 2019 the rate was 0.35."),
    # i contrari si somigliano come i refusi, ma cambiano piu' di un carattere: un'altra frase parallela
    "contrari": c("The maximum temperature increases at the inlet.",
                  "The minimum temperature decreases at the outlet."),
    "un contrario solo e un refuso": c("Tbe heat flux increases furthr.", "The heat flux decreases further."),
    "lettere scambiate": c("Haet flux increases furhter.", "Heat flux increases further."),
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
        and casi.get("due capi") == ["correggi", "Haet flux increases furthr.", "Heat flux increases further."]
        and all(casi.get(k) == ["da richiedere", "il testo scritto cambia più di metà della frase segnata: può essere "
                                                 "un'altra frase del ritaglio"]
                for k in ("due capi e una parola in piu'", "due capi e una parola diversa", "ossatura 1",
                          "ossatura 2", "ossatura 3", "ossatura 4", "ossatura 5", "numeri", "contrari",
                          "un contrario solo e un refuso", "due capi con una parola corta", "parole corte 1",
                          "parole corte 2"))
        and casi.get("lettere scambiate") == ["correggi", "Haet flux increases furhter.",
                                              "Heat flux increases further."]
        and "giudici" in casi and casi["giudici"] is None
        and casi.get("frase di testo") == ["correggi", "composite", "compound"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il testo che la persona scrive al posto di una frase del campione corregge il "
      "solo tratto che cambia; il testo del .md e' un si'; un pezzo della frase esce dal campione; una formula si chiede di "
      "nuovo; la frase si confronta come la legge chi legge, e la risposta non toglie i segni del Markdown ne' raddoppia "
      "il testo che va oltre la frase; il testo di un'altra frase non diventa una correzione su questa, nemmeno con la stessa ossatura, mentre la stessa "
      "frase con due refusi ai due capi si', se ogni parola corretta differisce dalla sua di un carattere ed e' di almeno quattro lettere, e i "
      "contrari no; e ognuna "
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
        self.originale, self.ch, self.font, self.err, self.inchiostro, self.dritto = list(testo), list(testo), ["F1"] * n, [False] * n, {}, [True] * n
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
    "puntino del prodotto": ("the unit is W\u22c5m. Then we go on", "the unit is W\u00b7m Then we go on"),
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
    # la proposta rimette il segno e non cambia un carattere in un'altra forma dello stesso: il .md tiene i suoi
    "puntino del prodotto": [[PERSO.format(".", ""), "W\u00b7m Then we", "W\u00b7m. Then we"]],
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
for g in raw.glob("*registro*"):
    g.unlink()
for g in raw.glob("correzioni*"):
    g.unlink()
scrivi([])
# gli identificativi li da' unisci_punti, che scrivi() lancia prima del registro: due posti con lo stesso tratto restano due
f.unisci_punti()
nati = [p for p in f.punti if p["tipo"] == V.SPAZIO_PRIMA_DEL_SEGNO]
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
CHIUSO = ("the flux is high; then we go", "the flux is high , then we go")
chiusi = {}
for esito in ("ok", "originale", "correggi"):
    for g in raw.glob("*registro*"):
        g.unlink()
    primo = fisso(*CHIUSO)
    scrivi([{"id": V.id_punto(p), "esito": esito, "chi": "Persona Due", "quando": "2026-12-22",
             "prima": p["proposta"]["prima"], "dopo": p["proposta"]["dopo"]} for p in primo.punti if p["proposta"]])
    dopo = fisso(*CHIUSO)
    chiusi[esito] = [fissi(dopo), conti(dopo)]
uscita["chiusi"] = chiusi
# tre giri, come per la «ƒ»: il punto della lettura chiuso «ok»; la correzione della regola entra nel .md; al giro dopo
# il testo del punto e' cambiato, e torna aperto con un identificativo nuovo, perche' la persona lo riveda
for g in list(raw.glob("*registro*")) + list(raw.glob("correzioni*")):
    g.unlink()
giro1 = fisso(*CHIUSO)
giro1.unisci_punti()
vecchi = sorted(p["id"] for p in giro1.punti if p["tipo"] != V.SPAZIO_PRIMA_DEL_SEGNO)
scrivi([{"id": i, "esito": "ok", "chi": "Persona Due", "quando": "2026-12-22"} for i in vecchi])
giro2 = fisso(*CHIUSO)
giro2.unisci_punti()
reg2 = V.registro(giro2)
V.correzioni(giro2, reg2)
md2 = list(giro2.md)
pdf2md.applica_correzioni(md2, giro2.elementi, raw, "")
giro3 = fisso(CHIUSO[0], md2[0])
giro3.unisci_punti()
reg3 = V.registro(giro3)
nuovi = sorted(p["id"] for p in giro3.punti if p["tipo"] != V.SPAZIO_PRIMA_DEL_SEGNO)
uscita["torna aperto"] = [[reg2[i]["stato"] for i in vecchi], md2, bool(nuovi) and not set(nuovi) & set(vecchi),
                          [[reg3[i]["stato"], reg3[i]["esito"]] for i in nuovi], [reg3[i]["stato"] for i in vecchi]]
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
chiusi = visto.get("chiusi") or {}
bene = (chiusi.get("ok") == [[[0, 1, "high , then", "high, then", "regola", [12, 23]]], FISSA]
        and chiusi.get("originale") == chiusi.get("ok")
        and chiusi.get("correggi") == [[], LASCIA])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un punto sullo stesso tratto che il registro porta chiuso senza la sua correzione, "
      "«ok» o «originale», non tiene il posto alla regola dello spazio prima del segno: il punto della regola nasce; "
      "chiuso «correggi» lo tiene, e lo spazio lo prende la regola al giro dopo")
if not bene:
    print("      " + str(chiusi) + " " + coda_errore)
torna = visto.get("torna aperto") or []
bene = (len(torna) == 5 and torna[0] and set(torna[0]) == {"visto"} and torna[1] == ["the flux is high, then we go"]
        and torna[2] is True and len(torna[3]) >= 1 and torna[3] == [["aperto", ""]] * len(torna[3])
        and set(torna[4]) == {"chiuso"})
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "dopo che la correzione dello spazio entra nel .md, il punto chiuso «ok» sullo "
      "stesso tratto torna aperto con un identificativo nuovo, perche' la persona lo riveda, e la riga di prima resta "
      "come storia")
if not bene:
    print("      " + str(torna) + " " + coda_errore)

# La regola fissa della f con l'uncino: nel .md la «ƒ» si scrive «f», la lettera che il PDF disegna in corsivo. Il
# confronto dice uguali le due, e la regola apre per ogni posto un punto con la correzione, anche dove il PDF porta la
# «ƒ», anche per un blocco solo (solo_blocchi, la prova con gli errori inseriti); il tratto va dalla parola prima alla
# parola dopo, e due «ƒ» vicine sono un posto solo. Guarda il testo, le formule in linea, le tabelle e i blocchi di
# formula; non il codice, in linea o a blocco. Lascia il posto alla proposta di un altro punto sugli stessi caratteri -
# la lettura, lo spazio prima di una virgola - e lo prende al giro dopo. Il registro chiude il punto «correggi» con il
# nome della regola fissa, che conta fra le chiusure di una regola, la correzione arriva al .md nel posto giusto anche
# quando il suo prima si ripete, e una riga che porta gia' un commento, un nome o un esito della persona la regola non
# la chiude. La pagina del PDF e' finta, il confronto e' vero
assert "casi = {" in GUIDA_FISSA, "GUIDA_F prende la testa di GUIDA_FISSA, fino a «casi = {»"
GUIDA_F = GUIDA_FISSA.split("casi = {")[0] + r"""
def con_f(f):
    return [[p["blocco_md"], p["pagina"], (p["proposta"] or {}).get("prima"), (p["proposta"] or {}).get("dopo"),
             (p["proposta"] or {}).get("origine"), p.get("posto_md")] for p in f.punti if p["tipo"] == V.F_CON_UNCINO]
def gli_altri(f):
    return sorted([p["tipo"], (p["proposta"] or {}).get("prima")] for p in f.punti if p["tipo"] != V.F_CON_UNCINO)
def conti_f(f):
    return {k: v for k, v in f.stat.items() if "uncino" in k}
casi = {
    "f nel PDF": ("Friction factor f for the pipe", "Friction factor \u0192 for the pipe"),
    "f con l'uncino anche nel PDF": ("Friction factor \u0192 for the pipe", "Friction factor \u0192 for the pipe"),
    "in una formula in linea": ("the loss p = f L here", "the loss $p = \u0192 L$ here"),
    "due vicine": ("f and f here", "\u0192 and \u0192 here"),
    "nel codice in linea": ("use f(x) here", "use `\u0192(x)` here"),
    "proposta della lettura sullo stesso tratto": ("the flux is high here now", "the \u0192lux is hihg here now"),
    "spazio prima della virgola sullo stesso tratto": ("the factor f, then", "the factor \u0192 , then"),
}
uscita = {"casi": {k: [con_f(f), gli_altri(f), conti_f(f)] for k, v in casi.items() for f in [fisso(*v)]}}
blocchi = {}
for nome, pdf, md, tipo in (("formula", "p = f L", "$$p = \u0192 L$$", "formula"), ("codice", "y = f(x)", "y = \u0192(x)", "codice"),
                            ("tabella", "a b \u0192 x", "| a | b |\n|---|---|\n| \u0192 | x |", "tabella")):
    f = fisso(pdf, md, [tipo], gira=False)
    f.f_con_uncino(f.gruppi[0])
    blocchi[nome] = con_f(f)
uscita["blocchi"] = blocchi
TESTO = "the factor \u0192 for the first case holds, and it is then changed to the factor \u0192 for the other cases"
f = fisso(TESTO.replace("\u0192", "f"), TESTO)
for g in raw.glob("*registro*"):
    g.unlink()
for g in raw.glob("correzioni*"):
    g.unlink()
scrivi([])
# gli identificativi li da' unisci_punti, che scrivi() lancia prima del registro: due «ƒ» con lo stesso tratto restano due
f.unisci_punti()
nati = [p for p in f.punti if p["tipo"] == V.F_CON_UNCINO]
reg = V.registro(f)
V.correzioni(f, reg)
dati = json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))
blocchi = list(f.md)
pdf2md.applica_correzioni(blocchi, f.elementi, raw, "")
uscita["fino al .md"] = [len(nati), len({p["id"] for p in nati}),
                         [[reg[p["id"]]["stato"], nel_file(p["id"])["esito"], nel_file(p["id"])["chi"],
                           nel_file(p["id"])["commento"]] for p in nati],
                         sorted([c["prima"], c["dopo"], c["chi"], c["origine"], bool(c.get("intorno"))] for c in dati["correzioni"]),
                         blocchi, verifica.chiuso_da_regola(V.CHI_REGOLA_F)]
i = nati[0]["id"]
toccate = {}
for nome, riga in (("commento", {"commento": "la voglio con l'uncino"}), ("nome", {"chi": "Persona Due"}),
                   ("esito", {"esito": "ok", "chi": "Persona Due"})):
    for g in raw.glob("*registro*"):
        g.unlink()
    scrivi([dict(riga, id=i)])
    reg = V.registro(f)
    toccate[nome] = [reg[i]["stato"], nel_file(i)["esito"], nel_file(i)["chi"]]
uscita["righe toccate"] = toccate
uscita["chi"] = V.CHI_REGOLA_F
# un punto della lettura sullo stesso tratto, chiuso da una persona senza la sua correzione: rinasce uguale a ogni giro, e
# la regola non gli cede il posto; chiuso «correggi», il posto lo tiene, e la «ƒ» la prende la regola al giro dopo
CHIUSO = ("the flux is high here now", "the \u0192lux is hihg here now")
chiusi = {}
for esito in ("ok", "originale", "correggi"):
    for g in raw.glob("*registro*"):
        g.unlink()
    primo = fisso(*CHIUSO)
    scrivi([{"id": V.id_punto(p), "esito": esito, "chi": "Persona Due", "quando": "2026-12-22",
             "prima": p["proposta"]["prima"], "dopo": p["proposta"]["dopo"]} for p in primo.punti if p["proposta"]])
    dopo = fisso(*CHIUSO)
    chiusi[esito] = [con_f(dopo), conti_f(dopo)]
uscita["chiusi"] = chiusi
# tre giri: i punti della lettura chiusi «ok»; la correzione della regola entra nel .md; al giro dopo il testo di quei
# punti e' cambiato, e tornano aperti con un identificativo nuovo, perche' la persona li riveda
for g in list(raw.glob("*registro*")) + list(raw.glob("correzioni*")):
    g.unlink()
giro1 = fisso(*CHIUSO)
giro1.unisci_punti()
vecchi = sorted(p["id"] for p in giro1.punti if p["tipo"] != V.F_CON_UNCINO)
scrivi([{"id": i, "esito": "ok", "chi": "Persona Due", "quando": "2026-12-22"} for i in vecchi])
giro2 = fisso(*CHIUSO)
giro2.unisci_punti()
reg2 = V.registro(giro2)
V.correzioni(giro2, reg2)
md2 = list(giro2.md)
pdf2md.applica_correzioni(md2, giro2.elementi, raw, "")
giro3 = fisso(CHIUSO[0], md2[0])
giro3.unisci_punti()
reg3 = V.registro(giro3)
nuovi = sorted(p["id"] for p in giro3.punti if p["tipo"] != V.F_CON_UNCINO)
uscita["torna aperto"] = [[reg2[i]["stato"] for i in vecchi], md2, bool(nuovi) and not set(nuovi) & set(vecchi),
                          [[reg3[i]["stato"], reg3[i]["esito"]] for i in nuovi], [reg3[i]["stato"] for i in vecchi]]
print(json.dumps(uscita))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_F, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
coda_errore = r.stderr.decode("utf-8", "replace").strip()[-600:]
casi = visto.get("casi") or {}
FISSA_F = {"f con l'uncino, con la correzione della regola fissa": 1}
LASCIA_F = {"f con l'uncino: resta alla proposta di un altro punto sullo stesso tratto": 1}
bene = (r.returncode == 0
        and casi.get("f nel PDF") == [[[0, 1, "factor \u0192 for", "factor f for", "regola", [9, 21]]], [], FISSA_F]
        and casi.get("f con l'uncino anche nel PDF") == casi.get("f nel PDF")
        and casi.get("in una formula in linea") == [[[0, 1, "= \u0192 L$", "= f L$", "regola", [12, 18]]], [], FISSA_F]
        and casi.get("due vicine") == [[[0, 1, "\u0192 and \u0192 here", "f and f here", "regola", [0, 12]]], [], FISSA_F]
        and casi.get("nel codice in linea") == [[], [], {}])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una «ƒ» del .md nasce con la correzione della regola fissa che la scrive «f», "
      "anche dove il PDF porta la «ƒ», anche in una formula in linea e sul blocco solo; due vicine sono un posto solo, e "
      "nel codice in linea resta")
if not bene:
    print("      " + str({k: casi.get(k) for k in list(casi)[:5]}) + " " + coda_errore)
bene = (casi.get("proposta della lettura sullo stesso tratto") == [
            [], [["testo", "hihg here now"], ["testo", "is hihg here"]], LASCIA_F]
        and casi.get("spazio prima della virgola sullo stesso tratto") == [
            [], [["spazio prima della virgola o del punto", "\u0192 , then"]], LASCIA_F])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la regola della «ƒ» lascia il posto alla proposta di un altro punto sugli stessi "
      "caratteri - la lettura, lo spazio prima di una virgola -, una correzione sola per tratto")
if not bene:
    print("      " + str({k: casi.get(k) for k in list(casi)[5:]}) + " " + coda_errore)
bene = visto.get("blocchi") == {"formula": [[0, 1, "= \u0192 L$$", "= f L$$", "regola", [4, 11]]], "codice": [],
                                "tabella": [[0, 1, "| \u0192 |", "| f |", "regola", [20, 25]]]}
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "la regola della «ƒ» guarda i blocchi di formula e le celle di una tabella, non i "
      "blocchi di codice")
if not bene:
    print("      " + str(visto.get("blocchi")) + " " + coda_errore)
chi = visto.get("chi")
COMMENTO_F = ("regola fissa: nel .md la «ƒ» si scrive «f», la lettera che il PDF disegna in corsivo e che il suo strato "
              "di testo porta")
bene = (chi == "regola fissa: ƒ diventa f"
        and visto.get("fino al .md") == [
            2, 2, [["visto", "correggi", chi, COMMENTO_F]] * 2,
            [["factor \u0192 for", "factor f for", chi, "registro", True]] * 2,
            ["the factor f for the first case holds, and it is then changed to the factor f for the other cases"], True]
        and visto.get("righe toccate") == {"commento": ["aperto", "", ""], "nome": ["aperto", "", "Persona Due"],
                                           "esito": ["visto", "ok", "Persona Due"]})
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il registro chiude il punto della «ƒ» «correggi» con il nome della regola fissa, "
      "che conta fra le chiusure di una regola, la «f» arriva al .md nel posto giusto anche quando il prima si ripete, e "
      "una riga che porta gia' un commento, un nome o un esito della persona la regola non la chiude")
if not bene:
    print("      " + str(visto.get("fino al .md")) + " " + str(visto.get("righe toccate")) + " " + coda_errore)
chiusi = visto.get("chiusi") or {}
bene = (chiusi.get("ok") == [[[0, 1, "the \u0192lux is", "the flux is", "regola", [0, 11]]], FISSA_F]
        and chiusi.get("originale") == chiusi.get("ok")
        and chiusi.get("correggi") == [[], LASCIA_F])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un punto sullo stesso tratto che il registro porta chiuso senza la sua correzione, "
      "«ok» o «originale», non tiene il posto alla regola della «ƒ»: il punto della regola nasce; chiuso «correggi» lo "
      "tiene, e la «ƒ» la prende la regola al giro dopo")
if not bene:
    print("      " + str(chiusi) + " " + coda_errore)
torna = visto.get("torna aperto") or []
bene = (torna[:2] == [["visto", "visto"], ["the flux is hihg here now"]] and torna[2] is True
        and torna[3] == [["aperto", ""]] * len(torna[3]) and len(torna[3]) >= 1 and torna[4] == ["chiuso", "chiuso"])
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "dopo che la correzione della «ƒ» entra nel .md, i punti chiusi «ok» sullo stesso "
      "tratto tornano aperti con un identificativo nuovo, perche' la persona li riveda, e le righe di prima restano come "
      "storia")
if not bene:
    print("      " + str(torna) + " " + coda_errore)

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
# di testo porta una formula; la lettura C, in ordine, dice quale «v» e' la «ν». Senza la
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

# ---- i caratteri del PDF che un punto porta, i pezzi di una parentesi alta, gli accenti, i pedici fuori dalla loro zona
TRE_REGOLE = r"""
import json, re, sys, types
for nome in ("pypdfium2", "pypdfium2.raw"):
    sys.modules[nome] = types.ModuleType(nome)
sys.modules["pypdfium2"].raw = sys.modules["pypdfium2.raw"]
sys.path.insert(0, sys.argv[1])
import verifica
esiti = []


def passata(nome, bene, dettaglio):
    esiti.append([nome, bool(bene), dettaglio])


P = verifica.posti_dei_soli
passata("posti_dei_soli: due rimandi accanto a un esponente con le stesse cifre stanno dove i caratteri sono di fila; due indici che "
        "mancano sono gli indici, e non il coefficiente con le stesse cifre; due lettere lontane, dove il .md ne ha altre; un "
        "carattere che c'e' piu' volte di quante ne mancano, accanto o lontano, resta in dubbio, e non si indica",
        P("gg12\u03c4\u03c641,42", "\u03c4g\u03c6g12", ",1244") == [6, 7, 8, 9, 10] and P("rp\u03c6l", "rp\u03c61", "l") == [3]
        and P("Dl\u03c1l", "D1\u03c11\u03bd", "ll") == [1, 3] and P("abab", "abab", "") == []
        and P("12x1y2", "12xy", "12") == [3, 5] and P("x1y1", "1xy", "1") == [] and P("aa", "a", "a") == [],
        str([P("aa", "a", "a"), P("12x1y2", "12xy", "12"), P("x1y1", "1xy", "1"), P("Dl\u03c1l", "D1\u03c11\u03bd", "ll")]))
L = [("y", "base", 0, None), ("x", "base", 1, None), ("2", "sub", 2, 1), ("n", "sup", 3, 1), ("z", "base", 4, None)]
passata("il carattere di un punto di livello e' il pedice o l'apice che cambia, e non la lettera che lo porta; una lettera che cambia "
        "lei di livello e' lei",
        verifica.posti_del_livello(L, 1, "2", "sub") == [2] and verifica.posti_del_livello(L, 1, "n", "sup") == [3]
        and verifica.posti_del_livello(L, 4, "z", "base") == [4]
        and verifica.confronta_livelli([("y", "base", 0, None), ("x", "base", 1, None), ("2", "sub", 2, 1), ("z", "base", 3, None)],
                                       [("y", "base", None), ("x", "base", None), ("2", "sup", 1), ("z", "base", None)])
        == [(1, "2", "sub", "sup")], "")


class PaginaDisposta(verifica.Pagina):
    # una pagina con i caratteri disposti a mano: (carattere, font, origine x, base, corpo, basso, alto, dritto)
    def __init__(self, car):
        self.ch = [x[0] for x in car]
        self.font = [x[1] for x in car]
        self.orx, self.base = [x[2] for x in car], [x[3] for x in car]
        self.taglia, self.dritto = [x[4] for x in car], [x[7] for x in car]
        self.scatole, self.numero = [(x[2], x[5], x[2] + 3, x[6]) for x in car], range(len(car))
        self.w, self.h = 600, 800
        self.cx, self.cy = [(x[2] + 2) / 600 for x in car], [1 - (x[5] + x[6]) / 1600 for x in car]
        self.pile = self.pezzi_di_delimitatore(types.SimpleNamespace(get_charbox=lambda i, loose: self.scatole[i]))
        self.pezzi = {i for p in self.pile for i in p}


def pila(testo, font="M2", x=118.4, da=282.2, alto=4.0, passo=2.7, dritto=True):
    # caratteri uno sotto l'altro: alti «alto», ogni quanto «passo»; con il passo minore dell'altezza si toccano
    return [(ch, font, x, da - alto - k * passo, 10.0, da - alto - k * passo, da - k * passo, dritto)
            for k, ch in enumerate(testo)]


def presi(car):
    pg = PaginaDisposta(car)
    return "".join(pg.ch[i] for i in sorted(pg.pezzi))


in_riga = [(ch, "T", 50 + 5 * k, 500.0, 10.0, 500.0, 507.0, True) for k, ch in enumerate("the ijk of 2222")]
passata("i pezzi di una parentesi alta, impilati senza vuoto con la stessa origine, si riconoscono in un font qualunque, con il "
        "corpo ripetuto o no; non lo sono due caratteri soli, tre cifre in colonna con il vuoto fra le righe, una scritta di "
        "traverso, tre caratteri con origini diverse, una pila di lettere che la pagina porta soprattutto altrove, ne' una con "
        "una lettera fuori dall'ASCII",
        presi(pila("ijjjk") + in_riga) == "ijjjk" and presi(pila("8<:", "AdvP")) == "8<:" and presi(pila("ij")) == ""
        and presi(pila("222", "H", alto=7.0, passo=8.0)) == "" and presi(pila("ownload", "T9", dritto=False)) == ""
        and presi([(ch, "M2", 118 + 2 * k, 270 - 2.7 * k, 10.0, 270 - 2.7 * k, 274 - 2.7 * k, True)
                   for k, ch in enumerate("ijk")]) == ""
        and presi(pila("222", "T") + in_riga) == "" and presi(pila("mN\u03c9", "G")) == "", presi(pila("ijjjk") + in_riga))

passata("due parentesi alte nella stessa colonna, una sotto l'altra, sono due pile: di una barra a pezzi ne resta una per pila",
        [len(p) for p in PaginaDisposta(pila("|||") + pila("|||", da=200)).pile] == [3, 3], "")


def accento(testo, sopra):
    # «sopra» dice di quale lettera, per indice, l'accento di quel posto ha la stessa posizione
    pg = object.__new__(verifica.Pagina)
    n = len(testo)
    pg.ch = list(testo)
    pg.x0, pg.x1 = [0.01 * k for k in range(n)], [0.01 * k + 0.009 for k in range(n)]
    for i, j in sopra.items():
        pg.x0[i], pg.x1[i] = pg.x0[j] + 0.002, pg.x1[j] - 0.002
    pg.cy, pg.alt = [0.5] * n, [0.012] * n
    return pg


passata("una lettera con l'accento che il PDF scrive a parte, prima o dopo di lei, e' la lettera accentata che la pagina mostra, "
        "anche con la i senza punto; un accento stampato altrove, come un apostrofo, o che non fa una lettera sola, la lascia com'e'",
        accento("Milosevi\u00b4c", {8: 9}).con_l_accento(9) == "\u0107" and accento("Fro\u00a8ba", {3: 2}).con_l_accento(2) == "\u00f6"
        and accento("Mar\u00b4\u0131a", {3: 4}).con_l_accento(4) == "\u00ed" and accento("Pierr`es", {5: 6}).con_l_accento(6) == "\u00e8"
        and accento("Fisher\u00b4s", {}).con_l_accento(7) == "s" and accento("x\u02dbt", {1: 2}).con_l_accento(2) == "t",
        str([accento("Milosevi\u00b4c", {8: 9}).con_l_accento(9), accento("Mar\u00b4\u0131a", {3: 4}).con_l_accento(4)]))


# un pedice che cade nella zona di sotto, e il numero di una formula persa
class PaginaZone(PaginaDisposta):
    def __init__(self, car):
        super().__init__([(ch, "T", x, b, corpo, b, b + corpo, True) for ch, x, b, corpo in car])
        self.originale, self.legature, self.tradotti, self.refusi_l, self.err, self.inchiostro = list(self.ch), {}, set(), [], [False] * len(car), {}
        self.x0 = [x[1] / 600 for x in car]
        self.x1 = [(x[1] + 0.5 * x[3]) / 600 for x in car]
        self.alt = [1.2 * x[3] / 800 for x in car]
        self.cy = [1 - (x[2] + 0.3 * x[3]) / 800 for x in car]


def righe(*r):
    return [(ch, x + 5 * k, b, 10) for testo, x, b in r for k, ch in enumerate(testo)]


pedice = PaginaZone(righe(("dH", 100, 400)) + [("s", 110, 396, 7)] + righe((" valori", 113, 400), ("sotto", 100, 380)))
taglio = 1 - 400 / 800   # fra il centro della riga e quello del pedice
zone = {("su", None): {"bbox": [0, 0.3, 1, taglio - verifica.TOL_DENTRO], "tipo": "text"},
        ("giu", None): {"bbox": [0, taglio + 0.0001, 1, 0.9], "tipo": "text"}}
dentro = verifica.assegna_a(pedice, zone)[0]
solo_s = PaginaZone(righe(("ab", 100, 400), ("s", 300, 390), ("cd", 110, 400)))
dentro_s = verifica.assegna_a(solo_s, zone)[0]
passata("un pedice dell'ultima riga di un paragrafo, il cui centro cade nella zona di sotto, resta con le lettere che ha accanto; una "
        "lettera lontana dai suoi vicini nel file resta dov'e' stampata",
        "".join(pedice.ch[n] for n in dentro[("su", None)]) == "dHsvalori"
        and "".join(pedice.ch[n] for n in dentro[("giu", None)]) == "sotto"
        and "s" in "".join(solo_s.ch[n] for n in dentro_s[("giu", None)]), str(dentro))

f = object.__new__(verifica.Verifica)
pagine = {0: PaginaZone(righe(("vol. 6(8)", 100, 700), ("(8) (2006)", 100, 650), ("x = y", 200, 600), ("(8)", 500, 600))),
          1: PaginaZone(righe(("(9)", 500, 600))), 2: PaginaZone(righe(("(9)", 500, 500)))}
f.__dict__.update(mappa={"pagine": [0, 1, 2]}, pagina=lambda p: pagine[p])
passata("il numero di una formula che il .md ha perso si trova nel PDF fra parentesi in fondo a una riga, e non nel fascicolo di una "
        "rivista ne' davanti ad altro testo; un numero che sta in due posti, o in nessuno, non si indica",
        f.posto_del_numero("formule", ["8"])[0] == 0
        and [pagine[0].x0[n] > 0.8 for n in f.posto_del_numero("formule", ["8"])[1]] == [True] * 3
        and f.posto_del_numero("formule", ["9"]) == (None, []) and f.posto_del_numero("formule", ["7"]) == (None, [])
        and f.posto_del_numero("formule", ["7", "8"])[0] == 0, str(f.posto_del_numero("formule", ["8"])))
# la colonna accanto comincia a due centesimi di pagina dal numero; una formula citata nel testo; le parentesi di un font di formule
colonne = {0: PaginaZone(righe(("using Eq. (19) [5]", 60, 700), ("x = y", 60, 600), ("(19)", 280, 600), ("other", 312, 600),
                               ("as Eq. (30) shows", 60, 500), ("z = 1", 60, 400), ("\u00f021\u00de", 280, 400)))}
h = object.__new__(verifica.Verifica)
h.__dict__.update(mappa={"pagine": [0]}, pagina=lambda p: colonne[p])
riga_di = lambda x: round(800 * (1 - colonne[0].cy[x]) - 3) if x is not None else None
trovati = [riga_di((h.posto_del_numero("formule", [n])[1] or [None])[0]) for n in ("19", "30", "21", "22")]
passata("il numero di una formula si trova anche con la colonna accanto a due centesimi di pagina, e con le parentesi scritte con i codici "
        "di un font di formule; senza il suo posto, dove il testo la cita",
        trovati == [600, 500, 400, None], str(trovati))
# due formule con lo stesso numero, che capita, e una voce di elenco con quel numero da solo sulla riga
doppie = {0: PaginaZone(righe(("(5)", 60, 700), ("a = b", 60, 600), ("(5)", 280, 600), ("c = d", 60, 500), ("(5)", 280, 500)))}
d5 = object.__new__(verifica.Verifica)
d5.__dict__.update(mappa={"pagine": [0]}, pagina=lambda p: doppie[p])
passata("di due formule con lo stesso numero si mostra la prima, e non il numero di un elenco",
        [round(800 * (1 - doppie[0].cy[n]) - 3) for n in d5.posto_del_numero("formule", ["5"])[1]] == [600] * 3
        and d5.segno_del_numero("formule", ["4", "5"], [])["numero"] == "5", str(d5.posto_del_numero("formule", ["5"])))
vicini = h.segno_del_numero("formule", ["22"], h.i_piu_vicini("22", ["2", "19", "21", "3.21"]))
passata("di un numero che il PDF non porta il ritaglio segna in giallo il piu' vicino della serie, e lo dice; di uno che il PDF porta, quello",
        vicini.get("vicino") == "21" and "caratteri" not in vicini and len(vicini["giallo"]) == 4
        and "vicino" not in h.segno_del_numero("formule", ["19"], ["21"]) and h.segno_del_numero("formule", ["22"], ["23"]) == {}
        and h.i_piu_vicini("3.2", ["3.1", "3.3", "4.2", "2"]) == ["3.1", "3.3"], str(vicini))


def serie_di(numeri):
    h.__dict__.update(punti=[], stat=collections.Counter(), suffisso="", pagine_c={})
    h.serie("formule", numeri)
    return [(p["md"], (p.get("segno") or {}).get("vicino"), riga_di(((p.get("segno") or {}).get("caratteri") or [None])[0])) for p in h.punti]


import collections
passata("una serie che non comincia da 1, o che ha un buco, mostra sempre un posto del PDF, se la pagina porta un numero della serie",
        serie_di(["20", "21"])[0][:2] == ("20", None) and serie_di(["20", "21"])[0][2] == 600
        and serie_di([str(n) for n in range(1, 22) if n != 19]) == [("19", None, 600)]
        and serie_di([str(n) for n in range(1, 22) if n != 20]) == [("20", "19", None)],
        str([serie_di(["20", "21"]), serie_di([str(n) for n in range(1, 22) if n != 20])]))
didascalie = {0: PaginaZone(righe(("as Table 4 shows, and Table 5 too", 100, 700))),
              1: PaginaZone(righe(("Table 41", 100, 650), ("Table 4", 100, 600), ("the caption", 100, 588),
                                  ("Table 7 shows", 100, 500), ("Table 7. Data", 100, 400)))}
g = object.__new__(verifica.Verifica)
g.__dict__.update(mappa={"pagine": [0, 1]}, pagina=lambda p: didascalie[p])


def letto(nome, n):
    p, ks = g.posto_del_numero(nome, [n])
    return p, "".join(didascalie[p].ch[k] for k in ks) if ks else ""


passata("una tabella che il .md ha perso si mostra alla sua didascalia, in testa a una riga, e non dove il testo la cita ne' in un'altra "
        "che comincia con lo stesso numero; senza didascalia, dove il testo la cita; una che il PDF non porta, da nessuna parte",
        letto("tabelle", "4") == (1, "Table4") and letto("tabelle", "5") == (0, "Table5") and letto("tabelle", "6") == (None, "")
        and letto("figure", "4") == (None, "")
        and round(1 - didascalie[1].cy[g.posto_del_numero("tabelle", ["7"])[1][0]], 2) == round(403 / 800, 2), str([letto("tabelle", "4"), letto("tabelle", "5")]))


import collections, tempfile
from pathlib import Path


class Foglio:
    # la pagina disegnata, bianca, con le macchie date: di ognuna sinistra, base, destra e cima, in punti dal basso
    size = (600, 800)

    def __init__(self, macchie=()):
        self.macchie = [(a, 800 - d, c, 800 - b) for a, b, c, d in macchie]

    def convert(self, _):
        return self

    def crop(self, b):
        self.width, self.height = b[2] - b[0], b[3] - b[1]
        scuri = sum(max(0, min(c, b[2]) - max(a, b[0])) * max(0, min(d, b[3]) - max(s, b[1])) for a, s, c, d in self.macchie)
        return types.SimpleNamespace(width=self.width, height=self.height, save=lambda g: None, getdata=lambda: [0] * round(scuri) + [255] * round(self.width * self.height - scuri))


def confronta(car, md, tradotti=None, tipo="testo", altrove=0, macchie=(), simboli="", origine=0):
    # un blocco solo, di testo o una formula a parte, su una pagina disposta a mano: i punti che il confronto vero apre. tradotti: i
    # caratteri che la tabella dei simboli ha gia' tradotto, con il loro valore; altrove: quanti, in fondo, sono di un altro blocco; macchie:
    # cio' che la pagina stampa e lo strato di testo non dice; simboli: i segni scritti con un altro font; origine: da quale altezza del foglio comincia
    # la parte che si vede; md puo' essere di piu' blocchi
    pg, md = PaginaZone(car), [md] if isinstance(md, str) else md
    pg.y_or, pg.base = origine, [b + origine for b in pg.base]
    pg.font = ["S" if c in simboli else x for c, x in zip(pg.ch, pg.font)]
    for n, x in (tradotti or {}).items():
        pg.ch[n] = x
        pg.tradotti.add(n)
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(md=md, elementi=[{"tipo": tipo, "fonti": [{"p": 0, "i": 0, "s": None}]} for _ in md], mappa={"pagine": [0]},
                      pagine_c={}, lettura_c={}, stat=collections.Counter(), ignoti=collections.Counter(), indizi=[], punti=[],
                      solo_riga=None, riga=[*range(1, len(md) + 1)], suffisso="", righe_simboli={}, presenti_simboli=set(),
                      gruppi=[{"md": [*range(len(md))], "zone": [(0, 0, None)]}],
                      assegnati={0: ({(0, None): [k for k, x in enumerate(pg.ch[:len(pg.ch) - altrove]) if x.strip()]}, [])})
    f.pagina, f.assegna = lambda p: pg, lambda p: f.assegnati[0]
    f.foglie = lambda p: {(0, None): {"bbox": [0.1, 0.1, 0.9, 0.9], "tipo": "text", "padre": None, "blocco": {}}}
    f.doc = [types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: Foglio(macchie)))]
    (f.gruppo_formula if tipo == "formula" else f.gruppo_testo)(f.gruppi[0], f.assegnati)
    return f, pg


def segnati(car, md):
    f, pg = confronta(car, md)
    return [(p["tipo"], [(pg.ch[n], n) for n in (p.get("segno") or {}).get("caratteri", [])]) for p in f.punti]


frase = "weight, as Dl, which"
virgola = segnati(righe((frase, 100, 500)), "weight, as Dl which")
con_accento = PaginaZone(righe(("Risti", 100, 500)) + [("\u00b4", 125.5, 500, 8)] + righe(("c ha", 125, 500)))
passata("il confronto vero da' al punto la virgola che manca, e non quella che c'e'; una lettera di cui il PDF scrive l'accento a "
        "parte non apre un punto, e una lettera diversa si'; lo stesso testo non ne apre nessuno",
        virgola == [("punteggiatura", [(",", frase.rindex(","))])]
        and segnati([(ch, 100 + 5 * k, 500, 10) for k, ch in enumerate("Risti")] + [("\u00b4", 125.5, 500, 8)]
                    + [(ch, 125 + 5 * k, 500, 10) for k, ch in enumerate("c ha")], "Risti\u0107 ha") == []
        and [x[0] for x in segnati(righe(("Ristic ha", 100, 500)), "Risti\u0107 ha")] == ["testo"]
        and segnati(righe((frase, 100, 500)), frase) == [], str(virgola))

with tempfile.TemporaryDirectory() as t:
    f, pg = confronta(righe((frase, 100, 500)), "weight, as Dl which")
    f.raw = Path(t)
    (f.raw / "verifica-ritagli").mkdir()
    # di un giro di prima: un punto di oggi che allora aveva un altro carattere, e uno che non c'e' piu'
    for p in f.punti:
        p["id"] = verifica.Verifica.id_punto(p)
    uno = dict(f.punti[0], id="SENZA")
    uno.pop("segno")
    f.punti.append(uno)
    (f.raw / "verifica-ritagli" / verifica.SEGNI_DEI_PUNTI).write_text(json.dumps(
        {"SENZA": {"pagina": 1, "caratteri": [[0, "w"]], "posto": None}, "VECCHIO": {"pagina": 1, "caratteri": [], "posto": None}}))
    (f.raw / "registro.csv").write_text(";".join(verifica.persona.CAMPI_REGISTRO) + "\n", encoding="utf-8-sig")
    quale = f.punti[0]["id"]
    f.ritagli()
    scritti = json.loads((f.raw / "verifica-ritagli" / verifica.SEGNI_DEI_PUNTI).read_text())
passata("la verifica scrive accanto ai ritagli i caratteri di ogni punto con il loro codice, e non tiene quelli di un giro di prima, ne' "
        "di un punto che oggi non ne ha ne' di uno che non c'e' piu'",
        scritti == {quale: {"pagina": 1, "caratteri": [[frase.rindex(","), ","]], "posto": [frase.rindex(","), ","], "giallo": []}},
        str(scritti))


# la riga di una tabella che non torna: i suoi caratteri nel PDF, problema per problema
def tabella(html):
    pg = PaginaZone(righe(("Nome", 100, 500), ("Peso", 200, 500), ("Abc", 100, 480), ("12", 200, 480), ("Def", 100, 460),
                          ("34", 200, 460)))
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], pagina=lambda p: pg)
    x = f.celle_tabella(0, list(range(len(pg.ch))), html)
    return [n[0] for n in x[1:]], ["".join(pg.ch[n] for n in sorted(r)) for r in f.righe_dei_problemi]


r_t = [f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in (("Nome", "Peso"), ("Abc", "12"), ("Def", "34"))]
sbagliata = tabella("<table>" + r_t[0] + r_t[1].replace("12", "19") + r_t[2] + "</table>")
scambiata = tabella("<table>" + r_t[0] + r_t[1] + "<tr><td>34</td><td>Def</td></tr></table>")
passata("di ogni problema di una tabella la verifica tiene i caratteri della riga del PDF, una riga per problema; una tabella "
        "giusta non ne ha",
        tabella("<table>" + "".join(r_t) + "</table>") == ([], []) and len(sbagliata[0]) == len(sbagliata[1]) > 0
        and sbagliata[1][0] == "Abc12" and scambiata == ([2], ["Def34"])
        and tabella("<table>" + r_t[0] + "<tr><td>Xyz</td><td>99</td></tr>" + r_t[2] + "</table>")[1][0] == "Abc12",
        str([sbagliata, scambiata]))


# la tabella che il .md porta, rimessa nella forma della lettura: le celle unite restano, e quella cambiata prende il posto della sua
LETTA = ('<table><tr><td rowspan="2">Salt</td><td colspan="2">Uptake</td></tr><tr><td>cold</td><td>hot</td></tr>'
         '<tr><td>H<sub>2</sub>O</td><td>0.24</td><td>12.5</td></tr><tr><td colspan="2">a | b</td><td>&lt; 5</td></tr></table>')
DEL_MD = verifica.pdf2md.tabella_md(LETTA)


def rimessa(*coppie):
    md = DEL_MD
    for prima, dopo in coppie:
        assert md.count(prima) >= 1, (prima, md)
        md = md.replace(prima, dopo)
    return verifica.html_del_md(LETTA, md)


una, tolta = rimessa(("0.24", "0.42")), rimessa(("| $H_{2}$O | 0.24 | 12.5 |\n", ""))
passata("una cella cambiata nel .md va al posto della sua nella tabella della lettura, con le celle unite, le formule e i segni di HTML; se niente "
        "cambia la tabella e' la stessa",
        rimessa() == (LETTA, {}, range(2)) and una == (LETTA.replace("0.24", "0.42"), {(2, 1): ("0.24", "0.42")}, range(2))
        and rimessa(("12.5", "$10^{-3}$ < 4\u00b2"))[0] == LETTA.replace("12.5", "<eq>10^{-3}</eq> &lt; 4<sup>2</sup>")
        and rimessa(("a \\| b", "a \\| c"))[0] == LETTA.replace("a | b", "a | c"), str([rimessa(), una]))
passata("un'intestazione su piu' righe si divide nelle sue parti, e la parte di una cella che copre due colonne cambia una volta; cambiata in una "
        "colonna sola ogni cella del Markdown e' una cella, e cosi' con una riga in piu' o in meno, sotto l'intestazione della lettura",
        rimessa(("cold", "dry"))[1] == {(1, 1): ("cold", "dry")} and rimessa(("Uptake", "Mass"))[1] == {(0, 1): ("Uptake", "Mass")}
        and [rimessa(x)[2] for x in (("Uptake \u2013 cold", "Mass \u2013 cold"), ("| a ", "| Zz | 1 | 2 |\n| a "), ("a \\| b |  |", "a \\| b | 7 |"))]
        == [range(1), range(2), range(2)] and rimessa(("| a ", "| Zz | 1 | 2 |\n| a "))[1] == {(3, k): (None, x) for k, x in enumerate(("Zz", "1", "2"))}
        and tolta[1:] == ({}, range(2)) and tolta[0].startswith(LETTA[:LETTA.index("<tr><td>H<sub>")]) and tolta[0].endswith("<tr><td>a | b</td><td></td><td>&lt; 5</td></tr></table>"),
        str([rimessa(("cold", "dry")), rimessa(("Uptake \u2013 cold", "Mass \u2013 cold")), rimessa(("| a ", "| Zz | 1 | 2 |\n| a ")), tolta, DEL_MD]))


# due celle dell'intestazione con lo stesso testo, una sopra l'altra: sono due, e cambiarne una non cambia l'altra
DUE_UGUALI = "<table><tr><td>Part</td><td colspan=\"2\">Gel</td></tr><tr><td></td><td>Gel</td><td>Salt</td></tr><tr><td>A</td><td>1</td><td>2</td></tr></table>"
passata("due celle uguali una sopra l'altra nell'intestazione restano due, e quella cambiata va al suo posto", verifica.pdf2md.tabella_md(DUE_UGUALI).startswith("| Part | Gel \u2013 Gel | Gel \u2013 Salt |")
        and verifica.html_del_md(DUE_UGUALI, "| Part | Gel \u2013 Oil | Gel \u2013 Salt |\n|---|---|---|\n| A | 1 | 2 |")[1] == {(1, 1): ("Gel", "Oil")}, "")


def tabella_html(testo):
    # «Uptake{2}» copre due colonne, «Sample{^2}» due righe
    def cella(x):
        t, su, quante = re.fullmatch(r"(.*?)(?:\{(\^?)(\d+)\})?", x).groups()
        return f'<td {"rowspan" if su else "colspan"}="{quante or 1}">{t}</td>'
    return "<table>" + "".join("<tr>" + "".join(map(cella, r.split("|"))) + "</tr>" for r in testo.split("\n")) + "</table>"


def tabella_intera(stampata, letta=None, cambia=str):
    # la tabella come la verifica la riceve: la pagina che la stampa, «10\u2075» con il 5 piccolo e alzato, la lettura, e il .md, che e' la lettura convertita, o cio' che cambia ne fa.
    # Di ogni punto cio' che il PDF porta, la riga e la nota, e la cella del .md che indica
    car, h = [], tabella_html(letta or stampata)
    for (r, c), (t, da) in verifica.pdf2md.griglia_md(tabella_html(stampata)).items():
        x = 100 + 100 * c
        for ch in t if da == (r, c) else "":
            su = ch != (piatto := ch.translate(verifica.SCRITTI_PIATTI))
            car.append((piatto, x, 500 - 20 * r + 4 * su, 7 if su else 10))
            x += 4 if su else 5
    pg, md, punti = PaginaZone(car), cambia(verifica.pdf2md.tabella_md(h)), []

    def cella(riga=0, colonna=None):
        return "" if colonna is None else md.split("\n")[riga - 1].split("|")[colonna + 1].strip()
    f, forti = object.__new__(verifica.Verifica), [(c, n) for n in range(len(pg.ch)) for c, _ in pg.forti([n])]
    f.__dict__.update(stat=collections.Counter(), pdf=None, ignoti=collections.Counter(), solo_riga=None, md=[md], riga=[1], pagina=lambda p: pg, correzioni_applicate=lambda: [],
                      indizio=lambda *_: None, bbox_di=lambda z: (0, [0, 0, 1, 1]), testo_a=lambda z, a: ("".join(c for c, _ in forti), [(0, n) for _, n in forti]),
                      punto=lambda *a, **k: punti.append((a[4], a[6].replace(" della tabella:", ""), cella(*k.get("cella_md") or ()))))
    rifa, verifica.pdf2md.tabella_dal_pdf = verifica.pdf2md.tabella_dal_pdf, lambda *_: None
    f.gruppo_tabella({"zone": [(0, 0, None)], "md": [0]}, {0: [{(0, None): list(range(len(pg.ch)))}]}, {0: {(0, None): {"blocco": {"content": h}, "bbox": [0, 0, 1, 1]}}})
    verifica.pdf2md.tabella_dal_pdf = rifa
    assert f.md_tabella == md, "la verifica guarda un'altra tabella"
    return punti


def nel_denominatore():
    # «q» sopra e «(b/8)» sotto, con «1/2» piccolo e alzato accanto alla parentesi: la riga di lettere piu' vicina e' quella di «q», e rispetto a lei sta in basso
    pg = PaginaZone(righe(("Case", 100, 500), ("Value", 200, 500), ("31", 100, 480), ("q", 212, 480), ("(b/8)", 200, 470)) + [(c, 225 + 4 * k, 475.5, 7) for k, c in enumerate("1/2")]
                    + righe(("32", 100, 455), ("41", 200, 455)))
    h = "<table>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in (("Case", "Value"), ("31", r"<eq>\frac{q}{(b/8)^{1/2}}</eq>"), ("32", "41"))) + "</table>"
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], celle_dei_problemi=[], posti_md_dei_problemi=[], pagina=lambda p: pg, celle_viste=set(), celle_cambiate={},
                      md_tabella=verifica.pdf2md.tabella_md(h))
    return [x[3] for x in f.celle_tabella(0, list(range(len(pg.ch))), h)[1:]]


# la lettura da' il 5 in linea, la pagina lo alza, e una regola l'ha scritto a pedice
_opposto = [x[1] for x in tabella_intera("Gel|Uptake\nA|10\u2075 g\nB|3.5", "Gel|Uptake\nA|105 g\nB|3.5", cambia=lambda md: md.replace("105", "10\u2085"))]
passata("un indice che una regola ha scritto all'altezza opposta si dice, anche se la tabella ha le stesse lettere e cifre della lettura: un pedice in apice non lo vedrebbe "
        "nessun altro confronto; scritto giusto non apre niente, nemmeno l'esponente di un denominatore, che sta piu' in basso della riga della cella",
        nel_denominatore() == [] and len(_opposto) == 1 and "'5': nel PDF \u00e8 apice, nel .md \u00e8 pedice" in _opposto[0]
        and tabella_intera("Gel|Uptake\nA|10\u2075 g\nB|3.5", "Gel|Uptake\nA|105 g\nB|3.5", cambia=lambda md: md.replace("105", "10\u2075")) == [], str(_opposto))


def con_testa(testo, testa):
    # il .md che una regola di prima ne faceva: queste righe nell'intestazione, e di due celle uguali una sopra l'altra una sola
    prima, *corpo = verifica.pdf2md.tabella_md(tabella_html(testo), testa).split("\n")
    return "\n".join(["| " + " | ".join(" \u2013 ".join(dict.fromkeys(x.split(" \u2013 "))) for x in prima.strip("| ").split(" | ")) + " |", *corpo])


DATI = "Part|Made of|Shift\nWheel|Silica gel|\u221212.5 K\nFoil|Steel|8 to 20\nCase|Silica gel|\u22124.7 K\nMean|1.5|2.5\nLast|3.5|4.5"
DI_PRIMA, NASCOSTE = con_testa(DATI, range(4)), "Wheel | Silica gel | \u221212.5 K | Foil | Steel | 8 to 20 | Case | Silica gel | \u22124.7 K"
SETTE = [(NASCOSTE, "riga 2 nel .md sta nell'intestazione, con le 2 che la seguono", ""), ("Silica gel", "riga 4 manca nel .md \u00abSilica gel\u00bb", "")]
ritoccate = {"com'era": lambda x: x, "con una riga in piu'": lambda x: x + "\n| New | 5.5 | 6.5 |", "con una riga in meno": lambda x: x.replace("| Mean | 1.5 | 2.5 |\n", ""),
             "con la prima riga corretta": lambda x: x.replace("| 1.5 |", "| 1.6 |"), "con un nome cambiato": lambda x: x.replace("| Made of", "| Material")}
dette = {k: tabella_intera(DATI, cambia=lambda _, k=k: ritoccate[k](DI_PRIMA)) for k in ritoccate}
intere = [tabella_intera(DATI), tabella_intera(DATI, DATI.replace("\u221212.5", "12.5")), tabella_intera(DATI, cambia=lambda _: verifica.pdf2md.tabella_md(tabella_html(DATI), range(4)))]
passata("una tabella con le righe di dati nel corpo non apre un punto, e un meno perso nella prima si dice; se il .md di prima le tiene nell'intestazione lo si dice, e con lei la cella che non "
        "vi sta perche' ne ha una uguale sopra, anche se una persona ha tolto o aggiunto una riga, o corretto una cella: " + ", ".join(ritoccate),
        intere == [[], [("12.5K", "riga 2 cella riga 2, colonna 3: segni solo nel PDF: '\u2212'  solo nel .md: ''", "12.5 K")], SETTE[:1]]
        and dette["com'era"] == SETTE and all(x[:2] == SETTE and len(x) > 2 for k, x in dette.items() if k != "com'era")
        and dette["con la prima riga corretta"][2:] == [("1.5", "riga 5 cella riga 5, colonna 2: nel PDF, in quella posizione, i caratteri (o il loro ordine) sono diversi", "1.6")], str([intere, dette]))
# il titolo della tabella sta nel corpo, sotto i nomi; un .md di prima lo tiene fra i nomi, e non nasconde niente. Un gruppo di righe si'. Il secondo ha i nomi su una riga sola
TITOLATE = ["Boards{4}\nKind{^2}|At 10\u00b3 K{3}\nMass (kg\u207b\u00b9)|Heat|Flow\nHard{4}\nPine|640|2.8|10\u2075\nOak|720|2.4|12", "Boards{3}\nKind|Mass (kg\u207b\u00b9)|Flow\nHard{3}\nPine|640|10\u2075\nOak|720|12"]
con_titolo = [[tabella_intera(t), tabella_intera(t, cambia=lambda _, t=t, n=n: con_testa(t, range(n))), tabella_intera(t, cambia=lambda _, t=t, n=n: con_testa(t, range(n + 1))),
               [(x[1].split(":")[0], x[2]) for x in tabella_intera(t, t.translate(verifica.SCRITTI_PIATTI))]] for t, n in zip(TITOLATE, (3, 2))]
passata("il titolo di una tabella non apre un punto ne' sotto i nomi ne' fra loro, quello di un gruppo di righe fra i nomi si'; e un indice in linea si dice nella sua riga della pagina e nella sua "
        "cella del .md", con_titolo == [
            [[], [], [("Hard", "riga 4 nel .md sta nell'intestazione", "")], [("riga 2 cella riga 2, colonna 2", "At 103 K \u2013 Mass (kg\u22121)"), ("riga 3 cella riga 3, colonna 2", "At 103 K \u2013 Mass (kg\u22121)"), ("riga 5 cella riga 5, colonna 4", "105")]],
            [[], [], [("Hard", "riga 3 nel .md sta nell'intestazione", "")], [("riga 2 cella riga 2, colonna 2", "Mass (kg\u22121)"), ("riga 4 cella riga 4, colonna 3", "105")]]], str(con_titolo))
# la persona toglie il titolo dalla tabella, o lo mette sopra come testo: i nomi e i dati restano al loro posto
def senza_titolo(md, sopra):
    nomi, trattini, _, *corpo = md.split("\n")
    return "\n".join([*sopra, nomi, trattini, *corpo])


spostati = [[tabella_intera(t, cambia=lambda md, s=s: senza_titolo(md, s)) for s in (["Boards"], [])] for t in TITOLATE]
SENZA_GRUPPI = "Boards{3}\nKind|Mass|Flow\nPine|640|10\u2075\nOak|720|10\u2075"
corretti = [(x[1].partition(":")[0], x[2]) for x in tabella_intera(SENZA_GRUPPI, SENZA_GRUPPI.translate(verifica.SCRITTI_PIATTI), lambda md: senza_titolo(md, ["Boards"]).replace("640", "641"))]
passata("un titolo che una persona ha messo sopra la tabella non apre un punto, e se l'ha tolto si dice lui solo; ogni cella sbagliata sotto i nomi si dice al suo posto",
        corretti == [("riga 3 cella riga 3, colonna 2", "641"), ("riga 3 cella riga 3, colonna 3", "105"), ("riga 4 cella riga 4, colonna 3", "105")] and
        all(x[0] == [] and x[1][0][0] == "Boards" and [y[1].split(":")[0] for y in x[1]] == ["riga 1 nel PDF questa riga non ha gli stessi caratteri", "solo nel PDF"] for x in spostati), str([corretti, spostati]))
# una cella del .md cambiata, nella forma della lettura: il titolo le torna sopra, anche se una riga in meno non lascia celle unite
h_ = tabella_html(TITOLATE[0])
cambi = (("Boards", "Boarbs"), ("Heat", "Heaz"), ("Hard", "Harb"), ("2.8", "2.9"))
rimesse = [verifica.html_del_md(h_, verifica.pdf2md.tabella_md(h_).replace(a, b)) for a, b in (*cambi, ("| Hard |  |  |  |\n", ""))]
passata("una cella cambiata sotto un titolo va al posto della sua, nell'ordine della pagina: il titolo, i nomi, i dati", [x[1] for x in rimesse] == [
        {(0, 0): cambi[0]}, {(2, 2): cambi[1]}, {(3, 0): cambi[2]}, {(4, 2): cambi[3]}, {}] and {x[2] for x in rimesse} == {range(1, 3)} and all(x[0] == h_.replace(*y) for x, y in zip(rimesse, cambi))
        and re.findall(r"Boards|Kind|Heat|Hard|Pine", rimesse[4][0]) == ["Boards", "Kind", "Heat", "Pine"] and rimesse[4][0].startswith("<table><tr><td>Boards</td><td></td>"), str(rimesse))
passata("la verifica sa quali righe della lettura il .md tiene nell'intestazione, con il titolo o senza, anche se non sono quelle della regola", all(
        verifica.testa_del_md(h_, con_testa(TITOLATE[0], range(da, a)).replace("| Oak | 720 |", "| Elm | 700 |")) == range(da, a) for da in (0, 1) for a in range(da + 1, 6)) and verifica.testa_del_md(h_, "") == range(1)
        # la lettura ha gli esponenti in linea, il .md li ha gia' alzati; e una riga vuota in mezzo non e' una riga di dati
        and verifica.testa_del_md(tabella_html("Liquids{2}\nT (103 K)|q (kg-1)\n3|4"), "| Liquids \u2013 T (10\u00b3 K) | Liquids \u2013 q (kg\u207b\u00b9) |\n|---|---|\n| 3 | 4 |") == range(2)
        and tabella_intera("Gel|Salt\n|\nA|1\nB|2", cambia=lambda md: md.replace("|  |  |\n", "")) == [], "")
# una barra dentro una cella, che nel .md e' protetta, non e' una cella persa; e una larga che manca in una sola delle sue colonne c'e'
RIPETUTO, BARRE, LARGA = "Part|Made of\nGels{2}\nWheel|Silica gel\nGels{2}\nMean|1.5\nLast|3.5", "Symbol|&#124;x&#124;|Note\nair|&#124;y&#124;|kept\nair|&#124;y&#124;|dry\nb|2|5", "Gel|Gel A|Salt\nMass|Gel A{2}\nFlow|1|2\nHeat|3|4"
mancanti = [(verifica.testa_del_md(tabella_html(t), con_testa(t, range(n))), verifica.doppie_perse(tabella_html(t), con_testa(t, range(n)), range(n))[0]) for t, n in ((RIPETUTO, 4), (BARRE, 3), (LARGA, 2))]
passata("di un'intestazione di prima manca la sola cella che nessuna delle sue colonne porta, anche se e' la riga intera, e una barra dentro una cella non inganna",
        mancanti == [(range(4), [(3, 0, "Gels")]), (range(3), [(2, 0, "air"), (2, 1, "|y|")]), (range(2), [])] and tabella_intera(BARRE) == []
        # di una tabella che una persona ha riscritto come testo, o a cui ha tolto l'intestazione, non si dice niente
        and all(verifica.doppie_perse(tabella_html(RIPETUTO), x, range(4)) == ([], x) for x in ("", "Part \u2013 Gels \u2013 Wheel", "|---|---|\n| Mean | 1.5 |")), str(mancanti))


def spostata():
    # «405» stampato sotto «Name», accanto a un trattino, e nel .md una colonna piu' in la'
    pg = PaginaZone(righe(("Name", 100, 500), ("Mass", 200, 500), ("Rate", 300, 500), ("405", 100, 480), ("\u2013", 200, 480), ("71", 300, 480), ("Aa", 100, 460), ("22", 200, 460), ("33", 300, 460)))
    out = []
    for riga, cambiate in ((["405", "\u2013", "71"], {}), (["\u2013", "405", "71"], {(1, 0): "405", (1, 1): "\u2013"}), (["405", "\u2013", "71"], {(1, 0): "", (1, 1): "405"})):
        f = object.__new__(verifica.Verifica)
        f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], celle_dei_problemi=[], posti_md_dei_problemi=[], pagina=lambda p: pg, celle_viste=set(), celle_cambiate=cambiate)
        out.append([(x[1], x[3]) for x in f.celle_tabella(0, list(range(len(pg.ch))), "<table>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in (
            ["Name", "Mass", "Rate"], riga, ["Aa", "22", "33"])) + "</table>")[1:]])
    return out


passata("un valore che il .md sposta nella colonna accanto, dove la pagina ha un trattino, si dice con la colonna sotto cui sta; al suo posto no",
        spostata() == [[], [("405", "cella riga 2, colonna 2: nel PDF sta sotto la colonna 1")], []], str(spostata()))


def su_due_righe(scritta, prima=None):
    # «ons» stampato sulla riga di «x», e la lettura lo mette in quella sotto: il confronto si ferma li', e la nota porta cio' che il .md porta
    pg = PaginaZone(righe(("Name", 100, 500), ("Mass", 200, 500), ("x", 100, 481), ("ons", 110, 479), ("31", 200, 480), ("36", 200, 460)))
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], celle_dei_problemi=[], posti_md_dei_problemi=[], pagina=lambda p: pg, celle_viste=set(),
                      celle_cambiate={(2, 0): prima} if prima else {})
    return [x[1:3] for x in f.celle_tabella(0, list(range(len(pg.ch))), "<table>" + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in (
        ("Name", "Mass"), ("x", "31"), (scritta, "36"))) + "</table>")[1:]]


passata("una cella che il .md cambia dove il confronto gia' si fermava porta il testo nuovo, e non quello della lettura", su_due_righe("nos") == [("ons", "nos")]
        and su_due_righe("nxs", "nos") == [("ons", "nxs")], str([su_due_righe("nos"), su_due_righe("nxs", "nos")]))


def note_di(car, *lette, disegno=None, girata=False, disegnate=None, tradotti=None, macchie=(), simboli="", alte="", capovolta=False):
    # una tabella disposta a mano che nessuno ha toccato, il .md e' la lettura: le note dei suoi problemi, e i caratteri che ognuno indica.
    # disegno: la forma, larga su alta, di cio' che la pagina stampa nel posto di una lettera, o cifra, e in quello di un segno, zero se non vi stampa niente; la
    # terza, se c'e', quanti dei suoi 144 punti sono vuoti. disegnate: le parentesi che la pagina disegna e lo strato di testo non ha. tradotti: di un
    # codice il segno che la tabella dei simboli gli da'. macchie: cio' che la pagina stampa e lo strato di testo non dice. simboli: i caratteri di un altro
    # font. alte: i segni che la pagina disegna alti piu' righe. capovolta: la tabella e' stampata sottosopra
    pg, h = PaginaZone(car), "<table>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in riga) + "</tr>" for riga in lette) + "</table>"
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], celle_dei_problemi=[], posti_md_dei_problemi=[], pagina=lambda p: pg,
                      md_tabella=verifica.pdf2md.tabella_md(h), mappa={"pagine": [0]})
    # il font non da' un codice a «\x03», e per «‡» ne da' uno che non e' il suo
    pg.err, pg.ruotata = [c in tuple("\x03‡") for c in pg.ch], girata
    pg.font, pg.inchiostro = ["S" if c in simboli else x for c, x in zip(pg.ch, pg.font)], {n: (pg.cy[n], 24 / pg.h) for n, c in enumerate(pg.ch) if c in alte}
    if capovolta:
        pg.x0, pg.x1, pg.cx, pg.cy, pg.base = [1 - x for x in pg.x1], [1 - x for x in pg.x0], [1 - x for x in pg.cx], [1 - x for x in pg.cy], [800 - x for x in pg.base]
        pg.dritto = [False] * len(car)
    pg.tradotti = {n for n, c in enumerate(pg.ch) if c in (tradotti or {})}
    for n in pg.tradotti:
        pg.ch[n] = tradotti[pg.ch[n]]
    disegno = disegno or (0.6, 0.6) if disegnate or macchie else disegno
    if disegno is not None:
        f.doc, vuoti = [types.SimpleNamespace(get_textpage=lambda: None, render=lambda scale: types.SimpleNamespace(to_pil=lambda: Foglio(macchie)))], sum(disegno[2:])
        f.parentesi_disegnate = lambda p: disegnate or []
        verifica.disegno_carattere = lambda _p, _t, n, _c: {"forma": x, "bit": "1" * (144 - vuoti) + "0" * vuoti} if (x := disegno[not pg.ch[n].isalnum()]) else None
    note = [x[3] for x in f.celle_tabella(0, list(range(len(pg.ch))), h)[1:]]
    note_di.righe = ["".join(pg.ch[n] for n in x) for x in f.righe_dei_problemi]
    return note, "".join(pg.ch[n] for x in f.celle_dei_problemi for n in x)


def indici_in_linea(prima_colonna, *celle):
    # la pagina stampa «10⁵–10⁶», «2.7(Ra» con la S in basso, «/S³L)» con «−1/4» in alto, e «½» composto con le cifre piccole
    su, giu = (lambda x, t: [(c, x + 3 * k, 464, 7) for k, c in enumerate(t)]), (lambda x, t: [(c, x + 3 * k, 457, 7) for k, c in enumerate(t)])
    note, indicati = note_di(righe(("Name", 100, 500), ("Range", 200, 500), ("Law", 300, 500), ("Mix", 400, 500), ("Tall", 100, 460), ("10", 200, 460)) + su(210, "5") + righe(("\u201310", 213, 460))
                             + su(228, "6") + righe(("2.7(Ra", 300, 460)) + giu(330, "S") + righe(("/S", 333, 460)) + su(343, "3") + righe(("L)", 346, 460)) + su(356, "\u22121/4")
                             + righe(("8", 400, 460)) + su(407, "1") + righe(("/", 410, 460)) + [("2", 415, 460, 7)],
                             ("Name", "Range", "Law", "Mix"), (prima_colonna, *celle, "8 1/2"))
    return [(x.split(":")[0], y) for x in note if "apici e pedici" in x for y in x.split(" diversi: ")[1].split("; ")], indicati


POTENZE, LEGGE = "10<sup>5</sup>-10<sup>6</sup>", "2.7(Ra<sub>S</sub>/S<sup>3</sup>L)<sup>-1/4</sup>"
SU, GIU = "': nel PDF \u00e8 apice, nel .md \u00e8 in linea", "': nel PDF \u00e8 pedice, nel .md \u00e8 in linea"
piatte = {k: indici_in_linea(prima, POTENZE.replace("<sup>6</sup>", "6"), "2.7(RaS/S<sup>3</sup>L)-1/4") for k, prima in (("la riga torna", "Tall"), ("la prima colonna no", "Tail"))}
passata("di una cella che nessuno ha toccato si dice ogni indice che la pagina stampa alzato o abbassato e il .md porta in linea, anche accanto a uno giusto, anche fatto di un "
        "segno e di una frazione, e anche dove la riga si ferma alla prima colonna; le stesse celle giuste, e «½» composto con le cifre piccole, tacciono",
        all(x == ([("cella riga 2, colonna 2", "'6" + SU), ("cella riga 2, colonna 3", "'S" + GIU), ("cella riga 2, colonna 3", "'\u22121/4" + SU)], "6S\u22121/4") for x in piatte.values())
        and indici_in_linea("Tall", POTENZE, LEGGE) == ([], "") and indici_in_linea("Tail", POTENZE, LEGGE)[0] == [], str([piatte, indici_in_linea("Tall", POTENZE, LEGGE)]))
# un'intestazione su due righe, che il .md fonde in una: «Rate» e sotto «k» con l'1 in basso; e piu' giu', in due righe, «kg» con «−1» in alto
su_due = righe(("Gel", 100, 500), ("Rate", 200, 500), ("type", 100, 480), ("k", 200, 480)) + [("1", 205, 477, 7)] + righe((" low", 209, 480), ("12", 100, 460), ("34", 200, 460)) + [
    x for nome, y in (("Salt", 440), ("Wax", 420)) for x in righe((nome, 100, y), ("kg", 200, y)) + [("\u2212", 210, y + 4, 7), ("1", 214, y + 4, 7)]]
due_righe = [note_di(su_due, ("Gel", "Rate"), ("type", k), ("12", "34"), ("Salt", kg), ("Wax", kg))[0] for k, kg in (("k1 low", "kg-1"), ("k<sub>1</sub> low", "kg<sup>-1</sup>"))]
passata("anche con un'intestazione su due righe, che il .md fonde in una, si dice l'indice in linea di una sua parte e di una cella che le sta sotto",
        [x.partition("cella ")[2] for x in due_righe[0]] == ["riga 2, colonna 2: apici e pedici diversi: '1" + GIU, *(f"riga {k}, colonna 2: apici e pedici diversi: '\u22121" + SU for k in (4, 5))]
        and due_righe[1] == [], str(due_righe))


def cambiata(*cambi, **altro):
    # le differenze di una tabella in cui il .md ha cambiato una cella: cio' che porta il PDF, cio' che porta il .md, la nota; e le celle che non
    # si sono confrontate. La pagina porta «D» con «1ads» in basso, «0.61», «12 ± 3», «–» e «10» con «−21» in alto. Le lettere in fondo a «1ads»
    # stanno lontano dalla «D», e la loro altezza non si sa
    pg = PaginaZone(righe(("Name", 100, 500), ("Mass", 200, 500), ("Rate", 300, 500), ("D", 100, 480)) + [(c, 105 + 4 * k, 477, 7) for k, c in enumerate("1ads")]
                    + righe(("0.61", 200, 480), ("12 \u00b1 3", 300, 480), ("Uptake", 100, 460), ("\u2013", 200, 460), ("10", 300, 460))
                    + [(c, 310 + 4 * k, 464, 7) for k, c in enumerate("\u221221")])
    celle = [["Name", "Mass", "Rate"], ["<eq>D_{1ads}</eq>", "0.61", "12 \u00b1 3"], ["Uptake", "\u2013", "<eq>10^{-21}</eq>"]]
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], celle_dei_problemi=[], posti_md_dei_problemi=[], pagina=lambda p: pg,
                      celle_viste=set(), celle_cambiate={(r, c): altro.get("prima", verifica.cella_visibile(celle[r][c])) for r, c, _ in cambi})
    for r, c, nuova in cambi:
        celle[r][c] = nuova
    h = "<table>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in celle) + "</table>"
    f.md_tabella = cambiata.md = verifica.pdf2md.tabella_md(h)
    trovate = f.celle_tabella(0, list(range(len(pg.ch))), h)[1:]
    return [(x[1], x[2], x[3]) for x in trovate], sorted(set(f.celle_cambiate) - f.celle_viste)


DIVERSI = "nel PDF, in quella posizione, i caratteri (o il loro ordine) sono diversi"
SBAGLIATE = {"il punto perso": ((1, 1, "061"), ("0.61", "061", "cella riga 2, colonna 2: " + DIVERSI)),
             "una cifra persa, accanto a una formula": ((1, 1, "0.6"), ("0.61", "0.6", "cella riga 2, colonna 2: " + DIVERSI)),
             "una cifra cambiata in un esponente": ((2, 2, "<eq>10^{-24}</eq>"), ("10\u221221", "10^{-24}", "cella riga 3, colonna 3: " + DIVERSI)),
             "due cifre scambiate": ((1, 1, "0.16"), ("0.61", "0.16", "cella riga 2, colonna 2: " + DIVERSI)),
             "due cifre scambiate in un esponente": ((2, 2, "<eq>10^{-12}</eq>"), ("10\u221221", "10^{-12}", "cella riga 3, colonna 3: " + DIVERSI)),
             "un segno perso": ((1, 2, "12 3"), ("12\u00b13", "12 3", "cella riga 2, colonna 3: segni solo nel PDF: '\u00b1'  solo nel .md: ''")),
             "un pedice messo in alto": ((1, 0, "<eq>D^{1ads}</eq>"), ("D1ads", "D^{1ads}", "cella riga 2, colonna 1: apici e pedici diversi: '1a': nel PDF \u00e8 pedice, nel .md \u00e8 apice")),
             "un pedice in linea": ((1, 0, "D1ads"), ("D1ads", "D1ads", "cella riga 2, colonna 1: apici e pedici diversi: '1': nel PDF \u00e8 pedice, nel .md \u00e8 in linea")),
             "una cella vuotata": ((1, 1, ""), ("0.61", "", "cella riga 2, colonna 2: " + DIVERSI)),
             "un trattino perso, che da solo non ha lettere accanto": ((2, 1, ""), ("\u2013", "", "in una cella di soli segni, segni solo nel PDF: '\u2212'  solo nel .md: ''"))}
dette = {k: (cambiata(cambio), attesa[1] in cambiata.md) for k, (cambio, attesa) in SBAGLIATE.items()}
passata("una cella che il .md cambia e la pagina no si dice con il posto, cio' che la pagina porta e cio' che porta il .md, che li' si ritrova: " + ", ".join(SBAGLIATE),
        all(dette[k] == (([attesa], []), True) for k, (_, attesa) in SBAGLIATE.items()), str(dette))
passata("una cella corretta come la pagina la stampa non e' una differenza, anche se prima era sbagliata e se e' cambiato un segno; due celle sbagliate "
        "nella stessa riga si dicono tutte e due",
        cambiata((1, 1, "0.61"), (1, 2, "12 \u00b1 3"), (2, 2, "<eq>10^{-21}</eq>"), prima=None) == ([], []) == cambiata()
        and [x[2].split(":")[0] for x in cambiata((1, 1, "0.6"), (1, 2, "12 \u00b1 4"))[0]] == ["cella riga 2, colonna 2", "cella riga 2, colonna 3"],
        str([cambiata((1, 1, "0.61"), (1, 2, "12 \u00b1 3"), prima=None), cambiata((1, 1, "0.6"), (1, 2, "12 \u00b1 4"))]))
# una riga che non torna si dice intera; la cella che vi ha cambiato un segno solo non si vede, e resta fra quelle da dire
sorda = cambiata((1, 1, "0.99"), (1, 2, "12 3"), prima=None)
passata("di una riga che non torna si dicono le lettere; una cella a cui e' cambiato un segno solo li' non si vede, e si sa che non si e' confrontata",
        len(sorda[0]) == 1 and "non ha gli stessi caratteri" in sorda[0][0][2] and sorda[1] == [] and cambiata((1, 1, "0.99"), prima="0.98")[1] == []
        and cambiata((1, 0, "E"), (1, 2, "12 3"), prima="12 \u00b1 3")[1] == [(1, 2)], str([sorda, cambiata((1, 0, "E"), (1, 2, "12 3"), prima="12 \u00b1 3")]))


# «Cuˇ ˇcek»: due segni scritti a parte, che per il confronto sono lettere, ognuno sulla sua
def due_accenti(md):
    car = righe(("Cu", 100, 500)) + [("\u02c7", 100.5, 500, 8), ("\u02c7", 110.5, 500, 8)] + righe(("cek qui", 110, 500))
    return [x[0] for x in segnati(car, md)]


def punto_sopra(md):
    # «I¸sci» con il punto sopra la I scritto prima: la pagina mostra «İşci», e «˙» il confronto non lo conta fra le lettere
    car = righe(("S. ", 85, 500)) + [("\u02d9", 100.5, 500, 8)] + righe(("I", 100, 500)) + [("\u00b8", 105.5, 500, 8)] + righe(("sci qui", 105, 500))
    return [x[0] for x in segnati(car, md)]


passata("due segni diacritici scritti a parte vanno ognuno sulla sua lettera: il .md con tutte e due le lettere accentate non apre un "
        "punto; con una sola, la prima o la seconda, o nessuna, lo apre, e cosi' con un segno rimasto a parte accanto alla lettera sbagliata",
        due_accenti("\u010cu\u010dek qui") == [] and due_accenti("Cu\u010dek qui") != [] and due_accenti("\u010cucek qui") != []
        and due_accenti("Cucek qui") != [] and due_accenti("Cu\u02c7 \u010dek qui") != []
        # qualcosa che il .md ha in piu' in fondo al testo, in testa e in mezzo
        and all("testo" in due_accenti(x) for x in ("\u010cu\u010dek qui xy", "xy \u010cu\u010dek qui", "\u010cu\u010dek xy qui"))
        and punto_sopra("S. \u0130\u015fci qui") == [] and punto_sopra("S. \u02d9I\u015fci qui") != [], str([due_accenti("\u010cu\u010dek qui"), due_accenti("Cu\u010dek qui")]))


O = verifica.in_orizzontale
passata("un corsivo fatto inclinando le lettere e' orizzontale, e una scritta girata, capovolta o allo specchio no",
        O(9, 0, 9) and O(9, 0.1, 9) and not O(0, 9, 0) and not O(0, -9, 0) and not O(-9, 0, -9) and not O(9, 3, 9), "")


def dopo_i_pezzi(testo, altra=""):
    pg = PaginaDisposta(pila(testo) + (pila(altra, da=200) if altra else []))
    pg.segna_i_pezzi(pg.pile)
    return "".join("*" if x == verifica.PEZZO else x for x in pg.ch)


passata("i pezzi di una parentesi scritti come lettere, cifre o segni non contano piu'; di ogni barra alta a pezzi ne resta una, con "
        "tutti e due i segni di barra; i pezzi che hanno gia' il loro codice restano",
        dopo_i_pezzi("ijjk") == "****" and dopo_i_pezzi("|||", "|||") == "|**|**" and dopo_i_pezzi("\u2223\u2223\u2223") == "\u2223**"
        and dopo_i_pezzi("8<:") == "***" and dopo_i_pezzi("\u23a1\u23a2\u23a3") == "\u23a1\u23a2\u23a3", dopo_i_pezzi("|||", "|||"))


def segno_di(car, md):
    f, pg = confronta(car, md)
    return [(p["tipo"], p.get("segno")) for p in f.punti]


cento = segno_di(righe(("the value x=100 holds", 100, 500)), "the value $x=10$ holds")
manca = segno_di(righe(("the value x=10 holds", 100, 500)), "the value $x=100$ holds")
passata("una cifra in piu' nel PDF che sta fra due uguali e' in dubbio, e il punto lo dice; una che il .md ha in piu' no",
        [s and s.get("dubbio") for _, s in cento] == [True] and [s and "dubbio" in s for _, s in manca] == [False],
        str([cento, manca]))
passata("di due virgole attorno a una formula in linea, quella che il .md tiene dentro la formula e' la seconda: nessun punto",
        segno_di(righe(("the weight, MW, as a function", 100, 500)), "the weight, $M_{W},$ as a function") == []
        and segno_di(righe(("the weight MW, as a function", 100, 500)), "the weight, $M_{W},$ as a function") != []
        and len(segno_di(righe(("aa bb, f(x), cc dd. g(x.) cc dd", 100, 500)), "aa bb, $f(x),$ cc dd. $g(x.$ cc dd")) == 1,
        str(segno_di(righe(("the weight, MW, as a function", 100, 500)), "the weight, $M_{W},$ as a function")))

g = object.__new__(verifica.Verifica)
g.raw, g.suffisso = Path("non-esiste"), ""
P2 = {"tipo": "testo", "pagina": 1, "bbox": None, "riga_md": 1, "blocco_md": 0, "pdf": "DT=DX", "md": "dT dX", "c": ""}
prop = {"prima": "dT dX", "dopo": "DT=DX", "origine": "testo"}
g.punti = [dict(P2, nota="uno", proposta=dict(prop), segno={"caratteri": [3], "posto": 3, "giallo": []}),
           dict(P2, nota="due", proposta=dict(prop), segno={"caratteri": [5, 3], "posto": 5, "giallo": []})]
g.unisci_punti()
passata("due punti con la stessa correzione ne fanno uno solo, che porta i caratteri di tutti e due",
        len(g.punti) == 1 and g.punti[0]["segno"] == {"caratteri": [3, 5], "posto": 3, "giallo": []}, str(g.punti))


# la pagina vera, con le funzioni del PDF finte: i pezzi di una parentesi alta non arrivano al confronto, un corsivo inclinato e'
# orizzontale e una scritta girata no
import ctypes


class Matrice(ctypes.Structure):
    _fields_ = [(x, ctypes.c_float) for x in "abcdef"]


def pagina_vera(car):
    # (carattere, x, base, basso, alto, matrice)
    R = verifica.raw
    R.FS_MATRIX = Matrice
    R.FPDFText_GetUnicode = lambda tp, i: ord(car[i][0])
    R.FPDFText_GetFontInfo = lambda tp, i, buf, n, fl: (setattr(buf, "value", b"F1"), 3)[1]
    R.FPDFText_GetFontSize = lambda tp, i: 1.0
    R.FPDFText_HasUnicodeMapError = lambda tp, i: 0

    def matrice(tp, i, r):
        for nome, v in zip("abcd", car[i][5]):
            setattr(r._obj, nome, v)

    def origine(tp, i, x, y):
        x._obj.value, y._obj.value = car[i][1], car[i][2]
    R.FPDFText_GetMatrix, R.FPDFText_GetCharOrigin = matrice, origine
    tp = types.SimpleNamespace(count_chars=lambda: len(car),
                               get_charbox=lambda i, loose=False: (car[i][1], car[i][3], car[i][1] + 5, car[i][4]))
    pg = types.SimpleNamespace(get_size=lambda: (600, 800), get_rotation=lambda: 0, get_bbox=lambda: (0, 0, 600, 800),
                               get_textpage=lambda: tp)
    return verifica.Pagina([pg], 0)


D = (10, 0, 0, 10)
pv = pagina_vera([(ch, 118.4, 270 - 2.7 * k, 270 - 2.7 * k, 274 - 2.7 * k, D) for k, ch in enumerate("ijjk")]
                 + [("t", 200, 500, 500, 507, (10, 0, 3.2, 10)), ("n", 580, 300, 300, 305, (0, 10, -10, 0))])
passata("la pagina letta dal PDF non porta come lettere i pezzi di una parentesi alta; un corsivo inclinato e' orizzontale, una "
        "scritta girata no",
        "".join("*" if x == verifica.PEZZO else x for x in pv.ch) == "****tn" and pv.dritto == [True] * 5 + [False],
        str([pv.ch, pv.dritto]))

# una lettera matematica arriva in due meta' di una coppia surrogata, con lo stesso riquadro; poi una meta' rimasta sola, e in fondo i pezzi di
# una parentesi alta, i cui riquadri si chiedono alla libreria con i numeri suoi
META = [(x, 100 + 10 * k, 500, 497, 509, D) for k, x in enumerate(("\ud835\udc65", "=", "\ud835\udf00", "\ud835", "+", "\udc65", "\U0001d7cf", "."))]
pv = pagina_vera([(c, *x[1:]) for x in META for c in x[0]] + [(ch, 218.4, 270 - 2.7 * k, 270 - 2.7 * k, 274 - 2.7 * k, D) for k, ch in enumerate("ijjk")])
passata("un carattere che la libreria rende in due meta' surrogate e' uno solo, con il suo riquadro, e una lettera matematica e' la lettera che e'; una meta' "
        "rimasta sola e' un carattere che non si legge, e un file la porta; i pezzi di una parentesi alta si riconoscono lo stesso",
        pv.ch == ["x", "=", "\u03b5", "\ufffd", "+", "\ufffd", "1", "."] + [verifica.PEZZO] * 4 and pv.numero == [0, 2, 3, *range(5, 14)]
        and [round(600 * x) for x in pv.x0[:8]] == [100 + 10 * k for k in range(8)] and "".join(pv.ch).encode("utf-8"), str([ascii(pv.ch), pv.numero]))


def scritti(f):
    # cio' che la verifica scrive accanto ai ritagli per i punti che ha
    with tempfile.TemporaryDirectory() as t:
        f.raw = Path(t)
        (f.raw / "verifica-ritagli").mkdir()
        (f.raw / "registro.csv").write_text(";".join(verifica.persona.CAMPI_REGISTRO) + "\n", encoding="utf-8-sig")
        for p in f.punti:
            p["id"] = verifica.Verifica.id_punto(p)
        f.ritagli()
        return list(json.loads((f.raw / "verifica-ritagli" / verifica.SEGNI_DEI_PUNTI).read_text()).values())


in_dubbio = scritti(confronta(righe(("the value x=100 holds", 100, 500)), "the value $x=10$ holds")[0])
gradi = segno_di(righe(("at 25", 100, 500)) + [("\u00b0", 125, 503, 7)] + righe(("C the gel", 130, 500)), "at $25_{\\circ}C$ the gel")
passata("il dubbio della verifica arriva nel file che il controllo legge; un grado che il .md scrive in pedice non e' un dubbio, e il "
        "segno e' il suo",
        [x.get("dubbio") for x in in_dubbio] == [True] and gradi and all(s.get("caratteri") == [5] and "dubbio" not in s for t_, s in gradi
                                                                        if t_ == "apice/pedice")
        and any(t_ == "apice/pedice" for t_, _ in gradi), str([in_dubbio, gradi]))


# l'altezza di un carattere la dice la pagina, e non la sua grandezza: un indice di corpo 9 fra lettere di corpo 10 e' un indice, e un
# trattino alzato e' il meno di un apice. Accanto, i casi in cui la pagina da' torto al .md, e il punto nasce
def stampata(*pezzi):
    # una riga, da pezzi (testo, corpo, quanto piu' in alto), con lo spazio largo tre decimi di corpo
    car, x = [], 100
    for testo, corpo, alto in pezzi:
        for ch in testo:
            car.append((ch, x, 500 + alto, corpo))
            x += (0.3 if ch == " " else 0.5) * corpo
    return car


def calcio(corpo, alto):
    return stampata(("beads of CaCl", 10, 0), ("2", corpo, alto), (" in water", 10, 0))


def nascono(car, md, **come):
    return [(p["nota"], (p.get("segno") or {}).get("caratteri")) for p in confronta(car, md, **come)[0].punti]


ALTEZZE = {"un indice di corpo 8 fra lettere di corpo 9": (stampata(("CaCl", 9, 0), ("2", 8, -2), (" in", 9, 0)), 4, "sub"),
           "la seconda cifra di un indice": (stampata(("x", 9, 0), ("12", 8, -2), (" in", 9, 0)), 2, "sub"),
           "una cifra in linea": (stampata(("H2O", 9, 0)), 1, ""),
           "una cifra in linea dopo un indice piu' piccolo": (stampata(("O", 9, 0), ("2", 6, -2), ("2", 9, 0)), 2, ""),
           "un richiamo dello stesso corpo, alzato": (stampata(("#", 9, 2.7), ("co", 9, 0)), 0, "sup"),
           "la carica dopo un pedice": (stampata(("NO", 10, 0), ("3", 7, -2), ("\u2013", 7, 4), (" in", 10, 0)), 3, "sup"),
           "il trattino in linea dopo un pedice": (stampata(("NO", 10, 0), ("3", 7, -2), ("\u2013N", 10, 0)), 3, ""),
           "un'altra riga": (stampata(("a", 9, 0), ("b", 9, -12)), 1, ""),
           "la colonna accanto": (stampata(("Cl", 9, 0)) + [("2", 130, 502, 9), ("a", 134.5, 502, 9)], 2, "")}
misurate = {k: verifica.livello_dal_vicino(PaginaZone(car), n) for k, (car, n, _) in ALTEZZE.items()}
passata("un carattere stampato piu' in alto o piu' in basso di quello che ha accanto e' un apice o un pedice, anche grande quasi uguale: "
        + "; ".join(ALTEZZE), misurate == {k: x[2] for k, x in ALTEZZE.items()}, str(misurate))

# nella prosa le cifre di un esponente in linea sono quelle di un altro numero, e nessun confronto delle lettere lo dice
def in_prosa(pezzi, md):
    return [p["nota"] for p in confronta(stampata(*pezzi), md)[0].punti if p["tipo"] == "apice/pedice"]


POTENZA, NEGATIVA = [("a flow of 10", 10, 0), ("3", 7, 4), (" kg per hour", 10, 0)], [("a flow of 10", 10, 0), ("\u221212", 7, 4), (" kg per hour", 10, 0)]
SALE, RINVIO = [("beads of CaCl", 10, 0), ("2", 7, -2), (" in water of the bed", 10, 0)], [("as shown there.", 10, 0), ("[12]", 7, 4), (" The gel of the bed", 10, 0)]
PROSA = {"una potenza in linea": (POTENZA, "a flow of 103 kg per hour", ["'3': nel PDF \u00e8 apice, nel .md \u00e8 in linea"]), "a pedice": (POTENZA, "a flow of 10\u2083 kg per hour", ["'3': nel PDF \u00e8 apice, nel .md \u00e8 pedice"]),
         "giusta": (POTENZA, "a flow of 10\u00b3 kg per hour", []), "negativa in linea": (NEGATIVA, "a flow of 10-12 kg per hour", ["'12': nel PDF \u00e8 apice, nel .md \u00e8 in linea"]),
         "negativa giusta": (NEGATIVA, "a flow of 10\u207b\u00b9\u00b2 kg per hour", []), "un pedice scritto in apice": (SALE, "beads of CaCl\u00b2 in water of the bed", ["'2': nel PDF \u00e8 pedice, nel .md \u00e8 apice"]),
         "un pedice giusto": (SALE, "beads of CaCl\u2082 in water of the bed", []), "uno in linea dopo una lettera": (SALE, "beads of CaCl2 in water of the bed", []), "una citazione in linea": (RINVIO, "as shown there.[12] The gel of the bed", []),
         "un pedice che sulla pagina e' un carattere solo, scritto in apice": ([("beads of CaCl\u2082 in water of the bed", 10, 0)], "beads of CaCl\u00b2 in water of the bed", ["'\u2082': nel PDF \u00e8 pedice, nel .md \u00e8 apice"]),
         "lo stesso, giusto": ([("beads of CaCl\u2082 in water of the bed", 10, 0)], "beads of CaCl\u2082 in water of the bed", []),
         "un numero in linea sulla pagina": ([("a flow of 103 kg per hour", 10, 0)], "a flow of 103 kg per hour", [])}
_prosa = {k: in_prosa(pezzi, md) for k, (pezzi, md, _) in PROSA.items()}
passata("nella prosa una cifra che la pagina stampa in apice o a pedice si dice se il .md la porta all'altezza opposta, o in linea accanto a un'altra cifra, dove fa un altro numero; le altre "
        "no: " + ", ".join(PROSA), all(_prosa[k] == attese for k, (_, _, attese) in PROSA.items()), str(_prosa))
CALCIO, IN_LINEA = r"beads of $\mathrm{CaCl_2}$ in water", "'2': nel PDF \u00e8 in linea, nel .md \u00e8 pedice"
passata("un indice grande quasi come le lettere, stampato piu' in basso, non apre un punto, e i conteggi lo dicono; una cifra che la pagina stampa in "
        "linea, o in alto dove il .md la vuole in basso, si'",
        nascono(calcio(9, -2), CALCIO) == [] and nascono(calcio(10, 0), CALCIO) == nascono(calcio(9, 3), CALCIO) == [(IN_LINEA, [13])]
        and nascono(calcio(9, 3), CALCIO.replace("_2", "^2")) == []
        and sum(k.startswith("apici e pedici grandi quasi come le lettere") for k in confronta(calcio(9, -2), CALCIO)[0].stat) == 1,
        str([nascono(calcio(c, a), CALCIO) for c, a in ((9, -2), (10, 0), (9, 3))]))
A_PARTE = stampata(("CaCl", 10, 0), ("2", 9, -2), (" + H", 10, 0), ("2O", 10, 0))
passata("lo stesso in una formula a parte: l'indice stampato in basso non apre un punto, quello che la pagina ha in linea si'",
        nascono(A_PARTE, "$$\n\\mathrm{CaCl_2} + \\mathrm{H_2O}\n$$", tipo="formula") == [(IN_LINEA, [9])],
        str(nascono(A_PARTE, "$$\n\\mathrm{CaCl_2} + \\mathrm{H_2O}\n$$", tipo="formula")))


def ossido(tre):
    # una tabella con «Al2O3»: il 2 in basso, grande quasi come le lettere, e il 3 come lo si vuole
    pezzi = stampata(("Al", 10, 0), ("2", 9, -2), ("O", 10, 0), ("3", *tre))
    pg = PaginaZone(righe(("Salt", 100, 520), ("Mass", 200, 520)) + pezzi + righe(("12", 200, 500), ("Abc", 100, 480), ("34", 200, 480)))
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], pagina=lambda p: pg)
    celle = (("Salt", "Mass"), (r"<eq>\mathrm{Al_2O_3}</eq>", "12"), ("Abc", "34"))
    return [x[3] for x in f.celle_tabella(0, list(range(len(pg.ch))), "<table>" + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in celle) + "</table>")[1:]]


passata("in una cella di tabella un indice stampato in basso non e' una differenza, e non copre quella vera che viene dopo",
        ossido((9, -2)) == [] and [x.partition(" diversi: ")[2] for x in ossido((10, 0))] == [IN_LINEA.replace("2", "3", 1)],
        str([ossido((9, -2)), ossido((10, 0))]))

SU = ("\u2013", 7, 4)
IONI = {
    "uno ione": ([("ions of Br", 10, 0), SU, (" in water", 10, 0)], r"ions of $\mathrm{Br^{-}}$ in water", False),
    "un elenco": ([("ions of Cl", 10, 0), SU, (", F", 10, 0), ("-", 7, 4), (" and OH", 10, 0), SU, (" in water", 10, 0)],
                  r"ions of $\mathrm{Cl^{-}}$, $\mathrm{F}^{-}$ and $\mathrm{OH^{-}}$ in water", False),
    "un pedice e la sua carica": ([("salt of SO", 10, 0), ("4", 7, -2), ("2", 7, 4), SU, (" in water", 10, 0)], r"salt of $\mathrm{SO_4^{2-}}$ in water", False),
    "un richiamo prima di una virgola": ([("the authors *", 10, 0), SU, (", in turn", 10, 0)], r"the authors $^{*-}$, in turn", False),
    "la carica sopra il pedice, a fine riga": ([("salt of SO", 10, 0), ("4", 7, -2), ("2", 7, 4), SU], r"salt of $\mathrm{SO}_4^{2-}$", False),
    "un esponente": ([("a rate of 5 s", 10, 0), ("\u20131", 7, 4), (" in water", 10, 0)], r"a rate of 5 $\mathrm{s^{-1}}$ in water", False),
    "un esponente fuori dalla formula": ([("a rate of 5 s", 10, 0), ("\u20131", 7, 4), (" in water", 10, 0)], r"a rate of 5 s$^{-1}$ in water", False),
    "in linea": ([("ions of Br\u2013 in water", 10, 0)], r"ions of $\mathrm{Br^{-}}$ in water", True),
    "il trattino e' della parola dopo": ([("ions of Cl\u2013first in water", 10, 0)], r"ions of $\mathrm{Cl^{-}}$\u2013first in water", True),
    "il trattino e' dello ione prima": ([("ions of Cl", 10, 0), SU, (", F and OH", 10, 0), SU, (" in water", 10, 0)],
                                        r"ions of $\mathrm{Cl^{-}}$, $\mathrm{F}^{-}$ and $\mathrm{OH^{-}}$ in water", True),
    "il trattino e' del richiamo dopo": ([("ions of Cl, *", 10, 0), SU, (" in water", 10, 0)], r"ions of $\mathrm{Cl^{-}}$, $^{*-}$ in water", True),
    "il .md lo da' allo ione e lo toglie al richiamo": ([("ions of Cl, *", 10, 0), SU, (" in water", 10, 0)], r"ions of $\mathrm{Cl^{-}}$, $^{*}$ in water", True)}
meno = {k: any("\u2212" in nota for nota, _ in nascono(stampata(*pezzi), md)) for k, (pezzi, md, _) in IONI.items()}
passata("il trattino che la pagina stampa in apice e' il meno del .md, e non apre un punto; uno in linea, o quello di un altro, non vale per lui, e il punto "
        "nasce: " + "; ".join(IONI), meno == {k: x[2] for k, x in IONI.items()}, str(meno))
IN_CODA = stampata(("ions of Cl. ", 10, 0), ("*\u2013", 7, -16), ("co", 10, -20))
passata("in coda a un paragrafo il trattino di un richiamo del paragrafo dopo non e' quello dello ione: il punto nasce",
        [nota for nota, _ in nascono(IN_CODA, r"ions of $\mathrm{Cl^{-}}$.", altrove=4)] == ["segni solo nel PDF: ''  solo nel .md: '\u2212'"],
        str(nascono(IN_CODA, r"ions of $\mathrm{Cl^{-}}$.", altrove=4)))

# un documento gia' lavorato, con i punti che il confronto di prima apriva: la riga di uno che non nasce piu', aperta o decisa da una persona, dopo
# un giro di adesso
misura, verifica.livello_dal_vicino = verifica.livello_dal_vicino, lambda pg, n: ""
di_prima = confronta(calcio(9, -2), CALCIO)[0].punti
verifica.livello_dal_vicino = misura


def dopo_un_giro(**decisione):
    with tempfile.TemporaryDirectory() as t:
        f = confronta(calcio(9, -2), CALCIO)[0]
        f.raw, chiave = Path(t), verifica.Verifica.id_punto(di_prima[0])
        riga = {"id": chiave, "stato": "visto" if decisione else "aperto", "tipo": di_prima[0]["tipo"], "pagina": "1", "nota": di_prima[0]["nota"], **decisione}
        campi = verifica.persona.CAMPI_REGISTRO
        (f.raw / "registro.csv").write_text(";".join(campi) + "\n" + ";".join(riga.get(c, "") for c in campi) + "\n", encoding="utf-8-sig")
        f.unisci_punti()
        return len(f.punti), {c: f.registro()[chiave].get(c) or "" for c in ("stato", "esito", "chi", "quando", "commento")}


SUA = {"esito": "ok", "chi": "Ada", "quando": "2026-01-01", "commento": "sulla pagina e' in basso"}
lavorato = [dopo_un_giro(), dopo_un_giro(**SUA)]
passata("in un documento gia' lavorato la riga aperta di un punto che la pagina smentisce si chiude da se', senza un esito e senza un nome; quella che una "
        "persona ha deciso tiene l'esito, il nome, la data e il commento; di piu' meno, di cui nel PDF ne manca uno, il punto dice quello solo",
        [p["nota"] for p in di_prima] == [IN_LINEA] and [nota for nota, _ in nascono(stampata(*IONI["il trattino e' dello ione prima"][0]), IONI["il trattino e' dello ione prima"][1])]
        == ["segni solo nel PDF: ''  solo nel .md: '\u2212'"] and lavorato == [(0, {"stato": "chiuso", "esito": "", "chi": "", "quando": "", "commento": ""}),
                                                                     (0, {"stato": "chiuso", **SUA})], str(lavorato))


def con_codici(codici):
    pg = PaginaZone(righe(("con " + verifica.PEZZO + "T e", 100, 500)))
    pg.codici_dei_pezzi = codici
    return verifica.Pagina.contesto(pg, 4)


def illeggibile(testo_pdf, md, pezzi=None, rovinati=(), filigrana=(), tipo="testo"):
    # pezzi: i caratteri che erano un codice senza valore e che la pagina ha riconosciuto come pezzi di una barra alta
    f, pg = confronta(righe((testo_pdf, 100, 500)), md)
    pg.filigrana = filigrana
    pg.codici_dei_pezzi = pezzi or {}
    pg.err = [n in rovinati for n in range(len(pg.ch))]
    f.punti = []
    f.elementi = [{"tipo": tipo, "fonti": [{"p": 0, "i": 0, "s": None, "bbox": [0, 0, 1, 1]}]}]
    f.illeggibili()
    return [(p["tipo"], p["segno"]["caratteri"]) for p in f.punti]


passata("un carattere senza codice ha il segno sul suo posto; se nel PDF ce ne sono piu' che nel .md, su tutti",
        illeggibile("con \x01T=0 e", "con \ufffdT=0 e") == [("carattere illeggibile", [4])]
        and illeggibile("\x01 con \x04 e \x03T", "con \ufffdT") == [("carattere illeggibile", [0, 6, 10])]
        and illeggibile("co\x02 con \x01T e an\x02", "con \ufffdT e an") == [("carattere illeggibile", [8])]
        and illeggibile("con xT e", "con \ufffdT e", {4: "\x0c"}) == [("carattere illeggibile", [4])]
        # la finestra, da cui nasce l'identificativo, porta il codice del PDF, e non il segno che la pagina da' al pezzo
        and con_codici({4: "\x0c"}) == "con \u25a1T e" and con_codici({4: "k"}) == "con kT e"
        # U+0002 e' anche il codice di un «×» che il font non sa tradurre: li' il PDF lo segna rovinato
        and illeggibile("68 \x02 4 e an\x02", "68 \ufffd 4 e an", rovinati={3}) == [("carattere illeggibile", [3])]
        # accanto a un esponente gia' scritto, nel testo e in una cella
        and [illeggibile("5 ms\x011 e", x, tipo=y) for x, y in (("5 ms⁻¹\ufffd1 e", "testo"), ("| 5 ms⁻¹\ufffd$^{1}$ | e |", "tabella"))] == [[("carattere illeggibile", [4])]] * 2,
        str([illeggibile("con \x01T=0 e", "con \ufffdT=0 e"), illeggibile("co\x02 con \x01T e an\x02", "con \ufffdT e an")]))

def in_apice(prima, su, dopo, md, che=lambda p: p["nota"]):
    # un tratto piccolo e alzato fra due tratti della riga: le note dei punti sui segni, o la correzione che propongono
    x = 100 + 5 * len(prima)
    f, _ = confronta(righe((prima, 100, 500)) + [(ch, x + 3 * k, 504, 6) for k, ch in enumerate(su)] + righe((dopo, x + 3 * len(su), 500)), md)
    return [che(p) for p in f.punti if p["tipo"] == "segno"]


# «kg-1», con il trattino, e «*–co-first»: del trattino in apice il .md porta un segno solo, e ogni altro meno in piu' o in meno si dice
in_piu, in_meno, in_meno_ = "segni solo nel PDF: ''  solo nel .md: '−'", "segni solo nel PDF: '⁻'  solo nel .md: ''", "segni solo nel PDF: '−'  solo nel .md: ''"
esponenti = {m: in_apice("the flux of 2 kg", "-1", " was read", "the flux of " + m + " was read") for m in (
    "2 kg⁻¹", "2 kg$^{-1}$", r"$2\,\mathrm{kg}^{-1}$", "2 kg-1", "2 kg- 1", "−2 kg⁻¹", "2 −kg⁻¹", r"$-2\,\mathrm{kg}^{-1}$", "2 kg$^{--1}$", "2 kg$^{-1}-$",
    "2 kg¹", "2 kg$^{1}$", r"$2\,\mathrm{kg}^{1}$")}
richiami = {m: in_apice("", "*–", "co-first authors of the text", m + " authors of the text") for m in (
    "$^{*-}$co-first", "$^{*}$–co-first", r"\*–co-first", "$^{*}$co-first", "$^{*--}$co-first")}
cariche = {m: in_apice("the salt gives Cl", "–", " ions", "the salt gives " + m + " ions") for m in (
    "Cl⁻", "Cl$^{-}$", r"$\mathrm{Cl}^{-}$", "Cl-", r"$\mathrm{Cl}^{--}$", r"$\mathrm{Cl}$", "Cl")}
passata("il meno di un esponente o di una carica che il PDF scrive con un trattino e' un segno solo: il .md che lo porta in apice, in una formula o in linea non "
        "apre un punto, uno di troppo, ovunque stia, o il suo che manca si'; il trattino di un richiamo conta solo dove il .md lo porta nell'apice",
        list(esponenti.values()) == [[]] * 5 + [[in_piu]] * 5 + [[in_meno]] * 2 + [[in_meno_]] and list(richiami.values()) == [[]] * 4 + [[in_piu]]
        and list(cariche.values()) == [[]] * 4 + [[in_piu]] + [[in_meno]] * 2
        # un intervallo di richiami: il trattino in linea e' quello della pagina, e il meno accanto e' di troppo
        and [in_apice("the gel in water", "5,11–13", " here", "the gel in water" + m + " here") for m in ("$^{5,11-13}$", "5,11–13", "5,11–−13", "5,1113")] == [[], [], [in_piu], [in_meno]]
        # una carica tolta a uno ione e data a un altro: il conto torna, e i due posti no
        # il segno senza codice di un esponente non si sa quale sia, e il .md che ha il meno non si contraddice; sulla riga puo' essere un altro segno
        and [in_apice("a rate of 3 L day", "\x031", " per", "a rate of 3 L " + m + " per") for m in ("day⁻¹", "day$^{-1}$", "day-1")] == [[]] * 3
        and [p["nota"] for p in confronta(righe(("the value of \x035 here", 100, 500)), "the value of −5 here")[0].punti] == [in_piu]
        and in_apice("the Br and Cl", "–", " ions", r"the $\mathrm{Br}^{-}$ and $\mathrm{Cl}$ ions") == ["segni solo nel PDF: '⁻'  solo nel .md: '−'"]
        and in_apice("the Cl, *", "–", " ions", r"the $\mathrm{Cl}^{-}$, $^{*}$ ions") == [in_piu]
        # la correzione proposta lo mette in apice, dove lo strato di testo lo porta in linea
        and [in_apice("the flux of 2 kg", "-1", " was read", "the flux of " + m + " was read", lambda p: (p.get("proposta") or {}).get("dopo")) for m in ("2 kg¹", "−2 kg⁻¹")]
        == [["2 kg⁻¹ was"], ["of 2 kg⁻¹"]] and in_apice("the salt gives Cl", "–", " ions", "the salt gives Cl ions", lambda p: (p.get("proposta") or {}).get("dopo")) == ["Cl⁻ ions"]
        # accanto alla carica, il trattino in linea della parola dopo
        and [in_apice("the salt gives Cl", "–", "–often", "the salt gives " + m + " often".strip()) for m in (r"$\mathrm{Cl}^{-}$–", r"$\mathrm{Cl}$–", "Cl––")] == [[], [in_meno], []],
        str([esponenti, richiami, cariche]))


def fra_cifre(md, *righe_):
    return [(p["nota"], (p.get("proposta") or {}).get("dopo")) for p in confronta(righe(*righe_), md)[0].punti]


UNA, DUE = ("kept at 10–20 C for 5-9 h with 1020 g", 100, 500), (("number 1616-", 100, 500), ("3028 of the text", 100, 488))
solo_pdf, solo_md = "segni solo nel PDF: '–'  solo nel .md: ''", "segni solo nel PDF: ''  solo nel .md: '–'"
interi = [fra_cifre(m, UNA) for m in ("kept at 10–20 C for 5-9 h with 1020 g", "kept at 10-20 C for 5–9 h with 1020 g", "kept at $10$–$20$ C for $5-9$ h with 1020 g", "kept at [10–20](https://a.example/b-1) C for 5~9 h with 1020 g")] \
    + [fra_cifre(m, *DUE) for m in ("number 1616-3028 of the text", "number 1616- 3028 of the text")]
guasti = [fra_cifre("kept at 1020 C for 5-9 h with 1020 g", UNA), fra_cifre("kept at $10$$20$ C for 5-9 h with 1020 g", UNA), fra_cifre("kept at 10–20 C for 5-9 h with 10–20 g", UNA), fra_cifre("number 16163028 of the text", *DUE)]
passata("un trattino fra due cifre che la pagina stampa e il .md ha perso, o che ha solo il .md, apre un punto con la sua correzione, anche a cavallo di due righe; con un altro "
        "segno, uno spazio, in una formula o in un collegamento il .md lo tiene",
        interi == [[]] * 6 and [[n for n, _ in x] for x in guasti] == [[solo_pdf], [solo_pdf], [solo_md], [solo_pdf]] and "10–20" in guasti[0][0][1] and "1020" in guasti[2][0][1],
        str([interi, guasti]))
# un trattino dell'indirizzo di un collegamento non sta fra le due cifre
indirizzo = [fra_cifre("the sum [10](https://a.example/b-1)20 here", ("the sum " + x + " here", 100, 500)) for x in ("1020", "10–20")]
passata("il trattino di un indirizzo non vale per quello fra le due cifre, ne' ne fa uno di troppo", [[n for n, _ in x] for x in indirizzo] == [[], [solo_pdf]], str(indirizzo))


def cella_con(stampata, letta, prima="Gel", **pagina):
    # una riga di tabella la cui cella non e' di soli numeri: le note dei suoi problemi. Con un'altra parola nella prima colonna la riga vi si ferma
    car = righe(("Name", 100, 500), ("Range", 200, 500), ("Gel", 100, 480)) + (righe((stampata, 200, 480)) if isinstance(stampata, str) else stampata)
    return [x.partition("colonna 2: ")[2] for x in note_di(car + righe(("Salt", 100, 460), ("30 C", 200, 460)), ("Name", "Range"), (prima, letta), ("Salt", "30 C"), **pagina)[0]]


def composta(*pezzi):
    # una cella composta da sinistra: di ogni pezzo il testo, di quanto e' alzato (0 in linea, se no a corpo 7) e di quanto torna indietro
    out, x = [], 200
    for testo, alto, indietro in pezzi:
        passo = 3.5 if alto else 5
        x -= indietro
        out += [(c, x + passo * k, 480 + alto, 7 if alto else 10) for k, c in enumerate(testo)]
        x += passo * len(testo)
    return out


celle_ = [cella_con(*x) for x in (("10–20 C", "10–20 C"), ("10–20 C", "10-20 C"), ("10–20 C", "1020 C"), ("1020 C", "10–20 C"))]
passata("anche in una cella di tabella che non e' di soli numeri", celle_ == [[], [], [solo_pdf], [solo_md]], str(celle_))
KG, UNO, IONE, SOLFATO = (composta(("5 kg", 0, 0), (x, 4, 0), (" d", 0, 0)) for x in ("\u22121", "1", "\u2013", "2\u2212"))
SOLFATO = composta(("SO", 0, 0), ("2\u2212", 4, 0), ("4", -3, 7), (" ion", 0, -3.5))
MEZZO, DIECI = composta(("8 ", 0, 0), ("1", 4, 0), ("2", -3, 3.5), (" kg", 0, 0)), composta(("10", 0, 0), ("\u22125", 4, 0), ("\u201310", 0, 0), ("\u22126", 4, 0), (" M", 0, 0))
perso, di_troppo = "segni solo nel PDF: '\u2212'  solo nel .md: ''", "segni solo nel PDF: ''  solo nel .md: '\u2212'"
meno = {letta: cella_con(stampata, letta) for stampata, letta in (
    (KG, "5 kg<sup>1</sup> d"), (KG, "5 <eq>\\mathrm{kg}^{1}</eq> d"), (IONE, "5 kg d"), ("\u221220 C", "20 C"), ("T = \u221220 C", "T = 20 C"), ("a \u2212 b C", "a b C"), (DIECI, "10<sup>-5</sup>-10<sup>6</sup> M"),
    (UNO, "5 kg<sup>-1</sup> d"), ("20 C", "-20 C"))}
giuste = {letta: cella_con(stampata, letta) for stampata, letta in (
    (KG, "5 kg<sup>-1</sup> d"), (KG, "5 kg<sup>\u20131</sup> d"), (KG, "5 <eq>\\mathrm{kg}^{-1}</eq> d"), (IONE, "5 kg<sup>-</sup> d"), ("\u221220 C", "-20 C"), ("\u223c20 C", "<eq>\\sim 20</eq> C"),
    (composta(("Gel", 0, 0), ("TM", 4, 0), (" A", 0, 0)), "Gel\u2122 A"), (composta(("A ", 0, 0), ("k", 5, -5), ("\u2192 B", 0, 8.5)), "<eq>A \\xrightarrow{k} B</eq>"),
    ("SP-1 gel", "SP1 gel"), ("on\u2212off C", "onoff C"), ("a \u2212 b C", "<eq>a - b</eq> C"), ("5\u22127 h", "5-7 h"), (DIECI, "10<sup>-5</sup>-10<sup>-6</sup> M"), (MEZZO, "8 1/2 kg"), (MEZZO, "8 \u00bd kg"),
    (SOLFATO, "<eq>\\mathrm{SO}_{4}^{2-}</eq> ion"), (SOLFATO, "<eq>\\mathrm{SO}^{2-}_{4}</eq> ion"))}
passata("in una cella che nessuno ha toccato si dice, una volta sola, il meno di un esponente, «kg⁻¹», di uno ione o di un numero, «−20 C», che ha uno solo fra la pagina e il .md, "
        "anche dove la riga si ferma alla prima colonna; il trattino di una parola, un altro codice, «½» a due piani, «™», il testo sopra una freccia e un apice scritto prima del pedice tacciono",
        list(meno.values()) == [[perso]] * 2 + [[perso.replace("\u2212", "\u2013")]] + [[perso]] * 4 + [[di_troppo]] * 2 and not any(giuste.values())
        and cella_con("\u22125.2", "5.2") == ["segni meno: nel PDF 1, nel .md 0"] and cella_con(KG, "5 kg<sup>1</sup> d", "Gal") == ["", perso] and cella_con(KG, "5 kg<sup>-1</sup> d", "Gal") == [""]
        and [len(cella_con(composta(("Re", 0, 0), ("1/2", 4, 0)), x)) for x in ("<eq>\\mathrm{Re}1/2</eq>", "Re1/2")] == [1, 1], str([meno, {k: x for k, x in giuste.items() if x}]))
# colonne strette: il meno di uno ione sta nella cella prima, e il trattino fra due numeri e' una cella sua
strette = note_di(righe(("Ion", 100, 500), ("From", 125, 500), ("to", 155, 500), ("Dose", 170, 500), ("Cl", 100, 480)) + [("\u2212", 110, 484, 7)]
                  + righe(("5 mM", 125, 480), ("\u2013", 155, 480), ("20 mM", 170, 480), ("Salt", 100, 460), ("7 mM", 125, 460), ("\u2013", 155, 460), ("30 mM", 170, 460)),
                  ("Ion", "From", "to", "Dose"), ("Cl<sup>-</sup>", "5 mM", "\u2013", "20 mM"), ("Salt", "7 mM", "\u2013", "30 mM"))[0]
passata("il meno di una cella vicina, e un trattino che e' una cella sua, non mancano alla cella che hanno accanto", strette == [], str(strette))
QUASI = righe(("up to 10", 200, 480)) + [("5", 240, 484, 9)] + righe((" m", 245, 480))
quasi = [cella_con(QUASI, x) for x in ("up to 105 m", "up to 10<sup>5</sup> m")]
passata("un indice in linea si dice anche se la pagina lo stampa grande quasi come le lettere, e uno di cui il PDF non dice la grandezza non ferma il confronto",
        len(cella_con([(*x[:3], 0) if x[0] == "5" else x for x in QUASI], "up to 105 m")) == 1 and quasi == [["apici e pedici diversi: '5': nel PDF \u00e8 apice, nel .md \u00e8 in linea"], []], str(quasi))
# nel posto di un trattino la pagina non stampa niente, stampa solo la cifra che gli sta sopra, o lui; o il colore e' cosi' chiaro che non si vede nemmeno la cifra
vero_disegno = verifica.disegno_carattere
nascosti = {letta: [len(cella_con(stampata, letta, disegno=x)) for x in ((0.6, 0), (0.6, 0.6), (0.6, 4), (0, 0))] for stampata, letta in (
    ("10–20 C", "1020 C"), ("-11.6", "11.6"), ("\u221220 C", "20 C"), ("a \u2212 b C", "a b C"), (composta(("Cl", 0, 0), ("\u2212", 4, 0)), "Cl"))}
passata("di una cella non conta un trattino che il PDF porta, la pagina non stampa e il .md non ha; conta dove non si puo' guardare: su una pagina girata, o dove non si vede "
        "nemmeno la cifra che ha accanto. Quello che il .md ha non si guarda, perche' disegnarlo costa",
        list(nascosti.values()) == [[0, 0, 1, 1]] * 5 and len(cella_con("-11.6", "11.6", disegno=(0.6, 0), girata=True)) == 1
        and [cella_con(x, x, disegno=()) for x in ("10–20 C", "-11.6", "\u221220 C")] == [[]] * 3, str(nascosti))
# lo stesso trattino con il codice di fine riga, di sillabazione, o senza un codice; di questo dice la pagina se e' una barra piena
FINE_RIGA, SENZA = composta(("5 kg", 0, 0), ("\x021", 4, 0), (" d", 0, 0)), composta(("4.02*10", 0, 0), ("\x034", 4, 0))
codici = [cella_con(*x) for x in (("10\x0220 C", "10-20 C"), ("10\u00ad20 C", "10-20 C"), ("1\u00ad2", "1-2"), ("1\x022", "1-2"), ("\u201111.6", "\u201111.6"), ("10~20 C", "10–20 C"), (FINE_RIGA, "5 kg<sup>-1</sup> d"),
                                  (FINE_RIGA, "5 kg<sup>1</sup> d"))]
DI_PIU = ["segni meno: nel PDF 0, nel .md 1"]
senza = {(letta, x): cella_con(SENZA, letta, disegno=x) for letta in ("4.02*10<sup>-4</sup>", "4.02*10-4", "4.02*10<sup>4</sup>") for x in ((0.6, 15), (0.6, 1), (0.6, 9, 60))}
verifica.disegno_carattere = vero_disegno
passata("un trattino di una cella e' lui qualunque codice gli dia lo strato di testo, e anche senza un codice se la pagina vi stampa una barra piena: «10⁻⁴» letto «10-4» ha perso il solo esponente",
        codici == [[]] * 7 + [[perso]] and list(senza.values()) == [[], DI_PIU, DI_PIU, ["apici e pedici diversi: '4': nel PDF è apice, nel .md è in linea"], DI_PIU, DI_PIU, ["segni meno: nel PDF 1, nel .md 0"], [], []],
        str([codici, senza]))
# gli altri segni che cambiano il significato, in una cella che nessuno ha toccato: come li scrive ogni lettura, e tolti o cambiati
in_piu_modi = {"< 0.05": ("&lt; 0.05", "<eq><</eq> 0.05", "<eq>\\lt 0.05</eq>"), "5 ± 2": ("5 ± 2", "<eq>5 \\pm 2</eq>"), "5 × 2 m": ("5 × 2 m", "<eq>5 \\times 2</eq> m"), "50%": ("50 %", "<eq>50\\%</eq>"),
               "25 °C": ("25 ◦C", "25 ℃", "25 ºC", "25<sup>∘</sup>C", "<eq>25^{\\circ}\\mathrm{C}</eq>"), "25 ℃": ("25 °C", "25 ℃"), "25 ºC": ("25 °C", "25 ºC"), "nº 5": ("nº 5",), "(25) a": ("(25) a", "<eq>\\left(25\\right)</eq> a"),
               "≤ 5": ("⩽ 5", "<eq>\\leq 5</eq>", "<eq>\\leqslant 5</eq>"), "a, b/c": ("a b c",), "5 \x01 2": ("5 ± 2",)}
guasti_ = {("< 0.05", "0.05"): "<|", ("< 0.05", "≤ 0.05"): "<|≤", ("5 ± 2", "5 + 2"): "±|+", ("5 ± 2 g", "5 2 g"): "±|", ("5 × 2 m", "5 2 m"): "×|", ("50%", "50"): "%|", ("25 °C", "25 C"): "°|", ("25 ℃", "25 C"): "°|",
           ("(25)", "25"): "()|", ("[25] a", "(25) a"): "[]|()", ("20 C", "20 °C"): "|°", ("20 C", "20 ℃"): "|°", ("−5 ± 2%", "5 2"): "−±%|", ("−5 b (2)", "5 b 2"): "−()|", ("10–20%", "1020"): "−%|"}
giusti_ = {k: x for k, v in in_piu_modi.items() if (x := [cella_con(k, y) for y in v if cella_con(k, y)])}
detti_ = {k: x for k, v in guasti_.items() if (x := cella_con(*k)) != ["segni solo nel PDF: '" + v.replace("|", "'  solo nel .md: '") + "'"]}
passata("in una cella che nessuno ha toccato si dice, una volta sola e insieme al meno, ogni segno che cambia il significato e che ha uno solo fra la pagina e il .md: un confronto, «±», «×», "
        "«%», «°», una parentesi. Scritto in un altro modo e' lo stesso, e una virgola o una barra non contano",
        not giusti_ and not detti_, str([giusti_, detti_]))
# un codice che non dice quale segno e', un sosia del grado, una macchia, e le lettere di una frazione, che la pagina scrive in un altro ordine
FRAZIONI = [("(", 195, 480, 10), ("a", 201, 485, 10), ("b", 201, 474, 10), (")", 207, 480, 10), ("c", 219, 485, 10), ("d", 219, 474, 10)] + righe((" = 5 C", 230, 480))
taciute = {x[:2]: cella_con(*x[:2], **dict(x[2:])) for x in (("54.8 \x01C", "54.8 °C"), ("54.8 \x03C", "54.8 °C"), ('92 "C', "92 °C"), ("92 *C", "92 °C"), ("1.79 \x05 10", "1.79 × 10"), ("x \x03 5", "x ≤ 5"), ("5‡ a", "5% a"), ("a \u239bb", "a (b"), ("◦ item", "item"),
                                                             ("25 C", "25 °C", ("macchie", [(211, 482, 214, 488)])))}
passata("in una cella un segno che lo strato di testo non sa dire, un sosia del grado, o una macchia dove il .md ha il segno, tacciono; e cosi' una cella di due frazioni, di cui la pagina scrive le lettere in un altro ordine",
        not any(taciute.values()) and [cella_con("25 C", "25 °C", macchie=[(300, 482, 303, 488)], girata=x) for x in (False, True)] == [["segni solo nel PDF: ''  solo nel .md: '°'"], []]
        and cella_con(FRAZIONI, "<eq>\\frac{a}{b}\\frac{c}{d} = 5</eq> °C") == cella_con(FRAZIONI, "<eq>\\left(\\frac{a}{b}\\right)\\frac{c}{d} 5</eq> C") == [], str(taciute))
passata("di un segno accanto a una lettera di un altro font ci si fida se il suo scrive le parole; una parentesi alta, che abbraccia piu' righe, non dice di quale cella e'",
        [cella_con(x, "x []", simboli=y) for x, y in (("x [%]", "x"), ("x [%]", "%"), ("x []", "x"))] == [["segni solo nel PDF: '%'  solo nel .md: ''"], [], []]
        and [cella_con("(a) x", "a) x", alte=x) for x in ("", "(")] == [["segni solo nel PDF: '('  solo nel .md: ''"], []], "")
passata("di una tabella stampata di traverso i segni si confrontano come di una dritta", [cella_con("50% a", x, capovolta=True) for x in ("50% a", "50 a")] == [[], ["segni solo nel PDF: '%'  solo nel .md: ''"]],
        str([cella_con("50% a", x, capovolta=True) for x in ("50% a", "50 a")]))
# la tabella dei simboli ha detto che cosa sono: li' si sa
SIMBOLI = {"\x03": "°", "=": "/"}
note_simboli = {x: cella_con(*x, tradotti=SIMBOLI) for x in (("a (\x03C)", "a (°C)"), ("a kg=kg", "a kg/kg"), ("a (\x03C)", "a (-C)"), ("a kg=kg", "a kg=kg"), ("a 60 \x03C", "a 60-C"), ("a 40 \x03C 0 \x03C", "a 40 °C 0 C"), ("a 5 =C", "a 5 °C"))}
passata("di un codice che la tabella dei simboli traduce si sa il segno: «(-C)» per «(°C)», «kg=kg» per «kg/kg» e «60-C» per «60 °C» si dicono",
        list(note_simboli.values()) == [[], []] + [[nota] for nota in ("segni solo nel PDF: '°'  solo nel .md: ''", "segni solo nel PDF: ''  solo nel .md: '='", "segni solo nel PDF: '°'  solo nel .md: ''", "segni solo nel PDF: '°'  solo nel .md: ''", "segni solo nel PDF: ''  solo nel .md: '°'")], str(note_simboli))
senza_grandezza = [note_di([(*x[:3], 0) for x in righe(("Name", 100, 500), ("Rate", 200, 500), ("Al", 100, 480), ("5%", 200, 480))], ("Name", "Rate"), ("Al", x), disegnate=[("(", 0.5, 0.3, 0.5)])[0] for x in ("5%", "5")]
passata("di un carattere di cui il PDF non dice la grandezza il confronto dei segni non si ferma", senza_grandezza == [[], ["cella riga 2, colonna 2: segni solo nel PDF: '%'  solo nel .md: ''"]], str(senza_grandezza))
passata("un segno che il PDF porta e la pagina non stampa non manca, e una parentesi che la pagina disegna e lo strato di testo non porta non e' di troppo nel .md",
        [len(cella_con("50% a", "50 a", disegno=x)) for x in ((0.6, 0), (0.6, 0.9))] == [0, 1]
        and [cella_con("25 a", x, disegnate=[("(", 197 / 600, 0.38, 0.42), (")", 211 / 600, 0.38, 0.42)]) for x in ("(25) a", "25 a")] == [[], []], "")


def con_le_unita(*unita, sotto=8):
    # le unita' stampate su una riga sotto i nomi, piu' vicine a loro che a ogni altra lettera: la lettura ne fa una riga di soli segni
    return note_di(righe(*((x, 100 + 100 * k, 500) for k, x in enumerate(("Gel", "Rate", "Mass", "Flux"))), *(("(%)", 200 + 100 * k, 500 - sotto) for k in range(3)),
                         *((x, 100 + 100 * k, 480 - sotto) for k, x in enumerate(("Al", "5", "6", "7")))), ("Gel", "Rate", "Mass", "Flux"), ("", *unita), ("Al", "5", "6", "7"))[0]


unita_ = [[con_le_unita(*x, sotto=y) for x in (("(%)",) * 3, ("(%)", "()", "(%)"), ("(%)", "(‰)", "(%)"))] for y in (8, 11)]
con_le_unita("(%)", "()", "(%)", sotto=22)
riga_vicina = note_di.righe
# una parentesi piu' vicina alla cella prima; il segno di una riga fitta sotto quella accanto; e una cella che e' un segno solo
altra_cella = note_di(righe(("Name", 100, 500), ("Range", 200, 500), ("Gel", 100, 480), ("25 °C", 200, 480), ("Salt", 100, 460), ("30 °C", 200, 460)), ("Name", "Range"), ("Gel", "25 ℃"), ("Salt", "30 C"))[0]
# la parentesi dopo un apice sta piu' vicina alla lettera prima: se un'altra manca altrove, a questa cella non manca
# in tabella «±» sta in una cella e da solo in un'altra: mancano tutti e due, manca quello della cella, o quello da solo il .md l'ha messo altrove; e una riga che non torna
CON_E_SENZA = righe(("Name", 100, 500), ("Range", 200, 500), ("Gel", 100, 480), ("5 ± 2", 200, 480), ("Al", 100, 460), ("±", 200, 460), ("Cu", 100, 440), ("7 m", 200, 440))
due_volte = [[x.replace("segni solo nel PDF: '±'  solo nel .md: ''", "±") for x in note_di(CON_E_SENZA, ("Name", "Range"), ("Gel", a_), (nome_, b_), ("Cu", c_))[0]]
             for a_, nome_, b_, c_ in (("5 2", "Al", "", "7 m"), ("5 2", "Al", "±", "7 m"), ("5 2", "Al", "", "± 7 m"), ("5 ± 2", "Ab", "", "7 m"))]
sotto_il_nome = [note_di(righe(("Name", 100, 500), ("RH", 200, 500)) + [("0", 210, 497, 7)] + righe(("(%)", 199, 490), ("Al", 100, 470), ("5", 200, 470)), ("Name", "RH<sub>0</sub>"), ("", x), ("Al", "5"))[0] for x in ("(%)", "()")]
a_capo = [note_di(righe(("Name", 100, 500), ("Mass", 200, 500), ("Gel", 100, 480), ("5%", 200, 485), ("wet", 200, 474), ("Salt", 100, 450), ("7%", 200, 450)), ("Name", "Mass"), ("Gel", "5% wet"), ("Salt", x))[0] for x in ("7%", "7")]
prima_di_un_apice = [note_di(righe(("Name", 100, 500), ("Mass", 200, 500), ("Gel", 100, 480), ("(", 200, 480)) + [("3", 205, 484, 7)] + righe(("He)", 209, 480), ("Salt", 100, 460), ("(kg)", 200, 460)), ("Name", "Mass"), ("Gel", x), ("Salt", y))[0]
                     for x, y in (("(<sup>3</sup>He)", "(kg)"), ("(<sup>3</sup>He)", "kg)"), ("<sup>3</sup>He)", "(kg)"))]
dopo_un_apice = [note_di(righe(("Name", 100, 500), ("Mass", 200, 500), ("Gel", 100, 480), ("(kg m", 200, 480)) + [("3", 225, 484, 7)] + righe((")", 229, 480), ("Salt", 100, 460), ("(kg)", 200, 460)), ("Name", "Mass"), ("Gel", x), ("Salt", y))[0]
                 for x, y in (("(kg m<sup>3</sup>)", "(kg)"), ("(kg m<sup>3</sup>)", "(kg"), ("(kg m<sup>3</sup>", "(kg)"))]
attaccata = [note_di(righe(("Name", 100, 500), ("(a) x", 200, 500), ("(%)", 200, 490), ("Al", 100, 470), ("5", 200, 470)), ("Name", x), ("", "(%)"), ("Al", "5"))[0] for x in ("(a) x", "a) x")]
spostata = [note_di(righe(("Name", 100, 500), ("Rate", 200, 500), ("x5", 180, 480), ("(", 191, 480), ("7)", 203, 480), ("Al", 100, 460), ("6%", 200, 460)), ("Name", "Rate"), ("x5", x), ("Al", y))[0] for x, y in (("(7)", "6%"), ("(7)", "6"), ("7)", "6%"))]
fitta = [note_di(righe(("Name", 100, 500), ("Rate", 200, 500), ("Al", 100, 480), ("55", 200, 480), ("Cu", 100, 473), ("7%", 200, 473)), ("Name", "Rate"), ("Al", "55"), ("Cu", x))[0] for x in ("7%", "7")]
solo_un_segno = [note_di(righe(("Name", 100, 500), ("Sign", 200, 500), ("Gel", 100, 480), ("±", 200, 480), ("Al", 100, 460), ("+", 200, 460)), ("Name", "Sign"), ("Gel", x), ("Al", "+"))[0] for x in ("±", "+", "")]
passata("un segno manca solo se manca nel conto di tutta la tabella: stampato piu' vicino alla cella o alla riga accanto non manca a nessuna. Quando manca si dice una volta, e di una cella che e' un segno solo lo si dice della riga",
        unita_ == [[[], *([f"{x}segni solo nel PDF: '%'  solo nel .md: '{y}'"] for y in ("", "‰"))] for x in ("cella riga 1, colonna 3: ", "in una cella di soli segni, ")]
        and altra_cella == ["cella riga 3, colonna 2: segni solo nel PDF: '°'  solo nel .md: ''"] and due_volte[:3] == [["cella riga 2, colonna 2: ±", "in una cella di soli segni, ±"], ["cella riga 2, colonna 2: ±"], ["cella riga 2, colonna 2: ±"]] and len(due_volte[3]) == 1 and "±" not in due_volte[3][0]
        and sotto_il_nome == [[], ["cella riga 1, colonna 2: segni solo nel PDF: '%'  solo nel .md: ''"]] and a_capo == [[], ["cella riga 3, colonna 2: segni solo nel PDF: '%'  solo nel .md: ''"]] and prima_di_un_apice == [[]] + [[f"cella riga {k}, colonna 2: segni solo nel PDF: '('  solo nel .md: ''"] for k in (3, 2)]
        and dopo_un_apice == [[]] + [[f"cella riga {k}, colonna 2: segni solo nel PDF: ')'  solo nel .md: ''"] for k in (3, 2)] and attaccata == [[], ["cella riga 1, colonna 2: segni solo nel PDF: '('  solo nel .md: ''"]] and [len(x) for x in spostata] == [0, 1, 1] and riga_vicina == ["Al567"] and fitta == [[], ["cella riga 3, colonna 2: segni solo nel PDF: '%'  solo nel .md: ''"]]
        and solo_un_segno == [[]] + [[f"in una cella di soli segni, segni solo nel PDF: '±'  solo nel .md: '{x}'"] for x in ("+", "")], str([unita_, altra_cella, due_volte, sotto_il_nome, a_capo, prima_di_un_apice, dopo_un_apice, attaccata, spostata, riga_vicina, fitta, solo_un_segno]))
# piu' indici sbagliati nella stessa cella: un punto, che li dice tutti
CP, DUE = composta(("c", 0, 0), ("p;s;dry", -3, 0)), composta(("k", 0, 0), ("s", -3, 0), (" 10", 0, 0), ("5", 4, 0), (" m", 0, 0))
IN_LINEA = "': nel PDF è {}, nel .md è {}"
CARICA, GRADI = composta(("5 Ca", 0, 0), ("2+", 4, 0), (" ion", 0, 0)), composta(("25", 0, 0), ("◦", 4, 0), ("C", 0, 0))
# sotto una lettera piu' piccola di quelle della tabella, la coda di un indice lungo e' troppo lontana perche' se ne sappia l'altezza
LUNGO = [("T", 200, 480, 8)] + [(c, 204 + 2.6 * k, 478.6, 5.2) for k, c in enumerate("pro_air")]
piu_indici = {x: cella_con(p_, x) for p_, x in ((LUNGO, "Tpro_air"), (CARICA, "5 Ca2+ ion"), (GRADI, "<eq>25_{\\circ}\\mathrm{C}</eq>"), (CP, "<eq>c_{p;s;dry}</eq>"), (CP, "<eq>c_{p};s;dry</eq>"), (CP, "cp;s;dry"), (DUE, "<eq>ks</eq> 105 m"), (DUE, "<eq>k^{s} 10_{5}</eq> m"))}
passata("di una cella con piu' indici che non tornano la nota li dice tutti, in un punto solo: ognuno intero, «s;dry» e non «s»",
        [x[0].partition("diversi: ")[2] if len(x) == 1 else x for x in piu_indici.values()] == ["'pro_air" + IN_LINEA.format("pedice", "in linea"), "'2+" + IN_LINEA.format("apice", "in linea"), "'° o ′" + IN_LINEA.format("apice", "pedice"), [], "'s;dry" + IN_LINEA.format("pedice", "in linea"), "'p;s;dry" + IN_LINEA.format("pedice", "in linea"),
         "'s" + IN_LINEA.format("pedice", "in linea") + "; '5" + IN_LINEA.format("apice", "in linea"), "'s" + IN_LINEA.format("pedice", "apice") + "; '5" + IN_LINEA.format("apice", "pedice")], str(piu_indici))
letta_male = {x: [p["nota"] for p in confronta(righe((x[0], 100, 500)), x[1])[0].punti if p["tipo"] == "segno"] for x in (
    ("the &-independent rate", r"the $M_{w}$-independent rate"), ("the 8-D-mannuronic acid", r"the $\beta$-D-mannuronic acid"), ("the 8D-mannuronic acid", r"the $\beta$-D-mannuronic acid"), ("the b-D mannuronic acid", "the b-D-mannuronic acid"))}
passata("un trattino della pagina vale anche accanto a una lettera che lo strato di testo legge male, «8-D» per «β-D»; uno che la pagina non ha e' di troppo, anche vicino a un altro",
        list(letta_male.values()) == [[], [], ["segni solo nel PDF: ''  solo nel .md: '‐'"], ["segni solo nel PDF: ''  solo nel .md: '‐'"]], str(letta_male))
passata("«º» dopo una cifra o prima di C e' il segno del grado, e non una lettera; in «nº» si', anche davanti a una parola che comincia con C, F o K",
        [len(confronta(righe((a_, 100, 500)), b_)[0].punti) for a_, b_ in (("at 24 ºC here", "at 24 °C here"), ("at 24 ºC here", "at 24 ºC here"), ("at 19º 28 N", "at 19° 28 N"), ("at 24 º C", "at 24 ° C"), ("the nº 5 is", "the nº 5 is"),
                                                                           ("grant nº CTQ2010 of", "grant nº CTQ2010 of"), ("grant Nº FIS2009 of", "grant Nº FIS2009 of"), ("a nº Karl is", "a nº Karl is"), ("the nº 5 is", "the n 5 is"), ("grant nº CTQ2010 of", "grant n CTQ2010 of"))] == [0] * 8 + [1, 1], "")
def dei_segni(car, md, **resto):
    return [(p["tipo"], p["nota"]) for p in confronta(righe((car, 100, 500)) if isinstance(car, str) else car, md, **resto)[0].punti if p["tipo"] in ("segno", "apice/pedice")]


manca_, avanza_ = ("segno", "segni solo nel PDF: '−'  solo nel .md: ''"), ("segno", "segni solo nel PDF: ''  solo nel .md: '−'")
DI_FILA = "from 5 to −3 C"
al_posto = {x: dei_segni(DI_FILA, x) for x in ("from 5 to -3 C", "from $5$ to $-3$ C", "from −5 to 3 C", "from 5 to 3 C", "from $-5$ to $3$ C", "from −5 to $3$ C")}
passata("un meno sta sul suo numero: nel testo «5 to −3» scritto «−5 to 3» manca da una parte ed e' di troppo dall'altra, dove i segni per il resto tornano. In una formula i segni si contano, e non si collocano",
        list(al_posto.values()) == [[], [], [manca_, avanza_], [manca_], [], []] and dei_segni("from 5 to −3 and −7", "from −5 to 3 and 7") == [("segno", "segni solo nel PDF: '−−'  solo nel .md: '−'")] and dei_segni("a = b and c d", "a b and c = d") == [] and dei_segni(DI_FILA, "from −5 to 3 C", macchie=[(121, 498, 124, 508)]) == [], str(al_posto))
concentrazioni = [dei_segni("the rate [A](t=0) is " + x, r"the rate $[A](t=0)$ is " + y) for x, y in (("5 or −6", "5 or −6"), ("5 or −6", "−5 or 6"))]
passata("una formula che somiglia a un collegamento, «[A](t=0)», resta una formula", concentrazioni == [[], [manca_, avanza_]], str(concentrazioni))
# una citazione fra quadre, in apice o in linea, rimanda alla stessa nota
def con_la_citazione(note, md, su=True, **resto):
    prima, dopo = "dry all year round.", " Although the gel"
    car = righe((prima, 100, 500)) + ([(c, 195 + 3 * k, 504, 6) for k, c in enumerate(note)] if su else righe((note, 195, 500))) + righe((dopo, 195 + (3 if su else 5) * len(note), 500))
    return [(p["tipo"], p["nota"].partition(" (")[0]) for p in confronta(car, prima + md + dopo)[0].punti]


ANDATA = r"$^{\lbrack}$[$^{1}$](https://a.example/b)$^{-}$[$^{3}$](https://a.example/c)$^{\rbrack}$"
zitte = {x: con_la_citazione(*x) for x in (("[1–3]", "[1–3]"), ("[1–3]", " [1–3]"), ("[1–3]", "$^{[1–3]}$"), ("[1–3]", "$^{[1-3]}$"), ("[1–3]", "$[1-3]$"), ("[1–3]", r"[$^{\lbrack 1–3\rbrack}$](https://a.example/b)"), ("[1–3]", ANDATA),
                                           ("[1–3]", "[[1–3]](https://a.example/b)"), ("[1–3]", "$^{[1-3]}$", False), ("[12–15]", "$^{[12-15]}$", False), ("[5,6]", "$^{[5,6]}$", False), ("[30]", "[[30]](https://a.example/b)", False))}
sbagliate = {x: con_la_citazione(*x) for x in (("[12–15]", "[12–16]"), ("[12–15]", "$^{[12-16]}$"), ("[12–15]", "[1215]"), ("[12–15]", "$^{[1215]}$"), ("[5,6]", "[56]"), ("[5,6]", "$^{[56]}$"), ("[12–15]", "[12–16]", False), ("[4]", ""))}
senza_quadre = [confronta(righe(("the water", 100, 500)) + [(c, 145 + 3 * k, 504, 6) for k, c in enumerate("10")] + righe((" is", 151, 500)), x)[0].punti for x in ("the $water_{10}$ is", "the $water^{10}$ is")]
celle_citate = [cella_con(composta(("Gel", 0, 0), (x, 4, 0)), y) for x, y in (("[12]", "Gel[12]"), ("[1–3]", "Gel[1–3]"), ("[a]", "Gel[a]"), ("12", "Gel12"), ("[12]", "Gel[13]"))] + [cella_con("Gel [12]", "Gel <sup>[12]</sup>")]
passata("una citazione fra quadre in apice nella pagina e in linea nel .md, o il contrario, non fa un punto, nel testo e nelle celle, nemmeno dentro un collegamento; il suo numero sbagliato si', e cosi' un apice senza quadre",
        not any(zitte.values()) and all(sbagliate.values()) and [len(x) > 0 for x in senza_quadre] == [True, False] and [len(x) for x in celle_citate] == [0, 0, 0, 1, 1, 0], str([zitte, sbagliate, celle_citate]))
# i segni che si dicono solo dove la pagina e' chiara: la percentuale, il grado e il meno di «2.5e-3»
altri_ = {x: dei_segni(*x) for x in (("a 5% salt", r"a $5\%$ salt"), ("at 25 ◦C now", r"at $25\,^{\circ}\mathrm{C}$ now"), ("at 25 ℃ now", "at 25 °C now"), ("at 25 °C now", "at 25 ℃ now"), ("at 25 °C ± 5% now", r"at $25 ℃ \pm 5\%$ now"), ("about 2.5e-3 g", "about 2.5e-3 g"), ("the SP-1 gel", "the SP1 gel"), ("the map of 5% salt", "the [map](https://a.example/a%20b) of 5% salt"),
                                     ("a 5% salt", "a 5 salt"), ("at 25 °C now", "at 25 C now"), ("about 2.5e-3 g", "about 2.5e3 g"), ("at 25 ℃ now", "at 25 C now"), ("at 25 C now", "at 25 °C now"), ("at 25 ∞C now", "at 25 °C now"), ("at 25C now", "at 25°C now"), ("about 50%", "about 50"))}
passata("nel testo si dicono anche la percentuale, il grado e il meno di «2.5e-3» che ha uno solo fra la pagina e il .md, anche in fondo; scritti in un altro modo no, ne' il trattino di un nome",
        list(altri_.values()) == [[]] * 8 + [[("segno", f"segni solo nel PDF: '{x}'  solo nel .md: ''")] for x in "%°−°"] + [[("segno", "segni solo nel PDF: ''  solo nel .md: '°'")]] * 3 + [[("segno", "segni solo nel PDF: '%'  solo nel .md: ''")]], str(altri_))
non_si_sa = {x: dei_segni(*x) for x in (("at 25 \x01C now", "at 25 °C now"), ('at 25 "C now', "at 25 °C now"), ("at 25 oC now", "at 25 °C now"), ("at 25 0C now", "at 25 °C now"), ("at 25 *C now", "at 25 °C now"), ("at 25 ªC now", "at 25 °C now"), ("at 25% now", "at 25 °C now"), ("a 5\ufffd salt", "a 5% salt"))}
passata("dove la pagina non e' chiara si tace: un carattere di controllo o senza codice, un sosia del grado, «\"», «o», «0», «*», un segno scritto con il codice di un altro da un font di simboli, una macchia che lo strato di testo non dice, il capo di una riga, il cerchietto sopra una lettera o quello di un elenco, un segno che lo strato di testo scrive dopo la sua lettera, o che il .md ha a due passi",
        not any(non_si_sa.values()) and dei_segni("at 25 C now", "at 25 °C now", macchie=[(126, 502, 129, 508)]) == dei_segni(righe(("at 25", 100, 500), ("C now", 100, 488)), "at 25 °C now") == [] and dei_segni("some 5% b", "some 5 b", simboli="%") == dei_segni("some 5% b", "some 5 b", simboli="%e") == dei_segni("some 5/ b", "some 5% b", simboli="/") == [] and dei_segni("some 5/ b", "some 5% b") != []
        and dei_segni(righe(("some 3 A", 100, 500)) + [("˚", 135.5, 500, 10)] + righe((" wide band", 140, 500)), r"some 3 $\mathring{A}$ wide band") == []
        and [len(dei_segni(x, y)) for x, y in (("◦ some item here", "some item here"), ("some f ∘ g here", "some f g here"), ("some 25 ° C here", "some 25 C here"))] == [0, 0, 1]
        and dei_segni(righe(("some 25 ", 100, 500)) + [("C", 145, 500, 10), ("°", 140, 500, 10)] + righe((" here", 150, 500)), "some 25 °C here", macchie=[(140, 502, 143, 508)]) == []
        and dei_segni(righe(("some ", 100, 500)) + [("°", 135, 500, 10)] + righe(("25", 125, 500), ("C here", 140, 500)), "some 25 °C here", macchie=[(135, 502, 138, 508)]) == []
        and dei_segni("some 25 °C here", "some 25 C° here") == dei_segni("some 25 °C here", r"some $25 \mathrm{C}^{\circ}$ here") == []
        and dei_segni("some 5% b × c", "some 5 b × c", simboli="%×") != [] and dei_segni("some 5% b \x03C", "some 5 b °C", simboli="%\x03", tradotti={10: "°"}) == [], str(non_si_sa))
# la barra, il punto in mezzo, la tilde e il primo: ogni forma che il .md puo' avere, e dove mancano
CDOT = stampata(("a value of 4.4·10", 10, 0), ("−12", 7, 4), (" in the", 10, 0))
IN_OGNI_FORMA = {"3/4": ("3/4", "$3/4$", r"$\frac{3}{4}$", "3⁄4", "3$/$4", "¾"), "¾": ("¾", "3/4", "3⁄4"), "5 kg/m": ("5 kg/m", r"$5\,\mathrm{kg/m}$"), "~5 g": ("~5 g", "∼5 g", r"$\sim$5 g", r"$\sim 5$ g", r"\~5 g"),
                 "5~10 g": ("5–10 g", "5-10 g", "5∼10 g"), "T′ g": ("T′ g", "T' g", "T’ g", "$T'$ g", r"$T^{\prime}$ g", r"T$^{\prime}$ g"), "5′-end": ("5'-end",), "5 kg·m": ("5 kg m", "5 kg⋅m"),
                 "dry and/or wet": ("dry and/or wet", "dry and or wet"), "10.1016/j.a.5": ("[10.1016/j.a.5](https://a.example/10.1016/j.a.5)",)}
forme = {(x, y): dei_segni(f"the value of {x} with it", f"the value of {y} with it") for x, yy in IN_OGNI_FORMA.items() for y in yy} | {
    ("4.4·10⁻¹²", y): dei_segni(CDOT, "a value of " + y + " in the") for y in ("4.4·10⁻¹²", r"$4.4 \cdot 10^{-12}$", r"4.4 $\cdot$ 10$^{-12}$", "4.4⋅10⁻¹²")} | {
    ("un elenco", 0): dei_segni(righe(("the bead of 2019", 100, 500), ("⋅ 3 samples of it", 100, 480)), "the bead of 2019\n- 3 samples of it"),
    ("un primo e un indice", 0): dei_segni([("T", 100, 500, 10), ("′", 105, 504, 7), ("1", 105, 497, 7)] + righe((" is here now", 110, 500)), "T₁′ is here now")}
solo_pdf, solo_md = (lambda x: [("segno", f"segni solo nel PDF: '{x}'  solo nel .md: ''")]), (lambda x: [("segno", f"segni solo nel PDF: ''  solo nel .md: '{x}'")])
in_alto_e_in_basso = lambda *x: stampata(*((y, 10, 0) if n % 2 == 0 else (y[1:], 7, 4 if y[0] == "^" else -2) for n, y in enumerate(x)))  # noqa: E731
# un'unita' con l'esponente, un simbolo con l'indice, un prefisso, le due «μ»: la barra persa, e quella di troppo; e quella che divide un'altra cosa
BARRE = {"kg/m³": ("a load of 5 kg/m", "^3", " with it"), "W/m²K": ("a flux of 5 W/m", "^2", "K with it"), "p/p₀": ("some value p/p", "_0", " with it"), "C/C₀": ("some value C/C", "_0", " with it"), "T₁/T₂": ("some value T", "_1", "/T", "_2", " with it"),
         **{x: (f"some value 3 {x} with it",) for x in ("kWh/L", "meq/L", "μM/s", "µg/mL", "nM/h", "lb/ft", "Nm/h", "mmol/min", "MPa/K")}}
barre = {x: (dei_segni(in_alto_e_in_basso(*pezzi), "".join(y.lstrip("^_") if n % 2 == 0 else y[1:].translate(verifica.pdf2md.APICI if y[0] == "^" else verifica.pdf2md.PEDICI) for n, y in enumerate(pezzi)).replace("/", z)) for z in ("/", " ")) for x, pezzi in BARRE.items()}
barre = {x: [*v] for x, v in barre.items()}
di_troppo_ = [dei_segni(in_alto_e_in_basso("a load of 5 kg m", "^3", " with it"), "a load of 5 kg/m³ with it"), dei_segni(in_alto_e_in_basso("some value C C", "_0", " with it"), "some value C/C₀ with it")]
spostate = [dei_segni(*x) for x in (("some 5 kg/m s with it", "some 5 kg m/s with it"), ("some 5 L m/h with it", "some 5 L/m h with it"), ("some 3/4 5 with it", "some 3 4/5 with it"))]
passata("la barra conta anche davanti a un'unita' con l'esponente o a un simbolo con l'indice, «kg/m³», «C/C₀», con ogni prefisso; e se passa a due passi divide un'altra cosa, «kg/m s» e «kg m/s»",
        all(v == [[], [("segno", "segni solo nel PDF: '/'  solo nel .md: ''")]] for v in barre.values()) and di_troppo_ == [[("segno", "segni solo nel PDF: ''  solo nel .md: '/'")]] * 2
        and all(sorted(x[1] for x in v) == ["segni solo nel PDF: ''  solo nel .md: '/'", "segni solo nel PDF: '/'  solo nel .md: ''"] for v in spostate), str([{k: v for k, v in barre.items() if v[0] or len(v[1]) != 1}, di_troppo_, spostate]))
# il primo e il secondo: quanti, di quale lettera, e comunque scritti
PRIMI_ = {**{("the f″ value of it", y): None for y in ("the f″ value of it", "the f'' value of it", 'the f" value of it', r"the f$^{\prime\prime}$ value of it", "the f′′ value of it")}, ("the “T′” value of it", 'the "T\'" value of it'): None,
          ("the f′ value of it", "the f″ value of it"): ("", "″"), ("the f″ value of it", "the f′ value of it"): ("″", ""), ("the f″ value of it", "the f' value of it"): ("″", ""), ("the f″ value of it", "the f value of it"): ("″", ""),
          **{(f"the f′{x} value of it", f"the f″{x} value of it"): ("", "″") for x in ("(x)", ", and", "; and", ". The")}, ("the f′(x) value of it", "the f'(x) value of it"): None,
          ("the T value of it", r"the T$^{\prime}$ value of it"): ("", "′"), ("a mass of 5 g with it", r"a mass of $\sim$5 g with it"): ("", "~")}
primi_ = {x: dei_segni(*x) for x in PRIMI_}
altrui_ = [sorted(x[1].split("'")[1] for x in dei_segni(*y)) for y in (("the T′ − T value of it", "the T − T′ value of it"), ("the ratio T′/T of it", "the ratio T/T′ of it"), ("the term f′g of it", "the term fg′ of it"), ("from 5′ to 3 with it", "from 5 to 3′ with it"))]
passata("i primi si contano: «f′» non e' «f″», che si scrive anche con due apostrofi o con le virgolette; uno di troppo si dice anche in una formula, e cosi' una tilde; e quello che passa a un'altra lettera o a un'altra cifra si dice",
        primi_ == {x: [("segno", f"segni solo nel PDF: '{v[0]}'  solo nel .md: '{v[1]}'")] if v else [] for x, v in PRIMI_.items()} and altrui_ == [["", "′"]] * 4, str([{k: v for k, v in primi_.items() if v}, altrui_]))
persi_ = {x: dei_segni(*x) for x in (("a ratio of 3/4 with", "a ratio of 3 4 with"), ("some 5 kg/m with", "some 5 kg m with"), ("some 9 cm²/s with", "some 9 cm² s with"), ("with C/C of it", "with C C of it"), ("a mass of ~5 g with", "a mass of 5 g with"), ("the T′ value with", "the T value with"),
                                     ("some value T′", "some value T"))} | {("4.4·10⁻¹²", "4.4 10⁻¹²"): dei_segni(CDOT, "a value of 4.4 10⁻¹² in the")}
aggiunti = {x: dei_segni(*x) for x in (("a ratio of 3 4 with", "a ratio of 3/4 with"), ("some 5 kg m with", "some 5 kg/m with"), ("a mass of 5 g with", "a mass of ~5 g with"), ("the T value with", "the T′ value with"), ("a value of 4 5 with", "a value of 4·5 with"), ("a value of 3105 with", "a value of 3·105 with"))}
passata("nel testo si dicono anche una barra fra due cifre, due unita' o due simboli, un punto in mezzo fra due cifre, una tilde davanti a un numero e un primo che ha uno solo fra la pagina e il .md; scritti in un altro modo no, ne' la barra di «and/or», il punto di «kg·m» o quello che apre una voce d'elenco; un punto in mezzo che ha solo il .md nemmeno, perche' lo strato di testo puo' averlo perso",
        not any(forme.values()) and list(persi_.values()) == [solo_pdf(x) for x in "////~′′·"] and list(aggiunti.values()) == [*(solo_md(x) for x in "//~′"), [], []], str([{k: v for k, v in forme.items() if v}, persi_, aggiunti]))
insieme_, senza_lettere = dei_segni("the pre-ferred 5% at 25 °C", "the preferred 5 at 25 C"), dei_segni("tact angle (°) rmal flux of it", "Contact angle (°) Thermal flux of it")
passata("ogni posto ha il suo punto: uno non ne copre un altro. Dove mancano delle lettere accanto a un segno il suo posto non si sa", [x[1].split("'")[1] for x in insieme_] == ["‐", "%", "°"] and senza_lettere == [], str([insieme_, senza_lettere]))
giuste_ = [list(verifica.Verifica.immagini_giuste(3, {"con": [0.1, 0.2, 0.5, 0.6], "senza": x})) for x in ([0.5, 0.2, 0.9, 0.4], [0.1, 0.2, 0.5, 0.6])]
passata("di un pannello di un'altra figura si danno le due immagini giuste, con lui e senza; se l'immagine e' tutta dell'altra una sola, perche' di questa non resta niente",
        giuste_ == [["figures/p003-con-10-20-50-60.png", "figures/p003-senza-50-20-90-40.png"], ["figures/p003-con-10-20-50-60.png"]], str(giuste_))
passati = {x: dei_segni(*x) for x in (("some 5% in 7 g", "some 5 in 7% g"), ("some 5 to 7% g", "some 5% to 7 g"), ("some 2 °C, 5 K g", "some 2 C, 5 °K g"), ("some 25 °C, 5 g", "some 25 C°, 5 g"))}
passata("un segno che il .md ha a due passi si scusa se e' ancora del suo numero, «25 C°»: se in mezzo c'e' una cifra e' passato a un altro, «5% in 7 g» e «5 in 7% g»",
        [{x[1] for x in v} for v in passati.values()] == [{f"segni solo nel PDF: '{a}'  solo nel .md: '{b}'" for a, b in (("", x), (x, ""))} for x in "%%°"] + [set()], str(passati))


def alzati(*pezzi):
    # una riga dove i pezzi di posto dispari sono piccoli e alzati: «10», «−3», « to 10», «2»
    return stampata(*((x, 7, 4) if n % 2 else (x, 10, 0) for n, x in enumerate(pezzi)))


def quali(car, md, **resto):
    # di ogni punto dei segni che cosa manca e che cosa e' di troppo, e i due caratteri della pagina a cui indica
    f, pg = confronta(righe((car, 100, 500)) if isinstance(car, str) else car, md, **resto)
    return [(p["nota"].replace("segni solo nel PDF: ", "").replace("  solo nel .md: ", " | "), "".join(pg.ch[(p.get("segno") or {}).get("posto") or 0:][:2])) for p in f.punti if p["tipo"] in ("segno", "apice/pedice")]


PERSO_, DI_TROPPO_, SCAMBIATO_ = "'−' | ''", "'' | '−'", "'⁻' | '−'"
# il meno di un esponente sta su quell'esponente: il conto dei segni del testo torna anche quando e' passato a un altro numero
DUE = {"10": alzati("from 10", "−3", " to 10", "2", " m of gel"), "10 col trattino": alzati("from 10", "-3", " to 10", "2", " m of gel"), "e un numero": alzati("a rate of 10", "−3", " and 4 m"), "un numero e": alzati("a rate of −4 and 10", "3", " m of"),
       "ioni": alzati("the Cl", "−", " and Br in the gel")}
esatti = [("10", "from 10⁻³ to 10² m of gel"), ("10", "from $10^{-3}$ to $10^{2}$ m of gel"), ("10", "from 10$^{-3}$ to 10$^{2}$ m of gel"), ("10 col trattino", "from $10^{-3}$ to 10² m of gel"), ("10", "from $10^{–3}$ to $10^{2}$ m of gel"), ("10", "from 10⁻$^{3}$ to $10^{2}$ m of gel"),
          ("e un numero", "a rate of $10^{-3}$ and 4 m"), ("un numero e", "a rate of $-4$ and $10^{3}$ m of"), ("ioni", r"the $\mathrm{Cl}^{-}$ and $\mathrm{Br}$ in the gel")]
passano = {("10", "from 10³ to 10⁻² m of gel"): [(SCAMBIATO_, "−3")], ("10", "from $10^{3}$ to $10^{-2}$ m of gel"): [(PERSO_, "−3"), (DI_TROPPO_, "2 ")], ("10", "from 10$^{3}$ to 10$^{-2}$ m of gel"): [(SCAMBIATO_, "−3")],
           ("10 col trattino", "from $10^{3}$ to 10⁻² m of gel"): [(PERSO_, "-3"), (DI_TROPPO_, "2 ")], ("10", "from 10³ to $10^{-2}$ m of gel"): [(SCAMBIATO_, "−3")],
           ("e un numero", "a rate of 10³ and −4 m"): [(SCAMBIATO_, "−3")], ("e un numero", "a rate of $10^{3}$ and −4 m"): [(PERSO_, "−3"), (DI_TROPPO_, "4 ")],
           ("un numero e", "a rate of 4 and 10⁻³ m of"): [(PERSO_, "−4"), (DI_TROPPO_, "3 ")], ("un numero e", "a rate of 4 and $10^{-3}$ m of"): [(PERSO_, "−4"), (DI_TROPPO_, "3 ")], ("un numero e", "a rate of $4$ and $10^{-3}$ m of"): [(DI_TROPPO_, "3 ")],
           ("ioni", "the Cl and Br⁻ in the gel"): [(SCAMBIATO_, "− ")], ("ioni", r"the $\mathrm{Cl}$ and $\mathrm{Br}^{-}$ in the gel"): [(SCAMBIATO_, "− ")]}
# dentro una formula sola, dove l'ordine non si guarda; con un trattino a capo che il documento non decide; e con un altro segno diverso nello stesso capoverso
DUE |= {f"con {x}": alzati("a value 10", "−3", f" {x} 10", "2", " m of gel") for x in "√∂→∞∑"} | {"una sola": alzati("from 10", "−3", "–10", "2", " m of gel"), "unita'": alzati("a flux of 5 m", "3", " kg", "−1", " in"), "a capo": righe(("the chains are consider\x02", 100, 512)) + alzati("ably relaxed from 10", "−3", " to 10", "2", " m of gel"),
        "un altro segno": alzati("with x = 5 and y < 3 from 10", "−3", " to 10", "2", " m of gel")}
CHIARI_ = {"√": r"\surd", "∂": r"\partial", "→": r"\to", "∞": r"\infty", "∑": r"\sum"}
esatti += [(f"con {x}", f"a value $10^{{-3}} {y} 10^{{2}}$ m of gel") for x, y in CHIARI_.items()]
esatti += [("una sola", "from $10^{-3}-10^{2}$ m of gel"), ("una sola", "from $10^{-3}$–$10^{2}$ m of gel"), ("unita'", r"a flux of 5 $\mathrm{m^{3}\,kg^{-1}}$ in"), ("a capo", "the chains are considerably relaxed from $10^{-3}$ to $10^{2}$ m of gel")]
A_CAPO_ = "the chains are considerably relaxed from "
passano |= {(f"con {x}", f"a value $10^{{3}} {y} 10^{{-2}}$ m of gel"): [(PERSO_, "−3")] for x, y in CHIARI_.items()}
passano |= {("una sola", "from $10^{3}-10^{-2}$ m of gel"): [(PERSO_, "−3")], ("unita'", r"a flux of 5 $\mathrm{m^{-3}\,kg^{1}}$ in"): [(PERSO_, "−1")], ("a capo", A_CAPO_ + "$10^{3}$ to $10^{-2}$ m of gel"): [(PERSO_, "−3"), (DI_TROPPO_, "2 ")],
            ("a capo", A_CAPO_ + "$10^{3}$ to 10⁻² m of gel"): [(PERSO_, "−3"), (DI_TROPPO_, "2 ")], ("un altro segno", "with x ≈ 5 and y < 3 from $10^{3}$ to $10^{-2}$ m of gel"): [("'=' | '≈'", "= "), (PERSO_, "−3"), (DI_TROPPO_, "2 ")],
            ("un altro segno", "with x ≈ 5 and y < 3 from $10^{-3}$ to $10^{2}$ m of gel"): [("'=' | '≈'", "= ")]}
# un esponente a cavallo fra il testo e la formula, che comincia con lui, «m $^{-2}$», o una carica con cui la formula finisce: il suo meno sulla pagina sta fuori dalle lettere della formula
for m_ in "−-–":
    DUE |= {"a cavallo " + m_: alzati("a flux of 5 kg m", m_ + "2", " d", m_ + "1", " of"), "col grado " + m_: stampata(("a value of 6 W m", 10, 0), (m_ + "1", 7, 4), (" °C", 10, 0), (m_ + "1", 7, 4), (" with it", 10, 0)),
            "in fondo " + m_: stampata(("a rate of 5 m", 10, 0), (m_ + "1", 7, 4), (" of SO", 10, 0), ("4", 7, -2), ("2" + m_, 7, 4), (" in water", 10, 0)), "uno solo " + m_: alzati("a flux of 5 kg m", "2", " d", m_ + "1", " of")}
    esatti += [("a cavallo " + m_, "a flux of 5 kg " + x + " of") for x in (r"m $^{-2}\mathrm{d}^{-1}$", r"m$^{-2}\mathrm{d}^{-1}$", r"$\mathrm{m}^{-2}\mathrm{d}$⁻¹", r"m⁻$^{2}\mathrm{d}^{-1}$", r"m $^{-2}$ d $^{-1}$")] + [
        ("col grado " + m_, "a value of 6 W m " + x + " with it") for x in (r"$^{-1} \circ \mathrm{C}^{-1}$", r"$^{-1}\,^{\circ}\mathrm{C}^{-1}$")] + [("in fondo " + m_, "a rate of 5 " + x + " in water") for x in (r"$\mathrm{m^{-1}\ of\ SO_4^{2-}}$", r"m $^{-1}\mathrm{\ of\ SO}_{4}^{2-}$")]
    passano |= {("a cavallo " + m_, r"a flux of 5 kg m $^{-2}\mathrm{d}^{1}$ of"): [(PERSO_, m_ + "1")], ("a cavallo " + m_, r"a flux of 5 kg m $^{2}\mathrm{d}^{-1}$ of"): [(PERSO_ if m_ == "−" else "'⁻' | ''", m_ + "2")],
                ("uno solo " + m_, r"a flux of 5 kg m $^{-2}\mathrm{d}^{1}$ of"): [(PERSO_, m_ + "1")], ("uno solo " + m_, r"a flux of 5 kg m $^{-2}\mathrm{d}^{-1}$ of"): [(DI_TROPPO_, "1 ")]}
esatti, passati_ = {x: quali(DUE[x[0]], x[1]) for x in esatti}, {x: quali(DUE[x[0]], x[1]) for x in passano}
passata("il meno di un esponente, o della carica di uno ione, sta su di lui, nel testo e in una formula: passato a un altro esponente, anche della stessa formula, a un numero, o da un numero a un esponente, apre un punto dove manca, e uno dove e' di troppo; anche in un "
        "capoverso con un trattino a capo che il documento non decide, o con un altro segno diverso", not any(esatti.values()) and passati_ == passano, str([{k: v for k, v in esatti.items() if v}, {k: v for k, v in passati_.items() if v != passano[k]}]))
numeri_ = [quali(righe((x, 100, 512), ("ably relaxed from −5 to 3 C of gel", 100, 500)), "the chains are considerably relaxed from 5 to −3 C of gel") for x in ("the chains are consider\x02", "the chains are consider")] + [
    quali("from −5 to 3 and then 7 to 8 of", x) for x in (["from 5 to 3 and then", "7 to −8 of"], ["from −5 to 3 and then", "7 to 8 of"])]
passata("lo stesso il meno di un numero: con un trattino a capo che il documento non decide, e da un paragrafo all'altro di due che una persona ha riscritto insieme",
        numeri_ == [[(PERSO_, "−5"), (DI_TROPPO_, "3 ")]] * 2 + [[(PERSO_, "−5"), (DI_TROPPO_, "8 ")], []], str(numeri_))
# la correzione proposta: mai una cifra a un'altezza che la pagina non ha
PROPOSTE_ = {(("a mass of 5 kg", "−1", " of gel"), "a mass of 5 kg¹ of gel"): ["5 kg⁻¹ of"], (("a mass of 5 kg", "-1", " of gel"), "a mass of 5 kg¹ of gel"): ["5 kg⁻¹ of"], (("the Cl", "−", " and Br in the gel"), "the Cl and Br in the gel"): ["Cl⁻ and Br"],
             (("from 10", "−3", " to 10", "2", " m of"), "from 10³ to 10⁻² m of"): [None], (("a rate of −4 and 10", "3", " m of"), "a rate of 4 and 10⁻³ m of"): ["of −4 and", None], (("with 5 × 10", "−3", " g of"), "with 5 × 10³ g of"): [None],
             (("with 5 kg m", "−2", " s", "−1", " of"), "with 5 kg m² s¹ of"): [None], (("with 5 kg m", "−2", " s", "−1", " of"), "with 5 kg m² s⁻¹ of"): ["kg m⁻² s⁻¹"], (("a rate of 5 m", "2", " at −4 C"), "a rate of 5 m² at 4 C"): ["at −4 C"]}
proposte_ = {x: [(p.get("proposta") or {}).get("dopo") for p in confronta(alzati(*x[0]), x[1])[0].punti if p["tipo"] == "segno"] for x in PROPOSTE_}
passata("la correzione che rimette o toglie il meno di un esponente lo scrive in apice, e se una cifra ne uscirebbe a un'altezza che la pagina non stampa, «102» per «10²», non c'e'",
        proposte_ == PROPOSTE_, str({k: v for k, v in proposte_.items() if v != PROPOSTE_[k]}))
# un numero o un nome che uno scrive con il meno vero e l'altro con un trattino, che fra i segni non conta
UGUALI_ = [(a, b) for x in ("about 2.5e{}3 g is", "the SP{}1 gel is", "from 10{}20 mm of") for a, b in ((x.format("−"), x.format("-")), (x.format("-"), x.format("−")))] + [("from 10−20 mm of", "from 10–20 mm of")]
MENO_E = alzati("a dose of 2.5e-3 g at 10", "−3", " m of gel")
KG_E, CL_E, TRATTO_PERSO_ = alzati("some 2 kg", "−1", " and 2.5e-3 g at"), alzati("some Cl", "−", " and 2.5e-3 g at"), "'–' | ''"
# di ognuno il solo segno perso, e non quello di «2.5e−3», che c'e'
INSIEME_ = [(KG_E, r"some $2\,\mathrm{kg}^{1}$ and 2.5e−3 g at", PERSO_, "−1"), (KG_E, "some 2 kg-1 and 2.5e−3 g at", PERSO_, "−1"), (CL_E, "some Cl and 2.5e−3 g at", PERSO_, "− "), ("some −5 to 3 m and 2.5e-3 g at", "some $5$ to $3$ m and 2.5e−3 g at", PERSO_, "−5"),
            ("so [1–3] and 2.5e-3 g at", "so [13] and 2.5e−3 g at", TRATTO_PERSO_, "–3"), ("some 10–20 mm and 2.5e-3 g at", "some 1020 mm and 2.5e−3 g at", TRATTO_PERSO_, "–2"), ("some 2.5e-3 g at −4 C is", "some 2.5e−3 g at 4 C is", PERSO_, "−4"),
            ("some 2.5e−3 g at 4 C is", "some 2.5e-3 g at −4 C is", DI_TROPPO_, "4 "), ("some 2.5e-3 g of 10–20 is", "some 2.5e−3 g of 1020 is", TRATTO_PERSO_, "–2"), ("some −20 g of 2.5e-3 is", "some 20 g of 2.5e−3 is", PERSO_, "−2"),
            *((MENO_E, "a dose of 2.5e−3 g at " + y + " m of gel", PERSO_, "−3") for y in ("10³", "$10^{3}$", "10$^{3}$"))]
insieme_a_lui = {md: quali(car, md) for car, md, _, _ in INSIEME_}
# ogni trattino contro ogni altro, attaccato o staccato, fra lettere e cifre
UGUALI_ += [(f"some gel {a}{s}{x}{s}{b} with it", f"some gel {a}{s}{y}{s}{b} with it") for a, b in (("metal", "organic"), ("SP", "14"), ("14", "gel"), ("10", "20")) for s in ("", " ") for x, y in (("−", "-"), ("-", "−"), ("−", "–"), ("–", "−"), ("-", "–"))]
passata("il meno vero e il trattino fra le stesse due lettere, «2.5e−3», «metal−organic», «10−20», «a − b», sono lo stesso segno, chiunque dei due lo porti: non aprono un punto, e non coprono un meno o un trattino perso altrove. Il segno di un numero, «5 −3», no",
        not any(quali(*x) for x in UGUALI_) and insieme_a_lui == {md: [(che, dove_)] for _, md, che, dove_ in INSIEME_} and quali(UGUALI_[0][0], "about 2.5e3 g is") == [(PERSO_, "−3")]
        and [quali(*x) for x in (("the gel is soft −5 C", "the gel is soft\n- 5 C"), ("take 5 −3 and", "take 5-3 and"), ("take 5-3 and", "take 5 −3 and"), ("the Cl−−first gel", "the Cl−first gel"))] == [[(PERSO_, "−5")], [(PERSO_, "−3")], [(DI_TROPPO_, "3 ")], [(PERSO_, "−f")]]
        and quali(MENO_E, "a dose of 2.5e−3 g at 10⁻³ m of gel") == [], str([[(x, quali(*x)) for x in UGUALI_ if quali(*x)], insieme_a_lui]))
IONE = alzati("some Cl", "−", " and then it 10–20 mm at")
coperti = [quali(IONE, "some " + x + " and then it " + y + " mm at") for x in ("Cl$^{-}$", "Cl$$", "Cl") for y in ("$10$–$20$", "$10-20$", "10–20")]
passata("il trattino fra due formule, «$10$–$20$», non copre il meno che uno ione ha perso, anche dove una formula vuota, «Cl$$», sposta le formule del paragrafo",
        coperti == [[]] * 3 + [[(SCAMBIATO_, "− ")]] + [[(PERSO_, "− ")]] * 5, str(coperti))
# l'indirizzo di un collegamento non e' testo: un suo trattino non vale per un segno che manca, ne' ne fa uno di troppo
INDIRIZZO_ = "http://a.example/S0011-9164(20)31234-5/h0"
collegati = [quali("see refs [3]−[5] here", f"see refs [[3]]({INDIRIZZO_}015){x}[[5]]({INDIRIZZO_}025) here") for x in ("−", "–", "")] + [quali("from Table 3 − K of it", f"from Table [3]({INDIRIZZO_}){x} of it") for x in (" − K", " K")]
passata("un meno accanto a un collegamento conta senza il suo indirizzo, che puo' avere dei trattini", collegati == [[], [], [(PERSO_, "−[")], [], [(PERSO_, "− ")]], str(collegati))


def con_l_inchiostro(car, md, strato=None, **resto):
    # la stessa riga, dove ogni carattere lascia sulla pagina una macchia larga quanto lui, dalla sua riga in su; strato: com'e' lo strato di testo, se non e' com'e' stampata
    macchie = [(x + 0.02 * c, b, x + 0.48 * c, b + 0.7 * c) for ch, x, b, c in car if ch.strip()]
    return [p["nota"] for p in confronta(strato or car, md, macchie=macchie, **resto)[0].punti if p["tipo"] == "apice/pedice"]


PIATTA, ALZATA = righe(("a flow of 103 kg per hour", 100, 500)), alzati("a flow of 10", "3", " kg per hour")
in_riga_ = {x: con_l_inchiostro(PIATTA, "a flow of " + x + " kg per hour") for x in ("10³", "10₃", "1⁰³", "103")} | {("512", x): con_l_inchiostro(righe(("a value 512 of bed", 100, 500)), f"a value {x} of bed") for x in ("5¹²", "5₁₂")}
passata("una cifra che la pagina stampa in linea con quella accanto, e il .md alza o abbassa, e' un altro numero, «103» e «10³»; accanto a una lettera no, «H2O» e «H₂O». Dove lo strato di testo di una scansione la mette in linea, e la pagina la stampa in alto, si tace",
        in_riga_ == {"10³": ["'3': nel PDF è in linea, nel .md è apice"], "10₃": ["'3': nel PDF è in linea, nel .md è pedice"], "1⁰³": ["'03': nel PDF è in linea, nel .md è apice"], "103": [],
                     ("512", "5¹²"): ["'12': nel PDF è in linea, nel .md è apice"], ("512", "5₁₂"): ["'12': nel PDF è in linea, nel .md è pedice"]}
        and con_l_inchiostro(ALZATA, "a flow of 10³ kg per hour") == con_l_inchiostro(ALZATA, "a flow of 10³ kg per hour", [(c, x, 500, 10) for c, x, _, _ in ALZATA]) == con_l_inchiostro(righe(("the H2O of 5 m2", 100, 500)), "the H₂O of 5 m²") == [], str(in_riga_))
# la parte della pagina che si vede puo' cominciare piu' in alto del fondo del foglio; e lo spazio divide due numeri
altrove_ = [[con_l_inchiostro(PIATTA, "a flow of 10³ kg per hour", origine=o), con_l_inchiostro(ALZATA, "a flow of 10³ kg per hour", [(c, x, 500, 10) for c, x, _, _ in ALZATA], origine=o)] for o in (0, 12, 30, -30)]
staccate_ = [con_l_inchiostro(righe((x, 100, 500)), y) for x, y in (("with CO2 5 g of", "with CO₂ 5 g of"), ("some 5 m2 10 times", "some 5 m² 10 times"), ("with CO2 at 5 g", "with CO₂ at 5 g"), ("the 10 3 mm beads", "the 10³ mm beads"))]
passata("l'inchiostro di una cifra si cerca dove la pagina la stampa, anche se la parte che si vede non comincia dal fondo del foglio; e una cifra staccata, «CO₂ 5 g», non fa un altro numero",
        altrove_ == [[["'3': nel PDF è in linea, nel .md è apice"], []]] * 4 and staccate_ == [[], [], [], ["'3': nel PDF è in linea, nel .md è apice"]], str([altrove_, staccate_]))
MEZZO_ = stampata(("a tube of 8 ", 10, 0), ("1", 6, 4), ("/", 8, 0), ("2", 6, -1), (" in of steel", 10, 0))
FRAZIONI = [(MEZZO_, x) for x in ("8 1/2", "8 ¹/2", "8 ¹/₂", "8 ½")] + [(righe(("a tube of 8 1/2 in of steel", 100, 500)), x) for x in ("8 1/2", "8 ¹/2", "8 ¹/₂")]
intere = [con_l_inchiostro(car, f"a tube of {x} in of steel") for car, x in FRAZIONI]
rotte_ = [con_l_inchiostro(MEZZO_, "a tube of 81/2 in of steel"), con_l_inchiostro(alzati("a rate of 10", "3", "/2 in"), "a rate of 103/2 in"), con_l_inchiostro(righe(("a rate of 103/2 in", 100, 500)), "a rate of 10³/2 in"),
          con_l_inchiostro(righe(("a tube of 81/2 in of steel", 100, 500)), "a tube of 8¹/₂ in of steel"), con_l_inchiostro(righe(("a rate of 103/2 in", 100, 500)), "a rate of 10³/₂ in")]
FRAZIONI_2 = con_l_inchiostro(righe(("a tube of 8 1/2 in of steel", 100, 500)), "a tube of 8¹/₂ in of steel")
passata("una frazione composta con le cifre piccole, nel testo come in una cella, il .md la porta in linea, «8 1/2»; attaccata al numero prima, «81/2», e' un altro numero, nei due versi, e «10³/2» non e' «103/2»",
        not any(intere) and not FRAZIONI_2 and rotte_ == [["'1': nel PDF è apice, nel .md è in linea"], ["'3': nel PDF è apice, nel .md è in linea"], ["'3': nel PDF è in linea, nel .md è apice"], ["'1': nel PDF è in linea, nel .md è apice"],
                                                         ["'3': nel PDF è in linea, nel .md è apice"]], str([intere, rotte_, FRAZIONI_2]))
# due indici della stessa lettera la pagina li scrive nell'ordine che vuole; e lo strato di testo puo' scrivere i segni di una formula dopo le sue lettere
STANDARD = [("H", 100, 500, 10), ("°", 105, 504, 7), ("f", 105, 497, 7)] + righe((" is 5", 110, 500))
FLUSSO = [("q", 100, 500, 10), ("x", 105, 497, 7), ("x", 120, 500, 10), ("″", 105, 504, 7), ("−", 114, 500, 10)] + righe((" coordinates", 125, 500))
senza_ordine = [dei_segni(*x) for x in ((STANDARD, r"$H_{f}^{\circ}$ is 5"), (STANDARD, r"$H^{\circ}_{f}$ is 5"), (FLUSSO, r"$q_{x}^{\prime\prime} - x$ coordinates"), ("take −5 and ±", r"take $-5$ and $\pm$"))]
passata("i segni di una formula che lo strato di testo scrive in un altro ordine, o di due indici della stessa lettera, si contano e non si collocano", senza_ordine == [[]] * 4, str(senza_ordine))
QUADRATO, REYNOLDS = righe(("(a+b)", 100, 500)) + [("2", 125, 504, 7)] + righe((" is", 130, 500)), righe(("Re", 100, 500)) + [(c, 110 + x, 504, 7) for c, x in zip("0.8", (0, 3, 5))] + righe((" is", 120, 500))
# la base di una parentesi alta sta in cima: l'indice che ha accanto le sta sotto, e sulla riga e' un apice. E un numero tutto in alto resta intero
ALTA = righe(("(a", 100, 500)) + [("]", 110, 513, 10)] + [(c, 115 + x, 511, 7) for c, x in zip("0.5", (0, 3, 5))] + righe((" is", 126, 500))
non_si_sanno = [dei_segni(*x) for x in ((ALTA, r"$(a]^{0.5}$ is"), (REYNOLDS, r"$\mathrm{Re}^{0.8}$ is"))]
altezze_ = [dei_segni(*x) for x in ((righe(("(a+b)", 100, 500)) + [("2", 125, 504, 7), ("2", 125, 497, 7)] + righe((" is", 130, 500)), r"$(a+b)_{2}^{2}$ is"), (QUADRATO, r"$(a+b)^{2}$ is"), (QUADRATO, r"$(a+b)_{2}$ is"), (REYNOLDS, r"$\mathrm{Re}^{0.8}$ is"), (REYNOLDS, r"$\mathrm{Re}^{0}.8$ is"))]
passata("l'altezza di un indice si confronta anche dopo una parentesi chiusa, «(a+b)²», e dopo il punto dei decimali, «Re⁰·⁸»",
        altezze_ == [[], [], [("apice/pedice", "'2': nel PDF è apice, nel .md è pedice")], [], [("apice/pedice", "'8': nel PDF è apice, nel .md è in linea")]] and non_si_sanno == [[], []], str([altezze_, non_si_sanno]))
passata("il trattino attaccato a una formula, che il .md ha dentro, e' un segno suo; se la pagina non lo stampa e' di troppo",
        in_apice("many -COO", "-", " groups", r"many $-\mathrm{COO}^{-}$ groups") == [] and in_apice("many COO", "-", " groups", r"many $-\mathrm{COO}^{-}$ groups") == [in_piu]
        and [p["nota"] for p in confronta(righe(("the CaCl-linked gel", 100, 500)), r"the $\mathrm{CaCl}-$linked gel")[0].punti] == [], "")


# «chitosan-Al³⁺»: la pagina ha un trattino solo, e il .md puo' averlo fuori dalla formula o dentro, non due volte
quale = lambda md: [n.partition(": ")[2] for n in in_apice("the chitosan-Al", "3+", " gel", "the chitosan" + md + " gel")]  # noqa: E731
passata("un trattino accanto a una formula conta una volta sola: fuori o dentro la formula il .md lo tiene, tutti e due i posti sono uno di troppo, e nessuno e' uno che manca",
        quale(r"-$\mathrm{Al}^{3+}$") == quale(r" $-\mathrm{Al}^{3+}$") == [] and quale(r"- $-\mathrm{Al}^{3+}$") == ["'\u2010'  solo nel .md: '\u2212'"]
        and quale(r" $\mathrm{Al}^{3+}$") == ["'\u2010'  solo nel .md: ''"]
        and quale(r"- $\mathrm{Al}^{3+}$") == [] and [in_apice(x + " -COO", "-", " groups", r"- $-\mathrm{COO}^{-}$ groups") for x in "\u2022-"] == [[], []]
        and in_apice("the Cl", "-", "-rich", r"the $\mathrm{Cl}^{-}-$ rich") == [] and in_apice("the Cl", "-", " rich", r"the $\mathrm{Cl}^{-}-$ rich") == [in_piu]
        and in_apice("many -COO", "-", " groups", r"many -$-\mathrm{COO}^{-}$ groups") == in_apice("many -COO", "-", " groups", r"many $--\mathrm{COO}^{-}$ groups") == [in_piu],
        str([quale(x) for x in (r"-$\mathrm{Al}^{3+}$", r" $-\mathrm{Al}^{3+}$", r"- $-\mathrm{Al}^{3+}$", r" $\mathrm{Al}^{3+}$")]))


def con_filigrana(corpo, girata=False):
    # il testo, in una zona, e sotto due lettere di traverso: quelle che la pagina ha fuori da ogni zona
    pg = PaginaZone(righe(("the gel is soft", 100, 500)) + [("d", 200, 300, corpo), ("r", 260, 360, corpo)])
    pg.dritto, pg.ruotata = [n < 15 for n in range(17)], girata
    return "".join(pg.ch[n] for n in verifica.assegna_a(pg, {(0, None): {"bbox": [0.1, 0.3, 0.9, 0.45]}})[1])


due_testate = [PaginaZone(righe(("Results", 100, 780)) + [("d", 200, 777, 10)] * k) for k in (0, 1)]
due_testate[1].filigrana = {7}
testate_ = dict(verifica.Verifica.testate(types.SimpleNamespace(mappa={"pagine": [0, 1]}, pagina=lambda p: due_testate[p])))
rapporto = types.SimpleNamespace(pagina=lambda p: due_testate[p], stat=collections.Counter())
[verifica.Verifica.fuori_zona(rapporto, p, []) for p in (0, 1)]
passata("una filigrana, di traverso e molto piu' grande del testo, non e' testo della pagina; una scritta di traverso della grandezza del testo si', e in una pagina girata, "
        "dove tutto e' di traverso, anche una grande. Le sue lettere non entrano in una testata, ne' nel conto dei caratteri senza codice, e il rapporto dice quante sono",
        [con_filigrana(70), con_filigrana(12), con_filigrana(70, True)] == ["", "dr", "dr"] and testate_ == {"results": 2} and list(rapporto.stat.values()) == [1]
        and illeggibile("\x01 con \x04T", "con \ufffdT", filigrana=(0,)) == [("carattere illeggibile", [6])],
        str([con_filigrana(70), con_filigrana(12), testate_, illeggibile("\x01 con \x04T", "con \ufffdT", filigrana=(0,))]))


def seguito_incerto(elementi, con, altrove, mappa=True):
    # un testo, il terzo della pagina, che la lettura dice seguito di un altro, e la conversione non sa di quale; elementi sono i paragrafi del .md, ognuno con i testi della pagina che porta
    letta, detti = {"blocks": [{"type": "text", "bbox": [0.1, 0.1 * k, 0.5, 0.1 * k + 0.05], "content": x} for k, x in enumerate(("The bed was then", "Fig. 1. The uptake, at a load of", "kept in the shade."))]}, []
    f = types.SimpleNamespace(elementi=[{"tipo": "testo", "fonti": [{"p": 0, "i": i, "s": None} for i in quali]} for quali in elementi], md=[str(quali) for quali in elementi], pagine_b={0: letta},
                              mappa={"incerti": [{"testo": [0, 2], "con": con, "altrove": altrove}]} if mappa else {}, FUORI_ORDINE="testo fuori ordine", punto=lambda tipo, p, bbox, k, pdf, md, nota, c="": detti.append((tipo, k, pdf, nota.partition("un altro: ")[2])))
    verifica.Verifica.testi_fuori_ordine(f)
    return detti


CON_LUI, DA_SOLO = [("testo fuori ordine", k, "kept in the shade.", f"nel .md {come}, e può continuare «{altro}»") for k, come, altro in ((0, "continua un paragrafo", "Fig. 1. The uptake, at a load of"), (2, "sta da solo", "The bed was then"))]
INCERTI = {"con il capoverso, dove l'ha messo la conversione": (([[0, 2], [1]], [0, 0], [0, 1]), [CON_LUI]), "spostato con la didascalia": (([[0], [1, 2]], [0, 0], [0, 1]), []), "riscritti insieme": (([[0, 1, 2], [0, 1, 2]], [0, 0], [0, 1]), []),
           "da solo, come l'ha lasciato la conversione": (([[0], [1], [2]], None, [0, 0]), [DA_SOLO]), "riunito alla frase": (([[0, 2], [1]], None, [0, 0]), []), "da solo, e una persona lo unisce a un altro": (([[0], [1, 2]], None, [0, 0]), []), "tolto": (([[0], [1]], [0, 0], [0, 1]), []), "una mappa di prima": (([[0, 2], [1]], [0, 0], [0, 1], False), [])}
storti = {k: (seguito_incerto(*x), v) for k, (x, v) in INCERTI.items() if seguito_incerto(*x) != v}
passata("un testo che la lettura dice seguito di un altro, dove la conversione non sa di quale, apre un punto finche' sta dove lei l'ha messo: " + "; ".join(INCERTI), not storti, str(storti))


def senza_inizio(*pezzi, corretti=None, gia=()):
    # i pezzi di frase a cui nel .md manca l'inizio, ognuno con cio' che puo' continuare. Di ogni paragrafo il tipo, il testo e, se conta, il posto; uno che la conversione ha fatto di due li porta in una lista.
    # corretti sono i paragrafi che una persona ha gia' cambiato
    letti, elementi, md, detti = [], [], [], []
    for tipo, testo, *dove in pezzi:
        testi = testo if isinstance(testo, list) else [testo]
        dove = dove if len(dove) == len(testi) else [[0.1, 0.1, 0.5, 0.2]] * len(testi)
        elementi.append({"tipo": tipo, "fonti": [{"p": 0, "i": len(letti) + n, "s": None, "bbox": r} for n, r in enumerate(dove)]})
        letti += [{"type": "page_footnote" if tipo == "nota" else "text", "bbox": r, "content": t} for t, r in zip(testi, dove)]
        md.append({"nota": "> {}", "didascalia": "*{}*", "titolo": "{}" if testi[0].startswith("**") else "## {}"}.get(tipo, "{}").format(" ".join(testi)))
    md = [(corretti or {}).get(k, x) for k, x in enumerate(md)]
    f = types.SimpleNamespace(elementi=elementi, md=md, pagine_b={0: {"blocks": letti}}, FUORI_ORDINE="testo fuori ordine", SENZA_INIZIO=verifica.Verifica.SENZA_INIZIO, punti=list(gia),
                              punto=lambda tipo, p, bbox, k, pdf, md, nota, c="": detti.append((k, nota.partition(verifica.Verifica.SENZA_INIZIO + ", e il suo inizio non gli sta prima")[2])))
    for nome in ("zona_letta", "di_una_didascalia", "a_meta", "continua_una_nota", "forse_continua", "fine_letta"):
        setattr(f, nome, types.MethodType(getattr(verifica.Verifica, nome), f))
    f.puo_continuare = verifica.Verifica.puo_continuare
    verifica.Verifica.pezzi_senza_inizio(f)
    return detti


SOFFICE, SALI_, NOME_, ASCIUTTO = ("testo", "The gel of the bed is soft, and"), ("testo", "the salts are hard."), "Fig. 2 | The gel, with the reduced", ("testo", "The bed is dry.")
UNITO, DETTO_UNITO = ("testo", ["The gel is used as a matrix to hold", "(B) The uptake of the gel."]), ". Può continuare «The gel is used as a matrix to hold», a cui nel .md è unito «(B) The uptake of the gel.»"
SINISTRA_, DESTRA_ = [0.06, 0.802, 0.496, 0.944], [0.509, 0.803, 0.944, 0.931]
SENZA = {"al suo inizio e' unito il pezzo di una didascalia": ([UNITO, ("testo", "(C) The loads of the beds."), SALI_], [(2, DETTO_UNITO)]),
         "lo stesso, e il pezzo finisce con un punto e virgola": ([("testo", ["The gel is used as a matrix to hold", "(B) The uptake of the gel;"]), SALI_], [(1, ". Può continuare «The gel is used as a matrix to hold», a cui nel .md è unito «(B) The uptake of the gel;»")]),
         "lo stesso, e in mezzo c'e' la didascalia di una tabella, data come testo e senza il punto": ([UNITO, ("testo", "Table 1. The loads of the two beds"), ("tabella", "| 1 |"), SALI_], [(3, DETTO_UNITO)]),
         "il pezzo unito sta sulla pagina sotto la sua didascalia": ([("testo", "Figure 1. The plant", [0.09, 0.50, 0.44, 0.51]), ("testo", ["The gel is used as a matrix to hold", "(A) The two beds."], [0.09, 0.90, 0.44, 0.93], [0.09, 0.51, 0.44, 0.52]), SALI_],
                                                                     [(2, ". Può continuare «The gel is used as a matrix to hold», a cui nel .md è unito «(A) The two beds.»")]),
         "l'inizio sta prima, con una tabella e una nota in mezzo": ([SOFFICE, ("tabella", "| 1 |"), ("nota", "a The first bed."), SALI_], []), "o con una didascalia data come testo": ([SOFFICE, ("testo", "Fig. 2. The gel."), SALI_], []),
         "di una tabella, con il punto": ([SOFFICE, ("testo", "Table 1. The loads."), ("tabella", "| 1 |"), SALI_], []),
         "o con i suoi pannelli": ([SOFFICE, ("testo", "Figure 1. The plant", [0.09, 0.50, 0.44, 0.51]), ("testo", "(A) The two beds.", [0.09, 0.51, 0.44, 0.52]), ("testo", "(B) The wall.", [0.09, 0.52, 0.44, 0.53]), SALI_], []),
         "un titolo la divide": ([SOFFICE, ("titolo", "Journal of the Beds"), SALI_], [(2, ". Può continuare «The gel of the bed is soft, and»")]), "sta sotto un'etichetta": ([SOFFICE, ("titolo", "**Highlights:**"), SALI_], []), "segue una formula": ([("testo", "The load is small."), ("formula", "$$ x $$"), ("testo", "with the load of the bed.")], []),
         "prima non c'e' niente": ([SALI_], []), "una nota di fianco a una didascalia rimasta a meta'": ([("testo", NOME_, SINISTRA_), ASCIUTTO, ("nota", "graphene on the wall of the bed.", DESTRA_)], [(2, f". Può continuare «{NOME_}»")]),
         "la stessa nota, in un altro posto della pagina": ([("testo", NOME_, SINISTRA_), ASCIUTTO, ("nota", "graphene on the wall of the bed.", [0.06, 0.95, 0.496, 0.96])], []),
         "due meta' di una didascalia, una dopo l'altra": ([("didascalia", NOME_), ("didascalia", "graphene. b, The drops.")], []), "le parole chiave": ([ASCIUTTO, ("titolo", "Keywords"), ("testo", "gels, salts, air conditioning")], []),
         "una nota che non continua niente": ([ASCIUTTO, ("nota", "is printed by the Society of the Beds.")], []), "una nota che continua il paragrafo di prima": ([SOFFICE, ("tabella", "| 1 |"), ("nota", SALI_[1]), ASCIUTTO], [(2, ". Può continuare «The gel of the bed is soft, and»")]),
         "se lo continua il testo dopo, la nota e' sua": ([SOFFICE, ("tabella", "| 1 |"), ("nota", "values are the means of three tests"), SALI_], []),
         "al paragrafo prima e' unito un testo che puo' essere suo": ([("testo", ["The gel is a good alternative to the old", "VC systems of the plant."]), ASCIUTTO, SALI_], [(2, "")]),
         "un inizio lungo si dice dalla fine": ([("testo", "The gel of the first bed is as soft as the gel of the second bed, and"), ("titolo", "Beds"), SALI_], [(2, ". Può continuare «…bed is as soft as the gel of the second bed, and»")])}
storti = {k: (senza_inizio(*x), v) for k, (x, v) in SENZA.items() if senza_inizio(*x) != v}
stesso_ = [senza_inizio(("testo", "The gell of the bed is soft, and"), ("titolo", "Beds"), SALI_, corretti=x) for x in (None, {0: "The gel of the bed is soft, and"})]
detto_gia = senza_inizio(SOFFICE, ("titolo", "Beds"), SALI_, gia=[{"tipo": "testo fuori ordine", "pagina": 1, "pdf": SALI_[1]}])
passata("un testo che nel .md comincia a meta' di una frase apre un punto se il suo inizio non gli sta prima, e dice quale puo' essere, con le parole della lettura, che una correzione non cambia; non lo dice due volte: " + "; ".join(SENZA),
        not storti and stesso_[0] == stesso_[1] == [(2, ". Può continuare «The gell of the bed is soft, and»")] and detto_gia == [], str((storti, stesso_, detto_gia)))


def con_un_indice(prima, indice, alto, corpo, md):
    # una formula con un carattere grande solo e il suo indice: le note dei punti sull'altezza
    x = 100 + 5 * len(prima)
    f, _ = confronta(righe((prima, 100, 500)) + [(ch, x + 3 * k, 500 + alto, corpo) for k, ch in enumerate(indice)]
                     + righe((" of the bed", x + 3 * len(indice), 500)), prima[:-1] + md + " of the bed")
    return [p["nota"] for p in f.punti]


uno_solo = [con_un_indice("the area x", "2", 4, 6, m) for m in ("$x^{2}$", "$x_{2}$", "$x2$")] + [con_un_indice("the time T", "2", -2, 9, m) for m in ("$T_{2}$", "$T2$")] \
    + [con_un_indice("a speed v", "max", -2, 6, m) for m in ("$v_{max}$", "$v^{max}$")]
fuori_ = [con_un_indice("a mass of 5 kg", "-1", 4, 6, "g" + m) for m in ("$^{-1}$", "$_{-1}$", "$^{1}$")]
spostato = [con_un_indice("a slope of 10", x, 4, 6, m) for x, m in (("-3", "$0^{-3}$"), ("\u22123", "$0^{-3}$"))] \
    + [[p["nota"] for p in confronta(righe(("a slope of 10", 100, 500)) + [("\u2212", 165, 504, 6), ("3", 168, 504, 6)] + righe((" here", 171, 500)), m)[0].punti]
       for m in ("a slope of $10^{-3}$ here", "a slope of $-10^{3}$ here")]
passata("di un apice fuori dalla formula la lettera e' quella che lo precede, e uno letto in basso si vede; un meno che la pagina stampa in apice, e il .md ha davanti al "
        "numero, apre un punto",
        fuori_ == [[], ["'1': nel PDF è apice, nel .md è pedice"], [in_meno]] and spostato == [[], [], [], ["'\u2212': nel PDF è apice, nel .md è in linea"]], str([fuori_, spostato]))
passata("in una formula con un carattere grande solo si vede l'indice letto all'altezza sbagliata, o in linea; di uno grande quasi come le lettere l'altezza del PDF "
        "non e' sicura, e non apre un punto",
        uno_solo == [[], ["'2': nel PDF è apice, nel .md è pedice"], ["'2': nel PDF è apice, nel .md è in linea"], [], [], [], ["'amx': nel PDF è pedice, nel .md è apice"]],
        str(uno_solo))


def in_dubbio_a_capo(md):
    # «consider-» a capo «ably», che il documento non decide, e piu' avanti «Ca++»
    f, pg = confronta(righe(("the chains are consider\x02", 100, 500), ("ably relaxed and the Ca++ ions bind", 100, 488)), md)
    return [(p["nota"], "".join(pg.ch[n] for n in p["segno"]["caratteri"]), "bind" in p["pdf"]) for p in f.punti if p["tipo"] == "segno"]


# un «Δ» che il PDF scrive con il codice del trattino a fine riga: tradotto dalla tabella, o segnato rovinato dal PDF, non e' un trattino
in_delta = "in humidity (i.e., \x02T=0) at the inlet"
f, pg = confronta(righe((in_delta, 100, 500)), "in humidity (i.e., -T=0) at the inlet", {in_delta.index("\x02"): "\u0394"})
proposte = [(p["proposta"] or {}).get("dopo") for p in f.punti]
nudo = PaginaZone(righe(("ab\x02", 100, 500)))
stati = [verifica.trattino_del_pdf(nudo, 2)]
nudo.err = [False, False, True]
stati.append(verifica.trattino_del_pdf(nudo, 2))
passata("un simbolo che il PDF scrive con il codice del trattino a fine riga resta nel confronto e nella correzione proposta, e non sparisce",
        f.punti and all(x is None or "\u0394T=0" in x for x in proposte) and any(proposte) and stati == [True, False]
        and not any("\u0294" in p["nota"] for p in f.punti), str([[p["nota"] for p in f.punti], proposte, stati]))
in_coda = [in_dubbio_a_capo("the chains are considerably relaxed and the " + x + " ions bind") for x in (
    r"$\mathrm{Ca}^{++}$", r"$\mathrm{Ca}^{+}$", r"$\mathrm{Ca}$++", r"$\mathrm{Ca}$")]
passata("un segno in coda a una formula in linea e' lo stesso nel PDF, dove dopo ha la parola che segue, e nel .md, dove sta nella formula o "
        "subito dopo; uno che manca davvero apre il suo punto",
        in_coda[0] == [] and in_coda[2] == [] and [x[0].split("'")[1] for x in in_coda[1]] == ["+"]
        and [x[:2] for x in in_coda[3]] == [("segni solo nel PDF: '++'  solo nel .md: ''", "++")], str(in_coda))
a_capo = [in_dubbio_a_capo("the chains are considerably relaxed and the " + x + " ions bind") for x in ("Ca", "Ca++", "Ca+\u2212")]
passata("un trattino a fine riga che il documento non decide non entra nel punto dei segni che mancano piu' avanti: il punto sta sui segni, "
        "con il suo contesto, e non porta un segno che la persona non conosce",
        a_capo[0] == [("segni solo nel PDF: '++'  solo nel .md: ''", "++", True)] and a_capo[1] == []
        and a_capo[2] == [("segni solo nel PDF: '+'  solo nel .md: '\u2212'", "+", True)], str(a_capo))

# due blocchi di righe: il punto dice la riga e la colonna del .md, contate dall'inizio del blocco
f, pg = confronta(righe(("a \x01 b", 100, 500)), "prima riga\nseconda \ufffd riga")
pg.err, f.punti, f.riga = [False] * len(pg.ch), [], [7]
f.elementi = [{"tipo": "testo", "fonti": [{"p": 0, "i": 0, "s": None, "bbox": [0, 0, 1, 1]}]}]
f.illeggibili()
passata("un carattere illeggibile dice la riga del .md e la colonna, e il file che il controllo legge le porta",
        [p["segno"].get("nel_md") for p in f.punti] == [[8, 8]] and [x.get("nel_md") for x in scritti(f)] == [[8, 8]], str(f.punti))


dopo_ = []   # il carattere del PDF che segue il posto di ogni punto dell'ultimo confronto


def con_parentesi_alta(md, sinistra="\uf8eb\uf8ec\uf8ed", destra="\uf8f6\uf8f7\uf8f8", dopo=""):
    # l'equazione porta una parentesi alta, che il font dei simboli compone con tre pezzi impilati per lato
    pezzi_ = [(x, 150 + 40 * lato, 505 - 8 * k, 10) for lato, tre_ in enumerate((sinistra, destra)) for k, x in enumerate(tre_)]
    f, pg = confronta(righe(("flux u = ", 100, 500)) + pezzi_ + righe(("D c", 160, 500), (dopo, 200, 500)), md)
    dopo_.clear()
    dopo_.extend(pg.ch[p["segno"]["posto"]] for p in f.punti if p["tipo"] == "punteggiatura" and p.get("segno"))
    return [p["nota"].split("solo nel .md: ")[1] for p in f.punti if p["tipo"] == "punteggiatura"]


alte = [con_parentesi_alta("flux $u=\\left(D c\\right)$"), con_parentesi_alta("flux $u=\\left(D c\\right)$ )"),
        con_parentesi_alta("flux $u=\\left[D c\\right]$", "\uf8ee\uf8ef\uf8f0", "\uf8f9\uf8fa\uf8fb"),
        con_parentesi_alta("flux $u=\\left(D c\\right)$", "\uf8ee\uf8ef\uf8f0", "\uf8f9\uf8fa\uf8fb"),
        con_parentesi_alta("flux $u=\\left(D c\\right)$", "\uf8f1\uf8f2\uf8f3", "\uf8fc\uf8fd\uf8fe"),
        con_parentesi_alta("flux $u=\\left(D c\\right)k$ and $x)$ so", dopo="k and x so"),
        con_parentesi_alta("flux $u=\\left(D c\\right)k$ and $(x)$ so", dopo="k and x so"),
        # la formula accanto comincia piu' vicino alla parentesi di dove finisce la sua: la parentesi e' di quella che chiude
        con_parentesi_alta("flux $u=\\left(D c\\right)$ $x)$ so", dopo="x so")]
passata("una parentesi alta che il PDF compone con pezzi impilati non apre un punto al bordo della sua formula; lo apre una parentesi in "
        "piu', una di un altro tipo, e quella di un'altra formula della riga",
        alte == [[], ["')'"], [], ["'()'"], ["')'"], ["')'"], ["'('", "')'"], ["')'"]] and dopo_ == ["s"], str([alte, dopo_]))


def note(testo, md, su=""):
    # le note dei punti di un testo con le parentesi scritte, e in fondo un tratto piccolo e alzato
    x = 100 + 5 * len(testo)
    return [p["nota"] for p in confronta(righe((testo, 100, 500)) + [(ch, x + 3 * k, 504, 6) for k, ch in enumerate(su)], md)[0].punti]


perse = lambda pdf, md="": [f"punteggiatura solo nel PDF: '{pdf}'  solo nel .md: '{md}'"]  # noqa: E731
altrove_ = lambda pdf, md: [f"parentesi in un altro posto: nel PDF «{pdf}», nel .md «{md}»"]  # noqa: E731
GIUSTE = [("the rate G(x) is small", "the rate $G(x)$ is small"), ("so f(x, y) = 2(a + b) here", "so $f(x, y) = 2\\left(a + b\\right)$ here"), ("the gel (a, b) here", "the gel ($a$, $b$) here"),
          ("the gel (x) (y) so", "the gel ($x$) $(y)$ so"), ("the gel x (y), so", "the gel $x$ ($y$), so"), ("a (1 - x)/(2 + y) b", "a $\\frac{(1 - x)}{(2 + y)}$ b"), ("of f(a) g(b) h", "of $f(a)$ $g(b)$ h")]
STORTE = [("the rate G(x) is small", "the rate $Gx)$ is small", perse("(")), ("the rate G(x) is small", "the rate $Gx$ is small", perse("()")),
          ("the rate G(x) is small", "the rate $(Gx)$ is small", altrove_("G(x)", "(Gx)")), ("so f(x, y) = 2(a + b) here", "so $f(x, y) = 2a + b$ here", perse("()")),
          ("so f(x, y) = 2(a + b) here", "so $f(x, y) = (2a + b)$ here", altrove_("f(x,y)=2(a+b)", "f(x,y)=(2a+b)")), ("a (1 - x)/(2 + y) b", "a $\\frac{(1 - x)}{2 + y}$ b", perse("()")),
          ("the rate G(x) is small", "the rate $G[x]$ is small", perse("()", "[]")), ("of f(a) g(b) h", "of $f(a)$ $gb)$ h", perse("(")),
          ("so 2.5(a + b) here", "so $2.5a + b$ here", perse("()"))]
# dove cambia anche una lettera il punto e' quello delle lettere, e la formula si riguarda tutta
STORTE.append(("so 2(a + b)c here", "so $2a + bd$ here", ["solo nel PDF: 'c'  solo nel .md: 'd'"]))
# la parentesi della frase che comincia la riga sotto, a sinistra della formula che chiude quella sopra
a_capo_ = [p["nota"] for p in confronta(righe(("the mass M", 100, 500), ("(dry) so", 100, 491)), "the mass $M$ (dry) so")[0].punti]
visto_ = [note(p, m) for p, m in GIUSTE] + [note("a rate f(x)", "a rate $f(x)^{(k)}$", "(k)"), note("a rate f(x)", "a rate $f(x^{(k)})$", "(k)")]
storto_ = [(p, m, note(p, m)) for p, m, _ in STORTE]
passata("le parentesi di una formula in linea si confrontano tutte, anche fra le lettere: una che manca, o che sta altrove, apre un punto solo; al loro posto, accanto a "
        "quelle della frase, anche sulla riga sotto, in una frazione o in un apice no",
        a_capo_ == [] and visto_[:-1] == [[]] * (len(GIUSTE) + 1) and visto_[-1] == altrove_("f(x)(k)", "f(x(k))") and [n for _, _, n in storto_] == [n for _, _, n in STORTE], str([visto_, storto_]))
passata("una parentesi alta che il PDF compone con pezzi impilati conta anche se nel .md manca, o sta altrove; e li' se ne vede una in piu' anche fra le lettere",
        [con_parentesi_alta("flux $" + x + "$") for x in ("u=D c", "u=(D c", "u(=D c)", "u=(D(c)")] == [["''"], ["''"], [], ["'('"]]
        and [p["nota"] for p in confronta(righe(("flux u = ", 100, 500)) + [(x, 150 + 40 * lato, 505 - 8 * k, 10) for lato, tre_ in enumerate(("\uf8eb\uf8ec\uf8ed", "\uf8f6\uf8f7\uf8f8"))
                                                                        for k, x in enumerate(tre_)] + righe(("D c", 160, 500)), "flux $(u=D c)$")[0].punti] == altrove_("u=(Dc)", "(u=Dc)"),
        str([con_parentesi_alta("flux $" + x + "$") for x in ("u=D c", "u=(D c", "u(=D c)")]))


def su_due_pagine(prima, seconda, md):
    # un blocco che comincia su una pagina e finisce sull'altra
    pgs = [PaginaZone(righe((x, 100, 500))) for x in (prima, seconda)]
    f, _ = confronta(righe(("x", 100, 500)), md)
    f.pagina, f.punti = lambda p: pgs[p], []
    for p in pgs:
        p.codici_dei_pezzi, p.err = {}, [False] * len(p.ch)
    f.elementi = [{"tipo": "testo", "fonti": [{"p": p, "i": 0, "s": None, "bbox": [0, 0, 1, 1]} for p in (0, 1)]}]
    f.illeggibili()
    return [(p["pagina"], p["segno"].get("altrove"), p["segno"]["caratteri"], p["segno"]["nel_md"]) for p in f.punti]


passata("un carattere illeggibile sulla seconda pagina di un blocco tiene la pagina del punto, che ne fa l'identificativo, e il segno "
        "dice la sua; uno che nel PDF non si ritrova porta lo stesso la riga e la colonna del .md",
        su_due_pagine("co\x02", "con \x01T", "co con \ufffdT") == [(1, 1, [4], [1, 7])]
        and su_due_pagine("co", "con xT", "co con \ufffdT") == [(1, None, [], [1, 7])],
        str([su_due_pagine("co\x02", "con \x01T", "co con \ufffdT"), su_due_pagine("co", "con xT", "co con \ufffdT")]))
prima_del_testo = [[p["tipo"] for p in confronta(righe((x, 100, 500)), "the rate was high")[0].punti]
                   for x in ("the rate, JOURNAL was high", "the rate JOURNAL, was high", "the rate (JOURNAL) was high")]
passata("il segno che sta prima di un testo che manca e' del testo rimasto, e ha il suo punto; quelli del testo che manca no",
        [sorted(x) for x in prima_del_testo] == [["punteggiatura", "testo"], ["testo"], ["testo"]], str(prima_del_testo))
# un carattere di un font di parentesi grandi, con l'origine in cima al disegno, e uno comune
grande = pagina_vera([("(", 100, 500, 484, 500.4, D), ("a", 110, 500, 497, 509, D)])
passata("di un carattere la cui scatola non sta attorno alla linea di base la pagina misura l'inchiostro, e degli altri no",
        list(grande.inchiostro) == [0] and [round(800 * x, 1) for x in grande.inchiostro[0]] == [round(800 - 492.2, 1), 16.4],
        str(grande.inchiostro))

# una riga della tabella stampata su due righe: il giallo le prende tutte e due, fino a dove il confronto riprende
pg3 = PaginaZone(righe(("Nome", 100, 500), ("Peso", 200, 500), ("Abc", 100, 480), ("12", 200, 480), ("lungo", 100, 470), ("Def", 100, 450),
                       ("34", 200, 450)))
f3 = object.__new__(verifica.Verifica)
f3.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], pagina=lambda p: pg3)
f3.celle_tabella(0, list(range(len(pg3.ch))), "<table>" + r_t[0] + "<tr><td>Xyz corto</td><td>99</td></tr>" + r_t[2] + "</table>")
# la prima riga stampata e' il resto di quella sopra, e dopo il confronto non riprende: il giallo arriva alla riga sua
pg4 = PaginaZone(righe(("Nome", 100, 500), ("Peso", 200, 500), ("oo", 150, 490), ("Abc", 100, 480), ("19", 200, 480), ("zz", 100, 460)))
f4 = object.__new__(verifica.Verifica)
f4.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], pagina=lambda p: pg4)
f4.celle_tabella(0, list(range(len(pg4.ch))), "<table>" + r_t[0] + r_t[1] + "</table>")
# una cella con un pedice in linea, e una con due cifre scambiate: di ognuna la verifica dice i caratteri da segnare in rosso
pg6 = PaginaZone(righe(("Name", 100, 500), ("Value", 200, 500), ("T", 100, 480)) + [("a", 105, 477, 7), ("1", 109, 477, 7)] + righe(("75", 200, 480), ("Uptake", 100, 460), ("39", 200, 460)))
f6 = object.__new__(verifica.Verifica)
f6.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], celle_dei_problemi=[], posti_md_dei_problemi=[], pagina=lambda p: pg6,
                   md_tabella="| Name | Value |\n|---|---|\n| $T_{a}$ 1 | 75 |\n| Uptake | 93 |")
f6.celle_tabella(0, list(range(len(pg6.ch))), "<table><tr><td>Name</td><td>Value</td></tr><tr><td><eq>T_{a}</eq>1</td><td>75</td></tr>"
                 "<tr><td>Uptake</td><td>93</td></tr></table>")
celle = ["".join(pg6.ch[n] for n in sorted(x)) for x in f6.celle_dei_problemi]
passata("di una cella di tabella la verifica dice il carattere che cambia altezza, o tutta la cella se i caratteri non tornano, uno per "
        "problema",
        celle == ["1", "39"] and ["".join(pg6.ch[n] for n in sorted(x)) for x in f6.righe_dei_problemi] == ["Ta175", "Uptake39"]
        # e la riga del blocco del .md, contata con quella dei trattini, e la colonna
        and f6.posti_md_dei_problemi == [[2, 0], [3, 1]], str([celle, f6.righe_dei_problemi, f6.posti_md_dei_problemi]))

# una tabella di numeri dove il confronto non riprende: una riga piu' sotto ha le stesse cifre in un altro ordine
pg5 = PaginaZone(righe(*[(x, 100 + 60 * c, 500 - 20 * r) for r, ln in enumerate(("1 0.25 0.31", "2 0.44 0.61", "3 0.21 0.57", "4 0.88 0.90"))
                        for c, x in enumerate(ln.split())]))
f5 = object.__new__(verifica.Verifica)
f5.__dict__.update(stat=collections.Counter(), righe_dei_problemi=[], pagina=lambda p: pg5)
f5.celle_tabella(0, list(range(len(pg5.ch))), "<table>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in ln.split()) + "</tr>" for ln in (
    "1 0.25 0.37", "2 0.44 0.69", "3 0.21 0.99", "4 0.88 0.11")) + "</table>")
di_numeri = "".join(pg5.ch[n] for n in sorted((f5.righe_dei_problemi or [[]])[0]))
non_riprende = ["".join(pg4.ch[n] for n in sorted(r)) for r in f4.righe_dei_problemi]
passata("di una riga di tabella stampata su piu' righe, che non torna, il giallo le prende tutte",
        ["".join(pg3.ch[n] for n in sorted(r)) for r in f3.righe_dei_problemi][:1] == ["Abc12lungo"]
        and non_riprende[:1] == ["ooAbc19"] and di_numeri == "10.250.31",
        str(["".join(pg3.ch[n] for n in sorted(r)) for r in f3.righe_dei_problemi]))


manca_tutta = segno_di(righe(("Abu Dhabi, UAE E-mail: rossi@example.org S. N. Neri", 100, 500)), "Abu Dhabi, UAE S. N. Neri")
passata("un testo che nel .md manca per intero apre un punto solo, quello delle lettere, e non un secondo per i suoi segni; una "
        "lettera persa con il suo segno ne apre ancora due",
        [t_ for t_, _ in manca_tutta if t_ in ("testo", "punteggiatura")] == ["testo"]
        and sorted(t_ for t_, _ in segno_di(righe(("uno a. due", 100, 500)), "uno due")) == ["punteggiatura", "testo"],
        str(manca_tutta))
print(json.dumps(esiti))
"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "regole.py").write_text(TRE_REGOLE, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", str(Path(t) / "regole.py"), str(Path(__file__).resolve().parent)], capture_output=True,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
try:
    tre = json.loads(r.stdout.decode("utf-8", "replace"))
except ValueError:
    tre = [["le tre regole si provano", False, r.stderr.decode("utf-8", "replace")[-900:]]]
for nome, bene, dettaglio in tre + ([] if len(tre) == 112 else [["le prove delle regole sono centododici", False, str(len(tre))]]):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio)

# ---- una pagina vera, dalla lettura alla verifica: un posto letto due volte, le parentesi che la pagina disegna e lo strato di testo non
# porta, una lettera greca che la lettura ottica legge come una cifra, il marchio di un nome in apice, due correzioni che non trovano piu' il
# loro testo
TONDA = "2.3 0.17 m 1.04 1.4 0.77 2.6 0.77 4.56 c 0.77 6.59 1.05 7.58 2.3 8.83 c 2.22 9 l 0.78 8 0 6.48 0 4.53 c 0 2.73 0.77 0.95 2.19 0 c h f "


def tonda(x: float, y: int, chiude: bool = False) -> str:
    """Una parentesi tonda disegnata come un tracciato, alta 9 punti: quella che chiude e' la stessa allo specchio."""
    return f"q {-1 if chiude else 1} 0 0 1 {x + 2.3 * chiude} {y - 2} cm {TONDA}Q "


def scritta(x: float, y: float, testo: str, corpo: int = 12, font: str = "F1") -> str:
    return f"BT /{font} {corpo} Tf 1 0 0 1 {x} {y} Tm ({testo}) Tj ET "


# il corsivo matematico: di ogni lettera del font il suo codice Unicode, in UTF-16, e una meta' di coppia surrogata senza l'altra
CORSIVO = {"x": "D835DC65", "e": "D835DF00", "q": "D835"}


def pagina_pdf(contenuto: str) -> bytes:
    """Un PDF di una pagina, con Helvetica (F1), Symbol (F2), il corsivo matematico (F3) e un grassetto (F4)."""
    codici = ("/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapType 2 def 1 begincodespacerange <00> <FF> endcodespacerange\n"
              f"{len(CORSIVO)} beginbfchar\n" + "".join(f"<{ord(c):02X}> <{u}>\n" for c, u in CORSIVO.items()) + "endbfchar endcmap end end")
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R /F4 9 0 R >> >> >>",
               f"<< /Length {len(contenuto)} >>\nstream\n{contenuto}\nendstream",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>", "<< /Type /Font /Subtype /Type1 /BaseFont /Symbol >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /ToUnicode 8 0 R >>", f"<< /Length {len(codici)} >>\nstream\n{codici}\nendstream",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /FontDescriptor << /Type /FontDescriptor /FontName /Helvetica-Bold /Flags 32 "
               "/FontBBox [-170 -228 1003 962] /ItalicAngle 0 /Ascent 718 /Descent -207 /CapHeight 718 /StemV 140 >> /Encoding /WinAnsiEncoding >>"]
    out, pos = "%PDF-1.4\n", []
    for k, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{k} 0 obj\n{o}\nendobj\n"
    inizio = len(out)
    return (out + f"xref\n0 {len(oggetti) + 1}\n0000000000 65535 f \n" + "".join(f"{x:010d} 00000 n \n" for x in pos)
            + f"trailer\n<< /Size {len(oggetti) + 1} /Root 1 0 R >>\nstartxref\n{inizio}\n%%EOF\n").encode("latin-1")


def blocco_letto(testo: str, x0, y0, x1, y1) -> dict:
    """Un blocco di testo di MinerU, con le formule fra «$», e la sua zona in punti dal basso."""
    return {"type": "text", "bbox": [x0 / 595, (842 - y1) / 842, x1 / 595, (842 - y0) / 842],
            "content": [{"type": "equation_inline" if k % 2 else "text", "content": t} for k, t in enumerate(testo.split("$")) if t]}


def con_le_tonde(y: int, prima: str, nome: str, dentro: str, dopo: str, font: str = "F1") -> str:
    # «G(x)» con le due parentesi disegnate, che nello strato di testo non ci sono
    return scritta(72, y, prima) + scritta(140, y, nome) + tonda(150, y) + scritta(153.5, y, dentro, font=font) + tonda(163, y, True) + scritta(166.5, y, dopo)


PAGINA_VERA = (scritta(450, 770, "\\(8\\)", 8) + scritta(72, 700, "A clean Zanfil") + scritta(145, 704, "\\256", 8) + scritta(151, 700, ", then the gel.")
           + con_le_tonde(640, "Here the rate", "G", "x", ". The gel stays.") + con_le_tonde(600, "Then the limit", "G", "\\245", ". The salt stays.", "F2")
           + con_le_tonde(560, "And the heat", "Q", "x", "is lost.") + con_le_tonde(460, "Now the mass", "M", "x", "goes up.")
           + con_le_tonde(420, "Last the flux", "J", "x", "goes on.") + scritta(72, 500, "Here the poly-") + scritta(145, 500, "d", font="F2")
           + scritta(151, 500, "-gel and the") + scritta(216, 500, "d", font="F2") + scritta(224, 500, "form."))
LETTURA_B = [("(8) (8)", 446, 766, 466, 780), ("(8)", 446, 766, 466, 780), ("A clean Zanfil® , then the gel.", 70, 696, 300, 714),
         ("Here the rate $G(x)$. The gel stays.", 70, 636, 300, 652), (r"Then the limit $G(\infty)$. The salt stays.", 70, 596, 300, 612),
         ("And the heat $Q(x))$ is lost.", 70, 556, 300, 572), ("Now the mass $Mx)$ goes up.", 70, 456, 300, 472), ("Last the flux $(Jx)$ goes on.", 70, 416, 300, 432),
         ("Here the poly-δ-gel and the δ form.", 70, 496, 300, 512)]
try:
    import pypdfium2.raw  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError:
    print("nota  la pagina vera non si prova: a questo Python mancano pypdfium2 o PIL")
else:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        cart = Path(t).resolve() / "lavoro" / "doc"
        for lettura, righe_ in (("mineru", LETTURA_B), ("mineru-ocr", [(x[0].replace("δ", "8"), *x[1:]) for x in LETTURA_B[1:]])):
            (cart / "_raw" / lettura).mkdir(parents=True)
            (cart / "_raw" / lettura / "middle_json.json").write_text(json.dumps(
                {"pages": [{"page_idx": 0, "blocks": [blocco_letto(*x) for x in righe_]}], "metadata": {}}), encoding="utf-8")
        (cart / "doc.pdf").write_bytes(pagina_pdf(PAGINA_VERA))
        (Path(t) / "luoghi.json").write_text("{}", encoding="utf-8")
        ambiente = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_") and k.upper() != "MINERU_HOME"}
        ambiente.update(VERBATIMD_LUOGHI=str(Path(t) / "luoghi.json"), VERBATIMD_RADICE=t, VERBATIMD_LAVORO=str(cart.parent), PYTHONIOENCODING="utf-8")
        guai = ""

        def lancia(programma: str, *opzioni: str) -> None:
            global guai
            r = subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / programma), str(cart / "doc.pdf"), *opzioni], capture_output=True, env=ambiente)
            guai += (r.stdout + r.stderr).decode("utf-8", "replace")[-900:] if r.returncode else ""

        lancia("pdf2md.py")
        lancia("verifica.py")
        leggi = lambda f, d: (cart / f).read_text(encoding="utf-8-sig") if (cart / f).exists() else d  # noqa: E731
        md, mappa_ = leggi("testo.md", ""), json.loads(leggi("_raw/mappa.json", '{"scartati": []}'))
        simboli_, punti_ = [list(csv.DictReader(leggi(f, "").splitlines(), delimiter=";")) for f in ("_raw/simboli.csv", "_raw/registro.csv")]
        # due correzioni di una versione di prima, che cercano un testo che non c'e' piu': la regola aveva tolto lo spazio dopo il marchio
        # quando il marchio era in linea, e una persona aveva corretto un'altra parola
        VECCHIE = [{"id": "aaaa0001", "pagina": 1, "prima": "Zanfil® , then", "dopo": "Zanfil®, then", "chi": "regola fissa: spazio prima di una virgola o di un punto"},
                   {"id": "aaaa0002", "pagina": 1, "prima": "a clear cloth", "dopo": "a clean cloth", "chi": "Ada"}]
        campi_ = list(punti_[0]) if punti_ else []
        with open(cart / "_raw" / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=campi_, delimiter=";")
            w.writeheader()
            w.writerows(punti_ + [dict.fromkeys(campi_, "") | {**c, "tipo": "testo", "esito": "correggi", "quando": "2026-01-01"} for c in VECCHIE])
        (cart / "_raw" / "correzioni.json").write_text(json.dumps({"correzioni": [{**c, "origine": "registro"} for c in VECCHIE]}), encoding="utf-8")
        lancia("verifica.py", "--aggiorna")
        dopo_ = [p["nota"] for p in csv.DictReader(leggi("_raw/registro.csv", "").splitlines(), delimiter=";") if p["tipo"] == "correzione non applicata"]
        restano_ = [c["id"] for c in json.loads(leggi("_raw/correzioni.json", '{"correzioni": []}'))["correzioni"]]
        riga_ = json.loads(leggi("_raw/stato-verifica.json", "{}")).get("riga", "")
    punti_ = [(p["tipo"], p["nota"]) for p in punti_]
    for detto, bene in (
            ("di un posto che la lettura ha dato due volte resta il testo che la pagina porta, l'altro sta fra gli scartati della mappa con il suo motivo, e la "
             "verifica non apre un punto", md.count("(8)") == 1 and [(x["i"], x["motivo"], x["testo"]) for x in mappa_["scartati"]] == [(0, "doppione", "(8) (8)")]
             and not any("8" in nota for _, nota in punti_)),
            ("le parentesi di una formula che la pagina disegna, e che lo strato di testo non porta, non aprono un punto; una che la pagina non ha, una che nel .md manca, "
             "o che sta altrove si'",
             sorted(nota for tipo, nota in punti_ if tipo == "punteggiatura") == ["parentesi in un altro posto: nel PDF «J(x)», nel .md «(Jx)»", "punteggiatura solo nel PDF: ''  solo nel .md: ')'",
                                                                                  "punteggiatura solo nel PDF: '('  solo nel .md: ''"]),
            ("una lettera greca che il PDF porta con il suo codice, e che la lettura ottica legge sempre come una cifra, non fa una domanda ne' un punto",
             "poly-δ-gel and the δ form" in md and simboli_ == [] and {tipo for tipo, _ in punti_} == {"punteggiatura"}),
            ("il marchio di un nome commerciale stampato piccolo e alzato va in apice, senza lo spazio che la lettura metteva prima della virgola",
             r"A clean Zanfil$^{\circledR}$, then" in md),
            ("la correzione di una regola, che un'altra regola ha superato, esce senza un punto e senza un altro giro da fare; quella di una persona resta da rivedere",
             len(dopo_) == 1 and "aaaa0002" in dopo_[0] and restano_ == ["aaaa0002"] and "1 correzioni non applicate" in riga_ and "da applicare" not in riga_)):
        ESITI.append(bool(bene) and not guai)
        print(("ok    " if ESITI[-1] else "FALLITA ") + detto)
        if not ESITI[-1]:
            print("      " + (guai or str([md, mappa_["scartati"], punti_, simboli_, dopo_, restano_, riga_])))

    # il giro intero, fino al messaggio in chat, su una pagina con il corsivo matematico. La formula a parte ha un segno sbagliato, e il suo punto porta
    # i caratteri del PDF; una meta' di coppia surrogata rimasta sola sta nel PDF e nella lettura; e la tabella, che la lettura ha letto male, si
    # ricostruisce dai caratteri del PDF, senza il titolo e i nomi delle colonne che sono dentro la sua zona
    NUMERI = [[f"{100 + k}", f"{1310 + 7 * k}", f"{2 + k}.5"] for k in range(5)]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        cart, guai = Path(t).resolve() / "lavoro" / "doc", ""
        (cart / "_raw" / "mineru").mkdir(parents=True)
        (cart / "doc.pdf").write_bytes(pagina_pdf(
            scritta(72, 700, "The value") + scritta(126, 700, "x", font="F3") + scritta(136, 700, "= 3 and") + scritta(180, 700, "e", font="F3")
            + scritta(190, 700, "are small in the bed.") + scritta(200, 640, "x", font="F3") + scritta(208, 640, "= 3") + scritta(226, 640, "e", font="F3")
            + scritta(236, 640, "+ 5") + scritta(72, 580, "With") + scritta(100, 580, "q", font="F3") + scritta(110, 580, "= 2 the gel stays soft.")
            + scritta(72, 516, "Table 1 of the soft gel") + "".join(scritta(72 + 70 * j, 500, x, font="F4") for j, x in enumerate(("Name", "Mass", "Flux")))
            + "".join(scritta(72 + 70 * j, 484 - 16 * k, x) for k, ln in enumerate(NUMERI) for j, x in enumerate(ln))))
        blocchi_ = [blocco_letto("The value $x=3$ and ε are small in the bed.", 70, 696, 320, 712),
                    {"type": "equation", "bbox": [190 / 595, 186 / 842, 270 / 595, 206 / 842], "content": r"x=3\varepsilon-5"},
                    blocco_letto("With \ud835 = 2 the gel stays soft.", 70, 576, 320, 592),
                    {"type": "table", "bbox": [66 / 595, 314 / 842, 270 / 595, 430 / 842], "content": [
                        {"type": "table_body", "bbox": [66 / 595, 314 / 842, 270 / 595, 430 / 842], "content": "<table><tr><td>Name</td><td>Mass</td><td>Flux</td></tr>"
                         + "".join(f"<tr><td>{a}</td><td>{b[:2]} {b[2:]}1</td><td>{c[0]} 5</td></tr>" for a, b, c in NUMERI) + "</table>"}]}]
        (cart / "_raw" / "mineru" / "middle_json.json").write_text(json.dumps({"pages": [{"page_idx": 0, "blocks": blocchi_}], "metadata": {}}), encoding="utf-8")
        (Path(t) / "luoghi.json").write_text("{}", encoding="utf-8")
        ambiente.update(VERBATIMD_LUOGHI=str(Path(t) / "luoghi.json"), VERBATIMD_RADICE=t, VERBATIMD_LAVORO=str(cart.parent))
        for comando in (("pdf2md.py",), ("verifica.py",), ("controllo.py", "prepara"), ("controllo.py", "messaggio")):
            r = subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / comando[0]), *comando[1:], str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            guai += (r.stdout + r.stderr).decode("utf-8", "replace")[-900:] if r.returncode else ""
        md, punti_ = leggi("testo.md", ""), [(p["tipo"], p["pdf"]) for p in csv.DictReader(leggi("_raw/registro.csv", "").splitlines(), delimiter=";")]
    ESITI.append(not guai and "With \ufffd = 2" in md and "| 104 | 1338 | 6.5 |" in md
                 and sorted(punti_) == [("carattere illeggibile", ""), ("segno", "x=3ε+5"), ("tabella ricostruita", "")])
    print(("ok    " if ESITI[-1] else "FALLITA ") + "su una pagina con il corsivo matematico il giro va dalla lettura al messaggio in chat senza un errore: le sue lettere sono quelle "
          "del .md e non aprono un punto, un segno sbagliato apre il suo, una meta' di coppia surrogata rimasta sola e' un carattere che non si legge, e una "
          "tabella rifatta dal PDF non ne apre altri")
    if not ESITI[-1]:
        print("      " + (guai or ascii([md, punti_])))

# ---- due formule vicine: il PDF scrive la prima nell'ordine in cui la disegna, e la sua coda cade sul confine con la seconda
GUIDA_CONFINE = """
import sys
try:
    import pypdfium2  # noqa: F401
except ImportError:
    # qui le pagine sono finte, e la libreria dei PDF serve solo a importare la verifica
    import types
    class Finto(types.ModuleType):
        def __getattr__(self, nome):
            return 0
    sys.modules["pypdfium2"] = Finto("pypdfium2")
    sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica as V
pdf, md = "gg12\u03c4\u03c64142", "\u03c4g\u03c6g124142"
casi = {"giusto": (pdf, md, [(0, 6), (6, 10)]), "errore nella seconda": (pdf, md[:-1] + "3", [(0, 6), (6, 10)]),
        "errore nella prima": (pdf, md.replace("\u03c6", "\u03c8"), [(0, 6), (6, 10)]), "manca la seconda": (pdf, md[:6], [(0, 6)]),
        "coda della seconda": ("ab" + "21c", "ab" + "c12", [(0, 2), (2, 5)])}
print({nome: [(d["solo_a"], d["solo_b"]) for d in V.confronta_seq(*c)] for nome, c in casi.items()})
"""
import subprocess as _sp  # noqa: E402
_r = _sp.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", GUIDA_CONFINE, str(QUI)], capture_output=True, encoding="utf-8")
try:
    _casi = eval(_r.stdout.strip() or "{}")
except SyntaxError:
    _casi = {}
ok = bool(_casi.get("giusto") == [] and _casi.get("coda della seconda") == [] and _casi.get("errore nella seconda")
          and _casi.get("errore nella prima") and _casi.get("manca la seconda"))
ESITI.append(ok)
print(("ok      " if ok else "FALLITA ") + "due formule vicine: i caratteri che il PDF porta sul loro confine contano in una sola "
      "delle due, e un errore vero nella prima o nella seconda, o una formula che manca, resta un punto", flush=True)
if not ok:
    print("      " + _r.stdout + _r.stderr[-800:])

# un font di simboli: i codici che stanno per un altro carattere, e i due segni che hanno lo stesso codice nelle due codifiche
GUIDA_SIMBOLI = GUIDA_CONFINE.split("pdf, md = ")[0] + """
print([V.codice_di_simboli("ABCDEF+SymbolMT", c) for c in "D´°±"] + [V.codice_di_simboli("Times", "D")])
P = V.tabella_piatta
import types
def pg(pezzi):
    x = types.SimpleNamespace(ch=[], taglia=[], base=[], x0=[], x1=[], w=1)
    for t, taglia, base in pezzi:
        for c in t: x.ch.append(c); x.taglia.append(taglia); x.base.append(base); x.x0.append((x.x1 or [0])[-1]); x.x1.append(x.x0[-1] + .3 * taglia)
    return x
E = lambda pezzi, n: V.trattino_in_apice(pg(pezzi), n)
print([E([("L", 10, 100), ("-1", 6, 104)], 1), E([("L", 10, 100), ("- 1", 6, 104)], 1), E([("L-1", 10, 100)], 1), E([("Cl", 10, 100), ("- ", 6, 104), ("ions", 10, 100)], 2),
       E([("*–", 6, 104), ("Ada", 10, 100)], 1), E([("# –", 10, 104), ("Ada", 10, 100)], 2), E([("*", 6, 104), ("–Ada", 10, 100)], 1),
       E([("eq. 9–\\r\\n", 10, 100), ("10", 10, 88)], 5), E([("*–\\r\\n", 6, 104), ("Ada", 10, 100)], 1)])
# il contorno di «(», «)», «[», «{» e «|», ogni punto con la sua curva o no
tonda = [(2.3, .17, 0), (1.04, 1.4, 1), (.77, 2.6, 1), (.77, 4.56, 1), (.77, 6.59, 1), (1.05, 7.58, 1), (2.3, 8.83, 1), (2.22, 9, 0), (.78, 8, 1), (0, 6.48, 1), (0, 4.53, 1), (0, 2.73, 1), (.77, .95, 1), (2.19, 0, 1)]
quadra = [(0, 0, 0), (2, 0, 0), (2, .5, 0), (.6, .5, 0), (.6, 8.5, 0), (2, 8.5, 0), (2, 9, 0), (0, 9, 0)]
graffa = [(3, 0, 0), (1.9, .1, 1), (1.4, .6, 1), (1.4, 1.6, 1), (1.4, 3.2, 0), (1.4, 4, 1), (.9, 4.4, 1), (0, 4.5, 1), (.9, 4.6, 1), (1.4, 5, 1), (1.4, 5.8, 1), (1.4, 7.4, 0), (1.4, 8.4, 1), (1.9, 8.9, 1), (3, 9, 1), (2.1, 7.4, 0), (2.1, 5.8, 0), (2.1, 3.2, 0), (2.1, 1.6, 0)]
print([V.parentesi_del_tracciato(x) for x in (tonda, [(-x, y, c) for x, y, c in tonda], quadra, graffa, [(0, 0, 0), (.5, 0, 0), (.5, 9, 0), (0, 9, 0)], [(3 * x, y, c) for x, y, c in tonda])])
print([P("| kg kg⁻¹ |") == P("| kg kg- 1 |"), P("| a$^{8,14}$ |") == P("| a8,14 |"), P("| 10⁻³ |") == P("| 10⁻² |"), P("| -1 | 2 |") == P("| 1 | 2 |"),
       P("| PM$_{2.5}$ | Re$^{-0.8}$ |") == P("| PM2.5 | Re- 0.8 |")])
"""
_r = _sp.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", GUIDA_SIMBOLI, str(QUI)], capture_output=True, encoding="utf-8")
_r1, _r0, _r3, _r2 = (_r.stdout.strip().split("\n") + ["", "", "", ""])[:4]
ok = _r0.strip() == "['meno', 'meno', '', 'meno', 'richiamo', 'richiamo', '', '', 'richiamo']"
ESITI.append(ok)
print(("ok      " if ok else "FALLITA ") + "un trattino alzato sta in apice: il meno di un esponente, la carica di uno ione, quello accanto al suo richiamo; in linea no, nemmeno "
      "dopo un richiamo o a fine riga", flush=True)
if not ok:
    print("      " + _r.stdout + _r.stderr[-800:])
ok = _r3.strip() == "['(', ')', '', '', '', '']"
ESITI.append(ok)
print(("ok      " if ok else "FALLITA ") + "di un tracciato e' una parentesi tonda il contorno curvo, stretto e alto con la pancia da un lato; una quadra, una graffa, una barra e una "
      "curva larga no", flush=True)
if not ok:
    print("      " + _r.stdout + _r.stderr[-800:])
ok = _r2.strip() == "[True, True, False, False, True]"
ESITI.append(ok)
print(("ok      " if ok else "FALLITA ") + "una tabella con gli esponenti scritti da pdf2md e' ancora quella di MinerU; con un altro esponente, o un segno in meno, no", flush=True)
if not ok:
    print("      " + _r.stdout + _r.stderr[-800:])
ok = _r1.strip() == "[True, True, False, False, False]"
ESITI.append(ok)
print(("ok      " if ok else "FALLITA ") + "in un font di simboli «°» e «±» sono il carattere stampato, e la loro proposta non si perde; «D» e «´» no", flush=True)
if not ok:
    print("      " + _r.stdout + _r.stderr[-800:])

# che cosa le immagini del .md mostrano della pagina: lo dice il riquadro con cui sono salvate; di una mappa che non lo dice, il pezzo con le
# sue etichette e un poco di margine, come prima. Una scritta del PDF che l'immagine salvata non mostra, e che non sta in nessuna zona, si segnala
GUIDA_FIGURE = GUIDA_RITAGLI.split("raw = Path(sys.argv[2])")[0] + r"""
import collections
def pagina(righe):
    pg = types.SimpleNamespace(ch=[], cx=[], cy=[], x0=[], x1=[], alt=[], taglia=[], inchiostro={})
    for testo, x, y in righe:
        for k, c in enumerate(testo):
            for nome, v in (("ch", c), ("cx", x + .01 * k), ("cy", y), ("x0", x + .01 * k - .004), ("x1", x + .01 * k + .004), ("alt", .012), ("taglia", 9)):
                getattr(pg, nome).append(v)
    pg.originale, pg.forti = list(pg.ch), lambda idx: [(pg.ch[n], n) for n in idx if pg.ch[n].isalnum()]
    return pg
pg = pagina([("Time", .30, .515), ("Legend", .61, .40), ("Lost", .30, .65)])
MINERU = {"blocks": [{"type": "chart", "bbox": [.2, .3, .6, .5], "content": [{"type": "chart_body", "bbox": [.2, .3, .6, .5], "content": ""}]},
                     {"type": "text", "bbox": [.2, .62, .6, .68], "content": "Lost"}]}
def guarda(md, elemento):
    f = object.__new__(verifica.Verifica)
    f.__dict__.update(md=[md], elementi=[dict(elemento, tipo="figura")], pagine_b={0: MINERU}, pagine_c={}, stat=collections.Counter(), punti=[], riga=[1])
    f.pagina, f.inchiostro, f.corpo_pagina, f.testate = (lambda p: pg), (lambda p, r: True), (lambda p: 9), collections.Counter
    mostrate = [[[round(x, 2) for x in r], m] for r, m in f.immagini_mostrate(0)]
    f.fuori_zona(0, list(range(len(pg.ch))))
    return [mostrate, [p["pdf"] for p in f.punti]]
FONTE, IM = {"p": 0, "i": 0, "s": 0, "bbox": [.2, .3, .6, .5]}, "![Fig. 1](figures/p001-fig01.png)"
print(json.dumps([guarda(IM, {"fonti": [FONTE], "riquadro": [.19, .29, .61, .53]}), guarda(IM, {"fonti": [FONTE]}), guarda("A text in its place.", {"fonti": [FONTE], "riquadro": [.19, .29, .61, .53]}),
                  guarda(IM, {"fonti": []}), guarda(IM, {"fonti": [{"p": 0, "i": 1, "s": None, "bbox": [.2, .62, .6, .68]}]}),
                  guarda("![Table 1](figures/p001-tab01.png)", {"fonti": [FONTE], "riquadro": [.19, .29, .61, .53], "tabella": True})]))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FIGURE, str(QUI), "."], capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [[[[[0.19, 0.29, 0.61, 0.53], 0.0]], ["Legend", "Lost"]], [[[[0.2, 0.3, 0.67, 0.53], 0.03]], ["Lost"]], *[[[], ["Legend", "Time", "Lost"]]] * 4]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un'immagine del .md mostra il riquadro con cui e' salvata, e una scritta fuori da li' si segnala; di una mappa che non lo dice valgono il pezzo e le sue "
      "etichette, come prima; un paragrafo che non e' piu' un'immagine, o un'immagine al posto di un testo, non mostrano niente, e l'immagine di una tabella non sta per le sue parole")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-900:])

print(f"PROVE DI VERIFICA: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di revisione.py: quali righe del registro e quali proposte mette davanti alla persona, come
registra e conta le sue risposte, che la misura non c'e' finche' manca una risposta, che nel registro
scrive solo cio' che la risposta della persona a una proposta decide - la «giusta», con le voci uguali
per analogia, la rettifica, e l'«ok» di «il .md e' gia' giusto» -, e che non scrive mai nel .md.

Perche' esiste. La revisione e' il solo posto dove una correzione composta dalle letture dei giudici
entra nel registro, e ci entra a nome della persona: se scrivesse una proposta che la persona non ha
detto giusta, o una diversa da quella che ha visto, il .md porterebbe un testo che nessuna persona ha
approvato. E misura le correzioni dei giudici: se prende una riga che non lo e', o ne lascia fuori una,
la misura e' di un'altra cosa; se registra una risposta sotto un'altra correzione, o dichiara fatta una
misura a cui manca una risposta, la misura e' falsa. Ogni prova prepara in una cartella temporanea un documento con il registro e il .md,
lancia revisione.py in un processo - prepara con --senza-ritagli, che non apre il PDF -, e guarda
l'uscita, i file scritti, e che il registro e il .md siano rimasti byte per byte. Una prova fa
comporre una correzione a giudici.py applica, e guarda che revisione.py la trovi fra le proposte: il
file lo scrive giudici.py, e se cambia li' la revisione non deve restare indietro in silenzio.

I ritagli si provano su un PDF di una pagina scritto qui, e solo dove il Python che
lancia le prove ha pypdfium2 e PIL: la' prepara gira con i ritagli, e si guarda che ogni ritaglio
porti una riga rossa sotto i caratteri che la correzione cambia, e nessun segno dove il pezzo non si
trova. Dove le due librerie mancano
quelle prove non girano, e una riga lo dice: non contano ne' passate ne' cadute.

Uso:  python -I prova_revisione.py        esce con 1 se una prova non passa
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
A = chr(10)
CAMPI = ["id", "pagina", "riga", "md", "prima", "dopo", "esito", "chi", "quando", "commento"]
DIVERSO = "il .md e' diverso dalla lettura dei 3 giudici; il testo del PDF conferma"
NESSUNA = ("il .md e la proposta sono diversi dalla lettura dei 3 giudici; la correzione e' costruita dalle "
           "letture, e la seconda lettura conferma")
SCELTA = "la proposta coincide con la lettura dei 3 giudici"
RIGHE = [
    {"id": "P1", "pagina": "2", "riga": "1", "md": "the ratio A/B is high", "prima": "AB", "dopo": "A/B", "esito": "correggi",
     "chi": "giudici 3/3", "commento": DIVERSO},
    {"id": "P2", "pagina": "3", "riga": "3", "md": "at T = 300 K", "prima": "T 300", "dopo": "T = 300", "esito": "correggi",
     "chi": "giudici 3/3", "commento": NESSUNA},
    {"id": "P3", "pagina": "4", "md": "the valve was closed", "prima": "c1osed", "dopo": "closed", "esito": "correggi",
     "chi": "giudici 3/3", "commento": SCELTA},
    {"id": "P4", "pagina": "5", "md": "a value of 100", "prima": "l00", "dopo": "100", "esito": "correggi",
     "chi": "una persona", "commento": DIVERSO},
    {"id": "P5", "pagina": "6", "md": "x", "prima": "", "dopo": "", "esito": "ok", "chi": "giudici 3/3",
     "commento": "il .md coincide con la lettura dei 3 giudici"},
]
MD = "the ratio A/B is high" + A + A + "at T 300 K the flow stops" + A + A + "the valve was closed" + A


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + dettaglio[-1200:], flush=True)


def ambiente(lavoro):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env["VERBATIMD_LAVORO"] = str(lavoro)
    return env


def documento(lavoro, righe=RIGHE, md=MD, nome=None):
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True, exist_ok=True)
    suf = f"-{nome}" if nome else ""
    reg = cart / "_raw" / f"registro{suf}.csv"
    with open(reg, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    f_md = cart / (f"{nome}.md" if nome else "testo.md")
    f_md.write_text(md, encoding="utf-8", newline=A)
    return cart / "articolo.pdf", reg, f_md


def lancia(lavoro, comando, pdf, *altro):
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "revisione.py"), comando, str(pdf), *altro],
                       capture_output=True, env=ambiente(lavoro))
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def da_chiedere(lavoro, pdf, *altro):
    """Le voci senza risposta, come le stampa domande; None se domande non esce con 0."""
    rc, out = lancia(lavoro, "domande", pdf, *altro)
    return json.loads(out)["senza_risposta"] if rc == 0 else None


def rispondi(lavoro, pdf, voce, come, testo=None, chi="Ada", *altro):
    arg = ["--id", voce["id"], "--impronta", voce["impronta"], "--esito", come, "--chi", chi, *altro]
    return lancia(lavoro, "rispondi", pdf, *arg, *(["--testo", testo] if testo is not None else []))


def pronto(t, **kw):
    """Un documento con prepara gia' lanciato, e le sue due voci."""
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, **kw)
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf)
    assert rc == 0 and voci is not None, out
    return lavoro, pdf, reg, md, voci


# Che cosa prepara mette davanti alla persona
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro)
    prima = (reg.read_bytes(), md.read_bytes())
    rc0, out0 = lancia(lavoro, "domande", pdf)
    esito("prima di prepara, domande esce con 1 e dice di lanciare prepara", rc0 == 1 and "lancia prima prepara" in out0, out0)
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    f = lavoro / "revisione-doc.md"
    testo = f.read_text(encoding="utf-8") if f.exists() else ""
    f_el = lavoro / "doc" / "_raw" / "revisione-elenco.json"
    elenco = json.loads(f_el.read_text(encoding="utf-8"))["voci"] if f_el.exists() else []
    esito("prepara mostra le due correzioni costruite, e solo quelle, e ne scrive l'elenco",
          rc == 0 and [(v["voce"], v["id"]) for v in elenco] == [("R.1", "P1"), ("R.2", "P2")]
          and testo.count("### R.") == 2 and "2 correzioni costruite" in out, f"uscita {rc}; elenco {elenco}" + A + out)
    esito("prepara non tocca il registro ne' il .md", (reg.read_bytes(), md.read_bytes()) == prima)
    esito("il file serve a guardare: non porta un posto dove scrivere la risposta",
          "Risposta" not in testo and "La risposta non si scrive qui" in testo, testo)
    esito("una correzione gia' nel .md si mostra come gia' dentro, una non ancora applicata come non ancora",
          "(è già nel .md):" in testo.split("### R.2")[0] and "(non è ancora nel .md):" in testo.split("### R.2")[1]
          and "> the ratio AB is high" in testo and "> at T = 300 K the flow stops" in testo, testo)
    voci = da_chiedere(lavoro, pdf)
    esito("domande elenca le due voci senza risposta, con cio' che serve a chiederle",
          voci is not None and [v["voce"] for v in voci] == ["R.1", "R.2"]
          and voci[0]["prima"] == "AB" and voci[0]["dopo"] == "A/B" and voci[0]["pagina"] == "2"
          and voci[0]["commento"] == DIVERSO and len(voci[0]["impronta"]) == 8, str(voci))

with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=RIGHE[2:])
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    rc_e, out_e = lancia(lavoro, "esito", pdf)
    esito("senza correzioni costruite prepara scrive l'elenco vuoto, ed esito da' una misura di zero voci, completa",
          rc == 0 and "0 correzioni costruite" in out and da_chiedere(lavoro, pdf) == [] and rc_e == 0
          and "0 correzioni costruite riviste: 0 giuste, 0 sbagliate" in out_e
          and "non c'è nessuna correzione costruita" in (lavoro / "revisione-doc.md").read_text(encoding="utf-8"),
          out + out_e)
    reg.unlink()
    usciti = [lancia(lavoro, c, pdf, *a) for c, a in (
        ("prepara", ["--senza-ritagli"]), ("domande", []), ("esito", []),
        ("rispondi", ["--id", "P1", "--impronta", "00000000", "--esito", "giusta", "--chi", "Ada"]))]
    esito("senza il registro i quattro comandi escono con 1 e lo dicono",
          all(rc == 1 and "manca il registro" in out for rc, out in usciti), str(usciti))

# Le risposte, e la misura che non c'e' finche' ne manca una
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    prima = (reg.read_bytes(), md.read_bytes())
    rc, out = lancia(lavoro, "esito", pdf)
    f_esito = lavoro / "esito-revisione-doc.md"
    esito("senza risposte la misura non c'e': esito esce con 1 e nomina le voci che mancano",
          rc == 1 and "MISURA NON COMPLETA: mancano 2 risposte su 2 correzioni costruite: R.1, R.2" in out
          and "MISURA NON COMPLETA" in f_esito.read_text(encoding="utf-8"), out)
    rc1, out1 = rispondi(lavoro, pdf, voci[0], "giusta")
    resta = da_chiedere(lavoro, pdf)
    rc, out = lancia(lavoro, "esito", pdf)
    esito("con una risposta su due la misura non c'e' ancora, e domande chiede la sola voce che manca",
          rc1 == 0 and "R.1 registrata: giusta; restano 1 voci senza risposta su 2" in out1
          and [v["voce"] for v in resta] == ["R.2"] and rc == 1
          and "MISURA NON COMPLETA: mancano 1 risposte su 2 correzioni costruite: R.2" in out, out1 + out)
    rc2, out2 = rispondi(lavoro, pdf, voci[1], "sbagliata", "manca il meno; qui: \"T = -300\"" + A + "e sotto")
    rc, out = lancia(lavoro, "esito", pdf)
    scritto = f_esito.read_text(encoding="utf-8")
    esito("con tutte le risposte la misura c'e': una giusta e una sbagliata, con le parole della persona",
          rc2 == 0 and rc == 0 and "2 correzioni costruite riviste: 1 giuste, 1 sbagliate" in out and "NON COMPLETA" not in scritto
          and "manca il meno; qui: \"T = -300\" e sotto (Ada, " in scritto.split("## Sbagliate")[1].split("##")[0]
          and "R.1, `P1`" in scritto.split("## Giuste")[1] and da_chiedere(lavoro, pdf) == [], out2 + out + scritto)
    esito("rispondi ed esito non toccano il registro ne' il .md", (reg.read_bytes(), md.read_bytes()) == prima)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    # la tabella porta gia' una «sbagliata» senza parole, che rispondi non scriverebbe: resta valida
    rispondi(lavoro, pdf, voci[0], "sbagliata", "da togliere")
    f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    f_ris.write_bytes(f_ris.read_bytes().replace(b";sbagliata;da togliere;", b";sbagliata;;"))
    rispondi(lavoro, pdf, voci[1], "giusta")
    rc, out = lancia(lavoro, "esito", pdf)
    scritto = (lavoro / "esito-revisione-doc.md").read_text(encoding="utf-8")
    esito("una «sbagliata» senza parole si conta sbagliata, e l'esito lo dice",
          rc == 0 and "1 giuste, 1 sbagliate" in out and "(senza parole)" in scritto.split("## Sbagliate")[1].split("##")[0],
          out + scritto)

# Cio' che rispondi rifiuta, senza scrivere
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    for nome, voce, come, testo, chi, messaggio in (
        ("una voce che non e' fra quelle mostrate", dict(voci[0], id="P9"), "giusta", None, "Ada", "nessuna voce mostrata"),
        ("l'impronta di un'altra correzione", dict(voci[0], impronta="00000000"), "giusta", None, "Ada", "nessuna voce mostrata"),
        ("una «giusta» con un testo", voci[0], "giusta", "ma manca la barra", "Ada", "non porta un testo"),
        ("una «sbagliata» senza il perche'", voci[0], "sbagliata", None, "Ada", "porta il perche'"),
        ("una «sbagliata» con un perche' di soli spazi", voci[0], "sbagliata", "   ", "Ada", "porta il perche'"),
        ("una risposta senza il nome di chi la da'", voci[0], "giusta", None, "  ", "manca il nome"),
    ):
        rc, out = rispondi(lavoro, pdf, voce, come, testo, chi)
        esito(f"rispondi rifiuta {nome}, e non scrive", rc == 1 and messaggio in out and "Niente registrato".lower() in out.lower()
              and not f_ris.exists(), f"uscita {rc}" + A + out)
    rispondi(lavoro, pdf, voci[0], "giusta")
    com_era = f_ris.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "ho cambiato idea")
    esito("una voce che ha gia' la sua risposta non si cambia senza dirlo: la tabella resta com'era",
          rc == 1 and "ha gia' la sua risposta (giusta)" in out and f_ris.read_bytes() == com_era, out)
    rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "ho cambiato idea", "Ada", "--sostituisci")
    rispondi(lavoro, pdf, voci[1], "giusta")
    rc2, out2 = lancia(lavoro, "esito", pdf)
    esito("con --sostituisci la risposta cambia, e l'uscita dice quella di prima",
          rc == 0 and "R.1 registrata: sbagliata: ho cambiato idea (prima: giusta)" in out
          and rc2 == 0 and "1 giuste, 1 sbagliate" in out2, out + out2)

# Il registro che cambia dopo prepara
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    rispondi(lavoro, pdf, voci[0], "giusta")
    rispondi(lavoro, pdf, voci[1], "giusta")
    cambiate = [dict(r) for r in RIGHE]
    cambiate[0]["dopo"] = "A-B"
    documento(lavoro, righe=cambiate)
    usciti = [lancia(lavoro, "domande", pdf), lancia(lavoro, "esito", pdf), rispondi(lavoro, pdf, voci[0], "giusta")]
    esito("se una correzione cambia nel registro dopo prepara, domande, esito e rispondi si fermano e chiedono prepara",
          all(rc == 1 and "rilancia prepara" in out for rc, out in usciti), str(usciti))
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    resta = da_chiedere(lavoro, pdf)
    rc, out = lancia(lavoro, "esito", pdf)
    esito("dopo il nuovo prepara la risposta alla voce non cambiata resta, e la voce cambiata va chiesta di nuovo",
          [v["voce"] for v in resta] == ["R.1"] and rc == 1 and "mancano 1 risposte su 2 correzioni costruite: R.1" in out
          and "1 delle risposte sono a correzioni che il registro non porta piu'" in out, str(resta) + out)
    rispondi(lavoro, pdf, resta[0], "sbagliata", "non e' una barra")
    rc, out = lancia(lavoro, "esito", pdf)
    scritto = (lavoro / "esito-revisione-doc.md").read_text(encoding="utf-8")
    esito("e con la risposta nuova la misura c'e', e conta anche la risposta data alla correzione di prima",
          rc == 0 and "3 correzioni costruite riviste: 2 giuste, 1 sbagliate; 1 delle risposte sono a correzioni" in out
          and "`P1`: giusta" in scritto.split("## Risposte a correzioni che il registro non porta più")[1], out + scritto)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    rispondi(lavoro, pdf, voci[0], "giusta")
    documento(lavoro, righe=RIGHE + [dict(RIGHE[0], id="P7", pagina="9")])
    rc, out = lancia(lavoro, "esito", pdf)
    esito("una correzione costruita entrata nel registro dopo prepara, mai mostrata, ferma esito: non e' una voce saltata",
          rc == 1 and "rilancia prepara" in out and "MISURA" not in out, out)

# Una correzione giudicata sbagliata e poi annullata nel registro resta nella misura
def annulla(lavoro, quali, righe=RIGHE):
    nuove = [dict(r) for r in righe]
    for r in nuove:
        if r["id"] in quali:
            r.update(esito="", chi="", commento="annullato: la persona l'ha trovata sbagliata")
    documento(lavoro, righe=nuove)


with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    rispondi(lavoro, pdf, voci[0], "sbagliata", "manca la barra")
    rispondi(lavoro, pdf, voci[1], "giusta")
    annulla(lavoro, {"P1"})
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    rc, out = lancia(lavoro, "esito", pdf)
    scritto = (lavoro / "esito-revisione-doc.md").read_text(encoding="utf-8")
    esito("una correzione giudicata sbagliata e poi annullata nel registro resta una sbagliata nella misura",
          rc == 0 and "2 correzioni costruite riviste: 1 giuste, 1 sbagliate; 1 delle risposte sono a correzioni che il "
          "registro non porta piu'" in out and "`P1`: sbagliata: manca la barra" in scritto, out + scritto)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t, righe=RIGHE[:1] + RIGHE[2:])
    rispondi(lavoro, pdf, voci[0], "sbagliata", "manca la barra")
    annulla(lavoro, {"P1"}, righe=RIGHE[:1] + RIGHE[2:])
    rc0, out0 = lancia(lavoro, "esito", pdf)
    rc1, out1 = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    rc, out = lancia(lavoro, "esito", pdf)
    esito("annullata la sola correzione costruita, prepara riscrive l'elenco vuoto ed esito da' la misura: nessun giro a vuoto",
          rc0 == 1 and "rilancia prepara" in out0 and rc1 == 0 and "0 correzioni costruite" in out1 and rc == 0
          and "1 correzioni costruite riviste: 0 giuste, 1 sbagliate; 1 delle risposte" in out
          and da_chiedere(lavoro, pdf) == []
          and "non c'è nessuna correzione costruita" in (lavoro / "revisione-doc.md").read_text(encoding="utf-8"),
          out0 + out1 + out)

# Un registro che non si legge come registro ferma tutto, prima di scrivere
for nome, righe_reg, messaggio in (
    ("i marcatori di un conflitto", [{"id": "<<<<<<< HEAD"}, RIGHE[0], {"id": "======="}, dict(RIGHE[0], dopo="A-B"),
                                     {"id": ">>>>>>> altro"}], "marcatori di un conflitto"),
    ("due righe con lo stesso identificativo", [RIGHE[0], dict(RIGHE[0])], "due righe con l'identificativo P1"),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        pdf, reg, md = documento(lavoro, righe=righe_reg)
        usciti = [lancia(lavoro, c, pdf, *a) for c, a in (
            ("prepara", ["--senza-ritagli"]), ("domande", []), ("esito", []),
            ("rispondi", ["--id", "P1", "--impronta", "00000000", "--esito", "giusta", "--chi", "Ada"]))]
        esito(f"un registro con {nome} ferma i quattro comandi, e niente si scrive",
              all(rc == 1 and messaggio in out for rc, out in usciti) and not list(lavoro.glob("*revisione*"))
              and not list((lavoro / "doc" / "_raw").glob("revisione*")), str(usciti))

with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro)
    testata = ";".join(CAMPI)
    riga_p1 = ";".join('"' + RIGHE[0].get(k, "") + '"' if ";" in RIGHE[0].get(k, "") else RIGHE[0].get(k, "")
                       for k in CAMPI)
    for nome, corpo, messaggio in (
        ("un conflitto che prende l'intestazione", "<<<<<<< HEAD" + A + testata + A + "=======" + A + testata + ";x" + A
         + ">>>>>>> altro" + A + riga_p1 + A, "marcatori di un conflitto"),
        ("una riga senza identificativo", testata + A + riga_p1 + A + ";".join("" for _ in CAMPI) + A,
         "una riga senza identificativo"),
    ):
        reg.write_text(corpo, encoding="utf-8-sig", newline=A)
        rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        esito(f"un registro con {nome} ferma prepara, che dice la ragione vera",
              rc == 1 and messaggio in out and "due righe" not in out and not list(lavoro.glob("*revisione*")), out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    f_el = lavoro / "doc" / "_raw" / "revisione-elenco.json"
    buono = json.loads(f_el.read_text(encoding="utf-8"))
    senza_pagina = dict(buono, voci=[{k: x for k, x in v.items() if k != "pagina"} for v in buono["voci"]])
    for guasto in ("{", "{}", "[]", json.dumps({"voci": buono["voci"]}), json.dumps(senza_pagina)):
        f_el.write_text(guasto, encoding="utf-8")
        rc, out = lancia(lavoro, "esito", pdf)
        rc_d, out_d = lancia(lavoro, "domande", pdf)
        rc_p, out_p = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        esito(f"un elenco delle voci guasto («{guasto[:30]}») ferma esito, domande e prepara con un messaggio, non con un "
              f"errore del programma",
              all(r == 1 and "non e' nella forma che prepara scrive" in o and "Traceback" not in o
                  for r, o in ((rc, out), (rc_d, out_d), (rc_p, out_p))) and f_el.read_text(encoding="utf-8") == guasto
              and "la tabella delle risposte non si tocca" in out_p and "insieme alla tabella" not in out_p,
              out + out_d + out_p)
    # tolto il solo elenco guasto, le risposte gia' date alle voci di adesso valgono ancora
    f_el.write_text(json.dumps(buono), encoding="utf-8")
    for v in voci:
        rispondi(lavoro, pdf, v, "giusta")
    f_el.write_text("{", encoding="utf-8")
    f_el.unlink()
    rc_p, out_p = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    rc, out = lancia(lavoro, "esito", pdf)
    esito("tolto il solo elenco guasto, prepara riparte e le risposte date restano nella misura",
          rc_p == 0 and rc == 0 and "2 correzioni costruite riviste: 2 giuste, 0 sbagliate" in out, out_p + out)

# La tabella delle risposte la scrive solo il programma: toccata, ferma tutto
FORMA, COLONNE, MAI = "non e' nella forma che questo", "non ha le colonne che questo programma scrive", "non ha mai mostrato"
for nome, guasta, pezzo in (
    ("una riga scritta due volte", lambda s: s + s.split(A)[1] + A, FORMA),
    ("un esito che il programma non scrive", lambda s: s.replace(";giusta;", ";ok;"), FORMA),
    ("una colonna in piu'", lambda s: s.replace("id;impronta", "id;nota;impronta"), COLONNE),
    ("un campo in piu' in una riga sola", lambda s: s.rstrip(A) + ";x" + A, FORMA),
    ("un campo in meno in una riga", lambda s: s.rstrip(A).rsplit(";", 1)[0] + A, FORMA),
    ("una risposta a una voce mai mostrata", lambda s: s + "PX;deadbeef;sbagliata;;Ada;2026-11-22" + A, MAI),
    ("una colonna in coda, con i dati al loro posto", lambda s: A.join(x + (";nota" if k == 0 else ";x") for k, x in
                                                                    enumerate(s.rstrip(A).split(A))) + A, COLONNE),
    ("una «giusta» con un testo", lambda s: s.replace(";giusta;;", ";giusta;pero';"), FORMA),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf, reg, md, voci = pronto(t)
        rispondi(lavoro, pdf, voci[0], "giusta")
        rispondi(lavoro, pdf, voci[1], "giusta")
        f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
        com_era = f_ris.read_text(encoding="utf-8-sig").replace(chr(13), "")
        f_ris.write_text(guasta(com_era), encoding="utf-8-sig", newline=A)
        rc, out = lancia(lavoro, "esito", pdf)
        esito(f"la tabella delle risposte con {nome} ferma esito con la ragione del suo caso, e non dichiara la misura",
              f_ris.read_text(encoding="utf-8-sig") != com_era and rc == 1 and "tabella delle risposte" in out
              and pezzo in out and "riviste" not in out, out)

# Una sezione di un libro ha i suoi file
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, nome="02-due")
    rc, out = lancia(lavoro, "prepara", pdf, "--nome", "02-due", "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf, "--nome", "02-due") or []
    for v in voci:
        lancia(lavoro, "rispondi", pdf, "--nome", "02-due", "--id", v["id"], "--impronta", v["impronta"], "--esito", "giusta",
               "--chi", "Ada")
    rc2, out2 = lancia(lavoro, "esito", pdf, "--nome", "02-due")
    raw = lavoro / "doc" / "_raw"
    esito("per una sezione i file portano il suo nome, e la misura e' della sezione",
          rc == 0 and rc2 == 0 and "doc / 02-due: 2 correzioni costruite riviste: 2 giuste, 0 sbagliate" in out2
          and (lavoro / "revisione-doc-02-due.md").exists() and (lavoro / "esito-revisione-doc-02-due.md").exists()
          and (raw / "revisione-elenco-02-due.json").exists() and (raw / "revisione-risposte-02-due.csv").exists(),
          out + out2)

# La riga del .md che si mostra: quella che il registro indica, e mai un'altra che porta lo stesso pezzo
MD_DOPPIO = "see Table A/B below" + A + A + "the ratio AB is high" + A + A + "a value of 1000 m" + A
MD_DENTRO = "at 10 K and 100 K" + A + A + "a 200 m and 2000 m" + A
for nome, md_t, righe_reg, guarda in (
    ("con il campo «riga» si mostra quella riga, anche se il dopo sta in un'altra riga o dentro il prima", MD_DOPPIO,
     [dict(RIGHE[0], riga="3"), dict(RIGHE[1], id="P2", riga="5", prima="1000", dopo="100")],
     lambda t: "> the ratio AB is high" in t and "> the ratio A/B is high" in t and "> a value of 100 m" in t
     and "see Table" not in t and "10000" not in t and t.count("(non è ancora nel .md):") == 2),
    ("un pezzo che sta dentro l'altro e compare anche da solo nella riga: la riga non si mostra", MD_DENTRO,
     [dict(RIGHE[0], riga="1", prima="10", dopo="100"), dict(RIGHE[1], id="P2", riga="3", prima="2000", dopo="200")],
     lambda t: t.count("non si individua con certezza") == 2 and "> at" not in t and "> a 2" not in t),
    ("senza il campo «riga» il pezzo non si cerca nel resto del .md, nemmeno dove sta in una riga sola",
     "ABSTRACT" + A + A + "the ratio A/*B* is high" + A + A + "a value of 1000 m" + A,
     [dict(RIGHE[0], riga=""), dict(RIGHE[1], id="P2", riga="", prima="1000", dopo="100")],
     lambda t: t.count("non si individua con certezza") == 2 and "BSTRACT" not in t and "> " not in t),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        pdf, reg, md = documento(lavoro, righe=righe_reg, md=md_t)
        rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        f = lavoro / "revisione-doc.md"
        testo = f.read_text(encoding="utf-8") if f.exists() else ""
        esito(nome, rc == 0 and guarda(testo), f"uscita {rc}" + A + out + A + testo)

# Il blocco del .md: la formula intera quando «riga» indica il «$$» d'apertura, il paragrafo accanto quando indica
# la riga vuota, e niente quando i blocchi possibili sono due
MD_FORMULE = A.join([
    "testo prima", "", "$$", "E_{S} = NTU_{o} + 1", "TAG{11}", "$$", "", "il valore -T=0 conta", "", "### titolo", "",
    "primo -X=0 qui", "", "secondo -X=0 qui", ""])
for nome, righe_reg, guarda in (
    ("con «riga» sul «$$» d'apertura si mostra la formula intera, prima e dopo, com'e' nel .md",
     [dict(RIGHE[0], riga="3", prima="NTU_{0}", dopo="NTU_{o}")],
     lambda t: A.join(["**Prima della correzione:**", "", "$$", "E_{S} = NTU_{0} + 1", "TAG{11}", "$$"]) in t
     and A.join(["(è già nel .md):", "", "$$", "E_{S} = NTU_{o} + 1", "TAG{11}", "$$"]) in t),
    ("con «riga» sulla riga vuota sotto il paragrafo si mostra il paragrafo che porta il pezzo",
     [dict(RIGHE[0], riga="9", prima="-T=0", dopo="ΔT≠0")],
     lambda t: "> il valore -T=0 conta" in t and "> il valore ΔT≠0 conta" in t and "(non è ancora nel .md):" in t
     and "titolo" not in t),
    ("con «riga» sulla riga vuota fra due paragrafi che portano tutti e due il pezzo, il blocco non si mostra",
     [dict(RIGHE[0], riga="13", prima="-X=0", dopo="ΔX≠0")],
     lambda t: "non si individua con certezza" in t and "> " not in t),
    ("con «riga» su una riga non vuota non si guarda il blocco accanto, anche se porta il pezzo",
     [dict(RIGHE[0], riga="10", prima="-T=0", dopo="ΔT≠0")],
     lambda t: "non si individua con certezza" in t and "> " not in t),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        pdf, reg, md = documento(lavoro, righe=righe_reg, md=MD_FORMULE)
        rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        f = lavoro / "revisione-doc.md"
        testo = f.read_text(encoding="utf-8") if f.exists() else ""
        esito(nome, rc == 0 and guarda(testo), f"uscita {rc}" + A + out + A + testo)

# Il commento che distingue una correzione costruita lo scrive giudici.py, fra le proposte: quella che applica
# propone deve essere riconosciuta come voce, e quella che applica chiude da se' - il testo alla lettera nelle tre
# letture, o la scelta fra il .md e la proposta - no
FINTO = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import revisione
"""
GUIDA_LEGGIBILE = FINTO + r"""
casi = json.loads(sys.argv[2])
print(json.dumps([[revisione.leggibile(x) for x in casi["pezzi"]],
                  [[revisione.allarga(b, x)[0], revisione.leggibile(*revisione.allarga(b, x))] for b, x in casi["nel_blocco"]]]))
"""
B = chr(92)
PEZZI = [
    ("r_{0}", "r[pedice 0]"), ("r_o", "r[pedice o]"), (B + "eta_C$", "η[pedice C]"),
    ("R_{e}^{" + B + "prime}=0.4" + B + ";" + B + "mathrm{" + B + "Omega /m}$", "R[pedice e][apice ′]=0.4Ω /m"),
    ("{" + B + "mathrm{NTU}_{o}}{1 + " + B + "mathrm{NTU}_{o}}", "NTU[pedice o]1 + NTU[pedice o]"),
    ("T_{s,1}^{4}", "T[pedice s,1][apice 4]"), ("x^{a_{1}}", "x[apice a[pedice 1]]"),
    ("{" + B + "mathrm{mc}}_{" + B + "mathrm{P,a}}},", "mc[pedice P,a],"),
    # l'argomento del pedice e' un comando con il suo argomento: il contenuto non si perde
    ("R_" + B + "mathrm{e}", "R[pedice e]"), ("T_" + B + "text{max}", "T[pedice max]"), ("x_" + B + "rm s", "x[pedice s]"),
    ("T_" + B + "infty", "T[pedice ∞]"),
    # una frazione accanto a una cifra va fra parentesi, anche con uno spazio di LaTeX in mezzo: «31/2» direbbe un altro numero
    ("3" + B + "," + B + "frac{1}{2}", "3(1/2)"), (B + "frac{1}{2}" + B + ";3", "(1/2)3"), ("3" + B + "frac{1}{2}", "3(1/2)"),
    # un segno sopra la lettera si dice, e una correzione d'accento si vede
    (B + "dot{m}_{a}", "m[punto sopra][pedice a]"), ("m_{a}", "m[pedice a]"), (B + "bar{x}", "x[barra sopra]"),
    # un frammento: cio' che non si chiude resta nel tratto, e il testo fuori dalle formule tiene i suoi spazi
    ("T_{s", "Ts"), (",0}$ and $h_{c}$", ",0 and h[pedice c]"), ("= 100 " + B + "mu$ m", "= 100 μ m"), ("= 100" + B + "mu$ m", "= 100μ m"),
    ("a" + B + "_b", "a_b"),
    ("(m²=m³)", "(m²=m³)"), ("(i.e., -T=0). Fig.", "(i.e., -T=0). Fig."),
    # il punto di un delimitatore che non si disegna non si scrive nemmeno quando uno spazio lo stacca dal comando;
    # staccato da un altro comando, con o senza segno, resta
    (B + "left . x " + B + "right|_{y}", "x |[pedice y]"), (B + "left. x " + B + "right|_{y}", "x |[pedice y]"),
    (B + "Big . x " + B + "Big)", "x )"), ("a " + B + "quad . b", "a  . b"), ("x = " + B + "alpha . y", "x = α . y"),
]
BLOCCO = ("the wall at $T_{" + B + "infty,0}$ and $h_{c}$ gives $" + B + "dot{" + B + "mathrm{m}}_{" + B
          + "mathrm{p,a}}$ and $x_{1}$, $y_{1}$ here")
FORMULA = "$$" + A + B + "varepsilon_{S} = " + B + "frac {" + B + "mathrm{NTU}_{o}}{1 + q} x" + A + "$$"
NEL_BLOCCO = [
    # il pezzo comincia a meta' di un pedice: si allarga fino alla lettera che lo regge
    (BLOCCO, ",0}$ and $h_{c}$", "T_{" + B + "infty,0}$ and $h_{c}$", "T[pedice ∞,0] and h[pedice c]"),
    (BLOCCO, "infty,0", "T_{" + B + "infty,0}", "T[pedice ∞,0]"),
    # cio' che regge il pedice e' un gruppo con il suo comando
    (BLOCCO, "p,a", B + "dot{" + B + "mathrm{m}}_{" + B + "mathrm{p,a}}", "m[punto sopra][pedice p,a]"),
    # il pezzo comincia con il «_»
    (FORMULA, "_{S} = ", B + "varepsilon_{S} = ", "ε[pedice S] ="),
    # fuori da una formula, e fuori da ogni gruppo, il pezzo resta com'e'
    (BLOCCO, "wall", "wall", "wall"), (BLOCCO, "gives", "gives", "gives"),
    # un pezzo che nel blocco sta due volte non si allarga
    (BLOCCO, "_{1}", "_{1}", "[pedice 1]"),
]
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LEGGIBILE, str(QUI),
                    json.dumps({"pezzi": [a for a, _ in PEZZI], "nel_blocco": [[b, x] for b, x, _, _ in NEL_BLOCCO]})],
                   capture_output=True, env=ambiente(QUI))
try:
    letti, allargati = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    letti, allargati = [], []
coda = (r.stdout + r.stderr).decode("utf-8", "replace")[-600:]
for (pezzo, atteso), letto in zip(PEZZI, letti + [None] * len(PEZZI)):
    esito(f"«{pezzo}» si legge «{atteso}»", letto == atteso, f"letto {letto!r}" + A + coda)
for (_, pezzo, largo, atteso), letto in zip(NEL_BLOCCO, allargati + [None] * len(NEL_BLOCCO)):
    esito(f"«{pezzo}» nel suo blocco diventa «{largo}», e si legge «{atteso}»", letto == [largo, atteso],
          f"letto {letto!r}" + A + coda)

# Su quale carattere cade il segno: una pagina finta, con le librerie dei PDF finte anche loro, cosi' le prove
# girano dove pypdfium2 e PIL mancano. Un pedice ha la scatola piccola e il centro piu' in basso delle lettere
# accanto, e deve restare nella loro riga; un pezzo di un solo segno non greco-latino va dove il carattere e' proprio
# quello, non su ogni segno della zona; un pezzo che sta davvero due volte ha il segno su tutte e due
GUIDA_SEGNI = FINTO + r"""
segni = []
class Img:
    size = (1000, 1000)
    def convert(self, *_): return self
    def crop(self, b): return self
    def paste(self, *a): pass
    def save(self, o): pass
    # i pixel della pagina, tutti bianchi: la riga rossa resta dove il programma la mette
    def load(self): return type("Bianco", (), {"__getitem__": lambda s, k: (255, 255, 255)})()
class Disegno:
    def __init__(self, img): pass
    def rectangle(self, c, **k): pass  # la maschera del giallo: il segno da contare e' la riga rossa
    def line(self, c, **k): segni.append([c[0][0] - 4, c[0][1], c[1][0] + 4, c[1][1]])
pil = types.ModuleType("PIL"); disegno = types.ModuleType("PIL.ImageDraw"); disegno.Draw = Disegno; pil.ImageDraw = disegno
pil.Image = types.SimpleNamespace(new=lambda *a, **k: Img()); pil.ImageChops = types.SimpleNamespace(multiply=lambda a, b: a)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = disegno
import verifica
class Pagina:
    def __init__(self, testo, pedici, giu):
        self.ch, self.cy, self.x0, self.x1, self.alt = [], [], [], [], []
        if isinstance(testo, list):  # i caratteri dati uno per uno, come il PDF li da': carattere, centro, sinistra, altezza
            for c, cy, x0, al in testo:
                self.ch.append(c); self.cy.append(cy); self.x0.append(x0); self.x1.append(x0 + 0.006); self.alt.append(al)
            return
        x = 0.1
        for i, c in enumerate(testo):
            w = 0.006 if i in pedici else 0.008
            self.ch.append(c); self.x0.append(x); self.x1.append(x + w); x += w
            self.cy.append(0.5 + (giu if i in pedici else 0)); self.alt.append(0.008 if i in pedici else 0.012)
class Doc:
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: Img()))
out = []
for testo, pedici, giu, prima, dopo in json.loads(sys.argv[2]):
    pg = Pagina(testo, set(pedici), giu)
    verifica.Pagina = lambda doc, p, pg=pg: pg
    segni.clear()
    md = testo if isinstance(testo, str) else "".join(c[0] for c in testo)
    revisione.ritaglia(Doc(), {}, {"pagina": "1", "prima": prima, "dopo": dopo, "md": md, "pdf": ""}, None)
    # un carattere e' segnato se la riga gli sta sotto, in orizzontale e in altezza: appena sotto la sua scatola
    out.append(["".join(pg.ch[k] for k in range(len(pg.ch)) if pg.x0[k] * 1000 >= c[0] + 3 and pg.x1[k] * 1000 <= c[2] - 3
                        and (pg.cy[k] + pg.alt[k] / 2) * 1000 - 2 <= c[3] <= (pg.cy[k] + pg.alt[k] / 2) * 1000 + 15)
                for c in segni])
print(json.dumps(out))
"""
RIGA_PEDICI = "the absorptivity αS may and the irradiation GS = 10 W"
# ε_S = NTU_o / (1 + NTU_o) (1 - 1/7.5 Cr*) ..., con le altezze e le posizioni di una formula vera: il numeratore e il
# resto della riga alta della formula a un'altezza, il denominatore a un'altra, il PDF che li da' uno dopo l'altro
FRAZIONE = ([["ε", 0.2035, 0.0632, 0.0095], ["S", 0.2058, 0.0697, 0.0062], ["=", 0.2067, 0.0748, 0.0156]]
            + [[c, 0.1972, x, 0.0089] for c, x in zip("NTU", (0.0942, 0.1029, 0.1096))] + [["o", 0.1993, 0.1181, 0.0062]]
            + [["1", 0.2098, 0.0861, 0.0089], ["+", 0.2130, 0.0930, 0.0156]]
            + [[c, 0.2098, x, 0.0089] for c, x in zip("NTU", (0.1023, 0.1110, 0.1177))] + [["o", 0.2119, 0.1262, 0.0062]]
            + [["1", 0.2034, 0.1415, 0.0089], ["−", 0.2067, 0.1484, 0.0156], ["1", 0.1972, 0.1734, 0.0089]]
            + [[c, 0.1972, 0.20 + 0.008 * i, 0.0089] for i, c in enumerate("0.26Cr*WmCrm0.28")])
PEDICI_IN_RIGA = [RIGA_PEDICI.index("αS") + 1, RIGA_PEDICI.index("GS") + 1]
SEGNI = [
    ("un pedice piu' in basso delle lettere accanto, «G_s» → «G_S»: il segno sulla S, non sul «=»",
     (RIGA_PEDICI, PEDICI_IN_RIGA, 0.004, "G_s", "G_S"), ["S"]),
    ("un pedice piu' in basso, in LaTeX, «α_s» → «α_S»: il segno sulla S, e non manca",
     (RIGA_PEDICI, PEDICI_IN_RIGA, 0.004, "$" + B + "alpha_{s}$", "$" + B + "alpha_{S}$"), ["S"]),
    ("un pedice alla stessa altezza delle lettere: il segno sulla S",
     (RIGA_PEDICI, PEDICI_IN_RIGA, 0.0, "G_s", "G_S"), ["S"]),
    ("un pezzo di un solo segno, «v» → «ν», con una Ω nella riga: il segno sulla sola ν",
     ("with Rer = Ωr2/ν and the rotation", [], 0.0, "v", "ν"), ["ν"]),
    ("un pezzo di un solo segno che sta davvero due volte: il segno su tutte e due",
     ("the ν here and the ν there", [], 0.0, "v", "ν"), ["ν", "ν"]),
    ("una frazione in una formula con una riga alta lunga: il segno sotto i due pedici, anche se per righe il numeratore "
     "si allontana dal denominatore", (FRAZIONE, [], 0.0, "{" + B + "mathrm{NTU}_{0}}{1 + " + B + "mathrm{NTU}_{0}}",
                                       "{" + B + "mathrm{NTU}_{o}}{1 + " + B + "mathrm{NTU}_{o}}"), ["o", "o"]),
]
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEGNI, str(QUI), json.dumps([c for _, c, _ in SEGNI])],
                   capture_output=True, env=ambiente(QUI))
try:
    segnati = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    segnati = []
coda = (r.stdout + r.stderr).decode("utf-8", "replace")[-600:]
for (nome, _, atteso), letto in zip(SEGNI, segnati + [None] * len(SEGNI)):
    esito(nome, letto is not None and sorted(letto) == sorted(atteso), f"segni su {letto!r}" + A + coda)

# Il segno del controllo sceglie il posto del punto, non la prima volta che il tratto somiglia: un titolo «Conflicts of
# interest», scritto senza la legatura, sta sopra «There are no conﬂicts to declare», e somiglia a «conflicts» piu' del
# punto, che porta la legatura. Con la scatola del punto il segno va sulla sua riga; senza, lo dice il testo che il .md ha
# attorno al pezzo; se nemmeno il .md lo dice, il segno non sceglie: nessuna riga rossa, e ritaglia rende «piu' posti».
# Senza un_posto - la revisione - resta il segno di prima, sul posto che somiglia di piu'
GUIDA_POSTO = GUIDA_SEGNI.split("out = []")[0] + r"""
TITOLO, FRASE = "Conflicts of interest", "There are no con" + chr(0xFB02) + "icts to declare"
caratteri = [[c, 0.30, 0.1 + 0.008 * i, 0.012] for i, c in enumerate(TITOLO)]
caratteri += [[c, 0.33, 0.1 + 0.008 * i, 0.012] for i, c in enumerate(FRASE)]
pg = Pagina(caratteri, set(), 0.0)
verifica.Pagina = lambda doc, p: pg
MD = "Conflicts of interest" + chr(10) * 2 + "There are no con icts to declare"
casi = [("revisione", MD, None, False), ("scatola", MD, (0.05, 0.32, 0.9, 0.34), True), ("contesto", MD, None, True),
        ("senza contesto", "con icts", None, True)]
out = {}
for nome, md, scatola, un_posto in casi:
    segni.clear()
    come = revisione.ritaglia(Doc(), {}, {"pagina": "1", "prima": "con icts", "dopo": "conflicts", "md": md,
                                          "pdf": TITOLO + " " + FRASE}, None, scatola=scatola, un_posto=un_posto)
    # la riga del PDF sotto cui sta ogni riga rossa: il titolo ha il centro a 300 pixel, la frase a 330
    out[nome] = [come, ["titolo" if c[1] < 322 else "frase" for c in segni]]
print(json.dumps(out))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_POSTO, str(QUI)], capture_output=True, env=ambiente(QUI))
try:
    posto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    posto = {}
esito("il segno del controllo va sulla riga del punto, con la sua scatola o con il testo che il .md ha attorno, non sul "
      "titolo sopra che porta la stessa parola senza la legatura; se nemmeno il .md lo dice, nessuna riga rossa e "
      "«piu' posti»; la revisione, senza un_posto, segna come prima il posto che somiglia di piu'",
      posto.get("scatola") == ["sul punto", ["frase"]] and posto.get("contesto") == ["sul punto", ["frase"]]
      and posto.get("senza contesto") == ["piu' posti", []] and posto.get("revisione", [0, []])[0] == "sul punto"
      and set(posto["revisione"][1]) == {"titolo"},
      str(posto) + A + (r.stdout + r.stderr).decode("utf-8", "replace")[-600:])

# Voci con le misure dei caratteri di una pagina di PDF: la virgola del
# PDF che la lettura non porta, lo stesso pezzo piu' volte nella zona, un apice sopra un pedice, il trattino a capo
# che la correzione toglie. Per ciascuna, la riga sta sotto il solo carattere atteso: quale, lo dice la linea di base
GUIDA_SETTE = FINTO + "import types" + chr(10) + r"""
segni = []
class Img:
    size = (1000, 1000)
    def convert(self, *_): return self
    def crop(self, b): return self
    def paste(self, *a): pass
    def save(self, o): pass
    # i pixel della pagina, tutti bianchi: la riga rossa resta dove il programma la mette
    def load(self): return type("Bianco", (), {"__getitem__": lambda s, k: (255, 255, 255)})()
class Draw:
    def __init__(self, img): pass
    def rectangle(self, c, **k): pass  # la maschera del giallo
    def line(self, c, **k): segni.append(c)
pil = types.ModuleType("PIL"); idr = types.ModuleType("PIL.ImageDraw"); idr.Draw = Draw; pil.ImageDraw = idr
pil.Image = types.SimpleNamespace(new=lambda *a, **k: Img()); pil.ImageChops = types.SimpleNamespace(multiply=lambda a, b: a)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = idr
import verifica
B = chr(92)
def riga(testo, cy, base, x, w=0.008, alt=0.014, taglia=9.0):
    out = []
    for c in testo:
        if c != " ":
            out.append([c, cy, x, x + w, alt, base, taglia])
        x += w
    return out
def ch(c, cy, x0, x1, alt, base, taglia): return [[c, cy, x0, x1, alt, base, taglia]]
class Pag:
    def __init__(self, cc, h):
        self.ch, self.cy, self.x0, self.x1, self.alt, self.base, self.taglia = (list(z) for z in zip(*cc))
        self.h = h
class Doc:
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: Img()), get_bbox=lambda: (0, 0, 600, 842))
CASI = {}
# 06 R.6 / 07 R.10: la virgola dopo K
c = riga("may be approximated as k = 0.023 W/m", 0.7117, 245.0, 0.2036) + ch("⋅", .7117, .4850, .4900, .0140, 244.66, 12) \
  + ch("K", .7117, .4952, .5065, .0140, 245.0, 9) + ch(",", .7117, .5065, .5104, .0140, 245.0, 9) \
  + ch("ν", .7265, .1594, .1720, .0163, 234.22, 9.22) + ch("=", .7268, .1748, .1834, .0163, 234.0, 9) + riga("12.5 × 10", .7270, 234.0, .1883)
CASI["06 R.6"] = (c, 842, B + "mathrm{K}$ $v =", B + "mathrm{K}$ $" + B + "nu  =",
                  "thrm{~W} / " + B + "mathrm{m} " + B + "cdot " + B + "mathrm{K}$ $v = 12.5" + B + "times 10^{-6}", "ν")
# 07 R.9: due 0.2m
c = riga("are attached to one surface of a square", .6431, 294.39, .10) + ch("(", .6431, .4094, .4146, .014, 294.39, 9) \
  + riga("0.2", .6431, 294.39, .4146) + ch("m", .6431, .4387, .4509, .014, 294.39, 9) + ch("×", .6429, .4556, .4642, .0163, 294.39, 9) \
  + riga("0.2", .6431, 294.39, .4690) + ch("m", .6431, .4932, .5053, .014, 294.39, 9) + ch(")", .6431, .5052, .5104, .014, 294.39, 9) \
  + riga("copper plate, and all", .6584, 283.39, .10)
CASI["07 R.9"] = (c, 842, "0.2" + B + "mathrm{n}$", "0.2" + B + "mathrm{m}$",
                  "are attached to one surface of a square $(0.2" + B + "mathrm{m}" + B + "times 0.2" + B + "mathrm{n}$ ) copper pl", "m@0.4932")
# 10 R.4: q″ con la o sotto
c = riga("function of heat flux for", .1521, 647.91, .30) + riga("0.20 ≤", .1675, 636.91, .60) \
  + ch("q", .1675, .6469, .6547, .0138, 636.91, 9) + ch("″", .1672, .6555, .6621, .0163, 636.91, 9) + ch("o", .1715, .6562, .6612, .0088, 635.11, 5.76) \
  + ch("/", .1674, .6623, .6669, .0139, 636.91, 9) + ch("q", .1675, .6669, .6747, .0138, 636.91, 9) + ch("″", .1672, .6755, .6822, .0163, 636.91, 9) \
  + ch("m", .1714, .6762, .6840, .0089, 635.11, 5.76) + ch("a", .1714, .6840, .6885, .0089, 635.11, 5.76) + ch("x", .1714, .6885, .6935, .0089, 635.11, 5.76) \
  + riga("≤ 0.90. If the", .1675, 636.91, .70)
CASI["10 R.4"] = (c, 842, "q_{a}^{" + B + "prime", "q_{o}^{" + B + "prime",
                  " bottom) as a function of heat flux for $0.20" + B + "leq q_{a}^{" + B + "prime " + B + "prime} / q_{" + B + "max}^{" + B + "prime " + B + "pr", "o")
# 12 R.3: il trattino a capo
c = riga("plate. Is the plate diffuse-gray", .2721, 561.53, .10) + ch("(", .2721, .3754, .3806, .0139, 561.53, 9) + ch("ε", .2719, .3792, .3905, .0163, 561.53, 9.22) \
  + ch("=", .2719, .3954, .4040, .0163, 561.53, 9) + ch("α", .2719, .4090, .4233, .0163, 561.53, 9.22) + ch(")", .2721, .4214, .4266, .0139, 561.53, 9) \
  + riga("for the", .2721, 561.53, .43) + riga("pre", .2721, 561.53, .4853) + ch(chr(2), .2721, .5052, .5104, .0139, 561.53, 9) \
  + riga("scribed conditions?", .2874, 550.53, .1684)
CASI["12 R.3"] = (c, 842, B + "alpha)$ for the pre-scribed", B + "alpha)$ for the prescribed",
                  "of the plate. Is the plate diffuse-gray $(" + B + "varepsilon = " + B + "alpha)$ for the pre-scr", chr(2))
# 12 R.8: tre λc
lc = lambda x, cy, base: ch("λ", cy, x, x + .013, .0163, base, 9.22) + ch("c", cy + .0044, x + .0101, x + .0145, .0088, base - 1.8, 5.76)
c = riga("0.98 for", .7561, 212.85, .10) + lc(.1759 - .0, .7561, 212.85)[:1] + ch("<", .7561, .1896, .1981, .0163, 212.85, 9) + lc(.2003, .7561, 212.85) \
  + riga("and", .7561, 212.85, .22) + ch("α", .7559, .2412, .2555, .0163, 213.0, 9.22) + riga("= 0.05 for", .7561, 212.85, .27) \
  + ch("λ", .7561, .3305, .3436, .0163, 212.85, 9.22) + ch("≥", .7561, .3442, .3528, .0163, 212.85, 9) + lc(.3550, .7561, 212.85) \
  + riga("where the cutoff", .7561, 212.85, .38) + riga("wavelength is", .7717, 201.85, .10) + lc(.2106, .7714, 201.85) + ch("=", .7714, .2284, .2370, .0163, 201.85, 9)
CASI["12 R.8"] = (c, 842, B + "lambda_{0}$", B + "lambda_{c}$",
                  "c}$ and $" + B + "alpha_{" + B + "lambda,2} = 0.05$ for $" + B + "lambda " + B + "geq " + B + "lambda_{0}$ where the cutoff", "c@0.3651")
# 14 R.1: tre vA
vA = lambda x, cy, base: ch("v", cy, x, x + .0091, .0168, base, 10.5) + ch("A", cy + .0049, x + .0091, x + .0175, .0104, base - 2.1, 6.72)
c = riga("related to the", .2187, 599.49, .10) + riga("species absolute velocity", .2353, 587.49, .19) + vA(.3950, .2353, 587.49) + riga("by", .2353, 587.49, .4171) \
  + ch("n", .2628, .5000, .5101, .0168, 567.49, 10.5) + ch("A", .2678, .5113, .5197, .0104, 565.39, 6.72) + ch("=", .2628, .5287, .5387, .019, 567.49, 10.5) \
  + ch("ρ", .2628, .5428, .5580, .019, 567.49, 10.75) + vA(.5629, .2628, 567.49) + riga("(14.15)", .2631, 567.49, .60) \
  + riga("A value of", .2909, 547.49, .2083) + vA(.2968, .2906, 547.49) + riga("may", .2909, 547.49, .3188)
CASI["14 R.1"] = (c, 842, "$" + B + "mathbf{V}_{" + B + "mathrm{A}}$", "$" + B + "mathbf{v}_{" + B + "mathrm{A}}$",
                  "elated to the species absolute velocity $" + B + "mathbf{V}_{" + B + "mathrm{A}}$ by", "v@0.3950")
esiti = {}
for nome, (cc, h, prima, dopo, md, atteso) in CASI.items():
    pg = Pag(cc, h)
    verifica.Pagina = lambda doc, p, pg=pg: pg
    segni.clear()
    pdf = "".join(x[0] for x in cc)
    revisione.ritaglia(Doc(), {}, {"pagina": "1", "prima": prima, "dopo": dopo, "md": md, "pdf": pdf}, None)
    su = []
    for (xa, ya), (xb, yb) in segni:
        cand = [k for k in range(len(pg.ch)) if pg.x0[k] * 1000 >= xa - 1 and pg.x1[k] * 1000 <= xb + 1]
        # la riga sta sotto il carattere la cui linea di base, riportata in pixel, le e' piu' vicina sopra
        yb = {k: (1 - pg.base[k] / pg.h) * 1000 for k in cand}
        sotto = [k for k in cand if 0 <= ya - yb[k] <= 4]
        su.append([pg.ch[k] + "@" + f"{pg.x0[k]:.4f}" for k in sotto])
    esiti[nome] = [atteso, su]
print(json.dumps(esiti))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SETTE, str(QUI)], capture_output=True, env=ambiente(QUI))
try:
    sette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    sette = {}
coda = (r.stdout + r.stderr).decode("utf-8", "replace")[-600:]
for nome, (cosa) in (("06 R.6", "la virgola dopo «K» che la lettura non porta"), ("07 R.9", "«0.2 m × 0.2 m», la seconda m"),
                     ("10 R.4", "il pedice o sotto il ″ di q″"), ("12 R.3", "il trattino a capo di «pre-scribed»"),
                     ("12 R.8", "tre λc, quello dopo «≥»"), ("14 R.1", "tre vA, quello di «velocity vA by»")):
    atteso, su = sette.get(nome, [None, None])
    bene = su is not None and len(su) == 1 and any(x.split("@")[0] == atteso.split("@")[0] and
                                                   ("@" not in atteso or x == atteso) for x in su[0])
    esito(f"{nome}, {cosa}: una riga sola, sotto il carattere che cambia", bene, f"righe {su!r}" + A + coda)

# La forma che si legge arriva nel file e in domande, con il posto della voce nel documento
GUIDA_COMANDO = FINTO + r"""
sys.argv = ["revisione.py"] + sys.argv[2:]
sys.stdout.reconfigure(encoding="utf-8")
sys.exit(revisione.main())
"""
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    righe_reg = [
        dict(RIGHE[0], riga="3", prima=",0}$ and $h_{c}$", dopo=",o}$ and $h_{o}$"),
        dict(RIGHE[1], riga="5", prima="m_{a}", dopo=B + "dot{m}_{a}"),
        dict(RIGHE[0], id="P6", riga="", prima="NTU_{0}", dopo="NTU_{o}"),
    ]
    pdf, reg, md = documento(lavoro, righe=righe_reg, md=A.join([
        "prima riga", "", "the wall at $T_{" + B + "infty,o}$ and $h_{o}$ here", "", "the flow $m_{a}$ rises", ""]))

    def comando(*argomenti):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_COMANDO, str(QUI), *argomenti], capture_output=True,
                           env=ambiente(lavoro))
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    rc, out = comando("prepara", str(pdf), "--senza-ritagli")
    testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8") if rc == 0 else ""
    esito("il file dice come si legge il pezzo, e a parte l'espressione intera, fino alla lettera che regge il pedice",
          rc == 0 and "**Come si legge:** «,0 and h[pedice c]» → «,o and h[pedice o]»" in testo
          and "**Nell'espressione intera:** «T[pedice ∞,0] and h[pedice c]» → «T[pedice ∞,o] and h[pedice o]»" in testo
          and testo.count("**Nell'espressione intera:**") == 1
          and "**Come si legge:** «m[pedice a]» → «m[punto sopra][pedice a]»" in testo
          and "**Come si legge:** «NTU[pedice 0]» → «NTU[pedice o]»" in testo, out + testo)
    rc, out = comando("domande", str(pdf))
    try:
        d = json.loads(out)
    except ValueError:
        d = {}
    v = d.get("senza_risposta") or [{}, {}, {}]
    esito("domande porta la forma che si legge, il posto della voce nel documento, e dice che la forma c'e'",
          rc == 0 and d.get("forma_leggibile") is True and [x.get("progressivo") for x in v] == ["1 di 3", "2 di 3", "3 di 3"]
          and (v[0].get("prima_leggibile"), v[0].get("dopo_leggibile")) == (",0 and h[pedice c]", ",o and h[pedice o]")
          and (v[0].get("prima_intera"), v[0].get("dopo_intera")) == ("T[pedice ∞,0] and h[pedice c]",
                                                                     "T[pedice ∞,o] and h[pedice o]")
          and (v[1].get("prima_leggibile"), v[1].get("dopo_leggibile")) == ("m[pedice a]", "m[punto sopra][pedice a]")
          and (v[2].get("prima_leggibile"), v[2].get("dopo_leggibile")) == ("NTU[pedice 0]", "NTU[pedice o]"), out)
    comando("rispondi", str(pdf), "--id", v[0].get("id", ""), "--impronta", v[0].get("impronta", ""), "--esito", "giusta",
            "--chi", "Ada")
    rc, out = comando("domande", str(pdf))
    try:
        dopo_una = [x.get("progressivo") for x in json.loads(out)["senza_risposta"]]
    except (ValueError, KeyError):
        dopo_una = None
    esito("dopo una risposta il posto delle voci che restano non cambia", dopo_una == ["2 di 3", "3 di 3"], out)

# Le voci che si leggono allo stesso modo, prima e dopo, si dicono l'una dell'altra
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    righe_reg = [
        dict(RIGHE[0], id="P1", riga="1", prima=",0}$", dopo=",o}$"),
        dict(RIGHE[0], id="P2", riga="3", prima="infty,0}", dopo="infty,o}"),
        dict(RIGHE[0], id="P3", riga="5", prima=",0}$", dopo=",o}$"),
        dict(RIGHE[0], id="P4", riga="7", prima="AB", dopo="A/B"),
    ]
    pdf, reg, md = documento(lavoro, righe=righe_reg, md=A.join([
        "the wall at $T_{" + B + "infty,o}$ here", "", "again $T_{" + B + "infty,o}$ there", "",
        "but $q_{s,o}$ is another symbol", "", "the ratio A/B is high", ""]))

    def comando_u(*argomenti):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_COMANDO, str(QUI), *argomenti], capture_output=True,
                           env=ambiente(lavoro))
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    comando_u("prepara", str(pdf), "--senza-ritagli")
    rc, out = comando_u("domande", str(pdf))
    try:
        v = json.loads(out)["senza_risposta"]
    except (ValueError, KeyError):
        v = [{}, {}, {}, {}]
    esito("due voci sullo stesso simbolo si dicono uguali anche se il registro ne porta due frammenti diversi, "
          "e una voce su un altro simbolo no, anche se il frammento e' lo stesso",
          rc == 0 and [x.get("uguali") for x in v] == [["R.2"], ["R.1"], [], []]
          and v[0].get("dopo_intera") == "T[pedice ∞,o]" and v[2].get("dopo_intera") == "q[pedice s,o]"
          and v[0].get("dopo_leggibile") == ",o" and v[2].get("dopo_leggibile") == ",o", out)
    comando_u("rispondi", str(pdf), "--id", "P1", "--impronta", v[0].get("impronta", ""), "--esito", "giusta", "--chi", "Ada")
    rc, out = comando_u("domande", str(pdf))
    try:
        dopo = [(x["voce"], x["uguali"]) for x in json.loads(out)["senza_risposta"]]
    except (ValueError, KeyError):
        dopo = None
    esito("una voce che ha gia' la risposta non sta piu' fra le uguali: la risposta si registra voce per voce",
          dopo == [("R.2", []), ("R.3", []), ("R.4", [])], out)
    # un Python senza le librerie dei PDF, anche dove ci sono: li' verifica.py non si carica
    r = subprocess.run([sys.executable, "-I", "-B", "-c", "import runpy, sys\nsys.modules['pypdfium2'] = None\nsys.path.insert(0, sys.argv[1])\nsys.argv = ['revisione.py', *sys.argv[2:]]\n"
                        "runpy.run_module('revisione', run_name='__main__')", str(QUI), "domande", str(pdf)], capture_output=True, env=ambiente(lavoro))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        senza = json.loads(out)
    except ValueError:
        senza = {}
    esito("dove verifica.py non si carica domande lo dice, e i campi portano cio' che prepara ha scritto nell'elenco",
          r.returncode == 0 and senza.get("forma_leggibile") is False and senza["senza_risposta"][0]["dopo_intera"] == "T[pedice ∞,o]", out)

GUIDA = r"""
import argparse, csv, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import giudici, revisione, controllo
from pathlib import Path
giudici.applica(argparse.Namespace(cartella=sys.argv[2], lavoro=sys.argv[3], prova=False))
for nome in ("composta", "alla lettera", "scelta"):
    with open(sys.argv[3] + "/" + nome + "/_raw/registro.csv", encoding="utf-8-sig", newline="") as h:
        reg = list(csv.DictReader(h, delimiter=";"))
    d = controllo.Doc(Path(sys.argv[3]) / nome / "testo.pdf", None)
    voci = revisione.voci_del_registro(reg, revisione.proposte(d))
    print(nome, "esito=" + reg[0]["esito"], "voci=" + ",".join(v["tipo"] + ":" + v["dopo"] for v in voci))
"""
FRASE, LETTA = "the ratio AB is high", "the ratio A/B is high"
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    cart_giro, lavoro = T / "giro", T / "lavoro"
    (cart_giro / "_segreto").mkdir(parents=True)
    (cart_giro / "letture").mkdir()
    SPAZI, SPAZI_LETTA = "the temperature T 300 K was", "the temperature T = 300 K was"
    casi = [
        ("composta", "R0001", SPAZI, SPAZI_LETTA, {"forma": "md", "candidati": {"md": SPAZI}}, {}),
        ("alla lettera", "R0002", FRASE, LETTA, {"forma": "md", "candidati": {"md": FRASE}}, {}),
        ("scelta", "R0003", "the valve was c1osed quickly", "the valve was closed quickly",
         {"forma": "scelta", "candidati": {"md": "the valve was c1osed quickly", "prima": "c1osed", "dopo": "closed"},
          "contesto": ["was ", " quickly"]}, {"prima": "c1osed", "dopo": "closed"}),
    ]
    elementi = []
    for cart, rid, md_t, letta, forma, riga in casi:
        it = {"vero": True, "documento": cart, "punto": "P1", "lotto": 1, "rid": rid, "domanda": "trascrivi",
              "letture": [{"testo": letta}] * 3, "nota": "", "pdf": letta, "c": letta}
        it.update(forma)
        elementi.append(it)
        raw = lavoro / cart / "_raw"
        raw.mkdir(parents=True)
        with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
            w.writeheader()
            w.writerow(dict({"id": "P1", "pagina": "1", "md": md_t}, **riga))
        (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "nota": "", "blocco_md": 0, "pdf": letta,
                                                                  "c": letta}]}), encoding="utf-8")
        (lavoro / cart / "testo.md").write_text(md_t + A, encoding="utf-8")
    (cart_giro / "_segreto" / "esito.json").write_text(json.dumps(elementi), encoding="utf-8")
    for g in (1, 2, 3):
        (cart_giro / "letture" / f"lotto-1-giudice-{g}.txt").write_text(
            "".join(f"=== {it['rid']}" + A + f"testo: {it['letture'][0]['testo']}" + A for it in elementi), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), str(cart_giro), str(lavoro)],
                       capture_output=True, env=ambiente(lavoro))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("la correzione che giudici.py applica compone e non sta alla lettera nelle letture resta aperta nel registro "
          "e revisione.py la trova fra le proposte; quella alla lettera e la proposta scelta dai giudici si chiudono, "
          "e non sono voci da rivedere",
          r.returncode == 0 and "composta esito= voci=proposta:T=" in out.splitlines()
          and "alla lettera esito=correggi voci=" in out.splitlines()
          and "scelta esito=correggi voci=" in out.splitlines(), f"uscita {r.returncode}" + A + out)

# Le proposte: la correzione che giudici.py compone e non scrive nel registro. Si mostra come proposta; una «giusta»
# della persona la scrive nel registro a suo nome, e due «giusta» valgono per le voci uguali, se nessuna e' «sbagliata»
CAMPI_P = ["id", "prima", "dopo", "commento", "quando"]
COMPOSTA = "il .md e' diverso dalla lettura dei 3 giudici; la correzione e' composta dalle letture, e il testo del PDF conferma"
MD_P = A.join(["the speed $v = 3$ here", "", "then $v = 3$ again", "", "and $v = 3$ once more", "", "at T 300 K"]) + A
MD_TESTO = A.join(["the ratio AB is high", "", "and AB again", "", "then AB once more", "", "at T 300 K"]) + A
NI = ("$v = 3$", r"$\nu = 3$")
APERTE = [{"id": f"Q{n}", "pagina": "2", "riga": str(r), "md": m, "prima": "", "dopo": "", "esito": "", "chi": "",
           "quando": "", "commento": ""}
          for n, (r, m) in enumerate([(1, "the speed $v = 3$ here"), (3, "then $v = 3$ again"),
                                      (5, "and $v = 3$ once more"), (7, "at T 300 K")], 1)]


def con_proposte(t, proposte, righe=APERTE, md=None):
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=[dict(r) for r in righe], md=md or MD_P)
    with open(reg.parent / "proposte-giudici.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI_P, delimiter=";")
        w.writeheader()
        w.writerows({"id": i, "prima": a, "dopo": b, "commento": COMPOSTA, "quando": "2026-01-01"} for i, a, b in proposte)
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    return lavoro, pdf, reg, rc, out


def riga_reg(reg, rid):
    with open(reg, encoding="utf-8-sig", newline="") as h:
        return next(r for r in csv.DictReader(h, delimiter=";") if r["id"] == rid)


UGUALI = [("Q1", *NI), ("Q2", *NI), ("Q3", *NI), ("Q4", "T 300", "T = 300")]
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8") if rc == 0 else ""
    voci = da_chiedere(lavoro, pdf) or []
    esito("una proposta su un punto aperto e' una voce, segnata come proposta non ancora nel .md",
          rc == 0 and [(v["id"], v["tipo"]) for v in voci] == [("Q1", "proposta"), ("Q2", "proposta"), ("Q3", "proposta"),
                                                                ("Q4", "proposta")]
          and testo.count("proposta, non ancora nel .md") == 4 and "Perché il programma la propone" in testo, out)
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[3], "sbagliata", "manca l'uguale ma non cosi'")
    esito("una «sbagliata» su una proposta non scrive nel registro, e il punto resta aperto",
          rc == 0 and reg.read_bytes() == prima_reg, out)
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None, "Ada")
    r1 = riga_reg(reg, "Q1")
    esito("una «giusta» su una proposta la scrive nel registro a nome della persona, e lo dice",
          rc == 0 and (r1["prima"], r1["dopo"], r1["esito"], r1["chi"]) == (*NI, "correggi", "Ada")
          and r1["commento"] == "correzione composta dalle letture dei giudici, approvata dalla persona"
          and "scritta nel registro a nome della persona" in out and riga_reg(reg, "Q2")["esito"] == "", out)
    resta = da_chiedere(lavoro, pdf)
    esito("dopo la «giusta» la voce resta nell'elenco con la sua risposta: domande non chiede di rilanciare prepara",
          resta is not None and [v["id"] for v in resta] == ["Q2", "Q3"], str(resta))
    rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "ci ho ripensato", "Ada", "--sostituisci")
    esito("una «giusta» gia' scritta nel registro non si sostituisce: si annulla con il comando annulla",
          rc == 1 and 'si annulla la chiusura con revisione.py annulla <pdf> --id Q1 --chi "Nome"' in out and riga_reg(reg, "Q1")["esito"] == "correggi", out)
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None, "Ada")
    r3 = riga_reg(reg, "Q3")
    esito("due «giusta» su tre voci uguali valgono anche per la terza, che entra nel registro per analogia",
          rc == 0 and "per analogia anche R.3" in out and r3["esito"] == "correggi"
          and r3["chi"] == "Ada (per analogia con R.1, R.2)" and r3["dopo"] == NI[1], out)
    rc, out = lancia(lavoro, "esito", pdf)
    esito("esito conta le proposte giudicate, comprese quelle per analogia",
          rc == 0 and "4 correzioni costruite riviste: 3 giuste, 1 sbagliate" in out, out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    voci = da_chiedere(lavoro, pdf) or []
    rispondi(lavoro, pdf, voci[0], "sbagliata", "lo spazio e' fuori posto")
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None)
    esito("con una «sbagliata» nel gruppo delle voci uguali l'analogia non vale: la terza resta alla persona",
          rc == 0 and "analogia" not in out and riga_reg(reg, "Q3")["esito"] == "" and riga_reg(reg, "Q2")["esito"] == "correggi",
          out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    voci = da_chiedere(lavoro, pdf) or []
    righe = [dict(r) for r in APERTE]
    righe[0].update(esito="ok", chi="Bea", commento="visto a mano")
    with open(reg, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None)
    esito("una proposta il cui punto e' stato chiuso da altri dopo prepara non si scrive: niente nel registro ne' fra "
          "le risposte, e il programma chiede di rilanciare prepara", rc == 1 and "rilancia prepara" in out
          and reg.read_bytes() == prima_reg
          and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists(), out)

with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=[dict(r) for r in APERTE], md=MD_P)
    (reg.parent / "proposte-giudici.csv").write_text("id;prima;dopo" + A + "Q1;AB;A/B" + A, encoding="utf-8")
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    esito("un file delle proposte con altre colonne ferma prepara, senza scrivere",
          rc == 1 and "non e' nella forma che giudici.py scrive" in out and not (lavoro / "revisione-doc.md").exists(), out)

with tempfile.TemporaryDirectory() as t:
    righe = [dict(r) for r in APERTE]
    righe[1].update(commento="annullato: lo guardo io")
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI, righe=righe)
    voci = da_chiedere(lavoro, pdf) or []
    esito("una proposta su una riga che la persona ha commentato non e' una voce",
          rc == 0 and [v["id"] for v in voci] == ["Q1", "Q3", "Q4"], out)

# Le voci uguali in tutto il libro: due «giusta» in una sezione valgono anche per la stessa correzione in un'altra
# sezione, che prepara ha gia' mostrato; una «sbagliata» in un'altra sezione ferma l'analogia; e una sezione che non
# si legge la tiene dentro la sezione della risposta, e lo dice
def libro(t, proposte_per_sezione):
    lavoro = Path(t)
    out = {}
    for nome, righe_p in proposte_per_sezione.items():
        righe = [dict(r, id=i) for r, (i, _, _) in zip(APERTE, righe_p)]
        pdf, reg, md = documento(lavoro, righe=righe, md=MD_P, nome=nome)
        with open(reg.parent / f"proposte-giudici-{nome}.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=CAMPI_P, delimiter=";")
            w.writeheader()
            w.writerows({"id": i, "prima": a, "dopo": b, "commento": COMPOSTA, "quando": "2026-01-01"}
                        for i, a, b in righe_p)
        rc, testo = lancia(lavoro, "prepara", pdf, "--nome", nome, "--senza-ritagli")
        assert rc == 0, testo
        out[nome] = (reg, da_chiedere(lavoro, pdf, "--nome", nome))
    return lavoro, pdf, out


SEZIONI = {"a": [("A1", *NI), ("A2", *NI)], "b": [("B1", *NI), ("B2", "T 300", "T = 300")]}
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, sez = libro(t, SEZIONI)
    (reg_a, voci_a), (reg_b, voci_b) = sez["a"], sez["b"]
    rispondi(lavoro, pdf, voci_a[0], "giusta", None, "Ada", "--nome", "a")
    rc, out = rispondi(lavoro, pdf, voci_a[1], "giusta", None, "Ada", "--nome", "a")
    rb = riga_reg(reg_b, "B1")
    esito("due «giusta» in una sezione valgono per la stessa correzione nell'altra sezione del libro",
          rc == 0 and "per analogia anche b R.1" in out and rb["esito"] == "correggi" and rb["dopo"] == NI[1]
          and rb["chi"] == "Ada (per analogia con R.1, R.2)" and riga_reg(reg_b, "B2")["esito"] == "", out)
    resta_b = da_chiedere(lavoro, pdf, "--nome", "b")
    esito("la risposta per analogia sta fra le risposte dell'altra sezione, che non chiede di rilanciare prepara",
          resta_b is not None and [v["id"] for v in resta_b] == ["B2"], str(resta_b))

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, sez = libro(t, SEZIONI)
    (reg_a, voci_a), (reg_b, voci_b) = sez["a"], sez["b"]
    rispondi(lavoro, pdf, voci_b[0], "sbagliata", "lo spazio non va", "Ada", "--nome", "b")
    rispondi(lavoro, pdf, voci_a[0], "giusta", None, "Ada", "--nome", "a")
    rc, out = rispondi(lavoro, pdf, voci_a[1], "giusta", None, "Ada", "--nome", "a")
    esito("una «sbagliata» in un'altra sezione ferma l'analogia: ogni voce resta alla persona",
          rc == 0 and "analogia" not in out and riga_reg(reg_b, "B1")["esito"] == "", out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, sez = libro(t, {"a": [("A1", *NI), ("A2", *NI), ("A3", *NI)], "b": [("B1", *NI)]})
    (reg_a, voci_a), (reg_b, voci_b) = sez["a"], sez["b"]
    (lavoro / "doc" / "_raw" / "revisione-elenco-b.json").write_text("non e' json", encoding="utf-8")
    rispondi(lavoro, pdf, voci_a[0], "giusta", None, "Ada", "--nome", "a")
    rc, out = rispondi(lavoro, pdf, voci_a[1], "giusta", None, "Ada", "--nome", "a")
    esito("una sezione che non si legge tiene l'analogia dentro la sezione della risposta, e lo dice",
          rc == 0 and "per analogia anche R.3" in out and "le sezioni b non si leggono" in out
          and riga_reg(reg_b, "B1")["esito"] == "" and riga_reg(reg_a, "A3")["esito"] == "correggi", out)

# La rettifica: sul «no» a una proposta la persona da' il testo giusto come si legge, copiando i simboli dalla tabella;
# il programma lo riporta nella forma del .md con la stessa tabella, e lo scrive nel registro a suo nome. Quando non lo
# scrive senza scegliere al posto suo, la rettifica resta nel commento della riga, che rimane aperta. Qui revisione.py
# gira con verifica.py caricato: la libreria dei PDF e' un modulo finto, perche' la rettifica non apre il PDF
CON_VERIFICA = r"""
import sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
sys.argv = ["revisione.py"] + sys.argv[2:]
import revisione
sys.stdout.reconfigure(encoding="utf-8")
sys.exit(revisione.main())
"""


def lancia_v(lavoro, comando, pdf, *altro):
    r = subprocess.run([sys.executable, "-I", "-B", "-c", CON_VERIFICA, str(QUI), comando, str(pdf), *altro],
                       capture_output=True, env=ambiente(lavoro))
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def rettifica(lavoro, pdf, voce, rett, testo=None, chi="Ada", *altro):
    arg = ["--id", voce["id"], "--impronta", voce["impronta"], "--esito", "sbagliata", "--chi", chi,
           "--rettifica", rett, *altro]
    return lancia_v(lavoro, "rispondi", pdf, *arg, *(["--testo", testo] if testo is not None else []))


MD_R = A.join(["the speed $v = 3$ here", "", "the strain $e_0$ there", "", "the ratio AB is high"]) + A
DA_RETTIFICARE = [{"id": f"S{n}", "pagina": "2", "riga": str(r), "md": m, "prima": "", "dopo": "", "esito": "",
                   "chi": "", "quando": "", "commento": ""}
                  for n, (r, m) in enumerate([(1, "the speed $v = 3$ here"), (3, "the strain $e_0$ there"),
                                              (5, "the ratio AB is high")], 1)]
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=[dict(r) for r in DA_RETTIFICARE], md=MD_R)
    with open(reg.parent / "proposte-giudici.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI_P, delimiter=";")
        w.writeheader()
        w.writerows({"id": i, "prima": a, "dopo": b, "commento": COMPOSTA, "quando": "2026-01-01"}
                    for i, a, b in [("S1", "$v = 3$", "$v=3$"), ("S2", "$e_0$", "$e 0$"), ("S3", "AB", "A/B")])
    rc, out = lancia_v(lavoro, "prepara", pdf, "--senza-ritagli")
    f_s = lavoro / "simboli-da-copiare.md"
    tab = f_s.read_text(encoding="utf-8") if f_s.exists() else ""
    testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8") if rc == 0 else ""
    esito("prepara scrive la tabella dei simboli da copiare, in un file solo, e il file di revisione la nomina",
          rc == 0 and "| ν | ni |" in tab and "| Δ | delta maiuscola |" in tab and "| ≤ | leq |" in tab
          and "`m^2`" in tab and "[simboli-da-copiare.md](simboli-da-copiare.md)" in testo, out + A + tab[:300])
    voci = da_chiedere(lavoro, pdf) or []
    rc, out = rettifica(lavoro, pdf, voci[0], "ν = 3")
    r1 = riga_reg(reg, "S1")
    esito("una rettifica con un simbolo della tabella si scrive in LaTeX nel registro, a nome della persona",
          rc == 0 and (r1["prima"], r1["dopo"], r1["esito"], r1["chi"]) == ("$v = 3$", r"$\nu = 3$", "correggi", "Ada")
          and r1["commento"] == "rettifica della persona alla correzione composta dalle letture dei giudici"
          and "la rettifica e' scritta nel registro" in out, out + A + str(r1))
    rc, out = rettifica(lavoro, pdf, voci[1], "ε_0", "e' una epsilon")
    r2 = riga_reg(reg, "S2")
    esito("una rettifica con un simbolo di piu' forme che il .md non usa resta nel commento, e la riga resta aperta",
          rc == 0 and r2["esito"] == "" and r2["commento"].startswith("rettifica della persona, da scrivere nel .md a mano: «ε_0»")
          and "epsilon, varepsilon" in r2["commento"] and "resta nel commento della riga" in out, out + A + str(r2))
    rc, out = lancia_v(lavoro, "rispondi", pdf, "--id", voci[2]["id"], "--impronta", voci[2]["impronta"], "--esito",
                       "giusta", "--chi", "Ada", "--rettifica", "A:B")
    esito("una rettifica non accompagna una «giusta»: niente registrato",
          rc == 1 and "la rettifica accompagna una «sbagliata»" in out and riga_reg(reg, "S3")["esito"] == "", out)
    resta = da_chiedere(lavoro, pdf)
    esito("dopo le rettifiche domande non chiede di rilanciare prepara, e la voce rimasta e' la terza",
          resta is not None and [v["id"] for v in resta] == ["S3"], str(resta))
    rc, out = rettifica(lavoro, pdf, voci[0], "ν = 4", None, "Ada", "--sostituisci")
    esito("una rettifica gia' scritta nel registro non si sostituisce: si annulla con il comando annulla",
          rc == 1 and "si annulla la chiusura con revisione.py annulla <pdf> --id S1" in out and riga_reg(reg, "S1")["dopo"] == r"$\nu = 3$", out)
    # l'errore fra le due scritture: il registro porta la rettifica, la tabella delle risposte no
    f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    tenute = f_ris.read_text(encoding="utf-8-sig")
    f_ris.write_text(A.join(r for r in tenute.split(A) if not r.startswith("S1;")), encoding="utf-8-sig", newline=A)
    con_rett = reg.read_bytes()
    rc, out = lancia_v(lavoro, "rispondi", pdf, "--id", voci[0]["id"], "--impronta", voci[0]["impronta"], "--esito",
                       "sbagliata", "--chi", "Ada", "--testo", "non legge la correzione")
    esito("una «sbagliata» con un altro perche' su una riga chiusa da una rettifica, con la risposta persa fra le due "
          "scritture, si rifiuta e dice di ridare la stessa rettifica, non di annullare la chiusura",
          rc == 1 and "porta gia' una «sbagliata» della persona, con la rettifica scritta nel registro" in out
          and r"o il testo «$\nu = 3$» com'e' nella riga" in out and reg.read_bytes() == con_rett, out)
    rc, out = rettifica(lavoro, pdf, voci[0], r"$\nu = 3$")
    esito("ridata come il messaggio la mostra, nella forma del .md, la rettifica si registra senza riscrivere il registro",
          rc == 0 and reg.read_bytes() == con_rett and "registrata" in out, out)
    f_ris.write_text(tenute, encoding="utf-8-sig", newline="")
    with open(lavoro / "doc" / "_raw" / "revisione-risposte.csv", encoding="utf-8-sig", newline="") as h:
        risp = {r["id"]: r for r in csv.DictReader(h, delimiter=";")}
    esito("fra le risposte la rettifica sta con le parole della persona",
          risp["S1"]["testo"] == "rettifica: «ν = 3»" and risp["S2"]["testo"] == "e' una epsilon — rettifica: «ε_0»",
          str(risp))
    rc, out = lancia_v(lavoro, "esito", pdf)
    esito("esito conta le rettifiche fra le sbagliate", "MISURA NON COMPLETA: mancano 1 risposte su 3" in out, out)

# Le finestre le compone domande: il testo della domanda e delle scelte, la seconda finestra dopo «Sbagliata», e
# gli argomenti con cui rispondi registra ogni risposta. Chi fa le domande copia, e non riscrive
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=[dict(r) for r in DA_RETTIFICARE], md=MD_R)
    with open(reg.parent / "proposte-giudici.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI_P, delimiter=";")
        w.writeheader()
        w.writerows({"id": i, "prima": a, "dopo": b, "commento": COMPOSTA, "quando": "2026-01-01"}
                    for i, a, b in [("S1", "$v = 3$", "$v=3$"), ("S2", "$e_0$", "$E_0$"), ("S3", "AB", "A/B")])
    lancia_v(lavoro, "prepara", pdf, "--senza-ritagli")
    rc, out = lancia_v(lavoro, "domande", pdf)
    try:
        d = json.loads(out)
    except ValueError:
        d = {}
    voci = d.get("senza_risposta") or [{}, {}, {}]
    fin = [{f.get("nome"): f for f in v.get("finestre", [])} for v in voci]
    g1, p1 = fin[0].get("giudizio", {}), fin[0].get("perche", {})
    esito("domande compone per ogni voce le due finestre, con il progressivo in testa, il prima e il dopo come si "
          "leggono su righe loro, e il documento in fondo",
          rc == 0 and "alla lettera" in d.get("come_si_chiede", "") and all(set(f) == {"giudizio", "perche"} for f in fin)
          and g1.get("intestazione") == "Voce 1/3" and g1.get("domanda", "").split(A)[:5] == [
              "Voce 1 di 3.", "Il .md porta:", "«v = 3»", "La correzione proposta lo cambia in:", "«v=3»"]
          and g1["domanda"].split(A)[-1] == f"({d.get('documento')}, pagina 2, {voci[0].get('voce')})"
          and [s.get("etichetta") for s in g1.get("scelte", [])] == [
              "La correzione è giusta", "La correzione è sbagliata", "Non riesco a leggerlo"]
          and [s.get("etichetta") for s in p1.get("scelte", [])] == [
              "Il .md è già giusto", "Sbagliati tutti e due", "Non riesco a leggerlo"]
          and g1["scelte"][0].get("argomenti") == ["--esito", "giusta"] and g1["scelte"][1].get("segue") == "perche"
          and p1["scelte"][0].get("argomenti", [])[-1] == "--md-giusto"
          and "--md-giusto" not in p1["scelte"][1].get("argomenti", [])
          and all(f[n]["scelte"][2] == {"etichetta": "Non riesco a leggerlo",
                                        "descrizione": f[n]["scelte"][2].get("descrizione"),
                                        "ritaglio": ["--id", v.get("id"), "--impronta", v.get("impronta")]}
                  for f, v in zip(fin, voci) for n in f)
          and "ritaglio" in d.get("come_si_chiede", "")
          and g1.get("altro") == {"argomenti": ["--esito", "sbagliata", "--testo", "{ALTRO}"]}
          and p1.get("altro") == {"argomenti": ["--esito", "sbagliata", "--rettifica", "{ALTRO}"]}
          and all(len(f[n].get("intestazione", "")) <= 12 and 2 <= len(f[n].get("scelte", [])) <= 4
                  for f in fin for n in f), out)
    esito("una correzione che cambia solo gli spazi, o solo maiuscole e minuscole, la domanda lo dice",
          "cambiano solo gli spazi" in g1.get("domanda", "")
          and "cambiano solo maiuscole e minuscole" in fin[1].get("giudizio", {}).get("domanda", "")
          and "cambiano solo" not in fin[2].get("giudizio", {}).get("domanda", ""), out)

    def registra(voce, argomenti, scritto=None):
        arg = [scritto if a == "{ALTRO}" else a for a in argomenti]
        return lancia_v(lavoro, "rispondi", pdf, "--id", voce["id"], "--impronta", voce["impronta"], *arg, "--chi", "Ada")
    rc1, out1 = registra(voci[0], p1.get("altro", {}).get("argomenti", []), "ν = 3")
    r1 = riga_reg(reg, "S1")
    rc2, out2 = registra(voci[1], fin[1].get("perche", {}).get("scelte", [{}])[0].get("argomenti", []))
    r2 = riga_reg(reg, "S2")
    rc3, out3 = registra(voci[2], fin[2].get("giudizio", {}).get("scelte", [{}])[0].get("argomenti", []))
    r3 = riga_reg(reg, "S3")
    rc, out = lancia_v(lavoro, "domande", pdf)
    try:
        restano = json.loads(out).get("senza_risposta")
    except ValueError:
        restano = None
    with open(lavoro / "doc" / "_raw" / "revisione-risposte.csv", encoding="utf-8-sig", newline="") as h:
        risp = {r["id"]: r for r in csv.DictReader(h, delimiter=";")}
    esito("gli argomenti che le finestre portano registrano la rettifica, «il .md è già giusto» e la «giusta», e non "
          "resta nessuna voce da chiedere",
          (rc1, rc2, rc3) == (0, 0, 0) and (r1["dopo"], r1["esito"]) == (r"$\nu = 3$", "correggi")
          and (r3["dopo"], r3["esito"], r3["chi"]) == ("A/B", "correggi", "Ada")
          and restano == [], A.join([out1, out2, out3, str(restano)]))
    esito("«il .md è già giusto» conta la correzione fra le sbagliate e chiude il punto nel registro con «ok» a nome "
          "della persona, senza toccare il prima e il dopo della riga",
          rc2 == 0 and risp.get("S2", {}).get("esito") == "sbagliata" and "legge il testo del .md" in risp["S2"]["testo"]
          and (r2["esito"], r2["chi"], r2["prima"], r2["dopo"]) == ("ok", "Ada", "", "")
          and "legge sulla pagina il testo del .md" in r2["commento"] and "chiuso nel registro con «ok»" in out2,
          out2 + A + str(r2) + A + str(risp.get("S2")))
    rc, out = lancia_v(lavoro, "esito", pdf)
    esito("esito conta «il .md è già giusto» fra le sbagliate, e la misura e' completa",
          rc == 0 and "3 correzioni costruite riviste: 1 giuste, 2 sbagliate" in out, out)

# «Il .md è già giusto» chiude il punto; «Sbagliati tutti e due» lo lascia aperto; con una rettifica o una «giusta» non
# si registra; e un «ok» scritto nel registro e non fra le risposte, per un errore fra le due scritture, non blocca
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, [(q, "AB", "A/B") for q in ("Q1", "Q2", "Q3")],
                                             righe=APERTE[:3], md=MD_TESTO)
    voci = da_chiedere(lavoro, pdf) or [{}, {}, {}]
    fin = [{f.get("nome"): f for f in v.get("finestre", [])} for v in voci]
    tutti_e_due = fin[0].get("perche", {}).get("scelte", [{}, {}])[1].get("argomenti", [])
    rc, out = lancia(lavoro, "rispondi", pdf, "--id", "Q1", "--impronta", voci[0].get("impronta", ""), *tutti_e_due,
                     "--chi", "Ada")
    esito("«Sbagliati tutti e due» lascia il punto aperto nel registro",
          rc == 0 and riga_reg(reg, "Q1")["esito"] == "" and riga_reg(reg, "Q1")["commento"] == "", out)
    prima_reg = reg.read_bytes()
    rc_r, out_r = rispondi(lavoro, pdf, voci[1], "sbagliata", "no", "Ada", "--md-giusto", "--rettifica", "A-B")
    rc_g, out_g = rispondi(lavoro, pdf, voci[1], "giusta", None, "Ada", "--md-giusto")
    esito("«il .md è già giusto» con una rettifica, o con una «giusta», non si registra e non scrive nel registro",
          (rc_r, rc_g) == (1, 1) and "Niente registrato" in out_r and "Niente registrato" in out_g
          and reg.read_bytes() == prima_reg, out_r + A + out_g)
    gia_giusto = fin[1].get("perche", {}).get("scelte", [{}])[0].get("argomenti", [])
    rc, out = lancia(lavoro, "rispondi", pdf, "--id", "Q2", "--impronta", voci[1].get("impronta", ""), *gia_giusto,
                     "--chi", "Ada")
    resta = da_chiedere(lavoro, pdf)
    esito("dopo «il .md è già giusto» la voce resta fra quelle mostrate, con la sua risposta: domande non chiede di "
          "rilanciare prepara",
          rc == 0 and riga_reg(reg, "Q2")["esito"] == "ok" and resta is not None and [v["id"] for v in resta] == ["Q3"],
          out + A + str(resta))
    # l'errore fra le due scritture: il registro porta l'«ok», la tabella delle risposte no
    f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    f_ris.write_text(A.join(r for r in f_ris.read_text(encoding="utf-8-sig").split(A) if not r.startswith("Q2;")),
                     encoding="utf-8-sig", newline=A)
    con_ok = reg.read_bytes()
    rc_s, out_s = rispondi(lavoro, pdf, voci[1], "sbagliata", "no")
    rc, out = lancia(lavoro, "rispondi", pdf, "--id", "Q2", "--impronta", voci[1].get("impronta", ""), *gia_giusto,
                     "--chi", "Ada")
    resta = da_chiedere(lavoro, pdf)
    esito("un «ok» scritto nel registro e non fra le risposte si puo' registrare di nuovo, senza riscrivere il "
          "registro; una «sbagliata» senza «il .md è già giusto» su quella riga no, e il programma dice di ridare "
          "quella risposta, non di annullare la chiusura",
          rc_s == 1 and "porta gia' una «sbagliata» della persona, che il .md e' gia' giusto" in out_s
          and "si ridà quella stessa risposta, con --md-giusto" in out_s and rc == 0 and reg.read_bytes() == con_ok
          and resta is not None and [v["id"] for v in resta] == ["Q3"], out_s + A + out)
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None, "Ada", "--sostituisci")
    esito("una risposta «il .md è già giusto» non si sostituisce: la chiusura si annulla con il comando annulla",
          rc == 1 and "si annulla la chiusura con revisione.py annulla <pdf> --id Q2" in out and reg.read_bytes() == con_ok, out)

# «Non riesco a leggerlo»: il comando ritaglio scrive un ritaglio piu' grande e non registra niente. La libreria dei
# PDF e quella delle immagini sono finte: si guarda quale riquadro il programma ritaglia
GUIDA_RITAGLIO = r"""
import json, sys, types
ritagli = []
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
class Img:
    size = (1000, 1000)
    def convert(self, *_): return self
    def crop(self, b):
        ritagli.append(list(b))
        return self
    def paste(self, *a): pass
    def save(self, o):
        with open(o, "wb") as h:
            h.write(b"immagine")
    def load(self): return type("Bianco", (), {"__getitem__": lambda s, k: (255, 255, 255)})()
class Disegno:
    def __init__(self, img): pass
    def rectangle(self, c, **k): pass
    def line(self, c, **k): pass
class Documento:
    def __init__(self, f): pass
    def __len__(self): return 2
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: Img()))
    def close(self): pass
pdfium = Finto("pypdfium2"); pdfium.PdfDocument = Documento
sys.modules["pypdfium2"] = pdfium; sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
pil = types.ModuleType("PIL"); disegno = types.ModuleType("PIL.ImageDraw"); disegno.Draw = Disegno; pil.ImageDraw = disegno
pil.Image = types.SimpleNamespace(new=lambda *a, **k: Img()); pil.ImageChops = types.SimpleNamespace(multiply=lambda a, b: a)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = disegno
sys.path.insert(0, sys.argv[1])
import revisione, verifica
class Pagina:
    def __init__(self, testo):
        self.ch, self.cy, self.x0, self.x1, self.alt = [], [], [], [], []
        x = 0.3
        for c in testo:
            self.ch.append(c); self.x0.append(x); self.x1.append(x + 0.008); x += 0.008
            self.cy.append(0.5); self.alt.append(0.012)
pg = Pagina(sys.argv[5])
verifica.Pagina = lambda doc, p: pg
sys.argv = ["revisione.py", "ritaglio", sys.argv[2], "--id", sys.argv[3], "--impronta", sys.argv[4]]
sys.stdout.reconfigure(encoding="utf-8")
rc = revisione.main()
print(json.dumps({"rc": rc, "ritagli": ritagli}))
"""
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, [(q, "AB", "A/B") for q in ("Q1", "Q2", "Q3")], righe=APERTE[:3], md=MD_TESTO)
    voci = da_chiedere(lavoro, pdf) or [{}, {}, {}]
    prima_reg = reg.read_bytes()

    def ritaglio(voce, impronta, testo_pagina):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RITAGLIO, str(QUI), str(pdf), voce, impronta,
                            testo_pagina], capture_output=True, env=ambiente(lavoro))
        tutto = (r.stdout + r.stderr).decode("utf-8", "replace")
        try:
            return json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1]), tutto
        except (ValueError, IndexError):
            return {}, tutto
    largo = lavoro / "doc" / "_raw" / "revisione-ritagli" / "Q1-largo.png"
    visto, out = ritaglio("Q1", voci[0].get("impronta", ""), "on this page the speed v = 3 here and so on")
    box = (visto.get("ritagli") or [[0, 0, 0, 0]])[-1]
    esito("il comando ritaglio scrive un ritaglio piu' grande della zona del punto: la pagina in tutta la larghezza e "
          "piu' righe sopra e sotto, e ne dice il percorso",
          visto.get("rc") == 0 and len(visto["ritagli"]) == 1 and (box[0], box[2]) == (0, 1000) and box[3] - box[1] > 300
          and largo.exists() and (os.sep + largo.name + ";") in out and "resta senza risposta" in out, out)
    largo.unlink(missing_ok=True)
    visto, out = ritaglio("Q1", voci[0].get("impronta", ""), "qui il testo del punto non si ritrova per niente")
    esito("dove la zona del punto non si trova, il ritaglio piu' grande e' la pagina intera, e il comando lo dice",
          visto.get("rc") == 0 and visto["ritagli"] == [] and largo.exists() and "la pagina intera" in out, out)
    visto, out = ritaglio("Q1", "00000000", "on this page the speed v = 3 here and so on")
    esito("il comando ritaglio non registra niente, e per una voce che prepara non ha mostrato non fa ritagli",
          visto.get("rc") == 1 and "nessun ritaglio" in out and reg.read_bytes() == prima_reg
          and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists()
          and [v["id"] for v in da_chiedere(lavoro, pdf) or []] == ["Q1", "Q2", "Q3"], out)

# L'analogia vale fra voci che sono la stessa correzione sullo stesso simbolo: una formula con una lettera, in un
# blocco che si individua. Lo stesso pezzo in tre frasi di testo, lo stesso numero in tre formule, o un pezzo il cui
# blocco non si individua, sono tre correzioni su tre cose: ognuna resta alla persona
TESTO3 = [("Q1", "AB", "A/B"), ("Q2", "AB", "A/B"), ("Q3", "AB", "A/B")]
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, TESTO3, righe=APERTE[:3], md=MD_TESTO)
    voci = da_chiedere(lavoro, pdf) or []
    esito("lo stesso pezzo in tre frasi di testo non sono voci uguali: domande non le lega",
          rc == 0 and [v["uguali"] for v in voci] == [[], [], []] and [v["simbolo"] for v in voci] == [False] * 3, out)
    rispondi(lavoro, pdf, voci[0], "giusta", None)
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None)
    esito("due «giusta» sullo stesso pezzo in tre frasi di testo non valgono per la terza",
          rc == 0 and "analogia" not in out and riga_reg(reg, "Q3")["esito"] == "", out)

with tempfile.TemporaryDirectory() as t:
    md_n = A.join(["at $10$ K", "", "a pipe of $10$ m", "", "it lasts $10$ s"]) + A
    lavoro, pdf, reg, rc, out = con_proposte(t, [(q, "$10$", "$100$") for q in ("Q1", "Q2", "Q3")], righe=APERTE[:3],
                                             md=md_n)
    voci = da_chiedere(lavoro, pdf) or []
    rispondi(lavoro, pdf, voci[0], "giusta", None)
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None)
    esito("lo stesso numero in tre formule non e' un simbolo: due «giusta» non valgono per la terza",
          rc == 0 and "analogia" not in out and riga_reg(reg, "Q3")["esito"] == "", out)

with tempfile.TemporaryDirectory() as t:
    senza_riga = [dict(r, riga="") for r in APERTE[:3]]
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI[:3], righe=senza_riga)
    voci = da_chiedere(lavoro, pdf) or []
    rispondi(lavoro, pdf, voci[0], "giusta", None)
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None)
    esito("dove il blocco del .md non si individua l'analogia non vale: non si sa di quale simbolo e' il pezzo",
          rc == 0 and "analogia" not in out and riga_reg(reg, "Q3")["esito"] == "", out)

# Il registro fuori forma, la riga gia' scritta, e le proposte che nessuno vede
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    voci = da_chiedere(lavoro, pdf) or []
    reg.write_text(reg.read_text(encoding="utf-8-sig") + "Z1;2;9;x;;;;;;visto a mano; ma il meno manca" + A,
                   encoding="utf-8-sig", newline=A)
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None)
    esito("un registro con una riga di piu' campi dell'intestazione non si riscrive: la «giusta» si ferma e lo dice",
          rc == 1 and "piu' campi dell'intestazione (Z1)" in out and reg.read_bytes() == prima_reg, out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    voci = da_chiedere(lavoro, pdf) or []
    righe = [dict(r) for r in APERTE]
    righe[0].update(prima=NI[0], dopo=NI[1], esito="correggi", chi="Ada", quando="2026-01-02",
                    commento="correzione composta dalle letture dei giudici, approvata dalla persona")
    with open(reg, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    rc_s, out_s = rispondi(lavoro, pdf, voci[0], "sbagliata", "no")
    esito("una «sbagliata» su una riga che il registro porta gia' approvata, senza una risposta di prima, non si registra",
          rc_s == 1 and "gia' chiusa" in out_s and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists(), out_s)
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None)
    resta = da_chiedere(lavoro, pdf)
    esito("una «giusta» scritta nel registro e non fra le risposte, per un errore fra le due scritture, si puo' "
          "registrare: la voce non resta bloccata",
          rc == 0 and resta is not None and [v["id"] for v in resta] == ["Q2", "Q3", "Q4"]
          and riga_reg(reg, "Q1")["quando"] == "2026-01-02", out)
    md_f = lavoro / "doc" / "testo.md"
    md_f.write_text(md_f.read_text(encoding="utf-8").replace(NI[0], NI[1], 1), encoding="utf-8", newline=A)
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8")
    esito("una proposta approvata e gia' nel .md ha un titolo che non smentisce la riga sotto",
          rc == 0 and "### R.1 — pagina 2 — proposta approvata, già nel .md" in testo
          and "### R.2 — pagina 2 — proposta, non ancora nel .md" in testo, testo[:900])

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI[:1] + [("ZZ9", "x", "y"), ("Q2", "$v = 3$", "")])
    esito("una proposta il cui punto non sta nel registro, e una con il dopo vuoto, si dicono: non sono voci",
          rc == 0 and "2 proposte non sono voci" in out and "ZZ9" in out and "Q2" in out, out)

with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=[dict(r) for r in APERTE], md=MD_P)
    reg.write_bytes(reg.read_bytes() + b"Q9;2;9;caff\xe9;;;;;;\n")
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    esito("un registro che non e' in UTF-8 ferma prepara con un messaggio, non con un errore del programma",
          rc == 1 and "non e' in UTF-8" in out and "Traceback" not in out, out)

# La rettifica, caso per caso, chiamando in_latex: che cosa si scrive e che cosa resta a chi scrive a mano. E la
# guardia di scrivi_nel_registro, che la riga chiusa da altri non la tocca anche quando carica non l'ha fermata
GUIDA_RETTIFICA = CON_VERIFICA.split("sys.argv = ")[0] + r"""
import csv, json, verifica, revisione, controllo
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
casi = [("x_{max", "$x_m$"), ("{x", "$x$"), ("x}", "$x$"), ("x_", "$x$"), ("x_max", "$x_m$"), ("10^-8", "$10^{8}$"),
        ("50%", "$50$"), ("a#b", "$ab$"), ("T = −300", "$T = 300$"), ("5 – 6", "$5 - 6$"), ("v = 3", "$v = 3$"),
        ("AB", "AB"), ("5 μm", "5 um"), ("5 °C", "5 C"), ("cost 5$ and 6$", "cost 5 and 6"), ("a | b", "a b"),
        ("Müller", "Muller"), ("m^2", "m2"), ("q″", "$q$"), ("x_{max}", "$x max$"), ("ν = 3", "$v = 3$"),
        ("5 μm", "5 $m$ wide"), ("a~b", "$ab$")]
out = {r + " | " + p: revisione.in_latex(r, p, verifica) for r, p in casi}
out["senza verifica"] = revisione.in_latex("ν", "$v$", None)
out["testo senza verifica"] = revisione.in_latex("closed", "c1osed", None)
out["in tabella"] = sorted(c for c in revisione.simboli(verifica) if c in "−–—’‘‰")
raw = Path(sys.argv[2]) / "doc" / "_raw"
raw.mkdir(parents=True)
campi = ["id", "pagina", "riga", "md", "prima", "dopo", "esito", "chi", "quando", "commento"]
def scrivi(f, intestazione, righe):
    with open(f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=intestazione, delimiter=";")
        w.writeheader()
        w.writerows(righe)
scrivi(raw / "registro.csv", campi, [dict({k: "" for k in campi}, id="Q1", esito="ok", chi="Bea", commento="visto")])
scrivi(raw / "proposte-giudici.csv", revisione.CAMPI_PROPOSTE,
       [{"id": "Q1", "prima": "AB", "dopo": "A/B", "commento": "c", "quando": "2026-01-01"}])
d = controllo.Doc(Path(sys.argv[2]) / "doc" / "articolo.pdf", None)
prima = (raw / "registro.csv").read_bytes()
voce = {"voce": "R.1", "id": "Q1", "prima": "AB", "dopo": "A/B"}
reso = revisione.scrivi_nel_registro(d, [(voce, dict(dopo="A/B", esito="correggi", chi="Ada", quando="x",
                                                      commento=revisione.APPROVATA))])
out["guardia"] = [reso, (raw / "registro.csv").read_bytes() == prima]
print(json.dumps(out, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RETTIFICA, str(QUI), t], capture_output=True,
                       env=ambiente(t))
uscita = r.stdout.decode("utf-8", "replace")
try:
    visto = json.loads(uscita.strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
errore = uscita[-500:] + r.stderr.decode("utf-8", "replace")[-700:]


def reso(rett, prima):
    return (visto.get(rett + " | " + prima) or [None, "manca"])


SCRITTE = {("50%", "$50$"): r"$50\%$", ("a#b", "$ab$"): r"$a\#b$", ("T = −300", "$T = 300$"): "$T = -300$",
           ("5 μm", "5 um"): "5 μm", ("5 °C", "5 C"): "5 °C", ("Müller", "Muller"): "Müller",
           ("x_{max}", "$x max$"): "$x_{max}$", ("ν = 3", "$v = 3$"): r"$\nu = 3$"}
esito("le rettifiche che si scrivono da sole: i simboli della tabella in una formula, il meno e il per cento, e su un "
      "pezzo di testo la rettifica com'e', con i suoi simboli e le lettere accentate",
      all(reso(*k) == [v, ""] for k, v in SCRITTE.items()),
      str({k: reso(*k) for k in SCRITTE}) + errore)
RIFIUTI = {("x_{max", "$x_m$"): "una graffa resta aperta", ("{x", "$x$"): "una graffa si apre solo dopo",
           ("x}", "$x$"): "una graffa si chiude senza essersi aperta", ("x_", "$x$"): "manca cio' che va in apice",
           ("x_max", "$x_m$"): "va un carattere solo", ("10^-8", "$10^{8}$"): "va un carattere solo",
           ("5 – 6", "$5 - 6$"): "non e' nella tabella dei simboli", ("q″", "$q$"): "non e' nella tabella dei simboli",
           ("v = 3", "$v = 3$"): "uguale al pezzo del .md", ("AB", "AB"): "uguale al pezzo del .md",
           ("cost 5$ and 6$", "cost 5 and 6"): "apre una formula", ("a | b", "a b"): "apre una formula",
           ("m^2", "m2"): "chiede un apice o un pedice", ("5 μm", "5 $m$ wide"): "mescola testo e formula",
           ("a~b", "$ab$"): "non vale se stesso"}
esito("le rettifiche che restano a chi scrive a mano, ognuna con il suo perche': graffe e apici che non si capiscono, "
      "un simbolo fuori dalla tabella, una rettifica uguale al pezzo, un segno che in Markdown apre altro, un pezzo "
      "che mescola testo e formula",
      all(reso(*k)[0] is None and v in reso(*k)[1] for k, v in RIFIUTI.items()),
      str({k: reso(*k) for k in RIFIUTI}) + errore)
esito("senza verifica.py la rettifica di una formula resta a chi scrive a mano, e quella di un testo si scrive",
      (visto.get("senza verifica") or [0, ""])[0] is None and "non si carica" in (visto.get("senza verifica") or [0, ""])[1]
      and visto.get("testo senza verifica") == ["closed", ""], str(visto.get("senza verifica")) + errore)
esito("la tabella da copiare non offre i simboli che in una formula hanno solo un comando di testo",
      visto.get("in tabella") == [], str(visto.get("in tabella")) + errore)
esito("scrivi_nel_registro non tocca una riga che un'altra persona ha chiuso, anche chiamata da sola",
      visto.get("guardia") == [None, True], str(visto.get("guardia")) + errore)

# I ritagli, su un PDF vero di una pagina, dove le librerie ci sono
RIGHE_PDF = [(700, "a_t = specific surface area of packing (m2/m3)"), (680, "a_w = wetted surface of packing (m2/m3)"),
             (640, "the efficiency nC of the cycle is high and the ratio A/B is low"),
             (600, "a value of 100 K and a value of 100 K again"), (560, "the first is 10 K and the second 100 K"),
             (520, "a gypsy jumped over the hedge")]


def pdf_di_prova(righe):
    barra = chr(92)
    testo = "BT /F1 12 Tf " + " ".join(
        f"1 0 0 1 72 {y} Tm ({t.replace('(', barra + '(').replace(')', barra + ')')}) Tj" for y, t in righe) + " ET"
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               f"<< /Length {len(testo)} >>" + A + "stream" + A + testo + A + "endstream",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, pos = "%PDF-1.4" + A, []
    for n, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{n} 0 obj" + A + o + A + "endobj" + A
    inizio = len(out)
    out += f"xref" + A + f"0 {len(oggetti) + 1}" + A + "0000000000 65535 f " + A + "".join(f"{x:010d} 00000 n " + A for x in pos)
    out += "trailer" + A + f"<< /Size {len(oggetti) + 1} /Root 1 0 R >>" + A + "startxref" + A + f"{inizio}" + A + "%%EOF" + A
    return out.encode("latin-1")


try:
    import pypdfium2  # noqa: F401
    from PIL import Image
except ImportError:
    print("nota  le prove dei ritagli non girano: a questo Python mancano pypdfium2 o PIL", flush=True)
else:
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        righe_reg = [
            dict(RIGHE[0], id="P1", pagina="1", riga="1", md=RIGHE_PDF[1][1], prima="(m2=m3)", dopo="(m2/m3)"),
            dict(RIGHE[0], id="P2", pagina="1", riga="3", md=RIGHE_PDF[2][1], prima="nc", dopo="nC"),
            dict(RIGHE[0], id="P3", pagina="1", riga="5", md=RIGHE_PDF[3][1], prima="10 K", dopo="100 K"),
            dict(RIGHE[0], id="P4", pagina="7", riga="1", md=RIGHE_PDF[1][1], prima="(m2=m3)", dopo="(m2/m3)"),
            dict(RIGHE[0], id="P5", pagina="1", riga="1", md="un testo che nella pagina non sta", prima="xx", dopo="yy"),
            dict(RIGHE[0], id="P6", pagina="1", riga="7", md=RIGHE_PDF[4][1], prima="10 K", dopo="100 K"),
            # in una formula a parte, con il pezzo due volte nella riga: l'immagine della formula, senza riquadro
            dict(RIGHE[0], id="P7", pagina="1", riga="9", md=RIGHE_PDF[3][1], prima="10 K", dopo="100 K"),
            # in una formula a parte, con il pezzo una volta sola: il riquadro sul pezzo
            dict(RIGHE[0], id="P8", pagina="1", riga="17", md=RIGHE_PDF[2][1], prima="nc", dopo="nC"),
            # la zona c'e', il pezzo no: la zona senza righe rosse
            dict(RIGHE[0], id="P9", pagina="1", riga="3", md=RIGHE_PDF[2][1], prima="qwzq", dopo="zqwq"),
            # il carattere che cambia ha la coda, la y: la riga rossa sta sotto la coda, e non la copre
            dict(RIGHE[0], id="P10", pagina="1", riga="25", md=RIGHE_PDF[5][1], prima="gypsy", dopo="gipsy"),
        ]
        testo_md = A.join([RIGHE_PDF[1][1], "", RIGHE_PDF[2][1], "", RIGHE_PDF[3][1], "", RIGHE_PDF[4][1], "",
                           "$$", "a value of 100 K and a value of 100 K again", "$$", "", "$$", "y = 1", "$$", "",
                           "[(1): image from the original PDF](formulas/p001-eq01.png)", "",
                           "$$", "the efficiency nC", "$$", "", "[image from the original PDF](formulas/p001-eq02.png)", "",
                           RIGHE_PDF[5][1], ""])
        pdf, reg, md = documento(lavoro, righe=righe_reg, md=testo_md)
        pdf.write_bytes(pdf_di_prova(RIGHE_PDF))
        (lavoro / "doc" / "formulas").mkdir()
        for nome_f in ("p001-eq01.png", "p001-eq02.png"):
            Image.new("RGB", (40, 20), (255, 255, 255)).save(lavoro / "doc" / "formulas" / nome_f)
        rc, out = lancia(lavoro, "prepara", pdf)
        larghi = {}
        for f in (lavoro / "doc" / "_raw" / "revisione-ritagli").glob("*.png"):
            im = Image.open(f).convert("RGB")
            px, (larghezza, altezza) = im.tobytes(), im.size
            colonne = {(i // 3) % larghezza for i in range(0, len(px), 3) if px[i:i + 3] == bytes((220, 0, 0))}
            larghi[f.name] = (max(colonne) - min(colonne)) / larghezza if colonne else None
        testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8") if rc == 0 else ""
        rettangoli, righe_rosse, sotto_inchiostro = {}, {}, {}
        for f in (lavoro / "doc" / "_raw" / "revisione-ritagli").glob("*.png"):
            im = Image.open(f).convert("RGB")
            px, (larghezza, altezza) = im.tobytes(), im.size
            colonne = sorted({(i // 3) % larghezza for i in range(0, len(px), 3) if px[i:i + 3] == bytes((220, 0, 0))})
            # i segni: gruppi di colonne rosse separati da un tratto senza rosso
            gruppi = sum(1 for a, b in zip(colonne, colonne[1:]) if b - a > 3) + (1 if colonne else 0)
            rettangoli[f.name] = (gruppi, (max(colonne) - min(colonne)) / larghezza if colonne else 0)
            # quante file di pixel sono rosse: una riga sotto il carattere ne tiene poche, un segno attorno molte
            righe_rosse[f.name] = len({(i // 3) // larghezza for i in range(0, len(px), 3) if px[i:i + 3] == bytes((220, 0, 0))})
            # quanto sta sotto l'inchiostro del carattere che segna: nelle colonne rosse, la fila scura piu' bassa
            # sopra la riga rossa; una riga messa sul bordo della scatola larga cadrebbe verso la riga di testo dopo
            rosse = [(i // 3) // larghezza for i in range(0, len(px), 3) if px[i:i + 3] == bytes((220, 0, 0))]
            if rosse:
                cima = min(rosse)
                scure = [y for y in range(cima) for x in colonne
                         if max(px[3 * (y * larghezza + x):3 * (y * larghezza + x) + 3]) < 120]
                sotto_inchiostro[f.name] = cima - max(scure) if scure else None
        voci_el = {v["id"]: v for v in json.loads((lavoro / "doc" / "_raw" / "revisione-elenco.json").read_text(
            encoding="utf-8"))["voci"]} if rc == 0 else {}
        esito("con i ritagli, ogni voce la cui zona sta nella pagina ha il suo ritaglio, e l'elenco dice se il segno c'e'",
              rc == 0 and "10 correzioni costruite, 2 senza ritaglio" in out and testo.count("![pagina 1]") == 8
              and sorted(rettangoli) == sorted(f"P{n}-rosso.png" for n in (1, 2, 3, 6, 7, 8, 9, 10))
              and [voci_el.get(k, {}).get("riquadro") for k in ("P1", "P3", "P4", "P5", "P9")]
              == ["sul punto", "sul punto", "", "", "senza riquadro"]
              and voci_el.get("P1", {}).get("ritaglio") == "doc/_raw/revisione-ritagli/P1-rosso.png"
              and testo.count("la riga rossa non c'è") == 1,
              f"uscita {rc}; {rettangoli}; " + str({k: v.get("riquadro") for k, v in voci_el.items()}) + A + out)
        esito("il segno sta sotto i soli caratteri che cambiano: uno per «m2/m3», uno per la «C», uno per lo «0» in piu'",
              rettangoli.get("P1-rosso.png", (0, 1))[0] == 1 and rettangoli["P1-rosso.png"][1] < 0.05
              and rettangoli.get("P2-rosso.png", (0, 1))[0] == 1 and rettangoli["P2-rosso.png"][1] < 0.05
              and rettangoli.get("P6-rosso.png", (0, 1))[0] == 1 and rettangoli.get("P8-rosso.png", (0, 1))[0] == 1,
              str(rettangoli))
        esito("il segno e' una riga sotto il carattere, non un riquadro attorno: poche file di pixel rosse, quante lo "
              "spessore della riga (sette a scala 3)",
              bool(righe_rosse) and all(n <= 3 * 3 for k, n in righe_rosse.items() if rettangoli[k][0] == 1), str(righe_rosse))
        # la riga rossa non tocca l'inchiostro: fra la parte piu' bassa dei caratteri sopra di lei e il suo bordo alto
        # restano tre file di pixel chiare, anche sotto la coda della y di «gypsy»; una riga che coprisse la coda
        # toccherebbe l'inchiostro, a una fila sola
        esito("la riga rossa sta appena sotto il carattere, sotto la parte piu' bassa del suo inchiostro con uno spazio "
              "di tre pixel, anche sotto la coda di una y, e non verso la riga di testo dopo",
              bool(sotto_inchiostro) and "P10-rosso.png" in sotto_inchiostro
              and all(d is not None and 4 <= d <= 8 for k, d in sotto_inchiostro.items() if rettangoli[k][0] == 1),
              str(sotto_inchiostro))
        esito("dove il pezzo sta in due posti quasi uguali i segni sono sotto tutti e due, anche in una formula a parte",
              rettangoli.get("P3-rosso.png", (0,))[0] == 2 and rettangoli.get("P7-rosso.png", (0,))[0] == 2, str(rettangoli))
        esito("dove il pezzo non si trova la zona resta senza segni", rettangoli.get("P9-rosso.png") == (0, 0),
              str(rettangoli))
        esito("una pagina che il PDF non ha, e un testo che nella pagina non sta, danno una voce senza ritaglio, non un errore",
              rc == 0 and "Traceback" not in out and testo.count("(senza ritaglio: cerca il testo a pagina") == 2
              and "P4-rosso.png" not in rettangoli and "P5-rosso.png" not in rettangoli, out + testo)

# Quattro casi in cui una voce, o la sua finestra, direbbe del registro o del .md cio' che il programma non ha guardato
def con_il_registro(t, righe, proposte, md, campi=CAMPI, confronto=None):
    """Un documento con il suo registro, il file delle proposte e, se dato, il file di confronto del registro."""
    lavoro = Path(t)
    pdf, reg, _ = documento(lavoro, righe=[], md=md)
    with open(reg, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    with open(reg.parent / "proposte-giudici.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI_P, delimiter=";")
        w.writeheader()
        w.writerows({"id": i, "prima": a, "dopo": b, "commento": COMPOSTA, "quando": "2026-01-01"} for i, a, b in proposte)
    if confronto is not None:
        (reg.parent / "confronto-registro.json").write_text(json.dumps({"righe": confronto}), encoding="utf-8")
    return lavoro, pdf, reg


DUE = [("Q1", "AB", "A/B"), ("Q2", "AB", "A/B")]
PULITO = {"Q1": {"prima": "", "dopo": "", "persona": False}, "Q2": {"prima": "", "dopo": "", "persona": False}}

# una riga che porta una correzione scritta a mano, senza esito: il file di confronto del registro dice che il dopo non
# l'ha scritto un programma. Non e' una voce, e la «giusta» alla proposta non la riscrive
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], prima="AB", dopo="A÷B"), dict(APERTE[1])], DUE, MD_TESTO,
                                       confronto=dict(PULITO, Q1={"prima": "AB", "dopo": "A-B", "persona": False}))
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf) or []
    esito("una proposta su una riga che porta una correzione scritta a mano, senza esito, non si mostra, e prepara lo dice",
          rc == 0 and "1 proposte non si mostrano" in out and "scritta a mano" in out and "Q1" in out
          and [v["id"] for v in voci] == ["Q2"], out)
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0]), dict(APERTE[1])], DUE, MD_TESTO, confronto=PULITO)
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf) or [{}]
    with open(reg, "w", encoding="utf-8-sig", newline="") as h:   # dopo prepara, una persona scrive la sua correzione
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows([dict(APERTE[0], prima="AB", dopo="A÷B"), dict(APERTE[1])])
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None)
    esito("la «giusta» a una proposta non riscrive la correzione che una persona ha scritto a mano dopo prepara: la "
          "riga non e' piu' una voce, e il programma chiede di rilanciare prepara",
          rc == 1 and "rilancia prepara" in out and reg.read_bytes() == prima_reg and riga_reg(reg, "Q1")["dopo"] == "A÷B"
          and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists(), out)

# una proposta che il .md porta gia', su una riga che nessuno ha approvato: il titolo non dice «approvata», la finestra
# non dice «il .md porta» il prima, e «il .md e' gia' giusto» non chiude il punto
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    md_f = lavoro / "doc" / "testo.md"
    md_f.write_text(md_f.read_text(encoding="utf-8").replace(NI[0], NI[1], 1), encoding="utf-8", newline=A)
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8")
    rc_d, out_d = lancia(lavoro, "domande", pdf)
    try:
        voci = json.loads(out_d)["senza_risposta"]
    except (ValueError, KeyError):
        voci = [{}, {}]
    fin = [{f.get("nome"): f for f in v.get("finestre", [])} for v in voci]
    g1, p1 = fin[0].get("giudizio", {}), fin[0].get("perche", {})
    g2, p2 = fin[1].get("giudizio", {}), fin[1].get("perche", {})
    esito("una proposta che il .md porta gia' e che nessuno ha approvato ha un titolo che lo dice, e non «approvata»",
          rc == 0 and "### R.1 — pagina 2 — proposta, ma il .md porta già il testo della correzione" in testo
          and "proposta approvata" not in testo and "### R.2 — pagina 2 — proposta, non ancora nel .md" in testo, testo[:900])
    esito("la sua finestra non dice «Il .md porta» il testo che il .md non porta, e non offre «Il .md è già giusto»; "
          "quella di una proposta non ancora nel .md resta com'era",
          "Il .md porta:" not in g1.get("domanda", "") and "Il .md porta già il testo della correzione proposta:" in g1.get("domanda", "")
          and "Il .md porta:" not in p1.get("domanda", "")
          and [s.get("etichetta") for s in p1.get("scelte", [])][0] == "Giusto senza correzione"
          and "--md-giusto" not in p1["scelte"][0].get("argomenti", [])
          and "Il .md porta:" in g2.get("domanda", "") and p2.get("scelte", [{}])[0].get("etichetta") == "Il .md è già giusto"
          and "--md-giusto" in p2["scelte"][0].get("argomenti", []), out_d)
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "no", "Ada", "--md-giusto")
    esito("«il .md è già giusto» su una proposta che il .md porta gia' non si registra, e il punto non si chiude",
          rc == 1 and "porta gia' il testo della correzione" in out and reg.read_bytes() == prima_reg, out)

# una proposta il cui blocco prepara non individua - il dopo due volte nella riga, o la riga che il registro non dice -:
# il titolo non dice «non ancora nel .md», la finestra non dice «Il .md porta» il prima e non offre «Il .md è già
# giusto», e rispondi --md-giusto si rifiuta; la scelta che non vuole la correzione lascia il punto aperto
for nome, riga_q, md_q in (("il dopo due volte nella riga", "1", "the ratio A/B is high, and A/B again"),
                           ("la riga che il registro non dice", "", "the ratio A/B is high")):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], riga=riga_q, md=md_q)], [("Q1", "AB", "A/B")], md_q + A,
                                           confronto={"Q1": PULITO["Q1"]})
        rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8") if rc == 0 else ""
        voci = da_chiedere(lavoro, pdf) or [{}]
        fin = {f.get("nome"): f for f in voci[0].get("finestre", [])}
        g, p = fin.get("giudizio", {}), fin.get("perche", {})
        scelta = (p.get("scelte") or [{}])[0]
        esito(f"{nome}: il titolo dice che il punto non si ritrova nel .md, e la finestra non dice che cosa il .md porta "
              f"ne' offre «Il .md è già giusto»",
              rc == 0 and "### R.1 — pagina 2 — proposta, il punto non si ritrova con certezza nel .md" in testo
              and "non ancora nel .md" not in testo
              and "Il .md porta" not in g.get("domanda", "") and "Il .md porta" not in p.get("domanda", "")
              and "Senza la correzione il testo sarebbe:" in g.get("domanda", "")
              and "non sa con certezza che cosa il .md porta" in g.get("domanda", "")
              and "non sa con certezza che cosa il .md porta" in p.get("domanda", "")
              and scelta.get("etichetta") == "Giusto senza correzione" and "--md-giusto" not in scelta.get("argomenti", [])
              and "Il punto resta aperto." in scelta.get("descrizione", ""), out + testo[:900])
        prima_reg = reg.read_bytes()
        rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "no", "Ada", "--md-giusto")
        esito(f"{nome}: «il .md è già giusto» non si registra, e il punto non si chiude",
              rc == 1 and "non ha ritrovato con certezza il punto nel .md" in out and reg.read_bytes() == prima_reg
              and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists(), out)
        arg = scelta.get("argomenti", [])
        rc, out = lancia(lavoro, "rispondi", pdf, "--id", voci[0].get("id", ""), "--impronta",
                         voci[0].get("impronta", ""), "--chi", "Ada", *arg)
        esito(f"{nome}: la scelta «Giusto senza correzione» si registra come sbagliata, e il registro resta com'era",
              rc == 0 and reg.read_bytes() == prima_reg and riga_reg(reg, "Q1")["esito"] == "", out)

# una «giusta» su una riga che «il .md è già giusto» ha chiuso, con la risposta rimasta fuori dalla tabella per un
# errore fra le due scritture: si rifiuta, e il rimedio che dice e' ridare la risposta o annullare la chiusura, non
# rilanciare prepara, che lascerebbe la voce com'e'
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, [("Q1", "AB", "A/B"), ("Q2", "AB", "A/B")], righe=APERTE[:2], md=MD_TESTO)
    voci = da_chiedere(lavoro, pdf) or [{}, {}]
    rc1, out1 = rispondi(lavoro, pdf, voci[0], "sbagliata", "no", "Ada", "--md-giusto")
    f_risp = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    righe_r = f_risp.read_text(encoding="utf-8-sig").split(A) if f_risp.exists() else []
    f_risp.write_text(A.join(x for x in righe_r if not x.startswith("Q1;")), encoding="utf-8", newline="")
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None)
    esito("una «giusta» su una riga chiusa da «il .md è già giusto», con la risposta che manca, si rifiuta e dice di "
          "ridare la risposta o di annullare la chiusura, non di rilanciare prepara",
          rc1 == 0 and riga_reg(reg, "Q1")["esito"] == "ok" and rc == 1 and "e' gia' chiusa, con l'esito «ok»" in out
          and "si ridà quella stessa risposta" in out and "ilancia prepara" not in out and reg.read_bytes() == prima_reg,
          out1 + out)

# un elenco scritto da un prepara che non diceva che cosa il .md porta, senza il campo «nel_md»: la finestra non dice
# «Il .md porta» e non offre «Il .md è già giusto», e rispondi --md-giusto si rifiuta e chiede di rilanciare prepara
with tempfile.TemporaryDirectory() as t:
    md_q = "the ratio A/B is high"
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], md=md_q)], [("Q1", "AB", "A/B")], md_q + A,
                                       confronto={"Q1": PULITO["Q1"]})
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    f_el = lavoro / "doc" / "_raw" / "revisione-elenco.json"
    el = json.loads(f_el.read_text(encoding="utf-8"))
    era = [v.pop("nel_md", None) for v in el["voci"]]
    f_el.write_text(json.dumps(el, ensure_ascii=False, indent=1) + A, encoding="utf-8", newline=A)
    voci = da_chiedere(lavoro, pdf) or [{}]
    fin = {f.get("nome"): f for f in voci[0].get("finestre", [])}
    g, p = fin.get("giudizio", {}), fin.get("perche", {})
    scelta = (p.get("scelte") or [{}])[0]
    esito("un elenco senza il campo «nel_md»: la finestra non dice che cosa il .md porta, ne' offre «Il .md è già giusto»",
          era == ["dentro"] and "Il .md porta" not in g.get("domanda", "") and "Il .md porta" not in p.get("domanda", "")
          and "non sa con certezza che cosa il .md porta" in g.get("domanda", "")
          and scelta.get("etichetta") == "Giusto senza correzione" and "--md-giusto" not in scelta.get("argomenti", []),
          json.dumps(voci, ensure_ascii=False)[:900])
    prima_reg = reg.read_bytes()
    rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "no", "Ada", "--md-giusto")
    esito("un elenco senza il campo «nel_md»: «il .md è già giusto» non si registra, e il programma chiede di rilanciare "
          "prepara",
          rc == 1 and "rilancia prepara" in out and reg.read_bytes() == prima_reg
          and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists(), out)

# una rettifica scritta nel registro e non fra le risposte, per un errore fra le due scritture: la stessa rettifica si
# registra senza riscrivere il registro, e un'altra no
for nome, rett, altra, guarda, rifiuto in (
    ("scritta nel registro", "A:B", "A.B", lambda r: (r["dopo"], r["esito"]) == ("A:B", "correggi"),
     "con la rettifica scritta nel registro («A:B»), e questa risposta direbbe un'altra cosa. Se fra le risposte manca, "
     "si ridà quella stessa risposta, con --rettifica e le parole di prima, o il testo «A:B» com'e' nella riga"),
    ("rimasta nel commento", "A^B", "A^C", lambda r: r["esito"] == "" and "A^B" in r["commento"],
     "con una rettifica rimasta nel commento «A^B», e questa risposta direbbe un'altra cosa. Se fra le risposte manca, "
     "si ridà quella stessa risposta, con --rettifica e il testo «A^B»; se e' un'altra la risposta giusta, la si "
     "scrive a mano nel registro, nella riga Q1"),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf, reg, rc, out = con_proposte(t, [(q, "AB", "A/B") for q in ("Q1", "Q2", "Q3")], righe=APERTE[:3],
                                                 md=MD_TESTO)
        voci = da_chiedere(lavoro, pdf) or [{}]
        rc0, out0 = rettifica(lavoro, pdf, voci[0], rett)
        f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
        f_ris.write_text(A.join(r for r in f_ris.read_text(encoding="utf-8-sig").split(A) if not r.startswith("Q1;")),
                         encoding="utf-8-sig", newline=A)
        scritto = reg.read_bytes()
        rc_a, out_a = rettifica(lavoro, pdf, voci[0], altra)
        rc, out = rettifica(lavoro, pdf, voci[0], rett)
        resta = da_chiedere(lavoro, pdf)
        esito(f"una rettifica {nome} e non fra le risposte si puo' registrare di nuovo, senza riscrivere il registro; "
              f"un'altra rettifica su quella riga no",
              rc0 == 0 and guarda(riga_reg(reg, "Q1")) and rc_a == 1 and rifiuto in out_a
              and rc == 0 and reg.read_bytes() == scritto and resta is not None and [v["id"] for v in resta] == ["Q2", "Q3"],
              A.join([out0, out_a, out]))

# la riga di un punto che la verifica non ha piu', con la proposta rimasta nel file delle proposte, non e' una voce
with tempfile.TemporaryDirectory() as t:
    con_stato = ["id", "stato"] + CAMPI[1:]
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], stato="chiuso"), dict(APERTE[1], stato="aperto")], DUE, MD_TESTO,
                                       campi=con_stato)
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf) or []
    esito("una proposta rimasta su una riga di storia, di un punto che la verifica non ha piu', non si mostra, e prepara lo dice",
          rc == 0 and "1 correzioni costruite" in out and "1 proposte non si mostrano" in out and "non c'e' piu'" in out
          and [v["id"] for v in voci] == ["Q2"], out)
with tempfile.TemporaryDirectory() as t:
    con_stato = ["id", "stato"] + CAMPI[1:]
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], stato="chiuso", prima="AB", dopo="A-B"), dict(APERTE[1], stato="aperto")],
                                       DUE, MD_TESTO, campi=con_stato, confronto={"Q2": PULITO["Q2"]})
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    esito("una riga di storia che porta un dopo si dice di storia, e non di una riga da far guardare alla verifica",
          rc == 0 and out.count("proposte non si mostrano") == 1 and "non c'e' piu'" in out and "file di confronto" not in out,
          out)

# la riga chiusa dalla rettifica porta «correggi», e la proposta non e' approvata: la persona l'ha detta sbagliata
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, [(q, "AB", "A/B") for q in ("Q1", "Q2")], righe=APERTE[:2], md=MD_TESTO)
    voci = da_chiedere(lavoro, pdf) or [{}]
    rettifica(lavoro, pdf, voci[0], "A:B")
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    testo = (lavoro / "revisione-doc.md").read_text(encoding="utf-8")
    esito("una proposta chiusa dalla rettifica della persona non ha il titolo di una proposta approvata",
          rc == 0 and riga_reg(reg, "Q1")["esito"] == "correggi" and "### R.1 — pagina 2 — proposta, non ancora nel .md" in testo
          and "approvata" not in testo.split("### R.1")[1].split(A)[0], testo[:700])

# una riga senza esito con un dopo di cui non si sa chi l'ha scritto, o che un foglio di calcolo ha riscritto, non si
# mostra, e prepara dice la ragione che il modulo del registro conosce
for nome, righe_r, confronto, pezzo in (
    ("di cui non si sa chi l'ha scritto, perche' il registro non ha il file di confronto",
     [dict(APERTE[0], prima="AB", dopo="A÷B"), dict(APERTE[1])], None, "il registro non ha ancora il suo file di confronto"),
    ("che un foglio di calcolo ha riscritto", [dict(APERTE[0], prima="0.5O", dopo="0.5"), dict(APERTE[1])],
     dict(PULITO, Q1={"prima": "0.5O", "dopo": "0.50", "persona": False}), "come un foglio di calcolo riscrive un valore"),
    ("di cui non si sa chi l'ha scritto, perche' il file di confronto non porta la riga",
     [dict(APERTE[0], prima="AB", dopo="A÷B"), dict(APERTE[1])], {"Q2": PULITO["Q2"]},
     "il file di confronto del registro non porta quella riga"),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf, reg = con_il_registro(t, righe_r, DUE, MD_TESTO, confronto=confronto)
        rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        voci = da_chiedere(lavoro, pdf) or []
        esito(f"una proposta su una riga senza esito che porta un dopo {nome} non si mostra, e prepara lo dice",
              rc == 0 and "1 proposte non si mostrano" in out and pezzo in out and "scritta a mano" not in out
              and [v["id"] for v in voci] == ["Q2"], out)

# un file di confronto del registro in conflitto non vale come assente: prepara si ferma e dice che c'e' e non si legge
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], prima="AB", dopo="A-B"), dict(APERTE[1])], DUE, MD_TESTO,
                                       confronto=PULITO)
    f_c = reg.parent / "confronto-registro.json"
    buono = f_c.read_text(encoding="utf-8")
    f_c.write_text("<<<<<<< HEAD" + A + buono + A + "=======" + A + buono + A + ">>>>>>> altro" + A, encoding="utf-8")
    prima_c = f_c.read_bytes()
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    esito("con il file di confronto del registro in conflitto prepara si ferma, e dice il conflitto, non che il file manca",
          rc == 1 and "file di confronto confronto-registro.json con i marcatori di un conflitto" in out
          and "non ha ancora il suo file di confronto" not in out and f_c.read_bytes() == prima_c
          and not list(lavoro.glob("*revisione*")), out)

# la rettifica che rispondi scrive nel registro e' il testo della persona: nel file di confronto e' sua, e annullata la
# chiusura la verifica la tiene
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0]), dict(APERTE[1])], DUE, MD_TESTO, confronto=PULITO)
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf) or [{}]
    rc, out = rettifica(lavoro, pdf, voci[0], "A:B")
    f_c = reg.parent / "confronto-registro.json"
    sua = json.loads(f_c.read_text(encoding="utf-8"))["righe"].get("Q1") if f_c.exists() else None
    esito("la rettifica scritta nel registro e' della persona nel file di confronto",
          rc == 0 and riga_reg(reg, "Q1")["dopo"] == "A:B" and isinstance(sua, dict) and sua.get("dopo") == "A:B"
          and sua.get("persona") is True, out + str(sua))

# una «giusta» su una riga chiusa da una rettifica, con la risposta che manca: dice di ridarla, non di rilanciare
# prepara; e «il .md e' gia' giusto» guarda il .md di adesso, non quello che prepara ha visto
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0]), dict(APERTE[1])], DUE, MD_TESTO, confronto=PULITO)
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci = da_chiedere(lavoro, pdf) or [{}, {}]
    rettifica(lavoro, pdf, voci[0], "A:B")
    f_risp = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    righe_r = f_risp.read_text(encoding="utf-8-sig").split(A) if f_risp.exists() else []
    f_risp.write_text(A.join(x for x in righe_r if not x.startswith("Q1;")), encoding="utf-8", newline="")
    rc_g, out_g = rispondi(lavoro, pdf, voci[0], "giusta", None)
    md_f = lavoro / "doc" / "testo.md"
    md_f.write_text(md_f.read_text(encoding="utf-8").replace("and AB again", "and A/B again"), encoding="utf-8", newline=A)
    prima_reg = reg.read_bytes()
    rc_m, out_m = rispondi(lavoro, pdf, voci[1], "sbagliata", "no", "Ada", "--md-giusto")
    esito("una «giusta» su una riga chiusa da una rettifica dice di ridare la risposta; «il .md è già giusto» su un .md "
          "cambiato dopo prepara non chiude il punto",
          rc_g == 1 and "e' gia' chiusa, con l'esito «correggi»" in out_g and "ilancia prepara" not in out_g
          and rc_m == 1 and "il .md e' cambiato da quando prepara l'ha guardato" in out_m and reg.read_bytes() == prima_reg,
          out_g + out_m)

# la guardia di scrivi_nel_registro, chiamata da sola: la riga che porta una correzione scritta a mano non si riscrive
# anche quando carica non l'ha fermata
GUIDA_A_MANO = CON_VERIFICA.split("sys.argv = ")[0] + """
import json, revisione, controllo
from pathlib import Path
d = controllo.Doc(Path(sys.argv[2]), None)
voce = {"voce": "R.1", "id": "Q1", "prima": "AB", "dopo": "A/B"}
sys.stdout.reconfigure(encoding="utf-8")
reso = revisione.scrivi_nel_registro(d, [(voce, dict(dopo="A/B", esito="correggi", chi="Ada", quando="x",
                                                      commento=revisione.APPROVATA))])
print(json.dumps({"reso": reso}))
"""
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], prima="AB", dopo="A÷B"), dict(APERTE[1])], DUE, MD_TESTO,
                                       confronto=dict(PULITO, Q1={"prima": "AB", "dopo": "A-B", "persona": False}))
    prima_reg = reg.read_bytes()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_A_MANO, str(QUI), str(pdf)], capture_output=True,
                       env=ambiente(lavoro))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("scrivi_nel_registro non riscrive la riga che porta una correzione scritta a mano, anche chiamata da sola",
          '{"reso": null}' in out and "non e' piu' aperta" in out and reg.read_bytes() == prima_reg, out)

# Un registro vuoto, senza la colonna «id», o con una colonna che i programmi non scrivono, ferma i quattro comandi
for nome, corpo, messaggio in (
    ("di zero byte", "", "e' vuoto, non porta nemmeno l'intestazione"),
    ("di sole righe bianche", A + "  " + A, "e' vuoto, non porta nemmeno l'intestazione"),
    ("senza la colonna «id»", ";".join(CAMPI[1:]) + A + ";".join(RIGHE[0].get(k, "") for k in CAMPI[1:]) + A,
     "non ha la colonna «id» nell'intestazione"),
    ("con una colonna che i programmi non scrivono", ";".join(CAMPI + ["appunti"]) + A
     + ";".join([RIGHE[0].get(k, "").replace(";", ",") for k in CAMPI] + ["mia"]) + A,
     "porta colonne che la verifica non scrive (appunti)"),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        pdf, reg, md = documento(lavoro)
        reg.write_text(corpo, encoding="utf-8-sig", newline=A)
        prima_reg = reg.read_bytes()
        usciti = [lancia(lavoro, c, pdf, *a) for c, a in (
            ("prepara", ["--senza-ritagli"]), ("domande", []), ("esito", []),
            ("rispondi", ["--id", "P1", "--impronta", "00000000", "--esito", "giusta", "--chi", "Ada"]))]
        esito(f"un registro {nome} ferma i quattro comandi con la sua ragione, e niente si scrive",
              all(rc == 1 and messaggio in out for rc, out in usciti) and reg.read_bytes() == prima_reg
              and not list(lavoro.glob("*revisione*")) and not list((lavoro / "doc" / "_raw").glob("revisione*")),
              str(usciti))

# scrivi_nel_registro, chiamata da sola, su un registro che il modulo non legge, o che non si lascia scrivere: niente
# si scrive, e il messaggio lo dice
GUIDA_FUORI_FORMA = CON_VERIFICA.split("sys.argv = ")[0] + """
import json, revisione, controllo, persona
from pathlib import Path
if sys.argv[3] == "scrittura":
    def rifiuta(self, *a, **k):
        raise persona.FuoriForma("non si lascia sostituire (PermissionError): niente scritto")
    persona.Registro.scrivi = rifiuta
d = controllo.Doc(Path(sys.argv[2]), None)
voce = {"voce": "R.1", "id": "Q1", "prima": "AB", "dopo": "A/B"}
sys.stdout.reconfigure(encoding="utf-8")
reso = revisione.scrivi_nel_registro(d, [(voce, dict(dopo="A/B", esito="correggi", chi="Ada", quando="x",
                                                      commento=revisione.APPROVATA))])
print(json.dumps({"reso": reso}))
"""
for nome, guasta, pezzo in (
    ("che il modulo non legge", True, "porta i marcatori di un conflitto: va risolto a mano: niente scritto"),
    ("che non si lascia scrivere", False, "non si lascia sostituire (PermissionError): niente scritto: niente scritto, "
                                          "ne' nel registro ne' fra le risposte"),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0]), dict(APERTE[1])], DUE, MD_TESTO, confronto=PULITO)
        if guasta:
            reg.write_text(reg.read_text(encoding="utf-8-sig") + "<<<<<<< HEAD" + A, encoding="utf-8-sig", newline=A)
        prima_reg = reg.read_bytes()
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FUORI_FORMA, str(QUI), str(pdf),
                            "lettura" if guasta else "scrittura"], capture_output=True, env=ambiente(lavoro))
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        esito(f"scrivi_nel_registro su un registro {nome} non scrive, e lo dice",
              '{"reso": null}' in out and pezzo in out and reg.read_bytes() == prima_reg, out)

# Il comando ritaglio: senza pypdfium2 dice che il ritaglio non si fa; con una pagina che il PDF non ha, lo dice
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, [("Q1", "AB", "A/B")], righe=[dict(APERTE[0], pagina="9")], md=MD_TESTO)
    voci = da_chiedere(lavoro, pdf) or [{}]
    arg = ["--id", voci[0].get("id", ""), "--impronta", voci[0].get("impronta", "")]
    GUIDA_RITAGLIO = r"""
import sys, types
quale = sys.argv.pop(1)
qui = sys.argv.pop(1)
if quale == "senza":
    sys.modules["pypdfium2"] = None
elif quale == "senza_pil":
    sys.modules["pypdfium2"] = types.SimpleNamespace(PdfDocument=lambda f: None)
    sys.modules["PIL"] = None
else:
    sys.modules["PIL"] = types.ModuleType("PIL")
    class Doc:
        def __init__(self, f): pass
        def __len__(self): return 2
        def close(self): pass
    sys.modules["pypdfium2"] = types.SimpleNamespace(PdfDocument=Doc)
sys.path.insert(0, qui)
sys.argv[0] = qui + "/revisione.py"
import runpy
runpy.run_path(sys.argv[0], run_name="__main__")
"""
    usciti = {}
    for quale in ("senza", "senza_pil", "finto"):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RITAGLIO, quale, str(QUI), "ritaglio", str(pdf), *arg],
                           capture_output=True, env=ambiente(lavoro))
        usciti[quale] = (r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace"))
    esito("il comando ritaglio senza pypdfium2 dice che il ritaglio non si fa, ed esce con 1",
          usciti["senza"][0] == 1 and "manca pypdfium2 o PIL, e il ritaglio non si fa" in usciti["senza"][1]
          and usciti["senza_pil"][0] == 1 and "manca pypdfium2 o PIL" in usciti["senza_pil"][1]
          and "Traceback" not in usciti["senza_pil"][1], str(usciti))
    esito("il comando ritaglio su una pagina che il PDF non ha lo dice, ed esce con 1",
          usciti["finto"][0] == 1 and "la pagina «9» non e' una pagina del PDF" in usciti["finto"][1], str(usciti))

# Il registro con una riga di meno campi dell'intestazione ferma i comandi, senza scrivere
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro)
    reg.write_text(reg.read_text(encoding="utf-8-sig") + "Z1;2" + A, encoding="utf-8-sig", newline=A)
    prima_reg = reg.read_bytes()
    usciti = [lancia(lavoro, c, pdf, *a) for c, a in (("prepara", ["--senza-ritagli"]), ("domande", []), ("esito", []))]
    esito("un registro con una riga di meno campi dell'intestazione ferma prepara, domande ed esito, e niente si scrive",
          all(rc == 1 and "meno campi dell'intestazione (Z1)" in out for rc, out in usciti)
          and reg.read_bytes() == prima_reg and not list(lavoro.glob("*revisione*")), str(usciti))

# Il file delle proposte fuori forma, o che non si legge, ferma ogni comando con un messaggio
for nome, corpo, pezzo in (
    ("due righe per lo stesso punto", (";".join(CAMPI_P) + A + "Q1;AB;A/B;c;2026-01-01" + A + "Q1;AB;A-B;c;2026-01-01" + A).encode(),
     "non e' nella forma che giudici.py scrive"),
    ("una riga con meno campi", (";".join(CAMPI_P) + A + "Q1;AB" + A).encode(), "non e' nella forma che giudici.py scrive"),
    ("una riga con piu' campi", (";".join(CAMPI_P) + A + "Q1;AB;A/B;c;2026-01-01;x" + A).encode(),
     "non e' nella forma che giudici.py scrive"),
    ("un byte che non e' UTF-8", (";".join(CAMPI_P) + A + "Q1;AB;A/B;citt").encode() + b"\xe0;2026-01-01\n", "non si legge"),
):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf, reg, rc, out = con_proposte(t, [("Q1", "AB", "A/B")], righe=APERTE[:1], md=MD_TESTO)
        voci = da_chiedere(lavoro, pdf) or [{}]
        (reg.parent / "proposte-giudici.csv").write_bytes(corpo)
        prima_reg = reg.read_bytes()
        usciti = [lancia(lavoro, c, pdf, *a) for c, a in (
            ("prepara", ["--senza-ritagli"]), ("domande", []), ("esito", []),
            ("rispondi", ["--id", "Q1", "--impronta", voci[0].get("impronta", ""), "--esito", "giusta", "--chi", "Ada"]))]
        esito(f"un file delle proposte con {nome} ferma i quattro comandi con un messaggio, non con un errore del programma",
              all(rc == 1 and pezzo in out and "Traceback" not in out for rc, out in usciti)
              and reg.read_bytes() == prima_reg, str(usciti)[-900:])

# La tabella delle risposte che non e' in UTF-8 ferma con un messaggio
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    rispondi(lavoro, pdf, voci[0], "giusta")
    f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    f_ris.write_bytes(f_ris.read_bytes().replace(b"Ada", b"Ad\xe9"))
    usciti = [lancia(lavoro, c, pdf) for c in ("esito", "domande")]
    esito("una tabella delle risposte che non e' in UTF-8 ferma esito e domande con un messaggio, non con un errore del "
          "programma", all(rc == 1 and "tabella delle risposte" in out and "non si legge" in out and "Traceback" not in out
                           for rc, out in usciti), str(usciti)[-600:])

# Su una correzione gia' entrata: «il .md e' gia' giusto» e la rettifica non si registrano; una «sbagliata» dice il
# comando che ne annulla la chiusura, e il file dell'esito lo ripete
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    prima_reg = reg.read_bytes()
    rc_m, out_m = rispondi(lavoro, pdf, voci[0], "sbagliata", "no", "Ada", "--md-giusto")
    rc_r, out_r = rispondi(lavoro, pdf, voci[0], "sbagliata", None, "Ada", "--rettifica", "A-B")
    esito("su una correzione gia' entrata «il .md e' gia' giusto» e la rettifica non si registrano: si annulla con il "
          "comando annulla",
          (rc_m, rc_r) == (1, 1) and all(f"si annulla con revisione.py annulla <pdf> --id {voci[0]['id']} --chi" in o
                                         and "Niente registrato" in o for o in (out_m, out_r))
          and reg.read_bytes() == prima_reg and not (lavoro / "doc" / "_raw" / "revisione-risposte.csv").exists(),
          out_m + A + out_r)
    rc, out = rispondi(lavoro, pdf, voci[0], "sbagliata", "manca la barra")
    for v in voci[1:]:
        rispondi(lavoro, pdf, v, "giusta")
    rc_e, out_e = lancia(lavoro, "esito", pdf)
    testo = (lavoro / "esito-revisione-doc.md").read_text(encoding="utf-8")
    esito("una «sbagliata» su una correzione gia' entrata dice il comando che ne annulla la chiusura, e il file dell'esito "
          "lo ripete con l'identificativo",
          rc == 0 and f"finche' la riga {voci[0]['id']} non si annulla, con revisione.py annulla <pdf> --id {voci[0]['id']}" in out
          and "`revisione.py annulla <pdf> --id <id>" in testo and reg.read_bytes() == prima_reg
          and rc_e == 0 and "sono correzioni già entrate nel registro" in testo and f"`{voci[0]['id']}`" in testo, out + testo)

# L'analogia guarda la risposta che si sta registrando: una «sbagliata» cambiata in «giusta» con --sostituisci, con
# un'altra «giusta» nel gruppo, vale per la terza voce
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    voci = da_chiedere(lavoro, pdf) or [{}, {}, {}]
    rispondi(lavoro, pdf, voci[0], "sbagliata", "boh")
    rispondi(lavoro, pdf, voci[1], "giusta", None)
    rc, out = rispondi(lavoro, pdf, voci[0], "giusta", None, "Ada", "--sostituisci")
    esito("una «sbagliata» cambiata in «giusta» con --sostituisci, con un'altra «giusta» fra le voci uguali, vale per "
          "analogia per la terza", rc == 0 and "per analogia anche R.3" in out and riga_reg(reg, "Q3")["esito"] == "correggi",
          out)

# Sotto un ritaglio senza la riga rossa il file dice la ragione vera: una correzione di soli spazi non ha caratteri
# da segnare, e il pezzo c'e'
GUIDA_NOTA = FINTO + r"""
print(json.dumps([revisione.nota_senza_riga(a, b) for a, b in json.loads(sys.argv[2])]))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTA, str(QUI),
                    json.dumps([["T 300", "T300"], ["$v = 3$", "$v=3$"], ["T 300", "T 800"]])],
                   capture_output=True, env=ambiente(QUI))
try:
    note = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    note = []
esito("sotto un ritaglio senza la riga rossa, una correzione di soli spazi si dice tale, e non «il pezzo non si ritrova»",
      len(note) == 3 and all("cambia solo gli spazi" in x and "non si ritrova" not in x for x in note[:2])
      and "il pezzo non si ritrova" in note[2], str(note) + r.stderr.decode("utf-8", "replace")[-300:])
# un pedice che diventa apice, un meno che diventa trattino, una lettera dritta che diventa corsiva, un delta che
# diventa l'altro delta: a vista uguali, ma non di soli spazi
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOTA, str(QUI),
                    json.dumps([["$x_{1}$", "$x^{1}$"], ["a−b", "a-b"], [r"$\mathrm{m}$", "$m$"], ["∆T", "ΔT"]])],
                   capture_output=True, env=ambiente(QUI))
try:
    note = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    note = []
esito("sotto un ritaglio senza la riga rossa, un apice al posto di un pedice o un segno simile al posto di un altro non "
      "si dicono «solo gli spazi»",
      len(note) == 4 and all("solo gli spazi" not in x and "apice o un pedice" in x for x in note),
      str(note) + r.stderr.decode("utf-8", "replace")[-300:])

# Il comando annulla: toglie la chiusura dei giudici e quella di una persona nella forma che i programmi riconoscono,
# e rifiuta, senza scrivere, una riga che non c'e', una aperta, e una chiusura senza il nome o il perche'
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, md, voci = pronto(t)
    prima_md = md.read_bytes()
    altre = {i: riga_reg(reg, i) for i in ("P2", "P3", "P5")}
    rc_g, out_g = lancia(lavoro, "annulla", pdf, "--id", "P1", "--chi", "Ada", "--perche", "i giudici hanno letto male")
    rc_p, out_p = lancia(lavoro, "annulla", pdf, "--id", "P4", "--chi", "Ada", "--perche", "l'ho chiusa per sbaglio")
    p1, p4 = riga_reg(reg, "P1"), riga_reg(reg, "P4")
    esito("annulla toglie l'esito, il nome e la data della chiusura dei giudici e di quella di una persona, e scrive nel "
          "commento chi annulla e perche'; il prima e il dopo, le altre righe e il .md restano",
          (rc_g, rc_p) == (0, 0) and all((r["esito"], r["chi"], r["quando"]) == ("", "", "") for r in (p1, p4))
          and p1["commento"].startswith("annullato da Ada il ") and ": i giudici hanno letto male (era «correggi» di "
          "giudici 3/3" in p1["commento"] and DIVERSO in p1["commento"]
          and ": l'ho chiusa per sbaglio (era «correggi» di una persona" in p4["commento"]
          and (p1["prima"], p1["dopo"]) == ("AB", "A/B") and {i: riga_reg(reg, i) for i in altre} == altre
          and md.read_bytes() == prima_md
          and "annullata la chiusura «correggi» di giudici 3/3" in out_g and "verifica.py --aggiorna" in out_g
          and "giudici.py non la richiude" in out_g, out_g + A + out_p + A + str((p1, p4)))
    lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    resta = da_chiedere(lavoro, pdf)
    esito("una correzione dei giudici annullata non e' piu' una voce", resta is not None and [v["id"] for v in resta] == ["P2"],
          str(resta))
    com_era = reg.read_bytes()
    rifiuti = [lancia(lavoro, "annulla", pdf, "--id", rid, "--chi", chi, "--perche", perche)
               for rid, chi, perche in (("P9", "Ada", "x"), ("P1", "Ada", "x"), ("P2", " ", "x"), ("P2", "Ada", "  "))]
    esito("annulla rifiuta una riga che il registro non porta, una che non e' chiusa, e una chiusura senza il nome o il "
          "perche': esce con 1, lo dice, e non scrive",
          [rc for rc, _ in rifiuti] == [1] * 4 and "non porta la riga P9" in rifiuti[0][1]
          and "la riga P1 non e' chiusa" in rifiuti[1][1] and "manca il nome" in rifiuti[2][1]
          and "manca il perche'" in rifiuti[3][1] and all("niente scritto" in o for _, o in rifiuti)
          and reg.read_bytes() == com_era, str(rifiuti))
    reg.unlink()
    rc, out = lancia(lavoro, "annulla", pdf, "--id", "P2", "--chi", "Ada", "--perche", "x")
    esito("senza il registro annulla esce con 1 e lo dice", rc == 1 and "manca il registro" in out, out)

# La parte D della pagina del controllo: le voci di revisione.py con le due risposte della pagina, «È corretto» e «Non è
# corretto» con il testo che la persona vede. rispondi_dalla_pagina le traduce negli argomenti di rispondi e le
# registra con rispondi: un testo che si legge come il .md dice che la correzione non serve, un altro e' la rettifica.
# Le funzioni girano in un processo con verifica.py caricato, perche' la rettifica e il confronto di una formula
# vogliono la sua tabella dei simboli: la libreria dei PDF e' un modulo finto
CON_LA_PAGINA = r"""
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import revisione, controllo
sys.stdout.reconfigure(encoding="utf-8")
d = controllo.Doc(Path(sys.argv[2]), None)
comando = sys.argv[3]
if comando == "voci":
    fatto = revisione.voci_della_pagina(d)
elif comando == "chiesto":
    fatto = revisione.da_chiedere(d)
elif comando == "in_d":
    fatto = sorted(controllo.punti_della_revisione(d))
elif comando == "legge":
    fatto = revisione.si_legge_come(json.loads(sys.argv[4]), sys.argv[5], sys.argv[6])
else:
    fatto = revisione.rispondi_dalla_pagina(d, sys.argv[4], json.loads(Path(sys.argv[5]).read_text(encoding="utf-8")))
print("FATTO " + json.dumps(fatto, ensure_ascii=False))
"""


def con_la_pagina(lavoro, pdf, comando, *altro):
    """Che cosa rende la funzione della pagina, e l'uscita del processo; None se il processo non arriva in fondo."""
    r = subprocess.run([sys.executable, "-I", "-B", "-c", CON_LA_PAGINA, str(QUI), str(pdf), comando, *altro],
                       capture_output=True, env=ambiente(lavoro))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    fatto = [x for x in out.splitlines() if x.startswith("FATTO ")]
    return (json.loads(fatto[-1][len("FATTO "):]) if fatto else None), out


def dalla_pagina(lavoro, pdf, risposte, chi="Ada"):
    f = lavoro / "risposte-pagina.json"
    f.write_text(json.dumps(risposte, ensure_ascii=False), encoding="utf-8")
    return con_la_pagina(lavoro, pdf, "rispondi", chi, str(f))


def risposte_di(lavoro):
    f = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    if not f.exists():
        return {}
    with open(f, encoding="utf-8-sig", newline="") as h:
        return {r["id"]: r for r in csv.DictReader(h, delimiter=";")}


def codice(v):
    return f"r:{v['id']}:{v['impronta']}"


# il .md: un testo che porta il prima (F1), uno che porta gia' il dopo (F2), una riga che il registro non dice (F3), una
# correzione gia' entrata (F4), due formule (F5, F6)
MD_D = A.join(["the ratio AB is high", "", "and the C/D ratio", "", "the speed 300 here", "",
               r"the strain $\nu_{0}$ there", "", "the value $x_{2}$ here", ""])
RIGHE_D = [dict({"pagina": "2", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": ""}, **r)
           for r in ({"id": "F1", "riga": "1", "md": "the ratio AB is high"}, {"id": "F2", "riga": "3", "md": "and the C/D ratio"},
                     {"id": "F3", "md": "x"},
                     {"id": "F4", "riga": "5", "md": "the speed 300 here", "prima": "3OO", "dopo": "300",
                      "esito": "correggi", "chi": "giudici 3/3", "commento": DIVERSO},
                     {"id": "F5", "riga": "7", "md": r"the strain $\nu_{0}$ there"},
                     {"id": "F6", "riga": "9", "md": r"the value $x_{2}$ here"})]
PROPOSTE_D = [("F1", "AB", "A/B"), ("F2", "CD", "C/D"), ("F3", "EF", "E/F"), ("F5", r"$\nu_{0}$", r"$\nu_{1}$"),
              ("F6", "$x_{2}$", "$x_{3}$")]
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, PROPOSTE_D, righe=RIGHE_D, md=MD_D)
    f_md = lavoro / "doc" / "testo.md"
    voci, out_v = con_la_pagina(lavoro, pdf, "voci")
    v = {x["codice"].split(":")[1]: x for x in voci or []}
    esito("la pagina ha una voce D per ogni correzione senza risposta, con il codice «r:<id>:<impronta>», nell'ordine "
          "dell'elenco, e le scritte sopra i due testi come le finestre: «Il .md porta:» solo dove prepara ha visto che "
          "il .md porta il prima, mai dove porta il dopo o dove il punto non si ritrova, che ha la riga che lo dice; "
          "«Il .md portava:» su una correzione gia' entrata",
          rc == 0 and voci is not None and [x["voce"] for x in voci] == ["D.1", "D.2", "D.3", "D.4", "D.5", "D.6"]
          and [x["codice"].split(":")[1] for x in voci] == ["F1", "F2", "F3", "F4", "F5", "F6"]
          and all(x["parte"] == "D · correzioni da confermare" and x["ha_corretto"] is True for x in voci)
          and (v["F1"]["etichetta_md"], v["F1"]["etichetta_proposta"]) == ("Il .md porta:", "La correzione proposta lo cambia in:")
          and v["F1"]["md"] == "AB" and v["F1"]["proposta"] == "A/B" and v["F1"]["posto"] == "p. 2"
          and v["F1"]["intorno"] == {"prima": "the ratio ", "dopo": " is high"}
          and v["F2"]["etichetta_md"] == "Senza la correzione il testo sarebbe:"
          and v["F3"]["etichetta_md"] == "Senza la correzione il testo sarebbe:"
          and all(not x["etichetta_md"].startswith("Il .md porta") for x in (v["F2"], v["F3"]))
          and "Il programma non sa con certezza che cosa il .md porta in questo punto, e non lo dice." in v["F3"]["avvisi"]
          and not v["F1"]["avvisi"] and v["F3"]["intorno"] is None
          and (v["F4"]["etichetta_md"], v["F4"]["etichetta_proposta"]) == ("Il .md portava:", "La correzione dei giudici lo ha cambiato in:")
          and v["F4"]["domanda"] == "La correzione dei giudici è giusta?" and v["F1"]["domanda"] == "La correzione proposta è giusta?"
          and "il .md è già giusto e resta com'è" in v["F1"]["chiedi"] and "il punto resta aperto" in v["F2"]["chiedi"]
          and v["F5"]["in_formula"] is True and v["F1"]["in_formula"] is False
          and all(x["ritaglio"] is None and "Il ritaglio non c'è" in x["dove"] for x in voci), out_v[-1500:])
    vista = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    leggono = [con_la_pagina(lavoro, pdf, "legge", json.dumps(vista.get(i, {}), ensure_ascii=False), testo, quale)[0]
               for i, testo, quale in (("F5", "ν_0", "prima"), ("F5", "ν[pedice 0]", "prima"), ("F5", "ν_1", "dopo"),
                                       ("F6", "x^2", "prima"), ("F6", "x_2", "prima"), ("F1", " AB ", "prima"),
                                       ("F1", "A/B", "prima"))]
    esito("un testo si legge come il prima con gli spazi ridotti a uno; una formula si legge con i pedici e gli apici: "
          "«ν_0» e «ν[pedice 0]» come «$\\nu_{0}$», «x_2» come «$x_{2}$», ma «x^2» no",
          leggono == [True, True, True, False, True, True, False], str(leggono))
    md_prima, reg_prima = f_md.read_bytes(), {i: riga_reg(reg, i) for i in ("F2", "F3", "F4", "F5")}
    fatto, out = dalla_pagina(lavoro, pdf, [
        {"codice": codice(vista["F1"]), "esito": "sbagliato", "testo": "AB", "nota": "il .md va bene"},
        {"codice": codice(vista["F2"]), "esito": "sbagliato", "testo": "CD", "nota": ""},
        {"codice": codice(vista["F3"]), "esito": "sbagliato", "testo": "EF", "nota": ""},
        {"codice": codice(vista["F4"]), "esito": "sbagliato", "testo": "3OO", "nota": ""},
        {"codice": codice(vista["F5"]), "esito": "sbagliato", "testo": "ν[pedice 1]", "nota": ""},
        {"codice": codice(vista["F6"]), "esito": "sbagliato", "testo": "x[apice 2]", "nota": "è un apice"}])
    registrate, gia, rifiutate, restano = fatto or ([], [], [], None)
    risp, r1, r6 = risposte_di(lavoro), riga_reg(reg, "F1"), riga_reg(reg, "F6")
    rif = dict(rifiutate)
    esito("«Non è corretto» con il testo del .md, dove il .md porta il prima, chiude il punto con «ok» a nome della "
          "persona, e il .md resta com'e'; dove il .md porta gia' il dopo, o il punto non si ritrova, e' una «sbagliata» "
          "e il punto resta aperto",
          fatto is not None and (r1["esito"], r1["chi"]) == ("ok", "Ada")
          and r1["commento"] == ("la persona legge sulla pagina il testo del .md: la correzione composta dalle letture "
                                 "dei giudici non serve") and (r1["prima"], r1["dopo"]) == ("", "")
          and f_md.read_bytes() == md_prima, out[-1500:] + str(r1))
    esito("…e le risposte dicono che cosa la persona ha letto, con la nota; le due righe restano aperte, senza «ok»",
          risp.get("F1", {}).get("testo") == "sulla pagina la persona legge il testo del .md — il .md va bene"
          and risp.get("F2", {}).get("testo") == "sulla pagina la persona legge il testo senza la correzione"
          and risp.get("F3", {}).get("testo") == "sulla pagina la persona legge il testo senza la correzione"
          and all(risp.get(i, {}).get("esito") == "sbagliata" for i in ("F1", "F2", "F3"))
          and riga_reg(reg, "F2") == reg_prima["F2"] and riga_reg(reg, "F3") == reg_prima["F3"], str(risp))
    esito("su una correzione gia' entrata «Non è corretto» registra che cosa la persona legge, il registro non cambia, e "
          "il messaggio dice come si annulla",
          risp.get("F4", {}).get("testo") == "sulla pagina la persona legge il testo di prima della correzione"
          and riga_reg(reg, "F4") == reg_prima["F4"]
          and any(c.startswith("r:F4:") and "revisione.py annulla" in m for c, m in registrate), str(registrate))
    esito("«Non è corretto» con il testo della correzione si rifiuta, e niente si scrive",
          any(c.startswith("r:F5:") for c in rif) and "si legge come la correzione" in rif.get(codice(vista["F5"]), "")
          and "hai scelto «È sbagliato, riscrivo il testo»" in rif.get(codice(vista["F5"]), "")
          and "F5" not in risp and riga_reg(reg, "F5") == reg_prima["F5"], str(rifiutate))
    esito("un altro testo e' la rettifica a nome della persona, con gli apici a parole scritti in LaTeX; la nota sta fra "
          "le risposte e mai nel registro ne' nel .md",
          (r6["prima"], r6["dopo"], r6["esito"], r6["chi"]) == ("$x_{2}$", "$x^{2}$", "correggi", "Ada")
          and r6["commento"] == "rettifica della persona alla correzione composta dalle letture dei giudici"
          and risp.get("F6", {}).get("testo") == "è un apice — rettifica: «x^{2}»"
          and "il .md va bene" not in reg.read_text(encoding="utf-8-sig") and "è un apice" not in reg.read_text(encoding="utf-8-sig")
          and f_md.read_bytes() == md_prima and restano == [codice(vista["F5"])], out[-1500:] + str(r6))
    fatto, out = dalla_pagina(lavoro, pdf, [{"codice": codice(vista["F1"]), "esito": "corretto", "testo": "", "nota": ""}])
    esito("una voce che ha gia' la sua risposta non si riscrive e non e' un errore",
          fatto is not None and fatto[1] == [codice(vista["F1"])] and fatto[2] == [] and fatto[0] == []
          and riga_reg(reg, "F1") == r1, out[-900:])

# «È corretto» e le rettifiche: la «giusta» scrive la proposta a nome della persona, senza la nota; una rettifica di
# testo e una con un simbolo della tabella entrano; una che la persona puo' riscrivere non si registra e torna alla pagina
# con il perche'; una che solo chi scrive a mano puo' scrivere resta nel commento, con la riga aperta
MD_R2 = A.join(["the speed $v = 3$ here", "", "the strain $x_{m}$ there", "", "the ratio AB is high", "",
                "the size CD is", ""])
RIGHE_R2 = [{"id": f"G{n}", "pagina": "3", "riga": str(r), "md": m, "prima": "", "dopo": "", "esito": "", "chi": "",
             "quando": "", "commento": ""}
            for n, (r, m) in enumerate([(1, "the speed $v = 3$ here"), (3, "the strain $x_{m}$ there"),
                                        (5, "the ratio AB is high"), (7, "the size CD is")], 1)]
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, [("G1", "$v = 3$", "$v=3$"), ("G2", "$x_{m}$", "$x_{n}$"),
                                                 ("G3", "AB", "A/B"), ("G4", "CD", "C/D")], righe=RIGHE_R2, md=MD_R2)
    vista = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    fatto, out = dalla_pagina(lavoro, pdf, [
        {"codice": codice(vista["G1"]), "esito": "sbagliato", "testo": "ν = 3", "nota": ""},
        {"codice": codice(vista["G2"]), "esito": "sbagliato", "testo": "x_max", "nota": ""},
        {"codice": codice(vista["G3"]), "esito": "corretto", "testo": "", "nota": "giusta, il ritaglio è stretto"},
        {"codice": codice(vista["G4"]), "esito": "sbagliato", "testo": "C$D", "nota": ""}])
    registrate, gia, rifiutate, restano = fatto or ([], [], [], None)
    risp, rif = risposte_di(lavoro), dict(rifiutate)
    g1, g2, g3, g4 = (riga_reg(reg, i) for i in ("G1", "G2", "G3", "G4"))
    esito("«È corretto» su una proposta la scrive nel registro con «correggi» a nome della persona, e fra le risposte e' "
          "una «giusta» senza la nota",
          (g3["prima"], g3["dopo"], g3["esito"], g3["chi"]) == ("AB", "A/B", "correggi", "Ada")
          and g3["commento"] == "correzione composta dalle letture dei giudici, approvata dalla persona"
          and (risp.get("G3", {}).get("esito"), risp.get("G3", {}).get("testo")) == ("giusta", "")
          and "stretto" not in reg.read_text(encoding="utf-8-sig") + str(risp), out[-1200:] + str(g3))
    esito("una rettifica con un simbolo della tabella entra in LaTeX a nome della persona",
          (g1["dopo"], g1["esito"], g1["chi"]) == (r"$\nu = 3$", "correggi", "Ada"), str(g1))
    esito("una rettifica che solo chi scrive a mano puo' scrivere resta nel commento della riga, che resta aperta",
          g4["esito"] == "" and g4["commento"].startswith("rettifica della persona, da scrivere nel .md a mano: «C$D»")
          and risp.get("G4", {}).get("esito") == "sbagliata", str(g4))
    voci, out_v = con_la_pagina(lavoro, pdf, "voci")
    esito("una rettifica che la persona puo' riscrivere non si registra: il perche' torna con la risposta, la voce resta "
          "senza risposta, e il controllo dopo lo dice sulla voce",
          "x_max" in rif.get(codice(vista["G2"]), "") and "torna al controllo dopo" in rif.get(codice(vista["G2"]), "")
          and "G2" not in risp and g2["esito"] == "" and g2["commento"] == "" and restano == [codice(vista["G2"])]
          and voci is not None and len(voci) == 1 and any("«x_max»" in a and "servono le graffe" in a
                                                          for a in voci[0]["avvisi"]), str(rifiutate) + str(voci))
    fatto, out = dalla_pagina(lavoro, pdf, [{"codice": codice(vista["G2"]), "esito": "sbagliato", "testo": "x[pedice max]",
                                             "nota": ""}])
    voci, _ = con_la_pagina(lavoro, pdf, "voci")
    esito("riscritta con il pedice a parole, la rettifica entra, e l'avviso non c'e' piu'",
          fatto is not None and len(fatto[0]) == 1 and riga_reg(reg, "G2")["dopo"] == "$x_{max}$" and voci == []
          and json.loads((lavoro / "doc" / "_raw" / "revisione-da-riscrivere.json").read_text(encoding="utf-8")) == [],
          out[-900:])

# Senza il nome di chi risponde, o con il registro cambiato dopo la pagina, ogni risposta della parte D si rifiuta e il
# registro resta byte per byte; domande stampa le voci che da_chiedere rende
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    vista = (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]
    stampate = da_chiedere(lavoro, pdf)
    esito("domande stampa le voci che da_chiedere rende, finestre comprese",
          stampate is not None and stampate == vista and all("finestre" in x for x in stampate), str(stampate)[:600])
    prima_reg = reg.read_bytes()
    fatto, out = dalla_pagina(lavoro, pdf, [{"codice": codice(vista[0]), "esito": "corretto", "testo": "", "nota": ""}], chi=" ")
    esito("senza il nome di chi risponde le risposte della parte D si rifiutano, e niente si scrive",
          fatto is not None and fatto[0] == [] and "manca il nome di chi risponde" in dict(fatto[2]).get(codice(vista[0]), "")
          and reg.read_bytes() == prima_reg and not risposte_di(lavoro), out[-600:])
    righe = [dict(r) for r in APERTE]
    righe[3].update(esito="ok", chi="Bea", commento="visto a mano")
    with open(reg, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    cambiato = reg.read_bytes()
    fatto, out = dalla_pagina(lavoro, pdf, [{"codice": codice(x), "esito": "corretto", "testo": "", "nota": ""}
                                            for x in vista])
    esito("con il registro cambiato dopo la pagina ogni risposta della parte D si rifiuta, con «rilancia prepara», e il "
          "registro resta byte per byte",
          fatto is not None and fatto[0] == [] and len(fatto[2]) == 4
          and all("rilancia prepara" in m for _, m in fatto[2]) and fatto[3] is None
          and reg.read_bytes() == cambiato and not risposte_di(lavoro), out[-900:])

# L'analogia e le voci della pagina: tre voci uguali, con le risposte giusta, giusta, sbagliata in quest'ordine, e poi
# tre giuste. Nessuna voce a cui la pagina risponde prende un esito «per analogia»
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    vista = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    fatto, out = dalla_pagina(lavoro, pdf, [
        {"codice": codice(vista["Q1"]), "esito": "corretto", "testo": "", "nota": ""},
        {"codice": codice(vista["Q2"]), "esito": "corretto", "testo": "", "nota": ""},
        {"codice": codice(vista["Q3"]), "esito": "sbagliato", "testo": "ν = 4", "nota": ""}])
    risp = risposte_di(lavoro)
    esito("giusta, giusta, sbagliata su tre voci uguali: la terza resta «sbagliata», e nessuna e' «per analogia»",
          fatto is not None and [risp.get(q, {}).get("esito") for q in ("Q1", "Q2", "Q3")] == ["giusta", "giusta", "sbagliata"]
          and all(r["chi"] == "Ada" for r in risp.values()) and "analogia" not in out
          and all(riga_reg(reg, q)["chi"] == "Ada" for q in ("Q1", "Q2", "Q3")), out[-1200:] + str(risp))
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI)
    vista = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    fatto, out = dalla_pagina(lavoro, pdf, [{"codice": codice(vista[q]), "esito": "corretto", "testo": "", "nota": ""}
                                            for q in ("Q1", "Q2", "Q3")])
    risp = risposte_di(lavoro)
    esito("tre giuste su tre voci uguali: ognuna porta il nome della persona, senza «per analogia»",
          fatto is not None and len(fatto[0]) == 3
          and [(risp.get(q, {}).get("esito"), risp.get(q, {}).get("chi")) for q in ("Q1", "Q2", "Q3")] == [("giusta", "Ada")] * 3
          and all(riga_reg(reg, q)["chi"] == "Ada" and riga_reg(reg, q)["esito"] == "correggi" for q in ("Q1", "Q2", "Q3"))
          and "analogia" not in out, out[-1200:] + str(risp))

# il pezzo che si cerca nel PDF non porta il numero dell'equazione, che nella pagina sta lontano dalla formula; quello che
# la persona legge lo porta staccato e fra parentesi; e due formule che differiscono solo per il numero non si vedono
# uguali
GUIDA_NUMERO = r"""
import json, sys, types
sys.stdout.reconfigure(encoding="utf-8")
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import revisione
a, b = "$$ E = mc^2 \\tag{2} $$", "$$ E = mc^2 \\tag{3} $$"
print(json.dumps([revisione.per_il_fuoco(a), revisione.per_chi_legge(a), revisione.come_si_vede(a) != revisione.come_si_vede(b),
                  revisione.per_chi_legge("$L_{\\infty} = 2.65$")], ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NUMERO, str(QUI)], capture_output=True, env=ambiente(t))
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    esito("il pezzo che si cerca nel PDF non porta il numero dell'equazione, quello che la persona legge lo porta staccato "
          "e fra parentesi, e due formule con un numero diverso non si vedono uguali",
          visto == ["E=mc2", "E=mc2 (2)", True, "L∞=2.65"],
          str(visto) + (r.stdout + r.stderr).decode("utf-8", "replace")[-800:])

# il ritaglio di una formula numerata: la formula a sinistra, il numero a destra della stessa riga, lontano. La riga
# rossa sta sotto il carattere che la correzione cambia, anche quando il numero e' piu' lungo del margine della zona
GUIDA_RITAGLIO_NUMERO = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import revisione
segni = []
class Img:
    size = (1000, 1000)
    def convert(self, *_): return self
    def crop(self, b): return self
    def paste(self, *a): pass
    def save(self, o): pass
    def load(self): return type("Bianco", (), {"__getitem__": lambda s, k: (255, 255, 255)})()
class Draw:
    def __init__(self, img): pass
    def rectangle(self, c, **k): pass
    def line(self, c, **k): segni.append(c)
pil = types.ModuleType("PIL"); idr = types.ModuleType("PIL.ImageDraw"); idr.Draw = Draw; pil.ImageDraw = idr
pil.Image = types.SimpleNamespace(new=lambda *a, **k: Img()); pil.ImageChops = types.SimpleNamespace(multiply=lambda a, b: a)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = idr
import verifica
B = chr(92)
def riga(testo, cy, base, x, w=0.008, alt=0.014, taglia=9.0):
    out = []
    for c in testo:
        if c != " ":
            out.append([c, cy, x, x + w, alt, base, taglia])
        x += w
    return out
class Pag:
    def __init__(self, cc, h):
        self.ch, self.cy, self.x0, self.x1, self.alt, self.base, self.taglia = (list(z) for z in zip(*cc))
        self.h = h
class Doc:
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: Img()),
                                     get_bbox=lambda: (0, 0, 600, 842))
CASI = {
    "numero corto": (riga("and the rate is", .30, 600, .10) + riga("q = hT", .33, 580, .40) + riga("(1.3a)", .33, 580, .85)
                     + riga("where h is the", .36, 560, .10), "$$ q = bT " + B + "tag{1.3a} $$", "$$ q = hT " + B + "tag{1.3a} $$"),
    "numero lungo": (riga("and the energy", .30, 600, .10) + riga("E = mc2", .33, 580, .40) + riga("(14.15)", .33, 580, .85)
                     + riga("where m is the", .36, 560, .10), "$$ E = mo^2 " + B + "tag{14.15} $$", "$$ E = mc^2 " + B + "tag{14.15} $$"),
}
out = {}
for nome, (cc, prima, dopo) in CASI.items():
    pg = Pag(cc, 842)
    verifica.Pagina = lambda doc, p, pg=pg: pg
    segni.clear()
    come = revisione.ritaglia(Doc(), {}, {"pagina": "1", "prima": prima, "dopo": dopo, "md": dopo, "pdf": ""}, None)
    su = [[pg.ch[k] for k in range(len(pg.ch)) if pg.x0[k] * 1000 >= xa - 1 and pg.x1[k] * 1000 <= xb + 1]
          for (xa, ya), (xb, yb) in segni]
    out[nome] = [come, su]
print(json.dumps(out))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RITAGLIO_NUMERO, str(QUI)], capture_output=True, env=ambiente(t))
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    esito("nel ritaglio di una formula numerata la riga rossa sta sotto il carattere che cambia, con il numero corto e con "
          "quello lungo", visto == {"numero corto": ["sul punto", [["h"]]], "numero lungo": ["sul punto", [["c"]]]},
          str(visto) + (r.stdout + r.stderr).decode("utf-8", "replace")[-800:])

# «È sbagliato, descrivo il problema senza riscrivere il testo» nella parte D: e' una «sbagliata» con le parole della
# persona. Su una proposta la descrizione entra nel commento della riga a suo nome, senza esito: la voce resta con la
# sua risposta, e il punto torna fra i punti aperti della parte A. Su una correzione gia' entrata il registro non
# cambia, come per ogni «sbagliata», e il messaggio dice come si annulla. Senza parole si rifiuta
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, reg, rc, out = con_proposte(t, PROPOSTE_D, righe=RIGHE_D, md=MD_D)
    f_md = lavoro / "doc" / "testo.md"
    vista = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    md_prima, f4_prima, f5_prima = f_md.read_bytes(), riga_reg(reg, "F4"), riga_reg(reg, "F5")
    in_d_prima = con_la_pagina(lavoro, pdf, "in_d")[0]
    fatto, out = dalla_pagina(lavoro, pdf, [
        {"codice": codice(vista["F2"]), "esito": "descritto", "testo": " la barra in più  all'inizio ", "nota": "vedi p. 2"},
        {"codice": codice(vista["F4"]), "esito": "descritto", "testo": "il numero è un altro", "nota": ""},
        {"codice": codice(vista["F5"]), "esito": "descritto", "testo": "  ", "nota": ""}])
    registrate, gia, rifiutate, restano = fatto or ([], [], [], None)
    risp, r2 = risposte_di(lavoro), riga_reg(reg, "F2")
    rif = dict(rifiutate)
    esito("nella parte D una descrizione su una proposta e' una «sbagliata» con le parole della persona, e la "
          "descrizione entra nel commento della riga a suo nome, senza esito; il .md non cambia",
          fatto is not None and risp.get("F2", {}).get("esito") == "sbagliata"
          and risp["F2"]["testo"] == "la persona descrive il problema, senza il testo giusto: la barra in più all'inizio"
                                     " — vedi p. 2"
          and (r2["esito"], r2["chi"], r2["prima"], r2["dopo"]) == ("", "", "", "")
          and r2["commento"].startswith("problema descritto da Ada il ")
          and r2["commento"].endswith(": la barra in più all'inizio") and f_md.read_bytes() == md_prima,
          out[-1500:] + str(r2))
    esito("…su una correzione gia' entrata il registro non cambia e il messaggio dice come si annulla; senza parole si "
          "rifiuta, e niente si scrive",
          risp.get("F4", {}).get("testo") == "la persona descrive il problema, senza il testo giusto: il numero è un altro"
          and riga_reg(reg, "F4") == f4_prima
          and any(c.startswith("r:F4:") and "revisione.py annulla" in m for c, m in registrate)
          and "senza la descrizione" in rif.get(codice(vista["F5"]), "") and "F5" not in risp
          and riga_reg(reg, "F5") == f5_prima, out[-1500:] + str(rifiutate))
    dopo = con_la_pagina(lavoro, pdf, "chiesto")
    in_d_dopo = con_la_pagina(lavoro, pdf, "in_d")[0]
    esito("dopo la descrizione le voci si leggono ancora, la voce descritta e' fra quelle con la risposta, e il suo "
          "punto esce dalla parte D e torna fra i punti aperti di A",
          dopo[0] is not None and "F2" not in [x["id"] for x in dopo[0][1]] and "F2" in (in_d_prima or [])
          and in_d_dopo is not None and "F2" not in in_d_dopo, dopo[1][-900:] + str(in_d_prima) + str(in_d_dopo))

    # la stessa descrizione ridata dopo un errore fra le due scritture - il registro scritto, la tabella delle risposte
    # no -, anche in un altro giorno: si registra, e la riga non si riscrive
    f_ris = lavoro / "doc" / "_raw" / "revisione-risposte.csv"
    f_ris.unlink()
    testo_reg = reg.read_text(encoding="utf-8-sig")
    ieri = testo_reg.replace(r2["commento"], "problema descritto da Ada il 2026-01-02: la barra in più all'inizio")
    reg.write_text(ieri, encoding="utf-8-sig", newline="")
    reg_prima = reg.read_bytes()
    fatto, out = dalla_pagina(lavoro, pdf, [{"codice": codice(vista["F2"]), "esito": "descritto",
                                             "testo": "la barra in più all'inizio", "nota": ""}])
    esito("la stessa descrizione ridata dopo un errore fra le due scritture, anche in un altro giorno, si registra fra "
          "le risposte e la riga del registro resta com'e'",
          fatto is not None and [c for c, _ in fatto[0]] == [codice(vista["F2"])] and fatto[2] == []
          and risposte_di(lavoro).get("F2", {}).get("esito") == "sbagliata" and reg.read_bytes() == reg_prima,
          out[-900:])

# una riga annullata che la persona ha poi descritto nella parte A porta la descrizione davanti all'annullamento: non
# e' una riga che revisione.py ha scritto, la sua proposta non diventa una voce D, e il punto resta in A
with tempfile.TemporaryDirectory() as t:
    righe = [dict(r) for r in RIGHE_D]
    righe[0].update(commento="problema descritto da Ada il 2026-12-08: la barra · annullato da Altra il 2026-01-01: "
                             "era sbagliato")
    lavoro, pdf, reg, rc, out = con_proposte(t, PROPOSTE_D, righe=righe, md=MD_D)
    voci_p, out_v = con_la_pagina(lavoro, pdf, "voci")
    in_d = con_la_pagina(lavoro, pdf, "in_d")[0]
    dice = {x["codice"].split(":")[1]: x.get("descrivo_dice", "") for x in voci_p or []}
    esito("una riga annullata e poi descritta nella parte A non diventa una voce D: resta fra i punti aperti di A",
          rc == 0 and voci_p is not None and "F1" not in dice and "F2" in dice and in_d is not None
          and "F1" not in in_d, out[-600:] + out_v[-900:] + str(in_d))
    esito("le voci D dicono che cosa fa una descrizione: su una proposta il punto resta aperto, una correzione gia' "
          "entrata resta nel .md finche' non la si annulla",
          "il punto resta aperto con la tua descrizione" in dice.get("F2", "") and "aperto" not in dice.get("F4", "x aperto")
          and "revisione.py annulla" in dice.get("F4", ""), str(dice))

# una frazione a parole resta una frazione, «numeratore/denominatore», con le parentesi dove un termine non e' un pezzo
# solo: accostati, «\frac{3}{2}» si leggerebbe «32», e la persona direbbe sbagliato un .md giusto. Una frazione a cui
# manca un argomento, e «\binom», restano come sono; la lettura per il confronto con il PDF non cambia
GUIDA_FRAZIONI = r"""
import json, sys, types
sys.stdout.reconfigure(encoding="utf-8")
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import revisione
casi = json.loads(sys.argv[2])
voce = {"prima": "$" + chr(92) + "frac{3}{2}$", "dopo": "$" + chr(92) + "frac{3}{4}$"}
voce.update(prima_leggibile=revisione.leggibile(voce["prima"]), dopo_leggibile=revisione.leggibile(voce["dopo"]))
B = chr(92)
def voce_di(prima):
    return {"prima": prima, "dopo": "$y$", "prima_leggibile": revisione.leggibile(prima), "dopo_leggibile": "y"}
diverse = [revisione.si_legge_come(voce_di("$" + B + p + "$"), x)
           for p, x in (("frac{1}{2x}", "1/2x"), ("frac{1}{2}x", "1/2x"), ("frac{1}{2x}", "1/(2x)"),
                        ("frac{a}{bc}", "a/bc"), ("frac{a}{b}c", "a/bc"))]
print(json.dumps([[revisione.leggibile(c) for c in casi], revisione.per_il_fuoco(casi[0]),
                  [revisione.si_legge_come(voce, x, q) for x, q in (("3/2", "prima"), ("32", "prima"),
                                                                    ("3/4", "dopo"), ("3/2", "dopo"))], diverse],
                 ensure_ascii=False))
"""
CASI_FRAZIONI = [r"$a_1 = a_3 = 0, a_2 = \frac{3}{2}$ and $a_{4}=-\frac{1}{2}$", r"$\frac{a+b}{2}$",
                 r"$\dfrac{x_{1}}{\dot{m}}$", r"$\tfrac{1.5}{T^{2}}$", r"$\cfrac{1}{\frac{a}{b}}$", r"$\frac32$",
                 r"$\frac{\partial u}{\partial y}$", r"$\frac{3}{2$", r"$\frac{3}$", r"$\binom{3}{2}$",
                 r"$\frac{1}{2x}$", r"$\frac{1}{2}x$", r"$\frac{a}{bc}$", r"$\frac{a}{b}c$", r"$2\frac{1}{2}$",
                 r"$\frac{21}{2}$", r"$\frac{1}{2}3$", r"$\frac{1}{23}$", r"$x\frac{1}{2}$"]
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FRAZIONI, str(QUI), json.dumps(CASI_FRAZIONI)],
                   capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    fraz = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    fraz = [[], "", [], []]
esito("una frazione a parole e' «numeratore/denominatore», con le parentesi dove un termine non e' un pezzo solo, anche "
      "una dentro l'altra; senza un argomento, o «\binom», resta com'era",
      fraz[0] == ["a[pedice 1] = a[pedice 3] = 0, a[pedice 2] = 3/2 and a[pedice 4]=-1/2", "(a+b)/2",
                  "(x[pedice 1])/(m[punto sopra])", "1.5/(T[apice 2])", "1/(a/b)", "3/2", "(∂ u)/(∂ y)", "32", "3", "32",
                  "1/(2x)", "1/2x", "a/(bc)", "a/bc", "2(1/2)", "21/2", "(1/2)3", "1/23", "x1/2"],
      str(fraz) + (r.stdout + r.stderr).decode("utf-8", "replace")[-800:])
esito("la lettura per il confronto con il PDF non cambia: la frazione vi resta accostata; e il testo «3/2» si legge "
      "come la formula con la frazione tre mezzi, «32» no",
      "/" not in fraz[1] and "32" in fraz[1] and fraz[2] == [True, False, True, False], str(fraz[1:]))
esito("un numeratore o un denominatore di piu' pezzi va fra parentesi, e una frazione fra due cifre anche: uno su 2x e la "
      "meta' di x, a su bc e a su b per c, non si leggono uguali, ne' a parole ne' nel testo che la persona scrive",
      fraz[3] == [False, True, True, False, True], str(fraz[3]))

# una proposta del lettore delle formule non e' una correzione dei giudici: la scritta sopra la proposta lo dice, con le
# parole della persona che il commento porta, nella pagina e nella finestra; quelle dei giudici restano com'erano
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    pdf, reg, md = documento(lavoro, righe=[dict(r) for r in RIGHE_D], md=MD_D)
    DELLE_FORMULE = "proposta dell'agent delle formule, dal testo che la persona legge al posto di «x_2»: «x_3»"
    with open(reg.parent / "proposte-giudici.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI_P, delimiter=";")
        w.writeheader()
        w.writerows([{"id": "F1", "prima": "AB", "dopo": "A/B", "commento": COMPOSTA, "quando": "2026-01-01"},
                     {"id": "F6", "prima": "$x_{2}$", "dopo": "$x_{3}$", "commento": DELLE_FORMULE,
                      "quando": "2026-01-01"}])
    rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
    voci_p = {x["codice"].split(":")[1]: x for x in con_la_pagina(lavoro, pdf, "voci")[0] or []}
    chiesto = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    attesa = ("Proposta del lettore delle formule, dal testo che la persona legge al posto di «x_2»: «x_3». Lo cambia "
              "in:")
    domanda_f = str((chiesto.get("F6", {}).get("finestre") or [{}])[0].get("domanda"))
    domanda_g = str((chiesto.get("F1", {}).get("finestre") or [{}])[0].get("domanda"))
    esito("la voce di una proposta del lettore delle formule lo dice sopra la proposta, con le parole della persona, "
          "nella pagina e nella finestra; quella dei giudici resta «La correzione proposta lo cambia in:»",
          rc == 0 and voci_p.get("F6", {}).get("etichetta_proposta") == attesa and attesa in domanda_f
          and voci_p.get("F1", {}).get("etichetta_proposta") == "La correzione proposta lo cambia in:"
          and "La correzione proposta lo cambia in:" in domanda_g and "lettore delle formule" not in domanda_g
          and all(x["parte"] == "D · correzioni da confermare" for x in voci_p.values()),
          out[-600:] + str(voci_p.get("F6")) + domanda_f)

# una riga aperta con la sola descrizione che controllo.py leggi ha scritto nella parte A, e una proposta dei giudici:
# e' una voce D a cui si risponde. «È corretto» approva la proposta, un altro testo e' la rettifica, una descrizione
# nuova si aggiunge; le descrizioni di prima restano in coda al commento, e la voce risulta con la sua risposta
DESCR_A = "problema descritto da Bea il 2026-12-01: la barra"
with tempfile.TemporaryDirectory() as t:
    righe = [dict(r) for r in RIGHE_D]
    for k in (0, 1, 5):
        righe[k].update(commento=DESCR_A)
    lavoro, pdf, reg, rc, out = con_proposte(t, PROPOSTE_D, righe=righe, md=MD_D)
    vista = {x["id"]: x for x in (con_la_pagina(lavoro, pdf, "chiesto")[0] or [[], []])[1]}
    fatto, out = dalla_pagina(lavoro, pdf, [
        {"codice": codice(vista.get("F1", {"id": "F1", "impronta": "x"})), "esito": "corretto", "testo": "", "nota": ""},
        {"codice": codice(vista.get("F2", {"id": "F2", "impronta": "x"})), "esito": "descritto",
         "testo": "un altro problema", "nota": ""},
        {"codice": codice(vista.get("F6", {"id": "F6", "impronta": "x"})), "esito": "sbagliato", "testo": "x[apice 2]",
         "nota": ""}])
    r1, r2, r6 = riga_reg(reg, "F1"), riga_reg(reg, "F2"), riga_reg(reg, "F6")
    dopo = con_la_pagina(lavoro, pdf, "chiesto")
    esito("una riga con la sola descrizione scritta nella parte A e una proposta dei giudici e' una voce D a cui si "
          "risponde: «È corretto» approva la proposta, un altro testo e' la rettifica, una descrizione si aggiunge; "
          "niente si rifiuta, e le descrizioni di prima restano in coda al commento",
          {"F1", "F2", "F6"} <= set(vista) and fatto is not None and fatto[2] == [] and len(fatto[0]) == 3
          and (r1["esito"], r1["prima"], r1["dopo"], r1["chi"]) == ("correggi", "AB", "A/B", "Ada")
          and r1["commento"] == "correzione composta dalle letture dei giudici, approvata dalla persona · " + DESCR_A
          and (r6["esito"], r6["dopo"]) == ("correggi", "$x^{2}$")
          and r6["commento"] == "rettifica della persona alla correzione composta dalle letture dei giudici · " + DESCR_A
          and r2["esito"] == "" and r2["commento"].startswith("problema descritto da Ada il ")
          and r2["commento"].endswith(": un altro problema · " + DESCR_A), out[-1500:] + str(r1) + str(r2) + str(r6))
    esito("…e dopo le voci si leggono ancora, e le tre hanno la loro risposta",
          dopo[0] is not None and not {"F1", "F2", "F6"} & {x["id"] for x in dopo[0][1]}, dopo[1][-900:])

# l'etichetta di una proposta del lettore delle formule quando il .md porta gia' il testo proposto
GUIDA_ETICHETTA = r"""
import json, sys, types
sys.stdout.reconfigure(encoding="utf-8")
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import revisione
c = "proposta dell'agent delle formule, dalle descrizioni della persona: Ada: «la barra»"
print(json.dumps([revisione.come_si_dice({"tipo": "proposta", "nel_md": x, "commento": k})["etichetta_proposta"]
                  for x, k in (("dentro", c), ("dentro", "dei giudici"), ("fuori", c))], ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ETICHETTA, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    etichette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    etichette = []
esito("dove il .md porta gia' il testo proposto, la scritta di una proposta del lettore delle formule lo dice con le "
      "parole della persona; quella dei giudici resta com'era",
      etichette == ["Il .md porta già il testo che propone il lettore delle formule, dalle descrizioni della persona: "
                    "Ada: «la barra»:", "Il .md porta già il testo della correzione proposta:",
                    "Proposta del lettore delle formule, dalle descrizioni della persona: Ada: «la barra». Lo cambia in:"],
      str(etichette) + (r.stdout + r.stderr).decode("utf-8", "replace")[-600:])

# una voce uguale alle altre la cui riga porta la descrizione di un problema, come la scrive controllo.py leggi: due
# «giusta» sulle altre non la chiudono per analogia, perche' nessuno l'ha vista; resta alla persona, con la descrizione
DESCR_Q = "problema descritto da Bea il 2026-12-01: la v non e' una v"
with tempfile.TemporaryDirectory() as t:
    righe = [dict(r) for r in APERTE]
    righe[2].update(commento=DESCR_Q)
    lavoro, pdf, reg, rc, out = con_proposte(t, UGUALI, righe=righe)
    voci = da_chiedere(lavoro, pdf) or []
    rc1, out1 = rispondi(lavoro, pdf, voci[0], "giusta", None) if len(voci) == 4 else (1, "")
    rc, out = rispondi(lavoro, pdf, voci[1], "giusta", None) if len(voci) == 4 else (1, "")
    r3 = riga_reg(reg, "Q3")
    resta = da_chiedere(lavoro, pdf)
    esito("due «giusta» su tre voci uguali non chiudono per analogia la terza, se la sua riga porta la descrizione di "
          "un problema: resta alla persona, senza esito e con la descrizione, e il programma lo dice",
          [v["id"] for v in voci] == ["Q1", "Q2", "Q3", "Q4"] and rc1 == 0 and rc == 0 and "per analogia" not in out
          and "restano alla persona, perche' la riga porta la descrizione di un problema: R.3" in out
          and (r3["esito"], r3["chi"], r3["dopo"], r3["commento"]) == ("", "", "", DESCR_Q)
          and riga_reg(reg, "Q2")["esito"] == "correggi" and resta is not None
          and [v["id"] for v in resta] == ["Q3", "Q4"], out1 + out + str(r3) + str(resta))

# la riga di un punto che la verifica non ha piu', con la sola descrizione di una persona nel commento: come la stessa
# riga senza commento, non e' una voce, e prepara la dice fra le proposte di un punto che non c'e' piu'
for stato_storia in ("chiuso", "corretto"):
    with tempfile.TemporaryDirectory() as t:
        con_stato = ["id", "stato"] + CAMPI[1:]
        lavoro, pdf, reg = con_il_registro(t, [dict(APERTE[0], stato=stato_storia, commento=DESCR_Q),
                                               dict(APERTE[1], stato="aperto")], DUE, MD_TESTO, campi=con_stato)
        rc, out = lancia(lavoro, "prepara", pdf, "--senza-ritagli")
        voci = da_chiedere(lavoro, pdf) or []
        esito(f"una riga di storia («{stato_storia}») con la sola descrizione di una persona non e' una voce, come la "
              f"stessa riga senza commento, e prepara la dice di un punto che non c'e' piu'",
              rc == 0 and [v["id"] for v in voci] == ["Q2"] and "1 proposte non si mostrano" in out
              and "non c'e' piu' nella verifica: Q1" in out and riga_reg(reg, "Q1")["commento"] == DESCR_Q,
              out + str([v["id"] for v in voci]))

print(f"PROVE DI REVISIONE: {sum(ESITI)} su {len(ESITI)} passate", flush=True)
sys.exit(0 if all(ESITI) else 1)

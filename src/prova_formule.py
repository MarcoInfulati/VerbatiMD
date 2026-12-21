#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di formule.py: che cosa entra nella coda delle formule, che cosa vede l'agent, quali formule riscritte
diventano una proposta, e che la proposta arriva alla persona per la strada delle proposte dei giudici.

Perche' esiste. Cio' che l'agent delle formule scrive e' il testo di un lettore, non una prova: se entrasse nel .md
da solo, o se una formula con una cifra inventata, un LaTeX che non si chiude o un recinto di codice arrivasse alla
persona come proposta, o se la proposta cadesse su una formula che la persona non ha indicato, il documento
porterebbe un testo che nessuno ha controllato. Ogni prova prepara in una cartella temporanea un documento con il
.md, il registro, il campione e il file del controllo, lancia formule.py in un processo, e guarda la coda, la
consegna, il file delle proposte, il registro, e che il .md sia rimasto byte per byte. Una prova fa leggere le
proposte a revisione.py, e fa approvare la formula alla persona: la riga del registro deve portare la correzione a suo
nome. I controlli di una formula riscritta si provano anche uno per uno, sulla funzione che li fa.

Uso:  python -I prova_formule.py        esce con 1 se una prova non passa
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
sys.path.insert(0, str(QUI))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import formule  # noqa: E402
import persona  # noqa: E402

ESITI = []
A = chr(10)
CAMPI = ["id", "stato", "tipo", "pagina", "riga", "md", "prima", "dopo", "esito", "chi", "quando", "commento"]
CAMPI_CAM = ["id", "tipo", "pagina", "riga", "nel_md", "esito", "chi", "quando", "commento"]
FRASE = "It is verified that $a_{1} = 0$, $a_{2} = 32$ and $a_{4} = -12$, in which case"
MD = A.join([
    "The flux is $q_{1}$ here.",          # 1
    "",                                   # 2
    "$$",                                 # 3
    r"Re^{32} = \frac {a}{b} \tag{1.2}",  # 4
    "$$",                                 # 5
    "",                                   # 6
    "and $x$ then $y$ end.",              # 7
    "$z_{1}$ here.",                      # 8
    "",                                   # 9
    FRASE,                                # 10
    "",                                   # 11
    "plain words only.",                  # 12
    "",                                   # 13
    "twice $w_{0}$ and",                  # 14
    "",                                   # 15
    "again $w_{0}$ end.",                 # 16
    ""])
BLOCCO = "$$" + A + r"Re^{32} = \frac {a}{b} \tag{1.2}" + A + "$$"
DI_BEA = persona.commento_descritto("Bea", "2026-01-02", "l'esponente è la frazione 3/2")
DI_ADA = persona.commento_descritto("Ada", "2026-01-01", "manca la b al denominatore")
DESCRIZIONI = DI_BEA + persona.TRA_I_COMMENTI + DI_ADA
RIGHE = [
    {"id": "P1", "stato": "aperto", "tipo": "formula", "pagina": "1", "riga": "3", "md": "Re32=ab1.2", "commento": DESCRIZIONI},
    {"id": "P2", "stato": "aperto", "tipo": "formula in linea", "pagina": "1", "riga": "1", "md": "is q1 here"},
    {"id": "P3", "stato": "aperto", "tipo": "formula in linea", "pagina": "1", "riga": "7", "md": "and x then",
     "commento": persona.commento_descritto("Ada", "2026-01-01", "la x è una chi")},
    {"id": "P4", "stato": "aperto", "tipo": "testo", "pagina": "1", "riga": "12", "md": "plain words",
     "commento": persona.commento_descritto("Ada", "2026-01-01", "manca una parola")},
    {"id": "P5", "stato": "aperto", "tipo": "formula", "pagina": "1", "riga": "3", "md": "x", "esito": "ok", "chi": "Ada"},
    {"id": "P6", "stato": "aperto", "tipo": "formula in linea", "pagina": "1", "riga": "14", "md": "twice w0",
     "commento": persona.commento_descritto("Ada", "2026-01-01", "il pedice è una o")},
]
CAMPIONE = [
    {"id": "K1", "tipo": "frase", "pagina": "1", "riga": "10", "nel_md": FRASE, "esito": "", "chi": "", "quando": "",
     "commento": persona.DA_RICHIEDERE + "la frase porta una formula; risposta di prima: sbagliato: It is verified "
                 "that a[pedice 1] = 0, a[pedice 2] = 3/2 and a[pedice 4] = -1/2, in which case"},
    {"id": "K2", "tipo": "formula", "pagina": "1", "riga": "3", "nel_md": BLOCCO, "esito": "errore", "chi": "Ada",
     "commento": "descritto: l'esponente è 3/2"},
]
CONTROLLO = ("# Controllo" + A + A + "## A — punti aperti" + A + A
             + "### A.1 — p. 1 [p:P2]" + A + A + "testo" + A + A + "**Risposta:** sbagliato: «q1» → «q[pedice 2]»" + A + A
             + "### A.2 — p. 1 [p:P1]" + A + A + "testo" + A + A + "**Risposta:** descritto: l'esponente è la frazione 3/2" + A)


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[-1500:], flush=True)


def ambiente(lavoro):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env["VERBATIMD_LAVORO"] = str(lavoro)
    return env


def scrivi(f, campi, righe):
    with open(f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
        w.writeheader()
        w.writerows(righe)


def leggi(f):
    with open(f, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h, delimiter=";"))


def documento(lavoro, righe=RIGHE, senza_ritagli=(), md=MD):
    cart = lavoro / "doc"
    raw = cart / "_raw"
    (raw / "verifica-ritagli").mkdir(parents=True)
    (raw / "campione-ritagli").mkdir()
    scrivi(raw / "registro.csv", CAMPI, righe)
    scrivi(raw / "campione.csv", CAMPI_CAM, CAMPIONE)
    (cart / "testo.md").write_text(md, encoding="utf-8", newline=A)
    for r in righe:
        if r["id"] not in senza_ritagli:
            (raw / "verifica-ritagli" / f"{r['id']}.png").write_bytes(b"png")
    for r in CAMPIONE:
        (raw / "campione-ritagli" / f"{r['id']}.png").write_bytes(b"png")
    (lavoro / "controllo-doc.md").write_text(CONTROLLO, encoding="utf-8", newline=A)
    return cart / "articolo.pdf"


def lancia(lavoro, *argomenti, programma="formule.py"):
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / programma), *[str(a) for a in argomenti]],
                       capture_output=True, env=ambiente(lavoro))
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def coda(pdf):
    return {r["id"]: r for r in
            json.loads((pdf.parent / "_raw" / "formule-richieste.json").read_text(encoding="utf-8"))["richieste"]}


def pronta(t, **kw):
    """Un documento con la coda raccolta e la consegna scritta: il lavoro, il PDF, la cartella, i codici per punto."""
    lavoro = Path(t).resolve()  # la forma lunga del percorso: quella che il programma scrive
    pdf = documento(lavoro, **kw)
    lancia(lavoro, "raccogli", pdf)
    cartella = lavoro / "_controllo" / "formule-doc-1"
    lancia(lavoro, "prepara", cartella, pdf)
    codici = {}
    if (cartella / "elenco.json").exists():
        per_chiave = {r["chiave"]: k for k, r in coda(pdf).items()}
        codici = {per_chiave[v["chiave"]]: v["codice"]
                  for v in json.loads((cartella / "elenco.json").read_text(encoding="utf-8"))["voci"]}
    return lavoro, pdf, cartella, codici


def consegna(t, risposte, **kw):
    """Come pronta, con le risposte dell'agent scritte e applica lanciato."""
    lavoro, pdf, cartella, codici = pronta(t, **kw)
    md_prima = (pdf.parent / "testo.md").read_bytes()
    (cartella / "risposte.txt").write_text(
        "".join(f"=== {codici[k]}{A}{v}{A}" for k, v in risposte.items() if k in codici), encoding="utf-8")
    rc, out = lancia(lavoro, "applica", cartella)
    return {"lavoro": lavoro, "pdf": pdf, "cartella": cartella, "rc": rc, "out": out,
            "md_intatto": (pdf.parent / "testo.md").read_bytes() == md_prima}


BUONE = {"P1": r"Re^{3/2} = \frac {a}{b}", "P2": "q_{2}"}

# ---- la coda e la consegna
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t).resolve()  # la forma lunga del percorso: quella che il programma scrive
    pdf = documento(lavoro)
    rc, out = lancia(lavoro, "raccogli", pdf)
    q = coda(pdf) if rc == 0 else {}
    esito("nella coda entrano il punto di formula descritto e quello con il testo che il programma non ha scritto; un "
          "punto di testo, un punto chiuso e le voci del campione, anche con una formula, no",
          rc == 0 and {k for k, r in q.items() if r["stato"] == "da chiedere"} == {"P1", "P2"}
          and not {"P4", "P5", "K1", "K2"} & set(q) and "nuove richieste: 2" in out, out + str(q))
    esito("la formula a parte e' il blocco intero con i suoi «$$», quella in linea la formula con i suoi «$»; della "
          "persona entrano tutte le descrizioni che la riga porta, lette come persona.py le scrive",
          bool(q) and q["P1"]["prima"] == BLOCCO and q["P1"]["forma"] == "a parte"
          and q["P1"]["parole"] == {"tipo": "descrizione", "descrizioni": [
              {"chi": "Bea", "testo": "l'esponente è la frazione 3/2"}, {"chi": "Ada", "testo": "manca la b al denominatore"}]}
          and q["P2"]["prima"] == "$q_{1}$" and q["P2"]["parole"] == {"tipo": "testo", "pezzo": "q1", "testo": "q[pedice 2]"},
          str(q))
    esito("una riga con due formule in linea non si chiede, e non si ripiega sulla formula della riga dopo: la "
          "richiesta resta alla persona con la ragione",
          bool(q) and q["P3"]["stato"] == "respinta" and "2 formule in linea" in q["P3"]["motivo"]
          and q["P3"]["prima"] == "" and "punto P3: resta alla persona" in out, out + str(q.get("P3")))
    esito("una formula in linea che il .md porta due volte non si chiede: la ragione e' quella vera, e l'agent non "
          "lavora per niente",
          bool(q) and q["P6"]["stato"] == "respinta" and "piu' di una volta" in q["P6"]["motivo"]
          and "punto P6: resta alla persona" in out, out + str(q.get("P6")))
    rc2, out2 = lancia(lavoro, "raccogli", pdf)
    esito("raccogliere due volte non raddoppia la coda", rc2 == 0 and "nuove richieste: 0" in out2 and len(coda(pdf)) == 4,
          out2)
    cartella = lavoro / "_controllo" / "formule-doc-1"
    rc3, out3 = lancia(lavoro, "prepara", cartella, pdf)
    testo = (cartella / "richieste.md").read_text(encoding="utf-8") if (cartella / "richieste.md").exists() else ""
    esito("la consegna porta, per ogni richiesta, il ritaglio, la formula senza i «$» e senza il numero "
          "dell'equazione, rientrata e senza un recinto di codice, e tutte le parole della persona; dice dove "
          "scrivere, e la coda segna le richieste chieste",
          rc3 == 0 and "richieste: 2" in out3 and testo.count("## F000") == 2 and "```" not in testo
          and A + r"    Re^{32} = \frac {a}{b}" + A in testo and r"\tag{1.2}" not in testo
          and "«l'esponente è la frazione 3/2»" in testo and "«manca la b al denominatore»" in testo
          and "al posto di «q1», legge sulla pagina: «q[pedice 2]»" in testo
          and str(cartella / "risposte.txt") in testo and str(pdf.parent / "_raw" / "verifica-ritagli" / "P1.png") in testo
          and all(coda(pdf)[k]["stato"] == "chiesta" for k in ("P1", "P2")), out3 + testo)
    rc4, out4 = lancia(lavoro, "prepara", lavoro / "_controllo" / "formule-doc-2", pdf)
    esito("senza richieste da chiedere la consegna non nasce, e una richiesta chiesta da poco, con la sua consegna sul "
          "disco, non si chiede di nuovo",
          rc4 == 0 and "richieste: 0" in out4 and not (lavoro / "_controllo" / "formule-doc-2").exists(), out4)
    # una richiesta chiesta e mai applicata: la consegna sparita, o piu' vecchia della scadenza
    (cartella / "richieste.md").unlink()
    rc5, out5 = lancia(lavoro, "prepara", lavoro / "_controllo" / "formule-doc-3", pdf)
    esito("una richiesta rimasta «chiesta» senza la sua consegna sul disco torna da chiedere",
          rc5 == 0 and "richieste: 2" in out5 and coda(pdf)["P1"]["consegna"].endswith("formule-doc-3"), out5)
    f_coda = pdf.parent / "_raw" / "formule-richieste.json"
    dati = json.loads(f_coda.read_text(encoding="utf-8"))
    vecchia = (datetime.datetime.now() - datetime.timedelta(hours=formule.SCADENZA_ORE + 1)).isoformat(timespec="seconds")
    for r in dati["richieste"]:
        if r["id"] == "P1":
            r["chiesta_il"] = vecchia
    f_coda.write_text(json.dumps(dati), encoding="utf-8")
    rc6, out6 = lancia(lavoro, "prepara", lavoro / "_controllo" / "formule-doc-4", pdf)
    esito("una richiesta rimasta «chiesta» oltre la scadenza torna da chiedere, e quella fresca no",
          rc6 == 0 and "richieste: 1" in out6 and coda(pdf)["P1"]["consegna"].endswith("formule-doc-4")
          and coda(pdf)["P2"]["consegna"].endswith("formule-doc-3"), out6)
    f_coda.write_text("{non e' json", encoding="utf-8")
    rc7, out7 = lancia(lavoro, "raccogli", pdf)
    esito("una coda che non si legge ferma: riscritta da capo chiederebbe di nuovo cio' che la persona ha gia' visto",
          rc7 != 0 and "non si legge" in out7 and f_coda.read_text(encoding="utf-8") == "{non e' json", out7)

with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t).resolve()  # la forma lunga del percorso: quella che il programma scrive
    pdf = documento(lavoro, senza_ritagli=("P1",))
    rc, out = lancia(lavoro, "raccogli", pdf)
    q = coda(pdf)
    esito("senza il ritaglio la richiesta non parte: l'agent non riscrive cio' che non vede",
          rc == 0 and q["P1"]["stato"] == "respinta" and "ritaglio" in q["P1"]["motivo"], out)

with tempfile.TemporaryDirectory() as t:
    righe = [dict(r) for r in RIGHE]
    righe[0]["commento"] = DI_BEA + persona.TRA_I_COMMENTI + "annullato da Bea: la chiusura non valeva"
    lavoro = Path(t).resolve()  # la forma lunga del percorso: quella che il programma scrive
    pdf = documento(lavoro, righe=righe)
    rc, out = lancia(lavoro, "raccogli", pdf)
    q = coda(pdf)
    esito("una riga che porta un altro commento oltre alle descrizioni non si chiede: la persona non potrebbe "
          "approvare la proposta",
          rc == 0 and q["P1"]["stato"] == "respinta" and "altro commento" in q["P1"]["motivo"], out)

# ---- la formula alla riga del punto
R = MD.split(A)
esito("la riga del «$$» che apre, quella del LaTeX, quella del «$$» che chiude e la riga vuota subito sopra indicano "
      "la stessa formula a parte; la riga vuota sotto, e una riga senza formule, nessuna",
      all(formule.formula_alla_riga(R, n) == ("a parte", BLOCCO) for n in (2, 3, 4, 5))
      and isinstance(formule.formula_alla_riga(R, 6), str) and isinstance(formule.formula_alla_riga(R, 12), str)
      and isinstance(formule.formula_alla_riga(R, 99), str) and formule.formula_alla_riga(R, 8) == ("in linea", "$z_{1}$"),
      [formule.formula_alla_riga(R, n) for n in (2, 3, 4, 5, 6, 8, 12, 99)])

# ---- le risposte buone: una proposta per punto, il numero dell'equazione al suo posto, il .md intatto
with tempfile.TemporaryDirectory() as t:
    c = consegna(t, BUONE)
    f_prop = c["pdf"].parent / "_raw" / "proposte-giudici.csv"
    prop = {r["id"]: r for r in leggi(f_prop)} if f_prop.exists() else {}
    reg = {r["id"]: r for r in leggi(c["pdf"].parent / "_raw" / "registro.csv")}
    esito("le formule riscritte bene diventano proposte: «Re^{32}» diventa «Re^{3/2}» con la frazione al suo posto e "
          "il numero dell'equazione com'era, con il suo spazio, e il .md resta byte per byte",
          c["rc"] == 0 and c["md_intatto"] and set(prop) == {"P1", "P2"} and prop["P1"]["prima"] == BLOCCO
          and prop["P1"]["dopo"] == "$$" + A + r"Re^{3/2} = \frac {a}{b} \tag{1.2}" + A + "$$"
          and prop["P2"]["prima"] == "$q_{1}$" and prop["P2"]["dopo"] == "$q_{2}$"
          and "proposte: 2, respinte: 0" in c["out"], c["out"] + str(prop))
    esito("il commento della proposta dice la prova, l'agent delle formule, e porta tutte le descrizioni della "
          "persona: nessuna si perde",
          bool(prop) and prop["P1"]["commento"] == "proposta dell'agent delle formule, dalle descrizioni della persona: "
          "Bea: «l'esponente è la frazione 3/2»; Ada: «manca la b al denominatore»"
          and "al posto di «q1»: «q[pedice 2]»" in prop["P2"]["commento"], str(prop))
    esito("le descrizioni escono dal commento della riga del registro, che torna aperta alla risposta della persona; "
          "l'esito resta vuoto, e le altre righe non cambiano",
          reg["P1"]["commento"] == "" and reg["P1"]["esito"] == "" and reg["P3"]["commento"].startswith(persona.DESCRITTO)
          and reg["P5"]["esito"] == "ok", str(reg))
    # la persona vede la proposta nella revisione, e la approva: la correzione entra nel registro a suo nome
    rc, out = lancia(c["lavoro"], "prepara", c["pdf"], "--senza-ritagli", programma="revisione.py")
    rc2, out2 = lancia(c["lavoro"], "domande", c["pdf"], programma="revisione.py")
    try:
        voci = json.loads(out2)["senza_risposta"]
    except (ValueError, KeyError):
        voci = []
    v1 = next((v for v in voci if v["id"] == "P1"), None)
    esito("revisione.py mette le due proposte davanti alla persona, come proposte da approvare",
          rc == 0 and rc2 == 0 and {v["id"] for v in voci} == {"P1", "P2"} and v1 is not None and v1["tipo"] == "proposta",
          out + out2)
    if v1:
        rc3, out3 = lancia(c["lavoro"], "rispondi", c["pdf"], "--id", "P1", "--impronta", v1["impronta"], "--esito",
                           "giusta", "--chi", "Ada", programma="revisione.py")
        reg = {r["id"]: r for r in leggi(c["pdf"].parent / "_raw" / "registro.csv")}
        esito("al si' della persona la riga del registro porta la formula nuova, con «correggi» a suo nome; il .md lo "
              "cambia poi la verifica, non questo programma",
              rc3 == 0 and reg["P1"]["esito"] == "correggi" and reg["P1"]["chi"] == "Ada"
              and reg["P1"]["prima"] == BLOCCO and r"Re^{3/2}" in reg["P1"]["dopo"]
              and (c["pdf"].parent / "testo.md").read_text(encoding="utf-8") == MD, out3 + str(reg["P1"]))
    else:
        esito("al si' della persona la riga del registro porta la formula nuova", False, out + out2)

# ---- le risposte che non diventano una proposta, sulla funzione che le giudica
RICHIESTA = {"forma": "a parte", "prima": BLOCCO,
             "parole": {"tipo": "descrizione", "descrizioni": [{"chi": "Bea", "testo": "l'esponente è la frazione 3/2"}]}}
IN_LINEA = {"forma": "in linea", "prima": "$q_{1}$", "parole": {"tipo": "testo", "pezzo": "q1", "testo": "q[pedice 2]"}}
T3 = chr(96) * 3
CATTIVE = [
    ("una graffa che resta aperta", RICHIESTA, r"Re^{3/2 = \frac {a}{b}", "resta aperta"),
    ("una graffa che si chiude senza essersi aperta", RICHIESTA, r"Re^{3/2}} = \frac {a}{b}", "senza essersi aperta"),
    ("i «\\left» senza i «\\right»", RICHIESTA, r"\left( Re^{3/2} = \frac {a}{b}", "non sono in pari"),
    ("un ambiente che non si chiude", RICHIESTA, r"\begin{array}{l} Re^{3/2} = \frac {a}{b}", "un ambiente non si chiude"),
    ("una barra rovescia in fondo", RICHIESTA, r"Re^{3/2} = \frac {a}{b} " + chr(92), "barra rovescia"),
    ("una cifra che ne' la formula ne' la persona portano", RICHIESTA, r"Re^{3/2} = \frac {a}{7b}", "cifre"),
    ("una cifra che sta solo nel numero dell'equazione", RICHIESTA, r"Re^{3/2} = \frac {a}{b} + 1", "cifre"),
    ("la formula di prima", RICHIESTA, r"Re^{32}  =  \frac {a}{b}", "quella di prima"),
    ("una formula con un «$»", RICHIESTA, r"Re^{3/2}$ and $b", "porta un «$»"),
    ("una formula con un numero d'equazione", RICHIESTA, r"Re^{3/2} = \frac {a}{b} \tag{1.3}", "numero d'equazione"),
    ("una formula in un recinto di codice", RICHIESTA, T3 + A + r"Re^{3/2} = \frac {a}{b}" + A + T3, "recinto di codice"),
    ("una formula in un recinto con il nome del linguaggio", RICHIESTA, T3 + "latex" + A + r"Re^{3/2} = \frac {a}{b}" + A + T3,
     "recinto di codice"),
    ("una formula con una riga vuota in mezzo", RICHIESTA, r"Re^{3/2}" + A + A + r"= \frac {a}{b}", "riga vuota"),
    ("una formula in linea su piu' righe", IN_LINEA, "q_{2}" + A + "+ b", "piu' righe"),
    ("una risposta «NON LEGGO»", RICHIESTA, "NON LEGGO: l'immagine e' tagliata", "non legge la formula"),
    ("una risposta vuota", RICHIESTA, "  " + A, "non ha scritto niente"),
]
for nome, richiesta, scritto, atteso in CATTIVE:
    dopo, perche = formule.giudica(richiesta, scritto)
    esito(f"{nome} non diventa una proposta, e la ragione lo dice", dopo is None and atteso in perche, f"{dopo!r} {perche}")
esito("una barra rovescia doppia in fondo, che in un ambiente manda a capo, non ferma; e una formula buona passa",
      formule.si_chiude(r"a \\") == "" and formule.giudica(RICHIESTA, BUONE["P1"])[0] is not None
      and formule.giudica(IN_LINEA, "q_{2}") == ("$q_{2}$", ""), formule.si_chiude(r"a \\"))

# ---- le stesse, per la strada intera: il punto resta alla persona con le sue descrizioni, e l'altra proposta entra
with tempfile.TemporaryDirectory() as t:
    c = consegna(t, {"P1": T3 + A + r"Re^{3/2} = \frac {a}{b}" + A + T3, "P2": "q_{2}"})
    f_prop = c["pdf"].parent / "_raw" / "proposte-giudici.csv"
    prop = {r["id"] for r in leggi(f_prop)} if f_prop.exists() else set()
    reg = {r["id"]: r for r in leggi(c["pdf"].parent / "_raw" / "registro.csv")}
    r1 = coda(c["pdf"])["P1"]
    esito("una formula in un recinto di codice non arriva alla persona: il punto resta suo con la ragione e con le sue "
          "descrizioni nel registro, e l'altra proposta entra",
          c["rc"] == 0 and prop == {"P2"} and r1["stato"] == "respinta" and "recinto di codice" in r1["motivo"]
          and "punto P1: resta alla persona" in c["out"] and reg["P1"]["commento"] == DESCRIZIONI and c["md_intatto"],
          c["out"] + str(r1))

with tempfile.TemporaryDirectory() as t:
    c = consegna(t, {"P2": "q_{2}"})
    r = coda(c["pdf"])["P1"]
    esito("una richiesta a cui l'agent non ha risposto resta alla persona, e non si chiede in eterno",
          r["stato"] == "respinta" and "non ha risposto" in r["motivo"], c["out"])

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    (pdf.parent / "testo.md").write_text(MD.replace("Re^{32}", "Re^{3 2}"), encoding="utf-8", newline=A)
    rc, out = lancia(lavoro, "applica", cartella)
    r = coda(pdf)["P1"]
    esito("se il .md e' cambiato da quando la richiesta e' nata, la formula riscritta non diventa una proposta",
          rc == 0 and r["stato"] == "respinta" and "e' cambiato" in r["motivo"]
          and not (pdf.parent / "_raw" / "proposte-giudici.csv").exists(), out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    righe = [dict(r) for r in RIGHE]
    righe[0].update(esito="ok", chi="Ada")
    scrivi(pdf.parent / "_raw" / "registro.csv", CAMPI, righe)
    rc, out = lancia(lavoro, "applica", cartella)
    r = coda(pdf)["P1"]
    esito("un punto che nel frattempo si e' chiuso nel registro non riceve la proposta",
          rc == 0 and r["stato"] == "respinta" and "non e' piu' aperto" in r["motivo"]
          and not (pdf.parent / "_raw" / "proposte-giudici.csv").exists(), out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    f_prop = pdf.parent / "_raw" / "proposte-giudici.csv"
    f_prop.write_text("id;prima;altro" + A + "X;a;b" + A, encoding="utf-8")
    prima_reg = (pdf.parent / "_raw" / "registro.csv").read_bytes()
    rc, out = lancia(lavoro, "applica", cartella)
    esito("un file delle proposte che non e' nella forma dei programmi ferma: niente scritto, ne' li' ne' nel registro, "
          "e le richieste restano chieste",
          rc == 1 and "non e' nella forma" in out and f_prop.read_text(encoding="utf-8").startswith("id;prima;altro")
          and (pdf.parent / "_raw" / "registro.csv").read_bytes() == prima_reg and coda(pdf)["P1"]["stato"] == "chiesta", out)

GUIDA_REGISTRO = r"""
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import formule, persona
def non_si_scrive(self, *a, **k):
    raise persona.Perdita("una riga e' stata tolta")
persona.Registro.scrivi = non_si_scrive
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.exit(formule.applica(Path(sys.argv[2])))
"""
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_REGISTRO, str(QUI), str(cartella)], capture_output=True,
                       env=ambiente(lavoro))
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    reg = {x["id"]: x for x in leggi(pdf.parent / "_raw" / "registro.csv")}
    prop = {x["id"]: x for x in leggi(pdf.parent / "_raw" / "proposte-giudici.csv")}
    esito("se il registro non si scrive, lo si dice e si esce con 1: le descrizioni stanno ancora nella riga, e anche "
          "nel commento della proposta, mai in nessun posto",
          r.returncode == 1 and "il registro non si scrive" in out and reg["P1"]["commento"] == DESCRIZIONI
          and "manca la b al denominatore" in prop["P1"]["commento"] and coda(pdf)["P1"]["stato"] == "proposta", out)

# ---- quali punti sono di questo programma: i tipi di formula della verifica, e ogni punto dentro una formula a parte
ADA = lambda parole: persona.commento_descritto("Ada", "2026-01-01", parole)  # noqa: E731
TIPI = [
    {"id": "T1", "stato": "aperto", "tipo": "formula senza testo nel PDF", "pagina": "1", "riga": "3", "commento": ADA("uno")},
    {"id": "T2", "stato": "aperto", "tipo": "apice/pedice", "pagina": "1", "riga": "1", "commento": ADA("due")},
    {"id": "T3", "stato": "aperto", "tipo": "apice/pedice", "pagina": "1", "riga": "14", "commento": ADA("tre")},
    {"id": "T4", "stato": "aperto", "tipo": "testo", "pagina": "1", "riga": "1", "commento": ADA("quattro")},
    {"id": "T5", "stato": "aperto", "tipo": "segno", "pagina": "1", "riga": "8", "commento": ADA("cinque")},
]
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t).resolve()  # la forma lunga del percorso: quella che il programma scrive
    md_t = MD.replace("$z_{1}$ here.", "").replace("and $x$ then $y$ end.", "$$" + A + "k = 5" + A + "$$")
    pdf = documento(lavoro, righe=TIPI, md=md_t)
    rc, out = lancia(lavoro, "raccogli", pdf)
    q = coda(pdf)
    esito("entrano i punti che la verifica chiama «formula senza testo nel PDF» e «apice/pedice», e un punto di un "
          "altro tipo la cui riga cade in una formula a parte; un «apice/pedice» su una riga senza formule resta alla "
          "persona, e lo si dice; un punto di testo su una riga con una formula in linea non e' di questo programma",
          rc == 0 and {k for k, r in q.items() if r["stato"] == "da chiedere"} == {"T1", "T2", "T5"}
          and q["T3"]["stato"] == "respinta" and "non porta una formula" in q["T3"]["motivo"]
          and "punto T3: resta alla persona" in out and "T4" not in q and q["T5"]["prima"] == "$$" + A + "k = 5" + A + "$$",
          out + str(q))

# ---- un «$$» citato in un recinto di codice non e' una formula
T3B = chr(96) * 3
CITATO = [T3B, "$$", T3B, "", "$$", "x^{2}", "$$", "", "~~~~", "$$", "y", "$$", "~~~~"]
esito("un «$$» dentro un recinto di codice non apre e non chiude una formula a parte",
      formule.blocchi_a_parte(CITATO)[0] == [(4, 6)] and formule.formula_alla_riga(CITATO, 6) == ("a parte", "$$" + A + "x^{2}" + A + "$$")
      and isinstance(formule.formula_alla_riga(CITATO, 2), str) and isinstance(formule.formula_alla_riga(CITATO, 11), str),
      str(formule.blocchi_a_parte(CITATO)))

# ---- una formula si chiude nell'ordine e con i nomi giusti
CHIUSURE = [
    (r"\begin{array}{l} x \end{matrix}", "con il suo nome"),
    (r"x \end{array}", "senza essersi aperto"),
    (r"\right) x \left(", "non ha prima di lui"),
    (r"\left( x", "resta senza il suo"),
    (r"\left( \begin{array}{l} x \right) \end{array}", "non ha prima di lui"),
    (r"{ \left( } \right)", "senza essersi aperta"),
    (r"\begin{array}{l} x", "un ambiente non si chiude"),
]
viste = [(x, formule.si_chiude(x)) for x, _ in CHIUSURE]
esito("un ambiente chiuso con un altro nome, un «\\right» prima del suo «\\left», un gruppo che si chiude dentro un "
      "altro non si chiudono; una formula ben fatta, con ambienti, «\\left» e graffe uno dentro l'altro, si'",
      all(atteso in formule.si_chiude(x) for x, atteso in CHIUSURE)
      and formule.si_chiude(r"\left( \frac{a}{b} \right) \begin{array}{l} x \\ \left[ y \right] \end{array} \{ z \}") == "",
      str(viste))

# ---- le risposte dell'agent in un'altra forma
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"    === {codici['P1']}{A}    {BUONE['P1']}{A}## {codici['P2']}{A}{BUONE['P2']}{A}",
                                           encoding="utf-8")
    rc, out = lancia(lavoro, "applica", cartella)
    prop = {r["id"]: r for r in leggi(pdf.parent / "_raw" / "proposte-giudici.csv")} if rc == 0 else {}
    esito("una voce scritta con il rientro dell'esempio, o con il titolo «## F0001» della consegna, si legge lo "
          "stesso, senza il suo rientro",
          rc == 0 and "proposte: 2" in out and prop.get("P1", {}).get("dopo") == "$$" + A + BUONE["P1"] + r" \tag{1.2}" + A + "$$"
          and prop.get("P2", {}).get("dopo") == "$q_{2}$", out + str(prop))

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"Voce {codici['P1']}: {BUONE['P1']}{A}", encoding="utf-8")
    rc, out = lancia(lavoro, "applica", cartella)
    r = coda(pdf)["P1"]
    esito("un file delle risposte che c'e' e non porta nessuna voce nella forma chiesta lo si dice cosi', e non come "
          "un agent che non ha risposto",
          rc == 0 and r["stato"] == "respinta" and "non porta nessuna voce nella forma chiesta" in r["motivo"], out)

with tempfile.TemporaryDirectory() as t:
    f_r = Path(t) / "risposte.txt"
    f_r.write_text("    === F0001" + A + "    a +" + A + "      b" + A + "=== F0002" + A + "c" + A, encoding="utf-8")
    lette = formule.leggi_risposte(f_r)
    esito("una risposta su piu' righe ricopiata con il rientro dell'esempio perde il solo rientro comune",
          lette == {"F0001": "a +" + A + "  b", "F0002": "c"}, str(lette))

# ---- un punto ha in coda una sola richiesta aperta
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    righe = [dict(r) for r in RIGHE]
    righe[0]["commento"] = ADA("c'è anche un segno meno") + persona.TRA_I_COMMENTI + DESCRIZIONI
    scrivi(pdf.parent / "_raw" / "registro.csv", CAMPI, righe)
    rc, out = lancia(lavoro, "raccogli", pdf)
    tutte = json.loads((pdf.parent / "_raw" / "formule-richieste.json").read_text(encoding="utf-8"))["richieste"]
    di_p1 = [r for r in tutte if r["id"] == "P1"]
    rc2, out2 = lancia(lavoro, "prepara", lavoro / "_controllo" / "formule-doc-2", pdf)
    (lavoro / "_controllo" / "formule-doc-2" / "risposte.txt").write_text(f"=== F0001{A}{BUONE['P1']}{A}", encoding="utf-8")
    rc3, out3 = lancia(lavoro, "applica", lavoro / "_controllo" / "formule-doc-2")
    prop = leggi(pdf.parent / "_raw" / "proposte-giudici.csv") if rc3 == 0 else []
    esito("una parola nuova della persona su un punto gia' chiesto e non ancora applicato fa una richiesta sola, che "
          "prende il posto dell'altra: la consegna ne porta una, il conto delle proposte dice il vero, e nessuna "
          "descrizione si perde",
          rc == 0 and len(di_p1) == 1 and di_p1[0]["stato"] == "da chiedere" and len(di_p1[0]["parole"]["descrizioni"]) == 3
          and "richieste: 1" in out2 and "proposte: 1, respinte: 0" in out3 and len(prop) == 1
          and "c'è anche un segno meno" in prop[0]["commento"] and "manca la b al denominatore" in prop[0]["commento"],
          out + out2 + out3 + str(di_p1))

# ---- un .md in conflitto, e un file delle proposte che il lettore dei CSV rifiuta
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t).resolve()  # la forma lunga del percorso: quella che il programma scrive
    pdf = documento(lavoro, md="<<<<<<< HEAD" + A + MD + "=======" + A + MD + ">>>>>>> altro" + A)
    rc, out = lancia(lavoro, "raccogli", pdf)
    esito("un .md con i marcatori di un conflitto ferma la raccolta: quale sia il testo non si sa",
          rc == 1 and "marcatori di un conflitto" in out and not (pdf.parent / "_raw" / "formule-richieste.json").exists(), out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    f_prop = pdf.parent / "_raw" / "proposte-giudici.csv"
    f_prop.write_text("id;prima;dopo;commento;quando" + A + "X;" + "a" * 200000 + ";b;c;d" + A, encoding="utf-8")
    rc, out = lancia(lavoro, "applica", cartella)
    esito("un file delle proposte che il lettore dei CSV rifiuta ferma con la ragione, senza un errore non gestito",
          rc == 1 and "il file delle proposte non si legge" in out and "Traceback" not in out, out[-600:])

# ---- la correzione approvata entra nel .md: pdf2md.py ritrova un prima su piu' righe nel blocco della formula
GUIDA_PDF2MD = r"""
import json, sys, tempfile, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
prima, dopo = sys.argv[2], sys.argv[3]
with tempfile.TemporaryDirectory() as t:
    raw = Path(t)
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "P1", "pagina": 1, "prima": prima, "dopo": dopo,
        "chi": "Ada", "origine": "registro"}]}), encoding="utf-8")
    blocchi = ["The flux is $q_{1}$ here.", prima, "and then the end."]
    pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}] * 3, raw, "")
    esito = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
print(json.dumps({"blocchi": blocchi, "applicate": esito["applicate"], "non": esito["non_applicate"]}))
"""
DOPO = "$$" + A + r"Re^{3/2} = \frac {a}{b} \tag{1.2}" + A + "$$"
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PDF2MD, str(QUI), BLOCCO, DOPO], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("la proposta approvata e' una correzione che pdf2md.py sa applicare: un prima su piu' righe, «$$», il LaTeX e "
      "«$$», si ritrova nel blocco della formula, e vi entra il dopo",
      bool(visto) and visto["applicate"] == ["P1"] and visto["non"] == [] and visto["blocchi"][1] == DOPO
      and visto["blocchi"][0] == "The flux is $q_{1}$ here.", str(visto) + r.stderr.decode("utf-8", "replace")[-500:])

# ---- il numero dell'equazione resta quello del .md, in qualunque forma sia scritto
def richiesta_con(prima, forma="a parte"):
    return {"forma": forma, "prima": prima,
            "parole": {"tipo": "descrizione", "descrizioni": [{"chi": "Ada", "testo": "la x è una chi"}]}}


NUMERI = [
    ("senza graffe", "$$" + A + r"x = y \tag 3" + A + "$$", "$$" + A + r"\chi = y \tag 3" + A + "$$"),
    ("con un segno dopo", "$$" + A + r"x = y \tag{3} ." + A + "$$", "$$" + A + r"\chi = y \tag{3} ." + A + "$$"),
    ("con l'asterisco", "$$" + A + r"x = y\tag*{A.1}" + A + "$$", "$$" + A + r"\chi = y\tag*{A.1}" + A + "$$"),
    ("con le graffe dentro", "$$" + A + r"x = y \tag{\text{3a}}" + A + "$$", "$$" + A + r"\chi = y \tag{\text{3a}}" + A + "$$"),
]
visti = [(nome, formule.giudica(richiesta_con(prima), r"\chi = y")) for nome, prima, _ in NUMERI]
esito("una proposta tiene il numero dell'equazione del .md dov'era e com'era scritto: senza graffe, con un segno "
      "dopo, con l'asterisco, con le graffe dentro",
      all(formule.giudica(richiesta_con(prima), r"\chi = y") == (dopo, "") for _, prima, dopo in NUMERI), str(visti))
esito("l'agent non vede il numero, in nessuna forma, ne' cio' che lo segue",
      formule.spoglia("a parte", NUMERI[0][1]) == ("x = y", r" \tag 3")
      and formule.spoglia("a parte", NUMERI[1][1]) == ("x = y", r" \tag{3} .")
      and formule.spoglia("a parte", NUMERI[2][1]) == ("x = y", r"\tag*{A.1}")
      and formule.spoglia("in linea", "$q_{1}$") == ("q_{1}", ""), str([formule.spoglia("a parte", p) for _, p, _ in NUMERI]))
esito("una risposta che porta un numero d'equazione senza graffe si rifiuta come le altre",
      formule.giudica(richiesta_con(NUMERI[0][1]), r"\chi = y \tag 3")[0] is None
      and "numero d'equazione" in formule.giudica(richiesta_con(NUMERI[0][1]), r"\chi = y \tag 3")[1])
rivesti_vero = formule.rivesti
formule.rivesti = lambda forma, latex, tag: rivesti_vero(forma, latex, "")
senza_numero = formule.giudica(richiesta_con(NUMERI[0][1]), r"\chi = y")
formule.rivesti = rivesti_vero
esito("una proposta il cui risultato non porta lo stesso numero di prima non nasce, qualunque cosa l'abbia tolto",
      senza_numero == (None, "la formula riscritta non porta lo stesso numero d'equazione di prima"), str(senza_numero))

# ---- una riga in un recinto di codice e' testo citato
esito("una formula in linea dentro un recinto di codice non e' una formula: la riga non porta una formula",
      "recinto di codice" in str(formule.formula_alla_riga([T3B, "see $x$ here", T3B, "and $y$ here"], 2))
      and formule.formula_alla_riga([T3B, "see $x$ here", T3B, "and $y$ here"], 4) == ("in linea", "$y$"),
      str(formule.formula_alla_riga([T3B, "see $x$ here", T3B], 2)))

# ---- applica su un .md in conflitto, e su una riga che ha perso le descrizioni
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    (pdf.parent / "testo.md").write_text("<<<<<<< HEAD" + A + MD + "=======" + A + "altro testo" + A + ">>>>>>> altro" + A,
                                         encoding="utf-8", newline=A)
    prima_reg = (pdf.parent / "_raw" / "registro.csv").read_bytes()
    rc, out = lancia(lavoro, "applica", cartella)
    esito("su un .md con i marcatori di un conflitto applica si ferma come raccogli: nessuna proposta, il registro "
          "com'era, e le richieste restano chieste",
          rc == 1 and "marcatori di un conflitto" in out and not (pdf.parent / "_raw" / "proposte-giudici.csv").exists()
          and (pdf.parent / "_raw" / "registro.csv").read_bytes() == prima_reg and coda(pdf)["P1"]["stato"] == "chiesta", out)

with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P1']}{A}{BUONE['P1']}{A}", encoding="utf-8")
    righe = [dict(r) for r in RIGHE]
    righe[0]["commento"] = ""
    scrivi(pdf.parent / "_raw" / "registro.csv", CAMPI, righe)
    rc, out = lancia(lavoro, "applica", cartella)
    r = coda(pdf)["P1"]
    esito("se la riga non porta piu' le descrizioni della persona la proposta non nasce: la sua prova sarebbe vuota",
          rc == 0 and r["stato"] == "respinta" and "non porta piu' le descrizioni" in r["motivo"]
          and not (pdf.parent / "_raw" / "proposte-giudici.csv").exists(), out)

# ---- una descrizione che entra nella riga di una richiesta nata dal testo, fra prepara e applica: la riga la perde, e
# la proposta la porta accanto al testo della persona
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, cartella, codici = pronta(t)
    (cartella / "risposte.txt").write_text(f"=== {codici['P2']}{A}q_{{2}}{A}", encoding="utf-8")
    righe = [dict(r) for r in RIGHE]
    righe[1]["commento"] = persona.commento_descritto("Ada", "2026-01-03", "il pedice e' un 2, non un 1")
    scrivi(pdf.parent / "_raw" / "registro.csv", CAMPI, righe)
    rc, out = lancia(lavoro, "applica", cartella)
    f_prop = pdf.parent / "_raw" / "proposte-giudici.csv"
    prop = {x["id"]: x for x in leggi(f_prop)} if f_prop.exists() else {}
    reg = {x["id"]: x for x in leggi(pdf.parent / "_raw" / "registro.csv")}
    esito("su una richiesta nata dal testo che la persona legge, una descrizione arrivata dopo esce dalla riga ed entra "
          "nel commento della proposta, accanto al testo: le parole della persona non si perdono",
          rc == 0 and "proposte: 1, respinte: 1" in out and reg["P2"]["commento"] == "" and reg["P2"]["esito"] == ""
          and prop.get("P2", {}).get("commento") == "proposta dell'agent delle formule, dal testo che la persona legge al "
          "posto di «q1»: «q[pedice 2]»; e le descrizioni della persona: Ada: «il pedice e' un 2, non un 1»",
          out + str(prop.get("P2")) + str(reg["P2"]))

print(f"PROVE DI FORMULE: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

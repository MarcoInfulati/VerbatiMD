#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di famiglia: ciò che una persona scrive in un file che un programma riscrive resta.

Perché esiste. La persona scrive a mano nel registro (l'esito, il nome, la data, il commento, la
correzione che vuole) e nella tabella dei simboli (il valore, la conferma, il nome); poi verifica.py,
giudici.py e revisione.py riscrivono quei file, ognuno per le righe che gli spettano. Se una riscrittura
perde un campo, lo tronca o lo cambia - un punto e virgola nel commento, un a capo, le virgolette, una
riga annullata, una riga di un punto che non c'è più - la persona ha deciso e il file non lo dice più,
e nessun'altra prova lo vede, perché ognuna guarda le righe che il suo programma scrive. Questa prova
prepara un registro e una tabella dei simboli scritti da una persona, con quei contenuti, li fa
riscrivere a ogni programma, uno dopo l'altro, e confronta campo per campo ciò che la persona aveva
scritto con ciò che resta. Fra quei contenuti c'è la correzione scritta al posto della proposta senza
ancora un esito, che deve restare a ogni giro della verifica; e una riga che un foglio di calcolo ha
riscritto da sé, «0.50» in «0.5», che vale com'è e che il rapporto deve segnalare a ogni giro, finché il
valore non torna. Il registro passa per persona.py, che ha le sue prove in prova_persona.py; il campione e
index.md hanno le loro in prova_verifica.py.

I programmi girano in un processo, con la libreria dei PDF sostituita da un modulo finto: nessuno di
questi passi apre il PDF.

Uso:  python -I prova_famiglia.py        esce con 1 se una prova non passa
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

GUIDA = r'''
import argparse, csv, json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import verifica, giudici, revisione, controllo
sys.stdout.reconfigure(encoding="utf-8")
lavoro = Path(sys.argv[2])
cart = lavoro / "doc"
raw = cart / "_raw"
raw.mkdir(parents=True)
A = chr(10)
CAMPI = verifica.Verifica.CAMPI_REGISTRO
SCOMODO = 'visto; con "virgolette", un punto e virgola; e un a capo' + A + "seconda riga, è à ù"
PERSONA = {
    "P1": {"esito": "ok", "chi": "Bea Rossi", "quando": "2026-11-20", "commento": SCOMODO},
    "P2": {"esito": "correggi", "chi": "Bea Rossi", "quando": "2026-11-21", "commento": "la scrivo io",
           "prima": "c1osed", "dopo": "closed"},
    "P3": {"esito": "", "chi": "", "quando": "", "commento": "annullato: la persona l'ha giudicata sbagliata — spazio"},
    "Z9": {"esito": "correggi", "chi": "Bea Rossi", "quando": "2026-11-01", "commento": "di un punto che non c'è più",
           "prima": "AB", "dopo": "A/B"},
    # la correzione scritta dalla persona al posto della proposta, senza ancora un esito
    "P6": {"esito": "", "chi": "", "quando": "", "commento": "", "prima": "va1ve", "dopo": "valve"},
}
# una riga con il dopo della proposta e un prima diverso, senza esito: al primo giro non si sa di chi e', prende la
# proposta, e il rapporto dice la coppia che il file portava
r9 = {"esito": "", "chi": "", "quando": "", "commento": "", "prima": "the va1ve", "dopo": "valve"}
righe = []
for i, campi in PERSONA.items():
    r = {k: "" for k in CAMPI}
    r.update(id=i, tipo="testo", pagina="1", riga="1", md="the valve was c1osed")
    r.update(campi)
    righe.append(r)
r = {k: "" for k in CAMPI}
r.update(id="P9", tipo="testo", pagina="1", riga="1", md="the valve was c1osed")
r.update(r9)
righe.append(r)
r4 = {k: "" for k in CAMPI}
r4.update(id="P4", tipo="testo", pagina="1", riga="3", md="the ratio AB is high")
righe.append(r4)
f_reg = raw / "registro.csv"
verifica.scrivi_csv_intero(f_reg, CAMPI, righe)
(cart / "testo.md").write_text("the valve was closed" + A + A + "the ratio AB is high" + A, encoding="utf-8")

def persona_nel_registro():
    with open(f_reg, encoding="utf-8-sig", newline="") as h:
        per_id = {r["id"]: r for r in csv.DictReader(h, delimiter=";")}
    return {i: {k: (per_id.get(i) or {}).get(k) for k in campi} for i, campi in PERSONA.items()}

def nel_file(rid):
    with open(f_reg, encoding="utf-8-sig", newline="") as h:
        return next((r for r in csv.DictReader(h, delimiter=";") if r["id"] == rid), {})

def a_mano(rid, **campi):
    """Una mano fuori dai programmi - una persona, o il foglio di calcolo con cui apre il file - cambia una riga."""
    with open(f_reg, encoding="utf-8-sig", newline="") as h:
        lettore = csv.DictReader(h, delimiter=";")
        testata, tutte = list(lettore.fieldnames), list(lettore)
    next(r for r in tutte if r["id"] == rid).update(campi)
    verifica.scrivi_csv_intero(f_reg, testata, tutte)

def un_giro(proposte):
    """Un giro della verifica sul registro, con i punti di oggi e le loro proposte."""
    f_ver.punti = [{"id": i, "tipo": "testo", "pagina": 1, "riga_md": n, "pdf": "x", "md": "y", "c": "", "nota": "n",
                    "proposta": dict(zip(("prima", "dopo"), proposte[i]), origine="lettura") if i in proposte else None}
                   for n, i in enumerate(("P1", "P2", "P3", "P4", "P6", "P7", "P8", "P9"), 1)]
    return verifica.Verifica.registro(f_ver)

visto = {}
# 1. verifica.py riscrive il registro con i punti di oggi: P1, P2, P3, P4 e P6, che il file porta, e P7 e P8, nuovi;
#    Z9 resta come storia. Il registro non ha ancora il suo file di confronto
PROPOSTE = {"P2": ("c1osed", "cl0sed"), "P6": ("va1ve", "va1ue"), "P7": ("AB", "A-B"), "P8": ("0.5O", "0.50"),
            "P9": ("va1ve", "valve")}
f_ver = types.SimpleNamespace(raw=raw, suffisso="", punti=[], righe_simboli={}, REFUSO_L=verifica.Verifica.REFUSO_L,
                              CHI_REGOLA_L=verifica.Verifica.CHI_REGOLA_L, CAMPI_REGISTRO=CAMPI)
un_giro(PROPOSTE)
visto["verifica"] = persona_nel_registro()
visto["primo_giro"] = [list(getattr(f_ver, "dopo_senza_esito", [])), list(getattr(f_ver, "dopo_al_primo_giro", []))]
visto["P7"] = [nel_file("P7").get("dopo")]
visto["P9"] = [nel_file("P9").get("prima"), [a for a in getattr(f_ver, "avvisi_registro", []) if "P9" in a]]

# 2. giudici.py applica chiude P4 con tre giudici che leggono il .md, e riscrive il registro intero
giro = lavoro / "giro"
(giro / "_segreto").mkdir(parents=True)
(giro / "letture").mkdir()
md4 = "the ratio AB is high"
it = {"vero": True, "documento": "doc", "punto": "P4", "lotto": 1, "rid": "R0001", "domanda": "trascrivi",
      "forma": "md", "verdetti": ["md ok"] * 3, "letture": [{"testo": md4}] * 3, "nota": "", "candidati": {"md": md4}}
(giro / "_segreto" / "esito.json").write_text(json.dumps([it]), encoding="utf-8")
for g in (1, 2, 3):
    (giro / "letture" / f"lotto-1-giudice-{g}.txt").write_text("=== R0001" + A + "testo: " + md4 + A, encoding="utf-8")
(raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P4", "nota": "", "blocco_md": 1}]}), encoding="utf-8")
giudici.applica(argparse.Namespace(cartella=str(giro), lavoro=str(lavoro), prova=False))
with open(f_reg, encoding="utf-8-sig", newline="") as h:
    visto["P4_giudici"] = next(r for r in csv.DictReader(h, delimiter=";") if r["id"] == "P4")["esito"]
visto["giudici"] = persona_nel_registro()

# 3. revisione.py scrive nel registro la «giusta» della persona a una proposta su un punto aperto, P5
with open(f_reg, encoding="utf-8-sig", newline="") as h:
    lettore = csv.DictReader(h, delimiter=";")
    campi_reg, tutte = list(lettore.fieldnames), list(lettore)
r5 = {k: "" for k in campi_reg}
r5.update(id="P5", tipo="testo", pagina="1", riga="3", md=md4)
r10 = {k: "" for k in campi_reg}
r10.update(id="P10", tipo="testo", pagina="1", riga="1", md="the valve was closed")
tutte += [r5, r10]
verifica.scrivi_csv_intero(f_reg, campi_reg, tutte)
with open(raw / "proposte-giudici.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=revisione.CAMPI_PROPOSTE, delimiter=";")
    w.writeheader()
    w.writerow({"id": "P5", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-11-24"})
    w.writerow({"id": "P10", "prima": "closed", "dopo": "clossed", "commento": "composta", "quando": "2026-11-24"})
d = controllo.Doc(cart / "articolo.pdf", None)
revisione.prepara(d, True)
voce = next(v for v in json.loads(revisione.file_elenco(d).read_text(encoding="utf-8"))["voci"] if v["id"] == "P5")
revisione.rispondi(d, "P5", voce["impronta"], "giusta", "", "Ada", False)
with open(f_reg, encoding="utf-8-sig", newline="") as h:
    visto["P5_revisione"] = next(r for r in csv.DictReader(h, delimiter=";") if r["id"] == "P5")["esito"]
visto["revisione"] = persona_nel_registro()

# 3-ter. la stessa scrittura dalla pagina del controllo: rispondi_dalla_pagina registra, a nome della persona, la
#    rettifica data con «Non è corretto» a un'altra proposta, P10
voce = next(v for v in json.loads(revisione.file_elenco(d).read_text(encoding="utf-8"))["voci"] if v["id"] == "P10")
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    revisione.rispondi_dalla_pagina(d, "Ada", [{"codice": f"r:P10:{voce['impronta']}", "esito": "sbagliato",
                                                "testo": "shut", "nota": ""}])
visto["P10_pagina"] = {k: nel_file("P10").get(k) for k in ("prima", "dopo", "esito", "chi")}
visto["pagina"] = persona_nel_registro()

# 3-bis. un altro giro della verifica, ora con il file di confronto: la proposta del programma, cambiata, si riscrive,
#    e la correzione della persona resta; e una riga che un foglio di calcolo ha riscritto, «0.50» in «0.5», con
#    l'esito della persona sopra, vale com'e' e si segnala, finche' il valore non torna
a_mano("P8", dopo="0.5", esito="correggi", chi="Bea Rossi", quando="2026-11-22")
reg = un_giro(dict(PROPOSTE, P2=("c1osed", "clozed"), P7=("AB", "A/B")))
visto["secondo_giro"] = persona_nel_registro()
visto["P7"].append(nel_file("P7").get("dopo"))
visto["dopo_il_secondo"] = [list(getattr(f_ver, "dopo_senza_esito", [])), list(getattr(f_ver, "dopo_al_primo_giro", []))]
verifica.Verifica.correzioni(f_ver, reg)
visto["P8_sospetta"] = {"stato": reg["P8"]["stato"], "punto": next(p for p in f_ver.punti if p["id"] == "P8").get("esito"),
                        "file": [nel_file("P8").get(k) for k in ("dopo", "esito", "chi")],
                        "avvisi": list(getattr(f_ver, "avvisi_registro", [])),
                        "correzioni": sorted((c["id"], c["dopo"]) for c in json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))["correzioni"])}
visto["rapporto"] = A.join(verifica.Verifica.rapporto_sul_registro(f_ver)) if hasattr(verifica.Verifica, "rapporto_sul_registro") else ""
visto["come_si_lavora"] = verifica.Verifica.come_si_lavora(f_ver) if hasattr(verifica.Verifica, "come_si_lavora") else ""
reg = un_giro(dict(PROPOSTE, P2=("c1osed", "clozed"), P7=("AB", "A/B")))
visto["P8_ancora"] = [reg["P8"]["stato"], len(getattr(f_ver, "avvisi_registro", []))]
a_mano("P8", dopo="0.50")
reg = un_giro(dict(PROPOSTE, P2=("c1osed", "clozed"), P7=("AB", "A/B")))
verifica.Verifica.correzioni(f_ver, reg)
visto["P8_rimessa"] = {"stato": reg["P8"]["stato"], "avvisi": list(getattr(f_ver, "avvisi_registro", [])),
                       "correzioni": sorted((c["id"], c["dopo"]) for c in json.loads((raw / "correzioni.json").read_text(encoding="utf-8"))["correzioni"])}
visto["terzo_giro"] = persona_nel_registro()

# 4. la tabella dei simboli: verifica.py la rilegge e la riscrive, e le colonne della persona restano
f_s = raw / "simboli.csv"
riga_s = {k: "" for k in verifica.CAMPI_SIMBOLI}
riga_s.update(font="F1", carattere="x", codice="U+0078", vale="ν", stato="proposta", conferma="sì; è la ni",
              chi='Bea "B." Rossi', occorrenze="3", sezioni="-")
verifica.scrivi_simboli(f_s, {("F1", "x"): riga_s})
riletta = verifica.leggi_simboli(f_s)
verifica.scrivi_simboli(f_s, riletta)
dopo = list(verifica.leggi_simboli(f_s).values())
visto["simboli"] = [{k: r.get(k) for k in ("vale", "conferma", "chi")} for r in dopo]
visto["atteso"] = {i: {k: v for k, v in campi.items()} for i, campi in PERSONA.items()}

# 5. revisione.py annulla la chiusura dei giudici di P4 e quella della persona di P1; giudici.py applica, rilanciato
#    sullo stesso giro, non richiude P4, la verifica riporta aperti i due punti, e le altre righe della persona restano
import contextlib, io
uscite = io.StringIO()
with contextlib.redirect_stdout(uscite):
    rc_ann = [revisione.annulla(d, "P4", "Bea Rossi", "i giudici hanno letto male"),
              revisione.annulla(d, "P1", "Bea Rossi", "l'ho chiusa per sbaglio")]
    giudici.applica(argparse.Namespace(cartella=str(giro), lavoro=str(lavoro), prova=False))
visto["annulla"] = {"rc": rc_ann, "P1": nel_file("P1"), "P4_giudici": nel_file("P4"),
                    "giudici": "annullato o commentato dalla persona: alla persona" in uscite.getvalue()}
reg = un_giro(dict(PROPOSTE, P2=("c1osed", "clozed"), P7=("AB", "A/B")))
visto["annulla"]["stati"] = [reg["P1"]["stato"], reg["P4"]["stato"]]
visto["annulla"]["dopo_il_giro"] = [{k: nel_file(i).get(k) for k in ("esito", "chi", "quando", "commento")}
                                    for i in ("P1", "P4")]
visto["annulla"]["altre"] = {i: c for i, c in persona_nel_registro().items() if i != "P1"}

# 6. la persona risponde di nuovo ai due punti annullati con controllo.py leggi: l'esito e il nome sono i nuovi, e il
#    commento porta quello di leggi e, dopo, quello dell'annullamento; un altro giro della verifica non lo cambia
d.file.write_text("# Controllo" + A + A + "### A.1 — un punto [p:P1]" + A + A + "**Risposta:** ok" + A + A
                  + "### A.2 — un punto [p:P4]" + A + A + "**Risposta:** ok" + A, encoding="utf-8")
annullati = {i: nel_file(i)["commento"] for i in ("P1", "P4")}
with contextlib.redirect_stdout(io.StringIO()):
    controllo.leggi(d, "Ada")
risposti = {i: {k: nel_file(i).get(k) for k in ("esito", "chi", "commento")} for i in ("P1", "P4")}
reg = un_giro(dict(PROPOSTE, P2=("c1osed", "clozed"), P7=("AB", "A/B")))
visto["di_nuovo"] = {"annullati": annullati, "risposti": risposti,
                     "dopo_il_giro": {i: nel_file(i).get("commento") for i in ("P1", "P4")},
                     "stati": [reg["P1"]["stato"], reg["P4"]["stato"]]}
print(json.dumps(visto, ensure_ascii=False))
'''

with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), t], capture_output=True,
                       env=dict({k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")},
                                VERBATIMD_LAVORO=t))
uscita = r.stdout.decode("utf-8", "replace")
try:
    visto = json.loads(uscita.strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + dettaglio[-1500:], flush=True)


errore = uscita[-600:] + r.stderr.decode("utf-8", "replace")[-900:]
if visto is None:
    esito("i programmi girano sul registro e sulla tabella dei simboli scritti dalla persona", False, errore)
else:
    atteso = visto["atteso"]
    for prog, che in (("verifica", "verifica.py riscrive il registro"),
                      ("giudici", "giudici.py applica chiude un altro punto e riscrive il registro"),
                      ("revisione", "revisione.py scrive la «giusta» di un'altra proposta nel registro"),
                      ("pagina", "revisione.py scrive dalla pagina del controllo la rettifica a un'altra proposta")):
        esito(f"{che}: l'esito, il nome, la data, il commento e la correzione scritti dalla persona restano, "
              f"anche con punto e virgola, virgolette e a capo, in una riga annullata e in una riga di storia",
              visto[prog] == atteso, json.dumps({"visto": visto[prog], "atteso": atteso}, ensure_ascii=False))
    esito("le riscritture hanno lavorato davvero: giudici.py ha chiuso P4, revisione.py ha scritto P5 e, dalla pagina, P10",
          visto["P4_giudici"] == "ok" and visto["P5_revisione"] == "correggi"
          and visto["P10_pagina"] == {"prima": "closed", "dopo": "shut", "esito": "correggi", "chi": "Ada"},
          json.dumps(visto, ensure_ascii=False))
    esito("al primo giro una riga con il dopo della proposta e un prima diverso prende la proposta, e l'avviso dice il "
          "prima che il file portava",
          visto["P9"][0] == "va1ve" and len(visto["P9"][1]) == 1 and "«the va1ve»" in visto["P9"][1][0]
          and "va rimesso nel registro" in visto["P9"][1][0], json.dumps(visto["P9"], ensure_ascii=False))
    esito("la correzione che la persona ha scritto al posto della proposta, senza esito, resta a ogni giro della verifica, "
          "e il rapporto la dice; al primo giro, senza il file di confronto, dice che non sa chi l'ha scritta",
          visto["secondo_giro"] == atteso and visto["terzo_giro"] == atteso
          and visto["primo_giro"] == [["P6"], ["P6"]] and visto["dopo_il_secondo"] == [["P6"], []]
          and "P6" in visto["rapporto"] and "senza un esito" in visto["rapporto"],
          json.dumps({k: visto[k] for k in ("secondo_giro", "primo_giro", "dopo_il_secondo", "rapporto")}, ensure_ascii=False))
    esito("la proposta scritta dal programma, quando cambia, si riscrive: il file di confronto dice che era sua",
          visto["P7"] == ["A-B", "A/B"], json.dumps(visto["P7"], ensure_ascii=False))
    s = visto["P8_sospetta"]
    esito("una riga che un foglio di calcolo ha riscritto, «0.50» in «0.5», con l'esito della persona sopra, vale com'e': "
          "chiude il punto e la correzione entra con «0.5»; il rapporto la segnala, con il valore di prima, e la segnala "
          "ancora al giro dopo",
          s["stato"] == "visto" and s["punto"] == "correggi" and s["file"] == ["0.5", "correggi", "Bea Rossi"]
          and len(s["avvisi"]) == 1 and "«0.50»" in s["avvisi"][0] and "«0.5»" in s["avvisi"][0]
          and ["P8", "0.5"] in s["correzioni"] and "P8" in visto["rapporto"] and "Registro, da guardare" in visto["rapporto"]
          and visto["P8_ancora"] == ["visto", 1],
          json.dumps({"sospetta": s, "ancora": visto["P8_ancora"], "rapporto": visto["rapporto"]}, ensure_ascii=False))
    s = visto["P8_rimessa"]
    esito("rimesso il valore che il programma aveva scritto, la segnalazione tace e la correzione porta quel valore",
          s["stato"] == "visto" and s["avvisi"] == [] and ["P8", "0.50"] in s["correzioni"], json.dumps(s, ensure_ascii=False))
    esito("il rapporto della verifica dice quali programmi registrano le risposte, che cosa registrano, e che i due casi "
          "che nessun programma registra si scrivono nel registro con un editor di testo, non con un foglio di calcolo",
          "`controllo.py leggi` scrive nel registro le risposte `ok`" in visto["come_si_lavora"]
          and "revisione.py" in visto["come_si_lavora"] and "nessun programma registra ancora" in visto["come_si_lavora"]
          and "con un editor di testo, non con un foglio di calcolo" in visto["come_si_lavora"],
          visto["come_si_lavora"])
    a = visto["annulla"]
    esito("revisione.py annulla toglie la chiusura dei giudici e quella della persona: giudici.py applica, rilanciato, "
          "non richiude la prima, la verifica riporta aperti i due punti, e il commento dell'annullamento tiene "
          "l'esito, il nome, la data e il commento che la persona aveva scritto",
          a["rc"] == [0, 0] and a["giudici"] and a["P4_giudici"]["esito"] == "" and a["stati"] == ["aperto", "aperto"]
          and a["dopo_il_giro"][0]["commento"] == a["P1"]["commento"]
          and all((r["esito"], r["chi"], r["quando"]) == ("", "", "") for r in a["dopo_il_giro"])
          and a["P1"]["commento"].startswith("annullato da Bea Rossi il ")
          and f"(era «ok» di Bea Rossi, 2026-11-20; il commento era «{atteso['P1']['commento']}»)" in a["P1"]["commento"]
          and a["dopo_il_giro"][1]["commento"].startswith("annullato da Bea Rossi il "),
          json.dumps(a, ensure_ascii=False))
    n = visto["di_nuovo"]
    esito("la persona risponde di nuovo con controllo.py leggi a due punti annullati: l'esito e il nome sono i nuovi, "
          "il commento porta quello di leggi e dopo, intero, quello dell'annullamento, e la verifica lo tiene",
          all(n["risposti"][i]["esito"] == "ok" and n["risposti"][i]["chi"] == "Ada"
              and n["risposti"][i]["commento"] == "controllo della persona: ok · " + n["annullati"][i]
              and "annullato da Bea Rossi" in n["risposti"][i]["commento"]
              and n["dopo_il_giro"][i] == n["risposti"][i]["commento"] for i in ("P1", "P4"))
          and n["stati"] == ["visto", "visto"], json.dumps(n, ensure_ascii=False))
    esito("annullate due chiusure e rifatto il giro, le altre righe della persona restano campo per campo",
          a["altre"] == {i: c for i, c in atteso.items() if i != "P1"},
          json.dumps({"visto": a["altre"], "atteso": atteso}, ensure_ascii=False))
    esito("la tabella dei simboli riletta e riscritta tiene il valore, la conferma e il nome della persona",
          visto["simboli"] == [{"vale": "ν", "conferma": "sì; è la ni", "chi": 'Bea "B." Rossi'}],
          json.dumps(visto["simboli"], ensure_ascii=False))

print(f"PROVE DI FAMIGLIA: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

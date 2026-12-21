#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di controllo.py leggi, domande, rispondi, pagina e rispondi-pagina: che cosa diventa una risposta
della persona.

Perche' esiste. Una risposta scritta nel file del controllo finisce nel registro o nella tabella dei
simboli a nome della persona, e da li' nel .md: una risposta letta male mette nel .md un testo che la
persona non ha scritto, e il registro gliene da' la colpa. Ogni prova prepara in una cartella
temporanea un documento finto - il PDF vuoto, il registro, la tabella dei simboli, il file del
controllo con le risposte -, lancia controllo.py leggi e confronta le righe che ne escono con
l'atteso. Non serve MinerU, ne' pypdfium2: leggi non apre il PDF. Le stesse prove valgono per una
sezione di un libro, con --nome, dove la tabella dei simboli e' una sola per tutto il libro; per un
libro senza --nome, che deve dire che cosa manca invece di fermarsi; per leggi-campione-libro; per le
risposte del campione, «ok» fra apici inversi, un errore e una risposta incerta; e per le parole che
verifica.py legge come decisione, che controllo.py ricopia e che devono restare le stesse. La pagina
del controllo si prova anche nel suo giro, in node, con una base dati finta: che la nota della persona
resti fuori dal testo, e che un «Non è corretto» si salvi solo dopo l'anteprima; senza node quella
prova non gira, e lo dice senza contarla. E con un os.replace finto, che rifiuta la sostituzione del file del
controllo, che un rifiuto momentaneo si riprova e uno che dura lascia il file com'era. I due segni dei ritagli di
domande e pagina - il giallo sul tratto, la riga rossa sotto il carattere in dubbio - si provano con le librerie dei
PDF e delle immagini finte, su un'immagine che ha i suoi pixel: dove cade il giallo, dove il rosso, che l'inchiostro
resti nero sotto il giallo; e che un ritaglio che non si fa lo dica un AVVISO, e un PDF che non c'e' fermi pagina.
Gli apici e i pedici che la persona scrive a parole, «T[apice 4]», o con i pulsanti della pagina: che leggi li scriva
in LaTeX in una formula e nel testo con le tabelle di pdf2md.py, lette dal suo sorgente; che l'anteprima della pagina,
in node, dia sugli stessi esempi lo stesso risultato e gli stessi messaggi; che una scrittura che non si chiude si
rifiuti nella pagina, in rispondi-pagina e in leggi.
La correzione libera, correggi: l'anteprima con la pagina e la frase da cercare, che non scrive; il rifiuto di un prima
assente o doppio e di un dopo che sposta i «$»; il rifiuto di una conferma senza la sua anteprima o a nome di un altro;
la conferma che scrive il registro delle correzioni libere, e il giro di pdf2md.py che le applica, con una libreria dei
PDF finta; la risposta del campione che passa da «errore» a «ok».
La nota di un punto con un carattere che la tabella dei simboli non traduce: il punto a parole dice il codice e il
font, e il confronto delle lettere tace, perche' li' il testo del PDF non decide.

Che cosa non prova: campione-libro, e prepara su un documento con punti, simboli o campione, che ritagliano il
PDF e vogliono pypdfium2; prepara su un documento senza voci gira senza, e la prova lo usa per vedere che un file
con risposte resta accanto.

Uso:  python -I prova_controllo.py        esce con 1 se una prova non passa
"""
import base64
import csv
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import types
from pathlib import Path

QUI = Path(__file__).resolve().parent
ESITI = []
# il carattere di sostituzione, che il convertitore scrive al posto di un carattere rotto: qui per codice, perche' il
# file di una prova non lo porti
ROTTO = chr(0xFFFD)
# la console di Windows non e' UTF-8: senza, un nome di prova con un simbolo ferma la stampa
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
CAMPI_REG = ["id", "pagina", "md", "prima", "dopo", "esito", "chi", "quando", "commento", "stato"]
CAMPI_SIM = ["font", "codice", "vale", "stato", "occorrenze", "conferma", "chi"]
# la scelta con cui la persona dice che il testo e' sbagliato e descrive il problema senza riscriverlo, e la riga che la
# sessione le scrive dopo: scritte qui, non importate, perche' la prova cada se cambiano
DESCRIVO = "È sbagliato, descrivo il problema senza riscrivere il testo"
CHIEDI_DESCRIZIONE = "Descrivi il problema con le tue parole: che cosa non va, senza riscrivere il testo."


def scrivi_csv(f, campi, righe):
    with open(f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";")
        w.writeheader()
        w.writerows(righe)


def leggi_csv(f):
    with open(f, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h, delimiter=";"))


def lancia(lavoro, pdf, *altro, azione="leggi"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "controllo.py"), azione, str(pdf), "--chi", "Prova", *altro],
                       capture_output=True, env=env)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio)


def caso(nome, punto=None, simbolo=None, risposta="", atteso=None, mostrato=None, stato=None):
    """Un documento con un punto del registro o una riga dei simboli, una risposta, e i campi attesi
    della riga dopo leggi; atteso porta anche "altre", quante risposte restano da guardare."""
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        doc = lavoro / "doc"
        (doc / "_raw").mkdir(parents=True)
        pdf = doc / "doc.pdf"
        pdf.write_bytes(b"%PDF-1.4\n")
        reg = [dict({"id": "P1", "pagina": "1", "md": "x", "esito": "", "chi": "", "quando": "",
                     "commento": ""}, **(punto or {}), **({"stato": stato} if stato else {}))] if punto is not None else []
        scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + [k for k in (punto or {}) if k not in CAMPI_REG], reg)
        if simbolo is not None:
            scrivi_csv(doc / "_raw" / "simboli.csv", CAMPI_SIM,
                       [dict({"font": "F1", "codice": "0041", "stato": "proposta", "occorrenze": "3",
                              "conferma": "", "chi": ""}, **simbolo)])
        # il file come lo scrive prepara: la proposta del punto e la domanda sul simbolo sono quelle della riga,
        # a meno che il caso dica che cosa il file ha mostrato
        if punto is not None:
            riga = reg[0]
            mostrata = mostrato if mostrato is not None else riga
            testa = "### A.1 — punto [p:P1]"
            corpo = (f"(per chi vuole il dettaglio: `{mostrata.get('prima', '')}` → `{mostrata.get('dopo', '')}`)"
                     if mostrata.get("prima") or mostrata.get("dopo") else "")
        else:
            vale = (mostrato if mostrato is not None else simbolo).get("vale") or ""
            dom = f"nel riquadro rosso si vede «{vale}»?" if vale else "che simbolo si vede nel riquadro rosso?"
            testa, corpo = f"### B.1 — {dom} (3 volte) [s:F1 0041]", ""
        (lavoro / "controllo-doc.md").write_text(
            f"# Controllo\n\n{testa}\n\n{corpo}\n\n**Risposta:** {risposta}\n", encoding="utf-8")
        rc, out = lancia(lavoro, pdf)
        f = doc / "_raw" / ("registro.csv" if punto is not None else "simboli.csv")
        riga = (leggi_csv(f) or [{}])[0]
        attesi = dict(atteso)
        altre = attesi.pop("altre")
        bene = rc == 0 and f"da guardare: {altre}" in out and all(riga.get(k, "") == v for k, v in attesi.items())
        if mostrato is None and not stato:
            bene = bene and "cambiat" not in out and "senza riga" not in out and "ora e'" not in out
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + nome)
        if not bene:
            print(f"      uscita {rc}; riga {riga}\n      {out.strip()}")


# Un simbolo: la risposta a parole, anche corta, non entra mai come carattere del .md
caso("simbolo: una conferma che verifica.py non riconosce («giusto») non e' una conferma, e la risposta si prende",
     simbolo={"vale": "α", "conferma": "giusto", "chi": "qualcuno"}, risposta="`ṁ`",
     atteso={"conferma": "ṁ", "chi": "Prova", "altre": 0})
caso("simbolo: un sì scritto a una riga senza valore proposto non la conferma, e la risposta si prende",
     simbolo={"vale": "", "stato": "da decidere", "conferma": "si", "chi": "qualcuno"}, risposta="`ṁ`",
     atteso={"conferma": "ṁ", "chi": "Prova", "altre": 0})
caso("simbolo: «`si’`» con l'apostrofo tipografico e' un si', non il carattere", simbolo={"vale": "α"},
     risposta="`si\u2019`", atteso={"conferma": "ok", "chi": "Prova", "altre": 0})
caso("simbolo: «`sì`» con l'accento scomposto e' un si', non il carattere", simbolo={"vale": "α"},
     risposta="`si\u0300`", atteso={"conferma": "ok", "chi": "Prova", "altre": 0})
caso("punto: una risposta nuova a un punto gia' deciso non lo riscrive, e va da guardare",
     punto={"prima": "a b", "dopo": "ab", "esito": "correggi", "chi": "Prima persona"}, risposta="no, va lasciato com'e'",
     atteso={"esito": "correggi", "chi": "Prima persona", "altre": 1})
caso("simbolo: «No.» non diventa il carattere, resta da guardare", simbolo={"vale": "α"}, risposta="No.",
     atteso={"conferma": "", "altre": 1})
caso("simbolo: «non» non diventa il carattere, resta da guardare", simbolo={"vale": "α"}, risposta="non",
     atteso={"conferma": "", "altre": 1})
caso("simbolo: un carattere senza apici inversi resta da guardare", simbolo={"vale": "α"}, risposta="ṁ",
     atteso={"conferma": "", "altre": 1})
caso("simbolo: il carattere fra apici inversi e' la conferma", simbolo={"vale": "α"}, risposta="`ṁ`",
     atteso={"conferma": "ṁ", "chi": "Prova", "altre": 0})
caso("simbolo: «ok» conferma la proposta", simbolo={"vale": "α"}, risposta="ok",
     atteso={"conferma": "ok", "chi": "Prova", "altre": 0})
caso("simbolo senza proposta: «ok» resta da guardare", simbolo={"vale": ""}, risposta="ok",
     atteso={"conferma": "", "altre": 1})

# una correzione che non si e' applicata: la voce mostra il testo che la correzione cercava, che il .md non ha. Il testo
# che la persona scrive al suo posto cercherebbe lo stesso testo, e tornerebbe come voce uguale: non si scrive, e resta
# da guardare
caso("correzione non applicata: il testo che la persona vede non diventa una correzione di un testo che il .md non ha",
     punto={"tipo": "correzione non applicata", "md": "(60-120 and 39.0-", "prima": "", "dopo": ""},
     risposta="sbagliato: «(60-120 and 39.0-» → «27.5-35.0 C and 39.0-63.8%»", atteso={"esito": "", "prima": "",
                                                                                     "altre": 1})

# Un punto: «ok» vale come correzione solo se verifica.py la puo' portare nel .md
caso("punto con prima e dopo: «ok» e' la correzione", punto={"prima": "a b", "dopo": "ab"}, risposta="ok",
     atteso={"esito": "correggi", "chi": "Prova", "altre": 0})
caso("punto con il solo prima: «ok» non chiude il punto come giusto", punto={"prima": "doppia doppia", "dopo": ""},
     risposta="ok", atteso={"esito": "", "altre": 1})
caso("punto con il solo dopo: «ok» non chiude il punto come giusto", punto={"prima": "", "dopo": "ab"},
     risposta="ok", atteso={"esito": "", "altre": 1})
caso("punto senza proposta: «ok» dice che il .md e' giusto", punto={"prima": "", "dopo": ""}, risposta="ok",
     atteso={"esito": "ok", "chi": "Prova", "altre": 0})
caso("punto: una risposta a parole resta da guardare", punto={"prima": "a b", "dopo": "ab"},
     risposta="no, va lasciato com'e'", atteso={"esito": "", "altre": 1})

# «È sbagliato» con il testo uguale al pezzo del .md: il .md era giusto, e la proposta che lo rovinerebbe non entra. Il
# punto si chiude con «ok», l'esito che la verifica tiene, e il prima e il dopo della proposta restano come sono
MD_GIUSTO = "controllo della persona: il testo che vede sulla pagina e' quello del .md, che resta com'e'"
caso("punto: «È sbagliato» con il testo del .md chiude il punto con «ok», e la proposta non entra",
     punto={"md": "Ref. L. Čuček and D. Zheng", "prima": "L. Čuček and", "dopo": "L. Cuˇ ˇcek and"},
     risposta="sbagliato: «L. Čuček and» → «L. Čuček and»",
     atteso={"esito": "ok", "chi": "Prova", "commento": MD_GIUSTO, "prima": "L. Čuček and", "dopo": "L. Cuˇ ˇcek and",
             "altre": 0})
caso("punto: il testo del .md con le lettere accentate scritte scomposte e' lo stesso testo",
     punto={"md": "Ref. L. Čuček and D. Zheng", "prima": "L. Čuček and", "dopo": "L. Cuˇ ˇcek and"},
     risposta="sbagliato: «L. Čuček and» → «L. Čuček and»",
     atteso={"esito": "ok", "chi": "Prova", "commento": MD_GIUSTO, "altre": 0})
caso("punto: il testo del .md con un apice scritto a parole, tradotto come lo scrive leggi, e' il .md",
     punto={"md": "La legge T⁴ vale", "prima": "T⁴", "dopo": "T4"}, risposta="sbagliato: «T⁴» → «T[apice 4]»",
     atteso={"esito": "ok", "chi": "Prova", "commento": MD_GIUSTO, "dopo": "T4", "altre": 0})
caso("punto: il testo uguale al pezzo vale anche se il pezzo sta due volte nella riga, perche' il .md resta com'e'",
     punto={"md": "and so and so", "prima": "and so", "dopo": "andso"}, risposta="sbagliato: «and so» → «and so»",
     atteso={"esito": "ok", "chi": "Prova", "commento": MD_GIUSTO, "altre": 0})
caso("punto: un testo uguale a un pezzo che il .md non porta resta da guardare",
     punto={"md": "Ref. L. Cucek and", "prima": "L. Čuček and", "dopo": "L. Cuˇ ˇcek and"},
     risposta="sbagliato: «L. Čuček and» → «L. Čuček and»", atteso={"esito": "", "chi": "", "altre": 1})

# Un simbolo che coincide con una parola che verifica.py legge come decisione non si puo' scrivere come simbolo
caso("simbolo: «`x`» non diventa un si' alla proposta, resta da guardare", simbolo={"vale": "×"}, risposta="`x`",
     atteso={"conferma": "", "altre": 1})
caso("simbolo: «`s`» non diventa un si' alla proposta, resta da guardare", simbolo={"vale": "×"}, risposta="`s`",
     atteso={"conferma": "", "altre": 1})
caso("simbolo senza proposta: «`ok`» non cancella il carattere, resta da guardare", simbolo={"vale": ""},
     risposta="`ok`", atteso={"conferma": "", "altre": 1})
caso("simbolo: il carattere proposto, fra apici inversi, conferma la proposta", simbolo={"vale": "α"},
     risposta="`α`", atteso={"conferma": "ok", "chi": "Prova", "altre": 0})

# Il campione: «`ok`» fra apici inversi, come lo scrivono le istruzioni del file, e' un ok e non un errore
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    scrivi_csv(doc / "_raw" / "campione.csv", ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"],
               [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    (lavoro / "controllo-doc.md").write_text("# Controllo" + chr(10) * 2 + "### C.1 — frase [c:K1]" + chr(10) * 2
                                             + "**Risposta:** `ok`" + chr(10), encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    riga = (leggi_csv(doc / "_raw" / "campione.csv") or [{}])[0]
    bene = rc == 0 and riga.get("esito") == "ok" and "da guardare: 0" in out
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "campione: «`ok`» fra apici inversi e' un ok, non un errore")
    if not bene:
        print("      uscita " + str(rc) + "; riga " + str(riga) + "; " + out.strip())

A = chr(10)
CAMPI_CAM = ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"]


def caso_campione(nome, risposta, esito_atteso, chi_atteso, altre):
    """Una risposta del campione di un documento: che esito scrive, e se resta da guardare."""
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        doc = lavoro / "doc"
        (doc / "_raw").mkdir(parents=True)
        (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
        scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
        scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
        (lavoro / "controllo-doc.md").write_text("# Controllo" + A + A + "### C.1 — frase [c:K1]" + A + A
                                                 + "**Risposta:** " + risposta + A, encoding="utf-8")
        rc, out = lancia(lavoro, doc / "doc.pdf")
        riga = (leggi_csv(doc / "_raw" / "campione.csv") or [{}])[0]
        esito(nome, rc == 0 and riga.get("esito", "") == esito_atteso and riga.get("chi", "") == chi_atteso
              and f"da guardare: {altre}" in out, f"uscita {rc}; riga {riga}; {out.strip()}")


caso_campione("campione: una risposta che dice che cosa non va e' un errore a nome della persona",
              "manca il segno meno", "errore", "Prova", 1)
caso_campione("campione: «non so» resta aperto, non diventa un errore della persona", "non so", "", "", 1)
caso_campione("campione: «?» resta aperto, non diventa un errore della persona", "?", "", "", 1)
for incerta in ("non lo so", "ok?", "forse", "boh", "non sono sicuro", "non saprei", "non sicuro", "incerto"):
    caso_campione(f"campione: «{incerta}» resta aperto, non diventa un errore della persona", incerta, "", "", 1)

# l'impronta del segno di lettura e' quella dei byte letti: un file riscritto dopo la lettura resta da conservare
GUIDA_LETTI = r'''
import hashlib, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import controllo
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "controllo-x.md"
    f.write_bytes(b"prima")
    letti, testo = controllo.leggi_testo(f)
    f.write_bytes(b"dopo, con una risposta nuova")
    controllo.segna_letto(f, letti)
    print(controllo.impronta_letta(f).read_text(encoding="utf-8") == hashlib.sha256(b"prima").hexdigest(), testo == "prima")
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LETTI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
bene = r.stdout.decode("utf-8", "replace").strip().splitlines()[-1:] == ["True True"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "il segno di lettura porta l'impronta dei byte letti, non del file riscritto dopo")
if not bene:
    print("      " + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# Un simbolo che, tolti i segni in coda, e' un «ok» o una parola di decisione non diventa un carattere
caso("simbolo senza proposta: «`ok.`» non diventa un carattere, resta da guardare", simbolo={"vale": ""}, risposta="`ok.`",
     atteso={"conferma": "", "altre": 1})
caso("simbolo: «`No.`» non diventa un carattere, resta da guardare", simbolo={"vale": "α"}, risposta="`No.`",
     atteso={"conferma": "", "altre": 1})

# Un «ok» vale per la proposta che il file ha mostrato: se nel frattempo e' cambiata, resta da guardare
caso("punto: «ok» a una proposta cambiata dopo il file non applica la proposta nuova", punto={"prima": "a b", "dopo": "ZZ"},
     risposta="ok", atteso={"esito": "", "dopo": "ZZ", "altre": 1}, mostrato={"prima": "a b", "dopo": "ab"})
caso("simbolo: «ok» a un simbolo cambiato dopo il file non conferma il simbolo nuovo", simbolo={"vale": "β"},
     risposta="ok", atteso={"conferma": "", "altre": 1}, mostrato={"vale": "α"})

caso("punto: «ok» a una proposta sparita dopo il file non chiude il punto come giusto", punto={"prima": "", "dopo": ""},
     risposta="ok", atteso={"esito": "", "altre": 1}, mostrato={"prima": "a b", "dopo": "ab"})
caso("punto: «ok» detto a un .md giusto non applica una proposta comparsa dopo il file", punto={"prima": "a b", "dopo": "ab"},
     risposta="ok", atteso={"esito": "", "altre": 1}, mostrato={"prima": "", "dopo": ""})
caso("simbolo: «ok» non conferma un simbolo proposto dopo il file", simbolo={"vale": "α"},
     risposta="ok", atteso={"conferma": "", "altre": 1}, mostrato={"vale": ""})
caso("simbolo: una conferma gia' scritta non si sostituisce, la risposta resta da guardare",
     simbolo={"vale": "α", "conferma": "ok", "chi": "una persona"}, risposta="`β`",
     atteso={"conferma": "ok", "chi": "una persona", "altre": 1})
caso("punto: «ok» a un punto che la verifica non ha piu' resta da guardare", punto={"prima": "a b", "dopo": "ab"},
     risposta="ok", atteso={"esito": "", "altre": 1}, stato="chiuso")
caso_campione("campione: «`ok`.», fra apici inversi e con il punto, e' un ok", "`ok`.", "ok", "Prova", 0)


# una voce chiesta di nuovo porta nel commento la risposta di prima: un «ok» la supera, e il commento si vuota; un
# commento d'altra forma resta com'e', e un errore nuovo scrive il suo
def caso_richiesta(nome, commento, risposta, esito_atteso, commento_atteso):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        doc = lavoro / "doc"
        (doc / "_raw").mkdir(parents=True)
        (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
        scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
        scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM,
                   [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x", "commento": commento}])
        (lavoro / "controllo-doc.md").write_text("# Controllo" + A + A + "### C.1 — frase [c:K1]" + A + A
                                                 + "**Risposta:** " + risposta + A, encoding="utf-8")
        rc, out = lancia(lavoro, doc / "doc.pdf")
        riga = (leggi_csv(doc / "_raw" / "campione.csv") or [{}])[0]
        esito(nome, rc == 0 and riga.get("esito", "") == esito_atteso and riga.get("commento", "") == commento_atteso,
              f"uscita {rc}; riga {riga}; {out.strip()}")


RICHIESTA = ("da richiedere: il testo scritto va oltre la frase segnata; "
             "risposta di prima: sbagliato: Il valore e' 3")
caso_richiesta("campione: «ok» a una voce chiesta di nuovo vuota il commento con la risposta di prima",
               RICHIESTA, "ok", "ok", "")
caso_richiesta("campione: «ok» a una voce con un commento d'altra forma lo lascia com'e'",
               "estratta nel secondo giro", "ok", "ok", "estratta nel secondo giro")
caso_richiesta("campione: un errore nuovo a una voce chiesta di nuovo scrive il suo commento",
               RICHIESTA, "manca il segno meno", "errore", "manca il segno meno")

# una risposta andata a capo dopo **Risposta:** si legge
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    (lavoro / "controllo-doc.md").write_text("# Controllo" + A + A + "### C.1 — frase [c:K1]" + A + A + "**Risposta:** " + A
                                             + "manca il segno meno" + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    riga = (leggi_csv(doc / "_raw" / "campione.csv") or [{}])[0]
    esito("una risposta scritta sulla riga dopo **Risposta:** si legge", rc == 0 and riga.get("esito") == "errore"
          and riga.get("commento") == "manca il segno meno", f"uscita {rc}; riga {riga}; {out.strip()}")

# leggi-campione-libro: una risposta senza riga, o di una sezione senza campione, resta da guardare, e non ferma niente
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    scrivi_csv(libro / "_raw" / "campione-01-uno.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    (lavoro / "controllo-libro-campione.md").write_text(
        "# Controllo" + A + A + "### 1. frase [c:01-uno:K9]" + A + A + "**Risposta:** manca il segno meno" + A + A
        + "### 2. frase [c:02-due:K1]" + A + A + "**Risposta:** ok" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro, azione="leggi-campione-libro")
    esito("leggi-campione-libro: le risposte senza riga o senza campione restano da guardare, senza fermarsi",
          rc == 0 and out.count("(senza riga)") == 2 and "Traceback" not in out, f"uscita {rc}; {out.strip()}")

# leggi-campione-libro: una risposta sotto un codice che non si legge resta da guardare, come in leggi
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    scrivi_csv(libro / "_raw" / "campione-01-uno.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    (lavoro / "controllo-libro-campione.md").write_text(
        "# Controllo" + A + A + "### 1. frase [c:01-uno:K1" + A + A + "**Risposta:** manca il segno meno" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro, azione="leggi-campione-libro")
    esito("leggi-campione-libro: una risposta sotto un codice illeggibile resta da guardare",
          rc == 0 and "senza codice" in out and "manca il segno meno" in out, f"uscita {rc}; {out.strip()}")

# leggi senza il file del controllo dice perche', senza fermarsi su un errore di Python
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    rc, out = lancia(lavoro, doc / "doc.pdf")
    esito("leggi senza il file del controllo lo dice, senza un errore di Python",
          rc != 0 and "il file del controllo" in out and "Traceback" not in out, f"uscita {rc}; {out.strip()[-300:]}")

# Una risposta lasciata vuota resta vuota: il titolo della parte dopo non e' una risposta; e una risposta sotto un codice
# che non si legge non si perde
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [{"id": "P1", "pagina": "1", "md": "x"}])
    (lavoro / "controllo-doc.md").write_text(
        "# Controllo" + A + A + "### A.1 — punto [p:P1]" + A + A + "**Risposta:** " + A + A + "## B — Caratteri del PDF" + A + A
        + "### B.9 — voce toccata [p:P2" + A + A + "**Risposta:** no, va scritto a-b" + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    esito("una risposta vuota prima di un titolo resta vuota, e una sotto un codice illeggibile resta da guardare",
          rc == 0 and "risposte lette: 1" in out and "punto P1" not in out and "senza codice" in out, f"uscita {rc}; {out.strip()}")
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    scrivi_csv(libro / "_raw" / "campione-01-uno.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    scrivi_csv(libro / "_raw" / "campione-02-due.csv", CAMPI_CAM, [{"id": "K2", "tipo": "frase", "pagina": "2", "nel_md": "y"}])
    (lavoro / "controllo-libro-campione.md").write_text(
        "# Controllo" + A + A + "## 01-uno" + A + A + "### 1. frase [c:01-uno:K1]" + A + A + "**Risposta:** " + A + A
        + "## Sezione 02-due" + A + A + "### 2. frase [c:02-due:K2]" + A + A + "**Risposta:** ok" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro, azione="leggi-campione-libro")
    k1 = (leggi_csv(libro / "_raw" / "campione-01-uno.csv") or [{}])[0]
    esito("leggi-campione-libro: l'ultima voce di una sezione lasciata vuota resta aperta",
          rc == 0 and k1.get("esito") == "" and "risposte lette: 1" in out, f"uscita {rc}; K1 {k1}; {out.strip()}")

# Una riga del campione gia' rivista non si sostituisce; una risposta su piu' righe, o dopo un'etichetta toccata, o in
# grassetto sulla riga dopo, si legge intera
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [{"id": "P1", "pagina": "1", "md": "x", "prima": "a b", "dopo": "ab"}])
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [
        {"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x", "esito": "errore", "chi": "una persona", "commento": "manca il meno"},
        {"id": "K2", "tipo": "frase", "pagina": "1", "nel_md": "y"}, {"id": "K3", "tipo": "frase", "pagina": "1", "nel_md": "z"}])
    (lavoro / "controllo-doc.md").write_text(
        "# Controllo" + A + A + "### A.1 — punto [p:P1]" + A + A + "(per chi vuole il dettaglio: `a b` → `ab`)" + A + A
        + "**Risposta**: ok" + A + A + "### C.1 — frase [c:K1]" + A + A + "**Risposta:** ok" + A + A
        + "### C.2 — frase [c:K2]" + A + A + "**Risposta:** no" + A + "va scritto a-b, con il trattino" + A + A
        + "### C.3 — frase [c:K3]" + A + A + "**Risposta:**" + A + "**no**, manca una lettera" + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    reg = (leggi_csv(doc / "_raw" / "registro.csv") or [{}])[0]
    cam = {r["id"]: r for r in leggi_csv(doc / "_raw" / "campione.csv")}
    esito("un'etichetta toccata, una risposta su piu' righe o in grassetto si leggono; una riga gia' rivista resta",
          rc == 0 and reg.get("esito") == "correggi" and cam["K1"].get("esito") == "errore" and cam["K1"].get("chi") == "una persona"
          and cam["K2"].get("commento") == "no va scritto a-b, con il trattino" and cam["K3"].get("commento") == "**no**, manca una lettera",
          f"uscita {rc}; registro {reg}; campione {cam}; {out.strip()}")

# Una risposta il cui codice non ha piu' la sua riga non si perde: resta da guardare
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    (lavoro / "controllo-doc.md").write_text(
        "# Controllo" + A + A + "### A.1 — punto [p:P9]" + A + A + "**Risposta:** ok" + A + A
        + "### B.1 — che simbolo si vede nel riquadro rosso? (3 volte) [s:F1 0042]" + A + A + "**Risposta:** `b`" + A + A
        + "### C.1 — frase [c:K9]" + A + A + "**Risposta:** manca il segno meno" + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    esito("tre risposte senza la loro riga restano da guardare, e nessuna si perde",
          rc == 0 and "da guardare: 3" in out and out.count("senza riga") == 3, f"uscita {rc}; {out.strip()}")

# Un libro: il registro e il campione sono di una sezione, la tabella dei simboli e' una sola, senza suffisso,
# come la scrive verifica.py; una conferma scritta altrove non arriverebbe mai alla verifica
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(libro / "_raw" / "registro-01-uno.csv", CAMPI_REG, [])
    scrivi_csv(libro / "_raw" / "simboli.csv", CAMPI_SIM, [{"font": "F1", "codice": "0041", "vale": "α",
                                                            "stato": "proposta", "occorrenze": "3"}])
    (lavoro / "controllo-libro-01-uno.md").write_text("# Controllo" + A + A + "### B.1 — nel riquadro rosso si vede «α»? (3 volte) [s:F1 0041]"
                                                      + A + A + "**Risposta:** ok" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro / "libro.pdf", "--nome", "01-uno")
    riga = (leggi_csv(libro / "_raw" / "simboli.csv") or [{}])[0]
    esito("libro con --nome: «ok» a un simbolo conferma la riga della tabella dei simboli del libro",
          rc == 0 and riga.get("conferma") == "ok" and riga.get("chi") == "Prova"
          and not (libro / "_raw" / "simboli-01-uno.csv").exists(), f"uscita {rc}; riga {riga}; {out.strip()}")
    rc, out = lancia(lavoro, libro / "libro.pdf")
    esito("libro senza --nome: dice che serve --nome, senza fermarsi su un errore di Python",
          rc != 0 and "--nome" in out and "Traceback" not in out, f"uscita {rc}; {out.strip()[-400:]}")

# Un simbolo confermato nel capitolo 01-uno compare nel capitolo 02-due: il controllo del 02-due ne chiede un esempio.
# Un «ok» lo conferma anche li'; un altro simbolo dice che li' il carattere e' disegnato diverso, e la riga li' non vale,
# e li' vale il simbolo scritto, nella colonna rifiuti; un «no» senza simbolo lascia vuoto il simbolo, che la pagina
# dopo chiede
for risposta, attesa in (("ok", ("[\"01-uno\", \"02-due\"]", "")), ("`β`", ("[\"01-uno\"]", "[\"02-due\"]")),
                         ("no", ("[\"01-uno\"]", "[\"02-due\"]")), ("`no`", ("[\"01-uno\"]", "[\"02-due\"]"))):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        libro = lavoro / "libro"
        (libro / "_raw").mkdir(parents=True)
        (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
        scrivi_csv(libro / "_raw" / "registro-02-due.csv", CAMPI_REG, [])
        scrivi_csv(libro / "_raw" / "simboli.csv", CAMPI_SIM + ["sezioni", "confermata_in"],
                   [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "5",
                     "conferma": "ok", "chi": "Ada", "sezioni": json.dumps(["01-uno"]),
                     "confermata_in": json.dumps(["01-uno"])}])
        (libro / "_raw" / "simboli-conteggi.json").write_text(json.dumps(
            {"01-uno": {"F1	0041": {"n": 3}}, "02-due": {"F1	0041": {"n": 2}}}), encoding="utf-8")
        (lavoro / "controllo-libro-02-due.md").write_text(
            "# Controllo" + A + A + "### B.1 — il carattere segnato in rosso è «α»? (2 volte) [s:F1 0041]" + A + A
            + "**Risposta:** " + risposta + A, encoding="utf-8")
        rc, out = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due")
        riga = (leggi_csv(libro / "_raw" / "simboli.csv") or [{}])[0]
        esito(f"un simbolo confermato in un altro capitolo chiede qui un esempio, e «{risposta}» lo "
              + {"ok": "conferma anche qui", "`β`": "rifiuta qui, dove vale il simbolo scritto",
                 "no": "rifiuta qui, e il simbolo resta da chiedere",
                 "`no`": "fra apici inversi rifiuta qui, e il simbolo resta da chiedere"}[risposta],
              rc == 0 and (riga.get("confermata_in"), riga.get("rifiutata_in") or "") == attesa
              and riga.get("conferma") == "ok" and riga.get("chi") == "Ada"
              and "da guardare: 0" in out
              and json.loads(riga.get("rifiuti") or "{}") == {"ok": {}, "`β`": {"02-due": {"simbolo": "β", "chi": "Prova"}},
                                                         "no": {"02-due": ""}, "`no`": {"02-due": ""}}[risposta],
              f"uscita {rc}; riga {riga}; {out.strip()[-400:]}")

# Dopo un «no» senza simbolo la pagina del capitolo chiede quale simbolo si vede, senza proposta: la risposta lo scrive
# nella colonna rifiuti, e da li' vale in quel capitolo
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(libro / "_raw" / "registro-02-due.csv", CAMPI_REG, [])
    scrivi_csv(libro / "_raw" / "simboli.csv", CAMPI_SIM + ["sezioni", "confermata_in", "rifiutata_in", "rifiuti"],
               [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "5",
                 "conferma": "ok", "chi": "Ada", "sezioni": json.dumps(["01-uno"]),
                 "confermata_in": json.dumps(["01-uno"]), "rifiutata_in": json.dumps(["02-due"]),
                 "rifiuti": json.dumps({"02-due": ""})}])
    (libro / "_raw" / "simboli-conteggi.json").write_text(json.dumps(
        {"01-uno": {"F1	0041": {"n": 3}}, "02-due": {"F1	0041": {"n": 2}}}), encoding="utf-8")
    (lavoro / "controllo-libro-02-due.md").write_text(
        "# Controllo" + A + A + "### B.1 — che simbolo è il carattere segnato in rosso? (2 volte) [s:F1 0041]" + A + A
        + "**Risposta:** " + A, encoding="utf-8")
    rc_d, out_d = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due", azione="domande")
    try:
        voci = json.JSONDecoder().raw_decode(out_d[out_d.index("{"):])[0]["voci"]
        domanda = [v["finestra"]["question"] for v in voci if v["codice"] == "s:F1 0041"][0]
    except (ValueError, IndexError, KeyError):
        domanda = out_d[-300:]
    (lavoro / "controllo-libro-02-due.md").write_text(
        "# Controllo" + A + A + "### B.1 — che simbolo è il carattere segnato in rosso? (2 volte) [s:F1 0041]" + A + A
        + "**Risposta:** `β.`" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due", "--chi", "Bea")
    riga = (leggi_csv(libro / "_raw" / "simboli.csv") or [{}])[0]
    esito("dopo un «no» senza simbolo la pagina chiede quale simbolo si vede, senza riproporre il rifiutato, e la "
          "risposta vale in quel capitolo, a nome di chi l'ha scritta e senza il punto in coda",
          rc_d == 0 and "che simbolo" in domanda.lower() and "α" not in domanda
          and rc == 0 and json.loads(riga.get("rifiuti") or "{}") == {"02-due": {"simbolo": "β", "chi": "Bea"}}
          and "da guardare: 0" in out
          and riga.get("conferma") == "ok", f"domanda {domanda!r}; uscita {rc}; riga {riga}; {out.strip()[-400:]}")

# Le risposte che restano da guardare senza toccare la colonna rifiuti. Dopo un «no», nel ramo della domanda senza
# proposta: una risposta data alla domanda di prima, con la proposta, e' per un'altra pagina e va rifatta con prepara;
# «ok» o «È corretto» alla domanda «che simbolo e'» non dicono un simbolo; «`_x`» e' un simbolo che la verifica non
# farebbe entrare. Nel ramo dell'esempio dovuto, senza un «no» prima: «`no*`», che la verifica non farebbe entrare, e
# una cella rifiuti che non si legge, che non si riscrive con il solo capitolo di oggi; e una parola di decisione fra
# apici inversi che la verifica legge come un si' («`yes`», «`s`», «`sí`», «`x`»), o un simbolo con il «?», che non sono
# un «no». In tutti i casi la colonna rifiuti resta com'era
DOMANDA_VECCHIA = "il carattere segnato in rosso è «α»?"
DOMANDA_NUOVA = "che simbolo è il carattere segnato in rosso?"
# (attesa_out: il pezzo che l'uscita deve portare; la riga da guardare di «ok» e di «È corretto» e' la risposta nuda,
# senza la ragione di un'altra domanda)
for nome, domanda_f, risposta, rif_in, rifiuti, attesa_out in (
        ("la domanda di prima, con la proposta", DOMANDA_VECCHIA, "`β`", ["02-due"], json.dumps({"02-due": ""}),
         "carattere F1 0041: `β` (il simbolo proposto e' cambiato dopo il file: va rifatto con prepara)"),
        ("«ok» a «che simbolo e'»", DOMANDA_NUOVA, "ok", ["02-due"], json.dumps({"02-due": ""}),
         "carattere F1 0041: ok\n"),
        ("«È corretto» a «che simbolo e'»", DOMANDA_NUOVA, "È corretto", ["02-due"], json.dumps({"02-due": ""}),
         "carattere F1 0041: È corretto\n"),
        ("«`_x`» a «che simbolo e'», che la verifica non farebbe entrare", DOMANDA_NUOVA, "`_x`", ["02-due"],
         json.dumps({"02-due": ""}), "carattere F1 0041: `_x`\n"),
        ("«`no*`» all'esempio, che la verifica non farebbe entrare", DOMANDA_VECCHIA, "`no*`", [], "",
         "carattere F1 0041: `no*`\n"),
        ("«`yes`» all'esempio, che la verifica legge come un si' o come una domanda e non e' un «no»", DOMANDA_VECCHIA, "`yes`", [], "",
         "carattere F1 0041: `yes`\n"),
        ("«`s`» all'esempio, che la verifica legge come un si' o come una domanda e non e' un «no»", DOMANDA_VECCHIA, "`s`", [], "",
         "carattere F1 0041: `s`\n"),
        ("«`sí`» all'esempio, che la verifica legge come un si' o come una domanda e non e' un «no»", DOMANDA_VECCHIA, "`sí`", [], "",
         "carattere F1 0041: `sí`\n"),
        ("«`x`» all'esempio, che la verifica legge come un si' o come una domanda e non e' un «no»", DOMANDA_VECCHIA, "`x`", [], "",
         "carattere F1 0041: `x`\n"),
        ("«`β?`» all'esempio, che la verifica legge come un si' o come una domanda e non e' un «no»", DOMANDA_VECCHIA, "`β?`", [], "",
         "carattere F1 0041: `β?`\n"),
        ("una cella rifiuti che non si legge", DOMANDA_VECCHIA, "`β`", [], "{non json",
         "carattere F1 0041: `β` (la colonna rifiuti di questa riga non si legge: va ripresa da una copia della "
         "tabella)")):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        libro = lavoro / "libro"
        (libro / "_raw").mkdir(parents=True)
        (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
        scrivi_csv(libro / "_raw" / "registro-02-due.csv", CAMPI_REG, [])
        scrivi_csv(libro / "_raw" / "simboli.csv", CAMPI_SIM + ["sezioni", "confermata_in", "rifiutata_in", "rifiuti"],
                   [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "5",
                     "conferma": "ok", "chi": "Ada", "sezioni": json.dumps(["01-uno"]),
                     "confermata_in": json.dumps(["01-uno"]), "rifiutata_in": json.dumps(rif_in) if rif_in else "",
                     "rifiuti": rifiuti}])
        (libro / "_raw" / "simboli-conteggi.json").write_text(json.dumps(
            {"01-uno": {"F1	0041": {"n": 3}}, "02-due": {"F1	0041": {"n": 2}}}), encoding="utf-8")
        (lavoro / "controllo-libro-02-due.md").write_text(
            "# Controllo" + A + A + f"### B.1 — {domanda_f} (2 volte) [s:F1 0041]" + A + A
            + "**Risposta:** " + risposta + A, encoding="utf-8")
        rc, out = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due", "--chi", "Bea")
        riga = (leggi_csv(libro / "_raw" / "simboli.csv") or [{}])[0]
        esito(f"{nome}: la risposta resta da guardare e la colonna rifiuti resta com'era",
              rc == 0 and "da guardare: 1" in out and attesa_out in out.replace("\r\n", "\n")
              and (riga.get("rifiuti") or "") == rifiuti
              and (riga.get("rifiutata_in") or "") == (json.dumps(rif_in) if rif_in else "")
              and riga.get("confermata_in") == json.dumps(["01-uno"]),
              f"uscita {rc}; riga {riga}; {out.strip()[-400:]}")

# Un --chi di soli spazi non e' un nome: leggi si ferma prima di scrivere, e la colonna rifiuti resta com'era (la verifica
# non farebbe entrare un simbolo scritto a nome di nessuno, e la risposta si perderebbe)
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(libro / "_raw" / "registro-02-due.csv", CAMPI_REG, [])
    scrivi_csv(libro / "_raw" / "simboli.csv", CAMPI_SIM + ["sezioni", "confermata_in", "rifiutata_in", "rifiuti"],
               [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "5",
                 "conferma": "ok", "chi": "Ada", "sezioni": json.dumps(["01-uno"]),
                 "confermata_in": json.dumps(["01-uno"]), "rifiutata_in": json.dumps(["02-due"]),
                 "rifiuti": json.dumps({"02-due": ""})}])
    (libro / "_raw" / "simboli-conteggi.json").write_text(json.dumps(
        {"01-uno": {"F1	0041": {"n": 3}}, "02-due": {"F1	0041": {"n": 2}}}), encoding="utf-8")
    (lavoro / "controllo-libro-02-due.md").write_text(
        "# Controllo" + A + A + f"### B.1 — {DOMANDA_NUOVA} (2 volte) [s:F1 0041]" + A + A
        + "**Risposta:** `β`" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due", "--chi", "  ")
    riga = (leggi_csv(libro / "_raw" / "simboli.csv") or [{}])[0]
    esito("leggi con un --chi di soli spazi si ferma e dice che serve il nome, senza scrivere la colonna rifiuti",
          rc != 0 and "serve --chi" in out and "Traceback" not in out
          and riga.get("rifiuti") == json.dumps({"02-due": ""}), f"uscita {rc}; riga {riga}; {out.strip()[-400:]}")

# Nel capitolo dove la persona ha scritto il suo simbolo, una risposta alla riga non diventa la conferma del libro, che
# vale negli altri capitoli, nemmeno quando la colonna conferma e' stata riscritta con un valore che non si riconosce:
# resta da guardare, e la riga resta com'era
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(libro / "_raw" / "registro-02-due.csv", CAMPI_REG, [])
    prima = {"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "5",
             "conferma": "giusto", "chi": "Ada", "sezioni": json.dumps(["01-uno"]),
             "confermata_in": json.dumps(["01-uno"]), "rifiutata_in": json.dumps(["02-due"]),
             "rifiuti": json.dumps({"02-due": {"simbolo": "β", "chi": "Bea"}})}
    scrivi_csv(libro / "_raw" / "simboli.csv", CAMPI_SIM + ["sezioni", "confermata_in", "rifiutata_in", "rifiuti"], [prima])
    (libro / "_raw" / "simboli-conteggi.json").write_text(json.dumps(
        {"01-uno": {"F1	0041": {"n": 3}}, "02-due": {"F1	0041": {"n": 2}}}), encoding="utf-8")
    (lavoro / "controllo-libro-02-due.md").write_text(
        "# Controllo" + A + A + "### B.1 — il carattere segnato in rosso è «α»? (2 volte) [s:F1 0041]" + A + A
        + "**Risposta:** `γ`" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due", "--chi", "Cleo")
    riga = (leggi_csv(libro / "_raw" / "simboli.csv") or [{}])[0]
    esito("nel capitolo con il suo simbolo una risposta alla riga resta da guardare, e non diventa la conferma del libro",
          rc == 0 and "da guardare: 1" in out and "la conferma del libro non si scrive da qui" in out
          and all(riga.get(c) == prima[c] for c in ("conferma", "chi", "confermata_in", "rifiutata_in", "rifiuti")),
          f"uscita {rc}; riga {riga}; {out.strip()[-400:]}")

# leggi-campione-libro: le stesse regole del campione, «`ok`» fra apici inversi compreso
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "libro").mkdir()
    (lavoro / "libro" / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    rc, out = lancia(lavoro, lavoro / "libro" / "libro.pdf", "--chi", "  ", azione="leggi-campione-libro")
    esito("leggi-campione-libro con un --chi di soli spazi si ferma e dice che serve il nome",
          rc != 0 and "serve --chi" in out and "Traceback" not in out, f"uscita {rc}; {out.strip()[-400:]}")
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    scrivi_csv(libro / "_raw" / "campione-01-uno.csv", CAMPI_CAM,
               [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"},
                {"id": "K2", "tipo": "frase", "pagina": "2", "nel_md": "y"}])
    (lavoro / "controllo-libro-campione.md").write_text(
        "# Controllo" + A + A + "### 1. frase, pagina 1 [c:01-uno:K1]" + A + A + "**Risposta:** `ok`" + A + A
        + "### 2. frase, pagina 2 [c:01-uno:K2]" + A + A + "**Risposta:** non so" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro, azione="leggi-campione-libro")
    righe = {r["id"]: r for r in leggi_csv(libro / "_raw" / "campione-01-uno.csv")}
    esito("leggi-campione-libro: «`ok`» e' un ok, e «non so» resta aperto",
          rc == 0 and righe["K1"].get("esito") == "ok" and righe["K2"].get("esito") == "" and "errori: 0" in out,
          f"uscita {rc}; righe {righe}; {out.strip()}")

# leggi-campione-libro: una risposta a una riga gia' rivista resta da guardare, e non conta fra gli errori
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    scrivi_csv(libro / "_raw" / "campione-01-uno.csv", CAMPI_CAM,
               [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x", "esito": "ok", "chi": "una persona"},
                {"id": "K2", "tipo": "frase", "pagina": "2", "nel_md": "y"}])
    (lavoro / "controllo-libro-campione.md").write_text(
        "# Controllo" + A + A + "### 1. frase, pagina 1 [c:01-uno:K1]" + A + A + "**Risposta:** ok" + A + A
        + "### 2. frase, pagina 2 [c:01-uno:K2]" + A + A + "**Risposta: ok**" + A, encoding="utf-8")
    rc, out = lancia(lavoro, libro, azione="leggi-campione-libro")
    righe = {r["id"]: r for r in leggi_csv(libro / "_raw" / "campione-01-uno.csv")}
    esito("leggi-campione-libro: una risposta a una riga gia' rivista non e' un errore, e «**Risposta: ok**» si legge",
          rc == 0 and righe["K1"].get("chi") == "una persona" and righe["K2"].get("esito") == "ok" and "errori: 0" in out
          and "riga gia' rivista" in out, f"uscita {rc}; righe {righe}; {out.strip()}")

# prepara e campione-libro non cancellano un file con risposte: il file di prima resta accanto, e lo si dice
GUIDA_CONSERVA = r'''
import sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import controllo
cart = Path(sys.argv[2])
(cart / "con.md").write_text("# C" + chr(10) + chr(10) + "### C.1 [c:K1]" + chr(10) + chr(10) + "**Risposta:** manca il meno" + chr(10), encoding="utf-8")
(cart / "senza.md").write_text("# C" + chr(10) + chr(10) + "### C.1 [c:K1]" + chr(10) + chr(10) + "**Risposta:** " + chr(10), encoding="utf-8")
controllo.conserva_risposte(cart / "con.md")
controllo.conserva_risposte(cart / "senza.md")
print(sorted(f.name[:4] + ("+" if "manca il meno" in f.read_text(encoding="utf-8") else "") for f in cart.iterdir()))
'''
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CONSERVA, str(QUI), t], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    esito("un file del controllo con risposte resta accanto prima di essere riscritto, e uno senza no",
          r.returncode == 0 and out.splitlines()[-1:] == ["['con-+', 'senz']"] and "AVVISO - con.md portava 1 risposte" in out,
          out[-400:])

# prepara, su un documento senza voci, mette accanto un file del controllo che porta una risposta, anche scritta
# con l'etichetta senza grassetto, e lo dice
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    (lavoro / "controllo-doc.md").write_text("# Controllo" + A + A + "### C.1 — frase [c:K1]" + A + A
                                            + "Risposta: manca il segno meno" + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf", azione="prepara")
    copie = [f for f in lavoro.glob("controllo-doc-*.md") if "manca il segno meno" in f.read_text(encoding="utf-8")]
    esito("prepara mette accanto un file del controllo con una risposta, anche senza grassetto",
          rc == 0 and len(copie) == 1 and "AVVISO - controllo-doc.md portava 1 risposte" in out, f"uscita {rc}; {out.strip()}")

# le forme di «ok» al femminile, «okay», «tutto ok», «esatto», e l'etichetta in minuscolo
for risposta in ("giusta", "tutto ok", "okay", "esatto", "è giusto", "ok, giusto", "sì, va bene", "E\u2019 giusto", "si\u2019"):
    caso_campione(f"«{risposta}» nel campione e' un ok", risposta, "ok", "Prova", 0)

caso_campione("campione: «non va bene» e' un errore, non un ok", "non va bene", "errore", "Prova", 1)
for dubbio in ("manca il meno, non sono sicuro", "manca il meno, forse", "manca il meno? non ne sono sicuro"):
    caso_campione(f"campione: «{dubbio}» resta aperto, non diventa un errore della persona", dubbio, "", "", 1)
caso_campione("campione: «**ok**» in grassetto e' un ok", "**ok**", "ok", "Prova", 0)
for titolo in ("## 3 Risultati", "### 3.1 Metodi", "## Introduzione", "### 3. Metodi"):
    caso_campione(f"campione: una risposta sulla riga dopo che comincia con «{titolo[:3]}» si legge", A + titolo,
                  "errore", "Prova", 1)

# il file come prepara lo scrive: dopo l'ultima voce di una parte vengono il titolo della parte dopo e le sue istruzioni,
# che non sono della persona: l'«ok» alla voce prima si legge
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [{"id": "P1", "pagina": "1", "md": "x", "prima": "a b", "dopo": "ab"}])
    scrivi_csv(doc / "_raw" / "simboli.csv", CAMPI_SIM, [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta",
                                                          "occorrenze": "3", "conferma": "", "chi": ""}])
    (lavoro / "controllo-doc.md").write_text(
        "# Controllo" + A + A + "## A — Punti aperti" + A + A + "Per ogni punto..." + A + A + "### A.1 — punto [p:P1]" + A + A
        + "(per chi vuole il dettaglio: `a b` → `ab`)" + A + A + "**Risposta:** ok" + A + A
        + "## B — Caratteri del PDF" + A + A + "Il PDF scrive alcuni simboli con codici suoi." + A + A
        + "### B.1 — nel riquadro rosso si vede «α»? (3 volte) [s:F1 0041]" + A + A + "**Risposta:** ok" + A + A
        + "## C — Campione a caso" + A + A + "Voci che la verifica ha confermato." + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    reg = (leggi_csv(doc / "_raw" / "registro.csv") or [{}])[0]
    sim = (leggi_csv(doc / "_raw" / "simboli.csv") or [{}])[0]
    esito("dopo l'ultima voce di una parte, il titolo e le istruzioni della parte dopo non sono la risposta",
          rc == 0 and reg.get("esito") == "correggi" and sim.get("conferma") == "ok" and "da guardare: 0" in out,
          f"uscita {rc}; {reg}; {sim}; {out.strip()}")

# una risposta rimasta da guardare tiene il file da conservare: il prepara dopo ne fa la copia
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    (lavoro / "controllo-doc.md").write_text("# Controllo" + A + A + "### C.1 — frase [c:K9]" + A + A
                                            + "**Risposta:** no, va scritto a-b con il trattino" + A, encoding="utf-8")
    rc1, out1 = lancia(lavoro, doc / "doc.pdf")
    rc2, out2 = lancia(lavoro, doc / "doc.pdf", azione="prepara")
    copie = [f for f in lavoro.glob("controllo-doc-*.md") if "trattino" in f.read_text(encoding="utf-8")]
    esito("una risposta rimasta da guardare non segna il file come letto, e prepara ne tiene copia",
          rc1 == 0 and rc2 == 0 and len(copie) == 1 and "AVVISO" in out2, f"uscite {rc1} {rc2}; {out1.strip()} / {out2.strip()}")

# una voce a cui la persona ha tolto il codice: la sua risposta va fra quelle da guardare, e non passa alla voce prima
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [{"id": "P1", "pagina": "1", "md": "x", "prima": "a b", "dopo": "ab"},
                                                          {"id": "P2", "pagina": "2", "md": "y", "prima": "c d", "dopo": "cd"}])
    (lavoro / "controllo-doc.md").write_text(
        "# Controllo" + A + A + "### A.1 — punto, pagina 1 [p:P1]" + A + A + "(per chi vuole il dettaglio: `a b` → `ab`)" + A + A
        + "**Risposta:** " + A + A + "### A.2 — punto, pagina 2" + A + A + "(per chi vuole il dettaglio: `c d` → `cd`)" + A + A
        + "**Risposta:** ok" + A, encoding="utf-8")
    rc, out = lancia(lavoro, doc / "doc.pdf")
    reg = {r["id"]: r for r in leggi_csv(doc / "_raw" / "registro.csv")}
    esito("una voce senza codice: la sua risposta va da guardare, e non passa alla voce prima",
          rc == 0 and reg["P1"].get("esito") == "" and reg["P2"].get("esito") == "" and "senza codice" in out,
          f"uscita {rc}; {reg}; {out.strip()}")

# le risposte che leggi ha gia' letto non fanno una copia a ogni prepara
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG, [])
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    (lavoro / "controllo-doc.md").write_text("# Controllo" + A + A + "### C.1 — frase [c:K1]" + A + A
                                            + "**Risposta:** ok" + A, encoding="utf-8")
    rc1, out1 = lancia(lavoro, doc / "doc.pdf")
    (doc / "_raw" / "campione.csv").unlink()   # senza campione, prepara non ritaglia e non vuole pypdfium2
    rc2, out2 = lancia(lavoro, doc / "doc.pdf", azione="prepara")
    esito("prepara dopo leggi non tiene copia delle risposte gia' lette, e non lo dice",
          rc1 == 0 and rc2 == 0 and "AVVISO" not in out2 and not list(lavoro.glob("controllo-doc-*.md")),
          f"uscite {rc1} {rc2}; {out1.strip()} / {out2.strip()}")

# leggi-campione-libro senza il suo file lo dice a parole
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "libro" / "_raw").mkdir(parents=True)
    rc, out = lancia(lavoro, lavoro / "libro", azione="leggi-campione-libro")
    esito("leggi-campione-libro senza il suo file lo dice, senza un errore di Python",
          rc != 0 and "si scrive con campione-libro" in out and "Traceback" not in out, f"uscita {rc}; {out.strip()}")

# Le parole che verifica.py legge come decisione nella colonna conferma: controllo.py le ricopia, e se
# divergono un simbolo che verifica.py prende per un si' entra come carattere
GUIDA = r"""
import sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import controllo, itertools, verifica
# le parole che verifica.py legge come decisione nella colonna conferma, misurate da valore_attivo: una conferma
# che non e' una decisione vale come il carattere scritto dalla persona
lettere = "abcdefghijklmnopqrstuvwxyz"
# ogni carattere singolo del piano di base di Unicode (un simbolo come «✓» compreso), e le parole di due o tre lettere
singoli = {chr(c) for c in range(0x21, 0x10000) if not 0xD800 <= c <= 0xDFFF and not chr(c).isspace() and chr(c) != "`"}
parole = singoli | {"".join(x) for n in (2, 3) for x in itertools.product(lettere, repeat=n)} | {"sì", "sí", "si'", "va bene", "giusto"}
decise = {w for w in parole if verifica.valore_attivo({"conferma": w, "vale": "#", "stato": "proposta"}) != w}
# controllo.py confronta il simbolo in minuscolo, senza punto ed esclamativo, e scarta quelli con un «?»: ogni
# simbolo che puo' scrivere (da uno a tre caratteri, senza spazi) e che verifica.py prende per una decisione deve
# finire fra le sue decisioni, e ognuna delle sue deve essere davvero una decisione per verifica.py
scrivibili = {w for w in decise if len(w) <= 3 and " " not in w}
# e una conferma gia' scritta e' una conferma per controllo.py quando lo e' per verifica.py
campione = sorted(parole)[::97] + ["giusto", "ok?", "Si.", "no.", "fi", "conferma", ".", "No,", "no grazie", "si, ok"]
uguali = all(controllo.conferma_riconosciuta(w) == (verifica.conferma_simbolo({"conferma": w}) not in ("", "ignota"))
             for w in campione)
# ogni controllo ha il suo esito, cosi' che uno che cade si dica per nome
esiti_g = {"conferme": uguali}
uguali = True
# e le righe da chiedere sono quelle che verifica.py tiene da confermare, per ogni stato, conferma e sezione
import json as j, itertools as it2
for stato, conf, vale, sez in it2.product(("proposta", "da decidere", "segno incerto"), ("", "si", "giusto", "ṁ"),
                                          ("", "α"), ("", "[]", j.dumps(["01-uno"]), j.dumps(["02-due"]))):
    for conf_in, rif_in, presenti in it2.product(("", "[]", j.dumps(["01-uno"]), j.dumps(["02-due"])), ("", j.dumps(["02-due"])),
                                                (None, set(), {("F1", "A")})):
        r = {"font": "F1", "codice": "0041", "stato": stato, "conferma": conf, "vale": vale, "sezioni": sez,
             "confermata_in": conf_in, "rifiutata_in": rif_in}
        # anche con la riga di una tabella scritta prima della colonna confermata_in
        for x in (r, {k: v for k, v in r.items() if k != "confermata_in"}, dict(r, rifiuti=j.dumps({"02-due": "β"})),
                  dict(r, rifiuti=j.dumps({"02-due": {"simbolo": "β", "chi": "Bea"}})), dict(r, rifiuti="{non json"),
                  *(dict(r, rifiuti=j.dumps({"02-due": v})) for v in (
                      None, {"simbolo": None, "chi": "Bea"}, {"simbolo": "giusto", "chi": "Bea"},
                      {"simbolo": "  ", "chi": "Bea"}, {"simbolo": "β"}, {"simbolo": "β", "chi": ""},
                      {"simbolo": "ok", "chi": "Bea"}, {"simbolo": "No.", "chi": "Bea"}, {"simbolo": "β?", "chi": "Bea"},
                      {"simbolo": "β.", "chi": "Bea"}, {"simbolo": "si\u2019", "chi": "Bea"},
                      {"simbolo": "si\u0300", "chi": "Bea"}, {"simbolo": "ok*", "chi": "Bea"},
                      {"simbolo": "_ok", "chi": "Bea"}, {"simbolo": "*si", "chi": "Bea"},
                      {"simbolo": "`β`", "chi": "Bea"}))):
            uguali = uguali and (controllo.da_confermare(x, "02-due", presenti)
                                 == bool(verifica.simboli_da_confermare({1: x}, "02-due", presenti)))
esiti_g["da confermare"] = uguali
# le decisioni scritte con i segni di enfasi intorno («_x», «no*», «*si»), fino a tre caratteri, e i segni da soli
segnate = {a + d + b for d in controllo.DECISIONI_DI_VERIFICA for a in ("", "*", "_") for b in ("", "*", "_", ".")}
candidati = parole | segnate | {"*", "_", ".", "β.", "si" + chr(0x2019), "si" + chr(0x300), "abcd", "αβγδ", "fi.!",
                                "ffl:"}
# ogni simbolo che leggi scrive nella colonna rifiuti - fra apici inversi, un simbolo scritto e uno che vale qui - la
# verifica lo fa entrare nel testo: chi scrive la cella non e' piu' largo di chi la legge
scritti = [w for w in sorted(candidati) if controllo.SIMBOLO.match(f"`{w}`") and controllo.simbolo_scritto(w)
           and controllo.simbolo_valido_qui(w)]
esiti_g["scritti"] = all(verifica.simbolo_del_capitolo_valido(w.rstrip(" .!,;:") or w)
                         and controllo.simbolo_del_capitolo_valido(w.rstrip(" .!,;:") or w) for w in scritti)
# e le due regole danno la stessa risposta su ogni candidato, non solo su quelli che leggi scrive
esiti_g["regole"] = all(verifica.simbolo_del_capitolo_valido(w) == controllo.simbolo_del_capitolo_valido(w)
                        for w in candidati)
# i caratteri presenti nella sezione si leggono anche dai conteggi salvati con il segno iniziale
import tempfile as tf, types as ty
from pathlib import Path as P
with tf.TemporaryDirectory() as d:
    (P(d) / "simboli-conteggi.json").write_text(j.dumps({"02-due": {"F1\t0041": {"n": 2}}}), encoding="utf-8-sig")
    esiti_g["conteggi"] = controllo.presenti_della_sezione(ty.SimpleNamespace(raw=P(d), nome="02-due")) == {("F1", "A")}
esiti_g["decisioni"] = (all(w.strip(".!,;:").lower() in controllo.DECISIONI_DI_VERIFICA or "?" in w for w in scrivibili)
                        and controllo.DECISIONI_DI_VERIFICA <= decise)
print(j.dumps(esiti_g))
"""
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    try:
        esiti_g = json.loads(out.splitlines()[-1]) if r.returncode == 0 else {}
    except (ValueError, IndexError):
        esiti_g = {}
    for chiave, detto in (
            ("decisioni", "le parole di decisione che controllo.py ricopia sono quelle che verifica.py legge come decisione"),
            ("conferme", "una conferma gia' scritta e' una conferma per controllo.py quando lo e' per verifica.py"),
            ("da confermare", "le righe che controllo.py chiede sono quelle che verifica.py tiene da confermare, per ogni "
                              "stato, conferma, sezione e cella rifiuti"),
            ("scritti", "ogni simbolo che leggi scrive nella colonna rifiuti la verifica lo fa entrare nel testo"),
            ("regole", "le due regole del simbolo del capitolo danno la stessa risposta su ogni candidato"),
            ("conteggi", "controllo.py legge i caratteri della sezione dai conteggi salvati con il segno iniziale")):
        esito(detto, esiti_g.get(chiave) is True, out[-400:])

# la frase del campione si mostra come la legge chi legge: senza la citazione, il collegamento e il corsivo, che nel PDF
# non ci sono; una formula, una riga di tabella e una chiusura dei giudici restano com'erano
GUIDA_VISIBILE = r"""
import sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import controllo, json
f = controllo.frase_visibile
print(json.dumps([
    f({"tipo": "frase", "nel_md": "> E-mail address: [a_b@c.com](mailto:a_b@c.com) (A. Neri)."}),
    f({"tipo": "frase", "nel_md": "The *composite* desiccant, **not** the `gel`, works."}),
    f({"tipo": "frase", "nel_md": "The *very **important** result* of the test."}),
    f({"tipo": "frase", "nel_md": "Un `codice *con* asterischi` inline."}),
    f({"tipo": "frase", "nel_md": "Vedi *il [rapporto](x.md) allegato* qui."}),
    f({"tipo": "frase", "nel_md": "[a*b](x.md) e [c*d](y.md)"}),
    f({"tipo": "frase", "nel_md": "*x `a*b` y*"}),
    f({"tipo": "frase", "nel_md": "Vedi [il *vero* rapporto](x.md) qui."}),
    f({"tipo": "formula", "nel_md": "*x* = 1"}),
    f({"tipo": "frase", "nel_md": "the value $*x*$ grows"}),
    f({"tipo": controllo.TIPO_GIUDICI, "nel_md": "[a](b)"}),
    controllo.frase_mostrata({"tipo": "frase", "nel_md": "> E-mail: [anna_neri@c.com](mailto:anna_neri@c.com)"}),
    controllo.frase_mostrata({"tipo": "formula", "nel_md": "x_1"}) != "x_1"]))  # le accentate come codici
"""
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_VISIBILE, str(QUI)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    try:
        visto = json.loads(out.splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    esito("la frase del campione si mostra senza i segni del Markdown, e il trattino basso di un indirizzo non diventa "
          "un pedice; i segni annidati e quelli attorno a un collegamento si tolgono, e gli asterischi dentro un codice "
          "restano, perche' chi legge li vede; un segno dentro l'etichetta di un collegamento non ne appaia uno fuori, "
          "e i segni che abbracciano un codice si appaiano fra loro; formula, tabella e giudici restano com'erano, e "
          "una formula si legge a parole",
          visto == ["E-mail address: a_b@c.com (A. Neri).", "The composite desiccant, not the gel, works.",
                    "The very important result of the test.", "Un codice *con* asterischi inline.",
                    "Vedi il rapporto allegato qui.", "a*b e c*d", "x a*b y", "Vedi il vero rapporto qui.", "*x* = 1",
                    "the value $*x*$ grows", "[a](b)", "E-mail: anna_neri@c.com", True], out[-400:])

# un registro che non e' nella forma che i programmi riscrivono ferma prepara e leggi con la ragione, senza un
# errore del programma e senza scrivere
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    pdf = lavoro / "doc" / "articolo.pdf"
    (raw / "registro.csv").write_text("id;stato;esito;chi" + chr(10) + "<<<<<<< HEAD" + chr(10) + "P1;aperto;;" + chr(10)
                                      + ">>>>>>> altro" + chr(10), encoding="utf-8-sig")
    (lavoro / "controllo-doc.md").write_text("# Controllo" + chr(10), encoding="utf-8")
    prima = (raw / "registro.csv").read_bytes()
    usciti = [lancia(lavoro, pdf, azione=a) for a in ("prepara", "leggi")]
    esito("un registro con i marcatori di un conflitto ferma prepara e leggi, con la ragione e senza scrivere",
          all(rc != 0 and "porta i marcatori di un conflitto" in out and "Traceback" not in out for rc, out in usciti)
          and (raw / "registro.csv").read_bytes() == prima, str(usciti)[-800:])

# leggi, quando la scrittura del registro si ferma, esce con la ragione, senza un errore del programma e prima di
# toccare la tabella dei simboli e il campione
GUIDA_FERMA = r'''
import sys
sys.path.insert(0, sys.argv[1])
import controllo, persona
def ferma(self, *a, **k):
    raise persona.FuoriForma("non si lascia sostituire (PermissionError): un altro programma lo tiene aperto?")
persona.Registro.scrivi = ferma
sys.argv = ["controllo.py", "leggi", sys.argv[2], "--chi", "Prova"]
sys.stdout.reconfigure(encoding="utf-8")
controllo.main()
'''
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    pdf = lavoro / "doc" / "articolo.pdf"
    (raw / "registro.csv").write_text("id;stato;prima;dopo;esito;chi;quando;commento" + chr(10) + "P1;aperto;;;;;;" + chr(10),
                                      encoding="utf-8-sig")
    (raw / "simboli.csv").write_text("font;codice;conferma;chi" + chr(10) + "F;U+0061;;" + chr(10), encoding="utf-8-sig")
    (lavoro / "controllo-doc.md").write_text("# Controllo" + chr(10), encoding="utf-8")
    prima = [(raw / n).read_bytes() for n in ("registro.csv", "simboli.csv")]
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FERMA, str(QUI), str(pdf)], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("leggi, quando la scrittura del registro si ferma, esce con la ragione senza toccare la tabella dei simboli",
          r.returncode != 0 and "il registro" in out and "non si lascia sostituire" in out and "Traceback" not in out
          and [(raw / n).read_bytes() for n in ("registro.csv", "simboli.csv")] == prima, out[-600:])

# un registro vuoto, un salvataggio troncato, ferma prepara: non e' un documento senza niente da guardare
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    (cart / "doc.pdf").write_bytes(b"%PDF-1.4")
    (cart / "_raw" / "registro.csv").write_bytes(b"")
    rc, out = lancia(lavoro, cart / "doc.pdf", azione="prepara")
    esito("un registro vuoto ferma prepara, e il messaggio lo dice", rc != 0 and "e' vuoto" in out, out[-600:])

# domande e rispondi: le voci si chiedono una per finestra, con la sola differenza, e la risposta la scrive il
# programma nel file, dove leggi la registra come ogni risposta
with tempfile.TemporaryDirectory() as t:
    import json
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    campi = CAMPI_REG + ["pdf", "nota"]
    scrivi_csv(cart / "_raw" / "registro.csv", campi, [
        {"id": "P1", "pagina": "3", "stato": "aperto", "nota": "solo nel PDF: 'μ'  solo nel .md: 'm'",
         "pdf": "res ranging from 50 to 200 μm after cross-linking, which ensu",
         "md": "pores ranging from 50 to 200 mm a er cross-linking, which ens"},
        {"id": "P2", "pagina": "5", "stato": "aperto", "nota": "solo nel PDF: 'Δ'", "pdf": "x", "md": "y",
         "prima": "DT represents", "dopo": "ΔT represents"}])
    scrivi_csv(cart / "_raw" / "simboli.csv", CAMPI_SIM,
               [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "3"}])
    testo = "\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "",
        "### A.1 — testo, pagina 3 [p:P1]", "", "![pagina 3](doc/_raw/verifica-ritagli/P1-rosso.png)", "",
        "**Risposta:** ", "",
        "### A.2 — testo, pagina 5 [p:P2]", "", "(per chi vuole il dettaglio: `DT represents` → `ΔT represents`)", "",
        "**Risposta:** ", "",
        "## B — Caratteri del PDF", "", "Il PDF scrive alcuni simboli.", "",
        "### B.1 — nel riquadro rosso si vede «α»? (3 volte) [s:F1 0041]", "", "**Risposta:** ", ""])
    (lavoro / "controllo-doc.md").write_text(testo, encoding="utf-8")
    sys.path.insert(0, str(QUI))
    import controllo as _C
    attaccato = _C.differenza({"nota": "solo nel PDF: 'μ'  solo nel .md: 'm'",
                               "pdf": "res ranging from 50 to 200 μma□er cross-linking, which ensu",
                               "md": "pores ranging from 50 to 200 mm a er cross-linking, which ens"})[1]
    trattino = _C.differenza({"nota": "segni solo nel PDF: '‐'  solo nel .md: ''",
                              "pdf": "n. Using a sodium alginate‐ CaCl2 crosslinked layer of radiation‐ conduction medium and",
                              "md": "n. Using a sodium alginate- CaCl2 crosslinked layer of radiation conduction medium and"})
    controllo_segno = [_C.per_il_segno("200 μma er", "200 mm a er", "solo nel PDF: 'μ'  solo nel .md: 'm'"),
                       _C.per_il_segno("QconductλAThTsd2", "Qconduct=λA(Th-Ts)/δ2", "solo nel PDF: 'd'  solo nel .md: 'δ'")]
    rc, out = lancia(lavoro, pdf, azione="domande")
    try:
        # dopo il JSON, sull'uscita degli errori, gli avvisi dei ritagli che non si rifanno: qui manca pypdfium2
        d = json.JSONDecoder().raw_decode(out[out.index("{"):])[0]
    except ValueError:
        d = {"voci": []}
    q = {v["codice"]: v["finestra"]["question"] for v in d["voci"]}
    scelte = {v["codice"]: [o["label"] for o in v["finestra"]["options"]] for v in d["voci"]}
    chiedi = {v["codice"]: v.get("chiedi_dopo_sbagliato") for v in d["voci"]}
    descrivo = {v["codice"]: (v.get("chiedi_dopo_descrivo"), v["risposte"].get(DESCRIVO)) for v in d["voci"]}
    esito("domande compone per ogni voce senza risposta la finestra con il pezzo del .md e le scelte decise, e il "
          "segno del ritaglio prende le sole differenze che la nota dichiara",
          rc == 0 and d.get("da_chiedere") == 3
          and q.get("p:P1", "").startswith("Nel .md: «200 mm». Il punto: nel PDF «μ», nel .md «m».")
          and "non ha potuto segnare il punto" in q.get("p:P1", "") and q.get("p:P1", "").endswith("Il .md è corretto?")
          and q.get("p:P2", "").startswith("Nel .md: «DT represents». Correzione proposta: «ΔT represents».")
          and q.get("p:P2", "").endswith("La correzione è giusta?")
          and controllo_segno == ["200 μm a er", "Qconduct=λA(Th-Ts)/d2"]
          and trattino == ("of radiation‐ conduction", "of radiation conduction")
          and attaccato == "200 mm"
          and all(s == ["È corretto", "È sbagliato, riscrivo il testo", DESCRIVO, "Messaggio per la chat"]
                  for c, s in scelte.items() if not c.startswith("s:"))
          and all(c_ == CHIEDI_DESCRIZIONE and a_[-4:] == ["--esito", "descritto", "--testo",
                                                           "<le parole con cui la persona descrive il problema>"]
                  for c_, a_ in descrivo.values())
          and chiedi.get("p:P1") == "Scrivi il testo che vedi al posto di «200 mm»."
          and chiedi.get("p:P2") == "Scrivi il testo che vedi al posto di «DT represents»."
          # le istruzioni della chat: la persona vede solo righe del programma, e niente si registra senza il suo «sì»
          and "non si risponde al posto della persona" in d.get("come_si_chiede", "")
          and "controllo.py anteprima" in d.get("come_si_chiede", "")
          and "controllo.py messaggio" in d.get("come_si_chiede", "")
          and "controllo.py risposta" in d.get("come_si_chiede", "")
          and all(isinstance(v.get("da_disegnare"), list) for v in d["voci"]), out[-900:])
    r1 = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "corretto", azione="rispondi")
    r2 = lancia(lavoro, pdf, "--codice", "s:F1 0041", "--esito", "sbagliato", "--testo", "ṁ", azione="rispondi")
    r3 = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", azione="rispondi")
    r4 = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "commento", "--testo", "x", azione="rispondi")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("rispondi scrive la risposta nella voce, il simbolo fra apici inversi; si rifiuta senza il testo e su una "
          "voce che ha gia' la risposta; il titolo della parte dopo resta",
          r1[0] == 0 and r2[0] == 0 and r3[0] == 1 and r4[0] == 1 and "ha gia' la risposta «ok»" in r4[1]
          and "→ `ΔT represents`)\n\n**Risposta:** ok\n\n## B — Caratteri del PDF" in scritto
          and "**Risposta:** `ṁ`" in scritto and "restano 1 voci senza risposta" in r2[1],
          "\n".join([r1[1], r2[1], r3[1], r4[1], scritto]))
    r5 = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", "--testo", "200 μm", azione="rispondi")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc, out = lancia(lavoro, pdf, azione="leggi")
    riga = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    esito("leggi registra le risposte che rispondi ha scritto: l'«ok» approva la proposta, e il testo che la persona "
          "vede al posto del pezzo mostrato diventa la correzione a suo nome",
          r5[0] == 0 and rc == 0 and riga["P2"]["esito"] == "correggi" and riga["P2"]["chi"] == "Prova"
          and "**Risposta:** sbagliato: «200 mm» → «200 μm»" in scritto
          and (riga["P1"]["esito"], riga["P1"]["prima"], riga["P1"]["dopo"], riga["P1"]["chi"])
          == ("correggi", "200 mm", "200 μm", "Prova")
          and "da guardare: 0" in out, out[-900:])

# «È sbagliato» con un testo che e' una parola di sì non approva la proposta, e un commento sul campione non si
# registra come errore
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota"], [
        {"id": "P2", "pagina": "5", "stato": "aperto", "nota": "solo nel PDF: 'Δ'", "pdf": "x",
         "md": "the DT represents the", "prima": "DT represents", "dopo": "ΔT represents"}])
    scrivi_csv(cart / "_raw" / "campione.csv", ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"],
               [{"id": "C1", "tipo": "frase", "pagina": "2", "nel_md": "Una frase."}])
    (lavoro / "controllo-doc.md").write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "",
        "### A.1 — testo, pagina 5 [p:P2]", "", "(per chi vuole il dettaglio: `DT represents` → `ΔT represents`)", "",
        "**Risposta:** ", "", "## C — Campione a caso", "", "### C.1 — frase, pagina 2 [c:C1]", "", "**Risposta:** ", ""]),
        encoding="utf-8")
    a1 = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "sbagliato", "--testo", "giusto", azione="rispondi")
    a2 = lancia(lavoro, pdf, "--codice", "c:C1", "--esito", "commento", "--testo", "il ritaglio e' tagliato",
                azione="rispondi")
    rc, out = lancia(lavoro, pdf, azione="leggi")
    p2 = leggi_csv(cart / "_raw" / "registro.csv")[0]
    c1 = leggi_csv(cart / "_raw" / "campione.csv")[0]
    esito("«È sbagliato» con il testo «giusto» non approva la proposta: è il testo che la persona vede; e un commento "
          "sul campione resta da guardare, senza diventare un errore",
          a1[0] == 0 and a2[0] == 0 and rc == 0 and (p2["esito"], p2["dopo"]) == ("correggi", "giusto")
          and p2["commento"] == "controllo della persona: il testo che vede sulla pagina"
          and c1["esito"] == "" and "il ritaglio e' tagliato" in out, out[-900:] + str(p2) + str(c1))

# pagina e rispondi-pagina: la pagina del controllo porta le stesse voci di domande, con il JSON che un «<» del testo
# non spezza, senza le voci che hanno gia' una risposta; le risposte lette dalla sua base dati entrano nel file con la
# logica di rispondi, e quelle malformate si rifiutano senza fermare le altre
with tempfile.TemporaryDirectory() as t:
    import json
    import struct
    import zlib
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw" / "verifica-ritagli").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")

    def blocco_png(tipo, dati):
        return struct.pack(">I", len(dati)) + tipo + dati + struct.pack(">I", zlib.crc32(tipo + dati))
    # un PNG vero di un punto, scritto a mano: la prova non vuole Pillow
    png = (b"\x89PNG\r\n\x1a\n" + blocco_png(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
           + blocco_png(b"IDAT", zlib.compress(b"\x00\xff")) + blocco_png(b"IEND", b""))
    (cart / "_raw" / "verifica-ritagli" / "P1-rosso.png").write_bytes(png)
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota"], [
        {"id": "P1", "pagina": "3", "stato": "aperto", "nota": "solo nel PDF: 'μ'  solo nel .md: 'm'",
         "pdf": "res ranging from 50 to 200 μm after cross-linking, which ensu",
         "md": "pores ranging from 50 to 200 mm a er cross-linking, which ens"},
        {"id": "P2", "pagina": "5", "stato": "aperto", "nota": "solo nel PDF: 'Δ'", "pdf": "x", "md": "y",
         "prima": "DT </script> represents", "dopo": "ΔT </script> represents"},
        {"id": "P3", "pagina": "6", "stato": "aperto", "nota": "", "pdf": "x", "md": "y"},
        {"id": "P4", "pagina": "7", "stato": "aperto", "nota": "", "pdf": "x", "md": "y",
         "prima": "a " + ROTTO + " b", "dopo": "a = b"}])
    scrivi_csv(cart / "_raw" / "simboli.csv", CAMPI_SIM, [
        {"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "3"},
        {"font": "F1", "codice": "0042", "vale": "", "stato": "da decidere", "occorrenze": "2"}])
    (lavoro / "controllo-doc.md").write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "",
        "### A.1 — testo, pagina 3 [p:P1]", "", "![pagina 3](doc/_raw/verifica-ritagli/P1-rosso.png)", "",
        "**Risposta:** ", "",
        "### A.2 — testo, pagina 5 [p:P2]", "", "**Risposta:** ", "",
        "### A.3 — testo, pagina 6 [p:P3]", "", "**Risposta:** ok", "",
        "### A.4 — testo, pagina 7 [p:P4]", "", "**Risposta:** ", "",
        "## B — Caratteri del PDF", "", "Il PDF scrive alcuni simboli.", "",
        "### B.1 — nel riquadro rosso si vede «α»? (3 volte) [s:F1 0041]", "", "**Risposta:** ", "",
        "### B.2 — che simbolo si vede nel riquadro rosso? (2 volte) [s:F1 0042]", "", "**Risposta:** ", ""]),
        encoding="utf-8")
    rc, out = lancia(lavoro, pdf, azione="pagina")
    f = cart / "_raw" / "pagina-controllo.html"
    html = f.read_text(encoding="utf-8") if f.exists() else ""
    apre = '<script type="application/json" id="voci">'
    dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else ""
    try:
        dati = json.loads(dentro)
    except ValueError:
        dati = {"voci": []}
    v = {x["codice"]: x for x in dati["voci"]}
    rc_d, out_d = lancia(lavoro, pdf, azione="domande")
    esito("il carattere di sostituzione che un .md porta non sta nel file della pagina, che chi pubblica rifiuterebbe: "
          "sta nei dati come escape, e la pagina legge lo stesso testo",
          rc == 0 and ROTTO not in html and chr(92) + "ufffd" in dentro
          and v.get("p:P4", {}).get("md") == "a " + ROTTO + " b", out[-300:] + dentro[-600:])
    esito("pagina scrive la pagina con le voci senza risposta nel JSON, ogni «<» scritto come escape, il ritaglio "
          "incorporato, e la voce di un carattere senza proposta senza «È corretto»; domande resta com'era",
          rc == 0 and "voci: 5" in out and "MB" in out and html.startswith("<title>")
          and list(v) == ["p:P1", "p:P2", "p:P4", "s:F1 0041", "s:F1 0042"] and "<" not in dentro
          and chr(92) + "u003c/script>" in dentro and "/*VOCI DEL CONTROLLO*/" not in html
          and v["p:P2"]["md"] == "DT </script> represents" and v["p:P2"]["proposta"] == "ΔT </script> represents"
          and v["p:P1"]["md"] == "200 mm" and v["p:P1"]["id"] == "p-P1" and v["s:F1 0041"]["id"] == "s-F1-0041"
          and (v["p:P1"].get("immagine") or "").startswith("data:image/png;base64,")
          and v["p:P1"]["posto"].startswith("p. 3") and v["p:P1"]["parte"].startswith("A")
          and v["s:F1 0041"]["ha_corretto"] is True and v["s:F1 0042"]["ha_corretto"] is False
          and "per_la_pagina" not in out_d and rc_d == 0, out[-600:] + dentro[:600])
    modello = (QUI / "pagina_controllo.html").read_text(encoding="utf-8")
    esito("la pagina chiude il giro con il pulsante Invio, che manda alla sessione «CONTROLLO FINITO»; pagina dice alla "
          "sessione di pubblicarla con db e comments e di registrare le risposte con rispondi-pagina",
          '<button class="save" id="invio" type="button" disabled>Invio</button>' in modello
          and "CONTROLLO FINITO: ${DATI.documento}" in modello and "sendToClaude" in modello
          and "capabilities: {db: {}, comments: {}}" in out and "«CONTROLLO FINITO»" in out
          # il programma stampa il percorso risolto: dove la cartella temporanea porta un nome corto di Windows,
          # il confronto si fa con il percorso risolto, non con quello che la prova ha costruito
          and "rispondi-pagina " + str(pdf.resolve()) + " --file" in out, out[-900:])
    risposte = lavoro / "risposte.json"
    risposte.write_text(json.dumps([
        {"codice": "p:P2", "esito": "corretto", "testo": ""},
        {"codice": "p:P1", "esito": "sbagliato", "testo": "200 μm"},
        {"codice": "s:F1 0041", "esito": "sbagliato", "testo": "  "},
        {"codice": "p:NONCE", "esito": "corretto", "testo": ""},
        {"codice": "s:F1 0042", "esito": "forse", "testo": "x"}], ensure_ascii=False), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, "--file", str(risposte), azione="rispondi-pagina")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # la base dati della pagina tiene anche le risposte gia' portate: rileggerle non e' un errore
    solo = lavoro / "solo.json"
    solo.write_text('[{"codice": "p:P2", "esito": "corretto"}]', encoding="utf-8")
    rc2, out2 = lancia(lavoro, pdf, "--file", str(solo), azione="rispondi-pagina")
    esito("rispondi-pagina registra un «corretto» e uno «sbagliato» con il testo, rifiuta «sbagliato» senza il testo, "
          "un codice che non c'e' e un esito sconosciuto, e dice le voci che restano; una voce gia' portata non si "
          "riscrive",
          rc == 1 and "registrate: 2" in out and "rifiutate: 3" in out
          and "s:F1 0041: «sbagliato» senza il testo" in out and "p:NONCE: nel file del controllo non c'e'" in out
          and "esito sconosciuto «forse»" in out and "restano 3 voci senza risposta: p:P4, s:F1 0041, s:F1 0042" in out
          and "### A.2 — testo, pagina 5 [p:P2]\n\n**Risposta:** ok" in scritto
          and "**Risposta:** sbagliato: «200 mm» → «200 μm»" in scritto
          and rc2 == 0 and "gia' con una risposta nel file" in out2 and "registrate: 0" in out2,
          out[-900:] + out2[-400:])

# la nota della persona: la pagina ha il campo del testo su una riga e, sotto, la nota facoltativa, che non entra mai
# nel testo; rispondi-pagina scrive il solo testo, stampa la nota per la sessione, e rifiuta un testo su piu' righe:
# una nota a capo nel campo del testo, come «čuček and» e sotto «la č iniziale è maiuscola», entrerebbe tutta nel .md.
# Dopo «Registra e vai avanti» la pagina mostra l'anteprima di cio' che entrera', e la risposta si salva
# solo con «Sì, è così»: il giro della pagina si rifa' in node, con una base dati finta
GIRO_DELLA_PAGINA = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const js = html.split("<script>\n")[1].split("</script>")[0];
const dati = html.split('<script type="application/json" id="voci">')[1].split("</script>")[0];
const els = {};
function el(id) {
  if (!els[id]) els[id] = {id, hidden: false, disabled: false, className: "", textContent: id === "voci" ? dati : "",
    value: "", attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = v; }, replaceChildren() { this.children = []; },
    append(...c) { this.children.push(...c); }, focus() {}};
  return els[id];
}
const scritte = [];
global.document = {getElementById: el, title: "", createElement: () => el("__" + Math.random()),
  createTextNode: s => ({text: s})};
global.window = {claude: {use: async n => n === "db" ? {doc: p => ({set: async d => { scritte.push([p, d]); }}),
  collection: () => ({get: async () => ({docs: []})})} : null}};
eval(js);
const tick = () => new Promise(r => setTimeout(r, 20));
const o = {};
(async () => {
  await tick();
  els.no.onclick(); els.testo.value = "Čuček and"; els.nota.value = " la Č iniziale è maiuscola ";
  els.save.onclick(); await tick();
  o.anteprima_p = els["anteprima-testo"].textContent; o.dopo_registra = scritte.length;
  els.correggo.onclick(); await tick();
  o.dopo_correggo = [scritte.length, els.anteprima.hidden, els.tag.textContent];
  els.save.onclick(); els.si.onclick(); await tick();
  o.dopo_si = scritte.slice(); o.voce_dopo = els.tag.textContent;
  els.ok.onclick(); await tick(); els.ok.onclick(); await tick();
  els.testo.value = "ṁ"; els.save.onclick(); o.anteprima_s = els["anteprima-testo"].textContent;
  els.si.onclick(); await tick();
  els.no.onclick(); els.testo.value = "Una frase"; els.save.onclick(); o.anteprima_c = els["anteprima-testo"].textContent;
  els.si.onclick(); await tick();
  o.riepilogo = els.sum.children[0].children.map(c => c.text || c.textContent).join("");
  o.scritte = scritte.length;
  console.log(JSON.stringify(o));
})();
"""
with tempfile.TemporaryDirectory() as t:
    import json
    import shutil
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    riga = ("Uno due tre quattro cinque sei sette otto nove dieci undici. L. cucek and D. Zheng, dodici tredici "
            "quattordici quindici sedici diciassette diciotto.")
    (cart / "testo.md").write_text("# Titolo\n\n" + riga + "\n", encoding="utf-8")
    md_prima = (cart / "testo.md").read_bytes()
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P1", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "cucek and", "riga": "3",
         "prima": "cucek and", "dopo": "Cucek and"},
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "y", "prima": "y z", "dopo": "yz"},
        {"id": "P3", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "w", "prima": "w v", "dopo": "wv"}])
    scrivi_csv(cart / "_raw" / "simboli.csv", CAMPI_SIM, [
        {"font": "F1", "codice": "0042", "vale": "", "stato": "da decidere", "occorrenze": "2"}])
    scrivi_csv(cart / "_raw" / "campione.csv", CAMPI_CAM,
               [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "Una frase."}])
    controllo = lavoro / "controllo-doc.md"
    controllo.write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "",
        "### A.1 — testo, pagina 2 [p:P1]", "", "(per chi vuole il dettaglio: `cucek and` → `Cucek and`)", "",
        "**Risposta:** ", "",
        "### A.2 — testo, pagina 2 [p:P2]", "", "(per chi vuole il dettaglio: `y z` → `yz`)", "", "**Risposta:** ", "",
        "### A.3 — testo, pagina 2 [p:P3]", "", "(per chi vuole il dettaglio: `w v` → `wv`)", "", "**Risposta:** ", "",
        "## B — Caratteri del PDF", "", "### B.1 — che simbolo si vede nel riquadro rosso? (2 volte) [s:F1 0042]", "",
        "**Risposta:** ", "", "## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "", "**Risposta:** ", ""]),
        encoding="utf-8")
    modello = (QUI / "pagina_controllo.html").read_text(encoding="utf-8")
    esito("la pagina ha il campo del testo su una riga, con l'etichetta di prima, e sotto la nota facoltativa, che dice "
          "di non entrare nel testo; dopo «Registra e vai avanti» l'anteprima, con «Sì, è così» e «Correggo»",
          '<input id="testo" type="text"' in modello and '<textarea id="testo"' not in modello
          and "Scrivi il testo che vedi sulla pagina</label>" in modello
          and '<label for="nota">Nota (facoltativa)</label>' in modello and '<textarea id="nota"' in modello
          and "la nota non entra mai nel testo" in modello and "{ codice: v.codice, esito, testo, nota," in modello
          and '<button class="save" id="si" type="button">Sì, è così</button>' in modello
          and '<button id="correggo" type="button">Correggo</button>' in modello
          and "È un'anteprima: la correzione vera la compone" in modello and "Nel .md diventerà: «" in modello
          and "Il carattere vale «${t}» in tutto il documento." in modello, "")
    rc, out = lancia(lavoro, pdf, azione="pagina")
    html = (cart / "_raw" / "pagina-controllo.html").read_text(encoding="utf-8") if rc == 0 else ""
    apre = '<script type="application/json" id="voci">'
    dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else "{}"
    v = {x["codice"]: x for x in json.loads(dentro).get("voci", [])}
    esito("pagina da' a un punto il tratto della riga del .md intorno al pezzo, tagliato fra due parole, per "
          "l'anteprima; senza il pezzo nella riga, niente tratto; pagina dice alla sessione il campo nota del JSON",
          rc == 0 and v.get("p:P1", {}).get("intorno") == {"prima": "…sei sette otto nove dieci undici. L. ",
                                                            "dopo": " D. Zheng, dodici tredici quattordici…"}
          and "intorno" in v.get("p:P2", {}) and v["p:P2"]["intorno"] is None
          and "{codice, esito, testo, nota}" in out, out[-600:] + str(v.get("p:P1")))
    # il giro della pagina in node: la base dati finta tiene le scritture. Senza node la prova non passa, e lo dice
    giro = lavoro / "giro.js"
    giro.write_text(GIRO_DELLA_PAGINA, encoding="utf-8")
    node = shutil.which("node")
    g = subprocess.run([node, str(giro), str(cart / "_raw" / "pagina-controllo.html")], capture_output=True) if node else None
    try:
        o = json.loads(g.stdout.decode("utf-8")) if g and g.returncode == 0 else {}
    except ValueError:
        o = {}
    if not node:
        # come le prove dei ritagli senza pypdfium2 o PIL: la prova non gira, e non conta ne' come passata ne' come caduta
        print("nota  la prova della pagina in node non gira: node non c'e'", flush=True)
    else:
        esito("in node la pagina salva un «Non è corretto» solo dopo «Sì, è così», con il testo e la nota in due campi; "
          "«Correggo» non salva; l'anteprima di un carattere e del campione; il riepilogo mostra la nota",
          o.get("anteprima_p") == "Nel .md diventerà: «…sei sette otto nove dieci undici. L. Čuček and D. Zheng, dodici "
                                  "tredici quattordici…»"
          and o.get("dopo_registra") == 0 and o.get("dopo_correggo") == [0, True, "A · punto aperto · A.1"]
          and len(o.get("dopo_si") or []) == 1 and o["dopo_si"][0][0] == "risposte/p-P1"
          and {k: o["dopo_si"][0][1].get(k) for k in ("codice", "esito", "testo", "nota")}
          == {"codice": "p:P1", "esito": "sbagliato", "testo": "Čuček and", "nota": "la Č iniziale è maiuscola"}
          and o.get("voce_dopo") == "A · punto aperto · A.2"
          and o.get("anteprima_s") == "Il carattere vale «ṁ» in tutto il documento."
          and o.get("anteprima_c") == ("Si registra la frase che hai scritto: «Una frase». In una frase di testo nel .md "
                                    "cambiano solo le parole diverse da quelle della frase mostrata, e se il programma "
                                    "non può farlo con sicurezza la voce ti torna; se hai scritto solo un pezzo della "
                                    "frase, la frase esce dal campione; in una formula a sé, in una riga di tabella o in "
                                    "una chiusura dei giudici il .md non cambia da sé, e la voce resta un errore da "
                                    "correggere.")
          and "nota, fuori dal testo: «la Č iniziale è maiuscola»" in o.get("riepilogo", "") and o.get("scritte") == 5,
          (g.stdout + g.stderr).decode("utf-8", "replace")[-900:])
    risposte = lavoro / "risposte.json"
    risposte.write_text(json.dumps([
        {"codice": "p:P1", "esito": "sbagliato", "testo": "Čuček and", "nota": "la Č iniziale è maiuscola"},
        {"codice": "p:P2", "esito": "sbagliato", "testo": "yz\nla z va attaccata", "nota": ""},
        {"codice": "p:P3", "esito": "corretto", "testo": "", "nota": "giusta, ma il ritaglio è stretto\nvedi la riga sopra"},
        {"codice": "c:K1", "esito": "corretto", "testo": ""}], ensure_ascii=False), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, "--file", str(risposte), azione="rispondi-pagina")
    scritto = controllo.read_text(encoding="utf-8")
    esito("rispondi-pagina registra il solo testo come correzione e stampa la nota per la sessione, fuori dal file; un "
          "testo con un a capo si rifiuta, con la ragione, senza fermare le altre",
          rc == 1 and "registrate: 3 (p:P1, p:P3, c:K1)" in out and "rifiutate: 1" in out
          and "p:P2: il testo della correzione è su una riga sola: la spiegazione va nella nota" in out
          and "**Risposta:** sbagliato: «cucek and» → «Čuček and»\n" in scritto
          and "### A.2 — testo, pagina 2 [p:P2]\n\n(per chi vuole il dettaglio: `y z` → `yz`)\n\n**Risposta:** \n" in scritto
          and "note della persona, che non entrano ne' nel .md ne' nel file del controllo: 2" in out
          and "  p:P1: la Č iniziale è maiuscola" in out
          # (la console di Windows scrive gli a capo come \r\n)
          and "  p:P3: giusta, ma il ritaglio è stretto\n      vedi la riga sopra" in out.replace("\r\n", "\n")
          and "maiuscola" not in scritto and "ritaglio è stretto" not in scritto, out[-900:] + scritto)
    rc, out = lancia(lavoro, pdf, azione="leggi")
    reg = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    testo_reg = (cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig")
    esito("leggi dopo rispondi-pagina porta nel registro il solo testo della persona: la nota non e' nel registro, "
          "ne' nel .md, ne' nell'elenco da guardare",
          rc == 0 and (reg["P1"]["esito"], reg["P1"]["prima"], reg["P1"]["dopo"], reg["P1"]["chi"])
          == ("correggi", "cucek and", "Čuček and", "Prova") and reg["P3"]["esito"] == "correggi"
          and "maiuscola" not in testo_reg and "ritaglio è stretto" not in testo_reg
          and (cart / "testo.md").read_bytes() == md_prima and "maiuscola" not in out and "stretto" not in out,
          out[-900:] + str(reg))

# la parte D: un punto aperto con la correzione composta dai giudici si chiede una volta sola, nella parte D della
# pagina, dopo i punti aperti, e non in A; una risposta di A a quel punto, da un file del controllo scritto prima, si
# rifiuta; la risposta della parte D va a revisione.py, a nome di --chi, e «Non è corretto» con il testo del .md lascia
# il .md com'e'. prepara non mette il punto in A, e la testa del file lo dice
CAMPI_PROP = ["id", "prima", "dopo", "commento", "quando"]
with tempfile.TemporaryDirectory() as t:
    import json
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    (cart / "testo.md").write_text("the ratio AB is high\n\nthe valve y z\n", encoding="utf-8", newline="\n")
    md_prima = (cart / "testo.md").read_bytes()
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P1", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the valve y z", "riga": "3",
         "prima": "y z", "dopo": "yz"},
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", CAMPI_PROP,
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"}])
    controllo = lavoro / "controllo-doc.md"
    controllo.write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "",
        "### A.1 — testo, pagina 2 [p:P1]", "", "(per chi vuole il dettaglio: `y z` → `yz`)", "", "**Risposta:** ", "",
        "### A.2 — testo, pagina 2 [p:P2]", "", "**Risposta:** ", ""]), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, azione="pagina")
    html = (cart / "_raw" / "pagina-controllo.html").read_text(encoding="utf-8") if rc == 0 else ""
    apre = '<script type="application/json" id="voci">'
    dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else "{}"
    voci = json.loads(dentro).get("voci", [])
    d1 = voci[-1] if voci else {}
    esito("pagina porta il punto con la correzione dei giudici nella parte D, dopo i punti aperti, e non in A, anche se "
          "il file del controllo scritto prima ce l'ha; la voce D ha le scritte e la domanda di revisione.py",
          rc == 0 and [x["codice"].split(":")[0] + ":" + x["codice"].split(":")[1] for x in voci] == ["p:P1", "r:P2"]
          and d1.get("voce") == "D.1" and d1.get("parte") == "D · correzioni da confermare"
          and (d1.get("md"), d1.get("proposta"), d1.get("etichetta_md")) == ("AB", "A/B", "Il .md porta:")
          and d1.get("domanda") == "La correzione proposta è giusta?" and d1.get("id", "").startswith("r-P2-")
          and "voci: 2, di cui 1 nella parte D" in out and "--chi <nome>" in out, out[-900:] + dentro[:900])
    risposte = lavoro / "risposte.json"
    risposte.write_text(json.dumps([
        {"codice": "p:P1", "esito": "corretto", "testo": "", "nota": ""},
        {"codice": "p:P2", "esito": "corretto", "testo": "", "nota": ""},
        {"codice": d1.get("codice", "r:P2:x"), "esito": "sbagliato", "testo": "AB", "nota": "il .md va bene"}],
        ensure_ascii=False), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, "--file", str(risposte), azione="rispondi-pagina")
    reg = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    scritto = controllo.read_text(encoding="utf-8")
    esito("rispondi-pagina rifiuta la risposta di A a un punto con la correzione dei giudici, registra la risposta di A "
          "a un altro punto nel file del controllo, e passa quella della parte D a revisione.py, a nome di --chi: "
          "«Non è corretto» con il testo del .md chiude il punto con «ok», e il .md resta com'e'",
          "registrate: 2" in out and "rifiutate: 1" in out
          and "p:P2: il punto ha una correzione da confermare: si risponde alla sua voce della parte D" in out
          and "### A.1 — testo, pagina 2 [p:P1]\n\n(per chi vuole il dettaglio: `y z` → `yz`)\n\n**Risposta:** ok" in scritto
          and "### A.2 — testo, pagina 2 [p:P2]\n\n**Risposta:** \n" in scritto
          and (reg["P2"]["esito"], reg["P2"]["chi"]) == ("ok", "Prova") and "il testo del .md" in reg["P2"]["commento"]
          and "il .md va bene" not in (cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig")
          and (cart / "testo.md").read_bytes() == md_prima and reg["P1"]["esito"] == "", out[-1200:] + str(reg))
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    (cart / "testo.md").write_text("the ratio AB is high\n", encoding="utf-8", newline="\n")
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", CAMPI_PROP,
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"}])
    rc, out = lancia(lavoro, pdf, azione="prepara")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8") if rc == 0 else ""
    esito("prepara non mette in A un punto con la correzione dei giudici, e la testa del file dice che sta nella parte D",
          rc == 0 and "(A 0, B 0, C 0)" in out and "[p:P2]" not in scritto
          and "Altri 1 punti aperti hanno una correzione da confermare ancora senza risposta: non stanno in A" in scritto,
          out[-600:] + scritto[:600])

# un punto con la proposta dei giudici sta fuori da A solo finche' la sua voce D e' senza risposta: dove il .md non si
# ritrova, «Non è corretto» con il testo di prima lascia il punto aperto, e il punto torna in A alla pagina dopo, come
# ogni punto aperto, e prepara non lo conta piu' fra quelli della parte D
CON_LA_REVISIONE = r"""
import sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import controllo
print("IN D", sorted(controllo.punti_della_revisione(controllo.Doc(Path(sys.argv[2]), None))))
"""
with tempfile.TemporaryDirectory() as t:
    import json
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    (cart / "testo.md").write_text("the ratio AB is high\n", encoding="utf-8", newline="\n")
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio X is high", "riga": ""}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", CAMPI_PROP,
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"}])
    (lavoro / "controllo-doc.md").write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 2 [p:P2]", "", "**Risposta:** ", ""]),
        encoding="utf-8")

    def in_d():
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(lavoro))
        r = subprocess.run([sys.executable, "-I", "-B", "-c", CON_LA_REVISIONE, str(QUI), str(pdf)], capture_output=True,
                           env=env)
        return next((x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("IN D")), "")

    def voci_della_pagina():
        rc, out = lancia(lavoro, pdf, azione="pagina")
        html = (cart / "_raw" / "pagina-controllo.html").read_text(encoding="utf-8") if rc == 0 else ""
        apre = '<script type="application/json" id="voci">'
        dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else "{}"
        return rc, out, json.loads(dentro).get("voci", [])
    rc1, out1, voci1 = voci_della_pagina()
    prima = in_d()
    risposte = lavoro / "risposte.json"
    risposte.write_text(json.dumps([{"codice": (voci1 or [{}])[0].get("codice", "r:P2:x"), "esito": "sbagliato",
                                     "testo": "AB", "nota": ""}]), encoding="utf-8")
    rc_r, out_r = lancia(lavoro, pdf, "--file", str(risposte), azione="rispondi-pagina")
    reg = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    rc2, out2, voci2 = voci_della_pagina()
    esito("dove il .md non si ritrova, «Non è corretto» con il testo di prima lascia il punto aperto, e alla pagina dopo il "
          "punto torna in A, con «voci: 1»; prepara non lo conta piu' fra i punti della parte D",
          rc1 == 0 and "voci: 1, di cui 1 nella parte D" in out1 and [x["codice"][:5] for x in voci1] == ["r:P2:"]
          and prima == "IN D ['P2']" and "registrate: 1" in out_r and reg["P2"]["esito"] == ""
          and rc2 == 0 and "voci: 1\n" in out2.replace("\r\n", "\n") and "parte D" not in out2.split("come si usa")[0]
          and [(x["codice"], x["parte"][:1]) for x in voci2] == [("p:P2", "A")] and in_d() == "IN D []",
          out1[-400:] + out_r[-600:] + out2[-400:] + str(voci2)[:400])
    solo_a = lavoro / "solo-a.json"
    solo_a.write_text('[{"codice": "p:P2", "esito": "corretto", "testo": "", "nota": ""}]', encoding="utf-8")
    rc, out = lancia(lavoro, pdf, "--file", str(solo_a), azione="rispondi-pagina")
    esito("…e la risposta di A a quel punto si registra nel file del controllo",
          rc == 0 and "registrate: 1 (p:P2)" in out
          and "[p:P2]\n\n**Risposta:** ok" in (lavoro / "controllo-doc.md").read_text(encoding="utf-8"), out[-600:])

# un altro processo - chi controlla i file appena scritti, chi li indicizza - puo' tenere il file del controllo per un
# istante e rifiutare la sostituzione: controllo.py riprova per la via di persona.sostituisci_file. Con un os.replace
# finto che rifiuta due volte e poi riesce la risposta si scrive; con uno che rifiuta sempre il file resta com'era,
# il file accanto si toglie, e il messaggio dice di rilanciare
CON_REPLACE_FINTO = r"""
import os, sys
sys.path.insert(0, sys.argv[1])
import controllo, persona
persona.ATTESE_SOSTITUZIONE = (0, 0, 0)
vero, tentativi, rifiuti = os.replace, [], int(sys.argv[2])
def finto(a, b):
    tentativi.append(str(b))
    if len(tentativi) <= rifiuti:
        raise PermissionError(13, "Accesso negato")
    vero(a, b)
os.replace = finto
sys.argv = ["controllo.py"] + sys.argv[3:]
try:
    controllo.main()
except SystemExit as e:
    print(f"tentativi: {len(tentativi)}")
    sys.stdout.flush()
    raise
"""
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG, [{"id": "P1", "pagina": "1", "md": "x", "prima": "a b",
                                                            "dopo": "ab", "stato": "aperto"}])
    controllo = lavoro / "controllo-doc.md"
    testo_di_prima = "\n".join(["# Controllo — doc", "", "## A — Punti aperti", "",
                                "### A.1 — testo, pagina 1 [p:P1]", "", "(per chi vuole il dettaglio: `a b` → `ab`)", "",
                                "**Risposta:** ", ""])
    finto = lavoro / "finto.py"
    finto.write_text(CON_REPLACE_FINTO, encoding="utf-8")

    def con_rifiuti(n):
        controllo.write_text(testo_di_prima, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(finto), str(QUI), str(n), "rispondi", str(pdf), "--codice", "p:P1",
                            "--esito", "corretto"], capture_output=True, env=env)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")
    rc, out = con_rifiuti(2)
    scritto = controllo.read_text(encoding="utf-8")
    esito("rispondi con un os.replace che rifiuta due volte e poi riesce: al terzo tentativo la risposta e' scritta, "
          "con la fine riga LF anche su Windows, e il file accanto non resta",
          rc == 0 and "tentativi: 3" in out and "**Risposta:** ok" in scritto and b"\r" not in controllo.read_bytes()
          and not (lavoro / "controllo-doc.md.tmp").exists(), out[-900:])
    rc, out = con_rifiuti(99)
    scritto = controllo.read_text(encoding="utf-8")
    esito("rispondi con un os.replace che rifiuta sempre: dopo i tentativi il file resta com'era, il file accanto si "
          "toglie, e il messaggio dice di rilanciare",
          rc == 1 and "tentativi: 4" in out and scritto == testo_di_prima
          and "controllo-doc.md non si lascia sostituire (PermissionError)" in out and "si rilancia" in out
          and not (lavoro / "controllo-doc.md.tmp").exists(), out[-900:])

# I due segni del ritaglio: il giallo trasparente sul tratto che la domanda mostra, la riga rossa sotto il solo carattere
# in dubbio. Le librerie dei PDF e delle immagini sono finte, ma l'immagine ha i suoi pixel: la pagina finta e' bianca,
# con un rettangolino d'inchiostro per carattere, e cio' che i segni le fanno si misura sui pixel salvati
GUIDA_SEGNI = r"""
import contextlib, csv, io, json, os, sys, types
from pathlib import Path
QUI, LAV = Path(sys.argv[1]), Path(sys.argv[2])
QUANDO = sys.argv[3]
# con -I il Python non legge PYTHONIOENCODING: l'uscita in UTF-8 si chiede qui, prima di ogni stampa
sys.stdout.reconfigure(encoding="utf-8")
W, H = 1000, 500
SALVATI = {}


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


class Img:
    def __init__(self, mode="RGB", size=(W, H), colore=None):
        self.mode, self.size = mode, size
        bianco = (255, 255, 255) if mode == "RGB" else 0
        self.px = [bianco if colore is None else colore] * (size[0] * size[1])
    def convert(self, *_): return self
    def crop(self, b): return self  # si tiene la pagina intera: i pixel si misurano nelle coordinate della pagina
    def paste(self, src, pos, maschera):
        for i, m in enumerate(maschera.px):
            if m:
                self.px[i] = src.px[i]
    def save(self, o):
        SALVATI[Path(o).name] = list(self.px)
        Path(o).write_bytes(b"\x89PNG finta")
    def load(self):
        img = self
        return type("Pixel", (), {"__getitem__": lambda s, k: img.px[k[1] * img.size[0] + k[0]]})()


class Disegno:
    def __init__(self, img): self.img = img
    def rectangle(self, b, fill=None, **k):
        x0, y0, x1, y1 = (int(round(v)) for v in b)
        for y in range(max(0, y0), min(self.img.size[1] - 1, y1) + 1):
            for x in range(max(0, x0), min(self.img.size[0] - 1, x1) + 1):
                self.img.px[y * self.img.size[0] + x] = fill
    def line(self, c, fill=None, width=1):
        (x0, y), (x1, _) = c
        alto = int(round(y - width / 2))
        self.rectangle([x0, alto, x1, alto + width - 1], fill=fill)


def moltiplica(a, b):
    out = Img(a.mode, a.size)
    out.px = [tuple(p * q // 255 for p, q in zip(pa, pb)) for pa, pb in zip(a.px, b.px)]
    return out


TESTO = "The pipe is 200 μm after the bend, and the wall thickness δ is small for these tests here."


class Pagina:
    def __init__(self):
        self.ch, self.cy, self.x0, self.x1, self.alt, self.font, self.originale = [], [], [], [], [], [], []
        x = 0.1
        for c in TESTO:
            self.ch.append(c); self.originale.append(c); self.font.append("F1")
            self.x0.append(x); self.x1.append(x + 0.008); x += 0.008
            self.cy.append(0.5); self.alt.append(0.012)
PG = Pagina()


# la μ ha la coda: il suo inchiostro scende sotto la scatola larga fino a questa fila di pixel, dove la riga rossa messa
# appena sotto la scatola la coprirebbe
CODA = 262


def pagina_disegnata():
    img = Img()
    for k, c in enumerate(PG.ch):
        if c.strip():  # l'inchiostro del carattere, nel mezzo della sua scatola
            for y in range(int((PG.cy[k] - 0.003) * H), CODA + 1 if c == "μ" else int((PG.cy[k] + 0.003) * H)):
                for x in range(int(PG.x0[k] * W) + 2, int(PG.x1[k] * W) - 2):
                    img.px[y * W + x] = (0, 0, 0)
    return img


class Documento:
    def __init__(self, f): pass
    def __len__(self): return 1
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=pagina_disegnata),
                                     get_bbox=lambda: (0, 0, 600, 800))
    def close(self): pass


pdfium = Finto("pypdfium2"); pdfium.PdfDocument = Documento
sys.modules["pypdfium2"] = pdfium; sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
pil = types.ModuleType("PIL"); dis = types.ModuleType("PIL.ImageDraw"); dis.Draw = Disegno; pil.ImageDraw = dis
pil.Image = types.SimpleNamespace(new=lambda mode, size, colore=None: Img(mode, size, colore))
pil.ImageChops = types.SimpleNamespace(multiply=moltiplica)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = dis
sys.path.insert(0, str(QUI))
import verifica  # noqa: E402
verifica.Pagina = lambda doc, p: PG
import controllo as C  # noqa: E402
import revisione  # noqa: E402
if QUANDO == "solleva":
    def solleva(*a, **k):
        raise RuntimeError("ritaglio rotto per prova")
    revisione.ritaglia = solleva
if QUANDO == "spezzata":
    # la frase non arriva al 70% delle lettere su nessuna pagina sola: e' una frase spezzata fra due pagine
    revisione.ritaglia = lambda *a, **k: None

cart = LAV / "doc"
raw = cart / "_raw"
pdf = cart / "doc.pdf"
reg = [{"id": "P1", "stato": "aperto", "tipo": "testo", "pagina": "1", "riga": "3", "pdf": "pipe is 200 μm after the",
        "md": "pipe is 200 mm after the", "nota": "solo nel PDF: 'μ'  solo nel .md: 'm'"},
       # un punto che i giudici hanno chiuso: il registro ne porta un pezzo tagliato a meta' di due parole
       {"id": "G1", "stato": "chiuso", "tipo": "testo", "pagina": "1", "riga": "5", "pdf": "all thickne",
        "md": "all thickne", "nota": "", "esito": "ok", "chi": "giudici 3/3"}]
# il .md: la riga 3, quella del punto aperto, e' vuota, e il blocco del punto chiuso comincia alla riga 5
(cart / "testo.md").write_text("Uno.\n\n\n\nThe wall thickness is small.\n", encoding="utf-8")
_k = TESTO.index("wall thickness")
(raw / "verifica.json").write_text(json.dumps({"punti": [
    {"id": "G1", "pagina": 1, "bbox": [PG.x0[_k], 0.49, PG.x1[_k + len("wall thickness") - 1], 0.51]}]}), encoding="utf-8")
with open(raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=C.persona.CAMPI_REGISTRO, delimiter=";", extrasaction="ignore")
    w.writeheader(); w.writerows(reg)
with open(raw / "simboli.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=["font", "codice", "vale", "stato", "occorrenze", "conferma", "chi"], delimiter=";")
    w.writeheader(); w.writerow({"font": "F1", "codice": "0x03BC", "vale": "μ", "stato": "proposta", "occorrenze": "2"})
with open(raw / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento", "parte",
                                      "punto"], delimiter=";")
    w.writeheader(); w.writerow({"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "the wall thickness δ is small"})
    # due chiusure dei giudici: la prima con la riga del registro del suo punto, la seconda senza
    w.writerow({"id": "K2", "tipo": "chiusura dei giudici", "pagina": "1", "nel_md": "all thickne", "parte": "giudici",
                "punto": "G1"})
    w.writerow({"id": "K3", "tipo": "chiusura dei giudici", "pagina": "1", "nel_md": "the bend", "parte": "giudici",
                "punto": "ZZ"})
    if QUANDO.startswith("formula"):
        # una formula le cui lettere stanno nella pagina, in un altro posto: cercata sulle lettere si troverebbe li'
        w.writerow({"id": "K4", "tipo": "formula", "pagina": "1", "nel_md": "$$ wall \\; thickness $$"})
d = C.Doc(pdf, None)
errori = io.StringIO()
with contextlib.redirect_stderr(errori):
    voci = C.voci_da_chiedere(d)
    rc_pagina = C.pagina_controllo(d) if QUANDO == "normale" else None


def misura(nome):
    # i pixel gialli sono il bianco della pagina moltiplicato per il giallo; il rosso e' quello di segna
    px = SALVATI.get(nome) or []
    gialli = [i for i, p in enumerate(px) if p == C.GIALLO]
    rossi = [i for i, p in enumerate(px) if p == C.ROSSO]
    def colonne(ii): return [min(i % W for i in ii), max(i % W for i in ii)] if ii else None
    # l'inchiostro dei caratteri sotto il giallo: un giallo coprente lo farebbe sparire
    xg = colonne(gialli)
    nero_nel_giallo = sum(1 for i, p in enumerate(px) if p == (0, 0, 0) and xg and xg[0] <= i % W <= xg[1])
    # l'inchiostro di tutta la pagina: una riga rossa che copre una lettera ne toglie
    nero_coperto = sum(1 for p in pagina_disegnata().px if p == (0, 0, 0)) - sum(1 for p in px if p == (0, 0, 0))
    return {"gialli": len(gialli), "x_gialli": colonne(gialli), "rossi": len(rossi), "x_rossi": colonne(rossi),
            "y_rossi": [min(i // W for i in rossi), max(i // W for i in rossi)] if rossi else None,
            "nero": nero_nel_giallo, "coperto": nero_coperto}


def px_di(pezzo):
    k = TESTO.index(pezzo)
    return [PG.x0[k] * W, PG.x1[k + len(pezzo) - 1] * W]


out = {"errori": errori.getvalue(), "rc_pagina": rc_pagina, "voci": {}, "posti": {
    "μ": px_di("μ"), "pezzo": px_di("200 μm after"), "μm": px_di("μm"), "frase": px_di("the wall thickness δ is small"),
    "giudici": px_di("wall thickness"),
    "base": (PG.cy[0] + PG.alt[0] / 2) * H, "coda": CODA}}
for v in voci:
    out["voci"][v["codice"]] = {"ritaglio": Path(v["ritaglio"]).name if v["ritaglio"] else None,
                                "dove": v["per_la_pagina"].get("dove"), "simbolo": v["per_la_pagina"].get("simbolo"),
                                "domanda": v["finestra"]["question"],
                                "misura": misura(Path(v["ritaglio"]).name) if v["ritaglio"] else None}
f = raw / "pagina-controllo.html"
if f.exists():
    html = f.read_text(encoding="utf-8")
    dentro = html.split('<script type="application/json" id="voci">', 1)[1].split("</script>", 1)[0]
    out["pagina"] = {x["codice"]: {"dove": x.get("dove"), "simbolo": x.get("simbolo")} for x in json.loads(dentro)["voci"]}
    out["modello"] = '<p class="segno" id="segno">' in html and '$("dove").textContent = v.dove' in html
# il file del controllo come prepara lo scrive, per la voce dei giudici: si rifa' per ultimo, perche' riscrive il file
# che le voci di sopra hanno letto
if QUANDO == "normale":
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            C.prepara(d)
        out["prepara"] = [b for b in d.file.read_text(encoding="utf-8").split("### ") if "[c:K2]" in b][:1]
    except Exception as e:
        out["prepara"] = [f"SOLLEVA {type(e).__name__}: {e}"]
# le tre vie che mostrano una voce alla persona: domande, il messaggio in chat e la pagina
if QUANDO == "spezzata":
    for via, fa in (("domande", C.domande_controllo), ("messaggio", C.messaggio_controllo)):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            fa(d)
        out[via] = json.loads(buf.getvalue())
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        C.pagina_controllo(d)
    html = (raw / "pagina-controllo.html").read_text(encoding="utf-8")
    dentro = html.split('<script type="application/json" id="voci">', 1)[1].split("</script>", 1)[0]
    out["immagini"] = {x["codice"]: x.get("immagine") for x in json.loads(dentro)["voci"]}
print(json.dumps(out, ensure_ascii=False))
"""


def con_i_segni(quando):
    """Il documento finto con una voce per parte, e la guida dei segni che lo legge; rende la sua uscita in JSON."""
    import json
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        raw = lavoro / "doc" / "_raw"
        (raw / "verifica-ritagli").mkdir(parents=True)
        (lavoro / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4\n")
        # il ritaglio che prepara ha scritto: e' quello che la voce mostra se il ritaglio con i segni non si fa
        (raw / "verifica-ritagli" / "P1-rosso.png").write_bytes(b"\x89PNG di prepara")
        (lavoro / "controllo-doc.md").write_text("\n".join([
            "# Controllo — doc", "", "## A — Punti aperti", "",
            "### A.1 — testo, pagina 1 [p:P1]", "", "![pagina 1](doc/_raw/verifica-ritagli/P1-rosso.png)", "",
            "**Risposta:** ", "", "## B — Caratteri del PDF", "",
            "### B.1 — il carattere segnato in rosso è «μ»? (2 volte) [s:F1 0x03BC]", "", "**Risposta:** ", "",
            "## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "", "**Risposta:** ", "",
            "### C.2 — chiusura dei giudici, pagina 1 [c:K2]", "", "**Risposta:** ", "",
            "### C.3 — chiusura dei giudici, pagina 1 [c:K3]", "", "**Risposta:** ", ""]),
            encoding="utf-8")
        if quando.startswith("formula"):
            # una formula del campione, con il ritaglio della verifica o senza; il file del controllo ha la sola voce
            (raw / "campione-ritagli").mkdir()
            if quando == "formula":
                (raw / "campione-ritagli" / "K4.png").write_bytes(b"\x89PNG della verifica")
            (lavoro / "controllo-doc.md").write_text("\n".join([
                "# Controllo — doc", "", "## C — Campione a caso", "", "### C.1 — formula, pagina 1 [c:K4]", "",
                "![pagina 1](doc/_raw/campione-ritagli/K4.png)", "", "**Risposta:** ", ""]), encoding="utf-8")
        if quando == "spezzata":
            # il ritaglio della verifica, di due pezzi; il file del controllo ha la sola voce del campione
            (raw / "campione-ritagli").mkdir()
            (raw / "campione-ritagli" / "K1.png").write_bytes(b"\x89PNG due pezzi")
            (lavoro / "controllo-doc.md").write_text("\n".join([
                "# Controllo — doc", "", "## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "",
                "![pagina 1](doc/_raw/campione-ritagli/K1.png)", "", "**Risposta:** ", ""]), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEGNI, str(QUI), str(lavoro), quando],
                           capture_output=True, env=env)
        tutto = (r.stdout + r.stderr).decode("utf-8", "replace")
        try:
            return json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1]), tutto
        except (ValueError, IndexError):
            return {}, tutto


visto, tutto = con_i_segni("normale")
voci, posti = visto.get("voci", {}), visto.get("posti", {})


def dentro(x, tra, gioco=0.5):
    """x, un tratto di colonne, sta in tra, con il gioco di qualche pixel"""
    return bool(x and tra) and tra[0] - gioco <= x[0] and x[1] <= tra[1] + gioco


a = (voci.get("p:P1") or {}).get("misura") or {}
esito("una voce A ha nel ritaglio il giallo sul tratto che la domanda mostra, con l'inchiostro dei caratteri ancora "
      "nero sotto, e la riga rossa sotto il solo carattere in dubbio, spessa sette pixel, sotto la coda della μ con "
      "lo spazio di tre pixel, senza coprire l'inchiostro",
      a.get("gialli", 0) > 0 and dentro(posti.get("pezzo"), a.get("x_gialli"), 1)
      and dentro(a.get("x_gialli"), posti.get("pezzo"), 4) and "«200 mm after»" in voci["p:P1"]["domanda"]
      and a.get("nero", 0) > 0 and a.get("rossi", 0) > 0 and dentro(a.get("x_rossi"), posti.get("μ"))
      and a.get("y_rossi") and a["y_rossi"][1] - a["y_rossi"][0] + 1 == 7 and a["y_rossi"][0] > posti.get("base", 1e9)
      and a["y_rossi"][0] == posti.get("coda", 0) + 1 + 3 and a.get("coperto") == 0
      and voci["p:P1"]["ritaglio"] == "P1-segno.png", tutto[-1500:])
b = (voci.get("s:F1 0x03BC") or {}).get("misura") or {}
esito("una voce B ha il giallo sulla parola che contiene il carattere e la riga rossa sotto il solo carattere, al posto "
      "del riquadro, sotto la sua coda e senza coprire l'inchiostro",
      b.get("gialli", 0) > 0 and dentro(b.get("x_gialli"), posti.get("μm"), 4) and b.get("rossi", 0) > 0
      and dentro(b.get("x_rossi"), posti.get("μ")) and b.get("y_rossi") and b["y_rossi"][1] - b["y_rossi"][0] + 1 == 7
      and b["y_rossi"][0] == posti.get("coda", 0) + 1 + 3 and b.get("coperto") == 0,
      tutto[-1500:])
c = (voci.get("c:K1") or {}).get("misura") or {}
esito("una voce C ha il giallo sull'intera frase, e nessun rosso",
      c.get("gialli", 0) > 0 and c.get("rossi") == 0 and dentro(posti.get("frase"), c.get("x_gialli"), 1)
      and dentro(c.get("x_gialli"), posti.get("frase"), 4), tutto[-1500:])
pagina = visto.get("pagina") or {}
esito("la pagina porta sotto il ritaglio la frase del livello e i caratteri del punto, e la finestra la stessa frase",
      visto.get("rc_pagina") == 0 and visto.get("modello") is True
      and pagina.get("p:P1", {}).get("dove") == "Nel ritaglio il giallo segna il tratto da leggere, e la riga rossa sta "
                                                "sotto il punto."
      and pagina["p:P1"].get("simbolo") == "Il punto: nel PDF «μ», nel .md «m»."
      and pagina.get("s:F1 0x03BC", {}).get("dove") == "Nel ritaglio il giallo segna la parola, e la riga rossa sta sotto "
                                                        "il carattere."
      and pagina.get("c:K1", {}).get("dove") == "Nel ritaglio il giallo segna la frase."
      and pagina["p:P1"]["dove"] in voci["p:P1"]["domanda"] and "AVVISO" not in visto.get("errori", "x"),
      tutto[-1500:])
g = voci.get("c:K2") or {}
esito("una chiusura dei giudici del campione arriva alla pagina con il ritaglio, la frase e il testo che la taratura fa "
      "per la stessa cosa: il giallo sul pezzo allargato a parole intere, nel posto del punto; se la riga del registro "
      "del punto non c'e' piu', la voce cade sulla frase cercata nella pagina",
      g.get("ritaglio") == "K2-zona.png"
      and (g.get("dove") or "").startswith("Nel ritaglio il giallo segna il testo da controllare")
      and "«wall thickness»" in (g.get("domanda") or "")
      and dentro((g.get("misura") or {}).get("x_gialli"), posti.get("giudici"), 4)
      and dentro(posti.get("giudici"), (g.get("misura") or {}).get("x_gialli"), 4)
      and (voci.get("c:K3") or {}).get("dove") == "Nel ritaglio il giallo segna la frase.",
      str({k: (voci.get(k) or {}) for k in ("c:K2", "c:K3")}) + str(posti.get("giudici")) + tutto[-1200:])
p_k2 = "".join(visto.get("prepara") or [])
esito("nel file del controllo una chiusura dei giudici non si cerca sulle sue poche parole: resta il ritaglio della "
      "verifica, senza il giallo, e la riga lo dice",
      "cerca nel ritaglio il testo qui sotto" in p_k2 and "campione-ritagli/K2.png" in p_k2 and "K2-rosso" not in p_k2,
      p_k2 + tutto[-800:])

# una formula del campione non si cerca sulle sue lettere, che una formula vicina porta uguali: il ritaglio e' quello
# della verifica, e se manca la pagina intera, senza giallo; la frase sotto il ritaglio lo dice
_f_con, _t_con = con_i_segni("formula")
_f_senza, _t_senza = con_i_segni("formula-senza")
_k4, _k4s = (_f_con.get("voci") or {}).get("c:K4") or {}, (_f_senza.get("voci") or {}).get("c:K4") or {}
esito("una formula del campione arriva alla pagina con il ritaglio della verifica e non con una zona cercata sulle sue "
      "lettere, anche quando la pagina le porta in un altro posto; se il ritaglio della verifica manca, con la pagina "
      "intera senza giallo; la frase sotto il ritaglio dice quale dei due",
      _k4.get("ritaglio") == "K4.png"
      and _k4.get("dove") == "Il ritaglio è la zona della formula, quella su cui la verifica l'ha confrontata, senza "
                             "segni."
      and _k4["dove"] in _k4.get("domanda", "")
      and _k4s.get("ritaglio") == "K4-zona.png" and (_k4s.get("misura") or {}).get("gialli") == 0
      and (_k4s.get("dove") or "").startswith("Il ritaglio della formula non c'è: è la pagina intera, senza segni.")
      and "AVVISO" not in _f_con.get("errori", "x") and "AVVISO" not in _f_senza.get("errori", "x"),
      str(_k4) + str(_k4s) + _t_con[-800:] + _t_senza[-800:])

visto, tutto = con_i_segni("solleva")
voci = visto.get("voci", {})
esito("un ritaglia che solleva da' l'AVVISO con la voce e l'errore, e la frase dice il ritaglio davvero mostrato: quello "
      "del file del controllo, senza il segno sul punto",
      "AVVISO - A.1: il ritaglio con i segni non si e' fatto (RuntimeError: ritaglio rotto per prova)" in visto.get("errori", "")
      and "AVVISO - C.1:" in visto.get("errori", "")
      and voci.get("p:P1", {}).get("ritaglio") == "P1-rosso.png"
      and voci["p:P1"]["dove"].startswith("Il programma non ha potuto segnare il punto: il ritaglio è quello del file del "
                                          "controllo")
      and "«mm» (nel PDF «μm»)" in voci["p:P1"]["dove"]
      and voci.get("c:K1", {}).get("dove", "").startswith("Il ritaglio non c'è"), tutto[-1500:])

# una frase del campione spezzata fra due pagine non si ritrova su nessuna pagina sola: la persona vede il ritaglio della
# verifica, campione-ritagli/<id>.png, di due pezzi, come nel file scritto da prepara, e non la pagina intera senza segni,
# nella pagina, in domande e nel messaggio in chat
visto, tutto = con_i_segni("spezzata")
k1 = (visto.get("voci") or {}).get("c:K1") or {}
d_k1 = next((v for v in (visto.get("domande") or {}).get("voci") or [] if v.get("codice") == "c:K1"), {})
m_k1 = visto.get("messaggio") or {}
esito("una frase del campione che non si ritrova su una pagina sola mostra il ritaglio della verifica, di due pezzi, "
      "nella pagina, in domande e nel messaggio in chat, e la frase sotto il ritaglio lo dice",
      k1.get("ritaglio") == "K1.png"
      and (k1.get("dove") or "").startswith("Il programma non ha ritrovato la frase in una pagina sola: il ritaglio è "
                                            "quello della verifica.")
      and (k1.get("dove") or "") in (k1.get("domanda") or "")
      and Path(d_k1.get("ritaglio") or "").name == "K1.png" and Path(d_k1["ritaglio"]).parent.name == "campione-ritagli"
      and m_k1.get("voci") == ["c:K1"] and [Path(x).name for x in m_k1.get("ritagli") or []] == ["K1.png"]
      and (visto.get("immagini") or {}).get("c:K1")
      == "data:image/png;base64," + base64.b64encode(b"\x89PNG due pezzi").decode("ascii"),
      str(k1) + str(d_k1.get("ritaglio")) + str(m_k1.get("ritagli")) + tutto[-1500:])

# una scatola con i bordi scambiati - un carattere che il PDF scrive da destra a sinistra ha il bordo destro prima del
# sinistro - o fuori dalla pagina: il rettangolo di PIL rifiuta un bordo destro prima del sinistro («ValueError: x1 must
# be greater than or equal to x0»), e senza i bordi in ordine il ritaglio con i segni non si fa. Qui il rettangolo
# finto rifiuta come quello vero; i segni si disegnano con i bordi in ordine e tagliati alla pagina
SEGNA_STORTO = r"""
import json, sys, types
from pathlib import Path
sys.path.insert(0, sys.argv[1])
W, H = 200, 100
DISEGNATI = []
class Img:
    def __init__(self, mode="RGB", size=(W, H), colore=None):
        self.mode, self.size = mode, size
        self.px = [(255, 255, 255) if mode == "RGB" else 0] * (size[0] * size[1])
    def paste(self, src, pos, maschera): pass
    def load(self):
        img = self
        return type("Pixel", (), {"__getitem__": lambda s, k: img.px[k[1] * img.size[0] + k[0]]})()
class Disegno:
    def __init__(self, img): pass
    def rectangle(self, b, fill=None, **k):
        x0, y0, x1, y1 = b
        if x1 < x0:
            raise ValueError("x1 must be greater than or equal to x0")
        if y1 < y0:
            raise ValueError("y1 must be greater than or equal to y0")
        DISEGNATI.append(["giallo", *b])
    def line(self, c, fill=None, width=1):
        DISEGNATI.append(["rosso", c[0][0], c[1][0]])
pil = types.ModuleType("PIL"); dis = types.ModuleType("PIL.ImageDraw"); dis.Draw = Disegno; pil.ImageDraw = dis
pil.Image = types.SimpleNamespace(new=lambda mode, size, colore=None: Img(mode, size, colore))
pil.ImageChops = types.SimpleNamespace(multiply=lambda a, b: a)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = dis
import controllo as C
uscita = {}
try:
    # una scatola con i bordi scambiati, una tutta a sinistra della pagina, una che esce a destra; una riga rossa
    # con i bordi scambiati
    C.segna(Img(), [(120, 10, 80, 20), (-50, 10, -10, 20), (150, 30, 400, 40)], [(90.0, 60.0, 50.0)], 1)
    uscita["segni"] = DISEGNATI
except Exception as e:
    uscita["errore"] = f"{type(e).__name__}: {e}"
# la scatola di una riga con un carattere scritto da destra a sinistra: i suoi due bordi, in ordine
pg = types.SimpleNamespace(cy=[0.5, 0.5], alt=[0.1, 0.1], x0=[0.30, 0.50], x1=[0.40, 0.42])
uscita["scatola"] = [round(v, 3) for v in C.scatole_per_riga(pg, [0, 1], 1, 1, margine=0)[0]]
print(json.dumps(uscita))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", SEGNA_STORTO, str(QUI)], capture_output=True)
try:
    storto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    storto = {}
esito("i segni con una scatola dai bordi scambiati o fuori dalla pagina si disegnano, con i bordi in ordine e tagliati "
      "alla pagina, e la scatola fuori non si disegna; la scatola di una riga prende i due bordi di ogni carattere",
      "errore" not in storto and storto.get("segni") == [["giallo", 80, 10, 120, 20], ["giallo", 150, 30, 199, 40],
                                                          ["rosso", 60.0, 90.0]]
      and storto.get("scatola") == [0.3, 0.45, 0.5, 0.55],
      str(storto) + (r.stdout + r.stderr).decode("utf-8", "replace")[-600:])

# un PDF che non c'e' ferma domande e pagina, con il messaggio: senza, ogni voce mostrerebbe in silenzio il ritaglio
# del file del controllo
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG, [{"id": "P1", "pagina": "1", "md": "x"}])
    (lavoro / "controllo-doc.md").write_text("# Controllo — doc\n", encoding="utf-8")
    usciti = [lancia(lavoro, lavoro / "doc" / "doc.pdf", azione=a) for a in ("pagina", "domande")]
    esito("un PDF che non c'e' ferma pagina e domande con il messaggio, e la pagina non si scrive",
          all(rc != 0 and "non c'e' il PDF" in out and "Traceback" not in out for rc, out in usciti)
          and not (lavoro / "doc" / "_raw" / "pagina-controllo.html").exists(), str(usciti))

# Gli apici e i pedici scritti a parole, nella forma con cui le domande li dicono: «fins.[apice 14–16]», «Q[pedice c]»,
# «T[apice 4]». leggi li scrive nella forma del .md - in LaTeX in una formula, nel testo come pdf2md.py -, e la pagina,
# che li fa scrivere anche con i pulsanti «Apice» e «Pedice», mostra nell'anteprima la stessa forma. Una scrittura che
# non si chiude si rifiuta, nella pagina, in rispondi-pagina e in leggi, e non arriva al registro
import ast
sys.path.insert(0, str(QUI))
import controllo as _C  # noqa: E402


def tabelle_di_pdf2md() -> dict:
    """APICI, PEDICI e LETTERE_SU come pdf2md.py li scrive, lette dal sorgente: pdf2md.py vuole pypdfium2."""
    out = {}
    for n in ast.parse((QUI / "pdf2md.py").read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("APICI", "PEDICI",
                                                                                                   "LETTERE_SU"):
            chiamata = n.value.args[0] if n.targets[0].id == "LETTERE_SU" else n.value
            a, b = (x.value for x in chiamata.args)
            out[n.targets[0].id] = dict(zip(a, b))
    return out


pdf2md_tab = tabelle_di_pdf2md()
esito("le tabelle con cui controllo.py scrive nel testo gli apici e i pedici sono quelle di pdf2md.py",
      len(pdf2md_tab) == 3 and _C.IN_APICE == pdf2md_tab["APICI"] | pdf2md_tab["LETTERE_SU"]
      and _C.IN_PEDICE == pdf2md_tab["PEDICI"], str(pdf2md_tab))
ESEMPI_LIVELLI = [
    ("fins.[apice 14–16]", False), ("fins.[apice 14–16]", True), ("Q[pedice c]", True), ("Q[pedice c]", False),
    ("T[apice 4]", False), ("T[apice 4]", True), ("al.[apice25]", False), ("x[apice a,b]", False),
    ("x[apice 1,2]", False), ("e[apice x[pedice 2]]", False), ("e[apice x[pedice 2]]", True), ("CO[Pedice 2]", False),
    ("H[pedice 2]O e [12]", False), ("10[apice -3]", False), ("10[apice −3]", False), ("[apice  3 ]", False),
    ("x[pedice 𝑥2]", False), ("fins.[apice 14–16", False), ("fins.[apice 14–16", True), ("ciao [apice]", False),
    ("a[apice {b}]", False), ("a[pedice b[1]]", False), ("senza apici", True), ("fins.[apice 14-16]", False),
    ("fins.[apice 14-16]", True), ("x[pedice 1-2]", False), ("1-2 a[apice 3-4]", False), ("x[apice a-b]", False),
    ("x[apice 2-]", False)]
atteso_livelli = {
    ("fins.[apice 14–16]", False): ("fins.$^{14–16}$", ""), ("Q[pedice c]", True): ("Q_{c}", ""),
    ("T[apice 4]", False): ("T⁴", ""), ("T[apice 4]", True): ("T^{4}", ""), ("Q[pedice c]", False): ("Q$_{c}$", ""),
    ("al.[apice25]", False): ("al.²⁵", ""), ("x[apice a,b]", False): ("xᵃ,ᵇ", ""),
    ("x[apice 1,2]", False): ("x$^{1,2}$", ""), ("e[apice x[pedice 2]]", False): ("e$^{x_{2}}$", ""),
    ("CO[Pedice 2]", False): ("CO₂", ""), ("H[pedice 2]O e [12]", False): ("H₂O e [12]", ""),
    ("10[apice -3]", False): ("10$^{-3}$", ""), ("10[apice −3]", False): ("10⁻³", ""),
    ("fins.[apice 14–16", False): (None, "«[apice 14–16» non si chiude: manca la «]» in fondo"),
    # il trattino corto fra due cifre, dentro un apice o un pedice, e' quello lungo del PDF; altrove resta
    ("fins.[apice 14-16]", False): ("fins.$^{14–16}$", ""), ("fins.[apice 14-16]", True): ("fins.^{14–16}", ""),
    ("x[pedice 1-2]", False): ("x$_{1–2}$", ""), ("1-2 a[apice 3-4]", False): ("1-2 a$^{3–4}$", ""),
    ("x[apice a-b]", False): ("x$^{a-b}$", ""), ("x[apice 2-]", False): ("x$^{2-}$", "")}
visti_livelli = {k: _C.livelli_nel_md(*k) for k in ESEMPI_LIVELLI}
esito("livelli_nel_md scrive gli apici e i pedici a parole in LaTeX in una formula e nel testo come pdf2md.py, con la "
      "formula dove un carattere non ha la forma in apice, e il trattino corto fra due cifre come quello lungo; e "
      "rifiuta uno che non si chiude, con il messaggio",
      all(visti_livelli[k] == v for k, v in atteso_livelli.items())
      and all(visti_livelli[(t, f)][0] is None for t, f in [("ciao [apice]", False), ("a[apice {b}]", False),
                                                             ("a[pedice b[1]]", False), ("fins.[apice 14–16", True)]),
      str({k: v for k, v in visti_livelli.items() if atteso_livelli.get(k, v) != v}))

GIRO_DEI_LIVELLI = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const esempi = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const js = html.split("<script>\n")[1].split("</script>")[0];
const dati = html.split('<script type="application/json" id="voci">')[1].split("</script>")[0];
const els = {};
function el(id) {
  if (!els[id]) els[id] = {id, hidden: false, disabled: false, className: "", textContent: id === "voci" ? dati : "",
    value: "", attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = v; }, replaceChildren() { this.children = []; },
    append(...c) { this.children.push(...c); }, focus() {}};
  return els[id];
}
const scritte = [];
global.document = {getElementById: el, title: "", createElement: () => el("__" + Math.random()),
  createTextNode: s => ({text: s})};
global.window = {claude: {use: async n => n === "db" ? {doc: p => ({set: async d => { scritte.push([p, d]); }}),
  collection: () => ({get: async () => ({docs: []})})} : null}};
eval(js);
const tick = () => new Promise(r => setTimeout(r, 20));
const o = {nel_md: esempi.map(([t, f]) => { const r = nelMd(t, f); return [r.testo, r.errore]; })};
function scegli(a, b) { els.testo.selectionStart = a; els.testo.selectionEnd = b; }
(async () => {
  await tick();
  // A.1, nel testo: il tratto scelto va in apice con il pulsante
  o.pulsanti_p1 = !els.livelli.hidden;
  els.no.onclick(); els.testo.value = "fins.14–16"; scegli(5, 10); els.apice.onclick();
  o.apice = els.testo.value; els.save.onclick(); o.anteprima1 = els["anteprima-testo"].textContent;
  els.si.onclick(); await tick();
  // A.2, in una formula: il pedice con il pulsante, e l'anteprima in LaTeX
  els.no.onclick(); els.testo.value = "Qc"; scegli(1, 2); els.pedice.onclick();
  o.pedice = els.testo.value; els.save.onclick(); o.anteprima2 = els["anteprima-testo"].textContent;
  els.si.onclick(); await tick();
  // A.3: senza un tratto scelto il pulsante scrive le due parti al cursore; poi il tratto scritto a mano
  els.no.onclick(); els.testo.value = "T"; scegli(1, 1); els.apice.onclick(); o.vuoto = els.testo.value;
  els.testo.value = "T[apice 4]"; els.save.onclick(); o.anteprima3 = els["anteprima-testo"].textContent;
  els.si.onclick(); await tick();
  // A.4: una scrittura che non si chiude non apre l'anteprima e non si salva
  els.no.onclick(); els.testo.value = "fins.[apice 20–22"; const prima = scritte.length; els.save.onclick(); await tick();
  o.sbagliato = [els.err.hidden, els.err.textContent, els.anteprima.hidden, scritte.length - prima];
  o.salvate = scritte.map(([p, d]) => [p, d.testo]);
  // un carattere del PDF non ha i pulsanti: si va a B.1 passando A.4 e A.5 con «È corretto»
  els.ok.onclick(); await tick(); els.ok.onclick(); await tick();
  o.voce_s = els.tag.textContent; o.pulsanti_s = !els.livelli.hidden;
  console.log(JSON.stringify(o));
})();
"""
with tempfile.TemporaryDirectory() as t:
    import json
    import shutil
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    righe_md = ["# Titolo", "", "Come in Rossi et al. fins.14–16 e altrove.", "", "Il flusso $Qc = 3$ W entra.", "",
                "La legge T vale.", "", "Vedi Bianchi fins.20–22 qui.", "", "$$", "Qc + 1 = 3", "$$", ""]
    (cart / "testo.md").write_text("\n".join(righe_md), encoding="utf-8")
    md_prima = (cart / "testo.md").read_bytes()
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P1", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "fins.14–16", "riga": "3", "tipo": "testo",
         "prima": "fins.14–16", "dopo": "fins.1416"},
        {"id": "P2", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "Qc", "riga": "5", "tipo": "testo",
         "prima": "Qc", "dopo": "QC"},
        {"id": "P3", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "T", "riga": "7", "tipo": "testo",
         "prima": "T", "dopo": "Tt"},
        {"id": "P4", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "fins.20–22", "riga": "9", "tipo": "testo",
         "prima": "fins.20–22", "dopo": "fins.2022"},
        {"id": "P5", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "Qc", "riga": "12", "tipo": "formula",
         "prima": "Qc", "dopo": "QC"}])
    scrivi_csv(cart / "_raw" / "simboli.csv", CAMPI_SIM,
               [{"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "3"}])
    controllo = lavoro / "controllo-doc.md"
    voce = lambda n, a, b: [f"### A.{n} — testo, pagina 2 [p:P{n}]", "",  # noqa: E731
                            f"(per chi vuole il dettaglio: `{a}` → `{b}`)", "", "**Risposta:** ", ""]
    controllo.write_text("\n".join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""] + voce(1, "fins.14–16", "fins.1416") + voce(2, "Qc", "QC")
        + voce(3, "T", "Tt") + voce(4, "fins.20–22", "fins.2022") + voce(5, "Qc", "QC")
        + ["## B — Caratteri del PDF", "", "### B.1 — nel riquadro rosso si vede «α»? (3 volte) [s:F1 0041]", "",
           "**Risposta:** ", ""]), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, azione="pagina")
    html = (cart / "_raw" / "pagina-controllo.html").read_text(encoding="utf-8") if rc == 0 else ""
    apre = '<script type="application/json" id="voci">'
    dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else "{}"
    dati = json.loads(dentro)
    v = {x["codice"]: x for x in dati.get("voci", [])}
    modello = (QUI / "pagina_controllo.html").read_text(encoding="utf-8")
    esito("la pagina porta accanto al campo i pulsanti «Apice» e «Pedice», le tabelle del testo, e per ogni punto se "
          "il pezzo sta in una formula: nella riga fra «$», o in una voce di formula",
          rc == 0 and '<button id="apice" type="button">Apice</button>' in modello
          and '<button id="pedice" type="button">Pedice</button>' in modello
          and dati.get("nel_testo") == {"apice": _C.IN_APICE, "pedice": _C.IN_PEDICE}
          and [v.get(f"p:P{n}", {}).get("in_formula") for n in range(1, 6)] == [False, True, False, False, True],
          out[-600:] + str([x.get("in_formula") for x in v.values()]))
    giro = lavoro / "giro.js"
    giro.write_text(GIRO_DEI_LIVELLI, encoding="utf-8")
    esempi = lavoro / "esempi.json"
    esempi.write_text(json.dumps(ESEMPI_LIVELLI, ensure_ascii=False), encoding="utf-8")
    node = shutil.which("node")
    g = subprocess.run([node, str(giro), str(cart / "_raw" / "pagina-controllo.html"), str(esempi)],
                       capture_output=True) if node else None
    try:
        o = json.loads(g.stdout.decode("utf-8")) if g and g.returncode == 0 else {}
    except ValueError:
        o = {}
    if not node:
        print("nota  la prova degli apici e dei pedici nella pagina, in node, non gira: node non c'e'", flush=True)
    else:
        esito("in node l'anteprima traduce gli apici e i pedici a parole come livelli_nel_md, sugli stessi esempi e "
              "con gli stessi messaggi",
              [tuple(x) for x in o.get("nel_md", [])] == [visti_livelli[k] for k in ESEMPI_LIVELLI],
              str([(k, x) for k, x in zip(ESEMPI_LIVELLI, o.get("nel_md", [])) if tuple(x) != visti_livelli[k]])
              + (g.stdout + g.stderr).decode("utf-8", "replace")[-600:])
        esito("in node i pulsanti avvolgono il tratto scelto in «[apice …]» e «[pedice …]», o scrivono le due parti al "
              "cursore; l'anteprima mostra la forma del .md; una scrittura che non si chiude non si salva; un carattere "
              "del PDF non ha i pulsanti",
              o.get("pulsanti_p1") is True and o.get("apice") == "fins.[apice 14–16]"
              and o.get("anteprima1") == "Nel .md diventerà: «Come in Rossi et al. fins.$^{14–16}$ e altrove.»"
              and o.get("pedice") == "Q[pedice c]"
              # in una formula, dove la verifica legge le formule a parole, l'anteprima e' a parole come il pezzo
              and o.get("anteprima2") == ("Nel .md diventerà, a parole: «Il flusso Q[pedice c] = 3 W entra.»"
                                          if "md_parole" in v.get("p:P2", {}) else
                                          "Nel .md diventerà: «Il flusso $Q_{c} = 3$ W entra.»")
              and o.get("vuoto") == "T[apice ]" and o.get("anteprima3") == "Nel .md diventerà: «La legge T⁴ vale.»"
              and o.get("sbagliato") == [False, "«[apice 20–22» non si chiude: manca la «]» in fondo.", True, 0]
              and o.get("salvate") == [["risposte/p-P1", "fins.[apice 14–16]"], ["risposte/p-P2", "Q[pedice c]"],
                                       ["risposte/p-P3", "T[apice 4]"]]
              and o.get("voce_s", "").startswith("B") and o.get("pulsanti_s") is False,
              (g.stdout + g.stderr).decode("utf-8", "replace")[-900:])
    risposte = lavoro / "risposte.json"
    risposte.write_text(json.dumps([
        {"codice": "p:P1", "esito": "sbagliato", "testo": "fins.[apice 14-16]"},
        {"codice": "p:P2", "esito": "sbagliato", "testo": "Q[pedice c]"},
        {"codice": "p:P3", "esito": "sbagliato", "testo": "T[apice 4]"},
        {"codice": "p:P4", "esito": "sbagliato", "testo": "fins.[apice 20–22"},
        {"codice": "p:P5", "esito": "sbagliato", "testo": "Q[pedice c]"}], ensure_ascii=False), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, "--file", str(risposte), azione="rispondi-pagina")
    scritto = controllo.read_text(encoding="utf-8")
    esito("rispondi-pagina scrive nel file gli apici e i pedici a parole come la persona li ha scritti, e rifiuta con il "
          "messaggio quello che non si chiude",
          rc == 1 and "registrate: 4 (p:P1, p:P2, p:P3, p:P5)" in out and "rifiutate: 1" in out
          and "p:P4: «[apice 20–22» non si chiude: manca la «]» in fondo. Niente scritto" in out
          and "**Risposta:** sbagliato: «fins.14–16» → «fins.[apice 14-16]»" in scritto
          and "[apice 20–22" not in scritto, out[-900:])
    # la stessa scrittura messa a mano nel file del controllo: leggi la rifiuta, e il punto resta aperto
    controllo.write_text(scritto.replace("### A.4 — testo, pagina 2 [p:P4]\n\n(per chi vuole il dettaglio: "
                                         "`fins.20–22` → `fins.2022`)\n\n**Risposta:** ",
                                         "### A.4 — testo, pagina 2 [p:P4]\n\n(per chi vuole il dettaglio: "
                                         "`fins.20–22` → `fins.2022`)\n\n**Risposta:** sbagliato: «fins.20–22» → "
                                         "«fins.[apice 20–22»", 1), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, azione="leggi")
    reg = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    esito("leggi scrive la correzione nella forma del .md: «fins.[apice 14-16]», con il trattino corto, nel testo "
          "«fins.$^{14–16}$», con quello lungo del PDF; "
          "«Q[pedice c]» in una formula fra «$» e in una voce di formula «Q_{c}», «T[apice 4]» nel testo «T⁴»; "
          "una scrittura che non si chiude resta da guardare con il messaggio, e non entra nel registro ne' nel .md",
          rc == 0 and [(reg[f"P{n}"]["esito"], reg[f"P{n}"]["dopo"]) for n in (1, 2, 3, 5)]
          == [("correggi", "fins.$^{14–16}$"), ("correggi", "Q_{c}"), ("correggi", "T⁴"), ("correggi", "Q_{c}")]
          and (reg["P4"]["esito"], reg["P4"]["dopo"], reg["P4"]["chi"]) == ("", "fins.2022", "")
          and "punto P4: sbagliato: «fins.20–22» → «fins.[apice 20–22» (la correzione non si scrive: «[apice 20–22» "
              "non si chiude: manca la «]» in fondo)" in out
          and "da guardare: 1" in out and (cart / "testo.md").read_bytes() == md_prima, out[-900:] + str(reg))

# il segno del punto si cerca nella scatola che la verifica scrive accanto ai suoi ritagli, in _zone.json: la scatola
# di un'altra pagina, o un file che non si legge, non vale; e quando il tratto sta in piu' posti che il programma non
# distingue la frase lo dice, senza riga rossa
with tempfile.TemporaryDirectory() as t:
    import types
    raw = Path(t)
    (raw / "verifica-ritagli").mkdir()
    d_finto = types.SimpleNamespace(raw=raw, suf="")
    (raw / "verifica-ritagli" / "_zone.json").write_text(
        '{"P1.png": [3, 0.1, 0.32, 0.9, 0.34], "P2.png": [4, 0.1, 0.2, 0.9, 0.3]}', encoding="utf-8")
    scatole = [_C.scatola_del_punto(d_finto, {"id": i, "pagina": p}) for i, p in (("P1", "3"), ("P2", "3"), ("P9", "3"))]
    (raw / "verifica-ritagli" / "_zone.json").write_text("{non e' JSON", encoding="utf-8")
    rotta = _C.scatola_del_punto(d_finto, {"id": "P1", "pagina": "3"})
    frase = _C.frase_del_segno("posti", {"prima": "There are no con icts", "dopo": "There are no conflicts"}, None)
    esito("il segno prende la scatola del punto da _zone.json della verifica, solo della sua pagina; e la frase dei "
          "piu' posti dice che il programma non sceglie",
          scatole == [(0.1, 0.32, 0.9, 0.34), None, None] and rotta is None
          and frase == "Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché «con icts» "
                       "(nella correzione «conflicts») compare più volte nel tratto e il programma non sa quale sia il "
                       "punto: guarda quella della riga del .md.", f"{scatole} {rotta} {frase}")

# Le voci di formula: la pagina disegna sopra il testo del .md, e sopra la proposta, la formula, con KaTeX caricato da
# cdnjs in MathML, che il browser mostra senza il foglio di stile di KaTeX. pagina mette il LaTeX del .md nelle sole
# voci di formula - un punto di tipo formula, un pezzo fra «$», una voce D che e' una formula intera, una formula del
# campione -, senza i «$» e senza il «\tag»; il testo resta com'e'. In node, con un KaTeX finto: la voce di formula ha
# la formula disegnata e il testo, quella di testo no; senza KaTeX, o con una formula che KaTeX non sa disegnare, la
# pagina mostra il solo testo, senza errori, e una riga lo dice
GIRO_DELLE_FORMULE = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const modo = process.argv[3];
const js = html.split("<script>\n")[1].split("</script>")[0];
const dati = html.split('<script type="application/json" id="voci">')[1].split("</script>")[0];
const els = {};
function el(id) {
  if (!els[id]) els[id] = {id, hidden: false, disabled: false, className: "", textContent: id === "voci" ? dati : "",
    value: "", attrs: {}, children: [], innerHTML: "", setAttribute(k, v) { this.attrs[k] = v; },
    replaceChildren() { this.children = []; this.innerHTML = ""; }, append(...c) { this.children.push(...c); },
    focus() {}};
  return els[id];
}
global.document = {getElementById: el, title: "", createElement: () => el("__" + Math.random()),
  createTextNode: s => ({text: s})};
const chiamate = [];
const katex = {
  finto: {renderToString: (t, o) => { chiamate.push([t, o]); return '<span class="katex"><math display="block"><mi>' +
    t + "</mi></math></span>"; }},
  rotto: {renderToString: t => '<span class="katex-error" title="ParseError" style="color:#cc0000">' + t + "</span>"},
  lancia: {renderToString: () => { throw new Error("rotto"); }}}[modo];
global.window = {katex, claude: {use: async n => n === "db" ? {doc: () => ({set: async () => {}}),
  collection: () => ({get: async () => ({docs: []})})} : null}};
eval(js);
const tick = () => new Promise(r => setTimeout(r, 20));
const testi = JSON.parse(process.argv[4] || "{}");
const o = {voci: [], chiamate};
(async () => {
  await tick();
  for (let k = 0; k < JSON.parse(dati).voci.length; k++) {
    const voce = els.tag.textContent.split(" · ").pop();
    o.voci.push({tag: els.tag.textContent, md: els.md.textContent, prop: els.prop.textContent,
      formula: !els["md-formula"].hidden, disegno: els["md-disegno"].innerHTML,
      formula_prop: !els["prop-formula"].hidden, disegno_prop: els["prop-disegno"].innerHTML,
      senza: els["senza-disegno"].hidden ? null : els["senza-disegno"].textContent,
      chiedi: els["testo-label"].textContent});
    // l'anteprima del testo che la persona scrive: la formula che verra', disegnata, e sotto il testo
    if (voce in testi) {
      els.no.onclick(); els.testo.value = testi[voce]; els.save.onclick();
      Object.assign(o.voci[o.voci.length - 1], {ant_titolo: els["anteprima-titolo"].hidden ? null :
        els["anteprima-titolo"].textContent, ant_disegno: els["anteprima-formula"].hidden ? null :
        els["anteprima-disegno"].innerHTML, ant_testo: els["anteprima-testo"].textContent});
      els.correggo.onclick();
    }
    els.next.onclick();
  }
  console.log(JSON.stringify(o));
})();
"""
with tempfile.TemporaryDirectory() as t:
    import json
    import re
    import shutil
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    F1 = r"$$ L_{\infty} = 2.65 \left[ x \right]^{1 / 2} \tag{3} $$"
    righe_md = ["# Titolo", "", F1, "", "Il flusso $Qc = 3$ W entra.", "", "Come in Rossi et al. fins.14–16 e altrove.",
                "", "$$ a^{2} + b^{2} $$", "", "the ratio $x_{1}$ is high", ""]
    (cart / "testo.md").write_text("\n".join(righe_md), encoding="utf-8", newline="\n")
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P1", "pagina": "2", "stato": "aperto", "pdf": "L∞ = 2.65 [ y ]1/2", "md": F1, "riga": "3",
         "tipo": "formula", "prima": F1, "dopo": F1.replace("[ x", "[ y")},
        {"id": "P2", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "Qc", "riga": "5", "tipo": "testo",
         "prima": "Qc", "dopo": "QC"},
        {"id": "P3", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "fins.14–16", "riga": "7", "tipo": "testo",
         "prima": "fins.14–16", "dopo": "fins.1416"},
        {"id": "P4", "pagina": "2", "stato": "aperto", "pdf": "a2 + b3", "md": "$$ a^{2} + b^{2} $$", "riga": "9",
         "tipo": "formula", "nota": "solo nel PDF: '3'  solo nel .md: '2'"},
        {"id": "P5", "pagina": "2", "stato": "aperto", "pdf": "x", "md": "the ratio $x_{1}$ is high", "riga": "11",
         "tipo": "testo"}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", CAMPI_PROP,
               [{"id": "P5", "prima": "$x_{1}$", "dopo": "$x_{2}$", "commento": "composta", "quando": "2026-01-01"}])
    scrivi_csv(cart / "_raw" / "campione.csv", CAMPI_CAM, [
        {"id": "K1", "tipo": "formula", "pagina": "1", "nel_md": r"$$ \frac{1}{2} \tag{4} $$"},
        {"id": "K2", "tipo": "frase", "pagina": "1", "nel_md": "Una frase."},
        {"id": "K3", "tipo": "chiusura dei giudici", "pagina": "1", "nel_md": "Una chiusura."}])
    voce = lambda n: [f"### A.{n} — testo, pagina 2 [p:P{n}]", "", "**Risposta:** ", ""]  # noqa: E731
    (lavoro / "controllo-doc.md").write_text("\n".join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""] + voce(1) + voce(2) + voce(3) + voce(4)
        + ["## C — Campione a caso", "", "### C.1 — formula, pagina 1 [c:K1]", "", "**Risposta:** ", "",
           "### C.2 — frase, pagina 1 [c:K2]", "", "**Risposta:** ", "",
           "### C.3 — chiusura dei giudici, pagina 1 [c:K3]", "", "**Risposta:** ", ""]), encoding="utf-8")
    rc, out = lancia(lavoro, pdf, azione="pagina")
    f = cart / "_raw" / "pagina-controllo.html"
    html = f.read_text(encoding="utf-8") if rc == 0 and f.exists() else ""
    apre = '<script type="application/json" id="voci">'
    dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else "{}"
    voci = json.loads(dentro).get("voci", [])
    # la voce D porta il prima e il dopo a parole dove revisione.py ha la verifica per leggerli, e com'e' dove no: la
    # prova guarda il LaTeX che pagina vi aggiunge
    v = {":".join(x["codice"].split(":")[:2]): x for x in voci}
    formule = {k: (x.get("latex"), x.get("latex_proposta")) for k, x in v.items()}
    esito("pagina mette il LaTeX del .md nelle sole voci di formula - un punto di tipo formula, con la formula intera "
          "dove non c'e' proposta, un pezzo fra «$», una voce D, una formula del campione -, senza i «$» e senza il "
          "«\\tag»; il testo della voce resta com'e'",
          rc == 0 and list(formule) == ["p:P1", "p:P2", "p:P3", "p:P4", "r:P5", "c:K1", "c:K2", "c:K3"]
          and formule == {
              "p:P1": (r"L_{\infty} = 2.65 \left[ x \right]^{1 / 2}", r"L_{\infty} = 2.65 \left[ y \right]^{1 / 2}"),
              "p:P2": ("Qc", "QC"), "p:P3": (None, None), "p:P4": ("a^{2} + b^{2}", None),
              "r:P5": ("x_{1}", "x_{2}"), "c:K1": (r"\frac{1}{2}", None), "c:K2": (None, None),
              "c:K3": (None, None)}
          and all("latex" not in x and "latex_proposta" not in x for k, x in v.items() if k in ("p:P3", "c:K2"))
          and (v["p:P1"]["md"], v["p:P1"]["proposta"], v["p:P2"]["md"]) == (F1, F1.replace("[ x", "[ y"), "Qc"),
          out[-900:] + str(formule) + str({k: x.get("md") for k, x in v.items()}))
    esito("pagina dice «chiusura dei giudici» nella parte di una voce del campione che viene dai giudici, e solo li'",
          v.get("c:K3", {}).get("parte") == "C · campione · chiusura dei giudici"
          and v.get("c:K2", {}).get("parte") == "C · campione" and v.get("c:K1", {}).get("parte") == "C · campione",
          str({k: x.get("parte") for k, x in v.items()}))
    # sotto il disegno la versione a parole, quella della parte D, senza il «\tag»; md, proposta e intorno, con cui
    # l'anteprima e le risposte compongono la correzione, restano nella forma del .md. Dove la verifica non si carica
    # le formule non si leggono a parole, e la voce non porta la versione a parole
    import revisione as _RV
    parole = _RV.verifica_caricata() is not None
    a_parole = {k: (x.get("md_parole"), x.get("proposta_parole"), x.get("intorno_parole"), x.get("formula_attorno"))
                for k, x in v.items() if k.startswith("p:")}
    esito("pagina da' alle voci di formula di A il testo e la proposta a parole, senza il «\\tag», il tratto della "
          "riga a parole e il LaTeX attorno al pezzo nella sua formula, per l'anteprima; la riga sopra il campo dice il "
          "pezzo a parole; la voce di testo e la formula senza proposta, gia' ridotta ai caratteri, no",
          rc == 0 and a_parole == ({
              "p:P1": ("L[pedice ∞] = 2.65 [ x ][apice 1 / 2]", "L[pedice ∞] = 2.65 [ y ][apice 1 / 2]",
                       {"prima": "", "dopo": ""}, {"prima": "", "dopo": ""}),
              "p:P2": ("Qc", "QC", {"prima": "Il flusso ", "dopo": " = 3 W entra."}, {"prima": "", "dopo": " = 3"}),
              "p:P3": (None, None, None, None), "p:P4": (None, None, None, None)} if parole else {
              "p:P1": (None, None, None, {"prima": "", "dopo": ""}),
              "p:P2": (None, None, None, {"prima": "", "dopo": " = 3"}),
              "p:P3": (None, None, None, None), "p:P4": (None, None, None, None)})
          and v["p:P1"]["intorno"] == {"prima": "", "dopo": ""}
          and v["p:P1"]["chiedi"] == ("Scrivi il testo che vedi al posto di «L[pedice ∞] = 2.65 [ x ][apice 1 / 2]»."
                                      if parole else f"Scrivi il testo che vedi al posto di «{F1}».")
          and v["p:P3"]["chiedi"] == "Scrivi il testo che vedi al posto di «fins.14–16».",
          str(a_parole) + str(v["p:P1"].get("chiedi")))
    modello = (QUI / "pagina_controllo.html").read_text(encoding="utf-8")
    carica = re.findall(r'<script src="(https://[^"]+)"', modello)
    esito("il modello carica KaTeX dallo script UMD di cdnjs, con una versione esatta e la sua impronta, e lo usa in "
          "MathML; l'uscita di KaTeX e' il solo HTML che la pagina inserisce",
          len(carica) == 1
          and re.fullmatch(r"https://cdnjs\.cloudflare\.com/ajax/libs/KaTeX/\d+\.\d+\.\d+/katex\.min\.js", carica[0])
          is not None
          and 'integrity="sha384-' in modello and 'output: "mathml"' in modello and "throwOnError: false" in modello
          and "displayMode: true" in modello and modello.count("innerHTML =") == 1
          and "dentro.innerHTML = uscita" in modello and '<link rel="stylesheet" href="https://cdn' not in modello
          and "la formula come la legge il programma; correggi sotto, a parole" in modello, str(carica))
    giro = lavoro / "giro.js"
    giro.write_text(GIRO_DELLE_FORMULE, encoding="utf-8")
    node = shutil.which("node")
    giri = {}
    for modo in ("finto", "assente", "rotto", "lancia"):
        testi = json.dumps({"A.1": "L[pedice ∞] = 2.65 [ y ][apice 1 / 2]", "A.2": "Q[pedice c]",
                            "A.3": "fins.[apice 14–16]", "D.1": "x[pedice 3]"}, ensure_ascii=False)
        g = subprocess.run([node, str(giro), str(f), modo, testi], capture_output=True) if node and html else None
        try:
            giri[modo] = json.loads(g.stdout.decode("utf-8")) if g and g.returncode == 0 else {"errore": (
                (g.stdout + g.stderr).decode("utf-8", "replace")[-600:] if g else "")}
        except ValueError:
            giri[modo] = {"errore": (g.stdout + g.stderr).decode("utf-8", "replace")[-600:]}
    if not node:
        print("nota  la prova delle formule disegnate nella pagina, in node, non gira: node non c'e'", flush=True)
    else:
        fi = giri.get("finto", {})
        per = {x["tag"].split(" · ")[-1]: x for x in fi.get("voci", [])}
        a1, a2, a3, d1, c1, c2 = (per.get(n, {}) for n in ("A.1", "A.2", "A.3", "D.1", "C.1", "C.2"))
        esito("in node, con un KaTeX finto, la voce di formula ha sopra il testo la formula disegnata in MathML, e sopra "
              "la proposta la sua; la voce di testo e la frase del campione no; nessuna riga dice che manca il disegno",
              len(per) == 8 and a1.get("formula") is True and "<mi>L_{\\infty} = 2.65" in a1.get("disegno", "")
              and a1.get("md") == (v["p:P1"].get("md_parole") or F1)
              and a1.get("prop") == (v["p:P1"].get("proposta_parole") or F1.replace("[ x", "[ y"))
              and a1.get("formula_prop") is True and "[ y" in a1.get("disegno_prop", "")
              and a3.get("formula") is False and a3.get("disegno") == "" and a3.get("formula_prop") is False
              and a3.get("md") == "fins.14–16"
              and d1.get("formula") is True and d1.get("md") == v["r:P5"]["md"]
              and "<mi>x_{2}</mi>" in d1.get("disegno_prop", "")
              and c1.get("formula") is True and c1.get("formula_prop") is False and c2.get("formula") is False
              and all(x.get("senza") is None for x in per.values())
              and all(op == {"output": "mathml", "throwOnError": False, "displayMode": True}
                      for _, op in fi.get("chiamate", [])),
              json.dumps(fi, ensure_ascii=False)[:1500])
        esito("in node l'anteprima di una formula mostra la formula che verra', disegnata dal testo della persona fra il "
              "LaTeX attorno al pezzo, e sotto il testo, a parole dove la voce e' a parole; una voce di testo resta "
              "com'era",
              a1.get("ant_titolo") == "Nel .md diventerà:"
              and a1.get("ant_disegno") == '<span class="katex"><math display="block"><mi>L_{∞} = 2.65 [ y ]^{1 / 2}'
                                           '</mi></math></span>'
              and a1.get("ant_testo") == ("A parole: «L[pedice ∞] = 2.65 [ y ][apice 1 / 2]»" if parole
                                          else "Come si scrive nel .md: «L_{∞} = 2.65 [ y ]^{1 / 2}»")
              and a2.get("ant_titolo") == "Nel .md diventerà:" and "<mi>Q_{c} = 3</mi>" in (a2.get("ant_disegno") or "")
              and a2.get("ant_testo") == ("A parole: «Il flusso Q[pedice c] = 3 W entra.»" if parole
                                          else "Come si scrive nel .md: «Il flusso $Q_{c} = 3$ W entra.»")
              and (a3.get("ant_titolo"), a3.get("ant_disegno")) == (None, None)
              and a3.get("ant_testo") == "Nel .md diventerà: «Come in Rossi et al. fins.$^{14–16}$ e altrove.»"
              and d1.get("ant_titolo") == "Entrerà:" and "<mi>x_{3}</mi>" in (d1.get("ant_disegno") or "")
              and (d1.get("ant_testo") or "").startswith("Al posto di «"),
              json.dumps({k: {c: x.get(c) for c in ("ant_titolo", "ant_disegno", "ant_testo")}
                          for k, x in per.items()}, ensure_ascii=False)[:1500])
        senza = {m: giri.get(m, {}).get("voci", []) for m in ("assente", "rotto", "lancia")}
        esito("in node, senza KaTeX o con una formula che KaTeX non sa disegnare, la pagina mostra il solo testo, senza "
              "errori, e una riga piccola lo dice; la voce di testo non dice niente",
              all(len(x) == 8 for x in senza.values())
              and all(not x["formula"] and not x["formula_prop"] and x["disegno"] == ""
                      for xs in senza.values() for x in xs)
              and [x["md"] for x in senza["assente"]] == [x["md"] for x in fi.get("voci", [])]
              and [bool(x["senza"]) for x in senza["assente"]] == [True, True, False, True, True, True, False, False]
              and senza["assente"][0]["senza"] == "La formula disegnata non c'è: KaTeX, che la disegna, non si è "
                                                  "caricato. Vale il testo."
              and all(x["senza"] in (None, "La formula disegnata non c'è: KaTeX non la sa disegnare. Vale il testo.")
                      for m in ("rotto", "lancia") for x in senza[m])
              and [bool(x["senza"]) for x in senza["rotto"]] == [True, True, False, True, True, True, False, False]
              and [bool(x["senza"]) for x in senza["lancia"]] == [True, True, False, True, True, True, False, False],
              json.dumps(senza, ensure_ascii=False)[-1500:])

# differenza su parole in piu' da una parte sola: due o piu' parole che una finestra porta e l'altra no, con il
# carattere della nota, non hanno una parola da accoppiare dall'altra parte. Il pezzo e' il tratto intero con la parola
# d'appoggio per lato, e la funzione non cade; un tratto di piu' parole da tutte e due le parti si stringe ancora alla
# parola che porta il carattere della nota
visti_diff = [_C.differenza({"pdf": "aa bb dd ee", "md": "aa bb XX YY dd ee", "nota": "solo nel .md: 'X'"}),
              _C.differenza({"pdf": "aa bb XX YY dd ee", "md": "aa bb dd ee", "nota": "solo nel PDF: 'X'"}),
              _C.differenza({"pdf": "uno 200 μm after due", "md": "uno 200 mm a er due",
                             "nota": "solo nel PDF: 'μ'  solo nel .md: ''"})]
esito("differenza con parole in piu' da una parte sola, che portano il carattere della nota, rende il tratto con le "
      "parole d'appoggio e non cade; con piu' parole da tutte e due le parti prende ancora la parola della nota",
      visti_diff == [("bb dd", "bb XX YY dd"), ("bb XX YY dd", "bb dd"), ("200 μm", "200 mm")], str(visti_diff))

# il testo che il .md non porta, «(non presente)»: il ritaglio e' la meta' della pagina dove sta il punto, larga quanto
# la pagina, perche' una testata o un piede si riconoscono dal posto; senza la scatola del punto, la pagina intera. E la
# frase dice quale meta' si guarda
GUIDA_MEZZA = r"""
import json, sys, types
from pathlib import Path
QUI, LAV = Path(sys.argv[1]), Path(sys.argv[2])
sys.stdout.reconfigure(encoding="utf-8")
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
TAGLI = []
class Img:
    size = (600, 800)
    def convert(self, *_): return self
    def crop(self, b):
        TAGLI.append(list(b)); return self
    def save(self, o): Path(o).write_bytes(b"png")
pagina = types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: Img()))
doc = [pagina]
sys.path.insert(0, str(QUI))
import controllo as C
raw = LAV / "_raw"
(raw / "verifica-ritagli").mkdir(parents=True)
(raw / "verifica-ritagli" / "_zone.json").write_text(json.dumps({
    "SU.png": [1, 0.1, 0.02, 0.9, 0.04], "GIU.png": [1, 0.1, 0.95, 0.9, 0.97]}), encoding="utf-8")
d = types.SimpleNamespace(raw=raw, suf="")
esiti = []
for ident in ("SU", "GIU", "SENZA"):
    come, out = C.mezza_pagina(d, doc, {"id": ident, "pagina": "1", "md": "(non presente)"})
    esiti.append([come, out.name, out.is_file(), C.frase_del_segno(come, {"pdf": "Journal 2006", "md": "x"}, str(out))])
print(json.dumps({"esiti": esiti, "tagli": TAGLI}, ensure_ascii=False))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_MEZZA, str(QUI), t], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("una voce di testo che il .md non porta ha per ritaglio la meta' della pagina dove sta il punto, larga quanto "
      "la pagina, o la pagina intera senza la scatola, e la frase dice che cosa guardare",
      isinstance(visto, dict) and [e[0] for e in visto["esiti"]] == ["sopra", "sotto", "pagina"]
      and visto["tagli"] == [[0, 0, 600, 400], [0, 400, 600, 800]] and all(e[2] for e in visto["esiti"])
      and visto["esiti"][0][1] == "SU-segno.png" and "testata" in visto["esiti"][0][3]
      and "piè di pagina" in visto["esiti"][1][3] and "pagina intera" in visto["esiti"][2][3],
      str(visto) + r.stderr.decode("utf-8", "replace")[-800:])

# il numero dell'equazione nella domanda: staccato dalla formula e fra parentesi, come sulla pagina; un numero sbagliato
# nel .md si vede, e uno giusto non si attacca alla formula. E il riconoscitore di controllo.py e' quello di verifica.py
GUIDA_NUMERO = r"""
import json, sys, types
sys.stdout.reconfigure(encoding="utf-8")
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import controllo, verifica
print(json.dumps([list(controllo.differenza({"pdf": "the energy E=mc2 (2) where m is the mass",
                                             "md": sys.argv[2], "nota": ""})),
                  controllo.md_per_il_confronto(sys.argv[3]),
                  controllo.TAG_DI_FORMULA.pattern == verifica.NUMERO_EQUAZIONE.pattern], ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NUMERO, str(QUI),
                    r"the energy $E=mc^2 \tag{3}$ where m is the mass",
                    r"$$ Q_{\text {conduct}} = \lambda A (T_{\mathrm{h}} - T_{\mathrm{s}}) / \delta \tag{2} $$"],
                   capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visti_num = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti_num = []
esito("differenza mostra il numero dell'equazione che il .md porta, staccato dalla formula e fra parentesi: un numero "
      "diverso da quello del PDF si vede nella domanda; e controllo.py riconosce il numero come verifica.py",
      visti_num == [["E=mc2 (2) where", "E=mc2 (3) where"], "Qconduct=λA(Th-Ts)/δ (2)", True],
      str(visti_num) + (r.stdout + r.stderr).decode("utf-8", "replace")[-800:])

# «È sbagliato, descrivo il problema senza riscrivere il testo»: la persona dice che cosa non va, senza il testo giusto.
# Su un punto il .md non cambia, la riga resta senza esito - il punto aperto - e la descrizione entra nel commento a
# suo nome, dopo il commento che la riga portava; sul campione e' un errore a suo nome anche con un «?»; su un carattere
# del PDF resta da guardare; leggi stampa le descrizioni del giro. Al giro dopo la voce del punto mostra la descrizione,
# nella finestra e fra gli avvisi della pagina. La finestra e la pagina hanno la scelta, la pagina la salva solo con la
# descrizione, e rispondi la rifiuta senza.
DESCRIZIONE = "la barra all'inizio della formula non c'è nel PDF?"


def doc_descritto(lavoro, commento="", risposte=None):
    """Un documento con un punto, un carattere del PDF e una voce del campione; risposte, per codice, nel file."""
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True, exist_ok=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text("# T" + A + A + "La formula |a| vale." + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P1", "pagina": "1", "md": "|a| vale", "pdf": "a vale", "nota": "", "riga": "3", "prima": "|a| vale",
         "dopo": "a vale", "esito": "", "chi": "", "quando": "", "commento": commento, "stato": "aperto"}])
    scrivi_csv(doc / "_raw" / "simboli.csv", CAMPI_SIM, [
        {"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "3"}])
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1",
                                                           "nel_md": "La formula vale."}])
    r = risposte or {}
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P1]", "",
        "(per chi vuole il dettaglio: `|a| vale` → `a vale`)", "", "**Risposta:** " + r.get("p", ""), "",
        "## B — Caratteri del PDF", "", "### B.1 — nel riquadro rosso si vede «α»? (3 volte) [s:F1 0041]", "",
        "**Risposta:** " + r.get("s", ""), "", "## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "",
        "**Risposta:** " + r.get("c", ""), ""]), encoding="utf-8")
    return doc, pdf


with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc, pdf = doc_descritto(lavoro, commento="annullato da Altra il 2026-01-01: era sbagliato")
    r0 = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "descritto", azione="rispondi")
    r1 = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "descritto", "--testo", DESCRIZIONE, azione="rispondi")
    r2 = lancia(lavoro, pdf, "--codice", "s:F1 0041", "--esito", "descritto", "--testo", "è un segno grafico",
                azione="rispondi")
    r3 = lancia(lavoro, pdf, "--codice", "c:K1", "--esito", "descritto", "--testo", "manca il valore?",
                azione="rispondi")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    md_prima = (doc / "testo.md").read_bytes()
    rc, out = lancia(lavoro, pdf, azione="leggi")
    p1 = leggi_csv(doc / "_raw" / "registro.csv")[0]
    s1 = leggi_csv(doc / "_raw" / "simboli.csv")[0]
    k1 = leggi_csv(doc / "_raw" / "campione.csv")[0]
    esito("rispondi rifiuta «descritto» senza le parole della persona, e lo scrive nel file come «descritto: …» su un "
          "punto, un carattere del PDF e il campione",
          r0[0] == 1 and "porta le parole della persona" in r0[1] and r1[0] == 0 and r2[0] == 0 and r3[0] == 0
          and "**Risposta:** descritto: " + DESCRIZIONE in scritto
          and "**Risposta:** descritto: è un segno grafico" in scritto and "**Risposta:** descritto: manca il valore?"
          in scritto, A.join([r0[1], r1[1], r2[1], r3[1], scritto]))
    esito("leggi: una descrizione lascia il punto aperto, senza esito ne' nome, con la descrizione nel commento a nome "
          "della persona prima del commento di prima, e il .md non cambia; il carattere non si conferma e resta da "
          "guardare; nel campione e' un errore a nome della persona anche con il «?»; leggi stampa le descrizioni",
          rc == 0 and (p1["esito"], p1["chi"], p1["quando"], p1["prima"], p1["dopo"]) == ("", "", "", "|a| vale", "a vale")
          and p1["commento"].startswith("problema descritto da Prova il ")
          and p1["commento"].endswith(": " + DESCRIZIONE + " · annullato da Altra il 2026-01-01: era sbagliato")
          and (doc / "testo.md").read_bytes() == md_prima
          and (s1.get("conferma"), s1.get("chi")) == ("", "")
          and (k1["esito"], k1["chi"], k1["commento"]) == ("errore", "Prova", "descritto: manca il valore?")
          and "da guardare: 2" in out and "problemi descritti dalla persona, senza il testo giusto: 3" in out
          and "  p:P1: " + DESCRIZIONE in out and "  s:F1 0041: è un segno grafico" in out
          and "  c:K1: manca il valore?" in out, out[-900:] + str(p1) + str(s1) + str(k1))
    # leggi lanciato di nuovo sullo stesso file: la descrizione non si scrive e non si conta un'altra volta
    rc, out = lancia(lavoro, pdf, azione="leggi")
    p1b = leggi_csv(doc / "_raw" / "registro.csv")[0]
    esito("leggi lanciato due volte sullo stesso file non scrive la descrizione del punto un'altra volta e non la "
          "riconta: la risposta va fra quelle da guardare",
          rc == 0 and p1b["commento"] == p1["commento"] and p1b["commento"].count("problema descritto da") == 1
          and "la descrizione e' gia' nel commento della riga" in out and "  p:P1: " not in out
          and "  c:K1: " not in out, out[-900:] + str(p1b))

# al giro dopo: il punto torna con la descrizione nella finestra e fra gli avvisi della pagina
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    gia = "problema descritto da Prova il 2026-12-08: " + DESCRIZIONE + " · annullato da Altra il 2026-01-01: x"
    doc, pdf = doc_descritto(lavoro, commento=gia)
    rc, out = lancia(lavoro, pdf, azione="domande")
    try:
        dd = json.JSONDecoder().raw_decode(out[out.index("{"):])[0]
    except ValueError:
        dd = {"voci": []}
    q = {v["codice"]: v["finestra"]["question"] for v in dd["voci"]}
    rc2, out2 = lancia(lavoro, pdf, azione="pagina")
    html = (doc / "_raw" / "pagina-controllo.html").read_text(encoding="utf-8") if rc2 == 0 else ""
    apre = '<script type="application/json" id="voci">'
    dentro = html.split(apre, 1)[1].split("</script>", 1)[0] if apre in html else "{}"
    vv = {x["codice"]: x for x in json.loads(dentro).get("voci", [])}
    esito("al giro dopo la voce del punto descritto porta la descrizione, nella finestra e fra gli avvisi della pagina; "
          "le altre voci no",
          rc == 0 and q.get("p:P1", "").endswith("Già detto: problema descritto da Prova il 2026-12-08: " + DESCRIZIONE)
          and "Già detto" not in q.get("s:F1 0041", "x") and rc2 == 0
          and vv.get("p:P1", {}).get("avvisi") == ["Già detto: problema descritto da Prova il 2026-12-08: " + DESCRIZIONE]
          and "avvisi" not in vv.get("c:K1", {"avvisi": 1}), out[-600:] + out2[-600:] + str(vv.get("p:P1")))
    opz = {v["codice"][0]: next(o["description"] for o in v["finestra"]["options"] if o["label"] == DESCRIVO)
           for v in dd["voci"]}
    esito("la finestra e la pagina dicono che cosa fa una descrizione parte per parte: il punto resta aperto, il "
          "carattere non si conferma, la voce del campione e' un errore; «resta aperto» solo sul punto",
          set(opz) == {"p", "s", "c"} and "il punto resta aperto con la tua descrizione" in opz["p"]
          and "Il carattere non si conferma" in opz["s"] and "si registra come errore a tuo nome" in opz["c"]
          and "aperto" not in opz["s"] + opz["c"]
          and all(opz[c[0]].endswith(x.get("descrivo_dice", "?")) for c, x in vv.items())
          and '<span class="hint" id="descrivo-dice"></span>' in html and "resta aperta a tuo nome" not in html,
          str(opz))
    # la pagina: la scelta c'e', la descrizione e' obbligatoria e si salva come «descritto»; il riepilogo la dice
    GIRO_DESCRIZIONE = GIRO_DELLA_PAGINA.split("(async () => {")[0] + r"""(async () => {
  await tick();
  o.etichette = [els.ok.textContent, els.no.textContent];
  o.dice = [els.descrivo.hidden, els["descrivo-dice"].textContent];
  els.descrivo.onclick(); o.campo = [els.descr.hidden, els.write.hidden];
  els["salva-descr"].onclick(); await tick(); o.vuota = [scritte.length, els["err-descr"].hidden];
  els.descrizione.value = " la barra in più "; els["salva-descr"].onclick(); await tick();
  o.scritta = scritte.length ? scritte[0][1] : null;
  els.prev.onclick(); o.rivista = [els.descr.hidden, els.descrizione.value, els.descrivo.attrs["aria-pressed"]];
  els.no.onclick(); o.dopo_no = [els.descr.hidden, els.write.hidden];
  els.next.onclick(); els.ok.onclick(); await tick(); els.ok.onclick(); await tick();
  o.riepilogo = els.sum.children[0].children.map(c => c.text || c.textContent).join("");
  console.log(JSON.stringify(o));
})();
"""
    import shutil
    giro = lavoro / "giro-descrizione.js"
    giro.write_text(GIRO_DESCRIZIONE, encoding="utf-8")
    node = shutil.which("node")
    g = subprocess.run([node, str(giro), str(doc / "_raw" / "pagina-controllo.html")], capture_output=True) \
        if node and html else None
    try:
        o = json.loads(g.stdout.decode("utf-8")) if g and g.returncode == 0 else {}
    except ValueError:
        o = {}
    modello = (QUI / "pagina_controllo.html").read_text(encoding="utf-8")
    esito("la pagina ha le tre risposte con le etichette decise, e accetta «descritto» fra le risposte gia' date",
          ">È sbagliato, riscrivo il testo</button>" in modello and ">" + DESCRIVO + "</button>" in modello
          and '["corretto", "sbagliato", "descritto", "commento"].includes(x.esito)' in modello, "")
    if not node:
        print("nota  la prova della descrizione nella pagina, in node, non gira: node non c'e'", flush=True)
    else:
        esito("in node «descrivo il problema» apre il suo campo e chiude quello del testo; vuota non si salva e lo dice; "
              "con le parole si salva come «descritto», e rivista la voce le mostra; il riepilogo dice «problema "
              "descritto»",
              o.get("etichette") == ["È corretto", "È sbagliato, riscrivo il testo"]
              and o.get("campo") == [False, True] and o.get("vuota") == [0, False]
              and o.get("dice") == [False, vv["p:P1"]["descrivo_dice"]]
              and {k: (o.get("scritta") or {}).get(k) for k in ("codice", "esito", "testo")}
              == {"codice": "p:P1", "esito": "descritto", "testo": "la barra in più"}
              and o.get("rivista") == [False, "la barra in più", "true"] and o.get("dopo_no") == [True, False]
              and o.get("riepilogo", "").startswith("problema descritto")
              and "→ il problema: «la barra in più»" in o.get("riepilogo", ""),
              str(o) + ((g.stdout + g.stderr).decode("utf-8", "replace")[-900:] if g else ""))

# rispondi-pagina porta una «descritto» della pagina nel file, e la rifiuta senza parole
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc, pdf = doc_descritto(lavoro)
    rj = lavoro / "risposte.json"
    rj.write_text(json.dumps([{"codice": "p:P1", "esito": "descritto", "testo": DESCRIZIONE, "nota": ""},
                              {"codice": "s:F1 0041", "esito": "descritto", "testo": " ", "nota": ""}]),
                  encoding="utf-8")
    rc, out = lancia(lavoro, pdf, "--file", str(rj), azione="rispondi-pagina")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("rispondi-pagina scrive nel file la descrizione della pagina, e rifiuta una «descritto» senza parole",
          rc == 1 and "registrate: 1 (p:P1)" in out and "s:F1 0041: «descritto» senza il testo" in out
          and "**Risposta:** descritto: " + DESCRIZIONE in scritto, out[-900:])

# il separatore dei commenti dentro una descrizione non la taglia: diventa «; », e un «·» senza spazi resta
GUIDA_SEPARATORE = r"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, sys.argv[1])
import persona
c = persona.commento_descritto(" Ada  B ", "2026-12-08", "il punto · è in più e A·B no") + " · annullato da X"
print(json.dumps([c, persona.descrizioni_del_commento(c)], ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEPARATORE, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    sep = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    sep = []
esito("una descrizione con il separatore dei commenti resta intera: « · » diventa «; », il «·» senza spazi resta",
      sep == ["problema descritto da Ada B il 2026-12-08: il punto; è in più e A·B no · annullato da X",
              ["problema descritto da Ada B il 2026-12-08: il punto; è in più e A·B no"]],
      str(sep) + (r.stdout + r.stderr).decode("utf-8", "replace")[-600:])

# la pagina mostra una formula a parole, con le frazioni scritte come frazioni: la voce del campione del caso vero
GUIDA_FRAZIONE = r"""
import json, sys, types
sys.stdout.reconfigure(encoding="utf-8")
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import controllo
print(json.dumps(controllo.frase_mostrata({"tipo": "frase", "nel_md": sys.argv[2]}), ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FRAZIONE, str(QUI),
                    r"$a_1 = a_3 = 0, a_2 = \frac{3}{2}$ and $a_{4}=-\frac{1}{2}$"],
                   capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    mostrata = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    mostrata = ""
esito("la voce del campione mostra le frazioni come frazioni, «a[pedice 2] = 3/2 and a[pedice 4]=-1/2»",
      mostrata == "a[pedice 1] = a[pedice 3] = 0, a[pedice 2] = 3/2 and a[pedice 4]=-1/2",
      str(mostrata) + (r.stdout + r.stderr).decode("utf-8", "replace")[-800:])

# leggi-campione-libro: una descrizione scritta a mano nel file del campione del libro e' un errore, anche con un «?»,
# e si stampa fra i problemi descritti, come in leggi
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    libro = lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    scrivi_csv(libro / "_raw" / "campione-01-uno.csv", CAMPI_CAM,
               [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "x"}])
    (lavoro / "controllo-libro-campione.md").write_text(A.join([
        "# Controllo", "", "## Sezione 01-uno", "", "### 1. frase [c:01-uno:K1]", "", "**Risposta:** descritto: manca un segno?",
        ""]), encoding="utf-8")
    rc, out = lancia(lavoro, libro, azione="leggi-campione-libro")
    k1 = (leggi_csv(libro / "_raw" / "campione-01-uno.csv") or [{}])[0]
    esito("leggi-campione-libro: una descrizione e' un errore a nome della persona anche con un «?», contata fra gli "
          "errori e non fra le aperte, e stampata fra i problemi descritti",
          rc == 0 and k1.get("esito") == "errore" and "errori: 1; aperte: 0" in out
          and "problemi descritti dalla persona, senza il testo giusto: 1" in out and "manca un segno?" in out,
          out[-900:] + str(k1))

# Il controllo in chat: la persona non legge il LaTeX, e vede solo righe che il programma scrive
# sugli stessi byte che entreranno nel .md. Il tratto della riga tiene le formule intere e segna il punto; per la chat
# va in righe di circa 75 caratteri, a capo solo dove c'e' uno spazio; leggi scrive la correzione di un pezzo che
# mescola testo e formule solo se il testo nuovo e' gia' nella forma del .md; anteprima dice che cosa entrera'
sys.path.insert(0, str(QUI))
import controllo as _CC  # noqa: E402
RIGA_MISTA = (r"The simple model gives the inner fluid layer thicknesses $\delta_t$, $\delta_c$, the surface shear factor "
              r"$C_f$, and the exchange coefficients $h,$ and $h_m)$ Although the model has been put to work "
              r"in many settings, its reach is still narrow here.")
PEZZO_MISTO = r"h,$ and $h_m)$ Although the"
t1 = _CC.tratto_leggibile(RIGA_MISTA, PEZZO_MISTO, "punteggiatura")
formule1 = [p["formula"] for p in (t1 or {}).get("pezzi", []) if "formula" in p]
segnati1 = [p.get("formula", p.get("testo")) for p in (t1 or {}).get("pezzi", []) if p["segno"]]
t_blocco = _CC.tratto_leggibile(r"$$ \frac{\delta}{x} = \frac{4.64}{\sqrt{Re_x}} \tag{G.3} $$", r"{4.64}", "formula")
t_riga = _CC.tratto_leggibile(r"the number $Pr = \nu/\alpha \tag{4}$ is", r"\nu", "formula in linea")
esito("il tratto della riga tiene ogni formula intera e segna i pezzi che il punto tocca; dentro una formula colora "
      "i soli caratteri del punto dove si avvolgono da soli, e il numero dell'equazione resta nel blocco e diventa "
      "testo in una formula in riga; senza formule vicine, o con il pezzo due volte nella riga, non c'e' tratto",
      t1 is not None and formule1[-4:] == [r"\delta_c", "C_f", "h,", "h_m)"] and segnati1[0] == "h,"
      and "h_m)" in segnati1 and t1["prima"] and not t1["dopo"]
      and t_blocco and t_blocco["pezzi"][0]["blocco"] and r"\tag{G.3}" in t_blocco["pezzi"][0]["formula"]
      and "segnata" in t_blocco["pezzi"][0] and r"\textcolor" in t_blocco["pezzi"][0]["segnata"]
      and t_riga and t_riga["pezzi"][1]["formula"] == r"Pr = \nu/\alpha"
      and t_riga["pezzi"][1]["segnata"] == r"Pr = \textcolor{#c8102e}{\nu}/\alpha"
      and t_riga["pezzi"][2]["testo"].startswith(" (4)")
      and _CC.tratto_leggibile("solo testo qui", "testo") is None
      and _CC.tratto_leggibile("$a$ e $a$", "a") is None,
      f"{t1} {t_blocco} {t_riga}")
esito("un comando o un gruppo tagliato a meta' non si colora: si segna la formula intera; dopo un «_» il colore va "
      "in un gruppo suo",
      _CC._segno_nel_latex(r"\frac{4.64}{\sqrt{x}}", 7, 15) is None
      and _CC._segno_nel_latex(r"\delta_t", 1, 3) is None
      and _CC._segno_nel_latex(r"\tau_w", 5, 6) == r"\tau_{\textcolor{#c8102e}{w}}", "")
righe1 = _CC.da_disegnare(t1)
lunga = (r"The wall shear stress at the plate follows from the momentum integral, and for a flat plate the result is "
         r"$h_m)$. Then the thermal layer grows more slowly than the velocity layer when the Prandtl number is large.")
k_p = lunga.index(".", lunga.index("h_m)"))
righe2 = _CC.da_disegnare(_CC.tratto_leggibile(lunga, "is $h_m)$. Then", anche_senza_formule=True, segno=(k_p, k_p + 1)))
esito("per la chat il tratto e' una formula sola per riga, con il testo dentro «\\text{…}» e i suoi caratteri speciali "
      "protetti, in righe di circa 75 caratteri, a capo solo dove c'e' uno spazio: il punto attaccato alla formula "
      "resta con lei",
      len(righe1) >= 2 and righe1[0].startswith(r"\text{… }") and all("$" not in r for r in righe1)
      and any(r"\textcolor{#c8102e}{h_m)}" in r or r"{\textcolor{#c8102e}{h_m)}}" in r for r in righe1)
      and _CC._in_text("a_b {c} 5% & $") == r"\text{a\_b \{c\} 5\% \& \$}"
      and any(r.rstrip().endswith(r"{h_m)}\textcolor{#c8102e}{\textbf{.}}") or
              r"{h_m)}\textcolor{#c8102e}{\textbf{.}}" in r for r in righe2)
      and not any(r.startswith(r"\textcolor{#c8102e}{\textbf{.}}") for r in righe2),
      f"{righe1} {righe2}")
esito("cio' che cambia fra due testi va dal primo carattere diverso all'ultimo; un carattere aggiunto si segna con "
      "quello prima",
      _CC.cio_che_cambia("hm) Although", "hm). Although") == ((2, 3), (3, 4))
      and _CC.cio_che_cambia(r"\frac{4.64}{x}", r"\frac{5.0}{x}") == ((6, 10), (6, 9)), "")
esito("leggi scrive un pezzo misto di testo e formule solo se il testo nuovo porta gli stessi «$» nello stesso ordine, "
      "nessun apice o pedice a parole, e la riga chiude ogni formula",
      _CC.misto_che_si_scrive(PEZZO_MISTO, r"h,$ and $h_m)$. Although the", RIGA_MISTA)
      and not _CC.misto_che_si_scrive(PEZZO_MISTO, r"h, and h[pedice m]). Although the", RIGA_MISTA)
      and not _CC.misto_che_si_scrive(PEZZO_MISTO, r"h,$ and h_m). Although the", RIGA_MISTA)
      and not _CC.misto_che_si_scrive(PEZZO_MISTO, r"h,$ and $h[pedice m])$. Although the", RIGA_MISTA)
      and not _CC.misto_che_si_scrive("solo testo", "solo testo.", "un solo testo qui"), "")

# dall'inizio alla fine, su un documento con una riga mista: anteprima dice che cosa entrera' e scrive le righe da
# disegnare con il solo punto in rosso; rispondi registra e leggi scrive la correzione nel registro a nome della persona
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text("# T" + A + A + RIGA_MISTA + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P1", "pagina": "1", "md": PEZZO_MISTO, "pdf": "hm). Although the", "nota": "punteggiatura solo nel PDF: '.'",
         "riga": "3", "tipo": "punteggiatura", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "",
         "commento": "", "stato": "aperto"}])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — punteggiatura, pagina 1 [p:P1]", "",
        "**Risposta:** ", ""]), encoding="utf-8")
    giusto = r"h,$ and $h_m)$. Although the"
    rc_a, out_a = lancia(lavoro, pdf, "--codice", "p:P1", "--testo", giusto, azione="anteprima")
    rc_b, out_b = lancia(lavoro, pdf, "--codice", "p:P1", "--testo", "h, and h[pedice m]). Although the",
                         azione="anteprima")
    try:
        a1 = json.loads(out_a[out_a.index("{"):])
        b1 = json.loads(out_b[out_b.index("{"):])
    except ValueError:
        a1, b1 = {}, {}
    esito("anteprima: con il testo nella forma del .md la correzione entra, e le righe da disegnare segnano in rosso il "
          "solo punto; con il testo a parole non entra, dice perche' e non da' il comando per registrarla",
          rc_a == 0 and a1.get("entra") is True and a1.get("si_vede") is True and a1.get("prima") == PEZZO_MISTO
          and a1.get("dopo") == giusto
          and any(r"\textcolor{#c8102e}{\textbf{.}}" in r for r in a1.get("dopo_da_disegnare", []))
          and a1.get("risposta", [])[-2:] == ["--anteprima", a1.get("impronta")] and a1.get("impronta")
          and rc_b == 0 and b1.get("entra") is False and "«$»" in b1.get("perche", "") and b1.get("risposta") is None,
          out_a[-700:] + out_b[-400:])
    # l'anteprima lascia la sua impronta, e rispondi --anteprima registra il testo da li', senza riscriverlo: un'impronta
    # che non c'e', o di un'altra voce, non registra niente
    (lavoro / "testo.txt").write_text(giusto, encoding="utf-8")
    rc_f, out_f = lancia(lavoro, pdf, "--codice", "p:P1", "--file", str(lavoro / "testo.txt"), azione="anteprima")
    try:
        f1 = json.loads(out_f[out_f.index("{"):])
    except ValueError:
        f1 = {}
    falsa = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", "--anteprima", "000000000000",
                   "--sostituisci", azione="rispondi")
    esito("anteprima legge il testo nuovo da un file, con le barre rovesciate intatte, e scrive il messaggio per la chat "
          "con le righe disegnate, che in fondo chiede se con la correzione il .md e' fedele al ritaglio; un'impronta "
          "che nessuna anteprima ha scritto non registra niente",
          rc_f == 0 and f1.get("testo") == giusto and f1.get("impronta") == a1.get("impronta")
          and "Correzione proposta:" in f1.get("messaggio", "") and "$$" in f1.get("messaggio", "")
          and f1.get("messaggio", "").endswith(A + "Con la correzione il .md è fedele a ciò che vedi nel ritaglio? "
                                               "Rispondi «sì» per registrarla, oppure dimmi a parole che cosa non va.")
          and falsa[0] != 0 and "nessuna anteprima con l'impronta 000000000000" in falsa[1],
          out_f[-600:] + falsa[1])
    r_ = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", "--anteprima", a1.get("impronta") or "-",
                azione="rispondi")
    rc, out = lancia(lavoro, pdf, azione="leggi")
    p1 = leggi_csv(doc / "_raw" / "registro.csv")[0]
    esito("rispondi e leggi: il «sì» della persona all'anteprima di un pezzo misto entra nel registro come correzione a "
          "suo nome, con il prima e il dopo dell'anteprima",
          r_[0] == 0 and rc == 0 and "da guardare: 0" in out
          and (p1["esito"], p1["chi"], p1["prima"], p1["dopo"]) == ("correggi", "Prova", PEZZO_MISTO, giusto),
          out[-600:] + str(p1))

# il numero di riga che il controllo mostra e' quello del .md com'e' sul disco: il registro porta la riga dove comincia
# il blocco nel .md che la verifica ha letto, e il punto puo' stare piu' sotto nel blocco - la formula fra due «$$» -, o
# il .md essere cambiato dopo la verifica, e allora la riga del registro e quella del file non coincidono. Una
# finestra corta, che puo' stare in piu' righe, lascia la riga del registro
with tempfile.TemporaryDirectory() as t:
    cart = Path(t) / "doc"
    cart.mkdir()
    (cart / "testo.md").write_text(A.join(["# T", "", "Uno due tre", "", "$$", r"q = h \Delta T", "$$", "",
                                           "Cold, dry1.62 In the table", "", "Uno due"]) + A, encoding="utf-8")
    _d = _CC.Doc(cart / "doc.pdf", None)
    _righe = [_CC.riga_del_md(_d, r) for r in (
        {"riga": "3", "md": "due tre"},                       # la riga giusta resta
        {"riga": "5", "md": r"q = h \Delta T"},              # la formula sta sotto il «$$»
        {"riga": "3", "md": "Cold, dry1.62 In the"},         # il registro conta un altro .md
        {"riga": "11", "md": "due"},                          # corta, e in piu' righe: la riga del registro
        {"riga": "9", "md": "una finestra che nel .md non c'è"})]
esito("la riga del .md mostrata e' quella del file com'e': la formula sotto il «$$», la riga che porta la finestra del "
      "registro anche quando il registro conta un altro .md; una finestra corta o che non c'e' lascia la riga del "
      "registro",
      [x[0] if x else None for x in _righe] == [3, 6, 9, 11, 9] and _righe[2][1].startswith("Cold, dry1.62"),
      str(_righe))

# il messaggio della chat lo scrive il programma: le voci facili con lo stesso errore in gruppo, fino a cinque, e ogni
# altra voce da sola; la risposta della persona la legge il programma, che registra i «sì» - a un gruppo, solo il «sì»
# a tutte le voci - e rimanda alla sessione il resto, con le parole com'erano; ogni messaggio resta nella traccia, per
# il controllo di domani
_RL = _CC.leggi_risposta


def riscrivi_il_messaggio(doc, impronta):
    """Mette di nuovo in coda alla traccia il messaggio con questa impronta, come fa messaggio quando lo riscrive
    uguale: a un messaggio si risponde una volta sola, e una prova che gli da' due risposte lo fa scrivere due volte."""
    f = doc / "_raw" / "messaggi.jsonl"
    righe = f.read_text(encoding="utf-8").splitlines()
    ultima = next(x for x in reversed(righe) if json.loads(x).get("impronta") == impronta)
    f.write_text(A.join(righe + [ultima]) + A, encoding="utf-8")


# la riga in fondo al messaggio di un gruppo: dice prima della risposta che cosa fa «sì a tutte» e che cosa succede
# alle voci che la persona dice sbagliate e alle altre
_RIGA_GRUPPO = ("Rispondi «sì a tutte», che le chiude tutte, oppure dimmi quali non vanno, con il loro numero, e che cosa "
                "non va: quelle le correggo e te le rimostro una per una, e le altre te le richiedo.")


esito("la risposta della persona, voce per voce: «sì» e «sì a tutte» valgono per ogni voce, «salta» per nessuna; con i "
      "numeri in testa ai pezzi ogni pezzo vale per la sua voce, e «2:ok» e' un sì anche dopo un pezzo che porta "
      "parole, come «1:Nel .MD manca il punto dopo \")\", prima di Althought / 2:ok»; una voce che la "
      "risposta non nomina chiede conferma; il resto lo traduce la sessione",
      _RL("sì a tutte", 3) == {1: ("si'", ""), 2: ("si'", ""), 3: ("si'", "")}
      and _RL("Si.", 1) == {1: ("si'", "")} and _RL("salta", 2) == {1: ("salta", ""), 2: ("salta", "")}
      and _RL('1:Nel .MD manca il punto dopo ")", prima di Althought / 2:ok', 2)
      == {1: ("parole", 'Nel .MD manca il punto dopo ")", prima di Althought'), 2: ("si'", "")}
      and _RL("1) salta 3: manca la virgola dopo lo 0", 3)
      == {1: ("salta", ""), 2: ("conferma", ""), 3: ("parole", "manca la virgola dopo lo 0")}
      and _RL("la 2 no, manca la virgola", 3) == {1: ("conferma", ""), 2: ("parole", "la 2 no, manca la virgola"),
                                                    3: ("conferma", "")}
      and _RL("manca il punto", 1) == {1: ("parole", "manca il punto")}
      and _RL("manca la virgola dopo lo 0 finale.", 1) == {1: ("parole", "manca la virgola dopo lo 0 finale.")},
      str(_RL('1:Nel .MD manca il punto dopo ")", prima di Althought / 2:ok', 2)))
# dove non si sa con certezza a quale voce va un esito, nessun «sì» si registra da solo: chiede conferma. A quattro
# voci, in «1 e 2:si 3 e 4: credo che il problema sia che si tratta di didascalie» un «sì» letto per la 3 sarebbe il
# contrario di cio' che la persona dice
_DID = "credo che il problema sia che si tratta di didascalie"
_ambigue = [_RL("1 e 2:si 3 e 4: " + _DID, 4), _RL("1 e 2:si" + A + "3 e 4: " + _DID + ". Posso vedere il MD?", 4),
            _RL("2:si 3 e 4: " + _DID, 4), _RL("1: sì, come la 3", 3), _RL("x 1: sì 2: no", 2),
            _RL("1: sì 1: no", 2), _RL("la 2 va bene, la 3 no", 4)]
esito("una risposta che da' numeri a piu' esiti, o dove non si sa a quale voce va un esito, non da' nessun «sì»: "
      "ogni «sì», detto o sottinteso, chiede conferma; le parole vanno alla loro voce; un numero con la virgola non "
      "e' il numero di una voce",
      all("si'" not in [e[0] for e in x.values()] for x in _ambigue)
      and _ambigue[0] == {1: ("conferma", ""), 2: ("conferma", ""), 3: ("parole", _DID), 4: ("parole", _DID)}
      and _ambigue[1][3] == ("parole", _DID + ". Posso vedere il MD?") and _ambigue[1][1] == ("conferma", "")
      and _ambigue[2][3] == ("parole", _DID) and _ambigue[2][1] == ("conferma", "")
      and _ambigue[6] == {1: ("conferma", ""), 2: ("parole", "la 2 va bene, la 3 no"),
                          3: ("parole", "la 2 va bene, la 3 no"), 4: ("conferma", "")}
      and _RL("1: ok 2: manca 1.62 qui", 2) == {1: ("si'", ""), 2: ("parole", "manca 1.62 qui")},
      str(_ambigue))
# una frase che parla anche delle voci che non nomina, a parole o con un ordinale, dice di loro qualcosa che la lettura
# non sa: le voci non nominate chiedono conferma, come in ogni altra risposta; quelle nominate tengono il loro esito
_altre = {t: _RL(t, 3) for t in ("le altre no, la 2 sì", "tutte sbagliate tranne la 2", "sbagliate tutte salvo la 2",
                                 "il resto va bene, la 2 no", "manca la virgola nella 2", "2: no, tutte le altre sbagliate")}
esito("una frase che parla delle voci che non nomina non da' «sì» a quelle voci: chiedono conferma; «2 no» da' le "
      "parole alla 2 e «1: ok» il «sì» detto alla 1",
      all(x[1] == ("conferma", "") and x[3] == ("conferma", "") and x[2][0] == "parole" for x in _altre.values())
      and _RL("2 no", 3) == {1: ("conferma", ""), 2: ("parole", "2 no"), 3: ("conferma", "")}
      and _RL("1: ok 2: manca la virgola", 3) == {1: ("si'", ""), 2: ("parole", "manca la virgola"),
                                                  3: ("conferma", "")},
      str(_altre))
# una voce che la risposta non nomina non prende mai «sì» per difetto, anche nella forma piu' pulita: la frase puo'
# parlarne senza il suo numero, e la lettura non lo sa. La persona la conferma con un «sì» solo
_mai = {t: _RL(t, 3) for t in ("2 no, come quella sopra", "2: no come la precedente", "la 2 no, manca la virgola")}
esito("una voce che la risposta non nomina va sempre a «conferma», in ogni forma: «2 no, come quella sopra», «2: no "
      "come la precedente», «la 2 no, manca la virgola»",
      all(x[1] == ("conferma", "") and x[3] == ("conferma", "") and x[2][0] == "parole" for x in _mai.values()),
      str(_mai))
# una voce nominata con il suo ordinale, o con un altro numero, e' una voce di cui la frase dice qualcosa: il suo «sì»
# sottinteso si chiede
_ordinali = [_RL("la 2 no, è sbagliata come la prima", 3), _RL("1: ok 2: no, come la terza", 3),
             _RL("2 no, like the first one", 3), _RL("la 2 no, come la 3", 3)]
esito("una frase che nomina un'altra voce con il suo ordinale o con il suo numero non da' «sì» alle voci che non "
      "nomina in testa: chiedono conferma; un «ok» detto in testa a un pezzo resta un «sì»",
      _ordinali[0][1] == ("conferma", "") and _ordinali[0][3] == ("conferma", "")
      and _ordinali[1] == {1: ("si'", ""), 2: ("parole", "no, come la terza"), 3: ("conferma", "")}
      and _ordinali[2][1] == ("conferma", "") and _ordinali[2][3] == ("conferma", "")
      and "si'" not in [e[0] for e in _ordinali[3].values()],
      str(_ordinali))
# una voce nominata fuori dalla testa del suo pezzo - dentro le parole di un altro pezzo, prima del primo numero, o in
# testa a un secondo pezzo - non va a «conferma», che la persona chiude con un «sì»: ha le parole intere
_T_NOM = ("1 e 2: ok, la 3 no", "1: ok / 2: ok / 3: ok, ma anche la 1 va vista", "la 3 no. 1: ok / 2: ok",
          "1: no / 1: ok", "1: mancano 2 lettere / 2: ok")
_nom = [_RL(t, 3) for t in _T_NOM]
esito("una voce nominata dentro le parole di un pezzo, prima del primo numero o in testa a due pezzi ha le parole "
      "intere della risposta, e non chiede una conferma che varrebbe «sì»; le altre voci tengono il loro esito",
      _nom[0] == {1: ("parole", "ok, la 3 no"), 2: ("parole", "ok, la 3 no"), 3: ("parole", _T_NOM[0])}
      and _nom[1] == {1: ("parole", _T_NOM[1]), 2: ("conferma", ""), 3: ("parole", "ok, ma anche la 1 va vista")}
      # con parole prima del primo numero la risposta non si legge a pezzi: ogni voce che nomina ha le parole intere
      and _nom[2] == {1: ("parole", _T_NOM[2]), 2: ("parole", _T_NOM[2]), 3: ("parole", _T_NOM[2])}
      and _nom[3] == {1: ("parole", _T_NOM[3]), 2: ("conferma", ""), 3: ("conferma", "")}
      and _nom[4] == {1: ("parole", "mancano 2 lettere"), 2: ("parole", _T_NOM[4]), 3: ("conferma", "")}
      and _RL("1: ok, 5 no", 3) == {1: ("parole", "ok, 5 no"), 2: ("conferma", ""), 3: ("conferma", "")},
      str(_nom))
# il lancio di go.py avanti che controllo.py stampa porta la porta e la consegna che l'ultimo lancio della coda ha
# tenuto per la cartella dei documenti: senza, il comando di un giro di prova consegnerebbe nella cartella dei luoghi
with tempfile.TemporaryDirectory() as _t:
    _lav = Path(_t).resolve() / "lavoro"
    (_lav / "_controllo").mkdir(parents=True)
    _dc = types.SimpleNamespace(dir=_lav / "doc")
    _senza = _CC.comando_della_coda(_dc)
    _f_l = _lav / "_controllo" / "go-lancio.json"
    _f_l.write_text(json.dumps({"lavoro": str(_lav), "ingresso": str(_lav.parent / "_IN"),
                                "uscita": str(_lav.parent / "_OUT")}), encoding="utf-8")
    _con, _con_solo = _CC.comando_della_coda(_dc), _CC.comando_della_coda(_dc, solo=True)
    _f_l.write_text(json.dumps({"lavoro": str(_lav.parent / "originale"), "uscita": str(_lav.parent / "_OUT")}),
                    encoding="utf-8")
    _di_un_altro = _CC.comando_della_coda(_dc)
    _f_l.write_text("[1, 2", encoding="utf-8")
    _rotto = _CC.comando_della_coda(_dc)
    _coda_attesa = (f'"{sys.executable}" -I -B "{QUI / "go.py"}" --lavoro "{_lav}" --ingresso "{_lav.parent / "_IN"}" '
                    f'--uscita "{_lav.parent / "_OUT"}" avanti')
    _coda_nuda = f'"{sys.executable}" -I -B "{QUI / "go.py"}" --lavoro "{_lav}" avanti'
esito("il lancio di go.py avanti che controllo.py stampa riporta la porta e la consegna tenute dall'ultimo lancio della "
      "coda in _controllo/go-lancio.json, anche con --solo; senza il file, con il file di un'altra cartella o con un "
      "file rotto porta la sola cartella dei documenti",
      _con == _coda_attesa and _con_solo == _coda_attesa + " --solo doc"
      and _senza == _coda_nuda and _di_un_altro == _coda_nuda and _rotto == _coda_nuda,
      f"{_con}\n{_con_solo}\n{_senza}\n{_di_un_altro}\n{_rotto}")
# un numero seguito dal punto che chiude la frase non e' la testa di un pezzo, e le parole non chiuse prima di una
# testa possono parlare della sua voce: la voce ha le parole intere, e non l'«ok» che le segue
_T_PEZ = ("manca la virgola nella 2. ok il resto", "1: manca la virgola 2: ok",
          "1: ok, manca la virgola nella 2: ok il resto", "1: manca la virgola / 2: ok", "1: manca la virgola; 2: ok",
          "1: manca la virgola" + A + "2: ok", "1: ok 2: ok 3: no")
_pez = [_RL(t, 3) for t in _T_PEZ]
esito("un «ok» dopo parole non chiuse non va alla voce il cui numero le segue: con parole prima del primo numero, o "
      "con un pezzo che non e' un «sì» netto e non finisce con una barra, un punto e virgola o un a capo, la voce "
      "nominata ha le parole intere; dopo un segno che chiude, o dopo un «ok» netto, il pezzo vale per la sua voce",
      _pez[0] == {1: ("conferma", ""), 2: ("parole", _T_PEZ[0]), 3: ("conferma", "")}
      and _pez[1] == {1: ("parole", "manca la virgola"), 2: ("parole", _T_PEZ[1]), 3: ("conferma", "")}
      and _pez[2] == {1: ("parole", "ok, manca la virgola nella"), 2: ("parole", _T_PEZ[2]), 3: ("conferma", "")}
      and all(x == {1: ("parole", "manca la virgola"), 2: ("si'", ""), 3: ("conferma", "")} for x in _pez[3:6])
      and _pez[6] == {1: ("si'", ""), 2: ("si'", ""), 3: ("parole", "no")},
      str(_pez))
# una correzione libera dentro una formula a parte scritta su righe sue si disegna come formula, con il tratto che
# cambia segnato, e non come LaTeX grezzo in un testo; e non toglie un segno di pagina ne' porta HTML nel .md
with tempfile.TemporaryDirectory() as _t:
    _dl = Path(_t) / "doc"
    (_dl / "_raw").mkdir(parents=True)
    (_dl / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (_dl / "testo.md").write_text(A.join(["# T", "", "<!-- p. 2 -->", "", "$$", r"q = h \Delta T", "$$", "",
                                          "Riga sei. cinque <https://x.y/a>", ""]), encoding="utf-8")
    _doc_l = _CC.Doc(_dl / "doc.pdf", None)
    _al = {k: _CC.anteprima_libera(_doc_l, pr, do, "Prova") for k, (pr, do) in {
        "formula": (r"\Delta T", r"\Delta t"), "segno di pagina": ("<!-- p. 2 -->", ""),
        "a capo": ("sei.", "sei.<br>"), "etichetta": ("cinque", "<span>cinque</span>"),
        "commento": ("sei.", "sei. <!-- nota -->"), "testo": ("sei.", "sette."),
        "collegamento automatico": ("cinque <https://x.y/a>", "sei <https://x.y/a>")}.items()}
esito("una correzione libera dentro una formula a parte scritta fra due righe «$$» si disegna come formula, con il "
      "solo carattere che cambia in rosso, e non come testo con il LaTeX grezzo",
      _al["formula"].get("prima_da_disegnare") == [r"q = h \Delta {\textcolor{#c8102e}{T}}"]
      and _al["formula"].get("dopo_da_disegnare") == [r"q = h \Delta {\textcolor{#c8102e}{t}}"]
      and bool(_al["formula"].get("impronta")) and "textbackslash" not in str(_al["formula"]), str(_al["formula"]))
esito("una correzione libera che toglie un segno di pagina, o che porta nel dopo un'etichetta o un commento di HTML, "
      "si rifiuta senza impronta; una correzione di testo, anche accanto a un collegamento automatico, passa",
      "segno di pagina" in _al["segno di pagina"].get("errore", "") and "impronta" not in _al["segno di pagina"]
      and all("marcatore HTML" in _al[k].get("errore", "") and "impronta" not in _al[k]
              for k in ("a capo", "etichetta", "commento"))
      and bool(_al["testo"].get("impronta")) and bool(_al["collegamento automatico"].get("impronta")),
      str({k: v.get("errore") for k, v in _al.items()}))
# un segno di pagina sta tutto nel prima o tutto fuori: un pezzo di segno cambiato aprirebbe un commento che nasconde
# il testo, o cambierebbe il numero della pagina. Il segno preso intero e lasciato uguale nel dopo passa. E il dopo non
# porta un marcatore HTML che il prima non porta gia', anche quando il prima ne porta uno che il .md ha davvero
with tempfile.TemporaryDirectory() as _t:
    _dl = Path(_t) / "doc"
    (_dl / "_raw").mkdir(parents=True)
    (_dl / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (_dl / "testo.md").write_text(A.join(["# T", "", "Fine della pagina uno.", "<!-- p. 2 -->", "Pagina due.",
                                          "<!-- p. 3 -->", "Pagina tre.", "", "Vale m<sup>2</sup> qui.", ""]),
                                  encoding="utf-8")
    _doc_l = _CC.Doc(_dl / "doc.pdf", None)
    _as = {k: _CC.anteprima_libera(_doc_l, pr, do, "Prova") for k, (pr, do) in {
        "coda del segno": (" 3 -->", ""), "numero e coda": ("p. 2 -->", "p. 7 -->"), "testa del segno": ("<!-- p. 3", "<!-- p. 9"),
        "testa con un marcatore": ("<!-- p. 3", "<!-- p. 3<b>"),
        "segno intero": ("<!-- p. 3 -->" + A + "Pagina tre.", "<!-- p. 3 -->" + A + "Pagina 3."),
        "marcatore uguale": ("m<sup>2</sup>", "m<sup>3</sup>"),
        "marcatore in piu'": ("m<sup>2</sup>", "m<sup>2</sup><br>"),
        "marcatore diverso": ("m<sup>2</sup>", "m<sub>2</sub>")}.items()}
esito("una correzione libera il cui prima prende un pezzo di un segno di pagina - la coda, il numero con la coda, la "
      "testa - si rifiuta senza impronta, anche quando il dopo aggiunge un marcatore; il segno preso intero e lasciato "
      "uguale nel dopo passa",
      all("il prima prende un pezzo di un segno di pagina" in _as[k].get("errore", "") and "impronta" not in _as[k]
          for k in ("coda del segno", "numero e coda", "testa del segno", "testa con un marcatore"))
      and bool(_as["segno intero"].get("impronta")) and not _as["segno intero"].get("errore"),
      str({k: v.get("errore") for k, v in _as.items()}))
esito("il dopo di una correzione libera non porta un marcatore HTML che il prima non porta gia': su un prima con un "
      "marcatore che il .md ha, un dopo con gli stessi marcatori passa, uno che ne aggiunge un altro o li cambia si "
      "rifiuta senza impronta",
      bool(_as["marcatore uguale"].get("impronta"))
      and all("il dopo porta un marcatore HTML" in _as[k].get("errore", "") and "impronta" not in _as[k]
              for k in ("marcatore in piu'", "marcatore diverso")),
      str({k: v.get("errore") for k, v in _as.items()}))
# un pezzo di marcatore nel dopo si completa con cio' che gli sta accanto nel .md: i marcatori si contano sulla riga
# che esce dalla correzione, e non sul solo dopo. «Uno » -> «Uno <!-» davanti a «- due» aprirebbe un commento che
# nasconde il testo; «c d» -> «c> d» dopo «<b » chiuderebbe un'etichetta. Una correzione che non tocca i segni passa
with tempfile.TemporaryDirectory() as _t:
    _dl = Path(_t) / "doc"
    (_dl / "_raw").mkdir(parents=True)
    (_dl / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (_dl / "testo.md").write_text(A.join(["# T", "", "Uno - due tre.", "", "Vale a <b c d qui.", "",
                                          "Vale e <i f", "g qui.", "", "Vale h k", "m> qui.", "",
                                          "Costa 5\\$ e poi 6\\$ qui.", "", "Vale $a<b$ e $c$ qui.", "",
                                          "Riga una.", "Riga due.", ""]),
                                  encoding="utf-8")
    _doc_l = _CC.Doc(_dl / "doc.pdf", None)
    _ar = {k: _CC.anteprima_libera(_doc_l, pr, do, "Prova") for k, (pr, do) in {
        "commento aperto": ("Uno ", "Uno <!-"), "etichetta chiusa": ("c d", "c> d"),
        "etichetta chiusa sulla riga dopo": ("g qui", "g> qui"),
        "etichetta aperta sulla riga prima": ("Vale h", "Vale <b h"),
        "etichetta fra due dollari scritti": ("e poi", "e <b>poi"),
        "testo e basta": ("due tre", "due e tre"),
        "testo accanto a una formula": ("e $c$", "ed $c$"),
        "blocco spezzato": ("Riga una.", "Riga una." + A)}.items()}
esito("un dopo con un pezzo di marcatore che il blocco completa - un commento aperto, un'etichetta chiusa sulla stessa "
      "riga o su quella dopo, aperta su quella prima - o con un'etichetta fra due «\\$», che non sono formule, si "
      "rifiuta senza impronta: i marcatori si contano sul blocco che esce dalla correzione, fuori dalle formule vere; "
      "un dopo che spezza il blocco si rifiuta; un dopo di solo testo passa, anche accanto a una formula con un «<»",
      all("il dopo porta un marcatore HTML" in _ar[k].get("errore", "") and "impronta" not in _ar[k]
          for k in ("commento aperto", "etichetta chiusa", "etichetta chiusa sulla riga dopo",
                    "etichetta aperta sulla riga prima", "etichetta fra due dollari scritti"))
      and "il blocco si spezza" in _ar["blocco spezzato"].get("errore", "") and "impronta" not in _ar["blocco spezzato"]
      and bool(_ar["testo e basta"].get("impronta")) and bool(_ar["testo accanto a una formula"].get("impronta")),
      str({k: v.get("errore") for k, v in _ar.items()}))
# una riga di soli spazi chiude per un lettore Markdown un paragrafo o una tabella, come una riga vuota: un dopo che ne
# fa una spezza il blocco e si rifiuta. E le forme di HTML in linea che non sono etichette - un'istruzione, una
# dichiarazione, un CDATA - sono marcatori come le etichette. Un a capo in testa al file non fa una riga vuota
with tempfile.TemporaryDirectory() as _t:
    _dl = Path(_t) / "doc"
    (_dl / "_raw").mkdir(parents=True)
    (_dl / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (_dl / "testo.md").write_text(A.join(["# T", "", "Riga una.", "Riga due.", "", "| a | b |", "| c | d |", "",
                                          "Uno due tre.", ""]), encoding="utf-8")
    _doc_l = _CC.Doc(_dl / "doc.pdf", None)
    _av = {k: _CC.anteprima_libera(_doc_l, pr, do, "Prova") for k, (pr, do) in {
        "spazio nel paragrafo": ("Riga una.", "Riga una." + A + " "),
        "tabulazione nella tabella": ("| a | b |", "| a | b |" + A + "\t"),
        "istruzione": ("due tre", "due <?x?> tre"), "dichiarazione": ("due tre", "due <!X y> tre"),
        "CDATA": ("due tre", "due <![CDATA[z]]> tre"), "a capo in testa al file": ("# T", A + "# T"),
        "spazio dentro la riga": ("Riga una.", "Riga  una.")}.items()}
esito("un dopo che fa una riga di soli spazi o tabulazioni, in un paragrafo o in una tabella, spezza il blocco e si "
      "rifiuta senza impronta; un'istruzione, una dichiarazione o un CDATA nel dopo sono marcatori HTML e si "
      "rifiutano; un a capo in testa al file e uno spazio dentro la riga passano",
      all("il blocco si spezza" in _av[k].get("errore", "") and "impronta" not in _av[k]
          for k in ("spazio nel paragrafo", "tabulazione nella tabella"))
      and all("il dopo porta un marcatore HTML" in _av[k].get("errore", "") and "impronta" not in _av[k]
              for k in ("istruzione", "dichiarazione", "CDATA"))
      and bool(_av["a capo in testa al file"].get("impronta")) and "errore" not in _av["a capo in testa al file"]
      and bool(_av["spazio dentro la riga"].get("impronta")),
      str({k: v.get("errore") for k, v in _av.items()}))
# cio' che la persona non vedrebbe com'e' nel PDF non prende un «sì»: una correzione che prende piu' righe di una
# formula a parte, e una su una riga che porta una formula e che il programma non sa disegnare, si rifiutano senza
# impronta, e nessuna mostra il LaTeX grezzo in un testo. Una riga di solo testo che non si disegna - il dopo e'
# vuoto - si legge com'e': li' il tratto che cambia sta fra due barre, e l'impronta c'e'
with tempfile.TemporaryDirectory() as _t:
    _dl = Path(_t) / "doc"
    (_dl / "_raw").mkdir(parents=True)
    (_dl / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (_dl / "testo.md").write_text(A.join(["# T", "", "$$", r"q = h \Delta T", r"+ \alpha", "$$", "",
                                          r"Vale $\frac{a}{b}$ qui e poi.", "", "Solo testo qui e dopo.", ""]),
                                  encoding="utf-8")
    _doc_l = _CC.Doc(_dl / "doc.pdf", None)
    _al2 = {k: _CC.anteprima_libera(_doc_l, pr, do, "Prova") for k, (pr, do) in {
        "piu' righe": ("T" + A + r"+ \alpha", "t" + A + r"+ \alpha"),
        "piu' righe nel solo prima": ("T" + A + r"+ \alpha", r"T + \alpha"),
        "riga con formula": (" e poi", ""), "solo testo": (" e dopo", "")}.items()}
esito("una correzione libera che prende piu' righe di una formula a parte, nel prima o nel dopo, si rifiuta senza "
      "impronta; su una riga che porta una formula e che non si disegna - il dopo e' vuoto - si rifiuta senza "
      "impronta e senza LaTeX grezzo in un testo; su una riga di solo testo il tratto che cambia sta fra due "
      "barre, e l'impronta c'e'",
      all("prende piu' righe di una formula a parte" in _al2[k].get("errore", "") and "impronta" not in _al2[k]
          and "prima_da_disegnare" not in _al2[k] for k in ("piu' righe", "piu' righe nel solo prima"))
      and "la riga porta una formula e il programma non sa disegnarla" in _al2["riga con formula"].get("errore", "")
      and "impronta" not in _al2["riga con formula"] and "prima_da_disegnare" not in _al2["riga con formula"]
      and all("textbackslash" not in str(v) for v in _al2.values())
      and bool(_al2["solo testo"].get("impronta")) and "errore" not in _al2["solo testo"]
      and len(_al2["solo testo"].get("prima_da_disegnare") or []) == 1
      and "‖ e dopo‖" in _al2["solo testo"]["prima_da_disegnare"][0]
      and len(_al2["solo testo"].get("dopo_da_disegnare") or []) == 1
      and "‖‖" in _al2["solo testo"]["dopo_da_disegnare"][0],
      str(_al2))
esito("il punto a parole viene dalla nota del registro",
      _CC.punto_a_parole("punteggiatura solo nel PDF: '.'") == "Nel PDF c'è «.», nel .md no."
      and _CC.punto_a_parole("solo nel PDF: 'μ'  solo nel .md: 'm'") == "Nel PDF c'è «μ», nel .md «m»."
      and _CC.punto_a_parole("") == "", "")
# la nota di un punto senza proposta perche' nella finestra c'e' un carattere che la tabella dei simboli non traduce: il
# punto a parole dice il codice e il font, il confronto delle lettere tace (li' il testo del PDF non decide), e la
# proposta dalla nota non si costruisce. La marca e' quella che verifica.py scrive
_MARCA = "carattere non tradotto dalla tabella dei simboli: "
_NOTA_D = f"solo nel PDF: 'D'  solo nel .md: 'Δ'; {_MARCA}font Symbol, U+0044, riga da decidere"
_NOTA_A = f"solo nel PDF: 'a'  solo nel .md: 'α'; {_MARCA}font Symbol,Bold, U+0061, senza riga"
_NOTA_P = f"punteggiatura solo nel PDF: '.'  solo nel .md: ''; {_MARCA}font Symbol, U+0057, senza riga"
_marca_v = re.search(r'^MARCA_SIMBOLI = "([^"]*)"', (QUI / "verifica.py").read_text(encoding="utf-8"), re.M)
try:
    _dalla_nota = _CC.proposta_dalla_nota(None, {"nota": _NOTA_P, "pdf": "W. And"})
except Exception as e:  # noqa: BLE001 - il programma di prima arriva a leggere il documento, che qui non c'e'
    _dalla_nota = repr(e)
esito("un carattere che la tabella dei simboli non traduce: il punto a parole dice il codice e il font, il confronto "
      "delle lettere tace, la proposta dalla nota non si fa; la marca e' quella di verifica.py",
      _CC.punto_a_parole(_NOTA_D) == "Nel PDF c'è «D», nel .md «Δ». Nel testo del PDF c'è il codice «D» del font "
      "Symbol, che la tabella dei simboli non traduce (riga da decidere): non è il carattere stampato, e vale ciò che "
      "si vede nel ritaglio."
      and "«a» del font Symbol,Bold" in _CC.punto_a_parole(_NOTA_A)
      and _CC.lettere_a_confronto(_NOTA_A) == []
      and _CC.lettere_a_confronto("solo nel PDF: 'a'  solo nel .md: 'α'") != []
      and _dalla_nota is None
      and getattr(_CC, "MARCA_SIMBOLI", None) == _MARCA and _marca_v is not None and _marca_v.group(1) == _MARCA,
      f"{_CC.punto_a_parole(_NOTA_D)} | {_CC.punto_a_parole(_NOTA_A)} | {_CC.lettere_a_confronto(_NOTA_A)} | "
      f"{_dalla_nota} | {_marca_v and _marca_v.group(1)}")
import formule as _F  # noqa: E402
esito("i tipi di punto di una formula sono quelli di formule.py", _CC.TIPI_DI_FORMULA == _F.TIPI_DI_FORMULA,
      f"{_CC.TIPI_DI_FORMULA} {_F.TIPI_DI_FORMULA}")
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno due tre", "", "Quattro cinque", "", "Sei sette otto", "",
                                          "La formula $a_2 = 3/2$ vale."]) + A, encoding="utf-8")
    righe_reg = [{"id": f"P{k}", "pagina": "1", "md": md, "pdf": md, "nota": "solo nel PDF: 'x'", "riga": str(r),
                  "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
                  "stato": "aperto"} for k, (md, r) in enumerate([("due", 3), ("cinque", 5), ("sette", 7)], 1)]
    righe_reg.append({"id": "P4", "pagina": "1", "md": "a_2 = 3/2", "pdf": "a2 = 3/2", "nota": "solo nel PDF: '2'",
                      "riga": "9", "tipo": "formula in linea", "prima": "", "dopo": "", "esito": "", "chi": "",
                      "quando": "", "commento": "", "stato": "aperto"})
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], righe_reg)
    blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
    for k in range(1, 5):
        blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", "", "**Risposta:** ", ""]
    (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    try:
        m1 = json.loads(o1[o1.index("{"):o1.rindex("}") + 1])
    except ValueError:
        m1 = {}
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "la 2 no, è «cinque.»",
                     azione="risposta")

    def _json(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    r2 = _json(o2)
    scritto_prima = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # la sessione registra la correzione della seconda voce, che la persona ha descritto; la prima e la terza, a cui
    # la risposta non ha detto «sì», tornano con il messaggio dopo, in un gruppo di due
    rc2s, o2s = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "sbagliato", "--testo", "cinque.", azione="rispondi")
    rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
    m3 = _json(o3)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # i messaggi della traccia: le righe «risposta_a», che dicono a quali si e' gia' risposto, non sono messaggi
    traccia_intera = (doc / "_raw" / "messaggi.jsonl").read_text(encoding="utf-8").splitlines() \
        if (doc / "_raw" / "messaggi.jsonl").exists() else []
    traccia = [json.loads(x)["impronta"] for x in traccia_intera if "impronta" in json.loads(x)]
    risposte_lette = [(json.loads(x)["risposta_a"], json.loads(x).get("testo")) for x in traccia_intera
                      if "risposta_a" in json.loads(x)]
    # il messaggio del primo gruppo, che la persona non ha piu' davanti, si rifiuta: senza, il «sì a tutte»
    # registrerebbe «ok» alla seconda voce, a cui la persona aveva detto di no
    rc4, o4 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    scritto4 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc5, o5 = lancia(lavoro, pdf, "--impronta", m3.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r5 = _json(o5)
    scritto5 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc6, o6 = lancia(lavoro, pdf, azione="messaggio")
    m6 = _json(o6)
    esito("messaggio mette in gruppo le tre voci di testo con lo stesso errore e lascia da sola quella della formula; "
          "dice in testa quante voci ha il gruppo e quante sono fatte, e in fondo che «sì a tutte» le chiude tutte, "
          "che le voci che non vanno si rimostrano una per una e che le altre si richiedono; risposta rimanda la "
          "seconda alla sessione con le parole della persona, non registra niente e non scrive una conferma, e la "
          "prima e la terza, che la risposta non nomina, restano da richiedere; il messaggio dopo le ripropone in un "
          "gruppo di due, e «sì a tutte» le registra «ok»; ogni messaggio resta nella traccia, con la risposta letta",
          rc1 == 0 and m1.get("voci") == ["p:P1", "p:P2", "p:P3"] and "**3.**" in m1.get("messaggio", "")
          and m1.get("messaggio", "").startswith("**3 voci con lo stesso errore; fatte 0 di 4**" + A)
          and m1.get("messaggio", "").endswith(A + _RIGA_GRUPPO)
          and "Nel PDF c'è «x», nel .md no." in m1["messaggio"]
          and rc2 == 0 and r2.get("registrate") == [] and "**Risposta:** ok" not in scritto_prima
          and r2.get("alla_sessione") == [{"codice": "p:P2", "parole": "la 2 no, è «cinque.»", "pezzo": "cinque"}]
          and r2.get("da_richiedere") == ["p:P1", "p:P3"] and "conferma" in r2 and r2["conferma"] is None
          and rc2s == 0 and rc3 == 0 and m3.get("voci") == ["p:P1", "p:P3"]
          and m3.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 1 di 4**" + A)
          and traccia == [m1.get("impronta"), m3.get("impronta")]
          and risposte_lette == [(m1.get("impronta"), "la 2 no, è «cinque.»")]
          and rc5 == 0 and r5.get("registrate") == ["p:P1", "p:P3"] and r5.get("da_richiedere") == []
          and scritto5.count("**Risposta:** ok") == 2
          # a che punto e' il controllo, in testa al messaggio di una voce sola
          and rc6 == 0 and m6.get("voci") == ["p:P4"] and m6.get("messaggio", "").startswith("**Voce 4 di 4**" + A),
          o1[-900:] + o2[-500:] + o2s[-300:] + o3[-300:] + o5[-500:] + o6[-300:])
    esito("risposta rifiuta l'impronta di un messaggio che non e' l'ultimo, con un messaggio chiaro, e non registra niente",
          rc4 != 0 and "non è l'ultimo" in o4 and m3.get("impronta", "-") in o4 and "Niente registrato" in o4
          and m1.get("impronta") != m3.get("impronta") and scritto4 == scritto, o4[-600:])

# due voci mostrano lo stesso errore quando hanno lo stesso tipo di punto e la stessa nota, alla lettera: e' cio' che
# rende «sì a tutte» la risposta a una domanda sola. Una frase del campione, un carattere del PDF e un punto senza la
# nota non hanno un errore da avere in comune con un'altra voce
_SE = _CC.stesso_errore
_v_x = {"codice": "p:A", "tipo": "testo", "nota": "solo nel PDF: 'x'"}
esito("lo stesso errore e' lo stesso tipo di punto con la stessa nota, alla lettera e senza gli spazi intorno; una "
      "nota diversa o un tipo diverso sono un altro errore; una frase del campione, un carattere del PDF e un punto "
      "senza la nota non ne hanno uno",
      _SE(_v_x) == ("testo", "solo nel PDF: 'x'")
      and _SE({"codice": "p:B", "tipo": "testo", "nota": " solo nel PDF: 'x' "}) == _SE(_v_x)
      and _SE({"codice": "p:B", "tipo": "testo", "nota": "solo nel PDF: 'X'"}) != _SE(_v_x)
      and _SE({"codice": "p:B", "tipo": "numero", "nota": "solo nel PDF: 'x'"}) != _SE(_v_x)
      and _SE({"codice": "c:K", "tipo": "testo", "nota": "solo nel PDF: 'x'"}) is None
      and _SE({"codice": "s:F1 0041", "tipo": "testo", "nota": "solo nel PDF: 'x'"}) is None
      and _SE({"codice": "p:B", "tipo": "testo", "nota": "  "}) is None
      and _SE({"codice": "p:B", "tipo": "testo", "nota": None}) is None and _SE({"codice": "p:B", "tipo": "testo"}) is None,
      str([_SE(_v_x), _SE({"codice": "c:K", "tipo": "testo", "nota": "solo nel PDF: 'x'"})]))
# cinque voci facili: la prima, la terza e la quinta hanno lo stesso tipo e la stessa nota; la seconda ha un'altra
# nota, la quarta la stessa nota e un altro tipo. Il gruppo prende le tre con lo stesso errore, anche se fra loro
# stanno le altre, e le numera 1, 2 e 3; le altre due si chiedono dopo, una per volta
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno due tre", "", "Quattro cinque", "", "Sei sette otto", "",
                                          "Nove dieci", "", "Undici dodici"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": md, "pdf": md, "nota": f"solo nel PDF: '{segno}'", "riga": str(1 + 2 * k),
         "tipo": tipo, "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"}
        for k, (md, segno, tipo) in enumerate([("due", "x", "testo"), ("cinque", "y", "testo"), ("sette", "x", "testo"),
                                               ("dieci", "x", "numero"), ("dodici", "x", "testo")], 1)])
    blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
    for k in range(1, 6):
        blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", "", "**Risposta:** ", ""]
    (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")

    def _json(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    m1 = _json(o1)
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r2 = _json(o2)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
    m3 = _json(o3)
    rc4, o4 = lancia(lavoro, pdf, "--impronta", m3.get("impronta") or "-", "--testo", "sì", azione="risposta")
    rc5, o5 = lancia(lavoro, pdf, azione="messaggio")
    m5 = _json(o5)
    esito("messaggio mette in gruppo le sole voci con lo stesso tipo e la stessa nota, anche non contigue, e le numera "
          "di seguito; la testata dice quante voci ha il gruppo e quante sono fatte; la voce con un'altra nota e "
          "quella con un altro tipo restano fuori, e si chiedono dopo una per volta",
          rc1 == 0 and m1.get("voci") == ["p:P1", "p:P3", "p:P5"]
          and m1.get("messaggio", "").startswith("**3 voci con lo stesso errore; fatte 0 di 5**" + A)
          and "**1.** A.1 ·" in m1.get("messaggio", "") and "**2.** A.3 ·" in m1.get("messaggio", "")
          and "**3.** A.5 ·" in m1.get("messaggio", "") and "A.2 ·" not in m1.get("messaggio", "")
          and "A.4 ·" not in m1.get("messaggio", "") and "«y»" not in m1.get("messaggio", "")
          and m1.get("messaggio", "").endswith(A + _RIGA_GRUPPO) and m1.get("restano") == 5
          and rc3 == 0 and m3.get("voci") == ["p:P2"] and m3.get("messaggio", "").startswith("**Voce 4 di 5**" + A)
          and "Nel PDF c'è «y», nel .md no." in m3.get("messaggio", "") and "sì a tutte" not in m3.get("messaggio", "")
          and rc4 == 0 and rc5 == 0 and m5.get("voci") == ["p:P4"]
          and m5.get("messaggio", "").startswith("**Voce 5 di 5**" + A),
          o1[-1200:] + o3[-500:] + o5[-500:])
    esito("«sì a tutte» a un gruppo di voci non contigue con lo stesso errore registra le voci del gruppo, e nessuna "
          "delle voci che stanno fra loro",
          rc2 == 0 and r2.get("registrate") == ["p:P1", "p:P3", "p:P5"] and r2.get("da_richiedere") == []
          and r2.get("alla_sessione") == [] and r2.get("conferma") is None
          and [b.count("**Risposta:** ok") for b in scritto.split("### A.")[1:]] == [1, 0, 1, 0, 1],
          o2[-600:] + scritto[-600:])

# una risposta mista a un gruppo di quattro voci con lo stesso errore, dal comando: non e' un «sì» a tutte le voci, e
# niente si registra; le parole della 3 e della 4 vanno alla sessione, la 1 e la 2 restano da richiedere, e nessuna
# conferma nasce: un «sì» letto dalle parole registrerebbe una voce senza che la persona lo veda
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    parole4 = ["uno", "due", "tre", "quattro"]
    (doc / "testo.md").write_text(A.join(["# T", ""] + [f"Riga del {p} qui" + A for p in parole4]) + A,
                                  encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": p, "pdf": p, "nota": "solo nel PDF: 'x'", "riga": str(1 + 2 * k),
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"} for k, p in enumerate(parole4, 1)])
    blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
    for k in range(1, 5):
        blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", "", "**Risposta:** ", ""]
    (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")

    def _json(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    m1 = _json(lancia(lavoro, pdf, azione="messaggio")[1])
    _DID4 = "credo che il problema sia che si tratta di didascalie"
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "1 e 2:si 3 e 4: " + _DID4,
                     azione="risposta")
    r2 = _json(o2)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # un «sì» dato di nuovo allo stesso messaggio di gruppo si rifiuta: registrerebbe anche la 3 e la 4, a cui la
    # persona ha detto altro
    rc2b, o2b = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    scritto2b = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("un gruppo a cui la persona ha risposto con le sue parole, senza che nasca una conferma, non si risponde "
          "un'altra volta: un «sì» alla sua impronta si rifiuta, dice che le parole vanno al messaggio nuovo che "
          "messaggio scrive, e non registra niente",
          rc2 == 0 and "conferma" in r2 and r2["conferma"] is None
          and rc2b != 0 and "ha già risposto" in o2b and "o a quello nuovo che messaggio scrive" in o2b
          and "Niente registrato" in o2b and scritto2b == scritto and "**Risposta:** ok" not in scritto2b,
          o2[-500:] + o2b[-600:])
    esito("«1 e 2:si 3 e 4: …» a quattro voci dello stesso errore non registra niente e non scrive una conferma: le "
          "parole della 3 e della 4 vanno alla sessione, e la 1 e la 2 restano da richiedere",
          m1.get("voci") == ["p:P1", "p:P2", "p:P3", "p:P4"] and rc2 == 0 and r2.get("registrate") == []
          and r2.get("saltate") == [] and "**Risposta:** ok" not in scritto
          and r2.get("alla_sessione") == [{"codice": "p:P3", "parole": _DID4, "pezzo": "tre"},
                                          {"codice": "p:P4", "parole": _DID4, "pezzo": "quattro"}]
          and r2.get("da_richiedere") == ["p:P1", "p:P2"] and "conferma" in r2 and r2["conferma"] is None
          and r2.get("ragione") is None,
          o2[-900:])
    # le due voci che la persona ha descritto restano indietro: il messaggio dopo richiede le sole altre due, e il
    # «sì a tutte» detto a loro non tocca la 3 e la 4, che tornano dopo, una per volta e mai in un gruppo: un «sì a tutte»
    # non deve poter chiudere due voci di cui la persona ha detto che c'e' un problema
    rc5, o5 = lancia(lavoro, pdf, azione="messaggio")
    m5 = _json(o5)
    rc6, o6 = lancia(lavoro, pdf, "--impronta", m5.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r6 = _json(o6)
    scritto6 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc7, o7 = lancia(lavoro, pdf, azione="messaggio")
    m7 = _json(o7)
    esito("dopo «1 e 2:si 3 e 4: …» a quattro voci il messaggio dopo richiede le sole due voci che la persona non ha "
          "descritto; «sì a tutte» registra quelle due e non le due descritte, che tornano dopo una per volta, anche se hanno lo stesso errore",
          rc5 == 0 and m5.get("voci") == ["p:P1", "p:P2"] and bool(m1.get("impronta"))
          and m5.get("impronta") != m1.get("impronta") and m5.get("restano") == 4
          and m5.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 0 di 4**" + A)
          and rc6 == 0 and r6.get("registrate") == ["p:P1", "p:P2"] and r6.get("da_richiedere") == []
          and [b.count("**Risposta:** ok") for b in scritto6.split("### A.")[1:]] == [1, 1, 0, 0]
          and rc7 == 0 and m7.get("voci") == ["p:P3"] and m7.get("restano") == 2
          and m7.get("messaggio", "").startswith("**Voce 3 di 4**" + A)
          and "sì a tutte" not in m7.get("messaggio", "sì a tutte"),
          o5[-500:] + o6[-500:] + o7[-500:])

# tre voci con lo stesso tipo e la stessa nota: un gruppo. A un gruppo un «sì» si registra solo se la risposta e' un
# «sì» a tutte le voci; ogni altra risposta descrive, e non registra niente: le voci con le loro parole vanno alla
# sessione, le altre restano da richiedere, e nessuna conferma nasce
def tre_voci(t):
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    parole3 = ["uno", "due", "tre"]
    (doc / "testo.md").write_text(A.join(["# T", ""] + [f"Riga del {p} qui" + A for p in parole3]) + A,
                                  encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": p, "pdf": p, "nota": "solo nel PDF: 'x'", "riga": str(1 + 2 * k),
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"} for k, p in enumerate(parole3, 1)])
    blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
    for k in range(1, 4):
        blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", "", "**Risposta:** ", ""]
    (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")
    return lavoro, pdf


def _json3(o):
    try:
        return json.loads(o[o.index("{"):o.rindex("}") + 1])
    except ValueError:
        return {}


_PEZZI3 = {"p:P1": "uno", "p:P2": "due", "p:P3": "tre"}
_T_STESSO = "1: ok / 2: no, stesso errore della prima"
_T_TUTTE_E_DUE = "1: ok" + A + "2: no. Anzi, sono sbagliate tutte e due"
# di ogni risposta: come la dice il nome della prova, le voci che vanno alla sessione con le loro parole, e quelle che
# restano da richiedere. Un «ok» detto alla voce 1 non la registra quando la voce 2 ha un no: le parole del no possono
# parlare anche della 1 («stesso errore della prima», «sono sbagliate tutte e due»), e la lettura non lo sa.
# Con parole prima del primo numero («sì, ma non la 3 / 1: ok») la risposta non si legge a pezzi, e ogni voce che
# nomina ha le parole intere. Un «sì, giusto» detto a una voce nel suo pezzo non descrive una correzione e non e' il
# «sì» a tutte: la voce resta da richiedere, e alla sessione va la sola voce che ha le parole di un errore
for come_n, risposta_n, alla_s, da_r in (
        ("«la 2 no, manca la virgola»", "la 2 no, manca la virgola",
         [("p:P2", "la 2 no, manca la virgola")], ["p:P1", "p:P3"]),
        ("«manca la virgola nella 2. ok il resto»", "manca la virgola nella 2. ok il resto",
         [("p:P2", "manca la virgola nella 2. ok il resto")], ["p:P1", "p:P3"]),
        ("«1: ok / 2: no, stesso errore della prima»", _T_STESSO,
         [("p:P2", "no, stesso errore della prima")], ["p:P1", "p:P3"]),
        ("«1: ok», a capo, «2: no. Anzi, sono sbagliate tutte e due»", _T_TUTTE_E_DUE,
         [("p:P2", "no. Anzi, sono sbagliate tutte e due")], ["p:P1", "p:P3"]),
        ("«1: manca la virgola / 2: sì, giusto / 3: sì, giusto»", "1: manca la virgola / 2: sì, giusto / 3: sì, giusto",
         [("p:P1", "manca la virgola")], ["p:P2", "p:P3"]),
        ("«sì, ma non la 3»", "sì, ma non la 3", [("p:P3", "sì, ma non la 3")], ["p:P1", "p:P2"]),
        ("«sì, ma non la 3 / 1: ok»", "sì, ma non la 3 / 1: ok",
         [("p:P1", "sì, ma non la 3 / 1: ok"), ("p:P3", "sì, ma non la 3 / 1: ok")], ["p:P2"])):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf = tre_voci(t)
        m1 = _json3(lancia(lavoro, pdf, azione="messaggio")[1])
        rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", risposta_n,
                         azione="risposta")
        r2 = _json3(o2)
        scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
        esito(f"a un gruppo di tre voci dello stesso errore {come_n} non registra niente e non scrive una conferma: "
              "alla sessione vanno le sole voci con le loro parole, e le altre restano da richiedere",
              m1.get("voci") == ["p:P1", "p:P2", "p:P3"] and rc2 == 0 and r2.get("registrate") == []
              and r2.get("saltate") == []
              and r2.get("alla_sessione") == [{"codice": c, "parole": p, "pezzo": _PEZZI3[c]} for c, p in alla_s]
              and r2.get("da_richiedere") == da_r and "conferma" in r2 and r2["conferma"] is None
              and r2.get("senza_ragione") == [] and r2.get("ragione") is None
              and "**Risposta:** ok" not in scritto, o2[-900:])
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf = tre_voci(t)
    m1 = _json3(lancia(lavoro, pdf, azione="messaggio")[1])
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r2 = _json3(o2)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
    esito("«sì a tutte» a un gruppo di tre voci dello stesso errore registra tutte le voci: niente va alla sessione, "
          "niente resta da richiedere, e il controllo e' finito",
          m1.get("voci") == ["p:P1", "p:P2", "p:P3"]
          and m1.get("messaggio", "").startswith("**3 voci con lo stesso errore; fatte 0 di 3**" + A)
          and rc2 == 0 and r2.get("registrate") == ["p:P1", "p:P2", "p:P3"] and r2.get("alla_sessione") == []
          and r2.get("da_richiedere") == [] and r2.get("conferma") is None
          and scritto.count("**Risposta:** ok") == 3
          and rc3 == 0 and "messaggio" in _json3(o3) and _json3(o3)["messaggio"] is None, o2[-600:] + o3[-300:])
# l'assenso a tutte le voci ha piu' forme, e ognuna vale «sì» a ogni voce; una frase che comincia allo stesso modo e
# poi toglie una voce, o che di tutte dice che sono sbagliate, non e' un assenso, e non da' «sì» a nessuna
_ASSENSI = ("sì a tutte", "sì, tutte", "ok tutte", "tutte ok", "tutte giuste", "Sì a tutte, grazie", "ok per tutte")
_NON_ASSENSI = ("sì, tutte tranne la 2", "tutte sbagliate")
_letti_a = {x: _RL(x, 3) for x in _ASSENSI + _NON_ASSENSI}
esito("la lettura da' «sì» a ogni voce per ogni forma di assenso a tutte: «sì, tutte», «ok tutte», «tutte ok», "
      "«tutte giuste», «Sì a tutte, grazie», «ok per tutte»; «sì, tutte tranne la 2» e «tutte sbagliate» non danno "
      "«sì» a nessuna voce, e la voce 2 che la prima nomina ha le parole intere",
      all(_letti_a[x] == {1: ("si'", ""), 2: ("si'", ""), 3: ("si'", "")} for x in _ASSENSI)
      and all("si'" not in [e[0] for e in _letti_a[x].values()] for x in _NON_ASSENSI)
      and _letti_a["sì, tutte tranne la 2"][2] == ("parole", "sì, tutte tranne la 2")
      and all(e == ("parole", "tutte sbagliate") for e in _letti_a["tutte sbagliate"].values()),
      str(_letti_a))
_dal_comando = {}
for risposta_n in _ASSENSI[1:] + _NON_ASSENSI:
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf = tre_voci(t)
        m1 = _json3(lancia(lavoro, pdf, azione="messaggio")[1])
        rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", risposta_n,
                         azione="risposta")
        _dal_comando[risposta_n] = (m1.get("voci"), rc2, _json3(o2).get("registrate"),
                                    (lavoro / "controllo-doc.md").read_text(encoding="utf-8").count("**Risposta:** ok"))
esito("a un gruppo di tre voci dello stesso errore «sì, tutte», «ok tutte», «tutte ok», «tutte giuste», «Sì a "
      "tutte, grazie» e «ok per tutte» registrano tutte e tre le voci; «sì, tutte tranne la 2» e «tutte sbagliate» "
      "non registrano niente",
      all(_dal_comando[x] == (["p:P1", "p:P2", "p:P3"], 0, ["p:P1", "p:P2", "p:P3"], 3) for x in _ASSENSI[1:])
      and all(_dal_comando[x] == (["p:P1", "p:P2", "p:P3"], 0, [], 0) for x in _NON_ASSENSI),
      str(_dal_comando))
# la voce che la persona ha descritto resta indietro come una saltata: il messaggio dopo richiede le sole altre due, il
# «sì a tutte» detto a loro non la tocca, e la voce torna da sola quando resta solo lei
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf = tre_voci(t)
    m1 = _json3(lancia(lavoro, pdf, azione="messaggio")[1])
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "la 2 no, manca la virgola",
                     azione="risposta")
    r2 = _json3(o2)
    rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
    m3 = _json3(o3)
    rc4, o4 = lancia(lavoro, pdf, "--impronta", m3.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r4 = _json3(o4)
    scritto4 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc5, o5 = lancia(lavoro, pdf, azione="messaggio")
    m5 = _json3(o5)
    esito("dopo «la 2 no, manca la virgola» a un gruppo di tre voci, il messaggio dopo porta le sole voci 1 e 3; «sì "
          "a tutte» registra quelle due e non la seconda, che torna da sola nel messaggio successivo",
          rc2 == 0 and r2.get("registrate") == [] and r2.get("da_richiedere") == ["p:P1", "p:P3"]
          and rc3 == 0 and m3.get("voci") == ["p:P1", "p:P3"] and m3.get("restano") == 3
          and m3.get("impronta") != m1.get("impronta") and bool(m1.get("impronta"))
          and m3.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 0 di 3**" + A)
          and "**1.** A.1 ·" in m3.get("messaggio", "") and "**2.** A.3 ·" in m3.get("messaggio", "")
          and "A.2 ·" not in m3.get("messaggio", "") and m3.get("messaggio", "").endswith(A + _RIGA_GRUPPO)
          and rc4 == 0 and r4.get("registrate") == ["p:P1", "p:P3"] and r4.get("alla_sessione") == []
          and r4.get("da_richiedere") == []
          and [b.count("**Risposta:** ok") for b in scritto4.split("### A.")[1:]] == [1, 0, 1]
          and rc5 == 0 and m5.get("voci") == ["p:P2"] and m5.get("restano") == 1
          and m5.get("messaggio", "").startswith("**Voce 3 di 3**" + A) and "sì a tutte" not in m5.get("messaggio", ""),
          o2[-500:] + o3[-900:] + o4[-400:] + o5[-500:])
# due voci facili con la stessa nota, fra lettere che il disegno confonde: un «sì» non basta, e la ragione si chiede
# voce per voce. Non fanno un gruppo: si chiedono una per volta, e la richiesta della ragione e' di una voce sola
_NOTA_NU = "solo nel PDF: 'ν'  solo nel .md: 'v'"
_v_nu = {"codice": "p:A", "tipo": "testo", "nota": _NOTA_NU, "da_disegnare": ["$$x$$"], "per_la_pagina": {"md": "v"}}
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Vale la v qui", "", "Torna la v dopo"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": "v", "pdf": "ν", "nota": _NOTA_NU, "riga": str(1 + 2 * k),
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"} for k in (1, 2)])
    blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
    for k in (1, 2):
        blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", "", "**Risposta:** ", ""]
    (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    m1 = _json3(o1)
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r2 = _json3(o2)
    rc3, o3 = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "corretto", "--testo", "è la velocità",
                     azione="rispondi")
    rc4, o4 = lancia(lavoro, pdf, azione="messaggio")
    m4 = _json3(o4)
    esito("due voci facili con la stessa nota di lettere che il disegno confonde non hanno un errore in comune e si "
          "chiedono una per volta: il messaggio e' di una voce, disegnata, e al «sì» la richiesta della ragione e' "
          "di quella voce sola",
          _CC.voce_facile(_v_nu) and _CC.stesso_errore(_v_nu) is None
          and _CC.stesso_errore(dict(_v_nu, nota="solo nel PDF: 'a'  solo nel .md: 'o'"))
          == ("testo", "solo nel PDF: 'a'  solo nel .md: 'o'")
          and rc1 == 0 and m1.get("voci") == ["p:P1"] and m1.get("messaggio", "").startswith("**Voce 1 di 2**" + A)
          and "nu greca (U+03BD)" in m1.get("messaggio", "") and "non sa disegnar" not in m1.get("messaggio", "")
          and m1.get("messaggio", "").endswith("Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta».")
          and rc2 == 0 and r2.get("registrate") == [] and r2.get("senza_ragione") == ["p:P1"]
          and ((r2.get("ragione") or {}).get("messaggio") or "").startswith(
              "Per questa voce (la 1 del messaggio di prima) un «sì» non basta")
          and rc3 == 0 and rc4 == 0 and m4.get("voci") == ["p:P2"]
          and m4.get("messaggio", "").startswith("**Voce 2 di 2**" + A),
          o1[-900:] + o2[-600:] + o3[-300:] + o4[-400:])

# una formula a parte, scritta su piu' righe fra due «$$», con il registro che la segna sulla riga del «$$» e una
# finestra a parole: il messaggio la disegna, mai a parole, perche' una formula scritta come testo piatto
# («∫0δu∂u∂xdy+uv|0δ…») o come LaTeX grezzo non si legge; «salta» la lascia per dopo, e il messaggio dopo passa avanti
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    formula = r"\int_0^{\delta} u \frac{\partial u}{\partial x} dy = v \frac{\partial u}{\partial y}"
    (doc / "testo.md").write_text(A.join(["# T", "", "$$", formula, "$$", "", "Uno due tre"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "F1", "pagina": "1", "md": "$$ " + formula + " $$", "pdf": "∫0δ u ∂u/∂x dy = ν ∂u/∂y",
         "nota": "solo nel PDF: 'ν'  solo nel .md: 'v'", "riga": "3", "tipo": "formula", "prima": "", "dopo": "",
         "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"},
        {"id": "P1", "pagina": "1", "md": "due", "pdf": "due", "nota": "solo nel PDF: 'x'", "riga": "7",
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"}])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — formula, pagina 1 [p:F1]", "", "**Risposta:** ",
        "", "### A.2 — testo, pagina 1 [p:P1]", "", "**Risposta:** ", ""]), encoding="utf-8")

    def _json(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    m1 = _json(o1)
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "salta", azione="risposta")
    r2 = _json(o2)
    rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
    m3 = _json(o3)
    rc4, o4 = lancia(lavoro, pdf, "--impronta", m3.get("impronta") or "-", "--testo", "sì", azione="risposta")
    rc5, o5 = lancia(lavoro, pdf, azione="messaggio")
    m5 = _json(o5)
    (lavoro / "nuova.txt").write_text(formula.replace("= v", r"= \nu"), encoding="utf-8")
    rc6, o6 = lancia(lavoro, pdf, "--codice", "p:F1", "--file", str(lavoro / "nuova.txt"), azione="anteprima")
    a6 = _json(o6)
    esito("una formula a parte su piu' righe si disegna, mai a parole; «salta» la lascia per dopo e il messaggio passa "
          "alla voce dopo; quando restano solo le saltate, tornano; l'anteprima la ritrova sulla riga dopo il «$$»",
          rc1 == 0 and m1.get("voci") == ["p:F1"] and "$$" in m1.get("messaggio", "")
          and r"\frac{\partial u}{\partial x}" in m1.get("messaggio", "") and "∫0δ" not in m1.get("messaggio", "")
          and rc2 == 0 and r2.get("saltate") == ["p:F1"]
          and rc3 == 0 and m3.get("voci") == ["p:P1"] and rc4 == 0
          and rc5 == 0 and m5.get("voci") == ["p:F1"]
          and rc6 == 0 and a6.get("entra") is True and a6.get("prima") == formula,
          o1[-700:] + o2[-300:] + o3[-300:] + o5[-300:] + o6[-500:])

# le lettere che il disegno confonde: nel corsivo di una formula la «v» latina e la «ν» greca si scambiano, anche
# diritte e con il nome accanto. Il messaggio le dice a parole, con il nome e il codice che il testo del PDF porta;
# una proposta su piu' righe (una formula a parte con i suoi a capo) si disegna, e la domanda sulla proposta c'e'
# solo se la proposta si vede; una risposta si ritira prima che leggi la registri
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    g3 = r"\frac{d}{dx} \int_0^{\delta} (u_{\infty} - u) u dy = v \frac{\partial u}{\partial y} \tag{G.3}"
    g3n = g3.replace("= v", r"= \nu")
    (doc / "testo.md").write_text(A.join(["# T", "", "$$", formula, "$$", "", "$$", g3, "$$", ""]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "F1", "pagina": "1", "md": "$$ " + formula + " $$", "pdf": "x", "nota": "solo nel PDF: 'ν'  solo nel .md: 'v'",
         "riga": "3", "tipo": "formula", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"},
        {"id": "G3", "pagina": "1", "md": "x", "pdf": "x", "nota": "solo nel PDF: 'ν'  solo nel .md: 'v'", "riga": "7",
         "tipo": "formula", "prima": "$$" + A + g3 + A + "$$", "dopo": "$$" + A + g3n + A + "$$", "esito": "", "chi": "",
         "quando": "", "commento": "", "stato": "aperto"}])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — formula, pagina 1 [p:F1]", "", "**Risposta:** ",
        "", "### A.2 — formula, pagina 1 [p:G3]", "", "**Risposta:** ", ""]), encoding="utf-8")
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    m1 = _json(o1)
    # con una proposta, «corretto» la approva, e non chiede la ragione
    rc8, o8 = lancia(lavoro, pdf, "--codice", "p:G3", "--esito", "corretto", azione="rispondi")
    lancia(lavoro, pdf, "--codice", "p:G3", "--esito", "ritira", azione="rispondi")
    esito("su una voce di lettere confuse con una proposta, «corretto» la approva senza chiedere la ragione",
          rc8 == 0 and "vuole la ragione" not in o8, o8[-400:])
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r2 = _json(o2)
    # un «sì» nudo al messaggio che chiede la ragione non registra nemmeno lui
    rc2r, o2r = lancia(lavoro, pdf, "--impronta", ((r2.get("ragione") or {}).get("impronta") or "-"), "--testo", "sì",
                       azione="risposta")
    r2r = _json(o2r)
    # ogni risposta va al messaggio che la risposta di prima ha scritto: quello a cui si e' gia' risposto non si
    # risponde un'altra volta
    rc2b, o2b = lancia(lavoro, pdf, "--impronta", ((r2r.get("ragione") or {}).get("impronta") or "-"), "--testo",
                       "sì a tutte", azione="risposta")
    r2b = _json(o2b)
    rc2c, o2c = lancia(lavoro, pdf, "--impronta", ((r2b.get("ragione") or {}).get("impronta") or "-"), "--testo",
                       "sì, vale il PDF", azione="risposta")
    r2c = _json(o2c)
    # il «sì» alla conferma registra il .md come giusto; la ragione che la persona ha dato resta nel messaggio di
    # conferma, nel file dei messaggi, e non nel registro
    rc2d, o2d = lancia(lavoro, pdf, "--impronta", ((r2c.get("conferma") or {}).get("impronta") or "-"), "--testo", "sì",
                       azione="risposta")
    r2d = _json(o2d)
    rc3, o3 = lancia(lavoro, pdf, "--codice", "p:F1", "--esito", "ritira", azione="rispondi")
    rc4, o4 = lancia(lavoro, pdf, azione="messaggio")
    m4 = _json(o4)
    (lavoro / "controllo-doc.md").write_text((lavoro / "controllo-doc.md").read_text(encoding="utf-8").replace(
        "[p:F1]", "[p:F1]", 1), encoding="utf-8")
    # dal comando rispondi, come dalla pagina, «corretto» su una voce di lettere confuse vuole la ragione
    (lavoro / "risposte-pagina.json").write_text(json.dumps([{"codice": "p:F1", "esito": "corretto"}]), encoding="utf-8")
    rc4p, o4p = lancia(lavoro, pdf, "--file", str(lavoro / "risposte-pagina.json"), azione="rispondi-pagina")
    (lavoro / "risposte-pagina-2.json").write_text(json.dumps([{"codice": "p:F1", "esito": "corretto", "nota": "è la velocità"}]), encoding="utf-8")
    rc4q, o4q = lancia(lavoro, pdf, "--file", str(lavoro / "risposte-pagina-2.json"), azione="rispondi-pagina")
    rc4b, o4b = lancia(lavoro, pdf, "--codice", "p:F1", "--esito", "corretto", azione="rispondi")
    lancia(lavoro, pdf, "--codice", "p:F1", "--esito", "corretto", "--testo", "è la velocità", azione="rispondi")
    rc5, o5 = lancia(lavoro, pdf, azione="messaggio")
    m5 = _json(o5)
    esito("le lettere che il disegno confonde si dicono a parole, con il nome e il codice, e il testo del PDF che le "
          "decide; una risposta si ritira, e la voce torna; "
          "una proposta su piu' righe si disegna, senza il confronto delle lettere, con la sua domanda",
          rc1 == 0 and r"\mathrm{v}" not in m1.get("messaggio", "")
          and "nu greca (U+03BD)" in m1.get("messaggio", "") and "v latina (U+0076)" in m1.get("messaggio", "")
          and "Il testo che il PDF porta scritto ha qui: nu greca" in m1.get("messaggio", "")
          # un «sì» nudo, o «sì a tutte», non registra il .md contro il testo del PDF: chiede la ragione
          and r2.get("registrate") == [] and r2.get("senza_ragione") == ["p:F1"]
          and "un «sì» non basta" in ((r2.get("ragione") or {}).get("messaggio") or "")
          and bool((r2.get("ragione") or {}).get("impronta"))
          and rc2r == 0 and r2r.get("registrate") == [] and r2r.get("senza_ragione") == ["p:F1"]
          and rc2b == 0 and r2b.get("registrate") == [] and r2b.get("senza_ragione") == ["p:F1"]
          # un «sì» con altre parole chiede la conferma, che dice per intero che cosa registra: il .md contro la
          # lettera del testo del PDF; cosi' «sì, vale il PDF» non passa per un «sì» al .md
          and rc2c == 0 and r2c.get("registrate") == []
          and "il .md è giusto, e non la lettera che porta il testo del PDF" in ((r2c.get("conferma") or {})
                                                                                  .get("messaggio") or "")
          and rc2d == 0 and r2d.get("registrate") == ["p:F1"]
          and rc2 == 0 and rc3 == 0 and "ritirata" in o3 and m4.get("voci") == ["p:F1"]
          and "scrivila nella nota" in o4p and "registrate: 0" in o4p
          and "registrate: 1 (p:F1)" in o4q
          and rc4b != 0 and "vuole la ragione" in o4b and "Niente scritto" in o4b
          and rc5 == 0 and m5.get("voci") == ["p:G3"] and "Correzione proposta:" in m5.get("messaggio", "")
          and r"= \textcolor{#c8102e}{\nu}" in m5.get("messaggio", "").replace(r"{{\nu}}", r"{\nu}")
          and "nu greca" not in m5.get("messaggio", "") and "La correzione proposta è giusta?" in m5.get("messaggio", ""),
          o1[-900:] + o2[-400:] + o2d[-300:] + o3[-200:] + o4q[-300:] + o5[-900:])
    # il messaggio della ragione numera le voci come se stesso, con il numero di prima accanto: un messaggio di tre
    # voci, scritto come lo scrive messaggio, dove la prima e' una voce qualunque e le altre due hanno le lettere
    # confuse. «sì a tutte» registra la prima e chiede la ragione delle altre due, che nel messaggio della ragione sono
    # la 1 e la 2. Quel messaggio ha due voci: «2: sì, …» non e' un «sì» a tutte e due, e non registra niente; un
    # «sì» con altre parole nel pezzo di una voce non va alla sessione, e le due voci restano da richiedere
    with open(doc / "_raw" / "messaggi.jsonl", "a", encoding="utf-8") as h:
        h.write(json.dumps({"impronta": "trevoci00000", "voci": ["p:G3", "p:F1", "p:F2"], "ritagli": [], "proposte": {},
                            "lettere": ["p:F1", "p:F2"], "messaggio": "x"}, ensure_ascii=False) + A)
    rc6, o6 = lancia(lavoro, pdf, "--impronta", "trevoci00000", "--testo", "sì a tutte", azione="risposta")
    r6 = _json(o6)
    rc7, o7 = lancia(lavoro, pdf, "--impronta", ((r6.get("ragione") or {}).get("impronta") or "-"), "--testo",
                     "2: sì, è la velocità", azione="risposta")
    r7 = _json(o7)
    esito("una voce qualunque e due di lettere confuse con «sì a tutte»: la prima si registra, le altre chiedono la "
          "ragione, numerate come il messaggio della ragione con il numero di prima accanto; «2: sì, …» a quel "
          "messaggio di due voci non registra niente, non scrive una conferma e non manda niente alla sessione: le "
          "due voci restano da richiedere",
          rc6 == 0 and r6.get("registrate") == ["p:G3"] and r6.get("senza_ragione") == ["p:F1", "p:F2"]
          and r6.get("da_richiedere") == []
          and "1 (la 2 del messaggio di prima), 2 (la 3 del messaggio di prima)" in ((r6.get("ragione") or {})
                                                                                    .get("messaggio") or "")
          and rc7 == 0 and r7.get("registrate") == [] and r7.get("senza_ragione") == []
          and r7.get("alla_sessione") == [] and r7.get("da_richiedere") == ["p:F1", "p:F2"]
          and "conferma" in r7 and r7["conferma"] is None
          and r7.get("ragione") is None,
          o6[-500:] + o7[-700:])

# la proposta subito: dove la nota dice il segno che manca e il posto e' uno solo, il primo messaggio
# porta gia' la proposta disegnata, e il «sì» la registra senza mostrare di nuovo il testo; un «sì» seguito da altre
# parole, come «SI, stesso caso», chiede conferma con un messaggio del programma: la voce e' sola nel suo messaggio,
# perche' nessun'altra ha il suo errore, e il «sì» non ha un'altra voce a cui andare; il campione si mostra
# senza rosso
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", RIGA_MISTA, "", "Una frase. Due frasi"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P1", "pagina": "1", "md": PEZZO_MISTO, "pdf": "hm). Although the", "nota": "punteggiatura solo nel PDF: '.'",
         "riga": "3", "tipo": "punteggiatura", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "",
         "commento": "", "stato": "aperto"},
        # due posti possibili per il segno («frase» due volte dopo la stessa lettera): niente proposta, chiede la persona
        {"id": "P2", "pagina": "1", "md": "Una frase. Due frasi", "pdf": "Una frase; Due frasi", "riga": "5",
         "nota": "punteggiatura solo nel PDF: ';'  solo nel .md: '.'", "tipo": "punteggiatura", "prima": "", "dopo": "",
         "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"}])
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1",
                                                           "nel_md": "Tre parole qui"}])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — punteggiatura, pagina 1 [p:P1]", "",
        "**Risposta:** ", "", "### A.2 — punteggiatura, pagina 1 [p:P2]", "", "**Risposta:** ", "",
        "## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "", "**Risposta:** ", ""]), encoding="utf-8")
    giusto = r"h,$ and $h_m)$. Although the"
    _d = _CC.Doc(pdf, None)
    _reg = {x["id"]: x for x in _CC.registro_del(_d.f("registro")).righe}
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    m1 = _json(o1)
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "SI, stesso caso",
                     azione="risposta")
    r2 = _json(o2)
    conferma = r2.get("conferma") or {}
    scritto_prima = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # un «sì» dato di nuovo al messaggio della voce, e non alla conferma che la risposta a lui ha scritto, si rifiuta:
    # la persona non ha visto che cosa registra, e la conferma glielo dice
    rc2b, o2b = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    scritto2b = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("un messaggio a cui una risposta ha gia' fatto scrivere la conferma non si risponde un'altra volta: un «sì» "
          "alla sua impronta si rifiuta, nomina l'impronta della conferma e non registra niente",
          rc2 == 0 and bool(conferma.get("impronta")) and conferma.get("impronta") != m1.get("impronta")
          and rc2b != 0 and "ha già risposto" in o2b
          and f"ha scritto il messaggio con l'impronta {conferma.get('impronta', '-')}" in o2b
          and "Niente registrato" in o2b and scritto2b == scritto_prima and "**Risposta:** ok" not in scritto2b
          and "**Risposta:** sbagliato" not in scritto2b, o2b[-600:])
    rc3, o3 = lancia(lavoro, pdf, "--impronta", conferma.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r3 = _json(o3)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # le altre due voci non hanno un errore in comune - un punto con un'altra nota, una frase del campione -: si
    # chiedono una per volta
    rc4, o4 = lancia(lavoro, pdf, azione="messaggio")
    m4 = _json(o4)
    rc5, o5 = lancia(lavoro, pdf, "--impronta", m4.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r5 = _json(o5)
    rc6, o6 = lancia(lavoro, pdf, azione="messaggio")
    m6 = _json(o6)
    rc7, o7 = lancia(lavoro, pdf, "--impronta", m6.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r7 = _json(o7)
    rc8, o8 = lancia(lavoro, pdf, azione="messaggio")
    m8 = _json(o8)
    esito("la proposta dalla nota: il segno che manca, nel solo posto dopo lo stesso carattere e prima della stessa "
          "parola, fuori da una formula; con due posti, o con un segno che il .md ha al suo posto, nessuna proposta",
          _CC.proposta_dalla_nota(_d, _reg["P1"]) == giusto and _CC.proposta_dalla_nota(_d, _reg["P2"]) is None, "")
    esito("il primo messaggio porta gia' la proposta disegnata, con in rosso il solo segno, e chiede la voce da sola, "
          "perche' nessun'altra ha il suo errore; «SI, stesso caso» chiede conferma con un messaggio del programma, "
          "che dice che cosa registra, e il «sì» a quello registra la proposta, senza mostrare di nuovo il testo; le "
          "altre voci si chiedono una per volta, e il campione si mostra senza rosso",
          rc1 == 0 and m1.get("voci") == ["p:P1"] and m1.get("messaggio", "").startswith("**Voce 1 di 3**" + A)
          and "Correzione proposta:" in m1.get("messaggio", "")
          and r"\textcolor{#c8102e}{\textbf{.}}" in m1.get("messaggio", "")
          and "La correzione proposta è giusta?" in m1.get("messaggio", "")
          and m1.get("messaggio", "").endswith(A + "Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta».")
          and "sì a tutte" not in m1.get("messaggio", "")
          and rc2 == 0 and r2.get("registrate") == [] and r2.get("alla_sessione") == []
          and "Hai scritto «SI, stesso caso»" in conferma.get("messaggio", "")
          and "Per questa voce (la 1 del messaggio di prima) registro «sì»: approvi la correzione proposta."
          in conferma.get("messaggio", "")
          and conferma.get("messaggio", "").endswith("Rispondi «sì» per confermare, oppure dimmi che cosa non va.")
          and rc3 == 0 and r3.get("registrate") == ["p:P1"]
          and "**Risposta:** sbagliato: «" + PEZZO_MISTO + "» → «" + giusto + "»" in scritto
          and rc4 == 0 and m4.get("voci") == ["p:P2"] and m4.get("messaggio", "").startswith("**Voce 2 di 3**" + A)
          and "Correzione proposta:" not in m4.get("messaggio", "")
          and rc5 == 0 and r5.get("registrate") == ["p:P2"]
          and rc6 == 0 and m6.get("voci") == ["c:K1"] and m6.get("messaggio", "").startswith("**Voce 3 di 3**" + A)
          and all("textcolor" not in x for x in m6.get("messaggio", "").splitlines() if "Tre parole qui" in x)
          and any("Tre parole qui" in x for x in m6.get("messaggio", "").splitlines())
          and rc7 == 0 and r7.get("registrate") == ["c:K1"]
          and rc8 == 0 and "messaggio" in m8 and m8["messaggio"] is None,
          o1[-1200:] + o2[-500:] + o3[-300:] + o4[-500:] + o6[-500:] + o8[-300:])

# le istruzioni alla sessione nominano ogni campo dell'uscita di risposta che va alla persona, «conferma» e «ragione»,
# e quello delle voci di un gruppo che non hanno avuto una risposta, «da_richiedere», di cui la sessione non fa niente
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c",
                        "import sys, json; sys.path.insert(0, sys.argv[1]); import controllo; "
                        "print(json.dumps(controllo.COME_SI_CHIEDE))", str(QUI)], capture_output=True)
    come = r.stdout.decode("utf-8", "replace").strip()
    esito("le istruzioni alla sessione dicono che cosa fare di «conferma», di «ragione» e di «da_richiedere»",
          r.returncode == 0 and "conferma" in come and "ragione" in come
          and "Le voci di «da_richiedere» non hanno avuto una risposta: non si fa niente, e tornano con il messaggio "
          "dopo." in json.loads(come or '""'),
          come[-300:] + r.stderr.decode("utf-8", "replace")[-300:])

# le lettere che il disegno confonde sono una latina e la sua greca, una al posto dell'altra: due latine no, e nemmeno
# due lettere da una parte e una dall'altra
r = subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import sys, json; sys.path.insert(0, sys.argv[1]); import controllo as C; "
                    "sys.stdout.reconfigure(encoding='utf-8'); "
                    "print(json.dumps([bool(C.lettere_a_confronto(n)) for n in sys.argv[2:]]))", str(QUI),
                    "solo nel PDF: 'ν'  solo nel .md: 'v'", "solo nel PDF: 'a'  solo nel .md: 'o'",
                    "solo nel PDF: 'νρ'  solo nel .md: 'pv'", "solo nel PDF: 'ν'  solo nel .md: 'vv'",
                    "solo nel PDF: 'ν'  solo nel .md: 'p'"], capture_output=True)
visti = r.stdout.decode("utf-8", "replace").strip()
esito("le lettere confuse: una latina e la sua greca, una per una; due latine diverse, o una lettera contro due, no",
      r.returncode == 0 and visti == json.dumps([True, False, True, False, False]),
      visti + r.stderr.decode("utf-8", "replace")[-300:])

# ---- la correzione libera: correggi mostra il prima, il dopo, la pagina e una frase da cercare, e scrive nel registro
# delle correzioni libere solo alla conferma con l'impronta dell'anteprima; pdf2md.py la applica al giro dopo
LIBERO_MD = A.join([
    "# T", "",
    r"*If the pump efficiency is $\eta = 0.93$, what is the power drawn by the motor?*", "",
    r"use the approximation $i_{in} - i_{out} = c_p(T_{in} - T_{out})$ , as shown in Section 2, and "
    r"$c_p(T_{in} - T_{out})$ , where $c_p$ is the heat.", "",
    "Cold, dry1.62 In the table.", "",
    "Twice here. Twice here.", ""])
LIBERO_ATTESO = A.join([
    "# T", "",
    r"If the pump efficiency is $\eta = 0.93$, what is the power drawn by the motor?", "",
    r"use the approximation $i_{in} - i_{out} = c_p(T_{in} - T_{out})$, as shown in Section 2, and "
    r"$c_p(T_{in} - T_{out})$ , where $c_p$ is the specific heat.", "",
    "1.62 In the table.", "",
    "Twice here. Twice here.", ""])
GUIDA_LIBERE = r"""
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
doc = Path(sys.argv[2])
testo = (doc / "testo.md").read_text(encoding="utf-8")
blocchi = testo[:-1].split("\n\n")
origini = json.loads((doc / "_raw" / "mappa.json").read_text(encoding="utf-8"))["elementi"]
pdf2md.applica_correzioni_libere(blocchi, origini, doc / "_raw", "")
esito = json.loads((doc / "_raw" / "correzioni-libere-esito.json").read_text(encoding="utf-8"))
print(json.dumps({"md": "\n\n".join(blocchi) + "\n", "esito": esito, "avvisi": pdf2md.avvisi}))
"""


def _json_di(o):
    try:
        return json.loads(o[o.index("{"):o.rindex("}") + 1])
    except ValueError:
        return {}


with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    raw = doc / "_raw"
    raw.mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(LIBERO_MD, encoding="utf-8", newline="")
    (raw / "mappa.json").write_text(json.dumps({"elementi": [{"fonti": [{"p": p}]} for p in (0, 70, 40, 78, 1)]}),
                                    encoding="utf-8")
    scrivi_csv(raw / "registro.csv", CAMPI_REG, [])
    scrivi_csv(raw / "campione.csv", ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"], [
        {"id": "K1", "tipo": "riga di tabella", "pagina": "59", "nel_md": "| micro |", "esito": "errore", "chi": "Ada",
         "quando": "2026-01-01", "commento": "descritto: la riga sta da sola"},
        {"id": "K2", "tipo": "frase", "pagina": "3", "nel_md": "Una frase.", "esito": "", "chi": "", "quando": "",
         "commento": ""}])
    libere = raw / "correzioni-libere.json"
    (lavoro / "p.txt").write_text(r"T_{out})$ , as" + A, encoding="utf-8")
    (lavoro / "d.txt").write_text(r"T_{out})$, as" + A, encoding="utf-8")
    correzioni = [("--prima", "*If the", "--dopo", "If the"),
                  ("--prima", "motor?*", "--dopo", "motor?"),
                  ("--prima-file", str(lavoro / "p.txt"), "--dopo-file", str(lavoro / "d.txt")),
                  ("--prima", "is the heat.", "--dopo", "is the specific heat."),
                  ("--prima", "Cold, dry1.62 In", "--dopo", "1.62 In")]
    anteprime = []
    for c in correzioni:
        rc, o = lancia(lavoro, pdf, *c, azione="correggi")
        anteprime.append((rc, _json_di(o)))
    senza = not libere.exists()
    a0 = anteprime[0][1]
    esito("l'anteprima di una correzione libera che cambia solo uno spazio lo dice, e non parla di una formula scritta "
          "in un altro modo; una correzione che si vede non porta nessuno dei due avvisi",
          "La correzione cambia solo gli spazi" in anteprime[2][1].get("messaggio", "")
          and "formula è scritta" not in anteprime[2][1].get("messaggio", "x formula è scritta")
          and "La correzione cambia solo" not in a0.get("messaggio", "La correzione cambia solo"),
          str(anteprime[2][1].get("messaggio"))[-400:])
    esito("correggi: l'anteprima di una correzione che toglie i due asterischi del corsivo mostra la pagina del PDF, una "
          "frase da cercare senza formule e senza asterischi, il prima e il dopo disegnati, e non scrive nulla",
          all(rc == 0 and a.get("impronta") for rc, a in anteprime) and senza and a0.get("pagine") == [71]
          and "pump efficiency" in a0.get("cerca", "") and "*" not in a0.get("cerca", "")
          and "$" not in a0.get("cerca", "") and "pagina 71 del PDF" in a0.get("messaggio", "")
          and "Il .md ora:" in a0.get("messaggio", "") and "Correzione proposta:" in a0.get("messaggio", "")
          and a0.get("conferma") == f'"{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{pdf.resolve()}" '
                                    f'--chi Prova --conferma {a0.get("impronta")}',
          json.dumps(anteprime, ensure_ascii=False)[-1500:])
    rc_a, o_a = lancia(lavoro, pdf, "--prima", "non c'e' questo", "--dopo", "x", azione="correggi")
    rc_d, o_d = lancia(lavoro, pdf, "--prima", "Twice here", "--dopo", "Once here", azione="correggi")
    rc_f, o_f = lancia(lavoro, pdf, "--prima", "$ , where", "--dopo", " , where", azione="correggi")
    esito("correggi rifiuta un prima che il .md non porta, uno che porta due volte, e un dopo che sposta i «$»",
          rc_a != 0 and "il prima non sta nel .md" in o_a and rc_d != 0 and "il prima sta 2 volte nel .md" in o_d
          and rc_f != 0 and "gli stessi «$»" in o_f and not libere.exists(), o_a + o_d + o_f)
    rc_g, o_g = lancia(lavoro, pdf, "--prima", "In the table", "--dopo", "In the table.", azione="correggi")
    esito("correggi rifiuta una correzione il cui posto, nel .md, porta gia' il dopo: e' gia' nel testo",
          rc_g != 0 and "quel posto porta gia' il dopo" in o_g and "impronta" not in _json_di(o_g)
          and not libere.exists(), o_g)
    rc_n, o_n = lancia(lavoro, pdf, "--conferma", "000000000000", azione="correggi")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
    altro = subprocess.run([sys.executable, "-I", "-B", str(QUI / "controllo.py"), "correggi", str(pdf), "--chi", "Altro",
                            "--conferma", a0.get("impronta") or "-"], capture_output=True, env=env)
    o_x = (altro.stdout + altro.stderr).decode("utf-8", "replace")
    esito("senza la conferma con l'impronta dell'anteprima niente si registra: un'impronta che nessuna anteprima ha "
          "scritto, o la conferma a nome di un'altra persona, non scrivono il registro delle correzioni libere",
          rc_n != 0 and "nessuna anteprima di correzione" in o_n and altro.returncode != 0
          and "a nome di Prova, non di Altro" in o_x and not libere.exists(), o_n + o_x)
    # la prima conferma si lancia con il comando che l'anteprima ha stampato, com'e': e' quello che la sessione esegue
    stampato = a0.get("conferma")
    if isinstance(stampato, str) and stampato:
        primo = subprocess.run(stampato if os.name == "nt" else shlex.split(stampato), capture_output=True, env=env)
        conferme = [(primo.returncode, (primo.stdout + primo.stderr).decode("utf-8", "replace"))]
    else:
        conferme = [(1, f"il campo conferma non e' un comando da lanciare: {stampato!r}")]
    conferme += [lancia(lavoro, pdf, "--conferma", a.get("impronta") or "-", azione="correggi")
                 for _, a in anteprime[1:]]
    di_nuovo = lancia(lavoro, pdf, "--conferma", a0.get("impronta") or "-", azione="correggi")
    try:
        scritte = json.loads(libere.read_text(encoding="utf-8"))["correzioni"]
    except (OSError, ValueError, KeyError):
        scritte = []
    esito("alla conferma la correzione entra nel registro delle correzioni libere a nome della persona, con la pagina, "
          "la frase da cercare e la prova dichiarata; una seconda conferma non la scrive due volte",
          all(rc == 0 for rc, _ in conferme) and len(scritte) == 5 and di_nuovo[0] != 0
          and "nessuna anteprima di correzione" in di_nuovo[1]
          and [(c["prima"], c["dopo"]) for c in scritte] == [
              ("*If the", "If the"), ("motor?*", "motor?"),
              (r"T_{out})$ , as", r"T_{out})$, as"),
              ("is the heat.", "is the specific heat."), ("Cold, dry1.62 In", "1.62 In")]
          and all(c["chi"] == "Prova" and c["prova"] == "la persona l'ha approvata vedendo il prima, il dopo e la "
                  "pagina del PDF" for c in scritte) and scritte[4]["pagine"] == [79]
          and (doc / "testo.md").read_text(encoding="utf-8") == LIBERO_MD,
          "".join(o for _, o in conferme)[-800:] + json.dumps(scritte, ensure_ascii=False)[-800:])
    esito("per un documento che la coda non ha preso (senza _raw/go.json) la conferma non dice go.py avanti, che non lo "
          "porta avanti: dice che entra quando il documento entra nella coda, con il comando intero di go.py avanti "
          "--solo, il Python che gira e il percorso del programma",
          all(o.rstrip().endswith(f'"{sys.executable}" -I -B "{QUI / "go.py"}" avanti --solo {doc.name}')
              and "solo quando il documento entra nella coda di go.py" in o and "lancia in background" not in o
              for _, o in conferme), "".join(o for _, o in conferme)[-800:])
    # il giro di pdf2md: le cinque si applicano sul testo rigenerato; i rifiuti di pdf2md li prova prova_pdf2md.py
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    esito("pdf2md.py applica le correzioni libere del registro al testo che rigenera: tolgono, aggiungono, e il resto "
          "resta com'era",
          r.returncode == 0 and g.get("md") == LIBERO_ATTESO and len(g.get("esito", {}).get("applicate", [])) == 5
          and g["esito"].get("non_applicate") == [],
          json.dumps(g, ensure_ascii=False)[-1500:] + r.stderr.decode("utf-8", "replace")[-800:])
    # la risposta di una voce del campione gia' registrata come errore diventa «ok», con anteprima e conferma
    # un documento chiuso dalla coda: la conferma dice il lancio di go.py avanti che riscrive lo stato
    (raw / "go.json").write_text(json.dumps({"passi": {"pagina": {"voci": 0, "chiuso": True}}}), encoding="utf-8")
    rc_c, o_c = lancia(lavoro, pdf, "--codice", "c:K1", "--esito", "corretto", "--testo", "13 righe uguali al PDF",
                       azione="correggi")
    c1 = _json_di(o_c)
    prima_della_conferma = leggi_csv(raw / "campione.csv")[0]["esito"]
    rc_c2, o_c2 = lancia(lavoro, pdf, "--conferma", c1.get("impronta") or "-", azione="correggi")
    k1, k2 = leggi_csv(raw / "campione.csv")
    rc_v, o_v = lancia(lavoro, pdf, "--codice", "c:K2", "--esito", "corretto", azione="correggi")
    esito("correggi cambia in «ok» la risposta di una voce del campione registrata come errore, solo alla conferma, a "
          "nome della persona e con la risposta di prima nel commento; una voce senza risposta va a rispondi",
          rc_c == 0 and "Diventa «ok» a nome di Prova" in c1.get("messaggio", "") and prima_della_conferma == "errore"
          and rc_c2 == 0 and k1["esito"] == "ok" and k1["chi"] == "Prova" and "al posto di «errore»" in k1["commento"]
          and "descritto: la riga sta da sola" in k1["commento"] and k2["esito"] == ""
          and rc_v != 0 and "si risponde con rispondi" in o_v, o_c + o_c2 + o_v)
    # solo un errore registrato si cambia in «ok»: una voce esclusa, una gia' corretta e una che conta gia' come
    # giusta si rifiutano, e il campione resta com'era
    rifiuti = []
    for e_prima in ("esclusa", "corretto", "Sì", "ok"):
        righe_cam = leggi_csv(raw / "campione.csv")
        righe_cam[1]["esito"] = e_prima
        scrivi_csv(raw / "campione.csv", list(righe_cam[0]), righe_cam)
        prima_cam = (raw / "campione.csv").read_bytes()
        rc_e, o_e = lancia(lavoro, pdf, "--codice", "c:K2", "--esito", "corretto", azione="correggi")
        rifiuti.append(rc_e != 0 and "impronta" not in _json_di(o_e) and (raw / "campione.csv").read_bytes() == prima_cam
                       and ("non un errore registrato" in o_e if e_prima in ("esclusa", "corretto")
                            else "conta come giusta" in o_e))
    righe_cam[1]["esito"] = ""
    scrivi_csv(raw / "campione.csv", list(righe_cam[0]), righe_cam)
    esito("correggi non cambia in «ok» una voce del campione esclusa, una gia' corretta, ne' una che conta gia' come "
          "giusta: solo un errore registrato", all(rifiuti), str(rifiuti) + o_e)
    esito("il passaggio a «ok» di una voce del campione tiene nel commento chi aveva registrato l'errore e quando",
          "al posto di «errore» di Ada del 2026-01-01" in k1["commento"], k1["commento"])
    esito("la conferma di una voce del campione cambiata in «ok» dice come lo stato la conta: per un documento chiuso "
          "dalla coda, con il comando intero di go.py avanti, che rilancia verifica.py --aggiorna",
          "conta nello stato della verifica al prossimo giro di verifica.py --aggiorna" in o_c2
          and o_c2.rstrip().endswith(f'lancia in background: "{sys.executable}" -I -B "{QUI / "go.py"}" avanti'), o_c2)
    # con una pagina del controllo che aspetta la persona, go.py avanti non la porta dentro: la conferma lo dice, e non
    # fa lanciare niente
    (raw / "go.json").write_text(json.dumps({"passi": {"pagina": {
        "file": str(lavoro / "_controllo" / "pagine" / "controllo-doc-1.html"), "voci": 3,
        "pubblicata": "https://esempio.invalid/pagina"}}}), encoding="utf-8")
    rc_p, o_p = lancia(lavoro, pdf, "--prima", "In the table.", "--dopo", "In the tables.", azione="correggi")
    rc_p2, o_p2 = lancia(lavoro, pdf, "--conferma", _json_di(o_p).get("impronta") or "-", azione="correggi")
    esito("con una pagina del controllo che aspetta la persona la conferma dice che la correzione entra con le risposte "
          "a quella pagina, e non fa lanciare go.py avanti",
          rc_p == 0 and rc_p2 == 0 and "entra nel .md con le risposte della persona alla pagina del controllo che la "
          "aspetta (https://esempio.invalid/pagina)" in o_p2 and f'"{QUI / "go.py"}"' not in o_p2
          and "lancia in background" not in o_p2, o_p + o_p2)

    # il ritiro di una correzione libera registrata: anteprima, conferma con l'impronta, una riga di «ritirate» e la
    # correzione che resta nel registro; pdf2md non la applica piu'
    via = scritte[0]["id"] if scritte else "libera-?"
    rc_r, o_r = lancia(lavoro, pdf, "--codice", via, "--esito", "ritira", "--testo", "il prima sta in due posti",
                       azione="correggi")
    r1 = _json_di(o_r)
    prima_del_si = json.loads(libere.read_text(encoding="utf-8"))
    rc_r2, o_r2 = lancia(lavoro, pdf, "--conferma", r1.get("impronta") or "-", azione="correggi")
    dopo_il_si = json.loads(libere.read_text(encoding="utf-8"))
    # il comando di conferma dell'anteprima di prima, rilanciato dopo il ritiro, non registra di nuovo la correzione
    # che la persona ha ritirato: l'anteprima vale per un «sì» solo
    rc_v, o_v = lancia(lavoro, pdf, "--conferma", a0.get("impronta") or "-", azione="correggi")
    esito("un'anteprima vale per un «sì» solo: il suo comando di conferma, rilanciato dopo che la persona ha ritirato la "
          "correzione, si rifiuta e non la registra di nuovo",
          rc_r2 == 0 and rc_v != 0 and "nessuna anteprima di correzione" in o_v and "Niente scritto" in o_v
          and json.loads(libere.read_text(encoding="utf-8")) == dopo_il_si, o_v[-400:])
    rc_r3, o_r3 = lancia(lavoro, pdf, "--codice", via, "--esito", "ritira", azione="correggi")
    rc_r4, o_r4 = lancia(lavoro, pdf, "--codice", "libera-000000000000", "--esito", "ritira", azione="correggi")
    esito("correggi ritira una correzione libera per id, a nome della persona, solo alla conferma con l'impronta: il "
          "registro resta in sola aggiunta, con una riga di «ritirate», e un secondo ritiro o un id che non c'e' si "
          "rifiutano",
          rc_r == 0 and f"Si ritira a nome di Prova" in r1.get("messaggio", "") and "«*If the»" in r1.get("messaggio", "")
          and r1.get("conferma", "").endswith(f"--conferma {r1.get('impronta')}")
          and "ritirate" not in prima_del_si and rc_r2 == 0 and f"correzione libera {via} ritirata a nome di Prova" in o_r2
          and dopo_il_si.get("correzioni") == prima_del_si.get("correzioni")
          and [(x["id"], x["chi"], x.get("ragione")) for x in dopo_il_si.get("ritirate", [])]
          == [(via, "Prova", "il prima sta in due posti")]
          and rc_r3 != 0 and "gia' ritirata" in o_r3 and rc_r4 != 0 and "non c'e' la correzione libera" in o_r4,
          o_r + o_r2 + o_r3 + o_r4)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    viste = set(g.get("esito", {}).get("applicate", [])) | {x.get("id") for x in g.get("esito", {}).get("non_applicate", [])}
    esito("pdf2md.py non applica una correzione libera ritirata, e non la conta fra le non applicate",
          r.returncode == 0 and "*If the pump" in g.get("md", "") and via not in viste and len(viste) == 5,
          json.dumps(g, ensure_ascii=False)[-1500:] + r.stderr.decode("utf-8", "replace")[-800:])
    # una correzione ritirata e riproposta uguale si registra di nuovo, con un id nuovo, e pdf2md la applica; un
    # doppione di una correzione non ritirata resta rifiutato
    rc_u, o_u = lancia(lavoro, pdf, "--prima", "*If the", "--dopo", "If the", azione="correggi")
    rc_u2, o_u2 = lancia(lavoro, pdf, "--conferma", _json_di(o_u).get("impronta") or "-", azione="correggi")
    dopo_u = json.loads(libere.read_text(encoding="utf-8"))
    nuove = [x["id"] for x in dopo_u["correzioni"] if x["prima"] == "*If the"]
    rc_d1, o_d1 = lancia(lavoro, pdf, "--prima", "*If the", "--dopo", "If the", azione="correggi")
    rc_d2, o_d2 = lancia(lavoro, pdf, "--conferma", _json_di(o_d1).get("impronta") or "-", azione="correggi")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    esito("una correzione libera ritirata e riproposta uguale si registra con un id nuovo, diverso dal ritirato, e "
          "pdf2md.py la applica; un doppione di una correzione non ritirata resta rifiutato",
          rc_u2 == 0 and len(nuove) == 2 and nuove[0] == via and nuove[1] != via and nuove[1] in o_u2
          and "registrata" in o_u2 and rc_d2 == 0 and "gia' nel registro" in o_d2
          and len(json.loads(libere.read_text(encoding="utf-8"))["correzioni"]) == len(dopo_u["correzioni"])
          and nuove[1] in g.get("esito", {}).get("applicate", []) and "*If the pump" not in g.get("md", "*"),
          o_u + o_u2 + o_d2 + json.dumps(g, ensure_ascii=False)[-800:])
    # un documento a meta' della coda, senza il passo della pagina: la conferma dice che la correzione entra quando la
    # coda arriva alla pagina
    (raw / "go.json").write_text(json.dumps({"passi": {"verifica": {}, "giudici": {"cartella": "x"}}}),
                                 encoding="utf-8")
    rc_q, o_q = lancia(lavoro, pdf, "--prima", "Cold, dry1.62", "--dopo", "Cold, dry 1.62", azione="correggi")
    rc_q2, o_q2 = lancia(lavoro, pdf, "--conferma", _json_di(o_q).get("impronta") or "-", azione="correggi")
    esito("per un documento che aspetta i giudici o le formule la conferma dice che la correzione entra quando la coda "
          "lo porta alla pagina del controllo",
          rc_q == 0 and rc_q2 == 0 and "entra nel .md quando la coda porta il documento alla pagina del controllo" in o_q2
          and f'"{QUI / "go.py"}"' in o_q2, o_q + o_q2)

# ---- il prima resta nel suo blocco, e la conferma rifa' l'anteprima: un documento con un blocco di due righe
# separate da un a capo singolo. pdf2md.py cerca il prima blocco per blocco, nei blocchi che una riga vuota separa: un
# prima che prende l'a capo davanti a una riga vuota, quello dopo, o la fine riga in coda al file, non entrerebbe mai.
# La conferma scrive solo se l'anteprima, rifatta sul .md, sul campione o sul registro di adesso, e' la stessa
BLOCCHI_MD = A.join(["# T", "", "Prima riga del blocco.", "Seconda riga del blocco.", "",
                     "Una frase da cambiare qui.", "", "Ultima riga."]) + A
# un'anteprima vale per un «sì» solo anche quando la conferma trova la correzione gia' nel registro, e quando ritira:
# il comando di conferma di prima, rilanciato dopo il ritiro, non registra di nuovo la correzione ritirata, e la
# conferma del ritiro rilanciata non scrive una seconda riga. E un a capo del dopo sul bordo del blocco, che con il
# separatore accanto farebbe una riga vuota, si rifiuta come il blocco spezzato
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    raw = doc / "_raw"
    raw.mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(BLOCCHI_MD, encoding="utf-8", newline="")
    (raw / "mappa.json").write_text(json.dumps({"elementi": [{"fonti": [{"p": p}]} for p in (0, 1, 2, 3)]}),
                                    encoding="utf-8")
    scrivi_csv(raw / "registro.csv", CAMPI_REG, [])
    libere = raw / "correzioni-libere.json"
    bordo = {}
    for k, (pr, do) in {"in testa": ("Una frase", A + "La frase"), "in coda": ("cambiare qui.", "mutare qui." + A)}.items():
        (lavoro / "pb.txt").write_text(pr + A, encoding="utf-8")
        (lavoro / "db.txt").write_text(do + A, encoding="utf-8")
        bordo[k] = lancia(lavoro, pdf, "--prima-file", str(lavoro / "pb.txt"), "--dopo-file", str(lavoro / "db.txt"),
                          azione="correggi")
    esito("un a capo del dopo sul bordo del blocco, in testa o in coda, si rifiuta senza impronta: con il separatore "
          "accanto farebbe una riga vuota",
          all(rc != 0 and "il blocco si spezza" in o and "impronta" not in _json_di(o) for rc, o in bordo.values()),
          json.dumps(bordo, ensure_ascii=False)[-900:])
    rc_a, o_a = lancia(lavoro, pdf, "--prima", "da cambiare", "--dopo", "cambiata", azione="correggi")
    imp = _json_di(o_a).get("impronta") or "-"
    rc_c1, o_c1 = lancia(lavoro, pdf, "--conferma", imp, azione="correggi")
    rc_a2, o_a2 = lancia(lavoro, pdf, "--prima", "da cambiare", "--dopo", "cambiata", azione="correggi")
    imp2 = _json_di(o_a2).get("impronta") or "-"
    rc_c2, o_c2 = lancia(lavoro, pdf, "--conferma", imp2, azione="correggi")
    try:
        cid = json.loads(libere.read_text(encoding="utf-8"))["correzioni"][0]["id"]
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        cid = "libera-?"
    rc_r, o_r = lancia(lavoro, pdf, "--codice", cid, "--esito", "ritira", "--testo", "non serve", azione="correggi")
    imp_r = _json_di(o_r).get("impronta") or "-"
    rc_r1, o_r1 = lancia(lavoro, pdf, "--conferma", imp_r, azione="correggi")
    rc_v1, o_v1 = lancia(lavoro, pdf, "--conferma", imp, azione="correggi")
    rc_v2, o_v2 = lancia(lavoro, pdf, "--conferma", imp2, azione="correggi")
    rc_r2, o_r2 = lancia(lavoro, pdf, "--conferma", imp_r, azione="correggi")
    try:
        dati_l = json.loads(libere.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        dati_l = {}
    esito("la conferma che trova la correzione gia' nel registro, e quella del ritiro, usano la loro anteprima: dopo il "
          "ritiro i comandi di conferma di prima si rifiutano, e il registro resta con una correzione e un ritiro",
          rc_c1 == 0 and rc_c2 == 0 and "gia' nel registro" in o_c2 and rc_r1 == 0
          and all(rc != 0 and "Niente scritto" in o for rc, o in ((rc_v1, o_v1), (rc_v2, o_v2), (rc_r2, o_r2)))
          # la conferma del ritiro rilanciata si ferma perche' l'anteprima e' consumata, non perche' la correzione e'
          # gia' ritirata: e' la ragione che mostra la riga che consuma
          and "nessuna anteprima" in o_r2 and "gia' ritirata" not in o_r2
          and len(dati_l.get("correzioni", [])) == 1 and len(dati_l.get("ritirate", [])) == 1,
          o_c2 + o_r1 + o_v1 + o_v2 + o_r2)
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    raw = doc / "_raw"
    raw.mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(BLOCCHI_MD, encoding="utf-8", newline="")
    (raw / "mappa.json").write_text(json.dumps({"elementi": [{"fonti": [{"p": p}]} for p in (0, 1, 2, 3)]}),
                                    encoding="utf-8")
    scrivi_csv(raw / "registro.csv", CAMPI_REG, [])
    CAMPI_CAM = ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"]
    scrivi_csv(raw / "campione.csv", CAMPI_CAM, [
        {"id": "K1", "tipo": "frase", "pagina": "2", "nel_md": "Ultima riga.", "esito": "errore", "chi": "Ada",
         "quando": "2026-01-01", "commento": "descritto: manca una parola"}])
    libere = raw / "correzioni-libere.json"
    # dal file si toglie la sola fine riga che l'editor aggiunge: una fine riga voluta in coda al prima resta, e il
    # prima resta dentro il blocco, dove la riga che segue e' del blocco stesso
    (lavoro / "p2.txt").write_text("Prima riga del blocco." + A + A, encoding="utf-8")
    (lavoro / "d2.txt").write_text("Prima riga del blocchetto." + A + A, encoding="utf-8")
    rc_n, o_n = lancia(lavoro, pdf, "--prima-file", str(lavoro / "p2.txt"), "--dopo-file", str(lavoro / "d2.txt"),
                       azione="correggi")
    a_n = _json_di(o_n)
    esito("correggi toglie dal file del prima e del dopo una sola fine riga in coda, quella dell'editor",
          rc_n == 0 and a_n.get("prima") == "Prima riga del blocco." + A
          and a_n.get("dopo") == "Prima riga del blocchetto." + A and bool(a_n.get("impronta")), o_n)
    # tre prima che escono dal loro blocco: la fine riga davanti a una riga vuota, la fine riga in coda al file, l'a
    # capo dopo una riga vuota. Il .md li porta una volta sola, ma pdf2md.py non li troverebbe in nessun blocco
    fuori = {}
    for k, (pr, do) in {"fine del blocco": ("Seconda riga del blocco." + A, "Seconda riga del blocchetto." + A),
                        "fine del file": ("Ultima riga." + A, "Ultima riga mia." + A),
                        "inizio del blocco": (A + "Una frase", A + "La frase")}.items():
        (lavoro / "pf.txt").write_text(pr + A, encoding="utf-8")
        (lavoro / "df.txt").write_text(do + A, encoding="utf-8")
        fuori[k] = lancia(lavoro, pdf, "--prima-file", str(lavoro / "pf.txt"), "--dopo-file", str(lavoro / "df.txt"),
                          azione="correggi")
    esito("correggi rifiuta senza impronta un prima che esce dal suo blocco: la fine riga davanti a una riga vuota, la "
          "fine riga in coda al file, l'a capo che apre un blocco",
          all(rc != 0 and "il prima esce dal suo blocco" in o and "impronta" not in _json_di(o)
              for rc, o in fuori.values()) and not libere.exists(),
          json.dumps(fuori, ensure_ascii=False)[-1200:])
    # il prima con l'a capo interno al blocco, confermato, pdf2md.py lo applica davvero
    rc_c, o_c = lancia(lavoro, pdf, "--conferma", a_n.get("impronta") or "-", azione="correggi")
    try:
        id_blocco = json.loads(libere.read_text(encoding="utf-8"))["correzioni"][0]["id"]
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        id_blocco = None
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    esito("una correzione libera con un a capo interno al blocco, confermata, pdf2md.py la applica: e' fra le applicate",
          rc_c == 0 and id_blocco is not None and id_blocco in g.get("esito", {}).get("applicate", [])
          and "Prima riga del blocchetto." + A + "Seconda riga del blocco." in g.get("md", ""),
          o_c + json.dumps(g, ensure_ascii=False)[-1200:] + r.stderr.decode("utf-8", "replace")[-600:])

    # la guardia della conferma, sulla correzione libera: il .md cambia dopo l'anteprima, nel punto del prima o accanto
    libere_prima = libere.read_bytes()
    rc_1, o_1 = lancia(lavoro, pdf, "--prima", "da cambiare", "--dopo", "cambiata", azione="correggi")
    (doc / "testo.md").write_text(BLOCCHI_MD.replace("da cambiare", "da mutare"), encoding="utf-8", newline="")
    rc_2, o_2 = lancia(lavoro, pdf, "--conferma", _json_di(o_1).get("impronta") or "-", azione="correggi")
    (doc / "testo.md").write_text(BLOCCHI_MD, encoding="utf-8", newline="")
    rc_3, o_3 = lancia(lavoro, pdf, "--prima", "da cambiare", "--dopo", "cambiata", azione="correggi")
    (doc / "testo.md").write_text(BLOCCHI_MD.replace("cambiare qui.", "cambiare ora."), encoding="utf-8", newline="")
    rc_4, o_4 = lancia(lavoro, pdf, "--conferma", _json_di(o_3).get("impronta") or "-", azione="correggi")
    (doc / "testo.md").write_text(BLOCCHI_MD, encoding="utf-8", newline="")
    esito("la conferma di una correzione libera rifa' l'anteprima sul .md di adesso: se il prima non c'e' piu', o il .md "
          "e' cambiato accanto, non scrive niente",
          rc_1 == 0 and rc_2 != 0 and "il prima non sta nel .md" in o_2 and "Niente scritto" in o_2
          and rc_3 == 0 and rc_4 != 0 and "il .md e' cambiato dopo l'anteprima" in o_4 and "Niente scritto" in o_4
          and libere.read_bytes() == libere_prima, o_1 + o_2 + o_3 + o_4)

    # la guardia sul campione: la voce cambia fra l'anteprima e la conferma del passaggio a «ok»
    rc_k, o_k = lancia(lavoro, pdf, "--codice", "c:K1", "--esito", "corretto", "--testo", "uguale al PDF",
                       azione="correggi")
    righe_k = leggi_csv(raw / "campione.csv")
    righe_k[0]["commento"] = "descritto: manca una parola e una virgola"
    scrivi_csv(raw / "campione.csv", CAMPI_CAM, righe_k)
    cam_prima = (raw / "campione.csv").read_bytes()
    rc_k2, o_k2 = lancia(lavoro, pdf, "--conferma", _json_di(o_k).get("impronta") or "-", azione="correggi")
    cam_dopo = (raw / "campione.csv").read_bytes()
    rc_k4, o_k4 = lancia(lavoro, pdf, "--codice", "c:K1", "--esito", "corretto", "--testo", "uguale al PDF",
                         azione="correggi")
    righe_k[0]["esito"] = "ok"
    righe_k[0]["chi"] = "Altra"
    scrivi_csv(raw / "campione.csv", CAMPI_CAM, righe_k)
    cam_ok = (raw / "campione.csv").read_bytes()
    rc_k5, o_k5 = lancia(lavoro, pdf, "--conferma", _json_di(o_k4).get("impronta") or "-", azione="correggi")
    esito("la conferma del passaggio a «ok» di una voce del campione rifa' l'anteprima sul campione di adesso: se la "
          "voce e' cambiata, o qualcuno l'ha gia' messa a «ok», non scrive niente",
          rc_k == 0 and rc_k2 != 0 and "la voce del campione e' cambiata dopo l'anteprima" in o_k2
          and "Niente scritto" in o_k2 and cam_dopo == cam_prima
          and rc_k4 == 0 and rc_k5 != 0 and "conta come giusta" in o_k5 and "Niente scritto" in o_k5
          and (raw / "campione.csv").read_bytes() == cam_ok, o_k + o_k2 + o_k4 + o_k5)
    righe_k[0].update(esito="errore", chi="Ada")
    scrivi_csv(raw / "campione.csv", CAMPI_CAM, righe_k)

    # la guardia sul ritiro: la correzione libera cambia nel registro, o e' gia' ritirata, fra l'anteprima e la conferma
    rc_r, o_r = lancia(lavoro, pdf, "--codice", id_blocco or "libera-?", "--esito", "ritira", "--testo", "uno",
                       azione="correggi")
    dati_r = json.loads(libere.read_text(encoding="utf-8"))
    originale = libere.read_bytes()
    dati_r["correzioni"][0]["dopo"] = "Prima riga del blocco grande." + A
    libere.write_text(json.dumps(dati_r, ensure_ascii=False, indent=1), encoding="utf-8", newline="")
    cambiata = libere.read_bytes()
    rc_r2, o_r2 = lancia(lavoro, pdf, "--conferma", _json_di(o_r).get("impronta") or "-", azione="correggi")
    cambiata_dopo = libere.read_bytes()
    libere.write_bytes(originale)
    rc_a1, o_a1 = lancia(lavoro, pdf, "--codice", id_blocco or "libera-?", "--esito", "ritira", "--testo", "due",
                         azione="correggi")
    rc_a2, o_a2 = lancia(lavoro, pdf, "--codice", id_blocco or "libera-?", "--esito", "ritira", "--testo", "tre",
                         azione="correggi")
    rc_a3, o_a3 = lancia(lavoro, pdf, "--conferma", _json_di(o_a1).get("impronta") or "-", azione="correggi")
    ritirata = libere.read_bytes()
    rc_a4, o_a4 = lancia(lavoro, pdf, "--conferma", _json_di(o_a2).get("impronta") or "-", azione="correggi")
    esito("la conferma di un ritiro rifa' l'anteprima sul registro di adesso: se la correzione libera e' cambiata, o e' "
          "gia' stata ritirata con un'altra anteprima, non scrive niente",
          rc_r == 0 and rc_r2 != 0 and "la correzione libera e' cambiata dopo l'anteprima" in o_r2
          and "Niente scritto" in o_r2 and cambiata_dopo == cambiata
          and rc_a1 == 0 and rc_a2 == 0 and _json_di(o_a1).get("impronta") != _json_di(o_a2).get("impronta")
          and rc_a3 == 0 and rc_a4 != 0 and "gia' ritirata" in o_a4 and "Niente scritto" in o_a4
          and libere.read_bytes() == ritirata
          and len(json.loads(ritirata.decode("utf-8")).get("ritirate", [])) == 1,
          o_r + o_r2 + o_a3 + o_a4)

    # un registro delle correzioni libere con una voce che non e' un oggetto: la conferma non si ferma con una traccia
    # di Python, e la voce resta com'era
    libere.write_text(json.dumps({"correzioni": ["non un oggetto"]}), encoding="utf-8", newline="")
    rc_o, o_o = lancia(lavoro, pdf, "--prima", "da cambiare", "--dopo", "cambiata", azione="correggi")
    rc_o2, o_o2 = lancia(lavoro, pdf, "--conferma", _json_di(o_o).get("impronta") or "-", azione="correggi")
    try:
        dati_o = json.loads(libere.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        dati_o = {}
    esito("con una voce del registro delle correzioni libere che non e' un oggetto la conferma non esce con una traccia "
          "di Python, e la voce resta nel registro",
          rc_o == 0 and "Traceback" not in o_o + o_o2 and rc_o2 == 0
          and dati_o.get("correzioni", [None])[0] == "non un oggetto"
          and [c.get("prima") for c in dati_o.get("correzioni", [])[1:] if isinstance(c, dict)] == ["da cambiare"],
          o_o + o_o2 + json.dumps(dati_o, ensure_ascii=False)[-600:])

# una voce con una proposta del registro che il messaggio non sa disegnare: il dopo sta piu' volte nella riga nuova, e il
# tratto non si ritrova. Ha la stessa nota delle altre due, e non entra nel loro gruppo, che «sì a tutte» chiude: il
# suo messaggio non chiede un «sì», e un «sì» non la registra: vale «salta», e le parole che cominciano con «sì»
# restano alla sessione, senza conferma. Niente entra nel .md che la persona non abbia visto disegnato e approvato
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno due tre", "", "the teh end of the story", "",
                                          "Sei sette otto"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": md, "pdf": pdf_, "nota": nota, "riga": str(riga), "tipo": "testo",
         "prima": prima, "dopo": dopo, "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"}
        for k, (md, pdf_, nota, riga, prima, dopo) in enumerate([
            ("due", "due", "solo nel PDF: 'x'", 3, "", ""), ("teh", "the", "solo nel PDF: 'x'", 5, "teh", "the"),
            ("sette", "sette", "solo nel PDF: 'x'", 7, "", "")], 1)])
    blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
    for k in range(1, 4):
        blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", ""]
        if k == 2:
            blocchi += ["(per chi vuole il dettaglio: `teh` → `the`)", ""]
        blocchi += ["**Risposta:** ", ""]
    (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")
    m1 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    rc1, o1 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r1 = _json_di(o1)
    m2 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r2 = _json_di(o2)
    # a un messaggio si risponde una volta sola: la seconda risposta va allo stesso messaggio scritto di nuovo
    riscrivi_il_messaggio(doc, m2.get("impronta"))
    rc3, o3 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì, va bene", azione="risposta")
    r3 = _json_di(o3)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc4, o4 = lancia(lavoro, pdf, azione="leggi")
    p2 = next((r for r in leggi_csv(doc / "_raw" / "registro.csv") if r["id"] == "P2"), {})
    esito("una voce con una proposta che il messaggio non sa disegnare si chiede da sola, fuori dal gruppo delle voci "
          "con la sua stessa nota, che «sì a tutte» chiude; il suo messaggio non chiede un «sì»; un «sì» la salta e "
          "non la registra, «sì, va bene» resta alla sessione senza conferma; leggi non applica la proposta",
          m1.get("voci") == ["p:P1", "p:P3"] and rc1 == 0 and r1.get("registrate") == ["p:P1", "p:P3"]
          and m1.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 0 di 3**" + A)
          and m2.get("voci") == ["p:P2"] and "non sa disegnarla" in m2.get("messaggio", "")
          and m2.get("messaggio", "").startswith("**Voce 3 di 3**" + A)
          and m2.get("messaggio", "").endswith("Rispondi «salta», oppure dimmi a parole che cosa non va.")
          and "Rispondi «sì»" not in m2.get("messaggio", "")
          and rc2 == 0 and r2.get("registrate") == [] and r2.get("saltate") == ["p:P2"] and r2.get("conferma") is None
          and rc3 == 0 and r3.get("registrate") == [] and r3.get("conferma") is None
          and [x["codice"] for x in r3.get("alla_sessione") or []] == ["p:P2"]
          and scritto.count("**Risposta:** ok") == 2 and rc4 == 0
          and p2.get("esito") == "" and p2.get("prima") == "teh" and p2.get("dopo") == "the",
          json.dumps([m1, r1, m2, r2, r3, p2], ensure_ascii=False)[-1500:] + o4[-300:])
# il .md che il messaggio non sa disegnare - un tratto con un «$» senza il suo disegno - e la proposta che non sa
# disegnare: la voce non e' facile; un «sì a tutte» a un messaggio che la porta fra le non disegnate la salta, e una
# risposta che non e' un «sì» a tutte le voci non la registra e non la salta
_v_md = {"codice": "p:X", "tipo": "testo", "per_la_pagina": {"md": "vale $a$ qui"}}
_v_prop = {"codice": "p:Y", "tipo": "testo", "da_disegnare": ["$$x$$"], "per_la_pagina": {"md": "teh", "proposta": "the"}}
_v_bene = {"codice": "p:Z", "tipo": "testo", "da_disegnare": ["$$x$$"], "proposta_da_disegnare": ["$$y$$"],
           "per_la_pagina": {"md": "teh", "proposta": "the"}}
esito("una voce con il .md o la proposta che il messaggio non sa disegnare non si chiede in gruppo; una disegnata si",
      not _CC.voce_facile(_v_md) and not _CC.voce_facile(_v_prop) and _CC.voce_facile(_v_bene),
      str([_CC.voce_facile(x) for x in (_v_md, _v_prop, _v_bene)]))
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno due tre", "", "Vale $a_2$ qui"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P1", "pagina": "1", "md": "due", "pdf": "due", "nota": "solo nel PDF: 'x'", "riga": "3", "tipo": "testo",
         "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"},
        {"id": "P2", "pagina": "1", "md": "$a_2$", "pdf": "a2", "nota": "solo nel PDF: '2'", "riga": "5",
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"}])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P1]", "", "**Risposta:** ",
        "", "### A.2 — testo, pagina 1 [p:P2]", "", "**Risposta:** ", ""]), encoding="utf-8")
    (doc / "_raw" / "messaggi.jsonl").write_text(json.dumps(
        {"impronta": "nondis000001", "voci": ["p:P1", "p:P2"], "ritagli": [], "proposte": {}, "lettere": [],
         "non_disegnate": ["p:P2"], "messaggio": "x"}, ensure_ascii=False) + A, encoding="utf-8")
    rc_b, o_b = lancia(lavoro, pdf, "--impronta", "nondis000001", "--testo", "1: sì", azione="risposta")
    r_b = _json_di(o_b)
    scritto_b = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # a un messaggio si risponde una volta sola: la seconda risposta va allo stesso messaggio scritto di nuovo
    riscrivi_il_messaggio(doc, "nondis000001")
    rc_a, o_a = lancia(lavoro, pdf, "--impronta", "nondis000001", "--testo", "sì a tutte", azione="risposta")
    r_a = _json_di(o_a)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("a un messaggio di due voci, una delle quali non disegnata, «1: sì» non registra e non salta niente, e le "
          "due voci restano da richiedere; «sì a tutte» registra la voce disegnata e salta l'altra, che non si "
          "registra, senza una conferma",
          rc_b == 0 and r_b.get("registrate") == [] and r_b.get("saltate") == []
          and r_b.get("da_richiedere") == ["p:P1", "p:P2"] and r_b.get("alla_sessione") == []
          and "conferma" in r_b and r_b["conferma"] is None and "**Risposta:** ok" not in scritto_b
          and rc_a == 0 and r_a.get("registrate") == ["p:P1"] and r_a.get("saltate") == ["p:P2"]
          and r_a.get("da_richiedere") == [] and r_a.get("conferma") is None
          and "[p:P2]" in scritto and scritto.count("**Risposta:** ok") == 1,
          o_b[-600:] + o_a[-600:])

# una voce con la proposta del registro, il prima e il dopo, disegnata: il «sì» la approva, e in leggi diventa la
# correzione applicata. Un gruppo ha una domanda sola: lo fanno due voci dello stesso errore che portano tutte e due
# la proposta, e la riga in fondo dice che il «sì» approva le correzioni proposte. Una voce con la proposta e una
# senza, anche con la stessa nota, si chiedono in due messaggi: in un gruppo solo lo stesso «sì» direbbe di una che
# il .md e' giusto e dell'altra che e' sbagliato. Da sola, un «sì» seguito da altre parole chiede la conferma, che
# dice «approvi la correzione proposta», cio' che si registra, e non «il .md è giusto»
def due_voci_con_proposta(t, nota_2, anche_la_prima=False):
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno tow tre", "", "a teh end"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P1", "pagina": "1", "md": "tow", "pdf": "two", "nota": "solo nel PDF: 'x'", "riga": "3", "tipo": "testo",
         "prima": "tow" if anche_la_prima else "", "dopo": "two" if anche_la_prima else "", "esito": "", "chi": "",
         "quando": "", "commento": "", "stato": "aperto"},
        {"id": "P2", "pagina": "1", "md": "teh", "pdf": "the", "nota": nota_2, "riga": "5", "tipo": "testo",
         "prima": "teh", "dopo": "the", "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"}])
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P1]", ""]
        + (["(per chi vuole il dettaglio: `tow` → `two`)", ""] if anche_la_prima else [])
        + ["**Risposta:** ", "", "### A.2 — testo, pagina 1 [p:P2]", "",
           "(per chi vuole il dettaglio: `teh` → `the`)", "", "**Risposta:** ", ""]), encoding="utf-8")
    return lavoro, doc, pdf


with tempfile.TemporaryDirectory() as t:
    lavoro, doc, pdf = due_voci_con_proposta(t, "solo nel PDF: 'x'", anche_la_prima=True)
    m1 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    # «1: sì» non e' un «sì» a tutte e due: niente si registra, e la proposta della seconda non entra per una voce
    # che la risposta non nomina
    rc1, o1 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "1: sì", azione="risposta")
    r1 = _json_di(o1)
    scritto1 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    m2 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì a tutte", azione="risposta")
    r2 = _json_di(o2)
    rc3, o3 = lancia(lavoro, pdf, azione="leggi")
    dopo_leggi = {r["id"]: r for r in leggi_csv(doc / "_raw" / "registro.csv")}
    esito("a un gruppo di due voci dello stesso errore, tutte e due con la proposta del registro, disegnata, la riga "
          "in fondo dice che il «sì» approva le correzioni proposte; «1: sì» non registra niente e le due voci "
          "restano da richiedere; «sì a tutte» al messaggio dopo le registra, e leggi applica le due proposte",
          m1.get("voci") == ["p:P1", "p:P2"] and m1.get("messaggio", "").count("Correzione proposta:") == 2
          and m1.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 0 di 2**" + A)
          and m1.get("messaggio", "").endswith(A + _RIGA_GRUPPO + " Il «sì» approva le correzioni proposte, e dove "
                                               "non ce n'è dice che il .md è giusto.")
          and rc1 == 0 and r1.get("registrate") == [] and r1.get("alla_sessione") == []
          and r1.get("da_richiedere") == ["p:P1", "p:P2"] and "conferma" in r1 and r1["conferma"] is None
          and "**Risposta:** ok" not in scritto1 and "**Risposta:** sbagliato" not in scritto1
          and m2.get("voci") == ["p:P1", "p:P2"]
          and rc2 == 0 and r2.get("registrate") == ["p:P1", "p:P2"] and rc3 == 0
          and all(dopo_leggi.get(i, {}).get("esito") == "correggi"
                  and "proposta approvata" in dopo_leggi.get(i, {}).get("commento", "") for i in ("P1", "P2")),
          json.dumps([m1, r1, r2, dopo_leggi], ensure_ascii=False)[-1800:] + o3[-300:])
for nota_2, come_2 in (("solo nel PDF: 'x'", "la stessa nota di una voce senza proposta"),
                       ("solo nel PDF: 'h'", "un'altra nota")):
    with tempfile.TemporaryDirectory() as t:
        lavoro, doc, pdf = due_voci_con_proposta(t, nota_2)
        m1 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        rc1, o1 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
        r1 = _json_di(o1)
        m2 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        rc2, o2 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì, va bene",
                         azione="risposta")
        r2 = _json_di(o2)
        conferma = (r2.get("conferma") or {}).get("messaggio", "")
        scritto2 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
        rc3, o3 = lancia(lavoro, pdf, "--impronta", (r2.get("conferma") or {}).get("impronta") or "-", "--testo", "sì",
                         azione="risposta")
        r3 = _json_di(o3)
        rc4, o4 = lancia(lavoro, pdf, azione="leggi")
        p2 = next((r for r in leggi_csv(doc / "_raw" / "registro.csv") if r["id"] == "P2"), {})
        esito(f"una voce con la proposta del registro, disegnata, e {come_2} si chiede da sola, e la voce senza "
              "proposta pure, senza una correzione proposta nel suo messaggio; a «sì, va bene» la conferma dice "
              "«approvi la correzione proposta», non «il .md è giusto», e non registra niente; il «sì» confermato la "
              "registra, e leggi la applica",
              m1.get("voci") == ["p:P1"] and m1.get("messaggio", "").startswith("**Voce 1 di 2**" + A)
              and "Correzione proposta:" not in m1.get("messaggio", "x Correzione proposta:")
              and "sì a tutte" not in m1.get("messaggio", "") and rc1 == 0 and r1.get("registrate") == ["p:P1"]
              and m2.get("voci") == ["p:P2"] and m2.get("messaggio", "").startswith("**Voce 2 di 2**" + A)
              and "Correzione proposta:" in m2.get("messaggio", "") and "sì a tutte" not in m2.get("messaggio", "")
              and "Il «sì» approva le correzioni proposte" not in m2.get("messaggio", "")
              and rc2 == 0 and r2.get("registrate") == [] and scritto2.count("**Risposta:** ok") == 1
              and "**Risposta:** sbagliato" not in scritto2
              and "Per questa voce (la 1 del messaggio di prima) registro «sì»: approvi la correzione proposta."
              in conferma and "il .md è giusto" not in conferma
              and rc3 == 0 and r3.get("registrate") == ["p:P2"] and rc4 == 0
              and p2.get("esito") == "correggi" and "proposta approvata" in p2.get("commento", ""),
              json.dumps([m1, r1, m2, r2, r3, p2], ensure_ascii=False)[-1500:] + o4[-300:])
# lo stesso per la proposta costruita dalla nota: due punti con la stessa nota, il segno che manca. Il primo ha un
# posto solo, e il messaggio ne disegna la proposta; il secondo no - il pezzo sta due volte nella riga, o la parola
# dopo il segno sta in due posti del pezzo -, e non ha proposta. Sono due domande, in due messaggi di una voce
for come_2, riga_2, md_2, pdf_2 in (
        ("il pezzo due volte nella riga", "Ecco così Ora e così Ora ancora", "così Ora", "così. Ora"),
        ("due posti per il segno nel pezzo", "Va così Ora e così Ora basta", "così Ora e così Ora",
         "così. Ora e così Ora")):
    with tempfile.TemporaryDirectory() as t:
        lavoro = Path(t)
        doc = lavoro / "doc"
        (doc / "_raw").mkdir(parents=True)
        pdf = doc / "doc.pdf"
        pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
        (doc / "testo.md").write_text(A.join(["# T", "", "Fine qui Poi altro", "", riga_2]) + A, encoding="utf-8")
        scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
            {"id": f"P{k}", "pagina": "1", "md": md_k, "pdf": pdf_k, "nota": "punteggiatura solo nel PDF: '.'",
             "riga": str(1 + 2 * k), "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "",
             "commento": "", "stato": "aperto"}
            for k, (md_k, pdf_k) in enumerate([("qui Poi", "qui. Poi"), (md_2, pdf_2)], 1)])
        blocchi = ["# Controllo — doc", "", "## A — Punti aperti", ""]
        for k in (1, 2):
            blocchi += [f"### A.{k} — testo, pagina 1 [p:P{k}]", "", "**Risposta:** ", ""]
        (lavoro / "controllo-doc.md").write_text(A.join(blocchi), encoding="utf-8")
        _d2 = _CC.Doc(pdf, None)
        _reg2 = {x["id"]: x for x in _CC.registro_del(_d2.f("registro")).righe}
        _dalla_nota2 = [_CC.proposta_dalla_nota(_d2, _reg2[i]) for i in ("P1", "P2")]
        rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
        m1 = _json_di(o1)
        rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
        r2 = _json_di(o2)
        scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
        rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
        m3 = _json_di(o3)
        esito("due punti con la stessa nota, il primo con la proposta dalla nota disegnata e il secondo senza "
              f"proposta ({come_2}), non fanno un gruppo: due messaggi di una voce, il primo con la correzione "
              "proposta, che il «sì» registra, e il secondo senza",
              _dalla_nota2 == ["qui. Poi", None]
              and _CC.stesso_errore({"codice": "p:P1", **_reg2["P1"]})
              == _CC.stesso_errore({"codice": "p:P2", **_reg2["P2"]}) == ("testo", "punteggiatura solo nel PDF: '.'")
              and rc1 == 0 and m1.get("voci") == ["p:P1"] and m1.get("messaggio", "").startswith("**Voce 1 di 2**" + A)
              and "Correzione proposta:" in m1.get("messaggio", "") and "sì a tutte" not in m1.get("messaggio", "")
              and rc2 == 0 and r2.get("registrate") == ["p:P1"]
              and "**Risposta:** sbagliato: «qui Poi» → «qui. Poi»" in scritto
              and rc3 == 0 and m3.get("voci") == ["p:P2"] and m3.get("messaggio", "").startswith("**Voce 2 di 2**" + A)
              and "Correzione proposta:" not in m3.get("messaggio", "x Correzione proposta:")
              and "sì a tutte" not in m3.get("messaggio", ""),
              str(_dalla_nota2) + o1[-900:] + o2[-400:] + o3[-700:])

# l'anteprima di una correzione che il programma non sa disegnare - il testo nuovo sta piu' volte nella riga nuova, e il
# tratto non si ritrova -: non entra, non ha impronta ne' comando di risposta, il messaggio non chiede un «sì» e non
# porta una «Correzione proposta:» vuota; rispondi --anteprima non registra, e leggi non applica niente
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "the teh end of the story"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": "P2", "pagina": "1", "md": "teh", "pdf": "the", "nota": "solo nel PDF: 'h'", "riga": "3", "tipo": "testo",
         "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "", "stato": "aperto"}])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P2]", "", "**Risposta:** ",
        ""]), encoding="utf-8")
    rc_a, o_a = lancia(lavoro, pdf, "--codice", "p:P2", "--testo", "the", azione="anteprima")
    a_nd = _json_di(o_a)
    # l'impronta che l'anteprima avrebbe, se entrasse: rispondi non la trova
    import hashlib as _hl  # noqa: E402
    imp_nd = _hl.sha256(A.join(["p:P2", "teh", "the"]).encode("utf-8")).hexdigest()[:12]
    rc_r, o_r = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "sbagliato", "--anteprima", imp_nd,
                       azione="rispondi")
    rc_l, o_l = lancia(lavoro, pdf, azione="leggi")
    p2 = next((r for r in leggi_csv(doc / "_raw" / "registro.csv") if r["id"] == "P2"), {})
    esito("un'anteprima che non sa disegnare la correzione non entra, non ha impronta ne' risposta, non chiede un «sì» "
          "e non mostra una correzione vuota; rispondi --anteprima non registra, e leggi non applica niente",
          rc_a == 0 and a_nd.get("entra") is False and a_nd.get("impronta") is None and a_nd.get("risposta") is None
          and a_nd.get("dopo_da_disegnare") == [] and "Rispondi «sì»" not in a_nd.get("messaggio", "")
          and "Correzione proposta:" not in a_nd.get("messaggio", "")
          and "non sa disegnarla" in a_nd.get("messaggio", "")
          and rc_r != 0 and "Niente scritto" in o_r
          and "**Risposta:** sbagliato" not in (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
          and p2.get("esito") == "" and p2.get("dopo") == "",
          o_a[-900:] + o_r[-300:] + o_l[-300:] + json.dumps(p2, ensure_ascii=False))

# rispondi --esito sbagliato --testo, la via che domande offre accanto al messaggio, passa dall'anteprima: una
# correzione che il programma non sa disegnare - il testo nuovo sta piu' volte nella riga nuova - non si scrive a nome
# della persona, che non l'ha vista; una che si disegna si scrive
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "the teh end of the story", "", "a hte end"]) + A,
                                  encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": md, "pdf": "the", "nota": "solo nel PDF: 'h'", "riga": str(riga),
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"} for k, (md, riga) in enumerate([("teh", 3), ("hte", 5)], 1)])
    (lavoro / "controllo-doc.md").write_text(A.join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P1]", "", "**Risposta:** ",
        "", "### A.2 — testo, pagina 1 [p:P2]", "", "**Risposta:** ", ""]), encoding="utf-8")
    d_v = _json_di(lancia(lavoro, pdf, azione="domande")[1])
    offerta = next((v["risposte"].get("È sbagliato, riscrivo il testo") for v in d_v.get("voci") or []
                    if v.get("codice") == "p:P1"), None) or []
    rc_n, o_n = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", "--testo", "the", azione="rispondi")
    rc_s, o_s = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "sbagliato", "--testo", "the", azione="rispondi")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc_l, o_l = lancia(lavoro, pdf, azione="leggi")
    reg_v = {r["id"]: r for r in leggi_csv(doc / "_raw" / "registro.csv")}
    esito("rispondi --testo, offerto da domande, rifiuta la correzione che il programma non sa disegnare e scrive "
          "quella che si disegna; leggi applica la sola seconda",
          "--testo" in offerta and rc_n != 0 and "non sa disegnarla" in o_n and "Niente scritto" in o_n
          and "### A.1 — testo, pagina 1 [p:P1]\n\n**Risposta:** \n" in scritto
          and rc_s == 0 and "**Risposta:** sbagliato: «hte» → «the»" in scritto and rc_l == 0
          and reg_v.get("P1", {}).get("esito") == "" and reg_v.get("P1", {}).get("dopo") == ""
          and (reg_v.get("P2", {}).get("esito"), reg_v.get("P2", {}).get("dopo")) == ("correggi", "the"),
          o_n[-400:] + o_s[-300:] + o_l[-300:] + json.dumps(reg_v, ensure_ascii=False)[-600:])
    # rispondi-pagina, come rispondi: la stessa correzione che il programma non sa disegnare, arrivata dalla pagina,
    # va fra le rifiutate e non si registra
    (lavoro / "risposte-nd.json").write_text(json.dumps([{"codice": "p:P1", "esito": "sbagliato", "testo": "the"}]),
                                             encoding="utf-8")
    rc_p, o_p = lancia(lavoro, pdf, "--file", str(lavoro / "risposte-nd.json"), azione="rispondi-pagina")
    scritto_p = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc_lp, o_lp = lancia(lavoro, pdf, azione="leggi")
    p1_p = next((r for r in leggi_csv(doc / "_raw" / "registro.csv") if r["id"] == "P1"), {})
    esito("rispondi-pagina rifiuta, come rispondi, una risposta «sbagliato» a un punto la cui correzione il programma "
          "non sa disegnare, e non la registra",
          rc_p != 0 and "rifiutate: 1" in o_p and "registrate: 0" in o_p and "p:P1: il programma non sa disegnarla" in o_p
          and "### A.1 — testo, pagina 1 [p:P1]\n\n**Risposta:** \n" in scritto_p
          and rc_lp == 0 and p1_p.get("esito") == "" and p1_p.get("dopo") == "",
          o_p[-600:] + o_lp[-300:] + json.dumps(p1_p, ensure_ascii=False))

print(f"PROVE DI CONTROLLO: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

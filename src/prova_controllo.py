#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di controllo.py leggi, rispondi, messaggio e risposta: che cosa diventa una risposta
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
verifica.py legge come decisione, che controllo.py ricopia e che devono restare le stesse. Le correzioni
proposte della parte D, chieste in chat dopo i punti aperti e registrate al «sì» con revisione.py. E con un
os.replace finto, che rifiuta la sostituzione del file del
controllo, che un rifiuto momentaneo si riprova e uno che dura lascia il file com'era. I due segni dei ritagli
del messaggio - il giallo sul tratto, la riga rossa sotto il carattere in dubbio - si provano con le librerie dei
PDF e delle immagini finte, su un'immagine che ha i suoi pixel: dove cade il giallo, dove il rosso, che l'inchiostro
resti nero sotto il giallo; e che un ritaglio che non si fa lo dica un AVVISO.
Gli apici e i pedici che la persona scrive a parole, «T[apice 4]»: che leggi li scriva in LaTeX in una formula e nel
testo con le tabelle di pdf2md.py, lette dal suo sorgente; che una scrittura che non si chiude si rifiuti in rispondi e
in leggi.
Le correzioni libere che il registro di un documento porta: il giro di pdf2md.py che le applica, con una libreria dei
PDF finta; e correggi, che ne ritira una, la lega a una voce del campione, o cambia la risposta di una voce da «errore» a
«ok»: l'anteprima che non scrive, la conferma che scrive, il rifiuto di una conferma senza la sua anteprima o a nome di un
altro.
La nota di un punto con un carattere che la tabella dei simboli non traduce: il punto a parole dice il codice e il
font, e il confronto delle lettere tace, perche' li' il testo del PDF non decide.
La risposta per numero a un messaggio di piu' voci, scritta come la scrive una persona, e a caso, dove nessuna voce prende un
«sì» che la persona non le ha dato; il simbolo scritto da solo a un carattere del PDF, che si registra e il messaggio dopo ripete.

Che cosa non prova: campione-libro, e prepara su un documento con punti, simboli o campione, che ritagliano il
PDF e vogliono pypdfium2; prepara su un documento senza voci gira senza, e la prova lo usa per vedere che un file
con risposte resta accanto.

Uso:  python -I prova_controllo.py        esce con 1 se una prova non passa
"""
import base64
import contextlib
import csv
import io
import json
import os
import random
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


def voci_della_sessione(r: dict) -> list[dict]:
    """Le voci da correggere con le parole della persona e il loro pezzo; la riga e il testo del PDF che ciascuna porta li'
    guarda prova_riscrivi.py."""
    return [{k: x.get(k) for k in ("codice", "parole", "pezzo")} for x in r.get("alla_sessione") or []]


def voci_da_chiedere(lavoro, pdf) -> dict[str, dict]:
    """Le voci del file del controllo che non hanno ancora una risposta, per codice, come il messaggio le legge; senza
    disegnare i ritagli."""
    sys.path.insert(0, str(QUI))
    import controllo
    d = controllo.Doc(pdf, None)
    d.file = lavoro / f"controllo-{d.dir.name}.md"
    return {v["codice"]: v for v in controllo.voci_da_chiedere(d, ritagli_di=set())}


def scrivi_libere(raw, *correzioni) -> list[str]:
    """Scrive il registro delle correzioni libere di un documento, _raw/correzioni-libere.json, nella forma in cui i
    documenti lo portano: di ogni correzione il prima, il dopo, le pagine e la frase da cercare. Rende i loro id."""
    righe = [{"id": f"libera-{n:012x}", "prima": prima, "dopo": dopo, "pagine": pagine, "cerca": cerca, "chi": "Prova",
              "quando": "2026-01-01", "prova": "la persona l'ha approvata vedendo il prima, il dopo e la pagina del PDF"}
             for n, (prima, dopo, pagine, cerca) in enumerate(correzioni, 1)]
    (raw / "correzioni-libere.json").write_text(json.dumps({"correzioni": righe}, ensure_ascii=False, indent=1),
                                                encoding="utf-8", newline="\n")
    return [x["id"] for x in righe]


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
        # la riga dell'uscita dice se la risposta e' entrata nel campione: «campione registrata» per un errore appena
        # scritto, «campione» per cio' che nessun file ha preso, che go.py fa sentire a chi ha lanciato
        etichetta = (("  campione registrata K1: " if esito_atteso == "errore" else "  campione K1: ") in out
                     and (esito_atteso == "errore" or "campione registrata" not in out)) if altre else True
        esito(nome, rc == 0 and riga.get("esito", "") == esito_atteso and riga.get("chi", "") == chi_atteso
              and f"da guardare: {altre}" in out and etichetta, f"uscita {rc}; riga {riga}; {out.strip()}")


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
    rc_d, out_d = lancia(lavoro, libro / "libro.pdf", "--nome", "02-due", azione="messaggio")
    try:
        chiesto = json.JSONDecoder().raw_decode(out_d[out_d.index("{"):])[0]
        domanda = chiesto["messaggio"] if chiesto["voci"] == ["s:F1 0041"] else ""
    except (ValueError, KeyError):
        domanda = ""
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
          and riga.get("conferma") == "ok",
          f"domanda {domanda!r}; {out_d[-300:]}; uscita {rc}; riga {riga}; {out.strip()[-400:]}")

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

# le voci da chiedere e rispondi: ogni voce porta la sola differenza, e la risposta la scrive il programma nel file, dove
# leggi la registra come ogni risposta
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
    voci = voci_da_chiedere(lavoro, pdf)
    p = {k: v["per_la_pagina"] for k, v in voci.items()}
    esito("ogni voce senza risposta porta il pezzo del .md, il punto e la proposta, e nessun campo che il messaggio non legge; il segno "
          "del ritaglio prende le sole differenze che la nota dichiara",
          list(voci) == ["p:P1", "p:P2", "s:F1 0041"] and all(set(x) == {"md", "proposta", "in_formula", "simbolo", "posto"} for x in p.values())
          and p["p:P1"]["md"] == "200 mm" and p["p:P1"]["simbolo"] == "Il punto: nel PDF «μ», nel .md «m»."
          and (p["p:P2"]["md"], p["p:P2"]["proposta"]) == ("DT represents", "ΔT represents")
          and controllo_segno == ["200 μm a er", "Qconduct=λA(Th-Ts)/d2"]
          and trattino == ("of radiation‐ conduction", "of radiation conduction")
          and attaccato == "200 mm"
          and all(isinstance(v.get("da_disegnare"), list) for v in voci.values()), str(p)[-900:])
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

# la parte D in chat: un punto aperto con la correzione composta dai giudici si chiede una volta sola, dopo i punti
# aperti, con il .md e la correzione come si leggono, e non in A; il «sì» della persona la approva, a nome di --chi,
# con revisione.py; senza il nome non si registra niente. prepara non mette il punto in A, la testa del file lo dice, e
# l'uscita conta la parte D a parte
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
    def _json_d(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    # prepara con i soli punti della parte D: un punto in A vorrebbe pypdfium2, per il ritaglio
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", CAMPI_PROP,
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"}])
    rc_p, out_p = lancia(lavoro, pdf, azione="prepara")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8") if rc_p == 0 else ""
    esito("prepara non mette in A un punto con la correzione dei giudici, la testa del file dice che si chiede in chat, "
          "e l'uscita lo conta a parte, «D 1»",
          rc_p == 0 and "(A 0, B 0, C 0, D 1)" in out_p and "[p:P2]" not in scritto
          and "Altri 1 punti hanno una correzione da confermare ancora senza risposta: non stanno in A, e si "
              "chiedono in chat" in scritto, out_p[-600:] + scritto[:600])
    # un punto aperto in A, nel file del controllo, prima della parte D
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P1", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the valve y z", "riga": "3",
         "prima": "y z", "dopo": "yz"},
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"}])
    controllo = lavoro / "controllo-doc.md"
    controllo.write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "",
        "### A.1 — testo, pagina 2 [p:P1]", "", "(per chi vuole il dettaglio: `y z` → `yz`)", "", "**Risposta:** ",
        ""]), encoding="utf-8")
    rc1, o1 = lancia(lavoro, pdf, azione="messaggio")
    m1 = _json_d(o1)
    lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    rc2, o2 = lancia(lavoro, pdf, azione="messaggio")
    m2 = _json_d(o2)
    esito("nel controllo in chat la correzione proposta viene dopo i punti aperti, da sola, con il .md e la correzione "
          "come si leggono, la domanda sul .md con la correzione e il «sì» da dire",
          rc1 == 0 and m1.get("voci") == ["p:P1"] and rc2 == 0 and len(m2.get("voci") or []) == 1
          and (m2.get("voci") or [""])[0].startswith("r:P2:")
          and "Il .md porta:\n\n«AB»\n\nLa correzione proposta lo cambia in:\n\n«A/B»\n\nCon la correzione il .md "
              "è corretto? Rispondi «sì»" in m2.get("messaggio", "")
          and m2.get("messaggio", "").endswith("Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta».")
          and "Voce 2 di 2" in m2.get("messaggio", ""), o1[-600:] + o2[-900:])
    rc3, o3 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì", "--chi", " ",
                     azione="risposta")
    reg3 = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    rc4, o4 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r4 = _json_d(o4)
    reg = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    rc5, o5 = lancia(lavoro, pdf, azione="messaggio")
    esito("il «sì» alla correzione proposta la registra subito, a nome di --chi, con revisione.py; senza il nome non si "
          "registra niente, e il messaggio resta da rispondere; poi il controllo e' finito, e il .md non cambia prima "
          "della verifica",
          rc3 != 0 and "serve --chi" in o3 and reg3["P2"]["esito"] == ""
          and rc4 == 0 and [c[:5] for c in r4.get("registrate") or []] == ["r:P2:"]
          and (reg["P2"]["esito"], reg["P2"]["dopo"], reg["P2"]["chi"]) == ("correggi", "A/B", "Prova")
          and rc5 == 0 and _json_d(o5).get("messaggio", "x") is None
          and (cart / "testo.md").read_bytes() == md_prima, o3[-300:] + o4[-600:] + o5[-300:] + str(reg))

# un punto con la proposta dei giudici sta fuori da A solo finche' la sua voce D e' senza risposta: se la persona dice
# in chat che cosa non va, le sue parole si registrano come descrizione, il punto resta aperto e torna in A al controllo
# dopo, come ogni punto aperto, e prepara non lo conta piu' fra quelli della parte D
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

    def in_d():
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LAVORO=str(lavoro))
        r = subprocess.run([sys.executable, "-I", "-B", "-c", CON_LA_REVISIONE, str(QUI), str(pdf)], capture_output=True,
                           env=env)
        return next((x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("IN D")), "")

    def _json_d(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    rc_p1, out_p1 = lancia(lavoro, pdf, azione="prepara")
    # il file del controllo porta il punto in A, come un file scritto prima: finche' la voce D e' senza risposta non
    # si chiede li'
    (lavoro / "controllo-doc.md").write_text("\n".join([
        "# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 2 [p:P2]", "", "**Risposta:** ", ""]),
        encoding="utf-8")
    m1 = _json_d(lancia(lavoro, pdf, azione="messaggio")[1])
    prima = in_d()
    r1 = _json_d(lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "no, il .md porta un'altra "
                         "parola", azione="risposta")[1])
    codice_d = (m1.get("voci") or ["r:P2:x"])[0]
    rc_e, o_e = lancia(lavoro, pdf, "--codice", codice_d, "--esito", "corretto", azione="rispondi")
    rc_d, o_d = lancia(lavoro, pdf, "--codice", codice_d, "--esito", "descritto", "--testo", "nel PDF c'è X", "--chi",
                       " ", azione="rispondi")
    rc_r, out_r = lancia(lavoro, pdf, "--codice", codice_d, "--esito", "descritto", "--testo", "nel PDF c'è X",
                         azione="rispondi")
    reg = {r["id"]: r for r in leggi_csv(cart / "_raw" / "registro.csv")}
    m2 = _json_d(lancia(lavoro, pdf, azione="messaggio")[1])
    esito("in chat una correzione proposta a cui la persona dice che cosa non va va alla sessione con le sue parole; "
          "rispondi le registra come descrizione, a nome di --chi, e non accetta altri esiti; il punto resta aperto, "
          "e al controllo dopo torna in A, e prepara non lo conta piu' fra i punti della parte D",
          rc_p1 == 0 and "(A 0, B 0, C 0, D 1)" in out_p1 and codice_d.startswith("r:P2:") and prima == "IN D ['P2']"
          and [x.get("codice") for x in r1.get("alla_sessione") or []] == [codice_d]
          and rc_e != 0 and "--esito descritto" in o_e and rc_d != 0 and "serve --chi" in o_d
          and rc_r == 0 and reg["P2"]["esito"] == "" and "nel PDF c'è X" in reg["P2"]["commento"]
          and m2.get("voci") == ["p:P2"] and in_d() == "IN D []",
          out_p1[-300:] + str(r1)[:400] + o_e[-200:] + o_d[-200:] + out_r[-400:] + str(m2)[:300])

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


out = {"errori": errori.getvalue(), "voci": {}, "posti": {
    "μ": px_di("μ"), "pezzo": px_di("200 μm after"), "μm": px_di("μm"), "frase": px_di("the wall thickness δ is small"),
    "giudici": px_di("wall thickness"),
    "base": (PG.cy[0] + PG.alt[0] / 2) * H, "coda": CODA}}
for v in voci:
    out["voci"][v["codice"]] = {"ritaglio": Path(v["ritaglio"]).name if v["ritaglio"] else None,
                                "simbolo": v["per_la_pagina"].get("simbolo"),
                                "md": v["per_la_pagina"].get("md"),
                                "misura": misura(Path(v["ritaglio"]).name) if v["ritaglio"] else None}
# il file del controllo come prepara lo scrive, per la voce dei giudici: si rifa' per ultimo, perche' riscrive il file
# che le voci di sopra hanno letto
if QUANDO == "normale":
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            C.prepara(d)
        out["prepara"] = [b for b in d.file.read_text(encoding="utf-8").split("### ") if "[c:K2]" in b][:1]
    except Exception as e:
        out["prepara"] = [f"SOLLEVA {type(e).__name__}: {e}"]
# il messaggio che mostra la voce alla persona, in chat
if QUANDO == "spezzata":
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        C.messaggio_controllo(d)
    out["messaggio"] = json.loads(buf.getvalue())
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
      and dentro(a.get("x_gialli"), posti.get("pezzo"), 4) and voci["p:P1"]["md"] == "200 mm after"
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
esito("la voce porta i caratteri del punto, e con i ritagli fatti non c'e' nessun avviso",
      voci.get("p:P1", {}).get("simbolo") == "Il punto: nel PDF «μ», nel .md «m»." and "AVVISO" not in visto.get("errori", "x"),
      tutto[-1500:])
g = voci.get("c:K2") or {}
esito("una chiusura dei giudici del campione arriva alla persona con il ritaglio e il testo che la taratura fa "
      "per la stessa cosa: il giallo sul pezzo allargato a parole intere, nel posto del punto; se la riga del registro "
      "del punto non c'e' piu', la voce cade sulla frase cercata nella pagina",
      g.get("ritaglio") == "K2-zona.png" and g.get("md") == "wall thickness"
      and dentro((g.get("misura") or {}).get("x_gialli"), posti.get("giudici"), 4)
      and dentro(posti.get("giudici"), (g.get("misura") or {}).get("x_gialli"), 4)
      and (voci.get("c:K3") or {}).get("ritaglio") == "K3-zona.png" and voci["c:K3"]["misura"]["gialli"] > 0,
      str({k: (voci.get(k) or {}) for k in ("c:K2", "c:K3")}) + str(posti.get("giudici")) + tutto[-1200:])
p_k2 = "".join(visto.get("prepara") or [])
esito("nel file del controllo una chiusura dei giudici non si cerca sulle sue poche parole: resta il ritaglio della "
      "verifica, senza il giallo, e la riga lo dice",
      "cerca nel ritaglio il testo qui sotto" in p_k2 and "campione-ritagli/K2.png" in p_k2 and "K2-rosso" not in p_k2,
      p_k2 + tutto[-800:])

# una formula del campione non si cerca sulle sue lettere, che una formula vicina porta uguali: il ritaglio e' quello
# della verifica, e se manca la pagina intera, senza giallo
_f_con, _t_con = con_i_segni("formula")
_f_senza, _t_senza = con_i_segni("formula-senza")
_k4, _k4s = (_f_con.get("voci") or {}).get("c:K4") or {}, (_f_senza.get("voci") or {}).get("c:K4") or {}
esito("una formula del campione arriva alla persona con il ritaglio della verifica e non con una zona cercata sulle sue "
      "lettere, anche quando la pagina le porta in un altro posto; se il ritaglio della verifica manca, con la pagina "
      "intera senza giallo",
      _k4.get("ritaglio") == "K4.png"
      and _k4s.get("ritaglio") == "K4-zona.png" and (_k4s.get("misura") or {}).get("gialli") == 0
      and "AVVISO" not in _f_con.get("errori", "x") and "AVVISO" not in _f_senza.get("errori", "x"),
      str(_k4) + str(_k4s) + _t_con[-800:] + _t_senza[-800:])

visto, tutto = con_i_segni("solleva")
voci = visto.get("voci", {})
esito("un ritaglia che solleva da' l'AVVISO con la voce e l'errore, e la voce mostra il ritaglio del file del controllo, se c'e', "
      "senza il segno sul punto",
      "AVVISO - A.1: il ritaglio con i segni non si e' fatto (RuntimeError: ritaglio rotto per prova)" in visto.get("errori", "")
      and "AVVISO - C.1:" in visto.get("errori", "")
      and voci.get("p:P1", {}).get("ritaglio") == "P1-rosso.png" and voci.get("c:K1", {"ritaglio": ""})["ritaglio"] is None, tutto[-1500:])

# una frase del campione spezzata fra due pagine non si ritrova su nessuna pagina sola: la persona vede il ritaglio della
# verifica, campione-ritagli/<id>.png, di due pezzi, come nel file scritto da prepara, e non la pagina intera senza segni
visto, tutto = con_i_segni("spezzata")
k1 = (visto.get("voci") or {}).get("c:K1") or {}
m_k1 = visto.get("messaggio") or {}
esito("una frase del campione che non si ritrova su una pagina sola mostra il ritaglio della verifica, di due pezzi, "
      "nel messaggio in chat",
      k1.get("ritaglio") == "K1.png"
      and m_k1.get("voci") == ["c:K1"]
      and [(Path(x).parent.name, Path(x).name) for x in m_k1.get("ritagli") or []] == [("campione-ritagli", "K1.png")],
      str(k1) + str(m_k1.get("ritagli")) + tutto[-1500:])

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

# Gli apici e i pedici scritti a parole, nella forma con cui le domande li dicono: «fins.[apice 14–16]», «Q[pedice c]»,
# «T[apice 4]». leggi li scrive nella forma del .md - in LaTeX in una formula, nel testo come pdf2md.py -. Una
# scrittura che non si chiude si rifiuta, in rispondi e in leggi, e non arriva al registro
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
    dati_risposte = [("p:P1", "fins.[apice 14-16]"), ("p:P2", "Q[pedice c]"), ("p:P3", "T[apice 4]"),
                     ("p:P4", "fins.[apice 20–22"), ("p:P5", "Q[pedice c]")]
    usciti = {c: lancia(lavoro, pdf, "--codice", c, "--esito", "sbagliato", "--testo", x, azione="rispondi")
              for c, x in dati_risposte}
    out = "".join(o for _, o in usciti.values())
    scritto = controllo.read_text(encoding="utf-8")
    esito("rispondi scrive nel file gli apici e i pedici a parole come la persona li ha scritti, e rifiuta con il "
          "messaggio quello che non si chiude",
          [c for c, (rc_x, _) in usciti.items() if rc_x == 0] == ["p:P1", "p:P2", "p:P3", "p:P5"]
          and "p:P4: «[apice 20–22» non si chiude: manca la «]» in fondo. Niente scritto" in usciti["p:P4"][1]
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
    frase = _C.frase_del_segno("posti", {"prima": "There are no con icts", "dopo": "There are no conflicts"})
    esito("il segno prende la scatola del punto da _zone.json della verifica, solo della sua pagina; e la frase dei "
          "piu' posti dice che il programma non sceglie",
          scatole == [(0.1, 0.32, 0.9, 0.34), None, None] and rotta is None
          and frase == "Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché «con icts» "
                       "(nella correzione «conflicts») compare più volte nel tratto e il programma non sa quale sia il "
                       "punto: guarda quella della riga del .md.", f"{scatole} {rotta} {frase}")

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
# la pagina, perche' una testata o un piede si riconoscono dal posto; senza la scatola del punto, la pagina intera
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
    esiti.append([come, out.name, out.is_file()])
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
      "la pagina, o la pagina intera senza la scatola",
      isinstance(visto, dict) and [e[0] for e in visto["esiti"]] == ["sopra", "sotto", "pagina"]
      and visto["tagli"] == [[0, 0, 600, 400], [0, 400, 600, 800]] and all(e[2] for e in visto["esiti"])
      and visto["esiti"][0][1] == "SU-segno.png",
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
# del PDF resta da guardare; leggi stampa le descrizioni del giro. Al giro dopo la voce del punto porta la descrizione fra
# i suoi avvisi. rispondi rifiuta una descrizione senza parole.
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

# al giro dopo: il punto torna con la descrizione fra gli avvisi della voce, e il messaggio la mostra
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    gia = "problema descritto da Prova il 2026-12-08: " + DESCRIZIONE + " · annullato da Altra il 2026-01-01: x"
    doc, pdf = doc_descritto(lavoro, commento=gia)
    p = {k: v["per_la_pagina"] for k, v in voci_da_chiedere(lavoro, pdf).items()}
    esito("al giro dopo la voce del punto descritto porta la descrizione fra i suoi avvisi; le altre voci no",
          set(p) == {"p:P1", "s:F1 0041", "c:K1"}
          and p["p:P1"].get("avvisi") == ["Già detto: problema descritto da Prova il 2026-12-08: " + DESCRIZIONE]
          and "avvisi" not in p["s:F1 0041"] and "avvisi" not in p["c:K1"], str(p)[-600:])
    detti = []
    for senza_pdf in (False, True):
        if senza_pdf:
            pdf.unlink()
        rc, out = lancia(lavoro, pdf, azione="messaggio")
        try:
            detti.append((rc, json.JSONDecoder().raw_decode(out[out.index("{"):])[0], "AVVISO - non c'e' il PDF" in out))
        except ValueError:
            detti.append((rc, {}, out[-300:]))
    esito("il messaggio di un punto gia' descritto dice alla persona che cosa ne aveva detto; senza il PDF il messaggio c'e' lo "
          "stesso, e un AVVISO dice che i ritagli non si rifanno",
          all(rc == 0 and m.get("voci") == ["p:P1"] and m["messaggio"].count("Già detto: problema descritto da Prova il 2026-12-08: " + DESCRIZIONE) == 1
              for rc, m, _ in detti) and [x for *_, x in detti] == [False, True], str(detti)[-900:])
# rispondi porta una descrizione nel file, e la rifiuta senza parole
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc, pdf = doc_descritto(lavoro)
    rc, out = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "descritto", "--testo", DESCRIZIONE, azione="rispondi")
    rc_s, out_s = lancia(lavoro, pdf, "--codice", "s:F1 0041", "--esito", "descritto", "--testo", " ",
                         azione="rispondi")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("rispondi scrive nel file la descrizione, e rifiuta una «descritto» senza parole",
          rc == 0 and rc_s != 0 and "porta le parole della persona" in out_s
          and "**Risposta:** descritto: " + DESCRIZIONE in scritto, out[-600:] + out_s[-300:])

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
# mescola testo e formule solo se il testo nuovo e' gia' nella forma del .md; l'anteprima di un punto dice che cosa
# entrera'
def carica_controllo():
    """controllo.py, con la verifica caricata: e' lei che cerca nel .md il pezzo di un punto. Dove pypdfium2 manca una libreria
    finta basta a importarla, e si toglie subito, perche' chi apre un PDF cerchi la vera."""
    sys.path.insert(0, str(QUI))
    try:
        import pypdfium2  # noqa: F401
    except ImportError:
        import types

        class Finto(types.ModuleType):
            def __getattr__(self, nome):
                return 0
        finti = ("pypdfium2", "pypdfium2.raw")
        sys.modules.update({k: Finto(k) for k in finti})
        import verifica  # noqa: F401
        for k in finti:
            del sys.modules[k]
    import controllo
    return controllo


_CC = carica_controllo()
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
_SPAZIATA = r"7\ \mathrm{k_{a}\ k_{b}}^{-1}"
_segnate = [_CC._segno_nel_latex(_SPAZIATA, 2, len(_SPAZIATA)), _CC._segno_nel_latex(r"5\,\mathrm{K}", 2, 13), _CC._segno_nel_latex(r"5\%", 2, 3),
            _CC._segno_nel_latex(r"a\ b", 0, 2), _CC._segno_nel_latex(r"a\\b", 2, 4)]
esito("un cambio che comincia o finisce in mezzo a un comando di un segno solo, «\\ », «\\,» o «\\%», ne colora anche la barra: staccata, davanti al "
      "colore farebbe un a capo e il LaTeX si leggerebbe com'e' scritto; un a capo vero tagliato a meta' non si colora",
      _segnate == [r"7\textcolor{#c8102e}{\ \mathrm{k_{a}\ k_{b}}^{-1}}", r"5\textcolor{#c8102e}{\,\mathrm{K}}", r"5\textcolor{#c8102e}{\%}",
                   r"\textcolor{#c8102e}{a\ }b", None]
      and not any("\\\\textcolor" in r for r in _CC.da_disegnare(_CC.tratto_leggibile("up to $" + _SPAZIATA + "$ at noon", _SPAZIATA[2:]) or {"pezzi": []})),
      str(_segnate))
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

# dall'inizio alla fine, su un documento con una riga mista: l'anteprima dice che cosa entrera' e da' le righe da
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
    _dm = _CC.Doc(pdf, None)
    a1 = _CC.anteprima_di(_dm, "p:P1", giusto)
    b1 = _CC.anteprima_di(_dm, "p:P1", "h, and h[pedice m]). Although the")
    esito("l'anteprima di un punto: con il testo nella forma del .md la correzione entra, e le righe da disegnare segnano in "
          "rosso il solo punto; con il testo a parole non entra, dice perche' e non ha impronta",
          a1.get("entra") is True and a1.get("si_vede") is True and a1.get("prima") == PEZZO_MISTO
          and a1.get("dopo") == giusto and bool(a1.get("impronta"))
          and any(r"\textcolor{#c8102e}{\textbf{.}}" in r for r in a1.get("dopo_da_disegnare", []))
          and b1.get("entra") is False and "«$»" in b1.get("perche", "") and b1.get("impronta") is None,
          str(a1)[-700:] + str(b1)[-400:])
    # il «sì» a una correzione proposta ne registra il testo dall'anteprima mostrata: lo rende la sola impronta sua, alla
    # sua voce, e finche' il pezzo del .md e' quello
    _CC.salva_anteprima(_dm, a1)
    resi = [_CC.testo_dell_anteprima(_dm, codice, i) for codice, i in (
        ("p:P1", a1["impronta"]), ("p:P1", "000000000000"), ("p:P9", a1["impronta"]))]
    (doc / "testo.md").write_text("# T" + A + A + RIGA_MISTA.replace("Although the", "Though the") + A, encoding="utf-8")
    resi.append(_CC.testo_dell_anteprima(_dm, "p:P1", a1["impronta"]))
    (doc / "testo.md").write_text("# T" + A + A + RIGA_MISTA + A, encoding="utf-8")
    esito("il testo di un'anteprima mostrata torna alla sua impronta; con un'impronta che nessuna anteprima ha scritto, per "
          "un'altra voce, o con il pezzo del .md cambiato dopo, non torna niente, con il perche'",
          resi[0] == (giusto, "") and all(x is None for x, _ in resi[1:])
          and "nessuna anteprima con l'impronta 000000000000" in resi[1][1] and "e' della voce p:P1" in resi[2][1]
          and "e' cambiato dopo l'anteprima" in resi[3][1], str(resi))
    (lavoro / "testo.txt").write_text(giusto, encoding="utf-8")
    r_ = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", "--file", str(lavoro / "testo.txt"),
                azione="rispondi")
    rc, out = lancia(lavoro, pdf, azione="leggi")
    p1 = leggi_csv(doc / "_raw" / "registro.csv")[0]
    esito("rispondi e leggi: il testo nuovo di un pezzo misto, letto da un file con le barre rovesciate intatte, entra nel "
          "registro come correzione a nome della persona, con il prima e il dopo dell'anteprima",
          r_[0] == 0 and rc == 0 and "da guardare: 0" in out
          and (p1["esito"], p1["chi"], p1["prima"], p1["dopo"]) == ("correggi", "Prova", a1["prima"], a1["dopo"]),
          r_[1][-300:] + out[-600:] + str(p1))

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
# altra voce da sola; la risposta della persona la legge il programma, che registra i «sì» - a un gruppo, a tutte le voci
# o a quelle che la risposta nomina con il loro numero - e rimanda alla sessione il resto, con le parole com'erano; ogni
# messaggio resta nella traccia, per il controllo di domani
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
_DOMANDA_GRUPPO = "Il .md è corretto in tutte queste voci? "
_RIGA_GRUPPO = ("Rispondi «sì a tutte», che le chiude tutte, oppure per numero, per esempio «1: sì 2: manca la virgola»: i «sì» si "
                "registrano, quelle che non vanno le correggo e te le rimostro una per una, e quelle che non nomini te le richiedo.")


esito("la risposta della persona, voce per voce: «sì» e «sì a tutte» valgono per ogni voce, «salta» per nessuna; con i "
      "numeri in testa ai pezzi ogni pezzo vale per la sua voce, e «2:ok» e' un sì anche dopo un pezzo che porta "
      "parole, come «1:Nel .MD manca il punto dopo \")\", prima di Althought / 2:ok»; una voce che la "
      "risposta non nomina si richiede; il resto lo traduce la sessione",
      _RL("sì a tutte", 3) == {1: ("si'", ""), 2: ("si'", ""), 3: ("si'", "")}
      and _RL("Si.", 1) == {1: ("si'", "")} and _RL("salta", 2) == {1: ("salta", ""), 2: ("salta", "")}
      and _RL('1:Nel .MD manca il punto dopo ")", prima di Althought / 2:ok', 2)
      == {1: ("parole", 'Nel .MD manca il punto dopo ")", prima di Althought'), 2: ("si'", "")}
      and _RL("1) salta 3: manca la virgola dopo lo 0", 3)
      == {1: ("salta", ""), 2: ("richiedi", ""), 3: ("parole", "manca la virgola dopo lo 0")}
      and _RL("la 2 no, manca la virgola", 3) == {1: ("richiedi", ""), 2: ("parole", "la 2 no, manca la virgola"),
                                                    3: ("richiedi", "")}
      and _RL("manca il punto", 1) == {1: ("parole", "manca il punto")}
      and _RL("manca la virgola dopo lo 0 finale.", 1) == {1: ("parole", "manca la virgola dopo lo 0 finale.")},
      str(_RL('1:Nel .MD manca il punto dopo ")", prima di Althought / 2:ok', 2)))
# ogni numero vale per la sua voce, sulla stessa riga o a capo, con un segno dopo il numero o senza: un «sì» e' della voce che ha
# il suo numero, e una voce descritta ha le sole parole sue. Di ogni forma gli esiti, voce per voce
_SI, _NIENTE = ("si'", ""), ("richiedi", "")
_DID = "credo che il problema sia che si tratta di didascalie"
_PER_NUMERO = {
    **{x: (_SI, _SI) for x in ("1:si 2:si", "1 si, 2 si", "1 si 2 si", "1: ok 2: ok", "1) sì 2) sì", "(1) sì (2) sì", "1-si 2-si", "1. Sì. 2. Sì.",
                               "1. sì" + A + "2. sì", "1 sì" + A + "2 sì", "1 e 2 sì", "1-2: ok", "la 1 sì e la 2 sì", "1: è giusto 2: va bene",
                               "- 1: sì" + A + "- 2: sì", "1:sì" + A + "2:sì" + A + "grazie")},
    "1:si 2:zero 3:si": (_SI, "zero", _SI), "1 si 2 zero 3 si": (_SI, "zero", _SI), "1 si" + A + "2 zero" + A + "3 si": (_SI, "zero", _SI),
    "1:si 2:0 3:si": (_SI, "0", _SI), "1:si 2:zero, non o 3:si": (_SI, "zero, non o", _SI), "1:si 2:in apice 3:si": (_SI, "in apice", _SI),
    "1-3 sì": (_SI, _SI, _SI), "1, 2 e 3 sì": (_SI, _SI, _SI), "1 e 3 sì, 2 no": (_SI, "no", _SI), "la 1 sì, ma la 2 no, la 3 sì": (_SI, "no", _SI),
    "1: sì, 2: salta, 3: sì": (_SI, ("salta", ""), _SI), "1: manca la virgola 2: ok 3: no": ("manca la virgola", _SI, "no"),
    "la 3 no. 1: ok / 2: ok": (_SI, _SI, "no."), "1 e 2: ok, la 3 no": (_SI, _SI, "no"), "la 2 va bene, la 3 no": (_NIENTE, _SI, "no"),
    "1 e 2:si 3 e 4: " + _DID: (_SI, _SI, _DID, _DID), "2:si 3 e 4: " + _DID: (_NIENTE, _SI, _DID, _DID),
    "1:si": (_SI,), "1 ok": (_SI,), "1: manca la virgola": ("manca la virgola",)}
_letti_n = {x: _RL(x, len(attesi)) for x, attesi in _PER_NUMERO.items()}
esito("ogni numero vale per la sua voce, su una riga sola o a capo, con i due punti, la parentesi, il punto, il trattino o niente dopo il "
      "numero, con un elenco o con un intervallo: «1:si 2:zero 3:si» sono due «sì», e la 2 ha la parola «zero»; anche in un messaggio di una "
      "voce sola",
      all(_letti_n[x] == {k: e if isinstance(e, tuple) else ("parole", e) for k, e in enumerate(attesi, 1)} for x, attesi in _PER_NUMERO.items()),
      str({x: _letti_n[x] for x, attesi in _PER_NUMERO.items()
           if _letti_n[x] != {k: e if isinstance(e, tuple) else ("parole", e) for k, e in enumerate(attesi, 1)}}))
# un numero delle parole non e' una voce, e una voce non prende un «sì» che la persona non le ha dato: la cifra stampata, un indice,
# il numero di una formula, quello che appartiene alla parola che ha davanti, i numeri di fila, che possono dire «alla 1 si legge 2»
_CIFRE = {"manca 2 dopo la virgola": 3, "$x_1$": 2, "il 2 va in pedice": 3, "manca la virgola nella 2. ok il resto": 3, "1: manca 2 dopo la virgola": 2,
          "1: è 2: ok": 2, "1: ok, manca la virgola nella 2. ok": 3, "1 2 3 sì": 3, "2 1" + A + "3 sì, come la 4": 4, "1: sì, come la 3": 3, "x 1: sì 2: no": 2,
          "1: sì 1: no": 2, "5: sì": 3, "1: ok, 5 no": 3}
_letti_c = {x: _RL(x, n) for x, n in _CIFRE.items()}
esito("un numero che fa parte delle parole non e' una voce: «manca 2 dopo la virgola» e «$x_1$» sono parole di tutte; e dove non si sa con certezza a "
      "quale voce va un «sì» nessuna lo prende",
      all("si'" not in [e[0] for e in x.values()] for x in _letti_c.values())
      and all(set(_letti_c[x].values()) == {("parole", x)} for x in ("manca 2 dopo la virgola", "$x_1$", "il 2 va in pedice", "5: sì"))
      and _letti_c["1: manca 2 dopo la virgola"] == {1: ("parole", "manca 2 dopo la virgola"), 2: _NIENTE}
      and _RL("1: sì, 2: manca 3 dopo la virgola, 3: sì", 3) == {1: _SI, 2: ("parole", "manca 3 dopo la virgola"), 3: _SI}
      and _RL("1:si 2:$x_{3}$ 3:si", 3) == {1: _SI, 2: ("parole", "$x_{3}$"), 3: _SI}
      and _RL("1: ok 2: manca 1.62 qui", 2) == {1: _SI, 2: ("parole", "manca 1.62 qui")}
      and _RL("1: ok 2: 2-propanolo", 2) == {1: _SI, 2: ("parole", "2-propanolo")}
      and _RL("1: ok 2: la pagina stampa (3) 3: ok", 3) == {1: _SI, 2: ("parole", "la pagina stampa (3)"), 3: _SI}, str(_letti_c))
# su risposte a caso, di cui si sa che cosa la persona dice di ogni voce, nessun «sì» che non ha dato
_caso, _falsi, _dati, _presi = random.Random(11), [], 0, 0
for _ in range(6000):
    _n = _caso.randint(2, 5)
    _stile, _fra = _caso.choice(("{}:", "{}: ", "{}) ", "{}. ", "{} ", "{} - ", "la {} ", "voce {}: ")), _caso.choice((" ", ", ", "; ", " / ", A, " e "))
    _vere = {k: _caso.choice(("sì", "si", "ok", "Sì.", "va bene", "giusta") * 3 + (
        "zero", "0", "1", "2", "manca la virgola", "manca 2 dopo la virgola", "$x_1$", "$D_{2}$", "è una l, non un 1", "in apice", "no", "r_0 / z_0", "il 2 va in pedice",
        "10^{-3}", "1.62", "2-propanolo", "la pagina stampa (3)", "δ", "manca", "sì, ma in corsivo", "zero, non o", "una i", "manca il trattino fra 1 e 2",
        "è nella riga 3", "come nella formula 2", "manca l'ultima virgola", "la prima parentesi è tonda", "mancano tutte le virgole", "salta", "")) for k in range(1, _n + 1)}
    _detta = _fra.join(_stile.format(k) + x for k, x in _vere.items() if x)
    _letta = _RL(_detta, _n) if _detta else {}
    _falsi += [(_detta, k) for k, e in _letta.items() if e == _SI and not _CC.e_ok(_vere[k])]
    _dati += sum(_CC.e_ok(x) for x in _vere.values() if x)
    _presi += sum(e == _SI for e in _letta.values())
esito("su seimila risposte per numero a caso nessuna voce prende un «sì» che la persona non le ha dato, e quasi tutti quelli che ha dato si leggono",
      not _falsi and _presi > 0.8 * _dati, (_falsi[:5], _presi, _dati))
# una frase che parla anche delle voci che non nomina, a parole o con un ordinale, dice di loro qualcosa che la lettura
# non sa, e la sessione si': le voci non nominate hanno le parole intere. Dove nessuna parola parla di loro si richiedono
_altre = {t: _RL(t, 3) for t in ("le altre no, la 2 sì", "tutte sbagliate tranne la 2", "sbagliate tutte salvo la 2",
                                 "il resto va bene, la 2 no", "manca la virgola nella 2", "2: no, tutte le altre sbagliate")}
esito("una frase che parla delle voci che non nomina non da' «sì» a quelle voci: hanno le parole intere, e si richiedono solo se "
      "nessuna parola parla di loro; «2 no» da' le parole alla 2 e «1: ok» il «sì» detto alla 1",
      all(x[1] == x[3] == (_NIENTE if t == "manca la virgola nella 2" else ("parole", t)) and x[2][0] == "parole" for t, x in _altre.items())
      and _RL("2 no", 3) == {1: _NIENTE, 2: ("parole", "2 no"), 3: _NIENTE}
      and _RL("1: ok 2: manca la virgola", 3) == {1: _SI, 2: ("parole", "manca la virgola"), 3: _NIENTE},
      str(_altre))
# una voce che la risposta non nomina non prende mai «sì» per difetto, anche nella forma piu' pulita: la frase puo'
# parlarne senza il suo numero
_mai = {t: _RL(t, 3) for t in ("2 no, come quella sopra", "2: no come la precedente", "la 2 no, manca la virgola")}
esito("una voce che la risposta non nomina non prende mai un «sì», in nessuna forma: di «2 no, come quella sopra» e «2: no "
      "come la precedente» ha le parole, e dopo «la 2 no, manca la virgola» si richiede",
      all(x[1] == x[3] == (_NIENTE if "virgola" in t else ("parole", t)) and x[2][0] == "parole" for t, x in _mai.items()),
      str(_mai))
# una voce nominata con il suo ordinale, o con un altro numero, e' una voce di cui la frase dice qualcosa: un «sì» detto a un'altra
# nella stessa risposta non e' certo, e si chiede
_ordinali = [_RL("la 2 no, è sbagliata come la prima", 3), _RL("1: ok 2: no, come la terza", 3),
             _RL("2 no, like the first one", 3), _RL("la 2 no, come la 3", 3)]
_T_ORD = "1: ok 2: no, come la terza"
esito("una risposta che parla di un'altra voce con il suo ordinale o con il suo numero non da' «sì» a nessuna: hanno le parole intere, anche "
      "quella che ha il suo «ok»",
      _ordinali[0][1] == _ordinali[0][3] == ("parole", "la 2 no, è sbagliata come la prima")
      and _ordinali[1] == {1: ("parole", _T_ORD), 2: ("parole", "no, come la terza"), 3: ("parole", _T_ORD)}
      and _ordinali[2][1] == _ordinali[2][3] == ("parole", "2 no, like the first one")
      and "si'" not in [e[0] for e in _ordinali[3].values()],
      str(_ordinali))
# «ultima», «prima», «stesso» detti di un segno della pagina non parlano di un'altra voce: gli altri «sì» restano, e le voci taciute si richiedono
_SEGNI_DETTI = ("manca l'ultima virgola", "manca la prima virgola", "manca la seconda parentesi", "manca lo stesso segno", "mancano tutte le virgole", "le ultime due cifre sono in apice",
                "the last comma is missing")
_detti = {x: _RL(f"1: sì 2: {x} 3: sì", 4) for x in _SEGNI_DETTI}
_non_detti = {x: _RL(f"1: sì 2: {x} 3: sì", 3) for x in ("manca l'ultima virgola della prima", "come l'ultima", "stesso errore della prima", "manca la virgola, e anche nelle altre")}
esito("una risposta che dice quale segno, «manca l'ultima virgola», registra i «sì» delle altre voci e richiede quelle che non nomina; se parla anche di un'altra voce no",
      all(x == {1: _SI, 2: ("parole", t), 3: _SI, 4: _NIENTE} for t, x in _detti.items()) and all(_SI not in x.values() for x in _non_detti.values())
      and _RL("2: manca la prima virgola", 5) == {k: ("parole", "manca la prima virgola") if k == 2 else _NIENTE for k in range(1, 6)}, (_detti, _non_detti))
# una voce nominata fuori dalla testa del suo pezzo - dentro le parole di un altro pezzo, o in testa a un secondo pezzo - ha le parole
# intere, e cosi' un «sì» della stessa risposta, che non e' piu' certo; e con parole prima del primo numero la risposta non si divide
_T_NOM = ("1: ok / 2: ok / 3: ok, ma anche la 1 va vista", "1: no / 1: ok", "sì, ma non la 3 / 1: ok")
_nom = [_RL(t, 3) for t in _T_NOM]
esito("una voce nominata dentro le parole di un pezzo, prima del primo numero o in testa a due pezzi ha le parole "
      "intere della risposta; nessun'altra prende «sì»",
      _nom[0] == {1: ("parole", _T_NOM[0]), 2: ("parole", _T_NOM[0]), 3: ("parole", "ok, ma anche la 1 va vista")}
      and _nom[1] == {1: ("parole", _T_NOM[1]), 2: _NIENTE, 3: _NIENTE}
      and _nom[2] == {1: ("parole", _T_NOM[2]), 2: _NIENTE, 3: ("parole", _T_NOM[2])}, str(_nom))
# un «sì» si registra da solo se le parole intorno non chiedono e non descrivono niente: l'elenco e' di quelle ammesse, e una parola che
# non c'e' manda la risposta alla sessione. «ok, correggilo» preso per «il .md è giusto» chiuderebbe l'errore che la persona ha chiesto di
# correggere
_NETTI = ("sì", "SI.", "si’", "Ok!", "`ok`.", "va bene", "va bene, grazie", "sì, va bene", "ok, va bene così", "perfetto", "Perfetto, grazie!", "così è giusto", "cosi va bene",
          "è giusto", "è corretto così", "ok grazie", "confermo", "sì, confermo", "tutto giusto", "sono tutte giuste", "tutte bene", "Sì. Va bene.", "sì a tutte", "ok per tutte",
          "si a tutto", "Sì a tutto.", "ok per tutto")
_ALTRO = ("ok, correggilo", "sì, metti la virgola", "ok, è un pedice", "sì, vale il PDF", "sì, togli la virgola", "sì, l in pedice", "sì, stesso caso", "sì, è greca",
          "ok, delta minuscolo", "sì?", "ok?", "sì, no", "non va bene", "va corretto", "sì, va corretta", "bene, correggi", "sì, è la velocità", "è giusto il PDF", "ok 2", "sì, forse",
          "così", "grazie", "tutto", "a tutti i costi", "a tutto", "sì a tutto il resto", "ok fallo", "sì, 12;13", "no", "")
esito("un «sì» vale da solo e con le poche parole che non dicono altro: " + ", ".join(f"«{x}»" for x in _NETTI) + "; ogni altra parola lo "
      "manda alla sessione: " + ", ".join(f"«{x}»" for x in _ALTRO),
      all(_RL(x, 1) == {1: _SI} for x in _NETTI) and all(_RL(x, 1) == {1: ("parole", x)} for x in _ALTRO)
      and _RL("1: sì, metti la virgola 2: ok", 2) == {1: ("parole", "sì, metti la virgola"), 2: _SI} and _RL("1: perfetto 2: ok, è un pedice", 2) == {1: _SI, 2: ("parole", "ok, è un pedice")},
      str([x for x in _NETTI if _RL(x, 1) != {1: _SI}] + [x for x in _ALTRO if _RL(x, 1) != {1: ("parole", x)}]))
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
# una copia del lavoro sta fuori dalla cartella dei luoghi: i file che la persona riempie, e i ritagli che le si mostrano, sono i suoi
import revisione as _RVl  # noqa: E402
with tempfile.TemporaryDirectory() as _t:
    _dl = _CC.Doc(Path(_t).resolve() / "copia" / "doc" / "doc.pdf", "cap")
    _dl.dir.mkdir(parents=True)
    _dl.file.write_text("### 1. testo, pagina 2 [p:P1]\n\nDa guardare: la frase.\n\n![pagina 2](doc/_raw/controllo/P1.png)\n\nNel .md:\n\nUna frase.\n\n**Risposta:** \n", encoding="utf-8")
    _suoi = (_dl.file, _RVl.file_revisione(_dl), _RVl.file_esito(_dl))
    _ritagli = [v.get("ritaglio") for v in _CC.voci_da_chiedere(_dl, ritagli_di=set())]
esito("il file del controllo, quello delle correzioni da confermare e i ritagli stanno accanto alla cartella del documento, anche se non e' quella dei luoghi",
      {x.parent for x in _suoi} == {_dl.dir.parent} and _ritagli == [str(_dl.dir.parent / "doc/_raw/controllo/P1.png")], f"{_suoi}\n{_ritagli}")
# un numero seguito dal punto che chiude la frase non e' la testa di un pezzo, e quello che segue un articolo o una preposizione e' di
# quelle parole: la voce ha le parole intere, e non l'«ok» che le segue
_T_PEZ = ("manca la virgola nella 2. ok il resto", "1: ok, manca la virgola nella 2: ok il resto")
_pez = [_RL(t, 3) for t in _T_PEZ]
esito("«manca la virgola nella 2: ok il resto» non da' «sì» alla 2, che ha le parole intere: il numero e' delle parole che ha davanti",
      _pez[0] == {k: ("parole", _T_PEZ[0]) for k in (1, 2, 3)}
      and _pez[1] == {1: ("parole", "ok, manca la virgola nella 2: ok il resto"), 2: ("parole", _T_PEZ[1]), 3: ("parole", _T_PEZ[1])}, str(_pez))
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
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "la 2 no, è «cinque.»", "--chi", "Una  Persona",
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
    rc2s, o2s = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "sbagliato", "--testo", "cinque.", "--chi", "Un'Altra", azione="rispondi")
    rc3, o3 = lancia(lavoro, pdf, azione="messaggio")
    m3 = _json(o3)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # i messaggi della traccia: le righe «risposta_a», che dicono a quali si e' gia' risposto, non sono messaggi
    traccia_intera = (doc / "_raw" / "messaggi.jsonl").read_text(encoding="utf-8").splitlines() \
        if (doc / "_raw" / "messaggi.jsonl").exists() else []
    traccia = [json.loads(x)["impronta"] for x in traccia_intera if "impronta" in json.loads(x)]
    risposte_lette = [(json.loads(x)["risposta_a"], json.loads(x).get("testo")) for x in traccia_intera
                      if "risposta_a" in json.loads(x)]
    chi_ha_risposto = [json.loads(x).get("chi") for x in traccia_intera if "registrate" in json.loads(x)]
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
          "seconda alla sessione con le parole della persona e non registra niente, e la "
          "prima e la terza, che la risposta non nomina, restano da richiedere; il messaggio dopo le ripropone in un "
          "gruppo di due, e «sì a tutte» le registra «ok»; ogni messaggio resta nella traccia, con la risposta letta",
          rc1 == 0 and m1.get("voci") == ["p:P1", "p:P2", "p:P3"] and "**3.**" in m1.get("messaggio", "")
          and m1.get("messaggio", "").startswith("**3 voci con lo stesso errore; fatte 0 di 4**" + A)
          and m1.get("messaggio", "").endswith(A + _DOMANDA_GRUPPO + _RIGA_GRUPPO)
          and "Nel PDF c'è «x», nel .md no." in m1["messaggio"]
          and rc2 == 0 and r2.get("registrate") == [] and "**Risposta:** ok" not in scritto_prima
          and voci_della_sessione(r2) == [{"codice": "p:P2", "parole": "la 2 no, è «cinque.»", "pezzo": "cinque"}]
          and Path(r2.get("copia") or "manca").is_file()
          and r2.get("da_richiedere") == ["p:P1", "p:P3"]
          and rc2s == 0 and rc3 == 0 and m3.get("voci") == ["p:P1", "p:P3"]
          and m3.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 1 di 4**" + A)
          and traccia == [m1.get("impronta"), m3.get("impronta")]
          and risposte_lette == [(m1.get("impronta"), "la 2 no, è «cinque.»")] and chi_ha_risposto == ["Una Persona", "Un'Altra"]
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
          and m1.get("messaggio", "").endswith(A + _DOMANDA_GRUPPO + _RIGA_GRUPPO) and m1.get("restano") == 5
          and rc3 == 0 and m3.get("voci") == ["p:P2"] and m3.get("messaggio", "").startswith("**Voce 4 di 5**" + A)
          and "Nel PDF c'è «y», nel .md no." in m3.get("messaggio", "") and "sì a tutte" not in m3.get("messaggio", "")
          and rc4 == 0 and rc5 == 0 and m5.get("voci") == ["p:P4"]
          and m5.get("messaggio", "").startswith("**Voce 5 di 5**" + A),
          o1[-1200:] + o3[-500:] + o5[-500:])
    esito("«sì a tutte» a un gruppo di voci non contigue con lo stesso errore registra le voci del gruppo, e nessuna "
          "delle voci che stanno fra loro",
          rc2 == 0 and r2.get("registrate") == ["p:P1", "p:P3", "p:P5"] and r2.get("da_richiedere") == []
          and r2.get("alla_sessione") == []
          and [b.count("**Risposta:** ok") for b in scritto.split("### A.")[1:]] == [1, 0, 1, 0, 1],
          o2[-600:] + scritto[-600:])

# una risposta che descrive due voci di un gruppo di quattro con lo stesso errore, dal comando: le parole della 3 e della 4 vanno
# alla sessione, la 1 e la 2, che non nomina, restano da richiedere: un «sì» letto dalle parole registrerebbe una voce senza che la
# persona lo veda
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
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "3 e 4: " + _DID4,
                     azione="risposta")
    r2 = _json(o2)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # un «sì» dato di nuovo allo stesso messaggio di gruppo si rifiuta: registrerebbe anche la 3 e la 4, a cui la
    # persona ha detto altro
    rc2b, o2b = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    scritto2b = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("un gruppo a cui la persona ha risposto con le sue parole non si risponde "
          "un'altra volta: un «sì» alla sua impronta si rifiuta, dice che le parole vanno al messaggio nuovo che "
          "messaggio scrive, e non registra niente",
          rc2 == 0 and rc2b != 0 and "ha già risposto" in o2b and "o a quello nuovo che messaggio scrive" in o2b
          and "Niente registrato" in o2b and scritto2b == scritto and "**Risposta:** ok" not in scritto2b,
          o2[-500:] + o2b[-600:])
    esito("«3 e 4: …» a quattro voci dello stesso errore non registra niente: le "
          "parole della 3 e della 4 vanno alla sessione, e la 1 e la 2 restano da richiedere",
          m1.get("voci") == ["p:P1", "p:P2", "p:P3", "p:P4"] and rc2 == 0 and r2.get("registrate") == []
          and r2.get("saltate") == [] and "**Risposta:** ok" not in scritto
          and voci_della_sessione(r2) == [{"codice": "p:P3", "parole": _DID4, "pezzo": "tre"},
                                          {"codice": "p:P4", "parole": _DID4, "pezzo": "quattro"}]
          and r2.get("da_richiedere") == ["p:P1", "p:P2"] and r2.get("ragione") is None,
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
    esito("dopo «3 e 4: …» a quattro voci il messaggio dopo richiede le sole due voci che la persona non ha "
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

# tre voci con lo stesso tipo e la stessa nota: un gruppo. Un «sì» si registra a tutte le voci, o a quella che ha il suo numero; le
# voci con le loro parole vanno alla sessione, e quelle di cui la risposta non dice niente restano da richiedere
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
# parlare anche della 1 («stesso errore della prima», «sono sbagliate tutte e due»), e la lettura non lo sa: le ha la sessione, intere.
# Con parole prima del primo numero («sì, ma non la 3 / 1: ok») la risposta non si legge a pezzi, e ogni voce che
# nomina ha le parole intere. Un «sì, stesso caso» detto a una voce nel suo pezzo non e' un «sì» netto, e va alla sessione anche lui
for come_n, risposta_n, alla_s, da_r in (
        ("«la 2 no, manca la virgola»", "la 2 no, manca la virgola",
         [("p:P2", "la 2 no, manca la virgola")], ["p:P1", "p:P3"]),
        ("«manca la virgola nella 2. ok il resto»", "manca la virgola nella 2. ok il resto",
         [(p, "manca la virgola nella 2. ok il resto") for p in ("p:P1", "p:P2", "p:P3")], []),
        ("«1: ok / 2: no, stesso errore della prima»", _T_STESSO,
         [("p:P1", _T_STESSO), ("p:P2", "no, stesso errore della prima"), ("p:P3", _T_STESSO)], []),
        ("«1: ok», a capo, «2: no. Anzi, sono sbagliate tutte e due»", _T_TUTTE_E_DUE,
         [("p:P1", _T_TUTTE_E_DUE), ("p:P2", "no. Anzi, sono sbagliate tutte e due"), ("p:P3", _T_TUTTE_E_DUE)], []),
        ("«1: manca la virgola / 2: sì, stesso caso / 3: sì, stesso caso»",
         "1: manca la virgola / 2: sì, stesso caso / 3: sì, stesso caso",
         [("p:P1", "manca la virgola"), ("p:P2", "sì, stesso caso"), ("p:P3", "sì, stesso caso")], []),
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
        esito(f"a un gruppo di tre voci dello stesso errore {come_n} non registra niente: "
              "alla sessione vanno le voci di cui parla, con le parole, e le altre restano da richiedere",
              m1.get("voci") == ["p:P1", "p:P2", "p:P3"] and rc2 == 0 and r2.get("registrate") == []
              and r2.get("saltate") == []
              and voci_della_sessione(r2) == [{"codice": c, "parole": p, "pezzo": _PEZZI3[c]} for c, p in alla_s]
              and r2.get("da_richiedere") == da_r and r2.get("senza_ragione") == [] and r2.get("ragione") is None
              and "**Risposta:** ok" not in scritto, o2[-900:])
# la risposta per numero su una riga sola: i «sì» si registrano, la voce descritta va alla sessione con la sua parola, e il messaggio
# dopo chiede solo lei
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf = tre_voci(t)
    m1 = _json3(lancia(lavoro, pdf, azione="messaggio")[1])
    rc2, o2 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "1:si 2:zero 3:si", azione="risposta")
    r2 = _json3(o2)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    m3 = _json3(lancia(lavoro, pdf, azione="messaggio")[1])
    esito("«1:si 2:zero 3:si» a un gruppo di tre voci registra la 1 e la 3, manda la 2 alla sessione con la parola «zero», non richiede "
          "niente, e il messaggio dopo chiede la 2 da sola",
          m1.get("voci") == ["p:P1", "p:P2", "p:P3"] and rc2 == 0 and r2.get("registrate") == ["p:P1", "p:P3"]
          and voci_della_sessione(r2) == [{"codice": "p:P2", "parole": "zero", "pezzo": "due"}] and r2.get("da_richiedere") == []
          and [x.get("riga") for x in r2["alla_sessione"]] == [5] and Path(r2.get("copia") or "manca").is_file()
          and [b.count("**Risposta:** ok") for b in scritto.split("### A.")[1:]] == [1, 0, 1]
          and m3.get("voci") == ["p:P2"], o2[-900:] + str(m3)[:300])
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
          and r2.get("da_richiedere") == []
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
          and "A.2 ·" not in m3.get("messaggio", "") and m3.get("messaggio", "").endswith(A + _DOMANDA_GRUPPO + _RIGA_GRUPPO)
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
          and m1.get("messaggio", "").endswith(A + "Il .md è corretto? Rispondi «sì» e il perché, oppure che vale il PDF, "
                                               "oppure «salta».")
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
    a6 = _CC.anteprima_di(_CC.Doc(pdf, None), "p:F1", formula.replace("= v", r"= \nu"))
    esito("una formula a parte su piu' righe si disegna, mai a parole; «salta» la lascia per dopo e il messaggio passa "
          "alla voce dopo; quando restano solo le saltate, tornano; l'anteprima la ritrova sulla riga dopo il «$$»",
          rc1 == 0 and m1.get("voci") == ["p:F1"] and "$$" in m1.get("messaggio", "")
          and r"\frac{\partial u}{\partial x}" in m1.get("messaggio", "") and "∫0δ" not in m1.get("messaggio", "")
          and rc2 == 0 and r2.get("saltate") == ["p:F1"]
          and rc3 == 0 and m3.get("voci") == ["p:P1"] and rc4 == 0
          and rc5 == 0 and m5.get("voci") == ["p:F1"]
          and a6.get("entra") is True and a6.get("prima") == formula,
          o1[-700:] + o2[-300:] + o3[-300:] + o5[-300:] + str(a6)[-500:])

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
    # a un messaggio che ha gia' fatto scrivere la richiesta della ragione non si risponde un'altra volta
    rc2x, o2x = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì, è la velocità", azione="risposta")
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
    rc2d, o2d = lancia(lavoro, pdf, "--codice", "p:F1", "--esito", "corretto", "--testo", "è la velocità", azione="rispondi")
    rc3, o3 = lancia(lavoro, pdf, "--codice", "p:F1", "--esito", "ritira", azione="rispondi")
    rc4, o4 = lancia(lavoro, pdf, azione="messaggio")
    m4 = _json(o4)
    (lavoro / "controllo-doc.md").write_text((lavoro / "controllo-doc.md").read_text(encoding="utf-8").replace(
        "[p:F1]", "[p:F1]", 1), encoding="utf-8")
    # dal comando rispondi «corretto» su una voce di lettere confuse vuole la ragione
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
          and rc2x != 0 and "ha già risposto" in o2x and "Niente registrato" in o2x
          and f"ha scritto il messaggio con l'impronta {(r2.get('ragione') or {}).get('impronta', '-')}" in o2x
          and rc2r == 0 and r2r.get("registrate") == [] and r2r.get("senza_ragione") == ["p:F1"]
          and rc2b == 0 and r2b.get("registrate") == [] and r2b.get("senza_ragione") == ["p:F1"]
          # un «sì» con altre parole va alla sessione con loro: cosi' «sì, vale il PDF» non passa per un «sì» al .md
          and rc2c == 0 and r2c.get("registrate") == [] and r2c.get("ragione") is None
          and [(x["codice"], x["parole"]) for x in r2c.get("alla_sessione") or []] == [("p:F1", "sì, vale il PDF")]
          and rc2d == 0
          and rc2 == 0 and rc3 == 0 and "ritirata" in o3 and m4.get("voci") == ["p:F1"]
          and rc4b != 0 and "vuole la ragione" in o4b and "Niente scritto" in o4b
          and rc5 == 0 and m5.get("voci") == ["p:G3"] and "Correzione proposta:" in m5.get("messaggio", "")
          and r"= \textcolor{#c8102e}{\nu}" in m5.get("messaggio", "").replace(r"{{\nu}}", r"{\nu}")
          and "nu greca" not in m5.get("messaggio", "") and "Con la correzione il .md è corretto? Rispondi «sì»," in m5.get("messaggio", ""),
          o1[-900:] + o2[-400:] + o2d[-300:] + o3[-200:] + o5[-900:])
    # il messaggio della ragione numera le voci come se stesso, con il numero di prima accanto: un messaggio di tre
    # voci, scritto come lo scrive messaggio, dove la prima e' una voce qualunque e le altre due hanno le lettere
    # confuse. «sì a tutte» registra la prima e chiede la ragione delle altre due, che nel messaggio della ragione sono
    # la 1 e la 2. Quel messaggio ha due voci: «2: sì, …» non registra niente; la 2 va alla sessione con la sua ragione, e la 1, che
    # la risposta non nomina, resta da richiedere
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
          "messaggio di due voci non registra niente: la seconda va alla sessione con la ragione, e l'altra resta da "
          "richiedere",
          rc6 == 0 and r6.get("registrate") == ["p:G3"] and r6.get("senza_ragione") == ["p:F1", "p:F2"]
          and r6.get("da_richiedere") == []
          and "1 (la 2 del messaggio di prima), 2 (la 3 del messaggio di prima)" in ((r6.get("ragione") or {})
                                                                                    .get("messaggio") or "")
          and rc7 == 0 and r7.get("registrate") == [] and r7.get("senza_ragione") == [] and r7.get("ragione") is None
          and [(x["codice"], x["parole"]) for x in r7.get("alla_sessione") or []] == [("p:F2", "sì, è la velocità")]
          and r7.get("da_richiedere") == ["p:F1"],
          o6[-500:] + o7[-700:])

# la proposta subito: dove la nota dice il segno che manca e il posto e' uno solo, il primo messaggio
# porta gia' la proposta disegnata, e il «sì» la registra senza mostrare di nuovo il testo; un «sì» seguito da altre
# parole, come «SI, stesso caso», non registra niente e va alla sessione, e il messaggio dopo richiede la voce; il campione si mostra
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
    scritto2 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    m2 = _json(lancia(lavoro, pdf, azione="messaggio")[1])
    rc3, o3 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì", azione="risposta")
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
    esito("la voce che un «sì» con altre parole manda alla sessione porta la correzione che il messaggio proponeva, e una senza proposta non ne porta",
          [x.get("proposta") for x in r2.get("alla_sessione") or []] == [{"prima": PEZZO_MISTO, "dopo": giusto}] and _CC.proposta_del_punto(_d, _reg["P2"]) is None, r2)
    esito("il primo messaggio porta gia' la proposta disegnata, con in rosso il solo segno, e chiede la voce da sola, "
          "perche' nessun'altra ha il suo errore; «SI, stesso caso» non registra niente e va alla sessione con le parole, "
          "e al messaggio dopo, che la richiede uguale, il «sì» registra la proposta; le "
          "altre voci si chiedono una per volta, e il campione si mostra senza rosso",
          rc1 == 0 and m1.get("voci") == ["p:P1"] and m1.get("messaggio", "").startswith("**Voce 1 di 3**" + A)
          and "Correzione proposta:" in m1.get("messaggio", "")
          and r"\textcolor{#c8102e}{\textbf{.}}" in m1.get("messaggio", "")
          and m1.get("messaggio", "").endswith(A + "Con la correzione il .md è corretto? Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta».")
          and "sì a tutte" not in m1.get("messaggio", "")
          and rc2 == 0 and r2.get("registrate") == [] and "**Risposta:** ok" not in scritto2 and "**Risposta:** sbagliato" not in scritto2
          and [(x["codice"], x["parole"]) for x in r2.get("alla_sessione") or []] == [("p:P1", "SI, stesso caso")]
          and (m2.get("voci"), m2.get("messaggio")) == (m1.get("voci"), m1.get("messaggio"))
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

# ---- le correzioni libere che il registro di un documento porta: pdf2md.py le applica al testo che rigenera; correggi ne
# ritira una solo alla conferma con l'impronta dell'anteprima, e pdf2md.py non la applica piu'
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
    ids = scrivi_libere(
        raw, ("*If the", "If the", [71], "If the pump efficiency is"),
        ("motor?*", "motor?", [71], "the power drawn by the motor?"),
        (r"T_{out})$ , as", r"T_{out})$, as", [41], "as shown in Section 2, and"),
        ("is the heat.", "is the specific heat.", [41], "is the heat."),
        ("Cold, dry1.62 In", "1.62 In", [79], "Cold, dry1.62 In the table."))
    registrate = libere.read_bytes()
    # il giro di pdf2md: le cinque si applicano sul testo rigenerato; i rifiuti di pdf2md li prova prova_pdf2md.py
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    esito("pdf2md.py applica le correzioni libere del registro al testo che rigenera: tolgono, aggiungono, e il resto "
          "resta com'era",
          r.returncode == 0 and g.get("md") == LIBERO_ATTESO and len(g.get("esito", {}).get("applicate", [])) == 5
          and g["esito"].get("non_applicate") == [],
          json.dumps(g, ensure_ascii=False)[-1500:] + r.stderr.decode("utf-8", "replace")[-800:])
    rc_s, o_s = lancia(lavoro, pdf, azione="correggi")
    esito("correggi senza una voce del campione o una correzione libera si rifiuta, dice che cosa vuole e che il testo si "
          "corregge con riscrivi.py, e non scrive niente",
          rc_s != 0 and "serve --codice" in o_s and "riscrivi.py" in o_s and "impronta" not in _json_di(o_s)
          and libere.read_bytes() == registrate and not (raw / "anteprime.json").exists(), o_s)

    # il ritiro di una correzione libera registrata: anteprima, conferma con l'impronta, una riga di «ritirate» e la
    # correzione che resta nel registro; pdf2md non la applica piu'
    via = ids[0]
    rc_r, o_r = lancia(lavoro, pdf, "--codice", via, "--esito", "ritira", "--testo", "il prima sta in due posti",
                       azione="correggi")
    r1 = _json_di(o_r)
    rc_n, o_n = lancia(lavoro, pdf, "--conferma", "000000000000", azione="correggi")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
    altro = subprocess.run([sys.executable, "-I", "-B", str(QUI / "controllo.py"), "correggi", str(pdf), "--chi", "Altro",
                            "--conferma", r1.get("impronta") or "-"], capture_output=True, env=env)
    o_x = (altro.stdout + altro.stderr).decode("utf-8", "replace")
    esito("senza la conferma con l'impronta dell'anteprima niente si registra: un'impronta che nessuna anteprima ha "
          "scritto, o la conferma a nome di un'altra persona, non scrivono il registro delle correzioni libere",
          rc_n != 0 and "nessuna anteprima di correzione" in o_n and altro.returncode != 0
          and "a nome di Prova, non di Altro" in o_x and libere.read_bytes() == registrate, o_n + o_x)
    prima_del_si = json.loads(libere.read_text(encoding="utf-8"))
    # la conferma si lancia con il comando che l'anteprima ha stampato, com'e': e' quello che la sessione esegue
    stampato = r1.get("conferma")
    if isinstance(stampato, str) and stampato:
        primo = subprocess.run(stampato if os.name == "nt" else shlex.split(stampato), capture_output=True, env=env)
        rc_r2, o_r2 = primo.returncode, (primo.stdout + primo.stderr).decode("utf-8", "replace")
    else:
        rc_r2, o_r2 = 1, f"il campo conferma non e' un comando da lanciare: {stampato!r}"
    dopo_il_si = json.loads(libere.read_text(encoding="utf-8"))
    rc_r3, o_r3 = lancia(lavoro, pdf, "--codice", via, "--esito", "ritira", azione="correggi")
    rc_r4, o_r4 = lancia(lavoro, pdf, "--codice", "libera-000000000000", "--esito", "ritira", azione="correggi")
    esito("correggi ritira una correzione libera per id, a nome della persona, solo alla conferma con l'impronta: il "
          "registro resta in sola aggiunta, con una riga di «ritirate», e un secondo ritiro o un id che non c'e' si "
          "rifiutano",
          rc_r == 0 and f"Si ritira a nome di Prova" in r1.get("messaggio", "") and "«*If the»" in r1.get("messaggio", "")
          and "pagina 71 del PDF; frase da cercare: «If the pump efficiency is»" in r1.get("messaggio", "")
          and "riscrivi.py" in r1.get("messaggio", "")
          and stampato == f'"{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{pdf.resolve()}" '
                          f'--chi Prova --conferma {r1.get("impronta")}'
          and "ritirate" not in prima_del_si and rc_r2 == 0 and f"correzione libera {via} ritirata a nome di Prova" in o_r2
          and dopo_il_si.get("correzioni") == prima_del_si.get("correzioni")
          and [(x["id"], x["chi"], x.get("ragione")) for x in dopo_il_si.get("ritirate", [])]
          == [(via, "Prova", "il prima sta in due posti")]
          and (doc / "testo.md").read_text(encoding="utf-8") == LIBERO_MD
          and rc_r3 != 0 and "gia' ritirata" in o_r3 and rc_r4 != 0 and "non c'e' la correzione libera" in o_r4,
          o_r + o_r2 + o_r3 + o_r4)
    esito("per un documento che la coda non ha preso (senza _raw/go.json) la conferma di un ritiro non dice go.py avanti, che "
          "non lo porta avanti: dice che vale quando il documento entra nella coda, con il comando intero di go.py avanti "
          "--solo, il Python che gira e il percorso del programma",
          o_r2.rstrip().endswith(f'"{sys.executable}" -I -B "{QUI / "go.py"}" avanti --solo {doc.name}')
          and "il ritiro vale nel .md solo quando il documento entra nella coda di go.py" in o_r2
          and "lancia in background" not in o_r2, o_r2)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    viste = set(g.get("esito", {}).get("applicate", [])) | {x.get("id") for x in g.get("esito", {}).get("non_applicate", [])}
    esito("pdf2md.py non applica una correzione libera ritirata, e non la conta fra le non applicate",
          r.returncode == 0 and "*If the pump" in g.get("md", "") and via not in viste and len(viste) == 4,
          json.dumps(g, ensure_ascii=False)[-1500:] + r.stderr.decode("utf-8", "replace")[-800:])
    # una correzione uguale a una ritirata, che il registro porta con un altro id, vale: la ritirata e' l'altra
    dopo_il_si["correzioni"].append(dict(dopo_il_si["correzioni"][0], id=via + "-2"))
    libere.write_text(json.dumps(dopo_il_si, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    esito("di una correzione libera ritirata e di una uguale che il registro porta con un altro id pdf2md.py applica la "
          "seconda",
          r.returncode == 0 and via + "-2" in g.get("esito", {}).get("applicate", [])
          and via not in g["esito"]["applicate"] and "*If the pump" not in g.get("md", "*If the pump"),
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
    rc_p, o_p = lancia(lavoro, pdf, "--codice", ids[1], "--esito", "ritira", azione="correggi")
    rc_p2, o_p2 = lancia(lavoro, pdf, "--conferma", _json_di(o_p).get("impronta") or "-", azione="correggi")
    esito("con lo stato di una coda di prima, con la pagina del controllo che aspetta la persona, la conferma di un ritiro "
          "dice che vale a controllo finito, con go.py controllato: il controllo si fa in chat, e go.py avanti non si "
          "lancia",
          rc_p == 0 and rc_p2 == 0 and "il ritiro vale nel .md a controllo finito: go.py controllato" in o_p2
          and "esempio.invalid" not in o_p2 and f'"{QUI / "go.py"}"' not in o_p2
          and "lancia in background" not in o_p2, o_p + o_p2)
    # un documento a meta' della coda, senza il passo della pagina: la conferma dice che il ritiro vale quando la coda
    # arriva al controllo
    (raw / "go.json").write_text(json.dumps({"passi": {"verifica": {}, "giudici": {"cartella": "x"}}}),
                                 encoding="utf-8")
    rc_q, o_q = lancia(lavoro, pdf, "--codice", ids[2], "--esito", "ritira", azione="correggi")
    rc_q2, o_q2 = lancia(lavoro, pdf, "--conferma", _json_di(o_q).get("impronta") or "-", azione="correggi")
    esito("per un documento che aspetta i giudici o la rilettura la conferma di un ritiro dice che vale quando la coda lo porta "
          "al controllo della persona",
          rc_q == 0 and rc_q2 == 0
          and "il ritiro vale nel .md quando la coda porta il documento al controllo della persona" in o_q2
          and "se il documento aspetta i giudici o la rilettura, lo fa il lancio che segue il loro lavoro" in o_q2
          and f'"{QUI / "go.py"}"' in o_q2, o_q + o_q2)

BLOCCHI_MD = A.join(["# T", "", "Prima riga del blocco.", "Seconda riga del blocco.", "",
                     "Una frase da cambiare qui.", "", "Ultima riga."]) + A
# il legame fra una voce del campione registrata come errore e la correzione libera che lo sistema: anteprima e
# conferma come le altre forme di correggi; la voce resta un errore, con la correzione nella colonna «correzione».
# Il legame si rifiuta su una voce che non e' un errore, su una correzione che non c'e' o e' ritirata, con --esito, o
# fuori da una voce del campione; la conferma rifa' l'anteprima e usa la sua una volta sola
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
    CAMPI_K = ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"]
    scrivi_csv(raw / "campione.csv", CAMPI_K, [
        {"id": "K1", "tipo": "frase", "pagina": "2", "nel_md": "Una frase da cambiare qui.", "esito": "errore",
         "chi": "Ada", "quando": "2026-01-01", "commento": "sbagliato: Una frase cambiata qui."},
        {"id": "K2", "tipo": "frase", "pagina": "2", "nel_md": "Ultima riga.", "esito": "ok", "chi": "Ada",
         "quando": "2026-01-01", "commento": ""}])
    # due correzioni sulla stessa frase, quella della voce K1, e una su un'altra
    lid, lid2, lid3 = scrivi_libere(raw, ("da cambiare", "cambiata", [3], "Una frase da cambiare qui."),
                                    ("cambiare qui.", "cambiare qua.", [3], "Una frase da cambiare qui."),
                                    ("Ultima riga.", "Ultima riga mia.", [4], "Ultima riga."))
    rc_a, o_a = lancia(lavoro, pdf, "--codice", "c:K1", "--libera", lid, azione="correggi")
    a_l = _json_di(o_a)
    rifiuti = {
        "voce giusta": lancia(lavoro, pdf, "--codice", "c:K2", "--libera", lid, azione="correggi"),
        "correzione che non c'e'": lancia(lavoro, pdf, "--codice", "c:K1", "--libera", "libera-zzz", azione="correggi"),
        "con --esito": lancia(lavoro, pdf, "--codice", "c:K1", "--libera", lid, "--esito", "corretto",
                              azione="correggi"),
        "fuori dal campione": lancia(lavoro, pdf, "--codice", lid, "--libera", lid, azione="correggi"),
        "senza codice": lancia(lavoro, pdf, "--libera", lid, azione="correggi")}
    # la guardia: la voce cambia dopo l'anteprima, e la conferma non scrive
    prima_k = (raw / "campione.csv").read_bytes()
    with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
        righe_k = list(csv.DictReader(h, delimiter=";"))
    righe_k[0]["commento"] = "sbagliato: un'altra cosa"
    scrivi_csv(raw / "campione.csv", CAMPI_K, righe_k)
    rc_g, o_g = lancia(lavoro, pdf, "--conferma", a_l.get("impronta") or "-", azione="correggi")
    cambiato = (raw / "campione.csv").read_bytes()
    (raw / "campione.csv").write_bytes(prima_k)
    rc_a2, o_a2 = lancia(lavoro, pdf, "--codice", "c:K1", "--libera", lid, azione="correggi")
    imp2 = _json_di(o_a2).get("impronta") or "-"
    rc_c, o_c = lancia(lavoro, pdf, "--conferma", imp2, azione="correggi")
    with open(raw / "campione.csv", encoding="utf-8-sig", newline="") as h:
        dopo_k = {x["id"]: x for x in csv.DictReader(h, delimiter=";")}
    rc_c2, o_c2 = lancia(lavoro, pdf, "--conferma", imp2, azione="correggi")
    rc_a3, o_a3 = lancia(lavoro, pdf, "--codice", "c:K1", "--libera", lid, azione="correggi")
    # un'altra correzione sulla stessa frase: rilegare la voce la mostra legata a quella di prima. Una correzione su un'altra
    # frase non sistema l'errore della voce, e la voce non vi si lega
    a_ri = _json_di(lancia(lavoro, pdf, "--codice", "c:K1", "--libera", lid2, azione="correggi")[1])
    rc_fr, o_fr = lancia(lavoro, pdf, "--codice", "c:K1", "--libera", lid3, azione="correggi")
    # una correzione ritirata non sistema piu' niente
    rc_r, o_r = lancia(lavoro, pdf, "--codice", lid, "--esito", "ritira", "--testo", "non serve", azione="correggi")
    lancia(lavoro, pdf, "--conferma", _json_di(o_r).get("impronta") or "-", azione="correggi")
    scrivi_csv(raw / "campione.csv", CAMPI_K, [
        {"id": "K3", "tipo": "frase", "pagina": "2", "nel_md": "Ultima riga.", "esito": "errore", "chi": "Ada",
         "quando": "2026-01-01", "commento": "sbagliato: Ultima riga mia."}])
    rc_rt, o_rt = lancia(lavoro, pdf, "--codice", "c:K3", "--libera", lid, azione="correggi")
esito("il legame fra una voce del campione e la correzione libera che la sistema: l'anteprima la mostra, la conferma "
      "scrive la correzione nella colonna «correzione», la voce resta un errore e il commento, la risposta della "
      "persona, resta com'e'; l'anteprima mostra la frase della voce; si rifiuta su una voce giusta, su una "
      "correzione che non c'e' o ritirata, con --esito, fuori da una voce del campione, su una correzione che non "
      "cambia niente dentro la frase della voce; la conferma rifa' l'anteprima "
      "e la usa una volta sola, e una voce gia' legata non si lega di nuovo",
      rc_a == 0 and bool(a_l.get("impronta")) and f"La sistema la correzione libera {lid}" in a_l.get("messaggio", "")
      and all(rc != 0 and "errore" in _json_di(o) for rc, o in rifiuti.values())
      and "e' gia' «ok»" in _json_di(rifiuti["voce giusta"][1]).get("errore", "")
      and "non c'e' libera-zzz" in _json_di(rifiuti["correzione che non c'e'"][1]).get("errore", "")
      and "non vuole --esito" in _json_di(rifiuti["con --esito"][1]).get("errore", "")
      and all("--libera lega una voce del campione" in _json_di(rifiuti[k][1]).get("errore", "")
              for k in ("fuori dal campione", "senza codice"))
      and rc_g != 0 and "Niente scritto" in o_g and cambiato != prima_k and b"libera-" not in cambiato
      and rc_c == 0 and dopo_k["K1"].get("correzione") == lid and dopo_k["K1"].get("esito") == "errore"
      and dopo_k["K1"].get("commento") == "sbagliato: Una frase cambiata qui."
      and dopo_k["K1"].get("legata_da") == "Prova" and len(dopo_k["K1"].get("legata_il") or "") == 10
      and f"Ora è legata a {lid}" in a_ri.get("messaggio", "") and bool(a_ri.get("impronta"))
      and "«Una frase da cambiare qui.»" in a_l.get("messaggio", "") and dopo_k["K2"].get("correzione") == ""
      and rc_c2 != 0 and "nessuna anteprima" in o_c2
      and rc_a3 != 0 and "gia' legata" in _json_di(o_a3).get("errore", "")
      and rc_rt != 0 and "ritirata" in _json_di(o_rt).get("errore", "")
      and rc_fr != 0 and "non cambia niente dentro la frase della voce c:K1" in _json_di(o_fr).get("errore", "")
      and "impronta" not in _json_di(o_fr),
      json.dumps({k: v[1][-200:] for k, v in rifiuti.items()}, ensure_ascii=False) + o_a[-300:] + o_g[-200:]
      + o_c[-200:] + o_c2[-200:] + o_a3[-200:] + o_rt[-200:] + o_fr[-300:])
# il legame chiede che la correzione cambi qualcosa dentro la frase della voce: il prima dentro la frase, o il prima
# allungato con le parole vicine che la contiene intera; un prima accavallato soltanto a un capo no, perche' lo stesso
# pezzo puo' stare accanto a un'altra frase, e il cambio fuori dalla frase no
_FR = "Una frase da cambiare qui."
_casi_fr = {
    "il prima dentro la frase": (("da cambiare", "cambiata"), True),
    "il prima che contiene la frase, il cambio dentro": (("Prima. Una frase da cambiare qui. Dopo.",
                                                          "Prima. Una frase cambiata qui. Dopo."), True),
    "il prima che contiene la frase, il cambio fuori": (("Prima. Una frase da cambiare qui. Dopo.",
                                                         "Prima. Una frase da cambiare qui. Poi."), False),
    "il prima accavallato alla fine, anche con il cambio dentro": (("cambiare qui. Dopo", "cambiare qua. Dopo"),
                                                                    False),
    "il prima accavallato all'inizio, anche con il cambio dentro": (("Prima. Una frase", "Prima. La frase"), False),
    "un prima di un'altra frase che finisce con l'inizio di questa": (("results. Una", "results, una"), False),
    "un'aggiunta sul bordo della frase, nel prima che la contiene": (("Prima. Una frase da cambiare qui.",
                                                                     "Prima. Ecco: Una frase da cambiare qui."), True),
    "un'altra frase": (("Ultima riga.", "Ultima riga mia."), False),
    "un accavallamento di due caratteri soli": (("i. Dopo", "i. Poi"), False),
    "la frase vuota": (("da cambiare", "cambiata"), None),
}
_esiti_fr = {k: _CC.cambia_dentro_la_frase("" if atteso is None else _FR, pr, do)
             for k, ((pr, do), atteso) in _casi_fr.items()}
esito("il legame vuole una correzione che cambi qualcosa dentro la frase della voce: il prima dentro la frase, che la "
      "contiene intera, con il cambio dentro la frase; non un prima che si accavalla soltanto a un capo, un cambio "
      "fuori, un'altra frase, una voce senza frase",
      all(_esiti_fr[k] == bool(atteso) for k, (_, atteso) in _casi_fr.items()),
      json.dumps(_esiti_fr, ensure_ascii=False))
# un'anteprima vale per un «sì» solo: la conferma di un ritiro, rilanciata, non scrive una seconda riga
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
    cid = scrivi_libere(raw, ("da cambiare", "cambiata", [3], "Una frase da cambiare qui."))[0]
    rc_r, o_r = lancia(lavoro, pdf, "--codice", cid, "--esito", "ritira", "--testo", "non serve", azione="correggi")
    imp_r = _json_di(o_r).get("impronta") or "-"
    rc_r1, o_r1 = lancia(lavoro, pdf, "--conferma", imp_r, azione="correggi")
    rc_r2, o_r2 = lancia(lavoro, pdf, "--conferma", imp_r, azione="correggi")
    try:
        dati_l = json.loads(libere.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        dati_l = {}
    esito("la conferma di un ritiro usa la sua anteprima: rilanciata si rifiuta, e il registro resta con una correzione e "
          "un ritiro",
          rc_r == 0 and rc_r1 == 0 and rc_r2 != 0 and "Niente scritto" in o_r2
          # la conferma del ritiro rilanciata si ferma perche' l'anteprima e' consumata, non perche' la correzione e'
          # gia' ritirata: e' la ragione che mostra la riga che consuma
          and "nessuna anteprima" in o_r2 and "gia' ritirata" not in o_r2
          and len(dati_l.get("correzioni", [])) == 1 and len(dati_l.get("ritirate", [])) == 1,
          o_r + o_r1 + o_r2)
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
    # un prima con l'a capo interno al blocco: pdf2md.py cerca blocco per blocco, e la riga che segue e' del blocco stesso
    id_blocco = scrivi_libere(raw, ("Prima riga del blocco." + A, "Prima riga del blocchetto." + A, [2],
                                    "Prima riga del blocco."))[0]
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LIBERE, str(QUI), str(doc)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    g = _json_di(r.stdout.decode("utf-8", "replace"))
    esito("una correzione libera con un a capo interno al blocco, confermata, pdf2md.py la applica: e' fra le applicate",
          id_blocco in g.get("esito", {}).get("applicate", [])
          and "Prima riga del blocchetto." + A + "Seconda riga del blocco." in g.get("md", ""),
          json.dumps(g, ensure_ascii=False)[-1200:] + r.stderr.decode("utf-8", "replace")[-600:])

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
    rc_r, o_r = lancia(lavoro, pdf, "--codice", id_blocco, "--esito", "ritira", "--testo", "uno",
                       azione="correggi")
    dati_r = json.loads(libere.read_text(encoding="utf-8"))
    originale = libere.read_bytes()
    dati_r["correzioni"][0]["dopo"] = "Prima riga del blocco grande." + A
    libere.write_text(json.dumps(dati_r, ensure_ascii=False, indent=1), encoding="utf-8", newline="")
    cambiata = libere.read_bytes()
    rc_r2, o_r2 = lancia(lavoro, pdf, "--conferma", _json_di(o_r).get("impronta") or "-", azione="correggi")
    cambiata_dopo = libere.read_bytes()
    libere.write_bytes(originale)
    rc_a1, o_a1 = lancia(lavoro, pdf, "--codice", id_blocco, "--esito", "ritira", "--testo", "due",
                         azione="correggi")
    rc_a2, o_a2 = lancia(lavoro, pdf, "--codice", id_blocco, "--esito", "ritira", "--testo", "tre",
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
    id_o = scrivi_libere(raw, ("da cambiare", "cambiata", [3], "Una frase da cambiare qui."))[0]
    dati_o = json.loads(libere.read_text(encoding="utf-8"))
    dati_o["correzioni"].insert(0, "non un oggetto")
    libere.write_text(json.dumps(dati_o, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    rc_o, o_o = lancia(lavoro, pdf, "--codice", id_o, "--esito", "ritira", azione="correggi")
    rc_o2, o_o2 = lancia(lavoro, pdf, "--conferma", _json_di(o_o).get("impronta") or "-", azione="correggi")
    dopo_o = json.loads(libere.read_text(encoding="utf-8"))
    esito("con una voce del registro delle correzioni libere che non e' un oggetto la conferma non esce con una traccia "
          "di Python, e la voce resta nel registro",
          rc_o == 0 and "Traceback" not in o_o + o_o2 and rc_o2 == 0
          and dopo_o["correzioni"] == dati_o["correzioni"] and [x["id"] for x in dopo_o.get("ritirate", [])] == [id_o],
          o_o + o_o2 + json.dumps(dopo_o, ensure_ascii=False)[-600:])

# una voce con una proposta del registro che il messaggio non sa disegnare: il dopo sta piu' volte nella riga nuova, e il
# tratto non si ritrova. Ha la stessa nota delle altre due, e non entra nel loro gruppo, che «sì a tutte» chiude: il
# suo messaggio non chiede un «sì», e un «sì» non la registra: vale «salta», e le parole che cominciano con «sì»
# restano alla sessione. Niente entra nel .md che la persona non abbia visto disegnato e approvato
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
    rc3, o3 = lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì, è the", azione="risposta")
    r3 = _json_di(o3)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc4, o4 = lancia(lavoro, pdf, azione="leggi")
    p2 = next((r for r in leggi_csv(doc / "_raw" / "registro.csv") if r["id"] == "P2"), {})
    esito("una voce con una proposta che il messaggio non sa disegnare si chiede da sola, fuori dal gruppo delle voci "
          "con la sua stessa nota, che «sì a tutte» chiude; il suo messaggio non chiede un «sì»; un «sì» la salta e "
          "non la registra, «sì, è the» resta alla sessione; leggi non applica la proposta",
          m1.get("voci") == ["p:P1", "p:P3"] and rc1 == 0 and r1.get("registrate") == ["p:P1", "p:P3"]
          and m1.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 0 di 3**" + A)
          and m2.get("voci") == ["p:P2"] and "non sa disegnarla" in m2.get("messaggio", "")
          and m2.get("messaggio", "").startswith("**Voce 3 di 3**" + A)
          and m2.get("messaggio", "").endswith("Rispondi «salta», oppure dimmi a parole che cosa non va.")
          and "Rispondi «sì»" not in m2.get("messaggio", "")
          and rc2 == 0 and r2.get("registrate") == [] and r2.get("saltate") == ["p:P2"]
          and rc3 == 0 and r3.get("registrate") == []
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
    rc_b, o_b = lancia(lavoro, pdf, "--impronta", "nondis000001", "--testo", "2: sì", azione="risposta")
    r_b = _json_di(o_b)
    scritto_b = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    # a un messaggio si risponde una volta sola: la seconda risposta va allo stesso messaggio scritto di nuovo
    riscrivi_il_messaggio(doc, "nondis000001")
    rc_a, o_a = lancia(lavoro, pdf, "--impronta", "nondis000001", "--testo", "sì a tutte", azione="risposta")
    r_a = _json_di(o_a)
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("a un messaggio di due voci, una delle quali non disegnata, un «sì» detto a lei con il suo numero la salta, e l'altra "
          "resta da richiedere; «sì a tutte» registra la voce disegnata e salta l'altra, che non si registra",
          rc_b == 0 and r_b.get("registrate") == [] and r_b.get("saltate") == ["p:P2"]
          and r_b.get("da_richiedere") == ["p:P1"] and r_b.get("alla_sessione") == [] and "**Risposta:** ok" not in scritto_b
          and rc_a == 0 and r_a.get("registrate") == ["p:P1"] and r_a.get("saltate") == ["p:P2"]
          and r_a.get("da_richiedere") == []
          and "[p:P2]" in scritto and scritto.count("**Risposta:** ok") == 1,
          o_b[-600:] + o_a[-600:])

# una voce con la proposta del registro, il prima e il dopo, disegnata: il «sì» la approva, e in leggi diventa la
# correzione applicata. Un gruppo ha una domanda sola: lo fanno due voci dello stesso errore che portano tutte e due
# la proposta, e la riga in fondo dice che il «sì» approva le correzioni proposte. Una voce con la proposta e una
# senza, anche con la stessa nota, si chiedono in due messaggi: in un gruppo solo lo stesso «sì» direbbe di una che
# il .md e' giusto e dell'altra che e' sbagliato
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


# un «sì» che apre una frase dice altro: va alla sessione con le parole della persona, che le capisce, e non si registra come «il .md è
# giusto», anche con una parola sola in piu'; in un gruppo lo stesso, per la voce che lo dice, e l'altra ha il suo «sì»
with tempfile.TemporaryDirectory() as t:
    lavoro, doc, pdf = due_voci_con_proposta(t, "un'altra nota")
    parole_l = "Sì alle tre correzioni, e la l in pedice"
    m_l = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    r_l = _json_di(lancia(lavoro, pdf, "--impronta", m_l.get("impronta") or "-", "--testo", parole_l, azione="risposta")[1])
with tempfile.TemporaryDirectory() as t:
    lavoro, doc, pdf = due_voci_con_proposta(t, "solo nel PDF: 'x'", anche_la_prima=True)
    m_g = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    r_g = _json_di(lancia(lavoro, pdf, "--impronta", m_g.get("impronta") or "-", "--testo", "1: sì, metti la virgola 2: ok", azione="risposta")[1])
_brevi = {}
for detta_b in ("ok, correggilo", "ok, grazie"):
    with tempfile.TemporaryDirectory() as t:
        lavoro, pdf = tre_voci(t)
        (lavoro / "controllo-doc.md").write_text(A.join(["# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P1]", "", "**Risposta:** ", ""]),
                                                 encoding="utf-8")
        m_b = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        x_b = _json_di(lancia(lavoro, pdf, "--impronta", m_b.get("impronta") or "-", "--testo", detta_b, azione="risposta")[1])
        _brevi[detta_b] = (m_b.get("voci"), x_b.get("registrate"), [(x["codice"], x["parole"], x["pezzo"]) for x in x_b.get("alla_sessione") or []])
esito("un «sì» seguito da parole che dicono altro va alla sessione con loro, a una voce sola e in un gruppo, anche «ok, correggilo» e «sì, metti "
      "la virgola»; nel gruppo si registra il solo «sì» dell'altra; «ok, grazie» si registra",
      len(m_l.get("voci", [])) == 1 and [x.get("parole") for x in r_l.get("alla_sessione", [])] == [parole_l]
      and r_l.get("registrate") == [] and m_g.get("voci") == ["p:P1", "p:P2"]
      and [(x["codice"], x["parole"]) for x in r_g.get("alla_sessione", [])] == [("p:P1", "sì, metti la virgola")]
      and r_g.get("da_richiedere") == [] and r_g.get("registrate") == ["p:P2"]
      and _brevi == {"ok, correggilo": (["p:P1"], [], [("p:P1", "ok, correggilo", "uno")]), "ok, grazie": (["p:P1"], ["p:P1"], [])},
      json.dumps([r_l, r_g, _brevi], ensure_ascii=False)[:1800])

# il file del controllo si rilegge a ogni correzione: una risposta del campione gia' registrata uguale non e' una risposta
# persa; una diversa si'
with tempfile.TemporaryDirectory() as t:
    lavoro, doc, pdf = due_voci_con_proposta(t, "un'altra nota")
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "Uno tow tre"},
                                                           {"id": "K2", "tipo": "frase", "pagina": "1", "nel_md": "a teh end"}])
    f_c = lavoro / "controllo-doc.md"
    f_c.write_text(f_c.read_text(encoding="utf-8") + A.join(["## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "", "**Risposta:** ok", "",
                                                              "### C.2 — frase, pagina 1 [c:K2]", "", "**Risposta:** ok", ""]), encoding="utf-8")
    prima_l = lancia(lavoro, pdf, azione="leggi")[1]
    seconda_l = lancia(lavoro, pdf, azione="leggi")[1]
    f_c.write_text(f_c.read_text(encoding="utf-8").replace("[c:K2]" + A + A + "**Risposta:** ok", "[c:K2]" + A + A + "**Risposta:** sbagliato: manca una virgola"),
                   encoding="utf-8")
    terza_l = lancia(lavoro, pdf, azione="leggi")[1]
esito("una risposta del campione gia' registrata uguale, riletta a ogni correzione, non torna fra quelle da guardare; una cambiata dopo sì",
      "da guardare: 0" in prima_l and "da guardare: 0" in seconda_l and "da guardare: 1" in terza_l and "K2" in terza_l and "K1" not in terza_l,
      prima_l[-300:] + "|" + seconda_l[-300:] + "|" + terza_l[-300:])

for detta_g, registrate_g, da_richiedere_g in (("sì a tutte", ["p:P1", "p:P2"], []), ("1: sì", ["p:P1"], ["p:P2"])):
    with tempfile.TemporaryDirectory() as t:
        lavoro, doc, pdf = due_voci_con_proposta(t, "solo nel PDF: 'x'", anche_la_prima=True)
        m1 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        # «1: sì» approva la sola proposta della 1: quella della seconda non entra per una voce che la risposta non nomina
        rc1, o1 = lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", detta_g, azione="risposta")
        r1 = _json_di(o1)
        dopo_uno = {r["id"]: r.get("esito") for r in leggi_csv(doc / "_raw" / "registro.csv")}
        if da_richiedere_g:
            m2 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
            r2 = _json_di(lancia(lavoro, pdf, "--impronta", m2.get("impronta") or "-", "--testo", "sì", azione="risposta")[1])
        rc3, o3 = lancia(lavoro, pdf, azione="leggi")
        dopo_leggi = {r["id"]: r for r in leggi_csv(doc / "_raw" / "registro.csv")}
        esito("a un gruppo di due voci dello stesso errore, tutte e due con la proposta del registro, disegnata, la riga in fondo dice che il "
              f"«sì» approva le correzioni proposte; «{detta_g}» registra {', '.join(registrate_g)}"
              + (", e l'altra si richiede da sola; il suo «sì» approva la sua" if da_richiedere_g else ", e leggi applica le due proposte"),
              m1.get("voci") == ["p:P1", "p:P2"] and m1.get("messaggio", "").count("Correzione proposta:") == 2
              and m1.get("messaggio", "").startswith("**2 voci con lo stesso errore; fatte 0 di 2**" + A)
              and m1.get("messaggio", "").endswith(A + "Con le correzioni proposte il .md è corretto in tutte queste voci? "
                                                   + _RIGA_GRUPPO + " Il «sì» approva le correzioni proposte, e dove "
                                                   "non ce n'è dice che il .md è giusto.")
              and rc1 == 0 and r1.get("registrate") == registrate_g and r1.get("alla_sessione") == []
              and r1.get("da_richiedere") == da_richiedere_g
              and (not da_richiedere_g or dopo_uno == {"P1": "correggi", "P2": ""} and m2.get("voci") == ["p:P2"] and r2.get("registrate") == ["p:P2"])
              and rc3 == 0 and all(dopo_leggi.get(i, {}).get("esito") == "correggi"
                                   and "proposta approvata" in dopo_leggi.get(i, {}).get("commento", "") for i in ("P1", "P2")),
              json.dumps([m1, r1, dopo_uno, dopo_leggi], ensure_ascii=False)[-1800:] + o3[-300:])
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
        scritto2 = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
        rc4, o4 = lancia(lavoro, pdf, azione="leggi")
        p2 = next((r for r in leggi_csv(doc / "_raw" / "registro.csv") if r["id"] == "P2"), {})
        esito(f"una voce con la proposta del registro, disegnata, e {come_2} si chiede da sola, e la voce senza "
              "proposta pure, senza una correzione proposta nel suo messaggio; «sì, va bene» la approva, e leggi la applica",
              m1.get("voci") == ["p:P1"] and m1.get("messaggio", "").startswith("**Voce 1 di 2**" + A)
              and "Correzione proposta:" not in m1.get("messaggio", "x Correzione proposta:")
              and "sì a tutte" not in m1.get("messaggio", "") and rc1 == 0 and r1.get("registrate") == ["p:P1"]
              and m2.get("voci") == ["p:P2"] and m2.get("messaggio", "").startswith("**Voce 2 di 2**" + A)
              and "Correzione proposta:" in m2.get("messaggio", "") and "sì a tutte" not in m2.get("messaggio", "")
              and "Il «sì» approva le correzioni proposte" not in m2.get("messaggio", "")
              and rc2 == 0 and r2.get("registrate") == ["p:P2"] and scritto2.count("**Risposta:** ok") == 2 and rc4 == 0
              and p2.get("esito") == "correggi" and "proposta approvata" in p2.get("commento", ""),
              json.dumps([m1, r1, m2, r2, p2], ensure_ascii=False)[-1500:] + o4[-300:])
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
# tratto non si ritrova -: non entra, non ha impronta, dice perche', e non da' niente da mostrare come correzione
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
    a_nd = _CC.anteprima_di(_CC.Doc(pdf, None), "p:P2", "the")
    esito("un'anteprima che non sa disegnare la correzione non entra, non ha impronta, dice perche' e non da' una correzione "
          "da mostrare",
          a_nd.get("entra") is False and a_nd.get("non_si_disegna") is True and a_nd.get("impronta") is None
          and a_nd.get("dopo_da_disegnare") == [] and bool(a_nd.get("prima_da_disegnare"))
          and "non sa disegnarla" in a_nd.get("perche", ""), str(a_nd)[-900:])

# rispondi --esito sbagliato --testo passa dall'anteprima: una correzione che il programma non sa disegnare - il testo
# nuovo sta piu' volte nella riga nuova - non si scrive a nome della persona, che non l'ha vista, e il messaggio manda la
# sessione a riscrivi.py; una che si disegna si scrive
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
    rc_n, o_n = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "sbagliato", "--testo", "the", azione="rispondi")
    rc_s, o_s = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "sbagliato", "--testo", "the", azione="rispondi")
    scritto = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc_l, o_l = lancia(lavoro, pdf, azione="leggi")
    reg_v = {r["id"]: r for r in leggi_csv(doc / "_raw" / "registro.csv")}
    esito("rispondi --testo rifiuta la correzione che il programma non sa disegnare e scrive quella che si disegna; leggi "
          "applica la sola seconda",
          rc_n != 0 and "non sa disegnarla" in o_n and "Niente scritto" in o_n and "riscrivi.py" in o_n
          and "### A.1 — testo, pagina 1 [p:P1]\n\n**Risposta:** \n" in scritto
          and rc_s == 0 and "**Risposta:** sbagliato: «hte» → «the»" in scritto and rc_l == 0
          and reg_v.get("P1", {}).get("esito") == "" and reg_v.get("P1", {}).get("dopo") == ""
          and (reg_v.get("P2", {}).get("esito"), reg_v.get("P2", {}).get("dopo")) == ("correggi", "the"),
          o_n[-400:] + o_s[-300:] + o_l[-300:] + json.dumps(reg_v, ensure_ascii=False)[-600:])
# ---- la parte D: una correzione che i giudici hanno gia' scritto nel .md arriva in chat come le altre; due correzioni da confermare si contano nella testata anche dopo la risposta alla prima; revisione.py
# prepara che si ferma ferma prepara, con la sua ragione, e la chat non dice finito un controllo che non lo e'
with tempfile.TemporaryDirectory() as t:
    import json
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    (cart / "testo.md").write_text("the ratio A/B is high\n", encoding="utf-8", newline="\n")

    def _json_d(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "visto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1",
         "prima": "AB", "dopo": "A/B", "esito": "correggi", "chi": "giudici 3/3", "quando": "2026-12-22",
         "commento": "correzione costruita dalle letture: il .md e' diverso dalla lettura dei 3 giudici"}])
    rc_e, out_e = lancia(lavoro, pdf, azione="prepara")
    m_e = _json_d(lancia(lavoro, pdf, azione="messaggio")[1])
    esito("una correzione che i giudici hanno gia' scritto nel .md, senza un punto aperto, si conta nella parte D e arriva "
          "in chat, con il .md di prima e la correzione dei giudici",
          rc_e == 0 and "(A 0, B 0, C 0, D 1)" in out_e and (m_e.get("voci") or [""])[0].startswith("r:P2:")
          and "La correzione dei giudici lo ha cambiato in:" in m_e.get("messaggio", "")
          and "Con la correzione il .md è corretto? Rispondi «sì»" in m_e.get("messaggio", ""), out_e[-400:] + str(m_e)[:600])
    # due correzioni proposte: la testata conta tutte e due anche dopo la risposta alla prima
    (cart / "testo.md").write_text("the ratio AB is high\n\nthe valve CD is open\n", encoding="utf-8", newline="\n")
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"},
        {"id": "P3", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the valve CD is open", "riga": "3"}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", ["id", "prima", "dopo", "commento", "quando"],
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"},
                {"id": "P3", "prima": "CD", "dopo": "C/D", "commento": "composta", "quando": "2026-01-01"}])
    rc_2, out_2 = lancia(lavoro, pdf, azione="prepara")
    m_1 = _json_d(lancia(lavoro, pdf, azione="messaggio")[1])
    lancia(lavoro, pdf, "--impronta", m_1.get("impronta") or "-", "--testo", "sì", azione="risposta")
    m_2 = _json_d(lancia(lavoro, pdf, azione="messaggio")[1])
    esito("con due correzioni da confermare la testata conta «Voce 1 di 2» e, dopo il «sì» alla prima, «Voce 2 di 2»",
          rc_2 == 0 and "(A 0, B 0, C 0, D 2)" in out_2 and "**Voce 1 di 2**" in m_1.get("messaggio", "")
          and "**Voce 2 di 2**" in m_2.get("messaggio", ""), out_2[-300:] + str(m_1)[:300] + str(m_2)[:300])
    # revisione.py prepara si ferma: prepara non conta le voci, si ferma con la ragione; messaggio non dice finito. Un
    # documento nuovo, con le sole correzioni da confermare: un punto in A vorrebbe pypdfium2, per il ritaglio
    for g in (cart / "_raw").iterdir():
        g.unlink()
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"},
        {"id": "P3", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the valve CD is open", "riga": "3"}])
    scrivi_csv(cart / "_raw" / "proposte-giudici.csv", ["id", "prima", "dopo", "commento", "quando"],
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"},
                {"id": "P3", "prima": "CD", "dopo": "C/D", "commento": "composta", "quando": "2026-01-01"}])
    elenco = cart / "_raw" / "revisione-elenco.json"
    elenco.write_text("non e' JSON", encoding="utf-8")
    rc_r, out_r = lancia(lavoro, pdf, azione="prepara")
    rc_m, out_m = lancia(lavoro, pdf, azione="messaggio")
    esito("se revisione.py prepara si ferma, prepara si ferma con un errore che porta la sua ragione e non conta le voci "
          "della parte D; il messaggio non dice finito il controllo",
          rc_r != 0 and "le correzioni da confermare, 2 punti, non si preparano: " in out_r
          and "REVISIONE" in out_r.split("non si preparano: ", 1)[-1] and "D 2)" not in out_r
          and rc_m != 0 and "il controllo non e' finito" in out_m and "finito." not in out_m
          and "prepara" not in out_m.split("{", 1)[-1],
          out_r[-600:] + out_m[-400:])

# un «sì» a una correzione proposta che revisione.py rifiuta - la proposta e' cambiata fra il messaggio e la risposta -
# non diventa una conferma che dice «registro «sì»»: va alla sessione con la ragione, una volta; e la ragione, anche da
# rispondi, dice di riferirlo alla persona, senza l'invito a rifare le voci a meta' del controllo
with tempfile.TemporaryDirectory() as t:
    import json
    lavoro = Path(t)
    cart = lavoro / "doc"
    (cart / "_raw").mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    (cart / "testo.md").write_text("the ratio AB is high\n", encoding="utf-8", newline="\n")

    def _json_d(o):
        try:
            return json.loads(o[o.index("{"):o.rindex("}") + 1])
        except ValueError:
            return {}
    scrivi_csv(cart / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga"], [
        {"id": "P2", "pagina": "2", "stato": "aperto", "nota": "", "pdf": "x", "md": "the ratio AB is high", "riga": "1"}])
    proposte = cart / "_raw" / "proposte-giudici.csv"
    scrivi_csv(proposte, ["id", "prima", "dopo", "commento", "quando"],
               [{"id": "P2", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"}])
    lancia(lavoro, pdf, azione="prepara")
    m_r = _json_d(lancia(lavoro, pdf, azione="messaggio")[1])
    scrivi_csv(proposte, ["id", "prima", "dopo", "commento", "quando"],
               [{"id": "P2", "prima": "AB", "dopo": "A-B", "commento": "composta", "quando": "2026-01-01"}])
    rc_r, out_r = lancia(lavoro, pdf, "--impronta", m_r.get("impronta") or "-", "--testo", "sì", azione="risposta")
    r_r = _json_d(out_r)
    codice_r = (m_r.get("voci") or ["r:P2:x"])[0]
    rc_d, out_d = lancia(lavoro, pdf, "--codice", codice_r, "--esito", "descritto", "--testo", "nel PDF c'e' A/B",
                         azione="rispondi")
    perche_r = ((r_r.get("alla_sessione") or [{}])[0]).get("perche", "")
    esito("un «sì» a una correzione proposta che revisione.py rifiuta va alla sessione con la ragione; la ragione, anche da rispondi, dice "
          "di riferirlo alla persona, senza l'invito a rifare le voci",
          rc_r == 0 and r_r.get("registrate") == []
          and [x.get("codice") for x in r_r.get("alla_sessione") or []] == [codice_r]
          and "il controllo in chat non puo' registrare questa voce" in perche_r and "va detto alla persona" in perche_r
          and rc_d != 0 and "va detto alla persona" in out_d
          and all("rilancia prepara" not in x and "si rifanno" not in x for x in (perche_r, out_d)),
          out_r[-800:] + out_d[-500:])

# ---- le parole della persona in un file: risposta e rispondi le leggono com'erano, a capo e virgolette compresi, senza
# la sola fine riga in coda. Sulla riga di comando un a capo o una virgoletta si perdono, e la persona dice una cosa
# diversa da quella che il programma legge
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno due tre", "", "Quattro cinque"]) + A, encoding="utf-8")
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {"id": f"P{k}", "pagina": "1", "md": md, "pdf": md, "nota": f"solo nel PDF: '{x}'", "riga": str(r),
         "tipo": "testo", "prima": "", "dopo": "", "esito": "", "chi": "", "quando": "", "commento": "",
         "stato": "aperto"} for k, (md, r, x) in enumerate([("due", 3, "x"), ("cinque", 5, "y")], 1)])
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — testo, pagina 1 [p:P1]", "", "**Risposta:** ",
         "", "### A.2 — testo, pagina 1 [p:P2]", "", "**Risposta:** ", ""]), encoding="utf-8")
    rc_m, o_m = lancia(lavoro, pdf, azione="messaggio")
    m_f = _json_di(o_m)
    parole = lavoro / "parole.txt"
    parole.write_text("no, qui c'è «due x»" + A + "e la \"x\" è in corsivo" + A, encoding="utf-8")
    rc_f, o_f = lancia(lavoro, pdf, "--impronta", m_f.get("impronta") or "-", "--file", str(parole), azione="risposta")
    r_f = _json_di(o_f)
    traccia_f = [json.loads(x) for x in (doc / "_raw" / "messaggi.jsonl").read_text(encoding="utf-8").splitlines()]
    detta = "no, qui c'è «due x»" + A + "e la \"x\" è in corsivo"
    esito("risposta --file legge le parole della persona com'erano, con l'a capo e le virgolette, senza la fine riga in "
          "coda: vanno cosi' alla sessione e nella traccia",
          rc_m == 0 and rc_f == 0 and [x.get("parole") for x in r_f.get("alla_sessione", [])] == [detta]
          and any(x.get("risposta_a") == m_f.get("impronta") and x.get("testo") == detta for x in traccia_f),
          o_m[-300:] + o_f[-600:])
    descr = lavoro / "descrizione.txt"
    descr.write_text("manca \"la virgola\" dopo due" + A, encoding="utf-8")
    rc_d, o_d = lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "descritto", "--file", str(descr), azione="rispondi")
    scritto_d = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    rc_e, o_e = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "descritto", "--file", str(descr), "--testo", "altro",
                       azione="rispondi")
    rc_g, o_g = lancia(lavoro, pdf, "--codice", "p:P2", "--esito", "descritto", "--file", str(lavoro / "non-c-e.txt"),
                       azione="rispondi")
    scritto_e = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    esito("rispondi --file scrive la descrizione com'era nel file; con --file e --testo insieme, o con un file che non "
          "c'e', non scrive niente",
          rc_d == 0 and "**Risposta:** descritto: manca \"la virgola\" dopo due" in scritto_d
          and rc_e != 0 and "--testo o --file" in o_e and rc_g != 0 and "non si legge" in o_g
          and "### A.2 — testo, pagina 1 [p:P2]\n\n**Risposta:** \n" in scritto_e,
          o_d[-300:] + o_e[-300:] + o_g[-300:] + scritto_e[-300:])
    # il documento al controllo in chat, che aspetta la persona: il ritiro di una correzione libera confermato adesso vale a
    # controllo finito, con go.py controllato, e go.py avanti non lo porta nel testo prima
    (doc / "_raw" / "go.json").write_text(json.dumps({"passi": {"pagina": {"chat": True, "voci": 2}}}),
                                          encoding="utf-8")
    lid_c = scrivi_libere(doc / "_raw", ("Quattro cinque", "Quattro, cinque", [1], "Quattro cinque"))[0]
    rc_l1, o_l1 = lancia(lavoro, pdf, "--codice", lid_c, "--esito", "ritira", azione="correggi")
    rc_l2, o_l2 = lancia(lavoro, pdf, "--conferma", _json_di(o_l1).get("impronta") or "-", azione="correggi")
    esito("con il controllo in chat che aspetta la persona la conferma del ritiro di una correzione libera dice che vale a "
          "controllo finito, con go.py controllato, e non fa lanciare go.py avanti",
          rc_l1 == 0 and rc_l2 == 0 and "il ritiro vale nel .md a controllo finito: go.py controllato" in o_l2
          and "lancia in background" not in o_l2, o_l1[-300:] + o_l2[-400:])

# la domanda di ogni tipo di voce: il «sì» della persona dice sempre che il .md e' corretto, e il messaggio lo chiede con
# queste parole, dopo l'estratto. Ogni voce si chiede da sola: la prova risponde «salta» e legge la domanda in fondo a
# ogni messaggio. Dove un «sì» non dice niente - un carattere che nessuna lettura ha riconosciuto - il messaggio non lo
# chiede, e un «sì» non registra. Di un testo che nel .md manca, dove il «sì» lo perderebbe, non c'e' un messaggio: lo guarda
# prima la sessione, e il controllo va avanti
_CODA_SI = " Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta»."
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    doc = lavoro / "doc"
    (doc / "_raw").mkdir(parents=True)
    pdf = doc / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_text(A.join(["# T", "", "Uno tow tre", "", "a teh end", "", "la portata $m_v$ sale", "",
                                          "Tre parole qui", "", "the ratio AB is high", "",
                                          "with glucono-α-lactone added"]) + A, encoding="utf-8")
    vuoti = {k: "" for k in ("prima", "dopo", "esito", "chi", "quando", "commento")}
    campi_reg = CAMPI_REG + ["pdf", "nota", "riga", "tipo"]
    del_giudice = {**vuoti, "stato": "aperto", "pagina": "1", "id": "T6", "md": "the ratio AB is high", "pdf": "x",
                   "nota": "", "riga": "11", "tipo": "testo"}
    # la voce della parte D la scrive prepara, da solo: con un altro punto vorrebbe pypdfium2, per il ritaglio
    scrivi_csv(doc / "_raw" / "registro.csv", campi_reg, [del_giudice])
    scrivi_csv(doc / "_raw" / "proposte-giudici.csv", CAMPI_PROP,
               [{"id": "T6", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"}])
    lancia(lavoro, pdf, azione="prepara")
    scrivi_csv(doc / "_raw" / "registro.csv", campi_reg, [del_giudice] + [
        {**vuoti, "stato": "aperto", "pagina": "1", **r} for r in (
            {"id": "T1", "md": "tow", "pdf": "two", "nota": "solo nel PDF: 'w'", "riga": "3", "tipo": "testo"},
            {"id": "T2", "md": "teh", "pdf": "the", "nota": "solo nel PDF: 'h'", "riga": "5", "tipo": "testo",
             "prima": "teh", "dopo": "the"},
            {"id": "T3", "md": "$m_v$", "pdf": "mw", "nota": "solo nel PDF: 'q'  solo nel .md: 'v'", "riga": "7",
             "tipo": "formula in linea"},
            {"id": "T4", "md": "(non presente)", "pdf": "Journal□of□Tests", "nota": "testo solo nel PDF", "riga": "",
             "tipo": "testo"},
            {"id": "T5", "md": "$m_v$", "pdf": "mν", "nota": "solo nel PDF: 'ν'  solo nel .md: 'v'", "riga": "7",
             "tipo": "formula in linea"},
            {"id": "T7", "md": "8", "pdf": "", "nota": "formule: numeri mancanti nella serie", "riga": "",
             "tipo": "numerazione"})])
    scrivi_csv(doc / "_raw" / "simboli.csv", CAMPI_SIM + ["carattere", "esempio"], [
        {"carattere": "A", "esempio": "with glucono-A-lactone added", "font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "3", "conferma": "", "chi": ""},
        {"font": "F1", "codice": "0042", "vale": "", "stato": "da decidere", "occorrenze": "2", "conferma": "",
         "chi": ""}])
    scrivi_csv(doc / "_raw" / "campione.csv", CAMPI_CAM, [
        {"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "Tre parole qui"},
        {"id": "K2", "tipo": "formula", "pagina": "1", "nel_md": "$$m_v = 1$$"}])
    voci_a = [["### A.1 — testo, pagina 1 [p:T1]"], ["### A.2 — testo, pagina 1 [p:T2]", "",
                                                      "(per chi vuole il dettaglio: `teh` → `the`)"],
              ["### A.3 — formula in linea, pagina 1 [p:T3]"], ["### A.4 — testo, pagina 1 [p:T4]"],
              ["### A.5 — formula in linea, pagina 1 [p:T5]"], ["### A.6 — numerazione, pagina 1 [p:T7]"]]
    voci_b = [["### B.1 — il carattere segnato in rosso è «α»? (3 volte) [s:F1 0041]"],
              ["### B.2 — che simbolo è il carattere segnato in rosso? (2 volte) [s:F1 0042]"]]
    voci_c = [["### C.1 — frase, pagina 1 [c:K1]"], ["### C.2 — formula, pagina 1 [c:K2]"]]
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""] + [x for v in voci_a for x in v + ["", "**Risposta:** ", ""]]
        + ["## B — Caratteri del PDF", ""] + [x for v in voci_b for x in v + ["", "**Risposta:** ", ""]]
        + ["## C — Campione a caso", ""] + [x for v in voci_c for x in v + ["", "**Risposta:** ", ""]]), encoding="utf-8")
    domande, messaggi, no_al_si, passate = {}, {}, None, []
    for _ in range(13):
        grezzo = lancia(lavoro, pdf, azione="messaggio")[1]
        m = _json_di(grezzo)
        if m.get("da_scrivere") and not passate:
            passate = [list(domande), m]
            continue
        chiave = (m.get("voci") or ["-"])[0]
        chiave = "r:T6" if chiave.startswith("r:T6:") else chiave
        if not m.get("messaggio") or chiave in domande:
            break
        domande[chiave] = m["messaggio"].rsplit(A, 1)[-1]
        messaggi[chiave] = m["messaggio"]
        r = _json_di(lancia(lavoro, pdf, "--impronta", m["impronta"], "--testo",
                            "sì" if chiave == "s:F1 0042" else "salta", azione="risposta")[1])
        if chiave == "s:F1 0042":
            no_al_si = r
    attese = {
        "p:T1": "Il .md è corretto?" + _CODA_SI, "p:T2": "Con la correzione il .md è corretto?" + _CODA_SI,
        "p:T3": "Il .md è corretto?" + _CODA_SI,
        "p:T5": "Il .md è corretto? Rispondi «sì» e il perché, oppure che vale il PDF, oppure «salta».",
        "p:T7": "Il .md è corretto?" + _CODA_SI,
        "r:T6": "Con la correzione il .md è corretto?" + _CODA_SI,
        "s:F1 0041": "Il .md è corretto? Rispondi «sì», oppure scrivimi il simbolo che vedi, oppure «salta».",
        "s:F1 0042": "Che simbolo vedi? Scrivimelo, oppure rispondi «salta».",
        "c:K1": "Il .md è corretto?" + _CODA_SI, "c:K2": "Il .md è corretto?" + _CODA_SI}
    for chiave in sorted(attese):
        esito(f"la domanda in fondo al messaggio di {chiave} e' quella del suo tipo di voce, sul .md",
              domande.get(chiave) == attese[chiave], f"{domande.get(chiave)!r} al posto di {attese[chiave]!r}")
    al_suo_posto, alla_sessione = passate or ([], {})
    esito("un testo che nel .md manca, al suo posto fra le voci, non diventa un messaggio: va alla sessione per intero, con la copia del .md e il comando "
          "che la mostra; senza una decisione torna dopo le altre voci",
          al_suo_posto == ["p:T1", "p:T2", "p:T3"] and "messaggio" not in alla_sessione and m.get("da_scrivere") == alla_sessione["da_scrivere"]
          == [{"codice": "p:T4", "pagina": "1", "nel_pdf": "Journal of Tests"}]
          and Path(m["copia"]).read_text(encoding="utf-8") == (doc / "testo.md").read_text(encoding="utf-8")
          and bool(re.search(r'riscrivi\.py" mostra ".*doc\.pdf" --voci p:T4$', m["mostra"])), str([al_suo_posto, alla_sessione, m])[-1500:])
    esito("il messaggio di ogni voce ha una domanda sola, in fondo, dopo l'estratto del .md; un carattere del PDF dice che cosa vale nel .md, e un "
          "«sì» a un carattere senza simbolo non registra niente",
          set(domande) == set(attese) and all(x.count("?") == 1 for x in messaggi.values())
          and all(re.search(r"^(?:Il|Nel) \.md,? (?:ora|porta|non c'è)", x, re.M) for x in messaggi.values())
          and "Nel .md non c'è, nella serie delle formule: 8." in messaggi.get("p:T7", "")
          and r"\textcolor{#c8102e}{\textbf{α}}" in messaggi.get("s:F1 0041", "")
          and (no_al_si or {}).get("registrate") == [] and (no_al_si or {}).get("saltate") == ["s:F1 0042"],
          json.dumps([messaggi, no_al_si], ensure_ascii=False)[-3000:] + grezzo[-600:])

# il segno di un punto va sui caratteri che la verifica ha trovato diversi, non sul pezzo che somiglia di piu': due virgole
# sulla stessa riga, e quella che manca nel .md e' la seconda. Con la posizione scritta il rosso sta sotto di lei; senza, o
# con una pagina che non porta piu' quel carattere in quel posto, si torna a cercare. Dove al PDF manca il segno, il solo
# giallo sul posto
SEGNO = r"""
import json, sys, types
from pathlib import Path
sys.path.insert(0, sys.argv[1]); LAV = Path(sys.argv[2])
TESTO = "liquid coefficient, defined as D x r, and vapor"
class PG:
    originale = list(TESTO); ch = list(TESTO); n = len(TESTO); w, h = 600.0, 800.0
    x0 = [0.1 + 0.01 * k for k in range(n)]; x1 = [0.1 + 0.01 * k + 0.009 for k in range(n)]
    cy = [0.5] * n; alt = [0.012] * n; taglia = [10.0] * n; base = [398.0] * n
V = types.ModuleType("verifica"); V.Pagina = lambda doc, p: PG; sys.modules["verifica"] = V
import controllo as C, revisione as RV
fatti = []
class Img:
    size = (1000, 1000)
    def convert(self, m): return self
    def crop(self, b): self.box = b; return self
    def save(self, f): fatti[-1]["box"] = self.box; Path(f).write_bytes(b"x")
class Doc:
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=Img), get_bbox=lambda: (0, 0, 600, 800))
C.segna = lambda img, gialli, rossi, scala: fatti.append({"gialli": gialli, "rossi": rossi})
d = C.Doc(LAV / "doc" / "doc.pdf", None); cart = d.raw / "verifica-ritagli"; cart.mkdir(parents=True)
r = {"id": "V1", "pagina": "1", "tipo": "punteggiatura", "pdf": TESTO, "md": "liquid coefficient, defined as D x r and vapor",
     "nota": "punteggiatura solo nel PDF: ','  solo nel .md: ''", "prima": "", "dopo": ""}
prima, seconda = TESTO.index(","), TESTO.rindex(",")
(cart / "_zone.json").write_text(json.dumps({"V1.png": [1, 0.08, 0.47, 0.6, 0.53]}))
def prova(segni, r=r):
    f = cart / "_segni.json"; f.write_text(json.dumps(segni)); fatti.clear()
    come, out = C.segno_del_punto(d, Doc(), {}, r)
    x = fatti[-1] if fatti else {}
    dove = [next((k for k in range(PG.n) if abs(PG.x0[k] * 1000 - a) < 1), None) for a, b, y in x.get("rossi", [])]
    g = [(round(b[0] / 10 - 10), round(b[2] / 10 - 10)) for b in x.get("gialli", [])]
    return [come, dove, g]
def mezza(giallo):
    f = cart / "_segni.json"; fatti.clear()
    f.write_text(json.dumps({"V1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": giallo}} if giallo else {}))
    fatti.append({}); come, out = C.mezza_pagina(d, Doc(), r)
    return [come, len([x for x in fatti if x.get("gialli")])]
def zona(tipo, scatola):
    # nessun carattere scritto, e la ricerca per somiglianza che non trova niente: resta la scatola del punto
    (cart / "_segni.json").write_text("{}"); (cart / "_zone.json").write_text(json.dumps({"V1.png": scatola})); fatti.clear()
    fatti.append({}); prima_era = RV.ritaglia; RV.ritaglia = lambda *a, **k: None
    try:
        come, out = C.segno_del_punto(d, Doc(), {}, dict(r, tipo=tipo))
    finally:
        RV.ritaglia = prima_era
    return [come, len([x for x in fatti if x.get("gialli")]), "senza il giallo" in C.frase_del_segno(come, r)]
della_verifica = []
def voci_d():
    # una correzione proposta che aggiunge la virgola: con i caratteri della verifica solo se e' quella virgola
    f = cart / "_segni.json"; out = []
    for k in (prima, seconda):
        f.write_text(json.dumps({"V1": {"pagina": 1, "caratteri": [[k, ","]], "posto": None}}))
        x = dict(r, prima="D x r and", dopo="D x r, and")
        # la stessa correzione, scritta dalla verifica: il posto e' quello che lei dice
        della_verifica.append(C.segno_del_punto(d, Doc(), {}, dict(x, origine="lettura"))[0])
        out.append([RV.ritaglio_della_voce(d, Doc(), {}, x, LAV / "v.png"), C.segno_del_punto(d, Doc(), {}, x)[0]])
    return out
def righe():
    # due colonne: la riga di sinistra va da 0.1 a 0.3 con un vuoto fra due parole, quella di destra comincia a 0.5
    class DUE:
        w, h = 600.0, 800.0
        x0 = [0.1, 0.12, 0.15, 0.29, 0.5, 0.52]; x1 = [0.119, 0.139, 0.289, 0.3, 0.519, 0.6]
        n = 6; ch = list("abcdef"); cy = [0.5] * n; alt = [0.012] * n; taglia = [10.0] * n; base = [398.0] * n
    return RV.righe_intere(DUE, [1]) + RV.righe_intere(DUE, [5])
def altra_pagina():
    # una correzione su un carattere che sta nell'altra pagina del paragrafo: la scatola del punto li' non vale
    prese, vera = [], RV.ritaglia_sui_caratteri
    RV.ritaglia_sui_caratteri = lambda *a, scatola=None: prese.append(scatola) or "sul punto"
    try:
        for altrove in (True, False):
            (cart / "_segni.json").write_text(json.dumps({"V1": {"pagina": 1, "caratteri": [[prima, ","]], "posto": None, **({"altrove": True} if altrove else {})}}))
            RV.ritaglio_della_voce(d, Doc(), {}, dict(r, tipo="carattere illeggibile", prima="x", dopo="y"), LAV / "v.png")
    finally:
        RV.ritaglia_sui_caratteri = vera
    return [x is None for x in prese]
cerca = RV.ritaglia; RV.ritaglia = lambda *a, **k: "cercato"
print(json.dumps({"virgole": [prima, seconda], "altra pagina del punto": altra_pagina(),
    "esatto": prova({"V1": {"pagina": 1, "caratteri": [[seconda, ","]], "posto": [seconda, ","]}}),
    "manca": prova({"V1": {"pagina": 1, "caratteri": [], "posto": [seconda + 2, "a"]}}),
    "altra pagina": prova({"V1": {"pagina": 2, "caratteri": [[seconda, ","]], "posto": None}}),
    "altro carattere": prova({"V1": {"pagina": 1, "caratteri": [[seconda, ";"]], "posto": None}}),
    "altrove": prova({"V1": {"pagina": 7, "altrove": True, "caratteri": [[seconda, ","]], "posto": None}}),
    "riga": prova({"V1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [[k, TESTO[k]] for k in range(6)]}}, dict(r, tipo="tabella")),
    "cella": prova({"V1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [[k, TESTO[k]] for k in range(6)], "cella": [[2, TESTO[2]]]}}, dict(r, tipo="tabella")),
    "cella cambiata": prova({"V1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [[k, TESTO[k]] for k in range(6)], "cella": [[2, "@"]]}}, dict(r, tipo="tabella")),
    "manca nel md": prova({"V1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [[k, TESTO[k]] for k in range(6)]}}),
    "senza": prova({}), "rotto": prova({"V1": {"caratteri": "x"}}),
    "mezza": mezza([[seconda, ","], [seconda + 2, "a"]]), "mezza altra": mezza([[seconda, ";"]]), "mezza senza": mezza(None),
    "zona": zona("letto solo dall'immagine", [1, 0.4, 0.5, 0.5, 0.52]), "zona testo": zona("testo", [1, 0.4, 0.5, 0.5, 0.52]),
    "dubbio": prova({"V1": {"pagina": 1, "caratteri": [], "dubbio": True, "posto": [seconda, ","]}}), "voci": voci_d(), "della verifica": della_verifica, "tabella": zona("tabella", [1, 0.1, 0.2, 0.9, 0.6]),
    "righe": [round(x, 3) for x in righe()]}))
"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "segno.py").write_text(SEGNO, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", str(Path(t) / "segno.py"), str(QUI), t], capture_output=True,
                       env={**{k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")},
                            "VERBATIMD_LAVORO": t, "PYTHONIOENCODING": "utf-8"})
    try:
        S = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        S = {}
    v1, v2 = S.get("virgole", [0, 0])
    esito("il rosso di un punto sta sotto il carattere che la verifica ha indicato, la seconda virgola della riga e non la "
          "prima, e il giallo sulle parole attorno a lei; dove al PDF manca il segno c'e' il solo giallo sul posto",
          S.get("esatto", [None])[:2] == ["punto", [v2]] and S.get("manca", [None])[:2] == ["posto", []]
          and all(a > v1 and a <= v2 <= b for a, b in (S.get("esatto") or [0, 0, [(0, 0)]])[2])
          and len(S.get("manca", [0, 0, []])[2]) == 1, str(S) + r.stderr.decode("utf-8", "replace")[-900:])
    esito("una posizione di un'altra pagina, di un carattere che la pagina non ha piu' li', che manca o che non si legge, non "
          "si usa: il pezzo si cerca come prima",
          all(S.get(k, [None])[0] == "zona" and S[k][1] == [] for k in ("altra pagina", "altro carattere", "senza",
                                                                      "rotto")), str(S))
    esito("i caratteri che la verifica dice in un'altra pagina, come un numero che manca, si segnano li'; una riga di tabella che "
          "non torna e' in giallo, senza riga rossa",
          S.get("altrove", [None])[:2] == ["punto", [v2]] and S.get("riga", [None])[:2] == ["riga", []]
          and S.get("manca nel md", [None])[0] == "testo che manca"
          and len((S.get("riga") or [0, 0, []])[2]) == 1, str(S))
    esito("il ritaglio di una correzione il cui segno sta nell'altra pagina del paragrafo non prende la scatola del punto",
          S.get("altra pagina del punto") == [True, False], str(S.get("altra pagina del punto")))
    esito("nella riga di tabella che non torna il giallo resta su tutta la riga, e la riga rossa sta sotto la cella che la verifica dice; se "
          "la pagina li' porta un altro carattere, la riga rossa non c'e'",
          S.get("cella") == ["cella", [2], (S.get("riga") or [0, 0, 0])[2]] and S.get("cella cambiata", [None])[:2] == ["riga", []]
          and "sotto ciò che non torna" in _CC.frase_del_segno("cella", {}), str([S.get("cella"), S.get("riga")]))
    esito("un carattere in piu' del PDF che sta fra due uguali non ha la riga rossa, e la frase dice che e' in dubbio e non che al "
          "PDF manca",
          S.get("dubbio", [None])[:2] == ["in dubbio", []]
          and "non sa quale sia" in _CC.frase_del_segno("in dubbio", {}) and "non ha il segno" not in
          _CC.frase_del_segno("in dubbio", {}), str(S.get("dubbio")))
    esito("il segno di una correzione proposta, nella revisione e nel controllo, sta sui caratteri della verifica solo se sono proprio "
          "quelli che la correzione aggiunge: fra due virgole della riga lo dicono le parole attorno",
          S.get("voci") == [["cercato", "zona"], ["sul punto", "punto"]] and S.get("della verifica") == ["punto", "punto"],
          str([S.get("voci"), S.get("della verifica")]))
    esito("il testo che il .md non porta e' in giallo nella meta' della pagina; se la pagina non porta piu' "
          "quei caratteri, o la verifica non li ha scritti, la meta' resta senza giallo",
          S.get("mezza") == ["sotto segnata", 1] and S.get("mezza altra") == S.get("mezza senza") == ["sotto", 0], str(S))
    esito("un punto senza testo nel PDF mostra la sua zona, larga quanto la pagina: in giallo se e' una riga, senza il giallo, "
          "e detto, se e' alta come una tabella",
          S.get("zona") == ["zona intera", 1, False] and S.get("zona testo") == ["zona del punto", 1, False]
          and S.get("tabella") == ["zona senza giallo", 0, True], str(S))
    esito("un ritaglio stretto si allarga alle righe intere della sua colonna, e non entra in quella accanto",
          S.get("righe") == [0.1, 0.3, 0.5, 0.6], str(S.get("righe")))

# un collegamento nell'estratto del .md: la persona vede il testo che la pagina mostra, e non l'indirizzo; se il punto sta
# nell'indirizzo, o nelle quadre, lo vede com'e'. L'indirizzo non conta nella larghezza dell'estratto
def _visto(riga, pezzo, **k):
    x = _CC.tratto_leggibile(riga, pezzo, anche_senza_formule=True, **k)
    return "".join(p.get("testo", "<f>") for p in x["pezzi"]) if x else None


_LINK = "Tab. 1 e [READ](http://a.org/doi/10.1/x(2)y?a=1&b=2) sono lette, con $x$ dopo"
_LONTANO = "aa bb " + "[cc](http://a.org/" + "z" * 200 + ") dd ee ff"
esito("l'estratto del .md mostra di un collegamento il solo testo, anche con le parentesi nell'indirizzo e quando il pezzo e' il "
      "collegamento intero; con il punto dentro l'indirizzo lo mostra com'e'; un'immagine resta com'e'; un indirizzo lungo "
      "non toglie all'estratto il testo che gli sta attorno",
      _visto(_LINK, "sono") == "Tab. 1 e READ sono lette, con <f> dopo"
      and _visto(_LINK, "[READ](http://a.org/doi/10.1/x(2)y?a=1&b=2)", segno=(0, 0)) == "Tab. 1 e READ sono lette, con <f> dopo"
      and "[READ](http://a.org" in (_visto(_LINK, "a=1") or "") and _visto("uno ![f](a.png) due", "due") == "uno ![f](a.png) due"
      and _visto(_LONTANO, "ee") == "aa bb cc dd ee ff",
      str([_visto(_LINK, "sono"), _visto(_LINK, "a=1"), _visto("uno ![f](a.png) due", "due"), _visto(_LONTANO, "ee")]))
# cio' che il .md aggiunge alla pagina non sta nell'estratto: il segno di una nota, gli asterischi di una didascalia, il collegamento al
# ritaglio di una formula. La persona li direbbe un errore del testo
esito("l'estratto del .md non mostra il segno di una nota o di un titolo, gli asterischi di una didascalia e il collegamento al ritaglio di una formula, "
      "e una frase del campione nemmeno; un maggiore e un asterisco della pagina restano",
      _visto("> a note on gels", "note") == "a note on gels" and _visto("## 2. Methods", "Methods") == "2. Methods"
      and _visto("*Figure 1: gels, * p < 0.05.*", "gels") == "Figure 1: gels, * p < 0.05."
      and _visto("see [(8): image from the original PDF](formulas/p001-eq01.png) here", "here") == "see  here" and _visto("x > 3 here", "here") == "x > 3 here"
      and _CC.campione_da_disegnare(types.SimpleNamespace(md=QUI / "manca.md"), {"tipo": "frase", "nel_md": "> a note"}) == [r"\text{a note}"],
      str([_visto("> a note on gels", "note"), _visto("*Figure 1: gels, * p < 0.05.*", "gels"),
           _CC.campione_da_disegnare(types.SimpleNamespace(md=QUI / "manca.md"), {"tipo": "frase", "nel_md": "> a note"})]))

# le parole che il giallo prende attorno a un carattere, su pagine disposte a mano: la riga di un pedice e' quella della sua
# lettera, e non quella di sotto; il giallo non passa nella colonna accanto; una scritta di traverso si mostra girata, con il
# giallo sulle sue parole e senza riga rossa; la zona di tre caratteri si mostra con la pagina in tutta la larghezza
PAROLE = r"""
import json, sys, types
from pathlib import Path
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
sys.path.insert(0, sys.argv[1]); LAV = Path(sys.argv[2])
import controllo as C, revisione as RV
def pagina(car, dritto=True):
    # (carattere, x0, base, corpo), in punti su una pagina di 600 x 800; la scatola larga e' alta 1.2 corpi
    pg = types.SimpleNamespace(w=600.0, h=800.0, ch=[x[0] for x in car])
    pg.originale = list(pg.ch); pg.x0 = [x[1] / 600 for x in car]; pg.x1 = [(x[1] + 0.5 * x[3]) / 600 for x in car]
    pg.base = [float(x[2]) for x in car]; pg.taglia = [float(x[3]) for x in car]; pg.orx = [float(x[1]) for x in car]
    pg.alt = [1.2 * x[3] / 800 for x in car]; pg.cy = [1 - (x[2] + 0.3 * x[3]) / 800 for x in car]
    pg.dritto = [dritto] * len(car); return pg
def riga(testo, x, base, corpo=10):
    return [(ch, x + 5 * k, base, corpo) for k, ch in enumerate(testo)]
def parole(pg, k):
    p, i = RV.riga_e_parole(pg, k); return ["".join(pg.ch[j] for j in w) for w in p], i
# «Dl and» con la l pedice, e sotto un'altra riga; a destra la colonna accanto
sopra = riga("as D", 100, 500) + [("l", 120, 497, 7)] + riga(" and so", 124, 500) + riga("other column", 300, 500)
pg = pagina(sopra + riga("next line n here", 100, 488))
pedice = parole(pg, 4)
# un simbolo che il PDF scrive con un codice che per Python e' uno spazio, ma che sulla pagina si vede
delta = parole(pagina(riga("so \x1fT=0 now", 100, 500)), 4)
pg2 = pagina(riga("word", 100, 500) + riga("far", 130, 500)); vicino = parole(pg2, 0)
visti = {}
class Img:
    size = (1200, 1600)
    def convert(self, m): return self
    def crop(self, b): visti["box"] = b; return self
    def rotate(self, g, expand): visti["giro"] = g; return self
    def save(self, f): pass
class Doc:
    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=Img), get_bbox=lambda: (0, 0, 600, 800))
C.segna = lambda img, gialli, rossi, scala: visti.update(gialli=len(gialli), rossi=len(rossi), alto=[g[3] - g[1] for g in gialli])
def traverso(su):
    testo = "from site on [21] See the end"
    pg = pagina([(ch, 580, 200 + (5 * k if su else -5 * k), 10) for k, ch in enumerate(testo)], dritto=False)
    k = testo.index("1"); visti.clear()
    come = RV.ritaglia_sui_caratteri(Doc(), {0: pg}, {"pagina": 1, "caratteri": [[k, "1"]], "posto": None}, LAV / "x.png",
                                     scatola=(0.1, 0.4, 0.5, 0.5))
    return [come, visti["giro"], visti["gialli"], visti["rossi"]]
def stretta(scatola):
    pg = pagina(riga("(8)", 500, 500)); visti.clear()
    come = RV.ritaglia_sui_caratteri(Doc(), {0: pg}, {"pagina": 1, "caratteri": [[1, "8"]], "posto": None}, LAV / "x.png", scatola=scatola)
    b = visti["box"]; return [come, b[0] == 0 and b[2] == 1200, b[3] - b[1] >= 0.08 * 1600]
def scatola_alta():
    # un simbolo il cui font dichiara una scatola alta tre righe, centrata su quella di sotto
    car = riga("so xy now", 100, 500); pg = pagina(car); giuste = parole(pg, 4)
    pg.alt[3] = 40 / 800; pg.cy[3] = 1 - 490 / 800
    g = C.scatole_per_riga(pg, [3, 4], 600, 800)
    return [parole(pg, 3) == giuste, parole(pg, 4) == giuste, len(g), g[0][3] - g[0][1] < 20, C.centro_e_altezza(pg, 4) == (pg.cy[4], pg.alt[4])]
def due_virgole():
    # due virgole del punto sulla stessa riga, con le basi a cavallo di un mezzo punto
    car = riga("a,b,c", 100, 398.0); car[1] = (",", 105, 398.51, 10); car[3] = (",", 115, 398.49, 10)
    pg = pagina(car); visti.clear()
    RV.ritaglia_sui_caratteri(Doc(), {0: pg}, {"pagina": 1, "caratteri": [[3, ","], [1, ","]], "posto": None}, LAV / "x.png")
    return visti["rossi"]
def parentesi_grande():
    # una parentesi il cui font ha l'origine in cima al disegno: la pagina ne ha misurato l'inchiostro, sulla riga di «xy»
    pg = pagina(riga("above it", 100, 512) + riga("so (xy", 100, 500))
    k = 11; pg.base[k] = 510.0; pg.cy[k] = 1 - 505 / 800; pg.inchiostro = {k: (1 - 502 / 800, 16 / 800)}
    g = C.scatole_per_riga(pg, [k], 600, 800)[0]
    return [parole(pg, k)[0], round(800 - g[1]), round(800 - g[3]), round(800 * (1 - C.dove_sottolineare(pg, k, 0))),
            round(800 * (1 - C.dove_sottolineare(pg, k + 1, 0)))]
def fascia():
    # un font che dichiara una scatola di 1,63 corpi, con le righe a 1,3: il giallo di una riga non copre le altre due
    pg = pagina(riga("above", 100, 513) + riga("this", 100, 500) + riga("below", 100, 487))
    pg.alt = [16.3 / 800] * 14
    x0, y0, x1, y1 = C.scatole_per_riga(pg, [5, 6, 7, 8], 600, 800)[0]
    # la riga di sopra sta fino alla sua linea di base, e quella di sotto comincia sopra la sua di un'altezza di lettera
    return [y0 >= 800 - 513 + 2.5, y1 <= 800 - 487 - 7.6, y0 <= 800 - 500 - 7.6, y1 >= 800 - 500 + 2.5]
def a_capo(x, base_sopra):
    # cio' che il .md ha in piu' sta fra «isotherm», in fondo a una riga, e «model», in testa a quella dopo
    pg = pagina(riga("The Langmuir isotherm", x, base_sopra) + riga("model can be", 100, 487)); n = len("The Langmuir isotherm")
    visti.clear(); prima = C.scatole_per_riga; presi = []
    C.scatole_per_riga = lambda pg, ks, W, H: presi.extend(ks) or prima(pg, ks, W, H)
    try:
        for car in ([], [[n, "m"]]):
            presi.append("|"); RV.ritaglia_sui_caratteri(Doc(), {0: pg}, {"pagina": 1, "caratteri": car, "posto": [n, "m"]}, LAV / "x.png")
    finally:
        C.scatole_per_riga = prima
    return "".join(k if k == "|" else pg.ch[k] for k in presi)
def titolo():
    # la stessa riga sopra, tutta in un altro font: e' un titolo, anche se sta vicino
    pg = pagina(riga("The Langmuir isotherm", 100, 500) + riga("model can be", 100, 487)); n = len("The Langmuir isotherm")
    fuori = []
    for f in ("Corsivo", "Testo"):
        pg.font = [f] * n + ["Testo"] * 12; fuori.append(len(RV.fine_della_riga_sopra(pg, n, None)))
    pg.base[:n] = [507.0] * n; pg.cy = [1 - (b + 3) / 800 for b in pg.base]; pg.alt = [16.3 / 800] * len(pg.alt)
    return fuori + [len(RV.fine_della_riga_sopra(pg, n, None))]
print(json.dumps({"titolo": titolo(), "grande": parentesi_grande(), "fascia": fascia(), "a capo": [a_capo(100, 500), a_capo(100, 560), a_capo(400, 500)], "alta": scatola_alta(), "delta": delta, "due": due_virgole(), "pedice": pedice, "vicino": vicino, "su": traverso(True), "giu": traverso(False),
                  "stretta": stretta((0.83, 0.37, 0.86, 0.38)), "larga": stretta((0.4, 0.3, 0.9, 0.5))}))
"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "parole.py").write_text(PAROLE, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", str(Path(t) / "parole.py"), str(QUI), t], capture_output=True,
                       env={**{k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")},
                            "VERBATIMD_LAVORO": t, "PYTHONIOENCODING": "utf-8"})
    try:
        S = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        S = {}
    esito("la riga di un pedice e' quella della sua lettera, senza le parole della riga di sotto, e finisce dove comincia la "
          "colonna accanto; due parole vicine stanno nella stessa riga",
          S.get("delta") == [["so", "\x1fT=0", "now"], 1] and S.get("pedice") == [["as", "Dl", "and", "so"], 1] and S.get("vicino") == [["word", "far"], 0],
          str(S) + r.stderr.decode("utf-8", "replace")[-700:])
    esito("un simbolo il cui font dichiara una scatola alta piu' righe sta nella riga della sua linea di base, e il giallo e' alto una "
          "riga; un carattere con la scatola giusta tiene la sua",
          S.get("alta") == [True, True, 1, True, True], str(S.get("alta")))
    esito("il giallo di una riga copre le sue lettere intere e nessuna di quelle sopra e sotto, anche se il font dichiara una scatola "
          "piu' alta del passo fra le righe", S.get("fascia") == [True] * 4, str(S.get("fascia")))
    esito("una parentesi grande, con l'origine in cima al disegno, sta nella riga del suo inchiostro: il giallo la copre, e la riga rossa "
          "le sta sotto; di un carattere comune sta sotto la linea di base",
          S.get("grande") == [["so", "(xy"], 512, 492, 494, 499], str(S.get("grande")))
    esito("la riga sopra scritta tutta in un altro font, o piu' lontana del passo fra le righe, e' un titolo o un altro capoverso, e il "
          "giallo non la prende", S.get("titolo") == [0, 16, 0], str(S.get("titolo")))
    esito("dove il .md ha in piu' qualcosa fra due righe il giallo prende la fine di una e l'inizio dell'altra; non quando la riga "
          "sopra e' di un altro capoverso o di un'altra colonna, ne' quando c'e' un carattere da sottolineare",
          S.get("a capo") == ["|Langmuirisothermmodelcanbe|modelcanbe", "|modelcanbe|modelcanbe", "|modelcanbe|modelcanbe"],
          str(S.get("a capo")))
    esito("due segni del punto sulla stessa riga hanno due righe rosse, anche con le linee di base a cavallo di mezzo punto",
          S.get("due") == 2, str(S.get("due")))
    esito("una scritta di traverso si mostra girata nel suo verso, con il giallo e senza riga rossa, anche se la zona del punto "
          "e' altrove",
          S.get("su") == ["di traverso", -90, 1, 0] and S.get("giu") == ["di traverso", 90, 1, 0], str(S))
    esito("un punto la cui zona e' di tre caratteri si mostra con la pagina in tutta la larghezza e qualche riga attorno; una "
          "zona larga resta la sua",
          S.get("stretta") == ["sul punto", True, True] and S.get("larga", [0, True])[1] is False, str(S))

# una frase del campione che finisce a meta' del testo di un collegamento porta una quadra che la pagina non ha: si legge
# come nella riga intera, che e' quella del .md di adesso anche quando sopra e' entrato un paragrafo
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    (Path(t) / "doc" / "testo.md").write_text("# T\n\n(53) Neri, A. [Pori dei gel: una misura](http://a.org/x) e altro\n\nab ab\n",
                                              encoding="utf-8")
    _dl = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    _fl = [_CC.frase_come_si_legge(_dl, {"nel_md": x, "riga": r}) for x, r in (
        ("(53) Neri, A. [Pori dei gel:", "3"), ("una misura](http://a.org/x) e altro", "3"), ("[ab", "5"), ("ab", "5"),
        ("[senza riga", ""))]
    _dl.md.write_text(_dl.md.read_text(encoding="utf-8").replace("# T\n", "# T\n\nUn paragrafo aggiunto.\n"), encoding="utf-8")
    _fl.append(_CC.frase_come_si_legge(_dl, {"nel_md": "(53) Neri, A. [Pori dei gel:", "riga": "3"}))
    esito("una frase del campione tagliata a meta' di un collegamento si mostra senza la quadra e senza l'indirizzo, anche dopo che sopra e' "
          "entrato un paragrafo; se nella riga non c'e', o c'e' due volte, o la riga non si sa, resta com'e'",
          _fl == ["(53) Neri, A. Pori dei gel:", "una misura e altro", "[ab", "ab", "[senza riga", "(53) Neri, A. Pori dei gel:"], str(_fl))

# un carattere del PDF nel .md: si mostra il posto, con il valore proposto o con la lettera che il .md porta li'; se il posto non e'
# uno solo, o vi sta un comando, il messaggio non dice del .md cio' che non sa, e chiede del carattere
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _ds = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    _rs = {"font": "F1", "codice": "U+0061", "carattere": "a", "vale": "α", "esempio": "the wide angle a between the fins"}
    _ss = []
    for _md in ("the wide angle $\\alpha$ between the fins", "the wide angle α between the fins", "the wide angle a between the fins",
                "the wide angle α between the fins\n\nthe wide angle α between the fins", "other text"):
        (Path(t) / "doc" / "testo.md").write_text(_md + "\n", encoding="utf-8")
        _x = _CC.simbolo_nel_md(_ds, _rs)
        _ss.append(_x and _x[0][_x[1]:_x[2]])
    esito("un carattere del PDF si mostra nel .md in un posto solo, con il valore proposto o con la lettera che il .md porta li'; di un comando "
          "LaTeX, o di due posti uguali, il programma non dice dove sta",
          _ss == [None, "α", "a", None, None], str(_ss))

# cio' che una correzione cambia si vede: un collegamento messo, tolto o con un altro indirizzo non si nasconde
esito("nell'anteprima di una correzione il collegamento che la correzione mette, toglie o cambia si vede con il suo indirizzo, "
      "anche insieme alle parole attorno; uno che la correzione non tocca si legge come testo",
      "(http://altro.org/a)" in _visto("vedi [READ](http://altro.org/a) qui con altro", "[READ](http://altro.org/a)", segno=(5, 32))
      and "(http://altro.org)" in _visto("Vedi [READ](http://altro.org) Qui", "Vedi [READ](http://altro.org) Qui", segno=(0, 33))
      and _visto("vedi [READ](http://a.org) qui tre", "tre", segno=(30, 33)) == "vedi READ qui tre",
      str(_visto("vedi [READ](http://altro.org/a) qui con altro", "[READ](http://altro.org/a)", segno=(5, 32))))

# il segno di una correzione proposta e' quello della verifica solo se la correzione cambia proprio quei caratteri
_pq = _CC.la_proposta_cambia_quelli
esito("con una correzione che aggiunge i caratteri che la verifica ha segnato, o che toglie dal .md il segno che al PDF manca, il "
      "segno e' quello della verifica; con una che cambia altro si cerca il suo posto",
      _pq({"prima": "a b", "dopo": "a, b"}, {"caratteri": [[9, ","]]}) and _pq({"prima": "a. b", "dopo": "a b"}, {"caratteri": []})
      and not _pq({"prima": "coefficient x", "dopo": "coefficients x"}, {"caratteri": [[9, ","]]})
      and not _pq({"prima": "ab", "dopo": "cd"}, {"caratteri": []}), "")
_fv = (QUI / "verifica.py").read_text(encoding="utf-8")
esito("il file dei caratteri di ogni punto ha lo stesso nome in verifica.py, che lo scrive, e in controllo.py, che lo legge, e i "
      "tipi di punto senza testo nel PDF sono quelli che verifica.py apre",
      f'SEGNI_DEI_PUNTI = "{_CC.SEGNI_DEI_PUNTI}"' in _fv and all(f'self.punto("{x}"' in _fv for x in _CC.SENZA_TESTO_NEL_PDF), "")

import revisione as _RVM  # noqa: E402
_RVN = _RVM.nota_del_riquadro

# le note sotto un ritaglio della revisione: ogni riquadro senza la riga rossa ha la sua, e quello con la riga nessuna
esito("ogni riquadro della revisione senza la riga rossa dice perche' non c'e', e «sul punto» non dice niente",
      all(_RVN(x, "ab", "ac") for x in ("sul posto", "in dubbio", "di traverso", "sulla riga", "senza riquadro"))
      and not _RVN("sulla cella", "ab", "ac") and "sotto la cella" in _RVM.DOVE_GUARDARE["sulla cella"]
      and not _RVN("sul punto", "ab", "ac") and not _RVN("", "ab", "ac"), "")

# una virgola messa subito dopo un collegamento: il collegamento si legge allo stesso modo nei due disegni
esito("con un segno aggiunto subito dopo un collegamento il .md di adesso e la correzione lo mostrano allo stesso modo",
      _visto("see [B](http://b.org) and more", ")", segno=(20, 21)) == "see B and more"
      and _visto("see [B](http://b.org), and more", ",", segno=(21, 22)) == "see B, and more",
      str(_visto("see [B](http://b.org) and more", ")", segno=(20, 21))))

# i testi del PDF che nel .md mancano, pagina per pagina; un carattere del PDF che nel .md non si ritrova; l'«ok» a una formula
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (lavoro / "doc" / "testo.md").write_text("# T" + A + A + "$$" + r"\dot{m}_v = \frac{1}{2}\rho" + "$$" + A, encoding="utf-8")
    vuoti = {k: "" for k in ("prima", "dopo", "esito", "chi", "quando", "commento")}
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {**vuoti, "id": f"N{k}", "stato": "aperto", "pagina": p, "md": "(non presente)", "pdf": x, "riga": "", "tipo": tipo, "nota": "la nota",
         "commento": _CC.persona.commento_descritto("Ada Neri", "2026-01-01", "sta sotto il titolo") if k == 3 else ""}
        for k, (p, x, tipo) in enumerate((("1", "Journal of Tests", "testo fuori da ogni zona"), ("2", "A lost note", "zona non usata"),
                                          ("1", "A lost paragraph", "testo scartato")), 1)])
    scrivi_csv(lavoro / "doc" / "_raw" / "simboli.csv", CAMPI_SIM, [
        {"font": "F1", "codice": "0041", "vale": "α", "stato": "proposta", "occorrenze": "3", "conferma": "", "chi": ""}])
    scrivi_csv(lavoro / "doc" / "_raw" / "campione.csv", CAMPI_CAM, [
        {"id": "K1", "tipo": "formula", "pagina": "1", "nel_md": r"$$\dot{m}_v = \frac{1}{2}\rho$$", "esito": "errore",
         "chi": "Prova", "quando": "2026-01-01", "commento": "x"}])
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""]
        + [x for k in (1, 2, 3) for x in (f"### A.{k} — un testo che manca, pagina {2 if k == 2 else 1} [p:N{k}]", "", "**Risposta:** ", "")]
        + ["## B — Caratteri del PDF", "", "### B.1 — il carattere segnato in rosso è «α»? (3 volte) [s:F1 0041]", "",
           "**Risposta:** ", ""]), encoding="utf-8")
    giri = [_json_di(lancia(lavoro, pdf, azione="messaggio")[1]) for _ in range(3)]
    m2 = giri[2]
    ok = _CC.anteprima_campione_ok(_CC.Doc(pdf, None), "c:K1", "Prova", "")
    esito("i testi che nel .md mancano vanno alla sessione quelli di una pagina insieme, da qualunque punto vengano, con cio' che la persona ne aveva gia' detto; e nessuno "
          "e' chiuso",
          [[(x["codice"], x["pagina"], x["nel_pdf"], "sta sotto il titolo" in "".join(x.get("avvisi", []))) for x in m.get("da_scrivere", [])] for m in giri]
          == [[("p:N1", "1", "Journal of Tests", False), ("p:N3", "1", "A lost paragraph", True)], [("p:N2", "2", "A lost note", False)], []]
          and giri[0]["mostra"].endswith('--voci "p:N1,p:N3"') and not any(_CC.risposta_del_blocco(b) for b in _CC.blocchi_del_file((lavoro / "controllo-doc.md").read_text(encoding="utf-8"))),
          str(giri)[-1500:])
    esito("di un carattere del PDF che nel .md non si ritrova il messaggio non dice che cosa il .md porta, e chiede del carattere",
          m2.get("voci") == ["s:F1 0041"] and "Il .md ora" not in m2.get("messaggio", "")
          and "Il carattere segnato in rosso è «α»? Rispondi «sì»" in m2.get("messaggio", ""), str(m2)[-600:])
    esito("l'anteprima dell'«ok» a una formula del campione la disegna, e non la scrive a parole",
          "$$" in ok.get("messaggio", "") and r"\frac{1}{2}" in ok.get("messaggio", "") and "Il .md è corretto?" in ok["messaggio"]
          and "[pedice" not in ok["messaggio"], str(ok)[-600:])

# i testi tolti con una figura: la domanda parla di etichette, e non di testate
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (lavoro / "doc" / "testo.md").write_text("# T" + A + A + "![Figure 4](figures/p001-fig02.png)" + A, encoding="utf-8")
    for quanti in (2, 1):
        scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
            {**vuoti, "id": f"E{k}", "stato": "aperto", "pagina": "1", "md": "(non presente)", "pdf": x, "riga": "", "tipo": _CC.TESTO_TOLTO, "nota": "come un'etichetta"}
            for k, x in enumerate(["Gel A", "low load at first, then high load"][:quanti], 1)])
        (lavoro / "controllo-doc.md").write_text(A.join(["# Controllo — doc", "", "## A — Punti aperti", ""] + [
            x for k in range(1, quanti + 1) for x in (f"### A.{k} — testo tolto con una figura, pagina 1 [p:E{k}]", "", "**Risposta:** ", "")]), encoding="utf-8")
        m = _json_di(lancia(lavoro, pdf, azione="messaggio")[1]).get("messaggio", "")
        esito(f"di {quanti} testi tolti con una figura il messaggio dice che il programma li ha presi per etichette, e la domanda dice che un'etichetta nel .md non va e una frase si'",
              m.count("che il programma ha preso per un'etichetta di una figura: «") == quanti and "testata" not in m
              and ("Senza questi testi" if quanti == 2 else "Senza questo testo") + " il .md è corretto? Un'etichetta che si legge nella figura nel .md non va;" in m, m)
esito("la verifica chiama i testi tolti con una figura, e un disegno che manca, come il controllo, e di una parentesi che la formula ha altrove il messaggio dice le due forme",
      all(x in (QUI / "verifica.py").read_text(encoding="utf-8") for x in (f'TESTO_TOLTO = "{_CC.TESTO_TOLTO}"', f'DISEGNO_CHE_MANCA = "{_CC.DISEGNO_CHE_MANCA}"', *(f'= "{x}"' for x in _CC.PUNTI_DI_FIGURA)))
      and _CC.punto_a_parole("parentesi in un altro posto: nel PDF «G(x)», nel .md «(Gx)»") == "Nella formula una parentesi sta in un altro posto: nel PDF «G(x)», nel .md «(Gx)».", "")
fuori_ = [_CC.che_cosa_ha({"tipo": "testo fuori ordine", "nota": n_}) for n_ in (_CC.SEGUITO_DI_UN_ALTRO + ": nel .md sta da solo", "un testo che nel .md continua un paragrafo", None, _CC.SENZA_INIZIO + ", e il suo inizio non gli sta prima")]
esito("di un testo fuori ordine il messaggio dice se lo dice la lettura, con le parole della verifica, la frase, che non ha il suo inizio, o la pagina", f'SENZA_INIZIO = "{_CC.SENZA_INIZIO}"' in (QUI / "verifica.py").read_text(encoding="utf-8") and "comincia a metà di una frase" in fuori_[3] and
      f'"{_CC.SEGUITO_DI_UN_ALTRO}: nel .md ' in (QUI / "verifica.py").read_text(encoding="utf-8") and "non è certo di quale" in fuori_[0]
      and fuori_[1] == fuori_[2] == _CC.PUNTI_DI_FIGURA["testo fuori ordine"][0], fuori_)
esito("di una cella con piu' caratteri a un'altra altezza la frase li dice tutti, ognuno per intero",
      _CC.punto_a_parole("cella riga 2, colonna 3: apici e pedici diversi: 'S': nel PDF è pedice, nel .md è in linea; '−1/4': nel PDF è apice, nel .md è in linea")
      == "Nel PDF «S» è a pedice, nel .md è in linea. Nel PDF «−1/4» è ad apice, nel .md è in linea.", "")

# i punti sulle figure: i disegni che mancano vanno alla sessione, con il file dell'immagine gia' salvata; ogni altro si chiede da solo, con le sue parole
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw" / "verifica-ritagli").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (lavoro / "doc" / "testo.md").write_text("# T" + A + A + "![Figure 4](figures/p001-fig02.png)" + A + A + "Some words." + A, encoding="utf-8")
    FUORI = [f"figures/p001-fuori-10-{k}0-90-{k}9.png" for k in (2, 6)]
    INTERA, DUE_GIUSTE = "figures/p001-intera-10-20-90-29.png", "figures/p001-con-10-20-50-60.png figures/p001-senza-50-20-90-40.png"
    PUNTI = [("G1", "disegno che manca", FUORI[0], "(non presente)", ""), ("G2", "disegno che manca", FUORI[1], "(non presente)", ""),
             ("G3", "figura saltata dalla lettura", "(un disegno)", "![Figure 4](figures/p001-fig02.png)", "3"), ("G4", "figura a pezzi", "(una figura in 2 pezzi)", "![Figure 4](figures/p001-fig02.png)", "3"),
             ("G5", "scritta di una figura fuori dall'immagine", INTERA, "(non presente)", ""), ("G6", "figura senza nome", "Grafico 3", "![Figure 4](figures/p001-fig02.png)", "3"),
             ("G8", "due figure con lo stesso nome", "Figure 4", "![Figure 4](figures/p001-fig02.png)", "3"), ("G9", "figura fuori posto", "Figure 4", "![Figure 4](figures/p001-fig02.png)", "3"),
             ("G7", "pannello di un'altra figura", DUE_GIUSTE, "![Figure 4](figures/p001-fig02.png)", "3")]
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {**vuoti, "id": i, "stato": "aperto", "pagina": "1", "md": m, "pdf": p, "riga": r, "tipo": tipo, "nota": "un disegno"} for i, tipo, p, m, r in PUNTI])
    (lavoro / "controllo-doc.md").write_text(A.join(["# Controllo — doc", "", "## A — Punti aperti", ""]
                                                     + [x for k, (i, tipo, *_) in enumerate(PUNTI, 1) for x in (f"### A.{k} — {tipo}, pagina 1 [p:{i}]", "", "**Risposta:** ", "")]), encoding="utf-8")
    primo_, detti_, risposte_ = _json_di(lancia(lavoro, pdf, azione="messaggio")[1]), [], []
    for parole in ("sì", "sì", "sì", "sì", "sì", "sì", "il pannello è della figura di sotto"):
        m = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        detti_.append((m.get("voci"), m.get("messaggio") or ""))
        risposte_.append(_json_di(lancia(lavoro, pdf, "--impronta", m.get("impronta") or "-", "--testo", parole, azione="risposta")[1]))
    esito("i disegni che mancano in una pagina vanno insieme alla sessione, ognuno con il file dell'immagine gia' salvata",
          [(x["codice"], x["nel_pdf"]) for x in primo_.get("da_scrivere", [])] == [("p:G1", FUORI[0]), ("p:G2", FUORI[1])] and "messaggio" not in primo_, str(primo_))
    esito("ogni altro punto su una figura si chiede da solo, con la domanda che e' la sua, senza chiamarlo un testo",
          [v for v, _ in detti_] == [[f"p:G{k}"] for k in (3, 4, 5, 6, 8, 9, 7)] and "ha lo stesso nome di un'altra" in detti_[4][1] and "divide un testo che le gira intorno" in detti_[5][1] and all("testo del PDF" not in x for _, x in detti_) and "aveva saltato questo disegno" in detti_[0][1]
          and "Con questa figura il .md è corretto? Un logo" in detti_[0][1] and "un'immagine per pezzo" in detti_[1][1] and "Così il .md è corretto?" in detti_[1][1]
          and "nell'immagine del .md non c'è" in detti_[2][1] and "nel .md non ha un nome" in detti_[3][1] and "può essere di quella che ha sotto" in detti_[6][1], str(detti_))
    esito("il «sì» chiude il punto; altre parole vanno alla sessione con i file delle immagini gia' salvate", [r.get("registrate") for r in risposte_] == [["p:G3"], ["p:G4"], ["p:G5"], ["p:G6"], ["p:G8"], ["p:G9"], []]
          and [(v["codice"], v["nel_pdf"]) for v in risposte_[6].get("alla_sessione", [])] == [("p:G7", DUE_GIUSTE)], str(risposte_))
    try:
        from PIL import Image as _Im
    except ImportError:
        print("nota  la cornice intorno a un disegno non si prova: a questo Python manca PIL")
    else:
        _df = _CC.Doc(pdf, None)
        (_df.raw / "verifica-ritagli" / "_zone.json").write_text(json.dumps({"G1.png": [1, 0.3, 0.4, 0.6, 0.5]}), encoding="utf-8")
        _foglio = types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=lambda: _Im.new("RGB", (600, 800), "white")))
        come, dove_ = _CC.segno_del_punto(_df, [_foglio], {}, {"id": "G1", "pagina": "1", "tipo": "disegno che manca", "pdf": FUORI[0], "md": "(non presente)"})
        with _Im.open(dove_) as im_:
            rossi_ = [k for k, c_ in enumerate(im_.convert("RGB").getdata()) if c_ == _CC.ROSSO]
            larga_, alta_, x_, y_ = *im_.size, [k % im_.width for k in rossi_], [k // im_.width for k in rossi_]
        esito("il ritaglio di un disegno e' largo quanto la pagina, con un poco di pagina sopra e sotto, e il disegno sta in una cornice rossa",
              come == "cornice" and larga_ == 600 and 300 <= alta_ <= 330 and 170 <= min(x_) <= 180 <= 360 <= max(x_) <= 370 and 110 <= min(y_) <= 120 and 200 <= max(y_) <= 210
              and "cornice rossa" in _CC.frase_del_segno(come, {"prima": "", "dopo": "", "nota": "", "pdf": "", "md": ""}), (come, larga_, alta_, min(x_), max(x_), min(y_), max(y_)))

# un testo intero che nel .md manca: il messaggio lo scrive come il PDF, e dice che l'estratto e' il contorno del posto
_rm = {"nota": "solo nel PDF: 'Emailannaexampleorg'  solo nel .md: ''", "md": "S. N. Rossi Center", "tipo": "testo",
       "pdf": "a 12345, UAE□□E-mail: anna@example.org□□S. N. Ro"}
esito("un testo del PDF che nel .md manca si legge come il PDF lo scrive, e il punto dice che manca; un carattere solo, o un testo che "
      "il .md ha scritto in un altro modo, no",
      _CC.punto_a_parole(_rm["nota"], _rm["pdf"]) == "Nel PDF c'è «E-mail: anna@example.org», nel .md no." and _CC.manca_nel_md(_rm)
      and not _CC.manca_nel_md(dict(_rm, nota="solo nel PDF: 'x'  solo nel .md: ''"))
      and not _CC.manca_nel_md(dict(_rm, nota="solo nel PDF: 'Emailluigi'  solo nel .md: 'Email'"))
      and _CC.punto_a_parole("solo nel PDF: 'Altrotesto'", _rm["pdf"]) == "Nel PDF c'è «Altrotesto», nel .md no.",
      _CC.punto_a_parole(_rm["nota"], _rm["pdf"]))
esito("la correzione di un carattere illeggibile ha il segno sul carattere che il PDF porta, anche se ne scrive un altro",
      _pq({"tipo": "carattere illeggibile", "prima": "\ufffd x", "dopo": "Φ x"}, {"caratteri": [[4, "\x1f"]]})
      and not _pq({"tipo": "testo", "prima": "\ufffd x", "dopo": "Φ x"}, {"caratteri": [[4, "\x1f"]]}), "")

# un testo che manca prende i puntini solo se la verifica ne ha segnato piu' di quanto il registro ne porta
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw" / "verifica-ritagli").mkdir(parents=True)
    _dm = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    def _lungo(pdf, segnati):
        (_dm.raw / "verifica-ritagli" / _CC.SEGNI_DEI_PUNTI).write_text(json.dumps(
            {"M": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [[i, x] for i, x in enumerate(segnati)]}}), encoding="utf-8")
        return _CC.testo_che_manca(_dm, {"id": "M", "pagina": "1", "pdf": pdf})
    esito("un testo che nel .md manca finisce con i puntini solo se e' tagliato: un trattino a capo non lo fa sembrare piu' lungo",
          _lungo("Journal of inter□ national", "Journalofinter\x02national") == "Journal of inter national"
          and _lungo("Journal of", "JournalofTests") == "Journal of…"
          and _CC.come_e_scritto("a" * 60, "b " + "a" * 60 + " c") == "a" * 60 + "…", _lungo("Journal of inter□ national", "Journalofinter\x02national"))

# tre caratteri illeggibili nella stessa riga di una tabella, ognuno con il suo punto; una cella che ha un pedice in linea
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw" / "verifica-ritagli").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    _testa = "| Serial number | Material | $T_{h}$ (\ufffdC) | $T_{c}$ (\ufffdC) | $T_{a}$,in (\ufffdC) | $RH_{in}$ |"
    _cella = "| No.1 | Silica gel | 50 | 20 | 0.42 | 60 |"
    (lavoro / "doc" / "testo.md").write_text(A.join(["# T", "", _testa, "|---|---|---|---|---|---|", _cella, "| No.2 | Silica gel | 40 | 20 | 0.42 | 60 |", "",
                                                             "In un solo \ufffd posto."]), encoding="utf-8")
    posti = [i for i, x in enumerate(_testa) if x == "\ufffd"]
    vuoti = {k: "" for k in ("prima", "dopo", "esito", "chi", "quando", "commento")}
    _rotti = [{**vuoti, "id": f"R{n}", "stato": "aperto", "pagina": "1", "riga": "3", "tipo": "carattere illeggibile",
               "pdf": "l number Material Th (\u00b0C) Tc (\u00b0C) Ta,in (\u00b0C) RHin\u25a1\u25a1No.1 Comp", "nota": f"nota {n}",
               "md": _testa[max(0, q - 40):q + 40]} for n, q in enumerate(posti)]
    _riga = {**vuoti, "id": "C1", "stato": "aperto", "pagina": "1", "riga": "3", "tipo": "tabella", "pdf": "TainC",
             "md": "T_{a} ,in (\ufffdC)", "nota": "riga 1 della tabella: cella riga 1, colonna 5: apici e pedici diversi: 'i': nel PDF è "
             "pedice, nel .md è in linea"}
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [*_rotti, _riga])
    (lavoro / "doc" / "_raw" / "verifica-ritagli" / _CC.SEGNI_DEI_PUNTI).write_text(json.dumps(
        {**{f"R{n}": {"pagina": 1, "caratteri": [[7 + n, "\x03"]], "posto": None, "giallo": [], "nel_md": [3, q]}
            for n, q in enumerate(posti)}, "C1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [], "simili": "A occhio i due segni si confondono."}}), encoding="utf-8")
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""]
        + [x for k, i in enumerate(("R0", "R1", "R2", "C1"), 1)
           for x in (f"### A.{k} — voce, pagina 1 [p:{i}]", "", "**Risposta:** ", "")]), encoding="utf-8")
    messaggi = []
    for _ in range(4):
        m = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        messaggi.append(m.get("messaggio") or "")
        lancia(lavoro, pdf, "--impronta", m.get("impronta") or "-", "--testo", "salta", azione="risposta")
    _d = _CC.Doc(pdf, None)
    # il tratto segna in rosso il solo carattere del punto: cio' che gli sta prima dice quale dei tre e'
    prima_del_rosso = [x.split("\\textcolor", 1)[0] for x in messaggi[:3]]
    esito("di tre caratteri illeggibili della stessa riga il messaggio segna ognuno il suo, e non la prima parola che le due letture "
          "scrivono diversa",
          [("T_{h}" in x, "T_{c}" in x, "T_{a}" in x) for x in prima_del_rosso]
          == [(True, False, False), (True, True, False), (True, True, True)]
          and all(x.count("\\textcolor") == 1 and "\\textbf{\ufffd}" in x for x in messaggi[:3]), str(messaggi[:3])[-1500:])
    esito("di due segni che a occhio si confondono il messaggio porta cio' che la verifica ha scritto accanto al punto, prima del testo; di ogni altro punto niente",
          "A occhio i due segni si confondono." in messaggi[3].split("Il .md ora")[0] and not any("A occhio" in x for x in messaggi[:3])
          and _CC.segni_che_si_confondono(_d, None) == [] == _CC.segni_che_si_confondono(_d, {"id": "R0"}), messaggi[3])
    esito("di una cella di tabella con un pedice in linea il messaggio disegna la cella, e dice quale carattere e a che altezza sta",
          "Nel PDF «i» è a pedice, nel .md è in linea." in messaggi[3] and "T_{a}" in messaggi[3] and "$$" in messaggi[3]
          and _CC.cella_nel_md(_d, _riga)[0] == 3 and _CC.cella_nel_md(_d, _riga)[1][slice(*_CC.cella_nel_md(_d, _riga)[2:])]
          == "$T_{a}$,in (\ufffdC)", messaggi[3])
    esito("una cella che nella sua colonna sta due volte non si disegna, perche' la riga della nota puo' non essere quella del .md; e "
          "nemmeno una che non c'e', o una nota senza cella",
          _CC.cella_nel_md(_d, dict(_riga, md="0.42", nota="cella riga 2, colonna 5: x")) is None
          and _CC.cella_nel_md(_d, dict(_riga, md="40", nota="cella riga 9, colonna 5: x"))[0] == 6
          and _CC.cella_nel_md(_d, dict(_riga, md="altro")) is None and _CC.cella_nel_md(_d, dict(_riga, nota="riga 1")) is None, "")
    # due caratteri nella riga, il primo a 12 e il secondo proprio al posto 40: la finestra non dice quale sia
    _due = "At constant \ufffd the sample was held at 25 " + "\ufffdC for one hour, and then it was cooled in air to room"
    _incerto = dict(_rotti[0], md=_due[:52], pdf="Rate \u25a1T was high in the sample held")
    esito("il pezzo di un carattere illeggibile e' la parola a meta' delle due finestre; se nella finestra del .md puo' essere uno o "
          "l'altro di due non si sceglie, e di una finestra del PDF tagliata si prende tutto",
          [_CC.differenza(r)[1].count("\ufffd") for r in _rotti] == [1] * 3 and _CC.differenza(_rotti[1])[0] == "Tc (\u00b0C) Ta,in"
          and _CC.differenza(dict(_rotti[1], md="niente"))[1] == "niente" and _CC.illeggibile_a_meta(_incerto) is None
          and _CC.illeggibile_a_meta(dict(_incerto, md=_due[:80]))[0] == "Rate T was high in the sample held",
          str([[_CC.differenza(r) for r in _rotti], _CC.illeggibile_a_meta(_incerto)]))
    # la voce mostra lo stesso pezzo che la risposta sostituisce
    _chieste = {k[2:]: v["per_la_pagina"] for k, v in voci_da_chiedere(lavoro, pdf).items()}
    esito("il pezzo che il messaggio mostra e' quello che la risposta sostituisce, per un carattere illeggibile e per una cella",
          all(_chieste[x["id"]]["md"] == _CC.pezzo_del_punto(_d, x) for x in (*_rotti, _riga))
          and _CC.pezzo_del_punto(_d, _riga) == "$T_{a}$,in (\ufffdC)", str(_chieste))
    _pezzi = [_CC.pezzo_del_punto(_d, r) for r in _rotti]
    _sue = [_CC.riga_del_pezzo(_d, r, x) for r, x in zip(_rotti, _pezzi)]
    # dove la finestra non dice quale dei due sia, lo dice la verifica con la riga e la colonna
    (lavoro / "doc" / "testo.md").write_text(_due, encoding="utf-8")
    (lavoro / "doc" / "_raw" / "verifica-ritagli" / _CC.SEGNI_DEI_PUNTI).write_text(json.dumps(
        {f"R{n}": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [], "nel_md": [1, q]} for n, q in enumerate((12, 40))}),
        encoding="utf-8")
    _di_due = [_CC.pezzo_del_punto(_d, dict(_incerto, id=f"R{n}", riga="1", md=_due[:80])) for n in (0, 1)]
    # una tabella di righe corte: la finestra ne prende tre, e il registro porta la riga dove comincia la tabella
    _corte = ["| a | b |", "|---|---|", *[f"| r{k} | v |" for k in range(6)], "| T | 20 \ufffdC |", "| z | 9 |"]
    (lavoro / "doc" / "testo.md").write_text(A.join(_corte), encoding="utf-8")
    (lavoro / "doc" / "_raw" / "verifica-ritagli" / _CC.SEGNI_DEI_PUNTI).write_text(json.dumps(
        {"R0": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [], "nel_md": [9, _corte[8].index("\ufffd")]}}), encoding="utf-8")
    _q = " ".join(_corte).index("\ufffd")
    _in_fondo = dict(_rotti[0], riga="1", md=" ".join(_corte)[_q - 40:_q + 40])
    _corta = (_CC.pezzo_del_punto(_d, _in_fondo), _CC.riga_del_pezzo(_d, _in_fondo, _CC.pezzo_del_punto(_d, _in_fondo)))
    esito("il pezzo che la risposta sostituisce porta il carattere del punto, sta una volta sola nella riga, e la riga e' la sua",
          _corta == ("\ufffdC", "| T | 20 \ufffdC |") and _di_due == ["constant \ufffd the", "\ufffdC"] and
          [_testa.index(x) <= q < _testa.index(x) + len(x) for x, q in zip(_pezzi, posti)] == [True] * 3
          and [_testa.count(x) for x in _pezzi] == [1] * 3 and _sue == [_testa] * 3,
          str([_pezzi, _di_due, _corta]))

# i messaggi sui numeri che il .md non porta: quale numero il ritaglio segna
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw" / "verifica-ritagli").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (lavoro / "doc" / "testo.md").write_text("# T" + A, encoding="utf-8")
    vuoti = {k: "" for k in ("prima", "dopo", "esito", "chi", "quando", "commento", "riga", "pdf")}
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {**vuoti, "id": f"Q{n}", "stato": "aperto", "pagina": "1", "tipo": tipo, "md": md, "nota": nota} for n, (tipo, md, nota) in enumerate((
            ("numerazione", "31, 32", "formule: numeri mancanti nella serie"), ("numerazione", "4", "formule: la serie non comincia da 1"),
            ("rimando", "formula 19", "citata nel testo, ma nel .md non c'e' nessuna formula con questo numero"),
            ("numerazione", "2", "formule: la serie non comincia da 1")))])
    (lavoro / "doc" / "_raw" / "verifica-ritagli" / _CC.SEGNI_DEI_PUNTI).write_text(json.dumps(
        {"Q0": {"pagina": 7, "altrove": True, "caratteri": [], "posto": None, "giallo": [[3, "("]], "vicino": "23"},
         "Q1": {"pagina": 2, "altrove": True, "caratteri": [[3, "1"]], "posto": None, "giallo": [], "numero": "1"},
         "Q3": {"pagina": 2, "altrove": True, "caratteri": [], "posto": None, "giallo": [[3, "("]], "vicino": "3.2"}}), encoding="utf-8")
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""]
        + [x for k in range(4) for x in (f"### A.{k + 1} — voce, pagina 1 [p:Q{k}]", "", "**Risposta:** ", "")]), encoding="utf-8")
    messaggi = []
    for _ in range(4):
        m = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        messaggi.append(m.get("messaggio") or "")
        lancia(lavoro, pdf, "--impronta", m.get("impronta") or "-", "--testo", "salta", azione="risposta")
    esito("di un numero che nel .md manca il messaggio dice quale numero il ritaglio segna, e che non e' quello, se il PDF non lo porta",
          "31, 32" in messaggi[0] and "non lo trova nemmeno nel testo del PDF: nel ritaglio il giallo segna il numero 23" in messaggi[0]
          and "la serie delle formule comincia da 4, e non da 1." in messaggi[1] and "la riga rossa sta sotto il numero 1 del PDF" in messaggi[1]
          and "comincia da 3.2, e non da 3.1." in messaggi[1] and "formula 19" in messaggi[2] and "ritaglio il" not in messaggi[2] and "rossa" not in messaggi[2]
          and "segna il numero 23" in _CC.frase_del_segno("numero vicino, 23", {}), str(messaggi))

# una formula scritta su piu' righe fra due «$$»: la riga di mezzo non ha un «$», e si disegna, qualunque sia il tipo della voce
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _mezzo, _breve = r"\begin{array}{c} T_{a} |_{t = 0} = T_{a, a m b} \\ T_{d} |_{t = 0} = T_{d, i n i} \end{array}", r"E = m c^{2} + \mu T_{a}"
    _strada = "The data are in C:\\Program Files\\Fluent of the PC, as given."
    (Path(t) / "doc" / "testo.md").write_text(A.join(["# T", "", "$$", _mezzo, r"\tag{6}", "$$", "", "$$", _breve, "$$", "", _strada]), encoding="utf-8")
    _dl2 = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    _righe = [{"id": f"L{n}", "stato": "aperto", "pagina": "1", "riga": riga, "tipo": tipo, "md": md, "pdf": "x", "prima": "", "dopo": "", "nota": nota}
              for n, (riga, tipo, md, nota) in enumerate((
                  ("3", "apice/pedice", f"$$ {_mezzo} \\tag{{6}} $$", "'0': nel PDF è in linea, nel .md è pedice"),
                  ("8", "apice/pedice", f"$$ {_breve} $$", "'2': nel PDF è in linea, nel .md è apice"),
                  ("12", "testo", "Files\\Fluent of the PC", "solo nel PDF: 'x'  solo nel .md: ''")))]
    scrivi_csv(Path(t) / "doc" / "_raw" / "registro.csv", list(_righe[0]) + ["esito", "chi", "quando", "commento"],
               [{**x, "esito": "", "chi": "", "quando": "", "commento": ""} for x in _righe])
    (Path(t) / "controllo-doc.md").write_text(A.join(["# Controllo — doc", "", "## A — Punti aperti", ""] + [
        x for k in range(3) for x in (f"### A.{k + 1} — voce, pagina 1 [p:L{k}]", "", "**Risposta:** ", "")]), encoding="utf-8")
    _pdf = Path(t) / "doc" / "doc.pdf"
    _pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    _mostrate = []
    for _ in range(3):
        m = _json_di(lancia(Path(t), _pdf, azione="messaggio")[1])
        _mostrate.append(m.get("messaggio") or "")
        lancia(Path(t), _pdf, "--impronta", m.get("impronta") or "-", "--testo", "salta", azione="risposta")
    esito("di una formula a parte il messaggio non scrive mai il LaTeX come testo, lunga o breve che sia; un percorso di Windows in una "
          "frase resta testo",
          all("textbackslash" not in x and "\\_" not in x and "\\text{c" not in x for x in _mostrate[:2]) and "\\begin{array}" in _mostrate[0]
          and "\\mu" in _mostrate[1] and "textbackslash" in _mostrate[2] and "\\text{" in _mostrate[2], str(_mostrate))

# due celle uguali nella stessa colonna: quale sia lo dice la verifica, e se non lo dice nessuna si segna e nessuna si corregge
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw" / "verifica-ritagli").mkdir(parents=True)
    _tb = ["| Sample | Uptake | T |", "|---|---|---|", "| Aa | 0.35 | 6 |", "| Bb | 0.42 | 7 |", "| Cc | 0.61 | 5 |", "| Ee | 0.42 | 8 |"]
    (Path(t) / "doc" / "testo.md").write_text(A.join(["# T", "", *_tb]), encoding="utf-8")
    _db = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    _segni = Path(t) / "doc" / "_raw" / "verifica-ritagli" / _CC.SEGNI_DEI_PUNTI
    def _di_cella(md, posto):
        _segni.write_text(json.dumps({"B1": {"pagina": 1, "caratteri": [], "posto": None, "giallo": [], **({"cella_md": posto} if posto else {})}}))
        x = {"id": "B1", "tipo": "tabella", "pagina": "1", "riga": "3", "md": md, "pdf": "24", "prima": "", "dopo": "",
             "nota": "riga 5 della tabella: cella riga 5, colonna " + ("3" if md == "5" else "2") + ": nel PDF, in quella posizione"}
        c, pezzo = _CC.cella_nel_md(_db, x), _CC.pezzo_del_punto(_db, x)
        return c and c[0], pezzo, _CC.riga_del_pezzo(_db, x, pezzo), len(_CC.tabella_da_disegnare(_db, x)[1])
    _celle = [_di_cella("0.42", [8, 1]), _di_cella("0.42", None), _di_cella("0.42", [5, 1]), _di_cella("5", None)]
    esito("di due celle uguali nella stessa colonna il messaggio segna quella che la verifica ha scritto, e la correzione va li'; se non l'ha "
          "scritta, o li' il .md porta altro, si mostra la tabella intera e la correzione non si scrive; una cella che sta anche dentro "
          "un altro numero resta la sua",
          _celle == [(8, "0.42", _tb[5], 0), (None, "0.42", "", 5), (None, "0.42", "", 5), (7, "5", _tb[4], 0)], str(_celle))

# un punto sulla tabella intera la mostra tutta, e uno su una riga mostra la riga com'e' nel .md
with tempfile.TemporaryDirectory() as t:
    lavoro = Path(t)
    (lavoro / "doc" / "_raw" / "verifica-ritagli").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    _t = ["| Symbol | mass transfer rate |", "|---|:---:|", "| $T_{a}$ | 25 % |", "| eff | effective value |"]
    (lavoro / "doc" / "testo.md").write_text(A.join(["# T", "", *_t, "", "Dopo | la tabella."]), encoding="utf-8")
    vuoti = {k: "" for k in ("prima", "dopo", "esito", "chi", "quando", "commento")}
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {**vuoti, "id": f"Y{n}", "stato": "aperto", "pagina": "1", "riga": "3", "tipo": tipo, "md": md, "nota": nota, "pdf": "0 caratteri nel PDF"}
        for n, (tipo, md, nota) in enumerate((
            ("tabella", "17 caratteri nel .md", "solo nel PDF: ''  solo nel .md: '25'"),  # il conto della tabella intera
            ("tabella", "eff | effectivevalue", "riga 3 della tabella: nel PDF questa riga non ha gli stessi caratteri: mancano 'x', y"),
            ("tabella ricostruita", "| Symbol | mass", "tabella ricostruita dal testo del PDF")))])
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", ""]
        + [x for k in range(3) for x in (f"### A.{k + 1} — voce, pagina 1 [p:Y{k}]", "", "**Risposta:** ", "")]), encoding="utf-8")
    messaggi = []
    for _ in range(3):
        m = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        messaggi.append(m.get("messaggio") or "")
        lancia(lavoro, pdf, "--impronta", m.get("impronta") or "-", "--testo", "salta", azione="risposta")
    _dt = _CC.Doc(pdf, None)
    esito("un punto sulla tabella intera ne mostra tutte le righe, e non un conto di caratteri; uno su una riga mostra quella, con i "
          "suoi spazi; la riga dei trattini e il testo dopo non ci sono",
          all(all(x in messaggi[k] for x in ("mass transfer rate", "T_{a}", "effective value")) for k in (0, 2))
          and "caratteri nel .md" not in messaggi[0] and "è un'immagine o un disegno" in messaggi[0] and "c'è «25»" not in messaggi[0] and "effective value" in messaggi[1] and "mass transfer rate" not in messaggi[1]
          and not any("---" in x or "la tabella." in x for x in messaggi)
          # righe che la verifica non ha confrontato, o che nel .md non si ritrovano: la tabella intera, e mai un messaggio vuoto
          and [len(_CC.tabella_da_disegnare(_dt, {"tipo": "tabella", "riga": "3", "md": x, "nota": n})[1]) for x, n in (
              ("", "riga 2 della tabella: righe da 2 a 7 non confrontabili cella per cella dopo la differenza"),
              ("altro", "riga 3 della tabella: x"), ("eff | effectivevalue", "riga 3 della tabella: x"))] == [3, 3, 1]
          and _CC.tabella_da_disegnare(_dt, {"tipo": "testo", "riga": "3", "md": "eff", "nota": ""}) == (None, []), str(messaggi))
    esito("di una tabella che nel testo del PDF non c'e' il messaggio lo dice, e di una che c'e' dice i caratteri che non tornano, senza "
          "farli passare per un testo",
          "è un'immagine o un disegno" in _CC.tabella_a_parole({"tipo": "tabella", "pdf": "0 caratteri nel PDF", "nota": "solo nel PDF: ''"})
          and _CC.tabella_a_parole({"tipo": "tabella", "pdf": "9 caratteri nel PDF", "nota": "solo nel PDF: 'ab'  solo nel .md: ''"})
          .endswith("e non di posto: solo nel PDF «ab».") and _CC.tabella_a_parole({"tipo": "tabella", "pdf": "TainC", "nota": ""}) == ""
          and _CC.tabella_a_parole({"tipo": "testo", "pdf": "0 caratteri nel PDF"}) == "", "")
    # due formule a parte nello stesso punto, con la finestra del registro tagliata a meta' della seconda
    _due_f = ["$$", r"\begin{aligned} \frac{\Delta T}{T_R} &= -0.0027 T_{in} \\ &\quad +.3847 \end{aligned}", r"\tag{1}", "$$", "", "$$",
              r"\frac{\Delta T}{\Delta X} = -6.8 T_{in}", r"\tag{2}", "$$", "", "$$", "z = 1", "$$"]
    (lavoro / "doc" / "testo.md").write_text(A.join(["# T", "", *_due_f]), encoding="utf-8")
    _finestra = "$$ " + " ".join(_due_f[1:3]) + " $$ $$ " + _due_f[6][:20]
    _formule = _CC.formule_del_punto(_dt, {"riga": "3", "md": _finestra})
    esito("un punto su due formule a parte, che il registro taglia a meta', le mostra tutte e due intere dal .md; se li' il .md porta altro, "
          "nessuna",
          len(_formule) == 2 and r"\tag{1}" in _formule[0] and _formule[1].endswith(r"-6.8 T_{in} \tag{2}") and "$" not in "".join(_formule)
          and _CC.formule_del_punto(_dt, {"riga": "3", "md": "$$ altra = 1 $$"}) == []
          and _CC.formule_del_punto(_dt, {"riga": "3", "md": "testo"}) == [], str(_formule))
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], [
        {**vuoti, "id": "Z0", "stato": "aperto", "pagina": "1", "riga": "3", "tipo": "formula", "md": _finestra, "pdf": "TTR0027",
         "nota": "solo nel PDF: ''  solo nel .md: '...'"}])
    scrivi_csv(lavoro / "doc" / "_raw" / "simboli.csv", CAMPI_SIM + ["letture_C", "letture_B"], [
        {"font": "F1", "codice": "E103", "vale": "", "stato": "da decidere", "occorrenze": "106", "conferma": "", "chi": "",
         "letture_C": "fi×102, f×4", "letture_B": ""}])
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## A — Punti aperti", "", "### A.1 — voce, pagina 1 [p:Z0]", "", "**Risposta:** ", "",
         "## B — Caratteri del PDF", "", "### B.1 — che carattere e' (106 volte) [s:F1 E103]", "", "**Risposta:** ", ""]), encoding="utf-8")
    messaggi = []
    for _ in range(2):
        m = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        messaggi.append(m.get("messaggio") or "")
        lancia(lavoro, pdf, "--impronta", m.get("impronta") or "-", "--testo", "salta", azione="risposta")
    esito("il messaggio di due formule tagliate dal registro le disegna, e chiede se il .md e' corretto; quello di un carattere che le letture "
          "leggono in due modi li dice",
          "non sa disegnare" not in messaggi[0] and messaggi[0].count("$$") == 4 and "Il .md è corretto?" in messaggi[0]
          and "non concordano: 102 volte «fi», 4 volte «f»." in messaggi[1] and "nessuna lettura" not in messaggi[1], str(messaggi))
    esito("di un carattere che le letture leggono in modi diversi si dice quali; di uno che nessuna legge, niente",
          _CC.letture_a_parole({"letture_C": "fi×102, f×4"}) == "102 volte «fi», 4 volte «f»"
          and _CC.letture_a_parole({"letture_C": "", "letture_B": "×××1"}) == "una volta «××»" and _CC.letture_a_parole({}) == "",
          str([_CC.letture_a_parole({"letture_C": "fi×102, f×4"}), _CC.letture_a_parole({"letture_B": "×××1"})]))

# un segno protetto da una barra rovesciata si vede da solo; in una formula, e davanti a una lettera, la barra resta
_protetta = r"| error \|W\| of 5\% | $\{x\}$ | C:\Temp |"
_tolta = _CC.tratto_leggibile(_protetta, _protetta, "", largo=len(_protetta), anche_senza_formule=True, segno=(0, 0))
esito("una barra rovesciata che protegge un segno non si mostra, e nelle formule e davanti a una lettera resta; se la correzione cambia lei, "
      "si vede",
      "".join(p.get("testo", "<" + p.get("formula", "") + ">") for p in _tolta["pezzi"]) == r"| error |W| of 5% | <\{x\}> | C:\Temp |"
      and _visto(r"a \| b", "\\|", segno=(2, 4)) == r"a \| b" and _visto(r"a \| b", "b") == "a | b", str(_tolta))

# una frase lunga del campione, con una formula e un collegamento, e una riga di tabella: il messaggio le porta intere
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _lunga = ("The dots of the plot are the weights taken by Neri et al.$^{15}$ The curves of the two beds stay close to the weights "
              "of the first week and of the second one, as [Rossi](http://a.org/x) found, and this says that the beds were weighed well.")
    _tab = "| " + " | ".join(f"valore numero {k}" for k in range(14)) + " |"
    (Path(t) / "doc" / "testo.md").write_text(A.join(["# T", "", "Prima. " + _lunga + " Dopo.", "", _tab]), encoding="utf-8")
    _dc = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    _intere = [" ".join(_CC.campione_da_disegnare(_dc, {"tipo": "frase", "nel_md": x, "riga": r})) for x, r in ((_lunga, "3"), (_tab, "5"))]
    esito("una frase del campione si mostra intera, dalla prima parola all'ultima, e cosi' una riga di tabella: il «sì» vale per tutto cio' "
          "che il ritaglio ha in giallo",
          all(x in _intere[0] for x in ("The dots", "{^{15}}", "first week", "second", "Rossi", "weighed well.")) and "a.org" not in _intere[0]
          and "…" not in _intere[0] + _intere[1] and all(f"numero {k} " in _intere[1] for k in range(14)), str(_intere))

# la riga di una voce del campione e' quella del .md di adesso, anche quando sopra e' entrato un paragrafo
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    (Path(t) / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4" + A.encode())
    (Path(t) / "doc" / "testo.md").write_text((A + A).join(["# T", "Aggiunto dopo.", "Una frase sola.", "Altro testo.", "Una frase sola."]) + A, encoding="utf-8")
    _dc = _CC.Doc(Path(t) / "doc" / "doc.pdf", None)
    _righe = [_CC.riga_del_campione(_dc, {"nel_md": x, "riga": r}) for x, r in (("Una frase sola.", "3"), ("Una frase sola.", "9"), ("Altro testo.", "5"), ("Non c'è più.", "3"))]
    esito("la riga di una voce del campione e' quella del .md di adesso; fra due paragrafi uguali quello piu' vicino alla riga di allora; di una frase "
          "che non c'e' piu', nessuna", _righe == [5, 9, 7, None], str(_righe))

# una correzione della rilettura che cambia piu' posti li numera: un «sì» a ogni numero e' il «sì» al messaggio, e ogni altra risposta
# va alla rilettura com'e', che la manda alla sessione. Le parole della persona le arrivano accanto, per la traccia, che scrive lei. Qui la
# rilettura e' finta, e dice che cosa le arriva
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _dr, _arriva, _vera = _CC.Doc(Path(t) / "doc" / "doc.pdf", None), [], sys.modules.get("rilettura")
    sys.modules["rilettura"] = types.SimpleNamespace(risposta=lambda d, m, testo, chi, parole: _arriva.append((testo, parole)) or {"registrate": []})
    _rispose, _uscite = (("1:si 2:si", 2), ("1: ok, 2: ok, 3: ok", 3), ("1: sì", 0), ("1:si 2:zero 3:si", 3), ("1:si", 2), ("1:si 2:si", 3), ("sì", 2),
                         ("1: salta 2: salta", 2)), io.StringIO()
    with contextlib.redirect_stdout(_uscite):
        for _k, (_parole, _posti) in enumerate(_rispose):
            _CC.messaggi_del(_dr).write_text(json.dumps({"impronta": f"ril{_k}", "voci": ["t:a", "p:b"], "rilettura": "t:a", "messaggio": (A + A).join(
                ["**Correzione 1 di 3** · p. 2 · ritaglio 1", *(x for i in range(_posti) for x in (f"**{i + 1}.** · pagina 2", "Prima:", "$$x$$")), "Va bene così?"])},
                ensure_ascii=False) + A, encoding="utf-8")
            _CC.risposta_controllo(_dr, f"ril{_k}", _parole, "Prova")
            if not _k:
                _traccia_r = [json.loads(x).get("testo") for x in _CC.messaggi_del(_dr).read_text(encoding="utf-8").splitlines()[1:]]
    sys.modules.pop("rilettura")
    if _vera:
        sys.modules["rilettura"] = _vera
    esito("a una correzione della rilettura con piu' posti numerati «1:si 2:si» vale «sì», se dice «sì» a ognuno, e le parole com'erano vanno con lui, "
          "senza segnarle prima; con un posto senza il suo «sì» la risposta va alla rilettura com'e'; un «salta» a ognuno e' il «salta» al messaggio",
          [x for x, _ in _arriva] == ["sì", "sì", "sì", "1:si 2:zero 3:si", "1:si", "1:si 2:si", "sì", "salta"] and [x for _, x in _arriva] == [x for x, _ in _rispose]
          and _traccia_r == [], str([_arriva, _traccia_r]) + _uscite.getvalue()[-300:])

# a un messaggio che chiama un refuso dell'autore cio' che la pagina stampa la persona risponde ripetendolo, e di piu' refusi per numero
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _dr, _arriva, _vera = _CC.Doc(Path(t) / "doc" / "doc.pdf", None), [], sys.modules.get("rilettura")
    sys.modules["rilettura"] = types.SimpleNamespace(risposta=lambda d, m, testo, chi, parole: _arriva.append(testo) or {"registrate": []})
    _di_refusi = {("sì, è un refuso", 1, True): "sì", ("ok, è un refuso dell'autore", 1, False): "sì", ("1: sì 2: sì", 2, True): "sì", ("1: sì", 2, True): None, ("no, non è un refuso", 1, True): None, ("sì, ma non è un refuso", 1, True): None,
                  ("è un refuso", 1, True): None, ("1: sì 2: sì", 2, False): None, ("sì, è un refuso", 0, False): None}
    with contextlib.redirect_stdout(io.StringIO()):
        for _k, (_parole, _quanti, _soli) in enumerate(_di_refusi):
            _CC.messaggi_del(_dr).write_text(json.dumps({"impronta": f"ref{_k}", "voci": ["t:a", "p:b"], "rilettura": "t:a", "messaggio": "Va bene così?", **({"refusi": _quanti, "solo_refusi": _soli} if _quanti else {})}, ensure_ascii=False) + A,
                                                 encoding="utf-8")
            _CC.risposta_controllo(_dr, f"ref{_k}", _parole, "Prova")
    sys.modules.pop("rilettura")
    if _vera:
        sys.modules["rilettura"] = _vera
    esito("«sì, è un refuso» e' il «sì» a un messaggio che lo chiama cosi', e di soli refusi un «sì» a ognuno; «non è un refuso», un numero che manca, o un messaggio che di refusi non parla, no",
          _arriva == [y or x[0] for x, y in _di_refusi.items()], str(_arriva))

# lo stesso «sì», detto come lo dice una persona, mentre un altro programma tiene il .md: non e' ancora dato, e lo stesso comando lo ripete
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _dr, _vera, _giri = _CC.Doc(Path(t) / "doc" / "doc.pdf", None), _CC.riscrivi.registra, []
    for _parole in ("sì", "ok", "Sì.", "1: sì"):
        _CC.messaggi_del(_dr).write_text(json.dumps({"impronta": "ril", "voci": ["t:a"], "rilettura": "t:a", "messaggio": "Va bene così?"}, ensure_ascii=False) + A, encoding="utf-8")
        for _esito in ({"entrato": False, "perche": "testo.md non si lascia scrivere"}, {"entrato": True, "voci_chiuse": ["t:a"], "avvisi": []}):
            _CC.riscrivi.registra, _uscita = lambda *_, _e=_esito: _e, io.StringIO()
            with contextlib.redirect_stdout(_uscita):
                _CC.risposta_controllo(_dr, "ril", _parole, "Prova")
            _detto = json.loads(_uscita.getvalue())
            _giri.append((_detto.get("registrate"), _detto.get("avvisi"), [(json.loads(x)["testo"], json.loads(x).get("chi")) for x in
                                                                                      _CC.messaggi_del(_dr).read_text(encoding="utf-8").splitlines()[1:]] == ([(_parole, "Prova")] if _esito["entrato"] else [])))
    _CC.riscrivi.registra = _vera
    esito("un «sì» a una correzione della rilettura che non puo' entrare perche' il .md e' tenuto non e' ancora dato, comunque la persona lo dica: lo stesso comando lo ripete, ed entra; e la "
          "traccia tiene le sue parole, con il suo nome", _giri == [([], ["testo.md non si lascia scrivere"], True), (["t:a"], [], True)] * 4, str(_giri))

# il .md che la persona ha cambiato, e che il suo programma tiene ancora aperto, quando la sessione chiede il messaggio
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _dr, _uscita, _vera = _CC.Doc(Path(t) / "doc" / "doc.pdf", None), io.StringIO(), _CC.riscrivi.si_lascia_sostituire
    _dr.md.write_text("Uno." + A * 3 + "Due." + A, encoding="utf-8")
    _CC.riscrivi.testo_noto(_dr.raw, "").write_text("Uno." + A * 2 + "Due." + A, encoding="utf-8")
    (_dr.raw / "mappa.json").write_text(json.dumps({"elementi": [{"tipo": "testo", "fonti": []}] * 2}), encoding="utf-8")
    _CC.riscrivi.file_riscritture(_dr.raw, "").write_text(json.dumps({"fonte_dal": "2026-01-01T00:00:00", "riscritture": []}), encoding="utf-8")

    def _tenuto(f):
        if Path(f).name != "testo.md":   # gli altri file sono liberi
            return _vera(f)
        raise PermissionError(13, "tenuto", str(f))
    _CC.riscrivi.si_lascia_sostituire = _tenuto
    try:
        with contextlib.redirect_stdout(_uscita):
            _rc = _CC.messaggio_controllo(_dr)
    except PermissionError as e:
        _rc = str(e)
    _CC.riscrivi.si_lascia_sostituire = _vera
    esito("il messaggio chiesto mentre un altro programma tiene il .md che la persona ha cambiato risponde con un «errore» da riferire, che dice quale file", _rc == 1
          and "testo.md non si lascia scrivere (PermissionError)" in json.loads(_uscita.getvalue())["errore"], str(_rc) + _uscita.getvalue())

# il campione di un documento con il testo riletto: si chiede la sola voce che aspetta di nuovo la persona, con cio' che ne aveva detto
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "doc" / "_raw").mkdir(parents=True)
    _dr, _chieste, _pdfium = _CC.Doc(Path(t) / "doc" / "doc.pdf", None), {}, sys.modules.get("pypdfium2")
    _dr.md.write_text((A + A).join(["# T", "Una frase cambiata dopo.", "Una mai guardata.", "Una ripensata."]) + A, encoding="utf-8")
    scrivi_csv(_dr.f("registro"), CAMPI_REG, [])
    scrivi_csv(_dr.f("campione"), CAMPI_CAM, [
        {"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "Una frase cambiata dopo.", "commento": "da richiedere: un'altra correzione ha cambiato la frase; risposta di prima: descritto: manca una virgola"},
        {"id": "K2", "tipo": "frase", "pagina": "1", "nel_md": "Una mai guardata."},
        {"id": "K3", "tipo": "frase", "pagina": "1", "nel_md": "Una ripensata.", "commento": "da richiedere: la persona e' tornata indietro; risposta di prima: ok"}])
    sys.modules["pypdfium2"] = types.SimpleNamespace(PdfDocument=lambda _: None)
    for _riletto in (False, True):
        if _riletto:
            (_dr.raw / "rilettura.json").write_text(json.dumps({"letti": {}, "proposte": [], "punti": {}}), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            _CC.prepara(_dr, False)
        _chieste[_riletto] = {v["codice"]: v["per_la_pagina"].get("avvisi") for v in _CC.voci_da_chiedere(_dr, ritagli_di=set())}
    sys.modules.pop("pypdfium2")
    if _pdfium:
        sys.modules["pypdfium2"] = _pdfium
    esito("in un testo riletto del campione si chiedono solo le voci su cui la persona si era gia' pronunciata e che aspettano di nuovo lei, con cio' che ne aveva detto di sbagliato",
          _chieste == {False: {"c:K1": ["Già detto: manca una virgola"], "c:K2": None, "c:K3": None}, True: {"c:K1": ["Già detto: manca una virgola"], "c:K3": None}}, str(_chieste))


# un carattere del PDF, e la persona che ne scrive il simbolo
def con_un_simbolo(t, vale, dopo=True):
    """Un documento con un carattere del PDF da confermare, «δ» nel PDF e nel .md, che le letture dicono vale; e, dopo di lui, una
    frase del campione."""
    lavoro = Path(t)
    (lavoro / "doc" / "_raw").mkdir(parents=True)
    pdf = lavoro / "doc" / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4" + bytes([10]))
    (lavoro / "doc" / "testo.md").write_text(A.join(["# T", "", "with octano-δ-lactone added", "", "Tre parole qui"]) + A, encoding="utf-8")
    scrivi_csv(lavoro / "doc" / "_raw" / "registro.csv", CAMPI_REG, [])
    scrivi_csv(lavoro / "doc" / "_raw" / "simboli.csv", CAMPI_SIM + ["carattere", "esempio"], [
        {"carattere": "δ", "esempio": "with octano-δ-lactone added", "font": "F1", "codice": "U+03B4", "vale": vale, "stato": "proposta",
         "occorrenze": "2", "conferma": "", "chi": ""}])
    scrivi_csv(lavoro / "doc" / "_raw" / "campione.csv", CAMPI_CAM, [{"id": "K1", "tipo": "frase", "pagina": "1", "nel_md": "Tre parole qui"}] if dopo else [])
    (lavoro / "controllo-doc.md").write_text(A.join(
        ["# Controllo — doc", "", "## B — Caratteri del PDF", "", f"### B.1 — il carattere segnato in rosso è «{vale}»? (2 volte) [s:F1 U+03B4]", "", "**Risposta:** ", ""]
        + (["## C — Campione a caso", "", "### C.1 — frase, pagina 1 [c:K1]", "", "**Risposta:** ", ""] if dopo else [])), encoding="utf-8")

    def chiedi():
        return _json_di(lancia(lavoro, pdf, azione="messaggio")[1])

    def rispondi(m, parole):
        return _json_di(lancia(lavoro, pdf, "--impronta", m.get("impronta") or "-", "--testo", parole, azione="risposta")[1])
    return lavoro, pdf, chiedi, rispondi


with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, chiedi, rispondi = con_un_simbolo(t, "8")
    m1 = chiedi()
    si_, parola_ = rispondi(m1, "sì"), {}
    riscrivi_il_messaggio(lavoro / "doc", m1.get("impronta"))
    parola_ = rispondi(m1, "delta")
    scritto_p = (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
    riscrivi_il_messaggio(lavoro / "doc", m1.get("impronta"))
    simbolo_ = rispondi(m1, "δ")
    m2, m2b = chiedi(), chiedi()
    rispondi(m2, "sì")
    m3 = chiedi()
    lancia(lavoro, pdf, azione="leggi")
    riga_s = leggi_csv(lavoro / "doc" / "_raw" / "simboli.csv")[0]
    esito("di un carattere del PDF che le letture dicono «8» dove il .md porta «δ» il messaggio mostra il posto, dice tutti e due, e chiede il "
          "simbolo; un «sì» non dice quale, e lo salta",
          m1.get("voci") == ["s:F1 U+03B4"] and "come «8», e il .md in quel punto porta «δ»:" in m1.get("messaggio", "")
          and r"\textcolor{#c8102e}{\textbf{δ}}" in m1["messaggio"] and m1["messaggio"].endswith("Che simbolo vedi? Scrivimelo, oppure rispondi «salta».")
          and si_.get("registrate") == [] and si_.get("saltate") == ["s:F1 U+03B4"], str([m1, si_])[-1500:])
    esito("il simbolo scritto da solo si registra, e il messaggio dopo dice quale, anche chiesto due volte, e quello dopo ancora no; una parola, "
          "«delta», va alla sessione e non si registra; leggi conferma il simbolo della persona",
          parola_.get("registrate") == [] and [(x["codice"], x["parole"]) for x in parola_.get("alla_sessione") or []] == [("s:F1 U+03B4", "delta")]
          and "**Risposta:** `" not in scritto_p
          and simbolo_.get("registrate") == ["s:F1 U+03B4"] and simbolo_.get("alla_sessione") == []
          and m2.get("voci") == ["c:K1"] and m2.get("messaggio", "").startswith(
              "Registrato: il carattere segnato in rosso nel messaggio di prima è «δ». Se non è quello, dimmelo." + A + A + "**Voce ")
          and m2 == m2b and m3.get("messaggio", "-") is None and "Registrato" not in m3.get("fatto", "")
          and (riga_s["conferma"], riga_s["chi"]) == ("δ", "Prova"), str([parola_, simbolo_, m2, m3, riga_s])[-2200:])
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf, chiedi, rispondi = con_un_simbolo(t, "δ", dopo=False)
    m1 = chiedi()
    simbolo_ = rispondi(m1, "1: «∂»")
    m2 = chiedi()
    esito("anche dove il messaggio mostra il .md con il valore delle letture la persona puo' scrivere il simbolo, fra virgolette e con il numero "
          "della voce; se era l'ultima voce, la fine dice che cosa si e' registrato",
          "Il .md ora:" in m1.get("messaggio", "") and "oppure scrivimi il simbolo che vedi" in m1["messaggio"] and simbolo_.get("registrate") == ["s:F1 U+03B4"]
          and "**Risposta:** `∂`" in (lavoro / "controllo-doc.md").read_text(encoding="utf-8")
          and m2.get("messaggio", "-") is None and m2.get("fatto", "").startswith("Registrato: il carattere segnato in rosso nel messaggio di prima è «∂»."),
          str([m1, simbolo_, m2])[-1500:])
_soli = {x: _CC.solo_il_simbolo(x) for x in ("δ", " δ ", "`δ`", "«δ»", "ṁ", "m\u0307", "-", "8", "delta", "δ.", "è δ", "s", "X", "?", "no", "", "«»")}
esito("il simbolo e' un carattere solo, con o senza le virgolette o gli apici inversi intorno, anche con il suo accento staccato; una parola, un carattere con "
      "altro, un «sì» abbreviato e una domanda non lo sono",
      _soli == {"δ": "δ", " δ ": "δ", "`δ`": "δ", "«δ»": "δ", "ṁ": "ṁ", "m\u0307": "ṁ", "-": "-", "8": "8",
                **{x: "" for x in ("delta", "δ.", "è δ", "s", "X", "?", "no", "", "«»")}}, str(_soli))

# un punto che l'assistente dice giusto, e che nel registro ha una proposta: il messaggio non la mostra, e il «sì» dice giusto il .md.
# Letto come un «ok» approverebbe una correzione che la persona non ha visto
for detta_g in ("1: sì 2: sì", "sì a tutte", "una per volta"):
    with tempfile.TemporaryDirectory() as t:
        lavoro, doc, pdf = due_voci_con_proposta(t, "un'altra nota", anche_la_prima=True)
        (doc / "_raw" / "rilettura.json").write_text(json.dumps({"letti": {}, "proposte": [], "punti": {
            k: {"esito": "giusto", "perche": "la pagina porta quello", "quando": "2026-01-01"} for k in ("P1", "P2")}}), encoding="utf-8")
        m1 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
        if detta_g == "una per volta":
            r1 = _json_di(lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "1: sì", azione="risposta")[1])
            m1b = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
            r2 = _json_di(lancia(lavoro, pdf, "--impronta", m1b.get("impronta") or "-", "--testo", "sì, va bene", azione="risposta")[1])
            bene_g = r1.get("registrate") == ["p:P1"] and m1b.get("voci") == ["p:P2"] and r2.get("registrate") == ["p:P2"]
        else:
            r1 = _json_di(lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", detta_g, azione="risposta")[1])
            bene_g = r1.get("registrate") == ["p:P1", "p:P2"] and r1.get("avvisi") == []
        lancia(lavoro, pdf, azione="leggi")
        righe_g = leggi_csv(doc / "_raw" / "registro.csv")
        esito("di un punto che l'assistente dice giusto il messaggio non mostra la proposta del registro, e il «sì» chiude il punto con il .md com'e', "
              f"senza approvarla: {detta_g}",
              m1.get("voci") == ["p:P1", "p:P2"] and "Correzione proposta" not in m1.get("messaggio", "") and bene_g
              and all(r["esito"] == "ok" and "il .md e' giusto, e la correzione proposta no" in r["commento"] for r in righe_g),
              json.dumps([m1, r1, righe_g], ensure_ascii=False)[-1800:])

# fra due lettere che il disegno confonde l'assistente ha il solo disegno: che dica giusto il .md non chiude la voce, e il messaggio non lo
# porta. La voce si chiede da sola, con la sua ragione, e gli altri punti detti giusti stanno in gruppo senza di lei
with tempfile.TemporaryDirectory() as t:
    lavoro, pdf = tre_voci(t)
    doc = lavoro / "doc"
    righe_l = leggi_csv(doc / "_raw" / "registro.csv")
    righe_l[0].update(md="uno", pdf="uno", nota=_NOTA_NU)
    scrivi_csv(doc / "_raw" / "registro.csv", CAMPI_REG + ["pdf", "nota", "riga", "tipo"], righe_l)
    (doc / "_raw" / "rilettura.json").write_text(json.dumps({"letti": {}, "proposte": [], "punti": {
        k: {"esito": "giusto", "perche": "la pagina stampa quello", "quando": "2026-01-01"} for k in ("P1", "P2", "P3")}}), encoding="utf-8")
    m1 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    r1 = _json_di(lancia(lavoro, pdf, "--impronta", m1.get("impronta") or "-", "--testo", "sì, va bene", azione="risposta")[1])
    lancia(lavoro, pdf, "--codice", "p:P1", "--esito", "corretto", "--testo", "è la velocità", azione="rispondi")
    m2 = _json_di(lancia(lavoro, pdf, azione="messaggio")[1])
    esito("un punto fra lettere che il disegno confonde non entra nel gruppo di quelli che l'assistente dice giusti: si chiede da solo, il "
          "messaggio non porta il giudizio, che viene dal disegno, ne' «sì a tutte», e un «sì» senza la ragione non lo chiude; gli altri "
          "stanno in gruppo, con il giudizio",
          m1.get("voci") == ["p:P1"] and "un «sì» da solo non basta" in m1.get("messaggio", "") and "L'assistente" not in m1["messaggio"]
          and "tutte" not in m1["messaggio"] and r1.get("registrate") == [] and r1.get("senza_ragione") == ["p:P1"]
          and m2.get("voci") == ["p:P2", "p:P3"] and m2.get("messaggio", "").count("dice che il testo è giusto: la pagina stampa quello") == 2,
          json.dumps([m1, r1, m2], ensure_ascii=False)[-1800:])

# chi ha calcolato che cosa scrivere, e poi ha aspettato il turno di un file che un altro intanto ha riscritto, si ferma: se lo riscrivesse, cio' che ha messo l'altro sparirebbe
import threading  # noqa: E402
import time  # noqa: E402

import persona as _persona  # noqa: E402
import verifica as _verifica  # noqa: E402


def dopo_un_altro(f: Path, chi) -> tuple[str, bool]:
    """Che cosa dice chi sta per riscrivere f, se mentre aspetta il suo turno lo riscrive un altro; e se il testo dell'altro resta."""
    f.write_text("di prima", encoding="utf-8")
    turno, detto = _persona.accanto(f), []

    def prova():
        try:
            detto.append(str(chi()))
        except (OSError, SystemExit) as e:
            detto.append(type(e).__name__)
    aspetta = threading.Thread(target=prova)
    aspetta.start()
    time.sleep(0.3)
    turno.write_text("dell'altro", encoding="utf-8")
    _persona.sostituisci_file(turno, f)
    aspetta.join(30)
    return "".join(detto), f.read_text(encoding="utf-8") == "dell'altro"


with tempfile.TemporaryDirectory() as t:
    f_ = Path(t) / "file.csv"
    vere = {k: getattr(_CC, k) for k in ("anteprima_ritiro", "leggi_libere", "correzioni_libere_del")}
    _CC.anteprima_ritiro, _CC.leggi_libere, _CC.correzioni_libere_del = lambda *a: {"impronta": "i", "ragione": ""}, lambda d: ({}, None), lambda d: f_
    with contextlib.redirect_stdout(io.StringIO()):
        fermi = {"il campione, nel controllo": dopo_un_altro(f_, lambda: _CC.scrivi_csv(f_, ["id"], [{"id": "K1"}])), "una correzione ritirata": dopo_un_altro(f_, lambda: _CC.conferma_ritiro(None, {"codice": "x"}, "Ada", "i", "2026-01-01")),
                 "i conteggi, nella verifica": dopo_un_altro(f_, lambda: _verifica.scrivi_conteggi(f_, {})), "i simboli, nella verifica": dopo_un_altro(f_, lambda: _verifica.scrivi_csv_intero(f_, ["id"], [{"id": "1"}]))}
    for k, x in vere.items():
        setattr(_CC, k, x)
esito("chi ha aspettato il turno di un file che un altro intanto ha riscritto si ferma, e cio' che ha scritto l'altro resta: " + "; ".join(fermi),
      fermi == {"il campione, nel controllo": ("SystemExit", True), "una correzione ritirata": ("1", True), "i conteggi, nella verifica": ("Riscritto", True), "i simboli, nella verifica": ("Riscritto", True)}, fermi)

print(f"PROVE DI CONTROLLO: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

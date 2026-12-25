#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di riscrivi.py: cio' che la persona ha visto e approvato entra nel .md, niente altro cambia, e resta.

Perche' esiste. E' la strada con cui ogni correzione della persona entra nel testo. Se una correzione approvata si perde,
se un altro paragrafo cambia, o se un giro dopo il .md torna quello della lettura, il lavoro della persona e' buttato: qui
si prova che non succede, su un documento piccolo con un PDF vero e la lettura con gli errori dentro.

Che cosa prova: i cambi fra due testi, a paragrafi, e la mappa che li segue - un paragrafo riscritto, diviso, unito,
aggiunto, tolto -, anche su modifiche a caso; il file delle riscritture, che illeggibile ferma e non si prende per
assente; che mostra non scrive niente nel documento; che registra fa entrare il testo mostrato e solo quello, tiene ogni
altro paragrafo byte per byte e le fini riga; che un'impronta vecchia non fa entrare niente; che nessuna correzione si
rifiuta, nemmeno una con «$» in piu', su piu' paragrafi, con dell'HTML o con una formula che non si chiude; che una
differenza dal PDF si dice nel messaggio, e approvata si chiude a nome della persona e non torna, mentre una uguale in un altro posto e'
un'altra; che il «sì» a una correzione vale anche se intanto un'altra e' entrata altrove; che una voce il cui testo e' giusto si chiude senza cambiare niente; che pdf2md.py non rigenera
piu' il .md, salvo --da-capo, che ne tiene una copia; che il messaggio mostra il solo testo che la pagina stampa, e cio' che il
.md aggiunge resta nella copia; che un indice e un trattino in apice giusti non danno un avviso, e sbagliati si'; che di una tabella si
confronta la cella nuova; che un «sì» entra tutto o niente, anche con il .md tenuto aperto, e uno rimasto a meta' si finisce; che annulla disfa
l'ultima cosa che la persona ha approvato, qualunque sia, lo dice nominando le voci che riapre, fa tutto o niente, e rilanciato si riconosce; che un testo o un
disegno che nel .md mancava, scritto dalla sessione, si confronta con la sua zona della pagina e chiude la sua voce, e cio' che resta fuori il messaggio lo nomina; che un refuso
dell'autore si dice tale nel messaggio, resta nella riscrittura e arriva al certificato, anche dichiarato dopo, e un errore della lettura no; e che il controllo in chat usa questa
strada: il primo messaggio fa del .md la fonte, anche se la persona l'ha gia' cambiato, un «sì» a una correzione proposta entra subito, e le voci
da correggere portano la copia e la riga.

Che cosa non prova: come una sessione di Claude Code corregge la copia, e i disegni nella chat, che guarda una persona.
Senza pypdfium2 o PIL girano le sole prove che non leggono un PDF, e lo si dice.

Uso:  python -I prova_riscrivi.py        esce con 1 se una prova non passa
      (--parte uno|due|… lo passa la prova alle copie di se' che lancia insieme, una per documento)
"""
import concurrent.futures
import contextlib
import csv
import hashlib
import io
import json
import os
import random
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import time
import types
import warnings
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
warnings.simplefilter("ignore")
TEMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
T = Path(TEMP.name).resolve()
LAVORO = T / "radice" / "lavoro"
LAVORO.mkdir(parents=True)
# i luoghi di chi lancia la prova non devono arrivare ai programmi
for k in [k for k in os.environ if k.upper().startswith("VERBATIMD_") or k.upper() == "MINERU_HOME"]:
    del os.environ[k]
(T / "luoghi-vuoti.json").write_text("{}", encoding="utf-8")
os.environ.update(VERBATIMD_LUOGHI=str(T / "luoghi-vuoti.json"), VERBATIMD_RADICE=str(T / "radice"),
                  VERBATIMD_LAVORO=str(LAVORO), PYTHONIOENCODING="utf-8")
sys.path.insert(0, str(QUI))
import riscrivi as R  # noqa: E402

ESITI = []
PARTI = ("uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove", "dieci", "undici", "dodici", "tredici", "quattordici")
PARTE = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--parte" and sys.argv[2] in PARTI else None
SUL_PDF = False
CHI = "Ada Neri"
A = chr(10)


def esito(nome: str, ok: bool, dettaglio="") -> None:
    if PARTE is not None and not SUL_PDF:
        return   # le prove senza PDF contano una volta sola, nel processo che lancia le parti
    ESITI.append(bool(ok))
    print(("ok      " if ok else "FALLITA ") + nome + ("" if ok else f"{A}      {dettaglio}"), flush=True)


# ---------------------------------------------------------------- i cambi e la mappa, senza PDF

def el(k, tipo="testo"):
    return {"tipo": tipo, "fonti": [] if tipo == "pagina" else [{"p": 0, "i": k, "s": None, "bbox": [0, 0, 1, 1]}]}


V = ["<!-- p. 1 -->", "# Titolo", "primo paragrafo", "secondo paragrafo", "terzo paragrafo"]
E = [el(0, "pagina"), el(1, "titolo"), el(2), el(3), el(4)]
testo = A.join([V[0], "", V[1], "", "primo paragrafo corretto", "", "", "", V[3], " ", V[4], ""])
c = R.cambi_fra(V, R.blocchi_di(testo))
esito("un paragrafo corretto e' un cambio solo, e le righe vuote in piu' lasciate nella copia non ne fanno altri",
      R.applica_cambi(V, c) == V[:2] + ["primo paragrafo corretto"] + V[3:] and sum(len(x["dopo"]) for x in c) <= 3, c)
c = R.cambi_fra(V, [*V[:2], "primo", "paragrafo", *V[3:]])
m = R.elementi_dopo(E, c)
esito("un paragrafo diviso in due: tutti e due tengono la sua zona del PDF",
      len(m) == 6 and m[2]["fonti"] == m[3]["fonti"] == E[2]["fonti"], m)
c = R.cambi_fra(V, [*V[:2], "primo paragrafo secondo paragrafo", V[4]])
m = R.elementi_dopo(E, c)
esito("due paragrafi uniti: il nuovo ha le zone di tutti e due", len(m) == 4 and m[2]["fonti"] == E[2]["fonti"] + E[3]["fonti"], m)
c = R.cambi_fra(V, [*V[:3], "un paragrafo che la lettura aveva perso", *V[3:]])
m = R.elementi_dopo(E, c)
esito("un paragrafo aggiunto non ha una zona, e gli altri tengono la loro",
      len(m) == 6 and m[3] == {"tipo": "testo", "fonti": []} and m[4:] == E[3:], m)
# il riquadro di un testo che la lettura aveva lasciato fuori: una fonte che non e' una sua zona
RIQUADRO = {"p": 0, "i": None, "s": None, "bbox": [0.1, 0.3, 0.5, 0.4]}
c = R.cambi_fra(V, [*V[:2], "3. primo paragrafo", "> una nota che mancava", *V[3:]])
m = R.elementi_dopo(E, [dict(x, zone=[[RIQUADRO] for _ in x["dopo"]]) for x in c])
esito("con la zona da cui viene il suo testo un paragrafo aggiunto ha quella, e uno riscritto la mette dopo le sue; e una nota aggiunta e' una nota",
      [(e["tipo"], e["fonti"]) for e in m[2:4]] == [("testo", [*E[2]["fonti"], RIQUADRO]), ("nota", [RIQUADRO])] and m[4:] == E[3:] and len(E[2]["fonti"]) == 1, m)
c = R.cambi_fra(V, [*V[:2], "### primo paragrafo", *V[3:]])
esito("un paragrafo che diventa un titolo cambia tipo", R.elementi_dopo(E, c)[2]["tipo"] == "titolo")
LUNGHI = ["The first paragraph speaks of gels and of their pores.", "The second one speaks of salts, at some length.",
          "The third one closes the section with a remark on time."]
nuovi = ["The first paragraph speaks of gels and of their pores, too.", "The second one speaks of salts, at great length.",
         "Something entirely new that no page had: 12 bars.", "The third one closes the section with a remark on times."]
c = R.cambi_fra(LUNGHI, nuovi)
m = R.elementi_dopo([el(0), el(1), el(2)], c)
esito("tre paragrafi corretti insieme, con uno nuovo in mezzo: ognuno sta con il suo, e il nuovo da solo",
      [(len(x["prima"]), len(x["dopo"])) for x in c] == [(1, 1), (1, 1), (0, 1), (1, 1)] and R.applica_cambi(LUNGHI, c) == nuovi
      and [e["fonti"][0]["i"] if e["fonti"] else None for e in m] == [0, 1, None, 2], (c, m))
c = R.cambi_fra(LUNGHI, [LUNGHI[0] + " A line.", "The second one speaks of salts,", "at some length.", LUNGHI[2]])
m = R.elementi_dopo([el(0), el(1), el(2)], c)
esito("un paragrafo diviso accanto a uno corretto: i due pezzi tengono la zona di quello da cui vengono",
      [e["fonti"][0]["i"] for e in m] == [0, 1, 1, 2], (c, m))
c = R.cambi_fra([LUNGHI[0], LUNGHI[1]], [LUNGHI[1] + " Yes.", "Something entirely new that no page had: 12 bars."])
m = R.elementi_dopo([el(0), el(1)], c)
esito("un paragrafo tolto, uno corretto e uno nuovo: il corretto tiene la sua zona anche se i conti tornano uguali",
      [e["fonti"][0]["i"] if e["fonti"] else None for e in m] == [1, None], (c, m))
FIGURA, MAPPA = "![Fig. 3](figures/p001-fig01.png)", [el(0), dict(el(1), tipo="figura", riquadro=[0.1, 0.2, 0.9, 0.5]), el(2)]
c = R.cambi_fra([LUNGHI[0], FIGURA, LUNGHI[2]], [LUNGHI[0], LUNGHI[2], FIGURA, "![Fig. 4](figures/p001-fuori-10-60-90-80.png)"])
m = R.elementi_dopo(MAPPA, c)
esito("una figura spostata porta con se' il suo posto nel PDF e il riquadro della sua immagine; un'immagine aggiunta e' una figura",
      [(e["tipo"], [f["i"] for f in e["fonti"]], "riquadro" in e) for e in m] == [("testo", [0], False), ("testo", [2], False), ("figura", [1], True), ("figura", [], False)], (c, m))
esito("un'immagine che entra nel testo il messaggio la nomina, e non ne mostra il collegamento", R.disegnato(FIGURA, "figura", [(0, 5)]) == ["(l'immagine «Fig. 3»)"],
      R.disegnato(FIGURA, "figura", [(0, 5)]))
CORTI = ["Heading words of the block.", "A short second part speaks of salts.", "The third part is by far the longest one, and it goes on speaking of the beads, of "
         "their pores, of the water that they hold and of the time they take to dry."]
insieme = {}
for nome, prima_, dopo_ in (("uniti", CORTI, [" ".join(CORTI)]), ("divisi", [" ".join(CORTI)], CORTI), ("divisi, il primo il piu' lungo", [" ".join(CORTI[::-1])], CORTI[::-1])):
    c = R.cambi_fra(["Prima.", *prima_, "Dopo."], ["Prima.", *dopo_, "Dopo."])
    insieme[nome] = ([(len(x["prima"]), len(x["dopo"])) for x in c], [[f["i"] for f in e["fonti"]] for e in R.elementi_dopo([el(k) for k in range(len(prima_) + 2)], c)])
esito("tre paragrafi uniti, o uno diviso in tre, sono un cambio solo e tengono tutte le loro zone, anche quando il pezzo piu' lungo e' l'ultimo",
      insieme == {"uniti": ([(3, 1)], [[0], [1, 2, 3], [4]]), "divisi": ([(1, 3)], [[0], [1], [1], [1], [2]]),
                  "divisi, il primo il piu' lungo": ([(1, 3)], [[0], [1], [1], [1], [2]])}, insieme)
mappe = {}
for nome, dopo_ in (("rinominata, con un'altra accanto", ["![Fig. 3a](figures/p001-fig01.png)", "![Fig. 3b](figures/p001-fig02.png)"]),
                    ("un altro file al suo posto", ["![Fig. 3](figures/p001-fig02.png)"]), ("un testo al suo posto", ["A text that was read as a figure."])):
    c = R.cambi_fra([LUNGHI[0], FIGURA, LUNGHI[2]], [LUNGHI[0], *dopo_, LUNGHI[2]])
    mappe[nome] = [(e["tipo"], [f["i"] for f in e["fonti"]], "riquadro" in e) for e in R.elementi_dopo(MAPPA, c)[1:-1]]
esito("un'immagine e' il suo file: con un'altra etichetta tiene la zona e il riquadro, e un file che nel .md non c'era non prende quelli di un altro",
      mappe == {"rinominata, con un'altra accanto": [("figura", [1], True), ("figura", [], False)], "un altro file al suo posto": [("figura", [], False)],
                "un testo al suo posto": [("testo", [1], True)]}, mappe)
caso, giusti, tornati, persi = random.Random(7), 0, 0, []
PAROLE = "gel sale poro acqua tempo fase strato curva massa calore flusso misura modello dato errore".split()
for _ in range(2000):
    vecchi = [f"par {i} " + " ".join(caso.choice(PAROLE) for _ in range(caso.randint(1, 14))) for i in range(caso.randint(1, 12))]
    nuovi = list(vecchi)
    for _ in range(caso.randint(1, 5)):
        i = caso.randrange(len(nuovi) + 1)
        che = caso.choice("cambia toglie mette unisce spezza scambia copia".split())
        if che == "mette" or not nuovi:
            nuovi.insert(i, "nuovo " + " ".join(caso.choice(PAROLE) for _ in range(caso.randint(1, 9))))
        elif i < len(nuovi):
            w = nuovi[i].split(" ")
            if che == "cambia":
                w[caso.randrange(len(w))] = "corretto"
                nuovi[i] = " ".join(w)
            elif che == "toglie":
                nuovi.pop(i)
            elif che == "unisce" and i + 1 < len(nuovi):
                nuovi[i:i + 2] = [nuovi[i] + " " + nuovi[i + 1]]
            elif che == "spezza" and len(w) > 3:
                nuovi[i:i + 1] = [" ".join(w[:2]), " ".join(w[2:])]
            elif che == "scambia" and i + 1 < len(nuovi):
                nuovi[i], nuovi[i + 1] = nuovi[i + 1], nuovi[i]
            elif che == "copia":
                nuovi.insert(caso.randrange(len(nuovi) + 1), nuovi[i])
    mappa = [el(i) for i in range(len(vecchi))]
    c = R.cambi_fra(vecchi, nuovi)
    fatto, nuova_mappa = R.applica_cambi(vecchi, c), R.elementi_dopo(mappa, c)
    giusti += fatto == nuovi and len(nuova_mappa) == len(nuovi)
    perso = R.rimetti(fatto, nuova_mappa, [dict(x, elementi=mappa[x["blocco"]:x["blocco"] + len(x["prima"])]) for x in c])
    if perso is None and fatto == vecchi and nuova_mappa == mappa:
        tornati += 1
    elif len(persi) < 2:
        persi.append((vecchi, nuovi, perso))
esito("su duemila modifiche a caso i cambi rifanno il testo nuovo, e la mappa ha un elemento per paragrafo", giusti == 2000, giusti)
esito("e ognuna si annulla, testo e mappa com'erano", tornati == 2000, (tornati, persi))

# cio' che la sessione guarda prima di mostrare: niente rifiuta una correzione, e un segno di pagina perso o dell'HTML si dicono
GUARDA = {
    "un segno di pagina tolto": (["<!-- p. 2 -->", "Testo."], ["Testo."], "manca il segno di pagina <!-- p. 2 -->"),
    "il numero di una pagina cambiato": (["<!-- p. 2 -->"], ["<!-- p. 7 -->"], "manca il segno di pagina <!-- p. 2 -->"),
    "un segno di pagina spostato": (["<!-- p. 2 -->", "Testo."], ["Testo.", "<!-- p. 2 -->"], ""),
    "un'etichetta": (["m2 qui"], ["m<sup>2</sup> qui"], "porta HTML (<sup>, </sup>)"),
    "un'etichetta con un attributo": (["qui"], ['<a href="x">qui</a>'], "porta HTML"),
    "un commento": (["Testo."], ["Testo. <!-- nota -->"], "porta HTML"),
    "un'etichetta che il .md aveva gia'": (["m<sup>2</sup>"], ["m<sup>2</sup> qui"], ""),
    "un minore e un maggiore in una formula": (["Vale $a$."], ["Vale $a<b$ e $c>d$."], ""),
    "un collegamento automatico": (["Il sito."], ["Il sito <https://a.example/b>."], ""),
    "una formula che non si chiude": (["Vale $a$."], ["Vale $a."], "una formula non si chiude")}
FORMULA_, RITAGLIO_ = "$$" + A + "x = 1" + A + "$$", "[{}image from the original PDF](formulas/p001-eq01.png)"
GUARDA |= {
    "il segno di una nota perso": (["> Una nota."], ["Una nota corretta."], "manca il segno di una nota: il .md lo aggiunge alla pagina"),
    "una nota tolta": (["> Una nota."], [], ""),
    "il collegamento al ritaglio perso": ([FORMULA_, RITAGLIO_.format("")], [FORMULA_], "di una tabella formulas/p001-eq01.png"),
    "l'etichetta del ritaglio cambiata": ([RITAGLIO_.format("")], [RITAGLIO_.format("(8): ")], ""),
    "un'immagine tolta": (["![Figure 1](figures/p001-fig01.png)", "Testo."], ["Testo."], "manca l'immagine figures/p001-fig01.png"),
    "gli asterischi di una didascalia persi": (["*Figure 1: gels.*"], ["Figure 1: gels."], "manca il corsivo di una didascalia"),
    "una formula a parte che non si chiude": ([FORMULA_], [FORMULA_[:-3]], "una formula a parte non si chiude, manca un «$$»"),
    "una formula a parte chiusa con un «$» solo": ([FORMULA_], [FORMULA_[:-1]], "una formula a parte non si chiude"),
    "una graffa persa": (["Vale $x_{1}$ qui."], ["Vale $x_{2$ qui."], "le graffe aperte e quelle chiuse"),
    "un «$» in un recinto di codice": (["```" + A + "price = $4" + A + "```"], ["```" + A + "price = $5 <i>" + A + "```"], ""),
    "un «$» in un recinto aperto due paragrafi prima": (["```", "x = 1", "price = $4", "```"], ["```", "x = 1", "price = $5", "```"], ""),
    "un «$» dopo un recinto chiuso": (["```" + A + "x" + A + "```", "Vale $a$."], ["```" + A + "x" + A + "```", "Vale $a."], "una formula non si chiude")}
detti = {k: R.da_guardare_prima([{"blocco": 0, "prima": p, "dopo": d}], p, d) for k, (p, d, _) in GUARDA.items()}
esito("la sessione sa prima di mostrare che cosa guardare, e niente si rifiuta: " + ", ".join(GUARDA),
      all(len(detti[k]) == bool(atteso) and atteso in "".join(detti[k]) for k, (*_, atteso) in GUARDA.items()), detti)

# il messaggio mostra il testo che la pagina stampa: cio' che il .md aggiunge - il segno di una nota o di un titolo, gli asterischi di una
# didascalia, il collegamento al ritaglio di una formula, il segno di pagina - non vi sta, e un cambio di quello solo si dice a parole
COME = {"> Una nota.": "Una nota.", "## 2. Methods": "2. Methods", "**Assumptions:**": "Assumptions:", "<!-- p. 3 -->": "", RITAGLIO_.format("(8): "): "",
        "[Table 1: immagine dal PDF originale](tables/p002-tab01.png)": "", "![Figure 1](figures/p001-fig01.png)": "",
        "*Figure 4: gels. * indicates a difference (p < 0.05).*": "Figure 4: gels. * indicates a difference (p < 0.05).",
        **{x: x for x in ("*in vitro* and *in vivo*", "**A** and **B**", "* p < 0.05", "x > 3 and # 4", "See [READ](http://a.example/b).", "$a > b$")}}
esito("di un paragrafo la persona vede cio' che la pagina stampa, e un asterisco, un maggiore o un collegamento della pagina restano",
      {x: R.come_sulla_pagina(x) for x in COME} == COME, {x: R.come_sulla_pagina(x) for x in COME if R.come_sulla_pagina(x) != COME[x]})


def mostrato(prima: list[str], dopo: list[str]) -> str:
    return R.componi(None, [{"blocco": 0, "prima": prima, "dopo": dopo}], [el(k) for k in range(len(prima))], [])


visti = {"nota": mostrato(["> Una nota con 1 errore."], ["> Una nota con un errore."]),
         "didascalia": mostrato(["*Figure 1: CaCl2 gels.*"], ["*Figure 1: $\\mathrm{CaCl_2}$ gels.*"]),
         "formula": mostrato([FORMULA_, RITAGLIO_.format(""), "(8) (8)"], [FORMULA_.replace("1", "1 \\tag{8}"), RITAGLIO_.format("(8): ")]),
         "aperta": mostrato(["> Una nota con $a."], ["> Una nota con $b."]),
         "etichetta": mostrato([RITAGLIO_.format("")], [RITAGLIO_.format("(8): ")]),
         "posto": mostrato(["<!-- p. 2 -->", "Testo."], ["Testo.", "<!-- p. 2 -->"]),
         "immagine": mostrato(["Testo.", "Altro."], ["Testo.", "![Figure 1](figures/p001-fig01.png)", "Altro."]),
         "spostata": mostrato(["![Figure 1](figures/p001-fig01.png)", "Testo."], ["Testo.", "![Figure 1](figures/p001-fig01.png)"])}
esito("nel prima e nel dopo non c'e' il segno di una nota, l'asterisco di una didascalia o il collegamento al ritaglio di una formula, nemmeno dove "
      "il tratto non si disegna; cio' che cambia della pagina c'e'",
      not any(x in y for x in ("> ", "*", "image from", "](", "formulas/") for y in visti.values())
      and all(visti[k].count("Prima:") == visti[k].count("Dopo:") == 1 for k in ("nota", "didascalia", "formula", "aperta"))
      and r"\textbf{un}" in visti["nota"] and r"\mathrm{CaCl_2}" in visti["didascalia"] and r"\tag{8}" in visti["formula"] and "(8) }" in visti["formula"]
      and "Una nota con $b." in visti["aperta"], visti)
esito("un cambio che la pagina non mostra si dice a parole, senza un prima e un dopo uguali; un'immagine che entra o si sposta si nomina",
      all("Prima:" not in visti[k] and "Il testo della pagina non cambia." in visti[k] for k in ("etichetta", "posto", "immagine", "spostata"))
      and "non stampa: il collegamento al ritaglio di una formula o di una tabella." in visti["etichetta"] and "non stampa: il suo posto." in visti["posto"]
      and "Entra l'immagine «Figure 1»." in visti["immagine"] and "Cambia posto l'immagine «Figure 1»." in visti["spostata"] and "non stampa" not in visti["spostata"], visti)
forme = {nome: mostrato([x], [y]) for nome, x, y in (("titolo", "Metods and materials", "## Methods and materials"), ("nota", "> A noot.", "A note."),
                                                     ("livello", "# Metods", "## Methods"), ("solo", "Methods", "## Methods"))}
esito("un paragrafo che diventa un titolo, o non e' piu' una nota, si dice anche quando cambia una parola",
      all("Prima:" in forme[k] for k in ("titolo", "nota", "livello")) and "Il paragrafo diventa un titolo." in forme["titolo"]
      and "Il paragrafo non è più una nota." in forme["nota"] and "Il paragrafo" not in forme["livello"]
      and "Il testo della pagina non cambia. Il paragrafo diventa un titolo." in forme["solo"], forme)
fra_piu = {nome: R.componi(None, R.cambi_fra(x, y), [el(k) for k in range(len(x))], []) for nome, x, y in (
    ("il secondo di tre", ["One two tree.", "Metods", "Six seven nien."], ["One two three.", "## Methods", "Six seven nine."]),
    ("con le stesse parole", ["One two tree.", "Methods", "Six seven nien."], ["One two three.", "## Methods", "Six seven nine."]),
    ("tolto", ["# One", "## Two twice", "Three."], ["# One", "Three."]), ("aggiunto", ["# One", "Three."], ["# One", "## Two", "Three."]))}
esito("con piu' cambi si dice sotto il suo numero quale paragrafo diventa un titolo, anche dove le parole restano quelle; di uno tolto non si dice niente",
      all(fra_piu[k].split("**2.**")[1].split("**3.**")[0].count("Il paragrafo diventa un titolo.") == 1 == fra_piu[k].count("Il paragrafo") for k in ("il secondo di tre", "con le stesse parole"))
      and "Methods" in fra_piu["con le stesse parole"].split("**2.**")[1].split("**3.**")[0] and "Il paragrafo" not in fra_piu["tolto"]
      and "Il paragrafo nuovo è un titolo." in fra_piu["aggiunto"], fra_piu)
in_formula = mostrato(["The heat is Q = m c dT, and 100 % of it goes to the beads (8)"], ["$$Q = m c \\Delta T \\tag{8}$$"])
esito("di un testo che diventa una formula a parte il prima resta un testo, con le sue parole staccate, e il dopo e' una formula",
      r"\textbf{The }" in in_formula and r"100 }" in in_formula and r"\% " in in_formula and r"{Q = m c \Delta T \tag{8}}" in in_formula, in_formula)
LUNGO = "The first sentence of a long paragraph speaks of gels, of their pores and of the water that they hold. " * 2 + "In the last one we vary "
vicini = {nome: mostrato([LUNGO + x], [LUNGO + y]).split("Dopo:") for nome, x, y in (
    ("aggiunte", "Re the Prandtl number Pr and Sc.", "Re, the Prandtl number Pr, and Sc."), ("tolte", "Re, the Prandtl number Pr, and Sc.", "Re the Prandtl number Pr and Sc."),
    ("una di tre", "Re the Prandtl number Pr and the Schmidt nomber Sc then one", "Re, the Prandtl number Pr, and the Schmidt number Sc, then one"))}
esito("due segni aggiunti, o tolti, vicini si vedono nello stesso posto nel prima e nel dopo, ognuno con il suo rosso",
      all("Prandtl" in lato and "first sentence" not in lato and lato.count("textcolor") == quanti for nome, quanti in (("aggiunte", 2), ("tolte", 2), ("una di tre", 4))
          for lato in vicini[nome]), vicini)
riga = R.disegnato("> Una nota *lunga* che non cambia, " + "e che si legge tutta, " * 6 + "fino in fondo con $x_1$.", "nota", [])
esito("un paragrafo mostrato senza niente che cambia si vede intero, senza rosso e senza il segno del .md", "textcolor" not in "".join(riga) and "> " not in "".join(riga)
      and "Una nota" in riga[0] and "fino in fondo" in "".join(riga) and "…" not in "".join(riga), riga)
senza_disegno = R.disegnato("> Una nota con $a.", "nota", [])
esito("e se non si disegna si mostra com'e' scritto, senza fermarsi", "non lo so disegnare" in senza_disegno[0] and senza_disegno[3] == "Una nota con $a.", senza_disegno)

raw = T / "raw"
raw.mkdir()
esito("senza il file delle riscritture il .md non e' la fonte", not R.e_la_fonte(raw, "") and R.valide(raw, "") == [])
R.segna_fonte(raw, "", raw / "manca.md")
primo = R.file_riscritture(raw, "").read_text(encoding="utf-8")
R.segna_fonte(raw, "", raw / "manca.md")
esito("il .md diventa la fonte una volta sola", R.e_la_fonte(raw, "") and R.file_riscritture(raw, "").read_text(encoding="utf-8") == primo)
R._scrivi_file(raw, "", {"fonte_dal": "x", "riscritture": [
    {"n": 1, "chi": CHI, "quando": "2026-01-02T03:04:05", "voci": ["c:aa"], "tenuti": {"p1": "detto"}, "cambi": [{"blocco": 0, "prima": ["a"], "dopo": ["b"]}]},
    {"n": 2, "chi": CHI, "voci": ["c:bb"], "tenuti": {"p2": "detto"}, "cambi": [{"blocco": 0, "prima": ["b"], "dopo": ["c"]}], "annullata": {"chi": CHI}},
    {"n": 3, "chi": CHI, "voci": ["c:cc"], "tenuti": {}, "cambi": []}]})
esito("una riscrittura annullata non tiene i suoi punti e non corregge le sue voci, e una voce lasciata com'era non e' un errore corretto",
      set(R.punti_tenuti(raw, "")) == {"p1"} and R.campione_corretto(raw, "") == {"aa"}, R.campione_corretto(raw, ""))
R.file_riscritture(raw, "").write_text("{rotto", encoding="utf-8")
try:
    R.e_la_fonte(raw, "")
    fermo = False
except ValueError as e:
    fermo = "non si legge" in str(e)
esito("un file delle riscritture che non si legge ferma, e non si prende per assente", fermo)


# «torna al testo di prima» lascia detto quando la persona e' tornata indietro, anche se il testo non cambia: con la decisione, e quando l'annullamento e'
# finito. go.py vi legge che un documento chiuso l'ha riaperto lei. Lo stesso se cio' che si disfa e' una risposta data in chat. E una voce del
# campione su cui aspetta di nuovo lei non esce perche' un'altra correzione ne cambia la frase
import controllo  # noqa: E402
d_t = controllo.Doc(T / "tornata" / "doc.pdf", None)
d_t.raw.mkdir(parents=True)
d_t.md.write_text("Uno, e due." + A, encoding="utf-8")
(d_t.raw / "mappa.json").write_text(json.dumps({"elementi": [el(0)]}), encoding="utf-8")
TENUTO = {"n": 1, "chi": CHI, "quando": "2026-01-02T03:04:05", "voci": ["p:x"], "tenuti": {"x": "detto"}, "gia_decisi": {}, "gia_chiusi": [], "cambi": []}
giro_vero, riapre_vero, scrive_vero, tornate = R.rifai_verifica_e_controllo, R.riapri, R.scrivi_insieme, {}


def si_ferma(*_):
    raise KeyboardInterrupt


def non_scrive(*_):
    raise PermissionError(13, "tenuto", "testo.md")


def tornata() -> tuple[list[list[str]], str]:
    """Di ogni annullamento scritto i tempi che dice; e l'esito del punto nel registro."""
    return ([[k for k in ("quando", "finito") if x.get(k)] for x in R.leggi_file(d_t.raw, "").get("annullamenti", [])],
            controllo.registro_del(d_t.f("registro")).righe[0]["esito"])


def approvata(in_chat: bool, chi: str = CHI, traccia: dict | None = None) -> None:
    """Una cosa sola, approvata da chi: il testo lasciato com'era, o una risposta data in chat, con cio' che la traccia ne dice in piu'."""
    R._scrivi_file(d_t.raw, "", {"fonte_dal": "x", "riscritture": [] if in_chat else [{**TENUTO, "chi": chi}]})
    R.ricorda_il_testo(d_t.raw, "", d_t.md)
    d_t.f("registro").write_bytes(R.in_csv(R.persona.CAMPI_REGISTRO, [{"id": "x", "stato": "visto", "tipo": "testo", "pagina": "1", "esito": "ok", "chi": chi, "quando": "2026-01-02",
                                                                       "nota": "la nota del punto", "commento": "" if in_chat else
                                                                       "testo approvato dalla persona, riscrittura 1, dopo che le e' stato detto: detto"}]))
    controllo.messaggi_del(d_t).write_text("".join(json.dumps(x) + A for x in (
        {"impronta": "m1", "voci": ["p:x"]}, {"risposta_a": "m1", "quando": "2026-01-02T03:04:05", "testo": "ok", "registrate": ["p:x"], **(traccia or {})}) if in_chat), encoding="utf-8")


for caso_ in ("intero", "interrotto dopo la decisione", "la verifica non riesce", "con un file tenuto", "una risposta in chat"):
    approvata("chat" in caso_)
    R.rifai_verifica_e_controllo = lambda d, _guasto=["la verifica non si e' rifatta"] if "riesce" in caso_ else []: _guasto
    R.riapri, R.scrivi_insieme = si_ferma if "interrotto" in caso_ else riapre_vero, non_scrive if "tenuto" in caso_ else scrive_vero
    with contextlib.suppress(KeyboardInterrupt):
        R.annulla(d_t, CHI)
    subito = tornata()
    R.rifai_verifica_e_controllo, R.riapri, R.scrivi_insieme = lambda d: [], riapre_vero, scrive_vero
    R.annulla(d_t, CHI)   # lo stesso comando, rilanciato con tutto a posto
    tornate[caso_] = (subito, tornata())
R.rifai_verifica_e_controllo = giro_vero
lanciati, corre = [], R.corri
R.corri = lambda *a: (True, str(lanciati.append(a)))
R.rifai_verifica_e_controllo(d_t)
R.corri = corre
esito("la verifica che segue un «sì» o un ripensamento e' della persona, e riapre un documento gia' verificato", [a[0] for a in lanciati] == ["verifica.py"]
      and {"--aggiorna", "--riapri"} <= set(lanciati[0]), lanciati)
# il registro cambiato da un altro programma mentre la verifica lavorava: si rilancia lei, due volte al piu'; un altro errore non si ripete
volte_, dorme_, R.time.sleep = {}, R.time.sleep, lambda _: None
for caso_, uscite_ in {"una volta": [R.persona.Registro.CAMBIATO, ""], "sempre": [R.persona.Registro.CAMBIATO] * 9, "un altro errore": ["il disco e' pieno", ""]}.items():
    chiamate_, resta_ = [], iter(uscite_)
    R.corri = lambda programma, *a, _r=resta_, _c=chiamate_: (_c.append(programma), (lambda u: (not u, "il registro " + u))(next(_r) if programma == "verifica.py" else ""))[1]
    volte_[caso_] = (bool(R.rifai_verifica_e_controllo(d_t)), chiamate_.count("verifica.py"))
R.corri, R.time.sleep = corre, dorme_
esito("se il registro cambia mentre la verifica lavora, lei si rilancia due volte al piu', e un altro errore si dice subito",
      volte_ == {"una volta": (False, 2), "sempre": (True, 3), "un altro errore": (True, 1)}, volte_)
FINITO = ([["quando", "finito"]], "")
esito("un annullamento dice quando e' cominciato, con la decisione, e quando e' finito, anche se il testo non cambia: interrotto, o con la verifica che non riesce, finisce "
      "rilanciato; con un file tenuto non lascia niente", tornate == {"intero": (FINITO, FINITO), "interrotto dopo la decisione": (([["quando"]], "ok"), FINITO),
                                                                     "la verifica non riesce": (([["quando"]], ""), FINITO), "con un file tenuto": (([], "ok"), FINITO),
                                                                     "una risposta in chat": (FINITO, FINITO)}, tornate)
# cio' che ha approvato un'altra persona, o che sta in un controllo gia' finito, si disfa solo con la conferma, che vale per quella cosa. Che un controllo e' finito lo
# segna la coda; di un documento chiuso da una coda di prima si sa quando si e' chiuso, e una traccia di prima non dice chi ha risposto
LUI, SI, chieste = "Bruno Rossi", "il «sì» che lasciava il testo com'era", {}
CHIUSO = {"pagina": {"chiuso": True, "quando": "2026-01-05T00:00:00"}}
R.rifai_verifica_e_controllo = lambda d: []
for caso_, di_, traccia_, passi_, attesa in (
        ("il testo com'era, di un altro", LUI, None, {}, f"il «sì» di {LUI} che lasciava il testo com'era, del 2026-01-02 alle 03:04"),
        ("suo, con il nome scritto in un altro modo", f" {CHI.upper()} ", None, {}, ""),
        ("suo, di un controllo finito", CHI, None, {"controllato": {"fine": "2026-01-03T00:00:00"}, "pagina": {"chat": True, "quando": "2026-01-04T00:00:00"}},
         f"{SI}, del 2026-01-02 alle 03:04, in un controllo già finito"),
        ("suo, dopo la fine del controllo", CHI, None, {"controllato": {"fine": "2026-01-01T00:00:00"}, **CHIUSO}, ""),
        ("suo, in un controllo rimasto sospeso e poi ripreso", CHI, None, {"pagina": {"chat": True, "quando": "2026-01-05T00:00:00"}}, ""),
        ("suo, in un documento chiuso da una coda di prima", CHI, {"chi": CHI}, CHIUSO, "la tua risposta, del 2026-01-02 alle 03:04, in un controllo già finito"),
        ("la risposta di un altro", LUI, {"chi": LUI}, {}, f"la risposta di {LUI}, del 2026-01-02 alle 03:04"),
        ("la risposta di un altro, in una traccia di prima", LUI, {}, {}, f"la risposta di {LUI}, del 2026-01-02 alle 03:04"),
        ("la sua risposta, che il registro porta con il nome di un altro", LUI, {"chi": CHI}, {}, "")):
    approvata(traccia_ is not None, di_, traccia_)
    (d_t.raw / "go.json").write_text(json.dumps({"passi": passi_}), encoding="utf-8")
    com_era = {f: f.read_bytes() for f in d_t.raw.iterdir()}
    z = R.annulla(d_t, CHI)
    if not attesa:
        chieste[caso_] = z["annullata"] is not None and "conferma" not in z or z
        continue
    fermo = z["annullata"] is None and {f: f.read_bytes() for f in d_t.raw.iterdir()} == com_era
    altra = R.annulla(d_t, CHI, None, None, "il codice di un'altra cosa")
    y = R.annulla(d_t, CHI, None, None, z.get("conferma"))
    chieste[caso_] = (fermo and altra == z and z["conferma"] in z["perche"] and y["annullata"] is not None and y["messaggio"].startswith(f"Ho annullato {attesa}. ")
                      and z["messaggio"] == f"Annullo {attesa}? Rispondi «sì» o «no».{A}{A}- pagina 1: la nota del punto") or (z, altra, y)
esito("cio' che ha approvato un'altra persona, o che sta in un controllo gia' finito, non si disfa: si dice di chi e', quando e che cos'e', e si chiede; con la conferma di "
      "quella cosa si disfa, e si dice di chi era", all(x is True for x in chieste.values()), chieste)
(d_t.raw / "go.json").unlink()
# il «sì» rilanciato, che la prima volta si e' fermato dopo il testo, dice le voci che chiude adesso; una che resta con un codice nuovo non e' chiusa
veri = R.voci_aperte, R.confronta
R._scrivi_file(d_t.raw, "", {"fonte_dal": "x", "riscritture": [{**TENUTO, "impronta": "entrata", "stesse": {"nuovo": "resta"}}]})
R.voci_aperte = lambda d, _volte=iter(({"p:chiusa", "p:resta", "c:c1"}, {"p:nuovo", "c:c1"})): next(_volte)
R.confronta = lambda d, voci, *_: {"impronta": "un'altra", "voci": []}
z = R.registra(d_t, CHI, "entrata")
R.voci_aperte, R.confronta = veri
esito("un «sì» rilanciato dice le voci che chiude adesso, e non una che ha solo cambiato codice", "gia_entrato" in z and (z["voci_chiuse"], z["voci_che_restano"]) == (["p:chiusa"], 2), z)
# un registro che nessuno puo' leggere ferma la verifica, che esce con le sue parole: la sessione legge il JSON, e ripete il suo comando
sys.modules["verifica"], vera = types.SimpleNamespace(Verifica=lambda *_: sys.exit(
    "VERIFICA - _raw/registro.csv non si legge (PermissionError): va guardato il file; poi si rilancia la verifica")), sys.modules.get("verifica")
risposte = []
for quale in ("mai entrata", "entrata"):
    try:
        risposte.append(R.registra(d_t, CHI, quale))
    except SystemExit as e:
        risposte.append({"entrato": "esce", "perche": str(e)})
del sys.modules["verifica"]
if vera:
    sys.modules["verifica"] = vera
NON_LEGGE = "_raw/registro.csv non si legge (PermissionError): va guardato il file; poi si rilancia lo stesso comando. Niente e' cambiato"
esito("con un registro che non si legge un «sì» non entra, e lo dice nella forma che la sessione legge, con il comando da ripetere; uno che era gia' entrato resta entrato",
      [(z["entrato"], z.get("perche"), z.get("avvisi"), z.get("voci_chiuse")) for z in risposte] == [(False, NON_LEGGE, None, None), (True, None, [NON_LEGGE], [])], risposte)
R.rifai_verifica_e_controllo = giro_vero
d_t.f("campione").write_bytes(R.in_csv(["id", "nel_md", "esito", "chi", "quando", "commento"], [
    {"id": "c1", "nel_md": "Uno, e due."}, {"id": "c2", "nel_md": "Uno, e due.", "commento": "da richiedere: la persona e' tornata indietro; risposta di prima: ok"}]))
CAMBIATA = {"n": 2, "chi": CHI, "quando": "2026-01-03T03:04:05", "voci": [], "cambi": [{"blocco": 0, "prima": ["Uno, e due."], "dopo": ["Uno e due."]}]}
usciti = [r["esito"] for r in csv.DictReader(io.StringIO(R.nel_campione(d_t, CAMBIATA, "Uno e due.")[d_t.f("campione")].decode("utf-8-sig")), delimiter=";")]
esito("una frase del campione mai guardata esce se una riscrittura la cambia; una su cui aspetta di nuovo la persona resta", usciti == ["esclusa", ""], usciti)


def a_mezzo(caso_: str) -> tuple[Path, list[str], list[str]]:
    """Un .md di tre paragrafi, il secondo diviso in due da una riscrittura, con i file rimasti com'erano dove il caso li nomina."""
    cart = T / f"meta-{caso_}"
    (cart / "_raw").mkdir(parents=True)
    vecchi_, nuovi_ = ["Uno.", "Due parole e altre tre.", "Tre."], ["Uno.", "Due parole", "e altre tre.", "Tre."]
    if caso_ in ("stesso-numero", "tornato"):
        nuovi_ = ["Uno.", "Due parole e altre due.", "Tre."]
    if caso_ == "aggiunto":
        nuovi_ = ["Uno.", "Un testo che mancava.", *vecchi_[1:]]
    mappa_, c_ = [el(0), el(1), el(2)], R.cambi_fra(vecchi_, nuovi_)
    if caso_ == "aggiunto":
        c_[0]["zone"] = [[RIQUADRO]]
    t_vecchio, t_nuovo = ("\n\n".join(x) + "\n" for x in (vecchi_, nuovi_))
    r_ = {"n": 1, "chi": CHI, "quando": "2026-01-02T03:04:05", "voci": [], "tenuti": {}, "cambi": R.con_gli_elementi(c_, mappa_), "md_prima": R.impronta_di(t_vecchio),
          "md_dopo": R.impronta_di(t_nuovo)}
    if caso_ == "annullato":
        r_["annullata"] = {"chi": CHI, "quando": "2026-01-02T04:04:05"}
    # il .md resta com'era; la mappa, che i programmi scrivono prima, e' gia' l'altra
    com_e = t_nuovo if caso_ in ("annullato", "manca la copia del testo") else t_vecchio
    (cart / "testo.md").write_text(com_e, encoding="utf-8", newline=A)
    (cart / "_raw" / "testo-noto.md").write_text(t_nuovo if caso_ == "annullato" else t_vecchio, encoding="utf-8", newline=A)
    (cart / "_raw" / "mappa.json").write_text(json.dumps({"elementi": mappa_ if caso_ in ("annullato", "tornato", "aggiunto") else R.elementi_dopo(mappa_, c_)}), encoding="utf-8")
    if caso_ in ("stesso-numero", "aggiunto"):
        (cart / "_raw" / "in-correzione.md").write_text(t_nuovo, encoding="utf-8", newline=A)
    R._scrivi_file(cart / "_raw", "", {"fonte_dal": "x", "riscritture": [r_]})
    return cart, vecchi_, nuovi_


ripresi = {}
for caso_ in ("diviso", "stesso-numero", "aggiunto", "manca la copia del testo", "annullato", "tornato"):
    cart, vecchi_, nuovi_ = a_mezzo(caso_)
    a_mano = R.riallinea(cart, cart / "_raw", "", "testo.md")
    com_e = R.blocchi_di((cart / "testo.md").read_text(encoding="utf-8"))
    ripresi[caso_] = (not a_mano and com_e == (vecchi_ if caso_ in ("annullato", "tornato") else nuovi_) and len(R.valide(cart / "_raw", "")) == (caso_ != "annullato")
                      and len(json.loads((cart / "_raw" / "mappa.json").read_text(encoding="utf-8"))["elementi"]) == len(com_e)
                      and (cart / "testo.md").read_bytes() == (cart / "_raw" / "testo-noto.md").read_bytes())
esito("un «sì» rimasto a meta', con la riscrittura segnata e il .md o la copia del testo com'erano, si finisce da solo, e cosi' un annullamento; un testo "
      "che e' tornato com'era per un'altra via resta com'e'", all(ripresi.values()), ripresi)
esito("e il paragrafo aggiunto tiene la zona da cui viene", json.loads((T / "meta-aggiunto" / "_raw" / "mappa.json").read_text(encoding="utf-8"))["elementi"][1]["fonti"] == [RIQUADRO])
tre = [T / f"insieme-{k}.txt" for k in range(3)]
[f.write_bytes(b"prima") for f in tre[:2]]
sostituisci = R.persona.sostituisci_file


def si_rifiuta(quale: Path):
    def prova(tmp, f, prima=None):
        if f == quale:
            Path(tmp).unlink()
            raise PermissionError(13, "tenuto", str(f))
        sostituisci(tmp, f, prima)
    return prova


rifiuti = []
for quale in (tre[1], tre[0]):
    R.persona.sostituisci_file = si_rifiuta(quale)
    try:
        R.scrivi_insieme({tre[2]: b"nuovo", tre[0]: b"dopo", tre[1]: b"dopo"})
    except PermissionError as e:
        rifiuti.append(R.non_si_scrive(e))
    finally:
        R.persona.sostituisci_file = sostituisci
    rifiuti.append([f.read_bytes() if f.exists() else None for f in tre])
R.scrivi_insieme({tre[2]: b"nuovo", tre[0]: b"dopo", tre[1]: b"dopo"})
esito("piu' file si scrivono tutti o nessuno: se uno si rifiuta quelli gia' sostituiti tornano com'erano, uno nuovo sparisce, e niente resta accanto; e si dice quale",
      rifiuti[1] == rifiuti[3] == [b"prima", b"prima", None] and "insieme-1.txt non si lascia scrivere" in rifiuti[0] and "Niente e' cambiato" in rifiuti[0]
      and [f.read_bytes() for f in tre] == [b"dopo", b"dopo", b"nuovo"] and not list(T.glob("insieme-*.nuovo")), rifiuti)
# due programmi sugli stessi file: chi ha finito con un file non tocca il turno che un altro vi ha gia' preso; e chi ha aspettato non riscrive cio' che l'altro ha scritto intanto
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t_:
    a_, b_, preso_, detti_ = Path(t_) / "a.json", Path(t_) / "b.json", [], []

    def poi_un_altro(tmp, f, prima=None):
        sostituisci(tmp, f, prima)
        if f == a_ and not preso_:
            preso_.append(R.persona.accanto(a_))
            preso_[0].write_bytes(b"dell'altro")

    def i_miei():
        try:
            R.scrivi_insieme({a_: b"mio", b_: b"mio"})
            detti_.append("scritto")
        except OSError as e:
            detti_.append(R.non_si_scrive(e))

    def come_prima():
        for f_ in (a_, b_):
            f_.write_bytes(b"prima")
    come_prima()
    R.persona.sostituisci_file = poi_un_altro
    i_miei()
    R.persona.sostituisci_file = sostituisci
    suo_ = bool(preso_) and preso_[0].exists()
    if suo_:
        sostituisci(preso_[0], a_)
    dopo_ = a_.read_bytes(), b_.read_bytes()
    come_prima()
    turno_, io_ = R.persona.accanto(a_), threading.Thread(target=i_miei)
    io_.start()
    time.sleep(0.3)
    turno_.write_bytes(b"dell'altro")
    sostituisci(turno_, a_)
    io_.join(30)
    esito("due programmi che scrivono insieme gli stessi file: chi ha finito con uno lascia il turno a chi l'ha preso, e chi ha aspettato, se un altro l'ha riscritto, non scrive niente e lo dice", suo_ and dopo_ == (b"dell'altro", b"mio")
          and detti_[0] == "scritto" and "a.json l'ha appena riscritto un altro programma. Niente e' cambiato" in detti_[1] and (a_.read_bytes(), b_.read_bytes()) == (b"dell'altro", b"prima") and not list(Path(t_).glob("*.nuovo")), (suo_, dopo_, detti_))
if os.name == "nt":
    # un file tenuto aperto davvero: gli altri non si toccano nemmeno per un momento
    com_era = tre[0].stat()
    with open(tre[1], "rb"), contextlib.suppress(PermissionError):
        R.scrivi_insieme({tre[0]: b"poi", tre[1]: b"poi"})
    esito("se uno e' aperto in un altro programma gli altri non si sostituiscono", (tre[0].stat().st_ino, tre[0].stat().st_mtime_ns) == (com_era.st_ino, com_era.st_mtime_ns))
    tenuto = open(tre[1], "rb")
    threading.Timer(0.3, tenuto.close).start()
    R.scrivi_insieme({tre[0]: b"infine", tre[1]: b"infine"})
    esito("uno che un altro programma tiene per un istante si aspetta, e si scrivono tutti", [f.read_bytes() for f in tre[:2]] == [b"infine", b"infine"], tre)


class Finta:
    """Cio' che che_cosa_resta usa di una verifica: i paragrafi e i punti."""
    def __init__(self, md, *punti):
        self.md, self.punti = md, [dict({"tipo": "punteggiatura", "pagina": 1, "nota": "punteggiatura solo nel PDF: ','  solo nel .md: ''", "pdf": "", "md": ""}, **x) for x in punti]


class DocFinto:
    def f(self, nome):
        return T / "nessun-registro.csv"


def resta(q, p_, cambi_):
    a, s, _ = R.che_cosa_resta(DocFinto(), Finta(["A.", "B.", "C."], dict(q, id="q")), Finta(["A.", "B.", "C."], dict(p_, id="p")), cambi_, [])
    return "persona" if a else "sessione" if s else "nessuno"


UN_CAMBIO = [{"blocco": 0, "prima": ["A."], "dopo": ["A,"]}]
la = lambda n, k=0: {"segno": {"caratteri": [n], "posto": n, "giallo": []}, "blocco_md": k}  # noqa: E731
senza = lambda n, k=0: {"segno": {"caratteri": [], "posto": n, "giallo": []}, "blocco_md": k}  # noqa: E731
STESSE = {"lo stesso carattere della pagina, con le parole vicine cambiate": (la(5), la(5), "sessione"), "un'altra virgola della stessa pagina": (la(5), la(90, 1), "persona"),
          "un'altra virgola dello stesso paragrafo": (la(5), la(9), "persona"), "un segno in piu' nello stesso posto": (senza(5), senza(5), "sessione"),
          "un segno in piu' in un altro paragrafo": (senza(5), senza(5, 1), "persona"), "un segno in piu' piu' avanti": (senza(5), senza(8), "persona"),
          "la stessa cella con un altro testo": (dict(la(5), tipo="tabella", md="0.42"), dict(la(5), tipo="tabella", md="0.43"), "persona")}
trovate = {k: resta(q, p_, UN_CAMBIO) for k, (q, p_, _) in STESSE.items()}
esito("una differenza e' quella di prima solo nello stesso posto: " + ", ".join(STESSE), all(trovate[k] == x for k, (*_, x) in STESSE.items()), trovate)
A_PAROLE = {"riga 4 della tabella: cella riga 4, colonna 2: nel PDF, in quella posizione, i caratteri (o il loro ordine) sono diversi":
            "Nella tabella, riga 4, colonna 2: nel PDF c'è «0.61», nel .md «061».",
            "riga 4 della tabella: cella riga 4, colonna 2: segni solo nel PDF: '±'  solo nel .md: ''": "Nella tabella, riga 4, colonna 2: nel PDF c'è «±», nel .md no.",
            "riga 4 della tabella: cella riga 4, colonna 2: segni meno: nel PDF 1, nel .md 0": "Nella tabella, riga 4, colonna 2: i segni meno nel PDF sono 1, nel .md 0.",
            "riga 4 della tabella: nel PDF questa riga non ha gli stessi caratteri: mancano '.', la riga dopo nel PDF porta anche ''": "Nella tabella, riga 4: nel PDF c'è «0.61», nel .md «061».",
            "riga 4 della tabella: cella riga 4, colonna 2: il testo e' cambiato, e qui il confronto con il PDF non arriva":
            "Nella tabella, riga 4, colonna 2: il testo è cambiato, e qui non lo so confrontare con il PDF: guardalo sulla pagina.",
            "intestazione, colonna 3: il testo e' cambiato, e qui il confronto con il PDF non arriva":
            "Nella tabella, intestazione, colonna 3: il testo è cambiato, e qui non lo so confrontare con il PDF: guardalo sulla pagina."}
dette = {k: R.a_parole({"tipo": "tabella", "nota": k, "pdf": "0.61", "md": "061"}) for k in A_PAROLE}
esito("di una cella di tabella la persona legge la riga, la colonna, e che cosa portano il PDF e il .md", dette == A_PAROLE, dette)
t = R.tratti_che_cambiano("we take $x^{2}$ . Note that the long sentence goes on for a while and then it says one thing at the end",
                          "we take $x^{2}$.$^{41,42}$ Note that the long sentence goes on for a while and then it says two thing at the end")
esito("due posti lontani dello stesso paragrafo sono due gruppi, e ognuno porta i suoi tratti", len(t) == 2 and all(t), t)
x, y = "a function of $\\phi_{1}$ With the increase of $\\phi_{l}, D$ decreases", "a function of $\\phi_{1}$. With the increase of $\\phi_{1}, D$ decreases"
t = R.tratti_che_cambiano(x, y)
in_x, in_y = R.solo_cio_che_cambia(x, y, t[0])
riga = " ".join(R.disegnato(y, "", in_y))
esito("due cambi vicini si mostrano insieme, e in rosso stanno le sole cose che cambiano", len(t) == 1 and len(in_y) == 2
      and "textbf{With" not in riga and "textbf{increase" not in riga and riga.count("textcolor") == 2, (t, in_x, in_y, riga))
SUL_PDF = True

# ---------------------------------------------------------------- il giro intero, su un PDF vero

RIGHE_PDF = [(770, "A study of gels"),
             (730, "The liquid fraction fl grows with time, and the gas fraction fg falls."),
             (700, "Sorption kinetics depend on the water content, the salt content and the thickness."),
             (670, "We compared the model with the data of 2021 and found good agreement."),
             (640, "The last paragraph has no errors at all and must never change.")]
LETTURA = ["A study of gels", "The liquid fraction f1 grows with time, and the gas fraction fg falls.",
           "Sorption kinetics depend on the water content the salt content and the thickness.",
           "We compared the model with the data of 2012 and found good agreement.", RIGHE_PDF[4][1]]


def pdf_di_prova(righe, disegni: str = "") -> bytes:
    """Un PDF di una pagina: le righe (y, testo), o (y, [(testo, corpo, quanto piu' in alto)…]); o, in una tabella, (y, {x: testo o pezzi…}); e i comandi
    che vi disegnano altro."""
    def scritta(y, t, x=72):
        if isinstance(t, dict):
            return " ".join(scritta(y, c, x_) for x_, c in t.items())
        if isinstance(t, str):
            return f"1 0 0 1 {x} {y} Tm ({t}) Tj"
        return f"1 0 0 1 {x} {y} Tm " + " ".join(f"/F1 {corpo} Tf {alto} Ts ({c}) Tj" for c, corpo, alto in t) + " /F1 12 Tf 0 Ts"
    testo = "BT /F1 12 Tf " + " ".join(scritta(y, t) for y, t in righe) + " ET " + disegni
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               f"<< /Length {len(testo)} >>{A}stream{A}{testo}{A}endstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    out, pos = "%PDF-1.4" + A, []
    for n, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{n} 0 obj{A}{o}{A}endobj{A}"
    inizio = len(out)
    out += f"xref{A}0 {len(oggetti) + 1}{A}0000000000 65535 f {A}" + "".join(f"{x:010d} 00000 n {A}" for x in pos)
    return (out + f"trailer{A}<< /Size {len(oggetti) + 1} /Root 1 0 R >>{A}startxref{A}{inizio}{A}%%EOF{A}").encode("latin-1")


def lancia(programma: str, *a) -> tuple[int, str]:
    r = subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / programma), *map(str, a)], capture_output=True)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def documento(nome: str, pdf: bytes | None = None, blocchi: list[dict] | None = None):
    """Il documento letto, con gli errori della lettura nel .md, e verificato: il Doc del controllo."""
    import controllo as C
    cart = LAVORO / nome
    (cart / "_raw" / "mineru").mkdir(parents=True)
    (cart / "doc.pdf").write_bytes(pdf or pdf_di_prova(RIGHE_PDF))
    blocchi = blocchi or [{"type": "doc_title" if k == 0 else "text", "content": [{"type": "text", "content": t}],
                           "bbox": [.1, (842 - y - 13) / 842, .97, (842 - y + 5) / 842]} for k, ((y, _), t) in enumerate(zip(RIGHE_PDF, LETTURA))]
    (cart / "_raw" / "mineru" / "middle_json.json").write_text(json.dumps(
        {"pages": [{"page_idx": 0, "blocks": blocchi}], "metadata": {}}), encoding="utf-8")
    for prog, *resto in (("pdf2md.py",), ("verifica.py", "--aggiorna")):
        rc, out = lancia(prog, cart / "doc.pdf", *resto)
        if rc:
            raise RuntimeError(f"{prog}: {out[-1500:]}")
    return C.Doc(cart / "doc.pdf", None)


def registro(d) -> dict[str, dict]:
    with open(d.f("registro"), encoding="utf-8-sig", newline="") as h:
        return {r["id"]: r for r in csv.DictReader(h, delimiter=";")}


def aperti(d) -> list[str]:
    return sorted(i for i, r in registro(d).items() if r["stato"] == "aperto")


def paragrafi(d) -> list[str]:
    return R.blocchi_di(d.md.read_text(encoding="utf-8"))


def correggi(d, *coppie: tuple[str, str]) -> None:
    """Cio' che fa la sessione: apre la copia e la corregge."""
    copia = Path(R.apri(d)["copia"])
    t = copia.read_text(encoding="utf-8")
    for prima, dopo in coppie:
        assert t.count(prima) == 1, (prima, t)
        t = t.replace(prima, dopo)
    copia.write_text(t, encoding="utf-8", newline=A)


def foto(d) -> dict[str, bytes]:
    return {str(f.relative_to(d.dir)): f.read_bytes() for f in sorted(d.dir.rglob("*")) if f.is_file() and "in-correzione" not in f.name}


try:
    import pypdfium2  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError:
    print("nota  le prove sul PDF non girano: a questo Python mancano pypdfium2 o PIL", flush=True)
else:
    if PARTE is None:
        # le parti lavorano ognuna sul suo documento, ognuna nel suo processo, quattro per volta
        with concurrent.futures.ThreadPoolExecutor(4) as insieme:
            figli = list(insieme.map(lambda p: subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / Path(__file__).name), "--parte", p],
                                                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT), PARTI))
        for p, figlio in zip(PARTI, figli):
            righe = figlio.stdout.decode("utf-8", "replace").splitlines()
            print(A.join(righe), flush=True)
            ESITI += [r.startswith("ok ") for r in righe if r.startswith(("ok ", "FALLITA "))]
            if f"parte {p}: arrivata in fondo" not in righe:
                # una parte che cade a meta' esce con 1, come una con una prova fallita: senza questa riga le prove che non ha
                # fatto non mancherebbero a nessuno
                esito(f"la parte «{p}» arriva in fondo", False, f"uscita {figlio.returncode}")

if PARTE == "uno":
    d = documento("uno")
    com_era = paragrafi(d)
    all_inizio = len(aperti(d))
    esito("la lettura ha tre errori, e la verifica li trova", all_inizio >= 3 and any("f1 grows" in b for b in com_era),
          (aperti(d), com_era))

    # mostra non scrive
    correggi(d, ("fraction f1 grows", "fraction fl grows"))
    prima = foto(d)
    x = R.mostra(d, [])
    esito("mostra porta il prima e il dopo, la domanda e l'impronta, senza avvisi per una correzione giusta",
          "Prima:" in x["messaggio"] and "Dopo:" in x["messaggio"] and R.DOMANDA in x["messaggio"] and x["impronta"]
          and not x["avvisi"] and not x["per_te"], x)
    esito("mostra non cambia nessun file del documento", foto(d) == prima,
          [k for k in prima if foto(d).get(k) != prima[k]])

    # un'impronta vecchia
    correggi_di_nuovo = Path(R.apri(d)["copia"])
    correggi_di_nuovo.write_text(correggi_di_nuovo.read_text(encoding="utf-8").replace("grows with time", "grows with the time"),
                                 encoding="utf-8", newline=A)
    y = R.registra(d, CHI, x["impronta"])
    esito("se la copia cambia dopo il messaggio niente entra, e torna il messaggio nuovo",
          y["entrato"] is False and y["impronta"] != x["impronta"] and paragrafi(d) == com_era, y)
    correggi_di_nuovo.write_text(correggi_di_nuovo.read_text(encoding="utf-8").replace("grows with the time", "grows with time"),
                                 encoding="utf-8", newline=A)

    # registra
    x = R.mostra(d, [])
    y = R.registra(d, CHI, x["impronta"])
    attesi = [b.replace("f1 grows", "fl grows") for b in com_era]
    esito("al «sì» il testo mostrato entra subito, e nessun altro paragrafo cambia", y["entrato"] and not y["avvisi"]
          and paragrafi(d) == attesi, (y, paragrafi(d)))
    esito("il punto corretto non e' piu' aperto, e gli altri si'", len(aperti(d)) == all_inizio - 1, aperti(d))
    # due differenze nello stesso paragrafo: corretta la prima, la seconda si dice alla sessione con il codice e il ritaglio
    anno = {i for i, r in registro(d).items() if r["stato"] == "aperto" and "2012" in r["md"]}
    correggi(d, ("data of 2012 and", "data of 2022 and"))
    x = R.mostra(d, [])
    Path(R.apri(d)["copia"]).unlink()
    correggi(d, ("We compared the model", "We compared a model"))
    y = R.mostra(d, [])
    esito("cio' che resta nello stesso paragrafo va alla sessione con il codice che il controllo conosce e il suo ritaglio",
          y["restano"] and {z["codice"][2:] for z in y["restano"]} <= anno and all(Path(z["ritaglio"]).is_file() for z in y["restano"]),
          (anno, x["restano"], y["restano"]))
    Path(R.apri(d)["copia"]).unlink()
    segnata = R.valide(d.raw, d.suf)[-1]
    esito("la riscrittura porta prima, dopo, chi e quando", segnata["chi"] == CHI and segnata["quando"]
          and segnata["cambi"][0]["prima"] == [com_era[2]] and segnata["cambi"][0]["dopo"] == [attesi[2]], segnata)
    rc, out = lancia("pdf2md.py", d.pdf)
    esito("pdf2md.py non rigenera il .md dalla lettura", rc == 0 and "non si rigenera" in out and paragrafi(d) == attesi, out[-400:])
    rc, out = lancia("pdf2md.py", d.pdf, "--rifai")
    esito("nemmeno una lettura nuova cancella le correzioni della persona", rc != 0 and "--da-capo" in out and paragrafi(d) == attesi, out[-400:])

    # nessuna correzione si rifiuta
    correggi(d, ("content the salt", "content, the salt"), ("good agreement.", "good agreement.$^{41,42}$"),
             ("The last paragraph has no errors", "A new paragraph, which the reading had lost." + A + A + "The <b>last</b> paragraph has no errors"))
    x = R.mostra(d, [])
    esito("una correzione su piu' paragrafi, con un «$» in piu', un paragrafo nuovo e dell'HTML si mostra: all'HTML la "
          "sessione e' avvisata", x["messaggio"].count("Dopo:") == 4 and any("HTML" in z for z in x["per_te"]), x)
    y = R.registra(d, CHI, x["impronta"])
    esito("ed entra tutta", y["entrato"] and len(paragrafi(d)) == len(attesi) + 1 and "$^{41,42}$" in paragrafi(d)[4]
          and "<b>last</b>" in paragrafi(d)[-1], (y, paragrafi(d)))
    correggi(d, ("the model with", "the $model with"))
    x = R.mostra(d, [])
    esito("una formula che non si chiude si mostra com'e' scritta, e la sessione lo sa prima",
          "non lo so disegnare" in x["messaggio"] and any("non si chiude" in z for z in x["per_te"]), x)
    esito("e se la persona la approva entra lo stesso", R.registra(d, CHI, x["impronta"])["entrato"]
          and "$model" in d.md.read_text(encoding="utf-8"))

    # una correzione dei programmi annullata, quando il .md non si rigenera: esce dal suo posto, e solo da quello
    import pdf2md as P
    zone = [{"fonti": [{"p": 0}]}, {"fonti": [{"p": 0}]}]
    c = {"id": "q", "pagina": 1, "prima": "$D_{1}$", "dopo": "$D_{l}$", "intorno": "and $D_{1}$ are"}
    testi = ["here and $D_{l}$ are", "there $D_{l}$ is"]
    tolta = P.togli_dal_testo(testi, zone, c)
    altrove = ["the person wrote it again", "there $D_{l}$ is"]
    esito("una correzione annullata esce dal solo suo posto; se la persona l'ha riscritto, il testo resta il suo", tolta
          and testi == ["here and $D_{1}$ are", "there $D_{l}$ is"] and not P.togli_dal_testo(altrove, zone, c)
          and altrove == ["the person wrote it again", "there $D_{l}$ is"], (testi, altrove))

    # annulla
    prima_di = (paragrafi(d), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"])
    correggi(d, ("Sorption kinetics depend", "Sorption kinetics" + A + A + "depend"))
    y = R.registra(d, CHI, R.mostra(d, [])["impronta"])
    diviso = len(paragrafi(d))
    z = R.annulla(d, CHI, None)
    esito("annulla rimette i paragrafi e la mappa com'erano", diviso == len(prima_di[0]) + 1 and z["annullata"] == y["numero"]
          and (paragrafi(d), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]) == prima_di, z)
    z = R.annulla(d, CHI, 1)
    esito("annulla una riscrittura di prima senza toccare quelle venute dopo", z["annullata"] == 1
          and "f1 grows" in paragrafi(d)[2] and "$^{41,42}$" in d.md.read_text(encoding="utf-8"), (z, paragrafi(d)))

    # fuori dal controllo non c'e' un ritaglio: la pagina la disegna apri
    (rc1, o1), (rc2, o2) = [lancia("riscrivi.py", "apri", d.pdf, "--pagina", n) for n in (1, 7)]
    con, fuori = json.loads(o1), json.loads(o2)
    with Image.open(con["pagina"]) as im:
        misure = im.size
    esito("apri con --pagina da' anche l'immagine di quella pagina del PDF; di una pagina che non c'e' lo dice, e la copia si apre lo stesso",
          rc1 == rc2 == 0 and min(misure) > 1000 and Path(con["pagina"]).is_relative_to(d.raw) and con["copia"] == fuori["copia"]
          and fuori["pagina"] is None and "il PDF ha 1 pagine, e la 7 non c'e'" in fuori["perche_la_pagina"], (misure, o1, o2))

if PARTE == "due":
    # la persona tiene un testo diverso dal PDF
    d = documento("due")
    correggi(d, ("found good agreement", "found wood agreement"))
    x = R.mostra(d, [])
    Path(R.apri(d)["copia"]).unlink()
    LONTANO = "Nel .md di adesso lì non c'è differenza dal PDF."
    esito("se la correzione allontana dal PDF un testo che era come lui, il messaggio lo dice prima del «sì»: la differenza e' del testo nuovo, e quello di adesso non l'ha", len(x["avvisi"]) == 1
          and x["avvisi"][0].startswith("Nel PDF c'è «g», nel testo nuovo «w».") and x["avvisi"][0].endswith(LONTANO) and x["avvisi"][0] in x["messaggio"], x)
    # qui il .md ha «2012» e la pagina «2021»: il testo di adesso e' gia' diverso
    correggi(d, ("the data of 2012", "the data of 2022"))
    x = R.mostra(d, [])
    esito("una differenza dal PDF si dice nel messaggio, prima del «sì»; dove quello di adesso era gia' diverso non si dice che non lo era", len(x["avvisi"]) == 1 and "Attenzione" in x["messaggio"]
          and "nel testo nuovo «2»." in x["avvisi"][0] and LONTANO not in x["messaggio"], x)
    sull_anno = [i for i, r in registro(d).items() if r["stato"] == "aperto" and "2012" in r["md"] + r["prima"]]
    n_prima = len(aperti(d))
    R.registra(d, CHI, x["impronta"])
    chiusi = [r for r in registro(d).values() if r["chi"] == CHI]
    esito("approvata, il punto si chiude a nome della persona", "2022" in d.md.read_text(encoding="utf-8")
          and sull_anno and len(aperti(d)) == n_prima - len(sull_anno) and chiusi
          and all(r["esito"] == "ok" and "riscrittura 1" in r["commento"] for r in chiusi), (aperti(d), sull_anno, chiusi))
    lancia("verifica.py", d.pdf, "--aggiorna")
    esito("e non torna al giro dopo", len(aperti(d)) == n_prima - len(sull_anno) and "2022" in d.md.read_text(encoding="utf-8"),
          aperti(d))

    # il testo e' giusto com'e'
    voce = next(i for i, r in registro(d).items() if r["stato"] == "aperto" and "," in r["nota"])
    com_era = d.md.read_bytes()
    x = R.mostra(d, [])
    esito("senza niente che cambia e senza una voce non c'e' niente da mostrare", x["messaggio"] is None and x["per_te"], x)
    x = R.mostra(d, [f"p:{voce}"])
    esito("se la voce aveva una correzione proposta e la copia non la porta, lo si dice alla sessione prima di mostrare il testo com'e'",
          len(x["per_te"]) == 1 and voce in x["per_te"][0] and "una correzione proposta, «content, the salt» al posto di «content the salt»" in x["per_te"][0], x["per_te"])
    y = R.registra(d, CHI, x["impronta"])
    esito("una voce il cui testo e' giusto si chiude con lo stesso giro, e il .md non cambia di un byte",
          R.DOMANDA_COM_E in x["messaggio"] and y["entrato"] and voce not in aperti(d) and d.md.read_bytes() == com_era, (x, y, aperti(d)))
    z = R.annulla(d, CHI, None)
    esito("se la persona ci ripensa la voce torna aperta, con la traccia, e non si richiude da sola", z["annullata"] == y["numero"]
          and voce in aperti(d) and "annullato da " + CHI in registro(d)[voce]["commento"], (z, registro(d)[voce]))

    # una correzione proposta che la persona non vuole: «il testo di adesso e' giusto, quello con la correzione no»
    import controllo as C
    from revisione import CAMPI_PROPOSTE
    sull_indice = next(i for i, r in registro(d).items() if r["stato"] == "aperto" and "f1" in r["md"])
    C.scrivi_csv(d.raw / "proposte-giudici.csv", CAMPI_PROPOSTE, [
        {"id": sull_indice, "prima": "fraction f1 grows", "dopo": "fraction fl grows", "commento": "composta", "quando": "2026-01-01"}])
    lancia("controllo.py", "prepara", d.pdf)
    chieste, com_era = [v["codice"] for v in C.voci_della_parte_d(d)], d.md.read_bytes()
    x = R.mostra(d, chieste)
    y = R.registra(d, CHI, x["impronta"])
    esito("una correzione proposta che la persona non vuole si chiude con lo stesso giro, a suo nome: il testo resta com'e', e la "
          "proposta non torna", len(chieste) == 1 and chieste[0].startswith(f"r:{sull_indice}:") and R.DOMANDA_COM_E in x["messaggio"]
          and y["entrato"] and d.md.read_bytes() == com_era and sull_indice not in aperti(d) and registro(d)[sull_indice]["chi"] == CHI
          and not C.voci_della_parte_d(d), (chieste, x, y))
    R.annulla(d, CHI, None)

    # le fini riga
    d.md.write_bytes(d.md.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    correggi(d, ("fraction f1 grows", "fraction fl grows"))
    R.registra(d, CHI, R.mostra(d, [])["impronta"])
    byte = d.md.read_bytes()
    esito("le fini riga del .md restano quelle che aveva", byte.count(b"\n") == byte.count(b"\r\n") and b"fl grows" in byte)

    # la copia di prima, quando il .md cambia sotto
    correggi(d, ("The last paragraph", "The very last paragraph"))
    d.md.write_text(d.md.read_text(encoding="utf-8").replace("A study", "One study"), encoding="utf-8", newline=A)
    x = R.apri(d)
    esito("se il .md cambia sotto una copia gia' corretta la copia di prima resta, e se ne apre una nuova",
          "The very last" in Path(x["copia_di_prima"]).read_text(encoding="utf-8")
          and "One study" in Path(x["copia"]).read_text(encoding="utf-8"), x)

    d.md.write_text(d.md.read_text(encoding="utf-8").replace("One study", "Our study"), encoding="utf-8", newline=A)
    x = R.mostra(d, [])
    esito("una copia nata da un altro .md non si mostra: rimetterebbe com'era cio' che e' entrato dopo",
          x["messaggio"] is None and "apri" in x["per_te"][0], x)

    # il .md aperto e corretto a mano, fuori dai programmi
    [f.unlink(missing_ok=True) for f in R.copia_di(d)]
    prima_a_mano = paragrafi(d)
    d.md.write_text(d.md.read_text(encoding="utf-8").replace("The last paragraph", "A line of my own." + A + A + A + "The last paragraph"),
                    encoding="utf-8", newline=A)
    rc, out = lancia("verifica.py", d.pdf, "--aggiorna")
    mappa = json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]
    ultima = R.valide(d.raw, d.suf)[-1]
    esito("il .md corretto a mano vale: la verifica gira, la mappa segue i paragrafi e la modifica si segna", rc == 0
          and "A line of my own." in paragrafi(d) and len(mappa) == len(paragrafi(d)) and "a mano" in ultima["chi"], (out[-400:], ultima))
    z = R.annulla(d, CHI, ultima["n"])
    esito("e si disfa con il suo numero", z["annullata"] == ultima["n"] and "modifica fatta a mano" in z["messaggio"] and paragrafi(d) == prima_a_mano, (z, paragrafi(d)))

    # da capo
    rc, out = lancia("pdf2md.py", d.pdf, "--da-capo")
    tenute = [f.name for f in d.raw.glob("*-prima-*")]
    esito("--da-capo riparte dalla lettura, e il .md e le riscritture di prima restano", rc == 0 and paragrafi(d)[2] == LETTURA[1]
          and len(tenute) == 2 and not R.e_la_fonte(d.raw, d.suf), (out[-300:], tenute))

if PARTE == "tre":
    # il controllo in chat. Un documento nuovo non ha un campione, e uno cominciato con una versione di prima tiene il suo
    d = documento("tre")
    from verifica import Verifica
    (d.raw / "campione-ritagli").mkdir()
    with open(d.f("campione"), "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=Verifica.CAMPI_CAMPIONE, delimiter=";", restval="")
        w.writeheader()
        w.writerows([{"id": "c0a1", "tipo": "frase", "pagina": "1", "riga": "9", "nel_md": RIGHE_PDF[4][1], "giro": "1"},
                     {"id": "c0a2", "tipo": "frase", "pagina": "1", "riga": "1", "nel_md": "A study of gels", "giro": "1"}])
    lancia("controllo.py", "prepara", d.pdf)
    esito("prima del primo messaggio il .md si rigenera ancora", not R.e_la_fonte(d.raw, d.suf))
    parole, visti, entrata, alla_sessione, conto = T / "parole.txt", [], None, None, []
    for _ in range(4):
        m = json.loads(lancia("controllo.py", "messaggio", d.pdf)[1])
        if not m["voci"][0].startswith("p:"):
            break
        visti += m["voci"]
        proposta = "Correzione proposta" in m["messaggio"]
        conto.append(tuple(int(n) for n in re.search(r"Voce (\d+) di (\d+)", m["messaggio"]).groups()))
        parole.write_text("sì" if proposta else "manca la virgola", encoding="utf-8")
        r = json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--file", parole, "--chi", CHI)[1])
        if proposta:
            entrata = entrata or (m["voci"], d.md.read_text(encoding="utf-8"), r, m["voci"][0][2:] in aperti(d))
        else:
            alla_sessione = r
            break
    esito("dal primo messaggio il .md e' la fonte", R.e_la_fonte(d.raw, d.suf))
    esito("un «sì» a una correzione proposta entra subito nel .md, e la voce non torna", entrata is not None
          and ("fl grows" in entrata[1] or "2021" in entrata[1] or "content, the" in entrata[1]) and not entrata[2]["avvisi"] and not entrata[3],
          (entrata, visti))
    esito("il conto delle voci va avanti anche quando il file del controllo si rifa'", len(conto) >= 2 and conto[0][0] == 1
          and all(b[0] > a[0] and b[1] == a[1] for a, b in zip(conto, conto[1:])), conto)
    if alla_sessione is None:
        # ogni voce aveva una proposta: la strada delle parole si prova sulla prima voce rimasta, o su quella del campione
        m = json.loads(lancia("controllo.py", "messaggio", d.pdf)[1])
        parole.write_text("manca una parola", encoding="utf-8")
        alla_sessione = json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--file", parole, "--chi", CHI)[1])
    esito("le voci da correggere portano la copia da correggere", Path(alla_sessione.get("copia", "manca")).is_file()
          and alla_sessione["alla_sessione"], alla_sessione)
    # una voce del campione corretta con la persona e' un errore trovato da lei, e corretto
    rc, out = lancia("controllo.py", "prepara", d.pdf)
    with open(d.f("campione"), encoding="utf-8-sig", newline="") as h:
        del_campione = next((r for r in csv.DictReader(h, delimiter=";") if not r["esito"] and "last paragraph" in r["nel_md"]), None)
    if del_campione:
        correggi(d, ("must never change", "must never ever change"))
        x = R.mostra(d, [f"c:{del_campione['id']}"])
        y = R.registra(d, CHI, x["impronta"])
        esito("registra dice quali voci il testo nuovo ha chiuso", f"c:{del_campione['id']}" in y["voci_chiuse"]
              and y["voci_che_restano"] > 0, y)
        with open(d.f("campione"), encoding="utf-8-sig", newline="") as h:
            r = next(r for r in csv.DictReader(h, delimiter=";") if r["id"] == del_campione["id"])
        stato = json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))["campione"]
        esito("una voce del campione corretta con la persona conta come errore trovato e corretto da lei",
              y["entrato"] and r["esito"] == "errore" and r["chi"] == CHI and stato["corretti_dalla_persona"] == 1 and stato["errori"] == 0, (y, r, stato))
    else:
        esito("il documento di prova ha una voce del campione sull'ultimo paragrafo", False, "nessuna")

if PARTE == "quattro":
    # un punto che una persona ha gia' deciso, e poi le parole vicine cambiano: il punto cambia identificativo, e resta deciso da lei
    ALTRA = "Bea Rossi"
    d = documento("quattro")
    correggi(d, ("the data of 2012", "the data of 2022"))
    R.registra(d, CHI, R.mostra(d, [])["impronta"])
    decisi = {i for i, r in registro(d).items() if r["chi"] == CHI and r["esito"] == "ok"}
    correggi(d, ("of 2022 and found", "of 2022 and we found"))
    y = R.registra(d, ALTRA, R.mostra(d, [])["impronta"])
    passati = R.valide(d.raw, d.suf)[-1]["gia_decisi"]
    lancia("verifica.py", d.pdf, "--aggiorna")
    righe = registro(d)
    esito("un punto gia' deciso che cambia identificativo perche' le parole vicine cambiano resta chiuso, a nome di chi l'aveva deciso, e dice quale punto era",
          y["entrato"] and passati and {x["punto"] for x in passati.values()} <= decisi and not set(passati) & (decisi | set(aperti(d)))
          and all(righe[i]["esito"] == "ok" and righe[i]["chi"] == CHI and "era il punto" in righe[i]["commento"] for i in passati), (decisi, passati, aperti(d)))

if PARTE == "cinque":
    # la pagina stampa cio' che la verifica non vede: un indice di corpo 11 fra lettere di corpo 12, e il trattino di uno ione in apice. Accanto,
    # gli stessi avvisi dove sono veri: la cifra in linea, il trattino che il PDF non ha, anche in uno solo di due ioni
    RIGHE_5 = [(770, "A study of gels"), (730, [("In a glass: Beads of CaCl", 12, 0), ("2", 11, -2.4), (" in water, at rest.", 12, 0)]),
               (700, "The share of H2O in the beads is fixed by the salt."),
               (670, [("The ions of Br", 12, 0), ("\\226", 8, 4), (" and of OH", 12, 0), ("-", 8, 4), (" move in the beads.", 12, 0)]),
               (640, [("The ions of Cl", 12, 0), ("\\226", 8, 4), ("\\226first those of I, then the others, are slow.", 12, 0)]),
               (610, [("The salts of MgCl", 12, 0), ("2", 11, -2.4), (" swell the beads.", 12, 0)]), (580, "The flow of CO2 dries the beads."),
               (540, "E = 5 kJ"), (500, [("*", 8, 4), (" These authors share the work.", 12, 0)]),
               (460, "The first words of a long paragraph speak of the beads, and then of the salt that"), (446, "keeps them apart, until the last words close it.")]
    T_, F_ = (lambda x: {"type": "text", "content": x}), (lambda x: {"type": "equation_inline", "content": x})
    LETTI_5 = [("doc_title", [T_("A study of gels")]), ("text", [T_("In a glass: Beads of CaCl2 in water, at rest.")]), ("text", [T_(RIGHE_5[2][1])]),
               ("text", [T_("The ions of Br and of OH move in the beads.")]), ("text", [T_("The ions of Cl\u2013first those of I, then the others, are slow.")]),
               ("text", [T_("The salts of "), F_("\\mathrm{MgCl_2}"), T_(" swell the beads.")]), ("text", [T_("The flow of "), F_("\\mathrm{CO_2}"), T_(" dries the beads.")]),
               ("equation", "E = 5 kJ"), ("page_footnote", [F_("^{*}"), T_(" These authors shared the work.")]), ("text", [T_(f"{RIGHE_5[-2][1]} {RIGHE_5[-1][1]}")])]
    d = documento("cinque", pdf_di_prova(RIGHE_5), [
        {"type": tipo, "content": letto, "bbox": [.1, (842 - y - 14) / 842, .97, (842 - y + (20 if y == 460 else 6)) / 842]} for (y, _), (tipo, letto) in zip(RIGHE_5, LETTI_5)])
    RITAGLIO = "[image from the original PDF](formulas/p001-eq01.png)"
    CASI = {"indice": ("Beads of CaCl2 in", "Beads of $\\mathrm{CaCl_2}$ in"), "in linea": ("share of H2O in", "share of $\\mathrm{H_2O}$ in"),
            "trattino": ("Br and of OH move", "$\\mathrm{Br^{\u2013}}$ and of $\\mathrm{OH^{-}}$ move"),
            "senza trattino": ("Cl\u2013first those of I,", "$\\mathrm{Cl^{-}}$\u2013first those of $\\mathrm{I^{-}}$,"),
            "indice che c'era": ("swell the", "swelled the"), "in linea che c'era": ("dries the", "dried the")}
    fatti = {}
    for nome, coppia in CASI.items():
        correggi(d, coppia)
        x = R.mostra(d, [])
        fatti[nome] = (x["avvisi"], [z["che_cosa"] for z in x["restano"]], x["messaggio"])
        Path(R.apri(d)["copia"]).unlink()
    ALTO, ALTO_NUOVO, MENO = "Nel PDF «2» è in linea, nel .md è a pedice.", "Nel PDF «2» è in linea, nel testo nuovo è a pedice.", "Nel testo nuovo c'è «\u2212"
    fatti = {k: (" ".join(a), " ".join(s), m) for k, (a, s, m) in fatti.items()}
    esito("una correzione giusta non da' un avviso ne' alla persona ne' alla sessione: l'indice stampato piu' in basso, il trattino che il PDF porta in apice",
          fatti["indice"][:2] == fatti["trattino"][:2] == ("", "") and not any(x in fatti["indice che c'era"][0] + fatti["indice che c'era"][1] for x in (ALTO, ALTO_NUOVO))
          and all("Attenzione" not in fatti[k][2] for k in ("indice", "trattino")), {k: v[:2] for k, v in fatti.items()})
    esito("lo stesso avviso resta dove e' vero: la cifra in linea, il trattino che il PDF non ha, anche in uno solo di due ioni",
          ALTO_NUOVO in fatti["in linea"][0] and ALTO_NUOVO in fatti["in linea"][2] and MENO in fatti["senza trattino"][0] and ALTO in fatti["in linea che c'era"][1],
          {k: v[:2] for k, v in fatti.items()})

    # il giro: la nota e la formula corrette, con cio' che il .md aggiunge che resta
    da_prima = set(aperti(d))
    correggi(d, CASI["trattino"], CASI["indice"], ("shared the", "share the"), ("E = 5 kJ" + A + "$$", "E = 5 kJ" + A + "\\tag{8}" + A + "$$"),
             (RITAGLIO, RITAGLIO.replace("[", "[(8): ")))
    x = R.mostra(d, [])
    y = R.registra(d, CHI, x["impronta"])
    esito("il messaggio di una nota e di una formula non porta il segno della nota ne' il collegamento al ritaglio, e approvate restano tutti e due nel .md, "
          "senza un punto nuovo",
          y["entrato"] and not x["per_te"] and "These authors" in x["messaggio"] and r"\tag{8}" in x["messaggio"]
          and not any(z in x["messaggio"] for z in ("> ", "image from", "](")) and "> $^{*}$ These authors share the work." in paragrafi(d)
          and RITAGLIO.replace("[", "[(8): ") in paragrafi(d) and not set(aperti(d)) - da_prima, (x, y, paragrafi(d), aperti(d)))
    z = R.annulla(d, CHI, None)
    esito("e se la persona ci ripensa il testo torna com'era", z["annullata"] == y["numero"] and "> $^{*}$ These authors shared the work." in paragrafi(d), (z, paragrafi(d)))

    # la rilettura propone due cambi nello stesso paragrafo: il messaggio li numera, e «1:si 2:si» li fa entrare
    import rilettura as L
    blocchi, elementi = paragrafi(d), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]
    k = next(k for k, b in enumerate(blocchi) if b.startswith("The first words"))
    lungo = blocchi[k].replace("The first words", "These first words").replace("close it.", "end it.")
    L.scrivi(d.raw, d.suf, L.leggi(d.raw, d.suf) | {"proposte": [
        {"codice": "t:" + L.chiavi(blocchi, elementi)[k], "testo": blocchi[k], "posto": L.posto(elementi[k]), "nuovo": lungo, "dubbi": [], "pagina": 1,
         "cambi": [{"prima": "The first", "dopo": "These first", "perche": "la pagina lo stampa"}], "stato": "da chiedere", "modello": "m", "quando": "2026-01-01"}]})
    lancia("controllo.py", "prepara", d.pdf)
    parole = T / "parole-5.txt"
    entrate = []
    for detta in ("1:si 2:zero", "1:si 2:si"):
        m = json.loads(lancia("controllo.py", "messaggio", d.pdf)[1])
        parole.write_text(detta, encoding="utf-8")
        r = json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--file", parole, "--chi", CHI)[1])
        entrate.append((re.findall(r"^\*\*\d\.\*\*", m["messaggio"], re.M), r["registrate"], [z["parole"] for z in r["alla_sessione"]], lungo in paragrafi(d)))
    esito("a una correzione con due posti numerati «1:si 2:zero» va alla sessione con le parole, e «1:si 2:si» la fa entrare",
          entrate[0] == (["**1.**", "**2.**"], [], ["1:si 2:zero"], False) and entrate[1][0] == ["**1.**", "**2.**"] and entrate[1][1] and entrate[1][2:] == ([], True), entrate)


def chiedi(d) -> dict:
    return json.loads(lancia("controllo.py", "messaggio", d.pdf)[1])


def rispondi(d, m: dict, detta: str) -> dict:
    (T / "detta.txt").write_text(detta, encoding="utf-8")
    return json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--file", T / "detta.txt", "--chi", CHI)[1])


def nel_testo(d, *pezzi: str) -> list[bool]:
    return [x in d.md.read_text(encoding="utf-8") for x in pezzi]


if PARTE == "sei":
    # una tabella vera, con l'intestazione su due righe, una cella che ne copre due e una cifra scambiata dalla lettura: si confronta cio' che
    # il .md porta, cella per cella, contro la pagina
    X = (72, 220, 380)
    DIECI = [("10", 12, 0), ("\\2263", 8, 5)]
    TABELLA = [(700, {X[0]: "Sample", X[1]: "Uptake"}), (682, {X[1]: "cold", X[2]: "hot"}), (660, dict(zip(X, ("Aa", "0.35", "12.5")))),
               (640, dict(zip(X, ("Bb", "0.42", "7.5 \\261 0.3")))), (620, dict(zip(X, ("Cc", "0.61", DIECI)))), (600, dict(zip(X, ("Dd", "\\226", "< 5")))), (580, {X[0]: "Means of three runs, at rest."})]
    LETTA = ('<table><tr><td rowspan="2">Sample</td><td colspan="2">Uptake</td></tr><tr><td>cold</td><td>hot</td></tr><tr><td>Aa</td><td>0.35</td><td>12.5</td></tr>'
             '<tr><td>Bb</td><td>0.24</td><td>7.5 \u00b1 0.3</td></tr><tr><td>Cc</td><td>0.61</td><td><eq>10^{-3}</eq></td></tr><tr><td>Dd</td><td>\u2013</td><td>&lt; 5</td></tr>'
             '<tr><td colspan="3">Means of three runs, at rest.</td></tr></table>')
    zona = lambda alta, bassa: [.1, (842 - alta - 13) / 842, .97, (842 - bassa + 5) / 842]  # noqa: E731
    d = documento("sei", pdf_di_prova([(770, "A study of gels"), *TABELLA, (540, "The last paragraph must never change.")]), [
        {"type": "doc_title", "content": [{"type": "text", "content": "A study of gels"}], "bbox": zona(770, 770)},
        {"type": "table", "bbox": zona(700, 580), "content": [{"type": "table_body", "bbox": zona(700, 580), "content": LETTA}]},
        {"type": "text", "content": [{"type": "text", "content": "The last paragraph must never change."}], "bbox": zona(540, 540)}])
    voci = [f"p:{i}" for i in aperti(d)]
    esito("la lettura ha una cella sbagliata, e la verifica la trova", len(voci) == 1 and "colonna 2" in registro(d)[voci[0][2:]]["nota"], (voci, registro(d)))
    correggi(d, ("| 0.24 |", "| 0.42 |"))
    x = R.mostra(d, voci)
    y = R.registra(d, CHI, x["impronta"])
    esito("una cella corretta come la pagina la stampa entra senza un avviso ne' alla persona ne' alla sessione, e il punto si chiude senza che nessuno lo tenga",
          x["avvisi"] == x["restano"] == x["per_te"] == [] and "Attenzione" not in x["messaggio"] and y["entrato"] and not aperti(d)
          and not any(r["esito"] for r in registro(d).values()), (x, y, registro(d)))
    COPIATE = {"due cifre scambiate": (("| 0.61 |", "| 0.16 |"), "riga 5, colonna 2: nel PDF c'è «0.61», nel testo nuovo «0.16»."),
               "il punto perso": (("| 0.61 |", "| 061 |"), "riga 5, colonna 2: nel PDF c'è «0.61», nel testo nuovo «061»."),
               "un segno perso": (("7.5 \u00b1 0.3", "7.5 0.3"), "riga 4, colonna 3: nel PDF c'è «\u00b1», nel testo nuovo no."),
               "il meno di un esponente": (("10^{-3}", "10^{3}"), "riga 5, colonna 3: i segni meno nel PDF sono 1, nel testo nuovo 0."),
               "una cifra di un esponente": (("10^{-3}", "10^{-8}"), "riga 5, colonna 3: nel PDF c'è «10\u20133», nel testo nuovo «10-8»."),
               "un minore": (("| < 5 |", "| > 5 |"), "riga 6, colonna 3: nel PDF c'è «<», nel testo nuovo «>»."),
               "un trattino solo": (("| \u2013 |", "|  |"), "riga 6: nel PDF c'è «\u2212», nel testo nuovo no."),
               "l'intestazione": (("Uptake \u2013 cold", "Uptake \u2013 clod"), "riga 2, colonna 2: nel PDF c'è «cold», nel testo nuovo «clod»."),
               "insieme a una parola giusta": (("| 0.35 |", "| 0.53 |"), "riga 3, colonna 2: nel PDF c'è «0.35», nel testo nuovo «0.53».")}
    fatti = {}
    for nome, (coppia, _) in COPIATE.items():
        correggi(d, coppia, *([("must never", "must not ever")] if "insieme" in nome else []))
        fatti[nome] = R.mostra(d, [])
        Path(R.apri(d)["copia"]).unlink()
    esito("una cella giusta resa sbagliata copiando si dice prima del «sì», con la riga, la colonna e i due testi: " + ", ".join(COPIATE),
          all(any(a.startswith("Nella tabella, " + detto) for a in fatti[k]["avvisi"]) and detto in fatti[k]["messaggio"] and len(fatti[k]["avvisi"]) == 1 + ("insieme" in k)
              for k, (_, detto) in COPIATE.items()), {k: x["avvisi"] for k, x in fatti.items()})
    # la persona la tiene lo stesso: si chiude a suo nome, e un'altra cella sbagliata dopo e' un'altra differenza
    correggi(d, COPIATE["due cifre scambiate"][0])
    R.registra(d, CHI, R.mostra(d, [])["impronta"])
    lancia("verifica.py", d.pdf, "--aggiorna")
    tenuta = [r for r in registro(d).values() if r["esito"]]
    correggi(d, ("| 0.35 |", "| 0.53 |"))
    x = R.mostra(d, [])
    esito("la cella che la persona tiene si chiude a suo nome e non torna; un'altra, sbagliata dopo, si dice", not aperti(d) and [r["chi"] for r in tenuta] == [CHI]
          and "riga 5, colonna 2" in tenuta[0]["commento"] and len(x["avvisi"]) == 1 and "riga 3, colonna 2" in x["avvisi"][0], (aperti(d), tenuta, x["avvisi"]))
    Path(R.apri(d)["copia"]).unlink()
    NOTA = "| Means of three runs, at rest. |  |  |"
    fuori = {}
    for nome, sotto in (("com'era", "Means of three runs, at rest."), ("con una parola sbagliata", "Means of tree runs, at rest.")):
        correggi(d, ("| 0.16 |", "| 0.61 |"), (A + NOTA, A + A + sotto))
        fuori[nome] = R.mostra(d, [])["avvisi"]
        Path(R.apri(d)["copia"]).unlink()
    esito("una nota che la lettura aveva messo nella tabella, portata sotto come testo, si confronta ancora con la sua riga della pagina", fuori["com'era"] == []
          and len(fuori["con una parola sbagliata"]) == 1 and "Meansoftreeruns" in fuori["con una parola sbagliata"][0], fuori)

    # la forma della tabella: un valore spostato accanto a un trattino, e una riga tolta sotto una che la persona ha tenuto diversa
    correggi(d, ("| Dd | \u2013 | < 5 |", "| \u2013 | Dd | < 5 |"))
    spostato = R.mostra(d, [])["avvisi"]
    Path(R.apri(d)["copia"]).unlink()
    correggi(d, ("| Bb | 0.42 |", "| Bb | 0.43 |"))
    R.registra(d, CHI, R.mostra(d, [])["impronta"])
    correggi(d, ("| Cc | 0.16 | $10^{-3}$ |" + A, ""))
    tolta = R.mostra(d, [])["avvisi"]
    Path(R.apri(d)["copia"]).unlink()
    esito("un valore spostato nella colonna di un trattino, e una riga tolta, si dicono; la cella che la persona ha gia' tenuto diversa dalla pagina no",
          len(spostato) == 1 and "riga 6, colonna 2: nel PDF «Dd» sta sotto la colonna 1" in spostato[0] and len(tolta) == 1 and "Cc0.6110" in tolta[0], (spostato, tolta))
    # la riga tolta sta sotto una che nella lettura ha una cifra sbagliata, e il confronto la prenderebbe per il resto di quella
    d = documento("sei-c", pdf_di_prova([(770, "A study of gels"), *((700 - 20 * k, {72: a, 220: b}) for k, (a, b) in enumerate((("Name", "Mass"), ("343", "white"), ("7.10", "grey"), ("8.20", "black"))))]), [
        {"type": "doc_title", "content": [{"type": "text", "content": "A study of gels"}], "bbox": zona(770, 770)},
        {"type": "table", "bbox": zona(700, 640), "content": [{"type": "table_body", "bbox": zona(700, 640), "content": "<table>" + "".join(
            f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in (("Name", "Mass"), ("348", "white"), ("7.10", "grey"), ("8.20", "black"))) + "</table>"}]}])
    correggi(d, ("| 7.10 | grey |" + A, ""))
    x = R.mostra(d, [])
    esito("una riga tolta sotto una che gia' non tornava si dice con i suoi caratteri, e l'altra resta alla sessione", len(x["avvisi"]) == 1 and "solo nel PDF «.017egry»" in x["avvisi"][0]
          and len(x["restano"]) == 1 and "«343white»" in x["restano"][0]["che_cosa"], (x["avvisi"], x["restano"]))

    # una tabella che sulla pagina e' un'immagine: nel testo del PDF non c'e', e una cella cambiata nessun programma la sa confrontare
    d = documento("sei-b", pdf_di_prova([(770, "A study of gels"), (540, "The last paragraph must never change.")]), [
        {"type": "doc_title", "content": [{"type": "text", "content": "A study of gels"}], "bbox": zona(770, 770)},
        {"type": "table", "bbox": zona(700, 580), "content": [{"type": "table_body", "bbox": zona(700, 580), "content": LETTA}]},
        {"type": "text", "content": [{"type": "text", "content": "The last paragraph must never change."}], "bbox": zona(540, 540)}])
    prima = set(aperti(d))
    with open(d.f("registro"), encoding="utf-8-sig", newline="") as h:
        campi, righe = (lettore := csv.DictReader(h, delimiter=";")).fieldnames, list(lettore)
    righe[0].update(prima="| 0.24 |", dopo="| 0.42 |", esito="correggi", chi=CHI, quando="2026-01-01")
    d.f("registro").write_bytes(R.in_csv(campi, righe))
    lancia("verifica.py", d.pdf, "--aggiorna")
    dal_registro = nel_testo(d, "| 0.42 |") == [True] and len(aperti(d)) <= 1 and not any("non arriva" in r["nota"] for r in registro(d).values())
    correggi(d, ("| 0.61 |", "| 0.16 |"))
    x = R.mostra(d, [])
    esito("di una cella che nessun programma sa confrontare con la pagina la persona lo legge prima del «sì»; di una che il registro ha gia' corretto no", len(prima) == 1 and dal_registro
          and [a for a in x["avvisi"] if "riga 5, colonna 2" in a and "non lo so confrontare" in a] and not any("colonna 1" in a or "riga 4" in a for a in x["avvisi"]),
          (prima, dal_registro, x["avvisi"], [(r["nota"], r["stato"]) for r in registro(d).values()]))

if PARTE == "sette":
    # «torna al testo di prima» disfa l'ultima cosa che la persona ha approvato, non l'ultima riscrittura
    d = documento("sette", pdf_di_prova([(770, "A study of gels"), (730, "The liquid fraction fl grows with time."), (700, "The rate depends on the water content, on the salt content, and on time."),
                                         (640, "The last paragraph must never change.")]),
                  [{"type": tipo, "content": [{"type": "text", "content": t}], "bbox": [.1, (842 - y - 13) / 842, .97, (842 - y + 5) / 842]} for y, tipo, t in (
                      (770, "doc_title", "A study of gels"), (730, "text", "The liquid fraction f1 grows with time."), (700, "text", "The rate depends on the water content on the salt content and on time."),
                      (640, "text", "The last paragraph must never change."))])
    INDICE, PRIMA_V, SECONDA_V = "fraction fl grows", "water content, on", "salt content, and"
    correggi(d, ("fraction f1 grows", "fraction fl grows"))
    n = R.registra(d, CHI, R.mostra(d, [])["impronta"])["numero"]
    lancia("controllo.py", "prepara", d.pdf)
    m = chiedi(d)
    r = rispondi(d, m, "1: sì 2: no, lì la virgola non ci va")
    vecchio, adesso = r["alla_sessione"][0]["codice"], aperti(d)
    esito("in un gruppo la voce approvata entra, e all'altra cambiano le parole vicine e il codice", len(m["voci"]) == 2 and r["registrate"] and nel_testo(d, INDICE).pop()
          and sorted(nel_testo(d, PRIMA_V, SECONDA_V)) == [False, True] and len(adesso) == 1 and vecchio not in (f"p:{adesso[0]}",), (m["voci"], r, adesso))
    x, nessuna = R.mostra(d, [vecchio]), R.mostra(d, ["p:zzzz", "c:zzzz"])
    esito("il codice di prima si ritrova in quello di adesso, con la sua differenza; un codice che non c'e' non chiude niente, e si dice", x["voci"] == [f"p:{adesso[0]}"]
          and len(x["avvisi"]) == 1 and "«,»" in x["avvisi"][0] and nessuna["messaggio"] is None and "p:zzzz, c:zzzz" in nessuna["per_te"][0]
          and R.mostra(d, [vecchio, "p:zzzz"])["impronta"] == x["impronta"], (x, nessuna))
    z = R.annulla(d, CHI, None)
    esito("dopo un testo riscritto e un «sì» a una correzione proposta si disfa il «sì»: la virgola esce, il testo riscritto resta, la voce torna aperta, e lo si dice con "
          "il prima e il dopo", nel_testo(d, INDICE, PRIMA_V, SECONDA_V) == [True, False, False] and z["annullata"] == r["registrate"] and z["riaperte"]
          and all(x in z["messaggio"] for x in ("la tua risposta, del", "Prima:", "Dopo:", "Torna aperta una voce", "«,»")) and len(aperti(d)) == 2 and not z["avvisi"], (z, aperti(d)))
    com_era, di_nuovo = foto(d), R.annulla(d, CHI, None)
    esito("lo stesso comando rilanciato si riconosce: ripete la risposta, dice come si va ancora piu' indietro, e non tocca niente",
          {k: di_nuovo[k] for k in z} == z and z["impronta"] in di_nuovo["gia_annullata"] and foto(d) == com_era, di_nuovo)
    z = R.annulla(d, CHI, None, z["impronta"])
    esito("poi, con quell'impronta, si disfa il testo riscritto, che era la cosa prima, e il suo punto torna aperto", z["annullata"] == n and "la correzione del testo" in z["messaggio"]
          and nel_testo(d, INDICE) == [False] and len(aperti(d)) == 3 and len(z["riaperte"]) == 1, (z, aperti(d)))
    com_era, z = foto(d), R.annulla(d, CHI, None, z["impronta"])
    esito("quando non resta niente di approvato non si tocca niente, e lo si dice", z["annullata"] is None and "non ha ancora approvato niente" in z["perche"] and foto(d) == com_era, z)

    # una descrizione non approva niente
    correggi(d, ("must never change", "should never change"))
    n = R.registra(d, CHI, R.mostra(d, [])["impronta"])["numero"]
    m = chiedi(d)
    rispondi(d, m, "qui c'è qualcosa che non va, ma non so dire che cosa")
    lancia("controllo.py", "rispondi", d.pdf, "--codice", m["voci"][0], "--esito", "descritto", "--testo", "qualcosa non va")
    z = R.annulla(d, CHI, None)
    esito("dopo una correzione approvata e una descrizione si disfa la correzione, e la descrizione resta", z["annullata"] == n and nel_testo(d, "must never change") == [True]
          and "qualcosa non va" in registro(d)[m["voci"][0][2:]]["commento"], (z, registro(d)[m["voci"][0][2:]]))

    # un punto che la persona aveva descritto, poi tenuto com'e', poi ripensato, poi tenuto di nuovo
    lancia("controllo.py", "prepara", d.pdf)
    voce = next(f"p:{i}" for i in aperti(d) if "f1" in registro(d)[i]["md"])
    lancia("controllo.py", "rispondi", d.pdf, "--codice", voce, "--esito", "descritto", "--testo", "qualcosa non va")
    lancia("controllo.py", "leggi", d.pdf, "--chi", CHI)
    giro = []
    for che in ("tiene", "ripensa", "tiene"):
        z = R.annulla(d, CHI, None) if che == "ripensa" else R.registra(d, CHI, R.mostra(d, [voce])["impronta"])
        riga = registro(d)[voce[2:]]
        giro.append((riga["stato"], riga["esito"], f"riscrittura {len(giro) + (che == 'tiene' and len(giro) < 2)}" in riga["commento"], "qualcosa non va" in riga["commento"], z.get("riaperte")))
    esito("un punto con un commento di prima, tenuto com'e', si chiude con la prova di quel «sì» davanti; ripensato torna aperto, e tenuto di nuovo si richiude",
          [g[:2] for g in giro] == [("visto", "ok"), ("aperto", ""), ("visto", "ok")] and all(g[3] for g in giro) and giro[1][4] == [voce]
          and "testo approvato dalla persona" == registro(d)[voce[2:]]["commento"][:29], (giro, registro(d)[voce[2:]]))

    # un «sì» che sta ancora solo nel file del controllo, e una voce del campione lasciata com'e'
    from verifica import Verifica
    d = documento("sette-b", pdf_di_prova(RIGHE_PDF[:1] + RIGHE_PDF[-1:]), [
        {"type": tipo, "content": [{"type": "text", "content": t}], "bbox": [.1, (842 - y - 13) / 842, .97, (842 - y + 5) / 842]} for tipo, (y, t) in zip(("doc_title", "text"), RIGHE_PDF[:1] + RIGHE_PDF[-1:])])
    (d.raw / "campione-ritagli").mkdir()
    with open(d.f("campione"), "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=Verifica.CAMPI_CAMPIONE, delimiter=";", restval="")
        w.writeheader()
        w.writerows([{"id": f"c{k}", "tipo": "frase", "pagina": "1", "riga": str(q), "nel_md": t, "giro": "1"} for k, q, t in ((1, 5, RIGHE_PDF[-1][1]), (2, 3, RIGHE_PDF[0][1]))])

    def esiti() -> list[tuple[str, str]]:
        with open(d.f("campione"), encoding="utf-8-sig", newline="") as h:
            return [(r["esito"], r["chi"]) for r in csv.DictReader(h, delimiter=";")]
    lancia("controllo.py", "prepara", d.pdf)
    R.registra(d, CHI, R.mostra(d, ["c:c1"])["impronta"])
    tenuta, stato = esiti(), json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))["campione"]
    m = chiedi(d)
    r = rispondi(d, m, "sì")
    solo_nel_file, z = esiti(), R.annulla(d, CHI, None)
    dopo_z, z1 = esiti(), R.annulla(d, CHI, None, z["impronta"])
    esito("una risposta che sta solo nel file del controllo si ritira, la voce si richiede e il messaggio la nomina; niente altro si riapre",
          m["voci"] == r["registrate"] == z["annullata"] == z["riaperte"] == ["c:c2"] and "Torna aperta una voce" in z["messaggio"] and "«A study of gels»" in z["messaggio"]
          and solo_nel_file == [("ok", CHI), ("", "")] == dopo_z and R.annulla(d, CHI, None, z1["impronta"])["annullata"] is None and "c:c2" in R.voci_aperte(d), (m["voci"], r, z, dopo_z))
    esito("una voce del campione il cui testo resta com'e' e' giusta, e non un errore corretto; ripensata, torna senza risposta", tenuta == [("ok", CHI), ("", "")]
          and stato["errori"] == 0 and stato["corretti_dalla_persona"] == 0 and z1["riaperte"] == ["c:c1"] and esiti() == [("", "")] * 2, (tenuta, stato, z1, esiti()))
    # e un «sì» a un punto che non aveva una correzione proposta
    righe = [(770, "A study of gels"), (730, "The three gels hold 12;13 and 14 grams of water."), (640, "The last paragraph must never change.")]
    e = documento("sette-c", pdf_di_prova(righe), [{"type": "text" if k else "doc_title", "content": [{"type": "text", "content": t.replace("12;13", "12,13")}],
                                                    "bbox": [.1, (842 - y - 13) / 842, .97, (842 - y + 5) / 842]} for k, (y, t) in enumerate(righe)])
    lancia("controllo.py", "prepara", e.pdf)
    m, prima = chiedi(e), aperti(e)
    r, nel_registro, z = rispondi(e, m, "sì"), {x["esito"] for x in registro(e).values()}, R.annulla(e, CHI, None)
    esito("e cosi' il «sì» a un punto, che per il registro aspettava ancora: il messaggio dice quale torna", "Correzione proposta" not in m["messaggio"] and nel_registro == {""}
          and r["registrate"] == m["voci"] == z["annullata"] == z["riaperte"] and "Torna aperta una voce" in z["messaggio"] and "«;»" in z["messaggio"] and aperti(e) == prima, (m, r, z))
    lancia("controllo.py", "rispondi", e.pdf, "--codice", m["voci"][0], "--esito", "corretto")
    z = R.annulla(e, CHI, None)
    esito("e una voce che la sessione ha registrato per la persona", z["annullata"] == m["voci"] and aperti(e) == prima, z)
    # due caratteri confermati, uno solo qui e uno anche in un altro capitolo
    from verifica import CAMPI_SIMBOLI
    d.simboli.write_bytes(R.in_csv(list(CAMPI_SIMBOLI), [{"font": "F", "codice": f"U+000{k}", "vale": "\u03b4", "conferma": "\u03b4", "chi": CHI, "confermata_in": json.dumps(dove)}
                                                         for k, dove in ((1, ["-"]), (2, ["-", "cap"]))]))
    prima = set(R.che_aspettano(d)[0])
    R.riapri(d, {"voci": ["s:F U+0001", "s:F U+0002"], "chi": CHI, "quando": "2026-01-02T03:04:05"})
    with open(d.simboli, encoding="utf-8-sig", newline="") as h:
        simboli = [(r["conferma"], r["chi"], r["confermata_in"]) for r in csv.DictReader(h, delimiter=";")]
    esito("la conferma di un carattere si ritira dove la persona ci ha ripensato, e quella data in un altro capitolo resta",
          simboli == [("", "", "[]"), ("\u03b4", CHI, '["cap"]')] and set(R.che_aspettano(d)[0]) - prima == {"s:F U+0001", "s:F U+0002"}, (prima, simboli))

if PARTE == "otto":
    # il .md che la persona ha cambiato prima che il controllo cominci, e quello che un altro programma tiene aperto
    d = documento("otto")
    lancia("controllo.py", "prepara", d.pdf)
    d.md.write_text(d.md.read_text(encoding="utf-8").replace("The last paragraph", "A line of my own." + A + A + "The last paragraph"), encoding="utf-8", newline=A)
    m = chiedi(d)
    a_mano = R.valide(d.raw, d.suf)
    x = R.mostra(d, m["voci"][:1])
    rc, out = lancia("verifica.py", d.pdf, "--aggiorna")
    esito("un paragrafo che la persona aggiunge al .md prima del primo messaggio vale, si segna come fatto a mano, e il controllo va avanti", m["voci"] and x["messaggio"] and rc == 0
          and [r["chi"] for r in a_mano] == [R.A_MANO] and a_mano[0]["cambi"][0]["dopo"] == ["A line of my own."] and nel_testo(d, "A line of my own.") == [True], (m, a_mano, x, out[-300:]))
    senza_copia = documento("otto-b")
    lancia("controllo.py", "prepara", senza_copia.pdf)
    R.testo_noto(senza_copia.raw, "").unlink()
    senza_copia.md.write_text(senza_copia.md.read_text(encoding="utf-8") + A + "One more." + A, encoding="utf-8", newline=A)
    m = chiedi(senza_copia)
    esito("se della copia di prima non c'e' traccia, e i paragrafi sono di piu', ci si ferma prima di cominciare, e si dice perche'",
          "cambiato a mano prima che il controllo cominciasse" in m.get("errore", "") and not R.e_la_fonte(senza_copia.raw, ""), m)

    correggi(d, ("fraction f1 grows", "fraction fl grows"), ("The last paragraph has", "The last paragraph" + A + A + "has"))
    impronta, prima = R.mostra(d, [])["impronta"], foto(d)
    sostituisci = R.persona.sostituisci_file
    tenuto = []
    for quale in (d.md, d.raw / "mappa.json", R.file_riscritture(d.raw, "")):
        R.persona.sostituisci_file = si_rifiuta(quale)
        y = R.registra(d, CHI, impronta)
        tenuto.append((y["entrato"], quale.name in y.get("perche", ""), foto(d) == prima))
    R.persona.sostituisci_file = sostituisci
    if os.name == "nt":
        # aperto davvero, da un altro processo
        with open(d.md, "rb"):
            y = json.loads(lancia("riscrivi.py", "registra", d.pdf, "--chi", CHI, "--impronta", impronta)[1])
            tenuto.append((y["entrato"], "testo.md" in y.get("perche", ""), foto(d) == prima))
    esito("se un altro programma tiene un file il «sì» non entra, il documento resta com'era, e si dice quale file", set(tenuto) == {(False, True, True)}, tenuto)
    y = R.registra(d, CHI, impronta)
    z = R.registra(d, CHI, impronta)
    esito("liberato il file lo stesso comando entra, una volta sola; rilanciato ancora dice che era gia' entrato", y["entrato"] and z["entrato"] and "gia'" in z["gia_entrato"]
          and z["numero"] == y["numero"] and len(R.valide(d.raw, d.suf)) == 2 and nel_testo(d, "fraction fl grows", "The last paragraph" + A + A + "has") == [True, True]
          and len(paragrafi(d)) == len(json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]), (y, z))
    prima = foto(d)
    R.persona.sostituisci_file = si_rifiuta(d.md)
    z = R.annulla(d, CHI, None)
    R.persona.sostituisci_file = sostituisci
    fermo = foto(d) == prima
    if os.name == "nt":
        with open(d.md, "rb"):
            fermo = fermo and "testo.md" in json.loads(lancia("riscrivi.py", "annulla", d.pdf, "--chi", CHI)[1])["perche"] and foto(d) == prima
    esito("un annullamento con il .md tenuto non tocca niente, e rilanciato disfa", z["annullata"] is None and "testo.md" in z["perche"] and fermo
          and R.annulla(d, CHI, None)["annullata"] == y["numero"] and nel_testo(d, "fraction fl grows") == [False], z)

    # due cose approvate, e un ripensamento sulla seconda mentre un altro programma tiene il registro, o che si ferma a meta'
    correggi(d, ("fraction f1 grows", "fraction fl grows"))
    n_testo = R.registra(d, CHI, R.mostra(d, [])["impronta"])["numero"]
    voce = next(i for i, r in registro(d).items() if r["stato"] == "aperto" and "," in r["nota"])
    n_voce = R.registra(d, CHI, R.mostra(d, [f"p:{voce}"])["impronta"])["numero"]
    prima, tenuti = foto(d), []
    for quale in (d.f("registro"), d.raw / "mappa.json", R.testo_noto(d.raw, "")) if os.name == "nt" else ():
        with open(quale, "rb"):
            z = json.loads(lancia("riscrivi.py", "annulla", d.pdf, "--chi", CHI)[1])
        tenuti.append((z["annullata"], quale.name in z["perche"], foto(d) == prima))
    esito("un annullamento con il registro, o un altro dei suoi file, tenuto da un altro programma non tocca niente, e dice quale", set(tenuti) <= {(None, True, True)}, tenuti)
    porta, R.porta_le_risposte = R.porta_le_risposte, lambda *_: [R.NON_PASSATE + "il file non si legge"]
    z = R.annulla(d, CHI, None)
    R.porta_le_risposte = porta
    esito("e nemmeno se le risposte che stanno nel file del controllo non passano nel registro: ne disferebbe una di prima", z["annullata"] is None and "non si legge" in z["perche"]
          and foto(d) == prima, z)
    rifai, fermate = R.rifai_verifica_e_controllo, []
    for guasto in (lambda _: ["la verifica non si e' rifatta: il disco e' pieno"], lambda _: (_ for _ in ()).throw(KeyboardInterrupt)):
        R.rifai_verifica_e_controllo = guasto
        try:
            fermate.append(R.annulla(d, CHI, None))
        except KeyboardInterrupt:
            fermate.append({"annullata": None, "perche": "interrotto, e rilanciato"})
    R.rifai_verifica_e_controllo = rifai
    z = R.annulla(d, CHI, None)
    esito("uno che si ferma dopo aver cominciato non manda messaggi e chiede di rilanciarlo; rilanciato, quante volte serve, finisce quello e non ne fa un altro",
          [(f["annullata"], "rilanciato" in f["perche"], "messaggio" in f) for f in fermate] == [(None, True, False)] * 2 and z["annullata"] == n_voce and z["riaperte"] == [f"p:{voce}"]
          and "Torna aperta una voce" in z["messaggio"] and voce in aperti(d) and nel_testo(d, "fraction fl grows") == [True]
          and [r["n"] for r in R.valide(d.raw, d.suf) if r["chi"] == CHI][-1] == n_testo and "da_finire" not in R.leggi_file(d.raw, d.suf)["annullamenti"][-1], (fermate, z, aperti(d)))
    # un ritorno indietro lasciato a meta', e poi un'altra cosa approvata: si disfa quella
    R.rifai_verifica_e_controllo = lambda _: ["ferma"]
    R.annulla(d, CHI, None, z["impronta"])
    R.rifai_verifica_e_controllo = rifai
    time.sleep(1)   # le ore sono al secondo, e fra un ritorno indietro e un altro «sì» la persona legge
    n_dopo = R.registra(d, CHI, R.mostra(d, [f"p:{voce}"])["impronta"])["numero"]
    z = R.annulla(d, CHI, None)
    esito("se dopo un ritorno indietro lasciato a meta' la persona approva altro, si disfa quello", z["annullata"] == n_dopo and z["riaperte"] == [f"p:{voce}"], z)

    # una differenza tenuta in un paragrafo non copre la stessa persa in un altro
    tenuta = next(i for i, r in registro(d).items() if r["stato"] == "aperto" and "," in r["nota"])
    R.registra(d, CHI, R.mostra(d, [f"p:{tenuta}"])["impronta"])
    correggi(d, ("content the salt", "content, the salt"), ("with time, and", "with time and"))
    x = R.mostra(d, [])
    y = R.registra(d, CHI, x["impronta"])
    chiuse = [r for r in registro(d).values() if r["esito"] == "ok" and "with time and" in r["md"]]
    esito("una virgola tenuta in un paragrafo non copre quella persa in un altro: la persona lo legge, con le parole della pagina, e la chiude lei",
          len(x["avvisi"]) == 1 and "«,»" in x["avvisi"][0] and "with time, and" in x["avvisi"][0] and [r["chi"] for r in chiuse] == [CHI]
          and "era il punto" not in chiuse[0]["commento"], (x["avvisi"], chiuse))
    # la persona cambia il .md da se', e poi ci ripensa su cio' che aveva approvato in chat
    d.md.write_text(d.md.read_text(encoding="utf-8").replace("A study", "Our study"), encoding="utf-8", newline=A)
    z = R.annulla(d, CHI, None)
    esito("dopo una modifica a mano si disfa l'ultima cosa approvata, e la modifica resta", z["annullata"] == y["numero"] and nel_testo(d, "Our study", "content, the salt", "with time, and")
          == [True, False, True] and [r["chi"] for r in R.valide(d.raw, d.suf)][-1] == R.A_MANO, (z, paragrafi(d)))
    correggi(d, ("must never change", "must not change"))
    impronta = R.mostra(d, [])["impronta"]
    d.md.write_text(d.md.read_text(encoding="utf-8").replace("Our study", "Their study"), encoding="utf-8", newline=A)
    y = [R.registra(d, CHI, impronta) for _ in range(2)]
    esito("se la cambia altrove dopo il messaggio, il «sì» vale lo stesso, e rilanciato si riconosce", y[0]["entrato"] and "gia_entrato" not in y[0] and "gia'" in y[1].get("gia_entrato", "")
          and nel_testo(d, "Their study", "must not change") == [True, True], y)

    # un programma che tiene il registro e lo lascia leggere: il testo entra, e la voce si chiude quando il comando si rilancia. L'altra dello stesso paragrafo resta,
    # con un codice nuovo perche' le parole vicine sono cambiate
    righe = [(770, "A study of gels"), (700, "The rate depends on the water content, on the salt content, and on time."), (640, "The last paragraph must never change.")]
    d, d_mano = (documento(nome, pdf_di_prova(righe), [{"type": "text" if k else "doc_title", "content": [{"type": "text", "content": t.replace(",", "")}],
                                                        "bbox": [.1, (842 - y - 13) / 842, .97, (842 - y + 5) / 842]} for k, (y, t) in enumerate(righe)]) for nome in ("otto-registro", "otto-a-mano"))
    lancia("controllo.py", "prepara", d.pdf)
    prima = aperti(d)
    correggi(d, ("water content on", "water content, on"))
    impronta = R.mostra(d, [])["impronta"]
    with open(d.f("registro"), "rb") if os.name == "nt" else contextlib.nullcontext():
        y = [json.loads(lancia("riscrivi.py", "registra", d.pdf, "--chi", CHI, "--impronta", impronta)[1])]
    y += [R.registra(d, CHI, impronta) for _ in range(2)]   # la seconda volta non c'e' piu' niente da chiudere, e non dice chiusa quella che resta
    chiuse, dopo = [v[2:] for x in y for v in x["voci_chiuse"]], aperti(d)
    esito("con il registro che non si lascia scrivere il testo entra e la voce resta; rilanciato la chiude e dice quale, e non quella che ha solo cambiato codice, nemmeno se si rilancia ancora",
          [x["entrato"] for x in y] == [True] * 3 and len(prima) == 2 and len(chiuse) == len(dopo) == 1 and chiuse[0] in prima and dopo[0] not in prima
          and (os.name != "nt" or y[1]["voci_chiuse"]) and (y[2]["voci_che_restano"], y[2]["avvisi"]) == (1, []) and nel_testo(d, "water content, on") == [True], (prima, y, dopo))
    # se intanto la persona ha messo a mano la virgola che restava, il rilancio la dice chiusa, con il codice che il controllo le da' adesso
    lancia("controllo.py", "prepara", d_mano.pdf)
    correggi(d_mano, ("water content on", "water content, on"))
    impronta = R.mostra(d_mano, [])["impronta"]
    R.registra(d_mano, CHI, impronta)
    resta = aperti(d_mano)
    d_mano.md.write_text(d_mano.md.read_text(encoding="utf-8").replace("salt content and", "salt content, and"), encoding="utf-8", newline=A)
    y = R.registra(d_mano, CHI, impronta)
    esito("una voce che restava, e che la persona chiude a mano prima del rilancio, si dice chiusa con il suo codice di adesso",
          len(resta) == 1 and (y["voci_chiuse"], y["voci_che_restano"]) == ([f"p:{resta[0]}"], 0) and aperti(d_mano) == [], (resta, y, aperti(d_mano)))

    # verificato, e poi una verifica lanciata a mano che ci trova un punto: quello che resta, chiuso nel registro e poi tolto di li', e' come uno che nessuno aveva visto
    import rilettura as L
    reg = R.persona.Registro(d.f("registro"))
    reg.riga(dopo[0]).update(esito="ok", chi=CHI, quando="2026-01-02")
    reg.scrivi()
    mappa = json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))
    L.scrivi(d.raw, d.suf, L.leggi(d.raw, d.suf) | {"letti": {c: {"chi": "assistente", "quando": "2026-01-02", "esito": "giusto", "modello": "a,b", "letture": 2}
                                                              for c in L.chiavi(paragrafi(d), mappa["elementi"]).values()}})

    def dice(*come: str) -> tuple[str, bool]:
        """La riga dello stato dopo una verifica, e se index.md porta la stessa."""
        rc, out = lancia("verifica.py", d.pdf, *come)
        riga = json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))["riga"]
        return riga if rc == 0 else out[-400:], f": {riga}{A}" in (d.dir / "index.md").read_text(encoding="utf-8")
    chiusa = dice()
    campi, righe = controllo.leggi_csv(d.f("registro"))
    d.f("registro").write_bytes(R.in_csv(campi, [x for x in righe if x["id"] != dopo[0]]))
    (d.raw / "confronto-registro.json").unlink()
    a_mano, riaperta = dice(), dice("--riapri")
    esito("una verifica lanciata a mano su un documento verificato non lo rimette in corso, ne' nello stato ne' in index.md: dice accanto che cosa ha trovato; con --riapri torna in corso",
          chiusa[0].startswith("verificato il ") and chiusa[1] and a_mano == (chiusa[0] + "; una verifica successiva ha trovato 1 punti", True) and riaperta[0].startswith("in corso (")
          and riaperta[1], (chiusa, a_mano, riaperta))

if PARTE == "nove":
    # le correzioni della rilettura: la copia della sessione che il loro messaggio trova, e il ripensamento
    import rilettura as L
    d = documento("nove")
    blocchi, elementi = paragrafi(d), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]
    chiavi = L.chiavi(blocchi, elementi)
    k = next(k for k, b in enumerate(blocchi) if b.startswith("The liquid"))
    codice, nuovo = "t:" + chiavi[k], blocchi[k].replace("f1 grows", "$f_{l}$ grows")
    L.scrivi(d.raw, d.suf, L.leggi(d.raw, d.suf) | {
        "letti": {c: {"chi": "assistente", "quando": "2026-01-01", "esito": "giusto", "modello": "m", "letture": 2} for j, c in chiavi.items() if j != k},
        "proposte": [{"codice": codice, "testo": blocchi[k], "posto": L.posto(elementi[k]), "nuovo": nuovo, "dubbi": [], "pagina": 1, "stato": "da chiedere", "modello": "m",
                      "quando": "2026-01-01", "cambi": [{"prima": "f1", "dopo": "$f_{l}$", "perche": "la pagina stampa l in pedice"}]}]})
    lancia("verifica.py", d.pdf, "--aggiorna")
    lancia("controllo.py", "prepara", d.pdf)

    def conto() -> tuple:
        q = L.leggi(d.raw, d.suf)
        return [p["stato"] for p in q["proposte"]], len(L.da_leggere(paragrafi(d), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"], q)), L.conti(d.raw, d.suf, d.md)["corretti"]
    correggi(d, ("The last paragraph", "The very last paragraph"))
    libera = R.mostra(d, [])
    m = chiedi(d)
    da_parte = Path(m.get("copia_di_prima", "manca"))
    esito("il messaggio di una correzione della rilettura mette da parte la copia che porta una correzione mostrata e non ancora approvata, e lo dice",
          m["voci"][0] == codice and da_parte.is_file() and "The very last" in da_parte.read_text(encoding="utf-8") and "resta accanto" in m["perche"], m)
    y = R.registra(d, CHI, libera["impronta"])
    esito("e il «sì» della persona al messaggio di prima la ritrova", y["entrato"] and nel_testo(d, "The very last paragraph", "$f_{l}$") == [True, False] and not da_parte.exists(), y)
    altra = chiedi(d)
    esito("una copia che porta solo cio' che il programma vi ha scritto non si tiene", chiedi(d)["impronta"] == altra["impronta"] and "copia_di_prima" not in altra
          and not list(d.raw.glob("in-correzione-*")), sorted(x.name for x in d.raw.glob("in-correzione*")))
    if os.name == "nt":
        with open(d.md, "rb"):
            tenuta = rispondi(d, altra, "sì")
        esito("con il .md tenuto aperto il «sì» a una correzione della rilettura non entra, e si puo' ridare con lo stesso comando", not tenuta["registrate"]
              and "testo.md" in tenuta["avvisi"][0] and nel_testo(d, "$f_{l}$") == [False], tenuta)
    r = rispondi(d, altra, "sì")
    entrata, si, z = nel_testo(d, "$f_{l}$"), conto(), R.annulla(d, CHI, None)
    esito("una correzione della rilettura approvata e poi ripensata torna da chiedere, il paragrafo non e' letto, e non conta fra le corrette", r["registrate"] and entrata == [True]
          and si == (["approvata"], 0, 1) and conto() == (["da chiedere"], 0, 0) and nel_testo(d, "$f_{l}$") == [False] and codice in z["riaperte"], (r, si, conto(), z))
    # una correzione mostrata, poi il «sì» a quella della rilettura, e solo allora il «sì» alla prima: altrove, e nello stesso paragrafo
    tornate = {}
    for dove, prima, dopo in (("altrove", "A study", "A short study"), ("nello stesso paragrafo", "with time", "with the time")):
        correggi(d, (prima, dopo))
        libera, m = R.mostra(d, []), chiedi(d)
        assert rispondi(d, m, "sì")["registrate"]
        tornate[dove] = (R.registra(d, CHI, libera["impronta"]), nel_testo(d, dopo, "$f_{l}$"), sorted(x.name for x in d.raw.glob("in-correzione-*.md")))
        if dove == "altrove":
            tornate["rilanciato"] = R.registra(d, CHI, libera["impronta"])
            R.annulla(d, CHI, None, R.annulla(d, CHI, None)["impronta"])
    y, testi, da_parte = tornate["altrove"]
    esito("il «sì» a una correzione vale anche se intanto un'altra e' entrata altrove, una volta sola", y["entrato"] and testi == [True, True] and not da_parte
          and "gia'" in tornate["rilanciato"]["gia_entrato"], tornate)
    y, testi, da_parte = tornate["nello stesso paragrafo"]
    esito("se e' cambiato il paragrafo che toccava non entra, e si dice dove sta", not y["entrato"] and testi == [False, True] and len(da_parte) == 1 and da_parte[0] in y["perche"]
          and Path(y["copia"]).read_text(encoding="utf-8") == d.md.read_text(encoding="utf-8"), tornate)
    Path(y["copia_di_prima"]).unlink()
    Path(y["copia_di_prima"]).with_suffix(".json").unlink()
    R.annulla(d, CHI, None)
    # una correzione della rilettura saltata, e poi le parole della persona a un'altra voce
    saltata = rispondi(d, chiedi(d), "salta")["saltate"]
    m = chiedi(d)
    r = rispondi(d, m, "no, lì ci va altro")
    esito("la copia che la sessione riceve per una voce non porta la correzione della rilettura che la persona ha saltato", saltata == [codice] and codice not in m["voci"]
          and r["alla_sessione"] and "$f_{l}$" not in Path(r["copia"]).read_text(encoding="utf-8"), (saltata, m["voci"], r))
    correggi(d, ("The very last paragraph", "The last paragraph"))
    esito("mentre una corretta dalla sessione resta", "gia_corretta" in R.apri(d), R.apri(d))
    [f.unlink() for f in R.copia_di(d)]
    (d.raw / "saltate.json").unlink()

    m = chiedi(d)
    copia = Path(rispondi(d, m, "no, era giusto prima")["copia"])
    copia.write_text(d.md.read_text(encoding="utf-8"), encoding="utf-8", newline=A)
    R.registra(d, CHI, R.mostra(d, m["voci"])["impronta"])
    lasciata, z = conto(), R.annulla(d, CHI, None)
    esito("e cosi' una che la persona aveva lasciato cadere", lasciata == (["lasciata"], 0, 0) and conto() == (["da chiedere"], 0, 0) and z["riaperte"][-1:] == [codice]
          and "da rileggere" not in json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))["riga"], (lasciata, conto(), z))



def zona_di(alta, bassa=None, da=60, a=577) -> list[float]:
    """Il riquadro, in frazioni della pagina, delle righe da alta a bassa, in punti."""
    return [da / 595, (842 - alta - 13) / 842, a / 595, (842 - (alta if bassa is None else bassa) + 5) / 842]


def letto(testo: str, dove: list[float], tipo: str = "text") -> dict:
    return {"type": tipo, "content": [{"type": "text", "content": testo}], "bbox": dove}


def provata(d, voci: list[str], *coppie) -> dict:
    """Che cosa risponde mostra con la copia corretta cosi'; e la copia se ne va."""
    correggi(d, *coppie)
    x = R.mostra(d, voci)
    Path(R.apri(d)["copia"]).unlink()
    return x


if PARTE == "dieci":
    # la testata, un indirizzo di quattro righe e il numero di un elenco, che la lettura non ha messo in nessuna zona
    INDIRIZZO_, TESTATA = "A. Neri, B. Rossi Department of Gels University of Beads Rome 00100, Italy", "Journal of Tests 12"
    d = documento("dieci", pdf_di_prova([(800, TESTATA), (770, "A study of gels"), (740, "A. Neri, B. Rossi"), (728, "Department of Gels"), (716, "University of Beads"), (704, "Rome 00100, Italy"),
                                         (660, "The liquid fraction grows with time."), (630, {72: "3.", 90: "The rate depends on the water content."}), (600, "The last paragraph must never change.")]),
                  [letto("A study of gels", zona_di(770), "doc_title"), letto("The liquid fraction grows with time.", zona_di(660)),
                   letto("The rate depends on the water content.", zona_di(630, da=88)), letto("The last paragraph must never change.", zona_di(600))])
    lancia("controllo.py", "prepara", d.pdf)
    m, com_era, elementi = chiedi(d), d.md.read_bytes(), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]
    voci = [x["codice"] for x in m["da_scrivere"]]
    copia = Path(m["copia"])
    SCRITTO = (("# A study of gels", "# A study of gels" + A + A + "> " + INDIRIZZO_), ("The rate depends", "3. The rate depends"))
    t = copia.read_text(encoding="utf-8")
    for prima, dopo in SCRITTO:
        t = t.replace(prima, dopo)
    copia.write_text(t, encoding="utf-8", newline=A)
    # il comando com'e' stampato, che la sessione lancia
    r = subprocess.run(shlex.split(m["mostra"].replace("\\", "/")), capture_output=True)
    x = json.loads(r.stdout.decode("utf-8"))
    FUORI = f"Ritaglio 1. A pagina 1 resta fuori dal .md il testo «{TESTATA}»."
    esito("i testi che mancano in una pagina vanno insieme alla sessione, ognuno con il suo ritaglio, e il comando stampato mostra alla persona la copia dove li ha scritti",
          len(voci) == 6 == len(m["ritagli"]) == len(x["ritagli"]) and all(Path(f).is_file() for f in x["ritagli"]) and "messaggio" not in m and x["voci"] == voci
          and x["messaggio"].count("Dopo:") == 2, (m, x, r.stderr[-300:]))
    esito("quattro righe di fila e il numero di un elenco, scritti al loro posto, si confrontano con la pagina e non lasciano un avviso; la testata, che resta fuori, il messaggio la nomina",
          x["messaggio"].split(A + A)[-2:] == [FUORI, R.DOMANDA] and x["messaggio"].count("resta fuori") == 1 and "Attenzione" not in x["messaggio"] and x["avvisi"] == [FUORI[12:]]
          and x["restano"] == x["per_te"] == [] and x["messaggio"].count("· pagina 1") == 2, x)
    y = R.registra(d, CHI, x["impronta"])
    mappa = json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"]
    chiusa = [(r["pdf"], r["chi"], TESTATA in r["commento"]) for r in registro(d).values() if r["esito"]]
    lancia("verifica.py", d.pdf, "--aggiorna")
    esito("al «sì» il testo entra con la sua zona, e le voci si chiudono tutte: la persona tiene solo la testata, e il registro dice che cosa ha letto; e nessuna torna al giro dopo",
          y["entrato"] and not y["avvisi"] and y["voci_chiuse"] == sorted(voci) and nel_testo(d, "> " + INDIRIZZO_, "3. The rate") == [True, True] and chiusa == [("JournalofTests12", CHI, True)]
          and not aperti(d) and mappa[2]["tipo"] == "nota" and [(f["p"], f["i"]) for f in mappa[2]["fonti"]] == [(0, None)] and mappa[4]["fonti"][0] == elementi[3]["fonti"][0]
          and len(mappa[4]["fonti"]) == 2 and chiedi(d)["messaggio"] is None, (y, chiusa, aperti(d), mappa))
    z = R.annulla(d, CHI, None)
    esito("se la persona ci ripensa il testo esce, la mappa torna com'era, e le voci tornano aperte nominate con il loro testo", d.md.read_bytes() == com_era and sorted(z["riaperte"]) == sorted(voci)
          and json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"] == elementi and "- pagina 1: resta fuori dal .md il testo «UniversityofBeads»" in z["messaggio"], z)
    SBAGLIATI = {"una lettera di troppo": ("University of Beads", "University of Beards", "Nel testo nuovo c'è «r», nel PDF no."), "nell'ultima riga": ("Rome 00100", "Rome 00200", "nel testo nuovo «2»."),
                 "una riga saltata": ("University of Beads ", "", "Nel PDF c'è «University of Beads», nel testo nuovo no.")}
    fatti = {k: provata(d, voci, (SCRITTO[0][0], SCRITTO[0][1].replace(prima, dopo)), SCRITTO[1]) for k, (prima, dopo, _) in SBAGLIATI.items()}
    esito("un errore nel testo scritto a mano si vede prima del «sì», e solo quello: " + ", ".join(SBAGLIATI),
          all(len(fatti[k]["avvisi"]) == 2 and any(detto in a for a in fatti[k]["avvisi"]) and detto in fatti[k]["messaggio"] and "un punto" in fatti[k]["messaggio"]
              and fatti[k]["messaggio"].count("resta fuori") == 1 and "Nel .md di adesso" not in fatti[k]["messaggio"] for k, (*_, detto) in SBAGLIATI.items()), {k: x["avvisi"] for k, x in fatti.items()})
    # cio' che un lettore aggiunge senza sapere che era una voce
    x = provata(d, [], SCRITTO[1])
    lontano = provata(d, [], ("must never change", "must never change, 3 times"))
    esito("il numero che una correzione rimette accanto al suo paragrafo e' quello della pagina, anche se della sua voce nessuno parla; lo stesso numero in un altro paragrafo no",
          x["avvisi"] == [] and len(lontano["avvisi"]) == 2 and any("3times" in a for a in lontano["avvisi"]), (x["avvisi"], lontano["avvisi"]))
    # niente da scrivere: la testata si chiude, il .md non cambia
    correggi(d)
    x = R.mostra(d, voci[:1])
    y = R.registra(d, CHI, x["impronta"])
    esito("se la copia non cambia il messaggio dice quale testo resta fuori, e il «sì» chiude quella voce sola senza toccare il .md", x["messaggio"].split(A + A) == [FUORI, R.DOMANDA_COM_E]
          and y["entrato"] and y["voci_chiuse"] == voci[:1] and d.md.read_bytes() == com_era and [r["chi"] for r in registro(d).values() if r["esito"]] == [CHI], (x, y))

if PARTE == "dodici":
    # la pagina stampa «r_o» dove la frase definisce r_0, una parola sbagliata e una scritta due volte; la lettura ha sbagliato un numero e una lettera
    INDICE = lambda c, x: [(c, 12, 0), (x, 8, -2)]  # noqa: E731
    T_, F_ = (lambda x: {"type": "text", "content": x}), (lambda x: {"type": "equation_inline", "content": x})
    d = documento("dodici", pdf_di_prova([(770, "A study of gels"), (730, [("The ratio p = r", 12, 0), ("o", 8, -2), *INDICE(" / z", "o"), *INDICE(" is that of the distance r", "0"), *INDICE(" to the axis z", "0"), (".", 12, 0)]),
                                          (700, "The absorbtion of the gel is fast, and its absorption stops later."), (670, "The bed of the the gel is wet, and it was 45 mm high."), (640, [("The mean weight M", 12, 0), ("w", 8, -2), *INDICE(" is not M", "n"), *INDICE(", and M", "w"), (" is more.", 12, 0)])]),
                  [letto("A study of gels", zona_di(770), "doc_title"), {"type": "text", "bbox": zona_di(730), "content": [T_("The ratio "), F_("p = r_{o} / z_{o}"), T_(" is that of the distance "), F_("r_{0}"), T_(" to the axis "), F_("z_{0}"), T_(".")]},
                   letto("The absorbtion of the gel is fast, and its absorption stops later.", zona_di(700)), letto("The bed of the the gel is wet, and it was 46 mm high.", zona_di(670)),
                   {"type": "text", "bbox": zona_di(640), "content": [T_("The mean weight "), F_("M_{W}"), T_(" is not "), F_("M_{n}"), T_(", and "), F_("M_{w}"), T_(" is more.")]}])
    import certificato as CE
    import refusi
    PASSO = "la pagina stampa r e z con pedice o, ma la stessa frase dice «the distance r₀ to the axis z₀»"
    correggi(d, ("$p = r_{o} / z_{o}$", "$p = r_{0} / z_{0}$"))
    muta, x = R.mostra(d, []), R.mostra(d, [], PASSO)
    esito("di un refuso dell'autore il messaggio dice che lo e', che cosa lo smentisce, e che cosa distingue i due segni; senza dichiararlo dice solo che il testo nuovo non e' come il PDF",
          "refuso" not in muta["messaggio"] and muta["refusi"] == [] and "Nel .md di adesso lì non c'è differenza dal PDF" in muta["messaggio"] and x["messaggio"].startswith("**Un refuso dell'autore: «p = r[pedice o] / z[pedice o]» diventa «p = r[pedice 0] / z[pedice 0]».** La pagina stampa r e z con pedice o") and "Attenzione" not in x["messaggio"]
          and "a pedice una volta la cifra 0, e mai la lettera o" in x["messaggio"] and "non lo ritrova" not in x["messaggio"] and muta["impronta"] != x["impronta"]
          and [(y["pagina"], y["stampa"], y["testo"], y["nel_pdf"]) for y in x["refusi"]] == [(1, "$p = r_{o} / z_{o}$", "$p = r_{0} / z_{0}$", True)] and x["per_te"] == [], (muta, x))
    y = R.registra(d, CHI, x["impronta"])
    esito("il suo «sì» lo fa entrare, e il certificato lo dichiara", y["entrato"] and [len(r.get("refusi", [])) for r in R.valide(d.raw, d.suf)] == [1]
          and "| 1 | $p = r_{o} / z_{o}$ | $p = r_{0} / z_{0}$ | la pagina stampa r e z" in (c := CE.certificato(d.pdf, None).read_text(encoding="utf-8")) and f"| {refusi.NEL_CONTROLLO} | {CHI} |" in c, y)
    # un errore della lettura non e' un refuso, neanche nello stesso paragrafo di uno
    correggi(d, ("of the the gel", "of the gel"), ("46 mm", "45 mm"))
    x = R.mostra(d, [], "la pagina ripete «the»")
    R.registra(d, CHI, x["impronta"])
    correggi(d, ("weight $M_{W}$", "weight $M_{w}$"))
    z = R.mostra(d, [], "la pagina stampa W")
    esito("fra due correzioni dello stesso paragrafo e' un refuso quella che la pagina conferma; dove la pagina porta gia' il testo nuovo il messaggio non lo dice, e alla sessione si', e dei due segni uguali a occhio dice quale il PDF ha scritto",
          [(w["stampa"], w["testo"]) for w in x["refusi"]] == [("of the the", "of the")] and "refuso" not in z["messaggio"] and z["refusi"] == [] and len(z["per_te"]) == 1 and "porta gia' scritto il testo nuovo" in z["per_te"][0]
          and "il PDF ha scritto la w minuscola" in z["messaggio"] and "Attenzione" not in z["messaggio"], (x["refusi"], z))
    R.registra(d, CHI, z["impronta"])
    # dichiarato dopo: la correzione era entrata senza dirlo
    correggi(d, ("absorbtion", "absorption"))
    n = R.registra(d, CHI, R.mostra(d, [])["impronta"])["numero"]
    CE.certificato(d.pdf, None)
    elenco, senza, sbagliata = R.dichiara_refuso(d, None, "x"), R.dichiara_refuso(d, n, " "), R.dichiara_refuso(d, 1, "x")
    m = R.dichiara_refuso(d, n, "la parola non esiste, e la frase stessa scrive «its absorption stops later»")
    com_era, altra = d.md.read_bytes(), R.dichiara_refuso(d, n, "la parola non esiste", CHI, m["impronta"])
    fatto = R.dichiara_refuso(d, n, "la parola non esiste, e la frase stessa scrive «its absorption stops later»", "Bea Rossi", m["impronta"])
    c = (d.dir / "certificato.md").read_text(encoding="utf-8")
    esito("una correzione gia' approvata si dichiara un refuso dopo, senza toccare il testo: prima l'elenco di quelle che possono esserlo, poi il messaggio, poi il «sì», e il certificato si rifa' da se'",
          [w["numero"] for w in elenco["riscritture"]] == [n] and elenco["riscritture"][0]["prima"] == "absorbtion" and senza["messaggio"] is None and "gia' dichiarato" in sbagliata["perche"]
          and m["messaggio"].startswith("**Un refuso dell'autore: la pagina stampa «absorbtion», il testo ha «absorption».**") and m["messaggio"].endswith(R.DOMANDA_REFUSO) and "dichiarato" not in altra and altra["impronta"] != m["impronta"] and fatto["dichiarato"] and fatto["avvisi"] == []
          and d.md.read_bytes() == com_era and "| absorbtion | absorption |" in c and "dichiarato refuso da Bea Rossi" in c and R.dichiara_refuso(d, None, "x")["riscritture"] == [], (elenco, senza, sbagliata, m, altra, fatto))
    # se la persona torna indietro il refuso se ne va con la riscrittura
    prima_ = len(refusi.corretti(R.valide(d.raw, d.suf), []))
    R.annulla(d, CHI, n)
    esito("se la persona torna indietro, il certificato non lo dichiara piu'", prima_ == 3 and "absorbtion" in d.md.read_text(encoding="utf-8") and "absorbtion |" not in CE.certificato(d.pdf, None).read_text(encoding="utf-8").split("## Le decisioni")[0]
          and len(refusi.corretti(R.valide(d.raw, d.suf), [])) == 2, prima_)
    # un refuso proposto da un lettore della rilettura: lo dice il messaggio, e la persona puo' volere altro
    import rilettura as L
    voci_ = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    k = next(k for k, b in enumerate(voci_[0]) if "absorbtion" in b)
    cambi_ = [{"prima": "absorbtion", "dopo": "absorption", "perche": "la parola non esiste", "refuso": True, "modello": "un-modello"}, {"prima": "is fast", "dopo": "is quick", "perche": "la pagina stampa quick"}]
    L.scrivi(d.raw, d.suf, {**L.leggi(d.raw, d.suf), "proposte": [{"codice": "t:" + L.chiave(voci_[0][k], voci_[1][k]), "testo": voci_[0][k], "posto": L.posto(voci_[1][k]), "nuovo": voci_[0][k].replace("absorbtion", "absorption").replace("is fast", "is quick"),
                                                                    "cambi": cambi_, "dubbi": [], "pagina": 1, "stato": "da chiedere", "quando": "2026-12-01", "letture": 2, "modello": "un-modello"}]})
    m = L.messaggio(d)
    testo_, copia_ = m["messaggio"], Path(R.copia_di(d)[0])
    copia_.write_text(copia_.read_text(encoding="utf-8").replace("absorption of the gel is quick", "absorbtion of the gel is quick"), encoding="utf-8", newline=A)
    senza_ = R.mostra(d, m["voci"])
    copia_.write_text(copia_.read_text(encoding="utf-8").replace("absorbtion of the gel is quick", "absorption of the gel is quick"), encoding="utf-8", newline=A)
    con_ = R.mostra(d, m["voci"])
    esito("un refuso che propone un lettore il messaggio lo dice tale, e a parte il perche' delle altre correzioni, e la differenza dal PDF che loro fanno; se la persona rimette la parola com'era il refuso non c'e' piu'",
          "Perché: la pagina stampa quick" in testo_ and "**Un refuso dell'autore: «absorbtion» diventa «absorption».** La parola non esiste." in testo_ and "Attenzione, oltre al refuso il testo nuovo è diverso dal PDF in" in testo_ and "c'è «b»" not in testo_ and testo_.count("La parola non esiste") == 1 and senza_["refusi"] == [] and "refuso" not in senza_["messaggio"]
          and [(w["stampa"], w["trovato"]) for w in con_["refusi"]] == [("absorbtion", "la rilettura (un-modello)")], (testo_, senza_, con_["refusi"]))
    # la lettura aveva gia' scritto giusto cio' che la pagina stampa sbagliato: il testo non cambia, e il refuso si dichiara dal suo punto, mentre lo si chiude o dopo
    d = documento("dodici-bis", pdf_di_prova([(770, "A study of gels"), (730, [("The ratio p = r", 12, 0), ("o", 8, -2), *INDICE(" / z", "o"), *INDICE(" is that of the distance r", "0"), *INDICE(" to the axis z", "0"), (".", 12, 0)]),
                                              (700, "The bed of the the gel is wet."), (670, "The absorbtion of the gel is fast.")]),
                  [letto("A study of gels", zona_di(770), "doc_title"), {"type": "text", "bbox": zona_di(730), "content": [T_("The ratio "), F_("p = r_{0} / z_{0}"), T_(" is that of the distance "), F_("r_{0}"), T_(" to the axis "), F_("z_{0}"), T_(".")]},
                   letto("The bed of the gel is wet.", zona_di(700)), letto("The absorbtion of the gel is fast.", zona_di(670))])
    suoi = {r["nota"]: f"p:{r['id']}" for r in csv.DictReader(d.f("registro").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if r["stato"] == "aperto"}
    di_o, di_the = (next((v for n, v in suoi.items() if x in n), "") for x in ("'oo'", "'the'"))
    accanto = json.loads((d.raw / "verifica-ritagli" / "_segni.json").read_text(encoding="utf-8")).get(di_o[2:]) or {}
    com_era = d.md.read_bytes()
    R.apri(d)
    x = R.mostra(d, [di_o], PASSO)
    y = R.registra(d, CHI, x["impronta"])
    n = R.registra(d, CHI, R.mostra(d, [di_the])["impronta"])["numero"]
    m = R.dichiara_refuso(d, n, "la pagina ripete «the»")
    fatto = R.dichiara_refuso(d, n, "la pagina ripete «the»", CHI, m["impronta"])
    c = CE.certificato(d.pdf, None).read_text(encoding="utf-8")
    esito("un refuso che la pagina stampa, e che il testo ha gia' giusto, si dichiara senza toccare il testo, chiudendo il suo punto o dopo; la verifica scrive accanto al punto che cosa distingue i due segni, e di un punto senza refusi "
          "la sessione sa che non ce n'e'", d.md.read_bytes() == com_era and "la lettera o e la cifra 0 qui si confondono" in accanto.get("simili", "") and "Il testo lo corregge già" in x["messaggio"] and y["entrato"]
          and di_o not in R.voci_aperte(d) and "**Un refuso dell'autore: la pagina stampa «of the the», il testo ha «of the».** La pagina ripete «the»." in m["messaggio"] and fatto.get("dichiarato") and "| 1 | $p = r_{o} / z_{o}$ | $p = r_{0} / z_{0}$ |" in c
          and "| of the the | of the |" in c and "non c'e' un refuso da dichiarare" in " ".join(R.mostra(d, [], "x")["per_te"]), (suoi, accanto, x, y, m, fatto, c[:1500]))
    # con il certificato gia' scritto: il testo non cambia, e il certificato si rifa' da se'; e un errore della lettura, corretto nominando la sua voce, non e' un refuso al contrario
    d_ = documento("dodici-ter", pdf_di_prova([(770, "A study of gels"), (730, "The absorbtion of the gel is fast."), (700, "The bed is 45 mm high.")]),
                   [letto("A study of gels", zona_di(770), "doc_title"), letto("The absorption of the gel is fast.", zona_di(730)), letto("The bed is 46 mm high.", zona_di(700))])
    CE.certificato(d_.pdf, None)
    suoi_ = {r["nota"]: f"p:{r['id']}" for r in csv.DictReader(d_.f("registro").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if r["stato"] == "aperto"}
    di_b, di_45 = (next((v for n, v in suoi_.items() if x in n), "") for x in ("'b'", "'5'"))
    R.apri(d_)
    y = R.registra(d_, CHI, R.mostra(d_, [di_b], "la parola non esiste")["impronta"])
    c = (d_.dir / "certificato.md").read_text(encoding="utf-8")
    correggi(d_, ("46 mm", "45 mm"))
    z = R.mostra(d_, [di_45], "la tabella dice 45")
    esito("un refuso dichiarato in un documento che ha gia' il certificato vi arriva da se'; e la correzione di un errore della lettura non lo diventa, neanche se nomina la sua voce", y["entrato"] and y["avvisi"] == []
          and "| 1 | absorbtion | absorption |" in c and z["refusi"] == [] and "porta gia' scritto il testo nuovo" in " ".join(z["per_te"]), (suoi_, y, c[-900:], z))
    # una voce che i lettori dicono giusta perche' sbaglia la pagina, chiusa dal «sì» a un'altra correzione dello stesso paragrafo: la persona lo legge prima
    d_ = documento("dodici-quater", pdf_di_prova([(770, "A study of gels"), (730, "The absorbtion of the gel is fast, and the bed is 45 mm high.")]),
                   [letto("A study of gels", zona_di(770), "doc_title"), letto("The absorption of the gel is fast, and the bed is 46 mm high.", zona_di(730))])
    di_b, di_45 = (next(r["id"] for r in csv.DictReader(d_.f("registro").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if r["stato"] == "aperto" and x in r["nota"]) for x in ("'b'", "'5'"))
    L.scrivi(d_.raw, d_.suf, {**L.leggi(d_.raw, d_.suf), "punti": {di_b: {"esito": "giusto", "perche": "la parola non esiste", "refuso": {"perche": "la parola non esiste", "lettori": [{"modello": "uno"}, {"modello": "due"}]}}}})
    correggi(d_, ("46 mm", "45 mm"))
    x = R.mostra(d_, [f"p:{di_b}", f"p:{di_45}"])
    y = R.registra(d_, CHI, x["impronta"])
    CE.certificato(d_.pdf, None)
    c = (d_.dir / "certificato.md").read_text(encoding="utf-8")
    correggi(d_, ("is fast", "is slow"))
    R.registra(d_, CHI, R.mostra(d_, [])["impronta"])
    CE.certificato(d_.pdf, None)
    c_dopo = (d_.dir / "certificato.md").read_text(encoding="utf-8")
    esito("di una voce che i lettori dicono giusta perche' sbaglia la pagina, e che un altro «sì» chiude, il messaggio dice prima che e' un refuso dell'autore, e non fra le differenze da guardare; il certificato lo dichiara una volta, "
          "e anche se poi cambia una parola accanto", "**Un refuso dell'autore: la pagina stampa «absorbtion», il testo ha «absorption».** La parola non esiste. Il testo lo corregge già" in x["messaggio"] and "Attenzione" not in x["messaggio"] and y["entrato"]
          and [t.count("| 1 | absorbtion | absorption | la parola non esiste | la rilettura (uno, due) |") for t in (c, c_dopo)] == [1, 1], (x, y, c[-900:], c_dopo[-900:]))
    # dalla riga di comando; e un certificato che descrive il testo di prima della correzione non si rifa': da li' la coda sa che il documento e' cambiato
    (vuoto_ := d.raw / "vuoto.txt").write_text(" " + A, encoding="utf-8")
    (parole_ := d.raw / "parole.txt").write_text("la pagina stampa «absorbtion», che non esiste: si scrive «absorption»", encoding="utf-8")
    correggi(d, ("absorbtion", "absorption"))
    n, prima_ = R.registra(d, CHI, R.mostra(d, [])["impronta"])["numero"], (d.dir / "certificato.md").read_bytes()
    comando = lambda *a: subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "riscrivi.py"), *map(str, a)], capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))  # noqa: E731
    al_si = comando("registra", d.pdf, "--chi", CHI, "--impronta", "0" * 12, "--refuso", parole_)
    muta, lista = comando("mostra", d.pdf, "--refuso", vuoto_), json.loads(comando("refuso", d.pdf).stdout.decode("utf-8"))
    m = json.loads(comando("refuso", d.pdf, "--numero", n, "--refuso", parole_).stdout.decode("utf-8"))
    fatto = json.loads(comando("refuso", d.pdf, "--numero", n, "--refuso", parole_, "--chi", CHI, "--impronta", m["impronta"]).stdout.decode("utf-8"))
    esito("dalla riga di comando: un file di --refuso vuoto ferma, e cosi' --refuso dato al «sì», l'elenco, il messaggio e il «sì»; e il certificato che descrive il testo di prima resta com'e', e lo si dice", muta.returncode == 1 and "e' vuoto" in muta.stderr.decode("utf-8", "replace") and al_si.returncode == 1 and "vale per mostra" in al_si.stderr.decode("utf-8", "replace")
          and [w["numero"] for w in lista["riscritture"]] == [n] and "non lo ritrova" not in m["messaggio"] and fatto["dichiarato"] and len(fatto["avvisi"]) == 1 and "testo di prima della correzione" in fatto["avvisi"][0]
          and (d.dir / "certificato.md").read_bytes() == prima_ and "| absorbtion | absorption |" in CE.certificato(d.pdf, None).read_text(encoding="utf-8"), (muta.returncode, muta.stderr[-300:], lista, m, fatto))

if PARTE == "tredici":
    # i refusi approvati e le correzioni venute dopo: nella stessa formula, un paragrafo aggiunto e annullato, uno spostato, e la parola cambiata ancora
    INDICE = lambda c, x: [(c, 12, 0), (x, 8, -2)]  # noqa: E731
    T_, F_ = (lambda x: {"type": "text", "content": x}), (lambda x: {"type": "equation_inline", "content": x})
    d = documento("tredici", pdf_di_prova([(770, "A study of gels"), (735, "The first line of the text is here."), (700, "The absorbtion of the gel is fast."),
                                           (665, [("The ratio p = r", 12, 0), ("o", 8, -2), *INDICE(" / z", "o"), *INDICE(" is that of the distance r", "0"), *INDICE(" to the axis z", "0"), (".", 12, 0)]),
                                           (630, [("It is 5 x 10", 12, 0), ("3", 8, 5), (" m in the bed of gels.", 12, 0)]), (595, "The last paragraph must never change.")]),
                  [letto("A study of gels", zona_di(770), "doc_title"), letto("The first line of the text is hers.", zona_di(735)), letto("The absorbtion of the gel is fast.", zona_di(700)),
                   {"type": "text", "bbox": zona_di(665), "content": [T_("The ratio "), F_("q = r_{o} / z_{o}"), T_(" is that of the distance "), F_("r_{0}"), T_(" to the axis "), F_("z_{0}"), T_(".")]},
                   {"type": "text", "bbox": zona_di(630), "content": [T_("It is "), F_("5 \\times 10^{3}"), T_(" m in the bed of gels.")]}, letto("The last paragraph must never change.", zona_di(595))])
    import certificato as CE
    import rilettura as L
    PASSO = "«absorbtion» non esiste, e la pagina stampa r e z con pedice o, ma la stessa frase dice «the distance r₀ to the axis z₀»"

    def nel_certificato() -> tuple[list[tuple[str, str]], str, str]:
        """Le righe dei refusi, la loro riga nella sintesi, e la frase di quelli che non si ritrovano."""
        c = CE.certificato(d.pdf, None).read_text(encoding="utf-8").split("## Le decisioni")[0]
        return ([tuple(r.split(" | ")[1:3]) for r in c.splitlines() if r.startswith("| 1 |")], next(r.split(" | ", 1)[1].rstrip(" |") for r in c.splitlines() if r.startswith("| Refusi dell'autore")),
                next((r for r in c.splitlines() if r.startswith("**Da guardare:**")), ""))

    def passo(*coppie, refuso: str | None = None, sposta: str = "") -> tuple[dict, dict]:
        """Una correzione approvata: il messaggio, e che cosa risponde il «sì»."""
        correggi(d, *coppie)
        if sposta:
            f = Path(R.apri(d)["copia"])
            b = R.blocchi_di(f.read_text(encoding="utf-8"))
            b.append(b.pop(next(k for k, x in enumerate(b) if sposta in x)))
            f.write_text((A + A).join(b) + A, encoding="utf-8", newline=A)
        x = R.mostra(d, [], refuso)
        return x, R.registra(d, CHI, x["impronta"])
    # lo stesso refuso detto da un lettore, che ne ha detto il pezzo suo, e dalla sessione, che rimostra la formula intera
    blocchi, elementi = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    k = next(k for k, b in enumerate(blocchi) if "ratio" in b)
    cambi_ = [{"prima": "q = r", "dopo": "p = r", "perche": "la pagina stampa p"}, {"prima": "r_{o} / z_{o}", "dopo": "r_{0} / z_{0}", "perche": "la frase dice «the distance r₀»", "refuso": True, "modello": "uno"}]
    L.scrivi(d.raw, d.suf, {**L.leggi(d.raw, d.suf), "proposte": [{"codice": "t:" + L.chiave(blocchi[k], elementi[k]), "testo": blocchi[k], "posto": L.posto(elementi[k]), "nuovo": blocchi[k].replace("$q = r_{o} / z_{o}$", "$p = r_{0} / z_{0}$"),
                                                                    "cambi": cambi_, "refusi": cambi_[1:], "dubbi": [], "pagina": 1, "stato": "da chiedere", "quando": "2026-12-01", "letture": 2, "modello": "uno,due"}]})
    m = L.messaggio(d)
    detto_due = [(w["stampa"], w["testo"], w["trovato"]) for w in R.mostra(d, m["voci"], PASSO)["refusi"]]
    Path(R.copia_di(d)[0]).unlink()
    L.file_del(d.raw, d.suf).unlink()
    esito("un refuso che un lettore ha detto dentro una formula, dove cambia anche altro, resta uno, e intero, se la sessione dichiara tutta la formula: la stampa la dice la pagina, e l'errore della lettura non vi entra", detto_due == [("$p = r_{o} / z_{o}$", "$p = r_{0} / z_{0}$", "la rilettura (uno)")], detto_due)
    # di un refuso che il programma non sa confrontare con la pagina le differenze che restano possono essere sue, o no
    x = provata(d, [], ("10^{3}", "10^{-3}"))
    correggi(d, ("10^{3}", "10^{-3}"))
    y = R.mostra(d, [], "la tabella dice «5 x 10-3»")
    Path(R.copia_di(d)[0]).unlink()
    esito("dove il programma non sa confrontare un refuso con la pagina il messaggio non dice le differenze «oltre al refuso», ma che non sa se lo sono; e «refusi» lo porta non confrontato", [w["nel_pdf"] for w in y["refusi"]] == [False]
          and "e il programma non sa se è il refuso" in y["messaggio"] and "oltre al refuso" not in y["messaggio"] and "refuso" not in x["messaggio"], (y["messaggio"], y["refusi"], x["messaggio"]))
    ABS, RO, PO, QO = ("absorbtion", "absorption"), ("$q = r_{o} / z_{o}$", "$q = r_{0} / z_{0}$"), ("$p = r_{o} / z_{o}$", "$p = r_{0} / z_{0}$"), ("$q = r_{0} / z_{0}$", "$p = r_{0} / z_{0}$")
    LETTA_Q = PO[0], RO[1]   # la pagina stampa p, e la lettura ha messo q: la stampa e' p anche prima che lo si corregga
    storia, righe_ = [], lambda *x: ([*x], str(len(x)), "")  # noqa: E731
    passo(ABS, RO, refuso=PASSO)
    storia.append(nel_certificato())
    x, y = passo(QO, ("# A study of gels", "# A study of gels" + A + A + "A paragraph that was not here."))
    storia.append(nel_certificato())
    passo(("is hers.", "is here."))
    z = R.annulla(d, CHI, 2)
    storia.append(nel_certificato())
    esito("un refuso approvato resta nel certificato se poi nella stessa formula si corregge un'altra lettera, e la stampa e' sempre quella della pagina, anche dove il testo porta un errore della lettura; e resta se si annulla una riscrittura che non e' l'ultima, e i numeri dei paragrafi cambiano",
          storia == [righe_(ABS, LETTA_Q), righe_(ABS, PO), righe_(ABS, LETTA_Q)] and x["per_te"] == [] and y["avvisi"] == [] and z["annullata"] == 2 and z["avvisi"] == [], (storia, x["per_te"], y, z))
    x, y = passo(sposta="absorption")
    spostato, di_nuovo = nel_certificato(), R.dichiara_refuso(d, 1, "la parola non esiste")["perche"]
    x_, y_ = passo(("absorption", "uptake"))
    perso, non_c_e = nel_certificato(), R.dichiara_refuso(d, 1, "la parola non esiste")["perche"]
    f_, t1 = R.file_riscritture(d.raw, d.suf), R.togli_da_guardare(d, 1)
    com_era_, elenco_ = f_.read_bytes(), R.dichiara_refuso(d, None, "")["da_guardare"]
    t2, senza_, t3 = R.togli_da_guardare(d, 1, CHI, t1["impronta"]), nel_certificato(), R.togli_da_guardare(d, 1)
    f_.write_bytes(com_era_)
    CE.certificato(d.pdf, None)
    esito("un refuso che non si ritrova piu' la persona lo toglie dalle cose da guardare: il messaggio dice qual e', e dopo il suo «sì» il certificato non ne parla", [x["numero"] for x in elenco_] == [1] and "«absorbtion» corretto in «absorption»" in t1["messaggio"]
          and t2["tolto"] is True and senza_ == righe_(LETTA_Q) and t3["messaggio"] is None, (elenco_, t1, t2, senza_, t3))
    z = R.annulla(d, CHI)
    esito("resta anche se il suo paragrafo si sposta, e dichiararlo di nuovo risponde che c'e' gia'", spostato == righe_(ABS, LETTA_Q) and di_nuovo.endswith("ogni refuso e' gia' dichiarato"), (spostato, di_nuovo))
    esito("... e non si perde in silenzio: se la parola cambia ancora la sessione lo sa prima di mostrare, e dopo il «sì»; il certificato lo dice approvato e non piu' ritrovato, e non «nessuno»; se la persona torna indietro c'e' di nuovo",
          x["per_te"] == [] and y["avvisi"] == [] and len(x_["per_te"]) == 1 and "«absorbtion» corretto in «absorption», p. 1" in x_["per_te"][0] and y_["avvisi"] == [R.NON_SI_RITROVA + "«absorbtion» corretto in «absorption», p. 1"]
          and perso[0] == [LETTA_Q] and perso[1] == "1, e 1 da guardare, che nel testo di adesso non si ritrova" and "p. 1, «absorbtion» corretto in «absorption», approvato da Ada Neri" in perso[2] and "non si ritrova" in non_c_e
          and z["annullata"] == 5 and sorted(nel_certificato()[0]) == sorted([ABS, LETTA_Q]) and nel_certificato()[2] == "", (x["per_te"], y["avvisi"], x_["per_te"], y_, perso, non_c_e, z.get("annullata"), z.get("avvisi"), nel_certificato()))

if PARTE == "undici":
    # un indirizzo fuori da ogni zona, e la sua ultima riga in quella della nota dopo, dove una correzione l'ha gia' messa
    NOTA_ = "> A. Neri Center for Salts University of Beads Rome 00100, Italy"
    POSTA = "E-mail: [b.rossi@beads.example](mailto:b.rossi@beads.example)"
    d = documento("undici", pdf_di_prova([(770, "A study of gels"), (740, "The liquid fraction grows with time."), (300, "A. Neri, B. Rossi"), (288, "Department of Gels"), (276, "University of Beads"),
                                          (264, "Rome 00100, Italy"), (252, "E-mail: b.rossi@beads.example"), (240, "A. Neri"), (228, "Center for Salts"), (216, "University of Beads"), (204, "Rome 00100, Italy")]),
                  [letto("A study of gels", zona_di(770), "doc_title"), letto("The liquid fraction grows with time.", zona_di(740)), letto(NOTA_[2:], zona_di(252, 204), "page_footnote")])
    correggi(d, (NOTA_, f"> {POSTA} {NOTA_[2:]}"))
    R.registra(d, CHI, R.mostra(d, [])["impronta"])
    voci = [f"p:{i}" for i in aperti(d)]
    SOLO, CON_LA_POSTA = f"> {POSTA} {NOTA_[2:]}", f"> A. Neri, B. Rossi Department of Gels University of Beads Rome 00100, Italy {POSTA}"
    fatti = {"spostata": provata(d, voci, (SOLO, CON_LA_POSTA + A + A + NOTA_)), "lasciata dov'era": provata(d, voci, (SOLO, CON_LA_POSTA.removesuffix(" " + POSTA) + A + A + SOLO)),
             "nella stessa nota": provata(d, voci, (SOLO, CON_LA_POSTA + " " + NOTA_[2:]))}
    esito("una riga che nella pagina sta nella zona di un altro paragrafo non lascia un avviso, che la si sposti nel paragrafo nuovo o no", voci and all(x["avvisi"] == [] for x in fatti.values()),
          (voci, {k: x["avvisi"] for k, x in fatti.items()}))
    # due indirizzi con due righe uguali, in due paragrafi
    d = documento("undici-b", pdf_di_prova([(770, "A study of gels"), (300, "Ada Neri"), (288, "University of Beads"), (276, "Rome 00100, Italy"), (240, "Bea Rossi"), (228, "University of Beads"), (216, "Rome 00100, Italy")]),
                  [letto("A study of gels", zona_di(770), "doc_title")])
    x = provata(d, [f"p:{i}" for i in aperti(d)], ("# A study of gels", A.join(["# A study of gels", "", "> Ada Neri University of Beads Rome 00100, Italy", "", "> Bea Rossi University of Beads Rome 00100, Italy"])))
    esito("due indirizzi con le stesse righe, in due paragrafi nuovi, si confrontano ognuno con le sue", x["avvisi"] == [] and "Uno dei paragrafi nuovi è una nota." in x["messaggio"], x)

    # i pezzi che vanno in un blocco che c'e' gia': il numero di una tabella, una colonna, un pezzo di formula
    X = (72, 220, 380)
    CORPO = [("Name", "Uptake", "Heat"), ("Aa", "0.35", "12.5"), ("Bb", "0.42", "7.5")]
    d = documento("undici-c", pdf_di_prova([(770, "A study of gels"), (690, {72: "Table 1.", 125: "Uptake of the samples at rest."}), *((660 - 20 * k, dict(zip(X, r))) for k, r in enumerate(CORPO)),
                                            (540, {72: "E = m c", 130: "+ 5 k"})]), [
        letto("A study of gels", zona_di(770), "doc_title"),
        {"type": "table", "bbox": zona_di(690, 620, 70, 400), "content": [letto("Uptake of the samples at rest.", zona_di(690, da=122, a=400), "table_caption"), {
            "type": "table_body", "bbox": zona_di(660, 620, 70, 340), "content": "<table>" + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b, _ in CORPO) + "</table>"}]},
        {"type": "equation", "content": "E = m c", "bbox": zona_di(540, da=70, a=115)}])
    voci, tabella = [f"p:{i}" for i in aperti(d)], lambda quanti: A.join("| " + " | ".join(r[:quanti]) + " |" + (A + "|---" * quanti + "|" if r[0] == "Name" else "") for r in CORPO)  # noqa: E731
    PEZZI = [("*Uptake of", "*Table 1. Uptake of"), (tabella(2), tabella(3)), ("E = m c" + A, "E = m c + 5 k" + A)]
    x, y = provata(d, voci, *PEZZI), provata(d, voci, PEZZI[0], (tabella(2), tabella(3).replace("12.5", "15.2")), PEZZI[2])
    esito("il numero di una tabella, una sua colonna e un pezzo di formula che mancavano, scritti nel loro blocco, non lasciano un avviso; una cella copiata male si dice", len(voci) == 5
          and x["avvisi"] == [] and len(y["avvisi"]) == 1 and y["avvisi"][0].startswith("Nella tabella, riga 2, colonna 3: nel PDF c'è «12.5», nel testo nuovo «15.2»."), (voci, x["avvisi"], y["avvisi"]))

    # quattro disegni nelle celle di una tabella, che nessuna immagine del .md mostra
    CELLE = {(80, 400): "Slab.", (330, 400): "Rod.", (80, 250): "Shell.", (330, 250): "Ball."}
    d = documento("undici-d", pdf_di_prova([(780, "The four shapes of the gel."), *((y, {x: t}) for (x, y), t in CELLE.items())], "".join(
        f"0.3 g {x + 9 * k} {y} m {x + 9 * k + 8} {y + 60} l {x + 9 * k + 3} {y + 30} l f " for x in (160, 420) for y in (330, 180) for k in range(10))), [
        letto("The four shapes of the gel.", zona_di(780)), {"type": "table", "bbox": zona_di(410, 150, 60, 540), "content": [{
            "type": "table_body", "bbox": zona_di(410, 150, 60, 540), "content": "<table><tr><td>Slab.</td><td></td><td>Rod.</td><td></td></tr><tr><td>Shell.</td><td></td><td>Ball.</td><td></td></tr></table>"}]}])
    # l'immagine della tabella intera, che li mostra, come se il programma non l'avesse messa
    k, mappa = next(k for k, b in enumerate(paragrafi(d)) if b.startswith("![")), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))
    d.md.write_text((A + A).join(b for n, b in enumerate(paragrafi(d)) if n != k) + A, encoding="utf-8", newline=A)
    (d.raw / "mappa.json").write_text(json.dumps(dict(mappa, elementi=[e for n, e in enumerate(mappa["elementi"]) if n != k])), encoding="utf-8")
    R.testo_noto(d.raw, "").unlink()
    lancia("verifica.py", d.pdf)
    lancia("controllo.py", "prepara", d.pdf)
    m = chiedi(d)
    voci, disegni = [x["codice"] for x in m["da_scrivere"]], [x["nel_pdf"] for x in m["da_scrivere"]]
    niente = provata(d, voci)
    correggi(d, ("| Shell. |  |", f"| Shell. | ![Shell]({next(x for x in disegni if '-fuori-26-7' in x)}) |"))
    x = R.mostra(d, voci)
    y = R.registra(d, CHI, x["impronta"])
    dentro = 1 + next(n for n, x_ in enumerate(disegni) if "-fuori-26-7" in x_)
    esito("dei disegni che mancano il messaggio dice quale resta fuori, con il numero del suo ritaglio", len(voci) == 4 and all((d.dir / f).is_file() for f in disegni)
          and niente["messaggio"].split(A + A) == [f"Ritaglio {n}. A pagina 1 resta fuori dal .md il disegno nella cornice rossa." for n in range(1, 5)] + [R.DOMANDA_COM_E]
          and [Path(f).name for f in niente["ritagli"]] == [f"{v[2:]}-segno.png" for v in voci], (m, niente))
    esito("uno messo nella sua cella entra senza un avviso, e chiude la sua voce; gli altri restano detti, e li tiene la persona", "Entra l'immagine «Shell»." in x["messaggio"] and "Attenzione" not in x["messaggio"]
          and re.findall(r"^Ritaglio (\d)", x["messaggio"], re.M) == [str(n) for n in range(1, 5) if n != dentro] and y["entrato"] and y["voci_chiuse"] == sorted(voci)
          and sum(r["esito"] == "ok" for r in registro(d).values()) == 3, (x, y, registro(d)))

    # un testo che la lettura ha dato come testata, e uno uscito con una figura
    d = documento("undici-e", pdf_di_prova([(770, "A study of gels"), (730, "The liquid fraction grows with time."), (700, "Highlights of this work on beads"), (660, "Salts keep the beads apart."), (600, "The heat falls after a day.")]),
                  [letto("A study of gels", zona_di(770), "doc_title"), letto("The liquid fraction grows with time.", zona_di(730)), letto("Highlights of this work on beads", zona_di(700), "page_header"),
                   letto("Salts keep the beads apart.", zona_di(660)), letto("The heat falls after a day.", zona_di(600))])
    b, mappa = paragrafi(d), json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))
    mappa["scartati"].append({**mappa["elementi"].pop()["fonti"][0], "tipo": "text", "motivo": "figura", "testo": b[-1]})
    d.md.write_text((A + A).join(b[:-1]) + A, encoding="utf-8", newline=A)
    (d.raw / "mappa.json").write_text(json.dumps(mappa), encoding="utf-8")
    R.testo_noto(d.raw, "").unlink()
    lancia("verifica.py", d.pdf)
    lancia("controllo.py", "prepara", d.pdf)
    voci = [f"p:{i}" for i in aperti(d)]
    correggi(d, ("Salts keep the beads apart.", A.join(["Highlights of this work on beads", "", "Salts keep the beads apart.", "", b[-1]])))
    x = R.mostra(d, voci)
    y = R.registra(d, CHI, x["impronta"])
    esito("e cosi' un testo che la lettura aveva scartato, e uno tolto con una figura: scritti nel .md hanno la loro zona, e le voci si chiudono senza un avviso",
          sorted(r["tipo"] for r in registro(d).values()) == ["testo scartato", "testo tolto con una figura"] and x["avvisi"] == [] and y["entrato"] and y["voci_chiuse"] == sorted(voci) and not aperti(d)
          and not any(r["esito"] for r in registro(d).values()), (x, y, registro(d)))

if PARTE == "quattordici":
    # un documento chiuso, con il suo certificato e la sua consegna, che la persona corregge dopo
    import certificato as CE
    import rilettura as L
    from luoghi import USCITA
    RIGHE_ = [(770, "A study of gels"), (735, "The first line of the text is here."), (700, "The gel of the bed is dry at night."), (665, "The last paragraph must never change.")]
    d = documento("quattordici", pdf_di_prova(RIGHE_), [letto(t_, zona_di(y_), "doc_title" if y_ == 770 else "text") for y_, t_ in RIGHE_])
    letti_ = L.chiavi(*L.paragrafi_e_mappa(d.raw, "", d.md)).values()
    L.scrivi(d.raw, "", {"letti": {c: {"chi": "assistente", "esito": "giusto", "modello": "a, b", "letture": 2} for c in letti_}, "proposte": [], "punti": {}})
    altrove_, lancio_ = T / "altrove", LAVORO / "_controllo" / "go-lancio.json"
    fatti_ = [lancia(*x)[0] for x in (("verifica.py", d.pdf), ("certificato.py", d.pdf), ("consegna.py", d.dir), ("consegna.py", d.dir, "--uscita", altrove_))]
    CERT = d.dir / "certificato.md"

    def com_e(dove: Path) -> tuple[bool, bool, str]:
        """Se il certificato e' del testo di adesso, se dice il documento verificato, e com'e' il bagnato, o l'asciutto, del testo consegnato li'."""
        return (CE.impronta_testo(d.md) == CE.impronta_descritta(CERT), bool(CE.riga_di_uno_verificato(CERT)),
                next(iter(re.findall(r"bed is (\w+) at", (dove / d.dir.name / f"{d.dir.name}.md").read_text(encoding="utf-8"))), ""))

    def corretto(da: str, a: str) -> dict:
        correggi(d, (f"bed is {da} at", f"bed is {a} at"))
        return R.registra(d, CHI, R.mostra(d, [])["impronta"])
    chiuso_ = com_e(USCITA)
    y = corretto("dry", "wet")
    esito("la persona corregge un documento chiuso, e il suo «sì» rifa' subito il certificato e la consegna, senza la coda", fatti_ == [0] * 4 and chiuso_ == (True, True, "dry") and y["entrato"]
          and y["avvisi"] == [] and com_e(USCITA) == (True, True, "wet"), (fatti_, chiuso_, y, com_e(USCITA)))
    z = R.annulla(d, CHI)
    esito("e cosi' se torna indietro", z["annullata"] == 1 and z["avvisi"] == [] and com_e(USCITA) == (True, True, "dry"), (z, com_e(USCITA)))
    lancio_.parent.mkdir(exist_ok=True)
    lancio_.write_text(json.dumps({"lavoro": str(LAVORO), "uscita": str(altrove_)}), encoding="utf-8")
    y = corretto("dry", "cold")
    esito("la consegna si rifa' dove la coda l'ha messa, e non in quella dei luoghi", y["avvisi"] == [] and com_e(altrove_) == (True, True, "cold") and com_e(USCITA)[2] == "dry", (y, com_e(altrove_), com_e(USCITA)))
    # dove non si puo' finire resta il certificato di prima, che dice alla coda che il testo e' cambiato
    prima_, corri_, ancora_, resta_ = CERT.read_bytes(), R.corri, R.ancora_verificato, []
    R.corri = lambda programma, *a_: (False, "il disco e' pieno") if programma == "consegna.py" else corri_(programma, *a_)
    resta_.append((corretto("cold", "warm")["avvisi"], CERT.read_bytes() == prima_, com_e(altrove_)))
    R.corri, R.ancora_verificato = corri_, lambda d_: False
    resta_.append((corretto("warm", "soft")["avvisi"], CERT.read_bytes() == prima_, com_e(altrove_)))
    R.ancora_verificato = ancora_
    lancio_.write_text(json.dumps({"lavoro": str(LAVORO), "uscita": str(T / "tolta")}), encoding="utf-8")
    resta_.append((corretto("soft", "hard")["avvisi"], CERT.read_bytes() == prima_, com_e(altrove_)))
    esito("se la consegna non riesce, se il documento non e' piu' verificato o se la consegna non e' dov'era, resta il certificato di prima, da cui la coda se ne accorge, e lo si dice",
          [len(x[0]) for x in resta_] == [1, 1, 1] and all(x[1] and x[2] == (False, True, "cold") for x in resta_) and all("go.py avanti" in x[0][0] for x in resta_)
          and [k for k, x in zip(("il disco e' pieno", "non e' piu' verificato", "non c'e' la consegna"), resta_) if k not in x[0][0]] == [], resta_)
    lancio_.write_text(json.dumps({"lavoro": str(LAVORO), "uscita": str(altrove_)}), encoding="utf-8")
    corretto("hard", "cold")
    if os.name == "nt":   # altrove un file aperto si lascia sostituire
        # lo stesso con i programmi veri: chi riceve tiene aperto il PDF, che non si riscrive, e poi il testo
        FUORI, GO = altrove_ / d.dir.name, d.raw / "go.json"
        GO.write_text(json.dumps({"passi": {"pagina": {"voci": 0, "chiuso": True, "quando": "2000-01-01T00:00:00"}}}), encoding="utf-8")
        tenuti_ = []
        for quale_, da_, a_ in ((f"{d.dir.name}.pdf", "cold", "warm"), (f"{d.dir.name}.md", "warm", "soft")):
            with open(FUORI / quale_, "rb"):
                y = corretto(da_, a_)
            dice_ = (FUORI / "certificato.md").read_text(encoding="utf-8")
            tenuti_.append((y["avvisi"], com_e(altrove_), hashlib.sha256((FUORI / f"{d.dir.name}.md").read_bytes()).hexdigest() in dice_, "consegna" in json.loads(GO.read_text(encoding="utf-8"))["passi"]))
        esito("il PDF della consegna tenuto aperto non ferma niente; con il testo tenuto aperto chi riceve ha ancora il testo e il certificato di prima, insieme, la sessione lo sa, e la coda porta il segno che manca",
              tenuti_[0] == ([], (True, True, "warm"), True, False) and len(tenuti_[1][0]) == 1 and "ha ancora il testo e il certificato di prima" in tenuti_[1][0][0] and tenuti_[1][1:] == ((True, True, "warm"), True, True), tenuti_)
        GO.unlink()
    lancio_.unlink()

if PARTE is None:
    print(f"PROVE DI RISCRIVI: {sum(ESITI)} su {len(ESITI)} passate", flush=True)
else:
    print(f"parte {PARTE}: arrivata in fondo", flush=True)
with contextlib.suppress(OSError):
    TEMP.cleanup()
sys.exit(0 if all(ESITI) else 1)

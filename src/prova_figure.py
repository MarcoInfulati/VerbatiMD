#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di figure.py: quali pezzi sono la stessa figura, che contorno ha, e quale disegno resta fuori da ogni immagine.

Perche' esiste. Una parte di figura che nessuna immagine mostra manca dal documento, e nessun confronto di testo la vede. Se il
contorno prende troppo, nell'immagine finisce il testo della pagina; se cio' che non e' una figura si segnala, una persona guarda
per niente.

Che cosa prova: con letture costruite qui, i pezzi che diventano una figura e quelli che restano divisi, il nome e il posto nel
testo; di chi e' un testo vicino a un disegno; le lettere dei pannelli. E, dove ci sono le librerie dei PDF, su pagine disegnate qui: il
posto di un'immagine dentro un modulo; il contorno che arriva ai tratti vicini, e il margine che si ferma prima del testo; il disegno
saltato che si trova, intero anche dove e' fatto di tinte chiare, e i filetti, le cornici, i fondi, gli ornamenti, i loghi che si ripetono
e cio' che sta sopra il titolo, che non lo sono.

Che cosa non prova: le letture vere di MinerU, che non stanno nel repository.

Uso:  python -I prova_figure.py        esce con 1 se una prova non passa
"""
import copy
import sys
import types
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(QUI))
import figure as F  # noqa: E402

ESITI, A = [], chr(10)


def esito(nome: str, bene, dettaglio="") -> None:
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[:2500].replace(A, A + "      "), flush=True)


# ---------------------------------------------------------------- letture e pagine costruite qui
def caratteri(righe) -> types.SimpleNamespace:
    """I caratteri di una pagina: ogni riga e' (testo, bordo sinistro, centro in verticale), in frazioni della pagina, e il suo font, con la
    grandezza, se non sono quelli del testo."""
    pg = types.SimpleNamespace(ch=[], originale=[], cx=[], cy=[], x0=[], x1=[], alt=[], font=[], taglia=[], dritto=[], numero=[], inchiostro={})
    for testo, x, y, *font in righe:
        for k, c in enumerate(testo):
            pg.numero.append(len(pg.ch))
            for nome, v in (("ch", c), ("originale", c), ("x0", x + 0.01 * k), ("x1", x + 0.01 * k + 0.009), ("cx", x + 0.01 * k + 0.0045), ("cy", y), ("alt", 0.012),
                            ("font", (*font, "Serif")[0]), ("taglia", (*font, "", 10)[1] if len(font) == 2 else 10), ("dritto", (*font, "Serif")[0] != "Traverso")):
                getattr(pg, nome).append(v)
    return pg


class Pagina(F.Foglio):
    """Un foglio di cui si danno le immagini del PDF, le righe di testo e i tratti, senza un PDF."""

    def __init__(self, immagini=(), righe=(), tratti=(), filetti=()):
        self.immagini, self.tratti, self.filetti, self.disegnata, self._testi = list(immagini), list(tratti), list(filetti), bool(tratti) or bool(filetti), None
        self.pagina, self._caratteri = types.SimpleNamespace(get_rotation=lambda: 0), lambda: caratteri(righe)

    def con_il_margine(self, r):
        return r

    def _scatola(self, numero, intorno=0):
        pg = self.pg
        return [pg.x0[numero], pg.cy[numero] - pg.alt[numero] / 2, pg.x1[numero], pg.cy[numero] + pg.alt[numero] / 2]

    def c_e_disegno(self, r, filetti: bool = True) -> bool:
        return any(F.comune(x, r) for x in self.tratti)

    def linee_di(self, corpi):
        return [r for r in self.filetti if any(F.parte_dentro(r, c) > 0.5 for c in corpi)]

    def isole(self, coperti, salto=2):
        return [{"bbox": r, "celle": 100} for r in self.tratti if not any(F.parte_dentro(r, c) > 0.9 for c in coperti)]


def zona(tipo: str, r, testo: str = "") -> dict:
    return {"type": tipo, "bbox": list(r), "content": [{"type": "text", "content": testo}] if testo else ""}


def blocco(tipo: str, *parti) -> dict:
    """Un blocco della lettura: con piu' parti, un'immagine, un grafico o una tabella con cio' che le sta attorno."""
    if len(parti) == 1 and tipo not in ("image", "chart", "table"):
        return zona(tipo, *parti[0])
    dentro = [zona(f"{tipo}_{x[0]}", *x[1:]) for x in parti]
    return {"type": tipo, "bbox": F.unione(x["bbox"] for x in dentro), "content": dentro}


def escono(blocchi, **pagina) -> set:
    """Le zone il cui testo esce dal testo, perche' in una delle immagini salvate si legge."""
    foglio, letta = Pagina(**pagina), {"blocks": blocchi}
    return foglio.testi(letta).mostrati([x["riquadro"] for x in F.figure_della_pagina(foglio, letta)])


def figure(blocchi, **pagina) -> list[tuple]:
    """Le immagini che ne vengono: i pezzi, il riquadro in centesimi, il posto, il nome con la lettera, e se la figura resta divisa."""
    return [(x["pezzi"], [round(100 * v) for v in x["riquadro"]], x["posto"], (x["nome"] or "") + (f" ({x['lettera']})" if x["lettera"] else ""), bool(x["a_pezzi"]))
            for x in F.figure_della_pagina(Pagina(**pagina), {"blocks": blocchi})]


FRASE = "This is a sentence of the page, and it goes on for as long as a line of the text goes, or more."
LUNGA = FRASE + " " + FRASE

# il caso peggiore: un'immagine sola del PDF, tre pezzi che non ne coprono un quarto, un titolo del disegno letto come didascalia, e la
# didascalia vera senza «Fig. N»
INTERA = [0.249, 0.154, 0.751, 0.473]
TRE = [blocco("text", ([0.17, 0.076, 0.80, 0.112], LUNGA)), blocco("chart", ("body", [0.245, 0.169, 0.541, 0.291])),
       blocco("chart", ("caption", [0.571, 0.153, 0.751, 0.173], "Lower load"), ("body", [0.540, 0.173, 0.744, 0.311])),
       blocco("chart", ("body", [0.534, 0.312, 0.748, 0.472]), ("caption", [0.171, 0.488, 0.813, 0.579], LUNGA)), blocco("text", ([0.17, 0.62, 0.75, 0.65], LUNGA))]
visto = figure(TRE, immagini=[INTERA], righe=[(FRASE, 0.17, 0.50), (FRASE, 0.17, 0.09)])
esito("tre pezzi di una sola immagine del PDF sono una figura sola, intera, anche dove nessun pezzo arriva, davanti alla sua didascalia, che non ha un numero",
      visto == [([1, 2, 3], [24, 15, 75, 47], (3, 1), "", False)], visto)
senza = figure(TRE, righe=[(FRASE, 0.17, 0.50), (FRASE, 0.17, 0.09)])
esito("senza l'immagine del PDF i pezzi che si toccano sono la stessa figura", [x[0] for x in senza] == [[1, 2, 3]] and not senza[0][4], senza)

CASI = {
    "aspettano la stessa didascalia, con il titolo di un pannello e due lettere": (
        [blocco("chart", ("caption", [0.08, 0.10, 0.10, 0.12], "a"), ("body", [0.10, 0.12, 0.45, 0.30])),
         blocco("chart", ("caption", [0.52, 0.10, 0.54, 0.12], "b"), ("body", [0.55, 0.12, 0.90, 0.30]), ("caption", [0.10, 0.33, 0.90, 0.36], "Fig. 3. The gel and the salt."))],
        {}, [([0, 1], [8, 10, 90, 30], (1, 2), "Fig. 3", False)]),
    "due figure una sotto l'altra, che si toccano, con due didascalie": (
        [blocco("chart", ("body", [0.10, 0.10, 0.50, 0.30]), ("caption", [0.10, 0.301, 0.50, 0.311], "Fig. 1. The gel.")),
         blocco("chart", ("body", [0.10, 0.312, 0.50, 0.50]), ("caption", [0.10, 0.51, 0.50, 0.53], "Fig. 2. The salt."))],
        {}, [([0], [10, 10, 50, 30], (0, 1), "Fig. 1", False), ([1], [10, 31, 50, 50], (1, 1), "Fig. 2", False)]),
    "due figure nella stessa immagine del PDF, con due didascalie": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.10, 0.33, 0.45, 0.36], "Fig. 1. The gel.")),
         blocco("chart", ("body", [0.55, 0.10, 0.90, 0.30]), ("caption", [0.55, 0.33, 0.90, 0.36], "Fig. 2. The salt."))],
        {"immagini": [[0.10, 0.10, 0.90, 0.31]]}, [([0], [10, 10, 45, 30], (0, 1), "Fig. 1", False), ([1], [55, 10, 90, 30], (1, 1), "Fig. 2", False)]),
    "un pannello letto dopo il testo della colonna accanto, e la didascalia attaccata alla figura dopo": (
        [blocco("chart", ("body", [0.16, 0.07, 0.48, 0.27]), ("caption", [0.29, 0.274, 0.32, 0.29], "(A)")),
         blocco("chart", ("caption", [0.07, 0.312, 0.42, 0.327], "Figure 5. The two samples."), ("body", [0.09, 0.352, 0.48, 0.61]), ("caption", [0.07, 0.62, 0.44, 0.635], "Figure 6. The loss.")),
         blocco("text", ([0.07, 0.65, 0.49, 0.68], LUNGA)), blocco("chart", ("body", [0.49, 0.07, 0.83, 0.27]))],
        {"immagini": [[0.157, 0.068, 0.843, 0.302]]}, [([0, 3], [16, 7, 84, 30], (1, 0), "Figure 5", False), ([1], [9, 35, 48, 61], (1, 2), "Figure 6", False)]),
    "una didascalia di troppo sopra, e nessun pezzo che la aspetta": (
        [blocco("chart", ("caption", [0.07, 0.312, 0.42, 0.327], "Figure 5. The two samples."), ("body", [0.09, 0.352, 0.48, 0.61]), ("caption", [0.07, 0.62, 0.44, 0.635], "Figure 6. The loss."))],
        {}, [([0], [9, 35, 48, 61], (0, 2), "Figure 6", False)]),
    "la didascalia sopra la figura": (
        [blocco("image", ("caption", [0.10, 0.08, 0.90, 0.10], "Figure 7. The plant."), ("body", [0.10, 0.12, 0.50, 0.40])), blocco("image", ("body", [0.505, 0.12, 0.90, 0.40]))],
        {}, [([0, 1], [10, 12, 90, 40], (0, 0), "Figure 7", False)]),
    "un pannello letto come tabella, che porta la didascalia della figura": (
        [blocco("chart", ("caption", [0.20, 0.08, 0.22, 0.10], "A"), ("body", [0.24, 0.08, 0.56, 0.26])),
         blocco("table", ("caption", [0.57, 0.08, 0.59, 0.10], "B"), ("body", [0.60, 0.10, 0.90, 0.24]), ("caption", [0.24, 0.27, 0.82, 0.32], "Figure 3: The sample is the same."))],
        {"immagini": [[0.20, 0.078, 0.90, 0.26]]}, [([0], [20, 8, 90, 26], (1, 2), "Figure 3", False)]),
    "una legenda fra i pannelli, letta come testo, che nel PDF e' disegnata": (
        [blocco("text", ([0.46, 0.25, 0.53, 0.28], "Salt 20% Salt 40% and the rest of the legend of the four curves of the two charts, with the names of the samples and the days of the test")),
         blocco("chart", ("body", [0.14, 0.07, 0.48, 0.25])), blocco("chart", ("body", [0.52, 0.29, 0.86, 0.47]), ("caption", [0.06, 0.48, 0.94, 0.50], "Fig. 10. The effect of the salt."))],
        {"immagini": [[0.143, 0.07, 0.857, 0.469]]}, [([1, 2], [14, 7, 86, 47], (2, 1), "Fig. 10", False)]),
    "una legenda fra due pannelli a tratti, letta come testo breve": (
        [blocco("chart", ("body", [0.10, 0.10, 0.40, 0.30])), blocco("text", ([0.44, 0.18, 0.52, 0.20], "Salt 20%")),
         blocco("chart", ("body", [0.56, 0.10, 0.90, 0.30]), ("caption", [0.10, 0.33, 0.90, 0.36], "Fig. 5. The gel and the salt."))],
        {"righe": [("Salt 20%", 0.44, 0.19)]}, [([0, 2], [10, 10, 90, 30], (2, 1), "Fig. 5", False)]),
    "due icone con una scritta breve in mezzo, e nessuna didascalia": (
        [blocco("image", ("body", [0.10, 0.10, 0.13, 0.12])), blocco("text", ([0.14, 0.10, 0.30, 0.12], "Views: 9 this year")), blocco("image", ("body", [0.10, 0.15, 0.13, 0.17]))],
        {"righe": [("Views: 9 this year", 0.14, 0.11)]}, [([0], [10, 10, 13, 12], (0, 0), "", False), ([2], [10, 15, 13, 17], (2, 0), "", False)]),
    "un paragrafo della pagina fra i pezzi, che un'immagine sola prenderebbe": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.25]), ("caption", [0.10, 0.255, 0.13, 0.27], "(a)")), blocco("aside_text", ([0.10, 0.30, 0.45, 0.40], LUNGA)),
         blocco("chart", ("body", [0.10, 0.45, 0.45, 0.60]), ("caption", [0.10, 0.62, 0.45, 0.65], "Fig. 4. (a) The gel. (b) The salt."))],
        {"righe": [(FRASE[:30], 0.11, 0.35)]}, [([0], [10, 10, 45, 27], (0, 0), "Fig. 4 (a)", True), ([2], [10, 45, 45, 60], (2, 0), "Fig. 4 (b)", True)]),
    "la didascalia di fianco a un pannello, dentro il contorno della sua figura": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.25])), blocco("chart", ("caption", [0.50, 0.12, 0.90, 0.22], "Fig. 6. (a) The gel. (b) The salt."), ("body", [0.10, 0.27, 0.90, 0.50]))],
        {"righe": [(FRASE[:30], 0.52, 0.15)]}, [([0, 1], [10, 10, 90, 50], (1, 0), "Fig. 6", False)]),
    "la didascalia di lato, alla stessa altezza di due pannelli che si toccano, e sotto un'altra figura": (
        [blocco("chart", ("body", [0.30, 0.13, 0.66, 0.28]), ("caption", [0.08, 0.13, 0.26, 0.17], "Fig. 1 The clay: a) one; b) two")), blocco("image", ("body", [0.662, 0.13, 0.91, 0.28])),
         blocco("image", ("body", [0.08, 0.32, 0.49, 0.68]), ("caption", [0.08, 0.70, 0.49, 0.73], "Fig. 2 The three gels."))],
        {}, [([0, 1], [30, 13, 91, 28], (0, 1), "Fig. 1", False), ([2], [8, 32, 49, 68], (2, 1), "Fig. 2", False)]),
    "due figure affiancate con una didascalia sola": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30])), blocco("chart", ("body", [0.46, 0.10, 0.90, 0.30]), ("caption", [0.10, 0.33, 0.90, 0.36], "Fig. 1 The gel. Fig. 2 The salt."))],
        {}, [([0], [10, 10, 45, 30], (1, 1), "Fig. 1", False), ([1], [46, 10, 90, 30], (1, 1), "Fig. 2", False)]),
    "due figure affiancate, una di due pezzi che si toccano, con due didascalie sotto l'ultimo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.28, 0.30])), blocco("chart", ("body", [0.285, 0.10, 0.46, 0.30])),
         blocco("chart", ("body", [0.465, 0.10, 0.82, 0.30]), ("caption", [0.12, 0.32, 0.36, 0.34], "Fig.1 The plant"), ("caption", [0.52, 0.32, 0.78, 0.34], "Fig.2 The axes"))],
        {}, [([0, 1], [10, 10, 46, 30], (2, 1), "Fig.1", False), ([2], [46, 10, 82, 30], (2, 2), "Fig.2", False)]),
    "due figure affiancate, con le due didascalie lette come una": (
        [blocco("chart", ("body", [0.10, 0.10, 0.28, 0.30])), blocco("chart", ("body", [0.285, 0.10, 0.46, 0.30])),
         blocco("chart", ("body", [0.465, 0.10, 0.82, 0.30]), ("caption", [0.12, 0.32, 0.78, 0.34], "Fig.1 The plant Fig.2 The axes"))],
        {"righe": [("Fig.1 The plant", 0.12, 0.33), ("Fig.2 The axes", 0.52, 0.33)]}, [([0, 1], [10, 10, 46, 30], (2, 1), "Fig.1", False), ([2], [46, 10, 82, 30], (2, 1), "Fig.2", False)]),
    "due figure affiancate, con le didascalie lette nell'altro ordine": (
        [blocco("chart", ("body", [0.10, 0.10, 0.46, 0.30])), blocco("chart", ("body", [0.47, 0.10, 0.82, 0.31]), ("caption", [0.52, 0.32, 0.78, 0.34], "Figure 11.15 The axes"), ("caption", [0.12, 0.321, 0.36, 0.341], "Figure 11.14 The plant"))],
        {}, [([0], [10, 10, 46, 30], (1, 2), "Figure 11.14", False), ([1], [47, 10, 82, 31], (1, 1), "Figure 11.15", False)]),
    "due figure affiancate, con le didascalie date come testo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.46, 0.30])), blocco("chart", ("body", [0.47, 0.10, 0.82, 0.30])), blocco("text", ([0.12, 0.32, 0.36, 0.34], "Figure 11.14 The plant")), blocco("text", ([0.52, 0.32, 0.78, 0.34], "Figure 11.15 The axes"))],
        {}, [([0], [10, 10, 46, 30], (2, None), "Figure 11.14", False), ([1], [47, 10, 82, 30], (3, None), "Figure 11.15", False)]),
    "due figure affiancate, una didascalia attaccata al secondo pezzo e l'altra data come testo, con un paragrafo in mezzo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.40, 0.30])), blocco("chart", ("body", [0.55, 0.10, 0.90, 0.30]), ("caption", [0.55, 0.32, 0.90, 0.34], "Figure 11.15 The axes")),
         blocco("text", ([0.10, 0.32, 0.40, 0.34], "Figure 11.14 The plant")), blocco("text", ([0.42, 0.05, 0.53, 0.40], LUNGA))],
        {}, [([0], [10, 10, 40, 30], (2, None), "Figure 11.14", False), ([1], [55, 10, 90, 30], (1, 1), "Figure 11.15", False)]),
    "un pezzo letto con la figura accanto, che ha sotto la didascalia di un'altra": (
        [blocco("chart", ("body", [0.10, 0.10, 0.30, 0.30])), blocco("chart", ("body", [0.60, 0.10, 0.90, 0.30]), ("caption", [0.60, 0.32, 0.90, 0.34], "Figure 11.15 The axes")),
         blocco("chart", ("body", [0.35, 0.10, 0.55, 0.30]), ("caption", [0.10, 0.32, 0.55, 0.34], "Figure 11.14 The plant"))],
        {}, [([0, 2], [10, 10, 55, 30], (2, 1), "Figure 11.14", False), ([1], [60, 10, 90, 30], (1, 1), "Figure 11.15", False)]),
    "un pannello letto con la figura accanto, che ha la didascalia tutta dalla sua parte, e sotto l'altro pannello": (
        [blocco("chart", ("body", [0.08, 0.07, 0.47, 0.31])), blocco("chart", ("body", [0.53, 0.07, 0.92, 0.31]), ("caption", [0.59, 0.315, 0.86, 0.33], "Fig. 14. The uptake and the air.")),
         blocco("chart", ("body", [0.08, 0.33, 0.47, 0.58]), ("caption", [0.06, 0.59, 0.48, 0.62], "Fig. 12. The uptake: a) hot water; b) cold water."))],
        {}, [([0, 2], [8, 7, 47, 58], (2, 1), "Fig. 12", False), ([1], [53, 7, 92, 31], (1, 1), "Fig. 14", False)]),
    "lo stesso a destra, dove la didascalia accanto potrebbe essere di tutti e due, e il PDF ha i due pannelli in un'immagine sola": (
        [blocco("chart", ("body", [0.08, 0.07, 0.47, 0.31])), blocco("chart", ("body", [0.53, 0.07, 0.92, 0.31]), ("caption", [0.08, 0.315, 0.35, 0.33], "Fig. 14. The uptake and the air.")),
         blocco("chart", ("body", [0.53, 0.33, 0.92, 0.58]), ("caption", [0.52, 0.59, 0.94, 0.62], "Fig. 15. The uptake: a) hot water; b) cold water."))],
        {"immagini": [[0.525, 0.065, 0.925, 0.585]]}, [([0], [8, 7, 47, 31], (1, 1), "Fig. 14", False), ([1, 2], [52, 6, 92, 58], (2, 1), "Fig. 15", False)]),
    "una figura con un pannello alto a sinistra e la didascalia di fianco, sotto gli altri, e un'altra figura sotto": (
        [blocco("chart", ("body", [0.08, 0.07, 0.40, 0.50])), blocco("chart", ("body", [0.45, 0.07, 0.92, 0.30]), ("caption", [0.45, 0.33, 0.92, 0.48], "Fig. 3. The uptake: a) hot water; b) cold water.")),
         blocco("chart", ("body", [0.08, 0.55, 0.40, 0.80]), ("caption", [0.08, 0.82, 0.40, 0.84], "Fig. 4. The rest."))],
        {}, [([0, 1], [8, 7, 92, 50], (1, 1), "Fig. 3", False), ([2], [8, 55, 40, 80], (2, 1), "Fig. 4", False)]),
    "due figure affiancate di due pezzi ognuna, lette riga per riga, con le didascalie sotto gli ultimi due": (
        [blocco("image", ("body", [0.25, 0.10, 0.52, 0.22])), blocco("image", ("body", [0.62, 0.10, 0.88, 0.22])), blocco("chart", ("body", [0.24, 0.24, 0.54, 0.44]), ("caption", [0.22, 0.46, 0.53, 0.50], "Figure 7.3 The plant")),
         blocco("chart", ("body", [0.60, 0.24, 0.90, 0.44]), ("caption", [0.60, 0.46, 0.90, 0.50], "Figure 7.4 The axes"))],
        {}, [([0, 2], [24, 10, 54, 44], (2, 1), "Figure 7.3", False), ([1, 3], [60, 10, 90, 44], (3, 1), "Figure 7.4", False)]),
    "due figure affiancate di tre pezzi ognuna, lette riga per riga, con le didascalie ad altezze diverse": (
        [blocco("chart", ("body", [0.10, 0.05, 0.45, 0.17])), blocco("chart", ("body", [0.55, 0.05, 0.90, 0.17])), blocco("chart", ("body", [0.10, 0.19, 0.45, 0.31])), blocco("chart", ("body", [0.55, 0.19, 0.90, 0.31])),
         blocco("chart", ("body", [0.10, 0.33, 0.45, 0.45]), ("caption", [0.10, 0.46, 0.45, 0.49], "Figure 7.3 The plant")), blocco("chart", ("body", [0.55, 0.33, 0.90, 0.55]), ("caption", [0.55, 0.56, 0.90, 0.59], "Figure 7.4 The axes"))],
        {}, [([0, 2, 4], [10, 5, 45, 45], (4, 1), "Figure 7.3", False), ([1, 3, 5], [55, 5, 90, 55], (5, 1), "Figure 7.4", False)]),
    "una figura larga con la didascalia solo sotto il primo pezzo, e un'altra figura sotto il secondo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30])), blocco("chart", ("body", [0.55, 0.10, 0.90, 0.30]), ("caption", [0.10, 0.31, 0.40, 0.33], "Figure 7.3 The plant")),
         blocco("chart", ("body", [0.55, 0.36, 0.90, 0.56]), ("caption", [0.55, 0.57, 0.90, 0.59], "Figure 7.4 The axes"))],
        {}, [([0, 1], [10, 10, 90, 30], (1, 1), "Figure 7.3", False), ([2], [55, 36, 90, 56], (2, 1), "Figure 7.4", False)]),
    "un pezzo sopra la didascalia di un disegno che le sta sotto": (
        [blocco("chart", ("body", [0.10, 0.05, 0.45, 0.17])), blocco("chart", ("body", [0.55, 0.05, 0.90, 0.17])), blocco("chart", ("body", [0.10, 0.19, 0.45, 0.40]), ("caption", [0.10, 0.41, 0.45, 0.43], "Figure 7.3 The plant")),
         blocco("chart", ("caption", [0.55, 0.19, 0.90, 0.21], "Figure 7.4 The axes"), ("body", [0.55, 0.22, 0.90, 0.40]))],
        {}, [([0], [10, 5, 45, 17], (0, 0), "Figure 7.3 (a)", True), ([1], [55, 5, 90, 17], (1, 0), "Figure 7.3 (b)", True), ([2], [10, 19, 45, 40], (2, 0), "Figure 7.3 (c)", True), ([3], [55, 22, 90, 40], (3, 0), "Figure 7.4", False)]),
    "un pezzo sopra un'altra figura, con un paragrafo in mezzo": (
        [blocco("chart", ("body", [0.10, 0.05, 0.45, 0.20])), blocco("chart", ("body", [0.55, 0.05, 0.90, 0.25]), ("caption", [0.55, 0.26, 0.90, 0.28], "Figure 7.3 The plant")), blocco("text", ([0.10, 0.22, 0.45, 0.40], LUNGA)),
         blocco("chart", ("body", [0.10, 0.42, 0.45, 0.60]), ("caption", [0.10, 0.61, 0.45, 0.63], "Figure 7.4 The axes"))],
        {}, [([0], [10, 5, 45, 20], (0, 0), "Figure 7.3 (a)", True), ([1], [55, 5, 90, 25], (1, 0), "Figure 7.3 (b)", True), ([3], [10, 42, 45, 60], (3, 1), "Figure 7.4", False)]),
    "un pezzo sopra un'altra figura, e sopra la sua didascalia, che sta sotto tutto": (
        [blocco("chart", ("body", [0.10, 0.05, 0.45, 0.17])), blocco("chart", ("body", [0.55, 0.05, 0.90, 0.40]), ("caption", [0.10, 0.42, 0.90, 0.45], "Figure 7.3 The plant")),
         blocco("chart", ("body", [0.10, 0.19, 0.45, 0.32]), ("caption", [0.10, 0.33, 0.45, 0.35], "Figure 7.4 The axes"))],
        {}, [([0], [10, 5, 45, 17], (0, 0), "Figure 7.3 (a)", True), ([1], [55, 5, 90, 40], (1, 0), "Figure 7.3 (b)", True), ([2], [10, 19, 45, 32], (2, 1), "Figure 7.4", False)]),
    "due figure affiancate, con un testo letto fra l'una e l'altra": (
        [blocco("chart", ("body", [0.10, 0.10, 0.46, 0.30])), blocco("text", ([0.10, 0.60, 0.90, 0.70], LUNGA)),
         blocco("chart", ("body", [0.465, 0.10, 0.82, 0.30]), ("caption", [0.12, 0.32, 0.78, 0.34], "Fig.1 The plant Fig.2 The axes"))],
        {"righe": [("Fig.1 The plant", 0.12, 0.33), ("Fig.2 The axes", 0.52, 0.33)]}, [([0], [10, 10, 46, 30], (2, 1), "Fig.1", False), ([2], [46, 10, 82, 30], (2, 1), "Fig.2", False)]),
    "due figure affiancate che la lettura ha visto come un pezzo solo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.82, 0.30]), ("caption", [0.12, 0.32, 0.36, 0.34], "Fig.1 The plant"), ("caption", [0.52, 0.32, 0.78, 0.34], "Fig.2 The axes"))],
        {}, [([0], [10, 10, 82, 30], (0, 1), "Fig.1, Fig.2", False)]),
    "una figura di due pezzi, con un rimando alla figura dopo nella didascalia": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30])), blocco("chart", ("body", [0.455, 0.10, 0.82, 0.30]), ("caption", [0.12, 0.32, 0.78, 0.34], "Fig.1 The plant, as Fig.2 of it"))],
        {"righe": [("Fig.1 The plant, as Fig.2 of it", 0.12, 0.33)]}, [([0, 1], [10, 10, 82, 30], (1, 1), "Fig.1", False)]),
    "due figure con didascalie di serie diverse, una sotto l'altra": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.30]), ("caption", [0.10, 0.31, 0.50, 0.33], "Scheme 1. The plant")), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55]), ("caption", [0.10, 0.56, 0.50, 0.58], "Fig. 1. The gel")),
         blocco("image", ("body", [0.55, 0.10, 0.90, 0.30]), ("caption", [0.55, 0.31, 0.90, 0.33], "Fig. S1. The salt")), blocco("image", ("body", [0.55, 0.35, 0.90, 0.55]), ("caption", [0.55, 0.56, 0.90, 0.58], "Extended Data Fig. 1 | The rest"))],
        {}, [([0], [10, 10, 50, 30], (0, 1), "Scheme 1", False), ([1], [10, 35, 50, 55], (1, 1), "Fig. 1", False), ([2], [55, 10, 90, 30], (2, 1), "Fig. S1", False), ([3], [55, 35, 90, 55], (3, 1), "Extended Data Fig. 1", False)]),
    "due figure accanto, con lo stesso numero in due serie diverse": (
        [blocco("image", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.10, 0.31, 0.45, 0.33], "Scheme 1. The plant")), blocco("image", ("body", [0.46, 0.10, 0.90, 0.30]), ("caption", [0.46, 0.31, 0.90, 0.33], "Fig. 1. The gel"))],
        {}, [([0], [10, 10, 45, 30], (0, 1), "Scheme 1", False), ([1], [46, 10, 90, 30], (1, 1), "Fig. 1", False)]),
    "una figura con una didascalia senza numero, e quella dopo": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.30]), ("caption", [0.10, 0.31, 0.50, 0.33], "The plant, on its first day.")), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55]), ("caption", [0.10, 0.56, 0.50, 0.58], "Fig. 2. The gel."))],
        {}, [([0], [10, 10, 50, 30], (0, 1), "", False), ([1], [10, 35, 50, 55], (1, 1), "Fig. 2", False)]),
    "i disegni di due problemi, letti di seguito, con il testo in mezzo": (
        [blocco("image", ("body", [0.10, 0.10, 0.30, 0.20])), blocco("image", ("body", [0.55, 0.30, 0.80, 0.42])), blocco("text", ([0.10, 0.22, 0.48, 0.60], LUNGA)), blocco("text", ([0.52, 0.10, 0.90, 0.28], LUNGA))],
        {}, [([0], [10, 10, 30, 20], (0, 0), "", False), ([1], [55, 30, 80, 42], (1, 0), "", False)]),
    "tre pannelli in fila sotto un problema, senza didascalia, con le lettere date come testo": (
        [blocco("text", ([0.10, 0.02, 0.90, 0.09], LUNGA)), blocco("image", ("body", [0.10, 0.10, 0.30, 0.20])), blocco("text", ([0.18, 0.21, 0.21, 0.225], "(a)")), blocco("image", ("body", [0.36, 0.11, 0.56, 0.20])),
         blocco("text", ([0.44, 0.21, 0.47, 0.225], "(b)")), blocco("image", ("body", [0.62, 0.10, 0.88, 0.19])), blocco("text", ([0.72, 0.21, 0.75, 0.225], "(c)")), blocco("text", ([0.10, 0.25, 0.90, 0.40], LUNGA))],
        {}, [([1, 3, 5], [10, 10, 88, 22], (1, 0), "", False)]),
    "quattro pannelli su due righe, in una colonna di due": (
        [blocco("text", ([0.08, 0.09, 0.47, 0.58], LUNGA)), blocco("image", ("body", [0.14, 0.60, 0.27, 0.73]), ("caption", [0.20, 0.735, 0.22, 0.75], "(a)")), blocco("image", ("body", [0.30, 0.60, 0.43, 0.73]), ("caption", [0.36, 0.735, 0.38, 0.75], "(b)")),
         blocco("image", ("body", [0.14, 0.76, 0.26, 0.88]), ("caption", [0.20, 0.885, 0.22, 0.90], "(c)")), blocco("image", ("body", [0.33, 0.76, 0.44, 0.88]), ("caption", [0.38, 0.885, 0.40, 0.90], "(d)")), blocco("text", ([0.49, 0.09, 0.88, 0.90], LUNGA))],
        {}, [([1, 2, 3, 4], [14, 60, 44, 90], (1, 0), "", False)]),
    "gli stessi, con una lettera letta con il disegno sotto, e una riga del testo attaccata all'ultimo": (
        [blocco("text", ([0.52, 0.05, 0.92, 0.14], LUNGA)), blocco("image", ("body", [0.58, 0.15, 0.72, 0.29])), blocco("image", ("body", [0.76, 0.15, 0.90, 0.29]), ("caption", [0.80, 0.30, 0.82, 0.315], "(b)")),
         blocco("image", ("caption", [0.62, 0.305, 0.64, 0.319], "(a)"), ("body", [0.58, 0.336, 0.72, 0.48]), ("caption", [0.62, 0.49, 0.64, 0.503], "(c)")),
         blocco("image", ("body", [0.76, 0.336, 0.90, 0.48]), ("caption", [0.80, 0.49, 0.82, 0.503], "(d)"), ("caption", [0.56, 0.513, 0.92, 0.59], FRASE))],
        {"righe": [(FRASE[:36], 0.54, 0.07), (FRASE[:36], 0.54, 0.09), (FRASE[:34], 0.57, 0.53), (FRASE[34:60], 0.57, 0.55)]}, [([1, 2, 3, 4], [58, 15, 90, 50], (4, 2), "", False)]),
    "due figure di due pannelli, tutte e due con «(a)» e «(b)»": (
        [blocco("text", ([0.08, 0.09, 0.47, 0.58], LUNGA)), blocco("image", ("body", [0.14, 0.60, 0.27, 0.70]), ("caption", [0.20, 0.705, 0.22, 0.72], "(a)")), blocco("image", ("body", [0.30, 0.60, 0.43, 0.70]), ("caption", [0.36, 0.705, 0.38, 0.72], "(b)")),
         blocco("image", ("body", [0.14, 0.76, 0.27, 0.88]), ("caption", [0.20, 0.885, 0.22, 0.90], "(a)")), blocco("image", ("body", [0.30, 0.76, 0.43, 0.88]), ("caption", [0.36, 0.885, 0.38, 0.90], "(b)"))],
        {}, [([1, 2], [14, 60, 43, 72], (1, 0), "", False), ([3, 4], [14, 76, 43, 90], (3, 0), "", False)]),
    "due pannelli lontani, ognuno con la sua frase sotto, che comincia con la lettera": (
        [blocco("chart", ("body", [0.10, 0.10, 0.42, 0.30]), ("caption", [0.10, 0.31, 0.42, 0.33], "(a) The gel before the salt was added.")),
         blocco("chart", ("body", [0.55, 0.10, 0.90, 0.30]), ("caption", [0.55, 0.31, 0.90, 0.33], "(b) The gel after the salt was added."), ("caption", [0.10, 0.36, 0.90, 0.38], "Fig. 3. The gel and the salt."))],
        {}, [([0, 1], [10, 10, 90, 30], (1, 2), "Fig. 3", False)]),
    "una frase che cita un'altra figura, e una parola che finisce come «plate»": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.25]), ("caption", [0.10, 0.26, 0.50, 0.28], "The same sample as in Fig. 3, after one week of washing.")),
         blocco("image", ("body", [0.10, 0.40, 0.50, 0.55]), ("caption", [0.10, 0.56, 0.50, 0.58], "The membrane made on template 2, after one week of washing."))],
        {}, [([0], [10, 10, 50, 25], (0, 1), "", False), ([1], [10, 40, 50, 55], (1, 1), "", False)]),
    "una legatura spostata in testa alla didascalia": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.25]), ("caption", [0.10, 0.26, 0.50, 0.28], "fiFigure 2. The uptake, de ned as the mass of the water."))], {}, [([0], [10, 10, 50, 25], (0, 1), "Figure 2", False)]),
    "una didascalia che ne cita un'altra in testa a una frase": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30])), blocco("chart", ("body", [0.46, 0.10, 0.85, 0.30]), ("caption", [0.10, 0.32, 0.85, 0.36], "Fig. 3. The gel before the test. Fig. 4 shows the same gel after it."))],
        {"righe": [("Fig. 3. The gel before the test.", 0.11, 0.33), ("Fig. 4 shows the same gel after it.", 0.11, 0.35)]}, [([0, 1], [10, 10, 85, 30], (1, 1), "Fig. 3", False)]),
    "due didascalie in una con i numeri romani": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.10, 0.32, 0.45, 0.36], "Scheme I. The gel. Scheme II. The salt."))], {}, [([0], [10, 10, 45, 30], (0, 1), "Scheme I", False)]),
    "due figure una sotto l'altra, con la prima didascalia rientrata, data come testo e letta per ultima": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.30])), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55]), ("caption", [0.10, 0.56, 0.50, 0.58], "Figure 2. The gel in the column after the wash.")),
         blocco("text", ([0.20, 0.31, 0.40, 0.33], "Figure 1. The plant."))],
        {}, [([0], [10, 10, 50, 30], (2, None), "Figure 1", False), ([1], [10, 35, 50, 55], (1, 1), "Figure 2", False)]),
    "due foto che si toccano, nella stessa immagine del PDF, ognuna con una didascalia senza numero": (
        [blocco("image", ("body", [0.10, 0.10, 0.49, 0.30]), ("caption", [0.10, 0.31, 0.49, 0.33], "The plant, on its first day of work.")),
         blocco("image", ("body", [0.50, 0.10, 0.89, 0.30]), ("caption", [0.50, 0.31, 0.89, 0.33], "The gel, after a week in the water."))],
        {"immagini": [[0.10, 0.10, 0.89, 0.301]]}, [([0], [10, 10, 49, 30], (0, 1), "", False), ([1], [50, 10, 89, 30], (1, 1), "", False)]),
    "una tabella con il numero romano fra due disegni": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.25])), blocco("table", ("caption", [0.10, 0.27, 0.50, 0.29], "TABLE II. The properties of the samples"), ("body", [0.10, 0.30, 0.50, 0.40])),
         blocco("image", ("body", [0.10, 0.42, 0.50, 0.60]), ("caption", [0.10, 0.61, 0.50, 0.63], "FIG. 2. The gel."))],
        {}, [([0], [10, 10, 50, 25], (0, 0), "", False), ([2], [10, 42, 50, 60], (2, 1), "FIG. 2", False)]),
    "un disegno senza didascalia sotto quella di un altro": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.30])), blocco("text", ([0.10, 0.31, 0.50, 0.33], "Fig. 1. The gel.")), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55]))],
        {}, [([0], [10, 10, 50, 30], (1, None), "Fig. 1", False), ([2], [10, 35, 50, 55], (2, 0), "", False)]),
    "gli stessi, con la didascalia letta dopo tutti e due": (
        [blocco("image", ("body", [0.10, 0.10, 0.50, 0.30])), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55])), blocco("text", ([0.10, 0.31, 0.50, 0.33], "Fig. 1. The gel."))],
        {}, [([0], [10, 10, 50, 30], (2, None), "Fig. 1", False), ([1], [10, 35, 50, 55], (1, 0), "", False)]),
    "e con la didascalia letta prima": (
        [blocco("text", ([0.10, 0.31, 0.50, 0.33], "Fig. 1. The gel.")), blocco("image", ("body", [0.10, 0.10, 0.50, 0.30])), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55]))],
        {}, [([1], [10, 10, 50, 30], (0, None), "Fig. 1", False), ([2], [10, 35, 50, 55], (2, 0), "", False)]),
    "due pannelli con sotto una didascalia larga, letta prima di loro": (
        [blocco("text", ([0.10, 0.31, 0.90, 0.33], "Fig. 1. The gel, before and after the wash.")), blocco("image", ("body", [0.10, 0.10, 0.47, 0.30])), blocco("image", ("body", [0.53, 0.10, 0.90, 0.30]))],
        {}, [([1, 2], [10, 10, 90, 30], (0, None), "Fig. 1", False)]),
    "due figure con le didascalie sopra, date come testo": (
        [blocco("text", ([0.10, 0.07, 0.50, 0.09], "Fig. 1. The gel.")), blocco("image", ("body", [0.10, 0.10, 0.50, 0.30])), blocco("text", ([0.10, 0.32, 0.50, 0.34], "Fig. 2. The salt.")), blocco("image", ("body", [0.10, 0.35, 0.50, 0.55]))],
        {}, [([1], [10, 10, 50, 30], (0, None), "Fig. 1", False), ([3], [10, 35, 50, 55], (2, None), "Fig. 2", False)]),
    "due disegni affiancati, con una riga del testo attaccata al secondo": (
        [blocco("text", ([0.08, 0.10, 0.47, 0.45], LUNGA)), blocco("image", ("body", [0.08, 0.48, 0.26, 0.61])), blocco("chart", ("body", [0.29, 0.51, 0.47, 0.61]), ("caption", [0.12, 0.62, 0.47, 0.70], FRASE)), blocco("text", ([0.49, 0.10, 0.88, 0.90], LUNGA))],
        {"righe": [(FRASE[:36], 0.09, 0.12), (FRASE[:36], 0.09, 0.14), (FRASE[:34], 0.13, 0.64), (FRASE[34:60], 0.13, 0.66)]}, [([1, 2], [8, 48, 47, 61], (2, 1), "", False)]),
    "quattro pannelli larghi quanto due colonne, con una legenda data come testo fra le due righe": (
        [blocco("chart", ("caption", [0.10, 0.08, 0.12, 0.095], "(a)"), ("body", [0.10, 0.10, 0.45, 0.20])), blocco("chart", ("caption", [0.53, 0.08, 0.55, 0.095], "(b)"), ("body", [0.53, 0.10, 0.88, 0.20])), blocco("text", ([0.45, 0.215, 0.53, 0.23], "Salt 20%")),
         blocco("chart", ("caption", [0.10, 0.24, 0.12, 0.255], "(c)"), ("body", [0.10, 0.26, 0.45, 0.36])), blocco("chart", ("caption", [0.53, 0.24, 0.55, 0.255], "(d)"), ("body", [0.53, 0.26, 0.88, 0.36]), ("caption", [0.10, 0.38, 0.60, 0.40], "Fig. 1. The four gels.")),
         blocco("text", ([0.08, 0.45, 0.47, 0.80], LUNGA)), blocco("text", ([0.51, 0.45, 0.90, 0.80], LUNGA))],
        {}, [([0, 1, 3, 4], [10, 8, 88, 36], (4, 2), "Fig. 1", False)]),
    "gli stessi senza lettere, con la legenda scritta in piccolo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.20])), blocco("chart", ("body", [0.53, 0.10, 0.88, 0.20])), blocco("text", ([0.45, 0.215, 0.53, 0.23], "Salt 20%")),
         blocco("chart", ("body", [0.10, 0.26, 0.45, 0.36])), blocco("chart", ("body", [0.53, 0.26, 0.88, 0.36]), ("caption", [0.10, 0.38, 0.60, 0.40], "Fig. 1. The four gels.")),
         blocco("text", ([0.08, 0.45, 0.47, 0.80], LUNGA)), blocco("text", ([0.51, 0.45, 0.90, 0.80], LUNGA))],
        {"righe": [("Salt 20%", 0.45, 0.222, "Sans", 7), (FRASE[:36], 0.09, 0.47), (FRASE[:36], 0.09, 0.49)]}, [([0, 1, 3, 4], [10, 10, 88, 36], (4, 1), "Fig. 1", False)]),
    "due pannelli in due colonne, con le lettere e la didascalia, breve, date come testo": (
        [blocco("text", ([0.10, 0.08, 0.12, 0.095], "(a)")), blocco("chart", ("body", [0.10, 0.10, 0.45, 0.20])), blocco("text", ([0.53, 0.08, 0.55, 0.095], "(b)")), blocco("chart", ("body", [0.53, 0.10, 0.88, 0.20])),
         blocco("text", ([0.10, 0.215, 0.35, 0.23], "Fig. 1. The gels.")), blocco("text", ([0.08, 0.45, 0.47, 0.80], LUNGA)), blocco("text", ([0.51, 0.45, 0.90, 0.80], LUNGA))],
        {}, [([1, 3], [10, 8, 88, 20], (4, None), "Fig. 1", False)]),
    "due pannelli con le lettere di seguito, e un paragrafo che un'immagine sola prenderebbe": (
        [blocco("chart", ("caption", [0.10, 0.08, 0.12, 0.095], "(a)"), ("body", [0.10, 0.10, 0.45, 0.20])), blocco("chart", ("caption", [0.10, 0.28, 0.12, 0.295], "(b)"), ("body", [0.10, 0.295, 0.45, 0.40]), ("caption", [0.10, 0.42, 0.45, 0.44], "Fig. 1. The gels.")),
         blocco("text", ([0.10, 0.21, 0.45, 0.27], LUNGA))],
        {}, [([0], [10, 8, 45, 20], (0, 1), "Fig. 1 (a)", True), ([1], [10, 28, 45, 40], (1, 1), "Fig. 1 (b)", True)]),
    "gli stessi, con una scritta breve letta fra l'uno e l'altro": (
        [blocco("chart", ("caption", [0.10, 0.08, 0.12, 0.095], "(a)"), ("body", [0.10, 0.10, 0.45, 0.20])), blocco("text", ([0.46, 0.15, 0.52, 0.165], "Salt 20%")),
         blocco("chart", ("caption", [0.10, 0.28, 0.12, 0.295], "(b)"), ("body", [0.10, 0.295, 0.45, 0.40]), ("caption", [0.10, 0.42, 0.45, 0.44], "Fig. 1. The gels.")), blocco("text", ([0.10, 0.21, 0.45, 0.27], LUNGA))],
        {}, [([0], [10, 8, 45, 20], (0, 1), "Fig. 1 (a)", True), ([2], [10, 28, 45, 40], (2, 1), "Fig. 1 (b)", True)]),
    "due foto con un paragrafo in mezzo, di cui la lettura ha visto la meta' bassa": (
        [blocco("image", ("body", [0.10, 0.20, 0.45, 0.30])), blocco("image", ("body", [0.10, 0.50, 0.45, 0.60]), ("caption", [0.10, 0.62, 0.45, 0.64], "Fig. 2. The gels.")), blocco("text", ([0.10, 0.31, 0.45, 0.39], LUNGA))],
        {"immagini": [[0.10, 0.10, 0.45, 0.30], [0.10, 0.40, 0.45, 0.60]]}, [([0], [10, 10, 45, 30], (0, 0), "Fig. 2 (a)", True), ([1], [10, 40, 45, 60], (1, 0), "Fig. 2 (b)", True)]),
    "due disegni con le lettere, uno sotto l'altro, con in mezzo un'altra scritta": (
        [blocco("text", ([0.08, 0.09, 0.47, 0.40], LUNGA)), blocco("image", ("body", [0.14, 0.50, 0.40, 0.60]), ("caption", [0.25, 0.605, 0.27, 0.62], "(a)")), blocco("text", ([0.14, 0.63, 0.40, 0.645], "Problem 5")),
         blocco("image", ("body", [0.14, 0.66, 0.40, 0.76]), ("caption", [0.25, 0.765, 0.27, 0.78], "(b)")), blocco("text", ([0.49, 0.09, 0.88, 0.90], LUNGA))],
        {}, [([1], [14, 50, 40, 62], (1, 0), "", False), ([3], [14, 66, 40, 78], (3, 0), "", False)]),
    "due casi affiancati in una colonna di due, con i titoli attaccati al primo": (
        [blocco("text", ([0.08, 0.62, 0.47, 0.77], LUNGA)), blocco("image", ("caption", [0.06, 0.786, 0.20, 0.80], "Case 1: slow"), ("caption", [0.30, 0.787, 0.45, 0.801], "Case 2: fast"), ("body", [0.06, 0.806, 0.26, 0.91])), blocco("image", ("body", [0.30, 0.806, 0.47, 0.91])),
         blocco("text", ([0.49, 0.10, 0.88, 0.90], LUNGA))],
        {}, [([1, 2], [6, 79, 47, 91], (1, 0), "", False)]),
    "due disegni alla stessa altezza, uno per colonna": (
        [blocco("image", ("body", [0.10, 0.10, 0.44, 0.20])), blocco("image", ("body", [0.52, 0.10, 0.88, 0.20])), blocco("text", ([0.10, 0.22, 0.48, 0.60], LUNGA)), blocco("text", ([0.52, 0.22, 0.90, 0.60], LUNGA)), blocco("text", ([0.10, 0.70, 0.90, 0.72], FRASE))],
        {}, [([0], [10, 10, 44, 20], (0, 0), "", False), ([1], [52, 10, 88, 20], (1, 0), "", False)]),
    "due disegni nella stessa colonna, uno sotto l'altro": (
        [blocco("text", ([0.10, 0.02, 0.90, 0.09], LUNGA)), blocco("image", ("body", [0.10, 0.10, 0.50, 0.20])), blocco("image", ("body", [0.10, 0.24, 0.50, 0.34]))],
        {}, [([1], [10, 10, 50, 20], (1, 0), "", False), ([2], [10, 24, 50, 34], (2, 0), "", False)]),
    "due disegni nella stessa colonna, uno piu' a destra e piu' in basso": (
        [blocco("text", ([0.10, 0.02, 0.90, 0.09], LUNGA)), blocco("image", ("body", [0.10, 0.10, 0.45, 0.20])), blocco("image", ("body", [0.50, 0.23, 0.85, 0.33]))],
        {}, [([1], [10, 10, 45, 20], (1, 0), "", False), ([2], [50, 23, 85, 33], (2, 0), "", False)]),
    "uno schema e i due particolari a cui porta una freccia": (
        [blocco("image", ("body", [0.20, 0.10, 0.60, 0.20])), blocco("image", ("body", [0.10, 0.30, 0.40, 0.50])), blocco("image", ("body", [0.50, 0.30, 0.80, 0.50])), blocco("text", ([0.10, 0.60, 0.90, 0.80], LUNGA))],
        {"tratti": [[0.25, 0.18, 0.55, 0.32]]}, [([0, 1, 2], [10, 10, 80, 50], (0, 0), "", False)]),
    "due grafici senza didascalia, con un paragrafo in mezzo": (
        [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.25])), blocco("chart", ("body", [0.10, 0.45, 0.45, 0.60])), blocco("text", ([0.10, 0.28, 0.45, 0.42], LUNGA))],
        {}, [([0], [10, 10, 45, 25], (0, 0), "", False), ([1], [10, 45, 45, 60], (1, 0), "", False)]),
    "la didascalia data come testo, e una frase che comincia come lei": (
        [blocco("image", ("body", [0.10, 0.10, 0.45, 0.30])), blocco("text", ([0.10, 0.31, 0.45, 0.33], "Fig. 8. The film after a day.")),
         blocco("image", ("body", [0.55, 0.10, 0.90, 0.30])), blocco("text", ([0.55, 0.31, 0.90, 0.33], "Fig. 8 shows the film after a day."))],
        {}, [([0], [10, 10, 45, 30], (1, None), "Fig. 8", False), ([2], [55, 10, 90, 30], (2, 0), "", False)]),
    "una scansione: l'immagine grande quanto la pagina non dice niente": (
        [blocco("image", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.10, 0.31, 0.45, 0.33], "Fig. 1. The gel.")), blocco("image", ("body", [0.55, 0.60, 0.90, 0.80]), ("caption", [0.55, 0.81, 0.90, 0.83], "Fig. 2. The salt."))],
        {"immagini": []}, [([0], [10, 10, 45, 30], (0, 1), "Fig. 1", False), ([1], [55, 60, 90, 80], (1, 1), "Fig. 2", False)])}
storti = {}
for nome, (blocchi, pagina, atteso) in CASI.items():
    visto = figure(blocchi, **pagina)
    if visto != atteso:
        storti[nome] = (visto, atteso)
esito("i pezzi della lettura diventano le figure stampate: " + "; ".join(CASI), not storti, storti)

DOPO_IL_NUMERO = ("Fig. 3. The gel", "Fig. 3 The gel", "Fig. 3 – The gel", "Fig. 3 - The gel", "Fig. 3—The gel", "**Figure 3** The gel", "Figure 3 a) The gel", "Scheme II. The gel", "Figura 3 – Il gel", "Fig. 3 (color online) The gel")
nomi_ = [figure([blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30])), blocco("text", ([0.10, 0.32, 0.45, 0.34], x))])[0][3] for x in (*DOPO_IL_NUMERO, "Fig. 3 shows the gel", "Figure I see")]
esito("una didascalia data come testo, comunque scriva il suo numero, da' il nome alla figura; una frase che comincia come lei no",
      nomi_ == ["Fig. 3"] * 5 + ["Figure 3"] * 2 + ["Scheme II", "Figura 3", "Fig. 3", "", ""], nomi_)
NUMERI = {"Figure 4S.1 The gel": "Figure 4S.1", "Figure S1. The gel": "Figure S1", "Figure C.1 The gel": "Figure C.1", "Figure A-3 The gel": "Figure A-3", "Fig. 12b The gel": "Fig. 12b", "Fig.1The gel": "Fig.1"}
visti = {x: F.nome_di_figura(x) if F.figura_annunciata(x) in F.figure_nominate(F.nome_di_figura(x)) else "non e' quella annunciata" for x in NUMERI}
esito("il numero di una figura puo' avere una lettera prima, in mezzo o dopo", visti == NUMERI and F.figura_annunciata("Figure 4S.1 depicts the gel") is None, visti)
STACCATI = {("F I G U R E 1 The gel", "FIGURE 1 The gel"): "FIGURE 1 The gel", ("FIGU RE 1 0. The gel", "FIGURE 10. The gel"): "FIGURE 10. The gel", ("**F I G U R E 3** The gel", ""): "**FIGURE 3** The gel", ("F I G U R E S 1 The gel", "FIGURE S1 The gel"): "FIGURE S1 The gel",
            ("F I G U R E 1 2 wt%", "FIGURE 1 2 wt%"): "FIGURE 1 2 wt%", ("S C H E M E 2.1 The gel", ""): "SCHEME 2.1 The gel", ("FIGURE 1 0 of them", "FIGURE 1 0 of them"): "FIGURE 1 0 of them", ("Figure S3 The gel", ""): "Figure S3 The gel", ("The figure 1", ""): "The figure 1", ("", ""): "",
            ("F I G U R E 2 . 1 The gel", "FIGURE 2.1 The gel"): "FIGURE 2.1 The gel", ("T A B L E 2 . 1 0 The loads", "TABLE 2.10 The loads"): "TABLE 2.10 The loads", ("F I G U R E 2-1 The gel", ""): "FIGURE 2-1 The gel",
            ("F I G U R E 1 . 2 wt% of gel", "FIGURE 1. 2 wt% of gel"): "FIGURE 1. 2 wt% of gel", ("F I G U R E 2 . 1 The gel", ""): "F I G U R E 2 . 1 The gel",
            ("F I G U R E 1. 2D map of the gel", ""): "FIGURE 1. 2D map of the gel", ("F I G U R E 1 – 3D map of the gel", ""): "FIGURE 1 – 3D map of the gel"}
visti = {x: F.nome_di_seguito(*x) for x in STACCATI}
esito("un nome a lettere staccate si scrive di seguito, con le cifre che il PDF gli da', anche dopo il punto del capitolo; dove il PDF non dice di chi e' il punto, e in ogni altro testo, resta com'e'", visti == STACCATI, {x: v for x, v in visti.items() if v != STACCATI[x]})


def a_lettere_larghe(nome: str, resto: str, spazi: bool) -> types.SimpleNamespace:
    """Una riga che comincia con un nome a lettere larghe, con lo strato di testo che fra le sue lettere scrive uno spazio, o no."""
    pg, x = types.SimpleNamespace(ch=[], x0=[], x1=[]), 0.1
    for k, c in enumerate(nome + resto):
        for quale, largo in ([(" ", 0.0)] if spazi and 0 < k < len(nome) else []) + [(c, 0.006)]:
            for a, v in (("ch", quale), ("x0", x), ("x1", x + largo)):
                getattr(pg, a).append(v)
        x += 0.006 + 0.005 * (k < len(nome) - 1)
    return pg


LARGHE_ = {("FIGURE2.1", " The gel", True): "FIGURE2.1 The gel", ("FIGURE2.1", " The gel", False): "FIGURE2.1 The gel", ("TABLE1.", " 2D map", True): "TABLE1. 2D map", ("", "The gel is soft", False): "The gel is soft"}
visti = {x: F._scritto_largo(pg, [n for n in range(len(pg.ch)) if pg.ch[n].strip()]) for x in LARGHE_ for pg in [a_lettere_larghe(*x)]}
esito("fra le lettere di un nome stampato largo, e fra le cifre del suo numero, uno spazio non c'e', nemmeno se lo strato di testo lo scrive; dopo il nome, e in un'altra riga, il testo resta com'e'", visti == LARGHE_, visti)
ANNUNCIATE = {"Fig. 1F and G show that the gel is soft": None, "Fig. 2H shows the two gels": None, "Fig. 3 A schematic view of the gel": "fig 3", "Figure 5.5 depicts the gel": None, "Figure 9.4b may also show it": None, "Figure 5.5 The gel": "fig 5.5", "Fig. 3. 2D map of the gel": "fig 3", "Fig. 3. The gel": "fig 3", "*Figure 3(a) The gel. (b) The salt*": "fig 3", "Extended Data Fig. 1 | The gel": "ext fig 1", "FIGURE 1": "fig 1", "Figure 4. Contour of the gel": "fig 4", "Figure 3 (a) shows the gel": None, "Figure 2. Continued": None,
              "Fig. 3. (a) schematic of the bed; (b) its loads.": "fig 3", "Figure 1: (a) pore volume, (b) pore size.": "fig 1", "Figure 3. The gel, as in Fig. 1 (one load) and in Fig. 2.": "fig 3",
              "Figure 2 (cont.) The gel": None, "Figure 1.1 Heat flux . . . . . 12": None, "Figure 1.2 Heat flux ........ 14": None, "Figure 1 The gel 3 Figure 2 The salt 5 Figure 3 The wash 7": None, "The gel of Fig. 3": None}
esito("una didascalia annuncia la sua figura; una frase, il seguito di una figura e un elenco no", {x: F.figura_annunciata(x) for x in ANNUNCIATE} == ANNUNCIATE, {x: F.figura_annunciata(x) for x in ANNUNCIATE})
TABELLE_ = {"Table 3. The two loads": "tab 3", "TABLE 3": "tab 3", "**Table S1** | The two loads": "tab s1", "Tabella 2 – I due carichi": "tab 2", "Tableau 2 État des lits": "tab 2", "Table 2 (continued)": "tab 2", "Table 2 continued": "tab 2", "Table IV: the loads": "tab iv",
            "Supplementary Table 4. The loads": "sup tab 4", **{f"Table 1 {x}": "tab 1" for x in ("The two loads", "qPCR primers used in this study", "pH of the solutions", "mRNA levels of the two genes", "3D-printed beds", "$T$ and loads of the beds", "list of symbols", "details of the beds",
                                                                                                "e-beam loads", "E. coli counts", "in vitro release")},
            "Table 3 shows the loads of the bed": None, "Table S1 lists the raw data": None, "Table 4 details the baseline": None, "Table 3 continued to give the loads": None, "Table 3, which has the loads": None, "Table 3 (first two rows) shows the loads": None, "Table 3.1 lists the loads": None, "Table 1A and B show the loads": None,
            "Tabella 2 e 3 mostrano i carichi": None, "Tabelle 2 zeigt die Lasten": None, "Tableau 2 présente les lits": None, "The loads of Table 3": None,
            **dict.fromkeys(("Table 3 also shows the loads", "Table 3 will be used", "Table 1 were computed", "Table 3 are the loads", "Table 5 have been", "Table 2, where the loads", "Table 3's loads",
                             "Tabella 3 sono riportati", "Tabelle 2 sind die Lasten", "Table 3 reports the loads", "Table 3 and Table 4 have the loads")), **{f"Table 1 {x}": "tab 1" for x in ("constants a and b of the model", "loads an hour after the wash", "counts the day after the dose", "beds their loads and salts", "report of the plant", "reports of the plant", "as received beds", "for the second bed", "e beam loads", "constants a in the model", "samples a to d", "further reports of the beds", "one way ANOVA results", "further details of the beds", "only primers", "no load tests", "loads of the bed")}}
visti = {x: F.tabella_annunciata(x) for x in TABELLE_}
esito("una didascalia annuncia la sua tabella, comunque cominci, e anche il suo seguito; e' una frase solo se dopo il numero viene un verbo o una congiunzione", visti == TABELLE_, {x: v for x, v in visti.items() if v != TABELLE_[x]})
MINUSCOLE_ = {**dict.fromkeys(("Table 3 outlasts the bed", "Table 2 loads an hour after the wash", "Table 3 only shows the loads", "Table 3 clarifies a trend", "Table 1 constants a in the model"), True), "Table 1 x-ray data": True, "Table 1 load/bed ratio": True, "Table 3 l'elenco dei letti": True, "Table 2 (first two rows) reads well": True, "Table 2 reads: the loads": True, "Table 3, 4 list": True, "Table 2 (continued)": False, "Table 2 one way ANOVA": True, "Table 2 loads of the bed": True, "Table 2 list of symbols": True, "Table 2. loads": False, "Table 2 Loads": False, "Table 2 pH of it": False, "Fig. 2 loads": False}
esito("una didascalia di tabella che comincia in minuscolo puo' essere una frase, e il programma lo sa", {x: F.in_minuscolo(x) for x in MINUSCOLE_} == MINUSCOLE_, {x: F.in_minuscolo(x) for x in MINUSCOLE_})
FRASI_ = {**dict.fromkeys(("Figure 5. The gel is soft", "Fig. 3(a). The gel is soft", "Fig. 3 (a,b). The gel is soft", "Fig. 3a. The gel is soft", "Table 3. (a) The loads", "Table 3 for the first bed"), True),
          **dict.fromkeys(("FIGURE 9", "Table 3", "Figure 9 Tentative model of the gel", "Fig. 5: The gel", "Table 1 qPCR primers"), False)}
FINE_ = {**dict.fromkeys(("for the whole day, as shown in", "and the loads are in", "see", "of the bed (", "as in Figure 2 and", "of the beds of Table 2,", "as in Figs. 2 and"), True), **dict.fromkeys(("and they may hold salts or", "and the bed was then", "and then put in the bed."), False)}
visti = [{x: F.puo_continuare(x) for x in FRASI_}, {x: F.vuole_un_nome(x) for x in FINE_}]
esito("un testo che comincia con il nome di una figura, o di una tabella, puo' continuare la frase di prima se il nome la chiude o se va avanti in minuscolo; e la frase aspetta un nome dove finisce con «in», «see», «Figure 2 and»", visti == [FRASI_, FINE_], visti)
SUE_ = {("fig 3", "Fig. 3. The gel."): 1, ("fig 3", "Fig. 3 gel uptake with time."): 1, ("fig 3", "Fig. 3 (a) schematic of the bed; (b) its loads."): 1, ("fig 3", "Fig. 3. The gel after the discontinued wash."): 1, ("fig 3", "Fig. 3. Prova in corrente continua."): 1, ("tab 3", "Table 3 The loads"): 1,
        ("fig 3", "Figure 3. Continued"): 0, ("tab 3", "Table 3 (continued)"): 0, ("ext fig 3", "Fig. 3. The gel."): 0, ("fig 4", "Fig. 3. The gel."): 0}
visti = {(n, x): len(F.didascalie_attaccate(n, {"blocks": [blocco("table" if n[:3] == "tab" else "chart", ("body", [0.1, 0.1, 0.4, 0.3]), ("caption", [0.1, 0.31, 0.4, 0.33], x)), blocco("text", ([0.1, 0.6, 0.4, 0.62], x))]})) for n, x in SUE_}
esito("la didascalia che la lettura ha attaccato a un disegno, o a una tabella, si trova per il suo numero, comunque cominci; una data come testo, o quella del seguito, no", visti == SUE_, {x: v for x, v in visti.items() if v != SUE_[x]})
# di chi e' un testo che la lettura dice seguito di un altro, con una didascalia data come testo in mezzo: il capoverso, se e' finito, la didascalia, il testo, se le viene subito dopo
A_META_, FINITO_, VUOLE_ = "and the bed was then", "it was then put in the bed.", "Fig. 1. The uptake of the gel, at a load of"
CHI_ = {"la didascalia vuole altro, e il capoverso e' finito": ((FINITO_, True, VUOLE_, "two grams per gram.", True), True), "lo stesso, con una tabella in mezzo": ((FINITO_, True, VUOLE_, "two grams per gram.", False), None),
        "lo stesso, e il testo comincia con una cifra": ((FINITO_, True, VUOLE_, "2 g of it were then dried.", True), None), "lo stesso, e il testo comincia con una maiuscola": ((FINITO_, True, VUOLE_, "The gel is dry.", True), None),
        "la didascalia non ha il punto finale, e non vuole altro": ((FINITO_, True, "Fig. 1. The uptake of the gel in the first bed", "where the water is taken.", True), None), "il capoverso e' a meta', e lei e' chiusa da un punto": ((A_META_, False, "Fig. 1. The uptake of the gel.", "kept in the shade.", True), False),
        "lo stesso, e lei non ha il punto": ((A_META_, False, "Fig. 1. The uptake of the gel", "kept in the shade.", True), None),
        "tutti e due a meta'": ((A_META_, False, VUOLE_, "kept in the shade.", True), None), "nessuno dei due": ((FINITO_, True, "Fig. 1. The uptake.", "The gel is dry.", True), None), "non c'e' un capoverso": (("", True, VUOLE_, "two grams per gram.", True), True)}
storti = {k: (F.continua_la_didascalia(*x), v) for k, (x, v) in CHI_.items() if F.continua_la_didascalia(*x) is not v}
esito("un testo che la lettura dice seguito di un altro e' della didascalia, o del capoverso, solo dove e' certo: " + "; ".join(CHI_), not storti, storti)
esito("i numeri che il nome di un'immagine porta", [F.figure_nominate(x) for x in ("Fig.1, Fig.2", "Extended Data Fig. 1 (a)", "Figure without caption")] == [{"fig 1", "fig 2"}, {"ext fig 1"}, set()], F.figure_nominate("Fig.1, Fig.2"))

# una figura letta come una formula senza numero: la dice la didascalia che le sta sotto e non ha un'immagine
SEQUENZE, SOTTO_ = {"type": "equation", "bbox": [0.19, 0.05, 0.80, 0.20], "content": "\\begin{array}{l} A C G T \\\\ T G C A \\end{array}"}, blocco("text", ([0.08, 0.215, 0.91, 0.24], "Figure 2. The two sequences."))
FORMULE = {"attaccata sopra una didascalia": ([SEQUENZE, SOTTO_], set(), 0), "se la sua immagine c'e' gia'": ([SEQUENZE, SOTTO_], {"fig 2"}, None), "con il suo numero": ([dict(SEQUENZE, content="y = 2 x \\tag{3}"), SOTTO_], set(), None),
           "con il numero accanto, dato come testo": ([SEQUENZE, blocco("text", ([0.81, 0.11, 0.86, 0.13], "(3)")), SOTTO_], set(), None), "lontana": ([dict(SEQUENZE, bbox=[0.19, 0.05, 0.80, 0.15]), SOTTO_], set(), None),
           "sotto una didascalia": ([SOTTO_, dict(SEQUENZE, bbox=[0.19, 0.25, 0.80, 0.40])], set(), None), "sopra una frase": ([SEQUENZE, blocco("text", ([0.08, 0.215, 0.91, 0.24], "Figure 2 shows the two sequences."))], set(), None)}
storte = {k: (F.formula_disegnata({"blocks": b}, n), atteso) for k, (b, n, atteso) in FORMULE.items() if F.formula_disegnata({"blocks": b}, n) != atteso}
esito("una formula e' una figura quando sta attaccata sopra una didascalia senza immagine e non ha un numero: " + ", ".join(FORMULE), not storte, storte)

# ---------------------------------------------------------------- il contorno
UNA = [blocco("chart", ("body", [0.20, 0.30, 0.60, 0.50]), ("caption", [0.20, 0.56, 0.60, 0.60], "Fig. 1. The bars.")), blocco("text", ([0.20, 0.20, 0.60, 0.26], LUNGA)),
       blocco("text", ([0.66, 0.30, 0.90, 0.60], LUNGA))]
ACCANTO = {
    "un asterisco sopra una barra e una legenda accanto": ({"tratti": [[0.35, 0.28, 0.37, 0.29], [0.17, 0.35, 0.19, 0.40]]}, [17, 28, 60, 50]),
    "un tratto lontano": ({"tratti": [[0.02, 0.35, 0.10, 0.40]]}, [20, 30, 60, 50]),
    "un tratto oltre il testo della colonna accanto": ({"tratti": [[0.62, 0.35, 0.95, 0.40]]}, [20, 30, 60, 50]),
    "un'etichetta scritta come testo": ({"righe": [("Time (h)", 0.36, 0.52)]}, [20, 30, 60, 53]),
    "una riga di testo che la lettura ha saltato": ({"righe": [(FRASE[:41].replace(" ", "x"), 0.20, 0.52)]}, [20, 30, 60, 50]),
    "una riga saltata con un altro carattere, e un tratto sotto di lei": ({"righe": [(FRASE[:38], 0.21, 0.52, "Sans")], "tratti": [[0.30, 0.528, 0.40, 0.55]]}, [20, 30, 60, 50]),
    "un'etichetta piu' vicina a un altro disegno": ({"righe": [("Day", 0.14, 0.62)], "tratti": [[0.12, 0.63, 0.19, 0.75]]}, [20, 30, 60, 50]),
    "un paragrafo breve sotto la figura, di cui resta dell'inchiostro": ({"tratti": [[0.21, 0.515, 0.30, 0.53]], "altri": [blocco("text", ([0.20, 0.51, 0.31, 0.535], "where the load"))]}, [20, 30, 60, 50]),
    "un testo a se' che il bordo taglia a meta'": ({"altri": [blocco("text", ([0.52, 0.40, 0.64, 0.42], "Day 3, low load"))]}, [20, 30, 60, 50]),
    "la coda di una formula della colonna accanto": ({"tratti": [[0.172, 0.40, 0.176, 0.42]], "altri": [blocco("equation", ([0.05, 0.39, 0.17, 0.43], "y = a / b"))]}, [20, 30, 60, 50]),
    "un tratto che prenderebbe un pezzo di una formula": ({"tratti": [[0.187, 0.44, 0.195, 0.46]], "altri": [blocco("equation", ([0.05, 0.39, 0.193, 0.43], "y = a / b"))]}, [20, 30, 60, 50]),
    "un tratto oltre una formula": ({"tratti": [[0.155, 0.36, 0.175, 0.37]], "altri": [blocco("equation", ([0.05, 0.345, 0.196, 0.355], "y = a / b"))]}, [20, 30, 60, 50]),
    "un'etichetta di due righe, date come due testi, con il bordo in mezzo": ({"altri": [blocco("text", ([0.25, 0.283, 0.33, 0.299], "Incident")), blocco("text", ([0.25, 0.297, 0.35, 0.312], "radiation"))],
                                                                              "righe": [("Incident", 0.255, 0.291, "Sans"), ("radiation", 0.255, 0.303, "Sans")]}, [20, 28, 60, 50]),
    "una parola del testo, che il bordo sfiora": ({"altri": [blocco("text", ([0.25, 0.498, 0.33, 0.512], "Solution"))], "righe": [("Solution", 0.255, 0.505, "Sans")]}, [20, 30, 60, 50]),
    "un numero che il bordo taglia": ({"righe": [("1500", 0.585, 0.45, "Sans")]}, [20, 30, 62, 50]),
    "una riga della colonna accanto che entra nel riquadro, dove non c'e' disegno": ({"righe": [(FRASE[:38], 0.58, 0.61)], "altri": [blocco("text", ([0.575, 0.60, 0.97, 0.62], FRASE))], "corpo": [0.20, 0.30, 0.60, 0.65]}, [20, 30, 58, 65]),
    "la stessa, dove il disegno c'e'": ({"righe": [(FRASE[:38], 0.58, 0.61)], "altri": [blocco("text", ([0.575, 0.60, 0.97, 0.62], FRASE))], "corpo": [0.20, 0.30, 0.60, 0.65], "tratti": [[0.55, 0.35, 0.59, 0.64]]}, [20, 30, 60, 65]),
    "la stessa, che entra di molto": ({"righe": [(FRASE[:38], 0.52, 0.61)], "altri": [blocco("text", ([0.515, 0.60, 0.91, 0.62], FRASE))], "corpo": [0.20, 0.30, 0.60, 0.65]}, [20, 30, 60, 65]),
    "un capoverso che gira intorno al disegno, e lo sfiora": ({"righe": [(FRASE[:12 if k < 10 else 80], 0.09, 0.35 + 0.018 * k) for k in range(12)], "altri": [blocco("text", ([0.085, 0.34, 0.215, 0.51], LUNGA))]}, [21, 30, 60, 50]),
    "un tratto che esce dal riquadro": ({"tratti": [[0.50, 0.48, 0.55, 0.54]]}, [20, 30, 60, 54]),
    "un tratto che esce dal riquadro accanto a un testo a se'": ({"tratti": [[0.50, 0.48, 0.55, 0.56]], "altri": [blocco("text", ([0.20, 0.51, 0.45, 0.53], "Two loads"))]}, [20, 30, 60, 50]),
    "un filetto del disegno che esce da un lato": ({"filetti": [[0.184, 0.40, 0.58, 0.402]]}, [18, 30, 60, 50]),
    "lo stesso, dove fuori c'e' un testo": ({"filetti": [[0.184, 0.40, 0.58, 0.402]], "altri": [blocco("text", ([0.10, 0.39, 0.195, 0.41], "Two loads and a wall that is kept warm."))]}, [20, 30, 60, 50]),
    "un testo a se' fuori dal disegno, con un tratto che lo supera": ({"tratti": [[0.61, 0.33, 0.64, 0.34]], "altri": [blocco("text", ([0.605, 0.32, 0.65, 0.35], "Read"))]}, [20, 30, 60, 50])}


# la lettera di un pannello sotto il disegno, e una riga che entra di poco accanto a lei: una filigrana scritta di traverso, che finisce nel
# capoverso sotto, o una riga del testo. Il bordo non torna indietro tagliando la lettera
CON_LETTERA = [blocco("chart", ("body", [0.20, 0.30, 0.60, 0.50]), ("caption", [0.39, 0.505, 0.42, 0.52], "(a)"), ("caption", [0.20, 0.56, 0.60, 0.60], "Fig. 1. The bars.")), blocco("text", ([0.10, 0.62, 0.90, 0.80], LUNGA))]
LETTERA, SOTTO_IL_DISEGNO = ("(a)", 0.39, 0.5125), [(FRASE[:70], 0.11, 0.70), (FRASE[:70], 0.11, 0.72)]
visti = [figure(CON_LETTERA + piu, righe=[*SOTTO_IL_DISEGNO, LETTERA, *altre])[0][1] for piu, altre in (
    ([], []), ([], [("preprint not rev"[k], 0.45, 0.520 + 0.012 * k, "Traverso", 70) for k in range(16)]))]
visti += [figure([blocco("chart", ("body", [0.20, 0.30, 0.60, 0.52]), ("caption", [0.20, 0.56, 0.60, 0.60], "Fig. 1. The bars.")), blocco("text", ([0.42, 0.513, 0.92, 0.527], FRASE)), CON_LETTERA[1]],
                 righe=[*SOTTO_IL_DISEGNO, LETTERA, (FRASE[:40], 0.43, 0.520)])[0][1]]
esito("il bordo tiene intera la lettera di un pannello, anche dove una filigrana le passa sopra, o una riga del testo entra di poco li' accanto", visti == [[20, 30, 60, 52]] * 3, visti)


def di_traverso(testo: str, x: float, y: float) -> list[tuple]:
    """Una scritta dal basso in alto: ogni lettera sopra quella prima, con il centro della prima all'altezza data."""
    return [(c, x, y - 0.012 * k, "Traverso", 7) for k, c in enumerate(testo)]


# due grafici affiancati, il nome dell'asse di destra del primo e quello di sinistra del secondo, scritti di traverso: si toccano quasi, e il
# secondo grafico ha il suo, e il suo contorno non e' piu' stretto di come la lettura l'ha dato
DUE_ASSI = [blocco("chart", ("body", [0.17, 0.60, 0.50, 0.80]), ("caption", [0.18, 0.817, 0.48, 0.87], "Fig. 6 The average moisture.")), blocco("chart", ("body", [0.514, 0.60, 0.83, 0.806]), ("caption", [0.535, 0.826, 0.80, 0.86], "Fig. 7 The average COP."))]
ASSI_ = [*di_traverso("Temprature (oC)", 0.489, 0.785), *di_traverso("COP", 0.5165, 0.75)]
foglio_ = Pagina(righe=ASSI_)
esito("due scritte di traverso affiancate sono due, e ognuna si legge nel suo verso", sorted(("".join(foglio_.pg.ch[n] for n in s["quali"]), s["parole"]) for s in foglio_.scritti)
      == [("COP", 1), ("Temprature(oC)", 2)], foglio_.scritti)
visti = [figure(DUE_ASSI, righe=x)[1][1] for x in (ASSI_, [("The mean of the tests", 0.32, 0.70, "Sans")])]
esito("il contorno non e' piu' stretto del corpo che la lettura ha dato: ne' per il nome di un asse, ne' per una scritta lunga che non e' un testo della pagina", visti == [[51, 60, 83, 81]] * 2, visti)

NOME_LUNGO = figure(DUE_ASSI, righe=di_traverso("Mean water content of the gel", 0.835, 0.798))[1][1]
esito("il nome di un asse scritto di traverso e' della figura anche se dice piu' di quattro parole", NOME_LUNGO == [51, 46, 84, 81], NOME_LUNGO)

# cio' che un'immagine salvata non mostra: il nome dell'asse, che sta nel disegno e fuori da ogni immagine; una lettera che il bordo taglia. Non
# un testo della pagina, uno che il .md porta gia', o una testata
TAGLIATE = {
    "il nome dell'asse, fuori dall'immagine": (ASSI_, [[0.17, 0.60, 0.504, 0.804], [0.5265, 0.60, 0.833, 0.81]], ["COP"]),
    "lo stesso, dentro l'immagine": (ASSI_, [[0.17, 0.60, 0.504, 0.804], [0.51, 0.60, 0.833, 0.81]], []),
    "una lettera che il bordo taglia": ([("(a)", 0.72, 0.807, "Sans", 8)], [[0.51, 0.60, 0.833, 0.81]], ["(a)"]),
    "la stessa, che il bordo sfiora": ([("(a)", 0.72, 0.8055, "Sans", 8)], [[0.51, 0.60, 0.833, 0.81]], []),
    "la didascalia sotto l'immagine": ([("Fig. 7 The average COP.", 0.54, 0.832, "Sans", 8)], [[0.51, 0.60, 0.833, 0.835]], []),
    "un'etichetta tagliata, che sta anche nel testo": ([("Case 1", 0.60, 0.809, "Sans", 8)], [[0.51, 0.60, 0.833, 0.81]], []),
    "nessuna immagine salvata": (ASSI_, [], [])}
CON_UN_CASO = [DUE_ASSI[0], dict(DUE_ASSI[1], content=[*DUE_ASSI[1]["content"], zona("chart_caption", [0.59, 0.80, 0.67, 0.817], "Case 1")])]
storti = {nome: (visto, attese) for nome, (righe_, salvate, attese) in TAGLIATE.items() for visto in [[x["testo"] for x in F.scritte_fuori(Pagina(righe=righe_), {"blocks": CON_UN_CASO}, salvate, {(0, 1), (1, 1), (1, 2)})]] if visto != attese}
esito("la verifica trova le scritte di una figura che le immagini salvate non mostrano: " + "; ".join(TAGLIATE), not storti, storti)
x = F.scritte_fuori(Pagina(righe=ASSI_), {"blocks": DUE_ASSI}, TAGLIATE["il nome dell'asse, fuori dall'immagine"][1])
esito("... e dice quale riquadro la porterebbe", [round(100 * v) for v in x[0]["intera"]] == [52, 60, 83, 81] and x[0]["immagine"] == [0.5265, 0.60, 0.833, 0.81], x)


def contorno(pagina: dict) -> list[int]:
    blocchi = [blocco("chart", ("body", pagina["corpo"]), ("caption", [0.20, 0.70, 0.50, 0.72], "Fig. 1. The bars."))] if "corpo" in pagina else UNA
    return figure(blocchi + pagina.get("altri", []), **{k: v for k, v in pagina.items() if k not in ("altri", "corpo")})[0][1]


storti = {nome: (contorno(pagina), atteso) for nome, (pagina, atteso) in ACCANTO.items() if contorno(pagina) != atteso}
esito("il contorno arriva a cio' che e' della figura, e non al resto: " + "; ".join(ACCANTO), not storti, storti)

# il titolo di un pannello scritto dentro l'immagine del PDF, di cui e' la prima riga: la zona della lettura ne sporge di poco, e nel PDF non ha caratteri
TITOLATA = [blocco("paragraph_title", ([0.10, 0.095, 0.47, 0.109], "a The upper skin of the gel on the frame")), blocco("image", ("body", [0.12, 0.106, 0.87, 0.30])),
            blocco("image", ("body", [0.11, 0.31, 0.88, 0.60]), ("caption", [0.09, 0.62, 0.91, 0.66], "Figure 5. The upper skin.")), blocco("text", ([0.10, 0.70, 0.88, 0.80], LUNGA))]
NEL_PDF = dict(immagini=[[0.10, 0.099, 0.90, 0.61]], righe=[*((FRASE[:70], 0.11, y) for y in (0.72, 0.74, 0.76)), ("Figure 5. The upper skin.", 0.10, 0.64)])
visti = []
for righe_ in (NEL_PDF["righe"], [*NEL_PDF["righe"], ("a The upper skin", 0.11, 0.102)]):
    foglio_, letta_ = Pagina(immagini=NEL_PDF["immagini"], righe=righe_), {"blocks": TITOLATA}
    foglio_.con_il_margine = types.MethodType(F.Foglio.con_il_margine, foglio_)
    x = F.figure_della_pagina(foglio_, letta_)
    visti.append(([(y["pezzi"], [round(100 * v) for v in y["riquadro"]], y["nome"]) for y in x], foglio_.testi(letta_).mostrati([y["riquadro"] for y in x])))
esito("il titolo scritto dentro l'immagine del PDF e' della figura, anche se la sua zona ne sporge: l'immagine lo mostra, e dal testo esce; se la pagina lo scrive con i suoi caratteri resta nel testo",
      visti[0] == ([([1, 2], [10, 10, 90, 61], "Figure 5")], {(0, None)}) and visti[1][1] == set(), visti)

# che cosa un'immagine salvata taglia di un'immagine del PDF
IM_, STRISCIA = [0.10, 0.10, 0.90, 0.60], [0.10, 0.10, 0.90, 0.13]
TAGLI = {"la prima riga, disegnata": ([[0.10, 0.12, 0.90, 0.61]], [STRISCIA], [([10, 10, 90, 12], [10, 10, 90, 61])]), "la stessa, bianca": ([[0.10, 0.12, 0.90, 0.61]], [], []),
         "niente": ([[0.09, 0.09, 0.91, 0.61]], [STRISCIA], []), "meno di un punto": ([[0.10, 0.101, 0.90, 0.61]], [STRISCIA], []), "la mostra un'altra immagine": ([[0.10, 0.12, 0.90, 0.61], [0.09, 0.09, 0.91, 0.125]], [STRISCIA], []),
         "ne mostra un pannello solo": ([[0.10, 0.10, 0.45, 0.60]], [IM_], []), "nessuna immagine": ([], [STRISCIA], [])}
storti = {k: (visto, attesi) for k, (salvate_, tratti_, attesi) in TAGLI.items() for visto in [[([round(100 * v) for v in x["riquadro"]], [round(100 * v) for v in x["intera"]]) for x in F.immagini_tagliate(Pagina(immagini=[IM_], tratti=tratti_), salvate_)]] if visto != attesi}
esito("un'immagine salvata che taglia quella del PDF si dice, con quella che la porterebbe intera, se la striscia che resta fuori e' disegnata e nessun'altra la mostra: " + "; ".join(TAGLI), not storti, storti)

TRE_PARETI = [blocco("text", ([0.25, 0.434, 0.36, 0.448], "Plane Wall")), blocco("text", ([0.20, 0.10, 0.88, 0.38], LUNGA)), blocco("image", ("body", [0.20, 0.446, 0.53, 0.91])),
              blocco("text", ([0.546, 0.85, 0.876, 0.912], "Figure C.1 The three walls of the test."))]
TITOLI_ = [[(FRASE[:60], 0.21, 0.12), (FRASE[:60], 0.21, 0.14), *((x, 0.255, y, "Sans", grande) for x, y in (("Plane Wall", 0.441), ("Cylindrical Wall", 0.615), ("Spherical Wall", 0.802))[:quanti])] for quanti, grande in ((3, 7), (2, 7), (3, 10))]
visti = [(figure(TRE_PARETI, righe=x)[0][1], escono(TRE_PARETI, righe=x)) for x in TITOLI_]
esito("il titolo di un pannello che la lettura ha dato a se', sopra il disegno, e' della figura se dentro il disegno due scritte hanno il suo carattere; se ce n'e' una sola, o se e' grande come il testo, resta nel testo",
      visti == [([20, 43, 53, 91], {(0, None)}), ([20, 45, 53, 91], set()), ([20, 45, 53, 91], set())], visti)
visti = [[y["testo"] for y in F.scritte_fuori(Pagina(righe=x), {"blocks": TRE_PARETI}, [[0.20, 0.45, 0.53, 0.91]], {(0, None), (1, None), (3, None)})] for x in TITOLI_]
esito("... e se l'immagine salvata non lo mostra la verifica lo dice, anche se nel testo c'e'", visti == [["PlaneWall"], [], []], visti)
DI_LATO = [figure([blocco("chart", ("body", [0.55, 0.30, a, 0.50]))], righe=[("D", 0.975, 0.40)])[0][1] for a in (0.90, 0.95)]
esito("una scritta nel margine di lato, come il timbro di chi ha scaricato il file, non e' della figura, se non le sta attaccata", DI_LATO == [[55, 30, 90, 50], [55, 30, 98, 50]], DI_LATO)

# un'icona, e una figura che e' un'immagine sola del PDF, non prendono cio' che hanno intorno
BOTTONE = [blocco("image", ("body", [0.51, 0.21, 0.55, 0.236])), blocco("text", ([0.555, 0.217, 0.64, 0.231], [{"type": "hyperlink", "content": [{"type": "text", "content": "Read it"}], "url": "https://example.org"}])),
           blocco("text", ([0.44, 0.26, 0.63, 0.275], "Recommendations"))]
visti = [(figure(BOTTONE, tratti=x)[0][1], escono(BOTTONE, tratti=x)) for x in ([[0.50, 0.20, 0.66, 0.24]], [[0.50, 0.20, 0.552, 0.24]])]
esito("un'icona non cresce, e i testi accanto restano nel testo", visti == [([51, 21, 55, 24], set())] * 2, visti)
SOLA = [blocco("image", ("body", [0.21, 0.31, 0.59, 0.49]))]
ESCE = figure(SOLA, immagini=[[0.20, 0.30, 0.60, 0.50]], tratti=[[0.55, 0.35, 0.66, 0.40]])[0][1]
esito("un tratto che esce dall'immagine del PDF si prende intero", ESCE == [20, 30, 66, 50], ESCE)
esito("una figura che e' un'immagine sola del PDF ha il suo riquadro, e i tratti intorno sono della pagina", figure(SOLA, immagini=[[0.20, 0.30, 0.60, 0.50]], tratti=[[0.30, 0.27, 0.50, 0.29]])[0][1] == [20, 30, 60, 50]
      and figure(SOLA, tratti=[[0.30, 0.27, 0.50, 0.29]])[0][1] == [21, 27, 59, 49], figure(SOLA, immagini=[[0.20, 0.30, 0.60, 0.50]], tratti=[[0.30, 0.27, 0.50, 0.29]]))
COLLEGATO = [*UNA, blocco("text", ([0.30, 0.35, 0.50, 0.37], [{"type": "hyperlink", "content": [{"type": "text", "content": "Read it"}], "url": "https://example.org"}])), blocco("text", ([0.30, 0.40, 0.50, 0.42], "The mean"))]
esito("di due scritte dentro il disegno esce dal testo quella che non porta un collegamento", escono(COLLEGATO) == {(4, None)}, escono(COLLEGATO))

# di chi e' un testo: una riga con il carattere del testo della pagina non finisce in un'immagine, nemmeno se la lettura l'ha data come
# didascalia; una scritta della figura si', anche quando sta sotto un pannello o la lettura l'ha data a se'
CORPO = blocco("text", ([0.10, 0.60, 0.90, 0.70], LUNGA)), [(FRASE[:80], 0.10, 0.62), (FRASE[:80], 0.10, 0.64)]
FATTORI = [blocco("image", ("body", [0.244, 0.093, 0.598, 0.270]), ("caption", [0.244, 0.281, 0.554, 0.298], "From this rule, we also see"), ("caption", [0.603, 0.232, 0.896, 0.266], "Figure 13.3 The two disks.")), CORPO[0]]
RIGA = ("From this rule, we also see", 0.25, 0.29)
del_testo = figure(FATTORI, righe=[*CORPO[1], RIGA]), escono(FATTORI, righe=[*CORPO[1], RIGA])
della_figura = figure(FATTORI, righe=[*CORPO[1], (*RIGA, "Sans")]), escono(FATTORI, righe=[*CORPO[1], (*RIGA, "Sans")])
esito("una riga con il carattere del testo della pagina, che la lettura ha dato come didascalia, resta nel testo e l'immagine si ferma prima; con un altro carattere l'immagine "
      "la mostra, e nel testo resta lo stesso, perche' dice piu' di quattro parole", del_testo == ([([0], [24, 9, 60, 27], (0, 2), "Figure 13.3", False)], set())
      and della_figura == ([([0], [24, 9, 60, 30], (0, 2), "Figure 13.3", False)], set()), (del_testo, della_figura))
DISCHI = [blocco("image", ("body", [0.244, 0.093, 0.598, 0.270]), ("caption", [0.603, 0.232, 0.896, 0.266], "Figure 13.3 The two disks.")), CORPO[0]]
SALTATE = [figure(DISCHI, righe=[*CORPO[1], (x, 0.25, 0.279)], tratti=[[0.30, 0.287, 0.40, 0.295]])[0][1] for x in ("we also see that it holds", "of the gel,")]
esito("e cosi' una riga del testo che la lettura ha saltato, o la coda di una frase: un tratto che sta sotto di lei non porta il contorno a prenderla", SALTATE == [[24, 9, 60, 27]] * 2, SALTATE)
SENZA_CAPOVERSI = figure(FATTORI[:1], righe=[RIGA])[0][1], escono(FATTORI[:1], righe=[RIGA])
esito("in una pagina senza capoversi non si sa di chi e' la riga: l'immagine la mostra, e nel testo resta", SENZA_CAPOVERSI == ([24, 9, 60, 30], set()), SENZA_CAPOVERSI)
CASI_SOTTO = [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.15, 0.31, 0.40, 0.325], "Case 1: Hydrogen"), ("caption", [0.18, 0.345, 0.21, 0.36], "(a)")),
              blocco("chart", ("body", [0.46, 0.10, 0.90, 0.30]), ("caption", [0.55, 0.31, 0.80, 0.325], "Case 2: Air"), ("caption", [0.60, 0.345, 0.63, 0.36], "(b)"), ("caption", [0.10, 0.40, 0.90, 0.43], "Figure 9.1. The two cases.")), CORPO[0]]
SCRITTE_SOTTO = [("Case 1: Hydrogen", 0.16, 0.317, "Sans"), ("Case 2: Air", 0.56, 0.317, "Sans"), ("(a)", 0.18, 0.352, "Sans"), ("(b)", 0.60, 0.352, "Sans")]
visto = figure(CASI_SOTTO, righe=[*CORPO[1], *SCRITTE_SOTTO]), escono(CASI_SOTTO, righe=[*CORPO[1], *SCRITTE_SOTTO])
esito("la scritta che la lettura ha attaccato a ogni pannello e la sua lettera, anche un poco piu' in basso, stanno nell'immagine, e nel testo non si ripetono",
      visto == ([([0, 1], [10, 10, 90, 36], (1, 3), "Figure 9.1", False)], {(0, 1), (0, 2), (1, 1), (1, 2)}), visto)

PICCOLI = [blocco("image", ("body", [0.10, 0.60, 0.17, 0.70]), ("caption", [0.12, 0.703, 0.15, 0.718], "(d)")), blocco("image", ("body", [0.30, 0.60, 0.37, 0.70])), blocco("text", ([0.375, 0.64, 0.395, 0.655], "(e)")),
           blocco("text", ([0.42, 0.60, 0.44, 0.615], "(f)"))]
visto = figure(PICCOLI), escono(PICCOLI)
esito("la lettera subito sotto o accanto a un disegno, anche piccolo, sta nella sua immagine, comunque la lettura l'abbia data; una lontana no",
      visto == ([([0], [10, 60, 17, 72], (0, 0), "", False), ([1], [30, 60, 40, 70], (1, 0), "", False)], {(0, 1), (2, None)}), visto)

# due regole chiudono la classe. Un testo che la lettura da' a se' non fa crescere il contorno, qualunque sia il suo carattere: un titolo in grassetto
# sopra un grafico. E un testo che ha i suoi caratteri e dice piu' di quattro parole non esce mai, nemmeno se sta fra i pezzi; una legenda si'
TITOLO_ = ("The curves compared with the measured results", 0.105, 0.095, "Bold")
GRASSETTO = [blocco("text", ([0.100, 0.086, 0.612, 0.103], TITOLO_[0])), blocco("chart", ("body", [0.335, 0.109, 0.662, 0.315]), ("caption", [0.20, 0.33, 0.80, 0.35], "Figure 4. The two curves.")), CORPO[0]]
visto = figure(GRASSETTO, righe=[*CORPO[1], TITOLO_], tratti=[[0.34, 0.08, 0.36, 0.105]]), escono(GRASSETTO, righe=[*CORPO[1], TITOLO_], tratti=[[0.34, 0.08, 0.36, 0.105]])
esito("un titolo in grassetto sopra un grafico, che la lettura da' come testo, resta nel testo, e il contorno si ferma sotto", visto == ([([1], [34, 11, 66, 32], (1, 1), "Figure 4", False)], set()), visto)
IN_MEZZO = [blocco("chart", ("body", [0.10, 0.10, 0.40, 0.30])), blocco("text", ([0.42, 0.18, 0.58, 0.20], "Salt 20%, salt 40%")), blocco("text", ([0.42, 0.22, 0.58, 0.24], "The mean of the three tests we made")),
            blocco("chart", ("body", [0.60, 0.10, 0.90, 0.30]), ("caption", [0.10, 0.33, 0.90, 0.36], "Fig. 5. The gel and the salt.")), CORPO[0]]
RIGHE_IN_MEZZO = [*CORPO[1], ("Salt 20%", 0.43, 0.19, "Sans"), ("The mean of", 0.43, 0.23, "Sans"), ("three we made", 0.43, 0.236, "Sans")]
visto = figure(IN_MEZZO, righe=RIGHE_IN_MEZZO), escono(IN_MEZZO, righe=RIGHE_IN_MEZZO)
esito("di due testi fra i pannelli di una figura l'immagine li mostra tutti e due, e dal testo esce solo quello di poche parole", visto == ([([0, 3], [10, 10, 90, 30], (3, 1), "Fig. 5", False)], {(1, None)}), visto)

SOTTO_IL_PANNELLO = [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.10, 0.31, 0.45, 0.325], "The load of the gel with time"), ("caption", [0.10, 0.40, 0.90, 0.43], "Figure 9.1. The two cases.")), CORPO[0]]
visti = [(figure(SOTTO_IL_PANNELLO, righe=x)[0][1], escono(SOTTO_IL_PANNELLO, righe=x)) for font in ("Small", "Sans")
         for x in [[*CORPO[1], ("The load of the gel with time", 0.11, 0.317, font), ("Figure 9.1. The two cases.", 0.11, 0.415, "Small")]]]
esito("il contorno non prende la didascalia lunga di un pannello, con il carattere di quella della figura; il titolo di un pannello si', e nel testo resta lo stesso",
      visti == [([10, 10, 45, 30], set()), ([10, 10, 45, 32], set())], visti)

# un testo che dice piu' di quattro parole, o che puo' essere un titolo, non esce mai, qualunque cosa il PDF ne dica: scritto con due caratteri,
# in una scansione che copre tutta la pagina o ha un margine bianco, che non ne porta nessuno; e un titolo separa due disegni
META = [blocco("chart", ("body", [0.10, 0.10, 0.40, 0.30])), blocco("text", ([0.41, 0.175, 0.60, 0.205], "Low load at first high load at last")),
        blocco("chart", ("body", [0.61, 0.10, 0.90, 0.30]), ("caption", [0.10, 0.33, 0.90, 0.36], "Fig. 5. The gel and the salt.")), CORPO[0]]
righe_ = [*CORPO[1], ("Low load at first", 0.42, 0.183, "Sans", 8), ("high load at last", 0.42, 0.197, "Bold", 8)]
visto = figure(META, righe=righe_), escono(META, righe=righe_)
esito("un testo di otto parole fra due pannelli, meta' con un carattere e meta' con un altro, sta nell'immagine e resta nel testo", visto == ([([0, 2], [10, 10, 90, 30], (2, 1), "Fig. 5", False)], set()), visto)
SCANSIONE = [blocco("paragraph_title", ([0.10, 0.10, 0.50, 0.12], "2. Results of the test")), blocco("text", ([0.10, 0.13, 0.90, 0.18], LUNGA)), blocco("equation", ([0.30, 0.20, 0.45, 0.22], "y = 2 x + 5")),
             blocco("text", ([0.10, 0.25, 0.45, 0.27], "where x is the load")), blocco("chart", ("caption", [0.14, 0.30, 0.16, 0.315], "(a)"), ("body", [0.14, 0.32, 0.45, 0.47]), ("caption", [0.14, 0.49, 0.60, 0.51], "Fig. 1. The gel after four days."))]
visti = [(figure(SCANSIONE, immagini=x), escono(SCANSIONE, immagini=x)) for x in ([], [[0.07, 0.07, 0.93, 0.93]])]
esito("di una scansione, a pagina intera o con un margine bianco, l'immagine e' la pagina e non una figura: titolo, formula e righe brevi restano nel testo",
      visti == [([([4], [14, 30, 45, 47], (4, 2), "Fig. 1", False)], {(4, 0)})] * 2, visti)
TITOLETTO = [blocco("image", ("body", [0.10, 0.10, 0.45, 0.25])), blocco("text", ([0.10, 0.28, 0.35, 0.30], "Experimental setup")), blocco("chart", ("body", [0.10, 0.32, 0.45, 0.50]), ("caption", [0.10, 0.51, 0.45, 0.53], "Fig. 2. The gel.")), CORPO[0]]
visti = [(figure(TITOLETTO, righe=x), escono(TITOLETTO, righe=x)) for font in (("Bold", 12), ("Bold", 10), ("Sans", 8)) for x in [[*CORPO[1], ("Experimental setup", 0.11, 0.29, *font)]]]
esito("un titoletto dato come testo fra una foto e un grafico li separa, e resta nel testo; una scritta piu' piccola del testo della pagina e' della figura",
      visti == [([([0], [10, 10, 45, 25], (0, 0), "", False), ([2], [10, 32, 45, 50], (2, 1), "Fig. 2", False)], set())] * 2 + [([([0, 2], [10, 10, 45, 50], (2, 1), "Fig. 2", False)], {(1, None)})], visti)
PRIMA_LETTO = [TITOLETTO[1], TITOLETTO[0], *TITOLETTO[2:]]
visto = [f(PRIMA_LETTO, righe=[*CORPO[1], ("Experimental setup", 0.11, 0.29, "Bold")]) for f in (figure, escono)]
esito("un titoletto letto prima dei due pezzi, che l'immagine prende, resta anche nel testo", visto == [[([1, 2], [10, 10, 45, 50], (2, 1), "Fig. 2", False)], set()], visto)
NELL_IMMAGINE = [blocco("chart", ("body", [0.12, 0.12, 0.40, 0.30]), ("caption", [0.10, 0.42, 0.50, 0.44], "Fig. 2. The gel.")), blocco("paragraph_title", ([0.12, 0.32, 0.30, 0.34], "Low load")),
                 blocco("table", ("body", [0.10, 0.45, 0.90, 0.55], "<table>" + "<tr><td>1.5</td><td>2.5</td></tr>" * 20 + "</table>")), CORPO[0]]
visto = [f(NELL_IMMAGINE, immagini=[[0.10, 0.10, 0.50, 0.40]], righe=[*CORPO[1], ("Fig. 2. The gel.", 0.11, 0.43)]) for f in (figure, escono)]
esito("il titolo scritto dentro l'immagine di una figura esce dal testo, se la pagina ha i suoi caratteri: i segni di una tabella non contano", visto == [[([0], [10, 10, 50, 40], (0, 1), "Fig. 2", False)], {(1, None)}], visto)
LONTANA = [blocco("image", ("body", [0.10, 0.05, 0.30, 0.12])), blocco("text", ([0.10, 0.125, 0.20, 0.14], "Salt 20%")), blocco("chart", ("body", [0.55, 0.32, 0.90, 0.50]), ("caption", [0.55, 0.51, 0.90, 0.53], "Fig. 2. The gel.")), CORPO[0]]
visto = figure(LONTANA, righe=[*CORPO[1], ("Salt 20%", 0.11, 0.132, "Sans", 8)])
esito("un disegno lontano da una figura non e' una sua parte, anche se la lettura lo da' subito prima, con la sua etichetta in mezzo", [x[0] for x in visto] == [[0], [2]], visto)

TITOLO_SOPRA = [blocco("text", ([0.10, 0.075, 0.40, 0.09], "Two samples")), blocco("chart", ("caption", [0.45, 0.075, 0.60, 0.09], "The loads"), ("body", [0.10, 0.10, 0.60, 0.30]), ("caption", [0.10, 0.40, 0.90, 0.43], "Figure 9.1. The two cases.")), CORPO[0]]
righe_ = [*CORPO[1], ("Two samples", 0.11, 0.082, "Bold"), ("The loads", 0.46, 0.082, "Bold"), ("Figure 9.1. The two cases.", 0.11, 0.415, "Small")]   # l'altro sta alla stessa altezza
visto = figure(TITOLO_SOPRA, righe=righe_)[0][1], escono(TITOLO_SOPRA, righe=righe_)
esito("un testo a se' sopra una figura puo' essere un titolo della pagina, e resta nel testo", visto == ([10, 10, 60, 30], set()), visto)

# i tre casi insieme, che una regola sola per volta romperebbe a vicenda. Il nome di un asse con la lettera del suo pannello, attaccato dalla
# lettura alla figura e scritto piu' in grande del testo, e' della figura. Un titolo in grassetto dato a se', e una riga del testo attaccata a
# una figura, che dice piu' di quattro parole, no
TRE_CASI = [blocco("text", ([0.10, 0.05, 0.55, 0.067], "The curves compared with the measured results")),
            blocco("chart", ("body", [0.10, 0.08, 0.45, 0.25]), ("caption", [0.12, 0.26, 0.44, 0.28], "Sorption potential (kJ/kg) (a)")),
            blocco("chart", ("body", [0.50, 0.08, 0.85, 0.25]), ("caption", [0.50, 0.26, 0.87, 0.28], "Equilibrium water uptake (kg/kg) (b)"), ("caption", [0.10, 0.30, 0.85, 0.32], "Fig. 4. The two curves.")),
            blocco("image", ("body", [0.244, 0.40, 0.598, 0.55]), ("caption", [0.603, 0.50, 0.896, 0.53], "Figure 13.3 The two disks."), ("caption", [0.244, 0.561, 0.554, 0.578], "From this rule, we also see")), CORPO[0]]
RIGHE_TRE = [*CORPO[1], ("The curves compared with the measured results", 0.105, 0.058, "Bold"), ("Sorption potential (kJ/kg) (a)", 0.13, 0.27, "Sans", 14), ("Equilibrium water uptake (kg/kg) (b)", 0.505, 0.27, "Sans", 14),
             ("From this rule, we also see", 0.25, 0.57)]
visto = figure(TRE_CASI, righe=RIGHE_TRE, tratti=[[0.12, 0.06, 0.14, 0.075]]), escono(TRE_CASI, righe=RIGHE_TRE, tratti=[[0.12, 0.06, 0.14, 0.075]])
esito("il nome di un asse che la lettura ha attaccato alla figura sta nella sua immagine ed esce dal testo; un titolo in grassetto dato a se', e una riga del testo attaccata a una figura, no",
      visto == ([([1, 2], [10, 8, 87, 28], (2, 2), "Fig. 4", False), ([3], [24, 40, 60, 55], (3, 1), "Figure 13.3", False)], {(1, 1), (2, 1)}), visto)
ASSE_LUNGO = [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.12, 0.288, 0.42, 0.312], "Share of the salt in the gel")), CORPO[0]]
visto = [f([*ASSE_LUNGO], righe=[*CORPO[1], ("Share of the salt in the gel", 0.13, 0.30, "Sans")], tratti=[[0.10, 0.29, 0.44, 0.30]]) for f in (figure, escono)]
esito("una scritta lunga attaccata alla figura, che il disegno prende gia' a meta', si prende intera, e nel testo resta", visto == [[([0], [10, 10, 45, 31], (0, 1), "", False)], set()], visto)
SEGUITO = [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.10, 0.32, 0.45, 0.335], "Figure 9.1. The two cases."), ("caption", [0.10, 0.337, 0.45, 0.352], "They are the gel and the salt")), CORPO[0]]
righe_ = [*CORPO[1], ("Figure 9.1. The two cases.", 0.11, 0.327), ("They are the gel and the salt", 0.11, 0.344)]
testi_ = Pagina(righe=righe_).testi({"blocks": SEGUITO})
esito("cio' che sta sotto la didascalia con il numero la continua, anche con il carattere del testo della pagina", (0, 2) in testi_.altrui and testi_.del_testo == {(1, None)}, (testi_.altrui, testi_.del_testo))
# di fianco al disegno, stretta e su piu' righe: cio' che sta sotto tutti e due, largo come la pagina, e' il testo. Un nome su una riga sola invece puo' avere sotto un testo piu' largo
DI_FIANCO = {"su piu' righe": (["Figure 9.3. The bed", "of the gel, and the", "salt that it holds."], True), "su una riga": (["Figure 9.3. The bed"], False)}
visti = {k: (0, 2) in Pagina(righe=[*CORPO[1], *((x, 0.69, 0.302 - 0.015 * n) for n, x in enumerate(reversed(righe_))), ("water that the gel had taken at night, and that it now gives", 0.11, 0.33)]).testi(
    {"blocks": [blocco("image", ("body", [0.45, 0.10, 0.67, 0.30]), ("caption", [0.68, 0.31 - 0.015 * len(righe_), 0.88, 0.31], " ".join(righe_)), ("caption", [0.10, 0.322, 0.88, 0.338], "water that the gel had taken at night, and that it now gives")), CORPO[0]]}).del_testo
         for k, (righe_, _) in DI_FIANCO.items()}
esito("sotto una didascalia stretta, di piu' righe, un testo largo come la pagina non la continua, ed e' del testo; sotto un nome di una riga sola si'", visti == {k: x for k, (_, x) in DI_FIANCO.items()}, visti)
# la lettura da' in testa alla pagina il secondo pannello, che sta sotto il primo: in mezzo a loro la pagina non ha niente
IN_TESTA = [blocco("image", ("body", [0.36, 0.694, 0.83, 0.85])), blocco("text", ([0.24, 0.10, 0.92, 0.30], LUNGA)), blocco("text", ([0.24, 0.34, 0.92, 0.44], LUNGA)),
            blocco("image", ("body", [0.336, 0.474, 0.828, 0.663]), ("caption", [0.723, 0.665, 0.744, 0.679], "(a)"), ("caption", [0.721, 0.853, 0.741, 0.867], "(b)"), ("caption", [0.334, 0.879, 0.733, 0.911], "Figure 4.4 The nets. (a) Its nodes. (b) Its lines."))]
visto = figure(IN_TESTA, righe=[(FRASE[:80], 0.25, 0.12), (FRASE[:80], 0.25, 0.36), ("(a)", 0.725, 0.672, "Sans", 8), ("(b)", 0.723, 0.86, "Sans", 8), ("Figure 4.4 The nets. (a) Its nodes. (b) Its lines.", 0.336, 0.89, "Sans", 8)])
esito("i pannelli di una figura si uniscono anche se la lettura ne da' uno lontano, in testa alla pagina: che cosa sta in mezzo lo dice l'ordine della pagina", [(sorted(x[0]), x[3]) for x in visto] == [([0, 3], "Figure 4.4")], visto)

DUE_CASI = [blocco("image", ("caption", [0.06, 0.786, 0.203, 0.80], "Case 1: cooling, both sides"), ("caption", [0.297, 0.787, 0.456, 0.801], "Case 2: cooling, one side only"), ("body", [0.058, 0.806, 0.27, 0.912])),
            blocco("image", ("body", [0.298, 0.806, 0.471, 0.912])), blocco("text", ([0.08, 0.60, 0.47, 0.77], LUNGA)), blocco("text", ([0.49, 0.10, 0.88, 0.90], LUNGA))]
visti = [figure(DUE_CASI, righe=[(FRASE[:36], 0.09, 0.62), (FRASE[:36], 0.09, 0.64), *((x[:14], a, 0.793, font) for x, a in (("Case 1: cooling, both sides", 0.062), ("Case 2: cooling, one side only", 0.30)))])[0][1] for font in ("Serif", "Sans")]
esito("le etichette di due pannelli affiancati stanno tutte e due nell'immagine, anche se una dice piu' di quattro parole, qualunque sia il loro carattere", visti == [[6, 79, 47, 91]] * 2, visti)
ALTRUI_ = [blocco("image", ("caption", [0.80, 0.31, 0.82, 0.325], "(b)"), ("caption", [0.64, 0.313, 0.66, 0.328], "(a)"), ("body", [0.15, 0.19, 0.49, 0.27])), blocco("chart", ("body", [0.54, 0.166, 0.71, 0.309])), blocco("image", ("body", [0.72, 0.166, 0.90, 0.304])),
           blocco("text", ([0.52, 0.40, 0.92, 0.90], LUNGA))]
visto = [f(ALTRUI_, righe=[("(b)", 0.80, 0.317, "Sans", 8), ("(a)", 0.64, 0.32, "Sans", 8)]) for f in (figure, escono)]
esito("la lettera di un pannello che la lettura ha attaccato a un'altra figura sta nell'immagine del suo disegno, ed esce dal testo", visto == [[([0], [15, 19, 49, 27], (0, 2), "", False), ([1, 2], [54, 17, 90, 33], (1, 0), "", False)], {(0, 0), (0, 1)}], visto)
SENZA_NUMERO = [blocco("chart", ("body", [0.10, 0.10, 0.45, 0.30]), ("caption", [0.20, 0.31, 0.35, 0.325], "Time (h)")), CORPO[0]]
visto = figure(SENZA_NUMERO, righe=[*CORPO[1], ("Time (h)", 0.21, 0.317, "Sans")]), escono(SENZA_NUMERO, righe=[*CORPO[1], ("Time (h)", 0.21, 0.317, "Sans")])
esito("di una figura senza didascalia l'immagine prende anche il nome di un asse, che nel testo resta, perche' potrebbe essere la sua didascalia",
      visto == ([([0], [10, 10, 45, 32], (0, 1), "", False)], set()), visto)

# una mappa che non dice il riquadro si rilegge come le figure erano salvate: il pezzo, con le etichette intorno
fg = F.foglie_di({"blocks": UNA})
vecchia = F.figura_allargata(caratteri([("Time (h)", 0.36, 0.52), ("Fig. 1. The bars.", 0.20, 0.57)]), fg, (0, 0))
esito("il riquadro di un pezzo di prima arriva alle etichette vicine, e non alla didascalia", [round(100 * v) for v in vecchia] == [20, 30, 60, 53], vecchia)

# ---------------------------------------------------------------- dove va un disegno saltato, e cio' che si ripete
COLONNE = {"blocks": [blocco("header", ([0.1, 0.03, 0.9, 0.05], "The journal")), blocco("text", ([0.10, 0.10, 0.48, 0.30], LUNGA)), blocco("text", ([0.10, 0.60, 0.48, 0.90], LUNGA)),
                      blocco("text", ([0.52, 0.10, 0.90, 0.50], LUNGA)), blocco("text", ([0.52, 0.72, 0.90, 0.75], "Figure 9. The missing one."))]}
posti = [F.posto_nel_testo(r, COLONNE) for r in ([0.10, 0.35, 0.48, 0.55], [0.52, 0.55, 0.90, 0.70], [0.52, 0.80, 0.90, 0.90])] + [F.posto_nel_testo([0.1, 0.1, 0.9, 0.9], {"page_idx": 3})]
esito("un disegno saltato va davanti alla sua didascalia, con il suo nome; se non ce n'e', davanti al testo che gli sta sotto nella colonna, o in fondo; una "
      "pagina senza blocchi lo prende lo stesso", posti == [(2, None), (4, "Figure 9"), (5, None), (0, None)], posti)
DUE_SOTTO = {"blocks": [blocco("text", ([0.10, 0.31, 0.50, 0.33], "Figure 1. The gel.")), blocco("text", ([0.10, 0.56, 0.50, 0.58], "Figure 2. The salt.")), blocco("text", ([0.10, 0.60, 0.50, 0.80], LUNGA))]}
posti = [F.posto_nel_testo(r, x, prese) for r, x, prese in (([0.10, 0.35, 0.50, 0.55], DUE_SOTTO, ()), ([0.10, 0.35, 0.50, 0.55], {"blocks": DUE_SOTTO["blocks"][:1]}, {0}), ([0.10, 0.35, 0.50, 0.55], {"blocks": DUE_SOTTO["blocks"][:1]}, ()))]
esito("un disegno saltato fra due didascalie prende quella di sotto, e mai quella di un'altra figura", posti == [(1, "Figure 2"), (1, None), (0, "Figure 1")], posti)
logo, altro = [0.01] * 32 + [0.06] * 32, [0.06] * 32 + [0.01] * 32   # radi tutti e due, come un grafico fatto di linee
def fuori(r, aspetto, in_testa=False) -> dict:
    return {"bbox": r, "aspetto": aspetto, "in_testa": in_testa}


restano = F.senza_i_ripetuti({0: [fuori([0.1, 0.1, 0.3, 0.2], logo, True), fuori([0.1, 0.5, 0.9, 0.8], logo), fuori([0.7, 0.1, 0.9, 0.2], altro, True)],
                              1: [fuori([0.1, 0.1, 0.302, 0.2], logo), fuori([0.1, 0.5, 0.9, 0.8], altro)], 2: []})
esito("cio' che si ripete uguale nello stesso posto di due pagine non e' una figura, e nemmeno cio' che sta in testa al documento; due figure diverse nello "
      "stesso posto si'", restano == {0: [[0.1, 0.5, 0.9, 0.8]], 1: [[0.1, 0.5, 0.9, 0.8]], 2: []}, restano)
pezzo = F.un_immagine_per_pezzo({"blocks": TRE})
esito("una pagina che non si riesce a guardare tiene le figure come la lettura le divide", [(x["pezzi"], x["riquadro"], x["posto"]) for x in pezzo]
      == [([i], TRE[i]["content"][s]["bbox"], (i, s)) for i, s in ((1, 0), (2, 1), (3, 0))], pezzo)

# ---------------------------------------------------------------- le didascalie che la lettura ha dato alla cosa sbagliata
def a_posto(blocchi, righe=()) -> list[tuple]:
    """Le didascalie dopo che si sono rimesse a posto, con quelle righe nel PDF: di ognuna il blocco, il tipo, il testo e il bordo di sopra in centesimi."""
    letta = {"blocks": copy.deepcopy(blocchi)}
    pagina = types.SimpleNamespace(get_rotation=lambda: 0, get_textpage=lambda: types.SimpleNamespace(get_text_bounded=lambda: "\n".join(x[0] for x in righe)))
    F.didascalie_a_posto(letta, lambda: pagina, lambda: caratteri(righe))
    F.didascalie_a_posto(letta, lambda: pagina, lambda: caratteri(righe))   # la seconda volta non cambia niente
    return [(i, z["tipo"], F.testo_di(z["blocco"]["content"]), round(100 * z["bbox"][1])) for (i, _), z in sorted(F.foglie_di(letta).items(), key=lambda x: (x[0][0], x[1]["bbox"][1])) if not z["tipo"].endswith("_body")]


DISEGNO_, SOTTO_ = ("body", [0.10, 0.10, 0.50, 0.30]), [0.10, 0.335, 0.50, 0.36]
NOME_, RIGA_ = ("FIGURE 1", 0.10, 0.322, "Bold", 7), ("The uptake of the gel", 0.10, 0.342)
TABELLA_ = ("caption", [0.10, 0.08, 0.50, 0.09], "Table 1 The loads"), ("body", [0.10, 0.10, 0.90, 0.20], "<table></table>")
IMMAGINE_ = ("body", [0.30, 0.25, 0.90, 0.45])
TRE_RIGHE_, RIMANDO_ = [0.10, 0.335, 0.50, 0.372], [("The uptake of the two gels, as in", 0.10, 0.342), ("Fig. 3. The loads are in grams", 0.10, 0.3525), ("of gel.", 0.10, 0.363)]
RIMESSE = {   # i blocchi, le righe del PDF, e le didascalie che ne vengono
    "il nome in una riga sua, persa": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "The uptake of the gel."))], [NOME_, RIGA_], [(0, "chart_caption", "FIGURE 1 The uptake of the gel.", 32)]),
    "lo stesso, con la didascalia data come nota": ([blocco("chart", DISEGNO_, ("footnote", SOTTO_, "The uptake of the gel."))], [NOME_, RIGA_], [(0, "chart_caption", "FIGURE 1 The uptake of the gel.", 32)]),
    "lo stesso, con la didascalia data come testo": ([blocco("chart", DISEGNO_), blocco("text", (SOTTO_, "The uptake of the gel."))], [NOME_, RIGA_], [(1, "text", "FIGURE 1 The uptake of the gel.", 32)]),
    "la prima riga intera, persa": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "of the gel."))], [("Fig. 1. The uptake", 0.10, 0.322), RIGA_], [(0, "chart_caption", "Fig. 1. The uptake of the gel.", 32)]),
    "la prima riga, di cui la lettura ha perso il solo nome": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "The uptake of the gel."))], [("Fig. 1. The uptake", 0.10, 0.342), ("of the gel.", 0.10, 0.354)], [(0, "chart_caption", "Fig. 1. The uptake of the gel.", 34)]),
    "la prima riga finisce con una parola spezzata": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "take of the gel."))], [("Fig. 1. The up-", 0.10, 0.322), RIGA_], [(0, "chart_caption", "take of the gel.", 34)]),
    "il nome in un'altra colonna": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "The uptake of the gel."))], [("FIGURE 1", 0.20, 0.322, "Bold", 7), RIGA_], [(0, "chart_caption", "The uptake of the gel.", 34)]),
    "il nome a lettere staccate, che il PDF scrive di seguito": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "F I G U R E 1 0 The uptake."))], [("FIGURE 10 The uptake.", 0.11, 0.342)], [(0, "chart_caption", "FIGURE 10 The uptake.", 34)]),
    "lo stesso, con il numero del capitolo": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "F I G U R E 2 . 1 The uptake."))], [("FIGURE 2.1 The uptake.", 0.11, 0.342)], [(0, "chart_caption", "FIGURE 2.1 The uptake.", 34)]),
    "lo stesso, con una cifra che e' della didascalia": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "F I G U R E 1 2 wt% of gel."))], [("FIGURE 1 2 wt% of gel.", 0.11, 0.342)], [(0, "chart_caption", "FIGURE 1 2 wt% of gel.", 34)]),
    "lo stesso, di una tabella e di una scansione": ([blocco("table", TABELLA_[1], ("caption", TABELLA_[0][1], "T A B L E 1 2 The loads"))], [], [(0, "table_caption", "TABLE 12 The loads", 8)]),
    "il nome staccato": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "The uptake of the gel."))], [("FIGURE 1", 0.10, 0.312, "Bold", 7), RIGA_], [(0, "chart_caption", "The uptake of the gel.", 34)]),
    "la fine di un capoverso della pagina": ([blocco("text", ([0.10, 0.10, 0.50, 0.33], "The gel is in Figure 1.")), blocco("chart", ("body", [0.10, 0.40, 0.50, 0.60]), ("caption", SOTTO_, "The uptake of the gel."))], [("Figure 1.", 0.10, 0.322), RIGA_],
                                             [(0, "text", "The gel is in Figure 1.", 10), (1, "chart_caption", "The uptake of the gel.", 34)]),
    "un rimando in testa alla seconda riga di una didascalia senza numero": ([blocco("chart", DISEGNO_, ("caption", TRE_RIGHE_, " ".join(x[0] for x in RIMANDO_)))], RIMANDO_, [(0, "chart_caption", " ".join(x[0] for x in RIMANDO_), 34)]),
    "lo stesso, con la zona che comincia dalla seconda riga": ([blocco("chart", DISEGNO_, ("caption", [0.10, 0.347, 0.50, 0.372], " ".join(x[0] for x in RIMANDO_)))], RIMANDO_, [(0, "chart_caption", " ".join(x[0] for x in RIMANDO_), 35)]),
    "un capoverso della pagina sotto un disegno, che cita una figura": ([blocco("chart", DISEGNO_), blocco("text", (TRE_RIGHE_, " ".join(x[0] for x in RIMANDO_)))], RIMANDO_, [(1, "text", " ".join(x[0] for x in RIMANDO_), 34)]),
    "una didascalia che il numero l'ha": ([blocco("chart", DISEGNO_, ("caption", SOTTO_, "Fig. 2. The gel."))], [NOME_, RIGA_], [(0, "chart_caption", "Fig. 2. The gel.", 34)]),
    "il solo nome, dato alla tabella di sopra": ([blocco("table", *TABELLA_, ("caption", [0.10, 0.50, 0.16, 0.51], "FIGURE 5")), blocco("chart", IMMAGINE_, ("caption", [0.10, 0.512, 0.50, 0.55], "The curve of the gel."))], [],
                                                  [(0, "table_caption", "Table 1 The loads", 8), (1, "chart_caption", "FIGURE 5 The curve of the gel.", 50)]),
    "lo stesso, di una tabella che non ha la sua": ([blocco("table", TABELLA_[1], ("caption", [0.10, 0.50, 0.16, 0.51], "FIGURE 5")), blocco("chart", IMMAGINE_, ("caption", [0.10, 0.512, 0.50, 0.55], "The curve of the gel."))], [],
                                                    [(1, "chart_caption", "FIGURE 5 The curve of the gel.", 50)]),
    "la didascalia di lato e la lettera di un pannello, date alla tabella di sopra": ([blocco("table", *TABELLA_, ("caption", [0.08, 0.25, 0.26, 0.29], "Fig. 1 The clay."), ("caption", [0.55, 0.455, 0.57, 0.465], "a)")), blocco("chart", IMMAGINE_), CORPO[0]], [],
                                                                                        [(0, "table_caption", "Table 1 The loads", 8), (1, "chart_caption", "Fig. 1 The clay.", 25), (1, "chart_caption", "a)", 46), (2, "text", LUNGA, 60)]),
    "una tabella che ha la sua come testo": ([blocco("text", ([0.10, 0.08, 0.50, 0.09], "Table 1 The loads")), blocco("table", TABELLA_[1], ("caption", [0.30, 0.21, 0.90, 0.23], "Fig. 1 The clay.")), blocco("chart", IMMAGINE_)], [],
                                             [(0, "text", "Table 1 The loads", 8), (2, "chart_caption", "Fig. 1 The clay.", 21)]),
    "una tabella con accanto una frase che la cita, che vale come la sua: che sia una frase lo direbbe un elenco di parole": ([blocco("text", ([0.10, 0.08, 0.50, 0.09], "Table 1 shows the loads of the bed")), blocco("table", TABELLA_[1], ("caption", [0.30, 0.21, 0.90, 0.23], "Fig. 1 The clay.")), blocco("chart", IMMAGINE_)], [],
                                                                         [(0, "text", "Table 1 shows the loads of the bed", 8), (2, "chart_caption", "Fig. 1 The clay.", 21)]),
    "la didascalia di una tabella che non ha la sua": ([blocco("table", TABELLA_[1], ("caption", [0.30, 0.21, 0.90, 0.23], "Fig. 1 The clay.")), blocco("chart", IMMAGINE_)], [], [(0, "table_caption", "Fig. 1 The clay.", 21)]),
    "una figura che il suo numero l'ha": ([blocco("table", *TABELLA_, ("caption", [0.30, 0.21, 0.90, 0.23], "Fig. 1 The clay.")), blocco("chart", IMMAGINE_, ("caption", [0.30, 0.47, 0.90, 0.49], "Fig. 2 The gel."))], [],
                                          [(0, "table_caption", "Table 1 The loads", 8), (0, "table_caption", "Fig. 1 The clay.", 21), (1, "chart_caption", "Fig. 2 The gel.", 47)])}
storti = {k: (visto, attese) for k, (blocchi_, righe_, attese) in RIMESSE.items() for visto in [a_posto(blocchi_, righe_)] if visto != attese}
esito("una didascalia che la lettura ha dato a una tabella, o senza la riga del nome, torna alla sua figura con il suo nome: " + "; ".join(RIMESSE), not storti, storti)
def testo_in(*r) -> dict:
    return blocco("text", (list(r), LUNGA))


MEZZA_, LARGA_ = blocco("chart", ("body", [0.12, 0.40, 0.88, 0.60])), blocco("table", ("body", [0.12, 0.40, 0.88, 0.60], "<table></table>"))
ORDINE = {   # i blocchi come la lettura li da', e i loro numeri nell'ordine della pagina
    "letto per primo, sotto due capoversi e sopra un terzo": ([MEZZA_, testo_in(0.12, 0.10, 0.88, 0.20), testo_in(0.12, 0.22, 0.88, 0.38), testo_in(0.12, 0.65, 0.88, 0.80)], [1, 2, 0, 3]),
    "una tabella, letta per ultima": ([testo_in(0.12, 0.10, 0.88, 0.20), testo_in(0.12, 0.65, 0.88, 0.80), LARGA_], [0, 2, 1]),
    "con una riga del testo fra lui e la sua didascalia": ([testo_in(0.12, 0.61, 0.88, 0.62), blocco("chart", ("body", [0.12, 0.40, 0.88, 0.60]), ("caption", [0.12, 0.64, 0.88, 0.66], "Fig. 1. The gel."))], [0, 1]),
    "stretto, sotto un capoverso largo": ([blocco("image", ("body", [0.12, 0.40, 0.40, 0.60])), testo_in(0.12, 0.10, 0.88, 0.20)], [1, 0]),
    "largo due colonne, in fondo, letto per primo": ([MEZZA_, testo_in(0.12, 0.10, 0.48, 0.20), testo_in(0.12, 0.22, 0.48, 0.38), testo_in(0.52, 0.10, 0.88, 0.38)], [1, 2, 3, 0]),
    "largo due colonne, con quella di destra che viene dopo": ([testo_in(0.12, 0.10, 0.48, 0.38), MEZZA_, testo_in(0.12, 0.65, 0.48, 0.80), testo_in(0.52, 0.10, 0.88, 0.38), testo_in(0.52, 0.65, 0.88, 0.80)], [0, 1, 2, 3, 4]),
    "al suo posto, con un titolo della pagina letto per ultimo": ([MEZZA_, testo_in(0.12, 0.65, 0.88, 0.80), testo_in(0.12, 0.82, 0.88, 0.90), testo_in(0.12, 0.10, 0.88, 0.12)], [0, 1, 2, 3]),
    "letto per primo, con un titolo della pagina letto per ultimo": ([MEZZA_, testo_in(0.12, 0.14, 0.88, 0.20), testo_in(0.12, 0.22, 0.88, 0.38), testo_in(0.12, 0.65, 0.88, 0.80), testo_in(0.12, 0.10, 0.88, 0.12)], [1, 2, 0, 3, 4]),
    "in testa, con il numero di pagina e una testata letti dopo": ([MEZZA_, blocco("page_number", ([0.12, 0.08, 0.88, 0.09], "3")), testo_in(0.12, 0.05, 0.88, 0.06)], [0, 1, 2]),
    "tre in colonna sotto una tabella, a destra, letti tutti per primi": ([*(blocco("chart", ("body", [0.54, y, 0.88, y + 0.18])) for y in (0.25, 0.45, 0.65)), testo_in(0.12, 0.10, 0.48, 0.80),
                                                                          blocco("table", ("body", [0.52, 0.10, 0.90, 0.22], "<table></table>")), testo_in(0.52, 0.85, 0.90, 0.92)], [3, 4, 0, 1, 2, 5]),
    "due, letti per primi": ([blocco("image", ("body", [0.12, 0.70, 0.88, 0.80])), MEZZA_, testo_in(0.12, 0.10, 0.88, 0.20), testo_in(0.12, 0.62, 0.88, 0.68)], [2, 1, 3, 0])}
storti = {k: (visto, atteso) for k, (blocchi_, atteso) in ORDINE.items() for visto in [F.nell_ordine({"blocks": blocchi_})] if visto != atteso}
esito("un disegno, o una tabella, si scrive dopo cio' che nella sua colonna gli sta sopra e prima di cio' che gli sta sotto, anche se la lettura lo da' altrove; se si contraddicono, dove si contraddicono di meno: " + "; ".join(ORDINE), not storti, storti)
R_, SU_, GIU_ = [0.12, 0.40, 0.88, 0.60], [0.12, 0.10, 0.88, 0.38], [0.12, 0.65, 0.88, 0.80]
FUORI_ = {   # i riquadri delle altre cose nell'ordine del testo, il posto della figura fra loro, e se e' fuori posto
    "prima di un capoverso che le sta sopra": ([SU_, GIU_], 0, True), "al suo posto": ([SU_, GIU_], 1, False), "dopo uno che le sta sotto": ([SU_, GIU_], 2, False),
    "fra due colonne di testo, con quella di destra che viene dopo": ([[0.12, 0.10, 0.48, 0.38], [0.52, 0.10, 0.88, 0.38]], 1, False),
    "in un testo che si contraddice da solo": ([GIU_, SU_], 0, False),
    "prima di una testata": ([[0.12, 0.05, 0.88, 0.06], GIU_], 0, False)}
storti = {k: v for k, (altri_, ora_, v) in FUORI_.items() if F.fuori_posto(R_, altri_, ora_) != v}
esito("di una figura si dice che e' fuori posto solo se viene prima di cio' che copre meta' della sua larghezza e le sta sopra, e altrove non contraddirebbe niente: " + "; ".join(FUORI_), not storti, storti)
SOPRA_, LONTANA_ = [0.30, 0.25, 0.90, 0.45], [0.08, 0.25, 0.24, 0.30]
ATTACCATE = {   # la didascalia, cio' che c'e' in mezzo, i capoversi, e se sta attaccata a quel disegno
    "sotto": ([0.40, 0.50, 0.80, 0.52], [], [], True), "sotto, con una riga in mezzo": ([0.40, 0.50, 0.80, 0.52], [[0.30, 0.47, 0.90, 0.48]], [], False), "sotto, ma in un'altra colonna": ([0.05, 0.50, 0.28, 0.52], [], [], False),
    "di fianco": ([0.08, 0.25, 0.28, 0.30], [], [], True), "di fianco, piu' lontana, sopra un capoverso che va sotto tutti e due": (LONTANA_, [], [[0.08, 0.60, 0.49, 0.90]], True),
    "di fianco, piu' lontana, in un'altra colonna": (LONTANA_, [], [[0.08, 0.60, 0.24, 0.90], [0.30, 0.60, 0.90, 0.90]], False), "di fianco, ma piu' in basso": ([0.08, 0.44, 0.28, 0.52], [], [], False), "lontana": ([0.40, 0.60, 0.80, 0.62], [], [], False)}
storti = {k: v for k, (c, altre, capoversi, v) in ATTACCATE.items() if F.attaccata(c, SOPRA_, altre, capoversi) != v}
esito("una didascalia sta attaccata a un disegno: " + "; ".join(ATTACCATE), not storti, storti)

# le didascalie che la pagina stampa, dai caratteri del PDF; e cio' che comincia come loro e non lo e'
COLONNA_ = [(FRASE[:38], 0.10, 0.62 + 0.013 * k) for k in range(6)]
STAMPATE = {   # le righe, e i nomi delle didascalie
    "con un carattere suo": ([*COLONNA_, ("Fig. 3. The uptake of the gel", 0.10, 0.45, "Sans", 8)], ["Fig. 3"]),
    "il solo nome": ([*COLONNA_, ("FIGURE 3", 0.10, 0.45, "Sans", 7)], ["FIGURE 3"]),
    "in fondo alla pagina": ([*COLONNA_, ("Fig. 3. The uptake of the gel", 0.10, 0.95, "Sans", 8)], ["Fig. 3"]),
    "con il nome a lettere staccate": ([*COLONNA_, ("F I G U RE 3 The uptake of the gel", 0.10, 0.45, "Sans", 8)], ["FIGURE 3"]),
    "sotto i numeri di un asse, con lo stesso carattere": ([*COLONNA_, ("10", 0.20, 0.437, "Sans", 8), ("20", 0.30, 0.437, "Sans", 8), ("Fig. 3. The uptake of the gel", 0.10, 0.45, "Sans", 8)], ["Fig. 3"]),
    "con il carattere del testo, sotto un disegno": ([*COLONNA_, ("Figure 3 The uptake of the gel", 0.10, 0.33)], ["Figure 3"]),
    "un rimando a inizio riga, in mezzo a un capoverso": ([*COLONNA_, ("Figure 3. As the figure says, the gel", 0.10, 0.698)], []),
    "un rimando che comincia la colonna": ([*COLONNA_, ("Figure 3. As the figure says, the gel", 0.55, 0.10), *((FRASE[:38], 0.55, 0.113 + 0.013 * k) for k in range(4))], []),
    "lo stesso, in un capoverso scritto con un altro carattere": ([*COLONNA_, *((x, 0.10, 0.45 + 0.013 * k, "Sans", 8) for k, x in enumerate((FRASE[:38], "Fig. 4. As the figure says, the gel is", FRASE[:38])))], []),
    "un rimando fra parentesi": ([*COLONNA_, ("(Figure 3b). The gel is soft", 0.10, 0.33)], []),
    "una frase": ([*COLONNA_, ("Figure 5.5 depicts the uptake", 0.10, 0.45, "Sans", 8)], [])}
storti = {k: (visto, nomi_) for k, (righe_, nomi_) in STAMPATE.items()
          for visto in [[x["nome"] for x in F.didascalie_stampate(Pagina(righe=righe_), {"blocks": [blocco("chart", DISEGNO_), blocco("text", ([0.10, 0.61, 0.50, 0.70], LUNGA)), blocco("text", ([0.55, 0.09, 0.95, 0.17], LUNGA))]})]] if visto != nomi_}
esito("le didascalie che la pagina stampa si riconoscono dai caratteri del PDF, e un rimando a inizio riga no: " + "; ".join(STAMPATE), not storti, storti)

# ---------------------------------------------------------------- un pannello nell'immagine di un'altra figura, e un'immagine senza nome
SX_, DX_, SOTTO_SX, SOTTO_DX = [0.08, 0.07, 0.47, 0.31], [0.53, 0.07, 0.92, 0.31], [0.08, 0.33, 0.47, 0.58], [0.53, 0.33, 0.92, 0.58]
def altrui(sotto, quattordici, dodici, *altri) -> list[tuple]:
    """Che cosa si dice di un'immagine «Fig. 14» larga due colonne, con sotto la «Fig. 12»; delle due didascalie il riquadro e il testo."""
    blocchi_ = [blocco("chart", ("caption", [0.07, 0.065, 0.09, 0.08], "a"), ("body", SX_)), blocco("chart", ("body", DX_), ("caption", *quattordici)), blocco("chart", ("body", sotto), ("caption", *dodici)), *altri]
    salvate_ = [{"nome": "Fig. 14", "riquadro": [0.07, 0.06, 0.93, 0.32], "pezzi": [SX_, DX_]}, {"nome": "Fig. 12", "riquadro": F.unione([sotto, [sotto[0], 0.32, sotto[2], 0.585]]), "pezzi": [sotto]}]
    return [(x["altra"], [[round(100 * v) for v in x[y]] for y in ("con", "senza")]) for x in F.pannelli_altrui({"blocks": blocchi_}, salvate_, [{"nome": n, "riquadro": r} for n, (r, _) in (("Fig. 14", quattordici), ("Fig. 12", dodici))])]


DI_DUE, DI_NESSUNO = "Fig. 12. The uptake: a) hot water; b) cold water.", "Fig. 12. The uptake."
ALTRUI = {
    "la didascalia della sua comincia a destra del pannello": (altrui(SOTTO_SX, ([0.59, 0.315, 0.86, 0.33], "Fig. 14. The uptake and the air."), ([0.06, 0.59, 0.48, 0.62], DI_NESSUNO)), [("Fig. 12", [[7, 6, 47, 58], [47, 6, 93, 32]])]),
    "la stessa, con un capoverso in mezzo": (altrui([0.08, 0.40, 0.47, 0.58], ([0.59, 0.315, 0.86, 0.33], "Fig. 14. The uptake."), ([0.06, 0.59, 0.48, 0.62], DI_NESSUNO), blocco("text", ([0.08, 0.32, 0.47, 0.39], LUNGA))), []),
    "la didascalia in mezzo a tutti e due": (altrui(SOTTO_SX, ([0.35, 0.315, 0.65, 0.33], "Fig. 14. The uptake and the air."), ([0.06, 0.59, 0.48, 0.62], DI_DUE)), []),
    "una figura larga, con la didascalia al suo bordo sinistro": (altrui(SOTTO_DX, ([0.08, 0.315, 0.45, 0.33], "Fig. 14. The uptake: a) one; b) two."), ([0.52, 0.59, 0.94, 0.62], DI_NESSUNO)), []),
    "la stessa, ma i due pannelli li nomina l'altra": (altrui(SOTTO_DX, ([0.08, 0.315, 0.45, 0.33], "Fig. 14. The uptake and the air."), ([0.52, 0.59, 0.94, 0.62], DI_DUE)), [("Fig. 12", [[53, 7, 92, 58], [7, 6, 53, 32]])]),
    "la didascalia di fianco, alla stessa altezza": (altrui(SOTTO_SX, ([0.94, 0.20, 0.99, 0.30], "Fig. 14. The uptake."), ([0.06, 0.59, 0.48, 0.62], DI_DUE)), [])}
TUTTI_ = F.pannelli_altrui({"blocks": [blocco("chart", ("body", SX_)), blocco("chart", ("body", SOTTO_SX), ("caption", [0.59, 0.59, 0.86, 0.61], "Fig. 14. The uptake and the air.")), blocco("text", ([0.07, 0.59, 0.45, 0.61], DI_DUE))]},
                           [{"nome": "Fig. 14", "riquadro": [0.07, 0.06, 0.48, 0.585], "pezzi": [SX_, SOTTO_SX]}], [{"nome": "Fig. 14", "riquadro": [0.59, 0.59, 0.86, 0.61]}, {"nome": "Fig. 12", "riquadro": [0.07, 0.59, 0.45, 0.61]}])
ALTRUI["tutti i pannelli dell'immagine: di questa figura non resta niente, e i due riquadri sono lo stesso"] = ([(x["altra"], x["pezzi"], x["con"], x["senza"]) for x in TUTTI_], [("Fig. 12", [SX_, SOTTO_SX], F.unione([SX_, SOTTO_SX]), F.unione([SX_, SOTTO_SX]))])
storti = {k: v for k, v in ALTRUI.items() if v[0] != v[1]}
esito("un pannello che puo' essere di un'altra figura si dice, con i due riquadri giusti; una figura larga due colonne no: " + "; ".join(ALTRUI), not storti, storti)
SCONOSCIUTI = {"Grafico 3. Il gel dopo il lavaggio del campione.": "Grafico 3", "Image 2 The gel and the salt after the wash": "Image 2", "O b r a z 4. The gel and the salt after the wash": "O b r a z 4", "F I G U R E 2 . 1 The gel and the salt after the wash": "F I G U R E 2 . 1", "Fig. 3. The gel and the salt after the wash": None,
               "Table 3. The gel and the salt after the wash": None, "Case 1: slow": None, "Sample 3 after the wash of the gel and the salt": None, "The gel of the sample 3. The salt after the wash": None, "3.12 The gel and the salt after the wash": None}
visti = {x: F.nome_sconosciuto(x) for x in SCONOSCIUTI}
GRAFICO_ = {"blocks": [blocco("image", ("body", SX_), ("caption", [0.08, 0.32, 0.47, 0.34], "Grafico 3. Il gel dopo il lavaggio del campione.")), blocco("image", ("body", DX_)), blocco("text", ([0.53, 0.32, 0.92, 0.34], "Image 2 The gel and the salt after the wash")),
                       blocco("image", ("body", [0.08, 0.40, 0.12, 0.42]), ("caption", [0.08, 0.43, 0.47, 0.45], "Icona 1. Il gel dopo il lavaggio del campione."))]}
senza_ = F.nomi_sconosciuti(GRAFICO_, [{"nome": "", "riquadro": r, "blocchi": [k]} for r, k in ((SX_, 0), (DX_, 1), ([0.08, 0.40, 0.12, 0.42], 3))])
esito("un'immagine senza nome che ha accanto una didascalia con un nome che il programma non conosce si dice, comunque la lettura l'abbia data; un'icona no", visti == SCONOSCIUTI and [(x["nome"], x["immagine"]) for x in senza_] == [("Grafico 3", SX_), ("Image 2", DX_)], (visti, senza_))

# ---------------------------------------------------------------- la didascalia nella pagina accanto
def una(pezzo: int, r, nome=None, *stampate) -> dict:
    return {"pezzi": [pezzo], "riquadro": r, "nome": nome, "lettera": "", "stampate": list(stampate)}


CAPOVERSO, PIEDE_ = blocco("text", ([0.10, 0.10, 0.90, 0.20], LUNGA)), blocco("page_number", ([0.48, 0.95, 0.52, 0.96], "13"))
IN_COLONNA = [[0.30, 0.22, 0.72, 0.43], [0.30, 0.46, 0.72, 0.67], [0.30, 0.70, 0.72, 0.91]]
IN_BASSO = blocco("text", ([0.10, 0.75, 0.90, 0.92], LUNGA))
TRE_IN_COLONNA, FIGURA_6 = [CAPOVERSO, *(blocco("chart", ("body", r)) for r in IN_COLONNA), PIEDE_], blocco("text", ([0.11, 0.10, 0.88, 0.14], "Fig. 6. The uptake with time."))
CON_LA_TABELLA = [blocco("table", ("caption", [0.15, 0.08, 0.84, 0.14], "Fig. 6 The uptake with time."), ("caption", [0.21, 0.16, 0.78, 0.17], "Table 5 The two loads"), ("body", [0.15, 0.18, 0.84, 0.27])), CAPOVERSO]
SOLA_ = [CAPOVERSO, blocco("chart", ("body", IN_COLONNA[0]))]
ACCANTO_ = {   # le due pagine, le figure della prima e della seconda, e i nomi che ne vengono
    "l'ultima immagine, con la didascalia in testa alla pagina dopo": (SOLA_, [FIGURA_6, CAPOVERSO], [una(1, IN_COLONNA[0], None, "a", "b")], [], ["Fig. 6"]),
    "tre pannelli in colonna, con la didascalia attaccata a una tabella": (TRE_IN_COLONNA, CON_LA_TABELLA, [una(k + 1, r, None, "abc"[k]) for k, r in enumerate(IN_COLONNA)], [], ["Fig. 6 (a)", "Fig. 6 (b)", "Fig. 6 (c)"]),
    "gli stessi, senza lettere": (TRE_IN_COLONNA, [FIGURA_6], [una(k + 1, r) for k, r in enumerate(IN_COLONNA)], [], ["Fig. 6"] * 3),
    "la didascalia in fondo, e l'immagine in testa alla pagina dopo": ([CAPOVERSO, FIGURA_6], [blocco("chart", ("body", IN_COLONNA[0])), IN_BASSO], [], [una(0, IN_COLONNA[0])], ["Fig. 6"]),
    "la stessa, con l'immagine che la lettura da' per prima e sta sotto un capoverso": ([CAPOVERSO, FIGURA_6], [blocco("chart", ("body", IN_COLONNA[0])), CAPOVERSO], [], [una(0, IN_COLONNA[0])], [None]),
    "un capoverso dopo l'immagine": ([*SOLA_, IN_BASSO], [FIGURA_6], [una(1, IN_COLONNA[0])], [], [None]),
    "un capoverso prima della didascalia": (SOLA_, [CAPOVERSO, FIGURA_6], [una(1, IN_COLONNA[0])], [], [None]),
    "una frase, e non una didascalia": (SOLA_, [blocco("text", ([0.11, 0.10, 0.88, 0.14], "Fig. 6 shows the uptake with time."))], [una(1, IN_COLONNA[0])], [], [None]),
    "un'immagine con quel numero c'e' gia'": (SOLA_, [FIGURA_6, CAPOVERSO, blocco("chart", ("body", IN_COLONNA[1]))], [una(1, IN_COLONNA[0])], [una(2, IN_COLONNA[1], "Fig. 6")], [None, "Fig. 6"]),
    "un'altra immagine senza nome sotto la didascalia": (SOLA_, [FIGURA_6, blocco("chart", ("body", IN_COLONNA[1]))], [una(1, IN_COLONNA[0])], [una(1, IN_COLONNA[1])], [None, None]),
    "un'altra immagine senza nome, lontana": ([blocco("image", ("body", [0.10, 0.10, 0.30, 0.20])), blocco("chart", ("body", IN_COLONNA[2]))], [FIGURA_6], [una(0, [0.10, 0.10, 0.30, 0.20]), una(1, IN_COLONNA[2])], [], [None, "Fig. 6"]),
    "la didascalia di fianco, in basso": ([CAPOVERSO, blocco("chart", ("body", IN_COLONNA[1])), blocco("text", ([0.73, 0.61, 0.90, 0.67], "Figure C.1 One-dimensional")), CAPOVERSO], [CAPOVERSO], [una(1, IN_COLONNA[1])], [], ["Figure C.1"]),
    "la scritta con il solo numero, sotto l'immagine e staccata": ([blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.46, 0.50, 0.56, 0.52], "Figure 1"))], [blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.46, 0.50, 0.56, 0.52], "Figure 2"))],
                                                                    [una(0, IN_COLONNA[0])], [una(0, IN_COLONNA[0])], ["Figure 1", "Figure 2"]),
    "la stessa nel margine: non da' il nome alla figura della pagina dopo": ([blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.10, 0.50, 0.20, 0.52], "Figure 1"))], [blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.10, 0.50, 0.20, 0.52], "Figure 2"))],
                                                                              [una(0, IN_COLONNA[0])], [una(0, IN_COLONNA[0])], [None, None]),
    "un elenco di didascalie, e poi una figura per pagina": ([blocco("text", ([0.10, 0.10 + 0.1 * k, 0.90, 0.15 + 0.1 * k], f"Fig. {k}. The gel.")) for k in (1, 2, 3)], [blocco("image", ("body", IN_COLONNA[0]))], [], [una(0, IN_COLONNA[0])], [None]),
    "un elenco che finisce sopra la prima figura": ([CAPOVERSO], [blocco("text", ([0.30, 0.10, 0.72, 0.13], "Fig. 2. The gel.")), blocco("text", ([0.30, 0.15, 0.72, 0.18], "Fig. 3. The salt.")), blocco("image", ("body", IN_COLONNA[0]))], [], [una(2, IN_COLONNA[0])], [None]),
    "due didascalie nella pagina dopo, con un capoverso in mezzo, e nessuna figura": (SOLA_, [FIGURA_6, CAPOVERSO, blocco("text", ([0.11, 0.80, 0.88, 0.84], "Fig. 7. The salt."))], [una(1, IN_COLONNA[0])], [], [None]),
    "una fotografia in alto, un capoverso, e in basso la didascalia di un'altra cosa": ([blocco("image", ("body", IN_COLONNA[0])), CAPOVERSO, blocco("text", ([0.30, 0.80, 0.72, 0.83], "Fig. 3. The two loads.")), CAPOVERSO], [CAPOVERSO], [una(0, IN_COLONNA[0])], [], [None]),
    "la didascalia sotto una tabella che non ha la sua, vicina anche a una figura": ([blocco("table", ("body", IN_COLONNA[0])), blocco("text", ([0.30, 0.435, 0.72, 0.45], "Fig. 3. The two loads.")), blocco("image", ("body", IN_COLONNA[1]))], [CAPOVERSO], [una(2, IN_COLONNA[1])], [], [None]),
    "una tabella senza didascalia nella pagina della didascalia": (SOLA_, [FIGURA_6, CAPOVERSO, blocco("table", ("body", IN_COLONNA[2]))], [una(1, IN_COLONNA[0])], [], [None]),
    "una tabella che ha la sua didascalia data come testo": (SOLA_, [FIGURA_6, CAPOVERSO, blocco("text", ([0.30, 0.67, 0.72, 0.69], "Table 5 The two loads")), blocco("table", ("body", IN_COLONNA[2]))], [una(1, IN_COLONNA[0])], [], ["Fig. 6"]),
    "una formula senza numero sopra la didascalia che chiude la pagina": ([CAPOVERSO, zona("equation", IN_COLONNA[1], "y = 2 x"), blocco("text", ([0.30, 0.68, 0.72, 0.70], "Fig. 3. The two loads."))], [blocco("image", ("body", IN_COLONNA[0]))], [], [una(0, IN_COLONNA[0])], [None]),
    "un disegno saltato in fondo alla pagina": ([CAPOVERSO], [FIGURA_6], [{**una(1, IN_COLONNA[0]), "pezzi": [], "posto": (1, None)}], [], ["Fig. 6"]),
    "due figure affiancate, e le due didascalie di seguito": ([blocco("image", ("body", [0.10, 0.20, 0.48, 0.40])), blocco("image", ("body", [0.52, 0.20, 0.90, 0.40])), blocco("text", ([0.10, 0.42, 0.48, 0.44], "Fig. 6. The gel.")),
                                                             blocco("text", ([0.52, 0.42, 0.90, 0.44], "Fig. 7. The salt.")), CAPOVERSO], [CAPOVERSO], [una(0, [0.10, 0.20, 0.48, 0.40]), una(1, [0.52, 0.20, 0.90, 0.40])], [], ["Fig. 6", "Fig. 7"]),
    "un'immagine fra due didascalie": ([blocco("text", ([0.30, 0.18, 0.72, 0.20], "Fig. 6. The gel.")), blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.30, 0.45, 0.72, 0.47], "Fig. 7. The salt.")), CAPOVERSO], [CAPOVERSO], [una(1, IN_COLONNA[0])], [], [None]),
    "una riga del testo fra l'immagine e la didascalia": ([blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.30, 0.445, 0.72, 0.46], "The gel is soft.")), blocco("text", ([0.30, 0.48, 0.72, 0.50], "Fig. 6. The gel.")), CAPOVERSO], [CAPOVERSO], [una(0, IN_COLONNA[0])], [], [None]),
    "il nome di un asse, dato come testo, fra l'immagine e la didascalia": ([blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.46, 0.44, 0.56, 0.455], "Time (h)")), blocco("text", ([0.30, 0.48, 0.72, 0.50], "Fig. 6. The gel.")), CAPOVERSO], [CAPOVERSO],
                                                                           [una(0, IN_COLONNA[0])], [], ["Fig. 6"]),
    "una formula sotto la didascalia": ([blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.30, 0.445, 0.72, 0.46], "Fig. 6. The gel.")), zona("equation", [0.30, 0.47, 0.72, 0.50], "y = 2 x"), CAPOVERSO], [CAPOVERSO], [una(0, IN_COLONNA[0])], [], ["Fig. 6"]),
    "la didascalia attaccata a un'immagine, e un'altra piu' in la'": ([blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.30, 0.44, 0.72, 0.455], "Fig. 6. The gel.")), blocco("image", ("body", [0.30, 0.52, 0.72, 0.70])), CAPOVERSO], [CAPOVERSO],
                                                                      [una(0, IN_COLONNA[0]), una(2, [0.30, 0.52, 0.72, 0.70])], [], ["Fig. 6", None]),
    "due pannelli con la lettera data come testo": ([CAPOVERSO, blocco("text", ([0.20, 0.30, 0.23, 0.32], "(a)")), blocco("chart", ("body", IN_COLONNA[1])), blocco("text", ([0.20, 0.75, 0.23, 0.77], "(b)")), blocco("chart", ("body", IN_COLONNA[2]))], [FIGURA_6],
                                                     [una(2, IN_COLONNA[1], None, "a"), una(4, IN_COLONNA[2], None, "b")], [], ["Fig. 6 (a)", "Fig. 6 (b)"]),
    "la didascalia in fondo, e nella pagina dopo un'immagine con un'altra scritta nel margine": ([CAPOVERSO, FIGURA_6], [blocco("image", ("body", IN_COLONNA[0])), blocco("text", ([0.10, 0.50, 0.20, 0.52], "Figure 7"))], [], [una(0, IN_COLONNA[0])], [None]),
    "la figura in fondo a ogni pagina, e la didascalia in testa a quella dopo": (SOLA_, [FIGURA_6, CAPOVERSO, blocco("chart", ("body", IN_COLONNA[2]))], [una(1, IN_COLONNA[0])], [una(2, IN_COLONNA[2])], ["Fig. 6", None]),
    "due immagini senza nome, e la didascalia di fianco a una": ([CAPOVERSO, *(blocco("chart", ("body", IN_COLONNA[k])) for k in (0, 2)), blocco("text", ([0.73, 0.36, 0.90, 0.42], "Figure 13.11 The two loads")), CAPOVERSO], [CAPOVERSO],
                                                                [una(1, IN_COLONNA[0]), una(2, IN_COLONNA[2])], [], ["Figure 13.11", None]),
    "due immagini senza nome, e una didascalia lontana": ([CAPOVERSO, *(blocco("chart", ("body", IN_COLONNA[k])) for k in (0, 2)), blocco("text", ([0.75, 0.50, 0.90, 0.56], "Figure C.1 One-dimensional")), CAPOVERSO], [CAPOVERSO],
                                                          [una(1, IN_COLONNA[0]), una(2, IN_COLONNA[2])], [], [None, None]),
    "un'icona in fondo": ([CAPOVERSO, blocco("image", ("body", [0.10, 0.80, 0.14, 0.82]))], [FIGURA_6], [una(1, [0.10, 0.80, 0.14, 0.82])], [], [None])}
storti = {}
for nome, (prima, dopo, sue_, altre_, attesi) in ACCANTO_.items():
    tutte_ = {3: [dict(x) for x in sue_], 4: [dict(x) for x in altre_]}
    F.nomi_dalla_pagina_accanto({3: {"blocks": prima}, 4: {"blocks": dopo}}, tutte_)
    visti = [(x["nome"] + (f" ({x['lettera']})" if x["lettera"] else "")) if x["nome"] else None for n in (3, 4) for x in tutte_[n]]
    if visti != attesi:
        storti[nome] = (visti, attesi)
esito("una figura prende il nome da una didascalia attaccata, o da quella che apre o chiude la pagina accanto, se e' di certo la sua: " + "; ".join(ACCANTO_), not storti, storti)
DOPO_ = [una(0, IN_COLONNA[0])]
F.nomi_dalla_pagina_accanto({3: {"blocks": [blocco("image", ("body", IN_COLONNA[0])), CAPOVERSO, blocco("text", ([0.73, 0.36, 0.90, 0.42], "Figure 13.11 The two loads"))]}}, {3: DOPO_})
esito("l'immagine che prende il nome da una didascalia della sua pagina va subito prima di lei, anche se la lettura ha un capoverso in mezzo", (DOPO_[0]["nome"], DOPO_[0].get("posto")) == ("Figure 13.11", (2, None)), DOPO_)
FIGURA_7, SOLA_IMMAGINE = blocco("text", ([0.11, 0.10, 0.88, 0.14], "Fig. 7. The salt.")), [blocco("image", ("body", IN_COLONNA[0]))]
IN_TRE = {"una pagina con la sola didascalia, fra due immagini": ({3: SOLA_, 4: [FIGURA_6], 5: SOLA_IMMAGINE}, {3: [una(1, IN_COLONNA[0])], 5: [una(0, IN_COLONNA[0])]}, [None, None]),
          "una pagina con la sola immagine, fra due didascalie": ({3: [CAPOVERSO, FIGURA_6], 4: SOLA_IMMAGINE, 5: [FIGURA_7, CAPOVERSO]}, {4: [una(0, IN_COLONNA[0])]}, [None]),
          "un'immagine con quel numero, in un'altra parte del documento": ({3: SOLA_, 4: [FIGURA_6, CAPOVERSO], 9: SOLA_IMMAGINE}, {3: [una(1, IN_COLONNA[0])], 9: [una(0, IN_COLONNA[0], "Fig. 6")]}, [None, "Fig. 6"])}
storti = {}
for nome, (pagine_, sue_, attesi) in IN_TRE.items():
    F.nomi_dalla_pagina_accanto({n: {"blocks": b} for n, b in pagine_.items()}, sue_)
    if (visti := [x["nome"] for n in sorted(sue_) for x in sue_[n]]) != attesi:
        storti[nome] = (visti, attesi)
esito("una didascalia che puo' essere di due figure, o una figura di due didascalie, resta senza nome: " + "; ".join(IN_TRE), not storti, storti)

# la didascalia in mezzo a due disegni, che la lettura attacca a quello di sotto: di lui non e' ne' il nome ne' il posto, e il nome glielo da' la pagina dopo
IN_MEZZO = [*(blocco("chart", ("body", r)) for r in ([0.16, 0.10, 0.49, 0.30], [0.50, 0.10, 0.84, 0.30])), blocco("chart", ("caption", [0.11, 0.33, 0.89, 0.38], "Figure S3. The two heats of the bed."), ("body", [0.30, 0.41, 0.70, 0.66]))]
DUE_S = {3: F.figure_della_pagina(Pagina(), {"blocks": IN_MEZZO})}
visti = [(x["pezzi"], x["nome"], x["posto"]) for x in DUE_S[3]]
F.nomi_dalla_pagina_accanto({3: {"blocks": IN_MEZZO}, 4: {"blocks": [blocco("text", ([0.11, 0.09, 0.87, 0.12], "Figure S4. The uptake of the bed.")), CAPOVERSO]}}, DUE_S)
esito("un disegno non prende il nome, ne' il posto, dalla didascalia che la lettura gli ha attaccato e che e' della figura di sopra: lo prende da quella che apre la pagina dopo",
      visti == [([0, 1], "Figure S3", (2, 0)), ([2], None, (2, 1))] and [x["nome"] for x in DUE_S[3]] == ["Figure S3", "Figure S4"], (visti, [x["nome"] for x in DUE_S[3]]))

# ---------------------------------------------------------------- un capoverso che gira intorno a un disegno
STRETTO_, LARGO_, ACCANTO_A_LUI = [0.08, 0.30, 0.51, 0.42], [0.08, 0.42, 0.92, 0.50], [0.52, 0.30, 0.91, 0.41]
def intorno(primo, poi, prima=None, dopo=None, disegno=None, tipo="image") -> int | None:
    x = F.gira_intorno({"blocks": [blocco("text", (prima or STRETTO_, primo)), blocco("text", ([0.71, 0.26, 0.87, 0.28], "Supporting Information")), blocco(tipo, ("body", disegno or ACCANTO_A_LUI)) if tipo == "image" else blocco(tipo, (disegno or ACCANTO_A_LUI, LUNGA)),
                                   blocco("text", (dopo or LARGO_, poi))]}, 3)
    return x[0] if x and x[1] == (disegno or ACCANTO_A_LUI) else x


A_DESTRA, A_SINISTRA = [0.49, 0.30, 0.92, 0.42], [0.09, 0.30, 0.48, 0.41]
GIRA = {"la frase continua, in minuscolo": (intorno("The gel is soft and", "leaks when it is wet."), 0), "continua con un numero": (intorno("Under a light of", "1000 W the gel is dry."), 0),
        "la frase finisce, e ne comincia un'altra": (intorno("The gel is soft.", "The salt is hard."), None), "finisce, e quella dopo e' in minuscolo": (intorno("The gel is soft, i.e.", "it is wet."), 0),
        "il disegno sta dall'altra parte": (intorno("The gel is soft and", "leaks when wet.", A_DESTRA, disegno=A_SINISTRA), 0),
        "lo stesso, e il seguito e' una riga sola, che non arriva in fondo": (intorno("The gel is soft and", "leaks when wet.", A_DESTRA, [0.09, 0.42, 0.80, 0.435], A_SINISTRA), 0),
        "una riga cosi' corta che non arriva sotto il primo": (intorno("The gel is soft and", "leaks.", A_DESTRA, [0.09, 0.42, 0.40, 0.435], A_SINISTRA), None),
        "accanto non c'e' un disegno": (intorno("The gel is soft and", "leaks.", tipo="text"), None), "il disegno e' un'icona": (intorno("The gel is soft and", "leaks.", disegno=[0.52, 0.30, 0.55, 0.32]), None),
        "il disegno e' lontano": (intorno("The gel is soft and", "leaks.", disegno=[0.62, 0.30, 0.91, 0.41]), None),
        "il secondo e' largo come il primo": (intorno("The gel is soft and", "leaks.", dopo=[0.08, 0.42, 0.51, 0.50]), None), "sta piu' in basso": (intorno("The gel is soft and", "leaks.", dopo=[0.08, 0.46, 0.92, 0.54]), None),
        "comincia piu' a destra": (intorno("The gel is soft and", "leaks.", dopo=[0.12, 0.42, 0.92, 0.50]), None), "e' una didascalia": (intorno("The gel is soft and", "Figure 2. The gel."), None)}
storti = {k: v for k, v in GIRA.items() if v[0] != v[1]}
esito("un capoverso che gira intorno a un disegno si riconosce dalla forma: stretto accanto a lui, e largo sotto, con la frase che continua: " + "; ".join(GIRA), not storti, storti)
CONTINUA = {"in minuscolo": ("The gel is soft and", "leaks when it is wet."), "un numero": ("Under a light of", "1000 W/m2 it is dry."), "una lettera greca": ("Beads of the salt", "α-alginate can hold"),
            "una formula": ("the value of the load", "$Q_{0}$ is small"), "un nome, dopo una parola che lo vuole": ("supported by the", "National Science Foundation"), "un nome, dopo una virgola": ("with the salt,", "NaCl and"), "dopo un trattino": ("a low-", "Carbon gel")}
NUOVO = {"la voce di un elenco": ("• Wear gloves and a mask", "• Wash the beads"), "una numerata": ("1) weigh the beads", "2) dry them at once"), "un capoverso dopo le parole chiave": ("Keywords: gel, water, sorption", "Water is scarce."),
         "un capoverso dopo un nome": ("Ada Neri, University of Beads", "The gel is soft and it takes water.")}
storti = [k for casi, atteso in ((CONTINUA, True), (NUOVO, False)) for k, (a, b) in casi.items() if F.si_continuano(a, b) != atteso]
esito("due testi uno sotto l'altro, senza un punto in mezzo, di certo si continuano se il secondo comincia con: " + "; ".join(CONTINUA) + "; e non se e': " + "; ".join(NUOVO), not storti, storti)
visti = [intorno(x, "leaks when it is wet.") for x in ("Fig. 3 The gel after a day in the bed, with the salt that comes out", "Table 2 The loads of the bed and", "Figure 3 shows the gel and the salt that")]
esito("una didascalia di fianco al suo disegno non continua nel testo di sotto; una frase che comincia con «Figure 3 shows» si'", visti == [None, None, 0], visti)
# la prima pagina di un articolo: il riassunto largo a sinistra, e accanto la cima della colonna destra, che continua l'introduzione cominciata sotto di lui
def in_anticipo(**altro) -> tuple | None:
    testi = dict({"riassunto": "The abstract says what the gel does.", "cima": "to give water to the people.", "sotto": "The first beds are of salt, and they show a", "titolo": "1. Introduction", "fondo": "The gel is a way", "seguito": "good uptake of the air."}, **altro)
    dove = {"riassunto": [0.08, 0.23, 0.62, 0.55], "cima": [0.64, 0.22, 0.92, 0.41], "sotto": [0.64, 0.41, 0.92, 0.59], "titolo": [0.08, 0.59, 0.21, 0.61], "fondo": [0.08, 0.62, 0.49, 0.68], "seguito": testi.pop("dove", [0.51, 0.59, 0.92, 0.69])}
    pagina_ = {"blocks": [dict(blocco("paragraph_title" if k == "titolo" else "text", (dove[k], t)), **({"continues_prev": True} if k == "seguito" else {})) for k, t in testi.items() if t]}
    return F.colonna_in_anticipo(pagina_), F.nell_ordine(pagina_)


ANTICIPO = {"cosi'": (in_anticipo(), ((4, [1, 2], True), [0, 3, 4, 1, 2, 5])), "la cima comincia con una maiuscola, e puo' essere un capoverso": (in_anticipo(cima="Water is scarce."), ((4, [1, 2], False), [0, 1, 2, 3, 4, 5])),
            "quello che sta sopra finisce con un punto": (in_anticipo(sotto="The first beds are of salt."), (None, [0, 1, 2, 3, 4, 5])), "il fondo della sinistra finisce con un punto": (in_anticipo(fondo="The gel is a way."), (None, [0, 1, 2, 3, 4, 5])),
            "il seguito comincia in testa alla colonna di destra": (in_anticipo(cima="", sotto="", dove=[0.51, 0.10, 0.92, 0.50]), (None, [0, 1, 2, 3]))}
storti = {k: v for k, v in ANTICIPO.items() if v[0] != v[1]}
esito("la cima di una colonna che la lettura da' prima del testo che continua va dopo di lui; e nell'ordine della lettura resta se: " + "; ".join(list(ANTICIPO)[1:]), not storti, storti)
# il seguito dato come nota del disegno, che la lettura mette prima del testo; e la sua didascalia vera, o il suo pannello, che non lo sono
visti = [F.gira_intorno({"blocks": [blocco("image", ("body", A_SINISTRA), ("footnote", [0.09, 0.42, 0.80, 0.435], x)), blocco("text", (A_DESTRA, "The person works on light, to investi-"))]}, 0, 1)
         for x in ("gate the gel after a day in the bed.", "Figure 2. The gel after a day in the bed.", "(a)", "wet gel")]
esito("il seguito di un capoverso si riconosce anche se la lettura l'ha dato come nota del disegno; una didascalia, la lettera di un pannello e un'etichetta no", visti == [(1, A_SINISTRA), None, None, None], visti)

# ---------------------------------------------------------------- una didascalia che la lettura divide
def divisa(dove=(), tipo="image", **altro) -> set[int]:
    """Quali testi sono un pezzo della didascalia: il disegno e' il blocco 0, con il nome e il pannello (A); poi vengono (B), (C and D), (E) e un testo della pagina."""
    testi = {"nome": "Figure 1. The plant", "a": "(A) The two beds.", "b": "(B) The uptake of the gel.", "c": "(C and D) The loads.", "e": "(E) The heat.", "testo": "the salts, and it takes water.", **altro}
    r = {"nome": [0.09, 0.542, 0.44, 0.554], "a": [0.09, 0.555, 0.66, 0.568], "b": [0.091, 0.568, 0.90, 0.619], "c": [0.09, 0.618, 0.90, 0.657], "e": [0.092, 0.657, 0.60, 0.670], "testo": [0.09, 0.694, 0.63, 0.787], **dict(dove)}
    return F.pezzi_di_didascalia({"blocks": [blocco(tipo, ("body", [0.09, 0.10, 0.90, 0.53]), *([("caption", r["nome"], testi["nome"])] if testi["nome"] else []), ("footnote", r["a"], testi["a"])), *(blocco("text", (r[k], testi[k])) for k in ("b", "c", "e", "testo"))]})


DIVISE = {"cosi'": (divisa(), {1, 2, 3}), "le lettere saltano": (divisa(b="(C) The uptake of the gel."), set()), "la fila si ferma": (divisa(e="(G) The heat."), {1, 2}), "sta piu' a destra": (divisa({"b": [0.12, 0.568, 0.90, 0.619]}), set()),
          "sta piu' in basso": (divisa({"b": [0.09, 0.590, 0.90, 0.619]}), set()), "non comincia con una lettera": (divisa(b="The uptake of the gel."), set()), "la figura non ha un nome": (divisa(nome="The plant"), set()),
          "la didascalia nomina gia' quella lettera": (divisa(nome="Figure 1. The plant: (a) the first bed, (b) the second"), set()), "sotto una tabella": (divisa(tipo="table", nome="Table 1. The plant"), set()),
          "la lettera non ha un testo": (divisa(b="(B)"), set()), "le lettere vanno all'indietro, in una riga piccola": (divisa({"b": [0.091, 0.568, 0.90, 0.577]}, b="(B, A) The two beds."), {1})}
storti = {k: v for k, v in DIVISE.items() if v[0] != v[1]}
esito("i pannelli di una didascalia che la lettura ha dato come testi sono suoi se stanno in fila sotto di lei, uno attaccato all'altro, allo stesso bordo e con le lettere una dopo l'altra: " + "; ".join(DIVISE), not storti, storti)
COME_TESTO_ = [F.pezzi_di_didascalia({"blocks": [blocco("text", ([0.09, 0.542, 0.44, 0.554], x)), blocco("text", ([0.09, 0.555, 0.90, 0.568], "(a) The two beds."))]}) for x in ("Figure 1. The plant", "Figure 1 shows the plant, and")]
esito("e cosi' sotto una didascalia data come testo, ma non sotto una frase che comincia con il nome della figura", COME_TESTO_ == [{1}, set()], COME_TESTO_)


A_META_ = ["the salts, and it takes water.", "were: 6 times every hour, for a day", "exposure. The water was", "oxide. e, The drops", "coming days.", "d’acqua per ogni grammo", "low-cost beds are dry", "zeolites, silica gel and MOFs, respectively.", "in the first bed, in the second, and in the third."]
PER_SUO_CONTO = ["The gel is soft.", "where x is the load", "ii) the first load", "iv. the second load", "gel.example.org/beds", "www.example.org", "gel | water harvesting | heat", "gels, salts, air conditioning", "water harvesting; hydrogel", "water uptake = 2 g per day", "received: 20 October 2016", "a The first bed.", "$x$ is the load", "(b) the bed", ""]
storti = [x for casi, atteso in ((A_META_, True), (PER_SUO_CONTO, False)) for x in casi if F.comincia_a_meta(x) != atteso]
esito("un testo comincia a meta' di una frase se comincia con una parola in minuscolo, ma non se e' una spiegazione dei simboli, la voce di un elenco, un indirizzo, un'equazione scritta con le parole o una fila di parole chiave", not storti, storti)

# ---------------------------------------------------------------- le lettere dei pannelli di una figura che resta a pezzi
PANNELLI = {
    "stampate accanto a quasi tutti, e la didascalia nomina le altre": (["A", "", "C", "D", ""], "A. The gel. B. The salt. C. The wash. D. The film. (E) The rest.", ["A", "B", "C", "D", "E"]),
    "due sul primo e nessuna sul secondo": (["A, B", "", "C", ""], "(A) One. (B) Two. (C) Three. (D) Four.", ["A", "B", "C", "D"]),
    "due sull'unico pezzo": (["a, b"], "(a) One and (b) two.", ["a, b"]),
    "una letta maiuscola fra le minuscole": (["a", "", "C", "d"], "", ["a", "b", "c", "d"]),
    "nessuna stampata": (["", "", ""], "Photos of the gel.", ["a", "b", "c"]),
    "nessuna stampata, e la didascalia ne nomina di piu'": (["", ""], "a) One, b) two, c) three and d) four.", ["", ""]),
    "la didascalia non nomina tante lettere quante ne mancano": (["a", "c", "", "", ""], "(a) One, (b1), (b2), (b3) two, (c) three.", ["a", "c", "", "", ""]),
    "i pezzi in un altro ordine, e una lettera che verrebbe dopo e' gia' presa": (["a, b", "d", "c", "f", "e", ""], "(a and b) One, (c and d) two, (e and f) three.", ["a, b", "d", "c", "f", "e", ""]),
    "una lettera per due pezzi": (["b", "", "", "d", "e"], "a) One. b) Two. c) Three. d) Four. e) Five.", ["b", "", "", "d", "e"]),
    "una didascalia con un intervallo": (["", "", "c", ""], "(a–c) The gels and (d) the salt.", ["a", "b", "c", "d"]),
    "un simbolo con il punto dopo i pannelli": (["a", ""], "(a) The heat H. (b) The energy G. The B. and the C. too.", ["a", "b"]),
    "l'ultima dopo tutte in fila, con una didascalia che non ne nomina": (["A", "", "C", "D", ""], "Figure 2: The gel, by J. Doe (see text).", ["A", "B", "C", "D", "E"]),
    "l'ultima dopo un buco, con una didascalia che non ne nomina": (["a", "b", "", "e", ""], "Fig. 4. The gel.", ["a", "b", "", "e", ""]),
    "l'ultima, con una didascalia che si ferma prima": (["a", "b", ""], "(a) The gel. (b) The salt.", ["a", "b", ""])}
storti = {k: (visto, atteso) for k, (stampate, didascalia, atteso) in PANNELLI.items() for visto in [F.lettere_dei_pannelli(stampate, F.lettere_nominate(didascalia))] if visto != atteso}
esito("un pannello di una figura ha la sua lettera, o nessuna se non e' certa, tutte maiuscole o tutte minuscole: " + ", ".join(PANNELLI), not storti, storti)


# ---------------------------------------------------------------- pagine disegnate qui, in un PDF
def pdf_con(contenuti: list[str], altri: list[str] = (), girate: int = 0) -> bytes:
    """Un PDF di pagine 600 x 800, una per contenuto, girate di tanti gradi. Gli oggetti in piu', immagini, moduli, sfumature o font, sono
    i numeri 4, 5... e si chiamano /X0, /X1..."""
    n0 = 4 + len(altri)
    nomi = " ".join(f"/X{k} {4 + k} 0 R" for k in range(len(altri)))
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Kids [{' '.join(f'{n0 + 2 * k} 0 R' for k in range(len(contenuti)))}] /Count {len(contenuti)} >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>", *altri]
    for k, c in enumerate(contenuti):
        oggetti += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] /Rotate {girate} /Contents {n0 + 1 + 2 * k} 0 R /Resources << /Font << /F1 3 0 R {nomi} >> /XObject << {nomi} >> /Shading << {nomi} >> >> >>",
                    f"<< /Length {len(c)} >>\nstream\n{c}\nendstream"]
    out, posti_ = "%PDF-1.4\n", []
    for k, o in enumerate(oggetti, 1):
        posti_.append(len(out))
        out += f"{k} 0 obj\n{o}\nendobj\n"
    inizio = len(out)
    out += f"xref\n0 {len(oggetti) + 1}\n0000000000 65535 f \n" + "".join(f"{x:010d} 00000 n \n" for x in posti_)
    return (out + f"trailer\n<< /Size {len(oggetti) + 1} /Root 1 0 R >>\nstartxref\n{inizio}\n%%EOF\n").encode("latin-1")


def righe_di_testo(x: int, y: int, quante: int) -> str:
    return "".join(f"BT /F1 9 Tf 1 0 0 1 {x} {y - 12 * k} Tm (This line of the page has words that go on to its end) Tj ET " for k in range(quante))


def grafico(x: int, y: int) -> str:
    """Due assi con le tacche, una spezzata e tre barre: 200 x 120 punti, dall'angolo in basso a sinistra."""
    return (f"1 w {x} {y} m {x} {y + 120} l S {x} {y} m {x + 200} {y} l S " + "".join(f"{x - 4} {y + 20 * k} m {x} {y + 20 * k} l S " for k in range(1, 7))
            + f"{x + 5} {y + 10} m {x + 40} {y + 60} l {x + 80} {y + 40} l {x + 120} {y + 100} l {x + 195} {y + 110} l S "
            + "".join(f"0.{k + 3} g {x + 20 + 60 * k} {y} 30 {30 + 20 * k} re f " for k in range(3)) + "0 g ")


try:
    import pypdfium2 as pdfium
    import numpy  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError:
    print("nota  le pagine disegnate non si provano: a questo Python mancano pypdfium2, numpy o PIL")
else:
    import verifica as V

    def fogli(contenuti, altri=(), girate=0):
        doc = pdfium.PdfDocument(pdf_con(contenuti, altri, girate))
        return [F.Foglio(doc[k], lambda k=k: V.Pagina(doc, k)) for k in range(len(doc))]

    def in_punti(r) -> list[int]:
        """Il riquadro in punti, dal basso a sinistra, come lo si disegna."""
        return [round(600 * r[0]), round(800 * (1 - r[3])), round(600 * r[2]), round(800 * (1 - r[1]))]

    QUADRI = "".join("ff" if (x // 2 + y // 2) % 2 else "20" for y in range(16) for x in range(16))
    IMMAGINE = f"<< /Type /XObject /Subtype /Image /Width 16 /Height 16 /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /ASCIIHexDecode /Length {len(QUADRI) + 1} >>\nstream\n{QUADRI}>\nendstream"
    dentro_ = "q 100 0 0 50 10 20 cm /X0 Do Q"
    MODULO = f"<< /Type /XObject /Subtype /Form /BBox [0 0 300 300] /Matrix [2 0 0 2 5 0] /Resources << /XObject << /X0 4 0 R >> >> /Length {len(dentro_)} >>\nstream\n{dentro_}\nendstream"
    f = fogli(["q 1 0 0 1 100 300 cm /X1 Do Q q 60 0 0 40 50 700 cm /X0 Do Q"], [IMMAGINE, MODULO])[0]
    esito("un'immagine dentro un modulo sta dove il modulo la mette, con la sua matrice", sorted(map(in_punti, f.immagini)) == [[50, 700, 110, 740], [125, 340, 325, 440]], [in_punti(r) for r in f.immagini])

    f = fogli(["q 125 340 100 100 re W n 1 0 0 1 100 300 cm /X1 Do Q q 400 600 50 50 re W n 1 0 0 1 100 300 cm /X1 Do Q"], [IMMAGINE, MODULO])[0]
    esito("di un'immagine dentro un modulo che la pagina ritaglia conta la parte che si vede, e di una ritagliata tutta niente", [in_punti(r) for r in f.immagini] == [[125, 340, 225, 440]], [in_punti(r) for r in f.immagini])
    f = [fogli(["".join(f"{70 + (37 * k) % 199} {300 + (53 * k) % 151} 1 1 re f " for k in range(n))])[0].disegnata for n in (100, 2000)]
    esito("migliaia di segni minuti possono essere un disegno, e cento no", f == [False, True], f)

    f = fogli(["q 60 0 0 40 50 700 cm /X0 Do Q " + righe_di_testo(60, 600, 3)], [IMMAGINE], 90)[0]
    esito("in una pagina girata il posto e' quello che si vede, dell'immagine e dei caratteri, che non contano come tratti", [round(x, 3) for x in f.immagini[0]]
          == [0.875, 0.083, 0.925, 0.183] and abs(f.pg.cx[0] - 0.724) < 0.004 and abs(f.pg.cy[0] - 0.105) < 0.004 and [F.parte_dentro(f.immagini[0], x["bbox"]) > 0.9 for x in f.isole([]) if x["celle"] > 2] == [True],
          (f.immagini, f.pg.cx[0], f.pg.cy[0], f.isole([])))

    # una lettera matematica, che per la libreria sono due caratteri: quelli che vengono dopo restano al loro posto anche in una pagina girata
    codici_ = "/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapType 2 def 1 begincodespacerange <00> <FF> endcodespacerange\n1 beginbfchar\n<78> <D835DC65>\nendbfchar endcmap end end"
    MATEMATICO = ["<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /ToUnicode 5 0 R >>", f"<< /Length {len(codici_)} >>\nstream\n{codici_}\nendstream"]
    f = [fogli([f"BT /{font} 9 Tf 1 0 0 1 60 500 Tm (xxxxx) Tj ET BT /F1 9 Tf 1 0 0 1 200 300 Tm (Time) Tj ET"], MATEMATICO, 90)[0].pg for font in ("X0", "F1")]
    x = [[(round(pg.cx[n], 3), round(pg.cy[n], 3)) for n, c in enumerate(pg.ch) if c in "Time"] for pg in f]
    esito("in una pagina girata, dopo una lettera matematica, ogni carattere sta al suo posto", f[0].numero != f[1].numero and len(x[0]) == 4 and x[0] == x[1], (f[0].numero, x))

    # una figura larga, scritta di traverso in una pagina girata: si vede dritta, e di chi e' un testo si decide come in ogni altra pagina
    SOTTO_A, SOTTO_B = "\\(a\\) Temperature of the air at the outlet", "\\(b\\) Humidity of the air at the outlet"
    f = fogli(["q 0 1 -1 0 600 0 cm " + "".join(f"BT /F1 10 Tf 1 0 0 1 60 {560 - 12 * k} Tm (The first lines of this page say what the two samples are) Tj ET " for k in range(3)) + grafico(60, 300) + grafico(400, 300)
               + "".join(f"BT /F1 9 Tf 1 0 0 1 {x} {y} Tm ({t}) Tj ET " for x, y, t in ((62, 268, SOTTO_A), (402, 268, SOTTO_B), (120, 289, "Time \\(h\\)"), (62, 244, "Fig. 1. The two samples."))) + "Q "], girate=90)[0]

    def v_(x0, y0, x1, y1):
        return [x0 / 800, 1 - y1 / 600, x1 / 800, 1 - y0 / 600]
    letta_ = {"blocks": [blocco("text", (v_(58, 530, 420, 572), LUNGA)), blocco("chart", ("body", v_(56, 298, 264, 422)), ("caption", v_(118, 286, 160, 298), "Time (h)"), ("caption", v_(60, 264, 290, 278), SOTTO_A.replace("\\", ""))),
                         blocco("chart", ("body", v_(396, 298, 604, 422)), ("caption", v_(400, 264, 630, 278), SOTTO_B.replace("\\", "")), ("caption", v_(58, 240, 260, 256), "Fig. 1. The two samples."))]}
    x = F.figure_della_pagina(f, letta_)
    esce = f.testi(letta_).mostrati([y["riquadro"] for y in x])
    esito("in una pagina girata un'etichetta sta nell'immagine ed esce dal testo, e le frasi sotto i pannelli restano", [(y["pezzi"], y["nome"]) for y in x] == [([1, 2], "Fig. 1")] and esce == {(1, 1)}, (x, esce))

    # due pagine: su tutte e due lo stesso logo sotto la testata; sulla prima un titolo con un ornamento accanto, un riassunto su un fondo
    # grigio, una cornice intorno a un testo, un filetto, e un grafico che la lettura ha saltato; sulla seconda solo il logo e del testo
    LOGO = "".join(f"0.{k} g {450 + 12 * k} 690 8 {20 + 3 * k} re f " for k in range(1, 6)) + "0 g "
    ornamento = "".join(f"{40 + 10 * k} 620 6 {20 + 4 * k} re f " for k in range(6))
    prima_ = (LOGO + ornamento + "BT /F1 20 Tf 1 0 0 1 150 630 Tm (The title of the study) Tj ET " + "0.85 g 60 480 480 90 re f 0 g " + righe_di_testo(80, 555, 5)
              + "60 400 200 50 re S " + righe_di_testo(70, 435, 2) + "60 380 480 1 re f " + grafico(320, 200) + righe_di_testo(60, 350, 12))
    due_ = fogli([prima_, LOGO + righe_di_testo(60, 600, 20)])

    def r_(x0, y0, x1, y1):
        return [x0 / 600, 1 - y1 / 800, x1 / 600, 1 - y0 / 800]
    letta = [{"blocks": [zona("doc_title", r_(145, 625, 400, 650), "The title of the study"), zona("text", r_(78, 500, 330, 566), LUNGA), zona("text", r_(68, 418, 250, 446), LUNGA), zona("text", r_(58, 215, 300, 361), LUNGA)]},
             {"blocks": [zona("text", r_(58, 365, 300, 612), LUNGA)]}]
    trovati = {k: F.disegno_fuori(x, letta[k], []) for k, x in enumerate(due_)}
    restano = F.senza_i_ripetuti(trovati)
    vicino = [abs(a - b) <= 6 for r in restano[0] for a, b in zip(in_punti(r), [316, 200, 520, 320])]
    esito("un grafico che la lettura ha saltato si trova; un filetto, una cornice, un fondo grigio, un ornamento sopra il titolo e un logo che si ripete no",
          len(restano[0]) == 1 and all(vicino) and restano[1] == [] and len(trovati[1]) == 1, ([in_punti(r) for r in restano[0]], restano, {k: [in_punti(x["bbox"]) for x in v] for k, v in trovati.items()}))
    esito("... e' un disegno intero; se un'immagine lo mostra non resta fuori niente, e se ne mostra la meta' ne resta l'altra",
          F.e_intero(restano[0][0], []) and not F.e_intero(restano[0][0], [r_(100, 200, 310, 320)]) and not F.senza_i_ripetuti({0: F.disegno_fuori(due_[0], letta[0], [r_(312, 196, 524, 324)]), 1: trovati[1]})[0]
          and [in_punti(r)[0] > 400 for r in F.senza_i_ripetuti({0: F.disegno_fuori(due_[0], letta[0], [r_(312, 196, 420, 324)]), 1: trovati[1]})[0]] == [True], restano)
    TRATTEGGIO = "[6 4] 0 d 1 w 50 500 400 100 re S [] 0 d "
    f = fogli([TRATTEGGIO + righe_di_testo(60, 585, 6) + "".join(f"0.8 g {460 + 9 * (k % 12)} {300 + 9 * (k // 12)} 3 3 re f " for k in range(240)) + "0 g " + righe_di_testo(465, 480, 14)])[0]
    esito("una cornice tratteggiata intorno a un testo, e un fondo a puntini sotto un altro, non sono disegni", F.disegno_fuori(f, {"blocks": [
        zona("text", r_(58, 520, 420, 597), LUNGA), zona("text", r_(463, 320, 598, 492), LUNGA)]}, []) == [], [in_punti(x["bbox"]) for x in F.disegno_fuori(f, {"blocks": []}, [])])
    ICONA = "".join(f"0.{k} g {500 + 6 * k} 60 4 {12 + 2 * k} re f " for k in range(1, 6)) + "0 g "
    icona, testo_ = fogli([ICONA + righe_di_testo(60, 600, 20)])[0], {"blocks": [zona("text", r_(58, 365, 300, 612), LUNGA)]}
    esito("un'icona lontana da ogni figura non si segnala; accanto a una figura, e' una sua parte", F.disegno_fuori(icona, testo_, []) == []
          and len(F.disegno_fuori(icona, testo_, [r_(400, 60, 490, 200)])) == 1, F.disegno_fuori(icona, testo_, [r_(400, 60, 490, 200)]))
    esito("una pagina che porta solo caratteri e filetti non si disegna nemmeno", not fogli([righe_di_testo(60, 600, 20) + "60 380 480 1 re f"])[0].disegnata and due_[0].disegnata)

    # le illustrazioni di un libro: tinte chiare, che non fanno contrasto, con pochi pezzi scuri; su un riquadro bianco sopra un fondo grande
    # quasi come la pagina, o da sole; fatte di sfumature, o di tracciati piu' grandi di cio' che se ne vede, perche' sono ritagliati
    def scuri(*quali) -> str:
        return "".join(f"0.25 0.35 0.5 rg {x} {y} m {x + w} {y + h / 3} l {x + w * 0.8} {y + h} l {x + w * 0.2} {y + h * 0.8} l f " for x, y, w, h in quali) + "0 g "
    SFUMATURA = "<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [53 84 464 396] /Function << /FunctionType 2 /Domain [0 1] /C0 [.86 .93 .96] /C1 [.97 .95 .88] /N 1 >> /Extend [true true] >>"
    def onde(da: int, a: int) -> str:
        return "".join(f"0.3 0.4 0.6 rg {x} 200 m {x + 9} 230 l {x + 9} 310 l {x} 280 l f " for x in range(da, a - 8, 12)) + "0 g "
    SCRITTA = "BT /F1 30 Tf -7 Tw 1 0 0 1 36 240 Tm (HEAT AND GELS IN SIX LONG LESSONS) Tj 0 Tw ET "   # senza vuoti fra le parole, da un lato all'altro
    PEZZI, RITAGLIO = scuri((62, 262, 90, 110), (222, 152, 130, 150), (396, 216, 60, 30), (420, 146, 36, 28)), "q 53.4 84 410.4 312 re W n "
    RIQUADRO, SFUMATA = "0.92 g 12 12 576 776 re f 1 g " + "39.6 69.6 438 340.8 re f " * 2 + "0 g ", RITAGLIO + "/X0 sh Q "
    TINTE = RITAGLIO + ".95 .97 .92 rg -80 40 760 240 re f .90 .95 .98 rg -80 250 760 260 re f Q "
    SOPRA_, ZONA_ = righe_di_testo(60, 700, 18), zona("text", r_(58, 494, 300, 712), LUNGA)
    CERCHIO = ("0.2 0.45 0.7 rg 0 520 600 280 re f 1 g 552.6 624.8 m 552.6 680 510.7 724.8 459 724.8 c 407.3 724.8 365.4 680 365.4 624.8 c 365.4 569.6 407.3 524.8 459 524.8 c "
               "510.7 524.8 552.6 569.6 552.6 624.8 c f 0 g BT /F1 60 Tf 1 0 0 1 430 600 Tm (13) Tj ET ")
    SOTTO, SOTTO_ = righe_di_testo(60, 480, 6), zona("text", r_(58, 413, 300, 492), LUNGA)
    INTERA_, BOX_ = r_(53.4, 84, 463.8, 396), r_(39.6, 69.6, 477.6, 410.4)
    LISCIA, BIANCA = (IMMAGINE.replace(QUADRI, x) for x in ("".join(f"{100 + 6 * a + 2 * b:02x}" for b in range(16) for a in range(16)), "ff" * 256))

    def assi_(x: int, y: int, largo: int, alto: int) -> str:
        """Due assi con le tacche e i loro numeri."""
        return (f"0.8 w {x} {y} m {x + largo} {y} l S {x} {y} m {x} {y + alto} l S " + "".join(f"{x} {y + alto * k / 5} m {x + 5} {y + alto * k / 5} l S {x + largo * k / 5} {y} m {x + largo * k / 5} {y + 5} l S " for k in range(1, 5))
                + "".join(f"BT /F1 8 Tf 1 0 0 1 {x - 20} {y + alto * k / 5 - 3} Tm ({10 * k}) Tj ET BT /F1 8 Tf 1 0 0 1 {x + largo * k / 5 - 4} {y - 12} Tm ({5 * k}) Tj ET " for k in range(6)))

    def albero_(x: float, y: int, ramo: float, livelli: int) -> str:
        return f"{x} {y} m {x} {y - 20} l S {x - ramo} {y - 20} m {x + ramo} {y - 20} l S " + "".join(albero_(x + s * ramo, y - 20, ramo / 2, livelli - 1) for s in (-1, 1)) if livelli else ""
    rombi = "".join(f"{120 + a} {197 + b} m {123 + a} {200 + b} l {120 + a} {203 + b} l {117 + a} {200 + b} l f " for a, b in ((30, 40), (75, 70), (120, 110), (170, 130), (215, 150), (255, 170)))
    LIBRO = {
        "un'illustrazione di sfumature, nel suo riquadro": (RIQUADRO + SOPRA_ + SFUMATA + PEZZI, [ZONA_], BOX_),
        "una di tracciati piu' grandi, ritagliati": (RIQUADRO + SOPRA_ + TINTE + PEZZI, [ZONA_], BOX_),
        "la stessa, senza il riquadro": (SOPRA_ + TINTE + PEZZI, [ZONA_], INTERA_),
        "una di tinte che si toccano, senza un riquadro": (SOPRA_ + ".93 .96 .98 rg 60 250 m 200 390 l 460 390 l 460 250 l f .95 .97 .9 rg 60 90 400 162 re f " + PEZZI, [ZONA_], r_(60, 90, 460, 390)),
        "una che la lettura ha preso per il titolo «H»": (RIQUADRO + SOPRA_ + SFUMATA + PEZZI, [ZONA_, zona("paragraph_title", [0.077, 0.497, 0.784, 0.903], "H")], BOX_),
        "una chiara, letta come il titolo «P»": (SOPRA_ + SFUMATA, [ZONA_, zona("paragraph_title", [0.082, 0.501, 0.778, 0.899], "P")], INTERA_),
        "la stessa, letta come il titolo «Heat»": (SOPRA_ + SFUMATA, [ZONA_, zona("paragraph_title", [0.082, 0.501, 0.778, 0.899], "Heat")], INTERA_),
        "due pezzi vicini, senza testo in mezzo": (SOPRA_ + scuri((60, 200, 120, 140), (194, 210, 130, 130)), [ZONA_], r_(60, 200, 324, 340)),
        "due pezzi con un disegno piccolo in mezzo": (SOPRA_ + scuri((60, 200, 120, 140), (232, 200, 120, 140)) + "195 262 m 205 269 l 216 264 l 206 256 l f ", [ZONA_], r_(60, 200, 352, 340)),
        "due pezzi alti uguale, con un segno minuto nella fetta che li divide": (SOPRA_ + onde(40, 480) + onde(504, 564) + "0.2 0.3 0.5 rg 486.2 206.2 1 1 re f 0 g ", [ZONA_], r_(40, 200, 564, 310)),
        "un disegno con una scritta sopra, che la lettura non ha dato": (SOPRA_ + onde(40, 564) + SCRITTA, [ZONA_], r_(40, 200, 553, 310)),
        "un grafico di barre lontane fra loro, ognuna di pochi tratti": (SOPRA_ + "0.4 g " + "".join(f"{120 + 41 * k} 200 24 {40 + 10 * (k % 5)} re f " for k in range(6)) + "0 g ", [ZONA_], r_(120, 200, 349, 280)),
        "l'angolo disegnato del riquadro chiaro di una formula": ("0.97 0.97 1 rg 60 250 240 120 re f " + scuri((62, 340, 40, 28)) + "BT /F1 12 Tf 1 0 0 1 180 300 Tm (q = h A) Tj ET " + SOTTO, [SOTTO_, zona("equation", r_(110, 260, 290, 338), "q = h A")], None),
        "una mappa sfumata, senza un tratto": (SOPRA_ + "q 300 0 0 200 120 200 cm /X1 Do Q ", [ZONA_], r_(120, 200, 420, 400)),
        "la stessa, che e' la pagina di una scansione": ("q 500 0 0 700 50 50 cm /X1 Do Q ", [zona("text", r_(100, 600, 500, 640), LUNGA)], None),
        "un'immagine bianca, che non si vede": (SOPRA_ + "q 300 0 0 200 120 200 cm /X2 Do Q ", [ZONA_], None),
        "un grafico rado: due assi, le tacche, sei punti, e i loro numeri": (SOPRA_ + assi_(120, 200, 300, 200) + rombi, [ZONA_], r_(100, 186, 425, 404)),
        "gli stessi assi dentro una cornice di quattro linee": (SOPRA_ + assi_(120, 200, 300, 200) + "120 400 m 420 400 l S 420 200 m 420 400 l S " + rombi, [ZONA_], r_(100, 186, 425, 404)),
        "una nuvola di punti minuti": (SOPRA_ + assi_(120, 200, 300, 200) + "".join(f"{125 + 13.7 * (k % 21):.1f} {205 + (k * 37) % 190} 2 2 re f " for k in range(200)), [ZONA_], r_(100, 186, 425, 404)),
        "un albero di tratti dritti": (SOPRA_ + "0.4 w " + albero_(300, 400, 100, 5), [ZONA_], r_(106, 300, 494, 400)),
        "barre su un asse molto piu' lungo di loro": (SOPRA_ + "1 w 120 200 m 420 200 l S " + "".join(f"0.4 g {130 + 30 * k} 200 24 {40 + 10 * k} re f " for k in range(4)) + "0 g ", [ZONA_], r_(120, 200, 420, 270)),
        "un riquadro intorno a un testo con un elenco": ("60 400 300 120 re S " + "".join(f"70 {500 - 16 * k} 5 5 re f " for k in range(6)) + righe_di_testo(85, 500, 8), [zona("text", r_(80, 410, 340, 512), LUNGA)], None),
        "un'illustrazione sotto il cerchio con il numero del capitolo": (CERCHIO + SOTTO + SFUMATA + PEZZI, [SOTTO_], INTERA_),
        "il cerchio con il numero, su una fascia che arriva al bordo": (CERCHIO + SOTTO, [SOTTO_], None),
        "una forma intorno a un titolo": ("0.9 0.6 0.2 rg 60 600 m 300 760 540 600 300 560 c f 0 g BT /F1 18 Tf 1 0 0 1 200 630 Tm (Heat and gels) Tj ET " + SOTTO, [zona("paragraph_title", r_(195, 624, 320, 648), "Heat and gels"), SOTTO_], None),
        "un filetto ad angolo sotto un titolo": ("3 w 0.8 0.3 0.1 RG 151 590 m 151 562 l 235 562 l S 0 G " + SOTTO, [SOTTO_], None),
        "un angolo intorno a una formula di molte frazioni": ("3 w 0.8 0.3 0.1 RG 151 650 m 151 540 l 235 540 l S 0 G " + "".join(f"172 {556 + 5 * k} 36 0.6 re f " for k in range(10)) + SOTTO,
                                                              [SOTTO_, zona("equation", r_(168, 552, 212, 606), "a / b")], None),
        "il fondo a puntini di una formula": ("".join(f"0.8 g {380 + 9 * (k % 12)} {200 + 9 * (k // 12)} 3 3 re f " for k in range(144)) + "0 g BT /F1 12 Tf 1 0 0 1 405 250 Tm (q = h A) Tj ET " + SOTTO,
                                              [SOTTO_, zona("equation", r_(396, 216, 470, 290), "q = h A")], None),
        "un disegno che arriva al bordo del foglio": (scuri((0, 100, 200, 200)) + SOTTO, [SOTTO_], None),
        "il fondo di una formula, e il filetto di una nota": ("0.8 0.88 1 rg 60 300 200 60 re f 0 g 60 288 100 0.8 re f BT /F1 12 Tf 1 0 0 1 120 326 Tm (q = h A T) Tj ET " + SOTTO,
                                                              [SOTTO_, zona("equation", r_(80, 305, 240, 355), "q = h A T")], None)}
    divisi = [[in_punti(x["bbox"]) for x in F.disegno_fuori(f, {"blocks": [ZONA_]}, [])] for f in fogli([SOPRA_ + onde(40, 480) + onde(504, 564) + x for x in ("", "0.5 w 486.5 60 m 486.5 480 l S ")])]
    esito("due disegni alti uguale, con il vuoto in mezzo o con il filetto fra due colonne, restano due",
          all(len(x) == 2 and all(abs(a - b) <= 6 for y, z in zip(x, [[40, 200, 469, 310], [504, 200, 561, 310]]) for a, b in zip(y, z)) for x in divisi), divisi)
    storti, quali = {}, {}
    for nome, (contenuto, zone, atteso) in LIBRO.items():
        f, letta_ = fogli([contenuto], [SFUMATURA, LISCIA, BIANCA])[0], {"blocks": zone}
        trovati_ = [x["bbox"] for x in F.disegno_fuori(f, letta_, [])]
        quali[nome] = f.testi(letta_).mostrati(trovati_)
        if (trovati_ != []) if atteso is None else len(trovati_) != 1 or any(abs(a - b) > 6 for a, b in zip(in_punti(trovati_[0]), in_punti(atteso))):
            storti[nome] = ([in_punti(r) for r in trovati_], atteso and in_punti(atteso))
    esito("nelle pagine di un libro si trova intero cio' che e' un disegno, e non cio' che e' della pagina: " + "; ".join(LIBRO), not storti, storti)
    esito("il titolo di una lettera che era un'illustrazione esce dal testo; uno di una parola, e un titolo vero disegnato senza caratteri, no", {k: v for k, v in quali.items() if v}
          == {"una che la lettura ha preso per il titolo «H»": {(1, None)}, "una chiara, letta come il titolo «P»": {(1, None)}}
          and fogli([SFUMATA])[0].testi({"blocks": [zona("paragraph_title", r_(60, 500, 400, 540), "CHAPTER NINE")]}).disegni == {}, quali)

    # un disegno dentro una zona di testo: la lettura l'ha preso per testo, e la zona lo copre. Contano i tracciati storti che si vedono, vicini e
    # grandi insieme quanto un disegno, o un'immagine; non cio' che un testo porta da se'
    def storti_in(x, y, quanti=10, colore="0.2 g", largo=90, alto=60) -> str:
        return colore + " " + "".join(f"{x + largo * k / quanti:.1f} {y} m {x + largo * (k + 1) / quanti:.1f} {y + alto} l {x + largo * (k + 0.6) / quanti:.1f} {y + alto / 3:.1f} l f " for k in range(quanti)) + "0 g "
    NOTA, ZONA_NOTA, ZONA_CELLE = righe_di_testo(60, 400, 24), [zona("page_footnote", r_(50, 100, 560, 420), LUNGA)], [zona("page_footnote", r_(50, 100, 560, 420), "A short cell " * 4)]
    RIGHE_NOTA = "".join(f"BT /F1 9 Tf 1 0 0 1 {x} {y} Tm (A short cell) Tj ET " for x in (60, 330) for y in (390, 250))
    ZONA_TABELLA = [blocco("table", ("caption", r_(58, 425, 400, 438), "Table 3. The photographs"), ("body", r_(55, 110, 545, 420), "<table><tr><td>A short cell</td><td></td><td></td></tr></table>"))]
    RIGHE_CELLE = "".join(f"BT /F1 9 Tf 1 0 0 1 {x} 390 Tm (A short cell) Tj ET " for x in (70, 240, 410))
    NEL_TESTO = {
        "una tabella con quattro disegni nelle celle, letta come una nota": (RIGHE_NOTA + "".join(storti_in(x, y) for x in (150, 420) for y in (300, 150)), ZONA_CELLE, [[420, 300, 510, 360], [150, 300, 240, 360], [420, 150, 510, 210], [150, 150, 240, 210]]),
        "un'immagine del PDF dentro un capoverso": (righe_di_testo(60, 400, 4) + "q 120 0 0 80 200 200 cm /X1 Do Q ", ZONA_NOTA, [[200, 200, 320, 280]]),
        "quattro tracciati grandi, come una graffa e una radice": (NOTA + "".join(f"{300 + 12 * k} 200 m {305 + 12 * k} 230 {295 + 12 * k} 240 {302 + 12 * k} 270 c S " for k in range(4)) + "300 200 m 306 194 l 312 268 l 380 268 l S ", ZONA_NOTA, []),
        "un segno fatto di molti tracciati, ma piccolo": (NOTA + storti_in(300, 200, quanti=12, largo=30, alto=20), ZONA_NOTA, []),
        "filetti, linee di frazione, radici e parentesi": (NOTA + "".join(f"60 {396 - 12 * k} 150 0.6 re f " for k in range(20)) + "".join(f"{80 + 60 * k} 210 m {83 + 60 * k} 204 l {87 + 60 * k} 220 l {120 + 60 * k} 220 l S " for k in range(6))
                                                           + "".join(f"{100 + 40 * k} 160 m {96 + 40 * k} 166 {96 + 40 * k} 174 {100 + 40 * k} 180 c S " for k in range(10)), ZONA_NOTA, []),
        "tracciati bianchi, che non si vedono": (NOTA + storti_in(300, 200, colore="1 g"), ZONA_NOTA, []),
        "un fondo sotto il testo": ("q 480 0 0 300 60 110 cm /X1 Do Q " + NOTA, ZONA_NOTA, []),
        "lettere disegnate, che il PDF non porta": ("".join(storti_in(60, y, quanti=60, largo=450, alto=8) for y in range(120, 400, 12)), ZONA_NOTA, []),
        "un logo in una testata": (storti_in(100, 650) + "BT /F1 9 Tf 1 0 0 1 60 610 Tm (The journal) Tj ET ", [zona("header", r_(50, 600, 560, 730), "The journal")], []),
        "tre fotografie nelle celle di una tabella": (RIGHE_CELLE + "".join(f"q 110 0 0 70 {x} 200 cm /X1 Do Q " for x in (70, 240, 410)), ZONA_TABELLA, [[70, 200, 180, 270], [240, 200, 350, 270], [410, 200, 520, 270]]),
        "una tabella che e' tutta un'immagine": ("q 480 0 0 280 60 120 cm /X1 Do Q ", ZONA_TABELLA, []),
        "i filetti e i fondi delle celle, uno sfumato": (RIGHE_CELLE + "0.9 g " + "".join(f"60 {200 + 40 * k} 480 18 re f " for k in range(4)) + "0 g q 60 380 480 34 re W n /X0 sh Q " + "".join(f"60 {180 + 20 * k} 480 0.6 re f " for k in range(12)), ZONA_TABELLA, []),
        "un disegno che un'immagine mostra": (righe_di_testo(60, 400, 4) + storti_in(200, 200), ZONA_NOTA, None)}
    storti = {}
    for nome, (contenuto, zone, attesi) in NEL_TESTO.items():
        f = fogli([contenuto], [SFUMATURA, IMMAGINE])[0]
        trovati_ = [in_punti(r) for r in F.disegno_nel_testo(f, {"blocks": zone}, [] if attesi is not None else [r_(195, 195, 295, 265)])]
        if len(trovati_) != len(attesi or []) or any(min(max(abs(a - b) for a, b in zip(x, y)) for y in trovati_) > 6 for x in attesi or []):
            storti[nome] = (trovati_, attesi)
    esito("un disegno dentro una zona di testo si trova, e cio' che un testo porta da se' no: " + "; ".join(NEL_TESTO), not storti, storti)

    # i disegni nelle celle di una tabella: piccoli, con una lettera o due; e cio' che in una tabella non e' un disegno
    def cerchio(x: int, y: int, raggio: int) -> str:
        k = 0.55 * raggio
        return f"{x - raggio} {y} m {x - raggio} {y + k} {x - k} {y + raggio} {x} {y + raggio} c {x + k} {y + raggio} {x + raggio} {y + k} {x + raggio} {y} c {x + raggio} {y - k} {x + k} {y - raggio} {x} {y - raggio} c {x - k} {y - raggio} {x - raggio} {y - k} {x - raggio} {y} c S "
    tonde = "".join(f"{x} {y} m {x - 4} {y + 8} {x - 4} {y + 16} {x} {y + 24} c S {x + 40} {y} m {x + 44} {y + 8} {x + 44} {y + 16} {x + 40} {y + 24} c S BT /F1 9 Tf 1 0 0 1 {x + 3} {y + 8} Tm (T1 - T2) Tj ET " for x in (90, 150, 250, 310, 420) for y in (150, 200, 250, 300))
    # la sezione di un tubo, che spesso e' un rettangolo: un fondo grigio, e il contorno. E cio' che le somiglia: il fondo di una cella vuota, le celle di
    # una griglia, una parola riquadrata, le parentesi quadre di una matrice
    def ret(x, y, largo, alto, come="S") -> str:
        return f"{x} {y} {largo} {alto} re {come} "
    SEZIONI = "".join("0.78 g " + ret(80, y, largo, alto, "f") + "0 g " + ret(80, y, largo, alto) for y, largo, alto in ((340, 12, 12), (300, 22, 10), (260, 28, 15), (220, 28, 10), (180, 35, 11)))
    NUMERI_ = "".join(f"BT /F1 9 Tf 1 0 0 1 {x} {y + 2} Tm (3.73) Tj ET " for x in (260, 430) for y in (340, 300, 260, 220, 180))
    LARGHE = ((60, 170), (230, 170), (400, 135))
    A_RETTANGOLI = "".join(ret(x, y, largo, 40) for x, largo in LARGHE for y in range(130, 410, 40))
    CELLE = {
        "cinque sezioni fatte di soli rettangoli": (RIGHE_CELLE + NUMERI_ + SEZIONI, True),
        "le stesse nelle celle di una griglia di rettangoli": (RIGHE_CELLE + NUMERI_ + SEZIONI + "".join(ret(x, y, largo, 40) for x, largo in LARGHE for y in range(166, 386, 40)), True),
        "una parete sola, di quattro strati che si toccano": (RIGHE_CELLE + NUMERI_ + "".join(ret(80 + 12 * k, 260, 12, 14) for k in range(4)), True),
        "due rettangoli soli": (RIGHE_CELLE + ret(80, 300, 22, 10) + ret(80, 260, 22, 10), False),
        "il fondo colorato delle celle vuote": (RIGHE_CELLE + "0.97 0.6 0.48 rg " + "".join(ret(x, y, 100, 16, "f") for x in (240, 410) for y in range(150, 370, 30)) + "0 g ", False),
        "una griglia di rettangoli, quasi tutta vuota": (RIGHE_CELLE + A_RETTANGOLI, False),
        "celle vuote riquadrate sopra i filetti": (RIGHE_CELLE + NUMERI_ + "".join(ret(60, y, 480, 0.6, "f") for y in range(130, 410, 40)) + "".join(ret(60, y, 170, 40) for y in (170, 250, 330)), False),
        "tre parole riquadrate": (RIGHE_CELLE + "".join(ret(240, y, 40, 14) + f"BT /F1 9 Tf 1 0 0 1 244 {y + 4} Tm (Gel) Tj ET " for y in (320, 260, 200)), False),
        "le parentesi quadre di una matrice": (RIGHE_CELLE + "".join(f"{x + 5} {y} m {x} {y} l {x} {y + 26} l {x + 5} {y + 26} l S " for x in (240, 300, 410) for y in (320, 260, 200)), False),
        "un cerchio in una cella, con la sua lettera": (RIGHE_CELLE + cerchio(300, 250, 14) + "BT /F1 9 Tf 1 0 0 1 297 262 Tm (D) Tj ET ", True),
        "una fotografia piccola": (RIGHE_CELLE + "q 40 0 0 30 250 200 cm /X1 Do Q ", True),
        "le parentesi disegnate delle formule": (RIGHE_CELLE + tonde, False),
        "una graffa alta quanto tre righe": (RIGHE_CELLE + "200 150 m 190 170 206 180 196 190 c 206 200 190 210 200 230 c S ", False),
        "il fondo arrotondato di una riga": (RIGHE_CELLE + "0.9 g 65 382 m 60 386 60 396 65 400 c 535 400 l 540 396 540 386 535 382 c f 0 g ", False),
        "un segno di spunta": (RIGHE_CELLE + "300 200 m 303 196 l 310 208 l S ", False),
        "filetti e fondi": (RIGHE_CELLE + "0.9 g 60 200 480 18 re f 0 g " + "".join(f"60 {180 + 20 * k} 480 0.6 re f " for k in range(12)), False),
        "la tabella intera in un'immagine": ("q 480 0 0 300 58 112 cm /X1 Do Q ", False)}
    storti = {}
    for nome, (contenuto, attesa) in CELLE.items():
        f = fogli([righe_di_testo(60, 700, 10) + contenuto], [SFUMATURA, IMMAGINE])[0]
        visto = F.tabelle_disegnate(f, {"blocks": [*ZONA_TABELLA, zona("text", r_(58, 580, 300, 712), LUNGA)]})
        if list(visto) != [0] * attesa or attesa and any(abs(a - b) > 4 for a, b in zip(in_punti(visto[0]), [55, 110, 545, 420])):
            storti[nome] = visto
    esito("di una tabella che porta disegni nelle celle si salva anche l'immagine, e di una con soli filetti, fondi, celle vuote e formule no: " + "; ".join(CELLE), not storti, storti)

    # due grafici uno sotto l'altro, e la didascalia di quello di sopra, che il PDF porta scritta piu' in piccolo, la lettura l'ha persa
    def bassa(x, y, da=0.05, alto=100) -> str:
        """Un grafico alto un ottavo della pagina, o meno, con due assi, le tacche, i numeri e il nome dell'asse; la curva comincia a quella parte della larghezza."""
        su = alto / 5
        tacche = "".join(f"{x - 3} {y + su * k} m {x} {y + su * k} l S {x + 40 * k} {y - 3} m {x + 40 * k} {y} l S BT /F1 7 Tf 1 0 0 1 {x - 15} {y + su * k - 2} Tm ({10 * k}) Tj ET BT /F1 7 Tf 1 0 0 1 {x + 40 * k - 3} {y - 12} Tm ({5 * k}) Tj ET " for k in range(1, 5))
        curva = " ".join(f"{x + 200 * (da + (0.95 - da) * k / 5):.0f} {y + alto * v / 100:.0f} {'l' if k else 'm'}" for k, v in enumerate((30, 60, 45, 80, 65, 90)))
        return f"0.8 w {x} {y} m {x} {y + alto} l S {x} {y} m {x + 200} {y} l S {tacche}{curva} S BT /F1 8 Tf 1 0 0 1 {x + 85} {y - 24} Tm (Time \\(h\\)) Tj ET "
    f = fogli([righe_di_testo(60, 760, 3) + bassa(100, 580) + "BT /F1 8 Tf 1 0 0 1 100 540 Tm (Fig. 5. The uptake of the gel.) Tj ET " + bassa(100, 400) + "BT /F1 8 Tf 1 0 0 1 100 360 Tm (Fig. 6. The heat of the bed.) Tj ET "])[0]
    letta_ = {"blocks": [zona("text", r_(58, 732, 300, 772), LUNGA), blocco("chart", ("body", r_(82, 554, 304, 682))), blocco("chart", ("body", r_(82, 374, 304, 502)), ("caption", r_(98, 356, 240, 370), "Fig. 6. The heat of the bed."))]}
    x = [(x["nome"], in_punti(x["riquadro"])[1::2], bool(x["a_pezzi"])) for x in F.figure_della_pagina(f, letta_)]
    esito("una didascalia che la lettura ha perso divide due figure, e quella di sopra non prende il nome dell'altra", [(a, c) for a, _, c in x] == [(None, False), ("Fig. 6", False)] and x[0][1][0] >= 550 and x[1][1][1] <= 505, x)
    # il secondo pannello la lettura l'ha saltato: l'immagine lo prende, con il nome del suo asse
    f = fogli([righe_di_testo(60, 760, 3) + bassa(100, 580) + bassa(100, 440) + "BT /F1 8 Tf 1 0 0 1 100 396 Tm (Fig. 5. The uptake of the gel.) Tj ET "])[0]
    letta_ = {"blocks": [zona("text", r_(58, 732, 300, 772), LUNGA), blocco("chart", ("body", r_(82, 554, 304, 682))), zona("text", r_(98, 392, 240, 406), "Fig. 5. The uptake of the gel.")]}
    x = [in_punti(x["riquadro"]) for x in F.figure_della_pagina(f, letta_)]
    esito("un pannello saltato sotto quello letto sta nell'immagine con i suoi numeri e il nome del suo asse", len(x) == 1 and 408 <= x[0][1] <= 416 and x[0][3] >= 680, x)
    # un grafico basso saltato nella colonna destra: l'asse verticale non arriva a essere un filetto, la curva comincia lontano, e i numeri stanno piu'
    # vicini alla colonna accanto
    letta_ = {"blocks": [zona("text", r_(58, 288, 312, 770), LUNGA), zona("text", r_(330, 446, 548, 460), "Figure 2. The uptake of the gel at five pressures.")]}
    f = [fogli([righe_di_testo(60, 760, 40) + bassa(345, 500, 0.2, alto) + "BT /F1 9 Tf 1 0 0 1 332 450 Tm (Figure 2. The uptake of the gel at five pressures.) Tj ET "])[0] for alto in (100, 80)]
    x = [[in_punti(y["bbox"]) for y in F.disegno_fuori(y, letta_, [])] for y in f]
    esito("un grafico basso saltato si ritrova intero, con gli assi e i numeri, anche se la curva comincia lontano dall'asse", all(len(y) == 1 and all(abs(a - b) <= 6 for a, b in zip(y[0], [328, 474, 547, alto])) for y, alto in zip(x, (602, 582))), x)
    # due assi fanno angolo; non lo fanno un filetto della pagina con cio' che gli sta sotto: un tratto lontano dai suoi capi, un disegno largo, un'icona
    FILETTO_ = [0.10, 0.50, 0.90, 0.502]
    ANGOLI = {"l'asse verticale a sinistra": ([0.095, 0.40, 0.105, 0.50], True), "a destra, sotto": ([0.89, 0.502, 0.905, 0.60], True), "in mezzo": ([0.50, 0.40, 0.51, 0.50], False), "un disegno largo": ([0.10, 0.30, 0.50, 0.50], False),
              "un'icona": ([0.10, 0.47, 0.14, 0.50], False), "staccato": ([0.095, 0.38, 0.105, 0.48], False)}
    x = {k: F._fanno_angolo(FILETTO_, r) for k, (r, _) in ANGOLI.items()}
    y = [F._fanno_angolo(*([b, a, d, c] for a, b, c, d in q)) for q in ((FILETTO_, [0.095, 0.40, 0.105, 0.50]), (FILETTO_, [0.50, 0.40, 0.51, 0.50]))]
    esito("un filetto e un tratto piu' corto sono gli assi di un grafico se il tratto e' lungo quanto un disegno, stretto, e lo tocca a un capo", x == {k: v for k, (_, v) in ANGOLI.items()} and y == [True, False], (x, y))

    # un grafico saltato nella colonna destra: gli assi vanno molto oltre i dati, i numeri e il nome dell'asse stanno vicino alla didascalia
    f = fogli([righe_di_testo(60, 760, 40) + assi_(332, 560, 205, 150) + "360 590 m 390 640 l 420 620 l 450 660 l 470 680 l S BT /F1 10 Tf 1 0 0 1 400 536 Tm (Pressure) Tj ET BT /F1 9 Tf 1 0 0 1 312 516 Tm (Figure 2. The uptake at five pressures.) Tj ET "])[0]
    letta_ = {"blocks": [zona("text", r_(58, 288, 290, 770), LUNGA), blocco("text", (r_(310, 512, 530, 526), "Figure 2. The uptake at five pressures."))]}
    x = [y["bbox"] for y in F.disegno_fuori(f, letta_, [])]
    esito("un grafico saltato si ritrova intero, con i suoi assi, i numeri e il nome dell'asse, e accanto ha la sua didascalia",
          len(x) == 1 and all(abs(a - b) <= 6 for a, b in zip(in_punti(x[0]), [312, 534, 541, 714])) and x[0][3] >= 1 - 536 / 800 and F.posto_nel_testo(x[0], letta_) == (1, "Figure 2"), [in_punti(y) for y in x])

    # il margine di un ritaglio si ferma prima della riga di testo che confina con il disegno, e lascia il suo posto dove non ce n'e'
    f = fogli([righe_di_testo(60, 402.5, 1) + righe_di_testo(60, 290, 1) + "0.5 g 60 300 200 100 re f 0 g"])[0]
    m = [round(v, 1) for v in (lambda r: (600 * r[0], 800 * (1 - r[3]), 600 * r[2], 800 * (1 - r[1])))(f.con_il_margine(r_(60, 300, 260, 400)))]
    esito("il margine di un ritaglio si ferma prima di una riga di testo, sopra e sotto", m[0] == 57.6 and 297 < m[1] <= 300 and m[2] == 262.4 and 400 <= m[3] < 402, m)

    f = fogli(["q 330 210 180 100 re W n 300 0 0 200 270 160 cm /X0 Do Q "], [IMMAGINE])[0]
    x = in_punti(F.figure_della_pagina(f, {"blocks": [blocco("image", ("body", r_(340, 215, 500, 305)), ("caption", r_(330, 180, 510, 195), "Fig. 2. The film."))]})[0]["riquadro"])
    esito("di un'immagine ritagliata il contorno e' cio' che se ne vede", all(abs(a - b) <= 4 for a, b in zip(x, [330, 210, 510, 310])), x)

    # le linee lunghe: quella del disegno, che esce da un lato, e quella che la rivista mette sopra la figura, larga quanto la colonna e a pochi punti dalla
    # cornice del grafico; e una della pagina, che lo tocca appena
    f = [fogli([f"1 w 100 300 200 120 re S 100 330 m 160 400 l 220 350 l 290 410 l S {x} " + "BT /F1 9 Tf 1 0 0 1 100 280 Tm (Fig. 4. The uptake.) Tj ET " + righe_di_testo(330, 420, 12)])[0]
         for x in ("0.8 w 86 400 m 290 400 l S", "0.8 w 80 428 m 330 428 l S", "0.8 w 20 310 m 130 310 l S")]
    letta_ = {"blocks": [blocco("chart", ("body", r_(97, 297, 303, 423)), ("caption", r_(98, 276, 200, 290), "Fig. 4. The uptake.")), zona("text", r_(328, 280, 560, 432), LUNGA)]}
    x = [in_punti(F.figure_della_pagina(y, letta_)[0]["riquadro"]) for y in f]
    esito("una linea del disegno che esce da un lato si prende intera; quella che la rivista mette sopra la figura, e una che la tocca appena, no", abs(x[0][0] - 84) <= 2 and all(abs(a - b) <= 4 for y in x[1:] for a, b in zip(y, [96, 296, 304, 424])), x)

    # la verifica: una pagina con tre immagini senza nome e le loro didascalie non e' l'elenco delle figure, che di immagini non ne ha
    def sole_(*blocchi_) -> list[str]:
        """I nomi delle didascalie di cui la verifica dice che non hanno la loro figura, in una pagina con quei paragrafi e tre didascalie stampate."""
        dette = []
        finta = types.SimpleNamespace(md=list(blocchi_), elementi=[{"tipo": "figura" if x.startswith("![") else "didascalia", "fonti": [{"p": 0, "i": k, "s": None, "bbox": [0.1, 0.1 * k, 0.5, 0.1 * k + 0.05]}]} for k, x in enumerate(blocchi_)],
                                      fuori_noti={"1": {"stampate": [{"nome": f"Fig. {k}", "riquadro": [0.1, 0.1, 0.5, 0.12], "caratteri": []} for k in (1, 2, 3)]}}, DIDASCALIA_SOLA="", punto=lambda *a, **_: dette.append(a[4]))
        V.Verifica.didascalie_sole(finta)
        return sorted(dette)
    SENZA_NOME_, ELENCO_ = "![Figure without caption](figures/p001-fig01.png)", [f"Fig. {k}. The gel after the wash." for k in (1, 2, 3)]
    visti = [sole_(*(y for x in ELENCO_ for y in (SENZA_NOME_, x))), sole_(*(y for k, x in enumerate(ELENCO_, 1) for y in (f"![Fig. {k}](figures/p001-fig0{k}.png)", x))), sole_(*ELENCO_)]
    esito("di tre didascalie accanto a tre immagini senza nome la verifica dice che non hanno la loro figura; di tre in fila senza un'immagine, che sono un elenco, no", visti == [["Fig. 1", "Fig. 2", "Fig. 3"], [], []], visti)

    # la lettura ha visto il grafico piu' stretto: gli assi e le tacche a sinistra, e un segno sopra una barra, restano fuori dal suo riquadro
    segno = "".join(f"{435 + 5 * k} 334 m {438 + 5 * k} 342 l S " for k in range(3))
    f = fogli([grafico(320, 200) + segno + righe_di_testo(320, 170, 3) + righe_di_testo(320, 380, 2)])[0]
    stretta = {"blocks": [blocco("chart", ("body", r_(330, 210, 515, 318)), ("caption", r_(318, 140, 560, 180), "Fig. 1. The bars, and the line of the mean.")), zona("text", r_(318, 364, 560, 392), LUNGA)]}
    x = F.figure_della_pagina(f, stretta)[0]
    esito("il contorno di una figura a tratti arriva agli assi e al segno sopra una barra che la lettura ha lasciato fuori, e si ferma prima del testo",
          all(abs(a - b) <= 6 for a, b in zip(in_punti(x["riquadro"]), [316, 200, 516, 342])) and x["nome"] == "Fig. 1" and F.disegno_fuori(f, stretta, [x["riquadro"]]) == [], in_punti(x["riquadro"]))

print(f"PROVE DELLE FIGURE: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

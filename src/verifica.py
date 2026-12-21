"""verifica.py - controlla che il .md prodotto da pdf2md.py corrisponda al PDF originale.

Uso (con il Python dell'ambiente MinerU):
    <python di MinerU> -I src/verifica.py <cartella/file.pdf> [--nome 01-introduction]

Che cosa confronta:
    A  il testo scritto nel PDF (caratteri, posizione e font, letti con pypdfium2)
    B  il .md, blocco per blocco; _raw/mappa.json dice da quale zona del PDF viene ogni blocco

Che cosa produce, in _raw:
    verifica[-nome].json   tutti i risultati, per i programmi
    verifica[-nome].md     riepilogo e punti da guardare, per le persone
    e quello che la verifica tiene per se' e per la persona: il registro, con il suo file di confronto
    confronto-registro[-nome].json, che persona.py scrive per riconoscere la correzione di una persona, la
    tabella dei simboli, i ritagli, il campione, le correzioni confermate e lo stato

Regole:
    - il testo del PDF che il .md non deve portare non apre punti, e i conteggi del rapporto lo contano: le testate,
      i numeri di pagina e d'apertura di capitolo, il testo invisibile sulla pagina, il testo dentro una figura o
      attaccato a una figura fuori dalle zone, e le zone che MinerU scarta quando si ripetono in due pagine a meno
      delle cifre o sono numeri;
    - dove il PDF non ha testo scritto (un'etichetta o una formula disegnata) il testo del PDF manca, e il .md si
      confronta con la lettura ottica C: se hanno le stesse lettere e cifre non si apre un punto, e i conteggi lo dicono;
    - nel testo che il .md porta nessuna tolleranza: ogni differenza di lettere o cifre e' un punto da guardare, salvo una parola intera
      di almeno quattro lettere che il PDF scrive in minuscolo e il .md in maiuscolo, quando la lettura
      ottica C la legge maiuscola come il .md (il maiuscoletto: «chapter» che si vede «CHAPTER»), e le lettere
      che solo il .md porta dove il PDF ha un carattere senza codice, quando le ha scritte una correzione
      approvata il cui prima aveva quel carattere (una legatura: «flow» al posto di «�ow»); e il carattere senza codice
      di una legatura nel PDF si scioglie nella legatura che da' una parola letta da MinerU nel documento; e in una
      formula, in linea o a parte, si confronta quali lettere e cifre ci sono e quante, non il loro ordine, perche'
      il testo del PDF scrive una formula nell'ordine in cui la disegna, non in quello del LaTeX: due cifre scambiate
      dentro una formula non fanno un punto;
    - questo programma non scrive nel .md: con --aggiorna lancia pdf2md.py, che lo rigenera applicando le
      correzioni confermate; e a ogni giro completo, con o senza --aggiorna (non con --riga, che serve alle
      prove), riscrive la riga della verifica in index.md, che sta accanto al .md, fuori da _raw, se
      index.md c'e' e ha il posto per quella riga, e se non l'ha lo dice;
    - nessuna regola scritta per un singolo PDF.

"Caratteri forti" sono lettere e cifre (comprese le lettere greche) e il punto o la virgola
tra due cifre. Tutti gli altri segni sono "deboli": nel testo del PDF sono spesso codificati
male, quindi si controllano a parte, con la tabella dei simboli. A parte si confrontano anche i segni che cambiano il
significato, come «=» e il meno, e nel testo la punteggiatura, nell'ordine: un segno fra «. , ; : ( ) [ ] ? !» perso,
cambiato o in piu' apre un punto «punteggiatura». Non contano gli spazi intorno a un segno, i segni dentro una formula,
le virgolette e gli apostrofi; un segno al bordo di una formula conta come fuori dalla formula, da tutte e due le
parti, cosi' il punto perso dopo una formula si vede. Un segno solo fra «. , ; :» perso subito dopo una formula in
linea lo rimette una regola generale, dove le finestre del punto hanno la sua forma e la pagina e il blocco la
confermano: il punto nasce con la correzione, il registro lo chiude con il nome della regola, e il segno entra nel .md
per la via delle correzioni confermate. Allo stesso modo una regola generale toglie gli spazi fra il «$» che chiude una
formula in linea e una virgola o un punto, dove lo strato di testo del PDF porta il segno senza spazio e il disegno
della pagina lo mette accanto al carattere prima: il punto «spazio prima del segno» nasce con la correzione, e il
registro lo chiude con il nome della regola e la prova. Ogni altro spazio prima di una virgola o di un punto, fuori
dalle formule, dal codice e dagli indirizzi, lo toglie una regola fissa, anche dove il PDF lo porta: la virgola e il
punto si attaccano al carattere che li precede, senza che la pagina lo confermi. Toglie i soli spazi della riga, non
l'a capo, e lascia com'e' il segno in testa a una riga, a una cella o dopo i segni del Markdown, il punto dopo un
numero in testa alla riga, il segno dopo un commento o un indirizzo, il segno attaccato a cio' che lo segue e i
puntini di sospensione. Il punto «spazio prima della virgola o del punto» nasce con la correzione, il registro lo
chiude con il nome della regola fissa, e gli spazi escono dal .md per la via delle correzioni confermate.
"""

import argparse
import bisect
import collections
import csv
import ctypes
import datetime
import difflib
import hashlib
import html as html_mod
import io
import json
import math
import os
import re
import sys
import unicodedata
from pathlib import Path

import random

import pypdfium2 as pdfium
import pypdfium2.raw as raw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf2md  # noqa: E402  (stesse regole di pdf2md.py: tabelle e fasce di margine)
import persona  # noqa: E402  (il registro si legge e si scrive da li')

TOL_DENTRO = 0.002   # un carattere e' "dentro" una zona se il suo centro ci sta, con questa tolleranza
TOL_VICINO = 0.006   # altrimenti va alla zona piu' vicina, se dista meno di cosi' (frazione di pagina)
# il ritaglio del campione di un gruppo su due pagine: il giallo sulla frase, lo stesso del controllo, e la fascia
# bianca, in pixel, fra i due pezzi, con la riga del taglio a meta'
GIALLO_CAMPIONE = (255, 226, 64)
SEPARATORE_CAMPIONE = 24

# ---------------------------------------------------------------- caratteri

CANONICI = {"\u2206": "\u0394", "\u2211": "\u03a3", "\u220f": "\u03a0", "\u2126": "\u03a9",
            "\u0192": "f"}  # U+0192 e' la f corsiva con cui molti font scrivono le funzioni e il fattore d'attrito


def norm(ch: str) -> str:
    """Forma unica di un carattere: legature sciolte, varianti greche e matematiche unificate.
    Un carattere codificato male (per esempio ¼ al posto di =) si sistema con la tabella dei simboli
    prima di arrivare qui: qui ogni carattere vale per quello che dice il suo codice."""
    return unicodedata.normalize("NFKC", CANONICI.get(ch, ch))


def coreano(c: str) -> bool:
    o = ord(c[0]) if c else 0
    return 0xAC00 <= o <= 0xD7A3 or 0x1100 <= o <= 0x11FF or 0x3130 <= o <= 0x318F


def forti_di(testo: str) -> list[tuple[str, int]]:
    """Caratteri forti di un testo, ciascuno con la posizione nel testo d'origine.
    Punto e virgola contano solo se stanno attaccati tra due cifre."""
    out = []
    n = len(testo)
    for k, ch in enumerate(testo):
        if ch in ".," and 0 < k < n - 1 and testo[k - 1].isdigit() and testo[k + 1].isdigit():
            out.append((ch, k))
            continue
        for c in norm(ch):
            if c.isalnum():
                out.append((c, k))
    return out


# Segni che cambiano il significato: si controllano anche loro. Nel testo normale il trattino "-"
# non conta (serve anche a dividere le parole); nelle formule vale come segno meno.
# la barra verticale (valore assoluto, "dato che") conta nel testo e nelle formule in linea; nelle formule
# a parte no: li' il PDF spesso la disegna come una linea, senza carattere (vedi gruppo_formula)
SEGNI_CHIAVE = set("=+±∓×<>≤≥≠≈|∣")
MENO = set("−-–‐")
SEGNI_SCRITTI = {"⁻": "−", "₋": "−", "⁺": "+", "₊": "+", "⁼": "=", "₌": "="}
SCRITTI_PIATTI = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎", "0123456789+−=()0123456789+−=()")


def segno(c: str, formula: bool, prima: str = "", dopo: str = "") -> str | None:
    """La forma unica di un segno chiave, oppure None se il carattere non e' un segno chiave.
    Nel testo normale un trattino vale come meno solo davanti a una cifra e non attaccato a una parola
    (per esempio "-15 °C")."""
    c = SEGNI_SCRITTI.get(c, c)  # "10⁻⁸" nel .md: il segno e' lo stesso del "−" piccolo nel PDF
    if c == "−" or (c in MENO and (formula or (dopo[:1].isdigit() and not prima[-1:].isalnum()))):
        return "−"
    if c in "|∣":
        return "|"
    if c in SEGNI_CHIAVE:
        return c
    if c in "-‐" and prima[-1:].isalpha() and dopo[:1].isalpha():
        return "‐"  # trattino tra due lettere (parole composte come "hot-wire")
    return None


def segni_di(testo: str, formula: bool) -> list[tuple[str, int]]:
    out = []
    for k, ch in enumerate(testo):
        s = segno(ch, formula, testo[k - 1] if k else "", testo[k + 1:k + 2])
        if s:
            out.append((s, k))
    return out


class Pagina:
    """Caratteri di una pagina del PDF: testo, centro (frazioni, origine in alto a sinistra), font."""

    def __init__(self, doc, pidx: int):
        pg = doc[pidx]
        self.w, self.h = pg.get_size()
        self.ruotata = pg.get_rotation() != 0
        # le posizioni dei caratteri partono dall'angolo del foglio intero; la pagina visibile
        # (quella che MinerU ha letto) puo' essere un ritaglio spostato
        x_or, y_or, _, _ = pg.get_bbox()
        tp = pg.get_textpage()
        n = tp.count_chars()
        buf = ctypes.create_string_buffer(256)
        flags = ctypes.c_int()
        self.ch: list[str] = []
        self.cx: list[float] = []
        self.cy: list[float] = []
        self.font: list[str] = []
        self.err: list[bool] = []
        self.x0: list[float] = []   # bordo sinistro e destro del carattere (frazioni della pagina)
        self.x1: list[float] = []
        self.alt: list[float] = []  # altezza della riga (frazione dell'altezza della pagina)
        self.taglia: list[float] = []  # grandezza vera del carattere, in punti
        self.base: list[float] = []    # linea di base del carattere, in punti (cresce verso l'alto)
        self.orx: list[float] = []     # origine orizzontale del carattere, in punti (serve per il testo di traverso)
        matrice = raw.FS_MATRIX()
        ox, oy = ctypes.c_double(), ctypes.c_double()
        for i in range(n):
            u = raw.FPDFText_GetUnicode(tp, i)
            # scatola "larga": alta quanto la riga intera, cosi' un punto o una virgola
            # (che stanno sulla linea di base) cadono nella stessa zona delle lettere vicine
            l, b, r, t = tp.get_charbox(i, loose=True)
            k = raw.FPDFText_GetFontInfo(tp, i, buf, 256, ctypes.byref(flags))
            self.ch.append(chr(u))
            self.cx.append(((l + r) / 2 - x_or) / self.w)
            self.cy.append(1 - ((b + t) / 2 - y_or) / self.h)
            self.x0.append((l - x_or) / self.w)
            self.x1.append((r - x_or) / self.w)
            self.alt.append((t - b) / self.h)
            # la grandezza scritta nel PDF va moltiplicata per la scala della matrice del testo
            raw.FPDFText_GetMatrix(tp, i, ctypes.byref(matrice))
            self.taglia.append(raw.FPDFText_GetFontSize(tp, i) * math.hypot(matrice.c, matrice.d))
            raw.FPDFText_GetCharOrigin(tp, i, ctypes.byref(ox), ctypes.byref(oy))
            self.base.append(oy.value)
            self.orx.append(ox.value)
            self.font.append(buf.raw[: max(k - 1, 0)].decode("utf-8", "replace") if k > 0 else "")
            self.err.append(bool(raw.FPDFText_HasUnicodeMapError(tp, i)))
        # Una lettera matematica (U+1D400-U+1D7FF: la beta grassetta corsiva e' U+1D737) arriva dal PDF con la
        # cifra davanti tagliata: U+D737, che e' una sillaba coreana. Se sta da sola in mezzo a testo non
        # coreano (le sillabe vere stanno in fila), si rimette la cifra e si legge la lettera
        for i in range(n):
            if 0xD400 <= ord(self.ch[i]) <= 0xD7FF:
                vicini = [self.ch[j] for j in (i - 1, i + 1) if 0 <= j < n and not self.ch[j].isspace()]
                intera = unicodedata.normalize("NFKC", chr(ord(self.ch[i]) + 0x10000))
                if not any(coreano(v) for v in vicini) and len(intera) == 1 and intera != chr(ord(self.ch[i]) + 0x10000):
                    self.ch[i] = intera
        self.originale = list(self.ch)  # come li dice il PDF, prima della tabella dei simboli
        self.tradotti: set[int] = set()
        self.refusi_l = self.l_nei_numeri()
        self.legature = self.sciogli_legature()
        self.l_come_uno()

    VOCABOLARIO: set[str] = set()   # lo imposta Verifica: le parole lette da MinerU in tutto il documento
    LEGATURE = ("fi", "fl", "ff", "ffi", "ffl")

    def sciogli_legature(self) -> dict[int, str]:
        """Le legature che il PDF scrive senza codice («\\x1fber» per «fiber»): si prova fi, fl, ff, ffi e ffl al
        posto del carattere e si tiene la sola che da' una parola letta da MinerU nel documento. La parola si
        prende tra le lettere attaccate; se dopo il carattere c'e' un a capo del file (succede nelle tabelle di
        traverso: «\\x1fl», a capo, «m»), si prova anche unendo la riga dopo, ma solo se senza unire non va."""
        voc = Pagina.VOCABOLARIO
        if not voc:
            return {}
        o, n = self.originale, len(self.originale)
        out = {}
        for i in range(n):
            c = o[i]
            if not (c and ord(c[0]) < 32 and c not in "\r\n\t\x02"):
                continue
            j = i - 1
            while j >= 0 and o[j].isalpha():
                j -= 1
            prima = "".join(o[j + 1:i])
            k = i + 1
            while k < n and o[k].isalpha():
                k += 1
            dopo = "".join(o[i + 1:k])
            varianti = [dopo]
            if k + 1 < n and o[k] == "\r" and o[k + 1] == "\n":
                m = k + 2
                while m < n and o[m].isalpha():
                    m += 1
                varianti.append(dopo + "".join(o[k + 2:m]))
            if not prima and not dopo:
                continue
            # una legatura e' scritta nello stesso carattere tipografico delle lettere che ha accanto; il puntino
            # di Ė (font MT-Extra, stesso codice 0x1F) no: senza questa condizione «E» + «ff» diventerebbe «Eff»
            accanto = [x for x in (i - 1, i + 1) if 0 <= x < n and o[x].isalpha()]
            if not accanto or any(self.font[x] != self.font[i] for x in accanto):
                continue
            for d in varianti:
                buone = [leg for leg in self.LEGATURE if (prima + leg + d).lower() in voc]
                if len(buone) == 1:
                    out[i] = buone[0]
                    break
        return out

    def l_nei_numeri(self) -> list[int]:
        """Le «l» stampate dentro un numero («l00», «l50», «l200»): una «l» seguita subito da una cifra della
        stessa grandezza e sulla stessa riga, e non preceduta da una lettera. Sono refusi dell'originale: per
        regola generale valgono la cifra 1, e il registro annota che cosa e' stampato."""
        o, n = self.originale, len(self.originale)
        return [i for i in range(n - 1) if o[i] == "l" and o[i + 1].isdigit()
                and abs(self.taglia[i + 1] - self.taglia[i]) <= 0.3 and abs(self.base[i + 1] - self.base[i]) <= 0.5
                and not (i > 0 and o[i - 1].isalpha())]

    def l_come_uno(self):
        for i in self.refusi_l:
            self.ch[i] = "1"
            self.tradotti.add(i)
        for i, leg in getattr(self, "legature", {}).items():
            self.ch[i] = leg
            self.tradotti.add(i)

    def traduci(self, tabella: dict[tuple[str, str], str]):
        """Applica la tabella dei simboli: (font, carattere del PDF) -> che cosa vale davvero."""
        self.ch = list(self.originale)
        self.tradotti = set()
        for n, (f, c) in enumerate(zip(self.font, self.originale)):
            if (f, c) in tabella:
                self.ch[n] = tabella[(f, c)]
                self.tradotti.add(n)
                # "≠" fatto con una barra sopra un "=": il "=" che segue fa parte dello stesso segno
                if self.ch[n] == "≠":
                    m = n + 1
                    while m < len(self.ch) and self.originale[m].isspace():
                        m += 1
                    if m < len(self.ch) and self.originale[m] == "=":
                        self.ch[m] = ""
                        self.tradotti.add(m)
        self.l_come_uno()

    def forti(self, indici: list[int]) -> list[tuple[str, int]]:
        """Caratteri forti tra quelli indicati, con l'indice del carattere di pagina."""
        out = []
        ch = self.ch
        n = len(ch)
        for k in indici:
            c0 = ch[k]
            if c0 in ".,":
                # attaccato tra due cifre: si guarda il carattere prima e quello dopo nella pagina
                if 0 < k < n - 1 and ch[k - 1][-1:].isdigit() and ch[k + 1][:1].isdigit():
                    out.append((c0, k))
                elif self.tra_due_cifre(k):
                    out.append((c0, k))
                continue
            for c in norm(c0) if len(c0) == 1 else "".join(norm(x) for x in c0):
                if c.isalnum():
                    out.append((c, k))
        return out

    def tra_due_cifre(self, k: int) -> bool:
        """Il punto o la virgola k sta tra due cifre per posizione, anche se nell'ordine del file non le ha
        accanto? Certi PDF scrivono «0» e «.05» in due pezzi lontani nel file ma attaccati sulla pagina. Si
        guardano i due caratteri piu' vicini (spazi esclusi): devono essere cifre, attaccate al punto (a circa
        mezzo corpo dal suo centro) e da parti opposte. Non dipende dal verso in cui e' stampato il testo."""
        LATO = 24.0   # lato dei riquadri della griglia, in punti: piu' di un corpo di qualunque testo normale
        if not hasattr(self, "_punti"):
            # i caratteri della pagina in una griglia a riquadri, per trovare i vicini senza scorrerli tutti
            self._punti = [(self.cx[i] * self.w, self.cy[i] * self.h) for i in range(len(self.ch))]
            self._griglia: dict[tuple[int, int], list[int]] = {}
            for i, (px, py) in enumerate(self._punti):
                if self.ch[i].strip():
                    self._griglia.setdefault((int(px // LATO), int(py // LATO)), []).append(i)
        x, y = self._punti[k]
        # «attaccato»: dal centro del punto al centro di una cifra attaccata c'e' circa 0,4 di corpo; se in
        # mezzo c'e' uno spazio («0, 0.25», «nel 2005. 12 pezzi») diventano almeno 0,6. Il limite sta in mezzo
        raggio = min(0.52 * max(self.taglia[k], 4.0), LATO)
        gx, gy = int(x // LATO), int(y // LATO)
        vicini = []
        for a in (gx - 1, gx, gx + 1):
            for b in (gy - 1, gy, gy + 1):
                for i in self._griglia.get((a, b), ()):
                    if i == k:
                        continue
                    dx, dy = self._punti[i][0] - x, self._punti[i][1] - y
                    d = dx * dx + dy * dy
                    if d <= raggio * raggio:
                        vicini.append((d, dx, dy, i))
        if len(vicini) < 2:
            return False
        vicini.sort()
        (_, ax, ay, a), (_, bx, by, b) = vicini[0], vicini[1]
        return self.ch[a][-1:].isdigit() and self.ch[b][:1].isdigit() and ax * bx + ay * by < 0

    def zona(self, indici: list[int], quanti: int = 200) -> str:
        """Il testo dei soli caratteri indicati (non quello che li segue nella pagina)."""
        s = "".join(self.ch[k] if self.ch[k].isprintable() else " " for k in indici[:quanti])
        return re.sub(r"\s+", " ", s).strip()

    def contesto(self, k: int, prima: int = 30, dopo: int = 30) -> str:
        s = "".join(self.ch[max(0, k - prima): k + dopo])
        return re.sub(r"\s+", " ", "".join(c if c.isprintable() else "\u25a1" for c in s))


class VistaGirata:
    """Una pagina vista nel verso in cui si legge una tabella stampata di traverso: stesse lettere, ma le
    posizioni sono girate, cosi' «da sinistra a destra» e' il verso di lettura e «dall'alto in basso» e' il
    verso in cui si succedono le righe. Tutto il resto (caratteri, font, grandezze) e' quello della pagina."""

    def __init__(self, pg: Pagina, verso: int):
        self._pg = pg
        self.verso = verso
        n = len(pg.ch)
        y0 = [pg.cy[i] - pg.alt[i] / 2 for i in range(n)]
        y1 = [pg.cy[i] + pg.alt[i] / 2 for i in range(n)]
        if verso == 90:      # si legge andando su per la pagina: le righe si succedono da sinistra a destra
            self.x0, self.x1 = [-v for v in y1], [-v for v in y0]
            self.cy = [(pg.x0[i] + pg.x1[i]) / 2 for i in range(n)]
            self.alt = [pg.x1[i] - pg.x0[i] for i in range(n)]
            self.base = [-v for v in pg.orx]
        elif verso == 270:   # si legge andando giu' per la pagina: le righe si succedono da destra a sinistra
            self.x0, self.x1 = y0, y1
            self.cy = [-(pg.x0[i] + pg.x1[i]) / 2 for i in range(n)]
            self.alt = [pg.x1[i] - pg.x0[i] for i in range(n)]
            self.base = list(pg.orx)
        else:                # capovolta
            self.x0, self.x1 = [-v for v in pg.x1], [-v for v in pg.x0]
            self.cy = [-v for v in pg.cy]
            self.alt = list(pg.alt)
            self.base = [-v for v in pg.base]
        self.cx = [(self.x0[i] + self.x1[i]) / 2 for i in range(n)]

    def __getattr__(self, nome):
        return getattr(self._pg, nome)


def verso_lettura(pg: Pagina, idx: list[int]) -> int:
    """In che verso si legge una zona: 0 (dritta), 90, 180 o 270. Si prova ogni verso e si tiene quello in cui i
    caratteri, nell'ordine in cui il PDF li elenca, vanno avanti: dentro una parola il carattere dopo sta
    piu' avanti nel verso di lettura, sulla stessa riga. Dritta vince a parita'."""
    dentro = set(idx)
    migliore, voto = 0, -1.0
    for verso in (0, 90, 270, 180):
        v = pg if verso == 0 else VistaGirata(pg, verso)
        avanti = indietro = 0
        for n in idx:
            m = n + 1
            if m not in dentro or pg.ch[n].isspace() or pg.ch[m].isspace():
                continue
            if abs(v.cy[m] - v.cy[n]) < 0.3 * max(v.alt[n], 1e-6):
                if v.x0[m] > v.x0[n]:
                    avanti += 1
                elif v.x0[m] < v.x0[n]:
                    indietro += 1
        punti = avanti / (avanti + indietro) if avanti + indietro else 0.0
        if punti > voto + 1e-9:
            migliore, voto = verso, punti
    return migliore


# ---------------------------------------------------------------- LaTeX -> caratteri visibili

GRECHE = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ",
    "eta": "η", "theta": "θ", "vartheta": "θ", "iota": "ι", "kappa": "κ", "varkappa": "κ", "lambda": "λ",
    "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "varpi": "π", "rho": "ρ", "varrho": "ρ", "sigma": "σ",
    "varsigma": "ς", "tau": "τ", "upsilon": "υ", "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ",
    "omega": "ω", "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π",
    "Sigma": "Σ", "Upsilon": "Υ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω", "sum": "Σ", "prod": "Π",
    "ell": "l", "hbar": "ħ", "imath": "i", "jmath": "j", "aa": "å", "AA": "Å", "o": "ø", "O": "Ø",
    "ss": "ß", "ae": "æ", "AE": "Æ", "l": "ł", "L": "Ł",
}
FUNZIONI = set("""ln log lg exp sin cos tan cot sec csc sinh cosh tanh coth arcsin arccos arctan max min
lim sup inf det arg deg dim gcd ker hom Pr mod bmod pmod erf""".split())
SEGNI = {
    "times": "×", "pm": "±", "mp": "∓", "cdot": "·", "cdots": "…", "ldots": "…", "dots": "…", "vdots": "⋮",
    "ddots": "⋱", "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠", "approx": "≈",
    "sim": "∼", "simeq": "≃", "cong": "≅", "equiv": "≡", "propto": "∝", "infty": "∞", "partial": "∂",
    "nabla": "∇", "int": "∫", "oint": "∮", "iint": "∬", "prime": "′", "circ": "°", "degree": "°",
    "rightarrow": "→", "to": "→", "leftarrow": "←", "leftrightarrow": "↔", "Rightarrow": "⇒",
    "Leftarrow": "⇐", "Leftrightarrow": "⇔", "longrightarrow": "→", "mapsto": "↦", "uparrow": "↑",
    "downarrow": "↓", "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆", "cup": "∪", "cap": "∩",
    "forall": "∀", "exists": "∃", "neg": "¬", "wedge": "∧", "vee": "∨", "angle": "∠", "perp": "⊥",
    "parallel": "∥", "mid": "|", "vert": "|", "Vert": "‖", "lVert": "‖", "rVert": "‖", "lvert": "|",
    "rvert": "|", "langle": "⟨", "rangle": "⟩", "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉",
    "lbrace": "{", "rbrace": "}", "lbrack": "[", "rbrack": "]", "backslash": "\\", "ast": "*",
    "star": "⋆", "bullet": "•", "div": "÷", "oplus": "⊕", "otimes": "⊗", "ll": "≪", "gg": "≫",
    "gtrsim": "≳", "lesssim": "≲", "emptyset": "∅", "dagger": "†", "ddagger": "‡", "S": "§", "P": "¶",
    "copyright": "©", "pounds": "£", "surd": "√", "top": "⊤", "bot": "⊥", "triangle": "△",
    "square": "□", "Box": "□", "checkmark": "✓", "colon": ":", "setminus": "∖", "lt": "<", "gt": ">",
    "sqrt": "√", "not": "/", "dag": "†", "textdegree": "°", "textmu": "μ", "micro": "μ",
    "textpm": "±", "texttimes": "×", "textminus": "−", "textendash": "–", "textemdash": "—",
    "textbullet": "•", "textasciitilde": "~", "textasciicircum": "^", "textbackslash": "\\",
    "textquoteright": "’", "textquoteleft": "‘", "textperthousand": "‰", "textgreater": ">",
    "textless": "<", "textbar": "|", "textunderscore": "_", "slash": "/", "hdots": "…",
    "varnothing": "∅", "Im": "ℑ", "Re": "ℜ", "wp": "℘", "aleph": "ℵ", "bigcup": "∪", "bigcap": "∩",
    "lnot": "¬", "land": "∧", "lor": "∨", "owns": "∋", "ni": "∋", "supset": "⊃", "supseteq": "⊇",
    "odot": "⊙", "ominus": "⊖", "diamond": "⋄", "bigcirc": "○", "doteq": "≐", "asymp": "≍",
    "rightleftharpoons": "⇌", "leftrightharpoons": "⇋", "rightharpoonup": "⇀", "hookrightarrow": "↪",
    "nearrow": "↗", "searrow": "↘", "prec": "≺", "succ": "≻", "preceq": "⪯", "succeq": "⪰",
    "triangleq": "≜", "therefore": "∴", "because": "∵", "flat": "♭", "sharp": "♯", "natural": "♮",
}
SENZA_SEGNO = set("""frac dfrac tfrac cfrac left right middle mathrm mathbf mathit mathsf mathtt mathcal
mathbb mathfrak mathscr boldsymbol bm pmb text textbf textit textrm textsf texttt textup textnormal
textsuperscript textsubscript operatorname bar hat tilde dot ddot dddot vec overline underline widehat
widetilde check breve acute grave overrightarrow overleftarrow quad qquad displaystyle textstyle
scriptstyle scriptscriptstyle limits nolimits big Big bigg Bigg bigl bigr Bigl Bigr biggl biggr Biggl
Biggr bigm Bigm biggm Biggm tag overbrace underbrace stackrel overset underset binom dbinom tbinom hline cline
substack mathop mathbin mathrel mathord mathopen mathclose mathpunct mathinner rm bf it cal sf tt
boxed fbox mbox hbox vbox nonumber notag centering raggedright normalsize small large Large tiny
footnotesize scriptsize left. right. space enspace thinspace negthinspace nobreakspace relax strut
mathstrut smash xrightarrow xleftarrow cancel bcancel xcancel sideset mathring unicode emph underbar
lower raise hfill hfil vfill newline cr allowbreak break nobreak protect ensuremath math
bold itshape bfseries upshape scshape rmfamily sffamily ttfamily""".split())
# Il numero dell'equazione, riconosciuto in un modo solo da ogni programma che legge il .md - pdf2md.py, che lo scrive
# dalla lettura di MinerU, ha le sue regole per quella lettura: «\tag» o «\tag*», con il numero fra graffe,
# anche con un livello di graffe dentro, o di un carattere solo senza graffe; mai un comando che comincia per «tag», e
# il carattere solo non e' il «$» che chiude la formula. Sulla pagina il numero sta a destra della formula, staccato: chi
# mostra un pezzo alla persona lo vuole staccato come sulla pagina, fra parentesi se e' un numero semplice; chi cerca il
# pezzo nella pagina lo vuole tolto, perche' li' sta lontano dalla formula; chi confronta due letture lo vuole in tutte
# e due nella stessa forma.
NUMERO_EQUAZIONE = re.compile(r"\\tag(?![A-Za-z])(\*?)\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|([^\s{}\\$]))")
# un numero semplice: cifre separate da punti o trattini, con al piu' una lettera prima («A.1») e una dopo («3a»), o un
# elenco di lettere dopo («8.77a,b»). Il segno di risultato «◀» e un numero scritto rotto non sono semplici: si
# mostrano come sono, senza parentesi
NUMERO_SEMPLICE = re.compile(r"(?:[A-Za-z][.\-–]?)?\d+(?:[.\-–]\d+)*[A-Za-z]?(?:,\s*[A-Za-z])*")


def numero_mostrato(m: re.Match) -> str:
    """Il numero di un riscontro di NUMERO_EQUAZIONE come lo porta la pagina: fra parentesi se e' semplice e il comando
    non ha l'asterisco, che nel LaTeX vuol dire «senza parentesi»; altrimenti com'e'. Un numero scritto dentro un
    comando di testo, «\\tag{\\text{3a}}», si disegna come «3a», e si giudica cosi'."""
    n = (m.group(2) if m.group(2) is not None else m.group(3)).strip()
    n = re.sub(r"\\(?:text|textrm|mathrm|rm|mbox)\s*\{([^{}]*)\}", r"\1", n).strip()
    return f"({n})" if not m.group(1) and NUMERO_SEMPLICE.fullmatch(n) else n


def numeri_delle_formule(testo: str) -> list[str]:
    """Il numero di ogni formula del testo, per la serie e per i rimandi: le cifre senza la lettera di una sottoformula,
    «3a» e «3b» sono la formula 3; un numero che non e' di sole cifre e punti, come «A.1» o «◀», non entra."""
    return [s.group(1) for m in NUMERO_EQUAZIONE.finditer(testo)
            for s in [re.fullmatch(r"(\d+(?:\.\d+)*)[a-z]?", (m.group(2) if m.group(2) is not None else m.group(3)).strip())]
            if s]


def senza_numero(latex: str) -> str:
    """La formula senza il numero dell'equazione: per chi la cerca nella pagina."""
    return NUMERO_EQUAZIONE.sub("", latex)


def numero_staccato(latex: str) -> str:
    """Il LaTeX con il numero dell'equazione scritto come testo staccato da cio' che ha attorno, nella forma della
    pagina: per chi confronta il .md con una lettura che il numero lo trascrive come lo vede, «(2)», o come «\\tag{2}»."""
    return NUMERO_EQUAZIONE.sub(lambda m: " " + numero_mostrato(m) + " ", latex)


def visibile_con_il_numero(pezzo: str, visibile) -> str:
    """Il pezzo reso dalla funzione visibile, con il numero dell'equazione staccato da uno spazio da cio' che ha attorno
    e nella forma della pagina: per chi lo mostra alla persona. La funzione visibile toglie gli spazi di una formula, e
    il numero vi si attaccherebbe come un suo carattere."""
    out, pos = [], 0
    for m in NUMERO_EQUAZIONE.finditer(pezzo):
        out.append(visibile(pezzo[pos:m.start()]).rstrip())
        out.append(" " + latex_visibile(numero_mostrato(m)) + " ")
        pos = m.end()
    out.append(visibile(pezzo[pos:]).lstrip() if out else visibile(pezzo[pos:]))
    return re.sub(r"^ +| +$", "", "".join(out)) if len(out) > 1 else out[0]


CON_ARGOMENTO_NASCOSTO = re.compile(
    r"\\(?:hspace|vspace|phantom|hphantom|vphantom|color|textcolor|label|kern|mskip|mkern|hskip|vskip"
    r"|rule|raisebox|setlength|fontsize|renewcommand|arraystretch|multicolumn|multirow)\*?\s*(?:\{[^{}]*\}\s*)+")
AMBIENTE = re.compile(r"\\(?:begin|end)\s*\{\s*([A-Za-z*]+)\s*\}(\s*\{[^{}]*\})?")
TOKEN = re.compile(r"\\[A-Za-z]+|\\.|.", re.S)
LETTERALI = {"\\%": "%", "\\$": "$", "\\#": "#", "\\&": "&", "\\_": "_", "\\{": "{", "\\}": "}",
             "\\|": "‖", "\\-": ""}


def latex_visibile(latex: str, ignoti: collections.Counter | None = None) -> str:
    """Riduce una formula LaTeX ai caratteri che si vedono sulla pagina (ordine del sorgente). Il punto che segue
    un comando di DELIMITATORI - «\\left», «\\right», «\\middle» e i comandi di grandezza che l'insieme porta, come
    «\\big» - e' un delimitatore che non si disegna, e non si scrive; dopo un comando che l'insieme non porta il
    punto resta."""

    def amb(m):
        # \begin{array}{ll}: lo schema delle colonne non si vede; \begin{aligned}{...} non ha schema
        return "" if m.group(1) in ("array", "tabular", "alignedat", "subarray") or not m.group(2) \
            else (m.group(2) or "")

    s = AMBIENTE.sub(amb, latex)
    s = CON_ARGOMENTO_NASCOSTO.sub("", s)
    out = []
    dopo_delimitatore = False
    for m in TOKEN.finditer(s):
        t = m.group()
        if t.isspace():
            continue
        vuoto, dopo_delimitatore = dopo_delimitatore and t == ".", t in DELIMITATORI
        if vuoto:
            continue
        if t[0] != "\\":
            if t in "{}_^&~":
                continue
            out.append(t)
        elif t in LETTERALI:
            out.append(LETTERALI[t])
        elif len(t) == 2 and not t[1].isalpha():
            continue  # \, \; \! \\ \  e simili: solo spazio
        else:
            nome = t[1:]
            if nome in GRECHE:
                out.append(GRECHE[nome])
            elif nome in FUNZIONI:
                out.append(nome)
            elif nome in SEGNI:
                out.append(SEGNI[nome])
            elif nome in SENZA_SEGNO:
                continue
            elif ignoti is not None:
                ignoti[nome] += 1
    return "".join(out)


# ---------------------------------------------------------------- apici e pedici

FRAZIONI = {"\\frac", "\\dfrac", "\\tfrac", "\\cfrac", "\\binom", "\\dbinom", "\\tbinom"}
DUE_ARGOMENTI_ALTRO = {"\\overset", "\\underset", "\\stackrel"}
DELIMITATORI = {"\\left", "\\right", "\\middle", "\\big", "\\Big", "\\bigg", "\\Bigg", "\\bigl", "\\bigr",
                "\\Bigl", "\\Bigr", "\\biggl", "\\biggr", "\\Biggl", "\\Biggr", "\\bigm", "\\Bigm", "\\biggm",
                "\\Biggm"}


def livelli_latex(latex: str, display: bool) -> list[tuple[str, str]]:
    """Lettere e cifre di una formula LaTeX con il loro livello: "base", "sup" (apice), "sub" (pedice),
    oppure "altro" (dentro una frazione piccola, un apice di un apice, una radice con indice...):
    "altro" non si confronta."""
    s = AMBIENTE.sub(lambda m: "" if m.group(1) in ("array", "tabular", "alignedat", "subarray") or not m.group(2)
                     else (m.group(2) or ""), latex)
    s = CON_ARGOMENTO_NASCOSTO.sub("", s)
    s = senza_numero(s)
    toks = [t for t in TOKEN.findall(s) if not t.isspace()]
    out: list[tuple[str, str, int | None]] = []   # (carattere, livello, posizione del nucleo in out)
    pos = 0
    ultimo_grande: int | None = None   # ultimo carattere in linea (o di frazione) scritto
    nucleo_corrente: int | None = None  # nucleo dell'apice o del pedice che si sta leggendo

    def emetti(t: str, livello: str):
        nonlocal ultimo_grande
        if t[0] != "\\":
            vis = t
        else:
            nome = t[1:]
            vis = GRECHE.get(nome) or (nome if nome in FUNZIONI else "") or SEGNI.get(nome, "")
        nucleo = nucleo_corrente if livello in ("sup", "sub") else None
        for c in vis:
            if c in "°′'" and livello == "sub":
                out.append(("°′", "sub", nucleo))  # grado e primo non stanno mai a pedice
                continue
            if c in "*∗⋆":
                out.append(("*", livello, nucleo))
                continue
            for x in norm(c):
                if x.isalnum():
                    out.append((x, livello, nucleo))
                    if livello in ("base", "frac"):
                        ultimo_grande = len(out) - 1

    def argomento(livello: str):
        nonlocal pos
        if pos >= len(toks):
            return
        if toks[pos] == "{":
            pos += 1
            sequenza(livello)
            pos += 1  # "}"
        else:
            elemento(livello)

    def sequenza(livello: str):
        while pos < len(toks) and toks[pos] != "}":
            elemento(livello)

    def elemento(livello: str):
        nonlocal pos, nucleo_corrente
        t = toks[pos]
        pos += 1
        if t == "{":
            sequenza(livello)
            pos += 1
        elif t in ("^", "_"):
            nuovo = "sup" if t == "^" else "sub"
            prima = nucleo_corrente
            if livello in ("base", "frac"):
                nucleo_corrente = ultimo_grande
            argomento(nuovo if livello in ("base", "frac") else "altro")
            nucleo_corrente = prima
        elif t in FRAZIONI:
            # numeratore e denominatore: la loro posizione dipende dall'impaginazione, non si confronta;
            # si confrontano invece gli apici e i pedici al loro interno
            argomento("frac" if livello in ("base", "frac") else "altro")
            argomento("frac" if livello in ("base", "frac") else "altro")
        elif t == "\\sqrt":
            if pos < len(toks) and toks[pos] == "[":
                while pos < len(toks) and toks[pos] != "]":
                    pos += 1
                pos += 1
            argomento(livello)
        elif t in DUE_ARGOMENTI_ALTRO:
            argomento("altro")
            argomento(livello)
        elif t in DELIMITATORI:
            if pos < len(toks):
                pos += 1  # il delimitatore che segue
        elif t[0] == "\\" and t[1:] in SENZA_SEGNO:
            # comandi di forma (\mathrm{in}, \text{out}, \hat{x}): l'argomento sta allo stesso livello,
            # e va letto subito, perche' "_\mathrm{in}" e' un pedice tutto intero
            if pos < len(toks) and toks[pos] == "{":
                argomento(livello)
        else:
            emetti(t, livello)

    while pos < len(toks):
        if toks[pos] == "}":
            pos += 1
            continue
        elemento("base")
    return out


def livelli_pdf(pg: "Pagina", indici: list[int], normale: float | None = None) -> list[tuple[str, str, int]]:
    """Lettere e cifre del PDF in una zona, con il livello ricavato da grandezza e linea di base:
    un carattere piu' piccolo di quelli normali, con la linea di base piu' alta del carattere grande
    che lo precede, e' un apice; piu' bassa, un pedice."""
    forti = [(c, n) for n in indici for c, _ in (pg.forti([n]) or ([("*", n)] if pg.ch[n] in "*∗⋆" else []))]
    taglie = sorted(pg.taglia[n] for c, n in forti if pg.taglia[n] > 1.5 and c != "*")
    if not taglie:
        return []
    if normale is None:
        normale = taglie[int(len(taglie) * 0.75)]  # la grandezza dei caratteri normali della zona
    # il "nucleo" di un carattere piccolo e' il carattere piu' grande subito alla sua sinistra, alla stessa
    # altezza circa: nel PDF l'ordine dei caratteri non e' sempre quello di lettura, quindi conta la geometria
    # possibili nuclei: lettere, cifre e parentesi chiuse di grandezza normale (non le parentesi grandi,
    # le radici o le sommatorie, che hanno grandezza e linea di base proprie)
    tutti = [n for n in indici if 1.5 < pg.taglia[n] <= 1.25 * normale
             and (pg.ch[n][:1].isalnum() or pg.ch[n] in ")]}′'")]
    out = []
    for c, n in forti:
        t = pg.taglia[n]
        if t >= 0.88 * normale:
            out.append((c, "base", n, None))
            continue
        nucleo, punteggio = None, None
        for m in tutti:
            tm = pg.taglia[m]
            alto = abs(pg.base[m] - pg.base[n])
            if not (1.15 * t <= tm <= 2.2 * t) or alto > 0.6 * tm:
                continue
            distanza = (pg.x0[n] - pg.x1[m]) * pg.w  # in punti
            if -0.6 * t <= distanza <= 0.8 * tm:
                s = abs(distanza) + alto  # il piu' vicino, in orizzontale e in verticale
                if punteggio is None or s < punteggio:
                    nucleo, punteggio = m, s
        if nucleo is None:
            out.append((c, "altro", n, None))
            continue
        d = pg.base[n] - pg.base[nucleo]
        tn = pg.taglia[nucleo]
        if d > 0.15 * tn:
            out.append((c, "sup", n, nucleo))
        elif d < -0.08 * tn:
            out.append((c, "sub", n, nucleo))
        else:
            out.append((c, "altro", n, None))
    # formula su una sola riga (nessuna frazione a due piani): l'ordine giusto e' da sinistra a destra,
    # anche quando nel PDF i caratteri sono scritti in un altro ordine (apici messi in fondo)
    basi = [pg.base[x[2]] for x in out if x[1] == "base"]
    if basi and max(basi) - min(basi) < 0.3 * normale:
        out.sort(key=lambda x: pg.x0[x[2]])
    return out


def confronta_livelli(a: list[tuple], b: list[tuple]) -> list[tuple]:
    """Confronto di apici e pedici tra PDF (a: carattere, livello, chiave, chiave del nucleo) e .md
    (b: carattere, livello, posizione del nucleo). Due prove:
    1. per ogni carattere grande comune ai due (il "nucleo"), gli apici del PDF non devono stare tra i
       pedici del .md, ne' i pedici tra gli apici (l'ordine dentro apici e pedici non conta: cosi' un
       pedice e un apice uno sopra l'altro non danno falsi allarmi);
    2. un carattere in linea nel PDF non deve stare ad apice o pedice nel .md, e viceversa (solo dove
       le lettere coincidono per almeno tre di fila: li' l'abbinamento e' sicuro).
    Restituisce [(chiave del carattere nel PDF, lettere, livello nel PDF, livello nel .md)]."""
    out = []
    for c, lv, _ in b:
        if c == "°′":  # grado o primo a pedice nel .md: sbagliato in ogni caso
            out.append((a[0][2] if a else None, "° o ′", "sup", "sub"))
    b = [x for x in b if x[0] != "°′"]
    # 1. nuclei
    grandi_a = [i for i, x in enumerate(a) if x[1] == "base"]
    grandi_b = [j for j, x in enumerate(b) if x[1] in ("base", "frac")]
    script_a: dict = collections.defaultdict(lambda: {"sup": collections.Counter(), "sub": collections.Counter()})
    chiave_a = {x[2]: i for i, x in enumerate(a)}
    for c, lv, k, nk in a:
        if lv in ("sup", "sub") and nk in chiave_a:
            script_a[chiave_a[nk]][lv][c] += 1
    script_b: dict = collections.defaultdict(lambda: {"sup": collections.Counter(), "sub": collections.Counter()})
    for c, lv, nj in b:
        if lv in ("sup", "sub") and nj is not None:
            script_b[nj][lv][c] += 1
    sm = difflib.SequenceMatcher(None, [a[i][0] for i in grandi_a], [b[j][0] for j in grandi_b], autojunk=False)
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t != "equal" or i2 - i1 < 2:
            continue
        for x in range(i2 - i1):
            ia, jb = grandi_a[i1 + x], grandi_b[j1 + x]
            sa_, sb_ = script_a.get(ia), script_b.get(jb)
            if not sa_ or not sb_:
                continue
            for la, lb in (("sup", "sub"), ("sub", "sup")):
                scambiati = (sa_[la] - sb_[la]) & sb_[lb]
                if scambiati:
                    out.append((a[ia][2], "".join(sorted(scambiati.elements())), la, lb))
    # 2. in linea contro apice/pedice
    sm = difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False)
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t != "equal" or i2 - i1 < 3:
            continue
        for k in range(i2 - i1):
            la, lb = a[i1 + k][1], b[j1 + k][1]
            # l'asterisco si disegna gia' in alto: "T*" e "T^*" sulla pagina sono uguali, non si confronta
            if a[i1 + k][0] == "*" and {la, lb} <= {"base", "sup"}:
                continue
            if "base" in (la, lb) and {la, lb} & {"sup", "sub"} and lb != "frac":
                out.append((a[i1 + k][2], a[i1 + k][0], la, lb))
    return out


NOMI_LIVELLO = {"base": "in linea", "sup": "apice", "sub": "pedice"}

# lettere che a vista si scambiano: (nel PDF, nel .md) -> come trovarla nel LaTeX del .md, come scriverla.
# Il testo del PDF ha le lettere e le cifre esatte dell'editore: quando e' l'unica differenza, la verifica
# propone la correzione (che poi passa dai giudici o dalla persona, come ogni proposta).
SOSIA_LATEX = {
    ("ν", "v"): (re.compile(r"(?<![\\A-Za-z])v(?![A-Za-z])"), r"\nu"),
    ("ρ", "p"): (re.compile(r"(?<![\\A-Za-z])p(?![A-Za-z])"), r"\rho"),
    ("o", "0"): (re.compile(r"(?<![\d.,])0(?![\d.,])"), "o"),
    ("l", "1"): (re.compile(r"(?<![\d.,])1(?![\d.,])"), "l"),
}


# i segni diacritici che un PDF scrive come un carattere a se', subito prima della lettera, e il segno che si unisce
# alla lettera: «´e» e' «é». Fuori l'accento grave e il circonflesso, «`» e «^», che nel testo tecnico sono altro
ACCENTI_STACCATI = {"ˇ": "̌", "´": "́", "¨": "̈", "˜": "̃", "¸": "̧",
                    "˘": "̆", "˙": "̇", "˚": "̊", "¯": "̄", "˝": "̋",
                    "˛": "̨"}


def ricomponi_accenti(testo: str) -> str:
    """Il testo con ogni segno diacritico staccato unito alla lettera che lo segue subito: «Dutourni´e» e' «Dutournié»,
    «ˇcek» e' «ček». Si unisce solo dove ne esce una lettera sola, come Unicode la compone; altrove il segno resta
    com'e', perche' dove va lo decide chi legge la pagina. Serve a confrontare, non a scrivere: «´» fa anche da
    apostrofo, e «Fisher´s» ne uscirebbe «Fisherś»."""
    out, i = [], 0
    while i < len(testo):
        c = testo[i]
        if c in ACCENTI_STACCATI and i + 1 < len(testo) and testo[i + 1].isalpha():
            unita = unicodedata.normalize("NFC", testo[i + 1] + ACCENTI_STACCATI[c])
            if len(unita) == 1:
                out.append(unita)
                i += 2
                continue
        out.append(c)
        i += 1
    return "".join(out)


def accenti_come_nel_md(dopo: str, prima: str) -> str:
    """Il dopo di una proposta con gli accenti che il PDF stacca uniti alla loro lettera, parola per parola, solo dove
    la parola che ne esce sta gia' nel prima: «Berni´e» diventa «Bernié» se il .md porta «Bernié». Dove il .md non la
    porta il segno resta com'e', perche' «´» fa anche da apostrofo, e «Fisher´s» ne uscirebbe «Fisherś», una parola
    che ne' il PDF ne' il .md hanno."""
    nucleo = lambda s: re.sub(r"^\W+|\W+$", "", s)  # noqa: E731
    nel_md = {nucleo(w) for w in prima.split()}
    pezzi = re.split(r"(\s+)", dopo)
    for i, w in enumerate(pezzi):
        unita = ricomponi_accenti(w)
        if unita != w and nucleo(unita) in nel_md:
            pezzi[i] = unita
    return "".join(pezzi)


def apici_e_pedici_come_nel_md(dopo: str, prima: str) -> str:
    """Il dopo di una proposta con gli apici e i pedici che il .md porta, parola per parola: il testo del PDF li ha come
    cifre qualunque, e una proposta che cambia un altro segno della finestra - «SiO₂ Æ xH₂O» contro «SiO2 · xH2O» -
    li toglierebbe. Una parola del dopo che, a meno di apici e pedici, e' una parola del prima prende la forma del
    prima; le altre restano come il PDF le da'."""
    nucleo = lambda s: re.sub(r"^\W+|\W+$", "", s)  # noqa: E731
    nel_md = {}
    for w in prima.split():
        n = nucleo(w)
        if n and n.translate(SCRITTI_PIATTI) != n:
            nel_md.setdefault(n.translate(SCRITTI_PIATTI), n)
    pezzi = re.split(r"(\s+)", dopo)
    for i, w in enumerate(pezzi):
        n = nucleo(w)
        if n and n in nel_md:
            pezzi[i] = w.replace(n, nel_md[n], 1)
    return "".join(pezzi)


def tratti_per_ancora(xa: list[str], ancore_a: list, xb: list[str], ancore_b: list,
                      lontano: int = 40) -> list[tuple[int, int, int, int]]:
    """I tratti in cui due file di segni differiscono davvero, quando le lettere intorno non bastano a riconoscerli:
    un segno del PDF e uno del .md sono lo stesso segno se hanno la stessa forma e la stessa ancora, cioe' la stessa
    lettera allineata, detta come (blocco, posizione) nel .md. Un segno senza ancora non e' uguale a nessun altro.
    Restituisce i tratti diversi, (i1, i2, j1, j2), nell'ordine. Un tratto che ha segni da tutti e due i lati, con le
    ancore in due blocchi o piu' lontane di `lontano` caratteri, sono due differenze in due posti - un segno che il
    PDF ha in piu' qui, uno che il .md ha in piu' la' - e si divide: tenute insieme, il punto mostrerebbe il ritaglio
    di una frase e il testo del .md di un'altra."""
    ka = [(x, n) if n is not None else (x, "pdf", i) for i, (x, n) in enumerate(zip(xa, ancore_a))]
    kb = [(x, n) if n is not None else (x, "md", j) for j, (x, n) in enumerate(zip(xb, ancore_b))]
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    out = []
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t == "equal":
            continue
        na, nb = (ancore_a[i1], ancore_b[j1]) if i2 > i1 and j2 > j1 else (None, None)
        if na is not None and nb is not None and (na[0] != nb[0] or abs(na[1] - nb[1]) > lontano):
            out += [(i1, i2, j1, j1), (i2, i2, j1, j2)]
        else:
            out.append((i1, i2, j1, j2))
    return out


def punteggiatura_ai_bordi(prima: str, dopo: str, prima_nel_pdf: str, dopo_nel_pdf: str) -> str:
    """Il prima di una proposta senza i segni ai suoi bordi che la proposta toglierebbe e che il PDF porta.

    La finestra del .md e quella del PDF si allargano a parole intere, e una parola e' cio' che sta fra due spazi:
    dove il .md stacca un segno che il PDF attacca alla parola vicina - «$0\\mathrm{Wm}^{-2}$ . DT» contro
    «m−2. ΔT» -, la finestra del .md prende il punto e quella del PDF no, e il dopo lo perderebbe. Un segno che sta
    sul bordo del prima, che il dopo non porta e che il PDF ha subito fuori dalla sua finestra, dallo stesso lato,
    non e' una differenza: esce dal prima e resta nel .md. Un segno che il PDF non ha resta nel prima, e la
    proposta lo toglie, come prima."""
    m = re.match(r"[^\w\s]+\s*", prima)
    if m:
        segni = m.group().strip()
        if not dopo.startswith(segni) and prima_nel_pdf.rstrip().endswith(segni):
            prima = prima[m.end():]
    m = re.search(r"\s*[^\w\s]+$", prima)
    if m:
        segni = m.group().strip()
        if not dopo.endswith(segni) and dopo_nel_pdf.lstrip().startswith(segni):
            prima = prima[:m.start()]
    return prima


def testo_della_risposta(commento: str) -> str | None:
    """Il testo che la persona ha scritto per una voce del campione che giudica sbagliata: la pagina del controllo lo
    registra come «sbagliato: <testo>». None per ogni altra forma, che non dice quale sia il testo giusto."""
    m = re.match(r"\s*sbagliato:\s*(.*)$", commento or "", re.S)
    if not m:
        return None
    testo = m.group(1).strip()
    if len(testo) >= 2 and testo[0] == "«" and testo[-1] == "»":
        testo = testo[1:-1].strip()
    return testo or None


# Un punto che chiude un'iniziale o un'abbreviazione corrente negli articoli, e non la frase
ABBREVIAZIONE_IN_CODA = re.compile(r"(?:^|[\s(\[])(?:[A-Z]|al|Fig|Figs|Eq|Eqs|Ref|Refs|No|Nos|Vol|Sect|Tab|vs|cf|ca"
                                   r"|approx|e\.g|i\.e|Dr|Prof|Mr|Mrs|Ms|St)\.$")


# I segni del Markdown che chi legge non vede, in una frase del campione: la citazione e il punto d'elenco in testa, il
# collegamento, di cui si vede il solo testo fra le quadre, e le coppie di asterischi e di apici inversi del corsivo, del
# grassetto e del codice. Il trattino basso resta: gli indirizzi e i nomi lo portano dentro le parole
MD_IN_TESTA = re.compile(r"(?:[ \t]*>[ \t]?)+|[ \t]*[-*+][ \t]+")
MD_COLLEGAMENTO = re.compile(r"!?\[([^\[\]]*)\]\([^()\s]*(?:\s+\"[^\"]*\")?\)")
# il codice fra apici inversi si risolve per primo: cio' che sta dentro si vede com'e', asterischi compresi
MD_CODICE = re.compile(r"(`)(?=\S)(.+?)(?<=\S)\1")
MD_ENFASI = re.compile(r"(\*\*|\*)(?=\S)(.+?)(?<=\S)\1")


def testo_visibile(md: str) -> tuple[str, list[int]]:
    """La frase come la legge chi legge, senza i segni del Markdown, e per ogni suo carattere la posizione nel
    sorgente: una risposta della persona, scritta su cio' che vede, si riporta nel sorgente attraverso le posizioni."""
    tieni = [True] * len(md)
    m = MD_IN_TESTA.match(md)
    if m and m.group().strip():
        tieni[:m.end()] = [False] * m.end()

    def senza_i_segni(regione: list) -> None:
        """Toglie da tieni i segni delle coppie di una regione, che e' la fila degli indici del sorgente che si
        leggono di seguito, con None dove sta un blocco di cui non si guarda l'interno. Le coppie si cercano a
        giri su cio' che resta, perche' una dentro l'altra - un corsivo dentro un grassetto - appaia il segno di
        apertura con il secondo dei due interni, e al giro dopo i segni rimasti si appaiano fra loro. I codici
        vengono prima delle enfasi: in un codice gli asterischi si vedono, e il loro interno diventa un blocco,
        cosi' i segni fuori si appaiano attraverso di esso. Un blocco si legge come una lettera - ne' uno spazio,
        ne' un segno -, perche' una coppia non lo attraversi cercando un segno che sta dentro."""
        celle = list(regione)
        for espressione, chiudi in ((MD_CODICE, True), (MD_ENFASI, False)):
            while True:
                vivi = [(k, i) for k, i in enumerate(celle) if i is None or tieni[i]]
                toccato = False
                for m in espressione.finditer("".join("x" if i is None else md[i] for _, i in vivi)):
                    for p in [*range(m.start(), m.start(2)), *range(m.end(2), m.end())]:
                        if vivi[p][1] is not None:
                            tieni[vivi[p][1]] = False
                            toccato = True
                    if chiudi:
                        for p in range(m.start(2), m.end(2)):
                            celle[vivi[p][0]] = None
                if not toccato:
                    break

    # di un collegamento si vede il solo testo fra le quadre, e quel testo e' una regione a se': un segno dentro
    # l'etichetta non appaia un segno fuori, perche' fra i due sta una sintassi che non si vede. Fuori, il
    # collegamento intero e' un blocco, cosi' i segni che lo abbracciano si appaiano attraverso di esso.
    fuori, etichette, ultimo = [], [], 0
    for m in MD_COLLEGAMENTO.finditer(md):
        for i in range(m.start(), m.end()):
            tieni[i] = m.start(1) <= i < m.end(1)
        fuori += [*range(ultimo, m.start()), None]
        etichette.append(list(range(m.start(1), m.end(1))))
        ultimo = m.end()
    fuori += range(ultimo, len(md))
    for regione in (fuori, *etichette):
        senza_i_segni(regione)
    mappa = [i for i, k in enumerate(tieni) if k]
    return "".join(md[i] for i in mappa), mappa


def correzione_dal_campione(nel_md: str, testo: str) -> tuple:
    """Che cosa diventa il testo che la persona scrive al posto di una frase del campione: («giusto»,) se e' la frase
    come la legge chi legge, a meno degli spazi; («esclusa», perche') se e' un pezzo della frase, che dice solo che la
    persona non l'ha vista intera; («da richiedere», perche') se non se ne puo' fare una correzione sicura - una frase
    con una formula, un testo che va oltre la frase o ne cambia piu' di meta', una differenza che toccherebbe un
    segno del Markdown -; altrimenti
    («correggi», prima, dopo), il solo tratto che cambia, allargato a parole intere, preso nel sorgente: il resto della
    frase, e i segni del Markdown intorno, restano com'erano. La persona scrive cio' che vede, e i segni non li vede."""
    def spazi(s: str) -> str:
        return " ".join(s.split())
    if spazi(testo) == spazi(nel_md):
        return ("giusto",)
    if "$" in nel_md or "$" in testo:
        return ("da richiedere", "la frase porta una formula, e la correzione la scrive chi conosce il LaTeX")
    vis, mappa = testo_visibile(nel_md)
    a, b = spazi(vis), spazi(testo)
    if a == b:
        return ("giusto",)
    # una frase tagliata: il testo della persona e' l'inizio o la fine della frase, e cio' che manca porta lettere o
    # cifre. Un segno solo che manca in fondo - un asterisco - e' una correzione
    if len(b) < len(a) and ((a.startswith(b) and any(x.isalnum() for x in a[len(b):]))
                            or (a.endswith(b) and any(x.isalnum() for x in a[:len(a) - len(b)]))):
        return ("esclusa", "il testo scritto è un pezzo della frase: il ritaglio non la mostra intera")
    # il rovescio: la persona ha scritto la frase e cio' che le sta accanto nella riga. Quel di piu' non appartiene alla
    # frase, e attaccato al suo posto si raddoppierebbe nel .md
    if len(b) > len(a) and ((b.startswith(a) and any(x.isalnum() for x in b[len(a):]))
                            or (b.endswith(a) and any(x.isalnum() for x in b[:len(b) - len(a)]))):
        return ("da richiedere", "il testo scritto va oltre la frase segnata: il programma non sa dove mettere ciò che "
                                 "è in più")
    sm = difflib.SequenceMatcher(None, vis, testo, autojunk=False)
    diversi = [op for op in sm.get_opcodes() if op[0] != "equal"]
    a0, a1 = diversi[0][1], diversi[-1][2]
    b0, b1 = diversi[0][3], diversi[-1][4]
    # prima del primo tratto diverso e dopo l'ultimo le due frasi sono uguali: allargare a parole intere sposta i
    # bordi della stessa quantita' in tutte e due
    while a0 > 0 and not vis[a0 - 1].isspace():
        a0, b0 = a0 - 1, b0 - 1
    while a1 < len(vis) and not vis[a1].isspace():
        a1, b1 = a1 + 1, b1 + 1
    if not vis[a0:a1].strip():
        # una parola in piu' fra due spazi: il prima prende la parola che la precede
        while a0 > 0 and vis[a0 - 1].isspace():
            a0, b0 = a0 - 1, b0 - 1
        while a0 > 0 and not vis[a0 - 1].isspace():
            a0, b0 = a0 - 1, b0 - 1
    prima, dopo = vis[a0:a1], testo[b0:b1]
    if not prima.strip() or prima == dopo or "\n" in dopo:
        return ("da richiedere", "il programma non ritrova il tratto che cambia")
    # la frase del campione e' una frase su cui due letture concordano: chi la legge diversa ne cambia qualche parola.
    # Un testo che ne cambia piu' di meta' puo' essere un'altra frase del ritaglio, ricopiata, e messo al posto di
    # questa la toglierebbe dal .md
    if 2 * len(prima) > len(vis):
        return ("da richiedere", "il testo scritto cambia più di metà della frase segnata: può essere un'altra frase "
                                 "del ritaglio")
    # il tratto nel sorgente: le sue lettere devono stare di seguito, senza un segno del Markdown in mezzo
    s0, s1 = mappa[a0], mappa[a1 - 1] + 1
    if nel_md[s0:s1] != prima:
        return ("da richiedere", "la differenza tocca un segno del Markdown, che la pagina non mostra")
    # il testo di un collegamento porta spesso l'indirizzo stesso: cambiato il testo, l'indirizzo resterebbe il vecchio
    if any(m.start() < s1 and s0 < m.end() for m in MD_COLLEGAMENTO.finditer(nel_md)):
        return ("da richiedere", "la differenza sta nel testo di un collegamento, il cui indirizzo resterebbe com'è")
    return ("correggi", prima, dopo)


def stesse_lettere(a: str, b: str) -> bool:
    """Se due testi hanno le stesse lettere e cifre, nello stesso ordine, a meno delle maiuscole e dei segni sopra le
    lettere: cio' che cambia fra i due sono solo segni, spazi e punteggiatura."""
    def lettere(s: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFKD", s).lower() if c.isalnum())
    return lettere(a) == lettere(b)


def proposta_sosia(latex: str, solo_a: str, solo_b: str) -> str | None:
    """Il LaTeX corretto, se l'unica differenza tra PDF e .md e' sempre la stessa lettera sosia (ν scritta
    v, ρ scritta p, o scritta 0, l scritta 1) e nel .md quella lettera compare solo dove e' sbagliata
    (tante volte quante sono le differenze). Altrimenti None. I numeri d'equazione non si toccano."""
    if not solo_a or len(solo_a) != len(solo_b) or len(set(solo_a)) != 1 or len(set(solo_b)) != 1:
        return None
    regola = SOSIA_LATEX.get((solo_a[0], solo_b[0]))
    if regola is None:
        return None
    schema, giusta = regola
    tag = NUMERO_EQUAZIONE.search(latex)
    corpo, coda = (latex[:tag.start()], latex[tag.start():]) if tag else (latex, "")
    n = len(solo_a)
    if len(schema.findall(corpo)) == n and latex_visibile(corpo.replace("$", "")).count(solo_b[0]) == n:
        nuovo = schema.sub(lambda m: giusta, corpo)
    else:
        # la formula ha anche la stessa cifra dove e' giusta («T_{m,0}» accanto a «0.05»): se la cifra sosia
        # compare nei pedici esattamente tante volte quante sono le differenze, si cambia solo li'. Nei
        # pedici le sigle sono lettere (o = outlet, l = liquid) molto piu' spesso che nel resto della formula
        pedici = list(PEDICE_LATEX.finditer(corpo))
        dentro = [(m.start(1), m.end(1)) for m in pedici]
        if not solo_b[0].isdigit():
            return None
        # nel pedice la cifra sosia sta da sola tra le separazioni del pedice: «_{m,0}», «_{0}», «_{l,0}»
        nel_pedice = re.compile(r"(?<=[{,])" + re.escape(solo_b[0]) + r"(?=[},])")
        trovati = [m for m in nel_pedice.finditer(corpo) if any(a <= m.start() < b for a, b in dentro)]
        if len(trovati) != n:
            return None
        pezzi, fine = [], 0
        for m in trovati:
            pezzi.append(corpo[fine:m.start()] + giusta)
            fine = m.end()
        nuovo = "".join(pezzi) + corpo[fine:]
    if giusta.startswith("\\"):
        # "\nu" seguito da una lettera diventerebbe un altro comando: si mette uno spazio
        nuovo = re.sub(re.escape(giusta) + r"(?=[A-Za-z])", lambda m: giusta + " ", nuovo)
    return nuovo + coda


def proposta_sosia_al_suo_posto(latex: str, solo_a: str, solo_b: str, c: str) -> str | None:
    """Come proposta_sosia, quando nel .md la lettera sosia compare anche dove e' giusta («u v» e «∂v» accanto
    alla «v» che e' una «ν»): il testo del PDF dice quante sono e quali, ma lo strato di testo di una formula porta i
    caratteri nell'ordine in cui sono disegnati, non in quello di lettura. Il posto lo dice la lettura C, che e' in ordine:
    si allinea la formula del .md, ridotta ai caratteri che si vedono, alla lettura C, e la lettera cambia solo dove la
    lettura C porta l'altra. Vale solo se ogni lettera sosia del .md si allinea a un carattere della lettura C, e quelle
    da cambiare sono tante quante le differenze. La proposta passa dai giudici, come ogni proposta."""
    if not solo_a or not c or len(solo_a) != len(solo_b) or len(set(solo_a)) != 1 or len(set(solo_b)) != 1:
        return None
    regola = SOSIA_LATEX.get((solo_a[0], solo_b[0]))
    if regola is None or not solo_a[0].isalpha() or not solo_b[0].isalpha():
        return None  # le cifre sosia («0» per «o») hanno la loro regola nei pedici
    schema, giusta = regola
    tag = NUMERO_EQUAZIONE.search(latex)
    corpo, coda = (latex[:tag.start()], latex[tag.start():]) if tag else (latex, "")
    def visibili(s: str) -> str:
        return "".join(norm(x) for x in latex_visibile(s.replace("$", "")) if not x.isspace())
    vis = visibili(corpo)
    occ = list(schema.finditer(corpo))
    posti_vis = [i for i, x in enumerate(vis) if x == solo_b[0]]
    if not occ or len(occ) != len(posti_vis):
        return None
    # ogni occorrenza dello schema e' una lettera che si vede, e il suo posto fra le lettere visibili lo dice un segno
    # messo al suo posto: una «v» dentro un comando che non si vede («\label{eq:v}») non e' quella da cambiare
    segno = "\u2603"
    for k, m in enumerate(occ):
        prova = visibili(corpo[:m.start()] + segno + corpo[m.end():])
        if prova.count(segno) != 1 or prova.index(segno) != posti_vis[k]:
            return None
    cc = "".join(norm(x) for x in c if not x.isspace())
    allineati = {}
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, vis, cc, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i1 - i0 == j1 - j0):
            for k in range(i1 - i0):
                allineati[i0 + k] = cc[j0 + k]
    if any(i not in allineati or allineati[i] not in (solo_a[0], solo_b[0]) for i in posti_vis):
        return None
    da_cambiare = [k for k, i in enumerate(posti_vis) if allineati[i] == solo_a[0]]
    if len(da_cambiare) != len(solo_a):
        return None
    pezzi, fine = [], 0
    for k in da_cambiare:
        m = occ[k]
        # un comando seguito da una lettera diventerebbe un altro comando: lo spazio va solo dove la lettera cambia
        spazio = " " if giusta.startswith("\\") and corpo[m.end():m.end() + 1].isalpha() else ""
        pezzi.append(corpo[fine:m.start()] + giusta + spazio)
        fine = m.end()
    return "".join(pezzi) + corpo[fine:] + coda


PEDICE_LATEX = re.compile(r"_\{((?:[^{}]|\{[^{}]*\})*)\}")
# un pedice di una cifra che MinerU legge come virgola: «\mathrm{H,}», «\mathrm{H},}», o la virgola in fondo
# alla formula subito dopo il pedice («Re_{L,\mathrm{H}},$») dove il PDF ha H₂
VIRGOLA_PEDICE = [
    (re.compile(r"\\mathrm\{([A-Za-z]{1,3}),\}"), lambda m, d: rf"\mathrm{{{m.group(1)}}}_{{{d}}}"),
    (re.compile(r"\\mathrm\{([A-Za-z]{1,3})\},\}"), lambda m, d: rf"\mathrm{{{m.group(1)}}}_{{{d}}}}}"),
    (re.compile(r"\\mathrm\{([A-Za-z]{1,3})\}\},\s*$"), lambda m, d: rf"\mathrm{{{m.group(1)}}}_{{{d}}}}}"),
]


def proposta_pedice_virgola(latex: str, solo_a: str, solo_b: str) -> str | None:
    """Il LaTeX corretto quando l'unica differenza e' una cifra che c'e' solo nel PDF (il 2 di H₂) e nel .md,
    al posto di quel pedice, c'e' una virgola subito dopo una sigla scritta in \\mathrm. I posti cosi' devono
    essere tanti quante sono le cifre mancanti, tutte uguali. Altrimenti None."""
    if not solo_a or solo_b or len(set(solo_a)) != 1 or not solo_a[0].isdigit():
        return None
    d, n = solo_a[0], len(solo_a)
    trovati = [(m, f) for schema, f in VIRGOLA_PEDICE for m in schema.finditer(latex)]
    if len(trovati) != n:
        return None
    trovati.sort(key=lambda x: x[0].start())
    pezzi, fine = [], 0
    for m, f in trovati:
        if m.start() < fine:
            return None
        pezzi.append(latex[fine:m.start()] + f(m, d))
        fine = m.end()
    return "".join(pezzi) + latex[fine:]


# ---------------------------------------------------------------- .md -> segmenti

DOLLARO = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", re.S)
LINK = re.compile(r"\[([^\]]*)\]\(((?:[^()\s]|\([^()\s]*\))*)\)")  # indirizzo con parentesi bilanciate


def spoglia(testo: str, tipo: str) -> tuple[str, int]:
    """Toglie i segni Markdown messi da pdf2md attorno al blocco. Restituisce (testo, spostamento)."""
    m = re.match(r"#{1,6} |> ", testo)
    if m:
        return testo[m.end():], m.end()
    if tipo in ("titolo",) and testo.startswith("**") and testo.endswith("**") and len(testo) > 4:
        return testo[2:-2], 2
    if tipo in ("didascalia", "nota") and testo.startswith("*") and testo.endswith("*") and len(testo) > 2:
        return testo[1:-1], 1
    return testo, 0


def segmenti_md(testo: str, tipo: str, ignoti) -> list[tuple[str, list[tuple[str, int]]]]:
    """Divide un blocco di testo del .md in pezzi: ("t", forti) testo normale, ("f", forti) formula.
    Ogni carattere forte porta la posizione nel blocco del .md."""
    corpo, sp = spoglia(testo, tipo)
    out = []
    pos = 0

    def tratto(s: str, base: int):
        pezzi = []
        ultimo = 0
        for m in LINK.finditer(s):
            pezzi += [(c, base + ultimo + k) for c, k in forti_di(s[ultimo:m.start()])]
            pezzi += [(c, base + m.start(1) + k) for c, k in forti_di(m.group(1))]
            ultimo = m.end()
        pezzi += [(c, base + ultimo + k) for c, k in forti_di(s[ultimo:])]
        return pezzi

    for m in DOLLARO.finditer(corpo):
        prima = corpo[pos:m.start()]
        if prima:
            out.append(("t", tratto(prima, sp + pos), ""))
        vis = re.sub(r"\s+", "", latex_visibile(m.group(1), ignoti))
        out.append(("f", [(c, sp + m.start()) for c, _ in forti_di(vis)], m.group(1)))
        pos = m.end()
    if corpo[pos:]:
        out.append(("t", tratto(corpo[pos:], sp + pos), ""))
    return out


def segni_md(testo: str, tipo: str) -> list[tuple[str, int]]:
    """Segni chiave di un blocco del .md, con la posizione: nel testo normale e nelle formule in linea."""
    corpo, sp = spoglia(testo, tipo)
    corpo_senza_link = LINK.sub(lambda m: "[" + m.group(1) + "]" + " " * (len(m.group(0)) - len(m.group(1)) - 2), corpo)
    out = []
    pos = 0
    for m in DOLLARO.finditer(corpo_senza_link):
        out += [(s, sp + pos + k) for s, k in segni_di(corpo_senza_link[pos:m.start()], False)]
        # la barra "calcolato in" (∂T/∂x|_{x=0}) il PDF la disegna come una linea: non si conta
        src = re.sub(r"(?:\\(?:right|bigg?|Bigg?)[lrm]?\s*)?\|\s*(?=_)", " ", m.group(1))
        out += [(s, sp + m.start()) for s, _ in segni_di(latex_visibile(src), True)]
        pos = m.end()
    out += [(s, sp + pos + k) for s, k in segni_di(corpo_senza_link[pos:], False)]
    return out


# La punteggiatura che la verifica confronta fra il PDF e il .md, nell'ordine, blocco per blocco: un punto perso fra
# due parole cambia la frase, e i caratteri forti non lo vedono. Non contano gli spazi intorno a un
# segno; i segni dentro una formula, mentre quelli al suo bordo contano come fuori da tutte e due le parti, cosi'
# «$x$,» e «$x,$» danno la stessa virgola e il punto perso dopo una formula si vede; i segni delle parti che la
# verifica gia' toglie, che stanno fuori dai gruppi o nel markup del .md; le virgolette e gli apostrofi, che non sono
# nell'insieme. Il punto e la virgola fra due cifre sono caratteri forti, e restano fra quelli.
PUNTEGGIATURA = ".,;:()[]?!"


def di_punteggiatura(c: str) -> str:
    """I segni della punteggiatura in un carattere, nella forma unica («…» vale tre punti)."""
    return "".join(x for x in "".join(norm(y) for y in c) if x in PUNTEGGIATURA)


def punteggiatura_md(testo: str, tipo: str) -> list[tuple[str, int]]:
    """La punteggiatura di un blocco del .md, con la posizione nel blocco: (segno, posizione). Un segno al bordo di
    una formula in linea - prima della sua prima lettera o cifra, o dopo l'ultima - ha la posizione dell'inizio o
    della fine della formula; un segno dentro la formula non c'e'."""
    corpo, sp = spoglia(testo, tipo)
    formule = [(m.start(), m.end(), m.group(1)) for m in DOLLARO.finditer(corpo)]
    conta = [True] * len(corpo)

    def togli(a: int, b: int):
        for q in range(max(0, a), min(len(corpo), b)):
            conta[q] = False

    for a, b, _ in formule:
        togli(a, b)
    # il markup del .md non e' punteggiatura: le quadre e l'indirizzo di un collegamento (resta il testo), le quadre di
    # un'immagine, la barra che protegge un segno, i commenti e i tag
    for m in LINK.finditer(corpo):
        if conta[m.start()]:
            togli(m.start(), m.start() + 1)
            togli(m.end(1), m.end())
    # un'immagine e' «![...]» seguito dall'indirizzo fra parentesi: «![3]» senza indirizzo e' un punto esclamativo e una
    # citazione
    for m in re.finditer(r"!\[[^\]]*\](?=\()", corpo):
        if conta[m.start()]:
            togli(m.start(), m.start() + 2)
            togli(m.end() - 1, m.end())
    for m in re.finditer(r"\\(?=[^\w\s])", corpo):
        if conta[m.start()]:
            togli(m.start(), m.end())
    # un tag ha il nome subito dopo la parentesi angolare, e dopo il nome uno spazio o la chiusura: un collegamento
    # automatico, «<http://x.y>», non e' un tag, e il suo testo si legge
    for m in re.finditer(r"<!--.*?-->|</?[A-Za-z][A-Za-z0-9]*(?:\s[^<>]*)?/?>", corpo, re.S):
        if conta[m.start()]:
            togli(m.start(), m.end())
    per_formula = {a: (b, src) for a, b, src in formule}
    out = []
    q = 0
    while q < len(corpo):
        if q in per_formula:
            b, src = per_formula[q]
            # nel PDF la formula si riconosce dalle sue lettere e cifre: cio' che sta prima della prima e dopo l'ultima
            # e' al bordo, e conta come fuori. I puntini centrati di «\cdots» il PDF li scrive con un carattere che non
            # e' un punto («·», «⋅»), mentre latex_visibile li rende come i puntini sulla riga: non sono punteggiatura
            vis = latex_visibile(re.sub(r"\\cdots(?![A-Za-z])", " ", src))
            forti = [k for _, k in forti_di(vis)]
            testa, coda = (vis[:forti[0]], vis[forti[-1] + 1:]) if forti else (vis, "")
            out += [(x, sp + q) for x in di_punteggiatura(testa)]
            out += [(x, sp + b - 1) for x in di_punteggiatura(coda)]
            q = b
            continue
        c = corpo[q]
        if conta[q] and not (c in ".," and 0 < q < len(corpo) - 1 and corpo[q - 1].isdigit() and corpo[q + 1].isdigit()):
            out += [(x, sp + q) for x in di_punteggiatura(c)]
        q += 1
    return out


# La regola generale del segno dopo una formula in linea rimette un segno solo fra «. , ; :» che il .md non porta. La
# sua forma si legge sulle due finestre del punto «punteggiatura», prese MEZZA_FINESTRA caratteri per parte; in quella
# del PDF una serie di spazi vale uno spazio solo, e il segno della differenza sta al centro o prima. Nel testo
# del PDF si prende il segno piu' vicino al centro della finestra, e la parola di almeno due lettere che lo segue
# subito, saltati gli spazi e cio' che non si stampa: dove un altro segno uguale sta piu' vicino al centro di quello
# della differenza, la forma legge quello, e la regola tace. Nel .md il posto e' subito dopo un «$»: quello che precede
# la stessa parola; oppure, se quella parola non c'e' - il segno e' seguito da cifre, da una lettera sola, da un simbolo
# o da niente - o se nel .md non si ritrova dopo un «$», quello in fondo alla finestra, dove il blocco finisce: che il
# posto sia quello lo conferma segno_dopo_formula. Il posto deve essere uno solo, e il testo prima di quel «$» non deve
# finire gia' con il segno, che fuori dalla formula si raddoppierebbe. La misura dell'errore della regola vale per
# questa forma: chi la cambia rifa' la misura. E dalle finestre nasce l'identificativo di ogni punto «punteggiatura»:
# chi cambia MEZZA_FINESTRA lo cambia a tutti, e le loro righe del registro restano senza punto
SEGNI_DOPO_FORMULA = ".,;:"
MEZZA_FINESTRA = 40
# La regola generale dello spazio prima del segno dopo una formula in linea (Verifica.spazio_dopo_formula) toglie gli
# spazi fra il «$» che chiude la formula e una virgola o un punto, dove il PDF porta il segno senza spazio. Lo spazio
# del PDF si misura in volte la grandezza del segno: uno spazio della parola e' circa un quarto, e sotto un quinto il
# segno e' attaccato al carattere prima. Dove la regola tace, lo spazio lo toglie la regola fissa dello spazio prima di
# una virgola o di un punto (Verifica.spazi_prima_del_segno), che non guarda il PDF
SEGNI_SPAZIO = ".,"
SPAZIO_MASSIMO = 0.2


def forma_segno_dopo_formula(segni_pdf: str, segni_md: str, nel_pdf: str, nel_md: str) -> tuple[int, int] | None:
    """Dove stanno, nelle due finestre di un punto «punteggiatura», il segno del PDF e il «$» del .md dopo cui il
    segno manca, se il punto ha la forma della regola del segno dopo una formula; None se non l'ha. segni_pdf e
    segni_md sono i segni che il punto dice soltanto nel PDF e soltanto nel .md."""
    if len(segni_pdf) != 1 or segni_md or segni_pdf not in SEGNI_DOPO_FORMULA:
        return None
    posti = [i for i, x in enumerate(nel_pdf) if x == segni_pdf]
    if not posti:
        return None
    i = min(posti, key=lambda x: abs(x - MEZZA_FINESTRA))
    # la parola che segue il segno, saltati gli spazi e i «□» con cui la finestra scrive cio' che non si stampa
    parola = re.match(r"[\s□]*([^\W\d_]{2,})", nel_pdf[i + 1:])
    posti_md = [m.start() for m in re.finditer(r"\$\s*(?=" + re.escape(parola.group(1)) + r"\b)", nel_md)] \
        if parola else []
    if not posti_md:
        posti_md = [m.start() for m in re.finditer(r"\$\s*$", nel_md)]
    if len(posti_md) != 1 or nel_md[:posti_md[0]].rstrip().endswith(segni_pdf):
        return None
    return i, posti_md[0]


def forti_formula(blocco_md: str, ignoti) -> str:
    """Caratteri forti di un blocco $$ ... $$ del .md."""
    corpo = blocco_md.strip()
    corpo = corpo[2:-2] if corpo.startswith("$$") and corpo.endswith("$$") else corpo
    vis = re.sub(r"\s+", "", latex_visibile(corpo, ignoti))
    return "".join(c for c, _ in forti_di(vis))


def forti_html(h: str, ignoti) -> str:
    """Caratteri forti di una tabella HTML di MinerU (ogni cella una volta sola)."""
    h = re.sub(r"<eq>(.*?)</eq>", lambda m: " " + re.sub(
        r"\s+", "", latex_visibile(html_mod.unescape(m.group(1)), ignoti)) + " ", h, flags=re.S)
    h = re.sub(r"</t[dh]>|<br\s*/?>|</tr>", " ", h)
    h = html_mod.unescape(re.sub(r"<[^>]+>", "", h))
    return "".join(c for c, _ in forti_di(h))


# ---------------------------------------------------------------- confronti

def confronta_seq(a: str, b: str, formule: list[tuple[int, int]]) -> list[dict]:
    """Confronta due sequenze di caratteri forti. `formule` sono i tratti di b che vengono da
    formule in linea: li' conta solo che i caratteri siano gli stessi, non l'ordine."""
    if a == b:
        confronta_seq.coperte = [(fs, fe, fs, fe) for fs, fe in formule]
        confronta_seq.ops = [("equal", 0, len(a), 0, len(b))]
        return []
    p = 0
    lim = min(len(a), len(b))
    while p < lim and a[p] == b[p]:
        p += 1
    s = 0
    while s < lim - p and a[len(a) - 1 - s] == b[len(b) - 1 - s]:
        s += 1
    sm = difflib.SequenceMatcher(None, a[p:len(a) - s], b[p:len(b) - s], autojunk=False)
    ops = [("equal", 0, p, 0, p)] if p else []
    ops += [(t, i1 + p, i2 + p, j1 + p, j2 + p) for t, i1, i2, j1, j2 in sm.get_opcodes()]
    if s:
        ops.append(("equal", len(a) - s, len(a), len(b) - s, len(b)))
    confronta_seq.ops = ops

    def inizio_in_a(j: int) -> int:
        for t, i1, i2, j1, j2 in ops:
            if j2 > j or (j1 == j2 == j):
                return i1 + (j - j1) if t == "equal" else i1
        return len(a)

    def fine_in_a(j: int) -> int:  # j escluso
        pos = len(a) if j >= len(b) else 0
        for k, (t, i1, i2, j1, j2) in enumerate(ops):
            if j1 < j <= j2:
                pos = i1 + (j - j1) if t == "equal" else i2
                if j == j2:  # caratteri solo-PDF subito dopo: appartengono al confine
                    for t2, i1b, i2b, j1b, j2b in ops[k + 1:]:
                        if j1b == j2b == j:
                            pos = i2b
                        else:
                            break
                break
        return pos

    diff = []
    coperte: list[tuple[int, int, int, int]] = []
    confronta_seq.coperte = coperte  # per chi vuole sapere dove stanno le formule nel testo del PDF
    for fs, fe in formule:
        if fs == fe:
            continue
        a0, a1 = inizio_in_a(fs), fine_in_a(fe)
        if a1 < a0:
            a1 = a0
        coperte.append((a0, a1, fs, fe))
        ca, cb = collections.Counter(a[a0:a1]), collections.Counter(b[fs:fe])
        if ca != cb:
            diff.append({"dove": "formula", "a": (a0, a1), "b": (fs, fe),
                         "solo_a": "".join(sorted((ca - cb).elements())),
                         "solo_b": "".join(sorted((cb - ca).elements()))})
    for t, i1, i2, j1, j2 in ops:
        if t == "equal":
            continue
        if any(a0 <= i1 and i2 <= a1 and fs <= j1 and j2 <= fe for a0, a1, fs, fe in coperte):
            continue
        diff.append({"dove": "testo", "a": (i1, i2), "b": (j1, j2), "solo_a": a[i1:i2], "solo_b": b[j1:j2]})
    return diff


# ---------------------------------------------------------------- zone delle letture di MinerU

def foglie_di(pagina_mineru: dict) -> dict[tuple[int, int | None], dict]:
    """Le zone piu' piccole di una pagina letta da MinerU: blocchi semplici, oppure corpo/didascalie/note."""
    out = {}
    for i, b in enumerate(pagina_mineru.get("blocks", [])):
        c = b.get("content")
        sotto = [(s, x) for s, x in enumerate(c) if isinstance(x, dict) and x.get("bbox")] \
            if isinstance(c, list) else []
        if sotto:
            for s, x in sotto:
                out[(i, s)] = {"bbox": x["bbox"], "tipo": x["type"], "padre": b["type"], "blocco": x}
        else:
            out[(i, None)] = {"bbox": b["bbox"], "tipo": b["type"], "padre": b["type"], "blocco": b}
    return out


def figura_allargata(pg: "Pagina", fg: dict, chiave) -> list[float]:
    """Il riquadro di una figura allargato alle sue etichette. MinerU ritaglia il disegno piu' stretto delle
    scritte che ha intorno (nomi, assi, «Cold, dry»): quelle finiscono fuori dal ritaglio e fuori da ogni zona.
    Entra il testo del PDF che non sta in nessuna zona (neanche vicino), dista dalla figura meno del 10% della
    pagina, e' piu' vicino a lei che a ogni altra zona, e non sta in testata o in piede di pagina. La stessa
    funzione la usano pdf2md (per il ritaglio) e la verifica (per il testo fuori zona)."""
    fig = fg[chiave]["bbox"]
    altre = [v["bbox"] for k, v in fg.items() if k != chiave]

    def dist(b, x, y):
        return max(b[0] - x, x - b[2], b[1] - y, y - b[3], 0)
    dentro = []
    for n in range(len(pg.ch)):
        if pg.originale[n].isspace() or not pg.ch[n].strip():
            continue
        x, y = pg.cx[n], pg.cy[n]
        if y < 0.07 or y > 0.93:
            continue
        d = dist(fig, x, y)
        if d < TOL_VICINO or d >= 0.10:
            continue
        if any(dist(b, x, y) <= max(d, TOL_VICINO) for b in altre):
            continue
        dentro.append(n)
    if not dentro:
        return list(fig)
    m = 0.005
    return [min([fig[0]] + [pg.x0[n] - m for n in dentro]), min([fig[1]] + [pg.cy[n] - pg.alt[n] / 2 - m for n in dentro]),
            max([fig[2]] + [pg.x1[n] + m for n in dentro]), max([fig[3]] + [pg.cy[n] + pg.alt[n] / 2 + m for n in dentro])]


def assegna_a(pg: "Pagina", fg: dict) -> tuple[dict, list[int]]:
    """Assegna ogni carattere della pagina alla zona piu' piccola che lo contiene.
    Restituisce ({zona: [indici dei caratteri]}, [indici fuori da ogni zona])."""
    zone = [(k, v["bbox"], (v["bbox"][2] - v["bbox"][0]) * (v["bbox"][3] - v["bbox"][1]))
            for k, v in fg.items()]
    zone.sort(key=lambda z: z[2])
    dentro: dict = {k: [] for k in fg}
    fuori = []
    for n in range(len(pg.ch)):
        # per Python anche i codici 0x1C-0x1F sono «spazi»: nel PDF sono caratteri senza codice. Entrano nella
        # zona solo le legature sciolte («fi» di «fiber»); gli accenti restano fuori dal confronto, perche'
        # farli entrare tutti da' falsi allarmi
        if pg.originale[n].isspace() and n not in getattr(pg, "legature", {}):
            continue
        x, y = pg.cx[n], pg.cy[n]
        for k, (x0, y0, x1, y1), _ in zone:
            if x0 - TOL_DENTRO <= x <= x1 + TOL_DENTRO and y0 - TOL_DENTRO <= y <= y1 + TOL_DENTRO:
                dentro[k].append(n)
                break
        else:
            meglio, dist = None, TOL_VICINO
            for k, (x0, y0, x1, y1), _ in zone:
                d = max(x0 - x, x - x1, y0 - y, y - y1, 0)
                if d < dist:
                    meglio, dist = k, d
            if meglio is not None:
                dentro[meglio].append(n)
            else:
                fuori.append(n)
    for k in dentro:
        dentro[k].sort()
    return dentro, fuori


def visibile(c, tipo: str = "") -> str:
    """Tutti i caratteri che si vedono (anche i segni) nel contenuto di una zona di MinerU."""
    if c is None:
        return ""
    if isinstance(c, str):
        if tipo in ("equation", "equation_inline"):
            return latex_visibile(html_mod.unescape(c))
        if tipo.endswith("table_body") or tipo == "table" or c.lstrip().startswith("<table"):
            h = re.sub(r"<eq>(.*?)</eq>", lambda m: latex_visibile(html_mod.unescape(m.group(1))), c, flags=re.S)
            return html_mod.unescape(re.sub(r"<[^>]+>", " ", h))
        return c
    return "".join(visibile(it.get("content"), it.get("type", "")) for it in c if isinstance(it, dict))


def forte(s: str) -> bool:
    return any(c.isalnum() for c in norm(s)) if s else False


def sospetto(ch: str) -> bool:
    """Caratteri che di sicuro non sono quelli stampati: di controllo, ad uso privato, sostitutivi."""
    o = ord(ch[0]) if ch else 0
    return o < 0x20 or 0xE000 <= o <= 0xF8FF or o == 0xFFFD or 0xF0000 <= o


def lettura_unica(lc: collections.Counter, lb: collections.Counter, occorrenze: int) -> str:
    """Il testo che la seconda lettura (C) da' a un carattere in ognuna delle sue occorrenze, oppure "". Vale solo se
    le letture sono tante quante le occorrenze e dicono tutte la stessa cosa, se la lettura delle formule (B), dove
    c'e', non dice altro, e se il testo porta lettere, cifre o segni: un testo senza nessuno di questi non cambia
    cio' che il confronto vede, ed e' il caso per cui la riga resta «segno incerto»."""
    if len(lc) != 1:
        return ""
    (testo, quante), = lc.items()
    if not testo or quante != occorrenze:
        return ""
    if lb and lb.get(testo, 0) * 2 < sum(lb.values()):
        return ""
    return testo if forte(testo) or any(segno(c, True) for c in testo) else ""


def allinea(a: list[str], c: str) -> list[tuple[str, int] | None]:
    """Per ogni carattere di a (lettura A) la lettura corrispondente in c, con la sua posizione.
    Gli spazi si ignorano. Un carattere di a puo' corrispondere a piu' caratteri di c."""
    pos_c = [j for j, x in enumerate(c) if not x.isspace()]
    cu = [norm(c[j]) for j in pos_c]
    au = [norm(x) if len(x) == 1 else x for x in a]
    out: list[tuple[str, int] | None] = [None] * len(a)
    sm = difflib.SequenceMatcher(None, au, cu, autojunk=False)
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t == "equal" or (t == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                out[i1 + k] = (cu[j1 + k], pos_c[j1 + k])
        elif t == "replace" and i2 - i1 == 1 and j2 - j1 <= 3:
            out[i1] = ("".join(cu[j1:j2]), pos_c[j1])
        elif t == "replace" and i2 - i1 == 2 and j2 - j1 == 1 and cu[j1] == "≠" and au[i1 + 1] == "=":
            # "non uguale" scritto come una barra sopra un "=": due caratteri nel PDF, un segno stampato
            out[i1] = ("≠", pos_c[j1])
    return out


# ---------------------------------------------------------------- tabella dei simboli

# sezioni: le sezioni di un libro che hanno prodotto la riga ("-" per un documento senza sezioni). La tabella e'
# una sola per documento, e una riga non confermata resta finche' una sezione la produce
# confermata_in e rifiutata_in: le sezioni in cui una persona ha confermato, o rifiutato, l'esempio di una riga gia'
# confermata. In un libro il nome del font non dice se il carattere e' disegnato uguale: un simbolo confermato in un
# capitolo si mostra con un esempio a ogni capitolo nuovo in cui compare, e dove l'esempio e' rifiutato non si applica
# il simbolo confermato
# rifiuti: per ogni sezione in cui l'esempio e' rifiutato, il simbolo che la persona vi vede, e che li' vale; vuoto se
# ha detto solo «no», e allora il controllo di quella sezione le chiede quale simbolo vede
CAMPI_SIMBOLI = ["font", "carattere", "codice", "vale", "stato", "conferma", "chi", "occorrenze",
                 "letture_C", "letture_B", "esempio", "sezioni", "confermata_in", "rifiutata_in", "rifiuti"]
SI = {"si", "sì", "ok", "s", "x"}
# le risposte del campione che dicono «giusto»: le stesse che go.py guarda, da persona.py
ESITI_OK_CAMPIONE = persona.ESITI_OK_CAMPIONE


def esito_valido(r: dict) -> bool:
    """Un esito del registro che il programma sa applicare: ok, originale, o correggi con il prima e il dopo."""
    e = (r.get("esito") or "").strip().lower()
    return e in ("ok", "originale") or (e == "correggi" and bool(r.get("prima")) and bool(r.get("dopo")))


def senza_spazi_a_capo(prima: str, dopo: str) -> str:
    """Il testo del PDF unisce le righe con uno spazio: dopo "/", "_", ":" o "." (un indirizzo spezzato
    a fine riga) quello spazio non c'era. Si toglie se nel .md, nello stesso punto, non c'e'."""
    out, sm = [], difflib.SequenceMatcher(None, prima, dopo, autojunk=False)
    for op, i0, i1, j0, j1 in sm.get_opcodes():
        pezzo = dopo[j0:j1]
        if op in ("insert", "replace") and not any(c.isspace() for c in prima[i0:i1]):
            pezzo = re.sub(r"(?<=[/_:.])\s+", "", pezzo)
            if not pezzo.strip() and j0 > 0 and dopo[j0 - 1] in "/_:.":
                pezzo = ""
        out.append(pezzo)
    return "".join(out)


def uguale_ai_simboli(orig: str, prima: str, posti: set[int], a_capo: dict[int, str] | None = None) -> bool:
    """Il testo originale del PDF `orig` e il testo del .md `prima` coincidono, salvo che nelle posizioni `posti` di
    orig, quelle di una legatura della tabella dei simboli con una riga applicata (proposta o confermata, con un valore
    di due o piu' lettere): li' il .md puo' avere uno spazio o niente, perche' e' la legatura che la lettura del .md ha
    perso («a er» per «after», «signi cant» per «significant»). Tutto il resto deve coincidere come senza la regola.
    `a_capo` dice dove orig ha una parola spezzata a fine riga con il trattino, gia' decisa: «unita» davanti al
    carattere che segue il trattino tolto, «composta» sul trattino che resta. Li' il .md puo' portare la parola
    spezzata come la scrive la lettura che va a capo con il PDF («signi - cant», «signi- cant»), oppure intera."""
    a_capo = a_capo or {}
    if orig.strip() == prima.strip():
        return True
    pezzi = [(c, i in posti, a_capo.get(i)) for i, c in enumerate(orig)]
    while pezzi and not pezzi[0][1] and not pezzi[0][2] and pezzi[0][0].isspace():
        pezzi.pop(0)
    while pezzi and not pezzi[-1][1] and not pezzi[-1][2] and pezzi[-1][0].isspace():
        pezzi.pop()
    if not any(posto for _, posto, _ in pezzi):
        return False

    def schema(c: str, posto: bool, capo: str | None) -> str:
        s = " ?" if posto else " ?- ?" if capo == "composta" and c == "-" else re.escape(c)
        return "(?: ?- )?" + s if capo == "unita" else s

    modello = "".join(schema(*x) for x in pezzi)
    return re.fullmatch(modello, prima.strip()) is not None


TRATTINI_A_CAPO = "-\N{HYPHEN}\N{SOFT HYPHEN}"


def trattino_dopo_legatura(pg, n: int) -> bool:
    """Il carattere n e' un trattino a fine riga che il PDF non marca con «\\x02»? Il PDF lo marca solo quando il
    carattere prima e' una lettera: dopo una legatura scritta con un carattere suo (un codice privato o senza codice)
    il trattino resta scritto, seguito dall'a capo («signi\\ue103-», a capo, «cant»). Lo e' se il carattere prima e'
    tradotto in lettere (dalla tabella dei simboli o dalle legature sciolte), dopo il trattino viene l'a capo e la
    riga dopo comincia con una lettera."""
    o = pg.originale
    if not (0 < n < len(o) and o[n] in TRATTINI_A_CAPO and n - 1 in pg.tradotti and not o[n - 1].isalpha()
            and pg.ch[n - 1][-1:].isalpha()):
        return False
    m = n + 1
    while m < len(o) and o[m] == " ":
        m += 1
    if m >= len(o) or o[m] not in "\r\n":
        return False
    while m < len(o) and o[m] in "\r\n ":
        m += 1
    return m < len(o) and pg.ch[m][:1].isalpha()


def senza_codice(c: str) -> bool:
    """Un carattere che nel PDF ha un codice di servizio al posto di un codice vero (accenti, legature)."""
    return bool(c) and ((ord(c[0]) < 32 and c not in "\r\n\t\x02") or c == "\x7f")


LATO_DISEGNO = 12


def disegno_carattere(pagina_pdf, testo_pdf, n: int, taglia: float) -> dict | None:
    """La «firma» del disegno di un carattere: l'inchiostro del suo riquadro stretto, ridotto a 12x12 punti
    bianchi o neri, piu' la forma (larghezza/altezza) e la grandezza rispetto al corpo del carattere.
    Serve a riconoscere lo stesso segno quando il PDF gli da' codici diversi da un capitolo all'altro
    (i font sono incorporati a pezzi: lo stesso «MT-Extra U+001F» e' un puntino in un capitolo e una barra
    in un altro), e a non scambiare due segni diversi che hanno lo stesso codice."""
    l, b, r, t = testo_pdf.get_charbox(n, loose=False)
    if r - l <= 0 or t - b <= 0 or taglia <= 0:
        return None
    x0, y0, x1, y1 = pagina_pdf.get_bbox()
    m = 0.15
    scala = max(8.0, min(60.0, 48 / max(r - l, t - b)))
    img = pagina_pdf.render(scale=scala, grayscale=True,
                            crop=(max(0, l - m - x0), max(0, b - m - y0), max(0, x1 - r - m), max(0, y1 - t - m))).to_pil()
    nero = img.point(lambda v: 255 if v < 128 else 0)
    box = nero.getbbox()
    if not box:
        return None
    ink = nero.crop(box)
    w, h = ink.size
    bit = "".join("1" if v else "0" for v in ink.resize((LATO_DISEGNO, LATO_DISEGNO)).point(lambda v: 1 if v >= 128 else 0).tobytes())
    return {"bit": bit, "forma": round(w / h, 2), "alto": round(h / scala / taglia, 3), "largo": round(w / scala / taglia, 3)}


def stesso_disegno(a: dict | None, b: dict | None) -> bool:
    """Due firme sono lo stesso segno: quasi tutti i punti uguali, stessa forma, stessa grandezza."""
    if not a or not b or len(a["bit"]) != len(b["bit"]):
        return False
    diversi = sum(x != y for x, y in zip(a["bit"], b["bit"])) / len(a["bit"])
    return (diversi <= 0.06 and abs(a["forma"] - b["forma"]) <= 0.15 * max(a["forma"], b["forma"])
            and abs(a["alto"] - b["alto"]) <= 0.2 * max(a["alto"], b["alto"])
            and abs(a["largo"] - b["largo"]) <= 0.2 * max(a["largo"], b["largo"]))


def leggi_sezioni(r: dict, campo: str = "sezioni") -> set[str]:
    """Le sezioni di una riga della tabella dei simboli, in una delle sue colonne di sezioni: un elenco JSON, perche' il
    nome di una sezione puo' portare una virgola. Un testo che non e' un elenco JSON, scritto a mano, vale come il nome
    di una sezione sola."""
    v = (r.get(campo) or "").strip()
    if not v:
        return set()
    try:
        x = json.loads(v)
    except ValueError:
        return {v}
    return {str(y) for y in x if str(y)} if isinstance(x, list) else {str(x)}


def scrivi_sezioni(sezioni: set[str]) -> str:
    return json.dumps(sorted(sezioni), ensure_ascii=False)


def codice_leggibile(v: str) -> bool:
    """Il codice di un carattere nella tabella dei simboli, «U+03B1»: un numero esadecimale che e' un carattere."""
    try:
        chr(int(v.removeprefix("U+"), 16))
        return True
    except (ValueError, OverflowError):
        return False


# i conteggi di ogni sezione per ogni carattere del PDF, accanto alla tabella dei simboli: li legge il solo programma,
# e servono a decidere una riga sulla somma delle sezioni, qualunque sia l'ordine in cui si lavorano
CONTEGGI_SIMBOLI = "simboli-conteggi.json"


def chiave_conteggi(key: tuple[str, str]) -> str:
    """La chiave di un carattere nel file dei conteggi: il font e il codice, separati da una tabulazione."""
    return f"{key[0]}\t{ord(key[1]):04X}"


def da_chiave_conteggi(ck: str) -> tuple[str, str] | None:
    font, _, codice = ck.rpartition("\t")
    try:
        return font, chr(int(codice, 16))
    except ValueError:
        return None


def leggi_conteggi(f: Path) -> dict[str, dict]:
    """I conteggi di ogni sezione, o niente se il file non c'e'. Un file che non si legge ferma la verifica, come la
    tabella dei simboli: riscriverlo con la sola sezione di oggi perderebbe i conteggi delle altre, e le righe
    cambierebbero stato senza che nessuno lo sappia."""
    if not f.exists():
        return {}
    # utf-8-sig: un file risalvato da un editor che mette il segno iniziale si legge uguale, come in fermati_sui_conflitti
    testo = f.read_text(encoding="utf-8-sig")
    if re.search(MARCATORE_CONFLITTO, testo, re.M):
        raise ValueError(f"{f.name} porta i marcatori di un conflitto: va risolto a mano")
    try:
        conti = json.loads(testo)
    except ValueError:
        conti = None
    if not isinstance(conti, dict) or not all(isinstance(v, dict) for v in conti.values()):
        raise ValueError(f"{f.name} non si legge come i conteggi delle sezioni: va ripreso da una copia; se si toglie, "
                         f"si rifa' la verifica di ogni sezione del libro, perche' con lui si perdono i conteggi delle "
                         f"altre")
    return conti


def scrivi_conteggi(f: Path, conti: dict[str, dict]):
    tmp = f.with_name(f.name + ".nuovo")
    tmp.write_text(json.dumps(conti, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    persona.sostituisci_file(tmp, f)


def sezioni_senza_conti(r: dict | None, conti: dict[str, dict]) -> set[str]:
    """Le sezioni che una riga della tabella nomina e che nel file dei conteggi non ci sono ancora: lavorate prima che
    i conteggi esistessero, di quelle non si sa altro che cio' che la riga dice."""
    return {s for s in leggi_sezioni(r or {}) if s not in conti}


def stato_del_simbolo(ch: str, tot: int, lc: collections.Counter, lb: collections.Counter,
                      natura_err: bool) -> tuple[str, str] | None:
    """Lo stato e il valore della riga di un carattere del PDF, dai suoi conteggi: quante volte compare (tot), che cosa
    ne legge la seconda lettura (lc) e la lettura delle formule (lb), e se il PDF lo segna come rovinato; None se il
    carattere non fa una riga."""
    allineati = sum(lc.values())
    uguali = lc.get(norm(ch), 0)
    diversi = collections.Counter({r: v for r, v in lc.items() if r != norm(ch)})
    top, n_top = (diversi.most_common(1)[0] if diversi else ("", 0))
    natura = sospetto(ch) or natura_err
    if ch == "\x02" and top in ("", "-", "‐", "−"):
        return None  # "\x02" e' il segno con cui il PDF marca il trattino di fine riga
    # un carattere rovinato vale un altro carattere singolo; le maiuscole e minuscole non contano
    # qui, perche' il maiuscoletto (lettere minuscole disegnate come maiuscole piccole) inganna la
    # lettura ottica: per le lettere il testo del PDF fa fede
    statistica = (allineati >= 2 and uguali / allineati < 0.5 and n_top / allineati >= 0.6
                  and len(top) == 1 and top.casefold() != norm(ch).casefold())
    if not (natura or statistica):
        return None
    segni_diversi = segno(norm(ch), True) != segno(top, True)
    if not (natura or forte(ch) or forte(top) or segni_diversi):
        return None  # due segni equivalenti (per esempio − e -): non cambiano il significato
    # B, dove c'e', deve dire la stessa cosa di C
    proposta = statistica and (not lb or lb.get(top, 0) * 2 >= sum(lb.values()))
    # un segno con un codice valido (una barra «|», un triangolino «◁») che la lettura ottica scambia
    # per la lettera che gli somiglia («I», «A»): sbaglia la lettura ottica, non il PDF. Senza una
    # prova dalle formule (B) la riga resta «da decidere» e non si applica
    if proposta and not natura and not forte(ch) and forte(top) and not lb:
        proposta = False
    valore = top if statistica else ""
    if proposta:
        return "proposta", valore
    if natura and not forte(ch) and not any(forte(r) for r in list(lc) + list(lb) if len(r) == 1):
        # pezzi di parentesi grandi e simili: non toccano lettere e cifre. Una legatura scritta con un codice privato
        # ci cade anche lei, perche' nessuna lettura la legge come una lettera sola: se la seconda lettura le da' lo
        # stesso testo ogni volta, quel testo e' la proposta, e la persona la conferma una volta per tutto il documento
        unica = lettura_unica(lc, lb, tot)
        return ("proposta", unica) if unica else ("segno incerto", valore)
    return "da decidere", valore


def leggi_simboli(f: Path) -> dict[tuple[str, str], dict]:
    if not f.exists():
        return {}
    testo = f.read_text(encoding="utf-8-sig")
    if re.search(MARCATORE_CONFLITTO, testo, re.M):
        raise ValueError(f"{f.name} porta i marcatori di un conflitto: va risolto a mano")
    righe = list(csv.DictReader(io.StringIO(testo, newline=""), delimiter=";"))
    out = {}
    for r in righe:
        try:
            c = chr(int((r.get("codice") or "").removeprefix("U+"), 16))
        except (ValueError, KeyError):
            continue
        out[(r["font"], c)] = r
    return out


# un numero romano da pagina, fino a C, tutto maiuscolo o tutto minuscolo: «Civil», «vivid», «MIX» non lo sono
ROMANO = r"C?(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})"


# le righe con cui Git apre e chiude un conflitto in un file: «<<<<<<< HEAD» e «>>>>>>> altro». La riga di mezzo,
# «=======», da sola non basta: e' anche la sottolineatura di un titolo
MARCATORE_CONFLITTO = pdf2md.MARCATORE_CONFLITTO


def numero_di_pagina(testo: str) -> bool:
    """Un testo fatto di numeri di pagina: cifre e numeri romani veri, con i segni che li separano."""
    parti = [x for x in re.split(r"[\s.\-–/]+", testo.strip()) if x]
    return bool(parti) and all(x.isdigit() or (re.fullmatch(ROMANO, x) or re.fullmatch(ROMANO.lower(), x)) for x in parti)


def numero(x) -> int:
    """Un numero scritto in una cella, per ordinare: il primo numero che la cella porta («p. 4» vale 4), o 0 se non ne
    porta («tre»); una cella scritta a mano non ferma la
    scrittura del file."""
    m = re.search(r"\d+", str(x or ""))
    return int(m.group()) if m else 0


def scrivi_csv_intero(f: Path, campi: list[str], righe: list[dict]):
    """Scrive il CSV in un file accanto e poi lo sostituisce: un errore a meta' lascia il file di prima, con gli esiti e
    le conferme delle persone. La sostituzione passa da persona.sostituisci_file: un altro processo puo' tenere il file
    per un istante e rifiutarla, e allora si riprova per poco; se il rifiuto dura, il file accanto si toglie e l'errore
    passa a chi chiama."""
    tmp = f.with_name(f.name + ".nuovo")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(righe)
    persona.sostituisci_file(tmp, f)


def scrivi_simboli(f: Path, righe: dict[tuple[str, str], dict]):
    ordine = sorted(righe, key=lambda k: (-numero(righe[k].get("occorrenze")), k))
    scrivi_csv_intero(f, CAMPI_SIMBOLI, [righe[k] for k in ordine])


# le parole con cui una persona dice si' o no nella colonna conferma, scritte anche con un punto o un apostrofo
SI_CONFERMA = SI | {"yes", "sí", "si'"}
NO_CONFERMA = {"no", "non"}


def conferma_simbolo(r: dict) -> str:
    """Che cosa dice la colonna conferma: "" (vuota), "si", "no", "valore" (la persona ha scritto il carattere giusto)
    oppure "ignota". Un carattere giusto e' un segno, una legatura sciolta, poche lettere: una parola di quattro o piu'
    lettere («giusto», «confermo»), una frase con uno spazio («no grazie», «si, ok») o una domanda non lo sono, e una
    conferma con un punto, una virgola o un esclamativo in coda («No,», «Si.») vale come senza; una conferma che non si
    riconosce non deve arrivare
    nel .md come testo; la riga resta da confermare."""
    conf = (r.get("conferma") or "").strip()
    if not conf:
        return ""
    n = conf.strip(" .!,;:").lower()
    if n in SI_CONFERMA:
        return "si"
    if n in NO_CONFERMA:
        return "no"
    if re.fullmatch(r"[^\W\d_]{4,}", n) or "?" in n or re.search(r"\s", n):
        return "ignota"
    return "valore"


def chiuso_da_regola(chi) -> bool:
    """Un punto chiuso dai giudici («giudici 3/3»), da una regola generale o fissa o dalla tabella dei simboli, non da
    una persona."""
    c = (chi or "").strip().lower()
    return bool(re.fullmatch(r"giudici \d+/\d+", c)) or c.startswith(("regola generale", "regola fissa",
                                                                       "tabella dei simboli ("))


def sezioni_confermate(r: dict) -> set[str]:
    """Le sezioni in cui una persona ha visto un esempio della riga. Una conferma di una tabella scritta prima che la
    colonna confermata_in ci fosse vale per le sezioni che la riga nominava allora: la verifica le copia in
    confermata_in prima di riscrivere la colonna delle sezioni, che da li' in poi dice solo quali sezioni producono la
    riga. Una conferma scritta a mano in una tabella che ha gia' la colonna, vuota, non dice in quale sezione la
    persona ha visto il disegno: non vale per nessuna, e ogni capitolo in cui il carattere compare ne chiede
    l'esempio."""
    if "confermata_in" not in r:
        return leggi_sezioni(r)
    return leggi_sezioni(r, "confermata_in")


def confermata_qui(r: dict, qui: str) -> bool:
    """Se una persona ha visto un esempio della riga in questa sezione. In un documento senza sezioni («-») la conferma
    e' della sua sola sezione; in un libro una riga confermata che non nomina sezioni non e' confermata in nessun
    capitolo, e ogni capitolo in cui il carattere compare ne chiede un esempio."""
    conf = sezioni_confermate(r)
    return qui in conf if conf else qui == "-"


def chiave_della_riga(r: dict) -> tuple[str, str] | None:
    """La chiave (font, carattere) di una riga della tabella dei simboli, o None se il codice non e' un carattere."""
    try:
        return r["font"], chr(int((r.get("codice") or "").removeprefix("U+"), 16))
    except (KeyError, ValueError, OverflowError):
        return None


def presente(r: dict, presenti: set | None) -> bool:
    """Se il carattere della riga compare in questa sezione (presenti: le chiavi (font, carattere) della sezione, o
    None se non si sanno)."""
    key = chiave_della_riga(r)
    return presenti is not None and key is not None and key in presenti


def della_sezione(r: dict, qui: str) -> bool:
    """Se la riga e' di questa sezione: la sezione, da sola, la produce. Una riga senza la colonna delle sezioni,
    scritta prima che ci fosse, e' di ogni sezione; un elenco vuoto dice che nessuna sezione da sola la produce, e la
    riga viene dalla somma delle sezioni."""
    if not (r.get("sezioni") or "").strip():
        return True
    return qui in leggi_sezioni(r)


def esempio_dovuto(r: dict, qui: str, presenti: set | None) -> bool:
    """Se la riga, confermata altrove, chiede alla persona un esempio in questa sezione: e' applicata, il carattere
    compare qui (presenti: le chiavi (font, carattere) di questa sezione), e qui nessuno ne ha visto un esempio, ne'
    lo ha rifiutato."""
    if presenti is None or conferma_simbolo(r) not in ("si", "valore") or valore_attivo(r) is None:
        return False
    return presente(r, presenti) and not confermata_qui(r, qui) and qui not in leggi_sezioni(r, "rifiutata_in")


def simboli_da_confermare(righe: dict, qui: str, presenti: set | None = None) -> list[dict]:
    """Le righe della tabella dei simboli che questa sezione (qui: il suo nome, o «-») deve far confermare. Una riga
    senza conferma, proposta o da decidere, conta nelle sezioni che da sole la producono, e una proposta anche in ogni
    sezione dove si applica: la tabella si applica intera, e una sostituzione che solo la somma delle sezioni propone
    entra nel testo di capitoli che non la producono, dove nessuna persona l'ha ancora approvata. Una riga con una
    conferma che non si riconosce, o con un si' senza valore proposto, conta dove e' della sezione o dove il carattere
    compare; contano le righe confermate altrove che compaiono qui per la prima volta (esempio_dovuto), e quelle il cui
    esempio la persona ha rifiutato qui senza scrivere il simbolo che vede. presenti: le chiavi (font, carattere) di
    questa sezione, o None se non si sanno."""
    def applicata_qui(r):
        return (valore_attivo(r) is not None and presente(r, presenti)
                and qui not in leggi_sezioni(r, "rifiutata_in"))
    return [r for r in righe.values()
            if (r.get("stato") in ("proposta", "da decidere") and not conferma_simbolo(r)
                and (della_sezione(r, qui) or applicata_qui(r)))
            or ((conferma_simbolo(r) == "ignota" or (conferma_simbolo(r) == "si" and not r.get("vale")))
                and (della_sezione(r, qui) or presente(r, presenti)))
            or esempio_dovuto(r, qui, presenti)
            or (presente(r, presenti) and simbolo_del_capitolo(r, qui) == "")]


def risposta_al_rifiuto(r: dict, qui: str) -> str:
    """Il simbolo che la persona ha scritto per questa sezione, dove ha rifiutato l'esempio, dalla colonna rifiuti; ""
    se ha detto solo «no», o se la cella non porta un simbolo scritto da qualcuno (simbolo_del_rifiuto)."""
    return simbolo_del_rifiuto(rifiuto(r, qui))


# il simbolo che la persona scrive per il suo capitolo: da uno a tre caratteri senza spazi, come nella pagina del
# controllo (la SIMBOLO di controllo.py)
SIMBOLO_SCRITTO = re.compile(r"[^`\s]{1,3}")


def simbolo_del_rifiuto(v) -> str:
    """Il simbolo che una voce della colonna rifiuti porta, o "" se non ne porta uno che possa entrare nel testo. Come
    nella colonna conferma, un valore che non si riconosce non arriva nel .md come testo, e la regola e' piu' stretta:
    una decisione scritta con i segni di enfasi intorno («_x», «no*») non e' un simbolo. Una voce vale solo
    nella forma che il controllo scrive, {"simbolo", "chi"}, con il nome di chi l'ha scritta, perche' e' a suo nome che
    il simbolo entra; e il simbolo e' un carattere che conferma_simbolo legge come un valore, non una decisione, una
    parola, una domanda o degli spazi. Un valore che non regge lascia il capitolo da confermare, e la pagina chiede di
    nuovo quale simbolo si vede."""
    if not isinstance(v, dict) or not isinstance(v.get("simbolo"), str) or not isinstance(v.get("chi"), str):
        return ""
    if not v["chi"].strip():
        return ""
    s = v["simbolo"].strip()
    # come per un valore scritto nella colonna conferma, un punto, una virgola o un esclamativo in coda non sono suoi
    s = s.rstrip(" .!,;:") or s
    return s if simbolo_del_capitolo_valido(s) else ""


def simbolo_del_capitolo_valido(s: str) -> bool:
    """Se un simbolo scritto per un capitolo puo' entrare nel testo: da uno a tre caratteri senza spazi, senza «?», e
    non una decisione, nemmeno scritta con l'apostrofo tipografico, con l'accento staccato dalla lettera o con i segni
    di enfasi intorno («si’», «*si», «ok_»). E' la regola di controllo.py, che scrive la colonna e la legge con la stessa
    funzione: i due programmi devono dare la stessa risposta su ogni cella."""
    n = unicodedata.normalize("NFC", s).replace("\u2019", "'").replace("\u2018", "'").strip(" \t`.!*_,;:").lower()
    return (bool(SIMBOLO_SCRITTO.fullmatch(s)) and "?" not in s and n not in SI_CONFERMA | NO_CONFERMA
            and conferma_simbolo({"conferma": s}) == "valore")


def rifiuto(r: dict, qui: str):
    """Che cosa la colonna rifiuti porta per questa sezione: {"simbolo", "chi"}, o "" dopo un «no»."""
    try:
        x = json.loads(r.get("rifiuti") or "{}")
    except ValueError:
        return ""
    return x.get(qui, "") if isinstance(x, dict) else ""


def simbolo_del_capitolo(r: dict, qui: str) -> str | None:
    """Dove la persona ha rifiutato l'esempio di un simbolo confermato altrove, il carattere e' disegnato diverso, e
    vale il simbolo che lei vi vede: il suo, o "" finche' non lo ha scritto; None dove non ha rifiutato."""
    if qui not in leggi_sezioni(r, "rifiutata_in"):
        return None
    return risposta_al_rifiuto(r, qui)


def valore_qui(r: dict, qui: str) -> str | None:
    """Che cosa vale il carattere della riga in questa sezione, oppure None se qui la riga non si applica."""
    s = simbolo_del_capitolo(r, qui)
    if s is None:
        return valore_attivo(r)
    return s or None


def nel_rapporto(r: dict, qui: str) -> tuple[str, str]:
    """Le colonne «Vale» e «Conferma» del rapporto di questa sezione: dove la persona ha rifiutato l'esempio, il simbolo
    che vale qui e chi l'ha scritto, o che il simbolo va scritto; altrove la riga com'e'. Il valore confermato in un
    altro capitolo, che qui non si applica, non si mostra come applicato."""
    capitolo = simbolo_del_capitolo(r, qui)
    if capitolo is None:
        return r.get("vale") or "", r.get("conferma") or "—"
    if capitolo:
        return capitolo, f"simbolo di questo capitolo, di {r.get('chi') or '?'}"
    return "", "esempio rifiutato qui: il simbolo va scritto"


def valore_attivo(r: dict) -> str | None:
    """Che cosa vale il carattere secondo la riga, oppure None se la riga non va applicata."""
    c = conferma_simbolo(r)
    if c == "si":
        # un sì a una riga senza valore proposto (il rapporto la mostra con «?») non dice quale carattere: la riga resta
        # da confermare, con il carattere giusto scritto nella colonna
        return r["vale"] if r.get("vale") else None
    if c in ("no", "ignota"):
        return None
    if c == "valore":
        # la persona ha scritto il valore giusto; un punto, una virgola o un esclamativo in coda non sono suoi, salvo
        # che il valore sia fatto solo di quelli («.»)
        v = (r.get("conferma") or "").strip()
        return v.rstrip(" .!,;:") or v
    return r["vale"] if r.get("stato") == "proposta" else None


# il nome di un font di simboli: «Symbol», «SymbolMT», «Symbol,Bold», «ABCDEF+Symbol». Nel suo strato di testo una
# lettera o un segno della meta' alta del codice sono il codice del carattere, non il carattere stampato: la «D» e' Δ,
# la «m» e' μ, la «´» e' ×. Altri font di simboli («MT Extra», «Mathematical Pi») entrano qui dopo una misura sul
# libro
FONT_DI_SIMBOLI = re.compile(r"symbol", re.I)
# i segni ASCII che nella codifica del font Symbol stanno per un altro carattere: ∀ ∃ ∋ ≅ ∴ ⊥ e l'estensore della
# radice. Cifre, parentesi, punti, virgole, «+» e «=» sono gli stessi; «-», «*» e «~» sono segni equivalenti (−, ∗, ∼)
SEGNI_DI_SIMBOLI = "\"$'@\\^`"
# l'inizio della marca che la nota di un punto porta quando la proposta non si fa per un carattere che la tabella dei
# simboli non traduce: controllo.py la legge con la stessa forma
MARCA_SIMBOLI = "carattere non tradotto dalla tabella dei simboli: "
# il ritaglio a due pezzi di una voce del campione (righe_della_frase): la parte delle lettere e cifre della frase che
# una zona deve portare per averla quasi tutta; e, per una frase che esce dalla zona, la parte del tratto fra il bordo
# e dove la frase arriva che deve essere la frase
PARTE_DELLA_FRASE = 0.7
PARTE_AL_BORDO = 0.9
# la marca intera dentro una nota, com'e' scritta da simboli_in_sospeso e aggiunta da marca_dei_sospesi
MARCA_NELLA_NOTA = re.compile("; " + re.escape(MARCA_SIMBOLI) + r"font .*?, U\+[0-9A-F]{4,6}, [^;]*")


def codice_di_simboli(font: str, c: str) -> bool:
    """Se il carattere c, nel font della pagina, e' il codice di un font di simboli che sta per un altro carattere."""
    if not c or not FONT_DI_SIMBOLI.search(font or ""):
        return False
    return (c.isascii() and c.isalpha()) or c in SEGNI_DI_SIMBOLI or 0xA0 <= ord(c[0]) <= 0xFF


def perche_non_tradotto(r: dict | None, qui: str) -> str:
    """Perche' la tabella dei simboli non traduce in questa sezione il carattere della riga r (None: nessuna riga),
    detto con le parole della nota del punto."""
    if r is None:
        return "senza riga"
    if simbolo_del_capitolo(r, qui) == "":
        return "esempio rifiutato qui senza simbolo"
    c = conferma_simbolo(r)
    if c == "ignota":
        return "conferma non riconosciuta"
    if c == "si" and not r.get("vale"):
        return "sì senza valore"
    return f"riga {r.get('stato') or 'senza stato'}"


# ---------------------------------------------------------------- verifica

def nomi_di_chi(righe) -> list[str]:
    """I nomi di chi ha visto, dal registro — le persone, i giudici («giudici 3/3») e la regola generale quando
    hanno deciso loro —,
    ognuno su una riga sola e senza doppioni. Sono testo libero: un nome scritto su due righe spezzerebbe la
    riga dello stato, che va in stato-verifica.json e da li' in index.md, anche quando la riscrive pdf2md.py."""
    return sorted({" ".join(r["chi"].split()) for r in righe if (r.get("chi") or "").strip()})


def etichetta_verifica(indice: str, md: list[str]) -> str:
    """L'etichetta della riga della verifica nella lingua che index.md usa gia'. pdf2md.py la sceglie dalla
    lingua del testo che converte - per un libro, quella del capitolo convertito per ultimo - e la scrive
    nel titolo del sommario, nella riga della conversione e nella riga della verifica; la lingua dei primi
    blocchi del .md puo' essere un'altra, e vale solo se index.md non ne porta nessuna: altrimenti index.md
    mescolerebbe due lingue, e l'etichetta cambierebbe a ogni giro."""
    for x in pdf2md.LABELS.values():
        if re.search(rf"^## {re.escape(x['contents'])}[ \t]*$", indice, re.M):
            return x.get("verification", "Verification")
    for x in pdf2md.LABELS.values():
        v = re.escape(x.get("verification", "Verification"))
        if re.search(rf"^- {re.escape(x['converted'])}: |^- {v}: | · {v}: ", indice, re.M):
            return x.get("verification", "Verification")
    return pdf2md.LABELS[pdf2md.lingua("\n".join(md[:200]))].get("verification", "Verification")


class Verifica:
    def __init__(self, pdf: Path, nome: str | None):
        self.pdf = pdf
        # le parole che MinerU ha letto nel documento: servono a sciogliere le legature senza codice del PDF
        Pagina.VOCABOLARIO = pdf2md._parole_mineru(pdf)
        self.cartella = pdf.parent
        self.raw = self.cartella / "_raw"
        self.suffisso = f"-{nome}" if nome else ""
        f_mappa = self.raw / f"mappa{self.suffisso}.json"
        if not f_mappa.exists():
            sys.exit(f"Manca {f_mappa}: rilanciare pdf2md.py su questo documento.")
        self.mappa = json.loads(f_mappa.read_text(encoding="utf-8"))
        self.file_md = self.cartella / self.mappa["file"]
        self.md = self.file_md.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
        # l'impronta del .md che questa verifica legge: lo stato la porta, e chi rimette la riga dello stato in
        # index.md sa se vale ancora per il .md che ha davanti
        self.md_sha256 = pdf2md.impronta_md(self.file_md)
        self.elementi = self.mappa["elementi"]
        middle = json.loads((self.raw / self.mappa["mineru"] / "middle_json.json").read_text(encoding="utf-8"))
        self.pagine_b = {p["page_idx"]: p for p in middle["pages"]}
        self.doc = pdfium.PdfDocument(str(pdf))
        self.pagine_a: dict[int, Pagina] = {}
        # lettura C (MinerU basic, solo ottica), se c'e'
        f_c = self.raw / f"mineru-ocr{self.suffisso}" / "middle_json.json"
        self.pagine_c = {p["page_idx"]: p for p in json.loads(f_c.read_text(encoding="utf-8"))["pages"]} \
            if f_c.exists() else {}
        self.lettura_c: dict[int, dict[int, tuple]] = {}   # pagina -> {carattere A: (lettura, zona C, posizione)}
        self.righe_simboli: dict[tuple[str, str], dict] = {}
        self.punti: list[dict] = []
        self.ignoti: collections.Counter = collections.Counter()
        self.indizi: list[dict] = []   # materiale per la tabella dei simboli
        self.stat = collections.Counter()
        self.solo_riga = None  # per le prove: controlla solo il gruppo che contiene questa riga del .md
        # riga del .md a cui comincia ogni blocco
        self.riga = []
        r = 1
        for t in self.md:
            self.riga.append(r)
            r += t.count("\n") + 2

    # ---- zone del PDF

    def pagina(self, pidx: int) -> Pagina:
        if pidx not in self.pagine_a:
            self.pagine_a[pidx] = Pagina(self.doc, pidx)
        return self.pagine_a[pidx]

    def foglie(self, pidx: int) -> dict[tuple[int, int | None], dict]:
        return foglie_di(self.pagine_b[pidx])

    def assegna(self, pidx: int) -> tuple[dict, list[int]]:
        return assegna_a(self.pagina(pidx), self.foglie(pidx))

    # ---- lettura C e tabella dei simboli

    def foglie_c(self, pidx: int) -> dict:
        return foglie_di(self.pagine_c[pidx]) if pidx in self.pagine_c else {}

    def c_sopra(self, pidx: int, bbox) -> str:
        """Il testo della lettura C nelle zone che si sovrappongono a bbox (per piu' di meta')."""
        out = []
        x0, y0, x1, y1 = bbox
        for k, f in sorted(self.foglie_c(pidx).items(), key=lambda kv: (kv[1]["bbox"][1], kv[1]["bbox"][0])):
            a0, b0, a1, b1 = f["bbox"]
            inter = max(0, min(x1, a1) - max(x0, a0)) * max(0, min(y1, b1) - max(y0, b0))
            area = min((x1 - x0) * (y1 - y0), (a1 - a0) * (b1 - b0)) or 1e-9
            if inter / area > 0.5:
                out.append(visibile(f["blocco"].get("content"), f["tipo"]))
        return " ".join(out)

    def c_vicino(self, pidx: int, n: int, largo: int = 40) -> str:
        """Il tratto della lettura C che corrisponde al carattere n della pagina."""
        r = self.lettura_c.get(pidx, {}).get(n)
        if not r:
            return ""
        _, chiave, j = r
        t = visibile(self.foglie_c(pidx)[chiave]["blocco"].get("content"), self.foglie_c(pidx)[chiave]["tipo"])
        return re.sub(r"\s+", " ", t[max(0, j - largo): j + largo])

    def simboli(self):
        """Costruisce (o aggiorna) la tabella dei simboli e la applica ai caratteri del PDF.
        Per ogni coppia (font, carattere) si conta che cosa leggono C (ovunque) e B (nelle formule)."""
        f_csv = self.raw / "simboli.csv"
        vecchie = leggi_simboli(f_csv)
        conta = collections.Counter()
        let_c: dict = collections.defaultdict(collections.Counter)
        let_b: dict = collections.defaultdict(collections.Counter)
        esempio: dict = {}
        errori: set = set()
        for p in self.mappa["pagine"]:
            pg = self.pagina(p)
            for n, ch in enumerate(pg.originale):
                if not ch.isspace():
                    conta[(pg.font[n], ch)] += 1
                    if pg.err[n]:
                        errori.add((pg.font[n], ch))
            # C: tutte le zone
            fc = self.foglie_c(p)
            self.lettura_c[p] = {}
            if fc:
                dentro, _ = assegna_a(pg, fc)
                for k, idx in dentro.items():
                    if not idx:
                        continue
                    t = visibile(fc[k]["blocco"].get("content"), fc[k]["tipo"])
                    for n, r in zip(idx, allinea([pg.originale[n] for n in idx], t)):
                        if r is not None:
                            self.lettura_c[p][n] = (r[0], k, r[1])
                            let_c[(pg.font[n], pg.originale[n])][r[0]] += 1
            # B: solo le formule (nel testo normale B riporta il testo del PDF, quindi non e' una prova)
            dentro_b, _ = self.assegnati[p] if hasattr(self, "assegnati") else self.assegna(p)
            fb = self.foglie(p)
            for k, idx in dentro_b.items():
                if fb[k]["tipo"] != "equation" or not idx:
                    continue
                t = visibile(fb[k]["blocco"].get("content"), "equation")
                for n, r in zip(idx, allinea([pg.originale[n] for n in idx], t)):
                    if r is not None:
                        let_b[(pg.font[n], pg.originale[n])][r[0]] += 1
            for n, ch in enumerate(pg.originale):
                esempio.setdefault((pg.font[n], ch), (p, n))

        # In un libro la tabella e' una sola, e lo stato di una riga non deve dipendere dall'ordine in cui si lavorano
        # le sezioni: i conteggi di ogni sezione stanno in un file accanto, la verifica di una sezione sostituisce i
        # soli suoi, e ogni riga non confermata si ricalcola sulla somma di tutte le sezioni. Le righe confermate da
        # una persona restano com'erano. La colonna delle sezioni dice quali sezioni, da sole, produrrebbero la riga:
        # e' di quelle la conferma che la persona deve dare
        qui = self.suffisso[1:] if self.suffisso else "-"
        f_conti = self.raw / CONTEGGI_SIMBOLI
        conti = leggi_conteggi(f_conti)
        conti[qui] = {chiave_conteggi(k): {"n": tot, "e": int(k in errori), "C": dict(let_c.get(k, {})),
                                           "B": dict(let_b.get(k, {}))} for k, tot in conta.items()}
        # con --riga la verifica mostra il confronto di un blocco e non scrive niente: la tabella dei simboli e i suoi
        # conteggi si calcolano in memoria, e i file restano com'erano
        if not getattr(self, "solo_riga", None):
            scrivi_conteggi(f_conti, conti)
        somma: dict = {}
        produttrici: dict = collections.defaultdict(set)
        for sez, per_chiave in conti.items():
            for ck, v in per_chiave.items():
                key = da_chiave_conteggi(ck)
                if key is None:
                    continue
                tot = somma.setdefault(key, [0, False, collections.Counter(), collections.Counter()])
                tot[0] += int(v.get("n", 0))
                tot[1] = tot[1] or bool(v.get("e"))
                tot[2].update(v.get("C", {}))
                tot[3].update(v.get("B", {}))
                if stato_del_simbolo(key[1], int(v.get("n", 0)), collections.Counter(v.get("C", {})),
                                     collections.Counter(v.get("B", {})), bool(v.get("e"))) is not None:
                    produttrici[key].add(sez)
        righe = {k: r for k, r in vecchie.items() if (r.get("conferma") or "").strip()}
        # le sezioni in cui la conferma vale si fissano qui, prima che la colonna delle sezioni diventi l'elenco delle
        # sezioni che producono la riga (sezioni_confermate)
        for r in righe.values():
            r["confermata_in"] = scrivi_sezioni(sezioni_confermate(r))
        for key, (tot, err, lc, lb) in somma.items():
            font, ch = key
            esito = stato_del_simbolo(ch, tot, lc, lb, err)
            if esito is None:
                if key in righe:
                    righe[key]["sezioni"] = scrivi_sezioni(produttrici[key] | sezioni_senza_conti(vecchie.get(key), conti))
                continue
            stato, valore = esito
            riga = righe.get(key, {})
            if key in esempio:
                p, n = esempio[key]
                ese = self.pagina(p).contesto(n, 25, 25)
            else:
                ese = (vecchie.get(key) or {}).get("esempio", "")
            riga.update({
                "font": font, "carattere": ch if ch.isprintable() else "", "codice": f"U+{ord(ch):04X}",
                "vale": riga.get("vale") if riga.get("conferma") else valore,
                "stato": riga.get("stato") if riga.get("conferma") else stato,
                "conferma": riga.get("conferma", ""), "chi": riga.get("chi", ""), "occorrenze": str(tot),
                "letture_C": ", ".join(f"{r or '(niente)'}×{v}" for r, v in lc.most_common(4)),
                "letture_B": ", ".join(f"{r or '(niente)'}×{v}" for r, v in lb.most_common(4)),
                "esempio": ese,
                "sezioni": scrivi_sezioni(produttrici[key] | sezioni_senza_conti(vecchie.get(key), conti)),
            })
            righe[key] = riga
        # una riga scritta prima che i conteggi ci fossero resta per le sole sezioni che non li hanno ancora: le altre
        # hanno detto, con i loro conteggi, se la producono
        altrove = {}
        for k, r in vecchie.items():
            if k in righe:
                continue
            sezioni = leggi_sezioni(r)
            if not sezioni:
                # una riga scritta senza la colonna delle sezioni: in un libro non si sa di chi e', e resta
                if self.suffisso:
                    altrove[k] = r
                continue
            sezioni = sezioni_senza_conti(r, conti)
            if sezioni:
                altrove[k] = dict(r, sezioni=scrivi_sezioni(sezioni))
        if (righe or altrove or vecchie) and not getattr(self, "solo_riga", None):
            scrivi_simboli(f_csv, {**altrove, **righe})
        # la tabella si applica intera: una riga che la somma delle sezioni rende proposta vale anche qui. Riguardano
        # questa sezione le righe confermate, quelle che produce e quelle il cui carattere qui compare; quali chiedano
        # una conferma lo dice simboli_da_confermare
        # dove la persona ha scritto il simbolo del capitolo, il simbolo entra nel testo a nome suo, e non di chi ha
        # confermato la riga altrove
        self.righe_simboli = {k: (dict(r, chi=rifiuto(r, qui)["chi"]) if simbolo_del_capitolo(r, qui) else r)
                              for k, r in righe.items()
                              if (r.get("conferma") or "").strip() or della_sezione(r, qui) or k in conta}
        # dove la persona ha rifiutato l'esempio, vale il simbolo che vi ha scritto, o niente finche' non lo scrive
        self.presenti_simboli = set(conta)
        tabella = {k: v for k, r in righe.items() if (v := valore_qui(r, qui)) is not None}
        for p in self.mappa["pagine"]:
            self.pagina(p).traduci(tabella)
        righe = self.righe_simboli
        self.stat["righe della tabella dei simboli"] = len(righe)
        self.stat["righe applicate (proposte o confermate)"] = len(tabella)
        self.stat["righe confermate da una persona"] = sum(1 for r in righe.values()
                                                           if conferma_simbolo(r) in ("si", "no", "valore"))

    # ---- punti

    def punto(self, tipo: str, pidx: int, bbox, md_idx: int | None, nel_pdf: str, nel_md: str, nota: str = "",
              c: str | None = None, fuoco: int | None = None, proposta: dict | None = None):
        if c is None and bbox and self.pagine_c:
            c = self.c_sopra(pidx, bbox)[:300]
        if fuoco is not None and bbox:
            # il ritaglio si stringe attorno al carattere in questione: qualche riga sopra e sotto
            pg = self.pagina(pidx)
            y, h = pg.cy[fuoco], max(pg.alt[fuoco], 0.008)
            x = pg.cx[fuoco]
            if not (bbox[0] - 0.01 <= x <= bbox[2] + 0.01 and bbox[1] - 0.01 <= y <= bbox[3] + 0.01):
                # il carattere sta in un'altra zona dello stesso gruppo (altra colonna): si usa la sua
                zona = next((z for z, idx in self.assegna(pidx)[0].items() if fuoco in idx), None)
                bbox = list(self.foglie(pidx)[zona]["bbox"]) if zona is not None else \
                    [max(0, x - 0.25), max(0, y - 3 * h), min(1, x + 0.25), min(1, y + 3 * h)]
            bbox = [bbox[0], max(bbox[1], y - 2.5 * h), bbox[2], min(bbox[3], y + 2.5 * h)]
        # dove sta il prima della proposta nel blocco del .md: serve a dare contesto alla correzione che ne nasce,
        # quando il suo prima compare piu' volte nella pagina
        posto = proposta.pop("posto", None) if proposta else None
        self.punti.append({"tipo": tipo, "pagina": pidx + 1, "bbox": bbox,
                           "riga_md": self.riga[md_idx] if md_idx is not None else None,
                           "blocco_md": md_idx, "pdf": nel_pdf, "md": nel_md, "c": c or "", "nota": nota,
                           "proposta": proposta, **({"posto_md": posto} if posto else {})})

    # ---- il controllo

    def prepara(self):
        """La parte che dipende solo dal PDF e dalla mappa, non dal testo del .md: si fa una volta."""
        if getattr(self, "pronto", False):
            return
        assegnati = {p: self.assegna(p) for p in self.mappa["pagine"]}
        foglie = {p: self.foglie(p) for p in self.mappa["pagine"]}

        def risolvi(f: dict) -> list[tuple[int, int, int | None]]:
            if f["s"] is not None or (f["i"], None) in foglie[f["p"]]:
                return [(f["p"], f["i"], f["s"])]
            return [(f["p"], i, s) for (i, s) in foglie[f["p"]] if i == f["i"]]

        # gruppi: blocchi del .md e zone del PDF legati tra loro
        padre: dict = {}

        def trova(x):
            while padre.setdefault(x, x) != x:
                padre[x] = padre[padre[x]]
                x = padre[x]
            return x

        confrontabili = {"testo", "titolo", "didascalia", "nota", "rif", "codice", "formula", "tabella"}
        usate: dict[tuple, str] = {}
        for k, e in enumerate(self.elementi):
            for f in e["fonti"]:
                for z in risolvi(f):
                    if e["tipo"] in confrontabili:
                        padre[trova(("m", k))] = trova(("z", z))
                        usate[z] = e["tipo"]
                    else:
                        usate.setdefault(z, e["tipo"])
        gruppi: dict = collections.defaultdict(lambda: {"md": [], "zone": []})
        for k, e in enumerate(self.elementi):
            if e["tipo"] in confrontabili and e["fonti"]:
                g = gruppi[trova(("m", k))]
                g["md"].append(k)
                for f in e["fonti"]:
                    for z in risolvi(f):
                        if z not in g["zone"]:
                            g["zone"].append(z)

        self.gruppi = list(gruppi.values())
        self.assegnati = assegnati
        self.foglie_pg = foglie
        self.usate = usate
        self.confrontabili = confrontabili
        self.simboli()
        self.pronto = True

    def fermati_sui_conflitti(self):
        """Un registro, una tabella dei simboli o i suoi conteggi, un campione o le correzioni con i marcatori di un
        conflitto, i conteggi che non si leggono, o un CSV con due
        righe per lo stesso punto o carattere (un conflitto risolto togliendo i soli marcatori), si risolvono a mano: letti
        come righe qualunque, fra le due parti deciderebbe l'ordine delle righe, e riscritti perderebbero il conflitto.
        Lo stesso per un CSV che si perderebbe in parte alla riscrittura: in un'altra codifica, con una colonna che la
        verifica non scrive, con una riga senza il suo codice o con piu' campi dell'intestazione. La verifica si ferma
        prima di scrivere, e dice quale file."""
        for nome in (f"registro{self.suffisso}.csv", "simboli.csv", f"campione{self.suffisso}.csv",
                     f"correzioni{self.suffisso}.json", f"correzioni-esito{self.suffisso}.json", CONTEGGI_SIMBOLI):
            f = self.raw / nome
            if not f.exists():
                continue
            if nome.startswith("registro"):
                # il registro lo legge il suo modulo, con la stessa serie di controlli per ogni programma
                # (una riga con meno campi, o un registro vuoto, il modulo li legge: la verifica che li riscriverebbe
                # si ferma qui, prima di rifare i ritagli, e non in fondo, a lavoro fatto)
                try:
                    R = persona.Registro(f)
                except persona.FuoriForma as e:
                    sys.exit(f"VERIFICA - _raw/{nome} {e}; poi si rilancia la verifica")
                if R.corte:
                    sys.exit(f"VERIFICA - _raw/{nome} {R.perche_corte()}; poi si rilancia la verifica")
                if R.vuoto:
                    sys.exit(f"VERIFICA - _raw/{nome} e' vuoto, non porta nemmeno l'intestazione (un salvataggio "
                             f"troncato?): va ripreso da una copia, o tolto se si vuole ripartire da zero; poi si "
                             f"rilancia la verifica")
                continue
            try:
                testo = f.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                # Excel su Windows salva il «CSV (delimitato dal separatore di elenco)» in un'altra codifica
                sys.exit(f"VERIFICA - _raw/{nome} non e' in UTF-8 (Excel: «Salva con nome», «CSV UTF-8»): va risalvato, "
                         f"poi si rilancia la verifica")
            if re.search(MARCATORE_CONFLITTO, testo, re.M):
                sys.exit(f"VERIFICA - _raw/{nome} porta i marcatori di un conflitto: va risolto a mano, poi si rilancia "
                         f"la verifica")
            if nome == CONTEGGI_SIMBOLI:
                # riscritto con la sola sezione di oggi, perderebbe i conteggi delle altre
                try:
                    leggi_conteggi(f)
                except ValueError as e:
                    sys.exit(f"VERIFICA - _raw/{e}; poi si rilancia la verifica")
            if not nome.endswith(".csv"):
                continue
            lettore = csv.DictReader(io.StringIO(testo, newline=""), delimiter=";")
            righe = list(lettore)
            # la riscrittura tiene le sole colonne che la verifica scrive: una colonna aggiunta per le note sparirebbe
            campi = CAMPI_SIMBOLI if nome == "simboli.csv" else Verifica.CAMPI_CAMPIONE
            ignote = [c for c in (lettore.fieldnames or []) if c not in campi]
            if ignote:
                sys.exit(f"VERIFICA - _raw/{nome} porta colonne che la verifica non scrive ({', '.join(ignote[:5])}): alla "
                         f"riscrittura si perderebbero; il loro testo va in una colonna del file, poi si rilancia la verifica")
            # una riga con piu' campi dell'intestazione (un «;» in un commento scritto senza virgolette), o senza il suo
            # codice, si perderebbe alla riscrittura: la sistema una persona. Nel campione, che il programma scrive da se',
            # due righe uguali di una tabella hanno lo stesso codice, e due righe con lo stesso codice non sono un conflitto
            if nome == "simboli.csv":
                chiave, senza = ("font", "codice"), (lambda r: not codice_leggibile(r.get("codice") or ""))
            else:
                chiave, senza = None, (lambda r: False)
            storte = [r.get("id") or r.get("codice") or f"riga {k}" for k, r in enumerate(righe, 2) if None in r or senza(r)]
            # un conflitto risolto togliendo le sole righe dei marcatori lascia le due parti: due righe per lo stesso
            # punto, o per lo stesso carattere, e fra le due deciderebbe l'ordine
            viste = collections.Counter(tuple(r.get(k) or "" for k in chiave) for r in righe) if chiave else {}
            doppie = [" ".join(k) for k, n in viste.items() if n > 1 and any(k)]
            if doppie or storte:
                perche = (f"due righe per {', '.join(doppie[:5])}" if doppie else
                          f"righe senza il loro codice, o con piu' campi dell'intestazione ({', '.join(storte[:5])})")
                sys.exit(f"VERIFICA - _raw/{nome} porta {perche}: quale valga, o come vada scritta, lo decide una "
                         f"persona, poi si rilancia la verifica")

    def esegui(self, solo_blocchi: set[int] | None = None):
        """Controlla tutto. Con solo_blocchi (per la prova degli errori) controlla solo i gruppi
        che contengono quei blocchi del .md, senza copertura e struttura."""
        assert len(self.md) == len(self.elementi), \
            f"il .md ha {len(self.md)} blocchi, la mappa {len(self.elementi)}: rilanciare pdf2md.py"
        self.fermati_sui_conflitti()
        self.prepara()
        assegnati, foglie, usate, confrontabili = self.assegnati, self.foglie_pg, self.usate, self.confrontabili
        for g in self.gruppi:
            if self.solo_riga and not any(self.riga[k] == self.solo_riga for k in g["md"]):
                continue
            if solo_blocchi is not None and not solo_blocchi.intersection(g["md"]):
                continue
            tipo = self.elementi[g["md"][0]]["tipo"]
            self.sostituzioni = {}
            if tipo == "formula":
                self.gruppo_formula(g, assegnati)
            elif tipo == "tabella":
                self.gruppo_tabella(g, assegnati, foglie)
            else:
                self.gruppo_testo(g, assegnati)
            self.spazi_prima_del_segno(g)
            self.sostituzioni = {}
        if solo_blocchi is not None or self.solo_riga:
            return

        # zone scartate, figure, zone dimenticate, testo fuori da ogni zona
        scartate = {(s["p"], s["i"], s["s"]): s for s in self.mappa["scartati"]}
        # un testo scartato che si ripete (a meno delle cifre) in almeno due pagine e' un'intestazione
        pagine_scarto: dict[str, set[int]] = collections.defaultdict(set)
        for p in self.mappa["pagine"]:
            dentro, _ = assegnati[p]
            for (i, s), idx in dentro.items():
                if (p, i, None) in scartate or (p, i, s) in scartate:
                    pagine_scarto[pdf2md.chiave(self.pagina(p).zona(idx))].add(p)
        for p in self.mappa["pagine"]:
            pg = self.pagina(p)
            dentro, fuori = assegnati[p]
            for (i, s), idx in dentro.items():
                z = (p, i, s)
                n_forti = len(pg.forti(idx))
                fg = foglie[p][(i, s)]
                if z in usate and usate[z] in confrontabili:
                    continue
                if (p, i, None) in scartate or z in scartate:
                    sc = scartate.get(z) or scartate[(p, i, None)]
                    testo = pg.zona(idx)
                    if not n_forti:
                        continue
                    if len(pagine_scarto[pdf2md.chiave(testo)]) >= 2:
                        self.stat["caratteri scartati: intestazioni ripetute"] += n_forti
                    elif numero_di_pagina(testo):
                        self.stat["caratteri scartati: numeri di pagina"] += n_forti
                    else:
                        self.stat["caratteri scartati: testi unici (da guardare)"] += n_forti
                        self.punto("testo scartato", p, fg["bbox"], None, testo, "(non presente)",
                                   f"MinerU l'ha classificato '{sc['tipo']}' e non e' entrato nel .md: "
                                   "va confermato che non e' contenuto del documento")
                elif fg["padre"] in ("image", "chart") and fg["tipo"].endswith("_body"):
                    self.stat["caratteri dentro figure (non verificabili)"] += n_forti
                elif n_forti:
                    self.stat["caratteri in zone non usate"] += n_forti
                    self.punto("zona non usata", p, fg["bbox"], None, pg.zona(idx),
                               "(non presente)", f"zona di tipo '{fg['tipo']}' letta da MinerU ma assente dal .md")
            self.fuori_zona(p, fuori)
        self.illeggibili()
        self.refusi_numeri()
        self.struttura()

    REFUSO_L = "refuso dell'originale"
    CHI_REGOLA_L = "regola generale: la l dentro un numero"   # finisce nei file di chi usa: nessun nome di persona

    def refusi_numeri(self):
        """Ogni «l» stampata dentro un numero diventa una riga del registro, gia' chiusa come «originale» dalla
        regola generale: il .md deve avere la cifra 1 (lo controlla il confronto, dove la «l»
        vale gia' 1), il registro tiene traccia di che cosa e' stampato."""
        for p in self.mappa["pagine"]:
            pg = self.pagina(p)
            for i in pg.refusi_l:
                j = i + 1
                while j < len(pg.originale) and pg.originale[j].isdigit():
                    j += 1
                stampato = "".join(pg.originale[i:j])
                m = 0.012
                bbox = [max(0, pg.x0[i] - 0.08), max(0, pg.cy[i] - m), min(1, pg.x1[j - 1] + 0.08), min(1, pg.cy[i] + m)]
                self.stat["refusi dell'originale: «l» stampata dentro un numero (vale 1)"] += 1
                self.punto(self.REFUSO_L, p, bbox, None, pg.contesto(i, 30, 30), "1" + stampato[1:],
                           f"il libro stampa «{stampato}» con la lettera l al posto della cifra 1: vale "
                           f"«1{stampato[1:]}» (regola generale: la l dentro un numero)", fuoco=i)

    def illeggibili(self):
        """Caratteri che nel PDF non hanno un codice valido (pdf2md li scrive "�"): PDF e .md hanno lo
        stesso carattere rotto, quindi il confronto non li vede. Ognuno diventa un punto da guardare."""
        for k, testo in enumerate(self.md):
            if "�" not in testo or not self.elementi[k]["fonti"]:
                continue
            pos = [m.start() for m in re.finditer("�", testo)]
            # i caratteri rotti del PDF nelle zone del blocco, nell'ordine
            rotti = []
            for f in self.elementi[k]["fonti"]:
                pg = self.pagina(f["p"])
                x0, y0, x1, y1 = f["bbox"]
                rotti += [(f["p"], n, f["bbox"]) for n, c in enumerate(pg.originale)
                          if (ord(c) < 32 and c not in "\r\n\t" or c == "\x7f")
                          and x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002]
            f0 = self.elementi[k]["fonti"][0]
            for j, q in enumerate(pos):
                p, fuoco, bbox = rotti[j] if len(rotti) == len(pos) else (f0["p"], None, f0["bbox"])
                self.stat["caratteri senza codice nel PDF"] += 1
                # legature senza codice («�ow» per «flow»): se la parola con fi, fl, ff, ffi o ffl al posto di
                # � si trova, una sola, come parola intera nella seconda lettura C della stessa zona, la
                # verifica la propone (poi decide chi legge il ritaglio, come per ogni proposta)
                prop, c = None, ""
                parola = next((m for m in re.finditer(r"[A-Za-z]*�[A-Za-z]*", testo) if m.start() <= q < m.end()), None)
                if parola and len(parola.group(0)) >= 3 and parola.group(0).count("�") == 1 and self.pagine_c:
                    c = self.c_sopra(p, list(bbox)) or ""
                    buone = [x for x in (parola.group(0).replace("�", leg) for leg in ("fi", "fl", "ff", "ffi", "ffl"))
                             if re.search(r"(?<![A-Za-z])" + re.escape(x) + r"(?![A-Za-z])", c)]
                    if len(buone) == 1 and len(re.findall(r"(?<![A-Za-z�])" + re.escape(parola.group(0)) + r"(?![A-Za-z�])",
                                                          testo)) == 1:
                        prop = {"prima": parola.group(0), "dopo": buone[0], "origine": "lettura C"}
                        self.stat["caratteri senza codice: legatura proposta dalla lettura C"] += 1
                self.punto("carattere illeggibile", p, list(bbox), k,
                           self.pagina(p).contesto(fuoco) if fuoco is not None else "",
                           testo[max(0, q - 40): q + 40].replace("\n", " "),
                           "nel PDF questo carattere non ha un codice valido (per esempio il puntino di ṁ o la "
                           "barra di ≠): nel .md e' scritto �, va scritto il carattere che si vede", fuoco=fuoco,
                           c=(c[:300] or None), proposta=prop)

    def testo_a(self, zone: list, assegnati, lette: set | None = None) -> tuple[str, list[tuple[int, int]]]:
        """Caratteri forti del PDF nelle zone date, in ordine. Con (pagina, indice) di ognuno. Una zona senza testo nel
        PDF da' le lettere della lettura di MinerU, tutte con il posto del primo carattere della zona, o il primo della
        pagina: non sono caratteri del PDF, e il loro posto non dice dove stanno. Se lette e' dato, vi entrano i loro
        indici nel testo."""
        car, dove = [], []
        sost = getattr(self, "sostituzioni", {})
        for p, i, s in zone:
            pg = self.pagina(p)
            if (p, i, s) in sost:
                # zona senza testo nel PDF: si usa la lettura di MinerU (gia' segnalata come punto)
                t = pdf2md.paragrafo(pdf2md.inline(sost[(p, i, s)].get("content")))
                n0 = assegnati[p][0].get((i, s), [0])[:1] or [0]
                for genere, pezzi, _ in segmenti_md(t, "testo", None):
                    for c, _ in pezzi:
                        if lette is not None:
                            lette.add(len(car))
                        car.append(c)
                        dove.append((p, n0[0]))
                continue
            for c, n in pg.forti(assegnati[p][0].get((i, s), [])):
                car.append(c)
                dove.append((p, n))
        return "".join(car), dove

    def caratteri_zone(self, zone: list, assegnati) -> list[tuple[int, int]]:
        """Tutti i caratteri del PDF (anche i segni) nelle zone date: (pagina, indice)."""
        return [(p, n) for p, i, s in zone for n in assegnati[p][0].get((i, s), [])]

    def bbox_di(self, zone: list) -> tuple[int, list[float]]:
        p0 = zone[0][0]
        bb = [self.foglie(p)[(i, s)]["bbox"] for p, i, s in zone if p == p0]
        return p0, [min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)]

    def indizio(self, dove_a: list[tuple[int, int]], solo_a: str, solo_b: str, vis_b: str, contesto: str):
        """Mette da parte una differenza dentro una formula: serve a costruire la tabella dei simboli."""
        fonti = []
        resto = collections.Counter(solo_a)
        deboli_a = []
        for p, n in dove_a:
            pg = self.pagina(p)
            c = norm(pg.ch[n])
            if len(c) == 1 and resto.get(c, 0) > 0:
                resto[c] -= 1
                fonti.append([c, pg.font[n]])
        self.indizi.append({"solo_pdf": fonti, "solo_md": solo_b, "contesto": contesto, "deboli": deboli_a})

    def zone_senza_testo(self, g: dict, assegnati) -> list:
        """Zone del gruppo dove il PDF non ha testo scritto (per esempio etichette disegnate dentro
        un'immagine): li' MinerU ha letto l'immagine, e c'e' una sola lettura."""
        out = []
        for p, i, s in g["zone"]:
            if not self.pagina(p).forti(assegnati[p][0].get((i, s), [])):
                out.append((p, i, s))
        return out

    def gruppo_testo(self, g: dict, assegnati):
        vuote = self.zone_senza_testo(g, assegnati)
        if vuote:
            # il testo di MinerU per queste zone prende il posto del PDF nel confronto,
            # e ogni zona diventa un punto a se': "letto solo dall'immagine"
            for p, i, s in vuote:
                fg = self.foglie(p)[(i, s)]
                t = pdf2md.paragrafo(pdf2md.inline(fg["blocco"].get("content")))
                k = g["md"][0]
                self.stat["zone di testo senza testo nel PDF"] += 1
                c = self.c_sopra(p, fg["bbox"])
                fb = "".join(x for x, _ in forti_di(visibile(fg["blocco"].get("content"), fg["tipo"])))
                fc = "".join(x for x, _ in forti_di(c))
                if fb and fb == fc:
                    self.stat["zone senza testo nel PDF: B e C concordi"] += 1
                    continue
                pg_z = self.pagina(p)
                if not fb and any(not pg_z.originale[n].isspace() for n in assegnati[p][0].get((i, s), [])):
                    # la zona nel PDF ha solo segni (il triangolino «◁» di fine soluzione), e anche il .md non ha
                    # lettere ne' cifre: non c'e' niente da confrontare. La lettura ottica che ci vede una lettera
                    # («A») confonde le forme simili
                    self.stat["zone con soli segni nel PDF e nel .md (nessuna lettera o cifra)"] += 1
                    continue
                self.punto("letto solo dall'immagine", p, fg["bbox"], k, "(nel PDF non c'e' testo scritto)", t[:200],
                           "nel PDF non c'e' testo scritto: B (che ha scritto il .md) e C (seconda lettura) non coincidono"
                           if self.pagine_c else "una sola lettura (MinerU dall'immagine)", c=c[:300])
            self.sostituzioni = {z: self.foglie(z[0])[(z[1], z[2])]["blocco"] for z in vuote}
        else:
            self.sostituzioni = {}
        self.lette_da_mineru = set()
        a, dove = self.testo_a(g["zone"], assegnati, self.lette_da_mineru)
        b_car, b_pos, formule, sorgenti = [], [], [], []
        for k in g["md"]:
            for genere, pezzi, src in segmenti_md(self.md[k], self.elementi[k]["tipo"], self.ignoti):
                if genere == "f":
                    formule.append((len(b_car), len(b_car) + len(pezzi)))
                    sorgenti.append((k, pezzi[0][1] if pezzi else 0, src))
                    self.stat["formule in linea"] += 1
                b_car += [c for c, _ in pezzi]
                b_pos += [(k, pos) for _, pos in pezzi]
        b = "".join(b_car)
        self.stat["blocchi di testo"] += 1
        self.stat["caratteri di testo confrontati"] += len(a)
        diff = confronta_seq(a, b, formule)
        coperte = list(confronta_seq.coperte)
        # corrispondenza tra le lettere del PDF e quelle del .md, dove coincidono
        a2b: dict[int, int] = {}
        for t, i1, i2, j1, j2 in confronta_seq.ops:
            if t == "equal":
                for x in range(i2 - i1):
                    a2b[i1 + x] = j1 + x
        self.allineamento = (dove, b_pos, a2b)
        ops = list(confronta_seq.ops)
        self.segni_testo(g, assegnati, dove, coperte)
        self.punteggiatura_testo(g, assegnati, dove, coperte, ops)
        # apici e pedici delle formule in linea
        if not getattr(self, "sostituzioni", {}):
            per_formula = {(fs, fe): src for (fs, fe), src in zip(formule, sorgenti)}
            for a0, a1, fs, fe in coperte:
                if a1 <= a0 or (fs, fe) not in per_formula:
                    continue
                (p0, n0), (p1, n1) = dove[a0], dove[a1 - 1]
                if p0 != p1:
                    continue
                pg = self.pagina(p0)
                vicini = [pg.taglia[n] for n in range(max(0, n0 - 60), min(len(pg.ch), n1 + 60))
                          if pg.taglia[n] > 1.5 and pg.ch[n].isalnum()]
                normale = sorted(vicini)[len(vicini) // 2] if vicini else None
                k, pos, src = per_formula[(fs, fe)]
                self.stat["formule in linea: apici e pedici controllati"] += 1
                for n, c, la, lb in confronta_livelli(livelli_pdf(pg, list(range(n0, n1 + 1)), normale),
                                                      livelli_latex(src, display=False)):
                    n = n if n is not None else n0
                    self.punto("apice/pedice", p0, self.bbox_di(g["zone"])[1], k, pg.contesto(n, 30, 30),
                               f"${src}$", f"'{c}': nel PDF è {NOMI_LIVELLO[la]}, nel .md è {NOMI_LIVELLO[lb]}",
                               fuoco=n)
        if self.solo_riga:
            print("zone:", g["zone"], "blocchi md:", g["md"])
            print("A:", a)
            print("B:", b)
            print("formule in B:", formule)
            for d in diff:
                print("  diff:", d)
        if not diff:
            self.stat["blocchi di testo uguali"] += 1
            return
        for d in diff:
            a0, a1 = d["a"]
            b0, b1 = d["b"]
            if dove:
                p, n = dove[min(a0, len(dove) - 1)]
                nel_pdf = self.pagina(p).contesto(n, 40, 40 + (a1 - a0))
            else:
                p, nel_pdf = g["zone"][0][0], "(nessun testo nel PDF in questa zona)"
            if b_pos:
                k, pos = b_pos[min(b0, len(b_pos) - 1)]
                nel_md = self.md[k][max(0, pos - 40): pos + 40 + (b1 - b0)].replace("\n", " ")
            else:
                k, nel_md = g["md"][0], "(blocco vuoto)"
            _, bbox = self.bbox_di(g["zone"])
            c = self.c_vicino(*dove[min(a0, len(dove) - 1)]) if dove else None
            fuoco = dove[min(a0, len(dove) - 1)][1] if dove and dove[min(a0, len(dove) - 1)][0] == p else None
            # il tratto del PDF viene dalla lettura di MinerU di una zona senza testo nel PDF: i posti di quelle lettere
            # non sono caratteri della pagina (in una pagina senza testo non ce n'e' nessuno), e non danno ne' il
            # ritaglio stretto, ne' i caratteri da guardare, ne' un testo da cui prendere la correzione
            da_mineru = bool(dove) and any(x in self.lette_da_mineru
                                           for x in range(min(a0, len(dove) - 1), max(a1, a0 + 1)))
            if da_mineru:
                fuoco = None
            if d["dove"] == "formula":
                if not d["solo_a"] and set(d["solo_b"]) == {","} and dove and a1 > a0 and dove[a0][0] == dove[a1 - 1][0] \
                        and not da_mineru:
                    # "$h = 100,500$ , and" contro "h = 100, 500, and": nella formula del .md la virgola sta tra
                    # due cifre e conta, nel PDF e' seguita da uno spazio e non conta. Se nel tratto del PDF le
                    # virgole ci sono tutte, i caratteri sono gli stessi
                    pg_v = self.pagina(dove[a0][0])
                    n_v = sorted(n for _, n in dove[a0:a1])
                    if sum(pg_v.ch[n] == "," for n in range(n_v[0], n_v[-1] + 1)) >= b[b0:b1].count(","):
                        self.stat["virgole di elenco dentro una formula in linea: ci sono anche nel PDF"] += 1
                        continue
                self.stat["formule in linea diverse"] += 1
                self.indizio([x for i, x in enumerate(dove[a0:a1], a0) if i not in self.lette_da_mineru],
                             d["solo_a"], d["solo_b"], "", nel_md)
                prop = None
                i_f = next((i for i, (fs, fe) in enumerate(formule) if fs <= b0 < fe), None)
                if i_f is not None:
                    kf, _, src = sorgenti[i_f]
                    nuovo = proposta_sosia(src, d["solo_a"], d["solo_b"]) or \
                        proposta_pedice_virgola(src, d["solo_a"], d["solo_b"])
                    if nuovo and self.md[kf].count(f"${src}$") == 1:
                        prop = {"prima": f"${src}$", "dopo": f"${nuovo}$", "origine": "lettura"}
                self.punto("formula in linea", p, bbox, k, nel_pdf, nel_md,
                           f"solo nel PDF: '{d['solo_a']}'  solo nel .md: '{d['solo_b']}'", c=c, fuoco=fuoco,
                           proposta=prop)
            else:
                # solo maiuscole/minuscole, e il .md coincide con la lettura ottica C: il PDF scrive in minuscolo
                # lettere che il suo font disegna maiuscole (maiuscoletto: «chapter» che si vede «CHAPTER»)
                # (solo parole intere di almeno 4 lettere, trovate come parola nella lettura C: una lettera
                # sola cambiata di maiuscola resta sempre un punto)
                if len(d["solo_a"]) >= 4 and d["solo_a"] != d["solo_b"] and d["solo_a"].lower() == d["solo_b"].lower() \
                        and d["solo_a"].islower() and d["solo_b"].isupper() \
                        and re.search(r"(?<![A-Za-z])" + re.escape(d["solo_b"]) + r"(?![A-Za-z])", c or ""):
                    self.stat["maiuscoletto: il .md coincide con la lettura C"] += 1
                    continue
                # legatura senza codice nel PDF («�ow»), lettere scritte nel .md da una correzione approvata
                # («flow»): il .md ha «fl» e il PDF, li', ha solo il carattere senza codice. Non e' una differenza
                # nuova: e' la stessa correzione vista dall'altra parte. Vale solo se la parola del .md e'
                # proprio il «dopo» di una correzione applicata il cui «prima» aveva «�»
                if not d["solo_a"] and d["solo_b"] in ("fi", "fl", "ff", "ffi", "ffl") and dove and b_pos:
                    pa, na = dove[min(a0, len(dove) - 1)]
                    pg_l = self.pagina(pa)
                    kb, mb = b_pos[min(b0, len(b_pos) - 1)]
                    parola = next((m.group(0) for m in re.finditer(r"[^\W\d_]+", self.md[kb]) if m.start() <= mb < m.end()), "")
                    if any(senza_codice(pg_l.originale[x]) for x in range(max(0, na - 3), na)) and any(
                            "�" in c["prima"] and c["dopo"] == parola for c in self.correzioni_applicate()):
                        self.stat["legature senza codice nel PDF: lettere confermate da una correzione approvata"] += 1
                        continue
                prop = None
                if da_mineru:
                    # la correzione la scrive la persona
                    self.stat["testo senza proposta: il tratto viene da una zona senza testo nel PDF"] += 1
                elif dove and b_pos:
                    pa0, na0 = dove[min(a0, len(dove) - 1)]
                    pa1, na1 = dove[a1 - 1] if a1 > a0 else (pa0, na0 - 1)
                    kb0, mb0 = b_pos[min(b0, len(b_pos) - 1)]
                    kb1, mb1 = b_pos[b1 - 1] if b1 > b0 else (kb0, mb0 - 1)
                    if pa0 == pa1 and kb0 == kb1:
                        prop = self.proposta(pa0, na0, na1 + 1, kb0, mb0, mb1 + 1)
                self.punto("testo", p, bbox, k, nel_pdf, nel_md,
                           f"solo nel PDF: '{d['solo_a'][:60]}'  solo nel .md: '{d['solo_b'][:60]}'"
                           f"{Verifica.marca_dei_sospesi(self, prop)}", c=c, fuoco=fuoco, proposta=prop)

    def segni_testo(self, g: dict, assegnati, dove: list, coperte: list):
        """Segni chiave (= + − ± × < > ...) del testo e delle formule in linea: stessi segni, stesso ordine."""
        sost = getattr(self, "sostituzioni", {})
        if any(z in sost for z in g["zone"]):
            # una parte del gruppo non ha testo nel PDF: qui il confronto dei segni non si puo' fare, e i conteggi lo dicono
            self.stat["gruppi senza il confronto dei segni (una zona senza testo nel PDF)"] += 1
            return
        # caratteri del PDF che stanno dentro una formula in linea (secondo l'allineamento delle lettere)
        in_formula: set = set()
        for a0, a1, _, _ in coperte:
            if a1 > a0 and a1 - 1 < len(dove):
                (p0, n0), (p1, n1) = dove[a0], dove[a1 - 1]
                if p0 == p1:
                    in_formula.update((p0, n) for n in range(n0, n1 + 1))
        sa = []
        for p, i, s in g["zone"]:
            pg = self.pagina(p)
            for n in assegnati[p][0].get((i, s), []):
                if (pg.originale[n] == "\x02" or trattino_dopo_legatura(pg, n)) and (p, n) not in in_formula:
                    x = self.trattino_a_capo(pg, n) if pg.originale[n] == "\x02" else \
                        self.trattino_a_capo(pg, n, tradotto=True)
                    if x:
                        sa.append((x, p, n))
                    continue
                for c in pg.ch[n]:
                    x = segno(c, (p, n) in in_formula, pg.ch[n - 1] if n else "",
                              pg.ch[n + 1] if n + 1 < len(pg.ch) else "")
                    if x:
                        sa.append((x, p, n))
        sb = [(x, k, pos) for k in g["md"] for x, pos in segni_md(self.md[k], self.elementi[k]["tipo"])]
        a, b = "".join(x[0] for x in sa), "".join(x[0] for x in sb)
        if self.solo_riga:
            print("segni A:", [(x, self.pagina(p).contesto(n, 12, 12)) for x, p, n in sa])
            print("segni B:", [(x, self.md[k][max(0, pos - 12):pos + 12]) for x, k, pos in sb])
        self.stat["segni chiave confrontati nel testo"] += len(a)
        if a == b:
            return
        _, bbox = self.bbox_di(g["zone"])

        def lettere(s: str) -> str:
            return "".join(c for c in s if c.isalnum()).lower()

        # ogni segno si riconosce dalle lettere che ha intorno: cosi', tra segni uguali, si trova quello giusto
        ka = [x + lettere("".join(self.pagina(p).ch[max(0, n - 40):n]))[-8:]
              + lettere("".join(self.pagina(p).ch[n + 1:n + 20]))[:4] for x, p, n in sa]
        kb = [x + lettere(self.md[k][max(0, pos - 40):pos])[-8:] + lettere(self.md[k][pos + 1:pos + 20])[:4]
              for x, k, pos in sb]
        sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
        diversi = []
        for t, i1, i2, j1, j2 in sm.get_opcodes():
            if t == "equal" or a[i1:i2] == b[j1:j2]:
                continue
            if i2 - i1 + j2 - j1 < 2 or not getattr(self, "allineamento", None):
                diversi.append((i1, i2, j1, j2))
                continue
            # un tratto di piu' segni: le lettere intorno non li hanno riconosciuti - una formula in linea le cambia -
            # e il punto starebbe al primo segno del tratto, che puo' essere lontano dalla differenza: il ritaglio di
            # una frase e il testo del .md di un'altra. I segni si riconoscono allora dalla lettera allineata che segue
            stretti = tratti_per_ancora([x[0] for x in sa[i1:i2]], [self.ancora_pdf(p, n) for _, p, n in sa[i1:i2]],
                                        [x[0] for x in sb[j1:j2]], [self.ancora_md(k, pos) for _, k, pos in sb[j1:j2]])
            diversi += [(i1 + x1, i1 + x2, j1 + y1, j1 + y2) for x1, x2, y1, y2 in stretti]
        if self.solo_riga:
            print("tratti diversi:", [(a[i1:i2], b[j1:j2]) for i1, i2, j1, j2 in diversi])
        for i1, i2, j1, j2 in diversi:
            if a[i1:i2] == b[j1:j2]:
                continue
            # un trattino a capo che il documento non permette di decidere (ʔ) va bene in tutti e due i modi
            dubbi = a[i1:i2].count("ʔ")
            resto = b[j1:j2]
            for _ in range(dubbi):
                if resto.replace("‐", "", 1) != resto and resto != a[i1:i2].replace("ʔ", ""):
                    resto = resto.replace("‐", "", 1)
            if dubbi and a[i1:i2].replace("ʔ", "") == resto:
                self.stat["trattini a capo non decidibili (accettati come sono)"] += dubbi
                continue
            # dove sta la differenza: dal lato che ha il segno; l'altro lato si trova con le lettere vicine
            pa = sa[i1][1:] if i2 > i1 else None
            pb = sb[j1][1:] if j2 > j1 else None
            if pb is None and pa is not None:
                pb = self.da_pdf_a_md(*pa)
            if pa is None and pb is not None:
                pa = self.da_md_a_pdf(*pb)
            if pa is None:
                pa = (g["zone"][0][0], None)
            if pb is None:
                pb = (g["md"][0], 0)
            (p, n), (k, pos) = pa, pb
            prop = None
            if n is not None:
                prop = self.proposta(p, n, n + (1 if i2 > i1 else 0), k, pos, pos + (1 if j2 > j1 else 0))
            if prop and not stesse_lettere(prop["prima"], prop["dopo"]):
                # un punto di segni cambia solo i segni: una proposta che cambia le lettere ha preso il pezzo del PDF
                # in un altro posto - un paragrafo che continua sulla pagina dopo, un segno uguale piu' in la' - e
                # approvata rovinerebbe il .md. Il punto resta, senza proposta
                self.stat["proposte di segni scartate: cambiavano le lettere"] += 1
                prop = None
            self.stat["segni chiave diversi nel testo"] += 1
            self.punto("segno", p, bbox, k, self.pagina(p).contesto(n, 40, 40) if n is not None else "",
                       self.md[k][max(0, pos - 40): pos + 40].replace("\n", " "),
                       f"segni solo nel PDF: '{a[i1:i2]}'  solo nel .md: '{b[j1:j2]}'"
                       f"{Verifica.marca_dei_sospesi(self, prop)}",
                       c=self.c_vicino(p, n) if n is not None else None, fuoco=n, proposta=prop)

    def regioni_delle_formule(self, g: dict, ops: list, b_pos: list) -> list:
        """Per ogni formula in linea del .md: la regione che occupa nel PDF e nel .md, contata in caratteri forti con i
        due bordi, dai tratti dell'allineamento che la toccano; e i segni di punteggiatura di tutta la formula, con le
        posizioni del .md a cui punteggiatura_md da' i suoi segni al bordo."""
        out = []
        for k in g["md"]:
            corpo, sp = spoglia(self.md[k], self.elementi[k]["tipo"])
            for m in DOLLARO.finditer(corpo):
                f0 = bisect.bisect_left(b_pos, (k, sp + m.start()))
                f1 = bisect.bisect_left(b_pos, (k, sp + m.end()))
                if f1 <= f0:
                    continue
                toccano = [o for o in ops if (o[0] != "equal" and o[3] <= f1 and f0 <= o[4])
                           or (o[0] == "equal" and o[3] < f1 and f0 < o[4])]
                if not toccano:
                    continue
                ii, jj = [], [f0, f1]
                for t, i1, i2, j1, j2 in toccano:
                    if t == "equal":
                        a, b = max(j1, f0), min(j2, f1)
                        ii += [i1 + (a - j1), i1 + (b - j1)]
                    else:
                        ii += [i1, i2]
                        jj += [j1, j2]
                vis = latex_visibile(re.sub(r"\\cdots(?![A-Za-z])", " ", m.group(1)))
                out.append(((min(ii), max(ii)), (min(jj), max(jj)),
                            {"segni": collections.Counter(di_punteggiatura(vis)),
                             "bordi": {(k, sp + m.start()), (k, sp + m.end() - 1)}}))
        return out

    def punteggiatura_testo(self, g: dict, assegnati, dove: list, coperte: list, ops: list):
        """La punteggiatura del testo, PUNTEGGIATURA: stessi segni, nello stesso ordine. Ogni segno sta in un
        intervallo fra due caratteri forti, e l'allineamento delle lettere (ops, di confronta_seq) porta gli intervalli
        del PDF in quelli del .md; dove le lettere differiscono, gli intervalli del tratto si fondono in uno. Un
        intervallo con segni diversi apre un punto «punteggiatura», con la proposta dove il testo intorno non porta
        formule ne' markup e le lettere del tratto sono le stesse, e subito dopo una formula in linea con la
        correzione della regola generale (segno_dopo_formula)."""
        if any(z in getattr(self, "sostituzioni", {}) for z in g["zone"]):
            # una parte del gruppo non ha testo nel PDF: il confronto non si puo' fare, e i conteggi lo dicono
            self.stat["gruppi senza il confronto della punteggiatura (una zona senza testo nel PDF)"] += 1
            return
        in_formula: set = set()
        for a0, a1, _, _ in coperte:
            if a1 > a0 and a1 - 1 < len(dove):
                (p0, n0), (p1, n1) = dove[a0], dove[a1 - 1]
                if p0 == p1:
                    in_formula.update((p0, n) for n in range(n0, n1 + 1))
        _, b_pos, _ = self.allineamento
        sa, sa_f, ia = [], [], 0
        for p, i, s in g["zone"]:
            pg = self.pagina(p)
            for n in assegnati[p][0].get((i, s), []):
                forti = len(pg.forti([n]))  # lo stesso conto di testo_a: dove[ia] e' il carattere forte dopo
                if not (pg.ch[n] in ".," and forti):
                    # i segni dentro una formula allineata non si confrontano nell'ordine, ma contano nella sua regione
                    (sa_f if (p, n) in in_formula else sa).extend((x, ia, p, n) for x in di_punteggiatura(pg.ch[n]))
                ia += forti
        sb = [(x, bisect.bisect_left(b_pos, (k, pos)), k, pos)
              for k in g["md"] for x, pos in punteggiatura_md(self.md[k], self.elementi[k]["tipo"])]
        # una formula in linea: lo strato di testo del PDF ne scrive i caratteri nell'ordine in cui la pagina li disegna,
        # e una parentesi della formula sta prima della sua prima lettera o fra le altre, mentre il .md ne conta i soli
        # segni al bordo, come fuori. Nella regione che la formula occupa, nel .md e nel PDF con i due bordi, il PDF deve
        # portare i segni di tutta la formula e quelli della prosa che il .md vi porta, senza l'ordine. Se li porta, si
        # tolgono dal confronto i soli segni della formula - nel PDF i suoi, cominciando da quelli dentro la formula
        # allineata e poi dall'interno della regione verso i bordi; nel .md i segni al bordo -, e i segni della prosa
        # fuori dalla formula allineata restano, e si confrontano nell'ordine: uno scambio («.)» per «).») accanto alla
        # formula si vede; un segno che lo strato mette dentro la formula allineata resta fuori, come sempre. Se non li porta,
        # la regione si confronta nell'ordine, come il resto, e cosi' un segno perso dopo la formula si vede
        for (i0, i1), (j0, j1), tutti in self.regioni_delle_formule(g, ops, b_pos):
            ra = [x for x in sa + sa_f if i0 <= x[1] <= i1]
            rb = [x for x in sb if j0 <= x[1] <= j1]
            bordo = [x for x in rb if (x[2], x[3]) in tutti["bordi"]]
            prosa = collections.Counter(x[0] for x in rb if x not in bordo)
            if collections.Counter(x[0] for x in ra) != prosa + tutti["segni"]:
                continue
            resto = collections.Counter(tutti["segni"])
            togli = []
            for x in sorted(ra, key=lambda x: (x not in sa_f, not (i0 < x[1] < i1))):
                if resto[x[0]] > 0:
                    resto[x[0]] -= 1
                    togli.append(x)
            sa = [x for x in sa if x not in togli]
            sa_f = [x for x in sa_f if x not in togli]  # un segno tolto non conta di nuovo in un'altra regione
            sb = [x for x in sb if x not in bordo]
            self.stat["regioni di formule con i segni della formula in un altro ordine"] += 1
        a, b = "".join(x[0] for x in sa), "".join(x[0] for x in sb)
        if self.solo_riga:
            print("punteggiatura A:", [(x, self.pagina(p).contesto(n, 12, 12)) for x, _, p, n in sa])
            print("punteggiatura B:", [(x, self.md[k][max(0, pos - 12):pos + 12]) for x, _, k, pos in sb])
        self.stat["segni di punteggiatura confrontati nel testo"] += len(a)
        # con gli stessi segni nello stesso ordine non si apre nessun punto «punteggiatura»; gli intervalli servono lo
        # stesso alla regola dello spazio prima del segno dopo una formula, che guarda i segni uguali a coppie
        diversi_nel_gruppo = a != b

        def intervallo(x: int, lato: int):
            """(chiave dell'intervallo, posizione nel PDF, posizione nel .md) dell'intervallo x di un lato (0 il PDF,
            1 il .md), le posizioni contate in caratteri forti."""
            for q, (t, i1, i2, j1, j2) in enumerate(ops):
                lo, hi = (i1, i2) if lato == 0 else (j1, j2)
                if t != "equal" and lo <= x <= hi:
                    return (j1, q), (x, j1) if lato == 0 else (i1, x)
            for t, i1, i2, j1, j2 in ops:
                lo, hi = (i1, i2) if lato == 0 else (j1, j2)
                if lo <= x <= hi:
                    y = j1 + (x - i1) if lato == 0 else i1 + (x - j1)
                    return (y if lato == 0 else x, -1), (x, y) if lato == 0 else (y, x)
            return (x, -1), (x, x)

        def lettere_diverse(q: int) -> bool:
            """Il tratto q dell'allineamento ha lettere diverse: e' un tratto diverso fuori da una formula in linea, la
            stessa condizione con cui confronta_seq ne fa una differenza. Dentro una formula le lettere del PDF stanno
            nell'ordine in cui la pagina la disegna, e il tratto e' diverso anche quando le lettere sono le stesse."""
            _, i1, i2, j1, j2 = ops[q]
            return not any(a0 <= i1 and i2 <= a1 and fs <= j1 and j2 <= fe for a0, a1, fs, fe in coperte)

        per_int: dict = {}
        for x in sa:
            c, pos2 = intervallo(x[1], 0)
            A, B, _ = per_int.get(c, ([], [], None))
            per_int[c] = (A + [x], B, pos2)
        for x in sb:
            c, pos2 = intervallo(x[1], 1)
            A, B, vecchio = per_int.get(c, ([], [], None))
            per_int[c] = (A, B + [x], vecchio or pos2)
        _, bbox = self.bbox_di(g["zone"])
        for c in sorted(per_int):
            A, B, (pia, pib) = per_int[c]
            sA, sB = "".join(x[0] for x in A), "".join(x[0] for x in B)
            if sA == sB:
                # gli stessi segni nello stesso intervallo vanno a coppie, nell'ordine; dove le lettere del tratto
                # differiscono la coppia non e' sicura
                if not (c[1] >= 0 and lettere_diverse(c[1])):
                    self.spazio_dopo_formula(A, B, bbox)
                continue
            if not diversi_nel_gruppo:
                continue
            # in un tratto dove le lettere differiscono il punto delle lettere, se la verifica lo apre, ha gia' una
            # proposta che porta anche i segni del tratto: una seconda proposta sullo stesso tratto chiederebbe due volte
            # la stessa correzione. Il punto della punteggiatura si apre lo stesso, senza proposta: il punto delle
            # lettere puo' mancare - una parola in maiuscoletto, una legatura gia' confermata non lo aprono -, e il
            # segno perso resterebbe senza nessuno che lo veda
            senza_proposta = c[1] >= 0 and lettere_diverse(c[1])
            # i segni diversi dell'intervallo fanno un punto solo, con una proposta sola: un punto per ogni segno
            # chiederebbe la stessa correzione su due finestre diverse
            diversi = [o for o in difflib.SequenceMatcher(None, sA, sB, autojunk=False).get_opcodes() if o[0] != "equal"]
            if diversi:
                da = [x for _, x1, x2, _, _ in diversi for x in A[x1:x2]]
                db = [x for _, _, _, y1, y2 in diversi for x in B[y1:y2]]
                segni_pdf, segni_md = "".join(x[0] for x in da), "".join(x[0] for x in db)
                # dove sta la differenza: dal segno che c'e'; dove un lato non ha il segno, al carattere forte
                # che segue l'intervallo
                if da:
                    p, n = da[0][2], da[0][3]
                elif dove:
                    p, n = dove[min(pia, len(dove) - 1)]
                else:
                    p, n = g["zone"][0][0], None
                if db:
                    k, pos = db[0][2], db[0][3]
                elif b_pos:
                    k, pos = b_pos[pib] if pib < len(b_pos) else (g["md"][-1], len(self.md[g["md"][-1]]))
                    if (0 < pib and b_pos[pib - 1][0] != k and da
                            and all(x[0] not in "([" for x in da)):
                        # fra due blocchi del .md un segno che chiude - un punto, una virgola, una parentesi chiusa -
                        # manca in fondo al blocco prima, non in testa a quello dopo
                        k = b_pos[pib - 1][0]
                        pos = len(self.md[k])
                else:
                    k, pos = g["md"][0], 0
                prop = None
                if senza_proposta:
                    self.stat["punteggiatura senza proposta dove le lettere differiscono"] += 1
                elif n is not None:
                    # la finestra va dal primo segno diverso all'ultimo, dove stanno nella stessa pagina e nello stesso
                    # blocco
                    n1 = (da[-1][3] + 1 if da[-1][2] == p else n + 1) if da else n
                    m1 = (db[-1][3] + 1 if db[-1][2] == k else pos + 1) if db else pos
                    prop = self.proposta(p, n, n1, k, pos, m1)
                if prop and not stesse_lettere(prop["prima"], prop["dopo"]):
                    # un punto di punteggiatura cambia solo i segni: una proposta che cambia le lettere ha preso il
                    # pezzo del PDF in un altro posto, e approvata rovinerebbe il .md. Il punto resta, senza proposta
                    self.stat["proposte di punteggiatura scartate: cambiavano le lettere"] += 1
                    prop = None
                if prop and any(prop["dopo"].count(x) - prop["prima"].count(x)
                                != (segni_pdf.count(x) - segni_md.count(x) if x in "[]" else 0) for x in "[]*`_\\<>"):
                    # il pezzo del .md porta un segno del Markdown - la quadra di un collegamento, l'asterisco di un
                    # corsivo, la barra che protegge un segno -, che il testo del PDF non ha: la proposta lo
                    # toglierebbe, e approvata lascerebbe nel .md un collegamento rotto o un corsivo aperto. La
                    # correzione la scrive la persona. Una quadra che anche il PDF porta, come quelle di una citazione
                    # «[3]», sta nel prima e nel dopo, e la proposta resta; e cosi' la quadra che e' il segno del punto
                    self.stat["proposte di punteggiatura scartate: il .md porta un segno del Markdown"] += 1
                    prop = None
                self.stat["punteggiatura diversa nel testo"] += 1
                nel_pdf = self.pagina(p).contesto(n, MEZZA_FINESTRA, MEZZA_FINESTRA) if n is not None else ""
                nel_md = self.md[k][max(0, pos - MEZZA_FINESTRA): pos + MEZZA_FINESTRA].replace("\n", " ")
                if prop is None and not senza_proposta and n is not None:
                    # il punto e' senza proposta: accanto a una formula non si scrive, perche' il testo del PDF non sa
                    # scrivere il LaTeX, e una proposta scartata qui sopra non c'e' piu'. Il segno solo che manca subito
                    # dopo una formula lo rimette la regola generale, che del PDF prende il segno e nient'altro, e le
                    # sue conferme dicono se il posto e' quello
                    prop = self.segno_dopo_formula(segni_pdf, segni_md, p, n, k, pos, nel_pdf, nel_md)
                self.punto("punteggiatura", p, bbox, k, nel_pdf, nel_md,
                           f"punteggiatura solo nel PDF: '{segni_pdf}'  solo nel .md: '{segni_md}'"
                           f"{Verifica.marca_dei_sospesi(self, prop)}",
                           c=self.c_vicino(p, n) if n is not None else None, fuoco=n, proposta=prop)

    ORIGINE_REGOLA = "regola"
    CHI_REGOLA_SEGNO = "regola generale: segno dopo una formula"   # finisce nei file di chi usa: nessun nome di persona
    SPAZIO_DOPO_FORMULA = "spazio prima del segno"
    CHI_REGOLA_SPAZIO = "regola generale: spazio prima del segno dopo una formula"   # come sopra: nessun nome di persona

    def spazio_dopo_formula(self, A: list, B: list, bbox):
        """La regola generale dello spazio prima del segno dopo una formula in linea. A e B sono i segni di un
        intervallo, del PDF e del .md, uguali e nello stesso ordine: vanno a coppie. Una virgola o un punto che nel .md
        segue il «$» che chiude una formula dopo uno o piu' spazi («$x$ , as»), e che nel PDF segue il carattere prima
        senza spazio («x, as»), perde gli spazi. La prova e' doppia, ed e' nel PDF: lo strato di testo non porta uno
        spazio, ne' un a capo, fra il segno e il carattere che lo precede; e il disegno della pagina dice che quel
        carattere sta sulla stessa riga, comincia prima del segno e ne dista meno di SPAZIO_MASSIMO volte la grandezza
        del segno. Dove il PDF porta lo spazio questa regola non apre un punto, e dove lo strato non lo porta e il
        disegno non conferma nemmeno: i conteggi dicono quale prova manca, e lo spazio lo toglie la regola fissa
        (spazi_prima_del_segno), che non chiede la prova del PDF. Il prima va dall'inizio della formula
        alla parola che segue il segno, o al segno in fondo al blocco, e la proposta porta il suo posto. La misura
        dell'errore della regola vale per questa forma: chi la cambia rifa' la misura."""
        for xa, xb in zip(A, B):
            segno, (_, _, p, n), (_, _, k, pos) = xa[0], xa, xb
            s = self.md[k]
            if segno not in SEGNI_SPAZIO or n is None or pos >= len(s) or s[pos] != segno:
                continue
            q = pos
            while q > 0 and s[q - 1] in " \t":
                q -= 1
            if q == pos or s[q - 1:q] != "$":
                continue
            corpo, sp = spoglia(s, self.elementi[k]["tipo"])
            inizio = next((sp + m.start() for m in DOLLARO.finditer(corpo) if sp + m.end() == q), None)
            if inizio is None:
                self.stat["spazio prima del segno dopo una formula: senza conferma (il «$» non chiude una formula in linea)"] += 1
                continue
            pg = self.pagina(p)
            if n == 0 or pg.originale[n - 1].isspace() or pg.originale[n - 1] == "\x02":
                # anche il PDF porta lo spazio (o il segno apre la riga): il .md e' giusto
                self.stat["spazio prima del segno dopo una formula: c'e' anche nel PDF"] += 1
                continue
            m = n - 1
            if (getattr(pg, "ruotata", False) or pg.x0[m] >= pg.x0[n]
                    or abs(pg.cy[m] - pg.cy[n]) > max(pg.alt[m], pg.alt[n])
                    or (pg.x0[n] - pg.x1[m]) * pg.w > SPAZIO_MASSIMO * pg.taglia[n]):
                self.stat["spazio prima del segno dopo una formula: senza conferma (il disegno della pagina)"] += 1
                continue
            fine = pos + 1
            parola = re.match(r"[ \t]+[^\W\d_]+", s[fine:])
            if parola:
                fine += parola.end()
            if "\n" in s[inizio:fine]:
                self.stat["spazio prima del segno dopo una formula: senza conferma (il tratto va a capo)"] += 1
                continue
            self.stat["spazio prima del segno dopo una formula, con la correzione della regola generale"] += 1
            prop = {"prima": s[inizio:fine], "dopo": s[inizio:q] + s[pos:fine], "origine": Verifica.ORIGINE_REGOLA,
                    "righe_simboli": [], "posto": [inizio, fine]}
            self.punto(self.SPAZIO_DOPO_FORMULA, p, bbox, k, pg.contesto(n, MEZZA_FINESTRA, MEZZA_FINESTRA),
                       s[max(0, pos - MEZZA_FINESTRA): pos + MEZZA_FINESTRA].replace("\n", " "),
                       f"spazio prima di '{segno}' dopo una formula: nel PDF il segno segue senza spazio",
                       c=self.c_vicino(p, n), fuoco=n, proposta=prop)

    SPAZIO_PRIMA_DEL_SEGNO = "spazio prima della virgola o del punto"
    CHI_REGOLA_SPAZIO_SEGNO = "regola fissa: spazio prima di una virgola o di un punto"   # nessun nome di persona

    def spazi_prima_del_segno(self, g: dict):
        """La regola fissa dello spazio prima di una virgola o di un punto, sui blocchi del gruppo g: la virgola e il
        punto si attaccano al carattere che li precede, anche dove il PDF porta lo spazio. I posti li riconosce
        pdf2md.spazi_prima_del_segno, sul .md e senza il PDF: la regola non guarda se il PDF porta lo spazio, e non apre
        mai un punto della punteggiatura, che confronta i segni senza gli spazi intorno. Per ogni posto nasce un punto
        con la correzione, che toglie gli spazi; il registro lo chiude con il nome della regola, e gli spazi escono dal
        .md per la via delle correzioni confermate. Il prima va dal tratto che precede gli spazi - la parola, o la
        formula, il codice o il collegamento che vi finisce - alla parola che segue il segno, e la proposta porta il suo
        posto. Un blocco di formula o di codice non si guarda. Un posto il cui prima tocca il tratto della proposta di un
        altro punto dello stesso blocco - la regola generale dello spazio prima del segno dopo una formula, che lo
        toglie dove il PDF lo conferma, o una correzione della lettura per la persona - resta a quella proposta: due
        correzioni sugli stessi caratteri si toglierebbero il prima l'una con l'altra, e il registro direbbe due volte
        la stessa cosa; lo spazio che resta dopo la correzione di quel punto lo prende la regola al giro dopo. Il
        carattere del PDF del punto e' quello della lettera allineata piu' vicina prima del posto, se c'e' ed e' in
        una pagina del blocco; se no il punto prende la prima pagina del blocco, senza il testo del PDF."""
        al = getattr(self, "allineamento", None)
        dove, b_pos, a2b = al if al else ([], [], {})
        b2a = None
        for k in g["md"]:
            if self.elementi[k]["tipo"] in ("formula", "codice"):
                continue
            s = self.md[k]
            posti = pdf2md.spazi_prima_del_segno(s)
            if not posti:
                continue
            occupati = [p["posto_md"] for p in self.punti
                        if p.get("blocco_md") == k and p.get("proposta") and p.get("posto_md")]
            pagine = [f["p"] for f in self.elementi[k]["fonti"]]
            for u, a, z in posti:
                fine = z + 1
                parola = re.match(r"[ \t]+[^\W\d_]+", s[fine:])
                if parola:
                    fine += parola.end()
                if any(u < y and fine > x for x, y in occupati):
                    self.stat["spazio prima della virgola o del punto: resta alla proposta di un altro punto sullo "
                              "stesso tratto"] += 1
                    continue
                # la lettera allineata piu' vicina prima del posto: l'allineamento e' quello del gruppo di testo appena
                # confrontato, e uno di un altro gruppo non porta lettere di questo blocco
                if b2a is None:
                    b2a = {j: i for i, j in a2b.items()}
                n = None
                j = bisect.bisect_left(b_pos, (k, a)) - 1
                while j >= 0 and b_pos[j][0] == k:
                    if j in b2a and b2a[j] not in getattr(self, "lette_da_mineru", set()):
                        p, n = dove[b2a[j]]
                        break
                    j -= 1
                if n is None or p not in pagine:
                    p, n = (pagine[0] if pagine else g["zone"][0][0]), None
                _, bbox = self.bbox_di([x for x in g["zone"] if x[0] == p] or g["zone"])
                self.stat["spazio prima della virgola o del punto, con la correzione della regola fissa"] += 1
                prop = {"prima": s[u:fine], "dopo": s[u:a] + s[z:fine], "origine": Verifica.ORIGINE_REGOLA,
                        "righe_simboli": [], "posto": [u, fine]}
                self.punto(self.SPAZIO_PRIMA_DEL_SEGNO, p, bbox, k,
                           self.pagina(p).contesto(n, MEZZA_FINESTRA, MEZZA_FINESTRA) if n is not None else "",
                           s[max(0, z - MEZZA_FINESTRA): z + MEZZA_FINESTRA].replace("\n", " "),
                           f"spazio prima di '{s[z]}': la virgola e il punto si attaccano al carattere che li precede "
                           "(regola fissa)", c=self.c_vicino(p, n) if n is not None else None, fuoco=n, proposta=prop)

    def segno_dopo_formula(self, segni_pdf: str, segni_md: str, p: int, n: int, k: int, pos: int,
                           nel_pdf: str, nel_md: str) -> dict | None:
        """La correzione della regola generale del segno dopo una formula, per il punto «punteggiatura» che nasce dal
        segno n della pagina p e dal posto pos del blocco k: il segno entra subito dopo il «$» che chiude la formula.
        La regola vale dove le due finestre del punto hanno la sua forma (forma_segno_dopo_formula) e la pagina e il
        blocco la confermano: il segno che la forma ha preso nella finestra del PDF e' quello della differenza; il
        «$» chiude una formula in linea del blocco; fra quel «$» e il posto della differenza ci sono solo spazi; il
        tratto sta su una riga. Dove la forma c'e' e una conferma manca il punto resta senza proposta, e i conteggi
        dicono quale conferma. Il prima va dall'inizio della formula alla parola che segue, o alla fine della formula
        in fondo al blocco, e la proposta porta il suo posto, con cui la correzione trova l'occorrenza giusta di un
        prima che nella pagina si ripete."""
        forma = forma_segno_dopo_formula(segni_pdf, segni_md, nel_pdf, nel_md)
        if forma is None:
            return None
        i, j = forma
        s = self.md[k]
        q = max(0, pos - MEZZA_FINESTRA) + j  # il «$» nel blocco
        corpo, sp = spoglia(s, self.elementi[k]["tipo"])
        inizio = next((sp + m.start() for m in DOLLARO.finditer(corpo) if sp + m.end() == q + 1), None)
        fine = max(pos, q + 1)
        while fine < len(s) and not s[fine].isspace():
            fine += 1
        if not s[q + 1:fine].strip():
            fine = q + 1  # in fondo al blocco: gli spazi in coda non entrano nel prima
        if i != len(self.pagina(p).contesto(n, MEZZA_FINESTRA, 0)):
            manca = "il segno della finestra non e' quello della differenza"
        elif inizio is None:
            manca = "il «$» non chiude una formula in linea"
        elif pos < q + 1 or s[q + 1:pos].strip():
            manca = "il posto della differenza non e' subito dopo la formula"
        elif "\n" in s[inizio:fine]:
            manca = "il tratto va a capo"
        else:
            self.stat["punteggiatura: il segno dopo una formula, con la correzione della regola generale"] += 1
            return {"prima": s[inizio:fine], "dopo": s[inizio:q + 1] + segni_pdf + s[q + 1:fine],
                    "origine": Verifica.ORIGINE_REGOLA, "righe_simboli": [], "posto": [inizio, fine]}
        self.stat[f"punteggiatura: la forma del segno dopo una formula senza conferma ({manca})"] += 1
        return None

    def indici_dell_allineamento(self) -> tuple[dict, set]:
        """Dell'allineamento delle lettere: il posto nel .md della lettera a cui corrisponde ogni lettera allineata
        del PDF, e i posti del .md che hanno una lettera allineata. Le lettere di una formula in linea hanno tutte il
        posto dove la formula comincia. Si costruiscono una volta per allineamento."""
        dove, b_pos, a2b = self.allineamento
        tenuti = self.__dict__.get("_indici_allineamento")
        if tenuti is None or tenuti[0] is not a2b:
            tenuti = (a2b, {dove[i]: b_pos[j] for i, j in a2b.items()}, {b_pos[j] for j in a2b.values()})
            self._indici_allineamento = tenuti
        return tenuti[1:]

    def ancora_pdf(self, p: int, n: int) -> tuple[int, int] | None:
        """Il posto nel .md della prima lettera allineata dal carattere n della pagina p in poi; None se entro qualche
        parola non ce n'e'."""
        del_pdf, _ = self.indici_dell_allineamento()
        for m in range(n, n + 60):
            if (p, m) in del_pdf:
                return del_pdf[(p, m)]
        return None

    def ancora_md(self, k: int, pos: int) -> tuple[int, int] | None:
        """Il posto della prima lettera allineata dalla posizione pos del blocco k in poi: per un segno di una formula
        in linea e' il posto della formula, lo stesso che ancora_pdf da' ai segni che nel PDF stanno fra le sue
        lettere."""
        _, allineati = self.indici_dell_allineamento()
        for q in range(pos, pos + 60):
            if (k, q) in allineati:
                return (k, q)
        return None

    def da_pdf_a_md(self, p: int, n: int) -> tuple[int, int] | None:
        """La posizione nel .md che corrisponde al carattere n della pagina p (secondo le lettere vicine)."""
        dove, b_pos, a2b = self.allineamento
        indice = {x: i for i, x in enumerate(dove)}
        for m in range(n, n + 60):
            if (p, m) in indice and indice[(p, m)] in a2b:
                return b_pos[a2b[indice[(p, m)]]]
        return None

    def da_md_a_pdf(self, k: int, pos: int) -> tuple[int, int] | None:
        dove, b_pos, a2b = self.allineamento
        b2a = {j: i for i, j in a2b.items()}
        indice = {x: i for i, x in enumerate(b_pos)}
        for q in range(pos, pos + 60):
            if (k, q) in indice and indice[(k, q)] in b2a:
                return dove[b2a[indice[(k, q)]]]
        return None

    # ---- proposte di correzione

    def testo_virtuale(self, p: int, originale: bool = False) -> tuple[str, list[int]]:
        """Il testo di una pagina come lo si leggerebbe: righe unite da uno spazio, parole spezzate
        a capo ricomposte (con il dizionario del documento). Con la posizione di ogni carattere. Il trattino a fine
        riga e' quello che il PDF marca con «\\x02» e quello che resta scritto dopo una legatura
        (trattino_dopo_legatura): tutti e due si decidono con il dizionario, nello stesso modo nei due testi."""
        chiave = (p, originale)
        cache = self.__dict__.setdefault("_virtuale", {})
        if chiave in cache:
            return cache[chiave]
        pg = self.pagina(p)
        sorgente = pg.originale if originale else pg.ch
        out: list[str] = []
        mappa = [0] * (len(sorgente) + 1)
        n = 0
        while n < len(sorgente):
            mappa[n] = len(out)
            c = sorgente[n]
            if pg.originale[n] == "\x02" or trattino_dopo_legatura(pg, n):
                t = self.trattino_a_capo(pg, n) if pg.originale[n] == "\x02" else \
                    self.trattino_a_capo(pg, n, tradotto=True)
                out.append("-" if t == "‐" else "")
                m = n + 1
                while m < len(sorgente) and pg.originale[m] in "\r\n ":
                    mappa[m] = len(out)
                    m += 1
                n = m
                continue
            if c in "\r\n" or c.isspace():
                if out and out[-1] != " ":
                    out.append(" ")
            else:
                out.append(c if c.isprintable() else "□")
            n += 1
        mappa[len(sorgente)] = len(out)
        testo = "".join(out)
        # le posizioni contano i pezzi, non i caratteri (un pezzo puo' essere vuoto o lungo piu' di uno)
        lunghezze = [len(x) for x in out]
        cumul = [0]
        for x in lunghezze:
            cumul.append(cumul[-1] + x)
        mappa = [cumul[m] for m in mappa]
        cache[chiave] = (testo, mappa)
        return testo, mappa

    @staticmethod
    def finestra(s: str, i0: int, i1: int, ancore: int = 1) -> tuple[int, int]:
        """Allarga [i0, i1) alle parole intere, piu' `ancore` parole per lato."""
        while i0 > 0 and not s[i0 - 1].isspace():
            i0 -= 1
        while i1 < len(s) and not s[i1].isspace():
            i1 += 1
        for _ in range(ancore):
            while i0 > 0 and s[i0 - 1].isspace():
                i0 -= 1
            while i0 > 0 and not s[i0 - 1].isspace():
                i0 -= 1
            while i1 < len(s) and s[i1].isspace():
                i1 += 1
            while i1 < len(s) and not s[i1].isspace():
                i1 += 1
        return i0, i1

    def proposta(self, p: int, n0: int, n1: int, k: int, m0: int, m1: int) -> dict | None:
        """Correzione proposta: la parte del .md [m0, m1) del blocco k, allargata a parole intere,
        diventa il testo del PDF [n0, n1) della pagina p, allargato allo stesso modo.
        Solo per il testo normale: dove ci sono formule o collegamenti la correzione la scrive la persona.
        La correzione viene dalla tabella dei simboli («simboli») se il .md coincide con il testo originale del PDF,
        quello prima della tabella, salvo le legature che una riga applicata della tabella traduce, al cui posto il .md
        puo' avere anche uno spazio o niente; altrimenti viene dalla lettura («lettura»).
        pdf2md applica una correzione solo dove il suo prima sta una volta sola nei blocchi della pagina: la finestra si
        allarga di una parola per lato finche' il prima vi e' unico. Un prima che non diventa unico (la riga finisce, o
        la finestra arriva a una formula o a un collegamento) resta la proposta della finestra piu' larga, della
        lettura: la tabella dei simboli non scrive da sola una correzione che non si puo' applicare."""
        della_pagina = [j for j, e in enumerate(getattr(self, "elementi", None) or [])
                        if j < len(self.md) and any(x.get("p") == p for x in e.get("fonti", []))]
        if k not in della_pagina:
            della_pagina.append(k)
        prop, ancore = None, 1
        self.simboli_sospesi = []
        while True:
            nuova = self.proposta_in_finestra(p, n0, n1, k, m0, m1, ancore)
            if nuova is None or (prop and nuova["prima"] == prop["prima"]):
                break
            prop = nuova
            if sum(self.md[j].count(prop["prima"]) for j in della_pagina) <= 1:
                self.simboli_sospesi = []
                return prop
            ancore += 1
        if prop:
            # la finestra piu' stretta non porta il carattere che la tabella non traduce: la sua proposta resta
            self.simboli_sospesi = []
            prop = dict(prop, origine="lettura", righe_simboli=[])
        elif self.simboli_sospesi and getattr(self, "stat", None) is not None:
            self.stat["punti senza proposta: nella finestra un carattere che la tabella dei simboli non traduce"] += 1
        return prop

    def marca_dei_sospesi(self, prop: dict | None) -> str:
        """Il pezzo della nota che dice, a un punto rimasto senza proposta, quale carattere della finestra la tabella
        dei simboli non traduce e perche'; "" se la proposta c'e' o se manca per un'altra ragione. La marca vale per
        l'ultima proposta chiesta, e si legge una volta sola: il punto dopo non la eredita."""
        sospesi, self.simboli_sospesi = getattr(self, "simboli_sospesi", []), []
        return "" if prop is not None else "".join(f"; {m}" for m in sospesi)

    def simboli_in_sospeso(self, p: int, na: int, nb: int) -> list[str]:
        """I caratteri della pagina p, fra na e nb, che la tabella dei simboli non traduce e il cui codice puo' non
        essere il carattere stampato: quelli che hanno una riga, salvo dove la persona ha risposto «no» (il carattere
        del PDF e' giusto), e i codici di un font di simboli senza riga. Per ognuno la marca della nota, con il font e
        lo stato della riga."""
        pg = self.pagina(p)
        righe = getattr(self, "righe_simboli", None) or {}
        qui = getattr(self, "suffisso", "")[1:] or "-"
        out: list[str] = []
        for n in range(na, min(nb, len(pg.ch))):
            c = pg.originale[n]
            if n in pg.tradotti or not c or c.isspace():
                continue
            r = righe.get((pg.font[n], c))
            if (conferma_simbolo(r) == "no") if r is not None else not codice_di_simboli(pg.font[n], c):
                continue
            marca = f"{MARCA_SIMBOLI}font {pg.font[n]}, U+{ord(c[0]):04X}, {perche_non_tradotto(r, qui)}"
            if marca not in out:
                out.append(marca)
        return out

    def proposta_in_finestra(self, p: int, n0: int, n1: int, k: int, m0: int, m1: int, ancore: int) -> dict | None:
        """La proposta di proposta() con `ancore` parole d'appoggio per lato nel .md."""
        s = self.md[k]
        a0, a1 = self.finestra(s, m0, m1, ancore)
        # una parola che il .md spezza dove il PDF va a capo («signi - cant», «signi- cant») sta tutta nella finestra:
        # la finestra nel PDF prende la parola intera, e il prima deve prenderla anche lui
        cambiata = True
        while cambiata:
            cambiata = False
            for m in re.finditer(r"[^\W\d_]+ ?- [^\W\d_]+", s):
                if m.start() < a1 and m.end() > a0 and (m.start() < a0 or m.end() > a1):
                    a0, a1 = self.finestra(s, min(a0, m.start()), max(a1, m.end()), ancore=0)
                    cambiata = True
        prima = s[a0:a1]
        if not prima.strip() or re.search(r"[$]|\]\(|\\\(", prima) or "\n" in prima:
            return None
        testo, mappa = self.testo_virtuale(p)
        # la finestra nel PDF si prende dalle lettere che PDF e .md hanno in comune ai bordi della finestra
        # del .md (le parole d'appoggio); se non ci sono, dalla posizione della differenza
        v0 = v1 = None
        if getattr(self, "allineamento", None):
            dove, b_pos, a2b = self.allineamento
            b2a = {j: i for i, j in a2b.items()}
            # le lettere di una zona senza testo nel PDF non hanno un posto nella pagina, e non danno la finestra
            lette = getattr(self, "lette_da_mineru", set())
            dentro = [b2a[j] for j, (kk, pos) in enumerate(b_pos) if kk == k and a0 <= pos < a1 and j in b2a]
            dentro = [dove[i] for i in dentro if dove[i][0] == p and i not in lette]
            if dentro:
                nmin, nmax = min(n for _, n in dentro), max(n for _, n in dentro)
                v0, v1 = self.finestra(testo, mappa[nmin], mappa[nmax + 1], ancore=0)
        if v0 is None:
            v0, v1 = self.finestra(testo, mappa[n0], mappa[n1], ancore)
        dopo = apici_e_pedici_come_nel_md(accenti_come_nel_md(senza_spazi_a_capo(prima, testo[v0:v1].strip()), prima),
                                          prima)
        finestra_md = prima
        prima = punteggiatura_ai_bordi(prima, dopo, testo[:v0], testo[v1:])
        # dove sta il prima nel blocco: punteggiatura_ai_bordi toglie soltanto dai bordi, e i segni tolti in testa non
        # sono lettere, quindi la prima occorrenza nella finestra e' la sua
        inizio = a0 + finestra_md.find(prima)
        if not prima.strip() or not dopo or dopo == prima or "□" in dopo:
            return None
        orig, mappa_o = self.testo_virtuale(p, originale=True)
        # la stessa finestra nel testo originale (prima della tabella dei simboli): stessi caratteri della pagina
        na = bisect.bisect_left(mappa, v0)
        nb = bisect.bisect_left(mappa, v1)
        w0, w1 = mappa_o[min(na, len(mappa_o) - 1)], mappa_o[min(nb, len(mappa_o) - 1)]
        pg = self.pagina(p)
        # un carattere della finestra che la tabella dei simboli non traduce - la sua riga non e' decisa, o manca e il
        # font e' di simboli - porta nel testo del PDF il suo codice («D» del Symbol), non il carattere stampato (Δ):
        # il dopo lo scriverebbe nel .md. La correzione la scrive la persona, e la nota del punto dice il perche'
        sospesi = Verifica.simboli_in_sospeso(self, p, na, nb)
        if sospesi:
            self.simboli_sospesi = sospesi
            return None
        # righe della tabella dei simboli usate in questa finestra
        righe = sorted({f"{pg.font[n]} U+{ord(pg.originale[n]):04X}"
                        for n in range(na, min(nb + 1, len(pg.ch))) if n in pg.tradotti})
        # le legature della finestra che la tabella dei simboli traduce con una riga applicata (un valore di due o piu'
        # lettere: «ft», «fi», «ffl»): dove il .md porta uno spazio o niente al loro posto, la correzione viene ancora
        # dalla sola tabella. Un segno che il .md non porta («Δ», «=») resta fuori
        # (con il valore che vale in questa sezione: dove la persona ha scritto il simbolo del capitolo, quello)
        qui = getattr(self, "suffisso", "")[1:] or "-"
        applicate = {k for k, r in getattr(self, "righe_simboli", {}).items()
                     if (v := valore_qui(r, qui)) is not None and len(v) >= 2 and v.isalpha()}
        posti = {mappa_o[n] - w0 for n in range(na, min(nb, len(pg.ch)))
                 if n in pg.tradotti and not pg.originale[n].isspace()
                 and (pg.font[n], pg.originale[n]) in applicate} if righe else set()
        # le parole spezzate a fine riga con il trattino, gia' decise dal dizionario: li' il .md puo' portare la parola
        # spezzata come la scrive la lettura che va a capo con il PDF. Un trattino che il documento non decide (ʔ) no
        a_capo = {}
        for n in range(na, min(nb, len(pg.ch))) if righe else ():
            if pg.originale[n] == "\x02":
                t = self.trattino_a_capo(pg, n)
            elif trattino_dopo_legatura(pg, n):
                t = self.trattino_a_capo(pg, n, tradotto=True)
            else:
                continue
            if t != "ʔ":
                a_capo[mappa_o[n] - w0] = "composta" if t == "‐" else "unita"
        da_simboli = bool(righe) and uguale_ai_simboli(orig[w0:w1], prima, posti, a_capo)
        return {"prima": prima, "dopo": dopo, "origine": "simboli" if da_simboli else "lettura",
                "righe_simboli": righe if da_simboli else [], "posto": [inizio, inizio + len(prima)]}

    def dizionario(self):
        """Parole del documento stesso (dal testo del PDF): servono a decidere i trattini a capo."""
        if hasattr(self, "parole"):
            return
        self.parole: set[str] = set()
        self.composte: set[str] = set()
        for p in self.mappa["pagine"]:
            t = "".join(self.pagina(p).originale)
            self.parole.update(w.lower() for w in re.findall(r"[^\W\d_]{2,}", t))
            self.composte.update(w.lower() for w in re.findall(r"[^\W\d_]+-[^\W\d_]+", t))

    def dizionario_tradotto(self):
        """Le parole del documento nel testo tradotto dalla tabella dei simboli e dalle legature sciolte: servono al
        trattino che resta scritto dopo una legatura, dove la parola ha lettere che il testo originale non porta."""
        if hasattr(self, "parole_tradotte"):
            return
        self.parole_tradotte: set[str] = set()
        self.composte_tradotte: set[str] = set()
        for p in self.mappa["pagine"]:
            t = "".join(self.pagina(p).ch)
            self.parole_tradotte.update(w.lower() for w in re.findall(r"[^\W\d_]{2,}", t))
            self.composte_tradotte.update(w.lower() for w in re.findall(r"[^\W\d_]+-[^\W\d_]+", t))

    def trattino_a_capo(self, pg: "Pagina", n: int, tradotto: bool = False) -> str | None:
        """Il PDF segna con \\x02 il trattino a fine riga. Che cosa vale?
        "‐" se la parola composta compare altrove con il trattino e la parola unita no;
        None (nessun trattino) se la parola unita compare altrove e quella composta no;
        "ʔ" se il documento non permette di deciderlo.
        Con `tradotto` le due meta' della parola e il dizionario vengono dal testo tradotto: e' il trattino che resta
        scritto dopo una legatura (trattino_dopo_legatura), dove la legatura e' una lettera solo nel testo tradotto."""
        if tradotto:
            self.dizionario_tradotto()
            testo, parole, composte = pg.ch, self.parole_tradotte, self.composte_tradotte
        else:
            self.dizionario()
            testo, parole, composte = pg.originale, self.parole, self.composte
        k = n - 1
        while k >= 0 and testo[k].isalpha():
            k -= 1
        sinistra = "".join(testo[k + 1:n])
        m = n + 1
        while m < len(pg.originale) and (pg.originale[m].isspace() or pg.originale[m] in "\r\n"):
            m += 1
        j = m
        while j < len(testo) and testo[j].isalpha():
            j += 1
        destra = "".join(testo[m:j])
        if not sinistra or not destra:
            return None
        unita, composta = (sinistra + destra).lower(), (sinistra + "-" + destra).lower()
        if composta in composte and unita not in parole:
            return "‐"
        if unita in parole and composta not in composte:
            return None
        return "ʔ"

    def gruppo_formula(self, g: dict, assegnati):
        a, dove = self.testo_a(g["zone"], assegnati)
        b = "".join(forti_formula(self.md[k], self.ignoti) for k in g["md"])
        self.stat["formule"] += len(g["md"])
        ca, cb = collections.Counter(a), collections.Counter(b)
        p, bbox = self.bbox_di(g["zone"])
        if not a:
            self.stat["formule senza testo nel PDF"] += len(g["md"])
            c = self.c_sopra(p, bbox)
            fc = "".join(x for x, _ in forti_di(re.sub(r"\s+", "", c)))
            if b and collections.Counter(b) == collections.Counter(fc):
                self.stat["formule senza testo nel PDF: B e C concordi"] += len(g["md"])
                return
            self.punto("formula senza testo nel PDF", p, bbox, g["md"][0], "(formula disegnata)",
                       self.md[g["md"][0]].replace("\n", " ")[:200],
                       "nel PDF la formula e' disegnata: B e C non coincidono" if self.pagine_c
                       else "una sola lettura: va guardata", c=c[:300])
            return
        # segni chiave (= + − ± × < > ...): stessi segni, quante volte compaiono
        sa = collections.Counter(x for pp, n in self.caratteri_zone(g["zone"], assegnati)
                                 for c in self.pagina(pp).ch[n] if (x := segno(c, True)))
        sb = collections.Counter(x for k in g["md"] for x, _ in segni_di(latex_visibile(
            senza_numero(self.md[k].strip().strip("$"))), True))
        for barra in "|∣":
            sa.pop(barra, None)
            sb.pop(barra, None)
        self.stat["segni chiave confrontati nelle formule"] += sum(sa.values())
        if sa != sb:
            self.stat["formule con segni diversi"] += len(g["md"])
            nel_md = " ".join(self.md[k].replace("\n", " ") for k in g["md"])[:300]
            nel_pdf = re.sub(r"\s+", " ", "".join(self.pagina(pp).ch[n] for pp, n in
                                                   self.caratteri_zone(g["zone"], assegnati)))[:300]
            self.punto("segno", p, bbox, g["md"][0], nel_pdf, nel_md,
                       f"segni solo nel PDF: '{''.join(sorted((sa - sb).elements()))}'  "
                       f"solo nel .md: '{''.join(sorted((sb - sa).elements()))}'")
        # apici e pedici: dalla grandezza e dalla linea di base dei caratteri del PDF
        la = []
        for pp in dict.fromkeys(z[0] for z in g["zone"]):
            idx = sorted(n for p2, n in self.caratteri_zone(g["zone"], assegnati) if p2 == pp)
            la += [(c, lv, (pp, n), (pp, m) if m is not None else None)
                   for c, lv, n, m in livelli_pdf(self.pagina(pp), idx)]
        lb = []
        for k in g["md"]:
            parte = livelli_latex(self.md[k].strip().strip("$"), display=True)
            off = len(lb)
            lb += [(c, lv, nj + off if nj is not None else None) for c, lv, nj in parte]
        if self.solo_riga:
            pgx = self.pagina(la[0][2][0]) if la else None
            print("A:", [(c, lv, round(pgx.taglia[n], 1), round(pgx.base[n], 1), round(pgx.x0[n] * pgx.w, 1))
                         for c, lv, (pp, n), _ in la])
            print("B:", lb)
        self.stat["formule: apici e pedici controllati"] += len(g["md"])
        for chiave, c, lva, lvb in confronta_livelli(la, lb):
            pp, n = chiave if chiave else (p, None)
            self.stat["formule con apici o pedici diversi"] += 1
            self.punto("apice/pedice", pp, bbox, g["md"][0], self.pagina(pp).contesto(n, 20, 20) if n is not None else "",
                       " ".join(self.md[k].replace("\n", " ") for k in g["md"])[:300],
                       f"'{c}': nel PDF è {NOMI_LIVELLO[lva]}, nel .md è {NOMI_LIVELLO[lvb]}")
        if ca == cb:
            self.stat["formule con gli stessi caratteri"] += len(g["md"])
            return
        solo_a = "".join(sorted((ca - cb).elements()))
        solo_b = "".join(sorted((cb - ca).elements()))
        nel_md = " ".join(self.md[k].replace("\n", " ") for k in g["md"])[:300]
        nel_pdf = re.sub(r"\s+", " ", "".join(
            (self.pagina(pp).ch[n] if self.pagina(pp).ch[n].isprintable() else "\u25a1") for pp, n in dove))[:300]
        self.indizio(dove, solo_a, solo_b, "", nel_md)
        prop = None
        if len(g["md"]) == 1:
            nuovo = proposta_sosia(self.md[g["md"][0]], solo_a, solo_b)
            if not nuovo and self.pagine_c:
                nuovo = proposta_sosia_al_suo_posto(self.md[g["md"][0]], solo_a, solo_b, self.c_sopra(p, bbox))
            if nuovo:
                prop = {"prima": self.md[g["md"][0]], "dopo": nuovo, "origine": "lettura"}
        self.punto("formula", p, bbox, g["md"][0], nel_pdf, nel_md,
                   f"solo nel PDF: '{solo_a}'  solo nel .md: '{solo_b}'", proposta=prop)

    def gruppo_tabella(self, g: dict, assegnati, foglie):
        a, dove = self.testo_a(g["zone"], assegnati)
        p, i, s = g["zone"][0]
        h = foglie[p][(i, s)]["blocco"].get("content", "")
        h = h if isinstance(h, str) else ""
        # la stessa scelta di pdf2md: se la lettura di MinerU aveva dei numeri sbagliati e la tabella e' fitta
        # di numeri, il .md contiene la tabella ricostruita dal testo del PDF. I valori allora sono quelli del
        # PDF per costruzione: resta da guardare che stiano sotto la colonna giusta, e lo dice un punto a se'
        rifatta = pdf2md.tabella_dal_pdf(self.pdf, p, foglie[p][(i, s)]["bbox"], h) if h else None
        titolo_tab, nel_titolo, n_intest, intest = "", set(), 0, set()
        if rifatta:
            h, titolo_tab, nel_titolo, n_intest, intest, righe_gruppi = rifatta
            # i titoli dei gruppi di colonne stanno in una riga sopra la tabella: i loro caratteri contano con la
            # tabella (senza «colonne 200–750», che non e' stampato)
            titolo_tab = " ".join([titolo_tab] + [re.sub(r": colonne [^:]*$", "", g) for g in righe_gruppi])
            self.stat["tabelle ricostruite dal testo del PDF"] += 1
            self.punto("tabella ricostruita", p, self.bbox_di(g["zone"])[1], g["md"][0], "",
                       self.md[g["md"][0]][:120].replace("\n", " "),
                       "tabella ricostruita dal testo del PDF (la lettura di MinerU aveva cifre o punti decimali "
                       "diversi): i valori sono quelli del PDF, le colonne vengono dalla posizione dei caratteri. "
                       "Da guardare sul ritaglio: ogni valore sta sotto la colonna giusta?")
        # il titolo che pdf2md ha tolto dalla tabella e scritto sopra di essa: i suoi caratteri contano con la tabella
        b = forti_html(pdf2md.pulisci(h), self.ignoti) + "".join(c for c, _ in forti_di(titolo_tab))
        if self.solo_riga:
            print("zone:", g["zone"], "\nA:", "".join(sorted(a)), "\nB:", "".join(sorted(b)), "\nHTML:", h[:3000])
        self.stat["tabelle"] += 1
        _, bbox = self.bbox_di(g["zone"])
        k = g["md"][0]
        # il .md puo' differire dalla tabella di MinerU solo per gli apici scritti ² da pdf2md
        # e per le correzioni confermate da una persona (applicate da pdf2md)
        attesa = pdf2md.tabella_md(h)
        for c in self.correzioni_applicate():
            if c["prima"] in attesa:
                attesa = attesa.replace(c["prima"], c["dopo"])
        if attesa.translate(SCRITTI_PIATTI) != self.md[k].translate(SCRITTI_PIATTI):
            self.punto("tabella", p, bbox, k, "", self.md[k][:120].replace("\n", " "),
                       "la tabella nel .md non e' quella che pdf2md produce dalla lettura di MinerU")
        ca, cb = collections.Counter(a), collections.Counter(b)
        if ca == cb:
            self.stat["tabelle con gli stessi caratteri"] += 1
        else:
            solo_a = "".join(sorted((ca - cb).elements()))
            solo_b = "".join(sorted((cb - ca).elements()))
            self.indizio(dove, solo_a, solo_b, "", "tabella")
        # apici gia' scritti ² o ⁻¹ da pdf2md nel .md finale ("m²", "K⁻¹"): nella lettura di MinerU sono
        # ancora piatti, e il controllo di apici e pedici delle celle non li deve contare come errori
        piatti = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
        self.apici_md = {m.group(1) + m.group(2).translate(piatti)
                         for m in re.finditer(r"([A-Za-z0-9)]{1,3})([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)", self.md[k])}
        # cella per cella: righe e colonne ricostruite dalla posizione dei caratteri del PDF
        self.md_tabella = self.md[k]
        # nelle tabelle ricostruite l'intestazione e' rifatta dalle righe in grassetto del PDF (titoli dei gruppi di
        # colonne in una riga, nomi delle colonne sotto): riga per riga si confronta il corpo; i caratteri
        # dell'intestazione restano nel conto di tutta la tabella, qui sopra
        h_celle = h
        if n_intest:
            h_celle = re.sub(r"^(<table>)((?:<tr>.*?</tr>){%d})" % n_intest, r"\1", h, count=1, flags=re.S)
        idx_celle = [n for n in assegnati[p][0].get((i, s), []) if n not in nel_titolo and n not in intest]
        problemi = self.celle_tabella(p, idx_celle, h_celle)
        self.stat["righe di tabella controllate"] += problemi.pop(0)[1]
        if rifatta:
            # nelle tabelle ricostruite l'intestazione unisce le righe stampate in grassetto, e il titolo di un gruppo
            # di colonne sta nella prima cella del gruppo: quella cella non si puo' confrontare colonna per colonna.
            # I suoi caratteri vengono dal PDF stesso, e il controllo dei caratteri della riga resta
            problemi = [x for x in problemi if not (x[0] == 0 and "in quella posizione" in x[3])]
        for riga_b, nel_pdf, nel_md, nota in problemi:
            self.stat["righe di tabella diverse"] += 1
            self.punto("tabella", p, bbox, k, nel_pdf, nel_md, f"riga {riga_b + 1} della tabella: {nota}")
        if ca != cb and not problemi:
            self.punto("tabella", p, bbox, k, f"{len(a)} caratteri nel PDF", f"{len(b)} caratteri nel .md",
                       f"solo nel PDF: '{solo_a[:80]}'  solo nel .md: '{solo_b[:80]}'")

    def celle_tabella(self, p: int, idx: list[int], h: str) -> list:
        """Confronta la tabella di B (HTML) con il PDF riga per riga e cella per cella.
        Le righe del PDF si ricavano dalla posizione verticale dei caratteri, le colonne dagli spazi
        vuoti tra i gruppi di caratteri. Restituisce [("controllate", n), (riga, pdf, md, nota), ...]."""
        pg = self.pagina(p)
        # una tabella stampata di traverso si confronta nel suo verso di lettura
        verso = verso_lettura(pg, idx) if len(idx) >= 20 else 0
        if verso:
            pg = VistaGirata(pg, verso)
            self.stat["tabelle stampate di traverso (confrontate nel verso di lettura)"] += 1
        # B: righe e celle, con i caratteri forti di ogni cella (una cella unita conta nella prima riga)
        # le formule dentro le celle si marcano con ⁣: li' conta quali caratteri ci sono, non l'ordine,
        # perche' apici e pedici sovrapposti (T con sur sotto e 4 sopra) non hanno un ordine da sinistra a destra
        hh = re.sub(r"<eq>(.*?)</eq>", lambda m: "⁣" + html_mod.escape(
            latex_visibile(html_mod.unescape(m.group(1)))) + "⁣", pdf2md.pulisci(h), flags=re.S)
        hh = re.sub(r"<su[bp]>", "⁣", re.sub(r"</su[bp]>", "⁣", hh))
        tp = pdf2md.TabellaHTML()
        tp.feed(hh)
        # le stesse celle scritte in LaTeX (<sup>x</sup> -> ^{x}): servono a sapere che cosa sta ad apice
        # o a pedice nel .md, per confrontarlo con il PDF (un "10^{-10}" scritto "10-1^{0}" ha gli stessi
        # caratteri, ma non lo stesso significato)
        hl = re.sub(r"<eq>(.*?)</eq>", lambda m: " " + html_mod.escape(html_mod.unescape(m.group(1))) + " ",
                    pdf2md.pulisci(h), flags=re.S)
        hl = re.sub(r"<sup>(.*?)</sup>", r"^{\1}", hl, flags=re.S)
        hl = re.sub(r"<sub>(.*?)</sub>", r"_{\1}", hl, flags=re.S)
        tp_l = pdf2md.TabellaHTML()
        tp_l.feed(hl)
        # meglio ancora: le celle del .md finale (con le correzioni approvate e gli apici ² di pdf2md),
        # quando la tabella del .md ha tante righe quante quella di MinerU
        sup_sub = {**{c: "^{" + t + "}" for c, t in zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")},
                   **{c: "_{" + t + "}" for c, t in zip("₀₁₂₃₄₅₆₇₈₉₊₋", "0123456789+-")},
                   **{v: "^{" + k + "}" for k, v in pdf2md.LETTERE_SU.items()}}
        md_tab = [ln for ln in (getattr(self, "md_tabella", "") or "").split("\n")
                  if ln.startswith("|") and not re.match(r"^\|\s*:?-{3}", ln)]
        celle_md = [[re.sub(r"(?<!\\)\$", " ", c).translate(str.maketrans(sup_sub)).strip()
                     for c in ln.strip().strip("|").split("|")] for ln in md_tab]
        usa_md = len(celle_md) == len(tp_l.righe)
        # se le righe non tornano, la cella del .md si trova dal contenuto (solo se e' una sola)
        senza_comandi = lambda s: "".join(ch for ch in re.sub(r"\\[a-zA-Z]+", "", s) if ch.isalnum())  # noqa: E731
        per_contenuto: dict[str, list[str]] = {}
        for riga_md in celle_md:
            for cella in riga_md:
                per_contenuto.setdefault(senza_comandi(cella), []).append(cella)
        righe_b = [[("".join(c for c, _ in forti_di(t)), cs, "⁣" in t) for t, cs, rs in riga]
                   for riga in tp.righe]
        # posizione di ogni cella nella griglia (colonna d'inizio e di fine), tenendo conto delle celle unite
        occupate: set = set()
        griglia: list[list[dict]] = []
        for r, riga in enumerate(tp.righe):
            c = 0
            celle_r = []
            for j, (t, cs, rs) in enumerate(riga):
                while (r, c) in occupate:
                    c += 1
                for dr in range(rs):
                    for dc in range(cs):
                        occupate.add((r + dr, c + dc))
                da_md = False   # lx viene dalla cella del .md finale (e non dalla lettura grezza di MinerU)?
                if usa_md:
                    lx = celle_md[r][c] if c < len(celle_md[r]) else ""
                    da_md = c < len(celle_md[r])
                else:
                    lx = tp_l.righe[r][j][0] if r < len(tp_l.righe) and j < len(tp_l.righe[r]) else ""
                    chiave = senza_comandi(lx)
                    uguali_md = per_contenuto.get(chiave, [])
                    if not uguali_md and len(chiave) >= 6:  # celle d'intestazione unite da pdf2md
                        uguali_md = [x for k2, v in per_contenuto.items() if chiave in k2 for x in v]
                    elif len(uguali_md) == 1:
                        da_md = True
                    if len(uguali_md) == 1:
                        lx = uguali_md[0]
                celle_r.append({"t": "".join(x for x, _ in forti_di(t)), "c0": c, "c1": c + cs - 1,
                                "f": "⁣" in t, "r": r, "lx": lx, "da_md": da_md})
                c += cs
            griglia.append(celle_r)
        # A: righe di testo
        car = [n for n in idx if pg.forti([n])]
        if not car or not righe_b:
            return [("controllate", 0)]
        alt = sorted(pg.alt[n] for n in car)[len(car) // 2] or 0.01
        taglie_tab = sorted(pg.taglia[n] for n in car if pg.taglia[n] > 1.5)
        normale_tab = taglie_tab[int(len(taglie_tab) * 0.75)] if taglie_tab else None
        linee: list[list[int]] = []
        for n in sorted(car, key=lambda n: pg.cy[n]):
            if linee and pg.cy[n] - sum(pg.cy[m] for m in linee[-1]) / len(linee[-1]) < 0.45 * alt:
                linee[-1].append(n)
            else:
                linee.append([n])
        forti_linea = [collections.Counter(c for n in ln for c, _ in pg.forti([n])) for ln in linee]

        def in_riga(unita: list) -> str:
            """Caratteri di una cella nell'ordine di lettura: per righe (apici e pedici restano nella
            loro riga), poi da sinistra a destra."""
            unita = sorted(unita, key=lambda u: pg.cy[u[1]])
            righe_c: list[list] = []
            for u in unita:
                if righe_c and pg.cy[u[1]] - sum(pg.cy[v[1]] for v in righe_c[-1]) / len(righe_c[-1]) < 0.7 * alt:
                    righe_c[-1].append(u)
                else:
                    righe_c.append([u])
            return "".join(u[0] for rc in righe_c for u in sorted(rc, key=lambda u: pg.x0[u[1]]))

        def controlla_celle(gruppo: list[list[int]], righe: list[list[dict]]) -> list[tuple[str, str, str]]:
            """Le colonne di una tabella non si sovrappongono: da sinistra a destra, i caratteri del PDF
            devono essere prima tutti quelli della colonna 1, poi tutti quelli della colonna 2, e cosi' via
            (le colonne legate da una cella unita contano come una). Dentro una colonna, dall'alto in basso,
            prima quelli della riga piu' in alto. Dentro ogni cella, infine, lo stesso ordine di lettura."""
            unita = [(c, n) for ln in gruppo for n in ln for c, _ in pg.forti([n])]
            unita.sort(key=lambda u: (pg.x0[u[1]], pg.cy[u[1]]))
            linea_di = {n: j for j, ln in enumerate(gruppo) for n in ln}
            celle = sorted((c for riga in righe for c in riga if c["t"]), key=lambda c: (c["c0"], c["r"]))
            colonne: list[dict] = []
            for c in celle:
                if colonne and c["c0"] <= colonne[-1]["c1"]:
                    colonne[-1]["celle"].append(c)
                    colonne[-1]["c1"] = max(colonne[-1]["c1"], c["c1"])
                else:
                    colonne.append({"c1": c["c1"], "celle": [c]})

            def nome(c):
                return f"cella riga {c['r'] + 1}, colonna {c['c0'] + 1}"

            def uguali(seg, t):
                return collections.Counter(u[0] for u in seg) == collections.Counter(t)

            out = []
            pos = 0
            for col in colonne:
                per_riga = collections.defaultdict(list)
                for c in col["celle"]:
                    per_riga[c["r"]].append(c)
                tutto = "".join(c["t"] for r in sorted(per_riga) for c in sorted(per_riga[r], key=lambda c: c["c0"]))
                seg = unita[pos:pos + len(tutto)]
                pos += len(tutto)
                if not uguali(seg, tutto):
                    out.append((nome(col["celle"][0]), "".join(u[0] for u in seg), tutto))
                    break  # dopo una colonna fuori posto le successive sono spostate anche loro
                seg_y = sorted(seg, key=lambda u: pg.cy[u[1]])
                q = 0
                linee_prima: set[int] = set()
                for r in sorted(per_riga):
                    cc = sorted(per_riga[r], key=lambda c: c["c0"])
                    tt = "".join(c["t"] for c in cc)
                    sub = seg_y[q:q + len(tt)]
                    q += len(tt)
                    if not uguali(sub, tt):
                        out.append((nome(cc[0]), "".join(u[0] for u in sub), tt))
                        break
                    # una riga del PDF appartiene a una sola riga della tabella: se questa riga prende caratteri
                    # da una riga del PDF gia' usata dalla riga sopra, i conti tornano solo per caso (due celle
                    # scambiate che differiscono per un carattere che c'e' anche nella riga accanto)
                    linee_ora = {linea_di[u[1]] for u in sub if u[1] in linea_di}
                    if linee_ora & linee_prima:
                        out.append((nome(cc[0]), "".join(u[0] for u in sub), tt))
                        break
                    linee_prima = linee_ora
                    sub_x = sorted(sub, key=lambda u: (pg.x0[u[1]], pg.cy[u[1]]))
                    w = 0
                    for c in cc:
                        s2 = sub_x[w:w + len(c["t"])]
                        w += len(c["t"])
                        if not uguali(s2, c["t"]):
                            out.append((nome(c), "".join(u[0] for u in s2), c["t"]))
                            break
                        letto = in_riga(s2)
                        # il segno meno della cella: «10⁻²» e «10²» hanno le stesse cifre allo stesso livello, li
                        # distingue solo il segno. Si contano i segni meno del PDF dentro il riquadro dei
                        # caratteri della cella (piu' un carattere a sinistra, per il meno davanti) e quelli
                        # della cella nel .md
                        # Solo per le celle fatte di soli numeri (li' il riquadro e' una riga sola e il segno e'
                        # tutto cio' che distingue due valori) e solo se la cella del .md e' quella finale
                        idx_m = sorted(set(u[1] for u in s2))
                        solo_numeri = bool(c["t"]) and all(ch.isdigit() or ch in ".," for ch in c["t"])
                        if idx_m and solo_numeri and c.get("lx") and c.get("da_md") and letto == c["t"]:
                            largo = max(pg.x1[n] - pg.x0[n] for n in idx_m)
                            xa, xb = min(pg.x0[n] for n in idx_m) - 1.3 * largo, max(pg.x1[n] for n in idx_m)
                            ya = min(pg.cy[n] - pg.alt[n] / 2 for n in idx_m)
                            yb = max(pg.cy[n] + pg.alt[n] / 2 for n in idx_m)
                            meno_pdf = sum(1 for n in idx if pg.ch[n] in "−-–‐"
                                           and xa <= pg.cx[n] <= xb and ya <= pg.cy[n] <= yb)
                            meno_md = sum(1 for ch in c["lx"] if ch in "−-–‐")
                            if meno_pdf != meno_md:
                                out.append((nome(c), letto, c["lx"].strip(),
                                            f"segni meno: nel PDF {meno_pdf}, nel .md {meno_md}"))
                                continue
                        if letto != c["t"] and not c["f"]:
                            out.append((nome(c), letto, c["t"]))
                        elif c["f"] and c.get("lx"):
                            # apici e pedici della cella: stessi caratteri, ma allo stesso livello?
                            idx_c = list(dict.fromkeys(u[1] for u in s2))
                            lx_piatto = re.sub(r"\s+", "", c["lx"]).replace("−", "-")
                            for _, ch, lva, lvb in confronta_livelli(livelli_pdf(pg, idx_c, normale_tab),
                                                                     livelli_latex(c["lx"], display=False)):
                                if (lva, lvb) == ("sup", "base") and any(
                                        ch in x and x.replace("−", "-") in lx_piatto
                                        for x in getattr(self, "apici_md", ())):
                                    continue  # nel .md finale e' gia' un apice (m²)
                                out.append((nome(c), letto, c["lx"].strip(),
                                            f"'{ch}': nel PDF è {NOMI_LIVELLO[lva]}, nel .md è {NOMI_LIVELLO[lvb]}"))
                                break
            return out

        def prova_riga(r: int, li: int, max_righe: int = 3):
            """Le righe di B da r (1, 2 o 3 insieme, per le celle unite in verticale) corrispondono
            alle linee del PDF da li in poi? Restituisce (quante righe di B, linea dopo l'ultima) o None."""
            for quante in range(1, max_righe + 1):
                bag_b = collections.Counter("".join(c for riga in righe_b[r:r + quante] for c, _, _ in riga))
                if not bag_b:
                    return quante, li
                acc = collections.Counter()
                fine = li
                while fine < len(linee) and not ((acc + forti_linea[fine]) - bag_b):
                    acc += forti_linea[fine]
                    fine += 1
                    if acc == bag_b:
                        return quante, fine
            return None

        problemi = []
        controllate = 0
        li = 0
        r = 0
        while r < len(righe_b):
            trovato = prova_riga(r, li)
            if trovato is None:
                vista_b = " | ".join(t for t, _, _ in righe_b[r])
                vista_a = pg.zona(linee[li]) if li < len(linee) else "(fine della tabella)"
                # che cosa non torna: caratteri della riga di B che il PDF non ha subito, e viceversa
                bag_b = collections.Counter("".join(c for c, _, _ in righe_b[r]))
                acc = collections.Counter()
                fine = li
                while fine < len(linee) and sum((bag_b - acc).values()) and not ((acc + forti_linea[fine]) - bag_b):
                    acc += forti_linea[fine]
                    fine += 1
                extra = (acc + forti_linea[fine]) - bag_b if fine < len(linee) else collections.Counter()
                manca = "".join(sorted((bag_b - acc).elements()))
                problemi.append((r, vista_a, vista_b, "nel PDF questa riga non ha gli stessi caratteri: "
                                 f"mancano '{manca[:40]}', la riga dopo nel PDF porta anche "
                                 f"'{''.join(sorted(extra.elements()))[:40]}'"))
                # dove ricomincia la corrispondenza? si cerca poco piu' avanti, in B e nel PDF
                ripresa = next(((r2, l2) for r2 in range(r + 1, min(r + 4, len(righe_b)))
                                for l2 in range(li, min(li + 7, len(linee))) if prova_riga(r2, l2, 1)), None)
                if ripresa is None:
                    if r + 1 < len(righe_b):
                        problemi.append((r + 1, "", "", f"righe da {r + 2} a {len(righe_b)} non confrontabili "
                                                            "cella per cella dopo la differenza"))
                    li = len(linee)
                    break
                r, li = ripresa
                continue
            quante, fine = trovato
            if fine > li:
                controllate += quante
                for cella, nel_pdf, nel_b, *nota in controlla_celle(linee[li:fine], griglia[r:r + quante]):
                    problemi.append((r, nel_pdf, nel_b, f"{cella}: " + (
                        nota[0] if nota and nota[0].startswith("segni meno") else
                        f"apici e pedici diversi: {nota[0]}" if nota else
                        "nel PDF, in quella posizione, i caratteri (o il loro ordine) sono diversi")))
            li = fine
            r += quante
        if li < len(linee):
            problemi.append((len(righe_b) - 1, " / ".join(pg.zona(ln) for ln in linee[li:li + 3]), "(niente)",
                             "nel PDF ci sono righe in piu' alla fine della tabella"))
        return [("controllate", controllate)] + problemi

    def inchiostro(self, p: int, indici: list[int]) -> bool:
        """C'e' qualcosa di stampato dove stanno questi caratteri? Si disegna la pagina (una volta) e si contano
        i punti scuri nel riquadro stretto dei caratteri: basta l'1% per dire che si vede."""
        cache = self.__dict__.setdefault("_disegni", {})
        if p not in cache:
            cache.clear()   # una pagina per volta: bastano per fuori_zona, che lavora pagina per pagina
            cache[p] = self.doc[p].render(scale=2).to_pil().convert("L")
        img = cache[p]
        pg = self.pagina(p)
        W, H = img.size
        x0 = max(0, int(min(pg.x0[n] for n in indici) * W))
        x1 = min(W, int(max(pg.x1[n] for n in indici) * W) + 1)
        y0 = max(0, int(min(pg.cy[n] - pg.alt[n] / 2 for n in indici) * H))
        y1 = min(H, int(max(pg.cy[n] + pg.alt[n] / 2 for n in indici) * H) + 1)
        if x1 <= x0 or y1 <= y0:
            return False   # il riquadro cade tutto fuori dalla pagina: li' non c'e' nulla di stampato
        pezzo = img.crop((x0, y0, x1, y1))
        scuri = sum(1 for v in pezzo.getdata() if v < 160)
        return scuri >= 0.01 * pezzo.width * pezzo.height

    def corpo_pagina(self, p: int) -> float:
        """La grandezza tipica del testo della pagina (mediana delle lettere e cifre)."""
        pg = self.pagina(p)
        t = sorted(pg.taglia[n] for n in range(len(pg.ch)) if pg.ch[n].isalnum() and pg.taglia[n] > 1.5)
        return t[len(t) // 2] if t else 10.0

    def testate(self) -> collections.Counter:
        """Le righe della fascia alta e bassa delle pagine della sezione (senza spazi, minuscole), con il numero
        di pagine in cui compaiono: una riga che si ripete e' una testata."""
        if not hasattr(self, "_testate"):
            self._testate = collections.Counter()
            for p in self.mappa["pagine"]:
                pg = self.pagina(p)
                righe: dict[int, list[int]] = collections.defaultdict(list)
                for n in range(len(pg.ch)):
                    if pg.ch[n].strip() and (pg.cy[n] < 0.07 or pg.cy[n] > 0.93):
                        righe[round(pg.cy[n] / 0.006)].append(n)
                viste = {re.sub(r"\s+", "", "".join(pg.ch[n] for n in sorted(r, key=lambda n: pg.cx[n]))).lower()
                         for r in righe.values()}
                self._testate.update(v for v in viste if v)
        return self._testate

    def fuori_zona(self, p: int, fuori: list[int]):
        """Testo del PDF che non sta in nessuna zona letta da MinerU: raggruppato per righe."""
        pg = self.pagina(p)
        forti = {n for _, n in pg.forti(fuori)}
        if not forti:
            return
        righe: list[list[int]] = []
        for n in sorted(fuori, key=lambda n: (round(pg.cy[n] / 0.006), pg.cx[n])):
            if righe and abs(pg.cy[n] - pg.cy[righe[-1][-1]]) < 0.006 and pg.cx[n] - pg.cx[righe[-1][-1]] < 0.08:
                righe[-1].append(n)
            else:
                righe.append([n])
        # le figure di MinerU (corpo dell'immagine) allargate un poco: le etichette di un disegno (nomi,
        # numeri sugli assi, frecce con lettere) spesso stanno appena fuori dal riquadro che MinerU ritaglia,
        # ma sono contenuto della figura, che nel .md c'e' come immagine e non si verifica
        # (il riquadro e' quello allargato alle etichette, lo stesso del ritaglio che pdf2md mette nel .md)
        fgp = self.foglie(p)
        figure = [figura_allargata(pg, fgp, k) for k, fg in fgp.items()
                  if fg["padre"] in ("image", "chart") and fg["tipo"].endswith("_body")]
        M = 0.03
        for r in righe:
            nf = sum(n in forti for n in r)
            if not nf:
                continue
            if figure and all(any(b[0] - M <= pg.cx[n] <= b[2] + M and b[1] - M <= pg.cy[n] <= b[3] + M
                                  for b in figure) for n in r):
                self.stat["caratteri dentro figure (non verificabili)"] += nf
                self.stat["caratteri fuori zona ma attaccati a una figura"] += nf
                continue
            testo = "".join(pg.ch[n] if pg.ch[n].isprintable() else "\u25a1" for n in r)
            xs, ys = [pg.cx[n] for n in r], [pg.cy[n] for n in r]
            # decorazioni e testate, che il .md giustamente non riporta:
            # - una riga di sole cifre molto grande (il numero d'apertura di un capitolo, 100 punti contro 29)
            # - nella fascia alta o bassa della pagina, un numero di pagina (anche romano) o di sezione (\u00ab7.4\u00bb),
            #   oppure un testo che nella stessa fascia compare anche in un'altra pagina della sezione (\u00abContents\u00bb)
            pulito = re.sub(r"\s+", "", testo)
            # testo che c'e' nel PDF ma non si vede sulla pagina stampata (una seconda copia di una formula
            # tagliata fuori dal disegno): nel riquadro non c'e' inchiostro
            if not self.inchiostro(p, r):
                self.stat["testo del PDF invisibile sulla pagina (fuori zona)"] += nf
                continue
            if pulito.isdigit() and min(pg.taglia[n] for n in r if n in forti) >= 2.5 * self.corpo_pagina(p):
                self.stat["numeri d'apertura di capitolo (decorazione)"] += nf
                continue
            if min(ys) < 0.07 or max(ys) > 0.93:
                if numero_di_pagina(pulito) or self.testate().get(pulito.lower(), 0) >= 2:
                    self.stat["testate e numeri di pagina fuori zona"] += nf
                    continue
            bbox = [min(xs) - 0.01, min(ys) - 0.01, max(xs) + 0.01, max(ys) + 0.01]
            self.stat["caratteri del PDF fuori da ogni zona"] += nf
            self.punto("testo fuori da ogni zona", p, bbox, None, testo[:200], "(non presente)",
                       "testo del PDF che MinerU non ha messo in nessun blocco")

    # ---- struttura

    def struttura(self):
        testo = "\n\n".join(self.md)
        # collegamenti ai file
        for m in re.finditer(r"\]\(((?:figures|formulas|tables)/[^)]+)\)", testo):
            self.stat["collegamenti a ritagli"] += 1
            if not (self.cartella / m.group(1)).exists():
                self.punto("struttura", self.mappa["pagine"][0], None, None, "", m.group(1), "il file collegato non esiste")
        # impronta del PDF: senza index.md non si confronta, e la verifica lo dice invece di fermarsi
        f_indice = self.cartella / "index.md"
        sha = hashlib.sha256(self.pdf.read_bytes()).hexdigest()
        if not f_indice.exists():
            self.punto("struttura", self.mappa["pagine"][0], None, None, sha, "(index.md assente)",
                       "index.md non c'e': l'impronta del PDF non si confronta")
        else:
            m = re.search(r"SHA-256: `([0-9a-f]{64})`", f_indice.read_text(encoding="utf-8"))
            if not m or m.group(1) != sha:
                self.punto("struttura", self.mappa["pagine"][0], None, None, sha, m.group(1) if m else "(assente)",
                           "l'impronta SHA-256 in index.md non e' quella del PDF")
        # segni di pagina
        segni = [int(x) for x in re.findall(r"<!-- p\. (\d+) -->", testo)]
        if segni != [p + 1 for p in self.mappa["pagine"]]:
            self.punto("struttura", self.mappa["pagine"][0], None, None, str([p + 1 for p in self.mappa["pagine"]])[:80],
                       str(segni)[:80], "i segni di pagina non corrispondono alle pagine convertite")
        # numerazione: figure, tabelle, formule
        fig = re.findall(r"!\[(?:Fig(?:ure|ura)?|Abb|Chart)\.?\s*(\d+(?:\.\d+)*)", testo)
        tab = [m.group(1) for k, e in enumerate(self.elementi) if e["tipo"] == "didascalia"
               for m in [re.match(r"\*\s*Tab(?:le|ella)?\.?\s*(\d+(?:\.\d+)*)", self.md[k])] if m]
        eq = numeri_delle_formule(testo)
        for nome, serie in (("figure", fig), ("tabelle", tab), ("formule", eq)):
            self.serie(nome, serie)
        self.rimandi(testo, set(fig), set(tab), set(eq))

    def serie(self, nome: str, numeri: list[str]):
        """Numerazione continua: nessun buco, e la serie comincia da 1 (in un documento intero). Un numero ripetuto o
        fuori ordine non apre un punto: le sottoformule «3a» e «3b» si leggono tutte e due «3»."""
        visti = list(dict.fromkeys(numeri))
        self.stat[f"{nome} numerate"] = len(visti)
        per_prefisso: dict[str, list[int]] = collections.defaultdict(list)
        for n in visti:
            parti = n.split(".")
            per_prefisso[".".join(parti[:-1])].append(int(parti[-1]))
        for pref, vals in per_prefisso.items():
            attesi = set(range(min(vals), max(vals) + 1))
            buchi = sorted(attesi - set(vals))
            if buchi:
                etich = [f"{pref + '.' if pref else ''}{b}" for b in buchi]
                self.punto("numerazione", self.mappa["pagine"][0], None, None, "", ", ".join(etich[:20]),
                           f"{nome}: numeri mancanti nella serie")
            if min(vals) != 1 and not self.suffisso:
                self.punto("numerazione", self.mappa["pagine"][0], None, None, "", str(min(vals)),
                           f"{nome}: la serie non comincia da 1")

    def rimandi(self, testo: str, fig: set, tab: set, eq: set):
        """Ogni figura, tabella o formula citata nel testo deve esistere nel .md (solo per documenti interi)."""
        if self.suffisso:
            return  # in un capitolo i rimandi possono puntare ad altri capitoli
        corpo = re.sub(r"!?\[[^\]]*\]\([^)]*\)", " ", testo)
        citate = {
            "figura": (set(re.findall(r"\bFig(?:ure|s|ures)?\.?\s*(\d+(?:\.\d+)*)", corpo)), fig),
            "tabella": (set(re.findall(r"\bTables?\s*(\d+(?:\.\d+)*)", corpo)), tab),
            "formula": (set(re.findall(r"\bEqs?\.?\s*\(?(\d+(?:\.\d+)*)\)?", corpo)), eq),
        }
        for nome, (cit, esistenti) in citate.items():
            self.stat[f"rimandi a {nome}"] = len(cit)
            if not esistenti:
                continue
            for n in sorted(cit - esistenti, key=lambda x: [int(y) for y in x.split(".")]):
                self.punto("rimando", self.mappa["pagine"][0], None, None, "", f"{nome} {n}",
                           f"citata nel testo, ma nel .md non c'e' nessuna {nome} con questo numero")

    # ---- uscita

    # ---- registro, correzioni, ritagli, stato

    def identificativi_nel_registro(self) -> set[str]:
        """Gli identificativi delle righe che il registro porta, per scrivi(); vuoto se il registro non c'e' o non si
        legge: chi lo legge davvero, registro(), si ferma allora con la sua ragione."""
        try:
            return {r["id"] for r in persona.Registro(self.raw / f"registro{self.suffisso}.csv").righe}
        except persona.FuoriForma:
            return set()

    @staticmethod
    def id_punto(p: dict) -> str:
        """L'identificativo di un punto: lo stesso finche' il PDF e il .md non cambiano in quel posto. La marca di un
        carattere che la tabella dei simboli non traduce non vi entra: porta lo stato della riga della tabella, che
        cambia quando una persona la decide, e con lei cambierebbe l'identificativo di un punto che e' lo stesso, la
        cui risposta resterebbe a un punto che non c'e' piu'."""
        base = "|".join([p["tipo"], str(p["pagina"]), re.sub(r"\s+", " ", p["pdf"]),
                         re.sub(r"\s+", " ", p["md"]), MARCA_NELLA_NOTA.sub("", p["nota"])])
        return hashlib.sha1(base.encode("utf-8")).hexdigest()[:8]

    def ritagli(self):
        """Il ritaglio dell'originale (lettura D) per ogni punto: _raw/verifica-ritagli[-nome]/<id>.png, con la sua
        scatola in _zone.json. Il ritaglio e la scatola di un punto che non c'e' piu' restano finche' il registro ne
        porta la riga: un punto che una correzione ha chiuso non rinasce, e chi rivede quella chiusura deve poter
        vedere il posto su cui e' stata letta. Ogni altro file .png della cartella si toglie. Se il registro non si
        legge non si toglie niente: quali righe porta non si sa, e un ritaglio tolto non si rifa'."""
        cartella = self.raw / f"verifica-ritagli{self.suffisso}"
        cartella.mkdir(exist_ok=True)
        immagini: dict[int, object] = {}
        voluti = set()
        # la zona di ogni ritaglio gia' fatto: se la regola che sceglie la zona cambia, il ritaglio si rifa'
        f_zone = cartella / "_zone.json"
        try:
            zone = json.loads(f_zone.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            zone = {}
        for p in self.punti:
            if not p.get("bbox"):
                continue
            f = cartella / f"{p['id']}.png"
            voluti.add(f.name)
            p["ritaglio"] = f"{cartella.name}/{f.name}"
            zona = [p["pagina"], *[round(float(x), 4) for x in p["bbox"]]]
            if f.exists() and zone.get(f.name) == zona:
                continue
            zone[f.name] = zona
            pidx = p["pagina"] - 1
            if pidx not in immagini:
                immagini[pidx] = self.doc[pidx].render(scale=2.5).to_pil()
            img = immagini[pidx]
            w, h = img.size
            x0, y0, x1, y1 = p["bbox"]
            box = (max(0, int((x0 - 0.01) * w)), max(0, int((y0 - 0.008) * h)),
                   min(w, int((x1 + 0.01) * w)), min(h, int((y1 + 0.008) * h)))
            if box[2] > box[0] and box[3] > box[1]:
                img.crop(box).save(f)
        try:
            R = persona.Registro(self.raw / f"registro{self.suffisso}.csv")
            # un registro che c'e' e non porta nemmeno l'intestazione e' un salvataggio troncato, non un registro
            # senza righe: quali righe portava non si sa
            noti = None if R.vuoto else {r["id"] for r in R.righe}
        except persona.FuoriForma:
            noti = None
        tenuti = None if noti is None else voluti | {f"{i}.png" for i in noti}
        for f in cartella.glob("*.png"):
            if tenuti is not None and f.name not in tenuti:
                f.unlink()
        f_zone.write_text(json.dumps({k: v for k, v in zone.items() if k in voluti
                                      or (tenuti is None or k in tenuti) and (cartella / k).exists()}),
                          encoding="utf-8")

    CAMPI_REGISTRO = persona.CAMPI_REGISTRO

    def registro(self) -> dict[str, dict]:
        """Aggiorna il registro dei punti (_raw/registro[-nome].csv), che porta l'esito di ogni punto:
        ok (il .md e' giusto), correggi (si applica la correzione prima -> dopo), originale (errore
        presente nel PDF stesso). Le righe dei punti che non ci sono piu' restano, come storia. Il file lo
        legge e lo scrive persona.py: la correzione che una persona ha scritto al posto della proposta resta
        anche senza esito, e nel .md entra solo con «correggi»; di una riga il cui prima o dopo e' tornato come
        un foglio di calcolo riscrive un valore il rapporto porta l'avviso, e la riga vale com'e'; di una riga
        senza esito con il dopo della proposta e un prima diverso, di cui non si sa chi l'ha scritto, il rapporto
        porta l'avviso con la coppia di prima, e la riga prende la proposta."""
        f = self.raw / f"registro{self.suffisso}.csv"
        try:
            R = persona.Registro(f)
        except persona.FuoriForma as e:
            sys.exit(f"VERIFICA - _raw/{f.name} {e}; poi si rilancia la verifica")
        if R.vuoto:
            # riscritto con i punti di adesso, un salvataggio troncato perderebbe in silenzio ogni decisione
            sys.exit(f"VERIFICA - _raw/{f.name} e' vuoto, non porta nemmeno l'intestazione (un salvataggio troncato?): "
                     f"va ripreso da una copia, o tolto se si vuole ripartire da zero; poi si rilancia la verifica")
        vecchie: dict[str, dict] = {r["id"]: dict(r) for r in R.righe}
        oggi = datetime.date.today().isoformat()
        nuove: dict[str, dict] = {}
        # gli esiti che il programma non sa applicare: il punto resta aperto, e il rapporto dice quale riga correggere
        self.esiti_ignoti: list[tuple[str, str]] = []
        # le correzioni scritte da una persona che restano senza esito, e fra quelle le righe tenute perche' manca il
        # confronto e non si sa chi le ha scritte; e gli avvisi del registro
        self.dopo_senza_esito: list[str] = []
        self.dopo_al_primo_giro: list[str] = []
        self.avvisi_registro: list[str] = list(R.avvisi)
        della_persona: dict[str, bool] = {}
        for p in self.punti:
            v = vecchie.get(p["id"], {})
            prop = p.get("proposta") or {}
            r = {"id": p["id"], "tipo": p["tipo"], "pagina": p["pagina"], "riga": p["riga_md"] or "",
                 "pdf": p["pdf"][:300], "md": p["md"][:300], "seconda_lettura": p.get("c", "")[:300],
                 "nota": p["nota"], "prima": prop.get("prima", ""), "dopo": prop.get("dopo", ""),
                 "origine": prop.get("origine", ""), "esito": "", "chi": "", "quando": "", "commento": ""}
            for campo in ("esito", "chi", "quando", "commento"):
                r[campo] = v.get(campo) or ""
            tieni, sua = R.tieni_dopo(p["id"], prop.get("dopo", ""))
            della_persona[p["id"]] = sua
            if not tieni:
                # (un prima diverso con il dopo della proposta, senza il confronto o senza la sua riga: non si tiene,
                # e si dice)
                diverso = R.prima_diverso(p["id"], prop.get("prima", ""), prop.get("dopo", ""))
                if diverso:
                    self.avvisi_registro.append(diverso)
            if v.get("dopo") and ((v.get("esito") or "").strip() or tieni):
                # la persona (o i giudici) puo' aver scritto la correzione giusta: "prima" e "dopo"
                # restano sempre in coppia, non si mescolano con la proposta della verifica
                r["dopo"] = v["dopo"]
                if v.get("prima"):
                    r["prima"] = v["prima"]
                if not (v.get("esito") or "").strip():
                    self.dopo_senza_esito.append(p["id"])
                    # (riga per riga: il confronto puo' esserci e non portare questa riga, e allora di lei non si sa)
                    if R.di_chi(p["id"]) == "ignoto":
                        self.dopo_al_primo_giro.append(p["id"])
            if p["tipo"] == self.REFUSO_L and not r["esito"] and not r["chi"] and not r["commento"]:
                # chiuso dalla regola generale: il registro dice la regola, non una conferma caso per caso. Una riga
                # senza esito che porta gia' un nome o un commento e' una chiusura che una persona ha annullato, o un
                # punto che ha commentato: la regola non lo richiude, e non ne riscrive le parole
                r["esito"], r["chi"] = "originale", self.CHI_REGOLA_L
                r["commento"] = ("refuso dell'originale: il libro stampa la lettera l dentro un numero; nel .md la "
                                 "cifra 1, per la regola generale sulla l dentro un numero")
            della_regola = prop.get("origine") == Verifica.ORIGINE_REGOLA \
                and (r["prima"], r["dopo"]) == (prop["prima"], prop["dopo"])
            if della_regola and not r["esito"] and not r["chi"] and not r["commento"]:
                # chiuso dalla regola generale, alle condizioni della l: una riga senza esito che porta gia' un nome o
                # un commento, o un dopo che una persona ha scritto al posto di quello della regola, resta com'e'
                segno = prop["dopo"][len(os.path.commonprefix([prop["prima"], prop["dopo"]]))]
                if p["tipo"] == Verifica.SPAZIO_PRIMA_DEL_SEGNO:
                    r["esito"], r["chi"] = "correggi", Verifica.CHI_REGOLA_SPAZIO_SEGNO
                    r["commento"] = (f"regola fissa: «{segno}» si attacca al carattere che lo precede, anche dove il PDF "
                                     "porta lo spazio")
                elif p["tipo"] == self.SPAZIO_DOPO_FORMULA:
                    r["esito"], r["chi"] = "correggi", Verifica.CHI_REGOLA_SPAZIO
                    r["commento"] = (f"lo strato di testo del PDF porta «{segno}» senza spazio dopo il carattere che lo "
                                     "precede, e il disegno della pagina lo conferma: regola generale sullo spazio prima "
                                     "del segno dopo una formula")
                else:
                    r["esito"], r["chi"] = "correggi", Verifica.CHI_REGOLA_SEGNO
                    r["commento"] = (f"il testo del PDF porta «{segno}» subito dopo la formula, e nella finestra del punto il posto e' uno "
                                     "solo, dopo il «$» che la chiude: regola generale sul segno dopo una formula")
            if esito_valido(r) and not r["quando"]:
                r["quando"] = oggi  # la data di una decisione: un esito che non si riconosce non lo e'
            # un esito che il programma non riconosce, o un «correggi» senza la correzione, non chiude il punto: il
            # punto resta aperto, e il .md non si dichiara verificato su una battitura
            valido = esito_valido(r)
            r["stato"] = "visto" if valido else "aperto"
            p["esito"] = r["esito"] if valido else ""
            if r["esito"].strip() and not valido:
                self.esiti_ignoti.append((p["id"], r["esito"]))
            nuove[p["id"]] = r
        for i, v in vecchie.items():
            if i not in nuove:
                v["stato"] = "corretto" if (v.get("esito") or "").strip().lower() == "correggi" else "chiuso"
                if (v.get("esito") or "").strip() and not esito_valido(v):
                    # una riga scritta a mano, o di un punto che non c'e' piu', con un esito che non si riconosce: la
                    # correzione che chiede non arriva al .md, e il rapporto lo dice
                    self.esiti_ignoti.append((i, v["esito"]))
                nuove[i] = v
        ordine = sorted(nuove.values(), key=lambda r: (r["stato"] not in ("aperto", "visto"), numero(r.get("pagina")),
                                                       str(r.get("riga"))))
        try:
            R.sostituisci(ordine, della_persona)
        except persona.FuoriForma as e:
            sys.exit(f"VERIFICA - _raw/{f.name} {e}; poi si rilancia la verifica")
        if R.rimasto:
            # (la scrittura e' riuscita, e il confronto e' rimasto quello di passaggio: il rapporto lo dice)
            self.avvisi_registro.append(R.rimasto)
        return nuove

    def blocchi_della_pagina(self, pagina) -> list[int]:
        """I blocchi del .md che vengono dalla pagina (numerata da 1): quelli in cui pdf2md cerca il prima di una
        correzione."""
        return [j for j, e in enumerate(getattr(self, "elementi", None) or [])
                if j < len(self.md) and any(x.get("p") == numero(pagina) - 1 for x in e.get("fonti", []))]

    def intorno(self, pagina, k: int, i0: int, i1: int) -> str | None:
        """Il tratto del blocco k del .md intorno a [i0, i1), allargato a parole intere e di una parola per lato alla
        volta finche' sta una volta sola nei blocchi della pagina: con lui pdf2md corregge l'occorrenza giusta di un
        prima che compare piu' volte. None se il tratto porta il prima due volte, o se non diventa unico prima di
        prendere tutto il blocco."""
        blocchi = Verifica.blocchi_della_pagina(self, pagina)
        s = self.md[k]
        if k not in blocchi or not s[i0:i1]:
            return None
        ancore = 1
        while True:
            a0, a1 = Verifica.finestra(s, i0, i1, ancore)
            tratto = s[a0:a1]
            if tratto.count(s[i0:i1]) > 1:
                return None
            if sum(self.md[j].count(tratto) for j in blocchi) == 1:
                return tratto
            if a0 == 0 and a1 == len(s):
                return None
            ancore += 1

    RIVISTA = re.compile(r"va rivista la correzione (\w+)")

    def posto_nel_md(self, c: dict, registro: dict[str, dict]) -> tuple[int, int] | None:
        """Dove sta, nel .md di adesso, l'occorrenza del prima che la correzione c del registro corregge: (blocco,
        inizio). Lo dice, in quest'ordine:
        - il punto da cui la correzione nasce, se c'e' ancora, con il tratto della sua proposta, che deve toccare una
          sola occorrenza; o la sua riga del registro, con la riga del .md a cui comincia il blocco e il tratto del .md
          intorno alla differenza, che deve stare una volta sola nel blocco e contenere una sola occorrenza;
        - se la correzione nasce da una voce «correzione non applicata», che non ha riga, il punto o la riga della
          correzione che la voce nomina («va rivista la correzione <id>»), e cosi' via lungo la catena;
        - le righe del registro chiuse «correggi» con lo stesso prima e lo stesso dopo sulla stessa pagina, se il loro
          tratto del .md dice un posto solo.
        Altrimenti None: l'occorrenza giusta non si sa."""
        prima = c.get("prima") or ""
        if not prima:
            return None
        blocchi = Verifica.blocchi_della_pagina(self, c.get("pagina"))
        occorrenze = [(j, m.start()) for j in blocchi for m in re.finditer(re.escape(prima), self.md[j])]
        if not occorrenze:
            return None
        AMBIGUO = "ambiguo"
        punti = {p.get("id"): p for p in getattr(self, "punti", [])}
        righe = getattr(self, "riga", None) or []

        def scelta(scelte):
            return scelte[0] if len(scelte) == 1 else (AMBIGUO if scelte else None)

        def dal_punto(p):
            if not (p and p.get("posto_md") and p.get("blocco_md") is not None):
                return None
            a0, a1 = p["posto_md"]
            return scelta([(j, i) for j, i in occorrenze if j == p["blocco_md"] and i < a1 and i + len(prima) > a0])

        def dalla_riga(r):
            vicino = re.sub(r"\s", " ", r.get("md") or "")
            k = next((j for j in blocchi if j < len(righe) and str(righe[j]) == str(r.get("riga") or "").strip()),
                     None)
            if k is None or not vicino.strip():
                return None
            steso = re.sub(r"\s", " ", self.md[k])
            if steso.count(vicino) != 1:
                return None
            e0 = steso.index(vicino)
            return scelta([(j, i) for j, i in occorrenze if j == k and e0 <= i and i + len(prima) <= e0 + len(vicino)])

        # (un posto che tocca due occorrenze ferma la catena: restano le righe gemelle)
        visti, pid = set(), c.get("id")
        while pid and pid not in visti:
            visti.add(pid)
            r = registro.get(pid) or {}
            posto = dal_punto(punti.get(pid)) or dalla_riga(r)
            if posto == AMBIGUO:
                break
            if posto:
                return posto
            m = Verifica.RIVISTA.search((punti.get(pid) or {}).get("nota") or r.get("nota") or "")
            pid = m.group(1) if m else None
        posti = set()
        for r in registro.values():
            if r.get("id") in visti or (r.get("esito") or "").strip().lower() != "correggi" \
                    or numero(r.get("pagina")) != numero(c.get("pagina")) \
                    or (r.get("prima"), r.get("dopo")) != (prima, c.get("dopo")):
                continue
            posto = dalla_riga(r)
            if posto == AMBIGUO:
                return None
            if posto:
                posti.add(posto)
        return posti.pop() if len(posti) == 1 else None

    def con_intorno(self, c: dict, registro: dict[str, dict]) -> dict:
        """La correzione c del registro con il tratto «intorno» di adesso, se il posto del suo prima si sa; senza,
        altrimenti. Il prima e il dopo restano quelli della persona."""
        posto = Verifica.posto_nel_md(self, c, registro) if getattr(self, "md", None) else None
        tratto = Verifica.intorno(self, c.get("pagina"), posto[0], posto[1], posto[1] + len(c["prima"])) \
            if posto else None
        senza = {k: v for k, v in c.items() if k != "intorno"}
        return dict(senza, intorno=tratto) if tratto else senza

    def ricalcola_gruppo(self, g: dict, k: int, testo: str) -> list[dict]:
        """I punti del gruppo di testo g con il blocco k del .md scritto `testo`: il confronto rifatto, e il resto della
        verifica lasciato com'era."""
        salvati = (self.md[k], self.punti, self.stat, self.indizi, self.ignoti, getattr(self, "allineamento", None),
                   getattr(self, "sostituzioni", {}), self.solo_riga, getattr(self, "lette_da_mineru", set()))
        self.md[k], self.punti, self.stat, self.indizi = testo, [], collections.Counter(), []
        self.ignoti, self.solo_riga = collections.Counter(self.ignoti), None
        try:
            self.gruppo_testo(g, self.assegnati)
            return self.punti
        finally:
            (self.md[k], self.punti, self.stat, self.indizi, self.ignoti, self.allineamento, self.sostituzioni,
             self.solo_riga, self.lette_da_mineru) = salvati

    def simboli_di_adesso(self, c: dict, applicata: bool, registro: dict[str, dict],
                          confermate: dict) -> tuple[bool | None, list[dict]]:
        """La correzione c della tabella dei simboli rifatta con la regola di adesso, sul testo che pdf2md ha davanti
        quando la applica: True se la regola la scrive uguale, False se scrive un'altra proposta o nessuna, None se
        non si puo' sapere, e la correzione resta. Con False, anche le correzioni che la regola scrive al suo posto.
        Una correzione non ancora applicata si guarda nel punto da cui e' nata, che il .md porta ancora. In una
        applicata il .md porta il dopo: lo si rimette com'era, il prima al posto del dopo, e si rifa' il confronto
        del suo gruppo; il dopo deve stare una volta sola nei blocchi della pagina. Una correzione che una persona ha
        scritto non passa di qui."""
        if not str(c.get("chi") or "").startswith("tabella dei simboli ("):
            return None, []
        prima, dopo = c.get("prima") or "", c.get("dopo") or ""
        if not applicata:
            p = next((p for p in getattr(self, "punti", []) if p.get("id") == c.get("id")), None)
            if p is None:
                return None, []
            prop = p.get("proposta") or {}
            return prop.get("origine") == "simboli" and (prop.get("prima"), prop.get("dopo")) == (prima, dopo), []
        if not (getattr(self, "gruppi", None) and getattr(self, "md", None) and prima and dopo):
            return None, []
        occorrenze = [(j, m.start()) for j in Verifica.blocchi_della_pagina(self, c.get("pagina"))
                      for m in re.finditer(re.escape(dopo), self.md[j])]
        if len(occorrenze) != 1:
            return None, []
        k, i = occorrenze[0]
        g = next((g for g in self.gruppi if k in g["md"]), None)
        if g is None or self.elementi[g["md"][0]]["tipo"] in ("formula", "tabella"):
            return None, []
        com_era = self.md[k][:i] + prima + self.md[k][i + len(dopo):]
        punti = Verifica.ricalcola_gruppo(self, g, k, com_era)
        vicini = [p for p in punti if p.get("blocco_md") == k and p.get("proposta") and p.get("posto_md")
                  and p["posto_md"][0] < i + len(prima) and p["posto_md"][1] > i]
        # la stessa correzione e' quella che da' lo stesso testo: il tratto che la regola prende dipende da cio' che le
        # altre correzioni hanno gia' scritto intorno, e un tratto piu' corto o piu' lungo con lo stesso effetto non
        # e' un'altra correzione
        def uguale(p):
            prop = p["proposta"]
            a0, a1 = p["posto_md"]
            return prop.get("origine") == "simboli" and prop.get("righe_simboli") \
                and all(x in confermate for x in prop["righe_simboli"]) \
                and com_era[:a0] + prop["dopo"] + com_era[a1:] == self.md[k]
        if any(uguale(p) for p in vicini):
            return True, []
        nuove = []
        for p in vicini:
            prop, pid = p["proposta"], Verifica.id_punto(p)
            if prop.get("origine") == "simboli" and not (registro.get(pid, {}).get("esito") or "").strip() \
                    and prop.get("righe_simboli") and all(x in confermate for x in prop["righe_simboli"]):
                chi = ", ".join(sorted({confermate[x].get("chi", "") or "?" for x in prop["righe_simboli"]}))
                nuove.append({"id": pid, "pagina": p["pagina"], "prima": prop["prima"], "dopo": prop["dopo"],
                              "chi": f"tabella dei simboli ({chi})", "origine": "simboli",
                              "righe_simboli": list(prop["righe_simboli"])})
        return False, nuove

    def posto_attuale(self, c: dict) -> tuple[int, int] | None:
        """Dove cade, nel .md di adesso, una correzione non ancora applicata: dove il suo tratto intorno sta una volta
        sola nei blocchi della pagina, o dove sta il suo prima, se ci sta una volta sola. None se non si sa."""
        prima, tratto = c.get("prima") or "", c.get("intorno") or ""
        blocchi = Verifica.blocchi_della_pagina(self, c.get("pagina")) if getattr(self, "md", None) else []
        for pezzo in ([tratto] if tratto and tratto.count(prima) == 1 else []) + [prima]:
            dove = [(j, m.start()) for j in blocchi for m in re.finditer(re.escape(pezzo), self.md[j])] if pezzo else []
            if len(dove) == 1:
                return dove[0][0], dove[0][1] + pezzo.index(prima)
        return None

    def correzioni(self, registro: dict[str, dict]) -> list[dict]:
        """Ricalcola _raw/correzioni[-nome].json, le correzioni confermate che pdf2md.py applica a ogni
        rigenerazione: a ogni giro ogni correzione deve reggersi sulla sua fonte di adesso, il registro o la
        tabella dei simboli, e il file non vale come memoria. Una correzione del registro vale finche' la sua riga
        ha l'esito "correggi" con lo stesso prima e lo stesso dopo; una della tabella dei simboli, finche' tutte le
        righe della tabella che usa sono confermate da una persona e pdf2md non l'ha lasciata tra le non applicate: le
        righe che usa stanno scritte nella correzione, perche' il punto da cui e' nata non c'e' piu' quando il .md la
        porta. Una correzione che non
        regge esce dal file e dalle applicate di correzioni-esito; se pdf2md l'aveva applicata, il suo
        identificativo va in "tolte", e lo stato dice che il .md la porta ancora finche' pdf2md non lo rigenera e
        svuota "tolte"; una mai applicata esce e basta, perche' il .md non la porta. Una correzione cambiata vi
        rientra con il dopo nuovo, da applicare. Una correzione della tabella dei simboli che non dice le sue righe
        resta: la sua fonte non si puo' rileggere.
        Una correzione della tabella dei simboli viene da una regola, non da una persona, e regge solo se la regola di
        adesso la scrive uguale (simboli_di_adesso): se no esce, e la proposta di adesso del suo punto prende il suo
        posto. Una correzione del registro, decisa da una persona, non cambia: riceve soltanto il tratto «intorno»
        (con_intorno) che dice a pdf2md quale occorrenza del suo prima correggere."""
        f = self.raw / f"correzioni{self.suffisso}.json"
        dati = pdf2md.leggi_correzioni(f) if f.exists() else {"correzioni": []}
        # una riga vale in questa sezione con il valore di valore_qui: dove la persona ha rifiutato l'esempio e
        # scritto il suo simbolo, la conferma e' sua, qualunque cosa dica poi la colonna conferma della riga, come nel
        # confronto; dopo un «no» senza simbolo qui la riga non vale
        qui = self.suffisso[1:] or "-"
        confermate = {f"{r['font']} {r['codice']}": r for r in self.righe_simboli.values()
                      if valore_qui(r, qui) is not None
                      and (conferma_simbolo(r) in ("si", "valore") or simbolo_del_capitolo(r, qui))}
        f_esito = self.raw / f"correzioni-esito{self.suffisso}.json"
        es = pdf2md.leggi_correzioni(f_esito) if f_esito.exists() else None
        # una correzione della tabella dei simboli che pdf2md non ha potuto applicare non regge: il suo prima e' quello
        # di quando e' nata, e il punto da cui e' nata, se c'e' ancora, la riscrive con la proposta di adesso
        non_applicate = {c.get("id") for c in es.get("non_applicate", [])} if es else set()
        applicate = set(es.get("applicate", [])) if es else set()
        tenute, uscite, riscritte, cambiate = [], [], [], False
        for c in dati["correzioni"]:
            if c.get("origine") == "registro":
                r = registro.get(c.get("id"))
                regge = bool(r and (r.get("esito") or "").strip().lower() == "correggi"
                             and (r.get("prima"), r.get("dopo")) == (c.get("prima"), c.get("dopo")))
                if regge and c.get("id") not in applicate:
                    nuova = Verifica.con_intorno(self, c, registro)
                    cambiate |= nuova != c
                    c = nuova
            elif c.get("origine") == "simboli" and c.get("righe_simboli"):
                regge = all(x in confermate for x in c["righe_simboli"]) and c.get("id") not in non_applicate
                if regge:
                    adesso, nuove = Verifica.simboli_di_adesso(self, c, c.get("id") in applicate, registro, confermate)
                    if adesso is False:
                        regge = False
                        riscritte += nuove
            else:
                regge = True
            if regge:
                tenute.append(c)
            else:
                uscite.append(c["id"])
        # solo cio' che pdf2md ha applicato sta nel .md, e va tolto rigenerandolo
        tolte = [i for i in uscite if i in applicate]
        if uscite or cambiate:
            dati["correzioni"] = tenute
            if tolte:
                dati["tolte"] = sorted(set(dati.get("tolte", [])) | set(tolte))
            f.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8")
            if tolte:
                es["applicate"] = [i for i in es.get("applicate", []) if i not in tolte]
                f_esito.write_text(json.dumps(es, ensure_ascii=False, indent=1), encoding="utf-8")
        self.correzioni_tolte = tolte
        presenti = {c["id"] for c in dati["correzioni"]}
        oggi = datetime.date.today().isoformat()
        aggiunte = []
        for r in registro.values():
            if (r.get("esito") or "").strip().lower() == "correggi" and r.get("prima") and r.get("dopo") \
                    and r["id"] not in presenti:
                if not numero(r.get("pagina")):
                    # senza il numero della pagina pdf2md non sa in quale blocco cercare il «prima»: l'esito e' giusto,
                    # manca la pagina, e il rapporto lo dice cosi'
                    if not hasattr(self, "correzioni_senza_pagina"):
                        self.correzioni_senza_pagina = []
                    self.correzioni_senza_pagina.append(r["id"])
                    continue
                aggiunte.append(Verifica.con_intorno(self, {
                    "id": r["id"], "pagina": numero(r["pagina"]), "prima": r["prima"], "dopo": r["dopo"],
                    "chi": r.get("chi", ""), "quando": r.get("quando") or oggi, "origine": "registro"}, registro))
        # le correzioni che le persone scrivono nel campione: il testo che vedono al posto della frase
        aggiunte += [c for c in Verifica.correzioni_del_campione(self) if c["id"] not in presenti]
        for p in self.punti:
            prop = p.get("proposta") or {}
            # un esito scritto nel registro, anche uno che il programma non riconosce, e' una persona che ha messo mano al
            # punto: la correzione automatica dalla tabella dei simboli non parte
            scritto = (registro.get(p["id"], {}).get("esito") or "").strip()
            if prop.get("origine") == "simboli" and p["id"] not in presenti and not p.get("esito") and not scritto \
                    and prop.get("righe_simboli") and all(x in confermate for x in prop["righe_simboli"]):
                chi = ", ".join(sorted({confermate[x].get("chi", "") or "?" for x in prop["righe_simboli"]}))
                # il tratto intorno dice a pdf2md il posto anche quando, al momento di applicarla, l'altra occorrenza
                # del prima c'e' ancora perche' la corregge una correzione che viene dopo
                posto = p.get("posto_md") if p.get("blocco_md") is not None else None
                tratto = Verifica.intorno(self, p["pagina"], p["blocco_md"], *posto) \
                    if posto and getattr(self, "md", None) else None
                aggiunte.append({"id": p["id"], "pagina": p["pagina"], "prima": prop["prima"], "dopo": prop["dopo"],
                                 "chi": f"tabella dei simboli ({chi})", "quando": oggi, "origine": "simboli",
                                 "righe_simboli": list(prop["righe_simboli"]), **({"intorno": tratto} if tratto else {}),
                                 "_posto": (p["blocco_md"], posto[0]) if posto else None})
        # le correzioni della tabella dei simboli che la regola di adesso scrive al posto di quelle uscite: il loro
        # posto e' quello della correzione che sostituiscono
        riscritte = [dict(c, quando=oggi, _posto=("riscritta", c["id"])) for c in riscritte if c["id"] not in presenti]
        aggiunte += riscritte
        # due punti possono portare alla stessa correzione: se ne tiene una. Una correzione con lo stesso prima e lo
        # stesso dopo e' la stessa solo se cade nello stesso posto del .md di adesso; se il posto di una delle due non si
        # sa, si tiene la prima, perche' la seconda potrebbe cadere sul suo posto. Una correzione gia' applicata non e'
        # mai la stessa di una nuova: il suo posto porta gia' il dopo, e la nuova corregge un prima che il .md porta
        # ancora
        uguali: dict[tuple, list] = {}
        for c in dati["correzioni"]:
            posto = ("applicata", c["id"]) if c.get("id") in applicate else Verifica.posto_attuale(self, c)
            uguali.setdefault((c["pagina"], c["prima"], c["dopo"]), []).append(posto)
        for c in aggiunte:
            if "_posto" not in c:
                c["_posto"] = Verifica.posto_attuale(self, c)
        uniche = []
        for c in aggiunte:
            posti = uguali.setdefault((c["pagina"], c["prima"], c["dopo"]), [])
            if any(q == c["_posto"] or ((q is None or c["_posto"] is None)
                                        and not (isinstance(q, tuple) and q[0] == "applicata")) for q in posti):
                continue
            posti.append(c["_posto"])
            uniche.append(c)
        aggiunte = [{k: v for k, v in c.items() if k != "_posto"} for c in uniche]
        n_riscritte = sum(1 for c in uniche if isinstance(c["_posto"], tuple) and c["_posto"][0] == "riscritta")
        if n_riscritte and hasattr(self, "stat"):
            self.stat["correzioni della tabella dei simboli riscritte con la regola di adesso"] += n_riscritte
        if aggiunte:
            dati["correzioni"] += aggiunte
            f.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8")
        return aggiunte

    CAMPI_CAMPIONE = ["id", "tipo", "pagina", "riga", "nel_md", "esito", "chi", "quando", "commento", "parte", "punto",
                      "giro"]
    # l'identificativo di una correzione che viene da una voce del campione: il prefisso e quello della voce
    PREFISSO_CAMPIONE = "campione-"
    CAMPIONE = {"formula": 10, "riga di tabella": 10, "frase": 10}
    # le chiusure dei giudici che entrano nel campione, oltre agli elementi confermati
    CAMPIONE_GIUDICI = 10
    PARTE_GIUDICI = "giudici"
    TIPO_GIUDICI = "chiusura dei giudici"

    def chiusure_dei_giudici(self, registro: dict[str, dict]) -> list[dict]:
        """Le righe del registro su cui il .md poggia per la firma dei giudici («giudici N/N») con un esito valido: i
        punti di oggi che i giudici hanno chiuso, e le loro correzioni che il punto non porta piu' perche' sono entrate
        nel .md. La riga di un punto che non c'e' piu' senza una correzione e' storia, e non entra."""
        di_oggi = {p["id"] for p in self.punti}
        return sorted((r for r in registro.values()
                       if re.fullmatch(r"giudici \d+/\d+", (r.get("chi") or "").strip().lower()) and esito_valido(r)
                       and (r.get("id") in di_oggi or (r.get("esito") or "").strip().lower() == "correggi")),
                      key=lambda r: r["id"])

    def righe_della_frase(self, pidx: int, bbox, testo: str) -> tuple[int, list[tuple[float, float, float, float]]]:
        """Il pezzo della frase che la zona bbox della pagina porta: quante lettere e cifre della frase vi si
        ritrovano, e una scatola per ogni riga del PDF che le porta, in frazioni della pagina. Una frase che va da una
        pagina all'altra ha l'inizio in fondo alla prima zona e la fine in cima alla seconda: si cerca il tratto
        piu' lungo in comune, e intorno a lui i soli pezzi di almeno tre lettere, dove la frase starebbe se fosse
        tutta li'. Un pezzo di meno di sei lettere, che non sia la frase intera, non si segna: tre lettere in comune
        le ha quasi ogni frase dello stesso paragrafo. E la zona porta la frase solo in uno di tre modi: quasi tutta
        (PARTE_DELLA_FRASE delle sue lettere); il suo inizio in fondo alla zona, fino all'ultima lettera; la sua fine
        in cima alla zona, dalla prima lettera - e allora fra il bordo e dove la frase arriva la zona porta quasi
        soltanto lei (PARTE_AL_BORDO). Un'altra frase della zona che comincia o finisce con le stesse parole non e'
        un pezzo di questa, e segnata in giallo direbbe alla persona di leggere la frase sbagliata."""
        pg = self.pagina(pidx)
        x0, y0, x1, y1 = bbox
        tutti = [k for k, c in enumerate(pg.ch) if c.isalnum() and x0 - 0.01 <= (pg.x0[k] + pg.x1[k]) / 2 <= x1 + 0.01
                 and y0 - 0.008 <= pg.cy[k] <= y1 + 0.008]
        S = "".join(pg.ch[k].lower() for k in tutti)
        T = "".join(c for c in (testo or "").lower() if c.isalnum())
        if len(T) < 3 or not S:
            return 0, []
        m = difflib.SequenceMatcher(None, S, T, autojunk=False).find_longest_match(0, len(S), 0, len(T))
        if m.size < min(len(T), 6):
            return 0, []
        lo, hi = max(0, m.a - m.b), min(len(S), m.a + len(T) - m.b)
        blocchi = [b for b in difflib.SequenceMatcher(None, S[lo:hi], T, autojunk=False).get_matching_blocks()
                   if b.size >= 3]
        ks = [tutti[lo + b.a + j] for b in blocchi for j in range(b.size)]
        if len(ks) < PARTE_DELLA_FRASE * len(T):
            # un pezzo solo della frase. Messa sul tratto in comune, la frase comincerebbe in da e finirebbe in a: se
            # sta tutta dentro la zona, non e' lei; se ne esce, da quel bordo della zona fino a dove la frase arriva
            # la zona deve portare la frase e nient'altro
            da, a = m.a - m.b, m.a + len(T) - m.b
            if da >= 0 and a <= len(S):
                return 0, []
            blocchi = [b for b in difflib.SequenceMatcher(None, S[lo:hi], T[lo - da:hi - da],
                                                           autojunk=False).get_matching_blocks() if b.size >= 3]
            ks = [tutti[lo + b.a + j] for b in blocchi for j in range(b.size)]
            if len(ks) < PARTE_AL_BORDO * (hi - lo):
                return 0, []
        righe: list[list[int]] = []
        for k in sorted(ks, key=lambda k: (pg.cy[k], pg.x0[k])):
            if righe and abs(pg.cy[k] - pg.cy[righe[-1][0]]) < max(pg.alt[k], pg.alt[righe[-1][0]], 0.004) / 2:
                righe[-1].append(k)
            else:
                righe.append([k])
        return len(ks), [(min(min(pg.x0[k], pg.x1[k]) for k in r), min(pg.cy[k] - pg.alt[k] / 2 for k in r),
                          max(max(pg.x0[k], pg.x1[k]) for k in r), max(pg.cy[k] + pg.alt[k] / 2 for k in r))
                         for r in righe]

    def ritaglio_del_campione(self, zone: list, testo: str, immagini: dict, f: Path) -> int:
        """Scrive in f il ritaglio di una voce del campione e rende la pagina (da 0) da scrivere nella sua riga.
        Un gruppo su una pagina ha il ritaglio della sua zona. Un gruppo che va da una pagina all'altra ha un pezzo per
        ogni pagina, la sua zona in quella pagina, uno sopra l'altro nell'ordine delle pagine, separati da una riga
        tratteggiata: la frase puo' stare in uno dei due pezzi o cominciare nel primo e finire nel secondo, e la
        persona deve vederla intera, non un'altra frase dello stesso paragrafo al suo posto. Li' la frase e' in giallo
        dove si ritrova, e la pagina della riga e' quella che ne porta la parte piu' grande: chi rifa' il ritaglio
        dalla pagina - il file e la pagina del controllo - la cerca prima li'. Se la frase non si ritrova in nessuno
        dei pezzi, la pagina e' la prima, e il ritaglio resta di due pezzi senza giallo."""
        pagine = sorted({z[0] for z in zone})
        if len(pagine) <= 1:
            p, bbox = self.bbox_di(zone)
            if p not in immagini:
                immagini[p] = self.doc[p].render(scale=2.5).to_pil()
            img = immagini[p]
            w, h = img.size
            box = (max(0, int((bbox[0] - 0.01) * w)), max(0, int((bbox[1] - 0.008) * h)),
                   min(w, int((bbox[2] + 0.01) * w)), min(h, int((bbox[3] + 0.008) * h)))
            if box[2] > box[0] and box[3] > box[1]:
                img.crop(box).save(f)
            return p
        from PIL import Image, ImageChops, ImageDraw
        pezzi, trovate = [], {}
        for q in pagine:
            _, bbox = self.bbox_di([z for z in zone if z[0] == q])
            if q not in immagini:
                immagini[q] = self.doc[q].render(scale=2.5).to_pil()
            img = immagini[q]
            w, h = img.size
            box = (max(0, int((bbox[0] - 0.01) * w)), max(0, int((bbox[1] - 0.008) * h)),
                   min(w, int((bbox[2] + 0.01) * w)), min(h, int((bbox[3] + 0.008) * h)))
            if not (box[2] > box[0] and box[3] > box[1]):
                continue
            # il giallo si mette sul pezzo, non sull'immagine della pagina, che serve ancora com'e' agli altri ritagli
            pezzo = img.crop(box).convert("RGB")
            trovate[q], righe = Verifica.righe_della_frase(self, q, bbox, testo)
            for a0, b0, a1, b1 in righe:
                al = (b1 - b0) * h
                r = (max(0, int(a0 * w - 0.15 * al) - box[0]), max(0, int(b0 * h - 0.15 * al) - box[1]),
                     min(box[2] - box[0], int(a1 * w + 0.15 * al) - box[0]),
                     min(box[3] - box[1], int(b1 * h + 0.15 * al) - box[1]))
                if r[2] > r[0] and r[3] > r[1]:
                    tratto = pezzo.crop(r)
                    pezzo.paste(ImageChops.multiply(tratto, Image.new("RGB", tratto.size, GIALLO_CAMPIONE)), r[:2])
            pezzi.append(pezzo)
        if pezzi:
            larga = max(x.size[0] for x in pezzi)
            out = Image.new("RGB", (larga, sum(x.size[1] for x in pezzi) + SEPARATORE_CAMPIONE * (len(pezzi) - 1)),
                            (255, 255, 255))
            disegno = ImageDraw.Draw(out)
            y = 0
            for n, x in enumerate(pezzi):
                if n:
                    # la riga del taglio: tratti grigi a meta' della fascia bianca fra i due pezzi
                    yc = y - SEPARATORE_CAMPIONE // 2
                    for x0 in range(0, larga, 18):
                        disegno.rectangle([x0, yc - 2, min(larga - 1, x0 + 10), yc + 1], fill=(110, 110, 110))
                out.paste(x, (0, y))
                y += x.size[1] + SEPARATORE_CAMPIONE
            out.save(f)
        return max(pagine, key=lambda q: (trovate.get(q, 0), -q)) if any(trovate.values()) else pagine[0]

    def zona_del_testo(self, pidx: int, testo: str) -> list[float] | None:
        """La zona della pagina che porta il testo, cercato sulle sole lettere e cifre, in frazioni della pagina; None
        se il testo non si ritrova."""
        pg = self.pagina(pidx)
        tutti = [k for k, c in enumerate(pg.ch) if c.isalnum()]
        S = "".join(pg.ch[k].lower() for k in tutti)
        T = "".join(c for c in (testo or "").lower() if c.isalnum())
        if len(T) < 3 or not S:
            return None
        m = difflib.SequenceMatcher(None, S, T, autojunk=False).find_longest_match(0, len(S), 0, len(T))
        if m.size < min(len(T), max(3, len(T) // 2)):
            return None
        ks = tutti[max(0, m.a - m.b):min(len(S), m.a + len(T) - m.b)]
        return [min(pg.x0[k] for k in ks), min(pg.cy[k] - pg.alt[k] / 2 for k in ks),
                max(pg.x1[k] for k in ks), max(pg.cy[k] + pg.alt[k] / 2 for k in ks)]

    def campione_dei_giudici(self, registro: dict[str, dict], cartella: Path, immagini: dict) -> list[dict]:
        """La parte del campione fatta di chiusure dei giudici, estratte a caso con un seme suo: CAMPIONE_GIUDICI, o
        tutte se sono meno. Ogni voce porta il testo che i giudici hanno fatto entrare nel .md (il dopo di una
        correzione) o che hanno confermato, e il ritaglio della zona: quella del punto, se il punto c'e' ancora,
        altrimenti quella che porta il testo nella pagina, altrimenti la pagina intera."""
        pool = Verifica.chiusure_dei_giudici(self, registro)
        rnd = random.Random(f"campione-{Verifica.PARTE_GIUDICI}-{self.cartella.name}-{self.suffisso}")
        punti = {p["id"]: p for p in self.punti}
        righe = []
        for r in rnd.sample(pool, min(len(pool), Verifica.CAMPIONE_GIUDICI)):
            corretta = (r.get("esito") or "").strip().lower() == "correggi"
            testo = (r.get("dopo") if corretta else r.get("md")) or ""
            pnum = numero(r.get("pagina")) or 1
            i = hashlib.sha1(f"{Verifica.PARTE_GIUDICI}|{r['id']}".encode("utf-8")).hexdigest()[:8]
            p = punti.get(r["id"])
            bbox = p.get("bbox") if p and not corretta else None
            if not bbox:
                bbox = Verifica.zona_del_testo(self, pnum - 1, r.get("pdf") or testo)
            if (pnum - 1) not in immagini:
                immagini[pnum - 1] = self.doc[pnum - 1].render(scale=2.5).to_pil()
            img = immagini[pnum - 1]
            w, h = img.size
            box = (0, 0, w, h) if not bbox else (
                max(0, int((bbox[0] - 0.01) * w)), max(0, int((bbox[1] - 0.008) * h)),
                min(w, int((bbox[2] + 0.01) * w)), min(h, int((bbox[3] + 0.008) * h)))
            if box[2] > box[0] and box[3] > box[1]:
                img.crop(box).save(cartella / f"{i}.png")
            righe.append({"id": i, "tipo": Verifica.TIPO_GIUDICI, "pagina": pnum, "riga": r.get("riga") or "",
                          "nel_md": testo.replace("\n", " "), "esito": "", "chi": "", "quando": "", "commento": "",
                          "parte": Verifica.PARTE_GIUDICI, "punto": r["id"]})
        return righe

    def gia_verificato(self) -> bool:
        """Lo stato che la verifica ha scritto al giro prima dice «verificato»."""
        try:
            s = json.loads((self.raw / f"stato-verifica{self.suffisso}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return False
        return isinstance(s, dict) and isinstance(s.get("riga"), str) and s["riga"].startswith("verificato")

    @staticmethod
    def frasi_del_campione(tipo: str, testo: str) -> list[str]:
        """Le frasi di un elemento di testo che possono entrare nel campione: quelle di piu' di 30 caratteri. Una
        didascalia il .md la scrive in corsivo, fra due «*»: il corsivo e' la forma del .md e non il testo della pagina,
        e si toglie prima di spezzare, se no l'ultima frase si porterebbe dietro l'asterisco che chiude e la persona,
        che non lo vede nel PDF, la direbbe sbagliata. Ogni frase resta un pezzo del .md, lettera per lettera."""
        if tipo == "didascalia":
            m = re.fullmatch(r"\*([^*].*[^*])\*", testo.strip(), re.S)
            if m:
                testo = m.group(1)
        # un punto dopo un'iniziale o un'abbreviazione non chiude la frase: «(A. Neri)», «Fig. 3», «et al. (2005)»
        pezzi = re.split(r"((?<=[.;:?!])\s+(?=[A-Z(]))", testo)
        frasi = [pezzi[0]]
        for spazio, pezzo in zip(pezzi[1::2], pezzi[2::2]):
            if ABBREVIAZIONE_IN_CODA.search(frasi[-1]):
                frasi[-1] += spazio + pezzo
            else:
                frasi.append(pezzo)
        return [fr for fr in frasi if len(fr) > 30]

    @staticmethod
    def giro_di(r: dict) -> int:
        """Il giro del campione a cui una riga appartiene: 1 per una riga scritta prima che i giri ci fossero."""
        g = str(r.get("giro") or "").strip()
        return int(g) if g.isdigit() and int(g) > 0 else 1

    @staticmethod
    def correzione_della_riga(r: dict) -> tuple | None:
        """Che cosa diventa la risposta «sbagliato: <testo>» di una riga del campione (correzione_dal_campione); None
        per una riga che non e' un errore con il testo della persona, o che porta una formula, una riga di tabella o una
        chiusura dei giudici. Di quelle tre la pagina mostra il .md com'e', con i suoi segni, mentre la correzione si
        ricava dalla frase come la legge chi legge: la persona che ricopia cio' che vede scriverebbe i segni dentro i
        segni, e nel .md entrerebbe un grassetto al posto di un corsivo. Restano da guardare."""
        if (r.get("esito") or "").strip().lower() != "errore" \
                or r.get("tipo") in ("formula", "riga di tabella", Verifica.TIPO_GIUDICI):
            return None
        testo = testo_della_risposta(r.get("commento") or "")
        if testo is None or not (r.get("nel_md") or "").strip():
            return None
        return correzione_dal_campione(r["nel_md"], testo)

    def correzioni_del_campione(self) -> list[dict]:
        """Le correzioni che le persone scrivono nel campione: il testo che vedono al posto di una frase del .md entra
        nel .md, nel solo tratto che cambia. Il tratto intorno e' la frase intera, che dice a pdf2md il posto."""
        f = self.raw / f"campione{self.suffisso}.csv"
        if not f.exists():
            return []
        with open(f, encoding="utf-8-sig", newline="") as h:
            righe = list(csv.DictReader(h, delimiter=";"))
        out = []
        for r in righe:
            c = Verifica.correzione_della_riga(r)
            if not c or c[0] != "correggi" or not numero(r.get("pagina")):
                continue
            prima, dopo = c[1], c[2]
            nuova = {"id": Verifica.PREFISSO_CAMPIONE + r["id"], "pagina": numero(r["pagina"]), "prima": prima,
                     "dopo": dopo, "chi": r.get("chi", ""), "quando": r.get("quando", ""), "origine": "campione"}
            if r["nel_md"].count(prima) == 1:
                nuova["intorno"] = r["nel_md"]
            out.append(nuova)
        return out

    @staticmethod
    def serve_un_giro_nuovo(righe: list[dict], corrette: set[str]) -> bool:
        """Se si estrae un giro nuovo del campione: quando ogni riga e' rivista, l'ultimo giro ha trovato errori, e ogni
        errore e' corretto nel .md con il testo della persona. Un errore nell'assaggio dice che altri possono stare
        nelle parti che nessuno ha visto: il giro nuovo li cerca li'. corrette sono gli identificativi delle righe la
        cui correzione pdf2md ha applicato."""
        if not righe or any(not (r.get("esito") or "").strip() for r in righe):
            return False
        ultimo = max(Verifica.giro_di(r) for r in righe)
        errori = [r for r in righe if (r.get("esito") or "").strip(" .!").lower() not in ESITI_OK_CAMPIONE
                  and r["esito"].strip().lower() not in ("corretto", "esclusa")]
        return bool(errori) and all(r["id"] in corrette for r in errori) \
            and any(Verifica.giro_di(r) == ultimo for r in errori)

    def campione(self, registro: dict[str, dict] | None = None) -> dict:
        """Campione di controllo: elementi che la verifica ha confermato, estratti a caso,
        da far vedere a una persona. Si estrae una volta sola per documento (_raw/campione[-nome].csv,
        con i ritagli in _raw/campione-ritagli[-nome]/) e resta finche' la persona non lo ha rivisto.
        Un campione vuoto non ha niente da far rivedere e si estrae di nuovo: nel frattempo degli elementi possono
        essere confermati, quando i loro punti non ci sono piu'. Un elemento con un punto, anche chiuso, e un titolo non
        entrano nel campione. Un elemento il cui gruppo va da una pagina all'altra ha il ritaglio fatto dei due pezzi, con
        la frase in giallo (ritaglio_del_campione). La persona scrive nella colonna esito: ok,
        oppure errore (con un commento).
        Il campione ha anche una parte di chiusure dei giudici (colonna parte = «giudici», con il codice del punto nella
        colonna punto): il «verificato» poggia anche su di loro, e nessuna persona le vede. Si estrae una volta sola,
        quando il documento non ha piu' punti aperti, accanto agli elementi gia' estratti, che restano come sono; un
        annullamento che riapre un punto non la rifa'. Un documento che lo stato di prima dice verificato non la
        riceve; una parte vuota, senza chiusure dei giudici da estrarre, si estrae di nuovo come un campione vuoto. I
        suoi conteggi stanno a parte (giudici_estratti, giudici_rivisti, giudici_errori, giudici_corretti), e un suo
        errore tiene il documento in corso come uno degli elementi confermati."""
        f = self.raw / f"campione{self.suffisso}.csv"
        righe = []
        if f.exists():
            with open(f, encoding="utf-8-sig", newline="") as h:
                righe = list(csv.DictReader(h, delimiter=";"))
        # la risposta della persona a una voce sbagliata: la frase del .md, come la legge chi legge, vuol dire che il
        # .md e' giusto; un pezzo della frase la fa uscire dal campione; una frase con una formula, o una correzione
        # che non e' sicura, si chiede di nuovo. Una formula a se', una riga di tabella e una chiusura dei giudici
        # non fanno una correzione (correzione_della_riga), e restano un errore
        for r in righe:
            c = Verifica.correzione_della_riga(r)
            if c and c[0] == "giusto":
                r.update(esito="ok", commento=f"{r.get('commento', '')} (il testo scritto e' la frase del .md, con i "
                                              f"suoi segni o come la legge chi legge)")
            elif c and c[0] == "esclusa":
                # la persona ha visto solo un pezzo della frase: chiederla di nuovo mostrerebbe lo stesso ritaglio, e la
                # stessa risposta. La frase esce dal campione, che non la conta
                r.update(esito="esclusa", commento=f"esclusa: {c[1]}; risposta: {r.get('commento', '')}")
            elif c and c[0] == "da richiedere":
                r.update(esito="", chi="", quando="", commento=f"{persona.DA_RICHIEDERE}{c[1]}; risposta di prima: "
                                                               f"{r.get('commento', '')}")
        f_esito = self.raw / f"correzioni-esito{self.suffisso}.json"
        try:
            applicate = set(pdf2md.leggi_correzioni(f_esito).get("applicate", []))
        except (OSError, ValueError):
            applicate = set()
        corrette = {i[len(Verifica.PREFISSO_CAMPIONE):] for i in applicate if i.startswith(Verifica.PREFISSO_CAMPIONE)}
        dei_giudici = [r for r in righe if (r.get("parte") or "") == Verifica.PARTE_GIUDICI]
        righe = [r for r in righe if (r.get("parte") or "") != Verifica.PARTE_GIUDICI]
        immagini = {}

        def estrai(visti: set[str], giro: int) -> list[dict]:
            """Un giro del campione fra gli elementi le cui righe del .md nessun giro ha ancora preso."""
            con_punti = {p["blocco_md"] for p in self.punti if p["blocco_md"] is not None}
            gruppo_di = {k: g for g in self.gruppi for k in g["md"]}
            buoni = [k for k, e in enumerate(self.elementi) if k in gruppo_di and k not in con_punti
                     and not any(x in con_punti for x in gruppo_di[k]["md"]) and str(self.riga[k]) not in visti]
            cand: dict[str, list] = {t: [] for t in self.CAMPIONE}
            for k in buoni:
                tipo = self.elementi[k]["tipo"]
                if tipo == "formula":
                    cand["formula"].append((k, self.md[k].replace("\n", " ")))
                elif tipo == "tabella":
                    for r in self.md[k].split("\n")[2:]:
                        cand["riga di tabella"].append((k, r))
                elif tipo in ("testo", "didascalia", "nota", "rif"):
                    cand["frase"] += [(k, fr) for fr in Verifica.frasi_del_campione(tipo, self.md[k])]
            rnd = random.Random(f"campione-{self.cartella.name}-{self.suffisso}" + (f"-{giro}" if giro > 1 else ""))
            scelti = []
            avanzo = 0
            for tipo, quanti in self.CAMPIONE.items():
                n = min(len(cand[tipo]), quanti + avanzo)
                avanzo = quanti + avanzo - n
                scelti += [(tipo, x) for x in rnd.sample(cand[tipo], n)]
            nuove = []
            cartella = self.raw / f"campione-ritagli{self.suffisso}"
            cartella.mkdir(exist_ok=True)
            for tipo, (k, testo) in scelti:
                i = hashlib.sha1(f"{k}|{testo}".encode("utf-8")).hexdigest()[:8]
                p = Verifica.ritaglio_del_campione(self, gruppo_di[k]["zone"], testo, immagini, cartella / f"{i}.png")
                nuove.append({"id": i, "tipo": tipo, "pagina": p + 1, "riga": self.riga[k], "nel_md": testo,
                              "esito": "", "chi": "", "quando": "", "commento": "", "parte": "", "punto": "",
                              "giro": str(giro)})
            return nuove

        if not righe:
            righe = estrai(set(), 1)
        elif Verifica.serve_un_giro_nuovo(righe, corrette):
            righe += estrai({str(r.get("riga")) for r in righe}, max(Verifica.giro_di(r) for r in righe) + 1)
        if (registro is not None and not dei_giudici
                and all(p.get("esito") for p in self.punti) and not Verifica.gia_verificato(self)):
            cartella = self.raw / f"campione-ritagli{self.suffisso}"
            cartella.mkdir(exist_ok=True)
            dei_giudici = Verifica.campione_dei_giudici(self, registro, cartella, immagini)
        righe += dei_giudici
        oggi = datetime.date.today().isoformat()
        for r in righe:
            if r.get("esito") and not r.get("quando"):
                r["quando"] = oggi
        with open(f, "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, fieldnames=self.CAMPI_CAMPIONE, delimiter=";", extrasaction="ignore")
            w.writeheader()
            w.writerows(righe)
        # la pagina del campione, da leggere con qualunque lettore Markdown
        out = [f"# Campione di controllo — {self.mappa['file']} ({self.cartella.name})", "",
               "Elementi che la verifica ha confermato (nessuna differenza tra le letture), estratti a caso. "
               "Per ognuno: confrontare il testo del .md con il ritaglio dell'originale, carattere per carattere, "
               f"e scrivere nel file `_raw/campione{self.suffisso}.csv` la colonna `esito` (`ok`, o `si`, oppure `errore`, "
               "con un commento; `corretto` per un errore trovato e poi corretto con una regola generale) e il "
               "proprio nome nella colonna `chi`. Un altro segno, anche una crocetta, conta come errore.", "",
               "Un paragrafo che va da una pagina all'altra ha il ritaglio fatto di due pezzi, uno sopra l'altro e "
               "separati da una riga tratteggiata: sopra la fine della prima pagina, sotto l'inizio della seconda, con "
               "la frase in giallo.", ""]
        if dei_giudici:
            out += ["Le voci «chiusura dei giudici» sono punti che i giudici hanno chiuso senza che una persona li "
                    "vedesse: il testo è quello che hanno fatto entrare nel .md, o che hanno confermato. Si guardano "
                    "allo stesso modo, e un errore conta come gli altri.", ""]
        for n, r in enumerate(righe, 1):
            esito = f" — esito: **{r['esito']}**" if r.get("esito") else ""
            out += [f"### {n}. {r['tipo']}, pagina {r['pagina']}, riga {r['riga']} del .md · `{r['id']}`{esito}", "",
                    f"![pagina {r['pagina']}](campione-ritagli{self.suffisso}/{r['id']}.png)", "",
                    "Nel .md:", "", (r.get("nel_md") or "") if r["tipo"] != "riga di tabella" else f"`{r.get('nel_md') or ''}`", ""]
        (self.raw / f"campione{self.suffisso}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
        def conta(parte: list[dict]) -> tuple[list, list, list]:
            rivisti = [r for r in parte if r.get("esito") and r["esito"].strip().lower() != "esclusa"]
            # esito "corretto": errore trovato nel campione e chiuso da una regola generale provata sul banco:
            # non blocca la verifica, ma resta scritto nello stato
            corretti = [r for r in rivisti if r["esito"].strip().lower() == "corretto"]
            # nel campione e' giusto solo un «ok» (o «si»): una crocetta o un altro segno non dice «giusto», e conta
            # come un errore da studiare, nel verso prudente. Un errore che la persona ha corretto, e la cui correzione
            # e' nel .md, non lo e' piu'
            dalla_persona = [r for r in rivisti if r["id"] in corrette and r not in corretti]
            errori = [r for r in rivisti if r["esito"].strip(" .!").lower() not in ESITI_OK_CAMPIONE and r not in corretti
                      and r not in dalla_persona]
            return rivisti, corretti, errori, dalla_persona

        # le due parti si contano a parte: la stima dell'errore che sfugge alle letture si fa sui soli elementi
        # confermati, quella delle chiusure dei giudici sulle loro voci
        # una frase esclusa - la persona non la vedeva intera - non e' nel campione
        elementi = [r for r in righe if (r.get("parte") or "") != Verifica.PARTE_GIUDICI
                    and (r.get("esito") or "").strip().lower() != "esclusa"]
        rivisti, corretti, errori, dalla_persona = conta(elementi)
        g_rivisti, g_corretti, g_errori, g_dalla_persona = conta(dei_giudici)
        return {"estratti": len(elementi), "rivisti": len(rivisti), "errori": len(errori), "corretti": len(corretti),
                "errori_id": [r["id"] for r in errori],
                "giudici_estratti": len(dei_giudici), "giudici_rivisti": len(g_rivisti),
                "giudici_errori": len(g_errori), "giudici_corretti": len(g_corretti),
                "giudici_errori_id": [r["id"] for r in g_errori],
                "corretti_dalla_persona": len(dalla_persona), "giudici_corretti_dalla_persona": len(g_dalla_persona),
                "giri": max((Verifica.giro_di(r) for r in elementi), default=0)}

    def correzioni_applicate(self) -> list[dict]:
        """Le correzioni confermate che pdf2md ha applicato davvero al .md."""
        f, f_esito = self.raw / f"correzioni{self.suffisso}.json", self.raw / f"correzioni-esito{self.suffisso}.json"
        if not (f.exists() and f_esito.exists()):
            return []
        fatte = set(pdf2md.leggi_correzioni(f_esito).get("applicate", []))
        return [c for c in pdf2md.leggi_correzioni(f).get("correzioni", []) if c["id"] in fatte]

    def correzioni_libere_aperte(self) -> tuple[list[dict], list[dict], str]:
        """Le correzioni libere che il .md non porta: quelle registrate da controllo.py correggi che pdf2md non ha
        ancora visto - non sono ne' fra le applicate ne' fra le non applicate di _raw/correzioni-libere-esito -, e
        quelle che pdf2md non ha potuto applicare, con il motivo. Finche' ce n'e' una, il .md porta un testo che una
        persona ha chiesto di correggere, e il documento non e' verificato. Una non applicata che il registro non porta
        piu', o che la persona ha ritirato, non conta: il registro dice che cosa la persona chiede adesso. Una ritirata
        che pdf2md ha applicato e' da togliere, e conta fra le da applicare finche' il .md la porta. Il terzo valore,
        non vuoto, dice perche' il registro non si legge: un registro illeggibile non dice che non c'e' niente da
        applicare."""
        f = self.raw / f"correzioni-libere{self.suffisso}.json"
        f_esito = self.raw / f"correzioni-libere-esito{self.suffisso}.json"
        if not f.exists():
            return [], [], ""
        letto = f  # il file che si sta leggendo: e' quello che il terzo valore nomina se non si legge
        try:
            dati = pdf2md.leggi_correzioni(f)
            registrate = dati.get("correzioni", [])
            assert isinstance(registrate, list) and all(isinstance(c, dict) for c in registrate)
            ritirate = pdf2md.libere_ritirate(dati)
            letto = f_esito
            esito = pdf2md.leggi_correzioni(f_esito) if f_esito.exists() else {}
            applicate = set(esito.get("applicate", []))
            non_applicate = [c for c in esito.get("non_applicate", []) if isinstance(c, dict)]
        except (OSError, ValueError, AttributeError, TypeError, AssertionError) as e:
            return [], [], f"{letto.name}: {type(e).__name__}"
        ids = {c.get("id") for c in registrate} - ritirate
        non_applicate = [c for c in non_applicate if c.get("id") in ids]
        viste = applicate | {c.get("id") for c in non_applicate}
        return ([c for c in registrate if c.get("id") in ids and c.get("id") not in viste]
                + [c for c in registrate if c.get("id") in ritirate & applicate], non_applicate, "")

    def stato(self, registro: dict[str, dict]) -> dict:
        """Conteggi per il riepilogo e per la riga di index.md."""
        aperti = [p for p in self.punti if not p.get("esito")]
        visti = [p for p in self.punti if p.get("esito")]
        con_punti_aperti = {p["blocco_md"] for p in aperti if p["blocco_md"] is not None}
        con_punti_visti = {p["blocco_md"] for p in visti if p["blocco_md"] is not None} - con_punti_aperti
        el = [k for k, e in enumerate(self.elementi) if e["tipo"] in self.confrontabili and e["fonti"]]
        figure = sum(1 for e in self.elementi if e["tipo"] == "figura")
        simboli_da_confermare = len(globals()["simboli_da_confermare"](self.righe_simboli, self.suffisso[1:] or "-",
                                                                         getattr(self, "presenti_simboli", None)))
        non_applicate, applicate = [], set()
        f_esito = self.raw / f"correzioni-esito{self.suffisso}.json"
        if f_esito.exists():
            esito_corr = pdf2md.leggi_correzioni(f_esito)
            non_applicate, applicate = esito_corr.get("non_applicate", []), set(esito_corr.get("applicate", []))
        # le correzioni confermate che pdf2md non ha ancora applicato: finche' ci sono, il .md porta un testo che una
        # persona ha chiesto di correggere, e il documento non e' verificato
        f_corr = self.raw / f"correzioni{self.suffisso}.json"
        gia = applicate | {c.get("id") for c in non_applicate}
        dati_corr = pdf2md.leggi_correzioni(f_corr) if f_corr.exists() else {}
        da_applicare = [c for c in dati_corr.get("correzioni", []) if c["id"] not in gia]
        # le correzioni annullate nel registro che il .md porta ancora: pdf2md le ha applicate, e finche' non lo
        # rigenera il .md porta un testo che la persona ha detto sbagliato
        da_togliere = list(dati_corr.get("tolte", []))
        libere_da_applicare, libere_non_applicate, libere_illeggibili = Verifica.correzioni_libere_aperte(self)
        # i nomi vengono dalle righe dei punti di oggi: le righe di punti che non ci sono piu' restano nel
        # registro come storia, con le firme di allora, e la riga dello stato non le riporta
        chi = nomi_di_chi(registro[p["id"]] for p in self.punti if p["id"] in registro)
        # un elemento e' visto da una persona se una persona ha chiuso almeno uno dei suoi punti; gli altri li hanno
        # chiusi i giudici o una regola generale, e la riga dello stato lo dice
        da_persona = {p["blocco_md"] for p in visti if p["blocco_md"] is not None
                      and not chiuso_da_regola((registro.get(p["id"]) or {}).get("chi"))}
        cmp = self.campione(registro)
        s = {"campione": cmp, "data": datetime.date.today().isoformat(), "md_sha256": getattr(self, "md_sha256", None),
             "elementi": len(el),
             "confermati": len([k for k in el if k not in con_punti_aperti and k not in con_punti_visti]),
             "visti": len([k for k in el if k in con_punti_visti and k in da_persona]),
             "chiusi_da_regola": len([k for k in el if k in con_punti_visti and k not in da_persona]), "con_punti_aperti": len(con_punti_aperti),
             "punti_aperti": len(aperti), "punti_visti": len(visti), "figure": figure,
             "simboli_da_confermare": simboli_da_confermare,
             "correzioni_non_applicate": len(non_applicate),
             "correzioni_da_applicare": len(da_applicare),
             "correzioni_libere_non_applicate": len(libere_non_applicate),
             "correzioni_libere_da_applicare": len(libere_da_applicare),
             "chi": chi}
        rapporto = f"_raw/verifica{self.suffisso}.md"
        # la parte dei giudici, quando c'e', va rivista tutta e senza errori, come gli elementi confermati
        giudici_fatti = (cmp.get("giudici_rivisti", 0) == cmp.get("giudici_estratti", 0)
                         and not cmp.get("giudici_errori", 0))
        campione_fatto = cmp["estratti"] and cmp["rivisti"] == cmp["estratti"] and not cmp["errori"] and giudici_fatti
        # gli esiti del registro che il programma non sa applicare: una correzione chiesta che non entra nel .md
        ignoti = getattr(self, "esiti_ignoti", [])
        senza_pagina = getattr(self, "correzioni_senza_pagina", [])
        if (not aperti and not simboli_da_confermare and not non_applicate and not da_applicare and not da_togliere and not ignoti
                and not senza_pagina and not libere_da_applicare and not libere_non_applicate
                and not libere_illeggibili and campione_fatto):
            s["riga"] = (f"verificato il {s['data']}{' da ' + ', '.join(chi) if chi else ''}. "
                         f"{s['elementi']} elementi: {s['confermati']} confermati dalle letture, {s['visti']} visti "
                         f"da una persona, {s['chiusi_da_regola']} chiusi dai giudici o da una regola generale, 0 aperti. "
                         f"Campione: {cmp['rivisti']} elementi confermati rivisti, "
                         + (f"{cmp['corretti']} errori trovati e corretti con una regola generale. "
                            if cmp.get("corretti") else "")
                         + (f"{cmp['corretti_dalla_persona']} errori trovati e corretti dalla persona, in "
                            f"{cmp.get('giri', 1)} giri del campione. " if cmp.get("corretti_dalla_persona") else "")
                         + ("0 errori. " if not cmp.get("corretti") and not cmp.get("corretti_dalla_persona") else "")
                         + ((f"Chiusure dei giudici nel campione: {cmp['giudici_rivisti']} riviste, "
                             + (f"{cmp['giudici_corretti']} errori trovati e corretti con una regola generale. "
                                if cmp.get("giudici_corretti") else "0 errori. ")) if cmp.get("giudici_estratti") else "")
                         + f"Non verificabile: contenuto di {figure} figure ([rapporto]({rapporto}))")
        else:
            da_fare = [f"{len(aperti)} punti da guardare"]
            if simboli_da_confermare:
                da_fare.append(f"{simboli_da_confermare} righe della tabella dei simboli da confermare")
            if non_applicate:
                da_fare.append(f"{len(non_applicate)} correzioni non applicate")
            if da_applicare:
                da_fare.append(f"{len(da_applicare)} correzioni confermate da applicare con --aggiorna")
            if da_togliere:
                da_fare.append(f"{len(da_togliere)} correzioni annullate da togliere dal .md con --aggiorna")
            if libere_illeggibili:
                da_fare.append(f"il registro delle correzioni libere non si legge ({libere_illeggibili})")
            if libere_da_applicare:
                da_fare.append(f"{len(libere_da_applicare)} correzioni libere registrate da applicare con --aggiorna")
            if libere_non_applicate:
                motivi = sorted({c.get("motivo") or "ragione non detta" for c in libere_non_applicate})
                da_fare.append(f"{len(libere_non_applicate)} correzioni libere non applicate ({'; '.join(motivi)})")
            if ignoti:
                da_fare.append(f"{len(ignoti)} righe del registro con un esito da correggere")
            if senza_pagina:
                da_fare.append(f"{len(senza_pagina)} correzioni senza il numero della pagina")
            if cmp["errori"]:
                quali = ", ".join(cmp.get("errori_id", [])[:10])
                da_fare.append(f"{cmp['errori']} errori trovati nel campione (da studiare{': ' + quali if quali else ''})")
            elif cmp["estratti"] and cmp["rivisti"] < cmp["estratti"]:
                da_fare.append(f"campione da rivedere ({cmp['rivisti']} di {cmp['estratti']})")
            elif not cmp["estratti"]:
                da_fare.append("nessun elemento confermato da mettere nel campione di controllo")
            if cmp.get("giudici_errori"):
                quali = ", ".join(cmp.get("giudici_errori_id", [])[:10])
                da_fare.append(f"{cmp['giudici_errori']} errori trovati fra le chiusure dei giudici del campione "
                               f"(da studiare{': ' + quali if quali else ''})")
            elif cmp.get("giudici_rivisti", 0) < cmp.get("giudici_estratti", 0):
                da_fare.append(f"chiusure dei giudici del campione da rivedere "
                               f"({cmp.get('giudici_rivisti', 0)} di {cmp['giudici_estratti']})")
            s["riga"] = f"in corso ({s['data']}): " + ", ".join(da_fare) + f" ([rapporto]({rapporto}))"
        (self.raw / f"stato-verifica{self.suffisso}.json").write_text(
            json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        return s

    def aggiorna_indice(self, riga: str, di_prima: list[str] | None = None) -> str | None:
        """Scrive (o aggiorna) la riga della verifica in index.md, senza toccare il resto: della riga cambia la sola
        coda che la verifica riconosce come sua - una delle righe di stato di prima, di_prima -, e cio' che la riga
        porta dopo resta, perche' l'ha scritto una persona. Una coda che non riconosce si sostituisce, e la riga di
        prima si salva in index-righe-tolte.txt, accanto a index.md, con un avviso. L'etichetta e'
        quella della lingua che index.md usa gia' (etichetta_verifica), e per trovare la riga valgono le
        etichette di ogni lingua. Senza capitolo la riga sta nella testata, prima del primo titolo di sezione:
        nel sommario una riga «- Verification: ...» e' il titolo di un capitolo del documento. Se la riga non
        trova posto, lo dice e restituisce l'avviso, che scrivi() mette nel rapporto per le persone e in
        verifica.json, invece di lasciare in index.md uno stato vecchio senza che nessuno lo veda."""
        f = self.cartella / "index.md"
        if not f.exists():
            return None
        # si legge e si scrive senza tradurre le fini riga: ogni riga tiene la sua, e cambia la sola riga della verifica
        with open(f, encoding="utf-8", newline="") as h:
            testo = h.read()
        # un recinto di codice («```» o «~~~») e' testo citato: le righe dentro non sono la riga della verifica ne' un
        # conflitto, e restano come sono
        recinti: list[str] = []

        def copri(m):
            recinti.append(m.group(0))
            return f"\x00RECINTO{len(recinti) - 1}\x00"
        # (tre o piu' apici inversi o tilde, fino a tre spazi di rientro; il recinto si chiude con una riga degli stessi
        # segni, almeno tanti quanti, e nient'altro)
        # (un recinto mai chiuso vale fino alla fine del file, come in CommonMark; e la riga che apre un recinto di
        # apici inversi non ne porta altri dopo i primi: «```x``` nota» e' codice in linea, non un recinto)
        testo = re.sub(r"^ {0,3}(?:(`{3,})[^`\n]*|(~{3,})[^\n]*)\n.*?(?:^ {0,3}(?:\1`*|\2~*)[ \t\r]*$|\Z)", copri, testo,
                       flags=re.M | re.S)

        def con_cr(m, nuova: str) -> str:
            # la riga sostituita tiene il suo CR, se l'aveva
            return nuova + ("\r" if m.group(0).endswith("\r") else "")
        salvate: list[str] = []
        note = sorted((x for x in (di_prima or []) if x), key=len, reverse=True)

        def coda_nuova(vecchia: str, resto: str, nuova: str) -> str:
            # la coda nuova, con dietro cio' che la persona ha scritto dopo quella di prima; una coda che non e' una
            # delle righe di prima non si sa dove finisca: si sostituisce, e la riga intera si salva
            # (chi chiama senza le righe di prima - None, non una lista vuota - non sa che cosa la riga portava:
            # la coda si sostituisce intera, come una coda della verifica)
            resto = resto.rstrip("\r")
            if di_prima is None:
                return nuova
            for x in note:
                if resto.startswith(x):
                    return nuova + resto[len(x):]
            if resto:
                salvate.append(vecchia.rstrip("\r"))
            return nuova
        etich = etichetta_verifica(testo.replace("\r\n", "\n"), self.md)  # la lingua si legge sulle righe, senza i CR
        # un a capo nella riga - un nome scritto su due righe - la spezzerebbe, e la seconda resterebbe orfana
        riga = " ".join(riga.splitlines())
        if re.search(MARCATORE_CONFLITTO, testo, re.M):
            # un index.md in conflitto si risolve a mano: riscriverlo ne cambierebbe le due parti
            avviso = f"index.md porta i marcatori di un conflitto: resta com'era (lo stato di oggi: {etich}: {riga})"
            print("AVVISO - " + avviso, flush=True)
            return avviso
        altre = 0  # le righe della verifica nella testata oltre la prima
        ver = "|".join(re.escape(x.get("verification", "Verification")) for x in pdf2md.LABELS.values())
        conv = "|".join(re.escape(x["converted"]) for x in pdf2md.LABELS.values())
        # la riga porta il nome di chi ha visto, testo libero: come modello di sostituzione una barra rovescia
        # diventerebbe un gruppo o un errore, e la verifica si fermerebbe a meta'; per questo una funzione
        if self.suffisso:
            nome = self.suffisso[1:]
            patt = re.compile(rf"^(- \[{re.escape(nome)}\.md\]\({re.escape(nome)}\.md\).*?)(?: · (?:{ver}): (.*))?$", re.M)
            testo, n = patt.subn(lambda m: con_cr(m, f"{m.group(1).rstrip(chr(13))} · {etich}: "
                                                    + coda_nuova(m.group(0), m.group(2) or "", riga)), testo, count=1)
        else:
            # la testata finisce al primo titolo di sezione, «## Contents» o «## Sommario»
            s = re.search(r"^## ", testo, re.M)
            testa, coda = (testo[:s.start()], testo[s.start():]) if s else (testo, "")
            # la sola riga dello stato: una riga sotto di lei, anche senza segno iniziale, e' della persona e resta
            # (la riga dello stato e' una riga sola, perche' qui sopra le sue righe si uniscono, e pdf2md a ogni
            # conversione riscrive le righe del programma e tiene quelle della persona)
            patt = re.compile(rf"^- (?:{ver}): (.*)$", re.M)
            altre = max(len(patt.findall(testa)) - 1, 0)
            testa, n = patt.subn(lambda m: con_cr(m, f"- {etich}: " + coda_nuova(m.group(0), m.group(1), riga)), testa, count=1)
            if not n:
                testa, n = re.subn(rf"^(- (?:{conv}): .*)$",
                                   lambda m: con_cr(m, m.group(1).rstrip(chr(13)) + ("\r" if m.group(0).endswith("\r") else "")
                                                    + f"\n- {etich}: {riga}"), testa, count=1, flags=re.M)
            testo = testa + coda
        if not n:
            avviso = (f"index.md non ha la riga dove scrivere lo stato della verifica: resta com'era "
                      f"(lo stato di oggi: {etich}: {riga})")
            print("AVVISO - " + avviso, flush=True)
            return avviso
        for k, r in enumerate(recinti):
            testo = testo.replace(f"\x00RECINTO{k}\x00", r)
        if salvate:
            # prima si salvano, poi si riscrive: in coda al file delle righe tolte, come fa pdf2md
            with open(self.cartella / pdf2md.RIGHE_TOLTE, "a", encoding="utf-8", newline="\n") as h:
                h.write("\n".join(salvate) + "\n")
        with open(f, "w", encoding="utf-8", newline="") as h:
            h.write(testo)
        if salvate:
            avviso = (f"index.md: la riga dello stato della verifica portava una coda che la verifica non riconosce come "
                      f"sua: la riga di prima e' salvata in coda a {pdf2md.RIGHE_TOLTE}, accanto a index.md")
            print("AVVISO - " + avviso, flush=True)
            return avviso
        if altre:
            # una seconda riga dello stato, vecchia, direbbe a chi legge index.md uno stato che non vale piu'
            avviso = (f"index.md porta {altre + 1} righe della verifica nella testata: si aggiorna la prima, e le altre, "
                      f"con uno stato vecchio, vanno tolte a mano")
            print("AVVISO - " + avviso, flush=True)
            return avviso
        return None

    def come_si_lavora(self) -> str:
        """Il paragrafo del rapporto che dice alla persona come dare le risposte: con i programmi che le registrano -
        per una correzione composta dalle letture dei giudici anche il testo giusto, con la rettifica di revisione.py -,
        e per i due casi che nessun programma registra scrivendo nel registro con un editor di testo, non con un
        foglio di calcolo, che cambia da se' i valori che apre; e il comando che annulla una chiusura."""
        return ("Come si lavora: i punti si guardano nel file che `controllo.py prepara` scrive, con i ritagli; "
                "`controllo.py leggi` scrive nel registro le risposte `ok`, che approvano la proposta o dicono che il "
                ".md è giusto, ed elenca le altre; le correzioni composte dalle letture dei giudici si rivedono con "
                f"`revisione.py`, che registra anche il testo giusto quando la correzione proposta è sbagliata. Il "
                f"registro `_raw/registro{self.suffisso}.csv` porta per ogni punto `ok` se il .md è "
                "giusto, `correggi` se la correzione si applica, `originale` se l'errore è già nel PDF. I due casi che "
                "nessun programma registra ancora, `originale` e una correzione diversa dalla proposta di un punto che "
                "`revisione.py` non mostra, stanno nelle "
                "colonne `esito`, `prima`, `dopo` e `chi` del registro (`correggi` vale solo con il `prima`, il testo "
                "del .md da sostituire, e il `dopo`): con un editor di testo, non con un foglio di calcolo, "
                "che aprendo il file riscrive da sé i numeri e le date. Una chiusura sbagliata, dei giudici o di una "
                "persona, non si toglie a mano: si annulla con `revisione.py annulla`. Poi si rilancia la verifica con "
                "`--aggiorna`: applica le correzioni e ricontrolla.")

    def rapporto_sul_registro(self) -> list[str]:
        """Le righe del rapporto su cio' che registro() ha trovato nel file: gli avvisi del suo modulo - una riga
        tornata come un foglio di calcolo riscrive un valore, che vale com'e' e che la persona puo' voler
        riprendere, e una riga con un prima diverso dalla proposta di cui non si sa chi l'ha scritto, che prende la
        proposta e che la persona puo' voler rimettere - e le correzioni scritte da una persona che restano senza
        esito. Le stampa anche, come avvisi."""
        righe = []
        for avviso in getattr(self, "avvisi_registro", []):
            righe += [f"**Registro, da guardare:** {avviso}.", ""]
            print(f"AVVISO - registro: {avviso}", flush=True)
        if getattr(self, "dopo_senza_esito", None):
            tutte = self.dopo_senza_esito
            # (l'elenco si ferma a venti nomi, e il numero dice quante sono: oltre la ventesima nessuna si perde di vista)
            elenco = ", ".join(tutte[:20]) + (f" e altre {len(tutte) - 20}" if len(tutte) > 20 else "")
            primo = getattr(self, "dopo_al_primo_giro", [])
            righe += [f"**{len(tutte)} correzioni scritte nel registro senza un esito**, che restano come sono e non "
                      f"entrano nel .md finché la riga non ha l'esito `correggi`: {elenco}."
                      + (f" Di {len(primo)} non si sa chi le ha scritte, perché il file di confronto del registro manca "
                         f"o non porta la loro riga: si tengono tutte quelle diverse dalla proposta di oggi "
                         f"({', '.join(primo[:20])}{f' e altre {len(primo) - 20}' if len(primo) > 20 else ''})."
                         if primo else ""), ""]
            print(f"AVVISO - correzioni scritte nel registro senza un esito, tenute: {elenco}"
                  + (f" (di {len(primo)} non si sa chi le ha scritte)" if primo else ""), flush=True)
        return righe

    def testa_del_rapporto(self, st: dict, avviso_indice: str | None) -> list[str]:
        """Le righe con cui il rapporto per le persone comincia: lo stato, gli avvisi - gli esiti che il programma
        non riconosce, cio' che registro() ha trovato nel file, le conferme e le correzioni che non si applicano -,
        il riepilogo, e come si lavora. Sta a parte da scrivi() perche' una prova la possa leggere."""
        righe = [f"# Verifica di {self.mappa['file']} ({self.cartella.name})", "",
                 f"Stato: {st['riga'].split(' ([rapporto]')[0]}.", ""]
        if getattr(self, "esiti_ignoti", None):
            elenco = ", ".join(f"{i} («{e}»)" for i, e in self.esiti_ignoti[:20])
            righe += [f"**Esiti che il programma non riconosce**, e i loro punti restano aperti: {elenco}. Gli esiti che "
                      "riconosce sono `ok`, `correggi` (con `prima` e `dopo`) e `originale`.", ""]
            print(f"AVVISO - esiti che il programma non riconosce: {elenco}", flush=True)
        righe += Verifica.rapporto_sul_registro(self)
        ignote = [r for r in simboli_da_confermare(getattr(self, "righe_simboli", {}), self.suffisso[1:] or "-",
                                                     getattr(self, "presenti_simboli", None))
                  if conferma_simbolo(r) == "ignota"]
        if ignote:
            elenco = ", ".join(f"{r.get('font', '')} {r.get('codice', '')} («{(r.get('conferma') or '').strip()}»)"
                               for r in ignote[:20])
            righe += [f"**Conferme della tabella dei simboli che il programma non riconosce**, e le righe restano da "
                      f"confermare: {elenco}. Nella colonna `conferma` si scrive `si`, `no` oppure il carattere giusto.", ""]
            print(f"AVVISO - conferme della tabella dei simboli che il programma non riconosce: {elenco}", flush=True)
        if getattr(self, "correzioni_senza_pagina", None):
            elenco = ", ".join(self.correzioni_senza_pagina[:20])
            righe += [f"**Correzioni senza il numero della pagina**, che pdf2md non sa dove applicare: {elenco}. Alle loro "
                      "righe del registro manca il numero della pagina del PDF, nella colonna `pagina`.", ""]
            print(f"AVVISO - correzioni senza il numero della pagina: {elenco}", flush=True)
        if avviso_indice:
            # senza il collegamento al rapporto, che letto da qui porterebbe a _raw/_raw/
            # (fuori dalla f-string: una barra rovescia dentro le sue graffe Python l'ammette solo dalla 3.12)
            avviso = re.sub(r" \(\[rapporto\]\([^)]*\)\)", "", avviso_indice)
            righe += [f"**Avviso:** {avviso}.", ""]
        righe += ["## Riepilogo", "",
                 "| | Quanti |", "|---|---|",
                 f"| Elementi del .md controllati (paragrafi, titoli, didascalie, formule, tabelle) | {st['elementi']} |",
                 f"| Confermati dalle letture (nessuna differenza) | {st['confermati']} |",
                 f"| Con punti da guardare | {st['con_punti_aperti']} |",
                 f"| Visti da una persona | {st['visti']} |",
                 f"| Chiusi dai giudici o da una regola generale | {st.get('chiusi_da_regola', 0)} |",
                 f"| Non verificabili: figure (solo didascalia e numero) | {st['figure']} |",
                 f"| Punti da guardare | {st['punti_aperti']} |",
                 f"| Righe della tabella dei simboli da confermare | {st['simboli_da_confermare']} |",
                 f"| Campione di controllo: rivisti / estratti ([campione](campione{self.suffisso}.md)) | "
                 f"{st['campione']['rivisti']} / {st['campione']['estratti']} |",
                 f"| Campione di controllo, chiusure dei giudici: riviste / estratte | "
                 f"{st['campione'].get('giudici_rivisti', 0)} / {st['campione'].get('giudici_estratti', 0)} |", "",
                 Verifica.come_si_lavora(self), ""]
        return righe

    def unisci_punti(self):
        """Due punti con la stessa correzione nello stesso blocco sono lo stesso problema visto due volte (per
        esempio "DT=DX": lettere diverse e segno diverso): ne resta uno, con tutte le note, e l'identificativo di ogni
        punto si calcola dopo, dalla nota unita. Quale identificativo esce lo decide il registro, perche' su quello
        la persona ha deciso: se il registro porta il punto unito, si unisce come prima; se non lo porta e porta
        qualcuno dei punti presi da soli, quelli restano da soli, con le loro righe, e gli altri si uniscono fra
        loro. Unito, un punto che il registro conosce prenderebbe un identificativo nuovo, e la decisione della
        persona resterebbe alla storia, con il punto aperto di nuovo: e' cio' che succede quando le proposte di due
        punti diventano uguali perche' il programma le scrive meglio. Due casi il registro non li riconosce, perche'
        quali punti hanno fatto un punto unito non e' scritto da nessuna parte: i punti di un punto unito che tornano
        ad avere proposte diverse, e un punto nuovo che entra in un gruppo gia' unito, o due punti uniti che si
        fondono; in tutti e due il punto unito prende un identificativo nuovo, e la decisione resta alla storia."""
        noti = self.identificativi_nel_registro()
        gruppi: dict[tuple, list[dict]] = {}
        for p in self.punti:
            prop = p.get("proposta")
            if prop:
                gruppi.setdefault((p["blocco_md"], prop["prima"], prop["dopo"]), []).append(p)
        da_soli: set[int] = set()
        for g in gruppi.values():
            if len(g) < 2:
                continue
            unito = dict(g[0], nota="; ".join(p["nota"] for p in g))
            if self.id_punto(unito) in noti:
                continue
            da_soli |= {id(p) for p in g if self.id_punto(p) in noti}
        uniti: dict[tuple, dict] = {}
        punti = []
        for p in self.punti:
            prop = p.get("proposta")
            chiave = (p["blocco_md"], prop["prima"], prop["dopo"]) if prop and id(p) not in da_soli else None
            if chiave and chiave in uniti:
                uniti[chiave]["nota"] += "; " + p["nota"]
                continue
            if chiave:
                uniti[chiave] = p
            punti.append(p)
        self.punti = punti
        for p in self.punti:
            p["id"] = self.id_punto(p)

    def scrivi(self):
        self.unisci_punti()
        # punti per le correzioni confermate che pdf2md non ha potuto applicare
        f_esito = self.raw / f"correzioni-esito{self.suffisso}.json"
        if f_esito.exists():
            for c in pdf2md.leggi_correzioni(f_esito).get("non_applicate", []):
                pt = {"tipo": "correzione non applicata", "pagina": c.get("pagina", 1), "bbox": None,
                      "riga_md": None, "blocco_md": None, "pdf": c.get("dopo", ""), "md": c.get("prima", ""),
                      "c": "", "nota": "il testo da correggere non si trova piu' nel .md (rigenerato?): "
                                       "va rivista la correzione " + c.get("id", ""), "proposta": None}
                pt["id"] = self.id_punto(pt)
                self.punti.append(pt)
        self.punti.sort(key=lambda p: (p["pagina"], p["riga_md"] or 0))
        self.ritagli()
        reg = self.registro()
        aggiunte = self.correzioni(reg)
        # (lo stato di prima si legge prima che stato() lo riscriva: e' la coda che la verifica riconosce come sua in
        # index.md, e cio' che la riga porta dopo di lei e' della persona)
        di_prima = pdf2md.righe_di_stato(self.raw, self.suffisso)
        st = self.stato(reg)
        avviso_indice = self.aggiorna_indice(st["riga"], di_prima)
        per_tipo = collections.Counter(p["tipo"] for p in self.punti)
        esito = {"documento": self.cartella.name, "file": self.mappa["file"],
                 "pagine": [p + 1 for p in self.mappa["pagine"]], "stato": st, "avviso_indice": avviso_indice,
                 "conteggi": dict(self.stat),
                 "punti_per_tipo": dict(per_tipo), "comandi_latex_non_riconosciuti": dict(self.ignoti),
                 "punti": self.punti, "indizi_simboli": self.indizi}
        (self.raw / f"verifica{self.suffisso}.json").write_text(
            json.dumps(esito, ensure_ascii=False, indent=1), encoding="utf-8")
        righe = self.testa_del_rapporto(st, avviso_indice)
        righe += ["| Tipo di punto | Quanti |", "|---|---|"]
        righe += [f"| {k} | {v} |" for k, v in per_tipo.most_common()]
        if aggiunte:
            righe += ["", f"Nuove correzioni confermate, da applicare con `--aggiorna`: {len(aggiunte)}."]
        righe += ["", "## Conteggi del controllo", "", "| Conteggio | Valore |", "|---|---|"]
        righe += [f"| {k} | {v} |" for k, v in sorted(self.stat.items())]
        if self.ignoti:
            righe += ["", "Comandi LaTeX non riconosciuti dal controllo: " +
                      ", ".join(f"`\\{k}` ({v})" for k, v in self.ignoti.most_common())]
        if self.righe_simboli:
            righe += ["", "## Tabella dei simboli", "",
                      "Caratteri che nel PDF sono scritti con un codice diverso da quello stampato. "
                      "Le righe «proposta» sono già applicate al confronto, ma vanno confermate da una persona: "
                      "nel file `_raw/simboli.csv` scrivere `si` nella colonna `conferma` (oppure `no`, "
                      "oppure il carattere giusto; `si`, `sì`, `s`, `x`, `ok` e `yes` valgono come sì, `no` e `non` "
                      "come no, maiuscoli o minuscoli e anche con un punto, e non si possono scrivere come carattere; "
                      "una parola di quattro o più lettere, o una risposta con il «?», non è un carattere, e la riga "
                      "resta da confermare) e il proprio nome nella colonna `chi`. Una riga confermata "
                      "conferma anche tutte le correzioni del testo che vengono solo da lei. "
                      "Le righe «segno incerto» (pezzi di parentesi grandi e simili) non toccano lettere, "
                      "cifre o segni e non vanno confermate. In un libro, dove la persona ha rifiutato in questo "
                      "capitolo l'esempio di un simbolo confermato in un altro, la colonna «Vale» porta il simbolo "
                      "che ha scritto per questo capitolo, o «?» finché non lo scrive, e la colonna «Conferma» lo "
                      "dice; il valore confermato altrove qui non si applica. Il simbolo di un capitolo si scrive "
                      "nella pagina del controllo di quel capitolo, alla domanda «che simbolo è»: non nella colonna "
                      "`conferma`, che dà il valore degli altri capitoli e non cambia quello di questo.", "",
                      "| Font | Nel PDF | Vale | Stato | Conferma | Quante volte | Seconda lettura (C) | Lettura B (formule) |",
                      "|---|---|---|---|---|---|---|---|"]
            qui = self.suffisso[1:] or "-"
            for r in sorted(self.righe_simboli.values(), key=lambda r: -numero(r.get("occorrenze"))):
                car = r["carattere"] or r["codice"]
                vale, conferma = nel_rapporto(r, qui)
                righe.append(f"| {r['font']} | `{car}` {r['codice']} | `{vale or '?'}` | {r['stato']} | "
                             f"{conferma} | {r['occorrenze']} | {r['letture_C'] or '—'} | "
                             f"{r['letture_B'] or '—'} |")
        def cod(s: str) -> str:
            s = re.sub(r"\s+", " ", s or "").replace("`", "'")
            return f"`{s}`" if s.strip() else "(niente)"

        righe += ["", "## Punti da guardare", ""]
        for n, p in enumerate(self.punti, 1):
            riga = f", riga {p['riga_md']} del .md" if p["riga_md"] else ""
            stato = f" — esito: **{p['esito']}**" if p.get("esito") else ""
            righe += [f"### {n}. {p['tipo']}, pagina {p['pagina']}{riga} · `{p['id']}`{stato}", ""]
            if p.get("ritaglio"):
                righe += [f"![pagina {p['pagina']}]({p['ritaglio']})", ""]
            righe += [f"- PDF (A): {cod(p['pdf'])}", f"- .md (B): {cod(p['md'])}"]
            if p.get("c"):
                righe.append(f"- seconda lettura (C): {cod(p['c'])}")
            righe.append(f"- {p['nota']}")
            prop = p.get("proposta")
            if prop:
                da = " (viene solo dalla tabella dei simboli)" if prop.get("origine") == "simboli" else ""
                righe.append(f"- correzione proposta{da}: {cod(prop['prima'])} → {cod(prop['dopo'])}")
            righe.append("")
        (self.raw / f"verifica{self.suffisso}.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
        print(f"{self.cartella.name} {self.mappa['file']}: {len(self.punti)} punti  {dict(per_tipo)}")
        print(f"   stato: {st['riga']}")
        for k, v in sorted(self.stat.items()):
            print(f"   {k}: {v}")
        if self.ignoti:
            print("   comandi LaTeX non riconosciuti:", dict(self.ignoti))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Verifica del .md contro il PDF originale")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--nome", help="nome del capitolo, come in pdf2md.py")
    ap.add_argument("--riga", type=int, help="per le prove: mostra il confronto del blocco a questa riga del .md")
    ap.add_argument("--aggiorna", action="store_true",
                    help="dopo la verifica rigenera il .md con le correzioni confermate (pdf2md.py) e verifica di nuovo")
    a = ap.parse_args()
    pdf = a.pdf.resolve()
    v = Verifica(pdf, a.nome)
    if a.riga:
        v.solo_riga = a.riga
        v.esegui()
    else:
        v.esegui()
        v.scrivi()
        if a.aggiorna:
            import subprocess
            from lettura_c import intervalli
            cmd = [sys.executable, "-I", "-B", str(Path(__file__).resolve().parent / "pdf2md.py"), str(pdf)]
            if a.nome:
                cmd += ["--pagine", intervalli(v.mappa["pagine"]), "--nome", a.nome]
            print("Rigenero il .md con le correzioni confermate:", " ".join(cmd), flush=True)
            subprocess.run(cmd, check=True)
            v = Verifica(pdf, a.nome)
            v.esegui()
            v.scrivi()

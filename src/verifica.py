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
      i numeri di pagina e d'apertura di capitolo, il testo invisibile sulla pagina, una filigrana, il testo che l'immagine salvata
      di una figura mostra, e le zone che MinerU scarta quando si ripetono in due pagine a meno delle cifre o sono numeri. Dove il PDF non ha
      caratteri uno scarto non si dice: una legenda che e' un'immagine, letta come un piede, puo' mancare in silenzio;
    - un disegno della pagina che nessuna immagine del .md mostra e' un punto da guardare, e cosi' una figura che la lettura aveva
      saltato e pdf2md.py ha aggiunto, o che resta divisa in piu' immagini, una scritta del disegno che l'immagine salvata non
      mostra per intero, un'immagine che taglia quella del PDF, un pannello che puo' essere della figura accanto, un'immagine senza nome che ha
      una didascalia, piu' immagini che didascalie con lo stesso nome, un'immagine fuori dal suo posto o in mezzo a un capoverso che le gira intorno, e una
      didascalia che porta un testo della pagina (figure.py dice quali figure ha una pagina);
    - un testo che continua un paragrafo, quando sulla pagina quello che gli sta subito sopra e' rimasto a meta', e' un punto: la lettura puo' aver
      scambiato due pezzi di due colonne. Lo e' un testo che comincia a meta' di una frase, e che prima di se' non ha il suo inizio. E lo e' un testo che la lettura dice seguito di un altro, quando in mezzo c'e' una didascalia data come testo,
      o comincia lui come una didascalia, e la conversione non sa di chi e' (pdf2md.py);
    - un testo che la lettura aveva lasciato fuori, e che una persona ha fatto scrivere nel .md, si confronta con il PDF come ogni
      altro: la mappa dice da quale riquadro della pagina viene (riscrivi.py);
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
      correzioni confermate o, da quando la persona ha cominciato il controllo e il .md e' la fonte (riscrivi.py), le
      porta nei suoi paragrafi senza rigenerarlo; e a ogni giro completo, con o senza --aggiorna (non con --riga, che serve alle
      prove), riscrive la riga della verifica in index.md, che sta accanto al .md, fuori da _raw, se
      index.md c'e' e ha il posto per quella riga, e se non l'ha lo dice;
    - un documento verificato resta verificato finche' il suo testo e' quello: cio' che una verifica lanciata dopo ci trova lo stato e
      index.md lo dicono accanto a «verificato il …», e non al suo posto. Torna in corso se lo riapre la persona, che ritira una risposta, ne
      cambia il testo o chiede di riguardarlo: per lei i programmi lanciano la verifica con --riapri;
    - nessuna regola scritta per un singolo PDF.

"Caratteri forti" sono lettere e cifre (comprese le lettere greche) e il punto o la virgola
tra due cifre. Tutti gli altri segni sono "deboli": nel testo del PDF sono spesso codificati
male, quindi si controllano a parte, con la tabella dei simboli. A parte si confrontano anche i segni che cambiano il
significato, come «=», «%», «°» e il meno, gli apici e i pedici delle formule, e nel testo la punteggiatura, nell'ordine: un segno fra
«. , ; : ( ) [ ] ? !» perso, cambiato o in piu' apre un punto «punteggiatura». La percentuale, il grado, un meno che nel testo passa da un
numero a un altro, nel testo la barra fra due cifre, due lettere sole o due unita' di misura che il programma conosce (UNITA), «3/4», «C/C₀», «kg/m³», il punto in mezzo fra due
cifre, la tilde davanti a un numero, il primo e il secondo, e ogni segno di una cella si dicono solo dove la pagina e' chiara: il carattere del PDF e' proprio quel segno, o li' la
pagina non ha niente, ne' un carattere ne' dell'inchiostro; un codice che non dice quale segno e', o un sosia del grado, «o» o «"», non smentisce
il .md. La barra fra due parole, «and/or», non si confronta, ne' un punto in mezzo che ha solo il .md;
e la barra, il punto in mezzo, la tilde e i primi non si confrontano dove la pagina va a capo, ne' fra una lettera e una formula, «T′ 10²». I segni di una formula in linea si contano, e non si collocano: lo strato
di testo li scrive anche dopo le lettere; ma il meno di un esponente, che la pagina stampa in alto accanto a lui, deve stare sul suo, «10⁻³ to 10²» e non «10³ to 10⁻²». Dentro
una formula sola gli esponenti si confrontano senza il loro ordine: due con le stesse cifre che si scambiano il meno, «10⁻³–10³», non si vedono, ne' uno scambio in una formula con un carattere che non dice quale segno e'. Il meno che nel testo passa da un
numero a un altro si vede se gli altri segni del capoverso tornano. L'altezza di un carattere la dice la pagina: un indice
grande quasi come le lettere, stampato dove il .md lo mette, non e' una differenza, e un trattino stampato in apice, «Cl–», e' il
meno dell'apice nel .md; nel testo una cifra che la pagina stampa in linea attaccata a un'altra, «103», e il .md alza, «10³», si dice se l'inchiostro lo conferma; un numero
che il .md alza tutto intero no. Fra le stesse due lettere un trattino e un meno sono lo stesso segno, «metal−organic», «SP−1», «a − b»; se la pagina ha un trattino, e non un meno,
e il .md niente, conta solo fra due lettere attaccate, «hot-wire», davanti a un numero staccato, «-5», e fra due cifre, «10–20», nel testo e nelle celle di una
tabella, anche a cavallo di due righe: se lo porta uno solo dei due, il numero e' un altro. Di una tabella si confronta quella che il .md porta, cella per cella, nella forma che la lettura le dava.
Di ogni cella contano anche i segni che cambiano il significato e le parentesi, che mancano se mancano nel conto di tutta la tabella; di una
che una persona ha cambiato contano tutti, e se la pagina non la lascia confrontare lo si dice.
Non contano gli spazi intorno a un segno, i segni dentro una formula,
le virgolette e gli apostrofi; un segno al bordo di una formula conta come fuori dalla formula, da tutte e due le
parti, cosi' il punto perso dopo una formula si vede. Le parentesi di una formula in linea si contano tutte, e dentro la formula
devono stare fra le stesse lettere: una che manca, o che sta altrove, apre un punto; quella che il PDF compone con dei pezzi, o disegna
senza scriverla, conta come scritta. Un segno solo fra «. , ; :» perso subito dopo una formula in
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
Allo stesso modo una regola fissa scrive «f» al posto di «ƒ» (U+0192), nel testo, nelle tabelle e nelle formule, fuori
dal codice, dai commenti e dagli indirizzi: in un testo scientifico la «ƒ» e' la lettura di una f corsiva, che il PDF
disegna e che il suo strato di testo porta come «f». Il confronto le dice uguali; il punto «f con l'uncino» nasce con
la correzione, il registro lo chiude con il nome della regola fissa, e la «f» entra nel .md per la stessa via.
Di una tabella che il .md porta nella forma di una regola di prima si dicono le righe di dati rimaste fra i nomi delle colonne, e la cella
che l'intestazione ha perso perche' ne aveva una uguale sopra: il conto dei caratteri della tabella non le vede.
"""

import argparse
import bisect
import collections
import csv
import ctypes
import datetime
import difflib
import functools
import hashlib
import html as html_mod
import io
import itertools
import json
import math
import os
import re
import sys
import types
import unicodedata
from pathlib import Path

import random

import pypdfium2 as pdfium
import pypdfium2.raw as raw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import certificato  # noqa: E402  (la riga con cui un documento e' stato chiuso)
import figure  # noqa: E402  (che cosa le immagini salvate mostrano della pagina, e che cosa no)
import pdf2md  # noqa: E402  (stesse regole di pdf2md.py: tabelle e fasce di margine)
import persona  # noqa: E402  (il registro si legge e si scrive da li')
import riscrivi  # noqa: E402  (i punti che la persona ha visto approvando un testo)
import sosia  # noqa: E402  (che cosa dice quale sia, fra due segni che a occhio si confondono)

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


def carattere_del_pdf(testo_pdf, n: int) -> str:
    """Il carattere n dello strato di testo di una pagina. Una lettera matematica, U+1D400-U+1D7FF, e' la lettera che e', e il corsivo
    «𝑥» vale «x». Dove una lettera del sistema ha 16 bit, la libreria rende un carattere fuori dai primi 65.536 in due meta' di una
    coppia surrogata, con lo stesso riquadro: la prima e' il carattere intero, e la seconda niente. Una meta' rimasta sola non e' un
    carattere, e nessun file la puo' portare: e' «\ufffd», come un carattere che non si legge."""
    u = raw.FPDFText_GetUnicode(testo_pdf, n)
    if 0xDC00 <= u <= 0xDFFF and n and 0xD800 <= raw.FPDFText_GetUnicode(testo_pdf, n - 1) <= 0xDBFF:
        return ""
    if 0xD800 <= u <= 0xDFFF:
        altra = raw.FPDFText_GetUnicode(testo_pdf, n + 1)
        u = 0x10000 + ((u - 0xD800) << 10) + altra - 0xDC00 if u <= 0xDBFF and 0xDC00 <= altra <= 0xDFFF else 0xFFFD
    return unicodedata.normalize("NFKC", chr(u)) if 0x1D400 <= u <= 0x1D7FF else chr(u)


# un «º» dopo una cifra, o prima della lettera di una scala, e' il segno del grado, «25 ºC»: quello di «nº» e' una «o»
GRADO = re.compile(r"(?<=\d)º|(?<=\d )º|º(?= ?[CFK]\b)")


def forti_di(testo: str) -> list[tuple[str, int]]:
    """Caratteri forti di un testo, ciascuno con la posizione nel testo d'origine.
    Punto e virgola contano solo se stanno attaccati tra due cifre."""
    out = []
    n = len(testo)
    if "º" in testo:
        testo = GRADO.sub("°", testo)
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
MENO_IN_CELLA = MENO | set("‑\u00ad")   # e i codici che lo strato di testo da' al trattino che non va a capo, e a quello di sillabazione
MENO_ANCHE_SU = MENO | set("⁻")
# i segni che di certo non sono un meno: uno che non e' fra questi, come un carattere senza codice, puo' esserlo
SEGNI_CHIARI = set("()[]{}.,;:/+=×·*'′″°\u2044±%<>≤≥≈~∼÷|&§†‡\"“”‘’•√∂∆∇→←↔⇌∞∝∑∏∫∈⋅∙≠≡")
# altri segni che cambiano un numero, un'unita' o un simbolo: di ognuno come lo si puo' scrivere, e che cos'altro il .md puo' avere li' con lo stesso senso, o che un altro confronto gia' dice
ALTRI_SEGNI = {"/": ("/∕⁄", ""), "·": ("·⋅∙", "•×*∗.,"), "~": ("~∼˜", "≈−-–‐‑—")}
# quanti primi vale un segno: il primo e il secondo, e cio' con cui li si scrive, un apostrofo e le virgolette
PRIMI, COME_PRIMI = {"′": 1, "″": 2, "‴": 3}, dict.fromkeys("'’‘`´ʹ", 1) | dict.fromkeys("\"”“ʺ", 2)
IN_ALTRI_SEGNI = {*"".join(modi for modi, _ in ALTRI_SEGNI.values()), *PRIMI}
# un'unita' di misura, con il suo prefisso o senza: fra due unita' una barra conta, «kg/m³». E' una barra fra due simboli anche quella fra due lettere sole, «C/C₀», e non quella
# fra due parole, «and/or»
UNITA = re.compile(r"[pnµμmcdhkMGT]?(?:mol|cal|bar|rad|Wh|Ah|Pa|Hz|eV|eq|[gmsWJNKLlVACFTSMΩΩ])|h|hr|min|t|day|days|yr|atm|ppm|ppb|wt|vol|lb|lbs|ft|Nm|cP|Da|kDa|U|IU")
# in coda e in testa a un tratto del .md, le lettere di un'unita' o di un simbolo, senza l'esponente e l'indice
_LETTERA = r"[^\W\d_⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]"
SIMBOLO_IN_CODA, SIMBOLO_IN_TESTA = re.compile(rf"({_LETTERA}+)[⁻⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]*$"), re.compile(rf"({_LETTERA}+)")
# i segni di un intervallo o di un identificativo fra due cifre, «10–20», «1234-5678», e la tilde con cui una lettura scrive il primo
TRATTINO_FRA_CIFRE = re.compile("[-‐‑‒–—―−⁻₋~∼\u00ad]")
SEGNI_SCRITTI = {"⁻": "−", "₋": "−", "⁺": "+", "₊": "+", "⁼": "=", "₌": "="}
SCRITTI_PIATTI = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎", "0123456789+−=()0123456789+−=()")
# una cifra che e' gia' un apice o un pedice dice da se' la sua altezza: sulla pagina il carattere sta alla riga degli altri, ed e' grande come loro
ALTEZZA_SCRITTA = dict.fromkeys("⁰¹²³⁴⁵⁶⁷⁸⁹", "sup") | dict.fromkeys("₀₁₂₃₄₅₆₇₈₉", "sub")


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


def posti_dei_soli(tratto: str, altro: str, soli: str) -> list[int]:
    """Dove stanno nel tratto del PDF i caratteri che l'altro testo non ha: soli li dice senza l'ordine, perche' dentro
    una formula conta solo quali sono. Le tre prove, in ordine: tolti quelli che l'allineamento non ritrova, il resto si legge
    nell'altro testo nello stesso ordine («12x1y2» contro «12xy»: gli indici, e non il coefficiente); se no, quelli che
    mancano stanno di fila in un posto solo, e sono almeno tre («41,42», due rimandi, accanto a un esponente «1/2» che
    porta le stesse cifre); se no, i soli che nel tratto ci sono tante volte quante ne mancano. Un carattere che resta in
    dubbio non si indica."""
    n = len(soli)
    if not n:
        return []
    quanti = collections.Counter(soli)
    trovati = []
    for op, i1, i2, _, _ in difflib.SequenceMatcher(None, tratto, altro, autojunk=False).get_opcodes():
        if op in ("delete", "replace"):
            for i in range(i1, i2):
                if quanti[tratto[i]] > 0:
                    quanti[tratto[i]] -= 1
                    trovati.append(i)
    if not any(quanti.values()):
        resto = iter(altro)
        in_ordine = all(ch in resto for i, ch in enumerate(tratto) if i not in trovati)
        # due uguali accanto, uno tolto e uno no: quale manchi non si sa
        gemelli = any(0 <= j < len(tratto) and j not in trovati and tratto[j] == tratto[i]
                      for i in trovati for j in (i - 1, i + 1))
        if in_ordine and not gemelli:
            return sorted(trovati)
    quanti = collections.Counter(soli)
    fila = [i for i in range(len(tratto) - n + 1) if collections.Counter(tratto[i:i + n]) == quanti] if n >= 3 else []
    if len(fila) == 1:
        return list(range(fila[0], fila[0] + n))
    return [i for i, ch in enumerate(tratto) if ch in quanti and tratto.count(ch) == quanti[ch]]


# il segno che prende un pezzo di una parentesi alta, e il vuoto, in corpi, che fra due pezzi non c'e': nelle fonti misurate
# i pezzi si toccano entro 0,055 corpi, e due righe di testo ne distano almeno 0,08
PEZZO = "\N{LEFT PARENTHESIS EXTENSION}"
VUOTO_FRA_PEZZI = 0.06


# i pezzi - testa, corpo e piede - di una tonda e di una quadra alta, con il loro codice Unicode e con quello privato che il font
# Symbol gli da', e la parentesi che compongono
PEZZI_DI_PARENTESI = {c: x for x, pezzi in {"(": "\u239b\u239c\u239d\uf8eb\uf8ec\uf8ed", ")": "\u239e\u239f\u23a0\uf8f6\uf8f7\uf8f8",
                                            "[": "\u23a1\u23a2\u23a3\uf8ee\uf8ef\uf8f0", "]": "\u23a4\u23a5\u23a6\uf8f9\uf8fa\uf8fb"
                                            }.items() for c in pezzi}


def parentesi_del_tracciato(punti: list[tuple[float, float, bool]]) -> str:
    """«(» o «)» se un tracciato e' il contorno di una parentesi tonda, "" se no: curvo, stretto e alto, con tutta la pancia in una
    meta' della larghezza e i due capi nell'altra. Non lo sono una quadra, una barra, una graffa, che ha il gambo a mezzo. Di ogni
    punto l'ascissa, l'ordinata e se e' di una curva."""
    x0, y0 = min(x for x, _, _ in punti), min(y for _, y, _ in punti)
    largo, alto = max(x for x, _, _ in punti) - x0, max(y for _, y, _ in punti) - y0
    if sum(curva for _, _, curva in punti) < 4 or not 0 < 2 * largo <= alto:
        return ""
    dove = [((x - x0) / largo, (y - y0) / alto) for x, y, _ in punti]
    pancia, capi = [x for x, y in dove if 0.25 < y < 0.75], [x for x, y in dove if not 0.1 < y < 0.9]
    capi = sum(capi) / len(capi)
    return "(" if pancia and max(pancia) < 0.5 and capi > 0.6 else ")" if pancia and min(pancia) > 0.5 and capi < 0.4 else ""


def in_orizzontale(a: float, b: float, d: float) -> bool:
    """La matrice di un carattere lo scrive da sinistra a destra, dritto? L'inclinazione di un corsivo sta in c, che non conta."""
    return a > 0 and d > 0 and abs(b) <= 0.05 * a


# da quante lettere e cifre un tratto del PDF che nel .md non c'e' e' un testo che manca, e non una lettera persa
TESTO_CHE_MANCA = 6


class Pagina:
    """Caratteri di una pagina del PDF: testo, centro (frazioni, origine in alto a sinistra), font."""

    def __init__(self, doc, pidx: int):
        pg = doc[pidx]
        self.w, self.h = pg.get_size()
        self.ruotata = pg.get_rotation() != 0
        # le posizioni dei caratteri partono dall'angolo del foglio intero; la pagina visibile
        # (quella che MinerU ha letto) puo' essere un ritaglio spostato
        x_or, y_or, _, _ = pg.get_bbox()
        self.y_or = y_or
        tp = pg.get_textpage()
        n = tp.count_chars()
        buf = ctypes.create_string_buffer(256)
        flags = ctypes.c_int()
        self.ch: list[str] = []
        self.numero: list[int] = []    # il numero che il carattere ha per la libreria, che ne conta due per ogni coppia surrogata
        self.cx: list[float] = []
        self.cy: list[float] = []
        self.font: list[str] = []
        self.err: list[bool] = []
        self.x0: list[float] = []   # bordo sinistro e destro del carattere (frazioni della pagina)
        self.x1: list[float] = []
        self.alt: list[float] = []  # altezza della riga (frazione dell'altezza della pagina)
        self.taglia: list[float] = []  # grandezza vera del carattere, in punti
        self.base: list[float] = []    # linea di base del carattere, in punti (cresce verso l'alto)
        self.dritto: list[bool] = []   # scritto in orizzontale, da sinistra a destra
        # il centro e l'altezza dell'inchiostro, in frazioni della pagina, dei soli caratteri la cui scatola larga non e' credibile:
        # un font di simboli la dichiara alta piu' righe, o spostata; un font di parentesi grandi ha l'origine in cima al disegno
        self.inchiostro: dict[int, tuple[float, float]] = {}
        self.orx: list[float] = []     # origine orizzontale del carattere, in punti (serve per il testo di traverso)
        matrice = raw.FS_MATRIX()
        ox, oy = ctypes.c_double(), ctypes.c_double()
        for i in range(n):
            c = carattere_del_pdf(tp, i)
            if not c:
                continue
            # scatola "larga": alta quanto la riga intera, cosi' un punto o una virgola
            # (che stanno sulla linea di base) cadono nella stessa zona delle lettere vicine
            l, b, r, t = tp.get_charbox(i, loose=True)
            k = raw.FPDFText_GetFontInfo(tp, i, buf, 256, ctypes.byref(flags))
            self.ch.append(c)
            self.numero.append(i)
            self.cx.append(((l + r) / 2 - x_or) / self.w)
            self.cy.append(1 - ((b + t) / 2 - y_or) / self.h)
            self.x0.append((l - x_or) / self.w)
            self.x1.append((r - x_or) / self.w)
            self.alt.append((t - b) / self.h)
            # la grandezza scritta nel PDF va moltiplicata per la scala della matrice del testo
            raw.FPDFText_GetMatrix(tp, i, ctypes.byref(matrice))
            self.taglia.append(raw.FPDFText_GetFontSize(tp, i) * math.hypot(matrice.c, matrice.d))
            # scritto in orizzontale: una scritta di traverso sul margine ha le lettere una sopra l'altra. Un corsivo fatto
            # inclinando le lettere e' orizzontale anche lui: l'inclinazione sta in c, e la riga la dicono a e b
            self.dritto.append(in_orizzontale(matrice.a, matrice.b, matrice.d))
            raw.FPDFText_GetCharOrigin(tp, i, ctypes.byref(ox), ctypes.byref(oy))
            self.base.append(oy.value)
            self.orx.append(ox.value)
            corpo = self.taglia[-1]
            if corpo > 0 and self.dritto[-1] and (t - b > 1.8 * corpo or not 0.1 <= ((b + t) / 2 - oy.value) / corpo <= 0.7):
                _, giu, _, su = tp.get_charbox(i, loose=False)
                if su > giu:
                    self.inchiostro[len(self.ch) - 1] = (1 - ((giu + su) / 2 - y_or) / self.h, (su - giu) / self.h)
            self.font.append(buf.raw[: max(k - 1, 0)].decode("utf-8", "replace") if k > 0 else "")
            self.err.append(bool(raw.FPDFText_HasUnicodeMapError(tp, i)))
        # Una lettera matematica (U+1D400-U+1D7FF: la beta grassetta corsiva e' U+1D737) arriva dal PDF con la
        # cifra davanti tagliata: U+D737, che e' una sillaba coreana. Se sta da sola in mezzo a testo non
        # coreano (le sillabe vere stanno in fila), si rimette la cifra e si legge la lettera
        for i in range(len(self.ch)):
            if 0xD400 <= ord(self.ch[i]) <= 0xD7FF:
                vicini = [self.ch[j] for j in (i - 1, i + 1) if 0 <= j < len(self.ch) and not self.ch[j].isspace()]
                intera = unicodedata.normalize("NFKC", chr(ord(self.ch[i]) + 0x10000))
                if not any(coreano(v) for v in vicini) and len(intera) == 1 and intera != chr(ord(self.ch[i]) + 0x10000):
                    self.ch[i] = intera
        # i pezzi di una parentesi alta prendono il segno di un pezzo di parentesi, che nessun confronto conta: letti come
        # lettere aprirebbero un punto dove il .md e' giusto. Una barra alta resta una barra sola, la prima
        self.segna_i_pezzi(self.pezzi_di_delimitatore(tp))
        self.originale = list(self.ch)  # come li dice il PDF, prima della tabella dei simboli
        self.tradotti: set[int] = set()
        self.refusi_l = self.l_nei_numeri()
        self.legature = self.sciogli_legature()
        self.l_come_uno()

    @functools.cached_property
    def filigrana(self) -> set[int]:
        """I caratteri di una filigrana, che nessun confronto conta, e il rapporto dice quanti sono: non e' testo della pagina. La misura e'
        quella con cui figure.py la lascia fuori dalle scritte. In una pagina girata sono di traverso tutti, e non si guarda."""
        return set() if self.ruotata else {n for n, c in enumerate(self.ch) if c.strip()} - set(figure.Foglio.scritte.func(types.SimpleNamespace(pg=self)))

    @functools.cached_property
    def citazioni(self) -> set[int]:
        """I caratteri delle citazioni fra quadre, «[1–3]». In apice o in linea rimandano alla stessa nota: la loro altezza non si confronta."""
        testo = "".join(c[:1] or " " for c in self.ch)
        return {n for m in re.finditer(rf"\[\s*{riscrivi.NOTE_CITATE}\s*\]", testo) for n in range(m.start(), m.end())}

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
            if c0 == "º":
                # fino al carattere dopo la lettera della scala: «nº CTQ2010» non e' un grado, e la fine del pezzo guardato non e' la fine della parola
                prima = "".join(ch[max(0, k - 2):k])
                if GRADO.match(prima + "º" + "".join(ch[k + 1:k + 4]), len(prima)):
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

    def segna_i_pezzi(self, pile: list[list[int]]):
        """Ogni pezzo di una parentesi alta prende PEZZO; di una barra a pezzi resta una barra, la prima della pila."""
        # il codice che un pezzo aveva: uno senza un codice valido pdf2md lo scrive «�», e la verifica lo deve ritrovare
        self.codici_dei_pezzi: dict[int, str] = {}
        for pila in pile:
            una_barra = False
            for i in pila:
                if self.ch[i] in "|∣" and not una_barra:
                    una_barra = True
                elif self.ch[i].isalnum() or self.ch[i].isascii() or self.ch[i] == "∣":
                    self.codici_dei_pezzi[i] = self.ch[i]
                    self.ch[i] = PEZZO

    def con_l_accento(self, j: int) -> str:
        """La lettera j con il segno diacritico che la pagina le stampa sopra o sotto e che il PDF scrive a parte, prima o
        dopo di lei nel file: «Miloševi´c» mostra «ć». Il segno e' suo se il suo centro cade nella sua larghezza. La lettera
        com'e' se non ne ha, o se i due non fanno una lettera sola."""
        lettera = "i" if self.ch[j] == "\u0131" else self.ch[j]
        for i in range(max(0, j - 3), min(len(self.ch), j + 4)):
            segno_ = ACCENTI_SULLA_LETTERA.get(self.ch[i])
            if segno_ and self.x0[j] <= (self.x0[i] + self.x1[i]) / 2 <= self.x1[j] \
                    and abs(self.cy[i] - self.cy[j]) < self.alt[j]:
                unita = unicodedata.normalize("NFC", lettera + segno_)
                return unita if len(unita) == 1 else self.ch[j]
        return self.ch[j]

    def lettera_dell_accento(self, n: int) -> int | None:
        """La lettera a cui la pagina stampa sopra o sotto il segno diacritico n, scritto a parte."""
        if self.ch[n] not in ACCENTI_SULLA_LETTERA:
            return None
        m = (self.x0[n] + self.x1[n]) / 2
        return next((j for j in range(max(0, n - 3), min(len(self.ch), n + 4)) if j != n and self.x0[j] <= m <= self.x1[j]
                     and self.con_l_accento(j) != self.ch[j]), None)

    def pezzi_di_delimitatore(self, tp) -> list[list[int]]:
        """Le pile di caratteri, ognuna dall'alto in basso, che non sono caratteri ma pezzi di una parentesi, di una graffa o di una barra alta: molti font di
        simboli la compongono con tre o piu' pezzi impilati - la testa, il corpo ripetuto, il piede -, e nel testo del
        PDF ogni pezzo ha il codice di una lettera o di una cifra («i», «j», «k»; «8», «>», «:»), che la pagina non mostra.
        Si riconoscono da come stanno, qualunque sia il font: tre o piu' caratteri dello stesso font con la stessa origine
        orizzontale, uno sotto l'altro senza vuoto. Due righe di testo un vuoto lo hanno, anche fitte. E un carattere
        che nella pagina compare soprattutto fuori da una pila e' una lettera, e la pila un caso; e cosi' una pila con una
        lettera fuori dall'ASCII, perche' i codici dei pezzi scambiati per lettere sono ASCII."""
        per: dict[tuple, list[int]] = collections.defaultdict(list)
        quanti: collections.Counter = collections.Counter()
        for i, ch in enumerate(self.ch):
            if ch.strip() and self.taglia[i] > 0 and self.dritto[i]:
                quanti[(self.font[i], ch)] += 1
                per[(self.font[i], round(self.orx[i] * 10))].append(i)
        pile = []
        for colonna in per.values():
            if len(colonna) < 3:
                continue
            scatole = {}
            for i in colonna:
                _, b, _, a = tp.get_charbox(self.numero[i], loose=False)
                if a > b:
                    scatole[i] = (b, a)
            pila: list[int] = []
            for i in sorted(scatole, key=lambda i: -scatole[i][1]) + [None]:
                if i is not None and pila:
                    sopra, qui = scatole[pila[-1]], scatole[i]
                    if sopra[0] - qui[1] <= VUOTO_FRA_PEZZI * self.taglia[i] and sopra[0] - qui[0] >= 0.05 * self.taglia[i]:
                        pila.append(i)
                        continue
                if len(pila) >= 3:
                    pile.append(pila)
                pila = [i] if i is not None else []
        dentro = collections.Counter((self.font[i], self.ch[i]) for p in pile for i in p)
        return [p for p in pile
                if all((self.ch[j].isascii() or not self.ch[j].isalnum())
                       and 2 * dentro[(self.font[j], self.ch[j])] >= quanti[(self.font[j], self.ch[j])] for j in p)]

    def zona(self, indici: list[int], quanti: int = 200) -> str:
        """Il testo dei soli caratteri indicati (non quello che li segue nella pagina)."""
        s = "".join(self.ch[k] if self.ch[k].isprintable() else " " for k in indici[:quanti])
        return re.sub(r"\s+", " ", s).strip()

    def contesto(self, k: int, prima: int = 30, dopo: int = 30) -> str:
        # un pezzo di una parentesi alta vi sta con il codice che il PDF gli da': dalla finestra nasce l'identificativo del punto, e
        # il segno che la pagina gli mette lo cambierebbe, perdendo la risposta gia' data
        codici = getattr(self, "codici_dei_pezzi", {})
        s = "".join(codici.get(n, self.ch[n]) for n in range(max(0, k - prima), min(len(self.ch), k + dopo)))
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
    "ddots": "⋱", "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥", "leqslant": "≤", "geqslant": "≥", "neq": "≠", "ne": "≠", "approx": "≈",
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
    "copyright": "©", "circledR": "®", "textregistered": "®", "pounds": "£", "surd": "√", "top": "⊤", "bot": "⊥", "triangle": "△",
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


def livelli_latex(latex: str, display: bool, anche: str = "") -> list[tuple[str, str]]:
    """Lettere e cifre di una formula LaTeX con il loro livello: "base", "sup" (apice), "sub" (pedice),
    oppure "altro" (dentro una frazione piccola, un apice di un apice, una radice con indice...):
    "altro" non si confronta. Con loro vanno i segni che `anche` nomina."""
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
        if t[:1] != "\\":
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
                if x in anche:
                    out.append((x, livello, None))
                elif x.isalnum():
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
            binomio = "()" if t.endswith("binom") and anche else ("", "")
            emetti(binomio[0], livello)
            argomento("frac" if livello in ("base", "frac") else "altro")
            argomento("frac" if livello in ("base", "frac") else "altro")
            emetti(binomio[1], livello)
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
                emetti(toks[pos] if toks[pos] in anche else "", livello)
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


def livello_dal_vicino(pg, n: int) -> str:
    """«sup» o «sub» se la pagina stampa il carattere n piu' in alto o piu' in basso della lettera, della cifra o della parentesi chiusa
    che ha accanto, che non e' piu' piccola di lui; altrimenti niente. livelli_pdf dice in linea un carattere grande quasi come gli
    altri, e un indice di corpo 8 fra lettere di corpo 9 e' un indice; e un trattino non dice da se' di stare in apice."""
    for passo in (-1, 1):
        qui, m = n, n + passo
        while 0 <= m < len(pg.ch):
            if pg.ch[m].strip():
                corpo, alto, lettera = pg.taglia[m], pg.base[n] - pg.base[m], pg.ch[m][:1].isalnum()
                vuoto = (pg.x0[max(qui, m)] - pg.x1[min(qui, m)]) * pg.w
                opposto = lettera and 0.6 * corpo < abs(alto) <= corpo and abs(corpo - pg.taglia[n]) <= 0.1 * corpo
                if opposto and -1.5 * corpo <= vuoto <= 0.5 * corpo:
                    pass    # l'indice dall'altra parte della stessa lettera, «SO4» con «2–» sopra: si guarda la lettera
                elif abs(vuoto) > 0.5 * corpo or abs(alto) > 0.6 * corpo:
                    break   # piu' di uno spazio, un'altra colonna; o un'altra riga
                elif (alto > 0.15 * corpo or alto < -0.08 * corpo) and (lettera or pg.ch[m] in ")]}"):
                    if 0.99 * pg.taglia[n] <= corpo <= 2.2 * pg.taglia[n]:
                        return "sup" if alto > 0 else "sub"
                    break
                qui = m   # alla stessa altezza e' lo stesso indice, o la stessa parola; un segno non dice dove sta la riga
            m += passo
    return ""


def confronta_livelli(a: list[tuple], b: list[tuple], chiuse: set = frozenset()) -> list[tuple]:
    """Confronto di apici e pedici tra PDF (a: carattere, livello, chiave, chiave del nucleo) e .md
    (b: carattere, livello, posizione del nucleo). Tre prove:
    1. per ogni carattere grande comune ai due (il "nucleo"), gli apici del PDF non devono stare tra i
       pedici del .md, ne' i pedici tra gli apici (l'ordine dentro apici e pedici non conta: cosi' un
       pedice e un apice uno sopra l'altro non danno falsi allarmi). L'abbinamento e' sicuro dove due di
       fila coincidono, o dove la formula ne ha uno solo, «x²»;
    2. un carattere in linea nel PDF non deve stare ad apice o pedice nel .md, e viceversa (solo dove
       le lettere coincidono per almeno tre di fila: li' l'abbinamento e' sicuro). In una formula piu'
       corta, con le stesse lettere, conta il solo indice che il .md porta in linea, «x2»: di uno grande
       quasi come le lettere il livello del PDF dice «in linea», e da solo non basta;
    3. dopo una parentesi di «chiuse», che sta sulla riga, un apice del PDF non deve essere un pedice del .md, ne' il contrario; e un
       numero che la pagina stampa in un indice intero non deve stare a meta' in linea.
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
        if t != "equal" or i2 - i1 < 2 and not len(grandi_a) == len(grandi_b) == 1:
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
        corta = i2 - i1 < 3
        if t != "equal" or corta and not i2 - i1 == len(a) == len(b):
            continue
        for k in range(i2 - i1):
            la, lb = a[i1 + k][1], b[j1 + k][1]
            if corta and la == "base":
                continue
            # l'asterisco si disegna gia' in alto: "T*" e "T^*" sulla pagina sono uguali, non si confronta
            if a[i1 + k][0] == "*" and {la, lb} <= {"base", "sup"}:
                continue
            if "base" in (la, lb) and {la, lb} & {"sup", "sub"} and lb != "frac":
                out.append((a[i1 + k][2], a[i1 + k][0], la, lb))
    # 3. un numero che la pagina stampa tutto in alto, o tutto in basso, e il .md spezza al punto dei decimali, «Re^{0}.8»; e l'indice di una parentesi chiusa,
    # che fra i nuclei non c'e'
    interi = {a[i + 2][2]: a[i][2] for i in range(len(a) - 2) if a[i][0].isdigit() and a[i + 1][0] in ".," and a[i + 2][0].isdigit()
              and a[i][1] == a[i + 1][1] == a[i + 2][1] in ("sup", "sub")}
    a, b = ([x for x in lista if x[0] not in ".,"] for lista in (a, b))
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False).get_opcodes():
        if t != "equal" or i2 - i1 < 3 and not i2 - i1 == len(a) == len(b):
            continue
        for k in range(i2 - i1):
            (c, la, chiave, nk), lb = a[i1 + k], b[j1 + k][1]
            spezzato = k and interi.get(chiave) == a[i1 + k - 1][2] and lb == "base" and b[j1 + k - 1][1] == la
            suoi = {x[1] for x in a if x[3] == nk} if nk in chiuse else set()
            if (spezzato or suoi == {la} and {la, lb} == {"sup", "sub"}) and not any(x[0] == chiave for x in out):
                out.append((chiave, c, la, lb))
    return out


def chiuse_in_riga(pg, indici: list[int]) -> set[int]:
    """Le parentesi chiuse che stanno sulla riga delle lettere, e grandi come loro: di una parentesi alta la base sta in cima, e non dice se un indice e' in
    alto o in basso."""
    return {n for n in indici if pg.ch[n] in tuple(")]}") and any(
        pg.ch[m].isalnum() and abs(pg.base[m] - pg.base[n]) <= 0.05 * pg.taglia[m] and abs(pg.taglia[m] - pg.taglia[n]) <= 0.1 * pg.taglia[m]
        for m in range(max(0, n - 4), n))}


def posti_del_livello(a: list[tuple], nucleo, lettere: str, livello: str) -> list:
    """Le chiavi, nel PDF, dei caratteri di cui confronta_livelli dice le lettere e il livello: gli apici o i pedici del
    nucleo che rende, o il carattere stesso quando e' lui a cambiare livello."""
    suoi = [k for c, lv, k, nk in a if lv == livello and nk == nucleo and k != nucleo and c in lettere]
    return suoi or [k for c, lv, k, _ in a if k == nucleo and c in lettere and lv == livello]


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


# gli stessi, con il grave e il circonflesso, dove a dire che il segno e' della lettera e' la posizione sulla pagina
# (Pagina.con_l_accento)
ACCENTI_SULLA_LETTERA = {**ACCENTI_STACCATI, "`": "\N{COMBINING GRAVE ACCENT}", "\u02c6": "\N{COMBINING CIRCUMFLEX ACCENT}"}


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


# i puntini a mezza altezza che i PDF e il Markdown scrivono l'uno per l'altro: il punto mediano, il punto del prodotto,
# il puntino pieno
PUNTINI_CENTRATI = "\u00b7\u22c5\u2219"


def varianti_come_nel_md(dopo: str, prima: str) -> str:
    """Il dopo di una proposta con i caratteri del prima dove i due portano due forme dello stesso carattere: una
    proposta cambia cio' che differisce, e non quello che il confronto dice uguale. Dove, carattere per carattere, il
    dopo mette al posto di un carattere del prima uno che ha la stessa forma unica (norm) - «Δ» per «∆» - o un altro
    puntino centrato - «⋅» per «·» -, resta quello del prima: chi approva la proposta per il segno che manca non
    vede quel cambio, che entrerebbe senza essere stato chiesto. La «ƒ» del prima non resta: nel .md si scrive «f»
    (Verifica.f_con_uncino), e una proposta che porta «f» al suo posto la porta."""
    out, sm = [], difflib.SequenceMatcher(None, prima, dopo, autojunk=False)
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t == "replace" and i2 - i1 == j2 - j1:
            out += [a if (norm(a) == norm(b) and a != pdf2md.F_CON_UNCINO)
                    or (a in PUNTINI_CENTRATI and b in PUNTINI_CENTRATI) else b
                    for a, b in zip(prima[i1:i2], dopo[j1:j2])]
        else:
            out.append(dopo[j1:j2])
    return "".join(out)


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


def un_carattere_di_differenza(x: str, y: str) -> bool:
    """Se due parole differiscono per un carattere solo: uno in piu', uno in meno, uno cambiato, o due vicini
    scambiati. E' la forma di un refuso di battitura («Tbe» e «The», «furthr.» e «further.», «teh» e «the»); un
    contrario cambia sempre di piu' («maximum» e «minimum», «increases» e «decreases», «inlet» e «outlet»)."""
    if x == y or abs(len(x) - len(y)) > 1:
        return x == y
    if len(x) == len(y):
        diversi = [i for i in range(len(x)) if x[i] != y[i]]
        return len(diversi) == 1 or (len(diversi) == 2 and diversi[1] == diversi[0] + 1
                                     and x[diversi[0]] == y[diversi[1]] and x[diversi[1]] == y[diversi[0]])
    corta, lunga = (x, y) if len(x) < len(y) else (y, x)
    return any(lunga[:i] + lunga[i + 1:] == corta for i in range(len(lunga)))


def stessa_frase_corretta(vis: str, testo: str) -> bool:
    """Se il testo della persona e' la stessa frase con qualche refuso corretto, anche lontano dagli altri: le parole
    sono tante quante, nessuna entra o esce, e ognuna che cambia differisce dalla sua per un carattere solo. Un tratto
    che va dalla prima all'ultima differenza e copre piu' di meta' della frase non dice allora che sia un'altra frase.
    Una parola con cifre che cambia non e' mai un refuso: un anno, una misura, un numero di tabella sono un'altra
    frase vicina («In 2018 the rate was 0.25.» e «In 2019 the rate was 0.35.»). Nemmeno una parola di meno di quattro
    lettere: due parole corte differiscono quasi sempre per un carattere solo («a» e «b», «on» e «in», «gap» e «cap»),
    e le frasi vicine che definiscono le variabili hanno la stessa ossatura («where a is the gap width.» e «where b is
    the cap width.»)."""
    a, b = vis.split(), testo.split()
    if len(a) != len(b) or a == b:
        return False

    def lettere(s: str) -> int:
        return sum(1 for c in s if c.isalpha())
    return all(x == y or (not any(c.isdigit() for c in x + y) and min(lettere(x), lettere(y)) >= 4
                          and un_carattere_di_differenza(x, y))
               for x, y in zip(a, b))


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
    if 2 * len(prima) > len(vis) and not stessa_frase_corretta(vis, testo):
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
# un indirizzo con le parentesi bilanciate, e un testo che puo' avere le sue quadre, «[[30]](indirizzo)»
LINK = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(((?:[^()\s]|\([^()\s]*\))*)\)")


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
    corpo = senza_indirizzi(corpo)
    out = []
    pos = 0
    tratto = lambda s, base: [(c, base + k) for c, k in forti_di(s)]  # noqa: E731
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


def coppie_con_trattino(testo: str) -> list[tuple[bool, bool]]:
    """Di ogni carattere forte di un testo e di quello che lo segue: se sono due cifre, e se fra loro c'e' un trattino."""
    forti = forti_di(testo)
    return [(a.isdigit() and b.isdigit(), bool(TRATTINO_FRA_CIFRE.search(testo[i + 1:j]))) for (a, i), (b, j) in zip(forti, forti[1:])]


def senza_indirizzi(corpo: str) -> str:
    """Un testo del .md con gli indirizzi dei collegamenti imbiancati, e ogni altro carattere al suo posto. «$[A](t=0)$» e' una concentrazione, e non un
    collegamento."""
    formule = [m.span() for m in DOLLARO.finditer(corpo)]
    return LINK.sub(lambda m: m.group() if any(da < m.start() < a for da, a in formule) else
                    "[" + m.group(1) + "]" + " " * (len(m.group(0)) - len(m.group(1)) - 2), corpo)


@functools.lru_cache(maxsize=256)
def trattini_fuori(testo: str) -> tuple[int, ...]:
    """I posti dei trattini, e dei meno, che un blocco del .md ha fuori dalle formule e dagli indirizzi dei collegamenti, senza quello di una voce d'elenco."""
    fuori = DOLLARO.sub(lambda m: " " * len(m.group()), senza_indirizzi(re.sub(r"(?m)^( *)[-+*] ", r"\1  ", testo)))
    return tuple(q for q, c in enumerate(fuori) if c in MENO)


def segni_md(testo: str, tipo: str) -> list[tuple[str, int]]:
    """Segni chiave di un blocco del .md, con la posizione: nel testo normale e nelle formule in linea."""
    corpo, sp = spoglia(testo, tipo)
    corpo_senza_link = senza_indirizzi(corpo)
    out = []
    pos, prima = 0, ""
    for m in DOLLARO.finditer(corpo_senza_link):
        # un trattino attaccato a una formula ha accanto la lettera della formula: «chitosan-$Al^{3+}$» e' una parola composta, anche con lo
        # spazio che la lettura mette davanti a ogni formula
        vista, testo_ = latex_visibile(m.group(1)).strip(), prima + re.sub(r"(?<=\w)([−–‐-]) +$", r"\1", corpo_senza_link[pos:m.start()])
        out += [(s, sp + pos + k - len(prima)) for s, k in segni_di(testo_ + vista[:1], False) if len(prima) <= k < len(testo_)]
        prima = vista[-1:]
        # la barra "calcolato in" (∂T/∂x|_{x=0}) il PDF la disegna come una linea: non si conta
        src = re.sub(r"(?:\\(?:right|bigg?|Bigg?)[lrm]?\s*)?\|\s*(?=_)", " ", m.group(1))
        out += [(s, sp + m.start()) for s, _ in segni_di(latex_visibile(src), True)]
        pos = m.end()
    out += [(s, sp + pos + k - len(prima)) for s, k in segni_di(prima + corpo_senza_link[pos:], False) if k >= len(prima)]
    return out


# La punteggiatura che la verifica confronta fra il PDF e il .md, nell'ordine, blocco per blocco: un punto perso fra
# due parole cambia la frase, e i caratteri forti non lo vedono. Non contano gli spazi intorno a un
# segno; i segni dentro una formula, mentre quelli al suo bordo contano come fuori da tutte e due le parti, cosi'
# «$x$,» e «$x,$» danno la stessa virgola e il punto perso dopo una formula si vede; i segni delle parti che la
# verifica gia' toglie, che stanno fuori dai gruppi o nel markup del .md; le virgolette e gli apostrofi, che non sono
# nell'insieme. Il punto e la virgola fra due cifre sono caratteri forti, e restano fra quelli.
PUNTEGGIATURA = ".,;:()[]?!"
PARENTESI = "()[]"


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


# la riga sotto l'intestazione di una tabella del .md
TRATTINI_DI_TABELLA = re.compile(r"\|(?:\s*:?-{3,}:?\s*\|)+\s*")
# i segni di una cella che si scrivono in piu' modi, e quelli che non contano: le virgolette, e le barre con cui la tabella e' fatta
SEGNI_UNICI = str.maketrans({c: x for x, tutti in {"−": "-‐‑–—", "°": "∘◦º˚", "~": "∼˜", "/": "∕⁄", "·": "⋅∙•", "*": "∗⋆", "≤": "⩽≦", "≥": "⩾≧"}.items() for c in tutti})
SEGNI_MUTI = set("'\"“”‘’′″`´|∣_⁣")
# quelli che cambiano il significato, e che si dicono anche di una cella che nessuno ha toccato: i segni del testo, la percentuale, il grado e le
# parentesi. Il meno ha le sue regole
SEGNI_DI_CELLA = SEGNI_CHIAVE - set("|∣") | set("%‰°()[]")


def segno_unico(c: str) -> str:
    """Un segno nella sua forma unica, e «℃» e' un «°»; niente se non conta, o e' una lettera."""
    return "".join(x for x in norm(c.translate(SEGNI_UNICI)).translate(SEGNI_UNICI) if x.strip() and x.isprintable() and not x.isalnum() and x not in SEGNI_MUTI)


def gradi(t: str) -> str:
    """Un testo con «℃» e «℉» in due caratteri, il segno e la lettera."""
    return t.replace("℃", "°C").replace("℉", "°F")


def segni_della_cella(t: str) -> collections.Counter:
    """I segni di una cella, tolte le lettere e le cifre: «±», «<», «%», una parentesi, un punto."""
    t = gradi(t)
    dentro = {k for _, k in forti_di(t)}
    return collections.Counter(c for k, x in enumerate(t) if k not in dentro for c in segno_unico(x))


def nota_dei_segni(nel_pdf: str, nel_md: str) -> str:
    return f"segni solo nel PDF: '{nel_pdf}'  solo nel .md: '{nel_md}'"


# la nota di una cella cambiata che il confronto con il PDF non raggiunge: sta in una riga che non torna, o la pagina non porta testo
NON_CONFRONTATA = "il testo e' cambiato, e qui il confronto con il PDF non arriva"


def nome_della_cella(r: int, c: int) -> str:
    return f"cella riga {r + 1}, colonna {c + 1}:"


def righe_del_md(md: str) -> list[list[str]]:
    """Le celle di ogni riga di una tabella del .md, senza la riga dei trattini; una riga che non e' della tabella, un testo che una persona
    ne ha tolto, e' una cella sola."""
    righe = [r.strip() for r in md.split("\n") if r.strip() and not TRATTINI_DI_TABELLA.fullmatch(r.strip())]
    return [[c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", re.sub(r"(?<!\\)\|$", "", r[1:]))] if r.startswith("|") else [r] for r in righe]


def html_visibile(h: str) -> str:
    """L'HTML di una tabella con le formule ridotte a cio' che si vede, e marcate con U+2063: li' conta quali caratteri ci sono, non l'ordine,
    perche' apici e pedici sovrapposti (T con sur sotto e 4 sopra) non hanno un ordine da sinistra a destra."""
    h = re.sub(r"<eq>(.*?)</eq>", lambda m: "\u2063" + html_mod.escape(latex_visibile(html_mod.unescape(m.group(1)))) + "\u2063", pdf2md.pulisci(h),
               flags=re.S)
    return re.sub(r"</?su[bp]>", "\u2063", h)


def cella_visibile(h: str) -> str:
    """Il testo che si vede di una cella sola."""
    t = pdf2md.TabellaHTML()
    t.feed(html_visibile(f"<table><tr><td>{h}</td></tr></table>"))
    return t.righe[0][0][0]


def cella_in_html(c: str) -> str:
    """Una cella del .md come la lettura la scrive: le formule fra <eq>, «²» e «₂» fra <sup> e <sub>, senza il grassetto e le barre che
    proteggono un segno."""
    def testo(t: str) -> str:
        t = html_mod.escape(re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", t))
        for segni, nome in (("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾", "sup"), ("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎", "sub")):
            t = re.sub(f"[{segni}]+", lambda m: f"<{nome}>{m.group(0).translate(SCRITTI_PIATTI)}</{nome}>", t)
        return t
    c, out, fine = re.sub(r"^(\*{1,2})([^*].*?)\1$", r"\2", c), "", 0
    for m in DOLLARO.finditer(c):
        out += testo(c[fine:m.start()]) + f"<eq>{html_mod.escape(m.group(1))}</eq>"
        fine = m.end()
    return out + testo(c[fine:])


CELLA_HTML = re.compile(r"(<t[dh]\b[^>]*>)(.*?)(</t[dh]>)", re.S | re.I)


def in_parti(adesso: str, parti: list[str]) -> list[str] | None:
    """Un'intestazione cambiata divisa nelle parti che aveva: quella cambiata sta fra le altre, o, se sono di piu', fra una lineetta e l'altra.
    None se non si sa."""
    for k in range(len(parti)):
        su, giu = "".join(x + " – " for x in parti[:k]), "".join(" – " + x for x in parti[k + 1:])
        if adesso.startswith(su) and adesso.endswith(giu) and len(adesso) >= len(su + giu):
            return [*parti[:k], adesso[len(su):len(adesso) - len(giu)], *parti[k + 1:]]
    pezzi = adesso.split(" – ")
    return pezzi if len(pezzi) == len(parti) else None


def riga_dei_nomi(righe: list[list[str]]) -> int:
    """Quale riga di una tabella del .md e' l'intestazione: la prima con piu' di una cella. Sopra puo' stare un testo che una persona ne ha tolto."""
    return next((n for n, riga in enumerate(righe) if len(riga) > 1), 0)


def testa_del_md(h: str, md: str) -> range:
    """Quali righe della lettura h la tabella del .md tiene nell'intestazione: quelle della regola, o quelle che piu' tornano con cio' che vi e' scritto. Un .md convertito
    quando la regola era un'altra, o che una persona ha cambiato, ha le sue."""
    griglia, nuove = pdf2md.griglia_md(h) if h else {}, righe_del_md(md)
    if not griglia or not nuove:
        return range(1)

    def parti(prima: list[str]) -> set[str]:
        # quelle di «Gruppo – nome», senza cio' che il .md puo' scrivere in un altro modo; di due uguali puo' esserne scritta una sola
        return {tabella_piatta(x) for t in prima for x in t.split(" – ") if x.strip()}
    nel_md, regola, righe = parti(nuove[riga_dei_nomi(nuove)]), pdf2md.righe_di_testa(griglia), max(r for r, _ in griglia) + 1

    def quanto_torna(testa: range) -> tuple[float, int]:
        # una riga che ha solo testi gia' scritti sopra di lei nell'intestazione non si vede: a pari parti decide quante righe ha il corpo
        lette = parti(pdf2md.righe_md(griglia, testa)[0])
        return len(lette & nel_md) / (len(lette) + len(nel_md) or 1), -abs(righe - len(testa) - len(nuove) + 1)
    # torna tutto, quasi sempre, e provare le altre costa
    return regola if quanto_torna(regola) == (0.5, 0) else max([regola, *(range(da, a) for da in {0, regola.start} for a in range(da + 1, righe + 1))], key=quanto_torna)


def doppie_perse(h: str, md: str, testa: range) -> tuple[list[tuple[int, int, str]], str]:
    """Le celle della lettura h, con la loro riga e colonna, che l'intestazione del .md non porta: hanno lo stesso testo di una che sta sopra di loro, e nelle loro
    colonne ci sono solo le altre delle righe testa. E la tabella con quelle al loro posto, da confrontare con la lettura."""
    griglia, testata = pdf2md.griglia_md(h) if h else {}, next((x for x in md.split("\n") if x.strip().startswith("|")), "")
    prima = (righe_del_md(testata) or [[]])[0]
    perse, ci_sono, intera = {}, set(), list(prima)
    for c, adesso in enumerate(prima):
        sue = list(dict.fromkeys(griglia[r, c] for r in testa if griglia.get((r, c), ("",))[0]))
        doppie = [x for n, x in enumerate(sue) if x[0] in {t for t, _ in sue[:n]}]
        altre = [x for x in sue if x not in doppie]
        pezzi = in_parti(adesso, [t for t, _ in altre]) if doppie and in_parti(adesso, [t for t, _ in sue]) is None else None
        ci_sono |= {da for _, da in (altre if pezzi else sue)}
        if pezzi:
            perse |= {da: t for t, da in doppie}
            intera[c] = " – ".join(dict(zip(altre, pezzi)).get(x, x[0]) for x in sue)
    if intera != prima:
        md = md.replace(testata, "| " + " | ".join(x.replace("|", r"\|") for x in intera) + " |", 1)
    return sorted((*da, t) for da, t in perse.items() if da not in ci_sono), md


def html_del_md(h: str, md: str) -> tuple[str, dict[tuple[int, int], tuple[str | None, str]], range]:
    """La tabella del .md nella forma della lettura h, la sola che il confronto con il PDF sa leggere: ogni cella cambiata al posto della sua, con
    le celle unite che il Markdown non sa dire; quali sono, riga e colonna, com'erano e come sono; e quali righe sono l'intestazione. Dove le
    righe o le colonne non sono piu' le stesse, o un'intestazione su piu' righe non si sa dividere, ogni cella del Markdown e' una cella, e
    com'era lo dice la riga della lettura che le somiglia di piu': None se nessuna le somiglia."""
    testa = testa_del_md(h, md)
    nuove, lette = righe_del_md(md), righe_del_md(pdf2md.tabella_md(h, testa)) if h else []
    letta = pdf2md.TabellaHTML()
    letta.feed(pdf2md.pulisci(h))
    # di ogni cella dell'HTML, nell'ordine, dove comincia; e di ogni posto della griglia la cella che lo copre
    di_chi: dict[tuple[int, int], int] = {}
    celle: list[tuple[int, int, str]] = []
    for r, riga in enumerate(letta.righe):
        c = 0
        for testo, cs, rs in riga:
            while (r, c) in di_chi:
                c += 1
            di_chi.update({(r + dr, c + dc): len(celle) for dr in range(rs) for dc in range(cs)})
            celle.append((r, c, testo))
            c += cs

    def piatta() -> tuple[str, dict[tuple[int, int], tuple[str | None, str]], range]:
        k = riga_dei_nomi(nuove)
        nomi, corpo = nuove[k:k + 1], nuove[k + 1:]
        # un'intestazione com'era nella lettura tiene le sue righe, se nessuna sua cella scende nel corpo
        intera = nomi == lette[:1] and all(celle[n][0] >= testa.stop for (r, _), n in di_chi.items() if r == testa.stop)
        sue = re.findall(r"<tr\b.*?</tr>", h, re.S | re.I)[testa.start:testa.stop] if intera else []
        cambiate: dict[tuple[int, int], tuple[str | None, str]] = {}
        libere, righe = [riga for riga in lette if riga not in nuove], []
        # nell'ordine della pagina: i titoli che nel .md stanno sotto l'intestazione, se ci sono ancora, le tornano sopra
        titoli = sum(not any(riga[1:]) and riga not in lette[testa.start + 1:] for riga in corpo[:testa.start])
        for riga in [*nuove[:k], *corpo[:titoli], *nomi, *corpo[titoli:]]:
            if sue and riga is nomi[0]:
                righe += sue
                continue
            r = len(righe)
            if riga not in lette:
                uguali, era = max(((sum(x == y for x, y in zip(z, riga)), z) for z in libere if len(z) == len(riga)), key=lambda u: u[0], default=(0, None))
                if uguali:
                    libere.remove(era)
                cambiate |= {(r, c): (cella_in_html(era[c]) if uguali else None, cella_in_html(x)) for c, x in enumerate(riga) if not uguali or x != era[c]}
            righe.append("<tr>" + "".join(f"<td>{cella_in_html(c)}</td>" for c in riga) + "</tr>")
        return "<table>" + "".join(righe) + "</table>", cambiate, range(k + titoli, k + titoli + (len(sue) or 1))
    dentro = [m.group(2) for m in CELLA_HTML.finditer(h)]
    if not lette or [len(r) for r in nuove] != [len(r) for r in lette] or len(dentro) != len(celle):
        return piatta()
    cambia: dict[int, str] = {}
    testata: dict[int, set[tuple[str, str]]] = collections.defaultdict(set)
    for c, (prima, adesso) in enumerate(zip(lette[0], nuove[0])):
        # un'intestazione su piu' righe nel .md e' «Gruppo – nome», una parte per cella
        sue = {di_chi[r, c]: righe_del_md(pdf2md.tabella_md(f"<table><tr><td>{dentro[di_chi[r, c]]}</td></tr></table>"))[0][0]
               for r in testa if (r, c) in di_chi and (len(testa) == 1 or celle[di_chi[r, c]][2].strip())}
        parti = in_parti(adesso, list(sue.values())) if len(testa) > 1 else [adesso]
        if parti is None or not sue and prima != adesso:
            return piatta()
        for (n, x), y in zip(sue.items(), parti):
            testata[n].add((x, y))
    for n, coppie in testata.items():
        if len({x for _, x in coppie}) > 1:
            return piatta()   # la stessa cella, che copre due colonne, vi e' scritta in due modi
        cambia.update({n: x for prima, x in coppie if x != prima})
    for r, riga, prima in zip((r for r in itertools.count() if r not in testa), nuove[1:], lette[1:]):
        for c, x in enumerate(riga):
            if x != prima[c]:
                n = di_chi.get((r, c))
                if n is None or celle[n][:2] != (r, c):
                    return piatta()   # scritta dove la lettura aveva una cella unita, o nessuna
                cambia[n] = x
    quale = itertools.count()
    nuovo = CELLA_HTML.sub(lambda m: m.group(1) + cella_in_html(cambia[n]) + m.group(3) if (n := next(quale)) in cambia else m.group(0), h)
    return nuovo, {celle[n][:2]: (dentro[n], cella_in_html(x)) for n, x in cambia.items()}, testa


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
    regioni = [(a0, max(a0, a1), fs, fe) for fs, fe in formule if fs != fe
               for a0, a1 in [(inizio_in_a(fs), fine_in_a(fe))]]

    def torna(r: tuple[int, int, int, int]) -> bool:
        return collections.Counter(a[r[0]:r[1]]) == collections.Counter(b[r[2]:r[3]])
    # due formule senza lettere in mezzo hanno in comune i caratteri che il solo PDF porta sul loro confine: il PDF scrive
    # una formula nell'ordine in cui la disegna, e la sua coda puo' cadere li'. Contati in tutte e due, l'altra ne avrebbe
    # di troppo: se dati a una sola tornano tutte e due, sono di quella
    for k in range(len(regioni) - 1):
        x, y = regioni[k], regioni[k + 1]
        if y[0] < x[1] and not (torna(x) and torna(y)):
            for sx, sy in ((x, (x[1], max(x[1], y[1]), *y[2:])), ((x[0], y[0], *x[2:]), y)):
                if sx[0] <= sx[1] and torna(sx) and torna(sy):
                    regioni[k], regioni[k + 1] = sx, sy
                    break
    for a0, a1, fs, fe in regioni:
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

def assegna_a(pg: "Pagina", fg: dict) -> tuple[dict, list[int]]:
    """Assegna ogni carattere della pagina alla zona piu' piccola che lo contiene.
    Restituisce ({zona: [indici dei caratteri]}, [indici fuori da ogni zona])."""
    zone = [(k, v["bbox"], (v["bbox"][2] - v["bbox"][0]) * (v["bbox"][3] - v["bbox"][1]))
            for k, v in fg.items()]
    zone.sort(key=lambda z: z[2])
    dentro: dict = {k: [] for k in fg}
    fuori, filigrana = [], getattr(pg, "filigrana", ())
    for n in range(len(pg.ch)):
        if n in filigrana:
            continue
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
    riporta_alla_sua_riga(pg, dentro)
    for k in dentro:
        dentro[k].sort()
    return dentro, fuori


def riporta_alla_sua_riga(pg: "Pagina", dentro: dict):
    """Un pedice dell'ultima riga di un paragrafo ha il centro piu' in basso della riga, e puo' cadere nella zona del
    paragrafo dopo, dove sembrerebbe una lettera in piu'. Un carattere solo i cui vicini nel testo, prima e dopo, stanno tutti
    e due in un'altra zona e attaccati a lui sulla pagina, torna in quella."""
    if not all(hasattr(pg, a) for a in ("base", "orx", "taglia")):
        return
    zona = {n: k for k, idx in dentro.items() for n in idx}

    def accanto(n: int, passo: int) -> int | None:
        m = n + passo
        while 0 <= m < len(pg.ch) and pg.originale[m].isspace() and abs(m - n) <= 3:
            m += passo
        return m if m in zona and abs(pg.orx[m] - pg.orx[n]) < 2 * max(pg.taglia[m], pg.taglia[n]) \
            and abs(pg.base[m] - pg.base[n]) < 0.6 * max(pg.taglia[m], pg.taglia[n]) else None

    for n, k in list(zona.items()):
        prima, dopo = accanto(n, -1), accanto(n, 1)
        if prima is not None and dopo is not None and zona[prima] == zona[dopo] != k:
            dentro[k].remove(n)
            dentro[zona[prima]].append(n)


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
# nella colonna «correzione» di una voce del campione, dove sta anche la correzione libera che la sistema: la frase in cui la persona aveva
# trovato un errore l'ha cambiata una correzione fatta per altro
ALTRA_CORREZIONE = "un'altra correzione della stessa frase"
# i conti di un documento che non ha un campione a caso: il testo lo rilegge tutto l'assistente (rilettura.py)
SENZA_CAMPIONE = {"estratti": 0, "rivisti": 0, "errori": 0, "corretti": 0, "errori_id": [], "giudici_estratti": 0,
                  "giudici_rivisti": 0, "giudici_errori": 0, "giudici_corretti": 0, "giudici_errori_id": []}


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


def trattino_del_pdf(pg, n: int) -> bool:
    """Il carattere n e' il trattino di fine riga che il PDF marca con «\\x02»? Lo stesso codice lo ha anche un carattere di un font
    che non sa dire quale sia, un «Δ» o un «×»: li' il PDF segna che la traduzione non e' riuscita, o la tabella dei simboli
    l'ha gia' tradotto, e preso per un trattino sparirebbe dal confronto e dalle correzioni proposte."""
    err = getattr(pg, "err", None)
    return pg.originale[n] == "\x02" and n not in pg.tradotti and not (err and err[n])


def trattino_in_apice(pg, n: int, anche: str = "") -> str:
    """Un trattino che la pagina stampa in apice: «meno» quello di un esponente, «L-1», o della carica di uno ione, «Cl–», che nel .md e'
    il meno dell'apice; «richiamo» quello accanto a un richiamo, «*–co-first authors». Niente per ogni altro carattere, salvo quelli di anche: il trattino in
    fondo a una riga, «9–» e a capo «10», non ha accanto una lettera piu' bassa."""
    if pg.ch[n] not in tuple("-‐‑–" + anche) or livello_dal_vicino(pg, n) != "sup":
        return ""
    prima = next((pg.ch[q] for q in range(n - 1, max(-1, n - 4), -1) if pg.ch[q].strip()), "")
    return "richiamo" if prima in pdf2md.RICHIAMI else "meno"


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
    tmp = persona.accanto(f, riguarda=True)
    tmp.write_text(json.dumps(conti, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    persona.sostituisci_file(tmp, f)


def sezioni_senza_conti(r: dict | None, conti: dict[str, dict]) -> set[str]:
    """Le sezioni che una riga della tabella nomina e che nel file dei conteggi non ci sono ancora: lavorate prima che
    i conteggi esistessero, di quelle non si sa altro che cio' che la riga dice."""
    return {s for s in leggi_sezioni(r or {}) if s not in conti}


# le lettere greche e i segni delle formule, con un codice che nessun byte del font da' da solo: il PDF lo porta perche' chi l'ha
# scritto sapeva che carattere e'. Un font che mente da' uno dei primi 256 codici («D» per «Δ», «¼» per «=»), uno privato o di
# controllo, o una lettera che questi testi non hanno («Ϫ» per «−»)
CODICI_CERTI = {c for c in "".join([*GRECHE.values(), *SEGNI.values(), *CANONICI, "ϑϕϖϵ"]) if ord(c) > 0xFF} \
    - set(bytes(range(0x80, 0xA0)).decode("cp1252", "ignore"))
# i segni che stanno in ogni testo, e la lettera, la cifra o il segno che la lettura ottica scrive al loro posto: chi legge «o» dove il
# PDF dice «°» ha visto il grado, e non lo smentisce
SOMIGLIA = {"|": "Il1i/", "°": "oO0", "×": "xX", "±": "+", "µ": "u", "§": "S58", "©": "cCeO", "®": "R", "†": "tT1", "‡": "tT1", "•": "oO0"}


def in_una_parola(pg, n: int) -> bool:
    """Se il carattere n e' un segno ASCII attaccato alle lettere di una parola, «regenerat~on», «a/.»: subito prima ha una lettera
    grande come lui e sulla sua riga, che il richiamo in apice di un nome non ha. Una barra vuole anche quella dopo, perche' «x|»
    chiude un valore assoluto."""
    o = pg.originale

    def lettera(m: int) -> bool:
        return 0 <= m < len(o) and o[m].isalpha() and \
            max(abs(pg.taglia[m] - pg.taglia[n]), abs(pg.base[m] - pg.base[n])) <= 0.1 * pg.taglia[n]
    return bool(re.fullmatch(r"[!-/:-@\[-`{-~]", o[n])) and lettera(n - 1) and (o[n] != "|" or lettera(n + 1))


def stato_del_simbolo(ch: str, tot: int, lc: collections.Counter, lb: collections.Counter,
                      natura_err: bool, nelle_parole: int = 0) -> tuple[str, str] | None:
    """Lo stato e il valore della riga di un carattere del PDF, dai suoi conteggi: quante volte compare (tot), che cosa
    ne legge la seconda lettura (lc) e la lettura delle formule (lb), se il PDF lo segna come rovinato, e quante volte sta
    dentro una parola (in_una_parola); None se il carattere non fa una riga. Un codice che e' gia' un carattere leggibile
    vale piu' di una lettura ottica che ne dice un altro: lo smentiscono solo letture concordi e ripetute, e uno di
    CODICI_CERTI nemmeno quelle."""
    allineati = sum(lc.values())
    uguali = lc.get(norm(ch), 0)
    diversi = collections.Counter({r: v for r, v in lc.items() if r != norm(ch)})
    top, n_top = (diversi.most_common(1)[0] if diversi else ("", 0))
    natura = sospetto(ch) or natura_err
    # lo strato di testo di una scansione viene anche lui da una lettura ottica: un segno che di solito sta dentro le parole e' la
    # lettera che le altre letture vi vedono
    lettera = top.isalpha() and 2 * nelle_parole > tot
    if ch == "\x02" and top in ("", "-", "‐", "−"):
        return None  # "\x02" e' il segno con cui il PDF marca il trattino di fine riga
    # la lettura ottica cambia un carattere raro in quello comune che gli somiglia: «δ» e «∞» in «8», «ν» in «v», «|» in «I». E un
    # codice che la lettura delle formule conferma e' giusto
    if not natura and (ch in CODICI_CERTI or top and top in SOMIGLIA.get(ch, "") and not lettera or lb and lb.get(norm(ch), 0) * 2 >= sum(lb.values())):
        return None
    # un carattere rovinato vale un altro carattere singolo; le maiuscole e minuscole non contano
    # qui, perche' il maiuscoletto (lettere minuscole disegnate come maiuscole piccole) inganna la
    # lettura ottica, e nemmeno l'accento, che lei perde: per le lettere il testo del PDF fa fede
    nuda = lambda c: unicodedata.normalize("NFD", c)[:1].casefold()  # noqa: E731
    statistica = (allineati >= 2 and uguali / allineati < 0.5 and n_top / allineati >= 0.6
                  and len(top) == 1 and nuda(top) != nuda(norm(ch)))
    if not (natura or statistica):
        return None
    segni_diversi = segno(norm(ch), True) != segno(top, True)
    if not (natura or forte(ch) or forte(top) or segni_diversi):
        return None  # due segni equivalenti (per esempio − e -): non cambiano il significato
    # B, dove c'e', deve dire la stessa cosa di C
    proposta = statistica and (not lb or lb.get(top, 0) * 2 >= sum(lb.values()))
    # un segno con un codice valido (un triangolino «◁»), o una lettera rara («ø»), che la lettura ottica scambia per una lettera
    # comune («A», «o»): di solito sbaglia la lettura ottica, non il PDF. Senza una prova dalle formule (B), o con B che dice altro,
    # la riga resta «da decidere» e non si applica, e alla persona si propone il carattere del PDF: quello letto solo se non e' una
    # lettera comune, su cui la lettura ottica ripiega
    comune = forte(top) and top not in CODICI_CERTI and not lettera
    if not natura and (not proposta or not lb and forte(top) and (not forte(ch) or comune and not ch.isascii())):
        return "da decidere", ch if comune else top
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
    tmp = persona.accanto(f, riguarda=True)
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


def riaperto_dopo(commento: str, approvazione: str) -> bool:
    """Se una persona ha riaperto la riga dopo questa approvazione, che allora non la richiude: il commento dell'annullamento porta
    quello della chiusura, con il numero della riscrittura. Un'approvazione che non vi sta e' venuta dopo, e vale; dove il commento non
    porta nessuna riscrittura non si sa, e la riga resta aperta."""
    quale = re.search(r"riscrittura \d+\b", approvazione)
    return persona.annullata(commento) and not (quale and "riscrittura " in commento and not re.search(rf"\b{quale[0]}\b", commento))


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


def tabella_piatta(t: str) -> str:
    """Una tabella senza il modo in cui pdf2md scrive apici e pedici: «⁻¹», «$^{8,14}$» e «$_{2.5}$» si leggono come le cifre piatte di MinerU,
    che puo' staccare il segno dalla cifra, «- 1»."""
    t = re.sub(r"\$[_^]\{([\d.,;/–-]+)\}\$", r"\1", t).translate(SCRITTI_PIATTI)
    return re.sub(rf"[{pdf2md.TRATTI}]\s?(?=\d)", "-", t)


def codice_di_simboli(font: str, c: str) -> bool:
    """Se il carattere c, nel font della pagina, e' il codice di un font di simboli che sta per un altro carattere."""
    if not c or not FONT_DI_SIMBOLI.search(font or "") or c in "°±":   # questi due hanno lo stesso codice nelle due codifiche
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


# i caratteri del PDF che ogni punto porta, accanto ai ritagli (Verifica.ritagli): controllo.py li legge con questo nome
SEGNI_DEI_PUNTI = "_segni.json"
# e quello con il disegno rimasto fuori dalle immagini, pagina per pagina: disegnare le pagine costa, e il controllo in chat
# verifica il testo a ogni correzione
DISEGNI_FUORI = "_fuori.json"


# gli elementi del .md che portano un testo da confrontare con le loro zone
CONFRONTABILI = {"testo", "titolo", "didascalia", "nota", "rif", "codice", "formula", "tabella"}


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
        # un .md che la persona ha corretto a mano, fuori dai programmi: la mappa segue i suoi paragrafi
        try:
            riscrivi.riallinea(self.cartella, self.raw, self.suffisso, f"{nome}.md" if nome else "testo.md")
        except ValueError as e:
            sys.exit(f"VERIFICA - {e}")
        self.mappa = json.loads(f_mappa.read_text(encoding="utf-8"))
        self.file_md = self.cartella / self.mappa["file"]
        self.md = self.file_md.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
        # l'impronta del .md che questa verifica legge: lo stato la porta, e chi rimette la riga dello stato in
        # index.md sa se vale ancora per il .md che ha davanti
        self.md_sha256 = pdf2md.impronta_md(self.file_md)
        self.elementi = self.mappa["elementi"]
        middle = pdf2md.leggi_lettura(self.raw / self.mappa["mineru"] / "middle_json.json")
        self.pagine_b = {p["page_idx"]: p for p in middle["pages"]}
        self.doc = pdfium.PdfDocument(str(pdf))
        self.pagine_a: dict[int, Pagina] = {}
        # le didascalie come le ha rimesse a posto pdf2md.py; una mappa di prima cita le zone com'erano
        for n, p in self.pagine_b.items() if self.mappa.get("didascalie_a_posto") else ():
            try:
                figure.didascalie_a_posto(p, lambda n=n: self.doc[n], lambda n=n: self.pagina(n))
            except Exception as e:  # noqa: BLE001 - valgono le didascalie come la lettura le ha date, e il confronto lo dice
                print(f"AVVISO - p. {n + 1}: le didascalie non si sono potute rimettere a posto ({type(e).__name__}: {e})", file=sys.stderr)
        # lettura C (MinerU basic, solo ottica), se c'e'
        f_c = self.raw / f"mineru-ocr{self.suffisso}" / "middle_json.json"
        self.pagine_c = {p["page_idx"]: p for p in pdf2md.leggi_lettura(f_c)["pages"]} if f_c.exists() else {}
        self.lettura_c: dict[int, dict[int, tuple]] = {}   # pagina -> {carattere A: (lettura, zona C, posizione)}
        self.righe_simboli: dict[tuple[str, str], dict] = {}
        self.punti: list[dict] = []
        self.ignoti: collections.Counter = collections.Counter()
        self.indizi: list[dict] = []   # materiale per la tabella dei simboli
        self.stat = collections.Counter()
        self.riapri = False  # la persona riapre un documento verificato: main lo legge da --riapri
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

    def scritti_a_mano(self, pidx: int) -> list[tuple[int, dict]]:
        """I testi che la lettura aveva lasciato fuori dal .md, e che una persona vi ha fatto scrivere (riscrivi.con_le_zone): di ognuno il numero del
        paragrafo, e la fonte, che non e' una zona della lettura e dice solo dove il testo sta."""
        return [(k, f) for k, e in enumerate(self.elementi) if e["tipo"] in CONFRONTABILI and not e.get("di_lato") for f in e["fonti"] if f["p"] == pidx and f["i"] is None]

    def foglie(self, pidx: int) -> dict[tuple, dict]:
        return figure.foglie_di(self.pagine_b[pidx]) | {(None, tuple(f["bbox"])): {"bbox": f["bbox"], "tipo": "text", "padre": "text", "blocco": {}}
                                                        for _, f in self.scritti_a_mano(pidx)}

    def assegna(self, pidx: int) -> tuple[dict, list[int]]:
        # un blocco che pdf2md ha tolto come doppione sta nello stesso posto di quello che resta: i caratteri del PDF sono di quello
        doppi = {s["i"] for s in self.mappa.get("scartati", []) if s["p"] == pidx and s.get("motivo") == "doppione"}
        lette = {k: v for k, v in figure.foglie_di(self.pagine_b[pidx]).items() if k[0] not in doppi}
        dentro, fuori = assegna_a(self.pagina(pidx), lette)
        a_mano, pg = self.scritti_a_mano(pidx), self.pagina(pidx)
        if not a_mano:
            return dentro, fuori

        def zone_di(e: dict) -> list[tuple]:
            return [z for f in e["fonti"] if f["p"] == pidx and f["i"] is not None for z in lette if z[0] == f["i"] and f["s"] in (None, z[1])]
        # un testo scritto a mano sono i caratteri del suo riquadro che nessun paragrafo portava. Vanno nella zona piu' vicina del paragrafo, nell'ordine
        # del PDF, perche' spesso ne sono un pezzo; se il paragrafo nella pagina non ne ha, ne fanno una loro
        libere = set(lette) - {z for e in self.elementi for z in zone_di(e)}
        for k, f in a_mano:
            x0, y0, x1, y1 = f["bbox"]
            presi = {n for n in fuori if x0 <= pg.cx[n] <= x1 and y0 <= pg.cy[n] <= y1}
            fuori = [n for n in fuori if n not in presi]
            for z in libere:
                if dentro[z] and figure.parte_dentro(lette[z]["bbox"], f["bbox"]) >= 0.9:
                    presi.update(dentro[z])
                    dentro[z] = []
                    self.__dict__.setdefault("prese_a_mano", set()).add((pidx, *z))
            if presi:
                sua = min(zone_di(self.elementi[k]), key=lambda z: figure.distanza(lette[z]["bbox"], f["bbox"]), default=(None, tuple(f["bbox"])))
                dentro[sua] = sorted(presi.union(dentro.get(sua, [])))
        return dentro, fuori

    # ---- lettura C e tabella dei simboli

    def foglie_c(self, pidx: int) -> dict:
        return figure.foglie_di(self.pagine_c[pidx]) if pidx in self.pagine_c else {}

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
        conta, nelle_parole = collections.Counter(), collections.Counter()
        let_c: dict = collections.defaultdict(collections.Counter)
        let_b: dict = collections.defaultdict(collections.Counter)
        esempio: dict = {}
        errori: set = set()
        for p in self.mappa["pagine"]:
            pg = self.pagina(p)
            for n, ch in enumerate(pg.originale):
                if not ch.isspace() and n not in getattr(pg, "filigrana", ()):
                    conta[(pg.font[n], ch)] += 1
                    nelle_parole[(pg.font[n], ch)] += in_una_parola(pg, n)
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
                            # una scritta di traverso - il timbro di chi ha scaricato il file, su ogni pagina - la lettura ottica
                            # la sbaglia sempre allo stesso modo, e direbbe che le sue lettere valgono altro: non e' una prova
                            if getattr(pg, "dritto", None) is None or pg.dritto[n]:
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
                                           "B": dict(let_b.get(k, {})), "p": nelle_parole[k]} for k, tot in conta.items()}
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
                tot = somma.setdefault(key, [0, False, collections.Counter(), collections.Counter(), 0])
                tot[0] += int(v.get("n", 0))
                tot[1] = tot[1] or bool(v.get("e"))
                tot[2].update(v.get("C", {}))
                tot[3].update(v.get("B", {}))
                tot[4] += int(v.get("p", 0))
                if stato_del_simbolo(key[1], int(v.get("n", 0)), collections.Counter(v.get("C", {})),
                                     collections.Counter(v.get("B", {})), bool(v.get("e")), int(v.get("p", 0))) is not None:
                    produttrici[key].add(sez)
        righe = {k: r for k, r in vecchie.items() if (r.get("conferma") or "").strip()}
        # le sezioni in cui la conferma vale si fissano qui, prima che la colonna delle sezioni diventi l'elenco delle
        # sezioni che producono la riga (sezioni_confermate)
        for r in righe.values():
            r["confermata_in"] = scrivi_sezioni(sezioni_confermate(r))
        for key, (tot, err, lc, lb, parole) in somma.items():
            font, ch = key
            esito = stato_del_simbolo(ch, tot, lc, lb, err, parole)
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
              c: str | None = None, fuoco: int | None = None, proposta: dict | None = None,
              caratteri: list[int] | None = None, giallo: list[int] | None = None, altrove: int | None = None,
              dubbio: bool = False, vicino: str = "", numero: str = "",
              nel_blocco: int | None = None, cella: list[int] | None = None,
              cella_md: list | None = None):
        """Un punto del rapporto. I caratteri sono gli indici, nella pagina, di quelli che il PDF porta e il .md no: chi
        disegna il ritaglio sottolinea proprio quelli, invece di ricercarli per somiglianza, che fra due virgole della
        stessa riga sceglie quella sbagliata. Dove al PDF manca un segno del .md non ce ne sono, e resta il fuoco, il
        posto del confronto. Il giallo sono gli indici di un testo intero che il .md non porta: non c'e' un carattere
        diverso da sottolineare, e il ritaglio lo segna tutto. Altrove e' la pagina dei caratteri, quando non e' quella del
        punto: un punto su tutto il documento, come un numero che manca, sta sulla prima pagina, e di li' viene il suo
        identificativo. Numero e' quello che la riga rossa segna, fra quelli che mancano; vicino, quello che il giallo segna quando
        il PDF non ne porta nessuno.
        Cella sono gli indici di cio' che non torna in una riga di tabella tutta in giallo: la cella, o il solo carattere che
        cambia altezza; cella_md sono la riga del .md e la colonna di quella cella, da 0, o la riga sola. Nel blocco e' la posizione del punto nel blocco del .md: di un carattere che la finestra porta piu' volte dice quale. Dubbio dice che il PDF porta un carattere in piu' e non si sa quale sia, fra due uguali: senza, un punto
        senza caratteri direbbe che al PDF manca un segno."""
        if c is None and bbox and self.pagine_c:
            c = self.c_sopra(pidx, bbox)[:300]
        if fuoco is not None and bbox:
            # il ritaglio si stringe attorno al carattere in questione: qualche riga sopra e sotto
            pg = self.pagina(pidx)
            y, h = pg.cy[fuoco], max(pg.alt[fuoco], 0.008)
            x = pg.cx[fuoco]
            def dentro(b) -> bool:
                return b[0] - 0.01 <= x <= b[2] + 0.01 and b[1] - 0.01 <= y <= b[3] + 0.01
            if not dentro(bbox):
                # il carattere sta in un'altra zona dello stesso gruppo (altra colonna): si usa la sua. Quello di un testo scritto a mano puo' stare
                # fuori da tutte
                sua = next((self.foglie(pidx)[z]["bbox"] for z, idx in self.assegna(pidx)[0].items() if fuoco in idx), None)
                bbox = list(sua) if sua and dentro(sua) else [max(0, x - 0.25), max(0, y - 3 * h), min(1, x + 0.25), min(1, y + 3 * h)]
            bbox = [bbox[0], max(bbox[1], y - 2.5 * h), bbox[2], min(bbox[3], y + 2.5 * h)]
        # dove sta il prima della proposta nel blocco del .md: serve a dare contesto alla correzione che ne nasce,
        # quando il suo prima compare piu' volte nella pagina
        posto = proposta.pop("posto", None) if proposta else None
        self.punti.append({"tipo": tipo, "pagina": pidx + 1, "bbox": bbox,
                           "riga_md": self.riga[md_idx] if md_idx is not None else None,
                           "blocco_md": md_idx, "pdf": nel_pdf, "md": nel_md, "c": c or "", "nota": nota,
                           "proposta": proposta, **({"posto_md": posto} if posto else {}),
                           **({"segno": {"caratteri": sorted(set(caratteri or [])), "posto": fuoco,
                                         "giallo": sorted(set(giallo or [])),
                                         **({"altrove": altrove} if altrove is not None else {}),
                                         **({"cella": sorted(set(cella))} if cella else {}),
                                         **({"cella_md": cella_md} if cella_md else {}),
                                         **({"vicino": vicino} if vicino else {}), **({"numero": numero} if numero else {}),
                                         **({"nel_md": self.riga_e_colonna(md_idx, nel_blocco)} if nel_blocco is not None else {}),
                                         **({"dubbio": True} if dubbio and not caratteri else {})}}
                              if caratteri or giallo or fuoco is not None or nel_blocco is not None or cella_md else {})})

    def riga_e_colonna(self, k: int, q: int) -> list[int]:
        """La riga del .md, contata da 1, e la colonna, contata da 0, della posizione q nel blocco k."""
        prima = self.md[k][:q]
        return [self.riga[k] + prima.count("\n"), q - (prima.rfind("\n") + 1)]

    # ---- il controllo

    def prepara(self):
        """La parte che dipende solo dal PDF e dalla mappa, non dal testo del .md: si fa una volta."""
        if getattr(self, "pronto", False):
            return
        assegnati = {p: self.assegna(p) for p in self.mappa["pagine"]}
        foglie = {p: self.foglie(p) for p in self.mappa["pagine"]}

        def risolvi(f: dict) -> list[tuple]:
            if f["i"] is None:   # un testo scritto a mano che ha una zona sua (assegna); il riquadro di una figura non ne e' una
                z = (None, tuple(f["bbox"]))
                return [(f["p"], *z)] if z in assegnati[f["p"]][0] else []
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

        confrontabili = CONFRONTABILI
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
            # un testo scritto a mano di cui il PDF non ha le lettere non ha con che cosa confrontarsi
            fonti = [f for f in e["fonti"] if f["i"] is not None or risolvi(f)]
            if e["tipo"] in confrontabili and fonti and not e.get("di_lato"):
                g = gruppi[trova(("m", k))]
                g["md"].append(k)
                for f in fonti:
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
            # una tabella da cui una persona ha tolto un testo resta una tabella, con il testo accanto
            tipi = [self.elementi[k]["tipo"] for k in g["md"]]
            tipo = "tabella" if "tabella" in tipi else tipi[0]
            self.sostituzioni = {}
            if tipo == "formula":
                self.gruppo_formula(g, assegnati)
            elif tipo == "tabella":
                self.gruppo_tabella(g, assegnati, foglie)
            else:
                self.gruppo_testo(g, assegnati)
            self.spazi_prima_del_segno(g)
            self.f_con_uncino(g)
            self.sostituzioni = {}
        if solo_blocchi is not None or self.solo_riga:
            return

        # zone scartate, figure, zone dimenticate, testo fuori da ogni zona
        scartate = {(s["p"], s["i"], s["s"]): s for s in self.mappa["scartati"]}
        # un testo scartato che si ripete (a meno delle cifre) in almeno due pagine e' un'intestazione, o un timbro nel margine.
        # Di una scritta di traverso il PDF puo' dare le lettere in un ordine diverso da pagina a pagina: contano quali sono
        def quale_scarto(testo: str) -> str:
            return "".join(sorted(pdf2md.chiave(testo).replace(" ", "")))
        pagine_scarto: dict[str, set[int]] = collections.defaultdict(set)
        for p in self.mappa["pagine"]:
            dentro, _ = assegnati[p]
            for (i, s), idx in dentro.items():
                if (p, i, None) in scartate or (p, i, s) in scartate:
                    pagine_scarto[quale_scarto(self.pagina(p).zona(idx))].add(p)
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
                    if not n_forti or sc.get("motivo") == "figura":   # cio' che e' uscito con una figura lo guarda testi_tolti
                        continue
                    if len(pagine_scarto[quale_scarto(testo)]) >= 2:
                        self.stat["caratteri scartati: intestazioni ripetute"] += n_forti
                    elif numero_di_pagina(testo):
                        self.stat["caratteri scartati: numeri di pagina"] += n_forti
                    else:
                        self.stat["caratteri scartati: testi unici (da guardare)"] += n_forti
                        self.punto("testo scartato", p, fg["bbox"], None, testo, "(non presente)",
                                   f"MinerU l'ha classificato '{sc['tipo']}' e non e' entrato nel .md: "
                                   "va confermato che non e' contenuto del documento", giallo=idx)
                elif fg["padre"] in ("image", "chart") and fg["tipo"].endswith("_body"):
                    self.stat["caratteri dentro figure (non verificabili)"] += n_forti
                elif n_forti:
                    self.stat["caratteri in zone non usate"] += n_forti
                    self.punto("zona non usata", p, fg["bbox"], None, pg.zona(idx),
                               "(non presente)", f"zona di tipo '{fg['tipo']}' letta da MinerU ma assente dal .md",
                               giallo=idx)
            # una scritta di lato sta in una nota con il testo del PDF stesso: non c'e' una lettura da confrontare
            di_lato = {n for e in self.elementi for q in e.get("di_lato") or () if e["fonti"][0]["p"] == p for n in fuori if not pg.dritto[n] and q[0] - 0.003 <= pg.cx[n] <= q[2] + 0.003 and q[1] - 0.003 <= pg.cy[n] <= q[3] + 0.003}
            self.stat["caratteri di una scritta di lato, in nota con il testo del PDF"] += len(di_lato)
            self.fuori_zona(p, [n for n in fuori if n not in di_lato])
        self.testi_tolti(assegnati)
        self.figure_da_guardare()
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
                pezzi = getattr(pg, "codici_dei_pezzi", {})
                rotti += [(f["p"], n, f["bbox"]) for n, c in ((n, pezzi.get(n, c)) for n, c in enumerate(pg.originale))
                          if (ord(c) < 32 and c not in "\r\n\t" or c == "\x7f") and n not in getattr(pg, "filigrana", ())
                          and x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002]
            f0 = self.elementi[k]["fonti"][0]
            # U+0002 e' il trattino a fine riga, che pdf2md non scrive «�»: il segno del ritaglio non lo conta. Lo stesso codice
            # lo ha anche un carattere del font che non ne ha uno, un «×» o un «−», e li' il PDF dice che la traduzione non e'
            # riuscita. La finestra del PDF, da cui viene l'identificativo del punto, si prende come prima, perche' una
            # risposta gia' data lo ritrovi
            senza_trattini = [x for x in rotti if self.pagina(x[0]).originale[x[1]] != "\x02" or self.pagina(x[0]).err[x[1]]]
            for j, q in enumerate(pos):
                p, fuoco, bbox = rotti[j] if len(rotti) == len(pos) else (f0["p"], None, f0["bbox"])
                suoi = [senza_trattini[j]] if len(senza_trattini) == len(pos) else \
                    [x for x in senza_trattini if x[0] == p]
                if fuoco is None and len(suoi) == 1 and suoi[0][0] == p:
                    bbox = suoi[0][2]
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
                           c=(c[:300] or None), proposta=prop,
                           # se non si sa quale dei caratteri rotti del blocco sia, si segnano tutti
                           caratteri=[n for _, n, _ in suoi], nel_blocco=q,
                           # il punto tiene la sua pagina, che entra nell'identificativo, e il segno dice la sua
                           altrove=suoi[0][0] if suoi and suoi[0][0] != p else None)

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
        self.segni_detti, self.meno_pari = set(), True
        uguali = self.segni_testo(g, assegnati, dove, coperte)
        # gli esponenti si guardano se i meno tornano nel conto, anche dove un altro segno e' diverso; se no il confronto dei segni ne ha gia' detto uno
        guarda = uguali is not None and (uguali or self.meno_pari)
        # i meno che nel testo mancano a un numero, e quelli che un numero ha di troppo, senza che l'altro posto si trovi nel testo
        mancano, avanzano = self.segni_sicuri(g, assegnati, uguali) if uguali is not None else ([], [])
        self.trattini_fra_cifre(g, a, b, dove, coperte, formule, sorgenti)
        self.punteggiatura_testo(g, assegnati, dove, coperte, ops)
        self.altezze_della_prosa(g, dove, b_pos, a2b, formule)
        # apici e pedici delle formule in linea
        if not getattr(self, "sostituzioni", {}):
            per_formula = {(fs, fe): src for (fs, fe), src in zip(formule, sorgenti)}
            persi, di_troppo = [], []   # gli esponenti di una formula che hanno perso il meno, e quelli che ne hanno uno che la pagina non stampa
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
                # l'apice di una lettera che sta fuori dalla formula, «kg$^{-1}$», si confronta con lei
                nucleo, da = self.md[k][max(0, pos - 1):pos], n0
                if src.lstrip()[:1] in ("^", "_") and a0 and dove[a0 - 1][0] == p0 and forte(nucleo) and norm(pg.ch[dove[a0 - 1][1]]) == norm(nucleo):
                    da = dove[a0 - 1][1]
                nel_pdf = livelli_pdf(pg, list(range(da, n1 + 1)), normale)
                formula = (nucleo if da != n0 else "") + src
                # un meno che la pagina stampa in apice e il .md ha solo sulla riga: «10⁻³» non e' «−10³»
                alti = [m for m in range(da, n1 + 1) if pg.ch[m] in MENO and m not in pg.citazioni and livello_dal_vicino(pg, m) == "sup"]
                segni = [livello for c, livello, _ in livelli_latex(formula, False, "−-") if c in ("−", "-")]
                if alti and segni and set(segni) == {"base"}:
                    self.punto("apice/pedice", p0, self.bbox_di(g["zone"])[1], k, pg.contesto(alti[0], 30, 30), f"${src}$",
                               f"'−': nel PDF è {NOMI_LIVELLO['sup']}, nel .md è {NOMI_LIVELLO['base']}", fuoco=alti[0], caratteri=alti)
                elif guarda and alti and not MENO_ANCHE_SU & set(latex_visibile(formula)):
                    persi.append((p0, alti[0]))
                elif guarda and "sup" in segni:
                    if not self.un_meno_li(p0, da, n1):
                        di_troppo.append((k, pos))
                    elif alti:
                        senza, in_piu = self.esponenti_scambiati(p0, da, n1, formula)
                        persi += [(p0, m) for m in senza]
                        di_troppo += [(k, pos)] * (in_piu and not senza)
                for n, c, la, lb in confronta_livelli(nel_pdf, livelli_latex(formula, display=False), chiuse_in_riga(pg, range(da, n1 + 1))):
                    if self.nel_suo_livello(pg, n, la, lb):
                        continue
                    # il grado e il primo non hanno un nucleo: sono nel tratto come sono stampati. Se non si trova il
                    # carattere, il segno va sulla lettera che lo porta
                    posti = (posti_del_livello(nel_pdf, n, c, la) if n is not None else []) \
                        or [m for m in range(n0, n1 + 1) if c == "° o ′" and pg.ch[m] in "°º∘′'"] or ([n] if n is not None else [])
                    n = n if n is not None else n0
                    self.punto("apice/pedice", p0, self.bbox_di(g["zone"])[1], k, pg.contesto(n, 30, 30),
                               f"${src}$", f"'{c}': nel PDF è {NOMI_LIVELLO[la]}, nel .md è {NOMI_LIVELLO[lb]}",
                               fuoco=n, caratteri=posti)
            # i meno tornano nel conto, e quello di un esponente sta su un altro numero; cio' che il confronto dei segni ha gia' detto non si ripete
            for x in [*persi, *(mancano if persi or di_troppo else ())]:
                if ("pagina", *x) not in self.segni_detti:
                    self.punto_dei_segni(g, [("−", *x)], [])
            for x in [*di_troppo, *(avanzano if persi or di_troppo else ())]:
                if ("md", *x) not in self.segni_detti:
                    self.punto_dei_segni(g, [], [("−", *x)])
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
            # i caratteri del PDF che non tornano: in un tratto di testo tutti, in una formula quelli che il .md non ha
            quali = posti_dei_soli(a[a0:a1], b[b0:b1], d["solo_a"]) if d["dove"] == "formula" else range(a1 - a0)
            caratteri = [] if da_mineru or not dove else [n for pp, n in (dove[a0 + i] for i in quali) if pp == p]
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
                           proposta=prop, caratteri=caratteri, dubbio=bool(d["solo_a"]))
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
                # la lettera accentata del .md e' quella che la pagina mostra: il PDF scrive l'accento a parte, e il confronto
                # vede la sola lettera
                if dove and not da_mineru and self.solo_accenti(dove, a0, a1, b, b0, b1, ops):
                    self.stat["lettere accentate: nel PDF l'accento e' scritto a parte"] += 1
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
                           f"{Verifica.marca_dei_sospesi(self, prop)}", c=c, fuoco=fuoco, proposta=prop,
                           caratteri=caratteri)

    def solo_accenti(self, dove: list, a0: int, a1: int, b: str, b0: int, b1: int, ops: list) -> bool:
        """Il tratto del PDF, con ogni segno diacritico scritto a parte sulla sua lettera, e' quello del .md? Un segno e' una
        lettera anche lui per il confronto («Cuˇ ˇcek»: il primo e' della C, il secondo della c). Uno la cui lettera sta fuori dal
        tratto conta solo se il .md ha accentata anche quella: se no l'accento manca davvero. E nemmeno un segno li' accanto puo'
        restare nel .md scritto a parte, come nel PDF, con la sua lettera senza accento: «Cuˇ ček» non e' «Čuček», e li' le due
        letture portano gli stessi caratteri, senza una differenza che lo dica."""
        if a0 >= a1:
            return False   # il PDF li' non ha niente: qualcosa che il .md ha in piu', anche in fondo al testo
        nel_tratto = {x for x in dove[a0:a1]}
        dove_sta = {x: i for i, x in enumerate(dove)}

        def nel_md(i: int) -> str:
            for t, i1, i2, j1, j2 in ops:
                if i1 <= i < i2:
                    return b[j1 + i - i1] if t == "equal" or i2 - i1 == j2 - j1 else ""
            return ""

        # le lettere accanto, nella stessa pagina, a cui la pagina stampa un segno scritto a parte: il .md deve portarle accentate.
        # Si guardano le lettere, e non i segni, perche' un segno come «˙» il confronto non lo conta
        for i in [*range(max(0, a0 - 4), a0), *range(a1, min(len(dove), a1 + 4))]:
            pp, n = dove[i]
            nuda = self.pagina(pp).ch[n]
            if pp == dove[a0][0] and self.pagina(pp).con_l_accento(n) != nuda and nel_md(i) == nuda:
                return False
        lettere, accentate = "", False
        for pp, n in dove[a0:a1]:
            pg = self.pagina(pp)
            if pg.ch[n] in ACCENTI_SULLA_LETTERA:
                j = pg.lettera_dell_accento(n)
                if j is None or (pp, j) not in nel_tratto and nel_md(dove_sta.get((pp, j), -1)) != pg.con_l_accento(j):
                    return False
                accentate = True
                continue
            x = pg.con_l_accento(n)
            accentate = accentate or x != pg.ch[n]
            lettere += x
        return accentate and lettere == b[b0:b1]

    def trattini_ai_bordi(self, p: int, n0: int, n1: int, k: int, pos: int) -> list[int]:
        """I trattini della pagina accanto alla prima lettera di una formula in linea, n0, o all'ultima, n1, che il .md ha dentro la formula,
        «$-COO^{-}$»: sono suoi segni come gli altri. Ognuno conta una volta: se il .md ne ha gia' uno fuori, «chitosan- $-Al$», quello della
        pagina e' lui, e la formula ne ha uno di troppo."""
        pg, formula = self.pagina(p), DOLLARO.match(self.md[k], pos)
        segni = [(c in MENO, livello) for c, livello, _ in livelli_latex(formula.group(1), False, "−-")] if formula else []
        testa = sum(1 for _ in itertools.takewhile(lambda x: x[0], segni))
        coda = sum(1 for _ in itertools.takewhile(lambda x: x == (True, "base"), reversed(segni)))
        # il .md senza le sue formule, e senza il trattino di una voce d'elenco, che la pagina scrive a modo suo
        testo = DOLLARO.sub(lambda m: "x" * len(m.group()), re.sub(r"(?m)^( *)- ", r"\1  ", self.md[k]))
        out = []
        for quanti, nella_pagina, nel_md in ((testa, range(n0 - 1, -1, -1), testo[:pos][::-1]),
                                             (coda, range(n1 + 1, len(pg.ch)), testo[formula.end():] if formula else "")):
            if quanti:
                # fra la formula e la lettera che le sta accanto
                suoi = [n for n in itertools.takewhile(lambda n: not pg.ch[n].isalnum(), nella_pagina) if pg.ch[n] in MENO and not trattino_in_apice(pg, n)]
                fuori = sum(c in MENO for c in itertools.takewhile(lambda c: not c.isalnum(), nel_md))
                out += suoi[:max(0, min(quanti, len(suoi) - fuori))]
        return out

    def trattini_fra_cifre(self, g: dict, a: str, b: str, dove: list, coperte: list, formule: list, sorgenti: list):
        """Un trattino fra due cifre che la pagina stampa e il .md non ha, «10–20» letto «1020», o che ha solo il .md: le cifre sono le stesse,
        il numero no, e il confronto dei segni non conta un trattino della riga. A fine riga vale lo stesso: un numero non si spezza con un
        trattino, e un intervallo o un identificativo lo tengono. Quelli che gia' contano come meno sono di segni_testo."""
        if any(z in getattr(self, "sostituzioni", {}) for z in g["zone"]):
            return
        _, b_pos, a2b = self.allineamento
        in_formula = {(p0, n) for a0, a1, _, _ in coperte if a1 > a0 and a1 - 1 < len(dove) for (p0, n0), (p1, n1) in [(dove[a0], dove[a1 - 1])]
                      if p0 == p1 for n in range(n0, n1 + 1)}
        di_formula = {j: (fs, src) for (fs, fe), (_, _, src) in zip(formule, sorgenti) for j in range(fs, fe)}
        for i in range(len(a) - 1):
            j, (p, n), (p1, n1) = a2b.get(i), dove[i], dove[i + 1]
            if j is None or a2b.get(i + 1) != j + 1 or not (a[i].isdigit() and a[i + 1].isdigit()) or p != p1 or not n < n1 <= n + 12:
                continue
            (k, da), (k1, al), qui, dopo = b_pos[j], b_pos[j + 1], di_formula.get(j), di_formula.get(j + 1)
            if k != k1:
                continue
            pg = self.pagina(p)
            # nel PDF, quelli che il confronto dei segni non conta: dentro una formula ogni trattino e' un segno
            stampati = [m for m in range(n + 1, n1) if (trattino_del_pdf(pg, m) or TRATTINO_FRA_CIFRE.match(pg.ch[m] or " "))]
            contati = [m for m in stampati if (p, m) in in_formula or trattino_in_apice(pg, m) or segno(pg.ch[m], False, pg.ch[m - 1], pg.ch[m + 1]) == "−"]
            # nel .md, il testo fra le due cifre: senza indirizzi ne' commenti, e con i segni che una formula ha al bordo
            if qui:
                vista = re.sub(r"\s+", "", latex_visibile(qui[1]))
                testa, da = vista[forti_di(vista)[j - qui[0]][1] + 1:], da + len(qui[1]) + 1
            else:
                testa = ""
            coda = "" if not dopo else (lambda v: v[:forti_di(v)[0][1]])(re.sub(r"\s+", "", latex_visibile(dopo[1])))
            mezzo = re.sub(r"<!--.*?-->|\n\s*[-*+] ", " ", re.sub(r"\]\((?:[^()\s]|\([^()\s]*\))*\)", "]", self.md[k][da + 1:al]), flags=re.S)
            nel_md = TRATTINO_FRA_CIFRE.search(testa + mezzo + coda)
            attaccate = not "".join(pg.ch[n + 1:n1]).strip() and abs(pg.base[n1] - pg.base[n]) < 0.5 * pg.taglia[n] \
                and (pg.x0[n1] - pg.x1[n]) * pg.w < 0.2 * pg.taglia[n]
            solo_md = next((da + 1 + m.start() for m in TRATTINO_FRA_CIFRE.finditer(self.md[k][da + 1:al])
                            if segno(m.group(), False, "0", "0") != "−"), None) if attaccate and nel_md else None
            if not (stampati and not contati and not nel_md) and solo_md is None:
                continue
            m, pos = (stampati[0], al) if stampati else (n1, solo_md)
            prop = None if qui or dopo else self.proposta(p, m, m + (1 if stampati else 0), k, pos, pos + (0 if stampati else 1))
            if prop and not stesse_lettere(prop["prima"], prop["dopo"]):
                prop = None
            self.stat["trattini fra due cifre diversi"] += 1
            self.punto("segno", p, self.bbox_di(g["zone"])[1], k, pg.contesto(m, 40, 40), self.md[k][max(0, pos - 40): pos + 40].replace("\n", " "),
                       f"segni solo nel PDF: '{'–' if stampati else ''}'  solo nel .md: '{'' if stampati else self.md[k][pos]}'", c=self.c_vicino(p, m),
                       fuoco=m, proposta=prop, caratteri=stampati[:1])

    def segni_testo(self, g: dict, assegnati, dove: list, coperte: list) -> bool | None:
        """Segni chiave (= + − ± × < > ...) del testo e delle formule in linea: stessi segni, stesso ordine. Rende se lo sono, o se cio' che e' diverso
        va bene lo stesso e non apre un punto, come un trattino a capo che il documento non decide; None se qui il confronto non si puo' fare."""
        sost = getattr(self, "sostituzioni", {})
        if any(z in sost for z in g["zone"]):
            # una parte del gruppo non ha testo nel PDF: qui il confronto dei segni non si puo' fare, e i conteggi lo dicono
            self.stat["gruppi senza il confronto dei segni (una zona senza testo nel PDF)"] += 1
            return None
        # caratteri del PDF che stanno dentro una formula in linea (secondo l'allineamento delle lettere)
        in_formula: set = set()
        for a0, a1, fs, _ in coperte:
            if a1 > a0 and a1 - 1 < len(dove):
                (p0, n0), (p1, n1) = dove[a0], dove[a1 - 1]
                if p0 == p1:
                    in_formula.update((p0, n) for n in [*range(n0, n1 + 1), *self.trattini_ai_bordi(p0, n0, n1, *self.allineamento[1][fs])])
        sb = [(x, k, pos) for k in g["md"] for x, pos in segni_md(self.md[k], self.elementi[k]["tipo"])]
        sa = []
        for p, i, s in g["zone"]:
            pg = self.pagina(p)
            for n in assegnati[p][0].get((i, s), []):
                if (trattino_del_pdf(pg, n) or trattino_dopo_legatura(pg, n)) and (p, n) not in in_formula:
                    x = self.trattino_a_capo(pg, n) if trattino_del_pdf(pg, n) else \
                        self.trattino_a_capo(pg, n, tradotto=True)
                    if x:
                        sa.append((x, p, n))
                    continue
                in_apice = "" if (p, n) in in_formula else self.meno_in_apice(p, n, sb)
                for c in pg.ch[n]:
                    x = in_apice or segno(c, (p, n) in in_formula, pg.ch[n - 1] if n else "", pg.ch[n + 1] if n + 1 < len(pg.ch) else "")
                    if x:
                        sa.append((x, p, n))
        a, b, via_a = "".join(x[0] for x in sa), "".join(x[0] for x in sb), set()
        if getattr(self, "allineamento", None) and ("−" in a + b or "‐" in a + b):
            via_a, via_b = self.stesso_trattino(sa, sb, in_formula)
            sa, sb = [x for x in sa if x[1:] not in via_a], [x for x in sb if x[1:] not in via_b]
            a, b = "".join(x[0] for x in sa), "".join(x[0] for x in sb)
        if self.solo_riga:
            print("segni A:", [(x, self.pagina(p).contesto(n, 12, 12)) for x, p, n in sa])
            print("segni B:", [(x, self.md[k][max(0, pos - 12):pos + 12]) for x, k, pos in sb])
        self.stat["segni chiave confrontati nel testo"] += len(a)
        if a == b:
            return True
        self.meno_pari = a.count("−") + a.count("⁻") == b.count("−")

        def lettere(s: str) -> str:
            return "".join(c for c in s if c.isalnum()).lower()

        # ogni segno si riconosce dalle lettere che ha intorno: cosi', tra segni uguali, si trova quello giusto
        ka = [x + lettere("".join(self.pagina(p).ch[max(0, n - 40):n]))[-8:]
              + lettere("".join(self.pagina(p).ch[n + 1:n + 20]))[:4] for x, p, n in sa]
        kb = [x + lettere(self.md[k][max(0, pos - 40):pos])[-8:] + lettere(self.md[k][pos + 1:pos + 20])[:4]
              for x, k, pos in sb]
        sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
        contati = {(p, n) for _, p, n in sa} | via_a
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
            nel_md = [(x, self.ancora_md(k, pos)) for x, k, pos in sb[j1:j2]]
            nel_pdf = [(x, self.ancora_pdf(p, n), self.ancora_della_formula(p, n)) for x, p, n in sa[i1:i2]]
            # un segno in coda a una formula - «Ca++» - nel PDF ha dopo di se' la parola che segue, e nel .md il posto della
            # formula: vale questo, dove il .md ha li' lo stesso segno e non ne ha uno uguale sulla parola
            ancore = [formula if formula and (x, formula) in nel_md and (x, dopo_) not in nel_md else dopo_ for x, dopo_, formula in nel_pdf]
            stretti = tratti_per_ancora([x[0] for x in sa[i1:i2]], ancore, [x for x, _ in nel_md], [n for _, n in nel_md])
            diversi += [(i1 + x1, i1 + x2, j1 + y1, j1 + y2) for x1, x2, y1, y2 in stretti]
        if self.solo_riga:
            print("tratti diversi:", [(a[i1:i2], b[j1:j2]) for i1, i2, j1, j2 in diversi])
        tornano = True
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
            da, db = sa[i1:i2], sb[j1:j2]
            # lo strato di testo di una scansione legge male una lettera, «8-D» per «β-D», e li' il trattino non conta fra i suoi segni: la pagina lo ha
            if not da and all(x == "‐" and (q := self.da_md_a_pdf(kk, pos)) and any(
                    self.pagina(q[0]).ch[m] in MENO and (q[0], m) not in contati for m in range(max(0, q[1] - 3), q[1])) for x, kk, pos in db):
                continue
            # il meno di un esponente, «day⁻¹», che la pagina stampa con un carattere senza codice: un segno alzato c'e', e quale sia non si sa
            if not da and all(x in "−‐" and (q := self.da_md_a_pdf(kk, pos)) and q[1] and pdf2md.SENZA_CODICE.fullmatch(self.pagina(q[0]).ch[q[1] - 1])
                              and livello_dal_vicino(self.pagina(q[0]), q[1] - 1) == "sup" for x, kk, pos in db):
                continue
            if dubbi:
                # il trattino in dubbio non e' la differenza, e puo' stare a molte righe dai segni che lo sono: il punto
                # nasce li', e la persona non legge un segno che e' solo di questo programma
                veri = [x for x in da if x[0] != "ʔ"]
                altri = [o for o in difflib.SequenceMatcher(None, [x[0] for x in veri], [x[0] for x in db],
                                                            autojunk=False).get_opcodes() if o[0] != "equal"]
                if altri:
                    da, db = veri[altri[0][1]:altri[-1][2]], db[altri[0][3]:altri[-1][4]]
            self.punto_dei_segni(g, da, db)
            tornano = False
        return tornano

    @functools.cached_property
    def font_che_sanno(self) -> set[str]:
        """I font di cui ci si fida anche per un segno della tastiera: quelli che nel documento scrivono le parole, quattro lettere di fila, e quelli che portano un
        segno fuori dai codici della tastiera, «±», «×», «−». Un font di simboli che non fa ne' una cosa ne' l'altra scrive «/» con il codice di «=», e la
        virgola con quello di «;»."""
        sanno = set()
        for pg in map(self.pagina, self.mappa["pagine"]):
            fila = 0
            for n, c in enumerate(pg.originale):
                fila = 0 if not c.isalpha() or pg.err[n] else fila + 1 if fila and pg.font[n] == pg.font[n - 1] else 1
                if fila == 4 or ("\u2190" <= c < "\u2300" or c in tuple("°◦±×÷·℃℉")) and not pg.err[n]:
                    sanno.add(pg.font[n])
        return sanno

    def segno_certo(self, p: int, n: int) -> bool:
        """Se il carattere n e' proprio il segno che il suo codice dice, e si sa dove sta: lo ha tradotto la tabella dei simboli, o il suo font lo sa dire. Una
        parentesi alta, o un suo pezzo, abbraccia piu' righe, e non dice di quale lettera e'. Un cerchietto sopra una lettera, «Å», e' il suo accento; e uno
        staccato, che non segue un numero, apre la voce di un elenco, «◦ voce», o compone due funzioni."""
        pg = self.pagina(p)
        staccato = not any(0 <= k < len(pg.ch) and pg.ch[k].strip() and abs(pg.cx[k] - pg.cx[n]) * pg.w < 1.5 * (pg.taglia[n] or 10) for k in (n - 1, n + 1))
        if pg.lettera_dell_accento(n) is not None or segno_unico(pg.ch[n]) == "°" and staccato and not (n > 1 and pg.ch[n - 2].isdigit()):
            return False
        return n in pg.tradotti or not pg.err[n] and pg.ch[n] not in PEZZI_DI_PARENTESI and pg.ch[n] != PEZZO and pg.font[n] in self.font_che_sanno and (
            pg.inchiostro.get(n, (0, 0))[1] * pg.h <= 1.5 * (pg.taglia[n] or 10))

    def segni_del_vuoto(self, p: int, prima: int | None, dopo: int | None, stampati: list[int], scritti: list[str], quali: set[str]) -> tuple[list[int], list[int]]:
        """Fra due lettere vicine, o davanti alla prima e dopo l'ultima, i segni di «quali» che ha uno solo fra la pagina e il .md: gli indici in «stampati»,
        i caratteri della pagina che stanno li', e quelli in «scritti», i segni del .md. Si dice solo cio' che si sa: quello che ha solo la pagina se il
        suo carattere e' proprio quel segno; quello che ha solo il .md se la pagina li' non ha niente, ne' un carattere ne' dell'inchiostro, o ha un altro
        segno, certo anche lui. Lo strato di testo di una scansione scrive il grado «"», «*», «^»: un segno della tastiera non lo smentisce."""
        pg = self.pagina(p)
        forma = [segno_unico(pg.ch[n]) or "\ufffd" for n in stampati]
        restano, soli = collections.Counter(scritti), []
        for i, x in enumerate(forma):
            if restano[x] > 0:
                restano[x] -= 1
            else:
                soli.append(i)
        # lo strato di testo puo' scrivere un segno alzato dopo la lettera che ha dietro: sta fra le due se la pagina lo stampa li'
        dopo_di = lambda n, m: pg.dritto[n] and abs(pg.cy[m] - pg.cy[n]) < 0.6 * pg.alt[m] and pg.cx[m] < pg.cx[n]  # noqa: E731
        certi = {i for i, n in enumerate(stampati) if i in soli and forma[i] != "\ufffd" and self.segno_certo(p, n)
                 and not (prima is not None and dopo_di(prima, n)) and not (dopo is not None and dopo_di(n, dopo))}
        persi = [i for i in soli if forma[i] in quali and i in certi]
        troppi = [j for j in range(len(scritti) - 1, -1, -1) if scritti[j] in quali and restano[scritti[j]] > 0 and not restano.subtract([scritti[j]])]
        if troppi and (certi != set(soli) or not soli and self.macchia_nel_vuoto(p, prima, dopo)):
            troppi = []
        if any(ord(pg.ch[stampati[i]][0]) < 0x80 and stampati[i] not in pg.tradotti for i in soli):
            troppi = [j for j in troppi if scritti[j] != "°"]
        return persi, sorted(troppi)

    def esponenti_scambiati(self, p: int, a: int, b: int, formula: str) -> tuple[list[int], bool]:
        """Dentro una formula sola, gli esponenti della pagina fra i caratteri a e b contro quelli del .md, ognuno con il suo segno e le sue cifre, senza guardare in che ordine stanno:
        i meno della pagina che nel .md il loro esponente non ha, e se il .md ne ha su un esponente che sulla pagina non ne ha. Niente dove le cifre degli esponenti non sono le stesse
        da tutte e due le parti, o un carattere non dice quale segno e': li' la pagina non si legge con certezza."""
        pg, stampati, scritti, voci = self.pagina(p), [], [], livelli_latex(formula, False, "".join(MENO_ANCHE_SU))
        alto = lambda m: (ALTEZZA_SCRITTA.get(pg.ch[m]) or "sup" * (pg.ch[m] == "⁻") or livello_dal_vicino(pg, m)) == "sup"  # noqa: E731
        # il meno con cui la formula comincia, «m $^{-2}$», o finisce, «SO$_4^{2-}$», non e' una lettera, e sulla pagina sta appena fuori dalle sue
        for passo, voce in ((-1, voci[0]), (1, voci[-1])) if voci else ():
            if voce[0] in MENO_ANCHE_SU and voce[1] == "sup":
                da = a if passo < 0 else b
                m = next((m for m in range(da + passo, da + 4 * passo, passo) if 0 <= m < len(pg.ch) and pg.ch[m].strip()), None)
                if m is not None and alto(m):
                    a, b = min(a, m), max(b, m)
        if any(not (c.isalnum() or c.isspace() or c in SEGNI_CHIARI or c in MENO_ANCHE_SU) for m in range(a, b + 1) for c in pg.ch[m]):
            return [], False
        aperto = False
        for m in range(a, b + 1):
            if not (pg.ch[m] in MENO_ANCHE_SU or pg.ch[m].isalnum()):
                continue
            if su := alto(m):
                stampati += [] if aperto else [[]]
                stampati[-1].append(m)
            aperto = su
        aperto = False
        for c, livello, _ in voci:
            if livello == "sup":
                scritti += [] if aperto else [""]
                scritti[-1] += "−" if c in MENO_ANCHE_SU else c
            aperto = livello == "sup"
        # di ogni esponente le cifre, e se ha un meno
        della_pagina = [("".join(norm(pg.ch[m]) for m in x if pg.ch[m] not in MENO_ANCHE_SU), any(pg.ch[m] in MENO_ANCHE_SU for m in x)) for x in stampati]
        del_md = [(x.replace("−", ""), "−" in x) for x in scritti]
        if collections.Counter(x for x, _ in della_pagina) != collections.Counter(x for x, _ in del_md):
            return [], False
        restano, senza = collections.Counter(del_md), []
        for x, posti in zip(della_pagina, stampati):
            if restano[x] > 0:
                restano[x] -= 1
            elif x[1]:
                senza.append(next(m for m in posti if pg.ch[m] in MENO_ANCHE_SU))
        return senza, any(meno and n > 0 for (_, meno), n in restano.items())

    def un_meno_li(self, p: int, a: int, b: int) -> bool:
        """Se la pagina ha un meno, o un carattere che puo' esserlo perche' non dice quale segno e', fra i caratteri da a a b, subito dopo di loro, come la carica di
        «Cl⁻», o nel posto che occupano: lo strato di testo puo' scriverlo lontano."""
        pg = self.pagina(p)
        meno = lambda m: any(not (c.isalnum() or c.isspace() or c in SEGNI_CHIARI) for c in pg.ch[m])  # noqa: E731
        if any(map(meno, range(a, b + 1))) or any(map(meno, itertools.takewhile(lambda m: not pg.ch[m].isalnum(), range(b + 1, len(pg.ch))))):
            return True
        suoi = [m for m in range(a, b + 1) if pg.ch[m].strip()]
        intorno = 0.6 * max(pg.taglia[m] for m in suoi) / pg.w
        sinistra, destra = min(pg.x0[m] for m in suoi) - intorno, max(pg.x1[m] for m in suoi) + intorno
        su, giu = min(pg.cy[m] - pg.alt[m] / 2 for m in suoi), max(pg.cy[m] + pg.alt[m] / 2 for m in suoi)
        return any(sinistra <= pg.cx[m] <= destra and su <= pg.cy[m] <= giu and meno(m) for m in range(len(pg.ch)))

    def macchia_nel_vuoto(self, p: int, prima: int | None, dopo: int | None) -> bool:
        """Se la pagina stampa qualcosa fra due lettere vicine, o accanto a una, che lo strato di testo non dice: un segno disegnato. Dove le due non stanno
        sulla stessa riga, o la pagina e' girata, non si sa, e vale come se ci fosse."""
        if not getattr(self, "doc", None):
            return False
        pg, corpo = self.pagina(p), max(self.pagina(p).taglia[n] for n in (prima, dopo) if n is not None) or 10
        if getattr(pg, "ruotata", False) or not all(pg.dritto[n] for n in (prima, dopo) if n is not None) or None not in (prima, dopo) and (
                abs(pg.base[prima] - pg.base[dopo]) > 0.6 * corpo or pg.x0[dopo] < pg.x0[prima]):
            return True
        sinistra = pg.x1[prima] * pg.w + 0.5 if prima is not None else pg.x0[dopo] * pg.w - 1.2 * corpo
        destra = pg.x0[dopo] * pg.w - 0.5 if dopo is not None else pg.x1[prima] * pg.w + 1.2 * corpo
        cy = pg.cy[dopo if prima is None else prima] * pg.h
        return destra - sinistra > 0.1 * corpo and self.macchiato(p, sinistra / pg.w, (cy - 0.55 * corpo) / pg.h, destra / pg.w, (cy + 0.55 * corpo) / pg.h)

    def segni_nel_testo(self, p: int, prima: int | None, dopo: int | None, stampati: list[int], da: tuple[int, int] | None, a: tuple[int, int] | None, testi: dict[int, str]) -> tuple[list, list]:
        """Fra due lettere vicine della pagina p, prima e dopo, che nel .md stanno in da e in a, fuori dalle formule: quali ALTRI_SEGNI, e quali primi, ha solo la pagina, e quali solo il
        .md, di cui testi sono i blocchi senza gli indirizzi. La barra conta fra due cifre, due unita' o due lettere sole, anche con l'esponente o l'indice; il punto in mezzo fra due
        cifre, perche' «kg m» e «kg·m» sono lo stesso prodotto; la tilde davanti a una cifra; il primo e il secondo dopo una lettera o una cifra, comunque il .md li scriva. Come per
        gli altri segni si dice solo cio' che si sa, e sulla riga delle due lettere: a capo un segno puo' aprire una voce d'elenco. Un punto in mezzo che ha solo il .md non si dice: e'
        piccolo, e uno strato di testo rovinato lo perde, «3·10⁵» scritto «310^»."""
        pg, (k, fine) = self.pagina(p), a or (da[0], len(testi[da[0]]))
        testo, inizio = testi[k], da[1] + 1 if da else 0
        tratto = testo[inizio:fine]
        if not (IN_ALTRI_SEGNI & set(tratto) or "$" in tratto or any(pg.ch[n] in IN_ALTRI_SEGNI for n in stampati)):
            return [], []
        if da is not None and (da[0] != k or da == a or prima == dopo) or any(m.start() <= x[1] < m.end() for x in (da, a) if x for m in DOLLARO.finditer(testo)):
            return [], []
        visto, corpo = DOLLARO.sub(lambda m: latex_visibile(m.group(1)), tratto), max(pg.taglia[n] for n in (prima, dopo) if n is not None) or 10
        if "\n" in tratto or None not in (prima, dopo) and abs(pg.base[prima] - pg.base[dopo]) > 0.6 * corpo:
            return [], []
        cifre = [n is not None and pg.ch[n].isdigit() for n in (prima, dopo)]

        def di_misura() -> bool:
            """Se da ogni lato della barra c'e' una cifra, un'unita' o una lettera sola."""
            parole = SIMBOLO_IN_CODA.search(testo[:inizio]), SIMBOLO_IN_TESTA.match(testo[fine:])
            return None not in (prima, dopo) and all(c or m and (len(m[1]) == 1 or UNITA.fullmatch(m[1])) for c, m in zip(cifre, parole))

        def certo(n: int) -> bool:
            """Se la pagina stampa quel segno di certo, e fra le due lettere: lo strato di testo puo' scriverlo dopo."""
            return self.segno_certo(p, n) and (prima is None or pg.cx[prima] <= pg.cx[n]) and (dopo is None or pg.cx[n] <= pg.cx[dopo])

        def dove_sta(modi) -> int:
            """La posizione nel .md del primo di quei segni, o della formula che lo porta."""
            return inizio + next((q for q, c in enumerate(tratto) if c in modi and not any(m.start() <= q < m.end() for m in formule)),
                                 next((m.start() for m in formule if any(c in modi for c in latex_visibile(m.group(1)))), 0))
        formule = [*DOLLARO.finditer(tratto)]
        conta = {"/": di_misura, "·": lambda: all(cifre), "~": lambda: cifre[1]}
        persi, troppi = [], []
        for segno_, (modi, altri) in ALTRI_SEGNI.items():
            suoi, nel_md = [n for n in stampati if pg.ch[n] in modi], any(c in modi for c in visto)
            if bool(suoi) == nel_md or not conta[segno_]():
                continue
            if suoi and not any(c in altri for c in visto) and certo(suoi[0]):
                persi.append((segno_, p, suoi[0]))
            elif nel_md and segno_ != "·" and not stampati and not self.macchia_nel_vuoto(p, prima, dopo):
                troppi.append((segno_, k, dove_sta(modi)))
        # i primi si contano, perche' «f″» si scrive anche con due apostrofi o con le virgolette, e un apostrofo puo' chiudere un discorso: conta il primo vero che uno dei due non ha
        veri, tutti = [n for n in stampati if pg.ch[n] in PRIMI], lambda t: sum(PRIMI.get(c, 0) + COME_PRIMI.get(c, 0) for c in t)
        del_md, della_pagina = [c for c in visto if c in PRIMI], "".join(pg.ch[n] for n in stampati)
        if prima is not None and veri and sum(PRIMI[pg.ch[n]] for n in veri) > tutti(visto) and all(map(certo, veri)):
            persi.append((pg.ch[veri[0]], p, veri[0]))
        elif prima is not None and sum(PRIMI[c] for c in del_md) > tutti(della_pagina) and (
                veri and all(map(certo, veri)) and all(pg.ch[n] in PRIMI or pg.ch[n] in SEGNI_CHIARI and pg.ch[n] not in COME_PRIMI for n in stampati) if stampati else not self.macchia_nel_vuoto(p, prima, dopo)):
            troppi.append((del_md[0], k, dove_sta(PRIMI)))
        return persi, troppi

    def segni_sicuri(self, g: dict, assegnati, uguali: bool):
        """I segni che il confronto di segni_testo non guarda, «%», «‰», «°», il meno di «2.5e-3» e quelli di segni_nel_testo; e, se per lui i segni tornano, il meno che nel testo sta
        davanti a un altro numero, «from −5 to 3» per «from 5 to −3». Ogni altro segno che manca in un posto e avanza a due passi, «25 C°», non si dice, se fra
        i due posti non c'e' una cifra: «5 to 7%» e «5% to 7» sono due numeri diversi. Si guarda
        fra due lettere, o cifre, vicine sulla pagina e nel .md, e ogni posto ha il suo punto: uno non ne copre un altro. Restituisce i meno che mancano a un numero, e quelli che
        un numero ha di troppo, di cui l'altro posto qui non si trova: puo' stare in una formula."""
        dove, b_pos, a2b = self.allineamento
        if not dove or not b_pos:
            return [], []
        # della pagina, i caratteri che stanno prima di ogni lettera, e dopo l'ultima
        stampati: list[list[tuple[int, int]]] = [[] for _ in range(len(dove) + 1)]
        i = 0
        for p, z, x in g["zone"]:
            pg = self.pagina(p)
            for n in assegnati[p][0].get((z, x), []):
                if i < len(dove) and dove[i] == (p, n):
                    if gradi(pg.ch[n]) != pg.ch[n]:
                        stampati[i].append((p, n))
                    while i < len(dove) and dove[i] == (p, n):
                        i += 1
                elif pg.ch[n].strip():
                    stampati[i].append((p, n))
        # del .md, i segni che stanno prima di ogni lettera
        scritti: list[list[tuple[str, int, int]]] = [[] for _ in range(len(b_pos) + 1)]
        corpi = {}   # ogni blocco senza i suoi indirizzi, con le stesse posizioni
        for k in g["md"]:
            corpo, sp = spoglia(self.md[k], self.elementi[k]["tipo"])
            corpo = senza_indirizzi(corpo)
            corpi[k] = self.md[k][:sp] + corpo
            suoi = [j for j, x in enumerate(b_pos) if x[0] == k]
            posti, da = [b_pos[j][1] for j in suoi], suoi[0] if suoi else next((j for j, x in enumerate(b_pos) if x[0] > k), len(b_pos))
            formule = {m.start(): m for m in DOLLARO.finditer(corpo)}
            q = 0
            while q < len(corpo):
                j = da + bisect.bisect_left(posti, sp + q)
                if m := formule.get(q):
                    vista = latex_visibile(gradi(m.group(1)))
                    forti = [x for _, x in forti_di(vista)]
                    for x, c in enumerate(vista):
                        if x not in forti:
                            scritti[j + sum(y < x for y in forti)] += [(u, k, sp + q) for u in segno_unico(c)]
                    q = m.end()
                    continue
                if (k, sp + q) != (b_pos[j] if j < len(b_pos) else None) or gradi(corpo[q]) != corpo[q]:
                    scritti[j] += [(u, k, sp + q) for u in segno_unico(corpo[q])]
                q += 1
        cifra = lambda x: x is not None and self.pagina(x[0]).ch[x[1]].isdigit()  # noqa: E731

        def indice(i: int) -> bool:
            """Se la lettera i sta in alto o in basso, sulla pagina o nel .md."""
            p, n = dove[i]
            k, pos = b_pos[a2b[i]] if i in a2b else (None, 0)
            return bool(livello_dal_vicino(self.pagina(p), n) or k is not None and self.md[k][pos] in ALTEZZA_SCRITTA)
        nel_testo = lambda k, pos: not any(m.start() <= pos < m.end() for m in DOLLARO.finditer(self.md[k]))  # noqa: E731
        trovati, mancano, avanzano = [], [], []
        for i in range(len(dove) + 1):
            prima, dopo = dove[i - 1] if i else None, dove[i] if i < len(dove) else None
            j = a2b.get(i, -1) if dopo else len(b_pos)
            # due lettere prima e due dopo, tutte in fila anche nel .md: una sola, dove ne mancano, si allinea con un'altra uguale
            in_fila = all(a2b.get(i + d) == j + d if 0 <= i + d < len(dove) else not 0 <= j + d < len(b_pos) for d in (-2, -1, 0, 1))
            if not in_fila or prima and dopo and prima[0] != dopo[0]:
                continue
            p = (dopo or prima)[0]
            qui, li = [n for q, n in stampati[i] if q == p], scritti[j]
            pg, capi = self.pagina(p), (prima[1] if prima else None, dopo[1] if dopo else None)
            quali = set("%‰°")
            # «2.5e-3»: un trattino attaccato a una lettera non conta fra i segni del testo
            if i > 1 and cifra(dopo) and pg.ch[prima[1]] in ("e", "E") and cifra(dove[i - 2]) and all(pg.ch[n] != "−" for n in qui) and all(nel_testo(k, pos) for _, k, pos in li):
                quali.add("−")
            persi, troppi = self.segni_del_vuoto(p, *capi, qui, [x for x, _, _ in li], quali)
            altri = self.segni_nel_testo(p, *capi, qui, b_pos[j - 1] if prima else None, b_pos[j] if dopo else None, corpi)
            if persi or troppi or any(altri):
                trovati.append((i, [(segno_unico(pg.ch[qui[x]]), p, qui[x]) for x in persi] + altri[0], [li[x] for x in troppi] + altri[1]))
            elif uguali and cifra(dopo) and nel_testo(*b_pos[j]):
                k, pos = b_pos[j]
                meno_qui = [n for n in qui if n == dopo[1] - 1 and pg.ch[n] in MENO and not (n and pg.ch[n - 1].isalnum())]
                # il meno di un esponente, «10⁻³», sta dopo una cifra; un trattino li' e' un'altra cosa
                meno_li = [x for x in li if x[1:] == (k, pos - 1) and x[0] == "−" and (self.md[k][pos - 1] == "⁻" or not self.md[k][max(0, pos - 2):pos - 1].isalnum())]
                if meno_qui and not any(x[0] in "−~" for x in li):
                    mancano.append((i, k, p, meno_qui[0]))
                elif meno_li and not qui and not self.macchia_nel_vuoto(p, *capi):
                    avanzano.append((i, *meno_li[0]))
        for i, persi, troppi in trovati:
            # a due passi, ma dello stesso numero: se fra i due posti c'e' una cifra il segno e' passato a un altro, «5% in 7 g» e «5 in 7% g»
            vicini = [t for t in trovati if abs(t[0] - i) < 4 and not any(map(cifra, dove[min(t[0], i):max(t[0], i)]))]
            # un primo e l'indice della stessa lettera la pagina li scrive nell'ordine che vuole, «T₁′» e «T′₁»
            del_primo = [t for t in trovati if abs(t[0] - i) < 4 and all(map(indice, range(min(t[0], i), max(t[0], i))))]
            # una barra a due passi divide un'altra cosa, «kg/m s» e «kg m/s»
            scusano = lambda s: () if s == "/" else del_primo if s in PRIMI else vicini  # noqa: E731
            da = [x for x in persi if not any(x[0] == y[0] for t in scusano(x[0]) for y in t[2])]
            db = [x for x in troppi if not any(x[0] == y[0] for t in scusano(x[0]) for y in t[1])]
            if da or db:
                self.punto_dei_segni(g, da, db)
        soli = []
        for i, k, p, n in mancano:
            altro = min(avanzano, key=lambda x: (x[2] != k, abs(x[0] - i)), default=None)
            if altro:
                avanzano.remove(altro)
                self.punto_dei_segni(g, [("−", p, n)], [])
                self.punto_dei_segni(g, [], [altro[1:]])
            else:
                soli.append((p, n))
        return soli, [x[2:] for x in avanzano]

    def punto_dei_segni(self, g: dict, da: list[tuple[str, int, int]], db: list[tuple[str, int, int]]):
        """Il punto dei segni che la pagina ha e il .md no, da, e di quelli che ha solo il .md, db: di ognuno la pagina, o il blocco, e il posto."""
        _, bbox = self.bbox_di(g["zone"])
        # dove sta la differenza: dal lato che ha il segno; l'altro lato si trova con le lettere vicine
        pa = da[0][1:] if da else None
        pb = db[0][1:] if db else None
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
            prop = self.proposta(p, n, n + (1 if da else 0), k, pos, pos + (1 if db else 0))
        if prop:
            # lo strato di testo porta in linea cio' che la pagina stampa in apice, «kg-1»: nella correzione sta in apice, «kg⁻¹»
            dopo = re.sub(rf"[{pdf2md.TRATTI}](?=[⁰¹²³⁴⁵⁶⁷⁸⁹])", "⁻", prop["dopo"])
            if da and da[0][0] == "⁻":
                dopo = re.sub(rf"(?<=[^\W\d_])[{pdf2md.TRATTI}](\d*)(?=[\s.,;:)]|$)", lambda m: "⁻" + m[1].translate(pdf2md.APICI), dopo, count=1)
            prop = dict(prop, dopo=dopo)
        if prop and not stesse_lettere(prop["prima"], prop["dopo"]):
            # un punto di segni cambia solo i segni: una proposta che cambia le lettere ha preso il pezzo del PDF
            # in un altro posto - un paragrafo che continua sulla pagina dopo, un segno uguale piu' in la' - e
            # approvata rovinerebbe il .md. Il punto resta, senza proposta
            self.stat["proposte di segni scartate: cambiavano le lettere"] += 1
            prop = None
        if prop and not self.alle_sue_altezze(k, prop):
            self.stat["proposte di segni scartate: una cifra all'altezza sbagliata"] += 1
            prop = None
        self.segni_detti = getattr(self, "segni_detti", set()) | {("pagina", *x[1:]) for x in da} | {("md", *x[1:]) for x in db}
        self.stat["segni chiave diversi nel testo"] += 1
        # un meno alzato che manca si dice come la pagina lo scrive; se il .md ne ha uno in un altro posto, «⁻» dice che non sono lo stesso
        della_pagina = "".join("−" if x == "⁻" and not db and self.pagina(pp).ch[m] == "−" else x for x, pp, m in da)
        self.punto("segno", p, bbox, k, self.pagina(p).contesto(n, 40, 40) if n is not None else "",
                   self.md[k][max(0, pos - 40): pos + 40].replace("\n", " "),
                   f"segni solo nel PDF: '{della_pagina}'  solo nel .md: '{''.join(x[0] for x in db)}'"
                   f"{Verifica.marca_dei_sospesi(self, prop)}",
                   c=self.c_vicino(p, n) if n is not None else None, fuoco=n, proposta=prop,
                   caratteri=[m for _, pp, m in da if pp == p])

    def alle_sue_altezze(self, k: int, prop: dict) -> bool:
        """Se il dopo di una correzione proposta per un segno ha le cifre dove la pagina le stampa. Lo strato di testo le scrive tutte in linea, e chi toglie il meno di «10⁻²»
        da li' prenderebbe «102». Una cifra che la correzione sposta, o a cui rimette il meno, deve stare all'altezza della pagina; una che resta com'era nel .md no, perche' di
        lei parla un altro punto."""
        (inizio, _), testo = prop["posto"], prop["prima"]
        dove, b_pos, a2b = self.allineamento
        della_pagina = {b_pos[j]: dove[i] for i, j in a2b.items() if b_pos[j][0] == k and inizio <= b_pos[j][1] < inizio + len(testo)}

        def cifre(t: str) -> list[tuple[str, int, str]]:
            return [(x, q, ALTEZZA_SCRITTA.get(c, "base")) for q, c in enumerate(t) for x in unicodedata.normalize("NFKD", c).lower() if x.isalnum()]
        for (x, q, prima), (_, r, dopo) in zip(cifre(testo), cifre(prop["dopo"])):
            if not x.isdigit() or prima == dopo and prop["dopo"][max(0, r - 1):r] not in MENO:
                continue
            p, n = della_pagina.get((k, inizio + q), (None, None))
            stampata = "" if n is None else ALTEZZA_SCRITTA.get(self.pagina(p).ch[n]) or livello_dal_vicino(self.pagina(p), n)
            if dopo != (stampata or ("base" if n is not None and prima == dopo else prima)):
                return False
        return True

    def fra_due_lettere(self, p: int, n: int) -> tuple | None:
        """Le due lettere allineate che chiudono il carattere n della pagina p: i loro posti nella pagina, e nel .md; il blocco del .md, e dove vi comincia e vi
        finisce il tratto che sta fra loro. Niente se vicino non ce n'e' nessuna."""
        pg, (del_pdf, _) = self.pagina(p), self.indici_dell_allineamento()
        da = next((m for m in range(n - 1, max(-1, n - 60), -1) if (p, m) in del_pdf), None)
        al = next((m for m in range(n + 1, min(n + 60, len(pg.ch))) if (p, m) in del_pdf), None)
        if da is None and al is None:
            return None
        prima, dopo = [del_pdf[(p, m)] if m is not None else None for m in (da, al)]
        k = (dopo or prima)[0]
        return da, al, prima, dopo, k, prima[1] + 1 if prima and prima[0] == k else 0, dopo[1] if dopo else len(self.md[k])

    def fra_due_lettere_del_md(self, k: int, pos: int) -> tuple | None:
        """Le due lettere allineate che chiudono la posizione pos del blocco k: della pagina il numero e i due caratteri, e del .md dove comincia e finisce il tratto fra loro.
        Niente se non stanno tutte e due nel blocco, e in una pagina sola."""
        _, b_pos, a2b = self.allineamento
        tenute = self.__dict__.get("_lettere_del_md")
        if tenute is None or tenute[0] is not a2b:
            tenute = self._lettere_del_md = (a2b, sorted((b_pos[j], j, i) for i, j in a2b.items()))
        coppie = tenute[1]
        x = bisect.bisect_left(coppie, ((k, pos), -1, -1))
        if not 0 < x < len(coppie) or coppie[x - 1][0][0] != k or coppie[x][0][0] != k:
            return None
        ((_, da_md), _, i0), ((_, a_md), _, i1) = coppie[x - 1], coppie[x]
        (p, da), (q, al) = self.allineamento[0][i0], self.allineamento[0][i1]
        return (p, da, al, da_md + 1, a_md) if p == q and da < al else None

    def trattini_in_linea(self, k: int, inizio: int, fine: int) -> set[int]:
        """Quelli di trattini_fuori che stanno in un tratto del blocco k del .md."""
        return {q for q in trattini_fuori(self.md[k]) if inizio <= q < fine}

    def stesso_trattino(self, sa: list[tuple[str, int, int]], sb: list[tuple[str, int, int]], in_formula: set) -> tuple[set, set]:
        """I trattini e i meno che fra le stesse due lettere sono lo stesso segno, comunque la pagina e il .md li scrivano: «2.5e−3», «10−20», «metal−organic», «a − b». Quali non
        contano, dei segni della pagina, sa, e di quelli del .md, sb. Il segno di un numero, «5 −3», non e' il trattino di «5-3»; e dove uno dei due ne ha di piu' contano tutti."""
        tratti = {}   # i tratti che hanno un trattino che conta
        for _, p, n in sa:
            qui = self.fra_due_lettere(p, n) if self.pagina(p).ch[n] in MENO and (p, n) not in in_formula else None
            if qui and None not in qui[:2] and qui[2][0] == qui[4]:
                tratti[qui[4:]] = (p, *qui[:2])
        for _, k, pos in sb:
            if self.md[k][pos] in MENO and pos in trattini_fuori(self.md[k]) and (qui := self.fra_due_lettere_del_md(k, pos)):
                tratti[(k, *qui[3:])] = qui[:3]
        via_a, via_b = set(), set()
        for (k, inizio, fine), (p, da, al) in tratti.items():
            pg, testo = self.pagina(p), self.md[k]
            suoi = [n for n in range(da + 1, al) if pg.ch[n] in MENO and (p, n) not in in_formula and not livello_dal_vicino(pg, n)]
            del_md = sorted(self.trattini_in_linea(k, inizio, fine))
            di_un_numero = [n + 1 == al and pg.ch[al].isdigit() and any(c.isspace() for c in pg.ch[da + 1:n]) for n in suoi], \
                [q + 1 == fine and testo[fine].isdigit() and testo[q - 1].isspace() for q in del_md]
            # scritti uguali contano come sempre; e il trattino a fine riga lo decide il dizionario
            if [pg.ch[n] for n in suoi] != [testo[q] for q in del_md] and di_un_numero[0] == di_un_numero[1] \
                    and not any(forte(pg.ch[n]) or trattino_del_pdf(pg, n) or trattino_dopo_legatura(pg, n) for n in range(da + 1, al)):
                via_a |= {(p, n) for n in suoi}
                via_b |= {(k, q) for q in del_md}
        return via_a, via_b

    def meno_in_apice(self, p: int, n: int, del_md: list) -> str:
        """Il segno con cui il trattino n della pagina p, o il meno, alzato, conta fra i segni del PDF, o niente se non conta. Del .md si guarda cio' che
        sta fra le due lettere allineate che lo chiudono. Quello di un esponente o di una carica e' un meno, «−», e nel .md e' un «⁻» o il
        meno di una formula. Se li' manca e' «⁻», un segno che il .md non ha: un altro meno dello stesso testo non vale per lui, «Cl–» e
        «Br» per «Cl» e «Br–». Non conta se il .md lo porta in linea, «L-1», dove il suo trattino non e' un segno, e un meno
        accanto a quello e' di troppo; ne' se di cio' che lo segue e' gia' un punto il testo. Quello di un richiamo non e' un meno: conta se
        il .md lo porta nell'apice, che e' una formula."""
        pg = self.pagina(p)
        quale = trattino_in_apice(pg, n, anche="−")
        qui = self.fra_due_lettere(p, n) if quale else None
        if not qui:
            return ""
        da, al, prima, dopo, k, inizio, fine = qui
        contati = {pos for x, kk, pos in del_md if x == "−" and kk == k and inizio <= pos < fine}
        in_linea = len(self.trattini_in_linea(k, inizio, fine) - contati)
        # fra le stesse due lettere la pagina puo' avere anche un trattino in linea, «Cl––first»: di quelli del .md uno e' lui
        trattini = [m for m in range(n if da is None else da + 1, n + 1 if al is None else al)
                    if pg.ch[m] in MENO and segno(pg.ch[m], False, pg.ch[m - 1] if m else "", "".join(pg.ch[m + 1:m + 2])) != "−"]
        if in_linea - sum(not trattino_in_apice(pg, m) for m in trattini) > sum(bool(trattino_in_apice(pg, m)) for m in trattini if m < n):
            return ""

        def vista(pos: int) -> str:
            formula = DOLLARO.match(self.md[k], pos)
            return latex_visibile(formula.group(1)) if formula else self.md[k][max(0, pos - 2):pos + 1]

        def al_bordo(posto: tuple | None, coda: bool) -> bool:
            """La formula che comincia li' ha un meno dopo la sua ultima lettera, o prima della prima?"""
            v = vista(posto[1]) if posto and posto[0] == k and self.md[k][posto[1]:][:1] == "$" else ""
            lettere = [q for q, c in enumerate(v) if forte(c)]
            return bool(lettere and MENO & set(v[lettere[-1]:] if coda else v[:lettere[0]]))
        # il meno di un richiamo, «*–», e quello dello ione che gli sta accanto, «Cl–», non valgono l'uno per l'altro
        di_richiamo = {pos for pos in contati if re.search(r"[" + re.escape("".join(pdf2md.RICHIAMI)) + r"]\s*[−⁻–‐-]", vista(pos))}
        if (di_richiamo or any(not any(map(forte, vista(pos))) for pos in contati)) if quale == "richiamo" else (
                contati - di_richiamo or al_bordo(prima, True) or al_bordo(dopo, False)):
            return "−"
        seguito = next((m for m in range(n + 1, min(n + 12, len(pg.ch))) if forte(pg.ch[m])), None)
        return "⁻" if quale == "meno" and (seguito is None or seguito == al) else ""

    def nel_suo_livello(self, pg, n: int | None, nel_pdf: str, nel_md: str) -> bool:
        """Se la pagina stampa il carattere n all'altezza che ha nel .md, e livelli_pdf lo dice in linea perche' e' grande quasi come le
        lettere: e' un errore del confronto, e non fa un punto. I conteggi lo dicono. Di una citazione fra quadre l'altezza non conta."""
        if n is not None and n in pg.citazioni:
            return True
        if nel_pdf != "base" or n is None or livello_dal_vicino(pg, n) != nel_md:
            return False
        self.stat["apici e pedici grandi quasi come le lettere, che la pagina stampa alla loro altezza"] += 1
        return True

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
                            {"segni": collections.Counter(x for x in di_punteggiatura(vis) if x not in PARENTESI),
                             "bordi": {(k, sp + m.start()), (k, sp + m.end() - 1)}, "latex": m.group(1)}))
        return out

    def parentesi_disegnate(self, p: int) -> list[tuple[str, float, float, float]]:
        """Le parentesi tonde che la pagina disegna come un tracciato, e che lo strato di testo non porta: il segno, il centro in
        orizzontale, e da dove a dove in verticale, in frazioni della pagina. Dentro un modulo del PDF non si cercano. Un tracciato di
        molti tratti e' una curva o il contorno di una parola."""
        cache = self.__dict__.setdefault("_parentesi_disegnate", {})
        if p not in cache:
            cache[p], pg = [], self.pagina(p)
            try:
                foglio = self.doc[p]
                x_or, y_or, _, _ = foglio.get_bbox()
                m, x, y = raw.FS_MATRIX(), ctypes.c_float(), ctypes.c_float()
                for o in foglio.get_objects(filter=[raw.FPDF_PAGEOBJ_PATH], max_depth=1):
                    quanti = raw.FPDFPath_CountSegments(o.raw)
                    if quanti > 60:
                        continue
                    raw.FPDFPageObj_GetMatrix(o.raw, ctypes.byref(m))
                    punti = []
                    for k in range(quanti):
                        tratto = raw.FPDFPath_GetPathSegment(o.raw, k)
                        raw.FPDFPathSegment_GetPoint(tratto, ctypes.byref(x), ctypes.byref(y))
                        punti.append((m.a * x.value + m.c * y.value + m.e - x_or, m.b * x.value + m.d * y.value + m.f - y_or,
                                      raw.FPDFPathSegment_GetType(tratto) == raw.FPDF_SEGMENT_BEZIERTO))
                    if punti and (segno_ := parentesi_del_tracciato(punti)):
                        xs, ys = [q[0] for q in punti], [q[1] for q in punti]
                        px, su, giu = (min(xs) + max(xs)) / 2 / pg.w, 1 - max(ys) / pg.h, 1 - min(ys) / pg.h
                        if not any(c == segno_ and abs(pg.cx[n] - px) * pg.w < 3 and su < pg.cy[n] < giu for n, c in enumerate(pg.ch)):
                            cache[p].append((segno_, px, su, giu))
            except Exception:  # noqa: BLE001 - senza i tracciati resta il punto sulla parentesi che lo strato di testo non porta
                self.stat["pagine di cui i tracciati non si leggono"] += 1
        return cache[p]

    def parentesi_alte(self, g: dict, assegnati, dove: list, regioni: list) -> list[tuple]:
        """Le parentesi che il PDF compone con pezzi impilati, o disegna senza scriverle, accanto a una formula in linea o fra le sue
        lettere, che contano come scritte: il segno, il posto fra i caratteri forti, la pagina, il carattere che le sta accanto e il
        centro in orizzontale. I pezzi che hanno il codice di una lettera non dicono di che parentesi sono, e non contano."""
        pile = collections.defaultdict(list)
        for p, i, s in g["zone"]:
            pg = self.pagina(p)
            for n in assegnati[p][0].get((i, s), []):
                if pg.ch[n] in PEZZI_DI_PARENTESI and n not in getattr(pg, "codici_dei_pezzi", {}):
                    pile[(p, PEZZI_DI_PARENTESI[pg.ch[n]], round(pg.orx[n] / 2))].append(n)
        # la pagina, il segno, il centro in orizzontale, e da dove a dove in verticale
        alte = [(p, x, pg.cx[ks[0]], min(pg.cy[n] for n in ks) - 0.01, max(pg.cy[n] for n in ks) + 0.01)
                for (p, x, _), ks in pile.items() if len(ks) >= 2 for pg in [self.pagina(p)]]
        if regioni:
            alte += [(p, *x) for p in dict.fromkeys(z[0] for z in g["zone"]) for x in self.parentesi_disegnate(p)]
        out = []
        for p, x, px, su, giu in alte:
            pg = self.pagina(p)
            # e' della formula che la contiene, o, se chiude, di quella che finisce piu' vicino alla sua sinistra, e se apre di quella
            # che comincia piu' vicino alla sua destra
            vicine = []
            for (i0, i1), _, _ in regioni:
                qui = [n for q, n in dove[i0:i1] if q == p]
                if not qui or len(qui) < i1 - i0 or min(pg.cy[n] for n in qui) > giu or max(pg.cy[n] for n in qui) < su:
                    continue
                # i segni che il confronto delle lettere non conta, l'«∞» di «G(∞)», sono della formula che li precede
                m = max(qui) + 1
                while m < len(pg.ch) and not forte(pg.ch[m]) and (pg.ch[m].isspace() or pg.ch[m] in CODICI_CERTI or segno(pg.ch[m], True)):
                    qui += [m] if pg.ch[m].strip() else []
                    m += 1
                x0, x1 = min(pg.x0[n] for n in qui), max(pg.x1[n] for n in qui)
                vuoto = 0 if x0 <= px <= x1 else px - x1 if x in ")]" else x0 - px
                if 0 <= vuoto <= 2.5 * max(pg.taglia[n] for n in qui) / pg.w:
                    vicine.append((vuoto, i0, i1))
            if vicine:
                _, i0, i1 = min(vicine)
                out.append((x, i0 + sum(pg.cx[n] < px for _, n in dove[i0:i1]), p, min((n for _, n in dove[i0:i1]), key=lambda n: abs(pg.cx[n] - px)), px))
        return out

    def parentesi_diverse(self, formule: list, del_pdf: list, della_prosa: list, dove: list) -> tuple[str, list] | str:
        """Di una o piu' formule in linea di fila, la nota di cio' che non torna fra le parentesi del PDF e quelle del .md, con le parentesi
        del PDF che la nota dice; «uguali» se tornano; «nell'ordine» se a dirlo e' il confronto degli altri segni: dove le lettere non sono
        le stesse, che e' gia' un punto suo, e dove il .md ne ha in piu' e basta. Una in piu' al bordo quel confronto la vede; di una fra
        le lettere non si sa, perche' il PDF puo' scriverla con un codice che nessuno legge, salvo dove la pagina le parentesi le
        disegna. Tornano se sono tante per tipo, e se ognuna ha a sinistra tante lettere, contate altezza per altezza: un
        pedice e un apice uno sopra l'altro non hanno un ordine. Il posto si guarda dove e' sicuro: le stesse lettere alle stesse altezze,
        e quelle grandi su una riga sola: una frazione le mette una sopra l'altra, e nel .md non sono sulla riga."""
        (i0, _), (_, i1) = formule[0][0], formule[-1][0]
        p0 = dove[i0][0]
        qui, pg = [n for p, n in dove[i0:i1] if p == p0], self.pagina(p0)
        vicini = sorted(pg.taglia[n] for n in range(max(0, min(qui) - 60), min(len(pg.ch), max(qui) + 60)) if pg.taglia[n] > 1.5 and pg.ch[n].isalnum())
        corpo = vicini[len(vicini) // 2] if vicini else 0
        lettere_pdf = [(c, livello, n) for c, livello, n, _ in livelli_pdf(pg, qui, corpo or None) if c.isalnum()]
        riga = [n for _, livello, n in lettere_pdf if livello == "base"]
        # nel .md: ogni parentesi della riga con quante lettere ha prima, della riga, in apice e in pedice; quelle piccole, di un apice o
        # di un pedice, a parte
        ALTEZZE = ("base", "sup", "sub")
        posti_md, piccole_md, interne, lettere_md = [collections.Counter() for _ in range(4)]
        prima_md = lambda: tuple(sum(k for (_, h), k in lettere_md.items() if h == q) for q in ALTEZZE)  # noqa: E731
        dopo = []
        for _, (_, j1), tutti in formule:
            segni = livelli_latex(tutti["latex"], False, PARENTESI)
            lettere = [q for q, (c, _, _) in enumerate(segni) if c not in PARENTESI]
            for q, (c, livello, _) in enumerate(segni):
                if c in PARENTESI and livello != "base":
                    piccole_md[c] += 1
                elif c in PARENTESI:
                    posti_md[(c, prima_md())] += 1
                    interne[(c, prima_md())] += lettere[0] < q < lettere[-1] if lettere else 0
                elif c.isalnum():
                    lettere_md[(c, livello)] += 1
            dopo.append((j1, prima_md()))
        for x in della_prosa:
            posti_md[(x[0], max((quante for j1, quante in dopo if j1 <= x[1]), default=(0, 0, 0)))] += 1
        tutte_md = collections.Counter("".join(c * k for (c, _), k in lettere_md.items()))
        if len(qui) == i1 - i0 and collections.Counter(c for c, _, _ in lettere_pdf) != tutte_md:
            return "nell'ordine"
        # nel PDF: a sinistra lo dice la pagina, perche' lo strato di testo scrive una formula nell'ordine in cui la disegna; di una
        # parentesi su un'altra riga, quell'ordine
        sicuro = bool(riga) and len(qui) == i1 - i0 and collections.Counter(x[:2] for x in lettere_pdf) == lettere_md \
            and max(pg.base[n] for n in riga) - min(pg.base[n] for n in riga) < 0.3 * corpo
        posti_pdf, piccole_pdf = collections.defaultdict(list), collections.Counter()
        for x in del_pdf:
            c, i, p, n = x[:4]
            alta = len(x) > 4
            if not alta and p == p0 and pg.taglia[n] < 0.88 * corpo:
                piccole_pdf[c] += 1
                continue
            su_questa = alta or p == p0 and riga and abs(pg.base[n] - pg.base[riga[0]]) < 0.5 * corpo
            posti_pdf[(c, tuple(sum(h == q and ((pg.cx[m] < x[4] if alta else pg.x0[m] < pg.x0[n]) if su_questa else i > i0) for _, h, m in lettere_pdf)
                                for q in ALTEZZE))].append(x)
        quante_pdf, quante_md = [sum((collections.Counter({c: k}) for (c, _), k in posti.items()), collections.Counter(piccole))
                                 for posti, piccole in (({q: len(xs) for q, xs in posti_pdf.items()}, piccole_pdf), (posti_md, piccole_md))]
        mancano, avanzano = quante_pdf - quante_md, quante_md - quante_pdf
        in_piu = posti_md - collections.Counter({q: len(xs) for q, xs in posti_pdf.items()})
        if mancano or avanzano and sicuro and in_piu & interne and any(len(x) > 4 for x in del_pdf):
            # quelle che mancano nel loro posto, se si sa quale; di una di troppo, le altre dello stesso tipo
            quali = [x for q, xs in posti_pdf.items() for x in (xs[posti_md[q]:] if sicuro else xs) if mancano[q[0]]] \
                or [x for x in del_pdf if (mancano or avanzano)[x[0]]] or del_pdf
            return f"punteggiatura solo nel PDF: '{''.join(sorted(mancano.elements()))}'  solo nel .md: '{''.join(sorted(avanzano.elements()))}'", quali
        if avanzano:
            return "nell'ordine"
        altrove = [x for q, xs in posti_pdf.items() for x in xs[posti_md[q]:]]
        if not sicuro or not altrove or piccole_pdf != piccole_md:
            return "uguali"
        nel_pdf = sorted([(pg.x0[n], pg.ch[n]) for n in {*range(min(qui), max(qui) + 1), *(x[3] for x in del_pdf if len(x) == 4 and x[2] == p0)}
                          if pg.ch[n].strip() and pg.ch[n] != PEZZO and pg.ch[n] not in PEZZI_DI_PARENTESI]
                         + [(x[4], x[0]) for x in del_pdf if len(x) > 4])
        nel_md = [(sorted(tutti["bordi"])[0], latex_visibile(tutti["latex"])) for _, _, tutti in formule] + [((x[2], x[3]), x[0]) for x in della_prosa]
        return f"parentesi in un altro posto: nel PDF «{''.join(c for _, c in nel_pdf)}», nel .md «{''.join(t for _, t in sorted(nel_md))}»", altrove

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
        # Le parentesi si confrontano a parte, tutte, anche quelle dentro la formula (parentesi_diverse)
        regioni = self.regioni_delle_formule(g, ops, b_pos)
        for y in self.parentesi_alte(g, assegnati, dove, regioni):
            if any(i0 < y[1] < i1 for (i0, i1), _, _ in regioni):
                sa_f.append(y)
                continue
            pg = self.pagina(y[2])
            dopo_di_lei = [q for q, (_, i, p, n, *_) in enumerate(sa) if i > y[1] or i == y[1] and p == y[2] and (
                pg.cx[n] > y[4] if abs(pg.base[n] - pg.base[y[3]]) < pg.taglia[y[3]] else pg.base[n] < pg.base[y[3]])]
            sa.insert(min(dopo_di_lei, default=len(sa)), y)
        _, bbox = self.bbox_di(g["zone"])
        di_fila: list[list] = []   # le formule senza una lettera in mezzo: una parentesi fra due puo' essere dell'una o dell'altra
        for r in regioni:
            if di_fila and (r[0][0] <= di_fila[-1][-1][0][1] or r[1][0] <= di_fila[-1][-1][1][1]):
                di_fila[-1].append(r)
            else:
                di_fila.append([r])
        for formule in di_fila:
            (i0, i1), (j0, j1) = [(formule[0][q][0], formule[-1][q][1]) for q in (0, 1)]
            bordi = set().union(*(tutti["bordi"] for _, _, tutti in formule))
            ra = [x for x in sa + sa_f if i0 <= x[1] <= i1 and x[0] in PARENTESI]
            rb = [x for x in sb if j0 <= x[1] <= j1 and x[0] in PARENTESI]
            prosa = [x for x in rb if (x[2], x[3]) not in bordi]
            if i1 <= i0 or not ra and not rb:
                continue
            come = self.parentesi_diverse(formule, ra, prosa, dove)
            if come == "nell'ordine":
                continue
            togli = ra
            if come == "uguali":
                # delle formule sono quelle piu' dentro, e della prosa le altre, che restano a dire uno scambio con un altro segno
                resto, togli = collections.Counter(x[0] for x in ra) - collections.Counter(x[0] for x in prosa), []
                for x in sorted(ra, key=lambda x: (x not in sa_f, not (i0 < x[1] < i1), 0 if x[0] in "([" else -x[1])):
                    if resto[x[0]] > 0:
                        resto[x[0]] -= 1
                        togli.append(x)
                rb = [x for x in rb if x not in prosa]
            else:
                nota, quali = come
                _, _, p, n = quali[0][:4]
                k, pos = min(next(tutti for (a, b), _, tutti in formule if a <= quali[0][1] <= b)["bordi"])
                self.stat["parentesi diverse in una formula in linea"] += 1
                self.punto("punteggiatura", p, bbox, k, self.pagina(p).contesto(n, MEZZA_FINESTRA, MEZZA_FINESTRA),
                           self.md[k][max(0, pos - MEZZA_FINESTRA): pos + MEZZA_FINESTRA].replace("\n", " "), nota, c=self.c_vicino(p, n), fuoco=n,
                           caratteri=[x[3] for x in quali if x[2] == p and self.pagina(p).ch[x[3]] and x[0] in di_punteggiatura(self.pagina(p).ch[x[3]])])
            sa, sa_f, sb = [[x for x in y if not any(x is z for z in via)] for y, via in ((sa, togli), (sa_f, togli), (sb, rb))]
        for (i0, i1), (j0, j1), tutti in regioni:
            ra = [x for x in sa + sa_f if i0 <= x[1] <= i1 and x[0] not in PARENTESI]
            rb = [x for x in sb if j0 <= x[1] <= j1 and x[0] not in PARENTESI]
            bordo = [x for x in rb if (x[2], x[3]) in tutti["bordi"]]
            prosa = collections.Counter(x[0] for x in rb if x not in bordo)
            if collections.Counter(x[0] for x in ra) != prosa + tutti["segni"]:
                continue
            resto = collections.Counter(tutti["segni"])
            togli = []
            # fra due segni uguali al bordo della regione, della formula e' quello che le sta accanto: un segno che chiude
            # la segue, e di due virgole - «peso, $M_W,$ come» - e' sua la seconda
            for x in sorted(ra, key=lambda x: (x not in sa_f, not (i0 < x[1] < i1), 0 if x[0] in "([" else -x[1])):
                if resto[x[0]] > 0:
                    resto[x[0]] -= 1
                    togli.append(x)
            sa = [x for x in sa if x not in togli]
            sa_f = [x for x in sa_f if x not in togli]  # un segno tolto non conta di nuovo in un'altra regione
            sb = [x for x in sb if x not in bordo]
            self.stat["regioni di formule con i segni della formula in un altro ordine"] += 1
        a, b = "".join(x[0] for x in sa), "".join(x[0] for x in sb)
        if self.solo_riga:
            print("punteggiatura A:", [(x, self.pagina(p).contesto(n, 12, 12)) for x, _, p, n, *_ in sa])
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
            if senza_proposta and not sB and ops[c[1]][0] == "delete" and ops[c[1]][2] - ops[c[1]][1] >= TESTO_CHE_MANCA:
                # un testo che nel .md manca per intero apre sempre il suo punto, e la correzione che lo rimette porta anche i
                # suoi segni: un secondo punto, sui soli segni, chiederebbe la stessa cosa
                self.stat["punteggiatura di un testo che manca nel .md: sta nel punto del testo"] += 1
                # un segno che sta prima della prima lettera del testo che manca, e non lo apre, e' del testo rimasto
                A = [x for x in A if x[1] == ops[c[1]][1] and x[0] not in "(["]
                sA = "".join(x[0] for x in A)
                if not A:
                    continue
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
                           c=self.c_vicino(p, n) if n is not None else None, fuoco=n, proposta=prop,
                           caratteri=[x[3] for x in da if x[2] == p])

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
            segno, (_, _, p, n, *_), (_, _, k, pos) = xa[0], xa, xb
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
            if n == 0 or pg.originale[n - 1].isspace() or trattino_del_pdf(pg, n - 1):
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
        la stessa cosa; lo spazio che resta dopo la correzione di quel punto lo prende la regola al giro dopo. Un punto
        che il registro porta chiuso senza la sua correzione - «ok», «originale» - non cambia il .md, e il posto non lo
        tiene: cederglielo vorrebbe dire lasciare lo spazio nel .md per sempre. Quando la correzione della regola entra
        nel .md, il testo di quel punto cambia, e il punto torna aperto con un identificativo nuovo: la persona lo
        rivede, perche' la sua decisione era su un testo che non c'e' piu'. Il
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
            occupati = self.posti_tenuti(k)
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

    F_CON_UNCINO = "f con l'uncino"
    CHI_REGOLA_F = "regola fissa: ƒ diventa f"   # nessun nome di persona

    def f_con_uncino(self, g: dict):
        """La regola fissa della f con l'uncino, sui blocchi del gruppo g: nel .md la «ƒ» si scrive «f», la lettera che
        il PDF disegna in corsivo e che il suo strato di testo porta. I posti li riconosce pdf2md.posti_della_f_con_uncino,
        sul .md e senza il PDF: il confronto dice uguali la «ƒ» e la «f» (CANONICI), e non apre mai un punto per loro.
        Per ogni posto nasce un punto con la correzione, che scrive «f»; il registro lo chiude con il nome della regola,
        e la «f» entra nel .md per la via delle correzioni confermate. La regola guarda il testo, le tabelle e le
        formule, non un blocco di codice. Un posto il cui tratto tocca il tratto della proposta di un altro punto dello
        stesso blocco resta a quella proposta, come nella regola dello spazio prima di una virgola o di un punto: la
        «ƒ» che resta dopo la correzione di quel punto la prende la regola al giro dopo. Un punto che il registro porta
        chiuso senza la sua correzione - «ok», «originale» - non cambia il .md, e il posto non lo tiene: cederglielo
        vorrebbe dire lasciare la «ƒ» nel .md per sempre. Quando la correzione della regola entra nel .md, il testo di
        quel punto cambia, e il punto torna aperto con un identificativo nuovo: la persona lo rivede, perche' la sua
        decisione era su un testo che non c'e' piu'. Il carattere del PDF del punto
        e' quello della lettera allineata alla «ƒ», o della piu' vicina prima, se c'e' ed e' in una pagina del blocco;
        se no il punto prende la prima pagina del blocco, senza il testo del PDF."""
        al = getattr(self, "allineamento", None)
        dove, b_pos, a2b = al if al else ([], [], {})
        b2a = None
        for k in g["md"]:
            if self.elementi[k]["tipo"] == "codice":
                continue
            s = self.md[k]
            posti = pdf2md.posti_della_f_con_uncino(s)
            if not posti:
                continue
            occupati = self.posti_tenuti(k)
            pagine = [f["p"] for f in self.elementi[k]["fonti"]]
            for u, v, cambia in posti:
                if any(u < y and v > x for x, y in occupati):
                    self.stat["f con l'uncino: resta alla proposta di un altro punto sullo stesso tratto"] += 1
                    continue
                if b2a is None:
                    b2a = {j: i for i, j in a2b.items()}
                n = None
                j = bisect.bisect_right(b_pos, (k, cambia[0])) - 1
                while j >= 0 and b_pos[j][0] == k:
                    if j in b2a and b2a[j] not in getattr(self, "lette_da_mineru", set()):
                        p, n = dove[b2a[j]]
                        break
                    j -= 1
                if n is None or p not in pagine:
                    p, n = (pagine[0] if pagine else g["zone"][0][0]), None
                _, bbox = self.bbox_di([x for x in g["zone"] if x[0] == p] or g["zone"])
                self.stat["f con l'uncino, con la correzione della regola fissa"] += 1
                dopo = list(s[u:v])
                for i in cambia:
                    dopo[i - u] = pdf2md.F_DIRITTA
                prop = {"prima": s[u:v], "dopo": "".join(dopo), "origine": Verifica.ORIGINE_REGOLA,
                        "righe_simboli": [], "posto": [u, v]}
                z = cambia[0]
                self.punto(self.F_CON_UNCINO, p, bbox, k,
                           self.pagina(p).contesto(n, MEZZA_FINESTRA, MEZZA_FINESTRA) if n is not None else "",
                           s[max(0, z - MEZZA_FINESTRA): z + MEZZA_FINESTRA].replace("\n", " "),
                           "«ƒ» nel .md: si scrive «f», la lettera che il PDF disegna in corsivo (regola fissa)",
                           c=self.c_vicino(p, n) if n is not None else None, fuoco=n, proposta=prop)
                occupati.append([u, v])

    def posti_tenuti(self, k: int) -> list:
        """I tratti del blocco k che le proposte degli altri punti tengono, per le due regole fisse: quelli dei punti con
        una proposta e il suo posto, tolti i punti che il registro porta chiusi senza la correzione, la cui proposta
        non entra nel .md."""
        chiusi = self.chiusi_senza_correzione()
        return [p["posto_md"] for p in self.punti
                if p.get("blocco_md") == k and p.get("proposta") and p.get("posto_md") and self.id_punto(p) not in chiusi]

    def chiusi_senza_correzione(self) -> set[str]:
        """Gli identificativi dei punti che il registro porta chiusi con un esito valido che non e' «correggi»: «ok» o
        «originale». La loro proposta non entra nel .md. Un registro che non c'e' o non si legge non ne da' nessuno:
        nel verso prudente, ogni proposta tiene il suo posto, e la regola aspetta."""
        if getattr(self, "_chiusi_senza_correzione", None) is None:
            try:
                R = persona.Registro(self.raw / f"registro{self.suffisso}.csv")
                righe = [] if R.vuoto else R.righe
            except (persona.FuoriForma, OSError):
                righe = []
            self._chiusi_senza_correzione = {r["id"] for r in righe if esito_valido(r)
                                             and (r.get("esito") or "").strip().lower() != "correggi"}
        return self._chiusi_senza_correzione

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

    def ancora_della_formula(self, p: int, n: int) -> tuple[int, int] | None:
        """Il posto nel .md della formula in linea che finisce subito prima del carattere n della pagina p, senza uno spazio in
        mezzo; None se la lettera allineata prima di lui non sta in una formula."""
        del_pdf, _ = self.indici_dell_allineamento()
        pg = self.pagina(p)
        for m in range(n - 1, max(-1, n - 6), -1):
            if (p, m) in del_pdf:
                k, pos = del_pdf[(p, m)]
                return (k, pos) if any(x.start() <= pos < x.end() for x in DOLLARO.finditer(self.md[k])) else None
            if not pg.ch[m].strip():
                return None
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

    def altezze_della_prosa(self, g: dict, dove: list[tuple[int, int]], b_pos: list[tuple[int, int]], a2b: dict[int, int], formule: list[tuple[int, int]]):
        """Le cifre che la pagina stampa a un'altezza e il testo porta a un'altra, fuori dalle formule, che hanno il loro confronto: «10³» letto «103», «103» letto «10³», hanno le
        stesse cifre, e «CaCl²» le stesse di «CaCl₂», e nessun altro confronto lo direbbe. Fra apice e pedice sempre; fra uno dei due e la riga dove accanto c'e' un'altra cifra,
        perche' li' il numero diventa un altro. Una citazione fra quadre rimanda alla stessa nota a qualunque altezza, e una frazione composta con le cifre piccole, «8 ½», e'
        «8 1/2»: non si dicono. Le lettere che vengono dalla lettura, dove la pagina e' una scansione, non hanno un posto fra i caratteri del PDF: di loro l'altezza non si sa."""
        in_formula, trovati = {j for fs, fe in formule for j in range(fs, fe)}, []
        for i, j in sorted(a2b.items()):
            (p, n), (k, pos) = dove[i], b_pos[j]
            c, pg = self.md[k][pos:pos + 1], self.pagina(p)
            if i in self.lette_da_mineru or j in in_formula or not c.isdigit() or n in pg.citazioni:
                continue
            nel_md, nel_pdf = ALTEZZA_SCRITTA.get(c, "base"), ALTEZZA_SCRITTA.get(pg.ch[n]) or livello_dal_vicino(pg, n)
            if not nel_pdf and nel_md != "base" and self.sulla_riga(i, dove, b_pos, a2b):
                nel_pdf = "base"
            if nel_pdf and nel_pdf != nel_md:
                trovati.append((i, p, n, k, pos, nel_pdf, nel_md))
        for _, fila in itertools.groupby(enumerate(trovati), key=lambda x: (x[1][0] - x[0], *x[1][5:])):
            fila = [x for _, x in fila]
            (i, p, n, k, pos, nel_pdf, nel_md), fino = fila[0], fila[-1][4] + 1
            # prima, anche dopo il segno dell'esponente, «10⁻³», o dopo, la cifra con cui in linea fa un altro numero
            accanto = re.search(r"\d\s?[−‐‑–-]?\s?$", self.md[k][:pos]) or re.match(r"\d", self.md[k][fino:])
            if nel_md == "base" and not accanto:
                continue
            pg, sotto = self.pagina(p), re.match(r"\s?[/\u2044]\s?([\d₀₁₂₃₄₅₆₇₈₉])", self.md[k][fino:])
            if sotto and nel_pdf != "sub" and nel_md != "sub":
                # il numeratore di una frazione, «8 1/2», composta con le cifre piccole da una parte sola: sulla pagina il denominatore e' piccolo come lui. In «10³/2» no, e
                # in «81/2», attaccato al numero che ha davanti, il numero e' un altro
                staccato, (q, m) = not self.md[k][max(0, pos - 1):pos].isdigit(), dove[min(fila[-1][0] + 1, len(dove) - 1)]
                stampato_staccato = i == 0 or dove[i - 1][0] != p or not pg.ch[dove[i - 1][1]].isdigit() or any(c.isspace() for c in pg.ch[dove[i - 1][1] + 1:n])
                if staccato and nel_pdf == "sup" and q == p and pg.ch[m].isdigit() and pg.taglia[m] <= 1.15 * pg.taglia[n] or nel_md == "sup" and stampato_staccato and (
                        staccato or sotto[1] in "₀₁₂₃₄₅₆₇₈₉"):
                    continue
            self.punto("apice/pedice", p, self.bbox_di(g["zone"])[1], k, pg.contesto(n, 30, 30), self.md[k][max(0, pos - 30):fino + 30].replace("\n", " "),
                       f"'{''.join(pg.ch[x[2]] for x in fila)}': nel PDF è {NOMI_LIVELLO[nel_pdf]}, nel .md è {NOMI_LIVELLO[nel_md]}", fuoco=n, caratteri=[x[2] for x in fila])

    def sulla_riga(self, i: int, dove: list[tuple[int, int]], b_pos: list[tuple[int, int]], a2b: dict[int, int]) -> bool:
        """Se la pagina stampa di certo la cifra i in linea con un'altra che il .md ha in linea, attaccata a lei: sulla stessa riga, grande uguale, e in mezzo al piu' un trattino o
        uno spazio. Lo conferma l'inchiostro in fondo alla cifra: lo strato di testo di una scansione mette in linea anche cio' che la pagina alza."""
        (p, n), cifre = dove[i], set("0123456789")
        pg = self.pagina(p)
        corpo = pg.taglia[n]
        if pg.ch[n] not in cifre or not pg.dritto[n] or getattr(pg, "ruotata", False) or not getattr(self, "doc", None):
            return False
        mia = b_pos[a2b[i]]
        for passo in (-1, 1):
            qui, x, trovata = n, i + passo, False
            while not trovata and 0 <= x < len(dove) and x in a2b and dove[x][0] == p:
                m = dove[x][1]
                sinistra, destra = sorted((qui, m))
                if pg.ch[m] not in cifre or any(c.strip() and c not in MENO for c in pg.ch[sinistra + 1:destra]) or max(abs(pg.base[m] - pg.base[n]), abs(pg.taglia[m] - corpo)) > 0.05 * corpo \
                        or not 0 <= (pg.x0[destra] - pg.x1[sinistra]) * pg.w + 0.2 * corpo <= 1.2 * corpo:
                    break
                k, pos = b_pos[a2b[x]]
                if k != mia[0] or any(c.isspace() for c in self.md[k][min(pos, mia[1]):max(pos, mia[1])]):
                    break   # «CO₂ 5 g»: in linea «CO2 5 g» non e' un altro numero
                qui, x, trovata = m, x + passo, self.md[k][pos] in cifre
            if trovata:
                largo, riga = pg.x1[n] - pg.x0[n], 1 - (pg.base[n] - getattr(pg, "y_or", 0)) / pg.h
                return self.macchiato(p, pg.x0[n] + 0.1 * largo, riga - 0.18 * corpo / pg.h, pg.x1[n] - 0.1 * largo, riga - 0.02 * corpo / pg.h)
        return False

    def da_md_a_pdf(self, k: int, pos: int, solo: bool = False) -> tuple[int, int] | None:
        """Il carattere della pagina che corrisponde alla posizione pos del blocco k, o alla prima lettera allineata dopo di lei; con solo, a quella e basta."""
        dove, b_pos, a2b = self.allineamento
        b2a = {j: i for i, j in a2b.items()}
        indice = {x: i for i, x in enumerate(b_pos)}
        for q in range(pos, pos + (1 if solo else 60)):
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
            if trattino_del_pdf(pg, n) or trattino_dopo_legatura(pg, n):
                t = self.trattino_a_capo(pg, n) if trattino_del_pdf(pg, n) else \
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
        dopo = varianti_come_nel_md(dopo, prima)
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
            if trattino_del_pdf(pg, n):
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
        posti_segni = [(x, pp, n) for pp, n in self.caratteri_zone(g["zone"], assegnati)
                       for c in self.pagina(pp).ch[n] if (x := segno(c, True))]
        sa = collections.Counter(x for x, _, _ in posti_segni)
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
            # un segno che il .md non ha mai si indica in ogni posto; di uno che ha meno volte non si sa quale manchi
            mancano = {x for x in sa if x not in sb}
            self.punto("segno", p, bbox, g["md"][0], nel_pdf, nel_md,
                       f"segni solo nel PDF: '{''.join(sorted((sa - sb).elements()))}'  "
                       f"solo nel .md: '{''.join(sorted((sb - sa).elements()))}'",
                       caratteri=[n for x, pp, n in posti_segni if x in mancano and pp == p])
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
            if self.nel_suo_livello(self.pagina(pp), n, lva, lvb):
                continue
            self.stat["formule con apici o pedici diversi"] += 1
            self.punto("apice/pedice", pp, bbox, g["md"][0], self.pagina(pp).contesto(n, 20, 20) if n is not None else "",
                       " ".join(self.md[k].replace("\n", " ") for k in g["md"])[:300],
                       f"'{c}': nel PDF è {NOMI_LIVELLO[lva]}, nel .md è {NOMI_LIVELLO[lvb]}",
                       caratteri=[m for p2, m in posti_del_livello(la, chiave, c, lva) if p2 == pp] if chiave else None)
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
                   f"solo nel PDF: '{solo_a}'  solo nel .md: '{solo_b}'", proposta=prop,
                   caratteri=[n for pp, n in (dove[i] for i in posti_dei_soli(a, b, solo_a)) if pp == p])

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
        # il .md dalla prima riga del gruppo in giu', con ogni riga al suo posto; il punto sta sul blocco della tabella
        prima_riga, righe = self.riga[g["md"][0]], []
        for x in g["md"]:
            righe += [""] * (self.riga[x] - prima_riga - len(righe)) + self.md[x].split("\n")
        self.md_tabella = riscrivi.IMMAGINE.sub("", "\n".join(righe))   # un disegno messo nella sua cella non e' un testo
        k = next((x for x in g["md"] if self.md[x].startswith("|")), g["md"][0])
        lettura = collections.Counter(forti_html(pdf2md.pulisci(h), collections.Counter())) + collections.Counter(c for c, _ in forti_di(titolo_tab))
        # la tabella della lettura come il .md la porta, con le sue righe nell'intestazione. Quelle che non sono nomi, e che un .md di prima vi tiene, si dicono; un
        # titolo sopra i nomi no: non nasconde niente
        testa = testa_del_md(h, self.md_tabella)
        della_lettura = pdf2md.tabella_md(h, testa) if h else ""
        perse, intera = doppie_perse(h, self.md_tabella, testa)
        griglia = pdf2md.griglia_md(h) if h else {}
        di_troppo = [r for r in testa if r >= pdf2md.righe_di_testa(griglia).stop and any(t and da[0] == r for t, da in griglia.values())] if griglia else []
        forma = [[len(r) for r in righe_del_md(t)] for t in (della_lettura, self.md_tabella)]
        # se porta un'altra tabella, perche' una cella e' stata corretta, si confronta quella, nella forma che la lettura le dava. Delle
        # celle cambiate si dice anche cio' che il confronto non sa dire: il PDF puo' scrivere un segno con un altro codice, e di una cella
        # com'era nella lettura non si apre un punto; di una che la persona sta per approvare si avvisa. Di quelle corrette dal registro no:
        # chi le ha decise ha visto la pagina
        cambiate: dict[tuple[int, int], tuple[str | None, str]] = {}
        if tabella_piatta(della_lettura) != tabella_piatta(intera):
            dal_registro = della_lettura
            for c in self.correzioni_applicate():
                dal_registro = dal_registro.replace(c["prima"], c["dopo"])
            decise = html_del_md(h, dal_registro)[1]
            h, cambiate, testa = html_del_md(h, intera)
            n_intest = min(n_intest, len(testa))
            cambiate = {(r - n_intest, c): x for (r, c), x in cambiate.items() if decise.get((r, c)) != x}
        self.celle_cambiate = {rc: prima if prima is None else cella_visibile(prima) for rc, (prima, _) in cambiate.items()}
        self.celle_viste: set[tuple[int, int]] = set()
        # il titolo che pdf2md ha tolto dalla tabella e scritto sopra di essa: i suoi caratteri contano con la tabella
        b = forti_html(pdf2md.pulisci(h), self.ignoti) + "".join(c for c, _ in forti_di(titolo_tab))
        if self.solo_riga:
            print("zone:", g["zone"], "\nA:", "".join(sorted(a)), "\nB:", "".join(sorted(b)), "\nHTML:", h[:3000])
        self.stat["tabelle"] += 1
        _, bbox = self.bbox_di(g["zone"])
        # cio' che la tabella del .md nasconde, e che il confronto dei caratteri non dice: righe di dati fra i nomi delle colonne, e celle che non ci sono
        if di_troppo:
            testi = [t for r in di_troppo for t in pdf2md.righe_md(griglia, range(0))[r + 1] if t]
            self.punto("tabella", p, bbox, k, " | ".join(testi)[:300], self.md_tabella.split("\n")[0][:300], f"riga {di_troppo[0] + 1} della tabella: nel .md sta nell'intestazione"
                       + (f", con le {len(di_troppo) - 1} che la seguono" if len(di_troppo) > 2 else ", con quella che la segue" if len(di_troppo) == 2 else ""))
        if perse:
            self.punto("tabella", p, bbox, k, " | ".join(t for *_, t in perse)[:300], self.md_tabella.split("\n")[0][:300],
                       f"riga {perse[0][0] + 1} della tabella: {'manca' if len(perse) == 1 else 'mancano'} nel .md {', '.join(f'«{t}»' for *_, t in perse)}")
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
                         for m in re.finditer(r"([A-Za-z0-9)]{1,3})([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)", self.md_tabella)}
        # cella per cella: righe e colonne ricostruite dalla posizione dei caratteri del PDF
        # nelle tabelle ricostruite l'intestazione e' rifatta dalle righe in grassetto del PDF (titoli dei gruppi di
        # colonne in una riga, nomi delle colonne sotto): riga per riga si confronta il corpo; i caratteri
        # dell'intestazione restano nel conto di tutta la tabella, qui sopra
        h_celle = h
        if n_intest:
            h_celle = re.sub(r"^(<table>)((?:<tr>.*?</tr>){%d})" % n_intest, r"\1", h, count=1, flags=re.S)
        fuori = nel_titolo | intest   # con i numeri della libreria, come li da' chi ricostruisce la tabella
        idx_celle = [n for n in assegnati[p][0].get((i, s), []) if not fuori or self.pagina(p).numero[n] not in fuori]
        self.righe_dei_problemi: list[list[int]] = []
        self.celle_dei_problemi: list[list[int]] = []
        self.posti_md_dei_problemi: list[list[int | None] | None] = []
        self.titoli_sopra = max(testa.start - riga_dei_nomi(righe_del_md(self.md_tabella)) - n_intest, 0)
        problemi = self.celle_tabella(p, idx_celle, h_celle)
        self.stat["righe di tabella controllate"] += problemi.pop(0)[1]
        # la riga del PDF di ogni problema, per il giallo del suo ritaglio
        nel_giallo = {id(x): righe for x, righe in zip(problemi, self.righe_dei_problemi)}
        nel_rosso = {id(x): cella for x, cella in zip(problemi, self.celle_dei_problemi)}
        nel_md_di = {id(x): posto for x, posto in zip(problemi, self.posti_md_dei_problemi)}
        if rifatta:
            # nelle tabelle ricostruite l'intestazione unisce le righe stampate in grassetto, e il titolo di un gruppo
            # di colonne sta nella prima cella del gruppo: quella cella non si puo' confrontare colonna per colonna.
            # I suoi caratteri vengono dal PDF stesso, e il controllo dei caratteri della riga resta. Quelli di una cella cambiata no
            problemi = [x for x in problemi if x[0] or "in quella posizione" not in x[3]
                        or any(x[3].startswith(nome_della_cella(*rc)) for rc in self.celle_cambiate)]
        for x in problemi:
            riga_b, nel_pdf, nel_md, nota = x
            posto = nel_md_di.get(id(x))
            self.stat["righe di tabella diverse"] += 1
            self.punto("tabella", p, bbox, k, nel_pdf, nel_md, f"riga {riga_b + 1} della tabella: {nota}",
                       giallo=nel_giallo.get(id(x)), cella=nel_rosso.get(id(x)),
                       cella_md=[prima_riga + posto[0], posto[1]] if posto else None)
        soli = ca - cb, cb - ca
        if problemi:
            # il conto di tutta la tabella lo dicono gia' loro; ma una riga tolta, o ripetuta, accanto a una che nella lettura gia' non tornava si
            # confonde con quella, e la dicono i caratteri che la lettura aveva e che loro non dicono
            detti = [[collections.Counter(c for c, _ in forti_di(t)) for t in (x[1], latex_visibile(x[2]))] for x in problemi]
            soli = (soli[0] - (ca - lettura | sum((x - y for x, y in detti), collections.Counter())),
                    soli[1] - (lettura - ca | sum((y - x for x, y in detti), collections.Counter()))) if forma[0] != forma[1] else ()
        if any(soli):
            solo_a, solo_b = ("".join(sorted(x.elements()))[:80] for x in soli)
            self.punto("tabella", p, bbox, k, f"{len(a)} caratteri nel PDF", f"{len(b)} caratteri nel .md", f"solo nel PDF: '{solo_a}'  solo nel .md: '{solo_b}'")
        for (r, c), (_, adesso) in cambiate.items():
            if (r, c) not in self.celle_viste:
                self.punto("tabella", p, bbox, k, "", cella_visibile(adesso).replace("\u2063", ""),
                           f"riga {r + 1} della tabella: {nome_della_cella(r, c)} {NON_CONFRONTATA}" if r >= 0 else
                           f"intestazione, colonna {c + 1}: {NON_CONFRONTATA}")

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
        tp = pdf2md.TabellaHTML()
        tp.feed(html_visibile(h))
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
        # (la posizione di ogni riga nel blocco, senza quella dei trattini)
        nel_blocco = [(n, ln) for n, ln in enumerate((getattr(self, "md_tabella", "") or "").split("\n"))
                      if ln.startswith("|") and not re.match(r"^\|\s*:?-{3}", ln)]
        # nell'ordine della pagina: i titoli che nel .md stanno sotto l'intestazione le tornano sopra
        sopra = getattr(self, "titoli_sopra", 0)
        nel_blocco = nel_blocco[1:sopra + 1] + nel_blocco[:1] + nel_blocco[sopra + 1:]
        celle_md = [[re.sub(r"(?<!\\)\$", " ", c).translate(str.maketrans(sup_sub)).strip() for c in riga]
                    for riga in righe_del_md("\n".join(ln for _, ln in nel_blocco))]
        usa_md = len(celle_md) == len(tp_l.righe)
        # se le righe non tornano, la cella del .md si trova dal contenuto (solo se e' una sola)
        senza_comandi = lambda s: "".join(ch for ch in re.sub(r"\\[a-zA-Z]+", "", s) if ch.isalnum())  # noqa: E731
        per_contenuto: dict[str, list[str]] = {}
        for riga_md in celle_md:
            for cella in riga_md:
                per_contenuto.setdefault(senza_comandi(cella), []).append(cella)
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
                posto_md = None   # la riga del blocco e la colonna della cella del .md
                da_md = False   # lx viene dalla cella del .md finale (e non dalla lettura grezza di MinerU)?
                if usa_md:
                    lx = celle_md[r][c] if c < len(celle_md[r]) else ""
                    da_md = c < len(celle_md[r])
                    posto_md = [nel_blocco[r][0], c] if da_md else None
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
                        dove_sta = [[nel_blocco[y][0], x] for y, riga_md in enumerate(celle_md) for x, cella in enumerate(riga_md)
                                    if cella == lx]
                        posto_md = dove_sta[0] if len(dove_sta) == 1 else None
                # la cella del .md, per guardare l'altezza dei suoi indici: con un'intestazione su piu' righe il .md ne ha di meno, e sotto di lei
                # ogni riga sta al suo posto; una sua riga e' una parte di «Gruppo – nome»
                suo, sua_riga = (lx, posto_md) if da_md else (None, None), r if r < sopra else max(sopra, r - (len(tp_l.righe) - len(celle_md)))
                if not da_md and sua_riga < len(celle_md) < len(tp_l.righe) and c < len(celle_md[sua_riga]):
                    parti = celle_md[sua_riga][c].split(" – ") if sua_riga == sopra else [celle_md[sua_riga][c]]
                    suo = next(((x, [nel_blocco[sua_riga][0], c]) for x in parti if senza_comandi(x) == chiave), suo)
                celle_r.append({"t": "".join(x for x, _ in forti_di(t)), "v": t, "c0": c, "c1": c + cs - 1, "suo": suo,
                                "f": "⁣" in t, "r": r, "lx": lx, "da_md": da_md, "posto_md": posto_md})
                c += cs
            griglia.append(celle_r)
        # i caratteri della pagina di ogni cella che torna, se copre una colonna sola; e le celle di cui si e' guardata l'altezza degli indici
        sotto: dict[tuple[int, int], list[int]] = {}
        guardate: set[tuple[int, int]] = set()
        ferme: list[tuple[list[dict], list[int]]] = []   # le righe con una cella che non torna, e i loro caratteri nella pagina
        # le celle che il .md porta diverse dalla lettura, con il testo che avevano li' dove si sa; e quelle che qui si confrontano
        cambiate: dict[tuple[int, int], str | None] = getattr(self, "celle_cambiate", {})
        viste: set[tuple[int, int]] = getattr(self, "celle_viste", set())
        # A: righe di testo
        car = [n for n in idx if pg.forti([n])]
        if not car or not griglia:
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

        # i caratteri del PDF di ogni cella che non torna, per il posto che ha fra quelle che controlla_celle rende
        nella_cella: dict[int, list[int]] = {}
        # e dove sta quella cella nel .md, dove si sa
        cella_del_md: dict[int, list[int] | None] = {}

        segni_stampati = [n for n in idx if pg.ch[n].strip() and not pg.forti([n])]
        chiuse = chiuse_in_riga(pg, segni_stampati)

        def segni_fra(n: int | None, dopo: int | None) -> list[int]:
            """I segni che la pagina stampa fra due caratteri vicini di una cella, o in fondo alla riga del primo, se il secondo sta su quella sotto;
            davanti al primo della cella e dopo l'ultimo, dove l'altro non c'e'."""
            qui = dopo if n is None else n
            largo = pg.x1[qui] - pg.x0[qui]
            stessa = None in (n, dopo) or abs(pg.cy[n] - pg.cy[dopo]) < 0.7 * alt
            da = pg.x0[dopo] - 4 * largo if n is None else pg.x0[n]
            fine = pg.x0[dopo] if dopo is not None and stessa else pg.x1[n] + 1.5 * largo
            return [m for m in segni_stampati if da < pg.cx[m] < fine and abs(pg.cy[m] - pg.cy[qui]) < 0.7 * alt]

        @functools.cache
        def disegno(m: int) -> dict | None:
            """Cio' che la pagina stampa nel posto di un carattere. Niente dove non vi stampa niente, o dove non si puo' guardare."""
            if not getattr(self, "doc", None) or verso or getattr(pg, "ruotata", False):
                return None
            return disegno_carattere(self.doc[p], self.doc[p].get_textpage(), pg.numero[m], pg.taglia[m])

        def si_vede(m: int, vicino: int) -> bool:
            """La pagina stampa il segno m? Certi PDF ne portano di bianchi, o coperti. Un trattino lo si trova anche sotto il carattere vicino: nel suo
            riquadro stretto c'e' un segno piu' largo che alto, o non c'e' lui. Dove non si puo' guardare, o il colore e' cosi' chiaro che non si vede
            nemmeno il vicino, si'. Disegnarli costa: si guarda solo il segno che il .md non ha."""
            return not disegno(vicino) or bool(disegno(m)) and (disegno(m)["forma"] > 1.2 or not TRATTINO_FRA_CIFRE.match(pg.ch[m]) and not e_un_meno(m))

        def e_un_meno(m: int) -> bool:
            """Un trattino, o un meno, qualunque codice gli dia lo strato di testo: quello di fine riga, che c'e' anche dopo un segno alzato, o nessuno,
            se il font non lo dice, e allora lo dice la pagina, che vi stampa una barra piena."""
            if norm(pg.ch[m]) in MENO_IN_CELLA or trattino_del_pdf(pg, m):
                return True
            err = getattr(pg, "err", None)
            barra = disegno(m) if err and err[m] else None
            return bool(barra) and barra["forma"] > 2 and barra["bit"].count("0") <= 14

        def trattino_accanto(n: int, dopo: int, nel_md: bool) -> bool:
            return any((TRATTINO_FRA_CIFRE.match(pg.ch[m]) or e_un_meno(m)) and (nel_md or si_vede(m, n)) for m in segni_fra(n, dopo))

        def righe_stampate(unita: list) -> list[list]:
            """Caratteri nell'ordine di lettura: per righe (apici e pedici restano nella
            loro riga), poi da sinistra a destra."""
            unita = sorted(unita, key=lambda u: pg.cy[u[1]])
            righe_c: list[list] = []
            for u in unita:
                if righe_c and pg.cy[u[1]] - sum(pg.cy[v[1]] for v in righe_c[-1]) / len(righe_c[-1]) < 0.7 * alt:
                    righe_c[-1].append(u)
                else:
                    righe_c.append([u])
            return [sorted(rc, key=lambda u: pg.x0[u[1]]) for rc in righe_c]

        def in_riga(unita: list) -> str:
            return "".join(u[0] for u in in_riga_unita(unita))

        def in_riga_unita(unita: list) -> list:
            return [u for rc in righe_stampate(unita) for u in rc]

        def segni_cambiati(c: dict) -> bool:
            """Se la cella e' cambiata anche nei segni: dove e' cambiata una cifra sola i segni sono quelli della lettura."""
            if (c["r"], c["c0"]) not in cambiate:
                return False
            letta = cambiate[c["r"], c["c0"]]
            return letta is None or segni_della_cella(letta) != segni_della_cella(c["v"])

        @functools.cache
        def vicini_dei_segni() -> dict[int, tuple[int, float]]:
            """Di ogni segno della tabella il carattere piu' vicino, e quanto vuoto c'e' fra i due, in corpi. Uno solo: in righe fitte un segno sta vicino
            anche alla riga accanto, e l'altezza conta piu' del vuoto. Una riga stampata di soli segni non ne ha: il vuoto e' infinito."""
            # certi PDF non dicono la grandezza di un carattere
            vuoto = lambda n, m: max(pg.x0[n] - pg.x1[m], pg.x0[m] - pg.x1[n], 0) * pg.w / (pg.taglia[m] or 10)  # noqa: E731
            out = {}
            for n in segni_stampati:
                vicini = [m for ln in linee if abs(pg.cy[ln[0]] - pg.cy[n]) < 1.6 * alt for m in ln if abs(pg.cy[n] - pg.cy[m]) < 0.8 * alt]
                m = min(vicini or car, key=lambda m: vuoto(n, m) + 3 * abs(pg.cy[n] - pg.cy[m]) / alt)
                out[n] = m, vuoto(n, m) if vicini else math.inf
            return out

        def segni_della_riga(gruppo: list[list[int]]) -> dict[int, int | None]:
            """I segni che la pagina porta nelle righe del gruppo, ognuno con il carattere che ha accanto: None se sta da solo, in una cella
            senza lettere ne' cifre."""
            di_testo = {n for ln in gruppo for n in ln}
            return {n: m if quanto <= 1.2 else None for n, (m, quanto) in vicini_dei_segni().items() if m in di_testo and quanto < math.inf}

        @functools.cache
        def segni_della_tabella() -> tuple[list[tuple[str, int | None, int, bool]], collections.Counter, collections.Counter]:
            """I segni che la pagina porta: quale, il suo carattere, quello piu' vicino, e se fra i due c'e' un vuoto. Una parentesi disegnata conta come una
            scritta. E quanti ne ha in piu' la pagina, e quanti il .md, in tutta la tabella: un segno che il .md ha nella cella accanto, o nella riga accanto,
            non manca."""
            segni = [(x, n, m, quanto > 1.2) for n, (m, quanto) in vicini_dei_segni().items() for x in segno_unico(pg.ch[n])]
            segni += [("°", n, n, False) for n in car if gradi(pg.ch[n]) != pg.ch[n]]
            for x, px, su, giu in self.parentesi_disegnate(p) if getattr(self, "doc", None) and not verso else []:
                quanto, m = min(((max(px - pg.x1[m], pg.x0[m] - px, 0) * pg.w / (pg.taglia[m] or 10), m) for m in car if su < pg.cy[m] < giu), default=(9, None))
                segni += [(x, None, m, False)] if quanto <= 1.2 else []
            a, b = collections.Counter(x[0] for x in segni), sum((segni_della_cella(c["v"]) for riga in griglia for c in riga), collections.Counter())
            return segni, a - b, b - a

        # i segni che le celle hanno gia' detto: quelli solo nella pagina, e quelli solo nel .md
        gia_detti = collections.Counter(), collections.Counter()

        # le celle vuote e quelle di soli segni, «(%)» sotto un nome o «±» fra due colonne strette: la pagina li stampa piu' vicini a una cella accanto
        soli_segni = {(c["r"], k): segni_della_cella(c["v"]) for riga in griglia for c in riga if not c["t"] for k in range(c["c0"], c["c1"] + 1)}

        def altri_segni(c: dict, fila: list[int]) -> tuple[list[int], str, str]:
            """Dei segni di una cella, senza i trattini, quelli che ha uno solo fra la pagina e il .md: i loro caratteri nella pagina, e come la nota li
            scrive. La fila sono i suoi caratteri nell'ordine di lettura, che e' quello del .md: si guarda fra ognuno e il dopo, e si dice solo cio'
            che si sa (segni_del_vuoto)."""
            _, di_piu, di_meno = segni_della_tabella()
            if not (set(di_piu) | set(di_meno)) & SEGNI_DI_CELLA:
                return [], "", ""
            accanto = [soli_segni[q] for q in ((c["r"] - 1, c["c0"]), (c["r"] + 1, c["c0"]), (c["r"], c["c0"] - 1), (c["r"], c["c1"] + 1)) if q in soli_segni]
            testo = gradi(c["v"])
            bordi = [-1, *(k for _, k in forti_di(testo)), len(testo)]
            scritti = [[x for y in testo[da + 1:al] for x in segno_unico(y)] for da, al in zip(bordi, bordi[1:])]
            stampati: list[list[int]] = [[] for _ in scritti]
            for n, (m, quanto) in vicini_dei_segni().items():
                # un segno lontano da ogni carattere, dove il .md ha accanto una cella vuota, o di soli segni, e' il suo
                if m not in fila or quanto > 1.2 and accanto:
                    continue
                # sta fra due caratteri della sua riga, e il piu' vicino puo' non essere ne' l'uno ne' l'altro: in «m³)» la parentesi e' piu' vicina alla «m»
                k, in_riga_con = fila.index(m), lambda q: abs(pg.cy[q] - pg.cy[n]) < 0.8 * alt
                while k < len(fila) and pg.cx[fila[k]] < pg.cx[n] and in_riga_con(fila[k]):
                    k += 1
                while k and pg.cx[n] < pg.cx[fila[k - 1]] and in_riga_con(fila[k - 1]):
                    k -= 1
                stampati[k].append(n)
            for k, m in enumerate(fila):
                stampati[k] += [m] if gradi(pg.ch[m]) != pg.ch[m] else []
            persi, troppi = [], collections.Counter()
            for k, (li, qui) in enumerate(zip(scritti, stampati)):
                qui.sort(key=lambda n: pg.x0[n])
                suoi, di_troppo = self.segni_del_vuoto(p, fila[k - 1] if k else None, fila[k] if k < len(fila) else None, qui, li, SEGNI_DI_CELLA)
                persi += [(segno_unico(pg.ch[qui[x]]), qui[x], k) for x in suoi]
                troppi.update(li[x] for x in di_troppo)
            # quelli che il .md ha nella cella accanto, o altrove nella tabella, non mancano: uno attaccato a una lettera della cella, o fra due, e' il suo
            restano, soli = sum(accanto, collections.Counter()), []
            alla_pari = lambda n, *lettere: all(abs(pg.cy[n] - pg.cy[m]) <= 0.4 * alt for m in lettere)  # noqa: E731
            for x, n, k in persi:
                m, quanto = vicini_dei_segni().get(n, (n, 0))
                if restano[x] > 0 and not (quanto <= 0.25 and alla_pari(n, m) or 0 < k < len(fila) and alla_pari(n, *fila[k - 1:k + 1])):
                    restano[x] -= 1
                elif sum(y == x for y, _ in soli) < di_piu[x] and si_vede(n, fila[max(0, k - 1)]):
                    soli.append((x, n))
            # e un segno cambiato in una di quelle celle e' il suo
            troppi = (troppi + (restano if soli and accanto else collections.Counter())) & di_meno
            nel_pdf, nel_md = "".join(x for x, _ in soli), "".join(x * q for x, q in troppi.items() if x in SEGNI_DI_CELLA)
            gia_detti[0].update(nel_pdf)
            gia_detti[1].update(nel_md)
            return sorted(n for _, n in soli), nel_pdf, nel_md

        def segni_diversi(nel_pdf: list[int], nel_md: str) -> str:
            """La nota di una cella cambiata i cui segni non sono quelli della pagina; vuota se lo sono."""
            a, b = segni_della_cella("".join(pg.ch[n] for n in nel_pdf)), segni_della_cella(nel_md)
            gia_detti[0].update(a - b)
            gia_detti[1].update(b - a)
            return "" if a == b else nota_dei_segni("".join((a - b).elements()), "".join((b - a).elements()))

        def livello_o_ordine(suoi: list[int], latex: str) -> tuple[list[int], str] | None:
            """Di una cella cambiata che porta le lettere e le cifre della pagina, il carattere che sta a un'altra altezza, «D_{1}» e «D1», o,
            con una nota vuota, tutti, se stanno in un altro ordine, «10^{21}» e «10^{12}». None se torna. Di un carattere di cui non si sa
            l'altezza, in una frazione o in fondo a un indice lungo, non si dice."""
            a, b = ([x for x in lista if x[0].isalnum()] for lista in (livelli_pdf(pg, suoi, normale_tab), livelli_latex(latex, display=False)))
            sicuri = ("base", "sup", "sub")
            if [x[0] for x in a] == [x[0] for x in b]:
                return next((([n], f"'{ch}': nel PDF è {NOMI_LIVELLO[lva]}, nel .md è {NOMI_LIVELLO[lvb]}") for (ch, lva, n, _), (_, lvb, _) in zip(a, b)
                             if lva != lvb and lva in sicuri and lvb in sicuri and not self.nel_suo_livello(pg, n, lva, lvb)), None)
            # un apice sopra un pedice si legge in due ordini: contano le lettere di ogni altezza, ognuna nel suo ordine
            return (suoi, "") if {x[1] for x in a + b} <= set(sicuri) and any(
                [x[0] for x in a if x[1] == lv] != [x[0] for x in b if x[1] == lv] for lv in sicuri) else None

        def tratto(n: int) -> list[int]:
            """Cio' che sta attaccato a un carattere, alla stessa altezza; una barra ai capi e' della riga."""
            fila = sorted((m for m in idx if pg.ch[m].strip() and abs(pg.base[m] - pg.base[n]) <= 0.12 * pg.taglia[n]), key=lambda m: pg.x0[m])
            da = fino = fila.index(n)
            while da and (pg.x0[fila[da]] - pg.x1[fila[da - 1]]) * pg.w < 0.6 * pg.taglia[n]:
                da -= 1
            while fino + 1 < len(fila) and (pg.x0[fila[fino + 1]] - pg.x1[fila[fino]]) * pg.w < 0.6 * pg.taglia[n]:
                fino += 1
            return [m for k, m in enumerate(fila[da:fino + 1]) if pg.ch[m] not in "/\u2044" or 0 < k < fino - da]

        def nota_degli_indici(voci: list[tuple[list[int], str, str, str]]) -> tuple[list[int], str]:
            """La nota di una cella con tutti gli indici che non tornano, e i loro caratteri: di quelli che stanno attaccati un pezzo solo, «s;dry», con il
            segno che hanno davanti o in coda, «−1/4». Di uno che nella pagina non si ritrova la voce porta le lettere."""
            per_tratto, pezzi = collections.defaultdict(set), []
            for suoi, nel_pdf, nel_md, lettere in voci:
                for n in suoi if not lettere else suoi[:1]:
                    per_tratto[(*((n,) if lettere else tratto(n)), nel_pdf, nel_md, lettere)].update(suoi if lettere else [n])
            for (*fila, nel_pdf, nel_md, lettere), suoi in per_tratto.items():
                if not lettere:
                    da, a = min(map(fila.index, suoi)), max(map(fila.index, suoi)) + 1
                    da -= bool(da and pg.ch[fila[da - 1]] in MENO_IN_CELLA | {"+", "±"})
                    a += bool(a < len(fila) and pg.ch[fila[a]] in MENO_IN_CELLA | {"+"})
                    suoi = fila[da:a]
                scritti = lettere or re.sub(r"\s+", " ", "".join("".join(c for c, _ in pg.forti([n])) or pg.zona([n]) for n in suoi))
                pezzi.append((sorted(suoi, key=lambda n: pg.x0[n]), f"'{scritti}': nel PDF è {NOMI_LIVELLO[nel_pdf]}, nel .md è {NOMI_LIVELLO[nel_md]}"))
            pezzi.sort(key=lambda x: (pg.x0[x[0][0]], pg.cy[x[0][0]]))
            return sorted({n for x, _ in pezzi for n in x}), "apici e pedici diversi: " + "; ".join(nota for _, nota in pezzi)

        def indici_diversi(suoi: list[int], latex: str, sbagliati: list[tuple[list[int], str, str, str]]) -> tuple[list[tuple[list[int], str, str, str]], tuple | None]:
            """Di una cella che nessuno ha toccato, gli indici che non tornano: quelli gia' trovati e i caratteri che la pagina stampa in apice o a pedice
            e il .md porta in linea, o all'altezza opposta, ognuno con quelli che stanno con lui, «−1/4». Se non ce n'e', il meno che ha uno solo dei due."""
            if re.search(r"\\x\w*arrow", latex):
                return sbagliati, None   # il testo sopra una freccia la pagina lo stampa alzato, e non e' un indice
            # «™» e «º» sono caratteri gia' alti
            latex = "".join({"<super>": "^{%s}", "<sub>": "_{%s}"}.get(unicodedata.decomposition(x).split(" ")[0], "%s") % x for x in latex)
            tutti = livelli_latex(latex, False, "/\u2044" + "".join(MENO))
            a = [x for x in livelli_pdf(pg, suoi, normale_tab) if x[0].isalnum()]
            b = [(c, lv, k) for k, (c, lv, _) in enumerate(tutti) if c.isalnum()]
            piatto = "".join(c for c, _, _ in tutti).replace("\u2044", "/")
            basi, quota = [pg.base[n] for _, lv, n, _ in a if lv == "base"], {}
            for _, lv, n, _ in a:
                if n in pg.citazioni:
                    continue
                vicino = livello_dal_vicino(pg, n)
                if lv == "altro" and basi and normale_tab:
                    # lontano dalla sua lettera, dopo una parentesi: l'altezza la dice la riga della cella
                    d = min((pg.base[n] - y for y in basi), key=abs) / normale_tab
                    quota[n] = "sup" if 0.15 < d < 0.6 else "sub" if -0.6 < d < -0.08 else lv
                elif vicino in (lv, "") or lv == "base" and pg.taglia[n] < 0.97 * (normale_tab or 0):
                    quota[n] = vicino or lv   # un indice di corpo 8 fra lettere di corpo 9 e' un indice

            def di_frazione(suo: list[int], livello: str) -> bool:
                """Una frazione composta con le cifre piccole, «½», la pagina la stampa con il numeratore alzato o il denominatore abbassato, e con la
                barra o con una riga disegnata: nel .md sta in linea."""
                parti = [sorted((suo, tratto(m)), key=lambda x: -pg.base[x[0]]) for m in suoi if quota.get(m) not in ("base", livello)]
                return any("/".join("".join(pg.ch[q] for q in x) for x in due) in piatto for due in parti)

            def conta(m: int, prima: int | None, dopo: int | None) -> bool:
                """Un meno in apice, «kg^{−1}», staccato fra due lettere, «a − b», o attaccato al numero che ha dopo, «−20 °C»: il trattino di una
                parola, «SP-1», no."""
                if prima is not None and (livello_dal_vicino(pg, m) or dopo is not None and pg.ch[m] == "−"
                                          and max(pg.x0[m] - pg.x1[prima], pg.x0[dopo] - pg.x1[m]) * pg.w > 0.2 * pg.taglia[m]):
                    return True
                return dopo is not None and pg.ch[dopo].isdigit() and abs(pg.base[m] - pg.base[dopo]) < 0.12 * pg.taglia[dopo] \
                    and (pg.x0[dopo] - pg.x1[m]) * pg.w < 0.25 * pg.taglia[dopo] \
                    and (prima is None or pg.ch[m] == "−" or (pg.x0[m] - pg.x1[prima]) * pg.w > 0.15 * pg.taglia[dopo])
            voci, nel_md_di = [], {}
            for blocco in difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False).get_matching_blocks():
                if blocco.size < 3 and not blocco.size == len(a) == len(b):
                    continue
                for (_, _, n, _), (_, nel_md, _) in zip(a[blocco.a:blocco.a + blocco.size], b[blocco.b:blocco.b + blocco.size]):
                    nel_md_di[n] = nel_md
            # con lui quelli che gli stanno attaccati, e che il .md porta alla stessa altezza. Anche quella opposta: un pedice scritto in apice ha le stesse cifre, e
            # nessun altro confronto lo direbbe. Li' lo deve dire la lettera accanto: nel denominatore di una frazione un esponente sta piu' in basso della riga
            for n, nel_md in nel_md_di.items():
                opposta = nel_md in ("sup", "sub") and nel_md != quota.get(n) and livello_dal_vicino(pg, n) == quota.get(n)
                if quota.get(n) in ("sup", "sub") and (nel_md == "base" or opposta) and not di_frazione(tratto(n), quota[n]):
                    voci.append(([m for m in tratto(n) if nel_md_di.get(m) == nel_md], quota[n], nel_md, ""))
            detti = {n for x in voci for n in x[0]}
            voci += [x for x in sbagliati if not set(x[0]) <= detti]
            if voci or not a or [x[0] for x in a] != [x[0] for x in b]:
                return voci, None
            capi, dal_md = [None, *(x[2] for x in a), None], [-1, *(x[2] for x in b), len(tutti)]
            stampati = [segni_fra(x, y) for x, y in zip(capi, capi[1:])]
            scritti = [[lv for c, lv, _ in tutti[x + 1:y] if c in MENO] for x, y in zip(dal_md, dal_md[1:])]
            trattini = [[m for m in x if e_un_meno(m) and (nel_md or si_vede(m, dopo if prima is None else prima))]
                        for x, nel_md, prima, dopo in zip(stampati, scritti, capi, capi[1:])]
            if sum(map(len, trattini)) == sum(map(len, scritti)):
                return [], None   # un apice sopra un pedice si legge in due ordini, e il suo meno cambia di posto
            for k, (prima, dopo) in enumerate(zip(capi, capi[1:])):
                perso = next((m for m in trattini[k] if not scritti[k] and conta(m, prima, dopo)), None)
                if perso is not None:
                    return [], ([perso], pg.ch[perso] if norm(pg.ch[perso]) in MENO else "−", "")
                if scritti[k] and not stampati[k] and (scritti[k][0] != "base" or prima is None and pg.ch[dopo].isdigit()):
                    return [], (suoi, "", "−")
            return [], None

        def diverse(c: dict, lettere: list[tuple[str, int]], sbagliati: list[tuple[list[int], str, str, str]]) -> list[tuple[list[int], str, str, list[int] | None]]:
            """Cio' che si dice di una cella le cui lettere tornano: in un punto tutti gli indici, quelli gia' trovati e gli altri, e in un altro tutti i
            segni che ha uno solo fra la pagina e il .md, con il meno e con un trattino fra due cifre, «10–20 °C». Gli indici che nessuno ha ancora
            trovato, e i segni che non sono quel trattino, solo se nessuno l'ha toccata. Di ognuno i caratteri della pagina, la nota, il testo e il
            posto nel .md."""
            fila, intatta = [n for _, n in lettere], (c["r"], c["c0"]) not in cambiate
            suoi, (latex, posto) = list(dict.fromkeys(fila)), c["suo"] if c["suo"][0] is not None else (c["lx"], c["posto_md"])
            voci, meno = indici_diversi(suoi, latex, sbagliati) if intatta and c["suo"][0] is not None else (sbagliati, None)
            out = [(*nota_degli_indici(voci), latex.strip(), posto)] if voci else []
            # un apice sopra un pedice, «SO4» con «2–» in alto, si legge in due ordini: fra le sue due cifre non c'e' un trattino
            solo_md = next((nel_md for (cifre, nel_md), n, dopo in zip(coppie_con_trattino(c["v"]), fila, fila[1:])
                            if cifre and nel_md != trattino_accanto(n, dopo, nel_md) and not (abs(pg.cy[n] - pg.cy[dopo]) < 0.7 * alt and pg.x0[dopo] < pg.cx[n])),
                           None) if "".join(x for x, _ in lettere) == c["t"] and not meno else None
            posti, persi, troppi = altri_segni(c, fila) if intatta and "".join(x for x, _ in lettere) == c["t"] else ([], "", "")
            if meno or solo_md is not None or persi or troppi:
                suo, trattino, di_troppo = meno or ([] if solo_md is None else sorted(set(fila)), "–" if solo_md is False else "", "–" if solo_md else "")
                out.append((sorted({*suo, *posti}) or suoi, nota_dei_segni(trattino + persi, di_troppo + troppi),
                            latex.strip() if meno else c["v"].replace("\u2063", "").strip(), posto if meno else c["posto_md"]))
            return out

        def controlla_celle(gruppo: list[list[int]], righe: list[list[dict]]) -> list[tuple[str, str, str]]:
            """Le colonne di una tabella non si sovrappongono: da sinistra a destra, i caratteri del PDF
            devono essere prima tutti quelli della colonna 1, poi tutti quelli della colonna 2, e cosi' via
            (le colonne legate da una cella unita contano come una). Dentro una colonna, dall'alto in basso,
            prima quelli della riga piu' in alto. Dentro ogni cella, infine, lo stesso ordine di lettura."""
            segni = segni_della_riga(gruppo) if any((c["r"], c["c0"]) in cambiate for riga in righe for c in riga) else {}

            def con_i_segni(suoi: list[int]) -> tuple[list[int], str]:
                """I segni che la pagina porta accanto ai caratteri di una cella, e il testo che la cella ha sulla pagina con loro."""
                accanto = [n for n, m in segni.items() if m in suoi]
                return accanto, pg.zona(sorted([*suoi, *accanto], key=lambda n: pg.x0[n]))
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
                viste.add((c["r"], c["c0"]))
                return nome_della_cella(c["r"], c["c0"])

            def uguali(seg, t):
                return collections.Counter(u[0] for u in seg) == collections.Counter(t)

            def adesso(celle: list[dict]) -> str:
                """Cio' che il .md porta nelle celle, anche in una rimessa com'era nella lettura per confrontarla."""
                return "".join(c.get("nuova", c["t"]) for c in celle)

            out = []
            nella_cella.clear()
            cella_del_md.clear()
            pos = 0
            for col in colonne:
                per_riga = collections.defaultdict(list)
                for c in col["celle"]:
                    per_riga[c["r"]].append(c)
                in_ordine = [c for r in sorted(per_riga) for c in sorted(per_riga[r], key=lambda c: c["c0"])]
                tutto = "".join(c["t"] for c in in_ordine)
                seg = unita[pos:pos + len(tutto)]
                pos += len(tutto)
                if not uguali(seg, tutto):
                    out.append((nome(col["celle"][0]), "".join(u[0] for u in seg), adesso(in_ordine)))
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
                        out.append((nome(cc[0]), "".join(u[0] for u in sub), adesso(cc)))
                        break
                    # una riga del PDF appartiene a una sola riga della tabella: se questa riga prende caratteri
                    # da una riga del PDF gia' usata dalla riga sopra, i conti tornano solo per caso (due celle
                    # scambiate che differiscono per un carattere che c'e' anche nella riga accanto)
                    linee_ora = {linea_di[u[1]] for u in sub if u[1] in linea_di}
                    if linee_ora & linee_prima:
                        out.append((nome(cc[0]), "".join(u[0] for u in sub), adesso(cc)))
                        break
                    linee_prima = linee_ora
                    sub_x = sorted(sub, key=lambda u: (pg.x0[u[1]], pg.cy[u[1]]))
                    w = 0
                    for c in cc:
                        s2 = sub_x[w:w + len(c["t"])]
                        w += len(c["t"])
                        if not uguali(s2, c["t"]):
                            out.append((nome(c), "".join(u[0] for u in s2), adesso([c])))
                            break
                        letto, finora = in_riga(s2), len(out)
                        viste.add((c["r"], c["c0"]))
                        guardate.add((c["r"], c["c0"]))
                        if c["c0"] == c["c1"] and "nuova" not in c:
                            sotto[c["r"], c["c0"]] = [u[1] for u in s2]
                        if "nuova" in c:
                            # la riga torna con la cella com'era nella lettura, e il .md non la porta piu' cosi'
                            idx_m = sorted(set(u[1] for u in s2))
                            out.append((nome(c), con_i_segni(idx_m)[1], c["nuova"]))
                            nella_cella[len(out) - 1], cella_del_md[len(out) - 1] = idx_m, c["posto_md"]
                            continue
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
                            meni = [n for n in segni_stampati if xa <= pg.cx[n] <= xb and ya <= pg.cy[n] <= yb and e_un_meno(n)]
                            meno_md = sum(1 for ch in c["lx"] if ch in MENO_IN_CELLA)
                            meno_pdf = len(meni) if len(meni) <= meno_md else sum(si_vede(n, idx_m[-1]) for n in meni)
                            if meno_pdf != meno_md:
                                _, persi, troppi = altri_segni(c, [u[1] for u in in_riga_unita(s2)]) if (c["r"], c["c0"]) not in cambiate else ([], "", "")
                                out.append((nome(c), letto, c["lx"].strip(), f"segni meno: nel PDF {meno_pdf}, nel .md {meno_md}" if not persi + troppi else
                                            nota_dei_segni("−" * (meno_pdf - meno_md) + persi, "−" * (meno_md - meno_pdf) + troppi)))
                                nella_cella[len(out) - 1], cella_del_md[len(out) - 1] = idx_m, c["posto_md"]
                                continue
                        sbagliati = []
                        if letto != c["t"] and not c["f"]:
                            out.append((nome(c), letto, c["t"]))
                            nella_cella[len(out) - 1], cella_del_md[len(out) - 1] = idx_m, c["posto_md"]
                            continue
                        if c["f"] and c.get("lx"):
                            # apici e pedici della cella: stessi caratteri, ma allo stesso livello?
                            idx_c = list(dict.fromkeys(u[1] for u in s2))
                            lx_piatto = re.sub(r"\s+", "", c["lx"]).replace("−", "-")
                            nel_pdf_c = livelli_pdf(pg, idx_c, normale_tab)
                            for chiave, ch, lva, lvb in confronta_livelli(nel_pdf_c, livelli_latex(c["lx"], display=False), chiuse):
                                if (lva, lvb) == ("sup", "base") and any(
                                        ch in x and x.replace("−", "-") in lx_piatto
                                        for x in getattr(self, "apici_md", ())):
                                    continue  # nel .md finale e' gia' un apice (m²)
                                if not self.nel_suo_livello(pg, chiave, lva, lvb):
                                    suoi_ = posti_del_livello(nel_pdf_c, chiave, ch, lva)
                                    sbagliati.append((suoi_ or idx_m, lva, lvb, "" if suoi_ else ch))
                        for posti, nota, nel_md_c, posto_c in diverse(c, in_riga_unita(s2), sbagliati):
                            out.append((nome(c), letto, nel_md_c, nota))
                            nella_cella[len(out) - 1], cella_del_md[len(out) - 1] = posti, posto_c
                        if len(out) == finora and (c["r"], c["c0"]) in cambiate:
                            suoi_segni, stampata = con_i_segni(idx_m)
                            altezza = livello_o_ordine(list(dict.fromkeys(u[1] for u in s2)), c["lx"])
                            nota = altezza[1] if altezza else segni_diversi(suoi_segni, c["v"]) if segni_cambiati(c) else ""
                            if altezza or nota:
                                out.append((nome(c), stampata, c["lx"].strip() or c["t"], *([nota] if nota else [])))
                                nella_cella[len(out) - 1], cella_del_md[len(out) - 1] = altezza[0] if altezza else idx_m, c["posto_md"]
            # una cella che la lettura aveva vuota, e la pagina anche
            out += [(nome(c), "", c["nuova"]) for riga in righe for c in riga if "nuova" in c and not c["t"]]
            return out

        def com_era(r: int, li: int) -> tuple[int, int] | None:
            """Una riga che non torna con il PDF, provata con le celle cambiate com'erano nella lettura, una sola o piu' d'una: se cosi' torna,
            sono quelle a non essere come la pagina, e di ognuna si sa che cosa la pagina porta."""
            sue = [c for riga in griglia[r:r + 3] for c in riga if cambiate.get((c["r"], c["c0"])) is not None]
            for quante in range(1, len(sue) + 1 if len(sue) <= 6 else 2):
                for alcune in itertools.combinations(sue, quante):
                    adesso = [c["t"] for c in alcune]
                    for c in alcune:
                        c["t"] = "".join(x for x, _ in forti_di(cambiate[c["r"], c["c0"]]))
                    trovato = prova_riga(r, li)
                    if trovato and trovato[1] > li and all(c["r"] < r + trovato[0] for c in alcune):
                        for c in alcune:
                            c["nuova"] = c["lx"].strip()
                        return trovato
                    for c, t in zip(alcune, adesso):
                        c["t"] = t
            return None

        def prova_riga(r: int, li: int, max_righe: int = 3):
            """Le righe di B da r (1, 2 o 3 insieme, per le celle unite in verticale) corrispondono
            alle linee del PDF da li in poi? Restituisce (quante righe di B, linea dopo l'ultima) o None."""
            for quante in range(1, max_righe + 1):
                bag_b = collections.Counter("".join(c["t"] for riga in griglia[r:r + quante] for c in riga))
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
        # per ogni problema, nell'ordine, i caratteri delle righe del PDF che riguarda, e quelli della cella, se e' di una cella
        # sola e la tabella non e' stampata di traverso (gruppo_tabella)
        righe_pdf: list[list[int]] = getattr(self, "righe_dei_problemi", [])
        celle_pdf: list[list[int]] = getattr(self, "celle_dei_problemi", [])
        # e la riga del blocco del .md, con la colonna se il problema e' di una cella
        nel_md: list[list[int | None] | None] = getattr(self, "posti_md_dei_problemi", [])

        def delle(da: int, a: int) -> list[int]:
            return [n for ln in linee[da:a] for n in ln]

        controllate = 0
        righe_di: dict[int, int] = {}   # di ogni riga stampata che torna la riga della tabella, e le righe della tabella che tornano
        tornate: set[int] = set()
        li = 0
        r = 0
        while r < len(griglia):
            trovato = prova_riga(r, li) or com_era(r, li)
            if trovato is None:
                vista_b = " | ".join(c["t"] for c in griglia[r])
                # la riga si dice intera: delle sue celle cambiate resta da dire quella che ha cambiato un segno solo, che cosi' non si vede
                viste |= {(c["r"], c["c0"]) for c in griglia[r] if (letta := cambiate.get((c["r"], c["c0"]), "")) is None
                          or c["t"] != "".join(x for x, _ in forti_di(letta))}
                vista_a = pg.zona(linee[li]) if li < len(linee) else "(fine della tabella)"
                # che cosa non torna: caratteri della riga di B che il PDF non ha subito, e viceversa
                bag_b = collections.Counter("".join(c["t"] for c in griglia[r]))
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
                ripresa = next(((r2, l2) for torna in (lambda r2, l2: prova_riga(r2, l2, 1), com_era) for r2 in range(r + 1, min(r + 4, len(griglia)))
                                for l2 in range(li, min(li + 7, len(linee))) if torna(r2, l2)), None)
                # una riga della tabella puo' stare su piu' righe stampate: tutte quelle fino a dove il confronto riprende
                # se non riprende, fino alla riga stampata che le somiglia di piu': la prima puo' essere il resto della riga sopra
                # (nell'ordine: in una tabella di numeri un'altra riga puo' portare le stesse cifre)
                di_b = "".join(c["t"] for c in griglia[r])

                def simile(q: int) -> float:
                    stampata = "".join(c for n in sorted(linee[q], key=lambda n: pg.x0[n]) for c, _ in pg.forti([n]))
                    return difflib.SequenceMatcher(None, di_b, stampata, autojunk=False).ratio()
                fino = max(ripresa[1] if ripresa else
                           max(range(li, min(li + 7, len(linee))), key=simile, default=li) + 1, fine, li + 1)
                righe_pdf.append(delle(li, fino))
                ferme.append((griglia[r], delle(li, fino)))
                celle_pdf.append([])
                nel_md.append([nel_blocco[r][0], None] if usa_md else None)
                if ripresa is None:
                    if r + 1 < len(griglia):
                        problemi.append((r + 1, "", "", f"righe da {r + 2} a {len(griglia)} non confrontabili "
                                                            "cella per cella dopo la differenza"))
                        righe_pdf.append(delle(fino, len(linee)))
                        celle_pdf.append([])
                        nel_md.append(None)
                    li = len(linee)
                    break
                r, li = ripresa
                continue
            quante, fine = trovato
            righe_di.update((q, r) for q in range(li, fine))
            tornate.update(range(r, r + quante))
            if fine > li:
                controllate += quante
                ferme += [(riga, delle(li, fine)) for riga in griglia[r:r + quante]]
                for x, (cella, nel_pdf, nel_b, *nota) in enumerate(controlla_celle(linee[li:fine], griglia[r:r + quante])):
                    righe_pdf.append(delle(li, fine))
                    celle_pdf.append([] if verso else nella_cella.get(x, []))
                    nel_md.append(cella_del_md.get(x))
                    problemi.append((r, nel_pdf, nel_b, f"{cella} " + (
                        nota[0] if nota and nota[0].startswith(("segni ", "apici e pedici ")) else
                        f"apici e pedici diversi: {nota[0]}" if nota else
                        "nel PDF, in quella posizione, i caratteri (o il loro ordine) sono diversi")))
                # una cella di soli segni, «–», non ha un carattere che dica dove sta: se una e' cambiata si contano quelli della riga
                di_segni = [c for riga in griglia[r:r + quante] for c in riga if not c["t"] and "nuova" not in c]
                viste |= {(c["r"], c["c0"]) for c in di_segni}
                if any(segni_cambiati(c) for c in di_segni):
                    da_soli = [n for n, m in segni_della_riga(linee[li:fine]).items() if m is None]
                    nota = segni_diversi(da_soli, "".join(c["v"] for c in di_segni))
                    if nota:
                        righe_pdf.append(delle(li, fine))
                        celle_pdf.append([])
                        nel_md.append(None)
                        problemi.append((r, pg.zona(da_soli), "", "in una cella di soli segni, " + nota))
            li = fine
            r += quante
        # dove una riga si ferma a una cella che non torna, le altre si ritrovano dai due capi della riga stampata, finche' le lettere tornano: un
        # indice portato in linea vi sta lo stesso
        for riga, suoi in ferme:
            lettere = [u for ln in righe_stampate([(c, n) for n in suoi for c, _ in pg.forti([n])]) for u in ln]
            testo, piene = "".join(u[0] for u in lettere), [c for c in riga if c["t"]]
            if all((c["r"], c["c0"]) in guardate for c in piene):
                continue
            posto: dict[int, int] = {}
            da, fino = 0, len(testo)
            for c in piene:
                if not testo.startswith(c["t"], da):
                    break
                posto[c["c0"]] = da
                da += len(c["t"])
            for c in reversed(piene):
                if not testo.endswith(c["t"], 0, fino):
                    break
                fino -= len(c["t"])
                posto.setdefault(c["c0"], fino)
            for c in piene:
                if c["c0"] not in posto or (c["r"], c["c0"]) in guardate or (c["r"], c["c0"]) in cambiate:
                    continue
                for posti, nota, nel_md_c, posto_c in diverse(c, lettere[posto[c["c0"]]:posto[c["c0"]] + len(c["t"])], []):
                    righe_pdf.append(suoi)
                    celle_pdf.append([] if verso else posti)
                    nel_md.append(posto_c)
                    problemi.append((c["r"], c["t"], nel_md_c, f"{nome_della_cella(c['r'], c['c0'])} {nota}"))
        # una cella di un segno solo, «±», lontano da ogni lettera, non ha un carattere che dica dove sta: se quel segno manca in tutta la tabella si dice una
        # volta, dove la pagina lo stampa. Una riga che non torna ha gia' il suo punto
        tutti, di_piu, di_meno = segni_della_tabella()
        in_riga_giusta = {n for q in righe_di for n in linee[q]}
        soli = [(x, n, m) for x, n, m, solo in tutti if solo and m in in_riga_giusta and x in SEGNI_DI_CELLA]
        a, b = collections.Counter(x for x, _, _ in soli), sum((q for (y, _), q in soli_segni.items() if y in tornate), collections.Counter())
        persi, troppi = (x & (y - z) for x, y, z in zip((a - b, b - a), (di_piu, di_meno), gia_detti))
        uno = next(((n, m) for x, n, m in soli if x in persi and self.segno_certo(p, n) and si_vede(n, m)), None)
        if uno:
            nota = nota_dei_segni("".join(x * q for x, q in persi.items()), "".join(x * q for x, q in troppi.items() if x in SEGNI_DI_CELLA))
            stampata = next(k for k, ln in enumerate(linee) if uno[1] in ln)
            righe_pdf.append(linee[stampata])
            celle_pdf.append([] if verso else [uno[0]])
            nel_md.append(None)
            problemi.append((righe_di[stampata], "".join(persi), "", "in una cella di soli segni, " + nota))
        # accanto a una cella vuota le lettere tornano anche se il testo sta nella colonna sbagliata: dove stanno le colonne lo dicono le celle che
        # nessuno ha cambiato
        colonne: dict[int, tuple[float, float]] = {}
        for (y, c), suoi in sotto.items():
            if (y, c) not in cambiate:
                da, a = colonne.get(c, (math.inf, -math.inf))
                colonne[c] = min(da, *(pg.x0[n] for n in suoi)), max(a, *(pg.x1[n] for n in suoi))
        for (y, c), suoi in sotto.items():
            if (y, c) in cambiate and c in colonne:
                x0, x1 = min(pg.x0[n] for n in suoi), max(pg.x1[n] for n in suoi)
                sua = max(colonne, key=lambda k: min(x1, colonne[k][1]) - max(x0, colonne[k][0]))
                if min(x1, colonne[c][1]) <= max(x0, colonne[c][0]) and min(x1, colonne[sua][1]) > max(x0, colonne[sua][0]):
                    righe_pdf.append(sorted(suoi))
                    celle_pdf.append([] if verso else sorted(suoi))
                    nel_md.append(next(x["posto_md"] for x in griglia[y] if x["c0"] == c))
                    problemi.append((y, pg.zona(sorted(suoi, key=lambda n: pg.x0[n])), "", f"{nome_della_cella(y, c)} nel PDF sta sotto la colonna {sua + 1}"))
        if li < len(linee):
            righe_pdf.append(delle(li, len(linee)))
            celle_pdf.append([])
            nel_md.append(None)
            problemi.append((len(griglia) - 1, " / ".join(pg.zona(ln) for ln in linee[li:li + 3]), "(niente)",
                             "nel PDF ci sono righe in piu' alla fine della tabella"))
        return [("controllate", controllate)] + problemi

    def inchiostro(self, p: int, indici: list[int]) -> bool:
        """C'e' qualcosa di stampato dove stanno questi caratteri? Si disegna la pagina (una volta) e si contano
        i punti scuri nel riquadro stretto dei caratteri: basta l'1% per dire che si vede."""
        pg = self.pagina(p)
        return self.macchiato(p, min(pg.x0[n] for n in indici), min(pg.cy[n] - pg.alt[n] / 2 for n in indici),
                              max(pg.x1[n] for n in indici), max(pg.cy[n] + pg.alt[n] / 2 for n in indici))

    def macchiato(self, p: int, sinistra: float, su: float, destra: float, giu: float) -> bool:
        """C'e' qualcosa di stampato in un riquadro, in frazioni della pagina?"""
        cache = self.__dict__.setdefault("_disegni", {})
        if p not in cache:
            cache.clear()   # una pagina per volta: bastano per fuori_zona, che lavora pagina per pagina
            cache[p] = self.doc[p].render(scale=2).to_pil().convert("L")
        img = cache[p]
        W, H = img.size
        x0, x1 = max(0, int(sinistra * W)), min(W, int(destra * W) + 1)
        y0, y1 = max(0, int(su * H)), min(H, int(giu * H) + 1)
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
                    if pg.ch[n].strip() and (pg.cy[n] < 0.07 or pg.cy[n] > 0.93) and n not in getattr(pg, "filigrana", ()):
                        righe[round(pg.cy[n] / 0.006)].append(n)
                viste = {re.sub(r"\s+", "", "".join(pg.ch[n] for n in sorted(r, key=lambda n: pg.cx[n]))).lower()
                         for r in righe.values()}
                self._testate.update(v for v in viste if v)
        return self._testate

    def fuori_zona(self, p: int, fuori: list[int]):
        """Testo del PDF che non sta in nessuna zona letta da MinerU: raggruppato per righe."""
        pg = self.pagina(p)
        if filigrana := getattr(pg, "filigrana", ()):
            self.stat["caratteri di una filigrana (non sono testo della pagina)"] += len(filigrana)
        forti = {n for _, n in pg.forti(fuori)}
        if not forti:
            return
        righe: list[list[int]] = []
        for n in sorted(fuori, key=lambda n: (round(pg.cy[n] / 0.006), pg.cx[n])):
            if righe and abs(pg.cy[n] - pg.cy[righe[-1][-1]]) < 0.006 and pg.cx[n] - pg.cx[righe[-1][-1]] < 0.08:
                righe[-1].append(n)
            else:
                righe.append([n])
        # le etichette di un disegno (nomi, numeri sugli assi, frecce con lettere) che l'immagine salvata mostra sono contenuto della
        # figura, che nel .md c'e' come immagine e non si verifica. Di una mappa che non dice il riquadro dell'immagine contano
        # anche quelle appena fuori
        figure_p = self.immagini_mostrate(p)
        for r in righe:
            nf = sum(n in forti for n in r)
            if not nf:
                continue
            if figure_p and all(any(b[0] - M <= pg.cx[n] <= b[2] + M and b[1] - M <= pg.cy[n] <= b[3] + M
                                    for b, M in figure_p) for n in r):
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
                       "testo del PDF che MinerU non ha messo in nessun blocco", giallo=r)

    # ---- figure

    TESTO_TOLTO = "testo tolto con una figura"
    DISEGNO_CHE_MANCA = "disegno che manca"
    FIGURA_SALTATA = "figura saltata dalla lettura"
    FIGURA_A_PEZZI = "figura a pezzi"
    DIDASCALIA_SOLA = "didascalia senza figura"
    SCRITTA_FUORI = "scritta di una figura fuori dall'immagine"
    FUORI_POSTO = "figura fuori posto"
    PANNELLO_ALTRUI = "pannello di un'altra figura"
    SENZA_NOME = "figura senza nome"
    NOME_DOPPIO = "due figure con lo stesso nome"
    TESTO_NELLA_DIDASCALIA = "testo in una didascalia"
    FUORI_ORDINE = "testo fuori ordine"
    SENZA_INIZIO = "un testo che nel .md comincia a metà di una frase"

    def immagini_mostrate(self, p: int, tabelle: bool = False) -> list[tuple[list[float], float]]:
        """I riquadri della pagina che le immagini del .md mostrano, ognuno con la tolleranza con cui si guarda. Li dice la mappa. Una
        mappa scritta prima che li dicesse ha un'immagine per pezzo, salvata con le sue etichette, e il suo riquadro si rifa'. Di
        un'immagine che una persona ha messo al posto di un testo non si sa che cosa mostra. L'immagine di una tabella porta i disegni delle
        celle, e non sta per le sue parole: conta solo se si chiede."""
        out = []
        for k, e in enumerate(self.elementi):
            if e["tipo"] == "figura" and "](figures/" in self.md[k] and any(x["p"] == p for x in e["fonti"]) and (tabelle or not e.get("tabella")):
                fg = self.foglie(p)
                out += [(e["riquadro"], 0.0)] if e.get("riquadro") else \
                    [(figure.figura_allargata(self.pagina(p), fg, (x["i"], x["s"])), 0.03) for x in e["fonti"]
                     if x["p"] == p and (x["i"], x["s"]) in fg and figure.e_un_corpo(fg[x["i"], x["s"]])]
        return out

    def testi_tolti(self, assegnati: dict):
        """Ogni testo uscito dal .md con una figura: o era un'etichetta che la figura porta, o e' un punto, perche' nessun altro confronto lo
        direbbe. Dove il PDF non ha i caratteri di quel testo valgono le parole della lettura."""
        def solo_lettere(t: str) -> str:
            return "".join(c for c in t if c.isalnum())
        for sc in self.mappa["scartati"]:
            if sc.get("motivo") != "figura":
                continue
            p, k, scritto = sc["p"], (sc["i"], sc["s"]), sc.get("testo") or ""
            pg, idx = self.pagina(p), assegnati[p][0].get(k, [])
            forti, letti = len(pg.forti(idx)), sum(c.isalnum() for c in scritto)
            # una persona l'ha fatto scrivere: le sue lettere si confrontano con il paragrafo che le ha prese, o, se il PDF non ne ha, il paragrafo le porta
            if (p, *k) in getattr(self, "prese_a_mano", ()) or any(figure.parte_dentro(sc["bbox"], f["bbox"]) >= 0.9 and solo_lettere(scritto) in solo_lettere(self.md[n])
                                                                   for n, f in self.scritti_a_mano(p)):
                continue
            if self.etichetta_mostrata(p, k, scritto):
                self.stat["caratteri dentro figure (non verificabili)"] += forti or letti
                continue
            self.stat["caratteri usciti con una figura (da guardare)"] += forti or letti
            suo = 2 * forti >= letti and not pg.ruotata
            self.punto(self.TESTO_TOLTO, p, sc["bbox"], None, pg.zona(idx) if suo else scritto, "(non presente)",
                       "un testo del PDF che non e' entrato nel .md, come se fosse un'etichetta di una figura", giallo=idx if suo else None)

    def etichetta_mostrata(self, p: int, k: tuple[int, int | None], testo: str) -> bool:
        """Se il testo di quella zona era un'etichetta: dice poche parole, non e' un titolo ne' una formula, e in un'immagine salvata si legge per
        intero; o sta scritto dentro un'immagine del PDF; o e' la lettera di un pannello, che sta nel nome dell'immagine. Una formula che era una
        figura ha il suo punto."""
        if any(e.get("saltata") and any((x["p"], x["i"], x["s"]) == (p, *k) for x in e["fonti"]) for e in self.elementi if e["tipo"] == "figura"):
            return True
        nomi = " ".join(m[1] for n, e in enumerate(self.elementi) if e["tipo"] == "figura" and any(x["p"] == p for x in e["fonti"]) for m in [re.search(r"\(([A-Za-z, ]+)\)\]\(", self.md[n])] if m)
        if figure.e_un_pannello(testo) and all(c.lower() in nomi.lower() for c in re.findall("[A-Za-z]", testo)):
            return True
        t = figure.Foglio(self.doc[p], lambda: self.pagina(p)).testi(self.pagine_b[p])
        if k not in t.fg:
            return False
        parole, tipo, dove = max(t.parole[k], figure.parole_di(testo)), t.fg[k]["tipo"], t.dove(k)
        if k not in t.disegnate and (parole > figure.POCHE_PAROLE or parole and tipo.endswith("_title") or tipo == "equation" or k in t.titoli):
            return False
        riquadri = [[r[0] - M, r[1] - M, r[2] + M, r[3] + M] for r, M in self.immagini_mostrate(p)]
        return any(all(r[0] <= x <= r[2] and r[1] <= y <= r[3] for x, y in dove) if dove else figure.parte_dentro(t.fg[k]["bbox"], r) >= (0.5 if figure.e_un_pannello(testo) else 0.9)
                   for r in riquadri)

    @staticmethod
    def immagini_giuste(p: int, x: dict) -> dict[str, list[float]]:
        """I file delle immagini giuste, se i pannelli di pannelli_altrui sono dell'altra figura, ognuno con il suo riquadro: quella dell'altra, con loro, e quella che adesso li mostra, senza.
        Se sono tutti dell'altra la seconda non c'e'."""
        return {"figures/p{:03d}-{}-{:02d}-{:02d}-{:02d}-{:02d}.png".format(p, y, *(round(100 * v) for v in x[y])): x[y] for y in ("con", "senza") if y == "con" or x["senza"] != x["con"]}

    def figure_da_guardare(self):
        """I punti sulle figure: un disegno che la pagina porta e nessuna immagine del .md mostra; una figura che la lettura aveva
        saltato, e che nel .md c'e' senza che nessuno l'abbia vista; una figura che resta a pezzi, o fuori posto; una didascalia che non ha la sua figura; una
        scritta di una figura che l'immagine salvata non mostra, o taglia; un pannello che puo' essere di un'altra figura; un'immagine senza nome accanto a una
        didascalia. L'immagine di un disegno che manca, quella che porterebbe la scritta, e le due con il pannello al suo posto si salvano con le altre: se la
        persona dice che ci va, basta un collegamento."""
        testo, a_pezzi = "\n\n".join(self.md), collections.defaultdict(list)
        for k, e in enumerate(self.elementi):
            if e.get("saltata") and e["tipo"] == "figura":
                self.punto(self.FIGURA_SALTATA, e["fonti"][0]["p"], e["riquadro"], k, "(un disegno)", self.md[k],
                           "un disegno che la lettura del PDF aveva saltato, o preso per una formula: il programma l'ha messo nel .md come figura", c="")
            elif e.get("a_pezzi") and e["tipo"] == "figura":
                a_pezzi[e["fonti"][0]["p"], tuple(e["a_pezzi"])].append(k)
        for (p, _), quali in a_pezzi.items():
            self.punto(self.FIGURA_A_PEZZI, p, figure.unione(self.elementi[k]["riquadro"] for k in quali), quali[0], f"(una figura in {len(quali)} pezzi)",
                       self.md[quali[0]], "una figura che nel .md resta divisa, un'immagine per pezzo, perché un'immagine sola prenderebbe "
                       "anche il testo della pagina", c="")
        try:
            noti = json.loads((self.raw / f"verifica-ritagli{self.suffisso}" / DISEGNI_FUORI).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            noti = {}
        self.fuori_noti, self.non_guardate, programma = {}, [], hashlib.sha1(Path(figure.__file__).read_bytes()).hexdigest()
        for p in self.mappa["pagine"]:
            # vale cio' che si sa gia', se la lettura, le immagini mostrate e il programma sono gli stessi
            immagini, voce = self.immagini_mostrate(p), noti.get(str(p + 1)) or {}
            mostrati, disegni = ([r for r, _ in x] for x in (immagini, self.immagini_mostrate(p, True)))
            # le zone che il .md porta; di una mappa che non dice i riquadri non si sa che cosa le immagini tagliano
            portate = sorted({(x["i"], -1 if x["s"] is None else x["s"]) for e in self.elementi if e["tipo"] != "figura" for x in e["fonti"] if x["p"] == p and x["i"] is not None})
            salvate = [{"nome": m[1], "riquadro": e["riquadro"], "pezzi": [f["bbox"] for f in e["fonti"] if f["p"] == p], "blocchi": [f["i"] for f in e["fonti"] if f["p"] == p]} for k, e in enumerate(self.elementi)
                       if e["tipo"] == "figura" and e.get("riquadro") and not e.get("tabella") and any(f["p"] == p for f in e["fonti"]) for m in [re.match(r"!\[([^\]]*)\]\(", self.md[k])] if m]
            chiave = hashlib.sha1(json.dumps([programma, immagini, disegni, portate, [x["nome"] for x in salvate], self.pagine_b[p].get("blocks")]).encode("utf-8")).hexdigest()
            try:
                if voce.get("chiave") != chiave:
                    foglio = figure.Foglio(self.doc[p], lambda p=p: self.pagina(p))
                    voce = {"chiave": chiave, "fuori": figure.disegno_fuori(foglio, self.pagine_b[p], disegni), "nel_testo": figure.disegno_nel_testo(foglio, self.pagine_b[p], disegni),
                            "scritte": figure.scritte_fuori(foglio, self.pagine_b[p], mostrati, {(i, None if s < 0 else s) for i, s in portate}) if not any(M for _, M in immagini) else [],
                            "tagliate": figure.immagini_tagliate(foglio, mostrati) if not any(M for _, M in immagini) else [],
                            "stampate": (stampate := figure.didascalie_stampate(foglio, self.pagine_b[p], disegni)), "altrui": figure.pannelli_altrui(self.pagine_b[p], salvate, stampate),
                            "senza_nome": figure.nomi_sconosciuti(self.pagine_b[p], [x for x in salvate if x["nome"] in {y["nocap"] for y in pdf2md.LABELS.values()}])}
                self.fuori_noti[str(p + 1)] = voce
            except Exception as e:  # noqa: BLE001 - il testo si confronta lo stesso, e il rapporto lo dice
                self.non_guardate.append(f"p. {p + 1} ({type(e).__name__}: {e})")
        self.didascalie_sole()
        self.nomi_doppi()
        self.figure_fuori_posto()
        self.didascalie_con_un_testo()
        self.testi_fuori_ordine()
        self.pezzi_senza_inizio()
        for p, riquadri in figure.senza_i_ripetuti({int(p) - 1: x["fuori"] for p, x in self.fuori_noti.items()}).items():
            for r in [*riquadri, *self.fuori_noti[str(p + 1)]["nel_testo"]]:
                nome = "figures/p{:03d}-fuori-{:02d}-{:02d}-{:02d}-{:02d}.png".format(p + 1, *(round(100 * x) for x in r))
                if f"]({nome})" in testo:
                    self.stat["disegni che la lettura aveva saltato, messi nel .md"] += 1
                    continue
                self.stat["disegni che nessuna immagine del .md mostra"] += 1
                self.punto(self.DISEGNO_CHE_MANCA, p, r, None, nome, "(non presente)", "un disegno della pagina che nessuna immagine del .md mostra", c="")

        def immagine(p: str, x: dict) -> tuple[int | None, str]:
            """L'elemento del .md che e' quell'immagine di quella pagina, e il suo testo."""
            k = next((k for k, e in enumerate(self.elementi) if e["tipo"] == "figura" and list(e.get("riquadro") or ()) == list(x["immagine"]) and any(f["p"] == int(p) - 1 for f in e["fonti"])), None)
            return k, self.md[k] if k is not None else "(non presente)"

        for p, voce in self.fuori_noti.items():
            for x in voce["altrui"]:
                nomi = self.immagini_giuste(int(p), x)
                if not all(f"]({nome})" in testo for nome in nomi):
                    self.punto(self.PANNELLO_ALTRUI, int(p) - 1, figure.unione(x["pezzi"]), immagine(p, x)[0], " ".join(nomi), immagine(p, x)[1], f"un pannello di questa immagine può essere di «{x['altra']}», che ha sotto la sua didascalia", c="")
                    self.punti[-1]["intere"] = nomi
            # un documento chiama le sue figure in un modo solo: accanto a «Figure 5.1», «Case 2» e' il titolo di un disegno
            for x in voce["senza_nome"] if not any(figure.figure_nominate(m) for m in re.findall(r"!\[([^\]]*)\]\(figures/", testo)) else ():
                self.punto(self.SENZA_NOME, int(p) - 1, figure.unione([x["immagine"], x["riquadro"]]), immagine(p, x)[0], x["nome"], immagine(p, x)[1], "un'immagine senza nome, con accanto un testo che comincia come una didascalia", c="")
            for x in voce["scritte"]:
                nome = "figures/p{:03d}-intera-{:02d}-{:02d}-{:02d}-{:02d}.png".format(int(p), *(round(100 * v) for v in x["intera"]))
                if f"]({nome})" in testo:
                    continue
                self.stat["scritte di una figura che la sua immagine non mostra"] += 1
                self.punto(self.SCRITTA_FUORI, int(p) - 1, x["riquadro"], immagine(p, x)[0], nome, immagine(p, x)[1],
                           f"la scritta «{x['testo'][:60]}» sta nel disegno, e l'immagine salvata non la mostra per intero", c="", giallo=x["caratteri"])
                self.punti[-1]["intera"] = x["intera"]
            for x in voce["tagliate"]:
                nome = "figures/p{:03d}-intera-{:02d}-{:02d}-{:02d}-{:02d}.png".format(int(p), *(round(100 * v) for v in x["intera"]))
                if f"]({nome})" not in testo:
                    self.stat["immagini del PDF che l'immagine salvata taglia"] += 1
                    self.punto(self.SCRITTA_FUORI, int(p) - 1, x["riquadro"], immagine(p, x)[0], nome, immagine(p, x)[1],
                               "l'immagine salvata taglia quella del PDF, e una striscia del disegno resta fuori", c="")
                    self.punti[-1]["intera"] = x["intera"]

    def didascalie_sole(self):
        """Ogni didascalia di figura che la pagina stampa, «Fig. N», sta nel .md in testa a un blocco suo, accanto a un'immagine che ne porta il numero. Se no
        la figura manca, o non ha il suo nome, o nel .md e' un'altra cosa; o la didascalia e' persa, o finita altrove, o in mezzo a un altro testo. Le
        stampate le dicono i caratteri del PDF (figure.didascalie_stampate), e i blocchi del .md che cominciano cosi'. In una pagina che ne porta molte
        e nessuna immagine, nemmeno senza un nome, sono l'elenco delle figure."""
        def accanto(k: int) -> set:
            """I numeri delle figure mostrate prima o dopo quel blocco, con in mezzo solo altre immagini, didascalie, note, etichette e segni di pagina."""
            out = set()
            for verso in (-1, 1):
                j = k + verso
                while 0 <= j < len(self.md) and (self.elementi[j]["tipo"] in ("figura", "didascalia", "nota", "pagina") or figure.e_un_etichetta(self.md[j])):
                    out |= set().union(*(figure.figure_nominate(x) for x in re.findall(r"!\[([^\]]*)\]\(", self.md[j])))
                    j += verso
            return out
        immagini, didascalie, a_posto = collections.defaultdict(set), collections.defaultdict(dict), set()
        for k, e in enumerate(self.elementi):
            n = figure.figura_annunciata(self.md[k]) if e["tipo"] in ("testo", "didascalia", "nota") else None
            if n and n in (vicine := accanto(k)):
                a_posto |= {n} | vicine & figure.figure_nominate(self.md[k])   # una didascalia sola puo' essere di due figure
            for f in e["fonti"][:1]:
                immagini[f["p"]] |= set().union(*(figure.figure_nominate(x) for x in re.findall(r"!\[([^\]]*)\]\(", self.md[k])))
                if n:
                    didascalie[f["p"]].setdefault(n, (figure.nome_di_figura(self.md[k]), f["bbox"], k, None))
        for p, voce in self.fuori_noti.items():
            for x in voce["stampate"]:
                didascalie[int(p) - 1].setdefault(figure.numero_di_figura(x["nome"]), (x["nome"], x["riquadro"], None, x["caratteri"]))
        self.senza_figura, tutte, con_immagini = set(), set().union(*immagini.values()), {f["p"] for e in self.elementi if e["tipo"] == "figura" for f in e["fonti"]}
        for p, sue in didascalie.items():
            sole = {n: x for n, x in sue.items() if n not in a_posto}
            for n, (nome, dove, k, riga) in sole.items() if len(sole) < 3 or p in con_immagini else ():
                self.senza_figura.add(nome)
                # il nome, e non la didascalia intera: corretta una parola il punto resta lo stesso, con la risposta che ha
                self.punto(self.DIDASCALIA_SOLA, p, dove, k, nome, "(nessuna immagine)" if n not in tutte else "(lontana dalla sua immagine)" if k is not None else "(non e' un paragrafo suo)",
                           "una didascalia di cui il .md non ha la figura, o l'ha senza il suo nome" if n not in tutte else "una didascalia che nel .md non sta, in un paragrafo suo, accanto alla sua figura", c="", giallo=riga)

    def nomi_doppi(self):
        """Piu' immagini con lo stesso nome di quante didascalie con quel nome la pagina stampa: una di loro e' di un'altra figura, o e' un pezzo che manca alla prima.
        Di una figura divisa, o di un pannello con la sua lettera, il nome uguale e' giusto; e cosi' di pannelli in fila, se la loro didascalia non sta in mezzo a
        loro. E un autore puo' stampare due volte lo stesso numero."""
        sue, scritte = collections.defaultdict(list), collections.Counter()
        for k, e in enumerate(self.elementi):
            m = re.match(r"!\[([^\]]*)\]\(", self.md[k]) if e["tipo"] == "figura" and e["fonti"] and not e.get("a_pezzi") and not e.get("tabella") else None
            for n in figure.figure_nominate(m[1]) if m and not re.search(r"\([A-Za-z](?:, [A-Za-z])*\)$", m[1]) else ():
                sue[n].append(k)
            if e["tipo"] in ("testo", "didascalia", "nota"):
                scritte[figure.figura_annunciata(self.md[k]) if e["tipo"] == "testo" else figure.numero_di_figura(self.md[k])] += 1
        stampate, dove = collections.Counter(), collections.defaultdict(list)
        for p, voce in self.fuori_noti.items():
            for x in voce["stampate"]:
                stampate[figure.numero_di_figura(x["nome"])] += 1
                dove[figure.numero_di_figura(x["nome"])].append((int(p) - 1, x["riquadro"]))

        def in_fila(n: str, quali: list[int]) -> bool:
            """Se sono una dopo l'altra nel .md e nella pagina, e nessuna didascalia con quel nome sta sotto una e sopra un'altra."""
            dd = [(self.elementi[k]["fonti"][0]["p"], self.elementi[k].get("riquadro") or self.elementi[k]["fonti"][0]["bbox"]) for k in quali]
            return quali == list(range(quali[0], quali[0] + len(quali))) and len({p for p, _ in dd}) == 1 and not any(
                p == dd[0][0] and any(r[3] <= z[1] + 0.02 for _, r in dd) and any(r[1] >= z[3] - 0.02 for _, r in dd) for p, z in dove[n])
        for n, quali in sue.items():
            quante = max(1, scritte[n], stampate[n])
            if len(quali) > quante and not in_fila(n, quali):
                k = quali[-1]
                e, nome = self.elementi[k], re.match(r"!\[([^\]]*)\]", self.md[k])[1]
                self.punto(self.NOME_DOPPIO, e["fonti"][0]["p"], e.get("riquadro") or e["fonti"][0]["bbox"], k, nome, self.md[k],
                           f"nel .md le immagini con il nome «{nome}» sono {len(quali)}, e le didascalie {quante}", c="")

    def figure_fuori_posto(self):
        """Un'immagine che nel .md viene prima di cio' che nella pagina, nella sua colonna, le sta sopra, o che sta in mezzo a un capoverso che sulla pagina le gira
        intorno. Le didascalie non contano: nel .md vengono dopo la loro figura, anche se la pagina le stampa sopra; e se una sta lontana dalla sua lo dice
        didascalie_sole."""
        dove = {(f["p"], f["i"], f["s"]): k for k, e in enumerate(self.elementi) if e["tipo"] in ("testo", "didascalia", "nota") for f in e["fonti"]}
        for (p, i, s), k in dove.items():
            capo = figure.gira_intorno(self.pagine_b[p], i, s) if i is not None and p in self.pagine_b else None
            if capo and dove.get((p, capo[0], None), k) != k:
                n = next((n for n, e in enumerate(self.elementi) if e["tipo"] == "figura" and any(f["p"] == p and figure.comune(f["bbox"], capo[1]) for f in e["fonti"])), None)
                z, b = figure.foglie_di(self.pagine_b[p])[i, s]["blocco"], self.pagine_b[p]["blocks"][capo[0]]
                certo = figure.si_continuano(figure.testo_di(b.get("content")), figure.testo_di(z.get("content")))
                self.punto(self.FUORI_POSTO, p, capo[1], n, re.sub(r"!\[([^\]]*)\].*", r"\1", self.md[n]) if n is not None else "", self.md[n] if n is not None else "(non presente)",
                           "una figura che nel .md " + ("divide" if certo else "puo' dividere") + " in due un capoverso, che nella pagina le gira intorno", c="")
        cose = collections.defaultdict(list)
        for k, e in enumerate(self.elementi):
            if e["fonti"] and e["tipo"] not in ("didascalia", "nota", "ritaglio") and not figure.figura_annunciata(self.md[k]):
                cose[e["fonti"][0]["p"]].append((k, e.get("riquadro") or e["fonti"][0]["bbox"]))
        for p, sue in cose.items():
            for n, (k, r) in enumerate(sue):
                if self.elementi[k]["tipo"] == "figura" and figure.fuori_posto(r, [z for j, z in sue if j != k], n):
                    self.punto(self.FUORI_POSTO, p, r, k, re.sub(r"!\[([^\]]*)\].*", r"\1", self.md[k]), self.md[k],
                               "una figura che nel .md viene prima di cio' che nella pagina, nella sua colonna, le sta sopra", c="")

    def didascalie_con_un_testo(self):
        """Una didascalia che nel .md continua con cio' che la lettura le ha attaccato sotto, e che puo' essere un testo della pagina: sporge di molto dalla sua
        colonna, o comincia in minuscolo dopo che lei e' finita con un punto."""
        for k, e in enumerate(self.elementi):
            zone = [(f, z) for f in e["fonti"] if e["tipo"] == "didascalia" and f["i"] is not None and f["p"] in self.pagine_b
                    for z in [figure.foglie_di(self.pagine_b[f["p"]]).get((f["i"], f["s"]))] if z]
            for (f, a), (g, b) in zip(zone, zone[1:]):
                prima, dopo = (figure.testo_di(z["blocco"].get("content")).strip() for z in (a, b))
                pg = self.pagina(f["p"])
                righe = figure.quante_righe(pg, [n for n in range(len(pg.ch)) if pg.ch[n].isalnum() and a["bbox"][0] <= pg.cx[n] <= a["bbox"][2] and a["bbox"][1] <= pg.cy[n] <= a["bbox"][3]])
                if f["p"] == g["p"] and b["bbox"][1] >= a["bbox"][1] and (figure.numero_di_figura(prima) or figure.TAB_RE.match(prima)) and (
                        figure.oltre_la_colonna(b["bbox"], a["bbox"], righe) or re.search(r"[.!?]\W*$", prima) and re.match(r"[a-zà-ÿ]{2,}\W", dopo)):
                    self.punto(self.TESTO_NELLA_DIDASCALIA, g["p"], b["bbox"], k, dopo[:200], self.md[k], "la didascalia nel .md continua con un testo che puo' essere della pagina, e non suo", c="")

    def pezzi_senza_inizio(self):
        """Un blocco che nel .md comincia a meta' di una frase, e che prima di se' non ha il suo inizio: sta altrove, o gli e' stato unito un testo di un altro, come il pezzo di una didascalia. Le parole ci sono
        tutte, e nessun confronto con il PDF lo vede. Una frase divisa in due paragrafi, uno dopo l'altro anche con una tabella o una figura in mezzo, non e' un errore: il suo inizio e' l'ultimo testo prima di lei,
        rimasto a meta'. Un titolo in mezzo la divide davvero. Una nota, o una didascalia, puo' cominciare in minuscolo per conto suo: si dice solo se si vede che cosa continua."""
        gia = {(p["tipo"], p["pagina"], p["pdf"]) for p in getattr(self, "punti", [])}
        for k, e in enumerate(self.elementi):
            zona = next((f for f in e["fonti"] if f.get("i") is not None), None)
            if e["tipo"] not in ("testo", "nota", "didascalia") or not zona or zona["p"] not in self.pagine_b or not figure.comincia_a_meta(re.sub(r"^[>*_\s]+", "", self.md[k])):
                continue
            prima = [j for j in range(k - 1, -1, -1) if self.elementi[j]["tipo"] not in ("pagina", "ritaglio", "figura")]
            if not prima or self.elementi[prima[0]]["tipo"] == "formula":
                continue
            suo = next((j for j in prima if self.elementi[j]["tipo"] not in ("didascalia", "nota", "tabella", "formula") and not self.di_una_didascalia(j)), None)
            if e["tipo"] == "testo":
                # sotto un'etichetta, «**Highlights:**», un testo comincia anche in minuscolo
                if suo is None or (self.md[suo].startswith("**") if self.elementi[suo]["tipo"] == "titolo" else self.a_meta(suo)):
                    continue
                forse = self.forse_continua(suo, prima)
            elif (self.elementi[prima[0]]["tipo"] in ("didascalia", "nota") or self.di_una_didascalia(prima[0])) and self.a_meta(prima[0]):
                continue   # le due meta' di una didascalia, una dopo l'altra
            elif not (forse := self.continua_una_nota(k, zona, suo)):
                continue
            detto = figure.testo_di(self.zona_letta(zona))[:200]
            if (self.FUORI_ORDINE, zona["p"] + 1, detto) not in gia:   # l'altro controllo l'ha gia' detto
                self.punto(self.FUORI_ORDINE, zona["p"], zona["bbox"], k, detto, self.md[k], self.SENZA_INIZIO + ", e il suo inizio non gli sta prima" + forse, c="")

    def di_una_didascalia(self, k: int) -> bool:
        """Se un paragrafo e' una didascalia data come testo, di una figura o di una tabella, o un suo pannello. Un paragrafo della pagina a cui ne e' stato unito uno comincia con un'altra zona, e resta un paragrafo."""
        def pannelli(p: int) -> set:
            noti = self.__dict__.setdefault("_pannelli", {})
            if p not in noti:
                noti[p] = figure.pezzi_di_didascalia(self.pagine_b[p]) if p in self.pagine_b else set()
            return noti[p]
        return self.elementi[k]["tipo"] == "testo" and bool(figure.figura_annunciata(self.md[k]) or figure.tabella_annunciata(self.md[k]) or any(f.get("i") in pannelli(f["p"]) for f in self.elementi[k]["fonti"][:1]))

    def a_meta(self, k: int) -> bool:
        return figure.rimasto_a_meta(re.sub(r"[*_]+$", "", self.md[k]))

    def continua_una_nota(self, k: int, zona: dict, suo: int | None) -> str:
        """Che cosa continua una nota, o una didascalia, che comincia in minuscolo: la didascalia rimasta a meta' che ha di fianco, alla stessa altezza; o il paragrafo di prima, rimasto a meta', se il testo dopo non lo continua lui."""
        for x in figure.foglie_di(self.pagine_b[zona["p"]]).values():
            t = figure.testo_di(x["blocco"].get("content")).strip()
            if figure.di_fianco(x["bbox"], zona["bbox"]) and figure.rimasto_a_meta(t) and (figure.figura_annunciata(t) if x["tipo"] == "text" else figure.numero_di_figura(t)):
                return self.puo_continuare(t)
        dopo = next((self.md[j] for j in range(k + 1, len(self.md)) if self.elementi[j]["tipo"] == "testo" and not self.di_una_didascalia(j)), "")
        return self.puo_continuare(self.fine_letta(suo)) if suo is not None and self.elementi[suo]["tipo"] == "testo" and self.a_meta(suo) and not figure.comincia_a_meta(dopo) else ""

    def forse_continua(self, suo: int, prima: list[int]) -> str:
        """Che cosa puo' continuare un testo senza il suo inizio, a parole: il paragrafo di prima, se e' rimasto a meta' e li divide un titolo, o l'ultimo testo rimasto a meta' a cui nel .md e' unito un pezzo di didascalia.
        Niente, se non e' certo: una persona cambierebbe una frase giusta, e «conventional» puo' ben continuare con «VC system»."""
        testi = [j for j in prima if self.elementi[j]["tipo"] == "testo" and not self.di_una_didascalia(j) and figure.parole_di(self.md[j]) > figure.POCHE_PAROLE][:12]
        if testi and self.a_meta(testi[0]):
            return self.puo_continuare(self.fine_letta(testi[0]))
        for j in testi:
            pezzi = [figure.testo_di(self.zona_letta(f)).strip() for f in self.elementi[j]["fonti"] if f.get("i") is not None and f["p"] in self.pagine_b]
            for a, b in reversed(list(zip(pezzi, pezzi[1:]))):
                if figure.rimasto_a_meta(a) and (figure.PANNELLI_IN_TESTA.match(b) or figure.figura_annunciata(b) or figure.tabella_annunciata(b)):
                    return self.puo_continuare(a) + f", a cui nel .md è unito «{b[:50].rpartition(' ')[0] + '…' if len(b) > 50 else b}»"
        return ""

    def fine_letta(self, k: int) -> str:
        """L'ultimo pezzo di un paragrafo con le parole della lettura, che le correzioni non cambiano: il punto che le cita resta lo stesso, con la risposta che ha."""
        f = next((f for f in reversed(self.elementi[k]["fonti"]) if f.get("i") is not None and f["p"] in self.pagine_b), None)
        return figure.testo_di(self.zona_letta(f)) if f else self.md[k]

    @staticmethod
    def puo_continuare(testo: str) -> str:
        t = testo.strip()
        return f". Può continuare «{'…' + t[-50:].partition(' ')[2] if len(t) > 50 else t}»"

    def zona_letta(self, f: dict):
        """Il contenuto della zona di una fonte, come la lettura l'ha dato."""
        b = self.pagine_b[f["p"]]["blocks"][f["i"]]
        return (b if f.get("s") is None else b["content"][f["s"]]).get("content")

    def testi_fuori_ordine(self):
        """Un testo che nel .md continua un paragrafo, mentre sulla pagina, subito sopra di lui nella sua colonna, un altro e' rimasto a meta': la lettura ha dato la
        cima di una colonna troppo presto, e i due pezzi di una frase stanno in due posti. E uno che la lettura dice seguito di un altro, dove con una didascalia di mezzo la conversione
        non sa di quale («incerti» nella mappa): finche' sta dove lei l'ha messo. Se una persona lo sposta la scelta e' sua."""
        dove = {(f["p"], f["i"]): k for k, e in enumerate(self.elementi) if e["tipo"] == "testo" for f in e["fonti"] if f["i"] is not None and f["s"] is None}
        for p, pagina in self.pagine_b.items():
            x = figure.colonna_in_anticipo(pagina)
            if x:
                fondo, cima, _ = x
                i = next(i for i, b in enumerate(pagina["blocks"]) if b["type"] == "text" and figure.quello_sopra(pagina, i) == cima[-1])
                k, primo, sopra = dove.get((p, i)), dove.get((p, cima[0])), dove.get((p, cima[-1]))
                if k is not None and (k != sopra or primo != dove.get((p, fondo))):
                    self.punto(self.FUORI_ORDINE, p, pagina["blocks"][i]["bbox"], k, figure.testo_di(pagina["blocks"][i].get("content"))[:200], self.md[k],
                               "un testo che nel .md continua un paragrafo, e sulla pagina ne ha subito sopra un altro rimasto a meta'", c="")
        for x in self.mappa.get("incerti", ()):
            (p, i), con, altrove = x["testo"], x["con"], x["altrove"]
            k, suo, altro = (dove.get(tuple(z)) if z else None for z in (x["testo"], con, altrove))
            # senza un paragrafo a cui era unito, il testo sta dove lei l'ha messo finche' comincia un paragrafo: in mezzo a uno l'ha messo una persona
            comincia = next(((f["p"], f["i"]) for f in self.elementi[k]["fonti"]), None) == (p, i) if k is not None else False
            if k is not None and altro is not None and k != altro and (k == suo if con else comincia):
                # l'altro si dice con le parole della lettura, che le correzioni non cambiano: il punto resta lo stesso
                b, di_altri = (self.pagine_b[q]["blocks"][j] for q, j in ((p, i), altrove))
                fine = figure.testo_di(di_altri.get("content")).strip()
                fine = fine if len(fine) <= 60 else "…" + fine[-60:].partition(" ")[2]
                self.punto(self.FUORI_ORDINE, p, b["bbox"], k, figure.testo_di(b.get("content"))[:200], self.md[k], "un testo che la lettura del PDF dà come il seguito di un altro: nel .md "
                           + ("continua un paragrafo" if con else "sta da solo") + f", e può continuare «{fine}»", c="")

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
        # un'immagine puo' mostrare due figure, «Fig.1, Fig.2»; di una didascalia senza la sua figura c'e' gia' un punto, e il suo numero nella
        # serie c'e'. «Scheme 1», «Extended Data Fig. 1» e «Figure S1» non sono della serie
        fig = [n for x in (*re.findall(r"!\[([^\]]*)\]\(", testo), *sorted(getattr(self, "senza_figura", ()))) for n in re.findall(r"(?:^|, )(?i:Fig(?:ure|ura)?|Abb|Chart)\.?\s*(\d+(?:\.\d+)*)(?!\d|[A-Z]{1,2}[.\-–]\d)", x)]
        tab = [m.group(1) for k, e in enumerate(self.elementi) if e["tipo"] == "didascalia"
               for m in [re.match(r"\*\s*Tab(?:le|ella)?\.?\s*(\d+(?:\.\d+)*)(?!\d|[A-Z]{1,2}[.\-–]\d)", self.md[k])] if m]
        eq = numeri_delle_formule(testo)
        for nome, serie in (("figure", fig), ("tabelle", tab), ("formule", eq)):
            self.serie(nome, serie)
        self.rimandi(testo, set(fig), set(tab), set(eq))

    # come il PDF scrive il numero di ogni serie: di una formula fra parentesi, in fondo a una riga; di una tabella o di una
    # figura con il suo nome, in testa alla didascalia. Un font di formule molto usato scrive le due parentesi con i codici di «ð»
    # e di «Þ», che la tabella dei simboli traduce solo quando la persona li ha confermati
    NUMERO_NEL_PDF = {"formule": r"[(ð]\s*{}\s*[)Þ]", "tabelle": r"(?i:table|tabella|tab\.)\s*{}(?![\d.]*\d)",
                      "figure": r"(?i:figure|figura|fig\.)\s*{}(?![\d.]*\d)"}
    # il testo che cita una formula: il numero fra parentesi e' preceduto dal suo nome
    CITA_UNA_FORMULA = re.compile(r"(?i:\beqs?\.?|\bequations?|\bequazion[ei]|\bformul[ae]e?)\s*$")
    # il vuoto, in larghezze di pagina, che stacca il numero di una formula dalla colonna accanto: fra due colonne ce ne sono
    # almeno due centesimi, fra due parole meno di uno
    VUOTO_FRA_COLONNE = 0.015

    def posto_del_numero(self, nome: str, numeri: list[str]) -> tuple[int | None, list[int]]:
        """La pagina e i caratteri del primo dei numeri che il PDF porta: il .md l'ha perso, e chi guarda deve sapere dove
        cercarlo. Vale il posto che ha niente accanto dal suo lato - a destra il numero di una formula, a sinistra la testa di una
        didascalia -, se e' uno solo, o il primo con la formula accanto; senza un posto cosi' si mostra dove il testo cita il numero la prima volta. Niente se il
        numero non si trova."""
        citata = None
        for numero in numeri:
            schema = re.compile(self.NUMERO_NEL_PDF[nome].format(r"\s*".join(re.escape(c) for c in numero)))
            soli, con_la_formula = [], []
            for p in self.mappa["pagine"]:
                pg = self.pagina(p)
                testo = "".join(c if len(c) == 1 else " " for c in pg.ch)
                for m in schema.finditer(testo):
                    ks = [n for n in range(*m.span()) if testo[n].strip()]
                    a, b = ks[0], ks[-1]
                    riga = [j for j, c in enumerate(pg.ch) if c.strip() and j not in ks
                            and abs(pg.cy[j] - pg.cy[a]) < pg.alt[a] / 2]
                    # nessun carattere accanto: a sinistra attaccato, come nel fascicolo «6(8)», o a destra nella colonna
                    prima = any(-0.01 < pg.x0[a] - pg.x1[j] < (0.01 if nome == "formule" else 0.04) for j in riga)
                    dopo = nome == "formule" and any(pg.x1[b] < pg.x0[j] < pg.x1[b] + self.VUOTO_FRA_COLONNE for j in riga)
                    cita = nome != "formule" or self.CITA_UNA_FORMULA.search(testo[max(0, m.start() - 16):m.start()])
                    if not prima and not dopo and not (nome == "formule" and cita):
                        soli.append((p, ks))
                        # il numero di una formula ha la formula a sinistra, sulla sua riga; quello di un elenco non ha niente
                        if nome == "formule" and any(pg.x1[j] < pg.x0[a] < pg.x1[j] + 0.6 for j in riga):
                            con_la_formula.append((p, ks))
                    elif cita and citata is None:
                        citata = (p, ks)
            if con_la_formula:
                # due formule con lo stesso numero capitano, e il .md non ne porta nessuna: vale la prima
                return con_la_formula[0]
            if len(soli) == 1:
                return soli[0]
            if soli and nome != "formule":
                # «Table 2. Results» e «Table 2 Results» sono didascalie; «Table 2 shows», in testa a una riga, e' una frase
                def didascalia(x) -> bool:
                    pg, b = self.pagina(x[0]), x[1][-1]
                    dopo = "".join(pg.ch[b + 1:b + 4]).strip()[:1]
                    return dopo in (".", ":", "|", "") or dopo.isupper()
                return next((x for x in soli if didascalia(x)), soli[0])
        return citata or (None, [])

    def segno_del_numero(self, nome: str, numeri: list[str], vicini: list[str]) -> dict:
        """Che cosa il ritaglio segna per i numeri che il .md non porta: il posto del primo che il PDF porta, con la riga rossa;
        con il suo numero, perche' ne possono mancare piu' d'uno; se il testo del PDF non ne porta nessuno, il giallo sul piu' vicino della serie, che dice in che punto del
        documento guardare, con il suo numero, perche' il messaggio dica che quello segnato non e' il numero che manca."""
        for n in numeri:
            p, dove = self.posto_del_numero(nome, [n])
            if dove:
                return {"caratteri": dove, "altrove": p, "numero": n}
        for v in vicini:
            p, dove = self.posto_del_numero(nome, [v])
            if dove:
                return {"giallo": dove, "altrove": p, "vicino": v}
        return {}

    @staticmethod
    def i_piu_vicini(numero: str, serie) -> list[str]:
        """I numeri della serie con lo stesso prefisso, dal piu' vicino al numero dato: a pari distanza prima quello di sotto."""
        *prefisso, ultimo = numero.split(".")
        suoi = {int(x.split(".")[-1]) for x in serie if x.split(".")[:-1] == prefisso}
        return [".".join([*prefisso, str(n)]) for n in sorted(suoi, key=lambda n: (abs(n - int(ultimo)), n))]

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
                           f"{nome}: numeri mancanti nella serie",
                           **self.segno_del_numero(nome, etich, self.i_piu_vicini(etich[0], visti)))
            if min(vals) != 1 and not self.suffisso:
                # mancano i numeri prima del primo: il ritaglio mostra il primo di loro che il PDF porta
                primi = [f"{pref + '.' if pref else ''}{b}" for b in range(1, min(vals))]
                self.punto("numerazione", self.mappa["pagine"][0], None, None, "", str(min(vals)),
                           f"{nome}: la serie non comincia da 1",
                           **(self.segno_del_numero(nome, primi, self.i_piu_vicini(primi[-1], visti)) if primi else {}))

    def rimandi(self, testo: str, fig: set, tab: set, eq: set):
        """Ogni figura, tabella o formula citata nel testo deve esistere nel .md (solo per documenti interi)."""
        if self.suffisso:
            return  # in un capitolo i rimandi possono puntare ad altri capitoli
        corpo = re.sub(r"!?\[[^\]]*\]\([^)]*\)", " ", testo)
        citate = {
            "figura": ({n for altra, n in re.findall(rf"((?i:{figure.ALTRA_SERIE}))?\bFig(?:ure|s|ures)?\.?\s*(\d+(?:\.\d+)*)(?!\d|[A-Z]{{1,2}}[.\-–]\d)", corpo) if not altra}, fig),
            "tabella": (set(re.findall(r"\bTables?\s*(\d+(?:\.\d+)*)(?!\d|[A-Z]{1,2}[.\-–]\d)", corpo)), tab),
            "formula": (set(re.findall(r"\bEqs?\.?\s*\(?(\d+(?:\.\d+)*)\)?", corpo)), eq),
        }
        for nome, (cit, esistenti) in citate.items():
            self.stat[f"rimandi a {nome}"] = len(cit)
            if not esistenti:
                continue
            for n in sorted(cit - esistenti, key=lambda x: [int(y) for y in x.split(".")]):
                self.punto("rimando", self.mappa["pagine"][0], None, None, "", f"{nome} {n}",
                           f"citata nel testo, ma nel .md non c'e' nessuna {nome} con questo numero",
                           **self.segno_del_numero({"figura": "figure", "tabella": "tabelle", "formula": "formule"}[nome], [n],
                                                   self.i_piu_vicini(n, esistenti)))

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
        # i caratteri di ogni punto, con il codice che il PDF da' loro: chi disegna il ritaglio li riconosce, o non li usa
        f_segni = cartella / SEGNI_DEI_PUNTI
        try:
            segni = json.loads(f_segni.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            segni = {}
        # di due segni che a occhio si confondono, che cosa dice quale sia: si compone finche' il punto porta i suoi caratteri
        simili = sosia.Sosia(self)
        for p in self.punti:
            detto = simili.frase(p)
            s = p.pop("segno", None)
            if not s:
                # un punto che oggi non ha caratteri non tiene quelli di un giro di prima
                segni.pop(p["id"], None)
            elif p.get("pagina"):
                q = s.get("altrove", p["pagina"] - 1)
                o = self.pagina(q).originale
                segni[p["id"]] = {"pagina": q + 1, **{k: True for k in ("altrove", "dubbio") if k in s},
                                  **{k: s[k] for k in ("vicino", "numero", "nel_md", "cella_md") if k in s},
                                  **({"cella": [[n, o[n]] for n in s["cella"]]} if s.get("cella") else {}), "caratteri": [[n, o[n]] for n in s["caratteri"]],
                                  "posto": [s["posto"], o[s["posto"]]] if s["posto"] is not None else None,
                                  "giallo": [[n, o[n]] for n in s["giallo"] if not o[n].isspace()], **({"simili": detto} if detto else {})}
        # la zona di ogni ritaglio gia' fatto: se la regola che sceglie la zona cambia, il ritaglio si rifa'
        f_zone = cartella / "_zone.json"
        try:
            zone = json.loads(f_zone.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            zone = {}
        for p in self.punti:
            if not p.get("bbox"):
                continue
            for nome, r in (p.get("intere") or ({p["pdf"]: p.get("intera") or p["bbox"]} if p.get("tipo") in (Verifica.DISEGNO_CHE_MANCA, Verifica.SCRITTA_FUORI) else {})).items():
                if not (self.cartella / nome).exists():
                    pdf2md.Ritagli(self.pdf, self.cartella).salva(p["pagina"] - 1, r, "fuori", *nome.split("/"), margine=0.0)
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
            if p.get("tipo") in (Verifica.DISEGNO_CHE_MANCA, Verifica.FIGURA_SALTATA, Verifica.FIGURA_A_PEZZI, Verifica.SCRITTA_FUORI, Verifica.FUORI_POSTO, Verifica.PANNELLO_ALTRUI, Verifica.SENZA_NOME, Verifica.NOME_DOPPIO, Verifica.TESTO_NELLA_DIDASCALIA, Verifica.FUORI_ORDINE):
                x0, y0, x1, y1 = 0, y0 - 0.1, 1, y1 + 0.1   # largo, perche' si capisca dove si e'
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
        (cartella / DISEGNI_FUORI).write_text(json.dumps(getattr(self, "fuori_noti", {})), encoding="utf-8")
        di_oggi = {p["id"] for p in self.punti}
        f_segni.write_text(json.dumps({k: v for k, v in segni.items() if k in di_oggi or noti is None or k in noti}),
                           encoding="utf-8")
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
        try:
            tenuti = riscrivi.punti_tenuti(self.raw, self.suffisso)
        except ValueError as e:
            sys.exit(f"VERIFICA - {e}")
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
            tenuto = tenuti.get(p["id"])
            if tenuto and not r["esito"].strip() and not riaperto_dopo(r["commento"], tenuto["commento"]):
                # la persona ha approvato il testo dopo che questa differenza le e' stata detta, o la differenza era gia'
                # decisa: il punto si chiude prima di ogni regola. La prova e' quella di adesso, davanti al commento che la riga
                # porta, come una descrizione di prima; un nome o una data gia' scritti restano
                r["commento"] = persona.commento_nuovo(r, tenuto["commento"])
                r["esito"] = tenuto["esito"]
                for campo in ("chi", "quando"):
                    r[campo] = r[campo] or tenuto[campo]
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
                elif p["tipo"] == Verifica.F_CON_UNCINO:
                    r["esito"], r["chi"] = "correggi", Verifica.CHI_REGOLA_F
                    r["commento"] = ("regola fissa: nel .md la «ƒ» si scrive «f», la lettera che il PDF disegna in "
                                     "corsivo e che il suo strato di testo porta")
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

    def togli_le_superate(self):
        """Una correzione che ha scritto una regola, e che pdf2md non trova piu' nel testo, e' superata: quel testo l'ha cambiato
        un'altra regola, e dove serve ancora la sua riapre il punto. Esce dalle correzioni e dal loro esito senza chiedere niente a
        nessuno, e la riga del registro resta come storia. Una di una persona o dei giudici resta fra le non applicate."""
        f, f_esito = [self.raw / f"{nome}{self.suffisso}.json" for nome in ("correzioni", "correzioni-esito")]
        if not (f.exists() and f_esito.exists()):
            return
        dati, es = pdf2md.leggi_correzioni(f), pdf2md.leggi_correzioni(f_esito)
        superate = {c.get("id") for c in es.get("non_applicate", [])
                    if persona.scritta_da_una_regola(c.get("chi")) and c.get("motivo") == "testo non trovato"}
        if superate:
            for g, x, voce in ((f, dati, "correzioni"), (f_esito, es, "non_applicate")):
                x[voce] = [c for c in x[voce] if c.get("id") not in superate]
                g.write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8")
            self.stat["correzioni di una regola che un'altra regola ha superato"] += len(superate)

    def correzioni(self, registro: dict[str, dict]) -> list[dict]:
        """Ricalcola _raw/correzioni[-nome].json, le correzioni confermate che pdf2md.py applica a ogni
        rigenerazione: a ogni giro ogni correzione deve reggersi sulla sua fonte di adesso, il registro o la
        tabella dei simboli, e il file non vale come memoria. Una correzione del registro vale finche' la sua riga
        ha l'esito "correggi" con lo stesso prima e lo stesso dopo, e quella di una regola finche' pdf2md la trova
        (togli_le_superate); una della tabella dei simboli, finche' tutte le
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
        # solo cio' che pdf2md ha applicato sta nel .md, e va tolto: rigenerandolo, o, quando il .md e' la fonte, dal suo
        # posto, e allora serve la correzione intera
        tolte = [i for i in uscite if i in applicate]
        da_togliere = [c for c in dati["correzioni"] if c["id"] in tolte]
        if uscite or cambiate:
            dati["correzioni"] = tenute
            if tolte:
                dati["tolte"] = sorted(set(dati.get("tolte", [])) | set(tolte))
                dati["da_togliere"] = dati.get("da_togliere", []) + da_togliere
            f.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8")
            if tolte:
                es["applicate"] = [i for i in es.get("applicate", []) if i not in tolte]
                f_esito.write_text(json.dumps(es, ensure_ascii=False, indent=1), encoding="utf-8")
        self.correzioni_tolte = tolte
        presenti = {c["id"] for c in dati["correzioni"]}
        vive = {p.get("id") for p in self.punti} | applicate
        oggi = datetime.date.today().isoformat()
        aggiunte = []
        for r in registro.values():
            if persona.scritta_da_una_regola(r.get("chi")) and r["id"] not in vive:
                continue   # storia: una superata (togli_le_superate) non rientra; una che serve ha il suo punto, o il .md la porta gia'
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

    # «correzione»: la correzione libera che sistema l'errore della voce, libera-<id>, legata da controllo.py correggi
    # --libera, a nome di chi in «legata_da» e il giorno in «legata_il»
    CAMPI_CAMPIONE = ["id", "tipo", "pagina", "riga", "nel_md", "esito", "chi", "quando", "commento", "parte", "punto",
                      "giro", "correzione", "legata_da", "legata_il"]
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
    def libere_applicate(raw: Path, suffisso: str) -> set[str]:
        """Le correzioni libere che pdf2md ha applicato al .md e che la persona non ha ritirato. Un registro o un esito
        che non si legge non ne da' nessuna: nel verso prudente, la voce legata resta un errore."""
        try:
            dati = pdf2md.leggi_correzioni(raw / f"correzioni-libere{suffisso}.json")
            f_esito = raw / f"correzioni-libere-esito{suffisso}.json"
            esito = pdf2md.leggi_correzioni(f_esito) if f_esito.exists() else {}
            applicate = {i for i in esito.get("applicate", []) if isinstance(i, str)}
            return applicate - pdf2md.libere_ritirate(dati)
        except (OSError, ValueError, AttributeError, TypeError):
            return set()

    @staticmethod
    def giusta_dopo(r: dict) -> bool:
        """Una voce in cui la persona aveva trovato un errore, e che ha detto giusta dopo che un'altra correzione ne ha cambiato la frase: un
        errore trovato, e corretto."""
        return r.get("correzione") == ALTRA_CORREZIONE and (r.get("esito") or "").strip(" .!").lower() in ESITI_OK_CAMPIONE

    @staticmethod
    def serve_un_giro_nuovo(righe: list[dict], corrette: set[str]) -> bool:
        """Se si estrae un giro nuovo del campione: quando ogni riga e' rivista, l'ultimo giro ha trovato errori, e ogni
        errore e' corretto nel .md con il testo della persona. Un errore nell'assaggio dice che altri possono stare
        nelle parti che nessuno ha visto: il giro nuovo li cerca li'. corrette sono gli identificativi delle righe la
        cui correzione pdf2md ha applicato."""
        if not righe or any(not (r.get("esito") or "").strip() for r in righe):
            return False
        ultimo = max(Verifica.giro_di(r) for r in righe)
        errori = [r for r in righe if Verifica.giusta_dopo(r) or (r.get("esito") or "").strip(" .!").lower() not in ESITI_OK_CAMPIONE
                  and r["esito"].strip().lower() not in ("corretto", "esclusa")]
        return bool(errori) and all(r["id"] in corrette for r in errori) \
            and any(Verifica.giro_di(r) == ultimo for r in errori)

    def con_un_campione(self) -> bool:
        return (self.raw / f"campione{self.suffisso}.csv").exists()

    def campione(self, registro: dict[str, dict] | None = None) -> dict:
        """Campione di controllo: elementi che la verifica ha confermato, estratti a caso,
        da far vedere a una persona. Si estrae una volta sola per documento (_raw/campione[-nome].csv,
        con i ritagli in _raw/campione-ritagli[-nome]/) e resta finche' la persona non lo ha rivisto.
        Un campione vuoto non ha niente da far rivedere e si estrae di nuovo: nel frattempo degli elementi possono
        essere confermati, quando i loro punti non ci sono piu'. Un elemento con un punto, anche chiuso, e un titolo non
        entrano nel campione. Un elemento il cui gruppo va da una pagina all'altra ha il ritaglio fatto dei due pezzi, con
        la frase in giallo (ritaglio_del_campione). La persona scrive nella colonna esito: ok,
        oppure errore (con un commento).
        Una voce che l'assistente ha guardato su incarico della persona porta il suo nome nella colonna chi, e i conteggi
        dicono quante sono.
        Un errore che la persona vi ha trovato e' corretto quando il .md porta la correzione fatta per quella voce. Se la frase cambia per
        un'altra correzione, la voce torna alla persona con la frase di adesso; finche' aspetta lei (da_richiedere) il documento non e'
        verificato, nemmeno con il testo riletto.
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
        # un errore che la persona ha sistemato con una correzione libera, legata alla voce: e' corretto nel .md quando
        # pdf2md ha applicato quella correzione e la persona non l'ha ritirata, come una correzione nata dalla voce
        libere = Verifica.libere_applicate(self.raw, self.suffisso)
        # la voce conta solo finche' e' un errore: cambiata in «ok», o chiusa altrimenti, la persona l'ha detta giusta
        sbagliate = [r for r in righe if (r.get("esito") or "").strip(" .!").lower() not in ESITI_OK_CAMPIONE
                     and (r.get("esito") or "").strip().lower() not in ("corretto", "esclusa", "")]
        corrette |= {r["id"] for r in sbagliate if (r.get("correzione") or "").strip() in libere}
        # e un errore che la persona ha corretto riscrivendo il testo con la sessione (riscrivi.py), parlando di quella voce
        try:
            corrette |= riscrivi.campione_corretto(self.raw, self.suffisso)
            cambiati = [b for x in riscrivi.valide(self.raw, self.suffisso) for c in x.get("cambi", []) for b in c["prima"]]
        except ValueError as e:
            sys.exit(f"VERIFICA - {e}")
        prima, adesso = ["\n\n".join(x).replace("\n", " ") for x in (cambiati, self.md)]

        def voci_di(k: int) -> list[tuple[str, str]]:
            """Cio' che un elemento da' al campione: una formula intera, le righe di una tabella, le frasi di un testo."""
            tipo = self.elementi[k]["tipo"]
            if tipo == "formula":
                return [("formula", self.md[k].replace("\n", " "))]
            if tipo == "tabella":
                return [("riga di tabella", r) for r in self.md[k].split("\n")[2:]]
            return [("frase", fr) for fr in Verifica.frasi_del_campione(tipo, self.md[k])] if tipo in ("testo", "didascalia", "nota", "rif") else []

        # se la frase l'ha cambiata una riscrittura approvata per altro, anche una correzione della rilettura, che l'errore non ci sia piu' puo'
        # dirlo solo la persona: la voce le torna con la frase di adesso. Lo stesso per una voce che aspettava gia' lei, e per una che lei ha detto
        # giusta su una frase che poi e' cambiata ancora. Di una frase che non c'e' piu' non resta niente da chiedere
        for r in righe:
            era, detto, aspetta = r.get("nel_md") or "", r.get("commento") or "", persona.aspetta_di_nuovo(r)
            errore = r in sbagliate and r["id"] not in corrette and era in prima
            if era in adesso or not (aspetta or errore or Verifica.giusta_dopo(r)):
                continue
            frase = difflib.get_close_matches(era, [t for k, b in enumerate(self.md) for t in (*(x for _, x in voci_di(k)), b.replace("\n", " "))], 1)
            if frase:
                r.update(nel_md=frase[0], esito="", chi="", quando="", correzione=r.get("correzione") if aspetta else ALTRA_CORREZIONE,
                         commento=detto if aspetta else f"{persona.DA_RICHIEDERE}un'altra correzione ha cambiato la frase; risposta di prima: "
                                                        f"{detto or r['esito']}")
            elif errore:
                corrette.add(r["id"])
            elif aspetta:
                r.update(esito="esclusa", commento=f"esclusa: la frase non c'e' piu'; {detto}")
        corrette |= {r["id"] for r in righe if Verifica.giusta_dopo(r)}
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
                for tipo, testo in voci_di(k):
                    cand[tipo].append((k, testo))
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

        # un testo che l'assistente rilegge per intero non ha bisogno di un altro campione a caso
        riletto = (self.raw / f"rilettura{self.suffisso}.json").exists()
        if not righe:
            righe = estrai(set(), 1)
        elif not riletto and Verifica.serve_un_giro_nuovo(righe, corrette):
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
               "Ognuno si confronta con il ritaglio dell'originale, carattere per carattere, nel controllo in chat: l'esito e il "
               f"nome di chi l'ha dato li scrivono i programmi in `_raw/campione{self.suffisso}.csv`, che si legge e non si "
               "scrive a mano.", "",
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
        assistente = [sum(1 for r in x if r.get("chi") == persona.ASSISTENTE) for x in (rivisti, g_rivisti)]
        return {"estratti": len(elementi), "rivisti": len(rivisti), "errori": len(errori), "corretti": len(corretti),
                "dall_assistente": assistente[0], "giudici_dall_assistente": assistente[1],
                "errori_id": [r["id"] for r in errori],
                "giudici_estratti": len(dei_giudici), "giudici_rivisti": len(g_rivisti),
                "giudici_errori": len(g_errori), "giudici_corretti": len(g_corretti),
                "giudici_errori_id": [r["id"] for r in g_errori],
                "corretti_dalla_persona": len(dalla_persona), "giudici_corretti_dalla_persona": len(g_dalla_persona),
                "giri": max((Verifica.giro_di(r) for r in elementi), default=0),
                **({"da_richiedere": n} if (n := sum(map(persona.aspetta_di_nuovo, righe))) else {})}

    def correzioni_applicate(self) -> list[dict]:
        """Le correzioni confermate che pdf2md ha applicato davvero al .md."""
        f, f_esito = self.raw / f"correzioni{self.suffisso}.json", self.raw / f"correzioni-esito{self.suffisso}.json"
        if not (f.exists() and f_esito.exists()):
            return []
        fatte = set(pdf2md.leggi_correzioni(f_esito).get("applicate", []))
        return [c for c in pdf2md.leggi_correzioni(f).get("correzioni", []) if c["id"] in fatte]

    def correzioni_libere_aperte(self) -> tuple[list[dict], list[dict], str]:
        """Le correzioni libere che il .md non porta: quelle del registro che pdf2md non ha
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
        # un documento nuovo lo rilegge tutto l'assistente (rilettura.py), e un campione a caso non si estrae piu'; chi ne ha gia'
        # uno, rivisto da una persona, lo tiene
        cmp = self.campione(registro) if getattr(self, "con_un_campione", lambda: True)() else dict(SENZA_CAMPIONE)
        import rilettura
        try:
            ril = rilettura.conti(self.raw, self.suffisso, self.raw.parent / (f"{self.suffisso[1:]}.md" if self.suffisso else "testo.md"))
        except ValueError as e:
            sys.exit(f"VERIFICA - {e}")
        s = {"campione": cmp, "rilettura": ril, "data": datetime.date.today().isoformat(), "md_sha256": getattr(self, "md_sha256", None),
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
        # un errore che una persona ha trovato nel campione, e che nessuno ha corretto, sta nel .md anche se il testo e' riletto; e puo'
        # portarne uno la voce che aspetta di nuovo lei
        senza_errori = not cmp["errori"] and not cmp.get("giudici_errori") and not cmp.get("da_richiedere")
        riletto = rilettura.riletto(ril)
        # gli esiti del registro che il programma non sa applicare: una correzione chiesta che non entra nel .md
        ignoti = getattr(self, "esiti_ignoti", [])
        senza_pagina = getattr(self, "correzioni_senza_pagina", [])
        # una correzione che la persona ha chiesto o ritirato, e che il testo non porta ancora com'e' lei la vuole
        a_meta = (non_applicate or da_applicare or da_togliere or ignoti or senza_pagina or libere_da_applicare or libere_non_applicate or libere_illeggibili)
        try:
            prima = json.loads((self.raw / f"stato-verifica{self.suffisso}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            prima = None
        prima = prima if isinstance(prima, dict) else {}
        if not aperti and not simboli_da_confermare and not a_meta and (riletto and senza_errori or campione_fatto and not ril["da_chiedere"] and not ril.get("aspettano_l_altro")):
            # un documento che era gia' verificato sullo stesso .md tiene la data di allora: la data dice quando il
            # documento e' arrivato a «verificato», non quando la verifica e' stata lanciata l'ultima volta
            if (s["md_sha256"] and prima.get("md_sha256") == s["md_sha256"] and str(prima.get("riga") or "").startswith("verificato il ")
                    and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(prima.get("data") or ""))):
                s["data"] = prima["data"]
            s["riga"] = (f"verificato il {s['data']}{' da ' + ', '.join(chi) if chi else ''}. "
                         f"{s['elementi']} elementi: {s['confermati']} confermati dalle letture, {s['visti']} visti "
                         f"da una persona, {s['chiusi_da_regola']} chiusi dai giudici o da una regola generale, 0 aperti. "
                         + ((f"Testo riletto sulle pagine: {ril['paragrafi']} paragrafi"
                             + persona.chi_ha_guardato(ril["letti"], ril["dall_assistente"])
                             + (f", {ril['corretti']} corretti e approvati" if ril["corretti"] else "") + ". ") if riletto else "")
                         + ("" if not cmp["estratti"] or riletto and not cmp["rivisti"] else f"Campione: {cmp['rivisti']} elementi confermati rivisti"
                         + persona.chi_ha_guardato(cmp['rivisti'], cmp.get('dall_assistente', 0)) + ", "
                         + (f"{cmp['corretti']} errori trovati e corretti con una regola generale. "
                            if cmp.get("corretti") else "")
                         + (f"{cmp['corretti_dalla_persona']} errori trovati e corretti dalla persona, in "
                            f"{cmp.get('giri', 1)} giri del campione. " if cmp.get("corretti_dalla_persona") else "")
                         + ("0 errori. " if not cmp.get("corretti") and not cmp.get("corretti_dalla_persona") else "")
                         + ((f"Chiusure dei giudici nel campione: {cmp['giudici_rivisti']} riviste"
                             + persona.chi_ha_guardato(cmp['giudici_rivisti'], cmp.get('giudici_dall_assistente', 0)) + ", "
                             + (f"{cmp['giudici_corretti']} errori trovati e corretti con una regola generale. "
                                if cmp.get("giudici_corretti") else "0 errori. ")) if cmp.get("giudici_estratti") else ""))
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
            if ril["da_chiedere"]:
                da_fare.append(f"{ril['da_chiedere']} correzioni della rilettura da approvare")
            da_uno = ril.get("aspettano_l_altro", 0)
            if da_uno or ril["letti"] and ril["letti"] + ril["da_chiedere"] < ril["paragrafi"] or not cmp["estratti"] and not ril["letti"] and ril["paragrafi"]:
                da_fare.append(f"testo da rileggere sulle pagine ({ril['letti']} paragrafi letti su {ril['paragrafi']}" + (f", e {da_uno} da un lettore solo" if da_uno else "") + ")")
            if cmp.get("da_richiedere"):
                da_fare.append(f"{cmp['da_richiedere']} voci del campione da richiedere alla persona")
            if cmp["errori"]:
                quali = ", ".join(cmp.get("errori_id", [])[:10])
                da_fare.append(f"{cmp['errori']} errori trovati nel campione (da studiare{': ' + quali if quali else ''})")
            elif riletto or ril["da_chiedere"] or ril["letti"]:
                pass   # il testo lo rilegge tutto l'assistente: di un campione a caso non c'e' bisogno
            elif cmp["estratti"] and cmp["rivisti"] < cmp["estratti"]:
                da_fare.append(f"campione da rivedere ({cmp['rivisti']} di {cmp['estratti']})")
            elif not cmp["estratti"] and not ril["paragrafi"]:
                da_fare.append("nessun paragrafo da rileggere")
            if cmp.get("giudici_errori"):
                quali = ", ".join(cmp.get("giudici_errori_id", [])[:10])
                da_fare.append(f"{cmp['giudici_errori']} errori trovati fra le chiusure dei giudici del campione "
                               f"(da studiare{': ' + quali if quali else ''})")
            elif cmp.get("giudici_rivisti", 0) < cmp.get("giudici_estratti", 0):
                da_fare.append(f"chiusure dei giudici del campione da rivedere "
                               f"({cmp.get('giudici_rivisti', 0)} di {cmp['giudici_estratti']})")
            s["riga"] = f"in corso ({s['data']}): " + ", ".join(da_fare) + f" ([rapporto]({rapporto}))"
            chiusura, trovato = Verifica.riga_di_chiusura(self, s["md_sha256"], prima), certificato.da_guardare(s)
            # un punto che la persona ha riaperto, o una sua risposta che aspetta, non e' cio' che una verifica trova da se'
            sua = a_meta or not senza_errori or any(persona.annullata((registro.get(p["id"]) or {}).get("commento")) for p in aperti)
            if chiusura and not sua and not (getattr(self, "riapri", False) and trovato):
                s["riga"], s["data"] = chiusura + (certificato.ACCANTO + trovato if trovato else ""), chiusura.split()[2].rstrip(".")
            elif chiusura or prima.get("riaperto"):
                s["riaperto"] = True   # il certificato, finche' go.py non lo riscrive, dice ancora «verificato»
            if chiusura or prima.get("gia_verificato") or str(prima.get("riga") or "").startswith("verificato "):
                s["gia_verificato"] = True   # cio' che allora valeva letto lo resta, anche se il testo e' un altro (rilettura.gia_verificato)
        (self.raw / f"stato-verifica{self.suffisso}.json").write_text(
            json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        return s

    def riga_di_chiusura(self, impronta: str | None, prima: dict) -> str:
        """La riga con cui questo stesso testo e' stato verificato, se la persona non lo ha riaperto: quella dello stato di prima o, dove una
        versione di prima ci ha scritto sopra «in corso», quella del certificato."""
        riga = str(prima.get("riga") or "") if impronta and prima.get("md_sha256") == impronta else ""
        cert = self.raw.parent / f"certificato{self.suffisso}.md"
        if not riga.startswith("verificato il ") and impronta and not prima.get("riaperto") and certificato.impronta_descritta(cert) == impronta:
            riga = certificato.riga_di_uno_verificato(cert)
        return riga.split(certificato.ACCANTO)[0] if riga.startswith("verificato il ") else ""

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
        """Il paragrafo del rapporto che dice alla persona come dare le risposte: nel controllo in chat, dove i programmi le
        registrano e la sessione corregge il testo; il registro si legge, e non si scrive a mano; e i comandi che annullano
        una chiusura e un testo approvato."""
        return ("Come si lavora: i punti si chiudono nel controllo in chat, che `go.py` prepara e la sessione di Claude Code "
                "porta un messaggio alla volta, ognuno con il suo ritaglio. La persona dice «sì» o che cosa non va; la sessione "
                "corregge una copia del testo, `riscrivi.py` mostra il prima e il dopo, e al «sì» il testo nuovo entra. Il "
                f"registro `_raw/registro{self.suffisso}.csv` lo scrivono i programmi: porta per ogni punto `ok` se il .md è "
                "giusto, `correggi` se la correzione si applica, `originale` se l'errore è già nel PDF, e chi l'ha deciso. Si "
                "legge, e non si scrive a mano, né con un foglio di calcolo, che aprendo il file riscrive da sé i numeri e le "
                "date. Una chiusura sbagliata, dei giudici o di una persona, si annulla con `revisione.py annulla`; un testo "
                "approvato, con `riscrivi.py annulla`.")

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
        if getattr(self, "non_guardate", None):
            elenco = ", ".join(self.non_guardate[:20])
            righe += [f"**Pagine di cui non si è potuto guardare il disegno**: se una figura manca, la verifica non lo dice: {elenco}.", ""]
            print(f"AVVISO - pagine di cui non si e' potuto guardare il disegno: {elenco}", flush=True)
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

    @staticmethod
    def chiave_dell_unione(p: dict) -> tuple:
        """Che cosa due punti con una proposta devono avere uguale per essere lo stesso problema: il blocco e la
        correzione. Per le due regole fisse, la «ƒ» e lo spazio prima di una virgola o di un punto, anche il posto: due
        posti con lo stesso tratto sono due posti, e un punto solo correggerebbe il primo, lasciando l'altro al giro
        dopo."""
        prop = p["proposta"]
        chiave = (p["blocco_md"], prop["prima"], prop["dopo"])
        if p["tipo"] in (Verifica.F_CON_UNCINO, Verifica.SPAZIO_PRIMA_DEL_SEGNO):
            chiave += (tuple(p.get("posto_md") or ()),)
        return chiave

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
                gruppi.setdefault(Verifica.chiave_dell_unione(p), []).append(p)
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
            chiave = Verifica.chiave_dell_unione(p) if prop and id(p) not in da_soli else None
            if chiave and chiave in uniti:
                uniti[chiave]["nota"] += "; " + p["nota"]
                # il punto unito porta i caratteri di tutti e due, nella stessa pagina
                s, altro = uniti[chiave].get("segno"), p.get("segno")
                if altro and p["pagina"] == uniti[chiave]["pagina"]:
                    s = s or {"caratteri": [], "posto": altro["posto"], "giallo": []}
                    uniti[chiave]["segno"] = dict(s, caratteri=sorted(set(s["caratteri"]) | set(altro["caratteri"])))
                continue
            if chiave:
                uniti[chiave] = p
            punti.append(p)
        self.punti = punti
        for p in self.punti:
            p["id"] = self.id_punto(p)

    def scrivi(self):
        if not riscrivi.e_la_fonte(self.raw, self.suffisso):
            # il .md com'e' uscito dai programmi: da qui si riconosce una modifica che una persona vi fa prima che il controllo cominci
            riscrivi._scrivi_accanto(riscrivi.testo_noto(self.raw, self.suffisso), "\n\n".join(self.md) + "\n")
        self.unisci_punti()
        self.togli_le_superate()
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
                    help="dopo la verifica porta nel .md le correzioni confermate (pdf2md.py) e verifica di nuovo")
    ap.add_argument("--riapri", action="store_true",
                    help="un documento verificato torna in corso se la verifica ci trova qualcosa da chiedere; senza, resta verificato, e lo stato lo "
                         "dice accanto. Lo passano gli altri programmi, quando la persona lo chiede o ne cambia qualcosa")
    a = ap.parse_args()
    pdf = a.pdf.resolve()
    v = Verifica(pdf, a.nome)
    v.riapri = a.riapri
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
            print("Porto nel .md le correzioni confermate:", " ".join(cmd), flush=True)
            subprocess.run(cmd, check=True)
            v = Verifica(pdf, a.nome)
            v.esegui()
            v.scrivi()

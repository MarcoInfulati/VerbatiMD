"""giudici.py - altri lettori (sub agent, "giudici") per i punti della verifica.

I giudici vedono solo il ritaglio del PDF e scrivono quello che leggono: non vedono il .md, non vedono
la correzione proposta e non sanno quale lettura e' quale (lettura "alla cieca"). Le loro letture
servono a scegliere tra letture che ci sono gia' (.md, proposta): decide la firma delle lettere e delle cifre, e
il confronto pieno - la punteggiatura, la separazione fra le parole, i segni sopra le lettere - puo' solo
togliere una chiusura, e mandare il punto alla persona. Dove nessuna delle due coincide con
cio' che i tre leggono, applica compone una correzione dalle loro letture: entra da sola se il testo
sta alla lettera nelle tre letture, altrimenti e' una proposta per una persona, come dice il paragrafo
su applica qui sotto. Nessun testo entra senza una prova che il registro dichiara.

    giudici.py prepara <cartella di lavoro> <pdf>[::nome] ... [--prove N] [--lotti K] [--giudici 3]
        mette i ritagli dei punti in <cartella>/ritagli con nomi anonimi (R0001.png ...), aggiunge prove
        con errori inseriti apposta (la verita' e' nota: misurano i giudici), le mescola ai punti veri
        e scrive per ogni giudice di ogni lotto l'elenco da leggere (lotto-L-giudice-G.md).
        Quello che serve per decidere (letture, verita' delle prove) sta in <cartella>/_segreto.

    giudici.py decidi <cartella di lavoro>
        legge le letture (letture/lotto-L-giudice-G.txt), decide punto per punto e scrive
        <cartella>/esito.md e <cartella>/_segreto/esito.json: quanto hanno sbagliato i giudici sulle prove, e il verdetto
        sui punti veri (unanime o no).

    giudici.py applica <cartella di lavoro> [--lavoro <cartella>] [--prova]
        scrive nei registri dei documenti, _raw/registro[-nome].csv, i verdetti dei tre giudici
        concordi, firmati «giudici 3/3». I verdetti si ricavano dalle tre letture, non da cio' che
        esito.json dice di loro. Un punto letto da un altro numero di giudici, o su cui i tre non
        concordano, va alla persona; non tocca un esito gia' scritto da una persona, ne' una riga che la
        persona ha annullato o commentato (esito vuoto e un commento). In due casi compone una correzione
        dalle loro letture, confermata dal testo del PDF o dalla seconda lettura: quando il .md e la proposta
        sono tutti e due diversi da cio' che i tre leggono, e quando il .md e' diverso e una proposta non
        c'e'. Se il pezzo corretto sta alla lettera, spazi compresi, in tutte e tre le letture, la correzione
        chiude il punto, e il commento del registro lo dice: e' la prova su cui entra. Altrimenti va in
        _raw/proposte-giudici[-nome].csv, accanto al registro, con il commento che dice quale prova l'ha
        confermata; il punto resta aperto, e revisione.py la mette davanti alla persona, che la approva o
        la rettifica. Con --prova dice che cosa farebbe, correzioni comprese, senza scrivere.
"""
import argparse
import collections
import csv
import datetime
import difflib
import json
import random
import re
import shutil
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verifica as V  # noqa: E402
import persona  # noqa: E402
from luoghi import LAVORO  # noqa: E402

SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾"
SUB = "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎"
PIANI = "0123456789+−=()"
FORMULA = re.compile(r"\$\$(.+?)\$\$|\\\[(.+?)\\\]|(?<!\\)\$(.+?)(?<!\\)\$|\\\((.+?)\\\)", re.S)
# il verdetto di un giudice che il confronto pieno toglie: non chiude, e il punto va alla persona
VETO = "veto"
TRASCRIVIBILI = {"testo", "segno", "formula", "formula in linea", "apice/pedice", "carattere illeggibile"}

# ---------------------------------------------------------------- firma di una lettura


def _caratteri(s: str, formula: bool, car: list[str]):
    """Lettere e cifre (forma unica), segni chiave, "/" e "%", punto e virgola tra due cifre."""
    for k, ch in enumerate(s):
        if ch in SUP or ch in SUB:
            ch = PIANI[(SUP if ch in SUP else SUB).index(ch)]
        prima, dopo = s[k - 1] if k else "", s[k + 1:k + 2]
        if ch == "�":   # carattere rotto nel .md: non combacia mai con una lettura
            car.append(ch)
            continue
        if ch in ".," and prima[-1:].isdigit() and dopo[:1].isdigit():
            car.append(ch)
            continue
        sg = V.segno(ch, formula, prima, dopo)
        if sg:
            car.append(sg)
        elif ch in "/%":
            car.append(ch)
        else:
            car.extend(x for x in V.norm(ch) if x.isalnum())


def firma(testo: str) -> tuple[str, str]:
    """Due firme di un testo (con formule $...$): i caratteri che contano, e le lettere e cifre con il
    loro livello (in linea, apice, pedice). Spazi, corsivi e modo di scrivere le formule non contano."""
    testo = V.numero_staccato(testo)
    car: list[str] = []
    liv: list[str] = []
    # ogni carattere porta il segno del suo livello, anche quelli in linea: cosi' un "2" in linea
    # non combacia mai con un "2" in apice
    marca = {"base": "\x04", "frac": "\x04", "sup": "\x01", "sub": "\x02", "altro": "\x03"}

    def normale(s: str):
        _caratteri(s, False, car)
        for ch in s:
            if ch in SUP:
                liv.append("\x01" + PIANI[SUP.index(ch)])
            elif ch in SUB:
                liv.append("\x02" + PIANI[SUB.index(ch)])
            else:
                liv.extend("\x04" + x for x in V.norm(ch) if x.isalnum())

    pos = 0
    for m in FORMULA.finditer(testo):
        normale(testo[pos:m.start()])
        latex = next(g for g in m.groups() if g is not None)
        _caratteri(V.latex_visibile(latex), True, car)
        liv.extend(marca.get(lv, "") + c for c, lv, _ in V.livelli_latex(latex, False) if c.isalnum())
        pos = m.end()
    normale(testo[pos:])
    return "".join(car), "".join(liv)


def contiene(dentro: tuple[str, str], fuori: tuple[str, str]) -> bool:
    return bool(dentro[0]) and dentro[0] in fuori[0] and dentro[1] in fuori[1]


# ---------------------------------------------------------------- il confronto pieno, con cui i giudici decidono
#
# La firma di sopra serve a ritrovare un pezzo in una lettura, dove la punteggiatura e gli spazi scritti in un altro
# modo non devono impedirlo. Per decidere se una lettura porta il .md o la proposta serve di piu': un punto, una virgola
# o uno spazio fra due parole perso, un apice che non e' piu' apice, un segno sopra una lettera che manca o che copre
# altre lettere passerebbero, e un errore entrerebbe nel .md con la firma dei giudici. Il confronto pieno conta tutti i
# caratteri che si vedono, con la punteggiatura; il livello di lettere e cifre; la separazione fra due parole fuori
# dalle formule; e i segni sopra le lettere, per famiglia - «\bar» e «\overline» sono lo stesso segno - e per ogni
# carattere che coprono. Un apice e un pedice della stessa base si scrivono in due ordini, «q_{s}^{2}» e «q^{2}_{s}», e
# l'apostrofo vale «\prime»: prima del confronto vanno in un ordine solo, perche' sulla pagina sono la stessa cosa.

# un comando, o una barra rovescia sola in fondo al testo: la lettura di un giudice puo' finire cosi', e non deve fermare
# il giro
COMANDO = re.compile(r"\\([A-Za-z]+|.|$)", re.S)
# i segni sopra (e sotto) una lettera, per famiglia: i comandi del LaTeX e i caratteri di Unicode che si combinano
FAMIGLIE_DEI_SEGNI = {
    "barra": ({"bar", "overline"}, "̄̅"),
    "punto": ({"dot"}, "̇"),
    "due punti": ({"ddot"}, "̈"),
    "tre punti": ({"dddot"}, "⃛"),
    "cappello": ({"hat", "widehat"}, "̂"),
    "tilde": ({"tilde", "widetilde"}, "̃"),
    "freccia": ({"vec", "overrightarrow"}, "⃗"),
    "freccia a sinistra": ({"overleftarrow"}, "⃖"),
    "pipa": ({"check"}, "̌"),
    "breve": ({"breve"}, "̆"),
    "acuto": ({"acute"}, "́"),
    "grave": ({"grave"}, "̀"),
    "anello": ({"mathring"}, "̊"),
    "sottolineato": ({"underline", "underbar"}, "̲"),
}
# ogni famiglia ha un carattere suo, che nel confronto segue ogni carattere coperto; altri aprono e chiudono, dentro una
# formula, il tratto che il segno copre. Sono non-caratteri di Unicode (U+FDD0-U+FDEF), che nessun testo porta: un
# carattere dell'area privata, che un PDF puo' portare, non si scambia per un segno
SEGNO_DELLA_FAMIGLIA = {f: chr(0xFDD0 + k) for k, f in enumerate(FAMIGLIE_DEI_SEGNI)}
APRE_IL_SEGNO = {f: chr(0xFDE0 + k) for k, f in enumerate(FAMIGLIE_DEI_SEGNI)}
CHIUDE_IL_SEGNO = chr(0xFDEF)
# quanti argomenti fra graffe prende un comando: due una frazione, uno un carattere, una scrittura, un segno sopra la
# lettera, una radice; nessuno gli altri, «\alpha», «\circ», il cui gruppo dopo e' testo della formula
ARGOMENTI_DEL_COMANDO = {c: 2 for c in ("frac", "dfrac", "tfrac", "cfrac", "binom", "dbinom", "tbinom", "stackrel",
                                         "overset", "underset")} | {c: 1 for c in (
    "sqrt", "mathrm", "mathbf", "mathit", "mathsf", "mathtt", "mathcal", "mathbb", "mathfrak", "mathscr", "boldsymbol",
    "bm", "pmb", "text", "textbf", "textit", "textrm", "textsf", "texttt", "textup", "textnormal", "operatorname",
    "mbox", "hbox", "boxed", "overbrace", "underbrace", "cancel", "bar", "hat", "tilde", "dot", "ddot", "dddot", "vec",
    "overline", "underline", "underbar", "widehat", "widetilde", "check", "breve", "acute", "grave", "mathring",
    "overrightarrow", "overleftarrow")}
FAMIGLIA_DEL_COMANDO = {c: f for f, (comandi, _) in FAMIGLIE_DEI_SEGNI.items() for c in comandi}
FAMIGLIA_DEL_CARATTERE = {c: f for f, (_, caratteri) in FAMIGLIE_DEI_SEGNI.items() for c in caratteri}


def argomento(s: str, i: int) -> tuple[str, int]:
    """L'argomento di un comando, di un apice o di un pedice che comincia in i: un gruppo fra graffe, un comando con il
    suo gruppo, o un carattere. Rende l'argomento senza le graffe di fuori, e la posizione dopo."""
    while i < len(s) and s[i].isspace():
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        prof, j = 0, i
        while j < len(s):
            if s[j] == "\\":
                j += 2
                continue
            if s[j] == "{":
                prof += 1
            elif s[j] == "}":
                prof -= 1
                if prof == 0:
                    return s[i + 1:j], j + 1
            j += 1
        return s[i + 1:], len(s)
    if s[i] == "\\":
        j = COMANDO.match(s, i).end()
        nome = s[i + 1:j]
        if not nome.isalpha():
            return s[i:j], j
        # il comando con i suoi argomenti, quanti ne dice ARGOMENTI_DEL_COMANDO, e quello fra quadre di una
        # radice. Preso solo in parte, «x^\frac{a}{b}» si riscriverebbe come «x^{\frac{a}}{b}»
        out, k, gruppi = s[i:j], j, ARGOMENTI_DEL_COMANDO.get(nome, 0)
        while True:
            q = k
            while q < len(s) and s[q].isspace():
                q += 1
            if q < len(s) and s[q] == "[" and nome == "sqrt" and "]" in s[q:]:
                f = s.index("]", q) + 1
                out, k = out + s[q:f], f
                continue
            if gruppi and q < len(s) and s[q] == "{":
                dentro, k = argomento(s, q)
                out, gruppi = out + "{" + dentro + "}", gruppi - 1
                continue
            return out, k
    return s[i], i + 1


def ordine_fisso(latex: str) -> str:
    """La formula con gli apici e i pedici di una stessa base in un ordine solo, prima il pedice e poi l'apice, e gli
    apici scritti con l'apostrofo resi come \\prime: «q''_{s,1}» e «q_{s,1}^{\\prime\\prime}» diventano la stessa
    scrittura. Il resto della formula non cambia."""
    out, i = [], 0
    while i < len(latex):
        c = latex[i]
        if c == "\\":
            m = COMANDO.match(latex, i)
            out.append(m.group(0))
            i = m.end()
            continue
        if c in "^_'":
            sub, sup, j = [], [], i
            while True:
                k = j
                while k < len(latex) and latex[k].isspace():
                    k += 1
                if k < len(latex) and latex[k] == "'":
                    n = 0
                    while k < len(latex) and latex[k] == "'":
                        n, k = n + 1, k + 1
                    sup.append("\\prime" * n)
                    j = k
                elif k < len(latex) and latex[k] in "^_":
                    arg, dopo = argomento(latex, k + 1)
                    (sup if latex[k] == "^" else sub).append(ordine_fisso(arg))
                    j = dopo
                else:
                    break
            if sub:
                out.append("_{" + " ".join(sub) + "}")
            if sup:
                out.append("^{" + " ".join(sup) + "}")
            i = j
            continue
        out.append(c)
        i += 1
    return "".join(out)


def segni_sopra_aperti(latex: str) -> str:
    """La formula con ogni segno sopra una lettera scritto come un carattere che apre il tratto coperto e uno che lo
    chiude, attorno al suo argomento: «\\overline{h_b}» diventa «⟨barra{h_b}⟩». latex_visibile tiene quei due caratteri
    al loro posto, e il tratto si ritrova fra le lettere che si vedono."""
    out, i = [], 0
    while i < len(latex):
        if latex[i] == "\\":
            m = COMANDO.match(latex, i)
            famiglia = FAMIGLIA_DEL_COMANDO.get(m.group(1))
            if famiglia:
                arg, i = argomento(latex, m.end())
                out.append(APRE_IL_SEGNO[famiglia] + "{" + segni_sopra_aperti(arg) + "}" + CHIUDE_IL_SEGNO)
                continue
            out.append(m.group(0))
            i = m.end()
            continue
        out.append(latex[i])
        i += 1
    return "".join(out)


def _forma(ch: str) -> str:
    """Un carattere nella forma unica del confronto: cifre e segni in apice o in pedice resi piani, la forma di
    verifica.norm, un trattino solo, un apostrofo solo, e l'apostrofo come il primo delle formule."""
    if ch in SUP or ch in SUB:
        ch = PIANI[(SUP if ch in SUP else SUB).index(ch)]
    s = "".join(V.norm(x) for x in ch)
    # le virgolette e gli apostrofi curvi valgono quelli dritti della tastiera, con cui il giudice scrive
    # e due codici dello stesso segno sono lo stesso: il punto a mezza altezza, la tilde. Il meno e il trattino sono
    # due segni: nel testo restano diversi (metti scrive come meno il trattino di una formula)
    for a, b in (("–", "-"), ("‐", "-"), ("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("∗", "*"),
                 ("'", "′"), ("⋅", "·"), ("∼", "~")):
        s = s.replace(a, b)
    return s


# caratteri che non si vedono sulla pagina: il trattino morbido e gli spazi di larghezza zero
INVISIBILI = "\u00ad\u200b\u200c\u200d\ufeff"
SEGNI_DI_FAMIGLIA = set(SEGNO_DELLA_FAMIGLIA.values())
# il Markdown che sulla pagina non si vede: il segno di un titolo in testa, un collegamento o
# un'immagine (resta il testo), un commento, la barra che protegge un segno, le coppie di asterischi di un corsivo o
# di un grassetto. Un asterisco solo, quello di una nota, si vede; e il «>» di una citazione non si toglie, perche' il
# pezzo che si confronta sta dentro un blocco, dove «>» e' il segno «maggiore»
MD_IN_TESTA = re.compile(r"^\s*#{1,6}\s+")
MD_COLLEGAMENTO = re.compile(r"!?\[([^\[\]]*)\]\([^()\s]*(?:\s+\"[^\"]*\")?\)")
MD_COMMENTO = re.compile(r"<!--.*?-->", re.S)
MD_BARRA = re.compile(r"\\(?=[^\w\s]|_)")
MD_ENFASI = re.compile(r"(?<!\\)(\*\*|\*)(?=\S)(.+?)(?<=\S)(?<!\\)\1")


def _segno(c: str) -> bool:
    return not c.isalnum() and not c.isspace()


def togli_enfasi(s: str) -> str:
    """Il testo senza le coppie di asterischi di un corsivo o di un grassetto, come le legge il CommonMark: un asterisco
    apre se non lo segue uno spazio, e se lo segue un segno solo quando lo precede uno spazio o un segno; chiude allo
    specchio. Gli asterischi di due note, «Smith*, Jones*», non sono un corsivo: si vedono, e restano."""
    def apre(i: int, n: int) -> bool:
        prima, dopo = (s[i - 1] if i else " "), (s[i + n] if i + n < len(s) else " ")
        return not dopo.isspace() and (not _segno(dopo) or prima.isspace() or _segno(prima))

    def chiude(j: int, n: int) -> bool:
        prima, dopo = (s[j - 1] if j else " "), (s[j + n] if j + n < len(s) else " ")
        return not prima.isspace() and (not _segno(prima) or dopo.isspace() or _segno(dopo))

    cambiato = True
    while cambiato:
        cambiato = False
        for m in MD_ENFASI.finditer(s):
            n = len(m.group(1))
            if apre(m.start(1), n) and chiude(m.end(2), n):
                s = s[:m.start()] + m.group(2) + s[m.end():]
                cambiato = True
                break
    return s


def segno_che_si_combina(c: str) -> bool:
    """Il carattere e' un segno che si combina con quello prima: un accento, una vocale thai scritta sopra la consonante,
    i segni delle famiglie del confronto."""
    return c in SEGNI_DI_FAMIGLIA or unicodedata.category(c).startswith("M")


def grappoli(s: str) -> list[tuple[str, list[str]]]:
    """Il testo diviso in caratteri con i loro segni: per ogni carattere, il carattere senza i segni delle famiglie che
    il confronto conosce, e le famiglie di quei segni. «ā» e «a» seguito dal segno che si combina sono lo stesso."""
    out: list[list] = []
    for ch in s:
        d = unicodedata.normalize("NFD", ch)
        if out and segno_che_si_combina(ch):
            # un segno scritto da solo dopo il suo carattere
            out[-1][0 if ch not in FAMIGLIA_DEL_CARATTERE else 1].append(ch)
        elif len(d) > 1 and all(segno_che_si_combina(x) for x in d[1:]):
            # un carattere con i suoi segni in un codice solo, «ā»; una sillaba coreana si scompone in lettere che non
            # sono segni, e resta intera
            out.append([[d[0]] + [x for x in d[1:] if x not in FAMIGLIA_DEL_CARATTERE],
                        [x for x in d[1:] if x in FAMIGLIA_DEL_CARATTERE]])
        else:
            out.append([[ch], []])
    return [(unicodedata.normalize("NFC", "".join(base)), [FAMIGLIA_DEL_CARATTERE[x] for x in segni])
            for base, segni in out]


def firma_piena(testo: str) -> tuple[str, str, list[tuple[bool, bool]]]:
    """Tre firme di un testo con formule $...$: tutti i caratteri che si vedono, punteggiatura compresa e senza spazi,
    ognuno seguito dai segni che lo coprono; le lettere e le cifre con il loro livello, e il segno di grado o di primo
    che fa da pedice; e per ogni carattere della prima se sta in una formula e se prima di lui c'era uno spazio."""
    testo = MD_IN_TESTA.sub("", V.numero_staccato(testo))
    car: list[str] = []
    liv: list[str] = []
    flusso: list[tuple[bool, bool]] = []
    marca = {"base": "\x04", "frac": "\x04", "sup": "\x01", "sub": "\x02", "altro": "\x03"}

    def metti(s: str, in_formula: bool, spazio: bool, coperto: list[str]) -> bool:
        for x in _forma(s):
            if x.isspace() or x in INVISIBILI:
                continue
            if in_formula and x == "-":
                x = "−"  # nel LaTeX il trattino e' il meno
            car.append(x)
            flusso.append((in_formula, spazio))
            spazio = False
            # i segni di un carattere, in un ordine solo: «\dot{\bar{x}}» e il carattere con i due segni combinati
            for f in sorted(set(coperto)):
                car.append(SEGNO_DELLA_FAMIGLIA[f])
                flusso.append((in_formula, False))
        return spazio

    def fuori(s: str):
        # il Markdown che non si vede esce; il quadratino e' un carattere che non si legge
        s = MD_COMMENTO.sub(" ", s)
        s = togli_enfasi(MD_COLLEGAMENTO.sub(lambda m: m.group(1), s))
        s = MD_BARRA.sub("", s).replace("□", "")
        spazio = False
        for base, famiglie in grappoli(s):
            if base.isspace():
                spazio = True
                continue
            spazio = metti(base, False, spazio, famiglie)
            for ch in base:
                if ch in SUP:
                    liv.append("\x01" + PIANI[SUP.index(ch)])
                elif ch in SUB:
                    liv.append("\x02" + PIANI[SUB.index(ch)])
                else:
                    liv.extend("\x04" + x for x in V.norm(ch) if x.isalnum())

    def dentro(latex: str):
        lx = ordine_fisso(latex)
        aperti: list[str] = []
        apre = {v: k for k, v in APRE_IL_SEGNO.items()}
        tratto: list[str] = []

        def svuota():
            # un segno che si combina segue il suo carattere: il tratto fra due aperture o chiusure si divide in
            # caratteri con i loro segni tutto insieme, non un carattere alla volta
            for base, famiglie in grappoli("".join(tratto)):
                metti(base, True, False, aperti + famiglie)
            tratto.clear()

        for c in V.latex_visibile(segni_sopra_aperti(lx)):
            if c in apre:
                svuota()
                aperti.append(apre[c])
            elif c == CHIUDE_IL_SEGNO:
                svuota()
                if aperti:
                    aperti.pop()
            else:
                tratto.append(c)
        svuota()
        liv.extend(marca.get(lv, "") + c for c, lv, _ in V.livelli_latex(lx, False) if c.isalnum() or c in "°′")

    pos = 0
    for m in FORMULA.finditer(testo):
        fuori(testo[pos:m.start()])
        dentro(next(g for g in m.groups() if g is not None))
        pos = m.end()
    fuori(testo[pos:])
    return "".join(car), "".join(liv), flusso


def contiene_piena(dentro: tuple, fuori: tuple) -> bool:
    """Il candidato sta nella lettura, nelle firme piene: i suoi caratteri e i suoi livelli vi stanno in fila, e in almeno
    uno dei posti dove i caratteri stanno le parole sono separate allo stesso modo. La separazione si guarda fra due
    lettere o cifre vicine che stanno fuori dalle formule da tutte e due le parti: uno spazio accanto a un segno o al
    bordo di una formula non conta. I segni sopra una lettera stanno dopo di lei, e non separano due lettere vicine.
    L'ultimo carattere del candidato non deve avere nella lettura un segno che nel candidato non ha: i segni stanno
    dopo il carattere che coprono, e un candidato «m» starebbe dentro una lettura «ṁ»."""
    c1, l1, f1 = dentro
    c2, l2, f2 = fuori
    if not c1 or l1 not in l2:
        return False
    # le coppie di lettere o cifre vicine nel candidato, saltando i segni che coprono la prima
    coppie, prima = [], None
    for k, x in enumerate(c1):
        if segno_che_si_combina(x):
            continue
        if prima is not None and c1[prima].isalnum() and x.isalnum():
            coppie.append((prima, k))
        prima = k
    i = c2.find(c1)
    while i >= 0:
        fine = i + len(c1)
        if (not (fine < len(c2) and segno_che_si_combina(c2[fine]))
                and all(f1[k][1] == f2[i + k][1] for j, k in coppie
                        if not (f1[j][0] or f1[k][0] or f2[i + j][0] or f2[i + k][0]))):
            return True
        i = c2.find(c1, i + 1)
    return False


# ---------------------------------------------------------------- preparazione


def finestra_md(blocco: str, win: str) -> str | None:
    """Il pezzo del blocco del .md mostrato nel punto, allargato a parole e formule intere."""
    w = re.sub(r"\s+", " ", win).strip()
    if not w or w == "(non presente)":
        return None
    m = re.search(re.escape(w).replace("\\ ", r"\s+"), blocco)
    if not m:
        return None
    i, j = m.span()
    for f in V.DOLLARO.finditer(blocco):
        if f.start() < i < f.end():
            i = f.start()
        if f.start() < j < f.end():
            j = f.end()
    while i > 0 and not blocco[i - 1].isspace():
        i -= 1
    while j < len(blocco) and not blocco[j].isspace():
        j += 1
    return blocco[i:j]


CONFUSIONI = [("l", "1"), ("1", "l"), ("O", "0"), ("0", "O"), ("rn", "m"), ("m", "rn"), ("cl", "d"),
              ("e", "c"), ("c", "e"), ("n", "u"), ("u", "n"), ("i", "l"), ("h", "b"), ("t", "f")]


def muta_parola(w: str, rnd: random.Random) -> tuple[str, str] | None:
    tipi = []
    if any(c.isdigit() for c in w):
        tipi.append("cifra cambiata")
    if any(a in w for a, _ in CONFUSIONI):
        tipi += ["lettera simile", "lettera simile"]
    if w[:1].isalpha():
        tipi.append("maiuscola/minuscola")
    if sum(c.isalpha() for c in w) >= 3:
        tipi.append("lettera cambiata")
    if not tipi:
        return None
    t = rnd.choice(tipi)
    if t == "cifra cambiata":
        ks = [k for k, c in enumerate(w) if c.isdigit()]
        k = rnd.choice(ks)
        return w[:k] + str((int(w[k]) + rnd.randint(1, 9)) % 10) + w[k + 1:], t
    if t == "lettera simile":
        a, b = rnd.choice([x for x in CONFUSIONI if x[0] in w])
        ks = [m.start() for m in re.finditer(re.escape(a), w)]
        k = rnd.choice(ks)
        return w[:k] + b + w[k + len(a):], t
    if t == "maiuscola/minuscola":
        return w[0].swapcase() + w[1:], t
    ks = [k for k, c in enumerate(w) if c.isalpha() and 0 < k]
    k = rnd.choice(ks)
    nuova = rnd.choice([c for c in "abcdefghimnorstu" if c != w[k].lower()])
    return w[:k] + nuova + w[k + 1:], t


def muta_formula(latex: str, rnd: random.Random) -> tuple[str, str] | None:
    tipi = []
    if re.search(r"[\^_]", latex):
        tipi += ["apice diventato pedice", "apice diventato pedice"]
    if re.search(r"\d", latex):
        tipi.append("cifra cambiata")
    if re.search(r"[_^]\{?[^{}]*[lo01]", latex):
        tipi.append("pedice l/1 o/0")
    if re.search(r"(?<![a-zA-Z\\])-|\\minus", latex):
        tipi.append("segno meno tolto")
    if not tipi:
        return None
    t = rnd.choice(tipi)
    if t == "apice diventato pedice":
        ks = [m.start() for m in re.finditer(r"[\^_]", latex)]
        k = rnd.choice(ks)
        return latex[:k] + ("_" if latex[k] == "^" else "^") + latex[k + 1:], t
    if t == "cifra cambiata":
        ks = [m.start() for m in re.finditer(r"\d", latex)]
        k = rnd.choice(ks)
        return latex[:k] + str((int(latex[k]) + rnd.randint(1, 9)) % 10) + latex[k + 1:], t
    if t == "pedice l/1 o/0":
        m = rnd.choice(list(re.finditer(r"[_^]\{?[^{}]*?([lo01])", latex)))
        k = m.start(1)
        return latex[:k] + {"l": "1", "1": "l", "o": "0", "0": "o"}[latex[k]] + latex[k + 1:], t
    m = rnd.choice(list(re.finditer(r"(?<![a-zA-Z\\])-|\\minus", latex)))
    return latex[:m.start()] + latex[m.end():], t


class Documento:
    def __init__(self, pdf: Path, nome: str | None):
        self.v = V.Verifica(pdf, nome)
        # un file di _raw che non si legge ferma con il messaggio della verifica, non a meta' della preparazione
        self.v.fermati_sui_conflitti()
        self.v.prepara()
        self.nome = pdf.parent.name + (f" ({nome})" if nome else "")
        # la cartella e la sezione si scrivono anche a parte: rileggerle da «cartella (sezione)» sbaglia
        # quando il nome della cartella porta una parentesi
        self.cartella, self.sezione = pdf.parent.name, nome
        self.dati = json.loads((self.v.raw / f"verifica{self.v.suffisso}.json").read_text(encoding="utf-8"))
        self.immagini: dict[int, object] = {}

    def immagine(self, p: int):
        if p not in self.immagini:
            self.immagini[p] = self.v.doc[p].render(scale=2.5).to_pil()
        return self.immagini[p]

    def ritaglia(self, p: int, bbox, dest: Path):
        """Come i ritagli della verifica: stessa scala e stessi margini."""
        img = self.immagine(p)
        w, h = img.size
        x0, y0, x1, y1 = bbox
        img.crop((max(0, int((x0 - 0.01) * w)), max(0, int((y0 - 0.008) * h)),
                  min(w, int((x1 + 0.01) * w)), min(h, int((y1 + 0.008) * h)))).save(dest)

    def punti_veri(self) -> list[dict]:
        out = []
        for pt in self.dati["punti"]:
            if not pt.get("ritaglio") or not (self.v.raw / pt["ritaglio"]).exists() or pt.get("esito"):
                continue  # senza ritaglio, oppure gia' chiuso (da una persona o dai giudici)
            base = {"vero": True, "documento": self.nome, "cartella": self.cartella, "sezione": self.sezione,
                    "punto": pt["id"], "tipo": pt["tipo"],
                    "pagina": pt["pagina"], "sorgente": str(self.v.raw / pt["ritaglio"]),
                    "pdf": pt["pdf"], "md": pt["md"], "c": pt.get("c", "")}
            if pt["tipo"] == "testo scartato":
                out.append({**base, "domanda": "natura"})
                continue
            if pt["tipo"] not in TRASCRIVIBILI:
                continue
            prop = pt.get("proposta")
            k = pt.get("blocco_md")
            if prop and prop.get("prima") and prop.get("dopo"):
                # il confronto si fa con una parola di contesto per parte, presa dal .md: cosi' una
                # proposta che toglie qualcosa ("¼ air in" -> "air in") deve combaciare anche ai bordi
                sx, dx = contesto_nel_md(self.v.md[k] if k is not None else None, prop["prima"])
                out.append({**base, "domanda": "trascrivi", "forma": "scelta",
                            "candidati": {"prima": prop["prima"], "dopo": prop["dopo"]},
                            "contesto": [sx, dx], "origine": prop.get("origine", "")})
                continue
            if k is None:
                continue
            blocco = self.v.md[k]
            if pt["tipo"] == "formula":
                win = blocco
            else:
                win = finestra_md(blocco, pt["md"])
            if win:
                out.append({**base, "domanda": "trascrivi", "forma": "md", "candidati": {"md": win}})
        return out

    def prove(self, quante: int, rnd: random.Random, cartella: Path, prossimo) -> list[dict]:
        """Prove con la verita' nota: pezzi di testo dove PDF, .md e seconda lettura concordano
        (blocchi senza punti), con un errore inserito apposta nel .md oppure nella proposta."""
        con_punti = {pt["blocco_md"] for pt in self.dati["punti"] if pt.get("blocco_md") is not None}
        # pezzi del .md toccati da un punto: li' la verita' non e' nota, non si usano per le prove
        self.toccati = collections.defaultdict(list)
        for pt in self.dati["punti"]:
            k = pt.get("blocco_md")
            if k is not None:
                w = finestra_md(self.v.md[k], pt["md"]) if pt["tipo"] != "formula" else self.v.md[k]
                if w:
                    i = self.v.md[k].find(w)
                    self.toccati[k].append((i - 40, i + len(w) + 40) if i >= 0 else (0, len(self.v.md[k])))
                else:
                    self.toccati[k].append((0, len(self.v.md[k])))
        testo = [k for k, e in enumerate(self.v.elementi)
                 if e["tipo"] == "testo" and e["fonti"] and len(self.v.md[k]) >= 150]
        puliti = [k for k in testo if k not in con_punti]
        con_formule = [k for k in testo if "$" in self.v.md[k]]
        out = []
        tentativi = 0
        voluti_formula = round(quante * 0.4)
        while len(out) < quante and tentativi < quante * 40:
            tentativi += 1
            formula = sum(1 for x in out if x["forma"] == "md") < voluti_formula and con_formule \
                and tentativi < quante * 30
            scelta = con_formule if formula else puliti
            if not scelta:
                continue
            it = self._prova(rnd.choice(scelta), rnd, cartella, prossimo, formula=bool(formula))
            if it and not any(x["giusto"] == it["giusto"] for x in out):
                out.append(it)
        return out

    def _allinea(self, k: int):
        """Caratteri forti del blocco k del .md allineati a quelli del PDF nelle sue zone."""
        testo = self.v.md[k]
        md_c, md_pos = [], []
        for genere, pezzi, _ in V.segmenti_md(testo, "testo", self.v.ignoti):
            for c, pos in pezzi:
                md_c.append(c)
                md_pos.append(pos)
        a_c, a_dove = [], []
        for f in self.v.elementi[k]["fonti"]:
            dentro, _ = self.v.assegnati[f["p"]]
            if f["s"] is not None or (f["i"], None) in dentro:
                foglie = [(f["i"], f["s"])]
            else:
                foglie = [z for z in dentro if z[0] == f["i"]]
            pg = self.v.pagina(f["p"])
            for z in foglie:
                for c, n in pg.forti(dentro.get(z, [])):
                    a_c.append(c)
                    a_dove.append((f["p"], n, z))
        sm = difflib.SequenceMatcher(None, "".join(md_c), "".join(a_c), autojunk=False)
        m2a = {}
        for i, j, size in sm.get_matching_blocks():
            for t in range(size):
                m2a[i + t] = j + t
        return md_pos, a_dove, m2a

    def _prova(self, k: int, rnd: random.Random, cartella: Path, prossimo, formula: bool) -> dict | None:
        testo = self.v.md[k]
        md_pos, a_dove, m2a = self._allinea(k)
        protetti = [m.span() for m in V.DOLLARO.finditer(testo)] + [m.span() for m in V.LINK.finditer(testo)]
        fuori = lambda s, e: all(e <= a or s >= b for a, b in protetti)  # noqa: E731
        parole = [m for m in re.finditer(r"[A-Za-z0-9][\w’'\-]*", testo) if fuori(*m.span())]
        if formula:
            spans = [m for m in V.DOLLARO.finditer(testo) if re.search(r"[A-Za-z0-9]", m.group(1))
                     and all(m.end() <= a or m.start() >= b for a, b in self.toccati.get(k, []))]
            if not spans:
                return None
            f = rnd.choice(spans)
            mut = muta_formula(f.group(1), rnd)
            if not mut:
                return None
            prima_p = [w for w in parole if w.end() <= f.start()]
            dopo_p = [w for w in parole if w.start() >= f.end()]
            if not prima_p or not dopo_p:
                return None
            i0, i1 = prima_p[-1].start(), dopo_p[0].end()
            centro = f.start()
            giusto = testo[i0:i1]
            sbagliato = testo[i0:f.start()] + "$" + mut[0] + "$" + testo[f.end():i1]
            tipo_err = mut[1]
        else:
            idx = [n for n in range(1, len(parole) - 1) if len(parole[n].group()) >= 3]
            if not idx:
                return None
            n = rnd.choice(idx)
            w = parole[n]
            mut = muta_parola(w.group(), rnd)
            if not mut or mut[0] == w.group():
                return None
            i0, i1 = parole[n - 1].start(), parole[n + 1].end()
            if not fuori(i0, i1) or "\n" in testo[i0:i1]:
                return None
            centro = w.start()
            giusto = testo[i0:i1]
            sbagliato = testo[i0:w.start()] + mut[0] + testo[w.end():i1]
            tipo_err = mut[1]
        if firma(giusto) == firma(sbagliato):
            return None  # l'errore non cambia nulla di quello che si confronta
        if formula:
            # la formula deve essere allineata al PDF: almeno una sua lettera ritrovata nella pagina
            dentro_f = [i for i, pos in enumerate(md_pos) if pos == f.start() and i in m2a]
            if not dentro_f:
                return None
        # dove sta nel PDF: il carattere forte del .md piu' vicino a "centro" che e' allineato al PDF
        vicini = sorted((abs(pos - centro), i) for i, pos in enumerate(md_pos) if i in m2a)
        if not vicini or vicini[0][0] > 10:
            return None
        p, nn, z = a_dove[m2a[vicini[0][1]]]
        pg = self.v.pagina(p)
        zb = self.v.foglie_pg[p][z]["bbox"]
        y, h = pg.cy[nn], max(pg.alt[nn], 0.008)
        bbox = [zb[0], max(zb[1], y - 2.5 * h), zb[2], min(zb[3], y + 2.5 * h)]
        rid = prossimo()
        self.ritaglia(p, bbox, cartella / "ritagli" / f"{rid}.png")
        base = {"vero": False, "documento": self.nome, "rid": rid, "pagina": p + 1, "errore": tipo_err,
                "domanda": "trascrivi", "giusto": giusto}
        if formula:
            if rnd.random() < 0.5:
                return {**base, "forma": "md", "candidati": {"md": sbagliato}, "verita": "md diverso"}
            return {**base, "forma": "md", "candidati": {"md": giusto}, "verita": "md ok"}
        if rnd.random() < 0.5:   # il .md e' sbagliato, la proposta giusta
            return {**base, "forma": "scelta", "candidati": {"prima": sbagliato, "dopo": giusto}, "verita": "dopo"}
        return {**base, "forma": "scelta", "candidati": {"prima": giusto, "dopo": sbagliato}, "verita": "prima"}


# la riga con cui un giudice dice di aver finito: la coda (go.py) non prende un file a cui manca una risposta
# finche' non la trova, perche' un giudice lento puo' stare fermo minuti e poi scrivere ancora. Si riconosce con
# persona.riga_della_fine, come nella coda
FINE = persona.FINE_LETTURE

ISTRUZIONI = """# Lettura alla cieca — lotto {lotto}, giudice {giudice}

Sei un lettore. Per ogni immagine dell'elenco qui sotto aprila con lo strumento Read (percorso completo)
e scrivi quello che c'e' stampato. **Non aprire nessun altro file**: niente .md, .json, .csv, nessuna
cartella vicina, nessuna ricerca. Conta solo quello che vedi nell'immagine.

## Domanda "trascrivi"

- Trascrivi **tutto** il testo dell'immagine, unendo le righe in un solo paragrafo (separate da uno spazio).
  Righe tagliate in alto o in basso: scrivi quello che si legge; ometti le lettere tagliate a meta'.
- Parola spezzata a fine riga con il trattino: riuniscila senza trattino se e' solo un a capo
  (pre-/sented → presented); tienilo se la parola ha davvero il trattino (hot-/wire → hot-wire).
- Formule, simboli, lettere greche, apici e pedici: in LaTeX tra `$...$` (per esempio `$\\Delta T/\\Delta X$`,
  `$\\varepsilon_{{l}}$`, `$m^{{2}}$`, `$10^{{-8}}$`). Una formula su una riga propria: tra `$$...$$`.
  Il testo normale resta testo normale.
- Copia esattamente, anche gli errori di stampa. Non correggere, non completare, non indovinare.
- Attenzione ai caratteri che si confondono: l (elle) / 1 (uno) / I; O (lettera) / 0 (zero);
  apice / pedice; meno (−) / trattino; Δ / D; ε / e; ν / v; μ / u; × / x; ± / +; = / /.
- Un carattere davvero illeggibile: scrivi [?] al suo posto e spiegalo in "dubbi".

## Domanda "natura"

Di' se il pezzo e':
- `margine`: testata o pie' di pagina, numero di pagina, nome della rivista, DOI, copyright, licenza,
  "Contents lists available at ...", indirizzo del sito della rivista e simili;
- `contenuto`: parte del testo del documento (titolo, autori, paragrafi, note, didascalie...).

## Come rispondere

Scrivi le risposte nel file di testo `{uscita}` (UTF-8), in questa forma, una dopo l'altra:

```
=== R0001
testo: ...la trascrizione, su una sola riga...
dubbi: ...oppure niente...
=== R0002
natura: margine
dubbi:
```

Riscrivi il file intero (con tutte le risposte date fino a quel punto) circa ogni 15 immagini, e alla fine.
Rispondi a tutte le immagini, nell'ordine dell'elenco. Quando hai risposto all'ultima, l'ultima volta che riscrivi
il file mettici in fondo la riga `{fine}`: dice che hai finito, e chi aspetta le tue letture non le prende prima.
Alla fine rispondi solo "fatto" e quante immagini hai letto.

## Elenco ({quante} immagini)

{elenco}
"""


def prepara(args):
    cartella = Path(args.cartella)
    if cartella.exists() and any(cartella.iterdir()):
        sys.exit(f"{cartella} non e' vuota")
    (cartella / "ritagli").mkdir(parents=True)
    (cartella / "letture").mkdir()
    (cartella / "_segreto").mkdir()
    rnd = random.Random(args.seme)
    numeri = list(range(1, 10000))
    rnd.shuffle(numeri)
    contatore = iter(numeri)

    def prossimo() -> str:
        try:
            return f"R{next(contatore):04d}"
        except StopIteration:
            # i nomi anonimi sono R0001-R9999, la forma che leggi_letture riconosce
            sys.exit("GIUDICI - piu' di 9999 immagini in un giro: si fanno piu' giri, con meno documenti o meno prove; "
                     f"la cartella {cartella} e' scritta a meta', e va svuotata")

    elementi = []
    documenti = []
    # punti gia' letti da tutti i giudici in giri precedenti, con gli stessi candidati: rileggerli darebbe lo stesso
    # verdetto. Un punto che un giudice non ha letto («manca»: un file mancante, in conflitto, non in UTF-8) torna ai
    # giudici; e lo stesso nome di punto in due documenti sono due punti
    gia_letti: dict[tuple, object] = {}
    for prec in (args.salta_giudicati or "").split(","):
        f = Path(prec.strip()) / "_segreto" / "esito.json"
        if prec.strip() and f.exists():
            for p in json.loads(f.read_text(encoding="utf-8")):
                if p.get("vero") and len(p.get("verdetti") or []) == GIUDICI and "manca" not in p["verdetti"]:
                    gia_letti[(p.get("documento"), p["punto"])] = p.get("candidati")
    saltati = 0
    for voce in args.pdf:
        pdf, _, nome = voce.partition("::")
        d = Documento(Path(pdf), nome or None)
        documenti.append(d)
        veri = d.punti_veri()
        if gia_letti:
            prima_n = len(veri)
            veri = [it for it in veri if not ((it.get("documento"), it["punto"]) in gia_letti
                                                 and gia_letti[(it.get("documento"), it["punto"])] == it.get("candidati"))]
            saltati += prima_n - len(veri)
        for it in veri:
            it["rid"] = prossimo()
            shutil.copyfile(it["sorgente"], cartella / "ritagli" / f"{it['rid']}.png")
        quante = args.prove_per_documento.get(Path(pdf).parent.name, args.prove) if args.prove_per_documento else args.prove
        prove = d.prove(quante, rnd, cartella, prossimo)
        print(f"{d.nome}: {len(veri)} punti veri per i giudici (su {len(d.dati['punti'])}), {len(prove)} prove")
        elementi += veri + prove
    # lotti: si mescola tutto e si divide; ogni giudice legge il suo lotto in un ordine diverso
    rnd.shuffle(elementi)
    if args.per_giudice:
        args.lotti = max(1, -(-len(elementi) // args.per_giudice))
    lotti = [elementi[i::args.lotti] for i in range(args.lotti)]
    for L, lotto in enumerate(lotti, 1):
        for G in range(1, args.giudici + 1):
            ordine = list(lotto)
            random.Random(f"{args.seme}-{L}-{G}").shuffle(ordine)
            uscita = cartella / "letture" / f"lotto-{L}-giudice-{G}.txt"
            elenco = "\n".join(f"{n}. {it['rid']} — {it['domanda']} — {cartella.resolve() / 'ritagli' / (it['rid'] + '.png')}"
                               for n, it in enumerate(ordine, 1))
            (cartella / f"lotto-{L}-giudice-{G}.md").write_text(ISTRUZIONI.format(
                lotto=L, giudice=G, uscita=uscita.resolve(), quante=len(ordine), elenco=elenco, fine=FINE),
                encoding="utf-8")
        for it in lotto:
            it["lotto"] = L
    (cartella / "_segreto" / "elementi.json").write_text(json.dumps(
        {"creato": datetime.datetime.now().isoformat(timespec="seconds"), "giudici": args.giudici,
         "lotti": args.lotti, "elementi": elementi}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(elementi)} immagini in {args.lotti} lotti, {args.giudici} giudici per lotto -> {cartella}"
          + (f"  ({saltati} punti saltati: gia' letti con gli stessi candidati)" if saltati else ""))


# ---------------------------------------------------------------- decisione


# il segno di una lettura che non vale: lo stesso nome anonimo con due risposte nello stesso file
DUE_RISPOSTE = "__due_risposte__"


def contesto_nel_md(blocco: str | None, prima: str) -> list[str]:
    """Una parola di contesto per parte, presa dal blocco del .md: cosi' una proposta che toglie o aggiunge qualcosa
    deve combaciare anche ai bordi. Niente contesto se il «prima» non e' unico nel blocco, e niente da una parte se li'
    c'e' un pezzo di formula tagliato a meta', che non si puo' confrontare."""
    if blocco is None or blocco.count(prima) != 1:
        return ["", ""]
    i = blocco.index(prima)
    j = i + len(prima)
    m_sx = re.search(r"(\S+\s*)$", blocco[:i])
    m_dx = re.match(r"(\s*\S+)", blocco[j:])
    sx = m_sx.group(1) if m_sx else ""
    dx = m_dx.group(1) if m_dx else ""
    return ["" if re.search(r"[$\\{}]", sx) else sx, "" if re.search(r"[$\\{}]", dx) else dx]


def leggi_letture(f: Path) -> dict[str, dict]:
    """Le risposte di un giudice, per nome anonimo. Un file con i marcatori di un conflitto non si legge (ValueError):
    fra le due parti deciderebbe l'ordine delle righe. Un nome con due risposte porta il segno DUE_RISPOSTE: quale
    delle due valga non si sa."""
    out: dict[str, dict] = {}
    if not f.exists():
        return out
    cur = None
    campo = None
    # utf-8-sig: un file scritto con il segno iniziale non perde la prima risposta
    testo = f.read_text(encoding="utf-8-sig")
    # le righe che Git scrive in un file in conflitto: «<<<<<<< HEAD», «=======», «>>>>>>> altro»; un separatore piu'
    # lungo («==========») o una testata «======= R0001» non lo sono
    if re.search(r"^(?:<{7}(?: .*)?|={7}|>{7}(?: .*)?)$", testo, re.M):
        raise ValueError("porta i marcatori di un conflitto")
    for n, riga in enumerate(testo.splitlines(), 1):
        if persona.riga_della_fine(riga):
            # la riga della fine chiude l'ultima risposta, e non e' una testata fuori forma
            cur, campo = None, None
            continue
        rid = persona.testata_delle_letture(riga)
        if rid:
            if rid in out:
                print(f"AVVISO - {f.name}, riga {n}: una seconda risposta per {rid}: le due non si leggono", flush=True)
                out[rid] = {DUE_RISPOSTE: "si"}
                cur = None
            else:
                cur = out[rid] = {}
            campo = None
            continue
        # una testata fuori forma: una riga che comincia con «===», o una riga fatta solo del nome anonimo e di
        # qualche segno («**R0002**», «R0002 -», «2. R0002»); una riga di trascrizione con un codice come «R1234yf
        # is used» non lo e'
        if riga.strip().startswith("===") or (riga.strip().startswith("=") and re.search(r"R\d{4}", riga)) \
                or re.fullmatch(r"[\W_]*(?:\d+[.)])?[\W_]*R\d{4}(?:\.[A-Za-z]{2,4})?[\W_]*", riga.strip()):
            # una testata fuori forma («== R0002»): le righe che seguono non sono della risposta di prima, che
            # altrimenti prenderebbe un testo non suo; si scartano fino alla prossima testata, e lo si dice
            print(f"AVVISO - {f.name}, riga {n}: testata fuori forma, la risposta che segue non si legge: {riga.strip()}",
                  flush=True)
            cur, campo = None, None
            continue
        if cur is None:
            continue
        # i campi si riconoscono anche con la maiuscola, uno spazio davanti, in grassetto o come voce di un elenco
        # («Dubbi:», «**Dubbi:**», «- dubbi:»): altrimenti la riga finirebbe in coda al campo di prima, e il dubbio
        # diventerebbe testo letto
        m = re.match(r"(?:[-*+][ \t]+)?(\*\*)?[ \t]*(testo|dubbi|dubbio|natura)[ \t]*(\*\*)?[ \t]*:[ \t]?(.*)$", riga.strip(), re.I)
        if m and {"dubbio": "dubbi"}.get(m.group(2).lower(), m.group(2).lower()) in cur:
            # un secondo «testo:» nella stessa risposta: una testata dimenticata o non riconosciuta («Immagine R0002»),
            # e il campo di dopo sarebbe di un'altra immagine. La risposta non si legge, e il punto va alla persona
            print(f"AVVISO - {f.name}, riga {n}: un secondo campo «{m.group(2).lower()}» nella stessa risposta: la "
                  f"risposta non si legge", flush=True)
            for nome_r, r_ in out.items():
                if r_ is cur:
                    out[nome_r] = {DUE_RISPOSTE: "si"}
            cur, campo = None, None
            continue
        if m:
            campo = {"dubbio": "dubbi"}.get(m.group(2).lower(), m.group(2).lower())
            valore = m.group(4)
            if m.group(1) and not m.group(3) and valore.startswith("**"):
                valore = valore[2:].lstrip()  # «**Dubbi:** forse»: il grassetto chiude dopo i due punti
            cur[campo] = valore
        elif campo and riga.strip():
            cur[campo] += " " + riga.strip()
    return out


def candidati_letti(it: dict, lettura: dict) -> tuple[bool, bool, str, str]:
    """Per un punto con una proposta: se la lettura porta il .md, se porta la proposta, e il contesto usato."""
    t = firma(lettura.get("testo", ""))
    sx, dx = it.get("contesto") or ["", ""]
    sx = "" if re.search(r"[$\\{}]", sx) else sx
    dx = "" if re.search(r"[$\\{}]", dx) else dx
    return (contiene(firma(sx + it["candidati"]["prima"] + dx), t),
            contiene(firma(sx + it["candidati"]["dopo"] + dx), t), sx, dx)


def verdetto(it: dict, lettura: dict | None) -> str:
    """Il verdetto di un giudice su un punto: lo decide la firma delle lettere e delle cifre, e il confronto pieno lo
    puo' solo togliere. Dove la firma dice che la lettura porta il .md, o uno dei due candidati, e il confronto pieno
    non lo vede - un segno di punteggiatura, uno spazio fra due parole, un segno sopra una lettera -, il verdetto e'
    VETO: non chiude il punto, che va alla persona. Il veto toglie chiusure e non ne aggiunge, e cosi' non chiede una
    misura nuova del tasso d'errore di cio' che chiude da solo."""
    v = verdetto_della_firma(it, lettura)
    if v not in ("md ok", "prima", "dopo") or not lettura:
        return v
    t = firma_piena(lettura.get("testo", ""))
    if v == "md ok":
        return v if contiene_piena(firma_piena(it["candidati"]["md"]), t) else VETO
    sx, dx = candidati_letti(it, lettura)[2:]
    return v if contiene_piena(firma_piena(sx + it["candidati"][v] + dx), t) else VETO


def verdetto_della_firma(it: dict, lettura: dict | None) -> str:
    if not lettura or DUE_RISPOSTE in lettura:
        return "manca"
    if it["domanda"] != "natura" and not (lettura.get("testo") or "").strip():
        return "manca"  # una trascrizione vuota (il solo dubbio, o la natura data a una domanda di trascrizione) non decide
    if it["domanda"] != "natura" and ILLEGGIBILE in lettura.get("testo", ""):
        # le istruzioni chiedono «[?]» al posto di un carattere che non si legge: la firma lo toglierebbe come un segno
        # qualunque, e la lettura varrebbe come una in cui quel carattere non c'e'. Chi lo scrive non ha letto il punto
        return "illeggibile"
    if it["domanda"] == "natura":
        n = lettura.get("natura", "").strip().lower()
        return n if n in ("margine", "contenuto") else "?"
    t = firma(lettura.get("testo", ""))
    if it["forma"] == "scelta":
        p, d, sx, dx = candidati_letti(it, lettura)
        # una proposta che toglie soltanto qualcosa, senza contesto da tutte e due le parti, non si
        # puo' distinguere da un pezzo che manca: decide la persona
        if d and not p and (not sx or not dx) and firma(it["candidati"]["dopo"])[0] in firma(it["candidati"]["prima"])[0]:
            return "nessuna"
        # e una proposta che aggiunge soltanto, senza contesto da una parte: una lettura con un'altra aggiunta («x^{2}»
        # dove la proposta dice «x_{1}») contiene il «prima» e non il «dopo», e non dice che il .md e' giusto
        if p and not d and (not sx or not dx) and firma(it["candidati"]["prima"])[0] in firma(it["candidati"]["dopo"])[0]:
            return "nessuna"
        if p and d:
            # uno dei due candidati e' l'altro con qualcosa in piu' («H» e «H₂»): il piu' corto sta dentro il piu'
            # lungo, quindi una lettura che contiene il piu' lungo contiene per forza anche l'altro. Conta il
            # piu' lungo: il pezzo in piu' il giudice l'ha visto
            # Solo con il contesto da tutte e due le parti: senza, il pezzo piu' lungo il giudice puo' averlo visto
            # altrove nel ritaglio; e con il contesto da una parte sola, dall'altra la lettura puo' portare ancora di
            # piu' («H₂O» dove i candidati sono «H» e «H₂»), e nessuno dei due e' cio' che ha letto
            fp = firma(sx + it["candidati"]["prima"] + dx)
            fd = firma(sx + it["candidati"]["dopo"] + dx)
            if sx and dx and fp != fd and contiene(fp, fd):
                return "dopo"
            if sx and dx and fp != fd and contiene(fd, fp):
                return "prima"
        return "prima" if p and not d else "dopo" if d and not p else "entrambe" if p and d else "nessuna"
    return "md ok" if contiene(firma(it["candidati"]["md"]), t) else "md diverso"


def accordo(verdetti: list[str]) -> str | None:
    """Il verdetto su cui i giudici concordano tutti, o None. Una regola sola per decidi e per applica:
    scritta due volte, una modifica a una lascerebbe indietro l'altra in silenzio."""
    if verdetti and len(set(verdetti)) == 1 and verdetti[0] not in ("manca", "?", "nessuna", "entrambe", "illeggibile",
                                                                     VETO):
        return verdetti[0]
    return None


def decidi(args):
    cartella = Path(args.cartella)
    s = json.loads((cartella / "_segreto" / "elementi.json").read_text(encoding="utf-8"))
    G = s["giudici"]
    def leggibili(f: Path) -> dict[str, dict]:
        # un file in conflitto o non in UTF-8 non ferma la misura: le sue letture mancano, e lo si dice
        try:
            return leggi_letture(f)
        except (ValueError, UnicodeDecodeError) as e:
            print(f"AVVISO - {f.name}: le letture non si leggono ({e})", flush=True)
            return {}
    letture = {(L, g): leggibili(cartella / "letture" / f"lotto-{L}-giudice-{g}.txt")
               for L in range(1, s["lotti"] + 1) for g in range(1, G + 1)}
    righe = []
    for it in s["elementi"]:
        v = [verdetto(it, letture[(it["lotto"], g)].get(it["rid"])) for g in range(1, G + 1)]
        it["verdetti"] = v
        it["letture"] = [letture[(it["lotto"], g)].get(it["rid"], {}) for g in range(1, G + 1)]
        it["unanime"] = accordo(v)
        righe.append(it)
    prove = [it for it in righe if not it["vero"]]
    veri = [it for it in righe if it["vero"]]

    # misura sulle prove
    giusti_singoli = sum(v == it["verita"] for it in prove for v in it["verdetti"])
    sbagli_singoli = sum(v != it["verita"] and v in ("prima", "dopo", "md ok", "md diverso")
                         for it in prove for v in it["verdetti"])
    unanimi = [it for it in prove if it["unanime"]]
    unanimi_sbagliati = [it for it in unanimi if it["unanime"] != it["verita"]]
    pericolosi = [it for it in unanimi_sbagliati]
    per_tipo = collections.defaultdict(lambda: [0, 0, 0])
    for it in prove:
        per_tipo[it["errore"]][0] += 1
        per_tipo[it["errore"]][1] += it["unanime"] == it["verita"]
        per_tipo[it["errore"]][2] += bool(it["unanime"]) and it["unanime"] != it["verita"]

    def limite(errori: int, n: int) -> float:
        """Limite superiore (95%, Clopper-Pearson) della frequenza di errore."""
        if n == 0:
            return 1.0
        if errori == 0:
            return 1 - 0.05 ** (1 / n)
        lo, hi = errori / n, 1.0
        from math import comb
        for _ in range(60):
            mid = (lo + hi) / 2
            cdf = sum(comb(n, k) * mid ** k * (1 - mid) ** (n - k) for k in range(errori + 1))
            lo, hi = (mid, hi) if cdf > 0.05 else (lo, mid)
        return hi

    out = [f"# Esito dei giudici — {datetime.date.today().isoformat()}", "",
           f"{G} giudici per immagine, lettura alla cieca. {len(veri)} punti veri, {len(prove)} prove con errori inseriti apposta.", "",
           "## Le prove (la verità è nota)", "",
           f"- Letture singole giuste: {giusti_singoli} su {len(prove) * G}; sbagliate: {sbagli_singoli}; "
           f"le altre non decidono (lettura che non coincide con nessuna delle due).",
           f"- Prove decise all'unanimità: {len(unanimi)} su {len(prove)}.",
           f"- **Unanimi ma sbagliate: {len(unanimi_sbagliati)}** (limite superiore al 95%: "
           f"{limite(len(unanimi_sbagliati), len(prove)) * 100:.1f}% delle prove).", "",
           "| Errore inserito | Prove | Unanimi giuste | Unanimi sbagliate |", "|---|---|---|---|"]
    for t, (n, ok, ko) in sorted(per_tipo.items()):
        out.append(f"| {t} | {n} | {ok} | {ko} |")
    if pericolosi:
        out += ["", "### Unanimi ma sbagliate", ""]
        for it in pericolosi:
            out += [f"- {it['rid']} ({it['documento']}, p. {it['pagina']}, {it['errore']}): verità `{it['verita']}`, "
                    f"giudici `{it['unanime']}` — candidati {json.dumps(it['candidati'], ensure_ascii=False)}"]
    non_unanimi = [it for it in prove if not it["unanime"]]
    if non_unanimi:
        out += ["", "### Prove senza unanimità (andrebbero alla persona)", ""]
        for it in non_unanimi:
            out.append(f"- {it['rid']} ({it['errore']}): {it['verdetti']} — verità `{it['verita']}`")

    out += ["", "## I punti veri", ""]
    conta = collections.Counter((it["documento"], it["unanime"] or "da guardare") for it in veri)
    for (doc, v), n in sorted(conta.items()):
        out.append(f"- {doc}: {v} → {n}")
    for doc in sorted({it["documento"] for it in veri}):
        out += ["", f"### {doc}", "", "| Punto | Tipo | Verdetti | Candidati | Letture |", "|---|---|---|---|---|"]
        for it in sorted((x for x in veri if x["documento"] == doc), key=lambda x: x["pagina"]):
            cand = "; ".join(f"**{k}**: `{v[:90]}`" for k, v in (it.get("candidati") or {}).items())
            let = " / ".join((x.get("testo") or x.get("natura") or "")[:70].replace("|", "\\|") for x in it["letture"])
            out.append(f"| {it['punto']} p.{it['pagina']} | {it['tipo']} | {', '.join(it['verdetti'])} | "
                       f"{cand.replace('|', chr(92) + '|')} | {let} |")
    (cartella / "esito.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    (cartella / "_segreto" / "esito.json").write_text(json.dumps(righe, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(out[:20]))


# ---------------------------------------------------------------- applicazione dei verdetti unanimi

GRECHE_LATEX: dict[str, str] = {}
for _nome, _c in V.GRECHE.items():
    if len(_c) == 1 and "Ͱ" <= _c <= "Ͽ" and not _nome.startswith("var"):
        GRECHE_LATEX.setdefault(_c, _nome)
CONFONDIBILI = [set("o0O"), set("l1I|"), set("S5"), set("Z2"), set("B8"), set("rn")]
# tre giudici, e tre su tre concordi valgono come un si' della persona: i giudici sono misurati con tre, e
# un punto letto da un altro numero di giudici va alla persona
GIUDICI = 3


CHI = f"giudici {GIUDICI}/{GIUDICI}"   # la firma dei tre giudici concordi nel registro
ILLEGGIBILE = "[?]"   # cio' che le istruzioni chiedono al giudice di scrivere al posto di un carattere che non legge
# il file delle proposte, accanto al registro: le correzioni composte dalle letture, che una persona approva
CAMPI_PROPOSTE = ["id", "prima", "dopo", "commento", "quando"]


def confondibili(a: str, b: str) -> bool:
    return any(a in g and b in g and a != b for g in CONFONDIBILI)


def solo_sosia(prima: str, dopo: str) -> bool:
    """Vero se le due scritture differiscono solo per caratteri che a vista si confondono (l/1, o/0...).
    In quel caso l'immagine non basta a dire che il .md e' giusto contro il testo del PDF."""
    def piana(s: str) -> str:   # \nu e \rho come una lettera sola, cosi' si confrontano con v e p
        s = re.sub(r"\\nu(?![A-Za-z])\s?", "ν", s)
        return re.sub(r"\\rho(?![A-Za-z])\s?", "ρ", s)

    prima, dopo = piana(prima), piana(dopo)
    if prima == dopo or len(prima) != len(dopo):
        return False
    return all(a == b or confondibili(a, b) or {a, b} in ({"ν", "v"}, {"ρ", "p"}) for a, b in zip(prima, dopo))


# i segni che cambiano un valore: un «md ok» con uno di loro solo nel testo del PDF non chiude il punto
SEGNI_DI_VALORE = "".join(sorted(V.SEGNI_CHIAVE)) + "−–-%‰°′″‴/·~"
# lo stesso segno scritto in modi diversi, anche con un comando
UN_SEGNO = str.maketrans({"−": "-", "–": "-", "‐": "-", "∼": "~", "˜": "~", "⋅": "·", "∙": "·", "•": "·", "⁄": "/", "∕": "/", "'": "′", "’": "′", "″": "′′", "‴": "′′′", '"': "′′", "”": "′′", "“": "′′", "º": "°", "˚": "°"})
COMANDI_DI_SEGNO = re.compile(r"\\(sim|cdot|prime|circ|degree)(?![A-Za-z])")


def coppie_della_nota(nota: str) -> list[tuple[str, str]]:
    """Le coppie «solo nel PDF: '…'  solo nel .md: '…'» della nota che verifica.py scrive. L'apice che chiude un
    pezzo e' quello seguito dal resto della forma, non il primo che si incontra: un pezzo puo' portare un apostrofo
    («it's»)."""
    return re.findall(r"solo nel PDF: '(.*?)'\s+solo nel \.md: '(.*?)'(?=\s*$|\s+solo nel PDF|[;,)])", nota, re.S)


def pezzi_solo_pdf(nota: str) -> list[str]:
    """I pezzi «solo nel PDF: '…'» della nota, anche senza il pezzo del .md accanto, con la stessa regola per l'apice
    che li chiude."""
    return re.findall(r"solo nel PDF: '(.*?)'(?=\s+solo nel \.md: |\s*$|\s+solo nel PDF|[;,)])", nota, re.S)


def segni_uguali(testo: str) -> str:
    """Un testo con ogni segno in un modo solo: i trattini e i meno, la tilde, il punto in mezzo, la barra, il grado, il primo, e il secondo, che vale due primi anche con le virgolette."""
    return COMANDI_DI_SEGNO.sub(lambda m: {"sim": "~", "cdot": "·", "prime": "′", "circ": "°", "degree": "°"}[m[1]], testo).translate(UN_SEGNO)


def letto_dai_giudici(pezzo: str, lettura: str) -> bool:
    """Un pezzo con lettere o cifre si cerca fra le lettere e cifre della lettura; un pezzo di soli segni (un meno)
    si cerca com'e', in qualunque modo sia scritto (segni_uguali)."""
    if re.search(r"\w", pezzo):
        return firma(pezzo)[0] in firma(lettura)[0]
    return segni_uguali(pezzo) in segni_uguali(lettura)


def volte_letto(pezzo: str, testo: str) -> int:
    """Quante volte il pezzo sta nel testo, cercato come lo cerca letto_dai_giudici."""
    if re.search(r"\w", pezzo):
        cerca, dove = firma(pezzo)[0], firma(testo)[0]
    else:
        cerca, dove = segni_uguali(pezzo), segni_uguali(testo)
    return dove.count(cerca) if cerca else 0


def spazi_come_letti(nuovo: str, letture: list[dict]) -> bool:
    """Il pezzo corretto, con i suoi spazi, sta in ogni lettura: firma e firma_stretta tolgono gli spazi, e un segno
    nuovo messo dal lato sbagliato di uno spazio («T= 300» per «T = 300») darebbe un testo che nessuno ha letto. E'
    cio' che decide se una correzione composta entra da sola: il testo che entra sta alla lettera, spazi compresi, in
    tutte e tre le letture dei giudici; altrimenti e' una proposta per la persona."""
    pezzo = re.sub(r"\s+", " ", visibile_con_spazi(nuovo)).strip()
    # una formula in linea attaccata a una parola («$\\mu$m after») si legge come la parola che fa, «μm after»: il
    # confronto vale con le formule staccate o con le formule attaccate, gli spazi restano quelli delle letture
    attaccato = re.sub(r"\s+", " ", visibile_attaccato(nuovo)).strip()
    return all(pezzo in re.sub(r"\s+", " ", visibile_con_spazi(x.get("testo", "")))
               or attaccato in re.sub(r"\s+", " ", visibile_attaccato(x.get("testo", ""))) for x in letture)


def solo_alnum(s: str) -> str:
    return "".join(c for c in s if c.isalnum())


def dalla_verifica(it: dict, pt: dict | None) -> dict:
    """Il punto con il testo del PDF e la seconda lettura di verifica.json, che confermano una correzione costruita: quelli
    di esito.json, che si puo' ritoccare, non contano."""
    pt = pt or {}
    return {**it, "pdf": pt.get("pdf", ""), "c": pt.get("c", "")}


def correzione_dai_giudici(it: dict, blocco: str) -> dict | None:
    """Per un punto senza proposta dove i giudici concordano che il .md e' diverso dal ritaglio, la correzione costruita
    dalle loro letture, con il resto del .md che non si tocca. Tre vie, in quest'ordine: la correzione generale, con il
    testo del PDF o la seconda lettura che porta in fila il pezzo corretto; lo scambio di singoli caratteri, uguale per tutti i giudici, con
    il testo del PDF che conferma ogni carattere nuovo con le lettere vicine; e, dove il testo del PDF ha i caratteri
    giusti ma non in fila - una formula, i cui caratteri lo strato di testo porta nell'ordine in cui sono disegnati -,
    la correzione generale confermata contando i caratteri. L'ultima non dice dove sta il carattere nuovo, che lo dicono
    i soli giudici: e' sempre una proposta per la persona."""
    w = it["candidati"]["md"]
    cw = firma(w)[0]
    letture = [firma(x.get("testo", "")) for x in it["letture"]]
    return (correzione_generale(it, w, cw, letture, blocco)
            or correzione_per_scambi(it, blocco, w, cw, letture)
            or correzione_generale(it, w, cw, letture, blocco, conti=True))


def correzione_per_scambi(it: dict, blocco: str, w: str, cw: str, letture: list) -> dict | None:
    """Se la differenza e' solo uno scambio di singoli caratteri, uguale per tutti i giudici, e il testo del PDF
    conferma ogni carattere nuovo con le lettere vicine, la correzione che scambia quei caratteri."""
    t1 = letture[0][0]
    ops = difflib.SequenceMatcher(None, cw, t1, autojunk=False).get_opcodes()
    uguali = [k for k, o in enumerate(ops) if o[0] == "equal"]
    if not uguali:
        return None
    if any(o[0] == "delete" for o in ops[:uguali[0]] + ops[uguali[-1] + 1:]):
        return None  # una parte del .md non e' nella lettura: forse fuori dal ritaglio
    scambi = []
    for op, i0, i1, j0, j1 in ops[uguali[0]:uguali[-1] + 1]:
        if op == "equal":
            continue
        if op != "replace" or i1 - i0 != j1 - j0:
            return None  # manca o avanza qualcosa: non e' uno scambio, la correzione la scrive la persona
        scambi += [(i0 + t, cw[i0 + t], t1[j0 + t], j0 + t) for t in range(i1 - i0)]
    if not scambi:
        return None
    # il testo del PDF deve confermare ogni carattere nuovo, con le lettere vicine
    pdf = solo_alnum("".join(V.norm(c) for c in it["pdf"].replace("□", "")))
    for _, vecchio, nuovo, j in scambi:
        if not nuovo.isalnum():
            if nuovo not in it["pdf"]:
                return None
            continue
        sx = solo_alnum(t1[max(0, j - 6):j])[-2:]
        dx = solo_alnum(t1[j + 1:j + 7])[:2]
        if sx + nuovo + dx not in pdf:
            return None
    # ogni scambio si fa su un carattere solo del .md (non dentro il nome di un comando LaTeX)
    nuovo_w = w
    atteso = list(cw)
    for i, vecchio, nuovo, _ in scambi:
        atteso[i] = nuovo
        if not ((nuovo.isascii() and (nuovo.isalnum() or nuovo in "/=+<>")) or nuovo in GRECHE_LATEX):
            return None
    atteso_s = "".join(atteso)
    for i, vecchio, nuovo, _ in scambi:
        trovato = None
        for p in [m.start() for m in re.finditer(re.escape(vecchio), nuovo_w)]:
            if re.search(r"\\[A-Za-z]*$", nuovo_w[:p]):
                continue
            # una lettera greca dentro una formula si scrive come comando LaTeX
            dentro_f = any(f.start() < p < f.end() for f in V.DOLLARO.finditer(nuovo_w))
            scritto = ("\\" + GRECHE_LATEX[nuovo] + " ") if dentro_f and nuovo in GRECHE_LATEX else nuovo
            prova = nuovo_w[:p] + scritto + nuovo_w[p + 1:]
            c = firma(prova)[0]
            if c[:i + 1] == atteso_s[:i + 1] and len(c) == len(cw):
                trovato = prova
                break
        if trovato is None:
            return None
        nuovo_w = trovato
    if firma(nuovo_w)[0] != atteso_s:
        return None
    if not all(contiene(firma(nuovo_w), t) for t in letture):
        return None  # anche i livelli (apici, pedici) devono combaciare con tutti e tre
    # la correzione piu' corta che resta unica nel blocco
    diff = [(i0, i1) for op, i0, i1, _, _ in difflib.SequenceMatcher(None, w, nuovo_w, autojunk=False).get_opcodes()
            if op != "equal"]
    s, e = diff[0][0], max(i1 for _, i1 in diff)
    while True:
        while s > 0 and not w[s - 1].isspace():
            s -= 1
        while e < len(w) and not w[e].isspace():
            e += 1
        if blocco.count(w[s:e]) == 1 or (s == 0 and e == len(w)):
            break
        s, e = max(0, s - 1), min(len(w), e + 1)
    if blocco.count(w[s:e]) != 1:
        return None
    dopo = nuovo_w[s:len(nuovo_w) - (len(w) - e)]
    # come per correzione_generale: il testo del PDF deve contenere il pezzo corretto intero, non solo ogni carattere
    # nuovo con le sue lettere vicine
    if firma_stretta(dopo) not in firma_stretta(it.get("pdf", "")):
        return None
    if not dopo.strip():
        return None
    return {"prima": w[s:e], "dopo": dopo, "prova": "il testo del PDF conferma",
            "alla_lettera": spazi_come_letti(nuovo_w, it["letture"])}


def firma_stretta(testo: str) -> str:
    """Tutti i caratteri che si vedono, in ordine, senza spazi (anche virgole, trattini, parentesi):
    serve a mettere ogni carattere nuovo nel posto giusto."""
    testo = V.numero_staccato(testo).replace("□", "")
    out, pos = [], 0
    for m in FORMULA.finditer(testo):
        out.append(testo[pos:m.start()])
        out.append(V.latex_visibile(next(g for g in m.groups() if g is not None)))
        pos = m.end()
    out.append(testo[pos:])
    s = "".join(out)
    s = "".join(PIANI[(SUP if c in SUP else SUB).index(c)] if c in SUP or c in SUB else c for c in s)
    s = "".join(V.norm(c) for c in s)
    s = s.replace("−", "-").replace("–", "-").replace("‐", "-").replace("’", "'").replace("∗", "*")
    return re.sub(r"\s+", "", s)


def visibile_attaccato(testo: str) -> str:
    """Il testo come si vede, con le formule ridotte ai loro caratteri e attaccate a cio' che le tocca: «$\\mu$m» e' «μm»."""
    testo = V.numero_staccato(testo)
    s = FORMULA.sub(lambda m: V.latex_visibile(next(g for g in m.groups() if g is not None)), testo)
    return "".join(V.norm(c) for c in s)


def visibile_con_spazi(testo: str) -> str:
    """Il testo come si vede, con gli spazi tra le parole (le formule ridotte ai loro caratteri)."""
    testo = V.numero_staccato(testo)
    out, pos = [], 0
    for m in FORMULA.finditer(testo):
        out.append(testo[pos:m.start()])
        out.append(" " + V.latex_visibile(next(g for g in m.groups() if g is not None)) + " ")
        pos = m.end()
    out.append(testo[pos:])
    s = "".join(out)
    return "".join(V.norm(c) for c in s)


def correzione_generale(it: dict, w: str, cw: str, letture: list, testo_md: str, conti: bool = False) -> dict | None:
    """La correzione costruita dalle letture, sui caratteri visibili: deve combaciare con tutte e tre le
    letture anche nella punteggiatura e negli spazi, e ogni pezzo nuovo deve stare nel testo del PDF o nella seconda
    lettura, e tutti i pezzi nuovi nella stessa delle due. Il campo "prova" dice quale l'ha confermata, perche'
    il registro lo scrive. Con conti, la conferma e' un'altra: il testo del PDF del punto ha, di ogni lettera o cifra che
    la correzione cambia, tante volte quante la correzione ne lascia (conti_tornano); la correzione non entra mai da
    sola, perche' i conti dicono quali caratteri ci sono e non dove."""
    strette = [firma_stretta(x.get("testo", "")) for x in it["letture"]]
    cs = firma_stretta(w)
    t1 = strette[0]
    ops = difflib.SequenceMatcher(None, cs, t1, autojunk=False).get_opcodes()
    uguali = [k for k, o in enumerate(ops) if o[0] == "equal"]
    # il primo e l'ultimo carattere del pezzo del .md devono ritrovarsi uguali nella lettura:
    # i bordi non si toccano mai (altrimenti si rischia di perdere testo)
    if not uguali or ops[uguali[0]][1] != 0 or ops[uguali[-1]][2] != len(cs):
        return None
    j0 = ops[uguali[0]][3]
    j1 = ops[uguali[-1]][4]
    atteso = t1[j0:j1]
    if atteso == cs or not atteso or not all(atteso in s for s in strette):
        return None
    # nessuna lettera o cifra del .md si toglie senza niente al suo posto: si possono aggiungere caratteri, scambiare
    # segni, e sostituire una lettera con quella che i tre leggono («m» con «μ»), se un'altra lettura lo conferma
    t_pdf, t_c = firma_stretta(it.get("pdf", "")), firma_stretta(it.get("c", ""))
    pezzi = []
    for op, i0, i1, a0, a1 in difflib.SequenceMatcher(None, cs, atteso, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if op == "delete" and any(c.isalnum() for c in cs[i0:i1]):
            return None
        if set(cs[i0:i1] + atteso[a0:a1]) & set(".,"):
            return None
        pezzo = atteso[max(0, a0 - 2):max(a1, a0 + 1) + 2] if op != "delete" else atteso[max(0, a0 - 2):a0 + 2]
        if not conti and pezzo not in t_pdf + "\x00" + t_c:
            return None
        pezzi.append((a0, a1))
    # la correzione intera, o il tratto continuo che va dal primo cambio all'ultimo con due caratteri per lato, nella
    # stessa delle due letture: le finestre del testo del PDF e della seconda lettura non coprono sempre tutta la
    # finestra del .md; ma pezzi che una lettura porta in posti diversi non fanno una correzione
    tratto = atteso[max(0, min(x for x, _ in pezzi) - 2):max(y for _, y in pezzi) + 2] if pezzi else atteso
    nel_pdf = atteso in t_pdf or tratto in t_pdf
    nella_c = atteso in t_c or tratto in t_c
    if conti and (nel_pdf or nella_c):
        return None  # la conferma in fila c'e': la via e' quella senza conti, che qui non ha trovato la correzione
    if not conti and not (nel_pdf or nella_c):
        return None  # un pezzo sta solo nel testo del PDF e un altro solo nella seconda lettura: nessuna delle due
                     # contiene la correzione intera, e la decide la persona
    prova = "il testo del PDF conferma" if nel_pdf else "la seconda lettura conferma"
    nuovo = w
    for _ in range(16):
        c = firma_stretta(nuovo)
        if c == atteso:
            break
        k = next((i for i, (x, y) in enumerate(zip(c, atteso)) if x != y), min(len(c), len(atteso)))
        meglio = None
        prove = []
        for p in range(len(nuovo) + 1):
            if re.search(r"\\[A-Za-z]*$", nuovo[:p]):
                continue
            if k < len(atteso):
                d = atteso[k]
                prove.append(nuovo[:p] + d + nuovo[p:])
                if p < len(nuovo) and nuovo[p] not in "$\\{}^_ " and not nuovo[p].isalnum():
                    prove.append(nuovo[:p] + d + nuovo[p + 1:])
                # una lettera, o lo spazio di una legatura persa («a er» per «after»), al posto di quella che i tre
                # leggono: le verifiche che seguono vogliono il risultato uguale alle tre letture, parola per parola
                if p < len(nuovo) and d.isalnum() and (nuovo[p].isalnum() or nuovo[p] == " "):
                    prove.append(nuovo[:p] + d + nuovo[p + 1:])
            if p < len(nuovo) and nuovo[p] not in "$\\{}^_ " and not nuovo[p].isalnum():
                prove.append(nuovo[:p] + nuovo[p + 1:])  # si toglie solo un segno, mai una lettera
        for pr in prove:
            cp = firma_stretta(pr)
            pref = next((i for i, (x, y) in enumerate(zip(cp, atteso)) if x != y), min(len(cp), len(atteso)))
            chiave = (pref, -abs(len(cp) - len(atteso)), -len(pr))
            if pref > k and (meglio is None or chiave > meglio[0]):
                meglio = (chiave, pr)
        if meglio is None:
            return None
        nuovo = meglio[1]
    scritto_come_letto = nuovo
    nuovo = greche_come_comandi(w, nuovo)
    if firma_stretta(nuovo) != atteso or not all(contiene(firma(nuovo), t) for t in letture):
        return None
    conferma = conti_tornano(w, nuovo, it.get("pdf", "")) if conti else ""
    if conti and not conferma:
        return None
    # un carattere rotto si sostituisce, non si toglie: senza sapere cosa era (il puntino di ṁ...)
    # toglierlo perde informazione
    if nuovo.count("�") < w.count("�") and len(nuovo) < len(w):
        return None
    # i bordi del pezzo non cambiano
    if not nuovo or nuovo[0] != w[0] or nuovo[-1] != w[-1]:
        return None
    # ogni parola del pezzo corretto deve stare, cosi' com'e', nella lettura di tutti i giudici
    # (evita parole incollate, come "afirst")
    # (una formula in linea attaccata a una parola, «$\mu$m», e' una parola sola, «μm»: le parole si prendono sia con le
    # formule staccate sia con le formule attaccate)
    parole_lette = [set(re.findall(r"\w+", visibile_con_spazi(x.get("testo", ""))))
                    | set(re.findall(r"\w+", visibile_attaccato(x.get("testo", "")))) for x in it["letture"]]
    for p in re.findall(r"\w+", visibile_con_spazi(nuovo)):
        if len(p) >= 2 and not all(p in s for s in parole_lette):
            return None
    sm = difflib.SequenceMatcher(None, w, nuovo, autojunk=False)
    diff = [(i0, i1) for op, i0, i1, _, _ in sm.get_opcodes() if op != "equal"]
    s, e = diff[0][0], max(i1 for _, i1 in diff)
    while True:
        while s > 0 and not w[s - 1].isspace():
            s -= 1
        while e < len(w) and not w[e].isspace():
            e += 1
        if testo_md.count(w[s:e]) == 1 or (s == 0 and e == len(w)):
            break
        s, e = max(0, s - 1), min(len(w), e + 1)
    if testo_md.count(w[s:e]) != 1:
        return None
    dopo = nuovo[s:len(nuovo) - (len(w) - e)]
    if not dopo.strip():
        return None  # un segno tolto senza niente al suo posto: una riga «correggi» vuole il prima e il dopo
    if conti:
        return {"prima": w[s:e], "dopo": dopo, "prova": conferma, "alla_lettera": False}
    # «alla lettera» vuole il testo come i giudici lo scrivono: dove la correzione ha scritto come comando una lettera
    # greca che una lettura porta come carattere, il testo non sta alla lettera in quella lettura, e la correzione e' una
    # proposta. Si contano i caratteri: una lettura non deve portare quella lettera, come carattere, piu' volte di quante
    # la correzione la lasci carattere
    greche = {c for c in scritto_come_letto if c in GRECHE_LATEX and scritto_come_letto.count(c) > nuovo.count(c)}
    come_letto = all(x.get("testo", "").count(c) <= nuovo.count(c) for x in it["letture"] for c in greche)
    return {"prima": w[s:e], "dopo": dopo, "prova": prova,
            "alla_lettera": spazi_come_letti(nuovo, it["letture"]) and come_letto}


def greche_come_comandi(w: str, nuovo: str) -> str:
    """Una lettera greca che la correzione mette dentro una formula si scrive come il comando del LaTeX, «\\nu», e non come
    il carattere «ν»: il .md e' LaTeX. Solo le lettere nuove: il resto del .md resta com'e'. Dove le letture portano il
    carattere e non il comando, la correzione non sta alla lettera nelle letture, e chi chiama ne fa una proposta."""
    nuove = set()
    for op, _, _, j0, j1 in difflib.SequenceMatcher(None, w, nuovo, autojunk=False).get_opcodes():
        if op in ("replace", "insert"):
            nuove.update(range(j0, j1))
    formule = [(m.start(), m.end()) for m in FORMULA.finditer(nuovo)]
    # dentro «\\text{…}», e i suoi simili, una formula torna testo, e il comando non varrebbe
    testi = [(m.start(), m.end())
             for m in re.finditer(r"\\(?:text|textrm|textit|textbf|textup|textnormal|mbox)\{[^{}]*\}", nuovo)]
    out = []
    for k, c in enumerate(nuovo):
        if (k in nuove and c in GRECHE_LATEX and any(a < k < b for a, b in formule)
                and not any(a < k < b for a, b in testi)):
            dopo = nuovo[k + 1:k + 2]
            out.append("\\" + GRECHE_LATEX[c] + (" " if dopo.isalpha() and dopo.isascii() else ""))
        else:
            out.append(c)
    return "".join(out)


def conti_tornano(w: str, nuovo: str, pdf: str) -> str:
    """La conferma che conta: di ogni lettera o cifra che la correzione cambia, il testo del PDF del punto ne ha tante
    quante la correzione ne lascia, e non quante il .md ne aveva. Vale solo con il testo del punto intero - verifica lo
    tronca a 300 caratteri - e senza caratteri che non si leggono («□»), che potrebbero essere proprio quelli contati.
    Restituisce la prova come il registro la scrive, o la stringa vuota."""
    if not pdf or len(pdf) >= 300 or "□" in pdf:
        return ""

    def conta(s: str) -> collections.Counter:
        return collections.Counter(c for c in firma_stretta(s) if c.isalnum())
    a, b, p = conta(w), conta(nuovo), conta(pdf)
    cambiati = sorted(c for c in set(a) | set(b) if a[c] != b[c])
    if not cambiati or any(b[c] != p[c] for c in cambiati):
        return ""
    def nome(c: str) -> str:
        return f"«{c}» ({unicodedata.name(c, 'U+%04X' % ord(c)).lower()})"
    return ("il testo del PDF ha i caratteri della correzione, ma non in fila: " + "; ".join(
        f"{nome(c)} {p[c]} {'volta' if p[c] == 1 else 'volte'}, il .md {a[c]}" for c in cambiati)
        + "; dove stanno lo dicono le letture dei giudici")


def blocchi_md(cartella: Path, nome: str | None) -> list[str]:
    f = cartella / (f"{nome}.md" if nome else "testo.md")
    return f.read_text(encoding="utf-8").rstrip("\n").split("\n\n")


def cartella_e_sezione(lavoro: Path, it: dict) -> tuple[Path, str | None]:
    """La cartella del documento e la sezione, per un elemento di esito.json. prepara le scrive a parte;
    un elemento che non le porta si rilegge da «cartella (sezione)», prendendo come sezione solo l'ultima
    parentesi, e solo se la cartella intera non c'e'."""
    if it.get("cartella"):
        return lavoro / it["cartella"], it.get("sezione") or None
    doc = it["documento"]
    m = re.fullmatch(r"(.+) \(([^()]+)\)", doc)
    if m and not (lavoro / doc).is_dir():
        return lavoro / m.group(1), m.group(2)
    return lavoro / doc, None


def applica(args):
    """Scrive nel registro di ogni documento i verdetti dei tre giudici concordi (chi = "giudici 3/3").

    La firma poggia sui file dei giudici: le letture si prendono da letture/lotto-L-giudice-G.txt, e i
    verdetti si ricavano da quelle con verdetto(). Le letture e i verdetti che esito.json riporta servono
    solo a controllare: se non coincidono con i file, il punto va alla persona; il campo unanime non si usa.
    Va alla persona anche un punto letto da un altro numero di giudici, contati in esito.json e nei file,
    uno su cui i tre non concordano, e uno la cui proposta nel registro non e' quella che i giudici hanno
    letto. Il registro si legge e si scrive con persona.py: uno che non e' nella forma che i programmi
    riscrivono, o con righe di meno campi dell'intestazione, resta com'e', e i suoi punti vanno alla
    persona. Non tocca mai un esito gia' scritto
    da una persona, ne' una riga con l'esito vuoto e un commento: e' una chiusura dei giudici che la
    persona ha annullato, o un punto che ha commentato."""
    cartella = Path(args.cartella)
    lavoro = Path(args.lavoro)
    righe = json.loads((cartella / "_segreto" / "esito.json").read_text(encoding="utf-8"))
    oggi = datetime.date.today().isoformat()
    # i documenti si separano per cartella e sezione, non per il nome mostrato: la cartella «A (b)» e la
    # sezione b della cartella A si mostrano uguali, e hanno due registri
    per_doc = collections.defaultdict(list)
    for it in righe:
        if it["vero"]:
            per_doc[cartella_e_sezione(lavoro, it)].append(it)
    file_letture: dict[tuple[int, int], dict] = {}

    def letture_dei_giudici(it: dict) -> tuple[list[dict] | None, str]:
        """Le letture del punto nei file dei giudici, una per giudice; oppure None, con il motivo."""
        if "lotto" not in it or "rid" not in it:
            return None, "il punto non ha il lotto e il nome anonimo con cui i giudici l'hanno letto"
        n = len(list((cartella / "letture").glob(f"lotto-{it['lotto']}-giudice-*.txt")))
        if n != GIUDICI:
            # i file di un altro numero di giudici: tre letture copiate in esito.json non bastano
            return None, f"nei file del lotto ci sono {n} giudici e non {GIUDICI}"
        out = []
        for g in range(1, GIUDICI + 1):
            f = cartella / "letture" / f"lotto-{it['lotto']}-giudice-{g}.txt"
            if not f.exists():
                return None, f"le letture dei giudici non sono nei loro file: manca {f.name}"
            if (it["lotto"], g) not in file_letture:  # ogni file si legge una volta, e un suo avviso si dice una volta
                try:
                    file_letture[(it["lotto"], g)] = leggi_letture(f)
                except UnicodeDecodeError:
                    file_letture[(it["lotto"], g)] = f"il file {f.name} non e' in UTF-8, e le sue letture non si leggono"
                except ValueError as e:
                    file_letture[(it["lotto"], g)] = f"il file {f.name} {e}"
            if isinstance(file_letture[(it["lotto"], g)], str):
                return None, file_letture[(it["lotto"], g)]
            lettura = file_letture[(it["lotto"], g)].get(it["rid"], {})
            if DUE_RISPOSTE in lettura:
                return None, f"il file {f.name} ha due risposte per {it['rid']}"
            out.append(lettura)
        return out, ""

    riepilogo = []
    for (cart, nome), items in per_doc.items():
        doc = cart.name + (f" / {nome}" if nome else "")
        suff = f"-{nome}" if nome else ""
        f = cart / "_raw" / f"registro{suff}.csv"
        try:
            # il registro lo legge e lo scrive il suo modulo: la stessa serie di controlli di ogni programma, e una
            # scrittura che cambia i soli campi di una decisione
            R = persona.Registro(f)
            if not R.esiste:
                raise FileNotFoundError(f"manca {f.name}")
            reg = R.righe
            punti = {p["id"]: p for p in json.loads((cart / "_raw" / f"verifica{suff}.json").read_text(encoding="utf-8"))["punti"]}
            md = blocchi_md(cart, nome)
        except persona.FuoriForma as e:
            # un registro che non si puo' riscrivere senza perdere qualcosa resta com'e', e i suoi punti alla persona
            riepilogo.append((doc, collections.Counter({f"il registro {e}: non si scrive, alla persona": len(items)})))
            continue
        except (OSError, ValueError, KeyError, TypeError) as e:
            # il registro, verifica.json o il .md che mancano o non si leggono: i punti di questo documento restano
            # alla persona, gli altri documenti si lavorano, e il riepilogo dice quali registri sono cambiati
            riepilogo.append((doc, collections.Counter({f"il documento non si legge ({type(e).__name__}: {e}): "
                                                        f"alla persona": len(items)})))
            continue
        if R.vuoto:
            # un registro di zero byte, o di sole righe bianche, e' un salvataggio troncato: i suoi punti non si
            # contano come gia' visti, vanno alla persona
            riepilogo.append((doc, collections.Counter({"il registro e' vuoto, senza nemmeno l'intestazione: va "
                                                        "ripreso da una copia, alla persona": len(items)})))
            continue
        manca = R.manca_per_decidere()
        if manca:
            # senza le colonne della firma una chiusura non direbbe chi l'ha decisa
            riepilogo.append((doc, collections.Counter({f"registro senza le colonne {', '.join(manca)}: non si scrive, "
                                                        f"alla persona": len(items)})))
            continue
        if R.corte:
            # una riga con meno campi dell'intestazione puo' aver perso un separatore in mezzo: il registro resta
            # com'e', e i suoi punti alla persona
            riepilogo.append((doc, collections.Counter({f"il registro {R.perche_corte()}: non si scrive, alla persona": len(items)})))
            continue
        per_id = {r["id"]: r for r in reg}
        testo_md = "\n\n".join(md)
        if re.search(r"^(?:<{7}|>{7})(?: .*)?$", testo_md, re.M):
            # fra le due parti di un conflitto deciderebbe quale contiene il testo confrontato
            riepilogo.append((doc, collections.Counter({"il .md porta i marcatori di un conflitto: alla persona": len(items)})))
            continue
        conta = collections.Counter()
        costruite = []
        f_prop = f.with_name(f"proposte-giudici{suff}.csv")
        try:
            if f_prop.exists():
                with open(f_prop, encoding="utf-8-sig", newline="") as h:
                    lp = csv.DictReader(h, delimiter=";")
                    righe_p = list(lp)
                    campi_p = list(lp.fieldnames or [])
                if any(None in x or None in x.values() for x in righe_p):
                    raise ValueError("righe fuori forma")
            else:
                campi_p, righe_p = list(CAMPI_PROPOSTE), []
        except (OSError, ValueError, csv.Error) as e:
            campi_p, righe_p = None, []
            errore_p = f"{type(e).__name__}: {e}"
        if campi_p is not None and campi_p != CAMPI_PROPOSTE:
            campi_p, errore_p = None, "le colonne non sono quelle che applica scrive"
        proposte = {p["id"]: p for p in righe_p} if campi_p is not None else {}

        def chiudi_o_proponi(r: dict, punto: str, corr: dict, che_cosa: str):
            """Una correzione composta entra da sola solo se il pezzo corretto sta alla lettera, spazi compresi, in
            tutte e tre le letture: e' la prova che il registro dichiara. Ogni altra e' una proposta per la persona."""
            if not corr.get("alla_lettera"):
                proponi(punto, corr, f"{che_cosa}; la correzione e' composta dalle letture, e {corr['prova']}")
                return
            r["prima"], r["dopo"] = corr["prima"], corr["dopo"]
            r["esito"], r["chi"], r["quando"] = "correggi", CHI, oggi
            r["commento"] = (f"il testo che entra sta alla lettera, spazi compresi, nelle letture dei {GIUDICI} giudici, "
                             f"e {corr['prova']}")
            conta["chiuso dai giudici: correggi (il testo sta alla lettera nelle tre letture)"] += 1
            costruite.append((punto, corr))

        def proponi(punto: str, corr: dict, commento: str):
            """La correzione composta dalle letture non chiude il punto: nessuna lettura dei programmi o dell'editore la
            porta, e il testo che entra nel .md e' solo quello che una persona approva. Va fra le proposte del documento,
            che revisione.py mette davanti alla persona; il punto resta aperto nel registro."""
            if campi_p is None:
                conta[f"correzione composta dalle letture, ma il file delle proposte non si legge ({errore_p}): "
                      f"alla persona"] += 1
                return
            proposte[punto] = {"id": punto, "prima": corr["prima"], "dopo": corr["dopo"], "commento": commento,
                               "quando": oggi}
            conta["correzione composta dalle letture: alla persona, fra le proposte di revisione.py"] += 1
            costruite.append((punto, corr))
        for it in items:
            r = per_id.get(it["punto"])
            if r is None or r.get("esito", "").strip():
                conta["gia' visto o assente"] += 1
                continue
            if (r.get("commento") or "").strip():
                conta["annullato o commentato dalla persona: alla persona"] += 1
                continue
            if it["punto"] not in punti:
                # una riga di un punto che la verifica non ha piu' resta nel registro come storia: non si chiude
                conta["il punto non c'e' piu' nella verifica: alla persona"] += 1
                continue
            letture = it.get("letture")
            n = len(letture) if isinstance(letture, list) else 0
            if n != GIUDICI:
                conta[f"letto da {n} giudici e non da {GIUDICI}: alla persona"] += 1
                continue
            dai_file, motivo = letture_dei_giudici(it)
            if dai_file is None:
                conta[f"{motivo}: alla persona"] += 1
                continue
            if dai_file != letture:
                conta["le letture di esito.json non sono quelle dei file dei giudici: alla persona"] += 1
                continue
            verdetti = [verdetto(it, x) for x in dai_file]
            if it.get("verdetti") is not None and list(it["verdetti"]) != verdetti:
                conta["i verdetti di esito.json non sono quelli delle letture: alla persona"] += 1
                continue
            # la proposta che i giudici hanno visto e' quella che il registro porta: verifica riscrive la proposta
            # di una riga aperta, e un sì dei giudici a un'altra proposta non e' un sì a questa
            cand = it.get("candidati") or {}
            letta = (cand.get("prima", ""), cand.get("dopo", "")) if it.get("forma") == "scelta" else ("", "")
            letto_come_md = cand.get("prima") if it.get("forma") == "scelta" else cand.get("md")
            if letto_come_md and letto_come_md not in testo_md:
                conta["il testo che i giudici hanno confrontato non c'e' piu' nel .md: alla persona"] += 1
                continue
            if (r.get("prima") or "", r.get("dopo") or "") != letta:
                conta["la proposta nel registro non e' quella che i giudici hanno letto: alla persona"] += 1
                continue
            # il tipo del punto lo dice verifica.json; e il pezzo che i giudici hanno confrontato come .md deve portare il testo
            # del punto: un esito.json ritoccato non deve poter scegliere il pezzo, o il tipo, con cui chiudere
            pt_v = punti.get(it["punto"]) or {}
            tipo_v = pt_v.get("tipo") or it.get("tipo") or ""
            if (it.get("forma") == "md" and pt_v.get("md") and (it.get("candidati") or {}).get("md")
                    and firma(pt_v["md"])[0] not in firma(it["candidati"]["md"])[0]):
                conta["il pezzo confrontato dai giudici non porta il testo del punto: alla persona"] += 1
                continue
            if it.get("forma") == "scelta":
                # il contesto con cui verdetto() ha letto i candidati: ricalcolato dal .md, perche' un esito.json ritoccato
                # (un contesto svuotato) cambierebbe il verdetto
                k = pt_v.get("blocco_md")
                atteso = contesto_nel_md(md[k] if isinstance(k, int) and 0 <= k < len(md) else None,
                                         (it.get("candidati") or {}).get("prima", ""))
                if list(it.get("contesto") or ["", ""]) != atteso:
                    conta["il contesto di esito.json non e' quello del .md: alla persona"] += 1
                    continue
            v = accordo(verdetti)
            nuovo = None
            if (v is None and it.get("forma") == "scelta" and set(verdetti) == {"nessuna"}
                    and not any(any(candidati_letti(it, x)[:2]) for x in dai_file)):
                # nessuno dei due candidati: il .md e la proposta sono entrambi diversi dal ritaglio.
                # Si prova a costruire la correzione dalle letture, come per "md diverso". Un «nessuna» che viene
                # da una guardia di verdetto(), dove un candidato sta nella lettura, non e' questo caso: decide la persona
                pt = punti.get(it["punto"])
                # il pezzo con il suo contesto, come verdetto() lo legge: da solo si allineerebbe a un'altra parola
                # del ritaglio («closed» altrove, mentre i giudici leggono «clased» li')
                sx, dx = it.get("contesto") or ["", ""]
                prova = {**it, "candidati": {"md": sx + it["candidati"]["prima"] + dx}}
                corr = correzione_dai_giudici(dalla_verifica(prova, pt), "\n\n".join(md)) if pt else None
                if corr:
                    chiudi_o_proponi(r, it["punto"], corr,
                                     f"il .md e la proposta sono diversi dalla lettura dei {GIUDICI} giudici")
                    continue
            if v in ("dopo", "prima") and tipo_v == "formula":
                # per una formula a parte il candidato e' il blocco intero: la lettura deve coincidere, non solo contenerlo
                scelto = (it.get("candidati") or {}).get(v, "")
                if not all(contiene(firma(l.get("testo", "")), firma(scelto)) for l in dai_file):
                    conta["formula: la lettura dei giudici ha piu' del candidato scelto: alla persona"] += 1
                    continue
            if v == "margine":
                nuovo = ("ok", "testo di margine (testata, pie' di pagina, rivista): giusto non metterlo nel .md")
            elif v == "dopo":
                nuovo = ("correggi", f"la proposta coincide con la lettura dei {GIUDICI} giudici")
            elif v == "prima":
                cand = it.get("candidati") or {}
                if solo_sosia(cand.get("prima", ""), cand.get("dopo", "")):
                    # i giudici confermano il .md, ma la proposta (dal testo del PDF) cambia solo una lettera
                    # che a vista si confonde: l'immagine non decide
                    conta["il .md confermato contro il testo del PDF su caratteri che si confondono: alla persona"] += 1
                    continue
                nuovo = ("ok", f"il .md coincide con la lettura dei {GIUDICI} giudici")
            elif v == "md ok":
                # la nota la scrive verifica.py: un esito.json ritoccato non deve poterla sostituire
                nota = punti.get(it["punto"], {}).get("nota", "") or it.get("nota") or ""
                coppie = coppie_della_nota(nota)
                if any(confondibili(a, b) for x, y in coppie for a in x for b in y):
                    conta["md ok ma il testo del PDF dice altro (caratteri che si confondono): alla persona"] += 1
                    continue
                # «md ok» vuol dire che il pezzo del .md sta nella lettura, non che la lettura non abbia altro: se il
                # testo del PDF ha caratteri che il .md non ha (un esponente, un numero al bordo del blocco, un segno
                # meno davanti a un numero) e i tre giudici li leggono, il .md non coincide con la lettura. Il pezzo si
                # conta: un «2» che il .md porta altrove non copre il «2» che gli manca, se i tre lo leggono una volta in piu'
                # un pezzo di soli segni puo' portarne piu' d'uno che nel testo non sono vicini («=−» per «T = −15»):
                # si cercano uno per uno, perche' attaccati la lettura non li porta
                solo_pdf = [y for x in pezzi_solo_pdf(nota)
                            for y in ([x.strip()] if re.search(r"\w", x) else [c for c in x if c in SEGNI_DI_VALORE])
                            if y]
                testo_md_punto = cand.get("md", "")
                if any(all(letto_dai_giudici(x, l.get("testo", ""))
                           and volte_letto(x, l.get("testo", "")) > volte_letto(x, testo_md_punto) for l in dai_file)
                       for x in solo_pdf):
                    conta["i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona"] += 1
                    continue
                if "formula" in tipo_v and not all(contiene(firma(l.get("testo", "")), firma(testo_md_punto))
                                                                   for l in dai_file):
                    # per una formula a parte il pezzo e' il blocco intero: la lettura deve coincidere, non solo
                    # contenerlo. Per una formula in linea il pezzo e' una finestra della frase: quando la lettura porta
                    # piu' della finestra, la formula non si isola nella lettura e un esponente in piu' non si vedrebbe,
                    # quindi il punto va alla persona
                    conta["formula: la lettura dei giudici ha piu' del .md: alla persona" if tipo_v == "formula"
                          else "formula in linea: nella lettura della frase la formula non si isola: alla persona"] += 1
                    continue
                nuovo = ("ok", f"il .md coincide con la lettura dei {GIUDICI} giudici")
            elif v == "md diverso":
                pt = punti.get(it["punto"])
                # la correzione deve essere unica in tutto il .md (pdf2md la cerca tra i blocchi della pagina)
                corr = (correzione_dai_giudici(dalla_verifica(it, pt), "\n\n".join(md))
                        if pt and pt.get("blocco_md") is not None else None)
                if corr:
                    chiudi_o_proponi(r, it["punto"], corr, f"il .md e' diverso dalla lettura dei {GIUDICI} giudici")
                    continue
                else:
                    conta["md diverso, correzione da scrivere: alla persona"] += 1
                    continue
            if not nuovo:
                # tre «contenuto» concordi: il testo non e' di margine, e che cosa scrivere nel .md lo decide la persona
                conta["i giudici dicono che e' contenuto del documento: alla persona" if v == "contenuto"
                      else "i giudici concordano su «nessuna» (nessuno dei due candidati, o una proposta che toglie "
                           "soltanto e senza contesto non si distingue), e la correzione non si costruisce: alla persona"
                      if set(verdetti) == {"nessuna"}
                      else "i giudici concordano che si vedono tutti e due i candidati: alla persona"
                      if set(verdetti) == {"entrambe"}
                      else "un giudice dichiara un carattere illeggibile con «[?]»: alla persona"
                      if "illeggibile" in verdetti
                      else "il confronto pieno vede nella lettura una differenza che la firma delle lettere non "
                           "vede (punteggiatura, spazi, segni sopra le lettere): alla persona"
                      if VETO in verdetti
                      else "giudici non concordi o domanda senza risposta: alla persona"] += 1
                continue
            r["esito"], r["commento"] = nuovo
            r["chi"], r["quando"] = CHI, oggi
            conta[f"chiuso dai giudici: {nuovo[0]}"] += 1
        if not args.prova:
            try:
                R.scrivi()  # accanto e poi al suo posto: un errore a meta' lascia il registro di prima
            except persona.FuoriForma as e:
                riepilogo.append((doc, collections.Counter({f"il registro {e}: alla persona": len(items)})))
                continue
            if R.rimasto:
                # il registro e' scritto, e il suo confronto e' rimasto quello di passaggio: lo si dice
                conta[f"il registro: {R.rimasto}"] += 1
            if campi_p is not None and proposte:
                V.scrivi_csv_intero(f_prop, CAMPI_PROPOSTE, list(proposte.values()))
        riepilogo.append((doc, conta))
        # le correzioni composte dalle letture si mostrano sempre, anche con --prova: sono cio' che
        # applica scrive, o scriverebbe, fra le proposte
        for punto, corr in costruite:
            print(f"  {doc} {punto}: {corr['prima']!r} -> {corr['dopo']!r} ({corr['prova']}; "
                  f"{'alla lettera nelle tre letture: chiude' if corr.get('alla_lettera') else 'proposta alla persona'})")
    for doc, conta in riepilogo:
        print(doc)
        for k, n in sorted(conta.items()):
            print(f"  {n:3}  {k}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comando", required=True)
    a = sub.add_parser("prepara")
    a.add_argument("cartella")
    a.add_argument("pdf", nargs="+", help="percorso del PDF, oppure PDF::nome per un capitolo")
    a.add_argument("--prove", type=int, default=30, help="prove con errori inseriti, per documento")
    a.add_argument("--prove-per-documento", default=None,
                   type=lambda s: {k: int(v) for k, v in (x.split("=") for x in s.split(",") if x)},
                   help="per esempio articolo-a=10,libro-b=80")
    a.add_argument("--lotti", type=int, default=1)
    a.add_argument("--per-giudice", type=int, default=0, help="immagini per giudice: i lotti si contano da soli")
    a.add_argument("--giudici", type=int, default=GIUDICI, choices=[GIUDICI],
                   help="i giudici sono tre, e tre su tre concordi valgono come un si' della persona")
    a.add_argument("--seme", default="giudici")
    a.add_argument("--salta-giudicati", default="",
                   help="cartelle di giri precedenti (separate da virgole): i punti gia' letti con gli stessi "
                        "candidati non si rimandano ai giudici")
    b = sub.add_parser("decidi")
    b.add_argument("cartella")
    c = sub.add_parser("applica", help="scrive i verdetti unanimi nei registri dei documenti")
    c.add_argument("cartella")
    c.add_argument("--lavoro", default=str(LAVORO))
    c.add_argument("--prova", action="store_true", help="mostra cosa farebbe, senza scrivere")
    args = ap.parse_args()
    {"prepara": prepara, "decidi": decidi, "applica": applica}[args.comando](args)


if __name__ == "__main__":
    main()

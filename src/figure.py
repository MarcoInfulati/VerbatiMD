"""figure.py - quali figure stampate ha una pagina, il contorno di ognuna, e il disegno che nessuna immagine mostra.

Perche' esiste. MinerU divide una figura in pezzi, spesso uno per pannello, e cio' che resta fra i pezzi - una legenda, un titolo
tagliato dal bordo, un quadrante intero - non sta in nessuna immagine e nel testo non c'e': una parte del documento manca, e
nessuno lo dice. Qui, in un posto solo, si decide quali pezzi sono la stessa figura e che contorno ha: pdf2md.py ne salva
un'immagine sola, e verifica.py cerca nella pagina il disegno che nessuna immagine salvata mostra.

Quali pezzi sono la stessa figura (figure_della_pagina): quelli che aspettano la stessa didascalia «Fig. N»; quelli che stanno nella
stessa immagine del PDF, anche dentro un modulo; quelli che si toccano, o che un tratto unisce, senza una didascalia che li separi; e
nella stessa colonna di testo i pannelli in fila, e quelli che portano lettere di seguito, «(a)», «(b)», «(c)», anche su piu' righe. Due
didascalie sono due figure, anche senza un numero o nella stessa immagine del PDF, e comunque la lettura le abbia date, o perse; se stanno una
accanto all'altra, ogni pezzo e' di quella sotto cui sta. La lettura puo' dare a una figura il pannello di quella accanto, letto subito prima: lo dicono
l'immagine del PDF che lo porta insieme agli altri suoi, e la didascalia, che comincia al bordo sinistro della sua figura o le sta al centro. Se per
abbracciare i pezzi di una didascalia il contorno prendesse testo del corpo della pagina la figura resta a pezzi, un'immagine per ognuno, e lo dice.

Il nome (nome_di_figura) e' quello con cui la didascalia comincia: un «Fig. 3» piu' avanti e' un'altra figura, e un nome sbagliato e' peggio di
nessuno. Uno stampato a lettere larghe, che la lettura da' staccate, «F I G U R E 1 0», si scrive di seguito (nome_di_seguito). Una didascalia data come
testo e' delle figure che le stanno attaccate da un lato solo; se apre o chiude una pagina, delle immagini
senza nome con cui quella accanto finisce o comincia, se non puo' essere di nient'altro (nomi_dalla_pagina_accanto): un elenco di didascalie non
da' nomi. «Extended Data Fig. 1» e «Scheme 1» non sono «Fig. 1». Una formula senza numero attaccata a una
didascalia che resta senza immagine e' la sua figura, letta male (formula_disegnata). Una didascalia che la lettura ha attaccato a una tabella, o a cui
ha tolto la riga del nome, prima di tutto torna a posto (didascalie_a_posto); e la verifica chiede che ognuna di quelle che la pagina stampa
(didascalie_stampate) nel testo stia da sola accanto alla sua immagine.

Il contorno e' quello dei pezzi e dell'immagine del PDF che li contiene, allargato alle etichette e ai tratti vicini che nessuna zona di
testo, di formula o di tabella copre. Un'icona non cresce, se non per la lettera di un pannello, e una figura che e' un'immagine sola del
PDF non prende i tratti intorno. Il bordo non taglia niente (_senza_tagli): un'etichetta e un tratto che attraversa li prende interi, e un
testo della pagina lo lascia fuori intero.

Di chi e' un testo (Testi). Dal testo escono solo le etichette: poche parole, che nell'immagine salvata si leggono per intero. Un testo che
dice piu' di quattro parole, che puo' essere un titolo, o che porta un collegamento, resta nel testo anche se l'immagine lo mostra: scritto due
volte si vede, perso in un'immagine non lo vede piu' nessuno. Dove il PDF non ha i caratteri valgono le parole della lettura. Esce pero' cio'
che sta scritto dentro un'immagine del PDF, se la pagina per il resto ha i suoi caratteri; se non li ha, e' una scansione, e l'immagine e'
la pagina. E il contorno non cresce per un testo che la lettura da' a se',
ne' per una riga del testo della pagina: li mostra solo se stanno gia' fra i pezzi, come una legenda fra due pannelli. Cresce per i
tratti, e per le etichette che la lettura ha attaccato alla figura, come il nome di un asse, o non ha messo in nessuna zona; e per una data a se' che ha il
carattere di altre dentro il disegno, come il titolo del primo di tre pannelli (Testi.e_del_disegno).

Che cosa resta fuori (disegno_fuori): i tratti della pagina disegnata che non stanno in un'immagine salvata ne' in una zona della
lettura, e non sono caratteri del PDF, con gli oggetti del PDF che compongono lo stesso disegno, perche' una tinta chiara non fa
contrasto. Sono un disegno anche un'immagine sfumata, senza un tratto; due assi, o una cornice, con qualche segno dentro; e una zona
grande che la lettura ha preso per un titolo di una lettera. Non contano i filetti e le cornici,
i fondi, cio' che tocca il bordo del foglio, l'ornamento di un numero o di un titolo, le fasce di testa, di piede e di lato, cio' che
comincia sopra il titolo del documento, cio' che e' troppo piccolo per essere un disegno, un'icona lontana da ogni figura, e cio' che
si ripete uguale nello stesso posto di due pagine (senza_i_ripetuti). Un disegno dentro una zona di testo, che la zona copre, lo dicono
gli oggetti del PDF (disegno_nel_testo): una tabella con un disegno in ogni cella puo' essere letta come una nota. E una tabella letta bene, ma
con disegni nelle celle, scritta come testo li perde: si salva anche come immagine (tabelle_disegnate).

Che cosa un'immagine salvata dice male: una scritta della figura che non mostra per intero (scritte_fuori), un'immagine del PDF che taglia
(immagini_tagliate), un pannello che puo' essere di un'altra figura (pannelli_altrui), nessun nome accanto a una didascalia che comincia con una parola che
il programma non conosce (nomi_sconosciuti).

Il testo intorno a un disegno, che la lettura divide o da' alla cosa sbagliata: un capoverso stretto accanto a lui, che sotto torna largo (gira_intorno,
si_continuano), e cio' che sta sotto una didascalia, che la continua solo se sta nella sua colonna (oltre_la_colonna). E i
pannelli di una didascalia dati come testi (pezzi_di_didascalia).

I riquadri sono [x0, y0, x1, y1] in frazioni della pagina, dall'alto a sinistra, come quelli di MinerU.
"""
import bisect
import collections
import ctypes
import functools
import re
import types

# cio' che MinerU mette fuori dal testo: testate, piedi, numeri di pagina
DROP_TYPES = {"header", "footer", "page_header", "page_footer", "page_number", "discarded"}
# un pezzo sta in un'immagine del PDF quando quasi tutto il suo riquadro vi cade: quello di MinerU sporge di poco
QUASI_TUTTO = 0.85
# un'immagine grande come la pagina e' la scansione, o lo sfondo, e non dice dove sta una figura
PAGINA_INTERA = 0.8
# le zone di MinerU sono piu' larghe del loro testo: di tanto si stringono, prima di dire che un contorno le prende
STRETTA = 0.004
# il margine con cui un'immagine si ritaglia
MARGINE = 0.004
# un carattere e' di una zona anche da fuori, a meno di tanto: e' il TOL_VICINO di verifica.py
NELLA_ZONA = 0.006
# due pezzi si toccano a meno di tanto; un tratto e' di una figura a meno di tanto; un'etichetta scritta come testo, a meno di tanto
SI_TOCCANO, VICINO, ETICHETTA_VICINA = 0.02, 0.03, 0.10
# una scritta attaccata a un pezzo e' della figura anche senza una didascalia con il numero, se il disegno ne prende gia' tanto
TAGLIATA = 0.3
# fino a quante parole un testo puo' essere un'etichetta; e fino a quanti caratteri, senza gli spazi, una riga che non ne ha
POCHE_PAROLE, RIGA_DI_TESTO = 4, 40
# un'immagine taglia una lettera se il suo inchiostro ne esce per piu' di tanto: poco piu' di un punto
TAGLIO = 0.002
# un vuoto di tanto divide una riga in due: sta fra due colonne, o fra due didascalie, e mai fra due parole
VUOTO = 0.02
# le fasce della pagina dove stanno testate, loghi, filetti e timbri; e quanto e' largo il bordo del foglio
TESTA, PIEDE, LATO, BORDO = 0.07, 0.93, 0.08, 0.005
# da quanto in su cio' che resta fuori e' un disegno: larghezza, altezza, e quante celle riempie
LARGO, ALTO, CELLE = 0.03, 0.02, 40
# cio' che contorna testo della pagina, o figure salvate, per piu' di tanto della sua superficie e' un fondo, o una cornice
FONDO = 0.3
# fino a quanti tratti orizzontali e verticali, senza altro, non sono un disegno: un filetto, un angolo, una cornice, un fondo
POCHI_TRATTI = 8
# da quanto in su e' un disegno intero, e non una parte di figura: larghezza e altezza. Cio' che e' piu' piccolo, e lontano da ogni figura, e'
# un'icona o un marchio, come quello di una licenza
INTERO = 0.08, 0.04
# una zona di testo senza caratteri del PDF e' un disegno se a ogni lettera letta tocca piu' di tanto della pagina: una lettera grande
# un sesto della pagina
PER_LETTERA = 0.02
# nella cella di una tabella: un tracciato piu' sottile di tanto e' una parentesi, una graffa o una lettera; e con piu' di tante lettere in mezzo
# e' una formula, se coprono un decimo del posto
SPESSO, POCHE_LETTERE = 0.012, 6
# e quanto e' larga e alta la piu' piccola forma chiusa di un disegno, e quante ce ne vogliono, dove nessuna ha una curva grande o un lato obliquo
FORMA, PIU_FORME = 0.006, 3
# due disegni nello stesso posto di due pagine sono lo stesso se differiscono per meno di tanto dei loro tratti: misurati, i loghi di
# una rivista stanno sotto 0,1, e due grafici con la stessa impostazione sopra 0,2
UGUALI = 0.12
# la pagina disegnata: pixel per punto, pixel per lato di una cella, e quanto contrasto fa un tratto
SCALA, CELLA, CONTRASTO = 1.5, 4, 24
# una filigrana: di quanti punti almeno, e quante volte il testo della pagina
FILIGRANA = 24, 3
# un tratto dritto piu' lungo di tanto, in frazioni della pagina, e sottile meno di tanti pixel, e' un filetto o il lato di una cornice
FILETTO, SOTTILE = 0.15, 7

_PANNELLO = r"(?:\([A-Za-z]\)|[A-Za-z]\)?)"
ETICHETTA_DI_PANNELLO = re.compile(rf"{_PANNELLO}(?:[\s,]+{_PANNELLO}){{0,3}}")
# un numero, anche di capitolo e d'appendice, con una lettera prima, in mezzo o dopo, o romano: «3», «2.1», «2-1», «S3», «A.2», «4S.1», «12b», «IV»
_NUMERO = r"(?:(?:[A-Z]{1,2}[.-]?)?\d+(?:[A-Z]{0,2}[.\-–]\d+)*(?:[a-z](?![a-z]))?|(?-i:[IVXL]{1,6})(?![A-Za-z]))"
_FIGURA = rf"((?:Fig(?:ure|ura)?|Abb(?:ildung)?|Chart|Scheme|Schema|Plate)\.?\s*{_NUMERO})"
FIG_RE = re.compile(rf"\b{_FIGURA}", re.I)
# che cosa puo' precedere il nome, e fa un'altra serie di numeri: «Extended Data Fig. 1» non e' «Fig. 1»
ALTRA_SERIE = r"(?:Extended\s+Data|Suppl(?:ement(?:ary|al))?\.?|Supporting|Additional|Appendix|Online)\s+"
_SERIE = rf"(?:{ALTRA_SERIE})?"
# una legatura che la lettura ha spostato in testa: «fiFigure 2. Hydrogel ... de ned as»
_LEGATURA = r"(?:ffi|ffl|f[fil])?"
TAB_RE = re.compile(rf"[\W_]*(?P<nome>{_SERIE}Tab(?:le|ella|elle|leau|la|ela)?\.?\s*{_NUMERO})", re.I)
# il solo nome di una figura, che il PDF puo' scrivere in una riga sua, sopra la didascalia: «FIGURE 5»
NOME_SOLO = re.compile(rf"\W*{_SERIE}{_FIGURA}\W*", re.I)
# una didascalia che la lettura da' come testo: dopo il numero viene un segno, la lettera di un pannello o una maiuscola; «Fig. 3 shows» e'
# una frase, e in «Figure 5.5 depicts» il numero non e' 5
DIDASCALIA_COME_TESTO = re.compile(rf"\W*{_LEGATURA}{_SERIE}{_FIGURA}(?![A-Z]{{0,2}}[.\-–]\d|\d)[*_]*\s*(?:[.:|(]|[–—-]\s|[–—](?-i:[A-Z])|(?-i:[a-z])\)|(?-i:[A-Z])|$)", re.I)
# dopo «Table N» una di queste parole dice che puo' essere una frase, «Table 3 shows», «Table 3 will be», «Table 3 and Table 4»: verbi, ausiliari e congiunzioni. Un elenco non e' mai certo, «Table 2
# sera of the patients»: accanto a una tabella il testo resta una didascalia, e l'elenco serve a dire il dubbio (pdf2md.e_una_didascalia). Con ogni altra parola in minuscolo e' una didascalia, come
# se cominciasse con una maiuscola, e il dubbio c'e' lo stesso (in_minuscolo): «Table 1 report of the plant», «Table 2 as received beds»
_FRASE = {
    "en": "and or which where when while if but because of is was are were be been has have had can cannot could will would shall should may might must does did we it they also then therefore hence however clearly furthermore "
          "shows show showed gives give gave presents summarizes summarises summarize summarise compares compare contains contain provides provide illustrates illustrate indicates indicate describes describe includes include "
          "reveals reveal demonstrates demonstrate depicts depict collects confirms confirm suggests suggest refers corresponds serves makes allows helps highlights outlines represents",
    "it": "che è ed sono era erano hanno sarà può possono anche dove mentre come viene vengono mostra mostrano riporta riportano elenca presenta contiene riassume confronta",
    "fr": "et ou est sont était ont peut aussi où comme sera montre montrent présente donne résume", "de": "und oder ist sind war waren hat haben wird werden kann können auch wo wie zeigt zeigen enthält gibt",
    "es": "es fue han puede también donde como muestra muestran", "pt": "são foi tem pode também onde não apresenta apresentam"}
DI_UNA_FRASE = re.compile(r"[\s,]*(?:\([^)]*\)\s*)*(?:" + "|".join(sorted({w for x in _FRASE.values() for w in x.split()}, key=len, reverse=True))
                          + r"|(?:lists|reports|displays)(?!\s+of\b)|details(?= the\s)|continued(?= to\s)|continua(?= a\s)|[eoy](?=\s+(?:\d|Tab)))(?=\s|$)|['’]s\s")
# dove una frase aspetta il nome di una figura, o di una tabella: «as shown in», «see», «(», «Figure 2 and»
VUOLE_UN_NOME = re.compile(rf"(?:\b(?:in|see|of|from|by|to|with|on|cf\.?|vedi|nella|nel|della|dalla|alla|dans|voir|siehe|en|em|ver)|\(|\b(?:Fig|Tab|Abb|Scheme|Chart|Plate)[a-z]*\.?\s*{_NUMERO}\s*(?:[,–-]|and|or|to|e|o|et|und|y))$", re.I)
# il nome che una rivista stampa a lettere larghe, e che la lettura, o la misura dei vuoti, da' a lettere staccate: «F I G U R E 1 0», «FIGU RE 1», anche con il
# numero del capitolo, «F I G U R E 2 . 1»
_LARGHI = "|".join(r"\s?".join(x) for x in ("Figure", "Figura", "Abbildung", "Chart", "Scheme", "Schema", "Plate", "Tableau", "Tabella", "Tabelle", "Tabela", "Table"))
NOME_LARGO = re.compile(rf"(?P<prima>[\W_]*)(?P<nome>{_LARGHI})(?P<stacco>\.?\s*)(?P<numero>(?:S\s?)?\d(?:\s?\d)*(?:\s?[.\-–]\s?\d(?:\s?\d)*)*)", re.I)


# ---------------------------------------------------------------- riquadri

def unione(riquadri) -> list[float]:
    riquadri = list(riquadri)
    return [min(r[0] for r in riquadri), min(r[1] for r in riquadri), max(r[2] for r in riquadri), max(r[3] for r in riquadri)]


def area(r) -> float:
    return max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])


def comune(a, b) -> float:
    return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])


def _incrocio(a, b) -> list[float]:
    """Il riquadro che due riquadri hanno in comune."""
    return [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]


def parte_dentro(piccolo, grande) -> float:
    """Quanta parte del primo riquadro sta nel secondo, fra 0 e 1."""
    return comune(piccolo, grande) / area(piccolo) if area(piccolo) else 0.0


def distanza(a, b) -> float:
    """Il vuoto fra due riquadri; 0 se si toccano o si coprono."""
    return max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3], 0.0)


# ---------------------------------------------------------------- le zone della lettura

def _stretto(r, di: float = STRETTA) -> list[float]:
    return [r[0] + di, r[1] + di, r[2] - di, r[3] - di]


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


def testo_di(c) -> str:
    """Il testo di una zona, come la lettura lo da', con i collegamenti scritti come nel Markdown."""
    if isinstance(c, str):
        return c
    return "".join(f"[{testo_di(x.get('content'))}]({x.get('url', '')})" if x.get("type") == "hyperlink" else testo_di(x.get("content")) for x in c or [] if isinstance(x, dict))


def parole_di(testo: str) -> int:
    """Quante parole di almeno due lettere dice un testo: non contano i numeri, i segni e i comandi di una formula, e un'unita' di misura,
    «(kJ/kg)», e' una."""
    return sum(sum(c.isalpha() for c in x) > 1 for x in re.sub(r"\\[A-Za-z]+|\]\([^)\s]*\)", " ", testo).split())


def e_un_corpo(z: dict) -> bool:
    """Se la zona e' il disegno di una figura, e non la sua didascalia o una nota."""
    return z["padre"] in ("image", "chart") and (z["tipo"].endswith("_body") or z["tipo"] == z["padre"])


def scritta_breve(testo: str) -> bool:
    """Un testo che puo' stare in un disegno - il titolo di un grafico, un nome, una voce di legenda - e non una frase, ne' un testo che
    porta un collegamento, che in un'immagine si perderebbe."""
    return len(testo) < 150 and "](" not in testo and not re.search(r"[.!?:]\s*$", testo)


def e_un_etichetta(testo: str) -> bool:
    """Se un testo a se' puo' essere l'etichetta di un disegno, come il nome di un asse, e non e' la sua didascalia."""
    return scritta_breve(testo) and parole_di(testo) <= POCHE_PAROLE and not figura_annunciata(testo)


def e_un_pannello(testo: str) -> bool:
    """Se il testo e' solo l'etichetta di un pannello, o di piu' d'uno: «(a)», «b)», «G», «(a) (b)»."""
    return bool(ETICHETTA_DI_PANNELLO.fullmatch(testo.strip("*_ ")))


def nome_a_lettere_staccate(testo: str):
    """Il nome con cui un testo comincia, se le sue lettere sono staccate, «F I G U R E 1»; se no niente."""
    m = NOME_LARGO.match(testo)
    return m if m and re.search(r"\s", m["nome"]) else None


def nome_di_seguito(testo: str, stampato: str = "") -> str:
    """Il testo con il nome in testa scritto di seguito, «FIGURE 10», se le sue lettere sono staccate, «F I G U R E 1 0». Quante cifre ha il numero lo dice
    stampato, cio' che il PDF scrive li', perche' in «F I G U R E 1 2 wt%» il 2 e' della didascalia; se il PDF non scrive niente, sono sue tutte quelle in fila. Un
    punto staccato, «F I G U R E 2 . 1», puo' dividere il capitolo dalla figura o chiudere il nome: se il PDF non lo dice il testo resta com'e'. Lo chiude quello
    attaccato alla sua cifra, «F I G U R E 1. 2D map», e una lineetta fra due spazi."""
    m = nome_a_lettere_staccate(testo)
    if not m:
        return testo
    nome, numero, fine = re.sub(r"\s", "", m["nome"]), re.sub(r"\s", "", m["numero"]), m.end()
    vero = re.search(rf"{nome}\W*?((?:S\s?)?\d+(?:[.\-–]\d+)*)", stampato, re.I)
    if vero and numero.lower().startswith(suo := re.sub(r"\s", "", vero[1]).lower()):
        numero = numero[:len(suo)]
        fine = m.start("numero") + re.match(r"(?:\S\s?){%d}" % len(numero), m["numero"]).end()
        fine -= testo[fine - 1].isspace()
    elif chiuso := re.search(r"(?<=\d)\.\s|\s–\s", m["numero"]):
        numero, fine = re.sub(r"\s", "", m["numero"][:chiuso.start()]), m.start("numero") + chiuso.start()
    elif re.search(r"\s[.\-–]|[.\-–]\s", m["numero"]):
        return testo
    # fra il numero e il suo punto le lettere larghe lasciano uno spazio, che la pagina non ha
    return m["prima"] + nome + m["stacco"] + numero + (re.sub(r"^\s+(?=[.:])", "", testo[fine:]) if vero else testo[fine:])


def _in_testa(testo: str):
    return re.match(rf"[\W_]*(?:{_PANNELLO}[\W_]+){{0,4}}{_LEGATURA}({_SERIE}){_FIGURA}", testo, re.I)


def nome_di_figura(testo: str) -> str | None:
    """Il nome «Fig. N» con cui comincia una didascalia, con la sua serie, anche dopo la lettera di un pannello; None se non comincia cosi': un
    «Fig. 3» piu' avanti e' un'altra figura."""
    return m.group(1) + m.group(2) if (m := _in_testa(testo)) else None


def numero_di_figura(testo: str) -> str | None:
    """Il numero di una didascalia «Fig. N», con la serie e il nome, perche' «Scheme 1» non e' «Fig. 1»; None se il testo non comincia cosi'."""
    return " ".join([m.group(1)[:3], m.group(2)[:3], re.sub(r"(?i)^[a-z]+\.?\s*", "", m.group(2))]).strip().lower() if (m := _in_testa(testo)) else None


def numero_di_tabella(testo: str) -> str | None:
    """Il numero di una didascalia «Table N», con la serie; None se il testo non comincia cosi'."""
    m = TAB_RE.match(testo) and re.match(rf"({_SERIE})Tab(?:leau|le|ella|elle|ela|la)?\.?\s*(.+)", TAB_RE.match(testo)["nome"], re.I)
    return " ".join([m[1][:3], "tab", m[2]]).strip().lower() if m else None


def figure_nominate(nome: str) -> set[str]:
    """I numeri delle figure che il nome di un'immagine porta: «Fig. 3 (a)», «Fig.1, Fig.2», «Extended Data Fig. 1»."""
    return {numero_di_figura(m[0]) for m in re.finditer(rf"\b{_SERIE}{_FIGURA}", nome, re.I)}


def tabella_annunciata(testo: str) -> str | None:
    """Il numero della tabella che una didascalia in testa a un blocco annuncia; None se e' una frase, «Table 3 shows the loads»."""
    m = TAB_RE.match(testo)
    return numero_di_tabella(testo) if m and not DI_UNA_FRASE.match(testo[m.end("nome"):]) else None


def in_minuscolo(testo: str) -> bool:
    """Se dopo «Table N», e cio' che sta fra parentesi o un altro numero, c'e' una parola in minuscolo: puo' essere una didascalia, e puo' essere una frase con un verbo che il programma non conosce."""
    m = TAB_RE.match(testo)
    return bool(m and re.match(r"[\s,]*(?:\([^)]*\)[\s,]*|\d+[a-z]?[\s,]+)*[a-zà-ÿ]+(?=[\s,;.:/'’–-]|$)", testo[m.end("nome"):]))


def figura_annunciata(testo: str) -> str | None:
    """Il numero della figura che una didascalia in testa a un blocco annuncia. None se e' una frase, «Figure 3 (a) shows» o «Fig. 1F and G show», e non «Fig. 3. (a) schematic»; il
    seguito di una figura gia' vista, «Figure 2. Continued»; o un elenco delle figure, che ha piu' didascalie in fila."""
    m = DIDASCALIA_COME_TESTO.match(testo)
    dopo = testo[m.end(1):] if m else ""
    if not m or re.match(r"[A-Z]?(?:\W\s?[A-Z])*\s+[a-z]", dopo) and re.match(r"[A-Z]|[–-][A-Z]", dopo) or re.match(r"[*_\s]*(?:\([^)]*\)\W*)+(?:[a-z]|$)", dopo) or re.match(r"\W*cont(?:inued|inua|\.|\W?d\b)", dopo, re.I) or re.search(r"(?:\.\s?){3,}\d*\s*$", testo) \
            or sum(bool(DIDASCALIA_COME_TESTO.match(testo, x.start())) and not re.search(r"[a-z,(]\s*$", testo[:x.start()]) for x in FIG_RE.finditer(testo)) > 2:
        return None
    return numero_di_figura(testo)


def e_grande(r) -> bool:
    """Se e' grande quanto una figura, e non un'icona."""
    return r[2] - r[0] >= INTERO[0] and r[3] - r[1] >= INTERO[1]


# ---------------------------------------------------------------- le didascalie che la lettura ha dato alla cosa sbagliata

def ha_la_sua(tabella: dict, pagina_mineru: dict) -> bool:
    """Se una tabella ha la sua didascalia, «Table N»: attaccata dalla lettura, o data come testo accanto."""
    parti = tabella["content"] if isinstance(tabella.get("content"), list) else []
    return any(x["type"].endswith("_caption") and TAB_RE.match(testo_di(x.get("content"))) for x in parti) \
        or any(b["type"] in ("text", "paragraph_title") and TAB_RE.match(testo_di(b.get("content"))) and accanto_in_colonna(b["bbox"], tabella["bbox"]) for b in pagina_mineru.get("blocks", []))


def puo_continuare(testo: str) -> bool:
    """Se un testo che comincia con il nome di una figura, o di una tabella, puo' continuare la frase di prima, «as shown in»: il nome la chiude, «Figure 5. The gel» o «Fig. 3(a). The gel», o la
    frase va avanti, «Table 3 for the first bed». Il solo nome no, e nemmeno «Figure 5 The gel»."""
    m = DIDASCALIA_COME_TESTO.match(testo) or TAB_RE.match(testo)
    dopo = testo[m.end(1):] if m else ""
    return bool(re.match(r"\s*(?:\(\s*[a-z](?:\s*[,–-]\s*[a-z])*\s*\))?\)?\.\s+[A-Z(]|[\s,]+[a-zà-ÿ]{2}", dopo))


def vuole_un_nome(testo: str) -> bool:
    """Se un testo finisce dove la frase aspetta il nome di una figura, o di una tabella."""
    return bool(VUOLE_UN_NOME.search(testo.strip()))


def didascalie_attaccate(numero: str, pagina_mineru: dict) -> list[list[float]]:
    """I riquadri delle didascalie con quel numero che la lettura ha attaccato a un disegno, o a una tabella. Quella del seguito, «Table 2 (continued)», non conta."""
    out = []
    for z in foglie_di(pagina_mineru).values():
        testo = testo_di(z["blocco"].get("content")) if z["tipo"].endswith("_caption") else ""
        m = _in_testa(testo) or TAB_RE.match(testo)
        if m and numero in (numero_di_figura(testo), numero_di_tabella(testo)) and not re.match(r"\W*cont(?:inued|inua|\.|\W?d\b)", testo[m.end():], re.I):
            out.append(z["bbox"])
    return out


def _contraddizioni(r, altri: list, stretta: bool = False) -> list[int]:
    """Quante cose contraddice una figura in ogni posto fra le altre della pagina, di cui si danno i riquadri nell'ordine: quelle che nella sua colonna le
    stanno sopra e verrebbero dopo, e quelle che le stanno sotto e verrebbero prima. Stretta conta solo cio' che copre almeno meta' della sua larghezza, e
    non le due colonne di testo intorno a una figura larga tutte e due."""
    colonna = [(k, z) for k, z in enumerate(altri) if z and min(z[2], r[2]) - max(z[0], r[0]) >= 0.5 * (r[2] - r[0] if stretta else min(z[2] - z[0], r[2] - r[0])) and not nelle_fasce(z)]
    return [sum(z[3] <= r[1] + STRETTA if k >= n else z[1] >= r[3] - STRETTA for k, z in colonna) for n in range(len(altri) + 1)]


def posto_in_ordine(r, altri: list, ora: int) -> int:
    """Dove va una figura fra le altre cose della pagina: nel posto che ne contraddice di meno, il piu' vicino a quello che ha."""
    contro = _contraddizioni(r, altri)
    return min(range(len(contro)), key=lambda n: (contro[n], abs(n - ora)))


def fuori_posto(r, altri: list, ora: int) -> bool:
    """Se una figura viene di certo prima di cio' che le sta sopra: piu' avanti c'e' un posto che non contraddice niente, e il suo si'."""
    contro = _contraddizioni(r, altri, stretta=True)
    return contro[ora] > 0 and 0 in contro[ora:]


def gira_intorno(pagina_mineru: dict, i: int, s: int | None = None) -> tuple[int, list[float]] | None:
    """Il testo che il testo i continua, e il disegno che li divide, quando li divide solo la forma della pagina: uno e' stretto, accanto a un disegno, e sotto
    tutti e due il capoverso torna largo, come il riassunto di un articolo intorno alla sua figura, o una biografia intorno a una fotografia. Il secondo comincia
    subito sotto il primo, al bordo sinistro dei due, e arriva sotto tutti e due; e la frase non finisce fra l'uno e l'altro. La lettura puo' averlo dato
    come didascalia o nota del disegno: allora s e' la sua parte. None se non continua niente: una didascalia di fianco al disegno finisce con lui."""
    zone, blocchi = foglie_di(pagina_mineru), pagina_mineru.get("blocks", [])
    z = zone.get((i, s))
    qui = testo_di(z["blocco"].get("content")).strip() if z and (z["tipo"] == "text" or z["padre"] in ("image", "chart") and z["tipo"].endswith(("_caption", "_footnote"))) else ""
    if not qui or numero_di_figura(qui) or TAB_RE.match(qui) or z["tipo"] != "text" and (e_un_pannello(qui) or parole_di(qui) <= POCHE_PAROLE):
        return None
    c, disegni = z["bbox"], [x["bbox"] for x in zone.values() if e_un_corpo(x) and e_grande(x["bbox"])]
    for k, b in enumerate(blocchi):
        a, testo = b["bbox"], testo_di(b.get("content")).strip()
        if b["type"] != "text" or k == i or abs(a[3] - c[1]) > VUOTO / 2 or not testo or figura_annunciata(testo) or TAB_RE.match(testo) or re.search(r"[.!?:]\W*$", testo) and not qui[0].islower():
            continue
        for d in disegni:
            sinistra, destra = (a, d) if a[0] < d[0] else (d, a)
            if (min(a[3], d[3]) - max(a[1], d[1]) >= 0.9 * (d[3] - d[1]) and -VUOTO / 2 <= destra[0] - sinistra[2] <= 2 * VICINO
                    and abs(c[0] - sinistra[0]) <= VUOTO / 2 and c[2] >= destra[0] + VUOTO):
                return k, d
    return None


def si_continuano(prima: str, dopo: str) -> bool:
    """Se il secondo di due testi, uno sotto l'altro e senza un punto in mezzo, di certo continua il primo: comincia in minuscolo o con un numero, o il primo
    finisce con una virgola, un trattino o una parola che ne vuole un'altra. Se no puo' essere la voce dopo di un elenco, o un capoverso nuovo."""
    prima, dopo = prima.strip(), dopo.strip()
    if re.match(r"\W*[•▪■●‣]|[–—-]\s|\(?(?:\d{1,2}|[a-zA-Z])[.)]\s", dopo):
        return False
    primo = next((c for c in dopo if c.isalnum()), "")
    return bool(primo.islower() or primo.isdigit() or dopo[:1] == "$" or vuole_altro(prima))


def vuole_altro(testo: str) -> bool:
    """Se un testo finisce con una virgola, un trattino o una parola che ne vuole un'altra: di certo e' rimasto a meta'."""
    return bool(re.search(r"(?:[,;(–—-]|\b(?:a|an|and|as|at|but|by|for|from|in|into|is|are|of|on|or|than|that|the|to|via|was|were|which|with"
                          r"|al|che|con|da|dal|dalla|dei|del|della|delle|di|e|il|la|le|nel|nella|o|per|un|una))$", testo.strip()))


def continua_la_didascalia(capoverso: str, finito: bool, didascalia: str, seguito: str, attaccata: bool) -> bool | None:
    """Di chi e' un testo che la lettura dice seguito di un altro, quando fra lui e il capoverso c'e' una didascalia data come testo: di lei, del capoverso, o non si sa (None). E' di lei se
    il capoverso e' finito, e lei finisce con una parola che ne vuole un'altra, «at a load of», e il testo le viene subito dopo, in minuscolo. E' del capoverso se e' lui a essere rimasto a
    meta', lei e' chiusa da un punto, e di certo il testo lo continua. Di una didascalia senza il punto finale non si sa se e' intera. finito dice se il capoverso e' finito, o non c'e';
    attaccata, se dopo la didascalia non c'e' niente."""
    if finito and attaccata and vuole_altro(didascalia) and seguito.strip()[:1].islower():
        return True
    return False if not finito and not rimasto_a_meta(didascalia) and si_continuano(capoverso, seguito) else None


def rimasto_a_meta(testo: str) -> bool:
    return bool(testo.strip()) and not re.search(r"[.!?:;]\W*$", testo.strip())


# le lettere dei pannelli con cui comincia un pezzo di didascalia: «(B) Adsorption», «(E and F) An infrared»
PANNELLI_IN_TESTA = re.compile(r"\(\s*([A-Za-z](?:\s*(?:[,;&–−-]|and|to|e)\s*[A-Za-z])*)\s*\)\s+\S")


def _di_una_figura(pagina_mineru: dict, *altri: str) -> list[tuple[tuple[int, int | None], dict, str]]:
    """Le zone della pagina che possono portare la didascalia di una figura, o un suo pezzo, con il loro testo: le didascalie e le note dei disegni, e le zone degli altri tipi dati."""
    return [(k, z, testo) for k, z in foglie_di(pagina_mineru).items() if (z["tipo"] in altri or z["padre"] in ("image", "chart") and z["tipo"].endswith(("_caption", "_footnote")))
            and (testo := testo_di(z["blocco"].get("content")).strip())]


def _porta_il_nome(z: dict, testo: str) -> bool:
    """Se la zona comincia con il nome della sua figura: data come testo puo' essere una frase, «Figure 3 shows»."""
    return bool(figura_annunciata(testo) if z["tipo"] == "text" else numero_di_figura(testo))


def pezzi_di_didascalia(pagina_mineru: dict) -> set[int]:
    """I testi della pagina che sono un pezzo della didascalia di una figura, un pannello per capoverso: «(B) Adsorption and desorption» sotto «Figure 1. Working principles». Ognuno sta attaccato sotto di
    lei, o sotto un altro suo pezzo, allo stesso bordo sinistro, e comincia con la lettera che viene dopo l'ultima che c'e' sopra: non e' il seguito di un capoverso, nemmeno se la lettura lo dice."""
    zone, out = _di_una_figura(pagina_mineru, "text"), set()
    for _, z, testo in zone:
        if not _porta_il_nome(z, testo):
            continue
        r, ultima, presi = z["bbox"], (lettere_nominate(testo) or ["`"])[-1], set()   # «`» e' il carattere prima di «a»
        while x := next(((k, y["bbox"], m[1]) for k, y, t in zone if k not in presi and abs(y["bbox"][1] - r[3]) <= VUOTO / 2 and abs(y["bbox"][0] - r[0]) <= VUOTO / 2
                         and (m := PANNELLI_IN_TESTA.match(t)) and m[1][0].lower() == chr(ord(ultima) + 1)), None):
            (i, s), r, lettere = x
            ultima = lettere[-1].lower()
            presi.add((i, s))
            if s is None:
                out.add(i)
    return out


# un testo che comincia a meta' di una frase: una parola in minuscolo. Non lo e' un indirizzo, il numero romano di un elenco, «ii)», una riga dell'editore, «received: 20 October», ne' «where», che spiega i simboli di una formula
A_META_FRASE = re.compile(r"(?!(?:where|wherein|dove|ove|où|wobei|donde|onde|www|https?|doi)\b|(?:received|revised|accepted|submitted|published|available online|keywords?|e-?mail|tel|fax)\s?:|[ivxl]+[.)])[a-zà-öø-ÿ][a-zà-öø-ÿ'’-]+(?:[\s,;:)]|\.(?:\s|$))")


def comincia_a_meta(testo: str) -> bool:
    """Se un testo comincia a meta' di una frase. In minuscolo comincia per conto suo anche cio' che non e' una frase: un'equazione scritta con le parole, «water uptake = …», e una fila di voci brevi, come le parole
    chiave. Una frase finisce con un punto, o unisce l'ultima voce con una congiunzione: «zeolites, silica gel and MOFs, respectively.»."""
    fila = next((v for segni, quante in ((r"[;|•·]", 2), (r"[,;|•·]", 3)) if len(v := re.split(segni, testo)) >= quante), None)
    un_elenco = fila and all(len(v.split()) <= 5 for v in fila) and not re.search(r"[.!?]\W*$|\b(?:and|or|e|o|et|und|y)\b", testo)
    return bool(A_META_FRASE.match(testo)) and not re.match(r"\S+(?: \S+){0,2} ?=", testo) and not un_elenco


def di_fianco(prima, dopo) -> bool:
    """Se due zone stanno una di fianco all'altra, in due colonne vicine, e cominciano e finiscono alla stessa altezza, a meno di una riga."""
    return abs(dopo[1] - prima[1]) <= STRETTA and abs(dopo[3] - prima[3]) <= VUOTO and 0 <= dopo[0] - prima[2] <= 2 * VICINO


def quello_sopra(pagina_mineru: dict, i: int) -> int | None:
    """Il testo che sta subito sopra il testo i, nella stessa colonna: finiscono tutti e due al suo bordo destro. Quello di sotto puo' cominciare piu' a sinistra, se in
    alto la colonna e' stretta da cio' che ha accanto."""
    blocchi = pagina_mineru.get("blocks", [])
    r = blocchi[i]["bbox"]
    sopra = [k for k, b in enumerate(blocchi) if k != i and b["type"] == "text" and abs(r[1] - b["bbox"][3]) <= VUOTO / 2 and abs(r[2] - b["bbox"][2]) <= VUOTO and b["bbox"][0] >= r[0] - VUOTO]
    return min(sopra, key=lambda k: abs(r[1] - blocchi[k]["bbox"][3]), default=None)


def colonna_in_anticipo(pagina_mineru: dict) -> tuple[int, list[int], bool] | None:
    """La cima di una colonna che la lettura da' troppo presto. Accanto a un riassunto largo la colonna di destra continua il testo che comincia sotto di lui, a
    sinistra: la lettura la da' con il riassunto, e poi attacca al fondo della sinistra cio' che nella destra sta piu' giu'. Rende il testo rimasto a meta' in fondo alla
    colonna di sinistra, i testi della cima di quella di destra, che vanno dopo di lui, e se e' certo che lo continuano."""
    blocchi = pagina_mineru.get("blocks", [])

    def testo(k: int) -> str:
        return testo_di(blocchi[k].get("content"))
    testi = [k for k, b in enumerate(blocchi) if b["type"] == "text" and testo(k).strip()]
    for n, i in enumerate(testi):
        if not n or not blocchi[i].get("continues_prev"):
            continue
        fondo, cima = testi[n - 1], [k for k in [quello_sopra(pagina_mineru, i)] if k is not None]
        while cima and (k := quello_sopra(pagina_mineru, cima[0])) is not None and k not in cima:
            cima.insert(0, k)
        a, b = blocchi[fondo]["bbox"], blocchi[cima[0]]["bbox"] if cima else None
        # la lettura dice che lo stesso testo continua quello in fondo a sinistra; ma quello che gli sta sopra e' rimasto a meta' anche lui
        if cima and max(cima) < fondo and a[2] <= b[0] + VUOTO and b[1] < a[1] and rimasto_a_meta(testo(fondo)) and rimasto_a_meta(testo(cima[-1])) and si_continuano(testo(cima[-1]), testo(i)):
            return fondo, cima, si_continuano(testo(fondo), testo(cima[0]))
    return None


def nell_ordine(pagina_mineru: dict) -> list[int]:
    """I numeri dei blocchi nell'ordine della pagina: quello della lettura, con al loro posto i disegni e le tabelle, ognuno con la sua didascalia, che la lettura
    da' prima di cio' che gli sta sopra, o dopo cio' che gli sta sotto. Si mettono uno alla volta fra gli altri, dal piu' alto. E la cima di una colonna, che la
    lettura da' troppo presto, va dopo il testo che continua."""
    blocchi, zone = pagina_mineru.get("blocks", []), collections.defaultdict(list)
    for (i, _), z in foglie_di(pagina_mineru).items():
        zone[i].append(z["bbox"])
    dove = [None if b["type"] in {*DROP_TYPES, "aside_text", "page_footnote"} or not zone[i] else unione(zone[i]) for i, b in enumerate(blocchi)]
    disegni = sorted((i for i, b in enumerate(blocchi) if b["type"] in ("image", "chart", "table") and dove[i]), key=lambda i: dove[i][1])
    out = [i for i in range(len(blocchi)) if i not in disegni]
    for i in disegni:
        out.insert(posto_in_ordine(dove[i], [dove[j] for j in out], sum(j < i for j in out)), i)
    if (x := colonna_in_anticipo(pagina_mineru)) and x[2]:
        fondo, cima, _ = x
        out = [i for i in out if i not in cima]
        out[out.index(fondo) + 1:out.index(fondo) + 1] = cima
    return out


def didascalie_a_posto(pagina_mineru: dict, pagina, caratteri) -> None:
    """Rimette a posto, nella lettura, le didascalie delle figure. Il solo nome, «FIGURE 5», che la lettura ha attaccato a una tabella va in testa alla
    didascalia che gli sta subito sotto. Una didascalia intera va al disegno a cui sta attaccata, e cosi' la lettera di un pannello, se la tabella ha
    gia' la sua: se no la tabella puo' essere quella figura. La prima riga di una didascalia, che la lettura ha perso, si riprende dal PDF: porta il
    nome, spesso da solo, e sta attaccata sopra quella che non ne ha uno; una riga che ne ha un'altra sopra, o che la lettura ha gia', e' un rimando. Se la
    lettura ha perso il solo nome, si riprende lui. Un nome dato a lettere staccate, anche di una tabella, si scrive di seguito. pagina() da' la pagina del PDF, e caratteri() la pagina di verifica.py. Le
    altre zone tengono il loro numero."""
    for z in foglie_di(pagina_mineru).values():
        c = z["blocco"].get("content")
        primo = c[0] if isinstance(c, list) and c else z["blocco"]
        if isinstance(testo := primo.get("content"), str) and nome_a_lettere_staccate(testo):
            pg, r = caratteri(), z["bbox"]
            primo["content"] = nome_di_seguito(testo, _scritto_largo(pg, [n for n in range(len(pg.ch)) if pg.ch[n].strip() and r[0] - NELLA_ZONA <= pg.cx[n] <= r[2] + NELLA_ZONA and r[1] - NELLA_ZONA <= pg.cy[n] <= r[3] + NELLA_ZONA]))
    blocchi = [b for b in pagina_mineru.get("blocks", []) if isinstance(b.get("content"), list)]
    disegni = [b for b in blocchi if b["type"] in ("image", "chart") and any(x["type"].endswith("_body") for x in b["content"])]

    def parti(b: dict, *fini: str) -> list[dict]:
        return [x for x in b["content"] if x["type"].endswith(fini or ("_caption", "_footnote")) and x.get("bbox")]

    def corpo(b: dict) -> list[float]:
        return parti(b, "_body")[0]["bbox"]

    def senza_numero(b: dict) -> bool:
        return not any(numero_di_figura(testo_di(x.get("content"))) for x in parti(b))

    def in_testa(x: dict, nome: str, r) -> None:
        """Il nome entra in testa a quella didascalia, che prende anche il suo posto."""
        x["content"] = [{"type": "text", "content": nome + " "}, *(x["content"] if isinstance(x["content"], list) else [{"type": "text", "content": x["content"]}])]
        x["bbox"] = unione([r, x["bbox"]])
        x["type"] = x["type"].replace("_footnote", "_caption")
    for tabella in [b for b in blocchi if b["type"] == "table" and disegni]:
        sua = ha_la_sua(tabella, pagina_mineru)
        for x in parti(tabella):
            testo, r, altre = testo_di(x.get("content")).strip(), x["bbox"], [z for z in foglie_di(pagina_mineru).values() if z["blocco"] is not x]
            zone, testi = [z["bbox"] for z in altre], [z["bbox"] for z in altre if z["tipo"] == "text"]
            if NOME_SOLO.fullmatch(testo) and (sotto := next((y for b in disegni if senza_numero(b) for y in parti(b) if continua(y["bbox"], r)), None)):
                in_testa(sotto, testo, r)
            elif sua and (suoi := [b for b in disegni if numero_di_figura(testo) and senza_numero(b) and attaccata(r, corpo(b), zone, testi) or e_un_pannello(testo) and distanza(r, corpo(b)) <= VICINO]):
                b = min(suoi, key=lambda b: distanza(r, corpo(b)))
                b["content"].append(dict(x, type=b["type"] + "_caption"))
            else:
                continue
            x.update(type="spostata", content="", bbox=None)
    # quelle senza un nome: attaccate a un disegno dalla lettura, o date come testo accanto
    senza = [b for b in disegni if senza_numero(b)]
    sole = [x for x in (*(x for b in senza for x in parti(b)), *(b for b in blocchi if b["type"] == "text" and any(attaccata(b["bbox"], corpo(d), (), ()) for d in senza)))
            if (testo := testo_di(x["content"]).strip()) and not e_un_pannello(testo) and not numero_di_figura(testo)]
    if not sole or pagina().get_rotation() or not re.search(_FIGURA, re.sub(r"\s", "", pagina().get_textpage().get_text_bounded()), re.I):
        return
    pg, zone = caratteri(), [z["bbox"] for z in foglie_di(pagina_mineru).values()]
    for x in sole:
        r = x["bbox"]
        qui = [n for n in range(len(pg.ch)) if pg.ch[n].strip() and r[0] - SI_TOCCANO <= pg.cx[n] <= r[2] + SI_TOCCANO and abs(pg.cy[n] - r[1]) <= VICINO]
        righe = sorted(((unione([pg.x0[n], pg.cy[n] - pg.alt[n] / 2, pg.x1[n], pg.cy[n] + pg.alt[n] / 2] for n in riga), riga) for riga in righe_di(pg, qui)), key=lambda y: y[0][1])
        letta = re.sub(r"[\W_]", "", testo_di(x["content"])).lower()
        for (a, riga), (b, _) in zip(righe, righe[1:]):
            testo = testo_della_riga(pg, riga)
            if any(parte_dentro(q, r) > 0.5 for q, _ in righe if q[1] < a[1]) or not NOME_SOLO.fullmatch(testo) and re.sub(r"[\W_]", "", testo).lower() in letta:
                continue
            if figura_annunciata(testo) and not testo.endswith("-") and parte_dentro(b, r) > 0.5 and abs(a[0] - b[0]) <= STRETTA and b[1] - a[3] <= a[3] - a[1] \
                    and not any(z is not r and parte_dentro(a, z) > 0.5 for z in zone):
                fine = _in_testa(testo).end()
                fine += len(re.match(r"\W*", testo[fine:])[0])
                resto = re.sub(r"[\W_]", "", testo[fine:]).lower()
                in_testa(x, testo[:fine].strip() if resto and letta.startswith(resto) else testo, a)
                break


# ---------------------------------------------------------------- cio' che la pagina disegna

# un oggetto del PDF: che cosa e' («immagine», «sfumatura», «tracciato»), se riempie il suo posto o e' solo una linea, se ha un contorno disegnato, il
# riquadro, e per saperne altro la sua maniglia, la matrice che lo porta nella pagina, e la finestra da cui il modulo che lo contiene lo lascia vedere
Oggetto = collections.namedtuple("Oggetto", "tipo pieno contorno riquadro maniglia matrice finestra")


def _nella_pagina(pagina, m, punti) -> list[float]:
    """Il riquadro dei punti, portati dalla matrice nella pagina e poi in frazioni della pagina come si vede, ritagliata e girata."""
    import pypdfium2.raw as raw
    GRANDE = 100000
    xs, ys, a, b = [], [], ctypes.c_int(), ctypes.c_int()
    for x, y in punti:
        raw.FPDF_PageToDevice(pagina, 0, 0, GRANDE, GRANDE, 0, x * m[0] + y * m[2] + m[4], x * m[1] + y * m[3] + m[5], ctypes.byref(a), ctypes.byref(b))
        xs.append(a.value / GRANDE)
        ys.append(b.value / GRANDE)
    return [max(0.0, min(xs)), max(0.0, min(ys)), min(1.0, max(xs)), min(1.0, max(ys))]


def _per(x, sopra) -> tuple:
    """Le due matrici una dopo l'altra: quella di un oggetto, e quella di cio' che lo contiene."""
    return (x.a * sopra[0] + x.b * sopra[2], x.a * sopra[1] + x.b * sopra[3], x.c * sopra[0] + x.d * sopra[2],
            x.c * sopra[1] + x.d * sopra[3], x.e * sopra[0] + x.f * sopra[2] + sopra[4], x.e * sopra[1] + x.f * sopra[3] + sopra[5])


def _oggetti(pagina):
    """Le immagini, i tracciati e le sfumature della pagina, anche dentro i moduli (Form XObject). La posizione di un oggetto dentro un
    modulo e' quella che gli da' il modulo, e vuole la matrice di ognuno di quelli che lo contengono."""
    import pypdfium2.raw as raw
    TIPI = {raw.FPDF_PAGEOBJ_IMAGE: "immagine", raw.FPDF_PAGEOBJ_SHADING: "sfumatura", raw.FPDF_PAGEOBJ_PATH: "tracciato"}
    come, tratto = ctypes.c_int(), ctypes.c_int()

    def visita(quanti: int, prendi, sopra, finestra):
        for k in range(quanti):
            o = prendi(k)
            tipo = raw.FPDFPageObj_GetType(o)
            if tipo == raw.FPDF_PAGEOBJ_FORM:
                x = raw.FS_MATRIX()
                raw.FPDFPageObj_GetMatrix(o, ctypes.byref(x))
                m = _per(x, sopra)
                yield from visita(raw.FPDFFormObj_CountObjects(o), lambda j, o=o: raw.FPDFFormObj_GetObject(o, j), m, _ritagliato(pagina, o, sopra, finestra))
            elif tipo in TIPI:
                lati = [ctypes.c_float() for _ in range(4)]
                if raw.FPDFPageObj_GetBounds(o, *map(ctypes.byref, lati)):
                    sx, giu, dx, su = (v.value for v in lati)
                    traccia = tipo == raw.FPDF_PAGEOBJ_PATH and raw.FPDFPath_GetDrawMode(o, ctypes.byref(come), ctypes.byref(tratto))
                    yield Oggetto(TIPI[tipo], tipo != raw.FPDF_PAGEOBJ_PATH or bool(traccia and come.value), bool(traccia and tratto.value), _nella_pagina(pagina, sopra, [(sx, giu), (sx, su), (dx, giu), (dx, su)]), o, sopra, finestra)
    yield from visita(raw.FPDFPage_CountObjects(pagina), lambda k: raw.FPDFPage_GetObject(pagina, k), (1, 0, 0, 1, 0, 0), [0.0, 0.0, 1.0, 1.0])


def _punti(quanti: int, segmento):
    """I punti dei segmenti di un tracciato, ognuno con il suo tipo, uno per volta: un tracciato ne puo' avere migliaia."""
    import pypdfium2.raw as raw
    x, y = ctypes.c_float(), ctypes.c_float()
    for k in range(quanti):
        s = segmento(k)
        if raw.FPDFPathSegment_GetPoint(s, ctypes.byref(x), ctypes.byref(y)):
            yield x.value, y.value, raw.FPDFPathSegment_GetType(s)


def _ritagliato(pagina, maniglia, matrice, r) -> list[float]:
    """Cio' che di quel riquadro lascia vedere il ritaglio che il PDF da' a un oggetto."""
    import pypdfium2.raw as raw
    c = raw.FPDFPageObj_GetClipPath(maniglia)
    for i in range(max(0, raw.FPDFClipPath_CountPaths(c)) if c else 0):
        if punti := [(x, y) for x, y, _ in _punti(raw.FPDFClipPath_CountPathSegments(c, i), lambda k, i=i: raw.FPDFClipPath_GetPathSegment(c, i, k))]:
            r = _incrocio(r, _nella_pagina(pagina, matrice, punti))
    return r


def _che_si_vede(pagina, o: Oggetto) -> list[float]:
    """Il riquadro di cio' che di un oggetto si vede: il PDF lo puo' ritagliare, da solo o con il modulo che lo contiene, e il disegno del resto non c'e'."""
    return _ritagliato(pagina, o.maniglia, o.matrice, _incrocio(o.riquadro, o.finestra))


def _tratti_dritti(pagina, o: Oggetto) -> int | None:
    """Di quanti segmenti orizzontali o verticali e' fatto un tracciato; None se ha una curva o un lato obliquo, o se e' altro."""
    import pypdfium2.raw as raw
    if o.tipo != "tracciato":
        return None
    x = raw.FS_MATRIX()
    raw.FPDFPageObj_GetMatrix(o.maniglia, ctypes.byref(x))
    m, prima, quanti = _per(x, o.matrice), None, 0
    for px, py, tipo in _punti(raw.FPDFPath_CountSegments(o.maniglia), lambda k: raw.FPDFPath_GetPathSegment(o.maniglia, k)):
        qui = _nella_pagina(pagina, m, [(px, py)])[:2]
        if tipo == raw.FPDF_SEGMENT_BEZIERTO or tipo == raw.FPDF_SEGMENT_LINETO and min(abs(qui[0] - prima[0]), abs(qui[1] - prima[1])) > 0.001:
            return None
        quanti += tipo == raw.FPDF_SEGMENT_LINETO
        prima = qui
    return quanti


def _pezzi_di(pagina, o: Oggetto):
    """I pezzi staccati di un tracciato, uno per volta: di ognuno il riquadro, e se torna dove comincia."""
    import pypdfium2.raw as raw
    x = raw.FS_MATRIX()
    raw.FPDFPageObj_GetMatrix(o.maniglia, ctypes.byref(x))
    m, pezzo = _per(x, o.matrice), []
    for px, py, tipo in (*_punti(raw.FPDFPath_CountSegments(o.maniglia), lambda k: raw.FPDFPath_GetPathSegment(o.maniglia, k)), (0, 0, raw.FPDF_SEGMENT_MOVETO)):
        if tipo == raw.FPDF_SEGMENT_MOVETO and pezzo:
            capi = _nella_pagina(pagina, m, [pezzo[0], pezzo[-1]])
            yield _nella_pagina(pagina, m, pezzo), max(capi[2] - capi[0], capi[3] - capi[1]) < 0.0005
            pezzo = []
        pezzo.append((px, py))


def nelle_fasce(r) -> bool:
    """Se il riquadro sta tutto in una fascia di testa, di piede o di lato."""
    return r[3] <= TESTA or r[1] >= PIEDE or r[2] <= LATO or r[0] >= 1 - LATO


def al_bordo(r) -> bool:
    """Se il riquadro arriva al bordo del foglio: cio' che lo tocca e' della pagina, e non una figura."""
    return r[0] <= BORDO or r[1] <= BORDO or r[2] >= 1 - BORDO or r[3] >= 1 - BORDO


class Foglio:
    """Cio' che una pagina disegna, oltre ai caratteri. caratteri() da' la pagina di verifica.py, con i caratteri del PDF e il loro
    posto: leggerla costa piu' di tutto il resto, e una pagina senza disegni non la vuole."""

    def __init__(self, pagina, caratteri):
        self.pagina, self._caratteri, self._contrasti, self._testi, self._scritto = pagina, caratteri, None, None, None
        self.oggetti = [o for o in _oggetti(pagina) if not nelle_fasce(o.riquadro)]
        self.immagini = [r for r in (_che_si_vede(pagina, o) for o in self.oggetti if o.tipo == "immagine") if 0 < area(r) < PAGINA_INTERA]
        self.disegnata = self._ha_un_disegno()

    def _ha_un_disegno(self) -> bool:
        """Se la pagina puo' portare un disegno: una che ha solo caratteri, filetti e pochi segni minuti non si guarda. Un disegno e' anche fatto di molti
        segni minuti, tanti di piu' quanto piu' sono piccoli, di molti tratti dritti nei due versi - la linea delle frazioni va in un verso solo -, o di due
        assi che si toccano."""
        spessi = [o.riquadro for o in self.oggetti if o.tipo == "immagine" or min(o.riquadro[2] - o.riquadro[0], o.riquadro[3] - o.riquadro[1]) > 0.003]
        larghi, alti = [o.riquadro for o in self.oggetti if o.riquadro[2] - o.riquadro[0] > 0.01], [o.riquadro for o in self.oggetti if o.riquadro[3] - o.riquadro[1] > 0.01]
        minuti = sum(max(o.riquadro[2] - o.riquadro[0], o.riquadro[3] - o.riquadro[1]) <= 0.005 for o in self.oggetti)
        return (len(spessi) >= 30 or minuti >= 300 or any(r[2] - r[0] >= LARGO or r[3] - r[1] >= ALTO for r in spessi) or min(len(larghi), len(alti)) > POCHI_TRATTI
                or any(distanza(x, y) <= NELLA_ZONA for x in larghi if x[2] - x[0] >= INTERO[0] for y in alti if y[3] - y[1] >= INTERO[1]))

    @functools.cached_property
    def pg(self):
        """I caratteri della pagina, dove si vedono: di una pagina girata verifica.py ne da' il posto nel foglio com'e' scritto, e qui si gira."""
        pg = self._caratteri()
        if not self.pagina.get_rotation():
            return pg
        # la scatola di una lettera e' stretta: con un punto intorno ne copre anche l'alone
        rr = [self._scatola(pg.numero[n], 1) for n in range(len(pg.ch))]
        return types.SimpleNamespace(ch=pg.ch, numero=pg.numero, originale=pg.originale, font=pg.font, taglia=pg.taglia, dritto=[True] * len(pg.ch), inchiostro={}, x0=[r[0] for r in rr], x1=[r[2] for r in rr],
                                     cx=[(r[0] + r[2]) / 2 for r in rr], cy=[(r[1] + r[3]) / 2 for r in rr], alt=[r[3] - r[1] for r in rr])

    def _scatola(self, numero: int, intorno: float = 0) -> list[float]:
        """Dove si vede l'inchiostro di un carattere, che si da' con il numero che ha per la libreria, con tanti punti intorno."""
        if self._scritto is None:
            self._scritto = self.pagina.get_textpage()
        sx, giu, dx, su = self._scritto.get_charbox(numero)
        return _nella_pagina(self.pagina, (1, 0, 0, 1, 0, 0), [(sx - intorno, giu - intorno), (dx + intorno, su + intorno)])

    def testi(self, pagina_mineru: dict) -> "Testi":
        """I testi della pagina, com'e' stata letta: li chiedono in piu' d'uno, e si dividono una volta."""
        if self._testi is None or self._testi[0] is not pagina_mineru:
            self._testi = pagina_mineru, Testi(self, pagina_mineru)
        return self._testi[1]

    @functools.cached_property
    def scritte(self) -> list[int]:
        """I caratteri della pagina, senza gli spazi e senza una filigrana: scritta di traverso, molto piu' grande del testo, la attraversa tutta, e non
        e' ne' un'etichetta ne' un testo da proteggere."""
        pg = self.pg
        dritti = sorted(pg.taglia[n] for n in range(len(pg.ch)) if pg.ch[n].strip() and pg.dritto[n])
        enorme = max(FILIGRANA[0], FILIGRANA[1] * dritti[len(dritti) // 2]) if dritti else FILIGRANA[0]
        return [n for n in range(len(pg.ch)) if pg.ch[n].strip() and (pg.dritto[n] or pg.taglia[n] < enorme)]

    @functools.cached_property
    def _per_altezza(self) -> tuple[list[float], list[int]]:
        """I caratteri, dall'alto in basso: le loro altezze, e i loro numeri."""
        pg = self.pg
        ordine = sorted(self.scritte, key=lambda n: pg.cy[n])
        return [pg.cy[n] for n in ordine], ordine

    def caratteri_in(self, r) -> list[int]:
        """I caratteri del PDF che stanno nel riquadro, senza gli spazi."""
        (alti, ordine), cx = self._per_altezza, self.pg.cx
        return sorted(n for n in ordine[bisect.bisect_left(alti, r[1]):bisect.bisect_right(alti, r[3])] if r[0] <= cx[n] <= r[2])

    @functools.cached_property
    def _di(self) -> list[tuple[str, int]]:
        """Di ogni carattere il font, senza il prefisso con cui il PDF dice che ne ha una parte, e la grandezza in mezzi punti."""
        return [(re.sub(r"^[A-Z]{6}\+", "", f), round(2 * t)) for f, t in zip(self.pg.font, self.pg.taglia)]

    def carattere_di(self, quali) -> tuple[str, int] | None:
        """Il font e la grandezza di piu' della meta' di quei caratteri."""
        (di, quante), = collections.Counter(self._di[n] for n in quali).most_common(1) or [(None, 0)]
        return di if quante > len(quali) / 2 else None

    @functools.cached_property
    def scritti(self) -> list[dict]:
        """Gli scritti della pagina, ognuno intero: le righe dello stesso carattere una sotto l'altra, come quelle di un'etichetta o di un
        capoverso; una scritta di traverso da sola. Di ognuno il riquadro, i riquadri delle righe, i caratteri con i loro centri, e quante parole
        dice."""
        pg, out, vivi = self.pg, [], []
        for riga in sorted(righe_di(pg, self.scritte), key=lambda riga: pg.cy[riga[0]] - pg.alt[riga[0]] / 2):
            r, di = unione([pg.x0[n], pg.cy[n] - pg.alt[n] / 2, pg.x1[n], pg.cy[n] + pg.alt[n] / 2] for n in riga), self.carattere_di(riga)
            vivi = [s for s in vivi if s["righe"][-1][3] >= r[1] - VICINO]   # gli altri sono finiti piu' in alto
            sopra = None if not pg.dritto[riga[0]] else next((s for s in vivi if uguali(s["carattere"], di) and min(s["righe"][-1][2], r[2]) > max(s["righe"][-1][0], r[0])
                          and -0.5 * (r[3] - r[1]) <= r[1] - s["righe"][-1][3] <= 0.5 * (r[3] - r[1])), None)
            if not sopra:
                out.append(sopra := {"carattere": di, "righe": [], "quali": [], "punti": [], "parole": 0})
                vivi += [sopra] * pg.dritto[riga[0]]
            sopra["righe"].append(r)
            sopra["quali"] += riga
            sopra["punti"] += [(pg.cx[n], pg.cy[n]) for n in riga]
            sopra["parole"] += parole_scritte(pg, riga)
        for s in out:
            s["riquadro"] = unione(s["righe"])
        return out

    def c_e_disegno(self, r, filetti: bool = True) -> bool:
        """Se in quel riquadro la pagina disegna qualcosa che si vede, oltre ai caratteri, e ai filetti se cosi' si chiede."""
        H, W = self.contrasti()[0].shape
        return any(bool(m[int(r[1] * H):int(r[3] * H) + 1, int(r[0] * W):int(r[2] * W) + 1].any()) for m in self.contrasti()[:1 + filetti])

    def e_disegnata_qui(self, r) -> bool:
        """Se la zona sta in un'immagine del PDF piu' grande di lei, e non porta caratteri: cio' che la lettura vi ha preso e' parte
        dell'immagine. Una zona e' piu' larga del suo testo, e da un'immagine di cui e' la prima riga sporge di poco."""
        return any(parte_dentro(r, _stretto(im, -STRETTA)) >= 0.9 and area(im) > 2 * area(r) for im in self.immagini) and not any(self.pg.ch[n].isalnum() for n in self.caratteri_in(r))

    @functools.cached_property
    def pieni(self) -> list[list[float]]:
        """Il riquadro di cio' che si vede delle immagini, delle sfumature e dei tracciati pieni, dai piu' grandi: sono i fondi e le tinte
        di un disegno. Non vi sta cio' che arriva al bordo del foglio, o e' grande come la pagina."""
        visti = (_che_si_vede(self.pagina, o) for o in self.oggetti if o.pieno)
        return sorted((r for r in visti if 0 < area(r) < PAGINA_INTERA and not al_bordo(r)), key=area, reverse=True)

    def linee_di(self, corpi) -> list[list[float]]:
        """Le linee dritte che escono da un disegno. Una linea lunga puo' essere della pagina, come quella che una rivista mette sopra ogni figura: del
        disegno e' quella che gli sta dentro per piu' di meta'. Si guardano una per una, perche' la cornice di un grafico puo' starle accanto."""
        out = []
        for o in self.oggetti:
            q = o.riquadro
            if o.tipo == "tracciato" and min(q[2] - q[0], q[3] - q[1]) <= 0.003 and any(comune(q, c) and parte_dentro(q, c) < 1 for c in corpi):
                q = _che_si_vede(self.pagina, o)
                out += [q] * any(parte_dentro(q, c) > 0.5 for c in corpi)
        return out

    def intero(self, r, prende) -> list[float]:
        """Il contorno di un disegno di cui si vede un pezzo, dagli oggetti pieni che lo compongono: il fondo su cui sta, e cio' che lo
        tocca, finche' non prende altro. Una tinta chiara non fa contrasto, e i soli tratti di un'illustrazione ne sono i frammenti."""
        cambia = True
        while cambia:
            cambia = False
            for x in self.pieni:
                if distanza(x, r) <= NELLA_ZONA and parte_dentro(x, r) < 0.99 and not prende(unione([r, x])):
                    r, cambia = unione([r, x]), True
        return r

    def scritta_sopra(self, r) -> bool:
        """Se una riga e' scritta sopra un disegno: per meta' almeno, sotto di lei c'e' un oggetto pieno."""
        punti = [(r[0] + (r[2] - r[0]) * (k + 0.5) / 20, (r[1] + r[3]) / 2) for k in range(20)]
        return sum(any(o[0] <= x <= o[2] and o[1] <= y <= o[3] for o in self.pieni) for x, y in punti) >= 10

    def pochi_tratti(self, r, coperti) -> bool:
        """Se li' il PDF disegna solo pochi tratti orizzontali e verticali, comunque siano lunghi: un filetto sotto un titolo, un angolo, il
        pezzo di un fondo. Cio' che sta in una zona gia' coperta, come la linea di una frazione, non conta. Di cio' che e' disegnato in
        un'immagine del PDF, o in un modo che gli oggetti non dicono, non si sa."""
        quanti, visti = 0, 0
        for o in self.oggetti:
            # una linea conta anche dove il disegno ne prende un pezzo; di cio' che e' pieno un pezzo solo puo' essere il fondo
            if comune(o.riquadro, r) <= 0 or parte_dentro(_che_si_vede(self.pagina, o), r) < (0.5 if o.pieno else 0.1) \
                    and not (o.tipo == "immagine" and parte_dentro(r, o.riquadro) >= 0.5) or any(parte_dentro(o.riquadro, z) >= 0.9 for z in coperti):
                continue
            n = _tratti_dritti(self.pagina, o)
            if n is None:
                return False
            quanti, visti = quanti + n, visti + 1
        return quanti <= POCHI_TRATTI and (visti > 0 or not e_grande(r))

    def con_il_margine(self, r) -> list[float]:
        """Il riquadro come si ritaglia: con un poco di margine, dentro la pagina, che si ferma prima di un carattere che sta fuori."""
        m, pg = [max(0.0, r[0] - MARGINE), max(0.0, r[1] - MARGINE), min(1.0, r[2] + MARGINE), min(1.0, r[3] + MARGINE)], self.pg
        for n in self.scritte:
            x, (y, alto) = pg.cx[n], pg.inchiostro.get(n, (pg.cy[n], pg.alt[n]))
            c = [pg.x0[n], y - alto / 2, pg.x1[n], y + alto / 2]
            if r[0] <= x <= r[2] and r[1] <= y <= r[3] or not (c[0] < m[2] and m[0] < c[2] and c[1] < m[3] and m[1] < c[3]):
                continue
            if y < r[1]:
                m[1] = min(r[1], c[3])
            elif y > r[3]:
                m[3] = max(r[3], c[1])
            elif x < r[0]:
                m[0] = min(r[0], c[2])
            else:
                m[2] = max(r[2], c[0])
        return m

    def contrasti(self):
        """La pagina disegnata, vero dove il colore cambia: un fondo uniforme non conta, il suo bordo si'. I caratteri del PDF ne sono
        tolti; i filetti e i lati delle cornici stanno a parte. (i tratti, i filetti)"""
        if self._contrasti is None:
            import numpy as np
            from PIL import ImageChops
            r, g, b = self.pagina.render(scale=SCALA).to_pil().convert("RGB").split()
            a = np.asarray(ImageChops.darker(ImageChops.darker(r, g), b)).astype(np.int16)   # un giallo chiaro sul bianco si vede
            m = np.zeros(a.shape, bool)
            for salti, x in ((np.abs(np.diff(a, axis=1)) > CONTRASTO, m), (np.abs(np.diff(a, axis=0)).T > CONTRASTO, m.T)):
                x[:, 1:] |= salti
                x[:, :-1] |= salti
            pg = self.pg
            for n in range(len(pg.ch)):
                if pg.ch[n].strip():
                    y, alto = pg.inchiostro.get(n, (pg.cy[n], pg.alt[n]))
                    _togli(m, [pg.x0[n], y - alto / 2, pg.x1[n], y + alto / 2], 1)
            filetti = np.zeros(m.shape, bool)
            for x, y in ((m, filetti), (m.T, filetti.T)):
                lunghi = _file(x, int(FILETTO * x.shape[1]))
                y |= lunghi & ~_file(np.ascontiguousarray(lunghi.T), SOTTILE).T
            self._contrasti = m & ~filetti, filetti
        return self._contrasti

    def isole(self, coperti, salto: int = 2, filetti: bool = False) -> list[dict]:
        """I gruppi di tratti, o di filetti, che nessuno dei riquadri copre, ognuno con il suo riquadro e quante celle riempie: due
        tratti stanno insieme se il vuoto fra loro e' di poche celle."""
        import numpy as np
        m = self.contrasti()[filetti].copy()
        for r in coperti:
            _togli(m, r, 4)
        H, W = (x // CELLA * CELLA for x in m.shape)
        piene = m[:H, :W].reshape(H // CELLA, CELLA, W // CELLA, CELLA).any(axis=(1, 3))
        larghe = piene.copy()
        for _ in range(salto):
            for x in (larghe, larghe.T):
                y = x.copy()
                x[1:] |= y[:-1]
                x[:-1] |= y[1:]
        padre: list[int] = []

        def capo(n: int) -> int:
            while padre[n] != n:
                padre[n] = padre[padre[n]]
                n = padre[n]
            return n
        file, sopra = [], []
        for y, riga in enumerate(larghe):
            bordi = np.flatnonzero(np.diff(np.concatenate(([0], riga.astype(np.int8), [0])))).tolist()
            qui = []
            for x0, x1 in zip(bordi[::2], bordi[1::2]):
                n = len(padre)
                padre.append(n)
                for a, b, k in sopra:
                    if x0 < b and a < x1:
                        padre[capo(k)] = capo(n)
                qui.append((x0, x1, n))
                file.append((y, x0, x1, n))
            sopra = qui
        di: dict[int, list] = {}
        for y, x0, x1, n in file:
            colonne = np.flatnonzero(piene[y, x0:x1])
            if len(colonne):
                v = di.setdefault(capo(n), [x1, y, 0, 0, 0])
                v[0], v[2] = min(v[0], x0 + int(colonne[0])), max(v[2], x0 + int(colonne[-1]) + 1)
                v[3], v[4] = y + 1, v[4] + len(colonne)
        largo, alto = m.shape[1] / CELLA, m.shape[0] / CELLA
        return [{"bbox": [x0 / largo, y0 / alto, x1 / largo, y1 / alto], "celle": n} for x0, y0, x1, y1, n in di.values()]

    def aspetto(self, r) -> list[float]:
        """Quanto tratto c'e' in ogni casella di una griglia di 8 per 8 sopra il riquadro: due disegni uguali l'hanno uguale."""
        m, _ = self.contrasti()
        (H, W), lati = m.shape, range(8)
        y, x = [int((r[1] + (r[3] - r[1]) * k / 8) * H) for k in range(9)], [int((r[0] + (r[2] - r[0]) * k / 8) * W) for k in range(9)]
        return [round(float(m[y[a]:y[a + 1] + 1, x[b]:x[b + 1] + 1].mean()), 2) for a in lati for b in lati]


def _togli(m, r, margine: int) -> None:
    H, W = m.shape
    m[max(0, int(r[1] * H) - margine):max(0, int(r[3] * H) + margine + 1), max(0, int(r[0] * W) - margine):max(0, int(r[2] * W) + margine + 1)] = False


def _file(m, lunga: int):
    """I punti che stanno in una fila orizzontale piena, lunga almeno tanto."""
    import numpy as np
    H, W = m.shape
    orli = np.diff(np.pad(m, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    (y, da), (_, a) = np.nonzero(orli == 1), np.nonzero(orli == -1)
    buone = a - da >= lunga
    salti = np.zeros((H, W + 1), np.int8)
    salti[y[buone], da[buone]] = 1
    salti[y[buone], a[buone]] -= 1
    return np.cumsum(salti, axis=1, dtype=np.int8)[:, :W] > 0


# ---------------------------------------------------------------- i testi della pagina, e di chi sono

def quante_righe(pg, quali) -> int:
    """Su quante righe, una sotto l'altra, stanno dei caratteri: due tratti alla stessa altezza sono una riga sola."""
    alte = sorted(pg.cy[r[0]] for r in righe_di(pg, quali))
    return sum(b - a > NELLA_ZONA for a, b in zip([-1.0, *alte], alte))


def righe_di(pg, quali) -> list[list[int]]:
    """I caratteri, riga per riga, da sinistra a destra; un vuoto divide una riga in due. Una scritta di traverso si segue nel suo verso, lettera
    dopo lettera, nell'ordine in cui il PDF le scrive: due che stanno una accanto all'altra sono due."""
    alte, out, prima = [], [], None
    for n in sorted(n for n in quali if pg.ch[n].strip() and not pg.dritto[n]):
        qui = [pg.x0[n], pg.cy[n] - pg.alt[n] / 2, pg.x1[n], pg.cy[n] + pg.alt[n] / 2]
        if prima is None or distanza(prima, qui) >= max(VUOTO / 2, 1.5 * (qui[2] - qui[0]), 1.5 * (qui[3] - qui[1])):   # uno spazio e' meno di una lettera
            out.append([])
        out[-1].append(n)
        prima = qui
    for n in sorted((n for n in quali if pg.ch[n].strip() and pg.dritto[n]), key=lambda n: pg.cy[n]):
        if alte and pg.cy[n] - pg.cy[alte[-1][0]] < 0.006:
            alte[-1].append(n)
        else:
            alte.append([n])
    for riga in alte:
        prima = None
        for n in sorted(riga, key=lambda n: pg.x0[n]):
            if prima is None or pg.x0[n] - pg.x1[prima] >= VUOTO:
                out.append([])
            out[-1].append(n)
            prima = n
    return out


def _scritto(pg, quali: list[int], vuoto: float = 1.0) -> str:
    """Cio' che dicono quei caratteri, uno dopo l'altro, con gli spazi che il PDF scrive, e uno dove il vuoto fra due e' piu' largo di tanto."""
    return "".join((" " if prima is not None and (pg.x0[n] - pg.x1[prima] > vuoto or any(pg.ch[k].isspace() for k in range(prima + 1, n))) else "") + pg.ch[n] for prima, n in zip([None, *quali], quali))


def _scritto_largo(pg, quali: list[int]) -> str:
    """Come _scritto, dove una riga comincia con un nome a lettere larghe: fra le sue lettere, e fra le cifre del suo numero, il vuoto e' sempre lo stesso, e non e' uno spazio
    nemmeno se il PDF ne scrive uno, «F I G U R E 2 . 1»."""
    vuoti = [pg.x0[b] - pg.x1[a] for a, b in zip(quali, quali[1:])]
    largo = sum(sorted(vuoti[:4])[1:3]) / 2 if len(vuoti) > 3 else 0.0
    return "".join(pg.ch[n] for n in quali[:1]) + "".join(
        pg.ch[b] if largo > 0.001 and abs(v - largo) <= 0.15 * largo else _scritto(pg, [a, b])[len(pg.ch[a]):] for a, b, v in zip(quali, quali[1:], vuoti))


def testo_della_riga(pg, riga: list[int]) -> str:
    """Cio' che dicono i caratteri di una riga del PDF, con gli spazi: quelli che scrive, e un vuoto. Il vuoto fra le lettere di un nome stampato largo non
    lo e'."""
    return nome_di_seguito(_scritto(pg, riga, 0.0022), _scritto_largo(pg, riga))


def parole_scritte(pg, quali) -> int:
    """Quante parole di almeno due lettere dicono quei caratteri del PDF: due parole di una riga le divide un vuoto, di una scritta di traverso
    uno spazio."""
    parole = []
    for riga in righe_di(pg, quali):
        for prima, n in zip([None, *riga], riga):
            if prima is None or (pg.x0[n] - pg.x1[prima] > 0.0022 if pg.dritto[n] else any(pg.ch[k].isspace() for k in range(prima + 1, n))):
                parole.append("")
            parole[-1] += pg.ch[n]
    return sum(sum(c.isalpha() for c in x) > 1 for x in parole)


def uguali(a: tuple[str, int] | None, b: tuple[str, int] | None) -> bool:
    """Se due scritte hanno lo stesso carattere, e la stessa grandezza a meno di mezzo punto; di una che non si sa, no."""
    return a is not None and b is not None and a[0] == b[0] and abs(a[1] - b[1]) <= 1


class Testi:
    """I testi di una pagina, quelli della lettura e quelli del PDF che la lettura non ha messo in nessuna zona, divisi fra cio' che e'
    della pagina e cio' che puo' stare in un disegno. I riquadri delle zone sono stretti di poco.

    altrui     le zone della pagina: un contorno si ferma prima
    intere     le tabelle senza un numero e le formule: un contorno le prende intere, o per niente
    scritte    i testi brevi che possono stare in un disegno
    titoli     quelli di loro che la lettura ha dato a se' e possono essere un titolo della pagina: restano sempre nel testo
    disegnate  i testi che la lettura ha preso dentro un'immagine del PDF, e che non hanno caratteri
    disegni    le zone di testo che sono un disegno
    lettere    quante lettere del PDF ha ogni zona
    parole     quante parole dice ogni zona, secondo la lettura o secondo il PDF
    del_testo  le righe del testo della pagina, comunque la lettura le abbia date
    tenute     le scritte che restano nel testo anche se un'immagine le mostra
    righe      le righe del testo della pagina che la lettura ha saltato: sono della pagina anche loro
    lunghe     le altre righe saltate, troppo lunghe per un'etichetta, e le didascalie
    perse      le didascalie fra loro, che cominciano con il nome di una figura o di una tabella
    brevi      le etichette che la lettura ha saltato"""

    def __init__(self, foglio: Foglio, pagina_mineru: dict):
        pg, self.fg = foglio.pg, foglie_di(pagina_mineru)
        self.testo = {k: testo_di(z["blocco"].get("content")).strip() for k, z in self.fg.items()}
        self.altrui, self.intere, self.scritte, self.disegnate, self.disegni, self.righe, self.lunghe, self.brevi, self.perse = {}, {}, {}, set(), {}, [], [], [], []
        # di ogni zona il carattere, e quello del testo della pagina, che e' dei suoi capoversi
        lettere = {k: [n for n in foglio.caratteri_in(z["bbox"]) if pg.ch[n].isalnum()] for k, z in self.fg.items()}
        self.carattere, self.lettere = {k: foglio.carattere_di(q) for k, q in lettere.items()}, {k: len(q) for k, q in lettere.items()}
        self.corpo = foglio.carattere_di([n for k, z in self.fg.items() if z["tipo"] in ("text", "list", "ref_text") for n in lettere[k]])
        self.parole = {k: max(parole_di(self.testo[k]), parole_scritte(pg, foglio.caratteri_in(z["bbox"]))) for k, z in self.fg.items()}
        # cio' che sta scritto dentro un'immagine del PDF e' dell'immagine; ma se del testo che la lettura vi ha letto la pagina non ha nemmeno
        # la meta' dei caratteri, e' una scansione, e l'immagine e' la pagina. Una tabella e una formula sono scritte con altri segni
        letti = {k: sum(c.isalnum() for c in self.testo[k]) for k, z in self.fg.items() if not e_un_corpo(z) and z["tipo"] not in {*DROP_TYPES, "table", "table_body", "equation"}}
        self.scansione = 2 * sum(min(n, self.lettere[k]) for k, n in letti.items()) < sum(letti.values())
        self.nelle_immagini = {k for k, z in self.fg.items() if not self.scansione and foglio.e_disegnata_qui(z["bbox"])}
        self.del_testo, self.tenute, self._dove = set(), set(), {k: [(pg.cx[n], pg.cy[n]) for n in q] for k, q in lettere.items() if self.parole[k] <= POCHE_PAROLE}
        numerate = {k[0] for k, z in self.fg.items() if z["padre"] == "table" and TAB_RE.match(self.testo[k])}
        for k, z in self.fg.items():
            if e_un_corpo(z):
                continue
            t, tipo, r, quali = self.testo[k], z["tipo"], _stretto(z["bbox"]), lettere[k]
            # cio' che sta sotto una didascalia con il numero, nella sua colonna, la continua, e resta con lei
            seguito = any(j[0] == k[0] and x["bbox"][1] < z["bbox"][1] and numero_di_figura(self.testo[j]) and accanto_in_colonna(z["bbox"], x["bbox"])
                          and not oltre_la_colonna(z["bbox"], x["bbox"], quante_righe(pg, lettere[j])) for j, x in self.fg.items())
            breve = bool(t) and scritta_breve(t) and not numero_di_figura(t) and not seguito and (tipo == "text" or z["padre"] in ("image", "chart"))
            if not e_un_pannello(t) and not numero_di_figura(t) and not seguito and self._del_testo(self.carattere[k], self.parole[k], t):
                self.del_testo.add(k)
            if k in self.nelle_immagini:
                if breve or e_un_pannello(t) or tipo in ("paragraph_title", "equation"):
                    self.disegnate.add(k)
            elif foglio.disegnata and not quali and z["padre"] != "table" and tipo != "equation" and tipo not in DROP_TYPES and e_grande(z["bbox"]) \
                    and area(z["bbox"]) > PER_LETTERA * max(1, sum(c.isalnum() for c in t)):
                self.disegni[k] = z["bbox"]
            elif e_un_pannello(t) or breve and k not in self.del_testo:
                self.scritte[k] = r
            elif (z["padre"] == "table" and k[0] not in numerate or tipo == "equation") and not numero_di_figura(t):
                self.intere[k] = r
            else:
                self.altrui[k] = r
        nelle_zone = {n for x0, y0, x1, y1 in (z["bbox"] for z in self.fg.values()) for n in foglio.caratteri_in([x0 - NELLA_ZONA, y0 - NELLA_ZONA, x1 + NELLA_ZONA, y1 + NELLA_ZONA])}
        for riga in righe_di(pg, [n for n in foglio.caratteri_in([0.0, TESTA, 1.0, PIEDE]) if n not in nelle_zone]):
            t, r = "".join(pg.ch[n] for n in riga), unione([pg.x0[n], pg.cy[n] - pg.alt[n] / 2, pg.x1[n], pg.cy[n] + pg.alt[n] / 2] for n in riga)
            parole = parole_scritte(pg, riga)
            if self._del_testo(foglio.carattere_di(riga), parole, t):
                self.righe.append(r)
            else:
                # una scritta di traverso puo' essere il nome di un asse, e dire piu' parole
                lunga = parole > POCHE_PAROLE or len(t) > RIGA_DI_TESTO if pg.dritto[riga[0]] else len(t) > 2 * RIGA_DI_TESTO
                self.perse += [r] * bool(numero_di_figura(t) or TAB_RE.match(t))
                (self.lunghe if lunga or r in self.perse else self.brevi).append(r)
        self.titoli = {k for k in self.scritte if k[1] is None and self.parole[k] and not e_un_pannello(self.testo[k]) and not self._etichetta(foglio, k)}
        # un indice di una riga lunga e' della riga
        self.brevi = [r for r in self.brevi if not any(comune(r, x) for x in (*self.righe, *self.lunghe))]

    def _etichetta(self, foglio: Foglio, k) -> bool:
        """Se un testo breve dato a se' e' di certo un'etichetta, e non puo' essere un titolo della pagina: e' scritto piu' in piccolo del testo,
        o il disegno ne prende un pezzo, o sta in mezzo a due pezzi sulla stessa riga."""
        r, corpi, dove = self.fg[k]["bbox"], [z["bbox"] for z in self.fg.values() if e_un_corpo(z)], self.dove(k)
        punti = [q for s in foglio.scritti if any(x in s["punti"] for x in dove) for q in s["punti"]] or [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)]
        accanto = [c for c in corpi if c[1] <= (r[1] + r[3]) / 2 <= c[3]]
        return bool(self.carattere[k] and self.corpo and self.carattere[k][1] < self.corpo[1] - 1 or any(c[0] <= x <= c[2] and c[1] <= y <= c[3] for c in corpi for x, y in punti)
                    or any(c[2] <= r[0] + NELLA_ZONA for c in accanto) and any(c[0] >= r[2] - NELLA_ZONA for c in accanto))

    def _del_testo(self, di, parole: int, testo: str) -> bool:
        """Se e' una riga del testo della pagina: ne ha il carattere e la grandezza, e dice piu' di poche parole, o comincia o finisce a
        meta' di una frase."""
        return uguali(self.corpo, di) and (parole > POCHE_PAROLE or parole > 1 and (testo[:1].islower() or testo[-1:] in (",", ";")))

    def dove(self, k) -> list[tuple[float, float]]:
        """Dove stanno le lettere di un testo breve: in un'immagine si legge se ci sono tutte."""
        return self._dove.get(k, [])

    def e_del_disegno(self, foglio: Foglio, k, r) -> bool:
        """Se un testo dato a se' accanto a un disegno e' una sua etichetta, come il titolo di uno dei suoi pannelli: non puo' essere un titolo della pagina,
        e almeno due scritte dentro il disegno hanno il suo carattere."""
        return k[1] is None and k not in self.titoli and self.parole[k] > 0 and sum(
            uguali(s["carattere"], self.carattere[k]) and all(r[0] <= x <= r[2] and r[1] <= y <= r[3] for x, y in s["punti"]) for s in foglio.scritti) > 1

    def mostrati(self, riquadri) -> set:
        """Le zone che escono dal testo, perche' sono etichette di un disegno e si leggono per intero in una delle immagini salvate. Un testo
        che dice piu' di poche parole, o che puo' essere un titolo, non esce mai; esce cio' che sta scritto dentro un'immagine del PDF."""
        def esce(k) -> bool:
            if k not in self.disegnate and (self.parole[k] > POCHE_PAROLE or k in self.titoli or k in self.disegni and self.parole[k]):
                return False
            if dove := self.dove(k):
                return any(all(r[0] <= x <= r[2] and r[1] <= y <= r[3] for x, y in dove) for r in riquadri)
            return any(parte_dentro(self.fg[k]["bbox"], r) >= (0.5 if e_un_pannello(self.testo[k]) else 0.9) for r in riquadri)
        return {k for k in (*self.scritte, *self.disegnate, *self.disegni) if k not in self.tenute and esce(k)}

    def nel_testo(self, scritto: dict) -> bool:
        """Se uno scritto e' un testo della pagina: sta in una zona che un contorno non prende, o e' una riga del testo che la lettura ha saltato."""
        return any(z[0] <= x <= z[2] and z[1] <= y <= z[3] for z in (*self.altrui.values(), *self.intere.values(), *self.righe) for x, y in scritto["punti"])

    def e_della_pagina(self, scritto: dict) -> bool:
        """Se uno scritto intero e' della pagina, e non un'etichetta: e' un testo della pagina, o dice piu' di poche parole, o e' piu' lungo di
        un'etichetta."""
        return scritto["parole"] > POCHE_PAROLE or len(scritto["punti"]) > RIGA_DI_TESTO or self.nel_testo(scritto)

    def etichette(self, r, altre) -> list[list[float]]:
        """Le etichette saltate che sono piu' vicine al disegno che a ogni altra cosa. Nel margine di lato puo' esserci il timbro di chi ha
        scaricato il file: li' solo cio' che al disegno e' attaccato."""
        return [x for x in self.brevi if (not nelle_fasce(x) or distanza(r, x) <= VICINO) and all(distanza(z, x) > distanza(r, x) for z in altre)]


# ---------------------------------------------------------------- quali pezzi sono la stessa figura

def lettere_nominate(didascalia: str) -> list[str]:
    """Le lettere dei pannelli che una didascalia nomina, «(a) … (b, c)», «a) …», «A. …», da «a» in avanti finche' non ne manca una."""
    segni = [x for m in re.finditer(r"\((%s(?:\s*(?:[,;–−-]|and|to|&)\s*%s)*)\)" % ((r"[A-Za-z]\d?",) * 2), didascalia) for x in [m.group(1)]]
    dette = {c.lower() for x in segni for c in re.findall(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])", x)}
    for x in segni:
        for a, b in re.findall(r"([A-Za-z])\d?\s*(?:[–−-]|to)\s*([A-Za-z])", x):
            dette |= {chr(n) for n in range(ord(a.lower()), ord(b.lower()) + 1)}
    dette |= {c.lower() for c in re.findall(r"(?<![\w(])([A-Za-z])\)", didascalia)}
    if "a" not in dette:   # «A. The gel»: se i pannelli stanno fra parentesi, una lettera con il punto e' un simbolo o un nome
        dette |= {c.lower() for c in re.findall(r"(?<![\w.])([A-Z])\.\s", didascalia)}
    return [chr(97 + n) for n in range(26) if all(chr(97 + k) in dette for k in range(n + 1))]


def lettere_dei_pannelli(stampate: list[str], nominate: list[str]) -> list[str]:
    """La lettera di ogni pezzo di una figura che resta a pezzi, nell'ordine in cui la pagina li ha: quella stampata accanto, e a un
    pezzo che non ne ha una solo se e' certa, perche' una lettera inventata e' un'informazione falsa. E' certa se la didascalia ne nomina
    tante quante ne mancano, e i pezzi vengono in ordine; se fra due lettere stampate ne manca una per pezzo; o in coda, se fin li'
    vengono in fila da «a» e la didascalia che si legge non ne nomina nessuna. Due lettere su un pezzo, seguito da uno
    senza, sono una per ciascuno. Se non ne e' stampata nessuna valgono «a», «b», «c», salvo che la didascalia ne nomini un altro
    numero. Maiuscole o minuscole come la maggior parte di quelle stampate: in una figura sono tutte dello stesso tipo."""
    pezzi = [re.findall(r"[A-Za-z]", x) for x in stampate]
    tutte = [c for x in pezzi for c in x]
    grandi = sum(c.isupper() for c in tutte) * 2 > len(tutte)
    for k in range(len(pezzi) - 1):
        if len(pezzi[k]) > 1 and not pezzi[k + 1]:
            pezzi[k], pezzi[k + 1] = pezzi[k][:1], pezzi[k][1:]
    pezzi = [[c.lower() for c in x] for x in pezzi]
    senza, prese = [k for k, x in enumerate(pezzi) if not x], {c for x in pezzi for c in x}
    mancano = [c for c in nominate if c not in prese]
    if not prese:
        if len(nominate) in (0, len(pezzi)):
            pezzi = [[chr(97 + k)] for k in range(len(pezzi))]
    elif len(mancano) == len(senza):
        prova = [list(x) for x in pezzi]
        for k, c in zip(senza, mancano):
            prova[k] = [c]
        ordine = [c for x in prova for c in x]
        pezzi = prova if ordine == sorted(set(ordine)) else pezzi
    note = [(-1, chr(96))] + [(k, x) for k, x in enumerate(pezzi) if x]
    for (i, prima), (j, dopo) in zip(note, note[1:]):
        if j - i - 1 == ord(dopo[0]) - ord(prima[-1]) - 1 > 0 and all(chr(ord(prima[-1]) + n) not in prese for n in range(1, j - i)):
            for n in range(1, j - i):
                pezzi[i + n] = [chr(ord(prima[-1]) + n)]
    if prese and not nominate:
        fila = [c for x in pezzi for c in x]
        coda = next((k for k, x in enumerate(pezzi) if not x), len(pezzi))
        if not any(pezzi[coda:]) and fila == [chr(97 + n) for n in range(len(fila))]:
            for n in range(coda, len(pezzi)):
                pezzi[n] = [chr(97 + len(fila) + n - coda)]
    return [", ".join(c.upper() if grandi else c for c in x) for x in pezzi]


def _gruppi_della_lettura(blocchi: list[dict], del_testo, sopra: bool = False) -> list[tuple[list[int], list[tuple[int, int]]]]:
    """I blocchi con un'immagine o un grafico, a gruppi: ognuno e' cio' che aspetta la stessa didascalia «Fig. N», con la zona
    della didascalia; piu' d'una se un pezzo ne ha piu' d'una sotto. Una didascalia sopra un pezzo che ne ha un'altra sotto e' della
    figura prima: MinerU l'attacca al pezzo piu' vicino. Un testo fra due pezzi li separa, e cosi' una tabella con il suo numero; una
    tabella puo' portare la didascalia dei pezzi prima. Una didascalia che nessun pezzo aspetta sta da sola. Una frase sotto un pezzo, che
    non comincia con la lettera di un pannello, e' la didascalia di una figura anche senza un numero, se non e' una riga del testo
    della pagina. Dove le didascalie date come testo stanno sopra le figure, quella che viene dopo un pezzo e' del pezzo dopo."""
    gruppi, attesa = [], []

    def chiudi(*didascalie):
        nonlocal attesa
        if attesa or didascalie:
            gruppi.append((attesa, list(didascalie)))
        attesa = []
    for i, b in enumerate(blocchi):
        parti = b["content"] if isinstance(b.get("content"), list) else []
        di_figura = [(i, s) for s, x in enumerate(parti) if x.get("type", "").endswith("_caption") and numero_di_figura(testo_di(x.get("content")))]
        if b["type"] in ("image", "chart"):
            corpo = next((s for s, x in enumerate(parti) if x["type"].endswith("_body")), 0)
            if di_figura and di_figura[0][1] < corpo and (len(di_figura) > 1 or attesa and any(x["type"].endswith("_caption") for x in parti[corpo:])):
                chiudi(di_figura.pop(0))
            attesa.append(i)
            frasi = [(i, s) for s, x in enumerate(parti) if s > corpo and x["type"].endswith("_caption") and (i, s) not in del_testo and (t := testo_di(x.get("content")).strip())
                     and "](" not in t and not scritta_breve(t) and not re.match(rf"{_PANNELLO}[\W_]", t)]
            if di_figura or frasi:
                chiudi(*(di_figura or frasi[:1]))
        elif b["type"] == "table":
            if di_figura or any(TAB_RE.match(testo_di(x.get("content"))) for x in parti if x["type"].endswith("_caption")):
                chiudi(*di_figura)
        elif b["type"] not in DROP_TYPES and b["type"] != "aside_text":
            sotto = attesa and not sopra and b["type"] == "text" and DIDASCALIA_COME_TESTO.match(testo_di(b.get("content"))) and accanto_in_colonna(b["bbox"], unione(blocchi[k]["bbox"] for k in attesa))
            chiudi(*[(i, None)] * bool(sotto))
    chiudi()
    return gruppi


def _fasce(lati: list[tuple[float, float]], pezzi: list[list[float]]) -> list[list[float] | None]:
    """Di piu' didascalie una accanto all'altra, da sinistra a destra, di cui si danno il bordo sinistro e il destro, la fascia della pagina
    che e' di ognuna: il confine sta fra l'una e l'altra, dove passa fra due pezzi, o a meta'. None per tutte se non stanno una
    accanto all'altra."""
    if any(b[0] - a[0] < 0.1 or b[0] < a[1] - SI_TOCCANO for a, b in zip(lati, lati[1:])):
        return [None] * len(lati)
    confini = [0.0]
    for a, b in zip(lati, lati[1:]):
        fine, inizio = min(a[1], b[0]), b[0]
        vuoti = [x for r in pezzi for x in (r[0], r[2]) if fine <= x <= inizio and all(min(q[2] - x, x - q[0]) < SI_TOCCANO / 2 for q in pezzi)]
        confini.append(min(vuoti, key=lambda x: abs(x - (fine + inizio) / 2), default=(fine + inizio) / 2))
    return [[a, 0.0, b, 1.0] for a, b in zip(confini, [*confini[1:], 1.0])]


def _didascalie_unite(foglio, zona, testo: str, pezzi: list[list[float]]) -> list[tuple[str, list[float] | None]]:
    """Le figure che la lettura da' con una didascalia sola, «Fig. 1 ... Fig. 2 ...», con i numeri di seguito: di ognuna il nome, e
    la fascia della pagina che e' sua se le didascalie stanno una accanto all'altra. None se non si sa: una sotto l'altra, o in una
    pagina senza caratteri. Vuoto per ogni altra didascalia: un «Fig. 2» dentro una frase, o che ne comincia una, e' un rimando."""
    nomi = [m.group(1) for n, m in enumerate(FIG_RE.finditer(testo)) if not n or DIDASCALIA_COME_TESTO.match(testo, m.start())]
    numeri = [int(x) for n in nomi for x in re.findall(r"\d+", n)[-1:]]
    if len(numeri) < 2 or numeri != list(range(numeri[0], numeri[0] + len(nomi))):
        return []
    pg = foglio.pg
    righe = righe_di(pg, foglio.caratteri_in(zona))
    # ogni nome comincia una riga, o la sua parte di una riga dopo un vuoto
    inizi = [next((pg.x0[r[0]] for r in righe if re.match(re.escape(re.sub(r"\s", "", x)) + r"(?!\d)", "".join(pg.ch[n] for n in r), re.I)), None) for x in nomi]
    if righe and None in inizi:
        return []
    fasce = _fasce([(x, max((pg.x1[r[-1]] for r in righe if x <= pg.x0[r[0]] and pg.x1[r[-1]] <= dopo), default=x)) for x, dopo in zip(inizi, [*inizi[1:], 1.0])], pezzi) if righe else [None]
    if fasce[0] or all(re.search(r"[.!?]\s*$", testo[:testo.index(x)]) for x in nomi[1:]):
        return list(zip(nomi, fasce if fasce[0] else [None] * len(nomi)))
    return []


def _coppie(figure: list, didascalie: dict, sopra: bool) -> dict[int, object]:
    """A ogni figura la piu' vicina delle didascalie che le stanno attaccate sotto, o sopra: la chiave di didascalie, che ne da' i riquadri. Una
    didascalia larga puo' stare sotto piu' pannelli."""
    out = {}
    for n, r in enumerate(figure):
        sue = [(distanza(z, r), x) for x, z in didascalie.items() if accanto_in_colonna(z, r) and (z[1] + z[3] < r[1] + r[3]) == sopra]
        if sue:
            out[n] = min(sue, key=lambda c: c[0])[1]
    return out


def _didascalie_sopra(figure: list, didascalie: dict) -> bool:
    """Se la pagina mette le didascalie sopra le figure, e non sotto: cosi' ne accoppia di piu'."""
    return len(set(_coppie(figure, didascalie, True).values())) > len(set(_coppie(figure, didascalie, False).values()))


def _prende(r, suoi, altrui, intere) -> bool:
    """Se il contorno prende cio' che non e' della figura, e che i suoi riquadri non coprivano gia'."""
    return (any(comune(z, r) > 1e-6 + max(comune(z, s) for s in suoi) for z in altrui)
            or any(max(0.02, *(parte_dentro(z, s) for s in suoi)) < parte_dentro(z, r) < 0.9 for z in intere))


def figure_della_pagina(foglio: Foglio, pagina_mineru: dict) -> list[dict]:
    """Le immagini da salvare per le figure della pagina, di norma una per figura stampata: di ognuna i «pezzi», i numeri dei blocchi;
    il «riquadro» da ritagliare; il «posto», la zona davanti a cui l'immagine va nel testo, la sua didascalia o il suo primo pezzo; il
    «nome», «Fig. N», o None, con la «lettera» del pannello; le «stampate», le lettere dei suoi pannelli; e «a_pezzi», falso o, per ogni pezzo di
    una figura di cui non si puo' fare un'immagine sola, i numeri di tutti."""
    fg, blocchi, corpi = foglie_di(pagina_mineru), pagina_mineru.get("blocks", []), {}
    for i, b in enumerate(blocchi):
        if b["type"] in ("image", "chart"):
            corpi[i] = unione([z["bbox"] for (j, _), z in fg.items() if j == i and e_un_corpo(z)] or [b["bbox"]])
    if not corpi:
        return []
    t = foglio.testi(pagina_mineru)
    testi, altrui, intere, scritte = t.testo, t.altrui, t.intere, t.scritte

    def prende(r, pezzi, sue=()) -> bool:
        """sue sono le didascalie della figura: di fianco ai pannelli, il contorno le prende intere e non perde niente."""
        return _prende(r, [corpi[i] for i in pezzi], [*(z for k, z in altrui.items() if k not in sue), *(_stretto(corpi[i]) for i in corpi if i not in pezzi)],
                       [*intere.values(), *(altrui[k] for k in sue)])

    def sotto(k, i: int) -> bool:
        """Se la zona sta subito sotto il pezzo, nella sua colonna: li' sta la sua didascalia."""
        return accanto_in_colonna(fg[k]["bbox"], corpi[i]) and fg[k]["bbox"][1] >= corpi[i][3] - SI_TOCCANO
    # le didascalie con il numero che la lettura ha dato come testo
    come_testo = [k for k, z in fg.items() if not z["tipo"].endswith(("_body", "_caption", "_title")) and z["padre"] != "table" and z["tipo"] not in DROP_TYPES
                  and DIDASCALIA_COME_TESTO.match(testi[k])]
    gruppi, sole, sopra = [], [], _didascalie_sopra(list(corpi.values()), {k: fg[k]["bbox"] for k in come_testo})
    for pezzi, dd in _gruppi_della_lettura(blocchi, t.del_testo, sopra):
        if any(numero_di_figura(testi[d]) and sotto(d, i) for d in dd for i in pezzi):
            # con la sua, quelle che stanno sotto gli altri pezzi
            dd = [*dd, *(k for k in come_testo if k not in dd and any(sotto(k, i) for i in pezzi))]
        dd = sorted(dd, key=lambda d: fg[d]["bbox"][0])
        # le figure che questi pezzi aspettano: di ognuna la didascalia, il nome e la sua fascia della pagina
        qui = [corpi[i] for i in pezzi]
        voci = [(d, nome_di_figura(testi[d]), x) for d, x in zip(dd, _fasce([(fg[d]["bbox"][0], fg[d]["bbox"][2]) for d in dd], qui))] if len(dd) > 1 else \
            [(d, *x) for d in dd for x in _didascalie_unite(foglio, fg[d]["bbox"], testi[d], qui)]
        if len(voci) < 2:
            # senza una didascalia «Fig. N» in comune i pezzi possono essere figure diverse: se stanno insieme lo dice la pagina, piu' sotto
            parti = [pezzi] if len(pezzi) < 2 or dd and numero_di_figura(testi[dd[0]]) else [[i] for i in pezzi]
            voci = [(None, None, None)] * (len(parti) - 1) + [(dd[0] if dd else None, None, None)]
        elif voci[0][2]:   # a ognuna i pezzi che stanno dalla sua parte
            parti = [[i for i in pezzi if parte_dentro(corpi[i], x) >= 0.8] for _, _, x in voci]
        elif len(dd) > 1:   # una sotto l'altra: a ogni pezzo la prima che gli sta sotto
            voci.sort(key=lambda v: fg[v[0]]["bbox"][1])
            quale = [next((n for n, (d, _, _) in enumerate(voci) if fg[d]["bbox"][1] >= corpi[i][3] - SI_TOCCANO), 0) for i in pezzi]
            parti = [[i for i, q in zip(pezzi, quale) if q == n] for n in range(len(voci))]
        elif len(pezzi) == len(voci):
            parti = [[i] for i in pezzi]
        else:
            parti = [[]] * len(voci)
        if sum(map(len, parti)) != len(pezzi):   # un pezzo mostra piu' figure: l'immagine e' una, con tutti i nomi
            gruppi.append({"pezzi": set(pezzi), "didascalie": dd, "nome": ", ".join(n for _, n, _ in voci)})
            continue
        for p, (d, n, _) in zip(parti, voci):
            if p:
                gruppi.append({"pezzi": set(p), "didascalie": [d] if d else [], "nome": n})
            elif d:
                sole.append((d, n))

    def stanno_sopra(pezzi, d) -> bool:
        """Se quei pezzi stanno sopra la didascalia, nella sua colonna."""
        z = fg[d]["bbox"]
        return all(z[1] >= r[3] - SI_TOCCANO and min(z[2], r[2]) - max(z[0], r[0]) >= 0.5 * min(z[2] - z[0], r[2] - r[0]) for i in pezzi for r in [corpi[i]])

    def di_lato(g, i: int) -> bool:
        """Se quel pezzo sta attaccato a quelli di un gruppo che ha la didascalia di fianco, tutti alla sua altezza."""
        z = fg[g["didascalie"][0]]["bbox"]
        return any(distanza(corpi[i], corpi[j]) <= SI_TOCCANO for j in g["pezzi"]) and all(min(z[3], r[3]) - max(z[1], r[1]) >= 0.5 * min(z[3] - z[1], r[3] - r[1]) for j in g["pezzi"] | {i} for r in [corpi[j]])

    def abbracciati(g, altri=frozenset()) -> bool:
        """Se il contorno abbraccia i pezzi di quel gruppo, e gli altri che si danno, senza prendere altro."""
        pezzi = g["pezzi"] | altri
        return not prende(unione(corpi[i] for i in pezzi), pezzi, g["didascalie"])
    con_numero = [g for g in gruppi if len(g["didascalie"]) == 1 and numero_di_figura(testi[g["didascalie"][0]])]
    # una didascalia in mezzo a due disegni della sua colonna e' di quelli che stanno dal suo lato; e se la lettura l'ha persa, ed e' in mezzo a due che la
    # lettura da' a un'altra, sono due figure
    for g in con_numero:
        sua = fg[g["didascalie"][0]]["bbox"]
        for z in (sua, *t.perse):
            in_colonna = {i for i in g["pezzi"] for r in [corpi[i]] if min(z[2], r[2]) - max(z[0], r[0]) >= 0.5 * min(z[2] - z[0], r[2] - r[0])}
            su, giu = {i for i in in_colonna if corpi[i][3] <= z[1] + SI_TOCCANO}, {i for i in in_colonna if corpi[i][1] >= z[3] - SI_TOCCANO}
            if su and giu:
                via = su if (sopra if z is sua else z[1] < sua[1]) else giu
                g["pezzi"] -= via
                gruppi += [{"pezzi": {i}, "didascalie": [], "nome": None} for i in sorted(via)]
    # i pezzi di un'immagine sola del PDF sono della figura di cui l'immagine ha la didascalia attaccata, se e' una sola, e non di quella accanto, che ne ha
    # altri suoi
    for im in foglio.immagini:
        qui = {i for i, r in corpi.items() if parte_dentro(r, im) >= QUASI_TUTTO}
        sue = [h for h in con_numero if h["pezzi"] & qui and any(accanto_in_colonna(z, im) and (z[1] + z[3] < im[1] + im[3]) == sopra for z in [fg[h["didascalie"][0]]["bbox"]])]
        for g in con_numero if len(sue) == 1 and abbracciati(sue[0], qui) else ():
            if g is not sue[0] and g["pezzi"] & qui and g["pezzi"] - qui:
                sue[0]["pezzi"] |= g["pezzi"] & qui
                g["pezzi"] -= qui

    def comincia_oltre(g, i: int) -> bool:
        """Se la didascalia di quel gruppo comincia a destra del pezzo, piu' in basso, e non sta in mezzo alla figura che farebbe con lui: una didascalia
        comincia al bordo sinistro della sua figura, o le sta al centro."""
        z, r, x = fg[g["didascalie"][0]]["bbox"], unione(corpi[j] for j in g["pezzi"]), corpi[i]
        return z[0] >= x[2] - SI_TOCCANO and abs(z[0] + z[2] - r[0] - r[2]) > 2 * VICINO and min(z[3], x[3]) - max(z[1], x[1]) < 0.5 * min(z[3] - z[1], x[3] - x[1])
    # ogni pezzo e' della didascalia sotto cui sta, e non della prossima nell'ordine in cui la lettura li da': dove un gruppo prenderebbe
    # altro, o la sua didascalia non puo' essere anche di quel pezzo, un pezzo che non sta sopra la sua passa a quella che ha sotto, o di lato. Si
    # comincia dal piu' basso, che le e' piu' vicino
    for g in con_numero:
        for i in sorted(g["pezzi"], key=lambda i: -corpi[i][3]):
            if len(g["pezzi"]) > 1 and not stanno_sopra([i], g["didascalie"][0]) and (not abbracciati(g) or comincia_oltre(g, i)):
                sua = next((h for h in con_numero if h is not g and (stanno_sopra(h["pezzi"] | {i}, h["didascalie"][0]) or di_lato(h, i)) and abbracciati(h, {i})), None)
                if sua:
                    g["pezzi"].remove(i)
                    sua["pezzi"].add(i)

    def numeri(g) -> set:
        """Di quali figure e' un gruppo: i numeri delle sue didascalie, e di una che non ne ha uno la sua zona. Due sono due figure."""
        return {g["nome"] or numero_di_figura(testi[d]) or d for d in g["didascalie"]}
    # l'immagine del PDF che contiene ogni pezzo, se non porta anche testo della pagina, o pezzi di due figure
    immagine = {i: max((im for im in foglio.immagini if parte_dentro(r, im) >= QUASI_TUTTO and not any(parte_dentro(z, im) > 0.5 for z in altrui.values())
                        and len(set().union(*(numeri(g) for g in gruppi if any(parte_dentro(corpi[j], im) >= QUASI_TUTTO for j in g["pezzi"])))) < 2),
                       key=area, default=None) for i, r in corpi.items()}

    def base(g) -> list[float]:
        """I pezzi, con l'immagine del PDF che li contiene e le tabelle che coprono a meta', se cosi' non prendono altro."""
        r = unione([corpi[i] for i in g["pezzi"]])
        for x in (*(immagine[i] for i in g["pezzi"] if immagine[i]), *(z for z in intere.values() if len(g["pezzi"]) > 1 and parte_dentro(z, r) > 0.02)):
            r = r if prende(unione([r, x]), g["pezzi"]) else unione([r, x])
        return r

    def righe_in_mezzo(r, pezzi) -> bool:
        """Se il contorno prende righe del testo, o didascalie, che la lettura ha saltato: dentro un pezzo, o l'immagine del PDF, sono del disegno."""
        return _prende(r, [corpi[i] for i in pezzi] + [immagine[i] for i in pezzi if immagine[i]], [*t.righe, *t.perse], ())

    def insieme(g, h) -> bool:
        r, pezzi = unione([base(g), base(h)]), g["pezzi"] | h["pezzi"]
        return not prende(r, pezzi) and not righe_in_mezzo(r, pezzi)

    def unisci(la_stessa) -> None:
        while k := next(((g, h) for n, g in enumerate(gruppi) for h in gruppi[n + 1:] if la_stessa(g, h)), None):
            k[0]["pezzi"] |= k[1]["pezzi"]
            k[0]["didascalie"] += [d for d in k[1]["didascalie"] if d not in k[0]["didascalie"]]
            k[0]["nome"] = k[0]["nome"] or k[1]["nome"]
            gruppi.remove(k[1])
    unisci(lambda g, h: any(immagine[i] and immagine[i] == immagine[j] for i in g["pezzi"] for j in h["pezzi"]))
    # a una figura senza didascalia quella di una tabella che le sta dentro, o quella che la lettura ha dato come testo, o attaccato a un altro
    # pezzo
    libere = {(d, n): fg[d]["bbox"] for d, n in [(k, None) for k in come_testo] + sole if not any(d in g["didascalie"] and n in (None, g["nome"]) for g in gruppi)}
    senza = [g for g in gruppi if not g["didascalie"]]
    for d, n in list(libere):
        suo = next((g for g in senza if fg[d]["padre"] == "table" and all(parte_dentro(z["bbox"], base(g)) >= 0.9 for k, z in fg.items() if k[0] == d[0] and k != d)), None)
        if suo:
            suo["didascalie"], suo["nome"] = [d], n
            senza.remove(suo)
            del libere[d, n]
    for verso in (sopra, not sopra):
        for k, (d, n) in _coppie([base(g) for g in senza], libere, verso).items():
            senza[k]["didascalie"], senza[k]["nome"] = [d], n
        # una didascalia e' delle figure che stanno da un lato solo di lei
        senza, libere = [g for g in senza if not g["didascalie"]], {(d, n): r for (d, n), r in libere.items() if not any(d in g["didascalie"] and n in (None, g["nome"]) for g in gruppi)}
    unisci(lambda g, h: g["didascalie"] and g["didascalie"] == h["didascalie"] and g["nome"] == h["nome"] and insieme(g, h))

    # i tratti che nessuna zona copre: accanto a una zona di testo sono cio' che resta delle sue lettere, non un disegno
    tratti = [x["bbox"] for x in foglio.isole([fg[k]["bbox"] for k in (*altrui, *intere, *scritte)]) if x["celle"] > 2 and not nelle_fasce(x["bbox"])
              and (any(comune(x["bbox"], c) for c in corpi.values()) or all(distanza(x["bbox"], fg[k]["bbox"]) > NELLA_ZONA for k in (*altrui, *intere)))] if foglio.disegnata else []

    linee = foglio.linee_di(list(corpi.values()))

    # la lettera di un pannello e' del disegno che le sta piu' vicino, comunque la lettura l'abbia data
    lettera_di = {}
    for k in scritte:
        if e_un_pannello(testi[k]):
            vicino = min(corpi, key=lambda i, k=k: distanza(fg[k]["bbox"], corpi[i]))
            lettera_di[k] = vicino if distanza(fg[k]["bbox"], corpi[vicino]) <= VICINO else k[0]

    # che cosa sta in mezzo a due disegni lo dice l'ordine della lettura; e, se lei ne da' uno lontano dal suo posto, come in testa alla pagina, quello della pagina
    ordini = {i: i for i in range(len(blocchi))}, {i: n for n, i in enumerate(nell_ordine(pagina_mineru))}

    def in_mezzo(g, h, ordine: dict[int, int]) -> tuple[dict, dict, list[int]]:
        """Il gruppo che viene prima, quello che viene dopo, e i blocchi fra i pezzi dell'uno e dell'altro."""
        g, h = sorted((g, h), key=lambda x: min(ordine[i] for i in x["pezzi"]))
        dopo, prima = max(ordine[i] for i in g["pezzi"]), min(ordine[i] for i in h["pezzi"])
        return g, h, [i for i, n in ordine.items() if dopo < n < prima]

    def solo_scritte_in_mezzo(g, h, quali=scritte.keys() - t.titoli) -> bool:
        """Se fra i pezzi dell'uno e dell'altro la lettura da' solo etichette: una legenda, il titolo o la lettera di un pannello."""
        return any(all(blocchi[i]["type"] in DROP_TYPES or (i, None) in quali for i in in_mezzo(g, h, o)[2]) for o in ordini)

    def di_seguito(g, h) -> bool:
        """Se il secondo gruppo ha la didascalia, e il primo, che non ne ha, viene subito prima e gli sta vicino, contando le etichette in mezzo."""
        def vicini(g, h, fra) -> bool:
            mezzo = [fg[i, None]["bbox"] for i in fra if (i, None) in scritte]
            return any(isinstance(n, str) for n in numeri(h)) and not numeri(g) and all(blocchi[i]["type"] in DROP_TYPES or (i, None) in scritte.keys() - t.titoli for i in fra) and max(
                distanza(base(g), unione([base(h), *mezzo])), distanza(unione([base(g), *mezzo]), base(h))) <= ETICHETTA_VICINA
        return any(vicini(*in_mezzo(g, h, o)) for o in ordini)

    def uniti_da_un_tratto(g, h) -> bool:
        """Se lo stesso disegno passa dall'uno all'altro: una freccia che porta da uno schema al suo particolare."""
        return any(all(any(comune(x, corpi[i]) for i in y["pezzi"]) for y in (g, h)) for x in tratti)

    def nella_stessa_colonna(a, b) -> bool:
        """Se due disegni stanno nella stessa colonna di testo: dei capoversi che arrivano sopra o sotto l'uno, i piu' arrivano anche all'altro.
        In una pagina a due colonne un disegno per colonna sono due figure."""
        arriva = [(len(testi[k]), *(min(fg[k]["bbox"][2], r[2]) - max(fg[k]["bbox"][0], r[0]) > VUOTO for r in (a, b))) for k in altrui if fg[k]["tipo"] in ("text", "list")]
        return sum(n for n, x, y in arriva if x and y) > sum(n for n, x, y in arriva if x != y)

    def affiancati(g, h) -> bool:
        """Se sono i pannelli di una figura senza didascalia: uno accanto all'altro, sulla stessa riga e nella stessa colonna di testo."""
        a, b = sorted((base(g), base(h)))
        return (not g["didascalie"] and not h["didascalie"] and e_grande(a) and e_grande(b) and 0 <= b[0] - a[2] <= ETICHETTA_VICINA
                and min(a[3], b[3]) - max(a[1], b[1]) >= 0.5 * min(a[3] - a[1], b[3] - b[1]) and nella_stessa_colonna(a, b) and solo_scritte_in_mezzo(g, h))

    def lettere_di(g) -> list[str]:
        return sorted(c.lower() for k, i in lettera_di.items() if i in g["pezzi"] for c in re.findall("[A-Za-z]", testi[k]))

    def lettere_in_fila(g, h) -> bool:
        """Se i pannelli dell'uno e dell'altro portano lettere di seguito, senza ripeterne una, e stanno vicini."""
        a, b = lettere_di(g), lettere_di(h)
        fila = sorted(a + b)
        return bool(a and b) and fila == [chr(ord(fila[0]) + n) for n in range(len(fila))] and distanza(base(g), base(h)) <= ETICHETTA_VICINA

    def di_lettera_in_lettera(g, h) -> bool:
        """Se sono i pannelli «(a)», «(b)», «(c)» di una figura, anche su piu' righe: stanno nella stessa colonna di testo, con in mezzo solo altre
        lettere."""
        return lettere_in_fila(g, h) and nella_stessa_colonna(base(g), base(h)) and solo_scritte_in_mezzo(g, h, lettera_di)
    unisci(lambda g, h: len(numeri(g) | numeri(h)) < 2 and (distanza(base(g), base(h)) <= SI_TOCCANO or di_seguito(g, h) or uniti_da_un_tratto(g, h) or affiancati(g, h)
                                                             or di_lettera_in_lettera(g, h)) and insieme(g, h))

    # i pannelli che la lettura ha separato dalla loro didascalia, con una legenda o una lettera in mezzo. Si uniscono tutti insieme, perche' il
    # contorno di due soli puo' coprirne un terzo; e se le lettere dicono che sono della figura, ma un'immagine sola prenderebbe altro, resta a pezzi
    for h in [g for g in gruppi if any(isinstance(n, str) for n in numeri(g))]:
        tutti, per_lettera, qui = [h], [h], dict(h)
        while g := next((g for g in gruppi if not g["didascalie"] and g not in tutti and (lettere_in_fila(g, qui) and solo_scritte_in_mezzo(g, qui, scritte) or di_seguito(g, qui))), None):
            per_lettera += [g] * (len(per_lettera) == len(tutti) and lettere_in_fila(g, qui))
            tutti.append(g)
            qui["pezzi"] = qui["pezzi"] | g["pezzi"]
        r = unione(base(x) for x in tutti)
        for g in (tutti if not prende(r, qui["pezzi"]) and not righe_in_mezzo(r, qui["pezzi"]) else per_lettera)[1:]:
            h["pezzi"] |= g["pezzi"]
            gruppi.remove(g)

    def divisa(g) -> bool:
        """Se per abbracciare i pezzi il contorno prenderebbe altro."""
        r, sue = base(g), {*g["didascalie"], *(k for k in fg if k[0] in g["pezzi"] and fg[k]["tipo"].endswith("_caption") and not e_un_pannello(testi[k]))}
        return len(g["pezzi"]) > 1 and (prende(r, g["pezzi"], [k for k in sue if k in altrui]) or righe_in_mezzo(r, g["pezzi"]))

    def cresciuto(r, pezzi, didascalia) -> list[float]:
        """Il contorno, dai pezzi a cio' che e' della figura; didascalia e' la zona della sua, se c'e'. Un'icona non cresce, se non per la
        lettera di un pannello."""
        suoi, della_pagina, grande, dentro_ = [], [], bool(didascalia) or e_grande(r), unione([r, *(corpi[i] for i in pezzi)])
        for k, x in scritte.items():
            di = t.carattere[k]
            # il titolo di un pannello o il nome di un asse, che la lettura ha attaccato alla figura; ma non la didascalia di un pannello, lunga
            # e con il carattere di quella della figura. Un testo dato a se' ferma il contorno, se il disegno non ha altre etichette come lui
            titolo = t.parole[k] <= POCHE_PAROLE or didascalia and not uguali(di, t.carattere[didascalia])
            lettera = lettera_di.get(k) in pezzi
            sua = k not in lettera_di and grande and k != didascalia and min(corpi, key=lambda i, k=k: distanza(fg[k]["bbox"], corpi[i])) in pezzi and t.e_del_disegno(foglio, k, dentro_)
            if lettera or sua or k not in lettera_di and k[0] in pezzi and grande and (titolo or parte_dentro(x, r) >= TAGLIATA):
                suoi.append((ETICHETTA_VICINA if lettera else VICINO, fg[k]["bbox"]))
                if not lettera and not sua and not didascalia and parte_dentro(x, r) < 0.9:   # puo' essere la sua didascalia: resta anche nel testo
                    t.tenute.add(k)
            else:
                della_pagina.append(x)
        # il titolo di un pannello puo' essere lungo, o scritto come il testo: e' un'etichetta se sta sulla riga di un'altra, con lo stesso carattere
        certe = [k for k in scritte if k[0] in pezzi and t.parole[k] and (VICINO, fg[k]["bbox"]) in suoi]
        gemelle = [k for k in fg if k[0] in pezzi and fg[k]["tipo"].endswith("_caption") and k not in certe and k != didascalia and not numero_di_figura(testi[k])
                   and any(uguali(t.carattere[j], t.carattere[k]) and all(abs(fg[j]["bbox"][n] - fg[k]["bbox"][n]) <= NELLA_ZONA for n in (1, 3)) for j in certe)]
        suoi += [(VICINO, fg[k]["bbox"]) for k in gemelle]
        della_pagina = [x for x in della_pagina if not any(x is scritte.get(k) for k in gemelle)]
        if not grande:
            return _cresciuto(r, suoi, lambda x, dentro=r: prende(x, pezzi) or _prende(x, [dentro], della_pagina, ()))
        # di una figura che e' un'immagine sola del PDF i tratti intorno sono della pagina
        if not immagine[pezzi[0]] or any(immagine[i] != immagine[pezzi[0]] for i in pezzi):
            suoi += [(VICINO, x) for x in tratti]

        def fermo(x, dentro=r) -> bool:
            return prende(x, pezzi, [k for k in gemelle if k in altrui]) or _prende(x, [dentro], [*della_pagina, *t.righe, *t.lunghe, *intere.values()], ())
        r, prima, altre = _cresciuto(r, suoi, fermo), None, [z["bbox"] for k, z in fg.items() if k[0] not in pezzi or not e_un_corpo(z)]
        while r != prima:   # un'etichetta puo' portare a un pannello che la lettura ha saltato, e che ha le sue
            prima, r = r, _cresciuto(r, suoi + [(ETICHETTA_VICINA, x) for x in t.etichette(r, altre + [x for x in tratti if parte_dentro(x, r) < 0.5])], fermo)
        return r

    def finito(r, pezzi, didascalia) -> list[float]:
        """Il contorno cresciuto, e senza tagli. Di un'icona resta il suo."""
        r = cresciuto(r, pezzi, didascalia)
        return _senza_tagli(foglio, t, r, tratti + linee, lambda x: prende(x, pezzi)) if didascalia or e_grande(r) else r
    out, prese = [], {d for g in gruppi for d in g["didascalie"]}
    for g in sorted(gruppi, key=lambda g: min(g["pezzi"])):
        pezzi, r = sorted(g["pezzi"]), base(g)
        didascalia = next((d for d in g["didascalie"] if numero_di_figura(testi[d])), (*g["didascalie"], None)[0])
        # la didascalia che la lettura ha attaccato a un pezzo, e che e' di un'altra figura, non gli da' ne' il nome ne' il posto
        sue = [k for k in fg if k[0] in pezzi and fg[k]["tipo"].endswith("_caption") and not e_un_pannello(testi[k]) and (k in g["didascalie"] or k not in prese)]
        nome = g["nome"] or next((x for k in (*g["didascalie"], *sue) if (x := nome_di_figura(testi[k]))), None)
        primo = {i: next((k for k in fg if k[0] == i and e_un_corpo(fg[k])), next(k for k in fg if k[0] == i)) for i in pezzi}
        if divisa(g):
            lettere = lettere_dei_pannelli([", ".join(dict.fromkeys(c for k in fg if k[0] == i and e_un_pannello(testi[k]) for c in re.findall("[A-Za-z]", testi[k]))) for i in pezzi],
                                           lettere_nominate(" ".join(testi[d] for d in g["didascalie"])))
            out += [{"pezzi": [i], "riquadro": foglio.con_il_margine(finito(base({"pezzi": {i}}), [i], didascalia)), "posto": primo[i], "nome": nome, "lettera": x, "a_pezzi": pezzi}
                    for i, x in zip(pezzi, lettere)]
            continue
        r = foglio.con_il_margine(finito(r, pezzi, didascalia))
        mostrate = t.mostrati([r])
        # una riga del testo che sta sopra il disegno viene prima di lui
        suoi = [k for k in sue if k not in mostrate and not (k in t.del_testo and fg[k]["bbox"][3] <= r[1] + SI_TOCCANO)]
        out.append({"pezzi": pezzi, "riquadro": r, "posto": (g["didascalie"] or suoi or [primo[pezzi[0]]])[0], "nome": nome, "lettera": "", "a_pezzi": False,
                    "stampate": [c for k, i in lettera_di.items() if i in pezzi for c in re.findall("[A-Za-z]", testi[k])]})
    return out


# una cosa della pagina, in ordine di lettura: dove sta, la figura che e', quella che annuncia, se puo' essere una figura letta male, e la sua zona
Cosa = collections.namedtuple("Cosa", "riquadro figura annuncia dubbia dove")


def _cose(pagina_mineru: dict, sue: list[dict]) -> list[Cosa]:
    """Le cose di una pagina, senza testate, note, margini, e senza le etichette dei disegni date come testo. Annuncia una figura una didascalia data come testo, o attaccata a una
    tabella che ha gia' la sua. Puo' essere una figura una tabella che non ha la sua didascalia, attaccata o data come testo, e una formula che non ha
    il numero."""
    di = {i: x for x in sue for i in x["pezzi"]}
    ordine = nell_ordine(pagina_mineru)
    out = [((ordine.index(x["posto"][0]) if x["posto"][0] < len(ordine) else len(ordine)) - 0.5, Cosa(x["riquadro"], x, None, None, None)) for x in sue if not x["pezzi"]]
    for n, i in enumerate(ordine):
        b = pagina_mineru["blocks"][i]
        tipo, testo = b["type"], testo_di(b.get("content"))
        if tipo in {*DROP_TYPES, "aside_text", "page_footnote"} or tipo == "text" and e_un_etichetta(testo) or nelle_fasce(b["bbox"]) and not (tipo == "text" and figura_annunciata(testo)):
            continue
        testi = [(b["bbox"], testo, None)] if tipo == "text" else [(x["bbox"], testo_di(x.get("content")), s) for s, x in enumerate(b["content"]) if x["type"].endswith("_caption")] if tipo == "table" and isinstance(b["content"], list) else []
        if i in di:
            out += [(n, Cosa(di[i]["riquadro"], di[i], None, None, None))] * (i == min(di[i]["pezzi"]))
        elif tipo == "table" and not ha_la_sua(b, pagina_mineru) or tipo == "equation" and not re.search(r"\\tag|\(\s*\d+(?:\.\d+)*[a-z]?\s*\)\s*$", testo):
            out.append((n, Cosa(b["bbox"], None, None, tipo, None)))
        else:
            annunci = [(n, Cosa(r, None, nome_di_figura(x), None, (i, s))) for r, x, s in testi if figura_annunciata(x)]
            out += annunci or [(n, Cosa(b["bbox"], None, None, None, None))]
    return [x for _, x in sorted(out, key=lambda x: x[0])]


def nomi_dalla_pagina_accanto(pagine: dict[int, dict], figure: dict[int, list[dict]]) -> None:
    """Da' il nome alle figure che non l'hanno, da una didascalia che nessuna immagine di quelle pagine porta gia'. E' la sua se le sta attaccata, sopra, sotto o di
    fianco; o se la figura e' l'ultima cosa di una pagina e la didascalia la prima di quella dopo, o al contrario. Le immagini che chiudono o aprono la
    pagina, vicine e senza testo in mezzo, sono i pannelli di quella figura, ognuno con la lettera che la pagina stampa. Un nome sbagliato e' peggio di
    nessuno: una didascalia che puo' essere di due cose, o di una figura letta male, non ne da', e nemmeno una di un elenco, che e' piu' didascalie in
    fila, o in una pagina senza figure."""
    cose = {n: _cose(pagine[n], figure.get(n, [])) for n in sorted(pagine)}
    nominate = {n: set().union(*(figure_nominate(x["nome"] or "") for x in figure.get(n, []))) for n in cose}
    fila = [(n, k) for n in cose for k in range(len(cose[n]))]
    sole = dict.fromkeys((n, k) for n, k in fila if cose[n][k].annuncia and not figure_nominate(cose[n][k].annuncia) & set().union(*(nominate.get(m, set()) for m in (n - 1, n, n + 1))))

    def senza_nome(x: Cosa) -> bool:
        return x.figura is not None and not x.figura["nome"] and e_grande(x.riquadro)

    def attaccate(n: int, k: int) -> list[int]:
        """Le cose di cui puo' essere quella didascalia nella sua pagina: di fianco, o nella sua colonna, con niente in mezzo. Le piu' vicine escludono le altre."""
        c, altre = cose[n][k].riquadro, [y.riquadro for y in cose[n]]
        capoversi = [y.riquadro for y in cose[n] if not (y.figura or y.annuncia or y.dubbia)]
        out = [j for j, x in enumerate(cose[n]) if (senza_nome(x) or x.dubbia == "table" or x.dubbia and x.riquadro[3] <= c[1] + SI_TOCCANO) and attaccata(c, x.riquadro, altre, capoversi)]
        return [j for j in out if distanza(c, cose[n][j].riquadro) <= VICINO] or out

    def al_bordo_della_pagina(n: int, verso: int) -> list[dict]:
        """Le figure senza nome con cui una pagina finisce, o comincia, ognuna vicina a quella prima: nessuna se dopo c'e' una didascalia sola, che puo' essere la loro."""
        out = []
        for k in range(len(cose.get(n, [])))[::verso]:
            x = cose[n][k]
            if not senza_nome(x) or out and distanza(x.riquadro, out[-1]["riquadro"]) > ETICHETTA_VICINA:
                return [] if (n, k) in sole else out
            out.append(x.figura)
        return out
    di_chi = {s: attaccate(*s) for s in sole}
    quante = collections.Counter((n, j) for (n, _), jj in di_chi.items() for j in jj)
    certe = {(n, k): cose[n][jj[0]].figura for (n, k), jj in di_chi.items() if len(jj) == 1 and quante[n, jj[0]] == 1 and cose[n][jj[0]].figura}
    elenco = {s for n in cose if not any(x.figura for x in cose[n]) for ss in [[s for s in sole if s[0] == n]] if len(ss) > 1 for s in ss}
    for prima, dopo in zip(fila, fila[1:]):
        elenco |= {prima, dopo} if prima in sole and dopo in sole and not (prima in certe and dopo in certe) else set()
    sue = [(cose[n][k], x) for (n, k), x in certe.items() if (n, k) not in elenco]
    for c, x in sue:   # l'immagine va subito prima della sua didascalia, anche se la lettura ha un capoverso in mezzo
        x["nome"], x["posto"] = c.annuncia, c.dove
    usate = set().union(*nominate.values(), *(figure_nominate(c.annuncia) for c, _ in sue))
    chieste = []
    for n, k in sole:
        # nella sua pagina puo' essere anche di una tabella senza didascalia, dovunque sia, o della figura senza nome che le viene subito prima o dopo
        if (n, k) in elenco or di_chi[n, k] or figure_nominate(cose[n][k].annuncia) & usate or any(x.dubbia == "table" for x in cose[n]) or any(map(senza_nome, cose[n][max(0, k - 1):k + 2])):
            continue
        gruppi = [g for g in (al_bordo_della_pagina(n - 1, -1) if k == 0 else [], al_bordo_della_pagina(n + 1, 1) if k == len(cose[n]) - 1 else []) if g]
        chieste += [(cose[n][k].annuncia, gruppi[0])] if len(gruppi) == 1 else []
    volte = collections.Counter(id(x) for _, g in chieste for x in g)
    for nome, g in chieste:
        for x in g if all(volte[id(x)] == 1 for x in g) else ():
            x["nome"], x["lettera"] = nome, ", ".join(x.get("stampate", [])) if len(g) > 1 else ""


def un_immagine_per_pezzo(pagina_mineru: dict) -> list[dict]:
    """Le figure come la lettura le divide, ognuna con il suo riquadro: per una pagina che il programma non riesce a guardare."""
    fg, out = foglie_di(pagina_mineru), []
    for i in dict.fromkeys(k[0] for k, z in fg.items() if z["padre"] in ("image", "chart")):
        suoi = [k for k in fg if k[0] == i]
        nome = next((x for k in suoi if (x := nome_di_figura(testo_di(fg[k]["blocco"].get("content"))))), None)
        corpo = next((k for k in suoi if e_un_corpo(fg[k])), suoi[0])
        out.append({"pezzi": [i], "riquadro": fg[corpo]["bbox"], "posto": corpo, "nome": nome, "lettera": "", "a_pezzi": False})
    return out


def attaccata(c, r, altre, capoversi) -> bool:
    """Se una didascalia sta attaccata a un disegno: sopra o sotto, nella sua colonna, o di fianco, alla sua altezza; vicina, e con niente in mezzo. Di
    fianco puo' stare piu' lontana se un capoverso della pagina passa sotto tutti e due: se no sono due colonne."""
    for a, b in ((0, 1), (1, 0)):
        insieme, in_mezzo = min(c[a + 2], r[a + 2]) - max(c[a], r[a]), [0.0] * 4
        in_mezzo[a], in_mezzo[a + 2], in_mezzo[b], in_mezzo[b + 2] = max(c[a], r[a]), min(c[a + 2], r[a + 2]), min(c[b + 2], r[b + 2]), max(c[b], r[b])
        lontana = ETICHETTA_VICINA if not a or any(all(min(z[2], x[2]) - max(z[0], x[0]) > VUOTO for x in (c, r)) for z in capoversi) else VICINO
        if insieme >= 0.5 * min(c[a + 2] - c[a], r[a + 2] - r[a]) and distanza(c, r) <= lontana and not any(comune(x, in_mezzo) for x in altre):
            return True
    return False


def accanto_in_colonna(zona, r) -> bool:
    """Se la zona sta subito sotto la figura, o subito sopra: li' sta la sua didascalia."""
    return distanza(zona, r) <= VICINO and min(zona[2], r[2]) - max(zona[0], r[0]) >= 0.5 * min(zona[2] - zona[0], r[2] - r[0])


def oltre_la_colonna(zona, didascalia, righe: int) -> bool:
    """Se una zona sporge di molto da una didascalia di tante righe: se sono piu' d'una, lei e' larga quanto la sua colonna, e cio' che le sta sotto e ne esce
    e' il testo della pagina, come sotto una didascalia stretta di fianco al disegno. Un nome su una riga sola puo' avere sotto un testo piu' largo."""
    return righe > 1 and max(didascalia[0] - zona[0], zona[2] - didascalia[2]) > ETICHETTA_VICINA


def continua(zona, sopra) -> bool:
    """Se una zona sta subito sotto un'altra, nella sua colonna: di una didascalia e' il seguito."""
    return accanto_in_colonna(zona, sopra) and zona[1] >= sopra[3] - NELLA_ZONA


def figura_allargata(pg, fg: dict, chiave) -> list[float]:
    """Il riquadro di un pezzo allargato alle etichette che ha intorno, com'e' salvato in una mappa che non lo dice: con il testo
    del PDF che non sta in nessuna zona (neanche vicino), dista dal pezzo meno del 10% della pagina, e' piu' vicino a lui che a ogni
    altra zona, e non sta in testata o in piede di pagina."""
    fig, altre, out = fg[chiave]["bbox"], [z["bbox"] for k, z in fg.items() if k != chiave], [fg[chiave]["bbox"]]
    for n in range(len(pg.ch)):
        x, y = pg.cx[n], pg.cy[n]
        if pg.originale[n].isspace() or not pg.ch[n].strip() or not TESTA <= y <= PIEDE:
            continue
        d = distanza(fig, [x, y, x, y])
        if NELLA_ZONA <= d < ETICHETTA_VICINA and all(distanza(z, [x, y, x, y]) > max(d, NELLA_ZONA) for z in altre):
            out.append([pg.x0[n] - 0.005, y - pg.alt[n] / 2 - 0.005, pg.x1[n] + 0.005, y + pg.alt[n] / 2 + 0.005])
    return unione(out)


def _cresciuto(r, accanto, prende) -> list[float]:
    """Il contorno allargato a cio' che gli sta accanto, ognuno entro la sua distanza, finche' non prende altro."""
    cambia = True
    while cambia:
        cambia = False
        for limite, x in accanto:
            if parte_dentro(x, r) < 0.99 and distanza(r, x) <= limite and not prende(unione([r, x])):
                r, cambia = unione([r, x]), True
    return r


def _senza_tagli(foglio: Foglio, t: Testi, r, tratti, prende) -> list[float]:
    """Il contorno spostato di quel che serve perche' il bordo non tagli niente. Un'etichetta si prende intera, con tutte le sue righe, e
    cosi' un tratto che ne esce, se con loro non si prende altro testo; un testo della pagina che vi entra di poco si lascia fuori intero, se
    li' il disegno non ha niente da perdere. E' la sola ragione per cui il contorno e' piu' stretto di cio' che la lettura ha dato."""
    def dentro(x, r) -> bool:
        return r[0] <= x[0] and r[1] <= x[1] and x[2] <= r[2] and x[3] <= r[3]

    def porta_via(x, r, sue=()) -> bool:
        """Se allargandosi il contorno prende un testo che la lettura ha dato a se', o una riga che ha saltato, che non sono di quella scritta."""
        altri = [z for k, z in t.scritte.items() if not any(z[0] <= a <= z[2] and z[1] <= b <= z[3] for a, b in sue)]
        return prende(x) or _prende(x, [r], [*altri, *t.righe, *t.lunghe, *t.intere.values()], ())
    for _ in range(4):   # cio' che si prende puo' arrivare ad altro
        prima = r
        for x in tratti:   # di meno di una cella non si sa se esce
            if comune(x, r) and max(r[0] - x[0], r[1] - x[1], x[2] - r[2], x[3] - r[3]) > NELLA_ZONA and not porta_via(unione([r, x]), r):
                r = unione([r, x])
        for s in foglio.scritti:
            if not comune(s["riquadro"], r) or dentro(s["riquadro"], r):
                continue
            if not t.e_della_pagina(s):
                if any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for x, y in s["punti"]) and not porta_via(unione([r, s["riquadro"]]), r, s["punti"]):
                    r = unione([r, s["riquadro"]])
                continue
            for q in s["righe"] if t.nel_testo(s) else ():   # riga per riga, perche' un capoverso puo' girare intorno al disegno
                vuoti = []
                for lato, qui in enumerate((q[2], q[3], q[0], q[1]) if comune(q, r) else ()):   # fin dove quel lato torna per lasciarla fuori
                    resta, perso = [*r], [*r]
                    resta[lato], perso[(lato + 2) % 4] = qui, qui
                    # il cielo di una fotografia non fa contrasto: si torna indietro di poco
                    if abs(qui - r[lato]) <= VICINO and e_grande(resta) and not foglio.c_e_disegno(perso) \
                            and not any(comune(z, perso) for u in foglio.scritti if u is not s for z in u["righe"]):
                        vuoti.append((area(perso), resta))
                r = min(vuoti, default=(0, r))[1]
        if r == prima:
            break
    return r


# ---------------------------------------------------------------- cio' che nessuna immagine mostra

def _fanno_angolo(filetto, tratto) -> bool:
    """Se sono i due assi di un grafico: il tratto, troppo corto per essere un filetto, e' lungo almeno quanto un disegno e stretto, con le sue tacche,
    e tocca il filetto a un capo."""
    lungo = int(filetto[3] - filetto[1] > filetto[2] - filetto[0])   # il verso del filetto: 0 orizzontale, 1 verticale
    di = [filetto[lungo + 2] - filetto[lungo], tratto[lungo + 2] - tratto[lungo], tratto[3 - lungo] - tratto[1 - lungo]]
    return (not e_grande(filetto) and distanza(filetto, tratto) <= NELLA_ZONA and di[1] <= 0.2 * di[0] and di[2] >= INTERO[1 - lungo]
            and min(abs(tratto[lungo] - filetto[lungo]), abs(tratto[lungo + 2] - filetto[lungo + 2])) <= SI_TOCCANO)


def disegno_fuori(foglio: Foglio, pagina_mineru: dict, mostrati) -> list[dict]:
    """I disegni della pagina che nessuno dei riquadri mostrati porta: di ognuno il «bbox» da ritagliare, con le etichette e il bordo;
    l'«aspetto», che senza_i_ripetuti confronta fra una pagina e l'altra; e «in_testa» se comincia sopra il titolo del documento, dove una
    rivista mette i suoi loghi."""
    if not foglio.disegnata:
        return []
    t = foglio.testi(pagina_mineru)
    della_pagina = [k for k, z in t.fg.items() if not e_un_corpo(z) and k not in t.disegni and k not in t.nelle_immagini]
    coperti = [*mostrati, *(t.fg[k]["bbox"] for k in della_pagina)]
    segni = [x for x in foglio.isole(coperti) if not nelle_fasce(x["bbox"])]
    isole = [x for x in segni if x["celle"] > 2]
    della_carta = [x for x in foglio.immagini if al_bordo(x)]
    fondi = [*t.altrui.values(), *t.intere.values(), *t.righe, *mostrati]
    # di una riga che la lettura non ha dato, con un altro carattere, si guarda se sta sopra il disegno: allora e' sua
    lunghe = [z for z in t.lunghe if not foglio.scritta_sopra(z)]

    def un_fondo(r) -> bool:
        return sum(comune(z, r) for z in fondi) > FONDO * area(r)

    def ferma(r, altri=()):
        """Che cosa il contorno di quel disegno non deve prendere: il testo della pagina, le figure salvate e gli altri disegni."""
        non_suoi = [*t.altrui.values(), *t.righe, *lunghe, *t.scritte.values(), *map(_stretto, [*mostrati, *altri])]
        return lambda x: _prende(x, [r], non_suoi, t.intere.values())

    def ornamento(r) -> bool:
        """Se contorna solo un numero, come quello di un capitolo, o un titolo."""
        dentro = foglio.caratteri_in(r)
        titoli = [z["bbox"] for z in t.fg.values() if z["tipo"].endswith("_title")]
        scritto = "".join(foglio.pg.ch[n] for n in dentro)
        return bool(dentro) and (scritto.isdigit() and len(scritto) <= 3 or all(any(q[0] <= foglio.pg.cx[n] <= q[2] and q[1] <= foglio.pg.cy[n] <= q[3] for q in titoli) for n in dentro))
    # da dove si comincia: le zone di testo che sono un disegno; le isole grandi abbastanza; gli assi e le cornici di un grafico, che sono filetti
    # nei due versi con qualche segno dentro, o un filetto e un asse piu' corto che fa angolo con lui, con le loro tacche; e le immagini del PDF, che
    # possono essere sfumate e senza un tratto. Di una scansione l'immagine e' la pagina
    filetti = [x["bbox"] for x in foglio.isole(coperti, filetti=True) if not nelle_fasce(x["bbox"])]
    angoli = [unione([x, y["bbox"]]) for x in filetti for y in isole if _fanno_angolo(x, y["bbox"])]
    assi = [x for xx, quali in ((filetti, isole), (angoli, segni)) for x in xx if e_grande(x) and sum(distanza(y["bbox"], x) <= NELLA_ZONA for y in quali) > 4]
    immagini = [x for x in foglio.immagini if e_grande(x) and not t.scansione and foglio.c_e_disegno(x)]
    semi = [*t.disegni.values(), *sorted((x for x in (*(x["bbox"] for x in isole if x["celle"] >= CELLE and x["bbox"][2] - x["bbox"][0] >= LARGO and x["bbox"][3] - x["bbox"][1] >= ALTO), *assi, *immagini)
                                          if not al_bordo(x) and not un_fondo(x) and not any(parte_dentro(x, im) >= 0.9 for im in della_carta)), key=area, reverse=True)]

    def uno_solo(x, r) -> bool:
        """Se due disegni senza testo in mezzo sono uno: perche' sono vicini, o perche' sono alti uguale, uno accanto all'altro, e la fetta che li
        divide e' disegnata anche lei. Il filetto fra due colonne non la disegna."""
        a, b = sorted((x, r))
        fetta = max(abs(a[1] - b[1]), abs(a[3] - b[3])) < SI_TOCCANO / 2 and distanza(a, b) <= 2 * VICINO and foglio.c_e_disegno([a[2] + STRETTA, a[1], b[0] - STRETTA, a[3]], filetti=False)
        return (distanza(x, r) <= VICINO or fetta) and not ferma(r)(unione([x, r]))
    out = []
    for r in semi:
        if any(parte_dentro(r, x) > 0.9 for x in out):
            continue
        r = foglio.intero(r, ferma(r))
        # frammenti vicini, senza testo in mezzo, sono un disegno solo
        while vicini := next((x for x in out if uno_solo(x, r)), None):
            out.remove(vicini)
            r = foglio.intero(unione([r, vicini]), ferma(unione([r, vicini])))
        out.append(r)
    out = [r for r in out if not un_fondo(r) and not foglio.pochi_tratti(r, coperti) and not ornamento(r)]
    titolo = max((t.fg[k]["bbox"][3] for k in della_pagina if t.fg[k]["tipo"] == "doc_title"), default=0.0)

    def cresciuto(r, altri) -> list[float]:
        """Il disegno con cio' che ha accanto. Un'etichetta puo' essere vicina a un'altra, come il nome di un asse ai suoi numeri: si guarda di nuovo
        finche' ne prende."""
        prima = None
        while r != prima:
            prima, accanto = r, [(VICINO, x["bbox"]) for x in isole]
            # il bordo di un grafico e' un filetto lungo quanto lui, e non quanto la colonna; un asse, su cui i dati poggiano, li supera
            accanto += [(VICINO if x[2] - x[0] <= 1.2 * (r[2] - r[0]) and x[3] - x[1] <= 1.2 * (r[3] - r[1]) else NELLA_ZONA, x) for x in filetti
                        if x[2] - x[0] <= 3 * (r[2] - r[0]) and x[3] - x[1] <= 3 * (r[3] - r[1])]
            accanto += [(ETICHETTA_VICINA, x) for x in t.etichette(r, coperti + altri)]
            r = _cresciuto(r, accanto, ferma(r, altri))
        return r
    # cio' che sta fra due disegni e' piccolo per essere un disegno, e li unisce: crescendo si avvicinano
    k = 0
    while k < len(out):
        r = out[k] = cresciuto(out[k], out[:k] + out[k + 1:])
        if vicini := next((x for x in out if x is not r and uno_solo(x, r)), None):
            out, k = [x for x in out if x is not r and x is not vicini] + [unione([r, vicini])], 0
        else:
            k += 1
    out = [foglio.con_il_margine(_senza_tagli(foglio, t, r, [x["bbox"] for x in isole], ferma(r, [x for x in out if x is not r]))) for r in out]
    return [{"bbox": r, "aspetto": foglio.aspetto(r), "in_testa": r[1] < titolo} for r in sorted(out, key=lambda r: (r[1], r[0]))
            if e_grande(r) or any(e_grande(m) and distanza(r, m) < ETICHETTA_VICINA for m in mostrati)]


def disegno_nel_testo(foglio: Foglio, pagina_mineru: dict, mostrati) -> list[list[float]]:
    """I disegni che stanno dentro una zona di testo, e che nessuno dei riquadri mostrati porta: la lettura li ha presi per testo, la zona li
    copre, e nel testo non ne resta traccia. Li dicono gli oggetti del PDF che li' si vedono: piu' di POCHI_TRATTI tracciati con una
    curva o un lato obliquo, vicini fra loro, grandi insieme quanto un disegno; o un'immagine, o una sfumatura, grande cosi' e non coperta di
    caratteri. Un filetto, la linea di una frazione, una radice, una parentesi non bastano. Di una zona di cui il PDF non ha le lettere non
    si sa: possono essere disegnate anche loro. Di una tabella contano le fotografie e i disegni delle celle, e non i fondi, ne' l'immagine
    che e' la tabella."""
    if not foglio.disegnata:
        return []
    t, visti = foglio.testi(pagina_mineru), []
    grandi = [(k, z) for k, z in t.fg.items() if not e_un_corpo(z) and z["tipo"] not in DROP_TYPES and k not in t.disegni and e_grande(z["bbox"])]
    # le lettere di una tabella sono quelle fuori dai segni con cui la lettura la scrive
    scritte = [z["bbox"] for k, z in grandi if 2 * t.lettere[k] >= sum(c.isalnum() for c in re.sub(r"<[^>]*>", "", t.testo[k]))]
    tabelle = [z["bbox"] for _, z in grandi if z["tipo"] in ("table", "table_body")]
    for o in foglio.oggetti if scritte or tabelle else []:
        if not any(comune(o.riquadro, z) for z in (*scritte, *tabelle)):
            continue
        r = _che_si_vede(foglio.pagina, o)
        cella = next((z for z in tabelle if parte_dentro(r, z) >= 0.5), None)
        zone = scritte if cella is None or o.tipo == "tracciato" else [cella] if o.tipo == "immagine" and parte_dentro(cella, r) < 0.5 else []
        if not any(parte_dentro(r, z) >= 0.5 for z in zone) or any(parte_dentro(r, m) >= 0.5 for m in mostrati) or not foglio.c_e_disegno(r):
            continue
        scritto = sum((foglio.pg.x1[n] - foglio.pg.x0[n]) * foglio.pg.alt[n] for n in foglio.caratteri_in(r)) if o.tipo != "tracciato" else 0.0
        da_solo = o.tipo != "tracciato" and e_grande(r) and scritto < FONDO / 2 * area(r)
        if da_solo or o.tipo == "tracciato" and _tratti_dritti(foglio.pagina, o) is None:
            visti.append((r, da_solo))
    return [foglio.con_il_margine(_senza_tagli(foglio, t, r, [], lambda x: any(comune(x, _stretto(m)) for m in mostrati))) for r, suoi in _a_gruppi(visti)
            if e_grande(r) and (len(suoi) > POCHI_TRATTI or any(da_solo for _, da_solo in suoi))]


def _a_gruppi(cose: list[tuple]) -> list[tuple[list[float], list[tuple]]]:
    """Cio' che sta vicino, un oggetto dopo l'altro: ogni gruppo con il suo riquadro. Di ogni cosa il riquadro viene per primo."""
    out = []
    while cose:
        r, suoi, vicine = cose[0][0], [], True
        while vicine:
            vicine, lontane = [], []
            for x in cose:
                (vicine if distanza(x[0], r) < SI_TOCCANO else lontane).append(x)
            r, suoi, cose = unione([r, *(x[0] for x in vicine)]), suoi + vicine, lontane
        out.append((r, suoi))
    return out


def tabelle_disegnate(foglio: Foglio, pagina_mineru: dict) -> dict[int, list[float]]:
    """Le tabelle con un disegno o una fotografia in una cella, che scritte come testo non li mostrano: di ognuna il blocco, e il riquadro della sua
    immagine."""
    if not foglio.disegnata or not any(b["type"] == "table" for b in pagina_mineru.get("blocks", [])):
        return {}
    t = foglio.testi(pagina_mineru)
    return {i: foglio.con_il_margine(z["bbox"]) for (i, _), z in t.fg.items() if z["tipo"] in ("table", "table_body") and not t.scansione and _ha_disegni(foglio, z["bbox"])}


def _ha_disegni(foglio: Foglio, tabella) -> bool:
    """Se nelle celle di una tabella c'e' un disegno, che li' e' piccolo: un'immagine del PDF, che non sia la tabella intera; o tracciati con una curva
    o un lato obliquo, vicini fra loro, se almeno uno non e' sottile, come una parentesi o una graffa, e se non stanno in mezzo alle lettere, come i
    segni di una formula o il fondo di una riga; o piu' forme chiuse, ognuna per conto suo, perche' la sezione di un tubo puo' essere un rettangolo
    (_ha_forme). Un filetto, un fondo e le lettere disegnate no."""
    def nella_cella(r) -> bool:
        return r[2] - r[0] >= LARGO and r[3] - r[1] >= ALTO
    tracciati, storti = [], []
    for o in foglio.oggetti:
        if o.tipo == "sfumatura" or not comune(o.riquadro, tabella) or parte_dentro(r := _che_si_vede(foglio.pagina, o), tabella) < 0.5 or not foglio.c_e_disegno(r):
            continue
        if o.tipo == "immagine" and nella_cella(r) and parte_dentro(tabella, r) < 0.5:
            return True
        if o.tipo == "tracciato":
            tracciati.append(o)
            storti += [(r,)] * (_tratti_dritti(foglio.pagina, o) is None)
    for g, suoi in _a_gruppi(storti):
        lettere = foglio.caratteri_in(g)
        coperto = sum((foglio.pg.x1[n] - foglio.pg.x0[n]) * foglio.pg.alt[n] for n in lettere)
        if nella_cella(g) and any(min(r[2] - r[0], r[3] - r[1]) >= SPESSO for r, in suoi) and (len(lettere) <= POCHE_LETTERE or coperto < FONDO / 3 * area(g)):
            return True
    return _ha_forme(foglio, tracciati)


def _ha_forme(foglio: Foglio, tracciati) -> bool:
    """Se quei tracciati di una tabella disegnano almeno PIU_FORME forme: chiuse, con il loro contorno, e senza una lettera dentro. Il fondo di una
    cella vuota non ha contorno; la cella di una griglia tocca le altre, o un filetto, e di vicina in vicina si arriva alle lettere della tabella:
    una forma di un disegno, con cio' che la tocca, sta da sola."""
    linee, chiuse, celle, quante = [], [], set(), 0

    def in_mezzo(a, b) -> bool:
        """Se il primo contorno sta dentro il secondo, e lontano dai suoi lati: un disegno non tocca la cella che ha intorno."""
        return min(a[0] - b[0], a[1] - b[1], b[2] - a[2], b[3] - a[3]) >= TAGLIO
    for o in tracciati:
        for r, torna in _pezzi_di(foglio.pagina, o):
            sottile = min(r[2] - r[0], r[3] - r[1]) < FORMA
            linee += [r] * (o.contorno or sottile)
            chiuse += [r] * (o.contorno and torna and not sottile and not foglio.caratteri_in(r))
    for r in chiuse:
        if tuple(r) in celle:   # toccava una cella, e si e' gia' vista
            continue
        prima, sue = None, set()
        while r != prima and len(foglio.caratteri_in(r)) <= POCHE_LETTERE:
            toccate = [x for x in linee if distanza(x, r) < TAGLIO and not in_mezzo(x, r) and not in_mezzo(r, x)]
            prima, r, sue = r, unione([r, *toccate]), sue | {tuple(x) for x in toccate}
        if r != prima:
            celle |= sue
            continue
        quante += 1
        if quante == PIU_FORME:
            return True
    return False


def scritte_fuori(foglio: Foglio, pagina_mineru: dict, mostrati, nel_testo=()) -> list[dict]:
    """Le scritte di una figura che le immagini salvate non mostrano per intero: stanno nel disegno come la lettura l'ha dato, e in nessuna
    immagine, o il bordo di un'immagine le taglia. Di ognuna il «riquadro», i «caratteri», il «testo», l'«immagine» a cui manca, e l'«intera»,
    il riquadro che la porterebbe. nel_testo sono le zone che il testo porta gia'; ma un'etichetta di un disegno che gli sta attaccata nel testo e'
    lontana da lui. Non contano i testi della pagina, le testate, le note e le fasce di margine."""
    t, pg = foglio.testi(pagina_mineru), foglio.pg
    corpi = [z["bbox"] for z in t.fg.values() if e_un_corpo(z)]
    sue = {k for k in t.scritte if any(distanza(t.fg[k]["bbox"], m) <= VICINO and t.e_del_disegno(foglio, k, m) for m in mostrati)}
    altrove = [z["bbox"] for k, z in t.fg.items() if k in nel_testo and k not in sue or z["tipo"] in {*DROP_TYPES, "aside_text", "page_footnote"}]

    def dentro(n: int, r) -> bool:
        return r[0] <= pg.cx[n] <= r[2] and r[1] <= pg.cy[n] <= r[3]

    def si_legge(n: int, m) -> bool:
        """Se l'immagine mostra quel carattere: vicino al bordo si guarda dove arriva il suo inchiostro."""
        if not dentro(n, m) or min(pg.cx[n] - m[0], m[2] - pg.cx[n], pg.cy[n] - m[1], m[3] - pg.cy[n]) >= VUOTO:
            return dentro(n, m)
        c = foglio._scatola(pg.numero[n])
        return max(m[0] - c[0], m[1] - c[1], c[2] - m[2], c[3] - m[3]) <= TAGLIO
    out = []
    for s in foglio.scritti if mostrati else ():
        if nelle_fasce(s["riquadro"]) or t.nel_testo(s) or any(dentro(n, z) for n in s["quali"] for z in altrove):
            continue
        fuori = [n for n in s["quali"] if not any(si_legge(n, m) for m in mostrati)]
        if fuori and (len(fuori) < len(s["quali"]) or any(dentro(n, r) for n in fuori for r in (*corpi, *mostrati, *(t.fg[k]["bbox"] for k in sue)))):
            immagine = min(mostrati, key=lambda m: distanza(m, s["riquadro"]))
            out.append({"riquadro": s["riquadro"], "caratteri": s["quali"], "testo": "".join(pg.ch[n] for n in s["quali"]), "immagine": immagine,
                        "intera": foglio.con_il_margine(unione([immagine, s["riquadro"]]))})
    return out


def immagini_tagliate(foglio: Foglio, mostrati) -> list[dict]:
    """Le immagini del PDF che un'immagine salvata mostra quasi intere, e di cui il bordo lascia fuori una striscia disegnata: il titolo di un pannello, che li' e'
    un disegno anche lui, e nessun carattere lo dice. Di ognuna il «riquadro» della striscia, l'«immagine» che la taglia, e l'«intera»."""
    out = []
    for im in foglio.immagini:
        r = max(mostrati, key=lambda m: comune(im, m), default=None)
        if r is None or not 0.5 <= parte_dentro(im, r) < 1 or not e_grande(im):
            continue
        for lato in range(4):
            fuori = [*im]
            fuori[(lato + 2) % 4] = r[lato]   # cio' che l'immagine del PDF ha oltre quel lato
            if (im[lato] < r[lato] - TAGLIO if lato < 2 else im[lato] > r[lato] + TAGLIO) and foglio.c_e_disegno(_stretto(fuori, TAGLIO / 4), filetti=False) \
                    and not any(parte_dentro(fuori, m) >= 0.9 for m in mostrati):
                out.append({"riquadro": fuori, "immagine": r, "intera": foglio.con_il_margine(unione([r, im]))})
                break
    return out


def pannelli_altrui(pagina_mineru: dict, salvate: list[dict], stampate: list[dict]) -> list[dict]:
    """I pannelli di un'immagine salvata che possono essere di un'altra figura della pagina: la didascalia della loro non sta ne' nella loro colonna ne' alla
    loro altezza, e sotto di loro, con in mezzo solo altri disegni, c'e' quella di un'altra. Una figura larga due colonne puo' avere la didascalia sotto un
    pannello solo: il dubbio c'e' se la didascalia non sta in mezzo all'immagine, e comincia alla destra del pannello, o nomina meno pannelli di quanti
    l'immagine ne mostra, mentre quella dell'altra ne nomina di piu'. Delle immagini si danno il «nome», il «riquadro» e i «pezzi», i riquadri dei loro disegni;
    delle didascalie che la pagina stampa il «nome» e il «riquadro». Di ognuno i «pezzi», l'«immagine» che li mostra, l'«altra», il nome della figura di cui
    possono essere, e i due riquadri giusti se lo sono: «con», dell'altra con quei pezzi, e «senza», di questa senza; se sono tutti dell'altra di questa non
    resta niente, e i due sono lo stesso."""
    fg = foglie_di(pagina_mineru)
    zone = [(z["bbox"], t, numero_di_figura(t)) for z in fg.values() if not e_un_corpo(z) and z["tipo"] not in DROP_TYPES for t in [testo_di(z["blocco"].get("content"))]]
    dove = {n: unione([x["riquadro"], *(r for r, _, m in zone if m == n and comune(r, x["riquadro"]))]) for x in stampate for n in [numero_di_figura(x["nome"])]}
    testi, quanti = [r for r, _, n in zone if not n and e_grande(r)], collections.Counter()
    for x in salvate:
        quanti.update({n: len(x["pezzi"]) for n in figure_nominate(x["nome"])})

    def nominati(n: str) -> int:
        return max((len(lettere_nominate(t)) for r, t, m in zone if m == n and comune(r, dove[n])), default=0)

    def in_colonna(z, r) -> bool:
        return min(z[2], r[2]) - max(z[0], r[0]) >= 0.5 * min(z[2] - z[0], r[2] - r[0])
    out = []
    for x in salvate:
        nomi = figure_nominate(x["nome"])
        sua = dove.get(next(iter(nomi))) if len(nomi) == 1 else None
        if not sua or len(x["pezzi"]) < 2:
            continue
        certi, resto = [], list(x["pezzi"])
        while nuovi := [r for r in resto if in_colonna(sua, r) or min(sua[3], r[3]) - max(sua[1], r[1]) >= 0.5 * min(sua[3] - sua[1], r[3] - r[1]) or any(distanza(r, c) <= SI_TOCCANO for c in certi)]:
            certi, resto = certi + nuovi, [r for r in resto if r not in nuovi]
        per = collections.defaultdict(list)
        for r in resto:
            sotto = [(z[1], n) for n, z in dove.items() if n not in nomi and in_colonna(z, r) and z[1] >= r[3] - SI_TOCCANO and not any(in_colonna(t, r) and r[3] - SI_TOCCANO <= t[1] < z[1] for t in testi)]
            al_centro = abs(sua[0] + sua[2] - x["riquadro"][0] - x["riquadro"][2]) <= 2 * VICINO
            if sotto and not al_centro and (sua[0] >= r[2] - SI_TOCCANO or nominati(altra := min(sotto)[1]) > quanti[altra] and nominati(*nomi) < len(x["pezzi"])):
                per[min(sotto)[1]].append(r)
        for n, rr in per.items():
            # con le loro etichette, come la lettera del pannello
            via = unione([*rr, *(y["bbox"] for (i, _), y in fg.items() for j, z in fg.items() if j[0] == i and e_un_corpo(z) and z["bbox"] in rr and e_un_etichetta(testo_di(y["blocco"].get("content"))))])
            con = unione([via, *(y["riquadro"] for y in salvate if n in figure_nominate(y["nome"]))])
            restano = [r for r in x["pezzi"] if r not in rr]
            senza = unione(restano) if restano else con
            # l'immagine senza quei pezzi: da ogni lato arriva dove arrivava, o fin dove cominciano loro
            for lato, fin_qui in enumerate(x["riquadro"]) if restano else ():
                for a in (fin_qui, via[(lato + 2) % 4]):
                    if not comune(largo := [*senza[:lato], (min if lato < 2 else max)(senza[lato], a), *senza[lato + 1:]], via):
                        senza = largo
                        break
            out.append({"pezzi": rr, "immagine": x["riquadro"], "altra": next(y["nome"] for y in stampate if numero_di_figura(y["nome"]) == n),
                        "con": con, "senza": senza})
    return out


def nome_sconosciuto(testo: str) -> str | None:
    """Il nome con cui comincia una didascalia, se e' una parola con un numero che il programma non sa essere di una figura o di una tabella: «Grafico 3. Il
    gel». Un testo di poche parole, «Case 1: slow», puo' essere il titolo di un disegno. Dove le lettere sono staccate puo' esserlo anche il numero, «F I G U R E 2 . 1»."""
    m = re.match(r"[\W_]*([^\W\d_]{3,14}\.?\s*(?:[A-Z]{1,2}[.-]?)?\d{1,3}(?:[.\-–]\d{1,3})*|[^\W\d_](?:\s[^\W\d_]){2,13}\.?\s*(?:[A-Z]{1,2}[.-]?)?\d(?:\s?\d){0,2}(?:\s?[.\-–]\s?\d(?:\s?\d){0,2})*)"
                 r"(?=\s*[.:|)–—]|[*_]*\s+[A-Z])", testo)
    return m[1] if m and not e_un_etichetta(testo) and not numero_di_figura(testo) and not TAB_RE.match(testo) else None


def nomi_sconosciuti(pagina_mineru: dict, salvate: list[dict]) -> list[dict]:
    """Le immagini salvate senza un nome, grandi come una figura, che hanno attaccata una didascalia con un nome che il programma non conosce (nome_sconosciuto):
    di ognuna l'«immagine», il «nome», e il «riquadro» della didascalia. Delle immagini si danno il «riquadro» e i «blocchi» della lettura."""
    fg, out = foglie_di(pagina_mineru), []
    for x in salvate:
        for k, z in fg.items() if e_grande(x["riquadro"]) else ():
            sua = k[0] in x["blocchi"] and not e_un_corpo(z)
            if (sua or z["tipo"] == "text" and attaccata(z["bbox"], x["riquadro"], [y["bbox"] for j, y in fg.items() if j != k and j[0] not in x["blocchi"]], ())) \
                    and (nome := nome_sconosciuto(testo_di(z["blocco"].get("content")))):
                out.append({"immagine": x["riquadro"], "nome": nome, "riquadro": z["bbox"]})
                break
    return out


def senza_i_ripetuti(per_pagina: dict[int, list[dict]]) -> dict[int, list[list[float]]]:
    """I riquadri del disegno rimasto fuori, pagina per pagina, senza cio' che sta in testa al documento e cio' che si ripete uguale
    nello stesso posto di due pagine: e' della rivista o del libro, come un logo, e non una figura."""
    tutti = [(p, x) for p, xx in per_pagina.items() for x in xx]

    def uguale(x: dict, y: dict) -> bool:
        a, b = x["aspetto"], y["aspetto"]
        return max(abs(p - q) for p, q in zip(x["bbox"], y["bbox"])) < 0.01 and sum(abs(p - q) for p, q in zip(a, b)) <= UGUALI * max(sum(a), sum(b))
    return {p: [x["bbox"] for x in xx if not x["in_testa"] and not any(q != p and uguale(x, y) for q, y in tutti)] for p, xx in per_pagina.items()}


def formula_disegnata(pagina_mineru: dict, nominate: set[str]) -> int | None:
    """Il blocco di una figura che la lettura ha preso per una formula: sta attaccato sopra una didascalia «Fig. N» data come testo, che non ha
    un'immagine fra le figure nominate in questa pagina e in quelle accanto, e una formula senza numero."""
    blocchi = pagina_mineru.get("blocks", [])
    numeri = [b["bbox"] for b in blocchi if b["type"] == "text" and re.fullmatch(r"\(\s*\d+(?:\.\d+)*[a-z]?\s*\)", testo_di(b.get("content")).strip())]
    for d in blocchi:
        if d["type"] == "text" and (n := figura_annunciata(testo_di(d.get("content")))) and n not in nominate:
            for i, b in enumerate(blocchi):
                if b["type"] == "equation" and accanto_in_colonna(d["bbox"], b["bbox"]) and d["bbox"][1] >= b["bbox"][3] - SI_TOCCANO \
                        and not re.search(r"\\tag|\(\s*\d+(?:\.\d+)*[a-z]?\s*\)\s*$", testo_di(b.get("content"))) and not any(distanza(x, b["bbox"]) <= SI_TOCCANO for x in numeri):
                    return i
    return None


def didascalie_stampate(foglio: Foglio, pagina_mineru: dict, mostrati=()) -> list[dict]:
    """Le didascalie di figura che la pagina stampa, lette dai caratteri del PDF: di ognuna il «nome», e della riga che lo porta il «riquadro» e i
    «caratteri». E' una riga che comincia come una didascalia, e non una del testo che comincia con un rimando: non segue una riga intera dello stesso
    carattere, e se ha il carattere del testo della pagina sta attaccata a un disegno. In fondo alla pagina una didascalia puo' stare nella fascia del
    piede."""
    pg = foglio.pg
    if not re.search(_FIGURA, "".join("".join(pg.ch).split()), re.I):
        return []
    t = foglio.testi(pagina_mineru)
    testi = [z["bbox"] for z in t.fg.values() if z["tipo"] in ("text", "list")]
    disegni = [*mostrati, *foglio.immagini, *(z["bbox"] for z in t.fg.values() if e_un_corpo(z))]
    righe = [(unione([pg.x0[n], pg.cy[n] - pg.alt[n] / 2, pg.x1[n], pg.cy[n] + pg.alt[n] / 2] for n in riga), foglio.carattere_di(riga), riga) for riga in righe_di(pg, foglio.scritte)]

    def segue(r, di) -> bool:
        """Se la riga ne ha un'altra subito sopra, lunga almeno quanto lei e con il suo carattere: continua un capoverso. I numeri di un asse non lo sono."""
        sopra = [q for q, suo, _ in righe if q is not r and q[1] < r[1] and r[1] - q[3] <= 0.5 * (r[3] - r[1]) and uguali(suo, di) and min(q[2], r[2]) > max(q[0], r[0])]
        return bool(sopra) and unione(sopra)[0] <= r[0] + VICINO and unione(sopra)[2] >= r[2] - VICINO
    out = []
    for r, di, riga in righe:
        testo = testo_della_riga(pg, riga)
        if figura_annunciata(testo) and testo[0] != "(" and not segue(r, di) and (not uguali(t.corpo, di) or any(attaccata(r, d, [z for z in testi if parte_dentro(r, z) < 0.5], testi) for d in disegni)):
            out.append({"nome": nome_di_figura(testo), "riquadro": r, "caratteri": riga})
    return out


def e_intero(r, mostrati) -> bool:
    """Se cio' che resta fuori e' un disegno intero, che la lettura ha saltato, e non un pezzo di una figura che le sta accanto."""
    return e_grande(r) and all(distanza(r, m) > VICINO for m in mostrati)


def posto_nel_testo(r, pagina_mineru: dict, prese=()) -> tuple[int, str | None]:
    """Dove va nel testo un disegno che la lettura ha saltato: davanti a quale blocco, e il suo nome, «Fig. N». E' la didascalia che gli
    sta accanto, se la lettura l'ha data come testo e non e' una delle prese, i blocchi con la didascalia di un'altra figura: quella di sotto prima
    di quella di sopra. Se no il primo blocco che gli sta sotto nella stessa colonna, o la fine della colonna."""
    blocchi = pagina_mineru.get("blocks", [])
    sue = [i for i, b in enumerate(blocchi) if b["type"] == "text" and i not in prese and DIDASCALIA_COME_TESTO.match(testo_di(b.get("content"))) and accanto_in_colonna(b["bbox"], r)]
    if sue:
        i = min(sue, key=lambda i: blocchi[i]["bbox"][1] < r[1])
        return i, nome_di_figura(testo_di(blocchi[i].get("content")))
    colonna = [i for i, b in enumerate(blocchi) if min(b["bbox"][2], r[2]) > max(b["bbox"][0], r[0]) and b["type"] not in DROP_TYPES]
    sotto = [i for i in colonna if blocchi[i]["bbox"][1] >= r[3] - 0.01]
    return (sotto[0] if sotto else colonna[-1] + 1 if colonna else len(blocchi)), None

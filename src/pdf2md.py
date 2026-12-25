"""pdf2md.py - converte un PDF nativo in Markdown usando MinerU.

Uso (con il Python dell'ambiente MinerU):
    <python di MinerU> src/pdf2md.py <cartella-documento\\file.pdf> [--rifai] [--da-capo]

Quando la persona ha cominciato il controllo il .md e' la fonte (riscrivi.py): non si rigenera dalla lettura, e un lancio
porta nel testo com'e' le sole correzioni confermate dopo l'ultimo. --da-capo riparte dalla lettura: il .md e le
riscritture della persona restano in _raw, con la data nel nome.

Il PDF deve stare gia' nella sua cartella documento. Lo script produce, nella stessa cartella:
    index.md      scheda del documento: collegamento al PDF, impronta SHA-256, sommario
    index-righe-tolte.txt   solo se nel sommario di index.md c'erano righe non scritte dal programma, o
                  nella testata una riga dello stato della verifica che porta testo non suo e che il
                  programma non sa rimettere: la riscrittura le toglie, e quelle righe si salvano qui e
                  si dicono in _raw\\avvisi.txt (in un libro, in _raw\\avvisi-<sezione>.txt)
    testo.md      il testo in Markdown (articoli e riviste)
    figures\\  formulas\\  tables\\   ritagli PNG presi dal PDF originale
    _raw\\correzioni-libere-esito.json   quali correzioni libere della persona sono entrate nel testo e quali no
    _raw\\         uscita grezza di MinerU, piu' scartati.txt e avvisi.txt per il controllo, e
                  indice-scritto.md, index.md come il programma l'ha generato, per riconoscere al
                  giro dopo le righe che non sono sue

Regole generali (valgono per ogni PDF):
    - solo Markdown standard, niente HTML (tranne i segni di pagina <!-- p. N -->);
    - intestazioni, pie' di pagina, scritte che fanno parte del disegno di una figura e
      cio' che la lettura ha scritto di una pagina bianca, tolti e annotati in _raw\\scartati.txt;
    - una scritta di traverso nel margine di lato, come il timbro di chi ha scaricato il file, in una nota in fondo a ogni pagina che la porta, con il testo del PDF;
    - tabelle in Markdown, con le intestazioni unite "sciolte" in ogni colonna; nell'intestazione stanno i nomi delle colonne, nel
      corpo tutto il resto, anche il titolo della tabella e quelli dei gruppi di righe, e nessuna cella si perde;
    - formule separate una per una con il loro numero; le cifre non vengono mai cambiate
      (lo script lo controlla e annota ogni anomalia in _raw\\avvisi.txt);
    - nessuna correzione dei simboli specifica del PDF: quella, se serve, e' un passo a parte;
    - la cima di una colonna, accanto a un riassunto largo, che la lettura da' prima del testo che continua, va dopo di lui;
    - un capoverso che gira intorno a un disegno, e che la lettura divide, torna uno, con il disegno dopo; e una riga del testo che la lettura ha
      attaccato a una didascalia torna nel testo, con il paragrafo rimasto a meta' se lo continua;
    - di un posto che la lettura ha dato due volte resta una lettura sola, quella che dice cio' che il testo del PDF porta li';
      l'altra va fra gli scartati.
"""

import argparse
import collections
import datetime
import difflib
import hashlib
import html as html_mod
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from html.parser import HTMLParser
from pathlib import Path

import pypdfium2 as pdfium

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure  # noqa: E402  (quali figure ha una pagina, e il contorno di ognuna, lo dice un posto solo)
from figure import DROP_TYPES, FIG_RE  # noqa: E402  (FIG_RE la usa anche candidati.py)
from luoghi import AMBIENTE_MINERU, MINERU_KIT  # noqa: E402
from persona import gia_nel_posto, leggi_json, scritta_da_una_regola  # noqa: E402  (il posto che legge gia' il dopo si riconosce in un modo solo)
import riscrivi  # noqa: E402  (se il .md e' gia' la fonte lo dice il suo file, letto in un modo solo)
TIER = "standard"
SCALE = 3  # resa dei ritagli: 3 x 72 = 216 dpi
PAD = 0.004  # margine attorno ai ritagli, in frazione di pagina
MARGIN_TOP, MARGIN_BOTTOM = 0.045, 0.925  # fasce di intestazione e pie' di pagina
MARGIN_SIDE = 0.08  # la fascia di lato, a sinistra e a destra: vi sta il timbro di chi ha archiviato o scaricato il file

LABELS = {
    "en": {"crop": "image from the original PDF", "pdf": "Original PDF", "pages": "Pages",
           "contents": "Contents", "text": "Text", "figures": "Figures", "tables": "Tables",
           "equations": "Equations", "converted": "Converted", "figure": "Figure",
           "table": "Table", "nocap": "Figure without caption", "tnocap": "Table without caption",
           "verification": "Verification"},
    "it": {"crop": "immagine dal PDF originale", "pdf": "PDF originale", "pages": "Pagine",
           "contents": "Sommario", "text": "Testo", "figures": "Figure", "tables": "Tabelle",
           "equations": "Formule", "converted": "Convertito", "figure": "Figura",
           "table": "Tabella", "nocap": "Figura senza didascalia", "tnocap": "Tabella senza didascalia",
           "verification": "Verifica"},
}

avvisi: list[str] = []
scartati: list[str] = []


# ---------------------------------------------------------------- MinerU

def leggi_lettura(f: Path) -> dict:
    """Una lettura di MinerU, dal suo file. Una meta' di coppia surrogata rimasta sola, «\\ud835», non e' un carattere, e nessun file
    di testo la puo' portare: diventa «�», un carattere che non si legge."""
    testo = f.read_text(encoding="utf-8")
    lettura = json.loads(testo)
    if re.search(r"\\u[dD][89a-fA-F]", testo):
        lettura = json.loads(json.dumps(lettura, ensure_ascii=False).encode("utf-16", "surrogatepass").decode("utf-16", "replace"))
    return lettura


def esegui_mineru(pdf: Path, raw: Path, rifai: bool, pagine: str | None = None,
                  nome: str | None = None) -> Path:
    out = raw / (f"mineru-{nome}" if nome else "mineru")
    middle = out / "middle_json.json"
    if middle.exists() and not rifai:
        return out
    raw.mkdir(parents=True, exist_ok=True)
    zip_path = raw / f"{nome or pdf.stem}.zip"
    cmd = [str(MINERU_KIT), "parse", str(pdf), "-o", str(zip_path), "-f", "zip", "--tier", TIER]
    if pagine:
        cmd += ["-p", pagine]
    env = dict(os.environ, **AMBIENTE_MINERU)
    print("MinerU:", " ".join(cmd))
    subprocess.run(cmd, check=True, env=env)
    if out.exists():
        shutil.rmtree(out)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(out)
    return out


# ---------------------------------------------------------------- testo

def pulisci(s: str) -> str:
    s = s.replace("\ufffe", "").replace("\u00ad", "")
    # un carattere del PDF senza codice valido (il puntino di \u1e41, la barra di \u2260...) arriva come carattere
    # di controllo, invisibile: si scrive "\ufffd", cosi' si vede e la verifica lo segnala
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "\ufffd", s)
    return re.sub(r"[\u00a0\u2000-\u200a\u202f\u205f]", " ", s)  # spazi tipografici -> spazio


def inline(items) -> str:
    """Trasforma il contenuto di un blocco in testo Markdown."""
    if items is None:
        return ""
    if isinstance(items, str):
        return pulisci(items).replace("$", r"\$")
    out = []
    for it in items:
        t = it.get("type")
        c = it.get("content", "")
        if t == "text":
            out.append(inline(c))
        elif t == "equation_inline":
            out.append(f"${pulisci_latex(c)}$")
        elif t == "hyperlink":
            out.append(f"[{inline(c)}]({it.get('url', '')})")
        else:
            avvisi.append(f"elemento in linea sconosciuto '{t}': reso come testo")
            out.append(inline(c))
    return "".join(out).replace("$$", "$ $")  # due formule attaccate non devono sembrare "$$"


def paragrafo(s: str) -> str:
    return re.sub(r"[ \t]+", " ", s.replace("\n", " ")).strip()


# ---------------------------------------------------------------- formule

def cifre(s: str) -> str:
    return "".join(re.findall(r"\d", s))


def pulisci_latex(s: str) -> str:
    s = pulisci(s)
    s = re.sub(r"(?<=\d)\s+(?=\d)", "", s)            # "0 0 2 7" -> "0027"
    s = re.sub(r"(?<=\d)\s*\.\s*(?=\d)", ".", s)      # "0. 0027" -> "0.0027"
    s = re.sub(r"(?<![\w}\s])\s*\.\s+(?=\d)", ".", s)  # "+. 3847" -> "+.3847"
    s = re.sub(r"\s*([_^])\s*", r"\1", s)              # "T _ {R}" -> "T_{R}"
    prima_delle_barre = len(DELIMITATORE.findall(s))
    s, n = barre_di_valutazione(s)
    if n:
        avvisi.append(f"formula: barre di valutazione aperte senza barra a sinistra, {n}: {s[:60]}")
    if len(DELIMITATORE.findall(s)) < prima_delle_barre:
        avvisi.append(f"formula: tolta la barra in fondo che chiudeva la barra d'apertura: {s[-60:]}")
    return re.sub(r"\s+", " ", s).strip()


# «\left» o «\right» con il loro delimitatore: un carattere, o un comando come «\vert»
DELIMITATORE = re.compile(r"\\(left|right)\s*(\\[A-Za-z]+|\\.|[^\sA-Za-z])")
BARRA = ("|", "\\vert", "\\lvert", "\\rvert")
def limiti(s: str, i: int) -> tuple[str | None, str | None]:
    """Il pedice e l'apice che seguono la posizione i, in qualunque ordine: un gruppo fra graffe, anche con graffe
    dentro, un comando o un carattere. None dove non ci sono."""
    sotto = sopra = None
    for _ in range(2):
        while i < len(s) and s[i].isspace():
            i += 1
        if i >= len(s) or s[i] not in "_^" or (s[i] == "_" and sotto is not None) or (s[i] == "^" and sopra is not None):
            break
        segno, i = s[i], i + 1
        while i < len(s) and s[i].isspace():
            i += 1
        if i < len(s) and s[i] == "{":
            prof, j = 0, i
            while j < len(s):
                prof += {"{": 1, "}": -1}.get(s[j], 0)
                j += 1
                if prof == 0:
                    break
            arg, i = s[i + 1:j - 1], j
        else:
            m = re.match(r"\\[A-Za-z]+|\\.|.", s[i:]) if i < len(s) else None
            arg, i = (m.group(), i + m.end()) if m else ("", i)
        if segno == "_":
            sotto = arg
        else:
            sopra = arg
    return sotto, sopra


def di_valutazione(sotto: str | None, sopra: str | None) -> bool:
    """I limiti sono quelli di una barra di valutazione quando il pedice dice dove si valuta: «_{x = L}»,
    «_{\\eta \\rightarrow \\infty}». Senza «=» ne' una freccia il pedice non si distingue dall'indice di un valore
    assoluto o di una norma: i due estremi, «_{0}^{\\delta}», stanno come una norma alla potenza, «_{L^{p}}^{p}», e un
    punto della griglia, «_{m, n}», come gli indici «_{m, p}». Li' la barra resta, e la persona la segnala, salvo
    dove le barre racchiudono un'uguaglianza (uguale_in_superficie)."""
    return sotto is not None and bool(re.search(r"=|\\(?:to|rightarrow|longrightarrow|searrow|nearrow)(?![A-Za-z])",
                                                sotto))


# Come uguale_in_superficie legge cio' che sta fra le due barre: le coppie che aprono e chiudono un gruppo, ognuna con
# la sua chiusura; i comandi che scrivono parole o aprono un ambiente; le barre sciolte; e i pezzi in cui la formula
# si divide - un «\left» o un «\right» con il suo delimitatore, un comando, un carattere protetto, una parentesi, una
# barra, un «=»
COPPIE = {"{": "}", "(": ")", "[": "]", "\\{": "\\}", "\\lbrace": "\\rbrace", "\\lbrack": "\\rbrack",
          "\\langle": "\\rangle", "\\lvert": "\\rvert", "\\lVert": "\\rVert", "\\lceil": "\\rceil",
          "\\lfloor": "\\rfloor"}
PAROLE = re.compile(r"\\(?:[a-z]*text[A-Za-z]*|math(?:rm|it|bf|sf|tt|normal)|operatorname|[a-z]*box|rm|it|bf|sf|tt"
                    r"|begin|end)")
BARRE_SCIOLTE = ("|", "\\|", "\\vert", "\\Vert", "\\mid")
SUPERFICIE = re.compile(r"\\(left|right)\s*(?:\\[A-Za-z]+|\\.|[^\sA-Za-z])|\\[A-Za-z]+|\\.|[{(\[})\]=|]")


def uguale_in_superficie(dentro: str) -> bool:
    """Fra le due barre c'e' un «=» che non sta in un gruppo fra graffe, fra parentesi o fra un «\\left» e il suo
    «\\right»: le barre racchiudono un'uguaglianza. Un valore assoluto e una norma racchiudono un'espressione, mai
    un'uguaglianza: con i limiti dopo la barra di destra, quella e' una barra di valutazione qualunque limite porti.
    La regola decide solo dove legge la formula per intero. Dove non la legge il «=» non dice abbastanza, e la barra
    resta: un gruppo che non si chiude con la sua chiusura, o che si chiude senza essersi aperto; una barra sciolta
    fra le due, che non si sa se apre o chiude; un comando che scrive parole o apre un ambiente, a qualunque livello."""
    pila, trovato = [], False
    for m in SUPERFICIE.finditer(dentro):
        x = m.group()
        if m.group(1) == "left":
            pila.append("\\right")  # un «\\left» con il suo delimitatore, qualunque sia, lo chiude un «\\right»
        elif m.group(1) == "right":
            if not pila or pila.pop() != "\\right":
                return False
        elif x in COPPIE:
            pila.append(COPPIE[x])
        elif x in COPPIE.values():
            if not pila or pila.pop() != x:
                return False
        elif x in BARRE_SCIOLTE or PAROLE.fullmatch(x):
            return False
        elif x == "=" and not pila:
            trovato = True
    return trovato and not pila


# dove una formula apre e dove chiude, dentro un tratto che puo' portarne il testo attorno: all'inizio o dopo i suoi
# «$», alla fine o prima dei suoi «$»
APRE_LA_FORMULA = re.compile(r"(?:^|\$)\s*$")
CHIUDE_LA_FORMULA = re.compile(r"\s*(?:$|\$)")


def barre_di_valutazione(s: str) -> tuple[str, int]:
    """La barra di valutazione, «\\frac{dT}{dx} \\right|_{x = 0}», sulla pagina e' una barra sola, a destra, con i suoi
    limiti. Il LaTeX vuole un «\\right» accoppiato a un «\\left», e MinerU apre il gruppo con un «\\left|», che si
    disegna come una seconda barra all'inizio che la pagina non ha. Un «\\left|» il cui «\\right|» porta i limiti di
    una valutazione (di_valutazione), o che racchiude un'uguaglianza e porta un limite qualunque
    (uguale_in_superficie), diventa «\\left.», il delimitatore che non si vede. Ogni altro «\\left| … \\right|» - senza
    limiti, o che racchiude un'espressione e porta il solo apice o un indice semplice - e' un valore assoluto, o una
    barra che va guardata sulla pagina, e resta. Rende il LaTeX e quante barre ha cambiato.
    MinerU chiude a volte la sua barra d'apertura con una barra in fondo alla formula, «\\right|» o «\\right\\vert»,
    dopo la barra di valutazione vera: la barra d'apertura si accoppia allora con quella vera, e quella in fondo resta
    senza compagna. Quando la barra che apre la formula diventa «\\left.», o lo e' gia' diventata, una barra senza
    compagna e senza limiti che chiude la formula era la sua chiusura, e si toglie con lei. La formula puo' arrivare
    con i suoi «$» e con il testo attorno, come nel tratto di una correzione: apre e chiude dove stanno i «$»."""
    pila, da_cambiare, in_testa, spaiate = [], [], False, []
    for m in DELIMITATORE.finditer(s):
        if m.group(1) == "left":
            pila.append(m)
        elif pila:
            sinistro = pila.pop()
            if sinistro.group(2) in BARRA + (".",) and m.group(2) in BARRA:
                sotto, sopra = limiti(s, m.end())
                if di_valutazione(sotto, sopra) or ((sotto is not None or sopra is not None)
                                                    and uguale_in_superficie(s[sinistro.end():m.start()])):
                    if sinistro.group(2) in BARRA:
                        da_cambiare.append(sinistro)
                    in_testa = in_testa or bool(APRE_LA_FORMULA.search(s[:sinistro.start()]))
        elif m.group(2) in BARRA:
            spaiate.append(m)
    in_fondo = [m for m in spaiate if CHIUDE_LA_FORMULA.match(s[m.end():]) and limiti(s, m.end()) == (None, None)]
    if in_testa and in_fondo:
        m = in_fondo[0]
        s = s[:m.start()].rstrip() + s[m.end():].lstrip()
    for m in sorted(da_cambiare, key=lambda x: x.start(), reverse=True):
        s = s[:m.start()] + "\\left." + s[m.end():]
    return s, len(da_cambiare)


NUM_TEXT_RE = re.compile(r"(\\q?quad\s*)?\\text\s*\{\s*\(\s*(\d+[a-z]?)\s*\)\s*\}")
TAG_RE = re.compile(r"\\tag\s*\{\s*(\d+[a-z]?)\s*\}")


def formula(latex: str, numeri_extra: list[str]) -> list[tuple[str, str | None]]:
    """Restituisce [(latex, numero)]; divide i blocchi che contengono piu' formule numerate."""
    numeri = [m.group(2) for m in NUM_TEXT_RE.finditer(latex)]
    numeri += TAG_RE.findall(latex)
    numeri += numeri_extra
    corpo = TAG_RE.sub("", NUM_TEXT_RE.sub("", latex))
    # un \tag{...} che non e' un numero e' un pezzo rotto della lettura: si toglie solo se le sue
    # lettere e cifre sono gia' tutte, nello stesso ordine, subito prima (un doppione)
    m = re.search(r"\\tag\s*\{", corpo)
    if m:
        resto = re.sub(r"\\[a-zA-Z]+|[^A-Za-z0-9]", "", corpo[m.end():])
        prima_t = re.sub(r"\\[a-zA-Z]+|[^A-Za-z0-9]", "", corpo[:m.start()])
        if resto and prima_t.endswith(resto):
            avvisi.append(f"formula: tolto un \\tag rotto che ripeteva '{resto}': {corpo[m.start():][:40]}")
            corpo = corpo[:m.start()].rstrip()
        else:
            avvisi.append(f"formula: \\tag rotto lasciato com'e', controllare: {corpo[m.start():][:40]}")
    prima = cifre(corpo)
    corpo = pulisci_latex(corpo)
    if cifre(corpo) != prima:
        avvisi.append(f"formula: cifre cambiate dalla pulizia, controllare: {latex[:80]}")

    m = re.fullmatch(r"\\left\s*\|(.*)\\right\s*\|", corpo, re.S)
    if m and "=" in m.group(1):
        corpo = m.group(1).strip()
        avvisi.append(f"formula: tolte le barre | | attorno all'intera uguaglianza: {corpo[:60]}")

    visti = []
    for n in numeri:
        if n not in visti:
            visti.append(n)
    numeri = sorted(visti, key=lambda n: (int(re.match(r"\d+", n).group()), n))

    if len(numeri) > 1:
        m = re.fullmatch(r"\\begin\{array\}\{[^}]*\}(.*)\\end\{array\}", corpo, re.S)
        if m:
            righe = [r.strip() for r in re.split(r"\\\\", m.group(1)) if r.strip()]
            gruppi: list[list[str]] = []
            for r in righe:
                if "=" in r or not gruppi:
                    gruppi.append([r])
                else:
                    gruppi[-1].append(r)
            if len(gruppi) == len(numeri):
                return [(allinea(g), n) for g, n in zip(gruppi, numeri)]
        avvisi.append(f"formula con piu' numeri {numeri} non divisibile: lasciata intera")
        return [(corpo, ", ".join(numeri))]
    return [(corpo, numeri[0] if numeri else None)]


def allinea(righe: list[str]) -> str:
    if len(righe) == 1:
        return righe[0].replace("&", "").strip()
    prima = righe[0].replace("&", "").strip().replace("=", "&=", 1)
    altre = [r"&\quad " + r.replace("&", "").strip() for r in righe[1:]]
    return r"\begin{aligned} " + r" \\ ".join([prima] + altre) + r" \end{aligned}"


# ---------------------------------------------------------------- tabelle

class TabellaHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.righe: list[list[tuple[str, int, int]]] = []
        self.cella: list[str] | None = None
        self.span = (1, 1)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self.righe.append([])
        elif tag in ("td", "th"):
            self.cella = []
            self.span = (int(a.get("colspan", 1) or 1), int(a.get("rowspan", 1) or 1))
        elif tag == "br" and self.cella is not None:
            self.cella.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cella is not None:
            if not self.righe:
                self.righe.append([])
            self.righe[-1].append(("".join(self.cella), *self.span))
            self.cella = None

    def handle_data(self, data):
        if self.cella is not None:
            self.cella.append(data)


# un valore, e non il nome di una colonna: comincia con un numero, «30 °C», «8 to 20», «120 × 80», «± 0.3», o e' cio' che ne tiene il posto, «—», «N/A»
VALORE_RE = re.compile(r"[\s$({\[]*(?:(?:[-+\u2212\u2013\u00b1<>\u2264\u2265~\u223c\u2248=]|\\(?:pm|mp|sim|simeq|approx|leq?|geq?|lt|gt)\b)\s*)*[.,]?\d"
                       r"|\s*(?:[-\u2212\u2013\u2014\u221e]|\$\\infty\$|[Nn][./]\s?[AaDd]\.?)\s*$")
# un'unita' sola, «(h)», e un nome che finisce con la sua, «Speed (m/s)»: un numero fra parentesi e' una citazione, o un anno
UNITA_RE = re.compile(r"\s*[(\[].*[)\]]\s*")
CON_UNITA_RE = re.compile(r"[(\[]\s*[^\d\s()\[\]][^()\[\]]*[)\]]\$?\s*$")


def righe_di_testa(griglia: dict[tuple[int, int], tuple[str, tuple[int, int]]]) -> range:
    """Quali righe sono l'intestazione: la prima, o, se quella e' il titolo della tabella, i nomi delle colonne che le stanno sotto; e quelle che le seguono, se
    almeno due indizi le legano alla testa. Tutto il resto e' corpo: un nome che vi finisce e' un'imperfezione che si vede, un dato nell'intestazione e' un
    errore che non si vede."""
    nr, nc = (max(k[q] for k in griglia) + 1 for q in (0, 1))
    tabella = [[griglia.get((r, c), ("", (r, c))) for c in range(nc)] for r in range(nr)]
    # di ogni riga, le celle piene che vi cominciano, con la loro colonna
    sue = [{da[1]: t for t, da in riga if t and da[0] == r} for r, riga in enumerate(tabella)]
    arriva = {da: r for (r, _), (_, da) in sorted(griglia.items())}   # l'ultima riga di ogni cella

    def valore(t: str) -> bool:
        return bool(VALORE_RE.match(t))

    def sopra_i_valori(r: int, c: int) -> bool:
        """Un testo, in una colonna dove sotto ci sono per lo piu' valori."""
        sotto = [riga[c][0] for riga in tabella[r + 1:] if riga[c][0]]
        return c in sue[r] and not valore(sue[r][c]) and bool(sotto) and sum(map(valore, sotto)) >= len(sotto) / 2

    def nomi(r: int) -> bool:
        """Se la riga ha i nomi delle colonne: nessuno e' un valore, e almeno due stanno sopra i valori."""
        return not any(valore(t) for c, t in sue[r].items() if c) and sum(sopra_i_valori(r, c) for c in sue[r]) >= 2

    def unita_del_nome(r: int) -> bool:
        """«(h)» sotto «Time»; ma «(a)», «(b)», una riga dopo l'altra, sono etichette."""
        return bool(UNITA_RE.fullmatch(sue[r].get(0, ""))) and not any(UNITA_RE.fullmatch(x.get(0, "")) for x in sue[r + 1:])

    def senza_etichetta(r: int) -> bool:
        """Se nella prima colonna, dove le righe sotto hanno la loro etichetta, la riga non ha niente di suo, o ha l'unita' del nome."""
        return (0 not in sue[r] or unita_del_nome(r)) and any(0 in x for x in sue[r + 1:])

    def coperte(r: int, c: int) -> set[int]:
        """Le colonne della cella che sta in quel posto."""
        return {k for k in range(nc) if tabella[r][k][1] == tabella[r][c][1]}

    def divise(r: int) -> set[int]:
        """Le colonne delle celle larghe della riga sopra che la riga divide in almeno due celle piene."""
        return {k for c in range(nc) if len(sue[r].keys() & (sua := coperte(r - 1, c))) > 1 for k in sua}

    def altre(r: int) -> int:
        """Quante righe da r in giu' vanno con la testa: una, due se i nomi che mancano stanno su due righe, o nessuna. Una riga di nomi ha due di questi indizi:
        divide una cella larga di sopra, da' un nome a tutte le colonne che non l'hanno, una cella della testa vi scende, nella prima colonna non ha un'etichetta,
        ogni suo nome finisce con l'unita'. E i nomi stanno sopra i valori, o la forma lo dice da sola e niente li' e' un dato."""
        qui, div, con_nome = sue[r], divise(r), {c for c in range(nc) if any(tabella[q][c][0] for q in range(inizio, r))}
        mancano = set(range(1, nc)) - con_nome
        riempie = bool(mancano) and mancano <= qui.keys()
        # una cella che arriva in fondo alla tabella e' un titolo di fianco
        scende = any(da[0] < r and (t or not c) and arriva[da] < nr - 1 for c, (t, da) in enumerate(tabella[r]))
        libera = senza_etichetta(r) and len(coperte(r - 1, 0)) == 1
        # nella prima colonna un nome: la colonna non ne ha ancora uno, o sotto ha valori, o e' divisa insieme a tutte le altre
        nome = 0 in qui and (0 not in con_nome or sopra_i_valori(r, 0) or 0 in div and not qui.keys() & (con_nome - div))
        unita = unita_del_nome(r) or all(CON_UNITA_RE.search(t) for c, t in qui.items() if c)
        # sotto un nome della sua sola colonna un valore, o un testo come quelli che ha sotto; il nome accanto a una cella vuota puo' essere largo
        dati = any(valore(qui[c]) or not scende and not sopra_i_valori(r, c) for c in qui.keys() & con_nome - div if c + 1 not in mancano)
        if sum([bool(div), riempie, scende, libera or nome, unita]) > 1 and (nomi(r) or bool(div or riempie) and (libera or scende) and not dati):
            return 1
        su_due = mancano and r + 1 < nr and mancano <= qui.keys() | sue[r + 1].keys() and nomi(r + 1) and senza_etichetta(r + 1)
        return 2 if su_due and (senza_etichetta(r) or not any(map(valore, qui.values()))) else 0

    # un titolo e' una cella sola in tutta la riga
    inizio = next((r for r, riga in enumerate(tabella) if nc == 1 or len({da for t, da in riga if t}) != 1 or not riga[0][0]), 0)
    if inizio and not (nomi(inizio) or inizio + 1 < nr and divise(inizio + 1) or senza_etichetta(inizio) and sue[inizio].keys() >= set(range(1, nc))):
        return range(1)   # sotto il titolo non ci sono nomi
    fine = inizio + 1
    while fine < nr and (quante := altre(fine)):
        fine += quante
    return range(inizio, fine)


def griglia_md(html_str: str) -> dict[tuple[int, int], tuple[str, tuple[int, int]]]:
    """Di ogni posto di una tabella della lettura, riga e colonna, il testo in Markdown della cella che lo copre, e il posto dove quella comincia."""
    h = pulisci(html_str)
    h = re.sub(r"<eq>(.*?)</eq>", lambda m: f"${pulisci_latex(m.group(1))}$", h, flags=re.S)
    h = re.sub(r"([A-Za-z]\w*)<sub>(.*?)</sub>", r"$\1_{\2}$", h)
    h = re.sub(r"([A-Za-z]\w*)<sup>(.*?)</sup>", r"$\1^{\2}$", h)
    h = re.sub(r"<sub>(.*?)</sub>", r"$_{\1}$", h)
    h = re.sub(r"<sup>(.*?)</sup>", r"$^{\1}$", h)
    p = TabellaHTML()
    p.feed(h)
    griglia: dict[tuple[int, int], tuple[str, tuple[int, int]]] = {}
    for r, riga in enumerate(p.righe):
        c = 0
        for testo, cs, rs in riga:
            while (r, c) in griglia:
                c += 1
            t = paragrafo(testo).replace("$$", "$ $")
            griglia.update({(r + dr, c + dc): (t, (r, c)) for dr in range(rs) for dc in range(cs)})
            c += cs
    return griglia


def righe_md(griglia: dict[tuple[int, int], tuple[str, tuple[int, int]]], testa: range) -> list[list[str]]:
    """Le righe di una tabella come il .md le porta: l'intestazione, che unisce le righe testa della lettura, «Gruppo – nome», e sotto tutte le altre. Ogni cella
    vi sta: nell'intestazione una cella unita si scrive in ogni colonna che copre, nel corpo una volta, dove comincia."""
    nr, nc = (max(k[q] for k in griglia) + 1 for q in (0, 1))
    # una cella che copre piu' righe si scrive una volta sola; due celle con lo stesso testo sono due valori, e si scrivono tutte e due
    nomi = [dict.fromkeys(griglia[r, c] for r in testa if griglia.get((r, c), ("",))[0]) for c in range(nc)]
    return [[" – ".join(t for t, _ in parti) or " " for parti in nomi],
            *([t if da == (r, c) else "" for c in range(nc) for t, da in [griglia.get((r, c), ("", None))]] for r in range(nr) if r not in testa)]


def tabella_md(html_str: str, testa: range | None = None) -> str:
    """Una tabella della lettura in Markdown, con nell'intestazione le righe di righe_di_testa, o quelle date."""
    griglia = griglia_md(html_str)
    if not griglia:
        avvisi.append("tabella vuota o non leggibile")
        return ""
    prima, *corpo = ["| " + " | ".join(x.replace("|", r"\|") for x in riga) + " |" for riga in righe_md(griglia, testa or righe_di_testa(griglia))]
    return "\n".join([prima, "|" + "---|" * (max(c for _, c in griglia) + 1), *corpo])


# ---------------------------------------------------------------- tabelle ricostruite dal testo del PDF

_DOC_TABELLE: dict[str, object] = {}
NUMERO_CELLA = re.compile(r"^[\d.,×xE+\-−–]*\d[\d.,×xE+\-−–]*$")


def _caratteri_tabella(testo_pdf, idx: list[int], verso: int) -> list[dict]:
    """I caratteri di una zona nel verso di lettura, in punti: u cresce leggendo, base cresce andando giu'."""
    import ctypes
    import math
    import pypdfium2.raw as raw
    from verifica import carattere_del_pdf
    m = raw.FS_MATRIX()
    ox, oy = ctypes.c_double(), ctypes.c_double()
    out = []
    for n in idx:
        c = carattere_del_pdf(testo_pdf, n)
        # attenzione: per Python anche i codici 0x1C-0x1F sono «spazi», ma nel PDF sono caratteri senza codice
        # (la legatura «fi»): quelli si tengono
        if not c or (c.isspace() and not 0x1C <= ord(c) <= 0x1F) or c == "\x02":
            continue
        l, b, r, t = testo_pdf.get_charbox(n, loose=True)
        raw.FPDFText_GetCharOrigin(testo_pdf, n, ctypes.byref(ox), ctypes.byref(oy))
        raw.FPDFText_GetMatrix(testo_pdf, n, ctypes.byref(m))
        taglia = raw.FPDFText_GetFontSize(testo_pdf, n) * math.hypot(m.c, m.d)
        x, y = ox.value, oy.value
        if verso == 90:
            u0, u1, base = b, t, x
        elif verso == 270:
            u0, u1, base = -t, -b, -x
        elif verso == 180:
            u0, u1, base = -r, -l, y
        else:
            u0, u1, base = l, r, -y
        out.append({"c": c, "n": n, "u0": u0, "u1": u1, "base": base, "taglia": taglia,
                    "grassetto": raw.FPDFText_GetFontWeight(testo_pdf, n) >= 600})
    return out


def _verso_tabella(testo_pdf, idx: list[int]) -> int:
    """In che verso si legge la zona (0, 90, 180, 270): quello in cui i caratteri, nell'ordine in cui il PDF li
    elenca, vanno avanti sulla stessa riga. Non ci si fida dell'angolo scritto nel PDF."""
    migliore, voto = 0, -1.0
    for verso in (0, 90, 270, 180):
        per_n = {c["n"]: c for c in _caratteri_tabella(testo_pdf, idx, verso)}
        avanti = indietro = 0
        for n, c in per_n.items():
            d = per_n.get(n + 1)
            if d is not None and abs(d["base"] - c["base"]) < 0.3 * max(c["taglia"], 1.0):
                if d["u0"] > c["u0"]:
                    avanti += 1
                elif d["u0"] < c["u0"]:
                    indietro += 1
        punti = avanti / (avanti + indietro) if avanti + indietro else 0.0
        if punti > voto + 1e-9:
            migliore, voto = verso, punti
    return migliore


def griglia_dal_pdf(testo_pdf, idx: list[int]) -> tuple[list[list[dict]], str, set[int]]:
    """La tabella ricostruita dai caratteri del PDF: (griglia, titolo, caratteri del titolo).
    Una riga per ogni riga stampata, le celle dagli spazi larghi dentro la riga, le colonne dalle fasce occupate
    dalle celle. Poi, se l'intestazione e' in grassetto: le righe non in grassetto sopra di essa sono il titolo
    (escono dalla tabella), e le righe in grassetto consecutive si uniscono colonna per colonna in una riga sola.
    Ogni cella: {"t": testo con <sup> e <sub>, "p": testo piano}."""
    griglia, righe = _griglia_righe(testo_pdf, idx)
    if not griglia:
        return [], "", set(), 0, set(), []
    # una riga e' «in grassetto» se lo sono almeno 8 lettere o cifre su 10
    def grassa(r):
        forti = [c for c in r if c["c"].isalnum()]
        return bool(forti) and sum(c["grassetto"] for c in forti) >= 0.8 * len(forti)
    gr = [grassa(r) for r in righe]
    i0 = next((i for i, g in enumerate(gr) if g), None)
    if i0 is None or i0 > 3:
        return griglia, "", set(), 0, set(), []
    i1 = i0
    while i1 < len(gr) and gr[i1]:
        i1 += 1
    if i1 >= len(griglia):
        return griglia, "", set(), 0, set(), []
    titolo = " ".join(c["p"] for r in griglia[:i0] for c in r if c["p"]).strip()
    nel_titolo = {c["n"] for r in righe[:i0] for c in r}
    gruppi: list[tuple[str, int]] = []   # titolo di un gruppo di colonne e la colonna dove comincia
    if i1 - i0 >= 2:
        unita = []
        for k in range(len(griglia[0])):
            parti = []
            for r in griglia[i0:i1]:
                if not r[k]["p"]:
                    continue
                if r[k].get("largo"):
                    # il titolo di un gruppo di colonne esce dai nomi delle colonne: va in una riga a se'. Apici e
                    # pedici si scrivono come nel resto del .md («ε$_{n}$»)
                    tt = html_mod.unescape(re.sub(r"<sub>(.*?)</sub>", r"$_{\1}$",
                                                  re.sub(r"<sup>(.*?)</sup>", r"$^{\1}$", r[k]["t"])))
                    gruppi.append((tt, k))
                else:
                    parti.append((r[k]["p"], r[k]["t"]))
            unita.append({"t": " ".join(t for _, t in parti), "p": " ".join(p for p, _ in parti)})
        intestazione = {c["n"] for r in righe[i0:i1] for c in r}
        griglia = [unita] + griglia[i1:]
        # i titoli dei gruppi di colonne vanno in una riga sopra la tabella, con le colonne che coprono: il
        # Markdown non ha celle unite (il titolo in una riga della
        # tabella renderebbe la colonna troppo larga). Il gruppo copre le colonne di numeri consecutive
        numeriche = {k for k in range(len(griglia[0]))
                     if any(NUMERO_CELLA.match(r[k]["p"].replace(" ", "")) for r in griglia[1:] if r[k]["p"])}
        righe_gruppi = []
        for testo, k in gruppi:
            fine = k
            while fine + 1 in numeriche:
                fine += 1
            da, a = griglia[0][k]["p"], griglia[0][fine]["p"]
            righe_gruppi.append(f"{testo}: colonne {da}–{a}" if da and a and fine > k else testo)
        return griglia, titolo, nel_titolo, 1, intestazione, righe_gruppi
    intestazione = {c["n"] for r in righe[i0:i1] for c in r}
    return griglia[i0:], titolo, nel_titolo, 1, intestazione, []


def _griglia_righe(testo_pdf, idx: list[int]) -> tuple[list[list[dict]], list[list[dict]]]:
    """La griglia ricostruita, riga per riga, e per ogni riga i caratteri del PDF che la formano."""
    car = _caratteri_tabella(testo_pdf, idx, _verso_tabella(testo_pdf, idx))
    if not car:
        return [], []
    taglie = sorted(c["taglia"] for c in car if c["taglia"] > 1.5)
    em = taglie[len(taglie) // 2] if taglie else 10.0
    # righe: prima i caratteri di grandezza normale, raggruppati per linea di base; i piccoli (apici e pedici)
    # vanno poi alla riga piu' vicina
    righe: list[list[dict]] = []
    for c in sorted((c for c in car if c["taglia"] >= 0.85 * em), key=lambda c: c["base"]):
        if righe and abs(c["base"] - sum(x["base"] for x in righe[-1]) / len(righe[-1])) < 0.35 * em:
            righe[-1].append(c)
        else:
            righe.append([c])
    if not righe:
        return [], []
    basi = [sum(x["base"] for x in r) / len(r) for r in righe]
    for c in car:
        if c["taglia"] < 0.85 * em:
            k = min(range(len(basi)), key=lambda i: abs(basi[i] - c["base"]))
            c["livello"] = "sup" if c["base"] < basi[k] - 0.15 * em else ("sub" if c["base"] > basi[k] + 0.08 * em else "")
            righe[k].append(c)
    righe_celle = []
    for r in righe:
        r.sort(key=lambda c: c["u0"])
        gruppi, cur = [], [r[0]]
        for c in r[1:]:
            if c["u0"] - max(x["u1"] for x in cur) > 0.8 * em:
                gruppi.append(cur)
                cur = [c]
            else:
                cur.append(c)
        gruppi.append(cur)
        fatte = []
        for cel in gruppi:
            testo, piano, prec, aperto = "", "", None, ""
            for c in cel:
                spazio = " " if prec is not None and c["u0"] - prec["u1"] > 0.17 * em else ""
                liv = c.get("livello", "")
                if liv != aperto:
                    testo += (f"</{aperto}>" if aperto else "") + spazio + (f"<{liv}>" if liv else "")
                    aperto = liv
                else:
                    testo += spazio
                testo += html_mod.escape(c["c"])
                piano += spazio + c["c"]
                prec = c
            testo += f"</{aperto}>" if aperto else ""
            fatte.append({"t": testo, "p": piano, "u0": min(c["u0"] for c in cel), "u1": max(c["u1"] for c in cel),
                          "ns": {c["n"] for c in cel}})
        righe_celle.append(fatte)
    # colonne: lo scheletro viene dalle righe con piu' celle; le altre celle vanno alla colonna che coprono di piu'
    colonne: list[list[float]] = []
    for r in sorted(righe_celle, key=len, reverse=True):
        for cel in r:
            copre = [k for k, (a, b) in enumerate(colonne) if min(b, cel["u1"]) - max(a, cel["u0"]) > 0]
            if not copre:
                colonne.append([cel["u0"], cel["u1"]])
                colonne.sort()
            elif len(copre) == 1:
                k = copre[0]
                a, b = min(colonne[k][0], cel["u0"]), max(colonne[k][1], cel["u1"])
                if (k == 0 or a > colonne[k - 1][1]) and (k == len(colonne) - 1 or b < colonne[k + 1][0]):
                    colonne[k] = [a, b]
    vuota = {"t": "", "p": ""}
    griglia = []
    for r in righe_celle:
        riga = [dict(vuota) for _ in colonne]
        for cel in r:
            copre = [k for k, (a, b) in enumerate(colonne) if min(b, cel["u1"]) - max(a, cel["u0"]) > 0]
            # una cella che copre per buona parte piu' colonne (il titolo di un gruppo di colonne) va sulla prima
            # del gruppo: il Markdown non ha celle unite, e un titolo a sinistra si legge come titolo del gruppo
            larghe = [k for k in copre
                      if min(colonne[k][1], cel["u1"]) - max(colonne[k][0], cel["u0"]) >= 0.5 * (colonne[k][1] - colonne[k][0])]
            if len(larghe) >= 2:
                k = min(larghe)
                cel = {**cel, "largo": True}
            elif copre:
                k = max(copre, key=lambda k: min(colonne[k][1], cel["u1"]) - max(colonne[k][0], cel["u0"]))
            else:
                k = min(range(len(colonne)),
                        key=lambda k: abs((colonne[k][0] + colonne[k][1]) / 2 - (cel["u0"] + cel["u1"]) / 2))
            riga[k] = {"t": (riga[k]["t"] + " " + cel["t"]).strip(), "p": (riga[k]["p"] + " " + cel["p"]).strip(),
                       "ns": riga[k].get("ns", set()) | cel["ns"]}
            if cel.get("largo"):
                riga[k]["largo"] = True
        griglia.append(riga)
    # due colonne vicine che non sono mai piene nella stessa riga sono la stessa colonna (un valore centrato e
    # uno allineato a sinistra, i pezzi di un'intestazione scritta su piu' righe)
    cambiato = True
    while cambiato and griglia:
        cambiato = False
        for k in range(len(griglia[0]) - 1):
            if not any(r[k]["p"] and r[k + 1]["p"] for r in griglia):
                for r in griglia:
                    if not r[k]["p"]:
                        r[k] = r[k + 1]
                    del r[k + 1]
                cambiato = True
                break
    # il titolo di un gruppo di colonne e' centrato sul gruppo: la scritta comincia piu' a destra della prima
    # colonna (l'inizio del gruppo lo segna una linea disegnata, che non e' testo). Si sposta a sinistra finche'
    # la colonna e' di numeri e su quella riga e' vuota: cosi' sta sopra la prima colonna del gruppo
    if griglia:
        numeriche = {k for k in range(len(griglia[0]))
                     if any(NUMERO_CELLA.match(r[k]["p"].replace(" ", "")) for r in griglia if r[k]["p"])}
        for r in griglia:
            for k in range(len(r)):
                if r[k].get("largo"):
                    j = k
                    while j - 1 >= 0 and j - 1 in numeriche and not r[j - 1]["p"]:
                        j -= 1
                    if j != k:
                        r[j], r[k] = r[k], {"t": "", "p": ""}
    return griglia, righe


def _righe_di_numeri(griglia: list[list[str]], forti_di) -> list[tuple]:
    """Per ogni riga con almeno due celle numeriche: la sequenza (posto tra le colonne numeriche, valore)."""
    if not griglia:
        return []
    ncol = max(len(r) for r in griglia)

    def numero(s: str) -> bool:
        return bool(NUMERO_CELLA.match(s.replace(" ", "")))
    col_num = [k for k in range(ncol) if any(k < len(r) and numero(r[k]) for r in griglia)]
    rango = {k: i for i, k in enumerate(col_num)}
    out = []
    for r in griglia:
        seq = tuple((rango[k], "".join(c for c, _ in forti_di(r[k]))) for k in range(len(r)) if k in rango and numero(r[k]))
        if len(seq) >= 2:
            out.append(seq)
    return out


def _griglia_html(html_tab: str) -> list[list[str]]:
    """Le celle di una tabella HTML (la lettura di MinerU), riga per riga, con le celle unite al loro posto."""
    h = re.sub(r"</?su[bp]>", "", re.sub(r"<eq>(.*?)</eq>", r" \1 ", pulisci(html_tab), flags=re.S))
    p = TabellaHTML()
    p.feed(h)
    righe, occupate = [], set()
    for r, riga in enumerate(p.righe):
        c, out = 0, {}
        for t, cs, rs in riga:
            while (r, c) in occupate:
                c += 1
            for dr in range(rs):
                for dc in range(cs):
                    occupate.add((r + dr, c + dc))
            out[c] = t
            c += cs
        righe.append([out.get(k, "") for k in range(max(out) + 1 if out else 0)])
    return righe


_VOCABOLARI: dict[str, set[str]] = {}


def _parole_mineru(pdf: Path) -> set[str]:
    """Le parole (minuscole) che MinerU ha letto in tutto il documento: tutte le sue letture in _raw."""
    chiave = str(pdf)
    if chiave not in _VOCABOLARI:
        parole: set[str] = set()
        for f in (Path(pdf).parent / "_raw").glob("mineru*/markdown.md"):
            parole.update(w.lower() for w in re.findall(r"[^\W\d_]{2,}", f.read_text(encoding="utf-8", errors="replace")))
        _VOCABOLARI[chiave] = parole
    return _VOCABOLARI[chiave]


def tabella_dal_pdf(pdf: Path, pidx: int, bbox, html_mineru: str) -> tuple[str, str, set[int]] | None:
    """La tabella riletta dal testo del PDF, come HTML (lo stesso formato della lettura di MinerU), oppure None
    se resta la lettura di MinerU. Si usa solo quando tutte queste cose sono vere:
      - la lettura di MinerU non contiene immagini;
      - la tabella ricostruita ha almeno 3 righe e 2 colonne, e almeno il 60% delle celle piene sono numeri;
      - i caratteri forti di MinerU e quelli del PDF differiscono per cifre o punti decimali: MinerU ha
        sbagliato dei numeri («1 3 10» per 1310, piu' valori nella stessa cella);
      - MinerU ha perso la struttura: meno della meta' delle righe di numeri del PDF si ritrova identica
        nella sua lettura.
    I valori sono quelli del PDF; le colonne vengono dalla posizione dei caratteri, e per questo la verifica
    apre un punto «tabella ricostruita» da chiudere guardando il ritaglio."""
    if not html_mineru or "<img" in html_mineru or not bbox:
        return None
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import forti_di, forti_html
    chiave = str(pdf)
    if chiave not in _DOC_TABELLE:
        _DOC_TABELLE[chiave] = (pdfium.PdfDocument(chiave), {})
    doc, pagine = _DOC_TABELLE[chiave]
    if pidx not in pagine:
        pg = doc[pidx]
        tp = pg.get_textpage()
        x_or, y_or, _, _ = pg.get_bbox()
        w, h = pg.get_size()
        centri = []
        for n in range(tp.count_chars()):
            l, b, r, t = tp.get_charbox(n, loose=True)
            centri.append((((l + r) / 2 - x_or) / w, 1 - ((b + t) / 2 - y_or) / h))
        pagine[pidx] = (tp, centri)
    tp, centri = pagine[pidx]
    x0, y0, x1, y1 = bbox
    idx = [n for n, (cx, cy) in enumerate(centri) if x0 - .002 <= cx <= x1 + .002 and y0 - .002 <= cy <= y1 + .002]
    if len(idx) < 20:
        return None
    griglia, titolo, nel_titolo, n_intestazione, intestazione, righe_gruppi = griglia_dal_pdf(tp, idx)
    if len(griglia) < 3 or len(griglia[0]) < 2:
        return None
    piene = [c["p"] for r in griglia for c in r if c["p"]]
    numeri = sum(1 for p in piene if NUMERO_CELLA.match(p.replace(" ", "")))
    if not piene or numeri / len(piene) < 0.6:
        return None
    ca = collections.Counter(c for p in piene for c, _ in forti_di(p))
    cb = collections.Counter(forti_html(pulisci(html_mineru), None))
    diversi = list(((ca - cb) + (cb - ca)).elements())
    if not any(c.isdigit() or c == "." for c in diversi):
        return None
    # una cifra sbagliata in una tabella per il resto buona si corregge come ogni altro punto (ricostruirla
    # tutta per un numero solo rischia di peggiorare una tabella gia' verificata). Si ricostruisce solo se MinerU ha perso la struttura: meno della meta' delle righe di
    # numeri del PDF si ritrova identica nella sua lettura (nelle tabelle lette bene sono piu' del 99%)
    fa = _righe_di_numeri([[c["p"] for c in r] for r in griglia], forti_di)
    fb = _righe_di_numeri(_griglia_html(html_mineru), forti_di)
    comuni = sum((collections.Counter(fa) & collections.Counter(fb)).values())
    if len(fa) < 3 or comuni / len(fa) >= 0.5:
        return None
    # caratteri senza codice nel PDF (la legatura «fi» di «fiber», «film»): si prova fi, fl, ff, ffi e ffl al
    # posto del carattere e si tiene la sola parola che MinerU ha letto da qualche parte nel documento (dalle
    # immagini delle pagine, dove la legatura si vede). Se non e' una sola resta «�», che la verifica segnala
    vocabolario = _parole_mineru(pdf)

    def legature(s: str) -> str:
        def una(m):
            parola = m.group(0)
            senza = next(ch for ch in parola if ord(ch) < 32)
            buone = {parola.replace(senza, leg) for leg in ("fi", "fl", "ff", "ffi", "ffl")
                     if parola.replace(senza, leg).lower() in vocabolario}
            return buone.pop() if len(buone) == 1 else re.sub(r"[\x00-\x1f]", "�", parola)
        s = re.sub(r"[^\W\d_]*[\x00-\x01\x03-\x1f][^\W\d_]*", una, s)
        return re.sub(r"[\x00-\x01\x03-\x1f]", "�", s)

    for r in griglia:
        for c in r:
            c["t"] = legature(c["t"])
    html_tab = "<table>" + "".join("<tr>" + "".join(f"<td>{c['t']}</td>" for c in r) + "</tr>" for r in griglia) + "</table>"
    # (tabella, titolo stampato sopra l'intestazione, caratteri del titolo, quante righe d'intestazione ha la
    # tabella ricostruita, caratteri dell'intestazione nel PDF)
    return html_tab, legature(titolo), nel_titolo, n_intestazione, intestazione, [legature(g) for g in righe_gruppi]


# ---------------------------------------------------------------- ritagli

class Ritagli:
    def __init__(self, pdf: Path, cartella: Path):
        self.doc = pdfium.PdfDocument(str(pdf))
        self.cartella = cartella
        self.pagine = {}
        self.contatori: dict[tuple[int, str], int] = {}

    def salva(self, pagina: int, bbox, tipo: str, sotto: str, nome: str = "", margine: float = PAD) -> str:
        """Il ritaglio, in un file che prende il nome dalla pagina, dal tipo e dal suo numero, se non gliene si da' uno."""
        if pagina not in self.pagine:
            self.pagine[pagina] = self.doc[pagina].render(scale=SCALE).to_pil()
        img = self.pagine[pagina]
        w, h = img.size
        x0, y0, x1, y1 = max(0.0, bbox[0] - margine), max(0.0, bbox[1] - margine), min(1.0, bbox[2] + margine), min(1.0, bbox[3] + margine)
        if not nome:
            k = (pagina, tipo)
            self.contatori[k] = self.contatori.get(k, 0) + 1
            nome = f"p{pagina + 1:03d}-{tipo}{self.contatori[k]:02d}.png"
        (self.cartella / sotto).mkdir(parents=True, exist_ok=True)
        sx, su = int(x0 * w), int(y0 * h)
        img.crop((sx, su, max(sx + 1, int(x1 * w)), max(su + 1, int(y1 * h)))).save(self.cartella / sotto / nome)
        return f"{sotto}/{nome}"


def figure_del_documento(doc, pagine: list[dict]) -> tuple[dict[int, list[dict]], dict[int, set], dict[int, set], dict[int, dict]]:
    """Per pagina, le immagini da salvare (figure.figure_della_pagina), e con loro i disegni interi che la lettura ha saltato, con
    «saltata»; le zone il cui testo e' di un disegno e nelle immagini salvate si legge (figure.Testi.mostrati), che escono dal testo; e
    quelle che sono righe del testo della pagina, anche se la lettura le ha date come didascalie; e le tabelle con disegni nelle celle, da
    salvare anche come immagini (figure.tabelle_disegnate). Una pagina che non si riesce a
    guardare tiene le figure come la lettura le divide, e tutto il suo testo, e un avviso lo dice."""
    from verifica import Pagina
    sue, fuori, testi, tabelle = {}, {}, {}, {}

    def guarda(p) -> None:
        n = p["page_idx"]
        try:
            figure.didascalie_a_posto(p, lambda: doc[n], lambda: Pagina(doc, n))
        except Exception as e:  # noqa: BLE001 - valgono le didascalie come la lettura le ha date
            avvisi.append(f"p.{n + 1} le didascalie non si sono potute rimettere a posto ({type(e).__name__}: {e})")
        sue[n], fuori[n], tabelle[n] = figure.un_immagine_per_pezzo(p), [], {}
        try:
            foglio = figure.Foglio(doc[n], lambda: Pagina(doc, n))
            sue[n] = figure.figure_della_pagina(foglio, p)
            fuori[n] = figure.disegno_fuori(foglio, p, [x["riquadro"] for x in sue[n]])
            testi[n] = foglio.testi(p) if sue[n] or fuori[n] else None
            tabelle[n] = figure.tabelle_disegnate(foglio, p)
        except Exception as e:  # noqa: BLE001 - le figure della lettura restano valide
            avvisi.append(f"p.{n + 1} la pagina non si e' potuta guardare ({type(e).__name__}: {e}): le figure possono restare divise, e "
                          f"un disegno saltato dalla lettura non si vede")

    def aggiungi_i_saltati(p, riquadri) -> None:
        n = p["page_idx"]
        mostrati = [x["riquadro"] for x in sue[n]]
        for r in riquadri:
            if figure.e_intero(r, mostrati):
                dove, nome = figure.posto_nel_testo(r, p, {x["posto"][0] for x in sue[n] if x["nome"]})
                sue[n].append({"pezzi": [], "riquadro": r, "posto": (dove, None), "nome": nome, "lettera": "", "a_pezzi": False, "saltata": True})
                avvisi.append(f"p.{n + 1} un disegno che la lettura ha saltato entra come figura ({nome or 'senza didascalia'})")
    for p in pagine:
        guarda(p)
    fuori_vere = figure.senza_i_ripetuti(fuori)
    for p in pagine:
        aggiungi_i_saltati(p, fuori_vere[p["page_idx"]])
    per_numero = {p["page_idx"]: p for p in pagine}
    figure.nomi_dalla_pagina_accanto(per_numero, sue)
    # una figura letta come formula: la dice la didascalia che resta senza un'immagine
    for p in pagine:
        n = p["page_idx"]
        nominate = set().union(*(figure.figure_nominate(x["nome"] or "") for k in (n - 1, n, n + 1) for x in sue.get(k, [])))
        while (i := figure.formula_disegnata(p, nominate)) is not None:
            b = p["blocks"][i]
            b.update(type="image", formula=figure.testo_di(b.get("content")), content=[])
            guarda(p)
            aggiungi_i_saltati(p, fuori_vere[n])
            for x in sue[n]:
                if i in x["pezzi"]:
                    x["saltata"] = True
                    nominate |= figure.figure_nominate(x["nome"] or "")
                    avvisi.append(f"p.{n + 1} una figura che la lettura ha preso per una formula entra come figura ({x['nome'] or 'senza didascalia'})")
            nominate |= {figure.figura_annunciata(figure.testo_di(b.get("content"))) for b in p["blocks"] if b["type"] == "text" and figure.accanto_in_colonna(b["bbox"], p["blocks"][i]["bbox"])} - {None}
    figure.nomi_dalla_pagina_accanto(per_numero, sue)
    return (sue, {n: testi[n].mostrati([x["riquadro"] for x in sue[n]]) if testi.get(n) else set() for n in sue},
            {n: testi[n].del_testo if testi.get(n) else set() for n in sue}, tabelle)


# ---------------------------------------------------------------- documento

def lingua(testo: str) -> str:
    parole = re.findall(r"[a-zà-ù]+", testo.lower())
    en = sum(p in {"the", "and", "of", "is", "with", "for"} for p in parole)
    it = sum(p in {"il", "la", "di", "che", "con", "per", "della"} for p in parole)
    return "it" if it > en else "en"


def margine(b) -> bool:
    return b["bbox"][1] >= MARGIN_BOTTOM or b["bbox"][3] <= MARGIN_TOP


def di_lato(b) -> bool:
    """Una scritta di traverso nel margine di lato: la sua zona e' una striscia alta e stretta, tutta dentro la fascia."""
    x0, y0, x1, y1 = b["bbox"]
    return (x1 <= MARGIN_SIDE or x0 >= 1 - MARGIN_SIDE) and y1 - y0 > 2 * (x1 - x0)


def scritte_di_lato(pg, disegni: list) -> list[dict]:
    """Le scritte di traverso nei margini di lato di una pagina, il timbro di chi ha scaricato il file o una nota, con il testo che il PDF porta: di ognuna il testo, il
    riquadro, e se e' di certo una scritta del margine. Il nome di un asse sta in una figura, e le righe di una tabella stampata di traverso in una pagina quasi
    tutta girata: li' non si sa."""
    righe: list[list[int]] = []
    storti = [n for n, c in enumerate(pg.ch) if c.strip() and not pg.dritto[n]]
    for n in storti:
        u = righe[-1][-1] if righe else 0
        if not righe or abs(pg.cx[n] - pg.cx[u]) > 0.006 or abs(pg.cy[n] - pg.cy[u]) > 0.05 or any(pg.ch[k].strip() and pg.dritto[k] for k in range(u + 1, n)):
            righe.append([])
        righe[-1].append(n)
    note: list[list[list[int]]] = []
    for r in righe:
        if not (max(pg.x1[n] for n in r) <= MARGIN_SIDE or min(pg.x0[n] for n in r) >= 1 - MARGIN_SIDE):
            continue
        # le righe di una scritta stanno una accanto all'altra
        prima = note[-1][-1] if note else None
        accanto = prima and abs(pg.cx[r[0]] - pg.cx[prima[0]]) < 0.03 and min(pg.cy[n] for n in r) < max(pg.cy[n] for n in prima) and min(pg.cy[n] for n in prima) < max(pg.cy[n] for n in r)
        if accanto:
            note[-1].append(r)
        else:
            note.append([r])
    # se una pagina e' girata lo dice cio' che sta fuori dai margini: accanto a una figura il timbro e' quasi tutto il suo testo
    mezzo = [pg.dritto[n] for n, c in enumerate(pg.ch) if c.strip() and MARGIN_SIDE < pg.cx[n] < 1 - MARGIN_SIDE]
    girata, out = 2 * sum(mezzo) < len(mezzo), []
    for x in note:
        tutti = [n for r in x for n in r]
        q = [min(pg.x0[n] for n in tutti), min(pg.cy[n] - pg.alt[n] / 2 for n in tutti), max(pg.x1[n] for n in tutti), max(pg.cy[n] + pg.alt[n] / 2 for n in tutti)]
        testo = paragrafo(pulisci(" ".join("".join(pg.ch[r[0]:r[-1] + 1]) for r in x)))
        # l'altezza di tre o quattro lettere e' quella di un'etichetta; e cio' che il PDF porta senza un codice lo dice la lettura
        if q[3] - q[1] >= 0.06 and "\ufffd" not in testo:
            dentro_un_disegno = any(d[0] - 0.02 < (q[0] + q[2]) / 2 < d[2] + 0.02 and d[1] < (q[1] + q[3]) / 2 < d[3] for d in disegni)
            out.append({"testo": testo.replace("$", r"\$"), "riquadri": [q], "certa": not girata and not dentro_un_disegno, "fonti": []})
    return out


def note_di_lato(pagine_pdf: dict, pagine: list[dict], figure_di: dict[int, list[dict]]) -> dict[int, list[dict]]:
    """Le scritte di lato di ogni pagina, ognuna una volta per pagina. Dove una pagina sola non basta a sapere che e' una scritta del margine, lo dice un'altra che ha la stessa. In una
    pagina girata puo' essere la testata, che nel foglio sta di traverso: non lo e', una scritta del margine, se la lettura l'ha data come testata."""
    trovate = {p["page_idx"]: scritte_di_lato(pagine_pdf[p["page_idx"]], [b["bbox"] for b in p.get("blocks", []) if b["type"] in ("image", "chart", "table")]
                                              + [x["riquadro"] for x in figure_di.get(p["page_idx"], [])]) for p in pagine}
    testate = {p["page_idx"]: {chiave(paragrafo(inline(b.get("content")))) for b in p.get("blocks", []) if b["type"] in DROP_TYPES} for p in pagine if getattr(pagine_pdf[p["page_idx"]], "ruotata", False)}
    certe, out = {chiave(x["testo"]) for pg, sue in trovate.items() for x in sue if x["certa"] and chiave(x["testo"]) not in testate.get(pg, ())}, {}
    for pg, sue in trovate.items():
        out[pg] = []
        for x in sue:
            uguale = next((y for y in out[pg] if y["testo"] == x["testo"]), None)
            if uguale:
                uguale["riquadri"] += x["riquadri"]
            elif chiave(x["testo"]) in certe:
                out[pg].append(x)
    return out


def pagina_bianca(doc, pg: int) -> bool:
    """La pagina non porta ne' un carattere ne' un segno: cio' che la lettura vi ha scritto non viene dal documento."""
    try:
        if doc[pg].get_textpage().get_text_range().strip():
            return False
        chiaro = doc[pg].render(scale=0.5).to_pil().convert("L").getextrema()
        return chiaro[1] - chiaro[0] < 8
    except Exception:  # noqa: BLE001 - di una pagina che non si apre non si sa, e il suo testo resta
        return False


STESSO_POSTO = 0.002   # due riquadri coincidono se nessun lato dista di piu', in frazione di pagina
# quanto due testi si somigliano, nelle lettere e nelle cifre: una lettura dice cio' che il PDF porta li', e un'altra ripete lei
DICE_IL_PDF, RIPETE = 0.9, 0.5


def doppioni(pagina: dict, doc) -> set[int]:
    """I blocchi di testo da togliere perche' la lettura li ha dati piu' volte nello stesso posto, «(8) (8)» e «(8)» sullo stesso
    riquadro: di quelli che coincidono resta uno, quello che dice cio' che il testo del PDF porta li'. Se nessuno lo dice - il PDF
    li' non ha testo, o ognuno ne legge una parte - esce solo chi porta lo stesso testo; e un testo che non somiglia a quello che
    resta non e' un doppione. Gli altri restano, con un avviso. Un riquadro dentro un altro non coincide."""
    from verifica import Pagina, norm, visibile
    blocchi, via, pg = pagina.get("blocks", []), set(), None
    testi = [i for i, b in enumerate(blocchi) if b["type"] not in DROP_TYPES | {"image", "chart", "table", "code", "equation"}]
    piatto = lambda t: "".join(norm(c) for c in t if not c.isspace())  # noqa: E731
    forti = lambda t: "".join(c for c in t if c.isalnum())  # noqa: E731
    simile = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()  # noqa: E731
    for i in testi:
        x0, y0, x1, y1 = qui = blocchi[i]["bbox"]
        stessi = [j for j in testi if j >= i and j not in via and all(abs(a - b) <= STESSO_POSTO for a, b in zip(qui, blocchi[j]["bbox"]))]
        if i in via or len(stessi) < 2:
            continue
        pg = pg or Pagina(doc, pagina["page_idx"])
        nel_pdf = piatto(c for n, c in enumerate(pg.ch) if x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002)
        letti = {j: piatto(visibile(blocchi[j].get("content"))) for j in stessi}
        dice = {j: (simile(forti(t), forti(nel_pdf)), simile(t, nel_pdf)) for j, t in letti.items()}
        resta = max(stessi, key=dice.get)
        certo = nel_pdf and dice[resta][0] >= DICE_IL_PDF
        via |= {j for j in stessi if j != resta and (letti[j] == letti[resta] or certo and simile(forti(letti[j]), forti(letti[resta])) >= RIPETE)}
        if i in via:   # se il posto continua il paragrafo di prima lo dice il suo primo blocco: l'altro direbbe che continua il doppione
            blocchi[resta]["continues_prev"] = blocchi[i].get("continues_prev")
        if len(tenuti := [j for j in stessi if j not in via]) > 1:
            avvisi.append(f"p.{pagina['page_idx'] + 1} letture diverse nello stesso posto, e il testo del PDF non dice quale e' giusta: restano "
                          + ", ".join(f"«{paragrafo(inline(blocchi[j].get('content')))[:60]}»" for j in tenuti))
    return via


def dentro(piccolo, grande, tol=0.01) -> bool:
    return (piccolo[0] >= grande[0] - tol and piccolo[2] <= grande[2] + tol
            and piccolo[1] >= grande[1] - tol and piccolo[3] <= grande[3] + tol)


def etichetta(didascalia: str, ripiego: str) -> str:
    """Il nome con cui comincia la didascalia di una tabella, o di una figura che la lettura ha preso per una tabella."""
    m = figure.TAB_RE.match(didascalia)
    return m["nome"] if m else figure.nome_di_figura(didascalia) or ripiego


SPECIALI = ("#", "<!--", "$$", "|", "!", "[", "*", ">")


def chiave(testo: str) -> str:
    """Testo ridotto per riconoscere le intestazioni ripetute: minuscolo e senza cifre."""
    return re.sub(r"\d+", "#", testo.lower()).strip()


def unisci(prima: str, dopo: str, parole: set[str], composte: set[str]) -> str:
    """Unisce due pezzi dello stesso paragrafo (per esempio a cavallo di due colonne).
    Se il primo finisce con un trattino, il documento stesso dice che cosa fare: se la parola unita
    compare altrove nel testo, o ve n'e' una che comincia come lei oltre il punto dove si spezza, «investigated» per
    «investi-gate», e quella con il trattino no, era una parola spezzata a capo e il trattino si toglie; altrimenti il trattino resta."""
    if not prima.endswith("-"):
        return prima + " " + dopo
    m1 = re.search(r"([^\W\d_]+)-$", prima)
    m2 = re.match(r"([^\W\d_]+)", dopo)
    if m1 and m2:
        unita = (m1.group(1) + m2.group(1)).lower()
        composta = (m1.group(1) + "-" + m2.group(1)).lower()
        oltre = unita[:len(m1.group(1)) + 3]
        if composta not in composte and (unita in parole or len(oltre) >= 7 and len(m2.group(1)) >= 3 and any(p.startswith(oltre) for p in parole)):
            return prima[:-1] + dopo
    return prima + dopo


APICI = str.maketrans("0123456789+−=()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾")
PEDICI = str.maketrans("0123456789+−=()", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎")
SCRITTI = set("0123456789+−=()")
# fra un richiamo e l'altro, in apice anche loro: «8,14,15», «5,11–13». Unicode non ha una virgola in apice, e un elenco si
# scrive come una formula, $^{8,14,15}$
SEPARATORI_SU = set(",;–-‐‑")
# i richiami degli autori e delle note che non sono cifre, e il marchio di un nome commerciale, con il loro LaTeX: in linea un «*»
# o un «#» sarebbero Markdown
RICHIAMI = {"*": "*", "#": r"\#", "†": r"\dagger", "‡": r"\ddagger", "§": r"\S", "¶": r"\P", "⊥": r"\perp", "∥": r"\parallel", "‖": r"\|", "∇": r"\nabla",
            "®": r"\circledR"}
# fra due cifre attaccate di un indice: il segno dei decimali, «Re^0.8» e «PM_2,5», e la barra di una frazione, «1/3». In apice la
# virgola sta gia' fra i separatori
FRA_DUE_CIFRE = {"su": set("./"), "giu": set(".,/"), None: set()}
TRATTI = "–−‐‑-"
SENZA_CODICE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
LETTERE_SU = dict(zip("abcdefghijklmnoprstuvwxyz", "ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻ"))
TIPI_PROSA = {"testo", "nota", "rif", "didascalia", "titolo", "tabella"}


def corse_alzate(pg, idx: list[int]) -> list[tuple[str, str, str, tuple[int, int]]]:
    """Nel PDF, le cifre (e pochi segni) piu' piccole e alzate o abbassate rispetto al carattere prima. Restituisce le lettere prima, le cifre, "su" o "giu", e dove
    la corsa comincia e finisce fra gli idx, per esempio ("g/m", "3", "su", (5, 6))."""
    import statistics
    lettere = [pg.taglia[n] for n in idx if pg.ch[n].isalpha()]
    if not lettere:
        return []
    normale = statistics.median(lettere)
    piccolo = lambda n: pg.taglia[n] < 0.85 * normale  # noqa: E731
    # un font di simboli scrive il meno con un codice che non dice niente, «day\x031»: davanti a una cifra in apice sta per un trattino, che il .md deve avere
    scritto = lambda n: "−" if SENZA_CODICE.fullmatch(pg.ch[n]) else pg.ch[n]  # noqa: E731

    def col_trattino(j: int, in_riga: int, vale=lambda t: True) -> int:
        # il trattino subito dopo un richiamo, «*–co-first authors», sta nell'apice con lui se la pagina lo alza sulla riga; davanti
        # a una cifra e' quello di un intervallo
        t = j
        while t < len(idx) and pg.ch[idx[t]].isspace():
            t += 1
        nell_apice = t + 1 < len(idx) and pg.ch[idx[t]] in TRATTI and pg.base[idx[t]] - pg.base[in_riga] > 0.2 * normale \
            and vale(t) and not pg.ch[idx[t + 1]].isdigit()
        return t + 1 if nell_apice else j

    def davanti(k: int) -> tuple[int, int, str]:
        """Il posto del carattere che la pagina stampa davanti al k-esimo, nella stessa riga; quello su cui misurarne l'altezza: di un pedice, «g_s⁻¹», la lettera che
        lo porta; e lo spazio che la pagina ha fra i due. Lo strato di testo puo' andare a capo dove la pagina non ne ha, «s⏎−1»."""
        t, n = k - 1, idx[k]
        while t > 0 and pg.ch[idx[t]].isspace():
            t -= 1
        r = t
        while r > 0 and piccolo(idx[r]) and not pg.ch[idx[r]].isspace() and t - r < 6:
            r -= 1
        if r == t or piccolo(idx[r]) or not all(pg.base[idx[r]] - pg.base[idx[q]] > 0.08 * normale for q in range(r + 1, t + 1)):
            r = t
        # un apice sta anche sopra il pedice, «LDF_m^83»: dalla lettera che lo porta non torna indietro
        dal_corpo, vuoto = ((pg.x0[n] - pg.x1[idx[q]]) * pg.w / normale for q in (r, t))
        if t < k - 1 and not (dal_corpo > -0.2 and vuoto < 0.6 and -0.5 * normale < pg.base[n] - pg.base[idx[r]] < 0.9 * normale):
            return k - 1, k - 1, ""
        return t, r, " " if t < k - 1 and vuoto > 0.15 else ""

    def parola_davanti(t: int, spazio: str) -> str:
        """Le ultime tre lettere fino alla t-esima, e lo spazio che la pagina ha dopo, «Neri ᵃ»."""
        parola = ""
        while t >= 0 and len(parola) < 3 and not pg.ch[idx[t]].isspace():
            parola = pg.ch[idx[t]] + parola
            t -= 1
        return parola and parola + spazio

    out, k = [], 0
    # il richiamo in testa a un'affiliazione o a una nota, «¹NSF», «#–co-first authors»: alzato rispetto alla parola che apre
    primo = next((t for t, n in enumerate(idx) if not pg.ch[n].isspace()), 0)
    parola = next((t for t in range(primo, min(len(idx), primo + 8)) if pg.ch[idx[t]].isalpha()), None) if idx else None
    if parola is not None and (pg.base[idx[primo]] - pg.base[idx[parola]] > 0.2 * normale or pg.ch[idx[primo]] == "*" and piccolo(idx[primo])):
        j = primo
        while j < parola and (pg.ch[idx[j]].isdigit() or pg.ch[idx[j]] in RICHIAMI
                              or j > primo and pg.ch[idx[j]] in ",;" and (pg.ch[idx[j + 1]].isdigit() or pg.ch[idx[j + 1]] in RICHIAMI)):
            j += 1
        if j > primo:
            j = col_trattino(j, idx[parola])
            out.append(("", "".join(pg.ch[idx[t]] for t in range(primo, j) if not pg.ch[idx[t]].isspace()), "su", (primo, j)))
            k = j
    while k < len(idx):
        n = idx[k]
        # una lettera sola, piccola e alzata (richiamo di affiliazione o di nota: "Li^a", "^asdjgly@...")
        # anche piu' richiami separati da virgole: "^{a,b,e}"; mai due lettere attaccate (sarebbe una parola)
        if pg.ch[n] in LETTERE_SU and piccolo(n) and (k == 0 or pg.ch[idx[k - 1]].isspace() or not piccolo(idx[k - 1])):
            j = k + 1
            while j < len(idx) and piccolo(idx[j]) and abs(pg.base[idx[j]] - pg.base[n]) < 0.1 * normale \
                    and (pg.ch[idx[j]] == "," if pg.ch[idx[j - 1]] in LETTERE_SU else pg.ch[idx[j]] in LETTERE_SU):
                j += 1
            if pg.ch[idx[j - 1]] == ",":
                j -= 1
            seguito = j < len(idx) and piccolo(idx[j]) and pg.ch[idx[j]].isalnum()
            # «1ˢᵗ»: due lettere attaccate, ma dopo una cifra
            if seguito and k and pg.ch[idx[k - 1]].isdigit() and "".join(pg.ch[q] for q in idx[k:k + 2]) in ("st", "nd", "rd", "th") and not (k + 2 < len(idx) and pg.ch[idx[k + 2]].isalnum()):
                j, seguito = k + 2, False
            vicini = []  # il primo carattere normale prima e dopo, saltando spazi e a capo
            for t, passo in ((k - 1, -1), (j, 1)):
                while 0 <= t < len(idx) and pg.ch[idx[t]].isspace():
                    t += passo
                if 0 <= t < len(idx) and not piccolo(idx[t]):
                    vicini.append(idx[t])
            if not seguito and vicini and all(pg.base[n] - pg.base[v] > 0.25 * normale for v in vicini):
                parola = "" if k == 0 else parola_davanti(*davanti(k)[::2])
                if parola or k <= primo:
                    out.append((parola, "".join(pg.ch[idx[t]] for t in range(k, j)), "su", (k, j)))
            k = j
            continue
        if k == 0:
            k += 1
            continue
        posto, sotto, spazio = davanti(k)
        p, corpo = idx[posto], idx[sotto]
        # il meno di un esponente puo' essere un trattino: vale se la cifra che segue e' piccola e alzata come lui
        trattino = scritto(n) in TRATTI and piccolo(n) and k + 1 < len(idx) and pg.ch[idx[k + 1]].isdigit() and piccolo(idx[k + 1]) \
            and abs(pg.base[idx[k + 1]] - pg.base[n]) < 0.1 * normale
        # l'asterisco e' gia' disegnato in alto: il PDF lo alza poco, o lo scrive grande come le lettere. E' un richiamo se e'
        # piccolo, o se l'elenco dopo di lui sta in apice, «Han*,§»; il posto di cio' che segue lo da' allora il carattere dopo
        dopo = idx[k + 1] if k + 1 < len(idx) and piccolo(idx[k + 1]) and pg.base[idx[k + 1]] - pg.base[p] > 0.2 * normale \
            and (pg.ch[idx[k + 1]] in ",;" or pg.ch[idx[k + 1]] in RICHIAMI) else None
        stella = pg.ch[n] == "*" and pg.base[n] - pg.base[p] > -0.05 * normale and (piccolo(n) or dopo is not None)
        richiamo = stella or pg.ch[n] in RICHIAMI and piccolo(n) and pg.base[n] - pg.base[p] > 0.2 * normale
        if not (pg.ch[n] in SCRITTI and piccolo(n) or trattino or richiamo) or pg.ch[p].isspace() or piccolo(corpo):
            k += 1
            continue
        salto = pg.base[n] - pg.base[corpo]
        # un pedice si scrive solo accanto alla sua lettera: dopo un altro pedice, «Q_diff,1-2», e' la sua continuazione
        verso = "su" if stella or salto > 0.2 * normale else ("giu" if salto < -0.08 * normale and not piccolo(p) else None)
        riga_su = pg.base[dopo if stella and dopo is not None else n]
        alzato = lambda t: t < len(idx) and (stella and t == k or piccolo(idx[t]) and abs(pg.base[idx[t]] - riga_su) < 0.1 * normale)  # noqa: E731
        j = k
        while alzato(j) and (pg.ch[idx[j]] in SCRITTI or pg.ch[idx[j]] in RICHIAMI or trattino and j == k):
            j += 1
            # un elenco di richiami continua oltre il separatore, se anche quello e la cifra dopo sono alzati
            t = j + 1 if verso == "su" and alzato(j) and pg.ch[idx[j]] in SEPARATORI_SU else j
            while j < t < len(idx) and pg.ch[idx[t]].isspace():
                t += 1
            if t > j and alzato(t) and (pg.ch[idx[t]].isdigit() or pg.ch[idx[t]] in RICHIAMI):
                j = t
            elif alzato(j) and alzato(j + 1) and pg.ch[idx[j]] in FRA_DUE_CIFRE[verso] and pg.ch[idx[j - 1]].isdigit() and pg.ch[idx[j + 1]].isdigit():
                j += 1
        if j > k and not any(pg.ch[idx[t]].isdigit() for t in range(k, j)):
            # un segno che il PDF stacca dalla sua cifra, «kg⁻ 1»: l'esponente e' tutti e due. Un segno solo, «COO⁻», resta solo
            t = j
            while t < len(idx) and pg.ch[idx[t]].isspace():
                t += 1
            if t > j and alzato(t) and pg.ch[idx[t]].isdigit():
                j = t
                while alzato(j) and pg.ch[idx[j]] in SCRITTI:
                    j += 1
        if j > k and verso == "su":
            j = col_trattino(j, p, alzato)
        # una corsa che continua con lettere piccole, «2n» o «1/n», non e' solo di cifre, e alzarne le prime sole la spezzerebbe
        t = j
        while alzato(t) and (pg.ch[idx[t]] in SCRITTI or pg.ch[idx[t]] in FRA_DUE_CIFRE[verso] or pg.ch[idx[t]] in TRATTI):
            t += 1
        if verso and not (t < len(idx) and pg.ch[idx[t]].isalpha() and piccolo(idx[t])):
            out.append((parola_davanti(posto, spazio), "".join(scritto(idx[t]) for t in range(k, j) if not pg.ch[idx[t]].isspace()), verso, (k, j)))
        k = max(j, k + 1)
    return out


def richiami_davanti(pg, idx: list[int]) -> list[tuple[str, str, str, tuple[int, int]]]:
    """Nel PDF, le cifre, le lettere e i richiami piccoli e alzati davanti a una parola in mezzo a un blocco, «and §Department», «Italy ᵇSchool»,
    «the ¹H NMR»: come corse_alzate, ma con l'inizio della parola che segue, e «davanti». Fra il segno e la sua parola lo strato di
    testo puo' andare a capo: vale se sulla pagina si toccano, o quasi, e la parola di prima e' piu' lontana."""
    out, k = [], next((t for t, n in enumerate(idx) if not pg.ch[n].isspace()), 0) + 1
    segno = lambda c: c.isdigit() or c in RICHIAMI or c in LETTERE_SU  # noqa: E731
    while k < len(idx):
        if not segno(pg.ch[idx[k]]) or not (pg.ch[idx[k - 1]].isspace() or pg.ch[idx[k - 1]] in "(["):
            k += 1
            continue
        j = k
        while j < len(idx) and (segno(pg.ch[idx[j]]) or pg.ch[idx[j]] in ",;" and j > k and j + 1 < len(idx) and segno(pg.ch[idx[j + 1]])):
            j += 1
        t = j
        while t < len(idx) and pg.ch[idx[t]].isspace():
            t += 1
        # una lettera davanti a una minuscola puo' essere una parola, «a method», di una riga che la scansione stampa storta
        if t < len(idx) and pg.ch[idx[t]].isalpha() and (pg.ch[idx[t]].isupper() or pg.ch[idx[j - 1]] not in LETTERE_SU):
            m, corpo = idx[t], pg.taglia[idx[t]]
            # uno spazio della riga e' largo almeno un quarto del corpo
            dopo, q = (pg.x0[m] - pg.x1[idx[j - 1]]) * pg.w / corpo, k - 1
            while q > 0 and pg.ch[idx[q]].isspace():
                q -= 1
            # in testa a una riga non puo' essere di un'altra parola; in mezzo, e' di quella che gli sta piu' vicina
            in_testa = abs(pg.base[idx[q]] - pg.base[m]) > 0.5 * corpo
            lontana = (pg.x0[idx[k]] - pg.x1[idx[q]]) * pg.w / corpo > dopo + 0.05
            vicino = t == j or -0.3 < dopo < (0.6 if in_testa else 0.22 if lontana else 0.12)
            if vicino and all(pg.taglia[idx[q]] < 0.85 * corpo for q in range(k, j)) \
                    and all((0.2 if pg.ch[idx[q]] != "*" else 0) * corpo < pg.base[idx[q]] - pg.base[m] < corpo for q in range(k, j)):
                parola = ""
                while t < len(idx) and pg.ch[idx[t]].isalpha() and len(parola) < 4:
                    parola += pg.ch[idx[t]]
                    t += 1
                out.append((parola, "".join(pg.ch[idx[q]] for q in range(k, j)), "davanti", (k, j)))
        k = max(j, k + 1)
    return out


def citazioni_della_pagina(pg, idx: list[int]) -> list[tuple[str, bool, bool, str]]:
    """Nel PDF, le citazioni fra quadre di una zona, nell'ordine in cui stanno: le note; se la pagina le stampa tutte in apice, ogni carattere piccolo e
    alzato sulla lettera che ha accanto nella sua riga; se stanno attaccate a cio' che le precede; e le note come sono stampate, «1–3»."""
    import statistics
    lettere = [pg.taglia[n] for n in idx if pg.ch[n].isalpha()]
    if not lettere:
        return []
    normale, out = statistics.median(lettere), []
    grande = lambda n: pg.ch[n].strip() and pg.taglia[n] >= 0.85 * normale  # noqa: E731
    testo = "".join(pg.ch[n][:1] or " " for n in idx)
    for m in re.finditer(rf"\[\s*{riscrivi.NOTE_CITATE}\s*\]", testo):
        # una citazione che va a capo ha accanto due righe: conta quella di ogni carattere
        accanto = [n for n in (next((idx[k] for k in range(m.start() - 1, -1, -1) if grande(idx[k])), None), next((idx[k] for k in range(m.end(), len(idx)) if grande(idx[k])), None)) if n is not None]
        su = all(not grande(n) and any(0.15 * normale < pg.base[n] - pg.base[v] < 0.8 * normale for v in accanto) for n in (idx[k] for k in range(m.start(), m.end())) if pg.ch[n].strip())
        # il trattino corto ha tre codici, e si scrive con il suo
        stampate = re.sub("[‐‑]", "-", riscrivi.note_scritte(m[0][1:-1]))
        out.append((riscrivi.note_di(stampate), su, m.start() > 0 and not testo[m.start() - 1].isspace(), stampate))
    return out


def citazioni_in_apice(testo: str, nella_pagina: list[tuple[str, bool, bool, str]]) -> tuple[str, int]:
    """Il paragrafo con le citazioni fra quadre in apice dove la pagina le stampa cosi', con il suo trattino, attaccate alla parola se lo sono nella pagina, e con i loro
    collegamenti; e quante. Della stessa citazione che la pagina ha in apice in un posto e in linea in un altro dice quale e' l'ordine."""
    sue = riscrivi.citazioni_del_testo(testo)
    quali: dict[int, tuple[bool, bool, str]] = {}
    for blocco in difflib.SequenceMatcher(None, [x[0] for x in nella_pagina], [x.note for x in sue], autojunk=False).get_matching_blocks():
        quali.update({blocco.b + k: nella_pagina[blocco.a + k][1:] for k in range(blocco.size)})
    out, fine, quante = "", 0, 0
    for k, x in enumerate(sue):
        uguali = [y[1:] for y in nella_pagina if y[0] == x.note]
        su, attaccata, stampate = uguali[0] if uguali and len(set(uguali)) == 1 else quali.get(k, (False, False, ""))
        # di una gia' in apice si corregge il trattino; un elenco senza quadre resta com'e'
        if not su or x.in_apice and (not x.con_le_quadre or "".join(nota for nota, _ in x.pezzi) == stampate):
            continue
        # le quadre di una citazione collegata si scrivono a parole: fra quelle del collegamento due sole si leggono male
        if not any(u for _, u in x.pezzi):
            nuovo = f"$^{{[{stampate}]}}$"
        elif len(x.pezzi) == 1:
            nuovo = f"[$^{{\\lbrack {stampate}\\rbrack}}$]{x.pezzi[0][1]}"
        else:
            nuovo, corsa, resto = "", "\\lbrack ", stampate
            for nota, u in x.pezzi:
                nota, resto = resto[:len(nota)], resto[len(nota):]
                if u:
                    nuovo, corsa = nuovo + (f"$^{{{corsa.strip()}}}$" if corsa else "") + f"[$^{{{nota}}}$]{u}", ""
                else:
                    corsa += nota
            nuovo += f"$^{{{corsa}\\rbrack}}$"
        out += testo[fine:x.da] + ("" if attaccata and testo[:x.da].strip() else x.spazio)
        # due formule attaccate non devono sembrare «$$»
        out += " " * (out.endswith("$") and nuovo.startswith("$")) + nuovo + " " * (testo[x.a:x.a + 1] == "$")
        fine, quante = x.a, quante + 1
    return out + testo[fine:], quante


FORMULA_IN_LINEA = re.compile(r"(?<![\\$])\$(?!\$)((?:[^$\\]|\\.)+?)(?<!\\)\$")
BARRE_INTORNO = [
    (re.compile(r"^\s*\\left\s*\|((?:(?!\\left|\\right|\|).)*)\\right\s*\|\s*$", re.S), ""),
    (re.compile(r"^\s*\|([^|]*)\|\s*$", re.S), ""),
    (re.compile(r"^\s*\\left\s*\|((?:(?!\\left|\\right|\|).)*)\\right\s*\)\s*$", re.S), ")"),
]


def senza_barre(testo: str) -> str:
    """Le formule in linea chiuse per intero tra barre, scritte senza le barre."""
    def togli(m):
        for schema, dopo in BARRE_INTORNO:
            mm = schema.match(m.group(1))
            if mm and mm.group(1).strip():
                return f"${mm.group(1).strip()}${dopo}"
        return m.group(0)
    return FORMULA_IN_LINEA.sub(togli, testo)


ACCENTI_LATEX = {"puntino": r"\dot", "due puntini": r"\ddot", "cappello": r"\hat", "barra": r"\bar",
                 "tilde": r"\tilde", "freccia": r"\vec"}


def accenti_sopra(blocchi: list[str], origini: list[dict], pdf: Path, raw: Path):
    """Accenti scritti nel PDF come carattere a parte, senza codice valido (il puntino di ṁ, q̇): MinerU li
    rende con «�» dopo la lettera («m�»). Che cosa sia quel carattere lo dice la tabella _raw/accenti.json
    ({"<font> U+XXXX": {"accento": "puntino", "chi": ..., "quando": ...}}), confermata da una persona.
    Nel PDF si cercano i caratteri di quella tabella che stanno sopra una lettera (centro dentro la
    lettera, stessa riga); nel blocco del .md le «lettera + �» devono essere tante quante e con le stesse
    lettere, nello stesso ordine: allora diventano $\\dot{m}$. Altrimenti il blocco resta com'e'."""
    f = raw / "accenti.json"
    if not f.exists():
        return
    tabella = {k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items()
               if (v.get("chi") or "").strip() and v.get("accento") in ACCENTI_LATEX}
    if not tabella:
        return
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina, disegno_carattere, stesso_disegno, senza_codice
    doc = pdfium.PdfDocument(str(pdf))
    pagine: dict = {}
    fogli: dict = {}      # pagina -> (pagina del PDF, il suo testo): servono per guardare il disegno
    disegni: dict = {}    # (pagina, carattere) -> accento riconosciuto dal disegno, oppure None
    con_disegno = [(v["disegno"], v["accento"]) for v in tabella.values() if v.get("disegno")]
    senza_disegno = {k: v["accento"] for k, v in tabella.items() if not v.get("disegno")}

    def accento_di(p: int, n: int):
        """Che accento e' il carattere n della pagina p, oppure None. La conferma della persona vale per il
        disegno che ha guardato: stesso disegno = stesso accento, qualunque codice gli dia il PDF."""
        if (p, n) not in disegni:
            pg = pagine[p]
            trovato = senza_disegno.get(f"{pg.font[n]} U+{ord(pg.originale[n][0]):04X}")
            if trovato is None and con_disegno and (senza_codice(pg.originale[n]) or pg.err[n]):
                if p not in fogli:
                    fogli[p] = (doc[p], doc[p].get_textpage())
                d = disegno_carattere(fogli[p][0], fogli[p][1], pg.numero[n], pg.taglia[n])
                trovato = next((acc for dis, acc in con_disegno if stesso_disegno(d, dis)), None)
            disegni[(p, n)] = trovato
        return disegni[(p, n)]

    fatti = lasciati = tolti = 0
    rotto = re.compile(r"([A-Za-z])[ \t]?�")
    for k, o in enumerate(origini):
        if "�" not in blocchi[k] or o["tipo"] not in TIPI_PROSA:
            continue
        trovati = []  # (pagina, y, x, lettera, accento)
        altri = 0     # caratteri senza codice valido che non sono accenti della tabella
        for fo in o["fonti"]:
            if fo["p"] not in pagine:
                pagine[fo["p"]] = Pagina(doc, fo["p"])
            pg = pagine[fo["p"]]
            x0, y0, x1, y1 = fo["bbox"]
            idx = [n for n in range(len(pg.ch))
                   if x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002]
            for n in idx:
                if not (senza_codice(pg.originale[n]) or pg.err[n]):
                    continue
                accento = accento_di(fo["p"], n)
                if accento is None:
                    altri += 1
                    continue
                xc = (pg.x0[n] + pg.x1[n]) / 2
                sotto = [m for m in idx if m != n and pg.originale[m].isalpha()
                         and pg.x0[m] <= xc <= pg.x1[m] and abs(pg.base[m] - pg.base[n]) < 3]
                if len(sotto) == 1:
                    trovati.append((fo["p"], round(pg.cy[n], 3), pg.x0[n], pg.originale[sotto[0]], accento))
        trovati.sort()
        protetti = [m.span() for m in re.finditer(r"(?<!\\)\$(?:[^$\\]|\\.)+?(?<!\\)\$", blocchi[k])]
        nel_md = [m for m in rotto.finditer(blocchi[k]) if not any(s <= m.start() < e for s, e in protetti)]
        disponibili = collections.Counter((t[3], t[4]) for t in trovati)
        per_lettera = {t[3]: t[4] for t in trovati}
        # ogni «lettera + �» del .md deve avere nel PDF del blocco un accento sopra la stessa lettera (il
        # PDF puo' averne di piu': quelli che MinerU ha gia' scritto bene come formula, $\dot{m}$)
        richiesti = collections.Counter(m.group(1) for m in nel_md)
        da_lettera = bool(nel_md) and not any(
            len({t[4] for t in trovati if t[3] == x}) != 1 or disponibili[(x, per_lettera.get(x))] < n
            for x, n in richiesti.items())
        if da_lettera:
            testo, pezzi, fine = blocchi[k], [], 0
            for m in nel_md:
                pezzi.append(testo[fine:m.start()] + f"${ACCENTI_LATEX[per_lettera[m.group(1)]]}{{{m.group(1)}}}$")
                fine = m.end()
            blocchi[k] = "".join(pezzi) + testo[fine:]
            fatti += len(nel_md)
        # «�» rimasti da soli ("$\dot{m}_g = 0.05$ kg/s � ,"): l'accento e' gia' scritto nella formula e il suo
        # carattere e' finito piu' in la' nel testo. Si tolgono solo se: nel PDF del blocco non ci sono altri
        # caratteri senza codice; ogni accento del PDF ha gia' la sua lettera accentata nel .md (stessa lettera,
        # almeno tante volte); i «�» soli non sono piu' degli accenti del PDF
        protetti = [m.span() for m in re.finditer(r"(?<!\\)\$(?:[^$\\]|\\.)+?(?<!\\)\$", blocchi[k])]
        soli = [m for m in re.finditer(r"[ \t]?�([ \t](?=[,.;:?!)]))?", blocchi[k])
                if not any(s <= m.start() < e for s, e in protetti)]
        if soli and trovati and not altri and len(soli) <= len(trovati) and all(
                blocchi[k].count(f"{ACCENTI_LATEX[acc]}{{{x}}}") >= n for (x, acc), n in disponibili.items()):
            testo, pezzi, fine = blocchi[k], [], 0
            for m in soli:
                pezzi.append(testo[fine:m.start()])
                fine = m.end()
            blocchi[k] = "".join(pezzi) + testo[fine:]
            tolti += len(soli)
        elif nel_md and not da_lettera:
            lasciati += 1
    if fatti or lasciati or tolti:
        avvisi.append(f"accenti sopra le lettere (tabella accenti.json): {fatti} scritti, {lasciati} blocchi "
                      f"lasciati com'erano (lettere o quantita' non coincidono con il PDF), {tolti} segni «�» "
                      "rimasti soli tolti (l'accento era gia' scritto nella formula)")


def capilettera(blocchi: list[str], origini: list[dict], pdf: Path):
    """La lettera iniziale grande di un capitolo (capolettera) a volte resta fuori dalla zona letta da
    MinerU: il .md comincia con «n this chapter». Si rimette solo se: il blocco di testo comincia con una
    minuscola; nel PDF, vicino all'angolo in alto a sinistra del blocco, c'e' una lettera maiuscola molto
    piu' grande del testo; nel testo del PDF quella lettera e' seguita (spazi a parte) proprio
    dall'inizio del blocco."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina
    doc = pdfium.PdfDocument(str(pdf))
    pagine: dict = {}
    fatti = 0
    for k, o in enumerate(origini):
        t = blocchi[k]
        if o["tipo"] != "testo" or not o["fonti"] or not t[:1].islower():
            continue
        fo = o["fonti"][0]
        if fo["p"] not in pagine:
            pagine[fo["p"]] = Pagina(doc, fo["p"])
        pg = pagine[fo["p"]]
        x0, y0, x1, y1 = fo["bbox"]
        taglie = sorted(pg.taglia[n] for n in range(len(pg.ch)) if pg.ch[n].isalpha() and pg.taglia[n] > 1.5)
        if not taglie:
            continue
        normale = taglie[len(taglie) // 2]
        grandi = [n for n in range(len(pg.ch)) if pg.ch[n].isupper() and pg.taglia[n] > 1.8 * normale
                  and x0 - 0.12 <= pg.x0[n] <= x0 + 0.02 and y0 - 0.04 <= pg.cy[n] <= y0 + 0.08]
        if len(grandi) != 1:
            continue
        n = grandi[0]
        dopo = "".join(c for c in pg.ch[n + 1:n + 60] if not c.isspace())
        inizio = "".join(c for c in t[:30] if not c.isspace())[:10]
        if len(inizio) >= 5 and dopo.startswith(inizio):
            blocchi[k] = pg.ch[n] + t
            fatti += 1
    if fatti:
        avvisi.append(f"capilettera rimessi all'inizio del paragrafo: {fatti}")


def barre_spurie(blocchi: list[str], origini: list[dict], pdf: Path):
    """MinerU a volte chiude una formula in linea tra barre di valore assoluto che il PDF non ha
    ("$\\left|A_{1}\\right|$" dove il PDF scrive A1). Si tolgono solo se: la formula intera e' tra le
    barre; nel testo del PDF di quel blocco non c'e' nessuna barra; dopo il cambio, il blocco non ha meno
    parentesi tonde del PDF (a volte la barra di destra e' una ")" letta male: allora il punto resta
    aperto per la verifica)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina
    doc = pdfium.PdfDocument(str(pdf))
    pagine: dict = {}
    fatti = lasciati = 0
    for k, o in enumerate(origini):
        if o["tipo"] not in TIPI_PROSA or o["tipo"] == "tabella" or "|" not in blocchi[k]:
            continue
        testo_a = []
        for f in o["fonti"]:
            if f["p"] not in pagine:
                pagine[f["p"]] = Pagina(doc, f["p"])
            pg = pagine[f["p"]]
            x0, y0, x1, y1 = f["bbox"]
            testo_a.append("".join(pg.ch[n] for n in range(len(pg.ch))
                                   if x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002))
        a = "".join(testo_a)
        if not a or "|" in a or "∣" in a:
            continue

        nuovo = senza_barre(blocchi[k])
        if nuovo == blocchi[k]:
            continue
        if any(nuovo.count(c) < a.count(c) for c in "()"):
            lasciati += 1
            continue
        fatti += nuovo.count("$") and (blocchi[k].count("|") - nuovo.count("|")) // 2
        blocchi[k] = nuovo
    if fatti or lasciati:
        avvisi.append(f"barre di valore assoluto che il PDF non ha: {fatti} tolte, {lasciati} blocchi lasciati "
                      "(togliendole si perdeva una parentesi del PDF)")


def trattini_a_capo(blocchi: list[str], origini: list[dict], pdf: Path, pagine_idx: list[int]):
    """MinerU ricompone le parole spezzate a fine riga, ma cosi' perde il trattino delle parole composte
    ("two-" a capo "dimensional" diventa "twodimensional"). Il PDF segna il trattino di fine riga con un
    carattere di servizio (\\x02). Per ognuno si guarda il testo del PDF di queste pagine: se la parola
    composta compare altrove con il trattino in mezzo a una riga, e la parola unita non compare mai, il
    trattino e' vero e nel blocco del .md la parola unita si riscrive con il trattino. E' la stessa regola
    con cui la verifica decide i trattini a capo. In tutti gli altri casi resta com'e'."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina
    doc = pdfium.PdfDocument(str(pdf))
    parole, composte = set(), set()
    for p in pagine_idx:
        t = doc[p].get_textpage().get_text_range()
        parole.update(w.lower() for w in re.findall(r"[^\W\d_]{2,}", t))
        composte.update(w.lower() for w in re.findall(r"[^\W\d_]+-[^\W\d_]+", t))
    pagine: dict = {}
    fatti = 0
    for k, o in enumerate(origini):
        if o["tipo"] not in TIPI_PROSA or o["tipo"] == "tabella":
            continue
        vere = set()
        for f in o["fonti"]:
            if f["p"] not in pagine:
                pagine[f["p"]] = Pagina(doc, f["p"])
            pg = pagine[f["p"]]
            x0, y0, x1, y1 = f["bbox"]
            for n in range(len(pg.ch)):
                if pg.originale[n] != "\x02" or not (x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002):
                    continue
                i = n - 1
                while i >= 0 and pg.originale[i].isalpha():
                    i -= 1
                sinistra = "".join(pg.originale[i + 1:n])
                m = n + 1
                while m < len(pg.originale) and pg.originale[m].isspace():
                    m += 1
                j = m
                while j < len(pg.originale) and pg.originale[j].isalpha():
                    j += 1
                destra = "".join(pg.originale[m:j])
                if sinistra and destra and (sinistra + "-" + destra).lower() in composte \
                        and (sinistra + destra).lower() not in parole:
                    vere.add((sinistra, destra))
        if not vere:
            continue
        protetti = [m.span() for m in re.finditer(r"(?<!\\)\$(?:[^$\\]|\\.)+?(?<!\\)\$|\]\([^)]*\)", blocchi[k])]
        for sinistra, destra in vere:
            schema = re.compile(r"(?<![^\W\d_])" + re.escape(sinistra + destra) + r"(?![^\W\d_])")
            testo, pezzi, fine = blocchi[k], [], 0
            for m in schema.finditer(testo):
                if any(s <= m.start() < e for s, e in protetti):
                    continue
                pezzi.append(testo[fine:m.start()] + sinistra + "-" + destra)
                fine = m.end()
                fatti += 1
            if pezzi:
                blocchi[k] = "".join(pezzi) + testo[fine:]
                protetti = [m.span() for m in re.finditer(r"(?<!\\)\$(?:[^$\\]|\\.)+?(?<!\\)\$|\]\([^)]*\)", blocchi[k])]
    if fatti:
        avvisi.append(f"trattini di parole composte persi a fine riga e rimessi (li decide il testo del PDF): {fatti}")


PEDICE_ZERO = re.compile(r"(?<![\\A-Za-z])([A-Z])_(?:\{[0o]\}|[0o])(?![A-Za-z0-9_^])")


def sigle_in_linea(blocchi: list[str], origini: list[dict], pdf: Path):
    """I numeri con un nome di due lettere (Fo, il numero di Fourier) MinerU li scrive a volte come una
    lettera con pedice zero: "$F_{0}>0.2$" dove il PDF scrive Fo. Lo decide il testo del PDF del blocco:
    se la maiuscola e' seguita da una «o» lettera, della stessa grandezza e sulla stessa riga, che chiude la
    parola, tante volte quante nel .md, e mai da un pedice (o oppure 0 piccolo), si scrive "Fo"."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina
    doc = pdfium.PdfDocument(str(pdf))
    pagine: dict = {}
    fatti = lasciati = 0
    for k, o in enumerate(origini):
        if o["tipo"] not in TIPI_PROSA or o["tipo"] == "tabella" or "$" not in blocchi[k]:
            continue
        formule = [m for m in FORMULA_IN_LINEA.finditer(blocchi[k]) if PEDICE_ZERO.search(m.group(1))]
        if not formule:
            continue
        richiesti = collections.Counter(x for m in formule for x in PEDICE_ZERO.findall(m.group(1)))
        in_linea, pedice = collections.Counter(), collections.Counter()
        for f in o["fonti"]:
            if f["p"] not in pagine:
                pagine[f["p"]] = Pagina(doc, f["p"])
            pg = pagine[f["p"]]
            x0, y0, x1, y1 = f["bbox"]
            for n in range(len(pg.ch) - 1):
                if pg.ch[n] not in richiesti or pg.ch[n + 1] not in ("o", "0") \
                        or not (x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002):
                    continue
                if pg.taglia[n + 1] < 0.85 * pg.taglia[n]:
                    pedice[pg.ch[n]] += 1
                elif pg.ch[n + 1] == "o" and abs(pg.base[n + 1] - pg.base[n]) < 0.08 * pg.taglia[n] \
                        and not (n > 0 and pg.ch[n - 1].isalpha()) \
                        and not (n + 2 < len(pg.ch) and pg.ch[n + 2].isalnum()):
                    in_linea[pg.ch[n]] += 1
        buone = {x for x, q in richiesti.items() if in_linea[x] >= q and not pedice[x]}
        lasciati += sum(q for x, q in richiesti.items() if x not in buone)
        if not buone:
            continue

        def scrivi(m):
            corpo = PEDICE_ZERO.sub(lambda s: s.group(1) + "o" if s.group(1) in buone else s.group(0), m.group(1))
            return f"${corpo}$"
        nuovo = FORMULA_IN_LINEA.sub(scrivi, blocchi[k])
        fatti += sum(richiesti[x] for x in buone)
        blocchi[k] = nuovo
    if fatti or lasciati:
        avvisi.append(f"sigle di due lettere scritte con pedice zero (Fo): {fatti} riscritte come nel PDF, "
                      f"{lasciati} lasciate (nel PDF del blocco non c'e' la sigla, o c'e' anche un pedice)")


# un segno in coda a una formula che MinerU ha letto al posto di un trattino, fuori da un apice: «\\mathrm{CaCl_{2}\\cdot}»
SEGNO_IN_CODA = re.compile(r"(?<!\^)(?<!\^\{)(?:\\cdot|[-−–])\s*(?=\}*\s*$)")


def trattini_dopo_formula(blocchi: list[str], origini: list[dict], pdf: Path):
    """Un nome composto con una formula, «CaCl₂-crosslinked»: MinerU ne legge il trattino come un segno della formula, lo raddoppia
    o lo perde. Si scrive come la pagina se nel PDF del blocco la formula ha il trattino attaccato e poi quella parola, e mai
    la parola senza trattino. Uno spazio dopo il trattino, «CaCl₂- and», resta; l'a capo no."""
    from verifica import Pagina, latex_visibile
    doc, pagine, fatti = pdfium.PdfDocument(str(pdf)), {}, 0
    for k, o in enumerate(origini):
        if o["tipo"] not in TIPI_PROSA or o["tipo"] == "tabella" or "$" not in blocchi[k]:
            continue
        testo, fine, pezzi, a = blocchi[k], 0, [], None
        for m in FORMULA_IN_LINEA.finditer(testo):
            dopo = re.match(r"(\s*[-‐‑]?\s*)([^\W\d_]{2,})", testo[m.end():])
            nucleo = SEGNO_IN_CODA.sub("", m.group(1)).rstrip()
            vista = re.sub(r"\s", "", latex_visibile(nucleo))
            if not dopo or len(vista) < 2 or not vista[-1].isalnum():
                continue
            if a is None:
                a = ""
                for f in o["fonti"]:
                    pg = pagine.setdefault(f["p"], None) or Pagina(doc, f["p"])
                    pagine[f["p"]] = pg
                    x0, y0, x1, y1 = f["bbox"]
                    a += "".join("\n" if pg.ch[n] in "\r\n" else " " if pg.ch[n].isspace() else pg.ch[n] for n in range(len(pg.ch))
                                 if pg.ch[n] and x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002) + "\n"
            composta = r"\s?".join(map(re.escape, vista))
            trovati = re.findall(composta + r"[-‐‑\x02\xad]([ \n]*)" + re.escape(dopo.group(2)) + r"\b", a)
            if not trovati or re.search(composta + r"[ \n]+" + re.escape(dopo.group(2)) + r"\b", a):
                continue
            staccati = {"" if "\n" in t or not t else " " for t in trovati}
            nuovo = f"${nucleo}$-{staccati.pop()}{dopo.group(2)}" if len(staccati) == 1 else None
            if nuovo is None or nuovo == testo[m.start():m.end() + dopo.end()]:
                continue
            pezzi.append(testo[fine:m.start()] + nuovo)
            fine = m.end() + dopo.end()
            fatti += 1
        if pezzi:
            blocchi[k] = "".join(pezzi) + testo[fine:]
    if fatti:
        avvisi.append(f"nomi composti con una formula: {fatti} trattini scritti come nel PDF")


CODA_FORMULA = re.compile(r"(?<![\\$])\$(?!\$)((?:[^$\\]|\\.)+?)\s*([.,;:])\s*\$( ?[.,;:])?(?= ?([^$\n]{0,40}))")
PAROLA = re.compile(r"\d+(?:[.,]\d+)*|[^\W\d_]+")


def punteggiatura_formule(blocchi: list[str], origini: list[dict], pdf: Path):
    """MinerU a volte sbaglia il segno di punteggiatura in coda a una formula in linea: lo raddoppia
    ("$x = 0,0.25.$ , and" dove il PDF scrive "x = 0, 0.25, and") o mette un punto prima di una parola
    minuscola ("$\\alpha = 0.2, 0.9.$ and 0.8" dove il PDF ha la virgola). Solo in questi due casi si
    guarda il testo del PDF del blocco: tra l'ultima lettera o cifra della formula e le due parole che la
    seguono, che punteggiatura c'e'? Se nel blocco quel punto si trova, e sempre con la stessa
    punteggiatura, si scrive quella, fuori dalla formula. Se il PDF li' ha una parentesi chiusa che alla
    formula manca (il «.» era una «)» letta male), si rimette la parentesi. Altrimenti resta com'e'."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina, latex_visibile
    doc = pdfium.PdfDocument(str(pdf))
    pagine: dict = {}
    fatti = lasciati = 0
    for k, o in enumerate(origini):
        if o["tipo"] not in TIPI_PROSA or o["tipo"] == "tabella" or "$" not in blocchi[k]:
            continue
        candidati = [m for m in CODA_FORMULA.finditer(blocchi[k])
                     if m.group(3) or (m.group(2) == "." and re.match(r"[a-z]", m.group(4) or ""))]
        if not candidati:
            continue
        testo_a = []
        for f in o["fonti"]:
            if f["p"] not in pagine:
                pagine[f["p"]] = Pagina(doc, f["p"])
            pg = pagine[f["p"]]
            x0, y0, x1, y1 = f["bbox"]
            testo_a.append("".join(pg.ch[n] for n in range(len(pg.ch))
                                   if x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002))
        a = " ".join(testo_a)
        if not a.strip():
            continue
        testo, pezzi, fine = blocchi[k], [], 0
        for m in candidati:
            corpo, p1, p2 = m.group(1), m.group(2), (m.group(3) or "").strip()
            vis = [c for c in latex_visibile(corpo) if c.isalnum()]
            parole = PAROLA.findall(m.group(4) or "")[:2]
            if not vis or not parole or len("".join(parole)) < 3:
                lasciati += 1
                continue
            schema = re.compile(re.escape(vis[-1]) + r"([)\]]?)\s*([.,;:]*)\s*" + r"[.,;:]?\s+".join(re.escape(x) for x in parole)
                                + r"(?![^\W_])")
            esiti = {(mm.group(1), mm.group(2)) for mm in schema.finditer(a)}
            if len(esiti) != 1:
                lasciati += 1
                continue
            chiusa, segno = esiti.pop()
            if chiusa and corpo.count("(") + corpo.count("[") <= corpo.count(")") + corpo.count("]"):
                chiusa = ""
            if not chiusa and segno == p1 + p2:
                continue  # gia' come nel PDF
            if not chiusa and segno == "." and not p2:
                continue  # punto nel PDF e punto nel .md: niente da cambiare
            pezzi.append(testo[fine:m.start()] + f"${corpo.rstrip()}{chiusa}${segno}")
            fine = m.end()
            fatti += 1
        blocchi[k] = "".join(pezzi) + testo[fine:]
    if fatti or lasciati:
        avvisi.append(f"punteggiatura in coda alle formule in linea: {fatti} sistemate come nel PDF, {lasciati} "
                      "lasciate com'erano (il punto non si trova nel testo del PDF, o non in modo unico)")


# fra un nome e il suo richiamo il .md puo' avere la fine di un collegamento, «[Ada Neri,](indirizzo)§»
CHIUDE_COLLEGAMENTO = r"(?P<collegamento>(?:\]\((?:[^()\s]|\([^()\s]*\))*(?:\s+\"[^\"]*\")?\))?)"


IN_OGNI_FORMA = lambda c: f"[{re.escape(c)}{c.translate(APICI)}{c.translate(PEDICI)}]" if c in SCRITTI else re.escape(c)  # noqa: E731
# lo stesso segno con due codici, per confrontare la pagina con il .md
UN_CODICE = str.maketrans({"⋅": "·", "•": "·", "∙": "·", "’": "'", "‘": "'", "“": '"', "”": '"'})


def apice_della_lettura(cifre_: str) -> re.Pattern:
    """Un apice di cifre, attaccato alla sua parola, in ogni forma che la lettura gli da': «- 1»; «�1», dove il PDF porta il segno senza un codice; «�$^{1}$» e «$^{-}$1», dove
    ne ha alzato un pezzo solo; «- ⁻¹», con il segno due volte."""
    fra, segno = r"[\s${}^]{0,6}", f"[⁻�{TRATTI}]"
    con_il_segno = cifre_[0] in TRATTI
    return re.compile((f"(?:{fra}{segno})+" if con_il_segno else "") + "".join(fra + (segno if c in TRATTI else IN_OGNI_FORMA(c)) for c in cifre_[con_il_segno:])
                      + r"(?:\}?\$)?(?![\d⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])")


def in_apice(cifre_: str, verso: str = "su") -> str:
    """Come si scrive un apice, o un pedice: con i caratteri di Unicode, o come formula se ha un segno che Unicode non ha in apice ne' in pedice; un trattino in testa e' il segno
    dell'esponente."""
    if cifre_[0] in LETTERE_SU:
        return "".join(LETTERE_SU.get(c, c) for c in cifre_)
    if any(c in RICHIAMI for c in cifre_) or any(c in SEPARATORI_SU or c in FRA_DUE_CIFRE["giu"] for c in cifre_[1:]):
        return ("$_{" if verso == "giu" else "$^{") + "".join(RICHIAMI.get(c, "-" if c in TRATTI else c) for c in cifre_) + "}$"
    return re.sub(f"[{TRATTI}]", "−", cifre_).translate(PEDICI if verso == "giu" else APICI)


def apici_attaccati(testo: str, parola: str, cifre_: str, nuovo: str, protetti: list[tuple[int, int]]) -> tuple[str, int]:
    """Il testo con un apice di cifre al posto di tutto cio' che la lettura ha scritto per lui attaccato alla sua parola, qualunque forma abbia; e quanti. Uno staccato e senza un
    segno, «kg 2», puo' essere il numero che viene dopo: di chi e' lo dice la frase intorno (apici_persi)."""
    forme, gia_alzato = apice_della_lettura(cifre_), re.compile(r"\s*(?:\$\^\{?\s?" + r"\s?".join(f"[{TRATTI}]" if c in TRATTI else re.escape(c) for c in cifre_) + r"\s?\}?\$|" + re.escape(nuovo) + ")")
    out, fine, quanti = "", 0, 0
    for m in re.finditer(parola, testo):
        x = forme.match(testo, m.end())
        if not x or any(s <= m.end("prima") - 1 < e for s, e in protetti):
            continue
        # un pezzo di un'altra formula non e' una sua forma, e il «$» che la segue puo' aprire la formula dopo
        forma = next((t for t in (x[0], x[0].removesuffix("$")) if t.count("$") % 2 == 0 and t.count("{") == t.count("}")), "")
        if forma and not gia_alzato.fullmatch(forma) and not (forma[0].isspace() and forma.strip().isdigit()):
            fino = m.end() + len(forma)
            # due formule attaccate non devono sembrare «$$»
            out += testo[fine:m.end()] + nuovo + " " * (nuovo.endswith("$") and testo[fino:fino + 1] == "$")
            fine, quanti = fino, quanti + 1
    return out + testo[fine:], quanti


def parole_e_segni(caratteri: list[tuple[str, int, int, str]]) -> tuple[list[tuple[str, int, int]], list[tuple[int, str, int, int]]]:
    """Di un testo a caratteri semplici, ognuno con il suo posto e la sua altezza: le parole, i numeri e i segni, fra un inizio e una fine; e gli apici, ognuno con quante parole ha
    davanti. I segni del Markdown, che la pagina non ha, non contano."""
    parole, apici, specie, fino, era = [("⊢", 0, 0)], [], "", 0, ""
    for c, da, a, altezza in caratteri:
        # un segno di formula divide due parole, e un carattere tolto no; un pedice sta attaccato alla sua lettera, «T_{o}», come la pagina lo stampa
        attaccato = da == fino or altezza == specie == "su" or altezza == "giu" or era == "giu" and da == fino + 1
        specie, fino, era = specie if attaccato else "", a, altezza
        if not c:
            continue
        c = unicodedata.normalize("NFKC", c) if c.isalpha() else "-" if c in TRATTI + "\ufffd" or SENZA_CODICE.fullmatch(c) else c.translate(UN_CODICE)
        if altezza == "su":
            if c.isspace():
                continue
            if specie == "su":
                apici[-1] = (*apici[-1][:1], apici[-1][1] + c, apici[-1][2], a)
            else:
                apici.append((len(parole), c, da, a))
            specie = "su"
        elif c.isspace() or c in "*|#`":
            specie = ""
        else:
            altra = "lettera" if c.isalpha() else "cifra" if c.isdigit() else "segno"
            if altra == specie != "segno":
                parole[-1] = (parole[-1][0] + c, parole[-1][1], a)
            else:
                parole.append((c, da, a))
            specie = altra
    fine = caratteri[-1][2] if caratteri else 0
    return [*parole, ("⊣", fine, fine)], apici


def posto_certo(pagina: list[str], md: list[str], g: int, suoi: set[str]) -> tuple[int, int, bool] | None:
    """Il posto del .md che corrisponde a quello che nella pagina viene dopo g parole: quante parole ha davanti, quante dopo sono l'avanzo dell'apice, le sue cifre o il suo segno in
    linea, e se la frase e' la stessa per un tratto da tutte e due le parti. Niente se il posto non e' certo: la parola prima e quella dopo dell'apice, e di un'unita' o di una lettera sola anche cio' che le sta davanti, devono essere le stesse
    sulla pagina e nel .md, e in un posto solo di tutti e due; dove i posti sono di piu' si guarda piu' largo. E attorno il .md deve seguire la pagina."""
    def dove(parole: list[str], prima: list[str], dopo: list[str]) -> list[tuple[int, int]]:
        out = []
        for i in range(len(prima), len(parole) - len(dopo) + 1):
            if parole[i - len(prima):i] == prima:
                n = next((n for n in range(len(suoi) + 2) if parole[i + n:i + n + len(dopo)] == dopo and all(x in suoi for x in parole[i:i + n])), None)
                out += [] if n is None else [(i, n)]
        return out

    parola = lambda x: x.isalnum() or x in "⊢⊣"  # noqa: E731
    p, d = 1 if len(pagina[g - 1]) > 3 else min(2, g), next(n for n in range(1, len(pagina) - g + 1) if parola(pagina[g + n - 1]))
    while p < g and not any(map(parola, pagina[g - p:g])):
        p += 1
    while True:
        if len(dove(pagina, pagina[g - p:g], pagina[g:g + d])) == 1 and len(posti := dove(md, pagina[g - p:g], pagina[g:g + d])) < 2:
            break
        if p == g and d == len(pagina) - g:
            return None
        p, d = (p + 1, d) if p < g and (p <= d or d == len(pagina) - g) else (p, d + 1)
    if not posti:
        return None
    i, di_fila = posti[0][0], lambda x, y: sum(1 for _ in itertools.takewhile(lambda z: z[0] == z[1], zip(x, y)))
    # l'avanzo e' quello dopo cui la frase continua piu' a lungo: in «5 m2 2 days» il primo 2 e' dell'apice, e il secondo della frase
    n = max((n for n in range(len(suoi) + 2) if i + n <= len(md) and all(x in suoi for x in md[i:i + n])), key=lambda n: di_fila(pagina[g:], md[i + n:]))
    dietro, avanti = di_fila(reversed(pagina[:g]), reversed(md[:i])), di_fila(pagina[g:], md[i + n:])
    return (i, n, min(dietro, avanti) >= 4) if dietro + avanti >= min(6, len(pagina)) else None


COLLEGAMENTO = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\](?=\()")


def apici_persi(testo: str, caratteri: list[tuple[str, int, int, str]], corse: list[tuple[int, str]]) -> tuple[str, int]:
    """Il testo con gli apici che la pagina stampa e la lettura non ha, o ha letto a meta', il segno senza la cifra o la cifra senza il segno; e quanti. Si aggiunge solo quello che ha
    un posto certo, e che nel .md manca davvero: un'unita' sbagliata non la vede nessuno, e un apice che manca apre un punto. Le stesse cifre piu' lontano non si toccano.
    Le corse sono gli apici della pagina: il primo carattere di ognuno, e come sta scritto."""
    pagina, della_pagina = parole_e_segni(caratteri)
    solo_parole, scritte, rimessi = [x[0] for x in pagina], dict(corse), 0
    uguale = lambda t: re.sub(r"\s", "", "".join("-" if c in TRATTI + "\ufffd" or SENZA_CODICE.fullmatch(c) else c for c in t))  # noqa: E731
    cifre = lambda t: re.sub(r"\D", "", t)  # noqa: E731
    sue = [(g, scritte[da]) for g, _, da, _ in della_pagina if da in scritte]
    quanti = collections.Counter((solo_parole[g - 1], uguale(t)) for g, t in sue)
    for g, scritta in sue:
        indirizzi, formule = [m.span() for m in INDIRIZZO_DI_COLLEGAMENTO.finditer(testo)], [m.span() for m in FORMULA_IN_LINEA.finditer(testo)]
        # di un collegamento conta cio' che mostra, senza le sue quadre
        quadre = {n for m in COLLEGAMENTO.finditer(testo) for n in (m.start(), m.end(1))}
        md, del_md = parole_e_segni([x for x in ridotto(testo, segni_uniti=False) if x[1] not in quadre and not any(s < x[1] < e for s, e in indirizzi)])
        chi, posto = (solo_parole[g - 1], uguale(scritta)), posto_certo(solo_parole, [x[0] for x in md], g, set(re.findall(r"\d+|\D", uguale(scritta))))
        if not posto:
            continue
        i, n, la_stessa_frase = posto
        da, a = md[i - 1][2], md[i + n][1] if i + n < len(md) - 1 else len(testo)
        # il richiamo di un collegamento sta dopo il suo indirizzo
        da = next((e for s, e in indirizzi if s == da), da)
        qui = [x for x in del_md if i <= x[0] <= i + n]
        c_e = any(uguale(x[1]) == chi[1] for x in qui)
        # gli apici uguali si contano, perche' uno scritto altrove puo' essere questo. Non dove la frase e' la stessa da tutte e due le parti: li' il posto e' il suo, e la pagina puo'
        # averne altri che non si leggono
        manca = not c_e and (la_stessa_frase or sum((md[x[0] - 1][0], uguale(x[1])) == chi for x in del_md) < quanti[chi])
        # una formula, un collegamento o un altro apice non si toccano
        if not (manca or c_e and n) or "](" in testo[da:a] or any(s < da < e or n and s < a < e for s, e in [*indirizzi, *formule]) or any(cifre(x[1]) not in ("", cifre(chi[1])) for x in qui) \
                or manca and any(c in testo[da:a] for c in scritta if c in RICHIAMI):
            continue
        via = [(x[1], x[2]) for x in md[i:i + n]] + ([] if c_e else [next(((s, e) for s, e in formule if s < x[2] < e), (x[2], x[3])) for x in qui])
        resto = testo[da:a]
        for s, e in sorted(set(via), reverse=True):
            resto = resto[:s - da] + resto[e - da:]
        if via:
            resto = re.sub(r"\s{2,}", " ", resto) if md[i + n][0] not in tuple(")],.;:⊣") else resto.rstrip()
        nuovo = "" if c_e else in_apice(scritta)
        testo = testo[:da] + nuovo + " " * (nuovo.endswith("$") and (resto + testo[a:])[:1] == "$") + resto + testo[a:]
        rimessi += 1
    return testo, rimessi


def apici_pedici(blocchi: list[str], origini: list[dict], pdf: Path, pagine: dict | None = None):
    """MinerU scrive gli esponenti del testo normale come cifre piatte ("kg/m3", "CO2").
    Il PDF dice quali cifre sono piccole e alzate (o abbassate): quelle si scrivono ³ e ₂.
    Un elenco di richiami in apice, "8,14,15", e un indice decimale, "0.8", si scrivono interi, $^{8,14,15}$ e $^{0.8}$, perche' Unicode
    non ha quei segni in apice: alzarne la prima cifra sola ne farebbe un altro numero. Si cambia un "m3" del .md solo se nello stesso
    blocco il PDF non ha mai "m3" scritto piatto. Le lettere e le cifre restano quelle che erano: se ne aggiunge una solo dove la pagina ne ha una che la lettura ha perso.
    Una formula ($...$) resta com'e', salvo quella che e' solo un apice, o un pezzo di apice, «day$^{-}$», e quella di una citazione, «$[4]$»; di un collegamento si toccano le
    citazioni che mostra, e mai l'indirizzo."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verifica import Pagina, VistaGirata, verso_lettura  # stesse misure dei caratteri usate dalla verifica
    doc = pdfium.PdfDocument(str(pdf))
    pagine = {} if pagine is None else pagine
    fatti = lasciati = inseriti = 0
    for k, o in enumerate(origini):
        if o["tipo"] not in TIPI_PROSA or o.get("di_lato"):
            continue
        corse, testo_a, citate, caratteri, da_rimettere = [], [], [], [], []
        for f in o["fonti"]:
            if f["p"] not in pagine:
                pagine[f["p"]] = Pagina(doc, f["p"])
            pg = pagine[f["p"]]
            x0, y0, x1, y1 = f["bbox"]
            idx = [n for n in range(len(pg.ch))
                   if x0 - .002 <= pg.cx[n] <= x1 + .002 and y0 - .002 <= pg.cy[n] <= y1 + .002]
            # una tabella stampata di traverso si legge nel suo verso: sulla pagina dritta ogni carattere sta «piu' in alto» di quello prima, e un pedice sembra un apice
            if 2 * sum(not pg.dritto[n] for n in idx) > len(idx) and (verso := verso_lettura(pg, idx)):
                pg = VistaGirata(pg, verso)
            trovate = corse_alzate(pg, idx) + richiami_davanti(pg, idx)
            corse += [x[:3] for x in trovate]
            alti = {t for *_, verso, (da, a) in trovate if verso != "giu" for t in range(da, a)}
            # un segno alzato con una cifra in linea attaccata dopo e' un esponente che la pagina non lascia leggere intero, come in una tabella girata: il solo segno in
            # apice, «g⁻1», ne farebbe un altro. Lo ione, «Na⁺», dopo non ha niente
            a_meta = lambda scritta, fino: not any(c.isdigit() for c in scritta) and fino < len(idx) and pg.ch[idx[fino]].isdigit()  # noqa: E731
            da_rimettere += [(len(caratteri) + da, scritta) for prima, scritta, verso, (da, fino) in trovate
                             if verso == "su" and prima and scritta[0] not in LETTERE_SU and not a_meta(scritta, fino)]
            # una parola che va a capo e' una sola, senza il trattino di fine riga
            inizio, a_capo = len(caratteri), False
            for t, n in enumerate(idx):
                c = pg.ch[n][:1] or " "
                a_capo = t not in alti and (c in "\ufffe\xad\x02" or a_capo and c.isspace())
                caratteri.append(("" if a_capo else c, inizio + t, inizio + t + 1, "su" if t in alti else ""))
            caratteri.append((" ", len(caratteri), len(caratteri) + 1, ""))
            citate += citazioni_della_pagina(pg, idx)
            testo_a.append("".join(pg.ch[n] for n in idx))
        blocchi[k], quante = citazioni_in_apice(blocchi[k], citate)
        fatti += quante
        if not corse:
            continue
        a = SENZA_CODICE.sub("−", " ".join(testo_a))
        for q, (prima, cifre_, verso) in enumerate(corse):
            if verso == "su" and cifre_[1:] and cifre_[-1] in TRATTI:
                # un richiamo che la lettura ha gia' scritto in apice prende il suo trattino, «$^{*}$–co-first authors»; e se il trattino
                # l'ha perso, il richiamo sta in apice senza
                suo = "".join(RICHIAMI.get(c, "-" if c in TRATTI else c) for c in cifre_[:-1])
                blocchi[k] = re.sub(rf"\$\^\{{?{re.escape(suo)}\}}?\$\s?[{TRATTI}]", lambda _m, s=suo: f"$^{{{s}-}}$", blocchi[k], count=1)
                if not re.search(f"(?:{re.escape(cifre_[-2])}" + (f"|{IN_OGNI_FORMA(prima[-1])}" if prima and cifre_[0].isdigit() else "") + rf")\s?[{TRATTI}]", blocchi[k]):
                    corse[q] = (prima, cifre_[:-1], verso)
        formule_e_indirizzi = lambda t: [m.span() for m in re.finditer(r"(?<!\\)\$(?:[^$\\]|\\.)+?(?<!\\)\$|\]\([^)]*\)", t)]  # noqa: E731
        protetti = formule_e_indirizzi(blocchi[k])
        # il segno di un esponente puo' avere due codici nella stessa pagina, «kg−1» e «kg-1»
        contate = collections.Counter((prima, re.sub(f"^[{TRATTI}]", "−", cifre_), verso) for prima, cifre_, verso in corse)
        # dall'ultima alla prima: un indice alzato cambia le lettere che quello dopo cerca davanti a se', «S3L)-1/4»
        for (prima, cifre_, verso), quante in reversed(contate.items()):
            lettera, richiamo = cifre_[0] in LETTERE_SU, any(c in RICHIAMI for c in cifre_)
            # sopra un pedice puo' stare l'apice appena scritto, «p₁²»
            sopra = verso == "giu" and any(v == "su" and altra.endswith((prima + cifre_)[-3:]) for altra, _, v in contate)
            if lettera and not prima:
                # a inizio blocco: solo se il blocco comincia proprio con quella lettera, e non con una parola che ce l'ha
                schema = r"^" + re.escape(cifre_) + r"(?![a-z])"
            else:
                # (il .md puo' staccare il segno dalla cifra, «- 1»; dopo un segno solo, «COO- groups», lo spazio e' della frase)
                corpo = "".join((r"\s?" if q else "") + rf"[{TRATTI}]" + (r"\s?" if q + 1 < len(cifre_) else "") if c in TRATTI
                                else r"\\?" + re.escape(c) if c in RICHIAMI
                                else re.escape(c) + (r"\s?" if c in ",;." else "") for q, c in enumerate(cifre_))
                # la lettura, e lo strato di testo, possono staccare un apice dalla sua parola, «gel ®», «kg s −1»; uno spazio e un «*» possono aprire un corsivo. Le lettere davanti
                # possono portare un indice gia' scritto, «S$^{3}$L)-1/4», e il trattino di un intervallo, «10⁵–10⁶», un altro codice
                parola = "(?P<prima>" + r"(?:\}?\$|\$[\^_]\{?)?".join(rf"[{TRATTI}]" if c in TRATTI else IN_OGNI_FORMA(c) if c.isdigit() else re.escape(c) for c in prima) + ")" + CHIUDE_COLLEGAMENTO
                poi = r"(?![^\W_])" if lettera else r"(?![\d₀₁₂₃₄₅₆₇₈₉" + ("" if sopra else "⁰¹²³⁴⁵⁶⁷⁸⁹") + "])"
                schema = parola + (r"\s{0,2}" if verso == "su" and cifre_[0] != "*" and not lettera else "") + corpo + poi
                if verso == "davanti":
                    schema = r"(?<![^\s(\[>|])" + corpo + r"\s{0,2}(?=" + re.escape(prima) + ")"
                elif not prima:   # in testa al blocco, anche dopo il «>» di una nota o l'asterisco che apre il corsivo, e davanti alla sua parola
                    corsivo = r"\*" if re.fullmatch(r"\*[^*].*\*", blocchi[k], re.S) else ""
                    schema = r"^(?P<testa>(?:>\s*)?" + corsivo + ")" + corpo + r"(?=\s?[^\W\d]|\s?[–-])"
            # nel PDF c'e' anche scritto piatto: non si decide. Chi cerca «L−1» trova anche «mg·L−1», che la pagina alza anche lui
            if len(re.findall(schema, a)) > sum(q for (altra, c, v), q in contate.items() if (c, v) == (cifre_, verso) and (altra.endswith(prima) if verso != "davanti" else altra == prima)):
                lasciati += quante
                continue
            nuovo = in_apice(cifre_, verso)
            testo, fine, pezzi = blocchi[k], 0, []
            if verso == "su" and prima and not lettera and not richiamo and any(c.isdigit() for c in cifre_):
                blocchi[k], scritti = apici_attaccati(testo, parola, cifre_, nuovo, protetti)
                fatti, protetti = fatti + scritti, formule_e_indirizzi(blocchi[k])
                continue
            for m in re.finditer(schema, testo):
                davanti = 0 if verso == "davanti" else sum(len(m.groupdict().get(x) or "") for x in ("prima", "testa", "collegamento"))
                if any(s <= m.start() + davanti < e for s, e in protetti):
                    continue
                # due formule attaccate, un richiamo e la sua citazione, non devono sembrare «$$»
                pezzi.append(testo[fine:m.start() + davanti] + nuovo + " " * (nuovo.endswith("$") and testo[m.end():m.end() + 1] == "$"))
                fine = m.end()
                fatti += 1
            if pezzi:
                blocchi[k] = "".join(pezzi) + testo[fine:]
                if richiamo:
                    # lo spazio che la lettura mette dopo il segno, «gel® , then», davanti a una virgola o a un punto non e' della pagina;
                    # dopo una cifra lo toglie la verifica, con la sua regola
                    for _, s, z in reversed(spazi_prima_del_segno(blocchi[k])):
                        if blocchi[k].endswith(nuovo, 0, s):
                            blocchi[k] = blocchi[k][:s] + blocchi[k][z:]
                protetti = formule_e_indirizzi(blocchi[k])
        blocchi[k], persi = apici_persi(blocchi[k], caratteri, da_rimettere)
        inseriti += persi
    if fatti or lasciati or inseriti:
        avvisi.append(f"apici e pedici nel testo: {fatti} scritti come ² o ₂, {inseriti} apici persi rimessi, "
                      f"{lasciati} lasciati come nel .md (nello stesso blocco il PDF ha anche cifre piatte uguali)")


# ---------------------------------------------------------------- lo spazio prima di una virgola o di un punto

# La virgola e il punto si attaccano al carattere che li precede, anche dove il PDF porta lo spazio: e' una regola fissa,
# che la pagina non conferma, nei soli posti che spazi_prima_del_segno dice. La applica la verifica, che per ogni posto
# apre un punto con la correzione e lo chiude nel registro con il nome della regola (Verifica.spazi_prima_del_segno);
# qui sta il riconoscimento dei posti, che apici_pedici usa anche lui dopo un segno messo in apice. Le correzioni non lo
# usano: quella di una persona il cui prima, scritto quando il .md portava ancora lo spazio, non si trova piu' le torna come
# ogni altra, perche' il prima senza lo spazio puo' stare in un posto che la persona non ha approvato. Gli spazi che si
# tolgono sono quelli della riga, anche quelli che non si separano; l'a capo no
SPAZI_DI_RIGA = "[ \t\u00a0\u2000-\u200a\u202f\u205f\u3000]"
SPAZI_E_SEGNO = re.compile(SPAZI_DI_RIGA + r"+([,.])")
RECINTO_DI_CODICE = re.compile(r"[ ]{0,3}(`{3,}|~{3,})")
CODICE_IN_LINEA = re.compile(r"(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")
COMMENTO_MD = re.compile(r"<!--.*?-->", re.S)
FORMULA_A_PARTE = re.compile(r"(?<!\\)\$\$.+?(?<!\\)\$\$", re.S)
INDIRIZZO_DI_COLLEGAMENTO = re.compile(r"\]\((?:[^()\s]|\([^()\s]*\))*(?:\s+\"[^\"]*\")?\)")
INDIRIZZI = re.compile(r"<(?:[A-Za-z][A-Za-z0-9+.\-]*:[^\s<>]*|[^\s<>@]+@[^\s<>]+)>"
                       r"|(?:[A-Za-z][A-Za-z0-9+.\-]*://|www\.)\S+"
                       r"|(?:\b[Dd][Oo][Ii]:\s?)?\b10\.\d{4,9}/\S+"
                       r"|[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
# in testa alla riga, i segni del Markdown che non sono testo: la citazione, il titolo, il punto di un elenco
SEGNI_IN_TESTA = re.compile(r"[ \t]*(?:>[ \t]*)*(?:#{1,6}|[-+*]|\d{1,9}[.)])?")
# in testa a una riga, dopo i segni della citazione e degli elenchi, un numero di una a nove cifre: con il punto
# attaccato e uno spazio dopo diventa per il Markdown la voce di un elenco numerato («1. Introduction»), che il PDF non ha.
# La regola toglie solo spazi prima di una virgola o di un punto, e cosi' la «)» di «N)» non la tocca mai
NUMERO_IN_TESTA = re.compile(r"[ \t]*(?:>[ \t]*)*(?:(?:[-+*]|\d{1,9}[.)])[ \t]+)*\d{1,9}")
# un segno attaccato a cio' che lo segue - una lettera, una cifra, una barra, una formula, un codice - apre un numero
# («.5»), un nome o un'estensione («.NET», «.md»), un percorso: non e' la punteggiatura della parola prima
ATTACCATO_DOPO = re.compile(r"[\w/\\$`]")


def parti_protette(testo: str) -> list[tuple[int, int, str]]:
    """Le parti del testo dove la regola dello spazio prima di una virgola o di un punto non guarda, (inizio, fine,
    genere): i recinti e il codice in linea («codice»), i commenti, le formule a parte e in linea («formula»),
    l'indirizzo fra le tonde di un collegamento («collegamento») e gli indirizzi scritti nel testo, i collegamenti
    automatici, i DOI e la posta («indirizzo»). Il codice e i commenti si prendono per primi: un «$» che sta dentro
    di loro non apre una formula; e una parte che ne attraversa una gia' presa non si prende."""
    coperto = list(testo)
    out: list[tuple[int, int, str]] = []

    def prendi(a: int, b: int, genere: str):
        out.append((a, b, genere))
        coperto[a:b] = "\x00" * (b - a)

    aperto, inizio, pos = None, 0, 0
    for riga in testo.split("\n"):
        m = RECINTO_DI_CODICE.match(riga)
        if aperto is None and m:
            aperto, inizio = m.group(1), pos
        elif aperto is not None and m and m.group(1)[0] == aperto[0] and len(m.group(1)) >= len(aperto) \
                and riga.strip() == m.group(1):
            prendi(inizio, pos + len(riga), "codice")
            aperto = None
        pos += len(riga) + 1
    if aperto is not None:
        prendi(inizio, len(testo), "codice")
    for espressione, genere, da in ((CODICE_IN_LINEA, "codice", 0), (COMMENTO_MD, "commento", 0),
                                    (FORMULA_A_PARTE, "formula", 0), (FORMULA_IN_LINEA, "formula", 0),
                                    (INDIRIZZO_DI_COLLEGAMENTO, "collegamento", 1), (INDIRIZZI, "indirizzo", 0)):
        for m in list(espressione.finditer("".join(coperto))):
            if "\x00" not in m.group():
                prendi(m.start() + da, m.end(), genere)
    return sorted(out)


def spazi_prima_del_segno(testo: str) -> list[tuple[int, int, int]]:
    """I posti dove la regola fissa toglie gli spazi prima di una virgola o di un punto: (inizio del tratto che
    precede, inizio degli spazi, il segno). Il tratto che precede e' la formula, il codice o il collegamento che finisce
    subito prima degli spazi, oppure la parola. Restano come sono: cio' che sta dentro una parte protetta
    (parti_protette); il segno dopo un commento o dopo un indirizzo scritto nel testo, dove lo spazio lo separa da cio'
    che un lettore copierebbe con lui; il segno in testa a una riga, a una cella di tabella o dopo i segni del Markdown
    in testa alla riga, che non si attacca alla riga prima, alla barra della cella o al segno della citazione; il punto
    dopo un numero in testa alla riga, anche dopo i segni della citazione o di un elenco (NUMERO_IN_TESTA), che
    attaccato farebbe del testo una voce di un elenco numerato e cambierebbe la struttura del .md; il segno attaccato a
    cio' che lo segue (ATTACCATO_DOPO); i puntini di sospensione, anche spaziati («...», «. . .»)."""
    parti = parti_protette(testo)
    coperto = [False] * len(testo)
    fine_di = {}
    for a, b, genere in parti:
        coperto[a:b] = [True] * (b - a)
        fine_di[b] = (a, genere)
    out = []
    for m in SPAZI_E_SEGNO.finditer(testo):
        a, z = m.start(), m.start(1)
        if a == 0 or testo[a - 1] == "\n" or any(coperto[a:z + 1]):
            continue
        testa = testo.rfind("\n", 0, a) + 1
        if testo[a - 1] == "|" or SEGNI_IN_TESTA.fullmatch(testo, testa, a):
            continue
        if ATTACCATO_DOPO.match(testo, z + 1):
            continue
        if testo[z] == "." and NUMERO_IN_TESTA.fullmatch(testo, testa, a):
            continue
        if testo[z] == "." and (testo[a - 1] == "." or re.match(SPAZI_DI_RIGA + r"*\.", testo[z + 1:])):
            continue
        if coperto[a - 1]:
            u, genere = fine_di.get(a, (None, None))
            if u is None or genere in ("commento", "indirizzo"):
                continue
            u = max(u, testa)
        else:
            u = a
            while u > testa and not testo[u - 1].isspace() and not coperto[u - 1] and testo[u - 1] != "|":
                u -= 1
        out.append((u, a, z))
    return out


def senza_spazi_prima_del_segno(testo: str) -> str:
    """Il testo con gli spazi tolti in ogni posto di spazi_prima_del_segno."""
    for _, a, z in reversed(spazi_prima_del_segno(testo)):
        testo = testo[:a] + testo[z:]
    return testo


# ---------------------------------------------------------------- la f con l'uncino

# Nel .md la «ƒ» (U+0192, la f con l'uncino del fiorino) si scrive con la lettera «f»: in un testo scientifico e' la
# lettura di una f corsiva, che il PDF disegna e che il suo strato di testo porta come «f». E' una regola fissa, che la
# pagina non conferma, nei soli posti che posti_della_f_con_uncino dice. La applica la verifica, che per ogni posto apre
# un punto con la correzione e lo chiude nel registro con il nome della regola (Verifica.f_con_uncino); qui sta il
# riconoscimento dei posti. Vale nel testo, nelle tabelle e nelle formule; non nel codice, nei commenti e negli indirizzi,
# che un lettore copia come sono e dove la «ƒ» puo' essere il carattere giusto
F_CON_UNCINO = "ƒ"
F_DIRITTA = "f"
PARTI_SENZA_LA_F = ("codice", "commento", "collegamento", "indirizzo")


def posti_della_f_con_uncino(testo: str) -> list[tuple[int, int, list[int]]]:
    """I posti dove la regola fissa scrive «f» al posto di «ƒ»: (inizio del tratto, fine del tratto, le posizioni delle
    «ƒ» che cambiano). Il tratto va dalla parola che precede la «ƒ» alla parola che segue, sulla stessa riga; due tratti
    che si toccano diventano uno, perche' due correzioni sugli stessi caratteri si toglierebbero il prima l'una con
    l'altra. Una «ƒ» dentro il codice, un commento o un indirizzo (parti_protette) resta com'e', e non apre un posto."""
    if F_CON_UNCINO not in testo:
        return []
    coperto = [False] * len(testo)
    for a, b, genere in parti_protette(testo):
        if genere in PARTI_SENZA_LA_F:
            coperto[a:b] = [True] * (b - a)

    def a_sinistra(i: int) -> int:
        # l'inizio della parola che contiene i, poi della parola prima, senza passare l'a capo
        while i > 0 and not testo[i - 1].isspace():
            i -= 1
        j = i
        while j > 0 and testo[j - 1] in " \t":
            j -= 1
        if j == i or j == 0 or testo[j - 1] == "\n":
            return i
        while j > 0 and not testo[j - 1].isspace():
            j -= 1
        return j

    def a_destra(i: int) -> int:
        n = len(testo)
        while i < n and not testo[i].isspace():
            i += 1
        j = i
        while j < n and testo[j] in " \t":
            j += 1
        if j == i or j == n or testo[j] == "\n":
            return i
        while j < n and not testo[j].isspace():
            j += 1
        return j

    out: list[tuple[int, int, list[int]]] = []
    for i, ch in enumerate(testo):
        if ch != F_CON_UNCINO or coperto[i]:
            continue
        u, v = a_sinistra(i), a_destra(i + 1)
        if out and u <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], v), out[-1][2] + [i])
        else:
            out.append((u, v, [i]))
    return out


def con_la_f_diritta(testo: str) -> str:
    """Il testo con la «f» al posto della «ƒ» in ogni posto di posti_della_f_con_uncino."""
    lettere = list(testo)
    for _, _, dove in posti_della_f_con_uncino(testo):
        for i in dove:
            lettere[i] = F_DIRITTA
    return "".join(lettere)


def leggi_correzioni(f: Path):
    """Un file delle correzioni, correzioni[-nome].json o correzioni-esito[-nome].json, letto come JSON. Tutti i
    programmi li leggono da qui, con utf-8-sig: un file risalvato da un editor che mette il segno iniziale si legge
    uguale, come lo legge il controllo dei conflitti della verifica, che lo lascia passare."""
    return leggi_json(f)


# le lettere e i segni in apice o in pedice, in linea; i comandi del LaTeX che stanno per un segno; e quelli che non si vedono
IN_LINEA = {v: k for d in (APICI, PEDICI) for k, v in d.items()} | {ord(v): ord(k) for k, v in LETTERE_SU.items()}
SEGNI_DEL_LATEX = {v: k for k, v in RICHIAMI.items() if v.startswith("\\")} | {r"\lbrack": "[", r"\rbrack": "]", r"\cdot": "·", r"\times": "×"}
NON_SI_VEDONO = {r"\left", r"\right", r"\mathrm", r"\mathbf", r"\mathit", r"\text", r"\rm", r"\,", r"\;", r"\:", r"\!", "\\ "}


def ridotto(testo: str, segni_uniti: bool = True) -> list[tuple[str, int, int, str]]:
    """Un testo a caratteri semplici, ognuno con il suo posto e se sta in apice o in pedice: senza i segni di formula, con uno spazio solo dove ne ha, e con un trattino solo per
    tutti, anche per due di fila e per il segno che non si legge. Due testi che ridotti sono uguali dicono la stessa cosa, scritta in due modi."""
    formule, alzati, out = [m.span() for m in FORMULA_IN_LINEA.finditer(testo)], {}, []
    dentro = {n for s, e in formule for n in range(s, e)}
    for s, e in formule:
        # anche con un comando dentro le graffe, «^{\mathrm{2}}»; non con un altro indice, «e^{-E_{a}/RT}», che la pagina stampa a un'altra altezza
        for m in re.finditer(r"[\^_]\s*(?:\{[^{}]*\}|\{(?:[^{}^_]|\{(?:[^{}^_]|\{[^{}^_]*\})*\})*\}|\\[A-Za-z]+|[^\s{}])", testo[s:e]):
            alzati.update(dict.fromkeys(range(s + m.start(), s + m.end()), "su" if m[0][0] == "^" else "giu"))
    for m in re.finditer(r"\\[A-Za-z]+|\\.|\s+|.", testo, re.S):
        c, su = m[0], alzati.get(m.start(), "")
        if m.start() in dentro and (c in "${}^_" or c.isspace()):
            continue
        if c.isspace():
            c = " "
        elif len(c) > 1:
            c = SEGNI_DEL_LATEX.get(c, "" if c in NON_SI_VEDONO else c if c[1].isalpha() else c[1])
        elif ord(c) in IN_LINEA:
            c, su = chr(IN_LINEA[ord(c)]), "giu" if ord(c) in PEDICI.values() else "su"
        if c and c in TRATTI + "\ufffd":
            # il segno di un esponente scritto due volte, «m- ⁻¹», e' uno
            primo = len(out) - 1 - bool(out and out[-1][0] == " " and su)
            if segni_uniti and primo >= 0 and out[primo][0] == "-":
                out[primo:] = [("-", out[primo][1], m.end(), su)]
                continue
            c = "-"
        out += [(x, m.start(), m.end(), su) for x in c]
    return out


def dove_si_legge(blocco: str, cosa: str, senza_alzati: bool = False) -> list[tuple[int, int]]:
    """I posti del blocco dove si legge quella cosa, tutti e due ridotti: dall'inizio alla fine, con le formule intere. Uno spazio conta, salvo accanto a un apice, che la regola
    attacca alla sua parola. Un pezzo di un numero o di una formula non e' un posto."""
    pezzi, cerca = [x for x in ridotto(blocco) if not (senza_alzati and x[3])], ridotto(cosa.strip())
    formule, out = [m.span() for m in FORMULA_IN_LINEA.finditer(blocco)], []
    for i in range(len(pezzi) if cerca else 0):
        j = i
        for q, (c, *_) in enumerate(cerca):
            accanto = lambda n: n < len(pezzi) and (pezzi[n][3] or n and pezzi[n - 1][3])  # noqa: E731
            if c == " " and j < len(pezzi) and pezzi[j][0] != " " and accanto(j):
                continue
            if q and c != " " and j < len(pezzi) and pezzi[j][0] == " " and (accanto(j) or accanto(j + 1)):
                j += 1
            if j == len(pezzi) or pezzi[j][0] != c:
                break
            j += 1
        else:
            if i and pezzi[i - 1][0].isdigit() and cerca[0][0].isdigit() or j < len(pezzi) and pezzi[j][0].isdigit() and cerca[-1][0].isdigit():
                continue
            da, a = pezzi[i][1], pezzi[j - 1][2]
            for s, e in formule:
                if s < da < e:
                    da = s if not i or pezzi[i - 1][2] <= s else -1
                if s < a < e:
                    a = e if j == len(pezzi) or pezzi[j][1] >= e else -1
            if da >= 0 and a >= 0:
                out.append((da, a))
    return out


def con_il_dopo(blocco: str, pos: int, prima: str, dopo: str) -> str:
    """Il blocco con il dopo al posto del prima che sta li'. Se quel posto legge gia' il dopo, anche scritto in un altro modo, e' tutto il suo posto: un'altra correzione, o una
    regola, ha gia' scritto cio' che il dopo aggiunge, e aggiungerlo ancora lo scriverebbe due volte."""
    if gia_nel_posto(blocco, pos, prima, dopo):
        return blocco
    for da, a in dove_si_legge(blocco, dopo):
        if da <= pos and pos + len(prima) <= a:
            return blocco[:da] + dopo.strip() + blocco[a:]
    return blocco[:pos] + dopo + blocco[pos + len(prima):]


def dopo_al_posto_ridotto(blocchi: list[str], quali: list[int], prima: str, dopo: str, tratto: str = "") -> bool:
    """Una correzione approvata il cui prima una regola ha scritto in un altro modo, «10-1$^{0}$» e «10⁻¹⁰»: si cerca il prima ridotto a caratteri semplici, o, se il testo legge gia' cosi',
    il dopo; in quei blocchi, e in un posto solo, o nel solo che sta dentro il tratto. Al suo posto va il dopo, com'e' stato approvato. Un apice che la regola ha rimesso nel
    mezzo non la ferma, se il dopo ha lo stesso."""
    alzati = lambda t: "".join(x[0] for x in ridotto(t) if x[3])  # noqa: E731
    if "\n\n" in dopo:
        return False
    for senza in (False, True) if not alzati(prima) else (False,):
        posti = {t: [(k, *q) for k in quali for q in dove_si_legge(blocchi[k], t, senza)] for t in (prima, dopo)}
        # il posto che legge gia' il dopo e' il suo, anche se il prima ne e' un pezzo
        suoi = {next((d for d in posti[dopo] if d[0] == p[0] and d[1] <= p[1] and p[2] <= d[2]), p) for p in posti[prima]} or set(posti[dopo])
        if len(suoi) > 1 and tratto.count(prima) == 1:
            intorno = {(k, *q) for t in (tratto, tratto.replace(prima, dopo)) for k in quali for q in dove_si_legge(blocchi[k], t, senza)}
            suoi = {p for p in suoi if len(intorno) == 1 and any(t[0] == p[0] and t[1] <= p[1] and p[2] <= t[2] for t in intorno)}
        if len(suoi) == 1:
            k, da, a = suoi.pop()
            if senza and alzati(blocchi[k][da:a]) != alzati(dopo):
                return False
            blocchi[k] = blocchi[k][:da] + (dopo.strip() if prima != prima.strip() else dopo) + blocchi[k][a:]
            return True
        if suoi:
            return False
    return False


def applica_correzioni(blocchi: list[str], origini: list[dict], raw: Path, suffisso: str, libere=None,
                       gia: frozenset = frozenset()):
    """Applica le correzioni confermate da una persona (_raw/correzioni[-nome].json, scritto da verifica.py).
    libere, se c'e', e' il giro delle correzioni libere ancora in attesa (CorrezioniLibere.giro): si fa dopo il primo
    giro del registro, e di nuovo quando un giro del registro non ne applica nessuna, perche' una correzione del
    registro confermata dopo una libera ha il prima copiato dal .md che porta gia' la libera.
    gia sono gli identificativi delle correzioni che il .md porta gia', quando il .md e' la fonte: contano fra le
    applicate e non si riprovano, perche' la persona puo' aver riscritto il loro posto.
    Ogni correzione sostituisce il testo "prima" con "dopo" nel blocco che viene da quella pagina.
    Un "prima" che compare piu' volte nei blocchi della pagina si sostituisce solo dentro il tratto "intorno", se la
    correzione lo porta: il tratto del .md che contiene il prima una volta sola e che sta una volta sola nei blocchi
    della pagina, scritto dalla verifica dal punto da cui la correzione nasce. Se il .md porta gia' quel tratto con il
    dopo, la correzione e' gia' fatta, e il prima che resta altrove, che e' di un altro posto, non si tocca.
    Un "prima" che non si trova si cerca ridotto a caratteri semplici (dopo_al_posto_ridotto): una regola puo' averlo scritto in un altro modo, e cio' che
    la persona ha approvato non le si chiede di nuovo. Se nemmeno cosi' si trova, o si trova piu' volte e il tratto intorno manca o non lo rende unico, la correzione
    non si applica e finisce in
    _raw/correzioni-esito[-nome].json: la verifica la rimette tra i punti da guardare. Il .md si rigenera dalla
    lettura, senza le correzioni che la verifica ha tolto perche' annullate nel registro: dopo, l'elenco "tolte"
    del file si svuota, perche' il .md non le porta piu'."""
    f = raw / f"correzioni{suffisso}.json"
    giro_libere = libere or (lambda ridotte=False: False)
    if not f.exists():
        giro_libere()
        return
    applicate, non_applicate = [], []
    dati = leggi_correzioni(f)

    def prova(c: dict, ridotte: bool = False) -> tuple[bool, dict]:
        """Applica la correzione se si puo', o anche solo nel testo ridotto: (fatta, la correzione com'e' stata letta)."""
        pg = int(c["pagina"]) - 1
        # correzioni scritte quando il .md aveva ancora le barre che barre_spurie ora toglie, o il «\left|» che
        # barre_di_valutazione scrive «\left.»: se il "prima" non si trova piu', si prova con le barre trattate allo
        # stesso modo
        # ogni pulizia parte dal testo della persona, e vale solo se ne cambia il prima: un prima che resta uguale non si
        # trova lo stesso, e la correzione torna alla persona
        scritta = c
        for pulizia in (senza_barre, lambda t: barre_di_valutazione(t)[0]):
            if any(any(x["p"] == pg for x in o["fonti"]) and c["prima"] in blocchi[k] for k, o in enumerate(origini)):
                break
            p2 = pulizia(scritta["prima"])
            if p2 != scritta["prima"]:
                c = {**scritta, "prima": p2, "dopo": pulizia(scritta["dopo"]),
                     **({"intorno": pulizia(scritta["intorno"])} if scritta.get("intorno") else {})}
        # un prima che si ritrova, con il tratto intorno scritto quando il .md portava ancora il «\left|»: si tratta il
        # solo tratto intorno, e il prima e il dopo, che si ritrovano, restano come la persona li ha confermati
        if c.get("intorno") and not any(c["intorno"] in b for b in blocchi):
            t2 = barre_di_valutazione(c["intorno"])[0]
            if t2 != c["intorno"] and any(t2 in b for b in blocchi):
                c = {**c, "intorno": t2}
        # quella che ha scritto una regola, e che un'altra ha superato, non si rimette: dove serve ancora la regola la riscrive da se'
        approvata = not scritta_da_una_regola(c.get("chi"))
        della_pagina = [k for k, o in enumerate(origini) if any(x["p"] == pg for x in o["fonti"])]
        cand = [k for k in della_pagina if c["prima"] in blocchi[k]]
        gia = [k for k in della_pagina if c["dopo"] in blocchi[k]]
        # il tratto intorno vale solo se porta il prima una volta sola e sta una volta sola in un solo blocco
        tratto = c.get("intorno") or ""
        dove = [k for k in cand if tratto in blocchi[k]] if tratto and tratto.count(c["prima"]) == 1 else []
        fatta = tratto and not dove and tratto.count(c["prima"]) == 1 and any(
            any(x["p"] == pg for x in o["fonti"]) and tratto.replace(c["prima"], c["dopo"]) in blocchi[k]
            for k, o in enumerate(origini))
        if fatta:
            # il suo posto porta gia' il dopo: un'altra correzione nello stesso posto ha fatto lo stesso. Il prima che
            # resta altrove e' di un altro posto, e non si tocca
            return True, c
        elif len(cand) == 1 and blocchi[cand[0]].count(c["prima"]) == 1 and "\n\n" not in c["dopo"]:
            blocchi[cand[0]] = con_il_dopo(blocchi[cand[0]], blocchi[cand[0]].find(c["prima"]), c["prima"], c["dopo"])
            return True, c
        elif len(dove) == 1 and blocchi[dove[0]].count(tratto) == 1 and "\n\n" not in c["dopo"]:
            blocchi[dove[0]] = con_il_dopo(blocchi[dove[0]], blocchi[dove[0]].find(tratto) + tratto.find(c["prima"]), c["prima"], c["dopo"])
            return True, c
        elif not cand and gia:
            # il testo sbagliato in quella pagina non c'e' piu' e quello giusto c'e': un'altra correzione, o una
            # regola generale arrivata dopo (per esempio i trattini delle parole composte), ha gia' fatto lo stesso. Se il
            # testo sbagliato c'e' ancora, scritto in un altro modo, quello giusto e' di un altro posto
            if approvata:
                dopo_al_posto_ridotto(blocchi, della_pagina, c["prima"], c["dopo"], tratto)
            return True, c
        return ridotte and approvata and dopo_al_posto_ridotto(blocchi, della_pagina, c["prima"], c["dopo"], tratto), c

    attese = []
    for c in dati.get("correzioni", []):
        if c["id"] in gia:
            applicate.append(c["id"])
            continue
        fatta, c = prova(c)
        if fatta:
            applicate.append(c["id"])
        else:
            attese.append(c)
    # le correzioni si applicano una dopo l'altra: una che non trova il suo testo perche' un'altra, piu' avanti
    # nell'elenco, non l'ha ancora scritto, o ha gia' scritto cio' che lei vuole, si riprova a giro finito, finche'
    # un giro ne applica qualcuna. Senza, diventerebbe una voce che chiede di correggere un testo che il .md non ha, e
    # la risposta della persona, che cerca lo stesso testo, un'altra voce uguale. Lo stesso vale fra il registro e
    # le correzioni libere: una del registro che non trova il suo testo si riprova dopo un giro delle libere che ne
    # applica qualcuna
    giro_libere()
    ridotte = False
    while attese:
        ancora = []
        for c in attese:
            fatta, c = prova(c, ridotte)
            if fatta:
                applicate.append(c["id"])
            else:
                ancora.append(c)
        una = len(ancora) < len(attese) or giro_libere(ridotte)
        if not una and ridotte:
            break
        # il testo ridotto si guarda solo quando nessuna trova piu' il suo com'e'; dopo una che entra cosi' si ricomincia
        attese, ridotte = ancora, not una
    for c in attese:
        pg = int(c["pagina"]) - 1
        cand = [k for k, o in enumerate(origini)
                if any(x["p"] == pg for x in o["fonti"]) and c["prima"] in blocchi[k]]
        non_applicate.append({**c, "motivo": "testo non trovato" if not cand else "testo trovato piu' volte"})
        avvisi.append(f"correzione {c['id']} non applicata: {non_applicate[-1]['motivo']}")
    (raw / f"correzioni-esito{suffisso}.json").write_text(json.dumps(
        {"applicate": applicate, "non_applicate": non_applicate}, ensure_ascii=False, indent=1), encoding="utf-8")
    if dati.get("tolte") or dati.get("da_togliere"):
        f.write_text(json.dumps({k: v for k, v in dati.items() if k not in ("tolte", "da_togliere")},
                                ensure_ascii=False, indent=1), encoding="utf-8")


def libere_ritirate(dati: dict) -> set:
    """Gli id delle correzioni libere che la persona ha ritirato: le righe di «ritirate» del registro delle libere, che
    controllo.py correggi aggiunge senza togliere la correzione, perche' il registro si scrive solo in aggiunta."""
    righe = dati.get("ritirate") or []
    return {r.get("id") for r in righe if isinstance(r, dict)} if isinstance(righe, list) else set()


class CorrezioniLibere:
    """Le correzioni libere che una persona ha approvato vedendo il prima, il dopo e la pagina del PDF
    (_raw/correzioni-libere[-nome].json): il residuo fuori dal tratto di ogni punto.
    Una correzione libera non ha un punto che dica il posto: il prima deve stare una volta sola in tutti i blocchi del
    testo, e nella pagina che la correzione dice, se la dice. Si provano a giri, insieme a quelle del registro: il
    prima di ognuna e' stato copiato dal .md che portava le correzioni registrate prima di lei, del registro e libere,
    e il registro e le libere non portano un ordine comune piu' fine del giorno; una correzione che non si applica
    oggi si riprova dopo un giro che ne ha applicata un'altra. Una il cui prima si e' trovato piu' volte non si
    riprova: se un'altra le togliesse l'ambiguita', entrerebbe nell'occorrenza che resta, che la persona non ha
    approvato. Alla fine, una che non c'e', o c'e' piu' volte, o sta in un'altra pagina, o porta nel dopo una riga
    vuota, finisce fra le non applicate di _raw/correzioni-libere-esito[-nome].json e negli avvisi. Una correzione
    ritirata (controllo.py correggi --codice <id> --esito ritira, una riga di «ritirate» nel registro) non si prova
    e non conta. Una non applicata la persona la ritira, e il testo si corregge con riscrivi.py."""

    def __init__(self, blocchi: list[str], origini: list[dict], raw: Path, suffisso: str, gia: frozenset = frozenset()):
        # gia: quelle che il .md porta gia', quando il .md e' la fonte (applica_correzioni)
        self.blocchi, self.origini, self.raw, self.suffisso = blocchi, origini, raw, suffisso
        f = raw / f"correzioni-libere{suffisso}.json"
        dati = leggi_correzioni(f) if f.exists() else None
        ritirate = libere_ritirate(dati or {})
        self.attese = ([c for c in dati.get("correzioni", []) if c.get("id") not in ritirate and c.get("id") not in gia]
                       if dati is not None else None)
        self.applicate = [c["id"] for c in (dati or {}).get("correzioni", []) if c.get("id") in gia - ritirate]
        # le correzioni il cui prima si e' trovato piu' volte in un giro: restano non applicate
        self.ambigue = set()

    def motivo(self, c: dict, ridotte: bool = False) -> str | None:
        """Applica la correzione se si puo', o anche solo nel testo ridotto: None se e' entrata, altrimenti perche' no."""
        blocchi = self.blocchi
        prima, dopo = c.get("prima") or "", c.get("dopo") or ""
        dove = [(k, b.count(prima)) for k, b in enumerate(blocchi) if prima and prima in b]
        n = sum(x for _, x in dove)
        pagine = {int(p) - 1 for p in c.get("pagine") or []}
        if n > 1 or c.get("id") in self.ambigue:
            self.ambigue.add(c.get("id"))
            return "testo trovato piu' volte"
        if n == 0:
            # un prima che non c'e' non dice che la correzione e' gia' fatta: il dopo, corto o dentro il prima, si
            # trova anche dove la persona non l'ha messo
            quali = [k for k, o in enumerate(self.origini) if not pagine or any(x["p"] in pagine for x in o["fonti"])]
            return None if ridotte and dopo_al_posto_ridotto(blocchi, quali, prima, dopo) else "testo non trovato"
        k = dove[0][0]
        if pagine and not any(x["p"] in pagine for x in self.origini[k]["fonti"]):
            return "testo trovato in un'altra pagina"
        if "\n\n" in dopo:
            return "il dopo porta una riga vuota"
        blocchi[k] = con_il_dopo(blocchi[k], blocchi[k].find(prima), prima, dopo)
        return None

    def giro(self, ridotte: bool = False) -> bool:
        """Prova, nell'ordine in cui sono state scritte, le correzioni ancora in attesa; dice se ne e' entrata una."""
        if not self.attese:
            return False
        ancora = []
        for c in self.attese:
            if self.motivo(c, ridotte) is None:
                self.applicate.append(c["id"])
            else:
                ancora.append(c)
        fatte = len(ancora) < len(self.attese)
        self.attese = ancora
        return fatte

    def chiudi(self):
        """I giri finche' ne entra qualcuna, poi l'esito: le applicate e le non applicate con il loro perche'."""
        if self.attese is None:
            return
        while self.giro() or self.giro(ridotte=True):
            pass
        non_applicate = []
        for c in self.attese:
            motivo = self.motivo(c)
            non_applicate.append({**c, "motivo": motivo})
            avvisi.append(f"correzione libera {c.get('id')} non applicata: {motivo}")
        (self.raw / f"correzioni-libere-esito{self.suffisso}.json").write_text(json.dumps(
            {"applicate": self.applicate, "non_applicate": non_applicate}, ensure_ascii=False, indent=1),
            encoding="utf-8")


def applica_correzioni_libere(blocchi: list[str], origini: list[dict], raw: Path, suffisso: str):
    """Applica le sole correzioni libere (CorrezioniLibere), senza il registro."""
    CorrezioniLibere(blocchi, origini, raw, suffisso).chiudi()


def applica_le_correzioni(blocchi: list[str], origini: list[dict], raw: Path, suffisso: str):
    """Applica le correzioni del registro e le libere insieme, a giri, finche' un giro non ne applica nessuna: cosi'
    ognuna trova il suo prima qualunque sia l'ordine in cui la persona le ha confermate."""
    libere = CorrezioniLibere(blocchi, origini, raw, suffisso)
    applica_correzioni(blocchi, origini, raw, suffisso, libere=libere.giro)
    libere.chiudi()


def togli_dal_testo(blocchi: list[str], origini: list[dict], c: dict) -> bool:
    """Una correzione annullata esce dal .md che non si rigenera: il prima torna al posto del dopo, dentro il tratto
    intorno; una correzione che non lo porta, dove il dopo sta una volta sola nei paragrafi della sua pagina. Con il tratto
    il solo dopo non si cerca: un simbolo corto si troverebbe in un altro posto. Se il posto non si ritrova la persona l'ha
    riscritto, e il testo resta il suo."""
    prima, dopo, tratto = c.get("prima") or "", c.get("dopo") or "", c.get("intorno") or ""
    pagine = {int(p) - 1 for p in ([c["pagina"]] if c.get("pagina") else c.get("pagine") or [])}
    cerca, metti = (tratto.replace(prima, dopo), tratto) if prima and tratto.count(prima) == 1 else (dopo, prima)
    dove = [k for k, o in enumerate(origini) if cerca and cerca in blocchi[k]
            and (not pagine or any(x["p"] in pagine for x in o["fonti"]))]
    if len(dove) != 1 or blocchi[dove[0]].count(cerca) != 1:
        return False
    blocchi[dove[0]] = blocchi[dove[0]].replace(cerca, metti)
    return True


def aggiorna_sul_posto(cartella: Path, raw: Path, suffisso: str, file_testo: str) -> None:
    """Il .md e' la fonte (riscrivi.py), e non si rigenera dalla lettura: le correzioni confermate dopo l'ultimo giro
    entrano nei suoi paragrafi come sono adesso, quelle annullate ne escono, e ogni altra riga resta com'e'."""
    f_md = cartella / file_testo
    riscrivi.riallinea(cartella, raw, suffisso, file_testo)
    com_era = f_md.read_text(encoding="utf-8")
    blocchi = com_era.rstrip("\n").split("\n\n")
    origini = json.loads((raw / f"mappa{suffisso}.json").read_text(encoding="utf-8"))["elementi"]
    if len(blocchi) != len(origini):
        sys.exit(f"PDF2MD - {file_testo} ha {len(blocchi)} paragrafi e la sua mappa {len(origini)}, e manca la copia del testo "
                 f"che direbbe quali sono cambiati (_raw/{riscrivi.testo_noto(raw, suffisso).name}). Il .md e' la fonte e non si "
                 f"rigenera: si rimette da una copia, o si riparte dalla lettura con --da-capo, che tiene questo da parte")
    gia, annullate = {}, []
    for base in ("correzioni", "correzioni-libere"):
        f, f_esito = raw / f"{base}{suffisso}.json", raw / f"{base}-esito{suffisso}.json"
        gia[base] = frozenset(leggi_correzioni(f_esito).get("applicate", [])) if f_esito.exists() else frozenset()
        dati = leggi_correzioni(f) if f.exists() else {}
        annullate += dati.get("da_togliere", [])
        annullate += [c for c in dati.get("correzioni", []) if c.get("id") in libere_ritirate(dati) & gia[base]]
    for c in annullate:
        if not togli_dal_testo(blocchi, origini, c):
            avvisi.append(f"correzione {c.get('id')} annullata: il suo posto e' cambiato dopo, e il testo resta com'e'")
    libere = CorrezioniLibere(blocchi, origini, raw, suffisso, gia["correzioni-libere"])
    applica_correzioni(blocchi, origini, raw, suffisso, libere=libere.giro, gia=gia["correzioni"])
    libere.chiudi()
    testo = "\n\n".join(blocchi) + "\n"
    if testo != com_era:
        f_md.write_text(testo, encoding="utf-8", newline="\r\n" if b"\r\n" in f_md.read_bytes() else "\n")
        riscrivi.ricorda_il_testo(raw, suffisso, f_md)
    for a in avvisi:
        print("avviso:", a)
    print("Fatto: il .md e' la fonte e non si rigenera; " + ("correzioni portate nel testo" if testo != com_era else
                                                             "nessuna correzione nuova da portare nel testo"))


def impronta_md(md: Path) -> str:
    """L'impronta del testo di un .md, uguale su ogni macchina: si calcola sul testo letto, con le fini riga
    tradotte, e non sui byte del file."""
    return hashlib.sha256(md.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def da_rifare(s: dict) -> tuple[str, str]:
    """Le due righe con cui pdf2md dice che lo stato s non vale per il .md di adesso: lo stato non dice su quale .md
    si basa, o il .md e' cambiato."""
    return (f"da rifare: lo stato dell'ultima verifica ({s.get('data', '?')}) non dice su quale .md si basa",
            f"da rifare: dopo l'ultima verifica ({s.get('data', '?')}) il .md risulta cambiato")


def righe_di_stato(raw: Path, suffisso: str) -> list[str]:
    """Ogni riga di stato che l'ultimo stato della verifica puo' aver messo in index.md: la sua, scritta dalla
    verifica, e le due che pdf2md scrive al suo posto. Vuota se lo stato non c'e' o non si legge."""
    try:
        s = json.loads((raw / f"stato-verifica{suffisso}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(s, dict) or not isinstance(s.get("riga"), str) or not s["riga"]:
        return []
    return [" ".join(s["riga"].splitlines()), *da_rifare(s)]


def riga_verifica(raw: Path, suffisso: str, md: Path) -> str | None:
    """La riga di stato scritta da verifica.py, se c'e', quando vale per questo .md: lo stato porta l'impronta
    del .md su cui la verifica l'ha calcolato. Se il .md non e' piu' quello, o lo stato non dice quale fosse, la
    riga non ripete uno stato calcolato su un altro testo: dice che la verifica e' da rifare."""
    f = raw / f"stato-verifica{suffisso}.json"
    if not f.exists():
        return None
    s = json.loads(f.read_text(encoding="utf-8"))
    if not s.get("riga"):
        return None
    if not s.get("md_sha256"):
        return da_rifare(s)[0]
    if not md.exists() or impronta_md(md) != s["md_sha256"]:
        return da_rifare(s)[1]
    return s["riga"]


MARCATORE_CONFLITTO = r"^(?:<{7}|>{7})(?: .*)?$"
# le etichette delle righe che il programma scrive nella testata di index.md, in ogni lingua
ETICHETTE_INDICE = {"Authors", "Source", "DOI", "Bibliographic data", "Original file name", "SHA-256"} | {
    x[k] for x in LABELS.values() for k in ("pdf", "pages", "text", "figures", "converted", "verification")}


def righe_fuori_dai_recinti(righe: list[str]) -> list[bool]:
    """Per ogni riga, vero se sta fuori da un recinto di codice («```» o «~~~»): dentro un recinto il testo e'
    citato, e una sua riga non e' un titolo, un'etichetta o il marcatore di un conflitto. Il recinto si chiude
    con una riga degli stessi segni, almeno tanti quanti, e nient'altro; mai chiuso, vale fino in fondo."""
    fuori, aperto = [], None
    for r in righe:
        if aperto:
            fuori.append(False)
            if re.fullmatch(rf" {{0,3}}{re.escape(aperto[0])}{{{len(aperto)},}}[ \t]*", r):
                aperto = None
            continue
        m = re.match(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})", r)
        aperto = m.group(1) if m else None
        fuori.append(not m)
    return fuori


def testata_con_le_righe_della_persona(vecchio: str, nuovo: str, di_prima: list[str] | None = None,
                                      scritto: str | None = None) -> tuple[str, list[str]]:
    """index.md rigenerato, con le righe che una persona ha scritto nella testata di quello di prima, e le righe
    della testata di prima che la riscrittura toglie e che vanno salvate. La testata va dal titolo al primo titolo
    di sezione; sono del programma il titolo e le righe «- Etichetta: ...» con una delle sue etichette, e ogni altra
    riga e' della persona: torna sotto la riga del programma sotto cui stava - sotto quella della verifica, per
    esempio - o in fondo alla testata se quella riga non c'e' piu'. Il sommario, dal primo titolo di sezione in giu',
    e' del programma e si riscrive.
    Della riga dello stato della verifica e' del programma la sola coda che riconosce come sua: una delle righe di
    stato di prima (di_prima, da righe_di_stato), o quella che la riga porta nell'indice di ora o in quello scritto
    l'ultima volta (scritto, o None). Cio' che la riga porta dopo quella coda l'ha scritto una persona, e torna
    dietro la riga nuova, come fa la verifica quando aggiorna la riga. Una coda che non si riconosce non si sa dove
    finisca: la riga di prima, intera, e' fra quelle da salvare; e cosi' una seconda riga dello stato che porta
    qualcosa oltre la coda del programma, perche' la riga nuova ne tiene una sola."""
    def chiave(riga: str) -> str | None:
        if riga.startswith("# "):
            return "#"
        m = re.match(r"- ([^:]+): ", riga + " ")
        return m.group(1) if m and m.group(1) in ETICHETTE_INDICE else None

    def testata(testo: str) -> tuple[list[str], list[bool], list[str]]:
        righe = testo.split("\n")
        fuori = righe_fuori_dai_recinti(righe)
        fine = next((k for k, r in enumerate(righe) if fuori[k] and r.startswith("## ")), len(righe))
        return righe[:fine], fuori[:fine], righe[fine:]

    righe_v, fuori_v, _ = testata(vecchio)
    righe_n, fuori_n, coda = testata(nuovo)
    # la riga dello stato della verifica: la coda del programma, e cio' che la persona ha scritto dopo
    verifiche = {x.get("verification", "Verification") for x in LABELS.values()}

    def stato(riga: str) -> str | None:
        m = re.match(r"- ([^:]+): (.*)", riga)
        return m.group(2) if m and m.group(1) in verifiche else None
    sue = set(di_prima or [])
    for righe, fuori in ((righe_n, fuori_n), testata(scritto)[:2] if scritto is not None else ((), ())):
        sue |= {s for k, r in enumerate(righe) if fuori[k] and (s := stato(r)) is not None}
    sue = sorted((x for x in sue if x), key=len, reverse=True)
    # il posto della nota: la riga nuova dello stato, finche' non ne porta gia' una
    dove = next((k for k, r in enumerate(righe_n) if fuori_n[k] and stato(r) is not None), None)
    salvate: list[str] = []
    for k, r in enumerate(righe_v):
        resto = stato(r) if fuori_v[k] else None
        if resto is None:
            continue
        sua = next((x for x in sue if resto.startswith(x)), None)
        if sua is None:
            if resto.strip():
                salvate.append(r)
        elif resto[len(sua):].strip():
            # la nota della persona torna dietro la riga nuova: la prima che si trova, perche' la riga e' una sola
            if dove is not None:
                righe_n[dove] += resto[len(sua):]
                dove = None
            else:
                salvate.append(r)
    blocchi: list[tuple[str | None, list[str]]] = []
    ancora, blocco = None, []

    def chiudi():
        while blocco and not blocco[-1].strip():
            blocco.pop()
        if blocco:
            blocchi.append((ancora, list(blocco)))
        blocco.clear()
    for k, r in enumerate(righe_v):
        c = chiave(r) if fuori_v[k] else None
        if c:
            chiudi()
            ancora = c
        else:
            blocco.append(r)
    chiudi()
    if not blocchi:
        return "\n".join(righe_n + coda), salvate
    # le righe vuote in fondo alla testata restano in fondo: cio' che non trova la sua riga va prima di loro
    fondo = len(righe_n)
    while fondo and not righe_n[fondo - 1].strip():
        fondo -= 1
    vuote = righe_n[fondo:]
    righe_n = righe_n[:fondo]
    for ancora, blocco in reversed(blocchi):
        posto = next((k + 1 for k, r in enumerate(righe_n) if chiave(r) == ancora), None) if ancora else 0
        if posto is None:
            posto = len(righe_n)
        righe_n[posto:posto] = blocco
    return "\n".join(righe_n + vuote + coda), salvate


RIGA_DI_SEZIONE = r"- \[(.+)\.md\]\(\1\.md\) — PDF p\. .*"   # la riga di una sezione nel sommario di un libro
INDICE_SCRITTO = "indice-scritto.md"        # in _raw: index.md come il programma l'ha generato l'ultima volta
RIGHE_TOLTE = "index-righe-tolte.txt"       # accanto a index.md: le righe che la riscrittura del sommario toglie


def righe_del_sommario(testo: str) -> list[str]:
    """Le righe di un index.md dal primo titolo di sezione in giu': la parte che il programma riscrive."""
    righe = testo.split("\n")
    fuori = righe_fuori_dai_recinti(righe)
    return righe[next((k for k, r in enumerate(righe) if fuori[k] and r.startswith("## ")), len(righe)):]


def _coda_della_verifica(riga: str) -> tuple[str, str]:
    """La riga di una sezione divisa in due: cio' che pdf2md scrive, e la coda « · Verifica: ...» che la verifica
    aggiorna dopo di lui (vuota se non c'e')."""
    ver = "|".join(re.escape(x.get("verification", "Verification")) for x in LABELS.values())
    m = re.search(rf" · (?:{ver}): .*$", riga)
    return (riga[:m.start()], m.group(0)) if m else (riga, "")


def code_della_verifica(raw: Path) -> dict[str, set[str]]:
    """Per ogni sezione, la coda « · Verifica: ...» che la verifica ha scritto in index.md l'ultima volta: la riga del
    suo stato, in ognuna delle lingue delle etichette. Uno stato che non si legge non da' una coda."""
    code: dict[str, set[str]] = {}
    for f in sorted(raw.glob("stato-verifica-*.json")) if raw.is_dir() else []:
        try:
            riga = json.loads(f.read_text(encoding="utf-8"))["riga"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if isinstance(riga, str):
            code[f.stem[len("stato-verifica-"):]] = {f" · {x.get('verification', 'Verification')}: {riga}"
                                                     for x in LABELS.values()}
    return code


def righe_non_del_programma(vecchio: str, nuovo: str, scritto: str | None,
                            code_verifica: dict[str, set[str]] | None = None) -> list[str]:
    """Le righe del sommario di un index.md che il programma non ha scritto, e che riscrivendolo si perdono: nel
    sommario una riga in mezzo all'elenco non ha un posto sicuro quando l'elenco cambia, e per questo non si tiene
    li': si dice e si salva. Sono del programma le righe vuote, quelle che scrive ora, quelle che ha scritto
    l'ultima volta (scritto: l'indice generato allora, o None se non c'e') e, in un libro, la riga di una sezione
    che la verifica ha aggiornato dopo di lui: la parte che lui scrive e' quella di ora o dell'ultima volta, e la coda
    della verifica e' quella che la riga di ora porta, quella che la verifica ha scritto l'ultima volta
    (code_verifica, dal suo stato), o non c'e'. Una riga nella stessa forma che non e' di una
    sezione del programma, o una nota in coda a quella di una sezione, sono della persona. Un recinto di codice nel sommario l'ha scritto una persona, perche' il
    programma non ne scrive: le sue righe, e quelle che lo aprono e lo chiudono, si salvano tutte, anche quando
    sono uguali a una riga del programma. Senza l'indice dell'ultima volta il confronto e' con le sole righe di
    ora: un titolo che il programma oggi scrive in un altro modo risulta fra le righe da salvare, e non si perde."""
    sue = set(righe_del_sommario(nuovo)) | (set(righe_del_sommario(scritto)) if scritto is not None else set())
    sezioni = [x for x in sue if re.fullmatch(RIGA_DI_SEZIONE, x)]
    teste = {_coda_della_verifica(x)[0] for x in sezioni}
    # la coda della verifica che ogni sezione porta ora: e' quella che la verifica ha scritto l'ultima volta
    code = {n: set(c) for n, c in (code_verifica or {}).items()}
    for x in righe_del_sommario(nuovo):
        if re.fullmatch(RIGA_DI_SEZIONE, x):
            code.setdefault(re.match(r"- \[(.+?)\.md\]", x).group(1), set()).add(_coda_della_verifica(x)[1])

    def sezione_del_programma(r: str) -> bool:
        if not re.fullmatch(RIGA_DI_SEZIONE, r):
            return False
        testa, coda = _coda_della_verifica(r)
        return testa in teste and (not coda or coda in code.get(re.match(r"- \[(.+?)\.md\]", r).group(1), set()))
    righe = righe_del_sommario(vecchio)
    fuori = righe_fuori_dai_recinti(righe)
    return [r for k, r in enumerate(righe)
            if not fuori[k] or (r.strip() and r not in sue and not sezione_del_programma(r))]


def scrivi_indice(cartella: Path, index: str):
    """Scrive index.md senza perdere cio' che una persona vi ha scritto: le sue righe nella testata tornano al
    loro posto, e una nota in coda alla riga dello stato della verifica torna dietro la riga nuova; quelle nel
    sommario, che si riscrive, e una riga dello stato che porta testo non del programma e che il programma non sa
    rimettere, si dicono fra gli avvisi e si salvano in un file accanto prima di riscrivere; e un index.md che porta
    i marcatori di un conflitto, o che non si legge come UTF-8, resta com'era, con un avviso: riscriverlo ne
    cambierebbe le due parti."""
    f = cartella / "index.md"
    f_scritto = cartella / "_raw" / INDICE_SCRITTO
    generato = index
    if f.exists():
        try:
            vecchio = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            avvisi.append("index.md non si legge come UTF-8: resta com'era")
            return
        righe = vecchio.split("\n")
        fuori = righe_fuori_dai_recinti(righe)
        if any(fuori[k] and re.fullmatch(MARCATORE_CONFLITTO, r) for k, r in enumerate(righe)):
            avvisi.append("index.md porta i marcatori di un conflitto: resta com'era, e va risolto a mano")
            return
        illeggibile = False
        try:
            scritto = f_scritto.read_text(encoding="utf-8") if f_scritto.exists() else None
        except (OSError, UnicodeDecodeError):
            scritto, illeggibile = None, True
        tolte = righe_non_del_programma(vecchio, index, scritto, code_della_verifica(cartella / "_raw"))
        if tolte:
            # prima si salvano, poi si riscrive: in coda al file, che puo' gia' portare le righe di un altro giro
            with open(cartella / RIGHE_TOLTE, "a", encoding="utf-8", newline="\n") as h:
                h.write("\n".join(tolte) + "\n")
            avvisi.append(f"index.md: righe del sommario che non sono del programma, e che la riscrittura toglie: "
                          f"{len(tolte)}, salvate in coda a {RIGHE_TOLTE}, accanto a index.md"
                          + ("" if scritto is not None else
                             (" (l'indice scritto l'ultima volta c'e' e non si legge" if illeggibile
                              else " (manca l'indice scritto l'ultima volta")
                             + ": il confronto e' con le sole righe di ora, e fra le salvate puo' esserci un titolo che "
                               "ora si scrive in un altro modo)")
                          + f"; la prima: {tolte[0].strip()[:80]}")
        index, dalla_testata = testata_con_le_righe_della_persona(
            vecchio, index, righe_di_stato(cartella / "_raw", ""), scritto)
        if dalla_testata:
            with open(cartella / RIGHE_TOLTE, "a", encoding="utf-8", newline="\n") as h:
                h.write("\n".join(dalla_testata) + "\n")
            avvisi.append(f"index.md: righe dello stato della verifica nella testata che portano testo non del "
                          f"programma, e che la riscrittura toglie: {len(dalla_testata)}, salvate in coda a "
                          f"{RIGHE_TOLTE}, accanto a index.md; la prima: {dalla_testata[0].strip()[:80]}")
    f.write_text(index, encoding="utf-8")
    if f_scritto.parent.is_dir():
        f_scritto.write_text(generato, encoding="utf-8")


def ultimo_paragrafo(blocchi: list[str], didascalie=()) -> int | None:
    """Indice dell'ultimo paragrafo di testo, saltando figure, didascalie, formule e segni di pagina; e quelle date come testo, di cui
    didascalie sono gli indici. Si ferma ai titoli: un paragrafo non continua mai oltre un titolo."""
    for k in range(len(blocchi) - 1, -1, -1):
        if blocchi[k].startswith("#"):
            return None
        if not blocchi[k].startswith(SPECIALI) and k not in didascalie:
            return k
    return None


def converti(pdf: Path, rifai: bool, intervallo: str | None = None, nome: str | None = None, da_capo: bool = False):
    cartella = pdf.parent
    raw = cartella / "_raw"
    del_testo, suo = f"{nome}.md" if nome else "testo.md", f"-{nome}" if nome else ""
    try:
        fonte = riscrivi.e_la_fonte(raw, suo) and (cartella / del_testo).exists()
    except ValueError as e:
        sys.exit(f"PDF2MD - {e}")
    if fonte and not da_capo:
        if rifai:
            sys.exit(f"PDF2MD - {del_testo} e' la fonte: la persona ha cominciato il controllo, e una lettura nuova "
                     f"cancellerebbe le sue correzioni. Per ripartire davvero dalla lettura serve anche --da-capo")
        aggiorna_sul_posto(cartella, raw, suo, del_testo)
        return
    if fonte:
        print("Il .md e le riscritture di prima restano in: " + ", ".join(riscrivi.da_capo(raw, suo, cartella / del_testo)))
    out = esegui_mineru(pdf, raw, rifai, intervallo, nome)
    middle = leggi_lettura(out / "middle_json.json")
    pagine = middle["pages"]
    file_testo = f"{nome}.md" if nome else "testo.md"
    suffisso = f"-{nome}" if nome else ""

    tutto = " ".join(inline(b.get("content")) for p in pagine for b in p.get("blocks", [])
                     if b["type"] == "text")
    L = LABELS[lingua(tutto)]
    # parole del documento: servono a decidere i trattini a fine colonna (vedi unisci)
    parole = set(re.findall(r"[^\W\d_]{2,}", tutto.lower()))
    composte = set(re.findall(r"[^\W\d_]+-[^\W\d_]+", tutto.lower()))

    # toglie i ritagli vecchi, ma solo quelli delle pagine convertite ora
    # (i ritagli degli altri capitoli restano)
    mie = {p["page_idx"] + 1 for p in pagine}
    for sotto in ("figures", "formulas", "tables"):
        for f in (cartella / sotto).glob("p*.png") if (cartella / sotto).exists() else []:
            m = re.match(r"p(\d+)-", f.name)
            if m and int(m.group(1)) in mie:
                f.unlink()
    rit = Ritagli(pdf, cartella)

    blocchi: list[str] = []
    # Mappa per la verifica: per ogni blocco del .md, il tipo e le zone del PDF da cui viene.
    origini: list[dict] = []
    scarti_mappa: list[dict] = []

    def fonte(pg: int, i: int, b: dict, s: int | None = None) -> dict:
        x = b if s is None else b["content"][s]
        return {"p": pg, "i": i, "s": s, "bbox": x.get("bbox") or b["bbox"]}

    def agg(testo: str, tipo: str, fonti=(), **altro):
        blocchi.append(testo)
        origini.append({"tipo": tipo, "fonti": list(fonti), **altro})

    titoli: list[tuple[int, str]] = []
    titolo_doc = middle.get("metadata", {}).get("document", {}).get("title") or pdf.stem
    conta = {"fig": 0, "tab": 0, "eq": 0}

    # Testi da considerare intestazioni/pie' di pagina: quelli che MinerU marca come tali,
    # piu' i testi nelle fasce di margine, in alto, in basso e di traverso sui lati, che si ripetono (a meno delle cifre) in
    # almeno 2 pagine. Una scritta di lato che non si ripete puo' essere una nota: va in fondo alla sua pagina, con il testo del PDF
    # (note_di_lato).
    testi_margine = set()
    pagine_per_chiave: dict[str, set[int]] = {}
    for p in pagine:
        for b in p.get("blocks", []):
            if b["type"] in ("image", "chart", "table", "code", "equation"):
                continue
            t = paragrafo(inline(b.get("content")))
            if b["type"] in DROP_TYPES and t:
                testi_margine.add(chiave(t))
            elif b["type"] in ("text", "paragraph_title") and margine(b) and len(t) < 200 or \
                    b["type"] in ("text", "paragraph_title", "aside_text") and di_lato(b) and 0 < len(t) < 300:
                pagine_per_chiave.setdefault(chiave(t), set()).add(p["page_idx"])
    testi_margine |= {k for k, pp in pagine_per_chiave.items() if len(pp) >= 2}

    didascalia_tabella_in_sospeso: list[str] = []
    fonti_in_sospeso: list[dict] = []
    come_testo, aperto = set(), False   # i blocchi che sono didascalie date come testo; e se un paragrafo aspetta il suo seguito
    ultimo_tipo = None
    capitolo = bool(nome)
    if capitolo:
        # titolo del capitolo dall'indice interno del PDF (segnalibro che punta alla prima pagina)
        prima = pagine[0]["page_idx"]
        for t in pdfium.PdfDocument(str(pdf)).get_toc(max_depth=1):
            dest = t.get_dest()
            if t.level == 0 and dest and dest.get_index() == prima:
                agg("# " + paragrafo(t.get_title()), "titolo-capitolo")
                break
        else:
            avvisi.append("titolo del capitolo non trovato nell'indice del PDF")

    figure_di, mostrate_in, del_testo_in, disegnate = figure_del_documento(rit.doc, pagine)
    per_numero = {p["page_idx"]: p for p in pagine}
    from verifica import ABBREVIAZIONE_IN_CODA, Pagina  # le misure dei caratteri della pagina, le stesse della verifica
    pagine_pdf = {p["page_idx"]: Pagina(rit.doc, p["page_idx"]) for p in pagine}
    incerti: list[dict] = []   # i testi che la lettura dice seguito di un altro, dove con una didascalia di mezzo non e' certo di quale: la verifica li dice

    def finito(k: int | None) -> bool:
        """Se il paragrafo k e' finito con un punto, o non c'e'."""
        return k is None or bool(re.search(r"[.!?]\W*$", blocchi[k])) and not ABBREVIAZIONE_IN_CODA.search(blocchi[k])

    def non_e_certo(pg: int, i: int, con: int | None, altrove: int | None) -> None:
        """Il testo i di una pagina e' andato con un paragrafo, o da solo, e potrebbe continuarne un altro. Si dicono le zone, che restano le stesse anche se il testo cambia."""
        zona = lambda k: next(([f["p"], f["i"]] for f in reversed(origini[k]["fonti"]) if f.get("i") is not None and f.get("s") is None), None) if k is not None else None  # noqa: E731
        if zona(altrove):
            incerti.append({"testo": [pg, i], "con": zona(con), "altrove": zona(altrove)})

    def e_una_didascalia(pg: int, i: int, segue: bool) -> tuple[bool, bool]:
        """Se il testo i di una pagina e' la didascalia di una figura, che in quella pagina o in quella accanto ha il suo numero, o di una tabella che le sta attaccata; e se e' certo. Un
        «Figure 5. The gel», se la lettura dice che continua il paragrafo di prima, e quello finisce dove ci vuole un nome, «as shown in», puo' anche chiuderne la frase: e' certo dove la
        didascalia con quel numero e' un'altra, gia' attaccata alla sua figura, e lui sta lontano da lei; se no resta una didascalia, e non e' certo. Accanto a una tabella «Table N» lo e'
        sempre; non e' certo se la lettura dice che continua un paragrafo rimasto a meta', e puo' essere una frase."""
        b, vicine = per_numero[pg]["blocks"][i], [q for q in (pg - 1, pg, pg + 1) if q in per_numero]
        t = figure.testo_di(b.get("content"))
        if n := figure.figura_annunciata(t):
            sue = [(q, x) for q in vicine for x in figure_di.get(q, []) if n in figure.figure_nominate(x["nome"] or "")]
            accanto = any(q == pg and (x["posto"] == (i, None) or figure.accanto_in_colonna(b["bbox"], x["riquadro"])) for q, x in sue)
        elif figure.TAB_RE.match(t):   # accanto a una tabella e' sempre una didascalia, anche se sembra una frase: un elenco di parole non e' certo, e serve solo a dire il dubbio
            sue = [x for x in per_numero[pg]["blocks"] if x["type"] == "table" and figure.accanto_in_colonna(b["bbox"], x["bbox"])]
            k = ultimo_paragrafo(blocchi, come_testo)
            sembra_una_frase = not figure.tabella_annunciata(t) or figure.in_minuscolo(t) or k is not None and figure.vuole_un_nome(blocchi[k]) and figure.puo_continuare(t)
            return bool(sue), not (sue and segue and not finito(k) and sembra_una_frase)
        if not n or not sue:
            return False, True
        k = ultimo_paragrafo(blocchi, come_testo)
        if not segue or finito(k) or not figure.vuole_un_nome(blocchi[k]) or not figure.puo_continuare(t):
            return True, True
        attaccate = {q: figure.didascalie_attaccate(n, per_numero[q]) for q in vicine}
        lontana = any(attaccate.values()) and not accanto and not any(figure.accanto_in_colonna(b["bbox"], r) for r in attaccate[pg])
        return (False, True) if lontana else (True, False)

    def chi_continua(testo: str) -> tuple[int | None, int | None]:
        """Il paragrafo che un testo continua, se la lettura dice che ne continua uno: l'ultimo, e non una didascalia data come testo che gli sta dopo, salvo dove e' certo che continua lei
        (figure.continua_la_didascalia). E, se non e' certo, l'altro che puo' continuare."""
        k, d = ultimo_paragrafo(blocchi, come_testo), ultimo_paragrafo(blocchi)
        if d == k:
            return k, None
        di_lei = figure.continua_la_didascalia(blocchi[k] if k is not None else "", finito(k), blocchi[d], testo, all(x.startswith("<!--") for x in blocchi[d + 1:]))
        return (d, None) if di_lei else (k, d if di_lei is None else None)
    di_lato_in = note_di_lato(pagine_pdf, pagine, figure_di)
    for p in pagine:
        pg = p["page_idx"]
        agg(f"<!-- p. {pg + 1} -->", "pagina")
        bianca = bool(p.get("blocks")) and pagina_bianca(rit.doc, pg)
        # le figure della pagina, ognuna davanti alla zona a cui va: la sua didascalia, o il suo primo pezzo
        sue = [] if bianca else figure_di[pg]
        davanti: dict[tuple[int, int | None], list[dict]] = {}
        for x in sue:
            davanti.setdefault(x["posto"], []).append(x)

        def metti_le_figure(dove: tuple[int, int | None]) -> None:
            """Salva e scrive le figure che vanno davanti a quella zona."""
            for x in davanti.pop(dove, []):
                conta["fig"] += 1
                x["scritta"] = True
                nome = f"{x['nome'] or L['figure']} ({x['lettera']})" if x["lettera"] else x["nome"] or L["nocap"]
                fonti = [{"p": pg, "i": i, "s": s, "bbox": z["bbox"]} for (i, s), z in figure.foglie_di(p).items() if i in x["pezzi"] and figure.e_un_corpo(z)]
                # di un disegno che la lettura ha saltato non c'e' una zona: la fonte e' il suo posto nella pagina
                agg(f"![{nome}]({rit.salva(pg, x['riquadro'], 'fig', 'figures', margine=0.0)})", "figura", fonti or [{"p": pg, "i": None, "s": None, "bbox": x["riquadro"]}],
                    riquadro=list(x["riquadro"]), **{k: x[k] for k in ("a_pezzi", "saltata") if x.get(k)})
        equazioni = [b for b in p.get("blocks", []) if b["type"] == "equation"]
        numeri_extra: dict[int, list[str]] = {}
        fonti_extra: dict[int, list[dict]] = {}
        usati = set()
        dove_sta: dict[int, int] = {}   # il paragrafo in cui e' finito ogni testo della pagina
        in_attesa_di: dict[int, list[tuple[int | None, str, list[dict]]]] = {}   # e il seguito di uno che la lettura da' dopo

        def sta_in(bi_: int | None, k: int) -> None:
            """Il testo bi_ della pagina sta nel paragrafo k: vi va anche il suo seguito, se la lettura l'ha dato prima di lui."""
            if bi_ is not None:
                dove_sta[bi_] = k
                for resto_ in in_attesa_di.pop(bi_, []):
                    riunisci(bi_, *resto_)

        def riunisci(capo: int, bi_: int | None, testo_: str, fonti_: list[dict]) -> None:
            """Il seguito di un capoverso che gira intorno a un disegno, in fondo al suo inizio. bi_ e' il suo numero, se la lettura l'ha dato come testo:
            sotto un altro disegno puo' avere anche lui un seguito."""
            if capo not in dove_sta:
                in_attesa_di.setdefault(capo, []).append((bi_, testo_, fonti_))
                return
            k = dove_sta[capo]
            blocchi[k] = unisci(blocchi[k], testo_, parole, composte)
            origini[k]["fonti"] += fonti_
            sta_in(bi_, k)

        def intorno(i: int, s: int | None = None) -> int | None:
            """Il testo che il testo i di certo continua, girando intorno a un disegno."""
            capo = figure.gira_intorno(p, i, s)
            return capo[0] if capo and figure.si_continuano(*(figure.testo_di(x.get("content")) for x in (p["blocks"][capo[0]], p["blocks"][i] if s is None else p["blocks"][i]["content"][s]))) else None

        def riga_della_pagina(testo_: str, fonti_: list[dict]) -> None:
            """Una riga del testo che la lettura ha dato come didascalia: se continua il paragrafo rimasto a meta', torna con lui."""
            k = ultimo_paragrafo(blocchi, come_testo) if testo_[:1].islower() else None
            if k is None or re.search(r"[.!?:]\W*$", blocchi[k]):
                agg(testo_, "testo", fonti_)
            else:
                blocchi[k] = unisci(blocchi[k], testo_, parole, composte)
                origini[k]["fonti"] += fonti_
        doppi = set() if bianca else doppioni(p, rit.doc)
        for bi, b in enumerate(p.get("blocks", [])):
            if b["type"] != "text" or bi in doppi:
                continue
            t = paragrafo(inline(b.get("content")))
            m = re.fullmatch(r"\(\s*(\d+[a-z]?)\s*\)", t)
            if m:
                dove = next((e for e in equazioni if dentro(b["bbox"], e["bbox"])), None)
                if dove is None:
                    # il numero puo' cadere appena sotto il riquadro della formula (a destra, nella
                    # stessa colonna): va alla formula subito sopra, se quella non ha gia' un numero
                    x0, y0, x1, _ = b["bbox"]
                    sopra = [e for e in equazioni
                             if 0 <= y0 - e["bbox"][3] <= 0.02 and e["bbox"][0] - 0.01 <= x0
                             and x1 <= e["bbox"][2] + 0.03 and x0 >= (e["bbox"][0] + e["bbox"][2]) / 2]
                    if len(sopra) == 1:
                        e = sopra[0]
                        c = e.get("content", "")
                        if not (TAG_RE.search(c) or NUM_TEXT_RE.search(c) or numeri_extra.get(id(e))):
                            dove = e
                if dove is not None:
                    numeri_extra.setdefault(id(dove), []).append(m.group(1))
                    fonti_extra.setdefault(id(dove), []).append(fonte(pg, bi, b))
                    usati.add(id(b))

        def metti_cio_che_resta() -> None:
            """Le scritte che la lettura ha attaccato a una figura e che l'immagine non mostra: dopo di lei e la sua didascalia, e non prima."""
            for x in sue:
                if x.get("scritta"):
                    for testo_, tipo_, fonti_ in x.pop("resto", []):
                        riga_della_pagina(testo_, fonti_) if tipo_ == "testo" else agg(testo_, tipo_, fonti_)

        # la cima di una colonna che la lettura ha dato troppo presto: il suo primo testo continua quello in fondo alla colonna accanto
        in_anticipo = figure.colonna_in_anticipo(p)
        riprende = in_anticipo[1][0] if in_anticipo and in_anticipo[2] else None
        for bi in figure.nell_ordine(p):
            b = p["blocks"][bi]
            metti_cio_che_resta()
            metti_le_figure((bi, None))
            tipo = b["type"]
            qui = [fonte(pg, bi, b)]
            testo = paragrafo(inline(b.get("content"))) if not isinstance(b.get("content"), list) \
                or all(isinstance(x, dict) and x.get("type") in ("text", "equation_inline", "hyperlink")
                       for x in b["content"]) else ""

            if bianca:
                scartati.append(f"p.{pg + 1} {tipo} (la pagina e' bianca): {testo}")
                scarti_mappa.append({**qui[0], "tipo": tipo, "motivo": "pagina bianca", "testo": testo})
                continue
            if bi in doppi:
                scartati.append(f"p.{pg + 1} {tipo} (doppione: nello stesso posto resta un'altra lettura): {testo}")
                scarti_mappa.append({**qui[0], "tipo": tipo, "motivo": "doppione", "testo": testo})
                continue
            if id(b) in usati:
                scartati.append(f"p.{pg + 1} numero di formula spostato nella formula: {testo}")
                continue
            # di una scritta di lato il testo e' quello del PDF: la lettura la spezza, la legge male, o la mette nel testo
            sua_nota = next((x for x in di_lato_in[pg] if any(q[0] - 0.01 <= (b["bbox"][0] + b["bbox"][2]) / 2 <= q[2] + 0.01 and q[1] - 0.02 <= (b["bbox"][1] + b["bbox"][3]) / 2 <= q[3] + 0.02
                                                              for q in x["riquadri"])), None) if di_lato(b) else None
            if sua_nota:
                sua_nota["fonti"] += qui
                continue
            if tipo in DROP_TYPES:
                scartati.append(f"p.{pg + 1} {tipo}: {testo or '(non testuale)'}")
                scarti_mappa.append({**qui[0], "tipo": tipo, "motivo": "tipo", "testo": testo})
                continue
            if tipo in ("text", "paragraph_title") and len(testo) < 200 and margine(b) and (
                    chiave(testo) in testi_margine or re.fullmatch(r"[\d\s/\-–]+", testo)):
                scartati.append(f"p.{pg + 1} {tipo} (intestazione o pie' di pagina): {testo}")
                scarti_mappa.append({**qui[0], "tipo": tipo, "motivo": "margine", "testo": testo})
                continue
            if tipo in ("text", "paragraph_title", "aside_text") and di_lato(b) and chiave(testo) in testi_margine:
                scartati.append(f"p.{pg + 1} {tipo} (timbro nel margine di lato): {testo}")
                scarti_mappa.append({**qui[0], "tipo": tipo, "motivo": "margine", "testo": testo})
                continue
            if (bi, None) in mostrate_in[pg] and not b.get("continues_prev"):
                scartati.append(f"p.{pg + 1} {tipo} (scritta dentro una figura): {testo}")
                scarti_mappa.append({**qui[0], "tipo": tipo, "motivo": "figura", "testo": testo})
                continue
            if tipo in ("text", "paragraph_title") and margine(b):
                avvisi.append(f"p.{pg + 1} testo nella fascia di margine tenuto (non si ripete): {testo[:80]}")

            if tipo == "doc_title":
                if ultimo_tipo == "doc_title" and blocchi and blocchi[-1].startswith("# "):
                    blocchi[-1] = blocchi[-1] + " " + testo
                    origini[-1]["fonti"] += qui
                else:
                    agg(f"# {testo}", "titolo", qui)
                titolo_doc = blocchi[-1][2:]
            elif tipo == "paragraph_title":
                testo = testo.lstrip("■▪•◆ ").strip()
                m = re.match(r"(\d+(?:\.\d+)*)\.?\s", testo)
                if re.fullmatch(r"[\w ]{1,30}:", testo):
                    # "Assumptions:", "Analysis:" ... sono etichette, non titoli
                    agg(f"**{testo}**", "titolo", qui)
                    ultimo_tipo = tipo
                    continue
                if capitolo:
                    # nei capitoli le sezioni sono "1.2" (##), "1.2.1" (###); il resto e' minore
                    livello = min(m.group(1).count(".") + 1, 6) if m and "." in m.group(1) else 4
                elif m:
                    livello = min(m.group(1).count(".") + 2, 6)
                else:
                    livello = min(int(b.get("level", 1) or 1) + 1, 6)
                agg("#" * livello + " " + testo, "titolo", qui)
                titoli.append((livello, testo))
            elif tipo == "text":
                # una didascalia non continua mai un paragrafo: se la lettura dice di si', il paragrafo resta aperto, e lo continua il primo testo che
                # viene dopo, se comincia in minuscolo
                segue = bool(b.get("continues_prev") or bi == riprende)
                sua, certa = e_una_didascalia(pg, bi, segue)
                # un capoverso che gira intorno a un disegno la lettura lo divide, e in mezzo mette il disegno: il seguito torna con il suo inizio
                if not sua and (capo := intorno(bi)) is not None:
                    riunisci(capo, bi, testo, qui)
                    aperto, ultimo_tipo = False, tipo
                    continue
                k, altro = chi_continua(testo) if not sua and (segue or aperto and testo[:1].islower()) else (None, None if certa else ultimo_paragrafo(blocchi, come_testo))
                non_e_certo(pg, bi, k, altro)
                aperto = sua and (aperto or segue)
                if sua:
                    come_testo.add(len(blocchi))
                if k is not None:
                    blocchi[k] = unisci(blocchi[k], testo, parole, composte)
                    origini[k]["fonti"] += qui
                else:
                    agg(testo, "testo", qui)
                sta_in(bi, len(blocchi) - 1 if k is None else k)
            elif tipo == "page_footnote":
                agg("> " + testo, "nota", qui)
            elif tipo == "ref_text":
                agg(testo, "rif", qui)
            elif tipo == "equation":
                parti = formula(b.get("content", ""), numeri_extra.get(id(b), []))
                for latex, n in parti:
                    conta["eq"] += 1
                    tag = f"\n\\tag{{{n}}}" if n and "," not in n else ""
                    agg(f"$$\n{latex}{tag}\n$$", "formula", qui + fonti_extra.get(id(b), []))
                ritaglio = rit.salva(pg, b["bbox"], "eq", "formulas")
                nums = [n for _, n in parti if n]
                rif = f"({nums[0]})" if len(nums) == 1 else (f"({nums[0]})–({nums[-1]})" if nums else "")
                agg(f"[{rif + ': ' if rif else ''}{L['crop']}]({ritaglio})", "ritaglio", qui)
            elif tipo in ("image", "chart", "table"):
                if b.get("formula") is not None:   # una figura che la lettura aveva preso per una formula
                    scartati.append(f"p.{pg + 1} equation (e' una figura): {b['formula']}")
                    scarti_mappa.append({**qui[0], "tipo": "equation", "motivo": "figura", "testo": b["formula"]})
                corpo = next((x for x in b["content"] if x["type"].endswith("_body")), None)
                didascalie = [paragrafo(inline(x.get("content"))) for x in b["content"]
                              if x["type"].endswith("_caption")]
                note = [paragrafo(inline(x.get("content"))) for x in b["content"]
                        if x["type"].endswith("_footnote")]
                # per la mappa: da quale zona viene ogni didascalia, nota e corpo
                fd: dict[str, list[dict]] = {}
                fonti_note: list[list[dict]] = []
                f_corpo = qui
                for s, x in enumerate(b["content"]):
                    if x["type"].endswith("_caption"):
                        fd.setdefault(paragrafo(inline(x.get("content"))), []).append(fonte(pg, bi, b, s))
                    elif x["type"].endswith("_footnote"):
                        fonti_note.append([fonte(pg, bi, b, s)])
                    elif x["type"].endswith("_body") and x is corpo:
                        f_corpo = [fonte(pg, bi, b, s)]

                def ff(testi: list[str]) -> list[dict]:
                    return [f for d in dict.fromkeys(testi) for f in fd.get(d, [])]
                if tipo == "table":
                    conta["tab"] += 1
                    for s, x in enumerate(b["content"]):   # la lettera di un pannello, che la figura accanto mostra
                        d = paragrafo(inline(x.get("content"))) if x["type"].endswith("_caption") and (bi, s) in mostrate_in[pg] else ""
                        if d in didascalie:
                            didascalie.remove(d)
                            scartati.append(f"p.{pg + 1} {x['type']} (scritta dentro una figura): {d}")
                            scarti_mappa.append({**fonte(pg, bi, b, s), "tipo": x["type"], "motivo": "figura", "testo": d})
                    # una didascalia "Fig. N" attaccata a una tabella appartiene alla figura precedente
                    di_figura = [d for d in didascalie if figure.numero_di_figura(d)]
                    sua = [(bi, s) for s in range(len(b["content"])) if (bi, s) in davanti]
                    if di_figura and (sua or len(di_figura) < len(didascalie)):
                        for dove in sua:
                            metti_le_figure(dove)
                        for d in di_figura:
                            agg(f"*{d}*", "didascalia", fd.get(d, []))
                        didascalie = [d for d in didascalie if d not in di_figura]
                        avvisi.append(f"p.{pg + 1} didascalia '{di_figura[0][:30]}' spostata dalla tabella alla figura precedente")
                    didascalia = " ".join(didascalia_tabella_in_sospeso + didascalie)
                    f_did = fonti_in_sospeso + ff(didascalie)
                    didascalia_tabella_in_sospeso = []
                    fonti_in_sospeso = []
                    ritaglio = rit.salva(pg, corpo["bbox"] if corpo else b["bbox"], "tab", "tables")
                    if didascalia:
                        agg(f"*{didascalia}*", "didascalia", f_did)
                    html_tab = corpo.get("content", "") if corpo else ""
                    if corpo and isinstance(html_tab, str) and f_corpo:
                        rifatta = tabella_dal_pdf(pdf, pg, f_corpo[0]["bbox"], html_tab)
                        if rifatta:
                            html_tab, titolo_tab, _, _, _, righe_gruppi = rifatta
                            # il titolo stampato sopra l'intestazione (in corsivo) sta fuori dalla tabella. E' testo
                            # del PDF; la verifica lo conta insieme alla tabella, per questo il blocco non ha fonti
                            if titolo_tab:
                                agg(f"*{titolo_tab}*", "didascalia", [])
                            for riga_gruppo in righe_gruppi:
                                agg(riga_gruppo, "didascalia", [])
                            avvisi.append(f"p.{pg + 1} tabella ricostruita dal testo del PDF: la lettura di MinerU "
                                          "aveva cifre o punti decimali diversi dal PDF")
                    md = tabella_md(html_tab) if corpo else ""
                    if md:
                        agg(md, "tabella", f_corpo)
                    etich = etichetta(didascalia, L["tnocap"])
                    if r_tab := disegnate[pg].get(bi):   # i disegni delle celle stanno solo in un'immagine: la tabella c'e' anche cosi'
                        agg(f"![{etich}]({rit.salva(pg, r_tab, 'tab', 'figures', Path(ritaglio).name, 0.0)})", "figura", [{"p": pg, "i": None, "s": None, "bbox": r_tab}], riquadro=r_tab, tabella=True)
                    agg(f"[{etich}: {L['crop']}]({ritaglio})", "ritaglio", f_corpo)
                else:
                    # una didascalia "Table N" finita sotto una figura appartiene alla tabella seguente
                    # di norma la numera una cifra; una «Table S1» lo e' di certo solo se la tabella dopo non ha la sua
                    dopo_, sua_pagina = next(((x, q) for q in pagine if q["page_idx"] >= pg for j, x in enumerate(q.get("blocks", [])) if x["type"] == "table" and (q["page_idx"] > pg or j > bi)), (None, {}))

                    def della_tabella(d: str) -> bool:
                        """Se una didascalia della figura e' della tabella dopo. Una che puo' essere una frase della figura, solo se quella tabella non ne ha una, attaccata o data come testo."""
                        if figure.TAB_RE.match(d) and (not figure.tabella_annunciata(d) or figure.in_minuscolo(d)):
                            return bool(dopo_) and not figure.ha_la_sua(dopo_, sua_pagina)
                        return bool(figure.tabella_annunciata(d)) and bool(re.match(r"\s*Tab(?:le|ella)?\.?\s*\d", d, re.I) or dopo_ and not figure.ha_la_sua(dopo_, {}))
                    di_tabella = [d for d in didascalie if della_tabella(d)]
                    if not (di_tabella and len(di_tabella) < len(didascalie)):
                        di_tabella = []
                    if di_tabella:
                        didascalia_tabella_in_sospeso += di_tabella
                        fonti_in_sospeso += ff(di_tabella)
                        avvisi.append(f"p.{pg + 1} didascalia '{di_tabella[0][:30]}' spostata dalla figura alla tabella seguente")
                    # le parti nell'ordine in cui la pagina le ha: davanti a ognuna le figure che vi vanno, che possono essere di un
                    # altro blocco, perche' MinerU attacca una didascalia al pezzo piu' vicino
                    sua = next((x for x in sue if bi in x["pezzi"]), None)
                    in_attesa: list[tuple[str, dict]] = []

                    def scrivi_la_didascalia(in_attesa=in_attesa) -> None:
                        """Ognuna da sola; ma cio' che sta subito sotto la didascalia con il numero la continua."""
                        while in_attesa:
                            sue_ = [in_attesa.pop(0)]
                            while in_attesa and figure.numero_di_figura(sue_[0][0]) and not figure.numero_di_figura(in_attesa[0][0]) and figure.continua(in_attesa[0][1]["bbox"], sue_[-1][1]["bbox"]):
                                sue_.append(in_attesa.pop(0))
                            agg(f"*{' '.join(d for d, _ in sue_)}*", "didascalia", [f for _, f in sue_])
                    for s, x in enumerate(b["content"]):
                        if (bi, s) in davanti:
                            scrivi_la_didascalia()
                            metti_le_figure((bi, s))
                        d = paragrafo(inline(x.get("content"))) if x["type"].endswith("_caption") else ""
                        if not d or d in di_tabella:
                            continue
                        f_d = fonte(pg, bi, b, s)
                        if (capo := intorno(bi, s)) is not None:
                            riunisci(capo, None, d, [f_d])
                            continue
                        nel_nome = bool(sua and sua["a_pezzi"] and figure.e_un_pannello(d))
                        if nel_nome or (bi, s) in mostrate_in[pg]:
                            scartati.append(f"p.{pg + 1} " + ("etichetta di pannello (sta nel nome della figura)" if nel_nome else f"{x['type']} (scritta dentro una figura)") + f": {d}")
                            scarti_mappa.append({**f_d, "tipo": x["type"], "motivo": "figura", "testo": d})
                        elif (bi, s) in del_testo_in[pg] and sua and not sua.get("scritta") and x["bbox"][1] >= sua["riquadro"][3] - figure.SI_TOCCANO:
                            sua.setdefault("resto", []).append((d, "testo", [f_d]))   # una riga del testo che sta sotto la figura
                        elif (bi, s) in del_testo_in[pg]:
                            scrivi_la_didascalia()
                            riga_della_pagina(d, [f_d])
                        elif sua and not sua.get("scritta") and not in_attesa and not figure.numero_di_figura(d):
                            sua.setdefault("resto", []).append((f"*{d}*", "didascalia", [f_d]))
                        else:
                            in_attesa.append((d, f_d))
                    scrivi_la_didascalia()
                for n, fn in zip(note, fonti_note):
                    if n and (capo := intorno(bi, fn[0]["s"])) is not None:
                        riunisci(capo, None, n, fn)
                    elif n and tipo != "table" and (bi, fn[0]["s"]) in mostrate_in[pg]:
                        scartati.append(f"p.{pg + 1} {tipo}_footnote (scritta dentro una figura): {n}")
                        scarti_mappa.append({**fn[0], "tipo": f"{tipo}_footnote", "motivo": "figura", "testo": n})
                    elif n and tipo != "table" and sua and not sua.get("scritta"):
                        sua.setdefault("resto", []).append((f"*{n}*", "nota", fn))
                    elif n:
                        agg(f"*{n}*", "nota", fn)
            elif tipo == "code":
                righe = []
                for x in b["content"]:
                    righe += inline(x.get("content")).split("\n")
                for r in righe:
                    if r.strip():
                        agg(paragrafo(r), "codice", qui)
            else:
                avvisi.append(f"p.{pg + 1} blocco di tipo sconosciuto '{tipo}': reso come testo")
                if testo:
                    agg(testo, "testo", qui)
            ultimo_tipo = tipo
        while in_attesa_di:   # il loro inizio nel testo non e' entrato: prima chi non continua un altro di loro
            capo = next((c for c in in_attesa_di if not any(c == x[0] for xx in in_attesa_di.values() for x in xx)), next(iter(in_attesa_di)))
            for bi_, testo_, fonti_ in in_attesa_di.pop(capo):
                agg(testo_, "testo", fonti_)
                sta_in(bi_, len(blocchi) - 1)
        for dove in list(davanti):   # quelle che vanno in fondo alla pagina
            metti_le_figure(dove)
        metti_cio_che_resta()
        for x in di_lato_in[pg]:
            agg("> " + x["testo"], "nota", x["fonti"] or [{"p": pg, "i": None, "s": None, "bbox": q} for q in x["riquadri"]], di_lato=x["riquadri"])

    if didascalia_tabella_in_sospeso:
        avvisi.append(f"didascalie di tabella senza tabella: {didascalia_tabella_in_sospeso}")
    apici_pedici(blocchi, origini, pdf, pagine_pdf)  # prima delle correzioni: il loro "prima" e' scritto cosi'
    barre_spurie(blocchi, origini, pdf)
    punteggiatura_formule(blocchi, origini, pdf)
    sigle_in_linea(blocchi, origini, pdf)
    trattini_dopo_formula(blocchi, origini, pdf)
    trattini_a_capo(blocchi, origini, pdf, [p["page_idx"] for p in pagine])
    capilettera(blocchi, origini, pdf)
    accenti_sopra(blocchi, origini, pdf, raw)
    applica_le_correzioni(blocchi, origini, raw, suffisso)
    for k, t in enumerate(blocchi):
        if "\n\n" in t:  # una riga vuota dentro un blocco romperebbe la corrispondenza con la mappa
            blocchi[k] = re.sub(r"\n{2,}", "\n", t)
            avvisi.append(f"blocco {k}: tolta una riga vuota interna")
    # un testo vuoto in fondo alla lettura nel file e' solo una riga bianca in coda: a rileggerlo non c'e', e la mappa ne avrebbe uno di troppo
    while blocchi and not blocchi[-1].strip():
        blocchi.pop()
        origini.pop()
    assert len(blocchi) == len(origini), "mappa non allineata al testo"
    (cartella / file_testo).write_text("\n\n".join(blocchi) + "\n", encoding="utf-8")
    (raw / f"mappa{suffisso}.json").write_text(json.dumps(
        {"file": file_testo, "mineru": out.name, "pagine": [p["page_idx"] for p in pagine],
         "elementi": origini, "scartati": scarti_mappa, "didascalie_a_posto": True, "incerti": incerti}, ensure_ascii=False), encoding="utf-8")

    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    prod = middle.get("metadata", {}).get("producer", {})
    oggi = datetime.date.today().isoformat()
    base = min((lv for lv, _ in titoli), default=2)
    sommario = "\n".join("  " * (lv - base) + f"- {t}" for lv, t in titoli)
    biblio = ""
    f_scheda = raw / "scheda.json"
    if f_scheda.exists():
        s = json.loads(f_scheda.read_text(encoding="utf-8"))
        righe = []
        c = s.get("crossref")
        if c:
            titolo_doc = c.get("titolo") or titolo_doc
            rif = ", ".join(x for x in [c.get("rivista"), f"vol. {c['volume']}" if c.get("volume") else "",
                                         f"n. {c['numero']}" if c.get("numero") else "",
                                         c.get("pagine"), c.get("anno")] if x)
            righe += [f"- Authors: {'; '.join(c.get('autori', []))}", f"- Source: {rif}"]
        if s.get("doi"):
            righe.append(f"- DOI: [{s['doi']}](https://doi.org/{s['doi']})")
        if c:
            righe.append("- Bibliographic data: Crossref")
        if s.get("nome_originale") and s["nome_originale"] != pdf.name:
            righe.append(f"- Original file name: `{s['nome_originale']}`")
        biblio = "\n".join(righe) + "\n"
    prima_p, ultima_p = pagine[0]["page_idx"] + 1, pagine[-1]["page_idx"] + 1
    if nome:
        # libro: index.md elenca i capitoli gia' convertiti; ogni capitolo ha la sua scheda
        capitoli = json.loads((raw / "capitoli.json").read_text(encoding="utf-8")) \
            if (raw / "capitoli.json").exists() else {}
        capitoli[nome] = {"pagine": f"{prima_p}-{ultima_p}", "figure": conta["fig"],
                          "tabelle": conta["tab"], "formule": conta["eq"], "sommario": sommario,
                          "convertito": oggi}
        (raw / "capitoli.json").write_text(json.dumps(capitoli, ensure_ascii=False, indent=1),
                                           encoding="utf-8")
        if re.fullmatch(r"[\d\-X]{10,17}", titolo_doc or ""):  # il "titolo" e' un ISBN
            titolo_doc = cartella.name
        elenco = "\n".join(
            f"- [{n}.md]({n}.md) — PDF p. {c['pagine']} · {L['figures']}: {c['figure']} · "
            f"{L['tables']}: {c['tabelle']} · {L['equations']}: {c['formule']}"
            + (f" · {L['verification']}: {v}" if (v := riga_verifica(raw, f'-{n}', cartella / f'{n}.md')) else "")
            for n, c in sorted(capitoli.items()))
        index = f"""# {titolo_doc}

{biblio}- {L['pdf']}: [{pdf.name}]({pdf.name})
- SHA-256: `{sha}`
- {L['pages']}: {len(pdfium.PdfDocument(str(pdf)))}
- {L['converted']}: {prod.get('name', 'mineru')} {prod.get('version', '')}, tier {TIER}

## {L['contents']}

{elenco}
"""
    else:
        index = f"""# {titolo_doc}

{biblio}- {L['pdf']}: [{pdf.name}]({pdf.name})
- SHA-256: `{sha}`
- {L['pages']}: {len(pagine)}
- {L['text']}: [{file_testo}]({file_testo})
- {L['figures']}: {conta['fig']} · {L['tables']}: {conta['tab']} · {L['equations']}: {conta['eq']}
- {L['converted']}: {oggi}, {prod.get('name', 'mineru')} {prod.get('version', '')}, tier {TIER}
""" + (f"- {L['verification']}: {v}\n" if (v := riga_verifica(raw, suffisso, cartella / file_testo)) else "") + f"""
## {L['contents']}

{sommario}
"""
    scrivi_indice(cartella, index)
    (raw / f"scartati{suffisso}.txt").write_text("\n".join(scartati) + "\n", encoding="utf-8")
    (raw / f"avvisi{suffisso}.txt").write_text("\n".join(avvisi) + "\n", encoding="utf-8")
    print(f"Fatto: {conta}  scartati: {len(scartati)}  avvisi: {len(avvisi)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="PDF nativo -> Markdown con MinerU")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--rifai", action="store_true", help="rilancia MinerU anche se l'uscita esiste")
    ap.add_argument("--pagine", help="solo queste pagine del PDF, es. 25-82 (per i capitoli dei libri)")
    ap.add_argument("--nome", help="nome del file .md da produrre, es. 01-introduction (per i capitoli)")
    ap.add_argument("--da-capo", action="store_true", help="rigenera il .md dalla lettura anche se la persona ne ha "
                                                           "cominciato il controllo; cio' che c'era resta in _raw")
    a = ap.parse_args()
    if bool(a.pagine) != bool(a.nome):
        ap.error("--pagine e --nome vanno usati insieme")
    converti(a.pdf.resolve(), a.rifai, a.pagine, a.nome, a.da_capo)

"""prova_errori.py - misura quanti errori trova verifica.py, inserendone apposta nel .md.

Uso (con il Python dell'ambiente MinerU):
    <python di MinerU> -I src/prova_errori.py <file.pdf>[:capitolo] [...] [--prove N]

Per ogni documento:
  1. si lancia la verifica sul .md com'e', e si annotano i blocchi che hanno gia' punti da guardare;
  2. si sceglie a caso (sempre con lo stesso seme, cosi' la prova si ripete uguale) un blocco
     senza punti e ci si inserisce UN errore noto, in memoria: il file .md non viene toccato;
  3. si ricontrolla solo quel blocco, con il gruppo di blocchi che la verifica controlla insieme: l'errore e'
     "trovato" se compare almeno un punto;
  4. se fra i punti del blocco c'e' una proposta della regola generale, la si applica al suo posto: e' giusta solo
     se rimette esattamente il testo di prima. Le giuste e le sbagliate danno il tasso d'errore di cio' che la
     regola chiude da sola (METODO X4); i provati del tipo, nel totale, dicono quanti errori le sono stati dati.

Il risultato va in <lavoro>/_controllo/prova-errori-<data>-<ora>.md (e .json): uno per giro, cosi' la misura
prima e quella dopo una regola, fatte nello stesso giorno, restano tutte e due e si confrontano: la prova con gli
errori inseriti e' una delle due prove, con il banco, dopo le quali una regola si tiene (METODO X3).

Questa forma serve a esplorare un documento. La prova che conta per una versione e' quella con l'insieme fisso, che
lancia prove_fisse.py con le funzioni di qui: genera() sceglie gli errori una volta, su ogni blocco confrontabile, e
non sui soli blocchi senza punti, perche' l'insieme non deve dipendere dalla verifica che si prova; rifai() rifa' una
voce dell'insieme con il giro senza errore e quello con l'errore, e la classifica: presa (un punto nuovo che copre il
tratto cambiato resta aperto), rimessa dalla regola (i punti nuovi li chiude la regola, e il blocco torna com'era),
passata per buona (il resto: e' cio' che entra nel .md senza che nessuno lo veda). intervallo() da' l'intervallo di
Clopper-Pearson del tasso.
"""

import argparse
import collections
import datetime
import errno
import hashlib
import json
import math
import os
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verifica  # noqa: E402

PROVE_PER_TIPO = 25
# quante voci per tipo e per documento genera l'insieme fisso: con l'insieme fisso il costo e' il tempo di un giro, e
# piu' voci stringono l'intervallo del tasso
PROVE_FISSE_PER_TIPO = 50
# il seme e' un numero qualsiasi, non una data: da lui dipende quali errori si inseriscono, e cambiarlo renderebbe
# le misure non confrontabili con quelle fatte prima
SEME = 20261114
from luoghi import CONTROLLO as CARTELLA_ESITI  # noqa: E402

# zone del blocco dove non si inseriscono errori: indirizzi dei collegamenti, nomi dei comandi LaTeX e i loro \tag{},
# e i segni del titolo («# ») e della citazione («> ») in testa al blocco
# (il \tag{} prima dei comandi: altrimenti «\tag» lo prende l'alternativa dei comandi, e «{3}» resta scoperto)
PROTETTO = re.compile(r"\]\((?:[^()\s]|\([^()\s]*\))*\)|\\tag\{[^}]*\}|\\[A-Za-z]+|^#{1,6} |^> ")


def posizioni_libere(t: str) -> list[bool]:
    libero = [True] * len(t)
    for m in PROTETTO.finditer(t):
        for k in range(m.start(), m.end()):
            libero[k] = False
    return libero


def scegli(rnd, t: str, cond) -> int | None:
    lib = posizioni_libere(t)
    cand = [k for k, c in enumerate(t) if lib[k] and cond(t, k)]
    return rnd.choice(cand) if cand else None


# ---------------------------------------------------------------- gli errori

def cifra_cambiata(rnd, t, tipo):
    k = scegli(rnd, t, lambda s, k: s[k].isdigit())
    if k is None:
        return None
    nuova = rnd.choice([d for d in "0123456789" if d != t[k]])
    return t[:k] + nuova + t[k + 1:], f"cifra {t[k]} -> {nuova}"


def lettera_cambiata(rnd, t, tipo):
    k = scegli(rnd, t, lambda s, k: s[k].isalpha() and s[k].isascii())
    if k is None:
        return None
    alfabeto = "abcdefghijklmnopqrstuvwxyz" if t[k].islower() else "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    nuova = rnd.choice([c for c in alfabeto if c != t[k]])
    return t[:k] + nuova + t[k + 1:], f"lettera {t[k]} -> {nuova}"


def maiuscola_minuscola(rnd, t, tipo):
    k = scegli(rnd, t, lambda s, k: s[k].isalpha() and s[k].isascii())
    if k is None:
        return None
    return t[:k] + t[k].swapcase() + t[k + 1:], f"{t[k]} -> {t[k].swapcase()}"


def parola_saltata(rnd, t, tipo):
    if tipo == "formula":
        return None
    lib = posizioni_libere(t)
    parole = [m for m in re.finditer(r"(?<![\\$\w])[A-Za-z]{2,}(?![\w$])", t)
              if all(lib[m.start():m.end()])]
    if not parole:
        return None
    m = rnd.choice(parole)
    dopo = t[m.end():].lstrip(" ")
    if m.start() == 0:
        return dopo, f"tolta la parola '{m.group()}'"
    # davanti a una virgola o a un punto non resta uno spazio: «given in Eq. (5)» diventa «given in. (5)», la forma che
    # la regola fissa dello spazio (METODO X10) darebbe comunque. Con lo spazio la regola lo toglierebbe, la parola
    # resterebbe mancante, e la correzione si conterebbe sbagliata per un errore che ha scritto la prova
    return (t[:m.start()].rstrip(" ") + ("" if dopo[:1] in (",", ".") else " ") + dopo,
            f"tolta la parola '{m.group()}'")


def delta_in_d(rnd, t, tipo):
    cand = [m for m in re.finditer(r"\\Delta(?![A-Za-z])|Δ", t)]
    if not cand:
        return None
    m = rnd.choice(cand)
    return t[:m.start()] + "D" + t[m.end():], "Δ -> D"


def dentro_dollari(s: str, k: int) -> bool:
    return s[:k].count("$") % 2 == 1


def meno_tolto(rnd, t, tipo):
    """Un vero segno meno: nelle formule, oppure − (U+2212), oppure - davanti a una cifra."""
    def vero_meno(s, k):
        if s[k] == "−":
            return True
        if s[k] != "-":
            return False
        if tipo == "formula" or dentro_dollari(s, k):
            return True
        return k + 1 < len(s) and s[k + 1].isdigit() and not (k and s[k - 1].isalnum())
    k = scegli(rnd, t, vero_meno)
    if k is None:
        return None
    return t[:k] + t[k + 1:], f"tolto un segno meno: '{t[max(0, k - 15):k + 15]}'"


def trattino_tolto(rnd, t, tipo):
    """Trattino di una parola composta (hot-wire -> hotwire), fuori dalle formule."""
    k = scegli(rnd, t, lambda s, k: s[k] == "-" and 0 < k < len(s) - 1 and s[k - 1].isalpha()
               and s[k + 1].isalpha() and not dentro_dollari(s, k) and tipo != "formula")
    if k is None:
        return None
    return t[:k] + t[k + 1:], f"tolto un trattino: '{t[max(0, k - 15):k + 15]}'"


def punteggiatura_tolta(rnd, t, tipo):
    """Un punto, una virgola, un punto e virgola o i due punti dopo una parola, fuori dalle formule: «high. Then»
    diventa «high Then». La verifica confronta la punteggiatura del testo, e questo errore la misura."""
    if tipo in ("formula", "tabella"):
        return None
    k = scegli(rnd, t, lambda s, k: s[k] in ".,;:" and 0 < k < len(s) - 1 and s[k - 1].isalpha()
               and s[k + 1] == " " and not dentro_dollari(s, k))
    if k is None:
        return None
    return t[:k] + t[k + 1:], f"tolto un segno di punteggiatura: '{t[max(0, k - 15):k + 15]}'"


PAROLA_DOPO = re.compile(r" [^\W\d_]{2,}")


def chiusure(t: str) -> set[int]:
    """I posti dei «$» che chiudono una formula in linea, presi con l'espressione della verifica (verifica.DOLLARO):
    sono i posti dove la regola generale del segno dopo una formula riconosce una formula che si chiude."""
    return {m.end() - 1 for m in verifica.DOLLARO.finditer(t)}


def segno_tolto_dopo_formula(rnd, t, tipo):
    """Un punto, una virgola, un punto e virgola o i due punti subito dopo il «$» che chiude una formula in linea, e
    seguito da uno spazio e da una parola di almeno due lettere, o in fondo al blocco: «$x$, where» diventa «$x$
    where». E' la forma su cui lavora la regola generale del segno dopo una formula, presa largamente: la regola
    vuole anche altre conferme (la parola in un posto solo della finestra, la parola che finisce), e non propone
    su ogni errore di questo tipo. Quanti ne prende lo dice il rapporto, nella colonna degli errori senza proposta
    della regola; e delle correzioni che scrive misura se rimettono il testo com'era (METODO X4)."""
    if tipo in ("formula", "tabella"):
        return None
    chiuse = chiusure(t)
    k = scegli(rnd, t, lambda s, k: s[k] in ".,;:" and (k - 1) in chiuse
               and (k == len(s) - 1 or PAROLA_DOPO.match(s, k + 1) is not None))
    if k is None:
        return None
    return t[:k] + t[k + 1:], f"tolto un segno dopo una formula: '{t[max(0, k - 15):k + 15]}'"


def spazio_prima_del_segno(rnd, t, tipo):
    """Uno spazio fra il «$» che chiude una formula in linea e la virgola o il punto che lo segue subito, prima di uno
    spazio o in fondo al blocco: «$x$, where» diventa «$x$ , where». E' la forma su cui lavora la regola generale dello
    spazio prima del segno dopo una formula, che toglie lo spazio dove il PDF porta il segno senza; dove il PDF porta
    anche lui lo spazio, o il disegno della pagina non conferma, lo toglie la regola fissa dello spazio prima di una
    virgola o di un punto. Delle correzioni che le due regole scrivono il rapporto misura se rimettono il testo com'era
    (METODO X4), e conta fra gli errori senza proposta della regola quelli che nessuna delle due prende."""
    if tipo in ("formula", "tabella"):
        return None
    chiuse = chiusure(t)
    k = scegli(rnd, t, lambda s, k: s[k] in ".," and (k - 1) in chiuse and (k == len(s) - 1 or s[k + 1] == " "))
    if k is None:
        return None
    return t[:k] + " " + t[k:], f"uno spazio prima di un segno dopo una formula: '{t[max(0, k - 15):k + 15]}'"


def spazio_prima_della_punteggiatura(rnd, t, tipo):
    """Uno spazio fra una parola e la virgola o il punto che la segue, fuori dalle formule e non subito dopo una formula,
    prima di uno spazio o in fondo al blocco: «high, then» diventa «high , then». La punteggiatura della verifica non
    conta gli spazi intorno a un segno, e non lo vede; e' la forma su cui lavora la regola fissa dello spazio prima di
    una virgola o di un punto, che lo toglie anche dove il PDF lo porta. Il rapporto misura se le correzioni della
    regola rimettono il testo com'era (METODO X4). Non dopo un altro punto, dove sarebbero i puntini di sospensione, e
    non in un blocco di formula o di tabella. La forma e' presa largamente: dopo un indirizzo scritto nel testo la regola
    lascia lo spazio, e il rapporto conta l'errore fra quelli senza proposta della regola."""
    if tipo in ("formula", "tabella"):
        return None
    chiuse = chiusure(t)
    k = scegli(rnd, t, lambda s, k: s[k] in ".," and 0 < k and (s[k - 1].isalnum() or s[k - 1] in ")]*")
               and (k - 1) not in chiuse and not dentro_dollari(s, k)
               and (k == len(s) - 1 or s[k + 1] == " "))
    if k is None:
        return None
    return t[:k] + " " + t[k:], f"uno spazio prima di una virgola o di un punto: '{t[max(0, k - 15):k + 15]}'"


def apice_in_pedice(rnd, t, tipo):
    lib = posizioni_libere(t)
    cand = [k for k, c in enumerate(t) if c == "^" and lib[k]]
    if not cand:
        return None
    k = rnd.choice(cand)
    return t[:k] + "_" + t[k + 1:], f"apice -> pedice: '{t[max(0, k - 20):k + 15]}'"


def celle_scambiate(rnd, t, tipo):
    if tipo != "tabella":
        return None
    righe = t.split("\n")
    cand = []
    for r, riga in enumerate(righe):
        if r < 2:
            continue  # intestazione e riga |---|
        celle = riga.split("|")[1:-1]
        coppie = [(i, j) for i in range(len(celle)) for j in range(i + 1, len(celle))
                  if celle[i].strip() != celle[j].strip() and celle[i].strip() and celle[j].strip()]
        cand += [(r, i, j) for i, j in coppie]
    if not cand:
        return None
    r, i, j = rnd.choice(cand)
    celle = righe[r].split("|")
    celle[i + 1], celle[j + 1] = celle[j + 1], celle[i + 1]
    righe[r] = "|".join(celle)
    return "\n".join(righe), f"scambiate le celle {i + 1} e {j + 1} della riga {r - 1}"


def frase_spostata(rnd, t, tipo):
    """Sposta una frase all'interno del blocco (riga fuori ordine)."""
    if tipo == "formula":
        return None
    frasi = re.split(r"(?<=[.;:]) (?=[A-Z])", t)
    if len(frasi) < 3:
        return None
    i = rnd.randrange(len(frasi))
    f = frasi.pop(i)
    j = rnd.choice([x for x in range(len(frasi) + 1) if x != i])
    frasi.insert(j, f)
    nuovo = " ".join(frasi)
    return (nuovo, f"spostata la frase {i + 1} in posizione {j + 1}") if nuovo != t else None


GRECHE_LATINE = {"ν": "v", "α": "a", "ρ": "p", "χ": "x", "ο": "o"}
GRECHE_LATEX = re.compile(r"\\(nu|alpha|rho|chi)(?![A-Za-z])")
LATINE_DEI_COMANDI = {"nu": "v", "alpha": "a", "rho": "p", "chi": "x"}


def greca_latina(rnd, t, tipo):
    """Una lettera greca diventata la latina che le somiglia: «ν» in «v», «α» in «a», «ρ» in «p», «χ» in «x», «ο» in
    «o», scritte come carattere o come comando LaTeX (\\nu, \\alpha, \\rho, \\chi), che si sostituisce intero, come
    fa «Δ diventato D». Le due lettere si disegnano quasi uguali, e la lettura le confonde."""
    lib = posizioni_libere(t)
    cand = [(k, k + 1, GRECHE_LATINE[c]) for k, c in enumerate(t) if c in GRECHE_LATINE and lib[k]]
    cand += [(m.start(), m.end(), LATINE_DEI_COMANDI[m.group(1)]) for m in GRECHE_LATEX.finditer(t)]
    if not cand:
        return None
    a, b, latina = rnd.choice(cand)
    return t[:a] + latina + t[b:], f"{t[a:b]} -> {latina}"


PAROLA = re.compile(r"[^\W\d_]+")


def virgola_spostata(rnd, t, tipo):
    """La virgola spostata di una parola, avanti o indietro: «high, then go» diventa «high then, go», e «a high, then»
    diventa «a, high then». La virgola sta dopo una lettera e prima di uno spazio, fuori dalle formule; non in un
    blocco di formula o di tabella. Il segno c'e' ancora, in un altro posto: e' l'errore che un confronto dei soli
    segni non vede."""
    if tipo in ("formula", "tabella"):
        return None
    lib = posizioni_libere(t)
    cand = []
    for k, c in enumerate(t):
        if c != "," or not lib[k] or k == 0 or not t[k - 1].isalpha() or dentro_dollari(t, k):
            continue
        if t[k + 1:k + 2] == " ":
            m = PAROLA.match(t, k + 2)
            if m and t[m.end():m.end() + 1] in ("", " ") and all(lib[m.start():m.end()]):
                cand.append((t[:k] + t[k + 1:m.end()] + "," + t[m.end():], "avanti"))
        j = k
        while j > 0 and t[j - 1].isalpha():
            j -= 1
        if j >= 2 and t[j - 1] == " " and t[j - 2].isalpha() and all(lib[j - 1:k]):
            cand.append((t[:j - 1] + "," + t[j - 1:k] + t[k + 1:], "indietro"))
    if not cand:
        return None
    nuovo, verso = rnd.choice(cand)
    return nuovo, f"virgola spostata di una parola {verso}"


def parole_attaccate(rnd, t, tipo):
    """Lo spazio tolto fra due parole: «the rate» diventa «therate». Fuori dalle formule e non in un blocco di
    formula; anche nelle tabelle, dove la lettura attacca le parole di una cella."""
    if tipo == "formula":
        return None
    k = scegli(rnd, t, lambda s, k: s[k] == " " and 0 < k < len(s) - 1 and s[k - 1].isalpha() and s[k + 1].isalpha()
               and not dentro_dollari(s, k))
    if k is None:
        return None
    return t[:k] + t[k + 1:], f"parole attaccate: '{t[max(0, k - 15):k + 15]}'"


PUNTI_ALTI = {"·": "⋅", "⋅": "·"}


def punto_alto(rnd, t, tipo):
    """Il punto alto «·» (U+00B7) diventato l'operatore «⋅» (U+22C5), o il contrario: si disegnano uguali, e sono due
    caratteri diversi."""
    k = scegli(rnd, t, lambda s, k: s[k] in PUNTI_ALTI)
    if k is None:
        return None
    nuovo = PUNTI_ALTI[t[k]]
    return t[:k] + nuovo + t[k + 1:], f"{t[k]} -> {nuovo} (U+{ord(t[k]):04X} -> U+{ord(nuovo):04X})"


# ---- errori nella lettura della tabella (l'HTML di MinerU): il .md si rigenera da quella lettura,
# come farebbe pdf2md, quindi il .md resta coerente con la lettura sbagliata

CELLA = re.compile(r"(<t[dh][^>]*>)(.*?)(</t[dh]>)", re.S)


def con_correzioni(md_nuovo: str, md_grezzo: str, md_originale: str, correzioni: list[dict]) -> str:
    """Il blocco rigenerato dalla lettura sbagliata con le correzioni confermate che pdf2md ha applicato a quel blocco:
    quelle il cui «prima» sta una volta nel blocco rigenerato dalla lettura giusta, e il cui «dopo» sta nel .md che
    porta il «prima» meno volte (li' pdf2md l'ha sostituito). Senza,
    il .md rigenerato differirebbe dall'attesa della verifica, che le applica, per ogni errore inserito."""
    for c in correzioni:
        if (md_grezzo.count(c["prima"]) == 1 and c["dopo"] in md_originale and md_nuovo.count(c["prima"]) == 1
                and md_originale.count(c["prima"]) < md_grezzo.count(c["prima"])):
            md_nuovo = md_nuovo.replace(c["prima"], c["dopo"])
    return md_nuovo


def celle_forti(h: str):
    return [m for m in CELLA.finditer(h) if re.search(r"[A-Za-z0-9]", re.sub(r"<[^>]+>", "", m.group(2)))]


def in_entita(h: str) -> set[int]:
    """Posizioni dentro i codici HTML come &#x27; (una cifra li' non e' una cifra del testo)."""
    return {k for m in re.finditer(r"&#?\w+;", h) for k in range(m.start(), m.end())}


def html_celle_scambiate(rnd, h):
    celle = celle_forti(h)
    coppie = [(a, b) for i, a in enumerate(celle) for b in celle[i + 1:]
              if re.sub(r"\s", "", a.group(2)) != re.sub(r"\s", "", b.group(2))]
    if not coppie:
        return None
    a, b = rnd.choice(coppie)
    nuovo = h[:a.start(2)] + b.group(2) + h[a.end(2):b.start(2)] + a.group(2) + h[b.end(2):]
    return nuovo, f"scambiate due celle: '{a.group(2)[:20]}' e '{b.group(2)[:20]}'"


def html_cifre_invertite(rnd, h):
    cand = []
    ent = in_entita(h)
    for m in celle_forti(h):
        if "<eq>" in m.group(2):
            continue
        for k in range(m.start(2), m.end(2) - 1):
            if h[k].isdigit() and h[k + 1].isdigit() and h[k] != h[k + 1] and k not in ent:
                cand.append(k)
    if not cand:
        return None
    k = rnd.choice(cand)
    return h[:k] + h[k + 1] + h[k] + h[k + 2:], f"invertite due cifre: {h[k]}{h[k + 1]} -> {h[k + 1]}{h[k]}"


def html_cifra_cambiata(rnd, h):
    ent = in_entita(h)
    cand = [k for m in celle_forti(h) for k in range(m.start(2), m.end(2)) if h[k].isdigit() and k not in ent]
    if not cand:
        return None
    k = rnd.choice(cand)
    nuova = rnd.choice([d for d in "0123456789" if d != h[k]])
    return h[:k] + nuova + h[k + 1:], f"cifra {h[k]} -> {nuova} nella lettura della tabella"


TIPI_TABELLA = {
    "tabella letta: celle scambiate": html_celle_scambiate,
    "tabella letta: cifre invertite in una cella": html_cifre_invertite,
    "tabella letta: cifra cambiata": html_cifra_cambiata,
}

TIPI = {
    "cifra cambiata": cifra_cambiata,
    "lettera cambiata": lettera_cambiata,
    "maiuscola/minuscola": maiuscola_minuscola,
    "parola saltata": parola_saltata,
    "frase fuori ordine": frase_spostata,
    "Δ diventato D": delta_in_d,
    "segno meno tolto": meno_tolto,
    "trattino tolto": trattino_tolto,
    "apice diventato pedice": apice_in_pedice,
    "celle scambiate": celle_scambiate,
    "punteggiatura tolta": punteggiatura_tolta,
    "segno tolto dopo una formula": segno_tolto_dopo_formula,
    "spazio prima di un segno dopo una formula": spazio_prima_del_segno,
    "spazio prima di una virgola o di un punto": spazio_prima_della_punteggiatura,
    "greca diventata latina": greca_latina,
    "virgola spostata di una parola": virgola_spostata,
    "parole attaccate": parole_attaccate,
    "punto alto · diventato ⋅": punto_alto,
}
# i tipi di CON_SEME_PROPRIO prendono gli errori da un generatore loro: il generatore comune, da cui dipendono gli
# errori degli altri tipi e delle tabelle, resta lo stesso con o senza di loro. Gli errori restano gli stessi finche'
# restano gli stessi i blocchi senza punti: una regola della verifica che apre punti nuovi cambia quei blocchi, e con
# loro i posti degli errori, e due misure si confrontano sapendolo
CON_SEME_PROPRIO = {"punteggiatura tolta", "segno tolto dopo una formula", "spazio prima di un segno dopo una formula",
                    "spazio prima di una virgola o di un punto", "greca diventata latina",
                    "virgola spostata di una parola", "parole attaccate", "punto alto · diventato ⋅"}
CONFRONTABILI = {"testo", "titolo", "didascalia", "nota", "rif", "codice", "formula", "tabella"}


# l'origine delle proposte della regola generale: i programmi di prima della regola non hanno l'attributo, e la prova
# gira anche con loro, per la misura di prima
ORIGINE_REGOLA = getattr(verifica.Verifica, "ORIGINE_REGOLA", "regola")


def correzioni_della_regola(punti: list[dict], blocco: str, originale: str) -> tuple[int, list[str]]:
    """Le proposte della regola generale nei punti del blocco con l'errore: quante, applicate al blocco al loro
    posto, rimettono il testo di prima, e le altre, con il tratto che darebbero. Una correzione che entra da sola
    deve rimettere esattamente il testo giusto: ogni altra e' un errore della regola. Il criterio e' severo anche
    quando l'errore inserito ha cambiato il blocco altrove (una frase spostata): una correzione giusta per il suo
    tratto lascia il blocco diverso e si conta sbagliata. E' il verso prudente, quello che non fa uscire l'errore
    della regola piu' basso del vero; l'elenco delle sbagliate, con il loro tratto, dice quali sono."""
    giuste, sbagliate = 0, []
    for p in punti:
        prop = p.get("proposta") or {}
        if prop.get("origine") != ORIGINE_REGOLA:
            continue
        a, b = p.get("posto_md") or (None, None)
        if a is None or blocco[a:b] != prop["prima"]:
            sbagliate.append(f"il prima {prop['prima']!r} non sta al suo posto")
            continue
        dopo = blocco[:a] + prop["dopo"] + blocco[b:]
        if dopo == originale:
            giuste += 1
        else:
            # il tratto della correzione con un po' di testo intorno: il blocco intero puo' essere lungo, e la
            # correzione stare oltre l'inizio
            sbagliate.append(dopo[max(0, a - 40):a + len(prop["dopo"]) + 40])
    return giuste, sbagliate


# ---------------------------------------------------------------- l'insieme fisso (prove_fisse.py)

# i quattro esiti di una voce dell'insieme fisso
PRESO, RIMESSO, PASSATO, NON_APPLICABILE = "preso", "rimesso dalla regola", "passato per buono", "non applicabile"
# il tipo di punto che la regola della «l» dentro un numero chiude senza cambiare il testo: i programmi che non lo
# hanno non lo chiudono
REFUSO_L = getattr(verifica.Verifica, "REFUSO_L", None)


def impronta(testo: str) -> str:
    return hashlib.sha256(testo.encode("utf-8")).hexdigest()


def modifica_di(prima: str, dopo: str) -> list:
    """Il tratto che cambia da prima a dopo, come [inizio, fine, sostituzione] su prima: tolti il principio e la coda
    comuni, resta il tratto piu' corto che li distingue."""
    a, n = 0, min(len(prima), len(dopo))
    while a < n and prima[a] == dopo[a]:
        a += 1
    z = 0
    while z < n - a and prima[len(prima) - 1 - z] == dopo[len(dopo) - 1 - z]:
        z += 1
    return [a, len(prima) - z, dopo[a:len(dopo) - z]]


def applica(testo: str, modifica: list) -> str:
    a, b, sostituzione = modifica
    return testo[:a] + sostituzione + testo[b:]


def id_voce(documento: str, sezione: str | None, impronta_blocco: str, tipo: str, modifica: list) -> str:
    """L'identificativo di una voce: lo stesso finche' restano il documento, il blocco, il tipo e la modifica, cosi'
    una voce si confronta con se stessa da una versione all'altra."""
    base = json.dumps([documento, sezione, impronta_blocco, tipo, modifica], ensure_ascii=False)
    return hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]


def genera(v, documento: str, sezione: str | None, per_tipo: int = PROVE_FISSE_PER_TIPO,
           tipi_presenti=frozenset()) -> list[dict]:
    """Le voci dell'insieme fisso di un documento: per ogni tipo d'errore che non e' fra tipi_presenti, fino a per_tipo
    errori, ognuno in un blocco confrontabile scelto con un seme del tipo. I blocchi sono tutti quelli che la verifica
    controlla in un gruppo, non i soli senza punti: quali siano non deve dipendere dalla verifica che si prova, e il
    punto che c'era gia' lo toglie il giro senza errore di rifai(). Ogni tipo ha il suo seme, cosi' un tipo nuovo
    aggiunge voci senza cambiare quelle degli altri. Una voce porta la modifica come [inizio, fine, sostituzione] sul
    testo del blocco, o sull'HTML della lettura per gli errori della tabella, con l'impronta di quel testo."""
    v.prepara()
    gruppo_di = {k: n for n, g in enumerate(v.gruppi) for k in g["md"]}
    blocchi = [k for k, e in enumerate(v.elementi) if e["tipo"] in CONFRONTABILI and k in gruppo_di]
    voci, viste = [], set()

    def aggiungi(tipo, k, modifica, descrizione, testo, **altro) -> bool:
        i = id_voce(documento, sezione, impronta(testo), tipo, modifica)
        if i in viste:   # lo stesso errore nello stesso testo, in un blocco uguale: una voce sola
            return False
        viste.add(i)
        voci.append({"id": i, "documento": documento, "sezione": sezione, "tipo": tipo, "blocco": k,
                     "riga": v.riga[k], "tipo_blocco": v.elementi[k]["tipo"], "blocco_sha256": impronta(v.md[k]),
                     "modifica": modifica, "descrizione": descrizione, **altro})
        return True

    for nome_tipo, f in TIPI.items():
        if nome_tipo in tipi_presenti:
            continue
        caso = random.Random(f"{SEME}-{documento}-{sezione}-{nome_tipo}")
        ordine = blocchi[:]
        caso.shuffle(ordine)
        fatte = 0
        for k in ordine:
            if fatte >= per_tipo:
                break
            r = f(caso, v.md[k], v.elementi[k]["tipo"])
            if r is None or r[0] == v.md[k]:
                continue
            fatte += aggiungi(nome_tipo, k, modifica_di(v.md[k], r[0]), r[1], v.md[k])
    tabelle = [k for k in blocchi if v.elementi[k]["tipo"] == "tabella"]
    for nome_tipo, f in TIPI_TABELLA.items():
        if nome_tipo in tipi_presenti or not tabelle:
            continue
        caso = random.Random(f"{SEME}-{documento}-{sezione}-{nome_tipo}")
        fatte = 0
        # le tabelle sono poche: si sceglie con ripetizione, e un tetto ai tentativi ferma la ricerca dove gli errori
        # possibili sono meno di per_tipo
        for _ in range(4 * per_tipo):
            if fatte >= per_tipo:
                break
            k = caso.choice(tabelle)
            zona = list(v.gruppi[gruppo_di[k]]["zone"][0])
            h0 = v.foglie_pg[zona[0]][(zona[1], zona[2])]["blocco"].get("content", "")
            r = f(caso, h0) if isinstance(h0, str) else None
            if r is None or r[0] == h0:
                continue
            fatte += aggiungi(nome_tipo, k, modifica_di(h0, r[0]), r[1], h0, zona=zona, html_sha256=impronta(h0))
    return voci


def distanza(a: str, b: str) -> int:
    """La distanza di Levenshtein: quante lettere tolte, aggiunte o cambiate portano da a a b."""
    if len(a) < len(b):
        a, b = b, a
    riga = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        nuova = [i]
        for j, cb in enumerate(b, 1):
            nuova.append(min(riga[j] + 1, nuova[j - 1] + 1, riga[j - 1] + (ca != cb)))
        riga = nuova
    return riga[-1]


def sulla_strada(errato: str, corretto: str, originale: str) -> bool:
    """Una correzione e' giusta se sta sulla strada dall'errore all'originale: la distanza dall'errore alla correzione
    piu' quella dalla correzione all'originale e' la distanza dall'errore all'originale. Rimette una parte dell'errore
    senza aggiungerne un altro. Le distanze si contano sul tratto che i tre testi non hanno in comune, che le lascia
    uguali e costa meno."""
    n = min(len(errato), len(corretto), len(originale))
    a = 0
    while a < n and errato[a] == corretto[a] == originale[a]:
        a += 1
    z = 0
    while z < n - a and errato[-1 - z] == corretto[-1 - z] == originale[-1 - z]:
        z += 1
    e, c, o = (x[a:len(x) - z] for x in (errato, corretto, originale))
    return distanza(e, c) + distanza(c, o) == distanza(e, o)


def _chiave_punto(p: dict) -> tuple:
    """Un punto riconosciuto fra due giri: il tipo, la pagina e i due testi, con gli spazi ridotti. Non la nota, che
    porta numeri del confronto, e non il posto, che l'errore sposta."""
    return (p.get("tipo"), p.get("pagina"), re.sub(r"\s+", " ", p.get("pdf") or ""),
            re.sub(r"\s+", " ", p.get("md") or ""))


def copre(p: dict, testo: str, tratto: tuple[int, int]) -> bool:
    """Se il punto sta sul tratto cambiato del blocco: con il suo posto nel .md, quando la proposta lo porta, altrimenti
    con il suo testo del .md, cercato nel blocco. Un punto che non si ritrova nel blocco non copre: e' il verso
    prudente, che non conta presa una voce che il punto forse non riguarda."""
    s, e = tratto
    posto = p.get("posto_md")
    if posto:
        return posto[0] <= e and posto[1] >= s
    pezzo = p.get("md") or ""
    i = testo.find(pezzo) if pezzo else -1
    while i >= 0:
        if i <= e and i + len(pezzo) >= s:
            return True
        i = testo.find(pezzo, i + 1)
    return False


def simboli_confermati(v) -> set:
    """Le righe della tabella dei simboli che valgono nel documento, confermate da una persona: una proposta che viene
    solo da loro la verifica la fa correzione da sola, a nome della tabella. E' il criterio con cui la verifica le
    sceglie quando scrive le correzioni (Verifica.correzioni), scritto qui perche' la verifica non lo espone."""
    righe = getattr(v, "righe_simboli", None) or {}
    qui = (getattr(v, "suffisso", "") or "")[1:] or "-"
    return {f"{r['font']} {r['codice']}" for r in righe.values()
            if verifica.valore_qui(r, qui) is not None
            and (verifica.conferma_simbolo(r) in ("si", "valore") or verifica.simbolo_del_capitolo(r, qui))}


def corregge_da_sola(p: dict, confermate=frozenset()) -> bool:
    """Una proposta che entra nel .md senza una persona: della regola generale o fissa, o della tabella dei simboli
    con tutte le sue righe confermate."""
    prop = p.get("proposta") or {}
    return prop.get("origine") == ORIGINE_REGOLA or (prop.get("origine") == "simboli" and bool(prop.get("righe_simboli"))
                                                     and all(x in confermate for x in prop["righe_simboli"]))


def della_regola(p: dict, confermate=frozenset()) -> bool:
    """Un punto che si chiude da solo: una proposta che corregge da sola (corregge_da_sola), o il refuso della «l»,
    che la regola chiude senza cambiare il testo."""
    return corregge_da_sola(p, confermate) or (REFUSO_L is not None and p.get("tipo") == REFUSO_L)


def classifica(id_: str, con: list[dict], senza: list[dict], errato: str, originale: str,
               confermate=frozenset()) -> dict:
    """L'esito di una voce dai punti del blocco nei due giri. Nuovi sono i punti del giro con l'errore che il giro senza
    non ha. La voce e' presa se un punto nuovo che copre il tratto cambiato resta aperto (va ai giudici o alla persona);
    rimessa dalla regola se i punti nuovi che lo coprono li chiude tutti la regola, e le correzioni della regola
    applicate rimettono il blocco com'era; passata per buona altrimenti. Ogni correzione della regola, anche in una voce
    presa, si giudica da se': giusta se sta sulla strada verso l'originale (sulla_strada), sbagliata se no o se il suo
    prima non sta al suo posto. Una sbagliata e' un testo errato che entra da solo. Della regola, qui, e' ogni proposta
    che entra da sola: anche quella della tabella dei simboli con le righe confermate (confermate)."""
    restano = collections.Counter(_chiave_punto(p) for p in senza)
    nuovi = []
    for p in con:
        c = _chiave_punto(p)
        if restano[c]:
            restano[c] -= 1
        else:
            nuovi.append(p)
    a, _, sostituzione = modifica_di(originale, errato)
    tratto = (a, a + len(sostituzione))
    coprono = [p for p in nuovi if copre(p, errato, tratto)]
    correzioni, posti = [], []
    for p in nuovi:
        prop = p.get("proposta") or {}
        if not corregge_da_sola(p, confermate):
            continue
        x, y = p.get("posto_md") or (None, None)
        if x is None or errato[x:y] != prop.get("prima"):
            correzioni.append({"giusta": False, "chiave": [None, None, prop.get("dopo")],
                               "darebbe": f"il prima {prop.get('prima')!r} non sta al suo posto"})
            continue
        dopo = errato[:x] + prop["dopo"] + errato[y:]
        posti.append((x, y, prop["dopo"]))
        correzioni.append({"giusta": sulla_strada(errato, dopo, originale), "chiave": [x, y, prop["dopo"]],
                           "darebbe": dopo[max(0, x - 40):x + len(prop["dopo"]) + 40]})
    if any(not della_regola(p, confermate) for p in coprono):
        esito = PRESO
    elif coprono and len(posti) == sum(1 for p in nuovi if corregge_da_sola(p, confermate)):
        # tutte le correzioni della regola, da destra a sinistra perche' i posti restino validi; due che si
        # sovrappongono non si applicano tutte e due, e il blocco non torna com'era
        corretto, limite = errato, len(errato) + 1
        for x, y, d in sorted(posti, reverse=True):
            if y > limite:
                corretto = None
                break
            corretto, limite = corretto[:x] + d + corretto[y:], x
        esito = RIMESSO if corretto == originale else PASSATO
    else:
        esito = PASSATO
    return {"id": id_, "esito": esito, "nuovi": len(nuovi), "fuori": len(nuovi) - len(coprono),
            "correzioni": correzioni}


def punti_del_blocco(v, originale: list[str], k: int, testo: str | None) -> list[dict]:
    """I punti che la verifica apre nel blocco k, con il blocco com'e' (testo None) o con il testo dato."""
    v.md = list(originale)
    if testo is not None:
        v.md[k] = testo
    v.punti = []
    try:
        v.esegui(solo_blocchi={k})
        return [p for p in v.punti if p.get("blocco_md") == k]
    finally:
        v.md = list(originale)


def rifai(v, voce: dict, originale: list[str], senza_errore: dict | None = None) -> dict:
    """Rifa' una voce dell'insieme sul .md com'e' (originale, i blocchi): il giro senza errore e quello con l'errore,
    poi classifica(). Una voce il cui blocco, o l'HTML della sua tabella, non ha piu' l'impronta registrata e' non
    applicabile: non si sostituisce, e il rapporto la conta. Il blocco si cerca al suo posto, poi per impronta fra tutti:
    un .md rinnovato con un blocco in piu' o in meno prima di lui lo sposta. senza_errore tiene i punti del giro senza
    errore per blocco, che sono gli stessi per tutte le voci del blocco, e le impronte dei blocchi."""
    cache = senza_errore if senza_errore is not None else {}
    k = voce["blocco"]
    if not (0 <= k < len(originale)) or impronta(originale[k]) != voce["blocco_sha256"]:
        # il blocco si cerca per impronta: un blocco aggiunto o tolto prima, in un .md rinnovato, sposta gli indici di
        # tutti quelli dopo; fra piu' blocchi uguali vale il piu' vicino al posto registrato
        if "impronte" not in cache:
            cache["impronte"] = [impronta(b) for b in originale]
        uguali = [j for j, h in enumerate(cache["impronte"]) if h == voce["blocco_sha256"]]
        if not uguali:
            return {"id": voce["id"], "esito": NON_APPLICABILE, "perche": "nessun blocco ha piu' l'impronta registrata"}
        k = min(uguali, key=lambda j: (abs(j - voce["blocco"]), j))
    blocco = h0 = None
    if "zona" in voce:
        p, i, s = voce["zona"]
        v.prepara()
        foglia = v.foglie_pg.get(p, {}).get((i, s))
        blocco = foglia["blocco"] if foglia else None
        h0 = blocco.get("content") if blocco else None
        if not isinstance(h0, str) or impronta(h0) != voce["html_sha256"]:
            return {"id": voce["id"], "esito": NON_APPLICABILE,
                    "perche": "la lettura della tabella non ha piu' l'impronta registrata"}
        h1 = applica(h0, voce["modifica"])
        errato = con_correzioni(verifica.pdf2md.tabella_md(h1), verifica.pdf2md.tabella_md(h0), originale[k],
                                v.correzioni_applicate())
    else:
        errato = applica(originale[k], voce["modifica"])
    if errato == originale[k]:
        return {"id": voce["id"], "esito": NON_APPLICABILE, "perche": "l'errore non cambia il .md"}
    if k not in cache:
        cache[k] = punti_del_blocco(v, originale, k, None)
    if blocco is not None:
        blocco["content"] = h1
    try:
        con = punti_del_blocco(v, originale, k, errato)
    finally:
        if blocco is not None:
            blocco["content"] = h0
    if "simboli" not in cache:
        cache["simboli"] = simboli_confermati(v)
    esito = classifica(voce["id"], con, cache[k], errato, originale[k], cache["simboli"])
    if k != voce["blocco"]:
        esito["blocco_oggi"] = k
    return esito


def intervallo(k: int, n: int, livello: float = 0.95) -> tuple[float, float]:
    """L'intervallo di Clopper-Pearson del tasso k/n: esatto, dalla binomiale, senza approssimazioni che con pochi casi
    o con zero casi danno un intervallo troppo stretto. Con 0 casi su n il limite alto e' 1 - (0,025)^(1/n)."""
    if n <= 0:
        return 0.0, 1.0
    alfa = (1 - livello) / 2

    def fino_a(j: int, p: float) -> float:   # la probabilita' di al piu' j casi su n
        if j < 0:
            return 0.0
        if j >= n or p <= 0:
            return 1.0
        if p >= 1:
            return 0.0
        lp, lq = math.log(p), math.log1p(-p)
        return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                                     + i * lp + (n - i) * lq) for i in range(j + 1)))

    def radice(f) -> float:   # f cresce con p: il p dove passa per zero, per bisezione
        basso, alto = 0.0, 1.0
        for _ in range(60):
            mezzo = (basso + alto) / 2
            basso, alto = (mezzo, alto) if f(mezzo) < 0 else (basso, mezzo)
        return (basso + alto) / 2

    sotto = 0.0 if k <= 0 else radice(lambda p: (1 - fino_a(k - 1, p)) - alfa)
    sopra = 1.0 if k >= n else radice(lambda p: alfa - fino_a(k, p))
    return sotto, sopra


def tassi(voci: list[dict], esiti: dict[str, dict], chiave=lambda voce: voce["tipo"]) -> dict:
    """I conteggi per gruppo di voci (il tipo, se non si dice altro): applicabili, prese, rimesse, passate, il tasso
    delle passate per buone con il suo intervallo, e le correzioni della regola, giuste e sbagliate, con l'intervallo
    del tasso d'errore della regola (METODO X4)."""
    conti = collections.defaultdict(lambda: collections.Counter())
    for voce in voci:
        e = esiti.get(voce["id"])
        if e is None:
            continue
        c = conti[chiave(voce)]
        c[e["esito"]] += 1
        for corr in e.get("correzioni", []):
            c["giuste" if corr["giusta"] else "sbagliate"] += 1
    fuori = {}
    for g, c in conti.items():
        n = c[PRESO] + c[RIMESSO] + c[PASSATO]
        r = c["giuste"] + c["sbagliate"]
        fuori[g] = {"applicabili": n, "presi": c[PRESO], "rimessi": c[RIMESSO], "passati": c[PASSATO],
                    "non_applicabili": c[NON_APPLICABILE], "tasso": c[PASSATO] / n if n else None,
                    "intervallo": list(intervallo(c[PASSATO], n)) if n else None,
                    "regola_giuste": c["giuste"], "regola_sbagliate": c["sbagliate"],
                    "regola_tasso": c["sbagliate"] / r if r else None,
                    "regola_intervallo": list(intervallo(c["sbagliate"], r)) if r else None}
    return fuori


def prova(pdf: Path, nome: str | None, prove: int) -> dict:
    v = verifica.Verifica(pdf, nome)
    v.esegui()
    originale = list(v.md)
    applicate = v.correzioni_applicate()   # le correzioni confermate che pdf2md ha applicato al .md
    con_punti = {p["blocco_md"] for p in v.punti if p["blocco_md"] is not None}
    # un gruppo con punti va escluso tutto: i blocchi dello stesso gruppo si controllano insieme
    gruppo_di = {k: n for n, g in enumerate(v.gruppi) for k in g["md"]}
    gruppi_con_punti = {gruppo_di[k] for k in con_punti if k in gruppo_di}
    liberi = [k for k, e in enumerate(v.elementi)
              if e["tipo"] in CONFRONTABILI and k in gruppo_di and gruppo_di[k] not in gruppi_con_punti]
    rnd = random.Random(f"{SEME}-{pdf.parent.name}-{nome}")
    esito = {}
    for nome_tipo, f in TIPI.items():
        trovati, provati, mancati = 0, 0, []
        regola_giuste, regola_sbagliate, regola_senza = 0, [], 0
        blocchi = liberi[:]
        caso = random.Random(f"{SEME}-{pdf.parent.name}-{nome}-{nome_tipo}") if nome_tipo in CON_SEME_PROPRIO else rnd
        caso.shuffle(blocchi)
        for k in blocchi:
            if provati >= prove:
                break
            r = f(caso, originale[k], v.elementi[k]["tipo"])
            if r is None or r[0] == originale[k]:
                continue
            nuovo, descr = r
            v.md = list(originale)
            v.md[k] = nuovo
            v.punti = []
            v.esegui(solo_blocchi={k})
            provati += 1
            if v.punti:
                trovati += 1
            else:
                mancati.append({"riga": v.riga[k], "tipo_blocco": v.elementi[k]["tipo"], "errore": descr,
                                "prima": originale[k][:160], "dopo": nuovo[:160]})
            # la verifica controlla il gruppo intero del blocco: le proposte degli altri blocchi non c'entrano, e il loro
            # posto non vale per questo testo
            g, sb = correzioni_della_regola([p for p in v.punti if p.get("blocco_md") == k], nuovo, originale[k])
            regola_giuste += g
            regola_sbagliate += [{"riga": v.riga[k], "errore": descr, "darebbe": x} for x in sb]
            regola_senza += 0 if g or sb else 1
        esito[nome_tipo] = {"provati": provati, "trovati": trovati, "mancati": mancati,
                            "regola_giuste": regola_giuste, "regola_sbagliate": regola_sbagliate,
                            "regola_senza": regola_senza}
    v.md = list(originale)

    # errori nella lettura delle tabelle
    tabelle = [k for k in liberi if v.elementi[k]["tipo"] == "tabella"]
    for nome_tipo, f in TIPI_TABELLA.items():
        trovati, provati, mancati = 0, 0, []
        for giro in range(prove):
            if not tabelle:
                break
            k = rnd.choice(tabelle)
            g = v.gruppi[gruppo_di[k]]
            p, i, s = g["zone"][0]
            blocco = v.foglie_pg[p][(i, s)]["blocco"]
            h0 = blocco.get("content", "")
            r = f(rnd, h0) if isinstance(h0, str) else None
            if r is None:
                continue
            blocco["content"] = r[0]
            v.md = list(originale)
            v.md[k] = con_correzioni(verifica.pdf2md.tabella_md(r[0]), verifica.pdf2md.tabella_md(h0), originale[k],
                                     applicate)
            v.punti = []
            v.esegui(solo_blocchi={k})
            blocco["content"] = h0
            provati += 1
            if v.punti:
                trovati += 1
            else:
                mancati.append({"riga": v.riga[k], "tipo_blocco": "tabella", "errore": r[1], "prima": "", "dopo": ""})
        esito[nome_tipo] = {"provati": provati, "trovati": trovati, "mancati": mancati}
    v.md = originale
    return {"documento": pdf.parent.name, "file": v.mappa["file"], "blocchi_liberi": len(liberi), "esito": esito}


def documento_e_nome(x: str) -> tuple[Path, str | None]:
    """«<file.pdf>[:capitolo]»: il PDF e il nome del capitolo, con l'estensione in maiuscolo o in minuscolo, come la
    notte e il banco riconoscono un PDF su ogni macchina."""
    m = re.fullmatch(r"(.*\.pdf):(.+)", x, re.I | re.S)
    return (Path(m.group(1)).resolve(), m.group(2)) if m else (Path(x).resolve(), None)


def stampa(testo: str):
    """Stampa la testa del rapporto. Chi legge l'uscita puo' tagliarla («| head», «| Select-Object -First»): il tubo si
    chiude, e la scrittura cade con BrokenPipeError, o su Windows con OSError EINVAL, anche solo allo svuotamento del
    buffer all'uscita. Il rapporto intero e' gia' nei file: l'uscita tagliata non e' un errore della prova, e il resto
    va dove non si legge, cosi' l'uscita non porta un errore che non c'e'."""
    try:
        print(testo)
        sys.stdout.flush()
    except OSError as e:
        if not isinstance(e, BrokenPipeError) and e.errno != errno.EINVAL:
            raise
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


def per_cento(k: int, n: int) -> str:
    """Il tasso k/n in percentuale, con l'intervallo di Clopper-Pearson al 95%; un trattino senza casi."""
    if not n:
        return "—"
    basso, alto = intervallo(k, n)
    return f"{100 * k / n:.1f}% ({100 * basso:.1f}–{100 * alto:.1f}%)"


def scrivi(risultati: list[dict]):
    CARTELLA_ESITI.mkdir(parents=True, exist_ok=True)
    oggi = datetime.date.today().isoformat()
    base, k = f"prova-errori-{datetime.datetime.now():%Y-%m-%d-%H%M%S}", 2
    while (CARTELLA_ESITI / f"{base}.md").exists() or (CARTELLA_ESITI / f"{base}.json").exists():
        base, k = f"prova-errori-{datetime.datetime.now():%Y-%m-%d-%H%M%S}-{k}", k + 1
    (CARTELLA_ESITI / f"{base}.json").write_text(
        json.dumps(risultati, ensure_ascii=False, indent=1), encoding="utf-8")
    tot = collections.defaultdict(lambda: [0, 0])
    for r in risultati:
        for t, e in r["esito"].items():
            tot[t][0] += e["trovati"]
            tot[t][1] += e["provati"]
    righe = [f"# Prova con errori inseriti apposta ({oggi})", "",
             "Ogni errore è inserito da solo, in memoria, in un blocco che la verifica considerava a posto.",
             "Il .md vero non viene toccato.", "", "## Totale", "",
             "| Tipo di errore | Trovati | Provati | Sensibilità | Non trovati, con l'intervallo al 95% |",
             "|---|---|---|---|---|"]
    for t in list(TIPI) + list(TIPI_TABELLA):
        f, p = tot[t]
        righe.append(f"| {t} | {f} | {p} | {f'{100 * f / p:.0f}%' if p else '—'} | {per_cento(p - f, p)} |")
    regola = collections.defaultdict(lambda: [0, 0, 0])
    for r in risultati:
        for t, e in r["esito"].items():
            regola[t][0] += e.get("regola_giuste", 0)
            regola[t][1] += len(e.get("regola_sbagliate", []))
            regola[t][2] += e.get("regola_senza", 0)
    righe += ["", "## Le correzioni della regola generale", "",
              "Una correzione che la regola scrive da sola, applicata al blocco con l'errore, deve rimettere il testo "
              "di prima: ogni altra è un errore della regola.", "",
              "| Tipo di errore | Correzioni giuste | Correzioni sbagliate | Errori senza proposta della regola |",
              "|---|---|---|---|"]
    for t in TIPI:
        righe.append(f"| {t} | {regola[t][0]} | {regola[t][1]} | {regola[t][2]} |")
    testa = len(righe)   # il totale e la tabella delle correzioni si stampano; l'elenco e i documenti stanno nel file
    sbagliate = [(t, m) for r in risultati for t, e in r["esito"].items() for m in e.get("regola_sbagliate", [])]
    if sbagliate:
        righe += ["", "Correzioni sbagliate della regola (tutte):", ""]
        for t, m in sbagliate:
            righe.append(f"- {t}, riga {m['riga']}: {m['errore']} -> {m['darebbe']}")
    for r in risultati:
        righe += ["", f"## {r['documento']} — {r['file']}", "",
                  f"Blocchi senza punti, dove si possono inserire errori: {r['blocchi_liberi']}", "",
                  "| Tipo di errore | Trovati | Provati |", "|---|---|---|"]
        for t, e in r["esito"].items():
            righe.append(f"| {t} | {e['trovati']} | {e['provati']} |")
        mancati = [(t, m) for t, e in r["esito"].items() for m in e["mancati"]]
        if mancati:
            righe += ["", "Errori non trovati (primi 15):", ""]
            for t, m in mancati[:15]:
                righe.append(f"- {t}, riga {m['riga']} ({m['tipo_blocco']}): {m['errore']}")
    (CARTELLA_ESITI / f"{base}.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    stampa("\n".join(righe[:testa]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Prova della verifica con errori inseriti apposta")
    ap.add_argument("pdf", nargs="+", help="file PDF; per un capitolo: file.pdf:nome")
    ap.add_argument("--prove", type=int, default=PROVE_PER_TIPO)
    a = ap.parse_args()
    risultati = []
    for x in a.pdf:
        percorso, nome = documento_e_nome(x)
        risultati.append(prova(percorso, nome, a.prove))
    scrivi(risultati)

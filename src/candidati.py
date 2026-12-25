#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""candidati.py - il controllo mirato: i candidati di quattro errori di forma che la verifica non vede, per chi li
confronta con il PDF.

Perche' esiste. La verifica confronta lettere, cifre e punteggiatura con il PDF, ma due forme le lascia passare: la
virgola dove il PDF porta un punto e la frase dopo comincia con la maiuscola, e un paragrafo intero in corsivo dove il
PDF lo porta in tondo. Lo spazio prima di una virgola o di un punto, anche subito dopo una formula in linea, lo toglie
una regola fissa della verifica; dove la regola aspetta - accanto alla proposta di un altro punto, o in un blocco che
la verifica non confronta - resta nel .md. Questo programma cerca le quattro forme nel .md e ne fa
un elenco di candidati: un candidato non e' un errore - un nome proprio dopo una virgola ha la maiuscola, e un
paragrafo in corsivo puo' esserlo anche nel PDF -. Lo lancia la sessione di Claude Code del prodotto quando la
persona fa il controllo mirato, con lo stesso Python delle righe POI di go.py (VerbatiMD/CLAUDE.md, «Una correzione
fuori dal controllo»): la sessione confronta ogni candidato con il PDF, sulla sola pagina che il candidato dice, e la
correzione la fa nella copia del .md, che mostra alla persona con riscrivi.py.

Che cosa cerca, sempre fuori dalle formule ($…$ e $$…$$), dalle tabelle, dai blocchi di codice, dai commenti, dagli
indirizzi dei collegamenti e dagli indirizzi scritti nel testo. Un blocco di codice si riconosce sul file intero, prima
di dividerlo in paragrafi: una riga vuota dentro il recinto non ne fa uscire il resto come testo.
    spazio                uno spazio prima di «,» o «.», nei soli posti dove la regola fissa lo toglie
                          (pdf2md.spazi_prima_del_segno): non il punto di un'ellissi («...», «. . .») ne' quello
                          che apre un numero («.62»), non il segno in testa a una riga o dopo un segno del
                          Markdown in testa, non il punto dopo un numero in testa alla riga, non il segno dopo
                          un indirizzo scritto nel testo;
    spazio_dopo_formula   lo stesso spazio subito dopo il «$» che chiude una formula in linea: e' la forma che la
                          regola generale della verifica (Verifica.spazio_dopo_formula) toglie quando il PDF lo
                          conferma, e la regola fissa (Verifica.spazi_prima_del_segno) quando non lo conferma; qui
                          sta a parte, perche' cio' che resta dice dove le regole non sono arrivate;
    virgola_maiuscola     una virgola seguita da una parola con la maiuscola; non il pronome «I», non una sigla
                          (due maiuscole in testa: «SI», «NASA»), non un'iniziale puntata («T. L.»);
    corsivo               un paragrafo che un solo «*…*» o «_…_» avvolge per intero; non una didascalia, che
                          pdf2md.py scrive in corsivo: quella che comincia con l'etichetta di una figura o di una
                          tabella, quella che segue una figura o un ritaglio, e quella che precede una
                          tabella, anche attraverso le altre righe in corsivo che le stanno accanto.

Ogni candidato porta il tipo, la pagina del PDF - quella del segno <!-- p. N --> che precede il paragrafo: un
paragrafo che continua nella pagina dopo porta la pagina dove comincia -, il punto con un po' di testo intorno e lo
spazio scritto «␣», il paragrafo intero da leggere, con le formule a parole come le mostra revisione.py, e una frase
da cercare nel PDF: parole di testo vicine al punto, senza formule e senza i segni del Markdown, quelle che il PDF
porta uguali. Il numero di riga del .md sta in fondo alla voce, come aiuto: e' la riga del file che il programma ha
letto, e un'altra copia del .md puo' averne un'altra.

L'uscita e' un file Markdown, perche' lo legge una persona o la sessione che le mostra i candidati uno alla volta,
non un programma: sta nella cartella _raw accanto al .md, dove stanno i rapporti della verifica, con il nome
candidati-<nome del .md>.md, e non fra i file del documento. Il conto per tipo si stampa.

Il programma non cambia il .md e non scrive nel registro: un testo entra nel .md solo al «sì» della persona, con
riscrivi.py, e un'uscita che e' il .md stesso si rifiuta, come un'uscita che c'e' gia' e non e' un file di candidati -
l'indice, un'altra sezione, un file di _raw -: il programma riscrive solo cio' che ha scritto lui.
Riconosce le formule con le espressioni di pdf2md.py, che le scrive, e le mette a parole con revisione.py. Non apre il
PDF: dove pypdfium2 non c'e', ne mette al suo posto uno che si ferma se qualcuno lo usa, cosi' verifica.py, che lo
importa, si carica anche con un Python senza MinerU.

Uso:
    python -I candidati.py <file .md> [--uscita <file>]
"""
import argparse
import re
import sys
import types
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

try:
    import pypdfium2  # noqa: F401
except ImportError:
    class _SenzaPdf(types.ModuleType):
        """Il posto di pypdfium2 dove non c'e': questo programma non apre il PDF, e un uso lo dice."""

        def __getattr__(self, nome):
            if nome.startswith("__"):
                raise AttributeError(nome)
            raise RuntimeError("candidati.py non apre il PDF: pypdfium2 non serve e qui non c'e'")

    sys.modules["pypdfium2"] = _SenzaPdf("pypdfium2")
    sys.modules["pypdfium2.raw"] = _SenzaPdf("pypdfium2.raw")
    sys.modules["pypdfium2"].raw = sys.modules["pypdfium2.raw"]

import pdf2md  # noqa: E402
import revisione  # noqa: E402
import verifica  # noqa: E402

TIPI = {
    "spazio": "Spazio prima di una virgola o di un punto",
    "spazio_dopo_formula": "Spazio prima di una virgola o di un punto, subito dopo una formula",
    "virgola_maiuscola": "Virgola seguita da una maiuscola",
    "corsivo": "Paragrafo tutto in corsivo",
}

PAGINA = re.compile(r"<!-- p\. (\d+) -->")
# la riga che apre o chiude un recinto di codice: tre o piu' apici inversi, o tre o piu' tilde
RECINTO = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})")
FORMULA_A_PARTE = re.compile(r"(?<!\\)\$\$.+?(?<!\\)\$\$", re.S)
CODICE_IN_LINEA = re.compile(r"`[^`\n]+`")
COMMENTO = re.compile(r"<!--.*?-->", re.S)
INDIRIZZO = re.compile(r"(?:https?://|ftp://|www\.)\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
SOLO_COLLEGAMENTO = re.compile(r"!?\[[^\]]*\]\([^)]*\)")
ETICHETTA_TABELLA = re.compile(r"\s*Tab(?:le|ella)?\.?\s*\d", re.I)
IN_TESTA = re.compile(r"(?:>[ \t]?)+|[-+][ \t]+|\d+\.[ \t]+")
PAROLA = re.compile(r"[^\W_](?:[\w'’\-]*[^\W_])?")
SPAZIO = "␣"
NASCOSTO = "\x00"   # al posto di cio' che non si guarda: le posizioni restano quelle del paragrafo
SINTASSI = "\x01"   # al posto dei segni di un collegamento: non si guardano, ma il testo intorno continua
PAROLE_DA_CERCARE = 6
TITOLO = "# Candidati del controllo mirato: "   # la prima riga del file dei candidati: da li' lo si riconosce
ATTORNO = 60        # i caratteri di testo mostrati da ogni parte del punto


def recinti(testo: str) -> list[tuple[int, int]]:
    """I tratti del testo dentro un recinto di codice, (inizio, fine), dalla riga che lo apre alla fine di quella che
    lo chiude; un recinto che nessuna riga chiude arriva in fondo. Si chiude con una riga dello stesso segno, lunga
    almeno quanto quella che l'ha aperto, e senza altro."""
    out, aperto, inizio, pos = [], None, 0, 0
    for riga in testo.split("\n"):
        m = RECINTO.match(riga)
        if aperto is None:
            if m:
                aperto, inizio = m.group(1), pos
        elif m and m.group(1)[0] == aperto[0] and len(m.group(1)) >= len(aperto) and riga.strip() == m.group(1):
            out.append((inizio, pos + len(riga)))
            aperto = None
        pos += len(riga) + 1
    if aperto is not None:
        out.append((inizio, len(testo)))
    return out


def blocchi_di(testo: str) -> list[tuple[str, int]]:
    """I paragrafi del .md, divisi come li divide verifica.py, ognuno con la riga del file a cui comincia. Il recinto
    di codice si riconosce prima, sul file intero: un paragrafo che comincia dentro un recinto si unisce a quello
    prima, perche' una riga vuota nel codice non fa del resto del codice un paragrafo di testo."""
    testo = testo.rstrip("\n")
    dentro = recinti(testo)
    out, riga, pos = [], 1, 0
    for b in testo.split("\n\n"):
        if out and any(a < pos <= z for a, z in dentro):
            prima, sua = out[-1]
            out[-1] = (prima + "\n\n" + b, sua)
        else:
            out.append((b, riga))
        riga += b.count("\n") + 2
        pos += len(b) + 2
    return out


def da_saltare(b: str) -> bool:
    """Un paragrafo che non e' testo: una formula a parte, una tabella, un blocco di codice, un commento."""
    s = b.lstrip()
    return (not s or s.startswith(("$$", "|", "```", "~~~", "<!--"))
            or bool(FORMULA_A_PARTE.fullmatch(s.strip())))


def nascosto(b: str) -> tuple[str, list[tuple[int, int]]]:
    """Il paragrafo con le parti che non si guardano coperte da NASCOSTO, alla stessa lunghezza, e le formule in
    linea (inizio, fine). Del collegamento resta il solo testo fra le quadre, e i suoi segni sono coperti da SINTASSI:
    il testo fra le quadre si legge di seguito a quello intorno."""
    s = list(b)

    def copri(a: int, z: int, con: str = NASCOSTO):
        s[a:z] = con * (z - a)

    for a, z in recinti(b):
        copri(a, z)
    for m in FORMULA_A_PARTE.finditer(b):
        copri(m.start(), m.end())
    # il codice in linea e i commenti si coprono prima di cercare le formule: un «$» dentro un codice aprirebbe una
    # formula che arriva fino al «$» di quella vera
    for espressione in (CODICE_IN_LINEA, COMMENTO):
        for m in espressione.finditer("".join(s)):
            copri(m.start(), m.end())
    formule = []
    for m in pdf2md.FORMULA_IN_LINEA.finditer("".join(s)):
        if NASCOSTO not in m.group():
            formule.append((m.start(), m.end()))
            copri(m.start(), m.end())
    for m in verifica.LINK.finditer("".join(s)):
        copri(m.end(1), m.end(), SINTASSI)
        copri(m.start(), m.start(1), SINTASSI)
    for m in INDIRIZZO.finditer("".join(s)):
        copri(m.start(), m.end())
    return "".join(s), formule


def leggibile(b: str) -> str:
    """Il paragrafo come si legge: le formule a parole fra i «$», del collegamento il solo testo."""
    b = IN_TESTA.sub("", b, count=1) if IN_TESTA.match(b) else b
    b = verifica.LINK.sub(lambda m: m.group(1), b)

    def a_parole(m):
        return "$" + revisione.leggibile(m.group(1), in_formula=True) + "$"

    b = FORMULA_A_PARTE.sub(lambda m: "$$" + revisione.leggibile(m.group()[2:-2].strip(), in_formula=True) + "$$", b)
    return pdf2md.FORMULA_IN_LINEA.sub(a_parole, b)


def da_cercare(visto: str, pos: int, dopo: bool = False) -> str:
    """Il testo vicino a pos da cercare nel PDF: fino a PAROLE_DA_CERCARE parole di seguito, con la punteggiatura che
    sta fra loro, perche' il PDF la porta, e senza formule ne' segni del Markdown. Sono le ultime prima di pos nel
    tratto di testo piu' vicino che ne ha, o, se sono meno di tre o dopo e' vero, le prime da pos in poi; il tratto
    con piu' parole, se uno dei due ne ha meno di tre. Un tratto finisce dove comincia una parte nascosta: una
    formula, un codice, un indirizzo; non ai segni di un collegamento, perche' il suo testo si legge di seguito."""
    pulito = re.sub(r"[*`]", " ", visto)
    prima, poi = [], []
    for t in re.finditer("[^" + NASCOSTO + "]+", pulito):
        parole = [(t.start() + w.start(), t.start() + w.end()) for w in PAROLA.finditer(t.group())]
        if t.start() <= pos:
            davanti = [w for w in parole if w[1] <= pos]
            if davanti:
                prima = davanti
        if not poi and t.end() > pos:
            poi = [w for w in parole if w[0] >= pos]
    prima, poi = prima[-PAROLE_DA_CERCARE:], poi[:PAROLE_DA_CERCARE]
    scelte = poi if (dopo and poi) or (len(prima) < 3 and len(poi) > len(prima)) else prima
    if not scelte:
        return ""
    return re.sub(r"\s+", " ", pulito[scelte[0][0]:scelte[-1][1]].replace(SINTASSI, "")).strip()


def il_punto(b: str, formule: list[tuple[int, int]], a: int, z: int, segna: bool) -> str:
    """Il tratto del paragrafo intorno al punto [a, z), a parole, senza tagliare una formula; con segna, gli spazi del
    punto scritti «␣»."""
    i, j = max(0, a - ATTORNO), min(len(b), z + ATTORNO)
    for f0, f1 in formule:
        if f0 < i < f1:
            i = f0
        if f0 < j < f1:
            j = f1
    pezzo = b[i:a] + (SPAZIO * (z - a - 1) + b[z - 1] if segna else b[a:z]) + b[z:j]
    return ("…" if i > 0 else "") + leggibile(pezzo).strip() + ("…" if j < len(b) else "")


def candidati_del_blocco(b: str) -> list[dict]:
    """I candidati di spazio, spazio_dopo_formula e virgola_maiuscola di un paragrafo, con la posizione."""
    visto, formule = nascosto(b)
    fini = {f1 for _, f1 in formule}
    out = []
    toglie = {z for _, _, z in pdf2md.spazi_prima_del_segno(b)}
    for m in re.finditer(r"(?<=\S)(" + pdf2md.SPAZI_DI_RIGA + r"+)([,.])", visto):
        if m.start(2) not in toglie:
            continue  # lo spazio che la regola fissa lascia non e' un candidato: toglierlo cambierebbe il .md
        tipo = "spazio_dopo_formula" if m.start() in fini else "spazio"
        out.append({"tipo": tipo, "da": m.start(), "a": m.end(), "segna": True})
    for m in re.finditer(r",[ \t" + SINTASSI + r"]*([^\W\d_][\w.]*)", visto):
        parola = m.group(1)
        if not parola[0].isupper():
            continue
        if (parola == "I" or re.fullmatch(r"I['’]\w*", parola)
                or (len(parola) > 1 and parola[1].isupper()) or re.match(r"[^\W\d_]\.", parola)):
            continue  # il pronome, una sigla, un'iniziale puntata
        out.append({"tipo": "virgola_maiuscola", "da": m.start(), "a": m.start(1) + 1, "segna": False})
    return out


def tutto_in_corsivo(b: str) -> bool:
    """Se un solo «*…*» o «_…_» avvolge il paragrafo per intero (fuori dalle formule): non un grassetto, e non due
    corsivi uno dopo l'altro."""
    visto = nascosto(b)[0].strip()
    visto = IN_TESTA.sub("", visto, count=1) if IN_TESTA.match(visto) else visto
    for c in "*_":
        if (len(visto) > 2 and visto[0] == c and visto[-1] == c and visto[1] != c and visto[-2] != c
                and c not in visto[1:-1] and not visto[1].isspace() and not visto[-2].isspace()):
            return True
    return False


def didascalia_per_forma(b: str) -> bool:
    s = b.strip().lstrip("*_")
    return bool(re.match(pdf2md.FIG_RE.pattern, s, re.I) or ETICHETTA_TABELLA.match(s))


def figura_o_ritaglio(b: str) -> bool:
    """Una figura o un ritaglio, che pdf2md.py scrive come un collegamento solo: dopo, una didascalia o una nota. La
    tabella no: pdf2md.py le mette la didascalia sopra, e sotto il ritaglio."""
    return bool(SOLO_COLLEGAMENTO.fullmatch(b.strip()))


def corsivi(blocchi: list[tuple[str, int]]) -> tuple[list[int], int]:
    """Gli indici dei paragrafi tutti in corsivo che non sono didascalie, e quante didascalie si sono lasciate."""
    testo = [i for i, (b, _) in enumerate(blocchi) if not PAGINA.fullmatch(b.strip())]
    in_corsivo = {i for i in testo if not da_saltare(blocchi[i][0]) and tutto_in_corsivo(blocchi[i][0])}
    tenuti, lasciati = [], 0
    k = 0
    while k < len(testo):
        if testo[k] not in in_corsivo:
            k += 1
            continue
        fine = k
        while fine + 1 < len(testo) and testo[fine + 1] in in_corsivo:
            fine += 1
        corsa = testo[k:fine + 1]
        prima = blocchi[testo[k - 1]][0] if k > 0 else ""
        dopo = blocchi[testo[fine + 1]][0] if fine + 1 < len(testo) else ""
        accanto = figura_o_ritaglio(prima) or dopo.lstrip().startswith("|")
        for i in corsa:
            if accanto or didascalia_per_forma(blocchi[i][0]):
                lasciati += 1
            else:
                tenuti.append(i)
        k = fine + 1
    return tenuti, lasciati


def trova(testo: str) -> tuple[list[dict], int]:
    """Tutti i candidati del .md, nell'ordine del file, e quante didascalie in corsivo si sono lasciate."""
    blocchi = blocchi_di(testo)
    pagina = None
    pagine = []
    for b, _ in blocchi:
        m = PAGINA.fullmatch(b.strip())
        if m:
            pagina = int(m.group(1))
        pagine.append(pagina)
    out = []
    tenuti, lasciati = corsivi(blocchi)
    for i, (b, riga) in enumerate(blocchi):
        if PAGINA.fullmatch(b.strip()) or da_saltare(b):
            continue
        visto, formule = nascosto(b)
        trovati = candidati_del_blocco(b)
        if i in tenuti:
            trovati.insert(0, {"tipo": "corsivo", "da": 0, "a": len(b), "segna": False})
        for c in trovati:
            if c["tipo"] == "corsivo":
                punto = None
                cerca = da_cercare(visto, 0, dopo=True)
            else:
                punto = il_punto(b, formule, c["da"], c["a"], c["segna"])
                cerca = da_cercare(visto, c["da"])
            out.append({"tipo": c["tipo"], "pagina": pagine[i], "punto": punto, "paragrafo": leggibile(b),
                        "cerca": cerca, "riga": riga + b.count("\n", 0, c["da"])})
    return out, lasciati


def scrivi(md: Path, trovati: list[dict], lasciati: int) -> str:
    """Il file dei candidati, per tipo."""
    r = [f"{TITOLO}{md.name}", "",
         "Ogni voce e' un candidato, non un errore: si confronta con la pagina del PDF che la voce dice, e solo dopo "
         "il confronto si propone una correzione, nella copia del .md, con riscrivi.py. Questo file non "
         "cambia il .md.", "",
         "La pagina e' quella del segno di pagina che precede il paragrafo: un paragrafo che continua nella pagina "
         "dopo porta la pagina dove comincia. «␣» e' lo spazio del punto. Il numero di riga in fondo a ogni voce "
         f"e' quello di questo {md.name}: un'altra copia puo' averne un altro.", "",
         "| Tipo | Candidati |", "|---|---|"]
    for t, nome in TIPI.items():
        r.append(f"| {nome} | {sum(1 for c in trovati if c['tipo'] == t)} |")
    r.append("")
    if lasciati:
        r += [f"Didascalie in corsivo lasciate fuori: {lasciati}.", ""]
    for n, (t, nome) in enumerate(TIPI.items(), 1):
        voci = [c for c in trovati if c["tipo"] == t]
        if not voci:
            continue
        r += [f"## {n}. {nome} ({len(voci)})", ""]
        for k, c in enumerate(voci, 1):
            r += [f"### {n}.{k} — p. {c['pagina'] if c['pagina'] is not None else '?'}", ""]
            if c["punto"] is not None:
                r += [f"- **Il punto:** «{c['punto']}»"]
            r += [f"- **Da cercare nel PDF:** «{c['cerca']}»", "- **Il paragrafo:**", "",
                  "> " + c["paragrafo"].replace("\n", " "), "", f"<sub>riga {c['riga']} del .md</sub>", ""]
    return "\n".join(r).rstrip("\n") + "\n"


def uscita_di(md: Path) -> Path:
    return md.parent / "_raw" / f"candidati-{md.stem}.md"


def altro_file(uscita: Path) -> bool:
    """Se l'uscita e' un file che c'e' gia' e che questo programma non ha scritto: non comincia con il titolo dei
    candidati. Un file che non si legge conta come un altro file."""
    if not uscita.exists():
        return False
    try:
        with uscita.open(encoding="utf-8") as f:
            return not f.readline().startswith(TITOLO)
    except (OSError, ValueError):
        return True


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="I candidati del controllo mirato di un .md di VerbatiMD.")
    ap.add_argument("md", type=Path, help="il file .md")
    ap.add_argument("--uscita", type=Path, help="dove scrivere i candidati (predefinito: _raw/candidati-<nome>.md)")
    a = ap.parse_args(argv)
    if not a.md.is_file():
        print(f"CANDIDATI - il file non c'e': {a.md}")
        return 2
    trovati, lasciati = trova(a.md.read_text(encoding="utf-8"))
    uscita = a.uscita or uscita_di(a.md)
    if uscita.resolve() == a.md.resolve() or uscita.exists() and uscita.samefile(a.md):
        # il programma non cambia il .md: scriverci i candidati perderebbe il testo di lavoro
        print(f"CANDIDATI - l'uscita e' il .md stesso: {uscita}. Niente scritto; senza --uscita i candidati vanno in "
              f"{uscita_di(a.md)}")
        return 2
    if altro_file(uscita):
        # il programma riscrive solo un file di candidati: un altro file dei documenti - l'indice, un'altra sezione,
        # il registro - perderebbe cio' che porta
        print(f"CANDIDATI - l'uscita c'e' gia' e non e' un file di candidati: {uscita}. Niente scritto; senza "
              f"--uscita i candidati vanno in {uscita_di(a.md)}")
        return 2
    uscita.parent.mkdir(parents=True, exist_ok=True)
    uscita.write_text(scrivi(a.md, trovati, lasciati), encoding="utf-8", newline="\n")
    for t, nome in TIPI.items():
        print(f"{nome}: {sum(1 for c in trovati if c['tipo'] == t)}")
    print(f"Didascalie in corsivo lasciate fuori: {lasciati}")
    print(f"CANDIDATI - {len(trovati)} in {uscita}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

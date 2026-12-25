#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""refusi.py - i refusi dell'autore corretti nel testo: come si riconoscono, come si dicono alla persona, come il certificato li dichiara.

Perche' esiste. Il .md mira a un testo corretto, e un refuso che sta sulla pagina stampata si corregge quando si trova: ma li' il .md e'
diverso dal PDF di proposito, e chi lo usa deve saperlo. Senza una dichiarazione la correzione di un refuso e' uguale a un errore: la verifica
vede un testo diverso dal PDF, e nessuno sa piu' se l'ha voluto una persona, o se qualcuno ha letto male.

Che cosa e' un refuso. Cio' che il documento stesso smentisce: una parola che non esiste, una parola scritta due volte, un simbolo diverso dalla
sua definizione. Lo propone un lettore della rilettura, o la persona, con il passo che lo smentisce, e lo approva la persona. Il programma vi
aggiunge due controlli che non chiedono un giudizio. Il primo: che la pagina porti davvero scritto il testo di prima. Una correzione si guarda
tratto per tratto, perche' nello stesso pezzo di testo possono stare un refuso e un errore della lettura: dove lo strato di testo del PDF porta
gia' quello nuovo, a sbagliare e' stata la lettura, e non l'autore, e li' la correzione resta, e il refuso no. Il secondo: che il passo citato
fra «» si ritrovi nel documento.

Un refuso puo' stare sulla pagina e non nel testo, perche' la lettura ha gia' scritto la forma giusta: si dichiara lo stesso, dal punto che la
verifica apre li', e il testo non cambia. La strada e' la stessa: lo dice un messaggio, e il «sì» a quel messaggio lo mette in una riscrittura.

Un refuso sta nella riscrittura approvata (riscrivi.py), fra i suoi «refusi»: la pagina, che cosa stampa il PDF, che cosa dice il testo, che cosa lo
smentisce, chi l'ha trovato, se il testo del PDF lo conferma, e il suo posto nel testo, che si segue nelle riscritture dopo. Il certificato lo legge da li', e non lo ricalcola: dice
approvato dalla persona solo cio' che lei ha letto. Se lei torna indietro dalla riscrittura, o rimette la parola com'era stampata, non lo dichiara piu'. Se invece il suo posto non si
ritrova, perche' e' cambiato ancora o perche' il programma non lo sa seguire, il certificato lo dice: un refuso approvato non sparisce in silenzio. Il certificato vi aggiunge quelli
che corregge una regola generale, la «l» stampata al posto della cifra 1 dentro un numero, e il conto degli spazi stampati prima di una virgola o di un punto.

Non ha comandi: una correzione si dichiara refuso con riscrivi.py, mentre la si mostra o dopo che e' entrata.
"""
import collections
import difflib
import itertools
import re

# quanti caratteri prima e dopo di cio' che cambia dicono che il posto e' quello: prima molti, poi meno, poi da un lato solo, se li' accanto il PDF scrive altro
ATTORNO = ((12, 12), (6, 6), (4, 4), (12, 0), (0, 12))
# e quanti ne servono per leggere sulla pagina che cosa c'e' in mezzo: anche qui prima molti
INTORNO = (40, 24, 12, 8, 5)
# un passo citato con meno lettere e cifre di queste sta dappertutto, e ritrovarlo non dice niente
PASSO_CORTO = 8
# quanto e' lungo al piu', nel messaggio, cio' che un refuso cambia con quello che gli sta accanto: il testo intero sta sotto, nel prima e nel dopo
A_PAROLE = 60
# sotto quante lettere cio' che cambia si mostra con le parole accanto: «1» che diventa «3» non dice niente
CORTA = 4
# di quanti caratteri un segno puo' essersi spostato, per dire che e' lui
SPOSTATO = 12
# quanto un paragrafo spostato, o cambiato fuori dalle riscritture, deve somigliare a quello di prima per essere lui; e cosi' una formula
SOMIGLIA = 0.6
# e quanto una parola, perche' sia la stessa con una lettera corretta, e non un'altra
STESSA_PAROLA = 0.75
NEL_CONTROLLO = "la persona, nel controllo"
LA_REGOLA = "una regola generale"
# il tipo che verifica.py da' alla «l» dentro un numero, e agli spazi tolti da una regola fissa (Verifica.REFUSO_L, SPAZIO_PRIMA_DEL_SEGNO)
REFUSO_L = "refuso dell'originale"
SPAZIO = "spazio prima della virgola o del punto"
# i bordi di cio' che si confronta: una parola persa o scritta due volte, in testa o in fondo a un paragrafo, si vede solo contro di loro
INIZIO, FINE = "\x02", "\x03"
# un carattere della pagina il cui codice non dice che segno sia: li' non si sa che cosa la pagina stampa
IGNOTO = "\x04"
# i segni del Markdown, che la pagina non ha
DI_MARKDOWN = str.maketrans("", "", "*_\\|[]`")
# le parti di un testo che cambiano intere: una formula, un numero con i suoi decimali, una parola, un segno
FORMULE = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$[^$\n]*?(?<!\\)\$", re.S)
PARTI = re.compile(FORMULE.pattern + r"|\s+|\d+(?:[.,]\d+)+|[^\W_]+|.", re.S)
# e quelle di una formula: un comando, un numero, un segno
SEGNI_DI_FORMULA = re.compile(r"\\[A-Za-z]+|\\.|\d+(?:\.\d+)?|\s+|.", re.S)
SOLO = re.compile(r"solo nel PDF: '([^']*)'  solo nel \.md: '([^']*)'")


# ---------------------------------------------------------------- che cosa stampa la pagina

def lettere_di(testo: str, tipo: str) -> str:
    """Le lettere e le cifre di un paragrafo del .md, come la verifica le confronta con il PDF."""
    import verifica as VV
    ignoti: collections.Counter = collections.Counter()
    if tipo == "formula":
        return VV.forti_formula(testo, ignoti)
    return "".join(c for _, pezzi, _ in VV.segmenti_md(testo, tipo, ignoti) for c, _ in pezzi)


def con_i_segni(testo: str) -> str:
    """Un testo senza spazi e senza virgolette, con ogni segno nella sua forma unica."""
    import verifica as VV
    return "".join(x if x.isalnum() else VV.segno_unico(x) for c in testo.translate(DI_MARKDOWN) for x in VV.norm(c))


def visto(testo: str, segni: bool, tipo: str = "testo") -> str:
    """Cio' che si vede di uno o piu' paragrafi del .md: le lettere e le cifre, o anche i segni."""
    import verifica as VV
    out = []
    for p in testo.split("\n\n"):
        suo = "formula" if p.startswith("$$") else tipo if tipo != "formula" else "testo"
        if not segni:
            out.append(lettere_di(p, suo))
            continue
        corpo = VV.spoglia(p, suo)[0]
        out.append(con_i_segni(VV.latex_visibile(corpo.strip().strip("$")) if suo == "formula" else
                               VV.DOLLARO.sub(lambda m: VV.latex_visibile(m.group(1)), VV.senza_indirizzi(corpo))))
    return "".join(out)


def spostato(x: str, y: str, u: tuple, t: tuple) -> bool:
    """Se due cambi vicini sono uno: cio' che uno toglie l'altro lo rimette poco piu' in la'."""
    (a, b), (c, d) = ((x[q[0]:q[1]].strip(), y[q[2]:q[3]].strip()) for q in (u, t))
    return t[0] - u[1] <= SPOSTATO and (bool(b) and b == c and not a and not d or bool(a) and a == d and not b and not c)


def tratti_fra(x: str, y: str, uniti: bool = True) -> list[tuple[int, int, int, int]]:
    """I tratti che cambiano fra due testi, (inizio, fine) nel primo e nel secondo, a parti intere. Uniti: due con in mezzo nessuno spazio sono uno, come «liquid-to-vapor»
    rovesciato, e cosi' un segno spostato di poco, «et. al» che diventa «et al.»."""
    a, b = PARTI.findall(x), PARTI.findall(y)
    pa, pb = ([0, *itertools.accumulate(map(len, z))] for z in (a, b))
    out: list[tuple[int, int, int, int]] = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        t = (pa[i0], pa[i1], pb[j0], pb[j1])
        if uniti and out and (not re.search(r"\s", x[out[-1][1]:t[0]]) or spostato(x, y, out[-1], t)):
            out[-1] = (out[-1][0], t[1], out[-1][2], t[3])
        else:
            out.append(t)
    return out


def con_i_tratti(x: str, y: str, tratti: list[tuple[int, int, int, int]], vecchi) -> tuple[str, list[tuple[int, int]]]:
    """Il testo nuovo y con i tratti vecchi com'erano in x, e dove sta ogni tratto."""
    out, posti, qui = "", [], 0
    for n, (a, b, da, al) in enumerate(tratti):
        out += y[qui:da]
        da_qui, qui = len(out), al
        out += x[a:b] if n in vecchi else y[da:al]
        posti.append((da_qui, len(out)))
    return out + y[qui:], posti


def non_dice_che_segno(pg, n: int) -> bool:
    """Se il codice di un carattere della pagina non dice che segno sia: un codice di servizio, o quello di un font di simboli che nessuna tabella traduce."""
    import verifica as VV
    c = pg.originale[n]
    return n not in pg.tradotti and n not in getattr(pg, "codici_dei_pezzi", {}) and bool(c) and (
        VV.senza_codice(c) or c == "�" or 0xE000 <= ord(c[0]) <= 0xF8FF or VV.codice_di_simboli(pg.font[n], c))


class Posto:
    """Dei paragrafi del .md di fila, e cio' che la pagina porta scritto nelle loro zone. v e' la verifica di un .md dove stanno li'; senza nessun paragrafo e' il
    posto fra due, dove se ne aggiunge uno."""

    def __init__(self, v, quali: range):
        self.v, self.quali = v, quali
        accanto = quali or range(quali.start - 1, quali.start + 1)
        self.gruppi = [g for g in v.gruppi if any(k in accanto for k in g["md"])]
        self.tipo = v.elementi[quali.start]["tipo"] if quali else "testo"
        self._pagina: dict = {}
        self._attorno: dict = {}

    def pagina(self, segni: bool) -> tuple[str, list[tuple[int, int] | None], list[tuple[str, bool]]]:
        """Il testo della pagina in quelle zone, fra i due bordi; di ogni carattere la pagina e il suo numero li'; e, nell'ordine della pagina, lo stesso testo con cio' che
        non sta in nessuna zona, ognuno con se' e' delle zone o no. Un carattere che non dice che segno sia vi sta come IGNOTO."""
        if segni not in self._pagina:
            v, qui = self.v, []
            # una zona senza testo nel PDF porterebbe qui le parole della lettura, che non dicono che cosa la pagina stampa
            tenute, v.sostituzioni = getattr(v, "sostituzioni", {}), {}
            try:
                for z in (z for g in self.gruppi for z in g["zone"]):
                    pg, di_ognuno = v.pagina(z[0]), collections.defaultdict(str)
                    for x, (_, n) in zip(*v.testo_a([z], v.assegnati)):
                        di_ognuno[n] += x
                    for n in v.assegnati[z[0]][0].get(tuple(z[1:]), []):
                        testo = IGNOTO if non_dice_che_segno(pg, n) else con_i_segni(pg.ch[n]) if segni else di_ognuno[n]
                        qui += [(x, (z[0], n)) for x in testo]
            finally:
                v.sostituzioni = tenute
            sue, tutta = {tuple(z) for g in self.gruppi for z in g["zone"]}, []
            for p in sorted({z[0] for z in sue}):
                pg, zone = v.pagina(p), v.assegnati[p][0]
                nelle_sue = {n for z, quali in zone.items() if (p, *z) in sue for n in quali}
                di_altri = {n for z, quali in zone.items() if (p, *z) not in sue for n in quali}
                restano = [n for n in range(len(pg.ch)) if n not in di_altri]
                tutta += [(x, n in nelle_sue) for n in restano for x in con_i_segni(pg.ch[n])] if segni else [(c, n in nelle_sue) for c, n in pg.forti(restano)]
            self._pagina[segni] = INIZIO + "".join(x for x, _ in qui) + FINE, [None, *(z for _, z in qui), None], tutta
        return self._pagina[segni]

    def fuori_dalle_zone(self, w: str, segni: bool) -> bool:
        """Se la pagina porta quel testo a cavallo fra le zone e cio' che non sta in nessuna: la lettura non ne ha visto un pezzo. Un testo tutto fuori, come una testata
        che ripete il titolo, e' un altro."""
        tutta = self.pagina(segni)[2]
        testo = "".join(x for x, _ in tutta)
        return bool(w) and any(len({dentro for _, dentro in tutta[m.start():m.start() + len(w)]}) == 2 for m in re.finditer(f"(?={re.escape(w)})", testo))

    def scritto(self, testo: str, segni: bool) -> tuple[str, int]:
        """Gli stessi paragrafi con quel testo, insieme agli altri che stanno nelle stesse zone, fra i due bordi; e dove il testo comincia."""
        if segni not in self._attorno:
            altri = [(j, visto(self.v.md[j], segni, self.v.elementi[j]["tipo"])) for g in self.gruppi for j in g["md"] if j not in self.quali]
            self._attorno[segni] = INIZIO + "".join(t for j, t in altri if j < self.quali.start), "".join(t for j, t in altri if j >= self.quali.stop) + FINE
        prima, dopo = self._attorno[segni]
        return prima + visto(testo, segni, self.tipo) + dopo, len(prima)

    def stampa(self, testo: str, da: int, a: int) -> tuple[str, list[tuple[str, tuple[int, int]]], list[int]] | None:
        """Che cosa la pagina porta scritto dove quel testo, messo al posto dei paragrafi, ha il tratto da-a: com'e' stampato, spazi compresi; i suoi caratteri; e dove stanno, la pagina e
        il primo e l'ultimo, o i due accanto, e allora un quarto valore lo dice, se non ce n'e'. Lo dicono le parole intorno, che sulla pagina stanno prima e dopo di lui; niente se li' accanto la pagina dice altro, se quel
        pezzo sta in due posti, o se un codice non dice che segno sia."""
        pagina, dove, _ = self.pagina(True)
        tutto, inizio = self.scritto(testo, True)
        x, y = (inizio + len(visto(testo[:k], True, self.tipo)) for k in (da, a))
        for quanti in INTORNO:
            prima, dopo = tutto[max(0, x - quanti):x], tutto[y:y + quanti]
            sx, dx = ([m.start() for m in re.finditer(f"(?={re.escape(w)})", pagina)] if w else [] for w in (prima, dopo))
            coppie = sorted((j - i - len(prima), i + len(prima), j) for i in sx for j in dx if j >= i + len(prima))
            # con poche lettere intorno il posto deve essere uno solo; con molte vale la coppia piu' vicina
            if coppie and coppie[0][0] <= 2 * (y - x) + INTORNO[2] and (len(coppie) == 1 or quanti >= INTORNO[2] and coppie[0][0] < coppie[1][0]):
                break
        else:
            return None
        _, i, j = coppie[0]
        suoi = [(c, z) for c, z in zip(pagina[i:j], dove[i:j]) if z]
        qui = [z for _, z in suoi] or [z for z in (dove[i - 1], dove[j]) if z]
        fogli, numeri = {z[0] for z in qui}, [z[1] for z in qui]
        if any(c == IGNOTO for c, _ in suoi) or len(fogli) != 1 or max(numeri) - min(numeri) > 3 * len(numeri) + INTORNO[0]:
            return None
        ch = "".join(self.v.pagina(*fogli).ch[min(numeri):max(numeri) + 1]) if suoi else ""
        return (" ".join("".join(c for c in re.sub("[\x02\ufffe\xad]\\s*", "", ch) if c.isprintable() or c.isspace()).split()), suoi, [*fogli, min(numeri), max(numeri), *([] if suoi else [True])])

    def in_formula(self, testo: str, da: int, a: int, suoi: list[tuple[str, tuple[int, int]]]) -> str | None:
        """Il tratto da-a di quel testo, che porta una formula, con i caratteri che la pagina stampa al posto dei suoi; niente se non sono tanti quanti, o non si sa dove scriverli."""
        qui, sue = len(visto(testo[:da], True, self.tipo)), "".join(c for c, _ in suoi)
        if len(sue) != len(visto(testo[da:a], True, self.tipo)):
            return None
        con = con_le_lettere(testo, self.tipo, qui, qui + len(sue), sue, True)
        return con and con[da:len(con) - len(testo) + a].strip()

    def conferma(self, *testi: str) -> bool:
        """Se la pagina porta, in quelle zone, gli stessi caratteri di uno di quei testi, segni compresi, in qualunque ordine li scriva."""
        della_pagina = collections.Counter(self.pagina(True)[0])
        return any(collections.Counter(self.scritto(x, True)[0]) == della_pagina for x in testi)

    def dice(self, x: str, y: str, tratti: list, n: int) -> tuple[str, list[tuple[str, tuple[int, int]]], int | None]:
        """Che cosa la pagina porta scritto dove il testo x e il testo y hanno il tratto n: «prima», quello di x; «dopo», quello di y; vuoto, ne' l'uno ne'
        l'altro, o non e' certo; «uguali», se fra i due non cambia niente che si confronti, come uno spazio o un'altezza. Poi i caratteri della pagina che stanno li', o i
        due accanto se non ce n'e', e la pagina. I tratti accanto si provano nelle due forme: uno puo' essere un refuso, che la pagina porta com'era, e l'altro un
        errore della lettura."""
        accanto = [m for m in (n - 1, n + 1) if 0 <= m < len(tratti)]

        def forme(segni: bool, com_era: bool) -> list[tuple[str, int, int]]:
            out = []
            for altri in itertools.product((False, True), repeat=len(accanto)):
                testo, posti = con_i_tratti(x, y, tratti, {m for m, vecchio in zip((n, *accanto), (com_era, *altri)) if vecchio})
                tutto, inizio = self.scritto(testo, segni)
                out.append((tutto, *(inizio + len(visto(testo[:k], segni, self.tipo)) for k in posti[n])))
            return out
        for segni in (False, True):
            vecchie, nuove = forme(segni, True), forme(segni, False)
            if vecchie[0][0] == nuove[0][0]:
                continue
            pagina, dove, _ = self.pagina(segni)
            for prima, dopo in ATTORNO:
                viste = [next(((w, min(a, prima), b - a) for t, a, b in quali for w in [t[max(0, a - prima):b + dopo]] if w in pagina), None) for quali in (vecchie, nuove)]
                if bool(viste[0]) == bool(viste[1]):
                    continue
                # una parola che si aggiunge puo' stare sulla pagina, fuori dalle zone che la lettura ha visto
                if viste[0] and len(nuove[0][0]) > len(vecchie[0][0]) and any(self.fuori_dalle_zone(t[max(0, a - prima):b + dopo].strip(INIZIO + FINE), segni) for t, a, b in nuove):
                    return "dopo", [], None
                w, da, lungo = viste[0] or viste[1]
                da += pagina.index(w)
                suoi = [(c, z) for c, z in zip(pagina[da:da + lungo], dove[da:da + lungo]) if z] or [("", z) for z in dove[max(0, da - 1):da + 1] if z]
                return "prima" if viste[0] else "dopo", suoi, suoi[0][1][0] + 1 if suoi else None
            # una formula il PDF la scrive nell'ordine in cui la disegna: li' si contano le lettere, come fa la verifica
            contate = [any(collections.Counter(t) == collections.Counter(pagina) for t, _, _ in quali) for quali in (vecchie, nuove)]
            if contate[0] != contate[1]:
                return "prima" if contate[0] else "dopo", [], next((z[0] + 1 for z in dove if z), None)
            return "", [], None
        return "uguali", [], None


def tratto_da_dire(prima: str, dopo: str) -> tuple[int, int, int, int] | None:
    """Dove sta cio' che cambia fra due testi di un paragrafo, nel primo e nel secondo, a parti intere, una formula o una parola; dove una delle due parti non ha niente, o e' cosi'
    corta che da sola non dice di che cosa si parla, con le parole accanto. Niente se non cambia niente."""
    a, b = PARTI.findall(prima), PARTI.findall(dopo)
    cambia = [t for op, *t in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != "equal"]
    if not cambia:
        return None
    i, j, m, n = cambia[0][0], cambia[-1][1], cambia[0][2], cambia[-1][3]
    pezzi = ["".join(a[i:j]).strip(), "".join(b[m:n]).strip()]
    if min((len(x) for x in pezzi if not x.startswith("$")), default=CORTA) < CORTA:
        # di una parola intera basta quella accanto; di una lettera o di un segno ne servono due
        quante = 2 if max(map(len, pezzi)) >= CORTA - 1 else 4
        di_qua, di_la = min(quante, i, m), min(quante, len(a) - j, len(b) - n)
        i, j, m, n = i - di_qua, j + di_la, m - di_qua, n + di_la
    pa, pb = ([0, *itertools.accumulate(map(len, z))] for z in (a, b))
    return pa[i], pa[j], pb[m], pb[n]


def che_cosa_cambia(prima: str, dopo: str) -> tuple[str, str]:
    """Il tratto che cambia fra due testi di un paragrafo, com'e' nel primo e nel secondo (tratto_da_dire)."""
    t = tratto_da_dire(prima, dopo)
    return (prima[t[0]:t[1]].strip(), dopo[t[2]:t[3]].strip()) if t else ("", "")


def che_cosa_porta(letto: str, prima: str, dopo: str, tipo: str = "testo") -> str:
    """Se cio' che la pagina ha al posto di un tratto e' il testo di prima, quello nuovo, o un altro; vuoto se non si sa. Il PDF una formula la scrive nell'ordine in cui la disegna, senza i
    segni che disegna: le stesse lettere in un altro ordine non dicono niente, e nemmeno una che avanza da una parte e manca da un'altra."""
    x, y = (visto(z, True, tipo) for z in (prima, dopo))
    if "$" not in prima + dopo:
        return "dopo" if letto == y else "prima" if letto == x else "altro"
    p, q, r = ("".join(c for c in z if c.isalnum()) for z in (x, y, letto))
    if p == q:
        return "dopo" if letto == y else "prima" if letto == x else ""
    if r in (p, q):
        return "prima" if r == p else "dopo"
    avanza, manca = collections.Counter(), collections.Counter()
    for op, i, j, m, n in difflib.SequenceMatcher(None, r, q, autojunk=False).get_opcodes():
        if op != "equal":
            avanza.update(r[i:j])
            manca.update(q[m:n])
    return "" if collections.Counter(r) in (collections.Counter(p), collections.Counter(q)) or avanza & manca else "altro"


def con_gli_spazi(attorno: str, testo: str) -> str:
    """Un testo con gli spazi che un altro ha in testa e in fondo."""
    return attorno[:len(attorno) - len(attorno.lstrip())] + testo + attorno[len(attorno.rstrip()):] if attorno.strip() else testo


def si_stampa(posto: "Posto | None", forme: list[tuple[str, tuple[int, int]]], prima: str, com_era: str, y: str, dice: str) -> dict:
    """Di un cambio, con le stesse parole accanto: «stampa», che cosa la pagina porta scritto li'; «era», che cosa portava il testo di prima; «testo», che cosa porta y; e «letta», se tutto
    quel pezzo si e' letto sulla pagina, segni compresi. La stampa la dice la pagina, e il testo di prima solo dove lei lo conferma: puo' portare anche un errore della lettura, e chi
    legge il certificato lo darebbe all'autore. Dove non si sa resta vuota. com_era e' il testo nuovo con il solo cambio com'era, prima; forme, i testi da cercare sulla pagina, con il posto
    del cambio in ognuno: quello nuovo, e lui con i cambi accanto com'erano, che possono essere altri refusi."""
    t = tratto_da_dire(com_era, y)
    if t is None:
        return {"stampa": "", "era": "", "testo": "", "letta": False}
    era, testo = com_era[t[0]:t[1]].strip(), y[t[2]:t[3]].strip()
    for z, (da, al) in forme if posto and not (dice == "uguali" and "$" in era + testo) else ():   # quanto sta in alto una lettera, le lettere non lo dicono
        u = tratto_da_dire(z[:da] + prima + z[al:], z)
        letto = posto.stampa(z, *u[2:]) if u else None
        if not letto:
            continue
        stampa = letto[0]
        if "$" in testo:   # le lettere della pagina, scritte nella formula al loro posto
            porta = che_cosa_porta("".join(c for c, _ in letto[1]), era, testo, posto.tipo)
            stampa = era if porta == "prima" else "" if not porta else posto.in_formula(z, *u[2:], letto[1]) or ("" if testo.startswith("$$") else stampa)
        elif dice != "uguali" and visto(stampa, True) == visto(era, True) and len(stampa.split()) == len(era.split()):
            stampa = era
        if stampa:
            return {"stampa": stampa, "era": era, "testo": testo, "letta": "$" not in testo or stampa != era or posto.conferma(z[:da] + prima + z[al:])}
    return {"stampa": era if dice == "prima" else "", "era": era, "testo": testo, "letta": False}


def lettere_che_cambiano(suoi: list[tuple[str, tuple[int, int]]], nuove: str) -> dict:
    """Di un tratto, i soli caratteri della pagina che il testo nuovo non ha, quelli accanto a cio' che lui aggiunge, che cosa aggiunge, e quanti cambi diversi sono."""
    vecchie = "".join(c for c, _ in suoi)
    cambia, accanto, aggiunge, generi = set(), {z for c, z in suoi if not c}, collections.Counter(), set()
    for op, i, j, m, n in difflib.SequenceMatcher(None, vecchie, nuove, autojunk=False).get_opcodes() if vecchie else [("insert", 0, 0, 0, len(nuove))]:
        if op != "equal":
            cambia |= {z for _, z in suoi[i:j]}
            accanto |= {z for _, z in suoi[max(0, i - 1):j + 1]}
            aggiunge.update(nuove[m:n])
            generi |= set(zip(vecchie[i:j], nuove[m:n])) if j - i == n - m else {(vecchie[i:j], nuove[m:n])}
    return {"cambia": cambia, "accanto": accanto, "aggiunge": aggiunge, "generi": len(generi)}


def posto_di(testo: str, da: int, a: int, stampato: str) -> dict:
    """Dove sta in un paragrafo cio' che cambia. Di una parola tolta perche' stampata due volte e' il posto della copia che resta: se poi cambia lei, il refuso non c'e' piu'."""
    w = stampato.strip()
    if da == a and w:
        prima, dopo = testo[:da].rstrip(), testo[a:].lstrip()
        q = len(prima) - len(w) if re.search(rf"(?<![^\W_]){re.escape(w)}$", prima) else len(testo) - len(dopo) if re.match(rf"{re.escape(w)}(?![^\W_])", dopo) else None
        if q is not None:
            return {"da": q, "a": q + len(w), "stampato": f"{w} {w}"}
    return {"da": da, "a": a, "stampato": stampato}


def tratti_del_cambio(v, c: dict) -> list[dict]:
    """Ogni tratto che un cambio tocca, da solo, con cio' che la pagina ne dice. Un cambio che toglie, unisce o divide dei paragrafi si guarda come un testo solo. v
    e' la verifica di un .md dove i paragrafi del cambio stanno al loro posto: com'erano, e allora «va_in» e' dove vanno, o come sono, e allora «adesso» e' quanti sono."""
    va_in = c.get("va_in", c["blocco"])
    if len(c["prima"]) == len(c["dopo"]):
        coppie = [(range(c["blocco"] + i, c["blocco"] + i + 1), x, y, va_in + i) for i, (x, y) in enumerate(zip(c["prima"], c["dopo"])) if x != y]
    else:
        coppie = [(range(c["blocco"], c["blocco"] + c.get("adesso", len(c["prima"]))), *("\n\n".join(c[k]) for k in ("prima", "dopo")), va_in)]
    out = []
    for quali, x, y, dove_va in coppie:
        posto, tratti = Posto(v, quali), tratti_fra(x, y)
        for n, (a, b, da, al) in enumerate(tratti):
            # di un paragrafo gia' tolto la zona non sta piu' nel .md, e la pagina li' non si confronta
            dice, suoi, pagina = posto.dice(x, y, tratti, n) if quali or y.strip() else ("", [], None)
            accanto, stampato = [m for m in (n - 1, n + 1) if 0 <= m < len(tratti)], x[a:b]
            forme = [(z, posti[n]) for altri in itertools.product((False, True), repeat=len(accanto)) for z, posti in [con_i_tratti(x, y, tratti, {m for m, vecchio in zip(accanto, altri) if vecchio})]
                     ] if quali and y.strip() else []
            z, dove_, letto = next(((z, qui, letto) for z, qui in forme if (letto := posto.stampa(z, *qui))), ("", (0, 0), None))
            porta = che_cosa_porta("".join(c for c, _ in letto[1]), x[a:b], y[da:al], posto.tipo) if letto and (dice == "" or dice != "uguali" and not suoi and pagina) else ""
            com_era = con_i_tratti(x, y, tratti, {n})[0]
            detto = {k: re.sub(r"\s*\n\s*", " ", w) if k != "letta" else w for k, w in si_stampa(posto, forme, x[a:b], com_era, y, porta or dice).items()}
            if porta and (porta != "altro" or detto["stampa"]):
                # la pagina non porta ne' l'uno ne' l'altro: la correzione toglie insieme un errore dell'autore e uno della lettura. O lo dicevano le sole lettere contate
                dice, pagina, suoi = porta, letto[2][0] + 1, letto[1] or [("", (letto[2][0], q)) for q in letto[2][1:3]]
                if dice == "altro":
                    stampato = con_gli_spazi(x[a:b] or y[da:al], (posto.in_formula(z, *dove_, letto[1]) if "$" in y[da:al] else None) or letto[0])
            if dice == "uguali" and detto["stampa"] == detto["testo"] != detto["era"]:   # lo spazio c'e' sulla pagina, e manca alla lettura
                dice = "dopo"
            # il paragrafo che porta il tratto, dov'e' nel testo nuovo
            quale = y[:da].count("\n\n") if y.strip() else 0
            inizio = len("\n\n".join(y.split("\n\n")[:quale])) + 2 * bool(quale)
            suo = y.split("\n\n")[quale] if y.strip() else ""
            out.append({"quali": quali, "da_solo": con_i_tratti(x, y, tratti, set(range(len(tratti))) - {n})[0], "prima": x[a:b], "dopo": y[da:al], **detto,
                        "dice": dice, "pagina": pagina or next((f["p"] + 1 for k in quali for f in v.elementi[k].get("fonti", [])), None),
                        "dove": letto[2] if letto else [suoi[0][1][0], min(z[1] for _, z in suoi), max(z[1] for _, z in suoi), *([] if any(y for y, _ in suoi) else [True])] if suoi else None,
                        "lettere": dict(lettere_che_cambiano(suoi, visto(y[da:al], any(not z.isalnum() for z, _ in suoi if z), posto.tipo)), testo=detto["stampa"]) if dice in ("prima", "altro") and suoi else None,
                        "posto": {"blocco": dove_va + quale, "paragrafo": suo, **posto_di(suo, da - inizio, al - inizio, stampato),
                                  **({} if y.strip() else {"restano": v.md.count(x.strip()) - ("adesso" not in c)})}})
    return out


def dov_erano(r: dict, riscritture: list[dict], blocchi: list[str]) -> tuple[list[dict], int]:
    """Di una riscrittura approvata i tratti che il testo di adesso porta ancora, come cambi fra il paragrafo com'era stampato e quello di adesso; e quanti non ci sono piu'."""
    qui, tolti, persi, avanti = collections.defaultdict(list), [], 0, 0
    for c in sorted(r.get("cambi") or (), key=lambda c: c["blocco"]):
        va_in, avanti = c["blocco"] + avanti, avanti + len(c["dopo"]) - len(c["prima"])
        coppie = [(x, y, va_in + i) for i, (x, y) in enumerate(zip(c["prima"], c["dopo"]))] if len(c["prima"]) == len(c["dopo"]) else [("\n\n".join(c["prima"]), "\n\n".join(c["dopo"]), va_in)]
        for x, y, k in coppie:
            for a, b, da, al in tratti_fra(x, y):
                quale = y[:da].count("\n\n") if y.strip() else 0
                inizio, suo = len("\n\n".join(y.split("\n\n")[:quale])) + 2 * bool(quale), y.split("\n\n")[quale] if y.strip() else ""
                z = dov_e_adesso({"blocco": k + quale, "paragrafo": suo, **posto_di(suo, da - inizio, al - inizio, x[a:b]), "restano": blocchi.count(x.strip())},
                                 r["n"], riscritture, blocchi)
                if z is None:
                    persi += 1
                elif z["paragrafo"]:
                    qui[z["blocco"]].append(z)
                else:
                    tolti.append({"blocco": min(z["blocco"], len(blocchi)), "prima": [z["stampato"].strip()], "dopo": [], "adesso": 0})
    out = []
    for k, posti in sorted(qui.items()):
        com_era = blocchi[k]
        for z in sorted(posti, key=lambda z: -z["da"]):
            com_era = com_era[:z["da"]] + z["stampato"] + com_era[z["a"]:]
        out.append({"blocco": k, "prima": [com_era], "dopo": [blocchi[k]], "adesso": 1})
    return out + tolti, persi


# ---------------------------------------------------------------- il refuso di una correzione

def si_ritrova(v, detto: str, sue: tuple[str, ...] = ()) -> bool:
    """Se ogni passo che le parole citano fra «» sta nel documento, nel .md di adesso o nel testo del PDF; vero se non ne citano nessuno. sue sono la forma
    stampata e quella giusta: chi le cita non cita un passo."""
    import verifica as VV

    def lettere(x: str) -> str:
        return "".join(c for c, _ in VV.forti_di(VV.latex_visibile(x.replace("$", "")))).lower()
    passi = [y for x in re.findall(r"«([^«»]+)»", detto) for p in re.split(r"…|\.\.\.", x) if len(y := lettere(p)) >= PASSO_CORTO and not any(y in lettere(z) for z in sue)]
    if not passi:
        return True
    nel_md = "".join(lettere_di(b, e["tipo"]) for b, e in zip(v.md, v.elementi)).lower()
    manca = [x for x in passi if x not in nel_md]
    if not manca:
        return True
    nel_pdf = "".join(c for p in v.mappa["pagine"] for x in v.pagina(p).ch for c, _ in VV.forti_di(x)).lower()
    return all(x in nel_pdf for x in manca)


def refuso(v, t: dict, smentisce: str, trovato: str) -> dict:
    """Il refuso che un tratto corregge: che cosa stampa la pagina, vuoto se il programma non lo sa, e allora «era» e' che cosa portava il testo; come lo dice il testo; il suo posto nel
    testo, che lo segue nei cambi dopo, e «dove» sta nella pagina, che non cambia mai; e, per il messaggio, i caratteri della pagina che cambia (senza_le_lettere li toglie)."""
    era = t.get("era", t["stampa"])
    return {"pagina": t["pagina"], "stampa": t["stampa"], "testo": t["testo"], "smentisce": smentisce, "trovato": trovato, "nel_pdf": t["dice"] in ("prima", "altro"), "posto": t["posto"],
            "lettere": t.get("lettere"), **({"era": era} if era != t["stampa"] else {}), **{k: t[k] for k in ("letta", "dove", "voce") if t.get(k)},
            **({} if si_ritrova(v, smentisce, (t["stampa"], era, t["testo"])) else {"passo_non_ritrovato": True})}


def senza_le_lettere(refusi) -> list[dict]:
    return [{k: y for k, y in x.items() if k != "lettere"} for x in refusi]


def di_chi(detti: list[dict]) -> str:
    modelli = list(dict.fromkeys(x["modello"] for x in detti if x.get("modello")))
    return f"la rilettura ({', '.join(modelli)})" if modelli else "la rilettura"


def stretta(testo: str) -> str:
    """Un testo con le formule senza spazi: «$n - 1$» e «$n-1$» sono la stessa."""
    return re.sub(r"(?<!\\)(\$\$?)(.*?)(?<!\\)\1", lambda m: m[1] + re.sub(r"\s", "", m[2]) + m[1], testo, flags=re.S)


def del_lettore(testo: str, x: dict) -> list[tuple[str, str, str]]:
    """I tratti che la correzione di un lettore cambia in un paragrafo: di ognuno il paragrafo con quello solo, e com'era e com'e'."""
    import rilettura as L
    if not (qui := L.dove_e_che_cosa(testo, x)):
        return []
    nuovo = L.al_suo_posto(testo, qui)
    tratti = tratti_fra(testo, nuovo)
    return [(con_i_tratti(testo, nuovo, tratti, set(range(len(tratti))) - {n})[0], testo[a:b], nuovo[da:al]) for n, (a, b, da, al) in enumerate(tratti)]


def delle_proposte(d, v, voci: list[str], cambi: list[dict], elementi: list[dict]) -> tuple[dict, list[str]]:
    """I refusi che i lettori hanno detto nelle proposte di cui si parla, e che il testo nuovo corregge: di ognuno il solo tratto che loro hanno detto e che la pagina
    stampa com'era, anche se un'altra correzione lo porta insieme ad altro. E le ragioni di quelli che la pagina smentisce, perche' porta gia' scritto il
    testo nuovo. elementi e' la mappa del .md di adesso."""
    out, smentiti = {}, []
    if not any(x.startswith("t:") for x in voci):
        return out, smentiti
    import rilettura as L
    for p in L.leggi(d.raw, d.suf)["proposte"]:
        detti = (p.get("refusi") or [c for c in p["cambi"] if c.get("refuso")]) if p["codice"] in voci else []
        k = L.posto_della_proposta(p, v.md, elementi) if detti else None
        c = next((c for c in cambi if k is not None and c["blocco"] <= k < c["blocco"] + len(c["prima"])), None)
        if c is None:
            continue
        tratti = [t for t in tratti_del_cambio(v, c) if k in t["quali"]]

        def lo_dice(x: dict, t: dict, p=p, c=c, k=k) -> bool:
            insieme = len(c["prima"]) != len(c["dopo"])
            for da_solo, prima, dopo in del_lettore(p["testo"], x):
                intero = "\n\n".join([*c["prima"][:k - c["blocco"]], da_solo, *c["prima"][k - c["blocco"] + 1:]]) if insieme else da_solo
                if stretta(intero) == stretta(t["da_solo"]) or p["testo"] != v.md[k] and (prima.strip(), dopo.strip()) == (t["prima"].strip(), t["dopo"].strip()):
                    return True
            return False
        for t in tratti:
            suoi = sorted((x for x in detti if lo_dice(x, t)), key=lambda x: len(x["prima"]))
            if suoi and t["dice"] != "dopo":
                out[t["quali"].start, t["da_solo"]] = refuso(v, t, suoi[0]["perche"], di_chi(suoi))
        for x in detti:
            sui = [t for t in tratti if lo_dice(x, t)]
            if sui and all(t["dice"] == "dopo" for t in sui):
                smentiti.append(x["perche"])
            elif not sui and L.gia_fatta(x, p["testo"], "\n\n".join(c["dopo"])):
                # c'e', insieme ad altro nella stessa formula, o fra due parole diventate uguali: nel testo nuovo si rimette com'era lui solo, e si guarda che cosa ne dice la pagina
                n = k - c["blocco"]
                solo = [t for t in tratti_del_cambio(v, {"blocco": k, "va_in": c.get("va_in", c["blocco"]) + n, "prima": [c["dopo"][n].replace(x["dopo"], x["prima"])], "dopo": [c["dopo"][n]]})
                        ] if len(c["prima"]) == len(c["dopo"]) and c["dopo"][n].count(x["dopo"]) == 1 else []
                if len(solo) == 1 and solo[0]["dice"] == "dopo":
                    smentiti.append(x["perche"])
                    continue
                # un pezzo di una formula si mostra come una formula
                dentro = v.elementi[k]["tipo"] == "formula" or p["testo"][:p["testo"].find(x["prima"])].count("$") % 2 == 1
                di_formula = dentro and "$" not in x["prima"] + x["dopo"] and all(z.count("{") == z.count("}") for z in (x["prima"], x["dopo"]))
                era, testo = (f"${z.strip()}$" if di_formula else z.strip() for z in (x["prima"], x["dopo"]))
                suo = dict(refuso(v, solo[0], x["perche"], di_chi([x])), testo=testo) if len(solo) == 1 else {"pagina": p["pagina"], "testo": testo, "smentisce": x["perche"], "trovato": di_chi([x])}
                # che la pagina stampi quel pezzo si sa se lo porta cio' che lei stampa in tutta la formula; e se li' lei e' diversa anche altrove, quella differenza il refuso non la spiega
                si_sa = len(solo) == 1 and solo[0]["dice"] in ("prima", "altro") and stretta(era).strip("$") in stretta(solo[0]["stampa"])
                out[k, x["prima"]] = dict({y: z for y, z in suo.items() if y != "letta"}, stampa=era if si_sa else "", era=era, nel_pdf=si_sa,
                                          **({"lettere": None} if len(solo) == 1 and solo[0]["dice"] == "altro" else {}))
    return out, smentiti


def dei_cambi(v, cambi: list[dict], smentisce: str, trovato: str = NEL_CONTROLLO) -> dict:
    """I refusi fra i cambi che la persona dichiara tali: ogni tratto che la pagina non smentisce, anche quello che il programma non sa confrontare. Uno che cambia solo uno spazio,
    o un'altezza, lo e' se non c'e' altro."""
    suoi = [t for c in cambi for t in tratti_del_cambio(v, c) if t["dice"] != "dopo"]
    return {(t["quali"].start, t["da_solo"]): refuso(v, t, smentisce, trovato) for t in [t for t in suoi if t["dice"] != "uguali"] or suoi}


def lo_spiega(refusi: list[dict], p: dict) -> bool:
    """Se una differenza dal PDF e' quella che un refuso corretto fa, e nient'altro: i suoi caratteri sono quelli che lui cambia, e cio' che il testo ha in piu' e' cio' che lui
    aggiunge. Di una formula che cambia in piu' modi non si dice: uno puo' essere una svista."""
    s, m = p.get("segno") or {}, SOLO.search(p.get("nota") or "")
    if s.get("altrove") is not None:
        return False
    if p.get("tipo") == "tabella":
        # della cella si sanno i due testi interi
        pdf, md = (visto(re.sub(r"\s+", " ", p.get(x) or ""), False) for x in ("pdf", "md"))
        return bool(pdf) and any(x.get("nel_pdf") and (z := x.get("posto")) and (nuovo := visto(z["paragrafo"][z["da"]:z["a"]], False)) and md.replace(nuovo, visto(z["stampato"], False), 1) == pdf for x in refusi)
    suoi = {(p["pagina"] - 1, n) for n in s.get("caratteri") or s.get("giallo") or ()}
    aggiunge = collections.Counter(m[2]) if m else collections.Counter()
    return any((z := x.get("lettere")) and (z["generi"] < 2 or not z["testo"].startswith("$")) and suoi <= z["cambia"] and (suoi or (p["pagina"] - 1, s.get("posto")) in z["accanto"])
               and not aggiunge - z["aggiunge"] for x in refusi)


def non_nominati(refusi: list[dict], detto: str) -> list[dict]:
    """I refusi dichiarati insieme che le parole della persona non nominano: possono essere una svista nella copia."""
    parole = re.sub(r"[\W_]", "", detto).lower()
    return [x for x in refusi if len(refusi) > 1 and (z := x.get("posto")) and not any(
        (y := re.sub(r"[\W_]|mathrm|text", "", w).lower()) and y in parole for w in (z["stampato"], z["paragrafo"][z["da"]:z["a"]]))]


# ---- un refuso che il testo ha gia' giusto

def posti_di(testo: str, tipo: str, segni: bool) -> list[int | None]:
    """Di ogni carattere che si vede di un paragrafo, dove sta scritto; niente dentro una formula, dove i comandi si sciolgono."""
    import verifica as VV
    if tipo == "formula" or testo.startswith("$$"):
        return [None] * len(visto(testo, segni, "formula"))
    if not segni:
        return [None if genere == "f" else q for genere, pezzi, _ in VV.segmenti_md(testo, tipo, collections.Counter()) for _, q in pezzi]
    corpo, inizio = VV.spoglia(testo, tipo)
    corpo, out, qui = VV.senza_indirizzi(corpo), [], 0
    for m in [*VV.DOLLARO.finditer(corpo), None]:
        out += [inizio + q for q in range(qui, m.start() if m else len(corpo)) for _ in con_i_segni(corpo[q])]
        if m:
            out += [None] * len(con_i_segni(VV.latex_visibile(m.group(1))))
            qui = m.end()
    return out


def con_le_lettere(testo: str, tipo: str, da: int, a: int, sue: str, segni: bool) -> str | None:
    """Il paragrafo con altri caratteri al posto di quelli fra da e a, contati fra quelli che si vedono, uno per uno; niente se sono di piu' o di meno, o non si sa dove
    scriverli: dentro una formula il posto si trova provando."""
    if a - da != len(sue):
        return None
    tutte = visto(testo, segni, tipo)
    for n, nuova in enumerate(sue, da):
        voluta = tutte[:n] + nuova + tutte[n + 1:]
        testo = next((t for q, x in enumerate(testo) if x == tutte[n] for t in [testo[:q] + nuova + testo[q + 1:]] if visto(t, segni, tipo) == voluta), None)
        if testo is None:
            return None
        tutte = voluta
    return testo


def com_e_stampato(v, p: dict) -> str | None:
    """Il paragrafo di un punto come la pagina lo stampa dove il punto dice, e altrove com'e' nel .md; niente se non si sa ricostruirlo. La pagina senza i caratteri
    del punto si allinea al testo, e da li' si sa dove lui sta: un errore della lettura in un altro posto del paragrafo non c'entra."""
    k, s, coppie = p["blocco_md"], p.get("segno") or {}, SOLO.findall(p.get("nota") or "")
    if not coppie or s.get("altrove") is not None:
        return None
    segni, tipo, testo = (p["nota"] or "").startswith(("segni ", "punteggiatura ")), v.elementi[k]["tipo"], v.md[k]
    posto = Posto(v, range(k, k + 1))
    pagina, dove, _ = posto.pagina(segni)
    tutto, inizio = posto.scritto(testo, segni)
    scritti = posti_di(testo, tipo, segni)
    fine = inizio + len(scritti)
    if len(tutto) < fine + len(FINE):
        return None
    suoi = {(p["pagina"] - 1, n) for n in s.get("caratteri") or ()}
    restano, uguale = [n for n, z in enumerate(dove) if z not in suoi], {}
    diversi = []
    for op, a, b, c, d in difflib.SequenceMatcher(None, "".join(pagina[n] for n in restano), tutto, autojunk=False).get_opcodes():
        if op == "equal":
            uguale.update({restano[a + q]: c + q for q in range(b - a)})
        elif c < d and inizio <= c and d <= fine:
            diversi.append((c, d))
    # dove la pagina ha cio' che il testo non ha
    file_ = [[n for _, n in g] for _, g in itertools.groupby(enumerate(n for n, z in enumerate(dove) if z in suoi), key=lambda x: x[1] - x[0])]
    cambi = [(uguale[g[0] - 1] + 1, uguale[g[-1] + 1], g) for g in file_ if g[0] - 1 in uguale and g[-1] + 1 in uguale]
    if len(cambi) != len(file_) or any(not inizio <= c <= d <= fine for c, d, _ in cambi):
        return None
    # e cio' che il testo ha e la pagina no: al posto di quello, o li' vicino, come in due lettere scambiate
    in_piu = collections.Counter("".join(x for _, x in coppie))
    in_piu -= collections.Counter("".join(tutto[c:d] for c, d, _ in cambi))
    vicino = [q for c, d, _ in cambi for q in (c, d)] or [uguale[n] for n in [next((n for n, z in enumerate(dove) if z == (p["pagina"] - 1, s.get("posto"))), None)] if n in uguale]
    for c, d in sorted(diversi, key=lambda x: min((abs(q - x[0]) for q in vicino), default=0)):
        sue = collections.Counter(tutto[c:d])
        if in_piu and not sue - in_piu and not any(x <= c and d <= y for x, y, _ in cambi):
            in_piu -= sue
            cambi.append((c, d, []))
    if in_piu or not cambi:
        return None
    for c, d, g in sorted(cambi, key=lambda x: (x[0], x[1]), reverse=True):
        nuovi, com_e = "".join(pagina[n] for n in g), visto(testo, segni, tipo)
        c, d = c - inizio, d - inizio
        prima, dopo = (scritti[c - 1] if c else -1), (scritti[d] if d < len(scritti) else len(testo))
        if None in (prima, dopo, *scritti[c:d]):
            nuovo = con_le_lettere(testo, tipo, c, d, nuovi, segni)
        elif not g:
            nuovo = testo[:scritti[c]] + testo[scritti[d - 1] + 1:]
        else:   # fuori da una formula vale cio' che la pagina ha fra i due vicini, spazi compresi
            x, y, (foglio, primo), (_, ultimo) = dove[g[0] - 1], dove[g[-1] + 1], dove[g[0]], dove[g[-1]]
            pg = v.pagina(foglio)
            stampato = "".join(pg.ch[n] for n in range(x[1] + 1 if x and x[0] == foglio else primo, y[1] if y and y[0] == foglio else ultimo + 1))
            nuovo = testo[:prima + 1] + re.sub(r"\s+", " ", "".join(z for z in stampato if z.isprintable() or z.isspace())) + testo[dopo:]
        if nuovo is None or visto(nuovo, segni, tipo) != com_e[:c] + nuovi + com_e[d:]:
            return None
        testo = nuovo
    return testo if testo != v.md[k] else None


def riga_stampata(p: dict) -> tuple[str, str] | None:
    """Di una riga di tabella, o di una cella, com'e' stampata e com'e' nel .md, se differiscono in un posto solo e dentro una cella: di due non si sa quale sia il refuso, e quale un
    errore della lettura; e dove una cella finisca la riga del PDF non lo dice, cosi' cio' che sta al confine puo' essere dell'una o dell'altra."""
    riga = " ".join((p.get("md") or "").split())
    pdf, md, scritti = visto(p.get("pdf") or "", False), visto(riga, False), posti_di(riga, "testo", False)
    if None in scritti or not md or pdf == md:
        return None
    celle = [len(re.findall(r"(?<!\\)\|", riga[:q])) for q in scritti]
    corto, di_piu = min(len(pdf), len(md)), abs(len(pdf) - len(md))
    testa = next((n for n in range(corto) if pdf[n] != md[n]), corto)
    coda = next((n for n in range(corto) if pdf[-1 - n] != md[-1 - n]), corto)
    if testa + coda >= corto and len(pdf) > len(md):
        # la pagina ha delle lettere in piu': «LLoss» dice lo stesso con la prima L o con la seconda, e una delle due sta dentro la cella
        dentro = [n for n in range(len(md) - coda, testa + 1) if (n == 0 or n == len(md) or celle[n - 1] == celle[n]) and 0 < len(md)]
        if len({celle[min(n, len(md) - 1)] for n in dentro}) != 1:
            return None
        n = dentro[0]
        q = scritti[n] if n < len(md) else scritti[-1] + 1
        return riga[:q] + pdf[n:n + di_piu] + riga[q:], riga
    if testa + coda >= corto:
        # la pagina ne ha di meno: mancano a una cella sola, che non sparisce
        posti = range(len(pdf) - coda, testa + 1)
        if len({celle[n] for m in posti for n in range(m, m + di_piu)}) != 1 or celle.count(celle[posti[0]]) == di_piu:
            return None
        return riga[:scritti[posti[0]]] + riga[scritti[posti[0] + di_piu - 1] + 1:], riga
    c, d, com_e = testa, len(md) - coda, pdf[testa:len(pdf) - coda]
    scambiate = sorted(com_e) == sorted(md[c:d])
    dentro = len(set(celle[max(0, c - 1):d + 1])) == 1
    una_sola = not any(o[0] == "equal" for o in difflib.SequenceMatcher(None, com_e, md[c:d], autojunk=False).get_opcodes())
    if len(set(celle[c:d])) != 1 or not (scambiate or dentro and una_sola):
        return None
    return riga[:scritti[c]] + com_e + riga[scritti[d - 1] + 1:], riga


def dalle_finestre(pdf: str, md: str, nota: str = "") -> tuple[str, str]:
    """Che cosa cambia fra il pezzo di pagina e il pezzo di .md che un punto porta, che possono cominciare e finire in due posti diversi, ed essere diversi anche altrove: vale
    la sola differenza che la nota del punto dice, perche' un'altra e' di un'altra voce. Se fra le parole non si ritrova, i due pezzi interi."""
    x, y = (re.sub("[□\\s]+", " ", z or "").strip().split(" ") for z in (pdf, md))
    ops, coppie = difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes(), SOLO.findall(nota)
    if coppie:
        di_qua, di_la = (collections.Counter("".join(z[k] for z in coppie)) for k in (0, 1))
        segni = nota.startswith(("segni ", "punteggiatura "))

        def la_dice(i: int, j: int, m: int, n: int) -> bool:
            p, q = (collections.Counter(solo_lettere(" ".join(z), segni)) for z in (x[i:j], y[m:n]))
            return x[i:j] != y[m:n] and p - q == di_qua - di_la and q - p == di_la - di_qua
        tratti = [o[1:] for o in ops if o[0] != "equal"]
        parole = [(i, i + 1, m, m + 1) for a, b, c, d in tratti if b - a > 1 or d - c > 1 for i in range(a, b) for m in range(c, d)]
        # due parole uguali vicine possono allinearsi con quella sbagliata: allora la coppia si cerca in tutto il pezzo
        ovunque = [(i, i + 1, m, m + 1) for i in range(len(x)) for m in range(len(y))]

        def tagliata(i: int, j: int, m: int, n: int) -> bool:
            """La prima e l'ultima parola di un pezzo possono essere tagliate, e sembrare un'altra."""
            p, q = " ".join(x[i:j]), " ".join(y[m:n])
            return (i == 0 or m == 0) and (p.endswith(q) or q.endswith(p)) or (j == len(x) or n == len(y)) and (p.startswith(q) or q.startswith(p))
        cambia = next((z for quali in (tratti, parole, ovunque) if (z := [o for o in quali if la_dice(*o) and not tagliata(*o)])), [])
        if len({(*x[i:j], "", *y[m:n]) for i, j, m, n in cambia}) != 1:
            return " ".join(x), " ".join(y)   # delle sole lettere non si saprebbe di quale parola sono
        cambia = cambia[:1]
    else:
        while ops and ops[0][0] != "equal" and len(ops) > 1:
            ops.pop(0)
        while ops and ops[-1][0] != "equal" and len(ops) > 1:
            ops.pop()
        cambia = [o[1:] for o in ops if o[0] != "equal"]
        if not cambia:
            return " ".join(x), " ".join(y)
    i, j, m, n = cambia[0][0], cambia[-1][1], cambia[0][2], cambia[-1][3]
    if i == j or m == n:   # una parola in piu', o in meno: con quelle accanto
        i, j, m, n = max(0, i - 1), j + 1, max(0, m - 1), n + 1
    return " ".join(x[i:j]), " ".join(y[m:n])


def voci_di(x: dict) -> set[str]:
    """I codici dei punti che un refuso gia' giusto nel testo spiega: uno, o due se la verifica ne ha aperto uno per ogni meta' di uno scambio."""
    return {y for y in (x.get("voce"), *(x.get("altre_voci") or ())) if y}


def nella_pagina(p: dict, segno: dict | None) -> list[int] | None:
    """Dove sta un punto nella pagina, come il «dove» di un refuso: la pagina, e il primo e l'ultimo dei suoi caratteri, o quelli accanto se la pagina li' non ha niente. segno sono quelli della verifica, o come lei li scrive."""
    s = segno or {}
    suoi = [q[0] if isinstance(q, list) else q for q in (*(s.get("caratteri") or ()), *(s.get("cella") or ()), *([s["posto"]] if s.get("posto") is not None else ()))]
    di_accanto = [] if s.get("caratteri") or s.get("cella") else [True]
    return [int(p["pagina"]) - 1, min(suoi), max(suoi), *di_accanto] if suoi and str(p.get("pagina") or "").isdigit() and s.get("altrove") is None else None


def con_il_gemello(v, p: dict) -> tuple[dict, list[str]]:
    """Il punto insieme all'altra sua meta', e il codice di lei: di due lettere scambiate in fondo a una parola, «teh», la verifica ne apre uno per quella che manca e uno per quella di
    troppo, e da uno solo la parola verrebbe com'e' stampata per meta'. Sono lo stesso refuso solo se insieme non tolgono e non aggiungono niente: un'altra differenza della stessa parola
    puo' essere un errore della lettura, e ha la sua domanda."""
    def dove(q: dict) -> list[int]:
        s = q.get("segno") or {}
        return [] if s.get("altrove") is not None or q.get("tipo") == "tabella" else sorted({*(s.get("caratteri") or ()), *([s["posto"]] if s.get("posto") is not None else ())})

    def lettere(*quali: dict) -> list[collections.Counter]:
        coppie = [x for q in quali for x in SOLO.findall(q.get("nota") or "")]
        return [collections.Counter("".join(x[k] for x in coppie)) for k in (0, 1)]
    qui, di_segni = dove(p), (p.get("nota") or "").split("solo", 1)[0]
    if not qui or lettere(p)[0] == lettere(p)[1]:
        return p, []
    ch = v.pagina(p["pagina"] - 1).ch
    for q in getattr(v, "punti", ()):
        if q["id"] != p["id"] and (q.get("blocco_md"), q["pagina"], (q.get("nota") or "").split("solo", 1)[0]) == (p["blocco_md"], p["pagina"], di_segni) and (li := dove(q)) \
                and lettere(p, q)[0] == lettere(p, q)[1] and not any(c.isspace() for c in ch[min(qui[0], li[0]):max(qui[-1], li[-1]) + 1]):
            segni = [x["segno"] for x in (p, q)]
            return dict(p, nota=f"{p['nota']}; {q['nota']}", segno={"caratteri": sorted({n for s in segni for n in s.get("caratteri") or ()}),
                                                                       "posto": next((s["posto"] for s in segni if s.get("posto") is not None), None)}), [q["id"]]
    return p, []


def parola_con(v, k: int, foglio: int, n: int) -> tuple[int, int, str] | None:
    """Dove sta, nel paragrafo k, la parola, il numero o la formula che porta il carattere n della pagina, e com'e' stampata: cio' che la pagina ha con le stesse lettere, spazi
    compresi. Niente se la pagina non le ha di fila."""
    testo, posto = v.md[k], Posto(v, range(k, k + 1))
    pagina, dove, _ = posto.pagina(False)
    tutto, inizio = posto.scritto(testo, False)
    scritti, qui = posti_di(testo, v.elementi[k]["tipo"], False), next((i for i, z in enumerate(dove) if z == (foglio, n)), None)
    j = next((b + qui - a - inizio for a, b, quanti in difflib.SequenceMatcher(None, pagina, tutto, autojunk=False).get_matching_blocks() if qui is not None and a <= qui < a + quanti), None)
    if j is None or not 0 <= j < len(scritti):
        return None
    if scritti[j] is not None:
        da, a = next(m.span() for m in re.finditer(r"\S+", testo) if m.start() <= scritti[j] < m.end())
        parola = testo[da:a].lstrip("([«")
        da = a - len(parola)
        a, prima = da + len(parola.rstrip(".,;:)]»")), sum(1 for q in scritti[:j] if q is not None and q >= da)
    else:   # dentro una formula: fra quelle che stanno di fila si conta fino alla sua
        prima = j - next((i + 1 for i in range(j - 1, -1, -1) if scritti[i] is not None), 0)
        da_li = next((scritti[i] for i in range(j - 1, -1, -1) if scritti[i] is not None), -1)
        da, a = 0, 0
        for m in FORMULE.finditer(testo, da_li + 1):
            da, a, quante = *m.span(), len(visto(m[0], False))
            if prima < quante:
                break
            prima -= quante
    lettere = visto(testo[da:a], False)
    suoi = dove[qui - prima:qui - prima + len(lettere)]
    if not lettere or pagina[qui - prima:qui - prima + len(lettere)] != lettere or None in suoi or {z[0] for z in suoi} != {foglio}:
        return None
    return da, a, " ".join("".join(c for c in v.pagina(foglio).ch[min(suoi)[1]:max(suoi)[1] + 1] if c.isprintable() or c.isspace()).split())


def gia_giusti(v, punti: list[dict], smentisce: str, trovato: str = NEL_CONTROLLO) -> dict:
    """I refusi che la pagina stampa e che il testo non ha, perche' la lettura ha gia' scritto la forma giusta: dai punti che la verifica apre li'. Di una lettera, una parola o un
    segno si ricostruisce il paragrafo com'e' stampato; di un indice stampato sulla riga la parola che lo porta; di una tabella la riga, o la cella. Che cosa la pagina stampa in tutta la
    parola lo dice lei, anche dove il punto ne spiega un pezzo solo, e il resto e' un errore della lettura che ha la sua voce."""
    out: dict = {}
    for p in punti:
        k, s = p.get("blocco_md"), p.get("segno") or {}
        if k is None:
            continue
        di_tabella, (intero, altre) = p.get("tipo") == "tabella", con_il_gemello(v, p)
        com_era, testo = (com_e_stampato(v, intero), v.md[k]) if not di_tabella else riga_stampata(p) or (None, "")
        n = next(iter(s.get("caratteri") or ()), s.get("posto"))
        posto = None if di_tabella else Posto(v, range(k, k + 1))
        if com_era and testo:
            tratti = tratti_fra(com_era, testo)
            uno, altro = (z.strip() for z in (com_era[tratti[0][0]:tratti[0][1]], testo[tratti[0][2]:tratti[0][3]])) if tratti else ("", "")
            if len(tratti) != 1 or uno and altro and not (uno.startswith("$") or altro.startswith("$")) and re.search(r"\s", uno + altro):
                continue   # cambia piu' di una parola: un refuso e un errore della lettura attaccati, e quale sia l'uno non si sa
            da, a, stampato = tratti[0][2], tratti[-1][3], com_era[tratti[0][0]:tratti[-1][1]]
            letto = posto.stampa(testo, da, a) if posto else None
            if letto and che_cosa_porta("".join(c for c, _ in letto[1]), stampato, testo[da:a], posto.tipo) == "altro":
                stampato = con_gli_spazi(stampato or testo[da:a], (posto.in_formula(testo, da, a, letto[1]) if "$" in testo[da:a] else None) or letto[0])
                com_era = testo[:da] + stampato + testo[a:]
            detto = si_stampa(posto, [(testo, (da, a))], stampato, com_era, testo, "prima")
            if di_tabella:   # il posto nella tabella intera
                qui = v.md[k].find(testo)
                da, a = (qui + da, qui + a) if qui >= 0 else (0, len(v.md[k]))
        elif "nel PDF è" in (p.get("nota") or "") and not di_tabella and n is not None and (sua := parola_con(v, k, p["pagina"] - 1, n)):
            da, a, stampato = sua   # un indice che la pagina stampa sulla riga
            letto = posto.stampa(v.md[k], da, a)
            stampato = letto[0] if letto and letto[0] else stampato
            detto = {"stampa": stampato, "testo": v.md[k][da:a], "letta": bool(letto)}
        else:
            continue
        suo = {"blocco": k, "paragrafo": v.md[k], **posto_di(v.md[k], da, a, stampato)}
        # di due punti della stessa parola il refuso e' uno
        gia = next((x for x in out.values() if x["posto"] == suo), None)
        if gia:
            gia["altre_voci"] = sorted((voci_di(gia) | {p["id"], *altre}) - {gia["voce"]})
            continue
        out[k, p["id"]] = dict(refuso(v, {"pagina": p["pagina"], "dice": "prima", "voce": p["id"], "posto": suo, "dove": letto[2] if letto else nella_pagina(p, s), **detto},
                                      smentisce, trovato), **({"altre_voci": altre} if altre else {}))
    return out


def delle_voci(d, v, voci: list[str], dopo=None, ora: dict[str, dict] | None = None) -> tuple[dict, list[str]]:
    """I refusi che i lettori hanno detto delle voci di cui si parla, dove il testo ha gia' la forma giusta: lo stesso «sì» le chiude, e la persona lo legge prima. dopo e' la verifica
    del testo nuovo, e ora dice di ogni punto di prima quale sia li': cio' che la pagina stampa, e che cosa dice il testo, si legge in quello. Se dal punto non si sa ricostruire, valgono i
    due pezzi che lui porta, e il messaggio dice che il confronto non c'e'. A parte, le ragioni di quelli di cui nel testo nuovo non resta la differenza: li' torna com'e' stampato."""
    out: dict = {}
    tornano: list[str] = []
    if not any(x.startswith("p:") for x in voci):
        return out, tornano
    import rilettura as L
    punti = L.dei_punti(d)
    for q in v.punti:
        detto = (punti.get(q["id"]) or {}).get("refuso") if f"p:{q['id']}" in voci else None
        if not detto or any(q["id"] in voci_di(x) for x in out.values()):
            continue
        p = q if ora is None else ora.get(q["id"])
        if p is None:
            tornano.append(detto["perche"])
            continue
        suoi = gia_giusti(dopo or v, [p], detto["perche"], di_chi(detto["lettori"]))
        di_prima = {y["id"]: i for i, y in (ora or {}).items()}   # le voci hanno il codice che la persona conosce
        for chiave, x in suoi.items():
            sue = [di_prima.get(i, i) for i in [x["voce"], *(x.get("altre_voci") or ())]]
            if gia := next((y for y in out.values() if y.get("posto") and y["posto"] == x["posto"]), None):   # un altro punto della stessa parola: il refuso e' uno
                gia["altre_voci"] = sorted(voci_di(gia) | {q["id"], *sue, *voci_di(x)} - {gia["voce"]})
                continue
            # di uno scambio un lettore puo' aver detto una meta', e l'altro l'altra
            out[chiave] = dict(x, voce=q["id"], trovato=di_chi([y for i in dict.fromkeys(sue) for y in ((punti.get(i) or {}).get("refuso") or {}).get("lettori", ())]))
            if altre := sorted(({*sue, *voci_di(x)}) - {q["id"]}):
                out[chiave]["altre_voci"] = altre
        if not suoi:
            stampa, testo = dalle_finestre(p.get("pdf") or "", p.get("md") or "", p.get("nota") or "")
            x = refuso(v, {"pagina": p["pagina"], "stampa": stampa, "testo": testo, "dice": "", "voce": q["id"], "posto": None}, detto["perche"], di_chi(detto["lettori"]))
            out[p.get("blocco_md"), p["id"]] = dict({y: z for y, z in x.items() if y != "posto"}, **({"altre_voci": [p["id"]]} if p["id"] != q["id"] else {}))
    return out, list(dict.fromkeys(tornano))


def insieme(dei_lettori: dict, della_persona: dict) -> list[dict]:
    """I refusi che dicono i lettori e quelli che dichiara la persona, ognuno una volta. Dello stesso tratto, o di un pezzo del suo che un lettore ha detto, valgono le parole di lei, e chi
    l'ha trovato sono loro: cio' che lei dichiara si dichiara tutto."""
    def ne_parla(chiave: tuple, x: dict, k: int, prima: str, y: dict) -> bool:
        a, b = x.get("posto"), y.get("posto")
        return bool(a and b and a["blocco"] == b["blocco"] and a["da"] < b["a"] and b["da"] < a["a"] or not b and k == chiave[0] and stretta(prima) in stretta(x.get("era", x["stampa"])))
    di_lei = []
    for chiave, x in della_persona.items():
        suoi = [y for (k, prima), y in dei_lettori.items() if (k, prima) == chiave or ne_parla(chiave, x, k, prima, y)]
        di_lei.append((dict(x, trovato=suoi[0]["trovato"]) if suoi else x, suoi))
    return [*(y for y in dei_lettori.values() if not any(y is z for _, suoi in di_lei for z in suoi)), *(x for x, _ in di_lei)]


def che_si_rimettono(ragioni: list[str]) -> list[str]:
    """Di una correzione che scrive com'e' stampato cio' che un lettore ha detto un refuso dell'autore, gia' giusto nel testo: la persona legge anche lui, prima di decidere."""
    return ["Attenzione, qui i lettori non sono d'accordo. Per uno il testo era già giusto, e a sbagliare è la pagina: " + x.rstrip(". ") + ". Con il tuo «sì» nel testo torna com'è stampato." for x in ragioni]


# ---------------------------------------------------------------- come si dice alla persona

def accorciati(p: str, q: str) -> tuple[str, str]:
    """Due testi che si dicono in poche parole, quando sono lunghi: di ognuno il pezzo che cambia, con cio' che gli sta accanto. I primi caratteri possono essere uguali, e non
    direbbero che cosa cambia."""
    if max(len(p), len(q)) <= A_PAROLE:
        return p, q
    if not p or not q:
        return tuple(x if len(x) <= A_PAROLE else x[:A_PAROLE].rstrip() + "…" for x in (p, q))
    a, b = (re.findall(r"\[(?:apice|pedice)(?:[^\[\]]|\[[^\[\]]*\])*\]|\s+|[^\W_]+|.", x, re.S) for x in (p, q))   # ne' una parola ne' un indice detto a parole, «[pedice o]», si tagliano
    prima = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    dopo = next((n for n, (x, y) in enumerate(zip(reversed(a[prima:]), reversed(b[prima:]))) if x != y), min(len(a), len(b)) - prima)
    da, al = prima, dopo   # quanti pezzi restano fuori in testa e in coda
    lungo = lambda: max(len("".join(x[da:len(x) - al])) for x in (a, b))  # noqa: E731
    while da or al:
        # si allarga dal lato che ne ha gia' presi di meno, finche' ci sta
        lati = sorted((x for x in ((prima - da, "da"), (dopo - al, "al")) if (da if x[1] == "da" else al)))
        lato = next((x for _, x in lati if lungo() + len(a[da - 1] if x == "da" else a[len(a) - al]) <= A_PAROLE), None)
        if lato is None:
            break
        da, al = da - (lato == "da"), al - (lato == "al")
    fuori = ("…" * bool(da), "…" * bool(al))
    return tuple(fuori[0] + (y if len(y := "".join(x[da:len(x) - al]).strip()) <= A_PAROLE else y[:A_PAROLE].rstrip() + "…").strip() + fuori[1] for x in (a, b))


def che_cosa_diventa(x: dict, gia_nel_testo: bool = False) -> str:
    """Un refuso in poche parole, senza LaTeX: che cosa stampa la pagina, e che cosa dice il testo. Se il testo di prima portava anche un errore della lettura, le tre forme."""
    import rilettura as L
    era = x.get("era", x["stampa"])
    p, q = accorciati(*L.cambia_in(x["stampa"], x["testo"])) if x["stampa"] else ("", "")
    prima, dopo = accorciati(*L.cambia_in(era, x["testo"]))
    if gia_nel_testo:
        return (f"la pagina stampa «{p}», il testo ha «{q}»" if q else f"la pagina stampa «{p}», il testo no") if x["stampa"] else (
            f"il testo aveva «{prima}», e adesso ha «{dopo}»" if prima else f"il testo ha «{dopo}»")
    cambia = f"«{prima}» diventa «{dopo}»" if dopo else f"«{prima}» si toglie"
    return f"la pagina stampa «{p}», e nel testo {cambia}" if x["stampa"] and solo_lettere(x["stampa"], True) != solo_lettere(era, True) else cambia


def a_parole(refusi: list[dict], gia_nel_testo: bool = False) -> list[str]:
    """Le righe del messaggio che dicono i refusi alla persona, prima del testo di prima e di dopo: ognuno con cio' che cambia, perche' lei veda che cosa dichiara, e con
    cio' che lo smentisce. gia_nel_testo: il testo ha gia' la forma giusta, e il refuso si dichiara soltanto."""
    if not refusi:
        return []

    def perche(x: dict) -> str:
        frase = x["smentisce"].strip()
        frase = (frase[:1].upper() + frase[1:]).rstrip(".") + "."
        if x.get("passo_non_ritrovato"):
            frase += " Il passo citato il programma non lo ritrova nel documento: guardalo sulla pagina."
        if not x["nel_pdf"]:
            frase += " Che la pagina stampi così lo dice chi l'ha guardata: il programma qui non lo sa confrontare."
        return frase
    lo, quanti = ("lo", "Un refuso dell'autore") if len(refusi) == 1 else ("li", f"{len(refusi)} refusi dell'autore")
    dopo = (f"Il testo {lo} corregge già: lì il .md è diverso dal PDF di proposito, e con il tuo «sì» il certificato lo dirà." if gia_nel_testo else
            f"Con il tuo «sì» il testo {lo} corregge: lì il .md sarà diverso dal PDF di proposito, e il certificato lo dirà.")
    ragioni = list(dict.fromkeys(map(perche, refusi)))
    if len(ragioni) == 1:
        return [f"**{quanti}: {'; '.join(che_cosa_diventa(x, gia_nel_testo) for x in refusi)}.** {ragioni[0]} {dopo}", ""]
    return [f"**{quanti}.** {dopo}", "", *(f"- {(y := che_cosa_diventa(x, gia_nel_testo))[:1].upper() + y[1:]}. {perche(x)}" for x in refusi), ""]


# ---------------------------------------------------------------- il certificato

def nel_pezzo(prima: str, stampato: str, dopo: str) -> str | None:
    """Di una formula, o di una parola, con un refuso corretto, che poi cambia in un altro punto, com'era stampata: quella di dopo con i segni del refuso al loro posto. Niente se il cambio
    tocca anche loro, o se dopo e' un'altra formula, o un'altra parola. prima e' il pezzo con il refuso corretto, stampato lo stesso con il refuso. Gli spazi non contano. Un numero e' tutto
    uno: se ne cambia una cifra e' un altro."""
    formula = all(x.startswith("$") for x in (stampato, prima, dopo))
    if not formula and not all(re.fullmatch(r"[^\W\d_]{3,}", x) for x in (stampato, prima, dopo)):
        return None
    p, q, r = ([x for x in (SEGNI_DI_FORMULA if formula else re.compile(".")).finditer(y) if x[0].strip()] for y in (stampato, prima, dopo))
    di_p, di_q, di_r = ([x[0] for x in y] for y in (p, q, r))
    s = difflib.SequenceMatcher(None, di_q, di_r, autojunk=False)
    if s.ratio() < (SOMIGLIA if formula else STESSA_PAROLA):
        return None
    uguali = {a + n: b + n for a, b, quanti in s.get_matching_blocks() for n in range(quanti)}
    for op, i, j, m, n in reversed(difflib.SequenceMatcher(None, di_p, di_q, autojunk=False).get_opcodes()):
        if op == "equal":
            continue
        # i segni del refuso, o i due accanto a cio' che lui toglie, stanno ancora di fila; in testa e in fondo a una parola non c'e' niente accanto
        suoi = [uguali.get(x, len(di_r) if x == len(di_q) else x if x < 0 else None) for x in (range(m, n) if m < n else (m - 1, m))]
        if None in suoi or suoi != list(range(suoi[0], suoi[0] + len(suoi))):
            return None
        da, al = (r[suoi[0]].start(), r[suoi[-1]].end()) if m < n else ((r[suoi[0]].end() if suoi[0] >= 0 else 0),) * 2
        com_era = stampato[p[i].start():p[j - 1].end()] if i < j else ""
        # un comando non si attacca alla lettera che lo segue
        dopo = dopo[:da] + " " * bool(re.search(r"\\[A-Za-z]+$", dopo[:da]) and com_era[:1].isalpha()) + com_era + dopo[al:]
    return dopo


def fra(stampa: str, approvato: str, adesso: str, segni: bool = True) -> bool:
    """Se cio' che il testo dice adesso sta fra cio' che la pagina stampa e cio' che la persona ha approvato: e' diverso dalla pagina solo dove lei sa che lo e'. Di «absorbtion» corretto
    con una svista in «absorpton», «absorption» si', e «adsorption» no: quella «d» la pagina non l'ha, e nessuno l'ha approvata."""
    import rilettura as L
    s, t, w = (solo_lettere(x, segni) for x in (stampa, approvato, adesso))
    return L.passi(s, t) == L.passi(s, w) + L.passi(w, t)


def segui(prima: str, da: int, a: int, dopo: str, stampato: str = "") -> tuple[int, int, str] | None:
    """Dove sta in dopo il tratto da-a di prima, se il testo intorno e' cambiato, e com'era stampato; niente se e' cambiato lui, o se e' tornato com'era. Il tratto e' una formula o una
    parola intera: se ne cambia un altro punto il refuso c'e' ancora. Di cio' che si era tolto resta il posto, e se li' si scrive qualcosa non e' piu' quello."""
    sposta = 0
    for p0, p1, q0, q1 in tratti_fra(prima, dopo, uniti=False):
        if da == a == p0 == p1:
            return None
        if p1 <= da:
            sposta = q1 - p1
        elif p0 >= a:
            break
        elif p0 > da or p1 < a:
            return None
        elif dice_lo_stesso(prima[p0:p1], dopo[q0:q1], prima[p0:da] + stampato + prima[a:p1]):   # la stessa formula, scritta in un altro modo
            return q0, q1, stampato
        else:
            sue = []
            for m in re.finditer(rf"{FORMULE.pattern}|[^\W\d_]+", dopo[q0:q1], re.S):
                com_era = nel_pezzo(prima[da:a], stampato, m[0]) or (stampato if len(m[0]) >= CORTA and m[0] != stampato and fra(stampato, prima[da:a], m[0]) else None)
                sue += [(q0 + m.start(), q0 + m.end(), com_era)] if com_era else []
            return sue[0] if len(sue) == 1 else None
    da, a = da + sposta, a + sposta
    # di una parola stampata due volte la copia tolta torna accanto a quella che resta, senza toccarla
    parole = dopo[da:a].split()
    doppia = r"\s+".join(map(re.escape, parole * 2))
    if parole and stampato.split() == parole * 2 and any(m.start() < a and m.end() > da for m in re.finditer(rf"(?<![^\W_]){doppia}(?![^\W_])", dopo)):
        return None
    return da, a, stampato


def visto_uguale(x: str, y: str) -> bool:
    try:
        return x.strip() != "" and visto(x, True) == visto(y, True)
    except ImportError:   # senza le librerie dei PDF una formula non si scioglie
        return False


def dice_lo_stesso(x: str, y: str, stampato: str) -> bool:
    """Se due testi dicono lo stesso, scritto in due modi. Di un refuso che cambia solo uno spazio o un'altezza la forma giusta e quella stampata si vedono uguali: li' conta
    com'e' scritto, salvo le graffe e gli spazi di una formula."""
    def scritto(z: str) -> str:
        return re.sub(r"[{}\s]", "", z) if "$" in z else " ".join(z.split())
    return visto_uguale(x, y) and (scritto(x) == scritto(y) or not visto_uguale(x, stampato))


def dov_e_adesso(z: dict, dal: int, riscritture: list[dict], blocchi: list[str]) -> dict | None:
    """Il posto di un refuso corretto nel testo di adesso, dopo le riscritture venute dopo la numero dal; niente se il testo non porta piu' la correzione, o non si sa dove
    sia finita. blocchi sono i paragrafi del .md."""
    return il_posto(z, dal, riscritture, blocchi)[0]


def il_posto(z: dict, dal: int, riscritture: list[dict], blocchi: list[str]) -> tuple[dict | None, bool]:
    """Il posto di un refuso corretto, come dov_e_adesso; e, se non c'e', se il testo e' tornato com'era stampato: allora non c'e' niente da dichiarare, e se no un refuso
    approvato si e' perso, e qualcuno lo deve sapere.
    Il paragrafo si segue riscrittura per riscrittura, dal suo numero e dal suo testo. Se prima di una ne manca un'altra, che la persona ha annullato, i paragrafi possono essere stati contati
    con lei dentro, e il numero non dice piu' qual e' il suo: lo dice il testo. Un paragrafo tolto da una parte e aggiunto dall'altra si e' spostato."""
    if not z["paragrafo"]:   # un paragrafo tolto, doppio: e' tornato se adesso ce n'e' uno di piu'
        return (dict(z), False) if blocchi.count(z["stampato"].strip()) <= z.get("restano", 0) else (None, True)
    # l'ultimo testo che porta la correzione, e dove sta; il paragrafo com'e' dopo ogni riscrittura, che puo' non portarla piu'
    k, buono, adesso, c_e, noti = z["blocco"], (z["paragrafo"], z["da"], z["a"], z["stampato"]), z["paragrafo"], True, {r.get("n") for r in riscritture}

    def porta(buono: tuple[str, int, int, str], dopo: str) -> tuple[tuple[str, int, int, str], int] | None:
        """La correzione dopo un cambio, nel paragrafo che la porta, e di quanti paragrafi e' andato avanti."""
        q, inizio = segui(*buono[:3], dopo, buono[3]), 0
        for n, x in enumerate(dopo.split("\n\n") if q else ()):
            if q[1] <= inizio + len(x):
                return ((x, q[0] - inizio, q[1] - inizio, q[2]), n) if q[0] >= inizio else None
            inizio += len(x) + 2
        return None

    def somiglia(x: str, y: str) -> float:
        s = difflib.SequenceMatcher(None, x, y, autojunk=False)
        return s.ratio() if s.quick_ratio() >= SOMIGLIA else 0.0
    for r in sorted((r for r in riscritture if (r.get("n") or 0) > dal), key=lambda r: r["n"]):
        cambi, avanti, vanno = sorted(r.get("cambi") or (), key=lambda c: c["blocco"]), 0, []
        for c in cambi:   # dove comincia ogni cambio nel testo di dopo
            vanno.append(c["blocco"] + avanti)
            avanti += len(c["dopo"]) - len(c["prima"])
        dopo_ = [(j, i, vanno[j] + i, x) for j, c in enumerate(cambi) for i, x in enumerate(c["dopo"])]
        si_conta = all(n in noti for n in range(1, r["n"]))
        suo = min(((abs(c["blocco"] + n - k), m, n) for m, c in enumerate(cambi) for n, x in enumerate(c["prima"]) if (c["blocco"] + n == k if si_conta else x == adesso)), default=None)
        # una correzione che non c'e' piu' torna solo se il suo paragrafo torna tale e quale
        if not c_e and (torna := next((q for *_, q, x in dopo_ if x == buono[0]), None)) is not None:
            k, adesso, c_e = torna, buono[0], True
            continue
        if suo is None:   # non lo tocca
            k += sum(len(c["dopo"]) - len(c["prima"]) for c in cambi if c["blocco"] + len(c["prima"]) <= k)
            continue
        _, m, n = suo
        c, era = cambi[m], adesso
        if c_e and c["prima"][n] != buono[0] and (q := segui(*buono[:3], c["prima"][n], buono[3])):   # cambiato intanto fuori dalle riscritture
            buono = c["prima"][n], *q
        if len(c["prima"]) == len(c["dopo"]):
            fatto, k, adesso = porta(buono, c["dopo"][n]) if c_e else None, vanno[m] + n, c["dopo"][n]
        else:   # diviso, unito, tolto: si guarda come un testo solo
            inizio = len("\n\n".join(c["prima"][:n])) + 2 * bool(n)
            fatto = porta(("\n\n".join(c["prima"]), buono[1] + inizio, buono[2] + inizio, buono[3]), "\n\n".join(c["dopo"])) if c_e and c["prima"][n] == buono[0] else None
            k, adesso = vanno[m], c["dopo"][0] if len(c["dopo"]) == 1 else ""
        if c_e and fatto is None:   # spostato: sta fra i paragrafi che la stessa riscrittura aggiunge altrove
            altrove = sorted((-somiglia(buono[0], x), abs(q - k), q, x) for j, i, q, x in dopo_ if (j, i) != (m, n) or len(c["prima"]) != len(c["dopo"]))
            fatto, k = next(((f, q) for quanto, _, q, x in altrove if -quanto >= SOMIGLIA and (f := porta(buono, x))), (None, k))
        elif not c_e and adesso == "":   # anche senza la correzione il paragrafo si segue, per sapere se e' com'era stampato
            k, adesso = next(((q, x) for *_, q, x in dopo_ if x == era), (k, next((x for x in c["dopo"] if era in x), "")))
        c_e = c_e and fatto is not None
        if c_e:
            buono, k = fatto[0], k + fatto[1]
            adesso = buono[0]
    posti = sorted((abs(j - k), j) for j, b in enumerate(blocchi) if b == adesso)
    if not posti and adesso:   # cambiato fuori dalle riscritture
        posti = sorted((-somiglia(adesso, b), j) for j, b in enumerate(blocchi) if somiglia(adesso, b) >= SOMIGLIA)[:1]
    if c_e and posti and (fatto := porta(buono, blocchi[posti[0][1]])):
        testo, da, a, stampato = fatto[0]
        return {"blocco": posti[0][1], "paragrafo": testo, "da": da, "a": a, "stampato": stampato}, False
    testo, da, a, stampato = buono
    com_era = testo[:da] + stampato + testo[a:]
    return None, bool(posti) and segui(com_era, da, da + len(stampato), blocchi[posti[0][1]], testo[da:a]) is not None


def solo_lettere(testo: str, segni: bool = False) -> str:
    """Le lettere e le cifre che si vedono di un testo, o anche i segni; senza le librerie dei PDF, com'e' scritto."""
    try:
        return visto(testo, segni)
    except ImportError:
        return re.sub(r"[\s_]" if segni else r"[\W_]", "", testo)


def lo_stesso_posto(prima: str, q: int, dopo: str, inizio: bool) -> int:
    """Dove sta in dopo il posto q di prima, l'inizio o la fine di un pezzo che puo' essere cambiato anche lui."""
    qui = q
    for p0, p1, q0, q1 in tratti_fra(prima, dopo, uniti=False):
        if p1 <= q and (inizio or p0 < q):
            qui = q + q1 - p1
        elif p0 < q < p1 or inizio and p0 == q < p1:
            qui = q0 if inizio else q1
    return qui


def che_si_mostra(era: dict, z: dict) -> tuple[str, str]:
    """Di un refuso corretto, il pezzo che si mostra, con le parole accanto: com'era quando la persona l'ha approvato, e com'e' nel paragrafo di z."""
    prima, dopo = era["paragrafo"], z["paragrafo"]
    t = tratto_da_dire(prima[:era["da"]] + era["stampato"] + prima[era["a"]:], prima)
    di_qua, di_la = (max(0, era["da"] - t[2]), max(0, t[3] - era["a"])) if t else (0, 0)
    # contano quelle vicine: di un paragrafo diviso ne resta una parte
    a, b, c, e = prima[:era["da"]][-di_qua - A_PAROLE:], dopo[:z["da"]][-di_qua - A_PAROLE:], prima[era["a"]:][:di_la + A_PAROLE], dopo[z["a"]:][:di_la + A_PAROLE]
    testo = " ".join((b[lo_stesso_posto(a, len(a) - di_qua, b, True):] * bool(di_qua) + dopo[z["da"]:z["a"]] + e[:lo_stesso_posto(c, di_la, e, False)] * bool(di_la)).split())
    return " ".join(prima[era["da"] - di_qua:era["a"] + di_la].split()), testo


def senza_gli_altri(z: dict, altri: list[dict]) -> dict:
    """Il posto z in un paragrafo dove gli altri refusi corretti sono com'erano stampati: cio' che resta diverso dalla pagina e' di z, o non l'ha approvato nessuno."""
    p, da, a, fatti = z["paragrafo"], z["da"], z["a"], []
    # dalla fine, e di due che cominciano nello stesso posto prima quello che ha del testo: cio' che si era tolto torna davanti a lui
    for y in sorted((y for y in altri if y["a"] <= z["da"] or y["da"] >= z["a"]), key=lambda y: (-y["da"], -y["a"])):
        if any((y["da"], y["a"]) == x or max(y["da"], x[0]) < min(y["a"], x[1]) for x in fatti):   # lo stesso refuso, dichiarato due volte, si rimette una volta sola
            continue
        fatti.append((y["da"], y["a"]))
        p = p[:y["da"]] + y["stampato"] + p[y["a"]:]
        if y["a"] <= z["da"]:
            da, a = (q + len(y["stampato"]) - (y["a"] - y["da"]) for q in (da, a))
    return dict(z, paragrafo=p, da=da, a=a)


def com_e_adesso(x: dict, z: dict, altri: list[dict] = []) -> tuple[dict, str]:
    """Un refuso che si ritrova in z, in un paragrafo che e' cambiato ancora, con cio' che il testo dice li' adesso; e se si e' perso. Che cosa stampa la pagina non cambia con il testo: se
    adesso il testo ne e' diverso anche dove la persona non ha approvato niente, quel refuso non spiega piu' la differenza. altri sono i posti degli altri refusi approvati di quel paragrafo:
    anche la loro differenza lei la sa."""
    detto, testo = che_si_mostra(x["posto"], z)
    if detto != " ".join(x["testo"].split()):   # si dice un pezzo solo di quella formula, quello che un lettore ha chiamato refuso
        return x, "" if stretta(x["testo"]).strip("$ ") in stretta(testo) else "perso"
    if x.get("nel_pdf") and x["stampa"] and not any(fra(x["stampa"], x["testo"], y, bool(x.get("letta"))) for y in (testo, *([che_si_mostra(x["posto"], senza_gli_altri(z, altri))[1]] if altri else []))):
        return x, "perso"
    # dove i segni di una formula non si sono letti sulla pagina, uno corretto dopo vale anche per la stampa
    stampa = nel_pezzo(x["testo"], x["stampa"], testo) if x["stampa"].startswith("$") and not x.get("letta") else None
    return dict(x, testo=testo, **({"stampa": stampa} if stampa else {})), ""


def nello_stesso_posto(x: dict, y: dict) -> bool:
    """Se due refusi stanno nello stesso posto della pagina, che non cambia mai, comunque cambi il testo. Di cio' che la pagina non ha, il posto e' fra i due caratteri accanto, che possono
    essere di un altro refuso: toccarsi non basta, deve starci dentro."""
    a, b = x.get("dove"), y.get("dove")
    if not (a and b and a[0] == b[0] and a[1] <= b[2] and b[1] <= a[2]):
        return False
    if len(a) == len(b) == 3:
        return True
    if len(a) > 3 and len(b) > 3:   # due vuoti ai due lati di un carattere solo si toccano, e sono due
        return a[1:3] == b[1:3] or a[1] < b[2] and b[1] < a[2] or a[1] == a[2] or b[1] == b[2]
    (_, da, al, *_), (_, m, n) = (a, b) if len(a) > 3 else (b, a)
    return m < da == al < n or da < al and (m <= da and al <= n or da < m and n < al)


def seguiti(riscritture: list[dict], testo: str | None) -> list[tuple[dict, str]]:
    """Ogni refuso delle riscritture approvate, con chi l'ha approvato e quando, e che cosa ne e' nel testo di adesso: vuoto, il testo porta ancora la correzione; «tornato», e' di
    nuovo com'e' stampato, e non c'e' niente da dichiarare; «perso», il suo posto e' cambiato ancora, o non si sa dove sia finito. Di due nello stesso posto della pagina, se il primo si e'
    perso, o dice lo stesso, vale quello dichiarato dopo, con le ragioni di tutti e due. Uno che la persona ha tolto dalle cose da guardare non c'e' piu'."""
    import riscrivi as R
    out, blocchi = [], R.blocchi_di(testo) if testo is not None else None
    posti = {(k, quale): il_posto(x["posto"], x.get("n") or r.get("n") or 0, riscritture, blocchi) for k, r in enumerate(riscritture) for quale, x in enumerate(r.get("refusi") or ())
             if x.get("posto") and not x.get("tolto")} if blocchi is not None else {}
    for k, r in enumerate(riscritture):
        for quale, x in enumerate(r.get("refusi") or ()):
            detto, stato = x.get("dichiarato") or {}, ""
            if x.get("tolto"):
                continue
            if blocchi is not None and x.get("posto"):
                z, tornato = posti[k, quale]
                stato = "" if z else "tornato" if tornato else "perso"
                if z and z["paragrafo"] != x["posto"]["paragrafo"]:
                    x, stato = com_e_adesso(x, z, [y for q, (y, _) in posti.items() if q != (k, quale) and y and y["blocco"] == z["blocco"]])
            elif blocchi is not None and (suo := solo_lettere(x.get("testo") or "", True)) and not any(suo in solo_lettere(y, True) for y in blocchi):
                # del suo posto non si sa: conta che la forma giusta ci sia ancora
                com_era = solo_lettere(x["stampa"], True)
                stato = "tornato" if com_era and any(com_era in solo_lettere(y, True) for y in blocchi) else "perso"
            out.append((dict(x, numero=r.get("n"), quale=quale, chi=r.get("chi") or "", quando=str(r.get("quando") or "")[:10],
                             **({"dopo": f"dichiarato refuso da {detto.get('chi')} il {str(detto.get('quando') or '')[:10]}"} if detto else {})), stato))
    for i, (x, stato) in enumerate(out):
        j = next((j for j in range(len(out) - 1, i, -1) if out[j][1] == "" and nello_stesso_posto(x, y := out[j][0]) and (stato == "perso" or not stato and (x["stampa"], x["testo"]) == (y["stampa"], y["testo"]))), None)
        if j is not None:
            y = out[j][0]
            out[j] = dict(y, smentisce="; ".join(dict.fromkeys(z.rstrip(". ") for z in (x["smentisce"], y["smentisce"]) if z))), ""
            out[i] = x, "sostituito"
    return out


def per_pagina(refusi: list[dict]) -> list[dict]:
    return sorted(refusi, key=lambda x: int(x["pagina"]) if str(x["pagina"] or "").isdigit() else 0)


def persi(riscritture: list[dict], testo: str) -> list[dict]:
    """I refusi approvati che nel testo di adesso non si ritrovano, e che nessuno ha rimesso com'erano: il certificato lo dice, perche' li' il testo puo' essere diverso dal PDF
    senza che nessuno sappia piu' perche'."""
    return per_pagina([x for x, stato in seguiti(riscritture, testo) if stato == "perso"])


def che_si_perdono(prima: list[dict], testo: str, dopo: list[dict], testo_dopo: str) -> list[str]:
    """I refusi approvati che si ritrovavano, e che dopo un cambio non si ritrovano piu', in parole per la sessione: prima e dopo sono le riscritture, ognuna con il suo testo."""
    if not any(r.get("refusi") for r in dopo):
        return []
    gia, noti = {(x["numero"], x["quale"]) for x in persi(prima, testo)}, {r.get("n") for r in prima}
    return [f"«{x['stampa'] or x.get('era') or ''}» corretto in «{x['testo']}», p. {x['pagina']}" for x in persi(dopo, testo_dopo) if x["numero"] in noti and (x["numero"], x["quale"]) not in gia]


def corretti(riscritture: list[dict], registro: list[dict], testo: str | None = None) -> list[dict]:
    """Ogni refuso corretto nel testo, con chi l'ha approvato e quando: quelli delle riscritture approvate, che la persona ha letto nel messaggio a cui ha detto «sì»; e la «l»
    dentro un numero, che nel testo e' la cifra 1 per una regola generale. testo e' il .md: cio' che lui non porta corretto non si dichiara."""
    import riscrivi as R
    out, blocchi, tutto = [x for x, stato in seguiti(riscritture, testo) if not stato], R.blocchi_di(testo) if testo is not None else None, None
    for r in registro:
        # la riga di un punto chiuso e' storia: la stessa differenza ne ha un'altra, con il codice nuovo
        if r.get("stato") == "chiuso" or r.get("tipo") != REFUSO_L or (r.get("esito") or "").strip().lower() != "originale":
            continue
        m = re.search(r"il libro stampa «([^»]+)» .*?: vale «([^»]+)»", r.get("nota") or "")
        if m and blocchi is not None:
            # la pagina intorno alla «l», gia' con la cifra: se il testo la porta cosi' il refuso e' corretto; una testata nel testo non c'e'
            pezzo = re.sub("[□\\s]+", " ", r.get("pdf") or "")
            attorno = [solo_lettere(pezzo[max(0, q.start() - 12):q.end() + 12]) for q in re.finditer(re.escape(m[2]), pezzo)]
            tutto = solo_lettere("\n\n".join(blocchi)) if tutto is None else tutto
            m = m if any(x and x in tutto for x in attorno) else None
        if m:
            out.append({"pagina": r.get("pagina"), "stampa": m.group(1), "testo": m.group(2), "smentisce": "la lettera l al posto della cifra 1, dentro un numero",
                        "trovato": LA_REGOLA, "nel_pdf": True, "chi": r.get("chi") or "", "quando": r.get("quando") or "", "riga": r.get("id")})
    return per_pagina(out)


def spazi_dell_originale(registro: list[dict]) -> int:
    """In quanti posti la regola fissa ha tolto uno spazio che anche il testo del PDF porta, prima di una virgola o di un punto."""
    quanti = 0
    for r in registro:
        if r.get("tipo") != SPAZIO or (r.get("esito") or "").strip().lower() != "correggi":
            continue
        m = re.search(r"([^\W_])[^\w\s]*\s+([.,])\s*([^\W_]*)$", re.sub(r"[{}$\\]", "", r.get("prima") or ""))
        quanti += bool(m and re.search(rf"{re.escape(m.group(1))}[^\w\s]*\s+{re.escape(m.group(2))}\s*{re.escape(m.group(3)[:3])}", r.get("pdf") or ""))
    return quanti

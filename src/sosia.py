#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sosia.py - due segni che a occhio si confondono: che cosa il PDF ha scritto, quanto misura il segno sulla pagina, e come il documento
lo scrive altrove.

Perche' esiste. «r» con a pedice uno zero o una o, «M» con a pedice una w minuscola o maiuscola: in un indice i due segni hanno la stessa
forma, e accanto non c'e' una lettera con cui misurarli. Nel ritaglio, e nel testo disegnato in chat, sono uguali: la persona a cui si
chiede quale sia non ha niente su cui decidere. Tre cose invece lo dicono, e nessuna si vede a occhio: il carattere che lo strato di testo
del PDF porta, l'altezza dell'inchiostro confrontata con quella che ognuno dei due segni ha nello stesso carattere alla stessa grandezza, e
quante volte lo stesso simbolo sta altrove nel documento, scritto nell'uno e nell'altro modo. L'ultima smentisce anche la pagina, quando il
refuso e' dell'autore. Dove il font e' di simboli, e la tabella non dice che cosa vale il carattere, non si dice niente: li' il codice non e' cio'
che la pagina stampa.

Che cosa fa. Di un punto della verifica che oppone due segni cosi' compone la frase con le tre cose, per chi scrive il messaggio alla persona:
riscrivi.py per una correzione, verifica.py per un punto del controllo, che la lascia accanto ai caratteri del punto. Non decide, e non scrive
niente. Due lettere che cambiano solo di maiuscola dentro una parola di tre lettere o piu' non sono un caso suo: li' la misura la danno le
lettere accanto.

Non ha comandi: lo usano gli altri programmi. Le sue prove stanno in prova_sosia.py.
"""
import collections
import re
import unicodedata

# i segni di ogni gruppo hanno la stessa forma, o quasi: la cifra e la lettera, la minuscola e la maiuscola, la latina e la greca
GRUPPI = ("0oOο", "1lI", "cC", "kKκ", "pPρ", "sS", "uUυ", "vVν", "wWω", "xXχ", "yYγ", "zZ", "nη", "aα", "tτ", "eε")
TUTTI = frozenset("".join(GRUPPI))
# i nomi dei segni che scritti da soli si confondono anche nel messaggio
NOMI = {"l": "la elle minuscola", "I": "la i maiuscola"}
# di quanto due misure devono differire, in parte della piu' grande, perche' dicano quale dei due segni e'
SI_DISTINGUE = 0.12
# quanto la misura deve stare vicina a quella di uno dei due, in parte della distanza fra loro, perche' sia la sua: in mezzo non decide
E_LA_SUA = 0.25
# quante volte si misura un segno per sapere quanto e' alto di solito
CAMPIONI = 40
A_CHE_ALTEZZA = {"sub": "a pedice", "sup": "ad apice"}


def si_confondono(a: str, b: str) -> bool:
    return a != b and any(a in g and b in g for g in GRUPPI)


def nome(c: str, altro: str) -> str:
    """Il segno a parole, con cio' che lo distingue dall'altro: la cifra, la lettera, la minuscola, la greca."""
    if c.isdigit():
        return f"la cifra {c}"
    greca = [x for x in (c, altro) if "GREEK" in unicodedata.name(x, "")]
    if greca:
        import controllo as C
        detta = C.CONFONDIBILI.get(c, f"{c} {'greca' if c in greca else 'latina'}")
        return ("l'" if detta[0] in "aeioy" and detta[1] != " " else "la ") + detta
    if c in NOMI:
        return NOMI[c]
    if altro.isdigit():
        return f"la lettera {c}" + (" maiuscola" if c.isupper() else "")
    return f"la {c} {'maiuscola' if c.isupper() else 'minuscola'}"


def in_cifre(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def quante_volte(n: int) -> str:
    return "mai" if not n else "una volta" if n == 1 else f"{n} volte"


class Sosia:
    """I segni che si confondono di un documento. v e' la sua verifica: ne usa le pagine, con i loro caratteri, e il PDF."""

    def __init__(self, v):
        self.v = v
        self.testi: dict = {}
        self.noti: dict[tuple[int, int], tuple | None] = {}
        self.dove: dict[str, list[tuple[int, int]]] | None = None

    def posti(self, c: str) -> list[tuple[int, int]]:
        """Dove il documento porta quel segno: la pagina e il numero del carattere."""
        if self.dove is None:
            self.dove = collections.defaultdict(list)
            for p in self.v.mappa["pagine"]:
                for n, x in enumerate(self.v.pagina(p).ch):
                    if x in TUTTI:
                        self.dove[x].append((p, n))
        return self.dove.get(c, [])

    # ---- quanto misura

    def misura(self, p: int, n: int) -> tuple[float, float] | None:
        """Quanto e' alto, e quanto e' largo, l'inchiostro di un carattere, in punti; niente di una scritta di traverso o di un segno che la pagina
        non disegna."""
        pg = self.v.pagina(p)
        if not pg.dritto[n] or pg.taglia[n] <= 0:
            return None
        if p not in self.testi:
            foglio = self.v.doc[p]
            self.testi[p] = (foglio, foglio.get_textpage())   # il testo vale finche' la sua pagina e' aperta
        a, giu, b, su = self.testi[p][1].get_charbox(pg.numero[n], loose=False)
        return (su - giu, b - a) if su > giu and b > a else None

    def di_solito(self, c: str, p: int, n: int) -> tuple[float, float, bool] | None:
        """Quanto sarebbe alto e largo il segno c al posto del carattere n: la misura di mezzo delle altre volte che il documento lo stampa con lo
        stesso carattere tipografico, o, se non ce n'e', con uno qualunque, portata alla sua grandezza; e se il carattere tipografico e' lo stesso."""
        def famiglia(q: int, m: int) -> str:
            return re.sub(r"^[A-Z]{6}\+", "", self.v.pagina(q).font[m])
        suo, altre = famiglia(p, n), [x for x in self.posti(c) if x != (p, n)]
        for quali, stesso in (([x for x in altre if famiglia(*x) == suo], True), (altre, False)):
            passo = max(1, len(quali) // CAMPIONI)
            viste = [(m, self.v.pagina(q).taglia[i]) for q, i in quali[::passo] if (m := self.misura(q, i))]
            if viste:
                alte, larghe = (sorted(m[k] / corpo for m, corpo in viste) for k in (0, 1))
                corpo = self.v.pagina(p).taglia[n]
                return alte[len(alte) // 2] * corpo, larghe[len(larghe) // 2] * corpo, stesso
        return None

    def frase_della_misura(self, p: int, n: int, scritto: str, altro: str) -> str:
        """Quanto misura il segno, e quanto misurano li' i due che si confondono; dove l'altezza non li distingue, la larghezza."""
        qui, uno, due = self.misura(p, n), self.di_solito(scritto, p, n), self.di_solito(altro, p, n)
        if not qui:
            return ""
        if not due:
            return f"Il segno è alto {in_cifre(qui[0])} punti: nel PDF non c'è un'altra volta {nome(altro, scritto)} con cui misurarlo."
        # la misura presa in un altro carattere tipografico dice meno, e si sa
        misurata = {scritto: uno, altro: due}
        come_ = {c: ", misurata in un altro carattere" if m and not m[2] else "" for c, m in misurata.items()}
        # senza un'altra volta il segno che il PDF ha scritto, vale la misura di questo
        uno_ = uno or qui
        for k, come in ((0, "alt"), (1, "larg")):
            if abs(uno_[k] - due[k]) >= SI_DISTINGUE * max(uno_[k], due[k]):
                frase = f"Il segno è {come}o {in_cifre(qui[k])} punti: a quella grandezza "
                frase += f"{nome(scritto, altro)} è {come}a {in_cifre(uno[k])}{come_[scritto]}, " if uno else ""
                frase += f"{nome(altro, scritto)} è {come}a {in_cifre(due[k])}{come_[altro]}."
                quanto = (qui[k] - uno_[k]) / (due[k] - uno_[k])   # 0 e' la misura del segno che il PDF ha scritto, 1 quella dell'altro
                if quanto >= 1 - E_LA_SUA:
                    frase += f" La misura è quella che ha {nome(altro, scritto)}, e non quella di ciò che il PDF ha scritto."
                elif quanto > E_LA_SUA:
                    frase += " La misura sta in mezzo fra le due, e non decide."
                return frase
        return f"Il segno è alto {in_cifre(qui[0])} punti, e la misura non li distingue: a quella grandezza sono alti e larghi quasi uguale."

    # ---- come lo scrive altrove

    def simbolo(self, p: int, n: int) -> tuple | None:
        """Il simbolo di cui un carattere e' parte: la lettera a cui fa da indice, a che altezza, l'indice intero e il posto che il carattere vi ha; di uno
        che sta sulla riga la parola, e, se e' una lettera sola, l'indice che la segue. Niente se la lettera di un indice non si trova."""
        if (p, n) not in self.noti:
            self.noti[p, n] = self._simbolo(self.v.pagina(p), n)
        return self.noti[p, n]

    @staticmethod
    def _simbolo(pg, n: int) -> tuple | None:
        import verifica as VV

        def vuoto(a: int, b: int) -> float:
            return (pg.x0[b] - pg.x1[a]) * pg.w / (max(pg.taglia[a], pg.taglia[b]) or 1)

        def insieme(a: int, b: int) -> bool:
            """Se due caratteri di fila sono della stessa parola, alla stessa altezza."""
            corpo = pg.taglia[a] or 1
            return bool(pg.ch[a][:1].isalnum() and pg.ch[b][:1].isalnum() and abs(pg.taglia[b] - corpo) <= 0.05 * corpo
                        and abs(pg.base[b] - pg.base[a]) <= 0.05 * corpo and -0.4 <= vuoto(a, b) <= 0.15)

        def parola(k: int) -> tuple[int, int]:
            a = b = k
            while a and insieme(a - 1, a):
                a -= 1
            while b + 1 < len(pg.ch) and insieme(b, b + 1):
                b += 1
            return a, b
        a, b = parola(n)
        testo, posto = "".join(pg.ch[a:b + 1]), len("".join(pg.ch[a:n]))
        altezza = VV.livello_dal_vicino(pg, n)
        if altezza:
            k = next((k for k in range(a - 1, max(-1, a - 4), -1) if pg.ch[k].strip()), None)
            # la lettera di un indice gli sta accanto, ed e' piu' grande di lui o grande uguale
            if k is None or not (pg.ch[k][:1].isalnum() or pg.ch[k] in ")]}") or not -0.4 <= vuoto(k, a) <= 0.5 or pg.taglia[k] < 0.99 * pg.taglia[n]:
                return None
            return pg.ch[k], altezza, testo, posto, ""
        if len(testo) == 1 and b + 1 < len(pg.ch) and pg.ch[b + 1][:1].isalnum() and vuoto(b, b + 1) <= 0.5 and (dopo := VV.livello_dal_vicino(pg, b + 1)):
            c, d = parola(b + 1)
            return "", dopo, testo, posto, "".join(pg.ch[c:d + 1])
        # piu' piccolo del testo e senza la sua lettera accanto, come in una formula che il PDF scrive in un altro ordine: e' l'indice di non si sa che cosa
        grandi = sorted(pg.taglia[k] for k in range(max(0, n - 200), min(len(pg.ch), n + 200)) if pg.ch[k][:1].isalnum())
        return None if pg.taglia[n] < 0.88 * grandi[int(len(grandi) * 0.6)] else ("", "", testo, posto, "")

    def altrove(self, p: int, n: int, scritto: str, altro: str, suoi: tuple[int, ...] = ()) -> str:
        """Quante volte lo stesso simbolo sta nel resto del PDF, scritto con l'uno e con l'altro segno; vuoto se non si sa di quale simbolo e'. suoi sono gli altri
        caratteri dello stesso punto: un simbolo che vi sta due volte non e' «altrove»."""
        s = self.simbolo(p, n)
        # una cifra da sola, o una vocale, che e' anche un articolo, non e' un simbolo: quanti «1» e quanti «a» ci sono non dice che cosa sia questo
        if s is None or not (s[0] or s[4] or len(s[2]) > 1) and any(c.isdigit() or c.lower() in "aeio" for c in scritto + altro):
            return ""
        base, altezza, testo, posto, indice = s

        def con(c: str) -> tuple:
            return base, altezza, testo[:posto] + c + testo[posto + 1:], posto, indice

        def puo_essere(q: int, m: int, c: str) -> bool:
            """Se li' accanto ci sono le stesse lettere: di migliaia di «o» si guarda la forma solo di quelle."""
            ch, a = self.v.pagina(q).ch, m - posto
            return a >= 0 and "".join(ch[a:a + len(testo)]) == con(c)[2] and (not indice or "".join(ch[a + len(testo):a + len(testo) + 1]) == indice[0]) and (
                not base or base == next((x for x in reversed(ch[max(0, a - 3):a]) if x.strip()), None))
        conta = {c: sum(puo_essere(*x, c) and self.simbolo(*x) == con(c) for x in self.posti(c) if x[0] != p or x[1] != n and x[1] not in suoi) for c in (scritto, altro)}
        prima, poi = sorted((scritto, altro), key=lambda c: -conta[c])
        if len(testo) > 1:
            uno, due = (f"«{con(c)[2]}»" for c in (prima, poi))
        else:
            uno, due = nome(prima, poi), nome(poi, prima)
        quanto = f"{quante_volte(conta[prima])} {uno}, e {quante_volte(conta[poi])} {due}" if conta[prima] else f"né {uno} né {due}"
        dove, non = A_CHE_ALTEZZA.get(altezza, ""), "" if conta[prima] else "non "
        if base:
            return f"«{base}» {non}ha {dove} {quanto}"
        return f"con «{indice}» {dove} {non}c'è {quanto}" if indice else f"{non}c'è {quanto}"

    # ---- la frase

    def coppie(self, p: dict) -> list[tuple[int, str, str]]:
        """I segni di un punto della verifica che si confondono con quello che il .md porta al loro posto: il carattere della pagina, che cosa il PDF ha
        scritto e che cosa ha il .md."""
        import controllo as C
        import verifica as VV
        s = p.get("segno") or {}
        if not (s.get("caratteri") or s.get("cella")) or C.non_tradotti(p.get("nota") or ""):
            return []   # il codice di un font di simboli che la tabella non traduce non e' il carattere stampato
        pg = self.v.pagina(p["pagina"] - 1)
        m = re.search(r"(?<!segni )(?<!punteggiatura )solo nel PDF: '([^']*)'  solo nel \.md: '([^']*)'", p.get("nota") or "")
        if s.get("altrove") is not None:
            return []
        if p.get("tipo") == "tabella" and s.get("cella"):
            # della cella intera si sanno i caratteri del PDF: contano i soli posti dove il .md ne ha un altro
            suoi = [(n, c) for n in s["cella"] for c in VV.norm(pg.ch[n]) if c.isalnum()]
            if any(c != pg.ch[n] for n, c in suoi):
                return []
            nel_md = [c for c, _ in VV.forti_di(re.sub(r"\s+", "", VV.latex_visibile((p.get("md") or "").replace("$", "")))) if c.isalnum()]
            diversi = [(n, c, x) for (n, c), x in zip(suoi, nel_md) if c != x] if len(suoi) == len(nel_md) else []
            return diversi if all(si_confondono(c, x) for _, c, x in diversi) else []
        if not m:
            return []
        restano, out = collections.Counter(m.group(2)), []
        for n in s.get("caratteri") or []:
            c = VV.norm(pg.ch[n])
            if c != pg.ch[n]:
                continue   # un segno che si confronta come un altro, «º» come «o», non e' quello che la pagina stampa
            altro = next((x for x in restano if restano[x] > 0 and si_confondono(c, x)), None)
            if altro is None:
                continue
            restano[altro] -= 1
            if n in pg.refusi_l:
                c, altro = "l", "1"   # la cifra ce l'ha messa una regola: il PDF ha scritto la lettera, dentro un numero
            lungo = self.simbolo(p["pagina"] - 1, n)
            if c.lower() == altro.lower() and lungo and len(lungo[2]) > 2:
                continue   # in una parola le lettere accanto dicono da se' se e' maiuscola
            out.append((n, c, altro))
        return out

    def frase(self, p: dict) -> str:
        """Di un punto fra segni che si confondono, le tre cose che dicono quale sia; vuoto per ogni altro punto."""
        out, pagina = [], p["pagina"] - 1
        gruppi: dict[tuple[str, str], list[int]] = {}
        tutti = self.coppie(p)
        for n, scritto, altro in tutti:
            gruppi.setdefault((scritto, altro), []).append(n)
        for (scritto, altro), quali in gruppi.items():
            misure = list(dict.fromkeys(x for n in quali if (x := self.frase_della_misura(pagina, n, scritto, altro))))
            altrove = list(dict.fromkeys(x for n in quali if (x := self.altrove(pagina, n, scritto, altro, tuple(m for m, *_ in tutti)))))
            out.append(f"A occhio {nome(scritto, altro)} e {nome(altro, scritto)} qui si confondono: il PDF ha scritto {nome(scritto, altro)}.")
            out += misure[:1]
            if altrove:
                out.append(f"Altrove nel PDF {'; '.join(altrove)}.")
        return " ".join(out)

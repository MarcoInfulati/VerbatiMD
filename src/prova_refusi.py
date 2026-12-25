#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di refusi.py: un refuso dell'autore si riconosce contro la pagina, si dice alla persona e si dichiara, e un errore della lettura non lo diventa.

Perche' esiste. Il certificato dice che in quei posti il testo e' diverso dal PDF di proposito. Se vi entrasse un errore della lettura darebbe all'autore
la colpa di un programma; se un refuso corretto non vi entrasse, chi confronta il testo con il PDF troverebbe una differenza che nessuno spiega.

Che cosa prova: il tratto che cambia, a parole e formule intere; le parole del messaggio, con uno o piu' refusi, e con cio' che il programma non ha potuto
controllare; le righe del certificato, dalle riscritture e dalla «l» dentro un numero, e il conto degli spazi che porta anche il PDF; e, dove ci sono le librerie
dei PDF, su due pagine scritte qui: di ogni tratto che cambia quale dei due testi la pagina porta scritto, ai bordi di un paragrafo, accanto a un altro refuso o a un errore
della lettura, in un segno solo, in paragrafi tolti o uniti; i refusi che dicono due lettori, uno in un pezzo piu' lungo dell'altro; quelli che il testo ha gia' giusti, anche se la
verifica ne apre due punti; che il certificato dichiara solo cio' che il testo porta ancora, anche se il paragrafo si sposta o la sua formula cambia altrove, e che di uno approvato che
non si ritrova non tace; e che un passo citato si ritrova nel documento, o si dice che non c'e'.

Il giro intero, dal lettore al certificato, sta in prova_rilettura.py e in prova_riscrivi.py.

Uso:  python -I prova_refusi.py        esce con 1 se una prova non passa
"""
import sys
import tempfile
import types
import warnings
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
warnings.simplefilter("ignore")
sys.path.insert(0, str(QUI))
import refusi as R  # noqa: E402
import revisione as RV  # noqa: E402

ESITI, A = [], chr(10)


def esito(nome: str, bene, dettaglio="") -> None:
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[:2500].replace(A, A + "      "), flush=True)


CAMBIA = {"una lettera sola, con le parole accanto": (("a ratio of 1:1 v/v of the salt", "a ratio of 3:1 v/v of the salt"), ("ratio of 1:1 v", "ratio of 3:1 v")), "un simbolo corto resta com'e'": (("the size $r_{o}$ is", "the size $r_{0}$ is"), ("$r_{o}$", "$r_{0}$")),
          "una formula intera": (("the ratio $p = r_{o}/z_{o}$ is that", "the ratio $p = r_{0}/z_{0}$ is that"), ("$p = r_{o}/z_{o}$", "$p = r_{0}/z_{0}$")),
          "una parola": (("The absorbtion is fast.", "The absorption is fast."), ("absorbtion", "absorption")),
          "una parola scritta due volte": (("the bed of the the gel is wet", "the bed of the gel is wet"), ("the the gel", "the gel")),
          "in fondo al testo": (("it is wet wet", "it is wet"), ("wet wet", "wet")), "niente": (("a b", "a b"), ("", ""))}
visti = {k: R.che_cosa_cambia(*x) for k, (x, _) in CAMBIA.items()}
esito("il tratto che cambia si dice a parti intere, e dove una parte non ha niente con le parole accanto: " + "; ".join(CAMBIA), visti == {k: y for k, (_, y) in CAMBIA.items()}, visti)

TRATTI = {"una parola composta rovesciata": ("a liquid-to-vapor change", "a vapor-to-liquid change", [("liquid-to-vapor", "vapor-to-liquid")]), "un punto spostato di una parola": ("Neri et. al showed", "Neri et al. showed", [(". al ", " al. ")]),
          "due parole vicine": ("The absorbtion of teh gel", "The absorption of the gel", [("absorbtion", "absorption"), ("teh", "the")])}
visti = {k: [(x[a:b], y[c:d]) for a, b, c, d in R.tratti_fra(x, y)] for k, (x, y, _) in TRATTI.items()}
esito("due cambi con in mezzo quasi niente sono una correzione sola, e due parole vicine no: " + ", ".join(TRATTI), visti == {k: x[2] for k, x in TRATTI.items()}, visti)
# senza le librerie dei PDF una formula resta scritta com'e'
CON_LA_O, CON_LO_ZERO = ("r[pedice o]", "r[pedice 0]") if RV.verifica_caricata() else ("$r_o$", "$r_0$")
UNO = {"pagina": 11, "stampa": "$r_o$", "testo": "$r_0$", "smentisce": "la stessa frase dice «the distance r₀»", "trovato": "la rilettura", "nel_pdf": True}
uno, due = R.a_parole([UNO]), R.a_parole([UNO, dict(UNO, stampa="absorbtion", testo="absorption", smentisce="la parola non esiste", nel_pdf=False)])
insieme_ = R.a_parole([dict(UNO, stampa="teh", testo="the"), dict(UNO, stampa="45", testo="54"), dict(UNO, stampa="A line that the page has twice, and that is much longer than the others.", testo="")])[0]
citato, gia = R.a_parole([dict(UNO, passo_non_ritrovato=True)]), R.a_parole([UNO], gia_nel_testo=True)
esito("il messaggio dice di ogni refuso che cosa cambia, che cosa lo smentisce, e che il .md sara' diverso dal PDF di proposito; di piu' refusi un elenco; e niente se non ce ne sono",
      R.a_parole([]) == [] and uno == [f"**Un refuso dell'autore: «{CON_LA_O}» diventa «{CON_LO_ZERO}».** La stessa frase dice «the distance r₀». Con il tuo «sì» il testo lo corregge: lì il .md sarà diverso dal PDF di proposito, e il certificato lo dirà.", ""]
      and due[0].startswith("**2 refusi dell'autore.** Con il tuo «sì» il testo li corregge") and due[2:4] == [f"- «{CON_LA_O}» diventa «{CON_LO_ZERO}». La stessa frase dice «the distance r₀».",
                                                                                                            "- «absorbtion» diventa «absorption». La parola non esiste. Che la pagina stampi così lo dice chi l'ha guardata: il programma qui non lo sa confrontare."]
      and insieme_.startswith("**3 refusi dell'autore: «teh» diventa «the»; «45» diventa «54»; «A line that the page has twice, and that is much longer than…» si toglie.** La stessa frase"), (uno, due, insieme_))
esito("... e dice cio' che il programma non ha potuto controllare: un passo che nel documento non si ritrova, una pagina che non si confronta; di uno gia' nel testo non chiede di correggerlo",
      "non lo ritrova nel documento" in citato[0] and "non lo sa confrontare" in due[3] and "non lo sa confrontare" not in due[2] and f"la pagina stampa «{CON_LA_O}», il testo ha «{CON_LO_ZERO}».** " in gia[0] and "Il testo lo corregge già" in gia[0], (citato, due, gia))

LUNGA = "m c (dT)/(dt) = h A (T - T) + k A (dT)/(dx) + e s A (T - T) + q V + G H - L W / r[pedice {}] of the bed that holds the water of the gel"
corti = {k: R.accorciati(*x) for k, x in {"in fondo": (LUNGA.format("o"), LUNGA.format("0")), "in testa": ("teh " + LUNGA.format("0"), "the " + LUNGA.format("0")), "breve": ("teh", "the"), "tolto": (LUNGA.format("o"), ""),
                                          "tutto diverso": ("a" * 90, "b" * 90)}.items()}
esito("di un testo lungo il messaggio dice il pezzo che cambia, con cio' che gli sta accanto e senza tagliare un indice, e non i primi caratteri, che possono essere uguali", all(p != q and max(len(p), len(q)) <= R.A_PAROLE + 2 for p, q in corti.values())
      and "r[pedice o] of" in corti["in fondo"][0] and "r[pedice 0] of" in corti["in fondo"][1] and corti["in fondo"][0].startswith("…") and corti["in testa"][0].startswith("teh m c") and corti["in testa"][1].endswith("…")
      and corti["breve"] == ("teh", "the") and corti["tolto"][0].startswith("m c (dT)") and corti["tolto"][1] == "", corti)
posto_ = lambda k, da, a: {"blocco": k, "paragrafo": "", "da": da, "a": a, "stampato": ""}  # noqa: E731
DEL_LETTORE = {(3, "uno"): dict(UNO, stampa="$r_o$", trovato="la rilettura", posto=posto_(3, 10, 30)), (4, "due"): dict(UNO, stampa="teh", testo="the", trovato="la rilettura", posto=posto_(4, 0, 3))}
DI_LEI = {(3, "intera"): dict(UNO, stampa="$q = r_o$", trovato="lei", posto=posto_(3, 10, 30)), (4, "due"): dict(UNO, stampa="teh", testo="the", smentisce="lo dice lei", trovato="lei", posto=posto_(4, 0, 3)),
          (3, "altrove"): dict(UNO, stampa="wihch", trovato="lei", posto=posto_(3, 40, 45))}
visti = [(x["stampa"], x["smentisce"][:11], x["trovato"]) for x in R.insieme(DEL_LETTORE, DI_LEI)]
esito("lo stesso refuso detto da un lettore e dalla persona e' uno, con le parole di lei: cio' che lei dichiara si dichiara tutto, anche dove il lettore ne ha detto un pezzo", visti == [("$q = r_o$", "la stessa f", "la rilettura"), ("teh", "lo dice lei", "la rilettura"), ("wihch", "la stessa f", "lei")], visti)

REGISTRO = [{"tipo": R.REFUSO_L, "esito": "originale", "pagina": "4", "chi": "regola generale: la l dentro un numero", "quando": "2026-12-01",
             "nota": "il libro stampa «l00» con la lettera l al posto della cifra 1: vale «100» (regola generale: la l dentro un numero)"},
            {"tipo": R.REFUSO_L, "esito": "originale", "stato": "chiuso", "pagina": "4", "nota": "il libro stampa «l00» con la lettera l al posto della cifra 1: vale «100» (regola generale: la l dentro un numero)"},
            {"tipo": R.REFUSO_L, "esito": "", "pagina": "5", "nota": "il libro stampa «l5» con la lettera l al posto della cifra 1: vale «15»"}, {"tipo": "testo", "esito": "ok", "pagina": "6", "nota": ""},
            *({"tipo": R.SPAZIO, "esito": e, "prima": p, "pdf": f} for e, p, f in (("correggi", "$x$ , as", "of x , as the gel"), ("correggi", "$x$ , as", "of x, as the gel"), ("correggi", "bed .", "of the bed . The gel"),
                                                                                    ("", "gel , it", "the gel , it is"), ("correggi", "$D_{l}$ , it", "of Dl , it is")))]
RISCRITTE = [{"n": 1, "chi": "Ada Neri", "quando": "2026-12-20T10:00:00", "refusi": [UNO]}, {"n": 2, "chi": "Bea Rossi", "quando": "2026-12-21T10:00:00"},
             {"n": 3, "chi": "Ada Neri", "quando": "2026-12-21T11:00:00", "refusi": [dict(UNO, pagina=2, dichiarato={"chi": "Bea Rossi", "quando": "2026-12-22T09:00:00"})]}]
righe = R.corretti(RISCRITTE, REGISTRO)
esito("il certificato ha una riga per refuso, nell'ordine delle pagine, con chi l'ha approvato e quando: quelli delle riscritture, anche dichiarati dopo, e la «l» dentro un numero che la regola ha chiuso, una volta sola, e non anche la riga che il registro tiene come storia",
      [(x["pagina"], x["stampa"], x["testo"], x["chi"], x["quando"]) for x in righe] == [(2, "$r_o$", "$r_0$", "Ada Neri", "2026-12-21"), ("4", "l00", "100", "regola generale: la l dentro un numero", "2026-12-01"),
                                                                                          (11, "$r_o$", "$r_0$", "Ada Neri", "2026-12-20")]
      and righe[0]["dopo"] == "dichiarato refuso da Bea Rossi il 2026-12-22" and "dopo" not in righe[2], righe)
esito("degli spazi tolti prima di una virgola o di un punto conta quelli che anche il testo del PDF porta, e che la regola ha chiuso", R.spazi_dell_originale(REGISTRO) == 3, R.spazi_dell_originale(REGISTRO))


def pdf_di_prova(pagine) -> bytes:
    """Un PDF con una pagina per elenco di righe: di ognuna la y e i suoi pezzi, (testo, corpo, quanto piu' in alto)."""
    fogli = ["BT " + " ".join(f"1 0 0 1 60 {y} Tm " + " ".join(f"/F1 {corpo} Tf {alto} Ts ({t}) Tj" for t, corpo, alto in pezzi) for y, pezzi in righe_) + " ET" for righe_ in pagine]
    n = len(fogli)
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Kids [{' '.join(f'{4 + 2 * k} 0 R' for k in range(n))}] /Count {n} >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    for k, x in enumerate(fogli):
        oggetti += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents {5 + 2 * k} 0 R /Resources << /Font << /F1 3 0 R >> >> >>", f"<< /Length {len(x)} >>{A}stream{A}{x}{A}endstream"]
    out, pos = "%PDF-1.4" + A, []
    for k, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{k} 0 obj{A}{o}{A}endobj{A}"
    inizio = len(out)
    out += f"xref{A}0 {len(oggetti) + 1}{A}0000000000 65535 f {A}" + "".join(f"{x:010d} 00000 n {A}" for x in pos)
    return (out + f"trailer{A}<< /Size {len(oggetti) + 1} /Root 1 0 R >>{A}startxref{A}{inizio}{A}%%EOF{A}").encode("latin-1")


try:
    import pypdfium2 as pdfium
    import verifica as VV
except ImportError:
    print("nota  le prove sulla pagina non girano: a questo Python manca pypdfium2", flush=True)
else:
    import rilettura as L
    import riscrivi as RS
    PIATTA = lambda t: [(t, 12, 0)]  # noqa: E731
    PAGINE = [[(760, PIATTA("The absorbtion of teh gel is fast, and its absorption stops later.")), (720, PIATTA("The bed is soft, and it holds the the water.")), (680, PIATTA("When it is hot the salt melts melts")),
               (640, PIATTA("The beads of the bed were dried at once")), (600, PIATTA("The first half of the line")), (560, PIATTA("and its last words.")), (520, PIATTA("The rate is 7 kg m-3 when dry, over 12 m2 of it.")), (120, PIATTA("The constant that we call by the name of"))],
              [(780, [("the ratio p = r", 12, 0), ("o", 8, -2), (" / z", 12, 0), ("o", 8, -2), (" is that of the distance r", 12, 0), ("0", 8, -2), (" to the axis.", 12, 0)]),
               (700, PIATTA("The bed is 45 mm high at teh start.")), (650, PIATTA("A line of the page.")), (610, PIATTA("A line of the page.")), (570, PIATTA("The liqiud is cold")), (530, PIATTA("and the gel is wet.")), (490, PIATTA("v m = p t"))]]
    # cio' che la lettura ne ha fatto: un numero sbagliato, le ultime parole di un paragrafo perse, e quelle di un altro fuori da ogni zona
    MD = ["The absorbtion of teh gel is fast, and its absorption stops later.", "The bed is soft, and it holds the the water.", "When it is hot the salt melts melts", "The beads of the bed were dried", "The first half of the line",
          "The constant that we call by the name of the ratio $p = r_{o} / z_{o}$ is that of the distance $r_{0}$ to the axis.", "The bed is 46 mm high at teh start.", "A line of the page.", "A line of the page.", "The liqiud is cold", "and the gel is wet.",
          "$$\nm = \\frac{v p}{t}\n$$", "The rate is 7 $\\mathrm{kg\\ m^{-3}}$ when dry, over 12 m² of it."]
    ZONE = [[(0, 760)], [(0, 720)], [(0, 680)], [(0, 640)], [(0, 600)], [(0, 120), (1, 780)], [(1, 700)], [(1, 650)], [(1, 610)], [(1, 570)], [(1, 530)], [(1, 490)], [(0, 520)]]
    with tempfile.TemporaryDirectory() as t:
        (f := Path(t) / "prova.pdf").write_bytes(pdf_di_prova(PAGINE))
        doc = pdfium.PdfDocument(str(f))
        carte = {p: VV.Pagina(doc, p) for p in (0, 1)}

        def della_riga(p: int, y: int) -> list[int]:
            return [n for n in range(len(carte[p].ch)) if abs(carte[p].base[n] - y) < 6]

        def testo_a(zone, _assegnati):
            """I caratteri di una riga della pagina, come la verifica li da'."""
            car, dove = [], []
            for p, y in zone:
                for c, n in carte[p].forti(della_riga(p, y)):
                    car.append(c)
                    dove.append((p, n))
            return "".join(car), dove

        def verifica_finta(md: list[str]):
            """La verifica di un .md con questi paragrafi, ognuno nella sua riga della pagina."""
            return types.SimpleNamespace(md=md, elementi=[{"tipo": "formula" if t_.startswith("$$") else "testo", "fonti": [{"p": z[0][0]}]} for t_, z in zip(md, ZONE)], gruppi=[{"md": [k], "zone": z} for k, z in enumerate(ZONE)], sostituzioni={"x": 1},
                                         assegnati={p: ({(y,): della_riga(p, y) for z in ZONE for q, y in z if q == p}, []) for p in (0, 1)},
                                         mappa={"pagine": [0, 1]}, pagina=lambda p: carte[p], testo_a=testo_a, caratteri_zone=lambda zone, _: [(p, n) for p, y in zone for n in della_riga(p, y)])
        v = verifica_finta(MD)

        def cambio(k: int, *coppie, md=MD) -> dict:
            nuovo = md[k]
            for a, b in coppie:
                assert a in nuovo, (a, nuovo)
                nuovo = nuovo.replace(a, b, 1)
            return {"blocco": k, "prima": [md[k]], "dopo": [nuovo]}
        (TOLTO,), UNITI = RS.cambi_fra(MD, [*MD[:8], *MD[9:]]), {"blocco": 9, "prima": MD[9:11], "dopo": ["The liquid is cold and the gel is wet."]}
        RO = ("$p = r_{o} / z_{o}$", "$p = r_{0} / z_{0}$")
        DICE = {"due parole sbagliate, vicine": (cambio(0, ("absorbtion", "absorption"), ("teh", "the")), [("absorbtion", "absorption", "prima", 1), ("teh", "the", "prima", 1)]),
                "una parola sbagliata, e un numero che ha sbagliato la lettura": (cambio(6, ("46", "45"), ("teh", "the")), [("46", "45", "dopo", 2), ("teh", "the", "prima", 2)]),
                "una formula, nella seconda pagina del paragrafo": (cambio(5, RO), [(*RO, "prima", 2)]), "una parola scritta due volte": (cambio(1, ("the the", "the")), [("the", "", "prima", 1)]),
                "la stessa, in fondo al paragrafo": (cambio(2, ("melts melts", "melts")), [("melts", "", "prima", 1)]), "le ultime parole, che la lettura ha perso": (cambio(3, ("dried", "dried at once")), [("", "at once", "dopo", 1)]),
                "altre, che stanno fuori dalle zone": (cambio(4, ("the line", "the line and its last words.")), [("", "and its last words.", "dopo", None)]),
                "una parola di troppo, che sulla pagina finisce il paragrafo di sopra": (cambio(10, ("and the", "cold and the")), [("", "cold", "prima", 2)]),
                "una lettera di una formula, che il PDF scrive in un altro ordine": (cambio(11, ("v p", "w p")), [("$$\nm = \\frac{v p}{t}\n$$", "$$\nm = \\frac{w p}{t}\n$$", "prima", 2)]),
                "una virgola che la pagina ha": (cambio(1, ("soft, and", "soft; and")), [(",", ";", "prima", 1)]), "uno spazio": (cambio(1, ("soft, and", "so ft, and")), [("soft", "so ft", "uguali", None)]),
                "un testo che non c'e' ne' prima ne' dopo": (cambio(6, ("46", "44")), [("46", "44", "altro", None)]), "un paragrafo stampato due volte": (TOLTO, [(MD[8], "", "prima", 2)]),
                "due paragrafi uniti, con una parola sbagliata": (UNITI, [("liqiud", "liquid", "prima", 2)])}
        visti = {k: [(x["prima"].strip(), x["dopo"].strip(), x["dice"], x["pagina"] if x["dice"] in ("prima", "dopo") and y[1][n][3] else None) for n, x in enumerate(R.tratti_del_cambio(v, y[0])) if x["prima"].strip() or x["dopo"].strip()]
                 for k, y in DICE.items()}
        storti = {k: (visti[k], y) for k, (_, y) in DICE.items() if visti[k] != y}
        esito("di ogni tratto che cambia la pagina dice, da solo, quale dei due testi porta scritto, e su quale pagina: " + "; ".join(DICE), not storti and v.sostituzioni == {"x": 1}, storti)
        SENZA = verifica_finta([*MD[:1], MD[1].replace("soft, and", "soft and"), *MD[2:]])
        x = R.tratti_del_cambio(SENZA, cambio(1, ("soft and", "soft, and"), md=SENZA.md))
        esito("una virgola che la lettura ha perso, e che la pagina stampa, non e' un refuso", [y["dice"] for y in x] == ["dopo"], x)

        PASSO = "la stessa frase dice «the distance r₀ to the axis»"
        dichiarati = lambda *cambi: [(y["pagina"], y["stampa"], y["testo"], y["nel_pdf"]) for y in R.dei_cambi(v, list(cambi), PASSO).values()]  # noqa: E731
        visti = [dichiarati(cambio(5, RO)), dichiarati(cambio(5, RO), cambio(6, ("46", "45"))), dichiarati(cambio(6, ("46", "45"), ("teh", "the"))), dichiarati(cambio(6, ("46", "45"))), dichiarati(cambio(6, ("46", "44"), ("teh", "the"))),
                 dichiarati(cambio(1, ("soft, and", "so ft, and"), ("the the", "the"))), dichiarati(cambio(1, ("soft, and", "so ft, and")))]
        esito("di cio' che la persona dichiara e' un refuso ogni tratto che la pagina stampa com'era; un errore della lettura no, neanche nello stesso paragrafo; di un testo che la pagina non porta ne' prima ne' dopo si dice cio' che lei stampa, "
              "anche accanto a un altro refuso; e uno spazio lo e' solo se non c'e' altro", visti == [[(2, *RO, True)], [(2, *RO, True)], [(2, "at teh start", "at the start", True)], [], [(2, "bed is 45 mm high", "bed is 44 mm high", True), (2, "at teh start", "at the start", True)],
                                                                                                  [(1, "the the water.", "the water.", True)], [(1, "soft", "so ft", False)]], visti)

        # cio' che dicono i lettori
        def detto(prima: str, dopo: str, perche: str, modello: str = "uno", refuso: bool = True) -> dict:
            return {"prima": prima, "dopo": dopo, "perche": perche, "modello": modello, **({"refuso": True} if refuso else {})}
        veri_ = L.leggi, L.posto_della_proposta
        L.posto_della_proposta = lambda p, *_: p["k"]

        def dette(k: int, nuovo: str, *detti_) -> tuple:
            L.leggi = lambda *_: {"proposte": [{"codice": "t:uno", "k": k, "testo": MD[k], "pagina": 1, "cambi": [], "refusi": [x for x in detti_ if x.get("refuso")]}]}
            trovati, smentiti = R.delle_proposte(types.SimpleNamespace(raw=None, suf=""), v, ["t:uno"], [{"blocco": k, "prima": [MD[k]], "dopo": [nuovo]}], v.elementi)
            return [(x["stampa"], x["testo"], x["trovato"], x["smentisce"], x["nel_pdf"]) for x in trovati.values()], smentiti
        AB, TEH = detto("absorbtion", "absorption", "non esiste"), detto("The absorbtion of teh gel", "The absorption of the gel", "due parole che non esistono", "due")
        GIUSTO = MD[0].replace("absorbtion", "absorption").replace("teh", "the")
        VISTE = {"uno da solo": (dette(0, MD[0].replace("absorbtion", "absorption"), AB), ([("absorbtion", "absorption", "la rilettura (uno)", "non esiste", True)], [])),
                 "due lettori, uno in un pezzo piu' lungo che ne porta un altro": (dette(0, GIUSTO, AB, TEH), ([("absorbtion", "absorption", "la rilettura (uno, due)", "non esiste", True), ("of teh gel", "of the gel", "la rilettura (due)", "due parole che non esistono", True)], [])),
                 "accanto a una correzione che nessuno dice un refuso": (dette(0, GIUSTO, AB), ([("absorbtion", "absorption", "la rilettura (uno)", "non esiste", True)], [])),
                 "in un pezzo che porta anche un errore della lettura": (dette(6, "The bed is 45 mm high at the start.", detto("46 mm high at teh start", "45 mm high at the start", "«teh» non esiste")), ([("at teh start", "at the start", "la rilettura (uno)", "«teh» non esiste", True)], [])),
                 "la pagina porta gia' il testo nuovo": (dette(6, "The bed is 45 mm high at teh start.", detto("46 mm", "45 mm", "la tabella dice 45")), ([], ["la tabella dice 45"])),
                 "la persona ha rimesso la parola com'era": (dette(0, MD[0].replace("teh", "the"), AB), ([], [])), "la persona ha cambiato anche altro": (dette(0, GIUSTO.replace("stops later", "ends later"), AB), ([("absorbtion", "absorption", "la rilettura (uno)", "non esiste", True)], [])),
                 "due lettori, con spazi diversi nella stessa formula": (dette(5, MD[5].replace(*RO), detto(*RO, "la frase dice zero"), detto(RO[0], RO[1].replace(" / ", "/"), "z₀ sta nella frase", "due")), ([(*RO, "la rilettura (uno, due)", "la frase dice zero", True)], [])),
                 "un'altra parola e' diventata uguale alla sua forma giusta, e lui e' rimasto": (dette(0, MD[0].replace("fast", "absorption"), AB), ([], [])), "nessuno l'ha detto": (dette(0, GIUSTO), ([], []))}
        # nella stessa formula una lettera letta male, che un lettore corregge, e un refuso, che dice l'altro: si guarda lui solo
        LETTA_Q = verifica_finta([*MD[:5], MD[5].replace("$p =", "$q ="), *MD[6:]])
        L.leggi = lambda *_: {"proposte": [{"codice": "t:uno", "k": 5, "testo": LETTA_Q.md[5], "pagina": 2, "cambi": [], "refusi": [detto("r_{o} / z_{o}", "r_{0} / z_{0}", "la frase dice zero", "due")]}]}
        insieme_f = [R.delle_proposte(types.SimpleNamespace(raw=None, suf=""), LETTA_Q, ["t:uno"], [{"blocco": 5, "prima": [LETTA_Q.md[5]], "dopo": [y]}], LETTA_Q.elementi) for y in (MD[5].replace(*RO), MD[5].replace(*RO).replace("$p =", "$q ="))]
        visti = [[(x["pagina"], x["stampa"], x["testo"], x["nel_pdf"], bool(x.get("posto"))) for x in y.values()] for y, _ in insieme_f]
        esito("un refuso in una formula che porta anche una lettera letta male si confronta da solo con la pagina, e si mostra come una formula", visti[0] == [(2, "$r_{o} / z_{o}$", "$r_{0} / z_{0}$", True, True)] and len(visti[1]) == 1, visti)
        L.leggi, L.posto_della_proposta = veri_
        storti = {k: x for k, x in VISTE.items() if x[0] != x[1]}
        esito("dei refusi che i lettori dicono resta il solo tratto che hanno detto e che la pagina stampa: " + "; ".join(VISTE), not storti, storti)

        # cio' che la lettura ha gia' scritto giusto: la pagina stampa il refuso, e il testo no
        GIA = verifica_finta([MD[0].replace("absorbtion", "absorption"), MD[1].replace("the the", "the"), MD[2], MD[3], MD[4], MD[5].replace(*RO), *MD[6:9], "The liquid is cold", *MD[10:]])

        def punto(k: int, pdf: str, md: str, quali: list[int] = (), tipo: str = "testo") -> dict:
            p = ZONE[k][-1][0]
            return {"id": f"p{k}", "tipo": tipo, "pagina": p + 1, "blocco_md": k, "nota": f"solo nel PDF: '{pdf}'  solo nel .md: '{md}'", "segno": {"caratteri": [n for n in quali], "posto": None}}
        SBAGLIA = verifica_finta([*GIA.md[:1], "The bed iss soft, and it holds the water.", *GIA.md[2:]])   # la lettura ha una lettera in piu' prima del refuso
        riga_ = lambda p, y: "".join(carte[p].ch[n] for n in della_riga(p, y))  # noqa: E731
        al = lambda p, y, x, quanti=1: [della_riga(p, y)[riga_(p, y).index(x) + n] for n in range(quanti)]  # noqa: E731
        due_o = [al(1, 780, "o / z")[0], al(1, 780, "o is")[0]]
        visti = [[(x["stampa"], x["testo"], x["nel_pdf"]) for x in R.gia_giusti(GIA, [p], PASSO).values()] for p in (
            punto(5, "oo", "00", due_o, "formula in linea"), punto(0, "b", "p", al(0, 760, "btion")), punto(1, "the", "", al(0, 720, "the water", 3)), punto(9, "iu", "ui", al(1, 570, "iu", 2)), punto(9, "iu", "ui"), {"id": "x", "pagina": 1, "nota": "", "segno": None})]
        esito("un refuso che la pagina stampa e che la lettura ha gia' scritto giusto si dichiara dal suo punto: un indice in una formula, una lettera, una parola scritta due volte, due lettere scambiate; di un punto senza lettere, o senza paragrafo, niente",
              visti == [[(*RO, True)], [("absorbtion", "absorption", True)], [("the the water.", "the water.", True)], [("liqiud", "liquid", True)], [], []], visti)
        # di due lettere scambiate in fondo a una parola la verifica apre due punti, uno per meta'; nello stesso paragrafo un numero letto male ha il suo
        SCAMBIATE = verifica_finta([*MD[:6], "The bed is 46 mm high at the start.", *MD[7:]])
        meta_ = [dict(punto(6, "", "h"), id="manca", segno={"caratteri": [], "posto": al(1, 700, "eh start")[0]}), dict(punto(6, "h", ""), id="troppo", segno={"caratteri": al(1, 700, "h start"), "posto": al(1, 700, "h start")[0]}),
                 dict(punto(6, "5", "6"), id="numero", segno={"caratteri": al(1, 700, "5 mm"), "posto": al(1, 700, "5 mm")[0]})]
        SCAMBIATE.punti = meta_
        visti = [[(x["stampa"], x["testo"], sorted(R.voci_di(x))) for x in R.gia_giusti(SCAMBIATE, meta_[i:j], PASSO).values()] for i, j in ((0, 2), (0, 1), (1, 2))]
        esito("di due lettere scambiate in fondo a una parola, che la verifica dice in due punti, il refuso e' uno, con la parola intera e tutti e due i codici", visti == [[("at teh start", "at the start", ["manca", "troppo"])]] * 3, visti)
        # un errore della lettura nella stessa parola ha la sua voce, che il refuso non chiude
        MISTA = verifica_finta([MD[0].replace("absorbtion", "obsorption"), *MD[1:]])
        MISTA.punti = [dict(punto(0, "b", "p"), id="refuso", segno={"caratteri": al(0, 760, "btion"), "posto": al(0, 760, "btion")[0]}), dict(punto(0, "a", "o"), id="lettura", segno={"caratteri": al(0, 760, "absorb")[:1], "posto": al(0, 760, "absorb")[0]})]
        x = [*R.gia_giusti(MISTA, MISTA.punti[:1], PASSO).values()]
        esito("un'altra differenza nella parola di un refuso non e' il refuso: resta la sua voce, e che cosa stampa la pagina si dice della parola intera", [(y["stampa"], y["testo"], R.voci_di(y)) for y in x] == [("absorbtion", "obsorption", {"refuso"})], x)
        sulla_riga = [dict(punto(12, "", ""), id=i, tipo="apice/pedice", md=m, nota="'x': nel PDF è in linea, nel .md è apice", segno={"caratteri": al(0, 520, c), "posto": al(0, 520, c)[0]}) for i, m, c in (
            ("formula", "$\\mathrm{kg\\ m^{-3}}$", "3 when"), ("testo", "when dry, over 12 m² of it.", "2 of"))]
        visti = [(x["stampa"], x["testo"], x["posto"]["paragrafo"][x["posto"]["da"]:x["posto"]["a"]]) for x in R.gia_giusti(v, sulla_riga, PASSO).values()]
        esito("di un indice stampato sulla riga si dice la parola, o il simbolo, intera: com'e' stampata e com'e' nel testo", visti == [("kg m-3", "$\\mathrm{kg\\ m^{-3}}$", "$\\mathrm{kg\\ m^{-3}}$"), ("m2", "m²", "m²")], visti)

        due_ = [(x["stampa"], x["testo"]) for x in R.gia_giusti(SBAGLIA, [punto(1, "the", "", al(0, 720, "the water", 3))], PASSO).values()]
        scambio = [(x["stampa"], x["testo"]) for x in R.gia_giusti(GIA, [dict(punto(9, "", "u", al(1, 570, "ud")), nota="solo nel PDF: ''  solo nel .md: 'u'; solo nel PDF: 'u'  solo nel .md: ''")], PASSO).values()]
        MINORE = verifica_finta([*MD[:10], "and the gel is wet;", *MD[11:]])
        segno = [(x["stampa"], x["testo"]) for x in R.gia_giusti(MINORE, [dict(punto(10, ".", ";", al(1, 530, "wet.", 4)[3:]), nota="punteggiatura solo nel PDF: '.'  solo nel .md: ';'")], PASSO).values()]
        misto = R.gia_giusti(verifica_finta([MD[0], "The bed is soft, and it holdss water.", *MD[2:]]), [dict(punto(1, "thethe", "s", al(0, 720, "the the", 3) + al(0, 720, "the water", 3)))], PASSO)
        TABELLA_ = verifica_finta([*MD[:9], "| Solvent | Rate |\n|---|---|\n| Ethanol | 3.5 |", *MD[10:]])
        di_tabella = lambda pdf, md, nota: [(x["stampa"], x["testo"], TABELLA_.md[9][x["posto"]["da"]:x["posto"]["a"]]) for x in R.gia_giusti(TABELLA_, [dict(punto(9, "", ""), tipo="tabella", pdf=pdf, md=md, nota=nota)], PASSO).values()]  # noqa: E731
        celle = [di_tabella(*x) for x in (("Etanol3.5", "Ethanol | 3.5", "riga 2 della tabella: nel PDF questa riga non ha gli stessi caratteri"), ("Etanol3.6", "Ethanol | 3.5", "riga 2 della tabella: nel PDF questa riga non ha gli stessi caratteri"),
                                          ("Solvant", "Solvent", "riga 1 della tabella: cella riga 1, colonna 1: in quella posizione"))]
        esito("... e un errore della lettura nello stesso paragrafo non vi entra; due lettere scambiate, un segno, una cella e una riga di tabella con una differenza sola si dichiarano; un refuso e un errore attaccati nella stessa voce, o due "
              "differenze nella stessa riga, no", due_ == [("the the water.", "the water.")] and scambio == [("liqiud", "liquid")] and segno == [("is wet.", "is wet;")] and misto == {}
              and celle == [[("Etanol", "Ethanol", "Ethanol")], [], [("Solvant", "Solvent", "Solvent")]], (due_, scambio, segno, misto, celle))

        # di un punto da cui la pagina non si sa ricostruire il refuso che un lettore ha detto si dice con i due pezzi che lui porta
        DUE_CELLE = dict(punto(9, "", ""), id="riga", tipo="tabella", pdf="Etanol3.6", md="Ethanol | 3.5", nota="riga 2 della tabella: nel PDF questa riga non ha gli stessi caratteri")
        TABELLA_.punti, dei_punti_ = [DUE_CELLE, dict(DUE_CELLE, id="altra")], L.dei_punti
        L.dei_punti = lambda *_: {"riga": {"refuso": {"perche": "si scrive «Ethanol»", "lettori": [{"modello": "uno"}]}}}
        visti = [(x["stampa"], x["testo"], x["nel_pdf"], x["trovato"], R.voci_di(x), "posto" in x) for x in R.delle_voci(types.SimpleNamespace(raw=None, suf=""), TABELLA_, ["p:riga", "p:altra"])[0].values()]
        L.dei_punti = dei_punti_
        esito("un refuso che un lettore ha detto di un punto che il programma non sa ricostruire arriva alla persona con i due pezzi, e detto non confrontato; di un punto di cui nessuno l'ha detto niente",
              visti == [("Etanol3.6", "Ethanol | 3.5", False, "la rilettura (uno)", {"riga"}, False)], visti)

        RIGHE_ = {"una lettera tolta": ("Etanol3.54.5", "Ethanol | 3.5 | 4.5", "Etanol | 3.5 | 4.5"), "una cambiata": ("SolvantRate", "Solvent | Rate", "Solvant | Rate"), "due scambiate in fondo a una cella": ("Watre3.5", "Water | 3.5", "Watre | 3.5"),
                  "una doppia in testa a una cella": ("186LLoss", "186 | Loss", "186 | LLoss"), "la stessa, dopo un numero letto male": ("186LLoss", "1867 | Loss", None), "una lettera al confine": ("186xLoss", "186 | Loss", None),
                  "due differenze in due celle": ("Etanol3.6", "Ethanol | 3.5", None), "due nella stessa": ("Etanol 46", "Ethanol 45", None), "una cella che la pagina non ha": ("Etanol4.5", "Etanol | 3 | 4.5", None), "niente": ("Rate3.5", "Rate | 3.5", None)}
        visti = {k: R.riga_stampata({"pdf": x, "md": y}) for k, (x, y, _) in RIGHE_.items()}
        storti = {k: visti[k] for k, (_, y, z) in RIGHE_.items() if visti[k] != ((z, y) if z else None)}
        esito("di una riga di tabella si dice com'e' stampata solo se la differenza e' una, e dentro una cella: " + "; ".join(RIGHE_), not storti, storti)

        # il pezzo di pagina e il pezzo di .md di una voce, che possono essere diversi anche altrove
        BP, UN_, SCAMBIO = "solo nel PDF: 'b'  solo nel .md: 'p'", "solo nel PDF: 'the'  solo nel .md: ''", "solo nel PDF: ''  solo nel .md: 'u'; solo nel PDF: 'u'  solo nel .md: ''"
        PEZZI = {"una sola": (("of gels□□The absorbtion of the g", "of gels The absorption of the gel", BP), ("absorbtion", "absorption")), "con un numero letto male accanto": (("the absorbtion of 45 mm", "the absorption of 46 mm", BP), ("absorbtion", "absorption")),
                 "con la parola accanto cambiata": (("The absorbtion of the gel is fast, and", "In the absorption of the gel is slow, and", BP), ("absorbtion", "absorption")), "una parola tolta": (("of the the gel is 45", "of the gel is 46", UN_), ("of the the", "of the")),
                 "due lettere scambiate, in un pezzo tagliato a meta' di una parola": (("te liqiud is cold and we", "the liquid is cold and wet", SCAMBIO), ("liqiud", "liquid")), "un segno": (("when T < 300 K, and the", "when T > 300 K, and a", "segni solo nel PDF: '<'  solo nel .md: '>'"), ("<", ">")),
                 "un'altezza": (("is 5 x 10-3 in the", "is 5 x $10^{-3}$ in the", "'3': nel PDF è in linea, nel .md è apice"), ("10-3", "$10^{-3}$")), "due uguali, i due pezzi interi": (("the absorbtion and absorbtion rate", "the absorption and absorptio rate", "solo nel PDF: 'bb'  solo nel .md: 'pp'"), ("the absorbtion and absorbtion rate", "the absorption and absorptio rate")),
                 "accanto a una parola uguale, che si allinea con lei": (("of solution of solutidn bed high", "ution of solution bed high", "solo nel PDF: 'd'  solo nel .md: 'o'"), ("solutidn", "solution"))}
        visti = {k: R.dalle_finestre(*x) for k, (x, _) in PEZZI.items()}
        storti = {k: (visti[k], y) for k, (_, y) in PEZZI.items() if visti[k] != y}
        esito("di una voce il certificato dice la sola differenza sua, anche se il testo accanto e' cambiato: " + "; ".join(PEZZI), not storti, storti)
        # l'avviso tace delle sole lettere del refuso
        sua = [*R.dei_cambi(v, [cambio(0, ("absorbtion", "absorption"))], PASSO).values()]
        n_b, n_t = al(0, 760, "btion")[0], al(0, 760, "teh")[0]
        differenza = lambda pdf, md, quali, posto=None: {"pagina": 1, "tipo": "testo", "nota": f"solo nel PDF: '{pdf}'  solo nel .md: '{md}'", "segno": {"caratteri": quali, "posto": posto}}  # noqa: E731
        visti = [R.lo_spiega(sua, x) for x in (differenza("b", "p", [n_b]), differenza("t", "d", [n_t]), differenza("b", "q", [n_b]), differenza("", "p", [], n_t), differenza("b", "p", [n_b + 1]))]
        in_formula = [*R.dei_cambi(v, [cambio(5, ("$p = r_{o} / z_{o}$", "$q = r_{0} / z_{0}$"))], PASSO).values()]
        esito("una differenza dal PDF e' quella del refuso solo se cambia le sue lettere, nello stesso modo; di una formula che cambia in piu' modi non si dice", visti == [True, False, False, False, False]
              and not R.lo_spiega(in_formula, {**differenza("oop", "00q", [*due_o, al(1, 780, "p = r")[0]]), "pagina": 2}), visti)
        insieme_ = [*R.dei_cambi(v, [cambio(0, ("absorbtion", "absorption"), ("fast", "last"))], PASSO).values()]
        esito("di piu' refusi dichiarati insieme si sa quale le parole della persona non nominano", [x["stampa"] for x in R.non_nominati(insieme_, "la pagina stampa «absorbtion»")] == ["fast"], insieme_)

        # il certificato dichiara cio' che il testo porta ancora
        nuovi = [GIUSTO, *MD[1:5], MD[5].replace(*RO), MD[6].replace("teh", "the"), MD[7], *MD[9:]]
        fatti = [*R.dei_cambi(v, [cambio(0, ("absorbtion", "absorption"), ("teh", "the")), cambio(5, RO), cambio(6, ("teh", "the")), TOLTO], PASSO).values()]
        restano = lambda blocchi: [(x["stampa"][:12]) for x in R.corretti([{"n": 1, "chi": "Ada Neri", "quando": "2026-12-20", "refusi": fatti}], [], "\n\n".join(blocchi) + "\n")]  # noqa: E731
        visti = [restano(nuovi), restano([nuovi[0].replace("absorption of", "absorbtion of"), *nuovi[1:]]), restano([*nuovi[:5], "The constant is small.", *nuovi[6:]]), restano([*nuovi[:8], MD[7], *nuovi[8:]]),
                 restano([nuovi[0].replace("stops later", "ends soon"), *nuovi[1:]])]
        TUTTI = ["absorbtion", "of teh gel", "$p = r_{o} /", "at teh start", "A line of th"]
        senza_uno = lambda n: sorted(x for m, x in enumerate(TUTTI) if m != n)  # noqa: E731
        esito("il certificato dichiara i refusi che il testo porta ancora corretti, e non quello che la persona ha rimesso com'era, quello di una frase riscritta, il paragrafo doppio tornato; se il testo cambia altrove restano tutti",
              [sorted(x) for x in visti] == [sorted(TUTTI), senza_uno(0), senza_uno(2), senza_uno(4), sorted(TUTTI)], visti)
        # le riscritture dopo: il posto si segue, anche se accanto cambia altro
        def riscrittura(n: int, prima: list[str], dopo: list[str], refusi_=()) -> dict:
            return {"n": n, "chi": "Ada Neri", "quando": "2026-12-20", "cambi": RS.cambi_fra(prima, dopo), "refusi": [dict(x, n=n) for x in refusi_]}

        def dopo_(prima: str, dopo: str, *altre: str, in_testa: list[str] = ()) -> list[str]:
            """Un refuso corretto in un paragrafo, e le correzioni venute dopo: che cosa ne dichiara il certificato. in_testa sono paragrafi messi prima, dopo il refuso."""
            testi_ = [["Un titolo.", prima, "La fine."], ["Un titolo.", dopo, "La fine."], *(["Un titolo.", *in_testa, x, "La fine."] for x in altre)]
            t_ = R.tratti_fra(prima, dopo)[0]
            suo = {"pagina": 1, "stampa": prima[t_[0]:t_[1]], "testo": dopo[t_[2]:t_[3]], "smentisce": "", "trovato": "", "nel_pdf": True, "posto": {"blocco": 1, "paragrafo": dopo, **R.posto_di(dopo, t_[2], t_[3], prima[t_[0]:t_[1]])}}
            rr = [riscrittura(n, x, y, [suo] if n == 1 else ()) for n, (x, y) in enumerate(zip(testi_, testi_[1:]), 1)]
            return [x["stampa"] for x in R.corretti(rr, [], "\n\n".join(testi_[-1]) + "\n") if x["testo"] in "\n\n".join(testi_[-1])]
        SEGUE = {"una virgola subito dopo": (dopo_("In the absorbtion the gel", "In the absorption the gel", "In the absorption, the gel"), ["absorbtion"]), "la parola accanto": (dopo_("the liqiud is 46 mm", "the liquid is 46 mm", "the liquid is 45 mm"), ["liqiud"]),
                 "un paragrafo messo prima": (dopo_("the liqiud is cold", "the liquid is cold", "the liquid is cold", in_testa=["Uno nuovo.", "Un altro."]), ["liqiud"]), "solo uno spazio": (dopo_("of thegel is", "of the gel is"), ["thegel"]),
                 "solo un'altezza": (dopo_("is 5 x 10-3 in", "is 5 x $10^{-3}$ in", "is 5 x $10^{-3}$ m in"), ["10-3"]), "la parola com'era": (dopo_("the liqiud is", "the liquid is", "the liqiud is"), []), "un'altra parola": (dopo_("the liqiud is", "the liquid is", "the water is"), []),
                 "la parola doppia tornata": (dopo_("of the the gel", "of the gel", "of the the gel"), []), "accanto alla parola doppia tolta": (dopo_("of the the gel", "of the gel", "of the gels"), ["the "]),
                 "la copia che resta, cambiata": (dopo_("of the the gel", "of the gel", "of a gel"), []), "lo spazio tornato com'era": (dopo_("of thegel is", "of the gel is", "of thegel is"), []),
                 "l'altezza tornata com'era": (dopo_("is 5 x 10-3 in", "is 5 x $10^{-3}$ in", "is 5 x 10-3 in"), []), "la stessa formula, scritta in un altro modo": (dopo_("is 5 x 10-3 in", "is 5 x $10^{-3}$ in", "is 5 x $10^{ -3 }$ in"), ["10-3"]),
                 "un altro numero, dove la forma stampata sta dentro quella giusta": (dopo_("is 1 at 46 mm", "is 1.3 at 46 mm", "is 1.3 at 45 mm"), ["1"]), "e un simbolo senza il suo indice": (dopo_("the r at 46 mm", "the $r_{0}$ at 46 mm", "the $r_{0}$ at 45 mm"), ["r"]),
                 "un altro segno della stessa formula": (dopo_("is $q = r_{o}$ in", "is $q = r_{0}$ in", "is $p = r_{0}$ in"), []), "lui, nella formula": (dopo_("is $q = r_{o}$ in", "is $q = r_{0}$ in", "is $q = r_{1}$ in"), []),
                 "un segno tolto dalla formula, e poi un altro cambio": (dopo_("is $q == r$ in", "is $q = r$ in", "is $p = r$ in"), []), "un'altra formula": (dopo_("is $r_{o}$ in", "is $r_{0}$ in", "is $T$ in"), [])}
        storti = {k: x for k, x in SEGUE.items() if x[0] != x[1]}
        # una lettera si mostra con le parole accanto, che possono cambiare dopo
        F_, G_, H_ = (["Un titolo.", f"a ratio {x} v/v of salt"] for x in ("of 1:1", "of 3:1", "near 3:1"))
        una_ = {"pagina": 1, "stampa": "ratio of 1:1 v", "testo": "ratio of 3:1 v", "smentisce": "", "trovato": "", "nel_pdf": True, "posto": {"blocco": 1, "paragrafo": G_[1], "da": 11, "a": 12, "stampato": "1"}}
        dopo_h = [riscrittura(1, F_, G_, [una_]), riscrittura(2, G_, H_)], "\n\n".join(H_) + "\n"
        accanto_ = [(x["stampa"], x["testo"]) for x in R.corretti(dopo_h[0], [], dopo_h[1])], [(x["stampa"], x["testo"]) for x in R.persi(*dopo_h)]
        esito("se cambia una parola accanto, che con il refuso si mostra, la stampa non la segue: la pagina non ha la parola nuova, e il refuso e' da guardare", accanto_ == ([], [("ratio of 1:1 v", "ratio of 3:1 v")]), accanto_)
        # la stampa e' un fatto della pagina, e cio' che il testo dice adesso deve stare fra lei e cio' che la persona ha approvato
        FRA = {"la svista corretta": (("absorbtion", "absorpton", "absorption"), True), "una lettera che nessuno ha approvato": (("absorbtion", "absorption", "adsorption"), False),
               "l'errore della lettura corretto dopo": (("absorbtion", "adsorption", "absorption"), True), "tornata com'era": (("absorbtion", "absorption", "absorbtion"), True), "un'altra parola": (("absorbtion", "absorption", "uptake"), False)}
        storti = {k: x for k, (x, y) in FRA.items() if R.fra(*x) != y}
        esito("un refuso approvato spiega cio' che il testo dice adesso solo se la differenza dalla pagina e' una che la persona ha approvato: " + "; ".join(FRA), not storti, storti)
        # la correzione che toglie insieme un errore della lettura e uno dell'autore
        LETTO_MALE = verifica_finta([MD[0].replace("absorbtion", "adsorbtion"), *MD[1:]])
        x = [*R.dei_cambi(LETTO_MALE, [cambio(0, ("adsorbtion", "absorption"), md=LETTO_MALE.md)], PASSO).values()]
        detto_ = R.a_parole(x)
        esito("che cosa stampa la pagina lo dice la pagina, e non il testo di prima, che poteva avere un errore della lettura; il messaggio dice le tre forme",
              [(y["stampa"], y["era"], y["testo"], y["nel_pdf"]) for y in x] == [("absorbtion", "adsorbtion", "absorption", True)] and "la pagina stampa «absorbtion», e nel testo «adsorbtion» diventa «absorption»" in detto_[0], (x, detto_))
        # lo stesso posto della pagina, dichiarato due volte; e uno perso che la persona ha tolto
        A_, B_, C_ = (["Un titolo.", f"The {z} of the gel."] for z in ("absorbtion", "absorption", "uptake"))
        in_pagina = {"pagina": 1, "stampa": "absorbtion", "testo": "absorption", "smentisce": "uno", "trovato": "", "nel_pdf": True, "dove": [0, 4, 13], "posto": {"blocco": 1, "paragrafo": B_[1], "da": 4, "a": 14, "stampato": "absorbtion"}}
        doppio, perso_ = [riscrittura(1, A_, B_, [in_pagina, dict(in_pagina, smentisce="due")])], [riscrittura(1, A_, B_, [in_pagina]), riscrittura(2, B_, C_)]
        tolto_ = [dict(perso_[0], refusi=[dict(perso_[0]["refusi"][0], tolto={"chi": "Ada Neri", "quando": "2026-12-21"})]), perso_[1]]
        visti = [x["smentisce"] for x in R.corretti(doppio, [], "\n\n".join(B_))], [len(R.persi(x, "\n\n".join(C_))) for x in (perso_, tolto_)]
        esito("un refuso dichiarato due volte nello stesso posto della pagina si dichiara una volta, con le due ragioni; uno perso e' da guardare finche' la persona non lo toglie", visti == (["uno; due"], [1, 0]), visti)
        # due refusi che si toccano, approvati uno dopo l'altro: una parola che manca, e quella accanto
        V0_, V1_, V2_ = (["Un titolo.", x] for x in ("The absorbtion gel is wet.", "The absorbtion of gel is wet.", "The absorption of gel is wet."))
        manca_ = {"pagina": 1, "stampa": "The absorbtion gel is", "testo": "The absorbtion of gel is", "smentisce": "manca «of»", "trovato": "", "nel_pdf": True, "dove": [0, 13, 15, True], "posto": {"blocco": 1, "paragrafo": V1_[1], **R.posto_di(V1_[1], 15, 18, "")}}
        accanto_ = dict(in_pagina, smentisce="la parola non esiste", posto={"blocco": 1, "paragrafo": V2_[1], **R.posto_di(V2_[1], 4, 14, "absorbtion")})
        due_ = [riscrittura(1, V0_, V1_, [manca_]), riscrittura(2, V1_, V2_, [accanto_])]
        visti = [(x["smentisce"], stato) for x, stato in R.seguiti(due_, "\n\n".join(V2_))], [stato for _, stato in R.seguiti(due_, "\n\n".join(V2_).replace("absorption", "adsorption"))]
        esito("due refusi che si toccano si dichiarano tutti e due, ognuno con la sua ragione; una parola accanto che nessuno ha approvato li lascia da guardare",
              visti[0] == [("manca «of»", ""), ("la parola non esiste", "")] and "perso" in visti[1], visti)
        POSTI = {"una parola e il vuoto accanto": ([0, 4, 13], [0, 13, 15, True], False), "un vuoto dentro la parola": ([0, 4, 13], [0, 7, 8, True], True), "lo stesso vuoto": ([0, 13, 15, True], [0, 13, 13, True], True),
                 "due pezzi della stessa parola": ([0, 4, 13], [0, 8, 8], True), "un'altra pagina": ([0, 4, 13], [1, 4, 13], False), "due vuoti ai lati di un carattere solo": ([0, 4, 6, True], [0, 6, 8, True], False), "un segno accanto alla parola": ([0, 4, 13], [0, 13, 13, True], False)}
        storti = {k: x for k, (a, b, x) in POSTI.items() if {R.nello_stesso_posto({"dove": p}, {"dove": q}) for p, q in ((a, b), (b, a))} != {x}}
        esito("due refusi stanno nello stesso posto se uno e' dentro l'altro, e non se si toccano: " + ", ".join(POSTI), not storti, storti)
        y_ = {"da": 4, "a": 10, "stampato": "liqd"}
        z_ = R.senza_gli_altri({"paragrafo": "the liquid is", "da": 11, "a": 13, "stampato": "is"}, [y_, dict(y_)])
        tolta_ = R.senza_gli_altri({"paragrafo": "the liquid of gel", "da": 11, "a": 14, "stampato": ""}, [{"da": 4, "a": 4, "stampato": "of "}, {"da": 4, "a": 10, "stampato": "liqiud"}])
        esito("una parola di troppo tolta davanti a una corretta si rimettono tutte e due", tolta_["paragrafo"] == "the of liqiud of gel" and tolta_["paragrafo"][tolta_["da"]:tolta_["a"]] == "of ", tolta_)
        esito("un refuso dichiarato due volte si rimette com'era stampato una volta sola, e il posto degli altri resta il loro", (z_["paragrafo"], z_["paragrafo"][z_["da"]:z_["a"]]) == ("the liqd is", "is"), z_)
        # la riscrittura 1 aggiunge un paragrafo, la 2 corregge il refuso, la persona annulla la 1, e poi corregge il paragrafo dopo
        G0_, G1_ = ["Un titolo.", "Uno nuovo.", "The liqiud is cold.", "It is 46 mm."], ["Un titolo.", "Uno nuovo.", "The liquid is cold.", "It is 46 mm."]
        in_mezzo_ = {"pagina": 1, "stampa": "liqiud", "testo": "liquid", "smentisce": "", "trovato": "", "nel_pdf": True, "posto": {"blocco": 2, "paragrafo": G1_[2], "da": 4, "a": 10, "stampato": "liqiud"}}
        senza_la_1 = [riscrittura(2, G0_, G1_, [in_mezzo_]), riscrittura(3, [G1_[0], *G1_[2:]], [G1_[0], G1_[2], "It is 45 mm."])], "\n\n".join([G1_[0], G1_[2], "It is 45 mm."])
        visti = [x["stampa"] for x in R.corretti(senza_la_1[0], [], senza_la_1[1])], R.persi(*senza_la_1)
        esito("il posto di un refuso si segue anche se la persona annulla una riscrittura venuta prima della sua, che aveva aggiunto un paragrafo", visti == (["liqiud"], []), visti)
        # lo stesso «sì» corregge altro nella parola del refuso, o la riscrive com'e' stampata
        DETTO_B = {"refuso": {"refuso": {"perche": "la parola non esiste", "lettori": [{"modello": "uno"}]}}}
        L.dei_punti = lambda *_: DETTO_B
        CORRETTA_ = verifica_finta([MD[0].replace("absorbtion", "absorption"), *MD[1:]])
        x, tornano_ = R.delle_voci(types.SimpleNamespace(raw=None, suf=""), MISTA, ["p:refuso"], CORRETTA_, {"refuso": dict(MISTA.punti[0], id="nuovo")})
        y, tornano = R.delle_voci(types.SimpleNamespace(raw=None, suf=""), MISTA, ["p:refuso"], verifica_finta(MD), {})
        L.dei_punti = dei_punti_
        esito("un refuso gia' giusto si dice con cio' che porta il testo nuovo, se lo stesso «sì» corregge altro nella sua parola; se la riscrive com'e' stampata la persona legge che un lettore dice il contrario",
              [(z["stampa"], z["testo"], sorted(R.voci_di(z))) for z in x.values()] == [("absorbtion", "absorption", ["nuovo", "refuso"])] and tornano_ == [] and y == {} and tornano == ["la parola non esiste"]
              and "i lettori non sono d'accordo" in R.che_si_rimettono(tornano)[0] and "la parola non esiste" in R.che_si_rimettono(tornano)[0], (x, tornano_, y, tornano))
        LUNGA_ = "$\\frac{\\left(1-\\phi\\right)\\rho_{g}c_{p,g}T_{g}h_{c}A\\varepsilon\\sigma q_{v}V\\rho_{l}}{\\rho_{l}c_{p,l}T_{l}+\\rho_{s}c_{p,s}T_{%s}}$"
        x, y = R.accorciati(*L.cambia_in(LUNGA_ % "o", LUNGA_ % "0"))
        esito("di una formula lunga scritta senza spazi si vede il pezzo che cambia, con il suo indice intero", x != y and "[pedice o]" in x and "[pedice 0]" in y, (x, y))
        esito("un refuso corretto si segue nelle correzioni venute dopo, e il certificato lo dichiara finche' il testo porta la sua: " + "; ".join(SEGUE), not storti, storti)
        # il paragrafo che si sposta, e i numeri dei paragrafi che un annullamento ha cambiato
        def dopo_i_giri(*altri: list[str], annullate: tuple[int, ...] = (), adesso: list[str] | None = None) -> tuple[list[str], list[str]]:
            """Di un refuso corretto nel terzo di cinque paragrafi, che cosa il certificato dichiara e che cosa dice perso dopo le altre riscritture: altri sono i paragrafi dopo ognuna, e adesso il testo se la persona ne ha annullata una."""
            testi_ = [["Un titolo.", "Una riga.", "the liqiud is cold", "Altre parole.", "La fine."], CORRETTO, *altri]
            suo = {"pagina": 1, "stampa": "liqiud", "testo": "liquid", "smentisce": "", "trovato": "", "nel_pdf": True, "posto": {"blocco": 2, "paragrafo": CORRETTO[2], **R.posto_di(CORRETTO[2], 4, 10, "liqiud")}}
            rr = [riscrittura(n, x, y, [suo] if n == 1 else ()) for n, (x, y) in enumerate(zip(testi_, testi_[1:]), 1) if n not in annullate]
            fine_ = "\n\n".join(adesso or testi_[-1]) + "\n"
            return [x["stampa"] for x in R.corretti(rr, [], fine_)], [x["stampa"] for x in R.persi(rr, fine_)]
        CORRETTO = ["Un titolo.", "Una riga.", "the liquid is cold", "Altre parole.", "La fine."]
        con_ = lambda k, x, testi_=None: [x if n == k else y for n, y in enumerate(testi_ or CORRETTO)]  # noqa: E731
        IN_PIU, SENZA_ = [CORRETTO[0], "Uno nuovo.", *CORRETTO[1:]], [*CORRETTO[:2], *CORRETTO[3:]]
        DUE_LUI, NIENTE_ = (["liqiud"], []), ([], [])
        GIRI = {"spostato in fondo": (dopo_i_giri([*SENZA_, CORRETTO[2]]), DUE_LUI), "spostato, e poi corretto accanto": (dopo_i_giri([*SENZA_, CORRETTO[2]], [*SENZA_, "the liquid is warm"]), DUE_LUI),
                "annullata una riscrittura che non e' l'ultima, e aggiungeva un paragrafo": (dopo_i_giri(IN_PIU, con_(2, "Una riga nuova.", IN_PIU), annullate=(2,), adesso=con_(1, "Una riga nuova.")), DUE_LUI),
                "tolto": (dopo_i_giri(SENZA_), ([], ["liqiud"])), "tolto, e rimesso": (dopo_i_giri(SENZA_, CORRETTO), DUE_LUI), "la sua parola cambiata ancora": (dopo_i_giri(con_(2, "the water is cold")), ([], ["liqiud"])),
                "la parola rimessa com'era": (dopo_i_giri(con_(2, "the liqiud is cold")), NIENTE_), "com'era, e poi un cambio accanto": (dopo_i_giri(con_(2, "the liqiud is cold"), con_(2, "the liqiud is warm")), NIENTE_),
                "com'era, e poi corretta di nuovo": (dopo_i_giri(con_(2, "the liqiud is cold"), CORRETTO), DUE_LUI)}
        storti = {k: x for k, x in GIRI.items() if x[0] != x[1]}
        esito("il posto di un refuso si segue anche se il paragrafo si sposta, o se un annullamento cambia i numeri degli altri; e uno approvato che nel testo non si ritrova si dice perso, salvo che la persona l'abbia rimesso com'era stampato: "
              + "; ".join(GIRI), not storti, storti)
        # dichiarato dopo, con un'altra correzione nello stesso paragrafo
        A_, B_, C_ = ["Un titolo.", "the liqiud is 46 mm"], ["Un titolo.", "the liquid is 46 mm"], ["Un titolo.", "the liquid is 45 mm"]
        rr = [riscrittura(1, A_, B_), riscrittura(2, B_, C_)]
        visti = R.dov_erano(rr[0], rr, C_), R.dov_erano(rr[0], [*rr, riscrittura(3, C_, ["Un titolo.", "the water is 45 mm"])], ["Un titolo.", "the water is 45 mm"])
        esito("una correzione gia' approvata si ritrova nel paragrafo di adesso, anche se intorno e' cambiato altro; se e' cambiata lei no", visti == (([{"blocco": 1, "prima": ["the liqiud is 45 mm"], "dopo": ["the liquid is 45 mm"], "adesso": 1}], 0), ([], 1)), visti)
        # la «l» dentro un numero si dichiara se il testo porta la cifra; e la voce che un lettore ha detto giusta perche' sbaglia la pagina
        L_ = lambda n, **altro: dict({"id": f"l{n}", "tipo": R.REFUSO_L, "esito": "originale", "pagina": "1", "nota": f"il libro stampa «l{n}» con la lettera l al posto della cifra 1: vale «1{n}» (regola)"}, **altro)  # noqa: E731
        visti = [x["stampa"] for x in R.corretti([], [L_("00", pdf="The bed holds 100 beads of glass"), L_("24", pdf="Vol. 124 of the journal"), L_("50", pdf="The film is 150 mm wide")], "The bed holds 100 beads of glass.\n\nThe film is l50 mm wide.\n")]
        ok_ = {"id": "a1", "tipo": "testo", "esito": "ok", "chi": "Ada Neri", "quando": "2026-12-21T10:00", "pagina": "3", "nota": "solo nel PDF: 'b'  solo nel .md: 'p'", "pdf": "of gels□□The absorbtion of the gel is", "md": "The absorption of the gel is fast"}
        senza_posto = [dict(riscrittura(1, ["x"], ["x"], [{"pagina": 3, "stampa": "absorbtion", "testo": "absorption", "smentisce": "", "trovato": "", "nel_pdf": True, "voce": "a1"}]), cambi=[], voci=["p:a1"])]
        sola, una_volta = R.corretti([], [ok_], "The absorption is fast.\n"), R.corretti(senza_posto, [ok_], "The absorption is fast.\n")
        dopo_di_lei = [(len(R.corretti(senza_posto, [], x)), len(R.persi(senza_posto, x))) for x in ("The rate is fast.\n", "The absorbtion is fast.\n")]
        esito("la «l» dentro un numero si dichiara solo dove il testo porta la cifra, e non in una testata che il testo non ha; una voce chiusa nel registro da sola non dichiara niente, perche' approvato e' cio' che la persona ha letto e sta nella "
              "riscrittura; di un refuso senza un posto suo conta che il testo porti la forma giusta", visti == ["l00"] and sola == [] and len(una_volta) == 1 and dopo_di_lei == [(0, 1), (0, 0)], (visti, sola, una_volta, dopo_di_lei))
        PASSI = {"nel .md, con un indice": ("dice «the distance r₀ to the axis»", True), "in un altro posto del documento": ("altrove scrive «its absorption stops later»", True), "con dei puntini": ("dice «the distance r₀ … absorption stops»", True),
                 "che non c'e'": ("dice «the lateral distance r₀»", False), "corto": ("dice «r₀»", True), "nessuno": ("la parola non esiste", True), "la forma giusta, che altrove non c'e'": ("si scrive «crystalline»", True)}
        visti = {k: R.si_ritrova(v, x, ("cristaline", "crystalline")) for k, (x, _) in PASSI.items()}
        esito("un passo citato fra «» si cerca nel documento: " + "; ".join(PASSI), visti == {k: y for k, (_, y) in PASSI.items()}, visti)
        doc.close()

print(f"PROVE DEI REFUSI: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di sosia.py: fra due segni che a occhio si confondono, le tre cose che dicono quale sia sono vere, e dove non si sanno tacciono.

Perche' esiste. La persona decide su questa frase, perche' nel ritaglio e nel disegno i due segni sono uguali. Un conto sbagliato, o una misura
presa da un altro segno, le farebbe scrivere nel testo l'errore che voleva togliere; e un conto che non c'entra, come quanti «1» ci sono in tutto
il documento, sembra una prova e non lo e'.

Che cosa prova: quali segni si confondono, e con che nome si dicono; e, dove ci sono le librerie dei PDF, su una pagina disegnata: di un indice la
lettera a cui sta accanto, e quante volte altrove; la misura che distingue la cifra dalla lettera e la minuscola dalla maiuscola, per l'altezza o
per la larghezza, e che lo dice se non distingue, o se smentisce il testo del PDF; che di una cifra da sola non si conta niente, e di una parola intera
con una maiuscola diversa non si parla; che di piu' segni nello stesso punto si dice una volta; e la cella di una tabella.

Uso:  python -I prova_sosia.py        esce con 1 se una prova non passa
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
import sosia as S  # noqa: E402

ESITI, A = [], chr(10)


def esito(nome: str, bene, dettaglio="") -> None:
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[:2500].replace(A, A + "      "), flush=True)


si, no = ("o0", "0O", "1l", "Il", "wW", "vν", "ρp"), ("ab", "oo", "w0", "l0", "mM", "5S")
esito("si confondono la cifra e la lettera, la minuscola e la maiuscola con la stessa forma, la latina e la greca; non due lettere diverse, ne' un segno con se' stesso",
      all(S.si_confondono(*x) for x in si) and not any(S.si_confondono(*x) for x in no), [(x, S.si_confondono(*x)) for x in si + no])
nomi = {c + x: S.nome(c, x) for c, x in ("0o", "o0", "O0", "l1", "1l", "Il", "wW", "Ww", "vν", "νv", "Kκ", "αa", "aα", "0ο", "1ι")}
esito("ogni segno si dice con cio' che lo distingue dall'altro", nomi == {
    "0o": "la cifra 0", "o0": "la lettera o", "O0": "la lettera O maiuscola", "l1": "la elle minuscola", "1l": "la cifra 1", "Il": "la i maiuscola",
    "wW": "la w minuscola", "Ww": "la W maiuscola", "vν": "la v latina", "νv": "la nu greca", "Kκ": "la K latina", "αa": "l'alfa greca", "aα": "la a latina",
    "0ο": "la cifra 0", "1ι": "la cifra 1"}, nomi)
esito("zero volte e' «mai», e una e' «una volta»", [S.quante_volte(n) for n in (0, 1, 7)] == ["mai", "una volta", "7 volte"])


def pdf_di_prova(righe) -> bytes:
    """Un PDF di una pagina: di ogni riga la y e i suoi pezzi, (testo, corpo, quanto piu' in alto)."""
    testo = "BT " + " ".join(f"1 0 0 1 60 {y} Tm " + " ".join(f"/F1 {corpo} Tf {alto} Ts ({t}) Tj" for t, corpo, alto in pezzi) for y, pezzi in righe) + " ET"
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               f"<< /Length {len(testo)} >>{A}stream{A}{testo}{A}endstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    out, pos = "%PDF-1.4" + A, []
    for n, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{n} 0 obj{A}{o}{A}endobj{A}"
    inizio = len(out)
    out += f"xref{A}0 {len(oggetti) + 1}{A}0000000000 65535 f {A}" + "".join(f"{x:010d} 00000 n {A}" for x in pos)
    return (out + f"trailer{A}<< /Size {len(oggetti) + 1} /Root 1 0 R >>{A}startxref{A}{inizio}{A}%%EOF{A}").encode("latin-1")


try:
    import pypdfium2 as pdfium
    import verifica as VV
except ImportError:
    print("nota  le prove sulla pagina non girano: a questo Python manca pypdfium2", flush=True)
else:
    def riga(*pezzi) -> list:
        """I pezzi di una riga: un testo sulla riga, o un indice, scritto con «_» davanti."""
        return [(p[1:], 8, -2) if p[0] == "_" else (p, 12, 0) for p in pezzi]
    RIGHE = [(780, riga("The constant p = r", "_o", " / z", "_o", " is the ratio of the distance r", "_0", " to the")),
             (760, riga("axial distance z", "_0", ", and the square of r", "_0", " sits in the last equation.")),
             (740, riga("The weight M", "_w", " is not M", "_W", ", as M", "_w", " says, and M", "_w", " agrees.")),
             (720, riga("A liquid D", "_l", " flows, and D", "_l", " again; k", "_1", " is another, k", "_1", " too.")),
             (700, riga("In 2021 the case 1 was open: Case 1 closed, and l is a length.")),
             (680, riga("a", "_FCS", " and a", "_FcS", " and a", "_FCS", " end; sample 1O7 and sample 107 and sample 107.")),
             (660, riga("The sum q = u", "_o", " + u", "_o", " is that of u", "_0", "; the bed held l00 beads, and 100 more."))]
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "prova.pdf"
        f.write_bytes(pdf_di_prova(RIGHE))
        doc = pdfium.PdfDocument(str(f))
        pg = VV.Pagina(doc, 0)
        v = types.SimpleNamespace(pagina=lambda p: pg, doc=doc, mappa={"pagine": [0]})
        testo = "".join(pg.ch)

        def al(prima: str, c: str, volta: int = 0) -> int:
            """Il numero del carattere c che sta subito dopo quelle parole, contando da zero le volte che ci sono."""
            i = -1
            for _ in range(volta + 1):
                i = testo.index(prima + c, i + 1)
            return i + len(prima)

        def punto(*segni: tuple[int, str], tipo: str = "formula in linea", **altro) -> dict:
            return {"pagina": 1, "tipo": tipo, "nota": f"solo nel PDF: '{''.join(testo[n] for n, _ in segni)}'  solo nel .md: '{''.join(c for _, c in segni)}'",
                    "segno": {"caratteri": [n for n, _ in segni], "posto": segni[0][0]}, **altro}

        def dice(*segni, **altro) -> str:
            return S.Sosia(v).frase(punto(*segni, **altro))
        r_o, z_o = al("p = r", "o"), al("/ z", "o")
        una = dice((r_o, "0"))
        esito("di un indice dice che cosa il PDF ha scritto, quanto e' alto il segno e quanto lo sarebbe ognuno dei due, e quante volte altrove la stessa lettera ha l'uno e l'altro",
              una.startswith("A occhio la lettera o e la cifra 0 qui si confondono: il PDF ha scritto la lettera o. Il segno è alto 4,") and "la cifra 0 è alta 5," in una
              and una.endswith("Altrove nel PDF «r» ha a pedice 2 volte la cifra 0, e mai la lettera o."), una)
        due = dice((r_o, "0"), (z_o, "0"))
        esito("di due segni uguali nello stesso punto la misura si dice una volta, e il conto di ogni simbolo", due.count("Il segno è") == 1
              and due.endswith("«r» ha a pedice 2 volte la cifra 0, e mai la lettera o; «z» ha a pedice una volta la cifra 0, e mai la lettera o."), due)
        grande = dice((al("not M", "W"), "w"))
        esito("la maiuscola e la minuscola di un indice le distingue l'altezza, e il conto non comprende il segno di cui si parla",
              "il PDF ha scritto la W maiuscola" in grande and grande.endswith("«M» ha a pedice 3 volte la w minuscola, e mai la W maiuscola."), grande)
        elle = dice((al("liquid D", "l"), "1"))
        esito("dove l'altezza e' la stessa decide la larghezza", "Il segno è largo" in elle and "la cifra 1 è larga" in elle and elle.endswith(
            "«D» ha a pedice una volta la elle minuscola, e mai la cifra 1."), elle)
        sola = dice((al("the case ", "1"), "l"))
        esito("di una cifra da sola non si conta quante volte sta nel documento: non direbbe che cosa sia questa", "Altrove" not in sola and "la cifra 1" in sola, sola)
        solo, nessuno = dice((al("and l is ", "a"), "α")), S.Sosia(v).altrove(0, al("is not M", "W"), "W", "x")
        esito("la «a» che e' anche un articolo non si conta; e di un simbolo che altrove non c'e', in nessuno dei due modi, si dice cosi'", "l'alfa greca" in solo and "Altrove" not in solo
              and nessuno == "«M» non ha a pedice né la W maiuscola né la x minuscola", (solo, nessuno))
        doppio = dice((al("q = u", "o"), "0"), (al(" + u", "o"), "0"))
        esito("se lo stesso simbolo sta due volte nel punto, l'uno non e' «altrove» per l'altro", doppio.endswith("Altrove nel PDF «u» ha a pedice una volta la cifra 0, e mai la lettera o."), doppio)
        n_ = testo.index("100 beads")
        stampata = S.Sosia(v).frase({"pagina": 1, "tipo": "testo", "nota": "solo nel PDF: '1'  solo nel .md: 'l'", "segno": {"caratteri": [n_], "posto": n_}})
        esito("di una «l» stampata dentro un numero dice che il PDF ha scritto la elle, anche se una regola la conta come la cifra", n_ in pg.refusi_l and "il PDF ha scritto la elle minuscola" in stampata
              and "e non quella di ciò che il PDF ha scritto" not in stampata, (pg.refusi_l, stampata))
        esito("di un carattere di un font di simboli che la tabella non traduce non dice niente: il suo codice non e' cio' che la pagina stampa",
              S.Sosia(v).frase(dict(punto((r_o, "0")), nota="solo nel PDF: 'o'  solo nel .md: '0'; carattere non tradotto dalla tabella dei simboli: font Symbol, U+006F, senza riga")) == "")
        z = S.Sosia(v)
        z.di_solito = lambda c, p, n: (4.0, 3.0, True) if c == "o" else (6.0, 3.0, False)
        altro_ = z.frase(punto((r_o, "0")))
        esito("se la misura di un segno viene da un altro carattere tipografico lo dice", "la lettera o è alta 4,0, la cifra 0 è alta 6,0, misurata in un altro carattere." in altro_, altro_)
        esito("di una parola con una maiuscola diversa non si parla: la dicono le lettere accanto", dice((al("open: ", "C"), "c")) == "", dice((al("open: ", "C"), "c")))
        lunga, numero = dice((al("F", "c"), "C")), dice((al("sample 1", "O"), "0"))
        esito("di un indice di piu' lettere, e di un numero, si conta la parola intera", "Altrove" not in lunga and numero.endswith("Altrove nel PDF c'è 2 volte «107», e mai «1O7»."),
              (lunga, numero))
        due_lettere = dice((al("says, and M", "w"), "W"), (al("liquid D", "l"), "x"))
        esito("di piu' segni diversi si parla solo di quelli che si confondono con cio' che il .md porta", "la w minuscola" in due_lettere and "elle" not in due_lettere, due_lettere)
        esito("un punto senza caratteri, uno su un segno e uno la cui pagina e' un'altra non hanno una frase",
              [S.Sosia(v).frase(x) for x in ({"pagina": 1, "tipo": "testo", "nota": "", "segno": None}, dict(punto((r_o, "0")), nota="segni solo nel PDF: 'o'  solo nel .md: '0'"),
                                             {**punto((r_o, "0")), "segno": {"caratteri": [r_o], "posto": r_o, "altrove": 0}})] == ["", "", ""])
        z = S.Sosia(v)
        vera = z.misura
        z.misura = lambda p, n: tuple(x * 1.45 for x in vera(p, n)) if n == r_o else vera(p, n)
        smentisce = z.frase(punto((r_o, "0")))
        z.misura = lambda p, n: tuple(x * 1.2 for x in vera(p, n)) if n == r_o else vera(p, n)
        a_meta = z.frase(punto((r_o, "0")))
        z.misura = lambda p, n: (pg.taglia[n] / 2, pg.taglia[n] / 3)
        uguali = z.frase(punto((r_o, "0")))
        z.misura = lambda p, n: None
        niente = z.frase(punto((r_o, "0")))
        esito("se la misura e' quella dell'altro segno lo dice; se sta in mezzo, o non li distingue, dice che non decide; e di un segno che non si misura tace", "sta in mezzo fra le due, e non decide" in a_meta and "è quella che ha" not in a_meta and
              "La misura è quella che ha la cifra 0, e non quella di ciò che il PDF ha scritto." in smentisce and "la misura non li distingue" in uguali
              and "Il segno è" not in niente and "Altrove" in niente, (smentisce, uguali, niente))
        cella = [n for n in range(al("sample 1", "O") - 1, al("sample 1", "O") + 2)]
        in_tabella = [S.Sosia(v).frase({"pagina": 1, "tipo": "tabella", "nota": "riga 2 della tabella: cella riga 2, colonna 1: in quella posizione", "md": x,
                                        "segno": {"caratteri": [], "posto": None, "cella": cella}}) for x in ("$107$", "1O7", "1O8", "10")]
        esito("di una cella di tabella contano i soli posti diversi, e se uno non si confonde non se ne parla", "la lettera O maiuscola" in in_tabella[0] and in_tabella[1:] == ["", "", ""],
              in_tabella)
        doc.close()

print(f"PROVE DI SOSIA: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

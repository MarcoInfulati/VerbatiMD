#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di pdf2md.py applica_correzioni_libere: quando una correzione libera della persona entra nel testo
rigenerato, e quando no. E le prove di scrivi_indice sulla riga dello stato della verifica nella testata di index.md.

Perche' esiste. Una correzione libera non ha un punto della verifica che dica il posto: la dice solo il prima, che
deve stare una volta sola nel testo che pdf2md.py rigenera, e nella pagina che la correzione porta. Se il prima sta
due volte, o in un'altra pagina, applicarla scriverebbe nel .md un testo dove la persona non l'ha approvato. Ogni
prova da' a applica_correzioni_libere blocchi e origini finti e un registro delle correzioni libere, e confronta i
blocchi e il file dell'esito con l'atteso. Il dopo che porta una riga vuota non entra, perche' spezzerebbe il blocco
e la sua corrispondenza con la mappa; un dopo su due righe si'. E il registro e le libere insieme
(applica_le_correzioni): una correzione del registro confermata dopo una libera ha il prima copiato dal .md che
porta gia' la libera, e una libera confermata dopo una del registro il prima copiato dal .md che porta quella; le
due devono entrare in tutti e due i versi. Una libera il cui prima si e' trovato piu' volte non entra dopo che un'altra le
ha tolto l'ambiguita', perche' l'occorrenza che resta non e' quella che la persona ha approvato; una confermata
dopo un'altra, con il prima che sta una volta sola nel .md che porta quella, si'; una ritirata non entra.
E la regola fissa dello spazio prima di una virgola o di un punto: i posti che riconosce e quelli che lascia - le
formule, il codice, gli indirizzi, i numeri e le estensioni, i puntini di sospensione, il segno in testa a una riga o
a una cella, il punto dopo un numero in testa alla riga, che farebbe un elenco numerato -; e la correzione del
registro o libera con lo spazio nel prima, che non si cerca senza lo spazio: torna alla persona.
La riga dello stato della verifica, «- Verification: ...», la scrive il programma, e una persona puo' scrivere una nota
in coda a lei: alla conversione successiva la parte del programma si riscrive, e la nota torna dietro la riga nuova,
anche quando lo stato cambia. Una riga dello stato che non porta una coda del programma non si sa dove finisca: si
salva in index-righe-tolte.txt, e un avviso lo dice; cosi' una seconda riga dello stato con una nota, perche' la riga
nuova e' una sola. Ogni prova da' a scrivi_indice uno stato della verifica, l'indice generato la volta prima, quello
che la persona ha cambiato e quello generato ora, e confronta index.md, dopo due giri, il file delle righe tolte e gli
avvisi con l'atteso.
pdf2md.py vuole pypdfium2: la prova gli da' un modulo finto, perche' queste funzioni non aprono il PDF.

Che cosa non prova: il giro intero di pdf2md.py, che vuole MinerU; il giro da controllo.py correggi a pdf2md.py lo
prova prova_controllo.py.

Uso:  python -I prova_pdf2md.py        esce con 1 se una prova non passa
"""
import ast
import difflib
import re
import json
import os
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

QUI = Path(__file__).resolve().parent
ESITI = []
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GUIDA = r"""
import json, sys, tempfile, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
dati = json.loads(sys.argv[2])
with tempfile.TemporaryDirectory() as t:
    raw = Path(t)
    libere = {"correzioni": dati["correzioni"]}
    if dati.get("ritirate"):
        libere["ritirate"] = [{"id": i, "chi": "Ada", "quando": "2026-01-02"} for i in dati["ritirate"]]
    (raw / "correzioni-libere.json").write_text(json.dumps(libere), encoding="utf-8")
    blocchi = dati["blocchi"]
    origini = [{"fonti": [{"p": p}]} for p in dati["pagine"]]
    registro = None
    if dati.get("registro") is not None:
        (raw / "correzioni.json").write_text(json.dumps({"correzioni": dati["registro"]}), encoding="utf-8")
        pdf2md.applica_le_correzioni(blocchi, origini, raw, "")
        registro = json.loads((raw / "correzioni-esito.json").read_text(encoding="utf-8"))
    else:
        pdf2md.applica_correzioni_libere(blocchi, origini, raw, "")
    esito = json.loads((raw / "correzioni-libere-esito.json").read_text(encoding="utf-8"))
print(json.dumps({"blocchi": blocchi, "esito": esito, "registro": registro, "avvisi": pdf2md.avvisi}))
"""


def applica(blocchi, pagine, correzioni, registro=None, ritirate=None):
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI),
                        json.dumps({"blocchi": blocchi, "pagine": pagine, "correzioni": correzioni,
                                    "registro": registro, "ritirate": ritirate})],
                       capture_output=True, env={k: v for k, v in os.environ.items()
                                                 if not k.upper().startswith("VERBATIMD_")})
    out = r.stdout.decode("utf-8", "replace")
    try:
        return json.loads(out[out.index("{"):]), out + r.stderr.decode("utf-8", "replace")
    except ValueError:
        return {}, out + r.stderr.decode("utf-8", "replace")


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + str(dettaglio)[-1500:])


BLOCCHI = ["*If the efficiency is $\\eta$, what is it?*", "the value $x$ , as discussed, and $y$ , where y is.",
           "Twice here. Twice here.", "In the table."]
PAGINE = [70, 40, 1, 78]


def c(i, prima, dopo, pagine):
    return {"id": i, "prima": prima, "dopo": dopo, "pagine": pagine, "chi": "Ada", "quando": "2026-01-01",
            "prova": "la persona l'ha approvata vedendo il prima, il dopo e la pagina del PDF"}


g, det = applica(BLOCCHI, PAGINE, [c("L1", "*If the", "If the", [71]), c("L2", "it?*", "it?", [71]),
                                   c("L3", "$ , as", "$, as", [41]), c("L4", "In the", "In all the", [79])])
esito("una correzione libera il cui prima sta una volta sola, nella sua pagina, si applica: toglie e aggiunge",
      g.get("blocchi") == ["If the efficiency is $\\eta$, what is it?", "the value $x$, as discussed, and $y$ , where y is.",
                           "Twice here. Twice here.", "In all the table."]
      and g.get("esito") == {"applicate": ["L1", "L2", "L3", "L4"], "non_applicate": []}, det)

g, det = applica(BLOCCHI, PAGINE, [c("D", "Twice here", "Once here", [2]), c("A", "the table", "the tables", [5]),
                                   c("N", "non c'e'", "x", [2])])
non = {x["id"]: x["motivo"] for x in g.get("esito", {}).get("non_applicate", [])}
esito("una correzione libera il cui prima sta due volte, in un'altra pagina o in nessun posto non si applica, e gli "
      "avvisi lo dicono",
      g.get("blocchi") == BLOCCHI and non == {"D": "testo trovato piu' volte", "A": "testo trovato in un'altra pagina",
                                              "N": "testo non trovato"}
      and sum("correzione libera" in x for x in g.get("avvisi", [])) == 3, det)

g, det = applica(BLOCCHI, PAGINE, [c("V", "Twice here. Twice", "Twice here.\n\nTwice", [2])])
non = {x["id"]: x["motivo"] for x in g.get("esito", {}).get("non_applicate", [])}
esito("una correzione libera il cui dopo porta una riga vuota non si applica, e lo dice: spezzerebbe il blocco",
      g.get("blocchi") == BLOCCHI and non == {"V": "il dopo porta una riga vuota"}
      and any("correzione libera V non applicata: il dopo porta una riga vuota" in x for x in g.get("avvisi", [])), det)

g, det = applica(BLOCCHI, PAGINE, [c("U", "Twice here. Twice", "Twice here.\nTwice", [2])])
esito("una correzione libera il cui dopo va a capo senza una riga vuota si applica",
      g.get("blocchi") == BLOCCHI[:2] + ["Twice here.\nTwice here."] + BLOCCHI[3:]
      and g.get("esito") == {"applicate": ["U"], "non_applicate": []}, det)


def r(i, prima, dopo, pagina):
    return {"id": i, "pagina": pagina, "prima": prima, "dopo": dopo, "chi": "Ada", "quando": "2026-01-01"}


# cio' che la persona ha approvato non le si chiede di nuovo perche' una regola ha scritto il suo prima in un altro modo: lo stesso testo, con gli apici, le formule e i trattini scritti
# diversi, e il posto dove il dopo deve arrivare
NELLE_FORMULE = lambda t, fa: "".join(x if n % 2 else fa(x) for n, x in enumerate(re.split(r"(\$[^$]*\$|\]\([^)]*\))", t)))  # noqa: E731
IN_APICE = str.maketrans("0123456789−–-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁻")
RISCRITTURE = {
    "gli esponenti alzati": lambda t: NELLE_FORMULE(t, lambda x: re.sub(r"(?<=[A-Za-z)\]])\s?[–−-]\s?\d{1,2}(?![\d.,])", lambda m: m[0].replace(" ", "").translate(IN_APICE), x)),
    "le cifre alzate": lambda t: NELLE_FORMULE(t, lambda x: re.sub(r"(?<=[A-Za-z)])\d{1,2}(?![\d.,A-Za-z])", lambda m: m[0].translate(IN_APICE), x)),
    "le formule in Unicode": lambda t: re.sub(r"\$\^\{?([–−-]?\d+)\}?\$", lambda m: m[1].translate(IN_APICE), t),
    "gli apici in formula": lambda t: NELLE_FORMULE(t, lambda x: re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda m: "$^{" + unicodedata.normalize("NFKC", m[0]) + "}$", x)),
    "le citazioni alzate": lambda t: NELLE_FORMULE(t, lambda x: re.sub(r"\s?(?<![!\]\[])\[(\d+(?:[,–-]\d+)*)\]", r"$^{[\1]}$", x)),
    "il trattino corto": lambda t: NELLE_FORMULE(t, lambda x: re.sub("[–−]", "-", x)), "la lineetta": lambda t: NELLE_FORMULE(t, lambda x: x.replace("-", "–"))}


def scritte_nelle_prove() -> list[tuple[str, str]]:
    """Ogni correzione, il prima e il dopo, che le prove dei programmi scrivono nei loro registri, anche dentro uno script dato come testo."""
    out, da_leggere = {}, [f.read_text(encoding="utf-8") for f in sorted(QUI.glob("prova_*.py"))]
    for testo in da_leggere:
        try:
            albero = ast.parse(testo)
        except SyntaxError:
            continue
        for x in ast.walk(albero):
            if isinstance(x, ast.Constant) and isinstance(x.value, str) and '"prima"' in x.value:
                da_leggere.append(x.value)
            elif isinstance(x, ast.Dict):
                d = {k.value: v.value for k, v in zip(x.keys, x.values) if isinstance(k, ast.Constant) and isinstance(v, ast.Constant)}
                out[d.get("prima"), d.get("dopo")] = 1
            elif isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id in ("c", "r") and len(x.args) == 4 and all(isinstance(y, ast.Constant) for y in x.args[:3]):
                out[x.args[1].value, x.args[2].value] = 1
    return [(p, d) for p, d in out if isinstance(p, str) and isinstance(d, str)]


intera = lambda t: "\n\n" not in t and len(re.findall(r"(?<!\\)\$", t)) % 2 == 0 and t.count("{") == t.count("}")  # noqa: E731
APPROVATE = [("10-1$^{0}$-10$^{-2}$", "$10^{-10}$–$10^{-2}$"), ("5 kg m− 1 s [4]", "5 kg m$^{-1}$ s$^{[4]}$ and"), ("a gel²³ of m2", "a gel$^{23}$ of mm$^{2}$")] + scritte_nelle_prove()
# il testo di adesso legge il prima, o gia' il dopo, scritto in un altro modo; ogni modo ha il suo giro, perche' una correzione libera cerca in tutto il documento, e il prima
# di una non e' il dopo di un'altra
RISCRITTE = [(p, d, x, k) for p, d in APPROVATE if re.search(r"\w", p) and intera(p) and intera(d) and p not in {d_ for _, d_ in APPROVATE} for t in (p, d) for k, fa in RISCRITTURE.items() if (x := fa(t)) != t]
storti, quante = [], 0
for k in RISCRITTURE:
    sue = list({x: (p, d, x) for p, d, x, altra in RISCRITTE if altra == k}.values())
    for libera in (False, True):
        g, det = applica([f"Qui {x} e poi." for *_, x in sue], list(range(len(sue))), [c(f"L{n}", p, d, [n + 1]) for n, (p, d, _) in enumerate(sue)] if libera else [],
                         [] if libera else [r(f"R{n}", p, d, n + 1) for n, (p, d, _) in enumerate(sue)])
        applicate = (g.get("esito" if libera else "registro") or {}).get("applicate", [])
        storti += [(k, libera, p, d, b) for n, ((p, d, _), b) in enumerate(zip(sue, g.get("blocchi") or [""] * len(sue))) if b.split() != f"Qui {d} e poi.".split() or f"{'RL'[libera]}{n}" not in applicate]
        quante += len(sue)
esito("ogni correzione approvata, del registro e libera, si applica com'e' stata approvata anche se una regola ha scritto il suo prima, o gia' il suo dopo, in un altro modo: " + ", ".join(RISCRITTURE),
      not storti and quante >= 50, (quante, storti[:6], det[-300:]))
POSTI = {   # il testo di adesso, la correzione, e cio' che ne viene; None dove la persona deve rispondere, perche' il posto non si sa
    "il testo legge gia' il dopo, scritto in un altro modo": ("on the solids.¹⁹ The model", "solids. The", "solids.$^{19}$ The", "on the solids.$^{19}$ The model"),
    "il dopo, e un apice che la regola ha rimesso": ("on the solds.¹⁹ The model", "solds. The", "solids.¹⁹ The", "on the solids.¹⁹ The model"),
    "il dopo si legge gia', ma in un altro posto": ("of 5 m² here, and 5 rn² there", "5 rn2", "5 m²", "of 5 m² here, and 5 m² there"),
    "la regola ha gia' aggiunto cio' che il dopo aggiunge": ("on the solids.¹⁹ The model", "solids.", "solids.$^{19}$", "on the solids.$^{19}$ The model"),
    "uno spazio che la regola ha aggiunto": ("with $x$ $^{[5]}$ $y$ too", "with $x$[5]$y$ too", "with $x$ [5] $z$ too", "with $x$ [5] $z$ too"),
    "un richiamo che la regola scrive con il suo comando": (r"Ada Neri$^{\dagger}$ and Bea", "Neri† and Bea", "Neri† and Eva", "Ada Neri† and Eva"),
    "un segno di troppo che la regola ha tolto, e un'altra lettera": ("of 0.2 W m⁻¹ iv", "W m- ⁻¹ iv", "W m$^{-1}$ in", "of 0.2 W m$^{-1}$ in"),
    "un segno di troppo che la regola ha tolto": ("of 0.2 W m⁻¹ in", "W m- ⁻¹ in", "W m$^{-1}$ in", "of 0.2 W m$^{-1}$ in"),
    "un apice rimesso, che il dopo non ha": ("on the solds.¹⁹ The model", "solds. The", "solids. The", None),
    "due posti": ("of 5 m² and 5 m² of", "5 m2", "5 m$^{2}$", None),
    "un pezzo di un numero": ("of 15 m²⁵ and", "5 m2", "5 mm$^{2}$", None),
    "un pezzo di una formula": ("with $x^{2} + 5$ in", "x2", "$x^2$", None),
    "un prima a meta' di una formula": ("the water², as", "$ , as", "$, as", None),
    "uno spazio che la regola non toglie": ("the heat flux, then", "flux , then", "flow , then", None)}
g, det = applica([x[0] for x in POSTI.values()], list(range(len(POSTI))), [], [r(k, x[1], x[2], n + 1) for n, (k, x) in enumerate(POSTI.items())])
storti = {k: b for (k, x), b in zip(POSTI.items(), g.get("blocchi") or [""] * len(POSTI)) if b != (x[3] or x[0]) or (k in g["registro"]["applicate"]) != bool(x[3])}
esito("e solo se il posto e' uno: " + ", ".join(POSTI), not storti, (storti, det[-300:]))
g, det = applica(["A clean gel$^{\\circledR}$, then"], [0], [], [dict(r("V", "gel® , then", "gel®, then", 1), chi="regola fissa: spazio prima di una virgola o di un punto")])
esito("la correzione di una regola, che un'altra ha superato, non si rimette al posto di cio' che la pagina ha adesso", g.get("blocchi") == ["A clean gel$^{\\circledR}$, then"]
      and g["registro"]["applicate"] == [], det)
g, det = applica(["Of 5 m² here, and 5 m² there."], [0], [], [dict(r("T", "5 m2", "5 mm$^{2}$", 1), intorno="5 m2 there")])
esito("di due posti uguali vale quello che il tratto intorno dice, anche lui scritto in un altro modo", g.get("blocchi") == ["Of 5 m² here, and 5 mm$^{2}$ there."], det)

TEH = ["Teh value is 5 here.", "Another block."]
g, det = applica(TEH, [0, 0], [c("L1", "Teh value", "The value", [1])], [r("R1", "The value is 5", "The value is 6", 1)])
esito("una correzione del registro confermata dopo una libera, con il prima copiato dal .md che porta gia' la "
      "libera, entra insieme alla libera",
      g.get("blocchi") == ["The value is 6 here.", "Another block."]
      and g.get("esito") == {"applicate": ["L1"], "non_applicate": []}
      and (g.get("registro") or {}).get("applicate") == ["R1"]
      and (g.get("registro") or {}).get("non_applicate") == [], det)

g, det = applica(TEH, [0, 0], [c("L1", "The value is 5", "The value is 6", [1])], [r("R1", "Teh value", "The value", 1)])
esito("una correzione libera confermata dopo una del registro, con il prima copiato dal .md che porta gia' quella, "
      "entra insieme a quella",
      g.get("blocchi") == ["The value is 6 here.", "Another block."]
      and g.get("esito") == {"applicate": ["L1"], "non_applicate": []}
      and (g.get("registro") or {}).get("applicate") == ["R1"], det)


# ---- due correzioni che chiedono la stessa aggiunta nello stesso posto la scrivono una volta sola
PR = ["we obtain after some manipulation and assuming $Pr\\gtrsim 1$ the following result."]
PR_GIUSTO = ["we obtain after some manipulation and assuming $Pr\\gtrsim 1$, the following result."]
L_PR = c("L1", "some manipulation and assuming $Pr\\gtrsim 1$", "some manipulation and assuming $Pr\\gtrsim 1$,", [1])
g, det = applica(PR, [0], [L_PR], [r("R1", "manipulation and assuming $Pr\\gtrsim 1$",
                                     "manipulation and assuming $Pr\\gtrsim 1$,", 1)])
esito("una correzione libera e una del registro che aggiungono la stessa virgola in coda la scrivono una volta sola, "
      "e tutte e due risultano fatte",
      g.get("blocchi") == PR_GIUSTO and g.get("esito") == {"applicate": ["L1"], "non_applicate": []}
      and (g.get("registro") or {}).get("applicate") == ["R1"], det)
g, det = applica(PR, [0], [c("L0", "assuming $Pr\\gtrsim 1$", "assuming $Pr\\gtrsim 1$,", [1]), L_PR])
esito("due correzioni libere che aggiungono la stessa virgola, con due prima diversi, la scrivono una volta sola",
      g.get("blocchi") == PR_GIUSTO and g.get("esito") == {"applicate": ["L0", "L1"], "non_applicate": []}, det)
g, det = applica(PR, [0], [], [r("R1", "assuming $Pr\\gtrsim 1$", "assuming $Pr\\gtrsim 1$,", 1),
                               r("R2", "manipulation and assuming $Pr\\gtrsim 1$",
                                 "manipulation and assuming $Pr\\gtrsim 1$,", 1)])
esito("due correzioni del registro senza il tratto intorno che aggiungono la stessa virgola la scrivono una volta sola",
      g.get("blocchi") == PR_GIUSTO and (g.get("registro") or {}).get("applicate") == ["R1", "R2"], det)
g, det = applica(["value of 12 km in the end."], [0], [c("L1", "12 km in", "−12 km in", [1])],
                 [r("R1", "of 12 km", "of −12 km", 1)])
esito("un'aggiunta in testa chiesta due volte, dal registro e da una libera, entra una volta sola",
      g.get("blocchi") == ["value of −12 km in the end."] and g.get("esito") == {"applicate": ["L1"], "non_applicate": []}
      and (g.get("registro") or {}).get("applicate") == ["R1"], det)
g, det = applica(["the value is 5 and the value is 5, here."], [0], [c("L1", "the value is 5", "the value is 5,", [1])])
esito("una correzione che aggiunge un segno dove un posto lo porta gia' e un altro no resta fra le ambigue: il "
      "prima sta due volte",
      g.get("blocchi") == ["the value is 5 and the value is 5, here."]
      and [x["motivo"] for x in g.get("esito", {}).get("non_applicate", [])] == ["testo trovato piu' volte"], det)
g, det = applica(["A wall, hot."], [0], [c("L1", "wall", "wall,", [1]), c("L2", "hot", "hot!", [1])])
esito("accanto a una correzione gia' nel suo posto, un'altra dello stesso giro entra come sempre",
      g.get("blocchi") == ["A wall, hot!."] and g.get("esito") == {"applicate": ["L1", "L2"], "non_applicate": []}, det)

g, det = applica(["Twice here. Twice here."], [0], [c("L1", "Twice here", "Once here", [1]),
                                                   c("L2", "Twice here. Twice", "Once here. Twice", [1])])
non = {x["id"]: x["motivo"] for x in g.get("esito", {}).get("non_applicate", [])}
esito("una correzione libera il cui prima sta due volte non entra dopo che un'altra libera ha tolto l'ambiguita': "
      "l'occorrenza che resta non e' quella che la persona ha approvato",
      g.get("blocchi") == ["Once here. Twice here."] and g.get("esito", {}).get("applicate") == ["L2"]
      and non == {"L1": "testo trovato piu' volte"}, det)

g, det = applica(["Twice here. Twice here."], [0], [c("L1", "Twice here. Twice", "Once here. Twice", [1]),
                                                   c("L2", "Twice here", "Again here", [1])])
esito("una correzione libera confermata dopo un'altra, con il prima che sta una volta sola nel .md che porta gia' "
      "quella, entra",
      g.get("blocchi") == ["Once here. Again here."]
      and g.get("esito") == {"applicate": ["L1", "L2"], "non_applicate": []}, det)

g, det = applica(["Twice here. Twice here."], [0], [c("L1", "Twice here. Twice", "Once here. Twice", [1]),
                                                   c("L2", "Once here", "Once there", [1])],
                 ritirate=["L1"])
non = {x["id"]: x["motivo"] for x in g.get("esito", {}).get("non_applicate", [])}
esito("una correzione libera ritirata non entra e non conta fra le non applicate",
      g.get("blocchi") == ["Twice here. Twice here."] and g.get("esito", {}).get("applicate") == []
      and non == {"L2": "testo non trovato"}, det)

# La regola fissa dello spazio prima di una virgola o di un punto: i posti che riconosce, e quelli che lascia. Ogni caso
# e' un testo del .md e il testo come la regola lo lascia, con senza_spazi_prima_del_segno
GUIDA_SPAZI = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
casi = json.loads(sys.argv[2])
print(json.dumps({k: [pdf2md.senza_spazi_prima_del_segno(v), pdf2md.spazi_prima_del_segno(v)] for k, v in casi.items()}))
"""


def spazi(casi):
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SPAZI, str(QUI), json.dumps(casi)], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
    out = r.stdout.decode("utf-8", "replace")
    try:
        return json.loads(out.strip().splitlines()[-1]), out + r.stderr.decode("utf-8", "replace")
    except (ValueError, IndexError):
        return {}, out + r.stderr.decode("utf-8", "replace")


def regola(nome, attesi):
    """attesi: per ogni caso il testo del .md e il testo che la regola deve lasciare."""
    visto, det = spazi({k: v[0] for k, v in attesi.items()})
    sbagliati = {k: [v[1], (visto.get(k) or [None])[0]] for k, v in attesi.items() if (visto.get(k) or [None])[0] != v[1]}
    esito(nome, bool(visto) and not sbagliati, str(sbagliati) + " " + det)
    return visto


visto = regola("la regola fissa attacca la virgola e il punto al carattere che li precede: uno spazio, piu' spazi, quelli "
               "che non si separano, in mezzo e in fondo al blocco, due posti di seguito", {
                   "virgola": ["the flux is high , then we go", "the flux is high, then we go"],
                   "punto in fondo": ["so it ends here .", "so it ends here."],
                   "piu' spazi": ["high   , then", "high, then"],
                   "non separabili": ["high\u00a0\u202f\u2009, then", "high, then"],
                   "di seguito": ["a , b , c .", "a, b, c."],
                   "in una citazione": ["> the note , as said", "> the note, as said"],
                   "in un titolo": ["## The flux , and more", "## The flux, and more"],
                   "nel testo di un collegamento": ["see [the page , here](http://x.y/a) , then",
                                                     "see [the page, here](http://x.y/a), then"],
                   "dopo un corsivo": ["it is *high* , then", "it is *high*, then"],
                   "dopo un dollaro protetto": ["it costs \\$5 , then", "it costs \\$5, then"],
               })
esito("il posto dice dove comincia il tratto che precede gli spazi - la parola, o la formula che vi finisce - dove "
      "cominciano gli spazi e dove sta il segno",
      (visto.get("virgola") or [None, None])[1] == [[12, 16, 17]] and (visto.get("di seguito") or [None, None])[1]
      == [[0, 1, 2], [4, 5, 6], [8, 9, 10]], str(visto))
visto = regola("nelle formule non si tocca niente, e dopo la formula chiusa lo spazio si toglie", {
    "dopo la formula": ["where $x$ , dove si vede", "where $x$, dove si vede"],
    "dopo la formula, punto": ["it is $T_{s}$ .", "it is $T_{s}$."],
    "dentro la formula": ["the list $a , b$ holds", "the list $a , b$ holds"],
    "al bordo della formula": ["the value $x ,$ then", "the value $x ,$ then"],
    "formula a parte": ["$$\nx , y . z\n$$", "$$\nx , y . z\n$$"],
    "formula a parte nella riga": ["so $$a , b$$ , then", "so $$a , b$$, then"],
    "una formula dopo": ["the values $a$ , $b$ and more", "the values $a$, $b$ and more"],
})
esito("dopo una formula il tratto che precede e' la formula intera",
      (visto.get("dopo la formula") or [None, None])[1] == [[6, 9, 10]], str(visto.get("dopo la formula")))
regola("nel codice non si tocca niente, e dopo il codice in linea lo spazio si toglie", {
    "codice in linea": ["run `a , b` now", "run `a , b` now"],
    "dopo il codice": ["run `c` , done", "run `c`, done"],
    "doppio apice inverso": ["run ``a ` , b`` , done", "run ``a ` , b``, done"],
    "dollaro nel codice": ["costs `$x` , and $y$ , done", "costs `$x`, and $y$, done"],
    "recinto": ["```\nx = a , b .\n```", "```\nx = a , b .\n```"],
    "recinto con il testo dopo": ["~~~\nx , y\n~~~\nthe end , then", "~~~\nx , y\n~~~\nthe end, then"],
})
regola("negli indirizzi non si tocca niente, e il segno dopo un indirizzo scritto nel testo resta staccato; dopo un "
       "collegamento, che si legge con il suo testo, si attacca", {
           "indirizzo": ["see https://x.org/a,b , and more", "see https://x.org/a,b , and more"],
           "www": ["see www.x.org . Then", "see www.x.org . Then"],
           "doi": ["doi:10.1000/xyz.12 , and", "doi:10.1000/xyz.12 , and"],
           "doi senza prefisso": ["see 10.1016/j.ijheat.2020.01.002 . Then", "see 10.1016/j.ijheat.2020.01.002 . Then"],
           "posta": ["write to a.b@c.org , please", "write to a.b@c.org , please"],
           "collegamento automatico": ["see <http://x.org/a> , then", "see <http://x.org/a> , then"],
           "dentro l'indirizzo del collegamento": ["see [t](http://x.y/a,b.c) now", "see [t](http://x.y/a,b.c) now"],
           "dopo un collegamento": ["see [the page](http://x.y/a) , then", "see [the page](http://x.y/a), then"],
       })
regola("un punto che apre un numero, un nome, un'estensione o un percorso non e' punteggiatura, e nemmeno una virgola "
       "attaccata a cio' che segue; i puntini di sospensione restano come sono", {
           "decimale": ["it is .5 here", "it is .5 here"],
           "virgola decimale": ["value 3 ,5 here", "value 3 ,5 here"],
           "nome": ["the .NET library", "the .NET library"],
           "estensione": ["the file .md here", "the file .md here"],
           "percorso": ["run ./configure now", "run ./configure now"],
           "virgola attaccata dopo": ["word ,word here", "word ,word here"],
           "prima di una formula": ["the value .$5$ here", "the value .$5$ here"],
           "puntini": ["and so on ... then", "and so on ... then"],
           "puntini spaziati": ["and so on . . . then", "and so on . . . then"],
           "puntini in un carattere": ["and so on \u2026 then", "and so on \u2026 then"],
       })
regola("un segno in testa a una riga, a una cella di tabella o dopo i segni del Markdown in testa alla riga non si "
       "attacca alla riga prima, alla barra o al segno; nella cella il segno dopo una parola si attacca; dopo un commento "
       "resta staccato", {
           "in testa alla riga": ["first line\n, second line", "first line\n, second line"],
           "in testa con spazi": ["first line\n  , second line", "first line\n  , second line"],
           "in testa al blocco": [" , and", " , and"],
           "dopo la citazione": ["> , quote", "> , quote"],
           "dopo il punto d'elenco": ["- , item", "- , item"],
           "dopo il titolo": ["# , title", "# , title"],
           "tabella": ["| a | b |\n|---|---|\n| , | x , y |\n| 3 ,5 | z . |", "| a | b |\n|---|---|\n| , | x, y |\n| 3 ,5 | z. |"],
           "dopo un commento": ["<!-- p. 3 --> , and", "<!-- p. 3 --> , and"],
           "segno di pagina": ["<!-- p. 3 -->", "<!-- p. 3 -->"],
           "due righe": ["the flux ,\nthen it goes .", "the flux,\nthen it goes."],
       })

regola("il punto dopo un numero in testa a una riga resta staccato, anche dopo i segni della citazione o di un elenco: "
       "attaccato farebbe del testo una voce di un elenco numerato; dopo un numero in mezzo alla riga, in un titolo, o "
       "con la virgola, si attacca", {
           "anno in testa": ["2016 . The year was hot", "2016 . The year was hot"],
           "numero di sezione": ["1 . Introduction", "1 . Introduction"],
           "in fondo al blocco": ["3 .", "3 ."],
           "in una citazione": ["> 3 . Results", "> 3 . Results"],
           "in una voce di un elenco": ["- 2 . item", "- 2 . item"],
           "in una voce numerata": ["1. 2 . item", "1. 2 . item"],
           "in testa alla seconda riga": ["first line\n4 . next line", "first line\n4 . next line"],
           "rientrato": ["  12 . Then", "  12 . Then"],
           "in mezzo alla riga": ["In 2016 . The year was hot", "In 2016. The year was hot"],
           "in un titolo": ["## 1 . Introduction", "## 1. Introduction"],
           "con la virgola": ["2016 , the year was hot", "2016, the year was hot"],
           "dopo una parola e un numero": ["Table 1 . Values", "Table 1. Values"],
       })


# Una correzione il cui prima porta lo spazio prima di una virgola o di un punto entra solo dove quel prima sta, spazio
# compreso: il prima senza lo spazio non si cerca, perche' puo' stare in un posto che la persona non ha approvato - un
# altro tratto della pagina, un altro blocco -. Dove la correzione della regola fissa ha gia' tolto lo spazio, la
# correzione torna alla persona, «testo non trovato», come ogni correzione il cui prima non c'e' piu'
REGOLA = "regola fissa: spazio prima di una virgola o di un punto"


def non_applicate(g, chiave):
    return {x["id"]: x["motivo"] for x in ((g.get(chiave) or {}).get("non_applicate") or [])}


HEAT = ["the heat ; then we go.", "the heat, then it stops."]
g, det = applica(HEAT, [0, 0], [], [dict(r("P1", "the heat , then", "the heat flux , then", 1),
                                         intorno="so the heat , then we")])
esito("una correzione del registro il cui prima, senza lo spazio prima della virgola, sta in un altro posto della pagina "
      "non entra li': torna alla persona, testo non trovato",
      g.get("blocchi") == HEAT and non_applicate(g, "registro") == {"P1": "testo non trovato"}
      and (g.get("registro") or {}).get("applicate") == [], det)
g, det = applica(HEAT, [0, 0], [c("L1", "the heat , then", "the heat flux , then", [1])], [])
esito("una correzione libera il cui prima, senza lo spazio prima della virgola, sta in un altro posto della pagina non "
      "entra li': torna alla persona, testo non trovato",
      g.get("blocchi") == HEAT and non_applicate(g, "esito") == {"L1": "testo non trovato"}, det)
g, det = applica(["the flux , then we go.", "the flux, then it stops."], [0, 1],
                 [c("L1", "the flux , then", "the fluxes , then", [1])],
                 [dict(r("R1", "flux , then", "flux, then", 1), chi=REGOLA)])
esito("dopo la correzione della regola fissa, una correzione libera con lo spazio nel prima non si cerca senza lo "
      "spazio in un altro blocco, che quello spazio non l'ha mai avuto: torna alla persona, testo non trovato",
      g.get("blocchi") == ["the flux, then we go.", "the flux, then it stops."]
      and non_applicate(g, "esito") == {"L1": "testo non trovato"}
      and (g.get("registro") or {}).get("applicate") == ["R1"], det)
g, det = applica(["the flux is high , then we go on here.", "Another block."], [0, 0], [],
                 [dict(r("R1", "high , then", "high, then", 1), chi=REGOLA),
                  r("R2", "is high , then we", "is high; then we", 1)])
esito("una correzione del registro con lo spazio nel prima, che arriva dopo quella della regola fissa sullo stesso "
      "posto, torna alla persona, testo non trovato, e il .md porta la sola correzione della regola",
      g.get("blocchi") == ["the flux is high, then we go on here.", "Another block."]
      and (g.get("registro") or {}).get("applicate") == ["R1"]
      and non_applicate(g, "registro") == {"R2": "testo non trovato"}, det)

# La regola fissa della f con l'uncino: i posti dove la «ƒ» diventa «f», e quelli che lascia. Il tratto va dalla parola
# prima alla parola dopo, sulla stessa riga, e due tratti che si toccano sono uno; nel codice, in un commento e in un
# indirizzo la «ƒ» resta
GUIDA_F = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
casi = json.loads(sys.argv[2])
print(json.dumps({k: [pdf2md.con_la_f_diritta(v), pdf2md.posti_della_f_con_uncino(v)] for k, v in casi.items()}))
"""
CASI_F = {
    "nel testo": "the friction factor \u0192 for the pipe",
    "in una formula": "the loss $\\Delta p = \u0192 \\frac{L}{D}$ holds",
    "a pedice": "$u_{\u0192}$ and $\u0192_{D}$",
    "due vicine": "\u0192 and \u0192 here, then far away the \u0192 again",
    "in testa e in fondo": "\u0192\nthe \u0192",
    "nel codice": "use `\u0192(x)` and\n```\ny = \u0192(x)\n```\nthen \u0192",
    "in un commento e in un indirizzo": "<!-- \u0192 --> see http://x.y/\u0192 and \u0192",
    "senza": "the friction factor f",
}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_F, str(QUI), json.dumps(CASI_F)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
det = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = {}
esito("la regola fissa scrive «f» al posto di «ƒ» nel testo e nelle formule, anche a pedice, e la lascia nel codice, "
      "in un commento e in un indirizzo", {k: (visto.get(k) or [None])[0] for k in CASI_F} == {
          "nel testo": "the friction factor f for the pipe",
          "in una formula": "the loss $\\Delta p = f \\frac{L}{D}$ holds",
          "a pedice": "$u_{f}$ and $f_{D}$",
          "due vicine": "f and f here, then far away the f again",
          "in testa e in fondo": "f\nthe f",
          "nel codice": "use `\u0192(x)` and\n```\ny = \u0192(x)\n```\nthen f",
          "in un commento e in un indirizzo": "<!-- \u0192 --> see http://x.y/\u0192 and f",
          "senza": "the friction factor f"}, det)
esito("il posto della «ƒ» va dalla parola prima alla parola dopo, sulla stessa riga; due tratti che si toccano sono un "
      "posto solo, e ognuno dice quali «ƒ» cambiano", {k: (visto.get(k) or [None, None])[1] for k in CASI_F} == {
          "nel testo": [[13, 25, [20]]],
          "in una formula": [[19, 35, [21]]],
          "a pedice": [[0, 19, [4, 13]]],
          "due vicine": [[0, 13, [0, 6]], [28, 39, [32]]],
          "in testa e in fondo": [[0, 1, [0]], [2, 7, [6]]],
          "nel codice": [[32, 38, [37]]],
          "in un commento e in un indirizzo": [[28, 33, [32]]],
          "senza": []}, det)

# la riga dello stato della verifica nella testata di index.md: la parte che il programma scrive e' la coda che
# riconosce come sua, e cio' che una persona scrive dopo di lei non si perde alla conversione successiva
GUIDA_TESTATA = r"""
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
dati = json.loads(sys.argv[3])
cartella = Path(sys.argv[2])
(cartella / "_raw").mkdir(parents=True)
(cartella / "_raw" / "stato-verifica.json").write_text(json.dumps(dati["stato"]), encoding="utf-8")
pdf2md.scrivi_indice(cartella, dati["prima"])
(cartella / "index.md").write_text(dati["persona"], encoding="utf-8")
pdf2md.avvisi.clear()
pdf2md.scrivi_indice(cartella, dati["ora"])
giri = [(cartella / "index.md").read_text(encoding="utf-8")]
avvisi = list(pdf2md.avvisi)
pdf2md.scrivi_indice(cartella, dati["ora"])
giri.append((cartella / "index.md").read_text(encoding="utf-8"))
tolte = cartella / pdf2md.RIGHE_TOLTE
print(json.dumps({"giri": giri, "avvisi": avvisi, "secondo": list(pdf2md.avvisi)[len(avvisi):],
                  "tolte": tolte.read_text(encoding="utf-8") if tolte.exists() else None}))
"""


def testata(stato, prima, persona, ora):
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TESTATA, str(QUI), str(Path(t) / "doc"),
                            json.dumps({"stato": stato, "prima": prima, "persona": persona, "ora": ora})],
                           capture_output=True, env={k: v for k, v in os.environ.items()
                                                     if not k.upper().startswith("VERBATIMD_")})
    out = r.stdout.decode("utf-8", "replace")
    try:
        return json.loads(out[out.index("{"):]), out + r.stderr.decode("utf-8", "replace")
    except ValueError:
        return {}, out + r.stderr.decode("utf-8", "replace")


def indice(riga_stato):
    return "\n".join(["# Doc", "", "- Original PDF: [a.pdf](a.pdf)", "- Converted: oggi"]
                     + ([f"- Verification: {riga_stato}"] if riga_stato else []) + ["", "## Contents", "", "- uno", ""])


STATO = {"riga": "verificato il 2026-01-01 da Ada", "data": "2026-01-01"}
NOTA = " — NOTA di Bea: rileggere p. 3"
CAMBIATO = "da rifare: dopo l'ultima verifica (2026-01-01) il .md risulta cambiato"
g, det = testata(STATO, indice(STATO["riga"]), indice(STATO["riga"] + NOTA), indice(STATO["riga"]))
esito("una nota scritta in coda alla riga dello stato di index.md resta dietro la riga nuova, e un altro giro la tiene",
      g.get("giri") == [indice(STATO["riga"] + NOTA)] * 2 and g.get("tolte") is None
      and g.get("avvisi") == [] and g.get("secondo") == [], det)

g, det = testata(STATO, indice(STATO["riga"]), indice(STATO["riga"] + NOTA).replace("- uno", "- uno\n- due"),
                 indice(CAMBIATO))
esito("quando lo stato cambia, la nota in coda alla riga dello stato passa dietro lo stato nuovo",
      g.get("giri") == [indice(CAMBIATO + NOTA)] * 2 and g.get("tolte") == "- due\n"
      and len(g.get("avvisi", [])) == 1 and "sommario" in g["avvisi"][0], det)

g, det = testata(STATO, indice(STATO["riga"]), indice("scritta a mano da Bea, senza lo stato"), indice(STATO["riga"]))
esito("una riga dello stato che non porta una coda del programma si salva in index-righe-tolte.txt, e un avviso lo "
      "dice",
      g.get("giri") == [indice(STATO["riga"])] * 2
      and g.get("tolte") == "- Verification: scritta a mano da Bea, senza lo stato\n"
      and len(g.get("avvisi", [])) == 1 and "index-righe-tolte.txt" in g["avvisi"][0]
      and "testata" in g["avvisi"][0] and "scritta a mano da Bea" in g["avvisi"][0] and g.get("secondo") == [], det)

SOTTO = indice(STATO["riga"]).replace(STATO["riga"], STATO["riga"] + "\nNota di Bea su una riga sua")
g, det = testata(STATO, indice(STATO["riga"]), SOTTO, indice(STATO["riga"]))
esito("una nota su una riga sua, sotto la riga dello stato, resta sotto di lei",
      g.get("giri") == [SOTTO] * 2 and g.get("tolte") is None and g.get("avvisi") == [], det)

DUE = indice(STATO["riga"] + NOTA).replace("- Converted: oggi", "- Converted: oggi\n- Verification: " + CAMBIATO
                                            + " — seconda nota")
g, det = testata(STATO, indice(STATO["riga"]), DUE, indice(STATO["riga"]))
esito("una seconda riga dello stato con una nota si salva in index-righe-tolte.txt: la riga nuova e' una sola, e "
      "tiene la nota della prima",
      g.get("giri") == [indice(STATO["riga"] + " — seconda nota")] * 2
      and g.get("tolte") == "- Verification: " + STATO["riga"] + NOTA + "\n"
      and len(g.get("avvisi", [])) == 1 and "index-righe-tolte.txt" in g["avvisi"][0], det)

# ---- due letture dello stesso posto: resta quella che dice cio' che il testo del PDF porta li', e senza una prova restano tutte
GUIDA_DOPPIONI = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md, verifica
out = []
for nel_pdf, blocchi in json.loads(sys.argv[2]):
    # il testo del PDF sta tutto al centro della pagina
    verifica.Pagina = lambda doc, p, t=nel_pdf: types.SimpleNamespace(ch=list(t), cx=[0.5] * len(t), cy=[0.5] * len(t))
    pdf2md.avvisi.clear()
    pagina = {"page_idx": 0, "blocks": [{"type": tipo, "bbox": dove, "content": [{"type": "text", "content": t}], "continues_prev": segue}
                                        for t, dove, tipo, segue in blocchi]}
    via = sorted(pdf2md.doppioni(pagina, None))
    out.append([via, [b["continues_prev"] for b in pagina["blocks"]], len(pdf2md.avvisi)])
print(json.dumps(out))
"""
QUI_, VUOTO = [0.4, 0.4, 0.6, 0.6], [0.1, 0.1, 0.3, 0.2]   # un riquadro con il testo del PDF, e uno dove il PDF non ne ha


def letto(testo, dove=QUI_, tipo="text", segue=False):
    return [testo, dove, tipo, segue]


INTERA = "The gel is soft and white. The salt was gone after two days."
# il testo del PDF, i blocchi, e che cosa ne esce: i blocchi tolti, chi continua il paragrafo di prima, quanti avvisi
CASI_DOPPIONI = {
    "il testo due volte nel primo": ("(8)", [letto("(8) (8)"), letto("(8)")], [[0], [False, False], 0]),
    "il testo due volte nel secondo": ("(8)", [letto("(8)"), letto("(8) (8)")], [[1], [False, False], 0]),
    "un riquadro quasi uguale": ("(8)", [letto("(8) (8)"), letto("(8)", [0.401, 0.4, 0.6, 0.599])], [[0], [False, False], 0]),
    "un riquadro dentro l'altro": ("(8)", [letto("(8) (8)"), letto("(8)", [0.4, 0.4, 0.6, 0.55])], [[], [False, False], 0]),
    "una lettera sbagliata in uno": (INTERA, [letto(INTERA.replace("gel", "ge1")), letto(INTERA)], [[0], [False, False], 0]),
    "un errore per uno": (INTERA, [letto(INTERA.replace("gel", "ge1")), letto(INTERA.replace("two", "tw0"))], [[1], [False, False], 0]),
    "una parte ciascuno": (INTERA, [letto(INTERA[:26]), letto(INTERA[27:])], [[], [False, False], 1]),
    "un titolo e un paragrafo con il riquadro di tutta la pagina": ("Results " + INTERA * 3, [letto("Results"), letto(INTERA * 3)], [[], [False, False], 1]),
    "uguali, dove il PDF non ha testo": (INTERA, [letto("(8)", VUOTO), letto("(8)", VUOTO)], [[1], [False, False], 0]),
    "diversi, dove il PDF non ha testo": (INTERA, [letto("(8)", VUOTO), letto("(3)", VUOTO)], [[], [False, False], 1]),
    "resta il secondo, che continuava il doppione": ("(8)", [letto("(8) (8)"), letto("(8)", segue=True)], [[0], [False, False], 0]),
    "resta il secondo, e il primo continuava la pagina prima": ("(8)", [letto("(8) (8)", segue=True), letto("(8)")], [[0], [True, True], 0]),
    "una testata e un testo": ("(8)", [letto("(8)", tipo="header"), letto("(8)")], [[], [False, False], 0]),
    "tre letture, due uguali": ("(8)", [letto("(8) (8)"), letto("(8)"), letto("(8)")], [[0, 2], [False, False, False], 0])}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPPIONI, str(QUI), json.dumps([c[:2] for c in CASI_DOPPIONI.values()])], capture_output=True)
try:
    avuti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    avuti = [None] * len(CASI_DOPPIONI)
storti = {k: (a, c[2]) for (k, c), a in zip(CASI_DOPPIONI.items(), avuti) if a != c[2]}
esito("di due blocchi di testo nello stesso posto resta quello che dice cio' che il PDF porta li'; senza una prova escono i soli uguali, e un avviso "
      "lo dice: " + ", ".join(CASI_DOPPIONI), not storti, str(storti) + r.stderr.decode("utf-8", "replace")[-600:])

# ---- l'intestazione di una tabella: i nomi delle colonne, e niente altro. Un dato fra i nomi non si vede piu', un nome fra i dati si vede male, e una cella che ha lo
# stesso testo di una che le sta sopra non deve sparire. Le prime trenta sono fatte come quelle che le letture danno
GUIDA_TABELLE = r"""
import collections, json, random, re, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md
def html(testo):
    def cella(x):
        t, su, quante = re.fullmatch(r"(.*?)(?:\{(\^?)(\d+)\})?", x).groups()
        return f'<td {"rowspan" if su else "colspan"}="{quante or 1}">{t}</td>'
    return "<table>" + "".join("<tr>" + "".join(map(cella, r.split("|"))) + "</tr>" for r in testo.split("\n")) + "</table>"
out = [([(t := pdf2md.righe_di_testa(pdf2md.griglia_md(h))).start, t.stop], pdf2md.tabella_md(h).split("\n")) for h in map(html, json.load(sys.stdin))]
# tabelle a caso, con celle unite a caso e nell'intestazione le righe che si vuole: nel .md ogni testo c'e' almeno tante volte quante nella lettura
caso, perse = random.Random(4), []
for _ in range(1500):
    nr, nc, righe, prese = caso.randint(2, 7), caso.randint(1, 6), [], set()
    for r in range(nr):
        ln = ""
        for c in range(nc):
            if (r, c) not in prese:
                cs = next(k for k in range(min(caso.choice([1, 1, 1, 2, 3, nc]), nc - c), 0, -1) if not any((r, c + q) in prese for q in range(k)))
                rs = min(caso.choice([1] * 6 + [2, 3]), nr - r)
                prese |= {(r + a, c + b) for a in range(rs) for b in range(cs)}
                ln += f'<td colspan="{cs}" rowspan="{rs}">{caso.choice(["Silica gel", "Silica gel", "(h)", "(h)", "300", "300", "30 C", "", "1.5"])}</td>'
        righe.append(f"<tr>{ln}</tr>")
    h, da = "<table>" + "".join(righe) + "</table>", caso.randrange(nr)
    for testa in (None, range(da, caso.randint(da + 1, nr))):
        prima, _, *corpo = pdf2md.tabella_md(h, testa).split("\n")
        nel_md = collections.Counter(re.split(r" \| | – ", prima.strip("| "))) + collections.Counter(x.strip() for r in corpo for x in r.split("|"))
        perse += [(h, str(testa), t) for t, n in collections.Counter(re.findall(r">([^<>]+)</td>", h)).items() if nel_md[t] < n]
print(json.dumps([out, perse[:2]]))
"""
TESTATE = {   # «Uptake{2}» copre due colonne, «Sample{^2}» due righe; accanto, quali righe sono la testa
    # la prima riga e' il titolo della tabella, i nomi stanno sotto
    "Boards and panels{4}\nMaterial{^2}|Properties at 300 K{3}\nDensity (kg/m3)|Conductivity (W/m K)|Heat (J/kg K)\nHard boards{4}\nResin board|1900|0.6|—\nClay plaster|700|0.2|—": (1, 3),
    "Fillers{4}\nMaterial{^2}|Properties at 300 K{3}\nDensity (kg/m3)|Conductivity (W/m K)|Heat (J/kg K)\nSoft mats|||\nWool, paper faced{^3}|16|0.05|—\n28|0.04|—\n40|0.03|—\nFine powder|160|0.002|—": (1, 3),
    "Felts for machines{8}|\nMaterial{^2}|Limit{^2}|Density{^2}|Conductivity at T (K){5}|\n200|240|300|420|530|750\nFelts{8}|\nMineral felt{^2}|920|96-192||0.04|0.05|0.06|0.08|\n815|48|0.03||||0.07|\nLime|920|190|||0.05|0.06|0.07|0.1": (1, 3),
    "Other solids{5}\nMaterial|Temperature (K)|Density (kg/m3)|Conductivity (W/m K)|Heat (J/kg K)\nPitch|300|2100|0.06|900\nResin|300|1300|1.4|1400\nBrick, burnt||||\nHard glass|300|2200|1.4|800": (1, 2),
    "Other solids (continued){5}\nMaterial|Temperature (K)|Density (kg/m3)|Conductivity (W/m K)|Heat (J/kg K)\nIce{^2}|273|920|1.9|2000\n253|—|2.0|1900\nHide|300|990|0.2|—\nPine|300|400|0.1|2700": (1, 2),
    "Liquids at saturation{5}\nT (K)|ρ (kg/m3)|μ·102 (N s/m2)|Pr|β·103 (1/K)\nOil, unused{5}\n273|890|380|47,000|0.70\n280|880|210|27,000|0.70\n320|1240|21.0|1800|0.50": (1, 2),
    "Liquids at saturation (continued){5}\nT (K)|$\\rho$ (kg/m3)|$\\mu \\cdot 10^2$ (N s/m2)|Pr|$\\beta \\cdot 10^3$ (1/K)\nCoolant (R1){5}\n230|1420|0.049|5.5|2.0\n240|1390|0.042|5.0|2.1\n600|12,800|0.091|0.01|0.2": (1, 2),
    "Nonmetals{4}\nMaterial||Temperature (K)|Emissivity ε\nOxide{^3}|(n){^3}|600|0.7\n1000|0.5\n1500|0.4\nFrost|(h)|273|0.82–0.90": (1, 2),
    "(a) First order{4}\n|$q_e$|$K_1$|$R^2$\ngel A|0.08|1.9|0.78\ngel B|0.56|3.2|0.99\ngel C|0.79|6.0|1.0\n(b) Second order{4}\n|$q_e$|$K_2$|$R^2$\ngel A|0.09|26.0|0.82\ngel C|0.79|571.8|1.0": (1, 2),
    "(a) First order{4}\n|$q_e$|$K_1$|$R^2$\ngel A|0.62|407.4|0.83\ngel B|3.26|2.5|0.99\ngel C|6.37|1.2|0.99\ngel C|6.75|0.3|0.99": (1, 2),
    "Contact resistance (m2 K/W){5}\n(a) In vacuum{3}|(b) With a fluid{2}\nContact pressure|100 kN/m2|10,000 kN/m2|Air|2.7\nSteel|6–25|0.7–4.0|Helium|1.0\nCopper|1–10|0.1–0.5|Hydrogen|0.7\nBrass|1.5–5.0|0.2–0.4|Glycerol|0.3": (1, 2),
    "Table 1. Ions in the rain{11}\nIon (meq/L){^3}|Limit (mg/L){^3}|North site{4}|South site{4}|P-value{^3}\nWet{2}|Dry{2}|Wet{2}|Dry{2}\nDay|Night|Day|Night|Day|Night|Day|Night\nFe|0.3|$0.33^c$ ± 0.13|$0.25^c$ ± 0.13|$0.9^a$ ± 0.6|0.1|0.2|0.3|0.4|0.5|(S), (W-D)\nHg|0.001|N/d|N/d|$0.004^a$ ± 0.001|0.1|N/d|N/d|N/d|N/d|": (1, 4),
    # i nomi stanno su piu' righe
    "||H = p/x (bar)|\nT|||\n(K)|NH3|CO2|O2\n273|21|710|25,500\n280|23|960|30,500\n323|-|2870|58,000": (0, 3),
    "Regeneration temperature|Up|take of the gel|(kg/kg)\n(°C)|Gel A|FAM 1|FAM 5\n50|0.12|0.08|0.19\n60|0.14|0.17|0.19\n70|0.16|0.17|0.19\n80|0.17|0.18|0.19": (0, 2),
    "|Pipe diameter,|Pipe length,|Flow speed,\nPipe|D (mm)|Lp (mm)|um (mm/s)\nLarge pipe|3|200|130\nThin pipe|0.02|2|3\nHair pipe|0.008|1|0.7": (0, 2),
    "||Measured humidity ratio\nNo|Criteria and description|W (U = 0.2 g/kg), mean\n1|Average humidity|8.4\n2|Average humidity, dry side|8.7\n3|Highest or lowest humidity|8.8": (0, 2),
    "Test conditions{^2}|Product: gel, 0.1 m{4}\nUptake phase{2}|Release phase{2}\nValues at the outlet|Temperature (K)|Humidity (%)|Temperature (K)|Humidity (%)\nThis model|311.4|17.4|306.5|49.5\nNeri et al. [28]|312|17|308|49\nRelative error (%)|0.2|2.6|0.5|1.0": (0, 3),
    "Test conditions|Product: gel, 0.2 m{2}\nValues at the outlet|Temperature (K)|Humidity (%)\nThis model|296.5|63.6\nBianchi et al. [96]|296|63\nRelative error (%)|0.2|0.9": (0, 2),
    "Configuration{^2}|(a) Explicit method{3}|(b) Implicit method{^2}\nEquation|Stability{2}\n{^2}|T1 = F(T2 + T3)|F ≤ 1/4|(5.1)|(1 + 4F)T1 = T2\n1. Inner node|||\n{^2}|T1 = 2F(T2 + T4)|F(3 + B) ≤ 3/4|(5.2)|(1 + 4F(1 + B/3))T1 = T2\n4. Outer node|||": (0, 2),
    "Model $R_a${^3}|D out (m2/s){4}|D in (m2/s){6}\n20-30 %{2}|30-40 %{2}|20-30 %{3}|30-40 %{3}\nFD|FS|FD|FS|FD|FR|FS|FD|FR|FS\nS1|$3.6E^{-11}$|$8.7E^{-12}$|$3.2E^{-11}$|$6.3E^{-12}$|$1.9E^{-12}$|$2.9E^{-12}$|0.1|0.2|0.3|0.4\nS2|0.5|0.6|0.7|0.8|0.9|1.1|1.2|1.3|1.4|1.5": (0, 3),
    "Parameter|Value{2}|Reference{^2}\nMembrane|Porous|Dense\nMaterial|-|Polymer film|[41]\nPore size (nm)|28 ± 27|-|Our measurement\nTransfer resistance (s/m)|51 ± 13|301 ± 37|Our measurement": (0, 2),
    # un elenco di simboli non ha testa, e gliela fa la prima riga; il titolo della sua meta' sinistra non divide niente
    "Nomenclature{2}|Nu|Nusselt number\n||P|Pressure (Pa) or random\nAcronyms{2}|Q|Volume flow rate (m3/s)\nAAX|Air-to-air exchanger|R|Gas constant\nHX|Heat exchanger|Re|Reynolds number\nn|Number of points||": (0, 1),
    "Nomenclature{2}|VC|vapour cycle\n||W|humidity ratio (g/kg)\na|actual output|$W_c$|compressor work (kW)\nNN|neural network|w|weights\nb|bias|$w_j$|weight between two layers\nVR|vapour refrigeration|1, 2, etc.|state points": (0, 1),
    "Nomenclature{2}|Δh|heat of vaporization (J/kg)\nA|section (m2)|Greek symbols|\nC|specific heat (J/kg K)|δ|thickness (m)\nD|diffusivity|ρ|density (kg/m3)\nDC|dehumidification coefficient|φ|relative humidity\nY|humidity ratio (kg/kg)|out|outlet": (0, 1),
    "v{^2}|kinematic viscosity{^2}|L|based on the length\nl|saturated liquid\nρ|mass density, kg/m3|lat|latent energy\n$ρ_e$|electric resistivity|lm|log mean\nσ{^3}|Stefan constant{^3}|m|mean over a section\nmax|largest\nmfd|mass fraction\ni|species||": (0, 1),
    "Nomenclature{2}|2|secondary channel\n||a|air\nSymbols{2}|amb|ambient\nA|area, m2|cond|condenser\nc|specific heat|conv|convection\n1|primary channel||": (0, 1),
    # sotto la prima riga ci sono i gruppi, o subito i dati
    "T (K)|ρ (kg/m3)|c (kJ/kg K)|Pr\nAir, M = 29 kg/kmol{4}\n100|3.6|1.0|0.79\n150|2.3|1.0|0.76\n200|1.7|1.0|0.74\n380|0.5|2.3|0.87": (0, 1),
    "System|Drawing|Active area|$q_s${2}\nCase 12||||\nSphere in a medium||$\\pi D^2$|1{2}\nCase 13||||\nThin disk||$\\pi D^2/2$|$\\frac{8}{\\pi}${2}\n10|1.1": (0, 1),
    "Shape{3}|Re|C|m\nSquare{6}\nV→||D|6000-60,000|0.3|0.6\nV→||D|5000-60,000|0.2|0.7\nHexagon{6}\nBack|7000-80,000|0.2": (0, 1),
    "Parameter|Gel A|Composite\nBase|Metal foil|Metal foil\nSize (mm)|120 × 80|120 × 80\nDesiccant|Gel A|Gel A + 30% salt\nDesiccant weight (g)|5.6|5.8\nBinder weight (g)|0.8|1.0": (0, 1),
    # i nomi delle temperature sono numeri, e quelli scritti con le celle vuote accanto; una riga di sole unita'; tre livelli
    "Sample{^2}|T (°C){3}\n25|35|45\nGel|1|2|3": (0, 2), "Uptake (g/g){3}\n|25 °C|35 °C\nGel|1|2\nSalt|3|4": (1, 2), "|Uptake (g/g){2}|Rate{^2}\nSample|200|300\nGel|1|2|3\nSalt|4|5|6": (0, 2),
    "Samples|Uptake||Loss|\n|8 h|32 h|8 h|32 h\nGel|1.7|1.8|57|59": (0, 2), "||Power model||Schott model|\nSample|n|k|R|M|R\nGel|0.58|7.1|0.9|8.8|1.4": (0, 2),
    "Time|Temperature{2}\n(h)|inlet (°C)|outlet (°C)\n1|20|30": (0, 2), "Sample|Uptake,|Rate,\n|q (g/g)|r (g/h)\nGel|1|2\nSalt|3|4": (0, 2), "Sample{^3}|Uptake{4}\n25 °C{2}|35 °C{2}\ndry|wet|dry|wet\nGel|1|2|3|4": (0, 3),
    "Time|Temperature{2}\nmin|inlet|outlet\n1|20|30\n2|21|31": (0, 2), "Conditions{2}|Results{2}\nCase|T (K)|COP|Power\nA|300|0.5|200\nB|310|0.6|210": (0, 2), "{^2}|Large,|Thin,\npipe|wire\nGel|1|2\nSalt|3|4": (0, 2),
    "Sample|Uptake|||\n|25 °C||35 °C|\n|dry|wet|dry|wet\nGel|1|2|3|4": (0, 3), "Fillers|||\nMaterial|T (K)|Density (kg/m3)|Emissivity\nWool|300|16|0.9\nPowder|310|160|0.8": (1, 2),
    "Table 2{3}\nGel|Mass (g)|Flow (g/s)\nA|1|2\nB|not run|3\nC|4|lost": (1, 2), "Table 3{3}\n2θ (°)|Height (mm)|Width (mm)\n21|3|4\n26|5|6": (1, 2),
    "|Air{2}|[% error]\nEffectiveness|inlet|outlet|balance\n0.28|33|32|19": (0, 2), "Langmuir{2}|Freundlich{2}\nQ|K|K|n\n(a) Lithium{4}\n0.5|0.1|0.2|0.3\n(b) Strontium{4}\n1|2|3|4": (0, 2),
    # una riga di dati non e' mai testa: di parole, sotto un titolo, sotto una cella larga, senza la sua etichetta
    "Quantity|Low|High\nEquilibrium capacity|30 °C|0.8 ± 0.1\nMass|12|14": (0, 1), "Desiccant used|Silica gel|Brysorb\nInlet air|humid|Madras\nOutlet air|dry|hot": (0, 1), "Case|Method|Time\n(a)|explicit|short\n(b)|5|6\n(c)|7|8": (0, 1),
    "Case 12{2}\nDesiccant used|Silica gel\nWeight|6.5 kg\nSpeed|1.5": (0, 1), "Case 12{4}\nInlet air|30 °C|kept|dry\nFlow|1|2|3\nMass|4|5|6": (0, 1), "Case 12{^4}|Quantity|Value{2}\nMass|5|kg\nFlow|1|m/s\nHeat|3|W": (0, 1),
    "Property|Value and unit{2}\nDensity|high|kg/m3\nFlow|1.2|3.4": (0, 1), "|Air{2}|Water{2}\nInlet air|30 °C|35 °C|20 °C|25 °C\nFlow|1|2|3|4": (0, 1), "|Air{2}\nInlet air|$\\sim 30$|kept\nFlow|1|2": (0, 1),
    "|Air{2}\nOutlet air|n.a.|kept\nFlow|1|2": (0, 1), "|Water{2}\nInlet air|—|kept\nFlow|1|2": (0, 1), "|Uptake{2}\n|5|6\n|1|2\n|3|4": (0, 1), "Parameter|Value{2}|{^2}\nMass|5|kg\nFlow|1|m/s|[3]": (0, 1),
    "T (K)|State{2}\n273|solid|white\n280|1|2\n290|3|4": (0, 1), "T (K)|State{2}|Note{^2}\n273|solid|white\n280|gas|clear|none": (0, 1), "Gel|Mass (g)|\nA|5|\n|kept|dry\nC|1|2\nD|3|4": (0, 1), "Gel|Mass (g)|\nA|kept|\nB|lost|dry\nC|1|2\nD|3|4": (0, 1),
    "|Gel A|Gel B\nStudy|Neri [12]|Bianchi [34]\nMass|1|2\nFlow|3|4": (0, 1), "|Gel A|Gel B|Gel C\nKind|dried (air)|fresh|mixed\nMass|1|2|3\nFlow|3|4|5": (0, 1),
    "Shape{2}|Re|C\nFlat|turned|rough|dry\nRound|5|1|2\nOval|6|3|4": (0, 1), "Case A{2}|Case B{2}\nAir|||\n0.5|0.1|0.2|0.3\n1|2|3|4": (0, 1), "|Gel A|Gel B\nKind|kept|dry\nMass|1|2\nFlow|3|4": (0, 1),
    "Case{^2}|(a) Explicit{3}|(b) Implicit{^2}\nEquation|Stability{2}\n|T = F(U)|F ≤ 1/4|(5.1)|U = T\nInner node||||\n|T = 2F(U)|F ≤ 3/4|(5.2)|U = 2T\nOuter node||||": (0, 2),
    "Sample|T (K){2}|[% error]\n|300|400|balance\nA|33|32|19\nB|1|2|3": (0, 2), "Method{^2}|Results{2}|Notes\nshort|long|kind\nExplicit|good|bad|old\nImplicit|bad|good|new": (0, 2), "Nomenclature||a|air\n|of the gel|b|base\nA|area|c|cold": (0, 1),
    "Sample|Uptake|Rate\n|kept|dry\nGel|1|2\nSalt|3|4": (0, 1), "Material||T (K)|ε\n|(n)|600|0.7\nFrost|(h)|273|0.9": (0, 1),
    # altri elenchi, e tabelle senza niente da scegliere
    "Nomenclature{2}\nA|area\nb|width\nρ|density": (0, 1), "Nomenclature{4}\nA|area|ρ|density\nb|width|δ|thickness": (0, 1), "Nomenclature{4}\n||ρ|density\nA|area|δ|thickness": (0, 1),
    "Gel|Uptake{2}|Note\n|kept||\nA|x|y|z": (0, 1), "Gel|Mass||Note|\n|kept|cold|dry|\nA|x|y|z|w": (0, 1), "Nomenclature||a|air\n||b|base\n|of the gel|c|cold\nA|area|d|dry": (0, 1), "Latin symbols{2}|Greek symbols{2}\n||α|absorptivity\nA|area|β|slope\nb|width|ρ|density": (0, 1),
    "Table 5{3}\nLiquids{3}\nT (K)|ρ (kg/m3)|c (kJ/kg K)\n273|899|1.8\n280|895|1.9": (2, 3), "Liquids{2}\nGases{2}": (0, 1), "Notes\n(a)\n\nb": (0, 1)}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TABELLE, str(QUI)], input=json.dumps(list(TESTATE)).encode(), capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
try:
    fatte, perse = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    fatte, perse = [[[], []]] * len(TESTATE), [r.stderr.decode("utf-8", "replace")[-900:]]
storte = {t: (testa, avuta) for (t, testa), (avuta, _) in zip(TESTATE.items(), fatte) if tuple(avuta) != testa}
esito("nell'intestazione di una tabella stanno i nomi delle colonne, su quante righe la lettura li da', anche se sono numeri: il titolo della tabella, quello di un gruppo di righe e "
      "ogni riga di dati stanno nel corpo, e a un elenco senza nomi fa da testa la prima riga", len(TESTATE) >= 60 and not storte, str(storte))
titolo = ["| Material | Properties at 300 K – Density (kg/m3) | Properties at 300 K – Conductivity (W/m K) | Properties at 300 K – Heat (J/kg K) |", "|---|---|---|---|", "| Boards and panels |  |  |  |",
          "| Hard boards |  |  |  |", "| Resin board | 1900 | 0.6 | — |", "| Clay plaster | 700 | 0.2 | — |"]
doppia = "| Pipe | Pipe diameter, – D (mm) | Pipe length, – Lp (mm) | Flow speed, – um (mm/s) |"
esito("il titolo di una tabella e' la prima riga del corpo, e l'intestazione unisce le righe dei nomi", fatte[0][1] == titolo and doppia in [md[:1] and md[0] for _, md in fatte], str(fatte[0]))
esito("e nessuna cella sparisce, su 1.500 tabelle a caso: due con lo stesso testo, una sopra l'altra nell'intestazione, si scrivono tutte e due, e una unita una volta", not perse, str(perse))

# ---- gli apici: la grandezza e la linea di base dei caratteri del PDF dicono quali cifre sono alzate. Un elenco di richiami,
# «8,14,15», e' alzato per intero, virgole comprese: alzarne la prima cifra sola fa di tre richiami un altro numero
GUIDA_APICI = r"""
import json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import pdf2md, verifica
pdf2md.pdfium = types.SimpleNamespace(PdfDocument=lambda f: None)
def pagina(pezzi):
    # (testo, livello): in linea, «su» alzato e piccolo, «alto» alzato e grande come le lettere, «piccola» piccola sulla riga; con «sotto» nella riga dopo
    pg = types.SimpleNamespace(ch=[], taglia=[], base=[], cx=[], cy=[], x0=[], x1=[], w=600.0, dritto=[])
    for testo, livello in pezzi:
        for c in testo:
            pg.dritto.append(True)
            pg.ch.append(c); pg.taglia.append({"in linea": 10.0, "alto": 10.0, "sotto": 10.0, "stella": 7.3}.get(livello, 6.0) if c.strip() else 1.0)
            # ogni carattere e' largo cinque millesimi della pagina, uno spazio fino la meta'; un a capo dello strato di testo non ha larghezza, e dopo un «\r» si torna a sinistra
            pg.x0.append(0.1 if not pg.x1 or pg.ch[-2] == "\r" else pg.x1[-1]); pg.x1.append(pg.x0[-1] + {"\n": 0, "\r": 0, "\u2009": 0.0028}.get(c, 0.005))
            pg.base.append({"su": 104.0, "alto": 104.0, "giu": 98.0, "stella": 101.2, "sotto": 88.0}.get(livello, 100.0)); pg.cx.append(0.5); pg.cy.append(0.5)
            if livello == "su sotto":
                pg.base[-1] = 92.0
    if pezzi[0][1] == "girata":   # la stessa riga stampata di traverso, da leggere andando su per la pagina: ogni carattere sta piu' in alto di quello prima
        riga, n = pg.x0, len(pg.ch)
        pg.alt, pg.cy = [b - a for a, b in zip(pg.x0, pg.x1)], [1 - (a + b) / 2 for a, b in zip(pg.x0, pg.x1)]
        pg.orx, pg.base, pg.dritto = [-b for b in pg.base], [800 * a for a in riga], [False] * n
        pg.x0, pg.x1 = [0.495] * n, [0.505] * n
    return pg
out = []
for pezzi, md in json.loads(sys.argv[2]):
    verifica.Pagina = lambda doc, p, pezzi=pezzi: pagina(pezzi)
    blocchi = [md]
    pdf2md.apici_pedici(blocchi, [{"tipo": "testo", "fonti": [{"p": 0, "bbox": [0, 0, 1, 1]}]}], None)
    out.append(blocchi[0])
print(json.dumps(out))
"""
L, SU, ALTO, GIU, STELLA = "in linea", "su", "alto", "giu", "stella"   # l'asterisco e' disegnato in alto: il PDF lo alza poco, o niente
CASI_APICI = {
    "due potenze con un trattino, che la lettura scrive in un altro modo": ([("from 2 × 10", L), ("5", SU), ("–10", L), ("6", SU), (" on", L)], "from 2 × 105-106 on", "from 2 × 10⁵-10⁶ on"),
    "la seconda di due potenze, con la prima gia' scritta": ([("from 2 × 10", L), ("5", SU), ("–10", L), ("6", SU), (" on", L)], "from 2 × 10$^{5}$-106 on", "from 2 × 10$^{5}$-10⁶ on"),
    "un esponente di un segno e di una frazione, dopo uno gia' scritto": ([("Ra/S", L), ("3", SU), ("L)", L), ("−1/4", SU), (" and", L)], "Ra/S$^{3}$L)-1/4 and", "Ra/S$^{3}$L)$^{-1/4}$ and"),
    "lo stesso, con tutti e due in linea": ([("Ra/S", L), ("3", SU), ("L)", L), ("−1/4", SU), (" and", L)], "Ra/S3L)-1/4 and", "Ra/S³L)$^{-1/4}$ and"),
    "un elenco di richiami": ([("in many layers.", L), ("8,14,15", SU), (" The gel", L)], "in many layers.8,14,15 The gel", "in many layers.$^{8,14,15}$ The gel"),
    "un elenco con un intervallo": ([("for storage.", L), ("5,11−13", SU), (" It", L)], "for storage.5,11-13 It", "for storage.$^{5,11-13}$ It"),
    "un intervallo solo resta com'era": ([("for details).", L), ("47−50", SU), (" This", L)], "for details).47−50 This", "for details).⁴⁷⁻⁵⁰ This"),
    "un richiamo solo": ([("the data.", L), ("15", SU), (" To", L)], "the data.15 To", "the data.¹⁵ To"),
    "la virgola della frase dopo un richiamo": ([("as shown", L), ("3", SU), (", and 14 of them", L)], "as shown3, and 14 of them", "as shown³, and 14 of them"),
    "due richiami staccati": ([("the gel", L), ("3", SU), (" and the salt", L), ("4,5", SU), (".", L)], "the gel3 and the salt4,5.", "the gel³ and the salt$^{4,5}$."),
    "un elenco con lo spazio nel .md": ([("in water", L), ("2,7", SU), (".", L)], "in water2, 7.", "in water$^{2,7}$."),
    "un numero con la virgola, in linea": ([("a mass of 1,200 kg", L)], "a mass of 1,200 kg", "a mass of 1,200 kg"),
    "un esponente con il segno staccato dalla cifra": ([("| Uptake kg kg", L), ("− 1", SU), (" | 0 |", L)], "| Uptake kg kg- 1 | 0 |", "| Uptake kg kg⁻¹ | 0 |"),
    "un esponente con il trattino al posto del meno": ([("250 mg L", L), ("-1", SU), (" and", L)], "250 mg L-1 and", "250 mg L⁻¹ and"),
    "la carica di uno ione": ([("the COO", L), ("−", SU), (" groups", L)], "the COO- groups", "the COO⁻ groups"),
    "un pedice e un esponente in una tabella stampata di traverso": ([("", "girata"), ("Gel/MgCl", L), ("2", GIU), (" with 4.21 g g", L), ("−1", SU), ("(31 °C) in the bed", L)],
                                                                    "| Gel/MgCl2 | with 4.21 g g-1(31 °C) in the bed |", "| Gel/MgCl₂ | with 4.21 g g⁻¹(31 °C) in the bed |"),
    "un esponente letto a meta', accanto a una lettera con il pedice in una formula": ([("where the slope is 0.031 K", L), ("−1", SU), (", T", L), ("w", GIU), (" = 412 K here", L)],
                                                                                     "where the slope is 0.031 K−, $T_{w}=$ 412 K here", "where the slope is 0.031 K⁻¹, $T_{w}=$ 412 K here"),
    "un esponente perso, che altrove la lettura ha e la pagina porta illeggibile": ([("a fixed load of 4 mol/m", L), ("3", SU), (", held at the upper face of the gel, and 2 mol/m", L), ("3", SU), (" (or 5 mol/m) 3 below", L)],
        "a fixed load of 4 mol/m, held at the upper face of the gel, and 2 $\\mathrm{mol/m}^{3}$ (or 5 $\\mathrm{mol/m}^{3}$) below",
        "a fixed load of 4 mol/m³, held at the upper face of the gel, and 2 $\\mathrm{mol/m}^{3}$ (or 5 $\\mathrm{mol/m}^{3}$) below"),
    "un esponente di cui la pagina da' alzato il solo segno resta com'era": ([("0.7 kg kg", L), ("−", SU), ("1day", L), ("−", SU), ("1 at", L)], "0.7 kg kg-1day-1 at", "0.7 kg kg-1day-1 at"),
    "un esponente di cui resta il solo segno": ([("5.87 L day", L), ("−1", SU), (" [41]", L)], "5.87 L day− [41]", "5.87 L day⁻¹ [41]"),
    "i richiami di un autore, con l'asterisco": ([("Huebsch", L), ("1,5,*", SU), (", Zustiak", L)], "Huebsch1,5,*, Zustiak", "Huebsch$^{1,5,*}$, Zustiak"),
    "un richiamo con il cancelletto": ([("Moheimani", L), ("1,#", SU), (", Stealey", L)], "Moheimani1,#, Stealey", r"Moheimani$^{1,\#}$, Stealey"),
    "un asterisco in linea": ([("a * b", L), ("2", SU), (" is", L)], "a * b2 is", "a * b² is"),
    "la cifra in testa a un'affiliazione": ([("1", SU), ("NSF Center for", L)], "1NSF Center for", "¹NSF Center for"),
    "il richiamo di una nota, dopo il «>»": ([("#", SU), (" –co-first authors", L)], "> # –co-first authors", r"> $^{\#}$ –co-first authors"),
    "un numero di paragrafo": ([("1 Introduction", L), ("2", SU), (" here", L)], "1 Introduction2 here", "1 Introduction² here"),
    "un asterisco grande con il resto in apice": ([("Jong-In Han*", L), (",§", SU)], "Jong-In Han*,§", r"Jong-In Han$^{*,\S}$"),
    "un asterisco piccolo, alzato poco": ([("D. B. Jani", L), ("*", STELLA), (",‡", SU), (", M. Mishra", L)], r"D. B. Jani\*,‡, M. Mishra", r"D. B. Jani$^{*,\ddagger}$, M. Mishra"),
    "un asterisco in testa a un'affiliazione": ([("*", STELLA), ("Gujarat University", L)], "*Gujarat University", "$^{*}$Gujarat University"),
    "un asterisco in testa a una nota in corsivo": ([("*", STELLA), ("p < 0.05", L)], r"*\*p < 0.05*", "*$^{*}$p < 0.05*"),
    "una nota in corsivo che l'ha perso": ([("*", STELLA), ("p < 0.05", L)], "*p < 0.05*", "*p < 0.05*"),
    "un asterisco fra due lettere": ([("a*b and 5*3, H* too", L)], "a*b and 5*3, H* too", "a*b and 5*3, H* too"),
    "il segno di perpendicolare": ([("Woo Kang,", L), ("⊥", SU), (" Park", L)], "Woo Kang,⊥ Park", r"Woo Kang,$^{\perp}$ Park"),
    "un richiamo dopo un collegamento": ([("Ada Neri,", L), ("§", SU), (" Bea", L)], "[Ada Neri,](https://a.example/b_(c))§ [Bea](https://a.example/d)",
                                         r"[Ada Neri,](https://a.example/b_(c))$^{\S}$ [Bea](https://a.example/d)"),
    "un richiamo perso alla fine di un collegamento": ([("Ada Neri,", L), ("2", SU), (" Bea", L)], "[Ada Neri,](https://a.example/b) Bea", "[Ada Neri,](https://a.example/b)² Bea"),
    "un richiamo davanti a una parola": ([("Engineering, and ", L), ("§", SU), ("Department of Civil", L)], "Engineering, and §Department of Civil", r"Engineering, and $^{\S}$Department of Civil"),
    "lo stesso, con lo strato di testo che va a capo": ([("Engineering, and ", L), ("§", SU), (chr(10) + "Department of Civil", L)], "Engineering, and §Department of Civil",
                                                         r"Engineering, and $^{\S}$Department of Civil"),
    "un richiamo della parola prima, dopo un a capo": ([("lithium recovery." + chr(10), L), ("11,12", SU), (" The adsorbent", L)], "lithium recovery.11,12 The adsorbent",
                                                       "lithium recovery.$^{11,12}$ The adsorbent"),
    # lo strato di testo va a capo dove la pagina non ha uno spazio, e l'apice sta anche sopra un pedice
    "un esponente che lo strato di testo stacca": ([("a rate in kg s" + chr(10), L), ("−1", SU), (" and", L)], "a rate in kg s −1 and", "a rate in kg s⁻¹ and"),
    "un esponente dopo un pedice": ([("up to 6 g g", L), ("s", GIU), (chr(10), L), ("−1", SU), (" at", L)], "up to 6 g gs −1 at", "up to 6 g gs⁻¹ at"),
    "i numeri che continuano un pedice": ([("side (Q", L), ("diff,1-2", GIU), (") and Q", L), ("s,3", GIU), (" at", L)], "side (Qdiff,1-2) and Qs,3 at", "side (Qdiff,1-2) and Qs,3 at"),
    "un apice sopra un pedice": ([("of p", L), ("1", GIU), ("2", SU), (" is", L)], "of p1 2 is", "of p₁² is"),
    "un richiamo dopo uno spazio": ([("near 5 m", L), ("2", SU), ("/s ", L), ("18", SU), (" while", L)], "near 5 m2/s 18 while", "near 5 m²/s ¹⁸ while"),
    "un numero in testa alla riga dopo, in linea": ([("near 5 m/s" + chr(10), L), ("18 more", "sotto")], "near 5 m/s 18 more", "near 5 m/s 18 more"),
    "un numero in apice in testa alla riga dopo": ([("near 5 m/s" + chr(10), L), ("18", "su sotto"), (" more", "sotto")], "near 5 m/s 18 more", "near 5 m/s ¹⁸more"),
    "un numero in apice in testa alla riga dopo, che la lettura attacca": ([("near 5 m/s" + chr(10), L), ("18", "su sotto"), (" more", "sotto")], "near 5 m/s18 more", "near 5 m/s18 more"),
    "un numero in apice nell'altra colonna": ([("near 5 m/s" + chr(13), L), ("18", SU), (" more", L)], "near 5 m/s 18 more", "near 5 m/s 18 more"),
    "una lettera in apice piu' vicina alla parola dopo": ([("Turin, Italy; ", L), ("b", SU), (chr(0x2009) + "School of Design", L)], "Turin, Italy; b School of Design", "Turin, Italy; ᵇSchool of Design"),
    "due unita' con lo stesso esponente, una dentro l'altra": ([("in mg·L", L), ("−1", SU), (" and 5 L", L), ("−1", SU), (" too", L)], "in mg·L−1 and 5 L−1 too", "in mg·L⁻¹ and 5 L⁻¹ too"),
    "lo stesso esponente con due trattini": ([("of 5 kg", L), ("−1", SU), (" and 7 kg", L), ("-1", SU), (" too", L)], "of 5 kg−1 and 7 kg−1 too", "of 5 kg⁻¹ and 7 kg⁻¹ too"),
    "un meno senza codice": ([("of 3 L day", L), (chr(3) + "1", SU), (" per", L)], "of 3 L day−1 per", "of 3 L day⁻¹ per"),
    "un apice gia' scritto, staccato dalla sua parola": ([("of 5 cm", L), ("3", SU), (" of gel", L)], "of 5 cm ³ of gel", "of 5 cm ³ of gel"),
    "il segno di un esponente, con la cifra in un altro posto": ([("of 3 L day", L), ("−1", SU), ("; per m", L)], "of 3 L day⁻; per 1 m", "of 3 L day⁻¹; per 1 m"),
    "il segno che non si legge di un esponente senza la cifra": ([("of 5 ms", L), (chr(3) + "1", SU), (" 0.04 m", L)], "of 5 ms\ufffd 0.04 m", "of 5 ms⁻¹ 0.04 m"),
    "un esponente gia' scritto in una formula": ([("of 3 L day", L), ("−1", SU), (" per", L)], "of 3 L day$^{-1}$ per", "of 3 L day$^{-1}$ per"),
    "un esponente in testa a una formula piu' lunga": ([("of 3 L day", L), ("−1", SU), (" x", L)], "of 3 L day$-1 x$ m", "of 3 L day$-1 x$ m"),
    "un meno senza codice, in apice in un posto e in linea in un altro": ([("of 5 kg", L), (chr(3) + "1", SU), (" and kg" + chr(3) + "1 too", L)], "of 5 kg−1 and kg−1 too", "of 5 kg⁻¹ and kg−1 too"),
    "un meno senza codice che il .md non ha": ([("of 3 L day", L), (chr(3) + "1", SU), (" per", L)], "of 3 L day1 per", "of 3 L day⁻¹ per"),
    # il conto si fa contro la pagina, nel posto dell'apice: di cio' che la lettura non ha letto si aggiunge tutto, di cio' che ha letto male non resta niente
    "un rimando che la lettura non ha": ([("in water production,", L), ("1−5", SU), (chr(10) + "passive cooling", L)], "in water production, passive cooling", "in water production,¹⁻⁵ passive cooling"),
    "un rimando con le sue cifre piu' lontano, che non si toccano": ([("on the solids.", L), ("19", SU), (" The model", L)], "on the solids. The 19$^{1}$ model", "on the solids.¹⁹ The 19$^{1}$ model"),
    "un esponente con la cifra senza il segno, in una cella": ([("q (mg·g", L), ("−1", SU), (")" + chr(10) + "5", L)], "| q (mg·g 1) | 5 |", "| q (mg·g⁻¹) | 5 |"),
    "un esponente con il segno senza la cifra": ([("the 1200 cm", L), ("−1", SU), (" region", L)], "the 1200 cm−  region", "the 1200 cm⁻¹ region"),
    "il segno di un esponente, e un trattino che la pagina ha": ([("of 5 cm", L), ("−1", SU), ("–wide bands", L)], "of 5 cm−–wide bands", "of 5 cm⁻¹–wide bands"),
    "la carica di uno ione, che lo stesso ione senza carica non prende": ([("with Ca", L), ("2+", SU), (", Cu", L), ("2+", SU), (", Zn", L), ("2+", SU), (" (Ca, Cu, Zn)", L)],
                                                                          "with Ca2+, Cu2+, Zn2+ (Ca, Cu, Zn)", "with Ca²⁺, Cu²⁺, Zn²⁺ (Ca, Cu, Zn)"),
    "uno ione con la sua carica, letto male dopo, e lo stesso che non l'ha": ([("with Cu", L), ("2+", SU), (", Zn of Cu, Zn", L)], "with Cu2+, Zm of Cu, Zn", "with Cu²⁺, Zm of Cu, Zn"),
    "due posti uguali, e un terzo che la pagina distingue": ([("5 kg of gel and 3 kg", L), ("−1", SU), (" of gel in 2 kg", L), ("−1", SU), (" here", L)], "5 kg of gel and 3 kg of gel in 2 kg here", "5 kg of gel and 3 kg⁻¹ of gel in 2 kg⁻¹ here"),
    "due posti uguali nella pagina, e uno letto male": ([("of 5 kg", L), ("−1", SU), (" of gel and 3 kg", L), ("−1", SU), (" of salt", L)], "of 5 kg of gel and 3 kq of salt", "of 5 kg⁻¹ of gel and 3 kq of salt"),
    "una parola che comincia come quella che segue": ([("5 kg inside and 3 kg", L), ("−1", SU), (" in all", L)], "5 kg inside and 3 kg in all", "5 kg inside and 3 kg⁻¹ in all"),
    "un numero che comincia come quello che segue": ([("5 kg 15 and 3 kg", L), ("−1", SU), (" 1 m", L)], "5 kg 15 and 3 kg 1 m", "5 kg 15 and 3 kg⁻¹ 1 m"),
    "una parola dentro una formula": ([("of 5 kg", L), ("2", SU), (" in", L)], "of $5 kg$ in", "of $5 kg$ in"),
    "il segno di un esponente, e quello della cella dopo": ([("of kg", L), ("−1", SU), (chr(10) + "−3 m", L)], "| of kg− | −3 m |", "| of kg⁻¹ | −3 m |"),
    "una parola piu' lunga di quella che porta l'apice": ([("on a gel", L), ("12", SU), (" The", L)], "on a gelatin the", "on a gelatin the"),
    "una lettera sola, e una parola che segue letta male": ([("of 5 m", L), ("2", SU), (" The", L)], "of 5 m Tbe", "of 5 m Tbe"),
    "un'unita' che e' anche la fine di una parola": ([("of 5 g", L), ("−1", SU), (" of the drying of", L)], "of 5 g of the drying of", "of 5 g⁻¹ of the drying of"),
    "un esponente in parole attaccate": ([("of 7.3 g kg", L), ("−1", SU), (" in", L)], "of 7.3gkg−1in", "of 7.3gkg⁻¹in"),
    "un esponente con il suo segno, dove le parole non tornano": ([("of 5 kg", L), ("−1", SU), (" in all, and 3 kg of gel", L)], "of 5 kg−1 im all, and 3 kg kg of gel", "of 5 kg⁻¹ im all, and 3 kg kg of gel"),
    "un elenco davanti a una formula": ([("the water", L), ("8,14", SU), ("x too", L)], "the water8,14$x$ too", "the water$^{8,14}$ $x$ too"),
    "la carica di uno ione con il segno senza la cifra": ([("with Ca", L), ("2+", SU), (" and SO", L), ("4", GIU), ("2−", SU), (" ions", L)], "with Ca+ and SO₄− ions", "with Ca²⁺ and SO₄²⁻ ions"),
    "un esponente giusto, e un segno di troppo": ([("the 1200 cm", L), ("−1", SU), (" region", L)], "the 1200 cm$^{-1}$− region", "the 1200 cm$^{-1}$ region"),
    "un apice perso davanti allo stesso numero": ([("a rate of 5 ms", L), ("−1", SU), (" 1.5 m", L)], "a rate of 5 ms 1.5 m", "a rate of 5 ms⁻¹ 1.5 m"),
    "un apice perso, e una parola che segue letta male": ([("on the solids.", L), ("19", SU), (" The model", L)], "on the solids. Tbe model", "on the solids. Tbe model"),
    "un apice perso in un posto di due uguali": ([("5 kg of gel and 3 kg", L), ("−1", SU), (" of gel", L)], "5 kg of gel and 3 kg of gel", "5 kg of gel and 3 kg⁻¹ of gel"),
    "un apice perso in un posto di due che la pagina distingue": ([("5 kg of gel and 3 kg", L), ("−1", SU), (" in all", L)], "5 kg of gel and 3 kg in all", "5 kg of gel and 3 kg⁻¹ in all"),
    "un apice di due cifre, di cui la lettura ne ha una": ([("on the solids.", L), ("19", SU), (" The model", L)], "on the solids.1 The model", "on the solids.1 The model"),
    "due unita' di una lettera, con gli esponenti persi": ([("of 0.2 W m", L), ("−1", SU), (" K", L), ("−1", SU), (" and", L)], "of 0.2 W m K and", "of 0.2 W m⁻¹ K⁻¹ and"),
    "le sedi degli autori, staccate dal nome": ([("Ada Neri ", L), ("a", SU), (", Bea Riva ", L), ("b,c", SU), (" and", L)], "Ada Neri a, Bea Riva b,c and", "Ada Neri ᵃ, Bea Riva ᵇ,ᶜ and"),
    "la sede di un autore e una parola che comincia come lei": ([("Ada Neri ", L), ("a", SU), (" and Valeri also", L)], "Ada Neri a and Valeri also", "Ada Neri ᵃ and Valeri also"),
    "una lettera in apice lontana da tutto, e un blocco che comincia con lei": ([("b is the gel   ", L), ("b", SU), ("   for it", L)], "b is the gel b for it", "b is the gel b for it"),
    "la lettera in testa a una sede, in mezzo a un blocco": ([("Turin, Italy" + chr(10), L), ("b", "su sotto"), (" School of Design", "sotto")], "Turin, Italy b School of Design", "Turin, Italy ᵇSchool of Design"),
    "un articolo, in una riga stampata storta": ([("Fig. 4." + chr(10), L), ("a", "su sotto"), (" method for it", "sotto")], "Fig. 4. a method for it", "Fig. 4. a method for it"),
    "la prima lettera di una parola, alzata": ([("Fig. 4. c 6" + chr(10), L), ("r", "su sotto"), ("ibose C", "sotto")], "ribose C", "ribose C"),
    "un ordinale": ([("in the 1", L), ("st", SU), (" cycle", L)], "in the 1st cycle", "in the 1ˢᵗ cycle"),
    # un apice che la lettura non ha si aggiunge solo nel suo posto: la stessa unita' senza apice, altrove, resta com'e' stampata
    "un'unita' senza l'apice, e la stessa che lo porta in una formula": ([("a coefficient (W/(m", L), ("2", SU), ("·K)), and the value is 0.0263 W/(m·K). The", L)],
                                                                         r"a coefficient ($\mathrm{W/(m^{2}\cdot K)}$), and the value is 0.0263 W/(m·K). The", r"a coefficient ($\mathrm{W/(m^{2}\cdot K)}$), and the value is 0.0263 W/(m·K). The"),
    "la stessa unita', con l'apice perso": ([("a coefficient (W/(m", L), ("2", SU), ("·K)), and the value is 0.0263 W/(m·K). The", L)],
                                            "a coefficient (W/(m·K)), and the value is 0.0263 W/(m·K). The", "a coefficient (W/(m²·K)), and the value is 0.0263 W/(m·K). The"),
    "un'unita' che comincia come un'altra": ([("with 287 mg/g and up to 6 000 m", L), ("2", SU), ("/g of gel", L)], "with 287 mg/g and up to 6 000 m/g of gel", "with 287 mg/g and up to 6 000 m²/g of gel"),
    "un elenco di grandezze": ([("Area (m", L), ("2", SU), (") Thickness (m) Flow (m", L), ("3", SU), ("/s) Velocity (m/s) Rate (s", L), ("−1", SU), (") Time (s)", L)],
                               "Area ($m^{2}$) Thickness (m) Flow ($m^{3}/s$) Velocity (m/s) Rate ($s^{-1}$) Time (s)", "Area ($m^{2}$) Thickness (m) Flow ($m^{3}/s$) Velocity (m/s) Rate ($s^{-1}$) Time (s)"),
    "lo stesso elenco in un altro ordine, con gli apici persi": ([("Area (m", L), ("2", SU), (") Thickness (m) Velocity (m/s)", L)], "Thickness (m) Velocity (m/s) Area (m)", "Thickness (m) Velocity (m/s) Area (m)"),
    "un'unita' in due posti uguali della pagina, e uno solo con l'apice": ([("at 5 min of it and at 5 min", L), ("−1", SU), (" of it", L)], "at 5 min of it and at 5 min of it", "at 5 min of it and at 5 min⁻¹ of it"),
    "tre ioni con la carica, e gli stessi senza": ([("with Ca", L), ("2+", SU), (", Zn", L), ("2+", SU), (", and Cu", L), ("2+", SU), (" ions, for Ca, Zn, and Cu gels", L)],
                                                   r"with $\mathrm{Ca}^{2+}$, $\mathrm{Zn}^{2+}$, and $\mathrm{Cu}^{2+}$ ions, for Ca, Zn, and Cu gels", r"with $\mathrm{Ca}^{2+}$, $\mathrm{Zn}^{2+}$, and $\mathrm{Cu}^{2+}$ ions, for Ca, Zn, and Cu gels"),
    "la stessa unita' in un posto solo del .md, e in due della pagina": ([("a coefficient W/(m", L), ("2", SU), ("·K) and then W/(m·K) of it in air", L)], "a coefficient ($h$) and then W/(m·K) of it in air", "a coefficient ($h$) and then W/(m·K) of it in air"),
    "un'unita' ripetuta dalla lettura": ([("5 kg of A, 3 kg", L), ("−1", SU), (" of B in the bed of it", L)], "3 kg of B, 3 kg of B in the bed of it", "3 kg of B, 3 kg⁻¹ of B in the bed of it"),
    "un'unita' con davanti un altro numero": ([("it is of 5 kg", L), ("−1", SU), (" in all the beds of the test", L)], "it is of 7 kg in all the beds of the test", "it is of 7 kg in all the beds of the test"),
    "un'unita' che ha gia' il suo apice in una formula, dove la frase prima non e' quella della pagina": ([("a coefficient of 5 m", L), ("2", SU), ("/s in the bed of the plant", L)],
                                                                                                        "a $m^{2}/s$ value, 5 m/s in the bed of the plant", "a $m^{2}/s$ value, 5 m/s in the bed of the plant"),
    "la stessa unita', dove la frase e' quella della pagina da tutte e due le parti": ([("a coefficient of 5 m", L), ("2", SU), ("/s in the bed of the plant", L)],
                                                                                      "a $m^{2}/s$ coefficient of 5 m/s in the bed of the plant", "a $m^{2}/s$ coefficient of 5 m²/s in the bed of the plant"),
    "un altro apice nello stesso posto": ([("a flow of 5 m", L), ("2", SU), ("/s in the bed of the plant", L)], "a flow of 5 m³/s in the bed of the plant", "a flow of 5 m³/s in the bed of the plant"),
    "le stesse due parole in un altro discorso": ([("on the hard solids", L), ("19", SU), (" of the model", L)], "some other solids of glass are here", "some other solids of glass are here"),
    "un apice perso dopo una parentesi, e la parola prima letta male": ([("(see the table).", L), ("8", SU), (" The gel of the bed", L)], "(see the tablc). The gel of the bed", "(see the tablc). The gel of the bed"),
    "un apice perso, e un segno che la pagina scrive con un altro codice": ([("a coefficient W/(m", L), ("2", SU), ("⋅K) for it", L)], "a coefficient W/(m·K) for it", "a coefficient W/(m²·K) for it"),
    "un apice perso dopo una parola che va a capo": ([("of the hydro" + chr(2) + chr(10) + "gels", L), ("19", SU), (" in the bed of it", L)], "of the hydrogels in the bed of it", "of the hydrogels¹⁹ in the bed of it"),
    "un elenco perso davanti a una formula": ([("the water", L), ("8,14", SU), ("x too", L)], "the water$x$ too", "the water$^{8,14}$ $x$ too"),
    "il segno in una formula, senza la cifra": ([("of 3 L day", L), ("−1", SU), ("; per m of the bed", L)], "of 3 L day$^{-}$; per m of the bed", "of 3 L day⁻¹; per m of the bed"),
    "due richiami, di cui la lettura ne ha uno": ([("Ada Neri,", L), ("*,§", SU), (" Bea Riva and Eva", L)], "Ada Neri,* Bea Riva and Eva", "Ada Neri,* Bea Riva and Eva"),
    "un apice perso, e la parola prima letta male": ([("on the hard solids", L), ("19", SU), (" of the model", L)], "on the hard solds of the model", "on the hard solds of the model"),
    "un apice perso dopo una quadra": ([("the rate k[η]", L), ("2", SU), ("c of the gel", L)], "the rate k[η]c of the gel", "the rate k[η]²c of the gel"),
    "un apice perso in due righe che la pagina scrive uguali": ([("of 5 kg", L), ("−1", SU), (" of gel. And of 5 kg", L), ("−1", SU), (" of gel.", L)], "of 5 kg of gel. And of 5 kg⁻¹ of gel.", "of 5 kg⁻¹ of gel. And of 5 kg⁻¹ of gel."),
    # una citazione fra quadre
    "una citazione": ([("all year round.", L), ("[4]", SU), (" Although", L)], "all year round.[4] Although", "all year round.$^{[4]}$ Although"),
    "un elenco di citazioni, e un intervallo": ([("scarcity,", L), ("[5,6]", SU), (" and costs.", L), ("[12–15]", SU), (" The", L)], "scarcity,[5,6] and costs.[12–15] The", "scarcity,$^{[5,6]}$ and costs.$^{[12–15]}$ The"),
    "una citazione che la lettura stacca, e una che mette in una formula": ([("round.", L), ("[1–3]", SU), (" In water,", L), ("[4]", SU), (" too", L)], "round. [1–3] In water,$[4]$ too", "round.$^{[1–3]}$ In water,$^{[4]}$ too"),
    "il trattino della pagina, dove la lettura ne ha un altro": ([("round.", L), ("[1–3]", SU), (" In water,", L), ("[4-6]", SU), (" too", L)], "round.[1-3] In water,[4–6] too", "round.$^{[1–3]}$ In water,$^{[4-6]}$ too"),
    "il trattino della pagina, in una citazione gia' in apice": ([("round.", L), ("[1–3]", SU), (" In", L)], "round.$^{[1-3]}$ In", "round.$^{[1–3]}$ In"),
    "lo stesso intervallo con due trattini": ([("round.", L), ("[1–3]", SU), (" In water,", L), ("[1-3]", SU), (" too", L)], "round.[1-3] In water,[1-3] too", "round.$^{[1–3]}$ In water,$^{[1-3]}$ too"),
    "un elenco gia' in apice, a cui la lettura ha tolto le quadre": ([("round.", L), ("[1–3]", SU), (" In", L)], "round.$^{1-3}$ In", "round.$^{1-3}$ In"),
    "un esponente con lo stesso numero di una citazione": ([("of 10", L), ("12", SU), (" m round.", L), ("[12]", SU), (" In", L)], "of 10$^{12}$ m round.[12] In", "of 10$^{12}$ m round.$^{[12]}$ In"),
    "un trattino corto con un altro codice": ([("round.", L), ("[1‐3]", SU), (" In", L)], "round.[1–3] In", "round.$^{[1-3]}$ In"),
    "un intervallo in linea nella pagina": ([("as in Refs. [1–3] the gel", L)], "as in Refs. [1-3] the gel", "as in Refs. [1-3] the gel"),
    "una citazione gia' in apice": ([("round.", L), ("[1–3]", SU), (" In", L)], "round.$^{[1–3]}$ In", "round.$^{[1–3]}$ In"),
    "una citazione che va a capo": ([("all year round.", L), ("[12–", SU), (chr(10), L), ("15]", "su sotto"), (" Although", "sotto")], "all year round.[12–15] Although", "all year round.$^{[12–15]}$ Although"),
    "una citazione piccola, sulla riga": ([("as in Ref. ", L), ("[5]", "piccola"), (" the gel", L)], "as in Ref. [5] the gel", "as in Ref. [5] the gel"),
    "una citazione alta, e grande come le lettere": ([("as in Ref. ", L), ("[5]", ALTO), (" the gel", L)], "as in Ref. [5] the gel", "as in Ref. [5] the gel"),
    "un numero in apice lontano dalla parola": ([("near 5 m/s   ", L), ("18", SU), ("   while", L)], "near 5 m/s 18 while", "near 5 m/s 18 while"),
    "una citazione che la pagina stampa in linea": ([("as in Ref. [5] the gel", L)], "as in Ref. [5] the gel", "as in Ref. [5] the gel"),
    "la voce di una bibliografia": ([("[2] A. Neri, 49, 103", L), ("a", SU)], "[2] A. Neri, 49, 103a", "[2] A. Neri, 49, 103ᵃ"),
    "la stessa citazione in apice e in linea": ([("the gel.", L), ("[5]", SU), (" See Ref. [5] too.", L), ("[5]", SU)], "the gel.[5] See Ref. [5] too.[5]", "the gel.$^{[5]}$ See Ref. [5] too.$^{[5]}$"),
    "le quadre di un'unita', e di una formula": ([("Length", L), ("[cm]", SU), (" of ", L), ("[NaCl]", SU), (" is", L)], "Length[cm] of [NaCl] is", "Length[cm] of [NaCl] is"),
    "le sedi di un autore fra quadre": ([("Ada Neri,", L), ("[a, c]", SU), (" Bea", L)], "Ada Neri,[a, c] Bea", "Ada Neri,$^{[a,c]}$ Bea"),
    "un asterisco e la sede di un autore": ([("Ada Neri,", L), ("*[b]", SU), (" Bea", L)], "Ada Neri,*[b] Bea", "Ada Neri,$^{*}$ $^{[b]}$ Bea"),
    "una citazione fra due formule": ([("with x", L), ("[5]", SU), ("y too", L)], "with $x$[5]$y$ too", "with $x$ $^{[5]}$ $y$ too"),
    "una citazione dentro un collegamento": ([("round.", L), ("[1–3]", SU), (" In", L)], "round.[[1–3]](https://a.example/b) In", r"round.[$^{\lbrack 1–3\rbrack}$](https://a.example/b) In"),
    "una citazione con le note collegate una per una": ([("round.", L), ("[1,3–5]", SU), (" In", L)], "round.[1,[3](https://a.example/b)-[5](https://a.example/c)] In",
                                                        r"round.$^{\lbrack 1,}$[$^{3}$](https://a.example/b)$^{–}$[$^{5}$](https://a.example/c)$^{\rbrack}$ In"),
    "una citazione e il suo numero sbagliato, che si dice": ([("round.", L), ("[12–15]", SU), (" In", L)], "round.[12–16] In", "round.[12–16] In"),
    "un isotopo": ([("The ", L), ("1", SU), ("H NMR and (", L), ("13", SU), ("C-NMR) spectra", L)], "The 1H NMR and (13C-NMR) spectra", "The ¹H NMR and (¹³C-NMR) spectra"),
    "un numero in linea davanti a una lettera": ([("a 3D model of 2 L", L)], "a 3D model of 2 L", "a 3D model of 2 L"),
    "un apice staccato dalla parola dopo": ([("of 5 m", L), ("2", SU), (" and", L)], "of 5 m2 and", "of 5 m² and"),
    "un apice staccato in fondo al blocco": ([("the sorption of the metal ions.", L), ("13", SU)], "the sorption of the metal ions. 13", "the sorption of the metal ions.¹³"),
    "un pedice": ([("the CO", L), ("2", GIU), (" gas", L)], "the CO2 gas", "the CO₂ gas"),
    "un esponente decimale": ([("0.023 Re", L), ("0.8", SU), (" in", L)], "0.023 Re0.8 in", "0.023 Re$^{0.8}$ in"),
    "un esponente decimale con il segno": ([("0.023 Re", L), ("−0.5", SU), (" in", L)], "0.023 Re- 0. 5 in", "0.023 Re$^{-0.5}$ in"),
    "un esponente decimale con la virgola": ([("0,023 Re", L), ("0,8", SU), (" in", L)], "0,023 Re0,8 in", "0,023 Re$^{0,8}$ in"),
    "un esponente decimale perso": ([("0.023 Re", L), ("0.8", SU), (" in", L)], "0.023 Re in", "0.023 Re$^{0.8}$ in"),
    "un esponente che e' una frazione": ([("Sh Sc", L), ("1/3", SU), (" in", L)], "Sh Sc1/3 in", "Sh Sc$^{1/3}$ in"),
    "un esponente che continua con una lettera": ([("the q", L), ("1/n", SU), (" in", L)], "the q1/n in", "the q1/n in"),
    "un pedice decimale": ([("the PM", L), ("2.5", GIU), (" dust", L)], "the PM2.5 dust", "the PM$_{2.5}$ dust"),
    "un pedice con due numeri": ([("the K", L), ("1,2", GIU), (" gas", L)], "the K1,2 gas", "the K$_{1,2}$ gas"),
    "il punto della frase dopo un apice": ([("of 5 m", L), ("2", SU), (". 5 more", L)], "of 5 m2. 5 more", "of 5 m². 5 more"),
    "un richiamo con la sua lettera": ([("Ada Neri", L), ("1,a", SU), (", Bea", L)], "Ada Neri1,a, Bea", "Ada Neri¹,a, Bea"),
    "un apice gia' in Unicode": ([("of 2 kg", L), ("-1", SU), (" was", L)], "of 2 kg⁻¹ was", "of 2 kg⁻¹ was"),
    "la carica di uno ione gia' in Unicode": ([("the Na", L), ("+", SU), (" and", L)], "the Na⁺ and", "the Na⁺ and"),
    "un richiamo che un collegamento porta": ([("the effect.", L), ("8,33", SU), (" This", L)], "the effect.[8,33](https://a.example/b) This", "the effect.[8,33](https://a.example/b) This"),
    "un richiamo che due collegamenti portano": ([("the effect.", L), ("8−33", SU), (" This", L)], "the effect. [8](https://a.example/b)–[33](https://a.example/c) This",
                                                 "the effect. [8](https://a.example/b)–[33](https://a.example/c) This"),
    "un richiamo perso davanti a un altro collegamento": ([("the effect.", L), ("8", SU), (" Table 8 See", L)], "the effect. [Table 8](https://a.example/b) See",
                                                          "the effect.⁸ [Table 8](https://a.example/b) See"),
    "il marchio di un nome commerciale": ([("a clean Zanfil", L), ("®", SU), (". A strain", L)], "a clean Zanfil®. A strain", r"a clean Zanfil$^{\circledR}$. A strain"),
    "un marchio che la lettura stacca dal nome": ([("a clean Zanfil", L), ("®", SU), (" cloth", L)], "a clean Zanfil ® cloth", r"a clean Zanfil$^{\circledR}$ cloth"),
    "un marchio che la lettura ha perso": ([("a clean Zanfil", L), ("®", SU), (" cloth", L)], "a clean Zanfil cloth", r"a clean Zanfil$^{\circledR}$ cloth"),
    "un marchio, e lo spazio che la lettura mette prima della virgola": ([("a clean Zanfil", L), ("®", SU), (", then", L)], "a clean Zanfil® , then", r"a clean Zanfil$^{\circledR}$, then"),
    "un marchio staccato, e lo spazio prima del punto": ([("a clean Zanfil", L), ("®", SU), (".", L)], "a clean Zanfil ® .", r"a clean Zanfil$^{\circledR}$."),
    "i richiami di un autore, e lo spazio prima della virgola": ([("Ada Neri", L), ("1,*", SU), (", Bea", L)], "Ada Neri1,* , Bea", "Ada Neri$^{1,*}$, Bea"),
    "uno spazio prima di un'altra virgola, che resta alla sua regola": ([("the gel, a Zanfil", L), ("®", SU), (" cloth", L)], "the gel , a Zanfil® cloth", r"the gel , a Zanfil$^{\circledR}$ cloth"),
    "un marchio che la pagina stampa in linea": ([("a clean Zanfil® cloth", L)], "a clean Zanfil® cloth", "a clean Zanfil® cloth"),
    "una legatura che il PDF scrive con il codice del marchio": ([("a di®erent gel", L)], "a di®erent gel", "a di®erent gel"),
    "un trattino nell'apice del suo richiamo": ([("*–", SU), ("co-first authors", L)], "> *–co-first authors", "> $^{*-}$co-first authors"),
    "un richiamo e un trattino alzati, grandi come le lettere e staccati": ([("# –", ALTO), ("co-first authors", L)], "> # –co-first authors", r"> $^{\#-}$co-first authors"),
    "un trattino dopo un richiamo gia' scritto in apice": ([("*–", SU), ("co-first authors", L)], "> $^{*}$–co-first authors", "> $^{*-}$co-first authors"),
    "un trattino staccato dopo un richiamo gia' scritto in apice": ([("# –", ALTO), ("co-first authors", L)], r"> $^{\#}$ –co-first authors", r"> $^{\#-}$co-first authors"),
    "un trattino in linea dopo un richiamo gia' scritto in apice": ([("#", ALTO), ("–co-first authors", L)], r"> $^{\#}$–co-first authors", r"> $^{\#}$–co-first authors"),
    "un trattino in apice che la lettura ha perso": ([("*–", SU), ("co-first authors", L)], "> *co-first authors", "> $^{*}$co-first authors"),
    "un trattino in linea dopo un richiamo alzato": ([("#", ALTO), ("–co-first authors", L)], "> #–co-first authors", r"> $^{\#}$–co-first authors"),
    "un trattino in linea dopo un asterisco piccolo": ([("*", STELLA), (" – p < 0.05", L)], "> * – p < 0.05", "> $^{*}$ – p < 0.05"),
    "un trattino in apice in mezzo alla riga": ([("Ada Neri", L), ("1,*–", SU), ("Bea", L)], "Ada Neri1,*–Bea", "Ada Neri$^{1,*-}$Bea"),
    "un trattino in linea in mezzo alla riga": ([("Ada Neri", L), ("1", SU), ("–Bea", L)], "Ada Neri1–Bea", "Ada Neri¹–Bea"),
    "un intervallo spezzato, che dopo il trattino ha la sua cifra": ([("in water", L), ("5,11–", SU), ("13 ml", L)], "in water5,11–13 ml", "in water$^{5,11}$–13 ml"),
    "un apice letto in linea, e dopo lui un numero che comincia con la stessa cifra": ([("the sample m2 has an area of 5 m", L), ("2", SU), (" 2 days after the wash", L)], "the sample m2 has an area of 5 m2 2 days after the wash",
                                                                                        "the sample m2 has an area of 5 m² 2 days after the wash"),
    "lo stesso, con il segno": ([("a load in kg−1 as the first, and one of 5 kg", L), ("−1", SU), (" 1.2 m from it", L)], "a load in kg-1 as the first, and one of 5 kg-1 1.2 m from it", "a load in kg-1 as the first, and one of 5 kg⁻¹ 1.2 m from it"),
    "lo stesso, dopo un apice perso, in una riga di tabella": ([("Flux, W·m", L), ("−2", SU), ("·K", L), ("−1", SU), ("\n1.5\n2.5", L)], "| Flux, W·m·K-1 | 1.5 | 2.5 |", "| Flux, W·m⁻²·K⁻¹ | 1.5 | 2.5 |"),
    "un numero dopo un'unita' che ha perso il suo apice, dove la pagina ne ha un altro con la stessa cifra": (
        [("the first is 12 kg", L), ("2", SU), (" and the second is 0.5 kg", L), ("−1", SU), (" 2 m", L), ("−3", SU), (" in the bed", L)], "the first is 12 kg2 and the second is 0.5 kg 2 m-3 in the bed", "the first is 12 kg² and the second is 0.5 kg⁻¹ 2 m⁻³ in the bed"),
    "lo stesso, dove l'altro apice sta in una formula con la sua unita'": (
        [("a bed of 12 m", L), ("2", SU), (" was held at 5 W m", L), ("−2", SU), (" 2 days after the wash", L)], r"a bed of 12 $\mathrm{m^{2}}$ was held at 5 W m 2 days after the wash", r"a bed of 12 $\mathrm{m^{2}}$ was held at 5 W m⁻² 2 days after the wash"),
    "un apice perso, davanti a un numero con la sua stessa cifra": ([("an area of 5 m", L), ("2", SU), (" 2 days after the wash of the gel", L)], "an area of 5 m 2 days after the wash of the gel", "an area of 5 m² 2 days after the wash of the gel"),
    "un apice staccato, con un altro testo dopo": ([("an area of 5 m", L), ("2", SU), (" was dried after the wash of the gel", L)], "an area of 5 m 2 was dried after the wash of the gel", "an area of 5 m² was dried after the wash of the gel"),
    "tre potenze con una virgola, senza spazio": ([("Re = 10", L), ("3", SU), (",10", L), ("4", SU), (",10", L), ("5", SU)], "Re = 103,104,105", "Re = 10³,10⁴,10⁵"),
    "un esponente perso dopo un esponenziale che ha un indice": ([("the rate is A e", L), ("−E", SU), ("a", "su"), ("/RT", SU), (" of 5 kg", L), ("−1", SU), (" and it is low", L)], r"the rate is $A e^{-E_{a}/RT}$ of 5 kg and it is low", r"the rate is $A e^{-E_{a}/RT}$ of 5 kg⁻¹ and it is low"),
    "un numero con i decimali dopo un'unita' che ha perso il suo apice": ([("a mass of 5 g", L), ("2", SU), (" and of 10 g", L), ("−1", SU), (" 2.5 times", L)], "a mass of 5 g and of 10 g 2.5 times", "a mass of 5 g² and of 10 g⁻¹ 2.5 times"),
    **{f"un apice gia' scritto, con un comando dentro le graffe: {md_}": ([(prima_, L), (su_, SU), (" and a bed of gel", L)], f"{prima_}{md_} and a bed of gel", f"{prima_}{md_} and a bed of gel")
       for prima_, su_, md_ in (("a plate of 5 m", "2", r"$^{\mathrm{2}}$"), ("a load of 5 kg m", "−3", r"$^{\text{-3}}$"), ("a load of 5 kg m", "−3", r"$^{{\rm -3}}$"), ("the Ca", "2+", r"$^{\mathrm{2+}}$"), ("by Ada Neri", "1,2", r"$^{\mathrm{1,2}}$"))},
    "un elenco gia' scritto bene": ([("in many layers.", L), ("8,14", SU), (" The", L)], "in many layers.$^{8,14}$ The", "in many layers.$^{8,14}$ The")}
# lo stesso esponente in ogni forma che la lettura gli da', con il segno che la pagina scrive con un codice e senza
FORME = [([("a rate of 3 L day", L), (segno + "1", SU), (" per 1 m", L)], f"a rate of 3 L day{x} per 1 m") for segno in ("−", chr(3))
         for x in ("\ufffd1", "\ufffd$^{1}$", "\ufffd¹", "$^{\ufffd}$1", "$^{\ufffd1}$", "-1", "- 1", " −1", "-$^{1}$", "$^{-}$1", "- ¹", "- ⁻¹", "- $^{-1}$", "⁻1")]
casi_ = [c[:2] for c in CASI_APICI.values()] + FORME
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_APICI, str(QUI), json.dumps(casi_)], capture_output=True)
try:
    avuti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    avuti = [""] * len(casi_)
storti = {k: (a, c[2]) for (k, c), a in zip(CASI_APICI.items(), avuti) if a != c[2]}
esito("gli elenchi di richiami in apice, e gli indici decimali, si scrivono interi e una volta sola, e il resto com'era: " + ", ".join(CASI_APICI), not storti,
      str(storti) + r.stderr.decode("utf-8", "replace")[-600:])
storti = [(md_, a) for (_, md_), a in zip(FORME, avuti[len(CASI_APICI):]) if a != "a rate of 3 L day⁻¹ per 1 m"]
esito("un esponente con il segno si scrive una volta sola, e prende il posto di tutto cio' che la lettura ha scritto per lui, qualunque forma abbia", not storti, storti)


# la testata di una pagina girata nel foglio e' di traverso, nel margine di lato: che e' lei lo dice la lettura
GUIDA_GIRATA = GUIDA_APICI[:GUIDA_APICI.index("def pagina(pezzi):")] + r"""
def di_lato(ruotata, testata=(), altre=()):
    # una scritta di traverso nel margine destro, in una pagina senza altro testo, e nelle altre se si dice; e cio' che la lettura da' come testata
    t, pagine_pdf, pagine = "Seen from the south side, on the day of the test", {}, []
    for k in range(1 + len(altre)):
        pg = types.SimpleNamespace(ch=[*t], dritto=[False] * len(t), ruotata=ruotata, cx=[0.97] * len(t), cy=[0.8 - 0.012 * n for n in range(len(t))], alt=[0.012] * len(t), x0=[0.965] * len(t), x1=[0.975] * len(t))
        pagine_pdf[k] = pg
        pagine.append({"page_idx": k, "blocks": [{"type": "header", "bbox": [0, 0, 1, 0.1], "content": [{"type": "text", "content": x}]} for x in (testata if not k else altre[k - 1])]})
    return [len(x) for x in pdf2md.note_di_lato(pagine_pdf, pagine, {}).values()]
T = "Seen from the south side, on the day of the test"
print(json.dumps([di_lato(False), di_lato(True), di_lato(True, [T]), di_lato(False, [T]), di_lato(True, ["The Journal of Gels"]), di_lato(True, [T], [[T]])]))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_GIRATA, str(QUI)], capture_output=True)
esito("una scritta di traverso nel margine sta in una nota, in fondo alla sua pagina, anche in una pagina girata senza altro testo; li' non ci sta solo se la lettura l'ha data come testata",
      r.stdout.decode("utf-8", "replace").strip() == json.dumps([[1], [1], [0], [1], [1], [0, 0]]), (r.stdout + r.stderr).decode("utf-8", "replace")[-600:])


def lettere_e_cifre(testo: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKC", re.sub(r"\]\([^()]*\)|\\[A-Za-z]+", " ", testo)) if c.isalnum())


def lontano(testo: str, pagina: str) -> tuple[int, int]:
    """Quante lettere e cifre un testo ha in piu' della pagina, e quante in meno."""
    pezzi = difflib.SequenceMatcher(None, lettere_e_cifre(pagina), lettere_e_cifre(testo), autojunk=False).get_opcodes()
    return sum(l - k for t, _, _, k, l in pezzi if t != "equal"), sum(j - i for t, i, j, _, _ in pezzi if t != "equal")


storti = []
for (pezzi_, md_), a in zip(casi_, avuti):
    era, ora = (lontano(x, "".join(t for t, _ in pezzi_)) for x in (md_, a))
    if ora[0] > era[0] or ora[1] > era[1]:
        storti.append((md_, a, era, ora))
esito("nessuna riga che la regola degli apici cambia si allontana dalla pagina: le lettere e le cifre che ha in piu', e quelle che le mancano, non crescono", not storti and len(avuti) == len(casi_), storti)


# la regola, e poi la correzione che la persona aveva approvato sul testo di prima
GUIDA_DOPO = GUIDA_APICI.replace("import json, sys, types", "import json, sys, tempfile, types; from pathlib import Path").replace("    out.append(blocchi[0])\n", """    alzato, prima, dopo = blocchi[0], "10-1$^{0}$-10$^{-2}$", "$10^{-10}$–$10^{-2}$"
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "correzioni.json").write_text(json.dumps({"correzioni": [{"id": "R", "pagina": 1, "prima": prima, "dopo": dopo}]}), encoding="utf-8")
        pdf2md.applica_correzioni(blocchi, [{"fonti": [{"p": 0}]}], Path(t), "")
        out.append([alzato, blocchi[0], json.loads((Path(t) / "correzioni-esito.json").read_text(encoding="utf-8"))])
""")
r_ = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DOPO, str(QUI), json.dumps([([("10", L), ("−10", SU), ("–10", L), ("−2", SU), (chr(10) + "bar", L)], "| 10-1$^{0}$-10$^{-2}$ | bar |")])], capture_output=True)
det = r_.stdout.decode("utf-8", "replace") + r_.stderr.decode("utf-8", "replace")
esito("una correzione approvata su un testo che la regola degli apici adesso scrive meglio entra lo stesso, com'e' stata approvata, e non torna alla persona",
      r_.returncode == 0 and json.loads(det.strip().splitlines()[-1]) == [["| 10⁻¹⁰-10$^{-2}$ | bar |", "| $10^{-10}$–$10^{-2}$ | bar |", {"applicate": ["R"], "non_applicate": []}]], det)


# ---- il trattino di un nome composto con una formula
GUIDA_TRATTINI = GUIDA_APICI.replace("pdf2md.apici_pedici(", "pdf2md.trattini_dopo_formula(")
CL, CO = r"\mathrm{CaCl_{2}", r"\mathrm{CaCO_{3}"
CASI_TRATTINI = {
    "il puntino al posto del trattino": ("the CaCl2-crosslinked gel", f"the ${CL}\\cdot}}$ -crosslinked gel", f"the ${CL}}}$-crosslinked gel"),
    "il trattino nella formula e fuori": ("the CaCl2-crosslinked gel", f"the ${CL}-}}$ -crosslinked gel", f"the ${CL}}}$-crosslinked gel"),
    "il trattino perso": ("the CaCl2-crosslinked gel", f"the ${CL}}}$ crosslinked gel", f"the ${CL}}}$-crosslinked gel"),
    "a fine riga": ("the CaCl2-" + chr(10) + "crosslinked gel", f"the ${CL}\\cdot}}$ crosslinked gel", f"the ${CL}}}$-crosslinked gel"),
    "due nomi e un trattino sospeso": ("both CaCl2- and CaCO3-crosslinked", f"both ${CL}-}}$ and ${CO}}}$ -crosslinked", f"both ${CL}}}$- and ${CO}}}$-crosslinked"),
    "senza trattino nel PDF": ("the CaCl2 crosslinked gel", f"the ${CL}}}$ crosslinked gel", f"the ${CL}}}$ crosslinked gel"),
    "nel PDF in tutti e due i modi": ("the CaCl2-based gel, CaCl2 based", f"the ${CL}\\cdot}}$ based gel", f"the ${CL}\\cdot}}$ based gel"),
    "la carica di uno ione": ("the Cl- ions", r"the $\mathrm{Cl^{-}}$ ions", r"the $\mathrm{Cl^{-}}$ ions"),
    "un prodotto": ("the a·b term", r"the $a\cdot$ b term", r"the $a\cdot$ b term"),
    "gia' scritto bene": ("the CaCl2-crosslinked gel", f"the ${CL}}}$-crosslinked gel", f"the ${CL}}}$-crosslinked gel")}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TRATTINI, str(QUI), json.dumps([[[[pdf, L]], md] for pdf, md, _ in CASI_TRATTINI.values()])], capture_output=True)
try:
    avuti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    avuti = [None] * len(CASI_TRATTINI)
storti = {k: (a, c[2]) for (k, c), a in zip(CASI_TRATTINI.items(), avuti) if a != c[2]}
esito("il trattino di un nome composto con una formula si scrive come la pagina, e il resto com'era: " + ", ".join(CASI_TRATTINI), not storti,
      str(storti) + r.stderr.decode("utf-8", "replace")[-900:])

# ---- le figure e cio' che esce dal testo, su PDF veri: il timbro nel margine di lato, le scritte di una figura, una pagina bianca, una figura
# di piu' pezzi, un disegno che la lettura ha saltato
def pdf_con(contenuti: list[str]) -> bytes:
    """Un PDF con una pagina per contenuto, scritto con i comandi di disegno."""
    n = len(contenuti)
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Kids [{' '.join(f'{4 + 2 * k} 0 R' for k in range(n))}] /Count {n} >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for k, c in enumerate(contenuti):
        oggetti += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents {5 + 2 * k} 0 R /Resources << /Font << /F1 3 0 R /F2 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> >> >> >>",
                    f"<< /Length {len(c)} >>\nstream\n{c}\nendstream"]
    out, pos = "%PDF-1.4\n", []
    for k, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{k} 0 obj\n{o}\nendobj\n"
    inizio = len(out)
    out += f"xref\n0 {len(oggetti) + 1}\n0000000000 65535 f \n" + "".join(f"{x:010d} 00000 n \n" for x in pos)
    return (out + f"trailer\n<< /Size {len(oggetti) + 1} /Root 1 0 R >>\nstartxref\n{inizio}\n%%EOF\n").encode("latin-1")


def scritta(x: int, y: int, testo: str, corpo: int = 12, di_traverso: bool = False) -> str:
    return f"BT /F1 {corpo} Tf {'0 1 -1 0' if di_traverso else '1 0 0 1'} {x} {y} Tm ({testo}) Tj ET "


def zona(x0, y0, x1, y1) -> list[float]:
    return [x0 / 595, (842 - y1) / 842, x1 / 595, (842 - y0) / 842]


def blocco(tipo: str, testo: str, *dove) -> dict:
    return {"type": tipo, "content": [{"type": "text", "content": testo}], "bbox": zona(*dove)}


TIMBRO, CORPI = "Author Manuscript", [f"The body of page {x}." for x in ("one", "two", "three")]
# piu' di trecento caratteri, su due righe accostate
SCARICATO = ["Downloaded from https://a.example/doi/10.1000/182 by Ada Neri on 9 January. " * 4 + "See the Terms", "of use for the rules"]
ASSE = "Water uptake of the gel in the bed, in grams per gram"
PRIMA_META = {"type": "image", "bbox": zona(100, 625, 200, 690), "content": [
    {"type": "image_body", "bbox": zona(100, 640, 200, 690), "content": ""}, dict(blocco("image_caption", "A", 60, 626, 72, 640))]}
FIGURA = {"type": "image", "bbox": zona(100, 380, 500, 610), "content": [
    {"type": "image_body", "bbox": zona(100, 420, 500, 610), "content": ""},
    dict(blocco("image_caption", "(b)", 285, 424, 305, 438)), dict(blocco("image_caption", "Fig. 2. The gel after the wash.", 100, 385, 300, 400))]}
VERI = {
    # la lettura da' il timbro intero nella prima pagina, a pezzi e letto male nella seconda, e per niente nella terza
    "timbro": ([scritta(30, 250, TIMBRO, 9, True) + scritta(30, 550, TIMBRO, 9, True) + (scritta(575, 380, "A note on the side of the page", 9, True) + scritta(575, 500, "2", 6, True) if k == 0 else "")
                + (scritta(575, 40, SCARICATO[0], 4, True) + scritta(581, 40, SCARICATO[1], 4, True) if k != 0 else "") + scritta(72, 700, CORPI[k]) for k in range(3)],
               [[blocco("text", TIMBRO, 20, 246, 33, 330), blocco("aside_text", TIMBRO, 20, 546, 33, 630), blocco("text", "A note on the side of the page", 565, 376, 578, 510), blocco("text", CORPI[0], 70, 695, 300, 712)],
                [blocco("text", "Auth0r Manuscipt", 20, 246, 33, 330), blocco("aside_text", "Downl0aded from", 570, 40, 583, 200), blocco("text", "by Ada Ncri", 570, 200, 583, 500), blocco("text", CORPI[1], 70, 695, 300, 712)],
                [blocco("text", CORPI[2], 70, 695, 300, 712)]]),
    "figura": (["100 420 400 190 re S 100 640 100 50 re S " + scritta(62, 628, "A") + scritta(287, 427, "\\(b\\)") + scritta(150, 520, "Water inlet, steam outlet") + scritta(100, 388, "Fig. 2. The gel after the wash.")
                + scritta(110, 590, "This sentence is inside the box, and it stays.") + scritta(100, 615, "Schematic:") + scritta(72, 700, CORPI[0]), ""],
               [[blocco("text", CORPI[0], 70, 695, 300, 712), blocco("text", "Schematic:", 98, 602, 165, 628), blocco("text", "This sentence is inside the box, and it stays.", 108, 586, 380, 602),
                 PRIMA_META, FIGURA, blocco("text", "Water inlet, steam outlet", 148, 516, 300, 532)],
                [blocco("text", "The image provided is completely blank, with no visible text.", 60, 400, 500, 420)]])}


# due testi vuoti in fondo alla lettura: nel file non si vedono, e la mappa non ne puo' avere piu' di lui
VERI["vuoti"] = ([scritta(72, 700, CORPI[0])], [[blocco("text", CORPI[0], 70, 695, 300, 712), blocco("text", "", 70, 600, 300, 612), blocco("text", "", 70, 580, 300, 592)]])


def grafico(x: int, y: int) -> str:
    """Un grafico di 180 x 100 punti dall'angolo in basso a sinistra: due assi con le tacche, una spezzata, tre barre."""
    return (f"{x} {y} m {x} {y + 100} l S {x} {y} m {x + 180} {y} l S " + "".join(f"{x - 4} {y + 20 * k} m {x} {y + 20 * k} l S " for k in range(1, 5))
            + f"{x + 5} {y + 10} m {x + 40} {y + 50} l {x + 80} {y + 30} l {x + 120} {y + 80} l {x + 175} {y + 90} l S "
            + "".join(f"{x + 20 + 50 * k} {y} 25 {20 + 15 * k} re f " for k in range(3)))


# il nome di un asse, in una figura che arriva al margine e in una che la lettura ha saltato; una scritta con un segno senza codice; una tabella stampata di traverso; e un
# timbro che la pagina ha come immagine, e il PDF non sa dire
IMMAGINE_DI_TIMBRO = blocco("aside_text", "A stamp printed as a picture", 565, 600, 578, 760)
VERI["asse"] = (
    [scritta(30, 200, ASSE, 9, True) + scritta(575, 200, r"A stamp with a sign \003 nobody can read", 9, True) + "50 150 300 300 re S " + scritta(72, 700, CORPI[0]),
     "".join(scritta(30 + 30 * k, 100, f"Row {k} of a table printed on its side, from edge to edge", 9, True) for k in range(17)) + scritta(72, 800, "Table 1"),
     grafico(60, 300) + scritta(42, 305, "Uptake of the gel, g/g", 9, True) + scritta(60, 280, "Figure 2. The uptake of the gel in the bed.") + scritta(72, 700, CORPI[2])],
    [[{"type": "image", "bbox": zona(20, 145, 355, 455), "content": [{"type": "image_body", "bbox": zona(20, 145, 355, 455), "content": ""}]}, blocco("text", CORPI[0], 70, 695, 300, 712), IMMAGINE_DI_TIMBRO],
     [blocco("text", "Table 1", 70, 796, 120, 812)], [IMMAGINE_DI_TIMBRO, blocco("text", CORPI[2], 70, 695, 300, 712), blocco("text", "Figure 2. The uptake of the gel in the bed.", 58, 276, 330, 292)]])


# due pezzi di un paragrafo, il primo finito con un trattino: se era la parola ad andare a capo lo dice il documento
UNITI = {"la parola intera sta altrove": (("the ad-", "sorption of", {"adsorption"}, set()), "the adsorption of"), "ne sta una che comincia come lei oltre il trattino": (("CT to investi-", "gate the gel", {"investigated"}, set()), "CT to investigate the gel"),
         "una che comincia come il solo primo pezzo": (("the low-", "carbon gel", {"lower", "carbon"}, set()), "the low-carbon gel"), "con il trattino sta altrove": (("a multi-", "layered gel", {"multilayers"}, {"multi-layered"}), "a multi-layered gel"),
         "due lettere uguali non bastano": (("a co-", "polymer", {"copolymers"}, set()), "a co-polymer"), "senza trattino": (("the gel", "is wet", set(), set()), "the gel is wet")}
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SPAZI.split("print(")[0] + "print(json.dumps({k: pdf2md.unisci(a, b, set(p), set(c)) for k, (a, b, p, c) in casi.items()}))", str(QUI),
                    json.dumps({k: [*x[:2], *map(sorted, x[2:])] for k, (x, _) in UNITI.items()})], capture_output=True, env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
visti = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1]) if r.returncode == 0 else r.stderr.decode("utf-8", "replace")
esito("fra due pezzi dello stesso paragrafo il trattino di fine riga se ne va se la parola intera, o una che comincia come lei, sta altrove nel documento, e resta se vi sta con il trattino: " + "; ".join(UNITI),
      visti == {k: y for k, (_, y) in UNITI.items()}, visti)


def pezzo(*dove) -> dict:
    return {"type": "chart_body", "bbox": zona(*dove), "content": ""}


def con(tipo: str, *parti) -> dict:
    x = [p["bbox"] for p in parti]
    return {"type": tipo, "bbox": [min(b[0] for b in x), min(b[1] for b in x), max(b[2] for b in x), max(b[3] for b in x)], "content": list(parti)}


FRASI = ["The first line of this page says what the two samples are, and how long they were kept.", "The other column has a drawing of its own, that the reading of this page may have lost."]
SOTTO, SALTATA = "Fig. 3. The two samples after a day.", "Figure 4. The sample after a week."
# sulla prima pagina due pannelli con una legenda in mezzo, che la lettura ha dato come testo, e una didascalia; sotto, un disegno che
# la lettura ha saltato, con la sua didascalia data come testo; sulla seconda un grafico letto a meta', con un paragrafo fra le due parti
VERI["pannelli"] = (
    [scritta(72, 780, FRASI[0], 10) + grafico(100, 620) + grafico(340, 620) + scritta(290, 665, "Salt 20%", 8) + "292 655 20 4 re f " + scritta(100, 575, SOTTO, 10)
     + scritta(72, 540, FRASI[1], 10) + grafico(200, 380) + scritta(200, 345, SALTATA, 10),
     scritta(72, 780, FRASI[0], 10) + grafico(100, 640) + scritta(100, 625, "This paragraph stands between the two halves.", 9) + grafico(100, 516)],
    [[blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 616, 284, 724)), blocco("text", "Salt 20%", 288, 662, 330, 676),
      con("chart", pezzo(336, 618, 524, 722), blocco("chart_caption", SOTTO, 98, 570, 330, 588)),
      blocco("text", FRASI[1], 70, 536, 520, 552), blocco("text", SALTATA, 198, 341, 420, 357)],
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 636, 284, 742)), blocco("text", "This paragraph stands between the two halves.", 98, 621, 320, 634)]])
# un'immagine sola del PDF, di cui la lettura ha visto la meta' e un titolo e una formula che sono dell'immagine; e in fondo un'icona
QUADRI = "".join("ff" if (x // 2 + y // 2) % 2 else "20" for y in range(16) for x in range(16))
IN_LINEA = "q {} 0 0 {} {} {} cm BI /W 16 /H 16 /CS /G /BPC 8 /F /AHx ID " + QUADRI + "> EI Q "
SETTIMA, OTTAVA = "Fig. 7. The surface of the sample.", "(b) Fig. 8. The load, and its six values."
VERI["immagine"] = ([scritta(72, 780, FRASI[0], 10) + IN_LINEA.format(400, 300, 100, 420) + scritta(100, 400, SETTIMA, 10) + scritta(72, 360, "2. Results", 12) + IN_LINEA.format(36, 18, 500, 100)],
                    [[blocco("text", FRASI[0], 70, 776, 520, 792), con("image", {"type": "image_body", "bbox": zona(100, 420, 300, 720), "content": ""}, blocco("image_caption", SETTIMA, 98, 396, 300, 412)),
                      blocco("paragraph_title", "Low load", 320, 690, 400, 710), {"type": "equation", "content": "y = 2 x", "bbox": zona(330, 600, 420, 620)},
                      blocco("paragraph_title", "2. Results", 70, 356, 140, 374)]])
# sulla seconda pagina una tabella porta la didascalia della figura dopo la lettera di un pannello, e una nota breve sta dentro il disegno
VERI["immagine"][0].append(scritta(72, 780, FRASI[0], 10) + grafico(100, 620) + scritta(150, 700, "ns", 8) + scritta(330, 700, "1.5   2.5   3.5", 10) + scritta(330, 680, "4.5   5.5   6.5", 10) + scritta(100, 590, OTTAVA, 10))
VERI["immagine"][1].append([blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 616, 284, 724), blocco("chart_footnote", "ns", 148, 697, 162, 709)),
                            con("table", {"type": "table_body", "bbox": zona(326, 672, 440, 714), "content": "<table><tr><td>1.5</td><td>2.5</td><td>3.5</td></tr><tr><td>4.5</td><td>5.5</td><td>6.5</td></tr></table>"},
                                blocco("table_caption", OTTAVA, 98, 586, 400, 602))])
# sulla terza un'immagine del PDF porta un grafico e una tabella, ognuno con la sua lettera, e la didascalia di tutti e due sta con la tabella
DECIMA = "Fig. 10. The load, and its two values in a table."
VERI["immagine"][0].append(scritta(72, 780, FRASI[0], 10) + IN_LINEA.format(400, 300, 100, 420) + scritta(100, 400, DECIMA, 10))
VERI["immagine"][1].append([blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(104, 424, 280, 696), blocco("chart_caption", "A", 104, 700, 114, 714)),
                            con("table", blocco("table_caption", "B", 300, 700, 310, 714), {"type": "table_body", "bbox": zona(300, 440, 480, 690), "content": "<table><tr><td>1.5</td><td>2.5</td></tr></table>"},
                                blocco("table_caption", DECIMA, 98, 396, 330, 412))])
# un libro: un'illustrazione di tinte chiare con pochi pezzi scuri, che la lettura ha preso per il titolo «H»; e due figure affiancate, che si
# toccano, con le loro didascalie sotto la seconda, e una figura con la didascalia di fianco e una riga del testo sotto, data come didascalia
ILLUSTRAZIONE = "0.95 0.97 0.92 rg 60 100 400 300 re f " + "".join(f"0.2 0.3 0.5 rg {x} {y} m {x + 90} {y + 30} l {x + 70} {y + 90} l {x + 10} {y + 70} l f " for x, y in ((80, 260), (240, 150), (360, 290))) + "0 g "
RIGA, GRASSETTO, IN_MEZZO = "From this rule, we also see", "The curves compared with the measured results", "This line of the page stands right under the drawing."
VERI["libro"] = ([scritta(72, 780, FRASI[0], 10) + scritta(72, 766, FRASI[1], 10) + ILLUSTRAZIONE,
                  scritta(72, 780, FRASI[0], 10) + scritta(72, 766, FRASI[1], 10) + grafico(100, 620) + grafico(288, 620) + scritta(120, 600, "Fig.1 The plant", 10) + scritta(320, 600, "Fig.2 The axes", 10)
                  + grafico(100, 400) + scritta(300, 420, "Fig. 3. The two disks.", 10) + scritta(100, 380, RIGA, 10)
                  + scritta(72, 340, GRASSETTO, 10).replace("/F1", "/F2") + grafico(200, 220) + scritta(200, 200, "Fig. 4. The two curves.", 10),
                  scritta(72, 780, FRASI[0], 10) + scritta(72, 766, FRASI[1], 10) + grafico(100, 620) + grafico(288, 620) + scritta(100, 606, IN_MEZZO, 10) + scritta(100, 588, "Load of the bed", 14)
                  + scritta(100, 560, "Fig. 5. The two loads.", 10)],
                 [[blocco("text", " ".join(FRASI), 70, 762, 520, 792), blocco("paragraph_title", "H", 62, 102, 458, 398)],
                  [blocco("text", " ".join(FRASI), 70, 762, 520, 792), con("chart", pezzo(96, 618, 281, 722)), con("chart", pezzo(285, 618, 466, 722), blocco("chart_caption", "Fig.1 The plant", 118, 596, 195, 612),
                                                                                                          blocco("chart_caption", "Fig.2 The axes", 318, 596, 395, 612)),
                   con("chart", pezzo(96, 398, 281, 502), blocco("chart_caption", "Fig. 3. The two disks.", 298, 416, 410, 432), blocco("chart_caption", RIGA, 98, 376, 240, 392)),
                   blocco("text", GRASSETTO, 70, 336, 320, 352), con("chart", pezzo(204, 222, 381, 322), blocco("chart_caption", "Fig. 4. The two curves.", 198, 196, 320, 212))],
                  # sulla terza il nome dell'asse sta sotto una riga del testo, e l'immagine non lo puo' prendere
                  [blocco("text", " ".join(FRASI), 70, 762, 520, 792), con("chart", pezzo(96, 618, 281, 722), blocco("chart_caption", "Load of the bed", 98, 584, 205, 602)), blocco("text", IN_MEZZO, 98, 603, 330, 615),
                   con("chart", pezzo(285, 618, 466, 722), blocco("chart_caption", "Fig. 5. The two loads.", 98, 556, 210, 572))]])
# una tabella con un disegno in ogni cella, che la lettura ha preso per una nota: nel testo ne resta una riga; e un'etichetta di due righe sopra
# un disegno, che la lettura ha dato come due testi, con il bordo che passa in mezzo
CELLE = "Slab. Rod. Shell. Ball."
VERI["nota"] = ([scritta(72, 780, FRASI[0], 10) + "".join(scritta(x, y, c, 10) for (x, y), c in zip(((80, 400), (330, 400), (80, 250), (330, 250)), CELLE.split()))
                 + "".join(f"0.3 g {x + 9 * k} {y} m {x + 9 * k + 8} {y + 60} l {x + 9 * k + 3} {y + 30} l f " for x in (160, 420) for y in (330, 180) for k in range(10)) + "0 g "
                 + scritta(100, 722, "Incident", 9) + scritta(100, 711, "radiation", 9) + grafico(100, 600) + scritta(100, 580, "Fig. 6. The incident heat.", 10)],
                [[blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", "Incident", 98, 719, 140, 732), blocco("text", "radiation", 98, 708, 145, 721),
                  con("chart", pezzo(94, 598, 284, 716), blocco("chart_caption", "Fig. 6. The incident heat.", 98, 576, 220, 592)), blocco("page_footnote", CELLE, 60, 150, 540, 420)]])
# una figura fatta di lettere e graffe, che la lettura ha preso per una formula; nella pagina dopo il seguito della sua didascalia, e un'altra
# didascalia, che la sua figura non ce l'ha. Poi un pezzo con due didascalie, che il testo cita, e la figura dopo
LATEX, UNDICESIMA = "\\begin{array}{l} ACGT \\\\ TGCA \\end{array}", "Figure 1. The two sequences, one over the other."
VERI["formula"] = ([scritta(72, 780, FRASI[0], 10) + scritta(150, 700, "A C G T A C G T A C G T", 14) + scritta(150, 660, "T G C A T G C A T G C A", 14) + "140 650 m 130 670 130 700 140 720 c S " + scritta(100, 620, UNDICESIMA, 10)
                    + scritta(72, 560, "y = 2 x", 12) + scritta(500, 560, "\\(1\\)", 12),
                    scritta(72, 780, FRASI[0], 10) + scritta(72, 740, "Figure 1. Continued", 10) + scritta(72, 700, "Figure 2. The wash, after a day.", 10)],
                   [[blocco("text", FRASI[0], 70, 776, 520, 792), {"type": "equation", "content": LATEX, "bbox": zona(128, 645, 420, 722)}, blocco("text", UNDICESIMA, 98, 616, 400, 632),
                     {"type": "equation", "content": "y = 2 x \\tag{1}", "bbox": zona(70, 550, 520, 580)}],
                    [blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", "Figure 1. Continued", 70, 736, 200, 752), blocco("text", "Figure 2. The wash, after a day.", 70, 696, 300, 712)]])
VERI["nomi"] = ([scritta(72, 780, FRASI[0], 10) + grafico(200, 620) + scritta(120, 596, "Fig.1 The plant", 10) + scritta(320, 596, "Fig.2 The axes", 10) + scritta(72, 560, "The axes are in Fig. 2 and in Fig. 3.", 10),
                 scritta(72, 780, FRASI[1], 10) + grafico(200, 620) + scritta(200, 596, "Fig. 3. The salt.", 10),
                 scritta(72, 780, "The other loads are in Figure 6S.1, in Figure 6S.2 and in Table 6S.1.", 10) + grafico(200, 620) + scritta(200, 596, "Figure 6S.1 The gel.", 10) + grafico(200, 440)
                 + scritta(200, 416, "Figure 6S.2 The salt.", 10) + scritta(72, 380, "Table 6S.1 The two loads", 10) + scritta(72, 340, "3.5   4.5", 10)],
                [[blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(194, 616, 384, 724), blocco("chart_caption", "Fig.1 The plant", 118, 592, 195, 608), blocco("chart_caption", "Fig.2 The axes", 318, 592, 395, 608)),
                  blocco("text", "The axes are in Fig. 2 and in Fig. 3.", 70, 556, 260, 572)],
                 [blocco("text", FRASI[1], 70, 776, 520, 792), con("chart", pezzo(194, 616, 384, 724), blocco("chart_caption", "Fig. 3. The salt.", 198, 592, 290, 608))],
                 [blocco("text", "The other loads are in Figure 6S.1, in Figure 6S.2 and in Table 6S.1.", 70, 776, 520, 792), con("chart", pezzo(194, 616, 384, 724), blocco("chart_caption", "Figure 6S.1 The gel.", 198, 592, 310, 608)),
                  con("chart", pezzo(194, 436, 384, 544), blocco("chart_caption", "Figure 6S.2 The salt.", 198, 412, 310, 428)),
                  con("table", blocco("table_caption", "Table 6S.1 The two loads", 70, 376, 220, 392), {"type": "table_body", "bbox": zona(68, 334, 200, 354), "content": "<table><tr><td>3.5</td><td>4.5</td></tr></table>"})]])
# una tabella con uno schema in una cella e una fotografia in un'altra, che scritta come testo non li mostra; e una con soli filetti
SCHEMA = "240 660 m 260 690 l 280 660 l h S " + IN_LINEA.format(60, 40, 230, 606)
VERI["celle"] = ([scritta(72, 780, FRASI[0], 10) + scritta(72, 720, "Table 4.1 The two shapes", 10) + scritta(72, 670, "Wedge", 10) + scritta(72, 620, "Roof", 10) + scritta(400, 670, "1.5", 10) + scritta(400, 620, "2.5", 10) + SCHEMA
                  + "60 700 460 0.8 re f 60 600 460 0.8 re f " + scritta(72, 540, "Table 4.2 The two loads", 10) + scritta(72, 500, "3.5   4.5", 10) + "60 520 460 0.8 re f 60 490 460 0.8 re f "],
                 [[blocco("text", FRASI[0], 70, 776, 520, 792), con("table", blocco("table_caption", "Table 4.1 The two shapes", 70, 716, 220, 732), {"type": "table_body", "bbox": zona(60, 598, 520, 702), "content":
                   "<table><tr><td>Wedge</td><td></td><td>1.5</td></tr><tr><td>Roof</td><td></td><td>2.5</td></tr></table>"}),
                   con("table", blocco("table_caption", "Table 4.2 The two loads", 70, 536, 220, 552), {"type": "table_body", "bbox": zona(60, 488, 520, 522), "content": "<table><tr><td>3.5</td><td>4.5</td></tr></table>"})]])
# un grafico con il nome dell'asse scritto di traverso, dentro la zona che la lettura gli da'
VERI["assi"] = ([scritta(72, 780, FRASI[0], 10) + scritta(72, 766, FRASI[1], 10) + grafico(100, 600) + scritta(92, 630, "Load \\(N\\)", 8, True) + scritta(100, 570, "Fig. 1. The load with time.", 10)],
                [[blocco("text", " ".join(FRASI), 70, 762, 520, 792), con("chart", pezzo(82, 596, 284, 704), blocco("chart_caption", "Fig. 1. The load with time.", 98, 566, 230, 582))]])
# due esercizi che la lettura ha dato come didascalie dello stesso disegno, uno sopra e uno sotto; e due pannelli con la loro etichetta, e un
# capoverso attaccato al secondo
ESERCIZI = ["4.54 A heater keeps a wide plate warm on both of its sides.", "4.55 A small box has two walls that are kept at the same heat."]
DOMANDA = "Answer the following questions for each case, and say why."
VERI["esercizi"] = ([scritta(72, 780, FRASI[0], 10) + scritta(72, 766, FRASI[1], 10) + scritta(100, 740, ESERCIZI[0], 10) + grafico(120, 610) + scritta(100, 580, ESERCIZI[1], 10)
                     + grafico(80, 420) + grafico(300, 420) + scritta(150, 408, "Case 1", 8) + scritta(370, 408, "Case 2", 8) + scritta(370, 398, "Wet gel", 7) + scritta(80, 380, DOMANDA, 10)],
                    [[blocco("text", " ".join(FRASI), 70, 762, 520, 792), con("image", blocco("image_caption", ESERCIZI[0], 98, 736, 400, 752), dict(pezzo(116, 608, 304, 712), type="image_body"), blocco("image_caption", ESERCIZI[1], 98, 576, 400, 592)),
                      con("chart", pezzo(76, 418, 264, 522), blocco("chart_caption", "Case 1", 148, 405, 176, 417)),
                      con("chart", pezzo(296, 418, 484, 522), blocco("chart_caption", "Case 2", 368, 405, 396, 417), blocco("chart_caption", "Wet gel", 368, 395, 396, 404), blocco("chart_caption", DOMANDA, 78, 376, 360, 392))]])
# due pagine che finiscono con un'immagine, e la didascalia sta nella pagina dopo: data come testo, o attaccata a una tabella; e una didascalia
# lontana da due immagini, che non si sa di quale sia
VERI["voltata"] = ([scritta(72, 780, FRASI[0], 10) + grafico(200, 120), scritta(72, 770, "Fig. 1. The uptake with time.", 10) + scritta(72, 740, FRASI[1], 10) + scritta(150, 700, "\\(a\\)", 10) + grafico(200, 590) + scritta(150, 560, "\\(b\\)", 10) + grafico(200, 450),
                    scritta(72, 770, "Fig. 2 The dynamic uptake.", 10) + scritta(72, 750, "Table 1 The two loads", 10) + scritta(72, 720, "1.5   2.5", 10) + scritta(72, 680, FRASI[0], 10) + grafico(200, 540) + scritta(200, 480, "Fig. 3. The salt.", 10) + grafico(200, 300)],
                   [[blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(194, 116, 384, 224))],
                    [blocco("text", "Fig. 1. The uptake with time.", 70, 766, 220, 782), blocco("text", FRASI[1], 70, 736, 520, 752), con("chart", blocco("chart_caption", "(a)", 148, 696, 166, 712), pezzo(194, 586, 384, 694)),
                     con("chart", blocco("chart_caption", "(b)", 148, 556, 166, 572), pezzo(194, 446, 384, 554))],
                    [con("table", blocco("table_caption", "Fig. 2 The dynamic uptake.", 70, 766, 220, 782), blocco("table_caption", "Table 1 The two loads", 70, 746, 200, 762),
                         {"type": "table_body", "bbox": zona(70, 712, 200, 734), "content": "<table><tr><td>1.5</td><td>2.5</td></tr></table>"}), blocco("text", FRASI[0], 70, 676, 520, 692),
                     con("chart", pezzo(194, 536, 384, 644)), blocco("text", "Fig. 3. The salt.", 198, 476, 290, 492), con("chart", pezzo(194, 296, 384, 404))]])
# due figure con il loro nome, e didascalie senza immagine: il numero ha una lettera, o e' romano, o e' di un'altra serie; la figura 1, che il testo cita, manca, e «Extended Data Fig. 7» non e' la figura 7
def sola(testo: str) -> tuple[str, list[dict]]:
    return scritta(72, 780, FRASI[0], 10) + scritta(72, 700, testo, 10) + scritta(72, 640, FRASI[1], 10), [blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", testo, 70, 696, 300, 712), blocco("text", FRASI[1], 70, 636, 520, 652)]
def con_la_figura(testo: str, didascalia: str) -> tuple[str, list[dict]]:
    return scritta(72, 780, testo, 10) + grafico(200, 620) + scritta(200, 596, didascalia, 10), [blocco("text", testo, 70, 776, 520, 792), con("chart", pezzo(194, 616, 384, 724), blocco("chart_caption", didascalia, 198, 592, 330, 608))]
VERI["serie"] = tuple(map(list, zip(con_la_figura("The three samples are in Fig. 1, in Fig. 2 and in Fig. 3.", "Fig. 2. The gel."), con_la_figura("The plant is in Extended Data Fig. 7, and its two beds are in Scheme 1.", "Fig. 3. The salt."),
                                    *map(sola, ("Figure S3. The gel after a day.", "Figure IV. The salt after a day.", "Fig. 4a. The wash after a day.", "Scheme 1. The plant and its bed.", "Extended Data Fig. 1. The plant.")))))
# didascalie che la lettura ha dato alla cosa sbagliata: il nome in una riga sua, persa; il nome attaccato a una tabella; una data come il seguito di un
# paragrafo, che invece continua nella pagina dopo; e una di fianco a due pannelli che si toccano, attaccata a una tabella con la lettera del primo
APERTO, SEGUITO_ = "The walls of the beads are made with a gel, and they may hold salts or", "clays that were washed for a day, and then dried in the air."
UNA_TABELLA = {"type": "table_body", "content": "<table><tr><td>3.5</td><td>4.5</td></tr></table>"}
VERI["spostate"] = (
    [scritta(72, 780, FRASI[0], 10) + grafico(100, 620) + scritta(100, 602, "FIGURE 1", 7) + scritta(100, 592, "The uptake of the gel with time.", 8),
     scritta(72, 780, "Table 1 The two loads", 10) + scritta(72, 750, "3.5   4.5", 10) + grafico(100, 560) + scritta(100, 542, "FIGURE 2", 7) + scritta(100, 532, "The heat of the bed with time.", 8) + scritta(72, 480, FRASI[1], 10),
     scritta(72, 780, FRASI[0], 10) + scritta(72, 740, APERTO, 10) + grafico(100, 560) + scritta(100, 540, "Figure 3 The salt after a day.", 10),
     scritta(72, 780, SEGUITO_, 10) + scritta(72, 740, FRASI[1], 10),
     scritta(72, 790, "Table 2 The two salts", 10) + scritta(72, 760, "3.5   4.5", 10) + scritta(72, 730, "Fig. 4 The clay", 9) + grafico(200, 640) + grafico(384, 640) + scritta(290, 622, "a\\)", 9) + scritta(72, 560, FRASI[0], 10),
     # e una che la lettura attacca alla tabella di sotto, con il suo disegno letto per primo
     scritta(72, 780, FRASI[1], 10) + grafico(100, 640) + scritta(100, 622, "Fig. 5 The gel of the beads.", 10) + grafico(100, 480) + scritta(100, 462, "Fig. 6 The two heats.", 10) + scritta(100, 430, "Table 3 The two heats", 10) + scritta(100, 400, "3.5   4.5", 10)],
    [[blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 616, 284, 724), blocco("chart_caption", "The uptake of the gel with time.", 98, 588, 230, 600))],
     [con("table", blocco("table_caption", "Table 1 The two loads", 70, 776, 180, 792), dict(UNA_TABELLA, bbox=zona(70, 744, 200, 764)), blocco("table_caption", "FIGURE 2", 98, 540, 136, 549)),
      con("chart", pezzo(94, 556, 284, 664), blocco("chart_caption", "The heat of the bed with time.", 98, 528, 230, 540)), blocco("text", FRASI[1], 70, 476, 520, 492)],
     [blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", APERTO, 70, 736, 520, 752), con("chart", pezzo(94, 556, 284, 664)), dict(blocco("text", "Figure 3 The salt after a day.", 98, 536, 260, 552), continues_prev=True)],
     [blocco("text", SEGUITO_, 70, 776, 520, 792), blocco("text", FRASI[1], 70, 736, 520, 752)],
     [con("table", blocco("table_caption", "Table 2 The two salts", 70, 786, 180, 802), dict(UNA_TABELLA, bbox=zona(70, 754, 200, 774)), blocco("table_caption", "Fig. 4 The clay", 70, 726, 140, 741), blocco("table_caption", "a)", 288, 618, 300, 632)),
      con("chart", pezzo(194, 636, 379, 744)), con("chart", pezzo(380, 636, 568, 744)), blocco("text", FRASI[0], 70, 556, 520, 572)],
     [con("chart", pezzo(94, 476, 284, 584)), blocco("text", FRASI[1], 70, 776, 520, 792), con("chart", pezzo(94, 636, 284, 744), blocco("chart_caption", "Fig. 5 The gel of the beads.", 98, 618, 260, 634)),
      con("table", blocco("table_caption", "Fig. 6 The two heats.", 98, 458, 230, 474), blocco("table_caption", "Table 3 The two heats", 98, 426, 230, 442), dict(UNA_TABELLA, bbox=zona(98, 394, 200, 414)))]])
# due figure di una colonna l'una, lette riga per riga: il primo pannello della Fig. 1 viene prima della Fig. 2, che gli sta accanto; un nome stampato a lettere larghe, che la
# lettura da' staccate, come quello di una tabella; il titolo del primo di tre disegni, dato a se' e letto prima di tutto; e una scritta che comincia con un nome che il programma non
# conosce, in quel documento, dove le figure hanno il loro, e in uno dove e' il nome di tutte
LARGO, SCONOSCIUTA = "BT /F1 8 Tf 1.3 Tc 1 0 0 1 100 {} Tm ({}) Tj 0 Tc ( {}) Tj ET ", "Grafico 5. Il gel dopo il lavaggio del campione."
VERI["affiancate"] = (
    [grafico(70, 680) + scritta(58, 776, "a", 9) + grafico(330, 680) + scritta(362, 662, "Fig. 2. The uptake and the air.", 8) + grafico(70, 540) + scritta(58, 636, "b", 9)
     + scritta(66, 522, "Fig. 1. The uptake: a\\) hot water; b\\) cold water.", 8) + scritta(72, 460, FRASI[0], 10) + scritta(72, 446, FRASI[1], 10),
     scritta(72, 780, FRASI[0], 10) + grafico(100, 620) + LARGO.format(602, "FIGURE 3", "The heat of the bed with time.") + LARGO.format(540, "TABLE 1", "The two loads") + scritta(100, 510, "3.5   4.5", 10) + scritta(72, 460, FRASI[1], 10),
     scritta(72, 780, FRASI[0], 10) + "".join(grafico(100, y) + scritta(150, y + 104, x, 7) for y, x in ((620, "Plane wall"), (490, "Round wall"), (360, "Thick wall"))) + scritta(100, 340, "Fig. 4. The three walls of the test.", 8) + scritta(72, 300, FRASI[1], 10),
     scritta(72, 780, FRASI[0], 10) + grafico(100, 620) + scritta(100, 602, SCONOSCIUTA, 8) + scritta(72, 560, FRASI[1], 10)],
    [[con("chart", blocco("chart_caption", "a", 56, 774, 66, 786), pezzo(64, 676, 254, 784)), con("chart", pezzo(324, 676, 514, 784), blocco("chart_caption", "Fig. 2. The uptake and the air.", 360, 658, 480, 671)),
      con("chart", blocco("chart_caption", "b", 56, 634, 66, 646), pezzo(64, 536, 254, 644), blocco("chart_caption", "Fig. 1. The uptake: a) hot water; b) cold water.", 64, 518, 240, 531)), blocco("text", " ".join(FRASI), 70, 442, 520, 472)],
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 616, 284, 724), blocco("chart_caption", "F I G U R E 3 The heat of the bed with time.", 98, 598, 270, 611)),
      con("table", blocco("table_caption", "T A B L E 1 The two loads", 98, 536, 200, 549), dict(UNA_TABELLA, bbox=zona(98, 504, 200, 524))), blocco("text", FRASI[1], 70, 456, 520, 472)],
     [blocco("text", "Plane wall", 148, 722, 186, 733), blocco("text", FRASI[0], 70, 776, 520, 792), con("image", dict(pezzo(94, 356, 284, 722), type="image_body"), blocco("image_caption", "Fig. 4. The three walls of the test.", 98, 336, 236, 349)), blocco("text", FRASI[1], 70, 296, 520, 312)],
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 616, 284, 724), blocco("chart_caption", SCONOSCIUTA, 98, 598, 290, 611)), blocco("text", FRASI[1], 70, 556, 520, 572)]])
VERI["altro nome"] = tuple(x[3:] for x in VERI["affiancate"])
# un capoverso stretto accanto a un disegno, che sotto torna largo, e la lettura lo divide con in mezzo altro; una didascalia fra due disegni, che la lettura attacca a quello di sotto, la cui
# didascalia apre la pagina dopo; e una figura che nel PDF e' un'immagine sola, con in testa due titoli che nel PDF non hanno caratteri: la lettura ne da' uno, in una zona che sporge
BIOGRAFIA, FINE_ = ["Ada Neri is a chemist at the", "University of Beads. She works", "on light and on gels, to investi-"], "gate the salts that the beads can hold."
STRETTI, LARGHI = ["The beads take water from the", "air at night, and they are soft", "and they keep all the salt that"], ["was put in them, even when the air is as wet as it can be, and the bed", "is full of water. This is what the paper says of them."]
TITOLATA = "".join("00" if y in (2, 3) and x % 5 or 12 <= y <= 60 and (x in (10, 11, 90, 91) or y in (12, 13, 59, 60)) else "ff" for y in range(64) for x in range(100))
VERI["intorno"] = (
    [scritta(72, 780, FRASI[0], 10) + "".join(scritta(72, 700 - 12 * k, x, 10) for k, x in enumerate(STRETTI)) + grafico(260, 672).replace("100 l", "38 l") + "".join(scritta(72, 664 - 12 * k, x, 10) for k, x in enumerate(LARGHI)) + scritta(400, 727, "Supporting Information", 10) + scritta(72, 600, FRASI[1], 10),
     scritta(72, 780, FRASI[0], 10) + grafico(80, 640) + grafico(300, 640) + scritta(72, 610, "Figure 3. The two heats of the bed, at the start and after a day.", 10) + grafico(200, 480),
     scritta(72, 780, "Figure 4. The uptake of the bed.", 10) + scritta(72, 740, FRASI[0], 10) + scritta(72, 720, FRASI[1], 10) + "q 400 0 0 256 90 400 cm BI /W 100 /H 64 /CS /G /BPC 8 /F /AHx ID " + TITOLATA + "> EI Q " + scritta(90, 380, "Figure 5. The upper skin.", 10),
     scritta(72, 780, FRASI[0], 10) + "72 640 100 72 re f " + "".join(scritta(190, 700 - 12 * k, x, 10) for k, x in enumerate(BIOGRAFIA)) + scritta(72, 628, FINE_, 10) + scritta(72, 580, FRASI[1], 10)],
    [[blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", " ".join(STRETTI), 70, 672, 236, 712), blocco("text", "Supporting Information", 400, 724, 520, 736), con("chart", pezzo(254, 674, 444, 712)),
      blocco("text", " ".join(LARGHI), 70, 648, 450, 675), blocco("text", FRASI[1], 70, 596, 520, 612)],
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(74, 636, 264, 744)), con("chart", pezzo(294, 636, 484, 744)),
      con("chart", blocco("chart_caption", "Figure 3. The two heats of the bed, at the start and after a day.", 70, 606, 400, 622), pezzo(194, 476, 384, 584))],
     [blocco("text", "Figure 4. The uptake of the bed.", 70, 776, 230, 792), blocco("text", " ".join(FRASI), 70, 716, 520, 752), blocco("paragraph_title", "a The upper skin of the gel", 92, 640, 300, 659),
      con("image", dict(pezzo(130, 416, 456, 610), type="image_body"), blocco("image_caption", "Figure 5. The upper skin.", 88, 376, 210, 392))],
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("image", dict(pezzo(72, 640, 172, 712), type="image_body"), blocco("image_footnote", FINE_, 70, 624, 290, 640)), blocco("text", " ".join(BIOGRAFIA), 188, 641, 345, 713), blocco("text", FRASI[1], 70, 576, 520, 592)]])
# la didascalia di fianco al disegno, e sotto tutti e due il testo, che continua la pagina prima: la lettura lo da' come il suo seguito, o la da' come testo; un capoverso che gira intorno a due
# disegni di fila; e due testi uno sotto l'altro, che possono essere due capoversi
MEZZA, RESTO_ = "The bed takes the water from the air at night, and the gel is then as soft as the", "water that it holds, which goes away when the sun comes in."
NOTA_, ANCORA = ["Figure 1. The bed at the start", "and at the end of the day, with", "the salt that it holds."], "This is a new line of the page, and it says no more than the others do"
TRE_PEZZI = [["The gel takes water from the air at", "night, and it stays soft for as long", "as the bed is kept in the shade and"],
             ["the door is closed; when the sun comes in, the beads lose a", "part of the water and they shrink a little at a time, until", "the salt that they carry comes out and it covers the outer"], ["shell of each bead with a thin white layer, which then keeps the rest of the water in."]]
CHIAVI, CAPO = ["Keywords: gel, water, salt, beads", "bed, sun, night, uptake, release", "heat of the bed, load of the bed"], ["Water is scarce in many places of the world, and the air holds a lot", "of it. This is why the gel of the paper is of use."]
VERI["di fianco"] = (
    [scritta(72, 780, FRASI[0], 10) + scritta(72, 740, MEZZA, 10),
     grafico(80, 690) + "".join(scritta(290, 730 - 12 * k, x, 8) for k, x in enumerate(NOTA_)) + scritta(72, 664, RESTO_, 10) + scritta(72, 640, FRASI[1], 10) + scritta(72, 600, MEZZA, 10),
     grafico(300, 690).replace("100 l", "38 l") + "".join(scritta(72, 730 - 12 * k, x.replace("Figure 1", "Figure 2"), 10) for k, x in enumerate(NOTA_)) + scritta(72, 676, RESTO_, 10) + scritta(72, 640, FRASI[1], 10),
     "".join(scritta(72, y - 14 * k, x, 10) for y, righe_ in zip((695, 647, 601), TRE_PEZZI) for k, x in enumerate(righe_)) + "330 660 190 46 re f 460 614 60 42 re f " + scritta(72, 560, FRASI[0], 10) + scritta(72, 540, FRASI[1], 10),
     scritta(72, 780, FRASI[0], 10) + grafico(260, 672).replace("100 l", "38 l") + "".join(scritta(72, 700 - 12 * k, x, 10) for k, x in enumerate(CHIAVI)) + "".join(scritta(72, 664 - 12 * k, x, 10) for k, x in enumerate(CAPO)) + scritta(72, 600, FRASI[1], 10)],
    [[blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", MEZZA, 70, 736, 520, 752)],
     [con("chart", pezzo(74, 688, 264, 794), blocco("chart_caption", " ".join(NOTA_), 288, 702, 410, 740), blocco("chart_caption", RESTO_, 70, 660, 520, 676)), blocco("text", FRASI[1], 70, 636, 520, 652), blocco("text", MEZZA, 70, 596, 520, 612)],
     [blocco("text", " ".join(NOTA_).replace("Figure 1", "Figure 2"), 70, 690, 290, 742), con("chart", pezzo(296, 688, 484, 732)), dict(blocco("text", RESTO_, 70, 672, 520, 688), continues_prev=True), blocco("text", FRASI[1], 70, 636, 520, 652)],
     [blocco("text", " ".join(TRE_PEZZI[0]), 70, 662, 322, 706), con("image", dict(pezzo(330, 660, 520, 706), type="image_body")), blocco("text", " ".join(TRE_PEZZI[1]), 70, 615, 440, 660), con("image", dict(pezzo(460, 614, 520, 656), type="image_body")),
      blocco("text", " ".join(TRE_PEZZI[2]), 70, 597, 560, 613), blocco("text", " ".join(FRASI), 70, 536, 520, 572)],
     [blocco("text", FRASI[0], 70, 776, 520, 792), blocco("text", " ".join(CHIAVI), 70, 672, 236, 712), con("chart", pezzo(254, 674, 444, 712)), blocco("text", " ".join(CAPO), 70, 648, 450, 675), blocco("text", FRASI[1], 70, 596, 520, 612)]])
# la prima pagina di un articolo, con il riassunto largo a sinistra e, accanto, la cima della colonna destra, che la lettura da' con lui; sulla seconda la stessa, ma la cima puo' essere un capoverso nuovo
RIASSUNTO, FONDO_ = ["The abstract of the paper says what the gel does", "with the water of the air, day after day, in the sun."], ["Water is a good that many places of the", "world do not have, and the gel is a way"]
CIMA, SOTTO_, SEGUE_ = ["to give it to the people", "who live there."], ["The first beds are made", "of salt, and they show a"], ["good uptake when the air is wet, but they", "do not keep it for long, and they leak."]
def prima_pagina(cima: list[str]) -> tuple[str, list[dict]]:
    pezzi_ = ((RIASSUNTO, 72, 700, 300), (cima, 380, 700, 520), (SOTTO_, 380, 676, 520), (["1. Introduction"], 72, 650, 150), (FONDO_, 72, 630, 290), (SEGUE_, 310, 652, 520))
    return ("".join(scritta(x, y - 12 * k, r, 10) for righe_, x, y, _ in pezzi_ for k, r in enumerate(righe_)),
            [dict(blocco("paragraph_title" if len(righe_) == 1 else "text", " ".join(righe_), x - 2, y - 12 * len(righe_) + 8, a, y + 9), **({"continues_prev": True} if righe_ is SEGUE_ else {})) for righe_, x, y, a in pezzi_])


VERI["prima pagina"] = tuple(map(list, zip(prima_pagina(CIMA), prima_pagina(["The people who live there", "need it every day."]))))
# di chi e' un testo che, dice la lettura, continua: di una frase che comincia con il nome della tabella, o della figura, che sta piu' giu'; di una didascalia data come testo, che finisce con una parola
# che ne vuole un'altra, se il capoverso prima di lei e' finito. Dove non e' certo, perche' sono a meta' tutti e due, o perche' il nome che chiude la frase sta sopra la sua tabella, il testo va con il
# capoverso, o resta una didascalia, e un punto lo dice. E la didascalia di una tabella con una lettera nel numero, finita sotto una figura
INTERA, A_META = "The gel was dried for a day before the test, and it was then put in the bed.", "The gel was dried for a day before the test, and the bed was then"
CHI = {"frase della tabella": ("Table 1 shows the loads of the bed in the sun, and the", "uptake of the gel is the same in all of the beds of the plant."),
       "didascalia a meta'": ("Fig. 1. The uptake of the gel in the first bed, at a load of", "two grams per gram, and in the second bed, at five."),
       "del capoverso": ("Fig. 2. The uptake of the gel in the first bed, at a load of", "kept in the shade for as long as the door was open."),
       "frase della figura": ("The bed is kept in the shade for the whole day, as shown in", "Fig. 3. The gel is then soft, and it takes the water of the air."),
       "frase della tabella con la sua": ("The bed is kept in the shade for the whole night, as shown in", "Table 2. The gel is then dry, and it gives the water back."),
       "sembra una frase": ("The bed is kept in the shade for the whole night, while", "Table 3 sera of the patients of the day."),
       "frase, e non si sa": ("The bed is kept in the shade for the whole week, while", "Table 4 shows the loads of the day.")}


def in_due(capoverso: str, didascalia: str, seguito: str, suo: int) -> tuple[str, list[dict]]:
    """Un capoverso, sotto un disegno con la didascalia data come testo, e in testa all'altra colonna cio' che la lettura dice che continua."""
    return (scritta(60, 780, capoverso[:44], 10) + scritta(60, 766, capoverso[44:], 10) + grafico(70, 640) + scritta(60, 616, didascalia[:52], 8) + scritta(60, 606, didascalia[52:], 8) + scritta(320, 780, seguito, suo) + scritta(320, 740, FRASI[0][:44], 10),
            [blocco("text", capoverso, 58, 762, 290, 792), con("chart", pezzo(64, 636, 254, 744)), blocco("text", didascalia, 58, 602, 290, 626), dict(blocco("text", seguito, 318, 776, 560, 792), continues_prev=True), blocco("text", FRASI[0][:44], 318, 736, 560, 752)])


def con_un_rimando(prima: str, dopo: str, cosa: str) -> tuple[str, list[dict]]:
    """Una frase a cavallo di due colonne, che nella seconda comincia con il nome di cio' che ha sotto, con la sua didascalia."""
    sua = re.match(r"\w+\.? \d", dopo)[0] + ". The two samples of the test."
    sotto = con("chart", pezzo(324, 616, 514, 724), blocco("chart_caption", sua, 318, 597, 480, 609)) if cosa == "chart" else con("table", blocco("table_caption", sua, 318, 748, 480, 760), dict(UNA_TABELLA, bbox=zona(318, 720, 400, 740)))
    return (scritta(60, 700, FRASI[0][:44], 10) + scritta(60, 620, prima, 8) + scritta(320, 780, dopo, 8) + (grafico(330, 620) + scritta(320, 600, sua, 8) if cosa == "chart" else scritta(320, 751, sua, 8) + scritta(320, 725, "3.5   4.5", 8)) + scritta(320, 560, FRASI[1][:44], 10),
            [blocco("text", FRASI[0][:44], 58, 696, 290, 712), blocco("text", prima, 58, 617, 290, 629), dict(blocco("text", dopo, 318, 777, 560, 789), continues_prev=True), sotto, blocco("text", FRASI[1][:44], 318, 556, 560, 572)])


VERI["chi continua"] = tuple(map(list, zip(
    (scritta(60, 780, INTERA[:44], 10) + scritta(60, 766, INTERA[44:], 10) + scritta(60, 740, "Table 1. The two loads", 10) + scritta(60, 715, "3.5   4.5", 10) + scritta(60, 690, CHI["frase della tabella"][0], 8) + scritta(320, 780, CHI["frase della tabella"][1], 8),
     [blocco("text", INTERA, 58, 762, 290, 792), con("table", blocco("table_caption", "Table 1. The two loads", 58, 736, 190, 752), dict(UNA_TABELLA, bbox=zona(58, 710, 200, 730))), blocco("text", CHI["frase della tabella"][0], 58, 687, 290, 700),
      dict(blocco("text", CHI["frase della tabella"][1], 318, 777, 560, 789), continues_prev=True)]),
    in_due(INTERA, *CHI["didascalia a meta'"], 8), in_due(A_META, *CHI["del capoverso"], 10), con_un_rimando(*CHI["frase della figura"], "chart"), con_un_rimando(*CHI["frase della tabella con la sua"], "table"),
    (scritta(72, 780, FRASI[0], 10) + grafico(100, 640) + scritta(100, 620, "Fig. 4. The gel of the bed.", 9) + scritta(100, 600, "Table S1. The two loads", 9) + scritta(100, 580, "3.5   4.5", 9) + scritta(72, 540, FRASI[1], 10),
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 636, 284, 744), blocco("chart_caption", "Fig. 4. The gel of the bed.", 98, 617, 230, 630), blocco("chart_caption", "Table S1. The two loads", 98, 597, 230, 610)),
      con("table", dict(UNA_TABELLA, bbox=zona(98, 576, 180, 590))), blocco("text", FRASI[1], 70, 536, 520, 552)]),
    con_un_rimando(*CHI["sembra una frase"], "table"), con_un_rimando(*CHI["frase, e non si sa"], "table"))))
# in un file con piu' articoli la numerazione ricomincia: la didascalia di una tabella, data come il seguito di un paragrafo, resta sua anche se la pagina prima ha una tabella con lo stesso numero. E un
# capoverso che finisce con «et al.» e' rimasto a meta', anche davanti a una didascalia che lo e' anche lei
ALTRA, DOPO_, COME_NERI, A_UN_CARICO = "Table 2. The loads of another paper.", "kept in the sun for one more day.", "The gel was dried for a day, as it was done by Neri et al.", ("Fig. 5. The uptake of the gel in the first bed, at a load of", "in the first test of the bed.")
SENZA_PUNTO, IN_INGLESE, ELENCA = ("Fig. 6. The uptake of the gel in the first bed", "2 g of it were then put in the second bed."), "Figure 7. The gel of the bed.", "Table S1 lists the raw data of the two beds."
VERI["altro articolo"] = tuple(map(list, zip(
    (scritta(72, 780, FRASI[0], 10) + scritta(72, 740, "Table 2. The two loads.", 10) + scritta(72, 710, "3.5   4.5", 10),
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("table", blocco("table_caption", "Table 2. The two loads.", 70, 736, 200, 752), dict(UNA_TABELLA, bbox=zona(70, 704, 200, 724)))]),
    (scritta(72, 780, A_META, 10) + scritta(72, 740, ALTRA, 10) + scritta(72, 710, "3.5   4.5", 10) + scritta(72, 660, DOPO_, 10),
     [blocco("text", A_META, 70, 776, 520, 792), dict(blocco("text", ALTRA, 70, 736, 260, 752), continues_prev=True), con("table", dict(UNA_TABELLA, bbox=zona(70, 704, 200, 724))), blocco("text", DOPO_, 70, 656, 300, 672)]),
    in_due(COME_NERI, *A_UN_CARICO, 10),
    # una didascalia intera, senza il punto finale; una in due lingue, con la seconda che la lettura dice seguito del capoverso; e una frase su una tabella, finita sotto una figura
    in_due(INTERA, *SENZA_PUNTO, 10),
    (scritta(72, 780, A_META, 10) + grafico(100, 640) + scritta(100, 620, "Figura 7. El gel del lecho.", 9) + scritta(100, 606, IN_INGLESE, 9) + scritta(72, 560, DOPO_, 10) + scritta(72, 520, FRASI[1], 10),
     [blocco("text", A_META, 70, 776, 520, 792), con("chart", pezzo(94, 636, 284, 744), blocco("chart_caption", "Figura 7. El gel del lecho.", 98, 617, 230, 630)), dict(blocco("text", IN_INGLESE, 98, 603, 240, 616), continues_prev=True),
      blocco("text", DOPO_, 70, 556, 520, 572), blocco("text", FRASI[1], 70, 516, 520, 532)]),
    (scritta(72, 780, FRASI[0], 10) + grafico(100, 640) + scritta(100, 620, "Fig. 8. The gel of the bed.", 9) + scritta(100, 600, ELENCA, 9) + scritta(72, 540, FRASI[1], 10) + scritta(100, 480, "Table 3 The two loads", 9) + scritta(100, 460, "3.5   4.5", 9),
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(94, 636, 284, 744), blocco("chart_caption", "Fig. 8. The gel of the bed.", 98, 617, 230, 630), blocco("chart_caption", ELENCA, 98, 597, 300, 610)), blocco("text", FRASI[1], 70, 536, 520, 552),
      con("table", blocco("table_caption", "Table 3 The two loads", 98, 477, 230, 490), dict(UNA_TABELLA, bbox=zona(98, 456, 180, 470)))]))))
# una didascalia che la lettura divide. Un pannello per capoverso sotto la figura, con il primo dato come il seguito del capoverso della pagina prima: va con lui, e il testo che
# lo continuava resta solo. Su due colonne: ogni meta' resta dove la lettura l'ha data. In tutti e due i casi un punto dice quale testo e' rimasto senza il suo inizio. E una testata che sta sotto la fascia del margine, e
# che in una pagina la lettura da' come titolo, in mezzo a una frase: resta un titolo, e un punto dice che la frase e' divisa
TESTATA, MATRICE, SALI, PIU_SU = "Journal of the Beds", "The gel is used in the bed as a matrix to hold", "the salts of the bed, and it can take a lot of water.", "The bed is then kept in the sun for a day, and the"
PANNELLI_ = ["Figure 1. The plant of the test", "(A) The two beds of the plant.", "(B) The uptake of the gel in the first bed.", "(C and D) The loads of the two beds."]
CON_FORMULA = "The load of the bed is then given by", "with the load of the gel in grams."
UNA_META, ALTRA_META = "| The gel of the bed. a, The first bed, with the reduced", "graphene. b, The drops on the wall of the bed."
# le stesse due colonne, senza un pannello che lo provi: puo' essere una nota; e un'etichetta in grassetto dopo la testata, con il suo testo in minuscolo
SENZA_PANNELLI, ETICHETTA_ = ("| The gel of the bed, and the water that it takes from the", "air of the first night of the week, in the sun."), "gels that take water at night and give it back in the day"
# una formula prima della testata: cio' che segue, in minuscolo, resta dopo di lei. E una didascalia in due colonne con l'ultima riga della prima data a se': i pezzi restano nell'ordine della pagina
SI_RICAVA, IN_CUI = "The heat of the bed is lower than the first one, and it is given by", "in which x is the load of the gel in grams."
IN_TRE = "Fig. 7 | The gel. a, The first bed, which was kept in", "the sun for a day.", "b, The drops on the wall of the bed."


def in_testa_(*blocchi_, tipo="header") -> list[dict]:
    return [blocco(tipo, TESTATA, 70, 776, 200, 792), *blocchi_]


def su_due_colonne(n: int, come: str, meta: tuple[str, str] = (UNA_META, ALTRA_META)) -> tuple[str, list[dict]]:
    """Una figura larga due colonne con la didascalia sotto, su due colonne: la seconda meta' come la lettura la da'."""
    prima_, altra_, r1, r2 = f"Fig. {n} {meta[0]}", meta[1], (58, 587, 290, 610), (318, 587, 560, 610)   # due righe per colonna
    righe_ = [(60, 600, prima_[:32]), (60, 590, prima_[32:]), (320, 600, altra_[:23]), (320, 590, altra_[23:])]
    disegni = {"sua": [con("chart", pezzo(64, 636, 254, 744), blocco("chart_caption", prima_, *r1), blocco("chart_caption", altra_, *r2)), con("chart", pezzo(324, 636, 514, 744))],
               "di un altro": [con("chart", pezzo(64, 636, 254, 744), blocco("chart_caption", prima_, *r1)), blocco("text", FRASI[1][:44], 58, 536, 290, 552), con("chart", pezzo(324, 636, 514, 744), blocco("chart_caption", altra_, *r2))],
               "nota": [con("chart", pezzo(64, 636, 254, 744)), con("chart", pezzo(324, 636, 514, 744)), blocco("text", prima_, *r1), blocco("text", FRASI[1][:44], 58, 536, 290, 552), blocco("page_footnote", altra_, *r2)],
               "testo": [con("chart", pezzo(64, 636, 254, 744), blocco("chart_caption", prima_, *r1)), con("chart", pezzo(324, 636, 514, 744)), blocco("text", altra_, *r2)]}[come]
    return (scritta(72, 780, FRASI[0], 10) + grafico(70, 640) + grafico(330, 640) + "".join(scritta(*x, 8) for x in righe_) + (scritta(60, 540, FRASI[1][:44], 10) if come in ("di un altro", "nota") else ""),
            [blocco("text", FRASI[0], 70, 776, 520, 792), *disegni])


VERI["didascalia divisa"] = tuple(map(list, zip(
    (scritta(72, 780, TESTATA, 10) + scritta(72, 740, FRASI[0], 10) + scritta(72, 120, MATRICE, 10), in_testa_(blocco("text", FRASI[0], 70, 736, 520, 752), blocco("text", MATRICE, 70, 116, 520, 132))),
    (scritta(72, 780, TESTATA, 10) + grafico(100, 640) + "".join(scritta(72, 620 - 10 * k, x, 8) for k, x in enumerate(PANNELLI_)) + scritta(72, 560, SALI, 10) + scritta(72, 520, PIU_SU, 10),
     in_testa_(con("chart", pezzo(94, 636, 284, 744), blocco("chart_caption", PANNELLI_[0], 70, 618, 300, 628), blocco("chart_footnote", PANNELLI_[1], 70, 608, 300, 618)), dict(blocco("text", PANNELLI_[2], 70, 598, 300, 608), continues_prev=True),
               blocco("text", PANNELLI_[3], 70, 588, 300, 598), blocco("text", SALI, 70, 556, 520, 572), blocco("text", PIU_SU, 70, 516, 520, 532))),
    (scritta(72, 780, TESTATA, 10) + scritta(72, 740, "uptake of the gel is the same in the two beds.", 10), in_testa_(blocco("text", "uptake of the gel is the same in the two beds.", 70, 736, 520, 752), tipo="paragraph_title")),
    su_due_colonne(2, "sua"), su_due_colonne(3, "di un altro"), su_due_colonne(4, "nota"), su_due_colonne(5, "testo"),
    # una formula dopo la testata: il testo dopo di lei non e' il seguito del paragrafo di prima; e un titolo con un altro numero non e' la testata
    (scritta(300, 780, "Volume 3 of the journal", 10) + scritta(72, 740, FRASI[0], 10) + scritta(72, 120, CON_FORMULA[0], 10), [blocco("header", "Volume 3 of the journal", 298, 776, 440, 792), blocco("text", FRASI[0], 70, 736, 520, 752), blocco("text", CON_FORMULA[0], 70, 116, 520, 132)]),
    (scritta(72, 780, TESTATA, 10) + scritta(300, 780, "Volume 3 of the journal", 10) + scritta(200, 740, "y = 2 x + 5", 10) + scritta(72, 700, CON_FORMULA[1], 10),
     [*in_testa_(tipo="paragraph_title"), blocco("header", "Volume 3 of the journal", 298, 776, 440, 792), {"type": "equation", "content": "y = 2 x + 5", "bbox": zona(198, 736, 270, 752)}, blocco("text", CON_FORMULA[1], 70, 696, 520, 712)]),
    (scritta(300, 780, "Volume 4 of the journal", 10) + scritta(72, 740, FRASI[1], 10) + scritta(72, 120, PIU_SU, 10),
     [blocco("paragraph_title", "Volume 4 of the journal", 298, 776, 440, 792), blocco("text", FRASI[1], 70, 736, 520, 752), blocco("text", PIU_SU, 70, 116, 520, 132)]),
    (scritta(72, 780, TESTATA, 10) + scritta(72, 740, "Highlights:", 10) + scritta(72, 720, ETICHETTA_, 10), in_testa_(blocco("paragraph_title", "Highlights:", 70, 736, 140, 752), blocco("text", ETICHETTA_, 70, 716, 520, 732), tipo="paragraph_title")),
    su_due_colonne(6, "nota", SENZA_PANNELLI),
    (scritta(72, 740, FRASI[0], 10) + scritta(72, 160, SI_RICAVA, 10) + scritta(200, 120, "y = 3 x + 1", 10),
     [blocco("text", FRASI[0], 70, 736, 520, 752), blocco("text", SI_RICAVA, 70, 156, 520, 172), {"type": "equation", "content": "y = 3 x + 1", "bbox": zona(198, 116, 270, 132)}]),
    (scritta(72, 780, TESTATA, 10) + scritta(72, 740, IN_CUI, 10), in_testa_(blocco("text", IN_CUI, 70, 736, 520, 752), tipo="paragraph_title")),
    (scritta(72, 780, FRASI[0], 10) + grafico(70, 640) + grafico(330, 640) + "".join(scritta(*x, 8) for x in ((60, 600, IN_TRE[0][:32]), (60, 590, IN_TRE[0][32:]), (60, 579, IN_TRE[1]), (320, 600, IN_TRE[2]))) + scritta(60, 540, FRASI[1], 10),
     [blocco("text", FRASI[0], 70, 776, 520, 792), con("chart", pezzo(64, 636, 514, 744), blocco("chart_caption", IN_TRE[0], 58, 587, 290, 610), blocco("chart_caption", IN_TRE[1], 58, 577, 290, 586), blocco("chart_caption", IN_TRE[2], 318, 587, 560, 610)),
      blocco("text", FRASI[1], 58, 536, 560, 552)]))))
# una scansione con un margine bianco: un'immagine sola, senza un carattere, che copre tre quarti della pagina; di disegnato ha un grafico
TITOLO_ = "2. Results of the test"
PUNTI = "".join("00" if 20 <= x <= 60 and 90 <= y <= 120 and (x in (20, 21) or y in (119, 120) or abs(y - 118 + (x - 20) // 2) < 2) else "ff" for y in range(160) for x in range(120))
VERI["scansione"] = (["q 512 0 0 724 42 59 cm BI /W 120 /H 160 /CS /G /BPC 8 /F /AHx ID " + PUNTI + "> EI Q "],
                     [[blocco("paragraph_title", TITOLO_, 80, 740, 240, 758), {"type": "equation", "content": "y = 2 x + 5", "bbox": zona(200, 640, 300, 660)}, blocco("text", "where x is the load of the bed", 80, 600, 260, 616),
                       con("chart", pezzo(125, 238, 300, 378), blocco("chart_caption", "Fig. 9. The rate.", 125, 210, 240, 226)), blocco("text", FRASI[0] + " " + FRASI[1], 80, 120, 500, 160)]])
try:
    import pypdfium2.raw  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError:
    print("nota  cio' che esce dal testo non si prova: a questo Python mancano pypdfium2 o PIL")
else:
    import csv
    import os
    import tempfile
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t_:
        radice, giri = Path(t_).resolve(), {}
        (radice / "luoghi.json").write_text("{}", encoding="utf-8")
        ambiente = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_") and k.upper() != "MINERU_HOME"}
        ambiente.update(VERBATIMD_LUOGHI=str(radice / "luoghi.json"), VERBATIMD_RADICE=str(radice), VERBATIMD_LAVORO=str(radice / "lavoro"), PYTHONIOENCODING="utf-8")
        for nome, (contenuti, pagine) in VERI.items():
            cart = radice / "lavoro" / nome
            (cart / "_raw" / "mineru").mkdir(parents=True)
            (cart / "doc.pdf").write_bytes(pdf_con(contenuti))
            (cart / "_raw" / "mineru" / "middle_json.json").write_text(json.dumps({"pages": [{"page_idx": k, "blocks": b} for k, b in enumerate(pagine)], "metadata": {}}), encoding="utf-8")
            # i due documenti insieme, e di ognuno prima la conversione e poi la verifica
            giri[nome] = subprocess.Popen([sys.executable, "-W", "ignore", "-I", "-B", "-c", "import subprocess, sys\nfor p in sys.argv[2:]:\n    r = subprocess.run([sys.executable, '-W', "
                                           "'ignore', '-I', '-B', p, sys.argv[1]])\n    if r.returncode: sys.exit(1)", str(cart / "doc.pdf"), str(QUI / "pdf2md.py"), str(QUI / "verifica.py")],
                                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=ambiente)
        usciti = {}
        for nome, giro_ in giri.items():
            uscita, cart = giro_.communicate()[0].decode("utf-8", "replace"), radice / "lavoro" / nome
            if giro_.returncode:
                usciti[nome] = (uscita[-1500:], "", "", "")
                continue
            registro = "".join(f.read_text(encoding="utf-8-sig") for f in (cart / "_raw").glob("registro.csv"))
            usciti[nome] = ("", (cart / "testo.md").read_text(encoding="utf-8"), (cart / "_raw" / "scartati.txt").read_text(encoding="utf-8"), registro)
        guai, md, scarti, registro = usciti["libro"]
        prima_, _, dopo_ = md.rstrip("\n").partition("\n\n<!-- p. 2 -->\n\n")
        dopo_, _, terza_ = dopo_.partition("\n\n<!-- p. 3 -->\n\n")
        esito("una scritta che la lettura ha attaccato a una figura, e che l'immagine non mostra, sta nel testo dopo l'immagine e la sua didascalia, non prima",
              not guai and terza_.split("\n\n")[1:] == [IN_MEZZO, "![Fig. 5](figures/p003-fig01.png)", "*Fig. 5. The two loads.*", "*Load of the bed*"], guai or (terza_, scarti))
        esito("un'illustrazione che la lettura ha preso per un titolo di una lettera entra come figura, e il titolo esce dal testo; la verifica la segnala",
              not guai and prima_.split("\n\n")[2:] == ["![Figure without caption](figures/p001-fig01.png)"] and "(scritta dentro una figura): H" in scarti
              and registro.count("figura saltata dalla lettura") == 1 and "zona non usata" not in registro, guai or (prima_, scarti, registro))
        esito("due figure affiancate, che si toccano, sono due immagini, ognuna con la sua didascalia; una riga del testo che la lettura ha dato come didascalia "
              "resta nel testo, da sola, e cosi' un titolo in grassetto sopra un grafico; nessun punto sulle figure", not guai and dopo_.split("\n\n")[1:]
              == ["![Fig.1](figures/p002-fig01.png)", "*Fig.1 The plant*", "![Fig.2](figures/p002-fig02.png)", "*Fig.2 The axes*", "![Fig. 3](figures/p002-fig03.png)", "*Fig. 3. The two disks.*", RIGA,
                  GRASSETTO, "![Fig. 4](figures/p002-fig04.png)", "*Fig. 4. The two curves.*"]
              and not any(x in registro for x in ("figura a pezzi", "disegno che manca", "testo tolto con una figura")), guai or (dopo_, scarti, registro))
        # la rete sotto: se un testo uscisse dal .md come scritta di una figura che non lo mostra per intero, o fosse piu' di un'etichetta, la
        # verifica lo direbbe. Il primo dice sette parole; il secondo due, ma sta fuori dall'immagine; il terzo sta dentro, e ne dice nove; degli
        # altri due, un titolo e una formula, il PDF non ha i caratteri
        DENTRO, aperti_ = "This sentence is inside the box, and it stays.", []
        for nome, tolto in (("libro", GRASSETTO), ("libro", "*Fig.2 The axes*"), ("figura", DENTRO), ("scansione", "## " + TITOLO_), ("scansione", "$$\ny = 2 x + 5\n$$")):
            cart, paragrafi = radice / "lavoro" / nome, usciti[nome][1].rstrip("\n").split("\n\n")
            if tolto not in paragrafi:
                continue
            k, mappa = paragrafi.index(tolto), json.loads((cart / "_raw" / "mappa.json").read_text(encoding="utf-8"))
            vecchi = {x: x.read_text(encoding="utf-8") for x in (cart / "testo.md", cart / "_raw" / "mappa.json")}
            if nome == "scansione":   # come se l'immagine salvata fosse tutta la pagina: un titolo e una formula non sono etichette lo stesso
                mappa["elementi"] = [dict(x, riquadro=[0, 0, 1, 1]) if x["tipo"] == "figura" else x for x in mappa["elementi"]]
            (cart / "testo.md").write_text("\n\n".join(paragrafi[:k] + paragrafi[k + 1:]) + "\n", encoding="utf-8")
            (cart / "_raw" / "mappa.json").write_text(json.dumps(dict(mappa, elementi=mappa["elementi"][:k] + mappa["elementi"][k + 1:], scartati=mappa["scartati"] + [
                {**{c: x[c] for c in ("p", "i", "s", "bbox")}, "tipo": "text", "motivo": "figura", "testo": tolto.strip("*#$ \n")} for x in mappa["elementi"][k]["fonti"]])), encoding="utf-8")
            subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            aperti_.append("".join(x["pdf"] for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";")
                                   if x["tipo"] == "testo tolto con una figura" and x["stato"] == "aperto").replace(" ", ""))
            for x, testo_ in vecchi.items():
                x.write_text(testo_, encoding="utf-8")
        esito("un testo tolto con una figura, che non sta per intero nell'immagine salvata, dice piu' di quattro parole, o e' un titolo o una formula, apre un punto", len(aperti_) == 5
              and all(x.replace(" ", "") in y for x, y in zip((GRASSETTO, "Fig.2 The axes", DENTRO, TITOLO_, "y = 2 x + 5"), aperti_)), aperti_)
        guai, md, scarti, registro = usciti["formula"]
        punti_ = [(x["tipo"], x["pagina"], x["pdf"]) for x in csv.DictReader(registro.lstrip("\ufeff").splitlines(), delimiter=";") if "figura" in x["tipo"] or x["tipo"] in ("numerazione", "rimando", "disegno che manca")]
        esito("una formula senza numero attaccata a una didascalia che non ha un'immagine e' la sua figura, e la verifica la segnala; una con il numero resta una formula",
              not guai and md.split("\n\n<!-- p. 2 -->")[0].split("\n\n")[2:4] == ["![Figure 1](figures/p001-fig01.png)", UNDICESIMA] and md.count("$$") == 2 and "ACGT" not in md and "equation (e' una figura)" in scarti
              and ("figura saltata dalla lettura", "1", "(un disegno)") in punti_, guai or (md, scarti, punti_))
        esito("una didascalia senza la sua immagine, in quella pagina o in quella accanto, apre un punto, uno solo; il seguito di una figura no", not guai and len(punti_) == 2
              and ("didascalia senza figura", "2", "Figure 2") in punti_, guai or punti_)
        guai, md, scarti, registro = usciti["nomi"]
        esito("di un'immagine che mostra due figure la verifica legge tutti e due i numeri; e «6S.1», di una figura o di una tabella, e' un numero solo, e non il 6", not guai
              and "![Fig.1, Fig.2](figures/p001-fig01.png)" in md and "![Fig. 3](figures/p002-fig01.png)" in md and all(f"![Figure 6S.{n}](figures/p003-fig0{n}.png)" in md for n in (1, 2))
              and "[Table 6S.1: " in md and not any(x in registro for x in (";numerazione;", ";rimando;", "didascalia senza figura")), guai or (md, registro))
        esito("di una figura che ha la sua didascalia nessun punto dice che manca", {k: x[3].count("didascalia senza figura") for k, x in usciti.items() if "didascalia senza figura" in x[3]} == {"formula": 1, "voltata": 1, "serie": 5},
              {k: x[3] for k, x in usciti.items() if "didascalia senza figura" in x[3]})
        guai, md, scarti, registro = usciti["spostate"]
        didascalie_ = [x for x in md.split("\n\n") if re.match(r"(?:!\[|\*|Figure|The w|clays)", x)]
        esito("una didascalia che la lettura ha dato alla cosa sbagliata sta sotto la sua immagine, con il suo nome: senza la riga del nome, attaccata a una tabella, di fianco ai suoi pannelli, o data come il seguito di un "
              "paragrafo, che continua invece nella pagina dopo; e tutte e due stanno dove la pagina le ha, anche se la lettura da' il disegno per primo", not guai and didascalie_ == [
                  "![FIGURE 1](figures/p001-fig01.png)", "*FIGURE 1 The uptake of the gel with time.*", "*Table 1 The two loads*", "![FIGURE 2](figures/p002-fig01.png)", "*FIGURE 2 The heat of the bed with time.*", f"{APERTO} {SEGUITO_}",
                  "![Figure 3](figures/p003-fig01.png)", "Figure 3 The salt after a day.", "*Table 2 The two salts*", "![Fig. 4](figures/p005-fig01.png)", "*Fig. 4 The clay*",
                  "![Fig. 5](figures/p006-fig01.png)", "*Fig. 5 The gel of the beads.*", "![Fig. 6](figures/p006-fig02.png)", "*Fig. 6 The two heats.*", "*Table 3 The two heats*"] and "a)" not in md
              and not any(x in registro for x in ("didascalia senza figura", "figura a pezzi", "testo fuori da ogni zona", ";testo;", ";numerazione;")), guai or (md, registro))
        # la rete: le stesse, rimesse fuori posto nel .md; e una mappa di prima, che cita la zona della tabella
        cart, paragrafi, aperti_ = radice / "lavoro" / "spostate", md.rstrip("\n").split("\n\n"), []
        f_md, f_mappa = cart / "testo.md", cart / "_raw" / "mappa.json"
        intera_ = f_mappa.read_text(encoding="utf-8")
        for quale in ("fuori posto", "di prima", "in cima alla pagina"):
            mappa, testi_ = json.loads(intera_), list(paragrafi)
            el = mappa["elementi"]
            if quale == "fuori posto":
                k = testi_.index("Figure 3 The salt after a day.")   # incollata al paragrafo
                j = next(j for j, x in enumerate(testi_) if x.startswith(APERTO))
                testi_[j], el[j]["fonti"] = testi_[j] + " " + testi_.pop(k), el[j]["fonti"] + el.pop(k)["fonti"]
                k, j = testi_.index("*FIGURE 2 The heat of the bed with time.*"), testi_.index("*Table 1 The two loads*")   # sopra la tabella
                testi_.insert(j, testi_.pop(k))
                el.insert(j, el.pop(k))
                k = testi_.index("*FIGURE 1 The uptake of the gel with time.*")   # senza il nome, e cosi' la sua immagine
                testi_[k - 1:k + 1] = ["![Figure without caption](figures/p001-fig01.png)", "*The uptake of the gel with time.*"]
            elif quale == "in cima alla pagina":
                k, j = testi_.index("![Fig. 6](figures/p006-fig02.png)"), testi_.index("<!-- p. 6 -->")
                testi_[j + 1:j + 1], el[j + 1:j + 1] = [testi_.pop(k), testi_.pop(k)], [el.pop(k), el.pop(k)]
            else:
                del mappa["didascalie_a_posto"]
                com_era = {(1, 1, 1): (0, 2), (4, 1, 1): (0, 2), (4, 1, 2): (0, 3), (5, 0, 1): (3, 0)}   # le zone della tabella da cui le ha prese
                for x in (*(f for e in el for f in e["fonti"]), *mappa["scartati"]):
                    x["i"], x["s"] = com_era.get((x["p"], x["i"], x["s"]), (x["i"], x["s"]))
            f_md.write_text("\n\n".join(testi_) + "\n", encoding="utf-8")
            f_mappa.write_text(json.dumps(mappa), encoding="utf-8")
            r = subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            aperti_.append((r.returncode, sorted((x["pdf"], x["md"]) for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";")
                                                 if x["tipo"] in ("didascalia senza figura", "figura fuori posto") and x["stato"] == "aperto")))
        esito("una didascalia che la pagina stampa, e che nel .md ha perso il nome, sta lontana dalla sua immagine o in mezzo a un altro testo, apre un punto; e una mappa di prima, che cita le zone com'erano, non ferma la verifica",
              aperti_[0] == (0, [("FIGURE 1", "(nessuna immagine)"), ("FIGURE 2", "(lontana dalla sua immagine)"), ("Figure 3", "(non e' un paragrafo suo)")]) and aperti_[1][0] == 0, aperti_)
        esito("una figura che nel .md viene prima di cio' che sulla pagina le sta sopra apre un punto; e di nessun'altra dei documenti di prova, salvo quello che ne ha una dubbia, con la didascalia stampata sopra o larga due colonne, si dice che e' fuori posto",
              aperti_[2] == (0, [("Fig. 6", "![Fig. 6](figures/p006-fig02.png)")]) and [k for k, x in usciti.items() if "figura fuori posto" in x[3] or "con lo stesso nome" in x[3]] == ["di fianco"], (aperti_[2], [k for k, x in usciti.items() if "figura fuori posto" in x[3] or "con lo stesso nome" in x[3]]))
        guai, md, scarti, registro = usciti["affiancate"]
        punti_ = [(x["tipo"], x["pagina"], x["pdf"], x["md"]) for x in csv.DictReader(registro.lstrip("\ufeff").splitlines(), delimiter=";")]
        esito("due figure di una colonna l'una, lette riga per riga, sono due immagini, ognuna con i suoi pannelli; un nome stampato a lettere larghe si scrive di seguito, anche di una tabella; il titolo di un disegno, dato a se', sta nell'immagine e "
              "non nel testo; e una scritta che comincia con un'altra parola e un numero, dove le figure hanno il loro nome, non e' un dubbio", not guai and [x for x in md.rstrip("\n").split("\n\n") if x.startswith(("![", "*", "[T"))] == [
                  "![Fig. 2](figures/p001-fig01.png)", "*Fig. 2. The uptake and the air.*", "![Fig. 1](figures/p001-fig02.png)", "*Fig. 1. The uptake: a) hot water; b) cold water.*", "![FIGURE 3](figures/p002-fig01.png)",
                  "*FIGURE 3 The heat of the bed with time.*", "*TABLE 1 The two loads*", "[TABLE 1: image from the original PDF](tables/p002-tab01.png)", "![Fig. 4](figures/p003-fig01.png)", "*Fig. 4. The three walls of the test.*",
                  "![Figure without caption](figures/p004-fig01.png)", f"*{SCONOSCIUTA}*"] and "Plane wall" not in md and punti_ == [], guai or (md, punti_))
        guai_, md_, scarti_, registro_ = usciti["intorno"]
        blocchi_ = md_.rstrip("\n").split("\n\n")
        in_testa_ = [x["tipo"] for x in csv.DictReader(registro_.lstrip("\ufeff").splitlines(), delimiter=";") if x["tipo"] in ("figura fuori posto", "due figure con lo stesso nome", "scritta di una figura fuori dall'immagine", "didascalia senza figura", "letto solo dall'immagine")]
        esito("un capoverso che gira intorno a un disegno resta intero, con il disegno dopo; un disegno non prende il nome della figura di sopra, e ha quello della sua didascalia, nella pagina dopo; il titolo scritto dentro l'immagine del PDF sta "
              "nell'immagine, e non nel testo; e la verifica non ha niente da dire di loro", not guai_ and " ".join(STRETTI + LARGHI) in blocchi_ and [x for x in blocchi_ if x.startswith("![")] == [
                  "![Figure without caption](figures/p001-fig01.png)", "![Figure 3](figures/p002-fig01.png)", "![Figure 4](figures/p002-fig02.png)", "![Figure 5](figures/p003-fig01.png)", "![Figure without caption](figures/p004-fig01.png)"]
              and " ".join(BIOGRAFIA)[:-1] + FINE_ in " ".join(blocchi_).replace("investi-gate", "investigate") and "*" + FINE_ not in md_
              and blocchi_.index(" ".join(STRETTI + LARGHI)) < blocchi_.index("![Figure without caption](figures/p001-fig01.png)") and "upper skin of the gel" not in md_ and "upper skin of the gel" in scarti_ and in_testa_ == [], guai_ or (md_, in_testa_))
        # la rete: gli stessi tre difetti rimessi nel .md, come li lasciava una conversione che non sa quelle regole
        cart, aperti_ = radice / "lavoro" / "intorno", []
        if not guai_:
            f_mappa, el = cart / "_raw" / "mappa.json", (mappa := json.loads((cart / "_raw" / "mappa.json").read_text(encoding="utf-8")))["elementi"]
            k, n = blocchi_.index(" ".join(STRETTI + LARGHI)), blocchi_.index("![Figure without caption](figures/p001-fig01.png)")
            blocchi_[k] = " ".join(STRETTI)
            blocchi_.insert(n + 1, " ".join(LARGHI))
            el.insert(n + 1, dict(el[k], fonti=[el[k]["fonti"].pop()]))
            blocchi_[blocchi_.index("![Figure 4](figures/p002-fig02.png)")] = "![Figure 3](figures/p002-fig02.png)"
            el[blocchi_.index("![Figure 5](figures/p003-fig01.png)")]["riquadro"][1] += 0.02
            (cart / "testo.md").write_text("\n\n".join(blocchi_) + "\n", encoding="utf-8")
            f_mappa.write_text(json.dumps(mappa), encoding="utf-8")
            subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            aperti_ = sorted((x["tipo"], x["pagina"], x["md"]) for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if x["stato"] == "aperto" and "figur" in x["tipo"])
        esito("la verifica dice una figura che divide un capoverso che le gira intorno, un'immagine con il nome di un'altra, e una che taglia quella del PDF", [x for x in aperti_ if x[0] not in ("didascalia senza figura", "testo tolto con una figura")] == [
            ("due figure con lo stesso nome", "2", "![Figure 3](figures/p002-fig02.png)"), ("figura fuori posto", "1", "![Figure without caption](figures/p001-fig01.png)"), ("scritta di una figura fuori dall'immagine", "3", "![Figure 5](figures/p003-fig01.png)")], aperti_)
        guai_, md_, scarti_, registro_ = usciti["prima pagina"]
        una_, due_ = md_.split("<!-- p. 2 -->") if "<!-- p. 2 -->" in md_ else (md_, "")
        detti_ = [(x["pagina"], x["pdf"]) for x in csv.DictReader(registro_.lstrip("\ufeff").splitlines(), delimiter=";") if x["tipo"] == "testo fuori ordine"]
        esito("la cima di una colonna che la lettura da' con il riassunto, accanto a lui, torna dopo il testo che continua, e ogni frase e' intera; dove non e' certo il testo resta nell'ordine della lettura, e la verifica lo dice", not guai_
              and [x for x in una_.strip().split("\n\n")[1:]] == [" ".join(RIASSUNTO), "## 1. Introduction", " ".join(FONDO_ + CIMA), " ".join(SOTTO_ + SEGUE_)] and " ".join(FONDO_ + SEGUE_) in due_
              and detti_ == [("2", " ".join(SEGUE_))], guai_ or (md_, detti_))
        guai_, md_, scarti_, registro_ = usciti["chi continua"]
        blocchi_, punti_ = md_.rstrip("\n").split("\n\n"), [(x["tipo"], x["pagina"], x["pdf"]) for x in csv.DictReader(registro_.lstrip("\ufeff").splitlines(), delimiter=";")]
        esito("una frase a cavallo di due colonne e' una, anche se nella seconda comincia con il nome della tabella, o della figura; la seconda meta' di una didascalia data come testo torna con la didascalia, se il capoverso di prima e' "
              "finito; dove non e' certo il testo va con il capoverso, o resta una didascalia, e la verifica lo dice; e una «Table S1» finita sotto una figura e' della sua tabella", not guai_ and blocchi_.count(INTERA) == 2 and all(x in blocchi_ for x in (
                  *(" ".join(CHI[k]) for k in ("frase della tabella", "didascalia a meta'", "frase della figura")), f'{A_META} {CHI["del capoverso"][1]}', CHI["del capoverso"][0], *CHI["frase della tabella con la sua"], *CHI["sembra una frase"], *CHI["frase, e non si sa"],
                  "*Fig. 4. The gel of the bed.*", "*Table S1. The two loads*")) and punti_ == [("testo fuori ordine", p_, CHI[k][1]) for p_, k in (("3", "del capoverso"), ("5", "frase della tabella con la sua"), ("7", "sembra una frase"), ("8", "frase, e non si sa"))], guai_ or (md_, punti_))
        guai_, md_, scarti_, registro_ = usciti["didascalia divisa"]
        blocchi_, punti_ = md_.rstrip("\n").split("\n\n"), [(x["tipo"], x["pagina"], x["pdf"]) for x in csv.DictReader(registro_.lstrip("\ufeff").splitlines(), delimiter=";")]
        esito("un pannello di una didascalia va dove la lettura lo da', anche come il seguito del capoverso della pagina prima; le due meta' di una didascalia su due colonne restano dove la lettura le ha date, e cosi' "
              "una testata data come titolo", not guai_ and all(x in blocchi_ for x in (
                  f"{MATRICE} {PANNELLI_[2]}", PANNELLI_[3], SALI, PIU_SU, *(f"*Fig. {n} {UNA_META}*" for n in (2, 3, 5)), f"Fig. 4 {UNA_META}", f"> {ALTRA_META}", ALTRA_META, *CON_FORMULA, "## Volume 4 of the journal", "**Highlights:**", ETICHETTA_, f"Fig. 6 {SENZA_PANNELLI[0]}", f"> {SENZA_PANNELLI[1]}"))
              and blocchi_.count(f"*{ALTRA_META}*") == 2 and blocchi_.count(f"## {TESTATA}") == 4 and f"*Fig. 2 {UNA_META}*\n\n*{ALTRA_META}*" in md_ and f"*{IN_TRE[0]} {IN_TRE[1]}*\n\n*{IN_TRE[2]}*\n\n{FRASI[1]}" in md_, guai_ or md_)
        esito("di ognuna che cosi' resta senza il suo inizio la verifica apre un punto, e non delle meta' che stanno una dopo l'altra, ne' di un testo dopo una formula o un'etichetta", punti_ == [
            ("testo fuori ordine", p_, x) for p_, x in (("2", SALI), ("3", "uptake of the gel is the same in the two beds."), ("5", ALTRA_META), ("6", ALTRA_META), ("7", ALTRA_META), ("12", SENZA_PANNELLI[1]), ("14", IN_CUI))], guai_ or punti_)
        esito("un testo in minuscolo, dopo una formula e una testata data come titolo, resta dopo di loro", not guai_ and SI_RICAVA in blocchi_ and IN_CUI in blocchi_ and md_.index(SI_RICAVA) < md_.index("y = 3 x + 1") < md_.index(IN_CUI), guai_ or md_)
        guai_, md_, scarti_, registro_ = usciti["altro articolo"]
        detti_ = [(x["pagina"], x["pdf"]) for x in csv.DictReader(registro_.lstrip("\ufeff").splitlines(), delimiter=";") if x["tipo"] == "testo fuori ordine"]
        esito("la didascalia di una tabella che non ne ha un'altra resta sua, e il paragrafo continua dopo di lei, anche se la pagina prima ha una tabella con lo stesso numero, o se e' la seconda di una figura che ne ha due; un capoverso che finisce con «et al.», "
              "o che e' finito davanti a una didascalia intera senza il punto finale, continua lui, e la verifica lo dice; e una frase su una tabella, sotto una figura, resta li'",
              not guai_ and all(x in md_.rstrip("\n").split("\n\n") for x in (f"{A_META} {DOPO_}", ALTRA, f"{COME_NERI} {A_UN_CARICO[1]}", A_UN_CARICO[0], f"{INTERA} {SENZA_PUNTO[1]}", SENZA_PUNTO[0], IN_INGLESE, f"*Fig. 8. The gel of the bed. {ELENCA}*",
                                                                             "*Table 3 The two loads*")) and md_.count(f"{A_META} {DOPO_}") == 2 and detti_ == [("3", A_UN_CARICO[1]), ("4", SENZA_PUNTO[1])], guai_ or (md_, detti_))
        guai_, md_, scarti_, registro_ = usciti["di fianco"]
        blocchi_, insieme_ = md_.rstrip("\n").split("\n\n"), f"{MEZZA} {RESTO_}"
        detti_ = [(x["pagina"], x["nota"]) for x in csv.DictReader(registro_.lstrip("\ufeff").splitlines(), delimiter=";") if x["tipo"] in ("figura fuori posto", "testo in una didascalia")]
        esito("sotto una didascalia di fianco al suo disegno il testo della pagina torna con il capoverso rimasto a meta' nella pagina prima, comunque la lettura l'abbia dato; un capoverso intorno a due disegni di fila e' uno; e di "
              "due testi che possono essere due capoversi il programma non decide, e la verifica lo dice", not guai_ and blocchi_.count(insieme_) == 2 and "*" + " ".join(NOTA_) + "*" in blocchi_ and " ".join(NOTA_).replace("Figure 1", "Figure 2") in blocchi_
              and " ".join(x for y in TRE_PEZZI for x in y) in blocchi_ and " ".join(CHIAVI) in blocchi_ and " ".join(CAPO) in blocchi_
              and detti_ == [("5", "una figura che nel .md puo' dividere in due un capoverso, che nella pagina le gira intorno")], guai_ or (md_, detti_))
        # la rete: il testo rimesso in coda alla didascalia
        cart, aperti_ = radice / "lavoro" / "di fianco", []
        if not guai_ and insieme_ in blocchi_:
            f_mappa, el = cart / "_raw" / "mappa.json", (mappa := json.loads((cart / "_raw" / "mappa.json").read_text(encoding="utf-8")))["elementi"]
            k, n = blocchi_.index(insieme_), blocchi_.index("*" + " ".join(NOTA_) + "*")
            blocchi_[k], blocchi_[n] = MEZZA, "*" + " ".join(NOTA_) + " " + RESTO_ + "*"
            el[n]["fonti"].append(el[k]["fonti"].pop())
            (cart / "testo.md").write_text("\n\n".join(blocchi_) + "\n", encoding="utf-8")
            f_mappa.write_text(json.dumps(mappa), encoding="utf-8")
            subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            aperti_ = [(x["pagina"], x["pdf"]) for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if x["stato"] == "aperto" and x["tipo"] == "testo in una didascalia"]
        esito("la verifica dice una didascalia che continua con un testo della pagina", aperti_ == [("2", RESTO_)], aperti_)
        punti_ = [(x["tipo"], x["pagina"], x["pdf"], x["md"]) for x in csv.DictReader(usciti["altro nome"][3].lstrip("\ufeff").splitlines(), delimiter=";")]
        esito("di un documento che chiama le figure con una parola che il programma non conosce la verifica dice che l'immagine non ha un nome", usciti["altro nome"][0] == ""
              and punti_ == [("figura senza nome", "1", "Grafico 5", "![Figure without caption](figures/p001-fig01.png)")], usciti["altro nome"][0] or punti_)
        # la rete: il primo pannello nell'immagine della figura accanto, e il titolo del disegno nel testo, lontano da lui
        cart, paragrafi, aperti_ = radice / "lavoro" / "affiancate", md.rstrip("\n").split("\n\n"), []
        f_mappa = cart / "_raw" / "mappa.json"
        if not guai:
            mappa = json.loads(f_mappa.read_text(encoding="utf-8"))
            el = mappa["elementi"]
            due_, una_, pareti_ = (el[paragrafi.index(x)] for x in ("![Fig. 2](figures/p001-fig01.png)", "![Fig. 1](figures/p001-fig02.png)", "![Fig. 4](figures/p003-fig01.png)"))
            due_["fonti"].insert(0, una_["fonti"].pop(0))
            due_["riquadro"], una_["riquadro"][1] = [una_["riquadro"][0], *due_["riquadro"][1:]], una_["fonti"][0]["bbox"][1]
            pareti_["riquadro"][1] = pareti_["fonti"][0]["bbox"][1]
            titolo_ = mappa["scartati"].pop(next(k for k, x in enumerate(mappa["scartati"]) if x["testo"] == "Plane wall"))
            k = paragrafi.index("<!-- p. 3 -->") + 1
            paragrafi.insert(k, "Plane wall")
            el.insert(k, {"tipo": "testo", "fonti": [{x: titolo_[x] for x in ("p", "i", "s", "bbox")}]})
            (cart / "testo.md").write_text("\n\n".join(paragrafi) + "\n", encoding="utf-8")
            f_mappa.write_text(json.dumps(mappa), encoding="utf-8")
            subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            aperti_ = sorted((x["tipo"], x["pagina"], x["md"], [Image.open(cart / y).size for y in x["pdf"].split() if y.startswith("figures/") and (cart / y).is_file()])
                             for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if x["stato"] == "aperto")
        esito("la verifica dice che un pannello sta nell'immagine di un'altra figura, con le due giuste gia' salvate, la prima alta due pannelli; e che il titolo di un disegno sta nel testo e non nella sua immagine", len(aperti_) == 2
              and [x[:3] for x in aperti_] == [("pannello di un'altra figura", "1", "![Fig. 2](figures/p001-fig01.png)"), ("scritta di una figura fuori dall'immagine", "3", "![Fig. 4](figures/p003-fig01.png)")]
              and len(aperti_[0][3]) == 2 and aperti_[0][3][0][1] > 1.8 * aperti_[0][3][1][1] and len(aperti_[1][3]) == 1, aperti_)
        guai, md, scarti, registro = usciti["serie"]
        punti_ = sorted((x["tipo"], x["pdf"] or x["md"]) for x in csv.DictReader(registro.lstrip("\ufeff").splitlines(), delimiter=";"))
        esito("una didascalia senza immagine apre il suo punto comunque sia scritto il numero, e non ferma la verifica; quella di uno schema, o di un'altra serie, non nasconde che la figura 1 manca", not guai and punti_
              == [("didascalia senza figura", x) for x in ("Extended Data Fig. 1", "Fig. 4a", "Figure IV", "Figure S3", "Scheme 1")] + [("numerazione", "2"), ("rimando", "figura 1")], guai or punti_)
        guai, md, scarti, registro = usciti["celle"]
        paragrafi, cart = md.rstrip("\n").split("\n\n"), radice / "lavoro" / "celle"
        esito("una tabella con i disegni nelle celle c'e' come tabella e, subito dopo, come immagine, con il suo nome; una senza disegni solo come tabella; e nessun punto dice che un disegno manca", not guai
              and [x for x in paragrafi if x.startswith("![")] == ["![Table 4.1](figures/p001-tab01.png)"] and paragrafi[paragrafi.index("![Table 4.1](figures/p001-tab01.png)") - 1].startswith("| Wedge |")
              and Image.open(cart / "figures" / "p001-tab01.png").width > 900 and "disegno che manca" not in registro and "zona non usata" not in registro, guai or (md, registro))
        # la verifica guarda l'immagine salvata: se il suo bordo lasciasse fuori un pezzo del disegno, una scritta che la lettura mette nella figura non
        # starebbe ne' nel testo ne' in un'immagine, e nessun altro confronto lo direbbe
        cart = radice / "lavoro" / "assi"
        f_mappa = cart / "_raw" / "mappa.json"
        intera_, mappa = f_mappa.read_text(encoding="utf-8"), json.loads(f_mappa.read_text(encoding="utf-8"))
        figura_ = next(e for e in mappa["elementi"] if e["tipo"] == "figura")
        largo_ = figura_["riquadro"][0]
        figura_["riquadro"] = [zona(98, 0, 98, 0)[0], *figura_["riquadro"][1:]]
        f_mappa.write_text(json.dumps(mappa), encoding="utf-8")
        subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
        fuori_ = [x for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";") if x["tipo"] == "scritta di una figura fuori dall'immagine"]
        f_mappa.write_text(intera_, encoding="utf-8")
        esito("il nome di un asse, scritto di traverso, sta nell'immagine; se il bordo lo lasciasse fuori la verifica aprirebbe un punto, con l'immagine che lo porterebbe gia' salvata",
              usciti["assi"][0] == "" and largo_ <= zona(84, 0, 84, 0)[0] and len(fuori_) == 1 and "«Load (N)»" in fuori_[0]["nota"].replace("Load(N)", "Load (N)") and Image.open(cart / fuori_[0]["pdf"]).width > 300, (largo_, fuori_))
        esito("di nessun'altra figura una scritta resta fuori dall'immagine", not any("scritta di una figura fuori" in x[3] for x in usciti.values()), {k: x[3] for k, x in usciti.items() if "scritta di una figura fuori" in x[3]})
        guai, md, scarti, registro = usciti["esercizi"]
        esito("le scritte che la lettura ha attaccato a una figura restano blocchi separati, e non si fondono: due esercizi, uno sopra e uno sotto il disegno, sono testo della pagina e "
              "stanno al loro posto, senza corsivo; e un capoverso non si attacca all'etichetta di un pannello", not guai and md.rstrip("\n").split("\n\n")[2:]
              == [ESERCIZI[0], "![Figure without caption](figures/p001-fig01.png)", ESERCIZI[1], "![Figure without caption](figures/p001-fig02.png)", "*Case 1*", "*Case 2*", "*Wet gel*", DOMANDA], guai or md)
        guai, md, scarti, registro = usciti["voltata"]
        esito("un'immagine in fondo a una pagina prende il nome dalla didascalia che apre la pagina dopo, anche attaccata a una tabella, e se sono piu' pannelli tutti, con la loro lettera", not guai
              and re.findall(r"!\[([^\]]*)\]", md) == ["Fig. 1", "Fig. 2", "Figure without caption", "Figure without caption"], guai or md)
        esito("fra due immagini senza nome non si sa di quale sia una didascalia: restano senza nome, e un punto lo dice", not guai and md.count("![Figure without caption]") == 2
              and [x["pdf"] for x in csv.DictReader(registro.lstrip("\ufeff").splitlines(), delimiter=";") if x["tipo"] == "didascalia senza figura"] == ["Fig. 3"], guai or (md, registro))
        guai, md, scarti, registro = usciti["scansione"]
        figure_ = [e["riquadro"] for e in json.loads((radice / "lavoro" / "scansione" / "_raw" / "mappa.json").read_text(encoding="utf-8"))["elementi"] if e["tipo"] == "figura"] if not guai else []
        esito("di una scansione con il margine bianco titolo, formula e righe brevi restano nel testo, e la figura e' il suo disegno e non la pagina", not guai and "(scritta dentro una figura)" not in scarti
              and all(x in md for x in ("## " + TITOLO_, "y = 2 x + 5", "where x is the load of the bed")) and len(figure_) == 1 and figure_[0][3] - figure_[0][1] < 0.25, guai or (md, scarti, figure_))
        guai, md, scarti, registro = usciti["vuoti"]
        esito("una lettura che finisce con testi vuoti si converte e si verifica: la mappa porta i soli blocchi del file", not guai and md == f"<!-- p. 1 -->\n\n{CORPI[0]}\n" and registro.count("\n") <= 1,
              guai or (md, registro))
        guai, md, scarti, registro = usciti["nota"]
        cart = radice / "lavoro" / "nota"
        punti_ = [x for x in csv.DictReader(registro.lstrip("\ufeff").splitlines(), delimiter=";") if x["tipo"] == "disegno che manca"]
        esito("i disegni di una tabella che la lettura ha preso per una nota aprono un punto, con l'immagine gia' salvata, e la nota resta nel testo", not guai and "Slab. Rod. Shell. Ball." in md
              and bool(punti_) and all((cart / x["pdf"]).is_file() and x["stato"] == "aperto" for x in punti_), guai or (md, registro))
        esito("un'etichetta di due righe che il bordo divideva sta intera nell'immagine, ed esce dal testo", not guai and "Incident" not in md.replace("incident", "") and "radiation" not in md
              and scarti.count("(scritta dentro una figura)") == 2 and "testo tolto con una figura" not in registro, guai or (md, scarti))
        guai, md, scarti, registro = usciti["immagine"]
        esito("di un'immagine del PDF letta a meta' si salva tutta l'immagine, e un titolo e una formula che la lettura vi ha preso escono dal testo; un titolo della pagina "
              "resta, e un'icona lontana da ogni figura non si segnala", not guai and md.split("\n\n<!-- p. 2 -->")[0].split("\n\n")[2:] == ["![Fig. 7](figures/p001-fig01.png)", f"*{SETTIMA}*", "## 2. Results"]
              and "(scritta dentro una figura): Low load" in scarti and "disegno che manca" not in registro and "zona non usata" not in registro, guai or (md, scarti, registro))
        seconda_ = md.split("<!-- p. 2 -->\n\n")[-1].split("\n\n<!-- p. 3 -->")[0].split("\n\n")
        esito("la didascalia di una figura attaccata a una tabella porta con se' l'immagine, e la tabella resta; una nota breve che sta nel disegno esce dal testo",
              not guai and seconda_[1:3] == ["![Fig. 8](figures/p002-fig01.png)", f"*{OTTAVA}*"] and "| 4.5 | 5.5 | 6.5 |" in seconda_[3] and "*ns*" not in md
              and "chart_footnote (scritta dentro una figura): ns" in scarti, (seconda_, scarti))
        terza_ = md.split("<!-- p. 3 -->\n\n")[-1].split("\n\n")
        esito("la lettera di un pannello che la lettura ha dato come didascalia di una tabella, e che l'immagine mostra, esce dal testo", not guai and terza_[1:3] == ["![Fig. 10](figures/p003-fig01.png)", f"*{DECIMA}*"]
              and "| 1.5 | 2.5 |" in terza_[3] and "*B*" not in terza_ and "table_caption (scritta dentro una figura): B" in scarti and "testo tolto con una figura" not in registro, (terza_, scarti))
        guai, md, scarti, registro = usciti["pannelli"]
        cart = radice / "lavoro" / "pannelli"
        paragrafi = md.rstrip("\n").split("\n\n")
        mappa = json.loads((cart / "_raw" / "mappa.json").read_text(encoding="utf-8")) if not guai else {"elementi": []}
        figure = [(paragrafi[k], paragrafi[k + 1] if k + 1 < len(paragrafi) else "", e) for k, e in enumerate(mappa["elementi"]) if e["tipo"] == "figura"]
        esito("due pannelli con la stessa didascalia sono un'immagine sola, subito prima della didascalia, con la legenda in mezzo, che esce dal testo; un disegno che la "
              "lettura ha saltato entra davanti alla sua didascalia, con il suo nome", not guai and [x[:2] for x in figure] == [
                  ("![Fig. 3](figures/p001-fig01.png)", f"*{SOTTO}*"), ("![Figure 4](figures/p001-fig02.png)", SALTATA), ("![Figure without caption](figures/p002-fig01.png)", figure[2][1])]
              and "Salt 20%" not in md and "(scritta dentro una figura): Salt 20%" in scarti, guai or (md, scarti))

        def in_punti(r) -> list[int]:
            return [round(595 * r[0]), round(842 * (1 - r[3])), round(595 * r[2]), round(842 * (1 - r[1]))]
        vicino = lambda r, atteso: all(abs(a - b) <= 8 for a, b in zip(in_punti(r), atteso))  # noqa: E731
        with Image.open(cart / "figures" / "p001-fig01.png") as im:
            larga, alta = im.size
        esito("la mappa dice di ogni figura le zone di tutti i suoi pezzi, e il riquadro con cui l'immagine e' salvata", len(figure) == 3 and [(f["i"], f["s"]) for f in figure[0][2]["fonti"]]
              == [(1, 0), (3, 0)] and vicino(figure[0][2]["riquadro"], [94, 616, 524, 724]) and vicino(figure[1][2]["riquadro"], [196, 380, 380, 480]) and figure[1][2]["saltata"] is True
              and [f["i"] for f in figure[1][2]["fonti"]] == [None] and abs(larga / alta - (figure[0][2]["riquadro"][2] - figure[0][2]["riquadro"][0]) * 595
                                                                            / ((figure[0][2]["riquadro"][3] - figure[0][2]["riquadro"][1]) * 842)) < 0.02, [x[2] for x in figure])
        righe = [r for r in csv.DictReader(registro.lstrip("\ufeff").splitlines(), delimiter=";") if r["tipo"] in ("disegno che manca", "figura saltata dalla lettura", "figura a pezzi")]
        manca = next((r for r in righe if r["tipo"] == "disegno che manca"), {"id": "", "pdf": "figures/niente", "pagina": ""})
        esito("la verifica segnala la figura che la lettura aveva saltato, e il disegno che nessuna immagine mostra, di cui l'immagine e' gia' salvata, con il suo ritaglio",
              sorted((r["tipo"], r["pagina"], r["stato"]) for r in righe) == [("disegno che manca", "2", "aperto"), ("figura saltata dalla lettura", "1", "aperto")]
              and (cart / manca["pdf"]).is_file() and (cart / "_raw" / "verifica-ritagli" / f"{manca['id']}.png").is_file(), righe)

        def di_nuovo() -> dict[str, str]:
            r = subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / "verifica.py"), str(cart / "doc.pdf")], capture_output=True, env=ambiente)
            return {x["id"]: x["stato"] for x in csv.DictReader((cart / "_raw" / "registro.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";")} if not r.returncode else {}
        seconda = di_nuovo()
        # la persona dice che ci va: la sessione aggiunge un collegamento all'immagine gia' salvata, e la mappa ha un paragrafo in piu'
        (cart / "testo.md").write_text(md.rstrip("\n") + f"\n\n![Figure 5]({manca['pdf']})\n", encoding="utf-8")
        (cart / "_raw" / "mappa.json").write_text(json.dumps(dict(mappa, elementi=mappa["elementi"] + [{"tipo": "figura", "fonti": []}])), encoding="utf-8")
        terza = di_nuovo()
        esito("il punto di un disegno che manca e' lo stesso da un giro all'altro, e si chiude quando il .md lo mostra", bool(manca["id"]) and seconda.get(manca["id"]) == "aperto"
              and [i for i in seconda if i not in terza] == [] and terza.get(manca["id"]) == "chiuso", (manca, seconda, terza))
    guai, md, scarti, registro = usciti["timbro"]
    note_ = [[x for x in p_.strip().split("\n\n") if x.startswith("> ")] for p_ in md.split("<!-- p. ")[1:]] if not guai else []
    lungo = "> " + " ".join(SCARICATO)
    esito("una scritta di traverso nel margine di lato, un timbro o una nota, va in nota in fondo a ogni pagina che la porta, una volta per pagina e a qualunque lunghezza, con il testo del PDF anche dove la "
          "lettura la spezza, la legge male o non la da'; la verifica non apre un punto", not guai and len(lungo) > 300 and note_ == [["> " + TIMBRO, "> A note on the side of the page2"], ["> " + TIMBRO, lungo], ["> " + TIMBRO, lungo]]
          and all(x in md for x in CORPI) and "Manuscipt" not in md + scarti and registro.count("\n") <= 1, guai or (md, scarti, registro))
    guai, md, scarti, registro = usciti["asse"]
    esito("il nome di un asse, e le righe di una tabella stampata di traverso, non sono scritte del margine; e una con un segno che il PDF porta senza codice non si scrive a meta'",
          not guai and "> " not in md, guai or md)
    esito("un timbro che il PDF ha come immagine, e che la lettura da' in due pagine, esce dal testo, e si annota", "as a picture" not in md
          and scarti.count("(timbro nel margine di lato): A stamp printed as a picture") == 2, guai or (md, scarti))
    guai, md, scarti, registro = usciti["figura"]
    esito("l'etichetta di un pannello, dentro o fuori dalla figura, le da' il nome ed esce dal testo, e cosi' una scritta breve che sta dentro; una frase, o una "
          "scritta che sta dentro solo in parte, resta; di una pagina bianca non resta niente; la verifica non apre un punto",
          not guai and "![Fig. 2 (a)]" in md and "![Fig. 2 (b)]" in md and "*A*" not in md and "*Fig. 2. The gel after the wash.*" in md and "Water inlet" not in md and "completely blank" not in md
          and "This sentence is inside the box, and it stays." in md and "Schematic:" in md and scarti.count("(scritta dentro una figura)") == 1
          and scarti.count("(sta nel nome della figura)") == 2
          and "(la pagina e' bianca)" in scarti and "testo scartato" not in registro and "zona non usata" not in registro, guai or (md, scarti, registro))
    esito("una figura di cui un'immagine sola prenderebbe il testo della pagina resta divisa, e la verifica lo segnala una volta", registro.count("figura a pezzi") == 1, registro)


print(f"PROVE DI PDF2MD: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

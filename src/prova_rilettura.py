#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di rilettura.py: l'assistente rilegge tutto il testo, e alla persona arrivano le correzioni gia' scritte.

Perche' esiste. Un paragrafo che la rilettura dice giusto non lo guarda piu' nessuno, e una correzione messa nel posto
sbagliato cambia un testo giusto. Se il programma desse per letto un paragrafo che nessuno ha letto, o perdesse una
correzione che non sa collocare, o la desse a un altro paragrafo con lo stesso testo, il documento arriverebbe a «verificato»
con l'errore dentro.

Che cosa prova: come si leggono le risposte dei lettori; dove va una correzione, anche copiata con un «$» di troppo, e che
una che non si sa dove mettere diventa un dubbio; come le pagine si dividono in immagini; quali paragrafi restano da
leggere quando il testo cambia; che una lettura a meta' non vale, ne' quella di un'immagine non aperta; che lo stesso testo in
due posti e' due paragrafi; e, dove ci sono le librerie dei PDF, il giro intero in
chat: la correzione gia' scritta con il suo perche', il «sì», il «salta» che torna alla fine, le parole diverse che vanno
alla sessione, il testo di prima che la persona vuole tenere, fino a «verificato».

Che cosa non prova: quanti errori vede il modello che legge, che si misura con gli errori inseriti; la coda, che ha le sue
prove in prova_go.py.

Uso:  python -I prova_rilettura.py        esce con 1 se una prova non passa
"""
import concurrent.futures
import contextlib
import csv
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import warnings
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
warnings.simplefilter("ignore")
TEMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
T = Path(TEMP.name).resolve()
LAVORO = T / "radice" / "lavoro"
LAVORO.mkdir(parents=True)
# i luoghi di chi lancia la prova non devono arrivare ai programmi
for k in [k for k in os.environ if k.upper().startswith("VERBATIMD_") or k.upper() == "MINERU_HOME"]:
    del os.environ[k]
(T / "luoghi-vuoti.json").write_text("{}", encoding="utf-8")
os.environ.update(VERBATIMD_LUOGHI=str(T / "luoghi-vuoti.json"), VERBATIMD_RADICE=str(T / "radice"),
                  VERBATIMD_LAVORO=str(LAVORO), PYTHONIOENCODING="utf-8")
sys.path.insert(0, str(QUI))
import controllo as C  # noqa: E402
import rilettura as L  # noqa: E402
import riscrivi as R  # noqa: E402
try:
    import pypdfium2  # noqa: F401
except ImportError:
    # due letture sono la stessa se disegnate si vedono uguali, e lo dice la verifica, che importa la libreria dei PDF: qui
    # una finta basta a caricarla, e si toglie subito, perche' le prove che aprono un PDF vero cerchino la vera

    class Finto(types.ModuleType):
        def __getattr__(self, nome):
            return 0
    sys.modules.update({k: Finto(k) for k in ("pypdfium2", "pypdfium2.raw")})
    import verifica  # noqa: F401
    for k in ("pypdfium2", "pypdfium2.raw"):
        del sys.modules[k]

ESITI, A, CHI = [], chr(10), "Ada Neri"


def esito(nome: str, bene, dettaglio="") -> None:
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[:2500].replace(A, A + "      "), flush=True)


# ---------------------------------------------------------------- le risposte dei lettori

def lette_di(*righe: str) -> dict:
    (x := T / "lette-di.txt").write_text(A.join([*righe, "=== FINE"]), encoding="utf-8")
    return L.leggi_letture(x)[0]


f = T / "lettura.txt"
f.write_bytes((r"""=== b001 giusto
=== b002 corretto
PERCHE: la pagina stampa D con pedice l
PRIMA: $D_{1\nu}$ which
DOPO: $D_{\mathrm{l}}$, which
PERCHÉ: manca il richiamo
PRIMA: network.³²,34
DOPO: network.$^{32,34}$
=== b003 corretto
PERCHE: l'etichetta e' della figura
PRIMA: *(b)*
DOPO:
=== b004 dubbio
PERCHE: l'esponente non si legge
=== p:0a1b2c3d giusto
PERCHE: la pagina stampa la virgola
=== p:1b2c3d4e già corretto
=== b005 corretto
PRIMA: senza il suo dopo
una riga che non e' di nessuno
""" + "=== FINE").replace(A, "\r\n").encode("utf-8"))
v, finito = L.leggi_letture(f)
esito("le risposte di un lettore si leggono voce per voce: ogni correzione con il suo perche', il LaTeX com'e', un DOPO vuoto che toglie, e un PRIMA "
      "senza DOPO, o un DOPO senza PRIMA, che non si applica e resta con le sue parole", finito and v["b001"] == {"esito": "giusto", "perche": [], "cambi": [], "refusi": [], "monchi": []}
      and v["b002"]["cambi"] == [{"prima": r"$D_{1\nu}$ which", "dopo": r"$D_{\mathrm{l}}$, which", "perche": "la pagina stampa D con pedice l"},
                                 {"prima": "network.³²,34", "dopo": "network.$^{32,34}$", "perche": "manca il richiamo"}]
      and v["b003"]["cambi"][0]["dopo"] == "" and v["b004"]["perche"] == ["l'esponente non si legge"]
      and v["p:0a1b2c3d"]["esito"] == "giusto" and v["p:1b2c3d4e"]["esito"] == "gia' corretto" and v["b005"]["cambi"] == [] and len(v["b005"]["monchi"]) == 1 and "senza il suo dopo" in v["b005"]["monchi"][0]
      and lette_di("=== b001 corretto", "PERCHE: manca una parola", "DOPO: of the")["b001"]["monchi"] == ["manca una parola (non dice dove va «of the»)"], v)
f.write_text(A.join(["=== b001 corretto", "REFUSO: la pagina stampa r_o, ma la stessa frase dice «the distance r_0»", "PRIMA: r_o", "DOPO: r_0", "PERCHE: la pagina stampa 45", "PRIMA: 46", "DOPO: 45", "PRIMA: a", "DOPO: b",
                     "=== b002 corretto", "PERCHE: una nota", "REFUSO: la parola non esiste", "PRIMA: teh", "DOPO: the", "=== FINE"]), encoding="utf-8")
v, finito = L.leggi_letture(f)
esito("una correzione con REFUSO al posto di PERCHE e' di un errore dell'autore, e quelle che le stanno accanto no", finito and [(c["prima"], c["perche"], c.get("refuso", False)) for x in v.values() for c in x["cambi"]] == [
    ("r_o", "la pagina stampa r_o, ma la stessa frase dice «the distance r_0»", True), ("46", "la pagina stampa 45", False), ("a", "", False), ("teh", "la parola non esiste; una nota", True)], v)
f.write_text(A.join(["=== b001 corretto", "REFUSO: la parola non esiste", "PERCHE: la pagina stampa teh", "PRIMA: teh", "DOPO: the", "PERCHE: la pagina stampa 45", "PRIMA: 46", "DOPO: 45", "=== p:0a1b2c3d giusto", "REFUSO: la pagina stampa absorbtion",
                     "=== p:1b2c3d4e giusto", "PERCHE: come la pagina", "=== FINE"]), encoding="utf-8")
v, finito = L.leggi_letture(f)
esito("chi scrive REFUSO e poi PERCHE per la stessa correzione ha detto un refuso, con tutte e due le ragioni; e di una voce giusta la riga REFUSO dice che sbaglia la pagina", finito and [(c["prima"], c["perche"], c.get("refuso", False)) for c in v["b001"]["cambi"]] == [
    ("teh", "la parola non esiste; la pagina stampa teh", True), ("46", "la pagina stampa 45", False)] and v["p:0a1b2c3d"]["refusi"] == ["la pagina stampa absorbtion"] and v["p:1b2c3d4e"]["refusi"] == [] and v["b001"]["refusi"] == [], v)
v = lette_di("=== b001 corretto", "REFUSO: la pagina stampa «absorbtion»", "REFUSO: la pagina stampa «teh»", "PERCHE: la pagina stampa 45", "PRIMA: 46", "DOPO: 45", "=== b002 corretto", "REFUSO: la frase dice «the distance r₀»", "PERCHE: la pagina stampa o", "PRIMA: $r_{o}$", "DOPO: $r_{0}$")
esito("di piu' righe REFUSO valgono tutte, e una che cita un'altra parola da quella che la correzione dopo di lei cambia non e' di quella; una che cita il suo simbolo si'",
      (v["b001"]["refusi"], [(c["perche"], c.get("refuso")) for c in v["b001"]["cambi"]], v["b002"]["refusi"], [c.get("refuso") for c in v["b002"]["cambi"]]) == (
          ["la pagina stampa «absorbtion»", "la pagina stampa «teh»"], [("la pagina stampa 45", None)], [], [True]), v)
DUE_VOLTE = {
    "corretto, e poi giusto": (("corretto", "PERCHE: la pagina stampa 45", "PRIMA: 46", "DOPO: 45"), ("giusto",), ("corretto", 1, [])),
    "giusto, e poi corretto": (("giusto", "PERCHE: come la pagina"), ("corretto", "PERCHE: la pagina stampa 45", "PRIMA: 46", "DOPO: 45"), ("corretto", 1, [])),
    "due volte la stessa correzione": (("corretto", "PRIMA: 46", "DOPO: 45"), ("corretto", "PRIMA: 46", "DOPO: 45"), ("corretto", 1, [])),
    "due correzioni diverse": (("corretto", "PRIMA: 46", "DOPO: 45"), ("corretto", "PRIMA: teh", "DOPO: the"), ("corretto", 2, [])),
    "un dubbio, e poi giusto": (("dubbio", "PERCHE: l'esponente non si legge"), ("giusto",), ("dubbio", 0, ["l'esponente non si legge"])),
    "un dubbio con la sua correzione, e poi un'altra": (("dubbio", "PERCHE: non si legge", "PRIMA: 3", "DOPO: 8"), ("corretto", "PRIMA: 46", "DOPO: 45"), ("corretto", 1, ["non si legge (forse «3» diventa «8»)"]))}
avute_ = {k: (y := lette_di(f"=== b001 {a[0]}", *a[1:], "=== b002 giusto", f"=== b001 {b[0]}", *b[1:])["b001"]) and (y["esito"], len(y["cambi"]), L.che_cosa_dice(y, "of 46 teh 3")[2]) for k, (a, b, _) in DUE_VOLTE.items()}
esito("di una voce scritta due volte vale tutto cio' che il lettore ne ha detto: " + ", ".join(DUE_VOLTE), avute_ == {k: x[2] for k, x in DUE_VOLTE.items()}, avute_)
SOTTO_ = {"un commento sotto una correzione, con il PRIMA a capo": (("PRIMA:", "old", "DOPO: new", "(nota)"), [("old", "new")], 0), "un testo nuovo sotto un DOPO vuoto": (("PRIMA: the old text", "DOPO:", "the new text"), [], 1),
          "tutti e due a capo": (("PRIMA:", "old", "DOPO:", "new"), [], 1), "due righe per due": (("PRIMA: a", "b", "DOPO: c", "d", "nota"), [], 1), "un PRIMA di due righe, e un commento": (("PRIMA: the", "the gel", "DOPO: the gel", "(la parola è doppia)"), [], 1), "un DOPO vuoto, e basta": (("PRIMA: the the", "DOPO:"), [("the the", "")], 0)}
avute_ = {k: (y := lette_di("=== b001 corretto", *righe_)["b001"]) and ([(c["prima"].strip(), c["dopo"].strip()) for c in y["cambi"]], len(y["monchi"])) for k, (righe_, *_) in SOTTO_.items()}
note_ = lette_di("=== b001 corretto", "PRIMA: 46", "DOPO: 45", "prima nota", "seconda nota")["b001"]["cambi"][0]["perche"]
esito("cio' che un lettore scrive sotto un DOPO nel testo non entra, e non si perde; se il DOPO e' vuoto non si sa se toglie, e resta un dubbio: " + ", ".join(SOTTO_),
      avute_ == {k: (x, n) for k, (_, x, n) in SOTTO_.items()} and "prima nota seconda nota" in note_
      and "«c d nota»" in lette_di("=== b001 corretto", *SOTTO_["due righe per due"][0])["b001"]["monchi"][0], (avute_, note_))
# un paragrafo pieno di vecchie correzioni di una regola, e una nuova
vecchie_ = [{"esito": "correggi", "prima": f"$x_{{{i}}}$ , con", "dopo": f"$x_{{{i}}}$, con", "pagina": "4", "chi": "regola fissa: spazio"} for i in range(12)]
nuova_, testo_ = {"esito": "correggi", "prima": "the gel .", "dopo": "the gel.", "pagina": "4", "chi": "regola fissa: spazio"}, " ".join(x["dopo"] for x in vecchie_)
vero_, L.persona.Registro = L.persona.Registro, lambda f: types.SimpleNamespace(righe=[*vecchie_, nuova_])
trovate_ = [L.prima_delle_regole(Path("."), "", testo_ + " and the gel.", {"4"}, {L.impronta(x)}) for x in (testo_ + " and the gel .", "un altro testo")]
L.persona.Registro = vero_
esito("di un paragrafo con molte vecchie correzioni di una regola si ritrova com'era prima dell'ultima; se non si riesce a dirlo torna da leggere, e nessuno lo dice approvato",
      trovate_ == [(testo_ + " and the gel .", True), ("", False)], trovate_)
DICONO = {"«absorbtion» è un refuso, «colour» non è un refuso": True, "la pagina è senza refusi, salvo «teh»": True, "non è un refuso isolato: «teh» sta scritto due volte": True, "None of the dictionaries has «absorbtion»": True,
          "no, «absorbtion» non esiste": True, "none": False, "nessun refuso dell'autore": False, "nessuno.": False, "nessuno": False, "«absorbtion» non è una parola, è un refuso; altrove «absorption»": True, "la parola «absorbtion» non c'è nei dizionari, è un refuso": True, "«wihch» non ha senso, è un refuso": True,
          "«absorbtion» non è della lettura ma un refuso dell'autore": True, "«no» al posto di «not»: la pagina stampa «no»": True, "non c'è nessun refuso": False, "non si tratta di un refuso": False, "senza refusi": False, "No.": False, "nessun refuso: la pagina stampa la virgola": False, "non è un refuso dell'autore, è la lettura": False, "non vedo nessun refuso": False, "non esiste la parola «absorbtion»": True,
          "non è una parola: «absorbtion»": True, "manca la parola «non»": True, "la pagina stampa «no refuso»": True,
          "no, la pagina stampa la lettera greca, come il testo": False, "-": False, "n/a": False, "la pagina non ha un refuso": False, "non e' un refuso": False, "nessun dizionario porta «absorbtion»": True, "non so se è un refuso: la pagina stampa «teh»": True}
DICONO |= dict.fromkeys(("nessun refuso nella pagina", "nessun refuso da segnalare", "nessun refuso trovato", "non ci sono refusi nel paragrafo", "nessun refuso stampato", "None found", "nessun refuso dell'autore, la pagina stampa come il testo"), False)
DICONO |= dict.fromkeys(("n/a: la pagina è giusta", "n/a, la pagina stampa come il testo", "N/A - la pagina stampa come il testo", "n/a (la pagina è giusta)", "n.d. la pagina non si legge", "niente da segnalare", "nessun errore", "non ce ne sono", "non c'è", "non applicabile", "no errors"), False)
DICONO["n/a, l'errore è della lettura"] = None
DICONO |= dict.fromkeys(("nessun refuso nel testo", "nessun errore di stampa", "non è un errore dell'autore", "non lo è", "no typo", "- nessuno", "n.d."), False)
DICONO |= dict.fromkeys(("(p. 4) la pagina stampa r_o, la definizione dice r_0", "- la pagina stampa teh al posto di the", "-5 °C stampato al posto di 5 °C, come dice la tabella", "$(a+b)$ al posto di $(a-b)$", "Na: la pagina stampa Na al posto di K",
                         "Nd(III) stampato al posto di Nd(II)", "la parola «absorbtion» non esiste, refuso dell'autore", "la pagina stampa «absorbtion», che non esiste: refuso dell'autore", "la pagina stampa 5 mm e non 5 cm, refuso dell'autore"), True)
# un no, e non si sa se tutta la riga dica di no
DICONO |= dict.fromkeys(("nessun refuso nel testo: la pagina stampa 45 al posto di 46", "nessun refuso nel testo, la pagina stampa teh", "nessun refuso: è un refuso della lettura", "«absorbtion» non è della lettura ma un refuso dell'autore", "No, «absorbtion» non c'è in nessun dizionario", "no: la pagina stampa «teh», che è un errore", "la pagina non ha refusi, ma stampa «absorbtion»", "senza refusi, solo «absorbtion»", "«teh» non è un refuso. «absorbtion» invece sì",
                         "non è un refuso ma la grafia dell'autore", "non è un refuso: il testo è sbagliato, la pagina è giusta", "no: è sbagliata la lettura, la pagina stampa «gel»", "no, la pagina stampa la parola due volte, come il testo",
                         "la pagina è senza refusi, salvo «teh»", "non è un refuso isolato: «teh» sta scritto due volte", "no, «absorbtion» non esiste", "«absorbtion» è un refuso, «colour» non è un refuso", "non so se è un refuso: la pagina stampa «teh»"))
dette_ = {t: lette_di("=== p:0a1b giusto", f"REFUSO: {t}")["p:0a1b"] for t in DICONO}
lette_cosi = {t: True if x["refusi"] else None if x["monchi"] else False for t, x in dette_.items()}
esito("una riga REFUSO vale un refuso, o un no, solo se lo dice tutta; se no le sue parole arrivano alla persona come un dubbio, e non si perdono: " + "; ".join(DICONO),
      lette_cosi == DICONO and all(x["perche"] == [t] for t, x in dette_.items()) and all(len(L.che_cosa_dice(x, "")[2]) == (DICONO[t] is None) for t, x in dette_.items()), {t: (x, DICONO[t]) for t, x in lette_cosi.items() if x != DICONO[t]})
y_ = lette_di("=== b001 corretto", "REFUSO: non è un refuso: il testo è sbagliato, la pagina è giusta", "PRIMA: teh", "DOPO: the", "=== b002 corretto", "PERCHE: p1", "PRIMA: 1", "DOPO: 2", "PERCHE: p2", "DOPO: x", "la nota di p2")
esito("una correzione con una riga REFUSO dubbia entra come una correzione, e non come un refuso; e un commento sotto un DOPO che non dice dove va resta con lui",
      "refuso" not in y_["b001"]["cambi"][0] and len(y_["b001"]["monchi"]) == 1 and y_["b002"]["cambi"][0]["perche"] == "p1" and "la nota di p2" in y_["b002"]["monchi"][0], y_)
TESTO_ = "The ratio $p = r_o / z_o$ is that of the 46 beads."
SUO, ALTRO = {"prima": "$p = r_o / z_o$", "dopo": "$p = r_0 / z_0$", "perche": "la frase dice zero", "refuso": True, "modello": "uno"}, {"prima": "r_o / z_o", "dopo": "r_0 / z_0", "perche": "la pagina stampa zero"}
NUMERO_ = {"prima": "46", "dopo": "45", "perche": "la pagina stampa 45"}
visti = L.refusi_detti([[ALTRO, NUMERO_], [SUO]]), L.refusi_detti([[ALTRO], [NUMERO_]])
esito("cio' che un lettore dice un refuso si tiene con le sue parole, anche se nel testo entra la correzione dell'altro", visti == ([{k: SUO[k] for k in ("prima", "dopo", "perche", "modello")}], []), visti)
MANDATI = {x: (QUI.parent / ".claude" / "agents" / f"{x}.md").read_text(encoding="utf-8") for x in L.LETTORI}
esito("i mandati dei due lettori e le istruzioni dicono di un refuso la stessa cosa: si propone, detto come tale", all("refuso dell'autore: si propone" in x and "resta com'è" not in x for x in MANDATI.values())
      and "Un refuso dell'autore si propone" in L.ISTRUZIONI and "la pagina stampa un refuso dell'autore, e il testo ha già la forma giusta, è `giusto`, con REFUSO" in L.PUNTI, {k: [r for r in x.split(A) if "refuso" in r] for k, x in MANDATI.items()})
f.write_text("=== b001 giusto\n=== b002 cor", encoding="utf-8")
v, finito = L.leggi_letture(f)
esito("un file a meta' non e' finito, e porta le sole voci intere", not finito and list(v) == ["b001"], v)

# ---------------------------------------------------------------- dove va una correzione
CASI = {
    "tale e quale": ("The gas fraction f1 grows.", [("f1 grows", "fl grows")], "The gas fraction fl grows.", 0),
    "a meno degli spazi": ("the  bulk\ndiffusivity Dv", [("the bulk diffusivity Dv", "the bulk diffusivity $D_v$")], "the bulk diffusivity $D_v$", 0),
    "un pezzo di formula copiato con i suoi «$»": (r"as $D_e = D_{1}\times \rho_{\nu}$ respectively", [(r"$D_{1}\times \rho_{\nu}$ respectively", r"$D_{l}\times \rho_{l}$, respectively")],
                                                  r"as $D_e = D_{l}\times \rho_{l}$, respectively", 0),
    "una correzione fra «$» dentro una formula aperta": (r"so $r_p, \phi_{1}, \phi_g$ are", [(r"\phi_{1}", r"$\phi_{l}$")], r"so $r_p, \phi_{l}, \phi_g$ are", 0),
    "un pezzo che c'e' due volte": ("x = 2 and x = 2", [("x = 2", "x = 3")], "x = 2 and x = 2", 1),
    "un pezzo che c'e' due volte, una sopra l'altra": ("| 5 | 0 | 0 | 0 |", [("| 0 | 0 |", "| 0 | 1 |")], "| 5 | 0 | 0 | 0 |", 1),
    "un pezzo che non c'e'": ("x = 2", [("y = 2", "y = 3")], "x = 2", 1),
    "un pezzo tolto": ("*(b)* Figure 2. The gel.", [("*(b)*", "")], "Figure 2. The gel.", 0),
    "due correzioni, la seconda sul testo della prima": ("a b c", [("a b", "a, b"), ("b c", "b; c")], "a, b; c", 0),
    "due correzioni sullo stesso pezzo, tutte e due sul testo di partenza": ("of $M_{W}, M_{D}$ and PDI", [("M_{D}$ and PDI", "M_{n}$ and PDI"), ("$M_{W}, M_{D}$ and PDI", "$M_{W}, M_{n},$ and PDI")],
                                                                            "of $M_{W}, M_{n},$ and PDI", 0),
    "due correzioni sullo stesso pezzo che non dicono lo stesso": ("of $M_{W}, M_{D}$ and PDI", [("M_{D}$ and PDI", "M_{n}$ and PDI"), ("$M_{W}, M_{D}$ and PDI", "$M_{W}, M_{m},$ and PDI")],
                                                                   "of $M_{W}, M_{n}$ and PDI", 1),
    "due correzioni accanto, la seconda con dentro anche la prima": ("a bath of 20 F was", [("of 20", "of −20"), ("20 F", "−20 C")], "a bath of −20 C was", 0),
    "una correzione scritta sul testo gia' corretto": ("the f1 grows fast", [("f1 grows", "fl grows"), ("fl grows fast", "fl grows faster")], "the fl grows faster", 0),
    "due celle accanto che diventano uguali": ("| l.0 | 1.O | 7 |", [("l.0", "1.0"), ("1.O", "1.0")], "| 1.0 | 1.0 | 7 |", 0),
    "due parole accanto che diventano uguali": ("hgih hih bed", [("hgih", "high"), ("hih bed", "high bed")], "high high bed", 0),
    "tre celle accanto, copiate con quella vicina": ("| 1O | l0 | IO |", [("| 1O |", "| 10 |"), ("l0 | IO", "10 | 10")], "| 10 | 10 | 10 |", 0),
    "lo stesso numero perso, rimesso due volte": ("| 1 | 3 |", [("| 1 |", "| 1 | 2 |"), ("| 3 |", "| 2 | 3 |")], "| 1 | 2 | 3 |", 0),
    "due celle scambiate": ("| $k$ | W/m | 0.11 |", [("| $k$ | W/m |", "| W/m | $k$ |")], "| W/m | $k$ | 0.11 |", 0),
    "niente da cambiare": ("a b", [("a b", "a b")], "a b", 1)}
storti = {}
for nome, (testo, cambi, atteso, fuori) in CASI.items():
    nuovo, dentro, persi = L.con_i_cambi(testo, [{"prima": a, "dopo": b, "perche": ""} for a, b in cambi])
    if nuovo != atteso or len(persi) != fuori:
        storti[nome] = (nuovo, atteso, len(persi))
esito("una correzione entra al suo posto o non entra: " + ", ".join(CASI), not storti, storti)

# ---------------------------------------------------------------- piu' lettori dello stesso paragrafo
def c_(prima: str, dopo: str, perche: str = "") -> dict:
    return {"prima": prima, "dopo": dopo, "perche": perche}


T0 = r"the CaCl2 gel, 3.14 kPa at 1428 cm and the the wash of $D_{1}$ which grows"
DUE = {
    "lo stesso errore, copiato in due modi": ([c_("$D_{1}$ which", r"$D_{l}$, which")], [c_("$D_{1}$", r"$D_{\mathrm{l}}$"), c_("which grows", "which grows")],
                                              r"the CaCl2 gel, 3.14 kPa at 1428 cm and the the wash of $D_{l}$, which grows", 0),
    "due errori lontani, uno per lettore": ([c_("1428", "1482")], [c_("CaCl2 gel", "CaCl₂ gel")], T0.replace("1428", "1482").replace("CaCl2", "CaCl₂"), 0),
    "due errori vicini nella stessa frase copiata": ([c_("gel, 3.14 kPa", "gel, 31.4 kPa")], [c_("gel, 3.14 kPa", "gel, 3.14 mPa")], T0.replace("3.14 kPa", "31.4 mPa"), 0),
    "un numero letto in due modi": ([c_("3.14", "3.41")], [c_("3.14", "8.14")], T0.replace("3.14", "3.41"), 1),
    "l'errore lo vede solo il secondo": ([], [c_("the the", "the")], T0.replace("the the", "the"), 0),
    "uno toglie, l'altro corregge": ([c_("the the wash", "the wash")], [c_("1428 cm", "1428 mm")], T0.replace("the the", "the").replace("1428 cm", "1428 mm"), 0),
    "la stessa parola ripetuta, tolta la prima o la seconda": ([c_("and the the wash", "and the wash")], [c_("the the wash of", "the wash of")], T0.replace("the the", "the"), 0),
    "la stessa virgola, prima e dopo il «$»": ([c_("$D_{1}$ which", "$D_{1},$ which")], [c_("$D_{1}$ which", "$D_{1}$, which")], T0.replace("$D_{1}$ which", "$D_{1},$ which"), 0),
    "lo stesso pedice, con il suo carattere e in LaTeX": ([c_("CaCl2", "CaCl₂")], [c_("CaCl2", r"$\mathrm{CaCl_2}$")], T0.replace("CaCl2", "CaCl₂"), 0),
    "un apice contro un pedice": ([c_("1428 cm", "$1428^{2}$ cm")], [c_("1428 cm", "$1428_{2}$ cm")], T0.replace("1428 cm", "$1428^{2}$ cm"), 1),
    "un pedice contro nessun livello": ([c_("$D_{1}$", "$D_{l}$")], [c_("$D_{1}$", "$Dl$")], T0.replace("$D_{1}$", "$D_{l}$"), 1),
    "la stessa correzione su un tratto piu' largo": ([c_("1428 cm", "$14^{28}$ cm")], [c_("1428 cm and", r"$14^{28}\,\mathrm{cm}$ and")], T0.replace("1428 cm", "$14^{28}$ cm"), 0),
    "un'altra correzione su un tratto piu' largo": ([c_("1428 cm", "$14^{28}$ mm")], [c_("1428 cm and", r"$14^{28}\,\mathrm{km}$ and")], T0.replace("1428 cm", "$14^{28}$ mm"), 1),
    "la stessa correzione, e l'unita' accanto che vede uno solo": ([c_("1428 cm", "$14^{28}$ cm")], [c_("1428 cm and", r"$14^{28}\,\mathrm{mm}$ and")],
                                                                  T0.replace("1428 cm", r"$14^{28}\,\mathrm{mm}$"), 0),
    "nessuno dei due": ([], [], T0, 0)}
storti = {}
for nome, (uno_, due_, atteso, quanti) in DUE.items():
    nuovo, entrate, fuori, diversi, conta_ = L.fondi(T0, [uno_, due_])
    if nuovo != atteso or len(diversi) != quanti or fuori and nome != "lo stesso errore, copiato in due modi":
        storti[nome] = (nuovo, atteso, diversi, fuori)
_, _, _, _, conta_ = L.fondi(T0, [[c_("1428", "1482"), c_("3.14", "3.41")], [c_("at 1428", "at 1482"), c_("CaCl2", "CaCl₂")]])
esito("due lettori: " + ", ".join(DUE) + "; e si conta che cosa hanno visto tutti e che cosa uno solo", not storti and dict(conta_) == {"tutti": 1, "uno_solo": 2}, (storti, conta_))

# due lettori che cambiano la stessa cosa, e uno anche quella accanto: il testo la porta una volta; dove non e' certo resta com'era del primo, e
# decide la persona. Lo stesso se il primo e' l'altro
UNA_VOLTA = {
    "una cella persa, e quella accanto": ("| a | 1 | 3 |", ("| 1 | 3 |", "| 1 | 2 | 4 |"), ("| 1 | 3 |", "| 1 | 2 | 3 |"), "| a | 1 | 2 | 4 |"),
    "una cella persa, e ognuno ne corregge un'altra": ("| 1 | 3 |", ("| 1 | 3 |", "| 1 | 2 | 4 |"), ("| 1 | 3 |", "| 0 | 2 | 3 |"), None),
    "una parola persa, e il numero accanto": ("heated to 800 K", ("to 800 K", "to about 300 K"), ("heated to 800", "heated to about 800"), "heated to about 300 K"),
    "una ripetizione tolta, e la parola dopo": ("the the wash of gel", ("the the wash", "the wasp"), ("the the wash", "the wash"), "the wasp of gel"),
    "due celle uguali, corrette una per uno": ("| a | 0 | 0 | b |", ("| a | 0 |", "| a | 7 |"), ("| 0 | b |", "| 2 | b |"), "| a | 7 | 2 | b |"),
    "una parola corretta, e la virgola accanto": ("the D1 which", ("D1 which", "$D_{l}$ which"), ("D1 which", "D1, which"), "the $D_{l}$, which"),
    "un numero, e un apice accanto": ("of 10 W here", ("10 W", "1000 W"), ("10 W", "10$^{3}$ W"), None),
    "una parola che uno toglie e l'altro cambia": ("part of of the gel", ("of of the", "of the"), ("of of the", "of all the"), None),
    "una cella ripetuta tolta da una fila di tre, e una rimessa in mezzo": ("| 1 | 8 | 8 | 8 | 4 |", ("| 1 | 8 | 8 | 8 |", "| 1 | 8 | 8 |"), ("| 8 | 8 | 8 | 4 |", "| 8 | 8 | 5 | 8 | 4 |"), None),
    "due celle scambiate, e una letta in un altro modo": ("| a | b | 5 |", ("| a | b |", "| b | a |"), ("| a | b |", "| c | b |"), None)}
storti = {}
for nome, (testo, uno_, due_, atteso) in UNA_VOLTA.items():
    for x, y in ((uno_, due_), (due_, uno_)):
        nuovo, _, fuori, diversi, _ = L.fondi(testo, [[c_(*x)], [c_(*y)]])
        if nuovo != (atteso or testo.replace(*x)) or fuori or len(diversi) != (atteso is None):
            storti[nome, x] = (nuovo, atteso, diversi, fuori)
esito("cio' che due lettori cambiano tutti e due il testo lo porta una volta sola, e dove non e' certo lo decide la persona: " + ", ".join(UNA_VOLTA), not storti, storti)
comune_ = L.fondi("| 5 | 1 | 8 | 8 | 1 | 4 |", [[c_("| 5 | 1 |", "| 5 | 7 |"), c_("| 1 | 8 | 8 |", "| 1 | 8 |")], [c_("| 1 | 4 |", "| 9 | 4 |"), c_("| 5 | 1 | 8 |", "| 5 | 7 | 8 |")]])
esito("cio' che i due cambiano allo stesso modo e' deciso, e non fa un dubbio di cio' che ognuno corregge accanto", comune_[0] == "| 5 | 7 | 8 | 9 | 4 |" and not comune_[2] and not comune_[3], comune_)

import random  # noqa: E402
caso, PAROLE_ = random.Random(19), [f"parola{k:02d}" for k in range(40)]
persi = 0
for _ in range(1000):
    posti_ = sorted(caso.sample(range(40), 6))
    vista = [[k for k in posti_ if caso.random() < 0.7] for _ in range(2)]
    # ogni lettore copia intorno all'errore quanto vuole, senza prendere un altro errore che non ha visto
    def suoi(quali):
        out = []
        for k in quali:
            a, b = k, k + 1
            while a > 0 and a - 1 not in posti_ and caso.random() < 0.5:
                a -= 1
            while b < 40 and b not in posti_ and caso.random() < 0.5:
                b += 1
            out.append(c_(" ".join(PAROLE_[a:b]), " ".join(f"giusta{j}" if j == k else PAROLE_[j] for j in range(a, b))))
        return out
    nuovo, _, fuori, diversi, _ = L.fondi(" ".join(PAROLE_), [suoi(vista[0]), suoi(vista[1])])
    persi += bool(fuori or diversi) or nuovo != " ".join(f"giusta{j}" if j in vista[0] + vista[1] else p for j, p in enumerate(PAROLE_))
esito("su mille coppie di lettori a caso il testo porta le correzioni dell'uno e dell'altro, tutte e nessun'altra", persi == 0, persi)

# lo stesso con le parole e le celle perse, di troppo, ripetute e storte, in un testo dove le stesse parole tornano: cio' che non e' certo puo'
# essere un dubbio, ma un testo storto senza un dubbio no
def coppia(caso, parole: list[str], separa: str) -> tuple:
    giusto = [caso.choice(parole)]
    while len(giusto) < 20:
        giusto.append(caso.choice([w for w in parole if w != giusto[-1]]))
    posti_, stampa, storto = caso.sample(range(1, 19), 4), {}, {}
    for k, w in enumerate(giusto):
        nuova = f"{7000 + 13 * k}"
        stampa[k], storto[k] = caso.choice([([nuova], [w]), ([w], [w, nuova]), ([w, nuova], [w]), ([w], [w, w]), ([w], [caso.choice([p for p in parole if p != w])])]) if k in posti_ else ([w], [w])

    def scrivi(visti, a=0, b=20) -> str:
        return separa.join(w for k in range(a, b) for w in (stampa if k in visti else storto)[k])

    def corregge(k: int) -> dict:
        a, b = max(0, k - caso.randrange(3)), min(20, k + 1 + caso.randrange(3))
        while L.posto_di(scrivi(()), scrivi((), a, b)) is None:
            a, b = max(0, a - 1), min(20, b + 1)
        return c_(scrivi((), a, b), scrivi((k,), a, b))
    visti = [[k for k in posti_ if caso.random() < 0.7] for _ in range(2)]
    return scrivi(()), [[corregge(k) for k in v] for v in visti], scrivi(visti[0] + visti[1])


muti, dubbi_, altro_caso = [], 0, random.Random(5)
for n in range(1500):
    testo, letture_, atteso = coppia(altro_caso, *(("the gel of a salt and water in at".split(), " ") if n % 2 else ("0 1 2 3 5 10 0.5".split(), " | ")))
    nuovo, _, fuori, diversi, _ = L.fondi(testo, letture_)
    dubbi_ += bool(fuori or diversi)
    if nuovo != atteso and not (fuori or diversi):
        muti.append((testo, letture_, nuovo, atteso))
esito("su millecinquecento coppie con parole e celle tolte, aggiunte e ripetute nessun testo e' storto senza un dubbio, e i dubbi sono pochi", not muti and dubbi_ < 30,
      (len(muti), dubbi_, muti[:1]))

# lo stesso con le formule: di ogni errore piu' forme giuste, che si vedono uguali, e una sbagliata
FORME = {"CaCl2": ["CaCl₂", r"$\mathrm{CaCl_2}$", r"$\mathrm{CaCl}_{2}$", "CaCl²"], "10 3": ["$10^{3}$", "10³", "$10^3$", "103"],
         "kg-1": [r"$\mathrm{kg}^{-1}$", "kg⁻¹", r"$\mathrm{kg^{-1}}$", r"$\mathrm{kg_{-1}}$"], "$D_{1}$": ["$D_{l}$", r"$D_{\mathrm{l}}$", "$D_l$", "$D_{i}$"],
         "text8,14": ["text$^{8,14}$", "text⁸,¹⁴", "text$^{8, 14}$", "text$_{8,14}$"]}
storti = []
for _ in range(600):
    testo_, posti_ = [], {}
    for errore in caso.sample(list(FORME), 5):
        testo_ += [PAROLE_[len(testo_)], PAROLE_[len(testo_) + 1]]
        posti_[len(testo_)] = errore
        testo_.append(errore)
    testo_.append("fine")
    scelte = [{k: FORME[e][caso.randrange(4)] for k, e in posti_.items() if caso.random() < 0.7} for _ in range(2)]

    def sue(scelta):
        out = []
        for k, giusto in scelta.items():
            # il lettore copia attorno quanto vuole, e puo' chiudere la parola dopo nella sua formula
            a, b = k - caso.randrange(3), k + 1 + caso.randrange(2)
            out.append(c_(" ".join(testo_[a:b]), " ".join(testo_[a:k] + [giusto] + testo_[k + 1:b])))
        return out
    nuovo, _, fuori, diversi, _ = L.fondi(" ".join(testo_), [sue(x) for x in scelte])
    atteso = " ".join(scelte[0].get(k, scelte[1].get(k, p)) for k, p in enumerate(testo_))
    contro = sum(k in scelte[1] and (FORME[posti_[k]].index(x) == 3) != (FORME[posti_[k]].index(scelte[1][k]) == 3) for k, x in scelte[0].items())
    if nuovo != atteso or len(diversi) != contro or fuori or L.lascia_aperto(nuovo) != (0, 0):
        storti.append((" ".join(testo_), scelte, nuovo, diversi))
esito("e lo stesso con le formule: due forme che si vedono uguali sono una correzione, un livello diverso e' un dubbio, e nessuna formula resta aperta",
      not storti, (len(storti), storti[:2]))

FATTE = {
    "il pezzo giusto c'e' solo senza l'apice": (("y", r"$\mathrm{kg}^{-1}$"), "5 kg-1 of salt", "5 kg-1 of salts", False),
    "il pezzo giusto c'era gia' in un altro posto": (("CaCl2", "CaCl₂"), "CaCl₂ here, CaCl2 there", "CaCl₂ here, CaCl2 there.", False),
    "l'ha scritto l'altro lettore, in un altro modo": (("x", "$M_{n}$, and"), "One x = 2.", "One $M_{n},$ and", True),
    "una parola da togliere che c'e' ancora": (("the the", ""), "the the gel", "the the gels", False),
    "una parola doppia, che l'altro lettore ha tolto in uno dei due posti": (("the the", "the"), "the the gel of the the wash", "the gel of the the wash", False),
    "un pezzo sbagliato che c'era due volte, e una c'e' ancora": (("O.35", "0.35"), "| O.35 | 2.5 | O.35 |", "| O.35 | 2.5 | 0.35 |", False), "lo stesso, corretto due volte": (("O.35", "0.35"), "| O.35 | 2.5 | O.35 |", "| 0.35 | 2.5 | 0.35 |", True),
    "un meno perso in due posti, e corretto in uno": (("3.5", "−3.5"), "| a | 3.5 | b | 3.5 |", "| a | −3.5 | b | 3.5 |", False), "lo stesso, in tutti e due": (("3.5", "−3.5"), "| a | 3.5 | b | 3.5 |", "| a | −3.5 | b | −3.5 |", True),
    "un'unita' persa in due posti": (("15", "15 kg"), "15 and 15", "15 kg and 15", False), "due pezzi che stavano in due posti, e una loro parola sbagliata c'e' ancora": (("IO tbe", "IO the"), "IO tbe IO tbe", "IO the 10 tbe", False), "un pezzo piu' lungo, che lo porta": (("gel", "gels"), "gelatin gel and gel", "gelatin gels and gels", True),
    "da togliere, e nel testo non c'e'": (("un pezzo", ""), "a b", "a b c", False),
    "il pezzo sbagliato c'e' ancora, e il giusto l'ha scritto un'altra correzione": (("1.O", "1.0"), "| l.0 | 1.O |", "| 1.0 | 1.O |", False),
    "ne e' entrata solo una parte": (("fow flpw", "flow flow"), "the folw fow flpw", "the flow flow flpw", False),
    "il pezzo giusto c'e' solo dentro un altro numero": (("7 bead", "12 7 bead"), "film 7 time film 7 bead heat", "film 7 time 2012 7 bead heat", False),
    "aggiunge accanto a cio' che c'e'": (("gel", "the gel"), "of gel is", "of the gel is", True)}
storti = {k: v for k, ((p, q), vecchio, nuovo, v) in FATTE.items() if L.gia_fatta({"prima": p, "dopo": q}, vecchio, nuovo) != v}
esito("una correzione che non si sa dove mettere si scarta solo se l'altro lettore l'ha fatta: " + ", ".join(FATTE), not storti, storti)
storti = {}
# la scritta stava in testa alla coda di un capoverso: tolta lei, la coda si e' unita alla prima meta', e la stessa scritta sta anche altrove, con la data giusta
W_ = "16136829, 2024, 37, Downloaded from the library on [2/1/12/2026]. See the Terms, by the License"
CODA_, UNITO_, NOTA_ = W_ + " collection, and fog capturing, within arid areas.[9]", "Water is of the areas, as rain collection, and fog capturing, within arid areas.$^{[9]}$", W_.replace("2/1/12", "21/12")
UNITE = {"la scritta e la parola dopo": ((W_ + " collection, and fog", "collection, and fog"), UNITO_, True), "la sola data": (("[2/1/12/2026]", "[21/12/2026]"), UNITO_, True), "la data e cio' che le sta accanto": (("on [2/1/12/2026]. See", "on [21/12/2026]. See"), UNITO_, True),
         "un altro errore, che c'e' ancora": (("within arid", "in arid"), UNITO_, False), "al posto della scritta c'e' altro": ((W_ + " collection", "collection"), UNITO_.replace("rain collection", W_[:30] + " callection"), False),
         "la scritta e' ancora li', con un'altra data": ((W_ + " collection, and fog", "collection, and fog"), NOTA_ + " collection, and fog capturing, within arid areas.[9]", False),
         "una parola corta in testa, cambiata in un altro modo": (("16136829,", ""), "1613682O, 2024, 37, Downloaded from it", False)}
storti.update({k: x for k, ((p, q), ora_, x) in UNITE.items() if L.non_c_e_piu({"prima": p, "dopo": q}, CODA_, [ora_, NOTA_]) != x})
CORTE = {"una lettera di troppo, e adesso un'altra": (("O 2 of it", "2 of it"), "O 2 of it here", "0 2 of it here", False), "una parola di troppo fra due, e adesso un'altra": (("1 O 2", "1 2"), "a 1 O 2 b", "a 1 0 2 b", False),
         "la stessa, tolta": (("1 O 2", "1 2"), "a 1 O 2 b", "a 1 2 b", True), "una cifra, corretta in un'altra": (("46", "45"), "It is 46 mm.", "It is 47 mm.", False),
         "una parola di troppo, il paragrafo diviso li', e adesso un'altra": (("45 heat", "heat"), "2012 dry 45 heat 2012 pore bead mass size.", "2012 dry // gel heat 2012 pore bead mass size.", False),
         "il pezzo e cio' che gli stava accanto, che non si sa dove siano": (("46", "45"), "The gel is dry. It is 46 mm. The end.", "The gel is dry.", False)}
storti.update({k: x for k, ((p, q), era_, ora_, x) in CORTE.items() if L.non_c_e_piu({"prima": p, "dopo": q}, era_, ora_.split(" // ")) != x})
esito("di un pezzo uscito dal testo non c'e' piu' niente da correggere solo se le parole che aveva accanto stanno come la correzione le voleva: " + ", ".join([*UNITE, *CORTE]), not storti, storti)
TOLTE_ = {"al suo posto c'e' un'altra parola": (("Layer cold", "Layer"), "the Layer cold rate is", "the Layer gel rate is", True), "tolta": (("Layer cold", "Layer"), "the Layer cold rate is", "the Layer rate is", False),
          "da sola, e al suo posto un'altra": (("45", ""), "of the 45 gel is", "of the 46 gel is", True), "la parola accanto scritta due volte": (("size 45 mass.", "size mass."), "of the size 45 mass.", "of the size size mass.", True),
          "in testa al paragrafo, e adesso un'altra": (("0.8 cold", "cold"), "0.8 cold gel is", "45 cold gel is", True), "in testa, tolta": (("0.8 cold", "cold"), "0.8 cold gel is", "cold gel is", False), "in fondo, e adesso un'altra": (("size 3.5", "size"), "of the size 3.5", "of the size time", True),
          "tolta dove il paragrafo si e' diviso altrove": (("Layer cold", "Layer"), "It is dry. the Layer cold rate is", "It is dry. // the Layer rate is", False), "una cambiata, e al suo posto un'altra": (("46", "45"), "It is 46 mm.", "It is 47 mm. // of 45 mm", True), "una cambiata come voleva": (("46", "45"), "It is 46 mm.", "It is 45 mm.", False),
          "attaccata a un segno": (("46", "45"), "It is (46) mm.", "It is (45) mm.", False)}
storti = {k: x for k, ((p, q), era_, ora_, x) in TOLTE_.items() if L.al_suo_posto_c_e_altro({"prima": p, "dopo": q}, era_, ora_.split(" // ")) != x}
esito("di un pezzo che non c'e' piu' la correzione e' fatta solo se fra le parole accanto c'e' cio' che voleva: " + ", ".join(TOLTE_), not storti, storti)
detto_ = L.fondi("a flux of 10 3 W here", [[c_("10 3 W", "$10^{3}$ mW")], [c_("10 3 W", r"$10^{3}\mathrm{kW}$", "la pagina stampa kW")]])[3]
esito("un dubbio fra due lettori si dice a parole, senza LaTeX", detto_ == ["la pagina stampa kW (in «a flux of 10 3 W here» un lettore scrive «10[apice 3] mW», un altro scrive «10[apice 3]kW»)"], detto_)
detto_ = L.fondi("a row | a | b | 5 |", [[c_("| a | b |", "| c | b |")], [c_("| a | b |", "| b | a |", "le due celle sono scambiate")]])
esito("una correzione contesa si dice intera, anche se in un posto solo i due non vanno d'accordo, e non entra a meta'",
      detto_[0] == "a row | c | b | 5 |" and detto_[3] == ["le due celle sono scambiate (in «a row | a | b | 5 |» un lettore scrive «| c | b», un altro scrive «| b | a»)"], detto_)

# ---------------------------------------------------------------- le immagini
def zona(p, x0, y0, x1, y1):
    return {"p": p, "bbox": [x0 / 600, y0 / 800, x1 / 600, y1 / 800]}


F = L.fasce(lambda p: (600, 800), [
    ("b001", [zona(0, 50, 50, 290, 70)]), ("b002", [zona(0, 50, 80, 290, 200)]), ("b003", [zona(0, 50, 205, 290, 400)]),
    ("b004", [zona(0, 310, 50, 550, 700)]), ("b005", [zona(0, 310, 705, 550, 740), zona(1, 50, 50, 290, 100)])])
chi = [[c for c, *_ in x["voci"]] for x in F]
esito("le voci vicine della stessa colonna stanno in un'immagine sola, una voce alta si divide con una riga in comune, e una che passa alla pagina dopo ha due immagini",
      chi == [["b001", "b002"], ["b003"], ["b004"], ["b004"], ["b004"], ["b005"], ["b005"]] and [x["p"] for x in F] == [0] * 6 + [1]
      and all(x["box"][3] - x["box"][1] <= L.ALTA + 13 for x in F) and F[3]["box"][1] < F[2]["box"][3], [(c, x["box"]) for c, x in zip(chi, F)])

# ---------------------------------------------------------------- il conto
def carta(nome: str, paragrafi: list[tuple[str, str]]) -> C.Doc:
    cart = LAVORO / nome
    (cart / "_raw").mkdir(parents=True, exist_ok=True)
    (cart / "doc.pdf").write_bytes(b"%PDF-1.4\n")
    (cart / "testo.md").write_text((A + A).join(t for _, t in paragrafi) + A, encoding="utf-8")
    (cart / "_raw" / "mappa.json").write_text(json.dumps({"file": "testo.md", "elementi": [
        {"tipo": k, "fonti": [] if k == "pagina" else [zona(0, 50, 50 + 40 * n, 290, 80 + 40 * n)]} for n, (k, _) in enumerate(paragrafi)]}), encoding="utf-8")
    return C.Doc(cart / "doc.pdf", None)


def detto(funzione, *a) -> tuple[int, str]:
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        rc = funzione(*a)
    return rc, uscita.getvalue()


def in_due(consegna: Path) -> int:
    """La consegna registrata come se due lettori, di due modelli, vi avessero scritto la stessa cosa."""
    gemella = consegna.with_name(consegna.name + "-gemella")
    shutil.copytree(consegna, gemella, dirs_exist_ok=True)
    for c, n, m in ((consegna, 1, "modello-uno"), (gemella, 2, "modello-due")):
        e = json.loads((c / "elenco.json").read_text(encoding="utf-8"))
        e["lettori"] = [{**x, "lettura": n, "modello": m} for x in e["lettori"]]
        (c / "elenco.json").write_text(json.dumps(e), encoding="utf-8")
    return L.applica(consegna) or L.applica(gemella)


def due_lettori(consegna: Path, **del_secondo) -> None:
    """Alla consegna di un lettore se ne aggiunge un altro, di un altro modello, che legge le stesse voci e scrive nel suo file."""
    e = json.loads((consegna / "elenco.json").read_text(encoding="utf-8"))
    primo = dict(e["lettori"][0], lettura=1, modello="modello-uno")
    (consegna / "elenco.json").write_text(json.dumps({**e, "lettori": [primo, {**primo, "file": "lettore-2.md", "lettura": 2, "modello": "modello-due", **del_secondo}]}), encoding="utf-8")


def chi_ha_letto(d, testo: str) -> list[str]:
    (blocchi, elementi), letti = L.paragrafi_e_mappa(d.raw, d.suf, d.md), L.leggi(d.raw, d.suf)["letti"]
    return [letti[c]["chi"] for k, c in L.chiavi(blocchi, elementi).items() if blocchi[k] == testo and c in letti]


def resta(d) -> list[str]:
    blocchi, elementi = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    return [blocchi[k] for k in L.da_leggere(blocchi, elementi, L.leggi(d.raw, d.suf))]


PAR = [("pagina", "<!-- p. 1 -->"), ("titolo", "# A study"), ("testo", "The liquid fraction f1 grows."), ("figura", "![Figure 1](f.png)"),
       ("tabella", "| a | b |\n| --- | --- |\n| 1 | 2 |"), ("testo", "The last one.")]
d = carta("conto", PAR)
consegna = T / "consegna"
(consegna / "letture").mkdir(parents=True)
(consegna / "elenco.json").write_text(json.dumps({"pdf": str(d.pdf), "nome": None, "lettori": [
    {"file": "lettore-1.md", "voci": [{"codice": "b002", "testo": PAR[1][1], "pagina": 1}, {"codice": "b003", "testo": PAR[2][1], "pagina": 1}],
     "punti": [{"codice": "p:0a1b", "voce": "b003"}, {"codice": "p:0a2b", "voce": "b002"}]},
    {"file": "lettore-2.md", "voci": [{"codice": "b005", "testo": PAR[4][1], "pagina": 1}, {"codice": "b006", "testo": PAR[5][1], "pagina": 1}], "punti": []}]}),
    encoding="utf-8")
esito("si rileggono il titolo, il testo e la tabella; non una figura ne' un segno di pagina", resta(d) == [PAR[k][1] for k in (1, 2, 4, 5)], resta(d))
uno, due = consegna / "letture" / "lettore-1.txt", consegna / "letture" / "lettore-2.txt"
passi = [[x.name for x in L.manca(consegna)]]
uno.write_text("=== b002 giusto\n=== b003 giusto\n=== FINE\n", encoding="utf-8")
due.write_text("=== b005 corretto\nPERCHE: i valori sono scambiati\nPRIMA: | 1 | 2 |\nDOPO: | 2 | 1 |\n=== FINE\n", encoding="utf-8")
passi.append([x.name for x in L.manca(consegna)])
uno.with_name("lettore-1-punti.txt").write_text("=== p:0a1b corretto\nPERCHE: la pagina stampa la lettera l\nPRIMA: f1 grows\nDOPO: fl grows\n"
                                                "=== p:0a2b giusto\nPERCHE: il titolo e' cosi'\n=== FINE\n", encoding="utf-8")
passi.append([x.name for x in L.manca(consegna)])
esito("un lettore ha finito quando ha dato un esito a ogni voce e a ogni punto, e ha scritto la riga della fine",
      passi == [["lettore-1.md", "lettore-2.md"], ["lettore-1.md", "lettore-2.md"], ["lettore-2.md"]], passi)
rc, out = detto(in_due, consegna)
dati = L.leggi(d.raw, d.suf)
di = {p["testo"]: p for p in dati["proposte"]}
esito("un paragrafo giusto e' letto dall'assistente, con il suo modello; una correzione aspetta la persona, anche quella trovata guardando i punti; "
      "un paragrafo saltato resta da leggere; il .md non cambia",
      rc == 0 and "giusti: 1, da correggere: 2, in dubbio: 0 (correzioni viste da ogni lettore: 3, da uno solo: 0), senza esito: 1" in out
      and [(x["modello"], x["letture"]) for x in dati["letti"].values()] == [("modello-due,modello-uno", 2)]
      and di[PAR[2][1]]["cambi"][0]["dopo"] == "fl grows" and di[PAR[4][1]]["cambi"][0]["perche"] == "i valori sono scambiati"
      and dati["punti"]["0a2b"] == {"esito": "giusto", "perche": "il titolo e' cosi'", "quando": R.adesso()[:10]} and resta(d) == [PAR[5][1]]
      and d.md.read_text(encoding="utf-8") == (A + A).join(t for _, t in PAR) + A, out + str(dati))
c = L.conti(d.raw, d.suf, d.md)
esito("il conto dice quanti paragrafi sono letti e quante correzioni aspettano, e cosi' il documento non e' riletto",
      (c["paragrafi"], c["letti"], c["da_chiedere"]) == (4, 1, 2) and not L.riletto(c), c)
due.write_text("=== b005 corretto\nPERCHE: manca una riga\nPRIMA: | 9 | 9 |\nDOPO: | 8 | 8 |\n=== b006 dubbio\nPERCHE: non si legge\n=== FINE\n", encoding="utf-8")
L.scrivi(d.raw, d.suf, {"letti": {}, "proposte": [], "punti": {}})
detto(in_due, consegna)
di = {p["testo"]: p for p in L.leggi(d.raw, d.suf)["proposte"]}
esito("una correzione che non si sa dove mettere non si perde e non entra a caso: e' un dubbio, con le parole del lettore",
      not di[PAR[4][1]]["cambi"] and "manca una riga (non si sa dove metterla: «| 9 | 9 |» diventa «| 8 | 8 |»)" in di[PAR[4][1]]["dubbi"][0]
      and di[PAR[5][1]]["dubbi"] == ["non si legge"], di)
# il testo cambia: a mano si rilegge, con il «sì» della persona no
L.scrivi(d.raw, d.suf, {"letti": {c: {"chi": "assistente", "letture": 2} for c in L.chiavi(*L.paragrafi_e_mappa(d.raw, d.suf, d.md)).values()}, "proposte": [], "punti": {}})
prima, letto_tutto = L.paragrafi_di(d.md), L.riletto(L.conti(d.raw, d.suf, d.md))
d.md.write_text(d.md.read_text(encoding="utf-8").replace("The last one.", "The very last one."), encoding="utf-8")
a_mano = resta(d)
L.approvati(d.raw, d.suf, d.md, prima, CHI)
esito("un paragrafo che cambia torna da leggere; se il testo nuovo l'ha approvato la persona, vale letto da lei", letto_tutto
      and a_mano == ["The very last one."] and resta(d) == [] and chi_ha_letto(d, "The very last one.") == [CHI], a_mano)
L.file_del(d.raw, d.suf).write_text('{"letti": {', encoding="utf-8")
try:
    fermo = bool(L.leggi(d.raw, d.suf)) and False
except ValueError as e:
    fermo = "non si legge" in str(e)
esito("un conto che non si legge ferma: preso per assente, le correzioni non ancora viste si perderebbero", fermo)

# ---------------------------------------------------------------- lo stesso testo in piu' posti, e le immagini non aperte
def consegna_di(nome: str, d, lette: list[str], immagini: list | None = None) -> Path:
    c, (blocchi, elementi) = T / f"consegna-{nome}", L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    (c / "letture").mkdir(parents=True)
    (c / "elenco.json").write_text(json.dumps({"pdf": str(d.pdf), "nome": None, "lettori": [
        {"file": "lettore-1.md", "punti": [{"codice": "p:0a4b", "voce": "b004"}] if immagini else [], **({"immagini": immagini} if immagini else {}),
         "voci": [{"codice": f"b{k + 1:03d}", "testo": blocchi[k], "posto": L.posto(elementi[k]), "pagina": 1} for k in L.chiavi(blocchi, elementi)]}]}), encoding="utf-8")
    (c / "letture" / "lettore-1.txt").write_text(A.join(lette + ["=== FINE", ""]), encoding="utf-8")
    return c


def cambia_in(codice: str, dopo: str) -> list[str]:
    return [f"=== {codice} corretto", f"PERCHE: la pagina stampa {dopo}", "PRIMA: x = 2", f"DOPO: x = {dopo}"]


# ---------------------------------------------------------------- cio' che alla persona non si chiede
# una citazione fra quadre rimanda alla stessa nota, in apice o in linea; il suo numero no, e un apice senza quadre nemmeno
QUADRE = {
    "una alzata": ("round.[1–3] The", "round.$^{[1–3]}$ The", []),
    "una messa in linea": ("round.$^{[4]}$ The", "round.[4] The", []),
    "una attaccata alla parola": ("round. [5,6] The", "round.[5,6] The", []),
    "una alzata senza le quadre": ("round.[1–3] The", "round.$^{1–3}$ The", []),
    "una con il suo collegamento": ("round.[[4]](https://a.example/b) The", r"round.[$^{\lbrack 4\rbrack}$](https://a.example/b) The", []),
    "tre in una correzione sola": ("a.[1] b.[2] c.[3]", "a.$^{[1]}$ b.$^{[2]}$ c.$^{[3]}$", []),
    "una fra due formule": ("$x$[5]$y$ a", "$x$ $^{[5]}$ $y$ a", []),
    "una accanto a un esponente con lo stesso numero": ("of 10$^{12}$ m.[12] The", "of 10$^{12}$ m.$^{[12]}$ The", []),
    "un richiamo a cui mancano le quadre": ("the water.$^{12}$ The", "the water.$^{[12]}$ The", ["the water.$^{[12]}$ The"]),
    "una alzata, e una parola": ("round.[1–3] Althogh", "round.$^{[1–3]}$ Although", ["round.[1–3] Although"]),
    "una alzata, e il suo numero": ("round.[12–15] The", "round.$^{[12–16]}$ The", ["round.[12–16] The"]),
    "una in apice, e il suo numero": ("round.$^{[12-15]}$ The", "round.[12–16] The", ["round.$^{[12–16]}$ The"]),
    "il trattino che manca": ("round.[1215] The", "round.$^{[12–15]}$ The", ["round.[12–15] The"]),
    "un richiamo senza quadre": ("the water.12 The", "the water.$^{12}$ The", ["the water.$^{12}$ The"]),
    "un esponente": ("of 103 m", "of 10$^{3}$ m", ["of 10$^{3}$ m"]),
    "le quadre di un'unita'": ("L [cm] is", "L $^{[cm]}$ is", ["L $^{[cm]}$ is"]),
    "un'altra parola": ("see [5] and sat", "see [5] and salt", ["see [5] and salt"])}
storti = {k: x for k, (p_, q_, attese) in QUADRE.items() if (x := [c["dopo"] for c in L.senza_apici_di_citazioni([{"prima": p_, "dopo": q_, "perche": ""}])]) != attese}
esito("di una citazione fra quadre alla persona si chiede il numero, e non l'altezza: " + ", ".join(QUADRE), not storti, storti)
CITA = [("testo", "It is dry all year round.[1–3] The gel is wet."), ("testo", "It is warm.[4] Althogh the gel is wet."), ("testo", "One."), ("nota", "> Downloaded by Ada Neri")]
d_q = carta("quadre", CITA)
mappa_q = json.loads((d_q.raw / "mappa.json").read_text(encoding="utf-8"))
mappa_q["elementi"][3]["di_lato"] = [[0.97, 0.02, 0.98, 0.98]]
(d_q.raw / "mappa.json").write_text(json.dumps(mappa_q), encoding="utf-8")
lato_ = resta(d_q)
rc, out = detto(in_due, consegna_di("quadre", d_q, ["=== b001 corretto", "PERCHE: la citazione e' in apice", "PRIMA: round.[1–3] The", "DOPO: round.$^{[1–3]}$ The",
                                                       "=== b002 corretto", "PERCHE: la citazione e' in apice, e manca una u", "PRIMA: warm.[4] Althogh", "DOPO: warm.$^{[4]}$ Although", "=== b003 giusto"]))
esito("un paragrafo di cui un lettore corregge solo l'altezza di una citazione e' giusto; di uno che cambia anche altro alla persona va il resto",
      "giusti: 2, da correggere: 1, in dubbio: 0" in out and [p["nuovo"] for p in L.leggi(d_q.raw, d_q.suf)["proposte"]] == ["It is warm.[4] Although the gel is wet."] and resta(d_q) == [], out)
esito("una scritta di lato, che sta in nota con il testo del PDF, non si rilegge e non tiene il documento lontano dalla fine", lato_ == [t for _, t in CITA[:3]]
      and L.conti(d_q.raw, d_q.suf, d_q.md)["paragrafi"] == 3, lato_)

# ---------------------------------------------------------------- lo stesso testo in tre posti
UGUALI = [("testo", "x = 2"), ("testo", "One."), ("testo", "x = 2"), ("testo", "x = 2")]
visti = {}
for nome, lette in {"giusto poi corretti": ["=== b001 giusto", "=== b002 giusto", *cambia_in("b003", "3"), *cambia_in("b004", "5")],
                    "corretto poi giusti": [*cambia_in("b001", "3"), "=== b002 giusto", "=== b003 giusto", "=== b004 giusto"]}.items():
    d = carta(nome.replace(" ", "-"), UGUALI)
    detto(in_due, consegna_di(nome.replace(" ", "-"), d, lette))
    dati, parti = L.leggi(d.raw, d.suf), L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    visti[nome] = ([(L.posto_della_proposta(p, *parti), p["cambi"][0]["dopo"]) for p in dati["proposte"]], len(dati["letti"]), resta(d))
esito("lo stesso testo in tre posti e' tre paragrafi: ognuno ha il suo esito, e una correzione non si perde ne' passa a un altro",
      visti == {"giusto poi corretti": ([(2, "x = 3"), (3, "x = 5")], 2, []), "corretto poi giusti": ([(0, "x = 3")], 3, [])}, visti)

# la persona approva il terzo paragrafo, e nello stesso «sì» cambia anche il quarto, che ha una correzione sua mai mostrata
d = LAVORO / "giusto-poi-corretti"
d = C.Doc(d / "doc.pdf", None)
blocchi, elementi = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
mostrata = "t:" + L.chiavi(blocchi, elementi)[2]
d.md.write_text((A + A).join(["x = 2", "One.", "x = 3", "x = 2."]) + A, encoding="utf-8")
L.R.scrivi_insieme(L.dopo_la_riscrittura(d, [{"blocco": 2, "prima": ["x = 2"], "dopo": ["x = 3"]}, {"blocco": 3, "prima": ["x = 2"], "dopo": ["x = 2."]}], [mostrata], CHI, elementi, elementi))
stati = [p["stato"] for p in L.leggi(d.raw, d.suf)["proposte"]]
esito("un paragrafo cambiato insieme a un altro, con una correzione sua che la persona non ha visto, torna da rileggere: la correzione non si perde",
      stati == ["approvata", "superata"] and chi_ha_letto(d, "x = 3") == [CHI] and resta(d) == ["x = 2."], (stati, resta(d)))

# una correzione saltata, e poi un «sì» a un punto dello stesso paragrafo, che ne cambia il testo; accanto, un paragrafo senza correzioni in attesa
d = carta("saltata", [("testo", "a mass of 12 kg, x = 2"), ("testo", "One.")])
detto(in_due, consegna_di("saltata", d, [*cambia_in("b001", "3"), "=== b002 giusto"]))
prima = L.paragrafi_di(d.md)
d.md.write_text("a mass of 15 kg, x = 2" + A + A + "One, and two." + A, encoding="utf-8")
L.approvati(d.raw, d.suf, d.md, prima, CHI)
esito("un paragrafo cambiato mentre una sua correzione aspettava ancora una risposta torna da rileggere; un altro, senza, vale letto dalla persona",
      resta(d) == ["a mass of 15 kg, x = 2"] and chi_ha_letto(d, "One, and two.") == [CHI], resta(d))

# due lettori per paragrafo: basta che uno veda l'errore; una lettura che manca non si da' per fatta, e cio' che l'altro ha trovato non si perde
d = carta("due-lettori", [("testo", x) for x in ("One x = 2.", "Two x = 2.", "Three.", "Four x = 2.", "Five.")])
c = consegna_di("due-lettori", d, ["=== b001 giusto", *cambia_in("b002", "3"), "=== b003 giusto", *cambia_in("b004", "7"), "=== b005 dubbio", "PERCHE: macchia"])
elenco_ = json.loads((c / "elenco.json").read_text(encoding="utf-8"))
elenco_["lettori"][0]["punti"] = [{"codice": f"p:0a{k}", "voce": "b003"} for k in (1, 2)]
(c / "elenco.json").write_text(json.dumps(elenco_), encoding="utf-8")
due_lettori(c)
(c / "letture" / "lettore-1-punti.txt").write_text(A.join(["=== p:0a1 giusto", "PERCHE: come il testo", "=== p:0a2 giusto", "PERCHE: come il testo", "=== FINE", ""]), encoding="utf-8")
(c / "letture" / "lettore-2-punti.txt").write_text(A.join(["=== p:0a1 giusto", "PERCHE: la virgola c'e'", "=== p:0a2 dubbio", "PERCHE: e' sfocato", "=== FINE", ""]), encoding="utf-8")
(c / "letture" / "lettore-2.txt").write_text(A.join([*cambia_in("b001", "5"), *cambia_in("b002", "3"), "=== b003 giusto", "=== b005 giusto", "=== FINE", ""]), encoding="utf-8")
rc, out = detto(L.applica, c)
dati = L.leggi(d.raw, d.suf)
di = {p["testo"]: p for p in dati["proposte"]}
primo_giro = ({t: p["nuovo"] for t, p in di.items()}, di.get("Five.", {}).get("dubbi"), resta(d), chi_ha_letto(d, "Three."), {k: v["esito"] for k, v in dati["punti"].items()}, "senza esito: 1" in out)
detto(in_due, consegna_di("due-lettori-dopo", d, ["=== b001 giusto", "=== b002 giusto", "=== b003 giusto", "=== b004 giusto", "=== b005 giusto"]))
quarta = [(p["nuovo"], p["letture"]) for p in L.leggi(d.raw, d.suf)["proposte"] if p["testo"].startswith("Four")]


def due_consegne(nome: str, prima_: list[str], seconda: list[str] | None) -> Path:
    """La consegna di due lettori, il secondo muto se non ha una lettura."""
    c_ = consegna_di(nome, carta(nome, [("testo", "One x = 2."), ("testo", "Two.")]), prima_)
    due_lettori(c_)
    if seconda:
        (c_ / "letture" / "lettore-2.txt").write_text(A.join(seconda + ["=== FINE", ""]), encoding="utf-8")
    return c_


# una correzione che non si sa dove mettere, ma che il testo dell'altro lettore porta gia', non diventa un dubbio per la persona
gia_, d_h = due_consegne("gia-fatta", ["=== b001 corretto", "PERCHE: la pagina stampa n", "PRIMA: x = 2.", "DOPO: $M_{n},$ and", "=== b002 giusto"],
                         ["=== b001 corretto", "PERCHE: manca la virgola", "PRIMA: un pezzo che non c'e'", "DOPO: $M_{n}$, and", "=== b002 giusto"]), C.Doc(LAVORO / "gia-fatta" / "doc.pdf", None)
detto(L.applica, gia_)
esito("una correzione senza posto che il testo nuovo porta gia', scritta in un altro modo, non diventa un dubbio",
      [(p["nuovo"], p["dubbi"]) for p in L.leggi(d_h.raw, d_h.suf)["proposte"]] == [("One $M_{n},$ and", [])], L.leggi(d_h.raw, d_h.suf)["proposte"])

# un lettore muto: la correzione dell'altro va gia' alla persona, e nessun paragrafo e' letto; a chi manca si chiede da solo. E due letture buone in due giri bastano
MANDATI = {"rilettura": "modello-uno", "rilettura-2": "modello-due"}
L.modelli.nel_mandato = MANDATI.get


def a_chi(d) -> dict[str, tuple[int, ...]]:
    """A quali lettori si puo' ancora chiedere ogni paragrafo."""
    blocchi, elementi = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    return {blocchi[k].split()[0]: x for k, x in L.da_chiedere(blocchi, elementi, L.leggi(d.raw, d.suf), L.gia_chiesti(d.raw, d.suf)).items()}


def si_chiede(d) -> None:
    """Un lancio dei lettori, come lo segna prepara."""
    parti = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
    L.segna_chiesti(d.raw, d.suf, *parti, L.da_chiedere(*parti, L.leggi(d.raw, d.suf), L.gia_chiesti(d.raw, d.suf)))


muto, d_m = due_consegne("muto", [*cambia_in("b001", "5"), "=== b002 giusto"], None), C.Doc(LAVORO / "muto" / "doc.pdf", None)
nessuno, _, ancora_ = a_chi(d_m), si_chiede(d_m), L.che_cosa_manca(d_m.raw, d_m.suf, d_m.md)
_, out_m = detto(L.applica, muto)
dati, conti_m = L.leggi(d_m.raw, d_m.suf), L.conti(d_m.raw, d_m.suf, d_m.md)
fermi_ = ([(p["nuovo"], p["letture"]) for p in dati["proposte"]], dati["letti"], resta(d_m), a_chi(d_m), (conti_m["letti"], conti_m["aspettano_l_altro"], conti_m["da_chiedere"]))
manca_ = [L.che_cosa_manca(d_m.raw, d_m.suf, d_m.md)]
si_chiede(d_m)
manca_ += [L.che_cosa_manca(d_m.raw, d_m.suf, d_m.md), detto(L.chiedi_da_capo, d_m.raw, d_m.suf) and a_chi(d_m)]
giri_, d_g = due_consegne("due-giri", ["=== b001 giusto", "=== b002 giusto"], None), C.Doc(LAVORO / "due-giri" / "doc.pdf", None)
detto(L.applica, giri_)
(giri_ / "letture" / "lettore-2.txt").write_text(A.join([*cambia_in("b001", "7"), "=== FINE", ""]), encoding="utf-8")
(giri_ / "letture" / "lettore-1.txt").unlink()
detto(L.applica, giri_)
esito("un lettore che non risponde: nessun paragrafo e' letto da uno solo, e la correzione dell'altro va gia' alla persona; cio' che manca si chiede a lui solo, anche dove l'altro ha corretto, "
      "due volte in tutto, e ancora se la persona vuole riprovare; due letture buone in due giri diversi bastano",
      nessuno == {"One": (1, 2), "Two.": (1, 2)} and ancora_ == {"restano": 2, "da_uno": 0, "da_chiedere": 2, "mai_chiesti": 0, "lettori": [1, 2], "nessuna": True} and fermi_ == ([("One x = 5.", 1)], {}, ["Two."], {"One": (2,), "Two.": (2,)}, (0, 1, 1)) and "giusti per un lettore solo: 1" in out_m
      and manca_ == [{"restano": 1, "da_uno": 1, "da_chiedere": 2, "mai_chiesti": 0, "lettori": [2], "nessuna": False}, {"restano": 1, "da_uno": 1, "da_chiedere": 0, "mai_chiesti": 0, "lettori": [2], "nessuna": False},
                     {"One": (2,), "Two.": (2,)}]
      and [(p["nuovo"], p["letture"]) for p in L.leggi(d_g.raw, d_g.suf)["proposte"]] == [("One x = 7.", 2)] and resta(d_g) == ["Two."], (nessuno, fermi_, manca_, resta(d_g), out_m))
# le due letture in due consegne: cio' che dicono di un punto della verifica si conta insieme, come in una consegna sola
def sui_punti(d, lettura: int, detti: dict[str, list[str]]) -> Path:
    """La consegna di un lettore solo, che dice giusti i paragrafi, e di ogni punto cio' che dice detti."""
    c_ = consegna_di(f"punti-{lettura}", d, ["=== b001 giusto", "=== b002 giusto"])
    e_ = json.loads((c_ / "elenco.json").read_text(encoding="utf-8"))
    e_["lettori"][0].update(lettura=lettura, modello=f"modello-{lettura}", punti=[{"codice": p, "voce": "b001"} for p in detti])
    (c_ / "elenco.json").write_text(json.dumps(e_), encoding="utf-8")
    (c_ / "letture" / "lettore-1-punti.txt").write_text(A.join([x for p, (esito_, *altro) in detti.items() for x in (f"=== {p} {esito_}", *altro)] + ["=== FINE", ""]), encoding="utf-8")
    return c_


d_p, CORREGGE = carta("punti-in-due", [("testo", "One x = 2."), ("testo", "Two.")]), ["corretto", "PERCHE: manca il segno", "PRIMA: x = 2", "DOPO: x = 3"]
detto(L.applica, sui_punti(d_p, 1, {"p:0a1": ["giusto"], "p:0a2": ["dubbio", "PERCHE: macchia"], "p:0a3": CORREGGE, "p:0a4": ["giusto"]}))
detto(L.applica, sui_punti(d_p, 2, {"p:0a1": ["giusto"], "p:0a2": ["giusto"], "p:0a3": ["giusto"], "p:0a4": CORREGGE}))
dei_due = {p: (x["esito"], x["perche"]) for p, x in L.leggi(d_p.raw, d_p.suf)["punti"].items()}
esito("un punto e' giusto se lo dicono tutti e due i lettori, anche se le due letture stanno in due consegne: il dubbio, o la correzione, del primo non lo toglie il secondo",
      dei_due == {"0a1": ("giusto", ""), "0a2": ("dubbio", "macchia"), "0a3": ("dubbio", ""), "0a4": ("dubbio", "")}, dei_due)

# un refuso dell'autore che il testo ha gia' giusto: la riga REFUSO di un punto, o del paragrafo, diventa una domanda per la persona, e non una dichiarazione
PAROLA, ESISTE = "The absorption of 46 mm gel is fast.", "la pagina stampa «absorbtion», una parola che non esiste; il testo ha già «absorption»"


def con_un_refuso(nome: str, dei_lettori: list[tuple[list[str], list[str]]], registro: dict | None = None, prima=None) -> tuple:
    """Un paragrafo con due punti, la parola e un numero, e un altro paragrafo; che cosa ne scrivono i lettori, uno per consegna, sul paragrafo e sul punto della parola. Rende le domande per la persona, chi ha letto e l'uscita."""
    d_ = carta(nome, [("testo", PAROLA), ("testo", "Two.")])
    vuota_ = dict.fromkeys(C.persona.CAMPI_REGISTRO, "")
    with open(d_.raw / "registro.csv", "w", encoding="utf-8-sig", newline="") as h_:
        w_ = csv.DictWriter(h_, fieldnames=C.persona.CAMPI_REGISTRO, delimiter=";")
        w_.writeheader()
        for i_, nota_, pdf_ in (("a1", "solo nel PDF: 'b'  solo nel .md: 'p'", "Two. The absorbtion of 45 mm gel is"), ("a2", "solo nel PDF: '5'  solo nel .md: '6'", "The absorbtion of 45 mm gel is fast. Two.")):
            w_.writerow({**vuota_, "id": i_, "tipo": "testo", "stato": "aperto", "pagina": "1", "riga": "1", "nota": nota_, "pdf": pdf_, "md": PAROLA, **((registro or {}).get(i_) or {})})
    if prima:
        prima(d_)
    usciti = []
    for n_, (sul_paragrafo, sul_punto) in enumerate(dei_lettori, 1):
        c_ = consegna_di(f"{nome}-{n_}", d_, [*sul_paragrafo, "=== b002 giusto"])
        e_ = json.loads((c_ / "elenco.json").read_text(encoding="utf-8"))
        e_["lettori"][0].update(lettura=n_, modello=f"modello-{n_}", punti=[{"codice": "p:a1", "voce": "b001"}, {"codice": "p:a2", "voce": "b001"}] if sul_punto else [])
        (c_ / "elenco.json").write_text(json.dumps({**e_, "refusi": True}), encoding="utf-8")
        (c_ / "letture" / "lettore-1-punti.txt").write_text(A.join([*sul_punto, "=== p:a2 giusto", "=== FINE", ""]), encoding="utf-8")
        usciti.append(detto(L.applica, c_)[1])
    dati_ = L.leggi(d_.raw, d_.suf)
    return [(p["cambi"], p["dubbi"], p.get("refusi_dei_punti", [])) for p in dati_["proposte"] if p["stato"] == "da chiedere"], chi_ha_letto(d_, PAROLA), usciti, d_


GIUSTO_, SUL_PUNTO, DETTO_ = ["=== b001 giusto"], ["=== p:a1 giusto", f"REFUSO: {ESISTE}"], ["=== p:a1 giusto", "PERCHE: nessun refuso: il testo ha la forma giusta"]
CON_LE_PAROLE = f"{ESISTE} (per chi ha riletto è un refuso dell'autore, che il testo ha già giusto; il programma non sa quale differenza sia)"
CHIESTE = {"sul suo punto": (con_un_refuso("ref-punto", [(GIUSTO_, SUL_PUNTO)] * 2), [([], [], ["a1"])], []), "la parola «refuso» in un PERCHE": (con_un_refuso("ref-perche", [(GIUSTO_, DETTO_)] * 2), [], ["assistente"]),
           "da un lettore solo": (con_un_refuso("ref-uno", [(GIUSTO_, DETTO_), (GIUSTO_, SUL_PUNTO)]), [([], [], ["a1"])], []), "sotto il paragrafo, con la parola stampata": (con_un_refuso("ref-sotto", [(["=== b001 giusto", f"REFUSO: {ESISTE}"], DETTO_)] * 2), [([], [], ["a1"])], []),
           "sotto il paragrafo, senza dire quale parola": (con_un_refuso("ref-muto", [(["=== b001 giusto", "REFUSO: la pagina ha un errore di stampa"], DETTO_), (GIUSTO_, DETTO_)]),
                                                           [([], [CON_LE_PAROLE.replace(ESISTE, "la pagina ha un errore di stampa")], [])], []),
           "un punto che la persona ha gia' chiuso": (con_un_refuso("ref-chiuso", [(GIUSTO_, SUL_PUNTO)] * 2, {"a1": {"stato": "visto", "esito": "ok", "chi": CHI}}), [([], [], ["a1"])], []),
           "una differenza che non c'e' piu'": (con_un_refuso("ref-storia", [(GIUSTO_, SUL_PUNTO)] * 2, {"a1": {"stato": "chiuso"}}), [], ["assistente"]),
           "un refuso che lei ha gia' approvato": (con_un_refuso("ref-saputo", [(GIUSTO_, SUL_PUNTO)] * 2, prima=lambda d_: R._scrivi_file(d_.raw, d_.suf, {"riscritture": [{"n": 1, "chi": CHI, "cambi": [], "refusi": [{"voce": "a9", "altre_voci": ["a1"]}]}]})), [], ["assistente"]),
           "corretto senza dire che cosa": (con_un_refuso("ref-senza", [(["=== b001 corretto", "PERCHE: manca qualcosa"], DETTO_), (GIUSTO_, DETTO_)]), [([], ["manca qualcosa"], [])], [])}
storti = {k: (x[:3], y, z) for k, (x, y, z) in CHIESTE.items() if (x[0], x[1]) != (y, z)}
esito("un refuso che la pagina stampa, e che il testo ha gia' giusto, si chiede alla persona, e il paragrafo non e' letto finche' lei non risponde; la sola riga REFUSO lo dice, e quella scritta sotto il paragrafo vale per il punto di cui cita "
      "la parola stampata, e non per quello accanto, o arriva come un dubbio. Chi scrive «corretto» e non dice che cosa ha un dubbio: " + "; ".join(CHIESTE), not storti, storti)


def detto_dopo(nome: str, risposta: dict) -> tuple[list, list[str]]:
    """Il paragrafo l'ha gia' deciso la persona, e il secondo lettore dice dopo che la pagina stampa un refuso: le proposte dopo ognuna delle tre volte che la consegna si registra, l'ultima quando lei ha chiuso la proposta, con cio' che la riscrittura
    porta di quel refuso; e chi ha letto."""
    *_, d_ = con_un_refuso(nome, [(GIUSTO_, DETTO_)] * 2)
    dati_, c_, viste_ = L.leggi(d_.raw, d_.suf), T / f"consegna-{nome}-2", []
    L.scrivi(d_.raw, d_.suf, {**dati_, "letti": {k: {"chi": CHI, "quando": "2026-12-20", "esito": "tenuto"} for k in dati_["letti"]}})
    (c_ / "letture" / "lettore-1-punti.txt").write_text(A.join([*SUL_PUNTO, "=== p:a2 giusto", "=== FINE", ""]), encoding="utf-8")
    for volta in range(3):
        detto(L.applica, c_)
        dati_ = L.leggi(d_.raw, d_.suf)
        viste_.append([(p["dubbi"], p.get("refusi_dei_punti"), p["stato"]) for p in dati_["proposte"]])
        if volta == 1:
            L.scrivi(d_.raw, d_.suf, {**dati_, "proposte": [dict(p, stato="lasciata") for p in dati_["proposte"]]})
            R._scrivi_file(d_.raw, d_.suf, {"riscritture": [{"n": 1, "chi": CHI, "cambi": [], **risposta}]})
    return viste_, chi_ha_letto(d_, PAROLA)


RISPOSTE_ = {"un «sì» al refuso": {"refusi": [{"voce": "a1"}]}, "un no": {"non_refusi": ["a1"]}, "un «sì» a un messaggio che non lo nominava": {}}
tardi_ref = {k: detto_dopo(f"ref-deciso-{n}", x) for n, (k, x) in enumerate(RISPOSTE_.items())}
prima_ref, chiusa_, aperta_ = [[([], ["a1"], "da chiedere")]] * 2, ([], ["a1"], "lasciata"), ([], ["a1"], "da chiedere")
esito("di un paragrafo che la persona ha gia' deciso un refuso detto dopo si chiede lo stesso, una volta sola, e non piu' quando lei ha risposto a un messaggio che lo nominava, con un «sì» o con un no; una proposta chiusa senza nominarlo non lo chiude",
      list(tardi_ref.values()) == [([*prima_ref, [chiusa_]], [CHI])] * 2 + [([*prima_ref, [chiusa_, aperta_]], [CHI])], tardi_ref)

# un punto che cambia codice, perche' la persona ha corretto le parole vicine, resta lo stesso punto
def codice_nuovo(nome: str, detto_del_punto: list[str], riscritture: list[dict] = ()) -> tuple:
    """Il punto della parola ha preso il codice b1 mentre i lettori leggevano: che cosa si chiede, e che cosa si sa di b1."""
    def prima(d_) -> None:
        campi_, righe_ = C.leggi_csv(d_.raw / "registro.csv")
        nuova_ = dict(righe_[0], id="b1")
        righe_[0]["stato"] = "chiuso"
        (d_.raw / "registro.csv").write_bytes(R.in_csv(campi_, [*righe_, nuova_]))
        (s_ := d_.raw / "verifica-ritagli" / "_segni.json").parent.mkdir()
        s_.write_text(json.dumps({i: {"pagina": 1, "caratteri": [[9, "b"]], "posto": [9, "b"], "giallo": []} for i in ("a1", "b1")}), encoding="utf-8")
        R._scrivi_file(d_.raw, d_.suf, {"riscritture": list(riscritture)})
    chieste_, *_, d_ = con_un_refuso(nome, [(GIUSTO_, detto_del_punto)] * 2, prima=prima)
    return chieste_, (L.dei_punti(d_).get("b1") or {}).get("esito")


visti = {"un refuso": codice_nuovo("codice-refuso", SUL_PUNTO), "gia' dichiarato": codice_nuovo("codice-saputo", SUL_PUNTO, [{"n": 1, "chi": CHI, "cambi": [], "refusi": [{"voce": "a1"}]}]), "un punto giusto": codice_nuovo("codice-giusto", DETTO_)}
esito("cio' che i lettori dicono di un punto lo segue quando il suo codice cambia: un refuso si chiede, una volta sola, e un giudizio non si perde", visti == {"un refuso": ([([], [], ["b1"])], "giusto"), "gia' dichiarato": ([], "giusto"), "un punto giusto": ([], "giusto")}, visti)

INSIEME_ = {"giusto, con sotto una correzione": ([(["=== b001 giusto", "REFUSO: la parola non esiste", "PRIMA: fast", "DOPO: fsat"], DETTO_), (GIUSTO_, DETTO_)], [(["fsat"], [], [])]),
            "un dubbio con un PRIMA e un DOPO": ([(["=== b001 dubbio", "PERCHE: sembra 45", "PRIMA: 46", "DOPO: 45"], DETTO_), (GIUSTO_, DETTO_)], [([], ["sembra 45 (forse «46» diventa «45»)"], [])]),
            "un refuso per uno, e per l'altro un dubbio": ([(GIUSTO_, SUL_PUNTO), (GIUSTO_, ["=== p:a1 dubbio", "PERCHE: b o p"])], [([], [], ["a1"])]),
            "un refuso per uno, e l'altro lo rimette": ([(GIUSTO_, SUL_PUNTO), (["=== b001 corretto", "PERCHE: la pagina stampa la b", "PRIMA: absorption", "DOPO: absorbtion"], DETTO_)], [(["absorbtion"], [], ["a1"])]),
            "una correzione arrivata dopo la risposta": (None, [(["last"], [], [])])}


def dopo_la_risposta() -> list:
    *_, d_ = con_un_refuso("vista-dopo", [(GIUSTO_, DETTO_)] * 2)
    dati_ = L.leggi(d_.raw, d_.suf)
    L.scrivi(d_.raw, d_.suf, {**dati_, "letti": {k: {"chi": CHI, "quando": "2026-12-20", "esito": "tenuto"} for k in dati_["letti"]}})
    (T / "consegna-vista-dopo-2" / "letture" / "lettore-1.txt").write_text(A.join(["=== b001 corretto", "PERCHE: la pagina stampa last", "PRIMA: fast", "DOPO: last", "=== b002 giusto", "=== FINE", ""]), encoding="utf-8")
    detto(L.applica, T / "consegna-vista-dopo-2")
    return [(p["cambi"], p["dubbi"], p.get("refusi_dei_punti", [])) for p in L.leggi(d_.raw, d_.suf)["proposte"]]


visti = {k: [([c["dopo"] for c in a], b, c_) for a, b, c_ in (con_un_refuso(f"insieme-{n}", x)[0] if x else dopo_la_risposta())] for n, (k, (x, _)) in enumerate(INSIEME_.items())}
muto_ = con_un_refuso("punto-muto", [(GIUSTO_, ["=== p:a1 corretto", "PERCHE: la pagina stampa 45, il testo dice 46"])] * 2)[-1]
esito("cio' che un lettore ha visto arriva alla persona anche se il suo esito dice altro, o se l'altro lettore dice il contrario: " + "; ".join(INSIEME_) + "; un punto corretto senza dire come resta un dubbio, con le sue parole",
      visti == {k: y for k, (_, y) in INSIEME_.items()} and L.leggi(muto_.raw, "")["punti"]["a1"] | {"quando": ""} == {"esito": "dubbio", "quando": "", "perche": "la pagina stampa 45, il testo dice 46"}, visti)

ALTA_ = "The bed is 46 mm high, and in the same room there is another one of the same kind that is 46 mm wide."
due46_ = [{"prima": "is 46 mm high", "dopo": "is 45 mm high", "perche": ""}, {"prima": "46", "dopo": "45", "perche": "x"}]
largo_ = {"md": ALTA_[ALTA_.rindex("46") - 40:ALTA_.rindex("46") + 42], "tipo": "testo", "nota": "solo nel PDF: '5'  solo nel .md: '6'"}
esito("un pezzo che sta due volte nel testo che il lettore aveva davanti non si cerca in quello gia' corretto, dove ne resta uno, forse giusto; se la correzione e' scritta su un punto, vale il posto del punto",
      L.con_i_cambi(ALTA_, due46_)[0::2] == (ALTA_.replace("46 mm high", "45 mm high"), due46_[1:]) and L.con_i_cambi(ALTA_, [dict(due46_[1], qui=L.posto_del_punto(ALTA_, largo_))])[0] == ALTA_.replace("46 mm wide", "45 mm wide"),
      (L.con_i_cambi(ALTA_, due46_), L.posto_del_punto(ALTA_, largo_)))

# alla fine del controllo un paragrafo cambiato da una regola la persona non l'ha visto
d = carta("di-una-regola", [("testo", "The \u0192 of 46 mm."), ("testo", "The \u0192 and x = 2.")])
detto(in_due, consegna_di("di-una-regola", d, ["=== b001 giusto", "=== b002 giusto"]))
prima = L.paragrafi_di(d.md)
vuota_ = dict.fromkeys(C.persona.CAMPI_REGISTRO, "")
regola_ = {**vuota_, "pagina": "1", "esito": "correggi", "stato": "corretto", "chi": "regola fissa: ƒ diventa f", "prima": "The \u0192", "dopo": "The f"}
(d.raw / "registro.csv").write_bytes(R.in_csv(C.persona.CAMPI_REGISTRO, [dict(regola_, id="r1"), dict(regola_, id="r2"), {**vuota_, "id": "p1", "pagina": "1", "esito": "correggi", "stato": "corretto", "chi": CHI, "prima": "x = 2", "dopo": "x = 3"}]))
d.md.write_text("The f of 46 mm." + A + A + "The f and x = 3." + A, encoding="utf-8")
L.approvati(d.raw, d.suf, d.md, prima, CHI)
esito("dei paragrafi cambiati alla fine del controllo sono approvati dalla persona quelli che lei ha cambiato; uno che ha cambiato una regola tiene la lettura che aveva", (chi_ha_letto(d, "The f of 46 mm."), chi_ha_letto(d, "The f and x = 3.")) == (["assistente"], [CHI]),
      L.leggi(d.raw, d.suf)["letti"])

# e uno che ha cambiato anche una correzione dei giudici torna da leggere
d = carta("dei-giudici", [("testo", "The ƒ of 46 mm.")])
detto(in_due, consegna_di("dei-giudici", d, ["=== b001 giusto"]))
prima = L.paragrafi_di(d.md)
(d.raw / "registro.csv").write_bytes(R.in_csv(C.persona.CAMPI_REGISTRO, [dict(regola_, id="r1"), dict(regola_, id="g1", chi="giudici 3/3", prima="46 mm", dopo="45 mm")]))
d.md.write_text("The f of 45 mm." + A, encoding="utf-8")
L.approvati(d.raw, d.suf, d.md, prima, CHI)
esito("un paragrafo che alla fine del controllo hanno cambiato i giudici non e' approvato dalla persona, e torna da leggere", resta(d) == ["The f of 45 mm."], L.leggi(d.raw, d.suf)["letti"])

DOPPIA_ = {"id": "d", "nota": "solo nel PDF: 'the'  solo nel .md: ''", "pdf": "the bed of the the gel is", "md": "the bed of the gel is"}
visti = [L.punti_nominati(x, [DOPPIA_, {"id": "altro", "nota": "solo nel PDF: '5'  solo nel .md: '6'", "pdf": "of the the gel is 45", "md": "of the gel is 46"}]) for x in ("la pagina stampa «of the the gel»", "la pagina stampa «gel»")]
esito("una parola che la pagina stampa due volte, detta sotto il paragrafo, trova il suo punto, e non quello accanto", visti == [["d"], []], visti)

# cio' che un lettore scrive non si perde, in qualunque forma lo scriva: ogni cosa porta una sigla sua nelle parole, e dopo ogni consegna la sigla sta in una proposta, in un refuso da chiedere o in un dubbio;
# o la correzione, uguale a quella dell'altro, sta nel testo proposto; o il punto e' un refuso da chiedere anche a nome suo
PEZZI_ = [("absorption", "absorbtion"), ("absorbtion", "absorption"), ("46", "45"), ("fast", "last"), ("12", "12 kg"), ("gel", "gels"), ("wet", "")]


def che_scrive(r, n: int, tutte: dict) -> tuple[list[str], list[str]]:
    """Una lettura a caso del paragrafo e del suo punto: ogni esito con ogni miscuglio di righe. In tutte, per ogni sigla, il PRIMA e il DOPO che la seguono, se ci sono."""
    def righe(dove: str) -> list[str]:
        out, esito_ = [], r.choice(["giusto", "corretto", "dubbio"] + ["gia' corretto"] * (dove == "p"))
        for _ in range(r.randint(0, 3)):
            sigla = f"k{n}{dove}{len(tutte)}"
            prima, dopo = r.choice(PEZZI_)
            campo = r.choice(["PERCHE", "REFUSO", "REFUSO"])
            come = r.choice(["intera", "intera", "sola", "senza dopo", "senza prima", "uguale"])
            detto_ = f"{campo}: {sigla} la pagina stampa " + r.choice([f"«{dopo or prima}»", "altro", f"«{r.choice(PEZZI_)[0]}»"])
            if come == "sola" and campo == "PERCHE" and esito_ in ("giusto", "gia' corretto"):
                continue   # la ragione di un giusto non e' una cosa vista
            if come == "uguale" and campo == "PERCHE" and esito_ == "giusto":
                continue
            out += [detto_] + {"intera": [f"PRIMA: {prima}", f"DOPO: {dopo}"], "sola": [], "senza dopo": [f"PRIMA: {prima}"], "senza prima": [f"DOPO: {dopo}"], "uguale": [f"PRIMA: {prima}", f"DOPO: {prima}"]}[come]
            tutte[sigla] = (prima, dopo) if come == "intera" else None, campo == "REFUSO" and (dove == "p" or "«absorbtion»" in detto_)
        return [f"=== {'b001' if dove == 'b' else 'p:a1'} {esito_}", *out]
    return righe("b"), righe("p")


def conservate(giri: int) -> list:
    persi_ = []
    for giro_ in range(giri):
        r, tutte = random.Random(giro_), {}
        lettori_ = [che_scrive(r, n, tutte) for n in (1, 2)]
        dato = {"a1": {"stato": "visto", "esito": "ok", "chi": CHI}} if r.random() < 0.2 else None
        *_, d_ = con_un_refuso(f"conserva-{giro_}", lettori_, dato)
        dati_ = L.leggi(d_.raw, d_.suf)
        scritto_ = json.dumps([dati_["proposte"], dati_["punti"]], ensure_ascii=False)
        # di due lettori che chiamano un refuso lo stesso punto valgono le parole del primo, e i nomi di tutti e due
        dicono_ = {x["modello"] for x in ((dati_["punti"].get("a1") or {}).get("refuso") or {}).get("lettori", [])}
        for sigla, (c__, del_punto_) in tutte.items():
            if f"{sigla} " not in scritto_ and not (del_punto_ and f"modello-{sigla[1]}" in dicono_) and not (c__ and any(L.compresa({"prima": c__[0], "dopo": c__[1]}, p["testo"], p["nuovo"]) for p in dati_["proposte"])):
                persi_.append((giro_, sigla, lettori_, [(p["nuovo"], p["dubbi"]) for p in dati_["proposte"]]))
    return persi_


persi_ = conservate(120)
esito("cio' che un lettore ha scritto, qualunque esito abbia dato e comunque lo abbia scritto, sta sempre in una proposta, in un refuso o in un dubbio", not persi_, (len(persi_), persi_[:2]))

# due letture dello stesso modello valgono per una, e chi manca e' il lettore che adesso ha un altro modello
stesso_m, d_s = due_consegne("stesso-modello", ["=== b001 giusto", "=== b002 giusto"], ["=== b001 giusto", "=== b002 giusto"]), C.Doc(LAVORO / "stesso-modello" / "doc.pdf", None)
due_lettori(stesso_m, modello="modello-uno")
detto(L.applica, stesso_m)
del_modello = [(resta(d_s), a_chi(d_s))]
for uno_, due_ in (("modello-due", "modello-uno"), ("modello-tre", "modello-quattro")):   # la persona li scambia, o li cambia tutti e due
    MANDATI.update({"rilettura": uno_, "rilettura-2": due_})
    del_modello.append(a_chi(d_s))
MANDATI.update({"rilettura": "modello-uno", "rilettura-2": "modello-due"})
(stesso_m / "letture" / "lettore-2.txt").write_text(A.join([*cambia_in("b001", "8"), "=== b002 giusto", "=== FINE", ""]), encoding="utf-8")
detto(L.applica, stesso_m)
di_tutte = [(p["nuovo"], p["letture"]) for p in L.leggi(d_s.raw, d_s.suf)["proposte"]]
esito("due letture dello stesso modello valgono per una, con le correzioni di tutte e due, e quella che manca si chiede al lettore che adesso ha un modello diverso", del_modello == [
    (["One x = 2.", "Two."], {"One": (2,), "Two.": (2,)}), {"One": (1,), "Two.": (1,)}, {"One": (2,), "Two.": (2,)}] and di_tutte == [("One x = 8.", 1)], (del_modello, di_tutte))
# cio' che una versione di prima contava letto da un lettore solo: aspetta l'altro, salvo in un documento gia' verificato
di_prima, d_v = {}, carta("di-prima", [("testo", "One x = 2."), ("testo", "Two.")])
VECCHI = {c: {"chi": x, "modello": "modello-due", "letture": 1, "esito": "giusto"} for c, x in zip(L.chiavi(*L.paragrafi_e_mappa(d_v.raw, d_v.suf, d_v.md)).values(), ("assistente", CHI))}
for riga_ in ({"riga": "in corso (2026-01-01): 1 punti da guardare"}, {"riga": "verificato il 2026-01-01"}, {"riga": "in corso (2026-01-01): 1 punti da guardare", "gia_verificato": True}):
    L.scrivi(d_v.raw, d_v.suf, {"letti": dict(VECCHI), "proposte": [], "punti": {}})
    (d_v.raw / "stato-verifica.json").write_text(json.dumps(riga_), encoding="utf-8")
    di_prima[str(riga_)] = (resta(d_v), a_chi(d_v), L.conti(d_v.raw, d_v.suf, d_v.md)["letti_da_uno"])
esito("un paragrafo che una versione di prima contava letto da un lettore solo aspetta l'altro, di un modello diverso; uno che ha approvato la persona no, e nemmeno quelli di un documento gia' "
      "verificato, che lo resta anche se poi si riapre", list(di_prima.values()) == [(["One x = 2."], {"One": (1,)}, 0), ([], {}, 1), ([], {}, 1)], di_prima)
# e di una correzione che allora ha visto un lettore solo si chiede l'altro: se la dice giusta non la toglie, e due nuovi la perderebbero
vecchia = consegna_di("vecchia-da-uno", d_v := carta("vecchia-da-uno", [("testo", "One x = 2."), ("testo", "Two.")]), [*cambia_in("b001", "5"), "=== b002 dubbio", "PERCHE: macchia"])
detto(L.applica, vecchia, ["modello-uno"])
(d_v.raw / "rilettura.json").write_text(json.dumps({**json.loads((d_v.raw / "rilettura.json").read_text(encoding="utf-8")), "in_sospeso": {}}), encoding="utf-8")
chi_manca = a_chi(d_v)
detto(L.applica, consegna_di("vecchia-l-altro", d_v, ["=== b001 giusto", "=== b002 giusto"]), ["modello-due"])
di_due = {p["testo"]: (p["nuovo"], p["dubbi"], p["letture"], p.get("viste_da")) for p in L.leggi(d_v.raw, d_v.suf)["proposte"]}
esito("di una correzione, o di un dubbio, che in una versione di prima ha visto un lettore solo si chiede l'altro lettore, e se lui dice giusto la correzione e il dubbio restano, contati una volta",
      chi_manca == {"One": (2,), "Two.": (2,)} and di_due == {"One x = 2.": ("One x = 5.", [], 2, {"tutti": 0, "uno_solo": 1}), "Two.": ("Two.", ["macchia"], 2, {"tutti": 0, "uno_solo": 0})}
      and L.leggi(d_v.raw, d_v.suf)["viste_da"] == {"uno_solo": 1} and not a_chi(d_v), (chi_manca, di_due, L.leggi(d_v.raw, d_v.suf)["viste_da"]))
esito("due lettori: un paragrafo e' giusto se lo dicono tutti e due, l'errore visto da uno solo diventa una correzione, e un punto e' giusto se lo dicono tutti; "
      "se una lettura manca la correzione dell'altro va gia' alla persona, e poi si conta con tutte e due", primo_giro == (
          {"One x = 2.": "One x = 5.", "Two x = 2.": "Two x = 3.", "Four x = 2.": "Four x = 7.", "Five.": "Five."}, ["macchia"], [], ["assistente"], {"0a1": "giusto", "0a2": "dubbio"}, False)
      and quarta == [("Four x = 7.", 2)], (primo_giro, quarta, out))

# il secondo lettore risponde quando la consegna e' gia' registrata: la sua lettura si aggiunge, e cio' che c'era non si conta due volte. Ogni paragrafo
# porta i modelli di chi l'ha letto
tardi_ = consegna_di("tardi", carta("tardi", [("testo", x) for x in ("One x = 2.", "Two x = 2.", "Three.", "Four.")]),
                     ["=== b001 giusto", *cambia_in("b002", "3"), "=== b003 giusto", "=== b004 giusto"])
d_t, e_ = C.Doc(LAVORO / "tardi" / "doc.pdf", None), json.loads((tardi_ / "elenco.json").read_text(encoding="utf-8"))
due_lettori(tardi_)
due_t = tardi_ / "letture" / "lettore-2.txt"
due_t.write_text(A.join([*cambia_in("b002", "3"), "=== b003 giusto", ""]), encoding="utf-8")
giri_t = []
for righe_t in (None, ["=== b004 giusto"], [*cambia_in("b001", "9"), "=== b004 giusto", "=== FINE"]):
    if righe_t:
        due_t.write_text(A.join([*cambia_in("b002", "3"), "=== b003 giusto", *righe_t, ""]), encoding="utf-8")
    detto(L.applica, tardi_)
    dati, (blocchi, elementi) = L.leggi(d_t.raw, d_t.suf), L.paragrafi_e_mappa(d_t.raw, d_t.suf, d_t.md)
    chi_ = {blocchi[k].split()[0]: dati["letti"][c] for k, c in L.chiavi(blocchi, elementi).items() if c in dati["letti"]} | {p["testo"].split()[0]: p for p in dati["proposte"]}
    giri_t.append(({k: (x["modello"].count("modello"), x["letture"]) for k, x in chi_.items()}, dati["viste_da"], len(dati["letti"]), L.conti(d_t.raw, d_t.suf, d_t.md)))
esito("una lettura che arriva quando la consegna e' gia' registrata si aggiunge: il paragrafo porta i modelli di chi l'ha letto davvero, l'errore che lei sola ha visto diventa una "
      "correzione, e cio' che era gia' nel conto non si conta due volte", [x[:3] for x in giri_t] == [
          ({"Two": (2, 2), "Three.": (2, 2)}, {"tutti": 1}, 1), ({"Two": (2, 2), "Three.": (2, 2), "Four.": (2, 2)}, {"tutti": 1}, 2),
          ({"One": (2, 2), "Two": (2, 2), "Three.": (2, 2), "Four.": (2, 2)}, {"tutti": 1, "uno_solo": 1}, 2)]
      and [(x[3]["aspettano_l_altro"], x[3]["letti_da_uno"], x[3]["modelli"]) for x in giri_t] == [(n, 0, ["modello-due", "modello-uno"]) for n in (2, 1, 0)], giri_t)
# cio' che la persona ha deciso non torna a chiedersi se la stessa consegna si registra ancora, e un lettore solo non toglie cio' che due hanno trovato
dati = L.leggi(d_t.raw, d_t.suf)
sua = next(p for p in dati["proposte"] if p["testo"].startswith("Two"))
sua["stato"], dati["letti"][sua["codice"][2:]] = "lasciata", {"chi": CHI, "esito": "tenuto"}
L.scrivi(d_t.raw, d_t.suf, dati)
detto(L.applica, tardi_)
detto(L.applica, consegna_di("tardi-uno-solo", d_t, [f"=== b00{k} giusto" for k in (1, 2, 3, 4)]))
esito("un paragrafo che la persona ha voluto tenere com'era non torna fra le correzioni quando la stessa consegna si registra ancora, e una correzione di due lettori non "
      "la toglie un lettore solo", [(p["testo"], p["stato"], p["letture"]) for p in L.leggi(d_t.raw, d_t.suf)["proposte"]] == [("Two x = 2.", "lasciata", 2), ("One x = 2.", "da chiedere", 2)]
      and chi_ha_letto(d_t, "Two x = 2.") == [CHI], L.leggi(d_t.raw, d_t.suf)["proposte"])

# la persona guarda la correzione del primo lettore, scrive lei quella giusta, e solo dopo arriva la lettura del secondo, che ha visto un altro errore nello stesso paragrafo. Accanto
# c'e' un paragrafo gemello, con il testo di prima: cio' che il secondo ha scritto non e' suo
VECCHIO, NUOVO = "A mass of 12 kg in 2021.", "A mass of 16 kg in 2021."
c = consegna_di("cambiato", carta("cambiato", [("testo", VECCHIO), ("testo", VECCHIO), ("testo", "Three.")]),
                ["=== b001 corretto", "PERCHE: la pagina stampa 15", "PRIMA: 12 kg", "DOPO: 15 kg", "=== b002 giusto", "=== b003 giusto"])
d_c = C.Doc(LAVORO / "cambiato" / "doc.pdf", None)
due_lettori(c, punti=[{"codice": "p:0a9", "voce": "b001"}])
detto(L.applica, c)
blocchi, elementi = L.paragrafi_e_mappa(d_c.raw, d_c.suf, d_c.md)


def riscrive(dopo: str) -> None:
    """La persona approva questo testo per il primo paragrafo."""
    blocchi, elementi = L.paragrafi_e_mappa(d_c.raw, d_c.suf, d_c.md)
    codice = "t:" + L.chiavi(blocchi, elementi)[0]
    d_c.md.write_text((A + A).join([dopo] + blocchi[1:]) + A, encoding="utf-8")
    L.R.scrivi_insieme(L.dopo_la_riscrittura(d_c, [{"blocco": 0, "prima": [blocchi[0]], "dopo": [dopo]}] if dopo != blocchi[0] else [], [codice], CHI, elementi, elementi))


def di_ora() -> list[tuple]:
    return [(L.posto_della_proposta(p, *L.paragrafi_e_mappa(d_c.raw, d_c.suf, d_c.md)), p["stato"], len(p["cambi"]), p["dubbi"]) for p in L.leggi(d_c.raw, d_c.suf)["proposte"]]


riscrive(NUOVO)
SUO = ["=== b001 corretto", "PERCHE: la pagina stampa 15", "PRIMA: 12 kg", "DOPO: 15 kg", "PERCHE: la pagina stampa 2012", "PRIMA: in 2021", "DOPO: in 2012",
       "=== b002 giusto", "=== b003 giusto"]
(c / "letture" / "lettore-2.txt").write_text(A.join(SUO + ["=== FINE", ""]), encoding="utf-8")
giri_c = []
for _ in range(2):
    detto(L.applica, c)
    giri_c.append(di_ora())
(c / "letture" / "lettore-2-punti.txt").write_text(A.join(["=== p:0a9 corretto", "PERCHE: manca il due punti", "PRIMA: A mass", "DOPO: A: mass", "=== FINE", ""]), encoding="utf-8")
detto(L.applica, c)
con_i_punti = di_ora()
riscrive(NUOVO)   # la persona guarda i dubbi, e tiene il testo com'e'
detto(L.applica, c)
del_2012, del_segno = (f"{x} (scritta prima che il paragrafo cambiasse: «{p}» diventa «{q}»)" for x, p, q in (("la pagina stampa 2012", "in 2021", "in 2012"), ("manca il due punti", "A mass", "A: mass")))
esito("una correzione di un paragrafo che la persona ha cambiato dopo la consegna diventa un dubbio, con le parole del lettore, sul paragrafo di adesso: non passa a un altro con il testo "
      "di prima, non ripete la correzione che la persona ha gia' deciso, e una volta deciso non torna", giri_c == [[(None, "approvata", 1, []), (0, "da chiedere", 0, [del_2012])]] * 2
      and con_i_punti == [(None, "approvata", 1, []), (0, "da chiedere", 0, [del_2012, del_segno])] and di_ora() == [(None, "approvata", 1, []), (0, "lasciata", 0, [del_2012, del_segno])]
      and resta(d_c) == [] and chi_ha_letto(d_c, NUOVO) == [CHI], (giri_c, con_i_punti, di_ora(), resta(d_c)))
dati = L.leggi(d_c.raw, d_c.suf)
del dati["letti"][L.chiavi(blocchi, elementi)[2]]
L.scrivi(d_c.raw, d_c.suf, dati)
d_c.md.write_text(d_c.md.read_text(encoding="utf-8").replace("Three.", "Three, and four."), encoding="utf-8")
(c / "letture" / "lettore-2.txt").write_text(A.join(SUO[:-1] + ["=== b003 dubbio", "PERCHE: non si legge", "=== FINE", ""]), encoding="utf-8")
_, out = detto(L.applica, c)
esito("se il paragrafo cambiato non lo ha approvato nessuno torna ai lettori, e la lettura del testo di prima non vale", resta(d_c) == ["Three, and four."]
      and "senza esito: 1" in out and not any("non si legge" in p["dubbi"] for p in L.leggi(d_c.raw, d_c.suf)["proposte"]), (out, resta(d_c)))

# un paragrafo tolto dopo la consegna, e altri due con lo stesso testo: di quale sia la lettura non si sa, e non e' di nessuno
d_u = carta("tolto", [("testo", "x = 2"), ("testo", "One."), ("testo", "x = 2"), ("testo", "x = 2")])
tolta = consegna_di("tolto", d_u, ["=== b001 giusto", "=== b002 giusto", *cambia_in("b003", "9"), "=== b004 giusto"])
d_u.md.write_text((A + A).join(["Zero.", "x = 2", "One.", "Two.", "x = 2"]) + A, encoding="utf-8")
(d_u.raw / "mappa.json").write_text(json.dumps({"elementi": [{"tipo": "testo", "fonti": [zona(1, 50, 50 + 40 * n, 290, 80 + 40 * n)]} for n in range(5)]}), encoding="utf-8")
rc, out = detto(in_due, tolta)
esito("la lettura di un paragrafo che non c'e' piu', con il suo testo in altri due posti, non passa a nessuno dei due", rc == 0 and "giusti: 1, da correggere: 0" in out
      and "senza esito: 3" in out and resta(d_u) == ["Zero.", "x = 2", "Two.", "x = 2"], (rc, out, resta(d_u)))

# la verifica che segue le letture puo' cadere, e la stessa consegna si registra di nuovo: un paragrafo che ha letto uno solo non diventa letto da due
di_nuovo, d_n = due_consegne("di-nuovo", ["=== b001 giusto", *cambia_in("b002", "9")], ["=== b002 giusto"]), C.Doc(LAVORO / "di-nuovo" / "doc.pdf", None)
volte = []
for _ in range(3):
    detto(L.applica, di_nuovo)
    dati = L.leggi(d_n.raw, d_n.suf)
    volte.append((resta(d_n), [len(x) for x in dati["in_sospeso"].values()]))
esito("la stessa consegna registrata piu' volte non fa di una lettura due", volte == [(["One x = 2."], [1])] * 3, volte)

d = carta("non-aperte", [("testo", x) for x in ("One.", "Two.", "Three.", "Four.")])
IMMAGINI = [{"codice": "f001", "sigla": "KXRP", "voci": ["b001", "b002"]}, {"codice": "f002", "sigla": "TWMC", "voci": ["b003"]}, {"codice": "f003", "sigla": "HJLN", "voci": ["b003", "b004"]}]
c = consegna_di("non-aperte", d, ["=== f001 KXRF", "=== b001 giusto", "=== b002 giusto", "=== f002 twmc", "=== b003 giusto", "=== b004 giusto"], IMMAGINI)
(c / "letture" / "lettore-1-punti.txt").write_text("=== p:0a4b giusto" + A + "PERCHE: e' cosi'" + A + "=== FINE" + A, encoding="utf-8")
finiti = L.manca(c) == []
rc, out = detto(in_due, c)
esito("di un'immagine senza la sua sigla il lettore non ha aperto niente: le sue voci restano da leggere, anche quella che sta a meta' in un'altra, e cio' che "
      "dice dei loro punti non vale; una lettera della sigla letta male non conta",
      finiti and rc == 0 and "giusti: 2, da correggere: 0, in dubbio: 0, di immagini non aperte: 2" in out and resta(d) == ["Three.", "Four."]
      and L.leggi(d.raw, d.suf)["punti"] == {}, (finiti, out, resta(d)))

# ---------------------------------------------------------------- una scritta che sta in una figura
SCRITTE = [("figura", "![Figure 1](figures/p001-fig01.png)"), ("testo", "Salt 20% Salt 40%"), ("testo", "A lost line of the page."), ("testo", "The image shows a gel.")]
d = carta("scritte", SCRITTE)
mappa_ = json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))
mappa_["elementi"][0]["riquadro"] = zona(0, 40, 40, 300, 125)["bbox"]   # l'immagine arriva fin sotto la prima scritta, e non alle altre
mappa_["elementi"][3]["fonti"] = [zona(0, 60, 50, 200, 70)]
(d.raw / "mappa.json").write_text(json.dumps(mappa_), encoding="utf-8")
togli = [r for k, t in ((2, SCRITTE[1][1]), (3, SCRITTE[2][1]), (4, SCRITTE[3][1])) for r in (f"=== b00{k} corretto", "PERCHE: e' una scritta della figura", f"PRIMA: {t}", "DOPO:")]
detto(in_due, consegna_di("scritte", d, togli))
di = {p["testo"]: p for p in L.leggi(d.raw, d.suf)["proposte"]}
vuota = {"nuovo": None, "cambi": [], "dubbi": []}
resta_, toglie = di.get(SCRITTE[2][1], vuota), [di.get(SCRITTE[k][1], vuota) for k in (1, 3)]
esito("un paragrafo si toglie intero solo se un'immagine salvata mostra quel posto della pagina; se no il testo resta, e cio' che dice il lettore e' un dubbio per la persona",
      all(p["nuovo"] == "" and p["cambi"] and not p["dubbi"] for p in toglie) and resta_["nuovo"] == SCRITTE[2][1] and not resta_["cambi"]
      and resta_["dubbi"] == ["e' una scritta della figura (toglierebbe tutto il paragrafo, e nessuna immagine salvata mostra quel posto della pagina)"], di)
del mappa_["elementi"][0]["riquadro"]
esito("una mappa che non dice il riquadro dell'immagine ne dice il disegno: vale quello", L.immagine_che_mostra(3, [t for _, t in SCRITTE], mappa_["elementi"]) == "figures/p001-fig01.png"
      and L.immagine_che_mostra(1, [t for _, t in SCRITTE], mappa_["elementi"]) == "")
# l'immagine di una tabella con disegni nelle celle mostra anche le parole della tabella, e non sta per loro
CON_LA_TABELLA = [{"tipo": "tabella", "fonti": [zona(0, 60, 50, 200, 70)]}, {"tipo": "figura", "fonti": [zona(0, 55, 45, 205, 75)], "riquadro": zona(0, 55, 45, 205, 75)["bbox"]}]
visto = [L.immagine_che_mostra(0, ["| a | b |", "![Table 1](figures/p001-tab01.png)"], [CON_LA_TABELLA[0], {**CON_LA_TABELLA[1], **x}]) for x in ({"tabella": True}, {})]
esito("l'immagine di una tabella non sta per le sue parole: chi toglie la tabella intera lascia un dubbio, e la tabella resta", visto == ["", "figures/p001-tab01.png"], visto)
esito("ai lettori si dice che una scritta dentro una figura resta, e che si toglie la sola descrizione di un'immagine",
      "Una scritta che sta dentro una figura invece resta" in L.ISTRUZIONI and "La descrizione di un'immagine, che la pagina non stampa" in L.ISTRUZIONI)

# ---------------------------------------------------------------- il giro intero in chat, su un PDF vero
RIGHE = [(770, "A study of gels"), (730, "The liquid fraction fl grows with time, and the gas fraction fg falls."),
         (700, "Sorption kinetics depend on the water content, the salt content and the thickness."),
         (670, "We compared the model with the data of 2021 and found good agreement."), (640, "The last paragraph has no errors at all and must never change.")]
LETTI = ["A study of gels", "The liquid fraction f1 grows with time, and the gas fraction fg falls.",
         "Sorption kinetics depend on the water content the salt content and the thickness.",
         "We compared the model with the data of 2012 and found good agreement.", RIGHE[4][1]]


def pdf_di_prova(righe) -> bytes:
    testo = "BT /F1 12 Tf " + " ".join(f"1 0 0 1 72 {y} Tm ({t}) Tj" for y, t in righe) + " ET"
    oggetti = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               f"<< /Length {len(testo)} >>{A}stream{A}{testo}{A}endstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, pos = "%PDF-1.4" + A, []
    for n, o in enumerate(oggetti, 1):
        pos.append(len(out))
        out += f"{n} 0 obj{A}{o}{A}endobj{A}"
    inizio = len(out)
    out += f"xref{A}0 {len(oggetti) + 1}{A}0000000000 65535 f {A}" + "".join(f"{x:010d} 00000 n {A}" for x in pos)
    return (out + f"trailer{A}<< /Size {len(oggetti) + 1} /Root 1 0 R >>{A}startxref{A}{inizio}{A}%%EOF{A}").encode("latin-1")


def documento(nome: str, righe, letti) -> C.Doc:
    """Un PDF vero con queste righe, letto cosi' da MinerU, passato dalla conversione e dalla verifica."""
    cart = LAVORO / nome
    (cart / "_raw" / "mineru").mkdir(parents=True)
    (cart / "doc.pdf").write_bytes(pdf_di_prova(righe))
    (cart / "_raw" / "mineru" / "middle_json.json").write_text(json.dumps({"pages": [{"page_idx": 0, "blocks": [
        {"type": "doc_title" if k == 0 else "text", "content": [{"type": "text", "content": t}], "bbox": [.1, (842 - y - 13) / 842, .97, (842 - y + 5) / 842]}
        for k, ((y, _), t) in enumerate(zip(righe, letti))]}], "metadata": {}}), encoding="utf-8")
    d = C.Doc(cart / "doc.pdf", None)
    lancia("pdf2md.py", d.pdf)
    lancia("verifica.py", d.pdf, "--aggiorna")
    return d


def sigle_di(lettore: dict) -> list[str]:
    return [f"=== {x['codice']} {x['sigla']}" for x in lettore["immagini"]]


def leggono_tutti(cartella: Path, righe: list[str], punti: bool = False) -> None:
    """La stessa lettura, da ogni lettore della consegna."""
    for x in json.loads((cartella / "elenco.json").read_text(encoding="utf-8"))["lettori"]:
        nome = Path(x["file"]).stem + ("-punti" if punti else "")
        (cartella / "letture" / f"{nome}.txt").write_text(A.join(([] if punti else sigle_di(x)) + righe + ["=== FINE", ""]), encoding="utf-8")


def lancia(programma: str, *a) -> str:
    r = subprocess.run([sys.executable, "-W", "ignore", "-I", "-B", str(QUI / programma), *map(str, a)], capture_output=True)
    if r.returncode:
        raise RuntimeError(f"{programma}: " + (r.stdout + r.stderr).decode("utf-8", "replace")[-1500:])
    return r.stdout.decode("utf-8", "replace")


try:
    import pypdfium2.raw  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError:
    print("nota  il giro in chat non gira: a questo Python mancano pypdfium2 o PIL", flush=True)
else:
    d = documento("chat", RIGHE, LETTI)
    nessun_campione = not (d.raw / "campione.csv").exists()
    lancia("rilettura.py", "prepara", T / "chat", d.pdf)
    elenco = json.loads((T / "chat" / "elenco.json").read_text(encoding="utf-8"))["lettori"]
    istruzioni, punti = ((T / "chat" / n).read_text(encoding="utf-8") for n in ("lettore-1.md", "lettore-1-punti.md"))
    with Image.open(T / "chat" / "immagini" / "f001.png") as im:
        blu = sum(n for n, (r_, g_, b_) in im.convert("RGB").getcolors(1 << 24) if b_ > 140 and r_ < 40)
        testa = sum(n for n, (r_, g_, b_) in im.convert("RGB").crop((0, 0, im.width, 34)).getcolors(1 << 24) if b_ > 140 and r_ < 40)
    sigle = [x["sigla"] for x in elenco[0]["immagini"]]
    esito("ogni immagine porta in testa la sua sigla, che il file del lettore non dice", testa > 100 and len(sigle) == len(set(sigle)) >= 1
          and all(len(s) == 4 and s not in istruzioni for s in sigle), (testa, sigle))
    esito("la consegna porta i paragrafi con l'immagine della pagina e le righe blu con i codici, e in un file a parte, da aprire dopo, i punti della verifica",
          nessun_campione and len(elenco) == L.LETTURE == 2 and elenco[0]["voci"] == elenco[1]["voci"] and len(elenco[0]["voci"]) == 5 and len(elenco[0]["punti"]) >= 3 and blu > 300
          and all(t in istruzioni for t in LETTI) and "p:" not in istruzioni.split("## Immagine")[1] and "p:" in punti, (elenco, blu))
    # il lavoro copiato mentre i lettori leggono: la consegna copiata e' del documento copiato, e i suoi file mandano i lettori li'
    originale, copia_ = T / "da-copiare", T / "copiato"
    shutil.copytree(d.dir, originale / "doc")
    lancia("rilettura.py", "prepara", originale / "_controllo" / "c1", originale / "doc" / "doc.pdf")
    shutil.copytree(originale, copia_)
    com_era = {x.relative_to(originale): x.read_bytes() for x in originale.rglob("*") if x.is_file()}
    leggono_tutti(copia_ / "_controllo" / "c1", [f"=== {v['codice']} giusto" for v in elenco[0]["voci"]])
    fatto_ = lancia("rilettura.py", "applica", copia_ / "_controllo" / "c1")
    scritte = "".join(x.read_text(encoding="utf-8") for x in (copia_ / "_controllo" / "c1").glob("lettore-*.md"))
    esito("una consegna copiata con il suo lavoro si registra nella copia, e i file dei lettori portano le cartelle della copia; nell'originale non cambia niente",
          "giusti: 5" in fatto_ and len(L.leggi(copia_ / "doc" / "_raw", "")["letti"]) == 5 and str(originale) not in scritte and scritte.count(str(copia_ / "_controllo" / "c1" / "letture")) >= 2
          and str(copia_ / "_controllo" / "c1" / "immagini") in scritte and com_era == {x.relative_to(originale): x.read_bytes() for x in originale.rglob("*") if x.is_file()}, fatto_)
    esito("ogni voce della consegna porta il posto del suo paragrafo nella pagina", len({v["posto"] for v in elenco[0]["voci"]}) == 5
          and [v["posto"] for v in elenco[0]["voci"]] == [L.posto(x) for x in json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))["elementi"] if x["tipo"] in L.DA_LEGGERE], elenco)
    di = {riga: v["codice"] for v in elenco[0]["voci"] for riga in LETTI if riga in v["testo"]}   # il titolo ha il suo «#»
    dei_punti = [p["codice"] for p in elenco[0]["punti"]]
    leggono_tutti(T / "chat", [
        f"=== {di[LETTI[0]]} giusto", f"=== {di[LETTI[1]]} corretto", "PERCHE: la pagina stampa fl, con la lettera elle", "PRIMA: f1 grows", "DOPO: fl grows",
        f"=== {di[LETTI[2]]} corretto", "PERCHE: manca la virgola dopo content", "PRIMA: water content the", "DOPO: water content, the",
        f"=== {di[LETTI[3]]} corretto", "PERCHE: la pagina stampa 2021", "PRIMA: 2012", "DOPO: 2021", f"=== {di[LETTI[4]]} giusto"])
    leggono_tutti(T / "chat", [f"=== {p} gia' corretto" for p in dei_punti], punti=True)
    lancia("rilettura.py", "applica", T / "chat", "--modello", "un-modello", "un-altro")
    lancia("verifica.py", d.pdf)
    n_t = lancia("controllo.py", "prepara", d.pdf)

    def messaggio() -> dict:
        return json.loads(lancia("controllo.py", "messaggio", d.pdf))

    def risposta(m: dict, parole: str) -> dict:
        return json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--testo", parole, "--chi", CHI))

    m = messaggio()
    esito("il primo messaggio e' una correzione gia' scritta: il perche' del lettore, il prima e il dopo, l'immagine della pagina, e una domanda sola",
          ", T 3)" in n_t and m["voci"][0].startswith("t:") and any(v.startswith("p:") for v in m["voci"]) and len(m["ritagli"]) == 1 and Path(m["ritagli"][0]).is_file()
          and m["messaggio"].startswith("**Correzione 1 di 3** · p. 1 · ritaglio 1") and "Perché: la pagina stampa fl, con la lettera elle" in m["messaggio"]
          and "Prima:" in m["messaggio"] and "Dopo:" in m["messaggio"] and m["messaggio"].count("?") == 1 and "f1 grows" in d.md.read_text(encoding="utf-8"), m)
    r = risposta(m, "salta")
    m2 = messaggio()
    r2 = risposta(m2, "sì")
    esito("«salta» la lascia per dopo; al «sì» la correzione entra subito, e chiude anche i punti della verifica nello stesso paragrafo",
          r["saltate"] == [m["voci"][0]] and m2["voci"][0] != m["voci"][0] and "manca la virgola" in m2["messaggio"] and r2["registrate"] == m2["voci"]
          and "water content, the" in d.md.read_text(encoding="utf-8") and "f1 grows" in d.md.read_text(encoding="utf-8")
          and not set(m2["voci"]) & set(R.voci_aperte(d)), (r, m2, r2))
    # la persona vuole il testo com'era: l'autore ha scritto 2012, dice lei
    m3 = messaggio()
    r3 = risposta(m3, "no, lascia 2012")
    copia = Path(r3["copia"])
    gia_proposta = "2021" in copia.read_text(encoding="utf-8")
    copia.write_text(copia.read_text(encoding="utf-8").replace("2021", "2012"), encoding="utf-8")
    x = json.loads(lancia("riscrivi.py", "mostra", d.pdf, "--voci", r3["alla_sessione"][0]["codice"]))
    y = json.loads(lancia("riscrivi.py", "registra", d.pdf, "--chi", CHI, "--impronta", x["impronta"]))
    esito("le parole che chiedono altro vanno alla sessione, con la copia che porta gia' la correzione; e il testo che la persona vuole tenere resta, letto da lei",
          r3["alla_sessione"][0]["parole"] == "no, lascia 2012" and gia_proposta and R.DOMANDA_COM_E in x["messaggio"] and y["entrato"]
          and "2012" in d.md.read_text(encoding="utf-8") and [p["stato"] for p in L.leggi(d.raw, d.suf)["proposte"]] == ["da chiedere", "approvata", "lasciata"]
          and chi_ha_letto(d, LETTI[3]) == [CHI], (r3, x, y, L.leggi(d.raw, d.suf)))
    # le voci che restano, e in fondo quella saltata
    ordine = []
    for _ in range(8):
        m = messaggio()
        if not m.get("messaggio"):
            break
        ordine.append(m["voci"][0])
        risposta(m, "sì, vale il testo" if m.get("lettere") else "sì a tutte" if len(m["voci"]) > 1 and m["voci"][0].startswith("p:") else "sì")
    stato = json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))
    esito("la correzione saltata torna alla fine, e nessun punto del suo paragrafo si chiede da solo prima di lei", ordine and ordine[-1].startswith("t:")
          and m.get("messaggio") is None and "fl grows" in d.md.read_text(encoding="utf-8"), (ordine, m))
    lancia("verifica.py", d.pdf)
    stato = json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))
    esito("con ogni paragrafo letto, ogni correzione decisa e nessun punto aperto il documento e' «verificato», e lo stato dice chi ha letto che cosa",
          stato["riga"].startswith("verificato il ") and "Testo riletto sulle pagine: 5 paragrafi (2 dall'assistente, 3 da una persona), 2 corretti e approvati." in stato["riga"]
          and stato["rilettura"]["modelli"] == ["un-altro", "un-modello"], stato)
    d.md.write_text(d.md.read_text(encoding="utf-8").replace("no errors at all", "no errors"), encoding="utf-8")
    lancia("verifica.py", d.pdf)
    stato = json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))
    esito("un paragrafo cambiato a mano nel file torna da rileggere, e il documento non e' piu' «verificato»",
          stato["riga"].startswith("in corso") and "testo da rileggere sulle pagine (4 paragrafi letti su 5)" in stato["riga"], stato["riga"])

    # cio' che manca si prepara per il solo lettore che manca, con le sole immagini delle sue voci; a due volte non si prepara piu' niente
    d = documento("manca-uno", RIGHE, [t for _, t in RIGHE])
    consegne = [T / f"manca-uno-{k}" for k in range(3)]
    detto_1 = lancia("rilettura.py", "prepara", consegne[0], d.pdf)
    lettori_1 = json.loads((consegne[0] / "elenco.json").read_text(encoding="utf-8"))["lettori"]
    for x, saltate_ in zip(lettori_1, ((), (4,))):   # il secondo salta l'ultima voce
        (consegne[0] / "letture" / f"{Path(x['file']).stem}.txt").write_text(A.join(sigle_di(x) + [f"=== {v['codice']} giusto" for k, v in enumerate(x["voci"]) if k not in saltate_] + ["=== FINE", ""]), encoding="utf-8")
    lancia("rilettura.py", "applica", consegne[0], "--modello", *(L.modelli.nel_mandato(x) or x for x in L.LETTORI))
    detto_2 = lancia("rilettura.py", "prepara", consegne[1], d.pdf)
    lettori_2 = json.loads((consegne[1] / "elenco.json").read_text(encoding="utf-8"))["lettori"]
    detto_3 = lancia("rilettura.py", "prepara", consegne[2], d.pdf)
    esito("un paragrafo che un lettore ha saltato si prepara per lui solo, con la sola immagine che lo mostra; chiesto due volte non si prepara piu'",
          "paragrafi: 5, lettori: 2" in detto_1 and [x["lettura"] for x in lettori_1] == [1, 2] and lettori_1[0]["immagini"] == lettori_1[1]["immagini"]
          and "paragrafi: 1, lettori: 1" in detto_2 and [(x["lettura"], [v["testo"] for v in x["voci"]]) for x in lettori_2] == [(2, [RIGHE[4][1]])]
          and len(list((consegne[1] / "immagini").iterdir())) == 1 and "paragrafi: 0, lettori: 0" in detto_3, detto_1 + detto_2 + detto_3 + str(lettori_2))

    # una scritta che l'immagine salvata mostra: la persona vede anche l'immagine
    d = documento("in-figura", RIGHE[:2], LETTI[:2])
    blocchi = R.blocchi_di(d.md.read_text(encoding="utf-8")) + ["![Figure 1](figures/p001-fig01.png)"]
    d.md.write_text((A + A).join(blocchi) + A, encoding="utf-8")
    mappa_ = json.loads((d.raw / "mappa.json").read_text(encoding="utf-8"))
    dove_ = mappa_["elementi"][-1]["fonti"][0]
    mappa_["elementi"].append({"tipo": "figura", "fonti": [dict(dove_, i=9)], "riquadro": [0.05, dove_["bbox"][1] - 0.01, 0.99, 0.9]})
    (d.raw / "mappa.json").write_text(json.dumps(mappa_), encoding="utf-8")
    (d.dir / "figures").mkdir(exist_ok=True)
    Image.new("RGB", (30, 20), "white").save(d.dir / "figures" / "p001-fig01.png")
    detto(in_due, consegna_di("in-figura", d, ["=== b002 giusto", "=== b003 corretto", "PERCHE: sta nella figura", f"PRIMA: {LETTI[1]}", "DOPO:"]))
    lancia("controllo.py", "prepara", d.pdf)
    m = messaggio()
    esito("di una scritta che si toglie il messaggio mostra anche l'immagine salvata, dove si deve leggere", len(m["ritagli"]) == 2 and Path(m["ritagli"][1]).name == "p001-fig01.png"
          and "ritaglio 2, l'immagine salvata" in m["messaggio"] and "(niente: il testo si toglie)" in m["messaggio"], m)

    # lo stesso testo in due posti, sbagliato nel secondo: il «sì» cambia il secondo, e il primo resta com'era
    GEMELLE = [(770, "A note on masses"), (730, "Here the mass is 12 kg."), (690, "Some other words are between them."), (650, "Here the mass is 15 kg.")]
    d = documento("gemelle", GEMELLE, [GEMELLE[k][1] for k in (0, 1, 2, 1)])
    lancia("rilettura.py", "prepara", T / "gemelle", d.pdf)
    x = json.loads((T / "gemelle" / "elenco.json").read_text(encoding="utf-8"))["lettori"][0]
    leggono_tutti(T / "gemelle", [f"=== {v['codice']} giusto" for v in x["voci"][:-1]] + [
        f"=== {x['voci'][-1]['codice']} corretto", "PERCHE: la pagina stampa 15", "PRIMA: 12 kg", "DOPO: 15 kg"])
    leggono_tutti(T / "gemelle", [f"=== {p['codice']} gia' corretto" for p in x["punti"]], punti=True)
    lancia("rilettura.py", "applica", T / "gemelle")
    lancia("verifica.py", d.pdf)
    lancia("controllo.py", "prepara", d.pdf)
    m = messaggio()
    risposta(m, "sì")
    blocchi = R.blocchi_di(d.md.read_text(encoding="utf-8"))
    esito("di due paragrafi con lo stesso testo il «sì» corregge quello che il lettore ha visto sbagliato", "Perché: la pagina stampa 15" in m["messaggio"]
          and blocchi[-3:] == ["Here the mass is 12 kg.", GEMELLE[2][1], "Here the mass is 15 kg."] and resta(d) == [], (m, blocchi))

    # un refuso che la pagina stampa e che la lettura ha gia' scritto giusto: dal lettore al messaggio, al «sì», al certificato. Il certificato dice approvato solo cio' che il messaggio le ha detto
    def al_certificato(nome: str, insieme: bool, segno: str) -> dict:
        """Due lettori: tutti e due dicono il refuso, o solo il secondo, che risponde quando la persona ha gia' detto di «sì» al punto; segno e' cio' che la lettura ha al posto di una virgola. Rende i messaggi, le risposte e i refusi del certificato dopo ognuna, e lo stato alla fine."""
        d = documento(nome, [(770, "A study of gels"), (730, "The absorbtion of the gel is fast, and teh bed is wet."), (690, "The last paragraph has no errors.")],
                      ["A study of gels", f"The absorption of the gel is fast{segno} and the bed is wet.", "The last paragraph has no errors."])
        lancia("rilettura.py", "prepara", T / nome, d.pdf)
        elenco_ = json.loads((T / nome / "elenco.json").read_text(encoding="utf-8"))["lettori"]
        note_ = {f"p:{r['id']}": r["nota"] for r in C.registro_del(d.f("registro")).righe}
        out_ = {"messaggi": [], "risposte": [], "certificati": [], "voci": []}

        def legge(x: dict, dice_refuso: bool) -> None:
            stem, dice = Path(x["file"]).stem, "REFUSO: la pagina stampa «{}», una parola che non esiste" if dice_refuso else "PERCHE: nessun refuso: la parola del testo, e non «{}», è quella giusta"
            (T / nome / "letture" / f"{stem}.txt").write_text(A.join([*sigle_di(x), *(f"=== {v['codice']} giusto" for v in x["voci"]), "=== FINE", ""]), encoding="utf-8")
            # accanto, nello stesso paragrafo, un segno su cui i lettori hanno un dubbio
            (T / nome / "letture" / f"{stem}-punti.txt").write_text(A.join([*(r for p in x["punti"] for r in ((f"=== {p['codice']} dubbio", "PERCHE: non distinguo il segno") if "punteggiatura" in note_[p["codice"]] else (
                f"=== {p['codice']} giusto", dice.format("absorbtion" if "'b'" in note_[p["codice"]] else "teh")))), "=== FINE", ""]), encoding="utf-8")

        def si_chiede_e_risponde() -> None:
            lancia("rilettura.py", "applica", T / nome, "--modello", "un-modello", "un-altro")
            lancia("verifica.py", d.pdf, "--aggiorna")
            lancia("controllo.py", "prepara", d.pdf)
            while (m := json.loads(lancia("controllo.py", "messaggio", d.pdf))).get("messaggio"):
                r = json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--testo", "sì a tutte" if len(m["voci"]) > 1 and m["voci"][0].startswith("p:") else "sì", "--chi", CHI))
                out_["messaggi"].append(m["messaggio"])
                out_["voci"].append([v[:2] for v in m["voci"]])
                out_["risposte"].append((bool(r.get("registrate")), r.get("avvisi")))
            lancia("controllo.py", "leggi", d.pdf, "--chi", CHI)
            lancia("verifica.py", d.pdf, "--aggiorna")
            lancia("certificato.py", d.pdf)
            c_ = (d.dir / "certificato.md").read_text(encoding="utf-8")
            out_["certificati"].append([r.split(" | ")[1:3] + r.split(" | ")[4:6] for r in c_.split("## Le decisioni")[0].splitlines() if r.startswith("| 1 |")] or [r for r in c_.splitlines() if "nessuno dichiarato" in r])
        legge(elenco_[0], insieme)
        if insieme:
            legge(elenco_[1], True)
        si_chiede_e_risponde()
        if not insieme:
            legge(elenco_[1], True)
            si_chiede_e_risponde()
        out_["stato"] = json.loads((d.raw / "stato-verifica.json").read_text(encoding="utf-8"))["riga"]
        # una proposta il cui punto non c'e' piu' non fa una domanda vuota, e il paragrafo resta letto
        blocchi_, elementi_ = L.paragrafi_e_mappa(d.raw, d.suf, d.md)
        sua, dati_ = list(L.chiavi(blocchi_, elementi_).items())[-1], L.leggi(d.raw, d.suf)
        dati_["letti"].pop(sua[1])
        L.scrivi(d.raw, d.suf, {**dati_, "proposte": [*dati_["proposte"], {"codice": "t:" + sua[1], "testo": blocchi_[sua[0]], "posto": L.posto(elementi_[sua[0]]), "nuovo": blocchi_[sua[0]], "cambi": [], "dubbi": [], "refusi_dei_punti": ["0c0c"],
                                                                      "pagina": 1, "stato": "da chiedere", "quando": "2026-12-01", "letture": 2, "modello": "un-modello,un-altro"}]})
        out_["vuota"] = json.loads(lancia("controllo.py", "messaggio", d.pdf)).get("messaggio"), L.leggi(d.raw, d.suf)["proposte"][-1]["stato"], L.leggi(d.raw, d.suf)["letti"].get(sua[1], {}).get("letture")
        return out_

    def con_altre_parole(nome: str, parole: str, *opzioni: str) -> tuple:
        """Un refuso che il testo ha gia' giusto, a cui la persona risponde con altro da un «sì» nudo. Se le parole vanno alla sessione, lei rimostra con il solo codice che il programma le da', e la persona dice «sì». Rende dove sono
        andate le parole, i refusi dell'ultimo messaggio, quelli del certificato, e le domande che restano quando la consegna si registra di nuovo."""
        d = documento(nome, [(770, "A study of gels"), (730, "The absorbtion of the gel is fast."), (690, "The last paragraph has no errors.")], ["A study of gels", "The absorption of the gel is fast.", "The last paragraph has no errors."])
        lancia("rilettura.py", "prepara", T / nome, d.pdf)
        for x in json.loads((T / nome / "elenco.json").read_text(encoding="utf-8"))["lettori"]:
            stem = Path(x["file"]).stem
            (T / nome / "letture" / f"{stem}.txt").write_text(A.join([*sigle_di(x), *(f"=== {v['codice']} giusto" for v in x["voci"]), "=== FINE", ""]), encoding="utf-8")
            (T / nome / "letture" / f"{stem}-punti.txt").write_text(A.join([*(r for p in x["punti"] for r in (f"=== {p['codice']} giusto", "REFUSO: la pagina stampa «absorbtion», una parola che non esiste")), "=== FINE", ""]), encoding="utf-8")
        lancia("rilettura.py", "applica", T / nome, "--modello", "un-modello", "un-altro")
        lancia("controllo.py", "prepara", d.pdf)
        m = json.loads(lancia("controllo.py", "messaggio", d.pdf))
        r = json.loads(lancia("controllo.py", "risposta", d.pdf, "--impronta", m["impronta"], "--testo", parole, "--chi", CHI))
        x = m
        for y in r["alla_sessione"]:
            x = json.loads(lancia("riscrivi.py", "mostra", d.pdf, "--voci", y["codice"], *opzioni))
            lancia("riscrivi.py", "registra", d.pdf, "--chi", CHI, "--impronta", x["impronta"])
        lancia("certificato.py", d.pdf)
        c_ = (d.dir / "certificato.md").read_text(encoding="utf-8").split("## Le decisioni")[0]
        lancia("rilettura.py", "applica", T / nome, "--modello", "un-modello", "un-altro")
        return bool(r["alla_sessione"]), "Un refuso dell'autore" in x["messaggio"], [r_.split(" | ")[1:3] for r_ in c_.splitlines() if r_.startswith("| 1 |")], sum(p["stato"] == "da chiedere" for p in L.leggi(d.raw, d.suf)["proposte"])

    UNO_ = [["absorbtion", "absorption"]]
    con_altre_ = {"sì, è un refuso": ((), (False, True, UNO_, 0)), "la pagina ha un errore di stampa, lascia il testo così": ((), (True, True, UNO_, 0)), "no, non è un refuso, ma il testo va bene": (("--non-refuso",), (True, False, [], 0))}
    with concurrent.futures.ThreadPoolExecutor(2) as insieme_:
        visti = dict(zip(con_altre_, insieme_.map(lambda x: con_altre_parole(f"altre-parole-{x[0]}", x[1][0], *x[1][1][0]), enumerate(con_altre_.items()))))
    esito("un refuso a cui la persona risponde con altre parole da un «sì» non si perde: se le parole vanno alla sessione il messaggio che lei rimostra lo dice ancora, e il certificato lo dichiara; se la persona dice che non lo e', no, e non si chiede piu'",
          all(visti[k] == y for k, (_, y) in con_altre_.items()), visti)

    # accanto a un refuso, la correzione di una tabella o di una frase che non si ritrova ha anche lei la sua immagine
    d_ = C.Doc(LAVORO / "altre-parole-0" / "doc.pdf", None)
    blocchi_, elementi_ = L.paragrafi_e_mappa(d_.raw, d_.suf, d_.md)
    k_ = next(k for k, b in enumerate(blocchi_) if "absorption" in b)
    suo_ = next(r["id"] for r in C.registro_del(d_.f("registro")).righe if "'b'" in r["nota"])
    p_ = lambda *cambi_, refusi: {"codice": "t:0c0c", "testo": blocchi_[k_], "cambi": [{"prima": x, "dopo": "x", "perche": ""} for x in cambi_], "refusi_dei_punti": [suo_] * refusi}  # noqa: E731
    visti = {k: len(L.ritagli(d_, p, dict(elementi_[k_], tipo=tipo))) for k, (p, tipo) in {"il solo refuso": (p_(refusi=1), "testo"), "con una tabella": (p_("gel", refusi=1), "tabella"), "con una frase": (p_("gel", refusi=1), "testo"),
                                                                                            "la sola tabella": (p_("gel", refusi=0), "tabella")}.items()}
    esito("di ogni cosa che la persona approva le arriva l'immagine: del refuso, e della tabella o della frase che la stessa proposta corregge", visti == {"il solo refuso": 1, "con una tabella": 2, "con una frase": 2, "la sola tabella": 1}, visti)

    NESSUNO_, REFUSI_ = ["| Refusi dell'autore corretti nel testo | nessuno dichiarato |"], [["absorbtion", "absorption"], ["and teh bed", "and the bed"]]
    with concurrent.futures.ThreadPoolExecutor(2) as insieme_:   # ognuno ha il suo documento, e i programmi girano in processi loro
        subito_, dopo_ = insieme_.map(al_certificato, ("gia-giusto", "gia-giusto-dopo"), (True, False), ";,")
    dice_ = lambda m: "**2 refusi dell'autore.** Il testo li corregge già: lì il .md è diverso dal PDF di proposito, e con il tuo «sì» il certificato lo dirà." in m and all(f"- La pagina stampa «{x}», il testo ha «{y}»." in m for x, y in REFUSI_)  # noqa: E731
    esito("un refuso che la pagina stampa, e che il testo ha gia' giusto, passa dal lettore al messaggio, e con il «sì» al certificato: una riga per parola, con chi l'ha trovato e chi l'ha approvato, e una domanda sola",
          len(subito_["messaggi"]) == 1 and dice_(subito_["messaggi"][0]) and subito_["voci"] == [["t:", "p:", "p:", "p:", "p:"]] and subito_["risposte"] == [(True, [])]
          and subito_["vuota"] == (None, "superata", 2) and subito_["certificati"] == [[[*x, "la rilettura (un-modello, un-altro)", CHI] for x in REFUSI_]] and subito_["stato"].startswith("verificato il "), subito_)
    esito("... e se nello stesso paragrafo il lettore ha un dubbio su un altro punto, che lo stesso «sì» chiude, il messaggio lo dice",
          "Un dubbio che l'assistente non sa sciogliere: non distinguo il segno (Nel PDF c'è «,», nel .md «;»)" in subito_["messaggi"][0] and not any("Un dubbio" in m for m in dopo_["messaggi"]), subito_["messaggi"])
    esito("se la persona ha detto di «sì» a un messaggio che di refusi non parlava, il certificato non dice che li ha approvati; quando un lettore lo dice dopo glieli chiede, e li dichiara con il «sì» a quel messaggio",
          len(dopo_["messaggi"]) >= 2 and not any("refusi dell'autore" in m or "refuso dell'autore" in m for m in dopo_["messaggi"][:-1]) and "nessun refuso: la parola del testo" in "".join(dopo_["messaggi"][:-1]) and dice_(dopo_["messaggi"][-1])
          and dopo_["certificati"] == [NESSUNO_, [[*x, "la rilettura (un-altro)", CHI] for x in REFUSI_]] and all(x == (True, []) for x in dopo_["risposte"]) and dopo_["stato"].startswith("verificato il "), dopo_)

print(f"PROVE DI RILETTURA: {sum(ESITI)} su {len(ESITI)} passate", flush=True)
with contextlib.suppress(OSError):
    TEMP.cleanup()
sys.exit(0 if all(ESITI) else 1)

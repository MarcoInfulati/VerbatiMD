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
import json
import os
import subprocess
import sys
import tempfile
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


print(f"PROVE DI PDF2MD: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

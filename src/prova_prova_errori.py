#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di prova_errori.py: gli errori che inserisce cambiano davvero il testo, e mai dove non devono.

Perche' esiste. prova_errori.py misura quanti errori trova la verifica inserendone apposta nel .md, e
la misura e' una delle due prove, con il banco, dopo le quali una regola si tiene (METODO X3): un errore uguale all'originale, o inserito
dentro l'indirizzo di un collegamento, il nome di un comando LaTeX o un codice HTML come &#x27;,
conterebbe come un errore mancato, o trovato, che non c'e', e falserebbe la misura senza che nessuno
lo veda. Prova anche le funzioni dell'insieme fisso, che prove_fisse.py usa: la scelta degli errori, che non dipende
dai punti della verifica, il giro senza errore, la classificazione di una voce, il criterio «sulla strada» per una
correzione della regola e l'intervallo di Clopper-Pearson. La prova chiama le funzioni che inseriscono gli errori, con quaranta semi diversi, su testi
dove ognuna ha da lavorare, e guarda che il testo cambi, che ogni funzione trovi almeno un posto, e
che le zone protette restino come sono. Non serve MinerU ne' il corpus: prova_errori.py importa
verifica.py, che vuole pypdfium2, e la prova gli da' un modulo finto.

Uso:  python -I prova_prova_errori.py        esce con 1 se una prova non passa
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []

GUIDA = r"""
import json, random, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import prova_errori as P
A = chr(10)
TESTO = ("Il valore misurato e' 12,5 kg con un errore di -3 sul totale; vedi [la fonte](http://x.org/a1b2). "
         "Il coefficiente hot-wire vale $\\alpha^{2}$ e la caduta $\\Delta p = -4$. Poi Δ scende. "
         "Una seconda frase segue: Una terza chiude il blocco. Il rate cresce, poi ν e a·b restano.")
TABELLA = "| a | b | c |" + A + "|---|---|---|" + A + "| 1 | 22 | x |" + A + "| 3 | 44 | y |"
HTML = "<table><tr><td>12</td><td>&#x27;7&#x27; ab</td></tr><tr><td>35</td><td>ok</td></tr></table>"
casi = [(nome, f, TABELLA if nome == "celle scambiate" else TESTO,
         "tabella" if nome == "celle scambiate" else "testo") for nome, f in P.TIPI.items()]
esiti = {}
for nome, f, testo, tipo in casi:
    risultati = [f(random.Random(s), testo, tipo) for s in range(40)]
    fatti = [r for r in risultati if r is not None]
    uguali = [r[1] for r in fatti if r[0] == testo]
    esiti[nome] = {"fatti": len(fatti), "uguali": uguali}
# le zone protette: collegamenti e comandi LaTeX restano come sono negli errori che cambiano un carattere
# le zone si nominano qui, non si ricavano da P.PROTETTO: la prova deve fallire anche se la protezione sparisce
protette = [(TESTO.index(z), TESTO.index(z) + len(z)) for z in ("(http://x.org/a1b2)", "\\alpha", "\\Delta")]
toccate = []
# in ogni errore del testo, anche in quelli che tolgono o spostano: ogni zona protetta resta intera nel testo
zone = [TESTO[a:b] for a, b in protette]
for nome, f in P.TIPI.items():
    if nome == "celle scambiate":
        continue
    for s in range(40):
        r = f(random.Random(s), TESTO, "testo")
        if r:
            # «Δ diventato D» toglie apposta il comando della lettera greca, intero: e' l'errore che inserisce
            # e «greca diventata latina» il comando \alpha: sono gli errori che inseriscono
            toccate += [nome for z in zone if z not in r[0] and not (nome == "Δ diventato D" and z == "\\Delta")
                        and not (nome == "greca diventata latina" and z == "\\alpha")]
# anche il \tag{} di una formula e i segni del titolo e della citazione in testa al blocco
for testo_z, zona, in_testa in (("# Il valore 12,5 kg cresce di 3 unita' ogni anno", "# ", True),
                                ("> Una citazione con 7 parole e 12,5 kg qui", "> ", True),
                                ("La formula $E = mc^2 \\tag{3}$ vale per 12 kg", "\\tag{3}", False)):
    for nome, f in P.TIPI.items():
        if nome == "celle scambiate":
            continue
        for s in range(40):
            r = f(random.Random(s), testo_z, "testo")
            if r and not (r[0].startswith(zona) if in_testa else zona in r[0]):
                toccate.append(nome + " su " + zona.strip())
esiti["zone protette toccate"] = toccate
for nome, f in P.TIPI_TABELLA.items():
    risultati = [f(random.Random(s), HTML) for s in range(40)]
    fatti = [r for r in risultati if r is not None]
    esiti[nome] = {"fatti": len(fatti), "uguali": [r[1] for r in fatti if r[0] == HTML],
                   "entita toccate": [r[1] for r in fatti if r[0].count("&#x27;") != 2]}
print(json.dumps(esiti))   # in ASCII: la console di Windows non stampa Δ
"""

with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI)], capture_output=True, env=env)
out = (r.stdout + r.stderr).decode("utf-8", "replace")
try:
    esiti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    esiti = None


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio[-800:])


if esiti is None:
    esito("le funzioni che inseriscono gli errori si lanciano", False, out)
else:
    for nome, e in esiti.items():
        if nome == "zone protette toccate":
            esito("collegamenti e comandi LaTeX restano interi in ogni errore del testo", not e, str(e))
            continue
        esito(f"«{nome}» trova un posto dove lavorare e cambia sempre il testo",
              e["fatti"] > 0 and not e["uguali"] and not e.get("entita toccate"), json.dumps(e, ensure_ascii=False))

# la punteggiatura tolta sta dove la verifica la confronta: mai dentro una formula in linea, mai in un blocco di formula
# o di tabella. Un errore inserito dove la verifica per regola non guarda conterebbe come mancato
GUIDA_PUNT = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r'''
FORMULE = "La somma $a, b; c: d.$ vale. Poi $x, y$ resta."
dentro = []
for s in range(60):
    r = P.punteggiatura_tolta(random.Random(s), FORMULE, "testo")
    if r and not all(f in r[0] for f in ("$a, b; c: d.$", "$x, y$")):
        dentro.append(r[1])
print(json.dumps({"dentro": dentro, "fatti": sum(1 for s in range(60) if P.punteggiatura_tolta(random.Random(s), FORMULE, "testo")),
                  "formula": P.punteggiatura_tolta(random.Random(1), "a, b. c", "formula"),
                  "tabella": P.punteggiatura_tolta(random.Random(1), "| a, b. | c |", "tabella")}))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PUNT, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("«punteggiatura tolta» non toglie un segno dentro una formula in linea, e non lavora in un blocco di formula o di "
      "tabella", bool(visto) and not visto["dentro"] and visto["fatti"] > 0 and visto["formula"] is None
      and visto["tabella"] is None, str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# due misure nello stesso giorno restano tutte e due: la misura di prima e quella di dopo una regola si confrontano
GUIDA_SCRIVI = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + "sys.stdout.reconfigure(encoding='utf-8'); P.scrivi([]); P.scrivi([])" + chr(10)
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SCRIVI, str(QUI)], capture_output=True, env=env)
    misure = list((Path(t) / "_controllo").glob("prova-errori-*.md"))
    esito("due misure nello stesso giorno restano tutte e due", r.returncode == 0 and len(misure) == 2,
          str([f.name for f in misure]) + " " + (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# il capitolo si riconosce dopo «.pdf» e dopo «.PDF»
GUIDA_NOME = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + (
    "print(json.dumps([[p.name, n] for p, n in map(P.documento_e_nome, ['l/LIBRO.PDF:01-a', 'l/libro.pdf:01-a', 'l/x.pdf'])]))" + chr(10))
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NOME, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("il capitolo si riconosce dopo «.pdf» e dopo «.PDF»",
      visto == [["LIBRO.PDF", "01-a"], ["libro.pdf", "01-a"], ["x.pdf", None]],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-300:])

# la tabella rigenerata dalla lettura sbagliata porta le correzioni che pdf2md ha applicato a quel blocco
GUIDA_CORR = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + (
    "c = [{'prima': 'l0', 'dopo': '10'}, {'prima': 'zz', 'dopo': 'qq'}]" + chr(10)
    + "print(json.dumps([P.con_correzioni('| l0 | 7 |', '| l0 | 3 |', '| 10 | 3 |', c),"
    + " P.con_correzioni('| l0 | 7 |', '| l0 | 3 |', '| l0 | 3 |', c), P.con_correzioni('| l0 | l0 |', '| l0 | 3 |', '| 10 | 3 |', c),"
    + " P.con_correzioni('| l0 | 15 |', '| l0 | 10 |', '| l0 | 10 |', c)]))"
    + chr(10))
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CORR, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("la tabella rigenerata dalla lettura sbagliata porta le correzioni applicate a quel blocco, e solo quelle",
      visto == ["| 10 | 7 |", "| l0 | 7 |", "| l0 | l0 |", "| l0 | 15 |"],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-300:])

# un tipo d'errore di CON_SEME_PROPRIO ha il suo generatore: gli errori degli altri tipi e delle tabelle
# restano gli stessi con o senza di lui. La verifica e' finta: registra gli errori inseriti
GUIDA_SEME = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r'''
from pathlib import Path
TESTI = [("Il rate alto, poi ν e a·b. Il valore e' 12,5 kg; poi cresce di 3 unita', e segue: hot-wire vale -3 e $x^{2}$, con Δ alto. Una frase. "
          "Due frasi. Tre frasi.") + " parola" * k for k in range(8)]
H = "<table><tr><td>12</td><td>35</td></tr></table>"
class Finta:
    def __init__(self, pdf, nome):
        self.md = list(TESTI) + ["| 12 | 35 |"]
        self.elementi = [{"tipo": "testo"}] * len(TESTI) + [{"tipo": "tabella"}]
        self.gruppi = [{"md": [k], "zone": [(0, k, None)]} for k in range(len(self.md))]
        self.riga = list(range(1, len(self.md) + 1))
        self.foglie_pg = {0: {(0, k, None)[1:]: {"blocco": {"content": H}} for k in range(len(self.md))}}
        self.mappa = {"file": "x.md"}
        self.punti, self.visti = [], []
    def esegui(self, solo_blocchi=None):
        if solo_blocchi:
            k = next(iter(solo_blocchi))
            self.visti.append([k, self.md[k]])
    def correzioni_applicate(self):
        return []
P.verifica.Verifica = Finta
P.verifica.pdf2md = types.SimpleNamespace(tabella_md=lambda h: h)
def giro(tipi):
    vecchi = dict(P.TIPI)
    P.TIPI.clear()
    P.TIPI.update(tipi)
    fatte = []
    orig = P.verifica.Verifica
    class Registra(orig):
        def __init__(self, *a):
            super().__init__(*a)
            fatte.append(self)
    P.verifica.Verifica = Registra
    esito = P.prova(Path("d/doc.pdf"), None, 3)["esito"]
    P.verifica.Verifica = orig
    P.TIPI.clear()
    P.TIPI.update(vecchi)
    return esito, fatte[0].visti
tutti = dict(P.TIPI)
senza = {k: f for k, f in tutti.items() if k not in P.CON_SEME_PROPRIO}
e1, v1 = giro(tutti)
e2, v2 = giro(senza)
# i blocchi provati, nell'ordine dei tipi: si tolgono quelli dei tipi con il generatore proprio, e il resto e' uguale
tolti, fine = [], 0
for k in tutti:
    n = e1[k]["provati"]
    if k in P.CON_SEME_PROPRIO:
        tolti.append((fine, n))
    fine += n
resto = list(v1)
for a, n in reversed(tolti):
    del resto[a:a + n]
print(json.dumps({"stessi": resto == v2, "vecchi_uguali": all(e1[k] == e2[k] for k in senza),
                  "provati_nuovi": [e1[k]["provati"] for k in tutti if k in P.CON_SEME_PROPRIO],
                  "tabelle": sum(e1[k]["provati"] for k in P.TIPI_TABELLA)}))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEME, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("un tipo d'errore con il generatore proprio non cambia gli errori dei tipi di prima ne' delle tabelle",
      bool(visto) and visto["stessi"] and visto["vecchi_uguali"] and all(visto["provati_nuovi"]) and visto["tabelle"] > 0,
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

# il segno tolto dopo una formula sta solo subito dopo il «$» che chiude una formula in linea, come la verifica la
# riconosce, e prima di una parola di almeno due lettere o in fondo al blocco: mai dentro la formula, mai dopo
# l'apertura, non in un blocco di formula o di tabella. E' la forma su cui la regola lavora, presa largamente: quanti
# di questi errori la regola prende lo conta la prova stessa, nella colonna degli errori senza proposta
GUIDA_SDF = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
T = "Vale $a, b$. Poi $x$, segue $.q$ e $; r$ e $z$: fine (vedi $m$.) Ultima $k$."
tolti = set()
for s in range(80):
    r = P.segno_tolto_dopo_formula(random.Random(s), T, "testo")
    if r:
        k = next(i for i in range(len(T)) if i >= len(r[0]) or T[i] != r[0][i])
        tolti.add(k)
attesi = sorted({T.index("$. Poi") + 1, T.index("$, segue") + 1, T.index("$: fine") + 1, len(T) - 1})
B = "Costa \\$5 e vale $x$, poi segue."
barra = P.segno_tolto_dopo_formula(random.Random(1), B, "testo")
# un «$$» in linea la verifica lo appaia come due «$»: dopo «$m$» qui la regola non vede una formula che si chiude
doppio = [P.segno_tolto_dopo_formula(random.Random(s), "Vale $$w$$, poi $m$, segue.", "testo") for s in range(20)]
# dopo il segno una lettera sola o una cifra: la regola non propone, e l'errore non si inserisce
corti = [P.segno_tolto_dopo_formula(random.Random(s), t, "testo") for s in range(10)
         for t in ("Per $x$, a is.", "Per $x$, 3 is.")]
print(json.dumps({"tolti": sorted(tolti), "attesi": attesi,
                  "formula": P.segno_tolto_dopo_formula(random.Random(1), T, "formula"),
                  "tabella": P.segno_tolto_dopo_formula(random.Random(1), T, "tabella"),
                  "senza": P.segno_tolto_dopo_formula(random.Random(1), "a, b. c $x$ d", "testo"),
                  "barra": barra[0] if barra else None, "barra_attesa": B.replace("$, poi", "$ poi"),
                  "doppio": [d for d in doppio if d], "corti": [c for c in corti if c]}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SDF, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("«segno tolto dopo una formula» toglie solo il segno subito dopo il «$» che chiude una formula in linea, e non "
      "lavora in un blocco di formula o di tabella",
      bool(visto) and visto["tolti"] == visto["attesi"] and visto["formula"] is None and visto["tabella"] is None
      and visto["senza"] is None and visto["barra"] == visto["barra_attesa"] and not visto["doppio"]
      and not visto["corti"],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# con i programmi di prima della regola la verifica non ha ORIGINE_REGOLA: la prova gira lo stesso, e conta come
# proposte della regola le sole con l'origine che la regola scrive
GUIDA_RIP = GUIDA.split("import prova_errori as P")[0] + r"""
import importlib
class Vecchia:
    pass
class Nuova:
    ORIGINE_REGOLA = "origine-di-prova"
sys.modules["luoghi"] = types.SimpleNamespace(CONTROLLO="x")
sys.modules["verifica"] = types.SimpleNamespace(Verifica=Vecchia)
import prova_errori as P
vecchia = P.ORIGINE_REGOLA
sys.modules["verifica"] = types.SimpleNamespace(Verifica=Nuova)
P = importlib.reload(P)
print(json.dumps({"origine": vecchia, "nuova": P.ORIGINE_REGOLA}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RIP, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("con una verifica senza ORIGINE_REGOLA, i programmi di prima della regola, la prova si carica e l'origine e' "
      "«regola»; con la verifica di adesso, il valore della sua classe", visto == {"origine": "regola", "nuova": "origine-di-prova"}, str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# le correzioni della regola generale si contano giuste solo se, applicate al loro posto nel blocco con l'errore,
# rimettono il testo di prima; le proposte che vengono da altro non si contano. Con una verifica finta che propone la
# correzione, la prova conta giusta ogni correzione del segno tolto dopo una formula
GUIDA_REG = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
from pathlib import Path
O = "Vale $x$, poi segue."
E = "Vale $x$ poi segue."
i = E.index("$x$")
R = P.ORIGINE_REGOLA
def pt(prima, dopo, posto, origine=R):
    return {"proposta": {"prima": prima, "dopo": dopo, "origine": origine}, "posto_md": posto}
unita = [P.correzioni_della_regola([pt("$x$ poi", "$x$, poi", [i, i + 7])], E, O),
         P.correzioni_della_regola([pt("$x$ poi", "$x$; poi", [i, i + 7])], E, O),
         P.correzioni_della_regola([pt("$x$ poi", "$x$, poi", [i + 1, i + 8])], E, O),
         P.correzioni_della_regola([pt("$x$ poi", "$x$, poi", [i, i + 7], "giudici"), {"proposta": None}], E, O)]
# un blocco lungo, con la correzione oltre il 160esimo carattere: la sbagliata si mostra con il suo tratto
OL, EL = "Parola " * 40 + O, "Parola " * 40 + E
il = EL.index("$x$")
lunga = P.correzioni_della_regola([pt("$x$ poi", "$x$; poi", [il, il + 7])], EL, OL)
# il criterio e' severo: con un errore che cambia il blocco anche altrove (una frase spostata) anche la correzione giusta
# per il suo tratto conta sbagliata, ed e' il verso prudente; e una correzione sbagliata non conta giusta perche' il suo
# tratto compare altrove nel blocco
OS, ES = "A vale $x$, poi. B segue.", "B segue. A vale $x$ poi."
js = ES.index("$x$")
OT, ET = "Per $T$, and so on. At the wall $T$. and the rest.", "Per $T$ and so on. At the wall $T$. and the rest."
spostata = [P.correzioni_della_regola([pt("$x$ poi", "$x$, poi", [js, js + 7])], ES, OS),
            P.correzioni_della_regola([pt("$T$ and", "$T$. and", [4, 11])], ET, OT),
            P.correzioni_della_regola([pt("$T$ and", "$T$, and", [4, 11])], ET, OT)]
class Finta:
    def __init__(self, pdf, nome):
        self.md = [O] * 6
        self.elementi = [{"tipo": "testo"}] * 6
        self.gruppi = [{"md": [k], "zone": []} for k in range(6)]
        self.riga = list(range(1, 7))
        self.mappa = {"file": "x.md"}
        self.punti = []
    def esegui(self, solo_blocchi=None):
        for k in solo_blocchi or ():
            b = self.md[k]
            if "$ poi" in b:
                j = b.index("$x$")
                self.punti.append({"blocco_md": k, **pt("$x$ poi", "$x$, poi", [j, j + 7])})
    def correzioni_applicate(self):
        return []
P.verifica.Verifica = Finta
P.TIPI.clear()
P.TIPI["segno tolto dopo una formula"] = P.segno_tolto_dopo_formula
e = P.prova(Path("d/doc.pdf"), None, 4)["esito"]["segno tolto dopo una formula"]
V = "Qui $y$ resta."
class Gruppo(Finta):
    def __init__(self, pdf, nome):
        super().__init__(pdf, nome)
        self.md = [O, V] * 3
        self.gruppi = [{"md": [k, k + 1], "zone": []} for k in range(0, 6, 2)]
    def esegui(self, solo_blocchi=None):
        # la verifica controlla il gruppo intero: con l'errore nel blocco k, anche il vicino porta una proposta della
        # regola, giusta per il suo testo e con il suo posto
        for k in solo_blocchi or ():
            if "$ poi" in self.md[k]:
                j = self.md[k].index("$x$")
                self.punti.append({"blocco_md": k, **pt("$x$ poi", "$x$, poi", [j, j + 7])})
                self.punti.append({"blocco_md": k + 1, **pt("$y$ resta.", "$y$, resta.", [4, 14])})
P.verifica.Verifica = Gruppo
eg = P.prova(Path("d/doc.pdf"), None, 3)["esito"]["segno tolto dopo una formula"]
class Muta(Finta):
    def esegui(self, solo_blocchi=None):
        for k in solo_blocchi or ():
            if "$ poi" in self.md[k]:
                self.punti.append({"blocco_md": k, "proposta": None})
P.verifica.Verifica = Muta
em = P.prova(Path("d/doc.pdf"), None, 3)["esito"]["segno tolto dopo una formula"]
class Sbaglia(Finta):
    def esegui(self, solo_blocchi=None):
        for k in solo_blocchi or ():
            if "$ poi" in self.md[k]:
                j = self.md[k].index("$x$")
                self.punti.append({"blocco_md": k, **pt("$x$ poi", "$x$; poi", [j, j + 7])})
P.verifica.Verifica = Sbaglia
es = P.prova(Path("d/doc.pdf"), None, 3)["esito"]["segno tolto dopo una formula"]
# un errore che riceve solo una proposta sbagliata non e' un errore senza proposta
senza = [em["provati"], em["regola_senza"], e["regola_senza"], es["provati"], es["regola_senza"],
         len(es["regola_sbagliate"])]
print(json.dumps({"unita": unita, "lunga": lunga, "spostata": spostata, "senza": senza, "provati": e["provati"], "giuste": e["regola_giuste"],
                  "sbagliate": len(e["regola_sbagliate"]), "gruppo": [eg["provati"], eg["regola_giuste"],
                                                                     len(eg["regola_sbagliate"])]}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_REG, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("una correzione della regola conta giusta solo se rimette il testo di prima al suo posto, e le altre proposte "
      "non contano, nemmeno quelle degli altri blocchi del gruppo; la sbagliata si mostra con il suo tratto, e il "
      "criterio resta severo anche con una frase spostata",
      bool(visto) and [u[0] for u in visto["unita"]] == [1, 0, 0, 0] and [len(u[1]) for u in visto["unita"]] == [0, 1, 1, 0]
      and visto["unita"][1][1] == ["Vale $x$; poi segue."] and visto["unita"][2][1][0].startswith("il prima")
      and visto["lunga"][0] == 0 and "$x$; poi" in visto["lunga"][1][0]
      and [u[0] for u in visto["spostata"]] == [0, 0, 1] and len(visto["spostata"][1][1]) == 1
      and visto["senza"][0] > 0 and visto["senza"][1] == visto["senza"][0] and visto["senza"][2] == 0
      and visto["senza"][3] > 0 and visto["senza"][4] == 0 and visto["senza"][5] == visto["senza"][3]
      and visto["provati"] == 4 and visto["giuste"] == 4 and visto["sbagliate"] == 0
      and visto["gruppo"][0] > 0 and visto["gruppo"][1] == visto["gruppo"][0] and visto["gruppo"][2] == 0,
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

# il rapporto porta i numeri delle correzioni della regola nella tabella, e le sbagliate nell'elenco del file; a schermo
# la tabella si stampa e l'elenco no, perche' con molti documenti non avrebbe tetto
GUIDA_RAPP = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
from pathlib import Path
import io, contextlib
e = {"provati": 4, "trovati": 4, "mancati": [], "regola_giuste": 3, "regola_senza": 1,
     "regola_sbagliate": [{"riga": 7, "errore": "tolto qui", "darebbe": "darebbe qui"}]}
r1 = {"documento": "d1", "file": "x.md", "blocchi_liberi": 3, "esito": {"segno tolto dopo una formula": e}}
r2 = {"documento": "d2", "file": "y.md", "blocchi_liberi": 3, "esito": {"segno tolto dopo una formula": dict(e)}}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    P.scrivi([r1, r2])
md = next(Path(P.CARTELLA_ESITI).glob("prova-errori-*.md")).read_text(encoding="utf-8")
schermo = buf.getvalue()
print(json.dumps({"riga": "| segno tolto dopo una formula | 6 | 2 | 2 |" in md,
                  "elenco": md.count("- segno tolto dopo una formula, riga 7: tolto qui -> darebbe qui") == 2,
                  "schermo_tabella": "| segno tolto dopo una formula | 6 | 2 | 2 |" in schermo,
                  "schermo_elenco": "darebbe qui" in schermo}))
"""
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RAPP, str(QUI)], capture_output=True, env=env)
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("il rapporto somma le correzioni della regola di tutti i documenti nella tabella, ed elenca le sbagliate nel file "
      "e non a schermo", visto == {"riga": True, "elenco": True, "schermo_tabella": True, "schermo_elenco": False},
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# lo spazio prima di un segno dopo una formula sta solo fra il «$» che chiude una formula in linea, come la verifica la
# riconosce, e una virgola o un punto seguiti da uno spazio o in fondo al blocco: mai dentro la formula, mai dopo
# l'apertura, non prima di un altro segno, non in un blocco di formula o di tabella. E la correzione della regola che lo
# toglie, applicata al suo posto, rimette il testo di prima e si conta giusta
GUIDA_SPAZIO = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
T = "Vale $a, b$. Poi $x$, segue $.q$ e $r$; poi $z$: e $w$.5 fine (vedi $m$.) Ultima $k$."
messi = set()
for s in range(80):
    r = P.spazio_prima_del_segno(random.Random(s), T, "testo")
    if r:
        k = next(i for i in range(len(T)) if T[i] != r[0][i])
        if r[0] == T[:k] + " " + T[k:]:
            messi.add(k)
        else:
            messi.add(-1)
attesi = sorted({T.index("$. Poi") + 1, T.index("$, segue") + 1, len(T) - 1})
B = "Costa \\$5 e vale $x$, poi segue."
barra = P.spazio_prima_del_segno(random.Random(1), B, "testo")
doppio = [P.spazio_prima_del_segno(random.Random(s), "Vale $$w$$, poi $m$; segue.", "testo") for s in range(20)]
O = "Vale $x$, poi segue."
E = "Vale $x$ , poi segue."
i = E.index("$x$")
regola = P.correzioni_della_regola([{"proposta": {"prima": "$x$ , poi", "dopo": "$x$, poi", "origine": P.ORIGINE_REGOLA},
                                     "posto_md": [i, i + 9]}], E, O)
print(json.dumps({"messi": sorted(messi), "attesi": attesi,
                  "formula": P.spazio_prima_del_segno(random.Random(1), T, "formula"),
                  "tabella": P.spazio_prima_del_segno(random.Random(1), T, "tabella"),
                  "senza": P.spazio_prima_del_segno(random.Random(1), "a, b. c $x$ d", "testo"),
                  "barra": barra[0] if barra else None, "barra_attesa": B.replace("$, poi", "$ , poi"),
                  "doppio": [d for d in doppio if d], "regola": regola}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SPAZIO, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("«spazio prima di un segno dopo una formula» mette lo spazio solo fra il «$» che chiude una formula in linea e "
      "una virgola o un punto, non lavora in un blocco di formula o di tabella, e la correzione che lo toglie si conta "
      "giusta",
      bool(visto) and visto["messi"] == visto["attesi"] and visto["formula"] is None and visto["tabella"] is None
      and visto["senza"] is None and visto["barra"] == visto["barra_attesa"] and not visto["doppio"]
      and visto["regola"] == [1, []],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# lo spazio prima di una virgola o di un punto sta fra una parola - o una parentesi, una quadra o un asterisco che
# chiudono - e il segno seguito da uno spazio o in fondo al blocco: mai dentro una formula, mai subito dopo il «$» che la
# chiude, che e' l'altro tipo, mai dopo un punto, mai fra due cifre, non in un blocco di formula o di tabella. E la
# correzione della regola fissa che lo toglie, applicata al suo posto, rimette il testo di prima e si conta giusta
GUIDA_PUNTEGGIATURA_SPAZIO = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
T = "Vale 12,5 e $a, b$. Poi alto, segue $x$, e (vedi). E il resto... fine; poi [3]. Ultima frase."
messi = set()
for s in range(120):
    r = P.spazio_prima_della_punteggiatura(random.Random(s), T, "testo")
    if r:
        k = next(i for i in range(len(T)) if T[i] != r[0][i])
        messi.add(k if r[0] == T[:k] + " " + T[k:] else -1)
attesi = sorted({T.index(", segue"), T.index("). E il") + 1, T.index("]. Ultima") + 1, len(T) - 1})
O = "Poi alto, segue."
E = "Poi alto , segue."
regola = P.correzioni_della_regola([{"proposta": {"prima": "alto , segue", "dopo": "alto, segue", "origine": P.ORIGINE_REGOLA},
                                     "posto_md": [4, 16]}], E, O)
print(json.dumps({"messi": sorted(messi), "attesi": attesi,
                  "formula": P.spazio_prima_della_punteggiatura(random.Random(1), T, "formula"),
                  "tabella": P.spazio_prima_della_punteggiatura(random.Random(1), T, "tabella"),
                  "senza": P.spazio_prima_della_punteggiatura(random.Random(1), "Vale $x$, poi 12,5 e $a. b$ e... no", "testo"),
                  "regola": regola}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PUNTEGGIATURA_SPAZIO, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("«spazio prima di una virgola o di un punto» mette lo spazio fra una parola e il segno, fuori dalle formule e non "
      "dopo il «$» che ne chiude una, non fra due cifre ne' dopo un altro punto, non lavora in un blocco di formula o di "
      "tabella, e la correzione della regola fissa che lo toglie si conta giusta",
      bool(visto) and visto["messi"] == visto["attesi"] and visto["formula"] is None and visto["tabella"] is None
      and visto["senza"] is None and visto["regola"] == [1, []],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# chi legge l'uscita puo' tagliarla («| head»): la prova scrive i file del rapporto, ed esce senza errore anche se il tubo
# e' chiuso quando stampa. Il figlio aspetta che il tubo dell'uscita sia gia' chiuso, e solo allora scrive
GUIDA_TUBO = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
sys.stdin.read()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P.scrivi([])
"""
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    figlio = subprocess.Popen([sys.executable, "-I", "-B", "-c", GUIDA_TUBO, str(QUI)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    figlio.stdout.close()
    figlio.stdin.close()
    errore = figlio.stderr.read().decode("utf-8", "replace")
    figlio.wait()
    figlio.stderr.close()
    scritti = sorted(f.suffix for f in (Path(t) / "_controllo").glob("prova-errori-*"))
esito("con l'uscita tagliata la prova scrive il rapporto ed esce senza errore",
      figlio.returncode == 0 and not errore.strip() and scritti == [".json", ".md"],
      f"uscita {figlio.returncode}, file {scritti}, errore {errore[-400:]!r}")

# la parola saltata davanti a una virgola o a un punto non lascia lo spazio prima del segno: «given in Eq. (5)» diventa
# «given in. (5)», non «given in . (5)», che la regola fissa dello spazio correggerebbe senza rimettere la parola, e la
# correzione si conterebbe sbagliata per un errore scritto dalla prova
GUIDA_SALTATA = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
T = "given in Eq. (5) now, see Fig, and the rest"
fatti = [P.parola_saltata(random.Random(s), T, "testo") for s in range(80)]
print(json.dumps({"spazio": sorted({r[0] for r in fatti if r and (" ." in r[0] or " ," in r[0])}),
                  "eq": "given in. (5) now, see Fig, and the rest" in {r[0] for r in fatti if r},
                  "fig": "given in Eq. (5) now, see, and the rest" in {r[0] for r in fatti if r},
                  "in": "given Eq. (5) now, see Fig, and the rest" in {r[0] for r in fatti if r}}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SALTATA, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("«parola saltata» davanti a una virgola o a un punto non lascia uno spazio prima del segno, e altrove lo lascia",
      visto == {"spazio": [], "eq": True, "fig": True, "in": True}, str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# i quattro tipi nuovi lavorano dove devono: la virgola spostata e le parole attaccate mai in una formula, la virgola
# mai in un blocco di formula o di tabella, la greca anche come comando LaTeX
GUIDA_NUOVI = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
def tutti(f, t, tipo="testo"):
    return sorted({r[0] for r in (f(random.Random(s), t, tipo) for s in range(60)) if r})
print(json.dumps({
    "virgola": tutti(P.virgola_spostata, "a high, then go"),
    "virgola_formula": tutti(P.virgola_spostata, "vale $a, b c$ qui"),
    "virgola_blocchi": [tutti(P.virgola_spostata, "a high, then go", t) for t in ("formula", "tabella")],
    "attaccate": tutti(P.parole_attaccate, "ab cd $e f$"),
    "attaccate_formula": tutti(P.parole_attaccate, "ab cd", "formula"),
    "greca": tutti(P.greca_latina, "x \\alpha y ν \\alphabet"),
    "punto": tutti(P.punto_alto, "a·b c⋅d")}, ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", GUIDA_NUOVI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("i quattro tipi nuovi: la virgola spostata avanti o indietro e mai in una formula, le parole attaccate fuori dalle "
      "formule, la greca come carattere e come comando, il punto alto nei due versi",
      bool(visto) and visto["virgola"] == ["a high then, go", "a, high then go"] and visto["virgola_formula"] == []
      and visto["virgola_blocchi"] == [[], []] and visto["attaccate"] == ["abcd $e f$"] and visto["attaccate_formula"] == []
      and visto["greca"] == ["x \\alpha y v \\alphabet", "x a y ν \\alphabet"] and visto["punto"] == ["a·b c·d", "a⋅b c⋅d"],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# il criterio «sulla strada» per una correzione della regola, e l'intervallo di Clopper-Pearson
GUIDA_STRADA = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
casi = [P.sulla_strada("high Then", "high. Then", "high. Then"),
        P.sulla_strada("aXYc", "aYc", "abc"),
        P.sulla_strada("aXYc", "aZYc", "abc"),
        P.sulla_strada("given in . (5)", "given in. (5)", "given in Eq. (5)"),
        P.sulla_strada("given in. (5)", "given in. (5)", "given in Eq. (5)"),
        P.distanza("kitten", "sitting")]
print(json.dumps({"casi": casi, "zero": P.intervallo(0, 30), "tutti": P.intervallo(30, 30), "vuoto": P.intervallo(0, 0),
                  "cinque": P.intervallo(5, 20), "cento": P.intervallo(0, 100)}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_STRADA, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("una correzione della regola e' giusta se sta sulla strada verso l'originale: anche a meta', mai con un errore "
      "nuovo; «given in . (5)» corretto in «given in. (5)» non lo e', perche' toglie lo spazio che l'originale porta",
      bool(visto) and visto["casi"] == [True, True, False, False, True, 3], str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])
esito("l'intervallo di Clopper-Pearson: 0 su 30 da' un limite alto di 0,1157, 0 su 100 di 0,036, e i casi ai bordi",
      bool(visto) and visto["zero"][0] == 0 and abs(visto["zero"][1] - 0.1157) < 1e-4 and abs(visto["cento"][1] - 0.0362) < 1e-4
      and visto["tutti"][1] == 1 and abs(visto["tutti"][0] - (1 - 0.1157)) < 1e-4 and visto["vuoto"] == [0, 1]
      and abs(visto["cinque"][0] - 0.0866) < 1e-4 and abs(visto["cinque"][1] - 0.4910) < 1e-4,
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# la classificazione di una voce: preso, rimesso dalla regola, passato per buono; un punto che c'era gia' nel giro senza
# errore non conta, e uno nuovo fuori dal tratto cambiato nemmeno
GUIDA_CLASSE = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
O = "Vale $x$, poi segue la fine."
E = "Vale $x$ poi segue la fine."
R = P.ORIGINE_REGOLA
i = E.index("$x$")
def pt(md, posto=None, prop=None, tipo="punteggiatura"):
    return {"tipo": tipo, "pagina": 1, "pdf": "a", "md": md, "nota": "", "blocco_md": 0, "proposta": prop,
            **({"posto_md": posto} if posto else {})}
giusta = {"prima": "$x$ poi", "dopo": "$x$, poi", "origine": R}
sbagliata = {"prima": "$x$ poi", "dopo": "$x$; poi", "origine": R}
c = lambda con, senza=(): P.classifica("v", list(con), list(senza), E, O)
casi = {
    "preso": c([pt("$x$ poi")]),
    "gia": c([pt("$x$ poi")], [pt("$x$ poi")]),
    "fuori": c([pt("la fine")]),
    "senza_posto": c([pt("non c'e'")]),
    "rimesso": c([pt("$x$ poi", [i, i + 7], giusta)]),
    "regola_sbagliata": c([pt("$x$ poi", [i, i + 7], sbagliata)]),
    "preso_con_sbagliata": c([pt("$x$ poi", [i, i + 7], sbagliata), pt("$x$ poi", tipo="altro")]),
    "posto_storto": c([pt("$x$ poi", [i + 1, i + 8], giusta)]),
    "nessuno": c([]),
}
print(json.dumps({k: [v["esito"], v["nuovi"], v["fuori"], [x["giusta"] for x in v["correzioni"]]] for k, v in casi.items()}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CLASSE, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("la classificazione di una voce: presa, rimessa dalla regola, passata per buona; il punto del giro senza errore "
      "e quello fuori dal tratto non la prendono, e la correzione sbagliata della regola si conta anche in una presa",
      visto == {"preso": ["preso", 1, 0, []], "gia": ["passato per buono", 0, 0, []],
                "fuori": ["passato per buono", 1, 1, []], "senza_posto": ["passato per buono", 1, 1, []],
                "rimesso": ["rimesso dalla regola", 1, 0, [True]],
                "regola_sbagliata": ["passato per buono", 1, 0, [False]],
                "preso_con_sbagliata": ["preso", 2, 0, [False]],
                "posto_storto": ["passato per buono", 1, 0, [False]], "nessuno": ["passato per buono", 0, 0, []]},
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

# genera() non dipende dai punti che la verifica apre, ogni tipo ha il suo seme, e un tipo gia' presente non si rigenera;
# rifai() fa il giro senza errore una volta per blocco (che un punto di quel giro non conti lo prova la classificazione,
# qui sopra), e una voce il cui blocco e' cambiato e' non applicabile
GUIDA_INSIEME = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
TESTI = ["Il rate alto, poi ν e a·b. Il valore e' 12,5 kg; poi cresce di 3, e segue hot-wire. Una frase. Due frasi.",
         "Vale $x$, poi segue la fine, con -3 e $y^{2}$ e Δ.", "Una riga sola, con altre parole qui."]
class Finta:
    def __init__(self, punti_sempre):
        self.md = list(TESTI)
        self.elementi = [{"tipo": "testo"} for _ in TESTI]
        self.gruppi = [{"md": [k], "zone": []} for k in range(len(TESTI))]
        self.riga = [1, 3, 5]
        self.punti, self.sempre, self.giri = [], punti_sempre, []
        self.letto = list(TESTI)
    def prepara(self):
        pass
    def esegui(self, solo_blocchi=None):
        for k in solo_blocchi or range(len(self.md)):
            self.giri.append(k)
            if self.sempre:
                self.punti.append({"tipo": "c", "pagina": 1, "pdf": "q", "md": self.md[k], "nota": "", "blocco_md": k})
    def correzioni_applicate(self):
        return []
a = P.genera(Finta(False), "doc", None, 3)
b = P.genera(Finta(True), "doc", None, 3)
senza_greca = P.genera(Finta(False), "doc", None, 3, {"greca diventata latina"})
v = Finta(True)
cache = {}
voce = next(x for x in a if x["blocco"] == 1)
esiti = [P.rifai(v, x, list(TESTI), cache) for x in a if x["blocco"] == 1]
storta = dict(voce, blocco_sha256="0" * 64)
print(json.dumps({"uguali": a == b, "per_tipo": max(sum(1 for x in a if x["tipo"] == t) for t in P.TIPI) <= 3,
                  "senza_greca": senza_greca == [x for x in a if x["tipo"] != "greca diventata latina"],
                  "greca": any(x["tipo"] == "greca diventata latina" for x in a),
                  "ids": len({x["id"] for x in a}) == len(a),
                  "esiti": sorted({e["esito"] for e in esiti}), "giri_senza": v.giri.count(1) - len(esiti),
                  "storta": P.rifai(v, storta, list(TESTI))["esito"], "md": v.md == TESTI}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_INSIEME, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("l'insieme fisso non dipende dai punti che la verifica apre, ogni tipo ha il suo seme, e le voci hanno un id solo",
      bool(visto) and visto["uguali"] and visto["per_tipo"] and visto["senza_greca"] and visto["greca"] and visto["ids"],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])
esito("rifai() fa il giro senza errore una volta per blocco, prende l'errore con un punto nuovo che lo copre, da' non "
      "applicabile una voce il cui blocco e' cambiato, e lascia il .md com'era",
      bool(visto) and visto["giri_senza"] == 1 and visto["storta"] == "non applicabile" and visto["md"]
      and "preso" in visto["esiti"], str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

# il rapporto della forma per esplorare porta il tasso dei non trovati con l'intervallo
GUIDA_TASSO = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
from pathlib import Path
import io, contextlib
e = {"provati": 30, "trovati": 30, "mancati": []}
with contextlib.redirect_stdout(io.StringIO()):
    P.scrivi([{"documento": "d", "file": "x.md", "blocchi_liberi": 3, "esito": {"cifra cambiata": e}}])
md = next(Path(P.CARTELLA_ESITI).glob("prova-errori-*.md")).read_text(encoding="utf-8")
print(json.dumps({"riga": "| cifra cambiata | 30 | 30 | 100% | 0.0% (0.0–11.6%) |" in md}))
"""
with tempfile.TemporaryDirectory() as t:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=t)
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TASSO, str(QUI)], capture_output=True, env=env)
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("il rapporto porta il tasso dei non trovati con l'intervallo al 95%", visto == {"riga": True},
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-400:])

# rifai() ritrova il blocco per impronta quando un blocco nuovo lo sposta; i rami delle tabelle di genera() e rifai();
# il refuso della «l», che la regola chiude senza cambiare il testo; due correzioni della regola che si sovrappongono
GUIDA_RAMI = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
H = "<table><tr><td>12</td><td>35</td></tr><tr><td>ab</td><td>cd</td></tr></table>"
P.verifica.pdf2md = types.SimpleNamespace(tabella_md=lambda h: h)
class Finta:
    def __init__(self, md, tipi):
        self.md = list(md)
        self.elementi = [{"tipo": t} for t in tipi]
        self.gruppi = [{"md": [k], "zone": [(0, k, None)]} for k in range(len(md))]
        self.riga = list(range(1, len(md) + 1))
        self.foglie_pg = {0: {(k, None): {"blocco": {"content": H}} for k in range(len(md))}}
        self.punti, self.letto = [], list(md)
    def prepara(self):
        pass
    def correzioni_applicate(self):
        return []
    def esegui(self, solo_blocchi=None):
        for k in solo_blocchi or range(len(self.md)):
            if self.md[k] != self.letto[k]:
                self.punti.append({"tipo": "t", "pagina": 1, "pdf": "x", "md": self.md[k], "nota": "", "blocco_md": k})
TESTO = "Il valore misurato e' 12,5 kg, poi alto, segue la fine. Una frase. Due frasi. Tre frasi."
v = Finta([TESTO, H], ["testo", "tabella"])
voci = P.genera(v, "doc", None, 3)
tab = [x for x in voci if "zona" in x]
cache = {}
esiti_tab = [P.rifai(v, x, list(v.md), cache)["esito"] for x in tab]
v.foglie_pg[0][(1, None)]["blocco"]["content"] = H.replace("12", "13")
cambiata = P.rifai(v, tab[0], list(v.md), {})
v.foglie_pg[0][(1, None)]["blocco"]["content"] = H
# un blocco nuovo in testa: la voce del testo si ritrova al posto 1
voce = next(x for x in voci if x["blocco"] == 0)
v2 = Finta(["Un blocco nuovo.", TESTO, H], ["testo", "testo", "tabella"])
spostata = P.rifai(v2, voce, list(v2.md), {})
sparita = P.rifai(v2, dict(voce, blocco_sha256="0" * 64), list(v2.md), {})
# il refuso della l e le correzioni sovrapposte
O, E = "Vale 101 e poi segue.", "Vale 1O1 e poi segue."
R = P.ORIGINE_REGOLA
def pt(posto, prop=None, tipo="t"):
    return {"tipo": tipo, "pagina": 1, "pdf": "a", "md": E[posto[0]:posto[1]], "nota": "", "blocco_md": 0,
            "proposta": prop, "posto_md": posto}
refuso = P.classifica("r", [pt([5, 8], tipo=P.REFUSO_L)], [], E, O)
una = P.classifica("u", [pt([5, 8], {"prima": "1O1", "dopo": "101", "origine": R})], [], E, O)
sovrapposte = P.classifica("s", [pt([5, 8], {"prima": "1O1", "dopo": "101", "origine": R}),
                                 pt([6, 10], {"prima": "O1 e", "dopo": "01 e", "origine": R})], [], E, O)
print(json.dumps({"tab": len(tab), "zona": all(x.get("html_sha256") and x.get("zona") for x in tab),
                  "esiti_tab": sorted(set(esiti_tab)), "cambiata": cambiata, "spostata": [spostata["esito"],
                  spostata.get("blocco_oggi")], "sparita": sparita["esito"], "refuso_l": P.REFUSO_L is not None,
                  "refuso": refuso["esito"], "una": una["esito"], "sovrapposte": sovrapposte["esito"],
                  "sovrapposte_giuste": [c["giusta"] for c in sovrapposte["correzioni"]]}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RAMI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("gli errori della tabella: genera() li scrive sull'HTML della lettura, con la zona e l'impronta, e rifai() li "
      "rifa'; una lettura cambiata li rende non applicabili",
      bool(visto) and visto["tab"] > 0 and visto["zona"] and visto["esiti_tab"] == ["preso"]
      and visto["cambiata"]["esito"] == "non applicabile" and "tabella" in visto["cambiata"]["perche"],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])
esito("rifai() ritrova per impronta un blocco spostato da un blocco nuovo, e non applica una voce il cui blocco non "
      "c'e' piu'", bool(visto) and visto["spostata"] == ["preso", 1] and visto["sparita"] == "non applicabile",
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])
esito("il refuso della «l» chiuso dalla regola senza cambiare il testo e' passato per buono; due correzioni della "
      "regola che si sovrappongono non rimettono il blocco, anche se ognuna e' giusta",
      bool(visto) and visto["refuso_l"] and visto["refuso"] == "passato per buono" and visto["una"] == "rimesso dalla regola"
      and visto["sovrapposte"] == "passato per buono" and visto["sovrapposte_giuste"] == [True, True],
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

# una proposta della tabella dei simboli con le righe confermate entra nel .md da sola, come una della regola: la sua
# correzione si giudica, e se e' sbagliata la voce passa per buona; senza la conferma va alla persona, ed e' presa
GUIDA_SIMBOLI = GUIDA.split("import prova_errori as P")[0] + "import prova_errori as P" + chr(10) + r"""
E, O = "la massa vale 5 kq", "la massa vale 5 kg"
def pt(dopo):
    return {"tipo": "carattere", "pagina": 1, "pdf": "g", "md": "kq", "nota": "", "blocco_md": 0, "posto_md": [16, 18],
            "proposta": {"prima": "kq", "dopo": dopo, "origine": "simboli", "righe_simboli": ["s1"]}}
sbagliata = P.classifica("a", [pt("kx")], [], E, O, {"s1"})
giusta = P.classifica("b", [pt("kg")], [], E, O, {"s1"})
non_confermata = P.classifica("c", [pt("kx")], [], E, O, set())
class V:
    suffisso = ""
    righe_simboli = {1: {"font": "F", "codice": "1", "vale": "g", "conferma": "si", "stato": "proposta"},
                     2: {"font": "F", "codice": "2", "vale": "h", "conferma": "", "stato": "proposta"}}
print(json.dumps({"sbagliata": [sbagliata["esito"], [c["giusta"] for c in sbagliata["correzioni"]]],
                  "giusta": [giusta["esito"], [c["giusta"] for c in giusta["correzioni"]]],
                  "non_confermata": [non_confermata["esito"], non_confermata["correzioni"]],
                  "confermate": sorted(P.simboli_confermati(V()))}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("una correzione della tabella dei simboli con le righe confermate si giudica come una della regola: sbagliata, "
      "la voce passa per buona; giusta, e' rimessa; senza la conferma la voce e' presa e non c'e' correzione",
      visto == {"sbagliata": ["passato per buono", [False]], "giusta": ["rimesso dalla regola", [True]],
                "non_confermata": ["preso", []], "confermate": ["F 1"]},
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

print(f"PROVE DI PROVA_ERRORI: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if ESITI and all(ESITI) else 1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di candidati.py: che cosa e' un candidato e che cosa no, la pagina, la frase da cercare, il .md che non cambia.

Perche' esiste. candidati.py da' all'assistente le sole righe da confrontare con il PDF: un candidato perso e' un
errore che nessuno guarda, e un candidato in piu' dentro una formula, una tabella, un numero o un indirizzo e' tempo
tolto a quelli veri. Ogni prova scrive un .md in una cartella temporanea, lancia candidati.py nel suo processo, legge
il file dei candidati che scrive in _raw e confronta i candidati - tipo, pagina, frase da cercare, il punto - con
l'atteso; e controlla che il .md resti identico, byte per byte, e che il programma non scriva altro.

Per ogni tipo un caso che trova e casi che non deve trovare: dentro una formula in linea, in una formula a parte, in
una tabella, in un codice, in un indirizzo e nell'indirizzo di un collegamento; il numero decimale e l'ellissi per lo
spazio prima del punto; il pronome, la sigla e l'iniziale per la virgola seguita da maiuscola; la didascalia per
etichetta, dopo una figura o un ritaglio e prima di una tabella, il grassetto e due corsivi per il paragrafo in
corsivo. E lo spazio dopo una formula, che sta a parte; la pagina del segno che precede il paragrafo; la formula a
parole nel paragrafo da leggere.

Uso:  python -I prova_candidati.py        esce con 1 se una prova non passa
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []


def lancia(md: str) -> tuple[int, str, list[dict], str, bool, list[str]]:
    """Scrive il .md, lancia candidati.py, e da' il codice d'uscita, la stampa, i candidati letti dal file, il file,
    se il .md e' rimasto identico, e i file della cartella dopo il lancio."""
    with tempfile.TemporaryDirectory() as t:
        cart = Path(t)
        f = cart / "01-prova.md"
        f.write_bytes(md.encode("utf-8"))
        prima = f.read_bytes()
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env["PYTHONIOENCODING"] = "utf-8"
        r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "candidati.py"), str(f)], capture_output=True, env=env)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        uscita = cart / "_raw" / "candidati-01-prova.md"
        testo = uscita.read_text(encoding="utf-8") if uscita.exists() else ""
        uguale = f.read_bytes() == prima
        file = sorted(str(p.relative_to(cart)).replace("\\", "/") for p in cart.rglob("*") if p.is_file())
    return r.returncode, out, leggi(testo), testo, uguale, file


TIPI = {"Spazio prima di una virgola o di un punto": "spazio",
        "Spazio prima di una virgola o di un punto, subito dopo una formula": "spazio_dopo_formula",
        "Virgola seguita da una maiuscola": "virgola_maiuscola",
        "Paragrafo tutto in corsivo": "corsivo"}


def leggi(testo: str) -> list[dict]:
    """I candidati del file, come candidati.py li scrive: il tipo dal titolo della parte, la pagina dal titolo della
    voce, il punto e la frase dalle loro righe."""
    out, tipo = [], None
    for riga in testo.splitlines():
        m = re.match(r"## \d+\. (.+) \(\d+\)$", riga)
        if m:
            tipo = TIPI[m.group(1)]
            continue
        m = re.match(r"### \d+\.\d+ — p\. (.+)$", riga)
        if m:
            out.append({"tipo": tipo, "pagina": m.group(1), "punto": None, "cerca": None, "paragrafo": None})
            continue
        m = re.match(r"- \*\*Il punto:\*\* «(.*)»$", riga)
        if m:
            out[-1]["punto"] = m.group(1)
        m = re.match(r"- \*\*Da cercare nel PDF:\*\* «(.*)»$", riga)
        if m:
            out[-1]["cerca"] = m.group(1)
        if riga.startswith("> ") and out and out[-1]["paragrafo"] is None:
            out[-1]["paragrafo"] = riga[2:]
    return out


def caso(nome, md, attesi, controlla=None):
    """attesi: la lista dei candidati, (tipo, pagina, frase da cercare), nell'ordine del file dei candidati;
    controlla, se c'e', guarda i candidati e il file e dice se va."""
    codice, out, trovati, testo, uguale, file = lancia(md)
    visti = [(c["tipo"], c["pagina"], c["cerca"]) for c in trovati]
    bene = (codice == 0 and uguale and visti == attesi and "CANDIDATI - " in out
            and file == ["01-prova.md", "_raw/candidati-01-prova.md"]
            and (controlla is None or controlla(trovati, testo, out)))
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print(f"      uscita {codice}; .md uguale: {uguale}; file: {file}\n      visti {visti}\n      attesi {attesi}"
              f"\n      {out.strip()[-600:]}")


P = "<!-- p. 3 -->\n\n"

# ---- spazio prima di una virgola o di un punto

caso("lo spazio prima di una virgola si trova, con la pagina, il punto segnato e la frase",
     P + "The wall is hot , and the heat flows.\n",
     [("spazio", "3", "The wall is hot")],
     lambda c, t, o: "hot␣," in c[0]["punto"])
caso("lo spazio prima di un punto si trova",
     P + "The heat flows to the cold side .\n",
     [("spazio", "3", "heat flows to the cold side")])
caso("lo spazio che non e' quello comune si trova come quello comune, ognuno segnato: sono gli spazi che la "
     "regola fissa toglie",
     P + "The wall is hot\u00a0, here.\n\nThe side is warm\u202f.\n\nThe plate is cold \u2009, now.\n",
     [("spazio", "3", "The wall is hot"), ("spazio", "3", "The side is warm"), ("spazio", "3", "The plate is cold")],
     lambda c, t, o: "hot␣," in c[0]["punto"] and "warm␣." in c[1]["punto"] and "cold␣␣," in c[2]["punto"])
caso("dentro una formula in linea non si trova",
     P + "The sum $a , b . c$ holds.\n", [])
caso("dentro una formula a parte non si trova",
     P + "$$\na , b . c, D\n$$\n", [])
caso("dentro una formula a parte scritta in un paragrafo non si trova",
     P + "Then $$a , b, C$$ holds.\n", [])
caso("in una tabella non si trova",
     P + "| a , b | c . d, E |\n|---|---|\n| 1 , 2 | x |\n", [])
caso("il punto che apre un numero decimale non e' un candidato, e nemmeno il numero 1.62",
     P + "The value .62 is close to 1.62 in the table.\n", [])
caso("l'ellissi, anche spaziata, non e' un candidato",
     P + "And so on ... and so forth . . . until the end.\n", [])
caso("in un codice in linea non si trova",
     P + "Type `a , b` here.\n", [])
caso("in un recinto di codice con una riga vuota dentro non si trova, nemmeno nel pezzo dopo la riga vuota; il "
     "testo dopo il recinto si', alla sua riga",
     P + "```\nx = 1\n\nprint(a , b)\n```\n\nText:\n~~~\ny = 2\n\nprint(c , d)\n~~~\n\nThe wall is hot , here.\n",
     [("spazio", "3", "The wall is hot")],
     lambda c, t, o: "<sub>riga 16 del .md</sub>" in t)
caso("lo spazio subito dopo una formula sta a parte, con le ultime sei parole prima della formula",
     P + "It is often appropriate to use the approximation $c_p(T_{in} - T_{out})$ , as discussed.\n",
     [("spazio_dopo_formula", "3", "often appropriate to use the approximation")],
     lambda c, t, o: "$␣," in c[0]["punto"]
     and "Spazio prima di una virgola o di un punto, subito dopo una formula: 1" in o
     and "Spazio prima di una virgola o di un punto: 0" in o)
caso("nel paragrafo da leggere la formula e' a parole, senza LaTeX grezzo",
     P + "The heat is $c_p(T_{in} - T_{out})$ , as shown.\n",
     [("spazio_dopo_formula", "3", "The heat is")],
     lambda c, t, o: "[pedice in]" in c[0]["paragrafo"] and "_{" not in c[0]["paragrafo"]
     and "_{" not in c[0]["punto"])

caso("lo spazio che la regola fissa lascia non e' un candidato: il punto dopo un numero in testa alla riga",
     P + "12 . Introduction to the method\n", [])
caso("ne' il segno dopo un indirizzo scritto nel testo, della rete o della posta",
     P + "See https://example.org/a , then go on.\n\nWrite to a@b.org , then go on.\n", [])
caso("ne' il segno dopo un segno del Markdown in testa alla riga",
     P + "- . a list\n", [])
caso("ne' il segno attaccato a cio' che lo segue",
     P + "The file .md and the name ,x stay.\n", [])
caso("nello stesso paragrafo lo spazio che la regola toglie resta un candidato",
     P + "12 . Introduction to the method , and more.\n",
     [("spazio", "3", "12 . Introduction to the method")])
caso("dopo una parola, una formula, un codice e un collegamento lo spazio e' un candidato; dopo un indirizzo no",
     P + "A wall , see https://example.org/a , or $x$ . Then `c` , and [a link](https://example.org/b) , end .\n",
     [("spazio", "3", "A wall"), ("spazio", "3", "and a link , end"), ("spazio", "3", "and a link"),
      ("spazio", "3", "and a link , end"), ("spazio_dopo_formula", "3", "or")])

# ---- virgola seguita da maiuscola

caso("la virgola seguita da maiuscola si trova, con la frase prima della virgola",
     P + "The surface is hot, The heat flows outward.\n",
     [("virgola_maiuscola", "3", "The surface is hot")])
caso("la frase porta la punteggiatura fra le parole, come il PDF",
     P + "The heat flows. As shown by Bergman, Lavine and others.\n",
     [("virgola_maiuscola", "3", "heat flows. As shown by Bergman")])
caso("dentro una formula non si trova",
     P + "The pair $a, B$ is given.\n", [])
caso("il pronome, la sigla e l'iniziale puntata non sono candidati",
     P + "As I said, I think the values, SI units and NASA data, come from Bergman, T. L. and others.\n", [])
caso("in un indirizzo e nell'indirizzo di un collegamento non si trova",
     P + "See https://www.example.org/a,B and the [page](http://example.org/b,C) now.\n", [])
caso("in una tabella non si trova",
     P + "| a, B | c, D |\n|---|---|\n", [])
caso("nell'indirizzo relativo di un collegamento non si trova, nel suo testo si', e la frase lo legge di seguito",
     P + "See the [figure, Here](figures/b,C.png) now.\n", [("virgola_maiuscola", "3", "See the figure")])

# ---- paragrafo tutto in corsivo

caso("il paragrafo tutto in corsivo si trova, anche con una formula che porta un asterisco",
     P + "*If the pump efficiency is $\\eta = 0.93$ and $a^*$ is known, what is the rate?*\n",
     [("corsivo", "3", "If the pump efficiency is")])
caso("la didascalia con l'etichetta di una figura o di una tabella non e' un candidato",
     P + "*Figure 1.1 The wall.*\n\n*Table 1.2 Values.*\n", [])
caso("la didascalia dopo una figura e la nota dopo un ritaglio non sono candidati, anche senza etichetta",
     P + "![Figure 1.3](figures/a.png)\n\n*The cooling of a hot plate.*\n\n*Adapted from the source.*\n\n"
     "[(1.2): crop](formulas/b.png)\n\n*A note under the crop.*\n", [])
caso("la didascalia prima di una tabella non e' un candidato",
     P + "*Thermal properties at room temperature.*\n\n| a | b |\n|---|---|\n", [])
caso("il corsivo prima di una figura e' un candidato",
     P + "Some text here.\n\n*If the plate is cooled, what is the rate?*\n\n![Figure 1.4](figures/c.png)\n",
     [("corsivo", "3", "If the plate is cooled, what")])
caso("il grassetto, due corsivi di seguito e il corsivo con il trattino basso solo a un capo non sono candidati",
     P + "**A bold paragraph.**\n\n*One* and *two*\n\n_Half the paragraph.\n", [])
caso("il corsivo con il trattino basso si trova",
     P + "_A whole paragraph in italics._\n", [("corsivo", "3", "A whole paragraph in italics")])

# ---- la pagina e l'uscita

caso("la pagina e' quella del segno che precede il paragrafo; prima di ogni segno e' «?»",
     "Before any page , here.\n\n<!-- p. 7 -->\n\n## 1.2 A title\n\nFirst page text , here.\n\n<!-- p. 8 -->\n\n"
     "Second page text , there.\n",
     [("spazio", "?", "Before any page"), ("spazio", "7", "First page text"), ("spazio", "8", "Second page text")])
caso("senza candidati il file c'e' lo stesso, con i conti a zero",
     P + "A clean paragraph, with commas and a $x , y$ formula.\n", [],
     lambda c, t, o: "| Paragrafo tutto in corsivo | 0 |" in t and "CANDIDATI - 0 in" in o)
caso("i conti per tipo si stampano; con meno di tre parole prima del punto la frase e' quella dopo",
     P + "One , two. Hot, The end. *All italic here.*\n\n*An italic paragraph.*\n",
     [("spazio", "3", "two. Hot, The end. All italic"), ("virgola_maiuscola", "3", "One , two. Hot"), ("corsivo", "3", "An italic paragraph")],
     lambda c, t, o: "Spazio prima di una virgola o di un punto: 1" in o
     and "Virgola seguita da una maiuscola: 1" in o and "Paragrafo tutto in corsivo: 1" in o)

caso("un «$» dentro un codice in linea non apre una formula: lo spazio dopo la formula vera sta a parte",
     P + "Type `a $b` and $c$ , d.\n",
     [("spazio_dopo_formula", "3", "and")],
     lambda c, t, o: "$␣," in c[0]["punto"])

with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "01-prova.md"
    f.write_bytes((P + "The wall is hot , here.\n").encode("utf-8"))
    prima = f.read_bytes()
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env["PYTHONIOENCODING"] = "utf-8"
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "candidati.py"), str(f), "--uscita",
                        str(Path(t) / "." / "01-prova.md")], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    bene = r.returncode != 0 and f.read_bytes() == prima and "l'uscita e' il .md stesso" in out
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un'uscita che e' il .md stesso si rifiuta, e il .md resta com'era")
if not bene:
    print(f"      uscita {r.returncode}: {out.strip()[-600:]}")

with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "01-prova.md"
    f.write_bytes((P + "The wall is hot , here.\n").encode("utf-8"))
    (Path(t) / "_raw").mkdir()
    altri = {Path(t) / "index.md": b"# Indice\n\n- 01-prova: verificato\n",
             Path(t) / "02-altra.md": b"Another section.\n",
             Path(t) / "_raw" / "correzioni.json": b'{"correzioni": []}\n'}
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env["PYTHONIOENCODING"] = "utf-8"
    bene = True
    for altro, dentro in altri.items():
        altro.write_bytes(dentro)
        r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "candidati.py"), str(f), "--uscita", str(altro)],
                           capture_output=True, env=env)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        bene = bene and r.returncode != 0 and altro.read_bytes() == dentro and "non e' un file di candidati" in out
    # un file di candidati gia' scritto, e un file che non c'e', si scrivono
    nuovo = Path(t) / "_raw" / "altro-nome.md"
    for _ in range(2):
        r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "candidati.py"), str(f), "--uscita", str(nuovo)],
                           capture_output=True, env=env)
        bene = bene and r.returncode == 0 and nuovo.read_text(encoding="utf-8").startswith("# Candidati del controllo")
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un'uscita che c'e' gia' e non e' un file di candidati - l'indice, un'altra "
      "sezione, il registro - si rifiuta e resta com'era; un file di candidati si riscrive")
if not bene:
    print(f"      uscita {r.returncode}: {out.strip()[-600:]}")

print(f"PROVE DI CANDIDATI: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

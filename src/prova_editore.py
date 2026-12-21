#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di editore.py: a chi si rivolge cerca, e che cosa prende dal testo dell'editore.

Perche' esiste. METODO X2 promette a chi usa che, con le impostazioni di partenza, escano dalla sua
macchina soltanto il DOI verso Crossref e la richiesta del testo all'editore: un archivio che non e'
l'editore, interrogato senza che chi usa lo chieda, rompe la promessa senza che nessuno lo veda. La
prova prepara in una cartella temporanea un documento con il suo DOI, lancia cerca in un processo in
cui la funzione che scarica e' sostituita da una che annota l'indirizzo e risponde 404, e confronta
gli host interrogati con l'atteso. Non esce nulla dalla macchina.
Le ultime prove danno a paragrafi_xml un articolo JATS con una bibliografia: i titoli degli articoli
citati non devono finire fra i paragrafi che si confrontano con il .md, e i ringraziamenti, le
appendici, le note e le sezioni libere del dorso, e le didascalie di floats-group, che il .md porta, si.

Uso:  python -I prova_editore.py        esce con 1 se una prova non passa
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
import json, sys, urllib.parse
sys.path.insert(0, sys.argv[1])
import editore
host = []
def finto(url, intestazioni=None):
    host.append(urllib.parse.urlsplit(url).scheme + "://" + urllib.parse.urlsplit(url).hostname)
    return 404, b"", ""
editore.scarica = finto
sys.argv = ["editore.py", "cerca", sys.argv[2]] + sys.argv[3:]
editore.main()
print(json.dumps(sorted(set(host))))
"""


def caso(nome, opzioni, attesi):
    with tempfile.TemporaryDirectory() as t:
        doc = Path(t) / "doc"
        (doc / "_raw").mkdir(parents=True)
        (doc / "doc.pdf").write_bytes(b"%PDF-1.4\n")
        (doc / "_raw" / "scheda.json").write_text(json.dumps(
            {"doi": "10.9999/prova.1", "crossref": {"titolo": "A study of something"}}), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_CHIAVE_ELSEVIER=str(Path(t) / "chiave.txt"))
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), str(doc / "doc.pdf"), *opzioni],
                           capture_output=True, env=env)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        try:
            visti = json.loads(out.strip().splitlines()[-1])
        except (ValueError, IndexError):
            visti = None
        ricerca = (doc / "_raw" / "editore" / "ricerca.txt")
        detto = ricerca.read_text(encoding="utf-8") if ricerca.exists() else ""
        bene = r.returncode == 0 and visti == attesi and (bool(opzioni) or "--archivi-aperti" in detto)
        ESITI.append(bene)
        print(("ok    " if bene else "FALLITA ") + nome)
        if not bene:
            print(f"      attesi {attesi}\n      visti  {visti}\n      {out.strip()}")


caso("di partenza si chiede solo a Crossref, e ricerca.txt dice come accendere gli archivi", [],
     ["https://api.crossref.org"])
caso("con --archivi-aperti si chiede anche a Europe PMC e ad arXiv, in https", ["--archivi-aperti"],
     ["https://api.crossref.org", "https://export.arxiv.org", "https://www.ebi.ac.uk"])


# Il testo dell'editore: i titoli degli articoli citati in bibliografia non sono paragrafi dell'articolo
JATS = (b'<article><front><article-meta><title-group><article-title>Titolo vero</article-title></title-group>'
        b'<abstract><p>Il riassunto.</p></abstract></article-meta></front>'
        b'<body><sec><title>Introduzione</title><p>Il corpo.</p></sec></body>'
        b'<back><ref-list><ref><element-citation><article-title>Titolo citato</article-title>'
        b'</element-citation></ref></ref-list></back></article>')
r = subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import json, sys; sys.path.insert(0, sys.argv[1]); import editore; "
                    "print(json.dumps(editore.paragrafi_xml(sys.stdin.buffer.read())))", str(QUI)],
                   input=JATS, capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    par = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    par = None
attesi = ["Titolo vero", "Il riassunto.", "Introduzione", "Il corpo."]
bene = par == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "i titoli citati in bibliografia restano fuori dai paragrafi dell'editore")
if not bene:
    print(f"      attesi {attesi}\n      visti  {par}\n      {r.stderr.decode('utf-8', 'replace').strip()[-400:]}")

# Il dorso dell'articolo: ringraziamenti, appendici e note sono testo dell'articolo, che il .md porta;
# lasciati fuori finirebbero «senza riscontro» nel confronto, e qualcuno li guarderebbe per niente
JATS_DORSO = (b'<article><front><article-meta><title-group><article-title>Titolo vero</article-title></title-group>'
              b'</article-meta></front><body><p>Il corpo.</p></body>'
              b'<back><ack><p>Ringraziamenti al finanziatore.</p></ack>'
              b'<app-group><app><title>Appendix A</title><p>Testo dell appendice.</p></app></app-group>'
              b'<fn-group><fn><p>Una nota.</p></fn></fn-group>'
              b'<ref-list><ref><element-citation><article-title>Titolo citato</article-title>'
              b'</element-citation></ref></ref-list></back></article>')
r = subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import json, sys; sys.path.insert(0, sys.argv[1]); import editore; "
                    "print(json.dumps(editore.paragrafi_xml(sys.stdin.buffer.read())))", str(QUI)],
                   input=JATS_DORSO, capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    par = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    par = None
attesi = ["Titolo vero", "Il corpo.", "Ringraziamenti al finanziatore.", "Appendix A", "Testo dell appendice.",
          "Una nota."]
bene = par == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "ringraziamenti, appendici e note del dorso sono paragrafi dell'editore, la bibliografia no")
if not bene:
    print(f"      attesi {attesi}\n      visti  {par}\n      {r.stderr.decode('utf-8', 'replace').strip()[-400:]}")

# Le sezioni libere del dorso e le didascalie di floats-group sono testo dell'articolo, che il .md porta
JATS_SEZIONI = (b'<article><front><article-meta><title-group><article-title>T</article-title></title-group>'
                b'</article-meta></front><body><p>Corpo.</p></body>'
                b'<back><sec><title>Data availability</title><p>Dati su richiesta.</p></sec><ack><p>Grazie.</p></ack>'
                b'<ref-list><ref><element-citation><article-title>Citato</article-title></element-citation></ref></ref-list>'
                b'</back><floats-group><fig><caption><p>Figura uno.</p></caption></fig></floats-group></article>')
r = subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import json, sys; sys.path.insert(0, sys.argv[1]); import editore; "
                    "print(json.dumps(editore.paragrafi_xml(sys.stdin.buffer.read())))", str(QUI)],
                   input=JATS_SEZIONI, capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    par = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    par = None
attesi = ["T", "Corpo.", "Data availability", "Dati su richiesta.", "Grazie.", "Figura uno."]
bene = par == attesi
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "le sezioni libere del dorso e le didascalie di floats-group sono paragrafi dell'editore")
if not bene:
    print(f"      attesi {attesi}" + chr(10) + f"      visti  {par}" + chr(10)
          + "      " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Il testo completo di Elsevier: le didascalie stanno in ce:floats, e sono paragrafi dell'editore
ELSEVIER = (b'<doc xmlns:ce="http://www.elsevier.com/xml/common/dtd" xmlns:ja="http://www.elsevier.com/xml/ja/dtd">'
            b'<ja:body><ce:para>Corpo.</ce:para></ja:body><ce:floats><ce:figure><ce:caption>'
            b'<ce:simple-para>Didascalia.</ce:simple-para></ce:caption></ce:figure></ce:floats></doc>')
r = subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import json, sys; sys.path.insert(0, sys.argv[1]); import editore; "
                    "print(json.dumps(editore.paragrafi_xml(sys.stdin.buffer.read())))", str(QUI)],
                   input=ELSEVIER, capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    par = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    par = None
bene = par == ["Corpo.", "Didascalia."]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "le didascalie di ce:floats, nel testo di Elsevier, sono paragrafi dell'editore")
if not bene:
    print("      visti " + str(par) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# Un testo dell'editore che non si legge non ferma cerca: ricerca.txt si scrive lo stesso
GUIDA_ROTTO = r'''
import json, sys, urllib.parse
sys.path.insert(0, sys.argv[1])
import editore
def finto(url, intestazioni=None):
    if "crossref" in url and "works" in url and "rotto" not in url:
        return 200, json.dumps({"message": {"link": [{"URL": "https://editore.example/rotto.xml",
                                                      "content-type": "text/xml"}]}}).encode(), "application/json"
    return 200, b"<article><body><p>non chiuso</body></article>", "text/xml"
editore.scarica = finto
sys.argv = ["editore.py", "cerca", sys.argv[2]]
editore.main()
'''
with tempfile.TemporaryDirectory() as t:
    doc = Path(t) / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "_raw" / "scheda.json").write_text(json.dumps({"doi": "10.9999/prova.1", "crossref": {"titolo": "T"}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_CHIAVE_ELSEVIER=str(Path(t) / "chiave.txt"))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ROTTO, str(QUI), str(doc / "doc.pdf")], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    ricerca = doc / "_raw" / "editore" / "ricerca.txt"
    bene = (r.returncode == 0 and ricerca.exists() and "il testo scaricato non si legge" in ricerca.read_text(encoding="utf-8")
            and "Traceback" not in out)
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "un testo dell'editore che non si legge non ferma cerca, e ricerca.txt lo dice")
    if not bene:
        print("      uscita " + str(r.returncode) + "; " + out.strip()[-500:])

# Il sorgente di arXiv: una risposta che non e' LaTeX (un PDF) o un gzip troncato non entrano come testo, e si dice
GUIDA_LATEX = r'''
import gzip, json, sys
sys.path.insert(0, sys.argv[1])
import editore
esiti = []
for dati in (b"%PDF-1.4 1 0 obj << /Type /Catalog >> endobj", gzip.compress(b"x" * 400)[:20]):
    try:
        editore.paragrafi_latex(dati)
        esiti.append("letto")
    except ValueError as e:
        esiti.append("non e' LaTeX" if "non e' un sorgente LaTeX" in str(e) else "altro ValueError: " + str(e))
    except Exception as e:
        esiti.append(type(e).__name__)
print(json.dumps(esiti))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LATEX, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visti = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = None
bene = visti == ["non e' LaTeX", "non e' LaTeX"]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un PDF o un gzip troncato al posto del sorgente LaTeX non entrano come testo")
if not bene:
    print("      " + str(visti) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# Una risposta di Crossref che non e' JSON (un portale di accesso, un proxy) non ferma cerca, e ricerca.txt lo dice
GUIDA_PORTALE = GUIDA_ROTTO.replace('''    if "crossref" in url and "works" in url and "rotto" not in url:''', '''    if "crossref" in url:
        return 200, b"<html><body>Accedi alla rete</body></html>", "text/html"
    if False:''')
with tempfile.TemporaryDirectory() as t:
    doc = Path(t) / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "_raw" / "scheda.json").write_text(json.dumps({"doi": "10.9999/prova.1", "crossref": {"titolo": "T"}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_CHIAVE_ELSEVIER=str(Path(t) / "chiave.txt"))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PORTALE, str(QUI), str(doc / "doc.pdf")], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    ricerca = doc / "_raw" / "editore" / "ricerca.txt"
    bene = r.returncode == 0 and ricerca.exists() and "la risposta non si legge" in ricerca.read_text(encoding="utf-8")
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una risposta di Crossref che non e' JSON non ferma cerca, e ricerca.txt lo dice")
    if not bene:
        print("      uscita " + str(r.returncode) + "; " + out.strip()[-400:])

# Una risposta di Crossref in JSON di un'altra forma (una lista, null) non ferma cerca, e ricerca.txt lo dice
GUIDA_LISTA = GUIDA_PORTALE.replace('b"<html><body>Accedi alla rete</body></html>", "text/html"', 'b"[]", "application/json"')
with tempfile.TemporaryDirectory() as t:
    doc = Path(t) / "doc"
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "_raw" / "scheda.json").write_text(json.dumps({"doi": "10.9999/prova.1", "crossref": {"titolo": "T"}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_CHIAVE_ELSEVIER=str(Path(t) / "chiave.txt"))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LISTA, str(QUI), str(doc / "doc.pdf")], capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    ricerca = doc / "_raw" / "editore" / "ricerca.txt"
    bene = r.returncode == 0 and ricerca.exists() and "la risposta non si legge (AttributeError)" in ricerca.read_text(encoding="utf-8")
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + "una risposta di Crossref che e' una lista JSON non ferma cerca, e ricerca.txt lo dice")
    if not bene:
        print("      uscita " + str(r.returncode) + "; " + out.strip()[-400:])

# Un paragrafo che il .md unisce e l'editore divide in due e' uguale
GUIDA_VICINI = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
righe, conta = editore.confronta("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu",
                                 ["alpha beta gamma delta epsilon zeta", "eta theta iota kappa lambda mu"])
print(json.dumps(conta))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_VICINI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = isinstance(visto, dict) and visto.get("uguali") == 1 and visto.get("diversi") == 0
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un paragrafo che l'editore divide in due si confronta con i due insieme")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# Una risposta XML con i soli dati di autori e rivista non e' il testo dell'editore
GUIDA_DATI = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
dati = b"<full-text-retrieval-response><coredata><title>Titolo dell articolo</title><creator>A. B.</creator></coredata></full-text-retrieval-response>"
try:
    print(json.dumps(editore.paragrafi_xml(dati)))
except ValueError as e:
    print(json.dumps("ValueError: " + str(e)))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DATI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = isinstance(visto, str) and visto.startswith("ValueError: la risposta non porta il testo dell'articolo")
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una risposta con i soli dati di autori e rivista non e' il testo dell'editore")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# Cio' che manca in coda a un paragrafo del .md, e un paragrafo dell'editore che il .md non porta, si vedono
GUIDA_PERSO = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
ed = ["alpha beta gamma delta epsilon zeta eta theta. The pressure drop exceeded the design value by twelve percent in every run.",
      "iota kappa lambda mu nu xi omicron pi rho sigma", "tau upsilon phi chi psi omega one two three four"]
md = "alpha beta gamma delta epsilon zeta eta theta." + chr(10) + chr(10) + "tau upsilon phi chi psi omega one two three four"
righe, conta = editore.confronta(md, ed)
print(json.dumps(conta))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PERSO, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = isinstance(visto, dict) and visto.get("diversi") == 1 and visto.get("dell'editore senza riscontro") == 1
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una frase persa in coda e un paragrafo perso si vedono nel confronto")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# un titolo dell'editore che il .md porta come titolo Markdown non e' un paragrafo perso
GUIDA_TITOLI = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
t1 = "Heat transfer enhancement in microchannel heat sinks with ribs"
t2 = "2 Experimental setup and measurement procedure used here"
p = "alpha beta gamma delta epsilon zeta eta theta iota kappa"
md = "# " + t1 + chr(10) + chr(10) + "## " + t2 + chr(10) + chr(10) + p
righe, conta = editore.confronta(md, [t1, t2, p])
print(json.dumps(conta))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TITOLI, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = isinstance(visto, dict) and visto.get("dell'editore senza riscontro") == 0
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un titolo dell'editore che il .md porta come titolo non e' un paragrafo perso")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# una frase persa in testa a un paragrafo, con il paragrafo prima nel .md, e una parola persa in coda si vedono;
# un articolo annesso (la lettera di decisione) non e' testo dell'editore
GUIDA_TESTA = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
a = "uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici"
b = "Questa frase si perde nel md. alfa beta gamma delta epsilon zeta eta theta iota kappa"
c = "primo secondo terzo quarto quinto sesto settimo ottavo nono decimo percent"
d = "lambda mu nu xi omicron pi rho sigma tau upsilon phi chi psi omega"
md = a + chr(10) + chr(10) + "alfa beta gamma delta epsilon zeta eta theta iota kappa" + chr(10) + chr(10) + c[:-len(" percent")] + chr(10) + chr(10) + d
righe, conta = editore.confronta(md, [a, b, c, d])
x = b"<article><front><article-meta><title-group><article-title>T</article-title></title-group></article-meta></front><body><p>Corpo.</p></body><sub-article><front-stub><title-group><article-title>Decision letter</article-title></title-group></front-stub><body><p>The reviewers ask.</p></body></sub-article></article>"
print(json.dumps([conta["diversi"], editore.paragrafi_xml(x)]))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_TESTA, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [2, ["T", "Corpo."]]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una frase persa in testa e una parola persa in coda si vedono; un articolo annesso resta fuori")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# un paragrafo che il .md divide con una formula a parte, e che l'editore tiene intero con la formula dentro, e' uguale
GUIDA_FORMULA = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
x = b"<article><body><p>The heat flux in the channel is computed as <disp-formula>(1) q = h A Delta T</disp-formula> where h is the convective coefficient of the channel wall</p></body></article>"
ed = editore.paragrafi_xml(x)
md = "The heat flux in the channel is computed as" + chr(10) + chr(10) + "$$q = h A \\Delta T \\tag{1}$$" + chr(10) + chr(10) + "where h is the convective coefficient of the channel wall"
righe, conta = editore.confronta(md, ed)
print(json.dumps([conta["uguali"], conta["diversi"]]))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FORMULA, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [2, 0]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "un paragrafo diviso da una formula a parte e' uguale al paragrafo dell'editore")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# la didascalia di una figura e di una tabella si confronta con la sua etichetta, come il .md la porta
GUIDA_ETICHETTE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
x = (b"<article><body><p>The channel was heated from below with a constant flux of power</p>"
     b"<fig><label>Fig. 1</label><caption><p>Velocity profile in the channel at the outlet section</p></caption></fig>"
     b"<table-wrap><label>Table 2</label><caption><p>Geometric parameters of the tested heat sinks here</p></caption></table-wrap>"
     b"</body></article>")
ed = editore.paragrafi_xml(x)
md = ("The channel was heated from below with a constant flux of power" + chr(10) + chr(10)
      + "*Fig. 1. Velocity profile in the channel at the outlet section*" + chr(10) + chr(10)
      + "*Table 2. Geometric parameters of the tested heat sinks here*")
righe, conta = editore.confronta(md, ed)
print(json.dumps([conta["uguali"], conta["diversi"]]))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_ETICHETTE, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [3, 0]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "le didascalie si confrontano con la loro etichetta, come il .md le porta")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

# una formula in linea in MathML, o con le due forme, e' la parola della stessa formula in LaTeX nel .md; il titolo e
# il paragrafo di una didascalia non si incollano
GUIDA_FORMULE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import editore
M = b'xmlns:mml="http://www.w3.org/1998/Math/MathML"'
x = (b"<article " + M + b"><body>"
     b"<p>The heat flux <inline-formula><mml:math><mml:mfrac><mml:mi>Q</mml:mi><mml:mi>A</mml:mi></mml:mfrac></mml:math>"
     b"</inline-formula> was constant along the whole channel length</p>"
     b"<p>The index <inline-formula><alternatives><tex-math>x_{1}</tex-math><mml:math><mml:msub><mml:mi>x</mml:mi>"
     b"<mml:mn>1</mml:mn></mml:msub></mml:math></alternatives></inline-formula> marks the first section of the test</p>"
     b"<fig><label>Fig. 1</label><caption><title>Velocity profile</title><p>Measured in the channel at the outlet "
     b"section</p></caption></fig>"
     b"</body></article>")
ed = editore.paragrafi_xml(x)
md = ("The heat flux $" + chr(92) + "frac{Q}{A}$ was constant along the whole channel length" + chr(10) + chr(10)
      + "The index $x_{1}$ marks the first section of the test" + chr(10) + chr(10)
      + "*Fig. 1. Velocity profile. Measured in the channel at the outlet section*")
righe, conta = editore.confronta(md, ed)
print(json.dumps([conta["uguali"], conta["diversi"]]))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FORMULE, str(QUI)], capture_output=True,
                   env={k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")})
try:
    visto = json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
bene = visto == [3, 0]
ESITI.append(bene)
print(("ok    " if bene else "FALLITA ") + "una formula in linea e una didascalia con titolo si confrontano come il .md le porta")
if not bene:
    print("      " + str(visto) + " " + r.stderr.decode("utf-8", "replace").strip()[-300:])

print(f"PROVE DI EDITORE: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

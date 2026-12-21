#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di taratura.py: l'estrazione delle chiusure dei giudici, la pagina, gli esiti e il limite.

Perche' esiste. La taratura dice quanto ci si puo' fidare delle chiusure dei giudici, e lo dice da un
campione: se l'estrazione cambiasse da un giro all'altro, o se il campione grande non contenesse il
piccolo, la misura dei due tempi non si sommerebbe; se la taratura scrivesse nelle cartelle dei documenti,
toccherebbe cio' che deve solo guardare. La prova prepara in cartelle temporanee tre documenti finti -
un articolo e un libro con due sezioni - con 330 chiusure dei giudici e tre righe che non lo sono, e
lancia taratura.py. estrai gira con moduli finti al posto di pypdfium2 e del ritaglio di revisione.py,
che qui scrivono un'immagine finta: i segni veri li provano prova_controllo.py e prova_revisione.py. Il
riquadro del ritaglio si prova a parte, con il ritaglio vero di revisione.py su una pagina finta data
carattere per carattere, e con PIL finto.

Le prove: la stessa estrazione da due cartelle uguali; le 150 dentro le 300, sia da capo sia allungando
l'elenco; un seme diverso che da' un'altra estrazione; il testo da rivedere (il dopo di una correzione,
il .md altrimenti) e le righe che non entrano; la pagina intera dove il tratto non si ritrova; niente
scritto fuori da _taratura; il rifacimento dei soli ritagli, con le stesse voci; il ritaglio di una
formula lunga e quello di una frase su due righe, interi e larghi almeno quanto la colonna; il giallo solo
dove e' esatto, sulle lettere del testo che la pagina porta in un posto solo, e la zona del
punto senza segni, non la pagina intera, dove il testo non si ritrova cosi'; un testo che sta due volte,
scelto dalla scatola del punto; il posto esatto dove lo strato non scrive il testo com'e' - un accento staccato,
due posti distinti dai soli segni, una lettera scritta con un'altra e ritrovata con la tabella dei simboli -, con
i trattini che non decidono fra due posti; la tabella dei simboli per sezione, e che arriva alla ricerca del posto
da chi chiede il ritaglio; la frase di un testo con i segni ai capi; una voce «(non presente)» con la meta' della pagina che porta il punto e
la frase che riporta il testo del PDF;
lo spazio fra due parole, quello dello strato di testo e quello che si vede dal vuoto;
il testo mostrato allargato fino alle parole e alle formule intere; il LaTeX che la pagina disegna per le
voci di formula e per un testo che porta formule; la domanda e i tasti della voce «(non presente)»; la pagina con le voci
giuste e senza quelle registrate; i tasti e il clic sul ritaglio della pagina, in node; il testo
mostrato, allargato a parole e formule intere nel blocco del .md, e che passa da estrai, ritagli e registra; la
risposta giudicata sul testo che la sua pagina mostrava, dopo un ritagli con il .md cambiato; registra e stato
con zero errori (il limite circa 3/n) e con un errore (il limite esatto), e le risposte rifiutate.

Uso:  python -I prova_taratura.py        esce con 1 se una prova non passa
"""
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []
CAMPI = ["id", "stato", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota",
         "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
PARTE = "T · taratura dei giudici"

GUIDA = r'''
import sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


class Img:
    size = (1000, 1400)

    def __init__(self, segno=b"pagina intera"):
        self.segno = segno

    def convert(self, *_):
        return self

    def crop(self, riquadro):
        return Img(self.segno)

    def save(self, o):
        Path(o).write_bytes(b"\x89PNG " + self.segno)


class Documento:
    def __init__(self, f):
        self.f = f

    def __len__(self):
        return 5

    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=Img))

    def close(self):
        pass


pdfium = Finto("pypdfium2"); pdfium.PdfDocument = Documento
sys.modules["pypdfium2"] = pdfium; sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import verifica
# la pagina come la legge verifica.Pagina: due caratteri, ai bordi della colonna di testo
verifica.Pagina = lambda doc, p: types.SimpleNamespace(ch=["a", "b"], x0=[0.1, 0.8], x1=[0.11, 0.9], cy=[0.5, 0.5],
                                                       alt=[0.01, 0.01])
import revisione


def ritaglia(doc, pagine, r, out, largo=False, scatola=None, un_posto=False):
    import os
    if os.environ.get("SCATOLE_FINTE"):
        with open(os.environ["SCATOLE_FINTE"], "a", encoding="utf-8") as h:
            h.write(f"{r.get('pdf') or ''}|{'scatola' if scatola else ''}\n")
    if "NONTROVA" in (r.get("md") or "") + (r.get("dopo") or ""):
        return None
    # il ritaglio finto rende la pagina e la taglia come quello vero, e sull'immagine dice se ha ricevuto la scatola
    # del punto
    img = doc[int(r["pagina"]) - 1].render(scale=3).to_pil().convert("RGB")
    img.segno = b"segnato" + (b" nella scatola" if scatola else b"")
    img.crop((300, 500, 600, 560)).save(out)
    return "sul punto"


revisione.ritaglia = ritaglia
import taratura
sys.argv = ["taratura.py"] + sys.argv[2:]
taratura.main()
'''

# Il ritaglio vero di una voce, con revisione.ritaglia e controllo.segno_del_punto veri, su una pagina finta data
# carattere per carattere, e con PIL e pypdfium2 finti, cosi' la prova gira anche dove mancano: si guarda il riquadro
# che taratura taglia alla fine
GUIDA_RITAGLIO = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
tagli, gialli, tagliate, segnate = [], [], [], set()


class Img:
    size = (1000, 1400)

    def convert(self, *_):
        return self

    def crop(self, b):
        tagli.append([int(x) for x in b])
        tagliate.append(id(self))
        return self

    def save(self, o):
        pass

    def paste(self, *a):
        # il giallo entra nella pagina cosi': controllo.segna lo incolla dalla sua maschera
        segnate.add(id(self))

    def load(self):
        return type("Bianco", (), {"__getitem__": lambda s, k: (255, 255, 255)})()


class Disegno:
    def __init__(self, img):
        pass

    def rectangle(self, c, **k):
        gialli.append([int(x) for x in c])

    def line(self, c, **k):
        pass


pil = types.ModuleType("PIL"); disegno = types.ModuleType("PIL.ImageDraw"); disegno.Draw = Disegno; pil.ImageDraw = disegno
pil.Image = types.SimpleNamespace(new=lambda *a, **k: Img()); pil.ImageChops = types.SimpleNamespace(multiply=lambda a, b: a)
sys.modules["PIL"] = pil; sys.modules["PIL.ImageDraw"] = disegno
sys.path.insert(0, str(QUI))
import verifica
dati = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
caratteri, voci, ponte = dati[0], dati[1], (dati[2] if len(dati) > 2 else None)


class Pagina:
    def __init__(self, doc, p):
        self.ch, self.cy, self.x0, self.x1, self.alt = ([c[i] for c in caratteri] for i in range(5))


verifica.Pagina = Pagina


class Doc:
    def __len__(self):
        return 1

    def __getitem__(self, p):
        return types.SimpleNamespace(render=lambda scale: types.SimpleNamespace(to_pil=Img))


import taratura
out = []
# la tabella dei simboli che arriva a posto_esatto, da chiunque parta la richiesta del ritaglio
viste, posto_vero = [], taratura.posto_esatto


def posto_che_annota(pg, testo, zona, simboli=None):
    viste.append(None if simboli is None else sorted([f, c, v] for (f, c), v in simboli.items()))
    return posto_vero(pg, testo, zona, simboli)


taratura.posto_esatto = posto_che_annota
TABELLA = {("FontDiProva", "q"): "q"}
# una voce con «cade» ha un segno del punto che solleva, come un errore di controllo.py: la voce non deve fermarsi
segno_vero = taratura.C.segno_del_punto


def segno_che_cade(*a, **k):
    raise ValueError("max() iterable argument is empty")


for v in voci:
    taratura.C.segno_del_punto = segno_che_cade if v.pop("cade", False) else segno_vero
    tagli.clear(); gialli.clear(); tagliate.clear(); segnate.clear()
    f = taratura.CARTELLA / "ritagli" / (v["codice"] + ".png")
    f.parent.mkdir(parents=True, exist_ok=True)
    avvisi = []
    try:
        viste.clear()
        ritaglio, frase = taratura.un_ritaglio(Doc(), {}, v, f, taratura.CARTELLA / "_segni", {}, avvisi, TABELLA)
    except Exception as e:
        ritaglio, frase = "", f"SOLLEVA {type(e).__name__}: {e}"
    out.append({"ritaglio": ritaglio, "frase": frase, "taglio": tagli[-1] if tagli else None, "gialli": list(gialli),
                "segnato": bool(tagliate) and tagliate[-1] in segnate, "avvisi": avvisi, "simboli": list(viste)})
# una chiusura dei giudici del campione, come la chiede la pagina del controllo: un documento finto con il suo .md, i
# punti di oggi con la scatola, e la riga del registro del punto
if ponte:
    import tempfile
    taratura.C.segno_del_punto = segno_vero
    with tempfile.TemporaryDirectory() as tt:
        cart = Path(tt) / "doc"
        raw = cart / "_raw"
        raw.mkdir(parents=True)
        (cart / "testo.md").write_text(ponte["md"], encoding="utf-8")
        (raw / "verifica.json").write_text(json.dumps({"punti": ponte["punti"]}), encoding="utf-8")
        (raw / "simboli.csv").write_text("font;carattere;codice;vale;stato;conferma;sezioni" + chr(10)
                                         + 'FontDelPonte;s;U+0073;σ;proposta;;["-"]' + chr(10), encoding="utf-8")
        d = types.SimpleNamespace(raw=raw, suf="", md=cart / "testo.md", dir=cart, nome=None)
        tagli.clear(); gialli.clear(); tagliate.clear(); segnate.clear(); viste.clear()
        try:
            fatto = taratura.C.ritaglio_dei_giudici(d, Doc(), {}, ponte["campione"],
                                                    {ponte["riga"]["id"]: ponte["riga"]}, raw / "g.png")
        except Exception as e:
            fatto = (False, f"SOLLEVA {type(e).__name__}: {e}", "")
        out.append({"ritaglio": bool(fatto and fatto[0]), "frase": fatto[1] if fatto else None,
                    "mostra": fatto[2] if fatto else None, "taglio": tagli[-1] if tagli else None,
                    "gialli": list(gialli), "segnato": bool(tagliate) and tagliate[-1] in segnate, "avvisi": [],
                    "simboli": list(viste)})
    # la taratura intera: ritagli() apre il PDF del documento e porta a ogni voce la tabella della sua sezione
    with tempfile.TemporaryDirectory() as tt:
        cart = Path(tt) / "documento"
        (cart / "_raw").mkdir(parents=True)
        (cart / "x.pdf").write_bytes(b"%PDF-1.4")
        (cart / "_raw" / "simboli.csv").write_text("font;carattere;codice;vale;stato;conferma;sezioni" + chr(10)
                                                   + 'FontDiRitagli;s;U+0073;σ;proposta;;["-"]' + chr(10),
                                                   encoding="utf-8")
        sys.modules["pypdfium2"].PdfDocument = lambda *_: Doc()
        buona = next((k for k, o in enumerate(out) if o["simboli"]), 0)
        v = dict(voci[buona], _cart=cart, sezione="", voce="tintera")
        viste.clear()
        avvisi = []
        taratura.ritagli([v], avvisi)
        out.append({"simboli": list(viste), "avvisi": avvisi, "ritaglio": v.get("ritaglio"),
                    "frase": v.get("segno") or ""})
print(json.dumps(out, ensure_ascii=False))
'''
# le voci della pagina, come taratura le compone dalle righe dell'elenco, con pypdfium2 finto: il campo latex
GUIDA_VOCI = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
righe = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
print(json.dumps([taratura.voce_della_pagina(r) for r in righe], ensure_ascii=False))
'''
# il testo mostrato, come taratura lo calcola dai blocchi del .md: per ogni caso (blocchi, riga, tipo, pezzo) il testo
GUIDA_INTERI = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
casi = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
out = []
for blocchi, riga, tipo, pezzo in casi:
    inizi, n = [], 1
    for b in blocchi:
        inizi.append(n)
        n += b.count("\n") + 2
    out.append([taratura.testo_mostrato(blocchi, inizi, {"riga": riga, "tipo": tipo}, pezzo)])
print(json.dumps(out, ensure_ascii=False))
'''
# il testo che la pagina porta nel posto di certi caratteri: per ogni caso (i caratteri della pagina, gli indici del
# punto) il testo, con gli spazi dove vanno
GUIDA_SPAZI = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
casi = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
out = []
for caratteri, ks in casi:
    pg = types.SimpleNamespace(ch=[c[0] for c in caratteri], cy=[c[1] for c in caratteri],
                               x0=[c[2] for c in caratteri], x1=[c[3] for c in caratteri],
                               alt=[c[4] for c in caratteri])
    out.append(taratura.testo_sulla_pagina(pg, ks))
print(json.dumps(out, ensure_ascii=False))
'''
# la frase di un testo con i segni ai capi: per ogni caso (i caratteri della pagina, gli indici del posto, il testo
# cercato) il testo che la pagina porta nel posto allargato ai segni con cui il testo comincia e finisce
GUIDA_CAPI = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
casi = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
out = []
for caratteri, ks, testo in casi:
    pg = types.SimpleNamespace(ch=[c[0] for c in caratteri], cy=[c[1] for c in caratteri],
                               x0=[c[2] for c in caratteri], x1=[c[3] for c in caratteri],
                               alt=[c[4] for c in caratteri])
    out.append(taratura.testo_sulla_pagina(pg, taratura.con_i_segni_ai_capi(pg, ks, testo)))
print(json.dumps(out, ensure_ascii=False))
'''

# il posto esatto di un testo nella pagina: per ogni caso (i caratteri della pagina con il font, il testo, la zona, la
# tabella dei simboli) il testo dei caratteri trovati, o None
GUIDA_POSTO = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
casi = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
out = []
for caratteri, testo, zona, simboli in casi:
    pg = types.SimpleNamespace(ch=[c[0] for c in caratteri], cy=[c[1] for c in caratteri],
                               x0=[c[2] for c in caratteri], x1=[c[3] for c in caratteri],
                               alt=[c[4] for c in caratteri], font=[c[5] for c in caratteri],
                               originale=[c[0] for c in caratteri])
    ks = taratura.posto_esatto(pg, testo, zona, {(f, c): v for f, c, v in simboli} if simboli else None)
    out.append(None if ks is None else [ks[0], ks[-1], "".join(pg.ch[k] for k in ks)])
print(json.dumps(out, ensure_ascii=False))
'''

# la tabella dei simboli di un documento, per sezione: le righe che valgono per ognuna delle sezioni date
GUIDA_SIMBOLI = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
cart = Path(sys.argv[2])
lette = {}
print(json.dumps([sorted(v for v in taratura.simboli_del_documento(cart, sez, lette).values())
                  for sez in sys.argv[3:]] + [sorted(taratura.simboli_del_documento(cart / "vuota", "", {})),
                                              sorted(taratura.simboli_del_documento(cart / "monca", "", {})),
                                              sorted(taratura.simboli_del_documento(cart / "rifiutata", "", {}))],
                 ensure_ascii=False))
'''

# la pagina della taratura in node, con una base dati finta: i nomi dei tasti presi dalla voce, il messaggio che li
# nomina, e il clic che mostra il ritaglio a grandezza vera. GUIDA_PAGINA compone la pagina con due voci, una di testo e
# una «(non presente)»; GIRO_TARATURA la fa girare
GUIDA_PAGINA = r'''
import json, sys, types
from pathlib import Path
QUI = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0


sys.modules["pypdfium2"] = Finto("pypdfium2"); sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, str(QUI))
import taratura
righe = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
voci = [dict(taratura.voce_della_pagina(r), immagine="data:image/png;base64,AAAA") for r in righe]
# in byte, come la scrive taratura.py pagina: su Windows il testo scriverebbe gli a capo come CRLF
Path(sys.argv[3]).write_bytes(taratura.componi(taratura.C.MODELLO_PAGINA.read_text(encoding="utf-8"), voci)
                              .encode("utf-8"))
'''
GIRO_TARATURA = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const js = html.split("<script>\n")[1].split("</script>")[0];
const dati = html.split('<script type="application/json" id="voci">')[1].split("</script>")[0];
const els = {};
function el(id) {
  if (!els[id]) els[id] = {id, hidden: false, disabled: false, className: "", textContent: id === "voci" ? dati : "",
    value: "", attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = v; }, replaceChildren() { this.children = []; },
    append(...c) { this.children.push(...c); }, focus() {}};
  return els[id];
}
global.document = {getElementById: el, title: "", createElement: () => el("__" + Math.random()),
  createTextNode: s => ({text: s})};
global.window = {claude: {use: async n => n === "db" ? {doc: p => ({set: async d => {}}),
  collection: () => ({get: async () => ({docs: []})})} : null}};
eval(js);
const tick = () => new Promise(r => setTimeout(r, 20));
const o = {};
(async () => {
  await tick();
  o.prima = [els.ok.textContent, els.no.textContent, els.ask.textContent];
  o.descrivo = [[els.descrivo.hidden, els["descrivo-dice"].textContent]];
  els.next.onclick(); await tick();
  o.seconda = [els.ok.textContent, els.no.textContent, els.ask.textContent];
  o.descrivo.push([els.descrivo.hidden, els["descrivo-dice"].textContent]);
  els.no.onclick(); els.testo.value = ""; els.save.onclick();
  o.errore = els.err.textContent;
  const img = els.crop.children[0];
  o.vera = [els.crop.attrs["data-vera"], els["crop-hint"].hidden];
  img.onclick(); o.vera.push(els.crop.attrs["data-vera"]);
  img.onclick(); o.vera.push(els.crop.attrs["data-vera"]);
  els.prev.onclick(); await tick();
  o.di_nuovo = [els.ok.textContent, els.crop.attrs["data-vera"]];
  console.log(JSON.stringify(o));
})();
"""
W_FINTO, H_FINTO = 1000, 1400


def riga(testo: str, cy: float, x: float = 0.1, largo: float = 0.008, alto: float = 0.012) -> list[list]:
    """I caratteri di un tratto di riga, uno accanto all'altro: carattere, centro in altezza, sinistra, destra,
    altezza, in frazioni della pagina."""
    out = []
    for c in testo:
        out.append([c, cy, x, x + largo, alto])
        x += largo
    return out


def piena(testo: str, cy: float) -> list[list]:
    """Una riga della colonna di testo, da 0.1 a 0.9 della larghezza: cento caratteri, l'ultimo che si vede."""
    testo = (testo + " " + testo)[:100]
    return riga(testo[:99] + "x", cy)


def contiene(taglio: list, caratteri: list[list]) -> bool:
    x0, y0, x1, y1 = taglio
    return all(x0 <= c[2] * W_FINTO and c[3] * W_FINTO <= x1 and y0 <= (c[1] - c[4] / 2) * H_FINTO
               and (c[1] + c[4] / 2) * H_FINTO <= y1 for c in caratteri if c[0].strip())


def controlla(nome, ok, dettaglio=""):
    ESITI.append(bool(ok))
    print(("PASSA " if ok else "FALLA ") + nome)
    if not ok and dettaglio:
        print("      " + str(dettaglio).strip().replace("\n", "\n      "))


def ambiente(lavoro: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LAVORO=str(lavoro), PYTHONIOENCODING="utf-8")
    return env


def con_i_finti(lavoro: Path, *argomenti: str) -> tuple[int, str]:
    env = dict(ambiente(lavoro), SCATOLE_FINTE=str(lavoro.parent / f"scatole-{lavoro.name}.txt"))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), *argomenti], capture_output=True, env=env)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def lancia(lavoro: Path, *argomenti: str) -> tuple[int, str]:
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "taratura.py"), *argomenti], capture_output=True,
                       env=ambiente(lavoro))
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def righe_di_chiusura(prefisso: str, quante: int) -> tuple[list[dict], list[dict]]:
    """Le righe del registro chiuse dai giudici e i punti di oggi: una riga su quattro e' una correzione, che non ha
    il suo punto perche' e' entrata nel .md; una su dieci porta un testo che il ritaglio finto non ritrova."""
    righe, punti = [], []
    for i in range(quante):
        rid = f"{prefisso}{i:03d}"
        parola = f"{prefisso.lower()}{i}" + (" NONTROVA" if i % 10 == 3 else "")
        r = {"id": rid, "stato": "chiuso", "tipo": "testo", "pagina": str(1 + i % 4), "riga": str(i + 1),
             "pdf": f"the word {parola} here", "md": f"the word {parola} here", "nota": "solo nel PDF: 'x'",
             "chi": "giudici 3/3" if i % 2 else "giudici 2/2", "quando": "2026-11-01"}
        if i % 4 == 0:
            r.update(prima=f"word {parola}", dopo=f"Word {parola}", esito="correggi")
        else:
            r["esito"] = "ok" if i % 3 else "originale"
            punti.append({"id": rid, "tipo": "testo", "pagina": 1 + i % 4, "bbox": None})
        righe.append(r)
    return righe, punti


def scrivi_documento(cart: Path, sezione: str | None, righe: list[dict], punti: list[dict], md: str | None = None):
    raw = cart / "_raw"
    raw.mkdir(parents=True, exist_ok=True)
    suf = f"-{sezione}" if sezione else ""
    with open(raw / f"registro{suf}.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        w.writerows(righe)
    (raw / f"verifica{suf}.json").write_text(json.dumps({"punti": punti}), encoding="utf-8")
    (cart / (f"{sezione}.md" if sezione else "testo.md")).write_text(md or "# Titolo\n\nIl testo.\n",
                                                                     encoding="utf-8")
    (cart / f"{cart.name}.pdf").write_bytes(b"%PDF-1.4 finto\n")


def prepara(lavoro: Path):
    righe, punti = righe_di_chiusura("A", 150)
    # tre righe che non entrano: chiusa da una persona; dei giudici ma con una correzione senza il dopo; dei giudici
    # su un punto che non c'e' piu', senza correzione: e' storia
    righe += [{"id": "X1", "pagina": "1", "md": "persona", "esito": "ok", "chi": "Persona Uno"},
              {"id": "X2", "pagina": "1", "md": "senza dopo", "prima": "senza", "esito": "correggi", "chi": "giudici 3/3"},
              {"id": "X3", "pagina": "1", "md": "storia", "esito": "ok", "chi": "giudici 3/3"}]
    punti += [{"id": "X1"}, {"id": "X2"}]
    scrivi_documento(lavoro / "alfa-2020-articolo", None, righe, punti)
    # le scatole che la verifica scrive accanto ai suoi ritagli, per i punti con il codice pari dell'articolo; stanno
    # dove il ritaglio finto trova il testo, cosi' il testo non risulta lontano dal punto
    zone = lavoro / "alfa-2020-articolo" / "_raw" / "verifica-ritagli" / "_zone.json"
    zone.parent.mkdir()
    zone.write_text(json.dumps({f"{r['id']}.png": [int(r["pagina"]), 0.1, 0.35, 0.7, 0.41] for r in righe
                                if r["id"].startswith("A") and int(r["id"][1:]) % 2 == 0}), encoding="utf-8")
    libro = lavoro / "beta-2021-libro"
    for sezione, prefisso in (("01-primo", "B"), ("02-secondo", "C")):
        r, p = righe_di_chiusura(prefisso, 90)
        # il .md della prima sezione porta ogni tratto chiuso alla sua riga, con la parola finale piu' lunga: il testo
        # mostrato e' il tratto allargato fino alla parola intera
        md = "\n".join(f"Then {x['dopo'] if x.get('esito') == 'correggi' else x['md']}s and more." for x in r)
        scrivi_documento(libro, sezione, r, p, md if prefisso == "B" else None)
    (libro / "_raw" / "capitoli.json").write_text(json.dumps({"01-primo": {"pagine": "1-2"},
                                                              "02-secondo": {"pagine": "3-5"}}), encoding="utf-8")


def fotografia(lavoro: Path) -> dict:
    """Ogni file e ogni cartella fuori da _taratura, con i suoi byte."""
    out = {}
    for p in sorted(lavoro.rglob("*")):
        rel = p.relative_to(lavoro).as_posix()
        if rel == "_taratura" or rel.startswith("_taratura/"):
            continue
        out[rel] = p.read_bytes() if p.is_file() else None
    return out


def elenco(lavoro: Path, seme: int) -> list[dict]:
    f = lavoro / "_taratura" / f"taratura-{seme}.csv"
    if not f.exists():
        return []
    with open(f, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h, delimiter=";"))


def chiavi(righe: list[dict]) -> list[tuple]:
    return [(r["voce"], r["documento"], r["sezione"], r["codice"], r["testo"]) for r in righe]


def voci_della_pagina(lavoro: Path) -> list[dict]:
    testo = (lavoro / "_taratura" / "pagina-taratura.html").read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="voci">(.*?)</script>', testo, re.S)
    return json.loads(m.group(1))["voci"] if m else []


def limite_esatto(k: int, n: int) -> float:
    """Il limite superiore di Clopper-Pearson a una coda, al 95%, contato qui per conto suo, con gli interi."""
    lo, hi = 0.0, 1.0
    for _ in range(80):
        p = (lo + hi) / 2
        coda = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
        lo, hi = (p, hi) if coda > 0.05 else (lo, p)
    return hi


def risposte(lavoro: Path, nome: str, voci: list) -> Path:
    f = lavoro.parent / nome
    f.write_text(json.dumps(voci, ensure_ascii=False), encoding="utf-8")
    return f


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    L1, L2, L3 = t / "uno", t / "due", t / "tre"
    for L in (L1, L2, L3):
        L.mkdir()
        prepara(L)
    foto = {L: fotografia(L) for L in (L1, L2, L3)}

    # --- estrai
    rc, out = con_i_finti(L1, "estrai", "--n", "150", "--seme", "7")
    A = elenco(L1, 7)
    controlla("estrai --n 150: 150 voci dalle 330 chiusure dei giudici di un articolo e due sezioni", rc == 0
              and len(A) == 150 and "chiusure dei giudici: 330 in 3 documenti o sezioni" in out, out)
    controlla("estrai: le righe che non sono chiusure dei giudici valide non entrano",
              not any(r["codice"].startswith("X") for r in A) and {r["documento"] for r in A}
              == {"alfa-2020-articolo", "beta-2021-libro"} and {r["sezione"] for r in A} >= {"01-primo", "02-secondo"})
    corr = [r for r in A if r["esito_giudici"] == "correggi"]
    altre = [r for r in A if r["esito_giudici"] != "correggi"]
    controlla("estrai: il testo e' il dopo di una correzione e il pezzo del .md altrimenti",
              corr and altre and all(r["testo"].startswith("Word ") for r in corr)
              and all(r["testo"].startswith("the word ") for r in altre), [r["testo"] for r in A[:5]])
    nel_md = [r for r in A if r["sezione"] == "01-primo"]
    controlla("estrai: il testo mostrato e' il tratto allargato nel .md fino alla parola intera, dove il .md lo porta "
              "alla riga del registro; altrove e' il tratto com'e'",
              nel_md and all(r["mostra"] == r["testo"] + "s" for r in nel_md)
              and all(r["mostra"] == r["testo"] for r in A if r["sezione"] != "01-primo"),
              [(r["testo"], r["mostra"]) for r in A[:6]])
    rc3, out3 = con_i_finti(L3, "estrai", "--n", "150", "--seme", "7")
    controlla("estrai e' riproducibile: lo stesso seme su una cartella uguale da' le stesse voci nello stesso ordine",
              rc3 == 0 and chiavi(elenco(L3, 7)) == chiavi(A), out3)
    rc, out = con_i_finti(L2, "estrai", "--n", "300", "--seme", "7")
    B = elenco(L2, 7)
    controlla("estrai --n 300 da capo contiene le 150, e per prime", rc == 0 and len(B) == 300
              and chiavi(B[:150]) == chiavi(A), out)
    rc, out = con_i_finti(L1, "estrai", "--n", "300", "--seme", "7")
    C1 = elenco(L1, 7)
    controlla("estrai --n 300 dopo --n 150 allunga l'elenco, ed e' quello da capo",
              rc == 0 and chiavi(C1) == chiavi(B) and "di cui 150 nuove" in out
              and [r["n"] for r in C1] == [str(k) for k in range(1, 301)], out)
    prima = (L1 / "_taratura" / "taratura-7.csv").read_bytes()
    rc, out = con_i_finti(L1, "estrai", "--n", "150", "--seme", "7")
    controlla("estrai --n 150 su un elenco di 300 non lo accorcia", rc == 0 and "niente di nuovo" in out
              and (L1 / "_taratura" / "taratura-7.csv").read_bytes() == prima, out)
    rc, out = con_i_finti(L3, "estrai", "--n", "150", "--seme", "8")
    controlla("un seme diverso da' un'altra estrazione", rc == 0 and len(elenco(L3, 8)) == 150
              and chiavi(elenco(L3, 8)) != chiavi(A), out)
    rit = L1 / "_taratura" / "ritagli"
    def nella_scatola(r):
        return r["documento"] == "alfa-2020-articolo" and int(r["codice"][1:]) % 2 == 0
    # la pagina finta non porta le lettere delle voci: il giallo non c'e' mai, e il ritaglio e' la zona del punto
    con_zona = [r for r in C1 if "NONTROVA" not in r["testo"] or nella_scatola(r)]
    interi = [r for r in C1 if "NONTROVA" in r["testo"] and not nella_scatola(r)]
    controlla("estrai: un ritaglio per voce in _taratura/ritagli; dove il testo non si ritrova lettera per lettera, la "
              "zona del punto senza il giallo, e la frase lo dice",
              all(r["ritaglio"] == f"ritagli/{r['voce']}.png" and (rit / f"{r['voce']}.png").is_file()
                  and r["segno"].startswith("Il ritaglio mostra la zona del punto, senza il giallo") for r in con_zona)
              and not (L1 / "_taratura" / "_segni").exists(), C1[0])
    scatole = (t / f"scatole-{L1.name}.txt").read_text(encoding="utf-8").splitlines()

    def pdf_del_punto(r):
        return f"the word {r['codice'][0].lower()}{int(r['codice'][1:])}" + (" NONTROVA" if "NONTROVA" in r["testo"]
                                                                              else "") + " here"
    controlla("estrai: dove la verifica ha scritto la scatola del punto la zona e' quella, e non si cerca sulle "
              "lettere; dove non l'ha scritta si cerca sulla finestra del PDF del registro",
              any(nella_scatola(r) for r in con_zona)
              and not any(x.startswith(f"{pdf_del_punto(r)}|") for r in C1 if nella_scatola(r) for x in scatole)
              and all(f"{pdf_del_punto(r)}|" in scatole for r in C1 if not nella_scatola(r)),
              scatole[:6])
    controlla("estrai: dove ne' il testo ne' il punto si ritrovano, la pagina intera, e la frase lo dice",
              interi and all((rit / f"{r['voce']}.png").read_bytes() == b"\x89PNG pagina intera"
                             and "pagina " + r["pagina"] + " intera" in r["segno"] for r in interi),
              interi[:1])
    controlla("estrai non scrive niente nelle cartelle dei documenti, ne' fuori da _taratura",
              all(fotografia(L) == foto[L] for L in (L1, L2, L3)))

    # --- ritagli: le voci di un elenco gia' estratto restano le stesse, e i ritagli si rifanno
    f7 = L3 / "_taratura" / "taratura-7.csv"
    prima, voci_prima = f7.read_bytes(), elenco(L3, 7)
    tolto = L3 / "_taratura" / voci_prima[0]["ritaglio"]
    tolto.unlink()
    rc, out = con_i_finti(L3, "ritagli", "--seme", "7")
    dopo = elenco(L3, 7)
    controlla("ritagli: con lo stesso seme le voci sono le stesse prima e dopo il rifacimento dei ritagli, nello stesso "
              "ordine, e l'elenco non si riscrive se ritagli e frasi non cambiano",
              rc == 0 and chiavi(dopo) == chiavi(voci_prima) and [r["n"] for r in dopo] == [r["n"] for r in voci_prima]
              and f7.read_bytes() == prima and "ritagli rifatti: 150 delle 150 voci" in out
              and "niente da riscrivere" in out, out)
    controlla("ritagli: il ritaglio tolto torna, e la pagina si rifa'",
              tolto.read_bytes().startswith(b"\x89PNG") and (L3 / "_taratura" / "pagina-taratura.html").is_file()
              and "voci: 150" in out, out)
    # un elenco senza la colonna «mostra»: ritagli la scrive, e le voci restano quelle
    with open(f7, encoding="utf-8-sig", newline="") as h:
        vecchio = [{k: v for k, v in r.items() if k != "mostra"} for r in csv.DictReader(h, delimiter=";")]
    with open(f7, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=[k for k in vecchio[0]], delimiter=";")
        w.writeheader()
        w.writerows(vecchio)
    rc, out = con_i_finti(L3, "ritagli", "--seme", "7")
    rifatto = elenco(L3, 7)
    controlla("ritagli: un elenco senza la colonna del testo mostrato la riceve, con le stesse voci nello stesso ordine",
              rc == 0 and chiavi(rifatto) == chiavi(voci_prima)
              and [r["mostra"] for r in rifatto] == [r["mostra"] for r in voci_prima]
              and any(r["mostra"] != r["testo"] for r in rifatto)
              and "riscritti il ritaglio, la frase o il testo mostrato di 150 voci" in out, out)

    # --- il ritaglio vero: tutta la formula, tutta la frase, e mai piu' stretto della colonna
    sopra = piena("The integral length scale is computed with the dissipation and the reference speed of the flow", 0.30)
    formula = (riga("L∞ = 2.65 [", 0.36, x=0.30) + riga("ν3 Uref", 0.352, x=0.40, alto=0.009)
               + riga("εdiss", 0.368, x=0.405, alto=0.009) + riga("]1/2 = 0.19 m", 0.36, x=0.46))
    FINE = "so that the length grows with the height above the ground, as in the spectrum of the wind. The"
    fine_riga = riga(FINE, 0.42, x=0.9 - 0.008 * len(FINE))
    inizio_riga = riga("constant follows from the fit", 0.44)
    resto = riga(" of all the runs and is the same for every campaign in the year of the tests", 0.44,
                 x=0.1 + 0.008 * len("constant follows from the fit"))
    # una formula il cui strato di testo nel PDF e' un'altra cosa - il font della formula non dice le sue lettere -:
    # il LaTeX del .md, letto, non vi si ritrova, e la finestra del PDF del registro non ne porta le lettere
    STORTA = "') TT ax surm () TT ax 400 W/mK 0.9 5.67 10 W/mK"
    storta = riga(STORTA, 0.55, x=0.30)
    MD_STORTA = (r"$$ q_{\mathrm{rad}}^{\prime \prime} = \varepsilon \sigma \left(T_{s}^{4} - T_{\mathrm{sur}}^{4}"
                 r"\right) = 0.9 \times 5.67 \times 10^{-8} \mathrm{W / m^{2} \cdot K^{4}} \tag{1.7} $$")
    # un testo che il .md ha scartato: la voce mostra «(non presente)», e il punto e' il testo del PDF
    SCARTATO = "Figure 3.2 Thermal circuit for the plane wall"
    scartato = riga(SCARTATO, 0.65)
    # una riga per la voce il cui segno del punto cade: la guida lo sostituisce con una funzione che solleva
    TRATTO = "heat flux 400 W/mK for the wall"
    tratto = riga(TRATTO, 0.75)
    # una testata in cima alla pagina e un piede in fondo, che il .md non porta
    TESTATA, PIEDE = "Free Convection Within Parallel Plate Channels 565", "Online: 2011-05-17"
    testata, piede = riga(TESTATA, 0.04), riga(PIEDE, 0.96)
    # lo stesso testo in due posti della pagina
    DOPPIA = "same words written twice"
    doppia_su, doppia_giu = riga(DOPPIA, 0.80), riga(DOPPIA, 0.84)
    # «rate ṁc · here now» come la scrive un PDF: la m, il punto sopra come carattere di controllo, un punto di
    # prodotto alto il doppio della riga, e il pedice c scritto dopo il resto della riga, anche se sta accanto alla m
    col_punto = (riga("rate m", 0.90) + [["\x1f", 0.892, 0.14, 0.148, 0.004]]
                 + [["\u22c5", 0.899, 0.156, 0.162, 0.024]] + riga(" here now", 0.90, x=0.162)
                 + [["c", 0.904, 0.148, 0.154, 0.008]])
    caratteri = (sopra + formula + fine_riga + inizio_riga + resto + storta + scartato + tratto + testata + piede
                 + doppia_su + doppia_giu + col_punto)
    MD_FORMULA = (r"$$ L_{\infty} = 2.65 \left[ \frac {\nu^{3} U_{ref}}{\varepsilon_{diss}} \right]^{1 / 2} = 0.19 "
                  r"\mathrm{m} $$")
    FRASE = "spectrum of the wind. The constant follows from the fit"

    def voce(codice, pdf, md, tipo="testo", nota="solo nel PDF: 'x'", cade=False, scatola=None):
        r = {"id": codice, "stato": "chiuso", "tipo": tipo, "pagina": "1", "riga": "3", "pdf": pdf, "md": md,
             "nota": nota, "esito": "ok", "chi": "giudici 3/3"}
        return {"codice": codice, "documento": "gamma-2022-libro", "sezione": "", "pagina": "1", "testo": md, "_r": r,
                "cade": cade, "_scatola": scatola}
    # una chiusura dei giudici del campione: il registro porta il pezzo tagliato a meta' di due parole, il pezzo sta
    # due volte nella pagina, e la scatola del punto di oggi sta sul secondo posto
    PONTE = {"md": "Prima.\n\nA line with the " + DOPPIA + " here.\n\nDopo.",
             "punti": [{"id": "G1", "pagina": 1, "bbox": [0.10, 0.83, 0.50, 0.85]}],
             # il registro e' cambiato dopo l'estrazione: oggi porta una correzione, con un altro testo
             "riga": {"id": "G1", "stato": "chiuso", "tipo": "testo", "pagina": "1", "riga": "3", "pdf": "zzqq",
                      "md": DOPPIA[1:-2], "prima": DOPPIA[1:-2], "dopo": "zzqq kkww", "nota": "solo nel PDF: 'x'",
                      "esito": "correggi", "chi": "giudici 3/3"},
             "campione": {"id": "K9", "punto": "G1", "pagina": "1", "tipo": "chiusura dei giudici",
                          "nel_md": DOPPIA[1:-2]}}
    # la pagina e le voci vanno alla guida in un file: sulla riga di comando non ci stanno
    f_pagina = t / "pagina-finta.json"
    f_pagina.write_text(json.dumps(
        [caratteri, [voce("F1", "ν3 Uref εdiss", MD_FORMULA), voce("F2", "of the wind. The", FRASE),
                     voce("F3", STORTA, MD_STORTA, tipo="formula", nota="solo nel PDF: 'T'"),
                     voce("F4", SCARTATO, "(non presente)", tipo="testo scartato",
                          nota="zona di tipo 'image_caption' letta da MinerU ma assente dal .md"),
                     voce("F5", TRATTO, "heat flux is the value 400 W/mK for the wall", cade=True),
                     voce("F6", "zzqq kkww 999 jjyy", "zzqq is the value kkww 999 jjyy", cade=True),
                     voce("F7", SCARTATO, "(non presente)", tipo="testo scartato",
                          nota="zona di tipo 'image_caption' letta da MinerU ma assente dal .md", cade=True),
                     # il punto sta sulla didascalia, e il testo mostrato e' la riga di un altro posto della pagina
                     voce("F8", SCARTATO, TRATTO),
                     voce("F9", TESTATA, "(non presente)", tipo="testo scartato"),
                     voce("F10", PIEDE, "(non presente)", tipo="testo scartato"),
                     # un testo che porta una formula in riga: niente giallo, che coprirebbe la formula
                     voce("F11", TRATTO, "heat flux 400 W/mK for the $x$ wall"),
                     voce("F12", "zzqq kkww 999 jjyy", "(non presente)", tipo="testo scartato", cade=True),
                     # una formula la cui finestra del PDF si ritrova sulla riga «storta», mentre la scatola della
                     # verifica dice che il punto e' la formula lunga, piu' in alto: vale la scatola
                     voce("F13", STORTA, MD_FORMULA, tipo="apice/pedice", scatola=[0.30, 0.345, 0.60, 0.375]),
                     # un testo che si ritrova nella sua riga, mentre la scatola dice un altro posto della pagina
                     voce("F14", TRATTO, TRATTO, scatola=[0.10, 0.64, 0.50, 0.66]),
                     # il testo sta due volte nella pagina: vale il posto nella scatola del punto; senza un punto
                     # che scelga, nessuno dei due
                     voce("F15", "zzqq", DOPPIA, scatola=[0.10, 0.83, 0.50, 0.85]),
                     voce("F16", "zzqq kkww 999 jjyy", DOPPIA),
                     # il registro scrive il testo che manca senza gli spazi: la frase lo riporta come si legge
                     voce("F17", SCARTATO.replace(" ", ""), "(non presente)", tipo="testo scartato"),
                     # una lettera con il punto sopra: il .md la scrive con \dot, la pagina come lettera e segno
                     voce("F18", "zzqq", r"rate $\dot{m}_c \cdot$ here now", scatola=[0.09, 0.885, 0.40, 0.915])], PONTE],
        ensure_ascii=False), encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_RITAGLIO, str(QUI), str(f_pagina)],
                        capture_output=True, env=ambiente(t / "quattro"))
    uscita = (rv.stdout + rv.stderr).decode("utf-8", "replace")
    try:
        fatti = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        fatti = [{}] * 20
    larga = [f.get("taglio") and f["taglio"][0] <= 0.1 * W_FINTO and f["taglio"][2] >= 0.9 * W_FINTO
             and f["taglio"][3] - f["taglio"][1] < 0.3 * H_FINTO for f in fatti]

    def col_giallo(f, caratteri):
        """Il ritaglio ha il giallo, e il giallo sta sui caratteri dati: almeno una scatola li tocca."""
        xs = [c[2] * W_FINTO for c in caratteri] + [c[3] * W_FINTO for c in caratteri]
        ys = [(c[1] - c[4] / 2) * H_FINTO for c in caratteri] + [(c[1] + c[4] / 2) * H_FINTO for c in caratteri]
        return any(g[0] <= max(xs) and min(xs) <= g[2] and g[1] <= max(ys) and min(ys) <= g[3]
                   for g in f.get("gialli") or [])
    SUL_TESTO = "Nel ritaglio il giallo segna il testo da controllare, quello sotto «Il .md dice»."
    SENZA = "Il ritaglio mostra la zona del punto, senza il giallo, perché il programma non ha ritrovato il testo"
    FORMULA_SENZA = "Il ritaglio mostra la zona della formula, senza il giallo"
    CHE_MANCA = "Il testo del PDF che il .md non porta è «"
    META_GIU, META_SU = [0, H_FINTO // 2, W_FINTO, H_FINTO], [0, 0, W_FINTO, H_FINTO // 2]

    def solo_su(f, caratteri):
        """Il giallo che il ritaglio porta sta sui caratteri dati, e non esce dalle loro righe."""
        ys = [(c[1] - c[4] / 2) * H_FINTO for c in caratteri] + [(c[1] + c[4] / 2) * H_FINTO for c in caratteri]
        ultimi = f.get("gialli") or []
        return bool(ultimi) and f.get("segnato") is True and all(min(ys) - 6 <= g[1] and g[3] <= max(ys) + 6
                                                                  for g in ultimi[-1:])
    controlla("ritaglio: nessuna frase parla della riga rossa: il segno della taratura e' il solo giallo",
              len(fatti) == 20 and not any("riga rossa" in f.get("frase", "") for f in fatti),
              json.dumps([f.get("frase") for f in fatti]))
    controlla("ritaglio: una formula che la pagina porta con le sue lettere ha il giallo sulla formula, una riga di "
              "margine sopra e sotto, ed e' larga almeno quanto la colonna",
              larga[0] and contiene(fatti[0]["taglio"], formula)
              and fatti[0]["taglio"][1] <= (0.352 - 0.0045) * H_FINTO - 0.012 * H_FINTO
              and fatti[0]["taglio"][3] >= (0.368 + 0.0045) * H_FINTO + 0.012 * H_FINTO
              and fatti[0]["frase"] == SUL_TESTO and fatti[0]["segnato"] is True and col_giallo(fatti[0], formula),
              json.dumps(fatti[:1]) + "\n" + uscita[-1500:])
    nella_frase = fine_riga[-len("spectrum of the wind. The"):] + inizio_riga
    controlla("ritaglio: una frase su due righe e' intera, con il giallo sulle sue parole e non sul resto delle due "
              "righe, e il ritaglio e' largo almeno quanto la colonna",
              larga[1] and contiene(fatti[1]["taglio"], nella_frase) and fatti[1]["segnato"] is True
              and fatti[1]["frase"] == SUL_TESTO and col_giallo(fatti[1], nella_frase)
              and not col_giallo({"gialli": [g for g in fatti[1]["gialli"] if g[2] > 0.5 * W_FINTO and g[1] > 0.43 * H_FINTO]},
                                 resto), json.dumps(fatti[1:2]) + "\n" + uscita[-1500:])
    controlla("ritaglio: una formula che la pagina non porta con le sue lettere ha la zona del punto senza il giallo, "
              "larga quanto la colonna, non la pagina intera, e la frase lo dice",
              larga[2] and contiene(fatti[2]["taglio"], storta) and fatti[2]["segnato"] is False
              and fatti[2]["frase"].startswith(FORMULA_SENZA), json.dumps(fatti[2:3]) + "\n" + uscita[-1500:])
    controlla("ritaglio: una voce «(non presente)» ha la meta' della pagina che porta il punto, larga quanto la "
              "pagina, la frase riporta il testo del PDF che il .md non porta, e il giallo sta su quel testo",
              all(fatti[k]["taglio"] == META_GIU and solo_su(fatti[k], scartato)
                  and fatti[k]["frase"].startswith(CHE_MANCA + SCARTATO + "». Nel ritaglio è in giallo.")
                  and "metà di sotto della pagina" in fatti[k]["frase"] and not fatti[k]["avvisi"]
                  for k in (3, 6)), json.dumps([fatti[3], fatti[6]]) + "\n" + uscita[-1500:])
    controlla("ritaglio: un testo del .md che la pagina non porta lettera per lettera - una parola in piu', una formula "
              "in riga - ha la zona del punto senza il giallo, e la frase lo dice",
              all(contiene(fatti[k].get("taglio") or [0, 0, 0, 0], tratto) and fatti[k]["segnato"] is False
                  and fatti[k]["frase"].startswith(SENZA) and "pagina 1 del PDF" in fatti[k]["frase"]
                  and not fatti[k]["avvisi"] for k in (4, 10)),
              json.dumps([fatti[4], fatti[10]]) + "\n" + uscita[-1500:])
    controlla("ritaglio: dove ne' il testo ne' la zona del punto si ritrovano, la pagina intera senza segni, e la frase "
              "lo dice; una voce «(non presente)» riporta comunque il testo del PDF",
              all(fatti[k].get("ritaglio") and fatti[k].get("taglio") is None
                  and "il ritaglio è la pagina 1 intera" in fatti[k]["frase"] for k in (5, 11))
              and fatti[11]["frase"].startswith(CHE_MANCA + "zzqq kkww 999 jjyy»"),
              json.dumps([fatti[5], fatti[11]]) + "\n" + uscita[-1500:])
    controlla("ritaglio: un testo che la pagina porta in un posto solo ha il giallo li', anche se la finestra del "
              "registro o la scatola del punto dicono un altro posto",
              all(contiene(fatti[k].get("taglio") or [0, 0, 0, 0], tratto)
                  and not contiene(fatti[k]["taglio"], scartato) and solo_su(fatti[k], tratto)
                  and fatti[k]["frase"] == SUL_TESTO for k in (7, 13)),
              json.dumps([fatti[7], fatti[13]]) + "\n" + uscita[-1500:])
    controlla("ritaglio: una testata che il .md non porta ha la meta' di sopra della pagina, un piede la meta' di "
              "sotto, e la frase lo dice",
              fatti[8].get("taglio") == META_SU and solo_su(fatti[8], testata)
              and fatti[8]["frase"].startswith(CHE_MANCA + TESTATA + "»")
              and "metà di sopra della pagina" in fatti[8]["frase"]
              and fatti[9].get("taglio") == META_GIU and solo_su(fatti[9], piede)
              and "metà di sotto della pagina" in fatti[9]["frase"],
              json.dumps(fatti[8:10]) + "\n" + uscita[-1500:])
    controlla("ritaglio: una formula con la scatola della verifica, che la pagina porta con le sue lettere, ha il "
              "giallo sulla formula e non sulla riga dove la finestra del PDF si ritrova",
              contiene(fatti[12].get("taglio") or [0, 0, 0, 0], formula)
              and not contiene(fatti[12]["taglio"], storta) and fatti[12]["segnato"] is True
              and fatti[12]["frase"] == SUL_TESTO, json.dumps(fatti[12:13]) + "\n" + uscita[-1500:])
    controlla("ritaglio: un testo che la pagina porta due volte ha il giallo sul solo posto che sta nella scatola del "
              "punto; senza un punto che scelga, nessun giallo, e qui la pagina intera",
              contiene(fatti[14].get("taglio") or [0, 0, 0, 0], doppia_giu) and solo_su(fatti[14], doppia_giu)
              and fatti[14]["frase"] == SUL_TESTO
              and fatti[15].get("taglio") is None and fatti[15]["segnato"] is False,
              json.dumps(fatti[14:16]) + "\n" + uscita[-1500:])

    ponte_f = fatti[18] if len(fatti) > 18 else {}
    controlla("pagina del controllo: una chiusura dei giudici del campione ha il ritaglio che la taratura fa per la "
              "stessa cosa - il giallo sul solo posto che sta nella scatola del punto, quando il pezzo sta due volte "
              "nella pagina -, piu' alto di quello della taratura sullo stesso posto, e mostra il pezzo della voce "
              "del campione allargato a parole intere, non quello che il registro porta oggi",
              ponte_f.get("ritaglio") is True and contiene(ponte_f.get("taglio") or [0, 0, 0, 0], doppia_giu)
              and (ponte_f["taglio"][3] - ponte_f["taglio"][1]) - (fatti[14]["taglio"][3] - fatti[14]["taglio"][1])
              >= 2 * 0.012 * H_FINTO
              and solo_su(ponte_f, doppia_giu) and ponte_f.get("frase") == SUL_TESTO
              and ponte_f.get("mostra") == DOPPIA, json.dumps(ponte_f, ensure_ascii=False) + "\n" + uscita[-1500:])

    viste_voci = [x for f in fatti[:18] for x in (f.get("simboli") or [])]
    controlla("ritaglio: la tabella dei simboli arriva alla ricerca del posto da chi chiede il ritaglio: quella passata "
              "a un_ritaglio per ogni voce; per la pagina del controllo quella del documento, letta dal suo "
              "simboli.csv; e per la taratura intera, che apre il PDF del documento, quella della sezione della voce",
              len(viste_voci) >= 10 and all(x == [["FontDiProva", "q", "q"]] for x in viste_voci)
              and bool(ponte_f.get("simboli")) and all(x == [["FontDelPonte", "s", "σ"]] for x in ponte_f["simboli"])
              and len(fatti) > 19 and bool(fatti[19].get("simboli")) and not fatti[19].get("avvisi")
              and all(x == [["FontDiRitagli", "s", "σ"]] for x in fatti[19]["simboli"]),
              json.dumps([len(viste_voci), viste_voci[:2], ponte_f.get("simboli"), fatti[19:]], ensure_ascii=False))

    controlla("ritaglio: di un testo che manca, che il registro scrive senza gli spazi, la frase riporta il testo "
              "come la pagina lo scrive, con gli spazi",
              fatti[16]["frase"].startswith(CHE_MANCA + SCARTATO + "». Nel ritaglio è in giallo.")
              and solo_su(fatti[16], scartato), json.dumps(fatti[16:17]) + "\n" + uscita[-1500:])
    controlla("ritaglio: un testo il cui pedice il PDF scrive dopo il resto della riga si ritrova nell'ordine di "
              "lettura dentro la zona del punto; il giallo sta sulle lettere e non prende l'altezza di un segno piu' "
              "alto della riga",
              fatti[17]["frase"] == SUL_TESTO and fatti[17]["segnato"] is True and col_giallo(fatti[17], col_punto)
              and all(g[3] - g[1] <= 0.016 * H_FINTO + 6 for g in fatti[17]["gialli"][-2:]),
              json.dumps(fatti[17:18]) + "\n" + uscita[-1500:])

    # --- la formula che la pagina disegna: il LaTeX del testo mostrato, senza i $ e senza il \tag
    DISEGNI = [(r"$$ R_{\mathrm{tot}} = \frac {\Delta T}{q} = \frac {1}{U A}\tag{3.1} $$",
                r"R_{\mathrm{tot}} = \frac {\Delta T}{q} = \frac {1}{U A}"),
               (r"$x_{1}^{2}$", r"x_{1}^{2}"),
               (r"R_{t} = \frac {1}{U A}", r"R_{t} = \frac {1}{U A}"),
               ("the word alfa here", None),
               (r"the flux $q = h A$ on the wall", r"\text{the flux } q = h A \text{ on the wall}"),
               (r"cost 50% of $x_1$ & more_x, \$5", r"\text{cost 50\% of } x_1 \text{ \& more\_x, \$5}"),
               (r"open $x and", None),
               (r"$$ R_{\mathrm{tot}} = \Sigma R_{t} = \frac", None),
               ("(non presente)", None)]
    f_righe = t / "righe-pagina.json"
    f_righe.write_text(json.dumps([{"voce": f"t{k}", "documento": "gamma-2022-libro", "sezione": "", "pagina": "1",
                                    "riga": "3", "testo": testo, "segno": "", "n": str(k), "ritaglio": ""}
                                   for k, (testo, _) in enumerate(DISEGNI)], ensure_ascii=False), encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_VOCI, str(QUI), str(f_righe)], capture_output=True,
                        env=ambiente(t / "cinque"))
    try:
        voci_f = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        voci_f = []
    controlla("pagina: una voce di formula porta il LaTeX da disegnare, senza i $ e senza il \\tag; una che mescola "
              "testo e formule porta il testo dentro \\text e le formule al loro posto; una voce di testo, una formula "
              "tagliata o aperta e non chiusa, e «(non presente)» non lo portano",
              len(voci_f) == len(DISEGNI) and all(v.get("latex") == atteso and ("latex" in v) == bool(atteso)
                                                  and "latex_proposta" not in v
                                                  for v, (_, atteso) in zip(voci_f, DISEGNI)),
              json.dumps([v.get("latex") for v in voci_f], ensure_ascii=False) + "\n"
              + (rv.stdout + rv.stderr).decode("utf-8", "replace")[-1500:])

    # la voce «(non presente)» della pagina: la domanda chiede se il .md e' completo, con «Sì» e «No»
    np = voci_f[-1] if voci_f else {}
    controlla("pagina: una voce «(non presente)» chiede se il testo che manca e' una testata o un piede di pagina, con "
              "i tasti «Sì» e «No», e non mostra testo del .md",
              np.get("domanda", "").startswith("Il testo del PDF scritto sotto il ritaglio manca nel .md.") and np.get("tasto_ok") == "Sì"
              and np.get("tasto_no") == "No" and np.get("md") == "" and np.get("chiedi") == "Scrivi il testo che deve stare nel .md."
              and all("tasto_ok" not in v for v in voci_f[:-1]), json.dumps(np, ensure_ascii=False)[:1500])

    # --- il testo mostrato: quello che i giudici hanno avuto davanti, con la loro funzione
    B_H = (r"the coefficients associated with the sides, top, and bottom $(\overline{h}_s,\overline{h}_t$ , and "
           r"$\overline{h}_b)$ are known")
    B_N = ("for specific heats, $\\gamma \\equiv c_p / c_v,$ and N is Avogadro’s\nnumber, $\\mathcal{N} = 6.022 "
           "\\times 10^{23}$ molecules per mole")
    B_F = "$$ q = h A \\Delta T $$"
    CASI = [
        # la finestra del registro comincia a meta' di una parola e finisce a meta' di una formula
        ([B_H], "1", "testo", r"ociated with the sides, top, and bottom $(\overline{h}_s,\overline{h}_t$ , and $\ove",
         r"associated with the sides, top, and bottom $(\overline{h}_s,\overline{h}_t$ , and $\overline{h}_b)$"),
        # un blocco su due righe, e la riga del registro e' la seconda
        (["# Titolo", B_N], "4", "testo", r"c heats, $\gamma \equiv c_p / c_v,$ and N is Avogadro’s number, $\mathcal{N} = 6.",
         r"specific heats, $\gamma \equiv c_p / c_v,$ and N is Avogadro’s number, $\mathcal{N} = 6.022 \times 10^{23}$"),
        # un punto di formula: il blocco intero, come lo ricevono i giudici
        (["Prima.", B_F], "3", "formula", "q = h A", "$$ q = h A \\Delta T $$"),
        # la riga del registro non porta il pezzo, e un solo altro blocco lo porta
        (["Prima.", "the word alfa heres and more"], "1", "testo", "word alfa here", "word alfa heres"),
        # due blocchi lo portano, e la riga non dice quale: resta il pezzo
        (["a word here", "a word here"], "9", "testo", "word her", "word her"),
        (["Prima."], "", "testo", "(non presente)", "(non presente)"),
        # l'asterisco che chiude il corsivo di una didascalia non e' una lettera, e non si mostra
        (["*Cross sections of cylindrical and square fins in cross flow*"], "1", "testo", "flow", "flow"),
        (["*Cross sections of cylindrical and square fins in cross flow*"], "1", "testo", "Cross sections of",
         "Cross sections of"),
        # di un collegamento del Markdown si mostra il solo testo; uno tagliato a meta' resta com'e'
        (["See DOI: [https://doi.org/10.1039/x](https://doi.org/10.1039/x). Then more"], "1", "testo",
         "DOI: [https://doi.org/10.1039/x](https://doi.org/10.1039/x).", "DOI: https://doi.org/10.1039/x."),
        (["see [the page](https://a.b/c_(d)) and"], "1", "testo", "[the page](https://a.b/c_(d)) and", "the page and"),
        # dentro una formula l'asterisco resta, e cosi' fra due spazi; il grassetto attorno a una parola esce
        (["the product $a*b$ and **bold** word, 5 * 3 here"], "1", "testo", "$a*b$ and **bold** word, 5 * 3",
         "$a*b$ and bold word, 5 * 3"),
        (["Prima."], "1", "testo", "zzqq kkww", "zzqq kkww"),
    ]
    f_interi = t / "interi.json"
    f_interi.write_text(json.dumps([c[:4] for c in CASI], ensure_ascii=False), encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_INTERI, str(QUI), str(f_interi)], capture_output=True,
                        env=ambiente(t / "sei"))
    try:
        interi_f = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        interi_f = []
    controlla("testo mostrato: il pezzo del registro allargato a parole e formule intere, in un blocco di piu' righe, "
              "il blocco intero per un punto di formula, il solo blocco che porta il pezzo quando la riga non lo "
              "porta; con due blocchi, «(non presente)» o un pezzo che non si ritrova, resta com'e'; gli "
              "asterischi del corsivo e del grassetto non si mostrano, quelli di una formula si'; di un "
              "collegamento si mostra il solo testo",
              [x[0] for x in interi_f] == [c[4] for c in CASI],
              json.dumps(interi_f, ensure_ascii=False) + "\n" + (rv.stdout + rv.stderr).decode("utf-8", "replace")[-1500:])

    # --- lo spazio fra due parole: quello dello strato di testo, e quello che si vede dal vuoto
    def senza_spazi(cs):
        return [k for k, c in enumerate(cs) if c[0].strip()]

    STRATO = riga("of Turbulence", 0.058, x=0.395, largo=0.0065, alto=0.015)
    STRATO[1][3] = STRATO[3][2] - 0.0023  # la f sporge sotto la sua scatola: il vuoto fra «f» e «T» va sotto la soglia
    ATTACCATE = (riga("of", 0.058, x=0.395, largo=0.0065, alto=0.015)
                 + riga("Turbulence", 0.058, x=0.4145, largo=0.0065, alto=0.015))
    ATTACCATE[1][3] = 0.4145 - 0.0023
    LARGO = [list(c) for c in ATTACCATE]
    LARGO[1][3] = 0.4145 - 0.005  # nessuno spazio nello strato, e il vuoto si vede
    ALTRA_RIGA = [list(c) for c in ATTACCATE] + riga(" ", 0.12, x=0.408, largo=0.0065, alto=0.015)
    # un a capo dello strato, con la scatola nulla, fra una lettera e il suo apice: non e' uno spazio
    A_CAPO = [["x", 0.3, 0.30, 0.308, 0.012], ["\r", 0.3, 0.308, 0.308, 0.012], ["\n", 0.3, 0.308, 0.308, 0.012],
              ["2", 0.297, 0.3081, 0.3141, 0.008]]
    # una riga di un PDF vero, il titolo corrente di una pagina: gli spazi che lo strato aggiunge da se' hanno la
    # scatola nulla, piu' in basso della riga e posata sopra il carattere che li precede; lo spazio fra «of» e
    # «Turbulence» ha la scatola piena, e la f vi sporge sopra. In fondo alla riga, a destra, il numero della pagina
    VERA = [["9", 0.0564, 0.25, 0.25955, 0.01506], [".", 0.0564, 0.25955, 0.26475, 0.01506],
            ["5", 0.0564, 0.26475, 0.2743, 0.01506], [" ", 0.0608, 0.26581, 0.26581, 0.0],
            ["■", 0.05817, 0.28694, 0.29489, 0.00972], [" ", 0.0608, 0.28838, 0.28838, 0.0],
            ["T", 0.05643, 0.30782, 0.31817, 0.01499], ["h", 0.05643, 0.31737, 0.32606, 0.01499],
            ["e", 0.05643, 0.32606, 0.33387, 0.01499], [" ", 0.05643, 0.33387, 0.33864, 0.01499],
            ["E", 0.05643, 0.33859, 0.34906, 0.01499], ["f", 0.05643, 0.34723, 0.35676, 0.01499],
            ["f", 0.05643, 0.35243, 0.36196, 0.01499], ["e", 0.05643, 0.35946, 0.36728, 0.01499],
            ["c", 0.05643, 0.36728, 0.37509, 0.01499], ["t", 0.05643, 0.37509, 0.38029, 0.01499],
            ["s", 0.05643, 0.38029, 0.38637, 0.01499], [" ", 0.05643, 0.38637, 0.39114, 0.01499],
            ["o", 0.05643, 0.39114, 0.39982, 0.01499], ["f", 0.05643, 0.398, 0.40753, 0.01499],
            [" ", 0.05643, 0.40503, 0.40979, 0.01499], ["T", 0.05643, 0.40979, 0.42014, 0.01499],
            ["u", 0.05643, 0.41934, 0.42803, 0.01499], ["r", 0.05643, 0.42803, 0.43446, 0.01499],
            ["b", 0.05643, 0.4341, 0.44279, 0.01499], ["u", 0.05643, 0.44279, 0.45148, 0.01499],
            ["l", 0.05643, 0.45148, 0.45614, 0.01499], ["e", 0.05643, 0.45582, 0.46364, 0.01499],
            ["n", 0.05643, 0.46364, 0.47232, 0.01499], ["c", 0.05643, 0.47232, 0.48014, 0.01499],
            ["e", 0.05643, 0.48014, 0.48795, 0.01499], [" ", 0.0608, 0.481, 0.481, 0.0],
            ["5", 0.05542, 0.88166, 0.89333, 0.01841], ["4", 0.05542, 0.89333, 0.905, 0.01841]]
    KS_VERA = [0, 2, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]
    CASI_SPAZI = [
        (VERA, "9.5 ■ The Effects of Turbulence", KS_VERA),
        (A_CAPO, "x2"),
        (STRATO, "of Turbulence"),
        (ATTACCATE, "ofTurbulence"),
        (LARGO, "of Turbulence"),
        (ALTRA_RIGA, "ofTurbulence"),
    ]
    f_spazi = t / "spazi.json"
    f_spazi.write_text(json.dumps([[c[0], c[2] if len(c) > 2 else senza_spazi(c[0])] for c in CASI_SPAZI],
                                  ensure_ascii=False), encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SPAZI, str(QUI), str(f_spazi)], capture_output=True,
                        env=ambiente(t / "sei-bis"))
    try:
        spazi_f = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        spazi_f = []
    controlla("testo sulla pagina: lo spazio dello strato di testo divide due parole anche dove una lettera che sporge "
              "accorcia il vuoto sotto la soglia; senza lo spazio nello strato un vuoto stretto non lo inventa e un "
              "vuoto largo lo mette; uno spazio che nello strato non sta fra i due caratteri non conta, e un a capo "
              "dello strato nemmeno; su una riga vera uno spazio con la scatola nulla, posata sopra il carattere che "
              "lo precede, non spezza la parola",
              spazi_f == [c[1] for c in CASI_SPAZI],
              json.dumps(spazi_f, ensure_ascii=False) + "\n" + (rv.stdout + rv.stderr).decode("utf-8", "replace")[-1500:])

    # --- la frase di un testo che comincia o finisce con dei segni: il posto esatto rende le sole lettere e cifre
    LICENZA = riga("license (http://cc.org/by/4.0/)", 0.93)
    SENZA = riga("license http://cc.org/by/4.0 fine", 0.93)
    ks_licenza = [k for k, c in enumerate(LICENZA) if c[0].isalnum() and k >= 9]
    ks_senza = [k for k, c in enumerate(SENZA) if c[0].isalnum() and 8 <= k < 28]
    CASI_CAPI = [
        (LICENZA, ks_licenza, "(http://cc.org/by/4.0/)", "(http://cc.org/by/4.0/)"),
        (LICENZA, ks_licenza, "http://cc.org/by/4.0", "http://cc.org/by/4.0"),
        (SENZA, ks_senza, "(http://cc.org/by/4.0/)", "http://cc.org/by/4.0"),
    ]
    f_capi = t / "capi.json"
    f_capi.write_text(json.dumps([c[:3] for c in CASI_CAPI], ensure_ascii=False), encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CAPI, str(QUI), str(f_capi)], capture_output=True,
                        env=ambiente(t / "sei-quinquies"))
    try:
        capi_f = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        capi_f = []
    controlla("frase di un testo: porta la parentesi che lo apre e la barra e la parentesi che lo chiudono, dove la "
              "pagina le ha attaccate al posto; un testo senza segni ai capi resta com'e', e un segno che la pagina "
              "non porta non si aggiunge",
              capi_f == [c[3] for c in CASI_CAPI],
              json.dumps(capi_f, ensure_ascii=False) + "\n" + (rv.stdout + rv.stderr).decode("utf-8", "replace")[-1500:])

    # --- il posto esatto dove lo strato non scrive il testo com'e': tre casi presi da PDF veri
    def con_font(cs, font="Testo"):
        return [c + [font] for c in cs]

    # un segno staccato dalla sua lettera, che Unicode conta fra le lettere: «Novakoš» scritto «Novakoˇs»
    CARON = con_font(riga("Neri, P. Novako\u02c7s and R. Bruni,", 0.15))
    # lo stesso pezzo due volte nella zona, distinto dai soli segni; il grado e' scritto con un codice di controllo
    DUE = con_font(riga("accuracy of ±1 \x03C", 0.70) + riga("and ±5%RH. The sensor", 0.72)
                   + riga("accuracy of ±0.1 \x03C, and the flow", 0.76))
    # una sigma scritta «s» in un font suo, che la tabella dei simboli dice
    SIGMA = con_font(riga("surface, ", 0.30)) + [riga("s", 0.30, x=0.172)[0] + ["AdvPS4721B4"]] \
        + con_font(riga(" is the Stefan", 0.30, x=0.18))
    # due posti con le stesse lettere e gli stessi segni: il posto resta incerto
    UGUALI = con_font(riga("of ±1 \x03C and more", 0.70) + riga("of ±1 \x03C and less", 0.76))
    # una riga sbagliata della tabella, che legge l'integrale come una T: la formula che lo strato porta tale e quale
    # tiene il suo posto
    INTEGRALE = con_font(riga("T = C1 ", 0.40)) + [riga("∫", 0.40, x=0.156)[0] + ["Symbol"]] \
        + con_font(riga(" exp(-u2) du + Ts", 0.40, x=0.164))
    # una parola spezzata a fine riga e la stessa parola intera piu' sotto: il trattino non si conta, e i due posti
    # restano incerti; anche con un'altra colonna alla destra della riga spezzata, e anche per una parola composta,
    # che il trattino lo porta nel testo
    SPEZZATA = con_font(riga("the measure-", 0.70) + riga("ment of heat flux", 0.72)
                        + riga("and the measurement of heat flux", 0.76))
    DUE_COLONNE = con_font(riga("the measure-", 0.70) + riga("ment of heat flux", 0.72)
                           + riga("and the measurement of heat flux", 0.76)
                           + riga("right column text", 0.70, x=0.55))
    COMPOSTA = con_font(riga("the well-", 0.70) + riga("known effect here", 0.72)
                        + riga("a well-known effect", 0.76))
    # il codice con cui lo strato di un PDF marca il trattino di fine riga vale un trattino
    SPEZZATA_02 = con_font(riga("the measure\x02", 0.70) + riga("ment of heat flux", 0.72)
                           + riga("and the measurement of heat flux", 0.76))
    # lo stesso testo in due posti, il secondo in un font che una riga della tabella legge in un altro modo: la
    # tabella non sceglie fra due posti che lo strato porta tali e quali
    DUE_FONT = con_font(riga("the sum of all", 0.30)) + con_font(riga("the sum of all", 0.40), "Altro")
    # un segno che non e' un trattino distingue ancora: un punto contro un trattino fra due cifre
    PUNTO = con_font(riga("range 1-2 mm", 0.70) + riga("range 1.2 mm", 0.76))
    # una lettera modificatrice che e' una lettera vera distingue la parola
    OKINA = con_font(riga("Hawai\u02bbi and Hawaii", 0.30))
    ZONA = [0.05, 0.6, 0.95, 0.8]
    TAB = [["AdvPS4721B4", "s", "σ"]]
    CASI_POSTO = [
        (CARON, "P. Novakoš and R. Bruni", None, None, [6, 29, "PNovakosandRBruni"]),
        (DUE, "±1 °C and", ZONA, None, [13, 19, "1Cand"]),
        (SIGMA, "surface, σ is the Stefan", None, TAB, [0, 23, "surfacesistheStefan"]),
        (SIGMA, "surface, σ is the Stefan", None, None, None),
        (UGUALI, "±1 °C and", ZONA, None, None),
        (INTEGRALE, "T = C1 ∫ exp(-u2) du + Ts", None, [["Symbol", "∫", "T"]], [0, 24, "TC1expu2duTs"]),
        (SPEZZATA, "measurement of heat", ZONA, None, None),
        (DUE_COLONNE, "measurement of heat", ZONA, None, None),
        (COMPOSTA, "well-known effect", ZONA, None, None),
        (SPEZZATA_02, "measurement of heat", ZONA, None, None),
        (DUE_FONT, "the sum of all", None, [["Altro", "s", "σ"]], None),
        (PUNTO, "range 1.2 mm", ZONA, None, [12, 23, "range12mm"]),
        (OKINA, "Hawai\u02bbi", None, None, [0, 6, "Hawai\u02bbi"]),
    ]
    f_posto = t / "posto.json"
    f_posto.write_text(json.dumps([c[:4] for c in CASI_POSTO], ensure_ascii=False), encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_POSTO, str(QUI), str(f_posto)], capture_output=True,
                        env=ambiente(t / "sei-ter"))
    try:
        posto_f = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        posto_f = []
    controlla("posto esatto: un segno staccato dalla sua lettera non rompe la fila delle lettere; di due posti con le "
              "stesse lettere nella zona vale quello che porta gli stessi segni del testo, e un codice senza segno "
              "vale un segno qualunque; una lettera che lo strato scrive con un'altra si ritrova con la tabella dei "
              "simboli, e senza la tabella no; due posti con le stesse lettere e gli stessi segni restano incerti; "
              "un testo che lo strato porta tale e quale tiene il suo posto anche con una riga sbagliata della tabella; "
              "un trattino non decide fra due posti, ne' quello di una parola spezzata a fine riga, anche con "
              "un'altra colonna accanto o scritto con il codice dello strato, ne' quello di una parola composta, e un "
              "punto si'; la tabella non sceglie fra due posti che lo strato porta tali e quali; una lettera "
              "modificatrice che non e' un accento resta una lettera",
              posto_f == [c[4] for c in CASI_POSTO],
              json.dumps(posto_f, ensure_ascii=False) + "\n" + (rv.stdout + rv.stderr).decode("utf-8", "replace")[-1500:])

    # --- la tabella dei simboli per sezione: in un libro vale intera in ogni sezione, come la verifica la applica
    c_simboli = t / "libro"
    (c_simboli / "_raw").mkdir(parents=True)
    (c_simboli / "_raw" / "simboli.csv").write_text(
        "font;carattere;codice;vale;stato;conferma;chi;occorrenze;letture_C;letture_B;esempio;sezioni\n"
        'Symbol;∫;U+222B;T;proposta;;;7;;;;["05-uno"]\n'
        'Greco;s;U+0073;σ;proposta;;;3;;;;["09-due", "05-uno"]\n'
        'Greco;l;U+006C;λ;proposta;no;Ada;3;;;;["09-due"]\n'
        'Greco;m;U+006D;μ;da decidere;;;3;;;;["09-due"]\n'
        'Solo;e;U+0065;ε;proposta;;;2;;;;["-"]\n'
        'Confermata;k;U+006B;κ;proposta;si;Ada;2;;;;["09-due"]\n'
        "Nessuna;d;U+0064;Δ;proposta;;;2;;;;\n", encoding="utf-8")
    (c_simboli / "monca" / "_raw").mkdir(parents=True)
    (c_simboli / "monca" / "_raw" / "simboli.csv").write_text(
        "font;carattere;codice;stato;conferma;sezioni\n" 'Greco;s;U+0073;proposta;;["-"]\n', encoding="utf-8")
    # un campo fra virgolette aperte e mai chiuse, piu' lungo di quanto il lettore delle tabelle accetta
    (c_simboli / "rifiutata" / "_raw").mkdir(parents=True)
    (c_simboli / "rifiutata" / "_raw" / "simboli.csv").write_text(
        "font;carattere;codice;vale;stato;conferma;sezioni\n" 'Greco;s;U+0073;σ;proposta;"' + "x" * 140000 + "\n",
        encoding="utf-8")
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SIMBOLI, str(QUI), str(c_simboli), "05-uno", "09-due",
                         ""], capture_output=True, env=ambiente(t / "sei-quater"))
    try:
        simboli_f = json.loads(rv.stdout.decode("utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        simboli_f = []
    controlla("tabella dei simboli per sezione: una proposta e una riga confermata valgono in ogni sezione, perche' la "
              "verifica applica intera la tabella decisa sulla somma delle sezioni; una riga rifiutata o da decidere "
              "non vale; senza il file, con una colonna che manca o con un campo che il lettore delle tabelle "
              "rifiuta, la tabella e' vuota",
              simboli_f == [["T", "Δ", "ε", "κ", "σ"]] * 3 + [[], [], []],
              json.dumps(simboli_f, ensure_ascii=False) + "\n" + (rv.stdout + rv.stderr).decode("utf-8", "replace")[-1500:])

    # --- la pagina in node: i tasti della voce «(non presente)», il messaggio che li nomina, il clic sul ritaglio
    f_due = t / "due-voci.json"
    f_due.write_text(json.dumps([{"voce": "ta", "documento": "gamma-2022-libro", "sezione": "", "pagina": "1",
                                  "riga": "3", "testo": "the word alfa here", "segno": "", "n": "1", "ritaglio": ""},
                                 {"voce": "tb", "documento": "gamma-2022-libro", "sezione": "", "pagina": "1",
                                  "riga": "", "testo": "(non presente)", "segno": "", "n": "2", "ritaglio": ""}]),
                     encoding="utf-8")
    f_html = t / "due-voci.html"
    rv = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PAGINA, str(QUI), str(f_due), str(f_html)],
                        capture_output=True, env=ambiente(t / "sette"))
    node = shutil.which("node")
    if not node:
        # come in prova_controllo.py: senza node la prova non gira, e non conta ne' come passata ne' come caduta
        print("nota  la prova della pagina in node non gira: node non c'e'", flush=True)
    else:
        giro = t / "giro-taratura.js"
        giro.write_text(GIRO_TARATURA, encoding="utf-8")
        g = subprocess.run([node, str(giro), str(f_html)], capture_output=True) if f_html.exists() else None
        try:
            o = json.loads(g.stdout.decode("utf-8")) if g and g.returncode == 0 else {}
        except ValueError:
            o = {}
        controlla("in node la voce di testo ha i tasti «È corretto» e «È sbagliato, riscrivo il testo», la voce «(non presente)» «Sì» "
                  "e «No» con la sua domanda; senza testo il messaggio nomina il tasto «Sì»",
                  o.get("prima", [None])[:2] == ["È corretto", "È sbagliato, riscrivo il testo"]
                  and o.get("seconda", [None])[:2] == ["Sì", "No"]
                  and (o.get("seconda") or ["", "", ""])[2].startswith("Il testo del PDF scritto sotto il ritaglio manca nel .md.")
                  and o.get("errore") == "Scrivi il testo, oppure scegli «Sì».",
                  json.dumps(o, ensure_ascii=False) + "\n" + ((rv.stdout + rv.stderr)
                                                             + (g.stdout + g.stderr if g else b"")).decode("utf-8", "replace")[-1500:])
        controlla("in node «descrivo il problema» c'e' nella voce di testo, dove dice che si registra un errore dei "
                  "giudici e non che la voce resta aperta, e non c'e' nella voce «(non presente)», che si risponde con "
                  "«Sì» e «No»",
                  [x[0] for x in o.get("descrivo") or []] == [False, True]
                  and o["descrivo"][0][1] == "Si registra come errore dei giudici, con la tua descrizione: la taratura "
                                             "non corregge il .md.", json.dumps(o, ensure_ascii=False))
        controlla("in node un clic sul ritaglio lo mostra a grandezza vera e un altro lo riporta; la voce dopo riparte "
                  "dal ritaglio stretto, e i tasti tornano i loro",
                  o.get("vera") == ["no", False, "si", "no"] and o.get("di_nuovo") == ["È corretto", "no"],
                  json.dumps(o, ensure_ascii=False))

    # --- pagina
    rc, out = lancia(L1, "pagina", "--seme", "7")
    V = voci_della_pagina(L1)
    html = (L1 / "_taratura" / "pagina-taratura.html").read_text(encoding="utf-8")
    controlla("pagina: tutte le 300 voci, con la parte, la domanda e il posto con documento e pagina",
              rc == 0 and len(V) == 300 and all(v["parte"] == PARTE and v["domanda"] == "È come nel ritaglio?"
                                                 for v in V)
              and [v["codice"].split(":")[:2] for v in V] == [["c", r["voce"]] for r in C1]
              and all(v["codice"].count(":") == 2 for v in V)
              and all(v["posto"].startswith(r["documento"] + (f" / {r['sezione']}" if r["sezione"] else "")
                                            + f" · p. {r['pagina']}") for v, r in zip(V, C1))
              and all(v["md"] == r["mostra"] and v["dove"] == r["segno"] for v, r in zip(V, C1))
              and any(r["mostra"] != r["testo"] for r in C1), out)
    controlla("pagina: i ritagli incorporati, e il commento finale nomina taratura.py registra",
              all((v["immagine"] or "").startswith("data:image/png;base64,") for v in V)
              and "taratura.py registra --seme 7" in html and "controllo.py rispondi-pagina" not in html
              and "come si usa:" in out and "taratura.py registra --seme 7 --file" in out, out)

    # --- registra e stato, con zero errori: 150 chiusure giuste, e una risposta ripetuta
    giuste = [{"codice": v["codice"], "esito": "corretto", "testo": "", "nota": ""} for v in V[:150]]
    f = risposte(L1, "zero.json", giuste + [giuste[0]])
    rc, out = lancia(L1, "registra", "--seme", "7", "--file", str(f))
    controlla("registra: 150 chiusure giuste, la risposta ripetuta non si riscrive",
              rc == 0 and "registrate: 150" in out and "gia' registrate, non riscritte: 1" in out
              and "restano 150 voci da rivedere" in out, out)
    rc, out = lancia(L1, "stato", "--seme", "7")
    atteso = f"{(1 - 0.05 ** (1 / 150)) * 100:.1f}%"
    controlla("stato con zero errori: riviste 150, errori 0, limite superiore circa 3/n (" + atteso + ")",
              rc == 0 and "riviste 150, da rivedere 150" in out and "errori: 0" in out
              and f"una coda): {atteso}" in out and atteso == "2.0%", out)
    rc, out = lancia(L1, "pagina", "--seme", "7")
    V2 = voci_della_pagina(L1)
    controlla("pagina: le voci gia' registrate non entrano",
              rc == 0 and [v["codice"] for v in V2] == [v["codice"] for v in V[150:]]
              and "gia' registrate, e fuori dalla pagina: 150" in out, out)

    # --- registra e stato, con un errore
    # una voce il cui testo mostrato e' allargato: la persona scrive il testo mostrato, non il tratto chiuso
    uguale = next(v for v in V2[2:] if "NONTROVA" not in v["md"] and "/ 01-primo" in v["posto"])
    f = risposte(L1, "uno.json", [
        {"codice": V2[0]["codice"], "esito": "sbagliato", "testo": "the ward altro here", "nota": "si legge ward"},
        {"codice": uguale["codice"], "esito": "sbagliato", "testo": "  " + uguale["md"] + " ", "nota": ""},
        {"codice": V2[1]["codice"], "esito": "commento", "testo": "non so", "nota": ""},
        {"codice": V2[1]["codice"], "esito": "sbagliato", "testo": "due\nrighe", "nota": ""},
        {"codice": "c:tnonce", "esito": "corretto", "testo": "", "nota": ""},
        {"codice": V[0]["codice"], "esito": "sbagliato", "testo": "dopo", "nota": ""}])
    rc, out = lancia(L1, "registra", "--seme", "7", "--file", str(f))
    controlla("registra: un errore e un testo uguale a quello mostrato; rifiutati il commento, le due righe e la voce "
              "che non c'e'; la voce gia' registrata non cambia",
              rc == 1 and "registrate: 2" in out and "rifiutate: 3" in out and "errori dei giudici trovati ora: 1" in out
              and "la persona vede «the ward altro here»" in out and "testo uguale a quello mostrato" in out
              and "gia' registrate, non riscritte: 1" in out, out)
    with open(L1 / "_taratura" / "esiti-7.csv", encoding="utf-8-sig", newline="") as h:
        es = list(csv.DictReader(h, delimiter=";"))
    primo = next(e for e in es if e["voce"] == V2[0]["codice"][2:].split(":")[0])
    controlla("esiti-7.csv: rivista, errore, testo della persona, nota, quando",
              len(es) == 152 and primo["errore"] == "sì" and primo["testo"] == "the ward altro here"
              and primo["nota"] == "si legge ward" and primo["quando"] and primo["rivista"].endswith(primo["codice"])
              and next(e for e in es if e["voce"] == V[0]["codice"][2:].split(":")[0])["errore"] == "no"
              and next(e for e in es if e["voce"] == uguale["codice"][2:].split(":")[0])["errore"] == "no", es[-2:])
    con_mostra = next(e for e in es if e["voce"] == uguale["codice"][2:].split(":")[0])
    controlla("esiti-7.csv: ogni esito tiene il testo che la pagina ha mostrato, anche dove e' allargato",
              con_mostra["mostra"] == uguale["md"] and con_mostra["mostra"].endswith("s")
              and primo["mostra"] == next(r for r in C1 if r["voce"] == primo["voce"])["mostra"], con_mostra)
    rc, out = lancia(L1, "stato", "--seme", "7")
    atteso = f"{limite_esatto(1, 152) * 100:.1f}%"
    controlla("stato con un errore: riviste 152, errori 1, limite esatto di Clopper-Pearson (" + atteso + ")",
              rc == 0 and "riviste 152, da rivedere 148" in out and "errori: 1" in out
              and f"una coda): {atteso}" in out and "la persona vede «the ward altro here»" in out, out)
    # --- una descrizione: la persona dice che la chiusura e' sbagliata senza riscrivere il testo. E' un errore dei
    # giudici, con le sue parole; senza parole si rifiuta
    f = risposte(L1, "descritto.json", [
        {"codice": V2[1]["codice"], "esito": "descritto", "testo": "manca un segno", "nota": ""},
        {"codice": V2[2]["codice"], "esito": "descritto", "testo": " ", "nota": ""}])
    rc, out = lancia(L1, "registra", "--seme", "7", "--file", str(f))
    with open(L1 / "_taratura" / "esiti-7.csv", encoding="utf-8-sig", newline="") as h:
        descritto = next((e for e in csv.DictReader(h, delimiter=";")
                          if e["voce"] == V2[1]["codice"][2:].split(":")[0]), {})
    controlla("registra: una descrizione e' un errore dei giudici con le parole della persona; senza parole si rifiuta",
              rc == 1 and "registrate: 1" in out and "rifiutate: 1" in out and "«descritto» senza il testo" in out
              and (descritto.get("errore"), descritto.get("testo"), descritto.get("descrizione"))
              == ("sì", "", "manca un segno"), out)
    rc_s, out_s = lancia(L1, "stato", "--seme", "7")
    dice = "la persona descrive il problema, senza il testo giusto: «manca un segno»"
    controlla("registra e stato dicono di una descrizione che la persona descrive il problema, non che vede quel testo",
              dice in out and dice in out_s and "la persona vede «descritto" not in out + out_s
              and "la persona vede «the ward altro here»" in out_s, out + out_s)
    # la descrizione si riconosce dalla sua colonna, non da come comincia il testo: un file di esiti scritto prima della
    # colonna si legge, e un testo che comincia per «descritto:» resta il testo che la persona vede
    f_es = L1 / "_taratura" / "esiti-7.csv"
    with open(f_es, encoding="utf-8-sig", newline="") as h:
        di_prima = [{k: v for k, v in e.items() if k != "descrizione"} for e in csv.DictReader(h, delimiter=";")]
    for e in di_prima:
        if e["voce"] == descritto.get("voce"):
            e["testo"] = "descritto: x"
    with open(f_es, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(di_prima[0]), delimiter=";")
        w.writeheader()
        w.writerows(di_prima)
    rc_v, out_v = lancia(L1, "stato", "--seme", "7")
    controlla("stato legge un file di esiti senza la colonna della descrizione, e un testo che comincia per "
              "«descritto:» resta il testo che la persona vede",
              rc_v == 0 and "la persona vede «descritto: x»" in out_v and "descrive il problema" not in out_v, out_v)
    # --- registra e stato sul testo che la pagina mostrava: un elenco a parte, con un altro seme
    rc, out = con_i_finti(L1, "estrai", "--n", "60", "--seme", "9")
    E9 = [r for r in elenco(L1, 9) if r["sezione"] == "01-primo" and "NONTROVA" not in r["testo"]
          and r["mostra"] == r["testo"] + "s"]
    # la pagina mostra il testo di E9[2]; poi il .md cambia e ritagli riscrive l'elenco e rifa' la pagina; la persona
    # risponde sulla pagina di prima, con il testo che mostrava. E9[3] risponde come una pagina che non porta
    # l'impronta nel codice, e mostrava il tratto chiuso
    lancia(L1, "pagina", "--seme", "9")
    codici9 = {v["codice"][2:].split(":")[0]: v["codice"] for v in voci_della_pagina(L1)}
    f_md = L1 / "beta-2021-libro" / "01-primo.md"
    md_prima = f_md.read_bytes()
    righe_md = md_prima.decode("utf-8").split("\n")
    n2 = int(E9[2]["riga"]) - 1 if len(E9) > 3 else 0
    righe_md[n2] = righe_md[n2].replace(E9[2]["testo"] + "s", E9[2]["testo"] + "sss")
    f_md.write_bytes("\n".join(righe_md).encode("utf-8"))
    rc_r, out_r = con_i_finti(L1, "ritagli", "--seme", "9")
    cambiato = next((r["mostra"] for r in elenco(L1, 9) if len(E9) > 3 and r["voce"] == E9[2]["voce"]), "")
    f = risposte(L1, "nove.json", [
        # la pagina mostrava «…heres», e la persona scrive «…here»: e' un errore, non un testo uguale
        {"codice": codici9.get(E9[0]["voce"], ""), "esito": "sbagliato", "testo": E9[0]["testo"], "nota": ""},
        {"codice": codici9.get(E9[1]["voce"], ""), "esito": "sbagliato", "testo": "X" + E9[1]["mostra"][1:],
         "nota": ""},
        {"codice": codici9.get(E9[2]["voce"], ""), "esito": "sbagliato", "testo": E9[2]["mostra"], "nota": ""},
        {"codice": "c:" + E9[3]["voce"], "esito": "sbagliato", "testo": E9[3]["testo"], "nota": ""},
        {"codice": "c:" + E9[4]["voce"] + ":0000000000", "esito": "corretto", "testo": "", "nota": ""}])
    rc, out = lancia(L1, "registra", "--seme", "9", "--file", str(f))
    f_md.write_bytes(md_prima)
    with open(L1 / "_taratura" / "esiti-9.csv", encoding="utf-8-sig", newline="") as h:
        es9 = {e["voce"]: e for e in csv.DictReader(h, delimiter=";")}
    rc2, out2 = lancia(L1, "stato", "--seme", "9")
    controlla("registra: ogni differenza dal testo che la pagina mostrava e' un errore dei giudici, anche nella parola "
              "che il registro taglia; un'impronta che non si ritrova si rifiuta; stato conta i due errori e li dice "
              "con il testo mostrato",
              len(E9) >= 5 and rc == 1 and "errori dei giudici trovati ora: 2" in out
              and "il testo che la pagina mostrava non si ritrova: ne' nell'elenco ne' in mostrati.json" in out
              and E9[4]["voce"] not in es9
              and es9.get(E9[0]["voce"], {}).get("errore") == "sì"
              and es9.get(E9[1]["voce"], {}).get("errore") == "sì"
              and rc2 == 0 and "errori: 2" in out2
              and f"mostrato «{E9[0]['mostra']}», la persona vede «{E9[0]['testo']}»" in out2, out + "\n" + out2)
    controlla("registra: dopo ritagli con il .md cambiato, la risposta alla pagina di prima si giudica sul testo che "
              "quella pagina mostrava, che gli esiti tengono, e l'uscita lo dice; una risposta senza l'impronta si "
              "giudica sulla finestra del registro, che le pagine di prima mostravano",
              len(E9) > 3 and es9.get(E9[2]["voce"], {}).get("errore") == "no"
              and es9.get(E9[2]["voce"], {}).get("mostra") == E9[2]["mostra"]
              and cambiato == E9[2]["testo"] + "sss" and "testo mostrato diverso da quello dell'elenco" in out
              and es9.get(E9[3]["voce"], {}).get("errore") == "no"
              and es9.get(E9[3]["voce"], {}).get("mostra") == E9[3]["testo"], out_r + "\n" + out)
    f_m = L1 / "_taratura" / "mostrati.json"
    tenuto = f_m.read_bytes()
    f_m.write_bytes(b"{ rotto")
    rc_m, out_m = lancia(L1, "pagina", "--seme", "9")
    controlla("pagina: un mostrati.json che non si legge ferma, e il file resta com'era",
              rc_m != 0 and "mostrati.json non si legge" in out_m and f_m.read_bytes() == b"{ rotto", out_m)
    pagina_prima = (L1 / "_taratura" / "pagina-taratura.html").read_bytes()
    f_m.write_bytes(b"[]")
    rc_l, out_l = lancia(L1, "pagina", "--seme", "9")
    controlla("pagina: un mostrati.json che non porta un oggetto ferma, e la pagina sul disco resta quella di prima",
              rc_l != 0 and "non porta un oggetto" in out_l and f_m.read_bytes() == b"[]"
              and (L1 / "_taratura" / "pagina-taratura.html").read_bytes() == pagina_prima, out_l)
    f_m.write_bytes(tenuto)
    controlla("pagina, registra e stato non scrivono niente nelle cartelle dei documenti",
              fotografia(L1) == foto[L1])

print(f"PROVE DI TARATURA: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

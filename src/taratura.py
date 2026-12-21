#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""taratura.py - la taratura dei giudici: una persona rivede un campione a caso delle loro chiusure.

Perche' esiste. I giudici chiudono da soli i punti su cui leggono la stessa cosa (giudici.py li firma
«giudici N/N»), e nessuna persona li vede. Per dire quanto ci si puo' fidare di cio' che chiudono, una
persona rivede un campione estratto a caso fra le chiusure di tutti i documenti, e il programma dice
quanti errori ha trovato e il limite superiore del tasso d'errore. La taratura si fa in due tempi: un
primo campione, poi, se il risultato lo consiglia, uno piu' grande con lo stesso seme, che contiene il
primo; le chiusure gia' riviste contano nel secondo.

Il programma non tocca ne' i registri ne' i .md, e non scrive niente nelle cartelle dei documenti:
tutto cio' che scrive sta in <lavoro>/_taratura. Un errore trovato si riporta, e lo corregge la persona
con gli strumenti che ci sono (revisione.py annulla, poi il controllo del documento).

Uso:
  python taratura.py estrai [--n 150] [--seme 1]
       raccoglie da ogni documento della cartella di lavoro - gli articoli e le sezioni dei libri, come
       li elenca mattino.py - le righe del registro chiuse dai giudici, con il criterio della parte dei
       giudici del campione di verifica.py (Verifica.chiusure_dei_giudici): la firma «giudici N/N», un
       esito valido, e un punto fra quelli di oggi oppure una correzione entrata nel .md. Il testo da
       rivedere e' il «dopo» se i giudici hanno corretto, altrimenti il pezzo del .md. Le chiusure si
       ordinano per documento, sezione e codice, se ne estrae una permutazione con il seme, e si
       prendono le prime n: con lo stesso seme e le stesse chiusure l'estrazione e' sempre la stessa, e
       le prime 150 di --n 300 sono quelle di --n 150. Un elenco che c'e' gia' resta com'e', e si
       allunga con le chiusure che seguono nella permutazione fino a n.
       Scrive <lavoro>/_taratura/taratura-<seme>.csv e un ritaglio per voce in _taratura/ritagli/. Il
       testo che la pagina mostra (colonna «mostra») e' il pezzo del registro allargato a parole e
       formule intere nel .md di adesso, con la funzione che giudici.py usa per dare il pezzo ai giudici,
       e per un punto di formula il blocco intero. Dove i giudici hanno scelto fra il prima e il dopo di
       una proposta ne hanno visto meno, i due pezzi con una parola per parte; e un .md cambiato dopo di
       loro porta il testo di adesso. Ogni errore nel testo mostrato conta comunque fra i loro: dove hanno
       visto meno il tasso puo' risultare piu' alto del vero; dove il .md e' stato corretto dopo di loro
       un loro errore non si vede piu', e il tasso puo' risultare piu' basso. Gli esiti tengono il testo mostrato per chi
       rivede gli errori. Il registro porta una finestra che puo' cominciare a meta' di una parola, e il
       codice della voce viene da quella, e non cambia. Senza gli asterischi del corsivo e del grassetto,
       e di un collegamento il solo testo: sono segni del .md, non lettere della pagina.
       Il ritaglio ha un segno solo, il giallo, senza la riga rossa, e solo dove e' esatto: sulle
       lettere del testo mostrato, quando la pagina le porta in un posto solo - tali e quali, o lette
       con la tabella dei simboli del documento dove lo strato scrive una lettera per un'altra; fra
       piu' posti con le stesse lettere vale quello che porta gli stessi segni del testo. Altrimenti
       mostra senza segni la zona del punto, cioe' la scatola che la verifica ha misurato o la zona
       cercata sulle lettere, e la frase lo dice. E' largo almeno quanto la colonna di testo della
       pagina del PDF; se il posto non si trova, e' la pagina intera. Per una voce «(non presente)»
       la frase riporta il testo del PDF che il .md non porta, e il ritaglio e' la meta' della pagina
       che porta il punto: una testata o un piede di pagina si riconosce dal posto.
  python taratura.py ritagli [--seme 1]
       rifa' i ritagli delle voci di taratura-<seme>.csv, e poi la pagina: le voci e il loro ordine non
       cambiano, e l'elenco si riscrive solo nel ritaglio, nella frase e nel testo mostrato delle voci
       dove cambiano: un elenco che non porta la colonna del testo mostrato la riceve cosi'.
  python taratura.py pagina [--seme 1]
       scrive <lavoro>/_taratura/pagina-taratura.html con il modello di controllo.py pagina: una voce
       per schermata, «È come nel ritaglio?», il ritaglio incorporato, il documento e la pagina; una voce
       di formula porta anche il suo LaTeX, che la pagina disegna sopra il testo, e cosi' un testo
       che porta formule, con il testo e le formule in fila; una voce «(non
       presente)» chiede se il testo che manca e' una testata o un piede di pagina, con «Sì» e «No». Le voci
       gia' registrate non entrano; oltre i 15 MB entrano le prime che ci stanno, e le altre vanno in una
       pagina dopo. Aggiunge a <lavoro>/_taratura/mostrati.json il testo che la pagina mostra di ogni
       voce, per impronta: registra giudica ogni risposta sul testo della sua pagina, e senza quel file
       le risposte a una pagina fatta prima di un ritagli si rifiutano. Stampa come pubblicarla.
  python taratura.py registra [--seme 1] --file <risposte.json>
       legge le risposte della pagina, una lista di {codice, esito, testo, nota} come rispondi-pagina di
       controllo.py, e le scrive in <lavoro>/_taratura/esiti-<seme>.csv: «corretto» e' una chiusura
       giusta, «sbagliato» con il testo che la persona vede e' un errore, e cosi' «descritto», con le
       parole con cui la persona descrive il problema senza riscrivere il testo. La risposta si giudica sul
       testo che la sua pagina mostrava, che il codice della voce dice con un'impronta. Una voce gia'
       registrata non si riscrive.
  python taratura.py stato [--seme 1]
       stampa quante chiusure sono riviste, quanti errori, e il limite superiore al 95% del tasso
       d'errore (Clopper-Pearson, una coda: con zero errori circa 3/n).
"""
import argparse
import csv
import datetime
import hashlib
import re
import json
import random
import shutil
import sys
import types
import unicodedata
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from luoghi import LAVORO  # noqa: E402
import controllo as C  # noqa: E402
import mattino  # noqa: E402

CARTELLA = LAVORO / "_taratura"
N = 150
SEME = 1
PARTE = "T · taratura dei giudici"
DOMANDA = "È come nel ritaglio?"
CHIEDI = "Scrivi il testo che vedi sulla pagina."
CAMPI = ["n", "voce", "documento", "sezione", "codice", "pagina", "riga", "testo", "ritaglio", "esito_giudici", "chi",
         "segno", "mostra"]
# «mostra» e' il testo che la pagina ha mostrato alla persona: l'elenco lo riscrive quando si rifanno i ritagli, e
# l'esito tiene quello che la persona ha giudicato
# (la descrizione sta in una colonna sua, in coda: il testo e' il solo testo che la persona vede, e un file di esiti
# scritto prima della colonna si legge com'e', con la descrizione vuota)
CAMPI_ESITI = ["voce", "rivista", "documento", "sezione", "codice", "errore", "testo", "nota", "quando", "mostra",
               "descrizione"]
# la pagina intera, quando il tratto non si ritrova, si rende piu' piccola dei ritagli: entra anche lei nella pagina
SCALA_PAGINA = 1.5
# il testo che verifica.py scrive per il .md di un punto che il .md non porta: nella pagina non c'e', e non si cerca
NON_PRESENTE = "(non presente)"
# i segni della taratura: il solo giallo, senza la riga rossa, e solo dove e' esatto. Sta sulle lettere del testo
# mostrato quando la pagina le porta in un posto solo, come lo sceglie posto_esatto; altrimenti il ritaglio mostra
# la zona del punto senza segni, perche' un giallo largo o spostato confonde piu' di nessun giallo
GIALLO_SUL_TESTO = "Nel ritaglio il giallo segna il testo da controllare, quello sotto «Il .md dice»."
SENZA_GIALLO = ("Il ritaglio mostra la zona del punto, senza il giallo, perché il programma non ha ritrovato il testo "
                "lettera per lettera: cerca nel ritaglio il testo sotto «Il .md dice»; se non c'è, cercalo a pagina {p} "
                "del PDF.")
FORMULA_SENZA_GIALLO = ("Il ritaglio mostra la zona della formula, senza il giallo: confrontala con quella sotto "
                        "«Il .md dice».")
CHE_MANCA = "Il testo del PDF che il .md non porta è «{pdf}»."
CHE_MANCA_IN_GIALLO = " Nel ritaglio è in giallo."
# una voce «(non presente)»: i giudici hanno detto che il .md fa bene a non portare il testo che il PDF ha in quel punto
DOMANDA_NON_PRESENTE = ("Il testo del PDF scritto sotto il ritaglio manca nel .md. È una testata, un piè di pagina "
                        "o un numero di pagina, che nel .md non vanno?")
CHIEDI_NON_PRESENTE = "Scrivi il testo che deve stare nel .md."
# il margine attorno alla scatola del punto, in frazioni dell'altezza della pagina: circa due righe di testo, perche'
# si veda che cosa sta sopra e sotto il giallo
MARGINE_SCATOLA = 0.03
META_SOPRA = (" Il ritaglio è la metà di sopra della pagina: guarda se il testo è una testata, che nel .md non va.")
META_SOTTO = (" Il ritaglio è la metà di sotto della pagina: guarda se il testo è un piè di pagina, che nel .md non "
              "va.")
COME_SI_PUBBLICA = ("Si pubblica il file come artifact con capabilities: {{db: {{}}, comments: {{}}}} e lo si apre alla "
                    "persona; non si risponde al posto suo. Quando arriva il commento «CONTROLLO FINITO», o la persona "
                    "scrive «fatto» in chat, si legge la raccolta «risposte» della base dati dell'artifact, la si scrive "
                    "in un file JSON come lista di {{codice, esito, testo, nota}}, e si lancia taratura.py registra "
                    "--seme {seme} --file <quel file>; poi taratura.py stato --seme {seme}. La taratura non corregge "
                    "niente: gli errori che registra stampa si portano alla persona.")


def ferma(messaggio: str):
    raise SystemExit("TARATURA - " + messaggio)


def elenco_f(seme: int) -> Path:
    return CARTELLA / f"taratura-{seme}.csv"


def esiti_f(seme: int) -> Path:
    return CARTELLA / f"esiti-{seme}.csv"


def leggi(f: Path) -> list[dict]:
    if not f.exists():
        return []
    try:
        with open(f, encoding="utf-8-sig", newline="") as h:
            return list(csv.DictReader(h, delimiter=";", strict=True))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        ferma(f"{f} non si legge ({type(e).__name__}: {e}): va guardato a mano")


def scrivi(f: Path, campi: list[str], righe: list[dict]):
    """Il CSV nella forma degli altri del progetto - UTF-8 con la firma, il punto e virgola -, scritto accanto e poi
    sostituito: un errore a meta' lascia il file di prima."""
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + ".nuovo")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(righe)
    perche = C.sostituisci_con_attese(tmp, f)
    if perche:
        ferma(perche)


def codice_voce(documento: str, sezione: str, codice: str, testo: str) -> str:
    """Il codice della voce: lo stesso per la stessa chiusura, con qualunque seme. Porta il testo, perche' una riga
    annullata e richiusa dai giudici con un altro testo e' un'altra chiusura."""
    return "t" + hashlib.sha1(f"{documento}|{sezione}|{codice}|{testo}".encode("utf-8")).hexdigest()[:10]


def dove(r: dict) -> str:
    return r["documento"] + (f" / {r['sezione']}" if r.get("sezione") else "")


# ---------------------------------------------------------------- estrai

# una formula fra «$» o fra «$$», come la riconosce verifica.DOLLARO: scritta qui perche' la pagina si compone anche
# senza la verifica, che vuole le librerie dei PDF
FORMULA_FRA_DOLLARI = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", re.S)
ENFASI_CHE_APRE = re.compile(r"(?<![\w*\\])\*{1,3}(?=[^\s*])")
ENFASI_CHE_CHIUDE = re.compile(r"(?<=[^\s*\\])\*{1,3}(?![\w*])")


# un collegamento del Markdown, «[testo](indirizzo)», intero: sulla pagina si legge il solo testo
COLLEGAMENTO = re.compile(r"\[([^\[\]]+)\]\((?:[^()\s]|\([^()\s]*\))+\)")


def senza_enfasi(testo: str) -> str:
    """Il testo senza i segni che sono del Markdown e non della pagina, che la persona che confronta con il ritaglio non
    vede: gli asterischi che aprono e chiudono il corsivo e il grassetto, e di un collegamento intero,
    «[testo](indirizzo)», tutto fuorche' il testo. Dentro una formula fra «$» un asterisco e' un segno della formula e
    resta; resta anche un asterisco fra due spazi, o fra due lettere, e un collegamento tagliato a meta'."""

    def pulito(t: str) -> str:
        return ENFASI_CHE_CHIUDE.sub("", ENFASI_CHE_APRE.sub("", COLLEGAMENTO.sub(lambda m: m.group(1), t)))
    out, k = [], 0
    for f in FORMULA_FRA_DOLLARI.finditer(testo):
        out += [pulito(testo[k:f.start()]), f.group(0)]
        k = f.end()
    out.append(pulito(testo[k:]))
    return "".join(out)


def testo_mostrato(blocchi: list[str], inizi: list[int], r: dict, testo: str) -> str:
    """Il testo della voce come la pagina lo mostra: quello di testo_nel_blocco, senza i segni del corsivo."""
    t = testo_nel_blocco(blocchi, inizi, r, testo)
    return t if t.strip() == NON_PRESENTE else senza_enfasi(t)


def testo_nel_blocco(blocchi: list[str], inizi: list[int], r: dict, testo: str) -> str:
    """Il testo che la pagina della taratura mostra. Il registro porta una finestra del .md, che puo' cominciare a
    meta' di una parola; ai giudici che trascrivono va il pezzo allargato a parole e formule intere
    (giudici.finestra_md), e per un punto di formula il blocco intero: qui lo stesso, con la stessa funzione, sul .md
    di adesso, perche' la persona non giudichi un pezzo di parola. Per la scelta fra il prima e il dopo di una
    proposta i giudici vedono meno, e il testo mostrato e' piu' largo di quello che hanno visto. I blocchi sono quelli della verifica, separati da
    una riga vuota, e inizi dice a quale riga del .md comincia ciascuno. Il pezzo si cerca nel blocco della riga del
    registro e, se li' non si ritrova, nel solo blocco che lo porta; se non si ritrova, resta il pezzo com'e'."""
    import giudici as G
    if not testo.strip() or testo.strip() == NON_PRESENTE:
        return testo
    try:
        n = int(r.get("riga") or 0)
    except ValueError:
        n = 0
    qui = [k for k, b in enumerate(blocchi) if inizi[k] <= n <= inizi[k] + b.count("\n")]
    altrove = [k for k, b in enumerate(blocchi) if testo.strip() in b]
    for k in qui + (altrove if len(altrove) == 1 else []):
        if (r.get("tipo") or "") == "formula" and testo.strip() in " ".join(blocchi[k].split()):
            return " ".join(blocchi[k].split())
        intero = G.finestra_md(blocchi[k], testo)
        if intero:
            return " ".join(intero.split())
    return testo


def scatola_di_oggi(punto: dict | None, pagina: int) -> tuple | None:
    """La scatola di un punto di oggi nel PDF, in frazioni della pagina, come la verifica la scrive nel suo file dei
    punti: quattro numeri, da sinistra in alto a destra in basso. None se il punto non c'e' piu', se sta in un'altra
    pagina o se la scatola non ha quella forma."""
    if not punto or (punto.get("pagina") is not None and str(punto.get("pagina")) != str(pagina)):
        return None
    b = punto.get("bbox")
    try:
        if isinstance(b, (list, tuple)) and len(b) == 4:
            x0, y0, x1, y1 = (float(x) for x in b)
            if 0 <= x0 < x1 <= 1.001 and 0 <= y0 < y1 <= 1.001:
                return x0, y0, x1, y1
    except (TypeError, ValueError):
        pass
    return None


def blocchi_del_md(f: Path) -> tuple[list[str], list[int]]:
    """I blocchi del .md come li divide la verifica, separati da una riga vuota, e la riga a cui comincia ciascuno;
    vuoti se il file non si legge."""
    try:
        blocchi = f.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
    except OSError:
        blocchi = []
    inizi, riga_md = [], 1
    for b in blocchi:
        inizi.append(riga_md)
        riga_md += b.count("\n") + 2
    return blocchi, inizi


def voce_della_chiusura(r: dict, blocchi: list[str], inizi: list[int], scatole: dict,
                        testo: str | None = None) -> dict:
    """Una chiusura dei giudici come la si mostra a una persona, dalla sua riga del registro: il testo che i giudici
    hanno fatto entrare nel .md, il dopo di una correzione, o che hanno confermato; il testo mostrato, allargato a
    parole e formule intere; la pagina, e la scatola del punto di oggi quando c'e'. scatole porta i punti di oggi per
    identificativo. Chi ha gia' fissato il testo da giudicare, come il campione quando estrae la voce, lo passa: il
    registro puo' essere cambiato dopo, e la risposta si registra sul testo che la voce porta."""
    import verifica as V
    esito = (r.get("esito") or "").strip().lower()
    if testo is None:
        testo = (r.get("dopo") if esito == "correggi" else r.get("md")) or ""
    testo = testo.replace("\n", " ")
    pagina = V.numero(r.get("pagina")) or 1
    return {"codice": r["id"], "pagina": str(pagina), "riga": r.get("riga") or "", "testo": testo,
            "mostra": testo_mostrato(blocchi, inizi, r, testo), "esito_giudici": esito,
            "chi": (r.get("chi") or "").strip(), "_r": r, "_scatola": scatola_di_oggi(scatole.get(r["id"]), pagina)}


def chiusure(lavoro: Path) -> tuple[list[dict], int, list[str]]:
    """Le chiusure dei giudici di tutti i documenti, ordinate per documento, sezione e codice; quanti documenti le
    portano; gli avvisi sui documenti che non si leggono, che non fermano gli altri."""
    import verifica as V
    pool, avvisi, documenti = [], [], set()
    for cart, sezione, f_ver in mattino.documenti(lavoro):
        suf = f"-{sezione}" if sezione else ""
        f_reg = cart / "_raw" / f"registro{suf}.csv"
        if not f_reg.exists():
            continue
        try:
            registro = mattino.leggi_registro(f_reg)
            punti = json.loads(f_ver.read_text(encoding="utf-8")).get("punti") or []
            if not isinstance(punti, list):
                raise ValueError("i punti non sono un elenco")
            punti = [p for p in punti if isinstance(p, dict) and "id" in p]
        except (mattino.RegistroFuoriForma, OSError, ValueError, AttributeError) as e:
            avvisi.append(f"{cart.name}{suf}: non si legge ({type(e).__name__}: {e}), resta fuori")
            continue
        blocchi, inizi = blocchi_del_md(cart / (f"{sezione}.md" if sezione else "testo.md"))
        scatole = {p["id"]: p for p in punti}
        for r in V.Verifica.chiusure_dei_giudici(types.SimpleNamespace(punti=punti), registro):
            v = voce_della_chiusura(r, blocchi, inizi, scatole)
            documenti.add((cart.name, sezione or ""))
            pool.append({**v, "documento": cart.name, "sezione": sezione or "",
                         "voce": codice_voce(cart.name, sezione or "", r["id"], v["testo"]), "_cart": cart})
    pool.sort(key=lambda x: (x["documento"], x["sezione"], x["codice"]))
    return pool, len(documenti), avvisi


def permutazione(pool: list[dict], seme: int) -> list[dict]:
    """Le chiusure in un ordine a caso fissato dal seme: le prime n sono il campione di n, e quelle di un campione
    piu' piccolo sono le prime di uno piu' grande."""
    return [pool[i] for i in random.Random(seme).sample(range(len(pool)), len(pool))]


def zone_del_documento(cart: Path, sezione: str, lette: dict) -> dict:
    """Le scatole dei punti che la verifica scrive accanto ai suoi ritagli (_raw/verifica-ritagli[-sezione]/_zone.json),
    lette una volta per documento; vuote se il file non c'e' o non si legge."""
    if (cart, sezione) not in lette:
        f = cart / "_raw" / ("verifica-ritagli" + (f"-{sezione}" if sezione else "")) / "_zone.json"
        try:
            z = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            z = {}
        lette[(cart, sezione)] = z if isinstance(z, dict) else {}
    return lette[(cart, sezione)]


class SenzaTaglio:
    """Il PDF come lo legge revisione.ritaglia, con un cambio solo: l'immagine della pagina non si taglia. ritaglia vi
    disegna i segni come sempre e la chiude con img.crop(riquadro).save(out); qui crop non taglia e save non scrive,
    e in prese restano il riquadro che ritaglia ha scelto, la pagina intera segnata e il suo crop vero. Il ritaglio
    della voce lo taglia poi un_ritaglio, con un riquadro che contiene anche quello di ritaglia."""

    def __init__(self, doc):
        self._doc = doc
        self.prese: list[tuple[tuple, object, object]] = []

    def __len__(self):
        return len(self._doc)

    def __getitem__(self, i):
        return _PaginaSenzaTaglio(self._doc[i], self.prese)


class _Delega:
    def __init__(self, dentro):
        self._dentro = dentro

    def __getattr__(self, nome):
        return getattr(self._dentro, nome)


class _PaginaSenzaTaglio(_Delega):
    def __init__(self, pagina, prese):
        super().__init__(pagina)
        self._prese = prese

    def render(self, *a, **k):
        return _ResaSenzaTaglio(self._dentro.render(*a, **k), self._prese)


class _ResaSenzaTaglio(_Delega):
    def __init__(self, resa, prese):
        super().__init__(resa)
        self._prese = prese

    def to_pil(self):
        img, prese = self._dentro.to_pil(), self._prese
        converti = img.convert

        def convert(*a, **k):
            pagina = converti(*a, **k)
            taglia = pagina.crop

            def crop(riquadro=None):
                prese.append((tuple(riquadro), pagina, taglia))
                return types.SimpleNamespace(save=lambda *a, **k: None)
            pagina.crop = crop
            return pagina
        img.convert = convert
        return img


def colonna(pg) -> tuple[float, float] | None:
    """Da dove a dove vanno, in frazioni della larghezza, i blocchi di testo della pagina: il primo e l'ultimo
    carattere che si vede, da sinistra a destra. None se la pagina non porta testo."""
    xs = [(pg.x0[k], pg.x1[k]) for k in range(len(pg.ch)) if pg.ch[k].strip()]
    if not xs:
        return None
    return min(a for a, _ in xs), max(b for _, b in xs)


def pagina_intera(doc, p: int, out: Path) -> str:
    """La pagina intera, senza segni, scritta in out; rende la frase che lo dice."""
    doc[p - 1].render(scale=SCALA_PAGINA).to_pil().convert("RGB").save(out)
    return (f"Il programma non ha ritrovato il tratto nella pagina: il ritaglio è la pagina {p} intera, senza segni. "
            f"Cerca il testo nella pagina.")


def simboli_del_documento(cart: Path, sezione: str, lette: dict) -> dict:
    """Che cosa vale un carattere che lo strato di testo scrive con un altro, per il font e il carattere del PDF: le
    righe della tabella dei simboli del documento (_raw/simboli.csv) che la verifica applica alla sezione data. In
    un libro la tabella e' una sola e si decide sulla somma delle sezioni: la verifica la applica intera a ogni
    sezione, e cosi' qui; dove una persona ha rifiutato l'esempio, vale il simbolo che vi ha scritto. Vuota se
    il file non c'e' o non si legge, anche per una colonna che manca o per un campo che il lettore delle tabelle
    rifiuta."""
    if ("simboli", cart, sezione) not in lette:
        import verifica as V
        try:
            righe = V.leggi_simboli(cart / "_raw" / "simboli.csv")
            tabella = {k: v for k, r in righe.items() if (v := V.valore_qui(r, sezione or "-")) is not None}
        except (OSError, ValueError, KeyError, csv.Error):
            tabella = {}
        lette[("simboli", cart, sezione)] = tabella
    return lette[("simboli", cart, sezione)]


def un_ritaglio(doc, cache: dict, v: dict, out: Path, appoggio: Path, zone: dict,
               avvisi: list[str] | None = None, simboli: dict | None = None) -> tuple[str, str]:
    """Il ritaglio della voce della taratura, con il suo percorso dentro la cartella della taratura, vuoto se non si e'
    scritto, e la frase che dice come e' segnato: e' ritaglio_della_chiusura. avvisi resta per chi chiama."""
    scritto, frase = ritaglio_della_chiusura(doc, cache, v, out, appoggio, zone, simboli=simboli)
    return (out.relative_to(CARTELLA).as_posix() if scritto else ""), frase


def ritaglio_della_chiusura(doc, cache: dict, v: dict, out: Path, appoggio: Path, zone: dict,
                            margine: float = 1.8, simboli: dict | None = None) -> tuple[bool, str]:
    """Il ritaglio di una chiusura dei giudici, scritto in out, e la frase che dice come e' segnato; il primo valore
    dice se il ritaglio si e' scritto. La voce porta la pagina, il codice del punto, il testo e il testo mostrato, la
    riga del registro (_r) e, se c'e', la scatola del punto di oggi (_scatola). Lo chiedono la taratura e la pagina
    del controllo, per le chiusure dei giudici del campione. Il segno e' uno solo, il giallo, senza la riga
    rossa, e si mette solo dove e' esatto: sulle lettere del testo mostrato, quando la pagina le porta in un posto
    solo - tali e quali, o lette con la tabella dei simboli; fra piu' posti, quello nella zona del punto o con gli
    stessi segni del testo (posto_esatto) -, e il ritaglio e' allora quel posto con il margine chiesto. Dove il
    testo non si ritrova cosi' - una formula il cui strato di testo nel PDF non porta le sue lettere, un testo che
    resta in piu' posti - il ritaglio mostra la zona del punto senza segni: la scatola che la verifica ha misurato
    (_zone.json, o il punto di oggi), o, dove non c'e', la zona che revisione.ritaglia trova sulle lettere della
    finestra del PDF del registro. Un giallo largo o spostato confonde piu' di nessun giallo.
    Di una voce «(non presente)» si cerca il testo del PDF che il .md non porta, che la frase riporta, e il ritaglio
    e' la meta' della pagina che porta il punto: una testata o un piede di pagina si riconosce dal posto.
    Il ritaglio e' largo almeno quanto la colonna di testo della pagina. Se il posto non si trova in nessun modo, la
    pagina intera senza segni. L'appoggio e' una cartella che la funzione puo' scrivere, diversa dalla cartella del
    documento: vi mette la sola scatola di questa voce. Il margine e' quanto il ritaglio prende sopra e sotto il
    giallo, in altezze della riga: 1.8 e' circa una riga, 3.3 circa due. simboli e' la tabella dei simboli del
    documento (simboli_del_documento), con cui il testo si ritrova anche dove lo strato scrive una lettera per
    un'altra."""
    p = int(v["pagina"])
    if not 1 <= p <= len(doc):
        return False, f"Il ritaglio non c'è: il PDF non ha la pagina {p}."
    import revisione as RV
    r = dict(v["_r"], pagina=str(p))
    d = types.SimpleNamespace(raw=appoggio, suf="")
    # la scatola del punto si legge in <raw>/verifica-ritagli/: raw e' qui una cartella d'appoggio dentro _taratura, con
    # la sola scatola di questa voce copiata dal documento
    f_zone = appoggio / "verifica-ritagli" / "_zone.json"
    f_zone.parent.mkdir(parents=True, exist_ok=True)
    chiave = f"{v['codice']}.png"
    if chiave in zone:
        f_zone.write_text(json.dumps({chiave: zone[chiave]}), encoding="utf-8")
    elif f_zone.exists():
        f_zone.unlink()
    testo = v.get("mostra") or v.get("testo") or ""
    manca = testo.strip() == NON_PRESENTE
    # di una voce «(non presente)» si cerca il testo del PDF che il .md non porta, come il registro lo scrive
    # il registro lo scrive senza gli spazi: dove la seconda lettura porta le stesse lettere, vale lei, che li ha
    nel_pdf = una_riga((r.get("pdf") or "").replace("\u25a1", " ")) if manca else ""
    altra = una_riga(r.get("seconda_lettura") or "") if manca else ""
    if altra and lettere_di(altra) == lettere_di(nel_pdf):
        nel_pdf = altra
    scatola = C.scatola_del_punto(d, r) or v.get("_scatola")
    pg = cache.get(p - 1)
    if pg is None:
        from verifica import Pagina
        pg = cache[p - 1] = Pagina(doc, p - 1)
    # dove sta il punto, in frazioni della pagina: la scatola della verifica, o la zona cercata sulle lettere della
    # finestra del PDF del registro
    zona = scatola
    if not zona:
        pdf = SenzaTaglio(doc)
        if RV.ritaglia(pdf, cache, dict(r, prima="", dopo=""), appoggio / "punto.png") and pdf.prese:
            (a0, b0, a1, b1), resa, _ = pdf.prese[-1]
            W0, H0 = resa.size
            zona = (a0 / W0, b0 / H0, a1 / W0, b1 / H0)
    esatti = posto_esatto(pg, RV.per_il_fuoco(nel_pdf if manca else testo), zona, simboli)
    if not esatti and not zona:
        intera = pagina_intera(doc, p, out)
        return True, (CHE_MANCA.format(pdf=nel_pdf) + " " + intera) if manca else intera
    img = doc[p - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size
    di_formula = not manca and (e_una_formula(testo) or (r.get("tipo") or "") == "formula")
    if esatti and manca:
        nel_pdf = testo_sulla_pagina(pg, con_i_segni_ai_capi(pg, esatti, nel_pdf)) or nel_pdf
    if esatti:
        C.segna(img, C.scatole_per_riga(pg, esatti, W, H), [], RV.SCALA_RITAGLIO)
        # il margine sopra e sotto, perche' una riga tagliata a meta' non si legge
        al = max(pg.alt[k] for k in esatti) * H
        x0, x1 = min(pg.x0[k] for k in esatti) * W, max(pg.x1[k] for k in esatti) * W
        y0 = min(pg.cy[k] - pg.alt[k] / 2 for k in esatti) * H - margine * al
        y1 = max(pg.cy[k] + pg.alt[k] / 2 for k in esatti) * H + margine * al
        frase = CHE_MANCA.format(pdf=nel_pdf) + CHE_MANCA_IN_GIALLO if manca else GIALLO_SUL_TESTO
    else:
        m = MARGINE_SCATOLA * H if scatola else 0
        x0, y0, x1, y1 = zona[0] * W, zona[1] * H - m, zona[2] * W, zona[3] * H + m
        frase = (CHE_MANCA.format(pdf=nel_pdf) if manca else FORMULA_SENZA_GIALLO if di_formula
                 else SENZA_GIALLO.format(p=p))
    col = colonna(pg)
    if col:
        x0, x1 = min(x0, col[0] * W - 0.01 * W), max(x1, col[1] * W + 0.01 * W)
    if manca:
        # un testo che il .md non porta e' spesso una testata o un piede di pagina, e lo si riconosce solo vedendo
        # dove sta nella pagina: il ritaglio e' la meta' della pagina che porta il punto, larga quanto la pagina
        x0, x1 = 0, W
        if (y0 + y1) / 2 < H / 2:
            y0, y1, frase = 0, H / 2, frase + META_SOPRA
        else:
            y0, y1, frase = H / 2, H, frase + META_SOTTO
    img.crop((max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1)))).save(out)
    return True, frase


def lettere_di(testo: str) -> list[str]:
    """Le lettere e le cifre di un testo, come si confrontano fra il .md e la pagina: minuscole, e scomposte, cosi' una
    lettera con il suo segno sopra, che il PDF scrive come lettera e segno separati, e una legatura, che scrive come un
    carattere solo, danno le stesse lettere da tutte e due le parti. Un accento che il PDF scrive staccato dalla sua
    lettera con un carattere che Unicode conta fra le lettere, come il caron «ˇ», non e' una lettera."""
    return [x for x in unicodedata.normalize("NFKD", testo or "").lower() if e_lettera(x)]


# gli accenti che un PDF scrive staccati dalla lettera e che Unicode mette fra le lettere: circonflesso, caron,
# macron, acuto, grave e le loro forme basse. Le altre lettere modificatrici - l'okina, la ʿayn di una
# traslitterazione - sono lettere vere, e distinguono una parola
ACCENTI_STACCATI = frozenset("\u02c6\u02c7\u02c9\u02ca\u02cb\u02cd\u02ce\u02cf")


def e_lettera(x: str) -> bool:
    """Se un carattere, gia' scomposto e minuscolo, e' una lettera o una cifra per lettere_di."""
    return x.isalnum() and x not in ACCENTI_STACCATI


# i trattini che uniscono o spezzano una parola: quello della tastiera, quello tipografico, quello che non va a capo,
# quello che si vede solo a fine riga, e il codice con cui lo strato di un PDF marca il trattino di fine riga
TRATTINI = frozenset("-\u2010\u2011\u00ad\x02")


def segni_fra_le_lettere(testo: str) -> list[str]:
    """I segni di un testo, nell'ordine: cio' che non e' una lettera o una cifra di lettere_di, uno spazio, un
    accento, attaccato alla lettera o staccato, o un trattino. Il trattino non si conta perche' la pagina lo porta
    anche dove il testo non l'ha, quando una parola va a capo, e dove il testo l'ha la pagina puo' averlo a fine riga
    o in mezzo: due posti che differiscono per un trattino non si distinguono da qui."""
    return [x for x in unicodedata.normalize("NFKD", testo or "").lower()
            if not x.isalnum() and not x.isspace() and unicodedata.category(x) not in ("Mn", "Sk")
            and x not in ACCENTI_STACCATI and x not in TRATTINI]


def stessi_segni(pagina: list[str], testo: list[str]) -> bool:
    """Se i segni che la pagina porta fra le lettere di un posto sono quelli del testo, uno per uno. Un carattere che
    lo strato scrive con un codice senza segno - un codice di controllo, uno privato, il carattere di sostituzione -
    vale un segno qualunque: e' un segno che il PDF disegna e lo strato non sa dire."""
    return len(pagina) == len(testo) and all(
        a == b or a == "\ufffd" or unicodedata.category(a) in ("Cc", "Co", "Cn", "Cs")
        for a, b in zip(pagina, testo))


def posto_esatto(pg, testo: str, zona: tuple | None, simboli: dict | None = None) -> list[int] | None:
    """I caratteri della pagina che portano il testo tale e quale: le sue lettere e cifre, in fila. Rende i soli
    caratteri che combaciano - lettere e cifre, non i segni in mezzo, che possono essere piu' alti della riga o stare
    altrove. Si cercano prima nell'ordine in cui il PDF li scrive; se li' non si ritrovano e la zona del punto c'e',
    nell'ordine in cui si leggono dentro la zona, riga per riga da sinistra a destra: un PDF puo' scrivere un pedice
    dopo il resto della riga. Vale un posto solo: se i posti sono piu' d'uno e la zona del punto c'e', quello che
    sta nella zona, quando e' uno; e se i posti rimasti, con la zona o senza, sono piu' d'uno, quello che porta fra le
    sue lettere gli stessi segni del testo, quando e' uno; i trattini non si contano fra i segni, ne' quelli del
    testo ne' quelli della pagina. None se il testo ha meno di due lettere, se non si ritrova, o se il posto non e'
    uno solo: il giallo su un posto incerto non si mette.
    Il testo si cerca prima nei caratteri come lo strato li scrive. Solo se cosi' non ha nessun posto, e la tabella
    dei simboli del documento c'e' - (font, carattere del PDF) -> che cosa vale -, si cerca leggendo i caratteri con
    la tabella: lo strato puo' scrivere una lettera per un'altra, una s per una sigma. La tabella viene dopo perche'
    una sua riga puo' essere sbagliata: un testo che lo strato porta tale e quale non deve perdere il suo posto, e
    dove lo strato lo porta in piu' posti la tabella non sceglie fra loro."""
    posto, quanti = _posto(pg, testo, zona, None)
    return posto if quanti or not simboli else _posto(pg, testo, zona, simboli)[0]


def _posto(pg, testo: str, zona: tuple | None, simboli: dict | None) -> tuple[list[int] | None, int]:
    """Il posto di posto_esatto, con i caratteri letti come lo strato li scrive o, se simboli c'e', con la tabella; e
    quanti posti portano le lettere del testo, prima di scegliere."""
    T = "".join(lettere_di(testo))
    if len(T) < 2:
        return None, 0
    m = 0.01
    font, come_nel_pdf = getattr(pg, "font", None), getattr(pg, "originale", None) or pg.ch

    def car(k: int) -> str:
        if simboli and font:
            return simboli.get((font[k], come_nel_pdf[k]), pg.ch[k]) or ""
        return pg.ch[k] or ""
    dentro = unicodedata.normalize("NFKD", testo).lower()
    lettere_del_testo = [i for i, x in enumerate(dentro) if e_lettera(x)]
    segni_del_testo = segni_fra_le_lettere(dentro[lettere_del_testo[0]:lettere_del_testo[-1] + 1])

    def nella_zona(k: int) -> bool:
        return (zona[0] - m <= (pg.x0[k] + pg.x1[k]) / 2 <= zona[2] + m
                and zona[1] - m <= pg.cy[k] <= zona[3] + m)

    def posti_in(ordine) -> list[tuple[list[int], list[str]]]:
        """I posti che portano le lettere del testo nell'ordine dato: di ognuno i caratteri che combaciano, e i segni
        che la pagina porta fra il primo e l'ultimo."""
        ordine = list(ordine)
        lettere, indici, passi = [], [], []
        for j, k in enumerate(ordine):
            for x in lettere_di(car(k)):
                lettere.append(x)
                indici.append(k)
                passi.append(j)
        S, posti = "".join(lettere), []
        i = S.find(T)
        while i >= 0:
            fra = ordine[passi[i]:passi[i + len(T) - 1] + 1]
            posti.append((sorted(set(indici[i:i + len(T)])), [x for k in fra for x in segni_fra_le_lettere(car(k))]))
            i = S.find(T, i + 1)
        return posti
    posti = posti_in(range(len(pg.ch)))
    trovati = len(posti)
    if zona and len(posti) > 1:
        posti = [(ks, sg) for ks, sg in posti if 2 * sum(1 for k in ks if nella_zona(k)) >= len(ks)]
    elif zona and not posti:
        # nell'ordine di lettura dentro la zona: un carattere sta nella riga se il suo centro dista da quello del
        # carattere piu' alto della riga meno di mezza altezza, cosi' un pedice resta nella riga delle sue lettere
        righe: list[list[int]] = []
        alto: list[int] = []
        for k in sorted((k for k in range(len(pg.ch)) if (pg.ch[k] or "").strip() and nella_zona(k)),
                        key=lambda k: pg.cy[k]):
            if righe and abs(pg.cy[k] - pg.cy[alto[-1]]) < max(pg.alt[k], pg.alt[alto[-1]], 0.004) / 2:
                righe[-1].append(k)
                if pg.alt[k] > pg.alt[alto[-1]]:
                    alto[-1] = k
            else:
                righe.append([k])
                alto.append(k)
        posti = posti_in([k for riga in righe for k in sorted(riga, key=lambda k: pg.x0[k])])
        trovati = len(posti)
    if len(posti) > 1:
        con_i_segni = [(ks, sg) for ks, sg in posti if stessi_segni(sg, segni_del_testo)]
        if len(con_i_segni) == 1:
            posti = con_i_segni
    return (posti[0][0] if len(posti) == 1 else None), trovati


def con_i_segni_ai_capi(pg, ks: list[int], testo: str) -> list[int]:
    """I caratteri di un posto, piu' i segni con cui il testo cercato comincia e finisce, dove la pagina li porta
    attaccati al posto nell'ordine dello strato: il posto esatto rende le sole lettere e cifre, e la frase che riporta
    un testo deve portare anche la parentesi che lo apre e la barra e la parentesi che lo chiudono. Un segno che la
    pagina non porta li' ferma la ricerca da quel capo."""
    if not ks:
        return ks
    lettere = [i for i, x in enumerate(testo) if any(e_lettera(y) for y in unicodedata.normalize("NFKD", x).lower())]
    if not lettere:
        return ks
    testa = [x for x in testo[:lettere[0]] if not x.isspace()]
    coda = [x for x in testo[lettere[-1] + 1:] if not x.isspace()]
    out = list(ks)

    def cammina(k: int, passo: int, segni: list[str]):
        for x in segni:
            while 0 <= k < len(pg.ch) and (pg.ch[k] or "") and not pg.ch[k].strip() \
                    and not set(pg.ch[k]) & set("\r\n\v\f"):
                k += passo
            if not 0 <= k < len(pg.ch) or pg.ch[k] != x:
                return
            out.append(k)
            k += passo
    cammina(max(ks) + 1, 1, coda)
    cammina(min(ks) - 1, -1, testa[::-1])
    return sorted(out)


def testo_sulla_pagina(pg, ks: list[int]) -> str:
    """Il testo che la pagina porta nel posto dei caratteri dati, riga per riga da sinistra a destra, con uno spazio
    dove lo strato di testo ne porta uno e dove fra due caratteri c'e' un vuoto largo: il registro scrive il testo di un
    punto senza gli spazi, e alla persona si mostra come si legge. Lo spazio dello strato conta per primo perche' una
    lettera che sporge oltre la sua scatola, come la f corsiva, accorcia il vuoto fra due parole sotto la soglia, e si
    riconosce dall'ordine dello strato: fra i due caratteri lo strato porta solo caratteri vuoti, e almeno uno non e'
    un a capo. La scatola dello spazio non si guarda, perche' uno spazio che lo strato aggiunge da se' ha la scatola
    nulla, posata sopra il carattere che lo precede. Il vuoto serve dove lo strato non porta lo spazio. Di ogni riga
    prende tutti i caratteri fra il primo e l'ultimo dei dati, anche i segni."""
    righe: list[list[int]] = []
    for k in sorted(ks, key=lambda k: (pg.cy[k], pg.x0[k])):
        if righe and abs(pg.cy[k] - pg.cy[righe[-1][0]]) < max(pg.alt[k], pg.alt[righe[-1][0]], 0.004) / 2:
            righe[-1].append(k)
        else:
            righe.append([k])
    pezzi = []

    def spazio_nello_strato(a: int, b: int) -> bool:
        fra = [pg.ch[j] or "" for j in range(min(a, b) + 1, max(a, b))]
        return (bool(fra) and not any(c.strip() for c in fra)
                and any(c and not set(c) & set("\r\n\v\f") for c in fra))

    for riga in righe:
        cy = sum(pg.cy[k] for k in riga) / len(riga)
        al = max(pg.alt[k] for k in riga)
        sx, dx = min(pg.x0[k] for k in riga), max(pg.x1[k] for k in riga)
        nella_riga = sorted((k for k in range(len(pg.ch)) if (pg.ch[k] or "").strip()
                             and abs(pg.cy[k] - cy) < al / 2 and sx - 1e-6 <= (pg.x0[k] + pg.x1[k]) / 2 <= dx + 1e-6),
                            key=lambda k: pg.x0[k])
        testo, prima = "", None
        for k in nella_riga:
            if prima is not None and (pg.x0[k] - pg.x1[prima] > 0.25 * al or spazio_nello_strato(prima, k)):
                testo += " "
            testo += pg.ch[k]
            prima = k
        pezzi.append(testo)
    return una_riga(" ".join(pezzi))


def ritagli(nuove: list[dict], avvisi: list[str]):
    """I ritagli delle voci date, un PDF aperto una volta per documento. Un ritaglio che non si fa si dice, e la voce
    resta senza, con la pagina da guardare nel PDF."""
    cartella = CARTELLA / "ritagli"
    cartella.mkdir(parents=True, exist_ok=True)
    appoggio = CARTELLA / "_segni"
    per_cartella: dict[Path, list[dict]] = {}
    lette: dict = {}
    for v in nuove:
        per_cartella.setdefault(v["_cart"], []).append(v)
    for cart, voci in per_cartella.items():
        for v in voci:
            v["ritaglio"], v["segno"] = "", f"Il ritaglio non c'è: cerca il testo a pagina {v['pagina']} del PDF."
        pdfs = [p for p in cart.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
        if len(pdfs) != 1:
            avvisi.append(f"{cart.name}: nella cartella ci sono {len(pdfs)} PDF, e ne serve uno: {len(voci)} voci "
                          f"senza ritaglio")
            continue
        try:
            import pypdfium2 as pdfium
            doc = pdfium.PdfDocument(str(pdfs[0]))
        except Exception as e:  # noqa: BLE001 - si dice, e le voci restano senza ritaglio
            avvisi.append(f"{cart.name}: il PDF non si apre ({type(e).__name__}: {e}): {len(voci)} voci senza ritaglio")
            continue
        cache: dict = {}
        for v in voci:
            try:
                v["ritaglio"], v["segno"] = un_ritaglio(doc, cache, v, cartella / f"{v['voce']}.png", appoggio,
                                                        zone_del_documento(cart, v["sezione"], lette), avvisi,
                                                        simboli_del_documento(cart, v["sezione"], lette))
            except Exception as e:  # noqa: BLE001 - un ritaglio rotto non ferma gli altri
                avvisi.append(f"{dove(v)} {v['codice']}: il ritaglio non si e' fatto ({type(e).__name__}: {e})")
        if hasattr(doc, "close"):
            doc.close()
    shutil.rmtree(appoggio, ignore_errors=True)


def estrai(n: int, seme: int) -> int:
    if n < 1:
        ferma("--n vuole almeno una chiusura")
    if not LAVORO.is_dir():
        ferma(f"la cartella di lavoro {LAVORO} non c'e'")
    pool, quanti_doc, avvisi = chiusure(LAVORO)
    gia = leggi(elenco_f(seme))
    presenti = {r["voce"] for r in gia}
    if len(gia) >= n:
        print(f"TARATURA - {elenco_f(seme)} porta gia' {len(gia)} voci, almeno le {n} chieste: niente di nuovo")
        return 0
    nuove = [v for v in permutazione(pool, seme) if v["voce"] not in presenti][:n - len(gia)]
    for k, v in enumerate(nuove, len(gia) + 1):
        v["n"] = str(k)
    ritagli(nuove, avvisi)
    righe = gia + nuove
    if righe:
        scrivi(elenco_f(seme), CAMPI, righe)
    for a in avvisi:
        print(f"AVVISO - {a}", file=sys.stderr, flush=True)
    print(f"TARATURA - chiusure dei giudici: {len(pool)} in {quanti_doc} documenti o sezioni")
    if not righe:
        print("TARATURA - nessuna chiusura dei giudici: niente da estrarre, niente scritto")
        return 0
    print(f"TARATURA - {elenco_f(seme)}: {len(righe)} voci" + (f", di cui {len(nuove)} nuove" if gia else "")
          + (f" (le chiusure sono meno delle {n} chieste)" if len(righe) < n else ""))
    senza = sum(1 for v in nuove if not v.get("ritaglio"))
    print(f"TARATURA - ritagli in {CARTELLA / 'ritagli'}" + (f"; senza ritaglio: {senza}" if senza else ""))
    return 0


def rifai_ritagli(seme: int) -> int:
    """I ritagli delle voci di un elenco gia' estratto, rifatti, e poi la pagina. Le voci restano quelle, nel loro
    ordine: l'elenco si riscrive solo se cambia il ritaglio, la frase o il testo mostrato di una voce, e solo in quelle
    tre colonne; il testo chiuso dai giudici, da cui viene il codice della voce, non cambia. Una
    voce la cui chiusura non sta piu' nel registro com'era estratta, o il cui ritaglio non si rifa', tiene quello di
    prima, e lo si dice."""
    righe = leggi(elenco_f(seme))
    if not righe:
        ferma(f"non c'e' {elenco_f(seme)}, o e' vuoto: prima taratura.py estrai --seme {seme}")
    pool, _, avvisi = chiusure(LAVORO)
    per_voce = {v["voce"]: v for v in pool}
    da_rifare = []
    for r in righe:
        if r["voce"] in per_voce:
            da_rifare.append(dict(per_voce[r["voce"]], n=r["n"]))
        else:
            avvisi.append(f"{dove(r)} {r['codice']}: la chiusura non sta piu' nel registro com'era estratta, e il "
                          f"ritaglio resta quello di prima")
    ritagli(da_rifare, avvisi)
    rifatte = {v["voce"]: v for v in da_rifare if v.get("ritaglio")}
    non_rifatte = len(righe) - len(rifatte)
    cambiate = 0
    for r in righe:
        v = rifatte.get(r["voce"])
        if v and (v["ritaglio"], v["segno"], v["mostra"]) != (r.get("ritaglio"), r.get("segno"), r.get("mostra")):
            r["ritaglio"], r["segno"], r["mostra"] = v["ritaglio"], v["segno"], v["mostra"]
            cambiate += 1
    if cambiate:
        scrivi(elenco_f(seme), CAMPI, righe)
    for a in avvisi:
        print(f"AVVISO - {a}", file=sys.stderr, flush=True)
    print(f"TARATURA - ritagli rifatti: {len(rifatte)} delle {len(righe)} voci, in {CARTELLA / 'ritagli'}"
          + (f"; non rifatti, restano quelli di prima: {non_rifatte}" if non_rifatte else ""))
    print(f"TARATURA - {elenco_f(seme)}: le voci non cambiano; " + (
        f"riscritti il ritaglio, la frase o il testo mostrato di {cambiate} voci" if cambiate else "niente da riscrivere"))
    return pagina(seme)


# ---------------------------------------------------------------- pagina

MOSTRATI = CARTELLA / "mostrati.json"


def impronta_del_mostrato(testo: str) -> str:
    return hashlib.sha1(testo.encode("utf-8")).hexdigest()[:10]


def mostrati_dalle_pagine() -> dict[str, str]:
    """I testi che le pagine della taratura hanno mostrato, per impronta; vuoto se il file non c'e'. Un file che c'e'
    e non si legge ferma: riscriverlo perderebbe i testi delle pagine di prima, e le loro risposte si rifiuterebbero."""
    if not MOSTRATI.exists():
        return {}
    try:
        m = json.loads(MOSTRATI.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        ferma(f"{MOSTRATI} non si legge ({type(e).__name__}: {e}): i testi che le pagine hanno mostrato sono li', e "
              f"il file non si riscrive; si ripara a mano, o si toglie se nessuna pagina aspetta risposte")
    if not isinstance(m, dict):
        ferma(f"{MOSTRATI} non porta un oggetto {{impronta: testo}}: il file non si riscrive")
    return m


def registrate(seme: int) -> dict[str, dict]:
    return {r["voce"]: r for r in leggi(esiti_f(seme))}


def leggibile(testo: str) -> str:
    """Il testo come si legge, con le formule a parole, come la parte del campione della pagina del controllo."""
    try:
        import revisione as RV
        return RV.leggibile(testo)
    except Exception:  # noqa: BLE001 - senza verifica.py il testo resta com'e'
        return testo


def e_una_formula(testo: str) -> bool:
    """Il testo e' una formula intera, fra «$» o fra «$$», o non porta nessun «$» e porta i segni del LaTeX: una
    finestra tutta dentro una formula."""
    import revisione as RV
    t = (testo or "").strip()
    return bool(RV.formula_intera(t) or ("$" not in t and any(c in t for c in RV.SEGNI_DI_LATEX)))


# i caratteri che dentro «\text{…}» hanno un senso per il LaTeX, e come si scrivono perche' si leggano com'e'
NEL_TESTO_DI_LATEX = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "%": r"\%", "&": r"\&", "#": r"\#",
                      "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}


def latex_della_voce(testo: str) -> str | None:
    """Il LaTeX che la pagina disegna sopra il testo della voce. Per una formula intera, quello di
    controllo.latex_da_disegnare: senza i «$» o i «$$» e senza il «\\tag{…}». Per un testo che porta formule fra «$»,
    il testo e le formule in fila, con il testo dentro «\\text{…}»: la persona legge la frase com'e' sulla pagina, con
    le formule disegnate al loro posto. None per un testo senza formule, e per una formula tagliata a meta', che la
    pagina non disegna."""
    t = (testo or "").strip()
    if e_una_formula(t):
        return C.latex_da_disegnare(t)
    formule = list(FORMULA_FRA_DOLLARI.finditer(t))
    if not formule:
        return None

    def nel_testo(x: str) -> str:
        # «\\$» nel .md e' un dollaro del testo
        x = x.replace("\\$", "$")
        return r"\text{" + "".join(NEL_TESTO_DI_LATEX.get(c, c) for c in x) + "}" if x else ""
    pezzi, k = [], 0
    for f in formule:
        dentro = C.latex_da_disegnare(f.group(0))
        if dentro is None:
            return None
        pezzi += [nel_testo(t[k:f.start()]), dentro]
        k = f.end()
    pezzi.append(nel_testo(t[k:]))
    # un «$» rimasto fuori dalle formule riconosciute e' una formula aperta e non chiusa: non si disegna
    if "$" in "".join(t[a:b] for a, b in zip([0] + [f.end() for f in formule], [f.start() for f in formule] + [len(t)])
                      ).replace("\\$", ""):
        return None
    return " ".join(x for x in pezzi if x)


def voce_della_pagina(r: dict) -> dict:
    # il codice porta l'impronta del testo mostrato: la risposta dice cosi' su quale testo e' data, anche se l'elenco
    # cambia dopo la pagina
    codice = f"c:{r['voce']}:{impronta_del_mostrato(r.get('mostra') or r.get('testo') or '')}"
    posto = " · ".join(x for x in [dove(r), f"p. {r['pagina']}" if r.get("pagina") else "",
                                   f"riga {r['riga']} del .md" if r.get("riga") else ""] if x)
    testo = r.get("mostra") or r.get("testo") or ""
    if testo.strip() == NON_PRESENTE:
        # il .md non porta testo: si chiede se e' completo, e con «No» la persona scrive cio' che manca
        # (la domanda si risponde con «Sì» e «No»: «descrivo il problema» risponderebbe a un'altra domanda)
        domanda, chiedi, testo, tasti = DOMANDA_NON_PRESENTE, CHIEDI_NON_PRESENTE, "", {"tasto_ok": "Sì",
                                                                                      "tasto_no": "No",
                                                                                      "senza_descrizione": True}
    else:
        domanda, chiedi, tasti = DOMANDA, CHIEDI, {}
    latex = latex_della_voce(testo)
    return {"parte": PARTE, "md": leggibile(testo), "proposta": None, "domanda": domanda,
            "descrivo_dice": "Si registra come errore dei giudici, con la tua descrizione: la taratura non corregge il "
                             ".md.",
            "chiedi": chiedi, "intorno": None, **tasti, "in_formula": False, "dove": r.get("segno") or "", "simbolo": "",
            "posto": posto, "ha_corretto": True, "codice": codice, "id": C.id_del_documento(codice),
            "voce": f"T{r['n']}", "immagine": C.immagine_incorporata(str(CARTELLA / r["ritaglio"]) if r.get("ritaglio")
                                                                       else None),
            **({"latex": latex} if latex else {})}


def componi(modello: str, voci: list[dict]) -> str:
    dati = {"documento": "taratura dei giudici",
            "nel_testo": getattr(C, "NEL_TESTO", {"apice": {}, "pedice": {}}), "voci": voci}
    # dentro <script> un «</script>» del testo chiuderebbe il blocco: ogni «<» si scrive come escape di JSON
    return modello.replace(C.SEGNAPOSTO_VOCI, json.dumps(dati, ensure_ascii=False).replace("<", "\\u003c"))


def pagina(seme: int) -> int:
    righe = leggi(elenco_f(seme))
    if not righe:
        ferma(f"non c'e' {elenco_f(seme)}, o e' vuoto: prima taratura.py estrai --seme {seme}")
    gia = registrate(seme)
    da_fare = [r for r in righe if r["voce"] not in gia]
    modello = C.MODELLO_PAGINA.read_text(encoding="utf-8")
    if modello.count(C.SEGNAPOSTO_VOCI) != 1:
        ferma(f"{C.MODELLO_PAGINA.name} non porta una volta sola il segnaposto {C.SEGNAPOSTO_VOCI}")
    # il commento che la pagina manda alla fine dice alla sessione quale programma registra le risposte
    if modello.count("controllo.py rispondi-pagina") == 1:
        modello = modello.replace("controllo.py rispondi-pagina", f"taratura.py registra --seme {seme}")
    # le voci entrano nell'ordine finche' la pagina sta nei 15 MB; le altre vanno in una pagina dopo
    base = len(componi(modello, []).encode("utf-8"))
    voci, misura = [], base
    for r in da_fare:
        v = voce_della_pagina(r)
        quanto = len(json.dumps(v, ensure_ascii=False).replace("<", "\\u003c").encode("utf-8")) + 2
        if voci and misura + quanto > C.MASSIMO_PAGINA:
            break
        voci.append(v)
        misura += quanto
    testo = componi(modello, voci)
    while len(voci) > 1 and len(testo.encode("utf-8")) > C.MASSIMO_PAGINA:
        voci.pop()
        testo = componi(modello, voci)
    dimensione = len(testo.encode("utf-8"))
    out = CARTELLA / "pagina-taratura.html"
    if dimensione > C.MASSIMO_PAGINA:
        ferma(f"la pagina sarebbe di {dimensione / 1048576:.1f} MB, oltre i 15 MB che si pubblicano: niente scritto "
              f"in {out}")
    # i testi che le pagine mostrano, per impronta: si aggiungono e non si riscrivono, cosi' una pagina vecchia
    # ritrova il suo anche dopo un'altra pagina. Si leggono prima di scrivere la pagina: se il file non si legge il
    # comando ferma, e sul disco resta la pagina di prima
    mostrati = mostrati_dalle_pagine()
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_bytes(testo.encode("utf-8"))
    perche = C.sostituisci_con_attese(tmp, out)
    if perche:
        ferma(perche)
    for r in da_fare[:len(voci)]:
        m = r.get("mostra") or r.get("testo") or ""
        mostrati.setdefault(impronta_del_mostrato(m), m)
    tmp_m = MOSTRATI.with_name(MOSTRATI.name + ".tmp")
    tmp_m.write_bytes(json.dumps(mostrati, ensure_ascii=False, indent=1).encode("utf-8"))
    perche = C.sostituisci_con_attese(tmp_m, MOSTRATI)
    if perche:
        ferma(perche)
    print(f"{out}\nvoci: {len(voci)}" + (f" delle {len(da_fare)} da rivedere: le altre entrano in una pagina dopo, "
                                         f"quando queste sono registrate" if len(voci) < len(da_fare) else "")
          + (f" (gia' registrate, e fuori dalla pagina: {len(righe) - len(da_fare)})" if len(righe) > len(da_fare) else ""))
    print(f"dimensione: {dimensione / 1048576:.2f} MB ({dimensione} byte)")
    print("come si usa: " + COME_SI_PUBBLICA.format(seme=seme))
    return 0


# ---------------------------------------------------------------- registra

def una_riga(s: str) -> str:
    return " ".join((s or "").split())


def detto_dalla_persona(e: dict) -> str:
    """Che cosa la persona ha detto di un errore: il testo che vede sulla pagina, o il problema che ha descritto
    senza riscrivere il testo, che non e' un testo del PDF."""
    if (e.get("descrizione") or "").strip():
        return f"la persona descrive il problema, senza il testo giusto: «{e['descrizione']}»"
    return f"la persona vede «{e.get('testo') or ''}»"


def registra(seme: int, file: Path) -> int:
    """Gli esiti della persona, dalle risposte della pagina. Una risposta malformata non ferma le altre; una voce che
    ha gia' un esito non si riscrive e non e' un errore, perche' la base dati della pagina tiene anche le risposte gia'
    portate. Un testo uguale a quello che la pagina mostrava dice che la chiusura e' giusta; ogni altro «sbagliato»
    conta come errore dei giudici, anche dove il testo mostrato e' piu' largo di quello che hanno visto, e li' il tasso
    puo' risultare piu' alto del vero; un errore dei giudici che il .md non porta piu', corretto dopo di loro, non si
    vede. L'esito tiene il testo mostrato per chi rivede gli errori."""
    righe = {r["voce"]: r for r in leggi(elenco_f(seme))}
    if not righe:
        ferma(f"non c'e' {elenco_f(seme)}, o e' vuoto: prima taratura.py estrai --seme {seme}")
    try:
        risposte = json.loads(file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        ferma(f"{file} non si legge come JSON: {e}")
    if not isinstance(risposte, list):
        ferma(f"{file} deve portare una lista di risposte {{codice, esito, testo, nota}}")
    esiti = leggi(esiti_f(seme))
    gia_prima = {r["voce"] for r in esiti}
    nuove, gia, rifiutate, uguali, cambiati = [], [], [], [], []
    dalle_pagine = mostrati_dalle_pagine()
    oggi = datetime.date.today().isoformat()
    for k, x in enumerate(risposte, 1):
        if not isinstance(x, dict):
            rifiutate.append((f"risposta {k}", "non e' un oggetto {codice, esito, testo, nota}"))
            continue
        codice, esito, testo, nota = str(x.get("codice") or ""), x.get("esito"), x.get("testo"), x.get("nota")
        testo = testo if isinstance(testo, str) else ""
        voce, _, impronta = codice.removeprefix("c:").partition(":")
        nome = codice or f"risposta {k}"
        if nota is not None and not isinstance(nota, str):
            rifiutate.append((nome, "la nota non e' un testo"))
        elif esito not in ("corretto", "sbagliato", "descritto"):
            rifiutate.append((nome, f"esito «{esito}»: la taratura vuole «corretto», «sbagliato» o «descritto»"))
        elif esito != "corretto" and not testo.strip():
            rifiutate.append((nome, f"«{esito}» senza il testo"))
        elif esito != "corretto" and len(testo.strip().splitlines()) > 1:
            rifiutate.append((nome, "il testo è su una riga sola: la spiegazione va nella nota"))
        elif voce not in righe:
            rifiutate.append((nome, f"nell'elenco taratura-{seme}.csv non c'e' questa voce"))
        elif voce in gia_prima or voce in {r["voce"] for r in nuove}:
            gia.append(nome)
        else:
            r = righe[voce]
            # una descrizione dice che la chiusura e' sbagliata senza il testo giusto: e' un errore, e le sue parole
            # non si confrontano con il testo mostrato
            errore = esito != "corretto"
            # il testo che la pagina ha mostrato: quello della sua impronta, che l'elenco o le pagine conoscono; una
            # risposta senza impronta viene da una pagina che mostrava la finestra del registro, la colonna «testo»
            noti = {impronta_del_mostrato(x): x for x in (r.get("testo") or "", r.get("mostra") or "") if x}
            mostrato = (noti.get(impronta) or dalle_pagine.get(impronta)) if impronta else (r.get("testo") or "")
            if mostrato is None:
                rifiutate.append((nome, "il testo che la pagina mostrava non si ritrova: ne' nell'elenco ne' in "
                                        "mostrati.json"))
                continue
            if mostrato != (r.get("mostra") or r.get("testo") or ""):
                cambiati.append(nome)
            if esito == "sbagliato" and mostrato and una_riga(testo) in (una_riga(mostrato), una_riga(leggibile(mostrato))):
                errore = False
                uguali.append(nome)
            quando = x.get("quando") if isinstance(x.get("quando"), str) and x.get("quando").strip() else oggi
            nuove.append({"voce": voce, "rivista": f"{dove(r)} · {r['codice']}", "documento": r["documento"],
                          "sezione": r.get("sezione") or "", "codice": r["codice"], "errore": "sì" if errore else "no",
                          "testo": testo.strip() if esito == "sbagliato" else "",
                          "descrizione": testo.strip() if esito == "descritto" else "", "nota": (nota or "").strip(),
                          "quando": quando, "mostra": mostrato or r.get("testo") or ""})
    if nuove:
        scrivi(esiti_f(seme), CAMPI_ESITI, esiti + nuove)
    print(f"TARATURA - registrate: {len(nuove)}" + (f" in {esiti_f(seme)}" if nuove else ""))
    if gia:
        print(f"TARATURA - gia' registrate, non riscritte: {len(gia)} ({', '.join(gia)})")
    if uguali:
        print(f"TARATURA - testo uguale a quello mostrato, la chiusura e' giusta: {len(uguali)} ({', '.join(uguali)})")
    if cambiati:
        print(f"TARATURA - testo mostrato diverso da quello dell'elenco: vale quello che la pagina mostrava, per "
              f"{len(cambiati)} voci ({', '.join(cambiati)})")
    print(f"TARATURA - rifiutate: {len(rifiutate)}")
    for nome, perche in rifiutate:
        print(f"  {nome}: {perche}")
    errori = [e for e in nuove if e["errore"] == "sì"]
    if errori:
        print(f"TARATURA - errori dei giudici trovati ora: {len(errori)}. La taratura non li corregge: si portano alla "
              f"persona, che li corregge con revisione.py annulla e il controllo del documento")
        for e in errori:
            r = righe[e["voce"]]
            print(f"  {e['rivista']}, p. {r.get('pagina') or '?'}: mostrato «{e['mostra']}», {detto_dalla_persona(e)}"
                  + (f" · nota: {e['nota']}" if e["nota"] else ""))
    note = [(e["voce"], e["nota"]) for e in nuove if e["nota"] and e["errore"] != "sì"]
    for voce, nota in note:
        print(f"  nota su {righe[voce]['documento']} {righe[voce]['codice']}: {nota}")
    restano = len(righe) - len(gia_prima) - len(nuove)
    print(f"TARATURA - restano {restano} voci da rivedere")
    return 1 if rifiutate else 0


# ---------------------------------------------------------------- stato

def stato(seme: int) -> int:
    from notte import limite_superiore
    righe = {r["voce"]: r for r in leggi(elenco_f(seme))}
    if not righe:
        ferma(f"non c'e' {elenco_f(seme)}, o e' vuoto: prima taratura.py estrai --seme {seme}")
    riviste = [e for e in leggi(esiti_f(seme)) if e.get("voce") in righe]
    errori = [e for e in riviste if (e.get("errore") or "").strip().lower() in ("sì", "si", "si'")]
    k, n = len(errori), len(riviste)
    print(f"TARATURA - seme {seme}: estratte {len(righe)}, riviste {n}, da rivedere {len(righe) - n}")
    print(f"TARATURA - errori: {k}")
    if n:
        print(f"TARATURA - tasso d'errore osservato: {k / n * 100:.1f}% ({k} su {n}); limite superiore al 95% "
              f"(Clopper-Pearson, una coda): {limite_superiore(k, n) * 100:.1f}%")
    else:
        print("TARATURA - nessuna chiusura rivista: il limite non si calcola")
    for e in errori:
        r = righe[e["voce"]]
        print(f"  {e.get('rivista') or dove(r)}, p. {r.get('pagina') or '?'}: mostrato "
              f"«{e.get('mostra') or r.get('testo')}», {detto_dalla_persona(e)}")
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="La taratura dei giudici.")
    ap.add_argument("azione", choices=["estrai", "ritagli", "pagina", "registra", "stato"])
    ap.add_argument("--n", type=int, default=N, help="per estrai: quante chiusure nell'elenco")
    ap.add_argument("--seme", type=int, default=SEME)
    ap.add_argument("--file", type=Path, help="per registra: il JSON delle risposte lette dalla pagina")
    a = ap.parse_args()
    if a.azione == "estrai":
        sys.exit(estrai(a.n, a.seme))
    if a.azione == "ritagli":
        sys.exit(rifai_ritagli(a.seme))
    if a.azione == "pagina":
        sys.exit(pagina(a.seme))
    if a.azione == "registra":
        if not a.file:
            ferma("serve --file: il JSON delle risposte lette dalla pagina")
        sys.exit(registra(a.seme, a.file.resolve()))
    sys.exit(stato(a.seme))


if __name__ == "__main__":
    main()

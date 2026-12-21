#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""formule.py - la correzione dentro una formula: dalla parola della persona a una proposta che lei approva.

Perche' esiste. La persona che vede un errore dentro una formula dice che cosa legge, o descrive che cosa non va;
non scrive il LaTeX. Il LaTeX lo riscrive un lettore, l'agent «formule», che guarda il ritaglio della pagina, la
formula com'e' nel .md e le parole della persona. Cio' che l'agent scrive non entra nel .md: questo programma lo
controlla e lo mette fra le proposte, e la persona lo vede nella pagina del controllo, disegnato accanto alla formula
di prima, e lo approva o no. Il testo entra solo al suo si', per la strada delle proposte dei giudici: la prova che
il registro dichiara e' la sua approvazione.

Vale per i punti aperti del registro che stanno su una formula: quelli che la verifica chiama «formula», «formula
in linea», «formula senza testo nel PDF» e «apice/pedice», e ogni altro punto la cui riga cade dentro una formula a
parte. Una voce del campione con una formula non passa di qui, e resta com'e': la proposta di una sua correzione non
avrebbe una riga del registro in cui la persona la approvi.

Uso:
  python formule.py raccogli <pdf> [--nome sezione]
       mette nella coda del documento, _raw/formule-richieste[-nome].json, le richieste nuove: i punti aperti di
       formula su cui la persona ha descritto il problema (il commento della riga del registro), e quelli su cui ha
       scritto il testo che vede e il programma non ha saputo scriverlo (la risposta nel file del controllo). Una
       richiesta gia' in coda non entra due volte, e un punto ha in coda una sola richiesta aperta: quella nuova
       prende il posto di una non ancora applicata. Una richiesta che non si puo' fare - la riga non porta una
       formula sola, il .md porta la formula piu' di una volta, il ritaglio manca, la riga ha un altro commento -
       entra respinta, con la ragione, e resta alla persona. Un .md con i marcatori di un conflitto ferma, qui
       e in applica: quale sia il testo non si sa.
  python formule.py prepara <cartella della consegna> <pdf> [--nome sezione]
       scrive nella cartella il file per l'agent, richieste.md, con una voce per richiesta ancora da chiedere - il
       ritaglio, la formula di adesso, le parole della persona -, e dice dove l'agent scrive: risposte.txt. Senza
       richieste da chiedere non scrive niente. Stampa «FORMULE - richieste: N». Una richiesta chiesta e mai
       applicata, la cui consegna non c'e' piu' o e' piu' vecchia della scadenza, si chiede di nuovo.
  python formule.py applica <cartella della consegna>
       legge risposte.txt e controlla ogni formula riscritta: che sia solo LaTeX, senza recinti di codice, che si
       chiuda - ogni graffa, ogni «\\left» con il suo «\\right» dopo di lui, ogni ambiente con la chiusura che porta
       il suo nome -, che non porti «$» ne' un numero d'equazione - quello del .md resta com'e', in qualunque
       forma sia scritto, e la proposta deve portare lo stesso -, che sia diversa
       da quella di prima, e che non porti una cifra che ne' la formula di prima ne' le parole della persona hanno.
       Quella che passa diventa la proposta del suo punto, in _raw/proposte-giudici[-nome].csv, con tutte le
       descrizioni della persona nel suo commento; le descrizioni escono allora dal commento della riga del
       registro, che cosi' torna aperta alla sua risposta. Quella che non passa resta alla persona, con la ragione
       nella coda e nell'uscita. Non scrive mai nel .md.

La coda. Ogni richiesta ha una chiave che viene dal punto, dalla formula di adesso e dalle parole della persona: la
stessa richiesta non si chiede due volte, e una formula che cambia, o una parola nuova della persona, ne fa una
nuova. Lo stato di una richiesta: «da chiedere», «chiesta», «proposta», «respinta».
"""
import argparse
import collections
import csv
import datetime
import hashlib
import json
import re
import sys
import textwrap
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import controllo as C  # noqa: E402
import persona  # noqa: E402

CAMPI_PROPOSTE = ["id", "prima", "dopo", "commento", "quando"]
# come comincia il commento di una proposta di questo programma: dice la prova su cui la proposta si regge, e chi
# mostra la proposta alla persona la riconosce da li'
COMMENTO = persona.PROPOSTA_DELLE_FORMULE
# cio' che l'agent scrive al posto di una formula che non legge
NON_LEGGO = "NON LEGGO"
# i tipi con cui la verifica apre un punto su una formula; un punto di un altro tipo vale se la sua riga cade dentro
# una formula a parte
TIPI_DI_FORMULA = ("formula", "formula in linea", "formula senza testo nel PDF", "apice/pedice")
RECINTO = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")
CONFLITTO = re.compile(r"^(?:<{7}|>{7})(?: .*)?$", re.M)
# dopo quante ore una richiesta chiesta e mai applicata si chiede di nuovo: chi l'aveva chiesta non la aspetta piu'
SCADENZA_ORE = 3
IN_LINEA = re.compile(r"(?<![\\$])\$(?!\$)(.+?)(?<![\\$])\$(?!\$)")
# la riga che apre una voce nelle risposte dell'agent: «=== F0001», anche rientrata come l'esempio delle istruzioni,
# o con i cancelletti del titolo che la voce porta nel file della consegna
VOCE = re.compile(r"^[ \t]*(?:===|#{1,6})[ \t]*(F\d{4})[ \t]*$", re.M)


def file_coda(d: C.Doc) -> Path:
    return d.raw / f"formule-richieste{d.suf}.json"


def leggi_coda(d: C.Doc) -> list[dict]:
    """Le richieste della coda. Un file che non c'e' e' una coda vuota; uno che non si legge ferma, perche' una coda
    riscritta da capo chiederebbe di nuovo cio' che la persona ha gia' visto."""
    f = file_coda(d)
    if not f.exists():
        return []
    try:
        dati = json.loads(f.read_text(encoding="utf-8"))
        richieste = dati["richieste"]
        if not isinstance(richieste, list) or not all(isinstance(r, dict) and isinstance(r.get("chiave"), str)
                                                      for r in richieste):
            raise ValueError("forma")
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"FORMULE - la coda {f} non si legge ({type(e).__name__}): va sistemata prima")
    return richieste


def scrivi_coda(d: C.Doc, richieste: list[dict]) -> None:
    f = file_coda(d)
    tmp = f.with_name(f.name + ".nuovo")
    tmp.write_text(json.dumps({"richieste": richieste}, ensure_ascii=False, indent=1), encoding="utf-8")
    persona.sostituisci_file(tmp, f)


def testo_delle_parole(parole: dict) -> str:
    """Tutto cio' che la persona ha scritto per una richiesta, di seguito: le sue descrizioni, o il pezzo e il testo."""
    if parole["tipo"] == "descrizione":
        return " ".join(x["testo"] for x in parole["descrizioni"])
    return parole.get("pezzo", "") + " " + parole.get("testo", "")


def chiave(rid: str, prima: str, parole: dict) -> str:
    h = hashlib.sha1(chr(0).join([rid, prima, parole["tipo"], testo_delle_parole(parole)]).encode("utf-8"))
    return h.hexdigest()[:12]


# ---------------------------------------------------------------- la formula nel .md


def blocchi_a_parte(righe: list[str]) -> tuple[list[tuple[int, int]], set[int]]:
    """Le formule a parte del .md: la riga «$$» che apre e quella che chiude, per ognuna, e le righe che stanno in un
    recinto di codice, con le due che lo aprono e lo chiudono. Un «$$» dentro un recinto e' testo citato, e non apre
    ne' chiude niente."""
    out, apre, recinto, citate = [], None, None, set()
    for k, riga in enumerate(righe):
        m = RECINTO.match(riga)
        if m and apre is None and (recinto is None or (m.group(1)[0] == recinto[0] and len(m.group(1)) >= len(recinto)
                                                       and not riga[m.end():].strip())):
            recinto = m.group(1) if recinto is None else None
            citate.add(k)
            continue
        if recinto is not None:
            citate.add(k)
            continue
        if riga.strip() == "$$":
            if apre is None:
                apre = k
            else:
                out.append((apre, k))
                apre = None
    return out, citate


def formula_alla_riga(righe: list[str], n: int) -> tuple[str, str] | str:
    """La formula che sta alla riga n del .md, contata da 1: («a parte», il blocco intero con i suoi «$$») se la riga
    cade in una formula a parte, dal «$$» che apre a quello che chiude; («in linea», la formula con i suoi «$») se la
    riga ne porta una sola in linea. Una riga vuota indica la formula a parte che le sta subito sotto, come il
    registro scrive per una formula staccata dal paragrafo. Altrimenti la ragione per cui non c'e' una formula sola:
    la riga porta piu' formule, e quale sia quella sbagliata il programma non lo sa, o non ne porta. Una riga dentro
    un recinto di codice e' testo citato, e non porta formule."""
    if not 1 <= n <= len(righe):
        return "la riga del punto non c'e' nel .md"
    a_parte, citate = blocchi_a_parte(righe)
    for a, b in a_parte:
        if a <= n - 1 <= b or (not righe[n - 1].strip() and a == n and n - 1 not in citate):
            return "a parte", "\n".join(righe[a:b + 1])
    if n - 1 in citate:
        return "la riga del punto non porta una formula: sta in un recinto di codice, che e' testo citato"
    trovate = list(IN_LINEA.finditer(righe[n - 1]))
    if len(trovate) == 1:
        return "in linea", trovate[0].group(0)
    if trovate:
        return (f"la riga del punto porta {len(trovate)} formule in linea, e quale sia quella sbagliata il programma "
                f"non lo sa")
    return "la riga del punto non porta una formula"


def spoglia(forma: str, prima: str) -> tuple[str, str]:
    """Il LaTeX che l'agent vede, e la coda che resta com'e': di una formula il contenuto senza i «$», fino al primo
    numero d'equazione; dal numero in poi - il numero, in qualunque forma il .md lo scriva, lo spazio che lo precede e
    cio' che lo segue - il testo non si da' all'agent e non si riscrive. Il numero lo riconosce l'espressione di
    controllo.py, la stessa di tutti i programmi."""
    corpo = prima.strip()
    corpo = corpo[2:-2].strip("\n") if forma == "a parte" else corpo[1:-1]
    m = C.TAG_DI_FORMULA.search(corpo)
    if not m:
        return corpo, ""
    taglio = len(corpo[:m.start()].rstrip())
    return corpo[:taglio], corpo[taglio:].rstrip("\n")


def numeri(formula: str) -> list[str]:
    """I numeri d'equazione che una formula porta, come sono scritti, nell'ordine."""
    return [m.group(0) for m in C.TAG_DI_FORMULA.finditer(formula)]


def rivesti(forma: str, latex: str, tag: str) -> str:
    """La formula riscritta nella forma in cui il .md la porta: con i suoi «$», e con il numero che aveva."""
    return f"$$\n{latex}{tag}\n$$" if forma == "a parte" else f"${latex}{tag}$"


# ---------------------------------------------------------------- raccogli


def ritaglio_di(d: C.Doc, rid: str) -> str:
    """Il ritaglio della pagina che l'agent guarda, quello della verifica per il punto. Vuoto se non c'e': l'agent non
    riscrive una formula che non vede."""
    cartella = d.raw / f"verifica-ritagli{d.suf}"
    for nome in (f"{rid}.png", f"{rid}-segno.png"):
        if (cartella / nome).is_file():
            return str(cartella / nome)
    return ""


def parole_del_punto(r: dict, risposta: str) -> tuple[dict | None, str]:
    """Le parole della persona su un punto, e perche' non se ne fa una richiesta, se e' cosi': le descrizioni che il
    commento della riga porta, tutte, lette come persona.py le scrive; o, su una riga senza commento, il testo che la
    persona ha scritto al posto del pezzo mostrato, dalla risposta nel file del controllo."""
    commento = r.get("commento") or ""
    descritte = persona.descrizioni_del_commento(commento)
    if descritte:
        if not persona.solo_descrizioni(commento):
            return None, ("la riga del registro porta un altro commento oltre alle descrizioni, e una proposta non vi "
                          "si approva: va sistemata prima")
        lette = [persona.chi_e_parole(p) for p in descritte]
        return {"tipo": "descrizione", "descrizioni": [{"chi": chi, "testo": testo} for chi, testo in lette]}, ""
    m = C.RETTIFICA_DEL_PUNTO.match((risposta or "").strip())
    if m and not commento.strip():
        return {"tipo": "testo", "pezzo": m.group(1), "testo": m.group(2)}, ""
    return None, ""


def richieste_dei_punti(d: C.Doc, testo_md: str) -> list[dict]:
    righe_md = testo_md.split("\n")
    risposte = {}
    if d.file.exists():
        risposte = {k: v for k, (v, _) in C.risposte_e_blocchi(d, C.leggi_testo(d.file)[1]).items()}
    out = []
    for r in C.registro_del(d.f("registro")).righe:
        if (r.get("esito") or "").strip() or (r.get("stato") or "aperto") != "aperto":
            continue
        try:
            trovata = formula_alla_riga(righe_md, int(r.get("riga") or 0))
        except ValueError:
            trovata = "la riga del punto non e' un numero"
        # un punto di un altro tipo e' di questo programma solo se la sua riga cade dentro una formula a parte: in
        # una riga di testo con una formula in linea la persona puo' aver corretto il testo
        if (r.get("tipo") or "") not in TIPI_DI_FORMULA and (isinstance(trovata, str) or trovata[0] != "a parte"):
            continue
        parole, perche = parole_del_punto(r, risposte.get(f"p:{r['id']}") or "")
        if parole is None and not perche:
            continue
        base = {"id": r["id"], "pagina": str(r.get("pagina") or ""), "riga": str(r.get("riga") or "")}
        if parole is None:
            # le parole non si leggono come una richiesta: la chiave viene dal commento com'e'
            out.append(dict(base, parole={"tipo": "commento", "testo": r.get("commento") or ""}, prima="",
                            stato="respinta", motivo=perche))
            continue
        ritaglio = ritaglio_di(d, r["id"])
        if isinstance(trovata, str):
            out.append(dict(base, parole=parole, prima="", stato="respinta", motivo=trovata))
        elif testo_md.count(trovata[1]) != 1:
            # una correzione cerca il suo prima nel .md: una formula ripetuta non dice quale occorrenza cambiare
            out.append(dict(base, parole=parole, forma=trovata[0], prima=trovata[1], stato="respinta",
                            motivo="il .md porta questa formula piu' di una volta, e una correzione non saprebbe quale "
                                   "cambiare"))
        elif not ritaglio:
            out.append(dict(base, parole=parole, forma=trovata[0], prima=trovata[1], stato="respinta",
                            motivo="il ritaglio della pagina non c'e': l'agent non riscrive cio' che non vede"))
        else:
            out.append(dict(base, parole=parole, forma=trovata[0], prima=trovata[1], ritaglio=ritaglio,
                            stato="da chiedere"))
    return out


def raccogli(d: C.Doc) -> int:
    if not d.md.exists() or not d.f("registro").exists():
        print("FORMULE - nuove richieste: 0")
        return 0
    testo_md = d.md.read_text(encoding="utf-8")
    if CONFLITTO.search(testo_md):
        # fra le due parti di un conflitto una formula sta due volte, o in una sola: quale sia il testo non si sa
        print("FORMULE - il .md porta i marcatori di un conflitto: niente raccolto, va sistemato prima")
        return 1
    coda = leggi_coda(d)
    presenti = {r["chiave"] for r in coda}
    nuove = []
    for r in richieste_dei_punti(d, testo_md):
        parole = r["parole"]
        r["chiave"] = (chiave(r["id"], r["prima"], parole) if parole["tipo"] != "commento"
                       else hashlib.sha1((r["id"] + chr(0) + parole["testo"]).encode("utf-8")).hexdigest()[:12])
        if r["chiave"] in presenti:
            continue
        r["quando"] = datetime.date.today().isoformat()
        presenti.add(r["chiave"])
        nuove.append(r)
    if nuove:
        # un punto ha una sola richiesta aperta: quella nuova, con le parole di adesso, prende il posto di una che non
        # e' ancora stata applicata. Due richieste dello stesso punto darebbero due risposte per una proposta sola
        rifatti = {r["id"] for r in nuove}
        coda = [r for r in coda if not (r["id"] in rifatti and r.get("stato") in ("da chiedere", "chiesta"))]
        scrivi_coda(d, coda + nuove)
    print(f"FORMULE - nuove richieste: {sum(1 for r in nuove if r['stato'] == 'da chiedere')}")
    for r in nuove:
        if r["stato"] == "respinta":
            print(f"  punto {r['id']}: resta alla persona ({r['motivo']})")
    return 0


# ---------------------------------------------------------------- prepara


ISTRUZIONI = """# Formule da riscrivere

Ogni voce qui sotto e' una formula sola. Per ognuna: apri l'immagine, che e' il ritaglio della pagina del PDF; leggi
la formula di adesso, che e' come il testo la porta in LaTeX; leggi che cosa dice la persona che ha guardato la
pagina. Riscrivi in LaTeX quella formula, fedele a cio' che vedi nell'immagine, cambiando il meno possibile di quella
di adesso: cio' che e' gia' giusto resta scritto com'e', con gli stessi comandi e gli stessi spazi.

Regole:
- scrivi il solo LaTeX, cosi' com'e': senza «$» attorno, senza righe di apici inversi, senza il numero
  dell'equazione («\\tag»), che resta quello che il testo ha;
- una frazione stampata in verticale e' «\\frac{…}{…}», una in riga e' «a/b»: scrivi quella che vedi;
- non inventare: una cifra o un simbolo che non vedi nell'immagine non si scrive;
- se non leggi la formula, o l'immagine non la mostra, scrivi al posto del LaTeX la riga «NON LEGGO: » e il perche'.

Scrivi le risposte nel file

    {risposte}

in UTF-8, una voce dopo l'altra: la riga con il codice della voce, e sotto il suo LaTeX, senza rientro.

    === F0001
    x^{2} + y
    === F0002
    NON LEGGO: l'immagine e' tagliata

Non aprire nessun altro file oltre a questo e alle immagini che elenca.
"""


def una_voce(codice: str, r: dict, latex: str) -> str:
    """La voce di una richiesta nel file dell'agent. La formula sta su righe rientrate, non in un recinto di codice:
    chi la ricopia non ricopia un recinto."""
    p = r["parole"]
    if p["tipo"] == "descrizione":
        detto = "\n".join(f"La persona descrive il problema cosi': «{x['testo']}»" for x in p["descrizioni"])
    else:
        detto = f"La persona, al posto di «{p['pezzo']}», legge sulla pagina: «{p['testo']}»"
    rientrata = "\n".join("    " + riga for riga in latex.split("\n"))
    return f"## {codice}\n\nImmagine: {r['ritaglio']}\n\nFormula di adesso (LaTeX):\n\n{rientrata}\n\n{detto}\n"


def orfana(r: dict, adesso: datetime.datetime) -> bool:
    """Una richiesta chiesta che nessuno aspetta piu': la sua consegna non sta sul disco, o e' piu' vecchia della
    scadenza. Chi l'aveva chiesta si e' fermato prima di applicarla, e senza questo resterebbe chiesta per sempre."""
    if r.get("stato") != "chiesta":
        return False
    if not (Path(r.get("consegna") or "") / "richieste.md").is_file():
        return True
    try:
        chiesta = datetime.datetime.fromisoformat(r.get("chiesta_il") or "")
    except ValueError:
        return True
    return (adesso - chiesta).total_seconds() > SCADENZA_ORE * 3600


def prepara(cartella: Path, d: C.Doc) -> int:
    coda = leggi_coda(d)
    adesso = datetime.datetime.now()
    for r in coda:
        if orfana(r, adesso):
            r["stato"] = "da chiedere"
    da_chiedere = [r for r in coda if r.get("stato") == "da chiedere"]
    if not da_chiedere:
        print("FORMULE - richieste: 0")
        return 0
    cartella.mkdir(parents=True, exist_ok=True)
    risposte = cartella / "risposte.txt"
    voci, elenco = [], []
    for n, r in enumerate(da_chiedere, 1):
        codice = f"F{n:04d}"
        latex, _ = spoglia(r["forma"], r["prima"])
        voci.append(una_voce(codice, r, latex))
        elenco.append({"codice": codice, "chiave": r["chiave"]})
        r.update(stato="chiesta", consegna=str(cartella), codice=codice,
                 chiesta_il=adesso.isoformat(timespec="seconds"))
    (cartella / "richieste.md").write_text(ISTRUZIONI.replace("{risposte}", str(risposte)) + "\n" + "\n".join(voci),
                                           encoding="utf-8")
    (cartella / "elenco.json").write_text(json.dumps(
        {"pdf": str(d.pdf), "nome": d.nome, "voci": elenco}, ensure_ascii=False, indent=1), encoding="utf-8")
    scrivi_coda(d, coda)
    print(f"FORMULE - richieste: {len(da_chiedere)}")
    print(f"FORMULE - consegna: {cartella / 'richieste.md'}")
    return 0


# ---------------------------------------------------------------- applica


def si_chiude(latex: str) -> str:
    """Perche' un LaTeX non si chiude, o vuoto se si chiude: ogni graffa, ogni «\\left» e ogni ambiente si chiude con
    la sua chiusura, nell'ordine in cui si sono aperti; un ambiente, con il nome con cui si e' aperto."""
    pila: list[str] = []
    for m in re.finditer(r"\\(begin|end)\s*\{([^{}]*)\}|\\(left|right)(?![A-Za-z])|\\.|[{}]", latex, re.S):
        x = m.group()
        if m.group(1) == "begin":
            pila.append("\\end{" + m.group(2).strip() + "}")
        elif m.group(1) == "end":
            atteso = "\\end{" + m.group(2).strip() + "}"
            if not pila or pila[-1] != atteso:
                return (f"un ambiente si chiude con «{atteso}» senza essersi aperto cosi'" if not pila
                        or not pila[-1].startswith("\\end{") else f"un ambiente non si chiude con il suo nome: «{atteso}» "
                        f"dove si aspetta «{pila[-1]}»")
            pila.pop()
        elif m.group(3) == "left":
            pila.append("\\right")
        elif m.group(3) == "right":
            if not pila or pila[-1] != "\\right":
                return "un «\\right» non ha prima di lui il suo «\\left»: i «\\left» e i «\\right» non sono in pari"
            pila.pop()
        elif x == "{":
            pila.append("}")
        elif x == "}":
            if not pila or pila[-1] != "}":
                return "una graffa si chiude senza essersi aperta"
            pila.pop()
    if pila:
        return {"}": "una graffa resta aperta",
                "\\right": "un «\\left» resta senza il suo «\\right»: i «\\left» e i «\\right» non sono in pari"}.get(
                    pila[-1], "un ambiente non si chiude")
    if len(re.search(r"\\*$", latex.rstrip()).group()) % 2:
        return "una barra rovescia resta in fondo"
    return ""


def cifre_inventate(nuovo: str, latex_prima: str, parole: dict) -> str:
    """Le cifre che la formula nuova ha in piu' di quelle che la formula di prima, senza il suo numero d'equazione, e
    le parole della persona portano."""
    ha = collections.Counter(c for c in nuovo if c.isdigit())
    puo = collections.Counter(c for c in latex_prima + testo_delle_parole(parole) if c.isdigit())
    return "".join(sorted(c for c in ha if ha[c] > puo[c]))


def giudica(r: dict, scritto: str) -> tuple[str | None, str]:
    """La formula riscritta dall'agent, nella forma del .md, o None con la ragione per cui non diventa una proposta."""
    scritto = scritto.strip()
    if not scritto:
        return None, "l'agent non ha scritto niente"
    if scritto.upper().startswith(NON_LEGGO):
        return None, "l'agent non legge la formula: " + " ".join(scritto.split(":", 1)[-1].split())
    if "```" in scritto or "~~~" in scritto:
        return None, "la risposta porta un recinto di codice, e non il solo LaTeX"
    latex_prima, tag = spoglia(r["forma"], r["prima"])
    if "$" in scritto.replace("\\$", ""):
        return None, "la formula riscritta porta un «$»"
    if re.search(r"\\tag(?![A-Za-z])", scritto):
        return None, "la formula riscritta porta un numero d'equazione, che resta quello del .md"
    if r["forma"] == "in linea" and "\n" in scritto:
        return None, "la formula in linea riscritta va su piu' righe"
    if re.search(r"\n[ \t]*\n", scritto):
        return None, "la formula riscritta porta una riga vuota, che nel .md la spezzerebbe"
    perche = si_chiude(scritto)
    if perche:
        return None, f"la formula riscritta non si chiude: {perche}"
    if " ".join(scritto.split()) == " ".join(latex_prima.split()):
        return None, "la formula riscritta e' quella di prima"
    inventate = cifre_inventate(scritto, latex_prima, r["parole"])
    if inventate:
        return None, (f"la formula riscritta porta cifre che ne' la formula di prima ne' le parole della persona hanno: "
                      f"{', '.join(inventate)}")
    dopo = rivesti(r["forma"], scritto, tag)
    if numeri(dopo) != numeri(r["prima"]):
        return None, "la formula riscritta non porta lo stesso numero d'equazione di prima"
    return dopo, ""


def leggi_risposte(f: Path) -> dict[str, str]:
    try:
        testo = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except (OSError, UnicodeDecodeError):
        return {}
    pezzi = VOCE.split(testo)
    # una risposta ricopiata con il rientro dell'esempio perde il rientro comune delle sue righe
    return {pezzi[k]: textwrap.dedent(pezzi[k + 1].strip("\n")) for k in range(1, len(pezzi) - 1, 2)}


def perche_manca(f: Path, risposte: dict[str, str]) -> str:
    """Perche' una voce non ha la sua risposta: il file non c'e', o c'e' e non porta nessuna voce nella forma chiesta,
    o porta le altre e non questa."""
    try:
        pieno = bool(f.read_bytes().strip())
    except OSError:
        return "l'agent non ha risposto"
    if pieno and not risposte:
        return ("il file delle risposte c'e', ma non porta nessuna voce nella forma chiesta, «=== F0001» e sotto il "
                "LaTeX")
    return "l'agent non ha risposto a questa voce" if risposte else "l'agent non ha risposto"


def commento_della_proposta(r: dict, descritte: list[dict]) -> str:
    """Il commento di una proposta: la prova su cui si regge, con tutte le parole della persona, che dalla riga del
    registro escono e qui restano. descritte sono le descrizioni che la riga porta: su una richiesta nata dal testo
    che la persona legge le ha date dopo, e la proposta le porta accanto al testo."""
    p = r["parole"]
    dette = "; ".join(f"{x['chi']}: «{x['testo']}»" for x in descritte)
    if p["tipo"] == "descrizione":
        return f"{COMMENTO}, dalle descrizioni della persona: {dette}"
    return (f"{COMMENTO}, dal testo che la persona legge al posto di «{p['pezzo']}»: «{p['testo']}»"
            + (f"; e le descrizioni della persona: {dette}" if dette else ""))


def proposte_di_prima(d: C.Doc) -> tuple[list[dict] | None, str]:
    """Le righe del file delle proposte, o None con la ragione per cui non vi si scrive."""
    f = d.raw / f"proposte-giudici{d.suf}.csv"
    if not f.exists():
        return [], ""
    try:
        campi, righe = C.leggi_csv(f)
    except (OSError, UnicodeDecodeError, ValueError, csv.Error) as e:
        return None, f"il file delle proposte non si legge ({type(e).__name__})"
    if campi != CAMPI_PROPOSTE or any(None in x or None in x.values() for x in righe):
        return None, "il file delle proposte non e' nella forma che i programmi scrivono"
    return righe, ""


def applica(cartella: Path) -> int:
    try:
        elenco = json.loads((cartella / "elenco.json").read_text(encoding="utf-8"))
        d = C.Doc(Path(elenco["pdf"]), elenco.get("nome"))
        per_codice = {v["codice"]: v["chiave"] for v in elenco["voci"]}
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"FORMULE - la consegna {cartella} non si legge ({type(e).__name__}): niente applicato")
        return 1
    coda = leggi_coda(d)
    per_chiave = {r["chiave"]: r for r in coda}
    di_prima, perche = proposte_di_prima(d)
    if di_prima is None:
        print(f"FORMULE - {perche}: niente applicato")
        return 1
    risposte = leggi_risposte(cartella / "risposte.txt")
    testo_md = d.md.read_text(encoding="utf-8") if d.md.exists() else ""
    if CONFLITTO.search(testo_md):
        # una formula che sta in una sola delle due parti passerebbe per unica: su un testo che non si sa qual e' non
        # nasce nessuna proposta, e le richieste restano chieste
        print("FORMULE - il .md porta i marcatori di un conflitto: niente applicato, va sistemato prima")
        return 1
    oggi = datetime.date.today().isoformat()
    R = C.registro_del(d.f("registro"))
    righe_reg = {r["id"]: r for r in R.righe}
    nuove: dict[str, dict] = {}
    conta = collections.Counter()
    for codice, k in per_codice.items():
        r = per_chiave.get(k)
        if r is None or r.get("stato") != "chiesta":
            continue
        riga = righe_reg.get(r["id"])
        if codice not in risposte:
            dopo, perche = None, perche_manca(cartella / "risposte.txt", risposte)
        elif testo_md.count(r["prima"]) != 1:
            dopo, perche = None, "il .md e' cambiato da quando la richiesta e' nata, e non porta piu' la sua formula"
        elif riga is None or (riga.get("esito") or "").strip() or (riga.get("stato") or "aperto") != "aperto":
            dopo, perche = None, "il punto non e' piu' aperto nel registro"
        elif (riga.get("commento") or "").strip() and not persona.solo_descrizioni(riga.get("commento") or ""):
            dopo, perche = None, ("la riga del registro porta un altro commento oltre alle descrizioni, e una proposta "
                                  "non vi si approva: va sistemata prima")
        elif r["parole"]["tipo"] == "descrizione" and not (riga.get("commento") or "").strip():
            # la proposta porterebbe come prova un commento vuoto
            dopo, perche = None, "la riga del registro non porta piu' le descrizioni della persona"
        else:
            dopo, perche = giudica(r, risposte[codice])
        if dopo is None:
            r.update(stato="respinta", motivo=perche, risposta=risposte.get(codice, ""))
            conta["respinte"] += 1
            print(f"  punto {r['id']}: resta alla persona ({perche})")
            continue
        # le descrizioni che la riga porta adesso, anche quelle arrivate dopo la richiesta, qualunque sia il suo tipo:
        # escono dalla riga, e la proposta le porta tutte; nessuna si perde
        descritte = [{"chi": chi, "testo": testo} for chi, testo in
                     (persona.chi_e_parole(p) for p in persona.descrizioni_del_commento(riga.get("commento") or ""))]
        if r["parole"]["tipo"] == "descrizione":
            r["parole"]["descrizioni"] = descritte
        r.update(stato="proposta", dopo=dopo, proposta_il=oggi)
        conta["proposte"] += 1
        nuove[r["id"]] = {"id": r["id"], "prima": r["prima"], "dopo": dopo,
                          "commento": commento_della_proposta(r, descritte), "quando": oggi}
    if nuove:
        # prima le proposte, che portano le descrizioni nel loro commento, poi il registro, da cui escono: se il
        # registro non si scrive, le parole della persona stanno in tutti e due i posti, e in nessun caso in nessuno
        C.scrivi_csv(d.raw / f"proposte-giudici{d.suf}.csv", CAMPI_PROPOSTE,
                     [x for x in di_prima if x["id"] not in nuove] + list(nuove.values()))
        cambiata = False
        for rid in nuove:
            if (righe_reg[rid].get("commento") or "").strip():
                righe_reg[rid]["commento"] = ""
                cambiata = True
        if cambiata:
            try:
                R.scrivi()
            except (persona.FuoriForma, persona.Perdita) as e:
                scrivi_coda(d, coda)
                print(f"FORMULE - il registro non si scrive ({e}): le proposte sono scritte, ma le righe tengono il loro "
                      f"commento, e la persona non le puo' approvare finche' non si sistema")
                return 1
    scrivi_coda(d, coda)
    print(f"FORMULE - proposte: {conta['proposte']}, respinte: {conta['respinte']}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="La correzione dentro una formula: coda, consegna all'agent, proposte.")
    sub = ap.add_subparsers(dest="comando", required=True)
    a = sub.add_parser("raccogli")
    a.add_argument("pdf", type=Path)
    a.add_argument("--nome")
    b = sub.add_parser("prepara")
    b.add_argument("cartella", type=Path)
    b.add_argument("pdf", type=Path)
    b.add_argument("--nome")
    c = sub.add_parser("applica")
    c.add_argument("cartella", type=Path)
    x = ap.parse_args()
    if x.comando == "raccogli":
        return raccogli(C.Doc(x.pdf.resolve(), x.nome))
    if x.comando == "prepara":
        return prepara(x.cartella.resolve(), C.Doc(x.pdf.resolve(), x.nome))
    return applica(x.cartella.resolve())


if __name__ == "__main__":
    sys.exit(main())

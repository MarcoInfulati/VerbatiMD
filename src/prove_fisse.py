#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prove_fisse.py - le due prove fisse che una versione dei programmi passa prima di uscire (METODO X3 e X4).

Uso (con il Python dell'ambiente di MinerU: pdf2md.py e verifica.py, che il comando lancia, girano con lo stesso):
    <python di MinerU> -I -B src/prove_fisse.py fissa <file.pdf>[:sezione]   mette da parte la copia ferma di un documento
    <python di MinerU> -I -B src/prove_fisse.py fissa-errori [--per-tipo N]  genera l'insieme degli errori, o lo allunga
    <python di MinerU> -I -B src/prove_fisse.py documenti                    la prova sui documenti
    <python di MinerU> -I -B src/prove_fisse.py errori                       la prova con gli errori inseriti
    <python di MinerU> -I -B src/prove_fisse.py tutte                        le due prove, in un rapporto solo
    <python di MinerU> -I -B src/prove_fisse.py accetta <esito>              un esito letto e approvato diventa la base

Perche' esiste. Una versione nuova dei programmi non deve rompere cio' che una persona ha gia' approvato, e cio' che
chiude da solo deve avere un tasso d'errore misurato. Le due prove si rifanno a ogni versione, sugli stessi documenti e
sugli stessi errori, e si confrontano con l'esito che e' stato letto e accettato.

Dove stanno. Nel luogo «prove» (luoghi.py: VERBATIMD_PROVE, o <radice>/_prove-fisse), fuori dalla storia, perche'
portano il testo dei documenti:
    documenti/<cartella>/<voce>/<cartella>/       la copia ferma della cartella del documento: il PDF, il .md, le
                                                  letture, i registri, le correzioni e lo stato. <voce> e' la sezione
                                                  di un libro, o «_intero»; un libro si copia intero per ogni sezione
    documenti/<cartella>/<voce>/riferimento.json  le impronte del PDF, del .md e dei registri, lo stato della verifica,
                                                  l'impronta dei programmi che l'hanno riprodotta
    insieme-errori.json                           l'insieme fisso degli errori inseriti
    accettato.json                                l'esito della prova con gli errori che fa da base al confronto
    esiti/<data-ora>-<impronta>.md e .json        un rapporto per giro; la cartella con lo stesso nome tiene i documenti
                                                  rigenerati che non sono VERDI, per la lettura e per accetta
La copia ferma non si lavora mai: ogni giro lavora su una sua copia temporanea, e i programmi lanciati vedono come
cartelle di lavoro, delle copie, della porta e della consegna solo cartelle temporanee, con un file dei luoghi vuoto.

Fissare. «fissa» mette da parte la copia di un documento verificato, con 0 punti aperti: e' il testo che una persona
ha approvato, e il confronto n. 2 qui sotto vuole che resti verificato. La copia si tiene solo se la versione in uso la
riproduce: .md identico, stato uguale, niente di perso.

La prova sui documenti. Per ogni copia ferma: pdf2md.py e poi verifica.py --aggiorna, come la coda rigenera un
documento; poi tre confronti con la copia ferma:
  1. il testo del .md, riga per riga, le fini riga e i byte (index.md porta la data del giorno, e resta fuori);
  2. lo stato della verifica, senza la data: un documento verificato deve restarlo, con 0 punti aperti;
  3. cio' che una persona ha scritto: ogni correzione applicata, del registro e libera non ritirata, resta fra le
     applicate e al suo posto nel .md (correzione_persa), e ogni punto che una persona ha chiuso c'e' ancora. I
     registri non portano la posizione di una correzione: e' persa, ROSSO, quando la correzione non e' piu' fra le
     applicate o il suo dopo non c'e' piu' in tutto il .md; un tratto intorno che cambia, e un dopo che cala, o un
     prima che cresce, in una riga che cambia, anche se il testo torna com'era prima della correzione, sono DA
     LEGGERE, con il nome della correzione da guardare. Un dopo che si sposta senza che i conteggi cambino non si
     nomina: la riga cambiata si legge comunque. Una correzione firmata da una regola, fissa o generale, non l'ha
     scritta una persona: se non e' piu' fra le applicate e il suo prima non c'e' piu' in tutto il .md, un'altra regola
     ha cambiato quel testo, ed e' DA LEGGERE con la riga che cambia.
Il riferimento porta l'impronta di ogni file della copia ferma, con il suo percorso: il PDF, la mappa, le letture, i
registri, il .md. ROSSO, che ferma da solo: pdf2md o verifica cadono, o il loro .md, stato o rapporto non si leggono; si
perde cio' che una persona ha scritto (il n. 3); un file della copia ferma non ha piu' la sua impronta; il riferimento
non si riproduce con i programmi che l'hanno fissato o accettato; una cartella delle copie ferme non ha il suo
riferimento.json, o non si legge; non c'e' nessuna copia ferma. DA LEGGERE: righe, fini riga o byte del .md cambiati, o
lo stato cambiato, o una correzione da guardare (il n. 3): ogni riga si legge contro il PDF, una riga peggiorata ferma
la versione, e se sono tutte miglioramenti l'esito si accetta. VERDE: .md identico, stato uguale, niente di perso.

Che cosa fare per ogni ROSSO. Un ROSSO non si accetta: si toglie la causa, e si rifa' il giro.
  - pdf2md o verifica cadono, o il loro .md, stato o rapporto non si leggono: il messaggio e' nel rapporto; e' un
    difetto dei programmi, che si corregge, o dell'ambiente (qui sotto).
  - Si perde cio' che una persona ha scritto, una voce presa passa per buona, una correzione della regola diventa
    sbagliata: la versione non esce; si corregge il programma.
  - Un file della copia ferma non ha piu' la sua impronta: qualcuno l'ha toccato. Si rimette la cartella da una copia
    di sicurezza; se non c'e', si toglie documenti/<cartella>/<voce> e si rifissa il documento.
  - Una cartella delle copie ferme senza riferimento.json, o con un riferimento.json che non si legge: si toglie la
    cartella, e si rifissa il documento.
  - Nessuna copia ferma: si fissa un documento con «fissa». Nessun insieme degli errori: «fissa-errori».
  - L'insieme degli errori o accettato.json che non si leggono: si rimettono da una copia di sicurezza, o si riparte da
    zero (qui sotto).
  - Nessuna voce dell'insieme si applica alle copie ferme di oggi, o la verifica cade su un documento nella prova con
    gli errori: se le copie ferme sono cambiate tanto che nessun blocco si ritrova, si riparte da zero con l'insieme;
    se cade la verifica, come per pdf2md.
  - Il riferimento non si riproduce con gli stessi programmi: e' quasi sempre l'ambiente, qui sotto.

Un ROSSO dell'ambiente. L'impronta dice i programmi, non il Python ne' pypdfium2, che la verifica usa per leggere il
PDF. Se con gli stessi programmi cambia l'ambiente e la rigenerazione cambia, il riferimento «non si riproduce», ed e'
ROSSO, che non si accetta. Si leggono le righe cambiate contro il PDF: se l'ambiente le spiega e il testo approvato non
perde niente, si toglie la cartella documenti/<cartella>/<voce> e si rifissa il documento con la versione e l'ambiente
nuovi; altrimenti si torna all'ambiente di prima.

La prova con gli errori inseriti. L'insieme si genera una volta (prova_errori.genera), sul .md delle copie ferme, e si
salva: a ogni versione si rifanno quelle voci, senza ripescarle, ognuna con il giro senza errore e quello con l'errore
(prova_errori.rifai). Il file si allunga e non si riscrive: un tipo nuovo, o un documento nuovo, aggiungono voci, e le
voci di prima restano confrontabili. Una voce si ritrova per l'impronta del suo blocco, anche quando un .md rinnovato lo
sposta; una voce che non si ritrova e' non applicabile. Meno voci applicabili della base e' DA LEGGERE, e nessuna voce
applicabile e' ROSSO: una prova che non misura niente non e' mai VERDE. Un tipo gia' presente non si allunga con un
--per-tipo piu' alto: fissa-errori lo dice. Il rapporto da' per tipo, per documento e in totale il tasso delle voci
passate per buone, con l'intervallo di Clopper-Pearson al 95%, e il tasso d'errore delle correzioni della regola. Il
totale dipende dalla miscela dei tipi: il numero che conta e' il tasso per tipo. Il confronto e' appaiato, voce per
voce, con l'esito accettato: una voce presa o rimessa che passa per buona, o una correzione della regola che diventa
sbagliata, e' ROSSO; i miglioramenti, le voci nuove, le voci della base che oggi mancano e un insieme diverso da quello
accettato (accettato.json ne porta l'impronta) sono DA LEGGERE, perche' diventino la base solo con accetta. Senza un
esito accettato il giro e' DA LEGGERE. Una soglia sul tasso non c'e': la si decide dopo la prima misura. Per ripartire
da zero si tolgono insieme-errori.json e accettato.json: togliere il solo insieme non basta, perche' accettato.json
resta la base, e un insieme rigenerato con lo stesso seme sulle stesse copie ferme ha le stesse voci e la stessa
impronta.

L'esito. Ogni giro scrive il rapporto in esiti/ e finisce con la riga «PROVE FISSE - VERDE», «PROVE FISSE - DA LEGGERE»
o «PROVE FISSE - ROSSO», ed esce con 0, 1 o 2. Una fermata non e' un esito, ed esce con 3 e la riga «PROVE FISSE -
FERMATO: ...»: una dichiarazione dei luoghi sbagliata, il Python senza pypdfium2, una riga di comando che non si
capisce, un comando che non si fa («fissa» di un documento non verificato o gia' fissato, o con una sezione che non e'
un nome, «fissa-errori» senza copie ferme o su una copia ferma cambiata, un'accettazione rifiutata) e un errore del
programma. «fissa» che non tiene la copia, perche' la versione in uso non la riproduce, esce con 2; -h stampa l'aiuto ed
esce con 0. accetta <esito> - il nome del giro, o il suo .md o .json, in esiti/, con il percorso intero o dalla cartella
da cui si lancia - fa di un esito letto e approvato la base: le copie ferme dei documenti DA LEGGERE prendono il posto
delle vecchie, il riferimento di ogni documento dell'esito prende l'impronta dei suoi programmi, e la prova con gli
errori prende quell'esito come base. Non si accetta: un esito ROSSO; un esito la cui cartella rigenerata manca, non e'
piu' quella che il giro ha misurato, file per file, o non e' verificata con 0 punti aperti, come fissa vuole; un esito
partito da copie ferme, o da un insieme degli errori, che non sono piu' quelli di oggi; un esito piu' vecchio della base
accettata, della prova con gli errori o di un documento: accetta non torna indietro.

L'impronta della versione e' quella dei programmi di src/, calcolata qui sul testo dei file con le fini riga ridotte a
LF: chi installa da un archivio non ha Git, e la stessa versione deve dare la stessa impronta su ogni macchina.
"""
import argparse
import collections
import datetime
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
try:
    # i luoghi si leggono all'import, anche da banco, persona e lettura_c: una dichiarazione sbagliata ferma con il suo
    # messaggio «LUOGHI - ...», ed e' una fermata, non un esito
    import luoghi  # noqa: E402
    import persona  # noqa: E402  (il registro si legge da li', come lo legge la verifica)
    from banco import righe_cambiate, senza_pypdfium2, stile_fini_riga  # noqa: E402
    from lettura_c import intervalli  # noqa: E402
except SystemExit as e:
    if __name__ != "__main__":
        raise
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(f"PROVE FISSE - FERMATO: {e}")
    sys.exit(3)

PROVE = luoghi.PROVE
VERDE, DA_LEGGERE, ROSSO = "VERDE", "DA LEGGERE", "ROSSO"
USCITA = {VERDE: 0, DA_LEGGERE: 1, ROSSO: 2}
# una fermata non e' un esito delle prove: un comando che non si puo' fare, il Python sbagliato, un errore del programma
FERMATA = 3
INTERO = "_intero"   # la voce di un documento senza sezioni: una sezione non comincia con «_»
# i file dei programmi che fanno la versione: i programmi e la pagina del controllo; delle prove, la sola prova con gli
# errori inseriti, di cui la prova fissa usa le funzioni
PROGRAMMI = (".py", ".html")
# i file di _raw che portano cio' che una persona e la verifica hanno deciso: il riferimento ne tiene le impronte
REGISTRI = ("registro", "correzioni", "campione", "stato-verifica", "simboli")


class Fermata(Exception):
    """Un comando che non si fa, con il perche': esce con FERMATA, e non con il codice di un esito."""


def ferma(messaggio: str) -> int:
    print(f"PROVE FISSE - FERMATO: {messaggio}")
    return FERMATA


def peggiore(*colori: str) -> str:
    return max(colori, key=lambda c: USCITA[c], default=VERDE)


def impronta_file(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def impronta_md(f: Path) -> str:
    """L'impronta del testo di un .md, come pdf2md.impronta_md la calcola e la verifica la scrive nello stato: sul testo
    letto, con le fini riga tradotte. Si calcola qui perche' questo comando non importa pdf2md, che vuole pypdfium2."""
    return hashlib.sha256(f.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def impronta_programmi(cartella: Path = QUI) -> str:
    """L'impronta della versione: il nome e il testo di ogni programma di src/, nell'ordine dei nomi, con le fini riga
    ridotte a LF. Le prove dei programmi non vi entrano, salvo prova_errori.py; luoghi.json, di chi usa, nemmeno."""
    h = hashlib.sha256()
    for f in sorted(cartella.iterdir(), key=lambda p: p.name):
        if (not f.is_file() or f.suffix not in PROGRAMMI or f.name == "luoghi.json"
                or (f.name.startswith("prova_") and f.name != "prova_errori.py")):
            continue
        h.update(f.name.encode("utf-8") + b"\0" + f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def documento_e_nome(x: str) -> tuple[Path, str | None]:
    """«<file.pdf>[:sezione]»: il PDF e la sezione, come li legge prova_errori.py, con l'estensione in maiuscolo o in
    minuscolo."""
    m = re.fullmatch(r"(.*\.pdf):(.+)", x, re.I | re.S)
    return (Path(m.group(1)).resolve(), m.group(2)) if m else (Path(x).resolve(), None)


def leggi_json(f: Path):
    """Un file JSON, o None se non c'e' o non si legge: chi chiama dice che cosa vuol dire."""
    try:
        return json.loads(f.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def scrivi_json(f: Path, dati) -> None:
    """Scrive in un file accanto e poi lo mette al posto: un'interruzione non lascia un file a meta'."""
    f.parent.mkdir(parents=True, exist_ok=True)
    nuovo = f.with_name(f.name + ".nuovo")
    nuovo.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    persona.sostituisci_file(nuovo, f)


def suffisso(sezione: str | None) -> str:
    return f"-{sezione}" if sezione else ""


def voci_ferme() -> list[Path]:
    """Le cartelle delle copie ferme che hanno il loro riferimento, nell'ordine dei nomi."""
    base = PROVE / "documenti"
    if not base.is_dir():
        return []
    # (una cartella che comincia con «.» e' una copia che «fissa» sta ancora mettendo da parte)
    return [v for d in sorted(base.iterdir()) if d.is_dir() for v in sorted(d.iterdir())
            if v.is_dir() and not v.name.startswith(".") and (v / "riferimento.json").is_file()]


def senza_riferimento() -> list[Path]:
    """Le cartelle delle copie ferme senza il loro riferimento.json: il documento non si prova, e il rapporto lo dice."""
    base = PROVE / "documenti"
    if not base.is_dir():
        return []
    return [v for d in sorted(base.iterdir()) if d.is_dir() for v in sorted(d.iterdir())
            if v.is_dir() and not v.name.startswith(".") and not (v / "riferimento.json").is_file()]


def impronte_cartella(c: Path) -> dict:
    """L'impronta di ogni file di una cartella, con il suo percorso: il PDF, la mappa, le letture, i registri, il .md."""
    return {f.relative_to(c).as_posix(): impronta_file(f) for f in sorted(c.rglob("*")) if f.is_file()} \
        if c.is_dir() else {}


def impronta_di(impronte: dict) -> str:
    """Un'impronta sola per le impronte dei file di una cartella."""
    return hashlib.sha256(json.dumps(sorted(impronte.items())).encode("utf-8")).hexdigest()


def copia_cambiata(ferma: Path, rif: dict) -> list[str]:
    """I file della copia ferma che non hanno piu' l'impronta del riferimento, o che mancano, o che ci sono in piu'."""
    attese = rif.get("file")
    if not isinstance(attese, dict):
        return ["il riferimento non porta le impronte dei file"]
    oggi = impronte_cartella(ferma)
    return sorted({n for n in set(attese) | set(oggi) if attese.get(n) != oggi.get(n)})


def impronte_registri(raw: Path) -> dict:
    """Le impronte dei file di _raw che portano cio' che una persona e la verifica hanno deciso."""
    return {f.name: impronta_file(f) for f in sorted(raw.iterdir()) if f.is_file() and f.name.startswith(REGISTRI)} \
        if raw.is_dir() else {}


def ambiente_figlio(t: Path) -> dict:
    """L'ambiente dei programmi lanciati: le cartelle di lavoro, delle copie, della porta, della consegna e delle prove
    in t, con un file dei luoghi vuoto, cosi' un luoghi.json accanto ai programmi non li porta sui documenti veri; i
    luoghi della macchina che servono alla lettura - MinerU e la chiave dell'editore - restano quelli di chi usa."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(luoghi.PREFISSO)}
    vuoti = t / "luoghi-vuoti.json"
    vuoti.write_text("{}", encoding="utf-8")
    env.update(VERBATIMD_LUOGHI=str(vuoti), VERBATIMD_RADICE=str(t / "radice"), VERBATIMD_LAVORO=str(t / "lavoro"),
               VERBATIMD_COPIE=str(t / "copie"), VERBATIMD_INGRESSO=str(t / "porta"),
               VERBATIMD_USCITA=str(t / "consegna"), VERBATIMD_PROVE=str(t / "prove"),
               VERBATIMD_MINERU_KIT=str(luoghi.MINERU_KIT), VERBATIMD_MINERU_HOME=str(luoghi.MINERU_HOME),
               VERBATIMD_CHIAVE_ELSEVIER=str(luoghi.CHIAVE_ELSEVIER), PYTHONIOENCODING="utf-8")
    return env


def lancia(programma: str, *args, env=None) -> tuple[bool, str]:
    """Lancia un programma di src/ con questo interprete, isolato (-I -B), con l'uscita in UTF-8."""
    r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(QUI / programma), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    return r.returncode == 0, (r.stdout + r.stderr)[-2000:]


def rigenera(doc: Path, pdf: str, sezione: str | None, env: dict) -> tuple[str, str]:
    """pdf2md.py e poi verifica.py --aggiorna sulla cartella doc: la fase caduta e il suo messaggio, o due vuoti."""
    mappa = leggi_json(doc / "_raw" / f"mappa{suffisso(sezione)}.json")
    if not isinstance(mappa, dict) or "pagine" not in mappa:
        return "mappa", f"_raw/mappa{suffisso(sezione)}.json non si legge"
    extra = ["--pagine", intervalli(mappa["pagine"]), "--nome", sezione] if sezione else []
    ok, msg = lancia("pdf2md.py", doc / pdf, *extra, env=env)
    if not ok:
        return "pdf2md", msg
    # senza --riapri un documento verificato resterebbe tale, e la prova non vedrebbe che cosa i programmi di adesso ci trovano
    ok, msg = lancia("verifica.py", doc / pdf, *(["--nome", sezione] if sezione else []), "--aggiorna", "--riapri", env=env)
    return ("", "") if ok else ("verifica", msg)


# ---------------------------------------------------------------- i confronti della prova sui documenti

def verificato(stato) -> bool:
    return (isinstance(stato, dict) and str(stato.get("riga") or "").startswith("verificato")
            and stato.get("punti_aperti") == 0)


def senza_data(stato) -> dict:
    """Lo stato della verifica senza la data, anche dentro la riga: due giri in giorni diversi danno lo stesso stato."""
    if not isinstance(stato, dict):
        return {}
    s = {k: v for k, v in stato.items() if k != "data"}
    if isinstance(s.get("riga"), str):
        s["riga"] = re.sub(r"\d{4}-\d{2}-\d{2}", "<data>", s["riga"])
    return s


def chiuso_da_regola(chi) -> bool:
    """Un punto chiuso dai giudici, da una regola o dalla tabella dei simboli, non da una persona: lo stesso criterio
    di verifica.chiuso_da_regola, scritto qui perche' questo comando non importa verifica, che vuole pypdfium2."""
    c = (chi or "").strip().lower()
    return bool(re.fullmatch(r"giudici \d+/\d+", c)) or c.startswith(("regola generale", "regola fissa",
                                                                       "tabella dei simboli ("))


def applicate(raw: Path, sezione: str | None) -> list[dict]:
    """Le correzioni che il .md porta: quelle del registro fra le applicate di correzioni-esito, e le libere fra le
    applicate di correzioni-libere-esito, tolte le ritirate."""
    s = suffisso(sezione)
    fuori = []
    for registro, esito, nome in ((f"correzioni{s}.json", f"correzioni-esito{s}.json", "del registro"),
                                  (f"correzioni-libere{s}.json", f"correzioni-libere-esito{s}.json", "libera")):
        dati, fatte = leggi_json(raw / registro), leggi_json(raw / esito)
        if not isinstance(dati, dict) or not isinstance(fatte, dict):
            continue
        ritirate = {r.get("id") for r in dati.get("ritirate") or [] if isinstance(r, dict)}
        ids = set(fatte.get("applicate") or []) - ritirate
        fuori += [dict(c, genere=nome) for c in dati.get("correzioni") or []
                  if isinstance(c, dict) and c.get("id") in ids]
    return fuori


def tratti_cambiati(prima: str, dopo: str) -> list[tuple[str, str]]:
    """I tratti del .md che cambiano, riga per riga: per ognuno il testo del riferimento e quello rigenerato."""
    a, b = prima.splitlines(keepends=True), dopo.splitlines(keepends=True)
    passi = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    return [("".join(a[i1:i2]), "".join(b[j1:j2])) for op, i1, i2, j1, j2 in passi if op != "equal"]


def correzione_persa(c: dict, prima: str, dopo: str,
                     tratti: list[tuple[str, str]] | None = None) -> tuple[str | None, str | None]:
    """Se il .md rigenerato (dopo) ha perso una correzione che il .md di riferimento (prima) porta: la coppia (ROSSO, DA
    LEGGERE), con il perche' al suo posto e None nell'altro, o (None, None). I registri non portano la posizione
    della correzione nel .md: un testo che cambia puo' essere la correzione o lo stesso testo in un altro posto, e
    nessun confronto del testo lo distingue, nemmeno con il tratto «intorno» o con i tratti che cambiano, che sono
    righe vicine e non il posto della correzione. Per questo e' ROSSO il solo caso certo senza la posizione: il dopo
    non c'e' piu' in tutto il .md, perche' una delle sue volte era la correzione. DA LEGGERE, con la correzione
    nominata e la sua ragione: il tratto intorno, che la correzione porta quando il suo prima compare piu' volte,
    cambia; o le volte del dopo calano, o quelle del prima crescono, in una riga che cambia, contate riga per riga
    quando il tratto ha tante righe prima quante dopo e sul tratto intero altrimenti, anche quando il testo torna
    com'era prima della correzione. Dove i conteggi non cambiano - un dopo che si sposta nella stessa riga, o in un
    tratto che cambia il numero delle righe - la correzione non si nomina: la riga cambiata si legge comunque contro
    il PDF, ed e' il limite che solo la posizione nei registri toglie. Una correzione che va a capo sta a cavallo di
    righe che non cambiano, e si conta sul testo intero. Il prima e il dopo si contano ciascuno fuori dall'altro,
    quando l'uno contiene l'altro. tratti si calcola una volta per documento, e si passa."""
    p, d, intorno = c.get("prima") or "", c.get("dopo") or "", c.get("intorno") or ""
    if "\n" in p or "\n" in d:
        tratti = [(prima, dopo)]
    elif tratti is None:
        tratti = tratti_cambiati(prima, dopo)
    intorno_perso = False
    if intorno and p and intorno.count(p) == 1:
        atteso = intorno.replace(p, d, 1)
        if atteso in prima:
            def corretto(x: str) -> int:   # le volte del tratto corretto fuori da quello non corretto
                return x.count(atteso) - x.count(intorno) * intorno.count(atteso)
            # anche il tratto intorno non dice il posto: che cambi si legge, non ferma
            intorno_perso = corretto(dopo) < corretto(prima)

    def prima_fuori(x: str) -> int:   # le volte del prima fuori dal dopo, quando il dopo lo contiene
        return x.count(p) - (x.count(d) * d.count(p) if d else 0)

    def dopo_fuori(x: str) -> int:    # le volte del dopo fuori dal prima, quando il prima lo contiene
        return x.count(d) - x.count(p) * p.count(d)
    if d and dopo_fuori(prima) > 0 and dopo_fuori(dopo) == 0:
        return "il «dopo» non c'e' piu' nel .md" + (", fuori dal «prima» che lo contiene" if d in p else ""), None
    esce = rientra = torna = False
    for a, b in tratti:
        # riga per riga quando il tratto ha tante righe prima quante dopo: un dopo che passa da una riga all'altra
        # dello stesso tratto esce da una riga; altrimenti il tratto intero
        righe_a, righe_b = a.splitlines(keepends=True), b.splitlines(keepends=True)
        coppie = list(zip(righe_a, righe_b)) if len(righe_a) == len(righe_b) else [(a, b)]
        for x, y in coppie:
            e = bool(d) and dopo_fuori(y) < dopo_fuori(x)
            r = bool(p) and prima_fuori(y) > prima_fuori(x)
            esce, rientra = esce or e, rientra or r
            # torna com'era: la riga rigenerata e' quella del riferimento con una volta del dopo tornata prima; si
            # parte dalle volte del prima nella riga rigenerata, che sono poche
            torna = torna or (r and any(y[:i] + d + y[i + len(p):] == x for i in posti(y, p)))
    entra = intorno_perso and dopo.count(intorno) > prima.count(intorno)
    motivi = (["il tratto intorno alla correzione cambia: si guarda che la correzione sia ancora al suo posto"]
              * (intorno_perso and not entra)
              + ["il tratto intorno com'era prima della correzione compare nel .md: si guarda se e' lei che torna"]
              * entra
              + ["in una riga che cambia il testo torna com'era prima della correzione: si guarda se e' lei"] * torna
              + ["il «dopo» esce da una riga che cambia: si guarda che la correzione sia ancora al suo posto"]
              * (esce and not torna)
              + ["il «prima» rientra in una riga che cambia: si guarda che non sia la correzione che torna"]
              * (rientra and not torna))
    return None, ("; ".join(motivi) or None)


def posti(testo: str, cosa: str) -> list[int]:
    """Dove cosa comincia in testo, anche sovrapposto."""
    return [i for i in range(len(testo) + 1) if testo.startswith(cosa, i)]


def chiusi_da_persona(raw: Path, sezione: str | None) -> set[str]:
    """I punti di oggi del registro (stato «visto») che una persona ha chiuso."""
    f = raw / f"registro{suffisso(sezione)}.csv"
    if not f.exists():
        return set()
    R = persona.Registro(f)
    return {r["id"] for r in R.righe if (r.get("stato") or "").strip() == "visto"
            and (r.get("esito") or "").strip() and not chiuso_da_regola(r.get("chi"))}


def confronta(ferma: Path, nuova: Path, rif: dict) -> dict:
    """I tre confronti fra la copia ferma e la cartella rigenerata: il colore, i motivi, le righe cambiate."""
    sezione, s = rif.get("sezione"), suffisso(rif.get("sezione"))
    rossi, da_leggere = [], []
    md_f, md_n = ferma / rif["md"], nuova / rif["md"]
    prima = md_f.read_text(encoding="utf-8")
    dopo = md_n.read_text(encoding="utf-8") if md_n.exists() else None
    righe = []
    if dopo is None:
        rossi.append(f"il .md rigenerato, {rif['md']}, non c'e'")
        dopo = ""
    else:
        righe = righe_cambiate(prima, dopo)
        if righe:
            da_leggere.append(f"{len(righe)} righe cambiate, da leggere contro il PDF")
        fini = (stile_fini_riga(md_f.read_bytes()), stile_fini_riga(md_n.read_bytes()))
        if fini[0] != fini[1]:
            da_leggere.append(f"le fini riga del .md cambiano: {fini[0]} prima, {fini[1]} dopo")
        elif not righe and md_f.read_bytes() != md_n.read_bytes():
            # il testo letto traduce le fini riga, anche un CR da solo: i byte si confrontano a parte, come nel banco
            da_leggere.append("i byte del .md cambiano, con il testo uguale riga per riga (un CR da solo?)")
    stato_f = leggi_json(ferma / "_raw" / f"stato-verifica{s}.json")
    stato_n = leggi_json(nuova / "_raw" / f"stato-verifica{s}.json")
    if not isinstance(stato_n, dict):
        rossi.append("lo stato della verifica rigenerato non si legge")
    else:
        if verificato(stato_f) and not verificato(stato_n):
            da_leggere.append(f"il documento non e' piu' verificato: {stato_n.get('punti_aperti')} punti aperti")
        a, b = senza_data(stato_f), senza_data(stato_n)
        cambiati = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        if cambiati:
            da_leggere.append("lo stato della verifica cambia: " + ", ".join(cambiati))
    # cio' che una persona ha scritto
    nuove = {c.get("id") for c in applicate(nuova / "_raw", sezione)}
    tratti = tratti_cambiati(prima, dopo)
    for c in applicate(ferma / "_raw", sezione):
        if c.get("id") not in nuove:
            persa = f"la correzione {c['genere']} {c.get('id')} non e' piu' fra le applicate"
            if persona.scritta_da_una_regola(c.get("chi")) and (c.get("prima") or "") not in dopo:
                da_leggere.append(f"{persa}: l'ha scritta una regola, e il suo «prima», {c['prima']!r}, non c'e' piu' nel .md")
            else:
                rossi.append(persa)
        else:
            certo, dubbio = correzione_persa(c, prima, dopo, tratti)
            if certo:
                rossi.append(f"la correzione {c['genere']} {c.get('id')} non e' piu' al suo posto: {certo}")
            elif dubbio:
                da_leggere.append(f"la correzione {c['genere']} {c.get('id')} ({c.get('prima')!r} -> "
                                  f"{c.get('dopo')!r}): {dubbio}")
    try:
        persone = chiusi_da_persona(ferma / "_raw", sezione)
    except persona.FuoriForma as e:
        persone = set()
        rossi.append(f"il registro della copia ferma non si legge: {e}")
    # il rapporto si legge sempre: verifica.py lo scrive a ogni giro, e uno che non si legge e' un difetto anche
    # quando nessuna persona ha chiuso un punto
    rapporto = leggi_json(nuova / "_raw" / f"verifica{s}.json")
    if not isinstance(rapporto, dict) or not isinstance(rapporto.get("punti"), list):
        rossi.append("il rapporto della verifica rigenerato non si legge"
                     + (": i punti chiusi da una persona non si ritrovano" if persone else ""))
    elif persone:
        oggi = {p.get("id") for p in rapporto["punti"] if isinstance(p, dict)}
        for i in sorted(persone - oggi):
            rossi.append(f"il punto {i}, chiuso da una persona, non c'e' piu'")
    colore = ROSSO if rossi else DA_LEGGERE if da_leggere else VERDE
    return {"colore": colore, "rossi": rossi, "da_leggere": da_leggere, "righe": righe,
            "stato_prima": stato_f.get("riga") if isinstance(stato_f, dict) else None,
            "stato_dopo": stato_n.get("riga") if isinstance(stato_n, dict) else None,
            "md_sha256": hashlib.sha256(dopo.encode("utf-8")).hexdigest()}


def prova_documento(voce: Path, rif: dict, programmi: str, conserva: Path | None) -> dict:
    """La prova sui documenti per una copia ferma: una copia temporanea, la rigenerazione, i confronti. Una cartella
    rigenerata che non e' VERDE si conserva in conserva, per la lettura e per accetta."""
    ferma = voce / rif["documento"]
    esito = {"documento": rif["documento"], "sezione": rif.get("sezione"), "voce": voce.name}
    esito["partito_da"] = impronte_ferme(rif)
    cambiati = copia_cambiata(ferma, rif)
    if cambiati:
        return {**esito, "colore": ROSSO, "rossi": [non_ha_le_impronte(cambiati)], "da_leggere": [], "righe": []}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        nuova = t / "lavoro" / rif["documento"]
        shutil.copytree(ferma, nuova)
        fase, msg = rigenera(nuova, rif["pdf"], rif.get("sezione"), ambiente_figlio(t))
        if fase:
            esito.update(colore=ROSSO, rossi=[f"{fase} e' caduto"], da_leggere=[], righe=[], messaggio=msg)
        else:
            esito.update(confronta(ferma, nuova, rif))
        if esito["colore"] == DA_LEGGERE and rif.get("programmi") == programmi:
            esito["colore"] = ROSSO
            esito["rossi"] = ["con i programmi che l'hanno fissato o accettato il riferimento non si riproduce"]
        if esito["colore"] != VERDE and conserva is not None and nuova.exists():
            dest = conserva / "documenti" / rif["documento"] / voce.name / rif["documento"]
            shutil.copytree(nuova, dest)
            # accetta guarda che la cartella sia ancora quella che il giro ha misurato, file per file
            esito["conservata_sha256"] = impronta_di(impronte_cartella(dest))
            esito["conservata"] = dest.relative_to(PROVE).as_posix() if dest.is_relative_to(PROVE) else str(dest)
    return esito


def impronte_ferme(rif: dict) -> dict:
    """Le impronte della copia ferma da cui un giro parte, dopo che il giro le ha ritrovate sul disco: accetta le
    confronta con quelle di oggi."""
    return {"cartella_sha256": impronta_di(rif["file"]) if isinstance(rif.get("file"), dict) else None,
            "md_sha256": rif.get("md_sha256")}


def non_ha_le_impronte(cambiati: list[str]) -> str:
    return ("la copia ferma non ha piu' le impronte del riferimento: qualcuno l'ha cambiata, e non si lavora ("
            + ", ".join(cambiati[:10]) + (f" e altri {len(cambiati) - 10}" if len(cambiati) > 10 else "") + ")")


def prova_documenti(programmi: str, conserva: Path | None) -> dict:
    esiti = []
    for voce in senza_riferimento():
        esiti.append({"documento": voce.parent.name, "sezione": None, "voce": voce.name, "colore": ROSSO,
                      "rossi": ["la cartella delle copie ferme non ha il suo riferimento.json: il documento non si "
                                "prova. Si toglie la cartella, e si rifissa il documento"], "da_leggere": [], "righe": []})
    for voce in voci_ferme():
        rif = leggi_json(voce / "riferimento.json")
        if not isinstance(rif, dict):
            esiti.append({"documento": voce.parent.name, "sezione": None, "voce": voce.name, "colore": ROSSO,
                          "rossi": ["riferimento.json non si legge"], "da_leggere": [], "righe": []})
            continue
        try:
            esiti.append(prova_documento(voce, rif, programmi, conserva))
        except Exception as e:  # noqa: BLE001 - un documento che non si lavora non fa perdere il rapporto degli altri
            esiti.append({"documento": rif.get("documento"), "sezione": rif.get("sezione"), "voce": voce.name,
                          "colore": ROSSO, "rossi": [f"il documento non si lavora: {type(e).__name__}: {e}"],
                          "da_leggere": [], "righe": []})
        print(f"documenti: {esiti[-1]['documento']}{' / ' + esiti[-1]['sezione'] if esiti[-1].get('sezione') else ''}"
              f" - {esiti[-1]['colore']}", flush=True)
    colore = peggiore(*(e["colore"] for e in esiti)) if esiti else ROSSO
    motivi = [] if esiti else ["nessuna copia ferma: si mette da parte con «fissa»"]
    return {"colore": colore, "motivi": motivi, "documenti": esiti}


def riferimento_di(doc: Path, pdf: Path, sezione: str | None, md: str, programmi: str) -> dict:
    raw = doc / "_raw"
    registri = impronte_registri(raw)
    return {"documento": doc.name, "sezione": sezione, "pdf": pdf.name, "pdf_sha256": impronta_file(doc / pdf.name),
            "md": md, "md_sha256": impronta_md(doc / md), "registri": registri, "file": impronte_cartella(doc),
            "stato": leggi_json(raw / f"stato-verifica{suffisso(sezione)}.json"), "programmi": programmi,
            "fissato": datetime.datetime.now().isoformat(timespec="seconds")}


def fissa(argomento: str) -> int:
    """Mette da parte la copia ferma di un documento, se la versione in uso la riproduce: .md identico, stato uguale,
    niente di perso. Altrimenti non la tiene, e dice perche'."""
    pdf, sezione = documento_e_nome(argomento)
    if sezione is not None and (sezione.strip() in ("", ".", "..") or sezione.startswith("_")
                                or any(x in sezione for x in "/\\")):
        # la sezione da' il nome alla cartella della copia ferma: non deve uscire da documenti/<cartella>, e «_» in testa
        # e' della voce di un documento intero
        return ferma(f"la sezione {sezione!r} non e' un nome di sezione")
    if not pdf.is_file():
        return ferma(f"il PDF non c'e': {pdf}")
    doc = pdf.parent
    mappa = leggi_json(doc / "_raw" / f"mappa{suffisso(sezione)}.json")
    if not isinstance(mappa, dict) or "file" not in mappa:
        return ferma(f"_raw/mappa{suffisso(sezione)}.json di {doc.name} non c'e' o non si legge: il documento non e' "
                     "stato convertito")
    stato = leggi_json(doc / "_raw" / f"stato-verifica{suffisso(sezione)}.json")
    if not verificato(stato):
        return ferma(f"{doc.name}{' / ' + sezione if sezione else ''} non e' verificato con 0 punti aperti: si fissa "
                     "il testo che una persona ha approvato. Stato: "
                     + (str(stato.get("riga")) if isinstance(stato, dict) else "nessuno"))
    voce = PROVE / "documenti" / doc.name / (sezione or INTERO)
    if voce.exists() and not (voce / "riferimento.json").is_file():
        return ferma(f"la cartella {voce} c'e' senza riferimento.json: si toglie, e si rifissa")
    if voce.exists():
        return ferma(f"la copia ferma di {doc.name}{' / ' + sezione if sezione else ''} c'e' gia': si rinnova solo "
                     "con «accetta»")
    programmi = impronta_programmi()
    in_corso = voce.with_name("." + voce.name + "-in-corso")
    if in_corso.exists():
        shutil.rmtree(in_corso)
    shutil.copytree(doc, in_corso / doc.name)
    try:
        rif = riferimento_di(in_corso / doc.name, pdf, sezione, mappa["file"], programmi)
        esito = prova_documento(in_corso, rif, programmi, None)
    except BaseException:
        shutil.rmtree(in_corso, ignore_errors=True)
        raise
    if esito["colore"] != VERDE:
        shutil.rmtree(in_corso, ignore_errors=True)
        print(f"La versione in uso non riproduce {doc.name}{' / ' + sezione if sezione else ''}: la copia non si tiene.")
        for m in esito["rossi"] + esito["da_leggere"]:
            print(f"  - {m}")
        for r in esito["righe"][:40]:
            print(f"    {r}")
        print(f"PROVE FISSE - {ROSSO}")
        return USCITA[ROSSO]
    scrivi_json(in_corso / "riferimento.json", rif)
    persona.riprova(os.replace, in_corso, voce)
    print(f"Copia ferma: {voce}")
    print(f"  .md {rif['md']}, impronta {rif['md_sha256']}; PDF {rif['pdf_sha256']}")
    print(f"  stato: {(rif['stato'] or {}).get('riga') if isinstance(rif['stato'], dict) else 'nessuno'}")
    print(f"  programmi: {programmi}")
    print(f"PROVE FISSE - {VERDE}")
    return USCITA[VERDE]


# ---------------------------------------------------------------- la prova con gli errori inseriti

def errori_importati():
    """prova_errori, che importa verifica e con lei pypdfium2: c'e' solo nel Python di MinerU."""
    try:
        import prova_errori
    except ImportError as e:
        raise Fermata(f"la prova con gli errori vuole il Python dell'ambiente di MinerU ({e})") from None
    return prova_errori


def copia_temporanea(t: Path, voce: Path, rif: dict) -> Path:
    """Il PDF della copia ferma, copiata in t: la verifica legge li', e la copia ferma resta com'e'."""
    shutil.copytree(voce / rif["documento"], t / rif["documento"])
    return t / rif["documento"] / rif["pdf"]


def fissa_errori(per_tipo: int) -> int:
    """Genera le voci che l'insieme non ha ancora - un documento nuovo, un tipo nuovo - e le aggiunge, senza toccare le
    altre."""
    PE = errori_importati()
    f = PROVE / "insieme-errori.json"
    insieme = leggi_json(f) if f.exists() else {"seme": PE.SEME, "voci": []}
    if not isinstance(insieme, dict) or not isinstance(insieme.get("voci"), list):
        return ferma(f"{f} non si legge: non si riscrive da qui")
    ferme = voci_ferme()
    if not ferme:
        return ferma("nessuna copia ferma: l'insieme degli errori si genera sulle copie ferme, che si mettono da parte "
                     "con «fissa»")
    for voce in ferme:
        rif = leggi_json(voce / "riferimento.json")
        cambiati = copia_cambiata(voce / rif["documento"], rif) if isinstance(rif, dict) else ["riferimento.json"]
        if cambiati:
            return ferma(f"{voce.parent.name} / {voce.name}: " + non_ha_le_impronte(cambiati))
    if insieme["voci"] and insieme.get("per_tipo") not in (None, per_tipo):
        print(f"I tipi gia' presenti restano come sono, generati con --per-tipo {insieme['per_tipo']}: --per-tipo "
              f"{per_tipo} vale solo per i tipi e i documenti nuovi. Per cambiarli si riparte da zero (vedi il cappello)")
    insieme.setdefault("per_tipo", per_tipo)
    ids = {v["id"] for v in insieme["voci"]}
    presenti = collections.defaultdict(set)
    for v in insieme["voci"]:
        presenti[(v["documento"], v.get("sezione"))].add(v["tipo"])
    aggiunte = collections.Counter()
    for voce in ferme:
        rif = leggi_json(voce / "riferimento.json")
        chiave = (rif["documento"], rif.get("sezione"))
        with tempfile.TemporaryDirectory() as t:
            v = PE.verifica.Verifica(copia_temporanea(Path(t), voce, rif), rif.get("sezione"))
            for nuova in PE.genera(v, rif["documento"], rif.get("sezione"), per_tipo, presenti[chiave]):
                if nuova["id"] not in ids:
                    ids.add(nuova["id"])
                    insieme["voci"].append(nuova)
                    aggiunte[chiave] += 1
    if aggiunte:
        scrivi_json(f, insieme)
    else:
        print("Nessuna voce aggiunta: ogni tipo di ogni copia ferma c'e' gia' nell'insieme")
    for (d, s), n in sorted(aggiunte.items(), key=lambda x: (x[0][0], x[0][1] or "")):
        print(f"{d}{' / ' + s if s else ''}: {n} voci aggiunte")
    print(f"Insieme: {f}, {len(insieme['voci'])} voci" + (f", impronta {impronta_file(f)}" if f.exists() else ""))
    return USCITA[VERDE]


def confronto_appaiato(esiti: dict[str, dict], base: dict | None, PE) -> dict:
    """Voce per voce, contro l'esito accettato: le voci peggiorate (presa o rimessa che passa per buona), le correzioni
    della regola diventate sbagliate, le migliorate, le cambiate in altro modo e le nuove."""
    fuori = {k: [] for k in ("peggiorate", "regola_peggiorate", "migliorate", "cambiate", "nuove", "mancanti")}
    if base is None:
        return fuori
    fuori["mancanti"] = sorted(i for i in base if i not in esiti)
    buone = (PE.PRESO, PE.RIMESSO)
    for i, e in esiti.items():
        b = base.get(i)
        if b is None:
            fuori["nuove"].append(i)
            continue
        sbagliate = {json.dumps(c["chiave"]) for c in e.get("correzioni", []) if not c["giusta"]}
        prima = {json.dumps(c["chiave"]) for c in b.get("correzioni", []) if not c["giusta"]}
        if b["esito"] in buone and e["esito"] == PE.PASSATO:
            fuori["peggiorate"].append(i)
        elif b["esito"] == PE.PASSATO and e["esito"] in buone:
            fuori["migliorate"].append(i)
        elif b["esito"] != e["esito"]:
            fuori["cambiate"].append(i)
        if sbagliate - prima:
            fuori["regola_peggiorate"].append(i)
        elif prima - sbagliate and i not in fuori["migliorate"]:
            fuori["migliorate"].append(i)
    return fuori


def prova_errori() -> dict:
    """Rifa' l'insieme fisso sul .md delle copie ferme, con la verifica in uso, e lo confronta con la base."""
    PE = errori_importati()
    f = PROVE / "insieme-errori.json"
    insieme = leggi_json(f)
    if not isinstance(insieme, dict) or not isinstance(insieme.get("voci"), list):
        return {"colore": ROSSO, "motivi": [f"l'insieme degli errori non c'e' o non si legge ({f}): si genera con "
                                            "«fissa-errori»"], "voci": [], "esiti": {}}
    voci = insieme["voci"]
    per_doc = collections.defaultdict(list)
    for v in voci:
        per_doc[(v["documento"], v.get("sezione"))].append(v)
    esiti, motivi, partito_da = {}, [], {}
    for (d, s), sue in sorted(per_doc.items(), key=lambda x: (x[0][0], x[0][1] or "")):
        voce = PROVE / "documenti" / d / (s or INTERO)
        rif = leggi_json(voce / "riferimento.json")
        if not isinstance(rif, dict):
            for v in sue:
                esiti[v["id"]] = {"id": v["id"], "esito": PE.NON_APPLICABILE, "perche": "la copia ferma non c'e'"}
            continue
        cambiati = copia_cambiata(voce / rif["documento"], rif)
        if cambiati:
            motivi.append(f"{d}{' / ' + s if s else ''}: " + non_ha_le_impronte(cambiati))
            continue
        partito_da[f"{d}/{voce.name}"] = impronte_ferme(rif)
        try:
            with tempfile.TemporaryDirectory() as t:
                v = PE.verifica.Verifica(copia_temporanea(Path(t), voce, rif), s)
                v.prepara()
                originale, cache = list(v.md), {}
                for x in sue:
                    esiti[x["id"]] = PE.rifai(v, x, originale, cache)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - un documento su cui la verifica cade, o si ferma con
            # un messaggio, non fa perdere gli altri
            motivi.append(f"{d}{' / ' + s if s else ''}: la verifica cade ({type(e).__name__}: {e})")
        print(f"errori: {d}{' / ' + s if s else ''} - {sum(1 for x in sue if x['id'] in esiti)} voci rifatte",
              flush=True)
    f_acc = PROVE / "accettato.json"
    accettato = leggi_json(f_acc)
    if f_acc.exists() and not (isinstance(accettato, dict) and isinstance(accettato.get("errori"), dict)):
        motivi.append(f"{f_acc} c'e' e non si legge: la base non c'e', e non si riscrive da qui. Si rimette da una "
                      "copia, o si riparte da zero")
        accettato = None
    base = accettato.get("errori") if isinstance(accettato, dict) else None
    confronto = confronto_appaiato(esiti, base, PE)
    # le voci che si sono potute rifare: un insieme che non si applica piu' non misura niente, e non e' mai VERDE
    applicabili = sum(1 for e in esiti.values() if e["esito"] != PE.NON_APPLICABILE)
    applicabili_base = sum(1 for e in (base or {}).values() if e.get("esito") != PE.NON_APPLICABILE)
    if not applicabili:
        motivi.append("nessuna voce dell'insieme si applica alle copie ferme di oggi: la prova non misura niente")
    elif applicabili < applicabili_base:
        confronto["meno_applicabili"] = [f"{applicabili} voci applicabili, e la base ne ha {applicabili_base}"]
    # una copia ferma fissata dopo l'ultimo fissa-errori non ha voci: la prova con gli errori non la misura
    for voce in voci_ferme():
        rif = leggi_json(voce / "riferimento.json")
        if isinstance(rif, dict) and (rif.get("documento"), rif.get("sezione")) not in per_doc:
            confronto.setdefault("senza_voci", []).append(
                rif.get("documento", "") + (f" / {rif['sezione']}" if rif.get("sezione") else ""))
    impronta_insieme = impronta_file(f)
    altro_insieme = base is not None and accettato.get("insieme_sha256") != impronta_insieme
    if confronto["peggiorate"] or confronto["regola_peggiorate"] or motivi:
        colore = ROSSO
    elif base is None or altro_insieme or any(confronto.get(k) for k in ("migliorate", "cambiate", "nuove", "mancanti",
                                                                           "meno_applicabili", "senza_voci")):
        colore = DA_LEGGERE
    else:
        colore = VERDE
    if base is None:
        motivi.append("nessun esito accettato: il confronto appaiato non c'e', e il giro si legge e si accetta")
    motivi += [f"meno voci applicabili della base: {m}" for m in confronto.get("meno_applicabili", [])]
    motivi += [f"{d}: la copia ferma non ha voci nell'insieme degli errori, e la prova non la misura: si lancia "
               "«fissa-errori»" for d in confronto.get("senza_voci", [])]
    if altro_insieme:
        motivi.append(f"l'insieme degli errori non e' quello dell'esito accettato (impronta {impronta_insieme}, "
                      f"accettato {accettato.get('insieme_sha256')}): il confronto appaiato vale per le voci comuni")
    return {"colore": colore, "motivi": motivi, "insieme_sha256": impronta_insieme, "voci": voci, "esiti": esiti,
            "partito_da": partito_da,
            "base": accettato.get("esito") if isinstance(accettato, dict) else None, "confronto": confronto,
            "per_tipo": PE.tassi(voci, esiti),
            "per_documento": PE.tassi(voci, esiti, lambda v: v["documento"] + (" / " + v["sezione"]
                                                                                if v.get("sezione") else "")),
            "totale": PE.tassi(voci, esiti, lambda v: "totale").get("totale")}


# ---------------------------------------------------------------- il rapporto

def per_cento(x) -> str:
    return "—" if x is None else f"{100 * x:.1f}%"


def riga_tassi(nome: str, t: dict) -> str:
    iv = t["intervallo"]
    ri = t["regola_intervallo"]
    return (f"| {nome} | {t['applicabili']} | {t['presi']} | {t['rimessi']} | {t['passati']} | "
            f"{per_cento(t['tasso'])}{f' ({per_cento(iv[0])}–{per_cento(iv[1])})' if iv else ''} | "
            f"{t['regola_giuste']} | {t['regola_sbagliate']} | "
            f"{per_cento(t['regola_tasso'])}{f' ({per_cento(ri[0])}–{per_cento(ri[1])})' if ri else ''} | "
            f"{t['non_applicabili']} |")


TESTA_TASSI = ["| {} | Applicabili | Prese | Rimesse dalla regola | Passate per buone | Tasso delle passate (95%) | "
               "Correzioni della regola giuste | Sbagliate | Errore della regola (95%) | Non applicabili |",
               "|---|---|---|---|---|---|---|---|---|---|"]


def rapporto(dati: dict) -> list[str]:
    righe = [f"# Prove fisse — {dati['quando']}", "", f"Programmi: `{dati['programmi']}`", "",
             f"Esito: **{dati['colore']}**", ""]
    doc = dati.get("documenti")
    if doc is not None:
        righe += ["## La prova sui documenti", "", "| Documento | Esito | Perche' |", "|---|---|---|"]
        for e in doc["documenti"]:
            nome = e["documento"] + (f" / {e['sezione']}" if e.get("sezione") else "")
            righe.append(f"| {nome} | {e['colore']} | {'; '.join(e['rossi'] + e['da_leggere']) or '—'} |")
        righe += [f"- {m}" for m in doc["motivi"]] + [""]
        for e in doc["documenti"]:
            if e["colore"] == VERDE:
                continue
            nome = e["documento"] + (f" / {e['sezione']}" if e.get("sezione") else "")
            righe += [f"### {nome} — {e['colore']}", ""]
            righe += [f"- {m}" for m in e["rossi"] + e["da_leggere"]]
            if e.get("stato_prima") is not None or e.get("stato_dopo") is not None:
                righe += [f"- stato prima: {e.get('stato_prima')}", f"- stato dopo: {e.get('stato_dopo')}"]
            if e.get("conservata"):
                righe.append(f"- la cartella rigenerata: `{e['conservata']}`")
            if e.get("messaggio"):
                righe += ["", "```", e["messaggio"], "```"]
            if e["righe"]:
                righe += ["", "Ogni riga si legge contro il PDF (METODO X3):", "", "```diff", *e["righe"], "```"]
            righe.append("")
    err = dati.get("errori")
    if err is not None:
        righe += ["## La prova con gli errori inseriti", ""]
        righe += [f"- {m}" for m in err["motivi"]]
        if err.get("insieme_sha256"):
            righe += [f"- insieme: {len(err['voci'])} voci, impronta `{err['insieme_sha256']}`",
                      f"- base del confronto: {err.get('base') or 'nessuna'}"]
        righe.append("")
        if err.get("per_tipo"):
            righe += ["Il tasso che conta e' quello per tipo: il totale dipende dalla miscela dei tipi nell'insieme.",
                      "", TESTA_TASSI[0].format("Tipo d'errore"), TESTA_TASSI[1]]
            righe += [riga_tassi(t, v) for t, v in err["per_tipo"].items()]
            if err.get("totale"):
                righe.append(riga_tassi("**Totale**", err["totale"]))
            righe += ["", TESTA_TASSI[0].format("Documento"), TESTA_TASSI[1]]
            righe += [riga_tassi(d, v) for d, v in err["per_documento"].items()]
            righe.append("")
        voce_di = {v["id"]: v for v in err["voci"]}

        def descrivi(i: str) -> str:
            v = voce_di.get(i, {})
            e = err["esiti"].get(i, {})
            if not v:
                return f"- `{i}`: la voce non e' nell'insieme di oggi"
            return (f"- `{i}` {v.get('tipo')}, {v.get('documento')}{' / ' + v['sezione'] if v.get('sezione') else ''}, "
                    f"riga {v.get('riga')}: {v.get('descrizione')} — {e.get('esito')}")
        conf = err.get("confronto") or {}
        for chiave, titolo in (("peggiorate", "Voci peggiorate: prese o rimesse, ora passate per buone (fermano)"),
                               ("regola_peggiorate", "Correzioni della regola diventate sbagliate (fermano)"),
                               ("migliorate", "Voci migliorate"), ("cambiate", "Voci cambiate in altro modo"),
                               ("nuove", "Voci senza un esito accettato"),
                               ("mancanti", "Voci della base che oggi mancano")):
            if conf.get(chiave):
                righe += [f"### {titolo}", ""] + [descrivi(i) for i in conf[chiave]] + [""]
        sbagliate = [(i, c) for i, e in err["esiti"].items() for c in e.get("correzioni", []) if not c["giusta"]]
        if sbagliate:
            righe += ["### Correzioni sbagliate della regola", ""]
            righe += [f"{descrivi(i)}: darebbe `{c['darebbe']}`" for i, c in sbagliate] + [""]
        PE = errori_importati()
        passate = [i for i, e in err["esiti"].items() if e["esito"] == PE.PASSATO]
        if passate:
            righe += ["### Voci passate per buone", ""] + [descrivi(i) for i in passate] + [""]
    return righe


def scrivi_esito(dati: dict, base: str) -> Path:
    cartella = PROVE / "esiti"
    scrivi_json(cartella / f"{base}.json", dati)
    f = cartella / f"{base}.md"
    f.write_text("\n".join(rapporto(dati)) + "\n", encoding="utf-8")
    return f


def nome_di_giro(programmi: str) -> str:
    """Il nome di un giro: la data e l'ora, con i secondi e un numero in coda se serve, e l'impronta dei programmi."""
    cartella = PROVE / "esiti"
    ora = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    base, k = f"{ora}-{programmi[:12]}", 2
    while any((cartella / f"{base}{x}").exists() for x in ("", ".json", ".md")):
        base, k = f"{ora}-{k}-{programmi[:12]}", k + 1
    return base


def giro(documenti: bool, errori: bool) -> int:
    if documenti and senza_pypdfium2():
        return ferma(SENZA_PYPDFIUM2)
    programmi = impronta_programmi()
    base = nome_di_giro(programmi)
    # il momento con i microsecondi: accetta non torna indietro rispetto a un esito accettato dopo
    dati = {"programmi": programmi, "quando": datetime.datetime.now().isoformat(timespec="microseconds"), "nome": base}
    if documenti:
        dati["documenti"] = prova_documenti(programmi, PROVE / "esiti" / base)
    if errori:
        dati["errori"] = prova_errori()
    dati["colore"] = peggiore(*(dati[p]["colore"] for p in ("documenti", "errori") if p in dati))
    f = scrivi_esito(dati, base)
    print(f"Rapporto: {f}")
    print(f"PROVE FISSE - {dati['colore']}")
    return USCITA[dati["colore"]]


def accetta(nome: str) -> int:
    """Fa di un esito letto e approvato la base: vedi il cappello."""
    def in_json(x: Path) -> Path:   # il nome del giro, o il suo rapporto .md o .json: si legge il .json
        return x.with_suffix(".json") if x.suffix == ".md" else x if x.suffix == ".json" else x.with_name(x.name + ".json")
    # un percorso, intero o dalla cartella da cui si lancia, oppure un nome in esiti/
    candidati = [in_json(Path(nome))] + ([] if Path(nome).is_absolute() else [in_json(PROVE / "esiti" / nome)])
    f = next((x for x in candidati if x.is_file()), candidati[-1])
    dati = leggi_json(f)
    if not isinstance(dati, dict) or "colore" not in dati:
        return ferma(f"l'esito {f} non c'e' o non si legge")
    if dati["colore"] == ROSSO:
        return ferma(f"l'esito {f.stem} e' ROSSO: un esito ROSSO non si accetta")
    f_acc = PROVE / "accettato.json"
    if dati.get("errori") is not None and f_acc.exists() and not isinstance(leggi_json(f_acc), dict):
        return ferma(f"{f_acc} c'e' e non si legge: non si riscrive da qui. Si rimette da una copia, o si riparte da zero")
    doc = (dati.get("documenti") or {}).get("documenti") or []
    # prima si guarda che ogni cartella da mettere al suo posto ci sia, poi si cambia: un esito accettato a meta' non
    # dice piu' quale base valga
    rifiuti = []
    quando = str(dati.get("quando") or "")
    acc = leggi_json(f_acc)
    if dati.get("errori") is not None and isinstance(acc, dict) and str(acc.get("quando") or "") > quando:
        rifiuti.append(f"la prova con gli errori ha gia' una base accettata piu' recente ({acc.get('esito')}): accetta "
                       "non torna indietro")
    for e in doc:
        nome_doc = e["documento"] + (f" / {e['sezione']}" if e.get("sezione") else "")
        rif = leggi_json(PROVE / "documenti" / e["documento"] / e["voce"] / "riferimento.json")
        if isinstance(rif, dict) and str(rif.get("accettato_quando") or "") > quando:
            rifiuti.append(f"{nome_doc}: il riferimento viene da un esito accettato piu' recente ({rif.get('accettato')}): "
                           "accetta non torna indietro")
        if not isinstance(rif, dict) or impronte_ferme(rif) != e.get("partito_da"):
            rifiuti.append(f"{nome_doc}: l'esito e' partito da una copia ferma che non e' piu' quella di oggi (un'altra "
                           "accettazione l'ha rinnovata, o e' stata tolta): si rifa' il giro")
        elif cambiati := copia_cambiata(PROVE / "documenti" / e["documento"] / e["voce"] / e["documento"], rif):
            rifiuti.append(f"{nome_doc}: " + non_ha_le_impronte(cambiati))
        if e["colore"] != DA_LEGGERE:
            continue
        cartella = PROVE / (e.get("conservata") or "-")
        if not cartella.is_dir():
            rifiuti.append(f"{nome_doc}: la cartella rigenerata non c'e' piu'")
        elif not isinstance(rif, dict) or not (cartella / rif["md"]).is_file() \
                or impronta_md(cartella / rif["md"]) != e.get("md_sha256") \
                or impronta_di(impronte_cartella(cartella)) != e.get("conservata_sha256"):
            rifiuti.append(f"{nome_doc}: la cartella rigenerata non e' piu' quella che il giro ha misurato")
        elif not verificato(leggi_json(cartella / "_raw" / f"stato-verifica{suffisso(e.get('sezione'))}.json")):
            # come fissa: la copia ferma e' un testo verificato, e il confronto n. 2 vuole che lo resti
            rifiuti.append(f"{nome_doc}: la cartella rigenerata non e' verificata con 0 punti aperti, e una copia ferma "
                           "lo deve essere")
    err = dati.get("errori")
    if err is not None:
        for chiave, impronte in (err.get("partito_da") or {}).items():
            d, v = chiave.rsplit("/", 1)
            rif = leggi_json(PROVE / "documenti" / d / v / "riferimento.json")
            if not isinstance(rif, dict) or impronte_ferme(rif) != impronte:
                rifiuti.append(f"{chiave}: la prova con gli errori e' partita da una copia ferma che non e' piu' quella "
                               "di oggi: si rifa' il giro")
            elif cambiati := copia_cambiata(PROVE / "documenti" / d / v / rif["documento"], rif):
                rifiuti.append(f"{chiave}: " + non_ha_le_impronte(cambiati))
        insieme = PROVE / "insieme-errori.json"
        if not insieme.is_file() or impronta_file(insieme) != err.get("insieme_sha256"):
            rifiuti.append("l'insieme degli errori non e' piu' quello da cui il giro e' partito: si rifa' il giro")
    if rifiuti:
        for r in rifiuti:
            print(f"  - {r}")
        return ferma(f"l'esito {f.stem} non si accetta, per le ragioni qui sopra")
    for e in doc:
        voce = PROVE / "documenti" / e["documento"] / e["voce"]
        rif = leggi_json(voce / "riferimento.json")
        if not isinstance(rif, dict):
            continue
        if e["colore"] == DA_LEGGERE:
            copia = voce / e["documento"]
            nuova, vecchia = voce / (e["documento"] + ".nuova"), voce / (e["documento"] + ".vecchia")
            for x in (nuova, vecchia):
                if x.exists():
                    shutil.rmtree(x)
            shutil.copytree(PROVE / e["conservata"], nuova)
            persona.riprova(os.replace, copia, vecchia)
            try:
                persona.riprova(os.replace, nuova, copia)
            except OSError:
                persona.riprova(os.replace, vecchia, copia)   # senza la copia ferma al suo posto «accetta» non si potrebbe rilanciare
                raise
            shutil.rmtree(vecchia, ignore_errors=True)   # cio' che ne resta lo toglie l'accettazione dopo
            pdf = copia / rif["pdf"]
            rif.update({k: v for k, v in riferimento_di(copia, pdf, rif.get("sezione"), rif["md"],
                                                         dati["programmi"]).items() if k != "fissato"})
            print(f"{e['documento']}{' / ' + e['sezione'] if e.get('sezione') else ''}: la copia ferma rinnovata, "
                  f".md {rif['md_sha256']}")
        rif["programmi"], rif["accettato"], rif["accettato_quando"] = dati["programmi"], dati.get("nome") or f.stem, quando
        scrivi_json(voce / "riferimento.json", rif)
    if dati.get("errori") is not None:
        accettato = leggi_json(PROVE / "accettato.json")
        accettato = accettato if isinstance(accettato, dict) else {}
        accettato.update(esito=dati.get("nome") or f.stem, programmi=dati["programmi"], quando=quando,
                         insieme_sha256=dati["errori"].get("insieme_sha256"), errori=dati["errori"]["esiti"])
        scrivi_json(PROVE / "accettato.json", accettato)
        print(f"La prova con gli errori: la base e' ora {accettato['esito']}, {len(accettato['errori'])} voci")
    print(f"PROVE FISSE - accettato {dati.get('nome') or f.stem}")
    return USCITA[VERDE]


SENZA_PYPDFIUM2 = ("questo Python non ha pypdfium2: le prove fisse vanno lanciate con il Python dell'ambiente di "
                   "MinerU, perche' pdf2md.py e verifica.py girano con lo stesso interprete")


class Argomenti(argparse.ArgumentParser):
    """Una riga di comando sbagliata e' una fermata: argparse uscirebbe con 2, che e' ROSSO."""

    def error(self, message):
        self.print_usage(sys.stderr)
        raise Fermata(f"la riga di comando non si capisce: {message}")


def main(argv=None) -> int:
    """Il comando, con le fermate e gli errori del programma che escono con FERMATA, e non con il codice di un esito."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        return comando(argv)
    except Fermata as e:
        return ferma(str(e))
    except Exception:  # noqa: BLE001 - un errore del programma non e' un esito: uscirebbe con 1, che e' DA LEGGERE
        import traceback
        traceback.print_exc()
        return ferma("un errore del programma, qui sopra")


def comando(argv=None) -> int:
    ap = Argomenti(description="Le prove fisse di una versione: sui documenti e con gli errori inseriti")
    sotto = ap.add_subparsers(dest="comando", required=True, parser_class=Argomenti)
    sotto.add_parser("fissa", help="mette da parte la copia ferma di un documento").add_argument("pdf")
    fe = sotto.add_parser("fissa-errori", help="genera l'insieme degli errori, o lo allunga")
    fe.add_argument("--per-tipo", type=int, default=None)
    for c in ("documenti", "errori", "tutte"):
        sotto.add_parser(c)
    sotto.add_parser("accetta", help="un esito letto e approvato diventa la base").add_argument("esito")
    a = ap.parse_args(argv)
    if a.comando == "fissa":
        if senza_pypdfium2():
            return ferma(SENZA_PYPDFIUM2)
        return fissa(a.pdf)
    if a.comando == "fissa-errori":
        if a.per_tipo is not None and a.per_tipo < 1:
            return ferma(f"--per-tipo {a.per_tipo}: le voci per tipo sono almeno 1")
        return fissa_errori(a.per_tipo if a.per_tipo is not None else errori_importati().PROVE_FISSE_PER_TIPO)
    if a.comando == "accetta":
        return accetta(a.esito)
    return giro(a.comando in ("documenti", "tutte"), a.comando in ("errori", "tutte"))


if __name__ == "__main__":
    sys.exit(main())

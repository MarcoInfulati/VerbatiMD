#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""riscrivi.py - il .md corretto dalla sessione insieme alla persona: una copia da correggere, il confronto da mostrare,
il «sì» che la fa entrare.

Perche' esiste. Chi fa il controllo con la persona capisce dalle sue parole che cosa va scritto, anche fuori dal tratto
che il programma ha segnato, e in piu' paragrafi insieme. Un programma che ammette le sole correzioni che saprebbe
ritrovare da se' ferma proprio quelle. Qui una correzione e' un testo: la sessione corregge una copia del .md dove
serve, il programma mostra tutto cio' che cambia, la persona approva, e cio' che ha visto entra subito. Nessuna
correzione si rifiuta: di cio' che non torna con il PDF si avvisa, e decide la persona.

Il .md e' la fonte. Dal primo messaggio del controllo in chat, o dalla prima copia aperta qui, pdf2md.py non rigenera
piu' il .md dalla lettura: lo dice _raw/riscritture[-sezione].json, con «fonte_dal», e le correzioni che il registro
conferma dopo si applicano al .md com'e'. Il .md resta un file che la persona puo' aprire e correggere anche da se': una
modifica fatta a mano vale, anche prima del primo messaggio, e si segna. Lo stesso file porta ogni riscrittura approvata: i paragrafi di
prima e di dopo, chi, quando, le voci del controllo a cui risponde, e le differenze dal PDF che la persona ha visto e tenuto; e, fra gli
«annullamenti», ogni volta che lei e' tornata indietro: un documento gia' chiuso cosi' lo riapre lei, e go.py lo riporta al controllo.

Un «sì» entra tutto o non entra niente: il testo, la sua mappa, le riscritture, il campione e la rilettura si scrivono insieme, e se un
programma tiene aperto uno dei file restano tutti com'erano.

Uso (con il Python dell'ambiente MinerU); ogni comando risponde in JSON:
  python riscrivi.py apri <pdf> [--nome sezione]
       la copia del .md da correggere, _raw/in-correzione[-sezione].md: «copia» ne e' il percorso. Una copia che porta
       gia' correzioni non ancora approvate resta com'e'.
  python riscrivi.py mostra <pdf> [--nome sezione] [--voci p:<id>,c:<id>] [--refuso <file>] [--non-refuso]
       il confronto fra la copia e il .md. «messaggio» e' il testo per la persona, con il prima e il dopo di ogni tratto
       che cambia, disegnati, e le differenze dal PDF che il testo nuovo porta; «impronta» e' quella del suo «sì»;
       «restano» dice alla sessione che cosa la verifica vede ancora negli stessi paragrafi, con il ritaglio di ognuna, e
       «per_te» che cosa guardare prima di mostrare. Nel prima e nel dopo sta il solo testo che la pagina stampa: cio' che il
       .md le aggiunge, come il segno di una nota o il collegamento al ritaglio di una formula, resta nella copia, e «per_te»
       dice se la correzione lo perde. Con --refuso la correzione e' di un errore che la pagina stampa: il messaggio lo dice con le parole
       del file, e il certificato lo dichiara; «refusi» sono i cambi che lo sono: dove «nel_pdf» e' vero la pagina porta scritto il testo di
       prima, dove e' falso il programma non lo sa confrontare, e il messaggio e «per_te» lo dicono. Dove la pagina porta gia' il testo nuovo l'errore e' della lettura, e li' non c'e'.
       Una correzione della rilettura (t:<codice>) porta con se' i refusi che i lettori hanno detto dei suoi punti, e il messaggio li dice ogni volta che la si mostra; con --non-refuso la persona ha detto che
       non lo sono: il «sì» chiude la voce, e il certificato non li dichiara.
       Le voci sono quelle del controllo di cui si sta parlando: senza niente che cambia, il «sì» dice che il .md era giusto. Di una voce su cio' che la pagina ha e il .md no, «ritagli» porta l'immagine da mandare
       alla persona, e il messaggio nomina il testo, o il disegno, che resta fuori. Non scrive niente nel documento.
  python riscrivi.py registra <pdf> [--nome sezione] --chi "Nome" --impronta <impronta>
       il «sì» della persona al messaggio con quell'impronta: il testo entra nel .md, la riscrittura si segna, e la
       verifica e il file del controllo si rifanno; «voci_chiuse» sono quelle che il testo nuovo ha chiuso, anche quando
       la persona non ne ha parlato. Se la copia o il .md sono cambiati dopo il messaggio, niente entra e
       torna il messaggio nuovo, da mostrare: entra solo cio' che la persona ha visto. Rilanciato dopo che e' riuscito, dice che
       quel «sì» era gia' entrato.
  python riscrivi.py annulla <pdf> [--nome sezione] --chi "Nome" [--numero n] [--impronta <impronta>] [--conferma <codice>]
       torna a prima dell'ultima cosa che la persona ha approvato, qualunque sia: un testo riscritto, un «lascialo com'e'», un «sì» dato in
       chat a una voce o a un gruppo. Il testo torna com'era, e cio' che quel «sì» aveva chiuso torna aperto. «messaggio» lo dice alla
       persona, con il prima e il dopo e le voci che tornano; «riaperte» sono i loro codici. Se un file non si lascia scrivere niente cambia.
       Una cosa approvata da un'altra persona, o in un controllo gia' finito, non si disfa subito: «messaggio» dice di chi e' e quando, e
       chiede se annullarla; al «sì» lo stesso comando vuole --conferma, con il codice che ha risposto.
       Rilanciato, non disfa un'altra cosa: finisce cio' che si era interrotto, o ripete la risposta; per tornare ancora piu' indietro vuole
       l'«impronta» che ha risposto. Con --numero vale per la riscrittura n, anche una fatta a mano nel file.
  python riscrivi.py refuso <pdf> [--nome sezione] [--numero n] [--refuso <file> | --togli] [--chi "Nome" --impronta <impronta>]
       una correzione gia' approvata e' di un refuso dell'autore: il testo non cambia, e il certificato lo dichiara. Senza --numero «riscritture»
       elenca quelle che hanno allontanato il testo dal PDF; con --numero, e il file che dice che cosa smentisce la pagina, «messaggio» e' per la
       persona; al suo «sì» lo stesso comando, con --chi e l'impronta, lo registra. «da_guardare» sono i refusi approvati che nel testo non si ritrovano piu': con --togli, e il numero, la persona li
       toglie dal certificato, se il testo le va bene com'e'.
"""
import argparse
import collections
import contextlib
import csv
import datetime
import difflib
import hashlib
import io
import itertools
import json
import os
import re
import subprocess
import sys
import time
import typing
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import persona  # noqa: E402

SEGNO_DI_PAGINA = re.compile(r"<!-- p\. \d+ -->")
# un'etichetta o un commento HTML: il .md e' Markdown senza HTML, salvo i segni di pagina. Un collegamento automatico,
# «<https://…>», e' Markdown
MARCATORE_HTML = re.compile(r"</?[A-Za-z][A-Za-z0-9]*(?:\s[^<>\n]*)?/?>|<!--|-->|<\?|<![A-Za-z]|<!\[CDATA\[")
IMMAGINE = re.compile(r"!\[[^\]\n]*\]\(([^)\s]+)\)")
A_PARTE = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$", re.S)
FORMULA = re.compile(A_PARTE.pattern + r"|(?<!\\)\$[^$\n]*?(?<!\\)\$", re.S)
# le parti di un paragrafo fra cui si cerca che cosa cambia: una formula intera, uno spazio, una parola, un segno
PARTI = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$[^$\n]*?(?<!\\)\$|\s+|[^\W_]+|.", re.S)
# due tratti che cambiano a meno di tanti caratteri l'uno dall'altro si mostrano insieme
VICINI = 60
FRA_PARAGRAFI = " ¶ "
DOMANDA = "Va bene così? Con il tuo «sì» questo testo resta nel .md. Se no, dimmi che cosa cambiare."
DOMANDA_COM_E = "Lascio il testo com'è? Con il tuo «sì» la voce si chiude così. Se no, dimmi che cosa cambiare."
# chi ha fatto una riscrittura che nessuno ha approvato in chat: la persona ha cambiato il .md da se'
A_MANO = "modifica a mano nel file"


# ---------------------------------------------------------------- le citazioni fra quadre

TRATTI = "–−‐‑-"
# un elenco di note, «[4]», «[5,6]», «[12a,b]», «[1–3]», o di sedi degli autori, «[a, c]»: numeri e lettere sole. «[cm]» e «[NaCl]» non lo sono
NOTA_CITATA = r"(?:\d+[a-z]{0,2}|[a-z])(?![^\W_])"
NOTE_CITATE = rf"{NOTA_CITATA}(?:\s*[,;{TRATTI}]\s*{NOTA_CITATA})*"
INDIRIZZO = r"\((?:[^()\s]|\([^()\s]*\))*(?:\s+\"[^\"]*\")?\)"
# dove il .md puo' averne una: una formula, anche dentro un collegamento; un collegamento; in linea, anche con le note collegate una per una. Una formula si prende
# intera, qualunque cosa dica: le quadre fra due formule non sono dentro una formula
FORSE_CITAZIONE = re.compile(rf"(?P<spazio>[ \t]*)(?:(?P<apre>\[)?(?<!\\)\$(?P<formula>(?:[^$\\]|\\.)+)\$(?(apre)\](?P<suo>{INDIRIZZO}))"
                             rf"|\[\[(?P<intorno>\s*{NOTE_CITATE}\s*)\]\](?P<suo_>{INDIRIZZO})"
                             rf"|(?<!!)\[(?P<linea>(?:\[{NOTE_CITATE}\]{INDIRIZZO}|[\w\s,;{TRATTI}])+)\](?!\())")
NELLA_FORMULA = re.compile(r"\s*(\^)?[\s{]*(?:\\left\s*)?(\[|\\lbrack\b)?(.*?)(?:\\right\s*)?(\]|\\rbrack\b)?[\s}]*")


class Citazione(typing.NamedTuple):
    """Una citazione fra quadre in un paragrafo: da dove a dove, con lo spazio che ha davanti; le note, come si confrontano; se sta in apice, e se ha le quadre; e i pezzi,
    come sono scritti, con il loro indirizzo."""
    da: int
    a: int
    spazio: str
    note: str
    in_apice: bool
    con_le_quadre: bool
    pezzi: list[tuple[str, str]]


def note_scritte(testo: str) -> str:
    """Le note di una citazione come sono scritte, con il loro trattino: senza spazi, graffe e comandi di spazio del LaTeX."""
    return re.sub(r"\\[,;:! ]|\\text|[\s{}~]", "", testo)


def note_di(testo: str) -> str:
    """Le note di una citazione come si confrontano, con un trattino solo. Niente se non e' una citazione."""
    t = re.sub(rf"[{TRATTI}]", "-", note_scritte(testo))
    return t if re.fullmatch(NOTE_CITATE, t) else ""


def citazioni_del_testo(testo: str) -> list[Citazione]:
    """Le citazioni fra quadre di un paragrafo, comunque siano scritte; e gli elenchi di note in apice che le quadre le hanno perse."""
    out = []
    for m in FORSE_CITAZIONE.finditer(testo):
        su, quadre = False, True
        if m["formula"]:
            su, apre, corpo, chiude = NELLA_FORMULA.fullmatch(m["formula"]).groups()
            quadre, pezzi = bool(apre and chiude), [(corpo, m["suo"] or "")]
            if not quadre and (apre or chiude or not su):
                continue
        elif m["intorno"]:
            pezzi = [(m["intorno"], m["suo_"])]
        else:
            pezzi = [(a or b, c or "") for a, c, b in re.findall(rf"\[({NOTE_CITATE})\]({INDIRIZZO})|([^\[\]]+)", m["linea"])]
        if note := note_di("".join(x for x, _ in pezzi)):
            out.append(Citazione(m.start(), m.end(), m["spazio"], note, bool(su), quadre, [(note_scritte(x), u) for x, u in pezzi]))
    return out


def con_le_citazioni_di(prima: str, dopo: str) -> str:
    """Il dopo di una correzione con le citazioni fra quadre in apice, o in linea, come le ha il prima: rimandano alla stessa nota. Il numero resta quello del dopo."""
    era, ora = citazioni_del_testo(prima), citazioni_del_testo(dopo)
    stesse = {b.b + k: b.a + k for b in difflib.SequenceMatcher(None, [x.note for x in era], [x.note for x in ora], autojunk=False).get_matching_blocks() for k in range(b.size)}
    out, fine = [], 0
    for k, x in enumerate(ora):
        y = era[stesse[k]] if k in stesse else era[k] if len(era) == len(ora) else None
        # senza quadre, nel prima, e' un esponente o un altro richiamo: li' l'apice conta
        if y is None or not y.con_le_quadre:
            continue
        if k in stesse:
            nuovo = prima[y.da:y.a]
        elif x.con_le_quadre and x.in_apice != y.in_apice and not any(u for _, u in x.pezzi):
            nuovo = x.spazio + (f"$^{{[{x.pezzi[0][0]}]}}$" if y.in_apice else f"[{x.pezzi[0][0]}]")
        else:
            continue
        out += [dopo[fine:x.da], nuovo]
        fine = x.a
    return "".join(out) + dopo[fine:]


# ---------------------------------------------------------------- il file delle riscritture, letto da ogni programma

def file_riscritture(raw: Path, suffisso: str) -> Path:
    return raw / f"riscritture{suffisso}.json"


def leggi_file(raw: Path, suffisso: str) -> dict:
    """Il file delle riscritture; vuoto se non c'e'. Un file che non si legge ferma chi chiama con ValueError: preso per
    assente, il .md della persona si rigenererebbe dalla lettura."""
    f = file_riscritture(raw, suffisso)
    if not f.exists():
        return {}
    try:
        dati = json.loads(f.read_text(encoding="utf-8-sig"))
        assert isinstance(dati, dict) and all(isinstance(r, dict) for r in dati.get("riscritture", []))
    except (OSError, ValueError, AssertionError, TypeError) as e:
        raise ValueError(f"_raw/{f.name} non si legge ({type(e).__name__}): porta le correzioni della persona, e va "
                         f"sistemato prima di toccare il .md") from None
    return dati


def _scrivi_accanto(f: Path, testo: str) -> None:
    tmp = persona.accanto(f)
    tmp.write_text(testo, encoding="utf-8", newline="\n")
    persona.sostituisci_file(tmp, f)


def si_lascia_sostituire(f: Path) -> None:
    """Si ferma con l'errore del sistema se un altro programma tiene f: su Windows un file aperto non si rinomina, nemmeno con il nome che
    ha. Chi lo tiene per un istante si aspetta."""
    persona.riprova(os.rename, f, f)


def scrivi_insieme(testi: dict[Path, bytes]) -> None:
    """Tutti i file, o nessuno. Si scrivono accanto, si guarda che nessuno l'abbia riscritto un altro programma mentre si aspettava il turno e che ognuno si lasci sostituire, e solo allora si
    sostituiscono. Se uno si rifiuta nel mezzo, quelli gia' sostituiti tornano com'erano, salvo quello che un altro ha gia' riscritto, e l'errore del sistema passa a chi chiama."""
    prima = {f: persona.letto(f) for f in testi}
    nuovi: dict[Path, Path] = {}
    fatti: list[Path] = []
    try:
        for f in sorted(f for f in testi if prima[f] != testi[f]):   # tutti nello stesso ordine: due programmi non si aspettano a vicenda
            nuovi[f] = persona.accanto(f, tengo=list(nuovi.values()))
            nuovi[f].write_bytes(testi[f])
        for f in testi:
            if persona.letto(f) != prima[f]:
                raise persona.Riscritto(13, "riscritto da un altro programma", str(f))
        for f in nuovi:
            if prima[f] is not None:
                si_lascia_sostituire(f)
        for f in list(nuovi):   # sostituito il file, il suo turno e' finito: un file accanto con quel nome puo' essere di un altro
            persona.sostituisci_file(nuovi.pop(f), f)
            fatti.append(f)
    except BaseException:
        for f in fatti:
            if persona.letto(f) != testi[f]:
                continue
            if prima[f] is None:
                f.unlink()
            else:
                f.write_bytes(prima[f])
        raise
    finally:
        for nuovo in nuovi.values():
            nuovo.unlink(missing_ok=True)


def non_si_scrive(e: OSError) -> str:
    """Perche' un «sì» o un annullamento non e' entrato, per la sessione."""
    quale = Path(e.filename).name.removesuffix(".nuovo") if e.filename else "un file"
    if isinstance(e, persona.Riscritto):
        return f"{quale} l'ha appena riscritto un altro programma. Niente e' cambiato: si rilancia lo stesso comando"
    return (f"{quale} non si lascia scrivere ({type(e).__name__}): un altro programma lo tiene aperto, o e' di sola lettura. Niente e' cambiato: "
            f"la persona lo chiude, e si rilancia lo stesso comando")


def _riscritture(raw: Path, suffisso: str, dati: dict) -> dict[Path, bytes]:
    return {file_riscritture(raw, suffisso): json.dumps(dati, ensure_ascii=False, indent=1).encode("utf-8")}


def _scrivi_file(raw: Path, suffisso: str, dati: dict) -> None:
    scrivi_insieme(_riscritture(raw, suffisso, dati))


def adesso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def segna_fonte(raw: Path, suffisso: str, md: Path) -> None:
    """Da qui in poi il .md e' la fonte: pdf2md.py non lo rigenera piu', e una sua copia dice com'era l'ultima volta che un programma l'ha
    scritto. La copia la scrive la verifica: se il .md non e' piu' quello, una persona l'ha gia' cambiato, e la modifica vale. Senza la
    copia che cosa sia cambiato non si sa, e dove la mappa dice che e' cambiato ci si ferma con ValueError."""
    dati = leggi_file(raw, suffisso)
    f_noto, f_mappa = testo_noto(raw, suffisso), raw / f"mappa{suffisso}.json"
    if md.is_file() and not f_noto.exists():
        quanti = len(blocchi_di(md.read_text(encoding="utf-8")))
        erano = len(json.loads(f_mappa.read_text(encoding="utf-8"))["elementi"]) if f_mappa.is_file() else quanti
        if quanti != erano:
            raise ValueError(f"{md.name} ha {quanti} paragrafi e i programmi ne avevano scritti {erano}: qualcuno l'ha cambiato a mano prima che il "
                             f"controllo cominciasse, e del testo di prima non c'e' una copia. Lo si mette da parte, si rilanciano pdf2md.py e "
                             f"verifica.py, che lo riscrivono, e la modifica si rifa' nella copia da correggere")
        ricorda_il_testo(raw, suffisso, md)
    if not dati.get("fonte_dal"):
        _scrivi_file(raw, suffisso, {"riscritture": [], **dati, "fonte_dal": adesso()})
    riallinea(md.parent, raw, suffisso, md.name)


def testo_noto(raw: Path, suffisso: str) -> Path:
    return raw / f"testo-noto{suffisso}.md"


def ricorda_il_testo(raw: Path, suffisso: str, md: Path) -> None:
    _scrivi_accanto(testo_noto(raw, suffisso), md.read_text(encoding="utf-8"))


def riallinea(cartella: Path, raw: Path, suffisso: str, nome_md: str) -> bool:
    """Il .md e' un file che una persona puo' aprire e correggere da se'. Se non e' piu' quello che l'ultimo programma ha
    scritto, la modifica vale: la mappa segue i paragrafi, e la riscrittura si segna come fatta a mano, cosi' si puo'
    annullare. Dice se c'era una modifica cosi'."""
    f_md, f_noto, f_mappa = cartella / nome_md, testo_noto(raw, suffisso), raw / f"mappa{suffisso}.json"
    if not (f_md.is_file() and f_noto.is_file() and f_mappa.is_file() and e_la_fonte(raw, suffisso)):
        return False
    riprendi(f_md, f_noto, f_mappa, raw, suffisso)
    ora, noto = f_md.read_text(encoding="utf-8"), f_noto.read_text(encoding="utf-8")
    if ora == noto:
        return False
    vecchi, mappa = blocchi_di(noto), json.loads(f_mappa.read_text(encoding="utf-8"))
    cambi = cambi_fra(vecchi, blocchi_di(ora))
    if len(vecchi) != len(mappa["elementi"]):
        return False   # la mappa non e' di quel testo, e non c'e' da dove ripartire: lo dice chi legge il .md
    dati, nuovi = leggi_file(raw, suffisso), applica_cambi(vecchi, cambi)
    if cambi:
        dati["riscritture"].append({
            "n": numero_nuovo(dati), "chi": A_MANO, "quando": adesso(), "voci": [], "tenuti": {}, "gia_decisi": {}, "md_prima": impronta_di(noto),
            "md_dopo": impronta_di("\n\n".join(nuovi) + "\n"), "cambi": con_gli_elementi(cambi, mappa["elementi"])})
    scrivi_insieme(testo_e_mappa(f_md, f_mappa, f_noto, nuovi, elementi_dopo(mappa["elementi"], cambi), mappa, _riscritture(raw, suffisso, dati)))
    return bool(cambi)


def riprendi(f_md: Path, f_noto: Path, f_mappa: Path, raw: Path, suffisso: str) -> None:
    """Un «sì», o un annullamento, rimasto a meta': la riscrittura e' segnata, e il .md, la mappa o la copia del testo sono ancora quelli di
    prima, perche' un altro programma li teneva o il computer si e' spento. La persona l'ha detto, e il resto si scrive adesso. Dove i
    conti tornano non si tocca niente: lo stesso testo puo' essere tornato per un'altra via."""
    fatte = [r for r in leggi_file(raw, suffisso).get("riscritture", []) if r.get("cambi")]
    if not fatte:
        return
    ultima = max(fatte, key=lambda r: max(str(r.get("quando") or ""), str((r.get("annullata") or {}).get("quando") or "")))
    noto, mappa = f_noto.read_text(encoding="utf-8"), json.loads(f_mappa.read_text(encoding="utf-8"))
    ora, vecchi, elementi = blocchi_di(f_md.read_text(encoding="utf-8")), blocchi_di(noto), mappa["elementi"]
    if ultima.get("annullata"):
        nuovi, senza_zone = list(vecchi), [{} for _ in vecchi]
        a_meta = ora == vecchi and len(elementi) != len(vecchi) and rimetti(nuovi, senza_zone, ultima["cambi"]) is None
    else:
        if impronta_di(noto) != ultima.get("md_prima"):
            return
        nuovi, copia = applica_cambi(vecchi, ultima["cambi"]), raw / f"in-correzione{suffisso}.md"
        a_meta = ultima.get("md_dopo") in (None, impronta_di("\n\n".join(nuovi) + "\n")) and (
            ora == nuovi or ora == vecchi and (len(elementi) != len(vecchi) or copia.is_file() and blocchi_di(copia.read_text(encoding="utf-8")) == nuovi))
        if a_meta and len(elementi) == len(vecchi):
            elementi = elementi_dopo(elementi, ultima["cambi"])
    if a_meta and len(elementi) == len(nuovi):
        scrivi_insieme(testo_e_mappa(f_md, f_mappa, f_noto, nuovi, elementi, mappa))


def testo_e_mappa(f_md: Path, f_mappa: Path, f_noto: Path, blocchi: list[str], elementi: list[dict], mappa: dict,
                  riscritture: dict[Path, bytes] | None = None) -> dict[Path, bytes]:
    """Il .md e la sua mappa, che ha un elemento per paragrafo, e la copia che dice com'e' adesso, da scrivere insieme. Prima il .md, che e' il
    file che una persona puo' tenere aperto; poi le riscritture, da cui un lavoro interrotto si riprende. Le fini riga restano quelle che
    il .md aveva."""
    testo, com_era = "\n\n".join(blocchi) + "\n", f_md.read_bytes()
    del_md = testo.replace("\n", "\r\n") if b"\r\n" in com_era else testo
    if com_era.decode("utf-8").replace("\r\n", "\n") == testo:
        del_md = com_era.decode("utf-8")   # con le fini riga miste che una persona vi ha lasciato, e' gia' lui
    return {f_md: del_md.encode("utf-8"), **(riscritture or {}),
            f_mappa: json.dumps(dict(mappa, elementi=elementi), ensure_ascii=False).encode("utf-8"), f_noto: testo.encode("utf-8")}


def numero_nuovo(dati: dict) -> int:
    return max((r.get("n", 0) for r in dati.get("riscritture", [])), default=0) + 1


def con_gli_elementi(cambi: list[dict], elementi: list[dict]) -> list[dict]:
    """I cambi come una riscrittura li tiene: con cio' che la mappa sapeva dei paragrafi di prima, e la pagina."""
    return [dict(c, elementi=elementi[c["blocco"]:c["blocco"] + len(c["prima"])], dove=pagine_di(c, elementi)) for c in cambi]


def e_la_fonte(raw: Path, suffisso: str) -> bool:
    return bool(leggi_file(raw, suffisso).get("fonte_dal"))


def da_capo(raw: Path, suffisso: str, md: Path) -> list[str]:
    """Il documento riparte dalla lettura: il .md e le riscritture di prima restano in _raw, con l'ora nel nome."""
    ora = f"{datetime.datetime.now():%Y-%m-%d-%H%M%S}"
    f = file_riscritture(raw, suffisso)
    copie = [raw / f"{md.stem}-prima-{ora}.md", raw / f"riscritture{suffisso}-prima-{ora}.json"]
    copie[0].write_bytes(md.read_bytes())
    f.replace(copie[1])
    for x in (raw / f"in-correzione{suffisso}.md", raw / f"in-correzione{suffisso}.json", testo_noto(raw, suffisso)):
        x.unlink(missing_ok=True)
    return [str(x) for x in copie]


def valide(raw: Path, suffisso: str) -> list[dict]:
    """Le riscritture approvate e non annullate, nell'ordine."""
    return [r for r in leggi_file(raw, suffisso).get("riscritture", []) if not r.get("annullata")]


def punti_tenuti(raw: Path, suffisso: str) -> dict[str, dict]:
    """I punti che una riscrittura chiude, con l'esito, chi, quando e il commento da scrivere nel registro: quelli che la
    persona ha visto approvando il testo, a suo nome; e quelli gia' decisi che hanno cambiato identificativo perche' le
    parole vicine sono cambiate, a nome di chi li aveva decisi."""
    out = {}
    for r in valide(raw, suffisso):
        for pid, detto in (r.get("tenuti") or {}).items():
            out[pid] = {"esito": "ok", "chi": r.get("chi", ""), "quando": str(r.get("quando", ""))[:10],
                        "commento": f"testo approvato dalla persona, riscrittura {r.get('n')}, dopo che le e' stato detto: {detto}"}
        for pid, x in (r.get("gia_decisi") or {}).items():
            out[pid] = dict(x, commento=f"era il punto {x.get('punto')}: la riscrittura {r.get('n')} ha cambiato le parole vicine")
    return out


def campione_corretto(raw: Path, suffisso: str) -> set[str]:
    """Gli identificativi delle voci del campione il cui errore una riscrittura ha corretto: dove la persona ha lasciato il testo com'era non
    c'era un errore."""
    return {v[2:] for r in valide(raw, suffisso) if r.get("cambi") for v in r.get("voci", []) if v.startswith("c:")}


# ---------------------------------------------------------------- cio' che il .md aggiunge alla pagina

# lo scrive pdf2md.py, e sulla pagina quel testo non c'e': per ognuno il nome con cui si dice a parole, e che cosa lo distingue da un
# altro uguale, l'indirizzo o il numero di pagina
NOME_IMMAGINE = "l'immagine"
IN_PIU = (("il segno di pagina", re.compile(f"({SEGNO_DI_PAGINA.pattern})")),
          ("il collegamento al ritaglio di una formula o di una tabella",
           re.compile(r"(?<!!)\[[^\]\n]*\]\(((?:formulas|tables)/[^)\s]+)\)")),
          (NOME_IMMAGINE, re.compile(r"!\[[^\]\n]*\]\((figures/[^)\s]+)\)")),
          ("il segno di una nota", re.compile(r"\A> ?()")),
          ("il segno di un titolo", re.compile(r"\A#{1,6} +()")))
# il corsivo di una didascalia e il grassetto di un'etichetta: gli asterischi che avvolgono il paragrafo intero, senza altri che ne
# chiudano un pezzo prima, «*in vitro* e *in vivo*»
AVVOLTO = re.compile(r"(\*{1,2})(?=[^\s*])(.*[^\s*])\1", re.S)
CHIUDE_PRIMA = re.compile(r"[^\s*]\*{1,2}(?=[\s.,;:)\]])")


def in_piu(blocco: str) -> list[tuple[str, str, int, int]]:
    """Cio' che il .md aggiunge alla pagina in un paragrafo: il nome, che cosa lo distingue, inizio e fine. La persona confronta con
    la pagina, e un segno che la pagina non stampa le sembrerebbe un errore del testo; nella copia da correggere resta."""
    out = [(nome, m.group(1), *m.span()) for nome, che in IN_PIU for m in che.finditer(blocco)]
    m = AVVOLTO.fullmatch(blocco)
    if m and not CHIUDE_PRIMA.search(m.group(2)):
        nome = "il corsivo di una didascalia" if len(m.group(1)) == 1 else "il grassetto di un'etichetta"
        out += [(nome, "", 0, m.start(2)), (nome, "", m.end(2), len(blocco))]
    return out


def come_sulla_pagina(blocco: str) -> str:
    """Il paragrafo con il solo testo che la pagina stampa; vuoto se il .md vi aggiunge tutto."""
    tolti = {k for _, _, a, b in in_piu(blocco) for k in range(a, b)}
    return "".join(c for k, c in enumerate(blocco) if k not in tolti).strip()


# che cosa e' un paragrafo con quel segno, a parole
FORMA = {"il segno di una nota": "una nota", "il segno di un titolo": "un titolo", "il corsivo di una didascalia": "una didascalia",
         "il grassetto di un'etichetta": "un'etichetta"}


def che_cosa_diventa(prima: list[str], dopo: list[str]) -> str:
    """Un paragrafo che diventa un titolo o una nota, o non lo e' piu', a parole: e' di un cambio solo, e sta accanto a lui. Uno tolto non
    diventa niente."""
    ha, avra = ({nome for x in blocchi for nome, *_ in in_piu(x) if nome in FORMA} for blocchi in (prima, dopo))
    if not dopo:
        return ""
    quale, nuovo = ("Il paragrafo", "nuovo è") if max(len(prima), len(dopo)) == 1 else ("Uno dei paragrafi", "nuovi è")
    return " ".join(f"{quale} {nuovo if not prima else 'diventa' if nome in avra else 'non è più'} {FORMA[nome]}."
                    for nome in FORMA if (nome in avra) != (nome in ha))


def in_piu_che_cambia(prima: list[str], dopo: list[str], solo: bool) -> str:
    """A parole, cio' che cambia fra i paragrafi di prima e quelli di dopo e che nel testo disegnato non si vede: le immagini che escono,
    entrano o, dove non cambia altro (solo), si spostano; e, dove non cambia altro, il resto di cio' che il .md aggiunge. Vuoto se non c'e'
    niente da dire."""
    a, b = (collections.Counter((nome, x[i:j]) for x in blocchi for nome, _, i, j in in_piu(x)) for blocchi in (prima, dopo))
    verbi = (("Esce", a - b), ("Entra", b - a), ("Cambia posto", a if solo and a == b else ()))
    frasi = [f"{verbo} l'immagine «{x[2:x.index(']')]}»." for verbo, quali in verbi for nome, x in quali if nome == NOME_IMMAGINE]
    forma = che_cosa_diventa(prima, dopo) if solo else ""
    frasi += [forma] if forma else []
    altro = [nome for nome in dict.fromkeys(nome for nome, _ in (a - b) + (b - a)) if nome != NOME_IMMAGINE and not (forma and nome in FORMA)]
    if solo:
        frasi = ["Il testo della pagina non cambia.", *frasi] + (
            [f"Nel .md cambia ciò che la pagina non stampa: {', '.join(altro) or 'il suo posto'}."] if altro or not frasi else [])
    return " ".join(frasi)


# ---------------------------------------------------------------- i paragrafi, che cosa cambia, e la mappa

def blocchi_di(testo: str) -> list[str]:
    """I paragrafi del .md come li conta la verifica: i pezzi fra due righe vuote."""
    return testo.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n").split("\n\n")


def impronta_di(testo: str) -> str:
    return hashlib.sha256(testo.encode("utf-8")).hexdigest()


def cambi_fra(vecchi: list[str], nuovi: list[str]) -> list[dict]:
    """I tratti di paragrafi che cambiano, ognuno con il posto del primo fra i vecchi, i paragrafi di prima e quelli di
    dopo. Le righe vuote in piu' lasciate nella copia non sono paragrafi."""
    out = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, vecchi, nuovi, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        dopo = [b.strip("\n") for b in re.split(r"\n[ \t]*\n(?:[ \t]*\n)*", "\n\n".join(nuovi[j0:j1])) if b.strip()]
        i = i0
        for prima, poi in abbinati(vecchi[i0:i1], dopo):
            if prima != poi:
                out.append({"blocco": i, "prima": prima, "dopo": poi})
            i += len(prima)
    # il paragrafo che sta prima di ogni cambio nel testo nuovo: dice il posto di cio' che e' stato tolto, a chi lo rimette
    nuovo, spostato = applica_cambi(vecchi, out), 0
    for c in out:
        k = c["blocco"] + spostato
        c["segue"] = nuovo[k - 1] if k else None
        spostato += len(c["dopo"]) - len(c["prima"])
    return out


# due paragrafi sono lo stesso, corretto, quando si somigliano almeno tanto; e un pezzo viene da un paragrafo quando almeno
# tanto di lui vi sta
STESSO_PARAGRAFO, DENTRO = 0.6, 0.8


def abbinati(prima: list[str], dopo: list[str]) -> list[tuple[list[str], list[str]]]:
    """I paragrafi di prima con quelli di dopo, nell'ordine: uno con il suo corretto, dove si somigliano; e a parte quelli
    aggiunti o tolti. Un paragrafo diviso sta con tutti i suoi pezzi, e piu' paragrafi uniti con quello che ne viene:
    cosi' ognuno tiene le sue zone del PDF, e la persona li vede uno per uno."""
    n, m = len(prima), len(dopo)

    def quanto(x: str, y: str) -> float:
        s = difflib.SequenceMatcher(None, x, y, autojunk=False)
        q = s.quick_ratio()
        return s.ratio() if q >= STESSO_PARAGRAFO else 0.0
    if n == m and (n == 1 or n * m > 2500 or all(quanto(x, y) >= STESSO_PARAGRAFO for x, y in zip(prima, dopo))):
        return [([x], [y]) for x, y in zip(prima, dopo)]
    if not n or not m or n * m > 2500:
        return [(prima, dopo)]

    def viene_da(pezzo: str, intero: str) -> bool:
        s = difflib.SequenceMatcher(None, pezzo, intero, autojunk=False)
        return bool(pezzo) and sum(b.size for b in s.get_matching_blocks() if b.size > 3) >= DENTRO * len(pezzo)
    somiglia = [[quanto(x, y) for y in dopo] for x in prima]
    # l'abbinamento nell'ordine che somma piu' somiglianza
    meglio = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            meglio[i][j] = max(meglio[i + 1][j], meglio[i][j + 1],
                               somiglia[i][j] + meglio[i + 1][j + 1] if somiglia[i][j] >= STESSO_PARAGRAFO else 0.0)
    gruppi: list[tuple[list[str], list[str]]] = []
    i = j = 0
    while i < n or j < m:
        if i < n and j < m and somiglia[i][j] >= STESSO_PARAGRAFO and meglio[i][j] == somiglia[i][j] + meglio[i + 1][j + 1]:
            gruppi.append(([prima[i]], [dopo[j]]))
            i, j = i + 1, j + 1
        elif i < n and (j == m or meglio[i][j] == meglio[i + 1][j]):
            gruppi.append(([prima[i]], []))
            i += 1
        else:
            gruppi.append(([], [dopo[j]]))
            j += 1
    # un pezzo aggiunto accanto a un paragrafo da cui viene, o tolto accanto a quello in cui e' finito, sta con lui; e cosi' tutti quelli
    # che lo precedono, quando il pezzo che gli somiglia e' l'ultimo
    out: list[tuple[list[str], list[str]]] = []
    for x, y in gruppi:
        if out and not (x and y):
            px, py = out[-1]
            if y and px and not x and viene_da(y[0], " ".join(px)) or x and py and not y and viene_da(x[0], " ".join(py)):
                out[-1] = (px + x, py + y)
                continue
        else:
            while out and x and y and (not out[-1][0] and viene_da(out[-1][1][-1], x[0]) or not out[-1][1] and viene_da(out[-1][0][-1], y[0])):
                px, py = out.pop()
                x, y = px + x, py + y
        out.append((x, y))
    # cio' che resta da una parte sola, uno accanto all'altro, si confronta insieme
    fusi: list[tuple[list[str], list[str]]] = []
    for x, y in out:
        if fusi and bool(x) != bool(y) and bool(fusi[-1][0]) != bool(fusi[-1][1]):
            fusi[-1] = (fusi[-1][0] + x, fusi[-1][1] + y)
        else:
            fusi.append((x, y))
    return fusi


def applica_cambi(vecchi: list[str], cambi: list[dict]) -> list[str]:
    out = list(vecchi)
    for c in reversed(cambi):
        out[c["blocco"]:c["blocco"] + len(c["prima"])] = c["dopo"]
    return out


def rimetti(blocchi: list[str], elementi: list[dict], cambi: list[dict]) -> dict | None:
    """Toglie i cambi di una riscrittura dai paragrafi e dalla mappa, sul posto, dall'ultimo al primo: ogni tratto si cerca
    com'e' entrato, e fra due uguali vale quello piu' vicino al suo posto. Rende il primo cambio che non si ritrova, o
    None."""
    suoi_posti, spostato = [], 0
    for c in cambi:
        suoi_posti.append(c["blocco"] + spostato)
        spostato += len(c["dopo"]) - len(c["prima"])
    for c, suo in reversed(list(zip(cambi, suoi_posti))):
        dopo, quanti = c["dopo"], len(c["dopo"])
        if quanti:
            posti = [i for i in range(len(blocchi) - quanti + 1) if blocchi[i:i + quanti] == dopo]
        else:
            posti = [i + 1 for i, b in enumerate(blocchi) if b == c.get("segue")] or ([0] if c.get("segue") is None else [])
        if not posti:
            return c
        i = min(posti, key=lambda k: abs(k - suo))
        blocchi[i:i + quanti] = c["prima"]
        elementi[i:i + quanti] = c["elementi"]
    return None


def _tipo(blocco: str, vecchio: str) -> str:
    """Il tipo di un paragrafo riscritto: quello che aveva, salvo dove la sua forma dice altro."""
    if SEGNO_DI_PAGINA.fullmatch(blocco.strip()):
        return "pagina"
    if re.match(r"#{1,6} ", blocco):
        return vecchio if vecchio.startswith("titolo") else "titolo"
    if blocco.startswith("$$"):
        return "formula"
    if blocco.startswith("|"):
        return "tabella"
    if blocco.startswith("> "):
        return "nota"
    if IMMAGINE.fullmatch(blocco.strip()):
        return "figura"
    return "testo" if vecchio in ("formula", "tabella", "pagina", "figura", "") else vecchio


def elementi_dopo(elementi: list[dict], cambi: list[dict]) -> list[dict]:
    """La mappa dei paragrafi dopo i cambi: un paragrafo riscritto tiene le sue zone del PDF, e uno spostato com'era le porta con
    se'; piu' paragrafi diventati un altro numero le hanno in comune, e la verifica li confronta insieme; un paragrafo aggiunto ha quelle da cui
    viene il suo testo, se i cambi le dicono (con_le_zone), e un'immagine che nel .md non c'era non ne ha."""
    out = list(elementi)
    arrivati = {b for c in cambi for b in c["dopo"]}
    spostati = {b: e for c in cambi for b, e in zip(c["prima"], elementi[c["blocco"]:]) if b in arrivati and b not in c["dopo"]}

    def file(b: str) -> str:
        m = IMMAGINE.fullmatch(b.strip())
        return m.group(1) if m else ""
    # un'immagine e' il suo file: con un'altra etichetta tiene cio' che la mappa ne sa, e un file nuovo non prende la zona di un altro
    immagini = {file(b): e for c in cambi for b, e in zip(c["prima"], elementi[c["blocco"]:]) if file(b)}
    restano = {file(b) for b in arrivati}
    for c in reversed(cambi):
        i, n = c["blocco"], len(c["prima"])
        suoi = [(e, b) for e, b in zip(elementi[i:i + n], c["prima"]) if b not in spostati]
        if len(suoi) == n == len(c["dopo"]) and not any(b in spostati or file(x) and file(b) and file(x) != file(b) for (_, x), b in zip(suoi, c["dopo"])):
            nuovi = [dict(e, tipo=_tipo(b, e.get("tipo", ""))) for (e, _), b in zip(suoi, c["dopo"])]
        else:
            suoi = [(e, b) for e, b in suoi if not file(b) or file(b) not in restano]
            zone = []
            for e, _ in suoi:
                zone += [f for f in e.get("fonti", []) if f not in zone]
            nuovi = []
            for b in c["dopo"]:
                if b in spostati or file(b):
                    nuovi.append(dict(spostati.get(b) or immagini.get(file(b)) or {"tipo": "figura", "fonti": []}))
                    continue
                simile = max(suoi, default=({}, ""), key=lambda x: difflib.SequenceMatcher(None, x[1], b, autojunk=False).quick_ratio())[0]
                tipo = _tipo(b, simile.get("tipo", ""))
                nuovi.append({"tipo": tipo, "fonti": [] if tipo == "pagina" else list(zone)})
        for e, sue in zip(nuovi, c.get("zone", ())):
            e["fonti"] = e["fonti"] + [f for f in sue if f not in e["fonti"]]
        out[i:i + n] = nuovi
    return out


# ---------------------------------------------------------------- da dove viene il testo scritto a mano

# quante lettere e cifre ha un testo che si riconosce da se'; e quanto dista dal suo paragrafo, in frazioni della pagina, quello che gli sta accanto
SI_RICONOSCE, ACCANTO = 6, 0.02


def che_cosa_prendono(cambi: list[dict], elementi: list[dict]) -> list[dict]:
    """I paragrafi che i cambi portano nel testo nuovo, di cui elementi e' la mappa: di ognuno le sue fonti, e il testo che gli si aggiunge, come la pagina lo
    stampa e con i caratteri di una formula staccati."""
    import verifica as VV
    out, spostato = [], 0
    for n, c in enumerate(cambi):
        vecchio, nuovi, da = FRA_PARAGRAFI.join(map(come_sulla_pagina, c["prima"])), [come_sulla_pagina(b) for b in c["dopo"]], 0
        tratti = [t[2:] for vicini in tratti_che_cambiano(vecchio, FRA_PARAGRAFI.join(nuovi)) for t in vicini]
        for k, b in enumerate(nuovi, c["blocco"] + spostato):
            preso = FRA_PARAGRAFI.join(VV.senza_indirizzi(b[max(0, x - da):y - da]) for x, y in tratti if x < da + len(b) and y > da)
            preso = FORMULA.sub(lambda m: f" {' '.join(VV.latex_visibile(VV.numero_staccato(m.group().strip('$'))))} ", preso)
            out.append({"cambio": n, "blocco": k, "fonti": elementi[k]["fonti"], "preso": preso})
            da += len(b) + len(FRA_PARAGRAFI)
        spostato += len(c["dopo"]) - len(c["prima"])
    return out


def sue_lettere(testo: str, preso: str) -> set[int]:
    """Dove, in cio' che un paragrafo prende, stanno le lettere e le cifre di un testo della pagina: di uno corto la parola intera, perche' un «12» non sia
    quello di «127788»; di uno lungo i pezzi uguali, perche' una battitura non lo nasconda."""
    import verifica as VV
    lettere = [(c, k) for c, k in VV.forti_di(preso) if c.isalnum()]
    if len(testo) < SI_RICONOSCE:
        spezzato = r"[\W_]*".join(testo)   # fuori dalla f-string: prima di Python 3.12 dentro non ci sta una barra rovescia
        m = re.search(rf"(?<![^\W_])(?<!\d[.,]){spezzato}(?![^\W_])(?![.,]\d)", preso)
        return {k for _, k in lettere if m and m.start() <= k < m.end()}
    uguali = difflib.SequenceMatcher(None, testo, "".join(c for c, _ in lettere), autojunk=False).get_matching_blocks()
    return {lettere[k][1] for m in uguali if m.size > 3 for k in range(m.b, m.b + m.size)}


def con_le_zone(dopo, cambi: list[dict], elementi: list[dict], voci: list[str], anche_altri: bool) -> list[dict]:
    """I cambi con «zone»: di ogni paragrafo la parte della pagina da cui viene il testo che prende, dove la mappa non gliela da'. E' il riquadro di un testo
    che nel .md mancava, o la zona di un paragrafo che quel testo non lo porta: li dicono i punti di dopo, la verifica del testo nuovo con i suoi elementi.
    Cosi' il testo scritto a mano si confronta con il PDF come ogni altro, e il punto si chiude quando il testo c'e'. Un testo e' del paragrafo che prende gran
    parte delle sue lettere. I punti sono quelli delle voci di cui si parla; con anche_altri ogni altro, se il testo sta accanto al paragrafo, come la riga
    che un lettore gli rimette, o se si riconosce da se' in un paragrafo aggiunto."""
    import controllo as C
    import figure
    import verifica as VV
    testi = []   # le lettere, da dove vengono, se se ne parla, e il paragrafo che le ha nella sua zona e non le porta
    for p in dopo.punti if cambi else ():
        manca, se_ne_parla = C.manca_un_testo(p), f"p:{p['id']}" in voci
        if (se_ne_parla or anche_altri) and (manca or C.manca_nel_md(p) and p["blocco_md"] is not None):
            scritto = p["pdf"] if manca else "".join(re.findall(r"solo nel PDF: '([^']*)'", p["nota"]))
            if lettere := "".join(c for c, _ in VV.forti_di(scritto) if c.isalnum()):
                testi.append((lettere, [{"p": p["pagina"] - 1, "i": None, "s": None, "bbox": p["bbox"]}] if manca else elementi[p["blocco_md"]]["fonti"],
                              se_ne_parla, None if manca else p["blocco_md"]))
    paragrafi = [dict(p, riquadri={}, zone=[]) for p in (che_cosa_prendono(cambi, elementi) if testi else ())]

    def distanza(p: dict, f: dict) -> float:
        qui = [figure.distanza(f["bbox"], x["bbox"]) for x in p["fonti"] if x["p"] == f["p"]]
        return min(qui, default=1.0) if p["fonti"] else 0.0

    def quanto(testo: tuple, p: dict) -> float:
        """Quanta parte del testo prende il paragrafo; niente se quel testo non puo' essere suo."""
        t, fonti, se_ne_parla, blocco = testo
        puo = blocco != p["blocco"] and (se_ne_parla or distanza(p, fonti[0]) <= ACCANTO and (p["fonti"] or len(t) >= SI_RICONOSCE))
        return len(sue_lettere(t, p["preso"])) / len(t) if puo else 0.0
    for testo in sorted(testi, key=lambda x: (-max((quanto(x, p) for p in paragrafi), default=0.0), -len(x[0]))):
        t, fonti, _, blocco = testo
        # fra piu' paragrafi che lo prendono un testo corto e' di quello che prende poco altro; poi conta quale gli sta piu' vicino
        p = max(paragrafi, key=lambda p: (quanto(testo, p), -len(p["preso"]) if len(t) < SI_RICONOSCE else 0, -distanza(p, fonti[0])), default=None)
        if not p or quanto(testo, p) < STESSO_PARAGRAFO:
            continue
        if blocco is None:
            q, r = fonti[0]["p"], fonti[0]["bbox"]
            p["riquadri"][q] = figure.unione([r, p["riquadri"].get(q, r)])
        else:
            p["zone"] += fonti
        # le lettere che un testo spiega non ne spiegano un altro: due indirizzi possono avere una riga uguale
        sue = sue_lettere(t, p["preso"])
        p["preso"] = "".join(" " if k in sue else c for k, c in enumerate(p["preso"]))
    if not any(p["riquadri"] or p["zone"] for p in paragrafi):
        return cambi
    return [dict(c, zone=[[*({"p": q, "i": None, "s": None, "bbox": r} for q, r in p["riquadri"].items()), *p["zone"]] for p in paragrafi if p["cambio"] == n])
            for n, c in enumerate(cambi)]


# ---------------------------------------------------------------- la verifica del testo proposto, senza scrivere

def verifica_di(d, blocchi: list[str] | None = None, elementi: list[dict] | None = None):
    """La verifica del .md, o dei paragrafi dati al suo posto, fatta in memoria: i punti con i loro identificativi, e
    nessun file scritto."""
    import verifica as VV
    v = VV.Verifica(d.pdf, d.nome)
    if blocchi is not None:
        v.md, v.elementi = list(blocchi), list(elementi)
        v.mappa = dict(v.mappa, elementi=v.elementi)
        v.riga, r = [], 1
        for t in v.md:
            v.riga.append(r)
            r += t.count("\n") + 2
    # con una sola riga da mostrare la tabella dei simboli e i suoi conteggi si calcolano senza scriverli
    v.solo_riga = 1
    v.prepara()
    v.solo_riga = None
    v.esegui()
    v.unisci_punti()
    return v


def cio_che_manca(p: dict, v=None) -> str:
    """Cio' che la pagina ha e nessun paragrafo del .md porta, per nominarlo alla persona: un disegno, o un testo, che la verifica v legge con gli spazi
    della pagina. Vuoto se il punto dice altro."""
    import controllo as C
    if p.get("tipo") == C.DISEGNO_CHE_MANCA:
        return "il disegno nella cornice rossa"
    if not C.manca_un_testo(p):
        return ""
    testo, suoi = C.testo_nel_pdf(p), set((p.get("segno") or {}).get("giallo") or ())
    if v and suoi:
        pg = v.pagina(p["pagina"] - 1)
        testo = pg.zona([n for n in range(min(suoi), max(suoi) + 1) if n in suoi or pg.ch[n].isspace()]) + ("…" if len(suoi) > 200 else "")
    return f"il testo «{testo}»"


def a_parole(p: dict) -> str:
    """Una differenza dal PDF come la persona la legge; di una tabella con la riga e la colonna, contate come la pagina le stampa."""
    import controllo as C
    if manca := cio_che_manca(p):
        return f"resta fuori dal .md {manca}"
    nota, pdf, md = (p.get(k) or "" for k in ("nota", "pdf", "md"))
    frase = C.tabella_a_parole(p) or C.punto_a_parole(nota, pdf)
    if p.get("tipo") != "tabella" or not re.match(r"riga \d+ della tabella: |intestazione, ", nota):
        return frase or nota or p.get("tipo") or ""
    if re.search(r"[\\^_{}]", md):
        import verifica as VV
        md = VV.latex_visibile(md)   # il punto porta la cella com'e' scritta nel .md
    cella = re.search(r"cella (riga \d+, colonna \d+):", nota)
    dove = cella.group(1) if cella else nota.split(":")[0].removesuffix(" della tabella")
    meno = re.search(r"segni meno: nel PDF (\d+), nel \.md (\d+)", nota)
    if nota.endswith("il confronto con il PDF non arriva"):
        frase = "Il testo è cambiato, e qui non lo so confrontare con il PDF: guardalo sulla pagina."
    elif "righe in piu'" in nota:
        frase = f"Nel PDF c'è anche «{pdf}»."
    elif meno:
        frase = f"I segni meno nel PDF sono {meno.group(1)}, nel .md {meno.group(2)}."
    elif sta := re.search(r"nel PDF sta sotto la colonna (\d+)$", nota):
        frase = f"Nel PDF «{pdf}» sta sotto la colonna {sta.group(1)}."
    elif "in quella posizione" in nota or "non ha gli stessi caratteri" in nota:
        frase = f"Nel PDF c'è «{pdf}», nel .md " + (f"«{md}»." if md.strip() else "niente.")
    elif not frase:
        frase = nota.split(": ", 1)[-1] + "."
    return f"Nella tabella, {dove}: {frase[0].lower()}{frase[1:]}"


def con_il_posto(v, p: dict) -> str:
    """Una differenza a parole con quelle che la pagina le stampa accanto: due virgole perse si dicono con la stessa frase, e la persona deve
    sapere quale guarda. Di cio' che resta fuori dal .md, la pagina."""
    if manca := cio_che_manca(p, v):
        return f"A pagina {p['pagina']} resta fuori dal .md {manca}."
    frase, s = a_parole(p), p.get("segno") or {}
    n = next(iter(s.get("caratteri") or []), s.get("posto"))
    if p.get("tipo") == "tabella" or n is None or not p.get("pagina"):
        return frase
    ch = v.pagina(s.get("altrove", p["pagina"] - 1)).ch
    prima, dopo = ("".join(c if c.isprintable() else " " for c in x) for x in (ch[max(0, n - 40):n], ch[n:n + 40]))
    accanto = " ".join((re.search(r"(?:\S+\s+){0,3}\S*$", prima).group(0) + re.match(r"\S*(?:\s+\S+){0,3}", dopo).group(0)).split())
    return f"{frase} Sulla pagina: «…{accanto}…»." if accanto else frase


def nel_testo_nuovo(frase: str, p: dict, prima: list[dict]) -> str:
    """Una differenza dal PDF che la correzione porterebbe. «Nel .md» si puo' intendere del testo di adesso, e sembrerebbe cio' che la correzione toglie:
    qui e' il testo nuovo. E se quello di adesso li' non ha differenze, fra quelle di prima, la correzione lo allontana dal PDF: la persona lo sa prima
    del «sì». Un testo che al .md manca per intero e' una differenza di tutti i suoi caratteri."""
    def dove(x: dict) -> set:
        s = x.get("segno") or {}
        return {(x["pagina"], n[0] if isinstance(n, list) else n) for k in ("caratteri", "cella", "giallo") for n in s.get(k) or []} or ({(x["pagina"], s["posto"])} if s.get("posto") is not None else set())
    frase = re.sub(r"\b([Nn])el \.md\b", r"\1el testo nuovo", frase)
    return frase + " Nel .md di adesso lì non c'è differenza dal PDF." if dove(p) and not dove(p) & set().union(*map(dove, prima)) else frase


def segni_che_si_confondono(prima, dopo, cambi: list[dict], alla_persona: list[dict]) -> tuple[dict[str, str], list[str]]:
    """Fra due segni che nel disegno sono uguali, «r» con a pedice uno zero o una o, che cosa dice quale sia (sosia.py): per ogni differenza che la persona
    legge, per il suo codice; e a parte per quelle che la correzione chiude, perche' anche li' il prima e il dopo si vedono uguali."""
    import sosia
    segni = sosia.Sosia(prima)   # la pagina e' la stessa, con un testo e con l'altro
    di_ognuna = {p["id"]: x for p in alla_persona if (x := segni.frase(p))}
    restano, dove = [p for p in dopo.punti if p.get("nota")], dove_vanno(len(prima.md), cambi)
    toccati = {i for c in cambi for i in range(c["blocco"], c["blocco"] + len(c["prima"]))}
    chiusi = [p for p in prima.punti if p.get("blocco_md") in toccati and not any(q["id"] == p["id"] or stesso_posto(p, q, dove) for q in restano)]
    dette = set(di_ognuna.values())
    return di_ognuna, [x for x in dict.fromkeys(segni.frase(p) for p in chiusi) if x and x not in dette]


def nel_posto(x: dict, segno: dict | None) -> tuple:
    """Che cosa dice un punto e dove sta nella pagina: resta lo stesso quando nel .md cambiano le parole vicine, e con loro il suo codice. x e' il
    punto della verifica o la sua riga del registro, e segno i suoi caratteri, che la verifica scrive con il codice accanto. In una
    tabella conta anche il testo della cella: li' la nota e' uguale per ogni cella sbagliata."""
    s = segno or {}
    indici = (tuple(n[0] if isinstance(n, list) else n for n in s.get(k) or []) for k in ("caratteri", "cella"))
    posto = s.get("posto")
    return (x["tipo"], x["nota"], str(x["pagina"]), x["pdf"][:300], *indici, posto[0] if isinstance(posto, list) else posto,
            x["md"][:300] if x["tipo"] == "tabella" else "")


def stesso_posto(q: dict, p: dict, dove: dict[int, range]) -> bool:
    """Se due differenze, prima e dopo i cambi, sono la stessa: dicono la stessa cosa degli stessi caratteri della pagina; dove al PDF manca un
    segno, e un carattere non c'e', nello stesso posto e nello stesso paragrafo."""
    return nel_posto(q, q.get("segno")) == nel_posto(p, p.get("segno")) and bool(
        (p.get("segno") or {}).get("caratteri") or q.get("blocco_md") is None or p.get("blocco_md") in dove.get(q["blocco_md"], ()))


def dove_vanno(quanti: int, cambi: list[dict]) -> dict[int, range]:
    """Di ogni paragrafo di prima i posti che ha dopo i cambi: il suo, o quelli dei paragrafi che ne vengono."""
    out, k, spostato = {}, 0, 0
    for c in [*cambi, {"blocco": quanti, "prima": [], "dopo": []}]:
        out |= {i: range(i + spostato, i + spostato + 1) for i in range(k, c["blocco"])}
        k = c["blocco"] + len(c["prima"])
        out |= {i: range(c["blocco"] + spostato, c["blocco"] + spostato + len(c["dopo"])) for i in range(c["blocco"], k)}
        spostato += len(c["dopo"]) - len(c["prima"])
    return out


def che_cosa_resta(d, prima, dopo, cambi: list[dict], voci: list[str]) -> tuple[list[dict], list[tuple[dict, str]], dict[str, dict]]:
    """Le differenze dal PDF che il testo nuovo porta: quelle da dire alla persona, che nascono dal testo nuovo o sono
    delle voci di cui si parla; quelle da dire alla sola sessione, che c'erano gia' negli stessi paragrafi e nessuno ha
    ancora deciso; e quelle che qualcuno aveva gia' deciso, e che cambiano identificativo perche' le parole vicine sono
    cambiate. Una differenza e' la stessa di prima se dice la stessa cosa nello stesso posto (stesso_posto), e quella di prima non c'e'
    piu'. Alla sessione ognuna va con il codice che il controllo le conosce."""
    prima_di = {p["id"]: p for p in prima.punti}
    dopo_di = {p["id"]: p for p in dopo.punti}
    try:
        righe = {r["id"]: r for r in persona.Registro(d.f("registro")).righe}
    except persona.FuoriForma:
        righe = {}
    spariti = [p for i, p in prima_di.items() if i not in dopo_di]
    toccati, spostato = set(), 0
    for c in cambi:
        k = c["blocco"] + spostato
        toccati |= set(range(k, k + len(c["dopo"])))
        spostato += len(c["dopo"]) - len(c["prima"])
    dove = dove_vanno(len(prima.md), cambi)
    di_adesso = {v[2:] for v in voci if v.startswith("p:")}
    alla_persona, alla_sessione, gia_decisi = [], [], {}
    for i, p in dopo_di.items():
        if i in prima_di:
            if i in di_adesso:
                alla_persona.append(p)
            elif p.get("blocco_md") in toccati and not (righe.get(i, {}).get("esito") or "").strip():
                alla_sessione.append((p, i))
            continue
        era = next((q for q in spariti if stesso_posto(q, p, dove)), None)
        if era is None or era["id"] in di_adesso:
            alla_persona.append(p)
            if era is not None:
                spariti.remove(era)
            continue
        spariti.remove(era)
        r = righe.get(era["id"], {})
        if (r.get("esito") or "").strip():
            gia_decisi[i] = {"punto": era["id"], "chi": r.get("chi") or "", "quando": r.get("quando") or "",
                             "esito": r["esito"] if r["esito"].strip().lower() in ("ok", "originale") else "ok"}
        else:
            alla_sessione.append((p, era["id"]))
    return alla_persona, alla_sessione, gia_decisi


# ---------------------------------------------------------------- il messaggio per la persona

def tratti_che_cambiano(prima: str, dopo: str) -> list[list[tuple[int, int, int, int]]]:
    """I tratti che cambiano fra due testi, (inizio, fine) nel primo e nel secondo, a parti intere: una formula, una
    parola, un segno. Quelli vicini stanno in un gruppo, che si mostra insieme."""
    a, b = PARTI.findall(prima), PARTI.findall(dopo)
    pa, pb = [0], [0]
    for x in a:
        pa.append(pa[-1] + len(x))
    for x in b:
        pb.append(pb[-1] + len(x))
    out: list[list[tuple[int, int, int, int]]] = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        t = (pa[i0], pa[i1], pb[j0], pb[j1])
        if out and t[0] - out[-1][-1][1] < VICINI:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def solo_cio_che_cambia(x: str, y: str, tratti: list[tuple[int, int, int, int]]) -> tuple[list, list]:
    """Per ognuno dei due testi i caratteri da segnare: di ogni tratto le sole lettere diverse; dove un testo non ha
    niente - un'aggiunta, una cosa tolta - il carattere accanto, che ne mostra il posto. Cosi' i due testi si vedono sempre nello stesso
    punto."""
    import controllo as C
    in_x, in_y = [], []
    for a0, a1, b0, b1 in tratti:
        (p0, p1), (q0, q1) = C.cio_che_cambia(x[a0:a1], y[b0:b1])
        for testo, da, pezzo, (r0, r1), segni in ((x, a0, x[a0:a1], (p0, p1), in_x), (y, b0, y[b0:b1], (q0, q1), in_y)):
            if pezzo:
                a, b = da + r0, da + r1
            else:
                b = max(1, len(testo[:da].rstrip()))
                a = b - 1
            if segni and a < segni[-1][1]:
                segni[-1] = (segni[-1][0], max(b, segni[-1][1]))
            elif testo:
                segni.append((a, b))
    return in_x, in_y


def disegnato(riga: str, tipo: str, segni: list[tuple[int, int]]) -> list[str]:
    """Il tratto della riga con in rosso cio' che cambia, come la chat lo disegna; dove il disegno non riesce, il testo
    com'e' scritto, e lo si dice. Senza segni e' un paragrafo intero, dove niente cambia: come sulla pagina, senza rosso."""
    riga, largo = (riga, 70) if segni else (in_una_riga(come_sulla_pagina(riga))[0], len(riga))
    segni = segni or [(0, 0)]
    import controllo as C
    if IMMAGINE.fullmatch(riga.strip()):
        return [f"(l'immagine «{riga.strip()[2:].split('](')[0]}»)"]
    try:
        righe = C.da_disegnare(C.tratto_leggibile(riga, riga, tipo, largo=largo, anche_senza_formule=True, segni=segni))
    except (ValueError, IndexError):
        righe = []
    if righe:
        return [f"$${r}$$" for r in righe]
    da, al = max(0, segni[0][0] - largo), min(len(riga), segni[-1][1] + largo)
    return ["(questo tratto non lo so disegnare: eccolo com'è scritto)", "",
            "````", ("…" if da else "") + riga[da:al] + ("…" if al < len(riga) else ""), "````"]


# la riga sotto l'intestazione di una tabella, che la pagina non stampa
RIGA_DI_TRATTINI = re.compile(r"\|(?:\s*:?-{3,}:?\s*\|)+\s*")


def in_una_riga(blocco: str) -> tuple[str, str]:
    """Il paragrafo su una riga sola, con il tipo per chi lo disegna."""
    return (" ".join(r for r in blocco.split("\n") if not RIGA_DI_TRATTINI.fullmatch(r)), "formula" if blocco.startswith("$$") else "")


def coppie_di_righe(c: dict) -> list[tuple[tuple[str, str], tuple[str, str]]]:
    """Le righe da confrontare in un cambio, prima e dopo, ognuna con il suo tipo e con il solo testo che la pagina stampa: una tabella riga per
    riga, ogni altro paragrafo su una riga; piu' paragrafi diventati un altro numero in una riga sola, con «¶» fra l'uno e
    l'altro."""
    prima, dopo = ([x for x in map(come_sulla_pagina, c[k]) if x] for k in ("prima", "dopo"))
    if len(prima) != len(dopo):
        return [tuple((FRA_PARAGRAFI.join(in_una_riga(b)[0] for b in x), "") for x in (prima, dopo))]
    out = []
    for x, y in zip(prima, dopo):
        if x == y:
            continue
        rx, ry = x.split("\n"), y.split("\n")
        if x.startswith("|") and y.startswith("|") and len(rx) == len(ry):
            out += [((p, ""), (q, "")) for p, q in zip(rx, ry) if p != q and not RIGA_DI_TRATTINI.fullmatch(q)]
        else:
            out.append((in_una_riga(x), in_una_riga(y)))
    return out


def pagine_di(c: dict, elementi: list[dict]) -> str:
    fonti = [e.get("fonti", []) for e in elementi[c["blocco"]:c["blocco"] + len(c["prima"])]]
    pagine = sorted({f["p"] + 1 for sue in fonti + c.get("zone", []) for f in sue})
    return ("pagina " + str(pagine[0]) if len(pagine) == 1 else "pagine " + ", ".join(map(str, pagine)) if pagine else "")


def prima_e_dopo(cambi: list[dict], elementi: list[dict]) -> list[str]:
    """Le righe del messaggio che mostrano i cambi: per ogni tratto dove sta, il prima e il dopo, come la pagina li stampa; e a parole cio'
    che nel disegno non si vede, sotto il numero del suo cambio."""
    pezzi = []
    for c in cambi:
        diventa, suoi = che_cosa_diventa(c["prima"], c["dopo"]), []
        da_mostrare = [(x, y, tratti) for x, y in coppie_di_righe(c)
                       for tratti in (tratti_che_cambiano(x[0], y[0]) if x[0] and y[0] else [[(0, len(x[0]), 0, len(y[0]))]])]
        if diventa and not da_mostrare and len(cambi) > 1:
            # le parole restano quelle: si mostra il paragrafo intero, e che cosa diventa
            da_mostrare = [(in_una_riga(x), in_una_riga(y), []) for x, y in zip(c["prima"], c["dopo"]) if x != y]
        for (x, tipo_x), (y, tipo_y), tratti in da_mostrare:
            in_x, in_y = solo_cio_che_cambia(x, y, tratti)
            suoi.append((pagine_di(c, elementi), disegnato(x, tipo_x, in_x) if x else ["(niente)"],
                         disegnato(y, tipo_y, in_y) if y else ["(niente: il testo si toglie)"]))
        if suoi and diventa:
            suoi[-1][2].extend(["", diventa])
        pezzi += suoi
    out = []
    for n, (dove, prima, dopo) in enumerate(pezzi, 1):
        testa = " · ".join(x for x in (f"**{n}.**" if len(pezzi) > 1 else "", dove) if x)
        out += ([testa, ""] if testa else []) + ["Prima:", "", *prima, "", "Dopo:", "", *dopo, ""]
    a_parte = in_piu_che_cambia(*([b for c in cambi for b in c[k]] for k in ("prima", "dopo")), solo=not pezzi) if cambi else ""
    return out + ([a_parte, ""] if a_parte else [])


def componi(d, cambi: list[dict], elementi: list[dict], avvisi: list[str], fuori: list[str] = (), errori_dell_autore: list[str] = (),
            simili: list[str] = (), si_sa_dove: bool = True) -> str:
    """Il messaggio per la persona: i refusi dell'autore che il testo nuovo corregge, il prima e il dopo di ogni cambio, che cosa distingue due segni che
    nel disegno sono uguali, cio' che la pagina ha e resta fuori dal .md, le differenze dal PDF che il testo nuovo porta, poi la domanda. si_sa_dove: di ogni refuso si sa
    quali caratteri della pagina cambia, e le sue differenze non sono fra gli avvisi."""
    out = [*errori_dell_autore, *prima_e_dopo(cambi, elementi), *(x for frase in (*simili, *fuori) for x in (frase, ""))]
    if avvisi:
        testa = (("Attenzione, " + ("oltre al refuso " if errori_dell_autore and si_sa_dove else "") + "il testo nuovo è diverso dal PDF in " + ("un punto" if len(avvisi) == 1 else f"{len(avvisi)} punti")
                  + (", e il programma non sa se è il refuso" if errori_dell_autore and not si_sa_dove else "")) if cambi else
                 "Il testo del .md e quello del PDF sono diversi") + ":"
        out += [f"{testa} {avvisi[0]}", ""] if len(avvisi) == 1 else [testa, "", *(f"- {x}" for x in avvisi), ""]
    out.append(DOMANDA if cambi else DOMANDA_COM_E)
    return "\n".join(out)


def fuori_dai_recinti(blocchi: list[str]) -> list[str]:
    """I paragrafi senza le righe dei recinti di codice, che un paragrafo apre e un altro puo' chiudere: li' il testo e' citato, e un «$» o
    un'etichetta sono il testo della pagina."""
    import consegna
    righe, out = iter(consegna.righe_e_recinto("\n\n".join(blocchi))[0]), []
    for b in blocchi:
        out.append("\n".join(r for r, citata in itertools.islice(righe, b.count("\n") + 1) if not citata))
        next(righe, None)   # quella vuota fra due paragrafi
    return out


def da_guardare_prima(cambi: list[dict], vecchi: list[str], nuovi: list[str]) -> list[str]:
    """Cio' che la sessione guarda prima di mostrare: quasi sempre un errore di battitura nella copia. Non ferma niente. vecchi e nuovi
    sono tutti i paragrafi, prima e dopo i cambi."""
    import controllo as C
    vecchi, nuovi, spostato = fuori_dai_recinti(vecchi), fuori_dai_recinti(nuovi), 0
    di_prima: list[str] = []
    di_dopo: list[str] = []
    for c in cambi:
        di_prima += vecchi[c["blocco"]:c["blocco"] + len(c["prima"])]
        di_dopo += nuovi[c["blocco"] + spostato:c["blocco"] + spostato + len(c["dopo"])]
        spostato += len(c["dopo"]) - len(c["prima"])

    # cio' che il .md aggiunge alla pagina la persona non lo vede, e una correzione non lo perde. Con un paragrafo tolto se ne vanno
    # il suo segno e i suoi asterischi; il segno di pagina, il ritaglio e l'immagine, che hanno un numero o un indirizzo, no
    def persi(cambi_: list[dict], con_il_nome: bool) -> collections.Counter:
        a, b = (collections.Counter((nome, quale) for c in cambi_ for x in c[k] for nome, quale, _, _ in in_piu(x)
                                    if bool(quale) == con_il_nome) for k in ("prima", "dopo"))
        return a - b
    mancano = sum((persi([c], False) for c in cambi if c["dopo"]), persi(cambi, True))
    out = [f"nella copia manca {nome}{' ' + quale if quale else ''}: il .md lo aggiunge alla pagina, e di norma resta dov'era"
           for nome, quale in mancano]

    def html(t):
        return collections.Counter(MARCATORE_HTML.findall(FORMULA.sub("", SEGNO_DI_PAGINA.sub("", t))))
    etichette = html("\n\n".join(di_dopo)) - html("\n\n".join(di_prima))
    if etichette:
        out.append(f"il testo nuovo porta HTML ({', '.join(etichette)}): il .md e' Markdown senza HTML")
    for b in di_dopo:
        # tolte le formule a parte intere, un «$$» che resta non ha il suo, e un lettore di Markdown vi mette dentro il testo che segue
        resto = A_PARTE.sub("", b)
        if re.search(r"(?<!\\)\$\$", resto):
            out.append(f"una formula a parte non si chiude, manca un «$$»: «{b[:80]}…»")
        elif any(C._pezzi_della_riga(r) is None for r in resto.split("\n")):
            out.append(f"una formula non si chiude, manca un «$»: «{b[:80]}…»")
        out += [f"in una formula le graffe aperte e quelle chiuse non sono tante uguali: «{f[:80]}…»" for f in FORMULA.findall(b)
                if len(re.findall(r"(?<!\\)\{", f)) != len(re.findall(r"(?<!\\)\}", f))]
    return out


# ---------------------------------------------------------------- i comandi

def copia_di(d) -> tuple[Path, Path]:
    """La copia da correggere, e accanto cio' che il programma ne sa: il .md da cui e' nata e i messaggi mostrati."""
    return d.raw / f"in-correzione{d.suf}.md", d.raw / f"in-correzione{d.suf}.json"


def _della_copia(d) -> dict:
    try:
        x = json.loads(copia_di(d)[1].read_text(encoding="utf-8"))
        return x if isinstance(x, dict) else {}
    except (OSError, ValueError):
        return {}


def testo_del_md(d) -> str:
    return d.md.read_text(encoding="utf-8")


def metti_da_parte(d) -> str | None:
    """Toglie la copia da correggere. Una che porta una correzione della sessione non ancora approvata resta accanto, con la data e l'ora nel
    nome e con i suoi messaggi: ne rende il percorso. Una uguale al .md da cui e' nata, o com'e' un programma l'ha scritta, non porta niente."""
    copia, accanto = copia_di(d)
    sa, tenuta = _della_copia(d), None
    if copia.exists() and impronta_di(copia.read_text(encoding="utf-8")) not in (sa.get("dal_md"), sa.get("scritta"), impronta_di(testo_del_md(d))):
        nome = f"{copia.stem}-{datetime.datetime.now():%Y-%m-%d-%H%M%S}"
        altre = len(list(copia.parent.glob(f"{nome}*.md")))
        tenuta = copia.with_name(nome + (f"-{altre + 1}" if altre else "") + ".md")
        copia.replace(tenuta)
        if accanto.exists():
            accanto.replace(tenuta.with_suffix(".json"))
    for f in (copia, accanto):
        f.unlink(missing_ok=True)
    return str(tenuta) if tenuta else None


def ricolloca(blocchi: list[str], cambi: list[dict]) -> list[str] | None:
    """I cambi che la persona ha visto, portati sui paragrafi di adesso, che intanto sono cambiati altrove; None se non ci sono piu' quelli che
    toccavano, com'erano."""
    al_contrario, spostato = [], 0
    for c in cambi:
        al_contrario.append({"blocco": c["blocco"] + spostato, "prima": c["dopo"], "dopo": c["prima"], "segue": c["davanti"], "elementi": [{}] * len(c["dopo"])})
        spostato += len(c["dopo"]) - len(c["prima"])
    out = list(blocchi)
    return out if rimetti(out, [{} for _ in out], al_contrario) is None else None


def riprendi_la_copia(d, impronta: str) -> str | None:
    """Il «sì» va al messaggio che la persona ha visto. Se la copia di quel messaggio e' stata messa da parte per far posto a un'altra correzione
    torna al suo posto, e se intanto il .md e' cambiato altrove i suoi cambi si portano su quello di adesso. Dove sono cambiati anche i
    paragrafi che toccava rende il percorso della copia, che resta com'e'."""
    copia, accanto = copia_di(d)
    md = testo_del_md(d)
    for f in (accanto, *d.raw.glob(f"{copia.stem}-????-??-??-??????*.json")):
        try:
            sa = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        visto = (sa.get("mostrati") or {}).get(impronta)
        if visto is None or not f.with_suffix(".md").exists():
            continue
        nata_ora = sa.get("dal_md") == impronta_di(md)
        nuovi = None if nata_ora or "cambi" not in visto else ricolloca(blocchi_di(md), visto["cambi"])
        if nata_ora and f != accanto:
            metti_da_parte(d)
            f.with_suffix(".md").replace(copia)
            f.replace(accanto)
        elif nuovi is not None:
            metti_da_parte(d)
            _scrivi_accanto(copia, "\n\n".join(nuovi) + "\n")
            _scrivi_accanto(accanto, json.dumps({"dal_md": impronta_di(md), "mostrati": {impronta: visto}}, ensure_ascii=False))
            if f != accanto:
                f.with_suffix(".md").unlink()
                f.unlink()
        return None if nata_ora or nuovi is not None else str(f.with_suffix(".md"))
    return None


def apri(d, scritta: str | None = None) -> dict:
    """La copia da correggere. Con «scritta» porta gia' quel testo, una correzione che un programma ha composto, e quella di prima si mette
    da parte."""
    segna_fonte(d.raw, d.suf, d.md)
    copia, accanto = copia_di(d)
    md, sa = testo_del_md(d), _della_copia(d)
    nata_ora = sa.get("dal_md") == impronta_di(md)
    # com'e' un programma l'ha scritta porta una correzione della rilettura, che ha il suo messaggio: chi apre ne corregge un'altra
    if scritta is None and nata_ora and copia.exists() and impronta_di(copia.read_text(encoding="utf-8")) not in (impronta_di(md), sa.get("scritta")):
        return {"copia": str(copia), "gia_corretta": "la copia porta gia' correzioni non ancora approvate, e resta com'e'"}
    vecchia = metti_da_parte(d)
    _scrivi_accanto(copia, scritta if scritta is not None else md)
    _scrivi_accanto(accanto, json.dumps({"dal_md": impronta_di(md)} | ({"scritta": impronta_di(scritta)} if scritta is not None else {})))
    if not vecchia:
        return {"copia": str(copia)}
    return {"copia": str(copia), "copia_di_prima": vecchia,
            "perche": ("la copia di prima portava una correzione non ancora approvata, e resta accanto: il «sì» al suo messaggio la ritrova" if nata_ora else
                       "il .md e' cambiato dopo che quella copia e' nata: le correzioni che porta si rifanno in questa")}


def la_pagina(d, n: int) -> dict:
    """L'immagine di una pagina del PDF. Fuori dal controllo non c'e' un ritaglio da guardare, e aprire il PDF vuole un programma che non tutti
    hanno: chi corregge guarda questa."""
    import pypdfium2 as pdfium
    import revisione as RV
    doc = pdfium.PdfDocument(str(d.pdf))
    if not 1 <= n <= len(doc):
        return {"pagina": None, "perche_la_pagina": f"il PDF ha {len(doc)} pagine, e la {n} non c'e'"}
    out = d.raw / "pagine" / f"p{n:03d}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    doc[n - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB").save(out)
    return {"pagina": str(out)}


def codici_di_adesso(d) -> dict[str, str]:
    """Dei punti che nel registro non ci sono piu' con il loro codice, quello che hanno adesso: un punto ne prende un altro quando nel .md cambiano le parole vicine, e resta lo stesso
    punto. Chi l'ha guardato, o gli ha gia' risposto, ha detto la sua, e non si perde."""
    import controllo as C
    try:
        righe, segni = C.registro_del(d.f("registro")).righe if d.f("registro").exists() else [], C.segni_scritti(d)
    except (persona.FuoriForma, OSError):
        return {}
    di_oggi, sta = collections.defaultdict(list), {r["id"]: nel_posto(r, segni.get(r["id"])) for r in righe}
    for r in righe:
        if (r.get("stato") or "aperto") in ("aperto", "visto"):
            di_oggi[sta[r["id"]]].append(r["id"])
    return {i: di_oggi[x][0] for i, x in sta.items() if len(di_oggi.get(x, ())) == 1 and i != di_oggi[x][0]}


def nel_testo_di_dopo(q: dict, dopo, dove: dict[int, range]) -> dict | None:
    """Un punto di prima com'e' nel testo nuovo: lo stesso, o, se li' e' cambiato altro, quello sugli stessi caratteri della pagina; niente se li' non c'e' piu' differenza."""
    def suoi(x: dict) -> set[int]:
        s = x.get("segno") or {}
        return {n[0] if isinstance(n, list) else n for n in (*(s.get("caratteri") or ()), *(s.get("cella") or ()), *([s["posto"]] if s.get("posto") is not None else ()))}
    return next((p for p in dopo.punti if p["id"] == q["id"]), None) or next((p for p in dopo.punti if stesso_posto(q, p, dove)), None) or next(
        (p for p in dopo.punti if p["pagina"] == q["pagina"] and p.get("blocco_md") in dove.get(q.get("blocco_md"), ()) and suoi(p) & suoi(q)), None)


def voci_di_adesso(d, prima, voci: list[str]) -> tuple[list[str], list[str]]:
    """I codici delle voci come il controllo le chiama adesso, e quelli che non ci sono. Un punto cambia codice quando le parole vicine
    cambiano: la verifica tiene di ogni riga del registro il posto nella pagina, e da li' si ritrova."""
    import controllo as C
    import rilettura
    noti = {f"c:{r['id']}" for r in (C.leggi_csv(d.f("campione"))[1] if d.f("campione").exists() else [])}
    noti |= {p["codice"] for p in rilettura.leggi(d.raw, d.suf)["proposte"]} | {f"p:{p['id']}" for p in prima.punti}
    di_prima = {f"p:{r['id']}": r for r in C.registro_del(d.f("registro")).righe}
    trovate, mancano = [], []
    for v in voci:
        if v not in noti and v in di_prima:
            sta = nel_posto(di_prima[v], C.segno_scritto(d, di_prima[v]))
            v = next((f"p:{p['id']}" for p in prima.punti if nel_posto(p, p.get("segno")) == sta), v)
        (trovate if v in noti else mancano).append(v)
    return list(dict.fromkeys(trovate)), mancano


def confronta(d, voci: list[str], refuso: str | None = None, non_refuso: bool = False) -> dict:
    """Tutto cio' che serve al messaggio e alla registrazione: i cambi, i paragrafi e la mappa che ne vengono, le
    differenze dal PDF, i refusi dell'autore che il testo nuovo corregge, il messaggio e la sua impronta; e le voci con il codice di adesso,
    con quelle che non ci sono. refuso sono le parole con cui la persona dichiara che la correzione e' di un refuso, e che cosa lo smentisce; non_refuso, che lei dice che
    cio' che i lettori chiamano un refuso non lo e'."""
    import refusi
    import rilettura
    copia, _ = copia_di(d)
    letture = rilettura.leggi(d.raw, d.suf)
    detti_refusi = {i for i, x in rilettura.dei_punti(d, letture).items() if x.get("refuso")}
    # una correzione della rilettura porta con se' i refusi che i lettori hanno detto dei suoi punti: chi la rimostra, con un altro testo o con le altre parole della persona, nomina lei sola
    con_lei = [f"p:{i}" for p in letture["proposte"] if p["codice"] in voci for i in p.get("refusi_dei_punti", [])]
    md = testo_del_md(d)
    t_copia = copia.read_text(encoding="utf-8") if copia.exists() else md
    vecchi = blocchi_di(md)
    mappa = json.loads((d.raw / f"mappa{d.suf}.json").read_text(encoding="utf-8"))
    cambi = cambi_fra(vecchi, blocchi_di(t_copia))
    nuovi, elementi = applica_cambi(vecchi, cambi), elementi_dopo(mappa["elementi"], cambi)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            prima = verifica_di(d)
            chieste, (voci, mancano) = voci, voci_di_adesso(d, prima, [*voci, *con_lei])
            mancano = [v for v in mancano if v in chieste]   # un punto che non c'e' piu' non ha piu' una differenza da dichiarare
            # un refuso puo' avere due punti, uno per ogni meta' di uno scambio: il «sì» e' uno, e li chiude tutti e due
            voci = list(dict.fromkeys([*voci, *(f"p:{i}" for p in prima.punti if f"p:{p['id']}" in voci and (refuso or p["id"] in detti_refusi) for i in refusi.con_il_gemello(prima, p)[1])]))
            dopo = verifica_di(d, nuovi, elementi) if cambi else prima
            delle_voci, di_tutti = (con_le_zone(dopo, cambi, elementi, voci, anche_altri) for anche_altri in (False, True))
            for con_zone in (delle_voci, di_tutti):
                if con_zone != cambi:
                    sue = elementi_dopo(mappa["elementi"], con_zone)
                    nuova = verifica_di(d, nuovi, sue)
                    # le zone dei punti di cui nessuno parla valgono solo se il confronto torna meglio: un «3» aggiunto li' accanto puo' essere un altro
                    if con_zone is delle_voci or len(nuova.punti) < len(dopo.punti):
                        cambi, elementi, dopo = con_zone, sue, nuova
    except SystemExit as e:
        # si ferma con le sue parole se uno dei suoi file non si legge; qui il comando da ripetere e' quello della sessione
        raise ValueError(str(e).removeprefix("VERIFICA - ").replace("si rilancia la verifica", "si rilancia lo stesso comando")) from None
    alla_persona, alla_sessione, gia_decisi = che_cosa_resta(d, prima, dopo, cambi, voci)
    di_ognuna, chiusi = segni_che_si_confondono(prima, dopo, cambi, alla_persona)
    detti = {p["id"]: (nel_testo_nuovo(con_il_posto(dopo, p), p, prima.punti) if cambi else con_il_posto(dopo, p))
             + (f" {di_ognuna[p['id']]}" if p["id"] in di_ognuna else "") for p in alla_persona}
    avanti, dove = 0, []   # ogni cambio, con il numero che il suo primo paragrafo ha nel testo nuovo
    for c in cambi:
        dove.append(dict(c, va_in=c["blocco"] + avanti))
        avanti += len(c["dopo"]) - len(c["prima"])
    dai_lettori, smentiti = refusi.delle_proposte(d, prima, voci, dove, mappa["elementi"]) if not non_refuso else ({}, [])
    # un refuso che il testo ha gia' giusto non cambia niente: sta nel punto di cui si parla
    suoi = {} if not refuso else refusi.dei_cambi(prima, dove, refuso) if cambi else refusi.gia_giusti(prima, [p for p in prima.punti if f"p:{p['id']}" in voci], refuso)
    dell_autore = refusi.insieme(dai_lettori, suoi)
    # la differenza che un refuso corretto fa e' voluta, e il messaggio la tiene lontana da quelle che possono essere un errore
    volute = {p["id"] for p in alla_persona if cambi and refusi.lo_spiega(dell_autore, p)}
    non_nominati = refusi.non_nominati(list(suoi.values()), refuso) if refuso else []
    si_sa_dove = all(x.get("lettere") for x in dell_autore)
    # e una voce che i lettori dicono giusta perche' sbaglia la pagina, che lo stesso «sì» chiude; se la correzione cambia quel posto, non c'e' piu' niente da dire
    dove_ora, di_refusi = dove_vanno(len(prima.md), cambi), [q for q in prima.punti if f"p:{q['id']}" in voci and q["id"] in detti_refusi]
    ora = {q["id"]: p for q in di_refusi if (p := nel_testo_di_dopo(q, dopo, dove_ora))}
    detti_giusti, tornano = refusi.delle_voci(d, prima, voci, dopo, ora) if not non_refuso else ({}, [])
    fatte, dopo_di_lei = valide(d.raw, d.suf), "\n\n".join(nuovi) + "\n"
    gia_dette = {i for x in dell_autore for i in refusi.voci_di(x)}
    dichiarati = [x for x, stato in refusi.seguiti(fatte, dopo_di_lei) if not stato]   # uno gia' dichiarato non si dichiara due volte, comunque si chiami adesso il suo punto
    gia_giusti = [x for x in detti_giusti.values() if not refusi.voci_di(x) & gia_dette and not any(refusi.nello_stesso_posto(x, y) for y in (*dichiarati, *dell_autore))]
    volute |= {p["id"] for q, p in ora.items() if cambi and any(q in refusi.voci_di(x) for x in gia_giusti)}
    errori = [*refusi.a_parole(dell_autore, gia_nel_testo=not cambi), *refusi.a_parole(gia_giusti, gia_nel_testo=True)]
    dell_autore = refusi.senza_le_lettere([*dell_autore, *gia_giusti])
    questa = {"n": numero_nuovo(leggi_file(d.raw, d.suf)), "cambi": cambi, "refusi": dell_autore}
    si_perdono = refusi.che_si_perdono(fatte, md, [*fatte, questa], dopo_di_lei) if cambi else []
    contrari = refusi.che_si_rimettono(tornano) + (["Non lo dichiaro un refuso dell'autore: il certificato non ne parla."] if non_refuso else [])
    # di cio' che la pagina ha e il .md no la persona non ha ancora visto niente: con il messaggio le vanno i ritagli, e cio' che resta fuori porta il
    # numero del suo
    di_cio_che_manca = {f"p:{p['id']}" for p in prima.punti if cio_che_manca(p)}
    mancava = [v for v in voci if v in di_cio_che_manca]
    fuori = [f"Ritaglio {n}. {detti[v[2:]]}" for n, v in enumerate(mancava, 1) if v[2:] in detti]
    messaggio = componi(d, cambi, mappa["elementi"], [x for i, x in detti.items() if f"p:{i}" not in mancava and i not in volute], fuori,
                        errori, [*contrari, *(di_ognuna[i] for i in di_ognuna if i in volute), *chiusi], si_sa_dove) if cambi or voci else None
    cartella = d.raw / f"verifica-ritagli{d.suf}"
    # e' di cio' che la persona vede: se il .md cambia altrove il messaggio e' lo stesso, e il suo «sì» vale
    visti = [{"blocco": c["blocco"], "prima": c["prima"], "dopo": c["dopo"], "davanti": vecchi[c["blocco"] - 1] if c["blocco"] else None} for c in cambi]
    impronta = impronta_di("\n".join([json.dumps([(c["blocco"], c["prima"], c["dopo"]) for c in cambi], ensure_ascii=False), ",".join(sorted(voci)),
                                      messaggio or ""]))[:12]
    return {"cambi": cambi, "visti": visti, "vecchi": vecchi, "nuovi": nuovi, "elementi": elementi, "mappa": mappa, "md": md, "voci": voci, "mancano": mancano,
            "tenuti": detti, "gia_decisi": gia_decisi, "messaggio": messaggio, "impronta": impronta, "avvisi": list(detti.values()), "refusi": dell_autore, "refusi_smentiti": smentiti, "non_nominati": non_nominati,
            "dichiarati": len(suoi), "detti_dai_lettori": bool(gia_giusti), "si_perdono": si_perdono, "non_refusi": sorted(q["id"] for q in di_refusi) if non_refuso else [],
            "ritagli": [str(f) for v in mancava if (f := next((x for x in (cartella / f"{v[2:]}-segno.png", cartella / f"{v[2:]}.png") if x.is_file()), None))],
            "stesse": {p["id"]: noto for p, noto in alla_sessione},
            "restano": [{"codice": f"p:{noto}", "che_cosa": a_parole(p), "nel_pdf": p["pdf"], "nel_md": p["md"],
                         "ritaglio": str(f) if (f := cartella / f"{noto}.png").is_file() else None}
                        for p, noto in alla_sessione]}


def mostra(d, voci: list[str], refuso: str | None = None, non_refuso: bool = False) -> dict:
    """Il messaggio con il prima e il dopo, o, se la copia non cambia niente e le voci sono nominate, quello che chiede se
    lasciare il testo com'e'. Una correzione proposta (r:<punto>:<impronta>) vale il suo punto: la persona puo' tenere il testo
    di adesso, o volerne un altro, e in tutti e due i casi il punto si chiude come lei dice. Con refuso la correzione e' di un errore che la pagina
    stampa, e il messaggio lo dice; con non_refuso la persona ha detto che cio' che i lettori chiamano un refuso non lo e', e non si dichiara."""
    voci = [f"p:{v.split(':')[1]}" if v.startswith("r:") else v for v in voci]
    riallinea(d.dir, d.raw, d.suf, d.md.name)
    nata_da = _della_copia(d).get("dal_md")
    if copia_di(d)[0].exists() and nata_da and nata_da != impronta_di(testo_del_md(d)):
        # confrontata con il .md di adesso, la copia rimetterebbe com'era cio' che e' entrato dopo che e' nata
        return {"messaggio": None, "per_te": ["il .md e' cambiato dopo che questa copia e' nata: si rilancia apri, che tiene da "
                                              "parte la copia di prima e ne da' una nuova, e vi si rifa' la correzione"]}
    x = confronta(d, voci, refuso, non_refuso)
    per_te = []
    if refuso and not x["dichiarati"] and (x["cambi"] or not x["detti_dai_lettori"]):
        per_te.append("la pagina porta gia' scritto il testo nuovo: l'errore e' della lettura, non dell'autore, e il messaggio non lo dice un refuso" if x["cambi"] else
                      "di queste voci il programma non sa dire che cosa la pagina stampa al posto del testo, e il refuso non lo puo' dichiarare: dillo alla persona" if any(v.startswith("p:") for v in x["voci"]) else
                      "la copia e' uguale al .md, e non c'e' un refuso da dichiarare: se il testo ha gia' la forma giusta, in --voci va il codice del suo punto")
    elif refuso and (dubbi := [r for r in x["refusi"] if not r["nel_pdf"]]):
        per_te.append("che cosa la pagina stampa qui il programma non lo sa: " + "; ".join(f"«{r['stampa'] or r.get('era') or ''}»" for r in dubbi) + ". Guardalo sul ritaglio: se la pagina stampa gia' il testo nuovo "
                      "l'errore e' della lettura, e quel cambio si mostra da solo, senza --refuso")
    if x["non_nominati"]:
        per_te.append("le parole di --refuso non nominano " + "; ".join(f"«{r.get('era', r['stampa'])}», che diventa «{r['testo']}»" for r in x["non_nominati"]) + ": se e' una svista nella copia si rimette "
                      "com'era, se e' un altro refuso si aggiunge al file")
    if x["si_perdono"]:
        per_te.append("la correzione cambia ancora un posto dove la persona ha gia' approvato un refuso dell'autore: " + "; ".join(x["si_perdono"]) + ". Se e' una svista nella copia si "
                      "rimette com'era; se e' voluto, dillo alla persona: con il suo «sì» il certificato dira' che quel refuso nel testo non si ritrova piu'")
    per_te += [f"{', '.join(x['mancano'])}: nel controllo non c'e' una voce con questo codice, e il «sì» non ne chiude nessuna. O il testo e' cambiato "
              f"e il punto si e' chiuso, o il codice e' sbagliato: quello giusto sta nel messaggio dopo"] if x["mancano"] else []
    if x["messaggio"] is None:
        return {"messaggio": None, "per_te": per_te + ["la copia e' uguale al .md: non c'e' niente da mostrare. Se la persona dice "
                                                       "che il testo di una voce e' giusto, si rilancia con --voci e il suo codice"]}
    if not x["cambi"]:
        import controllo as C
        import refusi
        # di un refuso che il testo ha gia' giusto la proposta del registro e' la parola sbagliata, com'e' stampata
        del_registro = {f"p:{r['id']}": r for r in C.registro_del(d.f("registro")).righe if not any(r["id"] in refusi.voci_di(y) for y in x["refusi"])}
        for v in x["voci"]:
            p = C.proposta_del_punto(d, del_registro[v]) if v in del_registro else None
            if p:
                per_te.append(f"{v}: la voce ha una correzione proposta, «{p['dopo']}» al posto di «{p['prima']}», e la copia non la porta. Se la persona l'ha "
                              f"approvata con altre parole, si scrive nella copia e si rimostra; se vuole il testo com'e', va bene cosi'")
    copia, accanto = copia_di(d)
    sa = _della_copia(d)
    sa.setdefault("dal_md", impronta_di(x["md"]))
    sa.setdefault("mostrati", {})[x["impronta"]] = {"voci": x["voci"], "cambi": x["visti"], **({"refuso": refuso} if refuso else {}), **({"non_refuso": True} if non_refuso else {})}
    _scrivi_accanto(accanto, json.dumps(sa, ensure_ascii=False, indent=1))
    return {"messaggio": x["messaggio"], "impronta": x["impronta"], "voci": x["voci"], "ritagli": x["ritagli"], "avvisi": x["avvisi"], "restano": x["restano"],
            "refusi": x["refusi"], "refusi_smentiti": x["refusi_smentiti"],
            "per_te": per_te + da_guardare_prima(x["cambi"], x["vecchi"], x["nuovi"])}


def corri(programma: str, *argomenti: str) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / programma), *argomenti], capture_output=True,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode == 0, (r.stdout + r.stderr).decode("utf-8", "replace")


NON_PASSATE = "le risposte del controllo non sono passate nel registro: "
NON_SI_RITROVA = "un refuso dell'autore che la persona aveva approvato nel testo di adesso non si ritrova piu', e il certificato lo dice: "


def porta_le_risposte(d, chi: str) -> list[str]:
    """Le risposte gia' scritte nel file del controllo passano nel registro, prima che il file si rifaccia. Rende quelle
    che non vi sono entrate, con le parole della persona."""
    if not d.file.exists():
        return []
    ok, uscita = corri("controllo.py", "leggi", str(d.pdf), *(["--nome", d.nome] if d.nome else []), "--chi", chi)
    if not ok:
        return [NON_PASSATE + uscita.strip()[-300:]]
    # «risposte lette: N; da guardare: M», poi una riga rientrata per ognuna
    coda = uscita.split("da guardare:", 1)[-1].split("\n")[1:]
    da_guardare = []
    for r in coda:
        if not r.startswith("  "):
            break
        if not r.strip().startswith("campione registrata"):
            da_guardare.append("una risposta non e' entrata nel registro: " + r.strip())
    return da_guardare


def rifai_verifica_e_controllo(d) -> list[str]:
    """La verifica sul .md com'e' adesso, e il file del controllo con le sole voci che restano. Rende cio' che non e'
    riuscito: il testo e' gia' entrato, e il giro si rifa' con la fine del controllo."""
    nome = ["--nome", d.nome] if d.nome else []
    ok, uscita = corri("verifica.py", str(d.pdf), *nome, "--aggiorna", "--riapri")
    # un altro programma ha scritto il registro mentre la verifica lavorava: lei non ha scritto niente, e rilanciata legge quello nuovo
    for _ in range(persona.ALTRE_VOLTE):
        if ok or persona.Registro.CAMBIATO not in uscita:
            break
        time.sleep(1)
        ok, uscita = corri("verifica.py", str(d.pdf), *nome, "--aggiorna", "--riapri")
    if not ok:
        return ["la verifica non si e' rifatta: " + uscita.strip()[-300:]]
    if d.file.exists():
        ok, uscita = corri("controllo.py", "prepara", str(d.pdf), *nome, "--senza-ritagli")
        if not ok:
            return ["il file del controllo non si e' rifatto: " + uscita.strip()[-300:]]
    return []


def in_csv(campi: list[str], righe: list[dict]) -> bytes:
    h = io.StringIO(newline="")
    w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
    w.writeheader()
    w.writerows(righe)
    return h.getvalue().encode("utf-8-sig")


def nel_campione(d, r: dict, dopo: str) -> dict[Path, bytes]:
    """Il campione dopo il «sì» alla riscrittura r, da scrivere con il testo. Una voce che la persona ha fatto correggere e' un errore che ha
    trovato lei, e se il testo resta com'e' la voce e' giusta. Una frase che nessuno ha ancora guardato, e che la riscrittura ha cambiato, esce dal
    campione: la persona ha appena letto e approvato quel testo, e mostrarle quello di prima chiederebbe di una frase che non c'e' piu'."""
    if not d.f("campione").exists():
        return {}
    import controllo as C
    campi, righe = C.leggi_csv(d.f("campione"))
    prima, dopo = ("\n\n".join(b for c in r["cambi"] for b in c["prima"]).replace("\n", " "), dopo.replace("\n", " "))
    for x in righe:
        frase = x.get("nel_md") or ""
        if f"c:{x['id']}" in r["voci"]:
            C.esito_campione(x, "descritto: testo corretto con la persona" if r["cambi"] else "ok", r["chi"], r["quando"][:10])
        elif frase and not (x.get("esito") or x.get("commento") or "").strip() and frase in prima and frase not in dopo:
            x.update(esito="esclusa", chi=r["chi"], quando=r["quando"][:10], commento=f"riscritta con la persona, riscrittura {r['n']}")
    return {d.f("campione"): in_csv(campi, righe)}


def chiudi_i_commentati(d, r: dict) -> list[str]:
    """I punti che la persona ha tenuto e che nel registro portano gia' un commento, il problema che aveva descritto o un «sì» ritirato, si
    chiudono qui, con la prova davanti alle parole di prima: la verifica di una riga commentata lascia le parole, e una riga con un
    annullamento non la richiude, perche' non sa se la persona ci e' tornata sopra."""
    try:
        R = persona.Registro(d.f("registro"))
        for pid, x in punti_tenuti(d.raw, d.suf).items():
            riga = R.riga(pid) if pid in r["tenuti"] else None
            if riga and not (riga.get("esito") or "").strip() and (riga.get("commento") or "").strip():
                riga.update(x, commento=persona.commento_nuovo(riga, x["commento"]))
        R.scrivi()
    except (persona.FuoriForma, persona.Perdita, OSError) as e:
        return [f"i punti che la persona ha tenuto non si sono chiusi nel registro ({type(e).__name__}: {e}): il controllo li richiede"]
    return []


def voci_aperte(d) -> set[str]:
    """I codici delle voci del controllo che aspettano ancora una risposta."""
    import controllo as C
    if not d.file.exists():
        return set()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return set(C.voci_senza_risposta(d))


def gia_entrato(r: dict) -> dict:
    """Cio' che si risponde di un «sì» che era gia' nel testo quando il suo comando si rilancia."""
    return {"entrato": True, "gia_entrato": "questo «sì» era gia' entrato nel testo, e non si registra due volte", "numero": r["n"], "paragrafi": len(r["cambi"])}


def chiuse_e_rimaste(d, aperte: set[str], stesse: dict[str, str]) -> dict:
    """Le voci che un «sì» ha chiuso fra quelle che erano aperte, e quante restano. Una che resta puo' avere un codice nuovo, perche' le parole vicine
    sono cambiate: e' la stessa, e non e' chiusa, nemmeno se il «sì» si rilancia quando il codice nuovo c'era gia'."""
    def com_era(v: str) -> str:
        return f"p:{stesse.get(v[2:], v[2:])}" if v.startswith("p:") else v
    restano = {com_era(v) for v in voci_aperte(d)}
    return {"voci_chiuse": sorted(v for v in aperte if com_era(v) not in restano), "voci_che_restano": len(restano)}


def registra(d, chi: str, impronta: str) -> dict:
    gia = None
    try:
        riallinea(d.dir, d.raw, d.suf, d.md.name)
        gia = next((r for r in valide(d.raw, d.suf) if r.get("impronta") == impronta), None)
        superata = riprendi_la_copia(d, impronta)
        if superata and not gia:
            return {"entrato": False, "perche": f"i paragrafi di quella correzione intanto sono cambiati: sta in {superata}, si rifa' nella copia e si mostra",
                    "copia": apri(d)["copia"], "copia_di_prima": superata}
        aperte = voci_aperte(d)
        mostrato = (_della_copia(d).get("mostrati") or {}).get(impronta) or {}
        x = confronta(d, mostrato.get("voci", []), mostrato.get("refuso"), bool(mostrato.get("non_refuso")))
    except (ValueError, OSError) as e:   # un file che non si legge: il testo nuovo non si puo' confrontare
        perche = non_si_scrive(e) if isinstance(e, OSError) else f"{e}. Niente e' cambiato"
        return {**gia_entrato(gia), "voci_chiuse": [], "avvisi": [perche]} if gia else {"entrato": False, "perche": perche, "impronta": impronta}
    if x["impronta"] != impronta:
        if gia:
            # il comando rilanciato, perche' la prima volta si e' interrotto dopo il testo: si finisce cio' che viene dopo
            avvisi = porta_le_risposte(d, chi) + chiudi_i_commentati(d, gia)
            guasti = rifai_verifica_e_controllo(d)
            avvisi += guasti or rifai_il_certificato(d, corretto=True)
            return {**gia_entrato(gia), **chiuse_e_rimaste(d, aperte, gia.get("stesse", {})), "avvisi": avvisi}
        nuovo = mostra(d, x["voci"], mostrato.get("refuso"), bool(mostrato.get("non_refuso")))
        return {"entrato": False, "perche": "il testo non e' piu' quello che la persona ha visto: si mostra il messaggio "
                                            "nuovo, e il suo «sì» va a quello", **nuovo}
    import controllo as C
    import rilettura
    # cio' che la persona ha risposto prima parla del testo di prima, e passa nel registro per primo
    avvisi = porta_le_risposte(d, chi)
    dati, decisi = leggi_file(d.raw, d.suf), {r["id"] for r in C.registro_del(d.f("registro")).righe if (r.get("esito") or "").strip()}
    dati.setdefault("fonte_dal", adesso())
    r = {"n": numero_nuovo(dati), "chi": chi, "quando": adesso(), "voci": x["voci"], "impronta": impronta,
         "cambi": con_gli_elementi(x["cambi"], x["mappa"]["elementi"]), "tenuti": x["tenuti"], "gia_decisi": x["gia_decisi"],
         "gia_chiusi": sorted(decisi & set(x["tenuti"])), "stesse": x["stesse"], "md_prima": impronta_di(x["md"]), "md_dopo": impronta_di("\n\n".join(x["nuovi"]) + "\n"),
         **{k: x[k] for k in ("refusi", "non_refusi") if x[k]}}
    for y in r.get("refusi", []):
        y["n"] = r["n"]   # da questa riscrittura in poi il suo posto si segue
    dati.setdefault("riscritture", []).append(r)
    insieme = _riscritture(d.raw, d.suf, dati)
    if x["cambi"]:
        insieme = testo_e_mappa(d.md, d.raw / f"mappa{d.suf}.json", testo_noto(d.raw, d.suf), x["nuovi"], x["elementi"], x["mappa"], insieme)
    insieme |= nel_campione(d, r, "\n\n".join(x["nuovi"])) | rilettura.dopo_la_riscrittura(d, x["cambi"], x["voci"], chi, x["mappa"]["elementi"], x["elementi"])
    try:
        scrivi_insieme(insieme)
    except OSError as e:
        return {"entrato": False, "perche": non_si_scrive(e), "impronta": impronta}
    avvisi += chiudi_i_commentati(d, r)
    with contextlib.suppress(OSError):   # una copia che resta e' uguale al .md, e la prossima la toglie
        metti_da_parte(d)
    guasti = rifai_verifica_e_controllo(d)
    avvisi += guasti + ([NON_SI_RITROVA + "; ".join(x["si_perdono"])] if x["si_perdono"] else [])
    if not guasti and (x["refusi"] or x["cambi"]):
        avvisi += rifai_il_certificato(d, bool(x["cambi"]))
    return {"entrato": True, "numero": r["n"], "paragrafi": len(x["cambi"]), **chiuse_e_rimaste(d, aperte, x["stesse"]), "avvisi": avvisi}


# ---------------------------------------------------------------- dichiarare un refuso dopo il «sì»

DOMANDA_REFUSO = "Lo dichiaro nel certificato? Con il tuo «sì» il testo resta com'è, e cambia il solo certificato."
DOMANDA_TOLTO = "Se il testo va bene così, lo tolgo dalle cose da guardare? Con il tuo «sì» il testo resta com'è, e il certificato non ne parla più."


def che_si_possono_dichiarare(d) -> list[dict]:
    """Le riscritture approvate che hanno allontanato il testo dal PDF, o l'hanno lasciato diverso, e nessuno ha detto perche': fra loro puo' esserci la correzione di
    un refuso. Con il numero, la pagina, il prima e il dopo; di una che non ha cambiato il testo, la differenza."""
    import refusi
    out = []
    for r in valide(d.raw, d.suf):
        if r.get("chi") != A_MANO and r.get("tenuti") and not r.get("refusi"):
            coppie = [refusi.che_cosa_cambia(*(" ".join(c[k]) for k in ("prima", "dopo"))) for c in r.get("cambi") or ()]
            out.append({"numero": r["n"], "dove": r["cambi"][0].get("dove") or "", **{k: "; ".join(x[n] for x in coppie) for n, k in enumerate(("prima", "dopo"))}}
                       if coppie else {"numero": r["n"], "il testo resta com'era": " ".join(r["tenuti"].values())})
    return out


def dichiara_refuso(d, numero: int | None, smentisce: str, chi: str = "", impronta: str = "") -> dict:
    """La persona dice che una correzione gia' approvata e' di un refuso dell'autore. Il testo non cambia: la riscrittura prende i suoi «refusi», e il
    certificato, se c'e', si riscrive. Senza l'impronta rende il messaggio per lei; con l'impronta del messaggio a cui ha detto «sì» lo registra."""
    import refusi
    riallinea(d.dir, d.raw, d.suf, d.md.name)
    dati = leggi_file(d.raw, d.suf)
    r = next((x for x in dati.get("riscritture", []) if x.get("n") == numero and not x.get("annullata") and x.get("chi") != A_MANO), None)
    if r is None or not smentisce.strip():
        da_guardare = [{"numero": x["numero"], "pagina": x["pagina"], "stampa": x["stampa"] or x.get("era") or "", "testo": x["testo"]} for x in refusi.persi(valide(d.raw, d.suf), testo_del_md(d))]
        return {"messaggio": None, "perche": "non c'e' una riscrittura approvata con quel numero: qui sotto quelle che hanno allontanato il testo dal PDF"
                if r is None else "manca che cosa smentisce la pagina: il passo del documento, o che la parola non esiste", "riscritture": che_si_possono_dichiarare(d),
                **({"da_guardare": da_guardare} if da_guardare else {})}
    with contextlib.redirect_stdout(io.StringIO()):
        v = verifica_di(d)
    # cio' che ne resta nel testo di adesso, anche se intorno e' cambiato altro; e, se non ha cambiato niente, i punti di cui la persona ha tenuto il testo com'era
    qui, persi = refusi.dov_erano(r, valide(d.raw, d.suf), v.md)
    tutti = list((refusi.dei_cambi(v, qui, smentisce) if r["cambi"] else refusi.gia_giusti(v, [p for p in v.punti if p["id"] in (r.get("tenuti") or {})], smentisce)).values())
    noti = {(z["blocco"], z["da"], z["stampato"]) for x in r.get("refusi") or () if x.get("posto") and (z := refusi.dov_e_adesso(x["posto"], x.get("n") or r["n"], valide(d.raw, d.suf), v.md))}
    dichiarati = [x for x, stato in refusi.seguiti(valide(d.raw, d.suf), testo_del_md(d)) if not stato]
    trovati = [x for x in refusi.senza_le_lettere(tutti) if tuple(x["posto"][y] for y in ("blocco", "da", "stampato")) not in noti and not any(refusi.nello_stesso_posto(x, y) for y in dichiarati)]
    noti = noti or len(trovati) < len(tutti)
    if not trovati:
        non_si_ritrova = "cio' che aveva cambiato nel testo di adesso non si ritrova: e' cambiato ancora, o il programma non sa dove sia finito"
        return {"messaggio": None, "perche": f"nella riscrittura {numero} " + (
            "ogni refuso e' gia' dichiarato" + (f"; e altro di {non_si_ritrova}" if persi else "") if noti else "il testo restava com'era: la sua differenza dal PDF adesso non c'e' piu', o ha un altro codice, o il programma non sa dire che cosa la pagina stampa li'" if not r["cambi"] else
            non_si_ritrova if persi else
            "la pagina porta gia' scritto il testo nuovo: l'errore era della lettura, e non dell'autore")}
    messaggio = "\n".join([*refusi.a_parole(trovati, gia_nel_testo=True), *(prima_e_dopo(qui, v.elementi) if qui else [x for y in r["tenuti"].values() for x in (y, "")]), DOMANDA_REFUSO])
    sua = impronta_di(f"{numero}\n{messaggio}")[:12]
    if impronta != sua:
        return {"messaggio": messaggio, "impronta": sua, "refusi": trovati, **({"perche": "il testo non e' piu' quello che la persona ha visto: si mostra il "
                                                                                          "messaggio nuovo, e il suo «sì» va a quello"} if impronta else {})}
    ultima = max(x.get("n") or 0 for x in dati["riscritture"])
    r["refusi"] = [*(r.get("refusi") or ()), *(dict(x, n=ultima, dichiarato={"chi": chi, "quando": adesso()}) for x in trovati)]
    try:
        _scrivi_file(d.raw, d.suf, dati)
    except OSError as e:
        return {"dichiarato": False, "perche": non_si_scrive(e), "impronta": impronta}
    return {"dichiarato": True, "numero": numero, "refusi": trovati, "avvisi": rifai_il_certificato(d)}


def togli_da_guardare(d, numero: int | None, chi: str = "", impronta: str = "") -> dict:
    """I refusi approvati con la riscrittura di quel numero che nel testo di adesso non si ritrovano, e che alla persona vanno bene cosi', come una svista corretta dopo: al suo «sì» il
    certificato non li da' piu' da guardare. Senza l'impronta rende il messaggio per lei; con l'impronta del messaggio a cui ha detto «sì» lo registra."""
    import refusi
    riallinea(d.dir, d.raw, d.suf, d.md.name)
    suoi = [x for x in refusi.persi(valide(d.raw, d.suf), testo_del_md(d)) if x["numero"] == numero]
    if not suoi:
        return {"messaggio": None, "perche": f"con la riscrittura {numero} non c'e' un refuso da guardare: il certificato lo dichiara ancora, o non ne ha mai portato uno"}
    messaggio = "\n".join([*(f"Il refuso approvato da {x['chi']} il {x['quando']}, a p. {x['pagina']}, «{x['stampa'] or x.get('era') or ''}» corretto in «{x['testo']}», nel testo di adesso non si ritrova: quel "
                             "posto è cambiato ancora." for x in suoi), "", DOMANDA_TOLTO])
    sua = impronta_di(f"{numero}\n{messaggio}")[:12]
    if impronta != sua:
        return {"messaggio": messaggio, "impronta": sua, **({"perche": "non e' piu' quello che la persona ha visto: si mostra il messaggio nuovo, e il suo «sì» va a quello"} if impronta else {})}
    dati = leggi_file(d.raw, d.suf)
    r = next(x for x in dati["riscritture"] if x.get("n") == numero)
    for x in suoi:
        r["refusi"][x["quale"]]["tolto"] = {"chi": chi, "quando": adesso()}
    try:
        _scrivi_file(d.raw, d.suf, dati)
    except OSError as e:
        return {"tolto": False, "perche": non_si_scrive(e), "impronta": impronta}
    return {"tolto": True, "numero": numero, "avvisi": rifai_il_certificato(d)}


def ancora_verificato(d) -> bool:
    """Se lo stato che la verifica ha appena scritto dice il documento verificato."""
    try:
        return str(json.loads((d.raw / f"stato-verifica{d.suf}.json").read_text(encoding="utf-8")).get("riga") or "").startswith("verificato")
    except (OSError, ValueError, AttributeError):
        return False


def segna_la_consegna(d) -> bool:
    """Lascia fra i passi della coda il segno che la consegna del documento manca: ogni go.py avanti ci riprova finche' non riesce. Dice se il documento e' nella coda, e il segno c'e'."""
    f = d.raw / f"go{d.suf}.json"
    try:
        coda = json.loads(f.read_text(encoding="utf-8"))
        coda["passi"]["consegna"] = {"quando": adesso()}
        scrivi_insieme({f: json.dumps(coda, ensure_ascii=False, indent=1).encode("utf-8")})
    except (OSError, ValueError, KeyError, TypeError):
        return False
    return True


def rifai_il_certificato(d, corretto: bool = False) -> list[str]:
    """Il certificato di un documento che ne ha gia' uno, e la sua consegna. Rende cio' che non e' riuscito, o che resta da fare; corretto: il testo e' appena cambiato con la persona.
    Se il documento era verificato, e con il testo nuovo lo e' ancora, si rifanno subito tutti e due: se no la consegna porterebbe il testo di prima, e il documento si direbbe verificato.
    Se la consegna non riesce, chi riceve ha ancora il testo e il certificato di prima, insieme, e la coda sa che manca. Se il documento non e' piu' verificato, o se nella coda non c'e',
    resta il certificato di prima: dalla sua impronta la coda si accorge che il testo e' cambiato dopo la chiusura, e ci pensa lei."""
    import certificato
    import controllo as C
    from luoghi import USCITA
    f = d.dir / f"certificato{d.suf}.md"
    if not f.is_file():
        return []
    cambiato, di_prima = certificato.impronta_testo(d.md) != certificato.impronta_descritta(f), f.read_bytes()
    if cambiato and not certificato.riga_di_uno_verificato(f):
        # il controllo e' ancora aperto: lo rifa' la sua fine
        return [] if corretto else ["il certificato descrive ancora il testo di prima della correzione, e non si tocca: lo rifa' go.py avanti, che riporta il documento al controllo"]
    if cambiato and not ancora_verificato(d):
        return ["con il testo nuovo il documento non e' piu' verificato: certificato e consegna sono ancora quelli di prima, e lo riporta al controllo go.py avanti"]
    uscita = Path(C.del_lancio(d).get("uscita") or USCITA)
    consegnato = (uscita / d.dir.name / f"certificato{d.suf}.md").is_file()
    if cambiato and not consegnato:
        return [f"in {uscita} non c'e' la consegna di questo documento: certificato e consegna li rifa' go.py avanti"]
    ok, detto = corri("certificato.py", str(d.pdf), *(["--nome", d.nome] if d.nome else []))
    if not ok:
        return ["il certificato non si e' rifatto: " + detto.strip()[-300:]]
    if consegnato:
        ok, detto = corri("consegna.py", str(d.dir), "--uscita", str(uscita))
        if not ok:
            if not segna_la_consegna(d) and cambiato:
                f.write_bytes(di_prima)
            return [f"la consegna non si e' scritta, e chi riceve ha ancora {'il testo e il certificato' if cambiato else 'il certificato'} di prima: la rifa' go.py avanti. " + detto.strip()[-300:]]
    return []


# ---------------------------------------------------------------- tornare indietro

# Un annullamento sta in due tempi. Prima la decisione, scritta tutta insieme: la riscrittura segnata annullata con il testo di prima e la sua mappa,
# e fra gli «annullamenti» che cosa si disfa e com'erano il testo e le voci. Poi cio' che ne viene, che rifatto due volte da' lo stesso: le
# voci riaperte, la verifica, il file del controllo e il messaggio. Finche' il messaggio non c'e' il comando rilanciato riprende da li', e quando c'e'
# lo ripete. Un documento chiuso lo riporta al controllo go.py, che guarda i due tempi: «quando», scritto con la decisione, e «finito», scritto con il
# messaggio. In mezzo le voci possono essere ancora chiuse, e un documento ripreso allora si richiude.

def approvate(d) -> list[dict]:
    """Cio' che la persona ha approvato e non ha ancora disfatto, nell'ordine: le riscritture, e le risposte in chat con le voci che hanno
    registrato. Una descrizione non approva niente; una modifica fatta a mano nel file non l'ha approvata qui, e si disfa con il suo numero."""
    import controllo as C
    disfatte = {x.get("risposta") for x in leggi_file(d.raw, d.suf).get("annullamenti", [])}
    out = [{"quando": str(r.get("quando") or ""), "numero": r.get("n", 0)} for r in valide(d.raw, d.suf) if r.get("chi") != A_MANO]
    messaggi: dict[str, dict] = {}
    for x in C.traccia_dei_messaggi(d):
        if x.get("impronta"):
            messaggi[x["impronta"]] = x
            continue
        m, quale = messaggi.get(x.get("risposta_a")) or {}, f"{x.get('risposta_a') or ''} {x.get('quando')}".strip()
        # una traccia di prima non dice le voci registrate: un «sì» intero le registra tutte, salvo a una correzione della rilettura, che e' una riscrittura
        voci = x.get("registrate", m.get("voci", []) if C.e_ok(x.get("testo") or "") and not m.get("rilettura") else [])
        if voci and quale not in disfatte:
            out.append({"quando": str(x.get("quando") or ""), "risposta": quale, "voci": voci, "chi": x.get("chi") or ""})
    return sorted(out, key=lambda x: (x["quando"], x.get("numero", 0)))


def righe_delle_voci(d) -> dict[str, dict]:
    """Le righe del registro, del campione e della tabella dei simboli, con il codice che la loro voce ha nel controllo."""
    import controllo as C
    out = {f"p:{r['id']}": r for r in C.registro_del(d.f("registro")).righe}
    out |= {f"c:{r['id']}": r for r in (C.leggi_csv(d.f("campione"))[1] if d.f("campione").exists() else ())}
    return out | {f"s:{C.chiave_simbolo(r)}": r for r in (C.leggi_csv(d.simboli)[1] if d.simboli.exists() else ())}


def detta(voce: str, r: dict) -> str:
    """Una voce del controllo, con le parole per nominarla alla persona."""
    if voce.startswith("s:"):
        return f"il carattere «{r.get('carattere') or r['codice']}» del PDF"
    return f"pagina {r['pagina']}: " + (a_parole(r) if voce.startswith("p:") else f"una voce del campione, «{(r.get('nel_md') or '')[:80]}»")


def che_aspettano(d) -> tuple[dict[str, str], dict[str, str]]:
    """Le voci che aspettano la persona, con le parole per dirglielo; e dei punti il posto nella pagina, che non cambia quando cambia il codice."""
    import controllo as C
    import rilettura

    def aspetta(v: str, r: dict) -> bool:
        if v.startswith("s:"):
            return (d.nome or "-") not in C.sezioni_della_riga(r, "confermata_in") | C.sezioni_della_riga(r, "rifiutata_in")
        # una risposta appena passata nel registro ha gia' l'esito, e lo stato lo cambia la verifica
        return not (r.get("esito") or "").strip() and (v.startswith("c:") or (r.get("stato") or "aperto") == "aperto")
    righe = {v: r for v, r in righe_delle_voci(d).items() if aspetta(v, r)}
    return ({v: detta(v, r) for v, r in righe.items()}
            | {p["codice"]: f"pagina {p['pagina']}: una correzione scritta rileggendo il testo" for p in rilettura.leggi(d.raw, d.suf)["proposte"]
               if p["stato"] == "da chiedere"},
            {v: json.dumps(nel_posto(r, C.segno_scritto(d, r)), ensure_ascii=False) for v, r in righe.items() if v.startswith("p:")})


def riscrittura(d, numero: int | None) -> dict | None:
    return next((r for r in leggi_file(d.raw, d.suf).get("riscritture", []) if numero is not None and r.get("n") == numero), None)


def del_punto(v: str) -> str:
    """Una correzione proposta, r:<punto>:<impronta>, e' del suo punto."""
    return f"p:{v.split(':')[1]}" if v.startswith("r:") else v


def chiusi_da(d, r: dict) -> list[str]:
    """I punti che la riscrittura r ha chiuso nel registro, e che lo sono ancora: quelli il cui commento la nomina, o, se e' di prima, con il suo
    nome e il suo giorno."""
    import controllo as C
    firma, nome = (r.get("chi"), str(r.get("quando") or "")[:10]), f"riscrittura {r['n']},"
    return [x["id"] for x in C.registro_del(d.f("registro")).righe if x["id"] in (r.get("tenuti") or {}) and x["id"] not in (r.get("gia_chiusi") or [])
            and (x.get("esito") or "").strip() == "ok" and (nome in (x.get("commento") or "") or ", riscrittura " not in (x.get("commento") or "")
                                                           and (x.get("chi"), (x.get("quando") or "")[:10]) == firma)]


def riapri(d, a: dict) -> None:
    """Le voci che l'annullamento a riapre tornano senza risposta, dovunque la risposta sia arrivata: nel registro, con la traccia di chi e'
    tornato indietro e quando, nel campione, nella tabella dei simboli e nella rilettura. Quelle gia' riaperte restano come sono. L'errore di un file
    che non si lascia scrivere passa a chi chiama."""
    import controllo as C
    import rilettura
    r = riscrittura(d, a.get("numero"))
    voci = r.get("voci", []) if r else a["voci"]
    R = persona.Registro(d.f("registro"))
    suoi = chiusi_da(d, r) if r else dict.fromkeys(del_punto(v)[2:] for v in voci if v[:2] in ("p:", "r:"))
    for pid in suoi:
        if R.riga(pid) and (R.riga(pid).get("esito") or "").strip():
            R.annulla(pid, a["chi"], "la persona e' tornata indietro", a["quando"][:10])
    insieme, qui = {}, d.nome or "-"
    if d.f("campione").exists():
        campi, righe = C.leggi_csv(d.f("campione"))
        for x in righe:
            if f"c:{x['id']}" in voci and (x.get("esito") or "").strip():
                # la risposta di prima resta nel commento, nella forma che chi giudica di nuovo supera
                x.update(chi="", quando="", commento=f"{persona.DA_RICHIEDERE}la persona e' tornata indietro; risposta di prima: {x.get('commento') or x['esito']}")
                x["esito"] = ""
            elif r and x.get("commento") == f"riscritta con la persona, riscrittura {r['n']}":
                x.update(esito="", chi="", quando="", commento="")
        insieme[d.f("campione")] = in_csv(campi, righe)
    if d.simboli.exists() and any(v.startswith("s:") for v in voci):
        campi, righe = C.leggi_csv(d.simboli)
        for x in righe:
            if f"s:{C.chiave_simbolo(x)}" in voci:
                for campo in ("confermata_in", "rifiutata_in"):
                    x[campo] = json.dumps(sorted(C.sezioni_della_riga(x, campo) - {qui}), ensure_ascii=False)
                if x["confermata_in"] == "[]":
                    x.update(conferma="", chi="")
        insieme[d.simboli] = in_csv(campi, righe)
    if r:
        blocchi, elementi = rilettura.paragrafi_e_mappa(d.raw, d.suf, d.md)
        insieme |= rilettura.dopo_l_annullamento(d, r, blocchi_di(a["da_finire"]["testo"]), a["da_finire"]["elementi"], blocchi, elementi)
    scrivi_insieme(insieme)


def di_chi_e_quando(d, cosa: dict, r: dict | None, chi: str) -> tuple[str, bool]:
    """La cosa che si disfa, a parole: che cos'e', di chi se non e' di chi torna indietro, quando, e se in un controllo gia' finito. E se prima di
    disfarla lo si chiede alla persona: e' di un altro, o quel controllo e' finito."""
    import controllo as C
    a_mano, quante = r is not None and r.get("chi") == A_MANO, len(cosa.get("voci", []))
    di = "" if a_mano else r.get("chi") or "" if r else cosa.get("chi") or ""
    if not r and not di:   # una traccia di prima non dice il nome, e lo porta la riga che la risposta ha chiuso
        righe = righe_delle_voci(d)
        di = next((x for v in cosa["voci"] if (x := (righe.get(del_punto(v)) or {}).get("chi"))), "")
    altri = di if di and " ".join(di.split()).casefold() != " ".join(chi.split()).casefold() else ""
    finito = cosa["quando"] < C.fine_del_controllo(d)
    if a_mano:
        che = "la modifica fatta a mano nel file"
    elif r and r.get("cambi"):
        che = "la correzione del testo" + (f" approvata da {altri}" if altri else "")
    elif r:
        che = "il «sì»" + (f" di {altri}" if altri else "") + " che lasciava il testo com'era"
    else:
        che = (f"la risposta di {altri}" if altri else "la tua risposta") + (f" a {quante} voci" if quante > 1 else "")
    return f"{che}, del {cosa['quando'][:10]} alle {cosa['quando'][11:16]}" + (", in un controllo già finito" if finito else ""), bool(altri) or finito


def finisci_l_annullamento(d, a: dict, avvisi: list[str]) -> dict:
    """Cio' che viene dopo la decisione a: le voci riaperte, la verifica, il file del controllo e la risposta, che resta scritta con lei. Se qualcosa
    non riesce lo dice, e il comando rilanciato riprende da qui."""
    r = riscrittura(d, a.get("numero"))
    try:
        riapri(d, a)
        guasti = rifai_verifica_e_controllo(d)
    except (persona.FuoriForma, persona.NonSiAnnulla, persona.Perdita, OSError) as e:
        guasti = [f"{type(e).__name__}: {e}"]
    if guasti:
        return {"annullata": None, "perche": "; ".join(guasti) + ". Il ritorno indietro e' cominciato, e lo stesso comando rilanciato lo finisce"}
    era, cambi = a["da_finire"], cambi_fra(blocchi_di(a["da_finire"]["testo"]), blocchi_di(testo_del_md(d)))
    aspettano, posti = che_aspettano(d)
    # una voce che era gia' aperta puo' avere un codice nuovo, perche' le parole vicine sono cambiate
    riaperte = {v: x for v, x in aspettano.items() if v not in era["aspettavano"] and posti.get(v, v) not in era["posti"]}
    out = [f"Ho annullato {a['che']}. "
           + ("Nel .md c'è di nuovo il testo che qui sotto sta dopo «Dopo»." if cambi else "Il testo del .md non cambia."), "",
           *prima_e_dopo(cambi, era["elementi"])]
    if riaperte:
        out += ["Torna aperta una voce, e te la richiedo:" if len(riaperte) == 1 else f"Tornano aperte {len(riaperte)} voci, e te le richiedo:", "",
                *(f"- {x}" for x in riaperte.values())]
    # la copia da correggere e' nata dal testo di prima
    da_parte = metti_da_parte(d) if cambi else None
    if cambi and r:
        import refusi
        fatte = valide(d.raw, d.suf)
        si_perdono = refusi.che_si_perdono([*fatte, r], era["testo"], fatte, testo_del_md(d))
        avvisi = avvisi + ([NON_SI_RITROVA + "; ".join(si_perdono)] if si_perdono else [])
    avvisi = avvisi + rifai_il_certificato(d, corretto=True)
    a["esito"] = {"annullata": r["n"] if r else a["voci"], "impronta": a["impronta"], "paragrafi": len(cambi), "messaggio": "\n".join(out).strip(),
                  "riaperte": sorted(riaperte), "avvisi": avvisi, **({"copia_di_prima": da_parte} if da_parte else {})}
    a["finito"] = adesso()
    dati = leggi_file(d.raw, d.suf)
    dati["annullamenti"][-1] = {k: x for k, x in a.items() if k != "da_finire"}
    _scrivi_file(d.raw, d.suf, dati)
    return a["esito"]


def annulla(d, chi: str, numero: int | None = None, impronta: str | None = None, conferma: str | None = None) -> dict:
    """Torna a prima dell'ultima cosa che la persona ha approvato, o della riscrittura con quel numero, e lo dice a parole: che cosa si e'
    disfatto, com'e' il testo adesso, e quali voci tornano aperte. Se dall'ultimo annullamento la persona non ha approvato altro e' lo stesso comando
    rilanciato, e lo finisce o ne ripete la risposta: con la sua impronta va ancora piu' indietro. Cio' che ha approvato un'altra persona, o che sta in un
    controllo gia' finito, prima lo dice, e lo disfa con la conferma: il codice vale per quella cosa sola."""
    import rilettura
    riallinea(d.dir, d.raw, d.suf, d.md.name)
    dati, cose = leggi_file(d.raw, d.suf), approvate(d)
    fatti = dati.setdefault("annullamenti", [])
    ultimo = fatti[-1] if fatti else {}
    if ultimo and impronta != ultimo["impronta"] and (numero == ultimo.get("numero") if numero is not None else
                                                      all(x["quando"] <= ultimo["quando"] for x in cose)):
        esito = ultimo.get("esito") or finisci_l_annullamento(d, ultimo, [])
        return dict(esito, gia_annullata="da questo annullamento la persona non ha approvato altro, e non se ne fa un altro: se vuole tornare ancora piu' "
                                         f"indietro si rilancia con --impronta {ultimo['impronta']}") if esito["annullata"] is not None else esito
    try:
        for f in (d.md, *(d.raw / f"{x}{d.suf}.json" for x in ("mappa", "riscritture")), testo_noto(d.raw, d.suf), rilettura.file_del(d.raw, d.suf),
                  d.f("registro"), d.f("campione"), d.simboli, d.file):
            if f.exists():
                si_lascia_sostituire(f)
    except OSError as e:
        return {"annullata": None, "perche": non_si_scrive(e)}
    # le risposte che stanno ancora solo nel file del controllo passano nel registro, e da li' si tolgono con la loro traccia
    avvisi = porta_le_risposte(d, chi)
    if avvisi and avvisi[0].startswith(NON_PASSATE):
        return {"annullata": None, "perche": avvisi[0]}
    aspettavano, posti = che_aspettano(d)
    if numero is not None:
        cose = [{"quando": str(r.get("quando") or ""), "numero": numero} for r in valide(d.raw, d.suf) if r.get("n") == numero]
    for x in cose:
        if "voci" in x:   # una voce riaperta per un'altra via non e' piu' chiusa da quella risposta
            x["voci"] = [v for v in x["voci"] if del_punto(v) not in aspettavano]
    cosa = next((x for x in reversed(cose) if x.get("voci", True)), None)
    if not cosa:
        return {"annullata": None, "perche": f"non c'e' una riscrittura {numero} che valga ancora" if numero is not None else
                                             "la persona non ha ancora approvato niente, o tutto e' gia' stato annullato"}
    dati = leggi_file(d.raw, d.suf)
    r = next((x for x in dati.get("riscritture", []) if "numero" in cosa and x.get("n") == cosa["numero"]), None)
    mappa = json.loads((d.raw / f"mappa{d.suf}.json").read_text(encoding="utf-8"))
    quando, blocchi, elementi = adesso(), blocchi_di(testo_del_md(d)), list(mappa["elementi"])
    if r:
        perso = rimetti(blocchi, elementi, r["cambi"])
        if perso is not None:
            # i paragrafi cambiati ancora dopo di lei il programma non li sceglie
            return {"annullata": None, "perche": f"i paragrafi della riscrittura {r['n']} sono cambiati ancora dopo di lei: il "
                                                 f"testo di prima si rimette nella copia e si mostra",
                    "testo_di_prima": perso["prima"], "testo_di_dopo": perso["dopo"]}
    che, da_confermare = di_chi_e_quando(d, cosa, r, chi)
    codice = impronta_di(json.dumps(cosa, ensure_ascii=False))[:12]
    if da_confermare and conferma != codice:
        cambi, righe = cambi_fra(blocchi_di(testo_del_md(d)), blocchi), righe_delle_voci(d)
        voci = [] if cambi else [f"- {detta(v, righe[v])}" for v in dict.fromkeys(map(del_punto, (r or cosa).get("voci", []))) if v in righe]
        return {"annullata": None, "conferma": codice, "perche": "l'ha approvata un'altra persona, o in un controllo gia' finito, e non e' disfatta: si incolla "
                                                                f"il messaggio, e al «sì» della persona si rilancia lo stesso comando con --conferma {codice}",
                "messaggio": "\n".join([f"Annullo {che}? Rispondi «sì» o «no»." + (" Nel .md tornerebbe il testo che qui sotto sta dopo «Dopo»." if cambi else ""), "",
                                        *prima_e_dopo(cambi, mappa["elementi"]), *voci]).strip()}
    a = {"impronta": impronta_di(f"{quando} {json.dumps(cosa, ensure_ascii=False)}")[:12], "chi": chi, "quando": quando, "che": che,
         **{k: cosa[k] for k in ("numero", "risposta", "voci") if k in cosa},
         "da_finire": {"testo": testo_del_md(d), "elementi": mappa["elementi"], "aspettavano": sorted(aspettavano), "posti": sorted(posti.values())}}
    dati["annullamenti"] = [*({k: x for k, x in y.items() if k != "da_finire"} for y in fatti), a]
    if r:
        r["annullata"] = {"chi": chi, "quando": quando}
    insieme = _riscritture(d.raw, d.suf, dati)
    if r and r["cambi"]:
        insieme = testo_e_mappa(d.md, d.raw / f"mappa{d.suf}.json", testo_noto(d.raw, d.suf), blocchi, elementi, mappa, insieme)
    try:
        scrivi_insieme(insieme)
    except OSError as e:
        return {"annullata": None, "perche": non_si_scrive(e)}
    return finisci_l_annullamento(d, a, avvisi)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("azione", choices=["apri", "mostra", "registra", "annulla", "refuso"])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--nome")
    ap.add_argument("--voci", default="", help="per mostra: i codici delle voci di cui si parla, separati da una virgola")
    ap.add_argument("--pagina", type=int, help="per apri: il numero di una pagina del PDF, di cui dare anche l'immagine")
    ap.add_argument("--refuso", type=Path, help="per mostra e refuso: il file con le parole che dicono perche' la pagina porta un refuso dell'autore, e quale passo del "
                                                "documento lo smentisce")
    ap.add_argument("--non-refuso", action="store_true", help="per mostra: la persona dice che cio' che i lettori chiamano un refuso dell'autore non lo e', e non si dichiara")
    ap.add_argument("--togli", action="store_true", help="per refuso, con --numero: il refuso approvato con quella riscrittura che nel testo non si ritrova piu' esce dalle cose da guardare")
    ap.add_argument("--chi", help="per registra, annulla e refuso: il nome della persona")
    ap.add_argument("--impronta", help="per registra e refuso: l'impronta del messaggio a cui la persona ha detto «sì»; per annulla: quella dell'ultimo "
                                       "annullamento, per tornare ancora piu' indietro")
    ap.add_argument("--conferma", help="per annulla: il codice che ha risposto per una cosa approvata da un'altra persona, o in un controllo gia' finito, dopo "
                                       "il «sì» della persona")
    ap.add_argument("--numero", type=int, help="per annulla: il numero della riscrittura; senza, l'ultima cosa che la persona ha approvato. Per refuso: quello della "
                                               "correzione da dichiarare; senza, l'elenco di quelle che lo possono essere")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import controllo as C
    d = C.Doc(a.pdf.resolve(), a.nome)
    if not d.md.is_file() or not (d.raw / f"mappa{d.suf}.json").is_file():
        sys.exit(f"RISCRIVI - non c'e' il .md con la sua mappa: {d.md}. Un libro vuole --nome <sezione>")
    if a.azione in ("registra", "annulla") and not (a.chi or "").strip():
        sys.exit("RISCRIVI - serve --chi: il nome della persona che ha detto «sì»")
    if a.azione == "registra" and not a.impronta:
        sys.exit("RISCRIVI - serve --impronta: quella del messaggio a cui la persona ha detto «sì»")
    if a.azione == "refuso" and a.impronta and not (a.chi or "").strip():
        sys.exit("RISCRIVI - serve --chi: il nome della persona che ha detto «sì»")
    try:
        perche = " ".join(a.refuso.read_text(encoding="utf-8-sig").split()) if a.refuso else ""
        if a.refuso and a.azione not in ("mostra", "refuso"):
            sys.exit("RISCRIVI - --refuso vale per mostra e per refuso: una correzione si dice un refuso quando si mostra, e il «sì» va a quel messaggio")
        if a.non_refuso and (a.refuso or a.azione != "mostra") or a.togli and (a.refuso or a.azione != "refuso"):
            sys.exit("RISCRIVI - --non-refuso vale per mostra, e --togli per refuso: tutti e due senza --refuso, che dice il contrario")
        if a.refuso and not perche:
            sys.exit(f"RISCRIVI - il file di --refuso e' vuoto: {a.refuso}. Vi si scrive che cosa stampa la pagina, e che cosa lo smentisce")
        if a.azione == "apri":
            esito = apri(d) | (la_pagina(d, a.pagina) if a.pagina is not None else {})
        elif a.azione == "mostra":
            esito = mostra(d, [v.strip() for v in a.voci.split(",") if v.strip()], perche or None, a.non_refuso)
        elif a.azione == "refuso" and a.togli:
            esito = togli_da_guardare(d, a.numero, (a.chi or "").strip(), a.impronta or "")
        elif a.azione == "refuso":
            esito = dichiara_refuso(d, a.numero, perche, (a.chi or "").strip(), a.impronta or "")
        elif a.azione == "registra":
            esito = registra(d, a.chi.strip(), a.impronta)
        else:
            esito = annulla(d, a.chi.strip(), a.numero, a.impronta, a.conferma)
    except (ValueError, OSError) as e:
        sys.exit(f"RISCRIVI - {type(e).__name__}: {e}")
    print(json.dumps(esito, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""go.py - la coda: da un PDF messo nella porta alla pagina del controllo, senza la persona.

Perche' esiste. I passi che portano un PDF al controllo della persona sono programmi separati, e l'ordine
fra loro e' una regola: i giudici dopo la verifica, niente applicato se una prova e' unanime e sbagliata,
la copia prima di scrivere. Una regola che sta nella testa di chi lancia i programmi si puo' saltare; qui
sta in un programma solo, che ogni volta guarda che cosa c'e' sul disco, fa tutti i passi che puo', e dove
gli serve chi lo ha lanciato lo dice in una riga. Due cose sole non le puo' fare un programma: far leggere
i ritagli ai tre giudici, e pubblicare la pagina del controllo. Le fa la sessione di Claude Code che lo
lancia, e nient'altro: non sceglie mai quale passo viene dopo.

Uso (con il Python dell'ambiente MinerU, in background):
    go.py avanti [--rinomina [--nomi-confermati]] [--solo <cartella>] [--riprova]
        lavora la coda finche' puo', poi esce dicendo che cosa serve. Rilanciato, riprende dal disco.
        Senza --rinomina un PDF sciolto prende il suo nome d'arrivo, ripulito dei caratteri che rompono
        un percorso o un collegamento; con --rinomina il nome cognome-anno-titolo, dal DOI che il PDF
        porta e da Crossref: la prima volta stampa l'elenco dei nomi e si ferma, e parte quando lo si
        rilancia con --nomi-confermati. Il nome si da' prima che la cartella del documento nasca.
        --solo prende in coda una cartella documento che c'e' gia'. --riprova ritenta i documenti fermi
        per un errore.
    go.py nome "<file.pdf>" <nome>         cambia un nome dell'elenco, prima della conferma
    go.py pubblicata <cartella> <indirizzo> [--nome <sezione>]
        registra dove la sessione ha pubblicato la pagina del controllo di un documento
    go.py risposte <cartella> --file <risposte.json> --chi "<nome>" [--nome <sezione>]
        porta nel registro e nel testo le risposte che la persona ha dato nella pagina; se resta
        qualcosa scrive la pagina nuova, altrimenti il certificato
    go.py stato                            dove sta ogni documento della coda, senza far partire niente; e i
        documenti della cartella di lavoro che la coda non ha preso, con lo stato della loro verifica
    go.py permessi                         scrive nella cartella di VerbatiMD, in .claude/settings.local.json, le
        regole con cui la sessione di Claude Code lancia senza chiedere i programmi che lancia lei - questo,
        controllo.py e candidati.py -, per il Python che esegue il comando. Si lancia una volta per postazione, e
        di nuovo se il Python o la cartella cambiano. Le regole di prima e le altre voci del file restano. Si
        ferma senza scrivere se il percorso del Python o dei programmi porta uno spazio: un comando cosi' vuole
        le virgolette, e una regola non lo riconosce
    --ingresso <cartella> e --uscita <cartella> servono alle prove e a un giro una volta sola: la porta e
        la consegna di ogni giorno si dichiarano nei luoghi. Il rilancio che la coda stampa le riporta,
        perche' un giro di prova che le perdesse consegnerebbe nella cartella dei luoghi. Per la stessa
        ragione go.py avanti le tiene in _controllo/go-lancio.json finche' un altro go.py avanti non ne
        da' altre, o nessuna: go.py risposte e go.py stato lanciati senza prendono quelle, e cosi' il
        rilancio che stampa controllo.py.

La porta. I PDF da convertire si mettono nella porta, la cartella che i luoghi chiamano INGRESSO: di
ognuno la coda prende una copia, e l'originale resta nella porta, perche' chi lo ha messo li' non se lo
veda sparire. Di che cosa ha gia' preso la coda tiene il conto in _controllo/go-ingresso.json, per
l'impronta dei byte e non per il nome: cosi' un PDF che resta nella porta non rientra in coda a ogni
giro, e uno rimesso con un altro nome non entra due volte. Un PDF lasciato sciolto nella cartella dei
documenti entra ancora in coda come prima, e li' viene spostato nella sua cartella, non copiato.

La coda. Ci sta un documento che la coda ha messo in cartella, o che --solo ha nominato: lo dice il file
_raw/go.json della sua cartella. Gli altri documenti della cartella di lavoro non si toccano. Di ogni
documento, e di ogni sezione di un libro, _raw/go[-sezione].json tiene i passi fatti: lo stato sta sul
disco e non in chi lancia, e una sessione nuova riprende rilanciando lo stesso comando. Un percorso che uno
stato porta vale solo dentro la cartella dei documenti di questo lancio: una copia del lavoro porta con se' gli
stati, e un percorso dell'originale farebbe leggere e scrivere la copia nell'originale.

I passi di un documento, nell'ordine:
    lettura del PDF e seconda lettura (la scheda grafica: un passo alla volta, un documento via l'altro)
    il DOI e il testo dell'editore, che e' una prova in piu' e non ferma niente se manca
    verifica
    giudici: i ritagli e le prove con gli errori inseriti; qui serve la sessione, e intanto la scheda
        grafica passa al documento dopo
    le letture dei giudici: se una prova e' unanime e sbagliata non si applica niente e tutto va alla
        persona; altrimenti la copia, i verdetti unanimi nel registro, le correzioni nel testo
    il controllo della persona: il file, e la pagina; qui serve la sessione, che la pubblica
    le formule: dopo le risposte della persona, cio' che ha scritto o descritto sulla formula di un punto aperto
        va all'agent che la riscrive in LaTeX (formule.py); qui serve la sessione, e la formula riscritta torna
        alla persona come una proposta, nella pagina dopo. La pagina e la consegna nascono allora al rilancio
        della coda, non subito dopo le risposte
    la consegna in _OUT: il testo, il PDF, le figure che il testo mostra e il certificato (consegna.py),
        a pagina pronta e a ogni giro di risposte, anche con i punti aperti; finche' il documento non e'
        verificato la consegna porta accanto al testo NON-VERIFICATO.md, e la riga che la annuncia lo dice
    le correzioni libere: una che la persona conferma, o ritira, con controllo.py correggi quando il documento ha
        gia' la sua pagina, o e' chiuso, sta nel registro e non nel testo; il lancio dopo la vede, rilancia
        verifica.py --aggiorna, che la porta nel .md, e poi il certificato o la pagina, e la consegna. Una pagina
        che aspetta la persona non si tocca: le sue risposte fanno lo stesso. Per un documento che aspetta i
        giudici o le formule, il lancio che arriva alla pagina rigenera il testo prima di scriverla. Lo stesso per
        una voce del campione che la persona cambia in «ok» con controllo.py correggi --codice c:<id>: lo stato la
        conta ancora fra gli errori finche' verifica.py non gira, e il lancio dopo lo riscrive

Che cosa stampa. Poche righe, perche' chi lancia non debba leggere altro:
    <documento>: <che cosa e' successo>
    SERVE giudici - ...     i file da dare ai giudici, uno per sub-agent
    SERVE pagina - ...      la pagina da pubblicare, e la riga da dire alla persona
    SERVE formule - ...     il file da dare all'agent che riscrive le formule, uno per sub-agent
    SERVE nomi - ...        l'elenco dei nomi da far confermare
    ERRORE - ...            un documento fermo: gli altri vanno avanti
    AVVISO - ...            qualcosa che chi lancia deve sapere, e che non ha fermato nessun documento:
                            un PDF che resta nella porta, una figura che manca, una consegna che non si
                            scrive. Quale delle due righe sia dice chi si e' fermato, e non una coda.
    POI - ...               che cosa lanciare quando cio' che SERVE e' fatto
    FINITO PER ORA - ...    la coda aspetta solo la persona
Il resto - i comandi lanciati e la loro uscita - sta in _controllo/go-<data>.log.
"""
import argparse
import collections
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from luoghi import COPIE, INGRESSO, LAVORO, USCITA  # noqa: E402
import consegna  # noqa: E402
import formule as formule_py  # noqa: E402
import notte  # noqa: E402
import persona  # noqa: E402

# quante immagini legge un giudice in un lotto: i lotti si contano da soli
PER_GIUDICE = 120
# dopo quanti minuti dalla richiesta le letture che mancano si chiedono di nuovo, e quante volte
ATTESA_GIUDICI = 40
SOLLECITI = 2
# l'agent delle formule riscrive il suo file mentre lavora: un file fermo da questi secondi e' finito anche se
# gli manca una risposta, e quella risposta resta alla persona
QUIETE = 180
# la riga con cui un giudice dice di aver finito, in fondo al suo file: un file a cui manca una risposta vale
# solo con lei. giudici.py la chiede nelle istruzioni; tutti e due la riconoscono con persona.riga_della_fine
FINE_LETTURE = persona.FINE_LETTURE
# ogni quanti secondi si riguarda il disco quando si aspettano solo le letture
PAUSA = 5.0
NOMI = "go-nomi.json"
INGRESSO_PRESI = "go-ingresso.json"
LANCIO = "go-lancio.json"
NOME_VALIDO = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def riga_di_avviso(a: str) -> str:
    """La riga di cio' che non ha fermato nessun documento, ma che la persona deve sapere. Ha un tipo suo,
    AVVISO, distinto da ERRORE, che per la sessione vuol dire un documento fermo: con lo stesso tipo la persona
    sentirebbe che un documento si e' fermato ogni volta che una figura manca."""
    return f"AVVISO - {a}"


def righe_dei_guai(g: "Giro") -> list[str]:
    """Le righe da dire alla persona: prima cio' per cui un documento e' fermo e aspetta lei, poi cio' che
    non ha fermato niente, ciascuna con il suo tipo."""
    return [f"ERRORE - {a}" for a in g.problemi] + [riga_di_avviso(a) for a in g.avvisi]


def comando(lavoro: Path, ingresso: Path | None = None, uscita: Path | None = None) -> str:
    """Come si rilancia questo programma, per intero: chi legge una riga SERVE o POI la esegue com'e', con lo
    stesso Python e sulla stessa cartella dei documenti, senza doverli sapere."""
    c = f'"{sys.executable}" -I -B "{Path(__file__).resolve()}"'
    return c + "".join(opzioni_del_lancio(lavoro, ingresso, uscita))


def opzioni_del_lancio(lavoro: Path, ingresso: Path | None = None, uscita: Path | None = None) -> list[str]:
    """Le opzioni che un rilancio deve riportare: quelle che differiscono dai luoghi. Senza di loro un
    giro di prova consegnerebbe nella cartella dei luoghi al primo rilancio, fuori dalle cartelle della
    prova, e chi legge la riga POI non avrebbe modo di saperlo."""
    opzioni = []
    if lavoro.resolve() != Path(LAVORO).resolve():
        opzioni.append(f' --lavoro "{lavoro}"')
    if ingresso is not None and Path(ingresso).resolve() != Path(INGRESSO).resolve():
        opzioni.append(f' --ingresso "{Path(ingresso).resolve()}"')
    if uscita is not None and Path(uscita).resolve() != Path(USCITA).resolve():
        opzioni.append(f' --uscita "{Path(uscita).resolve()}"')
    return opzioni


def segna_il_lancio(g: "Giro") -> None:
    """Tiene in _controllo la porta e la consegna di questo lancio della coda, quando non sono quelle dei luoghi, con
    la cartella dei documenti per cui valgono; quando sono quelle dei luoghi toglie il file. Le rilegge chi stampa un
    rilancio della coda senza averle ricevute: controllo.py, che non le ha fra le sue opzioni, e go.py stato lanciato
    senza."""
    f = g.controllo / LANCIO
    diverse = {}
    if g.ingresso != Path(INGRESSO).resolve():
        diverse["ingresso"] = str(g.ingresso)
    if g.uscita != Path(USCITA).resolve():
        diverse["uscita"] = str(g.uscita)
    if diverse:
        scrivi_json(f, {"lavoro": str(g.lavoro.resolve()), **diverse})
    else:
        f.unlink(missing_ok=True)


def del_lancio(lavoro: Path, ingresso: Path | None = None, uscita: Path | None = None) -> tuple[Path | None, Path | None]:
    """La porta e la consegna con cui si stampa un rilancio della coda: quelle di questo lancio, e dove non ne ha
    quelle che l'ultimo lancio della coda ha tenuto per questa cartella dei documenti (segna_il_lancio). Cio' che il
    file porta per un'altra cartella non vale: una copia del lavoro porta con se' il file dell'originale."""
    try:
        dati = json.loads((lavoro / "_controllo" / LANCIO).read_text(encoding="utf-8"))
        if not isinstance(dati, dict) or Path(str(dati.get("lavoro"))).resolve() != lavoro.resolve():
            dati = {}
    except (OSError, ValueError):
        dati = {}
    tenuta = {k: Path(v) for k, v in dati.items() if k in ("ingresso", "uscita") and isinstance(v, str) and v}
    return ingresso or tenuta.get("ingresso"), uscita or tenuta.get("uscita")


# i programmi che la sessione di Claude Code lancia lei, e gli strumenti della shell con cui li lancia
PROGRAMMI_DELLA_SESSIONE = ("go.py", "controllo.py", "candidati.py")
STRUMENTI_DELLA_SHELL = ("PowerShell", "Bash")


def regole_dei_permessi(python: str, cartella: Path, programmi: Path) -> list[str]:
    """Le regole che lasciano lanciare senza chiedere i programmi della sessione con questo Python e -I -B: per ogni
    strumento della shell e per ogni programma, il comando con il percorso del programma dalla cartella di VerbatiMD,
    come la sessione lo compone la prima volta, e con il percorso intero, come i programmi lo stampano, con le
    virgolette intorno al programma e senza. Una regola vale per il comando che comincia con le sue parole, scritte
    allo stesso modo, virgolette comprese: il Python sta senza virgolette, perche' in testa a un comando le
    virgolette chiedono un «&», e con il «&» nessuna regola lo riconosce."""
    try:
        da_qui = programmi.resolve().relative_to(cartella.resolve()).as_posix() + "/"
    except ValueError:
        da_qui = None
    regole = []
    for strumento in STRUMENTI_DELLA_SHELL:
        for nome in PROGRAMMI_DELLA_SESSIONE:
            if da_qui:
                regole.append(f"{strumento}({python} -I -B {da_qui}{nome}:*)")
            regole.append(f"{strumento}({python} -I -B {programmi / nome}:*)")
            regole.append(f'{strumento}({python} -I -B "{programmi / nome}":*)')
    return regole


def permessi(cartella: Path | None = None, python: str | None = None, programmi: Path | None = None) -> int:
    """Scrive le regole di regole_dei_permessi in .claude/settings.local.json della cartella di VerbatiMD, il file dei
    permessi che vale per una postazione sola: il percorso del Python e' di chi installa. Aggiunge le sole regole che
    mancano, e lascia com'e' ogni altra voce del file. Non scrive niente se un percorso porta uno spazio, o se il file
    c'e' e non e' quello che Claude Code scrive: riscriverlo toglierebbe permessi che una persona ha dato."""
    cartella, python, programmi = cartella or QUI.parent, python or sys.executable, programmi or QUI
    con_spazio = [x for x in (python, str(programmi)) if any(c.isspace() for c in x)]
    if con_spazio:
        print(f"PERMESSI - niente scritto: il percorso «{con_spazio[0]}» porta uno spazio. Un comando con uno spazio "
              "nel percorso vuole le virgolette, e una regola dei permessi non lo riconosce: la sessione chiedera' il "
              "permesso a ogni lancio. Per non sentirselo chiedere, il Python di MinerU e la cartella di VerbatiMD "
              "stanno in percorsi senza spazi.")
        return 1
    f = cartella / ".claude" / "settings.local.json"
    dati: dict = {}
    if f.exists():
        try:
            dati = json.loads(f.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            dati = None
            perche = f"non si legge ({type(e).__name__})"
        else:
            perche = "non ha la forma che Claude Code scrive"
        concessi = dati.get("permissions", {}) if isinstance(dati, dict) else None
        if not isinstance(concessi, dict) or not isinstance(concessi.get("allow", []), list):
            print(f"PERMESSI - niente scritto: {f} c'e' gia' e {perche}. Va sistemato o tolto a mano, e poi si "
                  "rilancia questo comando.")
            return 1
    regole = regole_dei_permessi(python, cartella, programmi)
    gia = dati.setdefault("permissions", {}).setdefault("allow", [])
    nuove = [r for r in regole if r not in gia]
    gia.extend(nuove)
    if nuove:
        scrivi_json(f, dati)
    print(f"PERMESSI - {len(nuove)} regole scritte in {f}, {len(regole) - len(nuove)} c'erano gia'. La sessione di "
          f"Claude Code aperta in {cartella} lancia senza chiedere i comandi che cominciano cosi', scritti senza «&» e "
          f"senza virgolette intorno al Python; intorno al programma le virgolette possono esserci o no:")
    for nome in PROGRAMMI_DELLA_SESSIONE:
        print(f'    {python} -I -B "{programmi / nome}"')
    print("Le regole valgono per le sessioni aperte dopo questo comando.")
    return 0


class Fermo(Exception):
    """Un passo non e' riuscito: il documento si ferma, e gli altri vanno avanti."""


def adesso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def scrivi_json(f: Path, dati) -> None:
    """Accanto e poi al suo posto, con la sostituzione che riprova: un file tenuto per un istante non ferma."""
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8")
    persona.sostituisci_file(tmp, f)


class Unita:
    """Un documento della coda, o una sezione di un libro, con il file dei suoi passi."""

    def __init__(self, pdf: Path, nome: str | None = None, pagine: str | None = None):
        self.pdf, self.nome, self.pagine = pdf, nome, pagine
        self.cart, self.raw = pdf.parent, pdf.parent / "_raw"
        self.suf = f"-{nome}" if nome else ""
        self.etichetta = self.cart.name + (f" / {nome}" if nome else "")
        self.f = self.raw / f"go{self.suf}.json"

    def arg(self) -> list[str]:
        return ["--nome", self.nome] if self.nome else []

    def md(self) -> Path:
        return self.cart / (f"{self.nome}.md" if self.nome else "testo.md")

    def _leggi(self) -> dict:
        if not self.f.exists():
            return {"passi": {}}
        try:
            d = json.loads(self.f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Fermo(f"_raw/{self.f.name} non si legge ({type(e).__name__})") from None
        if not isinstance(d, dict) or not isinstance(d.get("passi"), dict):
            raise Fermo(f"_raw/{self.f.name} non ha la forma dei passi della coda")
        return d

    def passi(self) -> dict:
        return self._leggi()["passi"]

    def segna(self, passo: str, **campi) -> None:
        d = self._leggi()
        d["passi"][passo] = dict(campi, quando=adesso())
        scrivi_json(self.f, d)

    def togli(self, passo: str) -> None:
        d = self._leggi()
        if d["passi"].pop(passo, None) is not None:
            scrivi_json(self.f, d)

    def manca_lettura(self) -> bool:
        return not (self.raw / f"mappa{self.suf}.json").exists() or not self.md().exists()

    def manca_seconda(self) -> bool:
        return not (self.raw / f"mineru-ocr{self.suf}" / "middle_json.json").exists()

    def stato(self) -> dict:
        try:
            return notte.stato(self.cart, self.nome)
        except Exception as e:  # noqa: BLE001 - uno stato rotto ferma il documento, non la coda
            raise Fermo(f"lo stato della verifica non si legge ({type(e).__name__})") from None

    def conti(self) -> str:
        return conti_dello_stato(self.stato())


def conti_dello_stato(s: dict) -> str:
    """Che cosa dice uno stato della verifica, in una riga per chi lancia."""
    if s.get("riga", "").startswith("verificato"):
        return "verificato"
    detto = f"{s.get('punti_aperti', '?')} punti aperti, {s.get('simboli_da_confermare', '?')} simboli da confermare"
    # un errore che la persona trova nel campione tiene il documento non verificato finche' la sua correzione non
    # e' nel .md: senza dirlo, un documento senza punti aperti resterebbe in coda senza una ragione. La verifica
    # conta gli errori corretti a parte, e quelli che restano sono tutti aperti
    c = s.get("campione") or {}
    errori = (c.get("errori") or 0) + (c.get("giudici_errori") or 0)
    if errori:
        detto += (f"; {errori} errori trovati nel campione e non ancora corretti nel .md: il documento non si "
                  f"dichiara verificato")
    return detto


def nel_lavoro(lavoro: Path, scritto: str) -> Path:
    """Il percorso che uno stato della coda porta, dentro la cartella dei documenti di questo lancio. Gli stati
    stanno nelle cartelle dei documenti, e chi copia il lavoro per una prova li copia con loro: un percorso
    dell'originale farebbe leggere le letture dell'originale e scrivere li' le decisioni. Un percorso che sta
    sotto la cartella di controllo di un altro lavoro si cerca nella cartella di controllo di questo, dove una
    copia intera lo porta; se li' non c'e', il documento si ferma e lo dice, e niente fuori dal lavoro si tocca."""
    lavoro = Path(lavoro).resolve()
    p = Path(scritto)
    if not p.is_absolute():
        return lavoro / p
    if p.resolve() == lavoro or lavoro in p.resolve().parents:
        return p
    parti = p.parts
    if "_controllo" in parti:
        k = len(parti) - 1 - parti[::-1].index("_controllo")
        qui = lavoro.joinpath(*parti[k:])
        if qui.exists():
            return qui
    raise Fermo(f"lo stato della coda porta `{scritto}`, che non sta nella cartella dei documenti `{lavoro}`: e' "
                f"lo stato di un altro lavoro, copiato con il documento, e non si usa per non toccare quel lavoro")


class Giro:
    """Cio' che un lancio tiene mentre lavora: dove scrive, e che cosa ha da chiedere a chi lo ha lanciato."""

    def __init__(self, lavoro: Path, registro, attesa: float = ATTESA_GIUDICI, pausa: float = PAUSA,
                 ingresso: Path | None = None, uscita: Path | None = None):
        self.lavoro, self.controllo, self.registro = lavoro, lavoro / "_controllo", registro
        # si risolvono: un percorso relativo passerebbe la guardia che confronta la porta con i documenti,
        # e i luoghi dichiarati sono assoluti per la stessa ragione
        self.ingresso = (Path(ingresso) if ingresso else Path(INGRESSO)).resolve()
        self.uscita = (Path(uscita) if uscita else Path(USCITA)).resolve()
        self.attesa, self.pausa = attesa, pausa
        self.serve: list[str] = []   # le richieste nuove di questo lancio
        self.sveglia = False         # c'e' qualcosa di nuovo da dire a chi ha lanciato: si esce a dirlo
        self.avvisi: list[str] = []      # cio' che non ferma nessun documento
        self.problemi: list[str] = []    # cio' per cui un documento non va avanti finche' la persona non interviene
        self.fermi: set[str] = set()  # i documenti fermati in questo lancio, anche se l'errore non si e' potuto scrivere
        self.da_consegnare: dict[Path, str] = {}  # i documenti da consegnare, uno per cartella: un libro ha piu' sezioni

    def di(self, u: Unita | None, testo: str) -> None:
        print((f"{u.etichetta}: " if u else "") + testo, flush=True)

    def corri(self, u: Unita, passo: str, script: str, *argomenti: str, grave: bool = True) -> tuple[bool, str]:
        ok, uscita = notte.esegui(script, *argomenti, registro=self.registro)
        if not ok and grave:
            ultime = " / ".join([x.strip() for x in uscita.strip().splitlines() if x.strip()][-2:])[-400:]
            raise Fermo(f"{passo}: {ultime or 'il programma si è fermato senza dire perché'}")
        return ok, uscita


# ---------------------------------------------------------------- i nomi, prima che la cartella nasca


def ripulito(stem: str) -> str:
    """Il nome d'arrivo senza i caratteri che rompono un percorso o un collegamento: restano lettere, cifre,
    punto, trattino e trattino basso; il resto diventa un trattino."""
    n = re.sub(r"[^\w.\-]+", "-", stem, flags=re.UNICODE)
    n = re.sub(r"-{2,}", "-", n).strip("-._ ")
    return n or "documento"


def libero(lavoro: Path, nome: str, presi: set[str]) -> str:
    """Il nome, o il nome con -b, -c... se una cartella o un altro PDF del giro lo hanno gia'. Si confronta
    senza le maiuscole: su un disco che non le distingue sarebbero la stessa cartella."""
    occupati = {p.name.casefold() for p in lavoro.iterdir()} | {x.casefold() for x in presi}
    if nome.casefold() not in occupati:
        return nome
    for lettera in "bcdefghijklmnopqrstuvwxyz":
        if f"{nome}-{lettera}".casefold() not in occupati:
            return f"{nome}-{lettera}"
    raise Fermo(f"non c'e' un nome libero per {nome}")


def scheda_dal_pdf(pdf: Path) -> tuple[dict, list[str], str | None]:
    """La scheda del documento da cio' che il PDF porta: il DOI, e da Crossref i dati bibliografici; con le
    note, e con il nome cognome-anno-titolo se Crossref ha dato i dati. Verso l'esterno esce il solo DOI. Un
    DOI i cui dati non sono di questo documento - il titolo di Crossref non si ritrova in prima pagina - non
    entra nella scheda: e' il DOI di un altro lavoro citato li'."""
    import nomi
    scheda = {"nome_originale": pdf.name, "doi": None}
    try:
        doi, testo = nomi.doi_nel_pdf(pdf)
    except Exception as e:  # noqa: BLE001 - un PDF che non si apre qui si dira' alla lettura
        return scheda, [f"il PDF non si apre ({type(e).__name__})"], None
    if not doi:
        return scheda, ["nessun DOI nel PDF"], None
    dati = nomi.crossref(doi)
    if not dati:
        scheda["doi"] = doi
        return scheda, ["Crossref non risponde"], None
    cognome, anno, titolo, parte = nomi.da_crossref(dati)
    if nomi.titolo_nel_testo(titolo, testo) < 0.8:
        return scheda, [f"il DOI {doi} in prima pagina e' di un altro lavoro: non usato"], None
    scheda["doi"], scheda["crossref"] = doi, parte
    return scheda, ["dati da Crossref"], nomi.nome_da(cognome, anno, titolo)


def proposta(pdf: Path) -> dict:
    """Il nome proposto per un PDF sciolto: cognome-anno-titolo se Crossref ha i dati, altrimenti quello
    d'arrivo ripulito."""
    scheda, note, nome = scheda_dal_pdf(pdf)
    if nome:
        return {"nome": nome, "da": "Crossref", "note": note, "scheda": scheda}
    return {"nome": ripulito(pdf.stem), "da": "nome d'arrivo", "note": note, "scheda": scheda}


def metti_in_cartella(lavoro: Path, pdf: Path, nome: str, scheda: dict, da: str) -> None:
    """La cartella del documento nasce con il suo nome, e il PDF ci entra con lo stesso nome. Si rinomina
    invece di copiare, cosi' un rifiuto non lascia un doppione."""
    cartella = lavoro / nome
    cartella.mkdir()
    try:
        pdf.rename(cartella / f"{nome}.pdf")
    except OSError:
        try:
            cartella.rmdir()
        except OSError:
            pass
        raise
    scrivi_json(cartella / "_raw" / "scheda.json", scheda)
    Unita(cartella / f"{nome}.pdf").segna("nome", nome=nome, da=da, nome_originale=pdf.name)


def sciolti(lavoro: Path) -> list[Path]:
    return sorted(p for p in lavoro.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")


# ---------------------------------------------------------------- la porta: i PDF da convertire


def impronta_dei_byte(f: Path) -> str:
    """L'impronta dei byte, letta a pezzi: un PDF pesa anche decine di MB, e non si tiene tutto in memoria."""
    h = hashlib.sha256()
    with open(f, "rb") as apri:
        for pezzo in iter(lambda: apri.read(1 << 20), b""):
            h.update(pezzo)
    return h.hexdigest()


def presi_dalla_porta(g: Giro) -> dict:
    """Che cosa la coda ha gia' preso dalla porta, per impronta dei byte. Un conto illeggibile vale come vuoto:
    un PDF ripreso due volte si vede e si corregge, uno perso no."""
    f = g.controllo / INGRESSO_PRESI
    if not f.exists():
        return {}
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def libero_fra_i_file(lavoro: Path, nome: str) -> str:
    """Un nome di file che fra i documenti non c'e' ancora: lo stesso, con -2, -3 prima dell'estensione."""
    if not (lavoro / nome).exists():
        return nome
    stem, suffisso = Path(nome).stem, Path(nome).suffix
    for n in range(2, 1000):
        if not (lavoro / f"{stem}-{n}{suffisso}").exists():
            return f"{stem}-{n}{suffisso}"
    raise Fermo(f"fra i documenti ci sono gia' mille file che si chiamano come {nome}")


def porta(g: Giro) -> None:
    """Di ogni PDF della porta che non e' ancora entrato in coda mette una copia fra i documenti, e lascia
    l'originale dov'e': il PDF di partenza non si sposta. Il conto si tiene per l'impronta dei byte e non per
    il nome, perche' il nome nella porta puo' cambiare e i byte no: cosi' un PDF che resta nella porta non
    rientra in coda a ogni giro, e uno rimesso con un altro nome non entra due volte. Una porta che non c'e'
    non ferma la coda, ma si dice a ogni giro, e non si crea: un luogo scritto male creerebbe una cartella vuota,
    e la coda finirebbe senza niente da fare mentre i PDF restano nella porta vera, che nessuno guarda."""
    if not g.ingresso.is_dir():
        g.avvisi.append(f"la porta `{g.ingresso}` non c'è, e dalla porta non si prende niente: se i PDF li metti "
                        f"altrove, il luogo `ingresso` è scritto male; se è giusto, crea la cartella")
        return
    # la porta dentro i documenti prenderebbe i PDF che la coda ha gia' messo in cartella, e ogni PDF
    # sciolto entrerebbe due volte: la porta sta fuori, e se non lo e' non si prende niente
    if g.ingresso == g.lavoro or g.lavoro in g.ingresso.parents or g.ingresso in g.lavoro.parents:
        g.avvisi.append(f"la porta `{g.ingresso}` e la cartella dei documenti `{g.lavoro}` sono una dentro "
                        f"l'altra: dalla porta non si prende niente finché i luoghi non le separano")
        return
    try:
        dentro = sorted(g.ingresso.iterdir())
    except OSError as e:
        g.avvisi.append(f"la porta `{g.ingresso}` non si legge ({type(e).__name__}: {e})")
        return
    da_prendere = [x for x in dentro if x.is_file() and x.suffix.lower() == ".pdf"]
    # un PDF in una sottocartella della porta non si prende: si dice, perche' chi versa nella porta una
    # cartella scaricata vedrebbe il lavoro non partire senza una riga che glielo dica
    for d in [x for x in dentro if x.is_dir()]:
        try:
            quanti = sum(1 for x in d.rglob("*.pdf") if x.is_file())
        except OSError:
            quanti = 0
        if quanti:
            g.avvisi.append(f"nella porta la cartella `{d.name}` porta {quanti} PDF, e dalla porta si "
                            f"prendono i soli PDF che le stanno dentro senza sottocartelle")
    if not da_prendere:
        return
    gia = presi_dalla_porta(g)
    nuovi = {}
    for pdf in da_prendere:
        try:
            marca = impronta_dei_byte(pdf)
            if marca in nuovi:
                # due file della porta con gli stessi byte sono lo stesso PDF: leggerlo due volte costerebbe
                # due letture di MinerU e lascerebbe due documenti da riconciliare a mano
                g.di(None, f"{pdf.name}: gli stessi byte di {nuovi[marca]['file']}, già preso in questo giro")
                continue
            if marca in gia:
                continue
            nome = libero_fra_i_file(g.lavoro, pdf.name)
            # la copia arriva prima con un nome che non e' un PDF, e poi prende il suo: cosi' un giro
            # interrotto a meta' non lascia fra i documenti un PDF tagliato, che la coda prenderebbe per buono
            mezza = g.lavoro / (nome + ".parziale")
            shutil.copy2(pdf, mezza)
            mezza.rename(g.lavoro / nome)
            nuovi[marca] = {"file": pdf.name, "preso": nome, "quando": adesso()}
            g.di(None, f"{pdf.name}: preso dalla porta come {nome}")
        except (OSError, Fermo) as e:
            g.avvisi.append(f"`{pdf.name}` non si prende dalla porta ({type(e).__name__}: {e}), resta dov'è")
    if nuovi:
        try:
            scrivi_json(g.controllo / INGRESSO_PRESI, dict(gia, **nuovi))
        except (OSError, Fermo) as e:
            # il conto non si e' scritto: al giro dopo quei PDF rientrerebbero. Si dice, e non si ferma
            g.avvisi.append(f"il conto di ciò che la porta ha dato non si scrive ({type(e).__name__}: {e}): "
                            f"al giro dopo {len(nuovi)} PDF rientrerebbero in coda")


def leggi_nomi(g: Giro) -> dict:
    f = g.controllo / NOMI
    if not f.exists():
        return {}
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def elenco_dei_nomi(proposte: dict, quali: list[str]) -> str:
    righe = [f"  {n} -> {proposte[n]['nome']}   ({proposte[n]['da']}"
             + ("; " + "; ".join(proposte[n]["note"]) if proposte[n].get("note") else "") + ")" for n in quali]
    return "\n".join(righe)


def sistema_sciolti(g: Giro, rinomina: bool, confermati: bool) -> bool:
    """Mette ogni PDF sciolto nella sua cartella, con il suo nome. Restituisce False se ci si ferma ad aspettare
    la conferma dei nomi: finche' i nomi non sono confermati non parte niente."""
    pdf_sciolti = sciolti(g.lavoro)
    if not pdf_sciolti:
        return True
    presi: set[str] = set()
    if not rinomina:
        for pdf in pdf_sciolti:
            try:
                nome = libero(g.lavoro, ripulito(pdf.stem), presi)
                scheda, _, _ = scheda_dal_pdf(pdf)
                metti_in_cartella(g.lavoro, pdf, nome, scheda, "nome d'arrivo")
                presi.add(nome)
                g.di(None, f"{pdf.name}: in coda come {nome}")
            except (OSError, Fermo) as e:
                g.avvisi.append(f"`{pdf.name}`: non si mette nella sua cartella ({type(e).__name__}: {e}), resta dov'e'")
        return True
    proposte = leggi_nomi(g)
    proposte = {n: p for n, p in proposte.items() if (g.lavoro / n).is_file()}
    nuove = []
    for pdf in pdf_sciolti:
        if pdf.name not in proposte:
            p = proposta(pdf)
            p["nome"] = libero(g.lavoro, p["nome"], presi | {x["nome"] for x in proposte.values()})
            proposte[pdf.name] = dict(p, mostrato=False)
            nuove.append(pdf.name)
    da_mostrare = [n for n in proposte if not proposte[n].get("mostrato")] if confermati else list(proposte)
    for n in da_mostrare:
        proposte[n]["mostrato"] = True
    if confermati:
        for n in [n for n in proposte if n not in da_mostrare]:
            p = proposte[n]
            try:
                nome = libero(g.lavoro, p["nome"], presi)
                metti_in_cartella(g.lavoro, g.lavoro / n, nome, p["scheda"], p["da"])
                presi.add(nome)
                del proposte[n]
                g.di(None, f"{n}: in coda come {nome}")
            except (OSError, Fermo) as e:
                g.avvisi.append(f"`{n}`: non si mette nella sua cartella ({type(e).__name__}: {e}), resta dov'e'")
                del proposte[n]
    scrivi_json(g.controllo / NOMI, proposte)
    if da_mostrare:
        g.serve.append("SERVE nomi - mostra alla persona questo elenco; al suo sì rilancia in background: "
                       f"{comando(g.lavoro, g.ingresso, g.uscita)} avanti --rinomina --nomi-confermati" + chr(10)
                       + f"  un nome si cambia prima con: {comando(g.lavoro)} nome \"<file.pdf>\" <nome>\n"
                       + elenco_dei_nomi(proposte, da_mostrare))
        return False
    return True


def cambia_nome(lavoro: Path, pdf: str, nome: str) -> int:
    g = Giro(lavoro, None)
    proposte = leggi_nomi(g)
    if pdf not in proposte:
        print(f"GO - {pdf} non e' nell'elenco dei nomi: l'elenco si scrive con go.py avanti --rinomina")
        return 1
    if not re.fullmatch(NOME_VALIDO, nome) or len(nome) > 40:
        print(f"GO - «{nome}» non e' un nome valido: minuscole, cifre e trattini, al massimo 40 caratteri")
        return 1
    altri = {p["nome"].casefold() for n, p in proposte.items() if n != pdf}
    if nome.casefold() in altri or (lavoro / nome).exists():
        print(f"GO - «{nome}» e' gia' il nome di un altro documento")
        return 1
    proposte[pdf].update(nome=nome, da="scelto dalla persona", mostrato=True)
    scrivi_json(g.controllo / NOMI, proposte)
    print(elenco_dei_nomi(proposte, list(proposte)))
    return 0


# ---------------------------------------------------------------- la coda


def in_coda(cartella: Path) -> bool:
    return (cartella / "_raw" / "go.json").exists()


def elenco(g: Giro, solo: str | None = None) -> list[Unita]:
    """Le cose da lavorare: i documenti della coda, e di un libro le sue sezioni, come le conta notte.py."""
    out = []
    for cartella in sorted(p for p in g.lavoro.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        if solo is not None and cartella.name != solo:
            continue
        if not in_coda(cartella):
            continue
        try:
            for pdf, nome, pagine in notte.documenti_di(cartella):
                if nome == "?":
                    g.problemi.append(f"{cartella.name}: un PDF lungo senza indice: le sezioni vanno scritte in "
                                    f"_raw/capitoli-coda.json, per esempio {{\"01-introduzione\": \"25-82\"}}")
                else:
                    out.append(Unita(pdf, nome, pagine))
        except Exception as e:  # noqa: BLE001 - una cartella rotta non ferma le altre
            g.problemi.append(f"{cartella.name}: la cartella non si legge ({type(e).__name__}: {e})")
    return out


def prendi_in_coda(g: Giro, solo: str) -> bool:
    """--solo: una cartella documento che c'e' gia' entra nella coda. Il nome si scrive com'e'."""
    cartella = g.lavoro / solo
    if Path(solo).name != solo or solo.startswith(("_", ".")) or not cartella.is_dir():
        g.problemi.append(f"--solo {solo}: non e' una cartella documento del lavoro")
        return False
    if not in_coda(cartella):
        scrivi_json(cartella / "_raw" / "go.json", {"passi": {"nome": {"nome": solo, "da": "cartella che c'era",
                                                                         "quando": adesso()}}})
    return True


def passo_pesante(u: Unita, g: Giro) -> bool:
    """Un passo solo di scheda grafica, se il documento ne ha: la lettura, o la seconda lettura."""
    if "errore" in u.passi():
        return False
    if u.manca_lettura():
        extra = ["--pagine", u.pagine, "--nome", u.nome] if u.nome else []
        g.corri(u, "lettura", "pdf2md.py", str(u.pdf), *extra)
        if u.manca_lettura():
            raise Fermo("lettura: il programma e' finito senza scrivere il .md e la mappa")
        return True
    if u.manca_seconda():
        g.corri(u, "seconda lettura", "lettura_c.py", str(u.pdf), *u.arg())
        if u.manca_seconda():
            raise Fermo("seconda lettura: il programma e' finito senza scrivere la sua lettura")
        return True
    return False


def editore(u: Unita, g: Giro) -> None:
    f = u.raw / "scheda.json"
    if not f.exists():
        scheda, _, _ = scheda_dal_pdf(u.pdf)
        scrivi_json(f, scheda)
    try:
        scheda = json.loads(f.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        scheda = {}
    if not scheda.get("doi") and not (scheda.get("crossref") or {}).get("titolo"):
        u.segna("editore", esito="nessun DOI: il testo dell'editore non si chiede")
        return
    g.corri(u, "editore", "editore.py", "cerca", str(u.pdf), grave=False)
    if (u.raw / "editore" / "paragrafi.json").exists():
        g.corri(u, "editore", "editore.py", "confronta", str(u.pdf), grave=False)
        esito = "il testo dell'editore c'e', e il confronto e' scritto"
    else:
        esito = "l'editore non ha dato il testo"
    u.segna("editore", esito=esito)
    g.di(u, esito)


def richiesta_giudici(u: Unita, file: list[Path]) -> str:
    return (f"SERVE giudici - {u.etichetta}: lancia in background un sub-agent «giudice» per ognuno di questi "
            f"{len(file)} file, dandogli il solo percorso:\n" + "\n".join(f"  {f}" for f in file))


def prepara_giudici(u: Unita, g: Giro) -> None:
    s = u.stato()
    if s.get("riga", "").startswith("verificato") or not s.get("punti_aperti"):
        u.segna("giudici", saltati="nessun punto aperto")
        return
    base, n = f"giudici-{u.cart.name}{u.suf}", 1
    while (g.controllo / f"{base}-{n}").exists():
        n += 1
    cartella = g.controllo / f"{base}-{n}"
    _, uscita = g.corri(u, "giudici", "giudici.py", "prepara", str(cartella),
                        str(u.pdf) + (f"::{u.nome}" if u.nome else ""), "--per-giudice", str(PER_GIUDICE))
    m = re.search(r"(\d+) punti veri per i giudici", uscita)
    file = sorted(cartella.glob("lotto-*-giudice-*.md"))
    if not m or int(m.group(1)) == 0 or not file:
        # una cancellazione rifiutata non ferma il lavoro: la cartella resta, e nessuno la legge
        shutil.rmtree(cartella, ignore_errors=True)
        u.segna("giudici", saltati="nessun punto con un ritaglio da far leggere")
        return
    u.segna("giudici", cartella=str(cartella), richiesti=adesso(), solleciti=0)
    g.serve.append(richiesta_giudici(u, file))
    g.di(u, f"giudici preparati: {m.group(1)} punti, {len(file)} letture da fare")


def letture_che_mancano(cartella: Path) -> list[Path]:
    """I file dei giudici le cui letture non sono finite: manca il file, o gli mancano risposte e il giudice
    non ha scritto in fondo la riga della fine. Un file fermo non vale per finito: un giudice lento resta
    minuti fra una scrittura e l'altra, e decidere prima della sua ultima scrittura darebbe verdetti su letture
    a meta'. Un giudice che non finisce si richiede quando l'attesa scade."""
    s = json.loads((cartella / "_segreto" / "elementi.json").read_text(encoding="utf-8"))
    per_lotto = collections.defaultdict(set)
    for it in s["elementi"]:
        per_lotto[it.get("lotto")].add(it.get("rid"))
    mancano = []
    for L in range(1, s["lotti"] + 1):
        for G in range(1, s["giudici"] + 1):
            f = cartella / "letture" / f"lotto-{L}-giudice-{G}.txt"
            try:
                # con il segno iniziale tolto, come lo legge giudici.py: senza, la prima testata di un file scritto
                # con il segno non si riconosce, e un file completo si aspetterebbe come se mancasse una risposta
                testo = f.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                testo = ""
            # le testate e la riga della fine si riconoscono come le riconosce giudici.py quando legge
            righe = testo.splitlines()
            letti = {persona.testata_delle_letture(r) for r in righe} - {None}
            finito = any(persona.riga_della_fine(r) for r in righe)
            if not letti or not (per_lotto[L] <= letti or finito):
                mancano.append(cartella / f"lotto-{L}-giudice-{G}.md")
    return mancano


def copia_prima_di_scrivere(u: Unita, g: Giro) -> None:
    """Il .md, il registro, le correzioni e le proposte del documento, in una cartella delle copie: si deve
    poter tornare a prima dei giudici. Senza la copia non si applica."""
    base, n = f"{datetime.date.today().isoformat()}-go-{u.cart.name}{u.suf}", 1
    dest = COPIE / base
    while dest.exists():
        n += 1
        dest = COPIE / f"{base}-{n}"
    try:
        dest.mkdir(parents=True)
        for f in (u.md(), u.raw / f"registro{u.suf}.csv", u.raw / f"correzioni{u.suf}.json",
                  u.raw / f"proposte-giudici{u.suf}.csv"):
            if f.is_file():
                shutil.copy2(f, dest / f.name)
    except OSError as e:
        raise Fermo(f"la copia prima dei giudici non si scrive ({type(e).__name__}: {e})") from None


def applica_giudici(u: Unita, g: Giro, cartella: Path) -> None:
    g.corri(u, "giudici", "giudici.py", "decidi", str(cartella))
    try:
        righe = json.loads((cartella / "_segreto" / "esito.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Fermo(f"giudici: l'esito non si legge ({type(e).__name__})") from None
    prove = [it for it in righe if not it.get("vero")]
    unanimi = [it for it in prove if it.get("unanime")]
    sbagliate = [it for it in unanimi if it["unanime"] != it.get("verita")]
    if sbagliate:
        # i giudici di questo giro hanno letto all'unanimita' una cosa che non c'e': nessun loro verdetto vale
        u.segna("applica", applicato=False, motivo=f"{len(sbagliate)} prove unanimi e sbagliate su {len(prove)}")
        g.di(u, f"giudici: {len(sbagliate)} prove unanimi e sbagliate su {len(prove)}: niente applicato, tutto "
                f"alla persona")
        return
    copia_prima_di_scrivere(u, g)
    g.corri(u, "giudici", "giudici.py", "applica", str(cartella), "--lavoro", str(g.lavoro))
    g.corri(u, "correzioni nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna")
    u.segna("applica", applicato=True, prove=len(prove), unanimi=len(unanimi))
    g.di(u, f"giudici: prove {len(unanimi)} su {len(prove)} unanimi, nessuna sbagliata; verdetti applicati: "
            f"{u.conti()}")


def richiesta_formule(u: Unita, file: Path) -> str:
    return (f"SERVE formule - {u.etichetta}: lancia in background un sub-agent «formule», dandogli il solo percorso:\n"
            f"  {file}")


def prepara_formule(u: Unita, g: Giro) -> bool:
    """Dopo le risposte della persona: cio' che ha scritto o descritto sulla formula di un punto aperto entra nella
    coda delle formule, e la consegna per l'agent si scrive. Dice se c'e' una consegna da far leggere; un passo che non riesce
    non ferma il documento, che va alla pagina senza le proposte, e si dice."""
    ok, uscita = g.corri(u, "formule", "formule.py", "raccogli", str(u.pdf), *u.arg(), grave=False)
    if not ok:
        g.avvisi.append(f"`{u.etichetta}`: le correzioni dentro le formule non si sono raccolte, e restano alla persona")
        return False
    for riga in uscita.splitlines():
        if riga.startswith("  "):
            g.di(u, "formule:" + riga[1:])
    base, n = f"formule-{u.cart.name}{u.suf}", 1
    while (g.controllo / f"{base}-{n}").exists():
        n += 1
    cartella = g.controllo / f"{base}-{n}"
    ok, uscita = g.corri(u, "formule", "formule.py", "prepara", str(cartella), str(u.pdf), *u.arg(), grave=False)
    m = re.search(r"^FORMULE - richieste: (\d+)", uscita, re.M)
    if not ok:
        g.avvisi.append(f"`{u.etichetta}`: la consegna per l'agent delle formule non si e' scritta, e le correzioni "
                        f"dentro le formule restano alla persona")
        return False
    if not m or int(m.group(1)) == 0 or not (cartella / "richieste.md").is_file():
        return False
    u.segna("formule", cartella=str(cartella), richiesti=adesso(), solleciti=0)
    g.serve.append(richiesta_formule(u, cartella / "richieste.md"))
    g.di(u, f"formule: {m.group(1)} da far riscrivere all'agent")
    return True


def formule_che_mancano(cartella: Path) -> bool:
    """Le risposte dell'agent non sono finite: il file manca, o gli mancano voci e qualcuno lo sta ancora scrivendo.
    Un file fermo da un pezzo vale com'e', anche se non porta nessuna voce nella forma chiesta: che cosa farne lo
    dice formule.py, con la ragione, e la coda non aspetta l'attesa intera per niente."""
    try:
        voci = {v["codice"] for v in json.loads((cartella / "elenco.json").read_text(encoding="utf-8"))["voci"]}
        f = cartella / "risposte.txt"
        # le voci si riconoscono con l'espressione di formule.py, che le legge: ricopiata, una delle due cambierebbe
        # da sola
        letti = set(formule_py.VOCE.findall(f.read_text(encoding="utf-8", errors="replace")))
        fermo_da = time.time() - f.stat().st_mtime
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return not voci <= letti and fermo_da < QUIETE


def applica_formule(u: Unita, g: Giro, cartella: Path) -> None:
    """Le formule riscritte diventano proposte per la persona: niente entra nel .md. Una risposta che manca, o che
    non passa i controlli, resta alla persona."""
    copia_prima_di_scrivere(u, g)
    ok, uscita = g.corri(u, "formule", "formule.py", "applica", str(cartella), grave=False)
    ultima = next((x for x in reversed(uscita.splitlines()) if x.startswith("FORMULE - ")), "")
    for riga in uscita.splitlines():
        if riga.startswith("  "):
            g.di(u, "formule:" + riga[1:])
    fo = {k: v for k, v in (u.passi().get("formule") or {}).items() if k != "quando"}
    u.segna("formule", **fo, applicate=ok)
    g.di(u, ultima[len("FORMULE - "):] if ok and ultima else "formule: le risposte dell'agent non si sono applicate, e "
                                                            "le correzioni restano alla persona")


def formule(u: Unita, g: Giro) -> bool:
    """Il passo delle formule, se il documento ne ha uno aperto: dice se si puo' andare alla pagina."""
    fo = u.passi().get("formule") or {}
    if not fo.get("cartella") or "applicate" in fo:
        return True
    cartella = nel_lavoro(g.lavoro, fo["cartella"])
    if formule_che_mancano(cartella):
        if not scaduta(fo.get("richiesti", ""), g.attesa):
            return False
        if fo.get("solleciti", 0) < SOLLECITI:
            u.segna("formule", cartella=str(cartella), richiesti=adesso(), solleciti=fo.get("solleciti", 0) + 1)
            g.serve.append(richiesta_formule(u, cartella / "richieste.md"))
            return False
        g.di(u, "l'agent delle formule non ha risposto: le correzioni dentro le formule restano alla persona")
    applica_formule(u, g, cartella)
    return True


def pagina(u: Unita, g: Giro) -> None:
    if u.stato().get("riga", "").startswith("verificato"):
        u.segna("pagina", voci=0)
        g.di(u, "verificato: niente da chiedere alla persona")
        return
    g.corri(u, "controllo", "controllo.py", "prepara", str(u.pdf), *u.arg())
    _, uscita = g.corri(u, "pagina", "controllo.py", "pagina", str(u.pdf), *u.arg())
    m = re.search(r"^voci: (\d+)", uscita, re.M)
    voci = int(m.group(1)) if m else 0
    origine = u.raw / f"pagina-controllo{u.suf}.html"
    if voci == 0 or not origine.is_file():
        u.segna("pagina", voci=0)
        g.di(u, niente_da_chiedere(u))
        return
    # ogni pagina si pubblica da un file con un nome suo: una pagina pubblicata porta le risposte che ha gia'
    base, n = f"controllo-{u.cart.name}{u.suf}", 1
    while (g.controllo / "pagine" / f"{base}-{n}.html").exists():
        n += 1
    dest = g.controllo / "pagine" / f"{base}-{n}.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origine, dest)
    u.segna("pagina", file=str(dest), voci=voci, riga=f"{u.etichetta}: {u.conti()}; {voci} voci da guardare")
    g.sveglia = True
    g.di(u, f"pagina del controllo scritta: {voci} voci")


def libere_non_applicate(u: Unita) -> tuple[list[dict], str]:
    """Le correzioni libere che pdf2md non ha potuto applicare all'ultimo giro, tolte quelle che la persona ha ritirato
    dopo: il file e' quello che pdf2md scrive accanto al .md a ogni giro. Il secondo valore, non vuoto, dice perche'
    l'esito non si legge."""
    f = u.raw / f"correzioni-libere-esito{u.suf}.json"
    if not f.is_file():
        return [], ""
    try:
        non_applicate = json.loads(f.read_text(encoding="utf-8-sig")).get("non_applicate", [])
        assert isinstance(non_applicate, list)
    except (OSError, ValueError, AttributeError, AssertionError) as e:
        return [], f"_raw/{f.name} non si legge ({type(e).__name__})"
    ritirate, _ = libere_ritirate(u)
    return [c for c in non_applicate if isinstance(c, dict) and c.get("id") not in ritirate], ""


def libere_ritirate(u: Unita) -> tuple[set, str]:
    """Gli id delle correzioni libere ritirate, le righe di «ritirate» del registro delle libere (controllo.py
    correggi --codice <id> --esito ritira), come le legge pdf2md.libere_ritirate."""
    f = u.raw / f"correzioni-libere{u.suf}.json"
    if not f.is_file():
        return set(), ""
    try:
        righe = json.loads(f.read_text(encoding="utf-8-sig")).get("ritirate") or []
        return {r.get("id") for r in righe if isinstance(r, dict)}, ""
    except (OSError, ValueError, AttributeError, TypeError) as e:
        return set(), f"_raw/{f.name} non si legge ({type(e).__name__})"


def niente_da_chiedere(u: Unita) -> str:
    """La riga di un documento senza voci da chiedere: una correzione libera non entrata nel testo non e' una voce, e
    tiene il documento non verificato lo stesso; la riga lo dice, perche' «niente da chiedere» da solo dice che non
    c'e' niente da fare."""
    non_applicate, _ = libere_non_applicate(u)
    if not non_applicate:
        return "niente da chiedere alla persona"
    return (f"niente da chiedere alla persona sulle voci, ma {len(non_applicate)} correzioni libere non entrate nel "
            f"testo tengono il documento non verificato: la persona le ritira e ne registra di nuove con piu' contesto "
            f"(gli AVVISO dicono come)")


def porta_dentro_le_libere(u: Unita, g: Giro) -> None:
    """Le correzioni libere confermate, o ritirate, e le voci del campione cambiate in «ok», mentre il documento era
    nella coda prima della pagina del controllo - aspettava i giudici o le formule -: si rigenera il testo con
    verifica.py --aggiorna prima di scrivere la pagina, perche' la pagina e il «verificato» guardino il testo che la
    persona ha chiesto e il campione com'e'."""
    attese, perche = libere_da_applicare(u)
    if perche:
        g.avvisi.append(f"`{u.etichetta}`: {perche}: se una correzione libera aspetta di entrare nel testo non si sa")
        return
    campione = campione_da_ricontare(u)
    if attese or campione:
        g.corri(u, "correzioni libere nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna")
        g.di(u, (f"{len(attese)} correzioni libere confermate o ritirate" if attese else
                 f"{len(campione)} voci del campione cambiate in «ok»") + " prima della pagina: il testo e lo stato si "
                f"sono riscritti con verifica.py --aggiorna")


def avvisa_libere_non_applicate(u: Unita, g: Giro) -> None:
    """Le correzioni libere che pdf2md non ha potuto applicare, una riga per ognuna: la persona le ha approvate e le
    crede nel testo, e finche' ce n'e' una il documento non e' verificato. Riproporla con piu' contesto non basta,
    perche' la vecchia resta nel registro: la persona la ritira e ne registra una nuova, con piu' contesto. La riga
    dice dove cercarla nel PDF - la pagina e la frase -, perche' non e' entrata e come si ritira. Un file che non si
    legge si dice: tacere vorrebbe dire che sono entrate tutte."""
    non_applicate, perche = libere_non_applicate(u)
    if perche:
        g.avvisi.append(f"`{u.etichetta}`: {perche}: quali correzioni libere non sono entrate nel testo non si sa")
        return
    for c in non_applicate:
        pagine = [str(p) for p in c.get("pagine") or []]
        dove = (f"pagina {pagine[0]} del PDF" if len(pagine) == 1 else
                f"pagine {', '.join(pagine)} del PDF" if pagine else "pagina del PDF non nota")
        cerca = f", frase da cercare «{c['cerca']}»" if c.get("cerca") else ", nessuna frase da cercare"
        g.avvisi.append(f"`{u.etichetta}`: la correzione libera {c.get('id', '?')} non e' entrata nel testo ({dove}"
                        f"{cerca}): {c.get('motivo') or 'ragione non detta'}; finche' resta, il documento non e' "
                        f"verificato. La via: ritirarla, con controllo.py correggi --codice {c.get('id', '?')} --esito "
                        f"ritira e la conferma della persona, e registrarne una nuova con piu' contesto. L'anteprima "
                        f"del ritiro: {comando_correggi(u, '--codice', c.get('id', '?'), '--esito', 'ritira')}")


def comando_correggi(u: Unita, *argomenti: str) -> str:
    """Il comando di controllo.py correggi per questo documento, per intero, con il Python che gira e il percorso del
    programma: chi lo lancia sostituisce solo le parti fra «<>», il nome e la ragione della persona."""
    return (f'"{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{u.pdf}"'
            + (f' --nome "{u.nome}"' if u.nome else "") + ' --chi "<nome della persona>" ' + " ".join(argomenti)
            + ' --testo "<la ragione della persona>"')


def libere_da_applicare(u: Unita) -> tuple[list[str], str]:
    """Le correzioni libere registrate da controllo.py correggi che pdf2md non ha ancora visto: non stanno ne' fra le
    applicate ne' fra le non applicate di _raw/correzioni-libere-esito, che pdf2md riscrive a ogni giro; e quelle
    ritirate che l'ultimo giro ha ancora visto, il cui ritiro pdf2md non ha ancora portato nel testo. Il secondo
    valore, non vuoto, dice perche' il registro o il suo esito non si leggono: non leggerli non vuol dire che non
    c'e' niente da applicare."""
    f = u.raw / f"correzioni-libere{u.suf}.json"
    f_esito = u.raw / f"correzioni-libere-esito{u.suf}.json"
    if not f.is_file():
        return [], ""
    try:
        dati = json.loads(f.read_text(encoding="utf-8-sig"))
        registrate = dati.get("correzioni", [])
        ritirate = {r.get("id") for r in dati.get("ritirate") or [] if isinstance(r, dict)}
        esito = json.loads(f_esito.read_text(encoding="utf-8-sig")) if f_esito.is_file() else {}
        viste = set(esito.get("applicate", [])) | {c.get("id") for c in esito.get("non_applicate", [])
                                                   if isinstance(c, dict)}
        return [c["id"] for c in registrate if isinstance(c, dict)
                and (c.get("id") in ritirate) == (c.get("id") in viste)], ""
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as e:
        return [], f"_raw/{f.name} o il suo esito non si leggono ({type(e).__name__})"


def dette_le_libere(u: Unita, attese: list[str], comando_avanti: str = "") -> tuple[str, str, str]:
    """Come si dicono le correzioni libere di libere_da_applicare: quante sono confermate e non ancora nel testo, e
    quante sono ritirate con il ritiro che il testo o il suo esito non portano ancora - una correzione ritirata non
    «entra», e dirla confermata sarebbe falso. Il secondo valore e' il verbo per chi dice quando succede, il terzo la
    frase per un documento chiuso, con il comando che lo fa."""
    try:
        dati = json.loads((u.raw / f"correzioni-libere{u.suf}.json").read_text(encoding="utf-8-sig"))
        ritirate = {r.get("id") for r in dati.get("ritirate") or [] if isinstance(r, dict)}
    except (OSError, ValueError, AttributeError):
        ritirate = set()
    tolte = sum(1 for a in attese if a in ritirate)
    parti = ([f"{len(attese) - tolte} correzioni libere confermate e non ancora nel testo"] if len(attese) > tolte
             else []) + ([f"{tolte} correzioni libere ritirate, con il ritiro non ancora nel testo"] if tolte else [])
    if not tolte:
        return parti[0] if parti else "", "entrano", (f"il documento non e' verificato finche' non entrano, e le "
                                                      f"porta dentro {comando_avanti}")
    return " e ".join(parti), "il testo le segue", f"il testo le segue con {comando_avanti}"


def campione_da_ricontare(u: Unita) -> list[str]:
    """Le voci del campione che lo stato della verifica conta fra gli errori e che il campione, adesso, non porta piu'
    come errori: la persona ne ha cambiato la risposta in «ok» con controllo.py correggi --codice c:<id> --esito
    corretto, dopo l'ultimo giro della verifica. Lo stato si scrive solo quando verifica.py gira: senza rilanciarla,
    il documento resterebbe non verificato per un errore che la persona ha tolto. Uno stato o un campione che non si
    leggono non danno voci: lo stato rotto lo dice chi lo legge per i passi."""
    try:
        c = u.stato().get("campione") or {}
    except Fermo:
        return []
    contati = set(c.get("errori_id") or []) | set(c.get("giudici_errori_id") or [])
    f = u.raw / f"campione{u.suf}.csv"
    if not contati or not f.is_file():
        return []
    try:
        with open(f, encoding="utf-8-sig", newline="") as h:
            righe = list(csv.DictReader(h, delimiter=";"))
    except (OSError, ValueError, csv.Error):
        return []
    # «corretto»: un errore chiuso da una regola generale, che la verifica non conta fra gli errori
    return sorted(r["id"] for r in righe if r.get("id") in contati
                  and ((r.get("esito") or "").strip(" .!").lower() in persona.ESITI_OK_CAMPIONE
                       or (r.get("esito") or "").strip().lower() == "corretto"))


def riapri_per_le_libere(u: Unita, g: Giro) -> bool:
    """Un documento arrivato alla pagina, o chiuso, con una correzione libera che la persona ha confermato dopo, o con
    una voce del campione che ha cambiato in «ok» dopo: la correzione sta nel registro e non nel testo, la risposta
    sta nel campione e non nello stato, e il documento non si dichiara ne' verificato su un testo che la persona ha
    chiesto di correggere ne' non verificato per un errore che ha tolto. Si rilancia verifica.py --aggiorna, che
    rigenera il .md con pdf2md, applica le correzioni e riscrive lo stato; se il documento e' verificato si riscrive
    il certificato, che porta l'impronta del testo, e si consegna; altrimenti la pagina si rifa'. Una pagina che
    aspetta la persona non si tocca: le sue risposte lanciano lo stesso --aggiorna. Dice se il documento torna ai
    passi della pagina."""
    pg = u.passi().get("pagina") or {}
    attese, perche = libere_da_applicare(u)
    if perche:
        g.avvisi.append(f"`{u.etichetta}`: {perche}: se una correzione libera aspetta di entrare nel testo non si sa")
        return False
    campione = campione_da_ricontare(u)
    if not (attese or campione) or (pg.get("file") and not pg.get("chiuso")):
        return False
    g.corri(u, "correzioni libere nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna")
    if attese:
        # confermate o ritirate, ognuna con il suo nome: dire confermata una correzione ritirata sarebbe falso
        g.di(u, f"{dette_le_libere(u, attese)[0]}, dopo l'ultimo giro: il testo si e' rigenerato con "
                f"verifica.py --aggiorna")
    if campione:
        g.di(u, f"{len(campione)} voci del campione cambiate in «ok» dopo l'ultimo giro ({', '.join(campione)}): lo "
                f"stato si e' riscritto con verifica.py --aggiorna")
    if u.stato().get("riga", "").startswith("verificato"):
        avvisa_libere_non_applicate(u, g)
        g.corri(u, "certificato", "certificato.py", str(u.pdf), *u.arg())
        u.segna("pagina", voci=0, chiuso=True)
        g.di(u, "verificato; il certificato e' riscritto accanto al .md")
        fuori(u, g)
        return False
    u.togli("pagina")
    return True


def fuori(u: Unita, g: Giro) -> None:
    """Segna che il documento va consegnato: la consegna si fa dopo, con `consegna_i_segnati`. Un libro ha
    un'Unita per sezione e un documento solo, e la consegna prende la cartella intera: consegnarla appena
    la prima sezione arriva alla pagina darebbe a chi riceve le altre sezioni com'erano prima delle loro
    correzioni, e ricopierebbe il PDF e tutte le figure una volta per sezione."""
    g.da_consegnare[u.cart] = u.etichetta


def consegna_i_segnati(g: Giro) -> None:
    """La consegna dei documenti segnati, una volta per documento, quando il testo e' quello che la persona
    vedra' nella pagina. Si consegna anche con i punti aperti, perche' chi riceve possa leggere il lavoro com'e';
    ma un documento non verificato non si annuncia come consegnato e basta: la riga dice NON VERIFICATO, e
    accanto al testo la consegna scrive il file che lo dice a chi apre la cartella. Si riconsegna a ogni giro
    di risposte, perche' il testo e' cambiato. Una consegna che non si scrive non ferma il documento: il
    lavoro e' salvo nella sua cartella, e si dice che la consegna manca."""
    for cart, etichetta in list(g.da_consegnare.items()):
        try:
            dove, avvisi = consegna.consegna(cart, g.uscita)
            if (Path(dove) / consegna.NON_VERIFICATO).is_file():
                g.di(None, f"{etichetta}: consegnato NON VERIFICATO in {dove}: il testo non e' pronto, e "
                           f"{consegna.NON_VERIFICATO} accanto al testo dice che cosa manca")
            else:
                g.di(None, f"{etichetta}: consegnato in {dove}")
            for a in avvisi:
                g.avvisi.append(f"`{etichetta}`: {a}")
        except (OSError, ValueError) as e:
            g.avvisi.append(f"`{etichetta}`: la consegna non si scrive ({type(e).__name__}: {e})")
    g.da_consegnare.clear()


def scaduta(da: str, minuti: float) -> bool:
    try:
        return (datetime.datetime.now() - datetime.datetime.fromisoformat(da)).total_seconds() > minuti * 60
    except ValueError:
        return True


def avanza(u: Unita, g: Giro) -> None:
    """Tutti i passi che il documento puo' fare ora senza la scheda grafica, nell'ordine."""
    if u.etichetta in g.fermi:
        return
    p = u.passi()
    if "errore" in p or u.manca_lettura() or u.manca_seconda():
        return
    if "pagina" in p:
        if not riapri_per_le_libere(u, g):
            return
        p = u.passi()
    if "verifica" not in p:
        g.corri(u, "verifica", "verifica.py", str(u.pdf), *u.arg())
        u.segna("verifica")
        g.di(u, f"letto e verificato: {u.conti()}")
    if u.nome is None and "editore" not in p:
        # il testo dell'editore serve ai giudici come una lettura in piu': di un documento gia' verificato non
        # si chiede, e all'editore non parte nessuna richiesta
        if u.stato().get("riga", "").startswith("verificato"):
            u.segna("editore", esito="documento verificato: il testo dell'editore non si chiede")
        else:
            editore(u, g)
    if "giudici" not in p:
        prepara_giudici(u, g)
    gi = u.passi()["giudici"]
    if gi.get("cartella") and "applica" not in p:
        cartella = nel_lavoro(g.lavoro, gi["cartella"])
        mancano = letture_che_mancano(cartella)
        if mancano:
            if scaduta(gi.get("richiesti", ""), g.attesa):
                if gi.get("solleciti", 0) >= SOLLECITI:
                    u.segna("applica", applicato=False, motivo="le letture dei giudici non sono complete")
                    g.di(u, "le letture dei giudici non sono complete: niente applicato, tutto alla persona")
                else:
                    u.segna("giudici", cartella=str(cartella), richiesti=adesso(), solleciti=gi.get("solleciti", 0) + 1)
                    g.serve.append(richiesta_giudici(u, mancano))
                    return
            else:
                return
        else:
            applica_giudici(u, g, cartella)
    if not formule(u, g):
        return
    porta_dentro_le_libere(u, g)
    avvisa_libere_non_applicate(u, g)
    pagina(u, g)
    fuori(u, g)


def aspetta_giudici(u: Unita) -> bool:
    try:
        p = u.passi()
    except Fermo:
        return False
    return "errore" not in p and bool((p.get("giudici") or {}).get("cartella")) and "applica" not in p


def aspetta_formule(u: Unita) -> bool:
    try:
        p = u.passi()
    except Fermo:
        return False
    fo = p.get("formule") or {}
    return "errore" not in p and "pagina" not in p and bool(fo.get("cartella")) and "applicate" not in fo


def finita(u: Unita, g: Giro) -> bool:
    if u.etichetta in g.fermi:
        return True
    try:
        p = u.passi()
    except Fermo:
        return True
    return "errore" in p or "pagina" in p


def fermo(u: Unita, g: Giro, e: Exception) -> None:
    detto = str(e) if isinstance(e, Fermo) else f"{type(e).__name__}: {e}"
    g.fermi.add(u.etichetta)
    try:
        u.segna("errore", detto=detto)
    except (Fermo, OSError):
        pass
    print(f"ERRORE - {u.etichetta}: {detto}", flush=True)


def file_delle_risposte(pagina_html: str) -> Path:
    """Dove si scrivono le risposte di una pagina: accanto alla pagina, con il suo nome. Ogni pagina ha un nome suo, e
    cosi' anche le sue risposte: un file di un giro di prima non si scambia per quello di adesso."""
    f = Path(pagina_html)
    return f.parent.parent / "risposte" / (f.stem + ".json")


def pagine_da_pubblicare(unita: list[Unita], lavoro: Path) -> list[str]:
    out = []
    for u in unita:
        try:
            pg = u.passi().get("pagina") or {}
        except Fermo:
            continue
        if pg.get("file") and not pg.get("pubblicata"):
            try:
                file = nel_lavoro(lavoro, pg["file"])
            except Fermo as e:
                out.append(f"ERRORE - {u.etichetta}: la pagina non si pubblica: {e}")
                continue
            registra = f"{comando(lavoro)} pubblicata \"{u.cart.name}\"" + (f" --nome {u.nome}" if u.nome else "") + " <indirizzo>"
            out.append(f"SERVE pagina - {u.etichetta}: pubblica {file} come artifact nuovo, senza leggerne le immagini, poi "
                       f"registra l'indirizzo con: {registra}\n  e di' alla persona, con l'indirizzo: "
                       f"«{pg.get('riga', u.etichetta)}»\n  le risposte di questa pagina, quando arrivano, vanno in: "
                       f"{file_delle_risposte(str(file))}")
    return out


class Blocco:
    """Un solo go.py avanti alla volta sulla stessa cartella di lavoro: il sistema lascia il blocco da se' se
    il processo muore."""

    def __init__(self, f: Path):
        self.f, self.h = f, None

    def __enter__(self) -> bool:
        self.h = open(self.f, "a+")
        try:
            if os.name == "nt":
                import msvcrt
                self.h.seek(0)
                msvcrt.locking(self.h.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.h, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.h.close()
            self.h = None
            return False
        return True

    def __exit__(self, *_):
        if self.h is not None:
            self.h.close()


def avanti(lavoro: Path, rinomina: bool = False, confermati: bool = False, solo: str | None = None,
           riprova: bool = False, attesa: float = ATTESA_GIUDICI, pausa: float = PAUSA,
           ingresso: Path | None = None, uscita: Path | None = None) -> int:
    controllo = lavoro / "_controllo"
    controllo.mkdir(exist_ok=True)
    with Blocco(controllo / "go.lock") as preso:
        if not preso:
            print("GIA' IN CORSO - un altro go.py avanti sta lavorando questa cartella: si aspetta che esca")
            return 0
        with open(controllo / f"go-{datetime.date.today().isoformat()}.log", "a", encoding="utf-8") as registro:
            registro.write(f"\n===== go.py avanti, {adesso()} =====\n")
            g = Giro(lavoro, registro, attesa, pausa, ingresso, uscita)
            segna_il_lancio(g)
            # chi lancia vede subito su quale cartella si lavora: i luoghi di una macchina si dichiarano una volta,
            # e un lancio che non li trova lavorerebbe altrove senza dirlo
            print(f"GO - cartella dei documenti: {lavoro}", flush=True)
            print(f"GO - porta: {g.ingresso}" + ("" if g.ingresso.is_dir() else "   (non c'e')"), flush=True)
            return coda(g, rinomina, confermati, solo, riprova)


def coda(g: Giro, rinomina: bool, confermati: bool, solo: str | None, riprova: bool) -> int:
    rilancio = comando(g.lavoro, g.ingresso, g.uscita) + " avanti" + (" --rinomina" if rinomina else "") + (f" --solo \"{solo}\"" if solo else "")
    if solo is not None and not prendi_in_coda(g, solo):
        print("\n".join(righe_dei_guai(g)))
        return 1
    # la porta prima della coda: un PDF messo li' adesso entra in questo giro, non al prossimo
    if solo is None:
        porta(g)
        if not sistema_sciolti(g, rinomina, confermati):
            print("\n".join(g.serve + righe_dei_guai(g)))
            return 0
    unita = elenco(g, solo)
    if riprova:
        for u in unita:
            try:
                u.togli("errore")
            except Fermo:
                pass
    while True:
        for u in unita:
            try:
                avanza(u, g)
            except Exception as e:  # noqa: BLE001 - un documento che si ferma non ferma gli altri
                fermo(u, g, e)
        if g.serve or g.sveglia:
            break
        prossimo = next((u for u in unita if not finita(u, g) and (u.manca_lettura() or u.manca_seconda())), None)
        if prossimo is not None:
            try:
                passo_pesante(prossimo, g)
            except Exception as e:  # noqa: BLE001
                fermo(prossimo, g, e)
            continue
        if any((aspetta_giudici(u) or aspetta_formule(u)) and u.etichetta not in g.fermi for u in unita):
            time.sleep(g.pausa)
            continue
        break
    consegna_i_segnati(g)
    righe = (g.serve + pagine_da_pubblicare(unita, g.lavoro)
             + righe_dei_guai(g))
    if righe:
        print("\n".join(righe), flush=True)
    if any(not finita(u, g) for u in unita):
        print(f"POI - fatto cio' che SERVE, rilancia in background: {rilancio}", flush=True)
        return 0
    # la coda aspetta solo la persona: il riepilogo di tutti i documenti, con le cartelle dei giudici del giro
    giri = []
    for u in unita:
        try:
            c = (u.passi().get("giudici") or {}).get("cartella")
            if c:
                giri.append(str(nel_lavoro(g.lavoro, c)))
        except Fermo:
            # un percorso di un altro lavoro non va al riepilogo, che lo leggerebbe la'
            pass
    ok, _ = notte.esegui("mattino.py", str(g.lavoro), *(["--giudici", ",".join(giri)] if giri else []),
                         registro=g.registro)
    fermi = sum(1 for u in unita if u.etichetta in g.fermi or _ha_errore(u))
    print(f"FINITO PER ORA - {len(unita)} documenti in coda"
          + (f", {fermi} fermi per un errore (si ritentano con: {rilancio} --riprova)" if fermi else "")
          + (f"; riepilogo in {g.lavoro / ('mattino-' + datetime.date.today().isoformat() + '.md')}" if ok else
             "; il riepilogo non si e' scritto"), flush=True)
    return 0


def _ha_errore(u: Unita) -> bool:
    try:
        return "errore" in u.passi()
    except Fermo:
        return True


# ---------------------------------------------------------------- la sessione che torna: pubblicata, risposte, stato


def unita_di(lavoro: Path, cartella: str, nome: str | None) -> Unita | None:
    # la cartella si nomina com'e', o con il suo percorso intero nella cartella dei documenti: chi la passa la legge in
    # una riga del programma, che porta l'una e l'altro
    p = Path(cartella.rstrip("/" + chr(92)))
    if p.is_absolute() and p.parent.resolve() == lavoro.resolve():
        cartella = p.name
    d = lavoro / cartella
    if Path(cartella).name != cartella or not d.is_dir() or not in_coda(d):
        print(f"GO - {cartella} non e' un documento della coda")
        return None
    pdf = [p for p in d.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
    if len(pdf) != 1:
        print(f"GO - nella cartella {cartella} ci sono {len(pdf)} PDF, e ne serve uno solo")
        return None
    return Unita(pdf[0], nome)


def pubblicata(lavoro: Path, cartella: str, nome: str | None, indirizzo: str) -> int:
    u = unita_di(lavoro, cartella, nome)
    if u is None:
        return 1
    pg = u.passi().get("pagina") or {}
    if not pg.get("file"):
        print(f"GO - {u.etichetta} non ha una pagina del controllo da pubblicare")
        return 1
    u.segna("pagina", **{k: v for k, v in pg.items() if k != "quando"}, pubblicata=indirizzo)
    print(f"{u.etichetta}: pagina pubblicata, {indirizzo}")
    return 0


NOTE = "note-della-persona.md"


def tieni_le_note(lavoro: Path, u: Unita, file: Path) -> tuple[int, Path]:
    """Le note che la persona ha scritto nella pagina, in un file che resta: non entrano nel .md ne' nel registro, e
    dicono cio' che la pagina ha mostrato male - un ritaglio che non corrisponde al testo, una frase tagliata -, cioe'
    cio' che serve a chi corregge il programma. Ogni file di risposte vi entra una volta sola, con il suo nome."""
    f = lavoro / "_controllo" / NOTE
    try:
        dati = json.loads(file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return 0, f
    righe = []
    for r in dati if isinstance(dati, list) else []:
        nota = r.get("nota") if isinstance(r, dict) else None
        if not isinstance(nota, str) or not nota.strip():
            continue
        testo = r.get("testo") if isinstance(r.get("testo"), str) and r["testo"].strip() else ""
        detto = str(r.get("esito") or "") + (f": «{testo.strip()}»" if testo else "")
        righe.append(f"- `{r.get('codice') or ''}` ({detto}) — " + "\n  ".join(nota.strip().splitlines()))
    testa = f"## {u.etichetta} — {file.name}"
    prima = f.read_text(encoding="utf-8") if f.is_file() else ""
    if righe and testa not in prima.splitlines():
        if not prima:
            prima = ("# Le note della persona\n\nCiò che la persona ha scritto nel campo della nota, pagina per pagina. "
                     "Non sono correzioni: dicono ciò che la pagina ha mostrato male.\n")
        f.write_text(prima + f"\n{testa}\n\n" + "\n".join(righe) + "\n", encoding="utf-8")
    return len(righe), f


def risposte(lavoro: Path, cartella: str, nome: str | None, file: Path, chi: str,
             uscita: Path | None = None, ingresso: Path | None = None) -> int:
    u = unita_di(lavoro, cartella, nome)
    if u is None:
        return 1
    ingresso, uscita = del_lancio(lavoro, ingresso, uscita)
    controllo = lavoro / "_controllo"
    with open(controllo / f"go-{datetime.date.today().isoformat()}.log", "a", encoding="utf-8") as registro:
        registro.write(f"\n===== go.py risposte {u.etichetta}, {adesso()} =====\n")
        g = Giro(lavoro, registro, ingresso=ingresso, uscita=uscita)
        try:
            _, uscita = g.corri(u, "risposte", "controllo.py", "rispondi-pagina", str(u.pdf), *u.arg(),
                                "--file", str(file), "--chi", chi, grave=False)
            # di cio' che rispondi-pagina dice passa cio' che serve a chi legge: quante registrate, le rifiutate
            # con il motivo, quante restano, e le note della persona, che si leggono e non sono correzioni
            tiene = False
            for riga in uscita.splitlines():
                if riga.startswith("CONTROLLO - "):
                    tiene = riga.startswith(("CONTROLLO - rifiutate", "CONTROLLO - note"))
                    print(re.sub(r" \(.*\)$", "", riga) if riga.startswith("CONTROLLO - registrate") else riga[:300])
                elif tiene and riga.startswith("  "):
                    print(riga[:300])
            quante, dove = tieni_le_note(lavoro, u, file)
            if quante:
                print(f"le note della persona restano scritte in: {dove}")
            g.corri(u, "risposte", "controllo.py", "leggi", str(u.pdf), *u.arg(), "--chi", chi)
            g.corri(u, "correzioni nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna")
            avvisa_libere_non_applicate(u, g)
            if u.stato().get("riga", "").startswith("verificato"):
                g.corri(u, "certificato", "certificato.py", str(u.pdf), *u.arg())
                u.segna("pagina", voci=0, chiuso=True)
                print(f"{u.etichetta}: verificato; il certificato e' scritto accanto al .md")
                fuori(u, g)
                consegna_i_segnati(g)
                for riga in righe_dei_guai(g):
                    print(riga)
                notte.esegui("mattino.py", str(lavoro), registro=registro)
                return 0
            u.togli("pagina")
            u.togli("formule")
            if prepara_formule(u, g):
                # la pagina dopo aspetta le formule riscritte: la sessione le fa leggere all'agent e rilancia la coda,
                # che le porta fra le proposte e scrive la pagina
                for riga in g.serve + righe_dei_guai(g):
                    print(riga)
                print(f"{u.etichetta}: {u.conti()}")
                print(f"POI - fatto cio' che SERVE, rilancia in background: {comando(lavoro, g.ingresso, g.uscita)} avanti "
                      f"--solo \"{u.cart.name}\"")
                notte.esegui("mattino.py", str(lavoro), registro=registro)
                return 0
            pagina(u, g)
            fuori(u, g)
            consegna_i_segnati(g)
            for riga in righe_dei_guai(g):
                print(riga)
            print(f"{u.etichetta}: {u.conti()}")
            print("\n".join(pagine_da_pubblicare([u], lavoro)))
            # il riepilogo dice com'e' messo ogni documento: dopo le risposte non e' piu' quello di prima
            notte.esegui("mattino.py", str(lavoro), registro=registro)
        except Fermo as e:
            print(f"ERRORE - {u.etichetta}: {e}")
            return 1
    return 0


def stato(lavoro: Path, ingresso: Path | None = None, uscita: Path | None = None) -> int:
    # la porta che stato guarda e il rilancio della coda che stampa sono di questo lancio, o dell'ultimo della coda
    ingresso, uscita = del_lancio(lavoro, ingresso, uscita)
    g = Giro(lavoro, None, ingresso=ingresso, uscita=uscita)
    avanti_intero = comando(lavoro, g.ingresso, g.uscita) + " avanti"
    unita = elenco(g)
    for u in unita:
        try:
            p = u.passi()
        except Fermo as e:
            print(f"{u.etichetta}: {e}")
            continue
        pg, gi = p.get("pagina") or {}, p.get("giudici") or {}
        attese, perche = libere_da_applicare(u)
        if "errore" in p:
            dove = f"fermo per un errore: {p['errore'].get('detto', '')}"
        elif perche:
            dove = f"{perche}: se una correzione libera aspetta di entrare nel testo non si sa"
        elif attese and (pg.get("chiuso") or "pagina" in p and not pg.get("file")):
            dette, _, chiuso = dette_le_libere(u, attese, avanti_intero)
            dove = f"{dette}: {chiuso}"
        elif campione_da_ricontare(u) and (pg.get("chiuso") or "pagina" in p and not pg.get("file")):
            dove = (f"{campione_cambiato(u)}, e lo riscrive {avanti_intero}")
        elif pg.get("chiuso"):
            dove = "verificato"
        elif pg.get("pubblicata"):
            dove = f"aspetta la persona: {pg['pubblicata']}"
        elif pg.get("file"):
            try:
                dove = f"pagina da pubblicare: {nel_lavoro(lavoro, pg['file'])}"
            except Fermo as e:
                dove = f"pagina da pubblicare, ma {e}"
        elif "pagina" in p:
            dove = niente_da_chiedere(u)
        elif gi.get("cartella") and "applica" not in p:
            dove = f"aspetta i giudici, chiesti alle {gi.get('richiesti', '?')[11:16]}"
        elif (p.get("formule") or {}).get("cartella") and "applicate" not in p["formule"]:
            dove = f"aspetta l'agent delle formule, chiesto alle {p['formule'].get('richiesti', '?')[11:16]}"
        elif u.manca_lettura() or u.manca_seconda():
            dove = "da leggere"
        else:
            dove = "letto, da portare avanti"
        if attese and "pagina" not in p and "errore" not in p:
            dette, verbo, _ = dette_le_libere(u, attese)
            dove += f"; {dette}: {verbo} quando la coda porta il documento alla pagina del controllo"
        if attese and pg.get("file") and not pg.get("chiuso") and "errore" not in p:
            # la pagina aspetta la persona, e go.py avanti non la tocca: la correzione entra con le sue risposte
            dette, verbo, _ = dette_le_libere(u, attese)
            dove += f"; {dette}: {verbo} con le risposte a questa pagina"
        if campione_da_ricontare(u) and pg.get("file") and not pg.get("chiuso") and "errore" not in p:
            dove += f"; {campione_cambiato(u)}, e lo riscrivono le risposte a questa pagina"
        dove += voci_del_campione_in_errore(u)
        print(f"{u.etichetta}: {dove}")
    fuori = fuori_dalla_coda(lavoro)
    for riga in fuori:
        print(riga)
    if fuori:
        print(f"{len(fuori)} fuori dalla coda: la coda non li porta avanti; un documento vi entra con: "
              f"{avanti_intero} --solo \"<cartella>\"")
    for riga in righe_dei_guai(g):
        print(riga)
    da_mettere = sciolti(lavoro)
    if da_mettere:
        print(f"{len(da_mettere)} PDF sciolti nella cartella di lavoro, non ancora in coda")
    nella_porta = []
    if g.ingresso.is_dir():
        gia = presi_dalla_porta(g)
        # stato non fa partire niente e non deve nemmeno fermarsi: una porta che non si legge si dice
        try:
            for x in sorted(y for y in g.ingresso.iterdir() if y.is_file() and y.suffix.lower() == ".pdf"):
                try:
                    if impronta_dei_byte(x) not in gia:
                        nella_porta.append(x)
                except OSError:
                    nella_porta.append(x)
            print(f"porta: {g.ingresso}   {len(nella_porta)} da prendere, {len(gia)} gia' presi")
        except OSError as e:
            print(f"porta: {g.ingresso}   non si legge ({type(e).__name__}: {e}); {len(gia)} gia' presi")
    if not unita and not da_mettere and not nella_porta:
        print("la coda e' vuota" + (", e i documenti fuori dalla coda sono detti sopra" if fuori else ""))
    return 0


def voci_del_campione_in_errore(u: Unita) -> str:
    """Le voci che lo stato conta fra gli errori del campione, con il comando intero dell'anteprima che ne cambia la
    risposta in «ok», se la persona lo chiede: la sessione non compone il comando da se'."""
    try:
        c = u.stato().get("campione") or {}
    except Fermo:
        return ""
    ids = [i for i in (c.get("errori_id") or []) + (c.get("giudici_errori_id") or [])
           if i not in campione_da_ricontare(u)]
    if not ids:
        return ""
    return (f"; voci del campione registrate come errore: {', '.join(ids)}. Se la persona dice che una e' giusta, "
            f"l'anteprima che la cambia in «ok»: {comando_correggi(u, '--codice', 'c:<id>', '--esito', 'corretto')}")


def campione_cambiato(u: Unita) -> str:
    """Che cosa dice dello stato una voce del campione cambiata in «ok» dopo l'ultimo giro della verifica."""
    ids = campione_da_ricontare(u)
    return (f"{len(ids)} voci del campione cambiate in «ok» ({', '.join(ids)}) che lo stato della verifica conta "
            f"ancora fra gli errori: il documento non si dichiara verificato finche' lo stato non si riscrive")


def fuori_dalla_coda(lavoro: Path) -> list[str]:
    """Una riga per ogni documento della cartella di lavoro che la coda non ha preso - lavorato prima che la
    coda ci fosse, o a mano -, con lo stato della sua verifica, e di un libro una per sezione. La coda non li
    tocca, ma chi chiede dove sta il lavoro non deve sentirsi dire che la coda e' vuota mentre un documento ha
    punti aperti. Si leggono i soli stati della verifica: stato non fa partire niente e non scrive niente, e
    per questo non chiede le sezioni a notte.py, che di un libro senza elenco le scrive."""
    righe = []
    try:
        cartelle = sorted(p for p in lavoro.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))
    except OSError:
        return righe
    for cartella in cartelle:
        if in_coda(cartella):
            continue
        try:
            stati = sorted((cartella / "_raw").glob("stato-verifica*.json"))
            ha_pdf = any(x.is_file() and x.suffix.lower() == ".pdf" for x in cartella.iterdir())
        except OSError as e:
            righe.append(f"{cartella.name}: fuori dalla coda; la cartella non si legge ({type(e).__name__})")
            continue
        if not stati:
            if ha_pdf:
                righe.append(f"{cartella.name}: fuori dalla coda; la verifica non ha scritto uno stato")
            continue
        for f in stati:
            nome = f.stem[len("stato-verifica-"):] if f.stem != "stato-verifica" else None
            try:
                detto = conti_dello_stato(notte.stato(cartella, nome))
            except Exception as e:  # noqa: BLE001 - uno stato rotto si dice, e le altre righe seguono
                detto = f"lo stato della verifica non si legge ({type(e).__name__})"
            # una correzione libera confermata, o una voce del campione cambiata in «ok», di un documento che la coda
            # non porta avanti non entra finche' il documento non entra nella coda: la riga lo dice, e la riga sotto
            # dice come vi entra
            u = Unita(cartella / "documento.pdf", nome)
            attese, perche = libere_da_applicare(u)
            if perche:
                detto += f"; {perche}: se una correzione libera aspetta di entrare nel testo non si sa"
            elif attese:
                dette, verbo, _ = dette_le_libere(u, attese)
                detto += f"; {dette}: {verbo} quando il documento entra nella coda"
            if campione_da_ricontare(u):
                detto += f"; {campione_cambiato(u)}, e lo riscrive la coda quando il documento vi entra"
            righe.append(f"{cartella.name}{f' / {nome}' if nome else ''}: fuori dalla coda; {detto}")
    return righe


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="La coda: dal PDF alla pagina del controllo, senza la persona.")
    ap.add_argument("--lavoro", type=Path, default=LAVORO, help="la cartella dei documenti, se non e' quella dei luoghi")
    ap.add_argument("--ingresso", type=Path, default=None,
                    help="la porta, se non e' quella dei luoghi: vale per questo lancio")
    ap.add_argument("--uscita", type=Path, default=None,
                    help="la consegna, se non e' quella dei luoghi: vale per questo lancio")
    sub = ap.add_subparsers(dest="comando", required=True)
    a = sub.add_parser("avanti")
    a.add_argument("--rinomina", action="store_true")
    a.add_argument("--nomi-confermati", action="store_true")
    a.add_argument("--solo")
    a.add_argument("--riprova", action="store_true")
    a.add_argument("--attesa-giudici", type=float, default=ATTESA_GIUDICI, help="minuti prima di richiedere le letture")
    b = sub.add_parser("nome")
    b.add_argument("pdf")
    b.add_argument("nome")
    c = sub.add_parser("pubblicata")
    c.add_argument("cartella")
    c.add_argument("indirizzo")
    c.add_argument("--nome")
    d = sub.add_parser("risposte")
    d.add_argument("cartella")
    d.add_argument("--file", type=Path, required=True)
    d.add_argument("--chi", required=True)
    d.add_argument("--nome")
    sub.add_parser("stato")
    sub.add_parser("permessi")
    args = ap.parse_args()
    if args.comando == "permessi":
        # non guarda i documenti: si lancia anche prima che la loro cartella ci sia
        return permessi()
    lavoro = args.lavoro.resolve()
    if not lavoro.is_dir():
        print(f"GO - la cartella dei documenti {lavoro} non c'e'")
        return 1
    if args.comando == "avanti":
        if args.nomi_confermati and not args.rinomina:
            print("GO - --nomi-confermati va con --rinomina")
            return 1
        return avanti(lavoro, args.rinomina, args.nomi_confermati, args.solo.rstrip("/" + chr(92)) if args.solo else None,
                      args.riprova, args.attesa_giudici, ingresso=args.ingresso, uscita=args.uscita)
    if args.comando == "nome":
        return cambia_nome(lavoro, args.pdf, args.nome)
    if args.comando == "pubblicata":
        return pubblicata(lavoro, args.cartella, args.nome, args.indirizzo)
    if args.comando == "risposte":
        return risposte(lavoro, args.cartella, args.nome, args.file.resolve(), args.chi, args.uscita, args.ingresso)
    return stato(lavoro, args.ingresso, args.uscita)


if __name__ == "__main__":
    sys.exit(main())

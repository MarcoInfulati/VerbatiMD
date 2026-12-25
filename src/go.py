#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""go.py - la coda: da un PDF messo nella porta al controllo della persona, senza la persona.

Perche' esiste. I passi che portano un PDF al controllo della persona sono programmi separati, e l'ordine
fra loro e' una regola: i giudici dopo la verifica, niente applicato se una prova e' unanime e sbagliata,
la copia prima di scrivere. Una regola che sta nella testa di chi lancia i programmi si puo' saltare; qui
sta in un programma solo, che ogni volta guarda che cosa c'e' sul disco, fa tutti i passi che puo', e dove
gli serve chi lo ha lanciato lo dice in una riga. Due cose sole non le puo' fare un programma: far leggere
i ritagli ai sub-agent - i tre giudici, chi rilegge il testo -, e fare con la
persona il controllo in chat. Le fa la sessione di Claude Code che lo lancia: per il controllo porta alla
persona i messaggi che controllo.py scrive, e a controllo.py le sue parole; non sceglie mai quale passo viene
dopo.

Uso (con il Python dell'ambiente MinerU, in background):
    go.py avanti [--rinomina [--nomi-confermati]] [--solo <cartella> [--nome <sezione>]] [--riprova]
        lavora la coda finche' puo', poi esce dicendo che cosa serve. Rilanciato, riprende dal disco.
        Senza --rinomina un PDF sciolto prende il suo nome d'arrivo, ripulito dei caratteri che rompono
        un percorso o un collegamento; con --rinomina il nome cognome-anno-titolo, dal DOI che il PDF
        porta e da Crossref: la prima volta stampa l'elenco dei nomi e si ferma, e parte quando lo si
        rilancia con --nomi-confermati. Il nome si da' prima che la cartella del documento nasca.
        --solo prende in coda una cartella documento che c'e' gia'; con --nome, di un libro lavora la sola
        sezione nominata, e le altre restano come sono. --riprova ritenta i documenti fermi per un errore.
        Senza luoghi dichiarati la cartella dei documenti e' data, accanto ai programmi: se non c'e' nasce
        qui. Una cartella dichiarata, o data con --lavoro, che non c'e' ferma invece il lancio: e' scritta
        male, e lavorare in una cartella nuova e vuota lo nasconderebbe.
    go.py controllato <cartella> --chi "<nome>" [--nome <sezione>]
        il controllo in chat e' finito, o la persona lo ferma: porta nel registro e nel testo le risposte
        che controllo.py ha scritto nel file del controllo; se resta qualcosa prepara il controllo dopo,
        altrimenti scrive il certificato. Le voci rimaste senza risposta tornano nel controllo dopo. Se dei
        paragrafi vanno riletti, il controllo dopo lo prepara il go.py avanti della riga POI, che li fa rileggere
    go.py riguarda <cartella> [--nome <sezione>]
        un documento verificato resta verificato, e la coda non lo ricontrolla: lo riguarda questo comando, in via
        eccezionale, quando lo chiede la persona. Rilancia la sola verifica, con i programmi di adesso. Se non trova niente resta
        tutto com'era. Se trova soltanto cio' che il programma sa portare da se', la correzione di una regola fissa o il ritiro di una
        che la persona ha annullato, il testo la porta, e certificato e consegna si rifanno. Se trova dei punti, o se la persona aveva
        riaperto una voce, il documento torna al controllo con quelli soli, e finche' sono aperti il certificato dice che non vale: il
        testo consegnato resta com'e', e le regole entrano con la fine del controllo. Le decisioni di prima restano
    go.py nome "<file.pdf>" <nome>         cambia un nome dell'elenco, prima della conferma
    go.py modelli [--giudici <modello> <effort>] [--secondo <modello> <effort>] [--accetta]
        i modelli che leggono le pagine (modelli.py): il primo e' dei giudici e del primo lettore, il secondo del secondo
        lettore. Si scelgono al primo lancio, e valgono finche' non si cambiano; senza opzioni dice quali sono. Con
        --accetta la persona da' per buoni quelli del comando, o quelli gia' scelti, quando la prova di chi risponde non lo dice
    go.py stato                            dove sta ogni documento della coda, senza far partire niente; e i
        documenti della cartella di lavoro che la coda non ha preso, con lo stato della loro verifica
    go.py permessi                         scrive nella cartella di VerbatiMD, in .claude/settings.local.json, le
        regole con cui la sessione di Claude Code lancia senza chiedere i programmi che lancia lei - questo,
        controllo.py, riscrivi.py e candidati.py -, per il Python che esegue il comando, e corregge senza chiedere la
        copia del .md che riscrivi.py le apre. Si lancia una volta per postazione, e di nuovo se il Python, la cartella
        o quella dei documenti cambiano. Le regole di prima e le altre voci del file restano. Si
        ferma senza scrivere se il percorso del Python o dei programmi porta uno spazio: un comando cosi' vuole
        le virgolette, e una regola non lo riconosce
    --ingresso <cartella> e --uscita <cartella> servono alle prove e a un giro una volta sola: la porta e
        la consegna di ogni giorno si dichiarano nei luoghi. Il rilancio che la coda stampa le riporta,
        perche' un giro di prova che le perdesse consegnerebbe nella cartella dei luoghi. Per la stessa
        ragione go.py avanti le tiene in _controllo/go-lancio.json finche' un altro go.py avanti non ne
        da' altre, o nessuna: go.py controllato e go.py stato lanciati senza prendono quelle, e cosi' il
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
        persona; altrimenti la copia, i verdetti unanimi nel registro, le correzioni nel testo. Quelle che le regole hanno deciso
        entrano nel testo anche senza i verdetti, prima della rilettura: i lettori leggono il testo che la persona vedra'
    la rilettura (rilettura.py): dei sub-agent rileggono ogni paragrafo sulle immagini delle pagine e scrivono le
        correzioni, che la persona trova gia' fatte, ciascuna con il suo perche'. Ogni paragrafo vuole due letture, di
        due modelli diversi, o quella della persona che ne approva il testo: senza, il documento non arriva a «verificato». Una
        lettura che manca - il lettore e' caduto, il file non e' finito, un'immagine e' senza la sua sigla - si chiede di nuovo
        al solo lettore che non l'ha data, e intanto la persona puo' cominciare dalle correzioni che ci sono: quando arriva il
        controllo si rifa', o, se lei lo ha cominciato, entra prima che il documento si chiuda. Finche' nessuno ha letto niente
        il documento aspetta. Se la lettura non arriva nemmeno la seconda volta la coda su quel documento si ferma, e una riga
        ERRORE dice che cosa fare. Una lettura che c'e', e non si registra, non si richiede da se': lo dice un AVVISO, e ci riprova il lancio
        dopo; se nemmeno allora si registra il documento e' fermo, lo dice una riga ERRORE, e --riprova la richiede ai lettori
    il controllo della persona, in chat: il file del controllo (controllo.py prepara), da cui controllo.py
        messaggio scrive i messaggi uno alla volta; qui serve la sessione, che li porta alla persona, corregge con lei
        la copia del .md e la fa entrare al suo «sì» (riscrivi.py), e a controllo finito lancia go.py controllato. Dal
        primo messaggio il .md e' la fonte, e nessun passo lo rigenera dalla lettura. Gli avvisi di prepara - un ritaglio che non si fa, le
        correzioni proposte che non si leggono - vanno fra gli AVVISO, perche' la persona li senta
    la consegna in _OUT: il testo, il PDF, le figure che il testo mostra e il certificato (consegna.py),
        a controllo pronto e a ogni giro di risposte, anche con i punti aperti; finche' il documento non e'
        verificato la consegna porta accanto al testo NON-VERIFICATO.md, e la riga che la annuncia lo dice. Una consegna che non
        si scrive, o che un lancio interrotto non fa in tempo a scrivere, la rifa' il lancio dopo
    le correzioni libere: una che il registro porta e il testo no, o che la persona ritira con controllo.py correggi,
        quando il documento e' gia' al controllo, o e' chiuso; il lancio dopo la vede, rilancia
        verifica.py --aggiorna, che la porta nel .md, e poi il certificato o il controllo, e la consegna. Un
        controllo che aspetta la persona non si tocca: la sua fine, go.py controllato, fa lo stesso. Per un
        documento che aspetta i giudici o i lettori, il lancio che arriva al controllo rigenera il testo prima di
        prepararlo. Lo stesso per una voce del campione che la persona cambia in «ok» con controllo.py correggi
        --codice c:<id>: lo stato la conta ancora fra gli errori finche' verifica.py non gira, e il lancio dopo lo
        riscrive. E per un documento chiuso, o entrato in coda gia' verificato, il cui testo la persona corregge dopo, con
        riscrivi.py: il suo «sì» rifa' subito il certificato e la consegna, e se non ci riesce il certificato porta
        l'impronta del testo di prima, e li rifa' il lancio dopo. Lo stesso se la persona ci ripensa e annulla un «sì», anche uno che non aveva cambiato il testo: le voci
        che tornano aperte riportano il documento al controllo, che si puo' anche finire subito, con go.py controllato
Un documento verificato resta verificato, anche con una versione nuova dei programmi: la coda non lo ricontrolla. Se pero' una
verifica lanciata dopo la chiusura ci ha trovato dei punti, o una lettura delle pagine e' arrivata dopo, stato e un AVVISO lo dicono, con il
comando che lo porta alla persona se lei lo vuole guardare, go.py riguarda.

Che cosa stampa. Poche righe, perche' chi lancia non debba leggere altro:
    <documento>: <che cosa e' successo>
    SERVE modelli - ...     i due modelli da far scegliere alla persona, al primo lancio, o uno che non risponde: finche'
                            non sono scelti non parte niente, salvo il certificato e la consegna di un documento chiuso
                            che la persona ha corretto dopo
    SERVE prova - ...       i file da dare ai sub-agent perche' dicano con quale modello girano
    SERVE giudici - ...     i file da dare ai giudici, uno per sub-agent
    SERVE rilettura - ...   i file da dare a chi rilegge il testo sulle pagine, uno per sub-agent
    SERVE controllo - ...   un documento pronto per il controllo in chat: la riga da dire alla persona, e i
                            comandi interi con cui la sessione lo fa
    SERVE nomi - ...        l'elenco dei nomi da far confermare
    ERRORE - ...            un documento fermo: gli altri vanno avanti
    AVVISO - ...            qualcosa che chi lancia deve sapere, e che non ha fermato nessun documento:
                            un PDF che resta nella porta, una figura che manca, una consegna che non si
                            scrive, una risposta della persona che non si e' registrata, un documento verificato in
                            cui una verifica successiva ha trovato dei punti. Quale delle due
                            righe sia dice chi si e' fermato, e non una coda.
    POI - ...               che cosa lanciare quando cio' che SERVE e' fatto
    FINITO PER ORA - ...    la coda aspetta solo la persona
Le righe ERRORE e AVVISO vengono dopo tutte le altre, e prima della sola riga POI o FINITO PER ORA, che chiude:
sono cio' che la persona deve sentire, e in mezzo alle righe dei documenti si perderebbero.
Il resto - i comandi lanciati e la loro uscita - sta in _controllo/go-<data>.log.
"""
import argparse
import collections
import contextlib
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
from luoghi import COPIE, INGRESSO, LAVORO, ORIGINE, USCITA  # noqa: E402
import certificato  # noqa: E402
import consegna  # noqa: E402
import modelli  # noqa: E402
import notte  # noqa: E402
import persona  # noqa: E402
import rilettura as rilettura_py  # noqa: E402

# quante immagini legge un giudice in un lotto: i lotti si contano da soli
PER_GIUDICE = 120
# dopo quanti minuti dalla richiesta le letture che mancano si chiedono di nuovo; quelle dei giudici SOLLECITI volte, quelle dei lettori come
# dice rilettura.LANCI
ATTESA_GIUDICI = 40
SOLLECITI = 2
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
PROGRAMMI_DELLA_SESSIONE = ("go.py", "controllo.py", "riscrivi.py", "candidati.py")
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


def regola_della_copia(lavoro) -> str:
    """La regola che lascia correggere senza chiedere la copia del .md di ogni documento, quella che riscrivi.py apri scrive, e
    nessun altro file. Claude Code vuole un percorso intero con due barre davanti, e quello di Windows con il disco come una
    cartella: «//c/dati/…»."""
    p = lavoro.as_posix()
    return f"Edit(/{'/' + p[0].lower() + p[2:] if p[1:2] == ':' else p}/**/_raw/in-correzione*.md)"


def permessi(cartella: Path | None = None, python: str | None = None, programmi: Path | None = None) -> int:
    """Scrive le regole di regole_dei_permessi, e quella della copia da correggere, in .claude/settings.local.json della cartella di VerbatiMD, il file dei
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
    regole = regole_dei_permessi(python, cartella, programmi) + [regola_della_copia(Path(LAVORO).resolve())]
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
    print(f"e corregge senza chiedere la copia del .md di ogni documento, _raw/in-correzione.md, in {LAVORO}")
    print("Le regole valgono per le sessioni aperte dopo questo comando.")
    return 0


class Fermo(Exception):
    """Un passo non e' riuscito: il documento si ferma, e gli altri vanno avanti."""


def adesso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def scrivi_json(f: Path, dati) -> None:
    """Accanto e poi al suo posto, con la sostituzione che riprova: un file tenuto per un istante non ferma."""
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = persona.accanto(f)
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

    def cambia(self, passo: str, **campi) -> None:
        """Alcuni campi di un passo, con gli altri che restano com'erano."""
        self.segna(passo, **{**(self.passi().get(passo) or {}), **campi})

    def togli_da(self, passo: str, campo: str) -> None:
        """Un campo solo di un passo, se c'e'."""
        d = self._leggi()
        if (d["passi"].get(passo) or {}).pop(campo, None) is not None:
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
    da_approvare, da_leggere = notte.resta_della_rilettura(s)
    return (detto + (f"; {da_approvare} correzioni della rilettura da approvare" if da_approvare else "")
            + (f"; {da_leggere} paragrafi da rileggere sulle pagine" if da_leggere else ""))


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
        self.da_consegnare: dict[Path, tuple[str, bool]] = {}  # i documenti da consegnare, uno per cartella, perche' un libro ha piu' sezioni; e se il testo di chi riceve resta com'e'
        self.non_preparate: set[str] = set()  # i documenti le cui pagine questo lancio non ha saputo preparare: ci riprova il prossimo
        self.non_registrate: dict[str, int] = {}  # le consegne le cui letture non si sono registrate, ognuna con quanto aveva: lo stesso
        self.non_entrate: set[str] = set()  # i documenti il cui testo non prende le correzioni gia' decise: ci riprova il prossimo lancio, e non ogni pausa di questo
        self.riprova = False   # la persona ha chiesto di ritentare cio' che si era fermato

    def di(self, u: Unita | None, testo: str) -> None:
        print((f"{u.etichetta}: " if u else "") + testo, flush=True)

    def corri(self, u: Unita, passo: str, script: str, *argomenti: str, grave: bool = True) -> tuple[bool, str]:
        ok, uscita = notte.esegui(script, *argomenti, registro=self.registro)
        # la persona ha risposto mentre la verifica lavorava: lei non ha scritto niente, e rilanciata legge il registro nuovo
        for _ in range(persona.ALTRE_VOLTE if script == "verifica.py" else 0):
            if ok or persona.Registro.CAMBIATO not in uscita:
                break
            time.sleep(1)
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


def non_nativo(pdf: Path) -> str:
    """Perche' il testo di questo PDF non si potra' verificare, o niente. Si dice appena il PDF arriva, prima della lettura
    che occupa la macchina: dopo, la persona lo scoprirebbe da un punto aperto per ogni paragrafo. Una pagina bianca, o una
    tavola, non fanno una scansione."""
    import nomi
    try:
        vuote, tutte = nomi.pagine_senza_testo(pdf)
    except Exception:  # noqa: BLE001 - un PDF che non si apre qui si dira' alla lettura
        return ""
    if not vuote or vuote < tutte and (vuote < 2 or vuote < 0.2 * tutte):
        return ""
    return (f"non e' un PDF nativo: {'nessuna pagina porta' if vuote == tutte else f'{vuote} pagine su {tutte} non portano'} testo, come in "
            f"una scansione. La verifica confronta il .md con il testo del PDF, e li' ogni paragrafo resta da guardare a mano: se c'e' un PDF "
            f"con il testo, conviene quello")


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
        persona.riprova(pdf.rename, cartella / f"{nome}.pdf")
    except OSError:
        # una cartella vuota che resta si prenderebbe il nome, e al giro dopo il documento ne avrebbe un altro
        with contextlib.suppress(OSError):
            persona.riprova(cartella.rmdir)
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
            persona.riprova(mezza.rename, g.lavoro / nome)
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


def sistema_sciolti(g: Giro, rinomina: bool, confermati: bool, riprova: bool = False) -> bool:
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
                if perche := non_nativo(pdf):
                    g.avvisi.append(f"`{nome}`: {perche}")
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
            if perche := non_nativo(pdf):
                g.avvisi.append(f"`{pdf.name}`: {perche}")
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
                       f"{comando(g.lavoro, g.ingresso, g.uscita)} avanti --rinomina --nomi-confermati"
                       + (" --riprova" if riprova else "") + chr(10)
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


def elenco(g: Giro, solo: str | None = None, sezione: str | None = None) -> list[Unita]:
    """Le cose da lavorare: i documenti della coda, e di un libro le sue sezioni, come le conta notte.py; con sezione,
    la sola sezione con quel nome."""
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
                elif sezione is None or nome == sezione:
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
    poter tornare a prima dei giudici, o di cio' che le regole portano da se'. Senza la copia non si applica."""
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
        raise Fermo(f"la copia prima di correggere il testo non si scrive ({type(e).__name__}: {e})") from None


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


def regole_nel_testo(u: Unita, g: Giro) -> None:
    """Le correzioni che le regole hanno deciso, nel testo prima che i lettori lo leggano. Di solito ce le portano i verdetti dei giudici; se i giudici non
    hanno niente da leggere, o non si applica niente, entrerebbero al primo «sì» della persona: i paragrafi cambierebbero sotto le proposte dei lettori, che
    non li ritroverebbero piu'."""
    if "rilettura" in u.passi() or u.stato().get("riga", "").startswith("verificato"):
        return
    try:
        righe = persona.Registro(u.raw / f"registro{u.suf}.csv").righe
    except persona.FuoriForma:   # lo dice la verifica
        return
    if any(r.get("stato") == "visto" and (r.get("esito") or "").strip().lower() == "correggi" for r in righe):
        copia_prima_di_scrivere(u, g)
        ok, _ = g.corri(u, "correzioni delle regole nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna", grave=False)
        if not ok:
            g.avvisi.append(f"`{u.etichetta}`: le correzioni delle regole non sono entrate nel testo prima della rilettura: entrano al primo «sì» della persona, e i "
                            f"paragrafi che cambiano si rileggono")


def richiesta_rilettura(u: Unita, file: list[Path]) -> str:
    """Ogni file con il nome del sub-agent che lo legge: la prima lettura e la seconda hanno ognuna il suo. Il modello che il mandato di
    quel sub-agent porta adesso si scrive nella consegna, perche' e' lui che legge: quando le letture si registrano, nel mandato puo'
    esserci gia' un'altra scelta della persona."""
    f_elenco = file[0].parent / "elenco.json"
    try:
        elenco = rilettura_py.elenco_di(file[0].parent)   # in una copia del lavoro i lettori scrivono nella copia
        di = {x["file"]: x for x in elenco["lettori"]}
    except (OSError, ValueError, KeyError, TypeError):
        elenco, di = None, {}
    righe = []
    for f in file:
        x = di.get(f.name, {})
        chi = rilettura_py.LETTORI[(x.get("lettura", 1) - 1) % len(rilettura_py.LETTORI)]
        x["modello"] = modelli.nel_mandato(chi)
        righe.append(f"  {chi}: {f}")
    if elenco:
        scrivi_json(f_elenco, elenco)
    return (f"SERVE rilettura - {u.etichetta}: lancia in background un sub-agent per ognuno di questi {len(file)} file, quello nominato "
            f"accanto, dandogli il solo percorso:\n" + "\n".join(righe))


def che_cosa_manca(u: Unita) -> dict:
    """Che cosa manca della rilettura (rilettura.che_cosa_manca). Di un documento con il certificato, che si era chiuso con il campione rivisto,
    niente: non si rilegge da capo, e torna alla persona per i soli punti che lo hanno riaperto."""
    c = u.stato().get("campione") or {}
    if c.get("estratti") and c.get("rivisti") == c["estratti"] and (u.cart / f"certificato{u.suf}.md").is_file():
        return {"restano": 0, "da_uno": 0, "da_chiedere": 0, "mai_chiesti": 0, "lettori": [], "nessuna": False}
    try:
        return rilettura_py.che_cosa_manca(u.raw, u.suf, u.md())
    except ValueError as e:
        raise Fermo(f"rilettura: {e}") from None


def quanto_e_arrivato(cartella: Path) -> int:
    """Quanto hanno scritto i lettori di una consegna, in byte."""
    return sum(f.stat().st_size for f in (cartella / "letture").glob("*"))


def consegne_aperte(ri: dict) -> dict[str, int]:
    """Le consegne da cui puo' ancora arrivare qualcosa, ognuna con quanto se n'e' gia' preso, in byte. Una coda di prima ne teneva una sola."""
    if "aperte" in ri:
        return dict(ri["aperte"])
    presi = ri.get("arrivati") if ri.get("applicata") else 0
    return {ri["cartella"]: presi} if ri.get("cartella") and presi is not None else {}


def le_aperte(u: Unita) -> list[tuple[str, Path, int]]:
    """Le consegne aperte che ci sono: com'e' scritta, dove sta, e quanto se n'e' preso. Una rimasta nel lavoro da cui questo e' copiato non conta: i
    paragrafi si chiedono da capo."""
    out = []
    for scritta, presi in consegne_aperte(u.passi().get("rilettura") or {}).items():
        with contextlib.suppress(Fermo):
            cartella = nel_lavoro(u.cart.parent, scritta)
            if (cartella / "elenco.json").is_file():
                out.append((scritta, cartella, presi))
    return out


def arrivate(u: Unita) -> list[tuple[str, Path, int]]:
    """Le consegne in cui i lettori hanno scritto qualcosa che non e' ancora nel conto."""
    return [x for x in le_aperte(u) if quanto_e_arrivato(x[1]) > x[2]]


def da_registrare(u: Unita, g: Giro) -> list[tuple[str, Path, int]]:
    """Le consegne arrivate che questo lancio registra: una che non gli e' riuscita no, finche' un lettore non vi scrive dell'altro."""
    return [x for x in arrivate(u) if quanto_e_arrivato(x[1]) > g.non_registrate.get(x[0], 0)]


def registra_letture(u: Unita, g: Giro) -> None:
    """Le letture arrivate entrano nel conto, e lo stato si rifa'. Una consegna a cui manca un lettore resta aperta, con quanto se n'e' preso: cio' che
    arriva dopo si riconosce da li'. Il passo si segna per ultimo: se la verifica non riesce, --riprova trova la consegna ancora da registrare, e
    registrarla due volte non la conta due volte. Letture che non si registrano ci sono: non si richiedono (chiedi_letture), e ci riprova il prossimo lancio. Se
    nemmeno lui ci riesce non e' un caso, e il documento e' fermo: lo dice una riga ERRORE, e --riprova, dopo averci riprovato, le lascia dove sono e le richiede."""
    for scritta, cartella, _ in da_registrare(u, g):
        quanto, mancano = quanto_e_arrivato(cartella), rilettura_py.manca(cartella)
        ok, uscita = g.corri(u, "rilettura", "rilettura.py", "applica", str(cartella), grave=False)
        if ok:
            g.corri(u, "stato dopo la rilettura", "verifica.py", str(u.pdf), *u.arg(), "--riapri")
            detto = next((x for x in reversed(uscita.splitlines()) if x.startswith("RILETTURA - ")), "RILETTURA - letture registrate")
            g.di(u, "testo riletto sulle pagine: " + detto[len("RILETTURA - "):])
        else:
            g.non_registrate[scritta] = quanto
        ri = u.passi().get("rilettura") or {}
        aperte, guaste = consegne_aperte(ri), dict(ri.get("guaste") or {})   # guaste, quelle che un altro lancio non ha saputo registrare
        if not ok and scritta not in guaste:
            guaste[scritta] = quanto
            g.avvisi.append(f"`{u.etichetta}`: le letture di {cartella.name} non si sono registrate, e cio' che dicono non e' entrato: ci sono, e ai lettori non si richiedono; ci riprova il prossimo lancio")
        elif not ok and g.riprova:
            aperte.pop(scritta, None)
            guaste.pop(scritta)
            rilettura_py.chiedi_da_capo(u.raw, u.suf)
            g.di(u, f"le letture di {cartella.name} non si registrano nemmeno adesso: restano dove sono, e ai lettori si richiedono")
        elif not ok:
            perche = next((x.strip() for x in reversed(uscita.splitlines()) if x.strip()), "il programma non dice perche'")[-300:]
            g.problemi.append(f"`{u.etichetta}`: le letture di {cartella.name} ci sono, e non si registrano: {perche}. Senza, il documento non arriva a «verificato». Ogni lancio ci riprova; se la "
                              f"ragione resta, si richiedono ai lettori con: {comando(u.cart.parent, g.ingresso, g.uscita)} avanti --solo \"{u.cart.name}\""
                              + (f' --nome "{u.nome}"' if u.nome else "") + " --riprova")
        if ok:
            aperte.pop(scritta, None)
            guaste.pop(scritta, None)
            aperte |= {scritta: quanto} if mancano else {}
            # quando ogni paragrafo ha le sue due letture, cio' che un altro lettore sta ancora scrivendo non serve piu'
            aperte = aperte if che_cosa_manca(u)["restano"] else {}
        u.togli_da("rilettura", "guaste")
        u.cambia("rilettura", applicata=True, aperte=aperte, **({"guaste": guaste} if guaste else {}))


def chiedi_letture(u: Unita, g: Giro, intanto: bool = False) -> bool:
    """Le letture che mancano vanno ai lettori, ognuna al suo. Dice se il documento le aspetta prima di andare alla persona: aspetta quelle dei paragrafi
    che nessuno ha letto, la prima volta che si chiedono, e anche la seconda se nessuno ha ancora letto niente, perche' lei non avrebbe una correzione
    da cui cominciare. Una lettura che manca dopo si chiede di nuovo, al solo lettore che non l'ha data, mentre la persona comincia da quelle che ci
    sono; intanto, che la persona ha gia' il controllo davanti. Un passo che non riesce non ferma il documento: va alla persona con i soli punti
    della verifica, e si dice. Se una lettura e' arrivata e non e' ancora nel conto, perche' non si e' registrata o perche' la persona ha il controllo davanti, non
    si chiede niente: i suoi paragrafi sembrano mai letti, e non lo sono."""
    manca = che_cosa_manca(u)
    if not manca["da_chiedere"] or arrivate(u):
        return False
    base, n = f"rilettura-{u.cart.name}{u.suf}", 1
    while (g.controllo / f"{base}-{n}").exists():
        n += 1
    cartella = g.controllo / f"{base}-{n}"
    ok, uscita = g.corri(u, "rilettura", "rilettura.py", "prepara", str(cartella), str(u.pdf), *u.arg(), grave=False)
    m = re.search(r"^RILETTURA - paragrafi: (\d+), lettori: (\d+)", uscita, re.M)
    if not ok or not m:
        g.non_preparate.add(u.etichetta)
        u.cambia("rilettura", applicata=True)   # il passo c'e', e dice al prossimo lancio che la rilettura e' cominciata e non finita
        g.avvisi.append(f"`{u.etichetta}`: le pagine da rileggere non si sono preparate, e alla persona arrivano i soli punti della "
                        f"verifica; ci riprova il prossimo lancio")
        return False
    if int(m.group(1)) == 0:
        return False
    aspetta = (manca["mai_chiesti"] > 0 or manca["nessuna"]) and not intanto
    u.segna("rilettura", cartella=str(cartella), richiesti=adesso(), aperte={**consegne_aperte(u.passi().get("rilettura") or {}), str(cartella): 0},
            **({} if aspetta else {"applicata": True}))
    g.serve.append(richiesta_rilettura(u, [cartella / f"lettore-{L}.md" for L in range(1, int(m.group(2)) + 1)]))
    g.di(u, f"rilettura: {m.group(1)} paragrafi da rileggere sulle pagine, {m.group(2)} lettori"
            + ("" if manca["mai_chiesti"] else ": nessuno ha risposto, e si chiede di nuovo" if manca["nessuna"] else
               ": una lettura e' mancata, e si chiede di nuovo al solo lettore che non l'ha data" + ("" if intanto else "; intanto il documento va avanti")))
    return aspetta


def rilettura(u: Unita, g: Giro) -> bool:
    """Il passo della rilettura: dice se si puo' andare al controllo della persona. Ogni paragrafo vuole due letture, di due modelli diversi, o quella
    della persona che ne approva il testo (rilettura.py)."""
    if u.stato().get("riga", "").startswith("verificato"):
        return True
    # si aspetta finche' un lettore chiesto da poco scrive, salvo che un'altra consegna sia finita nel frattempo
    if aspetta_rilettura(u) and (chiesta_ora(u, g) or sta_leggendo(u, g.attesa) and all(rilettura_py.manca(c) for _, c, _ in da_registrare(u, g))):
        return False
    registra_letture(u, g)
    return not chiedi_letture(u, g)


def cominciato(u: Unita) -> bool:
    """La persona ha gia' cominciato il controllo del documento; vero anche se non si sa, perche' allora il controllo resta suo."""
    try:
        return rilettura_py.controllo_cominciato(rilettura_py.C.Doc(u.pdf, u.nome))
    except (OSError, ValueError, SystemExit):
        return True


def sta_leggendo(u: Unita, minuti: float) -> bool:
    """A un lettore, chiesto da poco, manca ancora qualcosa da scrivere."""
    try:
        return not scaduta((u.passi().get("rilettura") or {}).get("richiesti", ""), minuti) and any(rilettura_py.manca(c) for _, c, _ in le_aperte(u))
    except Fermo:
        return False


def chiesta_ora(u: Unita, g: Giro) -> bool:
    """Una lettura del documento l'ha chiesta questo lancio."""
    return any(f"{c}{os.sep}" in x for _, c, _ in le_aperte(u) for x in g.serve)


def il_controllo_e_suo(u: Unita, pg: dict) -> bool:
    """La persona ha davanti il controllo del documento, e l'ha cominciato: cio' che i lettori scrivono si prende alla sua fine."""
    return aspetta_la_persona(pg) and cominciato(u)


def aspetta_l_altro(u: Unita, minuti: float) -> bool:
    """Un documento gia' andato avanti aspetta la lettura che gli mancava, e il suo controllo si rifa' quando arriva."""
    try:
        p = u.passi()
    except Fermo:
        return False
    pg = p.get("pagina")
    return "errore" not in p and pg is not None and not pg.get("chiuso") and sta_leggendo(u, minuti) and not il_controllo_e_suo(u, pg)


def lettura_da_fare(u: Unita, g: Giro) -> bool:
    """Di un documento gia' andato avanti, e non verificato, e' arrivata una lettura che mancava, o se ne puo' chiedere una. Mentre un lettore sta
    ancora scrivendo si prende solo una consegna finita. Un documento che non e' mai stato riletto non e' di qui."""
    p = u.passi()
    if "pagina" not in p or "rilettura" not in p or p["pagina"].get("chiuso") or u.stato().get("riga", "").startswith("verificato"):
        return False
    nuove, suo = da_registrare(u, g), il_controllo_e_suo(u, p["pagina"])
    if sta_leggendo(u, g.attesa):
        return not suo and any(not rilettura_py.manca(c) for _, c, _ in nuove)
    return bool(nuove) and not suo or u.etichetta not in g.non_preparate and not arrivate(u) and bool(che_cosa_manca(u)["da_chiedere"])


def lettori_fermi(u: Unita, g: Giro) -> str:
    """Cio' che si dice alla persona di un documento a cui un lettore non ha dato la sua lettura tutte le volte che gli si e' chiesta: la coda li' si ferma,
    non lo chiede piu' da se', e il documento non si chiude. Niente se non e' cosi'."""
    try:
        p = u.passi()
        if ("errore" in p or "pagina" not in p or p["pagina"].get("chiuso") or u.stato().get("riga", "").startswith("verificato")
                or chiesta_ora(u, g) or sta_leggendo(u, g.attesa)):
            return ""
        manca = che_cosa_manca(u)
    except Fermo:
        return ""
    if not manca["restano"] or manca["da_chiedere"] or arrivate(u):
        return ""
    quali = [(("il primo lettore", "giudici"), ("il secondo lettore", "secondo"))[n - 1] + (modelli.nel_mandato(rilettura_py.LETTORI[n - 1]),) for n in manca["lettori"]]
    chi, c = " e ".join(f"{x} ({m})" for x, _, m in quali), comando(u.cart.parent, g.ingresso, g.uscita)
    questo = f'--solo "{u.cart.name}"' + (f' --nome "{u.nome}"' if u.nome else "")
    return (f"`{u.etichetta}`: {chi} non {'hanno' if len(quali) > 1 else 'ha'} dato la lettura che manca a {manca['restano']} paragrafi, "
            f"chiesta {rilettura_py.LANCI} volte. Ogni paragrafo ne vuole due, di modelli diversi: senza, il documento non arriva a «verificato», e la coda non "
            f"la chiede piu' da se'. Se e' stato un caso, una sessione chiusa o il limite d'uso, si riprova con: {c} avanti {questo} --riprova. Se il modello "
            f"non risponde, prima se ne sceglie un altro con: {c} modelli {' '.join(f'--{x} <modello> <effort>' for _, x, _ in quali)}")


def torna_ai_lettori(u: Unita, p: dict) -> None:
    """Il documento torna prima del controllo, perche' il testo si rilegga, o perche' una lettura e' arrivata. Un controllo che la persona ha davanti
    resta sospeso: se lei lo comincia mentre i lettori leggono, e' suo."""
    if aspetta_la_persona(p["pagina"]):
        u.segna("sospesa", **p["pagina"])
    u.togli("pagina")


def torna_alla_persona(u: Unita, p: dict) -> None:
    """La persona ha cominciato un controllo sospeso mentre i lettori leggevano: rifarlo metterebbe da parte le sue risposte. Torna suo,
    com'era, e cio' che i lettori hanno scritto si prende alla fine."""
    u.segna("pagina", **p["sospesa"])
    u.togli("sospesa")
    u.cambia("rilettura", applicata=True)


def rilettura_non_finita(u: Unita) -> str:
    """Cio' che si aggiunge alla riga di un documento andato avanti con dei paragrafi a cui manca una lettura; niente se non ce n'e'."""
    try:
        pg, ri = u.passi().get("pagina") or {}, u.passi().get("rilettura") or {}
        manca = {"restano": 0} if u.stato().get("riga", "").startswith("verificato") else che_cosa_manca(u)
        leggono = sta_leggendo(u, ATTESA_GIUDICI)
    except Fermo:
        return ""
    if not manca["restano"]:
        return ""
    nessuno = manca["restano"] - manca["da_uno"]
    quanti = " e ".join(x for x in (f"{nessuno} paragrafi che nessuno ha letto sulle pagine" if nessuno else "", f"{manca['da_uno']} paragrafi che ha letto un lettore solo"
                                    if manca["da_uno"] else "") if x)
    quando = ("si riprende a controllo finito" if manca["da_chiedere"] and il_controllo_e_suo(u, pg) else
              f"la lettura che manca e' chiesta dalle {ri.get('richiesti', '?')[11:16]}" if leggono else
              "si riprende con il prossimo go.py avanti" if manca["da_chiedere"] else "il lettore che manca non ha risposto")
    return f"; la rilettura non e' finita: {quanti}, e {quando}"


# quante voci ha il controllo, come controllo.py prepara lo dice: le parti A, B e C del file del controllo, e la parte D,
# le correzioni proposte dai giudici o dal lettore delle formule, che revisione.py prepara; e T, le correzioni che la
# rilettura ha gia' scritto
VOCI_DEL_CONTROLLO = re.compile(r"\(A (\d+), B (\d+), C (\d+)(?:, D (\d+))?(?:, T (\d+))?\)")


def aspetta_la_persona(pg: dict) -> bool:
    """Il documento e' al controllo della persona, che non e' finito: il controllo in chat, o lo stato di una coda di
    prima con il file di una pagina del controllo, che passa alla chat dallo stesso file del controllo. Un documento
    arrivato al controllo senza voci da chiedere non aspetta nessuno."""
    return bool(pg.get("chat") or pg.get("file")) and not pg.get("chiuso")


def al_controllo(u: Unita, g: Giro) -> None:
    """Il documento arriva al controllo della persona: il file del controllo si scrive, e se ha voci da chiedere - i
    punti aperti, i caratteri del PDF, il campione, le correzioni proposte della parte D - il documento aspetta il
    controllo in chat. Gli avvisi di prepara vanno fra gli AVVISO."""
    if u.stato().get("riga", "").startswith("verificato"):
        # la rilettura che non ha trovato niente da correggere chiude il documento qui; uno entrato gia' verificato ha il suo certificato
        da_scrivere = bool((u.passi().get("rilettura") or {}).get("applicata")) or corretto_dopo(u, {"chiuso": True})
        if da_scrivere:
            g.corri(u, "certificato", "certificato.py", str(u.pdf), *u.arg())
        u.segna("pagina", voci=0, chiuso=True)
        g.di(u, "verificato; il certificato e' scritto accanto al .md" if da_scrivere else "verificato: niente da chiedere alla persona")
        return
    _, uscita = g.corri(u, "controllo", "controllo.py", "prepara", str(u.pdf), *u.arg())
    for riga in uscita.splitlines():
        if riga.startswith("AVVISO - "):
            g.avvisi.append(f"`{u.etichetta}`: {riga[len('AVVISO - '):]}")
    m = VOCI_DEL_CONTROLLO.search(uscita)
    if not m:
        # contare zero voci chiuderebbe il controllo senza che la persona abbia visto niente
        raise Fermo("controllo: controllo.py prepara non ha detto quante voci ha scritto")
    # le correzioni proposte, della parte D, si chiedono in chat come le altre voci
    voci = sum(int(x or 0) for x in m.groups())
    if voci == 0:
        u.segna("pagina", voci=0)
        g.di(u, niente_da_chiedere(u) + rilettura_non_finita(u))
        return
    u.segna("pagina", chat=True, voci=voci, riga=f"{u.etichetta}: {u.conti()}; {voci} voci da guardare")
    g.sveglia = True
    g.di(u, f"pronto per il controllo in chat: {voci} voci")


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


def libere_applicate(u: Unita) -> set:
    """Gli id delle correzioni libere che pdf2md ha applicato all'ultimo giro, senza le ritirate: come le legge
    verifica.Verifica.libere_applicate. Un registro che manca o non si legge, o un esito che non si legge, non ne
    danno nessuna, come per la verifica: nel verso prudente, una voce legata resta un errore."""
    f = u.raw / f"correzioni-libere-esito{u.suf}.json"
    if not f.is_file() or not (u.raw / f"correzioni-libere{u.suf}.json").is_file():
        return set()
    try:
        applicate = json.loads(f.read_text(encoding="utf-8-sig")).get("applicate", [])
        assert isinstance(applicate, list)
    except (OSError, ValueError, AttributeError, AssertionError):
        return set()
    ritirate, perche = libere_ritirate(u)
    if perche:
        return set()
    return {i for i in applicate if isinstance(i, str)} - ritirate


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
        try:
            aspetta = ", ".join(cose_da_fare(u.stato()) or ())
        except Fermo:
            aspetta = ""
        return "niente da chiedere alla persona" + (f", e il documento non e' verificato: {aspetta} (lo dice per esteso _raw/verifica{u.suf}.md)" if aspetta else "")
    return (f"niente da chiedere alla persona sulle voci, ma {len(non_applicate)} correzioni libere non entrate nel "
            f"testo tengono il documento non verificato: la persona le ritira, e il testo si corregge con riscrivi.py "
            f"(gli AVVISO dicono come)")


def porta_dentro_le_libere(u: Unita, g: Giro) -> None:
    """Le correzioni libere confermate, o ritirate, e le voci del campione cambiate in «ok» o legate a una correzione
    libera gia' nel .md, mentre il documento era
    nella coda prima del controllo della persona - aspettava i giudici o i lettori -: si rigenera il testo con
    verifica.py --aggiorna prima di preparare il controllo, perche' il controllo e il «verificato» guardino il testo che
    la persona ha chiesto e il campione com'e'."""
    attese, perche = libere_da_applicare(u)
    if perche:
        g.avvisi.append(f"`{u.etichetta}`: {perche}: se una correzione libera aspetta di entrare nel testo non si sa")
        return
    campione = campione_da_ricontare(u)
    if attese or campione:
        g.corri(u, "correzioni libere nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna")
        g.di(u, (f"{len(attese)} correzioni libere confermate o ritirate" if attese else
                 f"{len(campione)} voci del campione cambiate in «ok» o legate a una correzione libera gia' nel .md")
                + " prima del controllo: il testo e lo stato si "
                f"sono riscritti con verifica.py --aggiorna")


def avvisa_libere_non_applicate(u: Unita, g: Giro) -> None:
    """Le correzioni libere che pdf2md non ha potuto applicare, una riga per ognuna: la persona le ha approvate e le
    crede nel testo, e finche' ce n'e' una il documento non e' verificato. Correggere il testo non basta, perche' la
    correzione resta nel registro: la persona la ritira, e il testo si corregge con riscrivi.py. La riga dice dove
    cercarla nel PDF - la pagina e la frase -, perche' non e' entrata e come si ritira. Un file che non si legge si
    dice: tacere vorrebbe dire che sono entrate tutte."""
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
                        f"ritira e la conferma della persona, e correggere il testo con riscrivi.py. L'anteprima "
                        f"del ritiro: {comando_correggi(u, '--codice', c.get('id', '?'), '--esito', 'ritira')}")


def comando_correggi(u: Unita, *argomenti: str) -> str:
    """Il comando di controllo.py correggi per questo documento, per intero, con il Python che gira e il percorso del
    programma: chi lo lancia sostituisce solo le parti fra «<>», il nome e la ragione della persona."""
    return (f'"{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{u.pdf}"'
            + (f' --nome "{u.nome}"' if u.nome else "") + ' --chi "<nome della persona>" ' + " ".join(argomenti)
            + ' --testo "<la ragione della persona>"')


def libere_da_applicare(u: Unita) -> tuple[list[str], str]:
    """Le correzioni libere del registro che pdf2md non ha ancora visto: non stanno ne' fra le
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
    come errori da studiare: la persona ne ha cambiato la risposta in «ok» con controllo.py correggi --codice c:<id>
    --esito corretto, o l'ha legata a una correzione libera gia' applicata con --libera, dopo l'ultimo giro della
    verifica. Lo stato si scrive solo quando verifica.py gira: senza rilanciarla,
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
    # «corretto»: un errore chiuso da una regola generale, che la verifica non conta fra gli errori. Una voce legata
    # a una correzione libera che pdf2md ha gia' applicato (controllo.py correggi --libera): la verifica la conta fra
    # gli errori corretti dalla persona al suo prossimo giro, e da li' estrae il giro nuovo del campione
    applicate = libere_applicate(u)
    return sorted(r["id"] for r in righe if r.get("id") in contati
                  and ((r.get("esito") or "").strip(" .!").lower() in persona.ESITI_OK_CAMPIONE
                       or (r.get("esito") or "").strip().lower() == "corretto"
                       or (r.get("correzione") or "").strip() in applicate))


def e_chiuso(u: Unita, pg: dict) -> bool:
    """La coda ha finito con il documento, perche' era verificato. Una versione di prima non segnava quello entrato in coda gia' verificato: lo
    dice allora lo stato, o, se una verifica successiva ci ha trovato qualcosa, il certificato."""
    if pg.get("chiuso") or not pg or aspetta_la_persona(pg):
        return bool(pg.get("chiuso"))
    try:
        return u.conti() == "verificato" or bool(certificato.riga_di_uno_verificato(u.cart / f"certificato{u.suf}.md"))
    except Fermo:
        return False


def corretto_dopo(u: Unita, pg: dict) -> bool:
    """Se un documento chiuso porta un testo che il suo certificato non descrive, perche' la persona lo ha corretto dopo con riscrivi.py:
    il certificato e la consegna sono allora di quello di prima."""
    if not e_chiuso(u, pg) or not u.md().is_file():
        return False
    try:
        return certificato.impronta_testo(u.md()) != certificato.impronta_descritta(u.cart / f"certificato{u.suf}.md")
    except (OSError, ValueError):
        return True   # un testo che non si legge non e' quello del certificato, e perche' non si legge lo dice la verifica


def tornata_indietro(u: Unita, pg: dict) -> bool:
    """Se la persona ha annullato un suo «sì», con riscrivi.py, dopo che il documento e' arrivato in fondo: lo riapre lei, anche quando il testo
    non e' cambiato e il certificato sembra ancora il suo. Conta quando l'annullamento comincia e quando finisce: se si e' interrotto, fra i due
    il documento puo' essersi richiuso con le voci ancora chiuse."""
    try:
        tempi = [str(x.get(k) or "") for x in rilettura_py.R.leggi_file(u.raw, u.suf).get("annullamenti", []) for k in ("quando", "finito")]
    except ValueError:
        return False   # che il file non si legge lo dice chi deve toccare il .md
    return bool(pg) and not aspetta_la_persona(pg) and max(tempi, default="") > str(pg.get("quando") or "")


def trovato_dopo(u: Unita, pg: dict) -> str:
    """Un documento verificato resta verificato, e la coda non lo riapre da se'. Cio' che si e' trovato dopo la chiusura - i punti di una
    verifica lanciata dopo, una lettura delle pagine arrivata tardi - si dice accanto, con il comando che lo porta alla persona se lei lo
    vuole guardare: tacendolo, resterebbe nei soli file di lavoro. Di un testo cambiato dopo non si dice: quello la coda lo riprende."""
    try:
        punti, tardiva = certificato.da_guardare(u.stato()), arrivate(u)
    except Fermo:
        return ""
    if not (punti or tardiva) or not e_chiuso(u, pg) or corretto_dopo(u, pg):
        return ""
    cose = [x for x in (punti and f"una verifica successiva ha trovato {punti}", tardiva and "una lettura delle pagine e' arrivata dopo la chiusura") if x]
    return (f"; {', e '.join(cose)}; se vuoi {'guardarli' if punti else 'guardarla'}: "
            f'{comando(u.cart.parent)} riguarda "{u.cart.name}"' + (f' --nome "{u.nome}"' if u.nome else ""))


def tieni_la_fine_del_controllo(u: Unita) -> None:
    """Un documento chiuso da una coda che non lo segnava: quando il suo controllo e' finito si scrive prima che il passo «pagina» cambi ora."""
    pg = u.passi().get("pagina") or {}
    if pg.get("chiuso") and "controllato" not in u.passi():
        u.segna("controllato", fine=pg.get("quando"))


# le cose da fare che la riga dello stato elenca, e che da sole non riaprono un documento che era chiuso: zero punti, e cio' che manca di una lettura o di un campione, che allora
# bastavano com'erano
NON_RIAPRE = re.compile(r"0 punti da guardare|testo da rileggere sulle pagine \(.*\)|nessun paragrafo da rileggere|(?:campione|chiusure dei giudici del campione) da rivedere \(.*\)")


def cose_da_fare(stato: dict) -> list[str] | None:
    """Cio' che la riga di uno stato non verificato elenca, senza quello che non riapre un documento chiuso; niente se la riga non lo dice. Dalla riga, e non da un conto per volta: la verifica vi
    scrive ogni ragione per cui il testo non e' a posto, anche quelle che nessun conto porta, come una correzione annullata che il testo ha ancora."""
    m = re.match(r"in corso \([^)]*\): (.+?)(?: \(\[rapporto\]\([^)]*\)\))?$", stato.get("riga") or "", re.S)
    return [x for x in re.split(r", (?=\d+ |il registro |testo |campione |chiusure |nessun )", m[1]) if not NON_RIAPRE.fullmatch(x)] if m else None


def che_cosa_aspetta(stato: dict) -> str:
    """Cio' per cui un documento non e' verificato, in poche parole: un punto, una voce che la persona ha riaperto, una correzione che il testo non porta. Una lettura che manca non conta: un
    documento chiuso con un lettore solo resta chiuso."""
    cose = cose_da_fare(stato)
    if cose is not None:
        return ", ".join(cose)
    c = stato.get("campione") or {}
    correzioni = sum(stato.get(k) or 0 for k in ("correzioni_da_applicare", "correzioni_non_applicate", "correzioni_libere_da_applicare", "correzioni_libere_non_applicate"))
    conti = ((c.get("da_richiedere"), "voci del campione da richiedere"), ((c.get("errori") or 0) + (c.get("giudici_errori") or 0), "errori del campione da correggere"),
             (correzioni, "correzioni che il testo non porta ancora"))
    return ", ".join(x for x in (certificato.da_guardare(stato), *(f"{n} {che}" for n, che in conti if n)) if x)


def aspetta_il_programma(stato: dict) -> bool:
    """Se di un documento non verificato manca soltanto cio' che verifica.py --aggiorna porta nel testo, o ne toglie, senza chiedere niente a nessuno."""
    cose = cose_da_fare(stato)
    return bool(cose) and all(x.endswith("con --aggiorna") for x in cose)


def con_le_loro_letture(u: Unita, prima: tuple[list[str], list[dict]]) -> bool:
    """Un paragrafo letto, che cambia soltanto per una correzione gia' decisa, resta letto: chi l'ha letto ha guardato la pagina, e che cosa e' cambiato dopo lo dichiara il registro. prima sono
    i paragrafi e la mappa di prima. Dice se qualche lettura e' passata al testo nuovo."""
    blocchi, elementi = rilettura_py.paragrafi_e_mappa(u.raw, u.suf, u.md())
    if len(blocchi) != len(prima[0]) or not rilettura_py.file_del(u.raw, u.suf).exists():
        return False
    dati, erano = rilettura_py.leggi(u.raw, u.suf), rilettura_py.chiavi(*prima)
    passate = {c: dati["letti"][erano[k]] for k, c in rilettura_py.chiavi(blocchi, elementi).items() if blocchi[k] != prima[0][k] and erano.get(k) in dati["letti"] and c not in dati["letti"]}
    if passate:
        dati["letti"].update(passate)
        rilettura_py.scrivi(u.raw, u.suf, dati)
    return bool(passate)


def porta_cio_che_sa(u: Unita, g: Giro) -> bool:
    """Di un documento a cui manca soltanto cio' che il programma sa fare da se' - portare nel testo la correzione di una regola fissa, che non chiede una persona, o toglierne una che lei ha
    annullato -, lo fa: se no resterebbe non verificato senza una voce da chiedere, e senza un lancio che lo riprenda. Il testo di adesso e' la fonte: vi entrano quelle correzioni sole, e non si
    rigenera dalla lettura con le regole di oggi. Dove c'e' anche una voce per la persona non si tocca niente: le regole entrano con la fine del suo controllo. Dice se l'ha fatto."""
    if not aspetta_il_programma(u.stato()):
        return False
    aspetta = che_cosa_aspetta(u.stato()).replace(" con --aggiorna", "")
    try:
        rilettura_py.R.segna_fonte(u.raw, u.suf, u.md())
    except (OSError, ValueError, KeyError) as e:
        g.avvisi.append(f"`{u.etichetta}`: {aspetta}, e nel testo non entrano ({type(e).__name__}: {e}): finche' restano fuori il documento non e' verificato")
        g.non_entrate.add(u.etichetta)
        return False
    copia_prima_di_scrivere(u, g)
    prima = rilettura_py.paragrafi_e_mappa(u.raw, u.suf, u.md())
    g.corri(u, "correzioni gia' decise nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna", "--riapri")
    if con_le_loro_letture(u, prima):
        g.corri(u, "stato con le letture di prima", "verifica.py", str(u.pdf), *u.arg(), "--riapri")
    if aspetta_il_programma(u.stato()):
        g.non_entrate.add(u.etichetta)
        g.avvisi.append(f"`{u.etichetta}`: {aspetta}: il programma ci ha provato, e il testo non le prende. Finche' e' cosi' il documento non e' verificato; che cosa non torna lo dice _raw/verifica{u.suf}.md")
    else:
        g.di(u, f"mancava soltanto cio' che il programma porta da se' ({aspetta}): adesso e' fatto")
    return True


def lasciato_a_meta(u: Unita, pg: dict) -> bool:
    """Un documento arrivato in fondo senza una voce per la persona, e non verificato, a cui manca soltanto cio' che il programma porta da se'."""
    return bool(pg) and not pg.get("chiuso") and not aspetta_la_persona(pg) and aspetta_il_programma(u.stato())


def riapri_per_le_libere(u: Unita, g: Giro) -> bool:
    """Un documento arrivato al controllo, o chiuso, con una correzione libera che la persona ha confermato dopo, o con
    una voce del campione che ha cambiato in «ok» dopo: la correzione sta nel registro e non nel testo, la risposta
    sta nel campione e non nello stato, e il documento non si dichiara ne' verificato su un testo che la persona ha
    chiesto di correggere ne' non verificato per un errore che ha tolto. Si rilancia verifica.py --aggiorna, che
    rigenera il .md con pdf2md, applica le correzioni e riscrive lo stato; se il documento e' verificato si riscrive
    il certificato, che porta l'impronta del testo, e si consegna; altrimenti il controllo si rifa'. Lo stesso per un documento chiuso su cui la
    persona e' tornata indietro, perche' un annullamento interrotto puo' aver lasciato nel testo la correzione ritirata; e, senza
    rigenerare il testo, per uno che ha corretto dopo. Se poi manca soltanto la correzione di una regola, entra da se' (porta_cio_che_sa), e cosi'
    in un documento che un lancio di prima ha lasciato li'. Un controllo che aspetta la persona non
    si tocca: la sua fine, go.py controllato, lancia lo stesso --aggiorna. Dice se il documento torna ai passi del
    controllo."""
    pg = u.passi().get("pagina") or {}
    attese, perche = libere_da_applicare(u)
    if perche:
        g.avvisi.append(f"`{u.etichetta}`: {perche}: se una correzione libera aspetta di entrare nel testo non si sa")
        return False
    campione = campione_da_ricontare(u)
    riscritto, ripensato = corretto_dopo(u, pg), tornata_indietro(u, pg)
    cambiato = bool(attese or campione or riscritto or ripensato)
    if not (cambiato or lasciato_a_meta(u, pg) and u.etichetta not in g.non_entrate) or aspetta_la_persona(pg):
        return False
    tieni_la_fine_del_controllo(u)
    if cambiato:
        g.corri(u, "correzioni libere nel testo" if attese or campione else "verifica del testo corretto", "verifica.py", str(u.pdf), *u.arg(),
                *(["--aggiorna"] if attese or campione or ripensato else []), "--riapri")
    if not porta_cio_che_sa(u, g) and not cambiato:
        return False
    if riscritto:
        g.di(u, "il certificato non e' del testo di adesso: certificato e consegna si rifanno")
    elif ripensato:
        g.di(u, "la persona e' tornata indietro su cio' che aveva approvato: il documento si riguarda")
    if attese:
        # confermate o ritirate, ognuna con il suo nome: dire confermata una correzione ritirata sarebbe falso
        g.di(u, f"{dette_le_libere(u, attese)[0]}, dopo l'ultimo giro: il testo si e' rigenerato con "
                f"verifica.py --aggiorna")
    if campione:
        g.di(u, f"{len(campione)} voci del campione cambiate in «ok» o legate a una correzione libera gia' nel .md "
                f"dopo l'ultimo giro ({', '.join(campione)}): lo "
                f"stato si e' riscritto con verifica.py --aggiorna")
    if u.stato().get("riga", "").startswith("verificato"):
        avvisa_libere_non_applicate(u, g)
        g.corri(u, "certificato", "certificato.py", str(u.pdf), *u.arg())
        u.segna("pagina", voci=0, chiuso=True)
        g.di(u, "verificato; il certificato e' riscritto accanto al .md")
        fuori(u, g)
        return False
    certificato_che_non_vale(u, g)
    u.togli("pagina")
    return True


def chiusi_e_cambiati(g: Giro, solo: str | None, sezione: str | None) -> None:
    """Il certificato e la consegna dei documenti chiusi che la persona ha corretto dopo, o su cui e' tornata indietro, di quelli a cui manca soltanto cio' che il programma porta da se', e di
    quelli che un altro lancio non ha potuto consegnare. Non hanno niente da far leggere: non aspettano che i modelli siano scelti, perche' intanto la consegna porterebbe il testo di prima, e il
    documento si direbbe verificato. Uno che non lo e' piu' torna al controllo quando la coda parte, e intanto chi riceve lo sa. Uno fermo per un errore non si tocca: lo ritenta --riprova."""
    unita = elenco(g, solo, sezione)
    for u in unita:
        try:
            p = u.passi()
            pg = p.get("pagina") or {}
            if "errore" in p or not (corretto_dopo(u, pg) or e_chiuso(u, pg) and tornata_indietro(u, pg) or lasciato_a_meta(u, pg)):
                continue
            if riapri_per_le_libere(u, g):
                g.di(u, f"non e' piu' verificato ({u.conti()}): torna al controllo quando i modelli sono scelti")
                fuori(u, g)
        except Exception as e:  # noqa: BLE001 - un documento che si ferma non ferma gli altri
            fermo(u, g, e)
    riprendi_le_consegne(unita, g)
    consegna_i_segnati(g)


def certificato_che_non_vale(u: Unita, g: Giro) -> None:
    """Un documento chiuso che torna al controllo ha ancora il certificato di prima, che lo dice verificato: si riscrive, e dice che cosa
    manca."""
    if certificato.riga_di_uno_verificato(u.cart / f"certificato{u.suf}.md") and u.conti() != "verificato":
        g.corri(u, "certificato", "certificato.py", str(u.pdf), *u.arg())


def aspetta_un_testo_nuovo(cart: Path) -> bool:
    """Se una sezione del documento e' segnata per una consegna in cui il suo testo cambia. Un file che non si legge non lo esclude."""
    for f in (cart / "_raw").glob("go*.json"):
        try:
            segno = json.loads(f.read_text(encoding="utf-8"))["passi"].get("consegna")
        except (OSError, ValueError, KeyError, AttributeError):
            return True
        if segno is not None and not segno.get("testo_fermo"):
            return True
    return False


def fuori(u: Unita, g: Giro, testo_fermo: bool = False) -> None:
    """Segna che il documento va consegnato: la consegna si fa dopo, con `consegna_i_segnati`. Un libro ha
    un'Unita per sezione e un documento solo, e la consegna prende la cartella intera: consegnarla appena
    la prima sezione arriva al controllo darebbe a chi riceve le altre sezioni com'erano prima delle loro
    correzioni, e ricopierebbe il PDF e tutte le figure una volta per sezione. Il segno sta anche fra i passi del documento, finche' la
    consegna non riesce: un file che chi riceve tiene aperto, o un lancio interrotto, non la fanno dimenticare. Con testo_fermo il
    testo che chi riceve ha gia' non si tocca; ma se un'altra sezione aspetta di consegnare il suo, che e' cambiato, vale lei: la consegna e' una, e toglie il segno a tutte."""
    testo_fermo = testo_fermo and not aspetta_un_testo_nuovo(u.cart)
    g.da_consegnare[u.cart] = (u.etichetta, testo_fermo and g.da_consegnare.get(u.cart, ("", True))[1])
    u.segna("consegna", **({"testo_fermo": True} if testo_fermo else {}))


def riprendi_le_consegne(unita: list[Unita], g: Giro) -> None:
    """I documenti che un altro lancio, o il «sì» della persona, ha segnato, e non ha potuto consegnare."""
    for u in unita:
        with contextlib.suppress(Fermo):
            if (segno := u.passi().get("consegna")) is not None and u.cart not in g.da_consegnare:
                fuori(u, g, bool(segno.get("testo_fermo")))


def togli_il_segno(cart: Path) -> None:
    """La consegna del documento e' riuscita: di un libro la segnava ogni sezione."""
    for f in sorted((cart / "_raw").glob("go*.json")):
        with contextlib.suppress(OSError, ValueError, KeyError):
            d = json.loads(f.read_text(encoding="utf-8"))
            if d["passi"].pop("consegna", None) is not None:
                scrivi_json(f, d)


def consegna_i_segnati(g: Giro) -> None:
    """La consegna dei documenti segnati, una volta per documento, quando il testo e' quello che la persona
    vedra' nel controllo. Si consegna anche con i punti aperti, perche' chi riceve possa leggere il lavoro com'e';
    ma un documento non verificato non si annuncia come consegnato e basta: la riga dice NON VERIFICATO, e
    accanto al testo la consegna scrive il file che lo dice a chi apre la cartella. Si riconsegna a ogni giro
    di risposte, perche' il testo e' cambiato. Una consegna che non si scrive non ferma il documento: il
    lavoro e' salvo nella sua cartella, si dice che la consegna manca, e il lancio dopo ci riprova."""
    for cart, (etichetta, testo_fermo) in list(g.da_consegnare.items()):
        try:
            dove, avvisi = consegna.consegna(cart, g.uscita, testo_fermo)
            togli_il_segno(cart)
            if (Path(dove) / consegna.NON_VERIFICATO).is_file():
                # di un libro si consegna la cartella intera: la sezione appena verificata puo' essere pronta, e le altre no
                g.di(None, f"{cart.name}: consegnato NON VERIFICATO in {dove}: " + ("il testo non e' pronto" if etichetta == cart.name else "non tutte le sezioni del libro sono verificate")
                     + f", e {consegna.NON_VERIFICATO} accanto al testo dice che cosa manca")
            else:
                g.di(None, f"{etichetta}: consegnato in {dove}")
            for a in avvisi:
                g.avvisi.append(f"`{etichetta}`: {a}")
        except (OSError, ValueError) as e:
            g.avvisi.append(f"`{etichetta}`: la consegna non si scrive ({type(e).__name__}: {e}): chi riceve ha ancora quella di prima, e ci riprova il prossimo lancio")
    g.da_consegnare.clear()


def scaduta(da: str, minuti: float) -> bool:
    try:
        return (datetime.datetime.now() - datetime.datetime.fromisoformat(da)).total_seconds() > minuti * 60
    except ValueError:
        return True


def da_rileggere_prima(u: Unita, p: dict) -> bool:
    """Un documento che una versione senza la rilettura ha portato fino alla persona, e che lei non ha ancora cominciato a
    controllare: il testo si rilegge prima, come in un documento nuovo. A controllo cominciato si rilegge alla sua fine."""
    return "rilettura" not in p and aspetta_la_persona(p["pagina"]) and not cominciato(u) and che_cosa_manca(u)["restano"] > 0


def avanza(u: Unita, g: Giro) -> None:
    """Tutti i passi che il documento puo' fare ora senza la scheda grafica, nell'ordine."""
    if u.etichetta in g.fermi:
        return
    p = u.passi()
    if "errore" in p or u.manca_lettura() or u.manca_seconda():
        return
    if "sospesa" in p and cominciato(u):
        torna_alla_persona(u, p)
        return
    if "pagina" in p:
        if da_rileggere_prima(u, p):
            # il .md l'hanno scritto i programmi di allora: si rifa' con le regole di adesso prima che qualcuno lo rilegga
            ok, _ = g.corri(u, "testo rifatto con i programmi di adesso", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna", grave=False)
            if not ok:
                g.avvisi.append(f"`{u.etichetta}`: il testo non si e' rifatto con i programmi di adesso, e si rilegge com'e'")
            torna_ai_lettori(u, p)
        elif lettura_da_fare(u, g):
            if il_controllo_e_suo(u, p["pagina"]):
                chiedi_letture(u, g, intanto=True)
                return
            torna_ai_lettori(u, p)
        elif not riapri_per_le_libere(u, g):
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
    regole_nel_testo(u, g)
    if not rilettura(u, g):
        return
    u.togli("sospesa")
    porta_dentro_le_libere(u, g)
    avvisa_libere_non_applicate(u, g)
    al_controllo(u, g)
    fuori(u, g)


def aspetta_giudici(u: Unita) -> bool:
    try:
        p = u.passi()
    except Fermo:
        return False
    return "errore" not in p and bool((p.get("giudici") or {}).get("cartella")) and "applica" not in p


def aspetta_rilettura(u: Unita) -> bool:
    try:
        p = u.passi()
    except Fermo:
        return False
    ri = p.get("rilettura") or {}
    return "errore" not in p and "pagina" not in p and bool(ri.get("cartella")) and "applicata" not in ri


def finita(u: Unita, g: Giro) -> bool:
    if u.etichetta in g.fermi:
        return True
    try:
        p = u.passi()
    except Fermo:
        return True
    # un documento al controllo a cui manca una lettura non e' finito: la coda la aspetta, e rifa' il controllo quando arriva
    return "errore" in p or "pagina" in p and not chiesta_ora(u, g) and not aspetta_l_altro(u, g.attesa)


def fermo(u: Unita, g: Giro, e: Exception) -> None:
    detto = str(e) if isinstance(e, Fermo) else f"{type(e).__name__}: {e}"
    g.fermi.add(u.etichetta)
    try:
        u.segna("errore", detto=detto)
    except (Fermo, OSError):
        pass
    # un altro avanti non lo riprende: chi legge la riga deve sapere come si riparte
    riparte = "" if "--riprova" in detto else (f'. Resta fermo finché non lo si fa ripartire. Quando la causa non c\'è più: {comando(u.cart.parent, g.ingresso, g.uscita)} avanti --solo "{u.cart.name}"'
                                               + (f' --nome "{u.nome}"' if u.nome else "") + " --riprova")
    # la riga ERRORE si dice in fondo, con le altre righe dei guai, prima della riga che chiude: in mezzo alle righe
    # dei documenti si perderebbe
    g.problemi.append(f"{u.etichetta}: {detto.rstrip('. ') if riparte else detto}{riparte}")


def comando_controllo(u: Unita, azione: str, *argomenti: str, programma: str = "controllo.py") -> str:
    """Un comando di controllo.py, o di riscrivi.py, per questo documento, per intero, con il Python che gira, il
    percorso del programma e la sezione: chi lo lancia sostituisce solo le parti fra «<>»."""
    return (f'"{sys.executable}" -I -B "{QUI / programma}" {azione} "{u.pdf}"'
            + (f' --nome "{u.nome}"' if u.nome else "") + "".join(" " + x for x in argomenti))


def voci_che_restano(u: Unita) -> str:
    """Quante correzioni gia' scritte e quante voci aspettano la persona adesso; niente se non si sanno contare. Fra le voci, quelle del
    file del controllo e le correzioni proposte dai giudici, la parte D, che si chiedono da un altro file."""
    try:
        d = rilettura_py.C.Doc(u.pdf, u.nome)
        n, voci = sum(p["stato"] == "da chiedere" for p in rilettura_py.leggi(u.raw, u.suf)["proposte"]), 0
        if d.file.exists():
            in_d = rilettura_py.C.punti_della_revisione(d)
            voci = len(in_d) + len(rilettura_py.C.voci_senza_risposta(d, in_d))
    except (OSError, ValueError, SystemExit):
        return ""
    return " e ".join(x for x in (f"{n} correzioni da approvare" if n else "", f"{voci} voci da guardare" if voci else "") if x)


def richiesta_controllo(u: Unita, pg: dict, lavoro: Path) -> str:
    """La riga di un documento che aspetta il controllo in chat: che cosa dire alla persona, e i comandi interi con
    cui la sessione fa il controllo, un messaggio alla volta. Le voci le chiede controllo.py; cio' che la persona dice
    sbagliato la sessione lo corregge nella copia del .md, e riscrivi.py lo mostra e, al «sì», lo fa entrare. La fine,
    go.py controllato, porta nel registro le risposte che restano, e rifa' lo stato e la consegna."""
    restano = voci_che_restano(u)
    # a chi comincia si dice anche se manca una lettura: alla fine del controllo il documento non si chiude finche' non arriva
    detto = f"{u.etichetta}: {restano}{rilettura_non_finita(u)}" if restano else pg.get("riga", u.etichetta)
    fine = f'{comando(lavoro)} controllato "{u.cart.name}"' + (f' --nome "{u.nome}"' if u.nome else "")
    comandi = [
        ("il messaggio", comando_controllo(u, "messaggio")),
        ("le parole della persona", comando_controllo(u, "risposta", "--impronta <impronta del messaggio>",
                                                      "--file <file con le sue parole>",
                                                      '--chi "<nome della persona>"')),
        ("la copia del .md da correggere", comando_controllo(u, "apri", programma="riscrivi.py")),
        ("il testo corretto, da mostrare", comando_controllo(u, "mostra", "--voci <codici delle voci, con la virgola>",
                                                             programma="riscrivi.py")),
        ("il «sì» al testo corretto", comando_controllo(u, "registra", '--chi "<nome della persona>"',
                                                        "--impronta <impronta del testo mostrato>",
                                                        programma="riscrivi.py")),
        ("per tornare al testo di prima", comando_controllo(u, "annulla", '--chi "<nome della persona>"',
                                                            programma="riscrivi.py")),
        ("una descrizione", comando_controllo(u, "rispondi", "--codice <codice>", "--esito descritto",
                                              "--file <file con le sue parole>", '--chi "<nome della persona>"')),
        ("il simbolo che la persona scrive", comando_controllo(u, "rispondi", "--codice <codice s:>",
                                                               "--esito sbagliato", "--file <file con il solo simbolo>")),
        ("a controllo finito, o quando la persona lo ferma", fine + ' --chi "<nome della persona>"'),
    ]
    return (f"SERVE controllo - {u.etichetta}: pronto per il controllo in chat. Di' alla persona: "
            f"«{detto}». I comandi del controllo:"
            + "".join(f"\n  {cosa}: {c}" for cosa, c in comandi))


def controlli_da_fare(unita: list[Unita], lavoro: Path) -> list[str]:
    """Le righe dei documenti che aspettano il controllo in chat, a ogni lancio finche' il controllo non finisce: lo stato
    sta sul disco, e una sessione nuova lo sente al primo lancio."""
    out = []
    for u in unita:
        try:
            pg = u.passi().get("pagina") or {}
        except Fermo:
            continue
        if aspetta_la_persona(pg) and pg.get("voci"):
            out.append(richiesta_controllo(u, pg, lavoro))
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
           ingresso: Path | None = None, uscita: Path | None = None, sezione: str | None = None) -> int:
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
            if detti := modelli.riga(comando(Path(LAVORO))):
                print(detti, flush=True)
            return coda(g, rinomina, confermati, solo, riprova, sezione)


def coda(g: Giro, rinomina: bool, confermati: bool, solo: str | None, riprova: bool, sezione: str | None = None) -> int:
    rilancio = (comando(g.lavoro, g.ingresso, g.uscita) + " avanti" + (" --rinomina" if rinomina else "")
                + (f" --solo \"{solo}\"" if solo else "") + (f" --nome \"{sezione}\"" if sezione else ""))
    # le opzioni che valgono una volta: chi si ferma prima di averle usate le lascia al rilancio
    una_volta = (" --nomi-confermati" if confermati else "") + (" --riprova" if riprova else "")
    if solo is not None and not prendi_in_coda(g, solo):
        print("\n".join(righe_dei_guai(g)))
        return 1
    # chi legge le pagine si sceglie e si prova prima di tutto: dopo, la persona puo' andarsene
    ferma, avvisi = modelli.pronti(g.controllo, comando(Path(LAVORO)), rilancio + una_volta)
    g.avvisi += avvisi
    if ferma:
        chiusi_e_cambiati(g, solo, sezione)
        print("\n".join([*ferma[:-1], *righe_dei_guai(g), ferma[-1]]), flush=True)
        return 0
    # la porta prima della coda: un PDF messo li' adesso entra in questo giro, non al prossimo
    if solo is None:
        porta(g)
        if not sistema_sciolti(g, rinomina, confermati, riprova):
            print("\n".join(g.serve + righe_dei_guai(g)))
            return 0
    unita = elenco(g, solo, sezione)
    if sezione is not None and not unita:
        # una sezione che non c'e' non lavora niente: senza dirlo, il lancio direbbe la coda finita
        g.problemi.append(f"--nome {sezione}: {solo} non ha una sezione con questo nome")
        print("\n".join(righe_dei_guai(g)))
        return 1
    g.riprova = riprova
    if riprova:
        for u in unita:
            try:
                u.togli("errore")
                if lettori_fermi(u, g):
                    rilettura_py.chiedi_da_capo(u.raw, u.suf)
            except (Fermo, ValueError):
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
        if any((aspetta_giudici(u) or aspetta_rilettura(u) or aspetta_l_altro(u, g.attesa)) and u.etichetta not in g.fermi for u in unita):
            time.sleep(g.pausa)
            continue
        break
    riprendi_le_consegne(unita, g)
    consegna_i_segnati(g)
    for u in unita:
        if u.etichetta not in g.fermi and not _ha_errore(u) and (detto := trovato_dopo(u, u.passi().get("pagina") or {})):
            g.avvisi.append(f"`{u.etichetta}`: e' verificato{detto}")
        if detto := lettori_fermi(u, g):
            g.problemi.append(detto)
    # gli ERRORE e gli AVVISO per ultimi, prima della sola riga che chiude: sono cio' che la persona deve sentire
    righe = (g.serve + controlli_da_fare(unita, g.lavoro)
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
    a_meta = sum(1 for u in unita if u.etichetta not in g.fermi and not _ha_errore(u) and rilettura_non_finita(u))
    print(f"FINITO PER ORA - {len(unita)} documenti in coda"
          + (f", {fermi} fermi per un errore (si ritentano con: {rilancio} --riprova)" if fermi else "")
          + (f", {a_meta} con la rilettura non finita" if a_meta else "")
          + (f"; riepilogo in {g.lavoro / ('mattino-' + datetime.date.today().isoformat() + '.md')}" if ok else
             "; il riepilogo non si e' scritto"), flush=True)
    return 0


def _ha_errore(u: Unita) -> bool:
    try:
        return "errore" in u.passi()
    except Fermo:
        return True


# ---------------------------------------------------------------- la sessione che torna: controllato, riguarda, stato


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


def da_guardare(u: Unita, letta: str) -> list[str]:
    """Le risposte che controllo.py leggi non ha saputo registrare, dalla sua uscita: le righe rientrate sotto
    «risposte lette: …; da guardare: …». Sono parole della persona che non sono entrate ne' nel registro ne' nel
    testo: chi ha lanciato le deve sentire, perche' se un'altra correzione fa sparire il loro punto restano solo
    nella copia del file del controllo. Le righe «campione registrata …» no: sono le risposte del campione che leggi ha
    appena registrato come errore, che stanno nel campione e che go.py stato mostra."""
    out, dentro = [], False
    for riga in letta.splitlines():
        if riga.startswith("risposte lette:"):
            dentro = True
        elif dentro and riga.startswith("  ") and riga.strip().startswith("campione registrata "):
            continue
        elif dentro and riga.startswith("  ") and riga.strip():
            out.append(f"{u.etichetta}: una risposta della persona non e' stata registrata, ed e' da guardare con "
                       f"lei: {riga.strip()[:300]}")
        else:
            dentro = False
    return out


def controllato(lavoro: Path, cartella: str, nome: str | None, chi: str,
                uscita: Path | None = None, ingresso: Path | None = None) -> int:
    """La fine del controllo in chat: le risposte che controllo.py ha scritto nel file del controllo entrano nel
    registro e nel testo. Un documento che non aspetta il controllo della persona non ha risposte da portare: leggi
    rileggerebbe un file del controllo gia' letto."""
    u = unita_di(lavoro, cartella, nome)
    if u is None:
        return 1
    try:
        if "sospesa" in u.passi():
            torna_alla_persona(u, u.passi())
        pg = u.passi().get("pagina") or {}
        ripensato = tornata_indietro(u, pg)   # le voci che ha riaperto lei si chiedono in chat anche a documento chiuso
    except Fermo as e:
        print(f"ERRORE - {u.etichetta}: {e}")
        return 1
    if not aspetta_la_persona(pg) and not ripensato:
        print(f"GO - {u.etichetta} non aspetta il controllo della persona: niente da portare nel registro")
        return 1
    return dopo_il_controllo(lavoro, u, chi, ingresso, uscita)


def riguarda(lavoro: Path, cartella: str, nome: str | None, uscita: Path | None = None, ingresso: Path | None = None) -> int:
    """Un documento verificato si riguarda con i programmi di adesso solo quando lo chiede la persona, uno per volta: non e' un passo della
    coda, che altrimenti a ogni versione ricomincerebbe da capo."""
    u = unita_di(lavoro, cartella, nome)
    if u is None:
        return 1
    try:
        pronto = e_chiuso(u, u.passi().get("pagina") or {})
    except Fermo as e:
        print(f"ERRORE - {u.etichetta}: {e}")
        return 1
    if not pronto:
        print(f"GO - {u.etichetta} non e' un documento verificato e chiuso: lo porta avanti la coda, con go.py avanti")
        return 1
    return dopo_il_controllo(lavoro, u, None, ingresso, uscita)


def dopo_il_controllo(lavoro: Path, u: Unita, chi: str | None, ingresso: Path | None, uscita: Path | None) -> int:
    """Il giro dopo le risposte della persona: leggi le porta nel registro, verifica.py --aggiorna nel testo; se il
    documento e' verificato il certificato, altrimenti il controllo dopo, e la consegna. Senza chi non ci sono risposte: la persona ha
    chiesto di riguardare un documento chiuso, e gira la sola verifica; il controllo nasce se trova qualcosa per lei. Se ci sono paragrafi da
    rileggere il controllo dopo e la consegna li fa la coda, quando sono riletti: i lettori li chiede solo lei, che prima
    guarda quali modelli la persona ha scelto. Le righe ERRORE e AVVISO - fra loro le risposte che leggi non ha saputo
    registrare, da guardare con la persona - vengono per ultime, prima della sola riga POI, che chiude sempre:
    rilancia la coda sul documento, e sulla sola sezione se e' un libro. Un documento che si ferma chiude con la riga
    ERRORE, senza POI, e senza POI chiude uno riguardato che resta verificato: non ha niente da rilanciare."""
    ingresso, uscita = del_lancio(lavoro, ingresso, uscita)
    controllo = lavoro / "_controllo"
    controllo.mkdir(exist_ok=True)   # il documento puo' essere arrivato qui senza passare da go.py avanti
    # la riga che chiude: il rilancio della coda sul documento, e sulla sola sezione se e' un libro, come chi ha chiesto
    # il controllo l'ha lavorata; un altro documento della coda va avanti con le righe POI della coda
    poi = (f"POI - fatto cio' che SERVE, rilancia in background: {comando(lavoro, ingresso, uscita)} avanti "
           f"--solo \"{u.cart.name}\"" + (f" --nome \"{u.nome}\"" if u.nome else ""))
    with open(controllo / f"go-{datetime.date.today().isoformat()}.log", "a", encoding="utf-8") as registro:
        registro.write(f"\n===== go.py {'controllato' if chi else 'riguarda'} {u.etichetta}, {adesso()} =====\n")
        g, testo_fermo = Giro(lavoro, registro, ingresso=ingresso, uscita=uscita), False
        try:
            if chi is None:
                g.corri(u, "verifica con i programmi di adesso", "verifica.py", str(u.pdf), *u.arg(), "--riapri")
            else:
                _, letta = g.corri(u, "risposte", "controllo.py", "leggi", str(u.pdf), *u.arg(), "--chi", chi)
                g.avvisi += da_guardare(u, letta)
                paragrafi_prima = rilettura_py.paragrafi_di(u.md())
                g.corri(u, "correzioni nel testo", "verifica.py", str(u.pdf), *u.arg(), "--aggiorna", "--riapri")
                if rilettura_py.paragrafi_di(u.md()) - paragrafi_prima:
                    # le risposte della persona hanno cambiato dei paragrafi: li ha approvati lei, e lo stato si rifa' sapendolo
                    rilettura_py.approvati(u.raw, u.suf, u.md(), paragrafi_prima, chi)
                    g.corri(u, "stato con i paragrafi approvati", "verifica.py", str(u.pdf), *u.arg(), "--riapri")
            portato = porta_cio_che_sa(u, g)
            if chi is None:
                # il testo di chi riceve resta com'e' se e' ancora quello di lavoro, e se la consegna di prima e' arrivata in fondo
                testo_fermo = not corretto_dopo(u, u.passi()["pagina"]) and "consegna" not in u.passi()
            # cio' che i lettori hanno scritto durante il controllo entra prima di chiudere: una correzione nuova torna alla persona
            registra_letture(u, g)
            if testo_fermo and not portato and not che_cosa_aspetta(u.stato()):
                print(f"{u.etichetta}: riguardato con i programmi di adesso, niente da chiedere: resta verificato, con il certificato e la consegna che ha")
                for riga in righe_dei_guai(g):
                    print(riga)
                return 0
            avvisa_libere_non_applicate(u, g)
            if chi:
                u.segna("controllato", fine=adesso())   # riscrivi.py annulla chiede prima di disfare cio' che la persona ha approvato fin qui
            else:
                tieni_la_fine_del_controllo(u)
            if u.stato().get("riga", "").startswith("verificato"):
                g.corri(u, "certificato", "certificato.py", str(u.pdf), *u.arg())
                u.segna("pagina", voci=0, chiuso=True)
                print(f"{u.etichetta}: verificato; il certificato e' scritto accanto al .md")
                fuori(u, g)
                consegna_i_segnati(g)
                for riga in righe_dei_guai(g):
                    print(riga)
                if chi:
                    print(poi)
                notte.esegui("mattino.py", str(lavoro), registro=registro)
                return 0
            certificato_che_non_vale(u, g)
            if nuovi := che_cosa_manca(u)["mai_chiesti"]:
                u.togli("pagina")
                print(f"{u.etichetta}: {u.conti()}")
                print(f"{u.etichetta}: il controllo dopo nasce quando {nuovi} paragrafi che nessuno ha letto sono riletti sulle pagine: li "
                      f"chiede il lancio della riga POI")
                for riga in righe_dei_guai(g):
                    print(riga)
                print(poi)
                notte.esegui("mattino.py", str(lavoro), registro=registro)
                return 0
            # il passo della pagina lo riscrive al_controllo: senza, un go.py avanti che aspetta altro prenderebbe il documento a meta'
            al_controllo(u, g)
            fuori(u, g, testo_fermo)
            consegna_i_segnati(g)
            if detto := lettori_fermi(u, g):
                g.problemi.append(detto)
            print(f"{u.etichetta}: {u.conti()}")
            for riga in controlli_da_fare([u], lavoro) + righe_dei_guai(g):
                print(riga)
            print(poi)
            # il riepilogo dice com'e' messo ogni documento: dopo le risposte non e' piu' quello di prima
            notte.esegui("mattino.py", str(lavoro), registro=registro)
        except Fermo as e:
            # gli avvisi raccolti prima del fermo - le parole della persona che leggi non ha registrato - si dicono
            # anche qui: e' il giro in cui la persona deve sentirle
            for riga in righe_dei_guai(g):
                print(riga)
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
        elif attese and (pg.get("chiuso") or "pagina" in p and not aspetta_la_persona(pg)):
            dette, _, chiuso = dette_le_libere(u, attese, avanti_intero)
            dove = f"{dette}: {chiuso}"
        elif campione_da_ricontare(u) and (pg.get("chiuso") or "pagina" in p and not aspetta_la_persona(pg)):
            dove = (f"{campione_cambiato(u)}, e lo riscrive {avanti_intero}")
        elif tornata_indietro(u, pg):
            dove = f"la persona e' tornata indietro su cio' che aveva approvato: il documento lo riprende {avanti_intero}"
        elif e_chiuso(u, pg):
            dove = ("verificato" + (f"; il certificato non e' del testo di adesso: lo rifa', con la consegna, {avanti_intero}" if corretto_dopo(u, pg) else "")
                    + trovato_dopo(u, pg))
        elif aspetta_la_persona(pg):
            dove = f"aspetta la persona: il controllo in chat, {pg.get('voci', '?')} voci"
        elif "pagina" in p:
            dove = niente_da_chiedere(u)
        elif gi.get("cartella") and "applica" not in p:
            dove = f"aspetta i giudici, chiesti alle {gi.get('richiesti', '?')[11:16]}"
        elif aspetta_rilettura(u):
            dove = f"aspetta i lettori che rileggono il testo, chiesti alle {p['rilettura'].get('richiesti', '?')[11:16]}"
        elif u.manca_lettura() or u.manca_seconda():
            dove = "da leggere"
        else:
            dove = "letto, da portare avanti"
        if "rilettura" in p and "errore" not in p and not pg.get("chiuso") and not aspetta_rilettura(u):
            dove += rilettura_non_finita(u)
        if attese and "pagina" not in p and "errore" not in p:
            dette, verbo, _ = dette_le_libere(u, attese)
            dove += f"; {dette}: {verbo} quando la coda porta il documento al controllo della persona"
        if attese and aspetta_la_persona(pg) and "errore" not in p:
            # il controllo aspetta la persona, e go.py avanti non lo tocca: la correzione entra con la sua fine
            dette, verbo, _ = dette_le_libere(u, attese)
            dove += f"; {dette}: {verbo} a controllo finito, con go.py controllato"
        if campione_da_ricontare(u) and aspetta_la_persona(pg) and "errore" not in p:
            dove += f"; {campione_cambiato(u)}, e lo riscrive la fine del controllo, go.py controllato"
        dove += voci_del_campione_in_errore(u)
        if "consegna" in p:
            dove += "; la consegna non e' arrivata in fondo, e la rifa' il prossimo go.py avanti"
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
            f"l'anteprima che la cambia in «ok»: {comando_correggi(u, '--codice', 'c:<id>', '--esito', 'corretto')}; "
            f"se l'ha sistemata con una correzione libera, l'anteprima che ve la lega: "
            f"{comando_correggi(u, '--codice', 'c:<id>', '--libera', 'libera-<id>')}")


def campione_cambiato(u: Unita) -> str:
    """Che cosa dice dello stato una voce del campione cambiata in «ok», o legata a una correzione libera gia' nel .md,
    dopo l'ultimo giro della verifica."""
    ids = campione_da_ricontare(u)
    return (f"{len(ids)} voci del campione cambiate in «ok» o legate a una correzione libera gia' nel .md "
            f"({', '.join(ids)}) che lo stato della verifica conta ancora fra gli errori da studiare: il documento non "
            f"si dichiara verificato finche' lo stato non si riscrive")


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
    ap = argparse.ArgumentParser(description="La coda: dal PDF al controllo della persona, senza la persona.")
    ap.add_argument("--lavoro", type=Path, default=None, help="la cartella dei documenti, se non e' quella dei luoghi")
    ap.add_argument("--ingresso", type=Path, default=None,
                    help="la porta, se non e' quella dei luoghi: vale per questo lancio")
    ap.add_argument("--uscita", type=Path, default=None,
                    help="la consegna, se non e' quella dei luoghi: vale per questo lancio")
    sub = ap.add_subparsers(dest="comando", required=True)
    a = sub.add_parser("avanti")
    a.add_argument("--rinomina", action="store_true")
    a.add_argument("--nomi-confermati", action="store_true")
    a.add_argument("--solo")
    a.add_argument("--nome", help="con --solo: la sola sezione del libro da lavorare")
    a.add_argument("--riprova", action="store_true")
    a.add_argument("--attesa-giudici", type=float, default=ATTESA_GIUDICI, help="minuti prima di richiedere le letture")
    b = sub.add_parser("nome")
    b.add_argument("pdf")
    b.add_argument("nome")
    e = sub.add_parser("controllato")
    e.add_argument("cartella")
    e.add_argument("--chi", required=True)
    e.add_argument("--nome")
    r = sub.add_parser("riguarda")
    r.add_argument("cartella")
    r.add_argument("--nome")
    sub.add_parser("stato")
    sub.add_parser("permessi")
    m = sub.add_parser("modelli")
    for quale, di_chi in modelli.DETTI.items():
        m.add_argument(f"--{quale}", nargs=2, metavar=("MODELLO", "EFFORT"), help=f"il modello di {di_chi}, e il suo effort")
    m.add_argument("--accetta", action="store_true", help="la persona da' per buoni i modelli che la prova non riconosce")
    args = ap.parse_args()
    if args.comando == "permessi":
        # non guarda i documenti: si lancia anche prima che la loro cartella ci sia
        return permessi()
    if args.comando == "modelli":
        return modelli.comanda(args.giudici, args.secondo, args.accetta)
    lavoro = (args.lavoro or LAVORO).resolve()
    if not lavoro.is_dir():
        # la cartella predefinita nasce al primo lavoro, come la consegna: chi installa non la deve creare. Una cartella
        # dichiarata, o data con --lavoro, che non c'e' e' scritta male, e crearla farebbe lavorare altrove in silenzio
        predefinita = args.lavoro is None and ORIGINE.get("lavoro") == "predefinito"
        if predefinita and args.comando == "stato":
            print(f"GO - la cartella dei documenti {lavoro} non c'e' ancora: nasce con il primo go.py avanti. "
                  f"La coda e' vuota")
            return 0
        if predefinita and args.comando == "avanti":
            try:
                lavoro.mkdir()
            except OSError as e:
                print(f"GO - la cartella dei documenti {lavoro} non c'e', e non si crea ({type(e).__name__}: {e})")
                return 1
            print(f"GO - la cartella dei documenti {lavoro} nasce ora, accanto ai programmi: e' il suo posto per chi non ne ha dichiarato "
                  f"un altro")
        else:
            print(f"GO - la cartella dei documenti {lavoro} non c'e'"
                  + ("" if predefinita else f": e' dichiarata da {'--lavoro' if args.lavoro else ORIGINE.get('lavoro')}, "
                     f"e una cartella dichiarata non nasce da sola"))
            return 1
    if args.comando == "avanti":
        if args.nomi_confermati and not args.rinomina:
            print("GO - --nomi-confermati va con --rinomina")
            return 1
        if args.nome and not args.solo:
            print("GO - --nome va con --solo: la sezione e' di un documento, che --solo nomina")
            return 1
        return avanti(lavoro, args.rinomina, args.nomi_confermati, args.solo.rstrip("/" + chr(92)) if args.solo else None,
                      args.riprova, args.attesa_giudici, ingresso=args.ingresso, uscita=args.uscita, sezione=args.nome)
    if args.comando == "controllato":
        return controllato(lavoro, args.cartella, args.nome, args.chi, args.uscita, args.ingresso)
    if args.comando == "riguarda":
        return riguarda(lavoro, args.cartella, args.nome, args.uscita, args.ingresso)
    if args.comando == "nome":
        return cambia_nome(lavoro, args.pdf, args.nome)
    return stato(lavoro, args.ingresso, args.uscita)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""persona.py - il registro dei punti, letto e scritto da un modulo solo.

Perche' esiste. Il registro, _raw/registro[-nome].csv, porta cio' che una persona decide su ogni punto -
l'esito, il nome, la data, il commento, e a volte la correzione che vuole - accanto a cio' che i programmi
calcolano. Lo riscrivono verifica.py, giudici.py, revisione.py e controllo.py, e lo leggono anche
mattino.py e i comandi che non scrivono. Se ognuno lo legge e lo riscrive con codice suo, cio' che un
programma protegge un altro lo perde. Qui stanno il solo lettore e il solo scrittore: ogni programma
passa da qui.

Il lettore. Registro(f) legge il file e si ferma, con FuoriForma e una ragione sola, se il registro non
si puo' riscrivere senza perdere qualcosa o senza scegliere al posto di una persona: non e' in UTF-8;
porta i marcatori di un conflitto; ha fra le colonne la virgola o la tabulazione al posto del punto e
virgola; non ha la colonna «id»; ha colonne che i programmi non scrivono, o senza nome, o due colonne
con lo stesso nome; ha le virgolette di un campo aperte e non chiuse, o un campo che il lettore non
regge; ha una riga con piu' campi dell'intestazione, una riga senza identificativo, o due righe con lo
stesso identificativo. Sono gli
stessi controlli per chi scrive e per chi legge soltanto: un registro che la verifica non riscriverebbe
non si legge nemmeno per un rapporto, che direbbe uno stato che non vale; la sola eccezione sono le righe
con meno campi, che si leggono e che corte dice, qui sotto. Un registro che non c'e', o
vuoto, e' un registro senza righe; di quello vuoto - zero byte, o sole righe bianche, senza nemmeno
l'intestazione - vuoto lo dice, perche' chi misura su un registro troncato non dica completa una misura
di zero voci. Una riga con meno campi dell'intestazione si legge, con i campi che
mancano vuoti, e corte la porta: chi scrive si ferma, la verifica come chi scrive una decisione. I
campi di una riga cosi' possono essere scivolati di una colonna, e riscritta intera la riga sembrerebbe
giusta, con una firma e una correzione che nessuno ha dato: la sistema a mano una persona.

Lo scrittore. Chi scrive lo fa in uno di due modi, e il modulo controlla che il modo sia rispettato
prima di toccare il file:
  - scrivi(): un programma ha deciso su alcune righe, cambiandole dove le ha lette (righe, riga). Puo'
    aver cambiato i soli campi di una decisione - prima, dopo, esito, chi, quando, commento -, non
    aggiunge e non toglie righe, e le colonne restano quelle del file;
  - sostituisci(): la verifica ricalcola il registro intero con i punti di adesso. Ogni riga che il file
    porta deve restarci, e un esito, un nome, una data o un commento che il file porta non si cambiano -
    davanti al commento, che resta intero, puo' stare quello di una decisione nuova -;
    la correzione che una persona ha scritto resta com'e'.
Un modo non rispettato e' un errore del programma che scrive, e ferma con Perdita: niente si scrive.
Annullare una chiusura e' una scrittura di decisioni, con annulla(): la riga perde l'esito, il nome e la
data, e il commento dice chi l'ha annullata, quando e perche', e che cosa la riga portava. E' la forma
che i programmi gia' riconoscono come una chiusura annullata - l'esito vuoto e un commento -: giudici.py
non la richiude, le regole generali della verifica nemmeno, e la verifica la riporta aperta.
La data si toglie con l'esito, perche' resterebbe come la data di una decisione che non c'e' piu'; il
prima e il dopo restano, con cio' che il file di confronto ne sa. Quando la persona decide di nuovo su
quella riga, il commento nuovo va davanti a quello che la riga porta, separato da « · » (commento_nuovo()):
cosi' chi legge il commento dal principio trova la decisione di adesso, e la traccia di chi ha annullato,
quando e perche' resta. scrivi() si ferma con Perdita se un commento che porta quella traccia non resta
intero nel commento nuovo.
Il registro e il suo file di confronto si scrivono in tre tempi: prima un confronto di passaggio, che
per ogni riga ammette la coppia di adesso e quella nuova, poi il registro, poi il confronto nuovo. Un
rifiuto che dura, in qualunque tempo, lascia un confronto che dice il vero: nel primo nulla e' scritto
e ci si ferma; nel secondo il registro resta com'era e ci si ferma; nel terzo il registro e' scritto,
il confronto resta quello di passaggio, e avvisi lo dice. Al primo giro, senza un confronto di prima,
il passaggio non c'e', e un confronto che non si scrive lascia il primo giro.
Si scrive in un file accanto, che poi prende il posto del registro; e se nel frattempo il registro sul
disco non e' piu' quello letto - una persona l'ha salvato da un altro programma -, o un altro programma
lo tiene aperto e non lo lascia sostituire nemmeno dopo qualche tentativo ravvicinato, non si scrive, e
si dice.

La correzione scritta dalla persona. La colonna «dopo» porta la proposta della verifica, che a ogni giro
si ricalcola, oppure la correzione che una persona ha scritto al suo posto. Per distinguerle il modulo
tiene accanto al registro un file di confronto, _raw/confronto-registro[-nome].json, con il prima e il
dopo che ha scritto lui in ogni riga, e se quel dopo era della persona: un dopo che il file porta diverso
da quello del confronto l'ha scritto qualcun altro, ed e' della persona. tieni_dopo() lo dice alla
verifica, che lo tiene sempre, anche senza esito; nel .md entra solo con l'esito «correggi». Il registro
non cambia forma. Senza il file di confronto, o di una riga che il confronto non porta, non si sa chi
ha scritto che cosa: di_chi() risponde «ignoto», la verifica tiene ogni dopo diverso dalla proposta di
adesso e lo dice nel suo rapporto, e revisione.py, che con la risposta a una proposta riscriverebbe quel
dopo, non mostra la proposta e non scrive. Di una riga cosi' con il dopo della proposta e un prima
diverso, che puo' essere della persona come del programma che lo ricalcola o di un foglio di calcolo,
prima_diverso() da' l'avviso con la coppia che il file portava, e la riga prende la proposta: riscritta
dalla verifica, e' del programma, e revisione.py la mostra. Un file di confronto che c'e' e non si legge, non e' nella
forma che il modulo scrive o porta i marcatori di un conflitto ferma il lettore con FuoriForma, come il
registro: preso per assente, alla prima scrittura si sostituirebbe, e cio' che diceva si perderebbe.

Le trasformazioni di un foglio di calcolo. Un foglio di calcolo che apre un CSV riscrive da se' certi
valori - «0.50» in «0.5», «1-2» in una data, «007» in «7» - e un valore cosi' cambiato sembrerebbe una
correzione della persona. Dove il prima o il dopo che il file porta sta a quello del confronto come una
di quelle trasformazioni, la riga e' sospetta: avvisi lo dice, con il valore di prima e quello di
adesso, e sospette porta la riga. La riga vale com'e', come ogni riga che una persona ha cambiato: il
modulo segnala e non ferma, e se il valore non e' quello voluto e' la persona a riprendere la decisione.
L'avviso torna a ogni giro finche' il file porta quel valore. Lo stesso per un identificativo: una riga
del confronto che manca, e una riga nuova che ne e' la trasformazione, si dicono. Il modulo non ripara.

Non importa la libreria dei PDF, perche' lo importano tutti, anche i programmi che girano senza; e dei programmi
importa il solo scritture.py, che non ne importa altri.
"""
import contextlib
import csv
import io
import json
import os
import re
import time
from pathlib import Path

import scritture  # noqa: F401 - chi importa questo modulo riscrive anche un file che un altro processo tiene per un istante

CAMPI_REGISTRO = ["id", "stato", "tipo", "pagina", "riga", "pdf", "md", "seconda_lettura", "nota",
                  "prima", "dopo", "origine", "esito", "chi", "quando", "commento"]
# i campi di una decisione: cio' che un programma scrive quando chiude, propone o annota un punto
CAMPI_DECISIONE = ("prima", "dopo", "esito", "chi", "quando", "commento")
# quelli che una persona firma: una volta scritti nel file, la verifica non li cambia
CAMPI_FIRMA = ("esito", "chi", "quando", "commento")
# le righe con cui Git apre e chiude un conflitto: «<<<<<<< HEAD» e «>>>>>>> altro». La riga di mezzo, «=======», da
# sola non basta: e' anche la sottolineatura di un titolo
MARCATORE_CONFLITTO = r"^(?:<{7}|>{7})(?: .*)?$"
# le risposte del campione che dicono «giusto»: le contano verifica.py, quando scrive lo stato, e go.py, quando guarda
# se lo stato scritto conta ancora un errore che la persona ha cambiato in «ok». Con due insiemi la coda e la verifica
# direbbero due cose dello stesso campione
ESITI_OK_CAMPIONE = {"ok", "si", "sì", "si'"}
# la riga con cui un giudice dice di aver finito le sue letture. giudici.py la chiede nelle istruzioni e la
# riconosce quando legge, go.py la cerca per sapere se un file a cui manca una risposta e' finito: si riconosce qui,
# con riga_della_fine e testata_delle_letture, in un modo solo per tutti e due, perche' con due modi un file che uno
# dice finito l'altro lo aspetterebbe
FINE_LETTURE = "=== FINE"


def riga_della_fine(riga: str) -> bool:
    """Se la riga e' quella della fine delle letture: con gli spazi in testa, in coda o dopo «===», che un giudice puo'
    lasciare o togliere, come nelle testate."""
    return bool(re.fullmatch(r"===\s*FINE", riga.strip()))


def testata_delle_letture(riga: str) -> str | None:
    """Il nome anonimo della risposta che la riga apre («=== R0001», anche con spazi in testa, in coda o dopo «===»),
    o None se la riga non e' una testata nella forma delle istruzioni."""
    m = re.match(r"===\s*(R\d{4})\s*$", riga.strip())
    return m.group(1) if m else None


def gia_nel_posto(blocco: str, pos: int, prima: str, dopo: str) -> bool:
    """Se il blocco, nel posto dove sta il prima (pos), legge gia' il dopo: il dopo contiene il prima - aggiunge
    qualcosa in testa o in coda - e attorno a quel posto il blocco porta gia' cio' che il dopo aggiunge. Un'altra
    correzione ha scritto li' lo stesso testo: sostituire di nuovo lo scriverebbe due volte. pdf2md.py lo guarda
    quando applica una correzione, del registro o libera."""
    if prima == dopo or not prima:
        return False
    j = dopo.find(prima)
    while j != -1:
        if pos - j >= 0 and blocco.startswith(dopo, pos - j):
            return True
        j = dopo.find(prima, j + 1)
    return False


def scritta_da_una_regola(chi) -> bool:
    """Se una correzione e' firmata da una regola, generale o fissa: non da una persona, dai giudici o dalla tabella dei
    simboli. Dove serve ancora la regola la riscrive da se'. verifica.py toglie quella che un'altra regola ha superato, e
    prove_fisse.py non la conta fra cio' che una persona ha perso: la firma si riconosce qui, in un modo solo per tutti e due."""
    return (chi or "").strip().lower().startswith(("regola generale", "regola fissa"))


# quanto si aspetta, in secondi, fra un tentativo e l'altro di rinominare, spostare o sostituire cio' che un altro processo tiene
ATTESE_SOSTITUZIONE = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6)


def riprova(azione, *argomenti):
    """Fa l'azione, che rinomina, sposta, sostituisce o toglie un file o una cartella. Un altro processo puo' tenerli per un istante - chi
    controlla i file appena scritti, chi li indicizza - e il sistema rifiuta: si riprova per poco, con ATTESE_SOSTITUZIONE. Il rifiuto che
    dura, e ogni altro errore, passa a chi chiama, che dice che cosa resta com'era. Una cartella si rifiuta anche per un solo file aperto li' dentro."""
    for attesa in ATTESE_SOSTITUZIONE:
        try:
            return azione(*argomenti)
        except PermissionError:
            time.sleep(attesa)
    return azione(*argomenti)


def leggi_json(f: Path):
    """Un file JSON che un altro programma puo' riscrivere in questo momento: per un istante e' vuoto, o a meta', e non e' un file rotto. Si rilegge finche' e' intero; se resta cosi' l'errore passa a chi chiama."""
    for attesa in ATTESE_SOSTITUZIONE:
        try:
            return json.loads(f.read_text(encoding="utf-8-sig"))
        except ValueError:
            time.sleep(attesa)
    return json.loads(f.read_text(encoding="utf-8-sig"))


# quanto si aspetta al piu', in secondi, che un altro programma finisca di scrivere lo stesso file; e da quanto nessuno tocca un file di passaggio, quando e' di un programma interrotto
IL_TURNO, INTERROTTO = 12, 8


class Riscritto(PermissionError):
    """Mentre si aspettava il turno un altro programma ha riscritto il file: cio' che si stava per scrivere non ne sa niente."""


def letto(f: Path) -> bytes | None:
    return f.read_bytes() if f.exists() else None


def accanto(f: Path, riguarda: bool = False, tengo=()) -> Path:
    """Il file in cui si scrive prima di sostituire f, creato qui, vuoto. Finche' c'e', f lo scrive un programma solo: un altro lo trova e aspetta il suo turno. Se due programmi usassero
    insieme lo stesso, uno metterebbe al posto di f cio' che ha scritto l'altro, credendolo suo, e una decisione si perderebbe senza che nessuno lo dica. Quello lasciato da un programma
    interrotto, che nessuno tocca da un po', si toglie. Chi lo crea lo passa a sostituisci_file, o lo toglie; se il turno non arriva l'errore del sistema passa a chi chiama.
    Chi ha aspettato sta per scrivere cio' che ha calcolato prima che scrivesse l'altro. Con riguarda si ferma, con Riscritto, se intanto f e' cambiato; chi non lo chiede lo guarda da se', o scrive
    cose che si rifanno. tengo sono i file accanto che chi chiama ha gia': mentre aspetta li tocca, e nessuno li crede di un programma interrotto."""
    tmp, fine, com_era = f.with_name(f.name + ".nuovo"), time.monotonic() + IL_TURNO, letto(f) if riguarda else None
    while True:
        try:
            with open(tmp, "x"):
                break
        except (FileExistsError, PermissionError):   # su Windows un file che si sta togliendo c'e' ancora, per un istante, e il sistema lo nega
            if time.monotonic() > fine:
                raise
        with contextlib.suppress(OSError):
            if time.time() - tmp.stat().st_mtime > INTERROTTO:
                tmp.unlink()
                continue
        for x in tengo:
            with contextlib.suppress(OSError):
                os.utime(x)
        time.sleep(ATTESE_SOSTITUZIONE[0] / 5 if ATTESE_SOSTITUZIONE else 0)
    if riguarda and letto(f) != com_era:
        tmp.unlink(missing_ok=True)
        raise Riscritto(13, "riscritto da un altro programma", str(f))
    return tmp


def sostituisci_file(tmp: Path, f: Path, prima=None):
    """Sostituisce f con il file accanto tmp, e riprova se un altro processo tiene f per un istante. prima(), se c'e', gira prima di ogni
    tentativo e ferma con la sua eccezione: dopo un'attesa si riguarda che f sia ancora quello letto, perche' chi lo teneva puo' averlo
    salvato. Quando si ferma - il rifiuto che dura, un altro errore, l'eccezione di prima() - il file accanto si toglie, e l'eccezione passa
    a chi chiama, che dice che cosa resta scritto."""
    def una_volta():
        if prima is not None:
            prima()
        os.replace(tmp, f)
    try:
        riprova(una_volta)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


class FuoriForma(ValueError):
    """Il registro non e' nella forma che i programmi leggono e riscrivono. Il messaggio e' il predicato, senza il
    nome del file: «porta i marcatori di un conflitto: ...»; chi chiama ci mette davanti il file."""


class Perdita(RuntimeError):
    """Un programma ha chiesto una scrittura che perderebbe o cambierebbe cio' che non gli spetta."""


class NonSiAnnulla(ValueError):
    """La chiusura da annullare non c'e': la riga manca, non porta un esito, o manca chi annulla o il perche'. Il
    messaggio e' il predicato, con l'identificativo della riga."""


# il commento di una chiusura annullata comincia cosi': nessun'altra forma che i programmi scrivono comincia cosi'
ANNULLATO = "annullato da "
# la traccia intera, come annulla la scrive: le stesse due parole dette da una persona nel suo commento non lo sono
TRACCIA_DI_ANNULLAMENTO = re.compile(re.escape(ANNULLATO) + r"\S.*? il \d{4}-\d{2}-\d{2}: ")


def annullata(commento: str | None) -> bool:
    """Se il commento di una riga porta la traccia di una chiusura annullata."""
    return bool(TRACCIA_DI_ANNULLAMENTO.search(commento or ""))


# fra il commento di una decisione nuova e quello che la riga portava gia'
TRA_I_COMMENTI = " · "
# il commento di una voce del campione che si chiede di nuovo comincia cosi': porta la risposta di prima, che una
# risposta nuova supera, e chi legge il giudizio nuovo non deve trovarla accanto
DA_RICHIEDERE = "da richiedere: "


def aspetta_di_nuovo(r: dict) -> bool:
    """Una voce del campione su cui la persona si e' gia' pronunciata, e che aspetta di nuovo lei: finche' non risponde puo' portare un errore."""
    return not (r.get("esito") or "").strip() and (r.get("commento") or "").startswith(DA_RICHIEDERE)


# chi ha letto un paragrafo, o una voce del campione, al posto della persona: lo dicono lo stato e il certificato, e nessuna
# voce porta il nome di una persona che non l'ha vista
ASSISTENTE = "assistente"


def chi_ha_guardato(rivisti: int, dall_assistente: int) -> str:
    """Quante voci riviste del campione ha guardato l'assistente e quante una persona; niente, se sono tutte di persone."""
    return f" ({dall_assistente} dall'assistente, {rivisti - dall_assistente} da una persona)" if dall_assistente else ""


# un documento lavorato con una versione di prima puo' portare delle proposte che non vengono dai giudici, ma dalle parole con cui
# la persona ha corretto o descritto una formula: il loro commento comincia cosi', e dopo una virgola dice quali parole. Chi
# mostra la proposta lo dice, perche' non e' una correzione dei giudici
PROPOSTA_DELLE_FORMULE = "proposta dell'agent delle formule"
# il commento di un punto su cui la persona ha detto che il testo e' sbagliato e ha descritto il problema senza
# riscriverlo: «problema descritto da <chi> il <data>: <descrizione>». L'esito resta vuoto, e il punto aperto, a suo
# nome: la descrizione dice a chi lavora che cosa non va, e quelle che si ripetono diventano regole generali
DESCRITTO = "problema descritto da "


def commento_descritto(chi: str, quando: str, descrizione: str) -> str:
    """Il commento con cui una descrizione della persona entra nella riga di un punto che resta aperto. Il separatore
    dei commenti, « · » con i due spazi, dentro le parole della persona diventa «; »: altrimenti chi rilegge la riga
    taglierebbe li' la descrizione. Un «·» senza i due spazi resta, perche' puo' essere il simbolo descritto."""
    return f"{DESCRITTO}{' '.join(chi.split())} il {quando}: {parole_descritte(descrizione)}"


def parole_descritte(descrizione: str) -> str:
    """Le parole di una descrizione come il commento le porta: su una riga, senza il separatore dei commenti."""
    return " ".join(descrizione.split()).replace(TRA_I_COMMENTI, "; ")


_DESCRIZIONE = re.compile(re.escape(DESCRITTO) + r"(.*?) il \d{4}-\d{2}-\d{2}: (.*)", re.S)


def chi_e_parole(pezzo: str) -> tuple[str, str] | None:
    """Di una descrizione scritta da commento_descritto, chi l'ha data e le sue parole, senza la data: la stessa
    descrizione ridata un altro giorno e' la stessa. None per un pezzo che non e' una descrizione."""
    m = _DESCRIZIONE.fullmatch((pezzo or "").strip())
    return (m.group(1), m.group(2)) if m else None


def descrizione_gia_scritta(commento: str, chi: str, descrizione: str) -> bool:
    """Il commento di una riga porta gia' questa descrizione di questa persona, in qualunque giorno l'abbia data."""
    cercata = (" ".join(chi.split()), parole_descritte(descrizione))
    return any(chi_e_parole(p) == cercata for p in descrizioni_del_commento(commento))


def senza_descrizioni(commento: str) -> str:
    """Il commento senza le descrizioni che porta: cio' che resta e' il commento con cui un programma o una persona
    hanno chiuso, annullato o commentato la riga."""
    return TRA_I_COMMENTI.join(p for p in (commento or "").split(TRA_I_COMMENTI) if p.strip() and not chi_e_parole(p))


def con_le_descrizioni(nuovo: str, commento: str) -> str:
    """Il commento nuovo di una riga, con dopo le descrizioni che la riga portava: una decisione non le cancella."""
    return TRA_I_COMMENTI.join([nuovo] + [p for p in descrizioni_del_commento(commento) if p != nuovo])


def solo_descrizioni(commento: str) -> bool:
    """Il commento porta descrizioni e nient'altro: nessun annullamento, nessuna rettifica, nessun perche' scritto a
    mano prima o dopo."""
    pezzi = [p for p in (commento or "").split(TRA_I_COMMENTI) if p.strip()]
    return bool(pezzi) and all(chi_e_parole(p) for p in pezzi)


def descrizioni_del_commento(commento: str) -> list[str]:
    """Le descrizioni che il commento di una riga porta, la piu' recente prima: ognuna e' un pezzo fra quelli che
    TRA_I_COMMENTI separa, e comincia con DESCRITTO. Un annullamento riporta il commento di prima fra virgolette: l'ultima
    descrizione vi finisce con le virgolette e la tonda che lo chiudono, che non sono parole della persona."""
    out = []
    for p in (commento or "").split(TRA_I_COMMENTI):
        p = p.strip()
        while p.endswith("»)") and p.count("»") > p.count("«"):
            p = p[:-2]
        if p.startswith(DESCRITTO):
            out.append(p)
    return out


def commento_nuovo(r: dict, nuovo: str) -> str:
    """Il commento da scrivere con una decisione nuova su una riga senza esito: il nuovo, e dopo il commento che la
    riga porta - un annullamento, o il perche' di una persona -, che cosi' resta. Il nuovo sta davanti perche' i
    programmi riconoscono le loro forme dal principio del commento. Una riga senza commento prende il nuovo com'e'."""
    vecchio = (r.get("commento") or "").strip()
    if not vecchio or (r.get("esito") or "").strip():
        return nuovo
    return f"{nuovo}{TRA_I_COMMENTI}{vecchio}"


def file_confronto(f: Path) -> Path:
    """Il file di confronto di un registro: accanto a lui, con il suo nome."""
    return f.with_name(f"confronto-{f.stem}.json")


NUMERO = r"[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?"
MESI = ("gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic",
        "jan", "may", "jun", "jul", "aug", "sep", "oct", "dec")
# una data come un foglio di calcolo la scrive, e nient'altro: «01-feb», «1-Jan-26», «03/04/2026»
# (fra il numero e il mese un trattino o una barra, non uno spazio: «12 general» e' un testo; e con i punti o i
# trattini fra tre numeri l'anno ha quattro cifre: «1.2.10» e' un numero di paragrafo)
DATA_SCRITTA = (r"\d{1,2}[-/](?:" + "|".join(MESI) + r")[a-z]{0,7}(?:[-/]\d{2,4})?|"
                r"(?:" + "|".join(MESI) + r")[a-z]{0,7}[-/]\d{1,4}|\d{1,2}/\d{1,2}/\d{2,4}|"
                r"\d{1,2}[.-]\d{1,2}[.-]\d{4}|\d{4}-\d{2}-\d{2}")
VERI, FALSI = {"true", "vero"}, {"false", "falso"}


def trasformato(scritto: str, tornato: str) -> str | None:
    """Se tornato sta a scritto come un valore che un foglio di calcolo riscrive da se' aprendo un CSV, dice quale
    trasformazione; altrimenti None. Due testi uguali, o uno vuoto, non sono una trasformazione. Vale nel solo verso
    del foglio: un numero torna nella forma che il foglio scrive - senza zeri in testa ne' in coda, o in notazione
    scientifica -, e una formula torna come uno dei suoi errori, «#NAME?» o «#N/A». Il verso opposto, «0.5» che
    diventa «0.50» o «- Results» che diventa «# Results», e' una correzione della persona."""
    a, b = (scritto or "").strip(), (tornato or "").strip()
    if not a or not b or a == b:
        return None
    if re.fullmatch(NUMERO, a) and re.fullmatch(NUMERO, b):
        try:
            # (la virgola vale come il punto dei decimali, come la scrive un foglio di calcolo in italiano: «1,000»
            # e «1,0» risultano lo stesso numero, e la riga si segnala soltanto)
            na, nb = float(a.replace(",", ".")), float(b.replace(",", "."))
        except ValueError:
            return None
        if na in (float("inf"), float("-inf")) or nb in (float("inf"), float("-inf")):
            return None   # oltre il massimo che si confronta due numeri qualunque sarebbero «lo stesso»
        # lo stesso valore, o lo stesso alle sei cifre che la notazione scientifica di un foglio tiene; e il valore
        # tornato e' nella forma che il foglio scrive da se'
        nella_forma_del_foglio = bool(re.search(r"[eE]", b) or re.fullmatch(r"[+-]?(?:0|[1-9]\d*)(?:[.,]\d*[1-9])?", b))
        if nella_forma_del_foglio and (na == nb or (re.search(r"[eE]", b) and na and abs(na - nb) <= abs(na) * 1e-5)):
            return "lo stesso numero scritto in un altro modo"
        return None
    # (il valore tornato deve essere una data e nient'altro: «3-4 in the margin» o «1.2.10» sono correzioni)
    if re.fullmatch(r"\d{1,4}[-/.]\d{1,4}(?:[-/.]\d{1,4})?", a) and re.fullmatch(DATA_SCRITTA, b.lower()):
        return "numeri con un trattino, una barra o un punto letti come una data"
    # (un errore del foglio e' «#» seguito da maiuscole, cifre o barre, e da un «!» o un «?»: «# Results» no)
    if a[0] in "=+-@" and (re.fullmatch(r"#[A-Z][A-Z0-9/]*[!?]?", b) or (a[0] in "=+" and b == a[1:].strip())):
        return "un testo che comincia con «=», «+», «-» o «@» letto come una formula"
    # (lo stesso valore, scritto in un'altra lingua o con altre maiuscole: da vero a falso e' una correzione)
    if any(a.lower() in gruppo and b.lower() in gruppo for gruppo in (VERI, FALSI)):
        return "una parola letta come un valore logico"
    return None


def trasformazioni(c: dict, coppia: tuple[str, str]) -> list[tuple[str, str, str, str]] | None:
    """Se nella coppia del file il prima o il dopo sta a quello del confronto c come un foglio di calcolo riscrive un
    valore: le trasformazioni dei soli campi riscritti; altrimenti None. Un campo che cambia senza essere una
    riscrittura l'ha cambiato la persona, e la riga resta sospetta per l'altro."""
    perche = [(campo, scritto, tornato, t) for campo, scritto, tornato in (("prima", c["prima"], coppia[0]),
                                                                          ("dopo", c["dopo"], coppia[1]))
              if scritto != tornato for t in [trasformato(scritto, tornato)] if t]
    return perche or None


# quante volte si rilancia la verifica, se il registro cambia mentre lei lavora (Registro.CAMBIATO)
ALTRE_VOLTE = 2


class Registro:
    """Il registro di un documento o di una sezione, com'e' sul disco, e la sola via per riscriverlo."""

    def __init__(self, f: Path):
        self.f = Path(f)
        self.esiste = self.f.exists()
        self.campi: list[str] = list(CAMPI_REGISTRO)
        self.righe: list[dict] = []
        self.corte: list[str] = []   # le righe con meno campi dell'intestazione
        self.vuoto = False   # il file c'e' e non porta niente, nemmeno l'intestazione
        self._byte: bytes | None = None
        if self.esiste:
            self._leggi()
        self._foto = {r["id"]: dict(r) for r in self.righe}
        self._ordine = [r["id"] for r in self.righe]
        self._campi_letti = list(self.campi)
        self._confronto = self._leggi_confronto()
        self.sospette: dict[str, str] = {}   # identificativo -> perche' la riga e' sospetta
        self.avvisi: list[str] = []
        self.rimasto: str | None = None   # l'avviso dell'ultima scrittura, se il confronto nuovo non si e' scritto
        self._stati: dict[str, str] = {}
        self._guarda()

    # ------------------------------------------------------------ leggere

    def _leggi(self):
        try:
            self._byte = self.f.read_bytes()
        except OSError as e:
            raise FuoriForma(f"non si legge ({type(e).__name__}): va guardato il file") from None
        try:
            testo = self._byte.decode("utf-8-sig")
        except UnicodeDecodeError:
            # un foglio di calcolo su Windows salva il «CSV (delimitato dal separatore di elenco)» in un'altra codifica
            raise FuoriForma("non e' in UTF-8 (in un foglio di calcolo: «Salva con nome», «CSV UTF-8»): va risalvato "
                             "in UTF-8, con il punto e virgola fra le colonne") from None
        if not testo.strip():
            self.vuoto = True
            return
        if re.search(MARCATORE_CONFLITTO, testo.replace("\r\n", "\n"), re.M):
            raise FuoriForma("porta i marcatori di un conflitto: va risolto a mano")
        # una riga si spezza solo sulle fini riga, non su un separatore di Unicode che un campo di testo del PDF puo'
        # portare
        # (con strict il lettore si ferma su un campo che apre le virgolette e non le chiude: altrimenti quel campo
        # prende le righe che seguono, fino in fondo al file, e le loro decisioni sparirebbero in silenzio)
        lettore = csv.DictReader(io.StringIO(testo, newline=""), delimiter=";", strict=True)
        righe, a_riga = [], []
        try:
            campi = list(lettore.fieldnames or [])
            for r in lettore:
                righe.append(r)
                a_riga.append(lettore.line_num)   # la riga del file dove il record finisce
        except csv.Error as e:
            # (il record che non si legge comincia alla prima riga non vuota dopo l'ultimo letto bene, o dopo
            # l'intestazione; se non si legge l'intestazione, e' lei: una riga vuota non e' un record)
            dopo = a_riga[-1] if a_riga else 1 if lettore._fieldnames is not None else None
            linee = testo.replace("\r\n", "\n").split("\n")
            inizio = next((k + 1 for k in range(dopo or 0, len(linee)) if linee[k].strip()), (dopo or 0) + 1)
            dove = (f"dal record che comincia alla riga {inizio} del file" if dopo is not None
                    else "dall'intestazione")
            raise FuoriForma(f"non si legge come CSV {dove} ({e}): le virgolette di un campo aperte e non chiuse, del "
                             f"testo dopo le virgolette che chiudono, o un campo troppo lungo? Va sistemato a mano") from None
        if "id" not in campi:
            for segno, nome in ((",", "la virgola"), ("\t", "la tabulazione")):
                if len(campi) == 1 and "id" in [c.strip() for c in campi[0].split(segno)]:
                    raise FuoriForma(f"ha {nome} fra le colonne, e non il punto e virgola: va risalvato come CSV in "
                                     f"UTF-8 con il punto e virgola fra le colonne")
            raise FuoriForma("non ha la colonna «id» nell'intestazione: va sistemato a mano")
        if any(not (c or "").strip() for c in campi):
            raise FuoriForma("ha nell'intestazione una colonna senza nome (un punto e virgola in piu' in coda?): va "
                             "sistemato a mano")
        ignote = [c for c in campi if c not in CAMPI_REGISTRO]
        if ignote:
            # la verifica riscrive le sole colonne del registro: una colonna aggiunta per le note sparirebbe
            raise FuoriForma(f"porta colonne che la verifica non scrive ({', '.join(str(c) for c in ignote[:5])}): alla "
                             f"riscrittura si perderebbero; il loro testo va in una colonna del registro")
        if len(set(campi)) != len(campi):
            raise FuoriForma("porta due colonne con lo stesso nome nell'intestazione: va sistemato a mano")
        # una riga con piu' campi dell'intestazione (un punto e virgola in un commento scritto senza virgolette) ne
        # perderebbe la coda alla riscrittura
        storte = [(r.get("id") or "").strip() or f"riga {k} del file" for k, r in zip(a_riga, righe) if None in r]
        if storte:
            raise FuoriForma(f"porta righe con piu' campi dell'intestazione ({', '.join(storte[:5])}): un punto e "
                             f"virgola nel testo senza le virgolette? Va sistemato a mano")
        # una riga con meno campi dell'intestazione si legge con i campi che mancano vuoti, e la verifica la riscrive
        # intera; ma una decisione non vi si scrive: se ha perso un separatore in mezzo, i suoi campi sono scivolati di
        # una colonna, e chi decide leggerebbe un esito dove c'e' altro
        for r in righe:
            if None in r.values():
                self.corte.append((r.get("id") or "").strip())
                for k in r:
                    if r[k] is None:
                        r[k] = ""
        visti: set[str] = set()
        for k, r in zip(a_riga, righe):
            rid = r["id"].strip()
            if not rid:
                raise FuoriForma(f"porta una riga senza identificativo (la riga {k} del file): va sistemato a mano")
            # (due identificativi uguali tolti gli spazi sono lo stesso: «P1 », con lo spazio preso a mano, e' la
            # riga P1, e senza fermarsi diventerebbe un'altra riga, con la decisione che non vale piu' per il punto)
            if rid in visti:
                # un conflitto risolto togliendo le sole righe dei marcatori lascia le due parti: fra le due
                # deciderebbe l'ordine delle righe
                raise FuoriForma(f"porta due righe con l'identificativo {rid}: quale valga lo decide una persona")
            if rid != r["id"]:
                raise FuoriForma(f"porta l'identificativo «{r['id']}», con uno spazio prima o dopo (la riga {k} del "
                                 f"file): va sistemato a mano")
            visti.add(rid)
        self.campi, self.righe = campi, righe

    def _leggi_confronto(self) -> dict[str, dict] | None:
        """Il file di confronto, o None se non c'e': allora non si sa chi ha scritto che cosa, come al primo giro. Si
        ferma con FuoriForma se c'e' e non si legge, o non e' nella forma che questo modulo scrive: preso per assente,
        alla prima scrittura si sostituirebbe, e cio' che diceva di chi e' ogni dopo si perderebbe in silenzio."""
        f = file_confronto(self.f)
        self._byte_confronto = None
        if not f.exists():
            return None
        try:
            self._byte_confronto = f.read_bytes()
            testo = self._byte_confronto.decode("utf-8")
        except (OSError, UnicodeDecodeError) as e:
            raise FuoriForma(f"ha il file di confronto {f.name} che non si legge ({type(e).__name__}): va sistemato a "
                             f"mano") from None
        if re.search(MARCATORE_CONFLITTO, testo.replace("\r\n", "\n"), re.M):
            raise FuoriForma(f"ha il file di confronto {f.name} con i marcatori di un conflitto: va risolto a mano, "
                             f"tenendo una delle due versioni")
        fuori = FuoriForma(f"ha il file di confronto {f.name} che non e' nella forma che i programmi scrivono: va "
                           f"sistemato a mano; tolto, si torna al primo giro, dove di nessun dopo si sa chi l'ha scritto")
        try:
            dati = json.loads(testo)["righe"]

            def in_forma(c):
                return (isinstance(c, dict) and isinstance(c.get("prima"), str) and isinstance(c.get("dopo"), str)
                        and isinstance(c.get("persona"), bool))
            if not isinstance(dati, dict) or not all(
                    in_forma(c) and set(c) <= {"prima", "dopo", "persona", "anche"}
                    and ("anche" not in c or (in_forma(c["anche"]) and set(c["anche"]) == {"prima", "dopo", "persona"}))
                    for c in dati.values()):
                raise fuori
        except (ValueError, KeyError, TypeError):
            raise fuori from None
        return dati

    @property
    def primo_giro(self) -> bool:
        """Il registro c'e' e il file di confronto no: di nessun dopo si sa chi l'ha scritto."""
        return self.esiste and self._confronto is None

    def _stato(self, rid: str, r: dict) -> str:
        """Di chi e' il dopo che la riga porta: «programma», «persona», «sospetta» (una trasformazione di cio' che il
        modulo aveva scritto), o «ignoto» se il confronto non c'e' o non porta la riga."""
        c = (self._confronto or {}).get(rid)
        if c is None:
            return "ignoto"
        coppia = (r.get("prima") or "", r.get("dopo") or "")
        # (una voce di passaggio porta in «anche» la coppia di prima della scrittura: vale l'una o l'altra, perche' il
        # registro puo' essere rimasto com'era o essere gia' quello nuovo)
        for alt in [c] + ([c["anche"]] if "anche" in c else []):
            if coppia == (alt["prima"], alt["dopo"]):
                return "persona" if alt["persona"] else "programma"
        perche = next((x for x in (trasformazioni(alt, coppia) for alt in [c] + ([c["anche"]] if "anche" in c else []))
                       if x), None)
        if perche:
            self.sospette[rid] = "; ".join(f"«{campo}» era «{scritto}» e ora e' «{tornato}» ({t})"
                                           for campo, scritto, tornato, t in perche)
            self.avvisi.append(f"riga {rid}: {self.sospette[rid]}. E' il modo in cui un foglio di calcolo riscrive un "
                               f"valore aprendo il file: la riga vale com'e', e se il valore di adesso non e' quello "
                               f"voluto la decisione su quella riga va ripresa")
            return "sospetta"
        return "persona"

    def _guarda(self):
        """Lo stato del dopo di ogni riga contro il confronto, e gli avvisi: alla lettura, e dopo ogni scrittura."""
        self.sospette, self.avvisi = {}, []
        self._stati = {rid: self._stato(rid, r) for rid, r in self._foto.items()}
        self._identificativi_trasformati()

    def di_chi(self, rid: str) -> str:
        """Di chi e' il dopo che la riga porta nel file: «vuoto» se non ne porta, o se la riga non c'e'; «programma»;
        «persona»; «sospetta», tornato come un foglio di calcolo riscrive un valore; «ignoto», se il confronto non
        c'e' o non porta la riga, e allora non si sa."""
        r = self._foto.get(rid)
        if r is None or not (r.get("dopo") or ""):
            return "vuoto"
        return self._stati.get(rid, "ignoto")

    def _identificativi_trasformati(self):
        # (anche dopo che la verifica ha riscritto il registro: il punto m torna in una riga nuova e aperta, e la riga
        # riscritta resta come storia, con la decisione della persona; l'avviso torna finche' il file la porta)
        noti = list(self._confronto or {})
        for rid in self._foto:
            if rid in (self._confronto or {}):
                continue
            for m in noti:
                t = trasformato(m, rid)
                if t and m not in self._foto:
                    self.avvisi.append(f"la riga {rid} non c'era, e la riga {m} non c'e' piu': {t}. Se e' la stessa riga, "
                                       f"riscritta da un foglio di calcolo, cio' che una persona vi ha deciso non vale piu' "
                                       f"per il punto {m}, che torna aperto: l'identificativo va rimesso a mano")
                elif t:
                    self.avvisi.append(f"la riga {rid}, di cui il modulo non sa niente, e' la riga {m} come un foglio di "
                                       f"calcolo la riscrive ({t}), e la riga {m} c'e' di nuovo: se una persona aveva deciso "
                                       f"sul punto {m}, la sua decisione sta sulla riga {rid}, e il punto {m} e' aperto; "
                                       f"va ripresa a mano")

    def riga(self, rid: str) -> dict | None:
        return next((r for r in self.righe if r["id"] == rid), None)

    def per_id(self) -> dict[str, dict]:
        return {r["id"]: r for r in self.righe}

    def perche_corte(self) -> str:
        """Il predicato per chi si ferma sulle righe con meno campi dell'intestazione."""
        return (f"porta righe con meno campi dell'intestazione ({', '.join(x or '(senza identificativo)' for x in self.corte[:5])}): "
                f"un separatore perso? I campi che seguono possono essere scivolati di una colonna: va sistemato a mano")

    def manca_per_decidere(self) -> list[str]:
        """Le colonne di una decisione che il file non ha: senza, una chiusura non direbbe chi l'ha decisa."""
        return [c for c in ("id",) + CAMPI_DECISIONE if c not in self._campi_letti]

    def tieni_dopo(self, rid: str, proposta_dopo: str) -> tuple[bool, bool]:
        """Per la verifica, che ricalcola la proposta di un punto: se il dopo che il file porta si tiene anche senza
        esito, e se e' della persona. Si tiene quello che una persona ha scritto - diverso da cio' che il modulo aveva
        scritto - e quello di una riga sospetta, che resta com'e' finche' qualcuno la guarda; senza il confronto, ogni
        dopo diverso dalla proposta di adesso."""
        r = self._foto.get(rid)
        stato = self.di_chi(rid)
        if stato == "vuoto":
            return False, False
        if stato == "programma":
            return False, False
        if stato in ("persona", "sospetta"):
            return True, True
        diverso = r["dopo"] != (proposta_dopo or "")
        return diverso, diverso

    def prima_diverso(self, rid: str, proposta_prima: str, proposta_dopo: str) -> str | None:
        """Per la verifica, di una riga senza esito che tieni_dopo non tiene: l'avviso, se senza il confronto, o senza la
        sua riga nel confronto, la riga porta il dopo della proposta di adesso e un prima diverso; altrimenti None. Quel prima puo' essere una
        correzione della persona sul solo prima, il prima che il programma ricalcola dal .md, o un foglio di calcolo:
        non si sa, e tenuto diventerebbe per sempre della persona. La riga prende la proposta, e l'avviso dice la
        coppia che il file portava, perche' chi l'aveva scritta la rimetta: dal giro dopo il confronto la riconosce.
        Un prima che sta alla proposta come un foglio di calcolo riscrive un valore non ha avviso: e' del programma."""
        r = self._foto.get(rid)
        if r is None or self.di_chi(rid) != "ignoto" or (r.get("esito") or "").strip():
            return None
        prima, dopo = r.get("prima") or "", r.get("dopo") or ""
        if dopo != (proposta_dopo or "") or prima == (proposta_prima or ""):
            return None
        if prima and trasformato(proposta_prima, prima):
            return None
        perche = "il file di confronto manca" if self._confronto is None else "il file di confronto non porta la riga"
        return (f"riga {rid}: il prima «{prima}» non e' quello della proposta di adesso, «{proposta_prima}», con lo "
                f"stesso dopo «{dopo}», e {perche}, cosi' non si sa chi l'ha scritto: la riga prende la "
                f"proposta. Se il prima «{prima}» era la correzione di una persona, va rimesso nel registro: dal giro "
                f"dopo il modulo lo riconosce come suo")

    # ------------------------------------------------------------ scrivere

    CAMBIATO = ("e' cambiato sul disco mentre il programma lavorava (salvato da un altro programma?): niente "
                "scritto, si rilancia")

    def _com_e_letto(self, anche_il_confronto: bool = False) -> bool:
        """Il registro sul disco e' quello letto: c'era e porta gli stessi byte, o non c'era e non c'e'; e, se si
        chiede, anche il suo file di confronto. Un errore del sistema nel rileggerli ferma come la sostituzione
        rifiutata, con la sua ragione."""
        def uguale(f: Path, letto: bytes | None) -> bool:
            if not f.exists():
                return letto is None
            return letto is not None and f.read_bytes() == letto
        try:
            return (uguale(self.f, self._byte if self.esiste else None)
                    and (not anche_il_confronto or uguale(file_confronto(self.f), self._byte_confronto)))
        except OSError as e:
            raise FuoriForma(f"non si rilegge prima di scrivere ({type(e).__name__}): niente scritto") from None

    def _scrivi_file(self, campi: list[str], righe: list[dict]):
        if not self._com_e_letto():
            raise FuoriForma(self.CAMBIATO)
        tmp = None
        try:
            tmp = accanto(self.f)
            with open(tmp, "w", encoding="utf-8-sig", newline="") as h:
                w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
                w.writeheader()
                w.writerows(righe)
        except OSError as e:
            if tmp:   # se non l'ha creato lui e' di un altro programma, che lo sta scrivendo
                tmp.unlink(missing_ok=True)
            raise FuoriForma(f"non si scrive il file accanto ({type(e).__name__}): niente scritto") from None
        # la sostituzione si riprova per poco se un altro processo tiene il file; prima di ogni tentativo si riguarda
        # che il registro sia ancora quello letto (una rilettura rifiutata, come un registro cambiato, toglie il file
        # accanto prima di fermarsi)
        def ancora_com_e_letto():
            if not self._com_e_letto():
                raise FuoriForma(self.CAMBIATO)
        try:
            sostituisci_file(tmp, self.f, ancora_com_e_letto)
        except PermissionError as e:
            raise FuoriForma(f"non si lascia sostituire ({type(e).__name__}): un altro programma lo tiene aperto? "
                             f"Niente scritto, si chiude quel programma e si rilancia") from None
        except OSError as e:
            raise FuoriForma(f"non si lascia sostituire ({type(e).__name__}): niente scritto") from None
        try:
            self._byte, self.esiste = self.f.read_bytes(), True
        except OSError as e:
            raise FuoriForma(f"e' scritto, ma non si rilegge ({type(e).__name__}): si rilancia, prima di ogni altra "
                             f"scrittura") from None
        self.corte = []

    def _scrivi_confronto(self, righe: dict[str, dict], prima=None):
        """Il file di confronto, scritto accanto e sostituito con gli stessi tentativi ravvicinati del registro. Si
        ferma con FuoriForma se la sostituzione non riesce, o se prima() la ferma: il confronto resta quello di prima."""
        f, tmp = file_confronto(self.f), None
        try:
            tmp = accanto(f)
            tmp.write_text(json.dumps({"righe": righe}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                           newline="\n")
        except OSError as e:
            if tmp:
                tmp.unlink(missing_ok=True)
            raise FuoriForma(f"ha il file di confronto {f.name} che non si scrive accanto ({type(e).__name__})") from None
        try:
            sostituisci_file(tmp, f, prima)
        except PermissionError as e:
            raise FuoriForma(f"ha il file di confronto {f.name} che non si lascia sostituire ({type(e).__name__}): "
                             f"un altro programma lo tiene aperto?") from None
        except OSError as e:
            raise FuoriForma(f"ha il file di confronto {f.name} che non si lascia sostituire "
                             f"({type(e).__name__})") from None
        self._confronto = righe
        try:
            self._byte_confronto = f.read_bytes()
        except OSError:
            self._byte_confronto = None

    def _di_adesso(self, rid: str, v: dict) -> dict:
        """La coppia della voce v del confronto che descrive la riga com'e' ora nel file: quella che la riga porta, se
        una delle due la porta; altrimenti quella principale."""
        r = self._foto.get(rid)
        coppia = (r.get("prima") or "", r.get("dopo") or "") if r is not None else None
        alternative = [v] + ([v["anche"]] if "anche" in v else [])
        # (la riga che un foglio di calcolo ha riscritto si giudica contro la coppia da cui viene)
        scelta = next((alt for alt in alternative if coppia == (alt["prima"], alt["dopo"])), None) or next(
            (alt for alt in alternative if coppia is not None and trasformazioni(alt, coppia)), v)
        return {k: scelta[k] for k in ("prima", "dopo", "persona")}

    def _passaggio(self, nuovo: dict[str, dict]) -> dict[str, dict]:
        """Il confronto da scrivere prima del registro: dice il vero sia del registro com'e' sia di quello nuovo. Una
        riga che il confronto porta tiene in «anche» la coppia di adesso; una riga del file di cui non si sa niente
        resta fuori, e resta «ignoto» comunque vada; le righe che il confronto nuovo lascia restano come sono."""
        vecchio = self._confronto or {}
        passaggio = {}
        for rid in set(vecchio) | set(nuovo):
            v, n = vecchio.get(rid), nuovo.get(rid)
            if n is None:
                passaggio[rid] = self._di_adesso(rid, v)
            elif v is None:
                if rid not in self._foto:
                    passaggio[rid] = dict(n)
            else:
                ora = self._di_adesso(rid, v)
                passaggio[rid] = dict(n) if ora == n else dict(n, anche=ora)
        return passaggio

    def _scrivi_con_confronto(self, campi: list[str], righe: list[dict], nuovo: dict[str, dict] | None) -> str | None:
        """Il registro e il suo confronto, in tre tempi, cosi' che un rifiuto in qualunque punto lasci un confronto
        che dice il vero: prima il confronto di passaggio, poi il registro, poi il confronto nuovo. Senza il confronto
        di prima - il primo giro - il registro si scrive, e poi il confronto: se questo non riesce, si resta al primo
        giro, dove di nessun dopo si sa chi l'ha scritto. Rende l'avviso da dare se l'ultimo tempo non riesce."""
        # (un altro programma che ha scritto dopo la lettura ha riscritto anche il confronto: il passaggio, fatto da
        # cio' che si era letto, lo cancellerebbe, e nemmeno il messaggio «niente scritto» direbbe il vero)
        def tutti_e_due_come_letti():
            if not self._com_e_letto(anche_il_confronto=True):
                raise FuoriForma(self.CAMBIATO)
        tutti_e_due_come_letti()
        if nuovo is not None and self._confronto is not None:
            passaggio = self._passaggio(nuovo)
            if passaggio != self._confronto:   # si riguardano anche appena prima di sostituirlo: un altro puo' aver scritto intanto
                self._scrivi_confronto(passaggio, tutti_e_due_come_letti)
        self._scrivi_file(campi, righe)
        if nuovo is None:
            return None
        primo_giro, dopo_di_me = self._confronto is None, False

        def ancora_il_mio():   # chi ha scritto il registro dopo di lui ha scritto anche il suo confronto, o lo sta scrivendo: quello buono e' il suo. Al primo giro l'altro non ne scrive, se non c'e'
            nonlocal dopo_di_me
            if dopo_di_me := not self._com_e_letto() and (not primo_giro or file_confronto(self.f).exists()):
                raise FuoriForma(self.CAMBIATO)
        try:
            self._scrivi_confronto(nuovo, ancora_il_mio)
        except FuoriForma as e:
            if dopo_di_me:
                return None
            if primo_giro:
                return (f"il registro e' scritto, e {e}: un confronto non c'e', e si resta al primo giro, dove di "
                        f"nessun dopo si sa chi l'ha scritto")
            return (f"il registro e' scritto, e {e}: il confronto resta quello di passaggio, che dice di chi e' ogni "
                    f"dopo, e si riscrive alla prossima scrittura")
        return None

    def scrivi(self, della_persona: set[str] | frozenset[str] = frozenset()) -> bool:
        """Scrive le decisioni che un programma ha preso cambiando le righe lette. della_persona nomina le righe la
        cui correzione nuova e' il testo di una persona - la rettifica che revisione.py scrive a suo nome -: nel
        confronto sono sue. Rende False, senza toccare il file,
        se nessuna riga e' cambiata. Si ferma con Perdita se una riga e' stata aggiunta o tolta, o se e' cambiato un
        campo che non e' di una decisione; con FuoriForma se il file non ha le colonne di una decisione."""
        if [r.get("id") for r in self.righe] != self._ordine:
            raise Perdita(f"{self.f.name}: una scrittura di decisioni non aggiunge, non toglie e non sposta righe")
        cambiate = []
        for r in self.righe:
            v = self._foto[r["id"]]
            diversi = [k for k in set(r) | set(v) if r.get(k) != v.get(k)]
            fuori = [k for k in diversi if k not in CAMPI_DECISIONE]
            if fuori:
                raise Perdita(f"{self.f.name}, riga {r['id']}: una scrittura di decisioni non cambia {', '.join(sorted(map(str, fuori)))}")
            # la traccia di un annullamento - chi, quando, perche' - non si perde: il commento nuovo la contiene intera
            traccia = (v.get("commento") or "").strip()
            if annullata(traccia) and traccia not in (r.get("commento") or ""):
                raise Perdita(f"{self.f.name}, riga {r['id']}: il commento nuovo perde quello dell'annullamento, che va "
                              f"tenuto (commento_nuovo)")
            if diversi:
                cambiate.append((r, diversi))
        if not cambiate:
            return False
        manca = self.manca_per_decidere()
        if manca:
            raise FuoriForma(f"non ha le colonne {', '.join(manca)}: una decisione non si puo' scrivere")
        if self.corte:
            raise FuoriForma(self.perche_corte())
        nuovo = None
        if self._confronto is not None:
            # il confronto dice cio' che il modulo ha scritto: le sole righe di cui questa scrittura ha cambiato la
            # correzione. Le altre restano come il confronto le porta, anche quando il file le porta diverse; di una
            # voce di passaggio resta la coppia che il file porta adesso
            nuovo = {rid: self._di_adesso(rid, c) for rid, c in self._confronto.items()}
            for r, diversi in cambiate:
                if "prima" in diversi or "dopo" in diversi:
                    nuovo[r["id"]] = {"prima": r.get("prima") or "", "dopo": r.get("dopo") or "",
                                      "persona": r["id"] in della_persona}
        rimasto = self._scrivi_con_confronto(self._campi_letti, self.righe, nuovo)
        self._foto = {r["id"]: dict(r) for r in self.righe}
        self._guarda()
        self.rimasto = rimasto
        if rimasto:
            self.avvisi.append(rimasto)
        return True

    def annulla(self, rid: str, chi: str, perche: str, oggi: str) -> dict:
        """Annulla la chiusura della riga rid e la scrive: l'esito, il nome e la data si tolgono, e il commento dice
        chi annulla, oggi, il perche' e che cosa la riga portava, commento compreso, cosi' che niente di cio' che era
        scritto si perda. Vale per ogni chiusura, dei giudici, di una persona o della regola generale: e' la stessa
        forma, l'esito vuoto e un commento. Rende i campi che la riga portava. Si ferma con NonSiAnnulla, senza
        scrivere, se la riga non c'e', se non porta un esito o se manca chi annulla o il perche'; con FuoriForma come
        ogni scrittura di decisioni."""
        chi, perche = (chi or "").strip(), (perche or "").strip()
        if not chi:
            raise NonSiAnnulla(f"riga {rid}: manca il nome di chi annulla la chiusura")
        if not perche:
            raise NonSiAnnulla(f"riga {rid}: manca il perche' dell'annullamento, che resta nel commento")
        r = self.riga(rid)
        if r is None:
            raise NonSiAnnulla(f"il registro {self.f.name} non porta la riga {rid}")
        if not (r.get("esito") or "").strip():
            raise NonSiAnnulla(f"la riga {rid} non e' chiusa: non porta un esito, e non c'e' niente da annullare")
        # (i controlli di scrivi prima di toccare la riga: fermandosi, la riga letta resta com'era)
        manca = self.manca_per_decidere()
        if manca:
            raise FuoriForma(f"non ha le colonne {', '.join(manca)}: una decisione non si puo' scrivere")
        if self.corte:
            raise FuoriForma(self.perche_corte())
        era = {k: r.get(k) or "" for k in CAMPI_FIRMA}
        storia = (f"era «{era['esito'].strip()}» di {era['chi'].strip() or 'nessun nome'}, "
                  f"{era['quando'].strip() or 'senza data'}"
                  + (f"; il commento era «{era['commento']}»" if era["commento"].strip() else ""))
        r.update(esito="", chi="", quando="", commento=f"{ANNULLATO}{chi} il {oggi}: {perche} ({storia})")
        try:
            self.scrivi()
        except (FuoriForma, Perdita):
            r.update(era)
            raise
        return era

    def sostituisci(self, righe: list[dict], della_persona: dict[str, bool]):
        """Scrive il registro intero che la verifica ha ricalcolato, con tutte le colonne. della_persona dice, per ogni
        punto di adesso, se il dopo scritto nella sua riga e' quello della persona (tieni_dopo). Si ferma con Perdita se
        una riga del file manca, se cambia un esito, un nome, una data o un commento che il file porta - un commento puo'
        prenderne un altro davanti (commento_nuovo) -, o se cambia il
        prima o il dopo di una correzione che si tiene: quella che il modulo sa della persona, anche in una riga di
        storia, e quella che tieni_dopo ha detto di tenere, anche al primo giro; con FuoriForma se il file porta righe con meno campi
        dell'intestazione, perche' riscritte intere i loro campi scivolati sembrerebbero decisi."""
        if self.corte:
            raise FuoriForma(self.perche_corte())
        nuove = {r["id"]: r for r in righe}
        if len(nuove) != len(righe):
            raise Perdita(f"{self.f.name}: due righe con lo stesso identificativo nel registro ricalcolato")
        for rid, v in self._foto.items():
            r = nuove.get(rid)
            if r is None:
                raise Perdita(f"{self.f.name}: la riga {rid} c'e' nel file e non nel registro ricalcolato")
            persi = [k for k in CAMPI_FIRMA if (v.get(k) or "") and r.get(k) != v[k]
                     and not (k == "commento" and (r.get(k) or "").endswith(TRA_I_COMMENTI + v[k].strip()))]
            if persi:
                raise Perdita(f"{self.f.name}, riga {rid}: il registro ricalcolato cambia {', '.join(persi)}, che il file porta")
            tenuta = self.di_chi(rid) in ("persona", "sospetta") or bool(della_persona.get(rid))
            cambia = [k for k in ("prima", "dopo") if tenuta and (v.get(k) or "") and r.get(k) != v[k]]
            if cambia:
                raise Perdita(f"{self.f.name}, riga {rid}: il registro ricalcolato cambia {' e '.join(cambia)} della "
                              f"correzione che si tiene, scritta da una persona o di cui non si sa chi l'ha scritta")
        confronto: dict[str, dict] = {}
        for rid, r in nuove.items():
            coppia = {"prima": r.get("prima") or "", "dopo": r.get("dopo") or ""}
            v, di_prima = self._foto.get(rid), (self._confronto or {}).get(rid)
            if rid in self.sospette and v is not None and (v.get("prima") or "", v.get("dopo") or "") == (coppia["prima"], coppia["dopo"]):
                # la riga sospetta resta sospetta finche' il file la porta cosi': il confronto tiene cio' che c'era
                confronto[rid] = self._di_adesso(rid, di_prima)
            elif rid in della_persona:
                confronto[rid] = dict(coppia, persona=bool(della_persona[rid]))
            elif v is not None and self._stati.get(rid, "ignoto") != "ignoto":
                # una riga di storia: resta com'e', con cio' che se ne sapeva
                confronto[rid] = dict(coppia, persona=self._stati[rid] != "programma")
            # di una riga di storia di cui non si sa niente il confronto tace: se il punto torna, vale la regola del
            # primo giro
        rimasto = self._scrivi_con_confronto(list(CAMPI_REGISTRO), righe, confronto)
        self.campi = self._campi_letti = list(CAMPI_REGISTRO)
        self.righe = righe
        self._foto = {r["id"]: dict(r) for r in righe}
        self._ordine = [r["id"] for r in righe]
        self._guarda()
        self.rimasto = rimasto
        if rimasto:
            self.avvisi.append(rimasto)

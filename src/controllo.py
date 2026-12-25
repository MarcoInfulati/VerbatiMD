"""Il controllo della persona: un file unico per documento, con tutto quello che resta da guardare.

Uso:
  python controllo.py prepara <pdf> [--nome sezione]   -> <lavoro>/controllo-<documento>[-sezione].md
       stampa il file e quante voci ha in ogni parte, «(A n, B n, C n)», e «D n» se ci sono punti la cui correzione
       proposta dai giudici aspetta una risposta: quelli non stanno nel file, li prepara
       revisione.py, e il controllo in chat li chiede dopo i punti aperti, con la correzione disegnata
  python controllo.py leggi   <pdf> [--nome sezione] --chi "Nome"
       legge le risposte scritte nel file: le «ok» vanno nel registro, nella tabella dei simboli e nel
       campione a nome della persona, e cosi' un simbolo scritto fra apici inversi (`ṁ`); le altre
       risposte vengono elencate, per chi prepara la correzione che la persona ha scritto. Un «ok» vale
       per la proposta che il file mostra: se nel registro o nella tabella dei simboli la proposta e'
       cambiata dopo che il file e' stato scritto, la risposta resta da guardare, e cosi' una risposta il
       cui codice non ha piu' la sua riga. Nel campione una risposta diversa da «ok» dice che cosa non va, come chiedono le
       istruzioni del file, e si registra come errore a nome della persona; una risposta incerta - «?»
       o «non so...» - resta aperta. Un «ok» vale come correzione solo dove la proposta ha il prima e il
       dopo, perche' solo allora verifica.py la porta nel .md; altrove va fra le altre risposte. Su un
       punto la cui chiusura e' stata annullata il commento di leggi va davanti a quello che la riga porta,
       separato da « · »: chi ha annullato, quando e perche' resta nel registro.
       Per un libro serve --nome: il registro e il campione sono di una sezione; la tabella dei simboli
       e' una sola per tutto il libro, come la scrive verifica.py.
  python controllo.py rispondi <pdf> [--nome sezione] --codice <p:id|s:chiave|c:id>
                               --esito corretto|sbagliato|descritto|commento [--testo "..." | --file <f>]
                               [--sostituisci]
       scrive nel file, dopo **Risposta:** della voce, la risposta della persona: «ok»; per «È sbagliato»
       «sbagliato: «pezzo del .md» → «testo che vede»» su un punto, il carattere fra apici inversi su un
       carattere del PDF, «sbagliato: …» sul campione; «descritto: …» per un problema descritto senza il testo
       giusto, su ogni voce; «commento: …» per il campo libero. Una descrizione: su un punto leggi la scrive nel
       commento della riga, «problema descritto da <chi> il <data>: …», e il punto resta aperto, senza esito, e torna
       alla persona con la descrizione; sul campione e' un errore a suo nome; su un carattere del PDF resta da guardare.
       leggi stampa in fondo le descrizioni del giro, perche' quelle che si ripetono diventino regole. leggi registra: il
       testo di un punto diventa la correzione a nome della persona, se il pezzo non porta un «$» e sta una
       volta sola nella riga del .md; un testo uguale al pezzo del .md dice che il .md e' giusto, e chiude il
       punto con «ok» senza toccare il .md; un commento non si registra mai. Nel testo di un punto un apice o un
       pedice si scrive a parole, «T[apice 4]», «Q[pedice c]», e leggi lo scrive nella forma del .md: in LaTeX
       se il pezzo sta in una formula, «T^{4}», nel testo come pdf2md.py, «T⁴», o «fins.$^{14–16}$» dove un
       carattere non ha la sua forma in apice; un apice o un pedice a parole che non si chiude, vuoto, o con
       un «$», una graffa o una «[» che non apre un altro livello, rispondi non lo scrive e leggi non lo registra.
       Il testo di un punto passa dall'anteprima: una correzione che il programma non sa disegnare rispondi non la
       scrive, perche' la persona non l'ha vista.
  python controllo.py messaggio <pdf> [--nome sezione]
       il controllo in chat: stampa in JSON il prossimo messaggio per la persona, scritto per intero, con i ritagli da
       mandarle prima e la sua impronta; quando ogni voce ha una risposta, «messaggio» e' null. Dei testi e dei disegni che
       la pagina ha e il .md no non c'e' un messaggio: «da_scrivere» li da' alla sessione, quelli di una pagina insieme, con i
       ritagli, la copia dove scriverli e il comando che la mostra alla persona. Un ritaglio ha due
       segni - il giallo sul tratto da leggere, la riga rossa sotto il punto o sotto il pezzo che lo contiene -, il solo
       giallo quando il programma non ritrova il punto, la zona senza segni quando non ritrova nemmeno il tratto; un
       ritaglio che non si rifa' si dice con un AVVISO sull'uscita degli errori, con la voce e l'errore
  python controllo.py risposta <pdf> [--nome sezione] --impronta <del messaggio> --file <f> (o --testo "...")
       le parole della persona al messaggio, com'erano: registra i «sì», detti a tutte le voci o a una con il suo numero («1: sì
       2: zero»), e il simbolo scritto da solo a un carattere del PDF, che il messaggio dopo ripete; rende alla sessione le
       altre voci con le parole che le riguardano, anche un «sì» con qualcosa in piu', o il messaggio che di un «sì» chiede la
       ragione. --file le legge da un file, a capo compresi, senza la sola fine riga in coda
       Un «sì» che cambia il testo entra subito nel .md. Per le voci da correggere «copia» e' il file che la sessione
       corregge, con riscrivi.py, e «riga» dove la voce sta.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --codice libera-<id> --esito ritira [--testo "..."]
       il ritiro di una correzione libera che il registro _raw/correzioni-libere[-sezione].json porta, a nome della
       persona: una libera che pdf2md non applica tiene il documento non verificato. Primo tempo, l'anteprima: stampa in
       JSON il messaggio per la chat e, in «conferma», il comando intero del secondo tempo, con il Python che gira e il
       percorso del programma, da lanciare com'e'. Niente si registra. Il registro resta in sola aggiunta: la correzione
       resta, e il ritiro e' una riga di «ritirate»; pdf2md.py, la verifica e go.py non la contano piu'.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --codice c:<id> --esito corretto [--testo "..."]
       la risposta di una voce del campione gia' registrata come errore cambia in «ok», con la stessa anteprima e la
       stessa conferma, --conferma <impronta>: leggi non sostituisce una riga del campione gia' rivista.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --codice c:<id> --libera libera-<id>
       lega una voce del campione registrata come errore alla correzione libera che lo sistema, con la stessa anteprima
       e la stessa conferma: la voce resta un errore trovato dalla persona, e la verifica la conta fra quelli corretti
       quando pdf2md ha applicato la correzione e la persona non l'ha ritirata; quando ogni errore del campione e'
       corretto, e l'ultimo giro ne ha trovato almeno uno, la verifica estrae un giro nuovo. Chi lega e quando stanno nelle colonne legata_da e legata_il.
       Cambiarla in «ok» direbbe invece che il .md era giusto.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --conferma <impronta>
       il secondo tempo, al «sì» della persona: rifa' l'anteprima sul registro e sul campione di adesso e, se e' la
       stessa, scrive a nome della persona. Nel .md e nello stato vale al giro dopo di pdf2md.py e della verifica: lo fa
       il lancio di go.py avanti che la riga stampa per intero, anche se il documento e' gia' chiuso; se il documento
       aspetta il controllo in chat, la riga dice invece che vale a controllo finito, con go.py controllato, e se il
       documento aspetta i giudici o la rilettura, quando la coda lo porta al controllo.
       Una correzione nuova del testo non passa di qui: la sessione corregge la copia del .md, con riscrivi.py.
  python controllo.py campione-libro <cartella del libro>
       -> <lavoro>/controllo-<libro>-campione.md, un campione trasversale di tutte le sezioni
  python controllo.py leggi-campione-libro <cartella del libro> --chi "Nome"
       legge le risposte di quel file nei campioni delle sezioni, con le stesse regole del campione

Parti del file:
  A. punti aperti (ritaglio, testo nel .md, proposta della verifica)
  B. caratteri del PDF da confermare (ritaglio con la parola in giallo e la riga rossa sotto il carattere)
  C. campione a caso degli elementi gia' dati per buoni

Dopo «leggi» va lanciato verifica.py <pdf> [--nome x] --aggiorna.
"""
import argparse
import collections
import contextlib
import csv
import datetime
import difflib
import hashlib
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from luoghi import LAVORO  # noqa: E402
import persona  # noqa: E402
import riscrivi  # noqa: E402
# le parole che dicono «sì», e le poche che un «sì» puo' avere intorno senza chiedere e senza descrivere niente: «sì a tutte», «ok, grazie»,
# «sì, così è giusto». L'elenco e' di quelle ammesse: ogni altra parola dice altro - una correzione da fare, un dubbio, un'altra voce -, e
# un elenco di quelle escluse lascerebbe passare «ok, correggilo»
SI = {"ok", "okay", "si", "sì", "si'", "va bene", "vanno bene", "bene", "confermo"} \
    | {radice + coda for radice in ("giust", "corrett", "esatt", "perfett") for coda in "aoei"}
INTORNO_AL_SI = {"è", "e'", "sono", "così", "cosi'", "cosi", "tutto", "tutta", "tutti", "tutte", "a tutto", "a tutti", "a tutte",
                 "per tutto", "per tutti", "per tutte", "grazie"}
# il simbolo che la persona vede si scrive fra apici inversi: una risposta a parole, anche corta
# come «No.», non deve mai diventare il carattere che entra nel .md
SIMBOLO = re.compile(r"^`([^`\s]{1,3})`$")
# verifica.py legge conferma come una decisione quando vale una di queste parole (il suo SI_CONFERMA e il suo
# NO_CONFERMA), anche con un punto, una virgola o un esclamativo, e come una conferma da rifare quando porta un «?»: un simbolo
# che coincide con una di loro non si puo' scrivere li', e va alla persona. controllo.py non
# importa verifica.py, che vuole pypdfium2 e MinerU: prova_controllo.py misura su valore_attivo quali parole
# verifica.py prende per una decisione - ogni carattere singolo del piano di base di Unicode, e le parole di
# due o tre lettere minuscole - e le confronta con queste.
DECISIONI_DI_VERIFICA = {"si", "sì", "ok", "s", "x", "yes", "sí", "si'", "no", "non"}
# nel campione, una risposta che dice di non saper decidere non e' un errore affermato dalla persona: una
# domanda («ok?»), un «non so», «non lo so» o «non saprei», «forse», «boh», «non sono sicuro» o «non sicuro», un
# «incerto», un dubbio
INCERTA = re.compile(r"\?|\bnon\s+(?:lo\s+)?(?:so|saprei)\b|\bforse\b|\bboh\b|\bnon\s+(?:ne\s+)?(?:sono\s+)?sicur"
                     r"|\bincert|\bdubbi", re.I)


def parola(s: str) -> str:
    """Una risposta come parola da riconoscere: la forma composta delle lettere accentate («ì» scritta come i e accento
    si legge «ì») e l'apostrofo dritto al posto di quello tipografico («si’» si legge «si'»), che molti editor
    scrivono da se'. Il carattere che la persona scrive come valore resta com'e'."""
    return unicodedata.normalize("NFC", s).replace("\u2019", "'").replace("\u2018", "'")


def e_ok(s: str) -> bool:
    """Se una risposta dice «sì» e nient'altro: una parola di SI, e intorno solo parole di SI e di INTORNO_AL_SI. Vale anche fra
    apici inversi, come le istruzioni del file scrivono «ok», con un punto in coda, e con le due cose insieme («`ok`.»). Un «?», un
    «non» o un numero la rendono un'altra cosa."""
    n = parola(s).strip(" \t\n`.!*_").lower()
    # le espressioni di due parole valgono intere: «va corretto» e «a tutti i costi» non sono un «sì»
    insieme = re.sub(r"\b(va|vanno|a|per)\s+(bene|tutt[eio])\b", r"\1_\2", n)
    parole = [p.replace("_", " ") for p in re.split(r"[\s,;.!]+", insieme) if p]
    return any(p in SI for p in parole) and all(p in SI or p in INTORNO_AL_SI for p in parole)


# le parole con cui la persona ripete la domanda di un messaggio che chiama un refuso dell'autore cio' che la pagina stampa. Un «non» davanti resta, e non e' un «sì»
CHE_E_UN_REFUSO = re.compile(r"\b(?:(?:è|e'|sono)\s+)?(?:(?:proprio|davvero)\s+)?(?:(?:un|dei|due|tutti)\s+)?refus[oi](?:\s+(?:dell['’]\s?autore|della\s+pagina|di\s+stampa))?\b", re.I)
# la nota di una risposta a una riga del campione gia' rivista: la riga resta com'era, e la risposta si guarda
GIA_RIVISTA = " (riga gia' rivista: resta com'era)"


def frase_di_testo(r: dict) -> bool:
    """Se la riga del campione e' una frase di solo testo, senza formule: si mostra com'e' letta, senza i segni del
    Markdown e senza la lettura a parole delle formule, che prenderebbe un trattino basso per un pedice."""
    return r.get("tipo") not in ("formula", "riga di tabella", TIPO_GIUDICI) and "$" not in (r.get("nel_md") or "")


def frase_visibile(r: dict) -> str:
    """La frase di una riga del campione come la legge chi legge, senza i segni del Markdown: la persona confronta la
    frase con il PDF, dove quei segni non ci sono, e li direbbe sbagliati. La sua risposta torna nel sorgente con
    verifica.correzione_dal_campione, che tocca le sole parole che cambiano. Una formula, una riga di tabella e una
    chiusura dei giudici restano com'erano: hanno la loro lettura a parole."""
    testo = r.get("nel_md") or ""
    if not frase_di_testo(r):
        return testo
    try:
        import verifica as V
    except ImportError:
        return testo
    return V.testo_visibile(testo)[0]


def frase_mostrata(r: dict) -> str:
    """Cio' che il controllo mostra di una riga del campione: una frase di testo come la legge chi legge; una formula, una
    riga di tabella e una chiusura dei giudici a parole. Una frase di testo non passa dalla lettura delle formule, che
    prenderebbe il trattino basso di un indirizzo per un pedice."""
    testo = frase_visibile(r)
    if frase_di_testo(r):
        return testo
    try:
        import revisione as RV
        return RV.leggibile(testo)
    except Exception:  # noqa: BLE001
        return testo


def esito_campione(r: dict, v: str, chi: str, oggi: str) -> bool:
    """Scrive nella riga del campione l'esito della risposta v; dice se la risposta va elencata. Una riga gia'
    rivista non si sostituisce: in un libro la stessa voce si chiede nel file della sezione e in quello del campione
    del libro, e il giudizio scritto prima resta, con la risposta nuova da guardare. Una voce chiesta di nuovo porta
    nel commento la risposta di prima: il giudizio nuovo la supera, e un «ok» lascia il commento vuoto, perche' il
    certificato non mostri accanto a «ok» lo sbagliato di una risposta che non vale piu'."""
    if (r.get("esito") or "").strip():
        return True
    if v.strip().startswith("commento:"):
        return True  # un commento non e' un giudizio: non si registra, e resta da guardare
    if descrizione_della_risposta(v):
        # la persona ha scelto «È sbagliato» e descritto il problema: e' un errore a suo nome anche se le sue parole
        # portano un «?» o un «forse», e il commento resta nella forma «descritto: », che non diventa una correzione
        r.update(esito="errore", chi=chi, quando=oggi, commento=v.strip())
        return True
    if e_ok(v):
        superato = (r.get("commento") or "").startswith(persona.DA_RICHIEDERE)
        r.update(esito="ok", chi=chi, quando=oggi, **({"commento": ""} if superato else {}))
        return False
    if not INCERTA.search(parola(v)):
        r.update(esito="errore", chi=chi, quando=oggi, commento=v)
    return True


def leggi_csv(f: Path):
    with open(f, encoding="utf-8-sig", newline="") as h:
        r = csv.DictReader(h, delimiter=";")
        return list(r.fieldnames or []), list(r)


def registro_del(f: Path) -> persona.Registro:
    """Il registro, letto dal suo modulo con la serie di controlli di ogni programma; un registro che non e' nella
    forma che i programmi riscrivono ferma, con la ragione."""
    try:
        R = persona.Registro(f)
    except persona.FuoriForma as e:
        sys.exit(f"il registro {f} {e}")
    if R.vuoto:
        # un salvataggio troncato si presenterebbe come un documento senza niente da guardare
        sys.exit(f"il registro {f} e' vuoto, non porta nemmeno l'intestazione: va ripreso da una copia")
    return R


class Cambiato(Exception):
    """Il file da sostituire non e' piu' quello letto: chi lo teneva aperto l'ha salvato nel frattempo."""


def sostituisci_con_attese(tmp: Path, f: Path, prima=None) -> str | None:
    """Sostituisce f con il file accanto tmp per la via di persona.sostituisci_file: un rifiuto momentaneo - chi
    controlla i file appena scritti, chi li indicizza - si riprova per poco; se dura, il file accanto si toglie. None
    se la sostituzione riesce, altrimenti che cosa dire. L'eccezione di prima() passa a chi chiama."""
    try:
        persona.sostituisci_file(tmp, f, prima)
    except PermissionError as e:
        return (f"{f.name} non si lascia sostituire ({type(e).__name__}): un altro programma lo tiene aperto? Niente "
                f"scritto, si rilancia")
    except OSError as e:
        return f"{f.name} non si lascia sostituire ({type(e).__name__}): niente scritto, si rilancia"
    return None


def scrivi_csv(f: Path, campi, righe):
    """Scrive il CSV in un file accanto e poi lo sostituisce, come verifica.py: un errore a meta' lascia il file di
    prima, con gli esiti e le conferme delle persone."""
    try:
        tmp = persona.accanto(f, riguarda=True)
    except OSError as e:
        sys.exit(f"CONTROLLO - {riscrivi.non_si_scrive(e)}")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(righe)
    perche = sostituisci_con_attese(tmp, f)
    if perche:
        sys.exit(f"CONTROLLO - {perche}")


class Doc:
    def __init__(self, pdf: Path, nome: str | None):
        self.pdf, self.nome = pdf, nome
        self.dir = pdf.parent
        self.raw = self.dir / "_raw"
        self.suf = f"-{nome}" if nome else ""
        self.rel = f"{self.dir.name}/_raw/"
        # accanto alla cartella del documento, e non nella cartella dei luoghi: una copia del lavoro, lanciata con --lavoro, metterebbe il
        # suo controllo nell'originale, sopra quello con le risposte della persona
        self.file = self.dir.parent / f"controllo-{self.dir.name}{self.suf}.md"
        # la tabella dei simboli e' una per documento, anche per un libro: verifica.py la scrive senza il
        # nome della sezione, e una conferma scritta altrove non la raggiungerebbe
        self.simboli = self.raw / "simboli.csv"

    def f(self, base: str) -> Path:
        return self.raw / f"{base}{self.suf}.csv"

    @property
    def md(self) -> Path:
        return self.dir / (f"{self.nome}.md" if self.nome else "testo.md")


def testo_md(d: "Doc") -> str:
    """Il testo del .md, vuoto se non si legge."""
    try:
        return d.md.read_text(encoding="utf-8")
    except OSError:
        return ""


# quante lettere e cifre la finestra del registro deve avere perche' la riga che la porta si cerchi in tutto il .md: una
# finestra corta sta in molte righe, e la riga del registro resta
CERCA_IN_TUTTO = 12


def riga_del_campione(d: "Doc", r: dict) -> int | None:
    """La riga del .md di adesso dove comincia il paragrafo che porta una voce del campione: quella segnata il giorno
    dell'estrazione invecchia a ogni paragrafo aggiunto o tolto. Fra due paragrafi con le stesse parole vale il piu' vicino a
    quella; None se nessuno le porta piu'."""
    cerca, vecchia = _alnum(r.get("nel_md") or ""), int(r["riga"]) if (r.get("riga") or "").isdigit() else 0
    if not cerca or not d.md.is_file():
        return None
    inizio, dove = 1, []
    for b in riscrivi.blocchi_di(d.md.read_text(encoding="utf-8")):
        if cerca in _alnum(b):
            dove.append(inizio)
        inizio += b.count("\n") + 2
    return min(dove, key=lambda n: abs(n - vecchia), default=None)


def riga_del_md(d: "Doc", r: dict) -> tuple[int, str] | None:
    """La riga del .md com'e' sul disco dove sta il punto, con il suo numero contato su quel file. Il numero del
    registro e' la riga dove comincia il blocco del punto, nel .md che la verifica ha letto: il punto puo' stare piu'
    sotto nel blocco - una riga di tabella, la formula fra due righe «$$», un blocco di piu' righe -, e il .md puo'
    essere cambiato dopo la verifica. Vale, in quest'ordine: la riga del registro, se porta la finestra del registro
    (le sole lettere e cifre); la prima riga del blocco che comincia li' a portarla; la sola riga del .md che la porta,
    se la finestra e' abbastanza lunga da non stare per caso in un'altra riga; altrimenti la riga del registro."""
    try:
        righe = d.md.read_text(encoding="utf-8").split("\n")
        n = int(r.get("riga") or 0)
    except (OSError, ValueError):
        return None
    if not 1 <= n <= len(righe):
        return None
    cerca = _alnum(r.get("md", ""))
    if not cerca or cerca in _alnum(righe[n - 1]):
        return n, righe[n - 1]
    k = n - 1
    while k < len(righe) and righe[k].strip():
        if cerca in _alnum(righe[k]):
            return k + 1, righe[k]
        k += 1
    if len(cerca) >= CERCA_IN_TUTTO:
        tutte = [k for k, x in enumerate(righe) if cerca in _alnum(x)]
        if len(tutte) == 1:
            return tutte[0] + 1, righe[tutte[0]]
    return n, righe[n - 1]


def leggibile(testo: str) -> list[str]:
    """Il testo del .md scritto in modo che il visore lo mostri come si legge (formule comprese):
    una riga di tabella come tabellina; un pezzo con le formule spezzate a meta', tra apici di codice."""
    if testo.startswith("|"):
        return riga_leggibile(testo)
    if len(re.findall(r"(?<!\\)\$", testo)) % 2:
        return [f"`{testo}`"]
    return ["> " + testo]


def chiave_simbolo(r: dict) -> str:
    return f"{r['font']} {r['codice']}"


def conferma_riconosciuta(conf: str) -> bool:
    """Se verifica.py legge la conferma come una decisione o come il carattere giusto. Una parola di quattro o piu'
    lettere («giusto») o una risposta con il «?» per verifica.py non e' una conferma, e la riga resta da confermare
    (la sua conferma_simbolo, che prova_controllo.py confronta con questa)."""
    if not (conf or "").strip():
        return False
    n = parola(conf).strip().strip(" .!,;:").lower()
    if n in DECISIONI_DI_VERIFICA:
        return True
    return not (re.fullmatch(r"[^\W\d_]{4,}", n) or "?" in n or re.search(r"\s", n))


def si_senza_valore(r: dict) -> bool:
    """Un sì scritto a una riga senza valore proposto (il «?» del rapporto): per verifica.py non conferma niente, e
    la riga resta da confermare con il carattere giusto."""
    n = parola(r.get("conferma") or "").strip().strip(" .!,;:").lower()
    return n in DECISIONI_DI_VERIFICA and n not in ("no", "non") and not (r.get("vale") or "")


def sezioni_della_riga(r: dict, campo: str = "sezioni") -> set[str]:
    """Le sezioni di una colonna di sezioni di una riga della tabella dei simboli - di norma quelle che l'hanno
    prodotta -, come verifica.py le scrive: un elenco JSON, o un nome solo scritto a mano; vuoto se la colonna manca."""
    v = (r.get(campo) or "").strip()
    if not v:
        return set()
    try:
        x = json.loads(v)
    except ValueError:
        return {v}
    return {str(y) for y in x if str(y)} if isinstance(x, list) else {str(x)}


def vale_mostrato(r: dict) -> str:
    """Il simbolo che la riga fa valere, come la domanda lo nomina: quello che la persona ha scritto, se ha scritto un
    simbolo, o la proposta."""
    conf = (r.get("conferma") or "").strip()
    if conf and conferma_riconosciuta(conf) and parola(conf).strip(" .!,;:").lower() not in DECISIONI_DI_VERIFICA:
        return conf.rstrip(" .!,;:") or conf
    return r.get("vale") or ""


def presenti_della_sezione(d) -> set | None:
    """Le chiavi (font, carattere) dei caratteri che la sezione porta, dai conteggi che verifica.py scrive accanto alla
    tabella dei simboli; None se i conteggi della sezione non ci sono ancora."""
    try:
        # utf-8-sig, come la leggi_conteggi di verifica.py: un file risalvato con il segno iniziale si legge uguale
        conti = json.loads((d.raw / "simboli-conteggi.json").read_text(encoding="utf-8-sig"))
        qui = conti[d.nome or "-"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    out = set()
    for ck in qui if isinstance(qui, dict) else ():
        font, _, codice = ck.rpartition("\t")
        try:
            out.add((font, chr(int(codice, 16))))
        except ValueError:
            continue
    return out


def sezioni_confermate(r: dict) -> set[str]:
    """Le sezioni in cui una persona ha visto un esempio della riga; una conferma di una tabella scritta prima che la
    colonna confermata_in ci fosse vale per le sezioni che la riga nominava allora, una scritta a mano con la colonna
    vuota per nessuna (la sezioni_confermate di verifica.py)."""
    if "confermata_in" not in r:
        return sezioni_della_riga(r)
    return sezioni_della_riga(r, "confermata_in")


def confermata_qui(r: dict, qui: str) -> bool:
    """Se una persona ha visto un esempio della riga in questa sezione; in un libro una riga confermata che non nomina
    sezioni non e' confermata in nessun capitolo (la confermata_qui di verifica.py)."""
    conf = sezioni_confermate(r)
    return qui in conf if conf else qui == "-"


def chiave_della_riga(r: dict) -> tuple[str, str] | None:
    """La chiave (font, carattere) di una riga della tabella dei simboli, o None se il codice non e' un carattere."""
    try:
        return r["font"], chr(int((r.get("codice") or "").removeprefix("U+"), 16))
    except (KeyError, ValueError, OverflowError):
        return None


def presente(r: dict, presenti: set | None) -> bool:
    """Se il carattere della riga compare nella sezione (presenti: le sue chiavi, o None se non si sanno)."""
    key = chiave_della_riga(r)
    return presenti is not None and key is not None and key in presenti


def della_sezione(r: dict, qui: str) -> bool:
    """Se la sezione, da sola, produce la riga; una riga senza la colonna delle sezioni e' di ogni sezione, e un elenco
    vuoto dice che la riga viene dalla somma delle sezioni (la della_sezione di verifica.py)."""
    if not (r.get("sezioni") or "").strip():
        return True
    return qui in sezioni_della_riga(r)


def simbolo_del_capitolo(r: dict, qui: str) -> str | None:
    """Dove la persona ha rifiutato l'esempio, il simbolo che vi ha scritto, o "" se ha detto solo «no» o se la cella
    non porta un simbolo che possa entrare nel testo; None dove non ha rifiutato (la simbolo_del_capitolo di
    verifica.py, con la sua simbolo_del_rifiuto: la voce nella forma {"simbolo", "chi"}, con il nome, e un simbolo di
    uno a tre caratteri senza spazi che non e' una decisione o una domanda)."""
    if qui not in sezioni_della_riga(r, "rifiutata_in"):
        return None
    try:
        x = json.loads(r.get("rifiuti") or "{}")
    except ValueError:
        return ""
    v = x.get(qui, "") if isinstance(x, dict) else ""
    if not isinstance(v, dict) or not isinstance(v.get("simbolo"), str) or not isinstance(v.get("chi"), str):
        return ""
    if not v["chi"].strip():
        return ""
    s = v["simbolo"].strip()
    s = s.rstrip(" .!,;:") or s
    return s if simbolo_del_capitolo_valido(s) else ""


def simbolo_del_capitolo_valido(s: str) -> bool:
    """Se un simbolo scritto per un capitolo puo' entrare nel testo (la simbolo_del_capitolo_valido di verifica.py, che
    prova_controllo.py confronta con questa): da uno a tre caratteri senza spazi, senza «?», e non una decisione,
    nemmeno con l'apostrofo tipografico, l'accento staccato o i segni di enfasi intorno."""
    n = parola(s).strip(" \t`.!*_,;:").lower()
    return bool(re.fullmatch(r"[^`\s]{1,3}", s)) and "?" not in s and n not in DECISIONI_DI_VERIFICA


def simbolo_valido_qui(s: str) -> bool:
    """Se il simbolo che la persona scrive per il suo capitolo, come leggi lo scrive nella colonna rifiuti (senza il
    punto in coda), e' uno che la verifica fa entrare nel testo: chi scrive la cella applica la regola di chi la legge."""
    return simbolo_del_capitolo_valido(s.rstrip(" .!,;:") or s)


def riga_senza_proposta(r: dict) -> dict:
    """La riga come la si chiede dove la persona ha rifiutato l'esempio senza scrivere il simbolo: senza proposta, cosi'
    la domanda e' «che simbolo e'»."""
    return dict(r, vale="", conferma="")


def simbolo_scritto(s: str) -> bool:
    """Un simbolo scritto dalla persona fra apici inversi che e' un carattere, e non una decisione o una domanda."""
    return parola(s).strip(".!,;:").lower() not in DECISIONI_DI_VERIFICA and "?" not in s and not e_ok(s)


def esempio_dovuto(r: dict, qui: str, presenti: set | None) -> bool:
    """Se la riga, confermata altrove, chiede un esempio in questa sezione: ha un simbolo che vale, il carattere
    compare qui, e qui nessuno ne ha visto un esempio, ne' lo ha rifiutato (la esempio_dovuto di verifica.py)."""
    conf = (r.get("conferma") or "").strip()
    if presenti is None or not conf or not conferma_riconosciuta(conf) or si_senza_valore(r) or not vale_mostrato(r) \
            or parola(conf).strip(" .!,;:").lower() in ("no", "non"):
        return False
    return presente(r, presenti) and not confermata_qui(r, qui) and qui not in sezioni_della_riga(r, "rifiutata_in")


def da_confermare(r: dict, qui: str = "-", presenti: set | None = None) -> bool:
    """Le righe che verifica.py tiene da confermare per la sezione qui (il suo nome, o «-»): quelle proposte o da
    decidere senza conferma che la sezione produce, e le proposte anche dove si applicano; quelle con una conferma che
    non riconosce o un sì senza valore proposto, dove sono della sezione o il carattere compare; quelle confermate
    altrove di cui qui si deve vedere un esempio, e quelle di cui qui si aspetta il simbolo dopo un «no» (la sua simboli_da_confermare, che prova_controllo.py confronta con
    questa)."""
    conf = (r.get("conferma") or "").strip()
    if not conf:
        applicata = (r.get("stato") == "proposta" and presente(r, presenti)
                     and qui not in sezioni_della_riga(r, "rifiutata_in"))
        return ((r.get("stato") in ("proposta", "da decidere") and (della_sezione(r, qui) or applicata))
                or (presente(r, presenti) and simbolo_del_capitolo(r, qui) == ""))
    return (((not conferma_riconosciuta(conf) or si_senza_valore(r)) and (della_sezione(r, qui) or presente(r, presenti)))
            or esempio_dovuto(r, qui, presenti) or (presente(r, presenti) and simbolo_del_capitolo(r, qui) == ""))


# i due segni del ritaglio, gli stessi per le tre parti del controllo e per la revisione: il giallo dice dove leggere,
# la riga rossa dove guardare con attenzione. Il giallo moltiplica i colori della pagina: il bianco diventa giallo e
# l'inchiostro resta scuro, e i caratteri sotto si leggono come senza. La riga rossa e' spessa in proporzione alla scala
# del ritaglio, SPESSORE_ROSSO pixel per ogni unita' di scala piu' uno: sette a scala 3
GIALLO = (255, 226, 64)
ROSSO = (220, 0, 0)
SPESSORE_ROSSO = 2
# la riga rossa non tocca l'inchiostro: fra lei e la parte piu' bassa dei caratteri sopra resta questo spazio, in pixel
# per unita' di scala. Inchiostro e' un pixel della pagina, prima del giallo, piu' scuro di INCHIOSTRO su 255
SPAZIO_ROSSO = 1
INCHIOSTRO = 200


def _scuro(p) -> bool:
    if isinstance(p, (int, float)):
        return p < INCHIOSTRO
    r, g, b = p[:3]
    return (299 * r + 587 * g + 114 * b) / 1000 < INCHIOSTRO


def sotto_l_inchiostro(img, x0: float, x1: float, y: float, spessore: int, spazio: int) -> tuple[float, int]:
    """Dove la riga rossa da x0 a x1, con il bordo alto in y, non tocca l'inchiostro della pagina: il bordo alto e lo
    spessore. L'inchiostro che scende da sopra fino alla riga - la coda di una g, di una p, di una parentesi - si
    misura nelle colonne della riga, e la riga scende sotto la sua parte piu' bassa, con lo spazio. Sotto, la riga
    resta del suo spessore finche' c'e' posto prima del prossimo inchiostro, la riga di testo dopo; dove non ce n'e',
    si assottiglia fino a due pixel. Un inchiostro che non finisce entro quattro spessori non e' la coda di un
    carattere - un filetto, una figura - e la riga resta dove era."""
    W, H = img.size
    px = img.load()
    colonne = range(max(0, int(x0)), min(W, int(x1) + 1))

    def nera(r: int) -> bool:
        return 0 <= r < H and any(_scuro(px[x, r]) for x in colonne)
    alto, r = y, int(round(y)) - spazio
    if nera(r):
        fondo = r + 4 * spessore
        while r < fondo and nera(r):
            r += 1
        if r < fondo:
            alto = r + spazio
    da = int(round(alto))
    dopo = next((r for r in range(da, da + spessore + spazio) if nera(r)), None)
    if dopo is not None:
        spessore = max(2, dopo - spazio - da)
    return alto, spessore


def scatola_nella_pagina(x0: float, y0: float, x1: float, y1: float, W: int,
                         H: int) -> tuple[int, int, int, int] | None:
    """La scatola in pixel interi, con i bordi in ordine e tagliata alla pagina larga W e alta H; None se nella pagina
    non ne resta niente."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    if x1 < 0 or y1 < 0 or x0 > W - 1 or y0 > H - 1:
        return None
    return max(0, int(x0)), max(0, int(y0)), min(W - 1, int(x1)), min(H - 1, int(y1))


def segna(img, gialli, rossi, scala: float):
    """Disegna i due segni sull'immagine della pagina, prima del ritaglio: il giallo su ogni scatola di gialli,
    (x0, y0, x1, y1) in pixel, e la riga rossa sotto ogni tratto di rossi, (x0, x1, y) in pixel, con y il bordo alto
    della riga, appena sotto la linea di base dei caratteri. La riga scende sotto l'inchiostro che le sta sopra, con un
    piccolo spazio (sotto_l_inchiostro), e non copre nessuna lettera. Il giallo passa per una maschera: due scatole che
    si toccano, due righe vicine, non fanno un giallo piu' scuro dove si sovrappongono. La riga rossa si disegna dopo,
    sopra il giallo, e resta del suo colore.
    Una scatola puo' arrivare con i bordi scambiati - un carattere che il PDF scrive da destra a sinistra, o
    rovesciato, ha il bordo destro prima del sinistro - o fuori dalla pagina, in tutto o in parte: i bordi si
    rimettono in ordine, la scatola si taglia alla pagina, e una scatola o una riga che nella pagina non ha niente non
    si disegna. Il disegno del rettangolo rifiuta un bordo destro prima del sinistro, e il ritaglio intero
    cadrebbe."""
    from PIL import Image, ImageChops, ImageDraw
    W, H = img.size
    spessore = int(round(SPESSORE_ROSSO * scala)) + 1
    spazio = max(1, int(round(SPAZIO_ROSSO * scala)))
    gialli = [g for g in (scatola_nella_pagina(*b, W, H) for b in gialli) if g]
    rossi = [(max(0.0, min(x0, x1)), min(W - 1.0, max(x0, x1)), y) for x0, x1, y in rossi
             if max(x0, x1) >= 0 and min(x0, x1) <= W - 1 and 0 <= y <= H - 1]
    # l'inchiostro si misura sulla pagina com'e', prima del giallo
    posti = [(x0, x1) + sotto_l_inchiostro(img, x0, x1, y, spessore, spazio) for x0, x1, y in rossi]
    if gialli:
        maschera = Image.new("L", img.size, 0)
        dm = ImageDraw.Draw(maschera)
        for x0, y0, x1, y1 in gialli:
            dm.rectangle([x0, y0, x1, y1], fill=255)
        img.paste(ImageChops.multiply(img, Image.new("RGB", img.size, GIALLO)), (0, 0), maschera)
    dr = ImageDraw.Draw(img)
    for x0, x1, y, sp in posti:
        # una riga larga si disegna centrata sulla sua y: il centro scende di mezzo spessore, e il bordo alto resta y
        dr.line([(x0, y + (sp - 1) / 2), (x1, y + (sp - 1) / 2)], fill=ROSSO, width=sp)


def centro_e_altezza(pg, k: int) -> tuple[float, float]:
    """Il centro e l'altezza del carattere k, in frazioni della pagina. Sono quelli della sua scatola larga, ma un font di simboli
    puo' dichiararne una alta due o tre righe, o spostata su quella di sotto: allora il centro e' quello dell'inchiostro, che la
    pagina misura, o, se non l'ha misurato, lo danno la linea di base e il corpo. Nei font di testo misurati il centro della
    scatola sta fra 0,2 e 0,4 corpi sopra la linea di base."""
    if k in getattr(pg, "inchiostro", {}):
        return pg.inchiostro[k][0], 1.2 * pg.taglia[k] / pg.h
    if all(hasattr(pg, a) for a in ("base", "taglia", "h")) and pg.taglia[k] > 0 and getattr(pg, "dritto", {k: True})[k]:
        sopra = ((1 - pg.cy[k]) * pg.h + getattr(pg, "y_or", 0) - pg.base[k]) / pg.taglia[k]
        if pg.alt[k] * pg.h > 1.8 * pg.taglia[k] or not 0.1 <= sopra <= 0.7:
            return 1 - (pg.base[k] + 0.3 * pg.taglia[k] - getattr(pg, "y_or", 0)) / pg.h, 1.2 * pg.taglia[k] / pg.h
    return pg.cy[k], pg.alt[k]


# quanto il giallo sale e scende dalla linea di base, in corpi: le lettere stanno fra -0,25 e 0,76, e resta un margine. Molti
# font dichiarano una scatola piu' alta del passo fra le righe, e il giallo coprirebbe mezza riga sopra e mezza sotto
GIALLO_SOPRA, GIALLO_SOTTO = 0.91, 0.39


def dove_sottolineare(pg, k: int, y_or: float) -> float:
    """L'altezza della riga rossa sotto il carattere k, in frazioni della pagina: appena sotto la linea di base, o sotto il suo
    inchiostro, dove la pagina l'ha misurato e scende di piu': una parentesi grande ha la linea di base in cima."""
    y = 1 - (pg.base[k] - 0.12 * pg.taglia[k] - y_or) / pg.h
    cy, al = getattr(pg, "inchiostro", {}).get(k, (y, 0))
    return max(y, cy + al / 2)


def alto_e_basso(pg, k: int, centro: float, altezza: float, margine: float) -> tuple[float, float]:
    """Da dove a dove il giallo copre il carattere k, in frazioni della pagina: la sua scatola con il margine, ma non oltre cio' che
    le lettere occupano attorno alla linea di base; e di un carattere di cui la pagina ha misurato l'inchiostro, quello, perche' la
    sua linea di base puo' stare in cima al disegno."""
    su, giu = centro - altezza / 2 - margine, centro + altezza / 2 + margine
    if k in getattr(pg, "inchiostro", {}):
        cy, al = pg.inchiostro[k]
        return cy - al / 2 - 0.15 * pg.taglia[k] / pg.h, cy + al / 2 + 0.15 * pg.taglia[k] / pg.h
    if all(hasattr(pg, a) for a in ("base", "taglia", "h")) and pg.taglia[k] > 0 and getattr(pg, "dritto", {k: True})[k]:
        linea = 1 - (pg.base[k] - getattr(pg, "y_or", 0)) / pg.h
        su, giu = max(su, linea - GIALLO_SOPRA * pg.taglia[k] / pg.h), min(giu, linea + GIALLO_SOTTO * pg.taglia[k] / pg.h)
    return su, giu


def scatole_per_riga(pg, caratteri, W: int, H: int, margine: float = 0.15) -> list[tuple[float, float, float, float]]:
    """Le scatole del giallo sui caratteri dati (indici della Pagina), una per riga del PDF: da sinistra a destra di cio'
    che la riga ne porta, alta quanto il carattere piu' alto, con un margine di quella parte dell'altezza da ogni
    lato, ma mai oltre cio' che le lettere occupano (GIALLO_SOPRA, GIALLO_SOTTO). Un carattere sta nella riga se il suo centro dista da quello della riga meno di mezza altezza: un pedice resta
    nella riga delle lettere che ha accanto."""
    posto = {k: centro_e_altezza(pg, k) for k in caratteri}
    righe: list[list[int]] = []
    for k in sorted(caratteri, key=lambda k: (posto[k][0], pg.x0[k])):
        if righe and abs(posto[k][0] - posto[righe[-1][0]][0]) < max(posto[k][1], posto[righe[-1][0]][1], 0.004) / 2:
            righe[-1].append(k)
        else:
            righe.append([k])
    out = []
    for r in righe:
        al = max(posto[k][1] for k in r) * H
        m = margine * al
        alti = [alto_e_basso(pg, k, *posto[k], m / H) for k in r]
        su, giu = min(a for a, _ in alti) * H, max(b for _, b in alti) * H
        # un carattere scritto da destra a sinistra ha il bordo destro prima del sinistro: valgono i due bordi
        out.append((min(min(pg.x0[k], pg.x1[k]) for k in r) * W - m, su, max(max(pg.x0[k], pg.x1[k]) for k in r) * W + m, giu))
    return out


def parola_del_carattere(pg, k: int) -> list[int]:
    """I caratteri della parola che contiene il carattere k: quelli accanto, sulla stessa riga, fino a uno spazio o a
    un vuoto largo piu' di un terzo dell'altezza della riga, perche' il PDF non sempre scrive lo spazio fra due parole."""
    def vicino(a: int, b: int) -> bool:
        stessa = abs(pg.cy[a] - pg.cy[b]) < max(pg.alt[a], pg.alt[b], 0.004) / 2
        vuoto = max(pg.x0[a], pg.x0[b]) - min(pg.x1[a], pg.x1[b])
        return stessa and pg.ch[b].strip() != "" and vuoto <= max(pg.alt[a], pg.alt[b]) / 3
    da = a_ = k
    while da > 0 and vicino(da, da - 1):
        da -= 1
    while a_ < len(pg.ch) - 1 and vicino(a_, a_ + 1):
        a_ += 1
    return list(range(da, a_ + 1))


def ritagli_simboli(d: Doc, righe: list[dict]) -> dict[str, tuple[int, str]]:
    """Per ogni riga della tabella dei simboli: un ritaglio della prima volta che il carattere compare, con la parola
    che lo contiene in giallo e la riga rossa sotto il solo carattere. Le pagine si guardano nell'ordine della mappa
    della conversione; senza la mappa, tutte."""
    import pypdfium2 as pdfium
    from verifica import Pagina
    cart = d.raw / f"simboli-ritagli{d.suf}"
    cart.mkdir(parents=True, exist_ok=True)
    doc = pdfium.PdfDocument(str(d.pdf))
    f_mappa = d.raw / f"mappa{d.suf}.json"
    mappa = json.loads(f_mappa.read_text(encoding="utf-8")) if f_mappa.exists() else {}
    pagine = sorted({int(p) for p in mappa.get("pagine", [])}) or list(range(len(doc)))
    cerca = {(r["font"], chr(int(r["codice"][2:], 16))): r for r in righe}
    trovati: dict[str, tuple[int, str]] = {}
    scala = 3
    for p in pagine:
        if len(trovati) == len(cerca):
            break
        pg = Pagina(doc, p)
        for k in range(len(pg.ch)):
            r = cerca.get((pg.font[k], pg.originale[k]))
            if r is None or chiave_simbolo(r) in trovati:
                continue
            img = doc[p].render(scale=scala).to_pil().convert("RGB")
            W, H = img.size
            x0, x1 = pg.x0[k] * W, pg.x1[k] * W
            yc, al = pg.cy[k] * H, max(pg.alt[k] * H, 12)
            centro, alto = centro_e_altezza(pg, k)
            if (centro, alto) != (pg.cy[k], pg.alt[k]):
                yc, al = centro * H, max(alto, 2 * (dove_sottolineare(pg, k, pg.y_or) - centro)) * H
            segna(img, scatole_per_riga(pg, parola_del_carattere(pg, k), W, H), [(x0, x1, yc + al / 2 + scala)], scala)
            box = (max(0, int(x0 - 0.22 * W)), max(0, int(yc - 0.035 * H)),
                   min(W, int(x1 + 0.22 * W)), min(H, int(yc + 0.035 * H)))
            nome = re.sub(r"[^A-Za-z0-9]+", "_", chiave_simbolo(r)) + ".png"
            img.crop(box).save(cart / nome)
            trovati[chiave_simbolo(r)] = (p + 1, f"{d.rel}simboli-ritagli{d.suf}/{nome}")
    return trovati


def _alnum(s: str) -> str:
    s = re.sub(r"\\[a-zA-Z]+", "", s)  # comandi LaTeX (\dot, \mathrm, ...)
    return "".join(c for c in s.lower() if c.isalnum())


def evidenzia(doc, cache: dict, p: int, testo: str, out: Path, margine: float = 0.0,
              fuoco: tuple[str, ...] = (), solo_fuoco: bool = False) -> bool:
    """Ritaglio della pagina p (0-based) con il testo cercato in giallo: trova nel testo del PDF il tratto che
    corrisponde meglio a `testo` (solo lettere e cifre) e mette il giallo su ogni riga del PDF che ne fa parte. False
    se non lo trova abbastanza bene. Con un margine il giallo di una riga si allarga sopra e sotto di quella parte
    dell'altezza della riga: in una formula il bordo stretto passa sopra gli apici e i pedici. Con un fuoco - uno o
    piu' pezzi - la riga rossa sta sotto il pezzo, quando in tutto il tratto trovato c'e' un posto solo, su una riga
    sola, dove sta uno dei pezzi: chi guarda vede il punto, e non solo la riga. Di un pezzo che sta piu' volte vale la
    sola volta in cui e' una parola intera, o la sola con le stesse maiuscole («nC» in una riga che porta anche
    «efficiency»). Se i posti possibili sono piu' d'uno - un pezzo che resta due volte, o due pezzi in due posti, come
    il prima e il dopo di una correzione che compaiono tutti e due nella riga - non si sceglie, e resta il solo giallo:
    una riga rossa sul posto sbagliato farebbe sembrare giusta una correzione che non lo e'. Con solo_fuoco, quando la
    riga rossa sul pezzo non si puo' mettere non scrive niente e rende False: sceglie chi chiama che cosa mostrare al
    suo posto."""
    import difflib
    from verifica import Pagina
    if p not in cache:
        cache[p] = Pagina(doc, p)
    pg = cache[p]

    def trova(idx: list[int], T: str) -> list[int]:
        """caratteri del PDF (tra idx) che formano T; tratti sparsi di 1-2 lettere scartati"""
        S = "".join(pg.ch[k].lower() for k in idx)
        if len(T) < 1 or not S:
            return []
        a = difflib.SequenceMatcher(None, S, T, autojunk=False).find_longest_match(0, len(S), 0, len(T))
        if a.size < min(3, len(T)):
            return []
        # finestra larga: nelle didascalie a due colonne il PDF intreccia le righe delle due
        lo, hi = max(0, a.a - a.b - len(T)), min(len(S), a.a + (len(T) - a.b) + len(T))
        sm2 = difflib.SequenceMatcher(None, S[lo:hi], T, autojunk=False)
        corti = len(T) < 6
        out = [idx[lo + b.a + j] for b in sm2.get_matching_blocks() if b.size >= 3 or corti or b.size == len(T)
               for j in range(b.size)]
        return out if len(out) >= 0.7 * len(T) else []

    tutti = [k for k, c in enumerate(pg.ch) if c.isalnum()]
    if testo.strip().startswith("|"):
        # riga di tabella: prima la cella piu' lunga, poi le altre solo sulla stessa fascia di altezza
        in_ordine = [c for c in (_alnum(c) for c in testo.strip().strip("|").split("|")) if c]
        if not in_ordine:
            return False
        celle = sorted(in_ordine, key=len, reverse=True)
        pos_ancora = in_ordine.index(celle[0])
        def esatti(pool: list[int], c: str) -> list[list[int]]:
            """dove c compare tale e quale come parola intera (non dentro «4.67» o «length»)"""
            S, res = "".join(pg.ch[k].lower() for k in pool), []
            i = S.find(c)
            while i >= 0:
                ks = pool[i:i + len(c)]
                a, b = ks[0] - 1, ks[-1] + 1
                if (a < 0 or not pg.ch[a].isalnum()) and (b >= len(pg.ch) or not pg.ch[b].isalnum()):
                    res.append(ks)
                i = S.find(c, i + 1)
            return res

        # piu' posti possibili per la cella piu' lunga: vince quello dove si ritrovano piu' celle della riga
        candidati = esatti(tutti, celle[0]) or [trova(tutti, celle[0])]
        migliore, voti = [], -1
        for ancora in candidati:
            if not ancora:
                continue
            yc = sum(pg.cy[k] for k in ancora) / len(ancora)
            y0, y1 = min(pg.cy[k] for k in ancora) - 0.012, max(pg.cy[k] for k in ancora) + 0.012
            fascia = [k for k in tutti if y0 <= pg.cy[k] <= y1]
            presi, n = list(ancora), 0
            ax0, ax1 = min(pg.x0[k] for k in ancora), max(pg.x1[k] for k in ancora)
            ax = (ax0 + ax1) / 2
            for j, c in enumerate(celle[1:], 1):
                # le celle prima dell'ancora nella riga stanno alla sua sinistra, le altre a destra
                prima = in_ordine.index(c) < pos_ancora
                occ = [ks for ks in esatti(fascia, c)
                       if (pg.x1[ks[-1]] <= ax0 + 0.005 if prima else pg.x0[ks[0]] >= ax1 - 0.005)]
                if occ:
                    presi += min(occ, key=lambda ks: (round(abs(sum(pg.cy[k] for k in ks) / len(ks) - yc), 3),
                                                      abs(pg.x0[ks[0]] - ax)))
                    n += 1
                elif len(c) >= 6 and (f := trova(fascia, c)):
                    presi += f
                    n += 1
            if n > voti:
                migliore, voti = presi, n
        presi = migliore
    else:
        T = _alnum(testo)
        if len(T) < 3:
            return False
        presi = trova(tutti, T)
        if presi:
            # se una riga trovata sta in un'altra colonna rispetto alla riga principale (didascalie
            # affiancate con le stesse parole), si cerca di nuovo solo nella colonna della principale
            gr: dict[float, list[int]] = {}
            for k in presi:
                gr.setdefault(round(pg.cy[k] / max(pg.alt[k], 0.004)), []).append(k)
            princ = max(gr.values(), key=len)
            px0, px1 = min(pg.x0[k] for k in princ), max(pg.x1[k] for k in princ)
            fuori = [r for r in gr.values() if max(pg.x1[k] for k in r) < px0 or min(pg.x0[k] for k in r) > px1]
            if fuori:
                col = [k for k in tutti if pg.x1[k] >= px0 - 0.03 and pg.x0[k] <= px1 + 0.03]
                nuovi = trova(col, T)
                if len(nuovi) >= len(presi) * 0.9:
                    presi = nuovi
    if not presi:
        return False
    # righe del PDF: caratteri con lo stesso centro verticale (tolleranza mezza riga)
    righe: list[list[int]] = []
    for k in sorted(presi, key=lambda k: (pg.cy[k], pg.x0[k])):
        if righe and abs(pg.cy[k] - pg.cy[righe[-1][0]]) < max(pg.alt[k], 0.004) / 2:
            righe[-1].append(k)
        else:
            righe.append([k])
    righe = [r for r in righe if len(r) >= 2 or len(presi) < 6]
    if not righe:
        return False
    # solo le righe del PDF attaccate a quella con piu' caratteri trovati (niente pezzi sparsi lontano)
    yc_r = [sum(pg.cy[k] for k in r) / len(r) for r in righe]
    al_r = [max(pg.alt[k] for k in r) for r in righe]
    m = max(range(len(righe)), key=lambda i: len(righe[i]))
    a = b = m
    while a > 0 and yc_r[a] - yc_r[a - 1] <= 1.8 * al_r[a]:
        a -= 1
    while b < len(righe) - 1 and yc_r[b + 1] - yc_r[b] <= 1.8 * al_r[b]:
        b += 1
    righe = righe[a:b + 1]
    scala = 2.5
    img = doc[p].render(scale=scala).to_pil().convert("RGB")
    W, H = img.size
    X0 = Y0 = 1e9
    X1 = Y1 = -1
    gialli = []
    for r in righe:
        x0, x1 = min(pg.x0[k] for k in r) * W, max(pg.x1[k] for k in r) * W
        al = max(pg.alt[k] for k in r) * H
        yc = sum(pg.cy[k] for k in r) / len(r) * H
        m = max(margine, 0.15) * al
        gialli.append((x0 - 0.15 * al, yc - al / 2 - m, x1 + 0.15 * al, yc + al / 2 + m))
        X0, X1, Y0, Y1 = min(X0, x0), max(X1, x1), min(Y0, yc - al / 2), max(Y1, yc + al / 2)
    nel_tratto = sorted(k for r in righe for k in r)
    lettere = "".join(pg.ch[k].lower()[:1] for k in nel_tratto)
    possibili: list[list[int]] = []
    for pezzo in fuoco:
        F = _alnum(pezzo)
        volte, i = [], lettere.find(F) if F else -1
        while i >= 0:
            volte.append(nel_tratto[i:i + len(F)])
            i = lettere.find(F, i + 1)
        if len(volte) > 1:
            intere = [ks for ks in volte if (ks[0] == 0 or not pg.ch[ks[0] - 1].isalnum())
                      and (ks[-1] + 1 >= len(pg.ch) or not pg.ch[ks[-1] + 1].isalnum())]
            volte = intere if len(intere) == 1 else volte
        if len(volte) > 1:
            come_scritto = "".join(c for c in re.sub(r"[\\][a-zA-Z]+", "", pezzo) if c.isalnum())
            uguali = [ks for ks in volte if "".join(pg.ch[k][:1] for k in ks) == come_scritto]
            volte = uguali if len(uguali) == 1 else volte
        possibili += [ks for ks in volte if ks not in possibili]
    rossi = []
    if len(possibili) == 1:
        ks = possibili[0]
        if max(pg.cy[k] for k in ks) - min(pg.cy[k] for k in ks) <= max(pg.alt[k] for k in ks):  # non va a capo
            rossi = [(min(pg.x0[k] for k in ks) * W, max(pg.x1[k] for k in ks) * W,
                      max(pg.cy[k] + pg.alt[k] / 2 for k in ks) * H + scala)]
    if solo_fuoco and not rossi:
        return False
    segna(img, gialli, rossi, scala)
    box = (max(0, int(min(X0, (X0 + X1) / 2 - 0.25 * W) - 0.04 * W)), max(0, int(Y0 - 0.09 * H)),
           min(W, int(max(X1, (X0 + X1) / 2 + 0.25 * W) + 0.04 * W)), min(H, int(Y1 + 0.04 * H)))
    img.crop(box).save(out)
    return True


def riga_leggibile(riga: str) -> list[str]:
    """Una riga di tabella del .md mostrata come tabellina (cosi' le formule si vedono scritte)."""
    n = max(1, riga.strip().strip("|").count("|") + 1)
    return ["|" + " |" * n, "|" + "---|" * n, riga]


# i titoli delle parti che prepara e campione-libro scrivono: «## A — Punti aperti», e nel campione di un libro
# «## Sezione 02-due». Un titolo che la persona scrive come risposta («## Introduzione», «## 3 Risultati») non ha
# questa forma; un campione di un libro con i titoli di sezione scritti con il solo nome («## 02-due») si legge con i
# nomi delle sezioni del libro, che leggi-campione-libro passa
TITOLO_DEL_FILE = re.compile(r"^## (?:[A-C] — .+|Sezione .+)$")


# l'etichetta della risposta, anche toccata: «**Risposta:**», «**Risposta**:», «Risposta:», «**Risposta: ok**»
ETICHETTA = re.compile(r"^[ \t]*(\*\*)?[ \t]*risposta[ \t]*(\*\*)?[ \t]*:[ \t]*(\*\*)?[ \t]*(.*)$", re.I | re.M)


def blocchi_del_file(testo: str) -> list[str]:
    """Le voci del file del controllo, come prepara e campione-libro le scrivono: «### A.1 — », «### 4. ». Una voce
    a cui la persona ha tolto il codice resta una voce, con la sua etichetta della risposta: la sua risposta va fra
    quelle da guardare, e non passa mai alla voce prima. Un pezzo che comincia come una voce ma non ha ne' il codice ne'
    l'etichetta (un titolo «### 3. Metodi» scritto come risposta) e' testo della voce prima, e vi resta."""
    pezzi = re.split(r"^### (?=(?:[A-C]\.\d+|\d+\.)\s)", testo, flags=re.M)[1:]
    out: list[str] = []
    for p in pezzi:
        voce = re.search(r"\[[psc]:", p.split("\n", 1)[0]) or ETICHETTA.search(p)
        if voce or not out:
            out.append(p)
        else:
            out[-1] += "### " + p
    return out


def impronta_letta(f: Path) -> Path:
    """Il file accanto a quello del controllo dove leggi scrive l'impronta del file che ha letto."""
    return f.with_name(f.name + ".letto")


def segna_letto(f: Path, letti: bytes):
    """Dopo leggi, quando ogni risposta e' entrata nei CSV: l'impronta dei byte che leggi ha letto, non del file com'e'
    alla fine, perche' una risposta salvata mentre leggi lavora non e' letta. prepara la confronta, e un file con
    risposte gia' lette lo riscrive senza tenerne copia; un file cambiato dopo la lettura porta risposte nuove, e un
    file con risposte rimaste da guardare non si segna: in tutti e due i casi la copia resta."""
    impronta_letta(f).write_text(hashlib.sha256(letti).hexdigest(), encoding="utf-8", newline="\n")


def leggi_testo(f: Path) -> tuple[bytes, str]:
    """I byte del file del controllo, letti una volta sola, e il loro testo con le fini riga come le legge Python."""
    letti = f.read_bytes()
    return letti, letti.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def conserva_risposte(f: Path, titoli: frozenset = frozenset()):
    """Un file del controllo che porta risposte resta accanto, con la data e l'ora nel nome, prima che lo si riscriva:
    le risposte che leggi non ha ancora letto non si perdono in silenzio."""
    if not f.exists():
        return
    s = impronta_letta(f)
    if s.exists() and s.read_text(encoding="utf-8").strip() == hashlib.sha256(f.read_bytes()).hexdigest():
        return  # le risposte di questo file leggi le ha gia' lette, e stanno nei CSV
    n = sum(1 for b in blocchi_del_file(f.read_text(encoding="utf-8")) if risposta_del_blocco(b, titoli))
    if n:
        copia = f.with_name(f"{f.stem}-{datetime.datetime.now():%Y-%m-%d-%H%M%S}{f.suffix}")
        f.replace(copia)
        print(f"AVVISO - {f.name} portava {n} risposte: il file di prima resta in {copia.name}. Se non sono ancora "
              f"state lette, rimettilo al suo nome e lancia leggi prima di prepara.", flush=True)


def punti_della_revisione(d: Doc) -> set[str]:
    """I punti del registro che hanno una voce di revisione.py ancora senza risposta: una correzione composta dai
    giudici, proposta alla persona o gia' entrata. Si chiedono nella parte D del controllo in chat, e non stanno
    fra i punti aperti di A: in due parti avrebbero due risposte, che possono dire cose opposte. Un punto la cui voce ha
    gia' la risposta, e che resta aperto - la correzione non serve ma il .md non si sa se e' giusto, o la rettifica
    resta nel commento -, torna in A come ogni punto aperto. Se il registro, il file delle proposte o la tabella delle
    risposte non si leggono come revisione.py li vuole, nessun punto, e un AVVISO lo dice: allora la parte D non c'e',
    e A porta tutti i punti aperti."""
    import revisione as RV
    detto = io.StringIO()
    with contextlib.redirect_stdout(detto):
        reg = RV.registro(d)
        prop = RV.proposte(d) if reg is not None else None
    risposte: set[tuple[str, str]] | None = set()
    f_ris = RV.file_risposte(d)
    if f_ris.exists():
        try:
            campi, righe = leggi_csv(f_ris)
            risposte = ({(r["id"], r["impronta"]) for r in righe} if {"id", "impronta"} <= set(campi or [])
                        and all(None not in r for r in righe) else None)
        except (OSError, UnicodeDecodeError, csv.Error):
            risposte = None
        if risposte is None:
            detto.write(f"la tabella delle risposte {f_ris} non si legge")
    if reg is None or prop is None or risposte is None:
        print(f"AVVISO - le correzioni proposte dai giudici non si leggono ({detto.getvalue().strip()}): i punti aperti stanno "
              f"tutti in A", file=sys.stderr, flush=True)
        return set()
    return {r["id"] for r, _ in RV.righe_da_mostrare(reg, prop) if (r["id"], RV.impronta(r)) not in risposte}


def avanzamento_del(d: "Doc") -> Path:
    """Quante voci il controllo aveva al primo messaggio: il file del controllo si rifa' con le sole voci che restano ogni
    volta che un testo entra, e il conto della persona non ricomincia."""
    return d.raw / f"avanzamento{d.suf}.json"


def voci_all_inizio(d: "Doc", adesso: int) -> int:
    try:
        prima = int(json.loads(avanzamento_del(d).read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        prima = 0
    if adesso > prima:
        avanzamento_del(d).write_text(json.dumps(adesso), encoding="utf-8")
    return max(prima, adesso)


def riletto_dall_assistente(d: Doc) -> bool:
    return (d.raw / f"rilettura{d.suf}.json").exists()


def prepara(d: Doc, con_i_ritagli: bool = True):
    """Il file del controllo. Senza i ritagli, a meta' del controllo in chat: ogni voce porta quello che c'e' gia', e
    messaggio disegna i segni della sola voce che la persona ha davanti."""
    if con_i_ritagli:
        avanzamento_del(d).unlink(missing_ok=True)   # un controllo nuovo conta da capo
    L = [f"# Controllo — {d.dir.name}{' / ' + d.nome if d.nome else ''}", "",
         f"PDF originale: [{d.pdf.name}]({d.dir.name}/{d.pdf.name.replace(' ', '%20')})", "",
         "Per ogni voce guarda il ritaglio e scrivi dopo **Risposta:**", "",
         "- `ok` se è giusto;",
         "- altrimenti come va scritto (o due parole su cosa non va);",
         "- niente, se non sai decidere: la voce resta aperta.", "",
         "Le voci hanno un codice tra parentesi quadre: non toccarlo, serve a rileggere le risposte.", ""]
    n_a = n_b = n_c = 0

    # A. punti aperti
    reg = registro_del(d.f("registro")).righe
    # un punto con una correzione dei giudici si chiede una volta sola, nella parte D, dopo i punti aperti. La parte D
    # porta ogni voce di revisione.py senza risposta: una proposta su un punto aperto, e una correzione che i giudici
    # hanno gia' scritto nel .md, il cui punto non e' aperto e che nessuna persona ha ancora visto
    in_d = punti_della_revisione(d)
    aperti = [r for r in reg if r.get("stato") == "aperto" and r["id"] not in in_d]
    n_d = len(in_d)
    if aperti:
        import pypdfium2 as pdfium
        doc_a, cache_a = pdfium.PdfDocument(str(d.pdf)), {}
        L += ["## A — Punti aperti", "",
              "Nel ritaglio il tratto da leggere è **in giallo**, e il punto da guardare ha sotto **la riga "
              "rossa**; la riga sotto il ritaglio dice come è segnato. Sotto trovi che cosa non torna e come è scritto "
              "nel .md (con le formule già scritte, da confrontare a vista).", ""]
        for r in aperti:
            n_a += 1
            suoi = caratteri_del_punto(d, r)
            # un numero che manca nel .md sta nella pagina che il suo ritaglio mostra
            pag = suoi["pagina"] if suoi and suoi.get("altrove") else r["pagina"]
            L += [f"### A.{n_a} — {r['tipo']}, pagina {pag} [p:{r['id']}]", ""]
            cart = d.raw / f"verifica-ritagli{d.suf}"
            rosso = cart / f"{r['id']}-rosso.png"
            cerca = r.get("pdf") or r.get("md") or ""
            # i segni come il messaggio li mette (segno_del_punto); se il disegno cade, o la verifica non ha scritto la
            # zona del punto, il tratto in giallo cercato in modo piu' largo; altrimenti il ritaglio della verifica, senza segni
            segnato = None
            if con_i_ritagli and int(r.get("pagina") or 0) > 0 and cart.exists():
                try:
                    segnato, segno = segno_del_punto(d, doc_a, cache_a, r)
                except Exception as e:  # noqa: BLE001 - si dice, e la voce prende il ritaglio che segue
                    print(f"AVVISO - A.{n_a} [p:{r['id']}]: il ritaglio con i segni non si e' fatto "
                          f"({type(e).__name__}: {e})", file=sys.stderr, flush=True)
            if segnato:
                L += [f"![pagina {pag}]({d.rel}verifica-ritagli{d.suf}/{segno.name})", "",
                      frase_del_segno(segnato, r), ""]
            elif con_i_ritagli and cerca and int(r.get("pagina") or 0) > 0 and cart.exists() and \
                    evidenzia(doc_a, cache_a, int(r["pagina"]) - 1, cerca, rosso):
                L += [f"![pagina {r['pagina']}]({d.rel}verifica-ritagli{d.suf}/{rosso.name})", "",
                      "(qui la riga rossa non c'è: il giallo segna le righe del punto, e il testo da cercare è scritto "
                      "sotto)", ""]
            elif (cart / f"{r['id']}.png").exists():
                L += [f"![pagina {r['pagina']}]({d.rel}verifica-ritagli{d.suf}/{r['id']}.png)", "",
                      "(qui i segni non ci sono: cerca nel ritaglio il testo scritto sotto)", ""]
            L += [f"**Che cosa non torna:** {r.get('nota', '')}", ""]
            # un punto su cui la persona ha gia' descritto il problema torna con la sua descrizione
            L += [f"**Già detto:** {x}" for x in persona.descrizioni_del_commento(r.get("commento") or "")]
            L += [""] if persona.descrizioni_del_commento(r.get("commento") or "") else []
            dove = riga_del_md(d, r)
            if dove:
                L += [f"**Nel .md** (riga {dove[0]}):", ""] + leggibile(dove[1]) + [""]
            else:
                L += [f"**Nel .md:** `{r.get('md', '')}`", ""]
            if r.get("prima") or r.get("dopo"):
                dopo = r.get("dopo", "")
                if dove and r.get("prima") and r["prima"] in dove[1]:
                    L += ["**Proposta** — dopo la correzione si leggerebbe così:", ""] + \
                         leggibile(dove[1].replace(r["prima"], dopo)) + [""]
                else:
                    L += ["**Proposta** — al posto del testo del .md:", ""] + leggibile(dopo) + [""]
                L += [dettaglio_proposta(r), ""]
                if r.get("prima") and r.get("dopo"):
                    L += ["Se la proposta è giusta, rispondi `ok`.", ""]
                else:
                    L += ["Questa proposta non si applica rispondendo `ok`: scrivi che cosa va fatto.", ""]
            L += ["**Risposta:** ", ""]

    # B. caratteri del PDF
    f_s = d.simboli
    if f_s.exists():
        _, sim = leggi_csv(f_s)
        presenti = presenti_della_sezione(d)
        sim = [riga_senza_proposta(r) if simbolo_del_capitolo(r, d.nome or "-") == "" else r
               for r in sim if da_confermare(r, d.nome or "-", presenti)]
        if sim:
            rit = ritagli_simboli(d, sim) if con_i_ritagli else {}
            L += ["## B — Caratteri del PDF", "",
                  "Il PDF scrive alcuni simboli con un carattere «sbagliato» del suo font. Nel ritaglio la parola "
                  "che lo contiene è **in giallo**, e il carattere ha sotto **la riga rossa**: guarda che simbolo si "
                  "vede sopra la riga. Basta un esempio: la "
                  "stessa sostituzione vale ogni volta che quel carattere compare"
                  + (" in questo capitolo; negli altri capitoli torna con un esempio." if d.nome else "."), ""]
            for r in sim:
                n_b += 1
                vale = vale_mostrato(r)
                L += [f"### B.{n_b} — {domanda_simbolo(r)} ({r['occorrenze']} volte) [s:{chiave_simbolo(r)}]", ""]
                if chiave_simbolo(r) in rit:
                    p, img = rit[chiave_simbolo(r)]
                    L += [f"Pagina {p}:", "", f"![pagina {p}]({img})", ""]
                else:
                    L += ["(non ho trovato un esempio da ritagliare)", ""]
                if vale:
                    L += ["Se sì, rispondi `ok`; se il simbolo è un altro, scrivilo fra apici inversi, "
                          "per esempio `` `ṁ` ``.", ""]
                else:
                    L += ["Qui non c'è una proposta: scrivi il simbolo che vedi fra apici inversi, "
                          "per esempio `` `ṁ` ``.", ""]
                L += ["**Risposta:** ", ""]

    # C. campione
    f_c = d.f("campione")
    if f_c.exists():
        _, cam = leggi_csv(f_c)
        # dove l'assistente rilegge tutto il testo (rilettura.py), un campione di cio' che ha gia' letto non si chiede; una voce su cui la
        # persona si e' gia' pronunciata, e che aspetta di nuovo lei, si'
        riletto = riletto_dall_assistente(d)
        cam = [r for r in cam if not (r.get("esito") or "").strip() and (not riletto or persona.aspetta_di_nuovo(r))]
        if cam:
            L += ["## C — Campione a caso", "",
                  "Voci che la verifica ha già dato per buone: le controlli a campione per misurare quanto ci si "
                  "può fidare del resto.", ""]
            import pypdfium2 as pdfium
            doc, cache = pdfium.PdfDocument(str(d.pdf)), {}
            for r in cam:
                n_c += 1
                img, dove = f"campione-ritagli{d.suf}/{r['id']}.png", "la formula"
                if r["tipo"] == TIPO_GIUDICI:
                    # un pezzo di poche parole, cercato nella pagina, cade su un'altra occorrenza: qui non si mette
                    # il giallo, e resta il ritaglio della verifica - la scatola del punto per una conferma, la zona
                    # cercata sul testo per una correzione
                    dove = "cerca nel ritaglio il testo qui sotto"
                elif r["tipo"] != "formula":
                    ev = f"campione-ritagli{d.suf}/{r['id']}-rosso.png"
                    if (evidenzia(doc, cache, int(r["pagina"]) - 1, r["nel_md"], d.raw / ev) if con_i_ritagli
                            else (d.raw / ev).is_file()):
                        img, dove = ev, ("la riga" if r["tipo"] == "riga di tabella" else "la frase") \
                            + " in giallo"
                    else:
                        dove = "cerca nel ritaglio il testo qui sotto"
                L += [f"### C.{n_c} — {r['tipo']}, pagina {r['pagina']} [c:{r['id']}]", "",
                      f"Da guardare: {dove}.", "", f"![pagina {r['pagina']}]({d.rel}{img})", "", "Nel .md:", ""]
                L += riga_leggibile(r["nel_md"]) if r["tipo"] == "riga di tabella" else [frase_visibile(r)]
                L += ["", "**Risposta:** ", ""]

    tot = n_a + n_b + n_c
    L[4:4] = [f"Da guardare: {n_a} punti aperti, {n_b} caratteri del PDF, {n_c} voci a campione "
              f"(circa {max(5, round(tot * 0.5))} minuti).", ""] + (
        [f"Altri {n_d} punti hanno una correzione da confermare ancora senza risposta: non stanno in A, e si "
         f"chiedono in chat, dopo i punti aperti, con la correzione disegnata.", ""] if n_d else [])
    conserva_risposte(d.file)
    d.file.write_text("\n".join(L), encoding="utf-8", newline="\n")
    if n_d:
        # le voci della parte D le prepara revisione.py, con i loro ritagli: il controllo in chat le legge da li'
        import revisione as RV
        detto = io.StringIO()
        with contextlib.redirect_stdout(detto):
            rc_d = RV.prepara_per_la_pagina(d)
        if rc_d != 0:
            # contarle senza poterle chiedere farebbe dire alla chat «finito» con voci che nessuno ha visto: prepara si
            # ferma, e la ragione di revisione.py arriva a chi lancia
            ragione = " / ".join(x.strip() for x in detto.getvalue().strip().splitlines()[-2:] if x.strip())
            ragione = ragione or "revisione.py prepara si e' fermato senza dire perche'"
            sys.exit(f"CONTROLLO - le correzioni da confermare, {n_d} punti, non si preparano: {ragione}")
    # la parte D si conta a parte: non sta nel file del controllo, e il controllo in chat la chiede da revisione.py
    # le correzioni gia' scritte dalla rilettura si chiedono per prime, e si contano a parte
    n_t = 0
    if riletto_dall_assistente(d):
        import rilettura
        n_t = sum(p["stato"] == "da chiedere" for p in rilettura.leggi(d.raw, d.suf)["proposte"])
    print(f"{d.file}  (A {n_a}, B {n_b}, C {n_c}" + (f", D {n_d}" if n_d else "") + (f", T {n_t}" if n_t else "") + ")")


def risposta_del_blocco(blocco: str, titoli: frozenset = frozenset()) -> str:
    """La risposta scritta dopo l'etichetta **Risposta:** (anche toccata: «**Risposta**:», «Risposta:», «**risposta:**»,
    o con la risposta dentro il grassetto: «**Risposta: ok**»; vale l'ultima etichetta del blocco, perche' il testo del
    .md mostrato sopra puo' avere una riga che comincia con «Risposta:»), sulla stessa riga e
    sulle righe che seguono, fino alla voce dopo: una risposta andata a capo, su piu' righe, o con un titolo in
    Markdown («## 3 Risultati») non si perde. Dopo l'etichetta il file scrive solo, in coda all'ultima voce di una
    parte, il titolo della parte dopo («## B — ...», «## Sezione 02 due») e le sue istruzioni: la risposta finisce li',
    e una risposta lasciata vuota resta vuota, come il file chiede a chi non sa decidere."""
    etichette = list(ETICHETTA.finditer(blocco))
    if not etichette:
        return ""
    m = etichette[-1]
    prima = m.group(4).strip()
    if m.group(1) and not m.group(2) and not m.group(3):
        # la risposta scritta dentro il grassetto, «**Risposta: ok**»: il grassetto si chiude in fondo
        prima = re.sub(r"[ \t]*\*\*", " ", prima, count=1).strip()
    parti = [prima] if prima else []
    for riga in blocco[m.end():].split("\n"):
        if TITOLO_DEL_FILE.match(riga.strip()) or riga.strip() in titoli:
            break  # il titolo della parte dopo, e le sue istruzioni, sono del file
        if riga.strip():
            parti.append(riga.strip())
    return " ".join(parti)


def risposte_e_blocchi(d: Doc, testo: str) -> dict[str, tuple[str, str]]:
    """Per ogni codice con una risposta: la risposta, e il blocco del file in cui sta, che porta cio' che la
    persona ha visto - la proposta, il simbolo chiesto."""
    out = {}
    for n, blocco in enumerate(blocchi_del_file(testo), 1):
        m = re.search(r"\[([psc]):([^\]]+)\]", blocco.splitlines()[0])
        v = risposta_del_blocco(blocco)
        if v and not m:
            # una risposta sotto un codice che non si legge piu' (la parentesi toccata): non si perde in silenzio
            out[f"senza codice:{n}"] = (v, blocco)
        elif m and v:
            out[f"{m.group(1)}:{m.group(2)}"] = (v, blocco)
    return out


DETTAGLIO = "(per chi vuole il dettaglio:"


def dettaglio_proposta(r: dict) -> str | None:
    """La riga con cui prepara mostra la proposta di un punto, o None se il punto non ne ha."""
    if not (r.get("prima") or r.get("dopo")):
        return None
    return f"{DETTAGLIO} `{r.get('prima', '')}` → `{r.get('dopo', '')}`)"


def domanda_simbolo(r: dict) -> str:
    """La domanda con cui prepara chiede un simbolo. Dice il carattere «segnato in rosso», che vale per la riga rossa
    sotto il carattere e per il riquadro attorno, che un file del controllo scritto prima puo' portare."""
    vale = vale_mostrato(r)
    return f"il carattere segnato in rosso è «{vale}»?" if vale else "che simbolo è il carattere segnato in rosso?"


def domande_simbolo_valide(r: dict) -> tuple[str, ...]:
    """Le domande sul simbolo che leggi riconosce nel titolo di una voce: quella di domanda_simbolo, e quella sul
    riquadro rosso che porta un file del controllo scritto prima. Il simbolo proposto sta in tutte e due: un file con
    un'altra proposta non passa."""
    vale = vale_mostrato(r)
    return (domanda_simbolo(r),
            f"nel riquadro rosso si vede «{vale}»?" if vale else "che simbolo si vede nel riquadro rosso?")


def leggi(d: Doc, chi: str):
    letti, testo = leggi_testo(d.file)
    con_blocco = risposte_e_blocchi(d, testo)
    ris = {k: v for k, (v, _) in con_blocco.items()}
    blocco = {k: b for k, (_, b) in con_blocco.items()}
    usate = set()
    oggi = datetime.date.today().isoformat()
    altre = []
    # le descrizioni del giro, con il codice della voce: si stampano tutte insieme in fondo, perche' chi lavora veda
    # quelle che si ripetono, che diventano regole generali
    descrizioni: list[tuple[str, str]] = []
    ok = e_ok

    R = registro_del(d.f("registro"))
    reg = R.righe
    della_persona: set[str] = set()
    for r in reg:
        v = ris.get(f"p:{r['id']}")
        if v is None:
            continue
        usate.add(f"p:{r['id']}")
        if (r.get("stato") or "aperto") != "aperto":
            # un punto che la verifica non ha piu', o gia' visto: prepara lo aveva scelto aperto, e ora non lo e'
            altre.append(("punto", r["id"], v + f" (il punto ora e' «{r.get('stato')}»: va rifatto con prepara)"))
            continue
        if (r.get("esito") or "").strip():
            # un punto gia' deciso (dopo leggi, prima che la verifica giri): il giudizio scritto prima resta, e la
            # risposta nuova si guarda, come nel campione e nella tabella dei simboli
            altre.append(("punto", r["id"], v + f" (il registro porta gia' «{r['esito']}» di {r.get('chi') or 'qualcuno'})"))
            continue
        mostrata = dettaglio_proposta(r)
        b = blocco[f"p:{r['id']}"]
        if (mostrata not in b) if mostrata else (DETTAGLIO in b):
            # la proposta e' cambiata dopo che il file e' stato scritto: la risposta e' per un'altra proposta
            altre.append(("punto", r["id"], v + " (la proposta e' cambiata dopo il file: va rifatto con prepara)"))
            continue
        descritto = descrizione_della_risposta(v)
        if descritto and persona.descrizione_gia_scritta(r.get("commento") or "", chi, descritto):
            # la stessa descrizione della stessa persona sta gia' nel commento: leggi lanciato di nuovo sullo stesso
            # file non la scrive e non la conta un'altra volta, e la risposta va fra quelle da guardare
            altre.append(("punto", r["id"], v + " (la descrizione e' gia' nel commento della riga)"))
        elif descritto:
            # «È sbagliato, descrivo il problema»: il .md non cambia e il punto resta aperto, senza esito, con la
            # descrizione nel commento a nome della persona; la riga commentata non la chiudono ne' i giudici ne' una
            # regola generale, e il punto torna alla persona con la sua descrizione
            r.update(commento=persona.commento_nuovo(r, persona.commento_descritto(chi, oggi, descritto)))
            descrizioni.append((f"p:{r['id']}", descritto))
        elif v.strip() == MD_COM_E:
            r.update(esito="ok", chi=chi, quando=oggi, commento=persona.commento_nuovo(
                r, "controllo della persona: il .md e' giusto, e la correzione proposta no"))
        elif ok(v) and r.get("prima") and r.get("dopo"):
            # «ok» a una proposta vuol dire: applicare la correzione proposta
            # (il commento che la riga senza esito porta - un annullamento, o il perche' di una persona - resta, dopo
            # quello nuovo)
            r.update(esito="correggi", chi=chi, quando=oggi,
                     commento=persona.commento_nuovo(r, "controllo della persona: proposta approvata"))
        elif ok(v) and not (r.get("prima") or r.get("dopo")):
            # senza proposta, «ok» vuol dire che il .md e' giusto
            r.update(esito="ok", chi=chi, quando=oggi, commento=persona.commento_nuovo(r, "controllo della persona: ok"))
        elif RETTIFICA_DEL_PUNTO.match(v.strip()):
            # «È sbagliato» con il testo che la persona vede al posto del pezzo mostrato: la correzione entra a suo
            # nome se il pezzo non porta un «$» e sta una volta sola nella riga del .md, con gli apici e i pedici
            # scritti a parole nella forma del .md, in LaTeX se il pezzo sta in una formula; altrimenti dove va lo
            # decide chi scrive, e la risposta resta da guardare. Un testo uguale al pezzo dice che il .md e' giusto
            prima_p, dopo_p = RETTIFICA_DEL_PUNTO.match(v.strip()).groups()
            riga_md = riga_del_pezzo(d, r, prima_p)
            if r.get("tipo") == "correzione non applicata" and prima_p not in testo_md(d):
                # un punto senza la sua riga - una correzione che non si e' applicata - porta come riga il proprio
                # testo, e il pezzo vi starebbe sempre: ma il .md non ha quel testo, e una correzione che lo cerca non
                # si applicherebbe, e tornerebbe come voce uguale. La risposta resta da guardare
                altre.append(("punto", r["id"], v + " (il testo da correggere non c'e' piu' nel .md: la correzione non "
                                                    "si scrive)"))
                continue
            if testo_del_md(prima_p, dopo_p, riga_md, tipo_della_riga(r)):
                # il testo che la persona vede e' quello del .md: il .md era giusto, e resta com'e'. Il punto si chiude
                # con «ok», l'esito del .md giusto, e il prima e il dopo della proposta restano nella riga senza
                # entrare nel .md, come in revisione.py: la verifica tiene l'esito finche' il punto resta lo stesso
                r.update(esito="ok", chi=chi, quando=oggi, commento=persona.commento_nuovo(r, MD_GIUSTO))
                continue
            if prima_p and dopo_p and "$" not in prima_p + dopo_p and riga_md.count(prima_p) == 1:
                dopo_md, perche = livelli_nel_md(dopo_p, pezzo_in_formula(riga_md, prima_p, tipo_della_riga(r)))
            elif misto_che_si_scrive(prima_p, dopo_p, riga_md):
                # un pezzo che mescola testo e formule, con il testo nuovo gia' nella forma del .md: la persona l'ha
                # visto disegnato e approvato. Entra com'e'
                dopo_md, perche = dopo_p, ""
            else:
                dopo_md, perche = None, ""
            if perche:
                altre.append(("punto", r["id"], v + f" (la correzione non si scrive: {perche})"))
            elif dopo_md is not None and dopo_md != prima_p:
                r.update(prima=prima_p, dopo=dopo_md, esito="correggi", chi=chi, quando=oggi,
                         commento=persona.commento_nuovo(r, "controllo della persona: il testo che vede sulla pagina"))
                della_persona.add(r["id"])
            else:
                altre.append(("punto", r["id"], v + " (la correzione non si scrive da sola: il pezzo porta una formula, "
                                                    "o non sta una volta sola nella riga del .md)"))
        else:
            # un «ok» a una proposta senza il prima o senza il dopo approva una correzione che verifica.py
            # non porta nel .md: chiuderlo come «ok» direbbe che il .md era giusto
            altre.append(("punto", r["id"], v))
    try:
        R.scrivi(della_persona)
    except persona.FuoriForma as e:
        sys.exit(f"il registro {d.f('registro')} {e}")
    if R.rimasto:
        print(f"AVVISO - il registro {d.f('registro')}: {R.rimasto}")

    if d.simboli.exists():
        campi, sim = leggi_csv(d.simboli)
        if "confermata_in" not in campi:
            # una tabella scritta prima della colonna: le sue conferme valgono per le sezioni che nominano, e si
            # fissano prima di aggiungere la colonna, che vuota direbbe «in nessuna»
            for r in sim:
                if (r.get("conferma") or "").strip():
                    r["confermata_in"] = json.dumps(sorted(sezioni_confermate(r)), ensure_ascii=False)
        for c in ("confermata_in", "rifiutata_in", "rifiuti"):
            if c not in campi:
                campi.append(c)
        qui, presenti = d.nome or "-", presenti_della_sezione(d)
        for r in sim:
            v = ris.get(f"s:{chiave_simbolo(r)}")
            if v is None:
                continue
            usate.add(f"s:{chiave_simbolo(r)}")
            if descrizione_della_risposta(v):
                # una descrizione non dice il simbolo: la riga non si conferma e non si rifiuta, e la risposta resta da
                # guardare
                descrizioni.append((f"s:{chiave_simbolo(r)}", descrizione_della_risposta(v)))
                altre.append(("carattere", chiave_simbolo(r), v))
                continue
            m = SIMBOLO.match(v.strip())

            def rifiuta(simbolo: str):
                # una cella rifiuti che non si legge porta forse i simboli di altri capitoli: riscriverla con il solo
                # capitolo di oggi li perderebbe in silenzio, e la risposta resta da guardare
                try:
                    rifiuti = json.loads(r.get("rifiuti") or "{}")
                except ValueError:
                    rifiuti = None
                if not isinstance(rifiuti, dict):
                    altre.append(("carattere", chiave_simbolo(r), v + " (la colonna rifiuti di questa riga non si legge: "
                                                                   "va ripresa da una copia della tabella)"))
                    return
                r["rifiutata_in"] = json.dumps(sorted(sezioni_della_riga(r, "rifiutata_in") | {qui}), ensure_ascii=False)
                # chi ha scritto il simbolo del capitolo: e' a suo nome che il simbolo entra nel testo
                rifiuti[qui] = {"simbolo": simbolo.rstrip(" .!,;:") or simbolo, "chi": chi} if simbolo else ""
                r["rifiuti"] = json.dumps(rifiuti, ensure_ascii=False, sort_keys=True)
            if simbolo_del_capitolo(r, qui) == "":
                # qui la persona ha detto «no» all'esempio senza scrivere il simbolo: il controllo le ha chiesto quale vede
                if not any(q in blocco[f"s:{chiave_simbolo(r)}"].splitlines()[0]
                           for q in domande_simbolo_valide(riga_senza_proposta(r))):
                    altre.append(("carattere", chiave_simbolo(r), v + " (il simbolo proposto e' cambiato dopo il file: "
                                                                   "va rifatto con prepara)"))
                elif m and simbolo_scritto(m.group(1)) and simbolo_valido_qui(m.group(1)):
                    rifiuta(m.group(1))
                else:
                    altre.append(("carattere", chiave_simbolo(r), v))
                continue
            if esempio_dovuto(r, qui, presenti):
                # l'esempio di un simbolo confermato in un'altra sezione: un sì lo conferma qui; un altro simbolo dice
                # che qui il carattere e' disegnato diverso, e qui vale quello; un «no» senza simbolo fa chiedere
                # al controllo dopo quale simbolo si vede
                if not any(q in blocco[f"s:{chiave_simbolo(r)}"].splitlines()[0] for q in domande_simbolo_valide(r)):
                    altre.append(("carattere", chiave_simbolo(r), v + " (il simbolo proposto e' cambiato dopo il file: "
                                                                   "va rifatto con prepara)"))
                elif ok(v) or (m and m.group(1) == vale_mostrato(r)):
                    r["confermata_in"] = json.dumps(sorted(sezioni_confermate(r) | {qui}), ensure_ascii=False)
                elif m and simbolo_scritto(m.group(1)) and simbolo_valido_qui(m.group(1)):
                    rifiuta(m.group(1))
                elif m and simbolo_scritto(m.group(1)):
                    # un simbolo che la verifica non farebbe entrare nel testo («_x»): scriverlo perderebbe la
                    # risposta, e il controllo dopo rifarebbe la stessa domanda; resta da guardare
                    altre.append(("carattere", chiave_simbolo(r), v))
                elif parola(v).strip(" .!,;:`").lower() in ("no", "non"):
                    # solo un «no» o un «non», anche fra apici inversi, rifiuta l'esempio senza simbolo. Un'altra parola di
                    # decisione fra apici inversi («`yes`», «`x`», che la verifica legge come un si') o un simbolo con
                    # il «?» non e' un «no»: registrarla come rifiuto toglierebbe in silenzio al capitolo il valore
                    # confermato, e resta da guardare
                    rifiuta("")
                else:
                    altre.append(("carattere", chiave_simbolo(r), v))
                continue
            if simbolo_del_capitolo(r, qui):
                # qui la persona ha rifiutato l'esempio e scritto il simbolo che vede: il carattere e' disegnato
                # diverso, e una risposta di questo capitolo non diventa la conferma del libro, che vale negli altri
                altre.append(("carattere", chiave_simbolo(r), v + " (in questo capitolo vale il simbolo scritto per "
                                                               "lui: la conferma del libro non si scrive da qui)"))
                continue
            if conferma_riconosciuta(r.get("conferma") or "") and not si_senza_valore(r):
                # in un libro la stessa riga si chiede in ogni sezione: una conferma gia' scritta non si sostituisce
                altre.append(("carattere", chiave_simbolo(r), v + f" (gia' confermata da {r.get('chi') or 'qualcuno'}: "
                                                               f"«{r['conferma']}»)"))
                continue
            if not any(q in blocco[f"s:{chiave_simbolo(r)}"].splitlines()[0] for q in domande_simbolo_valide(r)):
                altre.append(("carattere", chiave_simbolo(r), v + " (il simbolo proposto e' cambiato dopo il file: "
                                                               "va rifatto con prepara)"))
                continue
            # la sezione in cui la persona conferma e' la prima in cui ha visto un esempio
            vista = json.dumps(sorted(sezioni_della_riga(r, "confermata_in") | {qui}), ensure_ascii=False)
            if ok(v) and r.get("vale"):
                r.update(conferma="ok", chi=chi, confermata_in=vista)
            elif m and m.group(1) == r.get("vale"):
                r.update(conferma="ok", chi=chi, confermata_in=vista)  # il simbolo che la persona vede e' quello proposto
            elif m and parola(m.group(1)).strip(".!,;:").lower() not in DECISIONI_DI_VERIFICA and "?" not in m.group(1) \
                    and not e_ok(m.group(1)):
                r.update(conferma=m.group(1), chi=chi, confermata_in=vista)  # il simbolo giusto, scritto dalla persona
            else:
                altre.append(("carattere", chiave_simbolo(r), v))
        scrivi_csv(d.simboli, campi, sim)

    if d.f("campione").exists():
        campi, cam = leggi_csv(d.f("campione"))
        for r in cam:
            v = ris.get(f"c:{r['id']}")
            if v is None:
                continue
            usate.add(f"c:{r['id']}")
            gia = bool((r.get("esito") or "").strip())
            if descrizione_della_risposta(v) and not gia:
                descrizioni.append((f"c:{r['id']}", descrizione_della_risposta(v)))
            if gia and e_ok(v) and (r.get("esito") or "").strip(" .!").lower() in persona.ESITI_OK_CAMPIONE:
                continue   # il file del controllo si rilegge a ogni correzione: la stessa risposta e' gia' nel campione
            if esito_campione(r, v, chi, oggi):
                # un errore che la risposta ha appena registrato sta nel campione; il resto - un commento, un dubbio,
                # una riga gia' rivista - non l'ha preso nessun file, e go.py lo dice a chi ha lanciato
                registrata = not gia and (r.get("esito") or "").strip().lower() == "errore"
                altre.append(("campione registrata" if registrata else "campione", r["id"],
                              v + (GIA_RIVISTA if gia else "")))
        scrivi_csv(d.f("campione"), campi, cam)

    # una risposta il cui codice non ha piu' la sua riga - la tabella riscritta, il punto sparito - non si perde
    altre += [("senza riga", k, v) for k, v in ris.items() if k not in usate]
    if not altre:
        segna_letto(d.file, letti)  # le risposte da guardare stanno solo in questa uscita: il file resta da conservare
    print(f"risposte lette: {len(ris)}; da guardare: {len(altre)}")
    for t, i, v in altre:
        print(f"  {t} {i}: {v}")
    if descrizioni:
        print(f"problemi descritti dalla persona, senza il testo giusto: {len(descrizioni)}")
        for codice, testo_d in descrizioni:
            print(f"  {codice}: {testo_d}")


def sezioni_libro(cartella: Path) -> list[str]:
    return sorted(f.stem[len("campione-"):] for f in (cartella / "_raw").glob("campione-*.csv"))


def campione_libro(cartella: Path, seme: int = 1):
    """Un campione trasversale di un libro, diviso per capitolo: dai capitoli una formula, una riga
    di tabella e una frase; dalle appendici due voci (tabelle e formule prima); dalle parti iniziali
    e finali una voce dove ci sono tabelle o formule. Le voci vengono dai campioni gia' estratti da
    verifica.py per ogni sezione (stessi ritagli, stesso modo di registrare l'esito)."""
    import random
    rnd = random.Random(seme)
    L = [f"# Controllo — {cartella.name}: campione del libro, capitolo per capitolo", "",
         "Voci che la verifica ha già dato per buone, prese da tutto il libro (più tabelle e formule, dove il "
         "rischio è più alto). Per ogni voce guarda il ritaglio e scrivi dopo **Risposta:** `ok` oppure cosa "
         "non va; se non sai decidere, lascia la risposta vuota: la voce resta aperta.", "",
         "Le voci hanno un codice tra parentesi quadre: non toccarlo.", ""]
    import pypdfium2 as pdfium
    pdf = cartella / f"{cartella.name}.pdf"
    if not pdf.exists():
        pdf = next(p for p in cartella.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    doc = pdfium.PdfDocument(str(pdf))
    cache: dict = {}
    non_trovati: list[str] = []
    n = 0
    for nome in sezioni_libro(cartella):
        _, righe = leggi_csv(cartella / "_raw" / f"campione-{nome}.csv")
        righe = [r for r in righe if not (r.get("esito") or "").strip()]
        per_tipo: dict[str, list[dict]] = {}
        for r in righe:
            per_tipo.setdefault(r["tipo"], []).append(r)
        if re.match(r"\d\d-", nome) and not nome.startswith(("00-", "99-")):
            voglio = ["formula", "riga di tabella", "frase"]
        elif nome.startswith("app-"):
            voglio = ["riga di tabella", "formula", "frase"][:3]
            voglio = [t for t in voglio if t in per_tipo][:2]
        else:
            voglio = [t for t in ("riga di tabella", "formula") if t in per_tipo][:1]
        scelte = [rnd.choice(per_tipo[t]) for t in voglio if per_tipo.get(t)]
        if not scelte:
            continue
        L += [f"## Sezione {nome}", ""]
        for r in scelte:
            n += 1
            img = f"campione-ritagli-{nome}/{r['id']}.png"
            if r["tipo"] != "formula":
                ev = f"campione-ritagli-{nome}/{r['id']}-rosso.png"
                if evidenzia(doc, cache.setdefault(nome, {}), int(r["pagina"]) - 1, r["nel_md"],
                             cartella / "_raw" / ev):
                    img = ev
                else:
                    non_trovati.append(f"{nome}:{r['id']}")
            dove = {"riga di tabella": "la riga in giallo", "frase": "la frase in giallo",
                    "formula": "la formula"}[r["tipo"]] if img.endswith("-rosso.png") or r["tipo"] == "formula" \
                else "cerca nel ritaglio il testo qui sotto"
            L += [f"### {n}. {r['tipo']}, pagina {r['pagina']} [c:{nome}:{r['id']}]", "",
                  f"Da guardare: {dove}.", "",
                  f"![pagina {r['pagina']}]({cartella.name}/_raw/{img})", "",
                  "Nel .md:", ""]
            L += riga_leggibile(r["nel_md"]) if r["tipo"] == "riga di tabella" else [r["nel_md"]]
            L += ["", "**Risposta:** ", ""]
    if non_trovati:
        print("senza il giallo:", ", ".join(non_trovati))
    L[2:2] = [f"{n} voci, circa {max(5, round(n * 0.4))} minuti.", ""]
    f = LAVORO / f"controllo-{cartella.name}-campione.md"
    conserva_risposte(f, frozenset(f"## {x}" for x in sezioni_libro(cartella)))
    f.write_text("\n".join(L), encoding="utf-8", newline="\n")
    print(f"{f}  ({n} voci)")


def leggi_campione_libro(cartella: Path, chi: str):
    f = LAVORO / f"controllo-{cartella.name}-campione.md"
    if not f.exists():
        sys.exit(f"non c'e' {f}: il file del campione del libro si scrive con campione-libro")
    letti, testo = leggi_testo(f)
    ris: dict[tuple[str, str], str] = {}
    titoli = frozenset(f"## {x}" for x in sezioni_libro(cartella))  # i titoli di sezione scritti con il solo nome
    for blocco in blocchi_del_file(testo):
        m = re.search(r"\[c:([^:\]]+):([^\]]+)\]", blocco.splitlines()[0])
        v = risposta_del_blocco(blocco, titoli)
        if m and v:
            ris[(m.group(1), m.group(2))] = v
        elif v:
            # come in leggi: una risposta sotto un codice che non si legge piu' non si perde in silenzio
            ris[("senza codice", str(len(ris) + 1))] = v
    oggi = datetime.date.today().isoformat()
    altre = []
    usate = set()
    for nome in sorted({k[0] for k in ris}):
        fc = cartella / "_raw" / f"campione-{nome}.csv"
        if not fc.exists():
            continue  # le risposte di questa sezione restano da guardare, qui sotto
        campi, righe = leggi_csv(fc)
        for r in righe:
            v = ris.get((nome, r["id"]))
            if v is None:
                continue
            usate.add((nome, r["id"]))
            gia = bool((r.get("esito") or "").strip())
            if esito_campione(r, v, chi, oggi):
                altre.append((nome, r["id"], v + (GIA_RIVISTA if gia else "")))
        scrivi_csv(fc, campi, righe)
    # una risposta il cui codice non ha piu' la sua riga, o la cui sezione non ha il campione, non si perde
    altre += [(nome, i, v + " (senza riga)") for (nome, i), v in ris.items() if (nome, i) not in usate]
    # (una descrizione e' un errore anche se le parole della persona portano un «?», come la registra esito_campione)
    errori = sum(1 for nome, i, v in altre if not v.endswith((" (senza riga)", GIA_RIVISTA))
                 and (descrizione_della_risposta(v) or not INCERTA.search(v)))
    if not altre:
        segna_letto(f, letti)
    print(f"risposte lette: {len(ris)}; errori: {errori}; aperte: {len(altre) - errori}")
    for e in altre:
        print("  ", *e)
    descrizioni = [(f"{nome} {i}", descrizione_della_risposta(v)) for nome, i, v in altre
                   if descrizione_della_risposta(v) and not v.endswith((" (senza riga)", GIA_RIVISTA))]
    if descrizioni:
        print(f"problemi descritti dalla persona, senza il testo giusto: {len(descrizioni)}")
        for dove_d, testo_d in descrizioni:
            print(f"  {dove_d}: {testo_d}")


# ---------------------------------------------------------------- le voci, chieste in chat
#
# Le voci del file del controllo si chiedono alla persona in chat, un messaggio alla volta: il ritaglio, prima, con una
# riga rossa sotto i soli caratteri che cambiano; poi il tratto del .md disegnato, e la domanda. La risposta la scrive il
# programma nel file, dopo **Risposta:**, e leggi la registra: cosi' la persona non scrive in nessun file. Cio' che dice
# sbagliato lo corregge la sessione nella copia del .md, con riscrivi.py.

# le forme che rispondi scrive nel file, e che leggi riconosce: un commento non e' mai una decisione; una descrizione
# dice che il testo e' sbagliato senza dire quale sia quello giusto, e il punto resta aperto a nome della persona
COMMENTO = "commento:"
# la risposta di chi dice giusto il .md a un punto che nel registro ha una correzione proposta: un «ok» approverebbe quella
MD_COM_E = "il .md è giusto com'è"
SBAGLIATO_PREFISSO = "sbagliato:"
DESCRITTO_PREFISSO = "descritto:"
RETTIFICA_DEL_PUNTO = re.compile(r"^sbagliato: «(.*)» → «(.*)»$", re.S)


def descrizione_della_risposta(v: str) -> str | None:
    """Le parole della persona di una risposta «descritto: …», o None per ogni altra forma."""
    s = v.strip()
    if not s.startswith(DESCRITTO_PREFISSO):
        return None
    return " ".join(s[len(DESCRITTO_PREFISSO):].split()) or None


TRATTINI = str.maketrans({c: "-" for c in "‐‑‒–—−"})

# Un apice o un pedice la persona lo scrive a parole, nella forma con cui le domande li dicono: «T[apice 4]»,
# «Q[pedice c]», «fins.[apice 14–16]», con o senza lo spazio dopo la parola, e uno dentro l'altro. Nel .md diventano,
# dentro una formula, il LaTeX «T^{4}», «Q_{c}»; nel testo corrente la forma con cui pdf2md.py scrive gli apici e i
# pedici del testo: i caratteri in apice e in pedice di Unicode quando ognuno dei caratteri del tratto ne ha uno
# (le tabelle APICI, PEDICI e LETTERE_SU di pdf2md.py, con le lettere in apice separate da virgole come i richiami
# «ᵃ,ᵇ»), e altrimenti una formula attaccata a cio' che li regge, «fins.$^{14–16}$», come pdf2md.py scrive quelli
# delle tabelle. Le tabelle sono le stesse di pdf2md.py, che qui non si importa perche' vuole pypdfium2: la prova le
# confronta.
LIVELLO_A_PAROLE = re.compile(r"\[(apice|pedice) ?", re.I)
IN_APICE = dict(zip("0123456789+−=()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾")) | dict(zip("abcdefghijklmnoprstuvwxyz",
                                                                    "ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻ"))
IN_PEDICE = dict(zip("0123456789+−=()", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎"))
NEL_TESTO = {"apice": IN_APICE, "pedice": IN_PEDICE}
# dentro un apice o un pedice scritto a parole questi caratteri non sono del testo che si vede: «$» e le graffe
# aprirebbero una formula o un gruppo, e una «[» che non apre un altro apice o pedice chiuderebbe il tratto con la sua «]»
FUORI_DAI_LIVELLI = "$[{}"
# dentro un apice o un pedice il trattino corto fra due cifre e' il trattino lungo degli intervalli, come lo stampa il
# PDF: la persona scrive il tasto che ha, «[apice 14-16]», e il .md porta «14–16». Altrove il trattino resta com'e'
TRATTINO_FRA_CIFRE = re.compile(r"(?<=[0-9])-(?=[0-9])")
# il «$» che apre o chiude una formula, non quello scritto «\$» nel testo
DOLLARO_DI_FORMULA = re.compile(r"(?<!\\)\${1,2}")


class LivelloSbagliato(ValueError):
    pass


def _livelli(testo: str, i: int, livello: str | None = None, da: int = 0) -> tuple[list, int]:
    """I pezzi del testo da i: le stringhe com'erano, e per ogni apice o pedice a parole la coppia (livello, pezzi).
    Con livello, il tratto dentro quel livello, aperto in da, fino alla «]» che lo chiude; rende anche l'indice dopo
    di lei."""
    nodi, buf = [], []
    while i < len(testo):
        m = LIVELLO_A_PAROLE.match(testo, i)
        if m:
            if buf:
                nodi.append("".join(buf))
                buf = []
            figli, i = _livelli(testo, m.end(), m.group(1).lower(), m.start())
            nodi.append((m.group(1).lower(), figli))
            continue
        c = testo[i]
        if livello and c == "]":
            if buf:
                nodi.append("".join(buf))
            if nodi and isinstance(nodi[0], str):
                nodi[0] = nodi[0].lstrip()
            if nodi and isinstance(nodi[-1], str):
                nodi[-1] = nodi[-1].rstrip()
            nodi = [TRATTINO_FRA_CIFRE.sub("–", n) if isinstance(n, str) else n for n in nodi if n != ""]
            if not nodi:
                raise LivelloSbagliato(f"«[{livello}]» e' vuoto: fra «[{livello} » e «]» va cio' che si vede in "
                                       f"{livello}")
            return nodi, i + 1
        if livello and c in FUORI_DAI_LIVELLI:
            raise LivelloSbagliato(f"dentro «[{livello} …]» «{c}» non vale: si scrive cio' che si vede, e un apice o un "
                                   f"pedice dentro un altro con «[apice …]» o «[pedice …]»")
        buf.append(c)
        i += 1
    if livello:
        raise LivelloSbagliato(f"«{testo[da:]}» non si chiude: manca la «]» in fondo")
    if buf:
        nodi.append("".join(buf))
    return nodi, i


def in_unicode(tratto: str, livello: str) -> str | None:
    """Il tratto con i caratteri in apice o in pedice di Unicode, come pdf2md.py li scrive nel testo; None se uno dei
    caratteri non ne ha uno. Una virgola resta piatta solo fra lettere in apice, come nei richiami «ᵃ,ᵇ»."""
    tab = NEL_TESTO[livello]
    if not tratto or not all(c in tab for c in tratto.replace(",", "")):
        return None
    if "," in tratto and not (livello == "apice" and re.fullmatch(r"[a-z](?:,[a-z])+", tratto)):
        return None
    return "".join(tab.get(c, c) for c in tratto)


def _scritti(nodi: list, in_formula: bool) -> str:
    out = []
    for n in nodi:
        if isinstance(n, str):
            out.append(n)
            continue
        livello, figli = n
        segno = "^" if livello == "apice" else "_"
        if in_formula:
            out.append(segno + "{" + _scritti(figli, True) + "}")
            continue
        piatto = "".join(figli) if all(isinstance(f, str) for f in figli) else None
        u = in_unicode(piatto, livello) if piatto is not None else None
        out.append(u if u is not None else "$" + segno + "{" + _scritti(figli, True) + "}$")
    return "".join(out)


def livelli_nel_md(testo: str, in_formula: bool) -> tuple[str | None, str]:
    """Il testo della persona con gli apici e i pedici scritti a parole nella forma del .md: in una formula in LaTeX,
    nel testo come li scrive pdf2md.py; dentro un apice o un pedice il trattino corto fra due cifre e' quello lungo,
    «14–16». (None, il motivo) se un apice o un pedice a parole non si chiude, e' vuoto o
    porta un carattere che non e' del testo; un testo senza apici ne' pedici a parole resta com'e'."""
    try:
        nodi, _ = _livelli(testo, 0)
    except LivelloSbagliato as e:
        return None, str(e)
    return _scritti(nodi, in_formula), ""


def pezzo_in_formula(riga: str, pezzo: str, tipo: str = "") -> bool:
    """Il pezzo sta in una formula: e' una voce di formula, o nella riga del .md sta una volta sola, dopo un numero
    dispari di «$» che aprono o chiudono una formula."""
    if tipo == "formula":
        return True
    if not pezzo or riga.count(pezzo) != 1:
        return False
    return len(DOLLARO_DI_FORMULA.findall(riga[:riga.index(pezzo)])) % 2 == 1


# il numero di una formula, «\tag{3}» o «\tag*{3}»: il controllo disegna la formula senza, e lo mostra la domanda.
# E' il riconoscitore di verifica.NUMERO_EQUAZIONE, che qui non si importa perche' vuole pypdfium2: la prova li
# confronta
TAG_DI_FORMULA = re.compile(r"\\tag(?![A-Za-z])(\*?)\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|([^\s{}\\$]))")


def latex_da_disegnare(pezzo: str) -> str | None:
    """Il LaTeX di un pezzo di formula del .md come il messaggio del controllo in chat lo disegna: il pezzo com'e', senza i «$» o
    i «$$» che lo aprono e lo chiudono e senza il «\\tag{…}». None se non resta niente, o se resta un «$»: un pezzo che
    mescola testo e formula, o una formula tagliata a meta', non si disegna."""
    t = (pezzo or "").strip()
    intera = re.fullmatch(r"(\${1,2})(.*)\1", t, re.S)
    if intera:
        t = intera.group(2)
    t = TAG_DI_FORMULA.sub("", t).strip()
    return t if t and not DOLLARO_DI_FORMULA.search(t) else None


# il commento con cui leggi chiude un punto quando il testo che la persona vede sulla pagina e' quello del .md
MD_GIUSTO = "controllo della persona: il testo che vede sulla pagina e' quello del .md, che resta com'e'"


def testo_del_md(pezzo: str, visto: str, riga: str, tipo: str = "") -> bool:
    """Il testo che la persona vede, con gli apici e i pedici a parole scritti nella forma del .md come li scrive
    leggi, e' il pezzo del .md che la voce le ha mostrato, e quel pezzo sta nella riga del .md: il .md e' giusto. I
    due si confrontano nella forma composta di Unicode, perche' una lettera con l'accento scritta in due modi e' la
    stessa lettera sulla pagina."""
    if not pezzo or not visto or pezzo not in riga:
        return False
    nel_md = livelli_nel_md(visto, pezzo_in_formula(riga, pezzo, tipo))[0]
    uguale = unicodedata.normalize("NFC", pezzo)
    return any(unicodedata.normalize("NFC", t) == uguale for t in (visto, nel_md) if t is not None)


def md_per_il_confronto(md: str) -> str:
    """Il .md come lo si confronta con il testo del PDF: il testo com'e', con i suoi spazi, e ogni formula ridotta ai
    caratteri che si vedono, con il numero dell'equazione staccato e fra parentesi come sulla pagina, che la domanda
    mostra alla persona (revisione.per_chi_legge). Ridurre l'intera finestra a una
    formula ne toglierebbe gli spazi, e le parole non si confronterebbero piu'; scriverla a parole («[pedice h]»)
    darebbe al ritaglio caratteri che la pagina non ha."""
    import revisione as RV
    if "$" not in md:
        return RV.per_chi_legge(md)
    pezzi = re.split(r"(\$\$?[^$]*\$\$?)", md)
    return "".join(RV.per_chi_legge(p) if p.startswith("$") else p for p in pezzi)


def illeggibile_a_meta(r: dict) -> tuple[str, str] | None:
    """Le parole attorno al carattere illeggibile di cui parla il punto, nel PDF e nel .md: nella finestra del registro sta
    dopo i primi 40 caratteri, o a 40 dalla fine, se il blocco comincia prima; in quella del PDF dopo i primi 30, e una piu'
    corta del solito resta intera, perche' non si sa da che lato e' tagliata. None se nella finestra del .md non si sa quale
    sia: ne' li', ne' uno solo, o in tutti e due i posti."""
    md, pdf = r.get("md") or "", r.get("pdf") or ""
    posti = {x for x in (40, len(md) - 40) if 0 <= x < len(md) and md[x] == "\ufffd"}
    if not posti and md.count("\ufffd") == 1:
        posti = {md.index("\ufffd")}   # un blocco corto: la finestra lo porta tutto, e il carattere e' uno solo
    if len(posti) != 1:
        return None
    q = posti.pop()
    quale = md[:q].count("\ufffd")
    # una finestra che comincia a meta' di una formula ha i «$» dispari: ridurla ai caratteri che si vedono prenderebbe per
    # formula il testo che le sta in mezzo, e resta com'e'
    letto = md if md.count("$") % 2 else md_per_il_confronto(md)
    if letto.count("\ufffd") != md.count("\ufffd"):
        return None

    def attorno(testo: str, k: int) -> str:
        """La parola che porta la posizione k, con una per lato."""
        parole = [m.span() for m in re.finditer(r"\S+", testo)]
        i = next((i for i, (_, b) in enumerate(parole) if k < b), len(parole) - 1)
        return testo[parole[max(0, i - 1)][0]:parole[min(len(parole) - 1, i + 1)][1]]
    k = [m.start() for m in re.finditer("\ufffd", letto)][quale]
    return (attorno(pdf.replace("□", " "), 30) if len(pdf) >= 57 else re.sub(r"[□\s]+", " ", pdf).strip()), attorno(letto, k)


def differenza(r: dict) -> tuple[str, str]:
    """Il pezzo che il PDF porta e quello che il .md porta, nel punto r, con una parola d'appoggio per lato: la sola
    differenza, da dire nella domanda. Con una proposta, il pezzo del .md e' il suo prima e quello del PDF il suo dopo;
    senza, si confrontano parola per parola le due finestre del registro, con il .md come si legge - il testo com'e' e
    le formule a parole -, e vale la differenza
    che porta i caratteri della nota. Le parole in testa e in coda delle finestre non contano: una finestra comincia e
    finisce a meta' di una parola. Senza una differenza fra le parole, i due pezzi sono le finestre intere. Di un carattere
    illeggibile la differenza e' il carattere a meta' delle due finestre, e non la prima parola diversa: una riga ne porta
    spesso piu' d'uno, e ognuno ha il suo punto."""
    if r.get("prima") and r.get("dopo"):
        return r["dopo"], r["prima"]
    if r.get("tipo") == "carattere illeggibile":
        a_meta = illeggibile_a_meta(r)
        if a_meta:
            return a_meta
    import revisione as RV
    pdf = re.sub(r"[□\s]+", " ", r.get("pdf") or "").strip()
    md = re.sub(r"\s+", " ", md_per_il_confronto(r.get("md") or "")).strip()
    a, b = pdf.split(" "), md.split(" ")
    solo = set("".join(re.findall(r"'([^']*)'", r.get("nota") or "")))
    # i caratteri che la nota dice del solo PDF e del solo .md, per scegliere in un tratto la parola giusta di ogni lato
    solo_pdf = set("".join(re.findall(r"solo nel PDF: '([^']*)'", r.get("nota") or "")))
    solo_md = set("".join(re.findall(r"solo nel \.md: '([^']*)'", r.get("nota") or "")))
    scelta = None
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal" or i0 == 0 or j0 == 0 or i1 == len(a) or j1 == len(b):
            continue
        if " ".join(a[i0:i1]).translate(TRATTINI) == " ".join(b[j0:j1]).translate(TRATTINI):
            continue  # due trattini scritti in modo diverso, che la verifica tiene per uguali: non e' il punto
        if i1 - i0 > 1 or j1 - j0 > 1:
            # un tratto di piu' parole puo' portare piu' errori («μm after» contro «mm a er»): la domanda prende la
            # sola parola che porta i caratteri della nota, e quella del .md che le somiglia di piu'
            in_a = [k for k in range(i0, i1) if (solo_pdf or solo) & set(a[k])]
            in_b = [k for k in range(j0, j1) if (solo_md or solo) & set(b[k])]
            # parole in piu' da una parte sola (un tratto vuoto dall'altra) non hanno una parola da accoppiare: valgono
            # tutte, con la parola d'appoggio per lato, come un tratto di una parola
            if (in_a or in_b) and i1 > i0 and j1 > j0:
                ka = in_a[0] if in_a else max(range(i0, i1), key=lambda k: difflib.SequenceMatcher(None, a[k], b[in_b[0]]).ratio())
                kb = in_b[0] if in_b else max(range(j0, j1), key=lambda k: difflib.SequenceMatcher(None, a[ka], b[k]).ratio())
            else:
                ka = kb = None
            if ka is not None:
                i0, i1, j0, j1 = ka, ka + 1, kb, kb + 1
                # la parola d'appoggio solo dove le due letture coincidono: quella prima, se e' uguale
                pezzi = a[ka] + " " + b[kb]
                appoggio = ka > 0 and kb > 0 and a[ka - 1] == b[kb - 1]
                cand = ((ka - 1 if appoggio else ka), ka + 1, (kb - 1 if appoggio else kb), kb + 1, pezzi)
                if scelta is None or (solo & set(pezzi) and not solo & set(scelta[4])):
                    scelta = cand
                continue
        pezzi = " ".join(a[i0:i1] + b[j0:j1])
        if scelta is None or (solo & set(pezzi) and not solo & set(scelta[4])):
            scelta = (max(0, i0 - 1), min(len(a), i1 + 1), max(0, j0 - 1), min(len(b), j1 + 1), pezzi)
    if scelta is None:
        return pdf, md
    i0, i1, j0, j1, _ = scelta
    return " ".join(a[i0:i1]), " ".join(b[j0:j1])


def per_il_segno(nel_pdf: str, nel_md: str, nota: str) -> str:
    """Il pezzo del .md con le sole differenze che la nota del punto dichiara, prese dal PDF: e' cio' che il ritaglio
    sottolinea. Lo strato di testo del PDF differisce dal .md anche dove la pagina e' uguale - una formula senza i
    segni, uno spazio che manca -, e sottolineare ogni differenza coprirebbe il punto. Senza una differenza che la
    nota dichiara, il pezzo del PDF com'e'."""
    solo = set("".join(re.findall(r"'([^']*)'", nota or ""))) - {" "}
    out, cambiato = [], False
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, nel_md, nel_pdf, autojunk=False).get_opcodes():
        del_md, del_pdf = nel_md[i0:i1], nel_pdf[j0:j1]
        if op != "equal" and solo & set(del_md + del_pdf):
            # del tratto cambiano i soli caratteri della nota: gli altri - una parentesi, uno spazio - restano del .md
            dove = next((k for k, c in enumerate(del_md) if c in solo), len(del_md))
            resto = "".join(c for c in del_md if c not in solo)
            dove = min(dove, len(resto))
            out.append(resto[:dove] + "".join(c for c in del_pdf if c in solo) + resto[dove:])
            cambiato = True
        else:
            out.append(del_md)
    return "".join(out) if cambiato else nel_pdf


def misto_che_si_scrive(prima: str, dopo: str, riga: str) -> bool:
    """Il testo nuovo di un pezzo che porta un «$» entra nel .md com'e' se e' gia' nella forma del .md: il pezzo sta una
    volta sola nella riga, il testo nuovo porta gli stessi «$» nello stesso ordine e nessun apice o pedice a parole,
    e la riga che ne viene chiude ogni formula. Cosi' il programma non deve indovinare dove una formula comincia e
    finisce: lo dice la forma, che la persona ha visto disegnata prima di approvarla. Un testo a parole, o che apre o
    chiude una formula, non si scrive da solo."""
    if not prima or not dopo or "$" not in prima + dopo or riga.count(prima) != 1:
        return False
    if LIVELLO_A_PAROLE.search(dopo):
        return False
    if [m.group() for m in DOLLARO_DI_FORMULA.finditer(prima)] != [m.group() for m in DOLLARO_DI_FORMULA.finditer(dopo)]:
        return False
    return _pezzi_della_riga(riga.replace(prima, dopo, 1)) is not None


# il colore con cui il tratto della riga segna, dentro una formula disegnata, i caratteri del punto: quello dei segni
# rossi dei ritagli
COLORE_DEL_PUNTO = "#c8102e"


def tipo_della_riga(r: dict) -> str:
    """Il tipo del punto, per chi disegna la sua riga del .md: «formula» per ogni punto su una formula a parte, qualunque sia il
    suo tipo, perche' la riga di mezzo di una formula scritta su piu' righe non porta un «$», e letta come testo mostrerebbe
    il LaTeX. Lo dice la finestra del registro, che di una formula a parte comincia con «$$»."""
    return "formula" if (r.get("md") or "").lstrip().startswith("$$") else r.get("tipo") or ""


def _pezzi_della_riga(riga: str, tipo: str = "") -> list[tuple[int, int, str]] | None:
    """La riga del .md in pezzi, (inizio, fine, genere): «testo», «formula» fra «$», «blocco» fra «$$». Una riga dentro
    un blocco «$$» su piu' righe, senza «$», e' un blocco intero se la voce e' di formula (tipo_della_riga). None se una formula non si
    chiude nella riga."""
    if tipo == "formula" and not DOLLARO_DI_FORMULA.search(riga):
        return [(0, len(riga), "blocco")]
    pezzi, k = [], 0
    segni = list(DOLLARO_DI_FORMULA.finditer(riga))
    j = 0
    while j < len(segni):
        a = segni[j]
        chiude = next((m for m in segni[j + 1:] if m.group() == a.group()), None)
        if chiude is None:
            return None
        if a.start() > k:
            pezzi.append((k, a.start(), "testo"))
        pezzi.append((a.start(), chiude.end(), "blocco" if a.group() == "$$" else "formula"))
        k = chiude.end()
        j = segni.index(chiude) + 1
    if k < len(riga):
        pezzi.append((k, len(riga), "testo"))
    return pezzi


def _segno_nel_latex(latex: str, a: int, b: int) -> str | None:
    """Il LaTeX con i caratteri da a a b colorati, se il tratto si puo' avvolgere da solo: graffe in pari, e nessun
    comando tagliato a meta' sui due bordi. None altrimenti: la formula si segna intera."""
    # «\ », «\,» e «\%» sono comandi di un segno solo: un bordo fra la barra e il segno prende con se' tutti e due. Se no la barra resta
    # attaccata al colore, «\\textcolor» si legge come un a capo, e la persona vede il LaTeX com'e' scritto
    a_meta = lambda k: (k - len(latex[:k].rstrip("\\"))) % 2  # noqa: E731
    a, b = a - a_meta(a), b + (a_meta(b) if b < len(latex) else 0)
    t = latex[a:b]
    if not t.strip() or t.startswith("\\\\"):
        return None
    livello = 0
    for c in t:
        livello += (c == "{") - (c == "}")
        if livello < 0:
            return None
    if livello:
        return None
    # un comando tagliato: «\del|ta» o «\delta|» seguito da lettere; un «^» o un «_» in coda, o un comando che vuole
    # il suo argomento dopo il tratto
    if re.search(r"\\[A-Za-z]*$", latex[:a]) and t[:1].isalpha():
        return None
    if re.search(r"[\\^_]$", t) or (re.search(r"\\[A-Za-z]+$", t) and latex[b:b + 1].isalpha()):
        return None
    if re.search(r"\\[A-Za-z]+$", t) and latex[b:b + 1] == "{":
        return None
    colorato = "\\textcolor{" + COLORE_DEL_PUNTO + "}{" + t + "}"
    # dopo un «^», un «_» o un comando, e dove il tratto e' un argomento fra graffe, il colore va in un gruppo suo: senza,
    # l'apice o il comando prenderebbero il solo «\textcolor»
    if re.search(r"(?:[\^_]|\\[A-Za-z]+|\})\s*$", latex[:a]) or t.startswith("{"):
        colorato = "{" + colorato + "}"
    return latex[:a] + colorato + latex[b:]


# un collegamento del Markdown: chi legge ne vede il solo testo. Non e' un'immagine, e l'indirizzo puo' portare parentesi
COLLEGAMENTO = re.compile(r"(?<!!)\[([^\[\]]*)\]\((?:[^()\s]|\([^()\s]*\))*\)")


# un segno che il Markdown legge come testo perche' ha davanti una barra rovesciata; davanti a una lettera la barra si vede
PROTETTO = re.compile(r"\\(?=[!-/:-@\[-`{-~])")


def che_non_si_vede(riga: str, k0: int, k1: int, cambia: bool = False) -> set[int]:
    """I caratteri della riga che la persona non ritroverebbe sulla pagina: cio' che il .md le aggiunge, come il segno di una
    nota o il collegamento al ritaglio di una formula (riscrivi.in_piu); la barra che protegge un segno; e le quadre e
    l'indirizzo di ogni altro collegamento, salvo di quello in cui il punto (k0, k1) tocca una parte che non si vede, e che
    la persona deve allora vedere com'e'. Con cambia il tratto e' cio' che una correzione toglie o mette: un collegamento che
    vi sta tutto e' la correzione, e non si nasconde, perche' la persona approverebbe un indirizzo che non ha visto."""
    out: set[int] = {k for _, _, a, b in riscrivi.in_piu(riga) for k in range(a, b)}
    for m in COLLEGAMENTO.finditer(riga):
        nascosti = [m.start(), *range(m.end(1), m.end())]
        tutto = k0 <= m.start() and k1 >= m.end()
        # la quadra che apre e la tonda che chiude, da sole, non sono un cambio del collegamento: un segno messo subito prima o
        # subito dopo prende con se' il carattere accanto
        if (tutto and not cambia) or not tutto and not any(k0 <= k < k1 for k in nascosti[1:-1]):
            out.update(nascosti)
    # la barra rovesciata che protegge un segno, «\|» in una tabella: chi legge vede il segno. In una formula e' LaTeX, e resta
    for p0, p1, genere in _pezzi_della_riga(riga) or []:
        if genere == "testo":
            out.update(m.start() for m in PROTETTO.finditer(riga, p0, p1) if not (cambia and k0 <= m.start() < k1))
    return out


def simbolo_nel_md(d: "Doc", r: dict) -> tuple[str, int, int] | None:
    """Dove il .md porta il carattere della riga r della tabella dei simboli: (la riga del .md, inizio e fine), cercato con le
    lettere e le cifre che ha attorno nell'esempio del PDF. Li' il .md ha il valore che la riga gli da', o un'altra lettera, che
    chi chiede alla persona dice diversa. None se il posto non si ritrova, o non e' uno solo."""
    esempio, carattere, vale = r.get("esempio") or "", r.get("carattere") or "", r.get("vale") or ""
    qui = [i for i, x in enumerate(esempio) if x == carattere] if carattere else []
    if not qui or not vale:
        return None
    i = min(qui, key=lambda i: abs(i - len(esempio) / 2))
    prima, dopo = _alnum(esempio[:i])[-8:], _alnum(esempio[i + 1:])[:8]
    if len(prima) + len(dopo) < 8:
        return None
    trovati = []
    for riga in testo_md(d).split("\n"):
        posti = [k for k, x in enumerate(riga) if _alnum(x)]
        lettere = "".join(_alnum(riga[k])[:1] for k in posti)
        for m in re.finditer(re.escape(prima) + "(.{0,2}?)" + re.escape(dopo), lettere):
            a = posti[m.end(1) - 1] + 1 if m.end(1) else 0
            b = posti[m.start() + len(prima) + len(m.group(1))] if m.start() + len(prima) + len(m.group(1)) < len(posti) \
                else len(riga)
            inizio = posti[m.start() + len(prima) - 1] + 1 if prima else 0
            k = riga.find(vale, inizio, b)
            # senza il valore, la lettera che il .md porta in quel posto, se ce n'e' una
            trovati.append((riga, k, k + len(vale)) if k >= 0 else
                           (riga, posti[m.start(1)], posti[m.end(1) - 1] + 1) if m[1] else None)
    return trovati[0] if len(trovati) == 1 else None


def frase_come_si_legge(d: "Doc", c: dict) -> str:
    """La frase di una voce del campione senza cio' che un lettore di Markdown non mostra dei suoi collegamenti. Una frase
    puo' finire a meta' del testo di un collegamento, dove porta una quadra che la pagina non ha: che cosa si vede lo dice
    la riga intera del .md di adesso (riga_del_campione), se la frase vi sta una volta sola."""
    frase, n = c.get("nel_md") or "", riga_del_campione(d, c)
    riga = testo_md(d).split("\n")[n - 1] if n else ""
    if riga.count(frase) != 1:
        return frase
    i = riga.index(frase)
    nascosti = che_non_si_vede(riga, 0, 0)
    return "".join(x for k, x in enumerate(frase, i) if k not in nascosti)


def campione_da_disegnare(d: "Doc", c: dict) -> list[str]:
    """Una voce del campione come la chat la disegna: la formula, o la frase come si legge, senza niente in rosso. La frase e'
    intera: il «sì» della persona dice giusto tutto cio' che il ritaglio ha in giallo, e non una parte."""
    latex = latex_da_disegnare(c.get("nel_md", "")) if c.get("tipo") == "formula" else None
    if latex:
        return [latex]
    frase = frase_come_si_legge(d, c)
    return da_disegnare(tratto_leggibile(frase, frase, "", largo=len(frase), anche_senza_formule=True, segno=(0, 0)))


def tratto_leggibile(riga: str, pezzo: str, tipo: str = "", largo: int = 90,
                     anche_senza_formule: bool = False, segno: tuple[int, int] | None = None,
                     segni: list[tuple[int, int]] | None = None) -> dict | None:
    """Il tratto della riga del .md attorno al pezzo, come il messaggio del controllo in chat lo mostra: il testo com'e' e ogni
    formula intera, da disegnare, con il segno sui pezzi che il punto tocca. Una formula non si taglia: il tratto si
    allarga fino ai suoi «$»; il testo si taglia fra due parole, a circa largo caratteri per lato, con «…» dove la
    riga continua. Dentro una formula i caratteri del punto si colorano dove il tratto si avvolge da solo
    (_segno_nel_latex); altrimenti si segna la formula intera. Il numero dell'equazione resta nel blocco, dove il
    disegno lo porta; in una formula in riga diventa testo, «(3)». None se il pezzo non sta una volta sola nella riga,
    se una formula non si chiude, o se il tratto non tocca nessuna formula e anche_senza_formule non lo chiede: la
    pagina mostra allora il testo com'e'. Con segno, (inizio, fine) nella riga, il tratto segna quei caratteri al posto
    del pezzo: le sole cose che una correzione cambia; con segni, piu' tratti vicini, ognuno segnato da se'. Di un
    collegamento si mostra il testo e non l'indirizzo, e largo conta i caratteri che si vedono."""
    if segni:
        segno = (min(a for a, _ in segni), max(b for _, b in segni))
    if not pezzo or riga.count(pezzo) != 1:
        return None
    pezzi = _pezzi_della_riga(riga, tipo)
    if pezzi is None:
        return None
    k0, k1 = segno if segno else (riga.index(pezzo), riga.index(pezzo) + len(pezzo))
    # il pezzo mostrato e' spesso una finestra che comincia e finisce con una parola d'appoggio: si tolgono gli spazi
    # ai bordi, che non si segnano
    while k0 < k1 and riga[k0].isspace():
        k0 += 1
    while k1 > k0 and riga[k1 - 1].isspace():
        k1 -= 1
    nascosti = che_non_si_vede(riga, k0, k1, cambia=bool(segno))
    tagli = segni or [(k0, k1)]
    da, a = k0, k1
    for _ in range(largo):
        da = next((i for i in range(da - 1, -1, -1) if i not in nascosti), 0)
        a = next((i for i in range(a, len(riga)) if i not in nascosti), len(riga) - 1) + 1
    while da > 0 and da - 1 in nascosti:
        da -= 1
    while a < len(riga) and a in nascosti:
        a += 1
    for p0, p1, genere in pezzi:
        if genere != "testo" and p0 < da < p1:
            da = p0
        if genere != "testo" and p0 < a < p1:
            a = p1
    # nel testo il taglio cade fra due parole
    if da > 0 and not any(g != "testo" and p0 == da for p0, _, g in pezzi):
        spazio = riga.find(" ", da, k0)
        da = spazio + 1 if spazio >= 0 else da
    if a < len(riga) and not any(g != "testo" and p1 == a for _, p1, g in pezzi):
        spazio = riga.rfind(" ", k1, a)
        a = spazio if spazio >= 0 else a
    out, formule = [], 0
    for p0, p1, genere in pezzi:
        x0, x1 = max(p0, da), min(p1, a)
        if x0 >= x1:
            continue
        if genere == "testo":
            bordi = sorted({x0, x1, *(min(max(k, x0), x1) for t in tagli for k in t)})
            for y0, y1 in zip(bordi, bordi[1:]):
                rosso = any(t0 <= y0 and y1 <= t1 for t0, t1 in tagli)
                visto = "".join(riga[i] for i in range(y0, y1) if i not in nascosti)
                if visto and out and "testo" in out[-1] and out[-1]["segno"] == rosso:
                    out[-1]["testo"] += visto
                elif visto:
                    out.append({"testo": visto, "segno": rosso})
            continue
        formule += 1
        apre = 2 if genere == "blocco" and riga.startswith("$$", p0) else (1 if riga[p0] == "$" else 0)
        i0, i1 = p0 + apre, p1 - apre
        latex = riga[i0:i1]
        suoi = [(t0, t1) for t0, t1 in tagli if t0 < p1 and t1 > p0]
        tocca = bool(suoi)
        segnato = None
        if tocca and not any(t0 <= i0 and t1 >= i1 for t0, t1 in suoi):
            segnato = _segno_nel_latex(latex, max(min(t for t, _ in suoi), i0) - i0, min(max(t for _, t in suoi), i1) - i0)
        numero = None
        if genere != "blocco":
            m = TAG_DI_FORMULA.search(latex)
            if m:
                numero = m.group(2) or m.group(3)
                latex = TAG_DI_FORMULA.sub("", latex).strip()
                segnato = TAG_DI_FORMULA.sub("", segnato).strip() if segnato else None
        out.append({"formula": latex.strip(), "blocco": genere == "blocco", "segno": tocca,
                    **({"segnata": segnato.strip()} if segnato else {})})
        if numero:
            out.append({"testo": f" ({numero})", "segno": False})
    if not formule and not anche_senza_formule:
        return None
    return {"pezzi": out, "prima": da > 0, "dopo": a < len(riga)}


# il testo dentro una formula della chat: «\text{…}» porta i caratteri com'e', salvo quelli che il LaTeX legge come
# comandi
IN_TEXT = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "%": r"\%", "#": r"\#", "&": r"\&",
           "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}


def _in_text(s: str) -> str:
    return r"\text{" + "".join(IN_TEXT.get(c, c) for c in s) + "}"


def _colorato(latex: str) -> str:
    return r"\textcolor{" + COLORE_DEL_PUNTO + "}{" + latex + "}"


def cio_che_cambia(prima: str, dopo: str) -> tuple[tuple[int, int], tuple[int, int]]:
    """Il tratto che cambia fra prima e dopo, (inizio, fine) in ciascuno: dal primo carattere diverso all'ultimo. Un
    tratto vuoto - un carattere aggiunto o tolto - si allarga al carattere prima, o a quello dopo, perche' il segno si
    veda."""
    a = 0
    while a < min(len(prima), len(dopo)) and prima[a] == dopo[a]:
        a += 1
    b = 0
    while b < min(len(prima), len(dopo)) - a and prima[-1 - b] == dopo[-1 - b]:
        b += 1
    tp, td = [a, len(prima) - b], [a, len(dopo) - b]
    for t, n in ((tp, len(prima)), (td, len(dopo))):
        if t[0] == t[1]:
            if t[0] > 0:
                t[0] -= 1
            elif t[1] < n:
                t[1] += 1
    return (tp[0], tp[1]), (td[0], td[1])


def da_disegnare(tratto: dict | None, larga: int = 75) -> list[str]:
    """Il tratto della riga come la chat lo disegna: una formula sola per riga, con il testo dentro «\\text{…}», perche'
    il visualizzatore della chat non deve indovinare dove una formula comincia e finisce (un «$h,$» con la virgola
    prima del «$» non lo riconosce). Il punto e' in rosso: il testo, e nelle formule i caratteri che il tratto colora,
    o la formula intera. Una formula a parte va su una riga sua, con il suo numero. Una formula non va mai a capo, e
    il visualizzatore la fa scorrere: il tratto si spezza allora in righe di circa larga caratteri che si vedono, fra
    due parole e mai dentro una formula. Ogni stringa va fra «$$» e «$$»."""
    if not tratto:
        return []
    # i pezzi della riga, uno per parola del testo e uno per formula: (LaTeX, caratteri che si vedono, se prima del
    # pezzo si puo' andare a capo). Si va a capo solo dove c'e' uno spazio: un punto o una virgola attaccati alla
    # formula prima restano con lei
    pezzi: list[tuple[str, int, bool]] = [(r"\text{… }", 2, True)] if tratto.get("prima") else []
    righe = []
    spazio = True

    def a_capo():
        if pezzi:
            righe.append(pezzi[:])
            pezzi.clear()
    for p in tratto["pezzi"]:
        if "testo" in p:
            for parola in re.findall(r"\s*\S+\s*|\s+", p["testo"]):
                t = _in_text(parola)
                # il testo segnato in grassetto, perche' anche un punto rosso si veda
                pezzi.append((_colorato(t.replace(r"\text{", r"\textbf{", 1)) if p["segno"] else t, len(parola),
                              spazio or parola[:1].isspace()))
                spazio = parola[-1:].isspace()
            continue
        latex = p.get("segnata") or (_colorato(p["formula"]) if p["segno"] else p["formula"])
        if p["blocco"]:
            a_capo()
            righe.append([(latex, 0, True)])
            spazio = True
        else:
            visti = len(re.sub(r"\\[A-Za-z]+|[{}^_\s]", "", p["formula"])) + len(re.findall(r"\\[A-Za-z]+", p["formula"]))
            pezzi.append(("{" + latex + "}", visti, spazio))
            spazio = False
    if tratto.get("dopo"):
        pezzi.append((r"\text{ …}", 2, True))
    a_capo()
    out = []
    for riga in righe:
        linea, n = [], 0
        for latex, visti, spezza in riga:
            if linea and spezza and n + visti > larga:
                out.append("".join(linea))
                linea, n = [], 0
            if linea and latex.startswith(r"\text{") and linea[-1].startswith(r"\text{"):
                # due parole di testo vicine stanno in un solo «\text{…}»
                linea[-1] = linea[-1][:-1] + latex[len(r"\text{"):]
            else:
                linea.append(latex)
            n += visti
        if linea:
            out.append("".join(linea))
    return out


def pezzo_del_punto(d: "Doc", r: dict) -> str:
    """Il pezzo del .md che una risposta «È sbagliato» sostituisce: il prima della proposta, se c'e'; altrimenti il
    pezzo che la domanda mostra, se sta una volta sola nella riga del .md; altrimenti la finestra del registro, se ci
    sta lei. Un pezzo che non sta nella riga lo rende com'e': leggi non lo applica, e la risposta resta da guardare."""
    if r.get("prima") and r.get("dopo"):
        return r["prima"]
    suo = carattere_nel_md(d, segno_scritto(d, r))
    if suo:
        # la verifica sa quale carattere e': la sua parola, e le vicine finche' il pezzo non sta una volta sola nella riga
        _, riga, k = suo
        parole = [m.span() for m in re.finditer(r"\S+", riga)]
        i = next(i for i, (_, b) in enumerate(parole) if k < b)
        for n in range(len(parole)):
            pezzo = riga[parole[max(0, i - n)][0]:parole[min(len(parole) - 1, i + n)][1]]
            if riga.count(pezzo) == 1:
                return pezzo
    cella = cella_nel_md(d, r)
    if cella:
        return cella[1][cella[2]:cella[3]]
    mostrato = differenza(r)[1]
    # in una formula a parte la domanda mostra la formula a parole, che il .md non porta, e la correzione la riscrive
    # intera: vale prima la finestra del registro, la formula, con i suoi «$$» o senza
    intera = ((r.get("md") or "").strip(), latex_da_disegnare(r.get("md") or "") or "")
    for p in ((*intera, mostrato) if r.get("tipo") == "formula" else (mostrato, *intera)):
        if p and riga_del_pezzo(d, r, p).count(p) == 1:
            return p
    return mostrato


def riga_del_pezzo(d: "Doc", r: dict, pezzo: str) -> str:
    """La riga del .md che porta il pezzo del punto: quella del registro, se lo porta una volta sola; altrimenti la sola
    riga vicina, tre righe prima o dopo, che lo porta una volta sola. Una formula a parte scritta su piu' righe, fra
    due righe «$$», il registro la segna a volte sulla riga del «$$», e il pezzo sta sulla riga dopo. Senza una riga
    cosi', la riga del registro."""
    suo = carattere_nel_md(d, segno_scritto(d, r))
    if suo and pezzo and suo[1].count(pezzo) == 1:
        return suo[1]
    if r.get("tipo") == "tabella" and "cella riga" in (r.get("nota") or "") and not (r.get("prima") and r.get("dopo")):
        # la riga della sua cella, o nessuna: presa fra le vicine, la correzione cambierebbe una cella giusta. Dove il pezzo vi sta
        # piu' volte, o la cella non si sa quale sia, la correzione non si scrive da sola
        cella = cella_nel_md(d, r)
        return cella[1] if cella else ""
    if pezzo and "\n" in pezzo:
        # un pezzo su piu' righe - una formula a parte con i suoi «$$» e i suoi a capo, come la verifica la scrive nel
        # prima di una correzione -: la «riga» e' il pezzo stesso, se il .md lo porta una volta sola
        try:
            if d.md.read_text(encoding="utf-8").count(pezzo) == 1:
                return pezzo
        except OSError:
            pass
    base = riga_del_md(d, r)
    if not base:
        return r.get("md") or ""
    n, riga = base
    if not pezzo or riga.count(pezzo) == 1:
        return riga
    try:
        righe = d.md.read_text(encoding="utf-8").split("\n")
    except OSError:
        return riga
    vicine = [righe[k] for k in range(max(0, n - 4), min(len(righe), n + 3)) if righe[k].count(pezzo) == 1]
    return vicine[0] if len(vicine) == 1 else riga


def proposta_del_punto(d: "Doc", r: dict) -> dict | None:
    """La correzione che il messaggio propone per il punto, il prima e il dopo: quella del registro, o quella che la nota dice."""
    if r.get("prima") and r.get("dopo"):
        return {"prima": r["prima"], "dopo": r["dopo"]}
    dopo = proposta_dalla_nota(d, r)
    return {"prima": pezzo_del_punto(d, r), "dopo": dopo} if dopo else None


def anteprima_di(d: "Doc", codice: str, testo: str) -> dict:
    """Che cosa farebbe leggi della risposta «È sbagliato» con questo testo, prima di registrarla: la riga del .md con il
    testo al posto del pezzo, da disegnare nella chat con il tratto nuovo in rosso, e se entrera' nel .md da sola o
    restera' da guardare, e perche'. La persona vede queste righe, e non una formula scritta dalla sessione. Una
    correzione che il programma non sa disegnare non entra: l'anteprima non ha impronta, e non chiede un «sì»."""
    if not codice.startswith("p:"):
        return {"errore": "l'anteprima vale per i punti, p:…"}
    r = next((x for x in registro_del(d.f("registro")).righe if x["id"] == codice[2:]), None)
    if r is None:
        return {"errore": f"nel registro non c'e' il punto {codice[2:]}"}
    prima = pezzo_del_punto(d, r)
    riga = riga_del_pezzo(d, r, prima)
    testo = testo.strip()
    if riga.count(prima) != 1:
        entra, perche, dopo = False, "il pezzo del .md non sta una volta sola nella sua riga", None
    elif misto_che_si_scrive(prima, testo, riga):
        entra, perche, dopo = True, "", testo
    elif "$" in prima + testo:
        entra, dopo = False, None
        perche = ("il pezzo mescola testo e formule, e il testo nuovo non porta gli stessi «$» nello stesso ordine, o "
                  "porta apici o pedici a parole, o lascia una formula aperta")
    else:
        dopo, perche = livelli_nel_md(testo, pezzo_in_formula(riga, prima, tipo_della_riga(r)))
        entra = dopo is not None and dopo != prima
        if dopo == prima:
            perche = "il testo e' quello che il .md porta gia': il punto si chiude con il .md com'e'"
    nuova = riga.replace(prima, dopo, 1) if entra else None
    tipo = tipo_della_riga(r)
    non_si_disegna = False
    if nuova:
        # si segnano le sole cose che cambiano, nella riga di adesso e in quella nuova
        k = riga.index(prima)
        (p0, p1), (d0, d1) = cio_che_cambia(prima, dopo)
        disegno_prima = da_disegnare(tratto_leggibile(riga, prima, tipo, anche_senza_formule=True,
                                                      segno=(k + p0, k + p1)))
        disegno_dopo = da_disegnare(tratto_leggibile(nuova, dopo, tipo, anche_senza_formule=True,
                                                     segno=(k + d0, k + d1)))
        if not disegno_prima or not disegno_dopo:
            # una riga che non si disegna - il testo nuovo che sta piu' volte nella riga, una formula che non si chiude
            # -: la correzione non si chiede e non si registra, senza impronta, perche' la persona non la vedrebbe. Niente
            # riga di ripiego con il testo com'e': la persona non legge il LaTeX
            entra, disegno_dopo, non_si_disegna = False, [], True
            perche = "il programma non sa disegnarla, e una correzione entra solo vista disegnata"
    else:
        disegno_prima = da_disegnare(tratto_leggibile(riga, prima, tipo, anche_senza_formule=True))
        disegno_dopo = []
    # una correzione che cambia solo graffe o spazi del LaTeX si disegna come prima: la persona non la vede, e il
    # messaggio glielo dice invece di chiederle di confrontare due disegni uguali
    si_vede = bool(entra) and re.sub(r"[{}\s]", "", prima) != re.sub(r"[{}\s]", "", dopo or "")
    impronta = hashlib.sha256("\n".join([codice, prima, testo]).encode("utf-8")).hexdigest()[:12] if entra else None
    return {"codice": codice, "prima": prima, "testo": testo, "dopo": dopo, "entra": entra, "perche": perche,
            "prima_da_disegnare": disegno_prima, "dopo_da_disegnare": disegno_dopo, "si_vede": si_vede,
            "impronta": impronta, "non_si_disegna": non_si_disegna}


def anteprime_del(d: "Doc") -> Path:
    """Il file delle anteprime mostrate alla persona, per impronta: di una correzione proposta il codice, il pezzo e il
    testo nuovo, che risposta registra da qui al suo «sì»; di correggi cio' che serve a rifare l'anteprima alla
    conferma."""
    return d.raw / f"anteprime{d.suf}.json"


def _righe_disegnate(righe: list[str]) -> list[str]:
    return [f"$${r}$$" for r in righe]


# i segni che una proposta dalla nota aggiunge: quelli che chiudono una frase o un inciso. Le parentesi e le virgolette
# no: si aprono e si chiudono in coppia, e il posto di uno solo non si deduce dalle parole vicine
SEGNI_PROPONIBILI = ".,;:"


def proposta_dalla_nota(d: "Doc", r: dict) -> str | None:
    """Il testo nuovo del pezzo del punto quando la nota dice che il PDF ha un segno che il .md non ha, e il posto e'
    uno solo: nel PDF il segno sta fra un carattere e una parola; nella riga del .md quella parola compare una volta
    sola dopo quel carattere - saltando il «$» che chiude una formula -, fuori da una formula e dentro il pezzo. Il
    segno si mette subito dopo il carattere. None dove la nota dice altro, o il posto non e' uno solo: allora chiede
    la persona. Una proposta cosi' passa dall'anteprima, e la persona la vede disegnata prima del «sì»."""
    if r.get("prima") or r.get("dopo"):
        return None
    nota = r.get("nota") or ""
    if non_tradotti(nota):
        # il segno del PDF puo' essere il codice di un font di simboli che la tabella non traduce: la correzione la
        # scrive la persona
        return None
    segno = "".join(re.findall(r"solo nel PDF: '([^']*)'", nota)).strip()
    if len(segno) != 1 or segno not in SEGNI_PROPONIBILI or "".join(re.findall(r"solo nel \.md: '([^']*)'", nota)).strip():
        return None
    pdf = unicodedata.normalize("NFKC", r.get("pdf") or "")
    nel_pdf = []
    for i, c in enumerate(pdf):
        if c != segno:
            continue
        prima_c = pdf[:i].rstrip()[-1:]
        parola = re.match(r"\s*([^\W\d_]+)", pdf[i + 1:])
        if prima_c and parola:
            nel_pdf.append((prima_c, parola.group(1)))
    if len(nel_pdf) != 1:
        return None
    prima_c, parola = nel_pdf[0]
    pezzo = pezzo_del_punto(d, r)
    riga = riga_del_pezzo(d, r, pezzo)
    if not pezzo or riga.count(pezzo) != 1:
        return None
    k0 = riga.index(pezzo)
    k1 = k0 + len(pezzo)
    posti = []
    for m in re.finditer(r"(?<![^\W\d_])" + re.escape(parola) + r"(?![^\W\d_])", riga):
        i = m.start()
        while i > 0 and riga[i - 1].isspace():
            i -= 1
        q = i
        while q > 0 and riga[q - 1] == "$":
            q -= 1
        visto = unicodedata.normalize("NFKC", riga[q - 1:q]) if q > 0 else ""
        fuori = len(DOLLARO_DI_FORMULA.findall(riga[:i])) % 2 == 0
        if visto == prima_c and fuori and riga[i:i + 1] != segno:
            posti.append(i)
    if len(posti) != 1 or not k0 <= posti[0] <= k1:
        return None
    nuova = riga[:posti[0]] + segno + riga[posti[0]:]
    return nuova[k0:k1 + 1]


def salva_anteprima(d: "Doc", a: dict):
    """Un'anteprima mostrata alla persona, nel file delle anteprime, per la sua impronta."""
    f = anteprime_del(d)
    try:
        tutte = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except ValueError:
        tutte = {}
    tutte[a["impronta"]] = {"codice": a["codice"], "prima": a["prima"], "testo": a["testo"]}
    f.write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")


def testo_dell_anteprima(d: "Doc", codice: str, impronta: str) -> tuple[str | None, str]:
    """Il testo che l'anteprima con questa impronta ha mostrato, se e' di questo codice e il pezzo del .md e' ancora
    quello; altrimenti (None, il perche')."""
    f = anteprime_del(d)
    try:
        a = json.loads(f.read_text(encoding="utf-8")).get(impronta) if f.exists() else None
    except ValueError:
        a = None
    if not a:
        return None, f"nessuna anteprima con l'impronta {impronta}: il testo si corregge con riscrivi.py"
    if a.get("codice") != codice:
        return None, f"l'anteprima {impronta} e' della voce {a.get('codice')}, non di {codice}"
    r = next((x for x in registro_del(d.f("registro")).righe if x["id"] == codice[2:]), None)
    if r is None or pezzo_del_punto(d, r) != a.get("prima"):
        return None, f"il pezzo del .md e' cambiato dopo l'anteprima {impronta}: il testo si corregge con riscrivi.py"
    return a.get("testo"), ""


# ---- la correzione libera: il prima e il dopo di un punto qualunque del .md, che la persona ha approvato, in un registro
# suo, _raw/correzioni-libere[-nome].json, che pdf2md.py legge con lo stesso nome. Da qui una correzione del registro si
# ritira, o si lega a una voce del campione; una nuova non vi entra: il testo lo corregge la sessione nella copia del .md,
# con riscrivi.py
FILE_LIBERE = "correzioni-libere"
# la prova che il registro dichiara per il ritiro di una correzione libera
PROVA_RITIRO = "la persona ha chiesto di ritirarla vedendo il prima, il dopo e dove sta"


def correzioni_libere_del(d: "Doc") -> Path:
    return d.raw / f"{FILE_LIBERE}{d.suf}.json"


def dove_a_parole(a: dict) -> str:
    pagine = a.get("pagine") or []
    dove = (f"pagina {pagine[0]} del PDF" if len(pagine) == 1 else
            f"pagine {', '.join(map(str, pagine))} del PDF" if pagine else
            "pagina del PDF non nota (la mappa del .md non c'e' o non corrisponde)")
    return dove + (f"; frase da cercare: «{a['cerca']}»" if a.get("cerca") else "")


def anteprima_campione_ok(d: "Doc", codice: str, chi: str, ragione: str) -> dict:
    """La risposta di una voce del campione gia' registrata come errore, che la persona cambia in «ok»: leggi non
    sostituisce una riga gia' rivista, e questa e' la strada per farlo, con la stessa anteprima e la stessa conferma."""
    f = d.f("campione")
    if not f.exists():
        return {"errore": f"non c'e' {f.name}: il documento non ha un campione"}
    _, righe = leggi_csv(f)
    r = next((x for x in righe if x.get("id") == codice[2:]), None)
    if r is None:
        return {"errore": f"nel campione non c'e' la voce {codice[2:]}"}
    esito = (r.get("esito") or "").strip()
    if not esito:
        return {"errore": f"la voce {codice} non ha ancora una risposta registrata: si risponde con rispondi, e leggi "
                          f"la registra"}
    if esito.strip(" .!").lower() in persona.ESITI_OK_CAMPIONE:
        return {"errore": f"la voce {codice} e' gia' «{esito}», che lo stato conta come giusta"}
    if esito.lower() in ("corretto", "esclusa"):
        # non e' un errore che aspetta: «esclusa» e' una frase che la persona non ha visto intera, «corretto» un
        # errore gia' chiuso; cambiarle in «ok» le metterebbe fra le frasi riviste e trovate giuste
        return {"errore": f"la voce {codice} e' «{esito}», non un errore registrato: non si cambia in «ok»"}
    impronta = hashlib.sha256("\n".join(["campione", d.suf, codice, esito, r.get("commento") or "", r.get("chi") or "",
                                         r.get("quando") or "", chi, ragione]).encode("utf-8")).hexdigest()[:12]
    messaggio = (f"La voce {codice} del campione ({r.get('tipo') or '?'}, pagina {r.get('pagina') or '?'}) ora è "
                 f"«{esito}», a nome di {r.get('chi') or '?'}" + (f", con «{r['commento']}»" if r.get("commento") else "")
                 + f".\nDiventa «ok» a nome di {chi}: il .md resta com'è."
                 + (f"\nLa ragione: {ragione}" if ragione else "")
                 + "\n\nIl .md ora:\n\n" + ("\n".join(_righe_disegnate(campione_da_disegnare(d, r)))
                                            or f"«{frase_mostrata(r)}»")
                 + f"\n\n{DOMANDA_MD} Rispondi «sì» per registrarlo, oppure dimmi a parole che cosa non va.")
    return {"codice": codice, "chi": chi, "ragione": ragione, "esito_di_prima": esito,
            "commento_di_prima": r.get("commento") or "", "chi_di_prima": r.get("chi") or "",
            "quando_di_prima": r.get("quando") or "", "impronta": impronta, "messaggio": messaggio}


def voce_del_campione_da_cambiare(d: "Doc", codice: str) -> tuple[dict | None, str]:
    """La voce del campione con questo codice, se e' un errore registrato che si puo' ancora cambiare; altrimenti
    (None, perche' no)."""
    f = d.f("campione")
    if not f.exists():
        return None, f"non c'e' {f.name}: il documento non ha un campione"
    _, righe = leggi_csv(f)
    r = next((x for x in righe if x.get("id") == codice[2:]), None)
    if r is None:
        return None, f"nel campione non c'e' la voce {codice[2:]}"
    esito = (r.get("esito") or "").strip()
    if not esito:
        return None, (f"la voce {codice} non ha ancora una risposta registrata: si risponde con rispondi, e leggi la "
                      f"registra")
    if esito.strip(" .!").lower() in persona.ESITI_OK_CAMPIONE:
        return None, f"la voce {codice} e' gia' «{esito}», che lo stato conta come giusta"
    if esito.lower() in ("corretto", "esclusa"):
        return None, f"la voce {codice} e' «{esito}», non un errore registrato"
    return r, ""


def cambia_dentro_la_frase(frase: str, prima: str, dopo: str) -> bool:
    """Se la correzione «prima» -> «dopo» cambia qualcosa dentro la frase della voce del campione: il tratto che cambia,
    tolto cio' che prima e dopo hanno in comune ai due capi, deve cadere dentro la frase. Il prima sta dentro la
    frase, o la contiene intera perche' allungato con le parole vicine. Un prima che si accavalla soltanto a un capo
    della frase non basta: lo stesso pezzo di testo puo' stare accanto a un'altra frase, e il testo da solo non dice
    il posto. Una correzione su un'altra frase non sistema l'errore della voce, e legarla la conterebbe corretta con
    l'errore ancora nel .md."""
    if not frase or not prima:
        return False
    a = 0
    while a < min(len(prima), len(dopo)) and prima[a] == dopo[a]:
        a += 1
    b = 0
    while b < min(len(prima), len(dopo)) - a and prima[len(prima) - 1 - b] == dopo[len(dopo) - 1 - b]:
        b += 1
    inizio, fine = a, len(prima) - b   # il tratto del prima che cambia; vuoto se la correzione aggiunge soltanto
    if prima in frase:
        return True
    tratti = []
    i = prima.find(frase)
    while i >= 0:
        tratti.append((i, i + len(frase)))
        i = prima.find(frase, i + 1)
    # un tratto che cambia tocca la frase se vi entra; un'aggiunta pura se cade dentro o sul suo bordo
    return any((inizio < f and fine > s) if fine > inizio else (s <= inizio <= f) for s, f in tratti)


def anteprima_campione_libera(d: "Doc", codice: str, chi: str, libera: str) -> dict:
    """Il legame fra una voce del campione registrata come errore e la correzione libera che lo sistema. La voce resta
    un errore trovato dalla persona, con la correzione accanto, nella colonna «correzione»: la verifica la conta fra
    gli errori corretti dalla persona quando pdf2md ha applicato quella correzione, e da li' estrae il giro nuovo del
    campione, perche' un errore trovato dice che altri possono stare nelle parti che nessuno ha visto. La strada
    dell'«ok» direbbe invece che il .md era giusto."""
    r, perche = voce_del_campione_da_cambiare(d, codice)
    if r is None:
        return {"errore": perche}
    if not libera.startswith("libera-"):
        return {"errore": f"--libera vuole l'id di una correzione libera, libera-…, non «{libera}»"}
    dati, perche = leggi_libere(d)
    if dati is None:
        return {"errore": perche}
    c = next((x for x in dati["correzioni"] if isinstance(x, dict) and x.get("id") == libera), None)
    if c is None:
        return {"errore": f"nel registro delle correzioni libere non c'e' {libera}"}
    if libera in ritirate_del(dati):
        return {"errore": f"la correzione libera {libera} e' ritirata: non sistema piu' niente"}
    if (r.get("correzione") or "").strip() == libera:
        return {"errore": f"la voce {codice} e' gia' legata a {libera}"}
    di_prima = (r.get("correzione") or "").strip()
    prima, dopo = str(c.get("prima") or ""), str(c.get("dopo") or "")
    if not cambia_dentro_la_frase(r.get("nel_md") or "", prima, dopo):
        return {"errore": f"la correzione libera {libera} non cambia niente dentro la frase della voce {codice}, "
                          f"«{r.get('nel_md') or ''}»: non sistema il suo errore, e la voce non si lega. Il prima di una "
                          f"correzione che la sistema sta dentro la frase, o la contiene intera; se la frase nel .md "
                          f"e' cambiata da quando la voce e' stata estratta, la voce resta un errore e lo si dice alla "
                          f"persona"}
    impronta = hashlib.sha256("\n".join(["campione-libera", d.suf, codice, r.get("esito") or "",
                                         r.get("commento") or "", r.get("correzione") or "", libera, prima, dopo,
                                         chi]).encode("utf-8")).hexdigest()[:12]
    messaggio = (f"La voce {codice} del campione ({r.get('tipo') or '?'}, pagina {r.get('pagina') or '?'}), "
                 f"«{r.get('nel_md') or ''}», è «{r.get('esito')}», a nome di {r.get('chi') or '?'}"
                 + (f", con «{r['commento']}»" if r.get("commento") else "") + "."
                 + (f"\nOra è legata a {di_prima}: il legame passa alla correzione qui sotto." if di_prima else "")
                 + f"\nLa sistema la correzione libera {libera}: «{prima}» diventa «{dopo}»."
                 + "\nLa voce resta un errore trovato da te, che conta fra quelli corretti quando la correzione entra "
                   "nel .md; quando ogni errore del campione è corretto, se l'ultimo giro ne ha trovato almeno uno, il "
                   "campione estrae un giro nuovo fra le parti che nessuno ha visto."
                 + f"\n\n{DOMANDA_CORREZIONE} Rispondi «sì» per registrarla, oppure dimmi a parole che cosa non va.")
    return {"codice": codice, "chi": chi, "libera": libera, "impronta": impronta, "messaggio": messaggio}


def _anteprime(d: "Doc") -> dict:
    f = anteprime_del(d)
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except ValueError:
        return {}


def consuma_anteprima(d: "Doc", impronta: str) -> None:
    """Toglie dal file delle anteprime quella che un «sì» ha appena usato: un'anteprima vale per un «sì» solo, e il
    comando di conferma rilanciato piu' tardi non scrive di nuovo. Chi la vuole di nuovo rifa' l'anteprima, e la persona
    la rivede."""
    tutte = _anteprime(d)
    if tutte.pop(impronta, None) is not None:
        anteprime_del(d).write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")


def comando_intero(programma: str, *argomenti: str) -> str:
    """Un comando da lanciare com'e', come go.py scrive le sue righe POI: il Python che sta girando, con -I -B, il
    percorso del programma accanto a questo, e gli argomenti fra virgolette dove servono. Chi lo legge lo esegue senza
    dover sapere quale Python ne' dove sta il programma."""
    parti = [f'"{sys.executable}"', "-I", "-B", f'"{QUI / programma}"']
    parti += [x if re.fullmatch(r"[\w.:\-]+", x) else f'"{x}"' for x in argomenti]
    return " ".join(parti)


def del_lancio(d: "Doc") -> dict[str, str]:
    """La porta e la consegna, «ingresso» e «uscita», che l'ultimo lancio della coda ha tenuto per questa cartella dei documenti; niente dove sono quelle dei luoghi."""
    lavoro = d.dir.parent
    try:
        tenuta = json.loads((lavoro / "_controllo" / "go-lancio.json").read_text(encoding="utf-8"))
        if not isinstance(tenuta, dict) or Path(str(tenuta.get("lavoro"))).resolve() != lavoro.resolve():
            return {}  # il file di un'altra cartella: una copia del lavoro porta con se' quello dell'originale
    except (OSError, ValueError):
        return {}
    return {k: tenuta[k] for k in ("ingresso", "uscita") if isinstance(tenuta.get(k), str) and tenuta[k]}


def comando_della_coda(d: "Doc", solo: bool = False) -> str:
    """Il lancio di go.py avanti che porta nel testo cio' che si e' appena registrato, con la cartella dei documenti
    se non e' quella dei luoghi, e con la porta e la consegna che l'ultimo lancio della coda ha tenuto per questa
    cartella in _controllo/go-lancio.json, dove go.py le scrive quando non sono quelle dei luoghi: senza, il comando
    di un giro di prova consegnerebbe nella cartella dei luoghi. Con solo, il lancio che mette nella coda il
    documento, che non vi e'."""
    lavoro = d.dir.parent
    altrove = [] if lavoro.resolve() == Path(LAVORO).resolve() else ["--lavoro", str(lavoro)]
    for k, dove in del_lancio(d).items():
        altrove += ["--" + k, dove]
    return comando_intero("go.py", *altrove, "avanti", *(["--solo", d.dir.name] if solo else []))


def nella_coda(d: "Doc") -> bool:
    """Se la coda ha preso il documento: la cartella ha _raw/go.json, come go.in_coda la riconosce. Un documento che
    non vi e' - lavorato prima della coda, o a mano - go.py avanti non lo porta avanti."""
    return (d.raw / "go.json").is_file()


def passi_della_coda(d: "Doc") -> dict:
    """I passi che la coda ha segnato per il documento, o per la sezione; nessuno se non l'ha preso, o se il file non si legge."""
    try:
        passi = json.loads((d.raw / f"go{d.suf}.json").read_text(encoding="utf-8")).get("passi")
    except (OSError, ValueError, AttributeError):
        return {}
    return {k: x for k, x in passi.items() if isinstance(x, dict)} if isinstance(passi, dict) else {}


def fine_del_controllo(d: "Doc") -> str:
    """Quando e' finito l'ultimo controllo della persona, come lo segna go.py controllato; per un documento chiuso da una coda di prima, quando si e'
    chiuso. Vuoto se nessun controllo e' finito."""
    passi = passi_della_coda(d)
    pg = passi.get("pagina") or {}
    return str((passi.get("controllato") or {}).get("fine") or pg.get("chiuso") and pg.get("quando") or "")


def controllo_che_aspetta(d: "Doc") -> bool:
    """Se la coda ha portato il documento al controllo in chat, e il controllo non e' finito: go.py lo segna nel passo
    «pagina» con «chat», e non lo chiude finche' go.py controllato non porta le risposte nel registro. Uno stato di una
    coda di prima, con il file di una pagina del controllo, vale lo stesso: il controllo si fa in chat, dallo stesso file
    del controllo."""
    pg = passi_della_coda(d).get("pagina") or {}
    return bool(pg.get("chat") or pg.get("file")) and not pg.get("chiuso")


def leggi_libere(d: "Doc") -> tuple[dict | None, str]:
    """Il registro delle correzioni libere com'e' sul disco, o (None, perche' non si legge). Un registro che non c'e'
    e' vuoto."""
    f = correzioni_libere_del(d)
    try:
        dati = json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {"correzioni": []}
        assert isinstance(dati, dict) and isinstance(dati.get("correzioni"), list)
        assert isinstance(dati.get("ritirate", []), list)
    except (OSError, ValueError, AssertionError):
        return None, f"{f.name} non si legge"
    return dati, ""


def ritirate_del(dati: dict) -> set:
    """Gli id delle correzioni libere ritirate: le righe di «ritirate», come le legge pdf2md.libere_ritirate."""
    return {r.get("id") for r in dati.get("ritirate") or [] if isinstance(r, dict)}


def anteprima_ritiro(d: "Doc", cid: str, chi: str, ragione: str) -> dict:
    """Il ritiro di una correzione libera registrata, prima di scriverlo: una libera che pdf2md non applica, perche' il
    prima non c'e' o c'e' piu' volte, terrebbe il documento non verificato per sempre, anche con il testo corretto. Il
    ritiro non cancella la correzione: il registro si scrive solo in aggiunta, e il ritiro e' una riga di «ritirate», a
    nome della persona. Rende il messaggio e l'impronta con cui la persona conferma; o l'errore."""
    dati, perche = leggi_libere(d)
    if dati is None:
        return {"errore": perche}
    c = next((x for x in dati["correzioni"] if isinstance(x, dict) and x.get("id") == cid), None)
    if c is None:
        return {"errore": f"nel registro {correzioni_libere_del(d).name} non c'e' la correzione libera {cid}"}
    if cid in ritirate_del(dati):
        return {"errore": f"la correzione libera {cid} e' gia' ritirata"}
    esito = {}
    with contextlib.suppress(OSError, ValueError, AttributeError):
        esito = json.loads((d.raw / f"{FILE_LIBERE}-esito{d.suf}.json").read_text(encoding="utf-8-sig"))
    non = next((x for x in esito.get("non_applicate") or [] if isinstance(x, dict) and x.get("id") == cid), None)
    nel_testo = ("nel .md c'e': il ritiro la toglie al prossimo giro di pdf2md.py"
                 if cid in (esito.get("applicate") or []) else
                 f"non e' entrata nel .md ({non.get('motivo') or 'ragione non detta'})" if non else
                 "non e' ancora entrata nel .md")
    impronta = hashlib.sha256("\n".join(["ritiro", d.suf, cid, c.get("prima") or "", c.get("dopo") or "", chi,
                                         ragione]).encode("utf-8")).hexdigest()[:12]
    messaggio = (f"La correzione libera {cid}, registrata a nome di {c.get('chi') or '?'} il {c.get('quando') or '?'} "
                 f"({dove_a_parole(c)}): il prima «{c.get('prima') or ''}», il dopo «{c.get('dopo') or ''}»; "
                 f"{nel_testo}.\nSi ritira a nome di {chi}: resta scritta nel registro, e pdf2md.py non la applica piu'."
                 f" Per correggere quel punto la sessione corregge la copia del .md con riscrivi.py, e ti mostra il testo."
                 + (f"\nLa ragione: {ragione}" if ragione else "")
                 + "\n\nRispondi «sì» per ritirarla, oppure dimmi a parole che cosa non va.")
    return {"codice": cid, "chi": chi, "ragione": ragione, "impronta": impronta, "messaggio": messaggio}


def quando_entra(d: "Doc", che_cosa: str) -> str:
    """Come entra nel .md cio' che si e' appena registrato, detto per il punto della coda in cui il documento sta: a
    controllo finito, con go.py controllato, se il controllo in chat aspetta la persona, e go.py avanti non lo tocca;
    con il lancio di go.py avanti, che rigenera il testo prima di preparare il controllo e anche a documento chiuso; per
    un documento che aspetta i giudici o la rilettura, quando la coda lo porta al controllo; per un documento che la coda
    non ha preso, quando vi entra, con il lancio di go.py avanti --solo."""
    if not nella_coda(d):
        return (f"{che_cosa} solo quando il documento entra nella coda di go.py: non vi e' (manca _raw/go.json), e "
                f"go.py avanti da solo non lo porta avanti. Lo mette nella coda, e poi rifa' la verifica, rigenera il "
                f"testo con verifica.py --aggiorna e scrive il certificato o prepara il controllo, e la consegna, il lancio in "
                f"background di: {comando_della_coda(d, solo=True)}")
    if controllo_che_aspetta(d):
        return (f"{che_cosa} a controllo finito: go.py controllato, che la sessione lancia quando il controllo in chat "
                f"finisce o la persona lo ferma, rilancia verifica.py --aggiorna; fino ad allora go.py avanti non la "
                f"porta dentro, e non c'e' niente da lanciare")
    passi = passi_della_coda(d)
    if "verifica" in passi and "pagina" not in passi:
        return (f"{che_cosa} quando la coda porta il documento al controllo della persona: go.py avanti rigenera il "
                f"testo e lo stato prima di prepararlo; se il documento aspetta i giudici o la rilettura, lo fa il lancio "
                f"che segue il loro lavoro. Lancia in background: {comando_della_coda(d)}")
    return (f"{che_cosa} al prossimo giro di verifica.py --aggiorna, che rigenera il testo con pdf2md.py e riscrive lo "
            f"stato; perche' accada, anche in un documento gia' chiuso, lancia in background: {comando_della_coda(d)}")


def correggi_controllo(d: "Doc", chi: str, codice: str | None, esito: str | None, ragione: str,
                       libera: str | None = None) -> int:
    """Il comando, primo tempo: l'anteprima, in JSON con il messaggio per la chat e gli argomenti della conferma.
    Niente si registra: l'anteprima resta nel file delle anteprime, per la sua impronta."""
    if libera is not None and not (codice or "").startswith("c:"):
        print(json.dumps({"errore": "--libera lega una voce del campione, --codice c:…, alla correzione libera che la "
                                    "sistema"}, ensure_ascii=False))
        return 1
    if codice:
        if libera is not None:
            if esito is not None:
                print(json.dumps({"errore": "--libera non vuole --esito: la voce resta un errore, sistemato dalla "
                                            "correzione libera"}, ensure_ascii=False))
                return 1
            a = anteprima_campione_libera(d, codice, chi, libera.strip())
        elif codice.startswith("libera-") and esito == "ritira":
            a = anteprima_ritiro(d, codice, chi, ragione)
        elif not codice.startswith("c:") or esito != "corretto":
            print(json.dumps({"errore": "con --codice la correzione vale per una voce del campione, c:…, con --esito "
                                        "corretto, o ritira una correzione libera, libera-…, con --esito ritira: le "
                                        "voci dei punti si correggono con rispondi"}, ensure_ascii=False))
            return 1
        else:
            a = anteprima_campione_ok(d, codice, chi, ragione)
    else:
        print(json.dumps({"errore": "serve --codice: una voce del campione, c:…, con --esito corretto o con --libera, o "
                                    "una correzione libera da ritirare, libera-…, con --esito ritira. Il testo del .md "
                                    "si corregge con riscrivi.py"}, ensure_ascii=False))
        return 1
    if a.get("errore"):
        print(json.dumps(a, ensure_ascii=False))
        return 1
    tutte = _anteprime(d)
    tutte[a["impronta"]] = {k: v for k, v in a.items() if k in ("codice", "chi", "ragione", "libera")}
    anteprime_del(d).write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")
    a["conferma"] = comando_intero("controllo.py", "correggi", str(d.pdf), *(["--nome", d.nome] if d.nome else []),
                                   "--chi", chi, "--conferma", a["impronta"])
    print(json.dumps(a, ensure_ascii=False, indent=1))
    return 0


def conferma_campione_libera(d: "Doc", a: dict, chi: str, impronta: str, oggi: str) -> int:
    """Il secondo tempo del legame: si rifa' l'anteprima sul campione e sul registro delle libere di adesso e, se e' la
    stessa, si scrive la correzione nella colonna «correzione» della voce, che resta un errore."""
    b = anteprima_campione_libera(d, a["codice"], chi, a["libera"])
    if b.get("errore") or b["impronta"] != impronta:
        print(f"CONTROLLO - {a['codice']}: " + (b.get("errore") or "la voce del campione o la correzione libera e' "
              "cambiata dopo l'anteprima: si rifa' l'anteprima") + ". Niente scritto")
        return 1
    campi, righe = leggi_csv(d.f("campione"))
    campi = campi + [c for c in ("correzione", "legata_da", "legata_il") if c not in campi]
    for r in righe:
        if r.get("id") == a["codice"][2:]:
            # il commento resta com'e': e' la risposta della persona, che la verifica rilegge come testo suo. Chi ha
            # fatto il legame, e quando, stanno nelle colonne loro: il legame cambia i conti del campione
            r.update(correzione=a["libera"], legata_da=chi, legata_il=oggi)
    scrivi_csv(d.f("campione"), campi, righe)
    consuma_anteprima(d, impronta)
    print(f"CONTROLLO - {a['codice']}: la voce del campione resta un errore, sistemato da {a['libera']}, a nome di "
          f"{chi}: conta fra gli errori corretti quando la correzione e' nel .md; il legame "
          + quando_entra(d, "conta nello stato della verifica"))
    return 0


def conferma_correzione(d: "Doc", chi: str, impronta: str) -> int:
    """Il comando, secondo tempo: il «sì» della persona all'anteprima con questa impronta. Si rifa' l'anteprima sul
    campione o sul registro delle libere di adesso: se non e' piu' la stessa, niente si scrive e si rifa' l'anteprima."""
    a = _anteprime(d).get(impronta)
    if not a or not str(a.get("codice", "")).startswith(("c:", "libera-")):
        print(f"CONTROLLO - nessuna anteprima di correzione con l'impronta {impronta}: si rifa' con controllo.py "
              f"correggi. Niente scritto")
        return 1
    if a.get("chi") != chi:
        print(f"CONTROLLO - l'anteprima {impronta} e' stata mostrata a nome di {a.get('chi')}, non di {chi}. Niente "
              f"scritto")
        return 1
    oggi = datetime.date.today().isoformat()
    if a["codice"].startswith("libera-"):
        return conferma_ritiro(d, a, chi, impronta, oggi)
    if a.get("libera"):
        return conferma_campione_libera(d, a, chi, impronta, oggi)
    b = anteprima_campione_ok(d, a["codice"], chi, a.get("ragione") or "")
    if b.get("errore") or b["impronta"] != impronta:
        print(f"CONTROLLO - {a['codice']}: " + (b.get("errore") or "la voce del campione e' cambiata dopo "
              "l'anteprima: si rifa' l'anteprima") + ". Niente scritto")
        return 1
    campi, righe = leggi_csv(d.f("campione"))
    for r in righe:
        if r.get("id") == a["codice"][2:]:
            # chi aveva registrato l'errore, e quando, restano nel commento: il campione misura il tasso
            # d'errore, e la provenienza del giudizio di prima non si perde
            commento = (f"ok di {chi} il {oggi} al posto di «{b['esito_di_prima']}» di "
                        f"{b['chi_di_prima'] or '?'} del {b['quando_di_prima'] or '?'}")
            if b["ragione"]:
                commento += f": {b['ragione']}"
            if b["commento_di_prima"]:
                commento += f"; risposta di prima: {b['commento_di_prima']}"
            r.update(esito="ok", chi=chi, quando=oggi, commento=commento)
    scrivi_csv(d.f("campione"), campi, righe)
    consuma_anteprima(d, impronta)
    print(f"CONTROLLO - {a['codice']}: la risposta del campione e' ora «ok», a nome di {chi}; "
          + quando_entra(d, "conta nello stato della verifica"))
    return 0


def conferma_ritiro(d: "Doc", a: dict, chi: str, impronta: str, oggi: str) -> int:
    """Il secondo tempo del ritiro di una correzione libera: si rifa' l'anteprima sul registro di adesso e, se e' la
    stessa, si aggiunge la riga di «ritirate», senza togliere la correzione."""
    b = anteprima_ritiro(d, a["codice"], chi, a.get("ragione") or "")
    if b.get("errore") or b["impronta"] != impronta:
        print(f"CONTROLLO - {a['codice']}: " + (b.get("errore") or "la correzione libera e' cambiata dopo "
              "l'anteprima: si rifa' l'anteprima") + ". Niente scritto")
        return 1
    dati, perche = leggi_libere(d)
    if dati is None:
        print(f"CONTROLLO - {perche}: niente scritto, perche' riscritto perderebbe le correzioni che porta")
        return 1
    f = correzioni_libere_del(d)
    riga = {"id": a["codice"], "chi": chi, "quando": oggi, "prova": PROVA_RITIRO}
    if b["ragione"]:
        riga["ragione"] = b["ragione"]
    dati.setdefault("ritirate", []).append(riga)
    try:
        tmp = persona.accanto(f, riguarda=True)
    except OSError as e:
        print(f"CONTROLLO - {riscrivi.non_si_scrive(e)}")
        return 1
    tmp.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    perche = sostituisci_con_attese(tmp, f)
    if perche:
        print(f"CONTROLLO - {perche}")
        return 1
    consuma_anteprima(d, impronta)
    print(f"CONTROLLO - correzione libera {a['codice']} ritirata a nome di {chi} in {f.name}: resta nel registro, e "
          f"pdf2md.py non la applica piu'; il ritiro " + quando_entra(d, "vale nel .md"))
    return 0


# i tipi di punto di una formula: una voce di questi tipi si chiede da sola, perche' la sua correzione si scrive in LaTeX
TIPI_DI_FORMULA = ("formula", "formula in linea", "formula senza testo nel PDF", "apice/pedice")
# quante voci facili in un messaggio
VOCI_PER_GRUPPO = 5


def disegno_mancante(v: dict) -> bool:
    """Vero se il messaggio non sa disegnare la voce: il tratto del .md, o la correzione proposta dal registro. Sono i
    due casi in cui messaggio scrive «il programma non sa disegnare» e chiede «salta»."""
    p = v.get("per_la_pagina") or {}
    md_mancante = (not v.get("da_disegnare") and not p.get("latex") and bool(p.get("md"))
                   and (bool(p.get("in_formula")) or "$" in p["md"] or v.get("tipo") in TIPI_DI_FORMULA))
    proposta_mancante = bool(not v.get("proposta_da_disegnare") and p.get("proposta") and not p.get("latex_proposta"))
    return md_mancante or proposta_mancante


def stesso_errore(v: dict) -> tuple | None:
    """Cio' che due voci hanno uguale quando mostrano lo stesso errore: il tipo del punto e la nota, che dice che cosa
    il PDF ha e il .md no. None per una voce che non e' un punto con la sua nota - una frase del campione, un
    carattere del PDF -: non ha un errore da avere in comune con un'altra, e si chiede da sola."""
    if not v["codice"].startswith("p:") or not (v.get("nota") or "").strip():
        return None
    # fra due lettere che il disegno confonde un «sì» non basta, e la ragione si chiede voce per voce; e di ogni disegno si
    # decide guardando quello
    if lettere_a_confronto(v["nota"]) or v.get("tipo") in PUNTI_DI_FIGURA:
        return None
    return v.get("tipo"), v["nota"].strip()


def voce_facile(v: dict) -> bool:
    """Una voce che si chiede in gruppo: un punto che non e' di una formula e la cui riga non porta una formula nel
    punto, o una frase del campione che non e' una formula. I caratteri del PDF e le formule si chiedono da soli. Una
    voce che il messaggio non sa disegnare si chiede da sola: «sì a tutte» chiuderebbe anche lei, e la persona non l'ha
    vista."""
    codice = v["codice"]
    if disegno_mancante(v):
        return False
    if codice.startswith("s:"):
        return False
    if codice.startswith("c:"):
        return v.get("tipo") != "formula"
    return v.get("tipo") not in TIPI_DI_FORMULA


# la marca che verifica.py scrive nella nota di un punto rimasto senza proposta perche' nella finestra c'e' un carattere
# che la tabella dei simboli non traduce: «carattere non tradotto dalla tabella dei simboli: font Symbol, U+0044, riga
# da decidere». E' la MARCA_SIMBOLI di verifica.py, con la stessa forma: prova_controllo.py le confronta
MARCA_SIMBOLI = "carattere non tradotto dalla tabella dei simboli: "
NON_TRADOTTO = re.compile(re.escape(MARCA_SIMBOLI) + r"font (.*?), U\+([0-9A-F]{4,6}), ([^;]*)")


def non_tradotti(nota: str) -> list[tuple[str, str, str]]:
    """I caratteri che la nota dice non tradotti dalla tabella dei simboli: (font, carattere, stato della riga)."""
    out = []
    for font, codice, stato in NON_TRADOTTO.findall(nota or ""):
        try:
            out.append((font, chr(int(codice, 16)), stato.strip()))
        except (ValueError, OverflowError):
            continue
    return out


def come_e_scritto(lettere: str, finestra: str) -> str:
    """Le lettere e le cifre di un tratto lungo come il PDF le scrive, con gli spazi e i segni: «Emailannaexampleorg» e' «E-mail:
    anna@example.org». La nota ne porta le sole lettere; il tratto si legge nella finestra del registro, se vi sta."""
    pulita = re.sub(r"[□\s]+", " ", finestra or "")
    posti = [i for i, x in enumerate(pulita) if x.isalnum()]
    k = "".join(pulita[i] for i in posti).find(lettere) if len(lettere) >= 6 else -1
    # la nota ne porta al piu' 60: un tratto di 60 puo' continuare
    continua = "…" if len(lettere) >= 60 else ""
    return (pulita[posti[k]:posti[k + len(lettere) - 1] + 1] if k >= 0 else lettere) + continua


def manca_nel_md(r: dict) -> bool:
    """Se il punto dice di un testo del PDF che nel .md non c'e' per niente: qui l'estratto del .md e' il suo contorno."""
    nota = r.get("nota") or ""
    pdf = "".join(re.findall(r"solo nel PDF: '([^']*)'", nota))
    return (len(pdf.strip()) >= 6 and not "".join(re.findall(r"solo nel \.md: '([^']*)'", nota)).strip()
            and NON_PRESENTE not in (r.get("md") or ""))


def tabella_a_parole(r: dict) -> str:
    """Il punto sul conto dei caratteri di una tabella intera, come la persona lo legge; vuoto per ogni altro. La nota porta i
    caratteri in ordine alfabetico, e scritti come un testo non si riconoscono."""
    m = re.match(r"(\d+) caratteri nel PDF$", r.get("pdf") or "") if r.get("tipo") == "tabella" else None
    if not m:
        return ""
    if m.group(1) == "0":
        return ("Nel testo del PDF questa tabella non c'è: sulla pagina è un'immagine o un disegno, e si confronta a occhio con "
                "quella del .md.")
    soli = [f"solo nel {dove} «{x}»" for dove, x in re.findall(r"solo nel (PDF|\.md): '([^']*)'", r.get("nota") or "") if x]
    return "I caratteri della tabella del .md e di quella del PDF non tornano. In ordine alfabetico, e non di posto: " + ", ".join(soli) + "."


def letture_a_parole(r: dict) -> str:
    """Che cosa le letture del programma dicono di un carattere del PDF, dalla tabella dei simboli: «102 volte «fi», 4 volte «f»»."""
    return ", ".join(f"{n} volte «{x}»" if n != "1" else f"una volta «{x}»" for x, n in re.findall(
        r"(\S+?)×(\d+)(?:, |$)", (r.get("letture_C") or "").strip() or (r.get("letture_B") or "").strip()))


# la nota di un carattere che le due letture mettono ad altezze diverse, e come la frase del messaggio lo dice
A_LIVELLO = {"apice": "ad apice", "pedice": "a pedice", "in linea": "in linea"}
LIVELLI_DIVERSI = re.compile(r"'([^']+)': nel PDF è (apice|pedice|in linea), nel \.md è (apice|pedice|in linea)")
# e quella di una parentesi che una formula ha altrove
PARENTESI_ALTROVE = re.compile(r"parentesi in un altro posto: (nel PDF «.*», nel \.md «.*»)")


def punto_a_parole(nota: str, finestra: str = "") -> str:
    """Il punto come la persona lo legge, dalla nota del registro: che cosa c'e' nel PDF e manca nel .md, e viceversa.
    Dove la nota porta un carattere che la tabella dei simboli non traduce, lo dice: li' il testo del PDF porta il
    codice del font, non il carattere stampato, e la persona guarda il disegno."""
    pdf = [come_e_scritto(c, finestra) for c in re.findall(r"solo nel PDF: '([^']*)'", nota or "") if c.strip()]
    md = [c for c in re.findall(r"solo nel \.md: '([^']*)'", nota or "") if c.strip()]
    if pdf and md:
        frase = f"Nel PDF c'è «{' '.join(pdf)}», nel .md «{' '.join(md)}»."
    elif pdf:
        frase = f"Nel PDF c'è «{' '.join(pdf)}», nel .md no."
    elif md:
        frase = f"Nel .md c'è «{' '.join(md)}», nel PDF no."
    elif livelli := LIVELLI_DIVERSI.findall(nota or ""):
        # il testo piatto di una cella o di una formula non mostra a che altezza sta un carattere: lo dice la frase, di ognuno
        frase = " ".join(f"Nel PDF «{come_e_scritto(x, finestra)}» è {A_LIVELLO[la]}, nel .md è {A_LIVELLO[lb]}." for x, la, lb in livelli)
    elif m := PARENTESI_ALTROVE.search(nota or ""):
        frase = f"Nella formula una parentesi sta in un altro posto: {m.group(1)}."
    else:
        return ""
    for font, c, stato in non_tradotti(nota):
        frase += (f" Nel testo del PDF c'è il codice «{c}» del font {font}, che la tabella dei simboli non traduce "
                  f"({stato}): non è il carattere stampato, e vale ciò che si vede nel ritaglio.")
    return frase


# le lettere che nel disegno di una formula si confondono, la latina in corsivo e la greca: non le decide l'occhio della
# persona, neppure con le lettere diritte e il loro nome accanto. Le decide il testo che il PDF porta scritto, lo strato di
# testo, dove ognuna ha il suo codice; il messaggio lo dice a parole, con il nome e il codice di ognuna, e mai con un
# disegno
CONFONDIBILI = {
    "v": "v latina", "ν": "nu greca",
    "u": "u latina", "υ": "ypsilon greca",
    "w": "w latina", "ω": "omega greca",
    "p": "p latina", "ρ": "rho greca",
    "x": "x latina", "χ": "chi greca",
    "k": "k latina", "κ": "kappa greca",
    "o": "o latina", "ο": "omicron greca",
    "n": "n latina", "η": "eta greca",
    "a": "a latina", "α": "alfa greca",
    "y": "y latina", "γ": "gamma greca",
    "t": "t latina", "τ": "tau greca",
    "e": "e latina", "ε": "epsilon greca",
}
# le coppie che il disegno confonde: una latina e la sua greca, in quest'ordine nel dizionario qui sopra; per ognuna
# delle due lettere, l'altra
CONTROPARTE = {}
for _k in range(0, len(CONFONDIBILI), 2):
    _a, _b = list(CONFONDIBILI)[_k:_k + 2]
    CONTROPARTE[_a], CONTROPARTE[_b] = _b, _a


def lettere_a_confronto(nota: str) -> list[str]:
    """Se il punto sta fra lettere che il disegno confonde, le righe che dicono a parole che cosa porta il testo del PDF
    e che cosa il .md, con il nome e il codice di ogni lettera, e la domanda; altrimenti nessuna riga."""
    if non_tradotti(nota):
        # il testo del PDF porta il codice di un carattere che la tabella dei simboli non traduce: li' non decide
        return []
    pdf = "".join(re.findall(r"solo nel PDF: '([^']*)'", nota or ""))
    md = "".join(re.findall(r"solo nel \.md: '([^']*)'", nota or ""))
    # a ogni lettera del PDF risponde, nel .md, la sua controparte, contate senza l'ordine - la nota di una formula
    # le scrive ordinate per codice -: due lettere latine diverse («a» e «o») non sono lettere che il disegno confonde
    if (not pdf or len(pdf) != len(md) or not all(c in CONTROPARTE for c in pdf)
            or collections.Counter(CONTROPARTE[c] for c in pdf) != collections.Counter(md)):
        return []

    def nomi(t):
        return ", ".join(f"{CONFONDIBILI[c]} (U+{ord(c):04X})" for c in t)
    return ["Attenzione: qui il disegno confonde due lettere, e non serve guardarlo. Il testo che il PDF "
            f"porta scritto ha qui: {nomi(pdf)}. Il .md ha: {nomi(md)}.", "",
            "Se non hai una ragione per tenere il .md - il significato della formula, la stessa grandezza scritta "
            "altrove -, rispondi che vale il PDF; se il .md è giusto, rispondi «sì» e il perché, per esempio «sì, è la "
            "velocità»: un «sì» da solo non basta.", ""]


def lettere_della_voce(d: "Doc", codice: str) -> bool:
    """Vero se la voce e' un punto fra lettere che il disegno confonde, senza una proposta: «è corretto», li', tiene il .md
    contro la lettera che il testo del PDF porta, e vuole la ragione, da qualunque via arrivi - la chat o il
    comando rispondi."""
    if not codice.startswith("p:"):
        return False
    r = next((x for x in registro_del(d.f("registro")).righe if x.get("id") == codice[2:]), None)
    # con una proposta «corretto» la approva, e la lettera che entra e' quella del testo del PDF: nessuna ragione
    return bool(r and not ((r.get("prima") or "").strip() and (r.get("dopo") or "").strip())
                and lettere_a_confronto(r.get("nota") or ""))


SENZA_RAGIONE = ("fra lettere che il disegno confonde «è corretto» tiene il .md contro la lettera che il testo del PDF "
                 "porta, e vuole la ragione")


def messaggi_del(d: "Doc") -> Path:
    """La traccia dei messaggi che il programma ha scritto per la chat, uno per riga: domani un controllo li confronta
    con cio' che la chat ha mostrato. Fra i messaggi stanno le righe delle risposte che il programma ha letto,
    «risposta_a» con l'impronta del messaggio e le parole della persona: una riga cosi' non e' un messaggio, e dice
    che a quel messaggio si e' gia' risposto."""
    return d.raw / f"messaggi{d.suf}.jsonl"


def traccia_dei_messaggi(d: "Doc") -> list[dict]:
    """Le righe della traccia, nell'ordine; una che non si legge si salta."""
    out = []
    for riga in messaggi_del(d).read_text(encoding="utf-8").splitlines() if messaggi_del(d).exists() else ():
        with contextlib.suppress(ValueError):
            out.append(json.loads(riga))
    return out


def segna_la_risposta(d: "Doc", impronta: str | None, testo: str, registrate: list[str], chi: str | None, simboli: dict[str, str] | None = None) -> None:
    """La risposta letta, con le parole della persona com'erano, il suo nome e le voci che ha registrato, che riscrivi.py annulla sa cosi' riaprire: a
    quel messaggio non si risponde piu'. I simboli che ne sono usciti li dice alla persona il messaggio dopo. Senza impronta e' una voce che la
    sessione registra per lei, con il comando rispondi."""
    with open(messaggi_del(d), "a", encoding="utf-8") as h:
        h.write(json.dumps({**({"risposta_a": impronta} if impronta else {}), "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                            "testo": testo, "registrate": registrate, **({"chi": chi} if chi else {}), **({"simboli": simboli} if simboli else {})},
                           ensure_ascii=False) + "\n")


def simboli_registrati(d: "Doc") -> str:
    """La frase con cui il messaggio dopo dice il simbolo che l'ultima risposta ha registrato: la persona vede che cosa vale, e
    puo' correggerlo subito. Niente se l'ultima risposta non ne porta."""
    ultima = next((x for x in reversed(traccia_dei_messaggi(d)) if x.get("risposta_a")), {})
    simboli = list((ultima.get("simboli") or {}).values())
    return ("" if not simboli else
            f"Registrato: il carattere segnato in rosso nel messaggio di prima è «{simboli[0]}». Se non è quello, dimmelo.")


# la domanda di ogni voce del controllo in chat: e' sempre sul .md, che la persona ha appena letto in un estratto, e il
# suo «sì» dice solo questo. Una domanda sulla voce, sulla nota o sulla correzione lascerebbe un «sì» senza un oggetto. La
# sola che non lo e' e' quella di un carattere del PDF che nel .md non si ritrova: del .md non si dice cio' che non si sa
DOMANDA_MD = "Il .md è corretto?"
DOMANDA_CORREZIONE = "Con la correzione il .md è corretto?"
DOMANDA_SIMBOLO = "Il carattere segnato in rosso è «{}»?"
# un testo che verifica.py dice tolto con una figura: cio' che nel .md non va e' un'etichetta
TESTO_TOLTO = "testo tolto con una figura"
DOMANDA_SENZA_ETICHETTA = ("Senza questo testo il .md è corretto? Un'etichetta che si legge nella figura nel .md non va; una "
                           "didascalia, un titolo o una frase della pagina sì.")
# i punti che verifica.py apre sulle figure: che cosa il messaggio dice di ognuno, e la domanda. Non parlano di un testo, e il
# ritaglio mostra il disegno nel suo posto della pagina, in una cornice rossa
PUNTI_DI_FIGURA = {
    "figura saltata dalla lettura": ("La lettura del PDF aveva saltato questo disegno, nella cornice rossa: il programma l'ha messo nel .md "
                                     "come figura.", "Con questa figura il .md è corretto? Un logo o un ornamento nel .md non vanno."),
    "didascalia senza figura": ("Questa didascalia, nella cornice rossa, nel .md non sta accanto a un'immagine con il suo nome.",
                                "Così il .md è corretto? Se nel PDF la figura c'è, nel .md manca, o non ha il suo nome, o la didascalia è finita altrove."),
    "scritta di una figura fuori dall'immagine": ("Una scritta di questa figura, o un pezzo, nella cornice rossa, nell'immagine del .md non c'è, o è tagliata.",
                                                  "Così il .md è corretto? Se è della figura, l'immagine va cambiata con quella intera."),
    "figura a pezzi": ("Questa figura, nella cornice rossa, nel .md resta divisa, un'immagine per pezzo: un'immagine sola prenderebbe "
                       "anche il testo della pagina.", "Così il .md è corretto?"),
    "due figure con lo stesso nome": ("Questa figura, nella cornice rossa, nel .md ha lo stesso nome di un'altra, e le didascalie con quel nome sono di meno.",
                                      "Così il .md è corretto? Se è un'altra figura deve prendere il suo nome; se è un pezzo dell'altra, le due immagini ne fanno una."),
    "testo in una didascalia": ("Una didascalia nel .md continua con questo testo, nella cornice rossa, che può essere del documento e non della figura.",
                                "Così il .md è corretto? Se è un testo del documento, esce dalla didascalia e torna nel suo paragrafo."),
    "testo fuori ordine": ("Questo testo, nella cornice rossa, nel .md continua un paragrafo, ma sulla pagina gli sta subito sopra un altro testo rimasto a metà.",
                           "Così il .md è corretto? Se la frase non torna, ogni pezzo va riunito a quello che sulla pagina continua."),
    "figura fuori posto": ("Questa figura, nella cornice rossa, nel .md non sta dove la pagina la mette: viene prima di ciò che le sta sopra, o divide un testo che le gira intorno.",
                           "Così il .md è corretto? Se no, la figura e la sua didascalia vanno dove la pagina le ha."),
    "pannello di un'altra figura": ("Questo pannello, nella cornice rossa, nel .md sta nell'immagine della figura che ha di fianco, ma sulla pagina può essere "
                                    "di quella che ha sotto.", "Così il .md è corretto? Se il pannello è della figura di sotto, le due immagini vanno cambiate."),
    "figura senza nome": ("Questa figura, nella cornice rossa, nel .md non ha un nome, ma accanto ha un testo che può essere la sua didascalia.",
                          "Così il .md è corretto? Se quel testo è la sua didascalia, la figura deve prenderne il nome.")}
# e quello di un disegno che nessuna immagine del .md mostra, che non si chiede: lo guarda la sessione (da_scrivere)
DISEGNO_CHE_MANCA = "disegno che manca"
SULLE_FIGURE = {DISEGNO_CHE_MANCA, *PUNTI_DI_FIGURA}
# un testo fuori ordine lo dice la pagina, o la lettura che lo da' come il seguito di un altro: con queste parole nella nota del punto (verifica.testi_fuori_ordine)
SEGUITO_DI_UN_ALTRO = "un testo che la lettura del PDF dà come il seguito di un altro"
# o la frase, che nel .md non ha il suo inizio (verifica.pezzi_senza_inizio)
SENZA_INIZIO = "un testo che nel .md comincia a metà di una frase"


def che_cosa_ha(r: dict) -> str:
    """Che cosa il messaggio dice di un punto sulle figure."""
    if (r.get("nota") or "").startswith(SEGUITO_DI_UN_ALTRO):
        return "La lettura del PDF dà questo testo, nella cornice rossa, come il seguito di un altro, e il programma non è certo di quale."
    if (r.get("nota") or "").startswith(SENZA_INIZIO):
        return "Questo testo, nella cornice rossa, nel .md comincia a metà di una frase, e il suo inizio non gli sta prima: può stare altrove, unito a un altro testo."
    return PUNTI_DI_FIGURA[r["tipo"]][0]


def da_scrivere(v: dict) -> bool:
    """Se la voce e' di un testo o di un disegno che la pagina ha e il .md no, e nessuno ne propone gia' la correzione. Non si chiede alla persona: il
    suo «sì», dato per abitudine, lo lascerebbe fuori. Prima la sessione guarda la pagina, e lo scrive al suo posto o lo lascia fuori; e la persona
    approva l'uno o l'altro, detto con il suo nome (riscrivi.py). Un testo tolto con una figura si chiede: il messaggio dice perche' manca."""
    return (v["codice"].startswith("p:") and NON_PRESENTE in ((v.get("per_la_pagina") or {}).get("md") or "")
            and (v.get("tipo") == DISEGNO_CHE_MANCA or v.get("tipo") not in (TESTO_TOLTO, *PUNTI_DI_FIGURA)))


def passa_alla_sessione(d: "Doc", voci: list[dict], reg: dict, restano: int) -> int:
    """Al posto del messaggio, le voci di cio' che la sessione deve scrivere: che cosa la pagina ha li', con i ritagli, la copia da correggere e il
    comando che la mostra alla persona con quei codici. Da qui tornano dopo le altre, come le voci descritte: se la persona non decide, il
    controllo va avanti."""
    codici = [v["codice"] for v in voci]
    try:
        copia = riscrivi.apri(d)["copia"]
    except (ValueError, OSError) as e:
        print(json.dumps({"errore": riscrivi.non_si_scrive(e) if isinstance(e, OSError) else str(e)}, ensure_ascii=False))
        return 1
    descritte_del(d).write_text(json.dumps(sorted({*_descritte(d), *codici}), ensure_ascii=False), encoding="utf-8")
    mancano, ritagli = [], []
    for v in voci_da_chiedere(d, ritagli_di=set(codici)):
        if v["codice"] in codici:
            r, detto = reg[v["codice"][2:]], v["per_la_pagina"].get("avvisi")
            mancano.append({"codice": v["codice"], "pagina": r["pagina"], "nel_pdf": r["pdf"] if v["tipo"] == DISEGNO_CHE_MANCA else testo_che_manca(d, r),
                            **({"avvisi": detto} if detto else {})})
            ritagli += [v["ritaglio"]] if v["ritaglio"] and Path(v["ritaglio"]).is_file() else []
    mostra = comando_intero("riscrivi.py", "mostra", str(d.pdf), *(["--nome", d.nome] if d.nome else []), "--voci", ",".join(codici))
    print(json.dumps({"da_scrivere": mancano, "ritagli": ritagli, "copia": copia, "mostra": mostra, "restano": restano}, ensure_ascii=False, indent=1))
    return 0


def domanda_della_voce(v: dict, con_proposta: bool) -> str:
    """La domanda in fondo al messaggio di una voce sola: con una correzione mostrata e' sul .md che ne uscirebbe; di un
    testo tolto con una figura, sul .md senza quel testo; altrimenti sul .md com'e'."""
    if con_proposta:
        return DOMANDA_CORREZIONE
    if v.get("tipo") in PUNTI_DI_FIGURA:
        return PUNTI_DI_FIGURA[v["tipo"]][1]
    return DOMANDA_SENZA_ETICHETTA if v.get("tipo") == TESTO_TOLTO else DOMANDA_MD


def messaggio_controllo(d: "Doc") -> int:
    """Il prossimo messaggio del controllo in chat, scritto per intero dal programma: la sessione manda i ritagli che
    nomina e incolla il testo com'e'. Un gruppo di voci facili, fino a VOCI_PER_GRUPPO, o una voce sola che chiede una
    formula o un carattere del PDF. Cio' che la pagina ha e il .md no va prima alla sessione, tutto quello di una pagina
    insieme (da_scrivere). Ogni messaggio ha un'impronta, che risposta usa per sapere a quali voci la persona
    ha risposto. Le correzioni proposte, della parte D, vengono dopo i punti aperti, una per messaggio, con il prima e la
    correzione disegnati: il «sì» della persona la approva. Dal primo messaggio il .md e' la fonte, e nessun programma lo
    rigenera piu' dalla lettura (riscrivi.py)."""
    try:
        riscrivi.segna_fonte(d.raw, d.suf, d.md)
    except (ValueError, OSError) as e:
        print(json.dumps({"errore": riscrivi.non_si_scrive(e) if isinstance(e, OSError) else str(e)}, ensure_ascii=False))
        return 1
    registrato = simboli_registrati(d)

    def della_rilettura(anche_saltate: bool = False) -> dict | None:
        if not riletto_dall_assistente(d):
            return None
        import rilettura
        m = rilettura.messaggio(d, anche_saltate=anche_saltate)
        return dict(m, messaggio=f"{registrato}\n\n{m['messaggio']}") if m and registrato else m
    # prima le correzioni che l'assistente ha gia' scritto rileggendo il testo sulle pagine (rilettura.py)
    m = della_rilettura()
    if m:
        print(json.dumps(m, ensure_ascii=False, indent=1))
        return 0
    # i ritagli si disegnano dopo, per le sole voci del messaggio: quale sia il messaggio non dipende da loro
    voci = voci_da_chiedere(d, ritagli_di=set())
    voci_d = voci_della_parte_d(d)
    if voci_d is None:
        # le correzioni da confermare ci sono e non si leggono: il controllo non e' finito, e non si dice finito
        print(json.dumps({"errore": "le correzioni da confermare non si leggono, e il controllo non e' finito: va detto "
                                    "alla persona, e il file del controllo, con le risposte gia' date, resta com'e'"},
                         ensure_ascii=False))
        return 1
    dopo_a = next((k for k, v in enumerate(voci) if not v["codice"].startswith("p:")), len(voci))
    voci[dopo_a:dopo_a] = voci_d
    if not voci:
        # restano le sole correzioni che la persona ha saltato: tornano adesso
        m = della_rilettura(anche_saltate=True)
        fatto = " ".join(x for x in (registrato, "Ogni voce ha una risposta: il controllo è finito.") if x)
        print(json.dumps(m or {"messaggio": None, "fatto": fatto}, ensure_ascii=False, indent=1 if m else None))
        return 0
    # le voci saltate vengono dopo le altre; quando restano solo loro, tornano, e il file si svuota
    saltate = set(_saltate(d))
    # le voci descritte che hanno ancora una risposta da avere: vengono dopo le altre, e mai in un gruppo
    descritte = set(_descritte(d)) & {v["codice"] for v in voci}
    da_fare = [v for v in voci if v["codice"] not in saltate and v["codice"] not in descritte]
    if not da_fare:
        da_fare = [v for v in voci if v["codice"] in descritte and v["codice"] not in saltate]
    if not da_fare:
        saltate_del(d).unlink(missing_ok=True)
        da_fare = voci
    # un gruppo mostra lo stesso errore in piu' posti - lo stesso tipo di punto e la stessa nota, alla lettera -,
    # anche in posti lontani del testo: e' il solo caso in cui «sì a tutte» e' una risposta a una domanda sola. Voci
    # con errori diversi chiedono cose diverse, e si chiedono una per volta
    reg = {x["id"]: x for x in registro_del(d.f("registro")).righe}
    if da_scrivere(da_fare[0]):
        qui = reg[da_fare[0]["codice"][2:]]["pagina"]
        return passa_alla_sessione(d, [v for v in da_fare if da_scrivere(v) and reg[v["codice"][2:]]["pagina"] == qui], reg, len(voci))

    def con_la_proposta(v: dict) -> bool:
        """Se il messaggio mostrera' per la voce una correzione proposta: del registro, o costruita dalla nota."""
        if v.get("proposta_da_disegnare") or (v.get("per_la_pagina") or {}).get("proposta"):
            return True
        r = reg.get(v["codice"][2:]) if v["codice"].startswith("p:") else None
        t = proposta_dalla_nota(d, r) if r is not None else None
        a = anteprima_di(d, v["codice"], t) if t else None
        return bool(a and a.get("entra") and a.get("si_vede") and a.get("dopo_da_disegnare"))

    # e con la stessa domanda: con una correzione proposta il «sì» la approva, senza dice che il .md e' giusto. Due
    # voci con la stessa nota, una con la proposta e una senza, in un gruppo solo farebbero dire allo stesso «sì» due
    # cose opposte dello stesso errore
    gruppo = [da_fare[0]]
    errore = stesso_errore(da_fare[0])

    def giudizio(v: dict) -> dict:
        """Che cosa dice della voce l'assistente, che ha guardato la pagina: niente fra lettere che il disegno confonde, dove lui ha
        il solo disegno e il messaggio dice di non guardarlo."""
        return {} if lettere_a_confronto(v.get("nota") or "") else v.get("giudizio") or {}

    def detta_giusta(v: dict) -> bool:
        return giudizio(v).get("esito") == "giusto" and bool(v.get("da_disegnare")) and v["codice"] not in descritte
    if detta_giusta(da_fare[0]):
        # punti che la verifica vede diversi e l'assistente, guardata la pagina, dice giusti: chiedono la stessa cosa, se la
        # persona e' d'accordo con lui, e la ragione di ognuno e' scritta
        gruppo += [v for v in da_fare[1:] if detta_giusta(v)][:VOCI_PER_GRUPPO - 1]
    elif errore and voce_facile(da_fare[0]) and da_fare[0]["codice"] not in descritte:
        proposta_0 = con_la_proposta(da_fare[0])
        for v in da_fare[1:]:
            if len(gruppo) == VOCI_PER_GRUPPO:
                break
            if (voce_facile(v) and stesso_errore(v) == errore and v["codice"] not in descritte
                    and con_la_proposta(v) == proposta_0):
                gruppo.append(v)
    da_disegnare_ora = {v["codice"] for v in gruppo if not v["codice"].startswith("r:")}
    if da_disegnare_ora:
        disegnate = {v["codice"]: v for v in voci_da_chiedere(d, ritagli_di=da_disegnare_ora)}
        gruppo = [disegnate.get(v["codice"], v) for v in gruppo]
    # a che punto e' il controllo: le voci del file, quelle della parte D escluse come in voci_da_chiedere, e quante
    # hanno gia' una risposta
    _, testo_file = leggi_testo(d.file)
    in_d = {f"p:{i}" for i in punti_della_revisione(d)}
    totale = sum(1 for b in blocchi_del_file(testo_file)
                 if codice_del_blocco(b) and codice_del_blocco(b) not in in_d) \
        + max(len(voci_d), voci_d_del_giro(testo_file))
    # la testata conta, e non numera: le voci di un gruppo possono stare in posti lontani, e i soli numeri che la
    # persona usa per rispondere sono quelli delle voci del messaggio
    totale = voci_all_inizio(d, totale)
    primo = totale - len(voci) + 1
    out = [registrato, ""] if registrato else []
    out += [(f"**Voce {primo} di {totale}**" if len(gruppo) == 1 else
            f"**{len(gruppo)} punti che l'assistente dice giusti; fatte {primo - 1} voci di {totale}**" if detta_giusta(gruppo[0]) else
            f"**{len(gruppo)} voci con lo stesso errore; fatte {primo - 1} di {totale}**"), ""]
    ritagli = []
    # le proposte costruite qui, voce per voce, con l'impronta della loro anteprima: il «sì» della persona le registra
    proposte: dict[str, str] = {}
    # le voci fra lettere che il disegno confonde, senza proposta: un «sì» nudo non le registra (risposta_controllo)
    lettere: list[str] = []
    # le voci che il messaggio non sa disegnare, il .md o la proposta: un «sì» non le registra (risposta_controllo),
    # perche' niente entra nel .md, e nessun .md si dice giusto, senza che la persona l'abbia visto
    non_disegnate: list[str] = []
    # le voci che mostrano una correzione proposta, dalla nota o dal registro: il «sì» la approva
    con_proposta: list[str] = []
    # quelle che nel registro ne hanno una e il messaggio non la mostra, perche' l'assistente dice giusto il .md: il «sì» dice
    # quello, e la proposta non entra (risposta_controllo)
    giuste: list[str] = []
    # il valore di un carattere del PDF che il messaggio non sa mostrare nel .md
    simbolo_da_solo = None
    for n, v in enumerate(gruppo, 1):
        p = v.get("per_la_pagina") or {}
        if v.get("ritaglio") and Path(v["ritaglio"]).is_file():
            ritagli.append(v["ritaglio"])
            ritaglio = f"ritaglio {len(ritagli)}"
        else:
            ritaglio = "ritaglio: non c'è, si guarda il PDF"
        testa = f"**{n}.** {v['voce']} · {p.get('posto') or v.get('posto') or ''} · {ritaglio}"
        out += [testa, ""]
        if v["codice"].startswith("r:"):
            # una correzione proposta: il .md e la correzione come la persona li legge, la formula intera disegnata, mai
            # il LaTeX scritto; il «sì» la approva
            for avviso in v.get("avvisi") or []:
                out += [avviso, ""]
            out += segni_che_si_confondono(d, reg.get(v["codice"].split(":")[1]))
            out += [v.get("etichetta_md") or "Il .md ora:", "",
                    f"$${v['latex']}$$" if v.get("latex") else f"«{v.get('md') or ''}»", "",
                    v.get("etichetta_proposta") or "Correzione proposta:", "",
                    f"$${v['latex_proposta']}$$" if v.get("latex_proposta") else f"«{v.get('proposta') or ''}»", ""]
            con_proposta.append(v["codice"])
            continue
        # cio' che la persona ha gia' detto di questo punto: senza, tornerebbe come una domanda nuova
        for avviso in p.get("avvisi") or []:
            out += [avviso, ""]
        r_reg = reg.get(v["codice"][2:]) if v["codice"].startswith("p:") else None
        g = giudizio(v)
        if detta_giusta(v):
            # niente proposta accanto: l'assistente dice che il .md e' giusto, e il «sì» dice quello
            if (r_reg or {}).get("prima") and r_reg.get("dopo"):
                giuste.append(v["codice"])
            v = {**v, "proposta_da_disegnare": None}
            r_reg = {**(r_reg or {}), "prima": "", "dopo": ""}
            p = {k: x for k, x in p.items() if k not in ("proposta", "latex_proposta")}
        punto = tabella_a_parole(r_reg or {}) or punto_a_parole(v.get("nota") or "", (r_reg or {}).get("pdf") or "") or (p.get("simbolo") or "").strip()
        if punto:
            out += [punto, "", *segni_che_si_confondono(d, r_reg)]
        # dove il registro non ha una proposta ma la nota dice il segno che manca e il posto e' uno solo, la proposta
        # la costruisce il programma, e la persona la vede subito, disegnata: il suo «sì» la registra
        dalla_nota = None
        if g:
            out += [("L'assistente ha guardato la pagina, e dice che il testo è giusto: " if g["esito"] == "giusto" else
                     "L'assistente ha guardato la pagina, e non è sicuro: ") + (g.get("perche") or "non dice perché"), ""]
        if r_reg is not None and not v.get("proposta_da_disegnare") and not detta_giusta(v):
            t_nuovo = proposta_dalla_nota(d, r_reg)
            a = anteprima_di(d, v["codice"], t_nuovo) if t_nuovo else None
            if a and a.get("entra") and a.get("si_vede") and a.get("dopo_da_disegnare"):
                salva_anteprima(d, a)
                proposte[v["codice"]] = a["impronta"]
                con_proposta.append(v["codice"])
                dalla_nota = a
        if dalla_nota:
            out += ["Il .md ora:", "", *_righe_disegnate(dalla_nota["prima_da_disegnare"]), "",
                    "Correzione proposta:", "", *_righe_disegnate(dalla_nota["dopo_da_disegnare"]), ""]
            continue
        if v["codice"].startswith("s:"):
            # un carattere del PDF: che cosa vale nel .md, o, se nessuna lettura lo dice, o il .md ne porta un altro, la sola
            # richiesta del simbolo. Li' un «sì» non direbbe quale simbolo sia, e non registra
            if p.get("porta"):
                out += [f"Il programma legge il carattere segnato in rosso come «{p['md']}», e il .md in quel punto porta "
                        f"«{p['porta']}»:", "", *_righe_disegnate(v["da_disegnare"]), ""]
                non_disegnate.append(v["codice"])
            elif v.get("da_disegnare"):
                out += ["Il .md ora:", "", *_righe_disegnate(v["da_disegnare"]), ""]
            elif p.get("md"):
                out += [f"Il programma legge il carattere segnato in rosso come «{p['md']}», e non sa mostrarti il punto del .md "
                        "che lo porta: con il tuo «sì» vale quello.", ""]
                simbolo_da_solo = p["md"]
            else:
                out += ["Il .md ora: non dice che carattere sia quello segnato in rosso, perché "
                        + (f"le letture del programma non concordano: {p['letture']}." if p.get("letture") else
                           "nessuna lettura lo ha riconosciuto."), ""]
                non_disegnate.append(v["codice"])
        elif (r_reg or {}).get("tipo") in ("numerazione", "rimando"):
            # il .md di questo punto non e' un estratto: sono i numeri che la nota nomina
            che = r_reg.get("md") or "?"
            suoi = caratteri_del_punto(d, r_reg) or {}
            # di una serie con il numero del capitolo davanti il registro porta il solo ultimo numero: il capitolo lo dice il segno
            capitolo = (suoi.get("numero") or suoi.get("vicino") or "").rpartition(".")[0]
            capitolo += "." if capitolo else ""
            serie = re.match(r"(\w+): (numeri mancanti|la serie non comincia da 1)", r_reg.get("nota") or "")
            out += [f"Nel .md non c'è ciò che il testo cita: {che}." if r_reg["tipo"] == "rimando" else
                    f"Nel .md non c'è, nella serie delle {serie.group(1)}: {che}." if serie and serie.group(2)[0] == "n" else
                    f"Nel .md la serie delle {serie.group(1)} comincia da {capitolo}{che}, e non da {capitolo}1." if serie else
                    f"Nel .md la numerazione, {r_reg.get('nota') or ''}: {che}.", ""]
            quale = frase_del_numero(suoi)
            out += [quale, ""] if quale else []
        elif (r_reg or {}).get("tipo") in PUNTI_DI_FIGURA:
            out += [che_cosa_ha(r_reg), ""]
        elif v["codice"].startswith("p:") and NON_PRESENTE in (p.get("md") or ""):
            out += [f"Nel .md non c'è questo testo del PDF, che il programma ha preso per un'etichetta di una figura: «{testo_che_manca(d, r_reg or {})}».", ""]
        elif v.get("da_disegnare"):
            out += ["Il .md ora, attorno al posto dove quel testo manca:" if r_reg and manca_nel_md(r_reg) else "Il .md ora:", "",
                    *_righe_disegnate(v["da_disegnare"]), ""]
        elif p.get("latex"):
            # una formula di cui il tratto non si ritrova: si disegna la formula del registro
            out += ["Il .md ora:", "", f"$${p['latex']}$$", ""]
        elif p.get("md") and not p.get("in_formula") and "$" not in p["md"] and v.get("tipo") not in TIPI_DI_FORMULA:
            out += [f"Il .md ora: «{riscrivi.come_sulla_pagina(p['md']) or p['md']}»", ""]
        elif p.get("md"):
            # mai una formula a parole o in LaTeX: la persona non la legge
            out += ["Il .md ora: il programma non sa disegnare questo tratto. Rispondi «salta»: la voce si riprende "
                    "dopo.", ""]
            non_disegnate.append(v["codice"])
        proposta_mostrata = False
        if v.get("proposta_da_disegnare"):
            out += ["Correzione proposta:", "", *_righe_disegnate(v["proposta_da_disegnare"]), ""]
            proposta_mostrata = True
        elif p.get("proposta") and p.get("latex_proposta"):
            out += ["Correzione proposta:", "", f"$${p['latex_proposta']}$$", ""]
            proposta_mostrata = True
        elif p.get("proposta"):
            out += ["C'è una correzione proposta, ma il programma non sa disegnarla. Rispondi «salta»: la voce si "
                    "riprende dopo.", ""]
            if v["codice"] not in non_disegnate:
                non_disegnate.append(v["codice"])
        if proposta_mostrata:
            con_proposta.append(v["codice"])
        # le lettere che il disegno confonde, dette a parole con il testo del PDF
        # (con una proposta il «sì» la approva, e il confronto chiederebbe un'altra cosa: non c'e')
        if not proposta_mostrata:
            confronto = lettere_a_confronto(v.get("nota") or "")
            out += confronto
            if confronto:
                lettere.append(v["codice"])
    if len(gruppo) > 1:
        # una voce che la risposta non nomina non vale «sì» (leggi_risposta): il messaggio lo dice prima della risposta
        domande = {domanda_della_voce(v, False) for v in gruppo}
        out.append(("Con le correzioni proposte il .md è corretto in tutte queste voci? " if con_proposta else
                    DOMANDA_SENZA_ETICHETTA.replace("questo testo", "questi testi") + " " if domande == {DOMANDA_SENZA_ETICHETTA} else
                    "Il .md è corretto in tutte queste voci? ")
                   + "Rispondi «sì a tutte», che le chiude tutte, oppure per numero, per esempio «1: sì 2: manca la virgola»: i "
                   "«sì» si registrano, quelle che non vanno le correggo e te le rimostro una per una, e quelle che non nomini te "
                   "le richiedo."
                   + (" Il «sì» approva le correzioni proposte, e dove non ce n'è dice che il .md è giusto."
                      if con_proposta else ""))
    elif non_disegnate and gruppo[0]["codice"].startswith("s:"):
        out.append("Che simbolo vedi? Scrivimelo, oppure rispondi «salta».")
    elif non_disegnate:
        # una voce che il messaggio non sa disegnare non prende un «sì»: il messaggio non lo chiede
        out.append("Rispondi «salta», oppure dimmi a parole che cosa non va.")
    elif simbolo_da_solo:
        out.append(DOMANDA_SIMBOLO.format(simbolo_da_solo)
                   + " Rispondi «sì», oppure scrivimi il simbolo che vedi, oppure «salta».")
    elif gruppo[0]["codice"].startswith("s:"):
        out.append(DOMANDA_MD + " Rispondi «sì», oppure scrivimi il simbolo che vedi, oppure «salta».")
    elif lettere:
        out.append(DOMANDA_MD + " Rispondi «sì» e il perché, oppure che vale il PDF, oppure «salta».")
    else:
        out.append(domanda_della_voce(gruppo[0], bool(con_proposta))
                   + " Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta».")
    testo = "\n".join(out)
    codici = [v["codice"] for v in gruppo]
    impronta = hashlib.sha256("\n".join(codici + [testo]).encode("utf-8")).hexdigest()[:12]
    with open(messaggi_del(d), "a", encoding="utf-8") as h:
        h.write(json.dumps({"impronta": impronta, "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                            "voci": codici, "ritagli": ritagli, "proposte": proposte, "lettere": lettere,
                            "non_disegnate": non_disegnate, "giuste": giuste, "messaggio": testo},
                           ensure_ascii=False) + "\n")
    print(json.dumps({"impronta": impronta, "voci": codici, "ritagli": ritagli, "messaggio": testo,
                      "restano": len(voci)}, ensure_ascii=False, indent=1))
    return 0


# la risposta della persona che lascia ogni voce del messaggio per dopo
SALTA = re.compile(r"^\s*salta\s*[.!]*\s*$", re.I)
# una risposta per numero: «1:sì 2:zero 3:sì», «1 sì, 2 no», «1-3 sì», «la 1 sì e la 2 no». In testa a ogni pezzo sta il numero
# della sua voce, un intervallo o un elenco, con un segno dopo o con niente. Non lo sono la cifra di un indice o di un
# esponente, quella di un numero con la virgola («1.62») e quella di un nome («2-propanolo»)
TESTA_DI_PEZZO = re.compile(
    r"(?<![\w^_{\\$+=<>−])(?<!\d[.,])(?:(?P<nome>la|le|il|l['’]|(?:la\s+)?voce|(?:le\s+)?voci|(?:il\s+)?punto|(?:i\s+)?punti)\s*)?"
    r"(?P<numeri>\d{1,2}\s*[-–]\s*\d{1,2}(?!\s*(?:,|e|ed|and|&|[-–])\s*\d)|\d{1,2}(?:\s*(?:,|e|ed|and|&)\s*\d{1,2})*)"
    r"[ªº°]?(?![\w^_}]|[.,]\d)\s*(?P<segno>[:)=]|\.|[-–](?=\s+[^\s\d]|(?:s[iì]|ok|no|salta)(?![^\W\d_])))?\s*", re.I)
# le parole con cui si risponde: dopo un numero senza segno dicono che il numero e' di una voce
RISPONDE = re.compile(r"(?:s[iì]'?|ok|okay|va(?:nno)? bene|(?:giust|corrett|esatt|sbagliat)[aoei]|no|non|salta)(?![^\W\d_])", re.I)
# le parole che vogliono qualcosa dopo di se': il numero che le segue e' loro, e non apre un pezzo («manca la virgola nella 2: ok
# il resto», «è 2: ok»). Una parola che puo' essere tutta la risposta, come «manca» o «in apice», non e' fra queste
VUOLE_ALTRO = set("la le lo il gli un una l' nel nella nelle nello nei al alla alle allo ai del della delle dello dei dal dalla "
                  "dalle sul sulla sulle con per di da in tra fra su come voce voci punto punti numero è sono vedo leggo scrivi "
                  "metti diventa".split())
# le parole con cui un pezzo parla di un'altra voce, con il suo numero («la 1 va vista») o senza («stesso errore della prima»,
# «sono sbagliate tutte e due»). «Il 2» e «manca 2» sono la cifra stampata, e non la voce
VOCE_NOMINATA = re.compile(
    r"(?<!\w)(?:(?:la|alla|nella|della|dalla|sulla|voc[ei]|punt[oi]|numer[oi])\s+|"
    r"(?:come|anche|tranne|salvo|eccetto)\s+(?:(?:l[ae]|il)\s+|l['’]\s*)?)"
    r"(\d{1,2}(?:\s*(?:,|e|ed|o|[-–])\s*\d{1,2})*)(?![\w^_}]|[.,]\d)", re.I)
ALTRE_VOCI = re.compile(
    r"\b(?:prim[aoe](?!\s+(?:d[ei]\b|d['’]|del|che\b))|second[ae]|terz[aoe]|quart[aoe]|quint[aoe]|ultim[aoe]|precedent[ei]|"
    r"successiv[aoe]|seguent[ei]|tutt[ei]|entramb[ei]|ambedue|nessuna|stess[aoe]|(?<!\bun )(?<!\bun['’])altr[aeio]|"
    r"(?:il|al|nel|del) resto|rimanent[ei]|(?:come|quell[aoe])\s+(?:di\s+)?(?:sopra|sotto)|"
    r"first|second|third|both|all|others?|same|above|rest)\b", re.I)
# accanto a un segno della pagina quelle parole dicono quale segno, «manca l'ultima virgola», «tutte le parentesi», e non un'altra voce
QUALE_SEGNO = re.compile(
    r"\b(?:(?:prim|second|terz|quart|quint|ultim|stess|altr)[aoei]|tutt[ei]\s+(?:le|gli|i)|first|second|third|last|same|other|all(?:\s+the)?)\s+"
    r"(?:(?:due|tre|quattro|two|three|\d)\s+)?(?:virgol[ae]|parentesi|letter[ae]|cifr[ae]|parol[ae]|apic[ei]|pedic[ei]|segn[oi]|simbol[oi]|caratter[ei]|"
    r"spazi[o]?|accent[oi]|trattin[oi]|virgolette|graff[ae]|quadr[ae]|barr[ae]|commas?|brackets?|parenthes[ie]s|letters?|digits?|words?|signs?|symbols?|"
    r"hyphens?|spaces?|superscripts?|subscripts?|quotes?)\b", re.I)


def parla_di_altre(parole: str) -> bool:
    """Se le parole dette di una voce parlano anche delle altre, senza il loro numero."""
    return bool(ALTRE_VOCI.search(QUALE_SEGNO.sub(" ", parole)))


def numeri_scritti(t: str) -> list[int]:
    """I numeri di un elenco o di un intervallo: «1-3» sono la 1, la 2 e la 3."""
    x = [int(k) for k in re.findall(r"\d+", t)]
    return list(range(x[0], x[1] + 1)) if re.fullmatch(r"\d+\s*[-–]\s*\d+", t) and x[0] < x[1] else x


def risposta_netta(parole: str) -> str:
    """«si'», «salta» o «no» se le parole di un pezzo dicono solo quello, altrimenti niente."""
    return ("si'" if e_ok(parole) else "salta" if SALTA.match(parole) else
            "no" if re.fullmatch(r"no[.!]*", parole, re.I) else "")


def pezzi_per_numero(testo: str, n: int) -> tuple[str, list[tuple[list[int], str, str]]]:
    """La risposta divisa per numero: cio' che sta prima del primo, e per ogni pezzo le sue voci, le sue parole e il segno che il
    numero ha dopo. Un numero, o un elenco, apre un pezzo in testa alla risposta o a una riga, dopo un segno che chiude o dopo una
    risposta netta: con un segno, o una parola che risponde («1 sì»), o senza («2 zero») se la persona scrive cosi' anche il primo.
    In mezzo alle altre parole un numero solo lo apre se e' scritto come i numeri di prima, e non e' della parola che ha davanti
    (VUOLE_ALTRO). Un numero fra parentesi, «(2)», e' quello di una formula, se il primo non e' scritto cosi'. In un messaggio di
    una voce sola il numero vuole il suo segno, o una risposta."""
    def senza_coda(parole: str) -> str:
        """Le parole senza cio' che le lega al pezzo dopo: «sì, ma la 2 no»."""
        parole = parole.strip(" /;,(#–-\t\n")
        return re.sub(r"[\s/;,–-]+(?:e|ed|ma|and|mentre|invece)$", "", parole, flags=re.I).strip(" /;,–-\t\n")
    teste, segni, tonde, fine, da = [], set(), False, 0, 0
    while m := TESTA_DI_PEZZO.search(testo, da):
        numeri, prima, segno = numeri_scritti(m["numeri"]), testo[fine:m.start()], m["segno"] or ""
        # se questo non apre un pezzo si riprende dal numero dopo, anche dello stesso elenco: «è nella riga 3, 4: ok»
        da = m.start("numeri") + len(re.match(r"\d+", m["numeri"]).group())
        fra_tonde = prima.endswith("(") and segno == ")"
        if not all(1 <= k <= n for k in numeri) or numeri != sorted(set(numeri)) or teste and fra_tonde and not tonde:
            continue
        apre = (not prima.strip(" (#*•–-\t\n") or bool(re.search(r"(?:[/;,.!?»)\n]|[^\d\s]\s+[-–])[ \t]*$", prima))
                or bool(teste and risposta_netta(senza_coda(prima))))
        dice = bool(segno or RISPONDE.match(testo, m.end()))
        # senza un segno, se la persona scrive cosi' anche il primo; «il 2» e' la cifra
        nudi = n > 1 and (segni == {""} or not teste) and not re.fullmatch(r"il|l['’]", m["nome"] or "", re.I)
        davanti = re.search(r"(?<![^\W_])([^\W\d_]+['’]?)\.?\s*$", prima)
        suo = bool(davanti and davanti.group(1).lower().replace("’", "'") in VUOLE_ALTRO or re.search(r"[=+×*<>−]\s*$", prima))
        if apre and (dice or nudi) or dice and len(numeri) == 1 and segno in segni and not m["nome"] and not suo:
            tonde = tonde or fra_tonde
            segni.add(segno)
            teste.append((numeri, m.start(), m.end(), segno))
            fine = da = m.end()
    pezzi, in_attesa = [], []
    for i, (numeri, _, inizio, segno) in enumerate(teste):
        parole = senza_coda(testo[inizio:teste[i + 1][1]]) if i + 1 < len(teste) else testo[inizio:].strip(" /;,\t\n")
        if i + 1 < len(teste) and re.fullmatch(r"e|ed|and|&", parole, re.I):
            in_attesa += numeri   # «1) e 2) sì»
            continue
        pezzi.append((in_attesa + numeri, parole, segno))
        in_attesa = []
    return testo[:teste[0][1]].strip(" /;,(#*•–-\t\n") if teste else testo, pezzi


def leggi_risposta(testo: str, n: int) -> dict[int, tuple[str, str]]:
    """Le parole della persona a un messaggio di n voci, voce per voce: («si'», …), («salta», …), («parole», le parole
    che la riguardano) o («richiedi», …), una voce di cui la risposta non dice niente, che si chiede di nuovo. «sì» e
    «sì a tutte» valgono per ogni voce, «salta» per nessuna. In una risposta per numero ogni numero vale per la sua voce, sulla
    stessa riga o a capo: di «1:sì 2:zero 3:sì» la 1 e la 3 sono «sì», e la 2 ha la parola «zero». Senza numeri le parole sono di
    ogni voce, e le traduce la sessione; in una frase sola che nomina una voce, «la 2 no, manca la virgola», quella voce ha le parole
    intere, e delle altre la persona non ha detto niente.
    Un «sì» che la persona non ha dato e' il danno piu' grave che la lettura puo' fare. Percio' una voce che la risposta non
    nomina non prende mai «sì», e nemmeno le altre lo prendono quando un pezzo parla anche di loro, con il loro numero («3: ok, ma
    anche la 1 va vista») o senza («2: no, stesso errore della prima»), quando una voce e' nominata due volte, e quando un pezzo e'
    vuoto: «1 2 3 sì» puo' dire tre «sì», o che alla 1 si legge «2». Una voce nominata nel pezzo di un'altra, o due volte, o con un
    pezzo vuoto, ha le parole intere della risposta; e cosi' una che ha il suo «sì», o che nessun numero nomina, dove le parole parlano
    anche delle altre voci: la sessione legge che cosa la persona ha detto. Con parole prima del primo numero la risposta non si
    divide: ogni voce che nomina ha le parole intere."""
    tutte = range(1, n + 1)
    if e_ok(testo):
        return {k: ("si'", "") for k in tutte}
    if SALTA.match(testo):
        return {k: ("salta", "") for k in tutte}
    esiti = {k: ("parole", testo) if parla_di_altre(testo) else ("richiedi", "") for k in tutte}

    def altre_in(parole: str) -> set[int]:
        return {k for x in VOCE_NOMINATA.findall(parole) for k in numeri_scritti(x) if k in esiti}
    prima, pezzi = pezzi_per_numero(testo, n)
    viste = collections.Counter(k for numeri, _, _ in pezzi for k in numeri)
    una_frase = len(pezzi) == 1 and not pezzi[0][2] and risposta_netta(pezzi[0][1]) not in ("si'", "salta")
    if prima or not pezzi or una_frase:
        nominate = altre_in(testo) | set(viste)
        return {k: ("parole", testo) if n == 1 or not nominate or k in nominate else e for k, e in esiti.items()}
    nominate = ({k for k, volte in viste.items() if volte > 1}
                | {k for numeri, parole, _ in pezzi for k in (altre_in(parole) if parole else numeri)})
    dubbio = bool(nominate) or any(parla_di_altre(parole) for _, parole, _ in pezzi)
    for numeri, parole, _ in pezzi:
        come = risposta_netta(parole)
        for k in numeri:
            esiti[k] = (("parole", testo) if dubbio and come == "si'" else (come, "") if come in ("si'", "salta") else
                        ("parole", parole))
    return {k: ("parole", testo) if k in nominate else e for k, e in esiti.items()}


def solo_il_simbolo(parole: str) -> str:
    """Il simbolo che la persona ha scritto da solo, un carattere, con o senza le virgolette o gli apici inversi: «δ». Niente se
    le parole sono di piu' («delta»), o se il carattere vale una decisione («s», «x») o una domanda."""
    t = unicodedata.normalize("NFC", parole).strip()
    if len(t) > 2 and t[0] + t[-1] in ("«»", "``", '""', "''", "“”", "‘’"):
        t = t[1:-1].strip()
    uno = sum(not unicodedata.combining(c) for c in t) == 1
    return t if uno and simbolo_scritto(t) and simbolo_valido_qui(t) else ""


def saltate_del(d: "Doc") -> Path:
    """Le voci che la persona ha saltato: messaggio le lascia per ultime, e le ripropone quando restano solo loro."""
    return d.raw / f"saltate{d.suf}.json"


def descritte_del(d: "Doc") -> Path:
    """Le voci di un gruppo che la persona ha descritto a parole, e di cui la sessione deve ancora registrare la
    correzione: messaggio le tiene fuori da ogni gruppo e le richiede una per volta, dopo le altre, perche' un «sì a
    tutte» non chiuda una voce a cui la persona ha detto di no."""
    return d.raw / f"descritte{d.suf}.json"


def _descritte(d: "Doc") -> list[str]:
    try:
        return list(json.loads(descritte_del(d).read_text(encoding="utf-8"))) if descritte_del(d).exists() else []
    except ValueError:
        return []


def _saltate(d: "Doc") -> list[str]:
    try:
        return list(json.loads(saltate_del(d).read_text(encoding="utf-8"))) if saltate_del(d).exists() else []
    except ValueError:
        return []


def risposta_controllo(d: "Doc", impronta: str, testo: str, chi: str | None = None) -> int:
    """Le parole della persona al messaggio con questa impronta, com'erano: un «sì» registra «È corretto» alla sua voce, a
    tutte o a quella che la risposta nomina con il suo numero; «salta» la lascia per dopo; il simbolo scritto da solo a un
    carattere del PDF e' la risposta, e si registra; il resto torna alla sessione, voce per voce, con le parole che la riguardano e
    il pezzo del .md da riscrivere, perche' corregga la copia del .md e la mostri con riscrivi.py. In un gruppo una voce di cui la
    risposta non dice niente si richiede. Un «sì» a una voce che il messaggio
    non ha saputo disegnare non si registra mai: vale «salta». Il messaggio deve essere l'ultimo
    che messaggio ha scritto, o uno che una risposta a lui ha scritto; un messaggio di prima si rifiuta, e cosi' un
    messaggio a cui una risposta ha gia' fatto scrivere la richiesta della ragione. Il «sì» a una
    correzione proposta, della parte D, entra subito nel registro a nome di chi, con revisione.py."""
    righe = traccia_dei_messaggi(d)
    m = next((x for x in reversed(righe) if x.get("impronta") == impronta), None)
    if m is None:
        print(json.dumps({"errore": f"nessun messaggio con l'impronta {impronta}"}, ensure_ascii=False))
        return 1
    # si risponde solo all'ultimo messaggio che messaggio ha scritto, e ai messaggi che le risposte a lui hanno scritto
    # (la richiesta della ragione): un messaggio di prima porta un gruppo di voci che la persona non ha piu' davanti, e le
    # sue parole registrerebbero voci a cui non rispondono
    ultimo = max((i for i, x in enumerate(righe) if x.get("impronta") and not x.get("da")), default=0)
    if not any(x.get("impronta") == impronta for x in righe[ultimo:]):
        print(json.dumps({"errore": f"il messaggio con l'impronta {impronta} non è l'ultimo: le parole della persona "
                                    f"vanno all'ultimo messaggio, impronta {righe[ultimo].get('impronta')}, o a un "
                                    "messaggio che la risposta a lui ha scritto. Niente registrato."},
                         ensure_ascii=False))
        return 1
    # a un messaggio si risponde una volta sola: una risposta gia' letta ha detto qualcosa di ogni sua voce - un «sì»,
    # un no con le parole, un «salta» -, e un «sì» dato dopo allo stesso messaggio registrerebbe anche le voci a cui la
    # persona ha detto di no. Cio' che la persona dice dopo va alla richiesta della ragione che la
    # risposta ha fatto scrivere, se c'e', e altrimenti al messaggio nuovo che messaggio scrive
    posto = max(i for i, x in enumerate(righe) if x.get("impronta") == impronta)
    seguiti = [x.get("impronta") for x in righe[posto + 1:] if x.get("da") == impronta]
    if seguiti or any(x.get("risposta_a") == impronta for x in righe[posto + 1:]):
        print(json.dumps({"errore": f"al messaggio con l'impronta {impronta} la persona ha già risposto"
                                    + (f", e la risposta ha scritto il messaggio con l'impronta {seguiti[-1]}: le sue "
                                       "parole di adesso vanno a quello" if seguiti else
                                       ": le sue parole di adesso vanno al messaggio che la risposta ha scritto, o a "
                                       "quello nuovo che messaggio scrive")
                                    + ". Niente registrato."}, ensure_ascii=False))
        return 1
    voci = m["voci"]
    chi_risponde = " ".join((chi or "").split())
    if m.get("rilettura"):
        if not chi_risponde:
            print(json.dumps({"errore": "serve --chi: il «sì» a una correzione entra subito nel testo a nome della persona. "
                                        "Niente registrato"}, ensure_ascii=False))
            return 1
        import rilettura
        # una correzione che cambia piu' posti li numera, e la persona risponde anche cosi': un «sì» a ogni numero e' il «sì» al
        # messaggio, e un «salta» lo stesso. La traccia tiene le sue parole com'erano
        posti = len(re.findall(r"^\*\*\d+\.\*\*", m.get("messaggio") or "", re.M)) or 1
        # a un messaggio che chiama un refuso cio' che la pagina stampa «sì, è un refuso» dice di sì proprio a quello, e di piu' refusi la persona risponde anche per numero
        senza = CHE_E_UN_REFUSO.sub("", testo) if m.get("refusi") else testo
        esiti = {e[0] for e in leggi_risposta(senza, m["refusi"] if m.get("solo_refusi") else posti).values()}
        detta = "sì" if esiti == {"si'"} else "salta" if esiti == {"salta"} else testo
        try:
            print(json.dumps(rilettura.risposta(d, m, detta, chi_risponde, testo), ensure_ascii=False, indent=1))
        except (ValueError, OSError) as e:
            print(json.dumps({"errore": f"{e}. Niente registrato"}, ensure_ascii=False))
            return 1
        return 0
    if any(c.startswith("r:") for c in voci) and not chi_risponde:
        # il «sì» a una correzione proposta entra subito nel registro, a nome della persona: senza il nome non si legge
        # niente, e il messaggio resta da rispondere
        print(json.dumps({"errore": "serve --chi: il «sì» a una correzione proposta entra subito nel registro a nome "
                                    "della persona. Niente registrato"}, ensure_ascii=False))
        return 1
    esiti = leggi_risposta(testo, len(voci))
    # in un gruppo un «sì» si registra se e' detto a tutte le voci, o a quella con il suo numero. Le voci di cui la persona dice altro,
    # anche un «sì» con qualcosa in piu' («ok, correggilo»), vanno alla sessione con le parole: ne compone il .md corretto e lo
    # rimostra, o chiede che cosa vogliono dire. Quelle di cui non ha detto niente si richiedono con il messaggio dopo. Nessun «sì»
    # nasce dalla lettura delle parole: letta male, una descrizione da' una correzione sbagliata che la persona vede, e non una
    # registrazione che non vede
    da_richiedere: list[str] = []
    reg = {r["id"]: r for r in registro_del(d.f("registro")).righe}
    registrate, saltate, alla_sessione, senza_ragione = [], [], [], []
    giuste = m.get("giuste") or []
    # i caratteri del PDF di cui la persona ha scritto il simbolo, da dire nel messaggio dopo
    simboli: dict[str, str] = {}
    for n, codice in enumerate(voci, 1):
        come, parole = esiti[n]
        if come == "richiedi":
            da_richiedere.append(codice)
            continue
        if come == "salta":
            saltate.append(codice)
            continue
        if come == "si'" and codice in (m.get("non_disegnate") or []):
            # il messaggio non ha disegnato la voce, il .md o la proposta: un «sì» non dice che la persona l'abbia vista,
            # e registrato metterebbe nel .md una correzione non vista, o direbbe giusto un .md non visto. Vale «salta»
            saltate.append(codice)
            continue
        if come == "si'" and codice in (m.get("lettere") or []):
            # fra due lettere che il disegno confonde il testo del PDF ne porta una e il .md l'altra: un «sì» nudo, o un
            # «sì a tutte», non dice perche' il .md sia giusto contro il testo del PDF, e non si registra
            senza_ragione.append(codice)
            continue
        simbolo = solo_il_simbolo(parole) if come == "parole" and codice.startswith("s:") else ""
        if simbolo:
            with contextlib.redirect_stdout(io.StringIO()):
                rc = rispondi_controllo(d, codice, "sbagliato", simbolo, False)
            if rc == 0:
                registrate.append(codice)
                simboli[codice] = simbolo
                continue
        if come == "si'" and codice.startswith("r:"):
            # la correzione proposta che la persona ha visto disegnata: il suo «sì» la approva, nel registro, a suo nome
            ok, detto = registra_parte_d(d, chi, codice, "corretto", "")
            if ok:
                registrate.append(codice)
                continue
            voce = {"codice": codice, "parole": testo, "perche": detto}
            alla_sessione.append(voce)
            continue
        if come == "si'":
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                if codice in (m.get("proposte") or {}):
                    # un «sì» a una correzione che il programma ha proposto la registra, dal testo dell'anteprima
                    t_prop, _ = testo_dell_anteprima(d, codice, m["proposte"][codice])
                    rc = rispondi_controllo(d, codice, "sbagliato", t_prop, False) if t_prop else 1
                else:
                    rc = rispondi_controllo(d, codice, "giusto" if codice in giuste else "corretto", None, False)
            if rc == 0:
                registrate.append(codice)
                continue
            parole = testo
        alla_sessione.append({"codice": codice, "parole": parole})
    if saltate:
        saltate_del(d).write_text(json.dumps(sorted(set(_saltate(d)) | set(saltate)), ensure_ascii=False),
                                  encoding="utf-8")
    # in un gruppo le voci che la persona ha descritto restano indietro, finche' la sessione non ne registra la
    # correzione: il messaggio dopo richiede le altre, e loro tornano una per volta (descritte_del)
    if len(voci) > 1 and alla_sessione:
        descritte_del(d).write_text(json.dumps(sorted(set(_descritte(d)) | {x["codice"] for x in alla_sessione}),
                                               ensure_ascii=False), encoding="utf-8")
    # la risposta letta resta nella traccia, con le parole della persona: a questo messaggio non si risponde piu'. Sta
    # prima del messaggio che la risposta fa scrivere: una richiesta della ragione ripetuta uguale ha la stessa impronta
    # di quella a cui si e' appena risposto, e scritta dopo questa riga e' un messaggio nuovo, a cui si risponde
    segna_la_risposta(d, impronta, testo, registrate, chi_risponde, simboli)
    ragione = None
    if senza_ragione:
        # un messaggio come gli altri: ha la sua impronta, a cui vanno le parole della persona, e le sue voci restano
        # fra le «lettere», cosi' che un altro «sì» nudo non le registri
        # le voci si numerano come in questo messaggio, a cui va la risposta, con il numero che avevano nel messaggio
        # di prima accanto
        numeri = {c: n for n, c in enumerate(voci, 1)}
        if len(senza_ragione) == 1:
            chi = f"Per questa voce (la {numeri[senza_ragione[0]]} del messaggio di prima)"
        else:
            chi = "Per le voci " + ", ".join(f"{k} (la {numeri[c]} del messaggio di prima)"
                                             for k, c in enumerate(senza_ragione, 1))
        t_r = (chi + " un «sì» non basta: il testo che il PDF porta scritto ha un'altra lettera. Rispondi «sì» e il "
               "perché il .md è giusto, oppure che vale il PDF" + (", voce per voce, con il numero di questo messaggio."
                                                                  if len(senza_ragione) > 1 else "."))
        imp_r = hashlib.sha256("\n".join(senza_ragione + [t_r]).encode("utf-8")).hexdigest()[:12]
        with open(messaggi_del(d), "a", encoding="utf-8") as h:
            h.write(json.dumps({"impronta": imp_r, "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                                "voci": senza_ragione, "ritagli": [], "proposte": {}, "lettere": senza_ragione,
                                "messaggio": t_r, "da": impronta}, ensure_ascii=False) + "\n")
        ragione = {"impronta": imp_r, "messaggio": t_r}
    # un «sì» che cambia il testo entra subito: la correzione approvata sta nel .md prima della voce dopo, e chi corregge
    # il paragrafo accanto la trova gia' li'. Se il giro non riesce la risposta resta scritta, ed entra a controllo finito
    entrate = [c for c in registrate if c.startswith("r:") or c in (m.get("proposte") or {})
               or c.startswith("p:") and c not in giuste and (reg.get(c[2:]) or {}).get("prima") and reg[c[2:]].get("dopo")]
    avvisi = []
    if entrate and chi_risponde:
        import rilettura
        paragrafi_prima = rilettura.paragrafi_di(d.md)
        avvisi = riscrivi.porta_le_risposte(d, chi_risponde) + riscrivi.rifai_verifica_e_controllo(d)
        rilettura.approvati(d.raw, d.suf, d.md, paragrafi_prima, chi_risponde)
    da_correggere = {}
    if alla_sessione and d.md.is_file():
        try:
            da_correggere = {"copia": riscrivi.apri(d)["copia"]}
        except (ValueError, OSError) as e:
            avvisi.append(str(e))
    # di ogni voce da correggere il pezzo, la riga e il testo che il PDF porta li', nel .md di adesso: un «sì» della stessa risposta
    # puo' averlo cambiato
    campione = {x["id"]: x for x in leggi_csv(d.f("campione"))[1]} if d.f("campione").exists() else {}
    for voce in alla_sessione:
        parte, _, chiave = voce["codice"].partition(":")
        if parte == "p" and chiave in reg:
            voce.update(pezzo=pezzo_del_punto(d, reg[chiave]), riga=(riga_del_md(d, reg[chiave]) or (None,))[0],
                        nel_pdf=reg[chiave].get("pdf") or "")
            # un «sì» con altre parole approva la correzione che il messaggio mostrava: la sessione deve sapere che c'era
            if voce["codice"] in (m.get("proposte") or {}) or reg[chiave].get("prima") and reg[chiave].get("dopo") and voce["codice"] not in giuste:
                voce["proposta"] = proposta_del_punto(d, reg[chiave])
        elif parte == "c" and chiave in campione:
            voce.update(pezzo=campione[chiave].get("nel_md") or "", riga=riga_del_campione(d, campione[chiave]))
    print(json.dumps({"registrate": registrate, "saltate": saltate, "alla_sessione": alla_sessione, **da_correggere,
                      "da_richiedere": da_richiedere, "senza_ragione": senza_ragione, "ragione": ragione, "avvisi": avvisi},
                     ensure_ascii=False, indent=1))
    return 0


def intorno_del_pezzo(riga: str, pezzo: str, largo: int = 40) -> dict | None:
    """Il testo della riga del .md prima e dopo il pezzo, fino a largo caratteri per lato e tagliato fra due parole, con
    «…» dove la riga continua: l'anteprima ci mette in mezzo il testo che la persona scrive, e le mostra che
    cosa entrera'. None se il pezzo non sta una volta sola nella riga, dove leggi non scrive la correzione da solo."""
    if not pezzo or riga.count(pezzo) != 1:
        return None
    k = riga.index(pezzo)
    prima, dopo = riga[:k], riga[k + len(pezzo):]
    if len(prima) > largo:
        taglio = prima[-largo:]
        prima = "…" + (taglio.split(" ", 1)[1] if " " in taglio[1:] else taglio)
    if len(dopo) > largo:
        taglio = dopo[:largo]
        dopo = (taglio.rsplit(" ", 1)[0] if " " in taglio[:-1] else taglio) + "…"
    return {"prima": prima, "dopo": dopo}


def parole_che_cambiano(a: str, b: str) -> tuple[str, str]:
    """Le parole di a che b non porta, e quelle di b che a non porta, ciascune nell'ordine e unite da uno spazio: la
    parola in dubbio, da nominare quando il ritaglio non la segna."""
    pa, pb = a.split(), b.split()
    return " ".join(w for w in pa if w not in pb), " ".join(w for w in pb if w not in pa)


def scatola_del_punto(d: "Doc", r: dict) -> tuple[float, float, float, float] | None:
    """La scatola del punto nel PDF, in frazioni della pagina, come la verifica la scrive accanto ai suoi ritagli
    (_zone.json: per <id>.png la pagina e la scatola); None se la verifica non l'ha scritta, o e' di un'altra pagina."""
    f = d.raw / f"verifica-ritagli{d.suf}" / "_zone.json"
    try:
        z = json.loads(f.read_text(encoding="utf-8")).get(f"{r['id']}.png")
        if isinstance(z, list) and len(z) == 5 and str(z[0]) == str(r.get("pagina")):
            return tuple(float(x) for x in z[1:])
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return None


# il file che la verifica scrive accanto ai ritagli con i caratteri di ogni punto: e' SEGNI_DEI_PUNTI di verifica.py, che
# qui non si importa perche' vuole pypdfium2 e MinerU
SEGNI_DEI_PUNTI = "_segni.json"


def segni_scritti(d: "Doc") -> dict[str, dict]:
    """Cio' che la verifica ha scritto del segno di ogni punto del registro, per il suo codice; vuoto se non c'e' o non si legge."""
    try:
        segni = json.loads((d.raw / f"verifica-ritagli{d.suf}" / SEGNI_DEI_PUNTI).read_text(encoding="utf-8"))
        return {k: s for k, s in segni.items() if isinstance(s, dict)}
    except (OSError, ValueError, AttributeError):
        return {}


def segno_scritto(d: "Doc", r: dict) -> dict | None:
    """Cio' che la verifica ha scritto del segno del punto, com'e'; None se non c'e' o non si legge."""
    return segni_scritti(d).get(r.get("id"))


def segni_che_si_confondono(d: "Doc", r: dict | None) -> list[str]:
    """Di un punto fra due segni che nel ritaglio e nel disegno sono uguali, le righe che dicono quale sia: che cosa il PDF ha scritto, quanto misura il
    segno, e come il documento lo scrive altrove. Le ha composte la verifica (sosia.py), che ha la pagina davanti."""
    detto = (segno_scritto(d, r) or {}).get("simili") if r else None
    return [detto, ""] if isinstance(detto, str) and detto else []


def caratteri_del_punto(d: "Doc", r: dict) -> dict | None:
    """I caratteri del PDF che la verifica ha trovato diversi nel punto, con il posto del confronto; None se la verifica
    non li ha scritti, o sono di un'altra pagina senza che lei dica che stanno altrove, come un numero che manca nel .md."""
    try:
        s = segno_scritto(d, r)
        s = dict(s, giallo=s.get("giallo") or [])
        if ((str(s["pagina"]) == str(r.get("pagina")) or s.get("altrove") is True) and (s["caratteri"] or s["posto"] or s["giallo"])
                and all(isinstance(n, int) and isinstance(c, str)
                        for n, c in s["caratteri"] + s["giallo"] + [s["posto"] or [0, ""]])):
            return s
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        pass
    return None


def cella_nel_md(d: "Doc", r: dict) -> tuple[int, str, int, int] | None:
    """La riga del .md, il suo testo e l'inizio e la fine della cella di tabella di cui parla il punto; None se la nota non
    parla di una cella, o se quella non si riconosce. La cella e' quella che ha le lettere e le cifre del punto: il registro la
    scrive senza i «$» del .md. Quale sia lo dice la verifica, che ha scritto la riga e la colonna del .md; dove non le ha
    scritte, o li' il .md e' cambiato, fra piu' uguali vale quella nella colonna della nota, se e' una sola: la riga della nota
    conta le righe della tabella letta, e il .md puo' averne di meno, con due righe d'intestazione unite, o di piu'."""
    m = re.search(r"cella riga \d+, colonna (\d+)", r.get("nota") or "")
    cerca = _alnum(r.get("md") or "")
    if r.get("tipo") != "tabella" or not m or not cerca:
        return None
    try:
        righe = d.md.read_text(encoding="utf-8").split("\n")
        n = int(r.get("riga") or 0) - 1
    except (OSError, ValueError):
        return None

    def celle(k: int) -> list[tuple[int, int]]:
        """L'inizio e la fine di ogni cella della riga k, che porta le lettere e le cifre del punto; (0, 0) per le altre."""
        bordi = [x.start() for x in re.finditer(r"(?<!\\)\|", righe[k])]
        dentro = [(a, b, righe[k][a + 1:b]) for a, b in zip(bordi, bordi[1:])]
        return [(a + 1 + len(x) - len(x.lstrip()), b - len(x) + len(x.rstrip())) if _alnum(x) == cerca else (0, 0)
                for a, b, x in dentro]
    y, x = (segno_scritto(d, r) or {}).get("cella_md") or (0, None)
    if x is not None and 0 < y <= len(righe) and x < len(celle(y - 1)) and celle(y - 1)[x] != (0, 0):
        return (y, righe[y - 1], *celle(y - 1)[x])
    uguali = []
    k = max(n, 0)
    while k < len(righe) and righe[k].lstrip().startswith("|"):
        uguali += [((k + 1, righe[k], *posto), colonna == int(m.group(1))) for colonna, posto in enumerate(celle(k), 1)
                   if posto != (0, 0)]
        k += 1
    scelte = [u for u, sua in uguali if sua] or [u for u, _ in uguali]
    return scelte[0] if len(scelte) == 1 else None


def formule_del_punto(d: "Doc", r: dict) -> list[str]:
    """Le formule a parte di cui parla il punto, intere, come il .md le porta dalla riga del registro in giu': il registro le
    scrive una dopo l'altra, e taglia a meta' una finestra lunga, che cosi' non si disegna. Vuoto se la finestra non
    comincia con «$$», o se li' il .md non porta le stesse lettere."""
    finestra = (r.get("md") or "").strip()
    if not finestra.startswith("$$"):
        return []
    try:
        testo = "\n".join(d.md.read_text(encoding="utf-8").split("\n")[max(0, int(r.get("riga") or 0) - 1):])
    except (OSError, ValueError):
        return []
    out, k = [], 0
    for _ in range((finestra.count("$$") + 1) // 2):
        m = re.compile(r"\s*\$\$(.*?)\$\$", re.S).match(testo, k)
        if not m:
            break
        out.append(" ".join(m.group(1).split()))
        k = m.end()
    return out if out and _alnum("".join(out)).startswith(_alnum(finestra)[:40]) else []


def righe_della_tabella(d: "Doc", r: dict) -> list[tuple[int, str]]:
    """Le righe della tabella del .md di cui parla il punto, con il loro numero e senza quella dei trattini: quelle che
    cominciano per «|» dalla riga del registro in giu'."""
    try:
        righe = d.md.read_text(encoding="utf-8").split("\n")
        n = int(r.get("riga") or 0) - 1
    except (OSError, ValueError):
        return []
    out = []
    while 0 <= n < len(righe) and righe[n].lstrip().startswith("|"):
        if not re.fullmatch(r"[\s|:-]+", righe[n]):
            out.append((n + 1, righe[n]))
        n += 1
    return out


def tabella_da_disegnare(d: "Doc", r: dict) -> tuple[int | None, list[str]]:
    """L'estratto del .md di un punto su una tabella che non parla di una cella: la riga di cui parla la nota, quella che la
    verifica ha scritto o la sola che ne porta le lettere e le cifre, perche' il registro la scrive senza gli spazi; per un
    punto sulla tabella intera - il conto dei caratteri, le colonne di una tabella ricostruita - e per una cella che nel .md non
    si sa quale sia, o per righe che la verifica non ha potuto confrontare, la tabella intera, perche' un conto o un inizio non
    dicono niente a chi la confronta con la pagina, e una riga scelta a caso dice il falso. (riga del .md, righe da disegnare); vuoto per ogni altro punto."""
    nota = r.get("nota") or ""
    if r.get("tipo") not in ("tabella", "tabella ricostruita") or cella_nel_md(d, r):
        return None, []
    righe = righe_della_tabella(d, r)
    if nota.startswith("riga ") and "cella riga" not in nota:
        sua = ((segno_scritto(d, r) or {}).get("cella_md") or [0])[0]
        cerca = _alnum(r.get("md") or "")
        uguali = [x for x in righe if cerca and _alnum(x[1]) == cerca]
        una = [x for x in uguali if x[0] == sua] or uguali
        righe = una if len(una) == 1 else righe
    return (righe[0][0] if righe else None), [y for _, x in righe for y in da_disegnare(tratto_leggibile(
        x, x, "", largo=len(x), anche_senza_formule=True, segno=(0, 0)))]


def carattere_nel_md(d: "Doc", segno: dict | None) -> tuple[int, str, int] | None:
    """La riga del .md che porta il carattere illeggibile del punto, il suo testo e la colonna del carattere, come la verifica
    li ha scritti; None se li' il .md non lo porta piu'."""
    try:
        n, k = segno["nel_md"]
        riga = d.md.read_text(encoding="utf-8").split("\n")[n - 1]
        return (n, riga, k) if n >= 1 and k >= 0 and riga[k] == "\ufffd" else None
    except (TypeError, KeyError, ValueError, IndexError, OSError):
        return None


NON_PRESENTE = "(non presente)"


def manca_un_testo(r: dict) -> bool:
    """Se il punto dice di un testo della pagina che nessun paragrafo del .md porta."""
    return NON_PRESENTE in (r.get("md") or "") and r.get("tipo") not in SULLE_FIGURE


def testo_nel_pdf(r: dict) -> str:
    """Il testo del PDF di un punto, come la persona lo legge: senza i segni con cui la verifica marca gli spazi."""
    return re.sub(r"[□\s]+", " ", r.get("pdf") or "").strip()


def testo_che_manca(d: "Doc", r: dict) -> str:
    """Il testo del PDF che il .md non porta. Il registro ne ha i primi 200 caratteri: se la verifica ne ha segnati di piu',
    il messaggio dice che continua."""
    testo, s = testo_nel_pdf(r), caratteri_del_punto(d, r)
    scritti = sum(1 for x in r.get("pdf") or "" if x != "□" and not x.isspace())
    # (il trattino a capo, U+0002, e gli altri segni che non si stampano nel registro sono spazi, e non si contano)
    segnati = sum(1 for _, x in s["giallo"] if x.isprintable() and not x.isspace()) if s else 0
    return testo + ("…" if segnati > scritti else "")


def mezza_pagina(d: "Doc", doc, r: dict) -> tuple[str | None, Path]:
    """Il ritaglio di un punto il cui testo il .md non porta: la meta' della pagina dove sta il punto, larga quanto la
    pagina. Un testo che manca e' spesso una testata, un piede o un numero di pagina, e lo si riconosce solo dal posto:
    un ritaglio stretto non lo mostra. La meta' e' quella della scatola del punto; senza scatola, la pagina intera. Il
    testo e' in giallo, dove la verifica ne ha scritto i caratteri e la pagina li porta ancora.
    Restituisce «sopra», «sotto» o «pagina», con « segnata» se il giallo c'e', e il file scritto."""
    import revisione as RV
    out = d.raw / f"verifica-ritagli{d.suf}" / f"{r['id']}-segno.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img = doc[int(r["pagina"]) - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size
    segnata = ""
    s = caratteri_del_punto(d, r)
    if s and s["giallo"]:
        from verifica import Pagina
        pg = Pagina(doc, int(r["pagina"]) - 1)
        if all(0 <= n < len(pg.originale) and pg.originale[n] == c for n, c in s["giallo"]):
            segna(img, scatole_per_riga(pg, [n for n, _ in s["giallo"]], W, H), [], RV.SCALA_RITAGLIO)
            segnata = " segnata"
    scatola = scatola_del_punto(d, r)
    if scatola is None:
        img.save(out)
        return "pagina" + segnata, out
    sopra = (scatola[1] + scatola[3]) / 2 < 0.5
    img.crop((0, 0, W, H // 2) if sopra else (0, H // 2, W, H)).save(out)
    return ("sopra" if sopra else "sotto") + segnata, out


def cornice_del_disegno(d: "Doc", doc, r: dict) -> tuple[str | None, Path]:
    """Il ritaglio di un punto su una figura: la pagina in tutta la sua larghezza, con un poco di cio' che sta sopra e sotto il
    disegno, che e' in una cornice rossa. Da solo, un disegno non dice dove si e'. None se la verifica non ha scritto dove sta."""
    import revisione as RV
    from PIL import ImageDraw
    out, scatola = d.raw / f"verifica-ritagli{d.suf}" / f"{r['id']}-segno.png", scatola_del_punto(d, r)
    if scatola is None:
        return None, out
    out.parent.mkdir(parents=True, exist_ok=True)
    img = doc[int(r["pagina"]) - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB")
    (W, H), (x0, y0, x1, y1), largo = img.size, scatola, 2 * RV.SCALA_RITAGLIO
    ImageDraw.Draw(img).rectangle([max(0, x0 * W - largo), max(0, y0 * H - largo), min(W - 1, x1 * W + largo), min(H - 1, y1 * H + largo)], outline=ROSSO, width=int(largo))
    img.crop((0, int(max(0, y0 - 0.15) * H), W, int(min(1, y1 + 0.15) * H))).save(out)
    return "cornice", out


def la_proposta_cambia_quelli(r: dict, segno: dict, pg=None) -> bool:
    """Se la correzione proposta aggiunge proprio i caratteri che la verifica ha trovato diversi, o, dove al PDF manca un
    segno, se ne toglie uno: allora il segno di quelli e' il segno della correzione. Una correzione che cambia altro - i giudici
    ne compongono - ha il suo posto, e si cerca. Fra due segni uguali, due virgole della stessa riga, lo dicono le lettere che la
    pagina pg porta prima e dopo quello segnato: devono essere quelle che la correzione ha attorno a cio' che aggiunge."""
    if r.get("tipo") == "carattere illeggibile":
        return True   # il codice del PDF non e' il carattere che la correzione scrive, ma il posto e' quello
    prima, dopo = (collections.Counter(x for x in r.get(k) or "" if not x.isspace()) for k in ("prima", "dopo"))
    suoi = collections.Counter(x for _, x in segno["caratteri"] if not x.isspace())
    if not suoi:
        return bool(prima - dopo) and not dopo - prima
    if dopo - prima != suoi:
        return False
    if pg is None:
        return True
    a, b = r.get("prima") or "", r.get("dopo") or ""
    messi = [j for op, _, _, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
             if op in ("insert", "replace") for j in range(j1, j2) if not b[j].isspace()]
    n = segno["caratteri"][0][0]
    if not messi or n >= len(pg.ch):
        return False
    sinistra, destra = _alnum("".join(pg.ch[max(0, n - 12):n])), _alnum("".join(pg.ch[n + 1:n + 13]))
    di_qua, di_la = _alnum(b[:messi[0]])[-4:], _alnum(b[messi[0] + 1:])[:4]
    return sinistra.endswith(di_qua) and destra.startswith(di_la)


# i tipi di punto che verifica.py apre dove il PDF non ha testo scritto
SENZA_TESTO_NEL_PDF = ("letto solo dall'immagine", "formula senza testo nel PDF")


def segno_del_punto(d: "Doc", doc, cache: dict, r: dict) -> tuple[str | None, Path]:
    """Il ritaglio di un punto aperto, <id>-segno.png, con i segni in tre livelli: «punto», il giallo sul pezzo che la
    domanda mostra e la riga rossa sotto i soli caratteri che la nota dichiara; «pezzo», quando li' il programma non
    li ritrova, la riga rossa sotto tutto cio' che il pezzo del PDF ha di diverso dal .md; «zona», il solo giallo,
    quando nessuna riga rossa si puo' mettere, «posto», il solo giallo dove il PDF non ha il segno che il .md porta, e
    «posti» quando il pezzo sta in piu' posti della zona che ne' la
    scatola del punto ne' il .md distinguono, e il segno non ne sceglie uno. Dove il pezzo non si ritrova, o nel PDF
    non ha testo, la zona che la verifica ha scritto: «zona intera» (senza testo nel PDF) o «zona del punto», in giallo se e'
    bassa, e «zona senza giallo» se e' alta; «numero vicino», in giallo, dove il numero che manca non sta nemmeno nel PDF; «di traverso» per una scritta sul margine, girata; «in dubbio» dove il carattere in piu' del
    PDF sta fra due uguali; «riga», la riga di una tabella, «cella», la riga con il rosso sotto la cella che non torna, e «testo che manca», un testo che il .md non porta, tutti in giallo. None senza quella zona, e il file
    non si scrive. Con una proposta il livello e' uno solo: la riga rossa sotto cio'
    che la proposta cambia. Il pezzo si cerca nella scatola del punto, quando la verifica l'ha scritta."""
    import revisione as RV
    if r.get("tipo") in SULLE_FIGURE:
        return cornice_del_disegno(d, doc, r)
    nel_pdf, nel_md = differenza(r)
    con_proposta = bool(r.get("prima") and r.get("dopo"))
    out = d.raw / f"verifica-ritagli{d.suf}" / f"{r['id']}-segno.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    scatola = scatola_del_punto(d, r)
    # la verifica sa quali caratteri non tornano: il segno va li', e si cerca per somiglianza solo quando non li ha scritti
    # - un registro di prima - o la pagina non e' piu' quella
    esatti = caratteri_del_punto(d, r)
    if esatti and esatti.get("altrove"):
        scatola = None   # la scatola del punto e' della sua pagina, e il segno sta in un'altra
    # (una correzione che porta la sua origine l'ha scritta la verifica per quel punto: il posto e' il suo, anche se cambia
    # altro nella finestra)
    if esatti and con_proposta and not (r.get("origine") or "").strip() and not la_proposta_cambia_quelli(r, esatti, RV.pagina_del_segno(doc, cache, esatti)):
        esatti = None
    come = RV.ritaglia_sui_caratteri(doc, cache, esatti, out, scatola=scatola) if esatti else None
    if come:
        if esatti.get("vicino"):
            return f"numero vicino, {esatti['vicino']}", out
        return {"sul punto": "punto", "sul posto": "posto", "sulla cella": "cella",
                "sulla riga": "riga" if r.get("tipo") == "tabella" else "testo che manca"}.get(come, come), out
    if scatola and r.get("tipo") in SENZA_TESTO_NEL_PDF:
        # il testo del PDF non porta questi caratteri: cercato, si troverebbe altrove
        return RV.ritaglia_la_zona(doc, r, out, scatola), out
    stretto = r if con_proposta else dict(r, prima=nel_md, dopo=per_il_segno(nel_pdf, nel_md, r.get("nota") or ""))
    livelli = [("punto", stretto)] + ([] if con_proposta else [("pezzo", dict(r, prima=nel_md, dopo=nel_pdf))])
    segnato = None
    for livello, segno in livelli:
        come = RV.ritaglia(doc, cache, segno, out, scatola=scatola, un_posto=True)
        if come == "sul punto":
            return livello, out
        if come:
            segnato = "posti" if come == "piu' posti" or segnato == "posti" else "zona"
    if segnato is None and scatola:
        come = RV.ritaglia_la_zona(doc, r, out, scatola)
        return "zona del punto" if come == "zona intera" else come, out
    return segnato, out


def ritaglio_dei_giudici(d: "Doc", doc, cache: dict, c: dict, reg: dict, out: Path) -> tuple[bool, str] | None:
    """Il ritaglio di una chiusura dei giudici del campione, scritto in out: se si e' scritto, e il testo da mostrare. Lo fa taratura.ritaglio_della_chiusura, come per la pagina della taratura, che
    mostra la stessa cosa: il giallo solo sul posto esatto, scelto dalla scatola del punto e poi dai segni fra le
    lettere quando il testo sta in piu' posti, e ritrovato con la tabella dei simboli del documento dove lo strato
    scrive una lettera per un'altra; il ritaglio largo almeno quanto la colonna, con due righe sopra e due sotto il giallo, perche' di un
    pezzo di poche parole si legga la frase; il testo allargato a parole e formule intere. Il testo di una
    chiusura e' un pezzo di poche parole, e cercato da solo nella pagina cade su un'altra occorrenza. c e' la riga del
    campione, reg le righe del registro per identificativo. Il testo che si mostra e si segna e' quello della riga del
    campione, su cui la risposta si registra, anche se il registro e' cambiato dopo l'estrazione. None se la riga del
    registro del punto non c'e' piu'."""
    import tempfile
    import taratura as T
    r = reg.get(c.get("punto") or "")
    if not r:
        return None
    try:
        punti = json.loads((d.raw / f"verifica{d.suf}.json").read_text(encoding="utf-8")).get("punti") or []
    except (OSError, ValueError, AttributeError):
        punti = []
    scatole = {p["id"]: p for p in punti if isinstance(p, dict) and "id" in p}
    blocchi, inizi = T.blocchi_del_md(d.md)
    v = T.voce_della_chiusura(r, blocchi, inizi, scatole, testo=c.get("nel_md") or None)
    with tempfile.TemporaryDirectory() as appoggio:
        scritto, _ = T.ritaglio_della_chiusura(doc, cache, v, out, Path(appoggio),
                                               T.zone_del_documento(d.dir, d.nome or "", {}), margine=3.3,
                                               simboli=T.simboli_del_documento(d.dir, d.nome or "", {}))
    return scritto, v["mostra"]


def frase_del_numero(segno: dict | None) -> str:
    """Quale numero il ritaglio segna, in un punto sui numeri che il .md non porta: uno di quelli, o, se il PDF non ne porta
    nessuno, il piu' vicino della serie, perche' chi guarda non lo prenda per quello che manca."""
    if segno and segno.get("vicino"):
        return (f"Il numero che manca il programma non lo trova nemmeno nel testo del PDF: nel ritaglio il giallo segna il "
                f"numero {segno['vicino']}, il più vicino della serie.")
    return f"Nel ritaglio la riga rossa sta sotto il numero {segno['numero']} del PDF." if segno and segno.get("numero") else ""


def frase_del_segno(segnato: str, r: dict) -> str:
    """Che cosa il ritaglio di un punto mostra e dove guardare, per il livello del segno (segno_del_punto): sta nel file del
    controllo, sotto il ritaglio. Quando la riga rossa non c'e', la frase nomina la parola da guardare."""
    nel_pdf, nel_md = differenza(r)
    if r.get("prima") and r.get("dopo"):
        mia, altra = parole_che_cambiano(r["prima"], r["dopo"])
        parola = f"«{mia or r['prima']}»" + (f" (nella correzione «{altra}»)" if altra else "")
    else:
        mia, altra = parole_che_cambiano(nel_md, nel_pdf)
        parola = f"«{mia or nel_md}»" + (f" (nel PDF «{altra}»)" if altra else "")
    if segnato == "in dubbio":
        return ("Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché il carattere in più del PDF vi "
                "compare più volte e il programma non sa quale sia: contali.")
    if segnato.startswith("numero vicino"):
        return frase_del_numero({"vicino": segnato.partition(", ")[2]})
    if segnato == "cornice":
        return "Nel ritaglio il disegno sta nella cornice rossa."
    if segnato == "testo che manca":
        return "Nel ritaglio il giallo segna il testo che il .md non porta: guarda se è una testata o un piè di pagina."
    if segnato == "cella":
        return ("Nel ritaglio il giallo segna la riga della tabella, e la riga rossa sta sotto ciò che non torna: la cella, o il "
                "solo carattere.")
    if segnato == "riga":
        return "Nel ritaglio il giallo segna la riga della tabella che non torna."
    if segnato == "di traverso":
        return "Nel ritaglio, girato perché si legga, il giallo segna le parole che portano il punto, scritte di traverso."
    if segnato == "zona intera":
        return "Nel ritaglio il giallo segna la zona del punto: lì il PDF non ha testo scritto da confrontare."
    if segnato == "zona del punto":
        return ("Nel ritaglio il giallo segna la zona del punto; la riga rossa non c'è, perché il programma non ha ritrovato "
                "il punto dentro la zona.")
    if segnato == "zona senza giallo":
        return "Il ritaglio è la zona intera del punto, senza il giallo."
    if segnato == "punto":
        return "Nel ritaglio il giallo segna il tratto da leggere, e la riga rossa sta sotto il punto."
    if segnato == "pezzo":
        return ("Nel ritaglio il giallo segna il tratto da leggere, e la riga rossa sta sotto il pezzo che contiene il "
                "punto.")
    if segnato == "posto":
        return ("Nel ritaglio il giallo segna il posto da leggere; la riga rossa non c'è, perché lì il PDF non ha il segno "
                "che il .md porta.")
    if segnato == "posti":
        return (f"Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché {parola} compare "
                f"più volte nel tratto e il programma non sa quale sia il punto: guarda quella della riga del .md.")
    return (f"Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché il programma non ha "
            f"potuto segnare il punto: guarda {parola}.")


def ritaglio_del_campione(d: "Doc", doc, cache: dict, c: dict, reg: dict) -> tuple[str, str | None]:
    """Il ritaglio di una voce del campione, e di una chiusura dei giudici il testo da mostrare (ritaglio_dei_giudici). E' la zona della pagina che porta la frase, cercata sulle sue lettere, come la zona di un punto, con la frase
    in giallo e senza la riga rossa. Se la frase non si ritrova su una pagina sola - una frase di un paragrafo che va da
    una pagina all'altra - il ritaglio e' quello della verifica, campione-ritagli/<id>.png, come nel file scritto da
    prepara: di un paragrafo a cavallo ha i due pezzi, con la frase in giallo dove si ritrova. Solo se quello manca, la
    pagina intera."""
    import revisione as RV
    della_verifica = d.raw / f"campione-ritagli{d.suf}" / f"{c['id']}.png"
    out = d.raw / f"campione-ritagli{d.suf}" / f"{c['id']}-zona.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    # una chiusura dei giudici e' un pezzo di poche parole: cercato da solo nella pagina cade su un'altra occorrenza. Il
    # suo ritaglio e' quello che la taratura fa per la stessa cosa
    if c.get("tipo") == TIPO_GIUDICI:
        dei_giudici = ritaglio_dei_giudici(d, doc, cache, c, reg, out)
        if dei_giudici and dei_giudici[0]:
            return str(out), dei_giudici[1]
    # una formula non si cerca: di lei restano poche lettere e cifre, le stesse di una formula vicina sulle stesse
    # grandezze, e la zona cadrebbe sull'altra. Il suo ritaglio e' quello della verifica, la zona su cui la formula e' stata
    # confrontata, come nel file scritto da prepara. La frase si cerca nella sua pagina, poi in quella dopo e in quella
    # prima: una frase che va a capo da una pagina all'altra il campione la segna sulla pagina dove comincia
    p0 = int(c["pagina"])
    for p in () if c.get("tipo") == "formula" else (p0, p0 + 1, p0 - 1):
        if 1 <= p <= len(doc) and RV.ritaglia(doc, cache, {"pagina": str(p), "pdf": "", "prima": "", "md": frase_visibile(c),
                                                            "dopo": ""}, out):
            return str(out), None
    if della_verifica.is_file():
        return str(della_verifica), None
    doc[p0 - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB").save(out)
    return str(out), None


def voci_da_chiedere(d: "Doc", ritagli_di: set[str] | None = None) -> list[dict]:
    """Le voci del file del controllo che non hanno ancora una risposta, nell'ordine del file, con cio' che serve a
    chiederle: il codice, il ritaglio da mandare prima del messaggio, e cio' che il messaggio mostra della voce. Con
    ritagli_di si disegnano i ritagli delle sole voci con quei codici: le altre portano quello del file del controllo."""
    _, testo = leggi_testo(d.file)
    # un file del controllo scritto prima puo' portare in A un punto che ora ha una correzione dei giudici: quel punto
    # si chiede nella parte D del controllo, e qui non si chiede
    in_d = {f"p:{i}" for i in punti_della_revisione(d)}
    if riletto_dall_assistente(d):
        import rilettura
        in_d |= rilettura.punti_delle_proposte(d)
    blocchi = [b for b in blocchi_del_file(testo) if codice_del_blocco(b) not in in_d]
    reg = {r["id"]: r for r in registro_del(d.f("registro")).righe}
    # dopo un «no» senza simbolo la domanda e' senza proposta, come nel file del controllo
    sim = {chiave_simbolo(r): riga_senza_proposta(r) if simbolo_del_capitolo(r, d.nome or "-") == "" else r
           for r in (leggi_csv(d.simboli)[1] if d.simboli.exists() else [])}
    cam = {r["id"]: r for r in (leggi_csv(d.f("campione"))[1] if d.f("campione").exists() else [])}
    # che cosa ha detto dei punti l'assistente che ha riletto il testo sulla pagina (rilettura.py)
    giudizi = {}
    if riletto_dall_assistente(d):
        import rilettura
        giudizi = rilettura.dei_punti(d)
    doc, cache, voci = None, {}, []
    totale = sum(1 for b in blocchi if re.search(r"\[[psc]:[^\]]+\]", b.split("\n", 1)[0]))
    # un ritaglio che non si rifa' si dice, con la voce e l'errore, sull'uscita degli errori: l'uscita normale di
    # messaggio e' il suo JSON. Le librerie che mancano si dicono una volta sola
    senza_librerie = []

    def avvisa(voce: str, e: Exception):
        if isinstance(e, ImportError):
            if not senza_librerie:
                print(f"AVVISO - a questo Python manca pypdfium2 o PIL ({e}): i ritagli non si rifanno con i segni, e "
                      f"ogni voce mostra il ritaglio del file del controllo, se c'e'", file=sys.stderr, flush=True)
            senza_librerie.append(voce)
            return
        print(f"AVVISO - {voce}: il ritaglio con i segni non si e' fatto ({type(e).__name__}: {e}); la voce mostra il "
              f"ritaglio del file del controllo, se c'e'", file=sys.stderr, flush=True)

    if ritagli_di != set() and not d.pdf.is_file():
        print(f"AVVISO - non c'e' il PDF {d.pdf}: i ritagli non si rifanno con i segni, e ogni voce mostra il ritaglio del file "
              f"del controllo, se c'e'", file=sys.stderr, flush=True)
    # i ritagli dei caratteri del PDF si rifanno tutti insieme, con una sola lettura delle pagine
    in_attesa = [m.group(1) for b in blocchi for m in [re.search(r"\[s:([^\]]+)\]", b.split("\n", 1)[0])]
                 if m and m.group(1) in sim and not risposta_del_blocco(b)
                 and (ritagli_di is None or f"s:{m.group(1)}" in ritagli_di)]
    rifatti: dict[str, tuple[int, str]] = {}
    if in_attesa and d.pdf.exists():
        try:
            rifatti = ritagli_simboli(d, [sim[k] for k in in_attesa])
        except Exception as e:  # noqa: BLE001 - si dice con l'avviso, e ogni voce mostra il ritaglio del file
            avvisa("B, " + ", ".join(in_attesa), e)
    for blocco in blocchi:
        testa = blocco.split("\n", 1)[0]
        m = re.search(r"\[([psc]):([^\]]+)\]", testa)
        if not m or risposta_del_blocco(blocco):
            continue
        parte, chiave = m.group(1), m.group(2)
        si_disegna = ritagli_di is None or f"{parte}:{chiave}" in ritagli_di
        nome = testa.split(" — ")[0].strip()
        immagini = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", blocco)
        ritaglio = str(d.dir.parent / immagini[0]) if immagini else None
        posto = f"{nome}, {len(voci) + 1} delle {totale} voci"
        # cio' che il messaggio del controllo mostra della voce: il testo del .md, la proposta se c'e', e il posto
        trovato = re.search(r"!\[pagina (\d+)\]", blocco)
        pag, riga_md, mostra, proposta, nota_posto = (trovato.group(1) if trovato else ""), None, "", None, ""
        in_formula, simbolo, porta = False, "", ""
        gia_detto: list[str] = []
        # la voce come la chat la disegna: il tratto del .md e, se c'e', quello con la proposta (da_disegnare)
        chat_md: list[str] = []
        chat_proposta: list[str] = []
        latex = latex_proposta = None
        if parte == "p" and chiave in reg:
            r = reg[chiave]
            con_proposta = bool(r.get("prima") and r.get("dopo"))
            pag, riga_md = r.get("pagina") or pag, (riga_del_md(d, r) or (None,))[0]
            suoi = caratteri_del_punto(d, r)
            if suoi and suoi.get("altrove"):
                pag = str(suoi["pagina"])   # la pagina che il ritaglio mostra
            mostra, proposta = (r["prima"], r["dopo"]) if con_proposta else (differenza(r)[1], None)
            in_formula = pezzo_in_formula((riga_del_md(d, r) or (0, ""))[1] or r.get("md") or "", mostra, tipo_della_riga(r))
            pezzo_chat = pezzo_del_punto(d, r)
            chat_md = da_disegnare(tratto_leggibile(riga_del_pezzo(d, r, pezzo_chat), pezzo_chat, tipo_della_riga(r),
                                                    anche_senza_formule=True))
            suo = carattere_nel_md(d, segno_scritto(d, r)) if not con_proposta else None
            if suo or cella_nel_md(d, r) and not con_proposta:
                # il messaggio mostra il pezzo che la risposta sostituisce
                mostra = pezzo_chat
                in_formula = pezzo_in_formula(riga_del_pezzo(d, r, pezzo_chat), mostra, tipo_della_riga(r))
            if suo:
                # la verifica sa quale carattere del .md e': il tratto segna quello, e non un altro uguale della stessa riga
                riga_md, riga_c, k = suo
                chat_md = da_disegnare(tratto_leggibile(riga_c, riga_c, r.get("tipo") or "", anche_senza_formule=True,
                                                        segno=(k, k + 1))) or chat_md
            cella = cella_nel_md(d, r) if not con_proposta else None
            if cella:
                riga_md, riga_c, k0, k1 = cella
                chat_md = da_disegnare(tratto_leggibile(riga_c, riga_c, r.get("tipo") or "", anche_senza_formule=True,
                                                        segno=(k0, k1))) or chat_md
            della_tabella = tabella_da_disegnare(d, r) if not con_proposta else (None, [])
            if della_tabella[1]:
                riga_md, chat_md = della_tabella
            if not chat_md and not con_proposta:
                chat_md = formule_del_punto(d, r)
            riga_p = riga_del_pezzo(d, r, r["prima"]) if con_proposta else ""
            if con_proposta and riga_p.count(r["prima"]) == 1:
                # con una proposta, il .md e la proposta segnano le sole cose che cambiano
                k = riga_p.index(r["prima"])
                (p0, p1), (q0, q1) = cio_che_cambia(r["prima"], r["dopo"])
                chat_md = da_disegnare(tratto_leggibile(riga_p, r["prima"], tipo_della_riga(r),
                                                        anche_senza_formule=True, segno=(k + p0, k + p1)))
                chat_proposta = da_disegnare(tratto_leggibile(riga_p.replace(r["prima"], r["dopo"], 1), r["dopo"],
                                                              tipo_della_riga(r), anche_senza_formule=True,
                                                              segno=(k + q0, k + q1)))
            # la formula che il controllo disegna sopra il testo: il pezzo del .md, e il dopo della proposta; in una voce
            # di formula senza proposta il pezzo mostrato e' ridotto ai caratteri che si vedono, e si disegna la
            # formula intera che la verifica ha scritto nel registro
            if in_formula:
                senza = (r.get("md") or "") if r.get("tipo") == "formula" else mostra
                latex = latex_da_disegnare(r["prima"] if con_proposta else senza)
                latex_proposta = latex_da_disegnare(r["dopo"]) if con_proposta else None
            # le descrizioni che la persona ha gia' dato a questo punto: la voce le mostra, la piu' recente prima
            gia_detto = [f"Già detto: {x}." if not x.endswith((".", "!", "?")) else f"Già detto: {x}"
                         for x in persona.descrizioni_del_commento(r.get("commento") or "")]
            # i segni nel ritaglio, in tre livelli (segno_del_punto)
            if si_disegna and r.get("pagina") and d.pdf.exists():
                try:
                    import pypdfium2 as pdfium
                    doc = doc or pdfium.PdfDocument(str(d.pdf))
                    if manca_un_testo(r) and not con_proposta:
                        segnato, out = mezza_pagina(d, doc, r)
                    else:
                        segnato, out = segno_del_punto(d, doc, cache, r)
                    if segnato:
                        ritaglio = str(out)
                except Exception as e:  # noqa: BLE001 - si dice con l'avviso, e la voce mostra il ritaglio del file
                    avvisa(nome, e)
            solo = re.findall(r"solo nel (PDF|\.md): '([^']*)'", r.get("nota") or "")
            simbolo = (" Il punto: " + ", ".join(f"nel {chi_} «{c}»" for chi_, c in solo if c.strip()) + ".") if solo else ""
            if NON_PRESENTE in (r.get("md") or "") and not con_proposta:
                mostra = NON_PRESENTE
        elif parte == "s" and chiave in sim:
            if chiave in rifatti:
                ritaglio = str(d.raw / f"simboli-ritagli{d.suf}" / Path(rifatti[chiave][1]).name)
            nel_md = simbolo_nel_md(d, sim[chiave])
            if nel_md:
                riga_s, k0, k1 = nel_md
                porta = riga_s[k0:k1] if riga_s[k0:k1] != sim[chiave].get("vale") else ""
                a0, a1 = max(0, k0 - 25), min(len(riga_s), k1 + 25)
                chat_md = da_disegnare(tratto_leggibile(riga_s, riga_s[a0:a1], "", anche_senza_formule=True, segno=(k0, k1)))
            mostra = sim[chiave].get("vale") or ""
            # in un libro un simbolo confermato torna con un esempio in ogni altro capitolo, dove puo' valere un altro
            nota_posto = (f"{sim[chiave].get('occorrenze') or '?'} volte nel documento · "
                          + ("la risposta vale per questo capitolo; negli altri il carattere torna con un esempio"
                             if d.nome else "la risposta vale per tutto il documento"))
        elif parte == "c" and chiave in cam:
            c = cam[chiave]
            dei_giudici = None
            if si_disegna and c.get("pagina") and d.pdf.exists():
                try:
                    import pypdfium2 as pdfium
                    doc = doc or pdfium.PdfDocument(str(d.pdf))
                    ritaglio, dei_giudici = ritaglio_del_campione(d, doc, cache, c, reg)
                except Exception as e:  # noqa: BLE001 - si dice con l'avviso, e la voce mostra il ritaglio del file
                    avvisa(nome, e)
            pag, mostra = c.get("pagina") or pag, frase_mostrata({**c, "nel_md": dei_giudici} if dei_giudici else c)
            # una voce che torna porta cio' che la persona ne aveva detto: senza, un «sì» distratto direbbe giusto l'errore che ci aveva trovato
            detto = re.sub(r".*risposta di prima: (?:descritto: |sbagliato: )?", "", c["commento"], flags=re.S) if persona.aspetta_di_nuovo(c) else ""
            gia_detto = [f"Già detto: {detto}"] if detto and not e_ok(detto) and detto != "errore" else []
            # una formula del campione si disegna sopra la sua lettura a parole
            if c.get("tipo") == "formula":
                latex = latex_da_disegnare(c.get("nel_md", ""))
            # nel campione la domanda e' «e' uguale?»: non c'e' un punto da segnare, e la frase si mostra senza rosso
            chat_md = campione_da_disegnare(d, c)
            riga_md = riga_del_campione(d, c)
        # che cosa le letture dicono di un carattere del PDF che non ha ancora un valore
        letture = letture_a_parole(sim[chiave]) if parte == "s" and chiave in sim and not sim[chiave].get("vale") else ""
        dove_pag = ", ".join(x for x in [f"p. {pag}" if pag else "", f"riga {riga_md} del .md" if riga_md else ""] if x)
        per_la_pagina = {
            "md": mostra, "proposta": proposta, "in_formula": in_formula,
            # i caratteri del punto, come la nota li dice
            "simbolo": simbolo.strip(),
            "posto": " · ".join(x for x in [dove_pag, nota_posto] if x),
            # le descrizioni gia' date al punto, fra gli avvisi della voce
            **({"avvisi": gia_detto} if gia_detto else {}),
            # nelle sole voci di formula, il LaTeX che il messaggio disegna del testo e della proposta
            **({"latex": latex} if latex else {}),
            **({"letture": letture} if letture else {}),
            # il carattere che il .md porta li', quando non e' quello che le letture dicono
            **({"porta": porta} if porta else {}),
            **({"latex_proposta": latex_proposta} if latex_proposta and proposta else {})}
        voci.append({
            "voce": nome, "codice": f"{parte}:{chiave}", "posto": posto, "ritaglio": ritaglio,
            "per_la_pagina": per_la_pagina,
            # per la chat: le righe da disegnare, ognuna fra «$$», del .md e della proposta; la nota del registro; il
            # tipo, che dice se la voce si chiede in gruppo
            "da_disegnare": chat_md, "proposta_da_disegnare": chat_proposta,
            "giudizio": giudizi.get(chiave) if parte == "p" else None,
            "tipo": ((reg[chiave].get("tipo") if parte == "p" and chiave in reg else
                      cam[chiave].get("tipo") if parte == "c" and chiave in cam else "") or ""),
            "nota": (reg[chiave].get("nota") or "") if parte == "p" and chiave in reg else ""})
    return voci


def rispondi_controllo(d: "Doc", codice: str, esito: str, testo: str | None, sostituisci: bool) -> int:
    """Scrive nel file del controllo la risposta della persona alla voce: «ok» per «È corretto», il suo testo per «È
    sbagliato» - fra apici inversi se e' un carattere del PDF, come leggi lo riconosce -, «descritto: » con le sue
    parole per «È sbagliato, descrivo il problema», e «commento: » con le sue parole per il campo libero. «giusto» e' il
    «sì» a un messaggio che non ha mostrato la proposta del registro: chiude il punto con il .md com'e' (MD_COM_E). Non
    scrive su una voce che ha gia' una risposta, salvo con --sostituisci."""
    if esito == "ritira":
        # la persona cambia idea prima che leggi registri: la voce torna senza risposta, e si richiede
        sostituisci = True
    elif esito not in ("corretto", "giusto") and not (testo or "").strip():
        print(f"CONTROLLO - {codice}: «{esito}» porta le parole della persona, --testo \"...\". Niente scritto")
        return 1
    if esito == "sbagliato" and codice.startswith("p:"):
        # un apice o un pedice a parole che non si legge non arriva nel file: leggi non saprebbe che cosa scrivere
        perche = livelli_nel_md((testo or "").strip(), False)[1]
        if perche:
            print(f"CONTROLLO - {codice}: {perche}. Niente scritto")
            return 1
    letti, t = leggi_testo(d.file)
    blocchi = blocchi_del_file(t)
    for blocco in blocchi:
        m = re.search(r"\[([psc]:[^\]]+)\]", blocco.split("\n", 1)[0])
        if not m or m.group(1) != codice:
            continue
        if risposta_del_blocco(blocco) and not sostituisci:
            print(f"CONTROLLO - {codice} ha gia' la risposta «{risposta_del_blocco(blocco)}»: niente scritto. Per "
                  f"cambiarla, --sostituisci")
            return 1
        etichette = list(ETICHETTA.finditer(blocco))
        if not etichette:
            print(f"CONTROLLO - {codice}: la voce non ha l'etichetta **Risposta:**. Niente scritto")
            return 1
        testo = (testo or "").strip().replace("\n", " ")
        if esito == "ritira":
            scritta = ""
        elif esito == "corretto":
            scritta = "ok"
        elif esito == "giusto":
            scritta = MD_COM_E
        elif esito == "commento":
            scritta = f"{COMMENTO} {testo}"
        elif esito == "descritto":
            scritta = f"{DESCRITTO_PREFISSO} {testo}"
        elif codice.startswith("s:"):
            scritta = f"`{testo.strip('`')}`"
        elif codice.startswith("p:"):
            # il pezzo del .md che la domanda ha mostrato, e il testo che la persona vede al suo posto: leggi ne fa la
            # correzione, dove si puo' scrivere senza scegliere al posto suo
            r = next((x for x in registro_del(d.f("registro")).righe if x["id"] == codice[2:]), None)
            pezzo = pezzo_del_punto(d, r) if r else ""
            scritta = f"{SBAGLIATO_PREFISSO} «{pezzo}» → «{testo}»"
        else:
            scritta = f"{SBAGLIATO_PREFISSO} {testo}"
        e = etichette[-1]
        # dopo l'etichetta il blocco porta la risposta di prima, se c'e', e in coda all'ultima voce di una parte il
        # titolo della parte dopo con le sue istruzioni: quelle restano. Con --sostituisci esce la sola risposta di
        # prima, le righe fino al titolo
        coda = blocco[e.end():].split("\n")
        if sostituisci:
            fino = next((i for i, x in enumerate(coda) if TITOLO_DEL_FILE.match(x.strip())), len(coda))
            coda = ["", ""] + coda[fino:] if fino < len(coda) else ["", ""]
        nuovo_blocco = blocco[:e.start()] + f"**Risposta:** {scritta}" + "\n".join(coda)
        nuovo = t.replace("### " + blocco, "### " + nuovo_blocco, 1)
        if nuovo == t or d.file.read_bytes() != letti:
            print(f"CONTROLLO - {d.file.name} e' cambiato mentre il programma lavorava: niente scritto, si rilancia")
            return 1
        tmp = persona.accanto(d.file)
        tmp.write_text(nuovo, encoding="utf-8", newline="\n")

        def ancora_com_e_letto():
            # dopo un'attesa il file si riguarda: chi lo teneva aperto puo' averlo salvato
            if d.file.read_bytes() != letti:
                raise Cambiato
        try:
            perche = sostituisci_con_attese(tmp, d.file, ancora_com_e_letto)
        except Cambiato:
            perche = f"{d.file.name} e' cambiato mentre il programma lavorava: niente scritto, si rilancia"
        if perche:
            print(f"CONTROLLO - {codice}: {perche}")
            return 1
        resta = len(voci_senza_risposta(d))
        print(f"CONTROLLO - {codice} " + ("ritirata: la voce torna senza risposta" if esito == "ritira"
                                           else f"registrata: {scritta}") + f"; restano {resta} voci senza risposta")
        return 0
    print(f"CONTROLLO - {codice}: nel file non c'e' questa voce. Niente scritto")
    return 1


def codice_del_blocco(blocco: str) -> str | None:
    """Il codice della voce, «p:…», «s:…» o «c:…», dalla prima riga del blocco; None se non c'e'."""
    m = re.search(r"\[([psc]:[^\]]+)\]", blocco.split("\n", 1)[0])
    return m.group(1) if m else None


def voci_senza_risposta(d: "Doc", in_d: set[str] | None = None) -> list[str]:
    """I codici delle voci del file del controllo senza risposta, fuori i punti che hanno una correzione dei giudici:
    si chiedono nella parte D. in_d sono quei punti, se chi chiama li ha gia'."""
    _, t = leggi_testo(d.file)
    fuori = {f"p:{i}" for i in (punti_della_revisione(d) if in_d is None else in_d)}
    return [c for b in blocchi_del_file(t) for c in [codice_del_blocco(b)]
            if c and c not in fuori and not risposta_del_blocco(b)]


# Il modello della pagina a schermate con i bottoni: lo usa taratura.py, per la sua pagina. Il controllo della persona si
# fa in chat, e non lo usa
MODELLO_PAGINA = QUI / "pagina_controllo.html"
SEGNAPOSTO_VOCI = "/*VOCI DEL CONTROLLO*/"
# il tipo che verifica.py scrive nel campione per una chiusura dei giudici (Verifica.TIPO_GIUDICI): qui senza caricare
# la verifica
TIPO_GIUDICI = "chiusura dei giudici"
# un artifact pubblicato regge 16 MB: il margine resta a chi lo pubblica
MASSIMO_PAGINA = 15 * 1024 * 1024
IMMAGINI = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def id_del_documento(codice: str) -> str:
    """Il codice della voce come id di un documento della base dati: i soli caratteri che un segmento ammette, e i due
    punti come trattino, perche' «p:3af0a5c3» si legga «p-3af0a5c3»."""
    return re.sub(r"[^A-Za-z0-9_.~@+-]", "-", codice)


def immagine_incorporata(ritaglio: str | None) -> str | None:
    """Il ritaglio come data: URI, o None se il file non c'e': la pagina lo dice sulla voce invece di mostrare
    un'immagine rotta."""
    if not ritaglio:
        return None
    f = Path(ritaglio)
    tipo = IMMAGINI.get(f.suffix.lower())
    if not tipo or not f.is_file():
        return None
    import base64
    return f"data:{tipo};base64," + base64.b64encode(f.read_bytes()).decode("ascii")


def voci_della_parte_d(d: "Doc") -> list[dict] | None:
    """Le correzioni proposte dai giudici che aspettano una risposta, come
    voci del controllo in chat: il codice «r:<id>:<impronta>», il prima e il dopo nella forma che si legge e le scritte
    sopra i due testi, come revisione.py li dice, e il LaTeX da disegnare dove il pezzo e' una formula intera. Le voci
    le prepara revisione.py prepara, che controllo.py prepara lancia; se non si leggono, None, e un AVVISO lo dice:
    chi chiama non dice il controllo finito."""
    if not punti_della_revisione(d):
        return []
    import revisione as RV
    with contextlib.redirect_stdout(io.StringIO()):
        voci = RV.voci_della_pagina(d)
        letto = RV.leggi_elenco(d) if voci is not None else None
    if voci is None:
        print("AVVISO - le correzioni proposte dai giudici non si leggono", file=sys.stderr, flush=True)
        return None
    elenco = {RV.codice_della_voce(e): e for e in (letto or ([], None))[0]}
    for v in voci:
        e = elenco.get(v["codice"])
        if not (e and v.get("in_formula")):
            continue
        latex = latex_da_disegnare(e["prima"])
        latex_proposta = latex_da_disegnare(e["dopo"]) if RV.formula_intera(e["dopo"]) else None
        if latex:
            v["latex"] = latex
        if latex_proposta:
            v["latex_proposta"] = latex_proposta
    return voci


# la riga con cui la testa del file del controllo conta le voci della parte D di questo giro: prepara la scrive
VOCI_D_NELLA_TESTA = re.compile(r"^Altri (\d+) punti hanno una correzione da confermare", re.M)


def voci_d_del_giro(testo_file: str) -> int:
    """Quante voci della parte D ha questo giro del controllo, come la testa del file del controllo le conta: la
    testata del messaggio conta le voci e quante sono fatte, e una voce D che ha avuto la sua risposta resta fra le
    fatte."""
    m = VOCI_D_NELLA_TESTA.search(testo_file)
    return int(m.group(1)) if m else 0


def registra_parte_d(d: "Doc", chi: str | None, codice: str, esito: str, testo: str) -> tuple[bool, str]:
    """La risposta della persona a una correzione proposta, con la logica di revisione.py rispondi, a nome di chi: entra
    subito nel registro. «corretto» e' il suo «sì», che approva la correzione che ha visto disegnata; «descritto» e' una
    sbagliata con le sue parole, e il punto torna fra i punti aperti, con la descrizione. Rende se e' registrata, e che
    cosa dice revisione.py."""
    chi = " ".join((chi or "").split())
    if not chi:
        return False, ("serve --chi: la risposta a una correzione proposta entra subito nel registro a nome della "
                       "persona. Niente registrato")
    import revisione as RV
    with contextlib.redirect_stdout(io.StringIO()):
        dette, gia, rifiutate, _ = RV.rispondi_dalla_pagina(d, chi, [{"codice": codice, "esito": esito, "testo": testo,
                                                                     "nota": ""}])
    if dette:
        return True, dette[0][1]
    if gia:
        return False, "la voce ha gia' una risposta: niente scritto"
    return False, rifiuto_in_chat(rifiutate[0][1] if rifiutate else "")


# gli inviti di revisione.py a rifare le voci, che a meta' del controllo in chat non valgono: il file del controllo porta
# le risposte gia' date, e la sessione non lo rifa'
INVITI_A_RIFARE = re.compile(r":?\s*rilancia prepara\.?|\s*Le risposte gia' date restano\.|"
                             r"\s*Le voci si rifanno con controllo\.py prepara[^.]*\.|"
                             r",?\s*e le voci si\s+rifanno con controllo\.py prepara|\s*Niente registrato\.?")


def rifiuto_in_chat(motivo: str) -> str:
    """Il rifiuto di revisione.py come lo legge chi fa il controllo in chat: la ragione, senza gli inviti a rifare le
    voci, e che cosa fare, come dice VerbatiMD/CLAUDE.md al passo 1: dirlo alla persona, e lasciare il file del controllo
    com'e'."""
    ragione = INVITI_A_RIFARE.sub("", motivo or "").strip(" .:")
    return (f"il controllo in chat non puo' registrare questa voce" + (f" ({ragione})" if ragione else "")
            + ": va detto alla persona, e il file del controllo, con le risposte gia' date, resta com'e'. Niente registrato")


def testo_dal_file(f: Path) -> str:
    """Il testo che la sessione ha scritto in un file: com'e', a capo compresi, senza la sola fine riga in coda, che un
    editor aggiunge."""
    t = f.read_text(encoding="utf-8-sig")
    if t.endswith("\n"):
        t = t[:-1]
        if t.endswith("\r"):
            t = t[:-1]
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("azione", choices=["prepara", "leggi", "rispondi", "messaggio", "risposta", "correggi",
                                       "campione-libro", "leggi-campione-libro"])
    ap.add_argument("pdf", type=Path, help="il PDF (per campione-libro: la cartella del libro)")
    ap.add_argument("--nome")
    ap.add_argument("--chi")
    ap.add_argument("--codice")
    ap.add_argument("--esito", choices=["corretto", "sbagliato", "descritto", "commento", "ritira"])
    ap.add_argument("--testo")
    ap.add_argument("--sostituisci", action="store_true")
    ap.add_argument("--impronta", help="per risposta: l'impronta del messaggio a cui la persona ha risposto")
    ap.add_argument("--file", type=Path, help="per risposta e rispondi: il testo, al posto di --testo")
    ap.add_argument("--conferma", help="per correggi: l'impronta dell'anteprima che la persona ha approvato")
    ap.add_argument("--senza-ritagli", action="store_true", help="per prepara, a meta' del controllo in chat: ogni voce "
                                                                 "tiene il ritaglio che ha, e messaggio disegna il suo")
    ap.add_argument("--libera", help="per correggi con --codice c:…: la correzione libera, libera-…, che sistema la voce")
    a = ap.parse_args()
    # lanciato da un altro programma l'uscita va in un tubo, che su Windows non e' UTF-8: senza, la
    # stampa di una risposta con un simbolo si ferma a meta' dell'elenco da guardare
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.azione == "campione-libro":
        campione_libro(a.pdf.resolve())
        return
    if a.azione == "leggi-campione-libro":
        # un nome di soli spazi non e' un nome, come per leggi
        if not (a.chi or "").strip():
            sys.exit("serve --chi: il nome di chi ha risposto")
        leggi_campione_libro(a.pdf.resolve(), a.chi.strip())
        return
    d = Doc(a.pdf.resolve(), a.nome)
    if a.azione in ("risposta", "rispondi") and a.file is not None:
        # le parole della persona in un file, com'erano: sulla riga di comando un a capo o una virgoletta si perdono
        if a.testo is not None:
            sys.exit("--testo o --file, non tutti e due: il testo e' uno")
        try:
            a.testo = testo_dal_file(a.file)
        except (OSError, UnicodeDecodeError) as e:
            sys.exit(f"il file {a.file} non si legge ({type(e).__name__}): niente scritto")
    if not d.f("registro").exists():
        # un libro ha un registro per sezione, registro-<sezione>.csv: senza --nome non ce n'e' uno solo
        sys.exit(f"non c'e' {d.f('registro')}: verifica.py non ha ancora girato su questo documento, "
                 f"o e' un libro e serve --nome <sezione>")
    if a.azione == "prepara":
        prepara(d, not a.senza_ritagli)
    elif a.azione == "correggi":
        # cio' che correggi cambia si scrive a nome della persona, e solo con la sua conferma all'anteprima
        if not (a.chi or "").strip():
            sys.exit("serve --chi: il nome della persona che approva la correzione")
        if a.conferma:
            sys.exit(conferma_correzione(d, a.chi.strip(), a.conferma))
        sys.exit(correggi_controllo(d, a.chi.strip(), a.codice, a.esito, (a.testo or "").strip(), a.libera))
    elif a.azione == "messaggio":
        if not d.file.exists():
            sys.exit(f"non c'e' {d.file}: il file del controllo si scrive con prepara")
        sys.exit(messaggio_controllo(d))
    elif a.azione == "risposta":
        if not (a.impronta and a.testo is not None):
            sys.exit("serve --impronta <del messaggio> e --file <file con le parole della persona, com'erano> (o --testo)")
        sys.exit(risposta_controllo(d, a.impronta, a.testo, a.chi))
    elif a.azione == "rispondi":
        if not d.file.exists():
            sys.exit(f"non c'e' {d.file}: il file del controllo si scrive con prepara")
        if not (a.codice and a.esito):
            sys.exit("serve --codice (per esempio p:3af0a5c3) e --esito corretto|sbagliato|descritto|commento")
        if a.codice.startswith("r:"):
            # una correzione proposta: il «sì» della persona arriva da risposta, al messaggio che gliel'ha mostrata
            # disegnata; qui le sue parole, quando dicono che la correzione e' sbagliata
            if a.esito != "descritto":
                sys.exit(f"CONTROLLO - {a.codice}: a una correzione proposta il «sì» si dice al messaggio, con risposta; "
                         f"qui le parole della persona si registrano con --esito descritto. Niente scritto")
            if not (a.testo or "").strip():
                sys.exit(f"CONTROLLO - {a.codice}: «descritto» porta le parole della persona, --file. Niente scritto")
            ok, detto = registra_parte_d(d, a.chi, a.codice, "descritto", a.testo)
            print(f"CONTROLLO - {a.codice}: {detto}")
            sys.exit(0 if ok else 1)
        if a.esito == "sbagliato" and a.codice.startswith("p:") and (a.testo or "").strip():
            # il testo scritto a mano passa dall'anteprima, come la via messaggio: una correzione che il programma non
            # sa disegnare la persona non la vede, e non si registra a suo nome
            a_ = anteprima_di(d, a.codice, a.testo)
            if a_.get("non_si_disegna"):
                sys.exit(f"CONTROLLO - {a.codice}: {a_['perche']}. Niente scritto: il testo si corregge nella copia del "
                         f".md, con riscrivi.py, o le parole della persona si registrano con --esito descritto")
        if a.esito == "corretto" and lettere_della_voce(d, a.codice):
            if not (a.testo or "").strip():
                sys.exit(f"CONTROLLO - {a.codice}: {SENZA_RAGIONE}, --testo \"...\". Niente scritto")
            print(f"CONTROLLO - {a.codice}: la ragione della persona: {a.testo.strip()}")
        rc = rispondi_controllo(d, a.codice, a.esito, a.testo, a.sostituisci)
        if rc == 0 and a.esito in ("corretto", "giusto", "sbagliato"):
            segna_la_risposta(d, None, a.testo or "", [a.codice], a.chi)
        sys.exit(rc)
    else:
        if not d.file.exists():
            # nomi.py rinomina la cartella, non il file del controllo, che porta il nome di quando e' stato scritto
            sys.exit(f"non c'e' {d.file}: il file del controllo si scrive con prepara; se la cartella e' stata "
                     f"rinominata, il file ha ancora il nome vecchio")
        # un nome di soli spazi non e' un nome: la verifica non farebbe entrare un simbolo scritto a suo nome
        if not (a.chi or "").strip():
            sys.exit("serve --chi: il nome di chi ha risposto")
        leggi(d, a.chi.strip())


if __name__ == "__main__":
    main()

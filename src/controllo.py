"""Il controllo della persona: un file unico per documento, con tutto quello che resta da guardare.

Uso:
  python controllo.py prepara <pdf> [--nome sezione]   -> <lavoro>/controllo-<documento>[-sezione].md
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
  python controllo.py domande <pdf> [--nome sezione]
       stampa in JSON le voci del file del controllo che non hanno ancora una risposta, una per finestra: il
       ritaglio da mostrare prima, con due segni - il giallo sul tratto da leggere, la riga rossa sotto il punto o
       sotto il pezzo che lo contiene -, il solo giallo quando il programma non ritrova il punto, la zona senza
       segni quando non ritrova nemmeno il tratto; un ritaglio che non si rifa' si dice con un AVVISO sull'uscita
       degli errori, con la voce e l'errore; e la finestra gia' composta, con la domanda che dice il
       pezzo del .md, il punto e come e' segnato, e quattro scelte: «È corretto», «È sbagliato, riscrivo il
       testo», dopo cui la persona scrive il testo nella chat, «È sbagliato, descrivo il problema senza riscrivere il
       testo», dopo cui scrive che cosa non va, e «Messaggio per la chat», che non si registra.
       Per ogni scelta, gli argomenti di rispondi.
  python controllo.py rispondi <pdf> [--nome sezione] --codice <p:id|s:chiave|c:id>
                               --esito corretto|sbagliato|descritto|commento [--testo "..."] [--sostituisci]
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
  python controllo.py pagina <pdf> [--nome sezione]   -> <cartella>/_raw/pagina-controllo[-sezione].html
       la pagina da pubblicare come artifact, con le stesse voci di domande: una per schermata, il ritaglio
       incorporato, «È corretto», «È sbagliato, riscrivo il testo» con il campo di una riga per il testo che la
       persona vede, e «È sbagliato, descrivo il problema senza riscrivere il testo» con il campo, obbligatorio, per la
       descrizione; accanto al campo del testo i pulsanti «Apice» e «Pedice», che avvolgono il tratto scelto nel
       campo in «[apice …]» o «[pedice …]», e l'anteprima di cio' che entrera', con gli apici e i pedici gia' nella forma del .md, che
       la persona conferma prima che la risposta si salvi; sotto, per ogni
       voce, la nota facoltativa, che non entra nel testo. Una voce di formula porta, sopra il testo e sopra la
       proposta, la formula disegnata da KaTeX, caricato da cdnjs; dove KaTeX non c'e', il solo testo. Le
       risposte restano nella base dati dell'artifact (capacita' db), nella collezione «risposte». Oltre 15 MB
       non si scrive.
  python controllo.py rispondi-pagina <pdf> [--nome sezione] --file <risposte.json>
       scrive nel file del controllo le risposte lette dalla pagina, una lista di {codice, esito, testo, nota}
       con la nota facoltativa, ognuna come rispondi senza --sostituisci; un testo su piu' righe si rifiuta. La
       nota non entra ne' nel file ne' nella correzione: rispondi-pagina la stampa accanto al codice, per la
       sessione. Dice quante registrate, quante rifiutate e perche', quali voci restano.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --prima-file <f> --dopo-file <f>
                               (o --prima "..." --dopo "...")
       la correzione libera: il residuo che il programma non chiude, in un punto qualunque del .md, anche dove nessuna
       voce del controllo c'e', e anche per togliere testo (il dopo puo' essere vuoto). Primo tempo, l'anteprima: il
       prima deve stare una volta sola nel .md, dentro un blocco, e il dopo deve portare gli stessi «$» nello stesso
       ordine; se no si rifiuta, con che cosa fare. Stampa in JSON il prima e il dopo disegnati, la pagina del PDF e una
       frase da cercare - non numeri di riga, che fra registro e file non coincidono -, il messaggio per la chat e,
       in «conferma», il comando intero del secondo tempo, con il Python che gira e il percorso del programma, da
       lanciare com'e'. Niente si registra.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --conferma <impronta>
       il secondo tempo, al «sì» della persona: rifa' l'anteprima sul .md di adesso e, se e' la stessa, scrive la
       correzione nel registro delle correzioni libere, _raw/correzioni-libere[-sezione].json, a nome della persona,
       con la prova che dichiara: la persona l'ha approvata vedendo il prima, il dopo e la pagina. Entra nel .md al
       giro dopo di pdf2md.py, che la applica solo se il prima sta una volta sola nel testo che rigenera: lo fa il
       lancio di go.py avanti che la riga stampa per intero, anche se il documento e' gia' chiuso; se la coda ha una
       pagina che aspetta la persona, la riga dice invece che entra con le risposte a quella pagina, e se il
       documento aspetta i giudici o le formule, che entra quando la coda lo porta alla pagina.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --codice libera-<id> --esito ritira [--testo "..."]
       il ritiro di una correzione libera registrata, a nome della persona, con la stessa anteprima e la stessa
       conferma, --conferma <impronta>: una libera che pdf2md non applica tiene il documento non verificato, e una
       nuova con piu' contesto non la toglie. Il registro resta in sola aggiunta: la correzione resta, e il ritiro e'
       una riga di «ritirate»; pdf2md.py, la verifica e go.py non la contano piu'.
  python controllo.py correggi <pdf> [--nome sezione] --chi "Nome" --codice c:<id> --esito corretto [--testo "..."]
       la risposta di una voce del campione gia' registrata come errore cambia in «ok», con la stessa anteprima e la
       stessa conferma, --conferma <impronta>: leggi non sostituisce una riga del campione gia' rivista.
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
import os
import re
import sys
import unicodedata
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from luoghi import LAVORO  # noqa: E402
import persona  # noqa: E402
SI = {"ok", "okay", "tutto ok", "si", "sì", "si'", "giusto", "giusta", "corretto", "corretta", "esatto", "esatta",
      "va bene"}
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
    """«ok» vale anche fra apici inversi, come le istruzioni del file lo scrivono, con un punto in coda, e con
    le due cose insieme («`ok`.»)."""
    n = parola(s).strip(" \t`.!*_").lower()
    if n in SI:
        return True
    # una frase fatta solo di parole di «ok» («e' giusto», «tutto giusto», «ok, giusto», «sì, va bene»); un «non» la
    # rende un'altra cosa, e resta fuori
    parole = [p for p in re.split(r"[\s,;]+", n.replace("va bene", "va_bene")) if p and p not in ("è", "e'", "tutto", "tutta")]
    return bool(parole) and all(p.replace("va_bene", "va bene") in SI for p in parole)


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
    """Cio' che la pagina mostra di una riga del campione: una frase di testo come la legge chi legge; una formula, una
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
    tmp = f.with_name(f.name + ".nuovo")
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
        self.file = LAVORO / f"controllo-{self.dir.name}{self.suf}.md"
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


def scatole_per_riga(pg, caratteri, W: int, H: int, margine: float = 0.15) -> list[tuple[float, float, float, float]]:
    """Le scatole del giallo sui caratteri dati (indici della Pagina), una per riga del PDF: da sinistra a destra di cio'
    che la riga ne porta, alta quanto il carattere piu' alto, con un margine di quella parte dell'altezza da ogni
    lato. Un carattere sta nella riga se il suo centro dista da quello della riga meno di mezza altezza: un pedice resta
    nella riga delle lettere che ha accanto."""
    righe: list[list[int]] = []
    for k in sorted(caratteri, key=lambda k: (pg.cy[k], pg.x0[k])):
        if righe and abs(pg.cy[k] - pg.cy[righe[-1][0]]) < max(pg.alt[k], pg.alt[righe[-1][0]], 0.004) / 2:
            righe[-1].append(k)
        else:
            righe.append([k])
    out = []
    for r in righe:
        al = max(pg.alt[k] for k in r) * H
        m = margine * al
        # un carattere scritto da destra a sinistra ha il bordo destro prima del sinistro: valgono i due bordi
        out.append((min(min(pg.x0[k], pg.x1[k]) for k in r) * W - m, min(pg.cy[k] - pg.alt[k] / 2 for k in r) * H - m,
                    max(max(pg.x0[k], pg.x1[k]) for k in r) * W + m, max(pg.cy[k] + pg.alt[k] / 2 for k in r) * H + m))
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
            segna(img, scatole_per_riga(pg, parola_del_carattere(pg, k), W, H),
                  [(x0, x1, yc + al / 2 + scala)], scala)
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
    giudici, proposta alla persona o gia' entrata. Si chiedono nella parte D della pagina del controllo, e non stanno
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
        print(f"AVVISO - le correzioni proposte, dei giudici e del lettore delle formule, non si leggono ({detto.getvalue().strip()}): i punti aperti stanno "
              f"tutti in A", file=sys.stderr, flush=True)
        return set()
    return {r["id"] for r, _ in RV.righe_da_mostrare(reg, prop) if (r["id"], RV.impronta(r)) not in risposte}


def prepara(d: Doc):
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
    # un punto con una correzione dei giudici si chiede una volta sola, nella parte D della pagina del controllo
    in_d = punti_della_revisione(d)
    aperti = [r for r in reg if r.get("stato") == "aperto" and r["id"] not in in_d]
    n_d = sum(1 for r in reg if r.get("stato") == "aperto" and r["id"] in in_d)
    if aperti:
        import pypdfium2 as pdfium
        doc_a, cache_a = pdfium.PdfDocument(str(d.pdf)), {}
        L += ["## A — Punti aperti", "",
              "Nel ritaglio il tratto da leggere è **in giallo**, e il punto da guardare ha sotto **la riga "
              "rossa**; la riga sotto il ritaglio dice come è segnato. Sotto trovi che cosa non torna e come è scritto "
              "nel .md (con le formule già scritte, da confrontare a vista).", ""]
        for r in aperti:
            n_a += 1
            L += [f"### A.{n_a} — {r['tipo']}, pagina {r['pagina']} [p:{r['id']}]", ""]
            cart = d.raw / f"verifica-ritagli{d.suf}"
            rosso = cart / f"{r['id']}-rosso.png"
            cerca = r.get("pdf") or r.get("md") or ""
            # i segni come domande e la pagina li mettono (segno_del_punto); se la zona non si ritrova, il tratto in
            # giallo cercato in modo piu' largo; altrimenti il ritaglio della verifica, senza segni
            segnato = None
            if int(r.get("pagina") or 0) > 0 and cart.exists():
                try:
                    segnato, segno = segno_del_punto(d, doc_a, cache_a, r)
                except Exception as e:  # noqa: BLE001 - si dice, e la voce prende il ritaglio che segue
                    print(f"AVVISO - A.{n_a} [p:{r['id']}]: il ritaglio con i segni non si e' fatto "
                          f"({type(e).__name__}: {e})", file=sys.stderr, flush=True)
            if segnato:
                L += [f"![pagina {r['pagina']}]({d.rel}verifica-ritagli{d.suf}/{segno.name})", "",
                      frase_del_segno(segnato, r, str(segno)), ""]
            elif cerca and int(r.get("pagina") or 0) > 0 and cart.exists() and \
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
            rit = ritagli_simboli(d, sim)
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
        cam = [r for r in cam if not (r.get("esito") or "").strip()]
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
                    if evidenzia(doc, cache, int(r["pagina"]) - 1, r["nel_md"], d.raw / ev):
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
        [f"Altri {n_d} punti aperti hanno una correzione da confermare ancora senza risposta: non stanno in A, "
         f"e si chiedono nella pagina del controllo, nella parte D (controllo.py pagina).", ""] if n_d else [])
    conserva_risposte(d.file)
    d.file.write_text("\n".join(L), encoding="utf-8", newline="\n")
    print(f"{d.file}  (A {n_a}, B {n_b}, C {n_c})")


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
            if testo_del_md(prima_p, dopo_p, riga_md, r.get("tipo") or ""):
                # il testo che la persona vede e' quello del .md: il .md era giusto, e resta com'e'. Il punto si chiude
                # con «ok», l'esito del .md giusto, e il prima e il dopo della proposta restano nella riga senza
                # entrare nel .md, come in revisione.py: la verifica tiene l'esito finche' il punto resta lo stesso
                r.update(esito="ok", chi=chi, quando=oggi, commento=persona.commento_nuovo(r, MD_GIUSTO))
                continue
            if prima_p and dopo_p and "$" not in prima_p + dopo_p and riga_md.count(prima_p) == 1:
                dopo_md, perche = livelli_nel_md(dopo_p, pezzo_in_formula(riga_md, prima_p, r.get("tipo") or ""))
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
                # qui la persona ha detto «no» all'esempio senza scrivere il simbolo: la pagina le ha chiesto quale vede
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
                # alla pagina dopo quale simbolo si vede
                if not any(q in blocco[f"s:{chiave_simbolo(r)}"].splitlines()[0] for q in domande_simbolo_valide(r)):
                    altre.append(("carattere", chiave_simbolo(r), v + " (il simbolo proposto e' cambiato dopo il file: "
                                                                   "va rifatto con prepara)"))
                elif ok(v) or (m and m.group(1) == vale_mostrato(r)):
                    r["confermata_in"] = json.dumps(sorted(sezioni_confermate(r) | {qui}), ensure_ascii=False)
                elif m and simbolo_scritto(m.group(1)) and simbolo_valido_qui(m.group(1)):
                    rifiuta(m.group(1))
                elif m and simbolo_scritto(m.group(1)):
                    # un simbolo che la verifica non farebbe entrare nel testo («_x»): scriverlo perderebbe la
                    # risposta, e la pagina dopo rifarebbe la stessa domanda; resta da guardare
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
            if esito_campione(r, v, chi, oggi):
                altre.append(("campione", r["id"], v + (GIA_RIVISTA if gia else "")))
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


# ---------------------------------------------------------------- le domande, una voce per finestra
#
# Le voci del file del controllo si chiedono alla persona una per volta, come quelle di revisione.py: il ritaglio in
# chat, prima, con una riga rossa sotto i soli caratteri che cambiano; poi una finestra con la domanda che dice il solo
# pezzo del .md e le scelte decise, «È corretto» e «È sbagliato: scrivo il testo che vedo», piu' il campo libero per un
# commento. La risposta la scrive rispondi nel file, dopo **Risposta:**, e leggi la registra come ogni risposta: cosi'
# la persona non scrive in nessun file, e chi le fa le domande non ha niente da interpretare.

CORRETTO = "È corretto"
# le forme che rispondi scrive nel file, e che leggi riconosce: un commento non e' mai una decisione; una descrizione
# dice che il testo e' sbagliato senza dire quale sia quello giusto, e il punto resta aperto a nome della persona
COMMENTO = "commento:"
SBAGLIATO_PREFISSO = "sbagliato:"
DESCRITTO_PREFISSO = "descritto:"
RETTIFICA_DEL_PUNTO = re.compile(r"^sbagliato: «(.*)» → «(.*)»$", re.S)
SBAGLIATO = "È sbagliato, riscrivo il testo"
DESCRIVO = "È sbagliato, descrivo il problema senza riscrivere il testo"
MESSAGGIO = "Messaggio per la chat"
# che cosa fa una descrizione, parte per parte: la finestra e la pagina lo dicono alla persona prima che scelga
DESCRIVO_DICE = {
    "p": "Il .md non cambia: il punto resta aperto con la tua descrizione, e il documento non è verificato finché non "
         "si risolve.",
    "s": "Il carattere non si conferma: resta da decidere, e la tua descrizione va a chi lavora al documento.",
    "c": "La voce si registra come errore a tuo nome, con la tua descrizione: il .md non cambia da sé, e il documento "
         "non è verificato finché l'errore resta."}
# la riga che la sessione scrive alla persona dopo «DESCRIVO»: la descrizione e' obbligatoria
CHIEDI_DESCRIZIONE = "Descrivi il problema con le tue parole: che cosa non va, senza riscrivere il testo."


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
# confronta. La pagina del controllo riceve le stesse tabelle, e la sua anteprima rifa' questa traduzione in
# JavaScript: la prova confronta le due sugli stessi esempi.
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


# il numero di una formula, «\tag{3}» o «\tag*{3}»: la pagina disegna la formula senza, e lo mostra la domanda.
# E' il riconoscitore di verifica.NUMERO_EQUAZIONE, che qui non si importa perche' vuole pypdfium2: la prova li
# confronta
TAG_DI_FORMULA = re.compile(r"\\tag(?![A-Za-z])(\*?)\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|([^\s{}\\$]))")


def latex_da_disegnare(pezzo: str) -> str | None:
    """Il LaTeX di un pezzo di formula del .md come la pagina del controllo lo disegna: il pezzo com'e', senza i «$» o
    i «$$» che lo aprono e lo chiudono e senza il «\\tag{…}». None se non resta niente, o se resta un «$»: un pezzo che
    mescola testo e formula, o una formula tagliata a meta', non si disegna."""
    t = (pezzo or "").strip()
    intera = re.fullmatch(r"(\${1,2})(.*)\1", t, re.S)
    if intera:
        t = intera.group(2)
    t = TAG_DI_FORMULA.sub("", t).strip()
    return t if t and not DOLLARO_DI_FORMULA.search(t) else None


def a_parole(pezzo: str) -> str | None:
    """Un pezzo di formula del .md come la pagina del controllo lo mostra sotto il disegno: a parole, come lo legge
    revisione.py per la parte D, «L[pedice ∞] = 2.65», e senza il «\\tag{…}», che il disegno non porta. None dove la
    verifica non si carica e le formule non si leggono a parole: la pagina mostra allora il pezzo com'e'."""
    import revisione as RV
    if RV.verifica_caricata() is None:
        return None
    return RV.leggibile(TAG_DI_FORMULA.sub("", pezzo or ""))


def formula_attorno(riga: str, pezzo: str, tipo: str = "") -> dict | None:
    """Il LaTeX che nella formula del .md sta prima e dopo il pezzo, senza i «$» e senza il «\\tag{…}»: l'anteprima
    della pagina ci mette in mezzo il testo della persona, e disegna la formula che ne verra'. Un pezzo che e' la
    formula intera non ha niente attorno. None se il pezzo non sta una volta sola nella riga, o se la formula non si
    chiude nella riga."""
    if latex_da_disegnare(pezzo) and DOLLARO_DI_FORMULA.match(pezzo.strip()):
        return {"prima": "", "dopo": ""}
    if not pezzo or riga.count(pezzo) != 1:
        return None
    k = riga.index(pezzo)
    aperti = list(DOLLARO_DI_FORMULA.finditer(riga, 0, k))
    chiusa = DOLLARO_DI_FORMULA.search(riga, k + len(pezzo))
    if not aperti and not DOLLARO_DI_FORMULA.search(riga) and tipo == "formula":
        # una riga dentro un blocco «$$» su piu' righe: la formula e' la riga
        a, b = 0, len(riga)
    elif aperti and chiusa and len(aperti) % 2 == 1:
        a, b = aperti[-1].end(), chiusa.start()
    else:
        return None
    return {"prima": TAG_DI_FORMULA.sub("", riga[a:k]), "dopo": TAG_DI_FORMULA.sub("", riga[k + len(pezzo):b])}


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


def differenza(r: dict) -> tuple[str, str]:
    """Il pezzo che il PDF porta e quello che il .md porta, nel punto r, con una parola d'appoggio per lato: la sola
    differenza, da dire nella domanda. Con una proposta, il pezzo del .md e' il suo prima e quello del PDF il suo dopo;
    senza, si confrontano parola per parola le due finestre del registro, con il .md come si legge - il testo com'e' e
    le formule a parole -, e vale la differenza
    che porta i caratteri della nota. Le parole in testa e in coda delle finestre non contano: una finestra comincia e
    finisce a meta' di una parola. Senza una differenza fra le parole, i due pezzi sono le finestre intere."""
    if r.get("prima") and r.get("dopo"):
        return r["dopo"], r["prima"]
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


def _pezzi_della_riga(riga: str, tipo: str = "") -> list[tuple[int, int, str]] | None:
    """La riga del .md in pezzi, (inizio, fine, genere): «testo», «formula» fra «$», «blocco» fra «$$». Una riga dentro
    un blocco «$$» su piu' righe, senza «$», e' un blocco intero se la voce e' di formula. None se una formula non si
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
    t = latex[a:b]
    if not t.strip():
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


def tratto_leggibile(riga: str, pezzo: str, tipo: str = "", largo: int = 90,
                     anche_senza_formule: bool = False, segno: tuple[int, int] | None = None) -> dict | None:
    """Il tratto della riga del .md attorno al pezzo, come la pagina del controllo lo mostra: il testo com'e' e ogni
    formula intera, da disegnare, con il segno sui pezzi che il punto tocca. Una formula non si taglia: il tratto si
    allarga fino ai suoi «$»; il testo si taglia fra due parole, a circa largo caratteri per lato, con «…» dove la
    riga continua. Dentro una formula i caratteri del punto si colorano dove il tratto si avvolge da solo
    (_segno_nel_latex); altrimenti si segna la formula intera. Il numero dell'equazione resta nel blocco, dove il
    disegno lo porta; in una formula in riga diventa testo, «(3)». None se il pezzo non sta una volta sola nella riga,
    se una formula non si chiude, o se il tratto non tocca nessuna formula e anche_senza_formule non lo chiede: la
    pagina mostra allora il testo com'e'. Con segno, (inizio, fine) nella riga, il tratto segna quei caratteri al posto
    del pezzo: le sole cose che una correzione cambia."""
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
    da, a = max(0, k0 - largo), min(len(riga), k1 + largo)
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
            for y0, y1, segno in ((x0, min(x1, k0), False), (max(x0, k0), min(x1, k1), True), (max(x0, k1), x1, False)):
                if y0 < y1 and out and "testo" in out[-1] and out[-1]["segno"] == segno:
                    out[-1]["testo"] += riga[y0:y1]
                elif y0 < y1:
                    out.append({"testo": riga[y0:y1], "segno": segno})
            continue
        formule += 1
        apre = 2 if genere == "blocco" and riga.startswith("$$", p0) else (1 if riga[p0] == "$" else 0)
        i0, i1 = p0 + apre, p1 - apre
        latex = riga[i0:i1]
        tocca = k0 < p1 and k1 > p0
        segnato = None
        if tocca and not (k0 <= i0 and k1 >= i1):
            segnato = _segno_nel_latex(latex, max(k0, i0) - i0, min(k1, i1) - i0)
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
        dopo, perche = livelli_nel_md(testo, pezzo_in_formula(riga, prima, r.get("tipo") or ""))
        entra = dopo is not None and dopo != prima
        if dopo == prima:
            perche = "il testo e' quello che il .md porta gia': il punto si chiude con il .md com'e'"
    nuova = riga.replace(prima, dopo, 1) if entra else None
    tipo = r.get("tipo") or ""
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
            # riga di ripiego con il testo com'e', come nella correzione libera: qui la persona non legge il LaTeX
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
    """Il file delle anteprime mostrate alla persona: per impronta, il codice, il pezzo e il testo nuovo. rispondi
    --anteprima registra da qui il testo, che cosi' non passa piu' dalla riga di comando, dove le barre rovesciate
    del LaTeX si perdono."""
    return d.raw / f"anteprime{d.suf}.json"


def _righe_disegnate(righe: list[str]) -> list[str]:
    return [f"$${r}$$" for r in righe]


def messaggio_dell_anteprima(a: dict) -> str:
    """Il messaggio che la sessione incolla in chat, com'e', per una correzione composta dalle parole della persona."""
    if a.get("errore"):
        return a["errore"]
    if not a["entra"]:
        return "\n".join(["Il .md ora:", "", *_righe_disegnate(a["prima_da_disegnare"]), "",
                          f"Questa correzione non entrerebbe nel .md: {a['perche']}."])
    out = ["Il .md ora:", "", *_righe_disegnate(a["prima_da_disegnare"]), "", "Correzione proposta:", "",
           *_righe_disegnate(a["dopo_da_disegnare"]), ""]
    if not a["si_vede"]:
        out += ["La correzione cambia solo il modo in cui la formula è scritta, non come si vede: i due disegni sono "
                "uguali.", ""]
    out.append("Con la correzione il .md è fedele a ciò che vedi nel ritaglio? Rispondi «sì» per registrarla, oppure "
               "dimmi a parole che cosa non va.")
    return "\n".join(out)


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


def anteprima_controllo(d: "Doc", codice: str, testo: str) -> int:
    """Il comando: l'anteprima in JSON, con il messaggio pronto per la chat; un'anteprima che entra resta nel file
    delle anteprime, con la sua impronta, per rispondi --anteprima."""
    a = anteprima_di(d, codice, testo)
    if a.get("errore"):
        print(json.dumps(a, ensure_ascii=False))
        return 1
    if a["impronta"]:
        f = anteprime_del(d)
        try:
            tutte = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        except ValueError:
            tutte = {}
        tutte[a["impronta"]] = {"codice": codice, "prima": a["prima"], "testo": a["testo"]}
        f.write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")
    a["messaggio"] = messaggio_dell_anteprima(a)
    a["risposta"] = (["rispondi", str(d.pdf), "--codice", codice, "--esito", "sbagliato", "--anteprima",
                      a["impronta"]] if a["impronta"] else None)
    print(json.dumps(a, ensure_ascii=False, indent=1))
    return 0


def testo_dell_anteprima(d: "Doc", codice: str, impronta: str) -> tuple[str | None, str]:
    """Il testo che l'anteprima con questa impronta ha mostrato, se e' di questo codice e il pezzo del .md e' ancora
    quello; altrimenti (None, il perche')."""
    f = anteprime_del(d)
    try:
        a = json.loads(f.read_text(encoding="utf-8")).get(impronta) if f.exists() else None
    except ValueError:
        a = None
    if not a:
        return None, f"nessuna anteprima con l'impronta {impronta}: si rifa' con controllo.py anteprima"
    if a.get("codice") != codice:
        return None, f"l'anteprima {impronta} e' della voce {a.get('codice')}, non di {codice}"
    r = next((x for x in registro_del(d.f("registro")).righe if x["id"] == codice[2:]), None)
    if r is None or pezzo_del_punto(d, r) != a.get("prima"):
        return None, f"il pezzo del .md e' cambiato dopo l'anteprima {impronta}: si rifa' l'anteprima"
    return a.get("testo"), ""


# ---- la correzione libera: il residuo che il programma non chiude, sistemato dalla persona guardando il .md e il PDF.
# pdf2md.py riscrive il .md a ogni giro: la correzione entra solo dal suo registro, _raw/correzioni-libere[-nome].json,
# che pdf2md.py legge con lo stesso nome
FILE_LIBERE = "correzioni-libere"
# la prova che il registro delle correzioni libere dichiara per ognuna
PROVA_LIBERA = "la persona l'ha approvata vedendo il prima, il dopo e la pagina del PDF"
# la prova che il registro dichiara per il ritiro di una correzione libera
PROVA_RITIRO = "la persona ha chiesto di ritirarla vedendo il prima, il dopo e dove sta"
# quante parole porta la frase da cercare nel PDF
PAROLE_DA_CERCARE = 10


def correzioni_libere_del(d: "Doc") -> Path:
    return d.raw / f"{FILE_LIBERE}{d.suf}.json"


def pagine_del_posto(d: "Doc", md: str, pos: int) -> list[int]:
    """Le pagine del PDF da cui viene il blocco del .md che contiene il carattere pos, lette dalla mappa che pdf2md.py
    scrive accanto al .md: il .md e' la serie dei blocchi separati da una riga vuota, uno per elemento della mappa.
    Vuota se la mappa non c'e' o non conta gli stessi blocchi del .md."""
    try:
        elementi = json.loads((d.raw / f"mappa{d.suf}.json").read_text(encoding="utf-8")).get("elementi") or []
    except (OSError, ValueError, AttributeError):
        return []
    testo = md[:-1] if md.endswith("\n") else md
    blocchi = testo.split("\n\n")
    if len(blocchi) != len(elementi):
        return []
    inizio = 0
    for k, b in enumerate(blocchi):
        if inizio <= pos <= inizio + len(b):
            try:
                return sorted({int(x["p"]) + 1 for x in elementi[k].get("fonti") or []})
            except (KeyError, TypeError, ValueError):
                return []
        inizio += len(b) + 2
    return []


def frase_da_cercare(riga: str, k0: int, k1: int, parole: int = PAROLE_DA_CERCARE) -> str:
    """Una frase da cercare nel PDF vicino al tratto [k0, k1) della riga: le parole del testo piu' vicine, senza le
    formule e senza i segni del Markdown, che nel PDF non si leggono cosi'. Vuota se la riga non ha testo fuori dalle
    formule. I numeri di riga no: fra il registro e il file che la persona apre non coincidono."""
    segni = list(riga)
    dollari = list(DOLLARO_DI_FORMULA.finditer(riga))
    for a, b in zip(dollari[::2], dollari[1::2]):
        for i in range(a.start(), b.end()):
            segni[i] = "\x00"
    for i, c in enumerate(segni):
        if c in "*#|`":
            segni[i] = " " if c == "*" else "\x00"
    testo = "".join(segni)
    pezzi = []
    for m in re.finditer(r"[^\x00]+", testo):
        p = m.group(0).split()
        if len(p) >= 3:
            distanza = 0 if m.start() <= k1 and m.end() >= k0 else min(abs(m.start() - k1), abs(m.end() - k0))
            pezzi.append((distanza, m.start(), m.end()))
    if not pezzi:
        return ""
    _, a, b = min(pezzi)
    if b <= k0:
        scelte = testo[a:b].split()[-parole:]
    elif a >= k1:
        scelte = testo[a:b].split()[:parole]
    else:
        prima, dopo = testo[a:max(a, k0)].split(), testo[min(b, k1):b].split()
        mezzo = testo[max(a, k0):min(b, k1)].split()
        lato = max(0, (parole - len(mezzo)) // 2)
        scelte = (prima[-lato:] if lato else []) + mezzo + dopo[:max(0, parole - lato - len(mezzo))]
    return " ".join(scelte)


SEGNO_DI_PAGINA = re.compile(r"<!-- p\. \d+ -->")
# un marcatore di HTML: un'etichetta che si apre o si chiude, o un commento. Un collegamento automatico, «<https://…>»,
# e' Markdown e non lo e'
MARCATORE_HTML = re.compile(r"</?[A-Za-z][A-Za-z0-9]*(?:\s[^<>]*)?/?>|<!--|<\?|<![A-Za-z]|<!\[CDATA\[")
# una riga vuota o di soli spazi e tabulazioni, che per un lettore Markdown chiude un paragrafo o una tabella
RIGA_VUOTA = re.compile(r"\n[ \t]*(?=\n)")


def formula_a_parte_intorno(md: str, inizio_riga: int) -> tuple[int, int] | None:
    """Se la riga che comincia a inizio_riga sta dentro una formula a parte scritta su righe sue - una riga «$$»
    sopra e una sotto, nello stesso blocco -, dove comincia il contenuto della formula dopo la riga «$$» di sopra e
    dove finisce prima di quella di sotto; altrimenti None."""
    a = md.rfind("\n\n", 0, inizio_riga) + 2 if "\n\n" in md[:inizio_riga] else 0
    z = md.find("\n\n", inizio_riga)
    blocco = md[a:z if z >= 0 else len(md)]
    righe = blocco.split("\n")
    if len(righe) < 3 or righe[0].strip() != "$$" or righe[-1].strip() != "$$":
        return None
    f0, f1 = a + len(righe[0]) + 1, a + len(blocco) - len(righe[-1])
    return (f0, f1) if f0 <= inizio_riga < f1 else None


def fuori_dalle_formule(s: str) -> str:
    """Il testo senza le formule, riconosciute come le riconosce DOLLARO_DI_FORMULA: un «$» o un «$$» non preceduto
    dalla barra rovesciata apre, e lo stesso segno chiude. Una formula che non si chiude resta testo, perche' cio'
    che porta si conti."""
    out, i, aperta, da = [], 0, None, 0
    for m in DOLLARO_DI_FORMULA.finditer(s):
        if aperta is None:
            out.append(s[i:m.start()])
            aperta, da = m.group(), m.start()
        elif m.group() == aperta:
            aperta, i = None, m.end()
    out.append(s[i:] if aperta is None else s[da:])
    return "".join(out)


def anteprima_libera(d: "Doc", prima: str, dopo: str, chi: str) -> dict:
    """Che cosa farebbe la correzione libera, prima di registrarla: il prima deve stare una volta sola nel .md di
    adesso, dentro un blocco, e il dopo deve portare gli stessi «$» nello stesso ordine, perche' una formula non si apra
    ne' si chiuda per sbaglio. Rende il prima e il dopo disegnati, la pagina del PDF e una frase da cercare, e
    l'impronta con cui la persona conferma; o l'errore, con che cosa fare."""
    md = testo_md(d)
    if not md:
        return {"errore": f"il .md {d.md.name} non si legge"}
    if not prima:
        return {"errore": "serve il prima: il testo del .md com'e', da cambiare"}
    if prima == dopo:
        return {"errore": "il prima e il dopo sono uguali: non c'e' niente da correggere"}
    if "\n\n" in prima or "\n\n" in dopo:
        return {"errore": "una correzione sta dentro un blocco del .md: il prima e il dopo non portano righe vuote"}
    n = md.count(prima)
    if n == 0:
        return {"errore": "il prima non sta nel .md: si copia dal .md com'e', con i suoi spazi e i suoi segni"}
    if n > 1:
        return {"errore": f"il prima sta {n} volte nel .md: si allunga con le parole vicine, uguali nel prima e nel "
                          f"dopo, finche' sta una volta sola"}
    # pdf2md.py cerca il prima blocco per blocco, nei blocchi che il .md separa con una riga vuota: un prima che
    # prende l'a capo di quella riga, o la fine riga in coda al file, si trova qui e la' no, e non entrerebbe mai
    blocchi = (md[:-1] if md.endswith("\n") else md).split("\n\n")
    if sum(b.count(prima) for b in blocchi) != 1:
        return {"errore": "il prima esce dal suo blocco: prende l'a capo che lo separa da una riga vuota o la fine del "
                          "file. Si copia senza quell'a capo, dentro il blocco"}
    pos = md.index(prima)
    # un segno di pagina sta tutto nel prima o tutto fuori: un pezzo di segno cambiato aprirebbe un commento che
    # nasconde il testo, o cambierebbe il numero della pagina
    if any(m.start() < pos + len(prima) and m.end() > pos and not (pos <= m.start() and m.end() <= pos + len(prima))
           for m in SEGNO_DI_PAGINA.finditer(md)):
        return {"errore": "il prima prende un pezzo di un segno di pagina «<!-- p. N -->»: i segni di pagina restano "
                          "com'erano, e il prima o li prende interi o li lascia fuori"}
    if DOLLARO_DI_FORMULA.findall(prima) != DOLLARO_DI_FORMULA.findall(dopo):
        return {"errore": "il dopo non porta gli stessi «$» del prima nello stesso ordine: una formula si aprirebbe o "
                          "si chiuderebbe in un posto diverso"}
    # il .md e' Markdown senza HTML, salvo i segni di pagina, e i segni di pagina reggono la mappa delle pagine: una
    # correzione non ne toglie e non ne aggiunge, e non porta marcatori fuori dalle formule
    if SEGNO_DI_PAGINA.findall(prima) != SEGNO_DI_PAGINA.findall(dopo):
        return {"errore": "la correzione toglie, aggiunge o cambia un segno di pagina «<!-- p. N -->»: i segni di "
                          "pagina restano com'erano, nel prima e nel dopo"}
    # i segni di pagina e i marcatori si contano sul blocco che la correzione tocca, com'e' e come diventa: e' l'unita'
    # che pdf2md.py riscrive e che un lettore Markdown legge insieme, e un pezzo di marcatore nel dopo si completa con
    # cio' che gli sta accanto nel blocco, sulla stessa riga o su un'altra («Uno » -> «Uno <!-» davanti a «- due»).
    # Le formule si tolgono come le riconosce DOLLARO_DI_FORMULA, che non conta un «\$». Un marcatore che il blocco
    # ha gia', la correzione non lo toglie per forza, ma non ne aggiunge
    def marcatori(s: str) -> collections.Counter:
        return collections.Counter(MARCATORE_HTML.findall(SEGNO_DI_PAGINA.sub("", fuori_dalle_formule(s))))
    b0 = md.rfind("\n\n", 0, pos)
    b0 = 0 if b0 < 0 else b0 + 2
    b1 = md.find("\n\n", pos + len(prima))
    b1 = len(md) if b1 < 0 else b1
    blocco_ora, blocco_dopo = md[b0:b1], md[b0:pos] + dopo + md[pos + len(prima):b1]
    # una riga vuota, o di soli spazi e tabulazioni, chiude per un lettore Markdown un paragrafo o una tabella: le righe
    # cosi' si contano intorno al blocco, con l'a capo dei separatori accanto, com'erano e come diventano, e una in piu'
    # spezza il blocco. Un a capo del dopo sul bordo del blocco ne fa una con il separatore accanto
    def righe_vuote(s: str) -> int:
        return len(RIGA_VUOTA.findall(s))
    z0, z1 = max(0, b0 - 1), min(len(md), b1 + 1)
    if righe_vuote(md[z0:pos] + dopo + md[pos + len(prima):z1]) > righe_vuote(md[z0:z1]):
        return {"errore": "con la correzione il blocco si spezza in due: un a capo del dopo fa una riga vuota, o di "
                          "soli spazi, con quello accanto. Si copia il prima e il dopo senza quell'a capo"}
    if SEGNO_DI_PAGINA.findall(blocco_ora) != SEGNO_DI_PAGINA.findall(blocco_dopo):
        return {"errore": "la correzione toglie, aggiunge o cambia un segno di pagina «<!-- p. N -->»: i segni di "
                          "pagina restano com'erano, nel prima e nel dopo"}
    if marcatori(blocco_dopo) - marcatori(blocco_ora):
        return {"errore": "il dopo porta un marcatore HTML: il .md e' Markdown senza HTML, e il testo si scrive con i "
                          "soli segni del Markdown"}
    if persona.gia_nel_posto(md, pos, prima, dopo):
        return {"errore": "nel .md quel posto porta gia' il dopo: la correzione c'e' gia', e pdf2md.py non la "
                          "scriverebbe una seconda volta. Se il testo va cambiato ancora, il prima si allunga fino "
                          "a comprendere cio' che il posto porta gia'"}
    a = md.rfind("\n", 0, pos) + 1
    b = md.find("\n", pos + len(prima))
    riga = md[a:b if b >= 0 else len(md)]
    k = pos - a
    nuova = riga[:k] + dopo + riga[k + len(prima):]
    (p0, p1), (d0, d1) = cio_che_cambia(prima, dopo)
    disegno_prima = da_disegnare(tratto_leggibile(riga, prima, "", anche_senza_formule=True, segno=(k + p0, k + p1)))
    disegno_dopo = (da_disegnare(tratto_leggibile(nuova, dopo, "", anche_senza_formule=True, segno=(k + d0, k + d1)))
                    if dopo and nuova.count(dopo) == 1 else [])
    # una formula a parte scritta su righe sue fra due righe «$$»: la riga da sola e' LaTeX senza i suoi «$$», e
    # disegnata come testo mostrerebbe il LaTeX grezzo, che la persona non legge. Si disegna la formula intera, su
    # una riga, con il tratto che cambia segnato
    dentro = formula_a_parte_intorno(md, a)
    if dentro and ("\n" in prima or "\n" in dopo):
        return {"errore": "la correzione prende piu' righe di una formula a parte, e il programma non la sa disegnare "
                          "con il tratto che cambia: si fa una riga per volta, o la formula la riscrive l'agent delle "
                          "formule, dal punto della verifica"}
    if dentro:
        f0, f1 = dentro
        prima_f = "$$ " + " ".join(md[f0:a].split("\n")) + riga
        coda = " ".join(md[b if b >= 0 else len(md):f1].split("\n")) + " $$"
        kf = len(prima_f) - len(riga) + k
        intera, intera_nuova = prima_f + coda, prima_f[:len(prima_f) - len(riga)] + nuova + coda
        disegno_prima = da_disegnare(tratto_leggibile(intera, intera, "formula", segno=(kf + p0, kf + p1)))
        disegno_dopo = da_disegnare(tratto_leggibile(intera_nuova, intera_nuova, "formula", segno=(kf + d0, kf + d1)))
        if not disegno_prima or not disegno_dopo:
            return {"errore": "la correzione sta in una formula a parte che il programma non sa disegnare con il "
                              "tratto che cambia: la persona non la vedrebbe com'e' nel PDF, e non si registra da "
                              "qui. La formula la riscrive l'agent delle formule, dal punto della verifica"}
    if (not disegno_prima or not disegno_dopo) and ("$" in riga or "$" in nuova):
        # il ripiego qui sotto scrive la riga com'e': con una formula dentro mostrerebbe il LaTeX grezzo, che la
        # persona non legge, e cio' che non vede com'e' nel PDF non prende un «sì»
        return {"errore": "la riga porta una formula e il programma non sa disegnarla con il tratto che cambia: la "
                          "correzione non si registra da qui. Si prova con un prima piu' corto o piu' lungo, che stia "
                          "una volta sola nella riga anche dopo la correzione"}
    if not disegno_prima or not disegno_dopo:
        # una riga di solo testo che non si disegna - un dopo vuoto, un dopo che sta due volte -: il testo com'e',
        # con il tratto che cambia fra due barre
        disegno_prima = [_in_text(riga[max(0, k + p0 - 60):k + p0] + "‖" + riga[k + p0:k + p1] + "‖"
                                  + riga[k + p1:k + p1 + 60])]
        disegno_dopo = [_in_text(nuova[max(0, k + d0 - 60):k + d0] + "‖" + nuova[k + d0:k + d1] + "‖"
                                 + nuova[k + d1:k + d1 + 60])]
    si_vede = re.sub(r"[{}\s]", "", prima) != re.sub(r"[{}\s]", "", dopo)
    impronta_md = hashlib.sha256(md.encode("utf-8")).hexdigest()
    impronta = hashlib.sha256("\n".join(["libera", d.suf, prima, dopo, chi, impronta_md]).encode("utf-8")).hexdigest()[:12]
    return {"codice": "libera", "prima": prima, "dopo": dopo, "chi": chi, "pagine": pagine_del_posto(d, md, pos),
            "cerca": frase_da_cercare(riga, k, k + len(prima)), "prima_da_disegnare": disegno_prima,
            "dopo_da_disegnare": disegno_dopo, "si_vede": si_vede, "impronta": impronta}


def dove_a_parole(a: dict) -> str:
    pagine = a.get("pagine") or []
    dove = (f"pagina {pagine[0]} del PDF" if len(pagine) == 1 else
            f"pagine {', '.join(map(str, pagine))} del PDF" if pagine else
            "pagina del PDF non nota (la mappa del .md non c'e' o non corrisponde)")
    return dove + (f"; frase da cercare: «{a['cerca']}»" if a.get("cerca") else "")


def messaggio_libera(a: dict) -> str:
    """Il messaggio che la sessione incolla in chat, com'e': dove sta, il .md di adesso e la correzione, disegnati."""
    out = [f"Correzione libera nel .md, a nome di {a['chi']}.", "", f"Dove: {dove_a_parole(a)}.", "", "Il .md ora:", "",
           *_righe_disegnate(a["prima_da_disegnare"]), "", "Correzione proposta:", "",
           *_righe_disegnate(a["dopo_da_disegnare"]), ""]
    if not a["si_vede"] and re.sub(r"[{}]", "", a["prima"]) != re.sub(r"[{}]", "", a["dopo"]):
        out += ["La correzione cambia solo gli spazi: nei due disegni la differenza si vede poco, o non si vede.", ""]
    elif not a["si_vede"]:
        out += ["La correzione cambia solo il modo in cui la formula è scritta, non come si vede: i due disegni sono "
                "uguali.", ""]
    # la stessa domanda di ogni correzione; qui non c'e' un ritaglio, e il confronto e' con la pagina del PDF
    pagine = a.get("pagine") or []
    dove = (f"a pagina {pagine[0]}" if len(pagine) == 1 else f"alle pagine {', '.join(map(str, pagine))}" if pagine
            else "nel punto corrispondente")
    out.append(f"Con la correzione il .md è fedele a ciò che vedi nel PDF {dove}? Rispondi «sì» per registrarla, "
               "oppure dimmi a parole che cosa non va.")
    return "\n".join(out)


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
                 + "\n\nRispondi «sì» per registrarla, oppure dimmi a parole che cosa non va.")
    return {"codice": codice, "chi": chi, "ragione": ragione, "esito_di_prima": esito,
            "commento_di_prima": r.get("commento") or "", "chi_di_prima": r.get("chi") or "",
            "quando_di_prima": r.get("quando") or "", "impronta": impronta, "messaggio": messaggio}


def _anteprime(d: "Doc") -> dict:
    f = anteprime_del(d)
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except ValueError:
        return {}


def consuma_anteprima(d: "Doc", impronta: str) -> None:
    """Toglie dal file delle anteprime quella che un «sì» ha appena usato: un'anteprima vale per un «sì» solo, e il
    comando di conferma rilanciato piu' tardi - dopo che la persona ha ritirato la correzione - non la registra di
    nuovo. Chi la vuole di nuovo rifa' l'anteprima, e la persona la rivede."""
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


def comando_della_coda(d: "Doc", solo: bool = False) -> str:
    """Il lancio di go.py avanti che porta nel testo cio' che si e' appena registrato, con la cartella dei documenti
    se non e' quella dei luoghi, e con la porta e la consegna che l'ultimo lancio della coda ha tenuto per questa
    cartella in _controllo/go-lancio.json, dove go.py le scrive quando non sono quelle dei luoghi: senza, il comando
    di un giro di prova consegnerebbe nella cartella dei luoghi. Con solo, il lancio che mette nella coda il
    documento, che non vi e'."""
    lavoro = d.dir.parent
    altrove = [] if lavoro.resolve() == Path(LAVORO).resolve() else ["--lavoro", str(lavoro)]
    try:
        tenuta = json.loads((lavoro / "_controllo" / "go-lancio.json").read_text(encoding="utf-8"))
        if not isinstance(tenuta, dict) or Path(str(tenuta.get("lavoro"))).resolve() != lavoro.resolve():
            tenuta = {}  # il file di un'altra cartella: una copia del lavoro porta con se' quello dell'originale
    except (OSError, ValueError):
        tenuta = {}
    for k in ("ingresso", "uscita"):
        if isinstance(tenuta.get(k), str) and tenuta[k]:
            altrove += ["--" + k, tenuta[k]]
    return comando_intero("go.py", *altrove, "avanti", *(["--solo", d.dir.name] if solo else []))


def nella_coda(d: "Doc") -> bool:
    """Se la coda ha preso il documento: la cartella ha _raw/go.json, come go.in_coda la riconosce. Un documento che
    non vi e' - lavorato prima della coda, o a mano - go.py avanti non lo porta avanti."""
    return (d.raw / "go.json").is_file()


def pagina_che_aspetta(d: "Doc") -> str | None:
    """La pagina del controllo che aspetta le risposte della persona, se la coda ne ha una per questo documento: scritta,
    pubblicata o no, e non chiusa. Le risposte a quella pagina lanciano verifica.py --aggiorna, e una correzione libera
    confermata adesso entra allora; go.py avanti non tocca una pagina che aspetta la persona. Il valore e' l'indirizzo
    della pagina, o il suo file se non e' ancora pubblicata."""
    try:
        pg = (json.loads((d.raw / f"go{d.suf}.json").read_text(encoding="utf-8")).get("passi") or {}).get("pagina") or {}
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(pg, dict) or not pg.get("file") or pg.get("chiuso"):
        return None
    return str(pg.get("pubblicata") or pg["file"])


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
    prima non c'e' o c'e' piu' volte, terrebbe il documento non verificato per sempre, e una nuova con piu' contesto
    non la toglie. Il ritiro non cancella la correzione: il registro si scrive solo in aggiunta, e il ritiro e' una riga
    di «ritirate», a nome della persona. Rende il messaggio e l'impronta con cui la persona conferma; o l'errore."""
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
                 f" Per correggere quel punto se ne registra una nuova, con piu' contesto."
                 + (f"\nLa ragione: {ragione}" if ragione else "")
                 + "\n\nRispondi «sì» per ritirarla, oppure dimmi a parole che cosa non va.")
    return {"codice": cid, "chi": chi, "ragione": ragione, "impronta": impronta, "messaggio": messaggio}


def quando_entra(d: "Doc", che_cosa: str) -> str:
    """Come entra nel .md cio' che si e' appena registrato, detto per il punto della coda in cui il documento sta: con
    le risposte a una pagina che aspetta la persona, che go.py avanti non tocca; con il lancio di go.py avanti, che
    rigenera il testo prima di scrivere la pagina del controllo e anche a documento chiuso; per un documento che
    aspetta i giudici o le formule, quando la coda lo porta alla pagina; per un documento che la coda non ha preso,
    quando vi entra, con il lancio di go.py avanti --solo."""
    if not nella_coda(d):
        return (f"{che_cosa} solo quando il documento entra nella coda di go.py: non vi e' (manca _raw/go.json), e "
                f"go.py avanti da solo non lo porta avanti. Lo mette nella coda, e poi rifa' la verifica, rigenera il "
                f"testo con verifica.py --aggiorna e scrive il certificato o la pagina, e la consegna, il lancio in "
                f"background di: {comando_della_coda(d, solo=True)}")
    aspetta = pagina_che_aspetta(d)
    if aspetta:
        return (f"{che_cosa} con le risposte della persona alla pagina del controllo che la aspetta ({aspetta}), che "
                f"lanciano verifica.py --aggiorna; fino ad allora go.py avanti non la porta dentro, e non c'e' niente "
                f"da lanciare")
    try:
        passi = json.loads((d.raw / f"go{d.suf}.json").read_text(encoding="utf-8")).get("passi") or {}
    except (OSError, ValueError, AttributeError):
        passi = None
    if isinstance(passi, dict) and "verifica" in passi and "pagina" not in passi:
        return (f"{che_cosa} quando la coda porta il documento alla pagina del controllo: go.py avanti rigenera il "
                f"testo e lo stato prima di scriverla; se il documento aspetta i giudici o le formule, lo fa il lancio "
                f"che segue il loro lavoro. Lancia in background: {comando_della_coda(d)}")
    return (f"{che_cosa} al prossimo giro di verifica.py --aggiorna, che rigenera il testo con pdf2md.py e riscrive lo "
            f"stato; perche' accada, anche in un documento gia' chiuso, lancia in background: {comando_della_coda(d)}")


def correggi_controllo(d: "Doc", chi: str, prima: str | None, dopo: str | None, codice: str | None,
                       esito: str | None, ragione: str) -> int:
    """Il comando, primo tempo: l'anteprima, in JSON con il messaggio per la chat e gli argomenti della conferma.
    Niente si registra: l'anteprima resta nel file delle anteprime, per la sua impronta."""
    if codice:
        if codice.startswith("libera-") and esito == "ritira":
            a = anteprima_ritiro(d, codice, chi, ragione)
        elif not codice.startswith("c:") or esito != "corretto":
            print(json.dumps({"errore": "con --codice la correzione vale per una voce del campione, c:…, con --esito "
                                        "corretto, o ritira una correzione libera, libera-…, con --esito ritira: le "
                                        "voci dei punti si correggono con rispondi"}, ensure_ascii=False))
            return 1
        else:
            a = anteprima_campione_ok(d, codice, chi, ragione)
    else:
        if prima is None or dopo is None:
            print(json.dumps({"errore": "servono il prima e il dopo: --prima-file e --dopo-file (o --prima e --dopo)"},
                             ensure_ascii=False))
            return 1
        a = anteprima_libera(d, prima, dopo, chi)
        if not a.get("errore"):
            a["messaggio"] = messaggio_libera(a)
    if a.get("errore"):
        print(json.dumps(a, ensure_ascii=False))
        return 1
    tutte = _anteprime(d)
    tutte[a["impronta"]] = {k: v for k, v in a.items() if k in ("codice", "prima", "dopo", "chi", "ragione")}
    anteprime_del(d).write_text(json.dumps(tutte, ensure_ascii=False, indent=1), encoding="utf-8")
    a["conferma"] = comando_intero("controllo.py", "correggi", str(d.pdf), *(["--nome", d.nome] if d.nome else []),
                                   "--chi", chi, "--conferma", a["impronta"])
    print(json.dumps(a, ensure_ascii=False, indent=1))
    return 0


def conferma_correzione(d: "Doc", chi: str, impronta: str) -> int:
    """Il comando, secondo tempo: il «sì» della persona all'anteprima con questa impronta. Si rifa' l'anteprima sul .md
    di adesso, o sul campione di adesso: se non e' piu' la stessa, niente si scrive e si rifa' l'anteprima."""
    a = _anteprime(d).get(impronta)
    if not a or a.get("codice") != "libera" and not str(a.get("codice", "")).startswith(("c:", "libera-")):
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
    if a["codice"] != "libera":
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
    b = anteprima_libera(d, a["prima"], a["dopo"], chi)
    if b.get("errore") or b["impronta"] != impronta:
        print("CONTROLLO - correzione libera: " + (b.get("errore") or "il .md e' cambiato dopo l'anteprima: si rifa' "
              "l'anteprima") + ". Niente scritto")
        return 1
    f = correzioni_libere_del(d)
    try:
        dati = json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {"correzioni": []}
        tutte = dati["correzioni"]
        assert isinstance(tutte, list)
    except (OSError, ValueError, KeyError, TypeError, AssertionError):
        print(f"CONTROLLO - {f.name} non si legge: niente scritto, perche' riscritto perderebbe le correzioni che porta")
        return 1
    # un doppione di una correzione ancora valida non si scrive; una uguale a una ritirata si', con un id nuovo,
    # perche' pdf2md salta l'id ritirato: ma con un'anteprima nuova, perche' quella di prima il suo «sì» l'ha usato
    ritirate = ritirate_del(dati)
    if any(isinstance(c, dict) and c.get("prima") == b["prima"] and c.get("dopo") == b["dopo"]
           and c.get("id") not in ritirate for c in tutte):
        # anche qui l'anteprima ha usato il suo «sì»: lasciata viva, il comando rilanciato dopo un ritiro registrerebbe
        # di nuovo la correzione ritirata, senza un «sì» nuovo
        consuma_anteprima(d, impronta)
        print(f"CONTROLLO - questa correzione libera e' gia' nel registro {f.name}: niente scritto")
        return 0
    ids = {c.get("id") for c in tutte if isinstance(c, dict)}
    cid, n = f"libera-{impronta}", 1
    while cid in ids:
        n += 1
        cid = f"libera-{impronta}-{n}"
    tutte.append({"id": cid, "prima": b["prima"], "dopo": b["dopo"], "pagine": b["pagine"], "cerca": b["cerca"],
                  "chi": chi, "quando": oggi, "prova": PROVA_LIBERA})
    tmp = f.with_name(f.name + ".nuovo")
    tmp.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    perche = sostituisci_con_attese(tmp, f)
    if perche:
        print(f"CONTROLLO - {perche}")
        return 1
    consuma_anteprima(d, impronta)
    print(f"CONTROLLO - correzione libera {cid} registrata a nome di {chi} in {f.name} ({dove_a_parole(b)}): "
          + quando_entra(d, "entra nel .md"))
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
    tmp = f.with_name(f.name + ".nuovo")
    tmp.write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    perche = sostituisci_con_attese(tmp, f)
    if perche:
        print(f"CONTROLLO - {perche}")
        return 1
    consuma_anteprima(d, impronta)
    print(f"CONTROLLO - correzione libera {a['codice']} ritirata a nome di {chi} in {f.name}: resta nel registro, e "
          f"pdf2md.py non la applica piu'; il ritiro " + quando_entra(d, "vale nel .md"))
    return 0


# i tipi di punto di una formula: una voce di questi tipi si chiede da sola, perche' la sua correzione si scrive in LaTeX.
# Sono quelli di formule.TIPI_DI_FORMULA, che qui non si importa: la prova li confronta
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
    # fra due lettere che il disegno confonde un «sì» non basta, e la ragione si chiede voce per voce
    if lettere_a_confronto(v["nota"]):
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


def punto_a_parole(nota: str) -> str:
    """Il punto come la persona lo legge, dalla nota del registro: che cosa c'e' nel PDF e manca nel .md, e viceversa.
    Dove la nota porta un carattere che la tabella dei simboli non traduce, lo dice: li' il testo del PDF porta il
    codice del font, non il carattere stampato, e la persona guarda il disegno."""
    pdf = [c for c in re.findall(r"solo nel PDF: '([^']*)'", nota or "") if c.strip()]
    md = [c for c in re.findall(r"solo nel \.md: '([^']*)'", nota or "") if c.strip()]
    if pdf and md:
        frase = f"Nel PDF c'è «{' '.join(pdf)}», nel .md «{' '.join(md)}»."
    elif pdf:
        frase = f"Nel PDF c'è «{' '.join(pdf)}», nel .md no."
    elif md:
        frase = f"Nel .md c'è «{' '.join(md)}», nel PDF no."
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
    contro la lettera che il testo del PDF porta, e vuole la ragione, da qualunque via arrivi - la chat, la pagina, il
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


def messaggio_controllo(d: "Doc") -> int:
    """Il prossimo messaggio del controllo in chat, scritto per intero dal programma: la sessione manda i ritagli che
    nomina e incolla il testo com'e'. Un gruppo di voci facili, fino a VOCI_PER_GRUPPO, o una voce sola che chiede una
    formula o un carattere del PDF. Ogni messaggio ha un'impronta, che risposta usa per sapere a quali voci la persona
    ha risposto."""
    voci = voci_da_chiedere(d)
    if not voci:
        print(json.dumps({"messaggio": None, "fatto": "Ogni voce ha una risposta: il controllo è finito."},
                         ensure_ascii=False))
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
    if errore and voce_facile(da_fare[0]) and da_fare[0]["codice"] not in descritte:
        proposta_0 = con_la_proposta(da_fare[0])
        for v in da_fare[1:]:
            if len(gruppo) == VOCI_PER_GRUPPO:
                break
            if (voce_facile(v) and stesso_errore(v) == errore and v["codice"] not in descritte
                    and con_la_proposta(v) == proposta_0):
                gruppo.append(v)
    # a che punto e' il controllo: le voci del file, quelle della parte D escluse come in voci_da_chiedere, e quante
    # hanno gia' una risposta
    _, testo_file = leggi_testo(d.file)
    in_d = {f"p:{i}" for i in punti_della_revisione(d)}
    totale = sum(1 for b in blocchi_del_file(testo_file)
                 if codice_del_blocco(b) and codice_del_blocco(b) not in in_d)
    # la testata conta, e non numera: le voci di un gruppo possono stare in posti lontani, e i soli numeri che la
    # persona usa per rispondere sono quelli delle voci del messaggio
    primo = totale - len(voci) + 1
    out = [(f"**Voce {primo} di {totale}**" if len(gruppo) == 1 else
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
    for n, v in enumerate(gruppo, 1):
        p = v.get("per_la_pagina") or {}
        if v.get("ritaglio") and Path(v["ritaglio"]).is_file():
            ritagli.append(v["ritaglio"])
            ritaglio = f"ritaglio {len(ritagli)}"
        else:
            ritaglio = "ritaglio: non c'è, si guarda il PDF"
        testa = f"**{n}.** {v['voce']} · {p.get('posto') or v.get('posto') or ''} · {ritaglio}"
        out += [testa, ""]
        punto = punto_a_parole(v.get("nota") or "") or (p.get("simbolo") or "").strip()
        if punto:
            out += [punto, ""]
        # dove il registro non ha una proposta ma la nota dice il segno che manca e il posto e' uno solo, la proposta
        # la costruisce il programma, e la persona la vede subito, disegnata: il suo «sì» la registra
        dalla_nota = None
        r_reg = reg.get(v["codice"][2:]) if v["codice"].startswith("p:") else None
        if r_reg is not None and not v.get("proposta_da_disegnare"):
            t_nuovo = proposta_dalla_nota(d, r_reg)
            a = anteprima_di(d, v["codice"], t_nuovo) if t_nuovo else None
            if a and a.get("entra") and a.get("si_vede") and a.get("dopo_da_disegnare"):
                salva_anteprima(d, a)
                proposte[v["codice"]] = a["impronta"]
                con_proposta.append(v["codice"])
                dalla_nota = a
        if dalla_nota:
            out += ["Il .md ora:", "", *_righe_disegnate(dalla_nota["prima_da_disegnare"]), "",
                    "Correzione proposta:", "", *_righe_disegnate(dalla_nota["dopo_da_disegnare"]), "",
                    "La correzione proposta è giusta?", ""]
            continue
        if v.get("da_disegnare"):
            out += ["Il .md ora:", "", *_righe_disegnate(v["da_disegnare"]), ""]
        elif p.get("latex"):
            # una formula di cui il tratto non si ritrova: si disegna la formula del registro
            out += ["Il .md ora:", "", f"$${p['latex']}$$", ""]
        elif p.get("md") and not p.get("in_formula") and "$" not in p["md"] and v.get("tipo") not in TIPI_DI_FORMULA:
            out += [f"Il .md ora: «{p['md']}»", ""]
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
        # la domanda della voce, dove la risposta in fondo non basta a dirla: una correzione proposta che si vede, un
        # carattere del PDF; mai una domanda su una proposta che il messaggio non mostra
        if proposta_mostrata or v["codice"].startswith("s:"):
            out += [p.get("domanda") or "", ""]
    if len(gruppo) > 1:
        # una voce che la risposta non nomina non vale «sì» (leggi_risposta): il messaggio lo dice prima della risposta
        out.append("Rispondi «sì a tutte», che le chiude tutte, oppure dimmi quali non vanno, con il loro numero, e "
                   "che cosa non va: quelle le correggo e te le rimostro una per una, e le altre te le richiedo."
                   + (" Il «sì» approva le correzioni proposte, e dove non ce n'è dice che il .md è giusto."
                      if con_proposta else ""))
    elif non_disegnate:
        # una voce che il messaggio non sa disegnare non prende un «sì»: il messaggio non lo chiede
        out.append("Rispondi «salta», oppure dimmi a parole che cosa non va.")
    else:
        out.append("Rispondi «sì», oppure dimmi a parole che cosa non va, oppure «salta».")
    testo = "\n".join(out)
    codici = [v["codice"] for v in gruppo]
    impronta = hashlib.sha256("\n".join(codici + [testo]).encode("utf-8")).hexdigest()[:12]
    with open(messaggi_del(d), "a", encoding="utf-8") as h:
        h.write(json.dumps({"impronta": impronta, "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                            "voci": codici, "ritagli": ritagli, "proposte": proposte, "lettere": lettere,
                            "non_disegnate": non_disegnate, "messaggio": testo},
                           ensure_ascii=False) + "\n")
    print(json.dumps({"impronta": impronta, "voci": codici, "ritagli": ritagli, "messaggio": testo,
                      "restano": len(voci)}, ensure_ascii=False, indent=1))
    return 0


# la risposta della persona che vale «sì» a ogni voce del messaggio, e quella che lo lascia com'e'
SI_A_TUTTE = re.compile(r"^\s*(?:(?:s[iì]'?|ok|okay|va bene|giusto|corretto)(?:[\s,]+(?:a\s+|per\s+)?tutt[ei])?"
                        r"|tutt[ei]\s+(?:ok|okay|s[iì]'?|bene|giust[ei]|corrett[ei]))"
                        r"(?:[\s,]+grazie)?\s*[.!]*\s*$", re.I)
SALTA = re.compile(r"^\s*salta\s*[.!]*\s*$", re.I)
# un pezzo della risposta che comincia con il numero di una voce: «1: manca il punto / 2: ok», «2) ok», «3 - salta»;
# o con piu' numeri, «1 e 2: sì», «3, 4: …»; il punto di un numero con la virgola («1.62») non chiude un numero
NUMERO_DI_VOCE = re.compile(r"(?:^|(?<=[\s/;,]))(\d{1,2}(?:\s*(?:,|e|ed|and|&)\s*\d{1,2})*)\s*(?:[:)\-–]|\.(?!\d))\s*")
# un numero da solo nelle parole, non una cifra di un numero con la virgola o il punto («1.62», «0,5»)
NUMERO_NELLE_PAROLE = re.compile(r"(?<![\w.,])(\d{1,2})(?![\w]|[.,]\d)")
def leggi_risposta(testo: str, n: int) -> dict[int, tuple[str, str]]:
    """Le parole della persona a un messaggio di n voci, voce per voce: («si'», …), («salta», …), («parole», le parole
    che la riguardano) o («conferma», …), un «sì» che il programma non registra senza chiederne conferma. «sì» e «sì a
    tutte» valgono per ogni voce, «salta» per nessuna. Con i numeri scritti in testa ai pezzi della risposta, «1: … /
    2: ok», ogni pezzo vale per la sua voce, e un «ok» o un «sì» e' un «sì»; con un numero solo nella frase, «la 2 no,
    …», quella voce ha le parole intere. Una voce che la risposta non nomina non prende mai «sì»: va a «conferma», in
    ogni forma della risposta, perche' di lei la persona non ha detto niente, e una frase puo' parlarne senza il suo
    numero («come la prima», «tutte tranne la 2»). Chi usa la lettura decide che cosa ne fa: risposta_controllo, in un
    gruppo, la richiede con il messaggio dopo, e nessun messaggio di conferma la chiude.
    Senza numeri, le parole sono di ogni voce, e le traduce la sessione.
    Dove non si sa con certezza a quale voce va un esito - piu' numeri in testa a un pezzo («1 e 2: sì»), un numero
    dentro le parole di un pezzo, una voce nominata due volte, parole prima del primo numero, piu' numeri nel mezzo
    della frase - anche il «sì» detto diventa «conferma». E una voce nominata fuori dalla testa del suo pezzo - dentro
    le parole di un pezzo («1 e 2: ok, la 3 no»), o in testa a un secondo pezzo - e' una voce di cui la persona ha
    detto qualcosa che la lettura non sa dividere: ha le parole intere della risposta, mai «conferma», che non
    descrive niente. Lo stesso per la voce in testa a un pezzo che segue parole non chiuse - ne'
    un «sì» o un «salta» netti, ne' una barra, un punto e virgola o un a capo prima del numero -, perche' quelle
    parole possono parlare di lei. Con parole prima del primo numero la risposta non si legge a pezzi: ogni voce che
    nomina ha le parole intere. Un «sì» che la persona non ha dato e' il danno piu' grave che la lettura puo' fare."""
    tutte = range(1, n + 1)
    if SI_A_TUTTE.match(testo):
        return {k: ("si'", "") for k in tutte}
    if SALTA.match(testo):
        return {k: ("salta", "") for k in tutte}
    if n > 1:
        def nella_risposta(x: str) -> bool:
            return 1 <= int(x) <= n
        pezzi = []
        for m in NUMERO_DI_VOCE.finditer(testo):
            numeri = [int(x) for x in re.findall(r"\d{1,2}", m.group(1))]
            if any(1 <= k <= n for k in numeri):
                pezzi.append((numeri, m.end(), m.start()))
        # con parole prima del primo numero la risposta non e' scritta a pezzi: «manca la virgola nella 2. ok il
        # resto» ha un numero seguito dal punto che chiude la frase, e letto come la testa di un pezzo darebbe alla
        # voce 2 l'«ok» detto del resto. Vale allora la lettura dei numeri nella frase, qui sotto
        if pezzi and not testo[:pezzi[0][2]].strip(" /;,\t\n"):
            # una voce che nessun pezzo nomina chiede conferma
            esiti = {k: ("conferma", "") for k in tutte}
            dubbio = False
            # le voci nominate fuori dalla testa del loro pezzo: hanno le parole intere
            nominate: set[int] = set()
            visti: list[int] = []
            parole_di_prima = None
            for i, (numeri, da, inizio) in enumerate(pezzi):
                a = pezzi[i + 1][2] if i + 1 < len(pezzi) else len(testo)
                parole = testo[da:a].strip(" /;,\t\n")
                # le parole del pezzo di prima arrivano fino a questa testa: se non sono un «sì» o un «salta» netti, e
                # fra loro e la testa non c'e' un segno che le chiude - una barra, un punto e virgola, un a capo -,
                # possono parlare di questa voce («1: ok, manca la virgola nella 2: ok il resto»), e questa voce ha
                # le parole intere
                if parole_di_prima is not None and parole_di_prima and not (
                        SI_A_TUTTE.match(parole_di_prima) or SALTA.match(parole_di_prima)
                        or re.search(r"[/;\n][ \t]*$", testo[:inizio])):
                    nominate |= {k for k in numeri if 1 <= k <= n}
                    dubbio = True
                parole_di_prima = parole
                if len(numeri) > 1 or any(not 1 <= k <= n for k in numeri) \
                        or any(nella_risposta(x) for x in NUMERO_NELLE_PAROLE.findall(parole)) \
                        or any(k in visti for k in numeri):
                    dubbio = True
                nominate |= {int(x) for x in NUMERO_NELLE_PAROLE.findall(parole) if nella_risposta(x)}
                nominate |= {k for k in numeri if k in visti and 1 <= k <= n}
                visti += numeri
                if SI_A_TUTTE.match(parole):
                    esito = ("si'", "")
                elif SALTA.match(parole):
                    esito = ("salta", "")
                else:
                    esito = ("parole", parole)
                for k in numeri:
                    if 1 <= k <= n:
                        esiti[k] = esito
            if dubbio:
                esiti = {k: (("conferma", "") if e[0] == "si'" else e) for k, e in esiti.items()}
            for k in nominate:
                esiti[k] = ("parole", testo)
            return esiti
        numeri = {int(x) for x in NUMERO_NELLE_PAROLE.findall(testo) if nella_risposta(x)}
        if numeri:
            # le voci nominate hanno le parole intere; le altre chiedono conferma
            return {k: (("parole", testo) if k in numeri else ("conferma", "")) for k in tutte}
    return {k: ("parole", testo) for k in tutte}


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


def risposta_controllo(d: "Doc", impronta: str, testo: str) -> int:
    """Le parole della persona al messaggio con questa impronta, com'erano: un «sì» registra «È corretto» alla sua voce;
    «salta» la lascia per dopo; il resto torna alla sessione, voce per voce, con le parole che la riguardano e il pezzo
    del .md da riscrivere, perche' lo traduca in una correzione e la mostri con anteprima. Un «sì» che la lettura non
    sa dare con certezza a una voce non si registra: in un gruppo, dove si registra il solo «sì» detto a tutte le
    voci, la voce si richiede. Un «sì» a una voce che il messaggio
    non ha saputo disegnare non si registra mai: vale «salta». Il messaggio deve essere l'ultimo
    che messaggio ha scritto, o uno che una risposta a lui ha scritto; un messaggio di prima si rifiuta, e cosi' un
    messaggio a cui una risposta ha gia' fatto scrivere la conferma o la richiesta della ragione."""
    righe = []
    f = messaggi_del(d)
    if f.exists():
        for x in f.read_text(encoding="utf-8").splitlines():
            try:
                righe.append(json.loads(x))
            except ValueError:
                continue
    m = next((x for x in reversed(righe) if x.get("impronta") == impronta), None)
    if m is None:
        print(json.dumps({"errore": f"nessun messaggio con l'impronta {impronta}"}, ensure_ascii=False))
        return 1
    # si risponde solo all'ultimo messaggio che messaggio ha scritto, e ai messaggi che le risposte a lui hanno scritto
    # (la conferma, la ragione): un messaggio di prima porta un gruppo di voci che la persona non ha piu' davanti, e le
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
    # persona ha detto di no. Cio' che la persona dice dopo va alla conferma o alla richiesta della ragione che la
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
    esiti = leggi_risposta(testo, len(voci))
    # a un gruppo un «sì» si registra solo se e' detto a tutte le voci che la persona ha davanti. Ogni altra risposta
    # descrive: le voci che descrive vanno alla sessione, che ne compone il .md corretto e lo rimostra, e le altre si
    # richiedono con il messaggio dopo. Nessun «sì» nasce dalla lettura delle parole: letta male, una descrizione
    # da' una correzione sbagliata che la persona vede, e non una registrazione che non vede
    da_richiedere: list[str] = []
    if len(voci) > 1 and not all(e[0] == "si'" for e in esiti.values()):
        # un «sì» seguito da altre parole, detto a una voce del gruppo nel suo pezzo, non descrive una correzione
        # e non e' il «sì» a tutte: la voce si richiede come le altre
        esiti = {k: (("richiedi", "") if e[0] in ("si'", "conferma")
                     or (e[0] == "parole" and e[1] != testo and re.match(r"^\s*(?:s[iì]|ok)\b", e[1], re.I)) else e)
                 for k, e in esiti.items()}
    reg = {r["id"]: r for r in registro_del(d.f("registro")).righe}
    registrate, saltate, alla_sessione, senza_ragione = [], [], [], []
    # i «sì» che la lettura non sa dare con certezza a una voce (leggi_risposta). Oggi nessuna risposta ci arriva: in un
    # gruppo ogni «conferma» e' gia' «richiedi», e a una voce sola la lettura non la da'. Resta il presidio di una
    # lettura che la dia
    dubbi: list[dict] = []
    for n, codice in enumerate(voci, 1):
        come, parole = esiti[n]
        if come == "richiedi":
            da_richiedere.append(codice)
            continue
        if come == "salta":
            saltate.append(codice)
            continue
        if come in ("si'", "conferma") and codice in (m.get("non_disegnate") or []):
            # il messaggio non ha disegnato la voce, il .md o la proposta: un «sì» non dice che la persona l'abbia vista,
            # e registrato metterebbe nel .md una correzione non vista, o direbbe giusto un .md non visto. Vale «salta»
            saltate.append(codice)
            continue
        if come == "conferma":
            # fra due lettere che il disegno confonde un «sì» non basta comunque: chiede la ragione, come sotto
            (senza_ragione if codice in (m.get("lettere") or []) else dubbi).append(
                codice if codice in (m.get("lettere") or []) else {"codice": codice, "parole": "sì"})
            continue
        if come == "si'" and codice in (m.get("lettere") or []):
            # fra due lettere che il disegno confonde il testo del PDF ne porta una e il .md l'altra: un «sì» nudo, o un
            # «sì a tutte», non dice perche' il .md sia giusto contro il testo del PDF, e non si registra
            senza_ragione.append(codice)
            continue
        if come == "si'":
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                if codice in (m.get("proposte") or {}):
                    # un «sì» a una correzione che il programma ha proposto la registra, dal testo dell'anteprima
                    t_prop, _ = testo_dell_anteprima(d, codice, m["proposte"][codice])
                    rc = rispondi_controllo(d, codice, "sbagliato", t_prop, False) if t_prop else 1
                else:
                    rc = rispondi_controllo(d, codice, "corretto", None, False)
            if rc == 0:
                registrate.append(codice)
                continue
            parole = testo
        voce = {"codice": codice, "parole": parole}
        if codice.startswith("p:") and codice[2:] in reg:
            # il pezzo che il testo nuovo sostituisce, per intero: l'anteprima lo cambia tutto
            voce["pezzo"] = pezzo_del_punto(d, reg[codice[2:]])
        alla_sessione.append(voce)
    if saltate:
        saltate_del(d).write_text(json.dumps(sorted(set(_saltate(d)) | set(saltate)), ensure_ascii=False),
                                  encoding="utf-8")
    # in un gruppo le voci che la persona ha descritto restano indietro, finche' la sessione non ne registra la
    # correzione: il messaggio dopo richiede le altre, e loro tornano una per volta (descritte_del)
    if len(voci) > 1 and alla_sessione:
        descritte_del(d).write_text(json.dumps(sorted(set(_descritte(d)) | {x["codice"] for x in alla_sessione}),
                                               ensure_ascii=False), encoding="utf-8")
    # un «sì» seguito da altre parole («SI, stesso caso») non si registra da solo: il programma scrive il messaggio che
    # chiede la conferma, e un «sì» a quel messaggio lo registra
    # su una voce fra lettere che il disegno confonde il messaggio di conferma dice per intero che cosa registra - il .md
    # contro la lettera del testo del PDF -, perche' le parole dopo il «sì» («sì, vale il PDF») possono dire il contrario
    # una voce che il messaggio non ha disegnato non va alla conferma: le sue parole restano alla sessione, che le mostra
    # con anteprima
    # la risposta letta resta nella traccia, con le parole della persona: a questo messaggio non si risponde piu'. Sta
    # prima dei messaggi che la risposta fa scrivere: una richiesta della ragione ripetuta uguale ha la stessa impronta
    # di quella a cui si e' appena risposto, e scritta dopo questa riga e' un messaggio nuovo, a cui si risponde
    with open(messaggi_del(d), "a", encoding="utf-8") as h:
        h.write(json.dumps({"risposta_a": impronta, "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                            "testo": testo}, ensure_ascii=False) + "\n")
    # e nemmeno una voce che la risposta nomina con il suo numero e che ha le parole intere della risposta
    # (leggi_risposta): «sì, ma non la 3» comincia con «sì», e alla voce 3 dice di no. Le sue parole restano alla
    # sessione
    nominate = ({int(x) for x in NUMERO_NELLE_PAROLE.findall(testo)} if len(voci) > 1 else set())
    # e in un gruppo nessuna: la conferma e' di un messaggio di una voce sola, dove il «sì» non ha un'altra voce a cui
    # andare
    da_confermare = [x for x in alla_sessione if len(voci) == 1
                     and re.match(r"^\s*(?:s[iì]|ok)\b", x["parole"], re.I)
                     and x["codice"] not in (m.get("non_disegnate") or [])
                     and not (x["parole"] == testo and voci.index(x["codice"]) + 1 in nominate)]
    conferma = None
    if da_confermare or dubbi:
        alla_sessione = [x for x in alla_sessione if x not in da_confermare]
        da_confermare = sorted(da_confermare + dubbi, key=lambda x: voci.index(x["codice"]))
        # le voci si numerano come in questo messaggio, a cui va la risposta, con il numero che avevano nel messaggio
        # di prima accanto: la risposta alla conferma si legge sui numeri della conferma, e una voce chiamata con il
        # numero di prima prenderebbe il «sì» detto a un'altra
        numeri = {c: n for n, c in enumerate(voci, 1)}
        qui = {x["codice"]: k for k, x in enumerate(da_confermare, 1)}
        def detta(c: str) -> str:
            return (f"Per questa voce (la {numeri[c]} del messaggio di prima)" if len(da_confermare) == 1
                    else f"Per la voce {qui[c]} (la {numeri[c]} del messaggio di prima)")
        righe_c = ["Hai scritto «" + " ".join(testo.split()) + "».", ""]
        if dubbi:
            righe_c += ["Non so con certezza a quale voce va ogni parte della risposta: non registro niente prima "
                        "che tu confermi.", ""]
        def porta_proposta(c: str) -> bool:
            # una proposta costruita dalla nota, o una del registro con il prima e il dopo: leggi applica la correzione
            # al «sì» (esito correggi), e la conferma lo dice
            r = reg.get(c[2:]) if c.startswith("p:") else None
            return c in (m.get("proposte") or {}) or bool(r and r.get("prima") and r.get("dopo"))
        righe_c += [f"{detta(x['codice'])} registro «sì»"
                    + (": approvi la correzione proposta." if porta_proposta(x["codice"])
                       else ": il .md è giusto, e non la lettera che porta il testo del PDF."
                       if x["codice"] in (m.get("lettere") or []) else ": il .md è giusto.") for x in da_confermare]
        righe_c += ["", "Rispondi «sì» per confermare, oppure dimmi che cosa non va"
                    + (", voce per voce, con il numero di questo messaggio." if len(da_confermare) > 1 else ".")]
        t_c = "\n".join(righe_c)
        codici_c = [x["codice"] for x in da_confermare]
        imp_c = hashlib.sha256("\n".join(codici_c + [t_c]).encode("utf-8")).hexdigest()[:12]
        prop_c = {c: i for c, i in (m.get("proposte") or {}).items() if c in codici_c}
        with open(messaggi_del(d), "a", encoding="utf-8") as h:
            h.write(json.dumps({"impronta": imp_c, "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                                "voci": codici_c, "ritagli": [], "proposte": prop_c, "messaggio": t_c,
                                "da": impronta},
                               ensure_ascii=False) + "\n")
        conferma = {"impronta": imp_c, "messaggio": t_c}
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
    print(json.dumps({"registrate": registrate, "saltate": saltate, "alla_sessione": alla_sessione,
                      "da_richiedere": da_richiedere,
                      "conferma": conferma, "senza_ragione": senza_ragione, "ragione": ragione},
                     ensure_ascii=False, indent=1))
    return 0


def intorno_del_pezzo(riga: str, pezzo: str, largo: int = 40) -> dict | None:
    """Il testo della riga del .md prima e dopo il pezzo, fino a largo caratteri per lato e tagliato fra due parole, con
    «…» dove la riga continua: la pagina del controllo ci mette in mezzo il testo che la persona scrive, e le mostra che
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


NON_PRESENTE = "(non presente)"


def mezza_pagina(d: "Doc", doc, r: dict) -> tuple[str | None, Path]:
    """Il ritaglio di un punto il cui testo il .md non porta: la meta' della pagina dove sta il punto, larga quanto la
    pagina. Un testo che manca e' spesso una testata, un piede o un numero di pagina, e lo si riconosce solo dal posto:
    un ritaglio stretto non lo mostra. La meta' e' quella della scatola del punto; senza scatola, la pagina intera.
    Restituisce «sopra», «sotto» o «pagina», e il file scritto."""
    import revisione as RV
    out = d.raw / f"verifica-ritagli{d.suf}" / f"{r['id']}-segno.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img = doc[int(r["pagina"]) - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size
    scatola = scatola_del_punto(d, r)
    if scatola is None:
        img.save(out)
        return "pagina", out
    sopra = (scatola[1] + scatola[3]) / 2 < 0.5
    img.crop((0, 0, W, H // 2) if sopra else (0, H // 2, W, H)).save(out)
    return ("sopra" if sopra else "sotto"), out


def segno_del_punto(d: "Doc", doc, cache: dict, r: dict) -> tuple[str | None, Path]:
    """Il ritaglio di un punto aperto, <id>-segno.png, con i segni in tre livelli: «punto», il giallo sul pezzo che la
    domanda mostra e la riga rossa sotto i soli caratteri che la nota dichiara; «pezzo», quando li' il programma non
    li ritrova, la riga rossa sotto tutto cio' che il pezzo del PDF ha di diverso dal .md; «zona», il solo giallo,
    quando nessuna riga rossa si puo' mettere, e «posti» quando il pezzo sta in piu' posti della zona che ne' la
    scatola del punto ne' il .md distinguono, e il segno non ne sceglie uno. None quando la zona del punto non si
    ritrova nella pagina, e il file non si scrive. Con una proposta il livello e' uno solo: la riga rossa sotto cio'
    che la proposta cambia. Il pezzo si cerca nella scatola del punto, quando la verifica l'ha scritta."""
    import revisione as RV
    nel_pdf, nel_md = differenza(r)
    con_proposta = bool(r.get("prima") and r.get("dopo"))
    out = d.raw / f"verifica-ritagli{d.suf}" / f"{r['id']}-segno.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    scatola = scatola_del_punto(d, r)
    stretto = r if con_proposta else dict(r, prima=nel_md, dopo=per_il_segno(nel_pdf, nel_md, r.get("nota") or ""))
    livelli = [("punto", stretto)] + ([] if con_proposta else [("pezzo", dict(r, prima=nel_md, dopo=nel_pdf))])
    segnato = None
    for livello, segno in livelli:
        come = RV.ritaglia(doc, cache, segno, out, scatola=scatola, un_posto=True)
        if come == "sul punto":
            return livello, out
        if come:
            segnato = "posti" if come == "piu' posti" or segnato == "posti" else "zona"
    return segnato, out


def ritaglio_dei_giudici(d: "Doc", doc, cache: dict, c: dict, reg: dict, out: Path) -> tuple[bool, str, str] | None:
    """Il ritaglio di una chiusura dei giudici del campione, scritto in out: se si e' scritto, la frase che dice come
    e' segnato, e il testo da mostrare. Lo fa taratura.ritaglio_della_chiusura, come per la pagina della taratura, che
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
        scritto, frase = T.ritaglio_della_chiusura(doc, cache, v, out, Path(appoggio),
                                                   T.zone_del_documento(d.dir, d.nome or "", {}), margine=3.3,
                                                   simboli=T.simboli_del_documento(d.dir, d.nome or "", {}))
    return scritto, frase, v["mostra"]


def frase_del_segno(segnato: str | None, r: dict, ritaglio: str | None) -> str:
    """Che cosa il ritaglio di un punto mostra e dove guardare, per il livello del segno; senza un livello, che cosa
    la voce mostra davvero: il ritaglio del file del controllo, scritto da prepara, o nessun ritaglio. Quando la riga
    rossa non c'e', la frase nomina la parola da guardare."""
    nel_pdf, nel_md = differenza(r)
    if r.get("prima") and r.get("dopo"):
        mia, altra = parole_che_cambiano(r["prima"], r["dopo"])
        parola = f"«{mia or r['prima']}»" + (f" (nella correzione «{altra}»)" if altra else "")
    else:
        mia, altra = parole_che_cambiano(nel_md, nel_pdf)
        parola = f"«{mia or nel_md}»" + (f" (nel PDF «{altra}»)" if altra else "")
    if segnato == "sopra":
        return "Il ritaglio è la metà di sopra della pagina: guarda se il testo è una testata, che nel .md non va."
    if segnato == "sotto":
        return "Il ritaglio è la metà di sotto della pagina: guarda se il testo è un piè di pagina, che nel .md non va."
    if segnato == "pagina":
        return "Il ritaglio è la pagina intera: guarda dove sta il testo, se in testa o in fondo alla pagina."
    if segnato == "punto":
        return "Nel ritaglio il giallo segna il tratto da leggere, e la riga rossa sta sotto il punto."
    if segnato == "pezzo":
        return ("Nel ritaglio il giallo segna il tratto da leggere, e la riga rossa sta sotto il pezzo che contiene il "
                "punto.")
    if segnato == "zona":
        return (f"Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché il programma non ha "
                f"potuto segnare il punto: guarda {parola}.")
    if segnato == "posti":
        return (f"Nel ritaglio il giallo segna il tratto da leggere; la riga rossa non c'è, perché {parola} compare "
                f"più volte nel tratto e il programma non sa quale sia il punto: guarda quella della riga del .md.")
    if ritaglio and Path(ritaglio).is_file():
        return (f"Il programma non ha potuto segnare il punto: il ritaglio è quello del file del controllo, scritto da "
                f"prepara. Cerca {parola} nella zona mostrata.")
    return (f"Il programma non ha potuto segnare il punto, e il ritaglio non c'è: cerca {parola} a pagina "
            f"{r.get('pagina') or '?'} del PDF.")


def voci_da_chiedere(d: "Doc") -> list[dict]:
    """Le voci del file del controllo che non hanno ancora una risposta, nell'ordine del file, con cio' che serve a
    chiederle: il codice, la parte, il ritaglio da mostrare prima della finestra, e la finestra gia' composta."""
    _, testo = leggi_testo(d.file)
    # un file del controllo scritto prima puo' portare in A un punto che ora ha una correzione dei giudici: quel punto
    # si chiede nella parte D della pagina, e qui non si chiede
    in_d = {f"p:{i}" for i in punti_della_revisione(d)}
    blocchi = [b for b in blocchi_del_file(testo) if codice_del_blocco(b) not in in_d]
    reg = {r["id"]: r for r in registro_del(d.f("registro")).righe}
    # dopo un «no» senza simbolo la domanda e' senza proposta, come nel file del controllo
    sim = {chiave_simbolo(r): riga_senza_proposta(r) if simbolo_del_capitolo(r, d.nome or "-") == "" else r
           for r in (leggi_csv(d.simboli)[1] if d.simboli.exists() else [])}
    cam = {r["id"]: r for r in (leggi_csv(d.f("campione"))[1] if d.f("campione").exists() else [])}
    doc, cache, voci = None, {}, []
    totale = sum(1 for b in blocchi if re.search(r"\[[psc]:[^\]]+\]", b.split("\n", 1)[0]))
    # un ritaglio che non si rifa' si dice, con la voce e l'errore, sull'uscita degli errori: l'uscita normale di
    # domande e' il JSON delle voci. Le librerie che mancano si dicono una volta sola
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

    # i ritagli dei caratteri del PDF si rifanno tutti insieme, con una sola lettura delle pagine
    in_attesa = [m.group(1) for b in blocchi for m in [re.search(r"\[s:([^\]]+)\]", b.split("\n", 1)[0])]
                 if m and m.group(1) in sim and not risposta_del_blocco(b)]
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
        nome = testa.split(" — ")[0].strip()
        immagini = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", blocco)
        ritaglio = str(LAVORO / immagini[0]) if immagini else None
        posto = f"{nome}, {len(voci) + 1} delle {totale} voci"
        chiedi = "Scrivi il testo che vedi sulla pagina."
        # cio' che la pagina del controllo mostra della voce: il testo del .md, la proposta se c'e', la domanda corta
        # e il posto; la pagina dice «È corretto» alla stessa domanda della finestra
        trovato = re.search(r"!\[pagina (\d+)\]", blocco)
        pag, riga_md, mostra, proposta, breve, nota_posto = (trovato.group(1) if trovato else ""), None, "", None, "", ""
        intorno, in_formula, dove, simbolo, d0 = None, False, "", "", ""
        gia_detto: list[str] = []
        # la voce come la chat la disegna: il tratto del .md e, se c'e', quello con la proposta (da_disegnare)
        chat_md: list[str] = []
        chat_proposta: list[str] = []
        latex = latex_proposta = md_parole = proposta_parole = intorno_parole = attorno = None
        if parte == "p" and chiave in reg:
            r = reg[chiave]
            nel_pdf, nel_md = differenza(r)
            con_proposta = bool(r.get("prima") and r.get("dopo"))
            pag, riga_md = r.get("pagina") or pag, (riga_del_md(d, r) or (None,))[0]
            mostra, proposta = (r["prima"], r["dopo"]) if con_proposta else (nel_md, None)
            # la riga come la legge leggi, e il pezzo che rispondi mette nella correzione: l'anteprima della pagina
            riga_intera = (riga_del_md(d, r) or (0, ""))[1] or r.get("md") or ""
            intorno = intorno_del_pezzo(riga_intera, mostra)
            # dove sta il pezzo dice in che forma leggi scrive gli apici e i pedici a parole: l'anteprima la rifa'
            in_formula = pezzo_in_formula(riga_intera, mostra, r.get("tipo") or "")
            pezzo_chat = pezzo_del_punto(d, r)
            chat_md = da_disegnare(tratto_leggibile(riga_del_pezzo(d, r, pezzo_chat), pezzo_chat, r.get("tipo") or "",
                                                    anche_senza_formule=True))
            riga_p = riga_del_pezzo(d, r, r["prima"]) if con_proposta else ""
            if con_proposta and riga_p.count(r["prima"]) == 1:
                # con una proposta, il .md e la proposta segnano le sole cose che cambiano
                k = riga_p.index(r["prima"])
                (p0, p1), (q0, q1) = cio_che_cambia(r["prima"], r["dopo"])
                chat_md = da_disegnare(tratto_leggibile(riga_p, r["prima"], r.get("tipo") or "",
                                                        anche_senza_formule=True, segno=(k + p0, k + p1)))
                chat_proposta = da_disegnare(tratto_leggibile(riga_p.replace(r["prima"], r["dopo"], 1), r["dopo"],
                                                              r.get("tipo") or "", anche_senza_formule=True,
                                                              segno=(k + q0, k + q1)))
            # la formula che la pagina disegna sopra il testo: il pezzo del .md, e il dopo della proposta; in una voce
            # di formula senza proposta il pezzo mostrato e' ridotto ai caratteri che si vedono, e si disegna la
            # formula intera che la verifica ha scritto nel registro
            if in_formula:
                senza = (r.get("md") or "") if r.get("tipo") == "formula" else mostra
                latex = latex_da_disegnare(r["prima"] if con_proposta else senza)
                latex_proposta = latex_da_disegnare(r["dopo"]) if con_proposta else None
                # sotto il disegno il testo a parole, e per l'anteprima il tratto della riga a parole attorno al pezzo
                # e il LaTeX attorno al pezzo nella sua formula; md, proposta e intorno restano nella forma del .md,
                # con cui le risposte compongono la correzione. In una voce di formula senza proposta il pezzo
                # mostrato e' gia' ridotto ai caratteri che si vedono, e resta com'e'
                if latex and (con_proposta or r.get("tipo") != "formula"):
                    md_parole = a_parole(mostra)
                    proposta_parole = a_parole(proposta) if con_proposta else None
                    if md_parole is not None:
                        intorno_parole = intorno_del_pezzo(a_parole(riga_intera) or "", md_parole)
                    attorno = formula_attorno(riga_intera, mostra, r.get("tipo") or "")
            breve = "La correzione proposta è giusta?" if con_proposta else "Il .md è corretto?"
            chiedi = f"Scrivi il testo che vedi al posto di «{r['prima'] if con_proposta else nel_md}»."
            # le descrizioni che la persona ha gia' dato a questo punto: la voce le mostra, la piu' recente prima
            gia_detto = [f"Già detto: {x}." if not x.endswith((".", "!", "?")) else f"Già detto: {x}"
                         for x in persona.descrizioni_del_commento(r.get("commento") or "")]
            # i segni nel ritaglio, in tre livelli (segno_del_punto); la frase dice quale, o che cosa si mostra al suo
            # posto
            segnato = None
            if r.get("pagina") and d.pdf.exists():
                try:
                    import pypdfium2 as pdfium
                    doc = doc or pdfium.PdfDocument(str(d.pdf))
                    if NON_PRESENTE in (r.get("md") or "") and not con_proposta:
                        segnato, out = mezza_pagina(d, doc, r)
                    else:
                        segnato, out = segno_del_punto(d, doc, cache, r)
                    if segnato:
                        ritaglio = str(out)
                except Exception as e:  # noqa: BLE001 - si dice con l'avviso, e la frase dice il ritaglio mostrato
                    avvisa(nome, e)
            dove = frase_del_segno(segnato, r, ritaglio)
            solo = re.findall(r"solo nel (PDF|\.md): '([^']*)'", r.get("nota") or "")
            simbolo = (" Il punto: " + ", ".join(f"nel {chi_} «{c}»" for chi_, c in solo if c.strip()) + ".") if solo else ""
            if con_proposta:
                domanda = (f"Nel .md: «{r['prima']}». Correzione proposta: «{r['dopo']}».{simbolo} {dove} "
                           f"La correzione è giusta?")
                si = "Approvo la correzione proposta: entra nel .md."
            else:
                domanda = f"Nel .md: «{nel_md}».{simbolo} {dove} Il .md è corretto?"
                si = "Il .md è giusto com'è."
            if NON_PRESENTE in (r.get("md") or "") and not con_proposta:
                # «È corretto» vuol dire qui che il .md fa bene a non portare quel testo: la domanda lo dice, e il campo
                # del testo chiede che cosa deve entrare
                testo_pdf = re.sub(r"[□\s]+", " ", r.get("pdf") or "").strip()
                breve = (f"Il testo del PDF «{testo_pdf}» manca nel .md. È una testata, un piè di pagina o un numero "
                         f"di pagina, che nel .md non vanno?")
                domanda = f"{breve} {dove}"
                si = "Sì: il .md fa bene a non portarlo."
                chiedi, mostra = "Scrivi il testo che deve stare nel .md.", NON_PRESENTE
        elif parte == "s" and chiave in sim:
            # (la maiuscola alla sola prima lettera: capitalize() renderebbe minuscolo anche il simbolo, «Δ» in «δ»)
            d0 = domanda_simbolo(sim[chiave])
            if chiave in rifatti:
                ritaglio = str(d.raw / f"simboli-ritagli{d.suf}" / Path(rifatti[chiave][1]).name)
                dove = "Nel ritaglio il giallo segna la parola, e la riga rossa sta sotto il carattere."
            elif ritaglio and Path(ritaglio).is_file():
                dove = ("Il programma non ha rifatto il ritaglio: è quello del file del controllo, scritto da prepara, "
                        "con il carattere segnato in rosso.")
            else:
                dove = "Il ritaglio non c'è: il carattere si cerca nel PDF."
            domanda, si = d0[:1].upper() + d0[1:] + " " + dove, "Il simbolo è quello."
            chiedi = "Scrivi il simbolo che vedi."
            mostra, breve = sim[chiave].get("vale") or "", d0[:1].upper() + d0[1:]
            # in un libro un simbolo confermato torna con un esempio in ogni altro capitolo, dove puo' valere un altro
            nota_posto = (f"{sim[chiave].get('occorrenze') or '?'} volte nel documento · "
                          + ("la risposta vale per questo capitolo; negli altri il carattere torna con un esempio"
                             if d.nome else "la risposta vale per tutto il documento"))
        elif parte == "c" and chiave in cam:
            c = cam[chiave]
            # il ritaglio del campione e' la zona della pagina che porta la frase, cercata sulle sue lettere, come la
            # zona di un punto, con la frase in giallo e senza la riga rossa. Se la frase non si ritrova su una pagina
            # sola - una frase di un paragrafo che va da una pagina all'altra - il ritaglio e' quello della verifica,
            # campione-ritagli/<id>.png, come nel file scritto da prepara: di un paragrafo a cavallo ha i due pezzi,
            # con la frase in giallo dove si ritrova. Solo se quello manca, la pagina intera, e la domanda lo dice
            trovata, dei_giudici = None, None
            della_verifica = d.raw / f"campione-ritagli{d.suf}" / f"{chiave}.png"
            if c.get("pagina") and d.pdf.exists():
                try:
                    import pypdfium2 as pdfium
                    import revisione as RV
                    doc = doc or pdfium.PdfDocument(str(d.pdf))
                    out = d.raw / f"campione-ritagli{d.suf}" / f"{chiave}-zona.png"
                    out.parent.mkdir(parents=True, exist_ok=True)
                    # una chiusura dei giudici e' un pezzo di poche parole: cercato da solo nella pagina cade su
                    # un'altra occorrenza. Il suo ritaglio e' quello che la taratura fa per la stessa cosa
                    if c.get("tipo") == TIPO_GIUDICI:
                        dei_giudici = ritaglio_dei_giudici(d, doc, cache, c, reg, out)
                    if dei_giudici and dei_giudici[0]:
                        ritaglio = str(out)
                    else:
                        dei_giudici = None
                        # una formula non si cerca: di lei restano poche lettere e cifre, le stesse di una formula
                        # vicina sulle stesse grandezze, e la zona cadrebbe sull'altra. Il suo ritaglio e' quello della
                        # verifica, la zona su cui la formula e' stata confrontata, come nel file scritto da prepara.
                        # La frase si cerca nella sua pagina, poi in quella dopo e in quella prima: una frase che va a
                        # capo da una pagina all'altra il campione la segna sulla pagina dove comincia
                        p0 = int(c["pagina"])
                        for p in () if c.get("tipo") == "formula" else (p0, p0 + 1, p0 - 1):
                            if 1 <= p <= len(doc) and RV.ritaglia(doc, cache, {"pagina": str(p), "pdf": "", "prima": "",
                                                                                "md": frase_visibile(c), "dopo": ""},
                                                                  out):
                                trovata, ritaglio = True, str(out)
                                break
                        else:
                            if della_verifica.is_file():
                                trovata, ritaglio = "verifica", str(della_verifica)
                            else:
                                doc[int(c["pagina"]) - 1].render(scale=RV.SCALA_RITAGLIO).to_pil().convert("RGB").save(out)
                                trovata, ritaglio = False, str(out)
                except Exception as e:  # noqa: BLE001 - si dice con l'avviso, e la frase dice il ritaglio mostrato
                    avvisa(nome, e)
            nel_md_c = frase_mostrata({**c, "nel_md": dei_giudici[2]}) if dei_giudici else frase_mostrata(c)
            if dei_giudici:
                dove = dei_giudici[1]
            elif c.get("tipo") == "formula" and trovata == "verifica":
                dove = "Il ritaglio è la zona della formula, quella su cui la verifica l'ha confrontata, senza segni."
            elif c.get("tipo") == "formula" and trovata is False:
                dove = ("Il ritaglio della formula non c'è: è la pagina intera, senza segni. Cerca la formula nella "
                        "pagina.")
            elif trovata == "verifica":
                dove = ("Il programma non ha ritrovato la frase in una pagina sola: il ritaglio è quello della verifica. "
                        "Un paragrafo che va da una pagina all'altra ha due pezzi, separati da una riga tratteggiata, "
                        "con la frase in giallo dove si ritrova; altrimenti cerca la frase nella zona mostrata.")
            elif trovata:
                dove = "Nel ritaglio il giallo segna la frase."
            elif trovata is False:
                dove = "Il programma non ha ritrovato la frase nella pagina: il ritaglio è la pagina intera, senza segni."
            elif ritaglio and Path(ritaglio).is_file():
                dove = ("Il programma non ha potuto rifare il ritaglio: è quello del file del controllo, scritto da "
                        "prepara. Cerca la frase nella zona mostrata.")
            else:
                dove = f"Il ritaglio non c'è: cerca la frase a pagina {c.get('pagina') or '?'} del PDF."
            domanda = f"Nel .md: «{nel_md_c}». {dove} È come nel ritaglio?"
            si = "Il .md dice ciò che il ritaglio mostra."
            pag, mostra, breve = c.get("pagina") or pag, nel_md_c, "È come nel ritaglio?"
            # una formula del campione si disegna sopra la sua lettura a parole
            if c.get("tipo") == "formula":
                latex = latex_da_disegnare(c.get("nel_md", ""))
            # nel campione la domanda e' «e' uguale?»: non c'e' un punto da segnare, e la frase si mostra senza rosso
            chat_md = [latex] if latex else da_disegnare(tratto_leggibile(c.get("nel_md") or "", c.get("nel_md") or "",
                                                                          "", anche_senza_formule=True, segno=(0, 0)))
            riga_md = int(c["riga"]) if (c.get("riga") or "").isdigit() else None
        else:
            domanda, si = "Questa voce non ha più la sua riga: il .md è corretto?", "È giusto com'è."
            breve = "Questa voce non ha più la sua riga: il .md è corretto?"
        senza_proposta = parte == "s" and chiave in sim and not sim[chiave].get("vale")
        if senza_proposta:
            breve = d0[:1].upper() + d0[1:] + " Il PDF non dice quale sia."
        dove_pag = ", ".join(x for x in [f"p. {pag}" if pag else "", f"riga {riga_md} del .md" if riga_md else ""] if x)
        per_la_pagina = {
            # una voce del campione che viene dai giudici lo dice: la persona sa che guarda un punto che nessuno ha visto
            "parte": ("C · campione · chiusura dei giudici" if parte == "c" and chiave in cam
                      and cam[chiave].get("tipo") == TIPO_GIUDICI
                      else {"p": "A · punto aperto", "s": "B · carattere del PDF", "c": "C · campione"}[parte]),
            "md": mostra, "proposta": proposta, "domanda": breve, "intorno": intorno,
            # la riga sopra il campo del testo: in una voce di formula dice il pezzo a parole, come la pagina lo mostra
            "chiedi": f"Scrivi il testo che vedi al posto di «{md_parole}»." if md_parole else chiedi,
            "in_formula": in_formula,
            # sotto il ritaglio: come e' segnato e dove guardare, e i caratteri del punto
            "dove": dove, "simbolo": simbolo.strip(),
            "posto": " · ".join(x for x in [dove_pag, nota_posto] if x),
            "ha_corretto": not senza_proposta,
            # che cosa succede con «descrivo il problema», che cambia da una parte all'altra
            "descrivo_dice": DESCRIVO_DICE[parte],
            # le descrizioni gia' date al punto, fra gli avvisi della voce
            **({"avvisi": gia_detto} if gia_detto else {}),
            # nelle sole voci di formula, il LaTeX che la pagina disegna sopra il testo e sopra la proposta
            **({"latex": latex} if latex else {}),
            **({"latex_proposta": latex_proposta} if latex_proposta and proposta else {}),
            # e il testo a parole, con cio' che l'anteprima usa per mostrare la formula che verra'
            **({"md_parole": md_parole, "intorno_parole": intorno_parole} if md_parole is not None else {}),
            **({"proposta_parole": proposta_parole} if proposta_parole is not None else {}),
            **({"formula_attorno": attorno} if attorno else {})}
        if senza_proposta:
            domanda = d0[:1].upper() + d0[1:] + " Il PDF non dice quale sia. " + dove
            voci.append({
                "voce": nome, "codice": f"{parte}:{chiave}", "posto": posto, "ritaglio": ritaglio,
                "per_la_pagina": per_la_pagina,
                "finestra": {"header": nome[:12], "question": domanda, "multiSelect": False, "options": [
                    {"label": "Scrivo il simbolo che vedo", "description": "Poi scrivi il simbolo, o le lettere, che vedi."},
                    {"label": "Non è un carattere del testo", "description": "Per esempio un segno grafico: resta come commento."}]},
                "risposte": {
                    "Scrivo il simbolo che vedo": ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito",
                                                   "sbagliato", "--testo", "<il simbolo che la persona vede>"],
                    "Non è un carattere del testo": ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito",
                                                     "commento", "--testo", "non è un carattere del testo"],
                    "altro": ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito", "commento",
                              "--testo", "<le parole della persona>"]}})
            continue
        voci.append({
            "voce": nome, "codice": f"{parte}:{chiave}", "posto": posto, "ritaglio": ritaglio,
            "per_la_pagina": per_la_pagina,
            # per la chat: le righe da disegnare, ognuna fra «$$», del .md e della proposta; la nota del registro; il
            # tipo, che dice se la voce si chiede in gruppo
            "da_disegnare": chat_md, "proposta_da_disegnare": chat_proposta,
            "tipo": ((reg[chiave].get("tipo") if parte == "p" and chiave in reg else
                      cam[chiave].get("tipo") if parte == "c" and chiave in cam else "") or ""),
            "nota": (reg[chiave].get("nota") or "") if parte == "p" and chiave in reg else "",
            "finestra": {"header": nome[:12], "question": " ".join([domanda, *gia_detto]), "multiSelect": False,
                         "options": [
                {"label": CORRETTO, "description": si},
                {"label": SBAGLIATO, "description": "Poi scrivi nella chat il testo che vedi sulla pagina."},
                {"label": DESCRIVO, "description": "Poi scrivi nella chat che cosa non va. " + DESCRIVO_DICE[parte]},
                {"label": MESSAGGIO, "description": "Poi scrivi nella chat il messaggio; la voce ti viene riproposta."}]},
            # dopo «È sbagliato, riscrivo» la sessione scrive alla persona la riga «chiedi», e il testo che la persona
            # scrive nella chat va in --testo; dopo «descrivo il problema» la riga «chiedi_dopo_descrivo», e le parole
            # della persona vanno in --testo; dopo «Messaggio per la chat» la sessione risponde e ripropone la voce,
            # senza registrare
            "chiedi_dopo_sbagliato": chiedi,
            "chiedi_dopo_descrivo": CHIEDI_DESCRIZIONE,
            "risposte": {
                CORRETTO: ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito", "corretto"],
                SBAGLIATO: ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito", "sbagliato",
                            "--testo", "<il testo che la persona scrive nella chat>"],
                DESCRIVO: ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito", "descritto",
                           "--testo", "<le parole con cui la persona descrive il problema>"],
                MESSAGGIO: None,
                "altro": ["rispondi", str(d.pdf), "--codice", f"{parte}:{chiave}", "--esito", "sbagliato",
                          "--testo", "<il testo scritto nel campo Altro>"]}})
    return voci


# come la sessione porta le voci alla persona, in chat: cio' che va in chat lo scrive il programma, e la sessione lo
# incolla; la persona non legge il LaTeX, e niente entra nel .md che lei non abbia visto disegnato e approvato
COME_SI_CHIEDE = (
    "Il controllo si fa in chat, un messaggio per volta, e ogni messaggio lo scrive il programma. 1. controllo.py "
    "messaggio <pdf>: si mandano alla persona i file di «ritagli», nell'ordine, da vedere nella conversazione, e poi si "
    "incolla «messaggio» com'e', senza cambiare, togliere o aggiungere niente. 2. Le parole della persona, com'erano, "
    "vanno a controllo.py risposta <pdf> --impronta <impronta del messaggio> --testo \"<parole>\", che registra da se' "
    "i «sì»; se risposta porta «conferma», se ne incolla «messaggio» com'e', e le parole della persona a quel messaggio "
    "vanno a risposta con la sua impronta; se risposta porta «ragione», le voci a cui un «sì» da solo non basta, se ne "
    "incolla «messaggio» com'e', e le parole della persona a quel messaggio vanno a risposta con la sua impronta. "
    "3. Ogni voce di «alla_sessione» porta le parole della persona: la sessione ne scrive il testo nuovo del "
    "pezzo nella forma del .md, LaTeX compreso, in un file con il suo strumento di scrittura, e lancia controllo.py "
    "anteprima <pdf> --codice <codice> --file <quel file>; incolla «messaggio» dell'anteprima com'e'; al «sì» della "
    "persona lancia il comando di «risposta» dell'anteprima, che registra il testo dall'impronta senza riscriverlo. Se "
    "la persona dice di no, si torna al passo 3 con le sue parole nuove; se le sue parole non dicono una correzione, si "
    "registra con --esito descritto e le sue parole. Le voci di «da_richiedere» non hanno avuto una risposta: non si "
    "fa niente, e tornano con il messaggio dopo. 4. Si torna al passo 1, finche' messaggio dice che il controllo e' "
    "finito. Non si scrive alla persona LaTeX o una formula fuori dai messaggi del programma; non si risponde al posto "
    "della persona; la sessione non legge il .md intero e non tocca un file a mano.")


def domande_controllo(d: "Doc") -> int:
    # cio' che serve alla sola pagina del controllo non entra nella finestra
    voci = [{k: v for k, v in voce.items() if k != "per_la_pagina"} for voce in voci_da_chiedere(d)]
    print(json.dumps({"file": str(d.file), "da_chiedere": len(voci), "come_si_chiede": COME_SI_CHIEDE,
                      "voci": voci}, ensure_ascii=False, indent=1))
    return 0


def rispondi_controllo(d: "Doc", codice: str, esito: str, testo: str | None, sostituisci: bool) -> int:
    """Scrive nel file del controllo la risposta della persona alla voce: «ok» per «È corretto», il suo testo per «È
    sbagliato» - fra apici inversi se e' un carattere del PDF, come leggi lo riconosce -, «descritto: » con le sue
    parole per «È sbagliato, descrivo il problema», e «commento: » con le sue parole per il campo libero. Non scrive su
    una voce che ha gia' una risposta, salvo con --sostituisci."""
    if esito == "ritira":
        # la persona cambia idea prima che leggi registri: la voce torna senza risposta, e si richiede
        sostituisci = True
    elif esito != "corretto" and not (testo or "").strip():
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
        tmp = d.file.with_name(d.file.name + ".tmp")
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


# La pagina del controllo: un file HTML che la sessione pubblica come artifact, una voce per schermata, con le due
# risposte, il campo di una riga per il testo che la persona vede e la nota facoltativa. Le risposte restano nella base
# dati dell'artifact; la sessione le legge e le passa a rispondi-pagina, che le scrive nel file del controllo con la
# logica di rispondi. La nota non ha una forma nel file del controllo: dopo **Risposta:** leggi prende ogni riga fino
# alla voce dopo come risposta, e una nota li' diventerebbe parte della correzione.
MODELLO_PAGINA = QUI / "pagina_controllo.html"
SEGNAPOSTO_VOCI = "/*VOCI DEL CONTROLLO*/"
# il tipo che verifica.py scrive nel campione per una chiusura dei giudici (Verifica.TIPO_GIUDICI): qui senza caricare
# la verifica, che la pagina non chiede
TIPO_GIUDICI = "chiusura dei giudici"
# un artifact pubblicato regge 16 MB: il margine resta a chi lo pubblica
MASSIMO_PAGINA = 15 * 1024 * 1024
# che cosa fa la sessione con la pagina scritta: pagina lo stampa, e la sessione non deve indovinarlo
COME_SI_PUBBLICA = ("Si pubblica il file come artifact con capabilities: {{db: {{}}, comments: {{}}}} e lo si apre alla "
                    "persona; non si risponde al posto suo. Quando arriva il commento «CONTROLLO FINITO», o la persona "
                    "scrive «fatto» in chat, si legge la raccolta «risposte» della base dati dell'artifact, la si scrive "
                    "in un file JSON come lista di {{codice, esito, testo, nota}} - la nota, facoltativa, com'e' nel "
                    "documento, anche vuota -, e si lancia controllo.py rispondi-pagina {pdf}{nome} --file <quel file> "
                    "--chi <nome>: le risposte della parte D, le correzioni da confermare, entrano subito nel registro a "
                    "nome della persona, come con revisione.py rispondi, e senza --chi si rifiutano. "
                    "Le note della persona rispondi-pagina le stampa: si leggono, e non sono correzioni. Poi leggi, come "
                    "sempre: controllo.py leggi {pdf}{nome} --chi <nome>.")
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


def pagina_controllo(d: "Doc") -> int:
    # le correzioni dei giudici: revisione.py prepara scrive l'elenco e i ritagli, e le voci senza risposta vanno
    # nella parte D, dopo i punti aperti. Se prepara o le voci si fermano, la pagina non si scrive: senza, A non saprebbe
    # quali punti lasciare alla parte D
    import revisione as RV
    if RV.prepara_per_la_pagina(d) != 0:
        print("CONTROLLO - le correzioni da confermare, della parte D, non si preparano: niente scritto")
        return 1
    voci_d = RV.voci_della_pagina(d)
    if voci_d is None:
        print("CONTROLLO - le correzioni da confermare, della parte D, non si leggono: niente scritto")
        return 1
    # una voce D che e' una formula porta il prima e il dopo a parole: la pagina li disegna dal LaTeX del .md, che sta
    # nell'elenco di prepara; il dopo si disegna solo se anche lui e' una formula intera
    elenco = {RV.codice_della_voce(e): e for e in (RV.leggi_elenco(d) or ([], None))[0]}
    for v in voci_d:
        e = elenco.get(v["codice"])
        if not (e and v.get("in_formula")):
            continue
        latex = latex_da_disegnare(e["prima"])
        latex_proposta = latex_da_disegnare(e["dopo"]) if RV.formula_intera(e["dopo"]) else None
        if latex:
            v["latex"] = latex
        if latex_proposta:
            v["latex_proposta"] = latex_proposta
    voci = voci_da_chiedere(d)
    nella_pagina = [dict(v["per_la_pagina"], codice=v["codice"], id=id_del_documento(v["codice"]), voce=v["voce"],
                         immagine=immagine_incorporata(v["ritaglio"])) for v in voci]
    dopo_a = next((k for k, v in enumerate(voci) if not v["codice"].startswith("p:")), len(voci))
    nella_pagina[dopo_a:dopo_a] = [
        dict({k: x for k, x in v.items() if k != "ritaglio"}, id=id_del_documento(v["codice"]),
             immagine=immagine_incorporata(v["ritaglio"])) for v in voci_d]
    # le tabelle con cui livelli_nel_md scrive nel testo gli apici e i pedici a parole: l'anteprima usa le stesse
    dati = {"documento": d.dir.name + (f" / {d.nome}" if d.nome else ""), "nel_testo": NEL_TESTO, "voci": nella_pagina}
    # dentro <script> un «</script>» del testo chiuderebbe il blocco: ogni «<» si scrive come escape di JSON. E cosi' il
    # carattere di sostituzione, che un .md porta dove il convertitore ha scritto un carattere rotto: chi pubblica la
    # pagina rifiuta un file che lo contiene, e scritto come escape i dati che la pagina legge restano gli stessi
    blocco = json.dumps(dati, ensure_ascii=False).replace("<", "\\u003c").replace(chr(0xFFFD), "\\ufffd")
    modello = MODELLO_PAGINA.read_text(encoding="utf-8")
    if modello.count(SEGNAPOSTO_VOCI) != 1:
        print(f"CONTROLLO - {MODELLO_PAGINA.name} non porta una volta sola il segnaposto {SEGNAPOSTO_VOCI}")
        return 1
    pagina = modello.replace(SEGNAPOSTO_VOCI, blocco)
    dimensione = len(pagina.encode("utf-8"))
    out = d.raw / f"pagina-controllo{d.suf}.html"
    if dimensione > MASSIMO_PAGINA:
        print(f"CONTROLLO - la pagina sarebbe di {dimensione / 1048576:.1f} MB, oltre i 15 MB che si pubblicano: "
              f"niente scritto in {out}")
        return 1
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_bytes(pagina.encode("utf-8"))
    perche = sostituisci_con_attese(tmp, out)
    if perche:
        print(f"CONTROLLO - {perche}")
        return 1
    print(f"{out}\nvoci: {len(nella_pagina)}" + (f", di cui {len(voci_d)} nella parte D" if voci_d else "")
          + f"\ndimensione: {dimensione / 1048576:.2f} MB ({dimensione} byte)")
    print("come si usa: " + COME_SI_PUBBLICA.format(pdf=d.pdf, nome=f" --nome {d.nome}" if d.nome else ""))
    return 0


def rispondi_pagina(d: "Doc", file: Path, chi: str | None = None) -> int:
    """Scrive nel file del controllo le risposte lette dalla base dati della pagina, ognuna con la logica di rispondi.
    Una risposta malformata non ferma le altre; una voce che ha gia' una risposta nel file non si riscrive e non e'
    un errore, perche' la base dati della pagina tiene anche le risposte gia' portate. Il testo della correzione e' il
    solo «testo», su una riga; la nota della persona non va a rispondi, e si stampa accanto al codice. Le risposte della
    parte D, con il codice «r:…», vanno a revisione.py, che le registra con la logica del suo rispondi, a nome di chi;
    una risposta di A a un punto che ha una correzione dei giudici, da una pagina scritta prima, si rifiuta."""
    try:
        risposte = json.loads(file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"CONTROLLO - {file} non si legge come JSON: {e}")
        return 1
    if not isinstance(risposte, list):
        print(f"CONTROLLO - {file} deve portare una lista di risposte {{codice, esito, testo, nota}}")
        return 1
    _, t = leggi_testo(d.file)
    nel_file = {m.group(1) for b in blocchi_del_file(t) for m in [re.search(r"\[([psc]:[^\]]+)\]", b.split("\n", 1)[0])]
                if m}
    import revisione as RV
    in_d = punti_della_revisione(d)
    registrate, gia, rifiutate, note, per_revisione = [], [], [], [], []
    for n, r in enumerate(risposte, 1):
        if not isinstance(r, dict):
            rifiutate.append((f"risposta {n}", "non e' un oggetto {codice, esito, testo, nota}"))
            continue
        codice, esito_, testo, nota = str(r.get("codice") or ""), r.get("esito"), r.get("testo"), r.get("nota")
        testo = testo if isinstance(testo, str) else ""
        if isinstance(nota, str) and nota.strip():
            # la nota si dice qualunque cosa accada alla risposta: e' la persona che spiega, e non si perde
            note.append((codice or f"risposta {n}", nota.strip()))
        if nota is not None and not isinstance(nota, str):
            rifiutate.append((codice or f"risposta {n}", "la nota non e' un testo"))
        elif esito_ != "corretto" and len(testo.strip().splitlines()) > 1:
            # il campo del testo e' di una riga: un a capo dice che nel testo e' entrata una spiegazione
            rifiutate.append((codice or f"risposta {n}", "il testo della correzione è su una riga sola: la spiegazione "
                                                         "va nella nota"))
        elif esito_ not in ("corretto", "sbagliato", "descritto", "commento"):
            rifiutate.append((codice or f"risposta {n}", f"esito sconosciuto «{esito_}»"))
        elif esito_ != "corretto" and not testo.strip():
            rifiutate.append((codice, f"«{esito_}» senza il testo"))
        elif codice.startswith("r:"):
            per_revisione.append({"codice": codice, "esito": esito_, "testo": testo,
                                  "nota": nota if isinstance(nota, str) else ""})
        elif codice.startswith("p:") and codice[2:] in in_d:
            rifiutate.append((codice, "il punto ha una correzione da confermare: si risponde alla sua voce della parte D, "
                                      "nella pagina scritta ora"))
        elif codice not in nel_file:
            rifiutate.append((codice or f"risposta {n}", "nel file del controllo non c'e' questa voce"))
        elif codice not in voci_senza_risposta(d, in_d):
            gia.append(codice)
        elif esito_ == "corretto" and not (isinstance(nota, str) and nota.strip()) and lettere_della_voce(d, codice):
            rifiutate.append((codice, SENZA_RAGIONE + ": scrivila nella nota"))
        elif (esito_ == "sbagliato" and codice.startswith("p:")
              and (a_ := anteprima_di(d, codice, testo)).get("non_si_disegna")):
            # come in rispondi: una correzione che il programma non sa disegnare la persona non l'ha vista disegnata,
            # e non si registra a suo nome
            rifiutate.append((codice, f"{a_['perche']}: la correzione non si registra; si scrive come la vuole "
                                      f"nella nota, e torna alla sessione"))
        else:
            uscita = io.StringIO()
            with contextlib.redirect_stdout(uscita):
                rc = rispondi_controllo(d, codice, esito_, testo if esito_ != "corretto" else None, False)
            if rc == 0:
                registrate.append(codice)
            else:
                rifiutate.append((codice, uscita.getvalue().strip().removeprefix(f"CONTROLLO - {codice}: ")))
    # le risposte della parte D: revisione.py le registra con il suo rispondi, e dice che cosa ha scritto
    dette_d, gia_d = [], []
    if per_revisione:
        dette_d, gia_d, rifiutate_d, _ = RV.rispondi_dalla_pagina(d, chi or "", per_revisione)
        registrate += [c for c, _ in dette_d]
        rifiutate += rifiutate_d
    restano = voci_senza_risposta(d, in_d) + (RV.senza_risposta_nella_pagina(d) or [])
    print(f"CONTROLLO - registrate: {len(registrate)}" + (f" ({', '.join(registrate)})" if registrate else ""))
    for codice, detto in dette_d:
        print(f"  {codice}: {detto}")
    if gia:
        print(f"CONTROLLO - gia' con una risposta nel file, non riscritte: {len(gia)} ({', '.join(gia)})")
    if gia_d:
        print(f"CONTROLLO - gia' con una risposta di revisione.py, non riscritte: {len(gia_d)} ({', '.join(gia_d)})")
    print(f"CONTROLLO - rifiutate: {len(rifiutate)}")
    for codice, perche in rifiutate:
        print(f"  {codice}: {perche}")
    print(f"CONTROLLO - restano {len(restano)} voci senza risposta" + (f": {', '.join(restano)}" if restano else ""))
    if note:
        print(f"CONTROLLO - note della persona, che non entrano ne' nel .md ne' nel file del controllo: {len(note)}")
        for codice, nota in note:
            print(f"  {codice}: " + "\n      ".join(nota.splitlines()))
    return 1 if rifiutate else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("azione", choices=["prepara", "leggi", "domande", "rispondi", "anteprima", "messaggio", "risposta",
                                       "pagina", "rispondi-pagina", "correggi",
                                       "campione-libro", "leggi-campione-libro"])
    ap.add_argument("pdf", type=Path, help="il PDF (per campione-libro: la cartella del libro)")
    ap.add_argument("--nome")
    ap.add_argument("--chi")
    ap.add_argument("--codice")
    ap.add_argument("--esito", choices=["corretto", "sbagliato", "descritto", "commento", "ritira"])
    ap.add_argument("--testo")
    ap.add_argument("--sostituisci", action="store_true")
    ap.add_argument("--anteprima", help="per rispondi: l'impronta dell'anteprima mostrata, il cui testo si registra")
    ap.add_argument("--impronta", help="per risposta: l'impronta del messaggio a cui la persona ha risposto")
    ap.add_argument("--file", type=Path, help="per rispondi-pagina: il JSON delle risposte lette dalla pagina")
    ap.add_argument("--prima", help="per correggi: il testo del .md com'e', da cambiare")
    ap.add_argument("--dopo", help="per correggi: il testo che prende il suo posto, anche vuoto")
    ap.add_argument("--prima-file", type=Path, help="per correggi: il prima in un file, con le barre rovesciate intatte")
    ap.add_argument("--dopo-file", type=Path, help="per correggi: il dopo in un file")
    ap.add_argument("--conferma", help="per correggi: l'impronta dell'anteprima che la persona ha approvato")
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
    if a.azione in ("domande", "pagina") and not d.pdf.is_file():
        # senza il PDF i ritagli non si rifanno, e ogni voce mostrerebbe in silenzio quello del file del controllo
        sys.exit(f"non c'e' il PDF {d.pdf}: domande e pagina rifanno i ritagli dal PDF, e vogliono il percorso del PDF "
                 f"del documento")
    if not d.f("registro").exists():
        # un libro ha un registro per sezione, registro-<sezione>.csv: senza --nome non ce n'e' uno solo
        sys.exit(f"non c'e' {d.f('registro')}: verifica.py non ha ancora girato su questo documento, "
                 f"o e' un libro e serve --nome <sezione>")
    if a.azione == "prepara":
        prepara(d)
    elif a.azione == "correggi":
        # la correzione libera si scrive a nome della persona, e solo con la sua conferma all'anteprima
        if not (a.chi or "").strip():
            sys.exit("serve --chi: il nome della persona che approva la correzione")
        if a.conferma:
            sys.exit(conferma_correzione(d, a.chi.strip(), a.conferma))

        def testo_di(file, testo):
            # dal file si toglie la sola fine riga in coda, che un editor aggiunge: gli spazi sono parte del testo
            if not file:
                return testo
            t = file.read_text(encoding="utf-8-sig")
            return t[:-1] if t.endswith("\n") else t
        sys.exit(correggi_controllo(d, a.chi.strip(), testo_di(a.prima_file, a.prima), testo_di(a.dopo_file, a.dopo),
                                    a.codice, a.esito, (a.testo or "").strip()))
    elif a.azione == "anteprima":
        # il testo nuovo si passa meglio in un file, scritto dalla sessione: sulla riga di comando le barre rovesciate
        # del LaTeX si perdono
        testo = a.file.read_text(encoding="utf-8").strip() if a.file else a.testo
        if not (a.codice and testo is not None):
            sys.exit("serve --codice p:… e --file <testo nuovo> (o --testo): il testo che sostituirebbe il pezzo del .md")
        sys.exit(anteprima_controllo(d, a.codice, testo))
    elif a.azione == "messaggio":
        if not d.file.exists():
            sys.exit(f"non c'e' {d.file}: il file del controllo si scrive con prepara")
        sys.exit(messaggio_controllo(d))
    elif a.azione == "risposta":
        if not (a.impronta and a.testo is not None):
            sys.exit("serve --impronta <del messaggio> e --testo \"<le parole della persona, com'erano>\"")
        sys.exit(risposta_controllo(d, a.impronta, a.testo))
    elif a.azione in ("domande", "rispondi", "pagina", "rispondi-pagina"):
        if not d.file.exists():
            sys.exit(f"non c'e' {d.file}: il file del controllo si scrive con prepara")
        if a.azione == "domande":
            sys.exit(domande_controllo(d))
        if a.azione == "pagina":
            sys.exit(pagina_controllo(d))
        if a.azione == "rispondi-pagina":
            if not a.file:
                sys.exit("serve --file: il JSON delle risposte lette dalla pagina")
            sys.exit(rispondi_pagina(d, a.file.resolve(), a.chi))
        if not (a.codice and a.esito):
            sys.exit("serve --codice (per esempio p:3af0a5c3) e --esito corretto|sbagliato|descritto|commento")
        if a.anteprima:
            # il testo che la persona ha visto disegnato, preso dall'anteprima e non riscritto
            testo, perche = testo_dell_anteprima(d, a.codice, a.anteprima)
            if testo is None:
                sys.exit(f"CONTROLLO - {a.codice}: {perche}. Niente scritto")
            sys.exit(rispondi_controllo(d, a.codice, "sbagliato", testo, a.sostituisci))
        if a.esito == "sbagliato" and a.codice.startswith("p:") and (a.testo or "").strip():
            # il testo scritto a mano passa dall'anteprima, come la via messaggio: una correzione che il programma non
            # sa disegnare la persona non la vede, e non si registra a suo nome
            a_ = anteprima_di(d, a.codice, a.testo)
            if a_.get("non_si_disegna"):
                sys.exit(f"CONTROLLO - {a.codice}: {a_['perche']}. Niente scritto: le parole della persona tornano a "
                         f"controllo.py anteprima, o si registrano con --esito descritto")
        if a.esito == "corretto" and lettere_della_voce(d, a.codice):
            if not (a.testo or "").strip():
                sys.exit(f"CONTROLLO - {a.codice}: {SENZA_RAGIONE}, --testo \"...\". Niente scritto")
            print(f"CONTROLLO - {a.codice}: la ragione della persona: {a.testo.strip()}")
        sys.exit(rispondi_controllo(d, a.codice, a.esito, a.testo, a.sostituisci))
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

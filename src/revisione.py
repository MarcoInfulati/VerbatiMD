#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""revisione.py - le correzioni composte dalle letture dei giudici, messe davanti a una persona.

Perche' esiste. Dove nessuna lettura dei programmi o dell'editore coincide con cio' che i tre giudici
leggono, giudici.py applica compone una correzione dalle loro letture, confermata dal testo del PDF o
dalla seconda lettura. Quella il cui testo sta alla lettera, spazi compresi, nelle tre letture chiude
il punto da se', nel registro, e non passa da qui. Ogni altra resta una proposta, perche' un modello non
scrive il .md: sta nel file _raw/proposte-giudici[-nome].csv accanto al registro, e il punto resta
aperto. Questo programma la
mette davanti a una persona, registra che cosa lei decide, e solo la sua «giusta» la scrive nel
registro, a suo nome; verifica.py --aggiorna la porta poi nel .md. Due «giusta» su voci uguali - la
stessa correzione sullo stesso simbolo - valgono per le altre del documento, se nessuna del gruppo e'
«sbagliata». Una voce porta un simbolo solo se il blocco del .md si individua, il pezzo sta in una
formula e l'espressione intera ha una lettera: lo stesso pezzo in tre frasi di testo, lo stesso numero
in tre formule, o un pezzo di cui non si sa il blocco, sono tre correzioni su tre cose, e ognuna resta
alla persona; in un libro valgono anche nelle altre sezioni che prepara ha gia' mostrato, che scrivono
la risposta nel loro registro e fra le loro risposte. Se una di quelle sezioni non si legge, l'analogia
resta dentro la sezione della risposta, perche' una sua «sbagliata» non si vedrebbe, e il programma lo
dice. Una «sbagliata» lascia il punto aperto, con le parole della persona fra le risposte; salvo quando
la persona dice che sulla pagina legge il testo del .md, dove prepara ha visto che il .md porta il prima
della correzione: la correzione conta fra le sbagliate, e il punto si chiude nel registro con l'esito
«ok», a suo nome, perche' aperto le verrebbe chiesto di nuovo; e salvo quando la persona da' la
rettifica e la rettifica si scrive nel registro, a suo nome, come dice il paragrafo «La rettifica». Dal
controllo in chat la persona puo' anche dire che la correzione e' sbagliata descrivendo il problema senza
riscrivere il testo: e' una «sbagliata» con le sue parole e, su una proposta, la descrizione entra nel commento della
riga, «problema descritto da <chi> il <data>: …», senza esito; la riga commentata non la chiudono ne' i giudici ne'
l'analogia, e il punto torna alla persona fra i punti aperti, con la sua descrizione. La stessa forma la scrive
controllo.py leggi, per una descrizione data a un punto aperto: una riga senza esito il cui commento porta solo
descrizioni e' per questo programma una riga a cui si puo' rispondere, e una sua proposta e' una voce dove lo sarebbe
senza le descrizioni - non lo e' la riga di un punto che la verifica non ha piu' -; la risposta scrive cio' che
scriverebbe su una riga aperta, e le descrizioni restano in coda al commento. L'analogia non la chiude: la
descrizione dice che li' il testo e' sbagliato, e la voce resta a una persona, che la veda.

Sono voci anche le correzioni che un registro porta gia' chiuse a nome dei giudici, con il commento di
una correzione costruita dalle loro letture: di quelle questo programma registra il giudizio e conta
quante sono giuste e quante no, e non scrive nel registro; una che la persona trova sbagliata si
annulla con il comando annulla, e giudici.py non richiude una riga annullata.
Non scrive mai nella tabella dei simboli ne' nel .md. La misura conta le risposte date, non le righe
rimaste.

La persona non scrive in nessun file. Guarda il file che prepara scrive, con i ritagli, e risponde a
chi le fa le domande, una voce per volta; ogni risposta entra con il comando rispondi, che la
controlla e la scrive in una tabella che solo questo programma scrive e legge. Cosi' non c'e' un testo
scritto a mano da interpretare. E la persona si esprime su ogni voce: finche' ne manca una, esito dice
quali, esce con 1, e la misura non c'e'.

Uso:
  python revisione.py prepara <pdf> [--nome sezione] [--senza-ritagli]
      scrive <lavoro>/revisione-<documento>[-sezione].md, una voce per ogni correzione costruita, con
      il ritaglio, il prima e il dopo; i ritagli in <documento>/_raw/revisione-ritagli[-sezione]; e
      l'elenco delle voci mostrate in <documento>/_raw/revisione-elenco[-sezione].json. Li scrive
      anche quando il registro non porta nessuna correzione costruita: l'elenco e' vuoto, ed esito
      dice una misura di zero voci, che e' completa. Con --senza-ritagli non apre il PDF, e il file
      porta il solo testo.
  python revisione.py domande <pdf> [--nome sezione]
      stampa in JSON le voci che non hanno ancora una risposta, con cio' che serve a chiederle: il
      posto della voce nel documento («3 di 17»), e il prima e il dopo come si leggono sulla pagina,
      per chi fa la domanda a una persona che non legge il LaTeX. «forma_leggibile» dice se quella
      forma c'e' davvero, o se manca verifica.py e i due campi portano il pezzo com'e'. Per ogni voce
      «uguali» elenca le altre voci senza risposta dello stesso documento che hanno la stessa
      espressione intera, prima e dopo: la stessa correzione sullo stesso simbolo. Chi fa le domande puo' mostrarle
      insieme e chiedere una volta sola se la risposta vale per tutte; la risposta si registra
      comunque voce per voce, e decide la persona se vederle una per una.
      Per ogni voce «finestre» porta le due finestre da mostrare alla persona con lo strumento delle
      domande, gia' composte: «giudizio», con le scelte «La correzione è giusta» e «La correzione è
      sbagliata», che giudicano la correzione e non il .md, e «perche», che si apre dopo la seconda e
      chiede il testo giusto. Intestazione, domanda e scelte si copiano alla
      lettera: una domanda riscritta a mano puo' far giudicare un testo che il .md non porta. Ogni
      scelta dice gli argomenti con cui rispondi la registra; «Non riesco a leggerlo», in tutte e due
      le finestre, non e' una risposta: dice gli argomenti del comando ritaglio, e la voce resta senza
      risposta. Il campo libero della finestra vale come
      dice «altro»: nella prima le parole della persona, che contano come «sbagliata», e nella seconda
      la rettifica, o il perche' per una correzione gia' entrata. «come_si_chiede» lo dice a chi fa
      le domande.
  python revisione.py rispondi <pdf> [--nome sezione] --id <id> --impronta <impronta>
                               --esito giusta|sbagliata [--testo "..."] [--rettifica "..."] --chi "Nome"
                               [--md-giusto] [--sostituisci]
      registra la risposta della persona a una voce, in <documento>/_raw/revisione-risposte[-sezione].csv;
      su una proposta scrive anche nel registro, come dicono i paragrafi sulla «giusta» e sulla rettifica.
      Con --md-giusto, su una proposta sbagliata e senza rettifica, chiude il punto nel registro con
      l'esito «ok» a nome della persona: sulla pagina lei legge il testo del .md. Il prima e il dopo
      della riga restano quelli che il registro ha. Si rifiuta se l'elenco non dice che prepara ha
      trovato il prima nel .md.
  python revisione.py ritaglio <pdf> [--nome sezione] --id <id> --impronta <impronta>
      scrive un ritaglio piu' grande della voce, <documento>/_raw/revisione-ritagli[-sezione]/<id>-largo.png,
      e ne dice il percorso: la zona del punto con la pagina in tutta la larghezza e piu' righe sopra
      e sotto, o la pagina intera se la zona non si trova. Non registra niente.
  python revisione.py esito <pdf> [--nome sezione]
      scrive <lavoro>/esito-revisione-<documento>[-sezione].md e una riga di riepilogo. Esce con 0 solo
      se ogni voce ha la sua risposta.
  python revisione.py annulla <pdf> [--nome sezione] --id <id> --chi "Nome" --perche "..."
      annulla la chiusura della riga <id> del registro, chiunque l'abbia scritta - i giudici, una persona
      con questo programma o con controllo.py, la regola generale della verifica -: toglie l'esito, il
      nome e la data, e scrive nel commento chi annulla, quando, il perche' e che cosa la riga portava.
      giudici.py non la richiude, e la verifica la riporta aperta; una correzione che il .md porta gia'
      esce con verifica.py --aggiorna. Si rifiuta, senza scrivere, su una riga che il registro non porta
      o che non e' chiusa, e senza il nome o il perche'. Non guarda l'elenco ne' le risposte: una risposta
      gia' data resta, e conta nella misura. Cosi' il registro non si apre a mano, dove un foglio di
      calcolo lo riscriverebbe.

Il registro deve essere leggibile come registro, e lo legge e lo scrive persona.py, con la serie di
controlli di ogni programma. Ogni comando si ferma con 1, senza scrivere, se e' vuoto - zero byte, o
sole righe bianche, senza nemmeno l'intestazione: una misura di zero voci su un registro troncato si
direbbe completa -, se non ha la colonna «id» nell'intestazione, se porta i marcatori di un conflitto, colonne che i programmi non scrivono, una riga
senza identificativo, con piu' o con meno campi dell'intestazione, o due righe con lo stesso
identificativo: le due meta' di un conflitto diventerebbero due correzioni, e due righe uguali due voci
con una risposta sola. Nel registro questo programma cambia i soli campi di una decisione.

L'elenco e la tabella li scrive solo questo programma. L'elenco porta le voci di adesso e la chiave di
ogni voce che prepara ha mostrato, anche prima. Una tabella delle risposte che non e' nella forma che
il programma scrive - un'altra intestazione, un campo in piu' in una riga, un esito che non c'e', due
righe per la stessa voce - o che porta una risposta a una voce che prepara non ha mai mostrato, ferma
domande, rispondi ed esito: una riga aggiunta a mano, o copiata dalla tabella di un'altra sezione,
non entra nella misura.

Quali righe del registro. Le proposte: le righe del file delle proposte il cui punto, nel registro,
e' ancora aperto - esito e commento vuoti -, o chiuso dalla risposta della persona a quella proposta:
la sua «giusta», la sua rettifica, scritta o rimasta nel commento, o il suo «il .md e' gia' giusto». Un
punto che una persona ha chiuso, annullato o commentato in altro modo non e' una voce; e non lo sono
una riga senza esito in cui una persona ha scritto a mano la correzione che vuole, come il file di
confronto del registro la riconosce, perche' la risposta la riscriverebbe, ne' la riga aperta di un
punto che la verifica non ha piu', con lo stato «chiuso» o «corretto». Con la riga scritta a mano vanno
quella che un foglio di calcolo ha riscritto e quella di cui non si sa chi ha scritto il dopo, perche'
il file di confronto manca o non la porta. prepara dice quante proposte non mostra per ciascuna di
queste ragioni, e quali. Di una proposta prepara guarda anche se il .md porta gia'
il suo dopo: il titolo della voce lo dice, senza dirla approvata se il registro non lo dice. La
finestra dice «il .md porta» il prima, e offre di chiudere il punto con «il .md e' gia' giusto», solo
quando prepara ha trovato il blocco e il blocco porta il prima. Quando porta il dopo, quando il blocco
non si individua con certezza, o quando l'elenco e' di un prepara che non lo diceva, la finestra
dice il prima come il testo senza la correzione, e nel caso incerto dice che il programma non sa
che cosa il .md porta; la scelta che non vuole la correzione la conta fra le sbagliate e lascia il
punto aperto, e rispondi --md-giusto si rifiuta.
E le correzioni entrate: le righe con l'esito «correggi», la firma dei giudici, e il commento
«diverso dalla lettura dei N giudici» o «diversi dalla lettura dei N giudici». La correzione che i
giudici scelgono fra il .md e una proposta non e' fra queste: li' il commento dice che la proposta
coincide con la lettura. Un file delle proposte con altre colonne, righe fuori forma o due righe per
lo stesso punto ferma ogni comando, senza scrivere.

La «giusta» su una proposta. Scrive nella riga del registro il prima e il dopo della proposta,
l'esito «correggi», il nome della persona e il commento che dice che l'ha approvata. Non scrive niente,
ne' nel registro ne' fra le risposte, se la riga non e' piu' aperta o la proposta e' cambiata dopo
prepara: la persona ha detto giusta a quella che ha visto. Le voci che diventano giuste per analogia
portano il nome della persona e le voci da cui viene l'analogia. Una risposta gia' scritta nel
registro non si sostituisce: si annulla con il comando annulla, come ogni chiusura.

La rettifica. Su una proposta sbagliata la persona puo' dare il testo giusto, come lo vede sulla
pagina. Si scrive nel registro, a suo nome, con il prima della proposta, solo se la forma non chiede di
scegliere al posto suo; altrimenti resta nel commento della riga, con il perche', e la riga resta
aperta per chi scrive a mano. Su un pezzo di testo, senza formule, la rettifica entra com'e', con i
suoi simboli e le sue lettere accentate, se non chiede un apice o un pedice e non porta un segno che
in Markdown apre altro (una formula, una colonna, un corsivo). Su un pezzo che e' una formula intera
fra «$» i simboli si copiano dalla tabella che prepara scrive in <lavoro>/simboli-da-copiare.md, e
l'apice e il pedice si scrivono con «^» e «_»: la tabella viene da quelle con cui verifica.py legge le
formule, e la stessa tabella, letta al contrario, riporta la rettifica in LaTeX, ν torna «\\nu». Li'
si rifiuta: un simbolo fuori dalla tabella; un simbolo con piu' forme (ε e ϵ, φ e ϕ) che il pezzo del
.md non usa; una graffa che non torna, o un apice o un pedice senza graffe seguito da altre lettere o
cifre («x_max»), perche' non si sa dove finisce; una forma che, riletta, non torna la rettifica. Il
meno si scrive con il trattino, e il per cento entra con la sua barra. Un pezzo che mescola testo e
formula, e una rettifica uguale al pezzo, non si scrivono. La forma tipografica non si ricostruisce:
«5 μm» su una formula torna «$5 \\mu m$», con la m corsiva. Dove verifica.py non si carica, la
rettifica di una formula resta nel commento. Fra le risposte la rettifica sta con le parole della
persona, e conta fra le sbagliate.

Dopo un errore a meta'. La «giusta» scrive prima il registro e poi la tabella delle risposte: se la
seconda scrittura non riesce, la riga del registro porta gia' la «giusta» e la risposta manca. Ridata,
la stessa «giusta» si registra senza riscrivere il registro; una «sbagliata» su quella riga si
rifiuta, perche' direbbe il contrario del registro. Lo stesso per «il .md e' gia' giusto» e per la
rettifica, scritta nel registro o rimasta nel commento: ridata uguale, si registra senza riscrivere
il registro, e una rettifica diversa su quella riga si rifiuta; anche un'altra «sbagliata» si rifiuta,
e il programma dice quale risposta la riga porta, da ridare uguale. Una «giusta» su una riga chiusa in uno
di questi modi si rifiuta anche lei, e il programma dice di ridare la risposta che la riga porta, o di
annullare la chiusura con annulla: rilanciare prepara non cambia niente, perche' la voce resta.

Le risposte. Una voce si riconosce dall'identificativo della riga e da un'impronta della correzione
mostrata, che cambia se cambia il prima o il dopo. Una risposta e' «giusta», senza testo, o
«sbagliata», con il perche' nelle parole della persona o con la rettifica: e' cio' su cui la
correzione si rifa'. rispondi rifiuta, uscendo con 1 e senza scrivere: una voce che non e' fra quelle
mostrate; una «giusta» con un testo, che direbbe due cose; una «sbagliata» senza il perche' ne' la
rettifica; una risposta senza il
nome di chi la da'; una voce che ha gia' la sua risposta, salvo con --sostituisci, che la cambia e
dice quella di prima. Una «sbagliata» senza parole che la tabella porta gia' resta valida, e esito la
conta e la dice «senza parole».

Il registro che cambia. domande, rispondi ed esito lavorano sulle voci che prepara ha mostrato: se
nel registro le correzioni costruite non sono piu' quelle dell'elenco - una in piu', una in meno, un
altro prima o un altro dopo - si fermano con 1 e chiedono di rilanciare prepara, che riscrive l'elenco
e il file anche quando di correzioni costruite non ne resta nessuna. Le risposte gia' date restano
nella tabella, e contano tutte: la misura e' delle correzioni che la persona ha giudicato, e una
correzione giudicata sbagliata e poi annullata resta una sbagliata. esito dice quante
delle risposte sono a correzioni che il registro non porta piu', e le elenca.

Che cosa del .md si mostra. Il blocco del .md che il registro indica nel campo «riga»: le righe non
vuote attaccate a quella riga, cioe' un paragrafo, o una formula a parte dal suo «$$» d'apertura a
quello di chiusura. Il campo «riga» puo' indicare il «$$» d'apertura, con il pezzo alla riga sotto, e
allora il blocco e' la formula intera. Puo' anche indicare la riga vuota accanto al paragrafo: allora
si guardano i due blocchi attaccati a quella riga vuota, sopra e sotto, e vale quello, uno solo, che
porta il pezzo. Per una riga di tabella vale la riga che controllo.py individua. Senza il campo «riga»
il programma non cerca il pezzo nel resto del .md, dove lo troverebbe anche dentro un'altra parola.
Il blocco non si mostra quando il pezzo vi sta piu' volte, quando non si capisce se la correzione e'
gia' dentro - il blocco porta tutti e due i pezzi, anche quando uno sta dentro l'altro e compare pure
da solo («10» e «100» in «at 10 K and 100 K») - o quando i blocchi possibili sono due. Il file lo dice:
un contesto sbagliato farebbe giudicare un'altra correzione. Una formula a parte si mostra intera,
com'e' nel .md, perche' il visore la disegni; una riga sola come la mostra controllo.py, cioe' dopo
un «>», o fra apici inversi se porta una formula spezzata, o come tabellina se e' una riga di tabella;
un blocco di piu' righe che non e' una formula, ogni riga dopo un «>». Il prima e il dopo si mostrano
anche fra apici inversi, com'e' nel registro.

Il ritaglio. La zona del punto, come la vedevano i giudici: il tratto della pagina che porta il testo
del punto, una formula intera o la riga con quelle accanto, senza riquadri di riga. Due segni, gli stessi del
controllo (controllo.segna): un giallo trasparente sul pezzo della correzione, dove leggere, che lascia
leggere i caratteri sotto; e, sotto ogni carattere
che la correzione cambia, e sotto nient'altro, una riga rossa: sotto, e non attorno, perche' un segno
attorno copre il pedice, l'apice o la lettera accanto, che sono spesso cio' che si giudica. Dove la correzione
cambia proprio i caratteri che la verifica ha trovato diversi, quali siano lo dice lei (ritaglia_sui_caratteri);
altrimenti si cercano. Per trovare
quei caratteri il programma allinea il pezzo, prima il dopo e poi il prima, ai caratteri della zona, in
modo tollerante, perche' il PDF scrive alcuni segni con caratteri suoi (Δ come un carattere di
controllo, ≠ come un segno di controllo e un «=»), e poi confronta il prima con il dopo. Un segno che il
PDF scrive con piu' caratteri ha una riga sola. La riga sta appena sotto la linea di base del carattere,
e un pedice ha la sua: la scatola che verifica.py misura e' alta quanto la riga intera, e il suo bordo
basso sta vicino alla riga di testo dopo. Il pezzo si cerca in tre ordini dei caratteri della zona - per
righe; come il PDF li da'; per righe con il pedice prima dell'apice che gli sta sopra - e vale quello
dove si ritrova meglio. Se il pezzo si trova in piu' posti quasi uguali, anche nei caratteri, vale
quello che ha attorno il testo che il blocco del .md ha attorno al pezzo; se il .md non lo dice di
netto, le righe sono sotto tutti. Un carattere della zona che il pezzo non porta, come una virgola del
PDF, non si segna; un carattere che la correzione toglie, come il trattino a capo, si segna dove la zona
lo porta. Se il pezzo non si trova, la zona resta senza righe, con il giallo sulla zona intera. Il campo
«riquadro» dell'elenco e di domande dice «sul punto», con la riga rossa, «sul posto», con il solo giallo dove al PDF
manca un segno del .md, «in dubbio», con il solo giallo dove il carattere in piu' del PDF sta fra due uguali, «di
traverso», per una scritta sul margine, girata, «sulla riga», con una riga intera in giallo, «sulla cella», con quella
riga in giallo e la riga rossa sotto la cella, o «senza riquadro», con il solo
giallo; il campo «ritaglio» il percorso dell'immagine, dalla
cartella dei documenti.

La forma che si legge. Il prima e il dopo di una formula stanno nel registro in LaTeX. Il file e
domande li danno anche a parole, per chi non legge il LaTeX: i caratteri che si vedono sulla pagina,
con la funzione di verifica.py; un pedice scritto «[pedice …]» e un apice «[apice …]» subito dopo
cio' che li regge, cosi' «r_{0}» si legge «r[pedice 0]»; un segno sopra la lettera scritto dopo di
lei, «m[punto sopra]»; gli spazi dove il pezzo li ha. E' una forma che dice che cosa cambia - una
frazione vi sta in fila, numeratore e denominatore -; per giudicare vale il ritaglio, dove la riga
rossa sta sotto i caratteri che cambiano. Un pezzo senza segni di LaTeX resta com'e'. Dove verifica.py non si puo'
caricare - manca la libreria dei PDF - la forma che si legge e' il pezzo com'e', e domande lo dice.

L'espressione intera. Il pezzo del registro puo' cominciare o finire a meta' di un pedice («,0}$ and
$h_{c}$»), e da solo non dice di quale simbolo e'. Quando il blocco del .md si individua, il file e
domande danno anche il pezzo allargato, dentro il blocco, fino alla lettera che regge il pedice e
alla graffa che lo chiude: «T[pedice ∞,0] and h[pedice c]». Non e' cio' che si chiede di giudicare,
che resta il pezzo: serve a dire di quale simbolo si parla, e a riconoscere due voci che sono la
stessa correzione sullo stesso simbolo. Quando il blocco non si individua, l'espressione intera e' il
pezzo.
"""
import argparse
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
import controllo as C  # noqa: E402
import persona  # noqa: E402
from luoghi import LAVORO  # noqa: E402

FIRMA_GIUDICI = re.compile(r"^giudici \d+/\d+$")
COMMENTO_COSTRUITA = re.compile(r"divers[oi] dalla lettura dei \d+ giudici")
FINESTRA = 160
CAMPI_RISPOSTE = ["id", "impronta", "esito", "testo", "chi", "quando"]
ESITI = ("giusta", "sbagliata")
CAMPI_VOCE = ("voce", "id", "impronta", "pagina", "prima", "dopo", "commento")
# il file delle proposte che giudici.py applica scrive accanto al registro, e il commento con cui la «giusta» della
# persona chiude il punto nel registro
CAMPI_PROPOSTE = ["id", "prima", "dopo", "commento", "quando"]
APPROVATA = "correzione composta dalle letture dei giudici, approvata dalla persona"
RETTIFICATA = "rettifica della persona alla correzione composta dalle letture dei giudici"
RETTIFICA_APERTA = "rettifica della persona, da scrivere nel .md a mano: "
# il commento con cui «il .md e' gia' giusto» chiude il punto nel registro con l'esito «ok», a nome della persona
MD_GIUSTO = "la persona legge sulla pagina il testo del .md: la correzione composta dalle letture dei giudici non serve"
# la riga che le finestre aggiungono quando il programma non sa che cosa il .md porta in quel punto
NON_RITROVATO = "Il programma non sa con certezza che cosa il .md porta in questo punto, e non lo dice."
# il ritaglio piu' grande che la persona chiede quando in quello della voce non riesce a leggere: quante righe di
# margine sopra e sotto la zona, al posto di una
RIGHE_ATTORNO_LARGO = 9
# i nomi italiani delle lettere greche, per la tabella da cui la persona copia i simboli; una maiuscola e' «… maiuscola»
NOMI_GRECHE = {"alpha": "alfa", "beta": "beta", "gamma": "gamma", "delta": "delta", "epsilon": "epsilon", "zeta": "zeta",
               "eta": "eta", "theta": "theta", "iota": "iota", "kappa": "kappa", "lambda": "lambda", "mu": "mi",
               "nu": "ni", "xi": "xi", "pi": "pi", "rho": "rho", "sigma": "sigma", "varsigma": "sigma finale",
               "tau": "tau", "upsilon": "ipsilon", "phi": "fi", "chi": "chi", "psi": "psi", "omega": "omega"}
# i comandi di GRECHE che valgono solo nel testo, o che danno una lettera latina: non sono simboli da copiare
NON_SIMBOLI = {"aa", "AA", "o", "O", "ss", "ae", "AE", "l", "L", "imath", "jmath", "ell"}
# prepara li scrive nell'elenco; un elenco scritto da una versione di prima non li ha
CAMPI_LEGGIBILI = ("prima_leggibile", "dopo_leggibile", "prima_intera", "dopo_intera", "ritaglio", "riquadro", "nel_md")


SEGNI_DI_LATEX = chr(92) + "{}_^$"


SEGNI_SOPRA = {"dot": "punto sopra", "ddot": "due punti sopra", "bar": "barra sopra", "overline": "barra sopra",
               "hat": "cappello", "widehat": "cappello", "vec": "freccia sopra", "tilde": "tilde", "widetilde": "tilde"}
LIVELLI = {"_": "pedice", "^": "apice"}
COMANDO_IN_CODA = re.compile("[" + chr(92) * 2 + "][a-zA-Z]+$")
DOLLARI = re.compile("[$]{1,2}")
ALLARGATO_AL_PIU = 160


def graffa(testo: str, k: int) -> bool:
    """In k c'e' una graffa vera, non «\\{»."""
    return testo[k] in "{}" and (k == 0 or testo[k - 1] != chr(92))


def argomento(latex: str, j: int, visibile) -> tuple[str, int] | None:
    """L'argomento che comincia in j, saltati gli spazi: il contenuto di un gruppo fra graffe; un comando, con il
    suo argomento se da solo non si vede (\\mathrm{e}, \\rm s) o se mette un segno sopra; o un carattere solo.
    Rende l'argomento e l'indice dopo di lui; None se non c'e' o se il gruppo non si chiude."""
    while j < len(latex) and latex[j] == " ":
        j += 1
    if j >= len(latex):
        return None
    if latex[j] == "{":
        fondo = 0
        for k in range(j, len(latex)):
            if graffa(latex, k):
                fondo += 1 if latex[k] == "{" else -1
                if fondo == 0:
                    return latex[j + 1:k], k + 1
        return None
    if latex[j] == chr(92):
        m = re.match(r"[a-zA-Z]+|.", latex[j + 1:])
        if not m:
            return None
        fine = j + 1 + len(m.group())
        if m.group().isalpha() and (m.group() in SEGNI_SOPRA or not visibile(latex[j:fine])):
            dentro = argomento(latex, fine, visibile)
            if dentro is not None:
                return latex[j:dentro[1]], dentro[1]
        return latex[j:fine], fine
    return latex[j], j + 1


# i comandi di una frazione, con il numeratore e il denominatore come due argomenti
FRAZIONI = ("frac", "dfrac", "tfrac", "cfrac")
# un numeratore o un denominatore che e' un pezzo solo - una lettera o una cifra, o un numero di sole cifre con il
# punto decimale - si scrive senza parentesi; ogni altro le vuole, perche' «1/2x» non sia insieme la meta' di x e uno
# su 2x
PEZZO_SOLO = re.compile(r"[^\W_]|\d+(?:\.\d+)?")


SPAZIO_DI_LATEX = r"\\[,;:! ]|\\q?quad(?![a-zA-Z])|~|\s"


def con_i_livelli(latex: str, visibile) -> str:
    """Il LaTeX a parole: i caratteri che si vedono, con «[pedice …]» e «[apice …]» dopo cio' che li regge e
    «[punto sopra]» dopo la lettera che porta il segno. visibile e' la funzione che riduce un tratto senza livelli.
    Una frazione resta una frazione, «numeratore/denominatore», ognuno a parole e fra parentesi se non e' un pezzo
    solo (PEZZO_SOLO), e tutta fra parentesi se una cifra la tocca: visibile, che serve al confronto con il PDF, accosterebbe i due, e «3/2» si leggerebbe «32».
    Il pezzo puo' essere un frammento, con le graffe che non tornano: un «_», un «^» o un segno il cui argomento
    non c'e' o non si chiude resta nel tratto, com'e', e cosi' una frazione a cui manca un argomento."""
    out, tratto_v, i = [], [], 0

    def chiudi():
        # gli spazi restano dove il pezzo li ha, uno per volta: visibile li toglierebbe, e «100 μm» e «100μ m»
        # si leggerebbero uguali. Prima di dividere, il punto di un delimitatore che non si disegna torna accanto al
        # suo comando, «\left .» come «\left.»: diviso da lui, visibile lo scriverebbe. Il comando e' di quelli se
        # con il punto attaccato non lascia niente
        tratto = re.sub(r"(\\[a-zA-Z]+) +\.",
                        lambda m: m.group(1) + ("." if visibile(m.group(1) + ".") == "" else " ."), "".join(tratto_v))
        for parte in re.split("( +)", tratto):
            if parte:
                out.append(" " if parte.isspace() else visibile(parte))
        tratto_v.clear()

    while i < len(latex):
        c = latex[i]
        if c == chr(92):
            m = re.match(r"[a-zA-Z]+|.", latex[i + 1:])
            fine = i + 1 + (len(m.group()) if m else 0)
            if m and m.group() in FRAZIONI:
                sopra = argomento(latex, fine, visibile)
                sotto = argomento(latex, sopra[1], visibile) if sopra is not None else None
                parti = [con_i_livelli(x[0], visibile).strip() for x in (sopra, sotto) if x is not None]
                if len(parti) == 2 and all(parti):
                    frazione = "/".join(p if PEZZO_SOLO.fullmatch(p) else f"({p})" for p in parti)
                    # fra due cifre la frazione va fra parentesi: «2» e «1/2» accostati si leggerebbero «21/2»
                    # (anche con uno spazio di LaTeX in mezzo, «3\,\frac{1}{2}», che nel pezzo a parole non si vede)
                    prima_c = re.sub(rf"(?:{SPAZIO_DI_LATEX})+$", "", "".join(tratto_v))[-1:]
                    dopo_c = re.sub(rf"^(?:{SPAZIO_DI_LATEX})+", "", latex[sotto[1]:])[:1]
                    if (prima_c.isdigit() and frazione[0].isdigit()) or (dopo_c.isdigit() and frazione[-1].isdigit()):
                        frazione = f"({frazione})"
                    chiudi()
                    out.append(frazione)
                    i = sotto[1]
                    continue
            arg = argomento(latex, fine, visibile) if m and m.group() in SEGNI_SOPRA else None
            if arg is None:
                tratto_v.append(latex[i:fine])
                i = fine
                continue
            chiudi()
            out.append(con_i_livelli(arg[0], visibile).strip() + "[" + SEGNI_SOPRA[m.group()] + "]")
            i = arg[1]
            continue
        arg = argomento(latex, i + 1, visibile) if c in LIVELLI else None
        if arg is None:
            tratto_v.append(c)
            i += 1
            continue
        chiudi()
        out.append("[" + LIVELLI[c] + " " + con_i_livelli(arg[0], visibile).strip() + "]")
        i = arg[1]
    chiudi()
    return "".join(out)


def allarga(blocco: str, pezzo: str) -> tuple[str, bool | None]:
    """Il pezzo allargato, dentro il blocco che lo porta una volta sola, fin dove serve perche' si legga: se
    comincia dentro un gruppo fra graffe, fino alla graffa che lo apre; se quel gruppo e' un pedice o un apice, o
    l'argomento di un comando, fino a cio' che lo regge; e in coda fino a chiudere le graffe che ha aperto. Con il
    pezzo rende se comincia dentro una formula, che nel blocco si sa dai «$» che lo precedono. Rende il pezzo com'e',
    e None, se nel blocco non sta una volta sola o se allargato supera ALLARGATO_AL_PIU caratteri."""
    if not pezzo or blocco.count(pezzo) != 1:
        return pezzo, None
    a = blocco.index(pezzo)
    b = a + len(pezzo)
    for _ in range(12):
        prima_a, prima_b = a, b
        fondo = 0
        for k in range(a - 1, -1, -1):  # la graffa aperta prima del pezzo e non chiusa
            if graffa(blocco, k):
                if blocco[k] == "}":
                    fondo += 1
                elif fondo:
                    fondo -= 1
                else:
                    a = k
                    break
        if blocco[a] == "{":
            m = COMANDO_IN_CODA.search(blocco[:a])
            if m:
                a = m.start()  # \\mathrm{...}: il comando sta con il suo argomento
        k = a  # il pezzo puo' cominciare lui stesso con il «_» o il «^»
        if blocco[a] not in LIVELLI:
            k = a - 1
            while k >= 0 and blocco[k] == " ":
                k -= 1
        if k >= 0 and blocco[k] in LIVELLI and (k == 0 or blocco[k - 1] != chr(92)):
            j = k - 1
            while j >= 0 and blocco[j] == " ":
                j -= 1
            if j >= 0 and graffa(blocco, j) and blocco[j] == "}":
                fondo = 0
                for q in range(j, -1, -1):
                    if graffa(blocco, q):
                        fondo += 1 if blocco[q] == "}" else -1
                        if fondo == 0:
                            j = q
                            break
                m = COMANDO_IN_CODA.search(blocco[:j])
                a = m.start() if m else j
            elif j >= 0:
                m = COMANDO_IN_CODA.search(blocco[:j + 1])
                a = m.start() if m else j
        fondo = sum((1 if blocco[k] == "{" else -1) for k in range(a, b) if graffa(blocco, k))
        while fondo > 0 and b < len(blocco):
            if graffa(blocco, b):
                fondo += 1 if blocco[b] == "{" else -1
            b += 1
        if (a, b) == (prima_a, prima_b):
            break
    if b - a > ALLARGATO_AL_PIU:
        return pezzo, None
    return blocco[a:b], len(DOLLARI.findall(blocco[:a])) % 2 == 1


def verifica_caricata():
    """verifica.py, o None dove non si puo' caricare."""
    try:
        import verifica as V
    except ImportError:
        return None
    return V


def simboli(V) -> dict[str, list[str]]:
    """Per ogni simbolo che non si scrive con la tastiera, i comandi LaTeX che lo danno, dalle tabelle con cui
    verifica.py legge le formule: la tabella da cui la persona copia e quella con cui la sua rettifica torna LaTeX
    sono la stessa. Prima i comandi della formula, poi quelli del testo."""
    out: dict[str, list[str]] = {}
    for tab in (V.GRECHE, V.SEGNI):
        for nome, c in tab.items():
            if nome in NON_SIMBOLI or c.isascii() or not c:
                continue
            out.setdefault(c, []).append(nome)
    for c in out:
        out[c].sort(key=lambda n: n.startswith("text") or n in ("micro", "degree"))
    # un simbolo che ha solo un comando di testo (il meno tipografico, i trattini, le virgolette) in una formula non
    # si scrive con quel comando: non e' fra i simboli da copiare, e il meno si scrive con il trattino della tastiera
    return {c: nomi for c, nomi in out.items() if not all(n.startswith("text") for n in nomi)}


def varianti(comandi: list[str]) -> list[str]:
    """I comandi di un simbolo che si disegnano diversi: ε e ϵ (varepsilon ed epsilon), φ e ϕ, Σ e la sommatoria, Π e
    la produttoria. Gli altri comandi dello stesso simbolo sono sinonimi («le» e «leq»), e vale il primo."""
    forme = [n for n in comandi if n.startswith("var") or "var" + n in comandi or n in ("sum", "prod")
             or (n in ("Sigma", "Pi") and len(comandi) > 1)]
    return forme if len(forme) > 1 else []


def scrivi_simboli(V) -> Path:
    """La tabella da cui la persona copia i simboli della rettifica, in un file solo per tutti i documenti."""
    tab = simboli(V)
    L = ["# Simboli da copiare", "",
         "Per una rettifica scrivi il testo come lo vedi sulla pagina, e copia da qui i simboli che la tastiera non ha.",
         "Un apice si scrive con `^` e un pedice con `_` dopo ciò che li regge: `m^2`, `λ_c`; con più caratteri, fra "
         "graffe: `x_{max}`, `10^{-8}`. Senza graffe va in apice o in pedice un carattere solo. Il meno si scrive "
         "con il trattino della tastiera.", "", "## Lettere greche", "", "| Simbolo | Nome |", "|---|---|"]
    for nome, c in V.GRECHE.items():
        if c in tab and tab[c][0] == nome:
            it = NOMI_GRECHE.get(nome.lower(), nome.lower())
            L.append(f"| {c} | {it}{' maiuscola' if nome[0].isupper() else ''} |")
    L += ["", "## Segni", "", "| Simbolo | Nome |", "|---|---|"]
    for nome, c in V.SEGNI.items():
        if c in tab and tab[c][0] == nome:
            L.append(f"| {c} | {nome} |")
    f = LAVORO / "simboli-da-copiare.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(chr(10).join(L) + chr(10), encoding="utf-8", newline=chr(10))
    return f


SEGNI_DI_MARKDOWN = set("$|*_`<>[]#~^{}" + chr(92))
IN_FORMULA_CON_LA_BARRA = {"%": chr(92) + "%", "#": chr(92) + "#", "&": chr(92) + "&"}
MENO = {"−": "-"}


def apici_in_ordine(rett: str) -> str:
    """Il perche' una rettifica non dice senza dubbio che cosa va in apice o in pedice; vuoto se lo dice. Una graffa
    si apre solo dopo «^» o «_» e si chiude; senza graffe va su o giu' un carattere solo, e una lettera o una cifra
    attaccata dopo, o un segno da solo («x_max», «10^-8»), non dice dove il pedice o l'apice finisce."""
    fondo = 0
    for i, c in enumerate(rett):
        if c == "{":
            if i == 0 or rett[i - 1] not in "^_":
                return "una graffa si apre solo dopo «^» o «_»"
            fondo += 1
        elif c == "}":
            fondo -= 1
            if fondo < 0:
                return "una graffa si chiude senza essersi aperta"
        elif c in "^_":
            dopo, poi = rett[i + 1:i + 2], rett[i + 2:i + 3]
            if not dopo or dopo.isspace() or dopo in "^_}":
                return f"dopo «{c}» manca cio' che va in apice o in pedice"
            if dopo != "{" and (dopo in "+-−" or (dopo.isalnum() and poi.isalnum())):
                return (f"dopo «{c}» senza graffe va un carattere solo, e qui non si sa dove l'apice o il pedice "
                        f"finisce: servono le graffe")
    return "" if fondo == 0 else "una graffa resta aperta"


# perche' una rettifica non si scrive da sola, per chi la puo' sanare: PERSONA, la persona stessa riscrivendola - una
# graffa, un apice o un pedice di cui non si sa dove finisce, un simbolo fuori dalla tabella, una lettera con piu'
# forme -; A_MANO_SOLO, solo chi scrive a mano - testo e formula insieme, un segno di Markdown nel testo, una forma che
# riletta non torna -; UGUALE, nessuno, perche' la rettifica e' il pezzo del .md
PERSONA = "persona"
A_MANO_SOLO = "a mano"
UGUALE = "uguale"


def in_latex(rett: str, prima: str, V) -> tuple[str | None, str]:
    """La rettifica della persona, scritta come si legge, nella forma del .md: il dopo che prende il posto del prima.
    (None, il motivo) quando non si scrive senza scegliere al posto della persona. Su un pezzo di testo, senza
    formule, la rettifica entra com'e', con i suoi simboli, se non porta un apice, un pedice o un carattere che in
    Markdown apre altro (una formula, una colonna, un corsivo). Su una formula intera fra «$» ogni simbolo passa
    dalla tabella; si rifiuta un simbolo fuori dalla tabella, uno con piu' forme che il pezzo non usa, un apice o
    un pedice che non si capisce dove finisce, e una forma che riletta non torna la rettifica. Un pezzo che mescola
    testo e formula, e una rettifica uguale al pezzo, non si scrivono."""
    return in_latex_con_il_codice(rett, prima, V)[:2]


def formula_intera(pezzo: str):
    """Il pezzo e' una formula intera fra «$» o fra «$$», senza spazi attorno: il riscontro, o None."""
    return re.fullmatch(r"([$]{1,2})([^$]*)\1", pezzo.strip()) if pezzo == pezzo.strip() else None


def in_latex_con_il_codice(rett: str, prima: str, V) -> tuple[str | None, str, str]:
    """Come in_latex, e in piu' chi puo' sanare il motivo: PERSONA, A_MANO_SOLO o UGUALE; vuoto quando la rettifica
    si scrive."""
    formula = formula_intera(prima)
    if not formula:
        if "$" in prima:
            return None, "il pezzo del .md mescola testo e formula, e dove vanno i $ lo decide chi scrive a mano", A_MANO_SOLO
        if set(rett) & set("^_{}"):
            return None, ("il pezzo del .md e' testo senza formule, e la rettifica chiede un apice o un pedice: come "
                          "scriverlo nel .md lo decide chi scrive a mano"), A_MANO_SOLO
        aprono = sorted(set(rett) & SEGNI_DI_MARKDOWN)
        if aprono:
            return None, (f"nel testo «{' '.join(aprono)}» apre una formula, una colonna o un altro segno di Markdown: "
                          f"come scriverlo lo decide chi scrive a mano"), A_MANO_SOLO
        if rett == prima:
            return None, "la rettifica e' uguale al pezzo del .md: non c'e' niente da correggere", UGUALE
        return rett, "", ""
    if V is None:
        return None, ("verifica.py non si carica, e senza la tabella dei simboli la rettifica non si scrive in "
                      "LaTeX"), A_MANO_SOLO
    perche = apici_in_ordine(rett)
    if perche:
        return None, perche, PERSONA
    tab = simboli(V)
    pezzi = []
    for i, c in enumerate(rett):
        if c in tab:
            forme = varianti(tab[c])
            if forme:
                usate = [n for n in forme if re.search(chr(92) * 2 + n + "(?![A-Za-z])", prima)]
                if len(usate) != 1:
                    return None, (f"«{c}» si scrive in piu' forme ({', '.join(forme)}) e il pezzo del .md non dice "
                                  f"quale"), PERSONA
                nome = usate[0]
            else:
                nome = tab[c][0]
            if nome in ("circ", "degree", "textdegree"):
                s = "^{" + chr(92) + "circ}"
            else:
                s = chr(92) + nome
                if rett[i + 1:i + 2].isascii() and rett[i + 1:i + 2].isalpha():
                    s += " "
            pezzi.append(s)
        elif c in MENO:
            pezzi.append(MENO[c])
        elif c in IN_FORMULA_CON_LA_BARRA:
            pezzi.append(IN_FORMULA_CON_LA_BARRA[c])
        elif c in "~$" + chr(92):
            return None, f"«{c}» in una formula non vale se stesso: come scriverlo lo decide chi scrive a mano", A_MANO_SOLO
        elif c.isascii():
            pezzi.append(c)
        else:
            return None, f"«{c}» non e' nella tabella dei simboli", PERSONA
    corpo = "".join(pezzi)
    dopo = formula.group(1) + corpo + formula.group(1)
    visto = "".join(V.latex_visibile(corpo).split())
    atteso = "".join(MENO.get(c, c) for c in rett if c not in "^_{}" and not c.isspace())
    if visto != atteso:
        return None, f"la forma del .md, riletta, da' «{visto}» e non la rettifica", A_MANO_SOLO
    if dopo == prima:
        return None, "la rettifica e' uguale al pezzo del .md: non c'e' niente da correggere", UGUALE
    return dopo, "", ""


def leggibile(pezzo: str, in_formula: bool | None = None) -> str:
    """Il pezzo a parole, come si legge sulla pagina, se porta segni di LaTeX; altrimenti com'e'. Un pezzo puo'
    portare testo e formule, separati dai «$»: il testo resta com'e', con i suoi spazi, e le formule vanno a parole.
    in_formula dice se il pezzo comincia dentro una formula; se non lo si sa, comincia in una formula quando il suo
    primo tratto porta segni di LaTeX, o quando non porta nessun «$»."""
    V = verifica_caricata()
    if V is None or not any(c in pezzo for c in SEGNI_DI_LATEX):
        return pezzo
    tratti = DOLLARI.split(pezzo)
    if in_formula is None:
        in_formula = len(tratti) == 1 or any(c in tratti[0] for c in SEGNI_DI_LATEX)
    out = []
    for t in tratti:
        out.append(con_i_livelli(t, V.latex_visibile) if in_formula else t)
        in_formula = not in_formula
    return "".join(out).strip()


def per_il_fuoco(pezzo: str) -> str:
    """Il pezzo ridotto ai soli caratteri che si vedono, senza le parole dei livelli: e' cio' che si cerca nel PDF. Il
    numero dell'equazione non c'e': nella pagina sta lontano dalla formula."""
    V = verifica_caricata()
    if V is None or not any(c in pezzo for c in SEGNI_DI_LATEX):
        return pezzo
    return V.latex_visibile(V.senza_numero(pezzo).replace("$", ""))


def per_chi_legge(pezzo: str) -> str:
    """Il pezzo ridotto ai soli caratteri che si vedono, come per_il_fuoco, con il numero dell'equazione staccato e
    nella forma della pagina, fra parentesi se e' semplice: e' cio' che la persona legge accanto al ritaglio, e cio' che
    si confronta con le parole del PDF. Attaccato alla formula il numero si leggerebbe come un suo carattere, e tolto
    non si vedrebbe una correzione che cambia quel numero."""
    V = verifica_caricata()
    if V is None or not any(c in pezzo for c in SEGNI_DI_LATEX):
        return pezzo
    return V.visibile_con_il_numero(pezzo, lambda t: V.latex_visibile(t.replace("$", "")))


def costruita(r: dict) -> bool:
    """Una riga del registro chiusa a nome dei giudici con una correzione costruita dalle loro letture."""
    return ((r.get("esito") or "").strip() == "correggi"
            and bool(FIRMA_GIUDICI.match((r.get("chi") or "").strip()))
            and bool(COMMENTO_COSTRUITA.search(r.get("commento") or "")))


def impronta(r: dict) -> str:
    """L'impronta della correzione mostrata: cambia se cambia il prima o il dopo."""
    return hashlib.sha1(((r.get("prima") or "") + chr(0) + (r.get("dopo") or "")).encode("utf-8")).hexdigest()[:8]


def titolo(d: C.Doc) -> str:
    return f"{d.dir.name}{' / ' + d.nome if d.nome else ''}"


def file_revisione(d: C.Doc) -> Path:
    return d.dir.parent / f"revisione-{d.dir.name}{d.suf}.md"


def file_esito(d: C.Doc) -> Path:
    return d.dir.parent / f"esito-revisione-{d.dir.name}{d.suf}.md"


def file_elenco(d: C.Doc) -> Path:
    return d.raw / f"revisione-elenco{d.suf}.json"


def file_risposte(d: C.Doc) -> Path:
    return d.raw / f"revisione-risposte{d.suf}.csv"


def registro(d: C.Doc) -> list[dict] | None:
    """Le righe del registro, lette dal suo modulo con la serie di controlli di ogni programma. None, dopo aver detto
    perche', se manca, se non e' nella forma che i programmi riscrivono, o se porta righe con meno campi
    dell'intestazione: una decisione non vi si scrive, e una voce letta da una riga cosi' puo' non essere la sua."""
    f_reg = d.f("registro")
    if not f_reg.exists():
        print(f"REVISIONE - manca il registro {f_reg}")
        return None
    try:
        R = persona.Registro(f_reg)
    except persona.FuoriForma as e:
        print(f"REVISIONE - il registro {f_reg} {e}")
        return None
    if R.vuoto:
        # un registro troncato - un salvataggio interrotto - darebbe una misura di zero voci, e esito la direbbe completa
        print(f"REVISIONE - il registro {f_reg} e' vuoto, non porta nemmeno l'intestazione: va ripreso da una copia")
        return None
    if R.corte:
        print(f"REVISIONE - il registro {f_reg} {R.perche_corte()}")
        return None
    # una riga senza esito il cui dopo non e' quello che un programma ha scritto porta il segno, con cio' che il
    # modulo del registro ne sa: una persona l'ha scritto, un foglio di calcolo l'ha riscritto, o non si sa
    def che(rid):
        stato = R.di_chi(rid)
        return "senza riga" if stato == "ignoto" and not R.primo_giro else stato
    return [dict(r, **{A_MANO: che(r["id"])}) if che(r["id"]) in NON_DEL_PROGRAMMA else r for r in R.righe]


def leggi_elenco(d: C.Doc) -> tuple[list[dict], set[tuple[str, str]]] | None:
    """Le voci dell'elenco e le chiavi di tutte le voci mostrate finora. None se il file non e' nella forma che
    prepara scrive."""
    try:
        dati = json.loads(file_elenco(d).read_text(encoding="utf-8"))
        voci, mostrate = dati["voci"], dati["mostrate"]
        if not all(isinstance(v, dict) and all(isinstance(v.get(k), str) for k in CAMPI_VOCE)
                   and all(isinstance(v.get(k, ""), str) for k in CAMPI_LEGGIBILI)
                   and v.get("tipo", "entrata") in ("entrata", "proposta") for v in voci):
            return None
        if not all(isinstance(m, list) and len(m) == 2 and all(isinstance(x, str) for x in m) for m in mostrate):
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return voci, {(a, b) for a, b in mostrate}


def file_proposte(d: C.Doc) -> Path:
    return d.raw / f"proposte-giudici{d.suf}.csv"


def proposte(d: C.Doc) -> dict[str, dict] | None:
    """Le proposte di giudici.py applica, per punto. None, dopo aver detto perche', se il file non e' nella forma che
    giudici.py scrive."""
    f = file_proposte(d)
    if not f.exists():
        return {}
    try:
        campi, righe = C.leggi_csv(f)
    except (UnicodeDecodeError, csv.Error) as e:
        print(f"REVISIONE - il file delle proposte {f} non si legge ({type(e).__name__}): non e' in UTF-8, o non e' un "
              f"CSV; va sistemato prima")
        return None
    if (campi != CAMPI_PROPOSTE or any(None in r or None in r.values() for r in righe)
            or len({r["id"] for r in righe}) != len(righe)):
        print(f"REVISIONE - il file delle proposte {f} non e' nella forma che giudici.py scrive: va sistemato prima")
        return None
    return {r["id"]: r for r in righe}


A_MANO = "_a_mano"      # il segno che registro() mette su una riga il cui dopo non l'ha scritto un programma
# che cosa il modulo del registro dice di un dopo che una risposta non deve riscrivere, e come prepara lo dice
NON_DEL_PROGRAMMA = {
    "persona": "la riga del registro porta gia' una correzione scritta a mano, senza esito, e una risposta la riscriverebbe",
    "sospetta": "nella riga del registro il prima o il dopo e' tornato come un foglio di calcolo riscrive un valore, e una "
                "risposta ci scriverebbe sopra",
    "ignoto": "la riga del registro porta un dopo di cui non si sa chi l'ha scritto, perche' il registro non ha ancora il "
              "suo file di confronto: lo dice il primo giro della verifica, che va lanciata prima",
    "senza riga": "la riga del registro porta un dopo di cui non si sa chi l'ha scritto, perche' il file di confronto del "
                  "registro non porta quella riga, e una risposta lo riscriverebbe"}
STORIA = ("chiuso", "corretto")   # lo stato che la verifica da' alla riga di un punto che non c'e' piu'


def proprio(r: dict) -> str:
    """Il commento della riga senza le descrizioni della persona, che restano in coda a ogni altro commento: e' cio'
    che dice come la riga e' stata chiusa, annullata o commentata."""
    return persona.senza_descrizioni(r.get("commento") or "")


def risponde(r: dict) -> bool:
    """Una riga a cui una risposta a una proposta puo' scrivere: aperta, o con le sole descrizioni della persona nel
    commento, che non sono una decisione."""
    return aperta(dict(r, commento=proprio(r)))


def aperta(r: dict) -> bool:
    """Una riga del registro che nessuno ha chiuso, annullato o commentato, e il cui dopo, se ne porta uno, l'ha
    scritto un programma: non una persona a mano, non un foglio di calcolo che l'ha riscritto, e non si sa chi. La
    risposta a una proposta lo riscriverebbe."""
    return not (r.get("esito") or "").strip() and not (r.get("commento") or "").strip() and not r.get(A_MANO)


def chiusa_da_revisione(r: dict, p: dict) -> bool:
    """Una riga che la risposta della persona a una proposta p ha scritto: la sua «giusta», con la proposta; la sua
    rettifica, con il prima della proposta e il dopo della persona; la rettifica che resta da scrivere a mano, nel
    commento, con l'esito vuoto; il problema che ha descritto, nel commento, con l'esito vuoto; o il suo «il .md e' gia'
    giusto», con l'esito «ok»."""
    esito_r, commento = (r.get("esito") or "").strip(), proprio(r)
    if esito_r == "ok" and commento == MD_GIUSTO:
        return True
    if esito_r == "correggi" and commento == APPROVATA:
        return (r.get("prima"), r.get("dopo")) == (p["prima"], p["dopo"])
    if esito_r == "correggi" and commento == RETTIFICATA:
        return r.get("prima") == p["prima"]
    # (una riga con le sole descrizioni della persona, scritte da rispondi o da controllo.py leggi, e' una voce a cui
    # si risponde dove lo sarebbe senza le descrizioni: aperta, con un dopo che ha scritto un programma, di un punto
    # che la verifica ha ancora; una descrizione davanti a un annullamento o a un altro commento no: quel punto resta
    # fra i punti aperti, come ogni riga commentata)
    return not esito_r and (commento.startswith(RETTIFICA_APERTA)
                            or (persona.solo_descrizioni(r.get("commento") or "") and risponde(r)
                                and (r.get("stato") or "") not in STORIA))


def righe_da_mostrare(reg: list[dict], prop: dict[str, dict]) -> list[tuple[dict, str]]:
    """Le righe delle voci, nell'ordine del registro, con il loro tipo: «entrata», la correzione che i giudici hanno
    scritto nel registro; «proposta», quella che giudici.py ha lasciato alla persona, su un punto ancora aperto o
    chiuso dalla sua risposta. Per una proposta la riga porta il prima, il dopo e il commento della proposta. Una
    riga aperta di un punto che la verifica non ha piu' - il file delle proposte tiene la proposta anche dopo - non
    e' una voce: la sua «giusta» diventerebbe una correzione su un punto che non c'e'."""
    out = []
    for r in reg:
        if costruita(r):
            out.append((r, "entrata"))
        elif (r["id"] in prop and prop[r["id"]]["prima"] and prop[r["id"]]["dopo"]
              and ((aperta(r) and (r.get("stato") or "") not in STORIA) or chiusa_da_revisione(r, prop[r["id"]]))):
            p = prop[r["id"]]
            # (il commento che la riga ha nel registro resta in «del_registro»: dice come la riga e' stata chiusa)
            out.append((dict(r, prima=p["prima"], dopo=p["dopo"], commento=p["commento"],
                             del_registro=r.get("commento") or ""), "proposta"))
    return out


def voci_del_registro(reg: list[dict], prop: dict[str, dict] | None = None) -> list[dict]:
    """Le voci da mostrare, nell'ordine del registro: R.1, R.2, ..."""
    return [{"voce": f"R.{n}", "id": r["id"], "impronta": impronta(r), "pagina": r.get("pagina") or "",
             "prima": r.get("prima") or "", "dopo": r.get("dopo") or "", "commento": r.get("commento") or "",
             "tipo": tipo}
            for n, (r, tipo) in enumerate(righe_da_mostrare(reg, prop or {}), 1)]


def finestra(riga: str, pezzo: str) -> str:
    """La riga del .md attorno al pezzo, tagliata sulle parole quando e' lunga."""
    if len(riga) <= 2 * FINESTRA + len(pezzo):
        return riga
    i = riga.find(pezzo)
    a, b = max(0, i - FINESTRA), min(len(riga), i + len(pezzo) + FINESTRA)
    while a > 0 and not riga[a - 1].isspace():
        a -= 1
    while b < len(riga) and not riga[b].isspace():
        b += 1
    return ("… " if a > 0 else "") + riga[a:b].strip() + (" …" if b < len(riga) else "")


def stato_nella_riga(riga: str, prima: str, dopo: str) -> str | None:
    """Se in questa riga la correzione e' gia' dentro o non ancora; None se la riga non porta ne' l'uno ne' l'altro
    pezzo, o non lo si puo' dire. Quando un pezzo contiene l'altro («100» sta in «1000») il piccolo si conta fuori
    dal grande: se compare anche da solo, la riga porta tutti e due i pezzi e non si puo' dire."""
    if prima == dopo:
        return None
    if dopo in prima or prima in dopo:
        grande, piccolo = (prima, dopo) if dopo in prima else (dopo, prima)
        c_grande = riga.count(grande)
        c_piccolo = riga.count(piccolo) - c_grande * grande.count(piccolo)
        if bool(c_grande) == bool(c_piccolo > 0):
            return None
        c_prima, c_dopo = (c_grande, c_piccolo > 0) if grande == prima else (c_piccolo > 0, c_grande)
    else:
        c_prima, c_dopo = prima in riga, dopo in riga
        if c_prima == c_dopo:
            return None
    return "dentro" if c_dopo else "fuori"




def blocco_attorno(righe: list[str], k: int) -> tuple[int, int]:
    """Il primo e l'ultimo indice delle righe non vuote attaccate alla riga k, che non e' vuota."""
    a = b = k
    while a > 0 and righe[a - 1].strip():
        a -= 1
    while b + 1 < len(righe) and righe[b + 1].strip():
        b += 1
    return a, b


def come_si_mostra(blocco: list[str], pezzo: str) -> list[str]:
    """Le righe da scrivere nel file per un blocco del .md: una formula a parte intera, com'e'; una riga sola come
    la mostra controllo.py, tagliata attorno al pezzo se e' lunga; ogni altro blocco dopo un «>»."""
    if len(blocco) > 1 and blocco[0].strip() == "$$" and blocco[-1].strip() == "$$":
        return list(blocco)
    if len(blocco) == 1:
        return C.leggibile(finestra(blocco[0], pezzo))
    return ["> " + x for x in blocco]


SCALA_RITAGLIO = 3
SEGNI_UGUALI = str.maketrans({"∆": "Δ", "−": "-", "–": "-", "‐": "-", "’": "'", "∗": "*"})


PUNTEGGIATURA = set("()[]{}.,;:=+-/*'<>|!?%&#")


def segni_come_jolly(testo: str) -> str:
    """Ogni carattere che non e' una lettera o una cifra latina, o una punteggiatura comune, diventa lo stesso segno:
    il PDF scrive Δ o ≠ con caratteri suoi, e la lettura con «-» o «�», e cosi' i due si allineano. Le lettere greche
    diventano anche loro lo stesso segno: si allineano con le lettere latine che hanno attorno."""
    return "".join(c if (c.isascii() and c.isalnum()) or c in PUNTEGGIATURA else "§" for c in testo)


def solo_lettere(testo: str) -> str:
    testo = re.sub("[" + chr(92) * 2 + "][a-zA-Z]+", "", testo)
    return "".join(c for c in testo.lower() if c.isalnum())


def come_si_vede(pezzo: str) -> str:
    """Il pezzo come si vede sulla pagina, senza spazi, con i segni simili resi uguali: con i caratteri che
    latex_visibile ne tiene, il numero dell'equazione compreso, senza parentesi, come lo legge la verifica. Serve a
    cercare il pezzo nella pagina e a segnare i caratteri che cambiano, dove le parentesi del numero, che stanno lontano
    dalla formula, sposterebbero il segno; e due formule che differiscono solo per il numero non si vedono uguali."""
    V = verifica_caricata()
    vis = pezzo if V is None or not any(c in pezzo for c in SEGNI_DI_LATEX) else V.latex_visibile(pezzo.replace("$", ""))
    return "".join(c for c in vis.translate(SEGNI_UGUALI) if not c.isspace())


def ritaglia(doc, pagine: dict, r: dict, out: Path, largo: bool = False, scatola=None,
             un_posto: bool = False) -> str | None:
    """Il ritaglio della zona del punto, con i due segni di controllo.segna: il giallo sul pezzo che la domanda mostra,
    dove la zona lo porta, o sulla zona intera se il pezzo non vi si ritrova; la riga rossa sotto ogni carattere che
    cambia. Rende «sul punto», «senza riquadro» quando c'e' il solo giallo, o None se la zona non si trova nella
    pagina. Con largo il ritaglio prende la pagina in tutta la sua larghezza e piu' righe sopra e sotto la zona: e'
    quello che la persona chiede quando nel primo non riesce a leggere.
    La scatola, (x0, y0, x1, y1) in frazioni della pagina, e' quella del punto nel PDF, come la verifica la scrive per
    il suo ritaglio: il pezzo si cerca prima dentro di lei, perche' la zona puo' portare lo stesso tratto anche fuori
    dal punto - un titolo sopra il paragrafo, con la stessa parola scritta senza la legatura -, e li' somigliare di
    piu'. Con un_posto, quando il pezzo resta in piu' posti che il .md non distingue, nessuno e' segnato: il giallo
    va sulla zona intera, senza righe rosse, e rende «piu' posti»."""
    from verifica import Pagina
    p = int(r["pagina"]) - 1
    if p not in pagine:
        pagine[p] = Pagina(doc, p)
    pg = pagine[p]
    # la zona: il tratto della pagina che porta il testo del punto, cercato sulle sole lettere e cifre
    tutti = [k for k, c in enumerate(pg.ch) if c.isalnum()]
    S = "".join(pg.ch[k].lower() for k in tutti)
    T = solo_lettere(r.get("pdf") or per_il_fuoco(r.get("md") or ""))
    if len(T) < 3 or not S:
        return None
    a = difflib.SequenceMatcher(None, S, T, autojunk=False).find_longest_match(0, len(S), 0, len(T))
    if a.size < min(3, len(T)):
        return None
    lo, hi = max(0, a.a - a.b - 5), min(len(S), a.a + (len(T) - a.b) + 5)
    blocchi = difflib.SequenceMatcher(None, S[lo:hi], T, autojunk=False).get_matching_blocks()
    zona = [tutti[lo + b.a + j] for b in blocchi for j in range(b.size)]
    if len(zona) < 0.7 * len(T):
        return None
    # la zona si allarga di qualche carattere da ogni lato: le lettere non prendono la parentesi che chiude
    da, a_ = min(zona), max(zona)
    for _ in range(3):
        da = max(0, da - 1)
        while da > 0 and not pg.ch[da].strip():
            da -= 1
        a_ = min(len(pg.ch) - 1, a_ + 1)
        while a_ < len(pg.ch) - 1 and not pg.ch[a_].strip():
            a_ += 1
    nella_zona = [k for k in range(da, a_ + 1) if pg.ch[k].strip()]
    # nell'ordine in cui si legge: in una formula il PDF puo' dare i caratteri in un altro ordine. Righe per altezza,
    # e in ogni riga da sinistra a destra. Un carattere sta nella riga se il suo centro dista da quello del carattere
    # piu' alto della riga meno di mezza altezza del piu' alto dei due: un pedice ha una scatola piccola e il centro
    # piu' in basso, e misurato sulla sua sola altezza finirebbe in una riga a se', fuori dall'ordine di lettura
    righe: list[list[int]] = []
    alto: list[int] = []  # per ogni riga, il suo carattere piu' alto
    for k in sorted(nella_zona, key=lambda k: pg.cy[k]):
        if righe and abs(pg.cy[k] - pg.cy[alto[-1]]) < max(pg.alt[k], pg.alt[alto[-1]], 0.004) / 2:
            righe[-1].append(k)
            if pg.alt[k] > pg.alt[alto[-1]]:
                alto[-1] = k
        else:
            righe.append([k])
            alto.append(k)
    per_righe = [k for riga in righe for k in sorted(riga, key=lambda k: pg.x0[k])]
    # il pezzo nella zona, prima il dopo e poi il prima: la finestra piu' simile, se lo e' per tre quarti. A pari
    # somiglianza vince la finestra dove i caratteri sono proprio quelli, senza il jolly: un pezzo fatto di un solo
    # segno si allineerebbe a ogni segno della zona, e la ν starebbe anche sulla Ω. Il pezzo si cerca in tre ordini, e
    # vale quello dove si ritrova meglio: per righe, come il PDF li da', e per righe con il pedice prima dell'apice. Per
    # righe, in una formula con una frazione il numeratore va con cio' che sta alla sua altezza, lontano dal denominatore

    def il_punto(Z, F, posti):
        """Fra i posti uguali, quello che ha attorno il testo che il blocco del .md ha attorno al pezzo: il blocco del
        registro e' una finestra, che puo' cominciare a meta' di una parola, e il conto delle volte che il pezzo vi sta
        davanti non basta. None se il .md non porta il pezzo una volta sola, o se nessun posto vince di netto."""
        md = r.get("md") or ""
        for qui in (r.get("prima") or "", r.get("dopo") or ""):
            if qui and md.count(qui) == 1:
                i = md.index(qui)
                davanti = segni_come_jolly(come_si_vede(md[:i]))[-8:]
                dietro = segni_come_jolly(come_si_vede(md[i + len(qui):]))[:8]
                voti = sorted(((difflib.SequenceMatcher(None, Z[max(0, a - len(davanti)):a], davanti, autojunk=False).ratio()
                                + difflib.SequenceMatcher(None, Z[a + m:a + m + len(dietro)], dietro, autojunk=False).ratio(), a, m)
                               for a, m in posti), reverse=True)
                if voti[0][0] - voti[1][0] >= 0.25:
                    return (voti[0][1], voti[0][2])
                return None
        return None

    def nella_scatola(ks) -> bool:
        """Almeno meta' dei caratteri ks ha il centro nella scatola del punto, con un margine di mezzo carattere."""
        x0, y0, x1, y1 = scatola
        m = 0.005
        dentro = sum(1 for k in ks if x0 - m <= (pg.x0[k] + pg.x1[k]) / 2 <= x1 + m and y0 - m <= pg.cy[k] <= y1 + m)
        return bool(ks) and 2 * dentro >= len(ks)

    def cerca(ordine):
        Zv = "".join(pg.ch[k][:1].translate(SEGNI_UGUALI) for k in ordine)
        Z = segni_come_jolly(Zv)
        for pezzo in (r.get("dopo") or "", r.get("prima") or ""):
            Fv = come_si_vede(pezzo)
            F = segni_come_jolly(Fv)
            if not F or len(Z) > 4000:
                continue
            finestre = sorted(((difflib.SequenceMatcher(None, Z[i0:i0 + n], F, autojunk=False).ratio(), i0, n)
                               for n in range(max(1, len(F) - 2), len(F) + 4) for i0 in range(0, max(1, len(Z) - n + 1))),
                              reverse=True)
            if scatola is not None:
                # i posti dentro la scatola del punto, se ce n'e' uno che somiglia abbastanza: gli altri sono fuori
                nella = [f for f in finestre if f[0] >= 0.75 and nella_scatola(ordine[f[1]:f[1] + f[2]])]
                finestre = nella or finestre
            rq = finestre[0][0]
            if rq < 0.75:
                continue

            def proprio(f):
                return difflib.SequenceMatcher(None, Zv[f[1]:f[1] + f[2]], Fv, autojunk=False).ratio()
            pari = sorted((f for f in finestre if f[0] >= rq - 0.02), key=lambda f: (f[0] >= rq, proprio(f)), reverse=True)
            # i posti quasi uguali anche nei caratteri, che non si sovrappongono: quale sia il punto lo dice il .md
            soglia = proprio(pari[0]) - 0.02
            posti = []
            for f in pari:
                if proprio(f) >= soglia and all(f[1] >= a + m or f[1] + f[2] <= a for a, m in posti):
                    posti.append(f[1:])
            if un_posto and len(F) >= 4:
                # anche gli altri posti che somigliano abbastanza, nel segno e nei caratteri: la stessa parola scritta
                # in un altro modo - un titolo senza la legatura - puo' somigliare al pezzo piu' del punto. Quale sia
                # il punto lo dice il .md, con il testo che ha attorno; se non lo dice, il segno non sceglie
                for f in finestre:
                    if f[0] < 0.75:
                        break
                    if proprio(f) >= 0.75 and all(f[1] >= a + m or f[1] + f[2] <= a for a, m in posti):
                        posti.append(f[1:])
            posti.sort()
            if len(posti) > 1:
                punto = il_punto(Z, F, posti)
                posti = [punto] if punto else posti
            return rq, posti, F, pezzo, Z
        return 0.0, [], "", None, Z

    # un pedice e un apice uno sopra l'altro, q″ con la o sotto, hanno quasi la stessa x, e per x l'apice puo' venire
    # prima: in un terzo ordine, per righe, il carattere con la linea di base piu' bassa viene prima di quello che gli
    # sta sopra per piu' di meta' della sua larghezza
    sotto_prima = list(per_righe)
    if hasattr(pg, "base"):
        for j in range(len(sotto_prima) - 1):
            k1, k2 = sotto_prima[j], sotto_prima[j + 1]
            sopra = min(pg.x1[k1], pg.x1[k2]) - max(pg.x0[k1], pg.x0[k2])
            if sopra > 0.5 * min(pg.x1[k1] - pg.x0[k1], pg.x1[k2] - pg.x0[k2]) and pg.base[k2] < pg.base[k1] - 0.5:
                sotto_prima[j], sotto_prima[j + 1] = k2, k1
    trovate = [(cerca(o), o) for o in (per_righe, sorted(nella_zona), sotto_prima)]
    (_, posti, trovato, scelto, Z), nella_zona = max(trovate, key=lambda x: x[0][0])  # a pari, vale l'ordine per righe
    # piu' posti che il .md non distingue: con un_posto non se ne sceglie nessuno, e il giallo va sulla zona
    piu_posti = un_posto and len(posti) > 1
    if piu_posti:
        posti = []
    # che cosa cambia si dice sul pezzo com'e', non su quello con i segni resi uguali; i due hanno la stessa lunghezza
    altro = come_si_vede(r.get("prima") or "") if scelto == r.get("dopo") else come_si_vede(r.get("dopo") or "")
    differenze = difflib.SequenceMatcher(None, come_si_vede(scelto or ""), altro, autojunk=False).get_opcodes()
    cambiati = sorted({i for op, i0, i1, j0, j1 in differenze
                       if op != "equal" for i in range(i0, max(i1, i0 + 1)) if i < len(trovato)})
    # dove il pezzo trovato non ha un carattere che l'altro ha (il trattino a capo che la correzione toglie): se la zona
    # lo porta li', e' quello che si segna
    tolti = {i0 for op, i0, i1, j0, j1 in differenze if op == "insert"}
    # dove cade ogni carattere che cambia: sul carattere della zona con cui si allinea; un carattere della zona che nel
    # pezzo non c'e' (la virgola del PDF che la lettura non porta) non si segna mai; un carattere del pezzo che nella
    # zona non c'e' si segna sul carattere che segue, solo se non si allinea da nessun'altra parte
    gruppi = []
    for i0, n in posti:
        scelti, riserva = {}, {}
        for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, Z[i0:i0 + n], trovato, autojunk=False).get_opcodes():
            dentro = [c for c in cambiati if b0 <= c < b1]
            if op == "delete":
                if b0 in tolti and b0 in cambiati:
                    scelti[b0] = tuple(nella_zona[i0 + a0:i0 + a1])
                continue
            if op == "equal":
                for c in dentro:
                    scelti.setdefault(c, (nella_zona[i0 + a0 + c - b0],))
            elif op == "replace":
                for c in dentro:
                    scelti.setdefault(c, tuple(nella_zona[i0 + a0:i0 + a1]))
            elif op == "insert":
                for c in dentro:
                    riserva.setdefault(c, tuple(nella_zona[i0 + a0:i0 + a0 + 1]))
        for g in dict.fromkeys(scelti.get(c) or riserva.get(c) or () for c in cambiati):
            if g:
                gruppi.append(list(g))
    img = doc[p].render(scale=SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size
    base_in_punti = all(hasattr(pg, a) for a in ("base", "taglia", "h"))
    y_or = doc[p].get_bbox()[1] if base_in_punti else 0
    # il giallo: i caratteri della zona dove il pezzo si e' ritrovato, in ogni posto; senza un posto, la zona
    nel_pezzo = sorted({k for i0, n in posti for k in nella_zona[i0:i0 + n]}) or zona
    rossi = []
    for g in gruppi:
        cy = sorted(pg.cy[k] for k in g)[len(g) // 2]
        vicine = [k for k in nella_zona if pg.ch[k][:1].isalpha() and abs(pg.cy[k] - cy) < 0.01]
        alti = sorted(pg.alt[k] for k in vicine) or sorted(pg.alt[k] for k in g)
        al = alti[len(alti) // 2]
        if not any(pg.ch[k][:1].isalnum() for k in g) and vicine:
            cy = sorted(pg.cy[k] for k in vicine)[len(vicine) // 2]
        # la riga sotto il carattere, larga quanto lui, appena sotto la sua linea di base: la scatola che verifica.py
        # misura e' quella larga, alta quanto la riga intera, e il suo bordo basso sta gia' vicino alla riga di sotto.
        # La linea di base e' in punti, dal basso della pagina; un pedice ha la sua, e la riga va sotto il pedice
        if base_in_punti:
            sotto = max(C.dove_sottolineare(pg, k, y_or) * H for k in g)
        else:
            sotto = (cy + al / 2) * H + 2 * SCALA_RITAGLIO
        # il bordo alto della riga sta due pixel sopra «sotto»: la riga, spessa, cresce verso il basso, lontano
        # dall'inchiostro del carattere
        rossi.append((min(pg.x0[k] for k in g) * W, max(pg.x1[k] for k in g) * W, sotto - 2))
    C.segna(img, C.scatole_per_riga(pg, nel_pezzo, W, H), rossi, SCALA_RITAGLIO)
    # il ritaglio: la zona, con una riga intera di margine sopra e sotto, perche' una riga tagliata a meta' non si legge
    al = max(pg.alt[k] for k in zona) * H
    sinistra, destra = righe_intere(pg, zona)
    box = (int(max(0, sinistra * W - al)),
           int(max(0, min(pg.cy[k] - pg.alt[k] / 2 for k in zona) * H - 1.8 * al)),
           int(min(W, destra * W + al)),
           int(min(H, max(pg.cy[k] + pg.alt[k] / 2 for k in zona) * H + 1.8 * al)))
    if largo:
        box = (0, int(max(0, box[1] - RIGHE_ATTORNO_LARGO * 1.8 * al)), W, int(min(H, box[3] + RIGHE_ATTORNO_LARGO * 1.8 * al)))
    img.crop(box).save(out)
    return "sul punto" if gruppi else "piu' posti" if piu_posti else "senza riquadro"


# quante parole il giallo prende da ogni lato dei caratteri del punto, e il vuoto, in corpi, che separa due parole
PAROLE_ATTORNO = 2
VUOTO_FRA_PAROLE = 0.15


# il vuoto, in corpi, che separa due colonne: fra due parole di una riga giustificata e' piu' piccolo
VUOTO_FRA_COLONNE = 1.3


def si_stampa(c: str) -> bool:
    """Il carattere occupa la pagina? Un simbolo senza un codice valido - il «Δ» di certi font e' U+001F - per Python e' uno
    spazio, e sulla pagina si vede."""
    return bool(c) and (bool(c.strip()) or c not in " \t\r\n\xa0")


def riga_e_parole(pg, k: int, fra: tuple[float, float] | None = None) -> tuple[list[list[int]], int]:
    """Le parole della riga del carattere k, com'e' stampata, da sinistra a destra, e quale lo porta. La riga e' quella del
    carattere piu' grande che k ha accanto nel testo: il centro di un pedice sta fra la sua riga e quella di sotto, e
    misurata su di lui la riga prenderebbe le lettere dell'altra. E' fatta dei caratteri il cui centro dista da quello
    meno di mezza altezza, apici e pedici compresi, fra i due bordi dati e senza passare nella colonna accanto; una
    parola finisce dove il vuoto supera VUOTO_FRA_PAROLE corpi."""
    x0, x1 = fra or (0.0, 1.0)
    cy_k, alt_k = C.centro_e_altezza(pg, k)

    def vicino(j: int, cy: float, alto: float) -> bool:
        return abs(C.centro_e_altezza(pg, j)[0] - cy) < alto / 2
    accanto = [j for j in range(max(0, k - 4), min(len(pg.ch), k + 5)) if si_stampa(pg.ch[j])
               and vicino(j, cy_k, max(C.centro_e_altezza(pg, j)[1], alt_k))
               and abs(pg.x0[j] - pg.x0[k]) * pg.w < 3 * max(pg.taglia[j], pg.taglia[k])] or [k]
    rif = max(accanto, key=lambda j: (pg.taglia[j], j == k))
    cy_rif, alt_rif = C.centro_e_altezza(pg, rif)
    riga = sorted({k} | {j for j, c in enumerate(pg.ch) if si_stampa(c) and x0 - 0.005 <= (pg.x0[j] + pg.x1[j]) / 2 <= x1 + 0.005
                         and vicino(j, cy_rif, max(alt_rif, 0.004))}, key=lambda j: pg.x0[j])
    corpo = sorted(pg.taglia[j] for j in riga)[len(riga) // 2] / pg.w
    colonne: list[list[list[int]]] = [[[riga[0]]]]
    for b in riga[1:]:
        vuoto = pg.x0[b] - max(pg.x1[j] for j in colonne[-1][-1])
        if vuoto > VUOTO_FRA_COLONNE * corpo:
            colonne.append([[]])
        elif vuoto > VUOTO_FRA_PAROLE * corpo:
            colonne[-1].append([])
        colonne[-1][-1].append(b)
    parole = next(col for col in colonne if any(k in p for p in col))
    return parole, next(i for i, p in enumerate(parole) if k in p)


def fine_della_riga_sopra(pg, k: int, fra: tuple[float, float] | None) -> set[int]:
    """Le ultime parole della riga sopra quella del carattere k, che nella sua e' nella prima parola: cio' che il .md ha in piu'
    sta fra le due righe, e il giallo sulla sola seconda ne mostrerebbe un lato. Vuoto se la riga prima, nell'ordine del
    PDF, non e' quella subito sopra: sta in un'altra colonna, o in un altro capoverso."""
    j = k - 1
    while j >= 0 and (not pg.ch[j].strip() or abs(pg.cy[j] - pg.cy[k]) < pg.alt[k] / 2):
        j -= 1
    # (fra due righe dello stesso capoverso le linee di base distano meno di due corpi, e un titolo o un vuoto ne aggiunge uno)
    if j < 0 or not 0 < pg.base[j] - pg.base[k] < 1.75 * pg.taglia[k] \
            or fra and not fra[0] - 0.01 <= pg.cx[j] <= fra[1] + 0.01:
        return set()
    parole, i = riga_e_parole(pg, j, fra)
    if abs(pg.x0[parole[0][0]] - pg.x0[k]) * pg.w > 5 * pg.taglia[k]:
        return set()   # comincia lontano da dove comincia questa, anche contando un rientro: e' un'altra colonna
    sotto = [n for w in riga_e_parole(pg, k, fra)[0] for n in w]
    if hasattr(pg, "font") and not {pg.font[n] for w in parole for n in w} & {pg.font[n] for n in sotto}:
        return set()   # tutta in un altro carattere: e' un titolo
    return {n for w in parole[max(0, i - PAROLE_ATTORNO + 1):i + 1] for n in w}


def ritaglia_di_traverso(doc, pg, p: int, k: int, out: Path) -> str:
    """Il ritaglio di un carattere scritto di traverso, come la nota di chi ha scaricato il PDF sul margine: la scritta,
    girata perche' si legga, con il giallo sulle parole attorno al carattere. La riga rossa sta sotto le righe
    orizzontali, e qui non si mette."""
    def suo(j: int) -> bool:
        return (0 <= j < len(pg.ch) and not pg.dritto[j]
                and abs(pg.orx[j] - pg.orx[k]) < 0.6 * max(pg.taglia[j], pg.taglia[k], 1.0))
    da = a = k
    while suo(da - 1):
        da -= 1
    while suo(a + 1):
        a += 1
    parole = [[]]
    for j in range(da, a + 1):
        if pg.ch[j].strip():
            parole[-1].append(j)
        elif parole[-1]:
            parole.append([])
    parole = [w for w in parole if w]
    i = next((n for n, w in enumerate(parole) if k in w), 0)
    giallo = [j for w in parole[max(0, i - PAROLE_ATTORNO):i + PAROLE_ATTORNO + 1] for j in w] or [k]
    vicino = [j for w in parole[max(0, i - 8):i + 9] for j in w] or [k]
    img = doc[p].render(scale=SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size

    def scatola(ks):
        x0, x1 = min(min(pg.x0[j], pg.x1[j]) for j in ks), max(max(pg.x0[j], pg.x1[j]) for j in ks)
        return (x0 * W, min(pg.cy[j] - pg.alt[j] / 2 for j in ks) * H, x1 * W, max(pg.cy[j] + pg.alt[j] / 2 for j in ks) * H)
    C.segna(img, [scatola(giallo)], [], SCALA_RITAGLIO)
    x0, y0, x1, y1 = scatola(vicino)
    m = 2 * SCALA_RITAGLIO * pg.taglia[k]
    img = img.crop((int(max(0, x0 - m)), int(max(0, y0 - m)), int(min(W, x1 + m)), int(min(H, y1 + m))))
    # la scritta sale se la linea di base cresce lungo il testo
    img.rotate(-90 if pg.base[vicino[-1]] >= pg.base[vicino[0]] else 90, expand=True).save(out)
    return "di traverso"



def righe_intere(pg, caratteri) -> tuple[float, float]:
    """Da dove a dove vanno, nella colonna, le righe che portano i caratteri dati: un ritaglio stretto sui caratteri
    taglierebbe a meta' le parole che gli stanno accanto, e una parola tagliata non si legge."""
    x0, x1 = min(pg.x0[k] for k in caratteri), max(pg.x1[k] for k in caratteri)
    if not all(hasattr(pg, a) for a in ("taglia", "w")):
        return x0, x1
    fatte: list[float] = []
    for k in sorted(caratteri, key=lambda k: pg.cy[k]):
        if any(abs(pg.cy[k] - y) < max(pg.alt[k], 0.004) * 0.6 for y in fatte):
            continue
        fatte.append(pg.cy[k])
        riga = sorted((j for j, ch in enumerate(pg.ch) if si_stampa(ch)
                       and abs(pg.cy[j] - pg.cy[k]) < max(pg.alt[j], pg.alt[k], 0.004) * 0.6), key=lambda j: pg.x0[j])
        if k not in riga:
            continue
        vuoto = VUOTO_FRA_COLONNE * sorted(pg.taglia[j] for j in riga)[len(riga) // 2] / pg.w
        i = riga.index(k)
        a = b = i
        while a > 0 and pg.x0[riga[a]] - pg.x1[riga[a - 1]] <= vuoto:
            a -= 1
        while b < len(riga) - 1 and pg.x0[riga[b + 1]] - pg.x1[riga[b]] <= vuoto:
            b += 1
        x0, x1 = min(x0, pg.x0[riga[a]]), max(x1, pg.x1[riga[b]])
    return x0, x1


# una zona alta fino a questa parte della pagina si segna in giallo tutta; una piu' alta - una tabella - e' il ritaglio
ZONA_BASSA = 0.08
# una zona larga meno di questa parte della pagina, meno di una colonna, si mostra con la pagina in tutta la larghezza
ZONA_STRETTA = 0.3


def ritaglia_la_zona(doc, r: dict, out: Path, scatola) -> str:
    """Il ritaglio di un punto che nel testo del PDF non ha caratteri: una riga letta solo dall'immagine, una tabella. La sua zona,
    come la verifica la scrive, con qualche riga attorno e largo quanto la pagina, perche' si veda dove sta; se e' poca
    cosa, tutta in giallo. Rende «zona intera», o «zona senza giallo»."""
    pagina = doc[int(r["pagina"]) - 1]
    img = pagina.render(scale=SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size
    x0, y0, x1, y1 = scatola
    bassa = y1 - y0 <= ZONA_BASSA
    if bassa:
        C.segna(img, [(x0 * W, y0 * H, x1 * W, y1 * H)], [], SCALA_RITAGLIO)
    img.crop((0, int(max(0, (y0 - 0.04) * H)), W, int(min(H, (y1 + 0.04) * H)))).save(out)
    return "zona intera" if bassa else "zona senza giallo"


def pagina_del_segno(doc, pagine: dict, segno: dict):
    from verifica import Pagina
    p = int(segno["pagina"]) - 1
    if p not in pagine:
        pagine[p] = Pagina(doc, p)
    return pagine[p]


def ritaglia_sui_caratteri(doc, pagine: dict, segno: dict, out: Path, scatola=None) -> str | None:
    """Il ritaglio di un punto sui caratteri che la verifica ha trovato diversi, senza ricercarli: la riga rossa sotto
    ognuno, il giallo sulle parole che li portano e su due per lato, e la scatola del punto intera, o qualche riga attorno. Dove
    il PDF non ha il segno che il .md porta non c'e' niente da sottolineare: il giallo segna il posto. Rende «sul punto»,
    «sul posto», o None se i caratteri della pagina non sono quelli che la verifica ha scritto: allora non si sa dove
    stanno, e chi chiama li cerca per somiglianza; «di traverso» per una scritta che non e' orizzontale, «sulla riga»
    per il testo che la verifica segna tutto in giallo - la riga di una tabella, un testo che il .md non porta -, «sulla cella» se in quella riga la riga rossa segna la cella, «in dubbio» per
    un carattere in piu' del PDF che sta fra due uguali."""
    p = int(segno["pagina"]) - 1
    pg = pagina_del_segno(doc, pagine, segno)
    come_sono = getattr(pg, "originale", pg.ch)
    posto = [segno["posto"]] if segno.get("posto") else []
    if not all(0 <= n < len(come_sono) and come_sono[n] == c for n, c in segno["caratteri"] + posto):
        return None
    rossi_k = [n for n, _ in segno["caratteri"] if si_stampa(pg.ch[n]) or si_stampa(come_sono[n])]
    attorno = rossi_k or [n for n, _ in posto]
    # senza un carattere ne' un posto, il giallo che la verifica ha scritto: la riga di una tabella che non torna
    righe = [n for n, c in segno.get("giallo") or [] if n < len(come_sono) and come_sono[n] == c]
    if not attorno and (not righe or len(righe) < len(segno["giallo"])):
        return None
    if attorno and not getattr(pg, "dritto", [True] * len(pg.ch))[attorno[0]]:
        return ritaglia_di_traverso(doc, pg, p, attorno[0], out)
    if not attorno:
        # nella riga di una tabella, tutta in giallo, la riga rossa sta sotto la cella che non torna, dove la verifica la sa
        rossi_k = [n for n, c in segno.get("cella") or [] if n < len(come_sono) and come_sono[n] == c and si_stampa(pg.ch[n])]
    fra = (scatola[0], scatola[2]) if scatola is not None else None
    giallo: set[int] = set() if attorno else set(righe)
    for k in attorno:
        if k in giallo and k not in (attorno[0], attorno[-1]):
            continue
        parole, i = riga_e_parole(pg, k, fra)
        giallo |= {j for w in parole[max(0, i - PAROLE_ATTORNO):i + PAROLE_ATTORNO + 1] for j in w}
        if not rossi_k and i == 0:
            giallo |= fine_della_riga_sopra(pg, k, fra)
    img = doc[p].render(scale=SCALA_RITAGLIO).to_pil().convert("RGB")
    W, H = img.size
    y_or = doc[p].get_bbox()[1]
    rossi = []
    for k in sorted(rossi_k, key=lambda k: pg.x0[k]):
        y = C.dove_sottolineare(pg, k, y_or) * H - 2
        a, b = pg.x0[k] * W, pg.x1[k] * W
        # due caratteri attaccati sulla stessa linea di base hanno una riga sola
        prima = next((i for i, (_, fine, y1) in enumerate(rossi)
                      if abs(y1 - y) < 1 and a - fine < 0.1 * pg.taglia[k] * SCALA_RITAGLIO), None)
        if prima is not None:
            rossi[prima] = (rossi[prima][0], max(rossi[prima][1], b), rossi[prima][2])
        else:
            rossi.append((a, b, y))
    C.segna(img, C.scatole_per_riga(pg, sorted(giallo), W, H), rossi, SCALA_RITAGLIO)
    veri = {k: C.centro_e_altezza(pg, k) for k in giallo}
    al = max(a for _, a in veri.values())
    x0, y0 = min(pg.x0[k] for k in giallo), min(cy - a / 2 for cy, a in veri.values())
    x1, y1 = max(pg.x1[k] for k in giallo), max(cy + a / 2 for cy, a in veri.values())
    if scatola is not None:
        x0, y0, x1, y1 = min(x0, scatola[0]), min(y0, scatola[1]), max(x1, scatola[2]), max(y1, scatola[3])
        # la zona di un numero d'equazione e' di tre caratteri: da sola non dice dove sta
        if x1 - x0 < ZONA_STRETTA:
            x0, x1 = 0.0, 1.0
        manca = (ZONA_BASSA - (y1 - y0)) / 2
        if manca > 0:
            y0, y1 = y0 - manca, y1 + manca
    else:
        x0, y0, x1, y1 = 0.0, y0 - 1.8 * al, 1.0, y1 + 1.8 * al
    img.crop((int(max(0, x0 * W - al * H)), int(max(0, y0 * H - 0.8 * al * H)),
              int(min(W, x1 * W + al * H)), int(min(H, y1 * H + 0.8 * al * H)))).save(out)
    if not attorno:
        return "sulla cella" if rossi else "sulla riga"
    return "sul punto" if rossi else "in dubbio" if segno.get("dubbio") else "sul posto"


NOTA_SUL_POSTO = ("(la riga rossa non c'è, perché lì il PDF non ha il segno che la correzione toglie dal .md: il giallo dice "
                  "dove guardare)")


def ritaglio_della_voce(d: C.Doc, doc, cache: dict, r: dict, out: Path) -> str:
    """Il ritaglio di una voce della revisione, e il suo riquadro: sui caratteri che la verifica ha trovato diversi, se la
    correzione cambia quelli; se no il pezzo si cerca. Vuoto se la zona non si trova."""
    esatti = C.caratteri_del_punto(d, r)
    if esatti and C.la_proposta_cambia_quelli(r, esatti, pagina_del_segno(doc, cache, esatti)):
        # (la scatola del punto e' della sua pagina: a un segno che sta in un'altra non serve)
        come = ritaglia_sui_caratteri(doc, cache, esatti, out, scatola=None if esatti.get("altrove") else C.scatola_del_punto(d, r))
        if come:
            return come
    return ritaglia(doc, cache, r, out) or ""


NOTE_DEL_RIQUADRO = {
    "sul posto": NOTA_SUL_POSTO,
    "in dubbio": "(la riga rossa non c'è, perché il carattere in più del PDF sta nel tratto più volte, e il programma non sa quale sia)",
    "di traverso": "(il ritaglio è girato perché si legga: nella pagina il testo è scritto di traverso, e la riga rossa non c'è)",
    "sulla riga": "(la riga rossa non c'è: il giallo segna la riga intera)"}


# che cosa mostra il ritaglio dei riquadri con la riga rossa, sotto la domanda
DOVE_GUARDARE = {
    "sul punto": "Nel ritaglio il giallo segna il pezzo della correzione, e la riga rossa sta sotto i caratteri che la correzione cambia.",
    "sulla cella": "Nel ritaglio il giallo segna la riga della tabella, e la riga rossa sta sotto la cella della correzione."}


def nota_del_riquadro(riquadro: str, prima: str, dopo: str) -> str:
    """Che cosa dire sotto un ritaglio della revisione senza la riga rossa; niente se la riga c'e'."""
    return nota_senza_riga(prima, dopo) if riquadro == "senza riquadro" else NOTE_DEL_RIQUADRO.get(riquadro, "")


def nota_senza_riga(prima: str, dopo: str) -> str:
    """Che cosa dire sotto un ritaglio senza la riga rossa: che la correzione cambia solo gli spazi; che cambia solo
    cio' che la riga rossa non segna - un apice o un pedice, un segno con uno che a vista gli somiglia, la forma di
    una lettera -; o che il pezzo nella zona non si ritrova. Solo gli spazi si guardano sul pezzo com'e' scritto:
    come_si_vede toglie anche i livelli e rende uguali i segni simili, e «x_1» -> «x^1» non e' una correzione di
    spazi."""
    if prima != dopo and "".join(prima.split()) == "".join(dopo.split()):
        return ("(la correzione cambia solo gli spazi, e nessun carattere che si vede: la riga rossa non c'è, guarda "
                "nella zona se gli spazi ci sono)")
    if prima != dopo and come_si_vede(prima) == come_si_vede(dopo):
        return ("(la correzione cambia solo ciò che la riga rossa non segna - un apice o un pedice, un segno con uno "
                "che a vista gli somiglia, la forma di una lettera -: la riga rossa non c'è, guarda nella zona il pezzo "
                "e confrontalo con la correzione)")
    return "(nella zona il pezzo non si ritrova: la riga rossa non c'è, guarda la zona e la correzione)"


def nel_md(d: C.Doc, r: dict) -> tuple[str, str, str] | None:
    """Dove sta la correzione nel .md: lo stato (gia' dentro, o non ancora), e il blocco com'era prima e com'e'
    dopo la correzione. None se il blocco non si individua con certezza."""
    prima, dopo = r.get("prima") or "", r.get("dopo") or ""
    if not d.md.exists() or not prima or not dopo:
        return None
    indicata = C.riga_del_md(d, r)
    if not indicata:
        return None
    righe = d.md.read_text(encoding="utf-8").split(chr(10))
    n = int(r["riga"]) - 1
    if indicata[1].startswith("|"):
        blocchi = [[indicata[1]]]
    elif righe[n].strip():
        a, b = blocco_attorno(righe, n)
        blocchi = [righe[a:b + 1]]
    else:
        blocchi = []
        for k in (n - 1, n + 1):
            if 0 <= k < len(righe) and righe[k].strip():
                a, b = blocco_attorno(righe, k)
                blocchi.append(righe[a:b + 1])
    trovati = []
    for blocco in blocchi:
        testo = chr(10).join(blocco)
        stato = stato_nella_riga(testo, prima, dopo)
        if stato and testo.count(dopo if stato == "dentro" else prima) == 1:
            trovati.append((stato, testo))
    if len(trovati) != 1:
        return None
    stato, testo = trovati[0]
    altro = testo.replace(dopo, prima) if stato == "dentro" else testo.replace(prima, dopo)
    com_era, com_e = (altro, testo) if stato == "dentro" else (testo, altro)
    return stato, com_era, com_e


def prepara(d: C.Doc, senza_ritagli: bool) -> int:
    reg = registro(d)
    if reg is None:
        return 1
    prop = proposte(d)
    if prop is None:
        return 1
    righe = [r for r, _ in righe_da_mostrare(reg, prop)]
    voci = voci_del_registro(reg, prop)
    nel_registro = {r["id"] for r in reg}
    senza_punto = sorted(i for i in prop if i not in nel_registro)
    vuote = sorted(i for i, x in prop.items() if i in nel_registro and not (x["prima"] and x["dopo"]))
    if senza_punto or vuote:
        print(f"REVISIONE - {titolo(d)}: {len(senza_punto) + len(vuote)} proposte non sono voci, e nessuno le vede: "
              + "; ".join(x for x in ((f"il punto non sta nel registro: {', '.join(senza_punto)}" if senza_punto else ""),
                                      (f"il prima o il dopo e' vuoto: {', '.join(vuote)}" if vuote else "")) if x)
              + ". Il file delle proposte e' quello di questo registro?")
    # le proposte che non si mostrano perche' una persona ha gia' messo mano alla riga, e quelle di un punto che la
    # verifica non ha piu': si dicono, perche' nessuno le cerchi fra le voci
    # (le descrizioni della persona non contano: una riga che porta solo quelle non si mostra per le stesse ragioni)
    senza_firma = [r for r in reg if r["id"] in prop and prop[r["id"]]["prima"] and prop[r["id"]]["dopo"]
                   and not (r.get("esito") or "").strip() and not proprio(r).strip()]
    # (una riga di storia si dice di storia, qualunque cosa porti nel dopo: il suo punto non c'e' piu')
    di_storia = sorted(r["id"] for r in senza_firma if (r.get("stato") or "") in STORIA)
    for che, perche in NON_DEL_PROGRAMMA.items():
        quali = sorted(r["id"] for r in senza_firma if r.get(A_MANO) == che and r["id"] not in di_storia)
        if quali:
            print(f"REVISIONE - {titolo(d)}: {len(quali)} proposte non si mostrano, perche' {perche}: {', '.join(quali)}")
    if di_storia:
        print(f"REVISIONE - {titolo(d)}: {len(di_storia)} proposte non si mostrano, perche' il loro punto non c'e' piu' "
              f"nella verifica: {', '.join(di_storia)}")
    mostrate = {(v["id"], v["impronta"]) for v in voci}
    if file_elenco(d).exists():
        di_prima = leggi_elenco(d)
        if di_prima is None:
            print(f"REVISIONE - l'elenco delle voci {file_elenco(d)} non e' nella forma che prepara scrive: senza, non si "
                  f"sa quali voci sono state mostrate prima. Per ripartire va tolto a mano quel solo file: la tabella delle "
                  f"risposte non si tocca, e le risposte alle voci di adesso restano valide")
            return 1
        mostrate |= di_prima[1]
    L = [f"# Revisione delle correzioni costruite — {titolo(d)}", "",
         f"PDF originale: [{d.pdf.name}]({d.dir.name}/{d.pdf.name.replace(' ', '%20')})", "",
         "Ogni voce è una correzione che il programma ha composto, dalle letture dei giudici o, dove la voce lo "
         "dice, dalla tua correzione o dalla tua descrizione di una formula: una «proposta», che entra nel .md solo se la dici giusta, oppure una correzione che i giudici hanno già scritto nel .md "
         "senza che una persona la vedesse. Questo file serve solo a guardare: per ogni voce guarda il ritaglio e "
         "confronta il testo di prima e quello di dopo. La risposta non si scrive qui: la dai a chi ti chiede la "
         "voce, con il suo numero.", ""]
    if not righe:
        # l'elenco si scrive anche vuoto, con il file, perche' esito e domande lavorino sul registro di ora
        L += ["Nel registro non c'è nessuna correzione costruita.", ""]
    doc, cache, cart = None, {}, d.raw / f"revisione-ritagli{d.suf}"
    if not senza_ritagli:
        try:
            import pypdfium2 as pdfium
        except ImportError:
            print("REVISIONE - a questo Python manca pypdfium2, e i ritagli non si fanno: con --senza-ritagli il file "
                  "porta il solo testo")
            return 1
        doc = pdfium.PdfDocument(str(d.pdf))
        cart.mkdir(parents=True, exist_ok=True)
    senza = 0
    try:
        for v, r in zip(voci, righe):
            dove = nel_md(d, r)
            # la forma che si legge del pezzo, e quella del pezzo allargato dentro il suo blocco, quando il blocco c'e'
            larghi = (allarga(dove[1], v["prima"]), allarga(dove[2], v["dopo"])) if dove else ((v["prima"], None), (v["dopo"], None))
            v["prima_leggibile"] = leggibile(v["prima"], larghi[0][1] if larghi[0][0] == v["prima"] else None)
            v["dopo_leggibile"] = leggibile(v["dopo"], larghi[1][1] if larghi[1][0] == v["dopo"] else None)
            v["prima_intera"], v["dopo_intera"] = leggibile(*larghi[0]), leggibile(*larghi[1])
            # una voce porta un simbolo solo se il blocco si individua, il pezzo sta in una formula da tutte e due le
            # parti, e l'espressione intera porta una lettera: «10» -> «100» in tre frasi, o «,0}» quando il blocco non
            # si individua, sono tre correzioni su tre cose diverse, e l'analogia fra loro non vale
            v["simbolo"] = bool(dove and all(dentro is True or "$" in pezzo for pezzo, dentro in larghi)
                                and re.search(r"[^\W\d_]", v["prima_intera"]))
            # che cosa il .md porta, e se la proposta e' approvata, si dicono ciascuno da cio' che si e' guardato: il
            # primo dal .md, il secondo dal registro. Le finestre leggono «nel_md» per non dire «il .md porta» un testo
            # che non porta
            v["nel_md"] = dove[0] if dove else ""
            # (approvata e' la riga che porta il commento dell'approvazione: «correggi» lo porta anche la riga chiusa
            # dalla rettifica, su una proposta che la persona ha detto sbagliata)
            approvata = (r.get("esito") or "").strip() == "correggi" and r.get("del_registro") == APPROVATA
            L += [f"### {v['voce']} — pagina {v['pagina']}"
                  + ("" if v["tipo"] != "proposta"
                     else (" — proposta approvata, " if approvata else " — proposta, ")
                     + ("già nel .md" if approvata and v["nel_md"] == "dentro"
                        else "ma il .md porta già il testo della correzione" if v["nel_md"] == "dentro"
                        else "non ancora nel .md" if v["nel_md"] == "fuori"
                        else "il punto non si ritrova con certezza nel .md")), ""]
            pagina = v["pagina"].strip()
            # il segno puo' stare nell'altra pagina di un paragrafo che ne prende due: il ritaglio e' di quella
            segno = C.caratteri_del_punto(d, r) or {}
            rosso = cart / f"{r['id']}-rosso.png"
            v["ritaglio"], v["riquadro"] = "", ""
            if doc is not None and pagina.isdigit() and 0 < int(pagina) <= len(doc):
                v["riquadro"] = ritaglio_della_voce(d, doc, cache, r, rosso)
                if v["riquadro"]:
                    v["ritaglio"] = f"{d.rel}revisione-ritagli{d.suf}/{rosso.name}"
            if v["ritaglio"]:
                L += [f"![pagina {segno['pagina'] if segno.get('altrove') and v['riquadro'] != 'senza riquadro' else pagina}]"
                      f"({v['ritaglio']})", ""]
                nota = nota_del_riquadro(v["riquadro"], v["prima"], v["dopo"])
                L += [nota, ""] if nota else []
            else:
                senza += 1
                L += [f"(senza ritaglio: cerca il testo a pagina {pagina} del PDF)", ""]
            L += [f"**Correzione:** `{v['prima']}` → `{v['dopo']}`", ""]
            if (v["prima_leggibile"], v["dopo_leggibile"]) != (v["prima"], v["dopo"]):
                L += [f"**Come si legge:** «{v['prima_leggibile']}» → «{v['dopo_leggibile']}»", ""]
            if (v["prima_intera"], v["dopo_intera"]) != (v["prima_leggibile"], v["dopo_leggibile"]):
                L += [f"**Nell'espressione intera:** «{v['prima_intera']}» → «{v['dopo_intera']}»", ""]
            L += [(f"**Perché il programma la propone:** " if v["tipo"] == "proposta"
                   else f"**Perché i giudici l'hanno scritta:** ") + v["commento"], ""]
            if dove:
                stato, com_era, com_e = dove
                L += ["**Prima della correzione:**", ""] + come_si_mostra(com_era.split(chr(10)), v["prima"]) + ["",
                      "**Dopo la correzione**" + (" (è già nel .md):" if stato == "dentro" else " (non è ancora nel .md):"),
                      ""] + come_si_mostra(com_e.split(chr(10)), v["dopo"]) + [""]
            else:
                L += ["(il blocco del .md non si individua con certezza, e non si mostra: guarda il ritaglio e la correzione)", ""]
    finally:
        if doc is not None:
            doc.close()
    V = verifica_caricata()
    if V is not None and any(v["tipo"] == "proposta" for v in voci):
        f_s = scrivi_simboli(V)
        L[6:6] = [f"Se una proposta è sbagliata, puoi dare la rettifica: il testo giusto come lo vedi sulla pagina. "
                  f"I simboli da copiare stanno in [{f_s.name}]({f_s.name}).", ""]
    f = file_revisione(d)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(chr(10).join(L) + chr(10), encoding="utf-8", newline=chr(10))
    file_elenco(d).write_text(json.dumps({"voci": voci, "mostrate": sorted(list(m) for m in mostrate)},
                                         ensure_ascii=False, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(f"REVISIONE - {titolo(d)}: {len(voci)} correzioni costruite, {senza} senza ritaglio -> {f}")
    return 0


def carica(d: C.Doc) -> tuple[list[dict], dict[tuple[str, str], dict]] | None:
    """Le voci che prepara ha mostrato e le risposte gia' date. None, dopo aver detto perche', se manca un file, se il
    registro non porta piu' le correzioni dell'elenco, o se la tabella delle risposte non e' nella forma che questo
    programma scrive."""
    f_el, f_ris = file_elenco(d), file_risposte(d)
    reg = registro(d)
    if reg is None:
        return None
    if not f_el.exists():
        print(f"REVISIONE - manca l'elenco delle voci {f_el}: lancia prima prepara")
        return None
    letto = leggi_elenco(d)
    if letto is None:
        print(f"REVISIONE - l'elenco delle voci {f_el} non e' nella forma che prepara scrive")
        return None
    voci, mostrate = letto
    prop = proposte(d)
    if prop is None:
        return None
    for v in voci:
        v.setdefault("tipo", "entrata")
    chiavi = [(v["id"], v["impronta"], v["tipo"]) for v in voci]
    if chiavi != [(v["id"], v["impronta"], v["tipo"]) for v in voci_del_registro(reg, prop)]:
        print(f"REVISIONE - {titolo(d)}: nel registro le correzioni costruite non sono piu' quelle che prepara ha "
              f"mostrato: rilancia prepara. Le risposte gia' date restano.")
        return None
    risposte: dict[tuple[str, str], dict] = {}
    if f_ris.exists():
        try:
            campi, righe = C.leggi_csv(f_ris)
        except (UnicodeDecodeError, csv.Error) as e:
            print(f"REVISIONE - la tabella delle risposte {f_ris} non si legge ({type(e).__name__}): non e' in UTF-8, o "
                  f"non e' un CSV")
            return None
        if campi != CAMPI_RISPOSTE:
            print(f"REVISIONE - la tabella delle risposte {f_ris} non ha le colonne che questo programma scrive")
            return None
        for n, r in enumerate(righe, 2):
            chiave = (r["id"], r["impronta"])
            if None in r or None in r.values() or r["esito"] not in ESITI or chiave in risposte \
                    or not (r["chi"] or "").strip() \
                    or (r["esito"] == "giusta" and (r["testo"] or "").strip()):
                print(f"REVISIONE - la tabella delle risposte {f_ris}, riga {n}: non e' nella forma che questo "
                      f"programma scrive")
                return None
            if chiave not in mostrate:
                print(f"REVISIONE - la tabella delle risposte {f_ris}, riga {n}: una risposta a una voce che prepara "
                      f"non ha mai mostrato ({r['id']})")
                return None
            risposte[chiave] = r
    return voci, risposte


ALTRO = "{ALTRO}"
COME_SI_CHIEDE = (
    "Una voce per volta. Prima il ritaglio della voce in chat, poi la finestra «giudizio» con lo strumento delle "
    "domande: intestazione, domanda, etichette e descrizioni delle scelte si copiano alla lettera, senza riscrivere "
    "il prima e il dopo e senza aggiungere scelte. Una scelta con «argomenti» si registra subito; una con «segue» "
    "apre la finestra di quel nome, e si registra la risposta data lì; una con «ritaglio» non è una risposta e non "
    "si registra: si lancia python revisione.py ritaglio <pdf> [--nome sezione] <argomenti di «ritaglio»>, si mostra "
    "alla persona l'immagine che il comando nomina, e si riapre la stessa finestra. "
    "Ciò che la persona scrive nel campo libero "
    "della finestra vale come dice «altro»: negli argomenti il segno " + ALTRO + " è il suo testo, alla lettera. "
    "La risposta si registra con: python revisione.py rispondi <pdf> [--nome sezione] --id <id> --impronta <impronta> "
    "<argomenti> --chi \"<nome della persona>\". Se rispondi rifiuta, alla persona si dice il suo messaggio com'è.")


def differenza(prima: str, dopo: str) -> str:
    """Cio' che la persona non vedrebbe leggendo i due testi: una differenza di sole maiuscole, o di soli spazi."""
    if prima != dopo and "".join(prima.split()) == "".join(dopo.split()):
        return "I due testi hanno le stesse lettere: cambiano solo gli spazi."
    if prima != dopo and prima.lower() == dopo.lower():
        return "I due testi hanno le stesse lettere: cambiano solo maiuscole e minuscole."
    return ""


def come_si_dice(m: dict) -> dict:
    """Come le finestre e il controllo in chat dicono il prima e il dopo di una voce: le scritte sopra i due testi,
    e il testo di prima come lo nomina la scelta che non vuole la correzione. Il prima si dice «il .md porta» solo
    quando prepara ha trovato il blocco e il blocco porta il prima («fuori»); se porta il dopo («dentro»), o se il
    blocco non si individua o l'elenco e' di prima che lo dicesse («incerto»), il prima si dice come il testo senza
    la correzione, e nel caso incerto una riga dice che il programma non sa che cosa il .md porta."""
    proposta = m["tipo"] == "proposta"
    fuori = proposta and m.get("nel_md") == "fuori"
    dentro = proposta and m.get("nel_md") == "dentro"
    incerto = proposta and not (fuori or dentro)
    senza = dentro or incerto
    # una proposta del lettore delle formule lo dice, con le parole della persona da cui nasce, che il commento porta
    commento = m.get("commento") or ""
    da_formule = (commento[len(persona.PROPOSTA_DELLE_FORMULE):].lstrip(" ,").rstrip(" .:")
                  if proposta and commento.startswith(persona.PROPOSTA_DELLE_FORMULE) else None)
    if da_formule is not None:
        origine = "il lettore delle formule" + (f", {da_formule}" if da_formule else "")
        etichetta = (f"Il .md porta già il testo che propone {origine}:" if dentro
                     else f"Proposta del lettore delle formule{', ' + da_formule if da_formule else ''}. Lo cambia in:")
    else:
        etichetta = ("Il .md porta già il testo della correzione proposta:" if dentro
                     else "La correzione proposta lo cambia in:" if proposta
                     else "La correzione dei giudici lo ha cambiato in:")
    return {"proposta": proposta, "fuori": fuori, "dentro": dentro, "incerto": incerto, "senza": senza,
            "etichetta_md": ("Senza la correzione il testo sarebbe:" if senza else "Il .md porta:" if proposta
                             else "Il .md portava:"),
            "etichetta_proposta": etichetta,
            "com_era": ("il testo senza la correzione" if senza else "il testo del .md" if proposta
                        else "il testo di prima della correzione"),
            "non_ritrovato": [NON_RITROVATO] if incerto else []}


def finestre(m: dict, documento: str, voci: int) -> list[dict]:
    """Le finestre con cui chiedere una voce a una persona, composte qui e non da chi fa le domande: il testo
    della domanda e delle scelte viene dal prima e dal dopo come si leggono sulla pagina, e chi lo riscrive a mano
    puo' cambiare cio' che la persona giudica. La prima chiede il giudizio; dopo una «sbagliata» la seconda chiede
    che cosa c'e' di giusto: su una proposta il campo libero porta la rettifica, il testo giusto come si legge
    sulla pagina, e su una correzione gia' entrata il perche'. Ogni scelta porta gli argomenti con cui rispondi la
    registra."""
    n = m["progressivo"].split(" di ")[0]
    dice = come_si_dice(m)
    proposta, fuori, dentro, senza = dice["proposta"], dice["fuori"], dice["dentro"], dice["senza"]
    non_ritrovato = dice["non_ritrovato"]
    prima = m["prima_leggibile"] or "(niente)"
    dopo = m["dopo_leggibile"] or "(niente)"
    intestazione = f"Voce {n}/{voci}" if len(f"Voce {n}/{voci}") <= 12 else f"{n}/{voci}"[:12]
    diff = differenza(m["prima_leggibile"], m["dopo_leggibile"])
    intera = ([f"Nell'espressione intera: «{m['prima_intera']}» diventa «{m['dopo_intera']}»."]
              if (m["prima_intera"], m["dopo_intera"]) != (m["prima_leggibile"], m["dopo_leggibile"]) else [])
    piede = f"({documento}, pagina {m['pagina']}, {m['voce']})"
    # non e' una risposta: e' un fatto sul ritaglio, non sul testo. La voce resta senza risposta, e si chiede di nuovo
    # con il ritaglio che il comando ritaglio scrive
    non_leggo = {"etichetta": "Non riesco a leggerlo",
                 "descrizione": "Nel ritaglio non riesco a leggere il punto: ne guardo uno più grande, e poi rispondo.",
                 "ritaglio": ["--id", m["id"], "--impronta", m["impronta"]]}
    giudizio = {
        "nome": "giudizio", "intestazione": intestazione,
        "domanda": "\n".join(
            [f"Voce {m['progressivo']}.", dice["etichetta_md"], f"«{prima}»", dice["etichetta_proposta"],
             f"«{dopo}»"] + ([diff] if diff else []) + intera + non_ritrovato
            + ["Guarda il ritaglio della pagina: la correzione è giusta?",
               "Nel campo libero puoi scrivere le tue parole: valgono come «sbagliata».", piede]),
        "scelte": [
            {"etichetta": "La correzione è giusta", "descrizione": "Sulla pagina leggo il testo della correzione.",
             "argomenti": ["--esito", "giusta"]},
            {"etichetta": "La correzione è sbagliata",
             "descrizione": "Sulla pagina non leggo il testo della correzione. Poi dico "
             + ("qual è il testo giusto." if proposta else "che cosa leggo."), "segue": "perche"},
            non_leggo],
        "altro": {"argomenti": ["--esito", "sbagliata", "--testo", ALTRO]}}
    com_era = dice["com_era"]
    perche = {
        "nome": "perche", "intestazione": intestazione,
        "domanda": "\n".join(
            [f"Voce {m['progressivo']}: hai detto che la correzione è sbagliata.",
             f"Senza la correzione: «{prima}»" if senza else f"Il .md {'porta' if proposta else 'portava'}: «{prima}»",
             f"La correzione, che il .md porta già: «{dopo}»" if dentro else f"La correzione: «{dopo}»"]
            + non_ritrovato
            + (["Qual è il testo giusto, come lo leggi sulla pagina? Scrivilo nel campo libero: i simboli si copiano "
                "da simboli-da-copiare.md, l'apice si scrive con ^ e il pedice con _."] if proposta
               else ["Che cosa leggi sulla pagina? Scrivilo nel campo libero, con le tue parole."]) + [piede]),
        "scelte": [
            {"etichetta": "Giusto senza correzione" if senza else "Il .md è già giusto" if proposta else "Era giusto prima",
             "descrizione": f"Sulla pagina leggo {com_era}: la correzione non serve."
             + (" Il punto si chiude." if fuori else " Il punto resta aperto." if senza else ""),
             "argomenti": ["--esito", "sbagliata", "--testo", f"sulla pagina la persona legge {com_era}"]
             + (["--md-giusto"] if fuori else [])},
            {"etichetta": "Sbagliati tutti e due",
             "descrizione": f"Sulla pagina non leggo nè {com_era} nè la correzione, e il testo giusto non lo scrivo qui.",
             "argomenti": ["--esito", "sbagliata", "--testo",
                           f"sulla pagina la persona non legge nè {com_era} nè la correzione; il testo giusto non è dato"]},
            non_leggo],
        "altro": {"argomenti": ["--esito", "sbagliata", "--rettifica" if proposta else "--testo", ALTRO]}}
    return [giudizio, perche]


def da_chiedere(d: C.Doc) -> tuple[list[dict], list[dict]] | None:
    """Le voci che prepara ha mostrato e, di quelle, le voci senza risposta con cio' che serve a chiederle: il posto
    nel documento, il prima e il dopo come si leggono, le voci uguali e le finestre. None, dopo aver detto perche',
    se carica si ferma."""
    stato = carica(d)
    if stato is None:
        return None
    voci, risposte = stato
    mancano = [dict({k: v[k] for k in CAMPI_VOCE}, tipo=v["tipo"], simbolo=bool(v.get("simbolo")),
                    progressivo=f"{n} di {len(voci)}",
                    prima_leggibile=v.get("prima_leggibile") or leggibile(v["prima"]),
                    dopo_leggibile=v.get("dopo_leggibile") or leggibile(v["dopo"]))
               for n, v in enumerate(voci, 1) if (v["id"], v["impronta"]) not in risposte]
    for m, v in zip(mancano, (v for v in voci if (v["id"], v["impronta"]) not in risposte)):
        m["prima_intera"] = v.get("prima_intera") or m["prima_leggibile"]
        m["dopo_intera"] = v.get("dopo_intera") or m["dopo_leggibile"]
        m["ritaglio"], m["riquadro"] = v.get("ritaglio", ""), v.get("riquadro", "")
        m["nel_md"] = v.get("nel_md", "")
    for m in mancano:
        m["uguali"] = [] if not m["simbolo"] else [w["voce"] for w in mancano if w is not m and w["simbolo"]
                       and (w["prima_intera"], w["dopo_intera"]) == (m["prima_intera"], m["dopo_intera"])]
    for m in mancano:
        m["finestre"] = finestre(m, titolo(d), len(voci))
    return voci, mancano


def domande(d: C.Doc) -> int:
    chiesto = da_chiedere(d)
    if chiesto is None:
        return 1
    voci, mancano = chiesto
    print(json.dumps({"documento": titolo(d), "voci": len(voci), "forma_leggibile": verifica_caricata() is not None,
                      "come_si_chiede": COME_SI_CHIEDE, "senza_risposta": mancano}, ensure_ascii=False, indent=1))
    return 0


def rispondi(d: C.Doc, rid: str, imp: str, esito_v: str, testo: str, chi: str, sostituisci: bool,
             rettifica: str = "", md_giusto: bool = False, riservate: frozenset = frozenset(),
             descrizione: str = "") -> int:
    """Registra la risposta della persona a una voce. riservate sono le voci di questo documento, (id, impronta), a cui
    la persona ha dato una risposta che si registra subito dopo, come quelle del controllo in chat: l'analogia
    non le riempie, e ognuna prende la risposta che la persona le ha dato. descrizione accompagna una «sbagliata» in
    cui la persona descrive il problema senza il testo giusto: su una proposta entra nel commento della riga, che resta
    aperta e torna alla persona; su una correzione gia' entrata sta fra le risposte, come ogni «sbagliata»."""
    stato = carica(d)
    if stato is None:
        return 1
    voci, risposte = stato
    voce = next((v for v in voci if (v["id"], v["impronta"]) == (rid, imp)), None)
    testo, chi = " ".join((testo or "").split()), (chi or "").strip()
    rettifica = " ".join((rettifica or "").split())
    descrizione = " ".join((descrizione or "").split())
    if voce is None:
        print(f"REVISIONE - nessuna voce mostrata ha l'identificativo {rid} con l'impronta {imp}: niente registrato")
        return 1
    if md_giusto and (esito_v != "sbagliata" or voce["tipo"] != "proposta" or rettifica):
        print(f"REVISIONE - {voce['voce']}: «il .md e' gia' giusto» accompagna una «sbagliata» su una proposta, senza "
              f"rettifica: una rettifica dice che il .md e' da cambiare, e una correzione gia' entrata nel registro si "
              f"annulla con {come_si_annulla(d, rid)}. Niente registrato")
        return 1
    if descrizione and (esito_v != "sbagliata" or rettifica or md_giusto):
        print(f"REVISIONE - {voce['voce']}: una descrizione accompagna una «sbagliata» senza rettifica e senza «il .md "
              f"e' gia' giusto»: dice che cosa non va, non quale sia il testo giusto. Niente registrato")
        return 1
    if rettifica and (esito_v != "sbagliata" or voce["tipo"] != "proposta"):
        print(f"REVISIONE - {voce['voce']}: la rettifica accompagna una «sbagliata» su una proposta; una correzione "
              f"gia' entrata nel registro si annulla con {come_si_annulla(d, rid)}. Niente registrato")
        return 1
    if md_giusto and voce.get("nel_md") == "dentro":
        print(f"REVISIONE - {voce['voce']}: il .md porta gia' il testo della correzione, e «il .md e' gia' giusto» "
              f"chiuderebbe il punto su un testo che la persona ha detto sbagliato. Niente registrato")
        return 1
    # «il .md e' gia' giusto» chiude il punto solo dove prepara ha visto che il .md porta il prima: dove non l'ha visto,
    # il .md puo' portare proprio il testo che la persona ha detto sbagliato
    if md_giusto and "nel_md" not in voce:
        print(f"REVISIONE - {voce['voce']}: l'elenco delle voci e' di un prepara che non diceva che cosa il .md porta, e "
              f"«il .md e' gia' giusto» chiuderebbe il punto su un testo che il programma non ha visto: rilancia "
              f"prepara, che lo dice. Niente registrato")
        return 1
    # (e sul .md di adesso, non su quello che prepara ha visto: un .md rigenerato dopo puo' portare gia' il dopo)
    riga_ora = next((r for r in registro(d) or [] if r["id"] == rid), None) if md_giusto else None
    dove_ora = nel_md(d, dict(riga_ora, prima=voce["prima"], dopo=voce["dopo"])) if riga_ora else None
    if md_giusto and voce.get("nel_md") == "fuori" and (dove_ora is None or dove_ora[0] != "fuori"):
        print(f"REVISIONE - {voce['voce']}: il .md e' cambiato da quando prepara l'ha guardato, e «il .md e' gia' "
              f"giusto» chiuderebbe il punto su un testo che la finestra non ha mostrato: rilancia prepara. "
              f"Niente registrato")
        return 1
    if md_giusto and voce.get("nel_md") != "fuori":
        print(f"REVISIONE - {voce['voce']}: il programma non ha ritrovato con certezza il punto nel .md, e «il .md e' "
              f"gia' giusto» chiuderebbe il punto su un testo che non ha visto: la risposta si da' senza --md-giusto, "
              f"e il punto resta aperto. Niente registrato")
        return 1
    if esito_v == "giusta" and testo:
        print(f"REVISIONE - {voce['voce']}: una risposta «giusta» non porta un testo; se la persona ha scritto "
              f"qualcosa, la risposta e' «sbagliata» con le sue parole. Niente registrato")
        return 1
    if esito_v == "sbagliata" and not testo and not rettifica:
        print(f"REVISIONE - {voce['voce']}: una risposta «sbagliata» porta il perche', con le parole della persona, "
              f"--testo \"...\", o la rettifica, --rettifica \"...\": e' cio' su cui la correzione si rifa'. "
              f"Niente registrato")
        return 1
    if not chi:
        print(f"REVISIONE - {voce['voce']}: manca il nome di chi risponde. Niente registrato")
        return 1
    prima = risposte.get((rid, imp))
    if prima and not sostituisci:
        print(f"REVISIONE - {voce['voce']} ha gia' la sua risposta ({prima['esito']}"
              f"{': ' + prima['testo'] if prima['testo'] else ''}): niente registrato. Per cambiarla, --sostituisci")
        return 1
    # (una riga che porta gia' lo stesso «ok» - il registro scritto e la tabella delle risposte no, per un errore fra
    # le due scritture - non ferma: la risposta si registra, e il registro non si riscrive)
    if (not prima and esito_v == "sbagliata" and voce["tipo"] == "proposta" and not riga_aperta(d, rid)
            and not (md_giusto and chiusa_con_ok(d, rid))
            and not (rettifica and rettifica_gia_scritta(d, voce, rettifica))
            and not (descrizione and descrizione_gia_scritta(d, rid, chi, descrizione))):
        # una riga chiusa da una «sbagliata» della persona - «il .md e' gia' giusto», o una rettifica - porta gia' la
        # sua risposta, e fra le risposte puo' mancare per un errore fra le due scritture: il rimedio e' ridare quella,
        # non annullare una chiusura giusta
        sua = risposta_nella_riga(d, rid)
        if sua:
            print(f"REVISIONE - {voce['voce']}: la riga {rid} del registro porta gia' una «sbagliata» della persona, "
                  f"{sua[0]}, e questa risposta direbbe un'altra cosa. Se fra le risposte manca, si ridà quella stessa "
                  f"risposta, {sua[1]}; se e' un'altra la risposta giusta, {sua[2]}. Niente registrato")
        elif esito_della_riga(d, rid):
            print(f"REVISIONE - {voce['voce']}: la riga {rid} del registro e' gia' chiusa, e una «sbagliata» qui direbbe "
                  f"il contrario del registro; se la chiusura e' da ritirare, si annulla con {come_si_annulla(d, rid)}. "
                  f"Niente registrato")
        else:
            # l'esito e' vuoto: la riga porta un commento - una rettifica rimasta da scrivere a mano, un annullamento
            # - o una correzione scritta a mano, e non e' chiusa
            print(f"REVISIONE - {voce['voce']}: la riga {rid} del registro non e' chiusa, ma porta gia' un commento o una "
                  f"correzione scritta a mano; una risposta diversa da quella che la riga porta si da' dopo aver "
                  f"sistemato quella riga nel registro. Niente registrato")
        return 1
    if prima and voce["tipo"] == "proposta" and not riga_aperta(d, rid):
        # la risposta di prima ha gia' scritto nel registro, a nome della persona: si annulla con il comando, come
        # ogni chiusura
        print(f"REVISIONE - {voce['voce']}: la risposta di {prima['chi']} e' gia' scritta nel registro; per tornare "
              f"indietro si annulla la chiusura con {come_si_annulla(d, rid)}, e il punto torna aperto alla persona. "
              f"Niente registrato")
        return 1
    oggi = datetime.date.today().isoformat()
    detto = testo + (" — " if testo and rettifica else "") + (f"rettifica: «{rettifica}»" if rettifica else "")
    nuove = {(rid, imp): {"id": rid, "impronta": imp, "esito": esito_v, "testo": detto, "chi": chi, "quando": oggi}}
    gruppo = [voce]
    esito_rett = ""
    if rettifica:
        # il testo della persona, nella forma del .md con la tabella dei simboli: entra a suo nome; se la forma non si
        # scrive senza scegliere al posto suo, la rettifica resta nel commento della riga, che rimane aperta
        cambio, dopo, motivo = cambio_ridato(d, voce, rettifica)
        if dopo:
            cambio.update(chi=chi, quando=oggi)
            esito_rett = f"; la rettifica e' scritta nel registro a nome della persona, «{voce['prima']}» -> «{dopo}»"
        else:
            esito_rett = (f"; la rettifica non si scrive da sola ({motivo}): resta nel commento della riga, da "
                          f"scrivere a mano")
        if scrivi_nel_registro(d, [(voce, cambio)]) is None:
            return 1
    if descrizione and voce["tipo"] == "proposta":
        # la proposta e' sbagliata, e il testo giusto la persona non lo da': la descrizione entra nel commento della
        # riga, che resta senza esito; i giudici non richiudono una riga commentata, e il punto torna alla persona
        if scrivi_nel_registro(d, [(voce, dict(commento=persona.commento_descritto(chi, oggi, descrizione)))]) is None:
            return 1
        esito_rett = ("; la descrizione e' scritta nel commento della riga a nome della persona, e il punto resta "
                      "aperto")
    if md_giusto:
        # la correzione e' sbagliata, e conta cosi' nella misura; ma la persona ha detto che il .md e' giusto, e il
        # punto si chiude a suo nome: lasciato aperto, le verrebbe chiesto di nuovo
        if scrivi_nel_registro(d, [(voce, dict(esito="ok", chi=chi, quando=oggi, commento=MD_GIUSTO))]) is None:
            return 1
        esito_rett = "; il punto e' chiuso nel registro con «ok» a nome della persona, e il .md resta com'e'"
    per_analogia: list[str] = []
    restano: list[str] = []
    nota_sezioni = ""
    if esito_v == "giusta" and voce["tipo"] == "proposta":
        # le voci uguali, la stessa correzione sullo stesso simbolo, in tutto il documento - per un libro in ogni
        # sezione -: due «giusta» della persona valgono per le altre, se nessuna del gruppo e' «sbagliata»;
        # altrimenti la persona le vede una per una
        altre, mute = altre_sezioni(d)
        sezioni = [(d, voci, risposte)] + ([] if mute else altre)
        if mute:
            nota_sezioni = (f"; l'analogia resta dentro questa sezione, perche' le sezioni {', '.join(mute)} non si "
                            f"leggono e una loro «sbagliata» non si vedrebbe")
        gruppo = [(ds, w) for ds, vs, _ in sezioni for w in vs
                  if w["tipo"] == "proposta" and w.get("simbolo") and voce.get("simbolo") and intera(w) == intera(voce)]
        if not voce.get("simbolo"):
            gruppo = [(d, voce)]
        risp = {id(ds): rs for ds, _, rs in sezioni}
        date = [(ds, w) for ds, w in gruppo if (w["id"], w["impronta"]) in risp[id(ds)] or w is voce]
        nuove_per = {id(ds): {} for ds, _, _ in sezioni}
        nuove_per[id(d)] = nuove
        if len(gruppo) > 2 and len(date) >= 2 and all(
                # (della voce a cui si risponde vale la risposta di adesso, non quella che --sostituisci cambia)
                (nuove[(rid, imp)] if w is voce else risp[id(ds)][(w["id"], w["impronta"])])["esito"] == "giusta"
                for ds, w in date):
            viste = ", ".join(nome_voce(ds, w, d) for ds, w in date)
            # una voce la cui riga porta la descrizione di una persona resta a una persona: la descrizione dice che li'
            # il testo e' sbagliato, e la correzione vi entra solo se qualcuno ha visto quella voce
            descritte = {id(ds): {r["id"] for r in registro(ds) or []
                                  if persona.descrizioni_del_commento(r.get("commento") or "")}
                         for ds, _, _ in sezioni}
            for ds, w in gruppo:
                if ((w["id"], w["impronta"]) not in risp[id(ds)] and w is not voce
                        and w["id"] in descritte[id(ds)]):
                    restano.append(nome_voce(ds, w, d))
                elif ((w["id"], w["impronta"]) not in risp[id(ds)] and w is not voce
                        and not (ds is d and (w["id"], w["impronta"]) in riservate)):
                    nuove_per[id(ds)][(w["id"], w["impronta"])] = {
                        "id": w["id"], "impronta": w["impronta"], "esito": "giusta", "testo": "",
                        "chi": f"{chi} (per analogia con {viste})", "quando": oggi}
                    per_analogia.append(nome_voce(ds, w, d))
        for ds, _, rs in sezioni:
            da_scrivere = [w for dd, w in gruppo if dd is ds and (w["id"], w["impronta"]) in nuove_per[id(ds)]]
            if not da_scrivere:
                continue
            cambi = [(w, dict(dopo=w["dopo"], esito="correggi", chi=nuove_per[id(ds)][(w["id"], w["impronta"])]["chi"],
                              quando=oggi, commento=APPROVATA)) for w in da_scrivere]
            if scrivi_nel_registro(ds, cambi) is None:
                if ds is d:
                    return 1
                nota_sezioni += f"; nella sezione {ds.nome} l'analogia non si e' scritta"
                continue
            if ds is not d:
                rs.update(nuove_per[id(ds)])
                C.scrivi_csv(file_risposte(ds), CAMPI_RISPOSTE, list(rs.values()))
    risposte.update(nuove)
    C.scrivi_csv(file_risposte(d), CAMPI_RISPOSTE, list(risposte.values()))
    mancano = sum(1 for v in voci if (v["id"], v["impronta"]) not in risposte)
    print(f"REVISIONE - {voce['voce']} registrata: {esito_v}{': ' + detto if detto else ''}"
          + (f" (prima: {prima['esito']}{': ' + prima['testo'] if prima['testo'] else ''})" if prima else "")
          + (f"; per analogia anche {', '.join(per_analogia)}" if per_analogia else "")
          + (f"; restano alla persona, perche' la riga porta la descrizione di un problema: {', '.join(restano)}"
             if restano else "")
          + nota_sezioni
          + ("; la correzione e' scritta nel registro a nome della persona: verifica.py --aggiorna la porta nel .md"
             if esito_v == "giusta" and voce["tipo"] == "proposta" else "")
          + esito_rett
          + (f"; la correzione resta nel registro e nel .md finche' la riga {rid} non si annulla, con "
             f"{come_si_annulla(d, rid)}" if esito_v == "sbagliata" and voce["tipo"] != "proposta" else "")
          + f"; restano {mancano} voci senza risposta su {len(voci)}")
    return 0


def altre_sezioni(d: C.Doc) -> tuple[list[tuple[C.Doc, list[dict], dict]], list[str]]:
    """Le altre sezioni dello stesso libro che prepara ha gia' mostrato, con le loro voci e risposte; e i nomi di
    quelle che non si leggono. Un documento senza sezioni non ne ha."""
    if not d.nome:
        return [], []
    altre, mute = [], []
    for f in sorted(d.raw.glob("revisione-elenco-*.json")):
        nome = f.name[len("revisione-elenco-"):-len(".json")]
        if nome == d.nome:
            continue
        ds = C.Doc(d.pdf, nome)
        stato = carica(ds)
        if stato is None:
            mute.append(nome)
        else:
            altre.append((ds, stato[0], stato[1]))
    return altre, mute


def nome_voce(ds: C.Doc, w: dict, d: C.Doc) -> str:
    """La voce, con la sezione davanti quando non e' quella della risposta."""
    return w["voce"] if ds is d else f"{ds.nome} {w['voce']}"


def intera(v: dict) -> tuple[str, str]:
    """L'espressione intera di una voce, prima e dopo: due voci con la stessa sono la stessa correzione sullo stesso
    simbolo."""
    return (v.get("prima_intera") or leggibile(v["prima"]), v.get("dopo_intera") or leggibile(v["dopo"]))


def riga_aperta(d: C.Doc, rid: str) -> bool:
    """La riga rid del registro, aperta come dice aperta(): nessuno l'ha chiusa, annullata o commentata, e il suo
    dopo, se ne porta uno, l'ha scritto un programma."""
    return any(r["id"] == rid and risponde(r) for r in registro(d) or [])


def cambio_della_rettifica(voce: dict, rettifica: str) -> tuple[dict, str | None, str]:
    """Cio' che la rettifica di una persona a una proposta scrive nella riga del registro: il suo testo nella forma
    del .md, con l'esito «correggi», se la forma non chiede di scegliere al posto suo; altrimenti il solo commento,
    con la rettifica e il perche', e la riga senza esito. Rende anche il dopo scritto, o None, e il perche'."""
    dopo, motivo = in_latex(rettifica, voce["prima"], verifica_caricata())
    if dopo:
        return dict(dopo=dopo, esito="correggi", commento=RETTIFICATA), dopo, motivo
    return dict(commento=RETTIFICA_APERTA + f"«{rettifica}» ({motivo})"), None, motivo


def rettifica_nella_riga(r: dict, v: dict, cambio: dict) -> bool:
    """La riga r porta gia' cio' che questa rettifica alla voce v scriverebbe: il registro scritto e la tabella
    delle risposte no, per un errore fra le due scritture."""
    esito_r = (r.get("esito") or "").strip()
    if cambio.get("commento") == RETTIFICATA:
        return (esito_r == "correggi" and proprio(r) == RETTIFICATA
                and (r.get("prima"), r.get("dopo")) == (v["prima"], cambio.get("dopo")))
    return (not esito_r and (cambio.get("commento") or "").startswith(RETTIFICA_APERTA)
            and proprio(r) == cambio["commento"])


def cambio_ridato(d: C.Doc, voce: dict, rettifica: str) -> tuple[dict, str | None, str]:
    """Come cambio_della_rettifica, e in piu' la rettifica ridata nella forma del .md: se la riga della voce porta gia'
    una rettifica scritta, con il prima della voce, e la persona ridà quel dopo com'e' - e' cio' che il programma le
    mostra, perche' le parole di prima stavano nella risposta persa -, il cambio e' quello della riga."""
    for r in registro(d) or []:
        if (r["id"] == voce["id"] and (r.get("esito") or "").strip() == "correggi" and proprio(r) == RETTIFICATA
                and r.get("prima") == voce["prima"] and r.get("dopo") == rettifica):
            return dict(dopo=rettifica, esito="correggi", commento=RETTIFICATA), rettifica, ""
    return cambio_della_rettifica(voce, rettifica)


def rettifica_gia_scritta(d: C.Doc, voce: dict, rettifica: str) -> bool:
    """La riga della voce porta gia' questa stessa rettifica, con le parole della persona o nella forma del .md."""
    cambio = cambio_ridato(d, voce, rettifica)[0]
    return any(r["id"] == voce["id"] and rettifica_nella_riga(r, voce, cambio) for r in registro(d) or [])


def descrizione_gia_scritta(d: C.Doc, rid: str, chi: str, descrizione: str) -> bool:
    """La riga rid porta gia' questa descrizione di questa persona, senza esito e senza altri commenti: il registro
    scritto e la tabella delle risposte no, per un errore fra le due scritture."""
    return any(r["id"] == rid and not (r.get("esito") or "").strip()
               and persona.solo_descrizioni(r.get("commento") or "")
               and persona.descrizione_gia_scritta(r.get("commento") or "", chi, descrizione)
               for r in registro(d) or [])


def esito_della_riga(d: C.Doc, rid: str) -> str:
    """L'esito che la riga rid del registro porta, o vuoto."""
    return next(((r.get("esito") or "").strip() for r in registro(d) or [] if r["id"] == rid), "")


def come_si_annulla(d: C.Doc, rid: str) -> str:
    """Il comando che annulla la chiusura della riga rid: lo si dice alla persona, che cosi' non apre il registro."""
    nome = f" --nome {d.nome}" if d.nome else ""
    return f'revisione.py annulla <pdf>{nome} --id {rid} --chi "Nome" --perche "..."'


def risposta_nella_riga(d: C.Doc, rid: str) -> tuple[str, str, str] | None:
    """La «sbagliata» della persona che la riga rid del registro porta gia': che cosa ha detto, come la si ridà, e che
    cosa si fa se la risposta giusta e' un'altra; o None, se la riga non ne porta una."""
    annulla = f"si annulla prima la chiusura, con {come_si_annulla(d, rid)}"
    for r in registro(d) or []:
        if r["id"] != rid:
            continue
        esito_r, commento = (r.get("esito") or "").strip(), proprio(r)
        if esito_r == "ok" and commento == MD_GIUSTO:
            return "che il .md e' gia' giusto", "con --md-giusto e il perche' in --testo", annulla
        if esito_r == "correggi" and commento == RETTIFICATA:
            dopo = r.get("dopo") or ""
            return (f"con la rettifica scritta nel registro («{dopo}»)",
                    f"con --rettifica e le parole di prima, o il testo «{dopo}» com'e' nella riga", annulla)
        if not esito_r and commento.startswith(RETTIFICA_APERTA):
            # (il commento porta la rettifica con le parole della persona, fra «»: ridata uguale, si riconosce)
            m = re.match(re.escape(RETTIFICA_APERTA) + r"«(.*)» \(", commento, re.S)
            parole = f" «{m.group(1)}»" if m else ""
            return (f"con una rettifica rimasta nel commento{parole}", f"con --rettifica e il testo{parole or ' di prima'}",
                    f"la si scrive a mano nel registro, nella riga {rid}: l'esito e la correzione, o il perche' nel "
                    "commento al posto della rettifica; scritto l'esito, o tolta la rettifica dal commento, "
                    "revisione.py non mostra piu' la voce")
    return None


def chiusa_con_ok(d: C.Doc, rid: str) -> bool:
    """La riga rid del registro, chiusa da «il .md e' gia' giusto» della persona."""
    return any(r["id"] == rid and (r.get("esito") or "").strip() == "ok" and proprio(r) == MD_GIUSTO
               for r in registro(d) or [])


def scrivi_nel_registro(d: C.Doc, cambi: list[tuple[dict, dict]]) -> int | None:
    """Scrive nel registro, a nome della persona, cio' che la sua risposta a una proposta decide: la «giusta», con il
    prima e il dopo della proposta; la rettifica, con il prima della proposta e il dopo suo, o nel commento; «il .md
    e' gia' giusto», con l'esito «ok», e il prima e il dopo della riga restano quelli che ha. None,
    senza scrivere niente, se una delle righe non e' piu' aperta o la proposta e' cambiata dopo che prepara l'ha
    mostrata: la persona ha risposto a quella che ha visto. Una riga che porta gia' la stessa «giusta» - il registro
    scritto e la tabella delle risposte no, per un errore fra le due scritture - non si riscrive e non ferma: la
    risposta si puo' registrare."""
    f_reg = d.f("registro")
    try:
        R = persona.Registro(f_reg)
    except persona.FuoriForma as e:
        print(f"REVISIONE - il registro {f_reg} {e}: niente scritto")
        return None
    reg = R.righe
    prop = proposte(d)
    if prop is None:
        return None
    per_id = {r["id"]: r for r in reg}
    gia = set()
    for v, cambio in cambi:
        r, p = per_id.get(v["id"]), prop.get(v["id"])
        if (r is not None and p is not None and cambio.get("commento") == APPROVATA
                and (p["prima"], p["dopo"]) == (v["prima"], v["dopo"]) and (r.get("esito") or "").strip() == "correggi"
                and proprio(r) == APPROVATA and (r.get("prima"), r.get("dopo")) == (v["prima"], v["dopo"])):
            gia.add(v["id"])
            continue
        if (r is not None and p is not None and cambio.get("commento") == MD_GIUSTO
                and (p["prima"], p["dopo"]) == (v["prima"], v["dopo"]) and (r.get("esito") or "").strip() == "ok"
                and proprio(r) == MD_GIUSTO):
            gia.add(v["id"])
            continue
        if (r is not None and p is not None and (p["prima"], p["dopo"]) == (v["prima"], v["dopo"])
                and (cambio.get("commento") or "").startswith((RETTIFICA_APERTA, RETTIFICATA))
                and rettifica_nella_riga(r, v, cambio)):
            gia.add(v["id"])
            continue
        # (la stessa descrizione della stessa persona, in qualunque giorno l'abbia data: la data non la distingue)
        if (r is not None and p is not None and (p["prima"], p["dopo"]) == (v["prima"], v["dopo"])
                and persona.chi_e_parole(cambio.get("commento") or "") is not None
                and not (r.get("esito") or "").strip() and persona.solo_descrizioni(r.get("commento") or "")
                and persona.chi_e_parole(cambio["commento"])
                in [persona.chi_e_parole(x) for x in persona.descrizioni_del_commento(r.get("commento") or "")]):
            gia.add(v["id"])
            continue
        # una riga chiusa o commentata, con la proposta di prima: rilanciare prepara non cambia niente, perche' la voce
        # resta - e' chiusa dalla risposta della persona, rimasta senza la sua riga fra le risposte -, e il rimedio e'
        # ridare la stessa risposta, o annullare la chiusura con il comando
        # (una riga chiusa con un esito lo e' anche se il suo dopo e' della persona, come quello di una rettifica)
        if (r is not None and p is not None and (p["prima"], p["dopo"]) == (v["prima"], v["dopo"]) and not risponde(r)
                and ((r.get("esito") or "").strip() or R.di_chi(v["id"]) not in ("persona", "sospetta", "ignoto"))):
            esito_r = (r.get("esito") or "").strip()
            print(f"REVISIONE - {v['voce']}: la riga {v['id']} del registro "
                  + (f"e' gia' chiusa, con l'esito «{esito_r}»" if esito_r else "porta gia' un commento")
                  + ", e questa risposta direbbe un'altra cosa: niente scritto, ne' nel registro ne' fra le risposte. "
                  "Se la riga porta la risposta della persona e fra le risposte manca, si ridà quella stessa risposta; "
                  f"se la chiusura e' da ritirare, si annulla con {come_si_annulla(d, v['id'])}")
            return None
        # (una riga che porta una correzione scritta a mano, senza esito, non e' aperta: la risposta la riscriverebbe)
        if (r is None or p is None or (p["prima"], p["dopo"]) != (v["prima"], v["dopo"]) or not risponde(r)
                or R.di_chi(v["id"]) in ("persona", "sospetta", "ignoto")):
            print(f"REVISIONE - {v['voce']}: la riga {v['id']} del registro non e' piu' aperta, o la proposta non e' "
                  f"piu' quella mostrata: niente scritto, ne' nel registro ne' fra le risposte. Rilancia prepara")
            return None
    for v, cambio in cambi:
        if v["id"] in gia:
            continue
        if "dopo" in cambio:
            per_id[v["id"]]["prima"] = v["prima"]
        if "commento" in cambio:
            # le descrizioni che la riga portava restano, dopo il commento della decisione
            cambio = dict(cambio, commento=persona.con_le_descrizioni(cambio["commento"],
                                                                      per_id[v["id"]].get("commento") or ""))
        per_id[v["id"]].update(cambio)
    if len(gia) < len(cambi):
        # la rettifica e' il testo della persona: nel file di confronto del registro e' sua, e se la chiusura si
        # annulla la verifica la tiene, invece di riscriverla con la sua proposta
        sue = {v["id"] for v, cambio in cambi if cambio.get("commento") == RETTIFICATA}
        try:
            R.scrivi(della_persona=sue)
        except persona.FuoriForma as e:
            print(f"REVISIONE - il registro {f_reg} {e}: niente scritto, ne' nel registro ne' fra le risposte")
            return None
        if R.rimasto:
            print(f"AVVISO - il registro {f_reg}: {R.rimasto}")
    return len(cambi)


def esito(d: C.Doc) -> int:
    stato = carica(d)
    if stato is None:
        return 1
    voci, risposte = stato
    chiavi = {(v["id"], v["impronta"]) for v in voci}
    mancano = [v for v in voci if (v["id"], v["impronta"]) not in risposte]
    giuste = [v for v in voci if risposte.get((v["id"], v["impronta"]), {}).get("esito") == "giusta"]
    sbagliate = [v for v in voci if risposte.get((v["id"], v["impronta"]), {}).get("esito") == "sbagliata"]
    orfane = [r for k, r in risposte.items() if k not in chiavi]
    n_giuste = len(giuste) + sum(1 for r in orfane if r["esito"] == "giusta")
    n_sbagliate = len(sbagliate) + sum(1 for r in orfane if r["esito"] == "sbagliata")

    def riga(v: dict) -> str:
        return f"{v['voce']}, `{v['id']}`, pagina {v['pagina']}: `{v['prima']}` → `{v['dopo']}`"

    def chi_quando(v: dict) -> str:
        r = risposte[(v["id"], v["impronta"])]
        return f"{r['chi']}, {r['quando']}"

    if mancano:
        riepilogo = (f"MISURA NON COMPLETA: mancano {len(mancano)} risposte su {len(voci)} correzioni costruite: "
                     + ", ".join(v["voce"] for v in mancano))
    else:
        riepilogo = f"{len(risposte)} correzioni costruite riviste: {n_giuste} giuste, {n_sbagliate} sbagliate"
    if orfane:
        riepilogo += f"; {len(orfane)} delle risposte sono a correzioni che il registro non porta piu'"
    L = [f"# Esito della revisione — {titolo(d)}", "", riepilogo + ".", ""]
    if mancano:
        L += ["## Senza risposta", ""] + [f"- {riga(v)}" for v in mancano] + [""]
    if sbagliate:
        L += ["## Sbagliate", ""] + [
            f"- {riga(v)} — {risposte[(v['id'], v['impronta'])]['testo'] or '(senza parole)'} ({chi_quando(v)})"
            for v in sbagliate] + [""]
        entrate = [v for v in sbagliate if v["tipo"] != "proposta"]
        if entrate:
            # una correzione gia' entrata che la persona dice sbagliata resta nel registro e nel .md: questo programma
            # non la annulla da se', e il file dice il comando che lo fa
            L += [f"Di queste, {len(entrate)} sono correzioni già entrate nel registro, e restano nel .md finché la loro "
                  f"chiusura non si annulla, con `{come_si_annulla(d, '<id>')}`: "
                  + ", ".join(f"`{v['id']}`" for v in entrate) + ".", ""]
    if giuste:
        L += ["## Giuste", ""] + [f"- {riga(v)} ({chi_quando(v)})" for v in giuste] + [""]
    if orfane:
        L += ["## Risposte a correzioni che il registro non porta più", ""] + [
            f"- `{r['id']}`: {r['esito']}{': ' + r['testo'] if r['testo'] else ''} ({r['chi']}, {r['quando']})"
            for r in orfane] + [""]
    f = file_esito(d)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(chr(10).join(L), encoding="utf-8", newline=chr(10))
    print(f"REVISIONE - {titolo(d)}: {riepilogo} -> {f}")
    return 1 if mancano else 0


def annulla(d: C.Doc, rid: str, chi: str, perche: str) -> int:
    """Annulla la chiusura della riga rid del registro, a nome di chi, con il perche': la scrittura la fa il modulo
    del registro, nella forma che i programmi riconoscono come una chiusura annullata. Non guarda l'elenco ne' la
    tabella delle risposte: si annulla anche una chiusura che revisione.py non ha mai mostrato, e una risposta gia'
    data resta nella misura."""
    chi, perche = " ".join((chi or "").split()), " ".join((perche or "").split())
    f_reg = d.f("registro")
    if not f_reg.exists():
        print(f"REVISIONE - manca il registro {f_reg}")
        return 1
    try:
        R = persona.Registro(f_reg)
        if R.vuoto:
            print(f"REVISIONE - il registro {f_reg} e' vuoto, non porta nemmeno l'intestazione: va ripreso da una copia")
            return 1
        era = R.annulla(rid, chi, perche, datetime.date.today().isoformat())
    except persona.NonSiAnnulla as e:
        print(f"REVISIONE - {e}: niente scritto")
        return 1
    except persona.FuoriForma as e:
        print(f"REVISIONE - il registro {f_reg} {e}: niente scritto")
        return 1
    if R.rimasto:
        print(f"AVVISO - il registro {f_reg}: {R.rimasto}")
    # (una correzione annullata che il .md porta gia' ne esce solo quando pdf2md lo rigenera: la verifica lo dice)
    fuori = ("; la correzione esce dal .md con verifica.py --aggiorna"
             if era["esito"].strip().lower() == "correggi" else "")
    print(f"REVISIONE - riga {rid} del registro: annullata la chiusura «{era['esito'].strip()}» di "
          f"{era['chi'].strip() or 'nessun nome'}; l'esito, il nome e la data sono tolti, e il commento dice chi l'ha "
          f"annullata e perche'. giudici.py non la richiude, e la verifica la riporta aperta{fuori}")
    return 0


def ritaglio_largo(d: C.Doc, rid: str, imp: str) -> int:
    """Il ritaglio piu' grande di una voce, per la persona che in quello di prepara non riesce a leggere: la zona del
    punto con la pagina in tutta la larghezza e piu' righe attorno, o la pagina intera se la zona non si trova. Non
    registra niente: la voce resta senza risposta, e si chiede di nuovo."""
    stato = carica(d)
    if stato is None:
        return 1
    voce = next((v for v in stato[0] if (v["id"], v["impronta"]) == (rid, imp)), None)
    if voce is None:
        print(f"REVISIONE - nessuna voce mostrata ha l'identificativo {rid} con l'impronta {imp}: nessun ritaglio")
        return 1
    reg, prop = registro(d), proposte(d)
    r = next((r for r, _ in righe_da_mostrare(reg or [], prop or {}) if r["id"] == rid), None)
    pagina = voce["pagina"].strip()
    try:
        import pypdfium2 as pdfium
        import PIL  # noqa: F401  (ritaglia la usa per la riga rossa)
    except ImportError:
        print(f"REVISIONE - {voce['voce']}: a questo Python manca pypdfium2 o PIL, e il ritaglio non si fa: il testo si "
              f"cerca a pagina {pagina} del PDF")
        return 1
    doc = pdfium.PdfDocument(str(d.pdf))
    try:
        if r is None or not pagina.isdigit() or not 0 < int(pagina) <= len(doc):
            print(f"REVISIONE - {voce['voce']}: la pagina «{pagina}» non e' una pagina del PDF: nessun ritaglio")
            return 1
        out = d.raw / f"revisione-ritagli{d.suf}" / f"{rid}-largo.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        come = ritaglia(doc, {}, r, out, largo=True)
        if not come:
            doc[int(pagina) - 1].render(scale=SCALA_RITAGLIO).to_pil().convert("RGB").save(out)
            come = "la pagina intera, perche' la zona del punto non si trova"
    finally:
        doc.close()
    print(f"REVISIONE - {voce['voce']}: ritaglio piu' grande ({come}) -> {out}; la voce resta senza risposta")
    return 0


# La parte D del controllo: le voci senza risposta, con le risposte «È corretto», «È sbagliato, riscrivo il testo» con
# il testo che la persona vede e «È sbagliato, descrivo il problema» con le sue parole. Il controllo in chat di
# controllo.py le chiede dopo i punti aperti, e passa le risposte a rispondi_dalla_pagina, che le traduce negli
# argomenti di rispondi come le finestre li danno, e le registra con rispondi.
# (le voci vengono dalle letture dei giudici o dal lettore delle formule: il titolo vale per tutte)
PARTE_D = "D · correzioni da confermare"


def codice_della_voce(v: dict) -> str:
    """Il codice di una voce della parte D del controllo, «r:<id>:<impronta>»: la voce si riconosce dalla coppia."""
    return f"r:{v['id']}:{v['impronta']}"


def file_da_riscrivere(d: C.Doc) -> Path:
    return d.raw / f"revisione-da-riscrivere{d.suf}.json"


def da_riscrivere(d: C.Doc) -> dict[tuple[str, str], dict]:
    """Le rettifiche date nel controllo che il programma non ha scritto per una ragione che la persona puo' sanare
    riscrivendole, per voce, con il perche'. Vuoto se il file non c'e' o non e' nella forma che questo programma scrive:
    porta un avviso per il controllo dopo, e non decide niente."""
    try:
        dati = json.loads(file_da_riscrivere(d).read_text(encoding="utf-8"))
        return {(x["id"], x["impronta"]): x for x in dati
                if all(isinstance(x.get(k), str) for k in ("id", "impronta", "rettifica", "perche"))}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def si_legge_come(voce: dict, testo: str, quale: str = "prima") -> bool:
    """Il testo che la persona vede sulla pagina, con gli apici e i pedici a parole, «[pedice 0]», o con «^» e «_», si
    legge come il prima della voce, o come il dopo. Su un pezzo di testo e' lo stesso testo, nella forma composta di
    Unicode e con gli spazi ridotti a uno. Su una formula intera, in piu', la rettifica scritta in LaTeX con la tabella
    dei simboli si legge come il pezzo nella forma che si legge, che tiene i pedici e gli apici: «ν_0» si legge come
    «$\\nu_{0}$», «x^2» non come «$x_{2}$». Dove verifica.py non si carica vale il solo testo."""
    def piano(s: str) -> str:
        return unicodedata.normalize("NFC", " ".join((s or "").split()))
    pezzo = voce[quale]
    formula = bool(formula_intera(voce["prima"]))
    scritto = C.livelli_nel_md(" ".join(testo.split()), formula)[0]
    visti = {piano(testo)} | ({piano(scritto)} if scritto else set())
    if visti & ({piano(pezzo), piano(voce.get(quale + "_leggibile") or "")} - {""}):
        return True
    V = verifica_caricata()
    if not formula or V is None or scritto is None:
        return False
    latex, _, codice = in_latex_con_il_codice(" ".join(scritto.split()), voce["prima"], V)
    if codice == UGUALE:
        latex = voce["prima"]
    return latex is not None and (latex == pezzo or piano(leggibile(latex)) == piano(leggibile(pezzo)))


def prepara_per_la_pagina(d: C.Doc) -> int:
    """prepara per il controllo in chat: con i ritagli dove il Python ha le librerie dei PDF e delle immagini, senza
    dove mancano o dove il PDF non si apre. Che le voci restino senza ritaglio si dice con un AVVISO."""
    try:
        import pypdfium2  # noqa: F401
        import PIL  # noqa: F401
    except ImportError as e:
        rc = prepara(d, True)
        letto = leggi_elenco(d) if rc == 0 else None
        if letto and letto[0]:
            print(f"AVVISO - a questo Python manca pypdfium2 o PIL ({e}): le voci della parte D sono senza ritaglio",
                  file=sys.stderr, flush=True)
        return rc
    try:
        return prepara(d, False)
    except Exception as e:  # noqa: BLE001 - si dice, e le voci restano senza ritaglio
        print(f"AVVISO - i ritagli delle correzioni da confermare non si sono fatti ({type(e).__name__}: {e}): le voci "
              f"della parte D sono senza ritaglio", file=sys.stderr, flush=True)
    return prepara(d, True)


def voci_della_pagina(d: C.Doc) -> list[dict] | None:
    """Le voci senza risposta come voci della parte D del controllo, D.1, D.2, ..., nell'ordine
    dell'elenco: il codice, il prima e il dopo nella forma che si legge, le scritte sopra i due testi come le dicono le
    finestre, la domanda e la riga che chiede il testo, il posto, la frase sotto il ritaglio, gli avvisi - il programma
    che non sa che cosa il .md porta, una differenza di soli spazi o maiuscole, l'espressione intera, il ritaglio senza
    la riga rossa, la rettifica del controllo di prima che il programma non ha potuto scrivere -, il percorso del
    ritaglio, se c'e', e il tratto del blocco del .md attorno al pezzo, per l'anteprima. None, dopo aver detto perche',
    se carica si ferma."""
    chiesto = da_chiedere(d)
    if chiesto is None:
        return None
    _, mancano = chiesto
    righe = {r["id"]: r for r, _ in righe_da_mostrare(registro(d) or [], proposte(d) or {})}
    nomi = {m["voce"]: f"D.{n}" for n, m in enumerate(mancano, 1)}
    rifare = da_riscrivere(d)
    out = []
    for m in mancano:
        dice = come_si_dice(m)
        prima, dopo = m["prima_leggibile"] or "(niente)", m["dopo_leggibile"] or "(niente)"
        dove = nel_md(d, righe[m["id"]]) if m["id"] in righe else None
        # il blocco come sarebbe senza la correzione, nella forma che si legge: l'anteprima ci mette al posto del pezzo
        # il testo della persona
        intorno = (C.intorno_del_pezzo(leggibile(" ".join(dove[1].split(chr(10)))), m["prima_leggibile"])
                   if dove and dice["proposta"] else None)
        avvisi = list(dice["non_ritrovato"])
        diff = differenza(m["prima_leggibile"], m["dopo_leggibile"])
        if diff:
            avvisi.append(diff)
        if (m["prima_intera"], m["dopo_intera"]) != (m["prima_leggibile"], m["dopo_leggibile"]):
            avvisi.append(f"Nell'espressione intera: «{m['prima_intera']}» diventa «{m['dopo_intera']}».")
        ritaglio = d.raw / f"revisione-ritagli{d.suf}" / f"{m['id']}-rosso.png" if m.get("ritaglio") else None
        nota = nota_del_riquadro(m.get("riquadro") or "", m["prima"], m["dopo"]) if ritaglio else ""
        if nota:
            avvisi.append(nota)
        rif = rifare.get((m["id"], m["impronta"]))
        if rif:
            avvisi.append(f"Nel giro di prima hai scritto «{rif['rettifica']}», e il programma non l'ha potuto scrivere: "
                          f"{rif['perche']}. Scrivilo di nuovo.")
        if not ritaglio:
            sotto = f"Il ritaglio non c'è: cerca il testo a pagina {m['pagina']} del PDF."
        else:
            sotto = DOVE_GUARDARE.get(m.get("riquadro"), "Nel ritaglio il giallo segna la zona del punto; la riga rossa non c'è.")
        if dice["proposta"]:
            domanda = "La correzione proposta è giusta?"
            chiedi = (f"Scrivi il testo che vedi sulla pagina al posto di «{prima}»: se è proprio quello, "
                      + ("il .md è già giusto e resta com'è." if dice["fuori"]
                         else "la correzione non serve, e il punto resta aperto."))
        else:
            domanda = "La correzione dei giudici è giusta?"
            chiedi = f"Scrivi che cosa leggi sulla pagina al posto di «{dopo}»."
        uguali = [nomi[u] for u in m.get("uguali") or [] if u in nomi]
        out.append({"codice": codice_della_voce(m), "voce": nomi[m["voce"]], "revisione": m["voce"], "parte": PARTE_D,
                    "tipo": m["tipo"], "md": prima, "proposta": dopo, "domanda": domanda, "chiedi": chiedi,
                    "posto": f"p. {m['pagina']}" + (f" · uguale a {', '.join(uguali)}" if uguali else ""),
                    "dove": sotto, "simbolo": "", "ritaglio": str(ritaglio) if ritaglio else None, "intorno": intorno,
                    "in_formula": bool(formula_intera(m["prima"])), "ha_corretto": True,
                    "etichetta_md": dice["etichetta_md"], "etichetta_proposta": dice["etichetta_proposta"],
                    # che cosa succede con «descrivo il problema»: su una proposta il punto resta aperto, una
                    # correzione gia' entrata resta nel .md finche' non la si annulla
                    "descrivo_dice": ("La correzione non entra nel .md: il punto resta aperto con la tua descrizione, e "
                                      "il documento non è verificato finché non si risolve." if dice["proposta"]
                                      else "Si registra che la correzione è sbagliata, con la tua descrizione: resta "
                                           "nel .md finché non la si annulla, con revisione.py annulla."),
                    "avvisi": avvisi})
    return out


def argomenti_dalla_pagina(d: C.Doc, voce: dict, esito_p: str, testo: str, nota: str) -> tuple[dict | None, str, str]:
    """Una risposta del controllo negli argomenti di rispondi, come le finestre li danno. «È corretto» e' la «giusta»,
    senza la nota, che non va fra le risposte. «È sbagliato, riscrivo il testo» con il testo che la persona vede e' una «sbagliata», con
    la nota dopo le parole che la risposta registra: su una proposta il testo che si legge come il prima dice che la
    correzione non serve - dove prepara ha visto che il .md porta il prima e' «il .md e' gia' giusto», e il punto si
    chiude; altrimenti resta aperto -, e un altro testo e' la rettifica; su una correzione entrata il testo dice che
    cosa la persona legge. Un testo che si legge come la correzione si rifiuta: la persona ha detto «È sbagliato».
    «È sbagliato, descrivo il problema» e' una «sbagliata» con le parole della persona e la descrizione, che rispondi
    scrive nel commento della riga di una proposta.
    Rende gli argomenti; o None con il perche' del rifiuto e, per una rettifica che la persona puo' riscrivere, il
    motivo da dirle al controllo dopo."""
    if esito_p == "corretto":
        return {"esito_v": "giusta", "testo": ""}, "", ""
    t, nota = " ".join((testo or "").split()), " ".join((nota or "").split())
    if esito_p == "descritto":
        # «È sbagliato, descrivo il problema»: le parole della persona sono la descrizione, non un testo da leggere
        if not t:
            return None, "«È sbagliato, descrivo il problema» senza la descrizione. Niente registrato", ""
        coda = f" — {nota}" if nota else ""
        return ({"esito_v": "sbagliata", "testo": f"la persona descrive il problema, senza il testo giusto: {t}" + coda,
                 "descrizione": t}, "", "")
    scritto, perche = C.livelli_nel_md(t, bool(formula_intera(voce["prima"])))
    if scritto is None:
        return None, perche, ""
    coda = f" — {nota}" if nota else ""
    dice = come_si_dice(voce)
    if si_legge_come(voce, t, "prima"):
        return ({"esito_v": "sbagliata", "testo": f"sulla pagina la persona legge {dice['com_era']}" + coda,
                 "md_giusto": dice["fuori"]}, "", "")
    if si_legge_come(voce, t, "dopo"):
        return None, ("hai scelto «È sbagliato, riscrivo il testo», e il testo che hai scritto si legge come la correzione: se sulla "
                      "pagina leggi quello, la risposta è «È corretto». Niente registrato"), ""
    if not dice["proposta"]:
        return {"esito_v": "sbagliata", "testo": f"sulla pagina la persona legge «{t}»" + coda}, "", ""
    _, motivo, codice = in_latex_con_il_codice(scritto, voce["prima"], verifica_caricata())
    if codice == PERSONA and not rettifica_gia_scritta(d, voce, scritto):
        return None, f"la rettifica «{t}» non si scrive da sola ({motivo}). Niente registrato", motivo
    return {"esito_v": "sbagliata", "testo": nota, "rettifica": scritto}, "", ""


def senza_risposta_nella_pagina(d: C.Doc) -> list[str] | None:
    """I codici delle voci che non hanno ancora una risposta, come il controllo li porta; None, senza dire niente, se carica
    si ferma: chi chiama conta le sue voci."""
    with contextlib.redirect_stdout(io.StringIO()):
        stato = carica(d)
    if stato is None:
        return None
    voci, risposte = stato
    return [codice_della_voce(v) for v in voci if (v["id"], v["impronta"]) not in risposte]


def rispondi_dalla_pagina(d: C.Doc, chi: str, risposte: list[dict]) \
        -> tuple[list[tuple[str, str]], list[str], list[tuple[str, str]], list[str] | None]:
    """Registra con rispondi, una per una e senza --sostituisci, le risposte della parte D del controllo:
    {codice, esito, testo, nota}, con il codice «r:<id>:<impronta>», l'esito «corretto», «sbagliato» o «descritto» e il testo su una
    riga, come il controllo in chat li ha gia' guardati. Le «sbagliate» si registrano prima delle «giuste», e le voci a cui la
    risposta va sono riservate: l'analogia non le riempie, e ognuna prende la risposta che la persona le ha dato.
    Una voce che ha gia' la sua risposta non si riscrive e non e' un errore. Senza il nome di chi risponde, o quando
    carica si ferma - il registro e' cambiato dopo che le voci sono state preparate -, ogni risposta si rifiuta con
    il perche', e niente si scrive. Una rettifica che la persona puo' riscrivere non si registra: la voce resta senza
    risposta, e il perche' sta nel file delle rettifiche da riscrivere, che la voce dice al controllo dopo. Rende le registrate, con la voce e il
    messaggio di rispondi; i codici di quelle che avevano gia' la risposta; le rifiutate, con il perche'; e i codici
    delle voci che restano senza risposta, o None se carica si ferma."""
    chi = " ".join((chi or "").split())
    if not chi:
        return [], [], [(r.get("codice") or "", "manca il nome di chi risponde, --chi: la risposta a una correzione dei "
                                                "giudici entra subito nel registro a nome della persona. Niente "
                                                "registrato") for r in risposte], senza_risposta_nella_pagina(d)
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        chiesto = da_chiedere(d)
        stato = carica(d) if chiesto is not None else None
    if chiesto is None or stato is None:
        detto = (uscita.getvalue().strip().splitlines() or ["le voci non si leggono"])[-1].removeprefix("REVISIONE - ")
        return [], [], [(r.get("codice") or "", f"{detto} Le voci si rifanno con controllo.py prepara, che rilancia revisione.py "
                                                f"prepara. Niente registrato") for r in risposte], None
    voci, date = stato
    per_chiave = {(v["id"], v["impronta"]): v for v in voci}
    nomi = {(m["id"], m["impronta"]): f"D.{n}" for n, m in enumerate(chiesto[1], 1)}
    registrate, gia, rifiutate, da_fare = [], [], [], []
    for r in risposte:
        codice = r.get("codice") or ""
        parti = codice.split(":")
        chiave = (parti[1], parti[2]) if len(parti) == 3 and parti[0] == "r" else None
        if chiave not in per_chiave:
            rifiutate.append((codice, "nessuna voce mostrata ha questo codice: il messaggio e' di prima, e le voci si "
                                      "rifanno con controllo.py prepara. Niente registrato"))
        elif chiave in date:
            gia.append(codice)
        elif r.get("esito") not in ("corretto", "sbagliato", "descritto"):
            rifiutate.append((codice, f"«{r.get('esito')}» non e' una risposta a una correzione da confermare: si risponde "
                                      f"«È corretto», «È sbagliato, riscrivo il testo» con il testo, o «È sbagliato, "
                                      f"descrivo il problema» con la descrizione. Niente registrato"))
        else:
            da_fare.append((r, chiave))
    riservate = frozenset(k for _, k in da_fare)
    rifare = da_riscrivere(d)
    prima_di_ora = dict(rifare)
    for r, chiave in sorted(da_fare, key=lambda x: x[0]["esito"] == "corretto"):
        voce = per_chiave[chiave]
        argomenti, perche, motivo = argomenti_dalla_pagina(d, voce, r["esito"], r.get("testo"), r.get("nota"))
        if argomenti is None:
            if motivo:
                rifare[chiave] = {"id": chiave[0], "impronta": chiave[1], "rettifica": " ".join(r["testo"].split()),
                                  "perche": motivo}
                perche += "; la voce torna al controllo dopo, con il perche'"
            rifiutate.append((r["codice"], perche))
            continue
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = rispondi(d, voce["id"], voce["impronta"], chi=chi, sostituisci=False, riservate=riservate, **argomenti)
        detto = out.getvalue().strip().removeprefix("REVISIONE - ")
        if rc == 0:
            registrate.append((r["codice"], f"{nomi.get(chiave, voce['voce'])}: {detto}"))
            rifare.pop(chiave, None)
        else:
            rifiutate.append((r["codice"], detto))
    if rifare != prima_di_ora:
        f = file_da_riscrivere(d)
        f.write_text(json.dumps(sorted(rifare.values(), key=lambda x: (x["id"], x["impronta"])), ensure_ascii=False,
                                indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    return registrate, gia, rifiutate, senza_risposta_nella_pagina(d)


def main() -> int:
    ap = argparse.ArgumentParser(description="Le correzioni costruite dai giudici, da far vedere a una persona.")
    sub = ap.add_subparsers(dest="comando", required=True)
    for nome in ("prepara", "domande", "rispondi", "ritaglio", "esito", "annulla"):
        p = sub.add_parser(nome)
        p.add_argument("pdf")
        p.add_argument("--nome")
        if nome == "prepara":
            p.add_argument("--senza-ritagli", action="store_true")
        if nome == "ritaglio":
            p.add_argument("--id", required=True)
            p.add_argument("--impronta", required=True)
        if nome == "annulla":
            p.add_argument("--id", required=True, help="l'identificativo della riga del registro")
            p.add_argument("--chi", required=True, help="chi annulla la chiusura")
            p.add_argument("--perche", required=True, help="perche' la chiusura si annulla: resta nel commento")
        if nome == "rispondi":
            p.add_argument("--md-giusto", action="store_true",
                           help="con una «sbagliata» su una proposta: sulla pagina si legge il testo del .md, e il punto "
                                "si chiude nel registro con «ok»")
            p.add_argument("--id", required=True)
            p.add_argument("--impronta", required=True)
            p.add_argument("--esito", required=True, choices=ESITI)
            p.add_argument("--testo", default="")
            p.add_argument("--rettifica", default="", help="il testo giusto, come si legge sulla pagina")
            p.add_argument("--chi", required=True)
            p.add_argument("--sostituisci", action="store_true")
    a = ap.parse_args()
    d = C.Doc(Path(a.pdf).resolve(), a.nome)
    if a.comando == "prepara":
        return prepara(d, a.senza_ritagli)
    if a.comando == "domande":
        return domande(d)
    if a.comando == "rispondi":
        return rispondi(d, a.id, a.impronta, a.esito, a.testo, a.chi, a.sostituisci, a.rettifica, a.md_giusto)
    if a.comando == "ritaglio":
        return ritaglio_largo(d, a.id, a.impronta)
    if a.comando == "annulla":
        return annulla(d, a.id, a.chi, a.perche)
    return esito(d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

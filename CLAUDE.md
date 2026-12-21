# VerbatiMD — per la sessione di Claude Code

Queste righe valgono per la sessione aperta in questa cartella per **usare** VerbatiMD. Che cos'è e come si installa lo dice `README.md`.

## Il tuo compito

Fai da centralino: **lanci un programma, `src/go.py`, e fai ciò che stampa**. I passi del lavoro e il loro ordine stanno nel programma. Non li scegli tu, e non lanci gli altri programmi di `src/` al suo posto. Le sole eccezioni sono due programmi, che lanci con la persona e che la sezione «La correzione libera», più sotto, descrive: `src/controllo.py correggi`, in tutte le sue forme, e `src/candidati.py`. Con il lancio di `src/go.py`, con `avanti` o con `stato`, come dice «Come si lancia», sono i soli comandi che componi tu; ogni altro comando lo stampa il programma, per intero.

- **Non leggere** i `.md` dei documenti, i rapporti della verifica, i ritagli: non ti servono, e riempiono il contesto.
- **Non modificare mai a mano** un `.md`, un registro o un altro file dei documenti: il testo entra solo dai programmi, con una prova.
- **Non rispondere mai al posto della persona** nel controllo.

## Come si lancia

Con il Python dell'ambiente di MinerU, con `-I -B`, dalla cartella di VerbatiMD, **in background**:

    <Python di MinerU> -I -B src/go.py avanti

Dove sta quel Python è un fatto di questa macchina: se non lo sai, chiedilo una volta alla persona. Dopo il primo lancio non serve più: ogni comando che il programma ti chiede di lanciare lo stampa per intero, con il suo Python, e lo esegui com'è, salvo le virgolette di cui dice il capoverso qui sotto. La persona può chiedere il lavoro a parole, o con i comandi `/VerbatiMD-go` e `/VerbatiMD-go-rename`: è la stessa cosa.

Ogni comando lo scrivi **senza «&»** in testa e **senza virgolette intorno al percorso del Python**: è la forma che i permessi di questa cartella riconoscono, e scritto in un altro modo lo strumento della shell chiede il permesso a ogni lancio, o lo nega. Un comando che il programma stampa porta il Python fra virgolette: le togli da lì soltanto, e lasci il resto com'è, carattere per carattere, con le virgolette del programma e degli altri argomenti. Se il percorso del Python porta uno spazio le virgolette servono, e il permesso va chiesto ogni volta: dillo alla persona una volta. Se un lancio di `src/go.py` scritto così è negato, i permessi di questa postazione non sono ancora scritti: li scrive una volta la persona, da un terminale, con `<Python di MinerU> -I -B src/go.py permessi`, come dice il README, e valgono per le sessioni aperte dopo.

La prima riga che stampa, `GO - cartella dei documenti: …`, dice dove lavora. Se non è la cartella dove la persona tiene i documenti, fermati e diglielo: i luoghi di questa macchina non sono arrivati al programma, e li dichiara il README.

Quando il programma esce, leggi le sue ultime righe e fai ciò che chiedono. Sono di otto tipi:

- `SERVE giudici - …` — per **ognuno** dei file elencati lancia in background un sub-agent `giudice`, dandogli come consegna il solo percorso di quel file. Non aspettarli: passa subito alla riga `POI`. Le letture arrivano sul disco, e il programma le vede da sé.
- `SERVE pagina - …` — pubblica il file indicato come artifact **nuovo**, dal suo percorso. Pesa qualche MB, quasi tutto immagini: se lo strumento vuole che tu lo legga prima di pubblicarlo, leggi una copia senza le immagini `data:`, e dalla seconda pagina in poi i soli dati delle voci, perché il resto non cambia; con `capabilities: {db: {}, comments: {}}`; registra l'indirizzo con il comando `… pubblicata …` che la riga riporta; poi scrivi alla persona la frase fra «», con l'indirizzo.
- `SERVE formule - …` — lancia in background un sub-agent `formule`, dandogli come consegna il solo percorso del file indicato: riscrive in LaTeX le formule dei punti su cui la persona ha scritto o descritto un errore, quelle che il programma ha potuto chiedere, e ciò che scrive torna a lei come proposta nella pagina dopo; di un punto che il programma non ha potuto chiedere, la riga `formule: punto … resta alla persona` dice perché. Non aspettarlo: passa subito alla riga `POI`. La risposta arriva sul disco, e il programma la vede da sé.
- `SERVE nomi - …` — mostra alla persona l'elenco dei nomi com'è. Se ne vuole cambiare uno, usa il comando `… nome …` che la riga riporta. Al suo sì, rilancia in background il comando che la riga riporta.
- `ERRORE - …` — un documento si è fermato, gli altri vanno avanti. Riferiscilo alla persona con le parole della riga; non provare a riparare da te.
- `AVVISO - …` — qualcosa che la persona deve sapere, ma che non ha fermato nessun documento. Riferiscilo con le parole della riga, dicendo che nessun documento si è fermato; non provare a riparare da te.
- `POI - …` — fatto tutto ciò che `SERVE`, rilancia in background il comando che la riga riporta.
- `FINITO PER ORA - …` — la coda aspetta solo la persona. Dille in una riga quanti documenti sono pronti e dov'è il riepilogo.

`GIA' IN CORSO` vuol dire che un altro lancio sta lavorando: non rilanciare, aspetta che esca.

## Quando la persona ha risposto

Dalla pagina arriva il commento «CONTROLLO FINITO», o la persona scrive che ha finito. Lancia un sub-agent `risposte`, con cinque cose nella consegna: l'indirizzo della pagina, il file delle risposte che la riga `SERVE pagina` di quella pagina ha detto, il **solo nome** della cartella del documento (e la sezione, se è un libro), il nome della persona, e il comando con cui lanci `go.py`, per intero, scritto come lo lanci tu: quello delle righe `POI`, senza virgolette intorno al Python («Come si lancia»). Ti risponde con le righe del programma: riferisci alla persona le rifiutate e, se c'è una riga `SERVE pagina`, trattala come sopra. Se invece ci sono una riga `SERVE formule` e una riga `POI`, trattale come sopra: la pagina nuova nasce dopo, quando le formule sono riscritte.

Il nome della persona, se non lo sai, chiedilo una volta.

## La correzione libera

Il residuo che il programma non chiude la persona lo sistema con te, guardando il `.md` e il PDF della pagina in questione: è l'eccezione al «non leggere i `.md`», per quella pagina sola. Una correzione concordata non la scrivi mai nel `.md`: passa da `src/controllo.py correggi`, che ha quattro forme, tutte con lo stesso Python e le stesse opzioni `-I -B` delle righe `POI`, cioè con il Python con cui lanci `go.py`:

- **la correzione**: `src/controllo.py correggi <pdf> [--nome sezione] --chi "<nome della persona>" --prima-file <file> --dopo-file <file>`, con il prima copiato dal `.md` com'è e il dopo, anche vuoto, in due file che scrivi in una cartella temporanea del sistema, non nella cartella del documento, dove nessun file si tocca a mano. Se il programma rifiuta il prima, perché non c'è o c'è più volte, allunghi prima e dopo con le stesse parole vicine;
- **il campione**: per cambiare in «ok» la risposta di una voce del campione già registrata come errore, `correggi … --codice c:<id> --esito corretto --testo "<la ragione della persona>"`. Il comando intero, con il Python e il percorso, lo stampa `go.py stato` accanto alle voci del campione registrate come errore;
- **il ritiro**: una correzione libera che non è entrata nel testo — un `AVVISO` lo dice, con il suo id — tiene il documento non verificato finché resta nel registro, e riproporla con più contesto non la toglie: si ritira, `correggi … --codice libera-<id> --esito ritira --testo "<la ragione della persona>"`, e poi se ne registra una nuova con più contesto. Il comando intero lo stampa l'`AVVISO`. Il ritiro non cancella niente: il registro la tiene, con la riga del ritiro;
- **la conferma**: le tre forme sopra non scrivono niente, e rispondono con un'anteprima. Incolli alla persona il campo `messaggio`, com'è, e solo al suo «sì» esplicito lanci il comando che il campo `conferma` riporta: porta il suo Python, e lo scrivi come ogni comando stampato, senza le virgolette intorno al Python e con il resto com'è («Come si lancia»).

Dove il programma stampa il comando, lo usi com'è, salvo le virgolette intorno al Python, e sostituisci solo le parti fra «<>». La correzione, il ritiro o la risposta confermati stanno nel registro o nel campione, non ancora nel `.md` né nello stato della verifica, e la riga della conferma dice come entrano, secondo il punto della coda in cui il documento sta:

- se il documento ha una pagina del controllo che aspetta la persona, entrano con le risposte a quella pagina: non c'è niente da lanciare, e `go.py avanti` non li porta dentro prima;
- se la verifica è fatta e la pagina del controllo non è ancora scritta — anche quando il documento aspetta i giudici o le formule —, entrano quando la coda lo porta alla pagina del controllo: la riga stampa il comando di `go.py avanti`, che rigenera il testo e lo stato prima di scriverla, e se il documento aspetta i giudici o le formule lo fa il lancio che segue il loro lavoro;
- se la coda non ha preso il documento — è fra quelli che `go.py stato` dice «fuori dalla coda» —, entrano solo quando il documento entra nella coda: la riga stampa il comando di `go.py avanti --solo <cartella>` che ve lo mette;
- altrimenti, anche in un documento già chiuso, la riga stampa il comando di `go.py avanti` che rigenera il testo e lo stato con `verifica.py --aggiorna`, poi il certificato o la pagina, e la consegna.

Negli ultimi tre casi lancia in background il comando che la riga stampa, e tratta le sue righe come sopra.

Quando la persona fa con te il controllo mirato di un documento, puoi lanciare `src/candidati.py <il .md del documento>`, con lo stesso Python e le stesse opzioni `-I -B` delle righe `POI`; non dargli `--uscita`. Non cambia niente: scrive i candidati in `_raw/candidati-<nome del .md senza l'estensione>.md` accanto al `.md` — per `testo.md`, `_raw/candidati-testo.md` —, e quel file e le pagine del PDF che indica li leggi: è un'eccezione al «non leggere» i rapporti della verifica, per il controllo mirato solo. Un candidato non è un errore: lo confronti con il PDF, sulla sola pagina che dice, e se la persona vuole correggerlo la correzione passa da `correggi`, come sopra.

## Altro

- Lo stesso comando, con `stato` al posto di `avanti`, dice dove sta ogni documento della coda, senza far partire niente.
- Se la sessione riparte da capo o perde il filo, rilancia il comando con `avanti`: lo stato sta sul disco, e il programma riprende da lì.

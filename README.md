# VerbatiMD

VerbatiMD trasforma un PDF nativo — un articolo o un libro, con formule, tabelle e figure — in un file Markdown standard, e lo verifica contro il PDF, punto per punto. Dove le letture del PDF non coincidono, decidono tre giudici alla cieca o una persona, e un registro dice chi ha deciso e su quale prova. Un documento è **verificato** quando non ha punti aperti e un campione rivisto da una persona non trova errori. Dove ne trova, la correzione che la persona scrive entra nel `.md`, e il programma le mostra un campione nuovo fra le parti che nessuno ha ancora visto: il documento arriva a verificato con il solo controllo della persona. Il certificato della verifica lo dice, punto per punto.

Un modello non scrive mai il testo: il testo viene dalla lettura del PDF, e i programmi lo correggono solo con regole fisse, o scegliendo fra letture che esistono già.

## Che cosa serve

- **Windows**, con una scheda grafica che regga MinerU.
- **MinerU**, installato in un suo ambiente Python: VerbatiMD lo usa per leggere il PDF. I programmi si lanciano con il Python di quell'ambiente.
- **Claude Code**, che porta avanti il lavoro, lancia i giudici e il lettore che riscrive le formule, e pubblica la pagina del controllo. Si apre da un terminale, nella cartella di VerbatiMD, e poi si collega **Remote Control**, per seguire il lavoro e aprire le pagine del controllo dall'app.
- **Git**, che calcola le impronte con cui controlli i file della versione che scarichi.

## Installare

1. **Scaricare la versione.** Le versioni stanno nel repository `https://github.com/MarcoInfulati/VerbatiMD`, ognuna con il suo tag, `v<n.m.x>`, per esempio `v1.1.0`. Scarica l'archivio della versione, `https://github.com/MarcoInfulati/VerbatiMD/archive/refs/tags/v<n.m.x>.zip`, ed estrailo in una cartella nuova.
2. **Il controllo dei file.** Prima di installare, controlla che i file che hai siano quelli della versione. La versione non porta un file di impronte: l'elenco con cui confronti i file è quello che GitHub dà del repository, per lo stesso tag. Per ogni file della versione GitHub dà il percorso e l'impronta Git dei suoi byte, e la stessa impronta la calcola Git sul file che hai scaricato, con `git hash-object --no-filters`. `--no-filters` serve perché Git, se è impostato per convertire i fine riga, li convertirebbe prima di calcolare, e l'impronta non sarebbe più quella dei byte che hai. Apri PowerShell, incolla i comandi qui sotto, dopo aver scritto nelle prime due righe la versione e la cartella estratta, quella con `src\` dentro, e premi Invio:

   ```powershell
   $versione = 'v1.1.0'
   $cartella = 'C:\Users\io\Downloads\VerbatiMD-1.1.0'
   $elenco = Invoke-RestMethod "https://api.github.com/repos/MarcoInfulati/VerbatiMD/git/trees/$($versione)?recursive=1"
   if ($elenco.truncated) { throw 'GitHub ha dato un elenco troncato: il controllo non si può fare.' }
   $attese = New-Object 'System.Collections.Generic.Dictionary[string,string]'
   foreach ($voce in $elenco.tree) { if ($voce.type -eq 'blob') { $attese[$voce.path] = $voce.sha } }
   $radice = (Resolve-Path -LiteralPath $cartella).Path.TrimEnd('\') + '\'
   $visti = New-Object 'System.Collections.Generic.HashSet[string]'
   $coincidono = 0; $diversi = @(); $inpiu = @()
   foreach ($file in Get-ChildItem -LiteralPath $radice -Recurse -File -Force) {
       $percorso = $file.FullName.Substring($radice.Length).Replace('\', '/')
       if ($percorso.StartsWith('.git/')) { continue }
       [void]$visti.Add($percorso)
       if (-not $attese.ContainsKey($percorso)) { $inpiu += $percorso }
       elseif ((git hash-object --no-filters -- $file.FullName) -ceq $attese[$percorso]) { $coincidono++ }
       else { $diversi += $percorso }
   }
   $mancano = @($attese.Keys | Where-Object { -not $visti.Contains($_) } | Sort-Object)
   "Coincidono: $coincidono file su $($attese.Count)"
   "Diversi: $($diversi.Count)"; $diversi | ForEach-Object { "  $_" }
   "Mancano: $($mancano.Count)"; $mancano | ForEach-Object { "  $_" }
   "In più: $($inpiu.Count)"; $inpiu | ForEach-Object { "  $_" }
   if ($coincidono -eq $attese.Count -and $diversi.Count + $inpiu.Count -eq 0) { "Tutto coincide: è la versione $versione." } else { 'NON è la versione: non installarla.' }
   ```

   L'ultima riga dice «Tutto coincide» solo se ogni file dell'elenco c'è e coincide, e nella cartella non c'è altro. Un file con un'impronta diversa, un file che manca o uno in più che l'elenco non porta vuol dire che ciò che hai non è la versione: non installarla. Il controllo si fa sulla cartella appena estratta, prima di metterci altro: i documenti, la porta, la consegna o un `luoghi.json` risulterebbero in più. Se il controllo dell'archivio non torna, o se preferisci Git, clona la versione con `git clone -c core.autocrlf=false --branch v<n.m.x> https://github.com/MarcoInfulati/VerbatiMD`: con `core.autocrlf` a `true` Git scrive i file di testo con un'altra fine riga, e nessuno coinciderebbe. La cartella `.git` del clone il controllo la salta, e nella cartella fissa non si copia.
3. **Mettere la versione al suo posto.** Metti il contenuto della cartella controllata in una cartella fissa, per esempio `C:\AI\VerbatiMD`, con `src\` dentro. Gli aggiornamenti si controllano allo stesso modo, e si mettono nella stessa cartella, al posto dei programmi di prima; tieni una copia della versione di prima, se vuoi poter tornare indietro.
4. **Dove stanno i documenti, la porta e la consegna.** Senza altro, accanto a `src\`: i documenti in `data\`, la porta in `_IN\` e la consegna in `_OUT\`. La consegna nasce da sé al primo lavoro; la porta la crei tu, una volta: se non c'è, il programma lo dice a ogni giro con una riga `AVVISO` e dalla porta non prende niente, perché una porta scritta male non lavori in silenzio su una cartella vuota. Se li tieni altrove, dichiaralo una volta per sempre con le variabili dell'utente, che sopravvivono agli aggiornamenti:

       setx VERBATIMD_RADICE "C:\AI"
       setx VERBATIMD_LAVORO "C:\AI\_lavoro"
       setx VERBATIMD_INGRESSO "C:\AI\_IN"
       setx VERBATIMD_USCITA "C:\AI\_OUT"
       setx VERBATIMD_COPIE "C:\AI\_copie"
       setx VERBATIMD_MINERU_HOME "C:\AI\mineru\home"

   Le variabili valgono per i terminali aperti dopo. Le altre voci, e il file `luoghi.json` che può portarle al posto delle variabili, le descrive `src\luoghi.py`.
5. **La prova dell'installazione.** Da un terminale nuovo, con il Python di MinerU: `python -I -B src\prova_luoghi.py`. L'ultima riga dice l'esito di tutto: l'installazione è riuscita solo se è «PROVE DELL'INSTALLAZIONE: TUTTE PASSATE». Se una prova cade, l'ultima riga è «PROVE DELL'INSTALLAZIONE: NON PASSATE» e dice che cosa è caduto.
6. **I permessi della sessione.** Dalla cartella di VerbatiMD, con il Python di MinerU scritto con il suo percorso intero: `<Python di MinerU> -I -B src\go.py permessi`. Scrive in `.claude\settings.local.json` le regole con cui la sessione di Claude Code lancia senza chiedere i tre programmi che lancia lei, `go.py`, `controllo.py` e `candidati.py`, con quel Python: senza, la sessione chiede il permesso a ogni lancio, e un lavoro lasciato solo si ferma lì. Le regole valgono per le sessioni aperte dopo, e per quel Python e quella cartella: se uno dei due cambia, il comando si rilancia. Ciò che il file porta già resta. Se il percorso del Python o della cartella porta uno spazio il comando non scrive niente e lo dice: metti MinerU e VerbatiMD in cartelle senza spazi.

## Un documento, dal PDF al Markdown verificato

Il lavoro lungo gira senza la persona; alla persona resta il solo controllo. Lo porta avanti una sessione di Claude Code aperta nella cartella di VerbatiMD: lancia un programma solo, `src\go.py`, e fa ciò che il programma stampa. Le istruzioni per la sessione stanno in `CLAUDE.md`, che Claude Code legge da sé.

**Come si chiede**

1. Metti i PDF nella **porta**, `_IN`: uno o molti. Restano lì: VerbatiMD ne prende una copia, e non ti sposta né cancella il file che hai messo. Lo stesso PDF lasciato nella porta non rientra in coda a ogni giro, perché di ciò che ha già preso VerbatiMD tiene il conto per l'impronta dei byte.
2. Nella sessione scrivi `/VerbatiMD-go`, o chiedilo a parole: «porta avanti il lavoro sui PDF». Ogni PDF tiene il nome che ha, ripulito dei caratteri che rompono un percorso.
3. Con `/VerbatiMD-go-rename` ogni PDF prende invece il nome cognome-anno-titolo, dai dati di Crossref. La sessione ti mostra l'elenco dei nomi una volta sola, per tutti i PDF, e parte al tuo sì; un PDF senza DOI tiene il suo nome.

Poi puoi andartene. La prima volta la sessione ti chiede dov'è il Python di MinerU.

**Che cosa succede senza di te**, per ogni PDF, uno via l'altro:

- una copia del PDF entra in una cartella sua, con il nome deciso, e l'originale resta nella porta;
- la lettura del PDF con MinerU, una seconda lettura ottica e la verifica. Su un libro di mille pagine dura ore;
- il testo dell'editore, quando esiste;
- i giudici: tre lettori, che la sessione lancia in parallelo, leggono i ritagli alla cieca, senza vedere il `.md`, mentre la lettura del PDF dopo è già partita. Le correzioni su cui i tre concordano si chiudono a loro nome, con la prova nel registro; le altre vanno alla persona;
- la pagina del controllo, che la sessione pubblica come artifact privato. In chat arriva una riga per ogni documento pronto, con il collegamento alla sua pagina.

Un PDF che si ferma per un errore non ferma gli altri: l'errore arriva in chat e sta nel riepilogo. Alla fine `mattino-<data>.md`, nella cartella dei documenti, dice lo stato di ogni documento e dove guardare. `go.py stato` lo dice in ogni momento.

**Il controllo, che è tuo**

Apri la pagina di un documento. Ha fino a quattro parti: i punti aperti, i caratteri del PDF da confermare, un campione a caso di ciò che la verifica ha dato per buono, le correzioni da confermare, costruite dai giudici o dal lettore delle formule. Ogni voce mostra il ritaglio del PDF, con il punto segnato, e una domanda, quasi sempre se il testo del `.md` è quello del ritaglio: rispondi **«È corretto»**, **«È sbagliato, riscrivo il testo»**, e allora scrivi il testo che vedi, o **«È sbagliato, descrivo il problema senza riscrivere il testo»**, e allora scrivi che cosa non va. Con la descrizione il `.md` non cambia: un punto resta aperto con le tue parole, e il documento non arriva a «verificato» finché non si risolve; una voce del campione si registra come errore; un carattere del PDF resta da confermare; ogni voce dice sotto il tasto che cosa succede lì. Le descrizioni la sessione le riporta tutte insieme: quelle che si ripetono servono a fare una regola generale. Alla fine premi **«Invio»**.

In un libro un carattere del PDF confermato in un capitolo ti torna, con un esempio, nel primo controllo di ogni capitolo nuovo in cui compare: lo stesso nome di font non garantisce lo stesso disegno. Se lì il simbolo è un altro, scrivilo: in quel capitolo vale il tuo. Se rispondi solo «no», il controllo dopo ti chiede quale simbolo vedi, e il capitolo non arriva a «verificato» finché non lo scrivi. La sessione porta le risposte nel registro e nel testo, a tuo nome. Un «È sbagliato, riscrivo il testo» con il testo giusto diventa la correzione quando il pezzo è testo senza formule; altrimenti resta da guardare, salvo su un punto che la verifica ha aperto su una formula — su una formula a parte, su una formula in linea, su un apice o un pedice — quando la sua riga porta una formula sola: lì ciò che hai scritto, o il problema che hai descritto, va a un lettore che riscrive la formula guardando la pagina, e la formula riscritta ti torna nella pagina dopo come proposta, disegnata accanto a quella di prima. Entra nel testo solo se la approvi. Dove il programma non può chiederla — la riga porta più formule, il testo porta la stessa formula più volte, il ritaglio manca — il punto resta a te, e la sessione te lo dice con la ragione. Un punto aperto sul testo, anche se la sua riga porta una formula in linea, non va a quel lettore: lì la correzione è del testo. Una voce del campione con una formula resta da guardare. Se resta qualcosa arriva una pagina nuova, con le sole voci rimaste; quando non resta niente, il programma scrive accanto al `.md` il file `certificato.md`: le impronte del PDF e del `.md`, lo stato, ogni punto deciso con chi e su quale prova, il campione, e ciò che non era verificabile.

**Dove trovi il risultato.** Ogni documento esce in `_OUT\<nome>\`: il `.md`, il PDF da cui viene, `<nome>_file\` con le sole figure che il testo mostra, e il certificato. La consegna si scrive appena la pagina del controllo è pronta, anche con i punti ancora aperti — è `NON-VERIFICATO.md`, più sotto, che lo dice: il certificato la coda lo scrive solo quando il documento è verificato —, e si riscrive a ogni giro di risposte; se dopo le risposte c'è una formula da far riscrivere, si riscrive quando la pagina nuova è pronta. Nel testo, i collegamenti alle figure puntano a `<nome>_file\`, e quelli ai ritagli delle formule e delle tabelle e ai rapporti della verifica in `_raw\`, che servono a chi verifica, non ci sono; dal certificato escono i collegamenti ai rapporti in `_raw\` e, dove stanno fra parentesi tonde, quelli ai ritagli, perché il resto delle sue righe è la prova di ciò che la verifica ha deciso e non si riscrive. Nel testo consegnato la riga che non portava altro che il collegamento, e la voce di elenco di cui resterebbe la sola etichetta, come «Rapporto:», diventano una riga vuota, così che il testo consegnato abbia le stesse righe del testo di lavoro e un numero di riga valga nei due; nel certificato consegnato quella riga e quella voce se ne vanno; un collegamento a una figura che si riscrive tiene la sua riga. Dentro un recinto di codice, dove il testo è citato, niente cambia. Finché un testo non è verificato, accanto a lui la consegna scrive anche `NON-VERIFICATO.md`: dice che i testi elencati si possono leggere come sono, ma possono portare errori che nessuno ha ancora corretto e non sono una copia fedele del PDF su cui contare, e per ciascuno la riga del suo stato, a che punto è la verifica. Un testo di cui la verifica non ha scritto uno stato vi compare: nessuno l'ha detto verificato. Il file c'è perché una cartella con il testo e il PDF, senza niente altro, sembrerebbe pronta; e la sessione lo dice con una riga «consegnato NON VERIFICATO». La consegna lo toglie da sé quando ogni testo della cartella è verificato. Il materiale di lavoro resta nella cartella dei documenti e non entra in `_OUT`: la consegna si può dare a chi legge così com'è. Il certificato consegnato porta in fondo il paragrafo «La consegna», con l'impronta SHA-256 dei byte del `.md` consegnato: è quella che puoi verificare sul file che hai in mano. Ciò che metti tu in `_OUT\<nome>\` non viene cancellato: se una figura o una sezione non vale più, il programma te lo dice in una riga invece di toglierla, e le sole cancellazioni avvengono in `<nome>_file\`, la cartella che la consegna crea e nomina da sé.

Il `.md` è `testo.md` nella cartella del documento; un libro ha un `.md` per sezione. La riga di stato in `index.md` dice «verificato il … da …» quando il lavoro è finito. Un documento verificato resta verificato: una versione nuova dei programmi non lo ricontrolla da sé. Se vuoi vedere se una versione nuova trova qualcosa che la vecchia non aveva visto, lo chiedi tu, in via eccezionale: non è un passo della coda.

**Lo spazio prima di una virgola o di un punto.** La lettura del PDF lascia a volte uno spazio prima di una virgola o di un punto: nel `.md` «`$x$ , as`», dove la pagina stampa «x, as». Fuori dalle formule, dal codice e dagli indirizzi, la virgola e il punto si attaccano al carattere che li precede: quello spazio lo toglie una regola fissa, e non un modello, anche dove il PDF lo porta per un refuso, che così si corregge. La regola non chiede la tua conferma, e il registro la dichiara a nome della regola, non di una persona. Lo spazio resta dove toglierlo cambierebbe la struttura del Markdown: in testa a una riga o a una cella, fra un numero in testa alla riga e il punto, che diventerebbe una voce di elenco numerato, dopo un commento di pagina e dopo un indirizzo scritto nel testo. La regola vale per la virgola e il punto soli, non per il punto e virgola e i due punti. Un altro refuso del PDF che incontri si corregge se approvi la correzione, come ogni altra; VerbatiMD non li cerca.

**I passi, uno per uno.** `go.py` lancia gli altri programmi di `src\` nell'ordine giusto: `pdf2md.py`, `lettura_c.py`, `verifica.py`, `editore.py`, `giudici.py`, `controllo.py`, `formule.py`, `certificato.py`, `consegna.py`, `mattino.py`. Ognuno dice in testa al suo file che cosa fa e come si usa, per chi vuole rifare un passo a mano, con il Python di MinerU e con `-I`. Un documento che è già nella cartella dei documenti entra nella coda con `go.py avanti --solo <cartella>`. Un documento finito prima che la consegna ci fosse non esce da sé in `_OUT`: lo si fa uscire con `consegna.py <cartella del documento>`.

## Le prove fisse, per chi cambia i programmi

Chi cambia i programmi, o prova una versione nuova sui suoi documenti, vuole sapere due cose: che la versione non rompe ciò che una persona ha già approvato, e quanti errori la verifica lascia passare per buoni. Le misura `src\prove_fisse.py`, con il Python di MinerU e con `-I -B`. Le prove stanno nella cartella `_prove-fisse\` dentro la radice: accanto a `src\` se non hai dichiarato la radice, altrimenti nella radice che hai dichiarato, con la variabile `VERBATIMD_RADICE` o con la voce `radice` del file `luoghi.json`, per esempio `C:\AI\_prove-fisse`. Con la variabile `VERBATIMD_PROVE`, o con la voce `prove` di `luoghi.json`, le metti dove vuoi. Portano il testo dei tuoi documenti, e restano sulla tua macchina.

1. `prove_fisse.py fissa <cartella del documento>\<file>.pdf`, o `…pdf:<sezione>` per la sezione di un libro, mette da parte una copia ferma del documento. Il documento deve essere verificato, con 0 punti aperti, e la versione in uso lo deve riprodurre uguale.
2. `prove_fisse.py fissa-errori` genera, una volta, l'insieme degli errori da inserire nelle copie ferme. Rilanciato, aggiunge solo ciò che manca, un documento o un tipo d'errore nuovo.
3. `prove_fisse.py tutte`, a ogni versione, rigenera ogni documento da una copia temporanea della sua copia ferma, che resta com'è, confronta il risultato con la copia ferma, e rifà gli stessi errori. Il rapporto va in `_prove-fisse\esiti\`, e l'ultima riga dice l'esito:
   - «VERDE»: niente è cambiato.
   - «DA LEGGERE»: qualcosa è cambiato, o manca ancora un esito accettato con cui confrontare, o in una riga cambiata il testo di una correzione scritta da una persona compare meno volte, o il testo che correggeva di più, e il programma non può dire da solo se la correzione è ancora al suo posto: il rapporto la nomina. Una correzione il cui testo si sposta senza cambiare quante volte compare non si nomina. Ogni riga cambiata si legge contro il PDF.
   - «ROSSO»: la versione non si usa così com'è. I casi sono questi: perde qualcosa che una persona ha scritto — una correzione non è più fra le applicate, il testo che ha scritto non c'è più in tutto il `.md`, o un punto che ha chiuso non c'è più; lascia passare un errore che prima prendeva, o una sua correzione automatica diventa sbagliata; pdf2md o la verifica si fermano, o il `.md`, lo stato o il rapporto della verifica rigenerati mancano o non si leggono; una copia ferma è stata cambiata a mano, o non ha il suo riferimento; con gli stessi programmi il risultato non è più quello di prima; non c'è ancora nessuna copia ferma, o l'insieme degli errori, o l'insieme o la base accettata non si leggono; nessun errore dell'insieme si applica più alle copie ferme. Che cosa fare in ogni caso lo dice la testa del file, anche per un ROSSO dovuto a un Python o a un pypdfium2 cambiati.

   I codici d'uscita sono 0 per VERDE, 1 per DA LEGGERE e 2 per ROSSO. Il codice 3 vuol dire che il comando si è fermato senza dare un esito, con una riga «PROVE FISSE - FERMATO» che dice perché. Succede con i luoghi dichiarati male, con un Python senza pypdfium2, con un comando scritto male, con un comando che non si può fare (`fissa` di un documento non verificato o già fissato, `fissa-errori` senza copie ferme o su una copia ferma cambiata, `accetta` rifiutato) e con un errore del programma. `prove_fisse.py -h` stampa l'aiuto ed esce con 0.
4. `prove_fisse.py accetta <esito>`, dopo la lettura, fa di un esito VERDE o DA LEGGERE la base dei confronti dopo. `<esito>` è il nome del giro, cioè il nome del rapporto in `esiti\` senza `.md`, oppure il percorso del suo `.md` o del suo `.json`. Un esito ROSSO non si accetta, e nemmeno un esito vecchio, superato da un'accettazione fatta dopo, né un documento rigenerato che non è più verificato con 0 punti aperti.

Che cosa confronta ogni prova, e come, lo dice la testa del file.

## Che cosa esce dalla tua macchina

Con le impostazioni di partenza la lettura gira in locale, ed escono queste cose sole: il DOI verso Crossref, la richiesta del testo all'editore, i ritagli verso i giudici, e verso il lettore delle formule il ritaglio, la formula e le parole con cui l'hai detta sbagliata. La pagina del controllo, che porta gli stessi ritagli e i pezzi di testo delle sue voci, sta fra gli artifact del tuo account di Claude, privata. Il PDF intero esce solo se lo scegli tu.

## Che cosa ancora non fa

- Il controllo arriva in una pagina sola per documento, con simboli, punti e campione insieme.
- Della punteggiatura la verifica confronta i soli segni `. , ; : ( ) [ ] ? !` del testo fuori dalle formule: non la lineetta, la barra, le virgolette e gli apostrofi, né i segni dentro le formule, in linea o a parte, e nelle tabelle; un segno al bordo di una formula si confronta come fuori.

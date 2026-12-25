# Manuale di VerbatiMD

Il `README.md` dice a che cosa serve VerbatiMD, come si installa e come si porta un primo documento fino in fondo. Qui sta il resto: si cerca quando serve, non si legge dall'inizio.

1. Installazione: controllare i file, aggiornare, la versione di MinerU, dove stanno le cose, i permessi
2. La coda: nomi dei file, modelli, che cosa succede senza di te
3. Il controllo in chat
4. Un libro
5. La consegna e il certificato
6. Un documento già verificato
7. Che cosa il testo riporta, e che cosa corregge da sé
8. I passi, uno per uno
9. Le prove fisse, per chi cambia i programmi

## 1. Installazione

### Controllare che i file siano quelli della versione

Le versioni stanno nel repository `https://github.com/MarcoInfulati/VerbatiMD`, ognuna con il suo tag, `v<n.m.x>`. Una versione non porta un file di impronte: l'elenco con cui confronti i tuoi file è quello che GitHub dà del repository, per lo stesso tag. Per ogni file GitHub dà il percorso e l'impronta Git dei suoi byte, e la stessa impronta la calcola Git sul file che hai scaricato. Per questo controllo serve [Git](https://git-scm.com/download/win).

Il controllo si fa sulla cartella appena estratta, prima di metterci altro: i documenti, la porta, la consegna o un `luoghi.json` risulterebbero in più. Apri PowerShell, incolla i comandi qui sotto dopo aver scritto nelle prime due righe la versione e la cartella estratta, quella con `src\` dentro, e premi Invio:

```powershell
$versione = 'v1.2.0'
$cartella = 'C:\Users\io\Downloads\VerbatiMD-1.2.0'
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

L'ultima riga dice «Tutto coincide» solo se ogni file dell'elenco c'è e coincide, e nella cartella non c'è altro. Se un file è diverso, manca o è in più, ciò che hai non è la versione: non installarla.

Se il controllo dell'archivio non torna, o se preferisci Git, clona la versione così:

```powershell
git clone -c core.autocrlf=false --branch v<n.m.x> https://github.com/MarcoInfulati/VerbatiMD
```

Con `core.autocrlf` a `true` Git scrive i file di testo con un'altra fine riga, e nessuno coinciderebbe; per la stessa ragione il controllo usa `--no-filters`. La cartella `.git` del clone il controllo la salta, e nella cartella fissa non si copia.

### Aggiornare

Una versione nuova si controlla allo stesso modo. Poi, a sessioni chiuse:

1. se in `src\` hai un tuo `modelli.json` o `luoghi.json`, mettilo da parte;
2. togli la cartella `src\` di prima e metti al suo posto quella nuova, con i tuoi due file; sostituisci `README.md`, `CLAUDE.md` e i file di `.claude\`;
3. lascia stare tutto il resto: nella cartella di VerbatiMD ci sono i tuoi documenti e MinerU;
4. controlla che MinerU e i suoi pacchetti siano quelli che la versione nuova vuole: apri il manuale nuovo, `src\MANUALE.md`, e fai ciò che dice alla voce «La versione di MinerU». Se vieni dalla `v1.1.0`, MinerU sta dove l'avevi messo tu: in quei comandi scrivi il suo Python al posto di `mineru\.venv\Scripts\python.exe`.

Tieni una copia dei programmi di prima, se vuoi poter tornare indietro.

Claude Code si aggiorna da un terminale, a sessioni chiuse, con `claude update`, o con `winget upgrade Anthropic.ClaudeCode` se l'hai installato con winget. `claude --version` dice quale versione hai.

### La versione di MinerU

VerbatiMD è provato con **MinerU 4.2.2**, la versione che il README fa installare. Il comando del README la prende dalla [pagina di MinerU 4.2.2](https://pypi.org/project/mineru/4.2.2/) su PyPI, l'archivio dei programmi Python; il codice e le novità di quella versione stanno [su GitHub](https://github.com/opendatalab/MinerU/releases/tag/mineru-4.2.2-released).

Contano anche i pacchetti che MinerU usa, perché lui ne lascia libera la versione. Quelle delle prove stanno in `src\mineru-versioni.txt`, e il comando del README le fa rispettare con `-c`. Senza quel file pip prende le più nuove: il testo può cambiare, o la lettura fermarsi con un errore come «Version 2 of 'kernels-community/activation' is not available in the local cache».

Non aggiornare MinerU per conto tuo: una versione più nuova può leggere le pagine in un altro modo. Con la 4.4.6, su tre articoli già verificati, il testo si allontanava da quello giusto e i punti aperti aumentavano. Se una versione di VerbatiMD passa a un altro MinerU, lo dice il suo README.

VerbatiMD non controlla che cosa hai installato. Per saperlo apri PowerShell nella cartella di VerbatiMD e scrivi, una riga alla volta:

```powershell
mineru\.venv\Scripts\python.exe -m pip show mineru
mineru\.venv\Scripts\python.exe -m pip install --dry-run -c src\mineru-versioni.txt "mineru[torch]==4.2.2"
```

La prima deve dire `Version: 4.2.2`. La seconda non installa niente, anche se può scaricare qualche file: se fra le ultime righe scrive «Would install», i pacchetti che hai non sono tutti quelli delle prove, e lì nomina quelli che ci vorrebbero. L'avviso che c'è una versione nuova di pip non conta. Per rimediare, a sessioni chiuse, cancella la cartella `mineru\.venv` e riscrivi le righe del passo 3 dell'installazione, nel README, da quella che crea `mineru\.venv` a quella con `-c`. Le righe dopo riguardano i modelli, che stanno in `mineru\home` e restano: scrivi anche quelle solo se non li avevi ancora scaricati.

I modelli MinerU li scarica nell'ultima versione pubblicata, e non permette di sceglierne un'altra. Uno di quelli che leggono le tabelle oggi non è più quello delle prove: confrontati su 60 tabelle, danno le stesse uscite. Se ne cambia un altro la lettura può cambiare, e VerbatiMD non te lo dice.

### Dove stanno le cose

Tutto sta nella cartella di VerbatiMD, quella che hai scelto installando:

| Cartella | Che cosa contiene | La variabile che la sposta |
|---|---|---|
| `_IN` | la porta: i PDF da convertire | `VERBATIMD_INGRESSO` |
| `_OUT` | la consegna: una cartella per documento | `VERBATIMD_USCITA` |
| `data` | i documenti su cui si lavora: letture, registri, testi | `VERBATIMD_LAVORO` |
| `_copie` | le copie di sicurezza che i programmi fanno prima di riscrivere | `VERBATIMD_COPIE` |
| `_prove-fisse` | le prove fisse, per chi cambia i programmi | `VERBATIMD_PROVE` |
| `mineru\home` | i modelli e la configurazione di MinerU | `VERBATIMD_MINERU_HOME` |
| `chiavi\elsevier.txt` | facoltativa: la chiave con cui chiedere a Elsevier il testo dei suoi articoli | `VERBATIMD_CHIAVE_ELSEVIER` |

`_IN` la crei tu, una volta: se non c'è, il programma lo dice a ogni giro con una riga `AVVISO` e dalla porta non prende niente, perché una porta scritta male non lavori in silenzio su una cartella vuota. Le altre nascono da sé quando servono.

La configurazione di MinerU è `mineru\home\config.yaml`, copiata da `src\mineru-config.yaml`. Dice con quale motore leggere le pagine, `llama-cpp`: è quello con cui VerbatiMD è provato. Con un altro la lettura può cambiare, e quanto non è misurato.

Se ne vuoi una altrove, per esempio i documenti su un disco più grande, dichiarala con la sua variabile:

```powershell
setx VERBATIMD_LAVORO "D:\documenti-verbatimd"
```

La cartella che dichiari la crei tu: se non c'è la coda si ferma e lo dice, perché un percorso scritto male non la faccia lavorare altrove in silenzio. `setx` vale per sempre e per i terminali aperti dopo, e vale per ogni copia di VerbatiMD che hai su questo computer. `VERBATIMD_RADICE` sposta insieme tutte le cartelle che non hai dichiarato una per una. Le altre voci, e il file `luoghi.json` che può portarle al posto delle variabili, le descrive la testa di `src\luoghi.py`; lanciato da solo, quel programma stampa i luoghi in vigore e dice se ci sono.

### La prova completa dei programmi

La prova del README guarda la sola installazione. Senza `--solo`, `src\prova_luoghi.py` lancia le prove di tutti i programmi, a gruppi, e dura qualche minuto: ogni gruppo che finisce scrive una riga, i più lunghi per ultimi. L'ultima riga deve dire «PROVE DELL'INSTALLAZIONE: TUTTE PASSATE»; se una prova cade, la riga dice quale. Serve a chi cambia i programmi, o a chi vuole una segnalazione più precisa.

### I permessi

`src\go.py permessi` scrive in `.claude\settings.local.json` le regole con cui la sessione di Claude Code lancia senza chiedere i quattro programmi che lancia lei, `go.py`, `controllo.py`, `riscrivi.py` e `candidati.py`, e corregge senza chiedere la copia del testo su cui lavora con te, `in-correzione.md`. Senza queste regole la sessione chiede il permesso ogni volta, e un lavoro lasciato solo si ferma lì.

- Le regole valgono per le sessioni aperte dopo, per quel Python, quella cartella e quella dei documenti: se una di queste cose cambia, il comando si rilancia.
- Ciò che il file porta già resta.
- Se il percorso del Python o della cartella porta uno spazio, il comando non scrive niente e lo dice: metti MinerU e VerbatiMD in cartelle senza spazi.

## 2. La coda

Il lavoro lungo gira senza di te. Lo porta avanti la sessione di Claude Code aperta nella cartella di VerbatiMD: lancia un programma solo, `src\go.py`, e fa ciò che il programma stampa. Le istruzioni per la sessione stanno in `CLAUDE.md`, che Claude Code legge da sé.

### Chiedere il lavoro, e i nomi dei file

- Nella porta metti uno o molti PDF. Restano lì: VerbatiMD ne prende una copia, e non sposta né cancella il file che hai messo. Lo stesso PDF non rientra in coda a ogni giro, perché di ciò che ha già preso VerbatiMD tiene il conto per l'impronta dei byte.
- Con `/VerbatiMD-go`, o chiedendolo a parole, ogni PDF tiene il suo nome, ripulito dei caratteri che rompono un percorso.
- Con `/VerbatiMD-go-rename` ogni PDF prende il nome cognome-anno-titolo, dai dati di Crossref. La sessione ti mostra l'elenco dei nomi una volta sola, per tutti i PDF, e parte al tuo sì. Un PDF senza DOI tiene il suo nome.

### I modelli che leggono le pagine

Li scegli tu al primo lancio; poi VerbatiMD li ricorda, e a ogni lancio dice in una riga quali sono e come si cambiano. Sono due: uno fa da giudice e da primo lettore, l'altro da secondo lettore. Devono essere diversi, perché due lettori dello stesso modello perdono gli stessi errori.

- Di ognuno scegli la versione e l'**effort**, cioè quanto il modello ragiona prima di rispondere: `low`, `medium`, `high`, `xhigh`, `max`.
- La proposta è Sonnet 5.6 e Opus 5.6, tutti e due a effort `medium`: sono i due modelli con cui VerbatiMD è stato provato.
- Il minimo è Sonnet 5.6 a effort `medium`: ciò che sta sotto non si accetta. Un modello che non è stato misurato si accetta, e VerbatiMD ti avvisa che quanti errori vede non si sa.
- Prima che il lavoro parta, una prova di pochi secondi controlla che a rispondere siano proprio i modelli scelti. Un nome sbagliato, o un modello che il tuo account non può usare, si scopre lì.

Per cambiarli chiedilo alla sessione. La scelta sta in `src\modelli.json`: se un aggiornamento toglie quel file, la sessione te la chiede di nuovo.

### Che cosa succede senza di te

Per ogni PDF, uno via l'altro:

1. una copia del PDF entra in una cartella sua, e l'originale resta nella porta;
2. MinerU legge il PDF, poi vengono una seconda lettura ottica e la verifica. Su un libro di mille pagine durano ore;
3. arriva il testo dell'editore, quando esiste;
4. tre giudici, lanciati in parallelo, leggono i ritagli alla cieca, senza vedere il testo. Le correzioni su cui i tre concordano si chiudono a loro nome, con la prova nel registro; le altre vanno a te;
5. due lettori, di modelli diversi, rileggono ogni paragrafo sulle pagine e scrivono le correzioni. Se uno non risponde, la sua lettura si chiede di nuovo, e tu intanto puoi cominciare dalle correzioni che ci sono; ma finché le letture non sono due il documento non si chiude. Se non risponde nemmeno la seconda volta, su quel documento la coda si ferma e ti dice che cosa fare;
6. in chat arriva una riga per ogni documento pronto, con quante voci ti chiede.

Un PDF che si ferma per un errore non ferma gli altri: l'errore arriva in chat e sta nel riepilogo. Alla fine `mattino-<data>.md`, nella cartella dei documenti, dice lo stato di ogni documento e dove guardare. `go.py stato` lo dice in ogni momento.

## 3. Il controllo in chat

Il controllo si fa un documento alla volta e un messaggio alla volta. Prima arrivano le correzioni che i lettori hanno scritto rileggendo il testo sulle pagine, una per paragrafo. Poi vengono i punti rimasti aperti, con ciò che l'assistente ha visto sulla pagina, le correzioni proposte dai giudici, e i caratteri del PDF da confermare.

**Che cosa mostra un messaggio.** Lo scrive il programma: il ritaglio del PDF con il punto segnato, il testo disegnato con le formule come si leggono, e una domanda. La domanda è se il testo è corretto, o se lo è con la correzione proposta, o senza un testo del PDF che non porta, come una testata. Per un carattere del PDF che nel testo non si ritrova ti chiede se è il simbolo che il programma propone, o quale sia. Più voci insieme ti arrivano solo quando mostrano lo stesso errore, e puoi rispondere per numero: «1: sì 2: manca la virgola».

**Che cosa succede con le tue parole.**

- Se dici che cosa non va, la sessione corregge il testo dove serve, anche fuori dal tratto segnato e in più paragrafi insieme. Te lo rimostra con il prima e il dopo disegnati, ti dice se il PDF porta scritto altro, e al tuo «sì» il testo resta. Nessun programma rifiuta una correzione, e da quando cominci il controllo nessun programma rigenera più il testo.
- Fa eccezione una correzione proposta dai giudici: se dici che cosa non va le tue parole restano sul punto, che torna fra i punti aperti nel controllo dopo, e lì si corregge.
- Se ci ripensi, l'ultima cosa che hai approvato torna com'era, e la voce ti si richiede.
- Se le tue parole non diventano una correzione, si registrano come descrizione: il testo non cambia, il punto resta aperto e torna nel controllo dopo con ciò che ne avevi detto, e il documento non arriva a «verificato» finché non si risolve. Un carattere del PDF resta da confermare.
- Le voci senza risposta tornano nel controllo dopo.

Le tue risposte entrano nel registro e nel testo a tuo nome.

## 4. Un libro

Un libro ha un testo per sezione, e si controlla una sezione alla volta. Un carattere del PDF confermato in un capitolo ti torna, con un esempio, nel primo controllo di ogni capitolo nuovo in cui compare: lo stesso nome di font non garantisce lo stesso disegno. Se lì il simbolo è un altro, scrivilo: in quel capitolo vale il tuo. Se rispondi solo «no», il controllo dopo ti chiede quale simbolo vedi, e il capitolo non arriva a «verificato» finché non lo scrivi.

Fai il controllo quando la coda è ferma: se la verifica di un'altra sezione finisce mentre confermi un simbolo, la tua conferma si può perdere, e la domanda torna.

## 5. La consegna e il certificato

Ogni documento esce in `_OUT\<nome>\`: il testo in `.md`, il PDF da cui viene, `<nome>_file\` con le sole figure che il testo mostra e, quando il documento è verificato, il certificato. Il materiale di lavoro resta nella cartella dei documenti: la consegna si può dare a chi legge così com'è.

- **Quando si scrive.** Appena il controllo è pronto, anche con i punti ancora aperti, e di nuovo a ogni giro di risposte. Se dopo le risposte ci sono paragrafi da rileggere, si riscrive quando sono riletti e il controllo nuovo è pronto.
- **`NON-VERIFICATO.md`.** Finché un testo non è verificato, dice che si può leggere com'è, ma può portare errori che nessuno ha ancora corretto e non è una copia fedele del PDF su cui contare; e di ogni testo non ancora verificato dice a che punto è la verifica. La consegna lo toglie da sé quando ogni testo della cartella è verificato.
- **Le righe.** I collegamenti ai ritagli e ai rapporti della verifica, che servono a chi verifica, nel testo consegnato non ci sono. Una riga che portava solo quello diventa vuota: il testo consegnato ha le stesse righe di quello di lavoro, e un numero di riga vale nei due. Dentro un blocco di codice niente cambia.
- **Ciò che metti tu** in `_OUT\<nome>\` non viene cancellato. Se una figura o una sezione non vale più, il programma te lo dice invece di toglierla; le sole cancellazioni avvengono in `<nome>_file\`, la cartella che la consegna crea e nomina da sé.

Il **certificato**, `certificato.md`, porta le impronte del PDF e del testo, lo stato, i refusi dell'autore corretti nel testo, ogni punto deciso con chi e su quale prova, la rilettura, e ciò che non era verificabile. In fondo ha il paragrafo «La consegna», con l'impronta SHA-256 dei byte del testo consegnato: è quella che puoi verificare sul file che hai in mano.

Nella cartella dei documenti il testo di lavoro è `testo.md`, e la riga di stato in `index.md` dice «verificato il … da …» quando il lavoro è finito.

## 6. Un documento già verificato

Un documento verificato resta verificato: una versione nuova dei programmi non lo ricontrolla da sé. Se vuoi vedere se una versione nuova trova qualcosa che la vecchia non aveva visto, di' alla sessione quale documento riguardare: lancia `go.py riguarda <cartella>`, con `--nome <sezione>` per la sezione di un libro, cioè la sola verifica.

- Se una regola fissa di oggi ha qualcosa da correggere, per esempio uno spazio prima di una virgola, la correzione entra da sé, il registro la dichiara, e certificato e consegna si rifanno.
- Se trova dei punti li guardate nel controllo in chat, quelli soli. Le tue decisioni di prima e il testo consegnato restano, e finché un punto è aperto il certificato dice che non vale.
- Se dei punti li ha trovati una verifica lanciata in un altro modo il documento resta verificato, e te lo dicono accanto, in una riga, `index.md`, `go.py stato` e `go.py avanti`.

## 7. Che cosa il testo riporta, e che cosa corregge da sé

Queste cose le fa un programma, non un modello, e non chiedono la tua conferma. Le due che correggono il testo, lo spazio e la «ƒ», il registro le dichiara a nome della regola, non di una persona.

**Le figure.** Ogni figura stampata è un'immagine sola, con tutti i suoi pannelli, subito prima della sua didascalia. Un nome stampato a lettere larghe, che la lettura dà come «F I G U R E 1», nel testo è «FIGURE 1», e così quello di una tabella; se ha il numero del capitolo, «F I G U R E 2 . 1», solo dove lo conferma il testo che il PDF ha dentro. Una tabella con disegni o fotografie nelle celle c'è come tabella e, subito dopo, come immagine. Diventano una voce del controllo, con il suo ritaglio:

- un disegno della pagina che nessuna immagine mostra, o un'immagine che taglia un pezzo della figura;
- una didascalia che non ha accanto la sua figura, una figura senza nome o con il nome di un'altra, un pannello che può essere della figura accanto;
- una figura che nel testo viene prima di ciò che sulla pagina le sta sopra, o divide un testo che le gira intorno;
- una didascalia che si è presa un testo del documento, un testo che può essere il seguito di una didascalia o del capoverso prima di lei, un testo che comincia a metà di una frase senza avere prima il suo inizio;
- un testo che la lettura ha scartato come una testata o un piede e che non si ripete. Non una legenda che nel PDF è un'immagine, senza caratteri: quella può mancare senza un avviso.

Il controllo non vede tutto: che cosa può sfuggirgli lo dice il README. E a volte chiede di cose giuste, come le voci di un elenco che cominciano in minuscolo.

**Lo spazio prima di una virgola o di un punto** si toglie, anche dove il PDF lo porta per un refuso: «`$x$ , as`» diventa «`$x$, as`». Vale fuori dalle formule, dal codice e dagli indirizzi. Lo spazio resta dove toglierlo cambierebbe la struttura del Markdown: in testa a una riga o a una cella, fra un numero in testa alla riga e il punto, che diventerebbe una voce di elenco numerato, dopo un commento di pagina e dopo un indirizzo scritto nel testo. La regola vale per la virgola e il punto soli, non per il punto e virgola e i due punti.

**La f con l'uncino.** Dove la lettura scrive «ƒ» e la pagina stampa una «f» in corsivo, come nel fattore d'attrito, il testo porta «f»: nel testo, nelle tabelle e nelle formule. Resta com'è nel codice, nei commenti e negli indirizzi, che si copiano carattere per carattere.

**Le citazioni e le scritte nel margine.** Una citazione fra parentesi quadre, «[1–3]», sta in apice dove la pagina la stampa in apice. In apice o in linea rimanda alla stessa nota: l'altezza non ti si chiede, il numero sì. Una scritta di traverso nel margine, come il timbro di chi ha scaricato il file, sta in nota in fondo a ogni pagina che la porta, con il testo che il PDF ha dentro.

Due cose invece non le decide una regola:

**I refusi dell'autore.** Il testo mira a essere corretto, e un refuso stampato sulla pagina si corregge quando si trova. Un refuso è ciò che il documento stesso smentisce: una parola che non esiste, una scritta due volte, un simbolo diverso da come la frase accanto lo definisce. Lo propone chi rilegge le pagine, che non lo cerca apposta, o lo dici tu. Il messaggio lo chiama refuso dell'autore, ti dice quale passo lo smentisce, e senza il tuo «sì» non entra niente. Fa eccezione una «l» stampata al posto della cifra 1 dentro un numero: la corregge una regola, e il registro la dichiara. Lì il testo è diverso dal PDF di proposito, e il certificato lo dichiara in una parte sua: la pagina, che cosa stampa il PDF, che cosa dice il testo, che cosa lo smentisce, chi l'ha trovato e chi l'ha approvato. Se la lettura aveva già scritto la forma giusta, il refuso si dichiara soltanto. Dove il programma non sa leggere che cosa stampa il PDF, il certificato lo dice; e se quel posto cambia ancora, e il refuso non si ritrova più, dice anche questo, finché non dici tu che il testo va bene così.

**Due segni uguali a occhio.** Un pedice «0» e un pedice «o», una «w» minuscola e una maiuscola in un indice, nel ritaglio si vedono uguali. Quando una voce ti chiede di sceglierne uno, il messaggio ti dice che cosa il PDF ha scritto, quanto misura il segno accanto a quanto misurerebbe l'altro, e come il documento scrive lo stesso simbolo altrove, con quante volte.

**Che cosa la verifica confronta della punteggiatura.** I soli segni `. , ; : ( ) [ ] ? !` del testo fuori dalle formule; nelle tabelle le sole parentesi; un segno al bordo di una formula vale come fuori. Non confronta la lineetta, le virgolette e gli apostrofi, né la barra fra due parole, «and/or»; quella fra due cifre, due unità di misura o due lettere sole, «3/4», «kg/m³», la confronta.

## 8. I passi, uno per uno

`go.py` lancia gli altri programmi di `src\` nell'ordine giusto: `pdf2md.py`, `lettura_c.py`, `verifica.py`, `editore.py`, `giudici.py`, `rilettura.py`, `controllo.py`, `certificato.py`, `consegna.py`, `mattino.py`. Ognuno dice in testa al suo file che cosa fa e come si usa, per chi vuole rifare un passo a mano, con il Python di MinerU e con `-I`.

Un documento che è già nella cartella dei documenti entra nella coda con `go.py avanti --solo <cartella>`. Un documento finito prima che la consegna ci fosse non esce da sé in `_OUT`: lo si fa uscire con `consegna.py <cartella del documento>`.

## 9. Le prove fisse, per chi cambia i programmi

Chi cambia i programmi, o prova una versione nuova sui suoi documenti, vuole sapere due cose: che la versione non rompe ciò che una persona ha già approvato, e quanti errori la verifica lascia passare per buoni. Le misura `src\prove_fisse.py`, con il Python di MinerU e con `-I -B`. Le prove stanno nella cartella `_prove-fisse\`, accanto a `src\` o nella radice che hai dichiarato. Portano il testo dei tuoi documenti, e restano sulla tua macchina.

1. `prove_fisse.py fissa <cartella del documento>\<file>.pdf`, o `…pdf:<sezione>` per la sezione di un libro, mette da parte una copia ferma del documento. Il documento deve essere verificato, con 0 punti aperti, e la versione in uso lo deve riprodurre uguale.
2. `prove_fisse.py fissa-errori` genera, una volta, l'insieme degli errori da inserire nelle copie ferme. Rilanciato, aggiunge solo ciò che manca, un documento o un tipo d'errore nuovo.
3. `prove_fisse.py tutte`, a ogni versione, rigenera ogni documento da una copia temporanea della sua copia ferma, che resta com'è, confronta il risultato con la copia ferma, e rifà gli stessi errori. Il rapporto va in `_prove-fisse\esiti\`, e l'ultima riga dice l'esito:
   - «VERDE»: niente è cambiato.
   - «DA LEGGERE»: qualcosa è cambiato, o manca ancora un esito accettato con cui confrontare, o in una riga cambiata il testo di una correzione scritta da una persona compare meno volte, o il testo che correggeva di più, e il programma non può dire da solo se la correzione è ancora al suo posto: il rapporto la nomina. Una correzione il cui testo si sposta senza cambiare quante volte compare non si nomina. Ogni riga cambiata si legge contro il PDF.
   - «ROSSO»: la versione non si usa così com'è. I casi sono questi: perde qualcosa che una persona ha scritto, cioè una correzione non è più fra le applicate, il testo che ha scritto non c'è più in tutto il `.md`, o un punto che ha chiuso non c'è più; lascia passare un errore che prima prendeva, o una sua correzione automatica diventa sbagliata; `pdf2md.py` o la verifica si fermano, o il `.md`, lo stato o il rapporto della verifica rigenerati mancano o non si leggono; una copia ferma è stata cambiata a mano, o non ha il suo riferimento; con gli stessi programmi il risultato non è più quello di prima; non c'è ancora nessuna copia ferma, o l'insieme degli errori, o l'insieme o la base accettata non si leggono; nessun errore dell'insieme si applica più alle copie ferme. Che cosa fare in ogni caso lo dice la testa del file, anche per un ROSSO dovuto a un Python o a un pypdfium2 cambiati.

   I codici d'uscita sono 0 per VERDE, 1 per DA LEGGERE e 2 per ROSSO. Il codice 3 vuol dire che il comando si è fermato senza dare un esito, con una riga «PROVE FISSE - FERMATO» che dice perché. Succede con i luoghi dichiarati male, con un Python senza pypdfium2, con un comando scritto male, con un comando che non si può fare (`fissa` di un documento non verificato o già fissato, `fissa-errori` senza copie ferme o su una copia ferma cambiata, `accetta` rifiutato) e con un errore del programma. `prove_fisse.py -h` stampa l'aiuto ed esce con 0.
4. `prove_fisse.py accetta <esito>`, dopo la lettura, fa di un esito VERDE o DA LEGGERE la base dei confronti dopo. `<esito>` è il nome del giro, cioè il nome del rapporto in `esiti\` senza `.md`, oppure il percorso del suo `.md` o del suo `.json`. Un esito ROSSO non si accetta, e nemmeno un esito vecchio, superato da un'accettazione fatta dopo, né un documento rigenerato che non è più verificato con 0 punti aperti.

Che cosa confronta ogni prova, e come, lo dice la testa del file.

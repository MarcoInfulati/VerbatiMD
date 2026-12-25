# VerbatiMD

VerbatiMD trasforma un PDF scientifico, articolo o libro, in un file Markdown fedele alla pagina: testo, formule, tabelle e figure. Poi lo verifica contro il PDF, punto per punto, e ti chiede di decidere solo dove le letture non coincidono.

## A che cosa serve

Un convertitore comune ti dà un testo che sembra giusto. Se un esponente ha perso il segno meno, se «10³» è diventato «103» o se una cella di tabella è finita nella riga sotto, nessuno te lo dice, e l'errore passa nei tuoi appunti, nei tuoi calcoli o nelle risposte dell'assistente a cui hai dato il file.

VerbatiMD serve a chi di quel testo deve potersi fidare: chi studia o cita un articolo, chi ne riprende formule e dati, chi prepara documenti da dare a un assistente. Per ogni PDF ottieni una cartella con quattro cose:

- **il testo**, in Markdown standard: un file di testo semplice, che si apre con qualunque editor, con le formule in LaTeX, le tabelle e il segno di dove comincia ogni pagina del PDF;
- **le figure**, ognuna intera, richiamata nel testo prima della sua didascalia;
- **il certificato**, quando il documento è verificato: dice che cosa è stato controllato, chi ha deciso ogni punto dubbio e su quale prova;
- **il PDF** da cui tutto viene.

## Come lavora

1. [MinerU](https://github.com/opendatalab/MinerU) legge il PDF sul tuo computer, due volte e in due modi diversi.
2. VerbatiMD confronta il testo con i caratteri scritti dentro il PDF e con la seconda lettura, e segna ogni differenza.
3. Sui punti dubbi tre lettori guardano il ritaglio della pagina senza vedere il testo. Dove concordano tutti e tre la loro lettura entra da sola, e il certificato la dichiara.
4. Altri due lettori, di modelli diversi, rileggono tutto il testo sulle immagini delle pagine e scrivono le correzioni che propongono.
5. Tu decidi in chat: vedi il ritaglio del PDF, il prima e il dopo e il perché, e rispondi «sì» oppure dici che cosa non va. Di ciò che i due lettori propongono entra nel testo solo quello che approvi.

I lettori sono modelli di Claude, e li lancia Claude Code. I passi dall'1 al 4 vanno avanti da soli. Il controllo in chat è la parte tua: per un articolo di 11 pagine, con 34 domande, a una persona ha preso 57 minuti. Un libro si controlla un capitolo alla volta.

## Che cosa serve

- **Windows**, il solo sistema su cui VerbatiMD è stato provato.
- **MinerU 4.2.2**, il programma che legge le pagine. È la versione con cui VerbatiMD è provato: non usarne un'altra, nemmeno più nuova. Con la 4.4.6, su tre articoli già verificati, il testo si allontanava da quello giusto e i punti da controllare aumentavano. Non devi scaricarlo a parte: lo fa il passo 3 dell'installazione, dalla [pagina di MinerU 4.2.2](https://pypi.org/project/mineru/4.2.2/). Le prove sono fatte con una scheda grafica NVIDIA; senza, la lettura è più lenta, e quanto cambi non è misurato.
- **Claude Code**, dalla versione 2.1.354, con un abbonamento a Claude o un account a consumo che possa usare i modelli Sonnet 5.6 e Opus 5.6. Ogni documento ne consuma una parte, perché i lettori vedono tutte le pagine.

## Installare

Tutto sta in una cartella sola: i programmi, MinerU con i suoi modelli, i tuoi documenti. Dove metterla lo scegli tu: qui è `C:\VerbatiMD`. Se ne scegli un'altra cambia solo quel percorso, che non deve contenere spazi.

1. **Installa ciò che serve**, se non ce l'hai: [Python 3.12](https://www.python.org/downloads/) e [Claude Code](https://code.claude.com/docs/en/setup). Apri Claude Code una volta, per entrare con il tuo account.
2. **Scarica VerbatiMD**: l'archivio [v1.2.0](https://github.com/MarcoInfulati/VerbatiMD/archive/refs/tags/v1.2.0.zip). Estrailo: dentro c'è una cartella `VerbatiMD-1.2.0`, quella che contiene `src` e `README.md`. Rinominala `VerbatiMD` e spostala in `C:\`.
3. **Installa MinerU 4.2.2** in quella cartella. Apri PowerShell dal menu Start, senza bisogno di farlo come amministratore, e scrivi queste due righe, una alla volta:

   ```powershell
   cd C:\VerbatiMD
   py -3.12 -m venv mineru\.venv
   ```

   Se PowerShell non riconosce `py`, installa Python da python.org e apri una finestra nuova.

   Se il tuo computer ha una scheda grafica NVIDIA, e lo dice Gestione dispositivi alla voce «Schede video», scrivi anche questa. Se non ce l'ha, saltala: la lettura sarà più lenta.

   ```powershell
   mineru\.venv\Scripts\python.exe -m pip install torch==2.12.1 torchvision==0.27.1 --index-url https://download.pytorch.org/whl/cu132
   ```

   Poi le altre, sempre una alla volta. Copia la prima per intero: `src\mineru-versioni.txt` porta le versioni dei pacchetti con cui VerbatiMD è provato, e senza di lui la lettura può fermarsi con un errore. Se l'hai già scritta senza, il rimedio sta nel [manuale](src/MANUALE.md), alla voce «La versione di MinerU».

   ```powershell
   mineru\.venv\Scripts\python.exe -m pip install -c src\mineru-versioni.txt "mineru[torch]==4.2.2"
   mkdir mineru\home
   copy src\mineru-config.yaml mineru\home\config.yaml
   $env:MINERU_HOME = "$PWD\mineru\home"
   mineru\.venv\Scripts\mineru-kit.exe models download --tier standard
   mineru\.venv\Scripts\mineru-kit.exe models verify --tier standard
   ```

   Si scaricano alcuni gigabyte, e può durare parecchio. Se pip avvisa che c'è una versione nuova di pip, ignoralo. L'ultima riga controlla i modelli: se ne manca uno lo dice, e basta ripetere quella con `models download`.

   Se chiudi la finestra prima di aver finito, in quella nuova ripeti `cd C:\VerbatiMD` e la riga che comincia con `$env:MINERU_HOME`, e poi riprendi da dove eri: vale solo per la finestra in cui la scrivi, e senza di lei i modelli finiscono in un'altra cartella, dove VerbatiMD non li cerca.
4. **Crea la cartella d'ingresso**, `_IN`, dove metterai i PDF. Va dentro la cartella di VerbatiMD, accanto a `src`, e la crea questa riga. Scrivila nella stessa finestra; se l'hai chiusa, aprine un'altra e ripeti `cd C:\VerbatiMD`:

   ```powershell
   mkdir _IN
   ```

5. **Controlla che VerbatiMD trovi tutto**:

   ```powershell
   mineru\.venv\Scripts\python.exe -I -B src\luoghi.py
   ```

   Le righe `ingresso`, `mineru_kit` e `mineru_home` devono dire «c'e'», e non «non c'e'». Se una non lo dice, non è riuscito il passo che la crea: il 4 per `ingresso`, il 3 per le altre due. Le altre righe possono dire «non c'e'»: quelle cartelle nascono quando servono.
6. **Prova l'installazione.** Bastano pochi secondi:

   ```powershell
   mineru\.venv\Scripts\python.exe -I -B src\prova_luoghi.py --solo luoghi
   ```

   L'ultima riga deve dire «PROVE SCELTE (luoghi): TUTTE PASSATE».
7. **Dai i permessi** a Claude Code, perché non ti chieda conferma a ogni passo. Valgono solo in questa cartella, per lanciare i programmi di VerbatiMD e scrivere la copia del testo che correggete insieme. Basta una volta:

   ```powershell
   mineru\.venv\Scripts\python.exe -I -B src\go.py permessi
   ```

## Il primo documento

1. Copia un PDF in `C:\VerbatiMD\_IN`. Per cominciare scegli un articolo breve.
2. Apri PowerShell e scrivi, una riga alla volta:

   ```powershell
   cd C:\VerbatiMD
   claude
   ```

   La finestra diventa una sessione di Claude Code.
3. Nella sessione scrivi `/VerbatiMD-go`.
4. Solo la prima volta, la sessione ti chiede quali modelli di Claude devono leggere le pagine. Se non hai una ragione per cambiare, accetta i due che propone: sono quelli con cui VerbatiMD è stato provato.
5. Lascia la finestra aperta e fai altro. Per un articolo, con una scheda grafica, ci vogliono pochi minuti. Quando il documento è pronto la sessione te lo scrive, e dice quante cose ti chiede. Con [Remote Control](https://code.claude.com/docs/en/remote-control) puoi seguirla e risponderle anche dal telefono.
6. Quando vuoi cominciare il controllo, diglielo. Ti arriva un messaggio alla volta, con il ritaglio del PDF e il testo. Puoi rispondere in tre modi:
   - **«sì»**, se il testo che ti mostra è giusto, con la correzione quando ne propone una;
   - **con parole tue**, se qualcosa non va: «manca il meno nell'esponente», «la seconda riga della tabella è spostata». La sessione corregge e te lo rimostra, subito o nel controllo dopo, e scrive solo al tuo «sì»;
   - **«salta»**, se vuoi pensarci: la domanda torna dopo.

   Se ci ripensi, dillo: l'ultima cosa approvata torna com'era. Puoi fermarti quando vuoi, perché ogni risposta è già salvata. Per riprendere, anche un altro giorno, apri di nuovo `claude` nella stessa cartella e scrivi `/VerbatiMD-go`: ti arrivano le sole domande rimaste.
7. Il risultato è in `C:\VerbatiMD\_OUT`, in una cartella con il nome del documento.

## Quando un documento è «verificato»

Un documento è **verificato** quando sono vere tre cose insieme: non ha più punti aperti; ogni paragrafo l'hanno riletto due lettori di modelli diversi, oppure ne hai approvato tu il testo; ogni correzione proposta ha avuto la tua risposta. Il certificato lo dice punto per punto.

Finché manca qualcosa, nella cartella c'è anche il file `NON-VERIFICATO.md`, che dice a che punto è il lavoro. Il testo si può leggere, ma può portare errori che nessuno ha ancora corretto.

## Che cosa può ancora sfuggire

«Verificato» non vuol dire perfetto. Questi sono i casi noti in cui un errore può restare senza che nessuno te lo dica:

- **Una figura in un'impaginazione mai vista.** Nell'ultima prova, su 189 pagine di documenti mai visti, con 91 figure, due difetti erano passati senza un avviso: un'immagine senza il suo nome, «Figure without caption», e una legenda che nel PDF è un'immagine, scambiata per un piè di pagina. Possono capitare ancora, e una rivista impaginata in un altro modo può portarne di nuovi. Alla fine scorri le figure accanto al PDF.
- **Un errore che non vede nessuno dei due lettori.** Su 90 errori messi apposta in tre articoli, almeno uno dei due ne ha visti 89; con gli errori veri può andare peggio.
- **L'ordine dentro una formula.** La verifica conta quali lettere, cifre e segni ci sono, e non in che ordine stanno: due cifre scambiate, o un meno passato da un esponente all'altro, li può vedere solo chi rilegge.
- **Un segno piccolo in un posto difficile**: una parentesi, un «<» o un «³» letto «₃» in una tabella quasi senza parole; un primo, una barra o una tilde persi dove la riga va a capo.
- **Un simbolo che il PDF porta con un codice che non dice qual è**, come a volte «°» o «×».
- **La punteggiatura** dentro le formule e nelle tabelle, e le virgolette, gli apostrofi e le lineette nel testo.
- **Un pezzo di testo fuori posto.** Se una didascalia è stampata su due colonne, o con un pannello per riga, un suo pezzo può finire in mezzo a una frase o lontano dalla figura. La fine di una frase può andare prima di una formula, o in coda a una nota. Una frase che comincia con «Table 3 shows…» può essere presa per una didascalia. Di solito un punto te lo dice, ma non sempre.

Altri difetti non nascondono errori, ma si notano o ti costano tempo:

- una frase a cavallo di due pagine, di una tabella o di una figura può restare divisa in due paragrafi vicini: le parole ci sono tutte, nell'ordine giusto;
- ti può arrivare una domanda su una cosa giusta, come il marchio della rivista, o tornare una domanda a cui avevi già risposto, se il testo intorno è cambiato: prima di dire «sì» guarda sempre il ritaglio;
- in un libro, se confermi un simbolo in una sezione mentre la verifica gira su un'altra, la conferma si può perdere, e la domanda torna: fai il controllo quando il lavoro automatico è finito;
- se due programmi lavorano insieme sullo stesso documento, uno si può fermare con una riga `ERRORE`: di' alla sessione di riprovare.

VerbatiMD lavora sui PDF che hanno il testo dentro. Di una scansione ti avvisa: la verifica non ha con che cosa confrontarla, e ogni paragrafo resta da guardare a mano.

## Che cosa esce dal tuo computer

La lettura del PDF avviene sul tuo computer. Con le impostazioni di partenza escono queste cose sole:

- verso **Claude**, i ritagli dei punti dubbi, le immagini di tutte le pagine e tutto il testo;
- verso **Crossref**, il DOI dell'articolo;
- verso **l'editore**, la richiesta del testo dell'articolo, quando esiste.

Il file PDF non esce, ma ciò che le sue pagine mostrano sì. Non usare VerbatiMD su un documento che non puoi mandare a Claude.

## Per saperne di più

[Il manuale](src/MANUALE.md) spiega il resto: come controllare i file scaricati e aggiornare, come tenere i documenti su un altro disco, come si lavora su un libro, come cambiare i modelli, che cosa correggono da sé le regole fisse, come si legge il certificato. Se qualcosa non torna, apri una [segnalazione su GitHub](https://github.com/MarcoInfulati/VerbatiMD/issues): dilla a parole, senza allegare un PDF che non puoi pubblicare.

## Licenza

VerbatiMD è distribuito con la licenza MIT: puoi usarlo, cambiarlo e ridistribuirlo, anche a pagamento, purché tu lasci con lui il testo inglese qui sotto. È dato com'è, senza garanzie.

> MIT License
>
> Copyright (c) 2026 Marco Infulati
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

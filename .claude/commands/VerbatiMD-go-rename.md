---
description: Come VerbatiMD-go, ma propone per ogni PDF il nome cognome-anno-titolo, o il nome d'arrivo ripulito dove i dati dell'articolo non si trovano; la persona conferma l'elenco dei nomi prima che il lavoro parta.
---

Lancia la coda di VerbatiMD con i nomi nuovi, in background, come dice `CLAUDE.md`:

    <Python di MinerU> -I -B src/go.py avanti --rinomina

Se ci sono PDF da rinominare, stampa l'elenco dei nomi e si ferma: mostralo alla persona com'è, e quando ha detto sì rilancia come dice la riga `SERVE nomi`. Un PDF che arriva dopo fa uscire un elenco nuovo, e la coda si ferma finché la persona non conferma anche quello. Poi fai ciò che stampa. I passi e il loro ordine stanno nel programma, non in questo comando: non lanciare gli altri programmi al suo posto.

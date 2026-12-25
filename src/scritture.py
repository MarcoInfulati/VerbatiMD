#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scritture.py - riscrivere un file che un altro processo tiene ancora in memoria, e leggerne uno che un altro sta sostituendo.

Perche' esiste. Su Windows chi controlla i file appena scritti, o li indicizza, li tiene in memoria per qualche millesimo di secondo, e intanto il
sistema rifiuta di riaprirli per riscriverli. Il rifiuto e' un OSError 22, «Invalid argument», lo stesso di un nome che non si puo' usare: chi lo
legge non sa che basta riprovare. Un programma che scrive piu' volte lo stesso file, come la verifica dopo ogni «sì», una volta ogni tanto si
fermerebbe a meta', e il lavoro resterebbe da rifare. Chi legge un file nell'istante in cui un altro programma lo sostituisce, come la coda e il «sì» della persona
sullo stesso documento, riceve un PermissionError, che sembra un permesso che manca.

Che cosa fa. Chi lo importa riscrive un file come prima, con open, con Path.write_text, con una libreria che salva un'immagine o copia un file: al rifiuto
si riprova per poco, con ATTESE. Riprova la scrittura sopra un file che c'e' gia'; il nome che non si puo' usare non e' di un file che
c'e', e il suo errore passa subito. E riprova la lettura di un file che il sistema nega: una cartella no. Il rifiuto che dura passa a chi chiama, com'e'. Fuori da Windows non cambia niente.

Perche' al posto di open, e non in ogni scrittura. I programmi scrivono in decine di posti, e le immagini le scrive una libreria: una scrittura
nuova che dimenticasse di riprovare non la vedrebbe nessuna prova, perche' il rifiuto viene di rado. Sta anche al posto di shutil.copy2, che su Windows, da
Python 3.12, fa copiare il file al sistema e non passa da open. Chi sostituisce, rinomina o toglie un file riceve
un errore diverso, e riprova con persona.riprova.

Non ha comandi. Lo importa persona.py, e con lui quasi ogni programma; chi scrive senza persona.py lo importa da se'. Le sue prove stanno in
prova_scritture.py, che guarda anche che nessun programma che scrive resti fuori.
"""
import builtins
import errno
import io
import os
import shutil
import sys
import time

# quanto si aspetta, in secondi, fra un tentativo e l'altro: quasi sempre basta il primo
ATTESE = (0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8)
LA_VERA, LA_COPIA = io.open, shutil.copy2


def passa_da_se(e: OSError, riscrive: bool, legge: bool, file) -> bool:
    """Se quel rifiuto viene da un altro processo, e dura un istante: chi riscrive un file tenuto in memoria, o ne legge uno che un altro sta sostituendo."""
    return e.errno == errno.EINVAL and riscrive and os.path.exists(file) or e.errno == errno.EACCES and legge and not os.path.isdir(file)


def con_pazienza(apri_il_file, riscrive: bool, file, legge: bool = False):
    """Cio' che apri_il_file rende, dopo aver riprovato se il sistema lo rifiuta per un istante."""
    for attesa in ATTESE:
        try:
            return apri_il_file()
        except OSError as e:
            if not passa_da_se(e, riscrive, legge, file):
                raise
        time.sleep(attesa)
    return apri_il_file()


def apri(file, mode="r", *argomenti, **altri):
    """open, che riprova quando il sistema rifiuta di riscrivere un file che c'e' gia', o di leggerne uno che un altro sta sostituendo."""
    return con_pazienza(lambda: LA_VERA(file, mode, *argomenti, **altri), "w" in str(mode), file, legge=not set(str(mode)) & set("wax+"))


def copia(src, dst, **altri):
    """shutil.copy2, che riprova allo stesso modo."""
    return con_pazienza(lambda: LA_COPIA(src, dst, **altri), True, os.path.join(dst, os.path.basename(src)) if os.path.isdir(dst) else dst)


if os.name == "nt":
    builtins.open = io.open = apri
    if sys.version_info >= (3, 12):   # prima shutil.copy2 passa da open, e riproverebbe due volte, una dentro l'altra
        shutil.copy2 = copia

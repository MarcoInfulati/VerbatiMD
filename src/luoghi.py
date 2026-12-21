#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""I luoghi: l'unico punto in cui i programmi sanno dove stanno le cose di una macchina.

Perche' esiste. VerbatiMD non dipende da una macchina (METODO X1): un percorso, la chiave di
un editore, il programma di MinerU e le sue impostazioni sono di chi usa, e nessun altro
programma li scrive dentro di se'. Chi usa li dichiara in uno di due modi, e il primo vince:

  1. una variabile d'ambiente per luogo, in maiuscolo come qui:
       VERBATIMD_RADICE        la cartella che contiene tutto il resto
       VERBATIMD_LAVORO        i documenti: i PDF, i .md, le letture, i registri
       VERBATIMD_INGRESSO      la porta: i PDF da convertire, che restano dove sono
       VERBATIMD_USCITA        la consegna: una cartella per documento, con il .md e il PDF
       VERBATIMD_COPIE         le copie di sicurezza: il banco le scrive prima di rigenerare,
                               go.py prima di applicare i giudici a un documento
       VERBATIMD_PROVE         le prove fisse: le copie ferme dei documenti, l'insieme degli
                               errori inseriti e gli esiti, che prove_fisse.py legge e scrive
       VERBATIMD_CHIAVE_ELSEVIER   il file con la chiave di Elsevier
       VERBATIMD_MINERU_KIT    il programma mineru-kit
       VERBATIMD_MINERU_HOME   la cartella di MinerU, con i modelli e la configurazione
  2. un file JSON con le stesse voci in minuscolo, senza il prefisso - radice, lavoro, ingresso,
     uscita, copie, prove, chiave_elsevier, mineru_kit, mineru_home, e nessun'altra -, da
     VERBATIMD_LUOGHI oppure, se quella manca e il file c'e', luoghi.json accanto a questo.

Per la sola cartella di MinerU c'e' un terzo modo, che viene dopo i primi due: MINERU_HOME, la
variabile che MinerU stesso legge. Vale se ne' VERBATIMD_MINERU_HOME ne' il file la dichiarano,
cosi' chi dichiara una cartella per VerbatiMD non se la vede cambiare da un'altra installazione.

Un luogo dichiarato e' un percorso assoluto, e cosi' il file che VERBATIMD_LUOGHI indica: uno
relativo cambierebbe secondo la cartella da cui il programma e' lanciato, e la stessa
dichiarazione darebbe luoghi diversi. Gli spazi in testa e in coda a un valore non contano, in
nessuno dei modi. Fermano il programma, con un messaggio che comincia con le parole
`LUOGHI - `, queste cose: un percorso relativo; nel file, una voce che non e' fra le nove, una
voce scritta due volte, un valore che non e' un testo o che e' vuoto; nell'ambiente, una
variabile che comincia per VERBATIMD_ e non e' fra quelle elencate qui. Cosi' chi ha sbagliato
a dichiarare non lavora senza saperlo nella cartella predefinita. Nel file una voce vuota
ferma, e per avere il predefinito la si toglie; una variabile d'ambiente vuota, o di soli
spazi, conta invece come assente, perche' e' il modo in cui un terminale la spegne.

Senza nessuna dichiarazione la radice e' la cartella sopra quella dei programmi, e gli altri
luoghi le stanno dentro con i nomi che il progetto usa: data, _IN, _OUT, _copie, _prove-fisse,
chiavi/elsevier.txt, mineru/home. mineru-kit si cerca accanto al Python che sta girando, dove sta in un ambiente
virtuale, e poi nella cartella dei comandi di quel Python; non nel PATH, dove potrebbe essere
quello di un altro ambiente: chi lo tiene altrove lo dichiara.

CONTROLLO non si dichiara: e' la cartella _controllo dentro i documenti, dove i programmi
scrivono i loro rapporti.

Uso:  from luoghi import LAVORO, INGRESSO, USCITA, COPIE, CONTROLLO, CHIAVE_ELSEVIER, MINERU_KIT,
      AMBIENTE_MINERU
      (ci sono anche RADICE, PROVE, MINERU_HOME e ORIGINE, che dice chi ha dichiarato ogni luogo)
      python luoghi.py        stampa i luoghi in vigore e da dove vengono
"""
import json
import os
import sys
import sysconfig
from pathlib import Path

QUI = Path(__file__).resolve().parent
PREFISSO = "VERBATIMD_"
VOCI_AMMESSE = ("radice", "lavoro", "ingresso", "uscita", "copie", "prove", "chiave_elsevier",
                "mineru_kit", "mineru_home")
VARIABILI_AMMESSE = {PREFISSO + v.upper() for v in VOCI_AMMESSE} | {PREFISSO + "LUOGHI"}


def _ferma(messaggio):
    raise SystemExit("LUOGHI - " + messaggio)


def _senza_doppie(coppie):
    """Un oggetto JSON con una voce scritta due volte: json terrebbe l'ultima, in silenzio."""
    viste = set()
    for k, _ in coppie:
        if k in viste:
            raise ValueError(f"la voce {k} e' scritta due volte")
        viste.add(k)
    return dict(coppie)


def _variabili_ignote():
    """Una variabile con il prefisso che non e' un luogo: di solito un errore di battitura."""
    # il nome si confronta com'e' scritto: dove l'ambiente distingue le maiuscole, una variabile
    # in minuscolo non verrebbe letta, e deve fermare come ogni altra che non e' un luogo
    ignote = sorted(k for k in os.environ if k.upper().startswith(PREFISSO)
                    and k not in VARIABILI_AMMESSE)
    if ignote:
        _ferma(f"nell'ambiente ci sono variabili che non sono luoghi: {', '.join(ignote)}. "
               f"Le variabili sono: {', '.join(sorted(VARIABILI_AMMESSE))}")


def _file_dei_luoghi():
    """Il file JSON dei luoghi: quello che VERBATIMD_LUOGHI indica, o luoghi.json accanto."""
    indicato = (os.environ.get(PREFISSO + "LUOGHI") or "").strip()
    f = Path(indicato) if indicato else QUI / "luoghi.json"
    if indicato and not f.is_absolute():
        _ferma(f"VERBATIMD_LUOGHI indica un percorso relativo: {indicato}. "
               "Il file dei luoghi si indica con il percorso intero")
    if not f.exists():
        if indicato:
            _ferma(f"il file che VERBATIMD_LUOGHI indica non esiste: {f}")
        return {}, None
    if not f.is_file():
        _ferma(f"{f} non e' un file")
    try:
        voci = json.loads(f.read_text(encoding="utf-8-sig"), object_pairs_hook=_senza_doppie)
    except (OSError, ValueError) as e:
        _ferma(f"{f} non e' un JSON leggibile: {e}")
    if not isinstance(voci, dict):
        _ferma(f"{f} deve contenere un oggetto con le voci dei luoghi")
    ignote = sorted(k for k in voci if k not in VOCI_AMMESSE)
    if ignote:
        _ferma(f"{f} porta voci che non sono luoghi: {', '.join(ignote)}. "
               f"Le voci sono: {', '.join(VOCI_AMMESSE)}")
    for k, v in voci.items():
        if not isinstance(v, str):
            _ferma(f"{f}: la voce {k} deve essere un percorso scritto come testo")
        if not v.strip():
            _ferma(f"{f}: la voce {k} e' vuota. Per avere il luogo predefinito la voce si toglie")
    return {k: v.strip() for k, v in voci.items()}, f


_variabili_ignote()
_VOCI, _FILE = _file_dei_luoghi()
ORIGINE = {}


def _assoluto(nome, valore, origine):
    p = Path(valore)
    if not p.is_absolute():
        _ferma(f"{nome}, dichiarato da {origine}, e' un percorso relativo: {valore}. "
               "Un luogo si dichiara con il percorso intero")
    return p


def _da_variabile(nome, variabile):
    v = (os.environ.get(variabile) or "").strip()
    if not v:
        return None
    ORIGINE[nome] = "variabile " + variabile
    return _assoluto(nome, v, ORIGINE[nome])


def _luogo(nome, predefinito, altra_variabile=None):
    """Il valore di un luogo: la sua variabile, poi il file, poi un'altra variabile se il luogo
    ne ha una, poi il predefinito."""
    p = _da_variabile(nome, PREFISSO + nome.upper())
    if p:
        return p
    v = _VOCI.get(nome)
    if v:
        ORIGINE[nome] = "file " + str(_FILE)
        return _assoluto(nome, v, ORIGINE[nome])
    if altra_variabile:
        p = _da_variabile(nome, altra_variabile)
        if p:
            return p
    ORIGINE[nome] = "predefinito"
    return Path(predefinito)


def _mineru_kit_predefinito():
    """Dove sta mineru-kit se nessuno lo dichiara: accanto al Python, o fra i suoi comandi."""
    nome = "mineru-kit.exe" if os.name == "nt" else "mineru-kit"
    accanto = Path(sys.executable).parent / nome
    if accanto.exists():
        return accanto
    comandi = sysconfig.get_path("scripts")
    if comandi and (Path(comandi) / nome).exists():
        return Path(comandi) / nome
    return accanto


RADICE = _luogo("radice", QUI.parent)
LAVORO = _luogo("lavoro", RADICE / "data")
CONTROLLO = LAVORO / "_controllo"
# La porta e la consegna: in INGRESSO il PDF resta dov'e' e nella cartella del documento ne entra una
# copia, in USCITA esce il lavoro finito, una cartella per documento. Che la porta stia fuori dalla
# cartella dei documenti lo verifica chi la usa, go.py, che non prende niente da una porta che le sta
# dentro o che la contiene: qui i luoghi si dichiarano, e non si giudicano l'uno contro l'altro.
INGRESSO = _luogo("ingresso", RADICE / "_IN")
USCITA = _luogo("uscita", RADICE / "_OUT")
COPIE = _luogo("copie", RADICE / "_copie")
# Le prove fisse: le tiene chi usa, fuori dalla storia, perche' portano il testo dei suoi documenti
PROVE = _luogo("prove", RADICE / "_prove-fisse")
CHIAVE_ELSEVIER = _luogo("chiave_elsevier", RADICE / "chiavi" / "elsevier.txt")
MINERU_KIT = _luogo("mineru_kit", _mineru_kit_predefinito())
MINERU_HOME = _luogo("mineru_home", RADICE / "mineru" / "home", altra_variabile="MINERU_HOME")

# Le impostazioni con cui MinerU va lanciato, in un punto solo: la sua cartella, la telemetria
# spenta, nessun prelievo da Hugging Face, e l'uscita in UTF-8. Le passano i tre programmi
# che lo lanciano: pdf2md.py, lettura_c.py e notte.py.
AMBIENTE_MINERU = {"MINERU_HOME": str(MINERU_HOME), "MINERU_TELEMETRY_DISABLED": "1",
                   "HF_HUB_OFFLINE": "1", "PYTHONIOENCODING": "utf-8"}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for nome, valore in (("radice", RADICE), ("lavoro", LAVORO), ("ingresso", INGRESSO),
                         ("uscita", USCITA), ("copie", COPIE), ("prove", PROVE),
                         ("chiave_elsevier", CHIAVE_ELSEVIER), ("mineru_kit", MINERU_KIT),
                         ("mineru_home", MINERU_HOME)):
        c_e = "c'e'" if Path(valore).exists() else "non c'e'"
        print(f"{nome:16} {valore}   ({ORIGINE[nome]}; {c_e})")
    print(f"{'controllo':16} {CONTROLLO}   (dentro lavoro)")
    print("ambiente di MinerU: " + " ".join(f"{k}={v}" for k, v in sorted(AMBIENTE_MINERU.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())

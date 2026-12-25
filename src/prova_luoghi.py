#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di luoghi.py: che cosa vince fra i modi di dichiarare, e che cosa ferma.

Perche' esiste. luoghi.py decide dove ogni programma legge e scrive, e gira all'import: un suo
errore non da' un risultato sbagliato in un punto, sposta tutto il lavoro in un'altra cartella.
Ogni prova copia luoghi.py in una cartella temporanea, gli da' un ambiente e un file dei luoghi,
lo lancia, e confronta il codice d'uscita e un pezzo dell'uscita con l'atteso. Quando l'atteso e' una
fermata, l'uscita deve anche cominciare con «LUOGHI - », la forma che luoghi.py promette a chi legge.

Che cosa non prova: che mineru-kit si trovi accanto al Python o fra i suoi comandi quando c'e',
perche' vorrebbe un Python con MinerU installato, ne' che non lo si cerchi nel PATH; prova che,
dichiarato, vale la dichiarazione, e che senza dichiarazione il predefinito sta dentro
l'installazione del Python che gira.

In coda lancia le prove degli altri programmi, src/prova_*.py, ognuna nel suo processo: cosi' chi lancia
questo file - una persona o un'azione automatica - fa girare tutte le prove dei programmi con un comando
solo. Le lancia con -B, perche' la prova dell'installazione non scrive accanto ai programmi. Ne tiene in corso
alcune insieme, le piu' lunghe per prime, e di ognuna che finisce scrive una riga con quante ne mancano: in fila
durano piu' di dieci minuti, e un terminale che tace a lungo a chi installa sembra fermo. Di una prova che cade
scrive anche tutto cio' che ha detto; di una che passa la sola ultima riga.

Una prova di questo file che cade lo dice con una riga «FALLITA», come le prove degli altri programmi.
L'ultima riga dice l'esito di tutto, ed e' quella che il README fa leggere a chi installa:
«PROVE DELL'INSTALLAZIONE: TUTTE PASSATE», oppure «PROVE DELL'INSTALLAZIONE: NON PASSATE» con che cosa e'
caduto.

Con --solo lancia le sole prove nominate - «luoghi» per quelle di questo file, e per le altre il nome del
programma o del suo file di prova: «pdf2md», «prova_pdf2md», «prova_pdf2md.py» -: e' il giro di chi ha cambiato
alcuni programmi e prova quelli. L'ultima riga dice allora «PROVE SCELTE», con i nomi, e non «PROVE
DELL'INSTALLAZIONE»: un giro di alcune prove non dice che l'installazione va. Un nome che non e' una prova, la
prova con gli errori inseriti, che il richiamo non lancia, e una riga di comando che non si capisce fermano il giro
prima di lanciare niente, con 2 e una riga «PROVE - » che dice perche'.

Uso:  python -I -B prova_luoghi.py                      esce con 1 se una prova non passa, sua o di un altro programma
      python -I -B prova_luoghi.py --solo <nome> ...    le sole prove nominate
"""
import io
import json
import locale
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tokenize
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

QUI = Path(__file__).resolve().parent
ESITI = []
# quante prove insieme: la meta' dei processori, perche' chi installa sta usando il computer, e otto al piu'
INSIEME = max(2, min(8, (os.cpu_count() or 2) // 2))
# una prova bloccata non deve bloccare il giro. Il tetto e' largo: insieme alle altre, su un computer lento, la piu' lunga ne usa una buona parte
TETTO = 1800
# ogni quanti secondi il giro dice che cosa sta facendo, se intanto non finisce niente
OGNI = 30
# prova_errori.py non e' la prova di un programma: e' la prova con gli errori inseriti (METODO X3), che vuole i PDF
# del corpus e MinerU, e gira sulla postazione di chi usa
ESCLUSE = {Path(__file__).name, "prova_errori.py"}
ALTRE = sorted(p for p in QUI.glob("prova_*.py") if p.name not in ESCLUSE)


# i nomi con cui --solo indica le prove di questo file
QUESTE = ("luoghi", "luoghi.py", "prova_luoghi", "prova_luoghi.py")


def file_di_prova(nome: str) -> str:
    """Il file di prova che un nome dato a --solo indica: questo file per i nomi di QUESTE, altrimenti il nome con
    «prova_» in testa, se non l'ha, e «.py» in coda, se non l'ha. Che il file ci sia lo guarda chi chiama."""
    if nome in QUESTE:
        return Path(__file__).name
    nome = nome if nome.startswith("prova_") else "prova_" + nome
    return nome if nome.endswith(".py") else nome + ".py"


def nome_scelto(p: Path) -> str:
    """Il nome di una prova nell'ultima riga di un giro --solo: quello del programma, senza «prova_», quando quel
    nome, ridato a --solo, indica lo stesso file; altrimenti il nome intero del file senza «.py» - la prova di una
    prova, prova_prova_x.py, accorciata sarebbe «prova_x», che e' un altro file."""
    return p.stem[6:] if file_di_prova(p.stem[6:]) == p.name else p.stem


def scelte(argomenti: list[str]) -> tuple[bool, list[Path]] | None:
    """Che cosa gira: (le prove dei luoghi?, le prove degli altri programmi). Senza argomenti tutto; con --solo le
    sole nominate, nell'ordine di sempre; None se la riga di comando non si capisce, dopo averlo detto."""
    if not argomenti:
        return True, ALTRE
    if argomenti[0] != "--solo" or len(argomenti) < 2:
        print("PROVE - uso: prova_luoghi.py [--solo <nome> ...]; un nome e' «luoghi», un programma («pdf2md») o il "
              "suo file di prova («prova_pdf2md.py»)")
        return None
    file_di = {p.name: p for p in ALTRE}
    volute, ignote, fuori = set(), [], []
    for a in argomenti[1:]:
        nome = file_di_prova(a)
        if nome == Path(__file__).name or nome in file_di:
            volute.add(nome)
        elif nome in ESCLUSE:
            fuori.append(a)
        else:
            ignote.append(a)
    if fuori:
        # c'e', ma non e' la prova di un programma: dirla inesistente sarebbe falso per chi la vede nella cartella
        print("PROVE - il richiamo non lancia " + ", ".join(fuori) + ": e' la prova con gli errori inseriti, che vuole "
              "i PDF del corpus e MinerU e si lancia da sola. Niente lanciato")
    if ignote:
        print("PROVE - non sono prove di questa cartella: " + ", ".join(ignote) + ". Niente lanciato")
    if fuori or ignote:
        return None
    return Path(__file__).name in volute, [p for p in ALTRE if p.name in volute]


SCELTA = scelte(sys.argv[1:])
if SCELTA is None:
    sys.exit(2)
I_LUOGHI, DA_LANCIARE = SCELTA
SOLO = bool(sys.argv[1:])


def lancia(cartella, ambiente, da=None):
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("VERBATIMD_") and k.upper() != "MINERU_HOME"}
    env.update(ambiente)
    env["PYTHONIOENCODING"] = "utf-8"
    r = subprocess.run([sys.executable, "-I", "-B", str(cartella / "src" / "luoghi.py")],
                       capture_output=True, env=env, cwd=str(da or cartella))
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def prova(nome, atteso, pezzo, voci=None, ambiente=None, testo=None, da=None, prepara=None):
    if not I_LUOGHI:
        return
    with tempfile.TemporaryDirectory() as t:
        t = Path(t).resolve()
        (t / "src").mkdir()
        shutil.copy(QUI / "luoghi.py", t / "src" / "luoghi.py")
        if voci is not None:
            (t / "src" / "luoghi.json").write_text(json.dumps(voci), encoding="utf-8")
        if testo is not None:
            (t / "src" / "luoghi.json").write_text(testo, encoding="utf-8")
        amb = {k: v.replace("<T>", str(t)) for k, v in (ambiente or {}).items()}
        if prepara:
            prepara(t)
        codice, uscita = lancia(t, amb, da=(t / da) if da else None)
        # un pezzo e' un testo da trovare nell'uscita, oppure un'espressione regolare quando conta la riga
        # in cui sta: «(predefinito;» compare anche nella riga della radice
        if isinstance(pezzo, str):
            pezzo = pezzo.replace("<T>", str(t))
        ok = codice == atteso and (bool(pezzo.search(uscita)) if isinstance(pezzo, re.Pattern) else pezzo in uscita)
        # una fermata comincia con il prefisso che il cappello di luoghi.py promette
        in_testa = atteso == 0 or uscita.startswith("LUOGHI - ")
        ok = ok and in_testa
        ESITI.append(ok)
        print(("ok      " if ok else "FALLITA ") + nome + f"  [atteso {atteso}, ottenuto {codice}]")
        if not ok:
            print("      cercavo: " + (pezzo.pattern if isinstance(pezzo, re.Pattern) else pezzo)
                  + ("" if in_testa else ", e in testa all'uscita: LUOGHI - "))
            print("      uscita:  " + uscita.strip().replace("\n", "\n               "))


def due_cartelle(t):
    (t / "a").mkdir()
    (t / "altro").mkdir()
    (t / "altro" / "l.json").write_text(json.dumps({"lavoro": str(t / "x")}), encoding="utf-8")


A = "C:\\dati" if os.name == "nt" else "/dati"

prova("nessuna dichiarazione: la radice e' la cartella sopra, i documenti in data", 0,
      "<T>" + os.sep + "data   (predefinito")
prova("la radice dichiarata nel file sposta gli altri luoghi", 0, A + os.sep + "data   (predefinito",
      voci={"radice": A})
prova("un luogo dichiarato nel file", 0, "lavoro           " + A + "   (file ", voci={"lavoro": A})
prova("la variabile vince sul file", 0, "(variabile VERBATIMD_LAVORO",
      voci={"lavoro": A}, ambiente={"VERBATIMD_LAVORO": "<T>"})
prova("controllo sta dentro i documenti", 0, A + os.sep + "_controllo   (dentro lavoro)", voci={"lavoro": A})
prova("la porta, senza dichiarazione, sta sotto la radice", 0,
      "ingresso         " + A + os.sep + "_IN   (predefinito", voci={"radice": A})
prova("la consegna, senza dichiarazione, sta sotto la radice", 0,
      "uscita           " + A + os.sep + "_OUT   (predefinito", voci={"radice": A})
prova("la porta dichiarata nel file", 0, "ingresso         " + A + "   (file ", voci={"ingresso": A})
prova("la consegna dichiarata da una variabile", 0, "(variabile VERBATIMD_USCITA",
      ambiente={"VERBATIMD_USCITA": "<T>"})
prova("le prove fisse, senza dichiarazione, stanno sotto la radice", 0,
      "prove            " + A + os.sep + "_prove-fisse   (predefinito", voci={"radice": A})
prova("le prove fisse dichiarate nel file", 0, "prove            " + A + "   (file ", voci={"prove": A})
prova("le prove fisse dichiarate da una variabile, che vince sul file", 0,
      "prove            <T>   (variabile VERBATIMD_PROVE", voci={"prove": A}, ambiente={"VERBATIMD_PROVE": "<T>"})
prova("le prove fisse dichiarate con un percorso relativo -> ferma", 1, "e' un percorso relativo: prove",
      voci={"prove": "prove"})
prova("lavoro dichiarato non sposta la porta ne' la consegna, che stanno sotto la radice", 0,
      "ingresso         <T>" + os.sep + "_IN   (predefinito", ambiente={"VERBATIMD_LAVORO": A})
prova("VERBATIMD_MINERU_HOME vale, e vince su MINERU_HOME", 0, "(variabile VERBATIMD_MINERU_HOME",
      ambiente={"VERBATIMD_MINERU_HOME": "<T>", "MINERU_HOME": A})
prova("MINERU_HOME da sola vale", 0, "(variabile MINERU_HOME", ambiente={"MINERU_HOME": "<T>"})
prova("una variabile vuota conta come assente", 0, "(file ", voci={"lavoro": A}, ambiente={"VERBATIMD_LAVORO": ""})
prova("una variabile di soli spazi conta come assente", 0, "(file ", voci={"lavoro": A},
      ambiente={"VERBATIMD_LAVORO": "   "})
prova("percorso relativo nel file -> ferma", 1, "e' un percorso relativo: documenti", voci={"lavoro": "documenti"})
prova("percorso relativo in una variabile -> ferma", 1, "dichiarato da variabile VERBATIMD_COPIE",
      ambiente={"VERBATIMD_COPIE": "copie"})
prova("VERBATIMD_LUOGHI relativo -> ferma", 1, "VERBATIMD_LUOGHI indica un percorso relativo",
      ambiente={"VERBATIMD_LUOGHI": "altro/l.json"}, prepara=due_cartelle, da="a")
prova("VERBATIMD_LUOGHI assoluto si legge, da qualunque cartella", 0, "(file <T>" + os.sep + "altro" + os.sep + "l.json",
      ambiente={"VERBATIMD_LUOGHI": "<T>" + os.sep + "altro" + os.sep + "l.json"}, prepara=due_cartelle, da="a")
prova("VERBATIMD_LUOGHI su un file che non c'e' -> ferma", 1, "non esiste",
      ambiente={"VERBATIMD_LUOGHI": "<T>" + os.sep + "manca.json"})
prova("VERBATIMD_LUOGHI su una cartella -> ferma", 1, "non e' un file",
      ambiente={"VERBATIMD_LUOGHI": "<T>" + os.sep + "altro"}, prepara=due_cartelle)
prova("voce ignota nel file -> ferma e la nomina", 1, "voci che non sono luoghi: Lavoro, lavori",
      voci={"Lavoro": A, "lavori": A})
prova("variabile ignota con il prefisso -> ferma e la nomina", 1, "variabili che non sono luoghi: VERBATIMD_LAVORI",
      ambiente={"VERBATIMD_LAVORI": A})
prova("valore che non e' un testo -> ferma", 1, "deve essere un percorso scritto come testo", voci={"lavoro": 5})
prova("voce vuota nel file -> ferma", 1, "la voce lavoro e' vuota", voci={"lavoro": ""})
prova("voce scritta due volte, vuota e poi piena -> ferma", 1, "la voce lavoro e' scritta due volte",
      testo='{"lavoro": "", "lavoro": "' + A.replace("\\", "\\\\") + '"}')
prova("il file non e' un oggetto -> ferma", 1, "deve contenere un oggetto", testo="[1, 2]")
prova("il file ha i marcatori di un conflitto -> ferma", 1, "non e' un JSON leggibile",
      testo='<<<<<<< HEAD\n{"lavoro": "x"}\n=======\n')

def accanto(t):
    due_cartelle(t)
    (t / "src" / "luoghi.json").write_text(json.dumps({"lavoro": str(t / "accanto")}), encoding="utf-8")


prova("VERBATIMD_RADICE come variabile sposta gli altri luoghi", 0, A + os.sep + "data   (predefinito",
      ambiente={"VERBATIMD_RADICE": A})
prova("la chiave di Elsevier predefinita sta in chiavi, dentro la radice", 0,
      "chiave_elsevier  " + A + os.sep + "chiavi" + os.sep + "elsevier.txt   (predefinito", voci={"radice": A})
prova("la chiave di Elsevier dichiarata", 0, "chiave_elsevier  " + A + "   (variabile VERBATIMD_CHIAVE_ELSEVIER",
      ambiente={"VERBATIMD_CHIAVE_ELSEVIER": A})
prova("VERBATIMD_LUOGHI vince sul luoghi.json accanto", 0, "lavoro           <T>" + os.sep + "x   (file <T>" + os.sep + "altro",
      ambiente={"VERBATIMD_LUOGHI": "<T>" + os.sep + "altro" + os.sep + "l.json"}, prepara=accanto)
prova("gli spazi in coda a una voce del file non contano", 0, "lavoro           " + A + "   (file ",
      voci={"lavoro": A + "  "})
prova("gli spazi in testa a una voce del file non contano", 0, "lavoro           " + A + "   (file ",
      voci={"lavoro": "  " + A})
prova("gli spazi intorno a una variabile non contano", 0, "lavoro           " + A + "   (variabile ",
      ambiente={"VERBATIMD_LAVORO": " " + A + " "})
prova("mineru_home: il file vince su MINERU_HOME", 0, "mineru_home      " + A + "   (file ",
      voci={"mineru_home": A}, ambiente={"MINERU_HOME": "<T>"})
prova("mineru_home: VERBATIMD_MINERU_HOME vince sul file", 0, "(variabile VERBATIMD_MINERU_HOME",
      voci={"mineru_home": A}, ambiente={"VERBATIMD_MINERU_HOME": "<T>"})
prova("MINERU_HOME relativa nell'ambiente -> ferma", 1, "dichiarato da variabile MINERU_HOME, e' un percorso relativo",
      ambiente={"MINERU_HOME": "rel"})
prova("mineru-kit dichiarato", 0, "mineru_kit       " + A + "   (variabile VERBATIMD_MINERU_KIT",
      ambiente={"VERBATIMD_MINERU_KIT": A})
# dove sta il predefinito dipende dalla macchina - accanto al Python, o fra i suoi comandi se
# MinerU e' installato li' -: la prova conta che sia un mineru-kit dentro l'installazione del
# Python che gira, e che nessuno l'abbia dichiarato: tutte e due le cose sulla riga di mineru_kit
prova("mineru-kit non dichiarato: il predefinito sta nell'installazione del Python che gira, e lo dice predefinito", 0,
      re.compile(r"^mineru_kit +" + re.escape(str(Path(sys.executable).parent)) + r"\S* +\(predefinito; ", re.M))
prova("mineru-kit non dichiarato: lo dice predefinito anche con un altro luogo dichiarato", 0,
      re.compile(r"^mineru_kit .*\(predefinito; ", re.M), ambiente={"VERBATIMD_LAVORO": "<T>"})
prova("mineru-kit dichiarato sulla cartella del Python: lo dice la variabile, non predefinito", 0,
      re.compile(r"^mineru_kit .*\(variabile VERBATIMD_MINERU_KIT", re.M),
      ambiente={"VERBATIMD_MINERU_KIT": str(Path(sys.executable).parent / "mineru-kit")})
prova("l'ambiente di MinerU porta la cartella dichiarata e le tre impostazioni", 0,
      "ambiente di MinerU: HF_HUB_OFFLINE=1 MINERU_HOME=" + A + " MINERU_TELEMETRY_DISABLED=1 PYTHONIOENCODING=utf-8",
      voci={"mineru_home": A})



def rifiutate_da_un_python_vecchio(sorgente: bytes) -> list[int]:
    """Le righe di un programma con una f-string che Python prima della 3.12 rifiuta: fra le graffe una barra rovescia, un commento, o le virgolette che la aprono; o un a capo, in una di una
    riga sola. Un programma che ne ha una non parte, e con lui chi lo importa; e il Python di MinerU puo' essere piu' vecchio di quello che lancia questa prova."""
    if sys.version_info < (3, 12):   # lui le rifiuta da se'
        try:
            compile(sorgente, "programma", "exec")
        except SyntaxError as e:
            return [e.lineno or 0]
        return []
    out, aperte = [], []   # di ogni f-string aperta le virgolette, e quante graffe
    for x in tokenize.tokenize(io.BytesIO(sorgente).readline):
        nome = tokenize.tok_name[x.type]
        if nome == "FSTRING_START":
            segno = x.string.lstrip("rRfFbB")
            out += [x.start[0]] if any(graffe and di_fuori in segno for di_fuori, graffe in aperte) else []
            aperte.append([segno, 0])
        elif nome == "FSTRING_END":
            aperte.pop()
        elif aperte and x.string in ("{", "}") and nome == "OP":
            aperte[-1][1] += 1 if x.string == "{" else -1
        else:   # di ogni f-string che gli sta intorno questo e' fra le graffe, anche se sta in un'altra dentro di lei; il testo di una f-string e' fra le graffe delle sole di fuori
            intorno = [di_fuori for di_fuori, graffe in (aperte[:-1] if nome == "FSTRING_MIDDLE" else aperte) if graffe]
            if intorno and ("\\" in x.string or nome == "COMMENT" or any(di_fuori in x.string or len(di_fuori) == 1 and nome in ("NL", "NEWLINE") for di_fuori in intorno)):
                out.append(x.start[0])
    return out


if I_LUOGHI:
    male = {f.name: x for f in sorted(QUI.glob("*.py")) if (x := rifiutate_da_un_python_vecchio(f.read_bytes()))}
    ne_vede = [bool(rifiutate_da_un_python_vecchio(x.encode())) for x in (
        "x = f\"{'\\n'.join(y)}\"\n", "x = f\"{', '.join(f'{a}\\n' for a in y)}\"\n", "x = f\"{f'{b[\"c\"]}'}\"\n", 'x = f"""{ """a""" }"""\n', "x = f\"{a} {b['c']!r:>{n}}\\n\"\n", "x = f\"\"\"{f'{a}' + \"b\"}\"\"\"\n")] == [True] * 4 + [False] * 2
    ESITI.append(not male and ne_vede)
    print(("ok      " if ESITI[-1] else "FALLITA ") + "nessun programma ha una f-string che Python prima della 3.12 rifiuta" + ("" if ESITI[-1] else f"\n      {male or 'la prova non le riconosce'}"), flush=True)
    print(f"PROVE DEI LUOGHI: {sum(ESITI)} su {len(ESITI)} passate", flush=True)

def in_testo(b: bytes) -> str:
    """Cio' che una prova ha scritto: in UTF-8, o nella codifica della macchina se la prova non ne dichiara una."""
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode(locale.getpreferredencoding(False), "replace")


def lancia_la_prova(p: Path) -> tuple[str, str, float]:
    """Il nome con cui la prova che cade si dice, niente se passa; cio' che ha scritto; e quanto e' durata."""
    da = time.monotonic()
    # in un file, e non in un tubo: un tubo lo tiene aperto anche un processo che la prova ha lanciato, e oltre il tetto il giro aspetterebbe la sua fine
    with tempfile.TemporaryFile() as uscita:
        try:
            caduta = "" if subprocess.run([sys.executable, "-I", "-B", str(p)], stdout=uscita, stderr=subprocess.STDOUT, timeout=TETTO).returncode == 0 else p.name
        except subprocess.TimeoutExpired:
            caduta = f"{p.name} (oltre {TETTO} secondi)"
        uscita.seek(0)
        scritto = uscita.read()
    return caduta, in_testo(scritto).rstrip(), time.monotonic() - da


def durata(secondi: float) -> str:
    return f"{secondi:.0f} s" if secondi < 90 else f"{secondi / 60:.0f} min"


# le prove degli altri programmi, ognuna nel suo processo, perche' un errore di una non fermi le altre
esito_di = {}
if DA_LANCIARE:
    # come gli altri programmi: cio' che una prova ha scritto si rilegge com'era anche se l'uscita va in un file
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(f"Prove degli altri programmi: {len(DA_LANCIARE)} file, fino a {INSIEME} insieme. Dura qualche minuto: ogni riga e' una prova finita, "
          "e l'ultima riga di tutte dice l'esito.", flush=True)
    with ThreadPoolExecutor(INSIEME) as gruppo:
        # il file piu' lungo e', di solito, la prova che dura di piu': per ultima terrebbe il giro ad aspettare lei sola
        in_corso = {gruppo.submit(lancia_la_prova, p): p for p in sorted(DA_LANCIARE, key=lambda p: (-p.stat().st_size, p.name))}
        inizio = time.monotonic()
        while in_corso:
            finite, _ = wait(in_corso, timeout=OGNI, return_when=FIRST_COMPLETED)
            if not finite:
                ora = [nome_scelto(p) for f, p in in_corso.items() if f.running()]
                print(f"  ... {durata(time.monotonic() - inizio)}: finite {len(esito_di)} di {len(DA_LANCIARE)}, in corso {', '.join(ora)}", flush=True)
            for f in finite:
                p = in_corso.pop(f)
                esito_di[p], scritto, secondi = f.result()
                detto = scritto.splitlines()[-1].strip() if scritto else ""
                print(f"  {len(esito_di)} di {len(DA_LANCIARE)} - {nome_scelto(p)}, {durata(secondi)}: "
                      + (f"CADUTA\n{scritto}" if esito_di[p] else detto or "passata"), flush=True)
cadute = [esito_di[p] for p in DA_LANCIARE if esito_di[p]]
if DA_LANCIARE or not SOLO:
    print(f"PROVE DEGLI ALTRI PROGRAMMI: {len(DA_LANCIARE) - len(cadute)} file su {len(DA_LANCIARE)} passati"
          + (f"; non passati: {', '.join(cadute)}" if cadute else "")
          + ("; nessun file prova_*.py: il richiamo non ne trova" if not ALTRE else ""))
# l'ultima riga dice l'esito di tutto cio' che e' girato, perche' chi installa legge quella e non il codice d'uscita
passate = all(ESITI) and (ALTRE or SOLO) and not cadute
motivi = ([f"dei luoghi {len(ESITI) - sum(ESITI)} su {len(ESITI)} cadute"] if not all(ESITI) else []) \
    + ([f"degli altri programmi non passati: {', '.join(cadute)}"] if cadute else []) \
    + (["nessun file prova_*.py"] if not ALTRE and not SOLO else [])
# un giro di alcune prove non e' la prova dell'installazione, e la sua ultima riga non la nomina
titolo = ("PROVE SCELTE (" + ", ".join((["luoghi"] if I_LUOGHI else []) + [nome_scelto(p) for p in DA_LANCIARE]) + "): "
          if SOLO else "PROVE DELL'INSTALLAZIONE: ")
print(titolo + ("TUTTE PASSATE" if passate else "NON PASSATE - " + "; ".join(motivi)), flush=True)
sys.exit(0 if passate else 1)

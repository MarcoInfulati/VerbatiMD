#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove del richiamo di prova_luoghi.py: le prove degli altri programmi, che l'azione sul remoto lancia tutte.

Perche' esiste. Il richiamo decide l'esito che l'azione sul remoto mostra per tutti i programmi di src/: se si rompe,
il remoto resta verde sopra una prova che cade. La prova copia luoghi.py e prova_luoghi.py in una cartella
temporanea, con prove finte accanto: una che cade, una che passa, e prova_errori.py, che il richiamo non lancia
perche' non e' la prova di un programma. Guarda l'uscita, la riga che il richiamo scrive e l'ultima riga, che e'
quella che il README fa leggere a chi installa; con un luoghi.py rotto guarda che le prove dei luoghi cadute
lo dicano con «FALLITA» e che l'ultima riga dica NON PASSATE anche se le prove degli altri programmi passano.
Con prove finte che si aspettano a vicenda guarda che girino insieme, e che il giro dica a che punto e'.
Con --solo guarda che girino le sole prove nominate, che l'ultima riga dica «PROVE SCELTE» con nomi che, ridati a
--solo, lanciano le stesse prove, e che una riga di comando che non si capisce fermi il giro con la sua ragione.

Uso:  python -I prova_prova_luoghi.py        esce con 1 se una prova non passa
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []
A = chr(10)


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio[-600:])


def richiamo(finte: dict[str, str], luoghi: str | None = None, argomenti: tuple = (), al_posto: tuple[str, str] | None = None):
    """Copia luoghi.py e prova_luoghi.py in una cartella temporanea con le prove finte, e lancia il richiamo.
    Con luoghi, al posto di luoghi.py va quel testo; con argomenti, il richiamo li riceve sulla riga di comando; con al_posto, nella
    copia di prova_luoghi.py un testo ne prende un altro: un'attesa di mezzo minuto qui dura una frazione."""
    with tempfile.TemporaryDirectory() as t:
        T = Path(t)
        for f in ("luoghi.py", "prova_luoghi.py"):
            shutil.copy(QUI / f, T / f)
        if luoghi is not None:
            (T / "luoghi.py").write_text(luoghi, encoding="utf-8")
        if al_posto:
            t0 = (T / "prova_luoghi.py").read_text(encoding="utf-8")
            assert t0.count(al_posto[0]) == 1, al_posto
            (T / "prova_luoghi.py").write_text(t0.replace(*al_posto), encoding="utf-8")
        for nome, codice in finte.items():
            (T / nome).write_text(codice, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        r = subprocess.run([sys.executable, "-I", "-B", str(T / "prova_luoghi.py"), *argomenti], capture_output=True,
                           env=env, timeout=900)
        global CACHE
        CACHE = (T / "__pycache__").exists()
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


ESCE_1 = "import sys" + A + "sys.exit(1)" + A
ESCE_0 = "import sys" + A + "sys.exit(0)" + A


def ultima(out: str) -> str:
    righe = [x for x in out.splitlines() if x.strip()]
    return righe[-1] if righe else ""


rc, out = richiamo({"prova_finta.py": ESCE_1, "prova_buona.py": ESCE_0, "prova_errori.py": ESCE_1})
esito("una prova che cade fa uscire il richiamo con 1, e la nomina; prova_errori.py non si lancia",
      rc == 1 and "PROVE DEGLI ALTRI PROGRAMMI: 1 file su 2 passati; non passati: prova_finta.py" in out, out)
esito("una prova che cade: l'ultima riga dice NON PASSATE e la nomina",
      ultima(out) == "PROVE DELL'INSTALLAZIONE: NON PASSATE - degli altri programmi non passati: prova_finta.py", out)
rc, out = richiamo({"prova_buona.py": ESCE_0})
esito("con le prove che passano il richiamo esce con 0", rc == 0 and "PROVE DEGLI ALTRI PROGRAMMI: 1 file su 1 passati" in out, out)
esito("con le prove che passano l'ultima riga dice TUTTE PASSATE", ultima(out) == "PROVE DELL'INSTALLAZIONE: TUTTE PASSATE", out)
rc, out = richiamo({"prova_buona.py": ESCE_0}, luoghi=ESCE_0)
esito("con un luoghi.py che non dice niente le prove dei luoghi cadono con FALLITA, e l'ultima riga dice NON PASSATE",
      rc == 1 and A + "FALLITA " in A + out and ultima(out).startswith("PROVE DELL'INSTALLAZIONE: NON PASSATE - dei luoghi ")
      and "PROVE DEGLI ALTRI PROGRAMMI: 1 file su 1 passati" in out, out)
# una prova che importa un programma accanto: senza -B nel richiamo nascerebbe __pycache__ accanto ai programmi
rc, out = richiamo({"modulo_finto.py": "X = 1" + A,
                    "prova_modulo.py": "import pathlib, sys" + A + "sys.path.insert(0, str(pathlib.Path(__file__).parent))" + A
                                       + "import modulo_finto" + A})
esito("il richiamo lancia le prove senza scrivere __pycache__ accanto ai programmi", rc == 0 and not CACHE, out + f" cache={CACHE}")
rc, out = richiamo({"prova_errori.py": ESCE_0})
esito("senza prove da lanciare il richiamo esce con 1, e lo dice",
      rc == 1 and "nessun file prova_*.py: il richiamo non ne trova" in out
      and ultima(out) == "PROVE DELL'INSTALLAZIONE: NON PASSATE - nessun file prova_*.py", out)

# ---- insieme, e dicendo a che punto e'. Ognuna delle due scrive il suo segno e aspetta quello dell'altra: in fila la prima non lo vedrebbe mai
ASPETTA = ("import pathlib, sys, time" + A + "qui = pathlib.Path(__file__).parent" + A + "(qui / '{0}').write_text('x')" + A + "fine = time.time() + 40" + A
           + "while not (qui / '{1}').exists() and time.time() < fine:" + A + "    time.sleep(0.05)" + A
           + "print('la riga di mezzo di {0}')" + A + "print('PROVE DI {0}: 1 su 1 passate')" + A + "sys.exit(0 if (qui / '{1}').exists() else 1)" + A)
rc, out = richiamo({"prova_a.py": ASPETTA.format("a", "b"), "prova_b.py": ASPETTA.format("b", "a")})
esito("due prove che si aspettano a vicenda passano: girano insieme; di ognuna che finisce c'e' una riga, con quante sono e la sua ultima riga sola",
      rc == 0 and "  1 di 2 - " in out and "  2 di 2 - " in out and out.count(": PROVE DI a: 1 su 1 passate") == 1 and out.count(": PROVE DI b: 1 su 1 passate") == 1
      and "la riga di mezzo" not in out and ultima(out) == "PROVE DELL'INSTALLAZIONE: TUTTE PASSATE", out)
PARLA = "import sys" + A + "sys.stdout.reconfigure(encoding='utf-8')" + A + "print('ok    la prima')" + A + "print('FALLITA la «seconda»')" + A + "print('PROVE: 1 su 2')" + A + "sys.exit(1)" + A
rc, out = richiamo({"prova_parla.py": PARLA, "prova_buona.py": ESCE_0})
esito("di una prova che cade si legge tutto cio' che ha scritto, sotto la sua riga; una che passa senza scrivere niente si dice passata",
      rc == 1 and "parla, " in out and "CADUTA" in out and "ok    la prima" in out and "FALLITA la «seconda»" in out
      and any("buona, " in x and x.endswith(": passata") for x in out.splitlines()), out)
LENTA = "import time" + A + "time.sleep(2)" + A
rc, out = richiamo({"prova_lenta.py": LENTA}, al_posto=("OGNI = 30", "OGNI = 0.3"))
esito("finche' non finisce niente il giro dice ogni tanto quali prove sono in corso", rc == 0 and "finite 0 di 1, in corso lenta" in out, out)
rc, out = richiamo({"prova_lenta.py": LENTA, "prova_buona.py": ESCE_0}, al_posto=("TETTO = 1800", "TETTO = 0.5"))
esito("una prova oltre il tetto di tempo cade, si nomina con il tetto, e le altre finiscono",
      rc == 1 and "1 file su 2 passati; non passati: prova_lenta.py (oltre 0.5 secondi)" in out, out)

CON_UN_FIGLIO = ("import subprocess, sys, time" + A + "print('prima del figlio', flush=True)" + A
                 + "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(20)'], stdout=sys.stdout, stderr=sys.stderr)" + A + "time.sleep(20)" + A)
da = time.monotonic()
rc, out = richiamo({"prova_figlio.py": CON_UN_FIGLIO}, argomenti=("--solo", "figlio"), al_posto=("TETTO = 1800", "TETTO = 1"))
quanto = time.monotonic() - da
esito("oltre il tetto il giro non aspetta nemmeno un processo che la prova ha lanciato, e cio' che lei aveva scritto si legge",
      rc == 1 and "non passati: prova_figlio.py (oltre 1 secondi)" in out and "prima del figlio" in out and quanto < 15, f"{quanto:.0f} s" + A + out)

# ---- --solo: le sole prove nominate, e un'ultima riga che non parla dell'installazione
DUE = {"prova_uno.py": ESCE_0, "prova_due.py": ESCE_1, "prova_errori.py": ESCE_1}
rc, out = richiamo(DUE, argomenti=("--solo", "uno"))
esito("--solo lancia la sola prova nominata, non le altre ne' quelle dei luoghi, e l'ultima riga dice PROVE SCELTE",
      rc == 0 and "PROVE DEGLI ALTRI PROGRAMMI: 1 file su 1 passati" in out and "PROVE DEI LUOGHI" not in out
      and ultima(out) == "PROVE SCELTE (uno): TUTTE PASSATE" and "INSTALLAZIONE" not in out, out)
rc, out = richiamo(DUE, argomenti=("--solo", "prova_uno", "prova_due.py"))
esito("--solo accetta il nome del file di prova, lancia nell'ordine di sempre e non in quello degli argomenti, e "
      "nomina la prova che cade",
      rc == 1 and ultima(out) == "PROVE SCELTE (due, uno): NON PASSATE - degli altri programmi non passati: prova_due.py",
      out)
rc, out = richiamo(DUE, argomenti=("--solo", "luoghi"))
esito("--solo luoghi lancia le sole prove dei luoghi",
      rc == 0 and "PROVE DEI LUOGHI: " in out and "PROVE DEGLI ALTRI PROGRAMMI" not in out
      and ultima(out) == "PROVE SCELTE (luoghi): TUTTE PASSATE", out)
esiti_ignoti = [richiamo(DUE, argomenti=a) for a in (("--solo", "uno", "tre"), ("--solo", "errori"), ("--solo",),
                                                     ("uno",))]
esito("un nome che non e' una prova, prova_errori, --solo senza nomi e un argomento sciolto fermano il giro con 2, "
      "senza lanciare niente, ciascuno con la sua ragione",
      all(rc == 2 and "PROVE DEGLI ALTRI" not in out and "PROVE DEI LUOGHI" not in out and "PROVE SCELTE" not in out
          for rc, out in esiti_ignoti)
      and esiti_ignoti[0][1].strip() == "PROVE - non sono prove di questa cartella: tre. Niente lanciato"
      and esiti_ignoti[1][1].strip().startswith("PROVE - il richiamo non lancia errori: e' la prova con gli errori "
                                                "inseriti") and "non sono prove" not in esiti_ignoti[1][1]
      and all(out.startswith("PROVE - uso: ") and "non sono prove" not in out for _, out in esiti_ignoti[2:]),
      str(esiti_ignoti))
rc, out = richiamo(DUE, argomenti=("--solo", "uno", "luoghi"))
esito("--solo con «luoghi» e un altro programma lancia tutti e due, e l'ultima riga li nomina",
      rc == 0 and "PROVE DEI LUOGHI: " in out and "PROVE DEGLI ALTRI PROGRAMMI: 1 file su 1 passati" in out
      and ultima(out) == "PROVE SCELTE (luoghi, uno): TUTTE PASSATE", out)
rc, out = richiamo(DUE, luoghi="print('niente')" + A, argomenti=("--solo", "luoghi"))
esito("--solo luoghi con le prove dei luoghi cadute lo dice nell'ultima riga",
      rc == 1 and ultima(out).startswith("PROVE SCELTE (luoghi): NON PASSATE - dei luoghi "), out)
# il nome che l'ultima riga da' a una prova, ridato a --solo, lancia la stessa prova: la prova di una prova si
# chiama per intero, perche' accorciata indicherebbe questo file («prova_luoghi»), una prova che il giro non lancia
# («prova_errori») o un'altra prova («prova_uno»)
RICHIAMO = {**DUE, "prova_prova_luoghi.py": ESCE_0, "prova_prova_errori.py": ESCE_0, "prova_prova_uno.py": ESCE_0}
rc, out = richiamo(RICHIAMO, argomenti=("--solo", "prova_prova_luoghi", "uno", "prova_prova_errori", "prova_prova_uno"))
nomi = ultima(out)[len("PROVE SCELTE ("):ultima(out).find(")")].split(", ") if "PROVE SCELTE (" in ultima(out) else []
rc2, out2 = richiamo(RICHIAMO, argomenti=("--solo", *nomi)) if nomi else (None, "")
esito("i nomi dell'ultima riga di un giro --solo, ridati a --solo, lanciano le stesse prove",
      rc == 0 and nomi == ["prova_prova_errori", "prova_prova_luoghi", "prova_prova_uno", "uno"] and rc2 == 0
      and ultima(out2) == ultima(out) and "PROVE DEI LUOGHI" not in out2
      and "PROVE DEGLI ALTRI PROGRAMMI: 4 file su 4 passati" in out2, out + out2)

print(f"PROVE DI PROVA_LUOGHI: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if ESITI and all(ESITI) else 1)

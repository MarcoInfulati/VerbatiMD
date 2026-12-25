#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di scritture.py: un file che un altro processo tiene in memoria si riscrive lo stesso, e ogni altro errore passa com'e'.

Perche' esiste. Il rifiuto di Windows viene di rado, e una prova che lo aspettasse non lo vedrebbe quasi mai: qui lo si provoca, con un processo che
tiene davvero il file, e dove il sistema non e' Windows lo si finge.

Che cosa prova: che le scritture dei programmi, quelle di una libreria che salva un'immagine e le copie arrivano in fondo; che si riprova solo dove serve,
cioe' una riscrittura, di un file che c'e', con quel rifiuto; che un rifiuto che dura arriva a chi chiama; e che nessun programma che scrive resta fuori.

Uso:  python -I prova_scritture.py        esce con 1 se una prova non passa
"""
import ast
import builtins
import errno
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(QUI))
import scritture as S  # noqa: E402

ESITI = []


def esito(nome: str, bene, dettaglio="") -> None:
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[:2500], flush=True)


# un processo che tiene in memoria il file per il tempo che gli si dice, e scrive quando lo tiene
TIENE = ("import mmap, sys, time\nh = open(sys.argv[1], 'rb')\nm = mmap.mmap(h.fileno(), 0, access=mmap.ACCESS_READ)\nh.close()\n"
         "print('ok', flush=True)\ntime.sleep(float(sys.argv[2]))\n")

# un processo che sostituisce il file di continuo, per il tempo che gli si dice, come persona.py scrive
SOSTITUISCE = ("import os, sys, time\nf, fine, k = sys.argv[1], time.time() + float(sys.argv[2]), 0\nprint('ok', flush=True)\nwhile time.time() < fine:\n    k += 1\n"
               "    with open(f + '.nuovo', 'w') as h: h.write(str(k % 10) * 4000)\n    try: os.replace(f + '.nuovo', f)\n    except PermissionError: pass\n")

with tempfile.TemporaryDirectory() as cartella:
    T = Path(cartella)
    if os.name == "nt":
        def tenuto(nome: str, azione, quanto: float = 0.3) -> tuple:
            """Che cosa succede a chi riscrive un file mentre un altro processo lo tiene: l'errore, se c'e', e che cosa resta scritto."""
            f = T / nome
            f.write_bytes(b"prima" * 1000)
            chi = subprocess.Popen([sys.executable, "-c", TIENE, str(f), str(quanto)], stdout=subprocess.PIPE)
            chi.stdout.readline()
            try:
                azione(f)
                errore = None
            except OSError as e:
                errore = e.errno
            finally:
                chi.wait()
                chi.stdout.close()
            return errore, f.read_bytes()[:20]
        (T / "nuovo.bin").write_bytes(b"dopo")
        visti = {"write_text": tenuto("a.json", lambda f: f.write_text("dopo", encoding="utf-8")), "write_bytes": tenuto("b.bin", lambda f: f.write_bytes(b"dopo")),
                 "open": tenuto("c.csv", lambda f: open(f, "w", encoding="utf-8", newline="").write("dopo")), "copyfile": tenuto("d.bin", lambda f: shutil.copyfile(T / "nuovo.bin", f)),
                 "la libreria di un'immagine": tenuto("e.png", lambda f: builtins.open(f, "w+b").write(b"dopo")), "copy2": tenuto("g.bin", lambda f: shutil.copy2(src=T / "nuovo.bin", dst=f))}
        (T / "in").mkdir()
        (T / "in" / "nuovo.bin").write_bytes(b"prima" * 1000)
        visti["copy2 in una cartella"] = tenuto("in/nuovo.bin", lambda f: shutil.copy2(T / "nuovo.bin", f.parent))
        esito("un file che un altro processo tiene per un istante si riscrive, comunque lo si scriva: " + ", ".join(visti), all(x == (None, b"dopo") for x in visti.values()), visti)
        attese, S.ATTESE = S.ATTESE, (0.01, 0.01)
        dura = [tenuto("f.json", lambda f: f.write_text("dopo", encoding="utf-8")), tenuto("h.bin", lambda f: shutil.copy2(T / "nuovo.bin", f))]
        S.ATTESE = attese
        esito("... e se lo tiene a lungo l'errore arriva a chi chiama, e il file resta com'era", dura == [(errno.EINVAL, b"primaprimaprimaprima")] * 2, dura)
        # la coda e il «sì» della persona sullo stesso documento: uno sostituisce il file di continuo, l'altro lo legge
        conto = T / "conto.json"
        conto.write_text("0" * 4000, encoding="utf-8")
        chi = subprocess.Popen([sys.executable, "-c", SOSTITUISCE, str(conto), "1.5"], stdout=subprocess.PIPE)
        chi.stdout.readline()
        lette, negate = 0, []
        while chi.poll() is None:
            try:
                lette += len(conto.read_text(encoding="utf-8")) == 4000
            except OSError as e:
                negate.append(repr(e))
        chi.stdout.close()
        esito("un file che un altro processo sostituisce di continuo si legge sempre, e intero", lette > 50 and not negate, (lette, negate[:3]))
        senza = []
        for da, a in ((T / "non-c-e.bin", T / "a.json"), (T / "nuovo.bin", T / "a?b.bin")):
            try:
                shutil.copy2(da, a)
                senza.append("copiato")
            except OSError as e:
                senza.append(e.errno)
        esito("una copia che non si puo' fare si dice subito", senza == [errno.ENOENT, errno.EINVAL], senza)
        inizio = time.time()
        try:
            (T / "a?b.json").write_text("x", encoding="utf-8")
            nome = "scritto"
        except OSError as e:
            nome = e.errno
        esito("un nome che non si puo' usare si dice subito, senza riprovare", nome == errno.EINVAL and time.time() - inizio < min(0.5, sum(S.ATTESE)), (nome, time.time() - inizio))
    else:
        print("nota  il rifiuto vero lo da' solo Windows: qui lo si finge", flush=True)
    esito("fuori da Windows open e shutil.copy2 restano quelle di sempre, e su Windows sono quelle che riprovano; prima di Python 3.12 copy2 passa gia' da open, e non riprova due volte",
          (builtins.open is S.apri and io.open is S.apri) == (os.name == "nt") and (shutil.copy2 is S.copia) == (os.name == "nt" and sys.version_info >= (3, 12)) and S.LA_VERA is not S.apri and S.LA_COPIA is not S.copia)

    # il rifiuto finto, che dice quante volte si e' provato
    vera, attese, S.ATTESE = S.LA_VERA, S.ATTESE, (0, 0, 0)

    def provato(rifiuti: int, codice: int, f: Path, *modo) -> tuple:
        """Quante volte apri prova, e come finisce, se le prime volte il sistema risponde con quell'errore."""
        volte = []

        def finta(file, mode="r", *a, **k):
            volte.append(1)
            if len(volte) <= rifiuti:
                raise OSError(codice, "rifiutato", str(file))
            return vera(file, mode, *a, **k)
        S.LA_VERA = finta
        try:
            with S.apri(f, *modo):
                come = "aperto"
        except OSError as e:
            come = e.errno
        finally:
            S.LA_VERA = vera
        return len(volte), come
    c_e, non_c_e = T / "c-e.txt", T / "non-c-e.txt"
    with vera(c_e, "w") as h:
        h.write("prima")
    CASI = {"rifiutato due volte": ((2, errno.EINVAL, c_e, "w"), (3, "aperto")), "in binario": ((1, errno.EINVAL, c_e, "wb"), (2, "aperto")), "rifiutato sempre": ((9, errno.EINVAL, c_e, "w"), (4, errno.EINVAL)),
            "un altro errore": ((1, errno.EACCES, c_e, "w"), (1, errno.EACCES)), "una lettura negata due volte": ((2, errno.EACCES, c_e), (3, "aperto")), "la lettura di una cartella": ((9, errno.EACCES, T), (1, errno.EACCES)), "una lettura": ((1, errno.EINVAL, c_e), (1, errno.EINVAL)), "un file che non c'e'": ((1, errno.EINVAL, non_c_e, "w"), (1, errno.EINVAL)),
            "nessun rifiuto": ((0, 0, c_e, "w"), (1, "aperto"))}
    visti = {k: provato(*x) for k, (x, _) in CASI.items()}
    S.ATTESE = attese
    esito("si riprova la riscrittura di un file che c'e', con quel rifiuto, e la lettura di un file negato, per un numero di volte: " + "; ".join(CASI), visti == {k: y for k, (_, y) in CASI.items()}, visti)

# ogni programma che scrive importa scritture.py, o un modulo che lo importa
ALBERI = {f.stem: ast.parse(f.read_text(encoding="utf-8")) for f in QUI.glob("*.py") if not f.name.startswith("prova_") or f.name == "prova_errori.py"}
IMPORTA = {n: {a.name for x in ast.walk(t) if isinstance(x, ast.Import) for a in x.names} | {x.module for x in ast.walk(t) if isinstance(x, ast.ImportFrom)} for n, t in ALBERI.items()}


def scrive(t: ast.AST) -> bool:
    for x in ast.walk(t):
        if isinstance(x, ast.Call):
            come = x.func.attr if isinstance(x.func, ast.Attribute) else getattr(x.func, "id", "")
            modo = next((a.value for a in [*x.args, *(k.value for k in x.keywords if k.arg == "mode")] if isinstance(a, ast.Constant) and isinstance(a.value, str) and set(a.value) <= set("wbt+") and "w" in a.value), "")
            if come in ("write_text", "write_bytes", "copyfile", "copy2", "save") or come == "open" and modo:
                return True
    return False


def ci_arriva(n: str, visti: frozenset = frozenset()) -> bool:
    return "scritture" in IMPORTA[n] or any(ci_arriva(m, visti | {n}) for m in IMPORTA[n] & set(ALBERI) - visti - {n})


fuori = [n for n, t in ALBERI.items() if n != "scritture" and scrive(t) and not ci_arriva(n)]
esito("ogni programma che scrive un file riprova al rifiuto, perche' importa scritture.py", len(ALBERI) > 20 and not fuori, fuori)

print(f"PROVE DELLE SCRITTURE: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

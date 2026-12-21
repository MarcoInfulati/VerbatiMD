#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di lettura_c.py: con quale ambiente parte MinerU.

Perche' esiste. La lettura C lancia MinerU, e cio' che MinerU riceve nell'ambiente decide quale
installazione usa, se scarica modelli dalla rete e se manda la telemetria (METODO X2): una
dichiarazione di VerbatiMD che perde contro l'ambiente di chi lancia fa uscire dalla macchina cio'
che chi usa crede spento. La prova lancia lettura_c in un processo con un ambiente che dichiara una
cartella di MinerU per VerbatiMD e ne porta un'altra, piu' la rete e la telemetria accese; al posto
di MinerU c'e' una funzione che registra l'ambiente che avrebbe ricevuto. Non serve MinerU.

Uso:  python -I prova_lettura_c.py        esce con 1 se una prova non passa
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GUIDA = r"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import lettura_c
visto = {}
def finto(cmd, **kw):
    visto.update({k: kw["env"].get(k) for k in ("MINERU_HOME", "HF_HUB_OFFLINE", "MINERU_TELEMETRY_DISABLED")})
    raise SystemExit(0)
lettura_c.subprocess.run = finto
try:
    lettura_c.lettura_c(Path(sys.argv[2]), None)
except SystemExit:
    pass
print(json.dumps(visto))
"""

with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    (T / "doc" / "_raw").mkdir(parents=True)
    (T / "doc" / "_raw" / "mappa.json").write_text('{"pagine": [1, 2]}', encoding="utf-8")
    (T / "doc" / "doc.pdf").write_bytes(b"%PDF-1.4\n")
    mia, altra = T / "mia", T / "altra"
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("VERBATIMD_") and k.upper() != "MINERU_HOME"}
    env.update(VERBATIMD_MINERU_HOME=str(mia), VERBATIMD_MINERU_KIT=str(T / "mineru-kit"),
               MINERU_HOME=str(altra), HF_HUB_OFFLINE="0", MINERU_TELEMETRY_DISABLED="0")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), str(T / "doc" / "doc.pdf")],
                       capture_output=True, env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        visto = json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = {}
    atteso = {"MINERU_HOME": str(mia), "HF_HUB_OFFLINE": "1", "MINERU_TELEMETRY_DISABLED": "1"}
    bene = visto == atteso
    print(("ok    " if bene else "FALLITA ")
          + "MinerU riceve la cartella dichiarata per VerbatiMD, con la rete e la telemetria spente, "
          "anche se chi lancia ne porta altre")
    if not bene:
        print(f"      atteso {atteso}\n      visto  {visto}\n      {out.strip()}")

print(f"PROVE DI LETTURA_C: {int(bene)} su 1 passate")
sys.exit(0 if bene else 1)

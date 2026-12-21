"""lettura_c.py - seconda lettura indipendente (C) di un documento gia' convertito.

Uso (con il Python dell'ambiente MinerU):
    <python di MinerU> -I src/lettura_c.py <file.pdf> [--nome capitolo] [--rifai]

Rilegge le stesse pagine del .md con MinerU livello "basic" e riconoscimento ottico forzato
(--ocr-mode ocr): modelli diversi da quelli che hanno scritto il .md, e nessun uso del testo del PDF.
Il risultato va in _raw/mineru-ocr[-nome]/middle_json.json. Tutto in locale, senza rete.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from luoghi import AMBIENTE_MINERU as AMBIENTE, MINERU_KIT  # noqa: E402


def intervalli(pagine: list[int]) -> str:
    """[24, 25, 26, 30] (da 0) -> '25-27,31' (da 1, come vuole MinerU)."""
    out, ini, prec = [], None, None
    for p in sorted(pagine):
        if ini is None:
            ini = prec = p
        elif p == prec + 1:
            prec = p
        else:
            out.append(f"{ini + 1}-{prec + 1}" if prec > ini else f"{ini + 1}")
            ini = prec = p
    if ini is not None:
        out.append(f"{ini + 1}-{prec + 1}" if prec > ini else f"{ini + 1}")
    return ",".join(out)


def lettura_c(pdf: Path, nome: str | None, rifai: bool = False) -> Path:
    raw = pdf.parent / "_raw"
    suffisso = f"-{nome}" if nome else ""
    out = raw / f"mineru-ocr{suffisso}"
    if (out / "middle_json.json").exists() and not rifai:
        return out
    mappa = json.loads((raw / f"mappa{suffisso}.json").read_text(encoding="utf-8"))
    zip_path = raw / f"ocr{suffisso}.zip"
    cmd = [str(MINERU_KIT), "parse", str(pdf), "-o", str(zip_path), "-f", "zip",
           "--tier", "basic", "--ocr-mode", "ocr", "-p", intervalli(mappa["pagine"])]
    # l'ambiente di VerbatiMD vince su quello di chi lancia: una cartella di MinerU, la rete o la
    # telemetria accese da un'altra installazione non devono arrivare a MinerU (METODO X2)
    env = dict(os.environ, **AMBIENTE)
    print("MinerU (lettura C):", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, env=env)
    if out.exists():
        shutil.rmtree(out)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(out)
    zip_path.unlink()
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Seconda lettura ottica (C) con MinerU basic")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--nome")
    ap.add_argument("--rifai", action="store_true")
    a = ap.parse_args()
    print(lettura_c(a.pdf.resolve(), a.nome, a.rifai))

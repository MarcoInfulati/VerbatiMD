#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di certificato.py: il certificato dice ciò che il registro, il campione e lo stato portano, e avverte
quando lo stato non e' del .md di adesso.

Perche' esiste. Il certificato e' cio' che chi riceve il .md legge per fidarsi: se dice una decisione che il registro
non porta, o tace che il .md e' cambiato dopo la verifica, fa fidare di un testo che nessuno ha verificato. La prova
prepara in una cartella temporanea un documento finto - il PDF, il .md, il registro con un punto deciso dai giudici,
uno dalla persona e uno aperto, il campione e lo stato -, lancia certificato.py e guarda il file che scrive; poi
cambia il .md e guarda che il certificato lo dica.

Uso:  python -I prova_certificato.py        esce con 1 se una prova non passa
"""
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import persona  # noqa: E402

ESITI = []


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[-1500:], flush=True)


def scrivi(f, campi, righe):
    with open(f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(righe)


def lancia(pdf):
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "certificato.py"), str(pdf)], capture_output=True)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


with tempfile.TemporaryDirectory() as t:
    cart = Path(t) / "doc"
    raw = cart / "_raw"
    raw.mkdir(parents=True)
    pdf = cart / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    md = cart / "testo.md"
    md.write_text("Il testo con 200 μm, e ΔT represents.\n", encoding="utf-8")
    vuota = {k: "" for k in persona.CAMPI_REGISTRO}
    scrivi(raw / "registro.csv", persona.CAMPI_REGISTRO, [
        dict(vuota, id="P1", stato="visto", tipo="testo", pagina="8", riga="165", prima="DT represents",
             dopo="ΔT represents", esito="correggi", chi="giudici 3/3", quando="2026-11-27",
             commento="la proposta coincide con la lettura dei 3 giudici"),
        dict(vuota, id="P2", stato="visto", tipo="testo", pagina="3", riga="45", prima="200 mm a er",
             dopo="200 μm after | x", esito="correggi", chi="Bea Rossi", quando="2026-11-27",
             commento="controllo della persona: il testo che vede sulla pagina"),
        dict(vuota, id="P3", stato="aperto", tipo="formula", pagina="5", riga="96", nota="solo nel PDF: 'd'")])
    scrivi(raw / "campione.csv", ["id", "tipo", "pagina", "riga", "nel_md", "esito", "chi", "quando", "commento"],
           [{"id": "C1", "tipo": "frase", "pagina": "2", "nel_md": "Una frase.", "esito": "ok", "chi": "Bea Rossi",
             "quando": "2026-11-27"},
            {"id": "C2", "tipo": "chiusura dei giudici", "pagina": "4", "nel_md": "Un'altra frase.", "esito": "ok",
             "chi": "Bea Rossi", "quando": "2026-11-27"},
            {"id": "C3", "tipo": "frase", "pagina": "6", "nel_md": "Una terza frase.", "esito": "ok",
             "chi": "Bea Rossi", "quando": "2026-11-28",
             "commento": "da richiedere: il testo scritto va oltre la frase segnata; risposta di prima: sbagliato: x"}])
    impronta = hashlib.sha256(md.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
    (raw / "stato-verifica.json").write_text(json.dumps({
        "riga": "in corso (2026-11-27): 1 punti da guardare", "md_sha256": impronta, "elementi": 10, "confermati": 7,
        "visti": 1, "chiusi_da_regola": 1, "punti_aperti": 1, "figure": 3,
        "campione": {"estratti": 1, "rivisti": 1, "errori": 0}}), encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8") if (cart / "certificato.md").exists() else ""
    esito("il certificato porta le impronte, lo stato, ogni punto deciso con chi e su quale prova, i punti aperti, il "
          "campione e le figure non verificabili",
          rc == 0 and f"SHA-256 `{hashlib.sha256(pdf.read_bytes()).hexdigest()}`" in testo and impronta in testo
          and "in corso (2026-11-27): 1 punti da guardare" in testo
          and "| 8 | 165 | testo | DT represents | ΔT represents | correggi | i tre giudici, concordi | 2026-11-27 | "
              "la proposta coincide con la lettura dei 3 giudici |" in testo
          and "200 μm after \\| x" in testo and "| 5 | 96 | formula | solo nel PDF: 'd' |" in testo
          and "| 2 | frase | ok | Bea Rossi |" in testo and "3 figure" in testo and "Attenzione" not in testo,
          out + testo)
    esito("il certificato dice «chiusura dei giudici» della voce del campione che viene dai giudici, e una riga dice "
          "che cosa vuol dire",
          "| 4 | chiusura dei giudici | ok | Bea Rossi |" in testo
          and "Le voci «chiusura dei giudici» sono punti che i giudici hanno chiuso" in testo, testo)
    esito("una voce del campione giudicata «ok» dopo una richiesta non porta nella nota la risposta di prima",
          "| 6 | frase | ok | Bea Rossi | 2026-11-28 | — |" in testo and "risposta di prima" not in testo, testo)
    md.write_text("Il testo cambiato.\n", encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    esito("con il .md cambiato dopo la verifica il certificato lo dice in testa", rc == 0
          and "lo stato è stato calcolato su un altro testo" in testo, testo[:600])

print(f"PROVE DI CERTIFICATO: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

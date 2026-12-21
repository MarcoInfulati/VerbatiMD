#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""certificato.py - il certificato della verifica di un documento: che cosa e' stato controllato, chi ha deciso e su
quale prova.

Perche' esiste. Il .md da solo non dice perche' ci si puo' fidare di lui. Il certificato lo dice, in un file leggero
che si legge senza i programmi e senza le immagini: il PDF e il .md con le loro impronte, lo stato della verifica, e
per ogni punto che le letture hanno messo in dubbio la pagina, la riga del .md, il testo di prima e quello di dopo,
chi ha deciso e su quale prova; poi il campione rivisto da una persona, e cio' che non era verificabile, come il
contenuto delle figure. Per vedere un punto lo si cerca nel PDF alla sua pagina.

Il certificato si scrive dal registro, dal campione e dallo stato che la verifica ha lasciato, e non li cambia. Se lo
stato non e' calcolato sul .md di adesso - il .md e' cambiato dopo l'ultima verifica -, il certificato lo dice in
testa: quello che riporta non vale per questo .md finche' la verifica non si rifa'.

Uso:
  python certificato.py <pdf> [--nome sezione]
      scrive <documento>/certificato[-sezione].md e ne stampa il percorso.
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import persona  # noqa: E402

# chi ha deciso, detto per esteso: le firme dei programmi diventano parole
FIRME = {"giudici 3/3": "i tre giudici, concordi"}
# il tipo che verifica.py scrive nel campione per una chiusura dei giudici (Verifica.TIPO_GIUDICI)
TIPO_GIUDICI = "chiusura dei giudici"


def impronta_file(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def impronta_testo(f: Path) -> str:
    """L'impronta del testo di un .md come la calcola la verifica: sul testo letto, con le fini riga tradotte."""
    return hashlib.sha256(f.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def cella(testo) -> str:
    """Un valore dentro una cella di tabella Markdown: su una riga, senza le barre che la spezzerebbero."""
    t = " ".join(str(testo or "").split())
    return t.replace("|", "\\|") or "—"


def nota_del_campione(r: dict) -> str:
    """La nota di una voce del campione. Una voce gia' giudicata il cui commento e' ancora quello della richiesta
    di prima porta una risposta superata dal giudizio: accanto all'esito direbbe il contrario, e non si mostra."""
    commento = r.get("commento") or ""
    if (r.get("esito") or "").strip() and commento.startswith(persona.DA_RICHIEDERE):
        return ""
    return commento


def leggi_csv(f: Path) -> list[dict]:
    if not f.exists():
        return []
    with open(f, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h, delimiter=";"))


def certificato(pdf: Path, nome: str | None) -> Path:
    cart, suf = pdf.parent, f"-{nome}" if nome else ""
    raw = cart / "_raw"
    md = cart / (f"{nome}.md" if nome else "testo.md")
    f_stato = raw / f"stato-verifica{suf}.json"
    stato = json.loads(f_stato.read_text(encoding="utf-8")) if f_stato.exists() else {}
    righe = persona.Registro(raw / f"registro{suf}.csv").righe
    campione = leggi_csv(raw / f"campione{suf}.csv")

    L = [f"# Certificato di verifica — {cart.name}{' / ' + nome if nome else ''}", ""]
    L += [f"- **PDF:** `{pdf.name}`, SHA-256 `{impronta_file(pdf)}`"]
    if md.exists():
        L += [f"- **Testo:** `{md.name}`, SHA-256 del testo `{impronta_testo(md)}`"]
    L += [f"- **Stato:** {stato.get('riga') or 'la verifica non ha ancora girato'}"]
    if md.exists() and stato.get("md_sha256") and stato["md_sha256"] != impronta_testo(md):
        L += ["", "**Attenzione:** lo stato è stato calcolato su un altro testo: il .md è cambiato dopo l'ultima "
                  "verifica, e questo certificato non vale per lui finché la verifica non si rifà."]
    elif md.exists() and stato and not stato.get("md_sha256"):
        L += ["", "**Attenzione:** lo stato non dice su quale testo è stato calcolato: la verifica va rifatta."]
    L += [""]

    if stato:
        cmp = stato.get("campione") or {}
        L += ["## In sintesi", "",
              f"| Elementi del documento | {stato.get('elementi', '—')} |", "|---|---|",
              f"| Confermati dalle letture, senza dubbi | {stato.get('confermati', '—')} |",
              f"| Con un dubbio, visti da una persona | {stato.get('visti', '—')} |",
              f"| Con un dubbio, chiusi dai giudici o da una regola generale | {stato.get('chiusi_da_regola', '—')} |",
              f"| Punti ancora aperti | {stato.get('punti_aperti', '—')} |",
              f"| Campione rivisto da una persona | {cmp.get('rivisti', 0)} di {cmp.get('estratti', 0)}, "
              f"{cmp.get('errori', 0)} errori |",
              f"| Non verificabili: figure (solo didascalia e numero) | {stato.get('figure', '—')} |", ""]

    decisi = [r for r in righe if (r.get("esito") or "").strip()]
    aperti = [r for r in righe if not (r.get("esito") or "").strip() and r.get("stato") in ("aperto", "")]
    L += ["## Le decisioni, punto per punto", "",
          "Ogni riga è un punto in cui le letture del PDF non coincidevano. «ok»: il .md era giusto; «correggi»: il .md "
          "è stato corretto dal testo di prima a quello di dopo; «originale»: l'errore è già nel PDF.", ""]
    if decisi:
        L += ["| Pagina | Riga del .md | Tipo | Prima | Dopo | Esito | Chi | Quando | Su quale prova |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in decisi:
            chi = FIRME.get((r.get("chi") or "").strip(), r.get("chi"))
            L += ["| " + " | ".join(cella(x) for x in (r.get("pagina"), r.get("riga"), r.get("tipo"), r.get("prima"),
                                                         r.get("dopo"), r.get("esito"), chi, r.get("quando"),
                                                         r.get("commento"))) + " |"]
    else:
        L += ["Nessun punto deciso."]
    L += [""]
    if aperti:
        L += ["## Punti ancora aperti", "", "| Pagina | Riga del .md | Tipo | Che cosa non torna |", "|---|---|---|---|"]
        L += ["| " + " | ".join(cella(x) for x in (r.get("pagina"), r.get("riga"), r.get("tipo"), r.get("nota"))) + " |"
              for r in aperti]
        L += [""]

    L += ["## Il campione rivisto da una persona", "",
          "Voci che la verifica aveva dato per buone, estratte a caso e guardate da una persona per misurare quanto "
          "ci si può fidare del resto.", ""]
    if any((r.get("tipo") or "") == TIPO_GIUDICI for r in campione):
        L += ["Le voci «chiusura dei giudici» sono punti che i giudici hanno chiuso senza che una persona li vedesse: "
              "il testo è quello che hanno fatto entrare nel .md, o che hanno confermato.", ""]
    if campione:
        L += ["| Pagina | Tipo | Esito | Chi | Quando | Nota |", "|---|---|---|---|---|---|"]
        L += ["| " + " | ".join(cella(x) for x in (r.get("pagina"), r.get("tipo"), r.get("esito") or "da rivedere",
                                                     r.get("chi"), r.get("quando"), nota_del_campione(r))) + " |"
              for r in campione]
    else:
        L += ["Nessun campione."]
    L += ["", "## Che cosa non era verificabile", "",
          f"Il contenuto delle figure: {stato.get('figure', '—')} figure, di cui si sono verificati solo la didascalia e "
          f"il numero.", ""]

    out = cart / f"certificato{suf}.md"
    out.write_text("\n".join(L), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--nome")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pdf = a.pdf.resolve()
    if not (pdf.parent / "_raw" / f"registro{'-' + a.nome if a.nome else ''}.csv").exists():
        sys.exit(f"non c'e' il registro di {pdf.parent.name}: la verifica non ha ancora girato su questo documento")
    try:
        print(certificato(pdf, a.nome))
    except persona.FuoriForma as e:
        sys.exit(f"il registro {e}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""certificato.py - il certificato della verifica di un documento: che cosa e' stato controllato, chi ha deciso e su
quale prova.

Perche' esiste. Il .md da solo non dice perche' ci si puo' fidare di lui. Il certificato lo dice, in un file leggero
che si legge senza i programmi e senza le immagini: il PDF e il .md con le loro impronte, lo stato della verifica, e
per ogni punto che le letture hanno messo in dubbio la pagina, la riga del .md, il testo di prima e quello di dopo,
chi ha deciso e su quale prova; i refusi dell'autore corretti nel testo, dove il .md e' diverso dal PDF di proposito, e quelli approvati che nel
testo di adesso non si ritrovano; i paragrafi riscritti con la persona, e a parte quelli cambiati a mano nel file, che nessuno ha approvato; quanti paragrafi sono stati riletti sulle pagine, da quali modelli, e quanti ne mancano; poi il
campione rivisto da una persona, e cio' che non era verificabile, come il contenuto delle figure. Per vedere un punto
lo si cerca nel PDF alla sua pagina.

Il certificato si scrive dal registro, dalle riscritture, dal campione e dallo stato che la verifica ha lasciato, e non li cambia. Se lo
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
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import persona  # noqa: E402
import refusi  # noqa: E402
import riscrivi  # noqa: E402

# chi ha deciso, detto per esteso: le firme dei programmi diventano parole
FIRME = {"giudici 3/3": "i tre giudici, concordi"}
# chi firma, fra le riscritture, un cambio che riscrivi.py ha trovato nel file gia' fatto (riscrivi.riallinea)
A_MANO = "modifica a mano nel file"
# il tipo che verifica.py scrive nel campione per una chiusura dei giudici (Verifica.TIPO_GIUDICI)
TIPO_GIUDICI = "chiusura dei giudici"


def impronta_file(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def impronta_testo(f: Path) -> str:
    """L'impronta del testo di un .md come la calcola la verifica: sul testo letto, con le fini riga tradotte."""
    return hashlib.sha256(f.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def impronta_descritta(f: Path) -> str:
    """L'impronta del testo che un certificato gia' scritto descrive: se il .md ne ha un'altra, il certificato e' di un testo di prima.
    Niente se il certificato non c'e' o non la porta."""
    try:
        m = re.search(r"SHA-256 del testo `([0-9a-f]{64})`", f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return m.group(1) if m else ""


# cio' che si aggiunge alla riga di un documento verificato, quando una verifica lanciata dopo ci trova qualcosa: il documento resta verificato
ACCANTO = "; una verifica successiva ha trovato "


def riga_di_uno_verificato(f: Path) -> str:
    """La riga dello stato che porta un certificato gia' scritto, se il documento allora era verificato; niente se non lo era."""
    try:
        m = re.search(r"^- \*\*Stato:\*\* (verificato .*)$", f.read_text(encoding="utf-8"), re.M)
    except (OSError, ValueError):
        return ""
    return m.group(1).split(ACCANTO)[0] if m else ""


def da_guardare(stato: dict) -> str:
    """Cio' che uno stato della verifica ha da chiedere alla persona, in poche parole; niente se non ha niente."""
    conti = ((stato.get("punti_aperti"), "punti"), (stato.get("simboli_da_confermare"), "simboli da confermare"),
             ((stato.get("rilettura") or {}).get("da_chiedere"), "correzioni della rilettura"))
    return ", ".join(f"{n} {che}" for n, che in conti if n)


def cella(testo) -> str:
    """Un valore dentro una cella di tabella Markdown: su una riga, senza le barre che la spezzerebbero."""
    t = " ".join(str(testo or "").split())
    return t.replace("|", "\\|") or "—"


def in_linea(testo) -> str:
    """Una formula che nel testo sta a parte, detta in una cella: in linea, e senza il suo numero."""
    t = str(testo or "").strip()
    return "$" + re.sub(r"\\tag\s*\{[^{}]*\}", "", t[2:-2]).strip() + "$" if t.startswith("$$") and t.endswith("$$") and len(t) > 4 else t


def stampa_detta(x: dict) -> str:
    """Che cosa la pagina stampa al posto di un refuso corretto. Dove il programma non la sa leggere lo dice, e non le da' cio' che portava il testo di prima, che puo' essere un errore della
    lettura."""
    return in_linea(x.get("stampa")) or "il programma lì non la sa leggere" + (f"; il testo di prima aveva «{in_linea(x['era'])}»" if x.get("era") else "")


def nota_del_campione(r: dict) -> str:
    """La nota di una voce del campione. Una voce gia' giudicata il cui commento e' ancora quello della richiesta
    di prima porta una risposta superata dal giudizio: accanto all'esito direbbe il contrario, e non si mostra."""
    commento = r.get("commento") or ""
    if (r.get("esito") or "").strip() and commento.startswith(persona.DA_RICHIEDERE):
        return ""
    return commento


def prima_e_dopo(c: dict) -> tuple[str, str]:
    """Un cambio come la persona l'ha visto: il testo che la pagina stampa, senza cio' che il .md le aggiunge, come il collegamento
    al ritaglio di una formula; e a parole le immagini, o il resto se non cambia altro."""
    prima, dopo = (" ¶ ".join(x for x in map(riscrivi.come_sulla_pagina, c[k]) if x) for k in ("prima", "dopo"))
    a_parte = riscrivi.in_piu_che_cambia(c["prima"], c["dopo"], solo=prima == dopo)
    return prima, a_parte if prima == dopo else " ".join(x for x in (dopo, a_parte) if x)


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
    import rilettura
    try:
        ha_riletto = rilettura.leggi(raw, suf)
    except ValueError:   # un conto che non si legge lo dice la verifica
        ha_riletto = {}
    testo = md.read_text(encoding="utf-8") if md.exists() else None
    dell_autore = refusi.corretti(riscrivi.valide(raw, suf), righe, testo)
    persi = refusi.persi(riscrivi.valide(raw, suf), testo) if testo is not None else []
    quanti = [str(len(dell_autore))] * bool(dell_autore) + [f"{len(persi)} da guardare, che nel testo di adesso non si {'ritrova' if len(persi) == 1 else 'ritrovano'}"] * bool(persi)
    spazi = refusi.spazi_dell_originale(righe)

    L = [f"# Certificato di verifica — {cart.name}{' / ' + nome if nome else ''}", ""]
    L += [f"- **PDF:** `{pdf.name}`, SHA-256 `{impronta_file(pdf)}`"]
    if md.exists():
        L += [f"- **Testo:** `{md.name}`, SHA-256 del testo `{impronta_testo(md)}`"]
    L += [f"- **Stato:** {stato.get('riga') or 'la verifica non ha ancora girato'}"]
    if not str(stato.get("riga")).startswith("verificato"):
        L += ["", "**Questo certificato non vale finché il documento non è verificato:** che cosa manca lo dice lo stato."]
    if md.exists() and stato.get("md_sha256") and stato["md_sha256"] != impronta_testo(md):
        L += ["", "**Attenzione:** lo stato è stato calcolato su un altro testo: il .md è cambiato dopo l'ultima "
                  "verifica, e questo certificato non vale per lui finché la verifica non si rifà."]
    elif md.exists() and stato and not stato.get("md_sha256"):
        L += ["", "**Attenzione:** lo stato non dice su quale testo è stato calcolato: la verifica va rifatta."]
    L += [""]

    if stato:
        cmp, ril = stato.get("campione") or {}, stato.get("rilettura") or {}
        L += ["## In sintesi", "",
              f"| Elementi del documento | {stato.get('elementi', '—')} |", "|---|---|",
              f"| Confermati dalle letture, senza dubbi | {stato.get('confermati', '—')} |",
              f"| Con un dubbio, visti da una persona | {stato.get('visti', '—')} |",
              f"| Con un dubbio, chiusi dai giudici o da una regola generale | {stato.get('chiusi_da_regola', '—')} |",
              f"| Punti ancora aperti | {stato.get('punti_aperti', '—')} |",
              f"| Refusi dell'autore corretti nel testo | {', e '.join(quanti) or 'nessuno dichiarato'} |",
              *([f"| Paragrafi riletti sulle pagine | {ril['letti']} di {ril['paragrafi']}"
                 f"{persona.chi_ha_guardato(ril['letti'], ril['dall_assistente'])}, {ril['corretti']} corretti |"] if ril.get("letti") else []),
              *([f"| Campione rivisto{'' if cmp.get('dall_assistente') else ' da una persona'} | {cmp.get('rivisti', 0)} di "
                 f"{cmp.get('estratti', 0)}{persona.chi_ha_guardato(cmp.get('rivisti', 0), cmp.get('dall_assistente', 0))}, "
                 f"{cmp.get('errori', 0)} errori |"] if cmp.get("rivisti") or not ril.get("letti") else []),
              f"| Non verificabili: figure (solo didascalia e numero) | {stato.get('figure', '—')} |", ""]

    L += ["## I refusi dell'autore, corretti nel testo", ""]
    if dell_autore:
        L += ["In questi posti il testo è diverso dal PDF di proposito: la pagina stampa un errore, che il documento stesso smentisce, e il testo lo "
              "corregge.", "",
              "| Pagina | Che cosa stampa il PDF | Che cosa dice il testo | Che cosa lo smentisce | Chi l'ha trovato | Chi l'ha approvato | Quando |",
              "|---|---|---|---|---|---|---|"]
        for x in dell_autore:
            smentisce = "; ".join(y for y in (x.get("smentisce"), "il passo citato il programma non lo ritrova nel documento" if x.get("passo_non_ritrovato") else "",
                                              "" if x.get("nel_pdf") else "che la pagina stampi così lo dice chi l'ha guardata", x.get("dopo")) if y)
            L += ["| " + " | ".join(cella(y) for y in (x.get("pagina"), stampa_detta(x), in_linea(x.get("testo")), smentisce, x.get("trovato"), x.get("chi"), x.get("quando"))) + " |"]
    elif not persi:
        con, senza = rilettura.con_il_compito(ha_riletto)
        L += ["Nessuno dichiarato. Non vuol dire che non ce ne siano: " + ("chi rilegge propone quelli che incontra, e non li cerca." if con and not senza else
                                                                          f"chi rilegge propone quelli che incontra, e non li cerca; e chi ha riletto {senza} paragrafi su {con + senza} non aveva il compito di proporli." if con else
                                                                          "chi ha riletto questo testo non aveva il compito di proporli." if senza else "il programma non li cerca.")]
    if persi:   # se non lo si dice, li' il testo puo' essere diverso dal PDF e nessuno sa perche'
        uno = len(persi) == 1
        L += [*([""] if dell_autore else []), f"**Da guardare:** {'questo refuso approvato' if uno else 'questi refusi approvati'} nel testo di adesso non si {'ritrova' if uno else 'ritrovano'}, perché quel posto è cambiato "
              "ancora o il programma non sa dove sia finito: " + "; ".join(f"p. {x.get('pagina')}, «{cella(in_linea(x.get('stampa') or x.get('era')))}» corretto in «{cella(in_linea(x.get('testo')))}», approvato da "
                                                                           f"{x.get('chi')} il {x.get('quando')}" for x in persi) + "."]
    if spazi:
        L += ["", f"In {spazi} {'posto' if spazi == 1 else 'posti'} il PDF porta uno spazio prima di una virgola o di un punto, e una regola fissa lo ha tolto."]
    L += [""]

    # la «l» stampata al posto di una cifra, se il testo la corregge, sta fra i refusi, e non si dice due volte
    fra_i_refusi = {x.get("riga") for x in dell_autore if x["trovato"] == refusi.LA_REGOLA}
    decisi = [r for r in righe if (r.get("esito") or "").strip() and r.get("id") not in fra_i_refusi]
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

    cambi = [(r, c) for r in riscrivi.valide(raw, suf) for c in r.get("cambi", [])]
    con_la_persona, a_mano = ([x for x in cambi if (x[0].get("chi") == A_MANO) == da_se] for da_se in (False, True))
    if con_la_persona:
        L += ["## Il testo riscritto con la persona", "",
              "Ogni riga è un paragrafo corretto durante il controllo: la persona ha visto il testo di prima e quello di "
              "dopo, con la pagina del PDF, e ha approvato quello di dopo.", "",
              "| Pagina | Prima | Dopo | Chi | Quando | Differenze dal PDF che la persona ha tenuto |", "|---|---|---|---|---|---|"]
        L += ["| " + " | ".join(cella(x) for x in (c.get("dove"), *prima_e_dopo(c), r.get("chi"),
                                                     str(r.get("quando") or "")[:10], " ".join((r.get("tenuti") or {}).values()))) + " |"
              for r, c in con_la_persona]
        L += [""]
    if a_mano:
        L += ["## Il testo cambiato a mano nel file", "",
              "Ogni riga è un paragrafo che qualcuno ha cambiato nel file, fuori dal controllo, e che il programma ha trovato già "
              "cambiato: qui nessuno lo ha visto con la pagina del PDF accanto, e nessuno lo ha approvato.", "",
              "| Pagina | Prima | Dopo | Trovato il |", "|---|---|---|---|"]
        L += ["| " + " | ".join(cella(x) for x in (c.get("dove"), *prima_e_dopo(c), str(r.get("quando") or "")[:10])) + " |" for r, c in a_mano]
        L += [""]

    ril = stato.get("rilettura") or {}
    if ril.get("letti") or ril.get("aspettano_l_altro"):
        in_attesa, da_uno = min(ril.get("da_chiedere", 0), ril["paragrafi"] - ril["letti"]), ril.get("aspettano_l_altro", 0)
        mancano = [f"{n} {x}" for n, x in ((ril["paragrafi"] - ril["letti"] - in_attesa - da_uno, "da rileggere sulle pagine"), (da_uno, "letti da un lettore solo, che aspettano l'altro"),
                                           (in_attesa, "con una correzione, o un dubbio, che aspetta la persona")) if n > 0]
        # un documento chiuso da una versione di prima si contentava di un lettore: si dice, perche' una lettura sola perde piu' errori di due
        soli, della_persona = ril.get("letti_da_uno", 0), ril["letti"] - ril.get("dall_assistente", ril["letti"])
        nomi, tutti, uno = ril.get("modelli") or [], ril.get("viste_da_tutti", 0), ril.get("viste_da_uno", 0)
        due = len(nomi) > 1 and ril["letti"] - della_persona > soli
        da_chi = (("due lettori di modelli diversi" if due else "un lettore") + (f" ({', '.join(nomi)})" if nomi else "") + (
                  ", che non sapevano che cosa avessero detto le altre letture né l'uno dell'altro" if due else ", che non sapeva che cosa avessero detto le altre letture")
                  + (f", salvo {della_persona} che ha letto una persona, approvandone il testo" if della_persona else ""))
        if della_persona == ril["letti"]:
            da_chi = "una persona, che ne ha approvato il testo"
        L += ["## La rilettura del testo sulle pagine", "",
              (f"**La rilettura non è finita: dei {ril['paragrafi']} paragrafi ne mancano {ril['paragrafi'] - ril['letti']}**: {'; '.join(mancano)}. " if mancano else "")
              + (f"{'Gli altri sono stati riletti' if mancano else 'Ogni paragrafo è stato riletto'}, sull'immagine della pagina, da {da_chi}. " if ril["letti"] else "")
              + (f"Delle correzioni dei lettori, {tutti} le hanno viste tutti e due e {uno} uno solo. " if due and (tutti or uno) else "")
              + (f"**{soli} paragrafi su {ril['paragrafi']} li ha letti un lettore solo**: il documento è arrivato a «verificato» quando ne bastava uno, e lì un errore "
                 f"sfuggito a lui non l'ha cercato nessun altro. " if soli else "")
              + ("Le correzioni della rilettura le ha viste una persona, con il "
                 "prima, il dopo e il perché, e sono entrate con il suo sì: stanno sopra, fra i paragrafi riscritti. " if ril.get("corretti") else "")
              + "Ciò che alla rilettura è sfuggito, e che nessun'altra lettura ha visto diverso, può essere rimasto.", ""]
    if ril.get("letti") and not any((r.get("esito") or "").strip() for r in campione):
        campione = None   # il testo e' letto per intero, e di un campione a caso nessuno ha avuto bisogno
    elif any(r.get("chi") == persona.ASSISTENTE for r in campione):
        L += ["## Il campione", "",
              "Voci che la verifica aveva dato per buone, estratte a caso e riguardate per misurare quanto ci si può fidare "
              "del resto. Le guarda l'assistente, un modello, sul ritaglio della pagina, senza sapere che cosa le altre "
              "letture hanno detto; quelle su cui ha un dubbio le decide una persona. La colonna «Chi» dice chi ha "
              "guardato ogni voce.", ""]
    else:
        L += ["## Il campione rivisto da una persona", "",
              "Voci che la verifica aveva dato per buone, estratte a caso e guardate da una persona per misurare quanto "
              "ci si può fidare del resto.", ""]
    if any((r.get("tipo") or "") == TIPO_GIUDICI for r in campione or []):
        L += ["Le voci «chiusura dei giudici» sono punti che i giudici hanno chiuso senza che una persona li vedesse: "
              "il testo è quello che hanno fatto entrare nel .md, o che hanno confermato.", ""]
    if campione:
        L += ["| Pagina | Tipo | Esito | Chi | Quando | Nota |", "|---|---|---|---|---|---|"]
        L += ["| " + " | ".join(cella(x) for x in (r.get("pagina"), r.get("tipo"), r.get("esito") or "da rivedere",
                                                     r.get("chi"), r.get("quando"), nota_del_campione(r))) + " |"
              for r in campione]
    elif campione is not None:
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
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()

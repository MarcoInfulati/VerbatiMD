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
import certificato as F  # noqa: E402
import persona  # noqa: E402
import riscrivi  # noqa: E402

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
    diceva = F.riga_di_uno_verificato(cart / "certificato.md")
    non_vale = "**Questo certificato non vale finché il documento non è verificato:**"
    (raw / "stato-verifica.json").write_text(json.dumps({**json.loads((raw / "stato-verifica.json").read_text(encoding="utf-8")), "riga": "verificato il 2026-11-28 da Bea Rossi" + F.ACCANTO + "2 punti"}), encoding="utf-8")
    lancia(pdf)
    di_uno = (cart / "certificato.md").read_text(encoding="utf-8")
    esito("il certificato di un documento che non e' verificato dice che non vale finche' non lo e', e da un certificato gia' scritto si rilegge la riga con cui lo era, senza "
          "cio' che una verifica successiva ha trovato", non_vale in testo and non_vale not in di_uno and diceva == "" == F.riga_di_uno_verificato(cart / "manca.md")
          and F.riga_di_uno_verificato(cart / "certificato.md") == "verificato il 2026-11-28 da Bea Rossi", testo[:700] + di_uno[:700])
    chiede = F.da_guardare({"punti_aperti": 2, "simboli_da_confermare": 1, "rilettura": {"da_chiedere": 4}}), F.da_guardare({"punti_aperti": 0, "rilettura": {"paragrafi": 3}}), F.da_guardare({})
    esito("cio' che uno stato ha da chiedere alla persona si dice in poche parole, e niente se non ha niente", chiede == ("2 punti, 1 simboli da confermare, 4 correzioni della rilettura", "", ""), chiede)
    (raw / "stato-verifica.json").write_text(json.dumps({**json.loads((raw / "stato-verifica.json").read_text(encoding="utf-8")), "riga": "in corso (2026-11-27): 1 punti da guardare"}), encoding="utf-8")
    esito("il certificato dice «chiusura dei giudici» della voce del campione che viene dai giudici, e una riga dice "
          "che cosa vuol dire",
          "| 4 | chiusura dei giudici | ok | Bea Rossi |" in testo
          and "Le voci «chiusura dei giudici» sono punti che i giudici hanno chiuso" in testo, testo)
    esito("una voce del campione giudicata «ok» dopo una richiesta non porta nella nota la risposta di prima",
          "| 6 | frase | ok | Bea Rossi | 2026-11-28 | — |" in testo and "risposta di prima" not in testo, testo)
    esito("un campione guardato da una persona sola lo dice di una persona", "| Campione rivisto da una persona | 1 di 1, 0 errori |"
          in testo and "## Il campione rivisto da una persona" in testo, testo)
    campi_c = ["id", "tipo", "pagina", "riga", "nel_md", "esito", "chi", "quando", "commento"]
    scrivi(raw / "campione.csv", campi_c, [
        {"id": "C1", "tipo": "frase", "pagina": "2", "nel_md": "Una frase.", "esito": "ok", "chi": persona.ASSISTENTE, "quando": "2026-11-27"},
        {"id": "C2", "tipo": "frase", "pagina": "4", "nel_md": "Un'altra.", "esito": "ok", "chi": "Bea Rossi", "quando": "2026-11-28"}])
    stato = json.loads((raw / "stato-verifica.json").read_text(encoding="utf-8"))
    stato["campione"] = {"estratti": 2, "rivisti": 2, "errori": 0, "dall_assistente": 1}
    (raw / "stato-verifica.json").write_text(json.dumps(stato), encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    esito("di un campione guardato dall'assistente il certificato dice quante voci ha guardato lui e quante una persona, voce per "
          "voce, con chi l'ha decisa; e non lo dice rivisto da una persona",
          rc == 0 and "| Campione rivisto | 2 di 2 (1 dall'assistente, 1 da una persona), 0 errori |" in testo
          and "| 2 | frase | ok | assistente | 2026-11-27 | — |" in testo
          and "| 4 | frase | ok | Bea Rossi | 2026-11-28 | — |" in testo
          and "Le guarda l'assistente, un modello" in testo and "rivisto da una persona" not in testo, testo)
    scrivi(raw / "campione.csv", campi_c, [])
    stato["campione"] = {"estratti": 0, "rivisti": 0, "errori": 0}
    due = ["claude-opus-5-6", "claude-sonnet-5-6"]
    stato["rilettura"] = {"paragrafi": 40, "letti": 40, "da_chiedere": 0, "dall_assistente": 33, "corretti": 7, "modelli": due, "letture": 2, "viste_da_tutti": 5, "viste_da_uno": 2}
    (raw / "stato-verifica.json").write_text(json.dumps(stato), encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    esito("di un testo riletto il certificato dice che ogni paragrafo lo hanno letto due lettori di modelli diversi, quali, o una persona, quante correzioni ha visto uno solo, e che "
          "cosa puo' essere rimasto; di un campione che non c'e' non parla",
          rc == 0 and "| Paragrafi riletti sulle pagine | 40 di 40 (33 dall'assistente, 7 da una persona), 7 corretti |" in testo
          and "## La rilettura del testo sulle pagine" in testo and "può essere rimasto" in testo
          and "ampione" not in testo and "Ogni paragrafo è stato riletto, sull'immagine della pagina, da due lettori di modelli diversi (claude-opus-5-6, claude-sonnet-5-6), che non sapevano che "
          "cosa avessero detto le altre letture né l'uno dell'altro, salvo 7 che ha letto una persona, approvandone il testo. Delle correzioni dei lettori, 5 le hanno viste tutti e due e 2 uno solo. " in testo and "Le correzioni della rilettura le ha viste una persona" in testo, testo)
    # il certificato scritto prima della fine, e quello di un testo in cui non c'era niente da correggere
    parziali = []
    for conti in ({"paragrafi": 3, "letti": 1}, {"paragrafi": 9, "letti": 3, "da_chiedere": 3, "aspettano_l_altro": 2}, {"paragrafi": 3, "letti": 3, "da_chiedere": 0}, {"paragrafi": 3, "letti": 0, "aspettano_l_altro": 3}):
        (raw / "stato-verifica.json").write_text(json.dumps(
            {**stato, "rilettura": {"da_chiedere": 0, "dall_assistente": conti["letti"], "corretti": 0, "modelli": due, "letture": 2, **conti}}), encoding="utf-8")
        lancia(pdf)
        parziali.append((cart / "certificato.md").read_text(encoding="utf-8"))
    esito("di un testo riletto in parte il certificato dice quanti paragrafi mancano, quanti ne ha letti un lettore solo e quanti aspettano la persona, e non che ogni paragrafo e' stato riletto",
          "dei 3 paragrafi ne mancano 2**: 2 da rileggere sulle pagine. Gli altri sono stati riletti, sull'immagine" in parziali[0] and "| 1 di 3 " in parziali[0]
          and "dei 9 paragrafi ne mancano 6**: 1 da rileggere sulle pagine; 2 letti da un lettore solo, che aspettano l'altro; 3 con una correzione, o un dubbio, che aspetta la persona. " in parziali[1]
          and "dei 3 paragrafi ne mancano 3**: 3 letti da un lettore solo, che aspettano l'altro. Ciò che" in parziali[3]
          and all("Ogni paragrafo" not in parziali[k] for k in (0, 1, 3)) and "Ogni paragrafo è stato riletto, sull'immagine" in parziali[2] and "Delle correzioni" not in parziali[2] and "ne mancano" not in parziali[2], parziali)
    esito("se la rilettura non ha corretto niente, il certificato non dice che una persona ne ha visto le correzioni",
          all("Le correzioni della rilettura" not in x and "può essere rimasto" in x for x in parziali), parziali[2])
    (raw / "stato-verifica.json").write_text(json.dumps(stato), encoding="utf-8")
    della_persona = []
    for conti in ({"dall_assistente": 0, "modelli": []}, {"viste_da_tutti": 0, "viste_da_uno": 0}, {"letture": 1, "letti_da_uno": 33, "modelli": due[:1]}):
        (raw / "stato-verifica.json").write_text(json.dumps({**stato, "rilettura": {**stato["rilettura"], **conti}}), encoding="utf-8")
        lancia(pdf)
        della_persona.append((cart / "certificato.md").read_text(encoding="utf-8"))
    esito("di un testo approvato tutto dalla persona il certificato non nomina lettori, e senza correzioni non le conta; di uno che ha letto un lettore solo non ne dice due",
          "sull'immagine della pagina, da una persona, che ne ha approvato il testo. " in della_persona[0] and "due lettori" in della_persona[1]
          and all("Delle correzioni dei lettori" not in x for x in della_persona) and "da un lettore (claude-opus-5-6), che non sapeva" in della_persona[2]
          and "**33 paragrafi su 40 li ha letti un lettore solo**" in della_persona[2] and "due lettori" not in della_persona[2], della_persona)
    (raw / "stato-verifica.json").write_text(json.dumps(
        {**stato, "rilettura": {**stato["rilettura"], "letture": 1, "letti_da_uno": 6}}), encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    esito("se una parte del testo l'ha letta un lettore solo, in un documento chiuso quando ne bastava uno, il certificato lo dice, con quanti paragrafi sono", rc == 0
          and "**6 paragrafi su 40 li ha letti un lettore solo**: il documento è arrivato a «verificato» quando ne bastava uno" in testo, testo)
    descritto, di_prima = F.impronta_descritta(cart / "certificato.md"), md.read_text(encoding="utf-8")
    md.write_text("Il testo corretto dopo.\n", encoding="utf-8")
    esito("l'impronta del testo che un certificato descrive si rilegge dal certificato, e dopo una correzione non e' piu' quella del .md; di un certificato "
          "che non c'e' non ce n'e'", descritto == impronta != F.impronta_testo(md) and F.impronta_descritta(cart / "manca.md") == "", descritto)
    md.write_text(di_prima, encoding="utf-8")
    # i paragrafi riscritti con la persona: il certificato porta cio' che la pagina stampa, e cio' che il .md le aggiunge lo dice a parole
    ritaglio = "image from the original PDF](formulas/p004-eq02.png)"
    (raw / "riscritture.json").write_text(json.dumps({"fonte_dal": "2026-11-29", "riscritture": [
        {"n": 1, "chi": "Bea Rossi", "quando": "2026-11-29T10:00:00", "voci": [], "tenuti": {"P9": "Nel PDF c'è «o», nel .md «0»."}, "cambi": [
            {"dove": "pagina 7", "prima": ["$$\nx = 1\n$$", f"[{ritaglio}", "(8)"], "dopo": ["$$\nx = 1 \\tag{8}\n$$", f"[(8): {ritaglio}"]},
            {"dove": "pagina 1", "prima": ["> $^{*}$ Una nota, 1 errore."], "dopo": ["> $^{*}$ Una nota corretta."]},
            {"dove": "pagina 4", "prima": ["Testo."], "dopo": ["![Figure 3](figures/p004-fig01.png)", "Testo."]},
            {"dove": "pagina 5", "prima": [f"[{ritaglio}"], "dopo": [f"[(9): {ritaglio}"]}]}]}), encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    riscritti = testo.split("## Il testo riscritto con la persona", 1)[-1].split(chr(10) + "## ", 1)[0]
    esito("dei paragrafi riscritti con la persona il certificato porta il testo che la pagina stampa, senza il segno di una nota e senza il "
          "collegamento al ritaglio di una formula; un'immagine che entra, e un cambio che la pagina non mostra, li dice a parole",
          rc == 0 and "| pagina 7 | $$ x = 1 $$ ¶ (8) | $$ x = 1 \\tag{8} $$ | Bea Rossi | 2026-11-29 | Nel PDF c'è «o», nel .md «0». |" in riscritti
          and "| pagina 1 | $^{*}$ Una nota, 1 errore. | $^{*}$ Una nota corretta. |" in riscritti
          and "| pagina 4 | Testo. | Il testo della pagina non cambia. Entra l'immagine «Figure 3». |" in riscritti
          and "| pagina 5 | — | Il testo della pagina non cambia. Nel .md cambia ciò che la pagina non stampa: il collegamento al ritaglio" in riscritti
          and "](" not in riscritti and "| > " not in riscritti, out + riscritti)
    # i refusi dell'autore: quello di una riscrittura, la «l» dentro un numero, che il registro porta gia', e gli spazi che porta anche il PDF
    senza_refusi = testo
    dati_, reg_ = json.loads((raw / "riscritture.json").read_text(encoding="utf-8")), (raw / "registro.csv").read_bytes()
    dati_["riscritture"][0]["refusi"] = [{"pagina": 11, "stampa": "$p = r_o$", "testo": "$p = r_0$", "smentisce": "la stessa frase dice «the distance r₀»", "trovato": "la rilettura (un-modello)", "nel_pdf": True},
                                         {"pagina": 7, "stampa": "", "era": "teh", "testo": "the", "smentisce": "la parola non esiste", "trovato": "la persona, nel controllo", "nel_pdf": False, "passo_non_ritrovato": True,
                                          "dichiarato": {"chi": "Ada Neri", "quando": "2026-12-01T10:00:00"}}]
    di_prima_, scritte_ = (raw / "riscritture.json").read_text(encoding="utf-8"), json.dumps(dati_)
    (raw / "riscritture.json").write_text(scritte_, encoding="utf-8")
    scrivi(raw / "registro.csv", persona.CAMPI_REGISTRO, [
        dict(vuota, id="L1", stato="visto", tipo="refuso dell'originale", pagina="3", esito="originale", chi="regola generale: la l dentro un numero", quando="2026-11-27", pdf="Il testo con 100 beads",
             nota="il libro stampa «l00» con la lettera l al posto della cifra 1: vale «100» (regola generale: la l dentro un numero)"),
        dict(vuota, id="L2", stato="visto", tipo="refuso dell'originale", pagina="3", esito="originale", chi="regola generale: la l dentro un numero", quando="2026-11-27", pdf="Vol. 124 della rivista",
             nota="il libro stampa «l24» con la lettera l al posto della cifra 1: vale «124» (regola generale: la l dentro un numero)"),
        dict(vuota, id="S1", stato="corretto", tipo="spazio prima della virgola o del punto", pagina="4", esito="correggi", prima="gel , it", dopo="gel, it", pdf="of the gel , it is", chi="regola fissa")])
    di_prima_md = md.read_text(encoding="utf-8")
    md.write_text(di_prima_md.rstrip() + "\n\nIl testo con 100 beads, the ratio $p = r_0$.\n", encoding="utf-8")
    rc, out = lancia(pdf)
    md.write_text(di_prima_md, encoding="utf-8")
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    dei_refusi, decisi_ = (testo.split(f"## {x}", 1)[-1].split(chr(10) + "## ", 1)[0] for x in ("I refusi dell'autore, corretti nel testo", "Le decisioni, punto per punto"))
    esito("il certificato dichiara i refusi dell'autore in una parte sua, una riga ciascuno, e quanti sono nella sintesi: che cosa stampa il PDF, o che il programma lì non la sa leggere, che cosa dice il testo, che cosa lo smentisce, chi l'ha trovato e chi l'ha approvato; "
          "la «l» dentro un numero sta fra loro se il testo porta la cifra, e se no fra le decisioni", rc == 0 and "| Refusi dell'autore corretti nel testo | 3 |" in testo and "diverso dal PDF di proposito" in dei_refusi
          and "| 11 | $p = r_o$ | $p = r_0$ | la stessa frase dice «the distance r₀» | la rilettura (un-modello) | Bea Rossi | 2026-11-29 |" in dei_refusi
          and "| 7 | il programma lì non la sa leggere; il testo di prima aveva «teh» | the | la parola non esiste; il passo citato il programma non lo ritrova nel documento; che la pagina stampi così lo dice chi l'ha guardata; dichiarato refuso da Ada Neri il 2026-12-01 |" in dei_refusi and "| 3 | l00 | 100 |" in dei_refusi
          and "In 1 posto il PDF porta uno spazio prima di una virgola" in dei_refusi and "l00" not in decisi_ and "l24" not in dei_refusi and decisi_.count("refuso dell'originale") == 1 and "gel , it" in decisi_, out + dei_refusi + decisi_)
    # uno approvato che nel testo non si ritrova: il certificato lo dice, da solo o accanto agli altri, e non dice che nessuno ne ha dichiarati
    SMARRITO = {"pagina": 5, "stampa": "absorb|tion", "testo": "absorption", "smentisce": "la parola non esiste", "trovato": "la persona, nel controllo", "nel_pdf": True,
                "posto": {"blocco": 1, "paragrafo": "The absorption is fast.", "da": 4, "a": 14, "stampato": "absorbtion"}}
    TROVATO, smarriti = dict(SMARRITO, pagina=6, stampa="Tetso", testo="Testo", posto={"blocco": 0, "paragrafo": "Testo.", "da": 0, "a": 5, "stampato": "Tetso"}), []
    for refusi_, testo_ in (([SMARRITO], "Testo.\n"), ([SMARRITO, TROVATO], "Testo.\n"), ([SMARRITO, dict(SMARRITO, pagina=8)], "Testo.\n"), ([SMARRITO], "Testo.\n\nThe absorbtion is fast.\n")):
        dati_["riscritture"] = [{"n": 1, "chi": "Bea Rossi", "quando": "2026-11-29T10:00:00", "cambi": [], "refusi": refusi_}]
        (raw / "riscritture.json").write_text(json.dumps(dati_), encoding="utf-8")
        md.write_text(testo_, encoding="utf-8")
        lancia(pdf)
        c_ = (cart / "certificato.md").read_text(encoding="utf-8").split("## Le decisioni")[0]
        smarriti.append((next(r.split(" | ", 1)[1].rstrip(" |") for r in c_.splitlines() if r.startswith("| Refusi dell'autore")), c_.count("**Da guardare:**"), c_.count("Nessuno dichiarato"), c_.count("| 6 | Tetso | Testo |"),
                         "p. 5, «absorb\\|tion» corretto in «absorption», approvato da Bea Rossi il 2026-11-29" in c_))
    md.write_text(di_prima_md, encoding="utf-8")
    esito("un refuso approvato che nel testo di adesso non si ritrova il certificato lo dice, con chi l'aveva approvato, nella sintesi e fra i refusi; di uno rimesso com'era stampato non c'e' niente da dire", smarriti == [
        ("1 da guardare, che nel testo di adesso non si ritrova", 1, 0, 0, True), ("1, e 1 da guardare, che nel testo di adesso non si ritrova", 1, 0, 1, True), ("2 da guardare, che nel testo di adesso non si ritrovano", 1, 0, 0, True), ("nessuno dichiarato", 0, 1, 0, False)], smarriti)
    # chi ha riletto con le istruzioni di una versione di prima non aveva il compito di proporli
    di_chi_ = []
    (raw / "riscritture.json").write_text(di_prima_, encoding="utf-8")
    (raw / "registro.csv").write_bytes(reg_)
    esito("una formula che nel testo sta a parte si dice in linea in una cella, senza il suo numero; ogni altro testo com'e'", [F.in_linea(x) for x in ("$$\n\\eta = K \\gamma^{n-1}\n\\tag{9}\n$$", "$$ E = m c^{2} $$", "$r_{0}$", "teh", "", None, "$$")]
          == ["$\\eta = K \\gamma^{n-1}$", "$E = m c^{2}$", "$r_{0}$", "teh", "", "", "$$"], [F.in_linea("$$\n\\eta = K \\gamma^{n-1}\n\\tag{9}\n$$")])
    CON_, SENZA_ = {"letture": 2, "compito": "refusi"}, {"letture": 2}
    for dati_ in ({"letti": {"x": SENZA_}, "proposte": []}, {"letti": {"x": CON_}, "proposte": []}, {"letti": {"x": CON_, "y": SENZA_, "z": {"chi": "Ada Neri"}}, "proposte": [{"codice": "t:q", "stato": "approvata", "letture": 2}]}):
        (raw / "rilettura.json").write_text(json.dumps(dati_), encoding="utf-8")
        lancia(pdf)
        di_chi_.append((cart / "certificato.md").read_text(encoding="utf-8"))
    (raw / "rilettura.json").unlink()
    esito("... e dice se chi ha riletto aveva il compito di proporli, o quanti paragrafi ha riletto chi non l'aveva", "non aveva il compito di proporli" in di_chi_[0] and "propone quelli che incontra, e non li cerca." in di_chi_[1] and "chi ha riletto 2 paragrafi su 3 non aveva il compito di proporli" in di_chi_[2] and "il programma non li cerca" in senza_refusi, [x[-900:] for x in di_chi_])
    esito("... e se non ce ne sono dice che nessuno ne ha trovati, che non vuol dire che non ci siano", "| Refusi dell'autore corretti nel testo | nessuno dichiarato |" in senza_refusi
          and "Non vuol dire che non ce ne siano" in senza_refusi and "uno spazio prima di una virgola" not in senza_refusi, senza_refusi[:1500])
    (raw / "riscritture.json").write_text(di_prima_, encoding="utf-8")
    (raw / "registro.csv").write_bytes(reg_)
    # un paragrafo cambiato a mano nel file, trovato da riscrivi.py: non l'ha approvato nessuno
    (raw / "mappa.json").write_text(json.dumps({"elementi": [{"tipo": "testo", "fonti": [{"p": 2, "bbox": [0, 0, 1, 1]}]}]}), encoding="utf-8")
    riscrivi.testo_noto(raw, "").write_text(md.read_text(encoding="utf-8"), encoding="utf-8")
    md.write_text("Il testo cambiato con un editor.\n", encoding="utf-8")
    trovata = riscrivi.riallinea(cart, raw, "", md.name)
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    con_lei, a_mano = (testo.split(f"## {x}", 1)[-1].split(chr(10) + "## ", 1)[0] if f"## {x}" in testo else "" for x in ("Il testo riscritto con la persona", "Il testo cambiato a mano nel file"))
    (raw / "riscritture.json").write_text(json.dumps({**(dati := json.loads((raw / "riscritture.json").read_text(encoding="utf-8"))),
                                                      "riscritture": [r for r in dati["riscritture"] if r["chi"] != "Bea Rossi"]}), encoding="utf-8")
    lancia(pdf)
    esito("un paragrafo cambiato a mano nel file sta a parte, e il certificato non lo dice visto ne' approvato da nessuno; senza paragrafi approvati, di quelli non parla",
          rc == 0 and trovata and "| pagina 3 | Il testo con 200 μm, e ΔT represents. | Il testo cambiato con un editor. |" in a_mano and "nessuno lo ha approvato" in a_mano
          and "con un editor" not in con_lei and "| pagina 7 |" in con_lei and "| pagina 7 |" not in a_mano
          and "Il testo riscritto con la persona" not in (cart / "certificato.md").read_text(encoding="utf-8"), out + con_lei + a_mano)
    md.write_text("Il testo cambiato.\n", encoding="utf-8")
    rc, out = lancia(pdf)
    testo = (cart / "certificato.md").read_text(encoding="utf-8")
    esito("con il .md cambiato dopo la verifica il certificato lo dice in testa", rc == 0
          and "lo stato è stato calcolato su un altro testo" in testo, testo[:600])

print(f"PROVE DI CERTIFICATO: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

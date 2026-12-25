#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di consegna.py: che cosa esce in _OUT, che cosa del testo non cambia, e che cosa si dice.

Perche' esiste. La consegna e' l'ultimo passo, quello che chi riceve il documento legge: un collegamento
che punta a un file che non c'e', una figura dimenticata, un carattere cambiato nel testo o un certificato
che non vale per il testo consegnato si vedono solo li', quando il lavoro e' finito e la cartella di
lavoro puo' essere stata svuotata. Ogni prova costruisce una cartella di lavoro finta, consegna, e guarda
che cosa c'e' nella cartella di consegna, byte per byte dove conta.

Che cosa prova: i collegamenti alle figure riscritti e quelli dei ritagli tolti; il testo che non cambia,
confrontato a byte; i recinti di codice, dove non si tocca niente; il collegamento al testo in index.md;
il certificato che dichiara il testo consegnato; le figure che mancano e gli altri avvisi; il PDF preso
per contenuto e non per nome; cio' che una consegna di prima ha lasciato e che non vale piu'; le fini riga;
il segno NON-VERIFICATO.md accanto a un testo che la verifica non dichiara verificato, e che esce quando lo e'.

Uso:  python -I prova_consegna.py        esce con 1 se una prova non passa
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import consegna  # noqa: E402

ESITI = []
TEMP = tempfile.TemporaryDirectory()
T = Path(TEMP.name).resolve()
NL = chr(10)


def esito(nome, quale, detto=""):
    """quale e' un valore o una funzione senza argomenti: una funzione che si rompe non ferma il giro, e
    la prova dice FALLA con l'errore, perche' chi legge deve sapere quale prova e' caduta."""
    try:
        bene = quale() if callable(quale) else quale
        errore = ""
    except BaseException as e:  # noqa: BLE001 - una prova che si rompe e' una prova che non passa
        bene, errore = False, f"{type(e).__name__}: {e}"
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLA ") + nome)
    if not bene:
        if errore:
            print("      si e' rotta: " + errore)
        if detto:
            print("      " + str(detto() if callable(detto) else detto).strip().replace(NL, NL + "      "))


VERIFICATO = "verificato il 2026-11-29 da Una Persona"


def stato(c, md, riga):
    """Lo stato della verifica di un testo, come la verifica lo scrive: la riga e i conti."""
    f = c / "_raw" / ("stato-verifica.json" if md == "testo.md" else f"stato-verifica-{Path(md).stem}.json")
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps({"riga": riga, "punti_aperti": 0 if riga.startswith("verificato") else 19}), encoding="utf-8")


def documento(nome, testo=None, figure=(), formule=(), certificato=None, pdf=None, altri=(), stati=None):
    """Una cartella di lavoro finta: il PDF, il testo, i ritagli, e quello che si vuole in piu'. stati da' la riga
    dello stato della verifica di ogni testo; per difetto il testo e' verificato, perche' le prove che non
    guardano il segno di un testo non verificato non lo trovino fra i file."""
    c = T / nome / nome
    c.mkdir(parents=True)
    if stati is None:
        stati = {"testo.md": VERIFICATO}
    for md, riga in stati.items():
        stato(c, md, riga)
    (c / (pdf or f"{nome}.pdf")).write_bytes(("%PDF-1.4" + NL + nome).encode("ascii"))
    if testo is not None:
        scrivi_prova(c / "testo.md", testo)
    for f in figure:
        (c / "figures").mkdir(exist_ok=True)
        (c / "figures" / f).write_bytes(b"PNG" + f.encode("ascii"))
    for f in formule:
        (c / "formulas").mkdir(exist_ok=True)
        (c / "formulas" / f).write_bytes(b"PNG" + f.encode("ascii"))
    if certificato is not None:
        scrivi_prova(c / "certificato.md", certificato)
    for nome_file, contenuto in altri:
        scrivi_prova(c / nome_file, contenuto)
    return c


def scrivi_prova(f, testo):
    """Scrive come il prodotto scrive: UTF-8, fini riga non tradotte."""
    with open(f, "w", encoding="utf-8", newline="") as apri:
        apri.write(testo)


def impronta(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def prendi_errore(cartella, uscita):
    """L'eccezione che la consegna solleva, per la prova che la vuole leggere."""
    try:
        consegna.consegna(cartella, uscita)
    except (OSError, ValueError) as e:
        return e
    return None


# ---- il caso ordinario: il testo, le figure, il PDF, il certificato
testo = NL.join([
    "# Un titolo",
    "",
    "Una frase che non deve cambiare, con un segno −, un pedice ₂ e due spazi  dentro.",
    "",
    "![Fig. 1: la ruota](figures/p001-fig01.png)",
    "",
    "$$E = mc^2$$",
    "",
    "[(1): immagine dal PDF originale](formulas/p001-eq01.png)",
    "",
    "| a | b |",
    "|---|---|",
    "| 1 | 2 |",
    "",
    "[Tab. 1: immagine dal PDF originale](tables/p002-tab01.png)",
    "",
    "Dentro il recinto non si tocca niente:",
    "",
    "```",
    "![Fig. 9](figures/p009-fig09.png)",
    "[(9): immagine dal PDF originale](formulas/p009-eq09.png)",
    "```",
    "",
    "Ultima riga.",
    "",
])
c = documento("uno", testo, figure=("p001-fig01.png", "p004-fig04.png"), formule=("p001-eq01.png",),
              certificato="# Certificato" + NL + "- **Testo:** `testo.md`, SHA-256 del testo `vecchia`" + NL,
              altri=[("index.md", "# Scheda" + NL + "- Testo: [testo.md](testo.md)" + NL)])
fuori, avvisi = consegna.consegna(c, T / "uno" / "_OUT")
uscito = consegna.leggi(fuori / "uno.md")

esito("il collegamento di una figura passa a <nome>_file/, e la figura si copia accanto al testo",
      lambda: "![Fig. 1: la ruota](uno_file/p001-fig01.png)" in uscito
      and (fuori / "uno_file" / "p001-fig01.png").exists(), lambda: uscito)

# i soli collegamenti ai ritagli che restano sono quelli citati dentro il recinto, provati sotto
esito("i collegamenti ai ritagli di formule e tabelle escono, e con loro cio' che la riga portava",
      lambda: "p001-eq01.png" not in uscito and "p002-tab01.png" not in uscito
      and "Tab. 1" not in uscito and "$$E = mc^2$$" in uscito and "| 1 | 2 |" in uscito
      and uscito.count("immagine dal PDF originale") == 1, lambda: uscito)

esito("dentro un recinto di codice non si cambia niente: il testo citato resta quello",
      lambda: "![Fig. 9](figures/p009-fig09.png)" in uscito
      and "[(9): immagine dal PDF originale](formulas/p009-eq09.png)" in uscito, lambda: uscito)

esito("una figura che solo un recinto nomina non si copia: nessun .md la mostra",
      lambda: not (fuori / "uno_file" / "p009-fig09.png").exists())

esito("una figura che il testo non mostra non si copia",
      lambda: sorted(x.name for x in (fuori / "uno_file").iterdir()) == ["p001-fig01.png"],
      lambda: sorted(x.name for x in (fuori / "uno_file").iterdir()))

esito("il PDF esce con il nome del documento, e i suoi byte sono quelli",
      lambda: (fuori / "uno.pdf").read_bytes() == ("%PDF-1.4" + NL + "uno").encode("ascii"))

esito("in index.md il collegamento al testo porta al nome che il testo ha in consegna",
      lambda: "[testo.md](uno.md)" in consegna.leggi(fuori / "index.md")
      and "](testo.md)" not in consegna.leggi(fuori / "index.md"),
      lambda: consegna.leggi(fuori / "index.md"))

cert = consegna.leggi(fuori / "certificato.md")
esito("il certificato esce com'era e dichiara in piu' il testo consegnato, con la sua impronta e il perche'",
      lambda: "- **Testo:** `testo.md`, SHA-256 del testo `vecchia`" in cert
      and "## La consegna" in cert and "`uno.md`" in cert
      and impronta(fuori / "uno.md") in cert and "dei byte del file" in cert
      and "non è quella scritta sopra" in cert, lambda: cert)

# il testo che non porta collegamenti non cambia di un byte, e resta alla sua riga
dentro_b = NL.join("" if "](" in r else r for r in testo.split(NL)).encode("utf-8")
fuori_b = NL.join("" if "](" in r else r for r in uscito.split(NL)).encode("utf-8")
esito("il resto del testo non cambia, byte per byte, righe vuote comprese",
      lambda: dentro_b == fuori_b, lambda: repr(dentro_b[:80]) + " != " + repr(fuori_b[:80]))

# il controllo mostra il numero di riga del testo di lavoro, e chi lo cerca lo cerca nella copia consegnata
righe_dentro, righe_fuori = testo.split(NL), uscito.split(NL)
esito("il testo consegnato ha le righe del testo di lavoro: la riga che portava solo il collegamento a un ritaglio "
      "resta come riga vuota, al suo posto",
      lambda: len(righe_fuori) == len(righe_dentro)
      and righe_dentro[8] == "[(1): immagine dal PDF originale](formulas/p001-eq01.png)" and righe_fuori[8] == ""
      and righe_dentro[14] == "[Tab. 1: immagine dal PDF originale](tables/p002-tab01.png)" and righe_fuori[14] == ""
      and righe_fuori[16] == righe_dentro[16] == "Dentro il recinto non si tocca niente:",
      lambda: f"{len(righe_dentro)} righe di lavoro, {len(righe_fuori)} consegnate" + NL + uscito)

esito("nella cartella di consegna non c'e' niente del lavoro",
      lambda: sorted(x.name for x in fuori.iterdir())
      == ["certificato.md", "index.md", "uno.md", "uno.pdf", "uno_file"],
      lambda: sorted(x.name for x in fuori.iterdir()))

esito("il caso ordinario non da' avvisi: un collegamento dentro un recinto chiuso e' testo citato, non un difetto",
      lambda: avvisi == [], lambda: str(avvisi))

# ---- una figura collegata che in figures/ non c'e'
c2 = documento("manca", "# Due" + NL + "![Fig. 2](figures/p002-fig02.png)" + NL)
f2, avvisi2 = consegna.consegna(c2, T / "manca" / "_OUT")
esito("una figura che il .md mostra e che in figures/ non c'e' si dice, e non passa in silenzio",
      lambda: len(avvisi2) == 1 and "p002-fig02.png" in avvisi2[0]
      and "non porta a niente" in avvisi2[0], lambda: str(avvisi2))

# ---- le fini riga non si traducono
c3 = documento("righe", "# Tre" + chr(13) + chr(10) + "una riga" + NL + "due" + chr(13) + "tre" + NL)
f3, _ = consegna.consegna(c3, T / "righe" / "_OUT")
esito("le fini riga del testo restano quelle del file, e non quelle della macchina",
      lambda: (f3 / "righe.md").read_bytes() == ("# Tre" + chr(13) + chr(10) + "una riga" + NL + "due"
                                                 + chr(13) + "tre" + NL).encode("utf-8"),
      lambda: repr((f3 / "righe.md").read_bytes()))

# ---- il PDF si prende per contenuto, non per nome
c4 = documento("tesi", "# Tesi" + NL, pdf="un-altro-nome.pdf")
f4, _ = consegna.consegna(c4, T / "tesi" / "_OUT")
esito("il PDF si prende perche' e' l'unico della cartella, anche se non si chiama come la cartella",
      lambda: (f4 / "tesi.pdf").read_bytes() == ("%PDF-1.4" + NL + "tesi").encode("ascii"))

c5 = documento("due-pdf", "# Due PDF" + NL)
(c5 / "secondo.pdf").write_bytes(b"%PDF-1.4")
esito("una cartella con due PDF si rifiuta, e lo dice",
      lambda: "ci sono 2 PDF" in str(prendi_errore(c5, T / "due-pdf" / "_OUT")))

esito("una cartella del documento che non c'e' si rifiuta e lo dice",
      lambda: "non c'è" in str(prendi_errore(T / "non-c-e", T / "due-pdf" / "_OUT")))

# ---- un libro: ogni sezione con il suo nome, e il certificato di sezione
c6 = documento("libro", None, stati={"01-uno.md": VERIFICATO, "02-due.md": VERIFICATO}, altri=[("index.md", "# Libro" + NL + "[PDF originale](libro.pdf)" + NL),
                                     ("01-uno.md", "# Uno" + NL + "![f](figures/p003-fig01.png)" + NL),
                                     ("02-due.md", "# Due" + NL),
                                     ("certificato-01-uno.md", "# Cert 01" + NL)],
               figure=("p003-fig01.png",))
f6, _ = consegna.consegna(c6, T / "libro" / "_OUT")
esito("di un libro ogni sezione esce con il suo nome, index.md resta index.md, e il certificato di sezione esce",
      lambda: sorted(x.name for x in f6.iterdir())
      == ["01-uno.md", "02-due.md", "certificato-01-uno.md", "index.md", "libro.pdf", "libro_file"]
      and "libro_file/p003-fig01.png" in consegna.leggi(f6 / "01-uno.md")
      and "## La consegna" in consegna.leggi(f6 / "certificato-01-uno.md"),
      lambda: sorted(x.name for x in f6.iterdir()))

# ---- cio' che non vale piu' si toglie
(c6 / "02-due.md").unlink()
scrivi_prova(c6 / "01-uno.md", "# Uno, senza figure" + NL)
f7, avvisi7 = consegna.consegna(c6, T / "libro" / "_OUT")
esito("una figura che nessun .md mostra piu' esce dalla cartella delle figure, che la consegna fa e nomina",
      lambda: not (f7 / "libro_file").exists()
      and (f7 / "01-uno.md").is_file() and (f7 / "libro.pdf").is_file(),
      lambda: sorted(x.name for x in f7.rglob("*")))

esito("una sezione che il lavoro non porta piu' non si cancella dalla consegna: si dice, perche' li' chi "
      "riceve tiene le sue cose",
      lambda: (f7 / "02-due.md").is_file()
      and any("02-due.md" in a and "non viene da questo giro" in a for a in avvisi7), lambda: str(avvisi7))

# un file di chi riceve non si perde
(f7 / "le-mie-note.md").write_bytes(b"le mie note")
f8b, avvisi8b = consegna.consegna(c6, T / "libro" / "_OUT")
esito("un file che chi riceve ha messo in consegna non si cancella, e si dice",
      lambda: (f8b / "le-mie-note.md").read_bytes() == b"le mie note"
      and any("le-mie-note.md" in a for a in avvisi8b), lambda: str(avvisi8b))

# ---- consegnare due volte non cambia niente
prima = {x.name: impronta(x) for x in fuori.iterdir() if x.is_file()}
f8, _ = consegna.consegna(c, T / "uno" / "_OUT")
esito("consegnato due volte, il documento ha gli stessi file con gli stessi byte",
      lambda: f8 == fuori and {x.name: impronta(x) for x in fuori.iterdir() if x.is_file()} == prima)

esito("una consegna finita non lascia file a meta'",
      lambda: not any(x.name.endswith(".parziale") for x in fuori.rglob("*")))

# ---- un documento gia' consegnato che non e' piu' verificato, con lo stesso testo: chi riceve tiene cio' che ha, e legge a che punto e'
c_f = documento("fermo", "# Uno" + NL + "![Fig. 1](figures/p001-fig01.png)" + NL, figure=("p001-fig01.png",), certificato="# Certificato" + NL + "verificato" + NL,
                altri=(("index.md", "# Indice" + NL + "- verificato" + NL),))
f_f, _ = consegna.consegna(c_f, T / "fermo" / "_OUT")


def con_il_testo_fermo():
    suoi, consegnato = ("fermo.md", "fermo.pdf", "fermo_file/p001-fig01.png", "note.md"), impronta(f_f / "fermo.md")
    # ancora com'era: il certificato non ha niente da aggiungere
    consegna.consegna(c_f, T / "fermo" / "_OUT", True)
    intatto = consegna.leggi(f_f / "certificato.md")
    for x in suoi:
        with open(f_f / x, "ab") as f:
            f.write(b"di chi legge")
    com_era = [impronta(f_f / x) for x in suoi]
    stato(c_f, "testo.md", "in corso (2026-11-30): 2 punti da guardare")
    scrivi_prova(c_f / "certificato.md", "# Certificato" + NL + "in corso" + NL)
    scrivi_prova(c_f / "index.md", "# Indice" + NL + "- in corso" + NL)
    _, avvisi_f = consegna.consegna(c_f, T / "fermo" / "_OUT", True)
    dicono = [consegna.leggi(f_f / x) for x in ("certificato.md", "index.md", "NON-VERIFICATO.md")]
    fermi = [impronta(f_f / x) for x in suoi] == com_era and not avvisi_f and all("in corso" in x for x in dicono)
    # il certificato risponde del testo consegnato, e non di quello che chi legge ne ha fatto; anche se il suo di prima non c'e' piu'
    (f_f / "certificato.md").unlink()
    consegna.consegna(c_f, T / "fermo" / "_OUT", True)
    senza = consegna.leggi(f_f / "certificato.md")
    detto = consegnato in intatto and "non lo riguarda" not in intatto and all(consegnato in x and com_era[0] not in x and "non lo riguarda" in x for x in (dicono[0], senza))
    (f_f / "fermo.md").unlink()
    consegna.consegna(c_f, T / "fermo" / "_OUT", True)
    di_nuovo = consegna.leggi(f_f / "certificato.md")
    return fermi and detto and "di chi legge" not in consegna.leggi(f_f / "fermo.md") and consegnato in di_nuovo and "non lo riguarda" not in di_nuovo


esito("con il testo fermo la consegna non tocca il testo, il PDF, le figure e i file di chi riceve, e riscrive il certificato, l'indice e NON-VERIFICATO.md; il certificato porta "
      "l'impronta del testo consegnato, e dice se il file e' cambiato; se il testo manca consegna tutto", con_il_testo_fermo)

# ---- una consegna che si ferma lascia insieme il testo e il certificato di prima, e uno che e' gia' quello non si tocca
c_i = documento("insieme", "# Uno" + NL + "![Fig. 1](figures/p001-fig01.png)" + NL, figure=("p001-fig01.png",), certificato="# Certificato" + NL + "verificato" + NL)
f_i, _ = consegna.consegna(c_i, T / "insieme" / "_OUT")


def che_si_ferma():
    vera, quali, esiti_ = consegna.persona.sostituisci_file, ("insieme.md", "certificato.md", "insieme.pdf", "insieme_file/p001-fig01.png"), []
    scrivi_prova(c_i / "testo.md", "# Uno, corretto" + NL + "![Fig. 1](figures/p001-fig01.png)" + NL)
    scrivi_prova(c_i / "certificato.md", "# Certificato" + NL + "verificato, del testo corretto" + NL)
    prima = [impronta(f_i / x) for x in quali]
    toccati = []

    def tenuto(quale):
        def sostituisci(tmp, f, *a):
            toccati.append(f.name)
            if f.name == quale:
                tmp.unlink()
                raise PermissionError(13, "tenuto aperto", str(f))
            return vera(tmp, f, *a)
        return sostituisci
    for quale in ("insieme.md", "certificato.md", "insieme.pdf"):
        consegna.persona.sostituisci_file = tenuto(quale)
        try:
            consegna.consegna(c_i, T / "insieme" / "_OUT")
            esiti_.append("scritta")
        except PermissionError:
            esiti_.append([impronta(f_i / x) for x in quali] == prima)
        finally:
            consegna.persona.sostituisci_file = vera
    dopo = consegna.leggi(f_i / "certificato.md")
    return esiti_ == [True, True, "scritta"] and not {"insieme.pdf", "p001-fig01.png"} & set(toccati) and "corretto" in consegna.leggi(f_i / "insieme.md") and "del testo corretto" in dopo and impronta(f_i / "insieme.md") in dopo


esito("se il testo o il certificato consegnati non si lasciano scrivere restano quelli di prima tutti e due; il PDF e le figure, che sono gia' quelli, non si riscrivono, e tenerli aperti non ferma niente", che_si_ferma)


def scritto_dalla_consegna():
    """Con il testo fermo, un file che e' cio' che la consegna scrive dal testo di lavoro l'ha scritto lei, anche se il certificato che ha accanto parla d'altro."""
    scrivi_prova(c_i / "testo.md", "# Uno, corretto ancora" + NL)
    scrivi_prova(f_i / "insieme.md", consegna.testo_per_la_consegna(consegna.leggi(c_i / "testo.md"), "insieme")[0])
    consegna.consegna(c_i, T / "insieme" / "_OUT", True)
    dopo = consegna.leggi(f_i / "certificato.md")
    return impronta(f_i / "insieme.md") in dopo and "non lo riguarda" not in dopo


esito("con il testo fermo, un testo consegnato che e' quello di lavoro non si dice cambiato da altri", scritto_dalla_consegna)

# ---- la consegna non finisce dentro i documenti, dove cancellerebbe il lavoro
c7 = documento("dentro", "# Dentro" + NL, stati={}, altri=[("index-righe-tolte.txt", "roba di lavoro" + NL)])
errore_dentro = prendi_errore(c7, c7.parent)
esito("una consegna che finirebbe nella cartella del documento si rifiuta, e il lavoro resta intero",
      lambda: "sono una dentro l'altra" in str(errore_dentro)
      and (c7 / "testo.md").is_file() and (c7 / "index-righe-tolte.txt").is_file()
      and sorted(x.name for x in c7.iterdir()) == ["dentro.pdf", "index-righe-tolte.txt", "testo.md"],
      lambda: f"{errore_dentro} · " + str(sorted(x.name for x in c7.iterdir())))

esito("si rifiuta anche la consegna che sta sotto la cartella del documento",
      lambda: "sono una dentro l'altra" in str(prendi_errore(c7, c7 / "sotto")))

# ---- un recinto di codice aperto e non chiuso si dice
c8 = documento("recinto", "# Recinto" + NL + "```" + NL + "![Fig. 5](figures/p005-fig01.png)" + NL)
f9, avvisi9 = consegna.consegna(c8, T / "recinto" / "_OUT")
esito("un recinto di codice che nessuna riga chiude si dice, con il collegamento che vi resta",
      lambda: len(avvisi9) == 1 and "resta aperto" in avvisi9[0]
      and "figures/p005-fig01.png" in avvisi9[0], lambda: str(avvisi9))

# ---- il certificato non mescola le fini riga
CRLF = chr(13) + chr(10)
c9 = documento("righe-cert", "# Testo" + CRLF, certificato="# Certificato" + CRLF + "- **Testo:** `testo.md`" + CRLF)
f10, _ = consegna.consegna(c9, T / "righe-cert" / "_OUT")
byte_cert = (f10 / "certificato.md").read_bytes()
esito("il certificato consegnato non mescola le fini riga: il paragrafo della consegna prende quelle che ha",
      lambda: NL.encode() not in byte_cert.replace(CRLF.encode(), b"")
      and b"## La consegna" in byte_cert, lambda: repr(byte_cert))

# ---- un certificato il cui testo non c'e' piu'
c10 = documento("cert-orfano", None, certificato="# Certificato" + NL + "- **Testo:** `testo.md`" + NL)
f11, avvisi11 = consegna.consegna(c10, T / "cert-orfano" / "_OUT")
cert11 = consegna.leggi(f11 / "certificato.md")
esito("un certificato che esce senza il testo che certifica si dice, e porta comunque il paragrafo della consegna "
      "con cio' che e' uscito da lui, non con l'impronta di un testo consegnato che non c'e'",
      lambda: len(avvisi11) == 1 and "senza il testo che certifica" in avvisi11[0]
      and "## La consegna" in cert11 and "Da questo certificato sono usciti i collegamenti" in cert11
      and "Testo consegnato" not in cert11, lambda: str(avvisi11) + cert11)

# ---- index.md come pdf2md lo scrive: il rapporto della verifica sta in _raw, che non si consegna
c11 = documento("scheda", "# Testo" + NL, altri=[("index.md", NL.join([
    "# Scheda del documento",
    "",
    "- Text: [testo.md](testo.md)",
    "- Verification: verificato il 3 dicembre ([rapporto](_raw/verifica.md))",
    "- Letture: [la lettura C](_raw/lettura-c.md)",
    "",
]))])
f12, avvisi12 = consegna.consegna(c11, T / "scheda" / "_OUT")
scheda = consegna.leggi(f12 / "index.md")
esito("in index.md il rapporto della verifica, che sta in _raw, esce senza lasciare parentesi vuote",
      lambda: "_raw" not in scheda and "verificato il 3 dicembre" in scheda and "()" not in scheda
      and "- Letture:" not in scheda and "[testo.md](scheda.md)" in scheda, lambda: scheda)

esito("niente resta collegato a un file che in consegna non c'e'",
      lambda: avvisi12 == [], lambda: str(avvisi12))

# ---- un collegamento che nessuna regola prevede si dice
c12 = documento("ignoto", "# Testo" + NL + "Vedi [l'allegato](_allegati/tabella.csv)." + NL)
f13, avvisi13 = consegna.consegna(c12, T / "ignoto" / "_OUT")
esito("un collegamento a un file che la consegna non porta si dice, anche in una forma che nessuna regola prevede",
      lambda: len(avvisi13) == 1 and "_allegati/tabella.csv" in avvisi13[0]
      and "non porta a niente in consegna" in avvisi13[0], lambda: str(avvisi13))

# ---- il certificato come certificato.py lo scrive: la riga dello stato nomina il rapporto in _raw
c13 = documento("cert-raw", "# Testo" + NL, certificato=NL.join([
    "# Certificato di verifica — cert-raw",
    "",
    "- **PDF:** `cert-raw.pdf`, SHA-256 `abc`",
    "- **Testo:** `testo.md`, SHA-256 del testo `def`",
    "- **Stato:** verificato il 2026-11-29 da Una Persona, giudici 3/3 ([rapporto](_raw/verifica.md))",
    "",
]))
f14, avvisi14 = consegna.consegna(c13, T / "cert-raw" / "_OUT")
cert14 = consegna.leggi(f14 / "certificato.md")
esito("nel certificato consegnato il rapporto della verifica, che sta in _raw, non lascia un collegamento rotto, "
      "e il resto delle sue righe non cambia",
      lambda: "_raw" not in cert14.split("## La consegna")[0] and avvisi14 == []
      and "- **Stato:** verificato il 2026-11-29 da Una Persona, giudici 3/3" in cert14
      and "- **PDF:** `cert-raw.pdf`, SHA-256 `abc`" in cert14
      and "- **Testo:** `testo.md`, SHA-256 del testo `def`" in cert14
      and "## La consegna" in cert14, lambda: cert14 + str(avvisi14))

esito("il paragrafo «La consegna» dice ognuna delle differenze fra il testo di lavoro e quello consegnato: le "
      "figure, i ritagli, i rapporti in _raw, le righe e le voci che se ne vanno, e i recinti che non cambiano; e "
      "dice anche cio' che e' uscito dal certificato stesso",
      lambda: all(x in cert14 for x in ("collegamenti alle figure in", "ritagli delle formule e delle tabelle",
                                        "rapporti della verifica in `_raw/`", "è diventata una riga vuota",
                                        "recinto di codice niente è cambiato",
                                        "Da questo certificato sono usciti i collegamenti")), lambda: cert14)

# ---- cio' che il paragrafo afferma del certificato si misura, e non sulle sue parole: ogni forma che il
# certificato perde e' una di quelle che il paragrafo nomina, e cio' che il paragrafo non nomina resta
cert16 = {
    "rapporto in _raw, voce": consegna.certificato_per_la_consegna("- **Rapporto:** [v](_raw/verifica.md)"),
    "rapporto in _raw, riga": consegna.certificato_per_la_consegna("[x](_raw/v.md)"),
    "ritaglio fra parentesi": consegna.certificato_per_la_consegna("- **Prova:** ([ritaglio](figures/a.png))"),
    "formula fra parentesi in una cella": consegna.certificato_per_la_consegna("| a | vedi ([r](formulas/e.png)) |"),
    "figura senza parentesi": consegna.certificato_per_la_consegna("- **Figura:** [f](figures/a.png)"),
    "riga che non porta collegamenti": consegna.certificato_per_la_consegna("- **Stato:** verificato, 0 aperti"),
}
esito("cio' che il paragrafo afferma del certificato e' cio' che il certificato perde: una riga o una voce che "
      "portava solo un rapporto in _raw, o un ritaglio fra parentesi tonde, se ne va; una cella perde il solo "
      "collegamento; di un collegamento a una figura scritto senza parentesi resta il testo, e una riga senza collegamenti resta",
      lambda: cert16 == {"rapporto in _raw, voce": "", "rapporto in _raw, riga": "",
                         "ritaglio fra parentesi": "", "formula fra parentesi in una cella": "| a | vedi |",
                         "figura senza parentesi": "- **Figura:** f",
                         "riga che non porta collegamenti": "- **Stato:** verificato, 0 aperti"},
      lambda: repr(cert16))

# ---- il certificato: dentro un recinto non si cambia niente, e una voce che resterebbe vuota se ne va
cert15 = consegna.certificato_per_la_consegna(NL.join([
    "- **Rapporto:** [verifica](_raw/verifica.md)",
    "- **Stato:** verificato ([rapporto](_raw/verifica.md))",
    "```",
    "[x](_raw/v.md)",
    "```",
]))
esito("nel certificato consegnato un collegamento a _raw dentro un recinto di codice resta com'e', perche' la' il "
      "testo e' citato; e una voce di elenco che non portava altro che quel collegamento se ne va, invece di restare "
      "un'etichetta senza il suo valore",
      lambda: cert15 == NL.join(["- **Stato:** verificato", "```", "[x](_raw/v.md)", "```"]), lambda: repr(cert15))

# ---- nel testo una riga se ne va solo se i collegamenti che escono la lasciano vuota, o ne lasciano un'etichetta:
# una figura riscritta tiene la sua riga, anche in una voce che finisce con i due punti
testo17 = {
    "figura in una voce che finisce con i due punti":
        consegna.testo_per_la_consegna("- ![Fig. 1](figures/a.png) shows the following:", "doc")[:2],
    "voce con una figura e un ritaglio":
        consegna.testo_per_la_consegna("- See: ![F](figures/c.png) [eq: crop](formulas/e.png)", "doc")[:2],
    "ritaglio solo": consegna.testo_per_la_consegna("[eq: crop](formulas/e.png)", "doc")[:2],
    "figura fra parentesi":
        consegna.testo_per_la_consegna("Text (see below) ([Figure 2](figures/b.png)).", "doc")[:2],
    "rapporto fra parentesi": consegna.testo_per_la_consegna("Stato ([rapporto](_raw/verifica.md)).", "doc")[:2],
}
esito("nel testo consegnato una figura riscritta tiene la sua riga, anche fra parentesi tonde, e la sua figura si "
      "copia; una voce con una figura e un ritaglio resta, senza il ritaglio; un ritaglio solo, e un rapporto fra parentesi, escono",
      lambda: testo17 == {
          "figura in una voce che finisce con i due punti":
              ("- ![Fig. 1](doc_file/a.png) shows the following:", {"a.png"}),
          "voce con una figura e un ritaglio": ("- See: ![F](doc_file/c.png) ", {"c.png"}),
          "ritaglio solo": ("", set()),
          "figura fra parentesi": ("Text (see below) ([Figure 2](doc_file/b.png)).", {"b.png"}),
          "rapporto fra parentesi": ("Stato.", set())},
      lambda: repr(testo17))

# ---- cio' che il paragrafo dice del certificato si misura: ogni riga che resta e' quella di lavoro senza i soli
# collegamenti che escono, e una riga che esce non portava altro che quei collegamenti, o la sua etichetta
righe18 = ["- **Stato:** verificato, giudici 3/3 ([rapporto](_raw/verifica.md))", "| a | vedi ([r](formulas/e.png)) |",
           "- **Rapporto:** [v](_raw/verifica.md)", "[x](_raw/v.md)", "- **Figura:** [f](figures/a.png)",
           "- Nota finale: [v](_raw/verifica.md)", "- **Stato:** verificato, 0 aperti"]
uscite18 = [consegna.certificato_per_la_consegna(r) for r in righe18]
esito("nel certificato consegnato ogni riga che resta e' quella di lavoro senza i collegamenti che escono, e una "
      "riga esce solo se non portava altro, o ne restava la sola etichetta, come il paragrafo «La consegna» dice",
      lambda: all(u == consegna.senza_i_collegamenti_al_lavoro(r) if u else
                  consegna.etichetta_sola(consegna.senza_i_collegamenti_al_lavoro(r), r)
                  for r, u in zip(righe18, uscite18))
      and uscite18 == ["- **Stato:** verificato, giudici 3/3", "| a | vedi |", "", "", "- **Figura:** f",
                       "", "- **Stato:** verificato, 0 aperti"],
      lambda: repr(uscite18))

# ---- il testo di una decisione puo' portare il collegamento al ritaglio di una formula, o l'immagine di una figura: in consegna non
# portano a niente, e ne resta il testo
riga24 = ("| pagina 4 | [image from the original PDF](formulas/p004-eq02.png) | [(8): image from the original PDF](formulas/p004-eq02.png) ¶ "
          "![Figure 3](figures/p004-fig01.png) | Ada Neri | [doi](https://a.example/b) `[x](formulas/y.png)` |")
c24 = documento("cert-formula", "$$x = 1$$" + NL + NL + "[(8): image from the original PDF](formulas/p004-eq02.png)" + NL,
                formule=("p004-eq02.png",), certificato="# Certificato" + NL + NL + riga24 + NL)
f24, avvisi24 = consegna.consegna(c24, T / "cert-formula" / "_OUT")
cert24 = consegna.leggi(f24 / "certificato.md")
esito("un ritaglio e una figura nominati nel testo di una decisione escono dal certificato consegnato con il solo indirizzo, e il testo "
      "resta: nessun collegamento morto, e nessun avviso; un indirizzo di rete e il codice fra apici inversi restano com'erano",
      avvisi24 == [] and "| pagina 4 | image from the original PDF | (8): image from the original PDF ¶ Figure 3 | Ada Neri | "
      "[doi](https://a.example/b) `[x](formulas/y.png)` |" in cert24, lambda: cert24 + str(avvisi24))

# ---- un collegamento rotto si cerca dove chi legge lo vede: non nel codice fra apici inversi, e con il percorso
# decodificato
f19 = T / "rotti"
f19.mkdir()
(f19 / "x.md").write_text("Plain `[x](y.md)` code.\n[sec](other%20file.md)\n[no](manca.md)\n", encoding="utf-8")
(f19 / "other file.md").write_text("a", encoding="utf-8")
avvisi19 = consegna.collegamenti_rotti(f19, set())
esito("un collegamento dentro il codice fra apici inversi non e' un collegamento rotto, e un percorso in codice "
      "percentuale si cerca decodificato; un file che manca davvero si dice",
      lambda: avvisi19 == ["in `x.md` il collegamento a `manca.md` non porta a niente in consegna"],
      lambda: repr(avvisi19))

# ---- un testo non verificato si consegna, ma la consegna lo dice dove chi riceve guarda
SEGNO = "NON-VERIFICATO.md"
c20 = documento("aperto", "# Aperto" + NL, stati={"testo.md": "in corso (2026-12-13): 19 punti da guardare"},
                altri=[("index.md", "# Scheda" + NL)])
f20, avvisi20 = consegna.consegna(c20, T / "aperto" / "_OUT")
segno20 = consegna.leggi(f20 / SEGNO) if (f20 / SEGNO).is_file() else ""
esito("un testo che la verifica non dichiara verificato esce con NON-VERIFICATO.md accanto, che dice quale testo "
      "e a che punto e' la verifica; index.md, che non e' un testo verificato, non vi sta",
      (f20 / "aperto.md").is_file() and "# aperto: NON VERIFICATO" in segno20
      and "- `aperto.md`: in corso (2026-12-13): 19 punti da guardare" in segno20 and "index.md" not in segno20
      and avvisi20 == [], lambda: segno20 + str(avvisi20))
stato(c20, "testo.md", VERIFICATO)
# chi riceve ha il segno aperto ancora per un istante
togli_vero, rifiuti20 = Path.unlink, [1, 1]


def togli_tenuto(self, *a, **k):
    if self.name == SEGNO and rifiuti20 and rifiuti20.pop():
        raise PermissionError(13, "aperto in un altro programma")
    return togli_vero(self, *a, **k)


Path.unlink = togli_tenuto
try:
    f20b, avvisi20b = consegna.consegna(c20, T / "aperto" / "_OUT")
finally:
    Path.unlink = togli_vero
esito("quando il testo e' verificato il segno esce dalla consegna, che l'aveva scritto, anche se un altro programma lo tiene per un istante, e non resta un file di troppo",
      not (f20b / SEGNO).exists() and avvisi20b == []
      and sorted(x.name for x in f20b.iterdir()) == ["aperto.md", "aperto.pdf", "index.md"],
      lambda: str(sorted(x.name for x in f20b.iterdir())) + str(avvisi20b))

c21 = documento("senza-stato", "# Senza stato" + NL, stati={})
f21, _ = consegna.consegna(c21, T / "senza-stato" / "_OUT")
esito("un testo di cui la verifica non ha scritto uno stato non e' verificato, e il segno lo dice",
      lambda: "- `senza-stato.md`: la verifica non ha scritto uno stato" in consegna.leggi(f21 / SEGNO),
      lambda: sorted(x.name for x in f21.iterdir()))

c22 = documento("libro-a-meta", None, stati={"01-uno.md": VERIFICATO, "02-due.md": "in corso: 4 punti da guardare"},
                altri=[("index.md", "# Libro" + NL), ("01-uno.md", "# Uno" + NL), ("02-due.md", "# Due" + NL)])
f22, _ = consegna.consegna(c22, T / "libro-a-meta" / "_OUT")
segno22 = consegna.leggi(f22 / SEGNO) if (f22 / SEGNO).is_file() else ""
esito("di un libro il segno nomina le sole sezioni non verificate",
      "- `02-due.md`: in corso: 4 punti da guardare" in segno22 and "01-uno.md" not in segno22, lambda: segno22)

# la riga dello stato, come la verifica la scrive, porta il collegamento al rapporto in _raw: in consegna _raw non c'e',
# e NON-VERIFICATO.md lo porta senza, con il resto della riga com'e'
c23 = documento("con-rapporto", "# Con rapporto" + NL,
                stati={"testo.md": "in corso (2026-12-21): 3 punti da guardare ([rapporto](_raw/verifica.md))"})
f23, avvisi23 = consegna.consegna(c23, T / "con-rapporto" / "_OUT")
segno23 = consegna.leggi(f23 / SEGNO) if (f23 / SEGNO).is_file() else ""
esito("in NON-VERIFICATO.md la riga dello stato esce senza il collegamento al rapporto in _raw, che in consegna non "
      "porta a niente, e senza le parentesi che lo portavano; il resto della riga resta",
      "- `con-rapporto.md`: in corso (2026-12-21): 3 punti da guardare" + NL in segno23
      and "_raw" not in segno23 and "](" not in segno23 and "()" not in segno23 and avvisi23 == [],
      lambda: segno23 + str(avvisi23))

print(f"PROVE DELLA CONSEGNA: {sum(ESITI)} su {len(ESITI)} passate", flush=True)
TEMP.cleanup()
sys.exit(0 if all(ESITI) else 1)

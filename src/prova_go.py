#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di go.py: l'ordine dei passi della coda, e che cosa chiede a chi la lancia.

Perche' esiste. go.py tiene in un programma l'ordine che altrimenti starebbe in chi lancia i passi: i
giudici dopo la verifica, niente applicato se una prova e' unanime e sbagliata, la copia prima di
scrivere nel registro, un documento che si ferma senza fermare gli altri. Se l'ordine si rompe, nel
.md entra una correzione che nessuna prova regge, o la coda si ferma con la persona assente. Qui al
posto dei programmi lanciati c'e' una funzione che scrive sul disco cio' che scriverebbero e segna che
cosa e' stato lanciato: non servono MinerU, ne' la rete, ne' pypdfium2, che ha un modulo finto. Le
letture dei giudici le scrive la prova, al posto dei sub-agent.

Che cosa prova: il nome d'arrivo ripulito, e il nome che nasce prima della cartella; che il primo lancio
si ferma a chiedere i giudici senza averli scavalcati; che con le letture sul disco decide, copia,
applica, aggiorna il testo e prepara il controllo in chat, senza chiedere i giudici due volte; che una prova unanime
e sbagliata non fa applicare niente; che mentre un documento aspetta i giudici la lettura passa al
documento dopo; che un documento che non e' in coda non si tocca, e che --solo ne prende uno gia'
verificato e lo lascia com'e'; che un errore ferma un documento solo, e --riprova lo ritenta; che con
--rinomina niente parte prima della conferma dei nomi, e un PDF arrivato dopo l'elenco aspetta il suo
turno; che letture a meta' non valgono finche' il giudice non scrive la riga della fine, nemmeno ferme da
un pezzo; che le letture che non arrivano si richiedono, e dopo non bloccano; la riga del controllo in chat
con i suoi comandi interi, controllato con gli AVVISO per ultimi, e stato,
che dice anche i documenti fuori dalla coda; che una copia del lavoro non usa i percorsi dell'originale; che due lanci insieme non lavorano la
stessa cartella; che dalla porta entra una copia e l'originale resta, che lo stesso PDF non entra due
volte, che una porta dentro i documenti non da' niente e che un PDF in una sottocartella si dice; che a
controllo pronto il documento e' consegnato, una volta sola per giro anche se e' un libro, marcato NON
VERIFICATO finche' non lo e', e che una consegna che non si scrive si dice. Che --solo con --nome lavora una
sezione sola; che la cartella dei documenti predefinita nasce al primo lancio, e una dichiarata no; che senza i
modelli scelti, e provati, non parte niente, nemmeno alla fine di un controllo, salvo cio' che si sistema senza lettori; che la rilettura che i lettori non
finiscono si riprende al lancio dopo, una volta, con le letture arrivate nel frattempo, e non toglie alla persona un
controllo cominciato; che una lettura che manca torna al solo lettore che non l'ha data, mentre la persona comincia, e che
dopo due volte la coda su quel documento si ferma, lo dice, e non lo chiude; che il conto dice chi ha letto davvero; che un
documento chiuso e corretto dopo rifa' il certificato, e che uno su cui la persona torna indietro torna al controllo; che
uno verificato resta verificato, che cio' che si trova dopo si dice accanto, e che si riguarda solo a richiesta. E le tre
funzioni di nomi.py che danno il nome dal solo PDF.
E che con un luoghi.json accanto ai programmi la prova lavora solo nelle sue cartelle temporanee.

Che cosa non prova: i programmi veri che go.py lancia, che hanno le loro prove, e il giro con i
sub-agent e il controllo in chat, che vogliono una sessione di Claude Code.

Uso:  python -I prova_go.py        esce con 1 se una prova non passa
      (--senza-sentinella lo passa la prova alla copia di se' che lancia accanto a un luoghi.json)
"""
import contextlib
import csv
import datetime
import io
import json
import os
import shutil
import sys
import tempfile
import time
import types
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []
ATTESA_VERA = time.sleep  # l'attesa del modulo time, che le prove non devono sostituire per tutti
TEMP = tempfile.TemporaryDirectory()
T = Path(TEMP.name).resolve()

# i luoghi si leggono all'avvio: quelli di chi lancia la prova non devono arrivare al programma, ne' dalle
# variabili ne' dal luoghi.json accanto ai programmi, che luoghi.py legge quando VERBATIMD_LUOGHI manca e che
# porterebbe a go.py la porta e la consegna vere. VERBATIMD_LUOGHI indica un file dei luoghi vuoto nella
# cartella della prova: quello accanto non si legge, e ogni luogo non dichiarato qui sta dentro la radice finta
for k in [k for k in os.environ if k.upper().startswith("VERBATIMD_") or k.upper() == "MINERU_HOME"]:
    del os.environ[k]
LUOGHI_VUOTI = T / "luoghi-vuoti.json"
LUOGHI_VUOTI.write_text("{}", encoding="utf-8")
os.environ.update(VERBATIMD_LUOGHI=str(LUOGHI_VUOTI), VERBATIMD_RADICE=str(T / "radice"),
                  VERBATIMD_LAVORO=str(T / "radice" / "lavoro"), VERBATIMD_COPIE=str(T / "copie"))

# pypdfium2 finto: i metadati e il testo della prima pagina di ogni PDF li da' la prova, per nome del file
META: dict[str, dict] = {}
TESTI: dict[str, str] = {}


class _Pagina:
    def __init__(self, testo):
        self.testo = testo

    def get_textpage(self):
        return self

    def get_text_range(self):
        return self.testo


class _Pdf:
    def __init__(self, percorso):
        self.nome = Path(percorso).name

    def get_metadata_dict(self):
        return META.get(self.nome, {})

    def pagine(self):
        testo = TESTI.get(self.nome) or "il testo di una pagina"   # uno spazio solo: una pagina senza testo
        return testo if isinstance(testo, list) else [testo]

    def __len__(self):
        return len(self.pagine())

    def __getitem__(self, i):
        return _Pagina(self.pagine()[i])


finto_pdfium = types.ModuleType("pypdfium2")
finto_pdfium.PdfDocument = _Pdf
sys.modules["pypdfium2"] = finto_pdfium
sys.path.insert(0, str(QUI))
import certificato  # noqa: E402
import controllo  # noqa: E402
import go  # noqa: E402
import modelli  # noqa: E402
import nomi  # noqa: E402
import notte  # noqa: E402
import persona  # noqa: E402
import rilettura  # noqa: E402
import riscrivi  # noqa: E402

OGGI = datetime.date.today().isoformat()
CROSSREF = {"author": [{"given": "Anna", "family": "Rossi"}], "issued": {"date-parts": [[2020]]},
            "title": ["Measurement of turbulence in heated channels"], "container-title": ["Rivista"]}
nomi.crossref = lambda doi: CROSSREF if doi == "10.1000/buono" else None


# i modelli scelti da chi lancia la prova non contano, e i mandati veri non si toccano: la prova ha i suoi, scelti e provati
MANDATI = [modelli.AGENTI / f"{n}.md" for n in rilettura.LETTORI]
modelli.FILE, modelli.AGENTI = T / "modelli.json", T / "agenti"
modelli.AGENTI.mkdir()
for n in ("giudice", *rilettura.LETTORI):
    (modelli.AGENTI / f"{n}.md").write_text("---\nname: x\n---\n\nLeggi.\n", encoding="utf-8")
modelli.scegli(*modelli.PROPOSTA.values())
with contextlib.redirect_stdout(io.StringIO()):
    modelli.comanda(None, None, True)


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + str(dettaglio).replace("\n", "\n      "))


def scrivi_paragrafi(cart, suf, nome, paragrafi):
    """Il .md con questi paragrafi, e la mappa che li dice tutti di testo, a pagina 1."""
    (cart / (f"{nome}.md" if nome else "testo.md")).write_text("\n\n".join(paragrafi) + "\n", encoding="utf-8")
    (cart / "_raw" / f"mappa{suf}.json").write_text(json.dumps({"elementi": [
        {"tipo": "testo", "fonti": [{"p": 0, "bbox": [0, 0, 1, 1]}]} for _ in paragrafi]}), encoding="utf-8")


def riaprono(S) -> bool:
    """Le verifiche lanciate per la persona: tutte riaprono un documento gia' verificato, se ci trovano qualcosa."""
    return bool(S["riapre"]) and S["riapre"] == [x for x in S["lanci"] if x.startswith("verifica.py")]


def programmi(S):
    """Al posto dei programmi che go.py lancia: scrive cio' che scriverebbero, e segna il lancio in S["lanci"]."""
    def esegui(script, *a, registro):
        a = list(a)
        # le verifiche lanciate per la persona, che riaprono un documento gia' verificato, stanno anche in S["riapre"]
        riapre, a = "--riapri" in a, [x for x in a if x != "--riapri"]
        S["lanci"].append(" ".join([script] + [Path(x).name if os.sep in x else x for x in a]))
        S.setdefault("riapre", []).extend(S["lanci"][-1:] if riapre else [])
        if script in S.get("cade", ()) and S.get("cade_per", "") in " ".join(a):
            return False, f"{script}: si rompe apposta\n"
        nome = a[a.index("--nome") + 1] if "--nome" in a else None
        suf = f"-{nome}" if nome else ""
        if script == "pdf2md.py":
            pdf = Path(a[0])
            (pdf.parent / "_raw").mkdir(exist_ok=True)
            (pdf.parent / (f"{nome}.md" if nome else "testo.md")).write_text("il testo\n", encoding="utf-8")
            (pdf.parent / "_raw" / f"mappa{suf}.json").write_text("{}", encoding="utf-8")
            if S.get("paragrafi"):
                scrivi_paragrafi(pdf.parent, suf, nome, S["paragrafi"])
        elif script == "lettura_c.py":
            d = Path(a[0]).parent / "_raw" / f"mineru-ocr{suf}"
            d.mkdir(parents=True, exist_ok=True)
            (d / "middle_json.json").write_text("{}", encoding="utf-8")
        elif script == "verifica.py":
            pdf = Path(a[0])
            punti = S.get("punti_dopo", 2) if "--aggiorna" in a else S.get("punti", 3)
            S["aggiornato"] = S.get("aggiornato") or "--aggiorna" in a
            riga = "verificato il 2000-01-01 da una persona" if S.get("verificato") else "in corso"
            if not (pdf.parent / "_raw" / f"registro{suf}.csv").exists():
                (pdf.parent / "_raw" / f"registro{suf}.csv").write_text(";".join(persona.CAMPI_REGISTRO) + "\n", encoding="utf-8-sig")
            if S.get("regola"):   # una correzione che una regola ha deciso, e che entra nel testo con --aggiorna
                r_ = {**dict.fromkeys(persona.CAMPI_REGISTRO, ""), "id": "aaaa0001", "stato": "corretto" if "--aggiorna" in a else "visto", "esito": "correggi", "chi": "regola fissa: spazio prima"}
                (pdf.parent / "_raw" / f"registro{suf}.csv").write_text(";".join(persona.CAMPI_REGISTRO) + "\n" + ";".join(r_[k] for k in persona.CAMPI_REGISTRO) + "\n", encoding="utf-8-sig")
            conti = S.get("campione", {})
            f_c = pdf.parent / "_raw" / f"campione{suf}.csv"
            if "--aggiorna" in a and S.get("paragrafi_dopo"):
                scrivi_paragrafi(pdf.parent, suf, nome, S["paragrafi_dopo"])
            if S.get("dalla_rilettura") and not punti and rilettura.riletto(rilettura.conti(
                    pdf.parent / "_raw", suf, pdf.parent / (f"{nome}.md" if nome else "testo.md"))):
                riga = "verificato il 2000-01-01"
            if S.get("dal_campione") and f_c.is_file():
                # la verifica conta il campione com'e' sul disco: verificato senza punti aperti e senza errori
                with open(f_c, encoding="utf-8-sig", newline="") as h:
                    righe_c = list(csv.DictReader(h, delimiter=";"))
                err = [r["id"] for r in righe_c if r["esito"].strip().lower() not in ("ok", "si")]
                conti = {"estratti": len(righe_c), "rivisti": len(righe_c), "errori": len(err), "errori_id": err}
                riga = "verificato il 2000-01-01 da una persona" if not err and not punti else "in corso"
            punti, simboli = (0, 0) if riga != "in corso" else (punti, S.get("simboli", 1))
            ril = {"rilettura": rilettura.conti(pdf.parent / "_raw", suf, pdf.parent / (f"{nome}.md" if nome else "testo.md"))} \
                if S.get("dalla_rilettura") else {}
            (pdf.parent / "_raw" / f"stato-verifica{suf}.json").write_text(json.dumps(
                {"riga": riga, "punti_aperti": punti, "simboli_da_confermare": simboli, "campione": conti, **ril, **S.get("stato_dopo" if S["aggiornato"] and "stato_dopo" in S else "stato", {})}), encoding="utf-8")
            # con --aggiorna pdf2md rigenera il testo e applica le correzioni libere registrate, e ne scrive l'esito
            libere = pdf.parent / "_raw" / f"correzioni-libere{suf}.json"
            if "--aggiorna" in a and libere.is_file():
                dati = json.loads(libere.read_text(encoding="utf-8"))
                via = {r["id"] for r in dati.get("ritirate", [])}
                ids = [c["id"] for c in dati["correzioni"] if c["id"] not in via]
                no = S.get("libere_non_entrano", ())
                (pdf.parent / "_raw" / f"correzioni-libere-esito{suf}.json").write_text(json.dumps(
                    {"applicate": [i for i in ids if i not in no],
                     "non_applicate": [{"id": i, "pagine": [1], "cerca": "", "motivo": "testo non trovato"}
                                       for i in ids if i in no]}), encoding="utf-8")
                (pdf.parent / (f"{nome}.md" if nome else "testo.md")).write_text(
                    "il testo con le correzioni libere\n", encoding="utf-8")
        elif script == "giudici.py" and a[0] == "prepara":
            c = Path(a[1])
            (c / "letture").mkdir(parents=True)
            (c / "_segreto").mkdir()
            for G in (1, 2, 3):
                (c / f"lotto-1-giudice-{G}.md").write_text("leggi\n", encoding="utf-8")
            (c / "_segreto" / "elementi.json").write_text(json.dumps({"giudici": 3, "lotti": 1, "elementi": [
                {"rid": "R0001", "lotto": 1, "vero": True}, {"rid": "R0002", "lotto": 1, "vero": False}]}),
                encoding="utf-8")
            return True, f"doc: {S.get('veri', 2)} punti veri per i giudici (su 3), 1 prove\n2 immagini in 1 lotti\n"
        elif script == "giudici.py" and a[0] == "decidi":
            (Path(a[1]) / "_segreto" / "esito.json").write_text(json.dumps([
                {"vero": True, "unanime": "dopo"},
                {"vero": False, "unanime": S.get("prova_letta", "prima"), "verita": "prima"}]), encoding="utf-8")
        elif script == "controllo.py" and a[0] == "prepara":
            # come controllo.py prepara: il file del controllo, quante voci per parte - la D solo se ce ne sono -, e
            # gli avvisi, sull'uscita degli errori, che esegui unisce all'uscita
            f = Path(a[1]).parent.parent / f"controllo-{Path(a[1]).parent.name}{suf}.md"
            f.write_text("# Controllo\n", encoding="utf-8")
            S["pagina_intanto"] = "pagina" in json.loads((Path(a[1]).parent / "_raw" / f"go{suf}.json").read_text(encoding="utf-8"))["passi"]
            d, n_t = S.get("parte_d", 0), sum(p["stato"] == "da chiedere" for p in rilettura.leggi(Path(a[1]).parent / "_raw", suf)["proposte"])
            return True, (f"{f}  (A {S.get('voci', 5)}, B 0, C 0" + (f", D {d}" if d else "") + (f", T {n_t}" if n_t else "") + ")\n"
                          + "".join(f"AVVISO - {x}\n" for x in S.get("avvisi_prepara", ())))
        elif script == "controllo.py" and a[0] == "leggi":
            return True, S.get("leggi", "risposte lette: 2; da guardare: 0\n")
        elif script == "rilettura.py" and a[0] == "prepara":
            # le immagini vogliono pypdfium2: qui la consegna porta i soli paragrafi, che rilettura.py sceglie
            c, pdf = Path(a[1]), Path(a[2])
            md = pdf.parent / (f"{nome}.md" if nome else "testo.md")
            blocchi, elementi = rilettura.paragrafi_e_mappa(pdf.parent / "_raw", suf, md)
            quali = rilettura.da_chiedere(blocchi, elementi, rilettura.leggi(pdf.parent / "_raw", suf), rilettura.gia_chiesti(pdf.parent / "_raw", suf))
            (c / "letture").mkdir(parents=True)
            lettori = [n for n in (1, 2) if any(n in x for x in quali.values())]
            for L in range(1, len(lettori) + 1):
                (c / f"lettore-{L}.md").write_text(f"rileggi, e scrivi in `{c / 'letture' / f'lettore-{L}.txt'}`\n", encoding="utf-8")
            (c / "elenco.json").write_text(json.dumps({"cartella": str(c), "pdf": str(pdf), "nome": nome, "lettori": [{"file": f"lettore-{L}.md", "lettura": n, "punti": [], "voci": [
                {"codice": f"b{k + 1:03d}", "testo": blocchi[k], "pagina": 1} for k in quali if n in quali[k]], **({"immagini": [
                    {"codice": "f001", "sigla": "KXRP", "voci": [f"b{k + 1:03d}" for k in quali if n in quali[k]]}]} if S.get("sigle") else {})} for L, n in enumerate(lettori, 1)]}),
                encoding="utf-8")
            rilettura.segna_chiesti(pdf.parent / "_raw", suf, blocchi, elementi, quali)
            return True, f"RILETTURA - paragrafi: {len(quali)}, lettori: {len(lettori)}, immagini: 1\n"
        elif script == "certificato.py":
            # le sole righe che go.py rilegge, come certificato.py le scrive: prova_certificato.py prova che le scriva cosi'
            pdf = Path(a[0])
            riga = json.loads((pdf.parent / "_raw" / f"stato-verifica{suf}.json").read_text(encoding="utf-8"))["riga"]
            (pdf.parent / f"certificato{suf}.md").write_text(
                f"# Certificato\n\n- **Testo:** SHA-256 del testo `{certificato.impronta_testo(pdf.parent / (f'{nome}.md' if nome else 'testo.md'))}`\n- **Stato:** {riga}\n", encoding="utf-8")
        elif script == "rilettura.py":
            uscita = io.StringIO()
            with contextlib.redirect_stdout(uscita):
                rc = rilettura.applica(Path(a[1]))
            return rc == 0, uscita.getvalue()
        elif script == "mattino.py":
            (Path(a[0]) / f"mattino-{OGGI}.md").write_text("il mattino\n", encoding="utf-8")
        return True, ""
    return esegui


def lavoro_nuovo(nome):
    d = T / nome
    (d / "lavoro").mkdir(parents=True)
    return d / "lavoro"


def pdf_sciolto(lavoro, nome, doi=None, testo=""):
    (lavoro / nome).write_bytes(b"%PDF-1.4\n")
    META[nome] = {"Subject": f"doi:{doi}"} if doi else {}
    TESTI[nome] = testo


def nessuna_attesa(_secondi):
    raise AssertionError("la coda si e' messa ad aspettare, e in questa prova non doveva")


def orologio(attesa):
    """Il time che vede go.py in una prova: l'ora vera, e l'attesa che la prova vuole. Si sostituisce il solo
    modulo visto da go.py, perche' time e' lo stesso oggetto per ogni modulo che lo importa: assegnare
    time.sleep lo cambierebbe anche per persona.py, dove sostituisci_file aspetta per davvero quando un altro
    processo tiene per un istante il file appena scritto, e un rifiuto vero farebbe cadere una prova verde."""
    return types.SimpleNamespace(sleep=attesa, time=time.time)


def giro(lavoro, S, attesa=nessuna_attesa, **argomenti):
    """Un lancio di go.py avanti, con i programmi finti: restituisce cio' che ha stampato."""
    notte.esegui = programmi(S)
    go.time = orologio(attesa)
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        try:
            go.avanti(lavoro, **argomenti)
        except AssertionError as e:
            print(f"ATTESA - {e}")
    return uscita.getvalue()


def giro_scaduto(lavoro, S, **argomenti):
    """Un lancio in cui il tempo delle letture chieste e' gia' passato."""
    notte.esegui, go.time, uscita = programmi(S), orologio(nessuna_attesa), io.StringIO()
    with contextlib.redirect_stdout(uscita):
        go.avanti(lavoro, attesa=0, **argomenti)
    return uscita.getvalue()


def chiama(funzione, *a, **k):
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        rc = funzione(*a, **k)
    return rc, uscita.getvalue()


def scrivi_letture(cartella, quali=("R0001", "R0002"), giudici=(1, 2, 3)):
    for G in giudici:
        (cartella / "letture" / f"lotto-1-giudice-{G}.txt").write_text(
            "".join(f"=== {r}\ntesto: x\ndubbi:\n" for r in quali), encoding="utf-8")


def passi(lavoro, cartella):
    return json.loads((lavoro / cartella / "_raw" / "go.json").read_text(encoding="utf-8"))["passi"]


def posto(lanci, pezzo):
    return next((k for k, x in enumerate(lanci) if pezzo in x), -1)


# ---- i nomi
esito("il nome d'arrivo perde i soli caratteri che rompono un percorso o un collegamento",
      go.ripulito("www.scientific.net%2FAMR.243-249.4975") == "www.scientific.net-2FAMR.243-249.4975"
      and go.ripulito("un articolo [bozza] #2?") == "un-articolo-bozza-2" and go.ripulito("_.%%") == "documento"
      and go.ripulito("Čuček 2021") == "Čuček-2021",
      [go.ripulito(x) for x in ("www.scientific.net%2FAMR.243-249.4975", "un articolo [bozza] #2?", "_.%%", "Čuček 2021")])

META["a.pdf"], TESTI["a.pdf"] = {"Subject": "Journal, doi:10.1000/meta."}, "testo con https://doi.org/10.1000/pagina"
META["b.pdf"], TESTI["b.pdf"] = {}, "Titolo\nhttps://doi.org/10.1000/pagina, altro"
META["c.pdf"], TESTI["c.pdf"] = {}, "nessun identificativo qui"
esito("il DOI si legge dal solo PDF: prima i metadati, poi il testo della prima pagina; senza, nessuno",
      nomi.doi_nel_pdf(Path("a.pdf"))[0] == "10.1000/meta" and nomi.doi_nel_pdf(Path("b.pdf"))[0] == "10.1000/pagina"
      and nomi.doi_nel_pdf(Path("c.pdf"))[0] is None,
      [nomi.doi_nel_pdf(Path(x))[0] for x in ("a.pdf", "b.pdf", "c.pdf")])
esito("il titolo di Crossref si cerca nella prima pagina, e il nome viene da cognome, anno e titolo",
      nomi.titolo_nel_testo("Measurement of turbulence in heated channels",
                            "MEASUREMENT OF TURBULENCE\nIN HEATED CHANNELS A. Rossi") == 1.0
      and nomi.titolo_nel_testo("Measurement of turbulence in heated channels", "un altro articolo sui canali") < 0.8
      and nomi.nome_da(*nomi.da_crossref(CROSSREF)[:3]) == "rossi-2020-heated-channels",
      nomi.nome_da(*nomi.da_crossref(CROSSREF)[:3]))

# ---- un documento, dal PDF sciolto alla pagina
lavoro = lavoro_nuovo("uno")
pdf_sciolto(lavoro, "www.x%2FAMR [1].pdf")
S = {"lanci": []}
out = giro(lavoro, S)
doc = lavoro / "www.x-2FAMR-1"
p = passi(lavoro, doc.name) if (doc / "_raw" / "go.json").exists() else {}
giudici = lavoro / "_controllo" / "giudici-www.x-2FAMR-1-1"
esito("un PDF sciolto entra in coda con il nome d'arrivo ripulito: la cartella nasce con quel nome, il PDF ci entra "
      "con lo stesso, e la scheda dice il nome di prima",
      (doc / "www.x-2FAMR-1.pdf").is_file() and not (lavoro / "www.x%2FAMR [1].pdf").exists()
      and json.loads((doc / "_raw" / "scheda.json").read_text(encoding="utf-8"))["nome_originale"] == "www.x%2FAMR [1].pdf"
      and p.get("nome", {}).get("da") == "nome d'arrivo", out)
esito("l'attesa finta arriva alla sola coda: persona.py aspetta per davvero quando un altro processo tiene il file "
      "appena scritto, e il modulo time non cambia per nessun altro",
      time.sleep is ATTESA_VERA and go.persona.time.sleep is ATTESA_VERA and go.time.sleep is nessuna_attesa,
      f"time.sleep {time.sleep}, persona {go.persona.time.sleep}, go {go.time.sleep}")
esito("il primo lancio legge, verifica, prepara i giudici e si ferma a chiederli: tre file, uno per sub-agent, e non "
      "decide ne' applica senza le letture",
      [x.split()[0] + (" " + x.split()[1] if x.startswith(("giudici", "controllo")) else "") for x in S["lanci"]]
      == ["pdf2md.py", "lettura_c.py", "verifica.py", "giudici.py prepara"]
      and out.count("SERVE giudici") == 1 and all(str(giudici / f"lotto-1-giudice-{G}.md") in out for G in (1, 2, 3))
      and "POI - " in out and f'go.py" --lavoro "{lavoro}" avanti' in out and sys.executable in out and "FINITO" not in out, out + str(S["lanci"]))


def arrivano(_secondi):
    scrivi_letture(giudici)
    go.time = orologio(nessuna_attesa)


S = {"lanci": []}
out = giro(lavoro, S, attesa=arrivano)
p = passi(lavoro, doc.name)
copie = list((T / "copie").glob(f"{OGGI}-go-www.x-2FAMR-1*"))
esito("rilanciata, la coda aspetta le letture senza chiedere i giudici un'altra volta; quando ci sono decide, copia, "
      "applica, porta le correzioni nel testo e prepara il controllo, in quest'ordine, senza scrivere la pagina",
      "SERVE giudici" not in out and "ATTESA" not in out
      and [posto(S["lanci"], x) for x in ("giudici.py decidi", "giudici.py applica", "verifica.py www.x-2FAMR-1.pdf --aggiorna",
                                          "controllo.py prepara")] == [0, 1, 2, 3]
      and posto(S["lanci"], "controllo.py pagina") == -1
      and len(copie) == 1 and (copie[0] / "testo.md").is_file() and p["applica"]["applicato"] is True,
      out + str(S["lanci"]))
pdf_doc = doc / f"{doc.name}.pdf"
CONTROLLO_PY = f'"{sys.executable}" -I -B "{QUI / "controllo.py"}"'
RISCRIVI_PY = f'"{sys.executable}" -I -B "{QUI / "riscrivi.py"}"'
esito("il documento pronto chiede il controllo in chat, non una pagina: la riga dice che cosa dire alla persona e "
      "porta per intero i comandi del messaggio, della risposta, della copia da correggere, del testo corretto da "
      "mostrare, del suo «sì», del ritorno al testo di prima, della descrizione, del "
      "simbolo e della fine; a coda ferma c'e' il riepilogo con le cartelle dei giudici",
      out.count("SERVE controllo - www.x-2FAMR-1: pronto per il controllo in chat") == 1 and "SERVE pagina" not in out
      and not (lavoro / "_controllo" / "pagine").exists()
      and "«www.x-2FAMR-1: 2 punti aperti, 1 simboli da confermare; 5 voci da guardare»" in out
      and f'  il messaggio: {CONTROLLO_PY} messaggio "{pdf_doc}"' + chr(10) in out
      and f'{CONTROLLO_PY} risposta "{pdf_doc}" --impronta <impronta del messaggio> --file <file con le sue parole> '
          '--chi "<nome della persona>"' in out
      and f'{RISCRIVI_PY} apri "{pdf_doc}"' + chr(10) in out
      and f'{RISCRIVI_PY} mostra "{pdf_doc}" --voci <codici delle voci, con la virgola>' in out
      and f'{RISCRIVI_PY} registra "{pdf_doc}" --chi "<nome della persona>" --impronta <impronta del testo mostrato>' in out
      and f'{RISCRIVI_PY} annulla "{pdf_doc}" --chi "<nome della persona>"' in out
      and "anteprima" not in out
      and f'{CONTROLLO_PY} rispondi "{pdf_doc}" --codice <codice> --esito descritto --file <file con le sue parole> '
          '--chi "<nome della persona>"' in out
      and f'{CONTROLLO_PY} rispondi "{pdf_doc}" --codice <codice s:> --esito sbagliato --file <file con il solo simbolo>' in out
      and f'go.py" --lavoro "{lavoro}" controllato "www.x-2FAMR-1" --chi "<nome della persona>"' in out
      and passi(lavoro, doc.name)["pagina"].get("chat") is True and passi(lavoro, doc.name)["pagina"]["voci"] == 5
      and "FINITO PER ORA" in out
      and "POI - " not in out and any(x.startswith("mattino.py") and "--giudici" in x for x in S["lanci"])
      and (lavoro / f"mattino-{OGGI}.md").is_file(), out + str(S["lanci"]))
fuori_doc = go.USCITA / doc.name
esito("a pagina pronta il documento e' consegnato: la consegna porta il testo e il PDF con il nome del documento, "
      "e niente del lavoro; non e' verificato, e la riga e la consegna lo dicono",
      (fuori_doc / f"{doc.name}.md").is_file() and (fuori_doc / f"{doc.name}.pdf").is_file()
      and "consegnato NON VERIFICATO in" in out and (fuori_doc / "NON-VERIFICATO.md").is_file()
      and "consegnato in" not in out and not (fuori_doc / "_raw").exists()
      and not (fuori_doc / "letture").exists() and not (fuori_doc / "testo.md").exists(),
      out + (str(sorted(x.name for x in fuori_doc.iterdir())) if fuori_doc.is_dir() else " la consegna non c'e'"))
S = {"lanci": []}
out = giro(lavoro, S)
rc_s, stato = chiama(go.stato, lavoro)
esito("un altro lancio non rifa' niente del documento, e ridice il controllo in chat finche' non e' finito; stato dice "
      "che aspetta la persona",
      [x.split()[0] for x in S["lanci"]] == ["mattino.py"] and out.count("SERVE controllo - www.x-2FAMR-1") == 1
      and "www.x-2FAMR-1: aspetta la persona: il controllo in chat, 5 voci" in stato, out + stato + str(S["lanci"]))
# una correzione libera confermata mentre la pagina aspetta la persona: avanti non la porta dentro, e stato la nomina
libere = doc / "_raw" / "correzioni-libere.json"
libere.write_text(json.dumps({"correzioni": [{"id": "libera-p", "prima": "x", "dopo": "y", "pagine": [1]}]}),
                  encoding="utf-8")
S = {"lanci": []}
out = giro(lavoro, S)
rc_s, stato = chiama(go.stato, lavoro)
libere.unlink()
esito("con il controllo in chat che aspetta la persona una correzione libera confermata non riapre il documento, e "
      "stato la nomina: entra a controllo finito, con go.py controllato",
      not any("--aggiorna" in x for x in S["lanci"])
      and "www.x-2FAMR-1: aspetta la persona: il controllo in chat, 5 voci; 1 correzioni libere confermate e non "
          "ancora nel testo: entrano a controllo finito, con go.py controllato" in stato, out + stato + str(S["lanci"]))

# ---- la fine del controllo in chat; la cartella _controllo puo' mancare, se il documento e' arrivato qui senza go.py avanti
S = {"lanci": [], "punti_dopo": 1, "voci": 2}
notte.esegui = programmi(S)
(doc / "testo.md").write_text("# Dopo le risposte della persona" + chr(10), encoding="utf-8")
da_parte = lavoro / "_controllo-da-parte"
(lavoro / "_controllo").rename(da_parte)
rc, out = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito("la fine del controllo non cade se la cartella _controllo manca: la crea, e porta le risposte nel testo",
      rc == 0 and (lavoro / "_controllo").is_dir() and any("--aggiorna" in x for x in S["lanci"]), out)
shutil.rmtree(lavoro / "_controllo")
da_parte.rename(lavoro / "_controllo")
S = {"lanci": [], "punti_dopo": 1, "voci": 2}
notte.esegui = programmi(S)
rc, out = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito("dopo il controllo il riepilogo si rifa', e la riga del controllo dopo porta il comando della fine, con la "
      "cartella dei documenti di questo lancio; l'ultima riga e' POI, che rilancia la coda sul documento",
      rc == 0 and S["lanci"][-1].startswith("mattino.py")
      and f'go.py" --lavoro "{lavoro}" controllato "www.x-2FAMR-1" --chi "<nome della persona>"' in out
      and out.rstrip().splitlines()[-1].startswith("POI - ")
      and out.rstrip().endswith(' avanti --solo "www.x-2FAMR-1"'), out + str(S["lanci"]))
# ---- la fine del controllo in chat: go.py controllato porta nel registro e nel testo cio' che controllo.py ha scritto
# nel file del controllo, senza file di risposte
S_c = {"lanci": [], "punti_dopo": 1, "voci": 3, "parte_d": 2,
       "avvisi_prepara": ("A.4 [p:P4]: il ritaglio con i segni non si e' fatto (ValueError: x1)",),
       "leggi": "risposte lette: 3; da guardare: 1\n  punto P7: xH2O (il testo da correggere non c'e' piu' nel .md)\n"}
notte.esegui = programmi(S_c)
rc_c, out_c = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
righe_c = out_c.splitlines()


def riga_che(righe, pezzo):
    return next((k for k, x in enumerate(righe) if pezzo in x), -1)


esito("a controllo in chat finito le risposte entrano nell'ordine - leggere, correggere il testo, poi il "
      "controllo dopo -; se resta qualcosa il controllo dopo si chiede in chat, e le correzioni proposte della parte D "
      "contano fra le sue voci, senza un AVVISO che le dica fuori dalla chat",
      rc_c == 0 and [posto(S_c["lanci"], x) for x in ("controllo.py leggi", "--aggiorna", "controllo.py prepara")] == [0, 1, 2]
      and "--chi Una Persona" in S_c["lanci"][0]
      and posto(S_c["lanci"], "controllo.py pagina") == -1 and S_c["lanci"][-1].startswith("mattino.py")
      and "SERVE controllo - www.x-2FAMR-1" in out_c and passi(lavoro, doc.name)["pagina"]["voci"] == 5
      and "D 2" not in out_c and "non chiede" not in out_c,
      out_c + str(S_c["lanci"]))
esito("a controllo finito le righe da guardare - la risposta che leggi non ha registrato, l'avviso di prepara - sono "
      "AVVISO, e vengono per ultime, dopo i conti e la riga del controllo",
      0 <= riga_che(righe_c, "SERVE controllo") < riga_che(righe_c, "una risposta della persona non e' stata registrata")
      and riga_che(righe_c, "www.x-2FAMR-1: 1 punti aperti") < riga_che(righe_c, "SERVE controllo")
      and all(x.startswith(("AVVISO - ", "  ")) for x in righe_c[riga_che(righe_c, "SERVE controllo") + 1:-1])
      and righe_c[-1].startswith("POI - ")
      and "AVVISO - `www.x-2FAMR-1`: A.4 [p:P4]: il ritaglio con i segni non si e' fatto (ValueError: x1)" in out_c
      and "AVVISO - www.x-2FAMR-1: una risposta della persona non e' stata registrata, ed e' da guardare con lei: "
          "punto P7: xH2O" in out_c, out_c)
go_json = doc / "_raw" / "go.json"
go_di_prima = go_json.read_bytes()
dati_go = json.loads(go_di_prima)
dati_go["passi"]["pagina"] = {"voci": 0, "chiuso": True}
go_json.write_text(json.dumps(dati_go), encoding="utf-8")
S_n = {"lanci": []}
notte.esegui = programmi(S_n)
rc_n, out_n = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
go_json.write_bytes(go_di_prima)
esito("un documento che non aspetta il controllo della persona non ha risposte da portare: controllato si rifiuta e non "
      "lancia niente",
      rc_n == 1 and "non aspetta il controllo della persona" in out_n and S_n["lanci"] == [], out_n + str(S_n["lanci"]))
# prepara che non dice quante voci ha scritto: contarne zero chiuderebbe il controllo senza che la persona veda niente
S_z = {"lanci": [], "punti_dopo": 1}
programmi_z = programmi(S_z)


def senza_conti(script, *a, registro):
    ok, detto = programmi_z(script, *a, registro=registro)
    return (ok, "controllo-doc.md\n") if script == "controllo.py" and a[0] == "prepara" else (ok, detto)


notte.esegui = senza_conti
rc_z, out_z = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito("se prepara non dice quante voci ha scritto il documento si ferma con un ERRORE, e non passa per un documento senza "
      "niente da chiedere",
      rc_z == 1 and "ERRORE - www.x-2FAMR-1: controllo: controllo.py prepara non ha detto quante voci" in out_z
      and "niente da chiedere" not in out_z, out_z)
go_json.write_bytes(go_di_prima)

esito("dopo un giro di risposte la consegna si riscrive, con il testo che la persona ha corretto; con i punti "
      "aperti la riga che la annuncia dice NON VERIFICATO prima dei conti, e non «consegnato» e basta",
      (fuori_doc / f"{doc.name}.md").read_text(encoding="utf-8").strip() == "# Dopo le risposte della persona"
      and "consegnato NON VERIFICATO in" in out and "consegnato in" not in out
      and (fuori_doc / "NON-VERIFICATO.md").is_file(),
      out + (fuori_doc / f"{doc.name}.md").read_text(encoding="utf-8"))

# le risposte che leggi non ha saputo registrare arrivano a chi ha lanciato, una riga per risposta
S_g = {"lanci": [], "punti_dopo": 1, "leggi": (
    "risposte lette: 5; da guardare: 4\n  punto P7: xH2O (il testo da correggere non c'e' piu' nel .md)\n"
    "  campione registrata K1: sbagliato: Una frase giusta.\n"
    "  campione K2: commento: guardo meglio domani\n"
    "  senza riga p:P8: il testo scritto\nproblemi descritti dalla persona, senza il testo giusto: 1\n"
    "  p:P3: manca una riga\n")}
notte.esegui = programmi(S_g)
rc_g, out_g = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
S_g0 = {"lanci": [], "punti_dopo": 1}
notte.esegui = programmi(S_g0)
rc_g0, out_g0 = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito("le risposte che controllo.py leggi lascia da guardare, e che non entrano ne' nel registro ne' nel testo, "
      "go.py controllato le dice con una riga AVVISO ciascuna, con le parole della persona; le altre righe di leggi - "
      "le risposte del campione che leggi ha registrato come errore, e i problemi descritti -, e "
      "un giro senza risposte da guardare, non danno avvisi",
      rc_g == 0 and out_g.count("una risposta della persona non e' stata registrata") == 3
      and "AVVISO - www.x-2FAMR-1: una risposta della persona non e' stata registrata, ed e' da guardare con lei: "
          "punto P7: xH2O (il testo da correggere non c'e' piu' nel .md)" in out_g
      and "da guardare con lei: senza riga p:P8: il testo scritto" in out_g and "manca una riga" not in out_g
      and "campione registrata K1" not in out_g
      and "da guardare con lei: campione K2: commento: guardo meglio domani" in out_g
      and rc_g0 == 0 and "non e' stata registrata" not in out_g0, out_g + out_g0)
# il giro che si ferma dopo leggi dice lo stesso le risposte da guardare, prima dell'errore: e' il giro in cui la
# persona deve sentirle
S_gf = dict(S_g, lanci=[], cade=("verifica.py",), cade_per="--aggiorna")
notte.esegui = programmi(S_gf)
rc_gf, out_gf = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito("un giro di controllato che si ferma dopo leggi dice lo stesso, con una riga AVVISO ciascuna, le risposte da "
      "guardare, prima della riga ERRORE",
      rc_gf == 1 and out_gf.count("una risposta della persona non e' stata registrata") == 3
      and "ERRORE - www.x-2FAMR-1:" in out_gf
      and out_gf.rfind("non e' stata registrata") < out_gf.index("ERRORE - www.x-2FAMR-1:"), out_gf)
S = {"lanci": [], "punti_dopo": 1}
notte.esegui = programmi(S)
rc_p, out_p = chiama(go.controllato, lavoro, str(doc), None, "Una Persona")
rc_f, out_f = chiama(go.controllato, lavoro, str(T / "altrove" / doc.name), None, "Una Persona")
esito("la cartella si puo' dare con il suo percorso intero nella cartella dei documenti, non con uno di fuori",
      rc_p == 0 and any(x.startswith("controllo.py leggi") for x in S["lanci"])
      and rc_f == 1 and "non e' un documento della coda" in out_f, out_p + out_f)
S = {"lanci": [], "punti_dopo": 0, "campione": {"estratti": 30, "rivisti": 30, "errori": 3, "corretti": 1}}
notte.esegui = programmi(S)
rc_c, out_c = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito("un documento senza punti aperti, con errori nel campione non corretti, dice perche' non e' verificato",
      rc_c == 0 and "3 errori trovati nel campione e non ancora corretti nel .md" in out_c, out_c)
# le correzioni libere che pdf2md non ha applicato tornano alla persona, una riga AVVISO per ognuna, con il documento,
# la pagina, la frase da cercare e la ragione: la persona le ha approvate e le crede nel testo
esito_libere = doc / "_raw" / "correzioni-libere-esito.json"
esito_libere.write_text(json.dumps({"applicate": ["libera-a"], "non_applicate": [
    {"id": "libera-b", "prima": "x", "dopo": "y", "pagine": [4], "cerca": "una frase della pagina", "chi": "Una Persona",
     "motivo": "testo trovato piu' volte"},
    {"id": "libera-c", "prima": "u", "dopo": "v", "pagine": [], "cerca": "", "chi": "Una Persona",
     "motivo": "testo non trovato"}]}), encoding="utf-8")
S = {"lanci": [], "punti_dopo": 1}
notte.esegui = programmi(S)
rc_l, out_l = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esiste_dopo_risposte = esito_libere.is_file()
esito_libere.write_text("{non si legge", encoding="utf-8")
rc_r, out_r = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
esito_libere.unlink()
esito("una correzione libera non applicata torna alla persona come AVVISO, una volta, con il documento, la pagina, la "
      "frase da cercare e la ragione; un esito che non si legge si dice; quelle applicate non si dicono",
      rc_l == 0 and esiste_dopo_risposte
      and out_l.count("AVVISO - `www.x-2FAMR-1`: la correzione libera libera-b non e' entrata nel testo (pagina 4 del "
                      "PDF, frase da cercare «una frase della pagina»): testo trovato piu' volte") == 1
      and "AVVISO - `www.x-2FAMR-1`: la correzione libera libera-c non e' entrata nel testo (pagina del PDF non nota, "
          "nessuna frase da cercare): testo non trovato" in out_l
      and "libera-a" not in out_l
      and "AVVISO - `www.x-2FAMR-1`: _raw/correzioni-libere-esito.json non si legge" in out_r, out_l + out_r)

S = {"lanci": [], "verificato": True, "punti_dopo": 0}
notte.esegui = programmi(S)
rc, out = chiama(go.controllato, lavoro, doc.name, None, "Una Persona")
rc_s, stato = chiama(go.stato, lavoro)
esito("quando la verifica dice «verificato» si scrive il certificato, nessun controllo nuovo, e stato lo dice; "
      "l'ultima riga e' POI",
      rc == 0 and any(x.startswith("certificato.py") for x in S["lanci"])
      and out.rstrip().splitlines()[-1].startswith("POI - ")
      and not any("controllo.py prepara" in x for x in S["lanci"]) and "verificato; il certificato" in out
      and "www.x-2FAMR-1: verificato" in stato, out + stato + str(S["lanci"]))
esito("verificato, il documento si consegna senza il segno NON VERIFICATO, che la consegna di prima aveva scritto",
      "consegnato in" in out and "NON VERIFICATO" not in out and not (fuori_doc / "NON-VERIFICATO.md").exists()
      and (fuori_doc / f"{doc.name}.md").is_file(), out + str(sorted(x.name for x in fuori_doc.iterdir())))

# ---- una correzione libera confermata quando il documento e' gia' chiuso: il lancio dopo la porta nel testo
libere = doc / "_raw" / "correzioni-libere.json"
libere.write_text(json.dumps({"correzioni": [{"id": "libera-z", "prima": "x", "dopo": "y", "pagine": [1]}]}),
                  encoding="utf-8")
_, stato_prima = chiama(go.stato, lavoro)
# la stessa correzione ritirata prima di entrare, che l'ultimo esito elenca ancora: stato non la dice confermata
f_esito = doc / "_raw" / "correzioni-libere-esito.json"
esito_di_prima = f_esito.read_bytes() if f_esito.exists() else None
registro_di_prima = libere.read_bytes()
libere.write_text(json.dumps({"correzioni": [{"id": "libera-z", "prima": "x", "dopo": "y", "pagine": [1]}],
                              "ritirate": [{"id": "libera-z"}]}), encoding="utf-8")
f_esito.write_text(json.dumps({"applicate": [], "non_applicate": [{"id": "libera-z", "motivo": "testo non trovato"}]}),
                   encoding="utf-8")
_, stato_ritirata = chiama(go.stato, lavoro)
libere.write_bytes(registro_di_prima)
if esito_di_prima is None:
    f_esito.unlink()
else:
    f_esito.write_bytes(esito_di_prima)
esito("una correzione libera ritirata che l'ultimo esito elenca ancora stato la dice ritirata, non confermata e in "
      "attesa di entrare",
      "www.x-2FAMR-1: 1 correzioni libere ritirate, con il ritiro non ancora nel testo: il testo le segue con" in
      stato_ritirata and "confermate e non ancora nel testo" not in stato_ritirata, stato_ritirata)
S = {"lanci": [], "verificato": True, "punti_dopo": 0}
out = giro(lavoro, S)
lanci_1 = list(S["lanci"])
S = {"lanci": [], "verificato": True, "punti_dopo": 0}
out_2 = giro(lavoro, S)
_, stato_dopo = chiama(go.stato, lavoro)
esito("una correzione libera confermata a documento chiuso non resta fuori: stato la dice, il lancio dopo rilancia "
      "verifica.py --aggiorna, riscrive il certificato e consegna il testo che la porta; il lancio dopo ancora non "
      "rifa' niente, e stato torna a dire verificato",
      "www.x-2FAMR-1: 1 correzioni libere confermate e non ancora nel testo" in stato_prima
      and " avanti" in stato_prima
      and 0 <= posto(lanci_1, "--aggiorna") < posto(lanci_1, "certificato.py")
      and passi(lavoro, doc.name)["pagina"].get("chiuso") is True
      and "consegnato in" in out and "NON VERIFICATO" not in out
      and (fuori_doc / f"{doc.name}.md").read_text(encoding="utf-8").strip() == "il testo con le correzioni libere"
      and not any("--aggiorna" in x for x in S["lanci"])
      and "www.x-2FAMR-1: verificato" in stato_dopo, stato_prima + out + str(lanci_1) + out_2 + stato_dopo)
libere.write_text(json.dumps({"correzioni": [{"id": "libera-z", "prima": "x", "dopo": "y", "pagine": [1]},
                                             {"id": "libera-w", "prima": "u", "dopo": "v", "pagine": [1]}]}),
                  encoding="utf-8")
S = {"lanci": [], "punti_dopo": 1, "libere_non_entrano": ("libera-w",)}
out = giro(lavoro, S)
esito("una correzione libera confermata a documento chiuso che pdf2md non applica riapre il documento: il controllo "
      "si rifa', la consegna dice NON VERIFICATO e la correzione torna alla persona come AVVISO",
      posto(S["lanci"], "--aggiorna") >= 0 and "SERVE controllo - www.x-2FAMR-1" in out and "consegnato NON VERIFICATO in" in out
      and "la correzione libera libera-w non e' entrata nel testo" in out
      and not passi(lavoro, doc.name)["pagina"].get("chiuso"), out + str(S["lanci"]))

esito("l'AVVISO di una correzione libera non applicata dice la via: ritirarla con controllo.py correggi e la conferma "
      "della persona, e correggere il testo con riscrivi.py",
      "finche' resta, il documento non e' verificato. La via: ritirarla, con controllo.py correggi --codice libera-w "
      "--esito ritira e la conferma della persona, e correggere il testo con riscrivi.py" in out, out)
esito("l'AVVISO di una correzione libera non applicata stampa per intero il comando dell'anteprima del ritiro, con il "
      "Python che gira e il percorso di controllo.py: la sessione ci mette solo il nome e la ragione della persona",
      f'L\'anteprima del ritiro: "{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{doc / (doc.name + ".pdf")}" '
      f'--chi "<nome della persona>" --codice libera-w --esito ritira --testo "<la ragione della persona>"' in out, out)

# ---- una correzione libera confermata mentre il documento aspetta i giudici: entra prima della pagina, e una che non
# entra si ritira
lavoro = lavoro_nuovo("libere-in-coda")
pdf_sciolto(lavoro, "lc.pdf")
giro(lavoro, {"lanci": []})
doc_l = lavoro / "lc"
libere_l = doc_l / "_raw" / "correzioni-libere.json"
libere_l.write_text(json.dumps({"correzioni": [{"id": "libera-m", "prima": "x", "dopo": "y", "pagine": [1]}]}),
                    encoding="utf-8")
_, stato_l = chiama(go.stato, lavoro)
scrivi_letture(lavoro / "_controllo" / "giudici-lc-1")
S = {"lanci": [], "prova_letta": "dopo", "voci": 0, "libere_non_entrano": ("libera-m",)}
out_l = giro(lavoro, S)
lanci_l = list(S["lanci"])
_, stato_l2 = chiama(go.stato, lavoro)
esito("una correzione libera confermata mentre il documento aspetta i giudici entra nel testo prima del controllo "
      "della persona, anche se i verdetti non si applicano, e stato lo dice mentre aspetta",
      "lc: aspetta i giudici" in stato_l and "1 correzioni libere confermate e non ancora nel testo: entrano quando "
      "la coda porta il documento al controllo della persona" in stato_l
      and not any("giudici.py applica" in x for x in lanci_l)
      and 0 <= posto(lanci_l, "--aggiorna") < posto(lanci_l, "controllo.py prepara"), stato_l + out_l + str(lanci_l))
esito("una pagina senza voci con una correzione libera non entrata non dice «niente da chiedere» e basta: la riga e "
      "stato dicono che la correzione tiene il documento non verificato",
      "lc: niente da chiedere alla persona sulle voci, ma 1 correzioni libere non entrate nel testo tengono il "
      "documento non verificato" in out_l and "lc: niente da chiedere alla persona sulle voci, ma 1 correzioni "
      "libere non entrate" in stato_l2, out_l + stato_l2)
libere_l.write_text(json.dumps({"correzioni": [{"id": "libera-m", "prima": "x", "dopo": "y", "pagine": [1]}],
                                "ritirate": [{"id": "libera-m", "chi": "Una Persona", "quando": "2026-01-02"}]}),
                    encoding="utf-8")
S = {"lanci": [], "verificato": True, "punti_dopo": 0}
out_r = giro(lavoro, S)
lanci_r = list(S["lanci"])
_, stato_r = chiama(go.stato, lavoro)
esito("una correzione libera ritirata non tiene piu' il documento: il lancio dopo rigenera il testo, il documento si "
      "chiude con il certificato, e ne' l'AVVISO ne' stato la contano",
      0 <= posto(lanci_r, "--aggiorna") < posto(lanci_r, "certificato.py") and "libera-m" not in out_r
      # la riga del lancio dice ritirata la correzione ritirata, e non confermata
      and "lc: 1 correzioni libere ritirate, con il ritiro non ancora nel testo, dopo l'ultimo giro" in out_r
      and "confermate" not in out_r
      and "lc: verificato" in stato_r and "correzioni libere" not in stato_r, out_r + str(lanci_r) + stato_r)
(doc_l / "_raw" / "correzioni-libere-esito.json").write_text(json.dumps({"applicate": [], "non_applicate": [
    {"id": "libera-m", "motivo": "testo non trovato"}, {"id": "libera-n", "motivo": "testo non trovato"}]}),
    encoding="utf-8")
non_l, perche_l = go.libere_non_applicate(types.SimpleNamespace(raw=doc_l / "_raw", suf=""))
esito("fra le correzioni libere non applicate di un esito scritto prima del ritiro, la ritirata non si conta",
      [c["id"] for c in non_l] == ["libera-n"] and perche_l == "", str(non_l) + perche_l)

# ---- una voce del campione cambiata in «ok» dopo l'ultimo giro della verifica (controllo.py correggi --codice c:<id>
# --esito corretto): lo stato conta ancora l'errore, e il lancio dopo lo riscrive e chiude il documento
lavoro = lavoro_nuovo("campione-ok")
pdf_sciolto(lavoro, "cp.pdf")
giro(lavoro, {"lanci": [], "punti": 0, "voci": 0})
doc_c = lavoro / "cp"
CAMPI_C = ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento"]


def scrivi_campione(esito_k1):
    with open(doc_c / "_raw" / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI_C, delimiter=";")
        w.writeheader()
        w.writerow({"id": "K1", "tipo": "frase", "pagina": "2", "nel_md": "Una frase.", "esito": esito_k1,
                    "chi": "Una Persona", "quando": "2026-01-01", "commento": ""})


scrivi_campione("errore")
(doc_c / "_raw" / "stato-verifica.json").write_text(json.dumps(
    {"riga": "in corso", "punti_aperti": 0, "simboli_da_confermare": 0,
     "campione": {"estratti": 1, "rivisti": 1, "errori": 1, "errori_id": ["K1"]}}), encoding="utf-8")
S = {"lanci": [], "punti": 0, "punti_dopo": 0, "voci": 0, "dal_campione": True}
out_e = giro(lavoro, S)
lanci_e = list(S["lanci"])
_, stato_e = chiama(go.stato, lavoro)
scrivi_campione("ok")
_, stato_c = chiama(go.stato, lavoro)
S = {"lanci": [], "punti": 0, "punti_dopo": 0, "voci": 0, "dal_campione": True}
out_c = giro(lavoro, S)
lanci_c = list(S["lanci"])
_, stato_c2 = chiama(go.stato, lavoro)
esito("una voce del campione cambiata in «ok» dopo l'ultimo stato: stato lo dice con il comando, il lancio dopo "
      "rilancia verifica.py --aggiorna, scrive il certificato, chiude e consegna; con il campione che dice ancora "
      "errore non si rilancia niente",
      not any("--aggiorna" in x for x in lanci_e)
      and "cp: 1 voci del campione cambiate in «ok» o legate a una correzione libera gia' nel .md (K1)" in stato_c
      and " avanti" in stato_c
      and 0 <= posto(lanci_c, "--aggiorna") < posto(lanci_c, "certificato.py")
      and passi(lavoro, "cp")["pagina"].get("chiuso") is True
      and "consegnato in" in out_c and "NON VERIFICATO" not in out_c and "cp: verificato" in stato_c2,
      out_e + str(lanci_e) + stato_c + out_c + str(lanci_c) + stato_c2)
esito("stato dice le voci del campione registrate come errore con il comando intero dell'anteprima che ne cambia la "
      "risposta in «ok», con il Python che gira e il percorso di controllo.py",
      f'voci del campione registrate come errore: K1. Se la persona dice che una e\' giusta, l\'anteprima che la cambia '
      f'in «ok»: "{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{doc_c / "cp.pdf"}" --chi "<nome della '
      f'persona>" --codice c:<id> --esito corretto --testo "<la ragione della persona>"' in stato_e
      and '--codice c:<id> --libera libera-<id>' in stato_e
      and "registrate come errore" not in stato_c2, stato_e + stato_c2)

# ---- una voce del campione legata a una correzione libera che pdf2md ha gia' applicato (controllo.py correggi
# --libera): lo stato conta ancora l'errore, e il lancio dopo rilancia verifica.py --aggiorna, che la conta fra gli
# errori corretti dalla persona. Legata a una correzione ritirata, o non ancora applicata, non si rilancia niente
lavoro = lavoro_nuovo("campione-legato")
pdf_sciolto(lavoro, "cl.pdf")
giro(lavoro, {"lanci": [], "punti": 0, "voci": 0})
doc_l = lavoro / "cl"
CAMPI_L = ["id", "tipo", "pagina", "nel_md", "esito", "chi", "quando", "commento", "correzione"]
with open(doc_l / "_raw" / "campione.csv", "w", encoding="utf-8-sig", newline="") as h:
    w = csv.DictWriter(h, fieldnames=CAMPI_L, delimiter=";")
    w.writeheader()
    w.writerow({"id": "K1", "tipo": "frase", "pagina": "2", "nel_md": "Una frase.", "esito": "errore",
                "chi": "Una Persona", "quando": "2026-01-01", "commento": "sbagliato: Una frase giusta.",
                "correzione": "libera-x"})
(doc_l / "_raw" / "stato-verifica.json").write_text(json.dumps(
    {"riga": "in corso", "punti_aperti": 0, "simboli_da_confermare": 0,
     "campione": {"estratti": 1, "rivisti": 1, "errori": 1, "errori_id": ["K1"]}}), encoding="utf-8")
legato_go = {}
for caso, ritirate, applicate in (("ritirata", [{"id": "libera-x"}], ["libera-x"]), ("non applicata", [], []),
                                  ("registro rotto", None, ["libera-x"]), ("applicata", [], ["libera-x"])):
    (doc_l / "_raw" / "correzioni-libere.json").write_text("{ rotto" if ritirate is None else json.dumps(
        {"correzioni": [{"id": "libera-x", "prima": "frase.", "dopo": "frase giusta."}], "ritirate": ritirate}),
        encoding="utf-8")
    (doc_l / "_raw" / "correzioni-libere-esito.json").write_text(json.dumps(
        {"applicate": applicate, "non_applicate": []}), encoding="utf-8")
    _, stato_l = chiama(go.stato, lavoro)
    legato_go[caso] = stato_l
esito("una voce del campione legata a una correzione libera gia' applicata e non ritirata: stato la dice da ricontare, "
      "con il comando che rilancia la verifica; legata a una ritirata, a una non applicata, o con il registro delle "
      "libere che non si legge, no",
      "cl: 1 voci del campione cambiate in «ok» o legate a una correzione libera gia' nel .md (K1)" in legato_go["applicata"]
      and " avanti" in legato_go["applicata"].split("cl: 1 voci del campione cambiate")[1]
      and all("legate a una correzione libera" not in legato_go[k]
              for k in ("ritirata", "non applicata", "registro rotto")),
      str(legato_go))

# ---- un documento che la coda non ha preso, con una correzione libera confermata: stato lo dice, e --solo lo mette
# nella coda e porta la correzione nel testo
lavoro = lavoro_nuovo("libera-fuori")
vecchio = lavoro / "bianchi-2010-vecchio"
(vecchio / "_raw" / "mineru-ocr").mkdir(parents=True)
(vecchio / "bianchi-2010-vecchio.pdf").write_bytes(b"%PDF-1.4\n")
(vecchio / "testo.md").write_text("il testo\n", encoding="utf-8")
(vecchio / "_raw" / "mappa.json").write_text("{}", encoding="utf-8")
(vecchio / "_raw" / "mineru-ocr" / "middle_json.json").write_text("{}", encoding="utf-8")
(vecchio / "_raw" / "stato-verifica.json").write_text(json.dumps(
    {"riga": "in corso", "punti_aperti": 0, "simboli_da_confermare": 0, "campione": {}}), encoding="utf-8")
(vecchio / "_raw" / "correzioni-libere.json").write_text(json.dumps(
    {"correzioni": [{"id": "libera-f", "prima": "x", "dopo": "y", "pagine": [1]}]}), encoding="utf-8")
_, stato_f = chiama(go.stato, lavoro)
S = {"lanci": [], "punti": 0, "punti_dopo": 0, "voci": 0}
out_f = giro(lavoro, S, solo="bianchi-2010-vecchio")
esito("un documento fuori dalla coda con una correzione libera confermata: stato dice che aspetta di entrare nella "
      "coda, e avanti --solo ve lo mette e la porta nel testo con verifica.py --aggiorna",
      "bianchi-2010-vecchio: fuori dalla coda; " in stato_f and "1 correzioni libere confermate e non ancora nel "
      "testo: entrano quando il documento entra nella coda" in stato_f and "avanti --solo" in stato_f
      and posto(S["lanci"], "--aggiorna") >= 0
      and (vecchio / "testo.md").read_text(encoding="utf-8").strip() == "il testo con le correzioni libere",
      stato_f + out_f + str(S["lanci"]))

# ---- una prova unanime e sbagliata
lavoro = lavoro_nuovo("sbagliata")
pdf_sciolto(lavoro, "art.pdf")
giro(lavoro, {"lanci": []})
scrivi_letture(lavoro / "_controllo" / "giudici-art-1")
S = {"lanci": [], "prova_letta": "dopo"}
out = giro(lavoro, S)
esito("se i giudici leggono all'unanimita' una prova in modo sbagliato non si applica niente, il testo non si tocca, e "
      "il documento va comunque alla persona con la sua pagina",
      not any("giudici.py applica" in x or "--aggiorna" in x for x in S["lanci"]) and not list((T / "copie").glob("*-go-art*"))
      and passi(lavoro, "art")["applica"]["applicato"] is False and "niente applicato, tutto alla persona" in out
      and "SERVE controllo" in out, out + str(S["lanci"]))

# ---- due documenti: la lettura del secondo mentre il primo aspetta i giudici
lavoro = lavoro_nuovo("due")
pdf_sciolto(lavoro, "alfa.pdf")
pdf_sciolto(lavoro, "beta.pdf")
S = {"lanci": []}
out1 = giro(lavoro, S)
primo = list(S["lanci"])
S = {"lanci": []}
out2 = giro(lavoro, S)
esito("con due PDF il primo lancio si ferma ai giudici del primo senza toccare il secondo; il lancio dopo legge il "
      "secondo mentre il primo aspetta, e chiede i giudici del solo secondo",
      not any("beta" in x for x in primo) and "SERVE giudici - alfa" in out1
      and [x.split()[0] for x in S["lanci"]] == ["pdf2md.py", "lettura_c.py", "verifica.py", "giudici.py"]
      and all("beta" in x for x in S["lanci"]) and "SERVE giudici - beta" in out2 and "SERVE giudici - alfa" not in out2
      and "POI - " in out2, out1 + out2 + str(primo) + str(S["lanci"]))

# ---- cio' che non e' in coda non si tocca; --solo prende un documento che c'e' gia'
lavoro = lavoro_nuovo("solo")
vecchio = lavoro / "rossi-2011-vecchio"
(vecchio / "_raw" / "mineru-ocr").mkdir(parents=True)
(vecchio / "rossi-2011-vecchio.pdf").write_bytes(b"%PDF-1.4\n")
(vecchio / "testo.md").write_text("il testo verificato\n", encoding="utf-8")
(vecchio / "_raw" / "mappa.json").write_text("{}", encoding="utf-8")
(vecchio / "_raw" / "mineru-ocr" / "middle_json.json").write_text("{}", encoding="utf-8")
(vecchio / "_raw" / "scheda.json").write_text('{"doi": "10.1000/buono"}', encoding="utf-8")
S = {"lanci": []}
out = giro(lavoro, S)
esito("un documento che la coda non ha messo in cartella non si tocca: nessun programma parte su di lui",
      [x.split()[0] for x in S["lanci"]] == ["mattino.py"] and "0 documenti in coda" in out, out + str(S["lanci"]))
(vecchio / "certificato.md").write_text(f"- **Testo:** SHA-256 del testo `{certificato.impronta_testo(vecchio / 'testo.md')}`\n", encoding="utf-8")
S = {"lanci": [], "verificato": True, "punti": 0}
out = giro(lavoro, S, solo="rossi-2011-vecchio")
esito("--solo prende in coda un documento gia' verificato: la verifica gira, i giudici e la pagina no, all'editore "
      "non parte niente anche se il DOI c'e', il .md resta com'era, e si arriva al riepilogo",
      [x.split()[0] for x in S["lanci"]] == ["verifica.py", "mattino.py"]
      and (vecchio / "testo.md").read_text(encoding="utf-8") == "il testo verificato\n"
      and "verificato: niente da chiedere alla persona" in out and "FINITO PER ORA" in out and "SERVE" not in out,
      out + str(S["lanci"]))
# la persona lo corregge dopo; e lo stesso se lo ha segnato una versione che non diceva chiuso il documento, o se il certificato non c'e'
rifatti = []
for prima_ in ({}, {"pagina": {"voci": 0, "quando": "2000-01-01T00:00:00"}}, {"certificato": None}):
    if "pagina" in prima_:
        go.Unita(vecchio / "rossi-2011-vecchio.pdf").segna("pagina", voci=0)
    if "certificato" in prima_:
        (vecchio / "certificato.md").unlink()
        (vecchio / "_raw" / "go.json").write_text('{"passi": {}}', encoding="utf-8")
    else:
        (vecchio / "testo.md").write_text(f"il testo corretto {len(rifatti)}\n", encoding="utf-8")
    S = {"lanci": [], "verificato": True, "punti": 0}
    out_v = chiama(go.stato, lavoro)[1] + giro(lavoro, S)
    rifatti.append(("verifica.py rossi-2011-vecchio.pdf" in S["lanci"] and "certificato.py rossi-2011-vecchio.pdf" in S["lanci"] and "rossi-2011-vecchio: consegnato in" in out_v
                    and (vecchio / "testo.md").read_bytes() == (go.USCITA / "rossi-2011-vecchio" / "rossi-2011-vecchio.md").read_bytes()
                    and passi(lavoro, "rossi-2011-vecchio")["pagina"].get("chiuso") is True and ("verificato; il certificato non e' del testo di adesso" in out_v) == ("certificato" not in prima_), S["lanci"], out_v))
esito("un documento entrato in coda gia' verificato e' chiuso come gli altri: se la persona lo corregge dopo, stato lo dice, e il lancio dopo rifa' il certificato e la "
      "consegna; e il certificato che manca si scrive", all(x[0] for x in rifatti), rifatti)
out = giro(lavoro, {"lanci": []}, solo="non-c-e")
esito("--solo con un nome che non e' una cartella del lavoro lo dice, e non lavora niente",
      "ERRORE - --solo non-c-e: non e' una cartella documento del lavoro" in out, out)

# ---- un errore ferma un documento solo
lavoro = lavoro_nuovo("errore")
pdf_sciolto(lavoro, "alfa.pdf")
pdf_sciolto(lavoro, "beta.pdf")
S = {"lanci": [], "cade": ("pdf2md.py",), "cade_per": "alfa"}
out = giro(lavoro, S)
S2 = {"lanci": [], "cade": ("pdf2md.py",), "cade_per": "alfa"}
out2 = giro(lavoro, S2, attesa=lambda s: (_ for _ in ()).throw(AssertionError("aspetta i giudici di beta")))
fermo_scritto = "errore" in passi(lavoro, "alfa")
S3 = {"lanci": []}
out3 = giro(lavoro, S3, riprova=True, attesa=lambda s: (_ for _ in ()).throw(AssertionError("aspetta")))
esito("la lettura che si rompe ferma quel documento con un ERRORE e l'altro va avanti; rilanciata, la coda non lo "
      "ritenta; con --riprova si'",
      "ERRORE - alfa: lettura: pdf2md.py: si rompe apposta. Resta fermo" in out and 'avanti --solo "alfa" --riprova' in out and "SERVE giudici - beta" in out
      and fermo_scritto and not any("alfa" in x for x in S2["lanci"])
      and any(x.startswith("pdf2md.py alfa") for x in S3["lanci"]) and "errore" not in passi(lavoro, "alfa"),
      out + out2 + out3 + str(S2["lanci"]) + str(S3["lanci"]))
righe_e = out.splitlines()
esito("la riga ERRORE del documento fermo viene dopo le righe degli altri documenti e le loro SERVE, con gli AVVISO, "
      "prima della sola riga che chiude",
      0 <= max(k for k, x in enumerate(righe_e) if "beta" in x) < next(k for k, x in enumerate(righe_e)
                                                                       if x.startswith("ERRORE - alfa"))
      and righe_e[-1].startswith("POI - ") and out.count("ERRORE - alfa") == 1, out)

# ---- --rinomina: niente parte prima della conferma
lavoro = lavoro_nuovo("rinomina")
pdf_sciolto(lavoro, "1-s2.0-S001.pdf", doi="10.1000/buono", testo="Measurement of turbulence in heated channels\nA. Rossi")
pdf_sciolto(lavoro, "citato.pdf", doi="10.1000/buono", testo="Un altro lavoro, che cita quel DOI")
pdf_sciolto(lavoro, "senza doi.pdf")
S = {"lanci": []}
out = giro(lavoro, S, rinomina=True)
esito("con --rinomina il primo lancio stampa l'elenco dei nomi e si ferma: nessun programma parte, nessuna cartella "
      "nasce; il nome viene da Crossref, e un DOI i cui dati non sono del documento non si usa",
      S["lanci"] == [] and "SERVE nomi" in out and "1-s2.0-S001.pdf -> rossi-2020-heated-channels   (Crossref" in out
      and "citato.pdf -> citato   (nome d'arrivo; il DOI 10.1000/buono in prima pagina e' di un altro lavoro" in out
      and "senza doi.pdf -> senza-doi   (nome d'arrivo; nessun DOI nel PDF)" in out
      and not [x for x in lavoro.iterdir() if x.is_dir() and not x.name.startswith("_")], out)
rc1, d1 = chiama(go.cambia_nome, lavoro, "senza doi.pdf", "Nome Storto")
rc2, d2 = chiama(go.cambia_nome, lavoro, "senza doi.pdf", "rossi-2020-heated-channels")
rc3, d3 = chiama(go.cambia_nome, lavoro, "senza doi.pdf", "bianchi-2019-canali")
esito("un nome dell'elenco si cambia prima della conferma, se e' valido e non e' gia' di un altro",
      (rc1, rc2, rc3) == (1, 1, 0) and "senza doi.pdf -> bianchi-2019-canali   (scelto dalla persona" in d3, d1 + d2 + d3)
pdf_sciolto(lavoro, "arrivato dopo.pdf")
S = {"lanci": []}
out = giro(lavoro, S, rinomina=True, confermati=True)
scheda = (lavoro / "rossi-2020-heated-channels" / "_raw" / "scheda.json")
esito("alla conferma le cartelle nascono con i nomi mostrati, con la scheda di Crossref; il PDF arrivato dopo "
      "l'elenco resta dov'e' e si chiede il suo nome, e finche' un nome aspetta la coda non parte",
      (lavoro / "rossi-2020-heated-channels" / "rossi-2020-heated-channels.pdf").is_file()
      and (lavoro / "bianchi-2019-canali" / "bianchi-2019-canali.pdf").is_file() and (lavoro / "citato").is_dir()
      and json.loads(scheda.read_text(encoding="utf-8"))["crossref"]["anno"] == "2020"
      and json.loads((lavoro / "citato" / "_raw" / "scheda.json").read_text(encoding="utf-8"))["doi"] is None
      and (lavoro / "arrivato dopo.pdf").is_file() and "arrivato dopo.pdf -> arrivato-dopo" in out
      and out.count(" -> ") == 1 and S["lanci"] == [], out + str(S["lanci"]))
S = {"lanci": []}
out = giro(lavoro, S, rinomina=True, confermati=True)
esito("confermato anche quello, la coda parte dicendo su quale cartella lavora, e il rilancio che stampa tiene "
      "--rinomina",
      (lavoro / "arrivato-dopo").is_dir() and S["lanci"] and f"GO - cartella dei documenti: {lavoro}" in out and "POI - fatto cio' che SERVE, rilancia in background: " in out
      and out.split("POI - ")[-1].rstrip().endswith(" avanti --rinomina"), out)

# ---- il testo dell'editore
lavoro = lavoro_nuovo("editore")
pdf_sciolto(lavoro, "con doi.pdf", doi="10.1000/buono", testo="Measurement of turbulence in heated channels")
S = {"lanci": []}
out = giro(lavoro, S)
esito("di un documento con il DOI il testo dell'editore si chiede dopo la verifica e prima dei giudici, e se "
      "l'editore non lo da' il documento va avanti",
      0 <= posto(S["lanci"], "verifica.py") < posto(S["lanci"], "editore.py cerca") < posto(S["lanci"], "giudici.py prepara")
      and not any("editore.py confronta" in x for x in S["lanci"]) and "l'editore non ha dato il testo" in out
      and "SERVE giudici - con-doi" in out, out + str(S["lanci"]))

# ---- le letture a meta', e quelle che non arrivano
lavoro = lavoro_nuovo("letture")
pdf_sciolto(lavoro, "art.pdf")
giro(lavoro, {"lanci": []})
c = lavoro / "_controllo" / "giudici-art-1"
scrivi_letture(c, giudici=(1, 2))
scrivi_letture(c, quali=("R0001",), giudici=(3,))
a_meta = [f.name for f in go.letture_che_mancano(c)]
# un giudice lento resta fermo minuti fra una scrittura e l'altra: un file fermo da un pezzo non e' ancora finito
vecchio_di = time.time() - 3600
os.utime(c / "letture" / "lotto-1-giudice-3.txt", (vecchio_di, vecchio_di))
ferme = [f.name for f in go.letture_che_mancano(c)]
f3 = c / "letture" / "lotto-1-giudice-3.txt"
f3.write_text(f3.read_text(encoding="utf-8") + "=== FINE\n", encoding="utf-8")
finite = go.letture_che_mancano(c)
f3.unlink()
esito("un file di letture a cui manca una risposta non vale finche' il giudice non scrive la riga della fine, "
      "nemmeno fermo da un'ora; con la riga della fine vale, e la risposta che manca la decide chi legge le "
      "letture; un file che non c'e' manca",
      a_meta == ["lotto-1-giudice-3.md"] and ferme == ["lotto-1-giudice-3.md"] and finite == []
      and [f.name for f in go.letture_che_mancano(c)] == ["lotto-1-giudice-3.md"], str(a_meta) + str(ferme) + str(finite))
# un file completo scritto con il segno iniziale, e senza la riga della fine, e' finito: la prima testata si
# riconosce come la riconosce giudici.py, che toglie il segno
f3.write_bytes(b"\xef\xbb\xbf" + "".join(f"=== {r_}\ntesto: x\ndubbi:\n" for r_ in ("R0001", "R0002")).encode("utf-8"))
con_il_segno = go.letture_che_mancano(c)
f3.unlink()
esito("un file di letture completo scritto con il segno iniziale di UTF-8 non manca: la sua prima testata si legge",
      con_il_segno == [], str(con_il_segno))
# finche' il tempo non e' scaduto la coda aspetta, e non richiede
out1 = giro(lavoro, {"lanci": []})


def lancio_scaduto():
    S = {"lanci": []}
    notte.esegui = programmi(S)
    go.time = orologio(nessuna_attesa)
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        go.avanti(lavoro, attesa=0)
    return uscita.getvalue(), S["lanci"]


s1, l1 = lancio_scaduto()
s2, l2 = lancio_scaduto()
s3, l3 = lancio_scaduto()
esito("le letture che non arrivano si richiedono, le sole che mancano, due volte; alla terza la coda non resta "
      "ferma: niente applicato, tutto alla persona con la sua pagina",
      "ATTESA" in out1 and all("SERVE giudici - art" in x and "lotto-1-giudice-3.md" in x
                               and "lotto-1-giudice-1.md" not in x for x in (s1, s2))
      and "le letture dei giudici non sono complete: niente applicato" in s3 and "SERVE controllo" in s3
      and not any("giudici.py applica" in x for x in l1 + l2 + l3)
      and passi(lavoro, "art")["applica"]["applicato"] is False, out1 + s1 + s2 + s3)

# ---- un libro: ogni sezione e' un documento della coda, con il suo file dei passi
lavoro = lavoro_nuovo("libro")
libro = lavoro / "rossi-2017-manuale"
(libro / "_raw").mkdir(parents=True)
(libro / "rossi-2017-manuale.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
(libro / "_raw" / "capitoli-coda.json").write_text('{"01-uno": "1-9", "02-due": "10-20"}', encoding="utf-8")
S = {"lanci": []}
out1 = giro(lavoro, S, solo="rossi-2017-manuale")
l1 = list(S["lanci"])
scrivi_letture(lavoro / "_controllo" / "giudici-rossi-2017-manuale-01-uno-1")
S = {"lanci": []}
out2 = giro(lavoro, S, solo="rossi-2017-manuale")
p1 = json.loads((libro / "_raw" / "go-01-uno.json").read_text(encoding="utf-8"))["passi"] \
    if (libro / "_raw" / "go-01-uno.json").exists() else {}
l2 = list(S["lanci"])
S = {"lanci": []}
out3 = giro(lavoro, S, solo="rossi-2017-manuale")
esito("di un libro la coda lavora una sezione alla volta, con le sue pagine e il suo nome: la lettura, i giudici con "
      "il nome della sezione, mai l'editore; un controllo pronto si dice subito, prima di leggere la sezione dopo, e "
      "ogni sezione ha i suoi passi, il suo controllo e il suo comando per chiuderlo",
      l1[:2] == ["pdf2md.py rossi-2017-manuale.pdf --pagine 1-9 --nome 01-uno",
                 "lettura_c.py rossi-2017-manuale.pdf --nome 01-uno"]
      and "verifica.py rossi-2017-manuale.pdf --nome 01-uno" in l1
      and any(x.startswith("giudici.py prepara giudici-rossi-2017-manuale-01-uno-1 rossi-2017-manuale.pdf::01-uno")
              for x in l1)
      and not any(x.startswith("editore.py") or "02-due" in x for x in l1 + [])
      and "SERVE giudici - rossi-2017-manuale / 01-uno" in out1
      and any(x.startswith("controllo.py prepara rossi-2017-manuale.pdf --nome 01-uno") for x in l2)
      and not any("02-due" in x for x in l2)
      and S["lanci"][0] == "pdf2md.py rossi-2017-manuale.pdf --pagine 10-20 --nome 02-due"
      and not any(x.startswith("editore.py") for x in l2 + S["lanci"])
      and p1.get("pagina", {}).get("chat") is True
      and f'controllato "rossi-2017-manuale" --nome "01-uno" --chi "<nome della persona>"' in out2
      and 'messaggio "' + str(libro / "rossi-2017-manuale.pdf") + '" --nome "01-uno"' in out2
      and "SERVE giudici - rossi-2017-manuale / 02-due" in out3 and out3.count("SERVE controllo") == 1,
      out1 + out2 + out3 + str(l1) + str(l2) + str(S["lanci"]))

# ---- una sezione sola di un libro: --solo con --nome lavora quella, e le altre restano come sono
lavoro = lavoro_nuovo("libro-una-sezione")
libro = lavoro / "bianchi-2019-trattato"
(libro / "_raw").mkdir(parents=True)
(libro / "bianchi-2019-trattato.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
(libro / "_raw" / "capitoli-coda.json").write_text('{"01-uno": "1-9", "02-due": "10-20"}', encoding="utf-8")
S = {"lanci": []}
out_s = giro(lavoro, S, solo="bianchi-2019-trattato", sezione="02-due")
l_s = list(S["lanci"])
S = {"lanci": []}
out_m = giro(lavoro, S, solo="bianchi-2019-trattato", sezione="09-manca")
esito("con --solo e --nome la coda lavora la sola sezione nominata: le altre non si leggono e non si chiedono, e il "
      "rilancio porta --nome; una sezione che non c'e' si dice con un ERRORE, e niente parte",
      l_s[:2] == ["pdf2md.py bianchi-2019-trattato.pdf --pagine 10-20 --nome 02-due",
                  "lettura_c.py bianchi-2019-trattato.pdf --nome 02-due"]
      and not any("01-uno" in x for x in l_s) and "SERVE giudici - bianchi-2019-trattato / 02-due" in out_s
      and "01-uno" not in out_s and 'avanti --solo "bianchi-2019-trattato" --nome "02-due"' in out_s
      and not (libro / "_raw" / "go-01-uno.json").exists()
      and "ERRORE - --nome 09-manca: bianchi-2019-trattato non ha una sezione con questo nome" in out_m
      and S["lanci"] == [], out_s + out_m + str(l_s) + str(S["lanci"]))

# ---- due lanci insieme
lavoro = lavoro_nuovo("insieme")
(lavoro / "_controllo").mkdir()
with go.Blocco(lavoro / "_controllo" / "go.lock") as preso:
    S = {"lanci": []}
    out = giro(lavoro, S)
libero = giro(lavoro, {"lanci": []})
esito("mentre un lancio lavora una cartella, un secondo non parte e lo dice; finito il primo, parte",
      preso and "GIA' IN CORSO" in out and S["lanci"] == [] and "FINITO PER ORA" in libero, out + libero)

# ---- la porta: i PDF da convertire entrano di qui, e restano dove sono


def pdf_nella_porta(porta, nome, doi=None, testo=""):
    """Come pdf_sciolto, ma nella porta e con byte propri: l'impronta distingue i file, e due PDF
    con gli stessi byte sono lo stesso PDF."""
    (porta / nome).write_bytes(("%PDF-1.4" + chr(10) + nome).encode("ascii"))
    META[nome] = {"Subject": f"doi:{doi}"} if doi else {}
    TESTI[nome] = testo


lavoro = lavoro_nuovo("porta")
IN = T / "porta" / "_IN"
IN.mkdir(parents=True)
pdf_nella_porta(IN, "uno.pdf")
S = {"lanci": []}
out = giro(lavoro, S, ingresso=IN)
conto = json.loads((lavoro / "_controllo" / go.INGRESSO_PRESI).read_text(encoding="utf-8"))
esito("dalla porta il PDF entra in coda come copia, e l'originale resta nella porta",
      (IN / "uno.pdf").exists() and (lavoro / "uno" / "uno.pdf").exists()
      and len(conto) == 1 and list(conto.values())[0]["file"] == "uno.pdf"
      and not (lavoro / "uno.pdf").exists() and "preso dalla porta" in out, out)

# il secondo giro non lo riprende: il conto lo dice per l'impronta dei byte
out2 = giro(lavoro, {"lanci": []}, ingresso=IN)
esito("un PDF che resta nella porta non rientra in coda al giro dopo",
      not (lavoro / "uno-2.pdf").exists() and not (lavoro / "uno-2").exists()
      and len(json.loads((lavoro / "_controllo" / go.INGRESSO_PRESI).read_text(encoding="utf-8"))) == 1
      and "preso dalla porta" not in out2, out2)

# gli stessi byte con un altro nome sono lo stesso PDF
(IN / "uno.pdf").rename(IN / "ribattezzato.pdf")
META["ribattezzato.pdf"], TESTI["ribattezzato.pdf"] = {}, ""
out3 = giro(lavoro, {"lanci": []}, ingresso=IN)
esito("lo stesso PDF rimesso nella porta con un altro nome non entra due volte",
      not (lavoro / "ribattezzato").exists() and "preso dalla porta" not in out3, out3)

# un PDF che si chiama come un file che c'e' gia' fra i documenti
pdf_nella_porta(IN, "due.pdf")
(lavoro / "due.pdf").write_bytes(("%PDF-1.4" + chr(10) + "altri byte").encode("ascii"))
META["due.pdf"], TESTI["due.pdf"] = {}, ""
out4 = giro(lavoro, {"lanci": []}, ingresso=IN)
esito("un PDF che si chiama come uno che c'e' gia' fra i documenti prende -2, e i due restano due",
      (IN / "due.pdf").exists() and (lavoro / "due" / "due.pdf").exists()
      and (lavoro / "due-2" / "due-2.pdf").exists(), out4)

# una porta che non c'e' non si crea: un luogo scritto male lavorerebbe su una cartella vuota senza dirlo. Non
# ferma la coda, e lo dicono la riga della porta e un AVVISO, a ogni giro
lavoro = lavoro_nuovo("senza-porta")
mai_vista = T / "senza-porta" / "mai-vista"
out5 = giro(lavoro, {"lanci": []}, ingresso=mai_vista)
esito("una porta che non c'e' non si crea e non ferma la coda, e la riga della porta e un AVVISO lo dicono",
      "FINITO PER ORA" in out5 and "(non c'e')" in out5 and f"AVVISO - la porta `{mai_vista}` non c'è" in out5
      and not mai_vista.exists() and not (lavoro / "_controllo" / go.INGRESSO_PRESI).exists(), out5)
out5b = giro(lavoro, {"lanci": []}, ingresso=mai_vista)
esito("la porta che non c'e' si dice anche al giro dopo, e ancora non si crea",
      f"AVVISO - la porta `{mai_vista}` non c'è" in out5b and not mai_vista.exists(), out5b)

# due file con gli stessi byte sono lo stesso PDF, anche nello stesso giro
lavoro = lavoro_nuovo("doppioni")
IN2 = T / "doppioni" / "_IN"
IN2.mkdir(parents=True)
pdf_nella_porta(IN2, "a.pdf")
(IN2 / "b.pdf").write_bytes((IN2 / "a.pdf").read_bytes())
META["b.pdf"], TESTI["b.pdf"] = {}, ""
out6 = giro(lavoro, {"lanci": []}, ingresso=IN2)
esito("due file della porta con gli stessi byte sono lo stesso PDF: uno entra, l'altro si dice e resta",
      out6.count("preso dalla porta") == 1 and "gli stessi byte di a.pdf" in out6
      and (IN2 / "b.pdf").exists() and not (lavoro / "b").exists()
      and len(json.loads((lavoro / "_controllo" / go.INGRESSO_PRESI).read_text(encoding="utf-8"))) == 1, out6)

# la porta dentro i documenti non da' niente
lavoro = lavoro_nuovo("dentro")
pdf_sciolto(lavoro, "sciolto.pdf")
out7 = giro(lavoro, {"lanci": []}, ingresso=lavoro)
esito("una porta che e' la cartella dei documenti non da' niente, e lo dice: un PDF sciolto non entra due volte",
      "sono una dentro l'altra" in out7 and not (lavoro / "sciolto-2.pdf").exists()
      and (lavoro / "sciolto").is_dir(), out7)

# un PDF in una sottocartella della porta si dice
lavoro = lavoro_nuovo("sottocartella")
IN3 = T / "sottocartella" / "_IN"
(IN3 / "da-leggere").mkdir(parents=True)
(IN3 / "da-leggere" / "quattro.pdf").write_bytes(b"%PDF-1.4")
out8 = giro(lavoro, {"lanci": []}, ingresso=IN3)
esito("un PDF in una sottocartella della porta non si prende, e si dice quanti sono",
      "la cartella `da-leggere` porta 1 PDF" in out8
      and not (lavoro / "_controllo" / go.INGRESSO_PRESI).exists(), out8)

# il conto che non si scrive: i PDF rientrerebbero, e si dice
lavoro = lavoro_nuovo("conto-rotto")
IN4 = T / "conto-rotto" / "_IN"
IN4.mkdir(parents=True)
pdf_nella_porta(IN4, "cinque.pdf")
scrivi_vero = go.scrivi_json


def scrivi_rotto(f, dati):
    if f.name == go.INGRESSO_PRESI:
        raise OSError("il disco dice no")
    return scrivi_vero(f, dati)


go.scrivi_json = scrivi_rotto
out9 = giro(lavoro, {"lanci": []}, ingresso=IN4)
go.scrivi_json = scrivi_vero
esito("il conto di cio' che la porta ha dato che non si scrive si dice, e il documento va avanti comunque",
      "il conto di ciò che la porta ha dato non si scrive" in out9
      and "1 PDF rientrerebbero in coda" in out9 and (lavoro / "cinque").is_dir(), out9)

# un PDF della porta che non si legge
lavoro = lavoro_nuovo("non-si-legge")
IN5 = T / "non-si-legge" / "_IN"
IN5.mkdir(parents=True)
pdf_nella_porta(IN5, "sei.pdf")
impronta_vera = go.impronta_dei_byte
go.impronta_dei_byte = lambda f: (_ for _ in ()).throw(OSError("sparito mentre lo leggevo"))
out10 = giro(lavoro, {"lanci": []}, ingresso=IN5)
go.impronta_dei_byte = impronta_vera
esito("un PDF della porta che non si legge si dice, resta dov'e', e gli altri documenti vanno avanti",
      "non si prende dalla porta" in out10 and (IN5 / "sei.pdf").exists()
      and not (lavoro / "sei").exists(), out10)

# un PDF che un altro programma tiene aperto: per un istante, ed entra in coda; per sempre, e resta dov'e', senza una cartella vuota che ne prenda il nome
def tenuto_da_un_altro(vera, volte):
    """Il sistema rifiuta l'azione su un percorso le prime volte."""
    rifiuti = {}

    def azione(self, *a):
        rifiuti[self] = rifiuti.get(self, 0) + 1
        if rifiuti[self] <= volte:
            raise PermissionError(13, "aperto in un altro programma")
        return vera(self, *a)
    return azione


vere, attese_vere, tenuti = (Path.rename, Path.rmdir), persona.ATTESE_SOSTITUZIONE, {}
persona.ATTESE_SOSTITUZIONE = (0, 0)
for caso, volte in (("per un istante", 2), ("per sempre", 9)):
    lavoro = lavoro_nuovo("tenuto-" + caso.split()[-1])
    IN6 = lavoro.parent / "_IN"
    IN6.mkdir()
    pdf_nella_porta(IN6, "sette.pdf")
    pdf_sciolto(lavoro, "otto.pdf")
    Path.rename, Path.rmdir = tenuto_da_un_altro(vere[0], volte), tenuto_da_un_altro(vere[1], 2)
    try:
        out11 = giro(lavoro, {"lanci": []}, ingresso=IN6)
    finally:
        Path.rename, Path.rmdir = vere
    tenuti[caso] = (out11, sorted(p.name for p in lavoro.iterdir() if p.name.startswith(("sette", "otto"))))
persona.ATTESE_SOSTITUZIONE = attese_vere
esito("un PDF che un altro programma tiene aperto per un istante entra in coda, dalla porta e fra i documenti; uno che tiene per sempre resta dov'e', si dice, e della sua cartella non resta niente",
      tenuti["per un istante"][1] == ["otto", "sette"] and "resta dov'" not in tenuti["per un istante"][0]
      and tenuti["per sempre"][1] == ["otto.pdf", "sette.pdf.parziale"] and "`sette.pdf` non si prende dalla porta (PermissionError" in tenuti["per sempre"][0]
      and "`otto.pdf`: non si mette nella sua cartella (PermissionError" in tenuti["per sempre"][0], str(tenuti))

# ---- la consegna: una volta per giro, e quando non si scrive
class UnitaFinta:
    """Quel poco di un'Unita che la consegna guarda: la cartella del documento e l'etichetta."""

    def __init__(self, cart, etichetta):
        self.cart, self.etichetta = cart, etichetta

    def segna(self, passo, **campi):
        pass


libro = T / "consegna-libro" / "lavoro" / "un-libro"
libro.mkdir(parents=True)
(libro / "un-libro.pdf").write_bytes(b"%PDF-1.4")
(libro / "01-uno.md").write_text("# Uno" + chr(10), encoding="utf-8")
(libro / "02-due.md").write_text("# Due" + chr(10), encoding="utf-8")
OUT_LIBRO = T / "consegna-libro" / "_OUT"
g_libro = go.Giro(libro.parent, None, uscita=OUT_LIBRO)
vera = go.consegna.consegna
conta = {"quante": 0}


def consegna_contata(*a):
    conta["quante"] += 1
    return vera(*a)


go.consegna.consegna = consegna_contata
uscita_libro = io.StringIO()
with contextlib.redirect_stdout(uscita_libro):
    go.fuori(UnitaFinta(libro, "un-libro / 01-uno"), g_libro)
    # fra le due sezioni il testo della seconda cambia, come quando le sue correzioni arrivano dopo
    (libro / "02-due.md").write_text("# Due, corretta" + chr(10), encoding="utf-8")
    go.fuori(UnitaFinta(libro, "un-libro / 02-due"), g_libro)
    go.consegna_i_segnati(g_libro)
go.consegna.consegna = vera
esito("un libro si consegna una volta per giro, non una per sezione: il PDF e le figure non si ricopiano",
      conta["quante"] == 1 and uscita_libro.getvalue().count("consegnato NON VERIFICATO in") == 1
      and (OUT_LIBRO / "un-libro" / "01-uno.md").is_file()
      and (OUT_LIBRO / "un-libro" / "02-due.md").is_file(),
      uscita_libro.getvalue() + f" chiamate: {conta['quante']}")

esito("il testo consegnato di una sezione e' quello corretto, anche se un'altra sezione e' arrivata prima",
      (OUT_LIBRO / "un-libro" / "02-due.md").read_text(encoding="utf-8").strip() == "# Due, corretta",
      (OUT_LIBRO / "un-libro" / "02-due.md").read_text(encoding="utf-8"))

g_rotta = go.Giro(libro.parent, None, uscita=OUT_LIBRO)
go.consegna.consegna = lambda *a: (_ for _ in ()).throw(ValueError("il disco dice no"))
with contextlib.redirect_stdout(io.StringIO()):
    go.fuori(UnitaFinta(libro, "un-libro / 01-uno"), g_rotta)
    go.consegna_i_segnati(g_rotta)
go.consegna.consegna = vera
esito("una consegna che non si scrive non ferma il documento e si dice, con il nome dell'errore",
      len(g_rotta.avvisi) == 1 and "la consegna non si scrive" in g_rotta.avvisi[0]
      and "ValueError: il disco dice no" in g_rotta.avvisi[0]
      and "un-libro / 01-uno" in g_rotta.avvisi[0], str(g_rotta.avvisi))

# ---- stato vede anche i documenti che la coda non ha preso
lavoro_v = lavoro_nuovo("stato-vecchi")
art_v = lavoro_v / "li-2011-vecchio"
(art_v / "_raw").mkdir(parents=True)
(art_v / "li-2011-vecchio.pdf").write_bytes(b"%PDF-1.4\n")
(art_v / "testo.md").write_text("il testo\n", encoding="utf-8")
(art_v / "_raw" / "stato-verifica.json").write_text(json.dumps({"riga": "verificato il 2026-11-29 da Una Persona"}),
                                                   encoding="utf-8")
libro_v = lavoro_v / "bergman-2017-libro"
(libro_v / "_raw").mkdir(parents=True)
(libro_v / "bergman-2017-libro.pdf").write_bytes(b"%PDF-1.4\n")
(libro_v / "_raw" / "stato-verifica-01-introduction.json").write_text(json.dumps(
    {"riga": "in corso", "punti_aperti": 312, "simboli_da_confermare": 4, "campione": {}}), encoding="utf-8")
senza_v = lavoro_v / "nuovo-senza-stato"
senza_v.mkdir()
(senza_v / "nuovo-senza-stato.pdf").write_bytes(b"%PDF-1.4\n")
prima_v = sorted((str(x), x.stat().st_mtime_ns) for x in lavoro_v.rglob("*"))
rc_v, detto_v = chiama(go.stato, lavoro_v)
esito("stato dice anche i documenti lavorati prima della coda, con lo stato della verifica, di un libro sezione per "
      "sezione, e non dice che la coda e' vuota come se non ci fosse niente; e non scrive niente",
      rc_v == 0 and "li-2011-vecchio: fuori dalla coda; verificato" in detto_v
      and "bergman-2017-libro / 01-introduction: fuori dalla coda; 312 punti aperti, 4 simboli da confermare" in detto_v
      and "nuovo-senza-stato: fuori dalla coda; la verifica non ha scritto uno stato" in detto_v
      and "3 fuori dalla coda" in detto_v and "avanti --solo" in detto_v
      and "i documenti fuori dalla coda sono detti sopra" in detto_v
      and sorted((str(x), x.stat().st_mtime_ns) for x in lavoro_v.rglob("*")) == prima_v, detto_v)

# ---- una copia del lavoro porta gli stati dell'originale, con i suoi percorsi: la copia non li usa fuori da se'
originale = lavoro_nuovo("originale")
pdf_sciolto(originale, "art.pdf")
giro(originale, {"lanci": []})
scrivi_letture(originale / "_controllo" / "giudici-art-1")
import shutil  # noqa: E402
copia_l = T / "copia" / "lavoro"
shutil.copytree(originale, copia_l)
S_c = {"lanci": []}
out_c = giro(copia_l, S_c)
decidi_c = [x for x in S_c["lanci"] if x.startswith("giudici.py decidi")]
esito("una copia intera del lavoro, con gli stati che portano i percorsi dell'originale, decide e applica sulla "
      "propria cartella dei giudici, e l'originale non si tocca",
      decidi_c and (copia_l / "_controllo" / "giudici-art-1" / "_segreto" / "esito.json").is_file()
      and not (originale / "_controllo" / "giudici-art-1" / "_segreto" / "esito.json").exists()
      and str(originale) not in out_c, out_c + str(S_c["lanci"]))
solo_doc = T / "copia-del-solo-documento" / "lavoro"
solo_doc.mkdir(parents=True)
shutil.copytree(originale / "art", solo_doc / "art")
(originale / "_controllo" / "giudici-art-1" / "_segreto" / "esito.json").unlink(missing_ok=True)
S_d = {"lanci": []}
out_d = giro(solo_doc, S_d)
esito("una copia del solo documento, senza la cartella dei giudici, non va a leggere e scrivere in quella "
      "dell'originale: il documento si ferma e lo dice",
      not any(x.startswith("giudici.py") for x in S_d["lanci"])
      and not (originale / "_controllo" / "giudici-art-1" / "_segreto" / "esito.json").exists()
      and "ERRORE - art: lo stato della coda porta" in out_d and "non sta nella cartella dei documenti" in out_d,
      out_d + str(S_d["lanci"]))

# lo stato dice che cosa aspetta nella porta
# stato, con la porta e i documenti della stessa situazione: due PDF nella porta, uno gia' preso
lavoro_s = lavoro_nuovo("stato-porta")
IN_S = T / "stato-porta" / "_IN"
IN_S.mkdir(parents=True)
pdf_nella_porta(IN_S, "preso.pdf")
pdf_nella_porta(IN_S, "da-prendere.pdf")
giro(lavoro_s, {"lanci": []}, ingresso=IN_S)
(IN_S / "da-prendere.pdf").write_bytes(b"%PDF-1.4" + chr(10).encode() + b"da-prendere")
rc_s, detto_s = chiama(go.stato, lavoro_s, IN_S)
esito("stato dice la porta, quanti PDF aspettano e quanti sono gia' presi, sui conti di quella porta",
      rc_s == 0 and f"porta: {IN_S}" in detto_s and "1 da prendere, 2 gia' presi" in detto_s, detto_s)

# il rilancio porta le cartelle del lancio: senza, un giro di prova consegnerebbe nei luoghi
rilancio = go.comando(lavoro_s, IN_S, T / "stato-porta" / "_OUT")
esito("il comando del rilancio porta la cartella dei documenti, la porta e la consegna del lancio",
      f'--lavoro "{lavoro_s}"' in rilancio and f'--ingresso "{IN_S}"' in rilancio
      and f'--uscita "{T / "stato-porta" / "_OUT"}"' in rilancio, rilancio)
esito("il comando non porta le cartelle che sono quelle dei luoghi",
      "--ingresso" not in go.comando(lavoro_s, go.INGRESSO, go.USCITA)
      and "--uscita" not in go.comando(lavoro_s, go.INGRESSO, go.USCITA), go.comando(lavoro_s, go.INGRESSO, go.USCITA))

# una porta scritta con un percorso relativo non evade la guardia dei documenti
import os as _os
_prima = Path.cwd()
_os.chdir(lavoro_s.parent)
lavoro_rel = lavoro_nuovo("relativa")
pdf_sciolto(lavoro_rel, "uno.pdf")
out_rel = giro(lavoro_rel, {"lanci": []}, ingresso=Path(_os.path.relpath(lavoro_rel, _os.getcwd())))
_os.chdir(_prima)
esito("una porta scritta con un percorso relativo non evade la guardia: niente si prende due volte",
      "sono una dentro l'altra" in out_rel and not (lavoro_rel / "uno-2.pdf").exists(), out_rel)

# la riga di cio' che non ferma un documento ha un tipo suo, che la sessione non legge come un documento fermo
esito("la riga di un avviso e' di tipo AVVISO, e non ERRORE, che per la sessione e' un documento fermo",
      go.riga_di_avviso("la porta non si legge") == "AVVISO - la porta non si legge",
      go.riga_di_avviso("la porta non si legge"))

# la persona risponde mentre la verifica della coda lavora: si rilancia lei, due volte al piu'; un altro errore, o un altro programma, ferma subito
volte_, vera_, dorme_ = {}, go.notte.esegui, go.time.sleep
go.time.sleep = lambda _: None
for caso_, (script_, uscite_) in {"una volta": ("verifica.py", [go.persona.Registro.CAMBIATO, ""]), "sempre": ("verifica.py", [go.persona.Registro.CAMBIATO] * 9), "un altro errore": ("verifica.py", ["il disco e' pieno", ""]),
                                  "un altro programma": ("controllo.py", [go.persona.Registro.CAMBIATO, ""])}.items():
    chiamate_, resta_ = [], iter(uscite_)
    go.notte.esegui = lambda script, *a, registro, _r=resta_, _c=chiamate_: (_c.append(script), (lambda u: (not u, "registro.csv " + u))(next(_r)))[1]
    try:
        go.Giro(lavoro_s, None).corri(None, "verifica", script_)
        volte_[caso_] = ("avanti", len(chiamate_))
    except go.Fermo:
        volte_[caso_] = ("fermo", len(chiamate_))
go.notte.esegui, go.time.sleep = vera_, dorme_
esito("se il registro cambia mentre la verifica della coda lavora, lei si rilancia due volte al piu', e il documento non resta fermo per un errore che non c'e' piu'",
      volte_ == {"una volta": ("avanti", 2), "sempre": ("fermo", 3), "un altro errore": ("fermo", 1), "un altro programma": ("fermo", 1)}, str(volte_))

g_guai = go.Giro(lavoro_s, None)
g_guai.problemi.append("doc: un PDF lungo senza indice")
g_guai.avvisi.append("la porta non si legge")
esito("cio' per cui un documento e' fermo non dice che niente si e' fermato, e viene prima di cio' che non ferma",
      go.righe_dei_guai(g_guai) == ["ERRORE - doc: un PDF lungo senza indice",
                                    "AVVISO - la porta non si legge"],
      str(go.righe_dei_guai(g_guai)))

out_solo = giro(lavoro_s, {"lanci": []}, solo="non-c-e")
esito("--solo con un nome che non e' una cartella del lavoro e' un ERRORE, non un AVVISO",
      "non e' una cartella documento del lavoro" in out_solo
      and "AVVISO - " not in out_solo, out_solo)

# ---- la rilettura: dei sub-agent rileggono tutto il testo sulle pagine, e la persona trova le correzioni gia' scritte
def scrivi_rilettura(consegna, corretti=None, saltati=(), lettore=None):
    """Cio' che scrive un lettore della consegna, o tutti."""
    for L, x in enumerate(json.loads((consegna / "elenco.json").read_text(encoding="utf-8"))["lettori"], 1):
        if lettore not in (None, L):
            continue
        righe = []
        for v in x["voci"]:
            if v["codice"] in saltati:
                continue
            c = (corretti or {}).get(v["codice"])
            righe += [f"=== {v['codice']} corretto", "PERCHE: manca il segno", f"PRIMA: {c[0]}", f"DOPO: {c[1]}"] if c else [f"=== {v['codice']} giusto"]
        (consegna / "letture" / f"lettore-{L}.txt").write_text("\n".join(righe + ["=== FINE"]) + "\n", encoding="utf-8")


def conto(lavoro, cartella):
    return rilettura.leggi(lavoro / cartella / "_raw", "")


def mandato(f):
    """Il modello che un mandato dichiara, e il testo che resta tolto cio' che lo distingue dall'altro."""
    t = f.read_text(encoding="utf-8")
    testa, corpo = t.split("---\n", 2)[1:]
    return next(r for r in testa.splitlines() if r.startswith("model:")), corpo


if all(f.is_file() for f in MANDATI):
    dichiarati, corpi = zip(*(mandato(f) for f in MANDATI))
    esito("le due letture hanno lo stesso mandato e due modelli diversi", len(set(corpi)) == 1 and len(set(dichiarati)) == len(MANDATI) == rilettura.LETTURE, dichiarati)
PAR = ["Il primo paragrafo.", "Il secondo, con x = 2.", "Il terzo."]
lavoro_k = lavoro_nuovo("riletto")
pdf_sciolto(lavoro_k, "art.pdf")
out = giro(lavoro_k, {"lanci": [], "paragrafi": PAR})
consegna_k = lavoro_k / "_controllo" / "rilettura-art-1"
scrivi_letture(lavoro_k / "_controllo" / "giudici-art-1")
S = {"lanci": []}
out_a = giro(lavoro_k, S)
rc_s, stato_k = chiama(go.stato, lavoro_k)
esito("il testo si fa rileggere dopo i giudici, che lo cambiano, e prima della persona: la riga porta i file dei lettori, lo stato dice chi "
      "si aspetta, e il controllo non nasce",
      "SERVE rilettura" not in out and out_a.count("SERVE rilettura - art") == 1 and str(consegna_k / "lettore-1.md") in out_a
      and 0 <= posto(S["lanci"], "giudici.py applica") < posto(S["lanci"], "rilettura.py prepara") and "SERVE controllo" not in out_a
      and "POI - " in out_a and "pagina" not in passi(lavoro_k, "art") and "art: aspetta i lettori che rileggono il testo, chiesti alle" in stato_k,
      out_a + str(S["lanci"]) + stato_k)
S = {"lanci": []}
out_b = giro(lavoro_k, S)
esito("finche' un lettore non ha finito la coda aspetta, e non lo richiede", "ATTESA" in out_b and "SERVE" not in out_b
      and posto(S["lanci"], "controllo.py prepara") == -1, out_b)


def arrivano_le_letture(_secondi):
    scrivi_rilettura(consegna_k, {"b002": ("x = 2", "x = −2")})
    go.time = orologio(nessuna_attesa)


S = {"lanci": [], "voci": 0}
out_c = giro(lavoro_k, S, attesa=arrivano_le_letture)
dati = conto(lavoro_k, "art")
esito("quando le letture ci sono i paragrafi giusti si contano letti dall'assistente, con il suo modello, la correzione aspetta la persona, il .md non "
      "cambia, la verifica rifa' lo stato, e nasce il controllo, anche con le sole correzioni della rilettura: la riga dice quante ne ha da approvare",
      "ATTESA" not in out_c and len(dati["letti"]) == 2 and {x["chi"] for x in dati["letti"].values()} == {"assistente"}
      and {(x["modello"], x["letture"]) for x in dati["letti"].values()} == {(",".join(modelli.nel_mandato(n) for n in rilettura.LETTORI), 2)} and f"  rilettura: {consegna_k / 'lettore-1.md'}" in out_a and [p["stato"] for p in dati["proposte"]] == ["da chiedere"]
      and "x = 2." in (lavoro_k / "art" / "testo.md").read_text(encoding="utf-8")
      and 0 <= posto(S["lanci"], "rilettura.py applica") < posto(S["lanci"], "verifica.py art.pdf") < posto(S["lanci"], "controllo.py prepara")
      and "testo riletto sulle pagine: giusti: 2, da correggere: 1" in out_c and "art: pronto per il controllo in chat: 1 voci" in out_c
      and "SERVE controllo - art: pronto per il controllo in chat. Di' alla persona: «art: 1 correzioni da approvare»" in out_c, out_c + str(S["lanci"]) + str(dati))

# le correzioni delle regole stanno nel testo quando i lettori lo leggono, anche se i giudici non hanno niente da leggere
def senza_giudici(nome, **altro):
    """I lanci di un documento per cui i giudici non hanno niente da leggere, fino alla richiesta ai lettori; e l'uscita."""
    dove = lavoro_nuovo(nome)
    pdf_sciolto(dove, "art.pdf")
    S_ = {"lanci": [], "paragrafi": PAR, "veri": 0, **altro}
    uscita = giro(dove, S_)
    return [x for x in S_["lanci"] if x.startswith(("verifica.py", "giudici.py", "rilettura.py"))], uscita


regole_, out_r = senza_giudici("regole", regola=True)
senza_, _ = senza_giudici("regole-nessuna")
cadute_, out_c = senza_giudici("regole-cadute", regola=True, cade=("verifica.py",), cade_per="--aggiorna")
inizio_ = lambda x: [" ".join(y.split()[:2]) if not y.startswith("verifica.py") else y for y in x]  # noqa: E731
esito("quando i giudici non hanno niente da leggere le correzioni delle regole entrano nel testo prima che i lettori lo leggano; senza correzioni la verifica non si rilancia, e se il giro non riesce il documento va avanti e lo si dice",
      inizio_(regole_) == ["verifica.py art.pdf", "giudici.py prepara", "verifica.py art.pdf --aggiorna", "rilettura.py prepara"] and "SERVE rilettura - art" in out_r and "le correzioni delle regole" not in out_r
      and inizio_(senza_) == ["verifica.py art.pdf", "giudici.py prepara", "rilettura.py prepara"] and inizio_(cadute_) == inizio_(regole_) and "SERVE rilettura - art" in out_c
      and "le correzioni delle regole non sono entrate nel testo prima della rilettura" in out_c, (regole_, senza_, cadute_, out_r, out_c))
dove_ = lavoro_nuovo("regole-giudici")
pdf_sciolto(dove_, "art.pdf")
giro(dove_, {"lanci": [], "paragrafi": PAR, "regola": True})
scrivi_letture(dove_ / "_controllo" / "giudici-art-1")
S = {"lanci": [], "regola": True}
giro(dove_, S)
esito("... e quando ce le portano i verdetti dei giudici la verifica non si rilancia un'altra volta", sum("--aggiorna" in x for x in S["lanci"]) == 1 and 0 <= posto(S["lanci"], "--aggiorna") < posto(S["lanci"], "rilettura.py prepara"), S["lanci"])

# un documento senza niente da correggere e senza punti si chiude da se'
lavoro_g = lavoro_nuovo("riletto-giusto")
pdf_sciolto(lavoro_g, "art.pdf")
S0 = {"punti": 0, "punti_dopo": 0, "paragrafi": PAR, "dalla_rilettura": True}
giro(lavoro_g, {"lanci": [], **S0})
scrivi_rilettura(lavoro_g / "_controllo" / "rilettura-art-1")
S = {"lanci": [], **S0}
out_g = giro(lavoro_g, S)
esito("un testo riletto senza correzioni e senza punti chiude il documento: il certificato, la consegna, e la persona non si chiama",
      "SERVE" not in out_g and posto(S["lanci"], "certificato.py art.pdf") > posto(S["lanci"], "rilettura.py applica") >= 0
      and posto(S["lanci"], "controllo.py prepara") == -1 and passi(lavoro_g, "art")["pagina"].get("chiuso") is True
      and "art: verificato; il certificato e' scritto accanto al .md" in out_g and "art: consegnato in" in out_g, out_g + str(S["lanci"]))

# chiuso, e corretto dopo con la persona: che il testo e' un altro lo dice il certificato, perche' lo stato di una versione di prima non dice di
# quale testo era la chiusura
passi_g = lavoro_g / "art" / "_raw" / "go.json"
chiuso_g = json.loads(passi_g.read_text(encoding="utf-8"))
chiuso_g["passi"]["pagina"] = {"voci": 0, "chiuso": True, "quando": "2000-01-01T00:00:00"}
passi_g.write_text(json.dumps(chiuso_g), encoding="utf-8")
S_v = {"lanci": [], **S0, "verificato": True}
fermo_g = giro(lavoro_g, S_v)
scrivi_paragrafi(lavoro_g / "art", "", None, [PAR[0], "Il secondo, con x = 3.", PAR[2]])
_, stato_g = chiama(go.stato, lavoro_g)
S = {"lanci": [], **S0, "verificato": True}
out_g2 = giro(lavoro_g, S)
S_n = {"lanci": [], **S0, "verificato": True}
giro(lavoro_g, S_n)
_, stato_g2 = chiama(go.stato, lavoro_g)
esito("un documento chiuso il cui testo cambia dopo rifa' il certificato e la consegna, senza rigenerare il testo; finche' il testo e' quello del certificato non si "
      "rilancia niente", S_v["lanci"] == S_n["lanci"] == ["mattino.py lavoro"] and S["lanci"] == ["verifica.py art.pdf", "certificato.py art.pdf", "mattino.py lavoro"]
      and "art: verificato; il certificato non e' del testo di adesso: lo rifa'" in stato_g and "certificato" not in stato_g2
      and "art: il certificato non e' del testo di adesso" in out_g2 and "art: consegnato in" in out_g2 and "x = 3." in (lavoro_g / "art" / "testo.md").read_text(encoding="utf-8")
      and "x = 3." in (go.USCITA / "art" / "art.md").read_text(encoding="utf-8"), fermo_g + out_g2 + str(S_v["lanci"]) + str(S["lanci"]) + str(S_n["lanci"]))

# la persona ci ripensa dopo la chiusura, e annulla un «sì» che non aveva cambiato il testo: riscrivi.py lo segna, e il testo e' ancora quello del
# certificato
lavoro_a, ripensati = lavoro_nuovo("ripensato"), {}
pdf_sciolto(lavoro_a, "art.pdf")
giro(lavoro_a, {"lanci": [], **S0})
scrivi_rilettura(lavoro_a / "_controllo" / "rilettura-art-1")
giro(lavoro_a, {"lanci": [], **S0})
u_a, f_a = go.Unita(lavoro_a / "art" / "art.pdf"), riscrivi.file_riscritture(lavoro_a / "art" / "_raw", "")


def chiuso_e_ripensato(chiuso_il: str, finito: str = "2000-01-02T00:00:20") -> None:
    """Il documento chiuso a quell'ora, con lo stato e il certificato che lo dicono verificato, qui e nella consegna, e la persona che e' tornata indietro il due
    di gennaio, con un annullamento finito a quell'ora."""
    for programma in ("verifica.py", "certificato.py"):
        programmi({"lanci": [], **S0})(programma, str(u_a.pdf), registro=None)
    dati_ = json.loads(u_a.f.read_text(encoding="utf-8"))
    dati_["passi"]["pagina"] = {"voci": 0, "chiuso": True, "quando": chiuso_il}
    u_a.f.write_text(json.dumps(dati_), encoding="utf-8")
    f_a.write_text(json.dumps({"fonte_dal": "2000-01-01T00:00:00", "riscritture": [], "annullamenti": [
        {"quando": "2000-01-02T00:00:00", **({"finito": finito} if finito else {})}]}), encoding="utf-8")
    (go.USCITA / "art" / "certificato.md").write_bytes((u_a.cart / "certificato.md").read_bytes())
    (go.USCITA / "art" / "NON-VERIFICATO.md").unlink(missing_ok=True)


UNA_VOCE, fini, riaprono_ = {**S0, "punti": 1, "punti_dopo": 1, "voci": 1}, [], []
for caso_, *quando_ in (("prima della chiusura, che la sapeva gia'", "2000-01-03T00:00:00"), ("dopo", "2000-01-01T00:00:00"),
                        ("dopo, e l'annullamento si e' interrotto", "2000-01-01T00:00:00", ""), ("prima, e l'annullamento interrotto e' finito dopo", "2000-01-02T00:00:10")):
    chiuso_e_ripensato(*quando_)
    S = {"lanci": [], **UNA_VOCE}
    ripensati[caso_] = (chiama(go.stato, lavoro_a)[1], giro(lavoro_a, S), S["lanci"], passi(lavoro_a, "art")["pagina"], (go.USCITA / "art" / "certificato.md").read_text(encoding="utf-8"),
                          (go.USCITA / "art" / "NON-VERIFICATO.md").is_file())
    fini.append((passi(lavoro_a, "art").get("controllato") or {}).get("fine"))
    riaprono_.append(riaprono(S))
(stato_p, giro_p, lanci_p, pagina_p, cert_p, segno_p), *riaperti = ripensati.values()
esito("un documento chiuso su cui la persona torna indietro lo dice stato, e il lancio dopo lo riporta al controllo, tolta dal testo la correzione ritirata: il certificato si rifa', e la "
      "consegna dice NON VERIFICATO; lo stesso se l'annullamento si e' interrotto, e se e' finito dopo che il documento si era richiuso; uno su cui era tornata indietro prima "
      "della chiusura resta com'e'",
      "art: verificato" in stato_p and lanci_p == ["mattino.py lavoro"] and pagina_p.get("chiuso") and "- **Stato:** verificato" in cert_p and not segno_p
      and all("art: la persona e' tornata indietro su cio' che aveva approvato" in stato_ and "art: verificato" not in stato_
              and lanci_ == ["verifica.py art.pdf --aggiorna", "certificato.py art.pdf", "controllo.py prepara art.pdf", "mattino.py lavoro"] and "SERVE controllo - art" in giro_
              and pagina_.get("chat") and "- **Stato:** in corso" in cert_ and segno_ for stato_, giro_, lanci_, pagina_, cert_, segno_ in riaperti)
      and riaprono_ == [False, True, True, True], str(ripensati) + str(riaprono_))
subito = []
for S in ({"lanci": [], **UNA_VOCE}, {"lanci": [], **S0}):   # la persona risponde subito, senza un altro lancio della coda: a meta', e fino in fondo
    chiuso_e_ripensato("2000-01-01T00:00:00")
    notte.esegui = programmi(S)
    subito.append((*chiama(go.controllato, lavoro_a, "art", None, "Una Persona"), S["lanci"], passi(lavoro_a, "art")["pagina"]))
    fini.append(passi(lavoro_a, "art")["controllato"]["fine"])
S = {"lanci": [], **S0}
fermo_a = giro(lavoro_a, S)
esito("quando un controllo e' finito resta scritto: per un documento chiuso da una coda di prima e' quando si era chiuso, anche se poi la coda lo riporta al controllo; e la fine di un "
      "controllo si segna, che resti qualcosa da chiedere o no", fini[:4] == [None] + ["2000-01-01T00:00:00"] * 3 and "2000-01-02" < fini[4] <= fini[5], fini)
esito("la risposta alle voci riaperte entra anche se la coda non ha ancora ripreso il documento: se resta qualcosa il controllo si rifa', e se no e' di nuovo verificato, e il "
      "lancio dopo non fa niente", [x[0] for x in subito] == [0, 0] and subito[0][2][:2] == ["controllo.py leggi art.pdf --chi Una Persona", "verifica.py art.pdf --aggiorna"]
      and "SERVE controllo - art" in subito[0][1] and "certificato.py art.pdf" in subito[0][2] and "art: verificato; il certificato e' scritto" in subito[1][1]
      and subito[1][3].get("chiuso") is True and S["lanci"] == ["mattino.py lavoro"], str(subito) + fermo_a)

# un lettore che salta un paragrafo: finche' puo' ancora scriverlo si aspetta, poi quel paragrafo torna a lui solo, e intanto la persona comincia
def di_consegna(lavoro: Path, n: int, nome: str = "art") -> Path:
    return lavoro / "_controllo" / f"rilettura-{nome}-{n}"


def chiesti_in(consegna: Path) -> list[tuple[int, list[str]]]:
    """Di ogni lettore della consegna quale lettura fa, e i paragrafi."""
    return [(x["lettura"], [v["testo"] for v in x["voci"]]) for x in json.loads((consegna / "elenco.json").read_text(encoding="utf-8"))["lettori"]]


def quanto_riletto(lavoro: Path, nome: str = "art") -> tuple[int, int]:
    """Quanti paragrafi sono letti, e quanti ne ha letti un lettore solo."""
    c = rilettura.conti(lavoro / nome / "_raw", "", lavoro / nome / "testo.md")
    return c["letti"], c["aspettano_l_altro"]


lavoro_z = lavoro_nuovo("riletto-a-meta")
pdf_sciolto(lavoro_z, "art.pdf")
giro(lavoro_z, {"lanci": [], **S0})
scrivi_rilettura(di_consegna(lavoro_z, 1), lettore=1)
scrivi_rilettura(di_consegna(lavoro_z, 1), saltati=("b003",), lettore=2)
SV = {**S0, "voci": 1}
presto_, poi_ = giro(lavoro_z, {"lanci": [], **SV}), giro_scaduto(lavoro_z, {"lanci": [], **SV})
esito("un lettore che salta un paragrafo: quel paragrafo torna a lui solo, con un lancio nuovo, e la coda lo dice; intanto il controllo della persona comincia, e il documento non e' "
      "verificato", "ATTESA" in presto_ and "SERVE" not in presto_ and f"  rilettura-2: {di_consegna(lavoro_z, 2) / 'lettore-1.md'}" in poi_ and poi_.count("lettore-") == 1
      and chiesti_in(di_consegna(lavoro_z, 2)) == [(2, [PAR[2]])] and "una lettura e' mancata, e si chiede di nuovo al solo lettore che non l'ha data" in poi_
      and "SERVE controllo - art" in poi_ and "POI - " in poi_ and "art: verificato" not in poi_ and quanto_riletto(lavoro_z) == (2, 1), presto_ + poi_)
lavoro_q = lavoro_nuovo("saltato-da-tutti")
pdf_sciolto(lavoro_q, "art.pdf")
giro(lavoro_q, {"lanci": [], **SV})
scrivi_rilettura(di_consegna(lavoro_q, 1), saltati=("b002",))
poi_ = giro_scaduto(lavoro_q, {"lanci": [], **SV})
esito("un paragrafo che hanno saltato tutti e due torna a tutti e due, da solo, e la persona comincia dagli altri", chiesti_in(di_consegna(lavoro_q, 2)) == [(1, [PAR[1]]), (2, [PAR[1]])]
      and "SERVE rilettura - art" in poi_ and "SERVE controllo - art" in poi_, poi_)

# dopo il controllo: un paragrafo cambiato dalle risposte della persona e' approvato da lei; uno cambiato a mano non l'ha letto nessuno, e si rilegge
A_MANO_Z = "Il terzo, scritto a mano."
scrivi_paragrafi(lavoro_z / "art", "", None, [*PAR[:2], A_MANO_Z])
S = {"lanci": [], **S0, "paragrafi_dopo": [PAR[0], "Il secondo, con x = 3.", A_MANO_Z]}
notte.esegui = programmi(S)
rc, out_h = chiama(go.controllato, lavoro_z, "art", None, "Una Persona")
due_riaprono = riaprono(S) and len(S["riapre"]) == 2
dati, dopo_h = conto(lavoro_z, "art"), passi(lavoro_z, "art")
_, stato_h = chiama(go.stato, lavoro_z)
scelti_h = modelli.FILE.read_bytes()
modelli.FILE.unlink()
senza_scelta = giro(lavoro_z, {"lanci": [], **S0}, solo="art")
modelli.FILE.write_bytes(scelti_h)
out_h2 = giro(lavoro_z, {"lanci": [], **S0}, solo="art")
esito("un paragrafo che le risposte della persona hanno cambiato vale letto da lei; quello che nessuno aveva letto va ai due lettori, da solo: la fine del controllo lo "
      "dice e lascia il documento pronto, e i lettori li chiede solo go.py avanti, dopo la scelta dei modelli",
      rc == 0 and due_riaprono and dati["letti"].get(rilettura.chiave("Il secondo, con x = 3.", {"fonti": [{"p": 0, "bbox": [0, 0, 1, 1]}]}), {}).get("chi") == "Una Persona"
      and "SERVE" not in out_h.replace("fatto cio' che SERVE", "") and "art: il controllo dopo nasce quando 1 paragrafi che nessuno ha letto sono riletti" in out_h
      and out_h.rstrip().splitlines()[-1].startswith("POI - ") and out_h.rstrip().endswith(' avanti --solo "art"') and "pagina" not in dopo_h
      and "art: letto, da portare avanti; la rilettura non e' finita: 1 paragrafi che nessuno ha letto" in stato_h
      and "SERVE modelli - " in senza_scelta and "SERVE rilettura" not in senza_scelta and "SERVE rilettura - art" in out_h2 and "SERVE controllo" not in out_h2
      and chiesti_in(di_consegna(lavoro_z, 3)) == [(1, [A_MANO_Z]), (2, [A_MANO_Z])], out_h + stato_h + senza_scelta + out_h2 + str(dati))

# due lettori che non aprono le immagini: cio' che scrivono non vale. Si richiedono una volta; poi su quel documento la coda si ferma, e lo dice
lavoro_i = lavoro_nuovo("riletto-senza-immagini")
pdf_sciolto(lavoro_i, "art.pdf")
SENZA_SIGLA = {**S0, "voci": 1, "sigle": True}
giri = [giro(lavoro_i, {"lanci": [], **SENZA_SIGLA})]
for n in (1, 2):
    scrivi_rilettura(di_consegna(lavoro_i, n))
    giri.append(giro(lavoro_i, {"lanci": [], **SENZA_SIGLA}))
giri += [giro(lavoro_i, {"lanci": [], **SENZA_SIGLA}) for _ in range(2)]
due_sole = not di_consegna(lavoro_i, 3).exists()
riprovata = giro(lavoro_i, {"lanci": [], **SENZA_SIGLA}, riprova=True)
FERMI_I = (f"ERRORE - `art`: il primo lettore ({modelli.nel_mandato('rilettura')}) e il secondo lettore ({modelli.nel_mandato('rilettura-2')}) non hanno dato la lettura che manca a 3 paragrafi, "
           "chiesta 2 volte. ")
esito("le voci di un'immagine senza la sua sigla tornano ai lettori una volta, e il documento le aspetta finche' nessuna vale; se mancano ancora la coda su quel documento si ferma, non le chiede piu' da "
      "se' e non lo chiude, e a ogni lancio un ERRORE dice che cosa fare; con --riprova si chiede di nuovo",
      "SERVE rilettura - art" in giri[0] and "SERVE controllo" not in giri[0] and "SERVE rilettura - art" in giri[1] and "2 lettori: nessuno ha risposto, e si chiede di nuovo" in giri[1]
      and "SERVE controllo" not in giri[1] and "ERRORE" not in giri[1]
      and all("SERVE rilettura" not in x and "SERVE controllo - art" in x and FERMI_I in x and ' avanti --solo "art" --riprova. ' in x
              and x.count(" modelli --giudici <modello> <effort> --secondo <modello> <effort>\n") == 2 for x in giri[2:])
      and due_sole and quanto_riletto(lavoro_i) == (0, 0) and "SERVE rilettura - art" in riprovata and "ERRORE" not in riprovata, "\n".join(giri) + riprovata)

# un documento che una versione senza la rilettura ha portato fino alla persona
fermi = {}
for nome, risposta in {"mai-cominciato": "", "cominciato": "ok"}.items():
    lavoro_v = lavoro_nuovo("riletto-dopo-" + nome)
    pdf_sciolto(lavoro_v, "art.pdf")
    giro(lavoro_v, {"lanci": [], **S0, "punti": 1})
    if (lavoro_v / "_controllo" / "giudici-art-1").exists():
        scrivi_letture(lavoro_v / "_controllo" / "giudici-art-1")
        giro(lavoro_v, {"lanci": [], **S0, "punti": 1, "punti_dopo": 1})
    u = go.Unita(lavoro_v / "art" / "art.pdf")
    u.togli("rilettura")
    (u.raw / "lettori-chiesti.json").unlink()
    u.segna("pagina", chat=True, voci=1, riga="art: 1 voce da guardare")
    (lavoro_v / "controllo-art.md").write_text(f"# Controllo\n\n### A.1 — numero, pagina 1 [p:0a1b2c3d]\n\n**Risposta:** {risposta}\n", encoding="utf-8")
    S = {"lanci": [], **S0, "punti": 1}
    fermi[nome] = (giro(lavoro_v, S), "pagina" in passi(lavoro_v, "art"), posto(S["lanci"], "verifica.py art.pdf --aggiorna"), posto(S["lanci"], "rilettura.py prepara"))
esito("un documento arrivato alla persona senza la rilettura si rifa' con i programmi di adesso e si rilegge prima che lei cominci; se ha gia' risposto a "
      "qualcosa il controllo resta suo, e il testo non si tocca", 0 <= fermi["mai-cominciato"][2] < fermi["mai-cominciato"][3] and fermi["cominciato"][2:] == (-1, -1) and
      "SERVE rilettura - art" in fermi["mai-cominciato"][0] and "SERVE controllo" not in fermi["mai-cominciato"][0] and not fermi["mai-cominciato"][1]
      and "SERVE controllo - art" in fermi["cominciato"][0] and "SERVE rilettura" not in fermi["cominciato"][0] and fermi["cominciato"][1], fermi)
# lei lo comincia mentre i lettori leggono: il controllo sospeso torna suo, com'era, e cio' che hanno scritto si prende alla fine
lavoro_v = T / "riletto-dopo-mai-cominciato" / "lavoro"
sospeso_v, passi_s = "sospesa" in passi(lavoro_v, "art"), (lavoro_v / "art" / "_raw" / "go.json").read_bytes()
notte.esegui = programmi({"lanci": [], **S0, "voci": 1})
rc_s, _ = chiama(go.controllato, lavoro_v, "art", None, "Una Persona")   # la fine arriva prima che la coda se ne accorga: le risposte si portano lo stesso
(lavoro_v / "art" / "_raw" / "go.json").write_bytes(passi_s)
controllo.messaggi_del(controllo.Doc(lavoro_v / "art" / "art.pdf", None)).write_text("{}\n", encoding="utf-8")
scrivi_rilettura(Path(passi(lavoro_v, "art")["rilettura"]["cartella"]))
S_v = [{"lanci": [], **S0, "voci": 1} for _ in range(2)]
suo_v, passi_v = giro(lavoro_v, S_v[0]), passi(lavoro_v, "art")
notte.esegui = programmi(S_v[1])
_, fine_v = chiama(go.controllato, lavoro_v, "art", None, "Una Persona")
esito("se la persona comincia il controllo mentre i lettori leggono il controllo resta suo, com'era, e cio' che hanno scritto si prende alla fine", sospeso_v and rc_s == 0 and "SERVE controllo - art" in suo_v
      and not any(x.startswith(("verifica.py", "rilettura.py", "controllo.py")) for x in S_v[0]["lanci"]) and passi_v["pagina"].get("chat") and "sospesa" not in passi_v
      and 0 <= posto(S_v[1]["lanci"], "verifica.py art.pdf --aggiorna") < posto(S_v[1]["lanci"], "rilettura.py applica rilettura-art-") and quanto_riletto(lavoro_v) == (3, 0)
      and "art: verificato" in fine_v, suo_v + fine_v + str(S_v))

# la consegna che non si scrive non ferma il documento, che abbia voci da chiedere o no
cadute = {}
for voci in (1, 0):
    lavoro_y = lavoro_nuovo(f"rilettura-caduta-{voci}")
    pdf_sciolto(lavoro_y, "art.pdf")
    cadute[voci] = [giro(lavoro_y, {"lanci": [], **S0, "voci": voci, **x}) for x in ({"cade": ("rilettura.py",)}, {})]
esito("se le pagine da rileggere non si preparano, il documento va alla persona con i punti della verifica, e un AVVISO lo dice; il lancio dopo ci riprova, prima che "
      "lei cominci, e anche se non c'era niente da chiederle", all("SERVE rilettura" not in x and "arrivano i soli punti della verifica" in x and "SERVE rilettura - art" in y
                                                                    and "SERVE controllo" not in y for x, y in cadute.values())
      and "SERVE controllo - art" in cadute[1][0] and "la rilettura non e' finita: 3 paragrafi" in cadute[0][0], cadute)

# i lettori che non rispondono, per il limite d'uso o una sessione chiusa: si chiedono due volte, il documento va avanti, e la coda non gira a vuoto
lavoro_r = lavoro_nuovo("riletto-ripreso")
pdf_sciolto(lavoro_r, "art.pdf")
SR = {**S0, "voci": 0}
giro(lavoro_r, {"lanci": [], **SR})
richiesti = giro_scaduto(lavoro_r, {"lanci": [], **SR})
_, stato_r = chiama(go.stato, lavoro_r)
S_r = [{"lanci": [], **SR} for _ in range(4)]
aspettati = giro(lavoro_r, S_r[0])
go.Unita(lavoro_r / "art" / "art.pdf").cambia("rilettura", richiesti="2000-01-01T00:00:00")
arreso, ancora_r = giro(lavoro_r, S_r[1]), giro(lavoro_r, S_r[2])
_, stato_r2 = chiama(go.stato, lavoro_r)
NON_FINITA = "art: niente da chiedere alla persona; la rilettura non e' finita: 3 paragrafi che nessuno ha letto sulle pagine, e "
esito("un documento i cui lettori non rispondono si chiede due volte, e aspetta anche la seconda, perche' la persona non avrebbe una correzione da cui cominciare; poi va da lei, la coda si ferma, lo dice con un ERRORE e nella riga che "
      "chiude, non lo chiede piu' da se' e non lo chiude", "SERVE rilettura - art" in richiesti and "2 lettori: nessuno ha risposto, e si chiede di nuovo" in richiesti and "POI - " in richiesti
      and "niente da chiedere" not in richiesti and "art: aspetta i lettori che rileggono il testo, chiesti alle " in stato_r and "ATTESA" in aspettati and "SERVE" not in aspettati
      and NON_FINITA + "il lettore che manca non ha risposto" in arreso
      and all("SERVE" not in x and FERMI_I in x and "FINITO PER ORA - 1 documenti in coda, 1 con la rilettura non finita" in x for x in (arreso, ancora_r))
      and S_r[2]["lanci"] == ["mattino.py lavoro"] and NON_FINITA + "il lettore che manca non ha risposto" in stato_r2 and not passi(lavoro_r, "art")["pagina"].get("chiuso"),
      richiesti + stato_r + aspettati + arreso + ancora_r + stato_r2)
scrivi_rilettura(di_consegna(lavoro_r, 1))   # i primi due finiscono dopo che si erano richiesti
tardi = giro(lavoro_r, S_r[3])
scrivi_rilettura(di_consegna(lavoro_r, 2), {"b002": ("x = 2", "x = −2")})   # e poi gli altri, di cui non c'era piu' bisogno
dopo_tardi = giro(lavoro_r, {"lanci": [], **SR}) + chiama(go.stato, lavoro_r)[1]
esito("le letture arrivate quando la coda non le aspettava piu' il lancio dopo le prende, senza chiederne altre, e il documento arriva a «verificato»; quelle che dopo non servono piu' non si dicono",
      S_r[3]["lanci"][:2] == ["rilettura.py applica rilettura-art-1", "verifica.py art.pdf"] and "SERVE" not in tardi and "ERRORE" not in tardi and quanto_riletto(lavoro_r) == (3, 0)
      and passi(lavoro_r, "art")["pagina"].get("chiuso") is True and "art: consegnato in" in tardi and "arrivata dopo la chiusura" not in dopo_tardi and "art: verificato\n" in dopo_tardi, tardi + dopo_tardi + str(S_r[3]))

# due documenti i cui lettori non rispondono: ognuno si chiede due volte, e non si riprendono a turno senza fine
lavoro_t = lavoro_nuovo("riletti-a-turno")
for n in ("due", "uno"):
    pdf_sciolto(lavoro_t, f"{n}.pdf")
turni = [giro(lavoro_t, {"lanci": [], **SV}), giro(lavoro_t, {"lanci": [], **SV}, solo="uno")] + [giro_scaduto(lavoro_t, {"lanci": [], **SV}) for _ in range(5)]
esito("due documenti i cui lettori non rispondono si chiedono due volte l'uno, e poi la coda si ferma su tutti e due", [sum(f"SERVE rilettura - {n}:" in x for x in turni) for n in ("due", "uno")] == [2, 2]
      and all(turni[-1].count(f"ERRORE - `{n}`: il primo lettore") == 1 for n in ("due", "uno")) and "FINITO PER ORA - 2 documenti in coda, 2 con la rilettura non finita" in turni[-1], "\n".join(turni))

# le pagine che non si preparano si riprovano al lancio dopo, e non a ogni giro mentre la coda aspetta un altro documento
lavoro_d = lavoro_nuovo("non-si-prepara-e-un-altro-legge")
pdf_sciolto(lavoro_d, "uno.pdf")
giro(lavoro_d, {"lanci": [], **SR})
pdf_sciolto(lavoro_d, "due.pdf")
S, attese_d = {"lanci": [], **SR, "cade": ("rilettura.py",)}, []


def tre_attese(secondi):
    attese_d.append(secondi)
    if len(attese_d) == 3:
        nessuna_attesa(secondi)


aspetta_d = giro(lavoro_d, S, attesa=tre_attese)
esito("le pagine di un documento che non si preparano si riprovano al lancio dopo, e non a ogni giro mentre la coda ne aspetta un altro",
      "ATTESA" in aspetta_d and len(attese_d) == 3 and sum(x.startswith("rilettura.py prepara rilettura-due") for x in S["lanci"]) == 1, aspetta_d + str(S["lanci"]))

# il secondo lettore non risponde: chiesto di nuovo da solo, poi la coda si ferma; la persona fa riprovare lui, e il documento si chiude con due letture
lavoro_2 = lavoro_nuovo("senza-il-secondo")
pdf_sciolto(lavoro_2, "art.pdf")
giro(lavoro_2, {"lanci": [], **SR})
scrivi_rilettura(di_consegna(lavoro_2, 1), lettore=1)
soli = [giro_scaduto(lavoro_2, {"lanci": [], **SR})]
intanto_2 = giro(lavoro_2, {"lanci": [], **SR}, riprova=True)   # il secondo sta ancora leggendo: chi riprova altro non lo chiede due volte
soli += [giro_scaduto(lavoro_2, {"lanci": [], **SR}) for _ in range(2)]
quanti_2 = quanto_riletto(lavoro_2)
riprova_2 = giro_scaduto(lavoro_2, {"lanci": [], **SR}, riprova=True)
scrivi_rilettura(di_consegna(lavoro_2, 3))
chiuso_2 = giro(lavoro_2, {"lanci": [], **SR})
FERMO_2 = f"ERRORE - `art`: il secondo lettore ({modelli.nel_mandato('rilettura-2')}) non ha dato la lettura che manca a 3 paragrafi, chiesta 2 volte. "
esito("un documento che ha riletto un lettore solo non si chiude, nemmeno senza niente da chiedere: la lettura che manca si chiede di nuovo al secondo, poi la coda si ferma e dice che cosa fare; "
      "con --riprova si chiede ancora a lui solo, e con le due letture il documento si chiude",
      "SERVE rilettura - art" in soli[0] and all(chiesti_in(di_consegna(lavoro_2, n)) == [(2, PAR)] for n in (2, 3)) and all("SERVE" not in x and FERMO_2 in x and " modelli --secondo <modello> <effort>\n" in x
                                                                                                                            for x in soli[1:])
      and not any("art: verificato" in x or "art: consegnato in" in x for x in soli) and quanti_2 == (0, 3) and "SERVE rilettura - art" in riprova_2 and "ERRORE" not in riprova_2
      and "ATTESA" in intanto_2 and "SERVE" not in intanto_2
      and "art: verificato; il certificato e' scritto" in chiuso_2 and {x["letture"] for x in conto(lavoro_2, "art")["letti"].values()} == {2}, "\n".join(soli) + intanto_2 + riprova_2 + chiuso_2)

lavoro_u, fuori_u = lavoro_nuovo("fermi-altrove"), T / "fermi-altrove" / "uscita"
pdf_sciolto(lavoro_u, "art.pdf")
giro(lavoro_u, {"lanci": [], **SV}, uscita=fuori_u)
detto_u = [giro_scaduto(lavoro_u, {"lanci": [], **SV}, uscita=fuori_u) for _ in range(2)][-1]
riga_u = next((x for x in detto_u.splitlines() if x.startswith("ERRORE - `art`: ")), "")
esito("la riga che dice come riprovare un lettore fermo porta la consegna del lancio, come la riga POI: senza, il rilancio consegnerebbe nella cartella dei luoghi",
      riga_u.count(f' --uscita "{fuori_u.resolve()}" ') == 2 and ' avanti --solo "art" --riprova. ' in riga_u and " modelli --giudici " in riga_u, detto_u)

# il nome di un documento comincia come quello di un altro, e cosi' le loro consegne: «rilettura-art-1» e «rilettura-art-1-1»
lavoro_w = lavoro_nuovo("nomi-simili")
pdf_sciolto(lavoro_w, "art.pdf")
giro(lavoro_w, {"lanci": [], **SV})
giro_scaduto(lavoro_w, {"lanci": [], **SV})
pdf_sciolto(lavoro_w, "art-1.pdf")
simili = [giro_scaduto(lavoro_w, {"lanci": [], **SV}) for _ in range(2)][-1]
esito("che a un documento un lettore non risponde si dice anche nel lancio che chiede i lettori di uno con il nome simile", "SERVE rilettura - art-1" in simili and "ERRORE - `art`: il primo lettore" in simili, simili)

# si aspettano i lettori chiesti di nuovo, e finiscono i primi: basta cio' che hanno scritto loro
lavoro_p = lavoro_nuovo("finiscono-i-primi")
pdf_sciolto(lavoro_p, "art.pdf")
giri_p = [giro(lavoro_p, {"lanci": [], **SR}), giro_scaduto(lavoro_p, {"lanci": [], **SR})]
scrivi_rilettura(di_consegna(lavoro_p, 1), lettore=1)
giri_p.append(giro(lavoro_p, {"lanci": [], **SR}))
scrivi_rilettura(di_consegna(lavoro_p, 1))
giri_p.append(giro(lavoro_p, {"lanci": [], **SR}))
esito("mentre si aspettano i lettori chiesti di nuovo finiscono i primi: il documento va avanti con le loro letture, e non aspetta gli altri",
      "SERVE rilettura - art" in giri_p[1] and "ATTESA" in giri_p[2] and "ATTESA" not in giri_p[3] and "art: verificato; il certificato e' scritto" in giri_p[3], "\n".join(giri_p))

# la lettura chiesta di nuovo arriva prima che la persona cominci: il controllo si rifa' con le correzioni di tutti e due
lavoro_n = lavoro_nuovo("arriva-prima")
pdf_sciolto(lavoro_n, "art.pdf")
giro(lavoro_n, {"lanci": [], **SV})
scrivi_rilettura(di_consegna(lavoro_n, 1), {"b002": ("x = 2", "x = 3")}, lettore=1)
uno_solo = giro_scaduto(lavoro_n, {"lanci": [], **SV})
prima_n = [(p["nuovo"], p["letture"]) for p in conto(lavoro_n, "art")["proposte"]]
scrivi_rilettura(di_consegna(lavoro_n, 2), {"b002": ("Il secondo", "Il secondo punto"), "b003": ("terzo", "terzo punto")})
tutti_e_due = giro(lavoro_n, {"lanci": [], **SV})
esito("la correzione di un lettore solo va gia' alla persona, e la riga le dice che cosa manca; quando arriva l'altra lettura, se lei non ha cominciato, il controllo si rifa' con le correzioni di tutti e due",
      "«art: 1 correzioni da approvare; la rilettura non e' finita: 2 paragrafi che ha letto un lettore solo, e la lettura che manca e' chiesta dalle " in uno_solo and prima_n == [("Il secondo, con x = 3.", 1)] and chiesti_in(di_consegna(lavoro_n, 2)) == [(2, PAR)] and "SERVE controllo - art" in tutti_e_due
      and "SERVE rilettura" not in tutti_e_due and sorted((p["nuovo"], p["letture"]) for p in conto(lavoro_n, "art")["proposte"]) == [("Il secondo punto, con x = 3.", 2), ("Il terzo punto.", 2)],
      uno_solo + tutti_e_due + str(conto(lavoro_n, "art")))


# il secondo finisce quando la persona ha gia' il controllo davanti
def secondo_in_ritardo(nome: str) -> Path:
    """Un documento al controllo con la lettura del primo lettore, che la persona ha cominciato; al secondo la sua si e' chiesta di nuovo."""
    lavoro_ = lavoro_nuovo(nome)
    pdf_sciolto(lavoro_, "art.pdf")
    giro(lavoro_, {"lanci": [], **S0})
    scrivi_rilettura(di_consegna(lavoro_, 1), lettore=1)
    giro_scaduto(lavoro_, {"lanci": [], **SV, "punti": 1, "punti_dopo": 1})
    controllo.messaggi_del(controllo.Doc(lavoro_ / "art" / "art.pdf", None)).write_text("{}\n", encoding="utf-8")
    return lavoro_


def finisce(lavoro_: Path, S: dict) -> str:
    notte.esegui = programmi(S)
    return chiama(go.controllato, lavoro_, "art", None, "Una Persona")[1]


finali = {}
for caso, n, L, corretti in (("una correzione che ha visto lui solo", 2, 1, {"b002": ("x = 2", "x = −2")}), ("niente di nuovo", 2, 1, None), ("niente di nuovo, dove si era chiesto prima", 1, 2, None)):
    lavoro_ = secondo_in_ritardo(f"tardi-{len(finali)}")
    S_i = {"lanci": [], **SV}
    intanto_ = giro(lavoro_, S_i) + chiama(go.stato, lavoro_)[1]
    scrivi_rilettura(di_consegna(lavoro_, n), corretti, lettore=L)
    S = {"lanci": [], **SR}
    fine_ = finisce(lavoro_, S)
    finali[caso] = (S["lanci"], fine_, passi(lavoro_, "art")["pagina"], conto(lavoro_, "art"), S_i["lanci"], intanto_)
(lanci_c, fine_c, pagina_c, conto_c, *_), *senza_novita = finali.values()
esito("mentre la persona fa il controllo la coda non lo tocca, e la riga dice che cosa manca; una lettura arrivata intanto entra prima che il documento si chiuda: una correzione che ha visto lei "
      "sola torna alla persona, e senza correzioni il documento si chiude con due letture", "SERVE controllo - art" in fine_c and "art: verificato" not in fine_c and posto(lanci_c, "certificato.py") == -1
      and not pagina_c.get("chiuso") and [p["nuovo"] for p in conto_c["proposte"]] == ["Il secondo, con x = −2."]
      and all(p.get("chiuso") is True and {x["letture"] for x in c["letti"].values()} == {2} and posto(x, "rilettura.py applica") < posto(x, "certificato.py") for x, _, p, c, *_ in senza_novita)
      and all(x[4] == ["mattino.py lavoro"] and "SERVE controllo - art" in x[5]
              and "voci; la rilettura non e' finita: 3 paragrafi che ha letto un lettore solo, e la lettura che manca e' chiesta dalle " in x[5] for x in finali.values()), str(finali))

# il controllo finisce, e il secondo lettore non ha ancora risposto, o non risponde piu': il documento non si chiude, e la fine dice perche'
finiti = []
for scaduto_ in (False, True):
    lavoro_ = secondo_in_ritardo(f"fine-senza-il-secondo-{int(scaduto_)}")
    if scaduto_:
        go.Unita(lavoro_ / "art" / "art.pdf").cambia("rilettura", richiesti="2000-01-01T00:00:00")
    finiti.append((finisce(lavoro_, {"lanci": [], **SR}), passi(lavoro_, "art").get("pagina", {})))
NON_CHIUSO = "art: niente da chiedere alla persona; la rilettura non e' finita: 3 paragrafi che ha letto un lettore solo, e "
esito("se alla fine del controllo manca ancora la lettura del secondo lettore il documento non si chiude, e la riga dice che e' chiesta; se lui non risponde piu', un ERRORE dice che cosa fare",
      NON_CHIUSO + "la lettura che manca e' chiesta dalle " in finiti[0][0] and "ERRORE" not in finiti[0][0] and NON_CHIUSO + "il lettore che manca non ha risposto" in finiti[1][0]
      and "ERRORE - `art`: il secondo lettore" in finiti[1][0] and all("art: verificato" not in x and pg.get("voci") == 0 and not pg.get("chiuso") for x, pg in finiti), finiti)

# a controllo cominciato la persona fa riprovare il lettore: si chiede a lui, e il controllo resta suo
lavoro_j = secondo_in_ritardo("riprova-a-controllo-cominciato")
pagina_j, S_j = passi(lavoro_j, "art")["pagina"], {"lanci": [], **SV}
fermo_j, riprova_j = giro_scaduto(lavoro_j, {"lanci": [], **SV}), giro_scaduto(lavoro_j, S_j, riprova=True)
esito("a controllo cominciato la coda si ferma sul lettore che manca, e lo dice; con --riprova lo chiede di nuovo, e il controllo resta della persona, com'era",
      "ERRORE - `art`: il secondo lettore" in fermo_j and "SERVE controllo - art" in fermo_j and "SERVE rilettura - art" in riprova_j and "SERVE controllo - art" in riprova_j
      and "ERRORE" not in riprova_j and S_j["lanci"] == ["rilettura.py prepara rilettura-art-3 art.pdf"] and passi(lavoro_j, "art")["pagina"] == pagina_j
      and chiesti_in(di_consegna(lavoro_j, 3)) == [(2, PAR)], fermo_j + riprova_j + str(S_j["lanci"]))

# le letture arrivate durante il controllo non si registrano: si dice, e il documento non si chiude senza di loro; il lancio dopo ci riprova
lavoro_x = secondo_in_ritardo("tardi-non-registrata")
scrivi_rilettura(di_consegna(lavoro_x, 2))
fine_x = finisce(lavoro_x, {"lanci": [], **SR, "cade": ("rilettura.py",)})
dopo_x = giro(lavoro_x, {"lanci": [], **SR})
esito("se le letture arrivate durante il controllo non si registrano un AVVISO lo dice, e il documento non si chiude; il lancio dopo le registra, e lo chiude",
      "AVVISO - `art`: le letture di rilettura-art-2 non si sono registrate" in fine_x and "art: verificato" not in fine_x and "art: verificato" in dopo_x and quanto_riletto(lavoro_x) == (3, 0), fine_x + dopo_x)

# due letture finite che non si registrano, mentre la coda aspetta i lettori di un altro documento: ci sono, e non si richiedono a nessuno
non_registrate = {}
for suo_ in (False, True):
    lavoro_y, pause_y = lavoro_nuovo(f"non-registrate-{int(suo_)}"), []
    for n in ("art", "zeta"):   # un documento per lancio chiede i suoi lettori
        pdf_sciolto(lavoro_y, f"{n}.pdf")
        giro(lavoro_y, {"lanci": [], **SV})
    scrivi_rilettura(di_consegna(lavoro_y, 1))

    def arriva_l_altro(secondi, pause=pause_y, dove=lavoro_y):
        pause.append(secondi)
        if len(pause) == 4:
            scrivi_rilettura(di_consegna(dove, 1, "zeta"))
        if len(pause) > 8:
            nessuna_attesa(secondi)
    # con una voce per la persona il lancio finisce, per dirlo; senza, la coda resta ad aspettare l'altro documento
    S_y = {"lanci": [], **(SV if suo_ else SR), "cade": ("rilettura.py",), "cade_per": "rilettura-art"}
    rotte_y, quanto_y = giro(lavoro_y, S_y, attesa=arriva_l_altro), quanto_riletto(lavoro_y)
    if suo_:   # la persona ha cominciato il controllo: le letture aspettano la sua fine, e nemmeno allora si richiedono
        controllo.messaggi_del(controllo.Doc(lavoro_y / "art" / "art.pdf", None)).write_text("{}\n", encoding="utf-8")
        S_d = {"lanci": [], **SV}
        dopo_y = giro(lavoro_y, S_d, solo="art")
        fine_y = finisce(lavoro_y, {"lanci": [], **SR})
    else:
        S_d = {"lanci": [], **SR}
        dopo_y = fine_y = giro(lavoro_y, S_d, solo="art")
    non_registrate[suo_] = (S_y["lanci"].count("rilettura.py applica rilettura-art-1") == S_y["lanci"].count("controllo.py prepara art.pdf") == 1 and len(pause_y) == (0 if suo_ else 4) and quanto_y == (0, 0)
                            and rotte_y.count("AVVISO - `art`: le letture di rilettura-art-1 non si sono registrate") == 1 and "nessuno ha risposto" not in rotte_y and "SERVE rilettura" not in rotte_y + dopo_y
                            and ("SERVE controllo - art" in rotte_y) is suo_ and not di_consegna(lavoro_y, 2).exists() and ("rilettura.py applica rilettura-art-1" in S_d["lanci"]) is not suo_
                            and "art: verificato" in fine_y and quanto_riletto(lavoro_y) == (3, 0), S_y["lanci"], rotte_y, S_d["lanci"], dopo_y, fine_y)
esito("due letture finite che non si registrano non si richiedono ai lettori: si dice una volta, il documento va alla persona con i punti della verifica, e la coda non ci riprova a ogni pausa; le "
      "registra il lancio dopo, o la fine del controllo se la persona l'ha cominciato", all(x[0] for x in non_registrate.values()), non_registrate)

# letture che nemmeno il lancio dopo sa registrare: il documento e' fermo, e --riprova le richiede ai lettori solo se nemmeno lui ci riesce
fermi_g = {}
for torna_ in (False, True):
    lavoro_h = lavoro_nuovo(f"mai-registrate-{int(torna_)}")
    pdf_sciolto(lavoro_h, "art.pdf")
    giro(lavoro_h, {"lanci": [], **SR})
    scrivi_rilettura(di_consegna(lavoro_h, 1))
    NON_VA = {"cade": ("rilettura.py",), "cade_per": "rilettura-art-1"}
    usciti_ = [giro(lavoro_h, {"lanci": [], **SR, **NON_VA}, solo="art") for _ in range(3)]
    S_h = {"lanci": [], **SR, **({} if torna_ else NON_VA)}
    di_nuovo_ = giro(lavoro_h, S_h, solo="art", riprova=True)
    if not torna_:
        scrivi_rilettura(di_consegna(lavoro_h, 2))
        di_nuovo_ += giro(lavoro_h, {"lanci": [], **SR, **NON_VA}, solo="art")
    perse_ = "ERRORE - `art`: le letture di rilettura-art-1 ci sono, e non si registrano: rilettura.py: si rompe apposta."
    fermi_g[torna_] = ("AVVISO - `art`: le letture di rilettura-art-1 non si sono registrate" in usciti_[0] and "ERRORE" not in usciti_[0] and all(perse_ in x and "avanti --solo \"art\" --riprova" in x and "SERVE rilettura" not in x for x in usciti_[1:])
                       and ("SERVE rilettura - art" in di_nuovo_) is not torna_ and di_consegna(lavoro_h, 2).exists() is not torna_ and di_consegna(lavoro_h, 1).is_dir() and "art: verificato" in di_nuovo_
                       and quanto_riletto(lavoro_h) == (3, 0) and "guaste" not in passi(lavoro_h, "art")["rilettura"], usciti_, di_nuovo_, S_h["lanci"], passi(lavoro_h, "art")["rilettura"])
esito("letture che nemmeno il lancio dopo sa registrare fermano il documento, e una riga ERRORE dice perche' e che cosa fare; --riprova prima ci riprova, e solo se non riesce le lascia dove sono e le richiede ai lettori",
      all(x[0] for x in fermi_g.values()), fermi_g)

# la verifica che rifa' lo stato dopo le letture cade una volta: il passo non e' fatto, e --riprova lo riprende senza contare due volte
lavoro_b = lavoro_nuovo("verifica-caduta")
pdf_sciolto(lavoro_b, "art.pdf")
giro(lavoro_b, {"lanci": [], **S0})
scrivi_rilettura(di_consegna(lavoro_b, 1), {"b002": ("x = 2", "x = −2")})
caduta = giro(lavoro_b, {"lanci": [], **S0, "cade": ("verifica.py",)})
S = {"lanci": [], **SR}
ripresa = giro(lavoro_b, S, riprova=True)
esito("se la verifica dopo le letture cade una volta, il documento e' fermo con un ERRORE, e --riprova registra di nuovo le letture e rifa' lo stato, senza contarle due volte",
      "ERRORE - art: stato dopo la rilettura" in caduta and "applicata" in passi(lavoro_b, "art")["rilettura"] and S["lanci"][:2] == ["rilettura.py applica rilettura-art-1", "verifica.py art.pdf"]
      and "SERVE controllo - art" in ripresa and conto(lavoro_b, "art")["viste_da"] == {"tutti": 1} and len(conto(lavoro_b, "art")["letti"]) == 2, caduta + ripresa + str(conto(lavoro_b, "art")))

# una copia del lavoro, presa mentre i lettori leggono: la copia lavora in se', e l'originale resta com'era
lavoro_v = lavoro_nuovo("da-copiare")
pdf_sciolto(lavoro_v, "art.pdf")
giro(lavoro_v, {"lanci": [], **S0})
copia_v = T / "copiato" / "lavoro"
shutil.copytree(lavoro_v, copia_v)
com_era = {x.relative_to(lavoro_v): x.read_bytes() for x in lavoro_v.rglob("*") if x.is_file()}
scrivi_rilettura(di_consegna(copia_v, 1), lettore=1)
chiesti = giro_scaduto(copia_v, {"lanci": [], **S0, "voci": 0})
nella_copia = (di_consegna(copia_v, 2) / "lettore-1.md").read_text(encoding="utf-8")
scrivi_rilettura(di_consegna(copia_v, 1), lettore=2)
out_v = giro(copia_v, {"lanci": [], **S0, "voci": 0})
esito("una copia del lavoro con una consegna aperta registra nella copia cio' che i lettori vi hanno scritto, e li' chiede cio' che manca; nell'originale non cambia un byte",
      f"rilettura-2: {di_consegna(copia_v, 2) / 'lettore-1.md'}" in chiesti and str(copia_v) in nella_copia and str(lavoro_v) not in nella_copia
      and len(conto(copia_v, "art")["letti"]) == 3 and "art: verificato" in out_v and com_era == {x.relative_to(lavoro_v): x.read_bytes() for x in lavoro_v.rglob("*") if x.is_file()},
      chiesti + nella_copia + out_v)

# ---- un documento verificato resta verificato: cio' che si trova dopo la chiusura si dice, e si guarda solo se lo chiede la persona
IN_CORSO = {"riga": "in corso (2000-01-02): 2 punti da guardare", "punti_aperti": 2, "simboli_da_confermare": 0}   # come lo scriveva una versione di prima
ACCANTO = {**IN_CORSO, "riga": "verificato il 2000-01-01 da una persona; una verifica successiva ha trovato 2 punti"}
CAMPIONE = {"estratti": 30, "rivisti": 30, "errori": 0}


def chiuso_da_prima(nome: str, **pagina) -> tuple[Path, Path, Path]:
    """Un documento che una versione di prima ha chiuso, con il campione rivisto e nessun paragrafo riletto: i passi com'erano allora, una
    decisione della persona, il certificato e la consegna. Il lavoro, la cartella del documento e la consegna."""
    lavoro_ = lavoro_nuovo(nome)
    cart, uscita_ = lavoro_ / "art", T / nome / "_OUT"
    (cart / "_raw" / "mineru-ocr").mkdir(parents=True)
    (cart / "art.pdf").write_bytes(b"%PDF-1.4\n")
    (cart / "_raw" / "mineru-ocr" / "middle_json.json").write_text("{}", encoding="utf-8")
    scrivi_paragrafi(cart, "", None, PAR)
    (cart / "_raw" / "go.json").write_text(json.dumps({"passi": {"nome": {"nome": "art"}, "verifica": {}, "editore": {"esito": ""}, "giudici": {"saltati": "nessun punto"},
                                                                 "pagina": {"voci": 0, "quando": "2000-01-01T00:00:00", **pagina}}}), encoding="utf-8")
    (cart / "_raw" / "registro.csv").write_text(";".join(persona.CAMPI_REGISTRO) + "\n" + "P1;visto;testo;1" + ";" * (len(persona.CAMPI_REGISTRO) - 4) + "\n", encoding="utf-8-sig")
    fatto = programmi({"lanci": [], "verificato": True, "punti": 0, "campione": CAMPIONE})
    fatto("verifica.py", str(cart / "art.pdf"), registro=None)
    fatto("certificato.py", str(cart / "art.pdf"), registro=None)
    go.consegna.consegna(cart, uscita_)
    with open(uscita_ / "art" / "art.md", "a", encoding="utf-8") as f:
        f.write("\nUna nota di chi legge.\n")
    return lavoro_, cart, uscita_


def com_e(*cartelle: Path) -> dict:
    return {x: x.read_bytes() for c in cartelle for x in sorted(c.rglob("*")) if x.is_file()}


def di_stato(cart: Path, **campi) -> None:
    """Una verifica lanciata a mano: riscrive il solo stato."""
    f = cart / "_raw" / "stato-verifica.json"
    f.write_text(json.dumps({**json.loads(f.read_text(encoding="utf-8")), **campi}), encoding="utf-8")


detti = []
for nome_, pagina_, stato_ in (("chiuso", {"chiuso": True, "md": "0" * 64}, IN_CORSO), ("chiuso-senza-segno", {}, IN_CORSO), ("detto-accanto", {"chiuso": True}, ACCANTO)):
    lavoro_, cart_, uscita_ = chiuso_da_prima(nome_, **pagina_)
    zitti = chiama(go.stato, lavoro_, None, uscita_)[1] + giro(lavoro_, {"lanci": []}, uscita=uscita_)
    di_stato(cart_, **stato_)
    prima_, S = com_e(cart_, uscita_), {"lanci": []}
    detto_, detto_a = chiama(go.stato, lavoro_, None, uscita_)[1], giro(lavoro_, S, uscita=uscita_)
    accanto = "una verifica successiva ha trovato 2 punti; se vuoi guardarli: "
    detti.append((f"art: verificato; {accanto}" in detto_ and f"AVVISO - `art`: e' verificato; {accanto}" in detto_a and detto_.count(' riguarda "art"') == detto_a.count(' riguarda "art"') == 1
                  and S["lanci"] == ["mattino.py lavoro"] and com_e(cart_, uscita_) == prima_ and "art: verificato\n" in zitti and "successiva" not in zitti, zitti, detto_, detto_a, S["lanci"]))
di_stato(cart_, simboli_da_confermare=1, rilettura={"paragrafi": 3, "letti": 1, "da_chiedere": 4})
_, tutto_ = chiama(go.stato, lavoro_, None, uscita_)
# la sezione di un libro ha i suoi file, e il comando la nomina
for x in ("testo.md", "certificato.md", "_raw/go.json", "_raw/stato-verifica.json"):
    f = cart_ / x
    shutil.copy(f, f.with_name("01-uno.md" if x == "testo.md" else f.stem + "-01-uno" + f.suffix))
sezione_ = go.Unita(cart_ / "art.pdf", "01-uno")
detto_s = go.trovato_dopo(sezione_, sezione_.passi()["pagina"])
esito("un documento verificato resta verificato, anche se lo ha chiuso una versione di prima: se una verifica lanciata dopo ha trovato dei punti, stato e avanti lo dicono "
      "accanto, con il comando che li porta alla persona, e non cambia nient'altro", all(x[0] for x in detti)
      and "una verifica successiva ha trovato 2 punti, 1 simboli da confermare, 4 correzioni della rilettura; se vuoi guardarli: " in tutto_ and detto_s.endswith(' riguarda "art" --nome "01-uno"'),
      str(detti) + tutto_ + detto_s)
intero_, S = passi(lavoro_, "art"), {"lanci": [], "punti": 2, "voci": 2, "simboli": 0, "campione": CAMPIONE}
notte.esegui = programmi(S)
_, detto_ = chiama(go.riguarda, lavoro_, "art", "01-uno", uscita_)
esito("di un libro si riguarda la sola sezione nominata", S["lanci"] == ["verifica.py art.pdf --nome 01-uno", "certificato.py art.pdf --nome 01-uno",
                                                                         "controllo.py prepara art.pdf --nome 01-uno", "mattino.py lavoro"]
      and "SERVE controllo - art / 01-uno" in detto_ and passi(lavoro_, "art") == intero_ and sezione_.passi()["pagina"].get("chat"), detto_ + str(S["lanci"]))

# la persona chiede di riguardarlo
lavoro_, cart_, uscita_ = chiuso_da_prima("riguardato", chiuso=True)
di_stato(cart_, **IN_CORSO)
registro_, testo_ = (cart_ / "_raw" / "registro.csv").read_bytes(), (uscita_ / "art" / "art.md").read_bytes()
S = {"lanci": [], "punti": 2, "voci": 2, "simboli": 0, "campione": CAMPIONE}
notte.esegui = programmi(S)
_, detto_ = chiama(go.riguarda, lavoro_, "art", None, uscita_)
pagina_, segno_, fine_ = passi(lavoro_, "art")["pagina"], (uscita_ / "art" / "NON-VERIFICATO.md").is_file(), passi(lavoro_, "art")["controllato"]["fine"]
consegnato_ = ((uscita_ / "art" / "art.md").read_bytes(), (uscita_ / "art" / "certificato.md").read_text(encoding="utf-8"))
esito("riguardato a richiesta, un documento verificato torna al controllo con i soli punti nuovi, e nessuno rilegge il testo da capo: la verifica non lo cambia, le decisioni "
      "restano, e nella consegna il testo e' quello che chi legge ha, mentre il certificato non lo dice piu' verificato",
      S["lanci"] == ["verifica.py art.pdf", "certificato.py art.pdf", "controllo.py prepara art.pdf", "mattino.py lavoro"] and "SERVE controllo - art" in detto_
      and "SERVE rilettura" not in detto_ and pagina_.get("chat") and not pagina_.get("chiuso") and (cart_ / "_raw" / "registro.csv").read_bytes() == registro_
      and consegnato_[0] == testo_ and "- **Stato:** in corso" in consegnato_[1] and segno_ and riaprono(S) and fine_ == "2000-01-01T00:00:00", detto_ + str(S["lanci"]) + str(pagina_) + consegnato_[1])
intanto_ = S["pagina_intanto"]
S = {"lanci": [], "punti_dopo": 1, "voci": 1, "simboli": 0, "campione": CAMPIONE}
notte.esegui = programmi(S)
_, a_meta_ = chiama(go.controllato, lavoro_, "art", None, "Una Persona", uscita_)
riapre_ = riaprono(S) and passi(lavoro_, "art")["controllato"]["fine"] > fine_
S_f = {"lanci": [], "verificato": True, "punti_dopo": 0, "campione": CAMPIONE}
notte.esegui = programmi(S_f)
_, fine_ = chiama(go.controllato, lavoro_, "art", None, "Una Persona", uscita_)
esito("mentre il controllo si prepara il documento ha ancora il suo passo, e un go.py avanti che aspetta altro non lo prende a meta'", intanto_ and S["pagina_intanto"])
esito("un documento riguardato che la persona lascia a meta' torna con i punti che restano, senza i lettori; quando li ha chiusi e' di nuovo verificato, con il suo certificato "
      "e la consegna del testo di adesso", "SERVE controllo - art" in a_meta_ and "riletti sulle pagine" not in a_meta_ and "art: verificato; il certificato e' scritto" in fine_
      and passi(lavoro_, "art")["pagina"].get("chiuso") is True and not (uscita_ / "art" / "NON-VERIFICATO.md").exists() and "- **Stato:** verificato" in (uscita_ / "art" / "certificato.md").read_text(encoding="utf-8")
      and b"nota di chi legge" not in (uscita_ / "art" / "art.md").read_bytes() and riapre_, a_meta_ + fine_)

niente = []
for nome_, S in (("niente", {"verificato": True, "punti": 0}), ("altro", {"punti": 0, "simboli": 0})):   # verificato, o fermo per altro che i punti
    lavoro_, cart_, uscita_ = chiuso_da_prima("riguardato-" + nome_, chiuso=True)
    prima_, S = com_e(cart_ / "_raw", uscita_), {"lanci": [], "campione": CAMPIONE, **S}
    notte.esegui = programmi(S)
    rc_, detto_ = chiama(go.riguarda, lavoro_, "art", None, uscita_)
    dopo_ = com_e(cart_ / "_raw", uscita_)
    niente.append((rc_ == 0 and S["lanci"] == ["verifica.py art.pdf"] and "niente da chiedere: resta verificato" in detto_
                   and {x.name for x in dopo_ if dopo_[x] != prima_.get(x)} <= {"stato-verifica.json"}, S["lanci"], detto_))
esito("se riguardandolo non si trova niente da chiedere il documento resta com'era, chiuso, con il certificato e la consegna che ha", all(x[0] for x in niente), niente)
aspettano = []
for nome_, altro_ in (("campione", {"campione": {**CAMPIONE, "da_richiedere": 1}}), ("errore", {"campione": {**CAMPIONE, "errori": 1}}), ("libera", {"stato": {"correzioni_libere_da_applicare": 1}}), ("correzione", {"stato": {"correzioni_non_applicate": 1}})):
    lavoro_, cart_, uscita_ = chiuso_da_prima("riguardato-" + nome_, chiuso=True)
    S = {"lanci": [], "campione": CAMPIONE, "punti": 0, "simboli": 0, "voci": 1, **altro_}
    notte.esegui = programmi(S)
    rc_, detto_ = chiama(go.riguarda, lavoro_, "art", None, uscita_)
    aspettano.append((rc_ == 0 and "resta verificato" not in detto_ and "SERVE controllo - art" in detto_ and "controllo.py prepara art.pdf" in S["lanci"] and not passi(lavoro_, "art")["pagina"].get("chiuso"), nome_, S["lanci"], detto_))
esito("un documento riguardato che aspetta la persona per altro che i punti torna a lei, e non si dice verificato: una voce del campione che ha riaperto, un errore che nessuno ha corretto, "
      "una correzione che il testo non porta ancora", all(x[0] for x in aspettano), aspettano)

# cio' che il programma porta da se': la correzione di una regola, o il ritiro di una che la persona ha annullato. Non c'e' una voce da chiedere, e nessuno da far leggere
DELLE_REGOLE, ANNULLATE = "2 correzioni confermate da applicare con --aggiorna", "1 correzioni annullate da togliere dal .md con --aggiorna"
DA_SE = [PAR[0], "Il secondo paragrafo, corretto da una regola.", PAR[2]]


def senza_modelli(fai):
    """Cio' che fai() risponde, mentre i modelli non sono scelti."""
    scelti = modelli.FILE.read_bytes()
    modelli.FILE.unlink()
    try:
        return fai()
    finally:
        modelli.FILE.write_bytes(scelti)
        modelli.scrivi_mandati(modelli.leggi())


def in_corso(*cose: str) -> dict:
    return {"riga": f"in corso (2000-01-02): 0 punti da guardare, {', '.join(cose)} ([rapporto](_raw/verifica.md))"}


def letto_e_chiuso(nome: str) -> tuple[Path, Path, Path]:
    """Un documento che i lettori hanno letto tutto, chiuso da se', con il certificato e la consegna."""
    lavoro_, uscita_ = lavoro_nuovo(nome), T / nome / "_OUT"
    pdf_sciolto(lavoro_, "art.pdf")
    giro(lavoro_, {"lanci": [], **S0}, uscita=uscita_)
    scrivi_rilettura(lavoro_ / "_controllo" / "rilettura-art-1")
    giro(lavoro_, {"lanci": [], **S0}, uscita=uscita_)
    return lavoro_, lavoro_ / "art", uscita_


def a_posto(lavoro_: Path, cart_: Path, uscita_: Path) -> tuple[bool, str]:
    """Se il testo porta la correzione, e il certificato e la consegna sono i suoi."""
    detto_ = (cart_ / "testo.md").read_text(encoding="utf-8"), (uscita_ / "art" / "art.md").read_text(encoding="utf-8"), (uscita_ / "art" / "certificato.md").read_text(encoding="utf-8")
    p_ = passi(lavoro_, "art")
    return (detto_[0] == detto_[1] and DA_SE[1] in detto_[0] and "- **Stato:** verificato" in detto_[2] and not (uscita_ / "art" / "NON-VERIFICATO.md").exists() and p_["pagina"].get("chiuso") is True
            and "consegna" not in p_ and certificato.impronta_testo(cart_ / "testo.md") == certificato.impronta_descritta(cart_ / "certificato.md")), str((*detto_, p_))


da_se = {}
for nome_, fai_ in (("riguarda", lambda l_, u_: chiama(go.riguarda, l_, "art", None, u_)[1]), ("lasciato", lambda l_, u_: giro(l_, S, uscita=u_))):
    for cosa_ in (DELLE_REGOLE, ANNULLATE):
        lavoro_, cart_, uscita_ = letto_e_chiuso(f"da-se-{nome_}-{len(cosa_)}")
        if nome_ == "lasciato":   # com'era un documento che una coda di prima lasciava li': non verificato, e senza una voce
            f_ = cart_ / "_raw" / "go.json"
            p_ = json.loads(f_.read_text(encoding="utf-8"))
            p_["passi"]["pagina"] = {"voci": 0, "quando": "2000-01-03T00:00:00"}
            f_.write_text(json.dumps(p_), encoding="utf-8")
            di_stato(cart_, punti_aperti=0, simboli_da_confermare=0, **in_corso(cosa_))
        S = {"lanci": [], **S0, "voci": 0, "paragrafi_dopo": DA_SE, "stato": in_corso(cosa_), "stato_dopo": {}}
        notte.esegui = programmi(S)
        detto_ = senza_modelli(lambda: fai_(lavoro_, uscita_))
        bene_, com_e_ = a_posto(lavoro_, cart_, uscita_)
        da_se[nome_, cosa_] = (bene_ and "SERVE rilettura" not in detto_ and "SERVE controllo" not in detto_ and "controllo.py prepara art.pdf" not in S["lanci"] and "art: verificato" in detto_
                               and "adesso e' fatto" in detto_ and quanto_riletto(lavoro_) == (3, 0) and (nome_ == "lasciato" or "POI" not in detto_), S["lanci"], detto_, com_e_)
esito("un documento a cui manca soltanto cio' che il programma porta da se', la correzione di una regola o il ritiro di una annullata, torna verificato senza una persona, senza i lettori e senza i modelli "
      "scelti: il testo la porta, chi l'aveva letto resta, e il certificato e la consegna si rifanno; riguardandolo, o se un lancio di prima l'aveva lasciato li'", all(x[0] for x in da_se.values()), da_se)

# se il testo non la prende non si dice fatto
lavoro_, cart_, uscita_ = letto_e_chiuso("da-se-e-non-entra")
S = {"lanci": [], **S0, "voci": 0, "stato": in_corso(DELLE_REGOLE)}
notte.esegui = programmi(S)
_, detto_ = chiama(go.riguarda, lavoro_, "art", None, uscita_)
esito("se il testo non la prende il documento non si dice a posto, e si dice perche'", "adesso e' fatto" not in detto_ and "AVVISO - `art`: 2 correzioni confermate da applicare: il programma ci ha provato" in detto_ and "resta verificato" not in detto_
      and S["lanci"].count("verifica.py art.pdf --aggiorna") == 1 and (uscita_ / "art" / "NON-VERIFICATO.md").is_file(), detto_ + str(S["lanci"]))

# la coda ci prova una volta per lancio, e non a ogni pausa
u_, g_ = go.Unita(cart_ / "art.pdf", None), go.Giro(lavoro_, None)
S["lanci"].clear()
notte.esegui = programmi(S)
with contextlib.redirect_stdout(io.StringIO()):
    for _ in range(3):
        u_.segna("pagina", voci=0)
        go.riapri_per_le_libere(u_, g_)
esito("un documento il cui testo non prende le correzioni gia' decise si ritenta una volta per lancio, con un avviso solo", S["lanci"].count("verifica.py art.pdf --aggiorna") == 1 and len(g_.avvisi) == 1, (S["lanci"], g_.avvisi))
# un libro: la consegna di una sezione corretta non e' riuscita, e un'altra sezione chiede di lasciare il testo com'e'
libro_ = T / "due-sezioni" / "lavoro" / "libro"
(libro_ / "_raw").mkdir(parents=True)
for s_, segno_ in (("a", {"consegna": {}}), ("b", {})):
    (libro_ / "_raw" / f"go-{s_}.json").write_text(json.dumps({"passi": segno_}), encoding="utf-8")
fermi_ = []
for togli_ in (False, True):
    if togli_:
        go.togli_il_segno(libro_)
    g_ = go.Giro(libro_.parent, None)
    go.fuori(go.Unita(libro_ / "libro.pdf", "b"), g_, testo_fermo=True)
    fermi_.append(g_.da_consegnare[libro_][1])
esito("la consegna di un libro porta il testo di adesso se una sua sezione aspetta ancora di consegnarlo, anche quando la chiede un'altra che lo lascerebbe com'e'", fermi_ == [False, True], fermi_)

# lo stesso per un documento chiuso il cui testo e' cambiato dopo, che la coda riprende
lavoro_, cart_, uscita_ = chiuso_da_prima("da-se-e-corretto", chiuso=True)
(cart_ / "testo.md").write_text("\n\n".join(["Il primo, corretto dopo.", *PAR[1:]]) + "\n", encoding="utf-8")
S = {"lanci": [], "verificato": True, "punti": 0, "punti_dopo": 0, "simboli": 0, "voci": 0, "campione": CAMPIONE, "paragrafi_dopo": ["Il primo, corretto dopo.", *DA_SE[1:]], "stato": in_corso(DELLE_REGOLE), "stato_dopo": {}}
detto_ = senza_modelli(lambda: giro(lavoro_, S, uscita=uscita_))
esito("e cosi' se il testo di un documento chiuso e' cambiato dopo, e una regola ha una correzione che aspetta", a_posto(lavoro_, cart_, uscita_)[0] and S["lanci"] == ["verifica.py art.pdf", "verifica.py art.pdf --aggiorna", "certificato.py art.pdf"],
      detto_ + str(S["lanci"]) + a_posto(lavoro_, cart_, uscita_)[1])

# insieme a un punto per la persona non si tocca niente: la regola entra con la fine del suo controllo
lavoro_, cart_, uscita_ = letto_e_chiuso("da-se-e-un-punto")
prima_ = (cart_ / "testo.md").read_bytes()
S = {"lanci": [], **S0, "voci": 1, "punti": 1, "paragrafi_dopo": DA_SE, "stato": {"riga": f"in corso (2000-01-02): 1 punti da guardare, {DELLE_REGOLE} ([rapporto](_raw/verifica.md))"}}
notte.esegui = programmi(S)
_, detto_ = chiama(go.riguarda, lavoro_, "art", None, uscita_)
esito("con un punto per la persona il documento riguardato torna a lei, e la correzione di una regola aspetta la fine del controllo", "SERVE controllo - art" in detto_ and not any("--aggiorna" in x for x in S["lanci"])
      and (cart_ / "testo.md").read_bytes() == prima_, detto_ + str(S["lanci"]))

# le ragioni che nessun conto porta stanno nella riga dello stato; cio' che manca di una lettura non riapre niente
dice_ = {x: go.che_cosa_aspetta(in_corso(*x)) for x in (("1 correzioni annullate da togliere dal .md con --aggiorna",), ("1 righe del registro con un esito da correggere", "2 correzioni senza il numero della pagina"),
                                                       ("il registro delle correzioni libere non si legge (riga 3)",), ("testo da rileggere sulle pagine (0 paragrafi letti su 3, e 3 da un lettore solo)",),
                                                       ("campione da rivedere (0 di 30)", "chiusure dei giudici del campione da rivedere (1 di 4)"), ("nessun paragrafo da rileggere",))}
lavoro_, cart_, uscita_ = chiuso_da_prima("riguardato-esito-ignoto", chiuso=True)
S = {"lanci": [], "campione": CAMPIONE, "punti": 0, "simboli": 0, "voci": 0, "stato": in_corso("1 righe del registro con un esito da correggere")}
notte.esegui = programmi(S)
_, detto_ = chiama(go.riguarda, lavoro_, "art", None, uscita_)
esito("cio' che un documento aspetta lo dice la riga del suo stato, con ogni ragione, salvo cio' che manca di una lettura o di un campione; e uno senza voci e non verificato dice perche'",
      [bool(x) for x in dice_.values()] == [True, True, True, False, False, False] and all(k[0] in v for k, v in dice_.items() if v) and "resta verificato" not in detto_
      and "niente da chiedere alla persona, e il documento non e' verificato: 1 righe del registro con un esito da correggere" in detto_
      and "1 righe del registro con un esito da correggere" in chiama(go.stato, lavoro_, None, uscita_)[1], (dice_, detto_))

# una consegna che non si scrive non si dimentica
lavoro_, cart_, uscita_ = letto_e_chiuso("consegna-mancata")
scrivi_paragrafi(cart_, "", None, DA_SE)
vera_ = go.consegna.consegna
go.consegna.consegna = lambda *a: (_ for _ in ()).throw(PermissionError(13, "il testo consegnato e' aperto in un altro programma"))
senza_ = giro(lavoro_, {"lanci": [], **S0, "verificato": True}, uscita=uscita_)
manca_, stato_ = passi(lavoro_, "art").get("consegna"), chiama(go.stato, lavoro_, None, uscita_)[1]
go.consegna.consegna = vera_
S = {"lanci": [], **S0, "verificato": True}
rifatta_ = senza_modelli(lambda: giro(lavoro_, S, uscita=uscita_))
esito("una consegna che un lancio non riesce a scrivere la rifa' il lancio dopo, anche senza i modelli scelti e senza rifare la verifica, e fino ad allora stato lo dice", "la consegna non si scrive" in senza_ and "ci riprova il prossimo lancio" in senza_
      and manca_ is not None and "la consegna non e' arrivata in fondo" in stato_ and "art: consegnato in" in rifatta_ and S["lanci"] == [] and a_posto(lavoro_, cart_, uscita_)[0]
      and "la consegna non e' arrivata in fondo" not in chiama(go.stato, lavoro_, None, uscita_)[1], (senza_, manca_, stato_, rifatta_, S["lanci"], a_posto(lavoro_, cart_, uscita_)[1]))

# senza i modelli: chi riceve sa che un documento chiuso non e' piu' verificato; e uno fermo per un errore non si tocca
lavoro_, cart_, uscita_ = letto_e_chiuso("non-piu-verificato")
scrivi_paragrafi(cart_, "", None, DA_SE)
S = {"lanci": [], **S0, "punti": 1, "voci": 1}
detto_ = senza_modelli(lambda: giro(lavoro_, S, uscita=uscita_))
certo_ = (uscita_ / "art" / "certificato.md").read_text(encoding="utf-8")
lavoro_e, cart_e, uscita_e = letto_e_chiuso("fermo-e-chiuso")
scrivi_paragrafi(cart_e, "", None, DA_SE)
go.Unita(cart_e / "art.pdf").segna("errore", detto="si rompe apposta")
S_e = {"lanci": [], **S0, "verificato": True}
fermo_ = senza_modelli(lambda: giro(lavoro_e, S_e, uscita=uscita_e))
esito("senza i modelli scelti un documento chiuso che non e' piu' verificato si consegna NON VERIFICATO, e il certificato consegnato non dice il falso; uno fermo per un errore aspetta --riprova",
      "art: consegnato NON VERIFICATO in" in detto_ and "non e' piu' verificato" in detto_ and "SERVE modelli - " in detto_ and "- **Stato:** in corso" in certo_ and (uscita_ / "art" / "NON-VERIFICATO.md").is_file()
      and S_e["lanci"] == [] and "errore" in passi(lavoro_e, "art"), (detto_, certo_, fermo_, S_e["lanci"]))

# un documento verificato altrove, che la coda non aveva: la prima verifica non lo riapre
lavoro_, cart_, uscita_ = chiuso_da_prima("verificato-altrove")
(cart_ / "_raw" / "go.json").unlink()
S = {"lanci": [], "verificato": True}
detto_ = giro(lavoro_, S, solo="art", uscita=uscita_)
di_stato(cart_, **ACCANTO)
esito("un documento che arriva nella coda gia' verificato si verifica con i programmi di adesso e resta verificato; cio' che ci si trova si dice accanto",
      S["lanci"][:1] == ["verifica.py art.pdf"] and not S["riapre"] and "art: verificato" in detto_ and passi(lavoro_, "art")["pagina"].get("chiuso") is True
      and "art: verificato; una verifica successiva ha trovato 2 punti; se vuoi guardarli: " in chiama(go.stato, lavoro_, None, uscita_)[1], detto_ + str(S))

lavoro_, cart_, _ = chiuso_da_prima("non-da-riguardare", chat=True, voci=3)
(lavoro_ / "fuori").mkdir()
(lavoro_ / "fuori" / "testo.md").write_text("un testo\n", encoding="utf-8")
S = {"lanci": []}
notte.esegui, com_era_ = programmi(S), com_e(lavoro_)
rifiuti = [chiama(go.riguarda, lavoro_, *x) for x in (("art", None), ("art", "non-c-e"), ("fuori", None))]
esito("si riguarda solo un documento che la coda ha chiuso: uno che aspetta la persona, una sezione che non c'e' e uno fuori dalla coda si rifiutano, non parte niente e resta tutto com'era",
      [x[0] for x in rifiuti] == [1, 1, 1] and "art non e' un documento verificato e chiuso" in rifiuti[0][1] and "art / non-c-e non e'" in rifiuti[1][1]
      and "fuori non e' un documento della coda" in rifiuti[2][1] and not S["lanci"] and com_e(lavoro_) == com_era_, rifiuti)

# una lettura che arriva a documento chiuso: lo aveva chiuso una versione di prima, che si contentava di un lettore solo, e chiuso resta
lavoro_ = secondo_in_ritardo("tardi-chiuso")
dati = conto(lavoro_, "art")
rilettura.scrivi(lavoro_ / "art" / "_raw", "", {"letti": {c: {"chi": "assistente", "esito": "giusto", "modello": x[0]["modello"], "letture": 1} for c, x in dati["in_sospeso"].items()}, "proposte": [], "punti": {}})
programmi({"lanci": [], "verificato": True})("verifica.py", str(lavoro_ / "art" / "art.pdf"), registro=None)
programmi({"lanci": []})("certificato.py", str(lavoro_ / "art" / "art.pdf"), registro=None)
f_ = lavoro_ / "art" / "_raw" / "go.json"
passi_ = passi(lavoro_, "art")
f_.write_text(json.dumps({"passi": {**passi_, "pagina": {"voci": 0, "chiuso": True, "quando": "2000-01-01T00:00:00"},
                                    "rilettura": {"cartella": str(di_consegna(lavoro_, 1)), "applicata": True, "arrivati": go.quanto_e_arrivato(di_consegna(lavoro_, 1))}}}), encoding="utf-8")
S_c = {"lanci": [], **SR}
chiuso_c = chiama(go.stato, lavoro_)[1] + giro(lavoro_, S_c)
esito("un documento verificato da una versione che si contentava di un lettore solo resta verificato, e nessuno gli chiede l'altra lettura", "art: verificato\n" in chiuso_c and "SERVE" not in chiuso_c
      and "ERRORE" not in chiuso_c and S_c["lanci"] == ["mattino.py lavoro"] and quanto_riletto(lavoro_) == (3, 0), chiuso_c + str(S_c))
scrivi_rilettura(di_consegna(lavoro_, 1), {"b002": ("x = 2", "x = −2")}, lettore=2)
S = {"lanci": [], **SR}
detto_, detto_a = chiama(go.stato, lavoro_)[1], giro(lavoro_, S)
S_t = {"lanci": [], **SR, "simboli": 0}
notte.esegui = programmi(S_t)
_, chiesto_ = chiama(go.riguarda, lavoro_, "art", None)
esito("una lettura che arriva a documento chiuso non lo riapre: stato e avanti la dicono accanto, e la porta alla persona chi chiede di riguardarlo",
      "art: verificato; una lettura delle pagine e' arrivata dopo la chiusura; se vuoi guardarla: " in detto_ and "una lettura delle pagine e' arrivata" in detto_a and "SERVE" not in detto_a
      and S["lanci"] == ["mattino.py lavoro"] and "SERVE controllo - art" in chiesto_ and riaprono(S_t) and len(S_t["riapre"]) == 2 and [p["nuovo"] for p in conto(lavoro_, "art")["proposte"]] == ["Il secondo, con x = −2."],
      detto_ + detto_a + str(S["lanci"]) + chiesto_)

# la persona corregge un documento chiuso, e la verifica non lo da' piu' per finito senza avere niente da chiederle
lavoro_, cart_, uscita_ = chiuso_da_prima("corretto-e-riaperto", chiuso=True)
scrivi_paragrafi(cart_, "", None, [PAR[0], "Il secondo, con x = 3.", PAR[2]])
di_stato(cart_, **IN_CORSO)
_, detto_ = chiama(go.stato, lavoro_, None, uscita_)
S_r = [{"lanci": [], "punti": 0, "simboli": 0, "voci": 0, "campione": CAMPIONE} for _ in range(2)]
for S in S_r:
    giro(lavoro_, S, uscita=uscita_)
esito("un documento chiuso che la persona corregge lo riprende la coda, e stato dice solo questo; se non e' piu' verificato non tiene il certificato che lo diceva: si riscrive "
      "una volta, e il lancio dopo non ricomincia", "il certificato non e' del testo di adesso: lo rifa'" in detto_ and "successiva" not in detto_ and
      S_r[0]["lanci"] == ["verifica.py art.pdf", "certificato.py art.pdf", "controllo.py prepara art.pdf", "mattino.py lavoro"] and S_r[1]["lanci"] == ["mattino.py lavoro"]
      and "- **Stato:** in corso" in (uscita_ / "art" / "certificato.md").read_text(encoding="utf-8"), detto_ + str(S_r))

# un controllo sospeso non torna fuori quando non c'e' piu': il testo riletto si e' chiuso da se', e la persona lo corregge dopo
lavoro_o = lavoro_nuovo("riletto-e-riaperto")
pdf_sciolto(lavoro_o, "art.pdf")
giro(lavoro_o, {"lanci": [], **SV})
scrivi_rilettura(di_consegna(lavoro_o, 1), lettore=1)
sospeso = "SERVE controllo - art" in giro_scaduto(lavoro_o, {"lanci": [], **SV})
scrivi_rilettura(di_consegna(lavoro_o, 2))
chiuso_o = giro(lavoro_o, {"lanci": [], **SV})
scrivi_paragrafi(lavoro_o / "art", "", None, [PAR[0], "Il secondo, con x = 3.", PAR[2]])
riscrivi.segna_fonte(lavoro_o / "art" / "_raw", "", lavoro_o / "art" / "testo.md")
riaperto = [giro(lavoro_o, {"lanci": [], **SV}) for _ in range(2)]
esito("un controllo che la rilettura ha reso inutile non torna alla persona quando il documento si riapre per il testo corretto dopo: il paragrafo cambiato va ai lettori, "
      "e si aspettano", sospeso and "art: verificato" in chiuso_o and "SERVE rilettura - art" in riaperto[0] and "1 paragrafi da rileggere" in riaperto[0]
      and "SERVE controllo" not in "".join(riaperto) and "ATTESA" in riaperto[1] and "sospesa" not in passi(lavoro_o, "art"), (sospeso, chiuso_o, riaperto))

# ogni lettura porta il modello che il suo mandato aveva quando si e' chiesta, e un paragrafo i soli modelli che l'hanno letto
letti_da = {}
partiti = [modelli.nel_mandato(n) for n in rilettura.LETTORI]
tenuta = modelli.FILE.read_bytes()
for nome in ("due", "uno-solo"):
    lavoro_x = lavoro_nuovo("riletto-da-" + nome)
    pdf_sciolto(lavoro_x, "art.pdf")
    giro(lavoro_x, {"lanci": [], **SR})
    scrivi_rilettura(di_consegna(lavoro_x, 1), lettore=1)
    if nome == "due":
        scrivi_rilettura(di_consegna(lavoro_x, 1), lettore=2)
        # la persona cambia il secondo lettore quando i suoi hanno gia' finito
        chiama(modelli.comanda, None, ["claude-opus-5-5", "high"], True)
        giro(lavoro_x, {"lanci": [], **SR})
        cambiato = modelli.nel_mandato(rilettura.LETTORI[1])
        modelli.FILE.write_bytes(tenuta)
        modelli.scrivi_mandati(modelli.leggi())
    else:
        giro_scaduto(lavoro_x, {"lanci": [], **SR})
    dati = conto(lavoro_x, "art")
    letti_da[nome] = {(x["modello"], x["letture"]) for x in dati["letti"].values()}, {y["modello"] for x in dati["in_sospeso"].values() for y in x}
esito("il conto dice i modelli che hanno letto davvero: quelli dei mandati quando le letture si sono chieste, anche se la persona li ha poi cambiati, e il solo primo se il "
      "secondo lettore non ha risposto", letti_da == {"due": ({(",".join(partiti), 2)}, set()), "uno-solo": (set(), {partiti[0]})} and cambiato == "claude-opus-5-5" and len(set(partiti)) == 2,
      (letti_da, partiti, cambiato))

# ---- quante voci aspettano la persona: quelle del file del controllo, le correzioni dei giudici e quelle della rilettura
lavoro_d = Path(go.LAVORO)
cart_d = lavoro_d / "con-la-parte-d"
(cart_d / "_raw").mkdir(parents=True)
(cart_d / "con-la-parte-d.pdf").write_bytes(b"%PDF-1.4\n")
PAR_D = ["the ratio AB is high", "the valve y z", "un terzo"]
scrivi_paragrafi(cart_d, "", None, PAR_D)


def scrivi_csv(f, campi, righe):
    with open(f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, campi, delimiter=";", restval="")
        w.writeheader()
        w.writerows(righe)


scrivi_csv(cart_d / "_raw" / "registro.csv", persona.CAMPI_REGISTRO, [
    {"id": f"P{k}", "stato": "aperto", "tipo": "testo", "pagina": "1", "riga": "3" if k == 1 else "1", "pdf": "x", "md": PAR_D[1] if k == 1 else PAR_D[0]} for k in (1, 2, 3, 4)])
scrivi_csv(cart_d / "_raw" / "proposte-giudici.csv", ["id", "prima", "dopo", "commento", "quando"],
           [{"id": f"P{k}", "prima": "AB", "dopo": "A/B", "commento": "composta", "quando": "2026-01-01"} for k in (2, 3, 4)])
(lavoro_d / "controllo-con-la-parte-d.md").write_text("# Controllo\n\n## A\n\n### A.1 - testo, pagina 1 [p:P1]\n\n**Risposta:** \n", encoding="utf-8")
u_d = go.Unita(cart_d / "con-la-parte-d.pdf")
senza_t = go.voci_che_restano(u_d)
elemento_d = json.loads((cart_d / "_raw" / "mappa.json").read_text(encoding="utf-8"))["elementi"][2]
rilettura.scrivi(u_d.raw, "", {"letti": {}, "proposte": [{"codice": "t:" + rilettura.chiave(PAR_D[2], elemento_d), "testo": PAR_D[2], "stato": "da chiedere"}], "punti": {}})
esito("la riga del controllo conta tutte le voci che aspettano la persona: i punti del file del controllo, le correzioni proposte dai giudici, che stanno a parte, e quelle "
      "della rilettura", senza_t == "4 voci da guardare" and go.voci_che_restano(u_d) == "1 correzioni da approvare e 4 voci da guardare", (senza_t, go.voci_che_restano(u_d)))

# ---- la riga di uno stato dice anche che cosa manca della rilettura
RIL = {"paragrafi": 40, "letti": 10, "da_chiedere": 17}
righe_s = [go.conti_dello_stato({"punti_aperti": 0, "simboli_da_confermare": 0, **x}) for x in (
    {"riga": "in corso", "rilettura": RIL}, {"riga": "in corso", "rilettura": {"paragrafi": 40, "letti": 0, "da_chiedere": 0}, "campione": {"estratti": 30, "rivisti": 2}},
    {"riga": "in corso"}, {"riga": "verificato il 2000-01-01", "rilettura": RIL})]
esito("la riga di un documento senza punti aperti dice le correzioni della rilettura da approvare e i paragrafi da rileggere; non di uno verificato, ne' di uno che si chiude "
      "con il campione", righe_s == ["0 punti aperti, 0 simboli da confermare; 17 correzioni della rilettura da approvare; 13 paragrafi da rileggere sulle pagine",
                                     "0 punti aperti, 0 simboli da confermare", "0 punti aperti, 0 simboli da confermare", "verificato"], righe_s)

# ---- una scansione si dice appena arriva, prima della lettura, con i nomi da confermare e senza
detti = {}
for nome, rinomina in (("subito", False), ("con-i-nomi", True)):
    lavoro_sc = lavoro_nuovo("scansione-" + nome)
    pdf_sciolto(lavoro_sc, "scansione.pdf", testo=" ")
    pdf_sciolto(lavoro_sc, "nativo.pdf", testo="una pagina con il suo testo")
    detti[nome] = [x for x in giro(lavoro_sc, {"lanci": []}, rinomina=rinomina).splitlines() if "PDF nativo" in x]
esito("un PDF senza testo si dice con un AVVISO quando arriva, prima della lettura; di uno con il testo non si dice niente",
      all(len(x) == 1 and x[0].startswith("AVVISO - `scansione") and "nessuna pagina porta testo" in x[0] for x in detti.values()), detti)

SOGLIA = {"una bianca su dieci": (1, 10, ""), "una su quattro": (1, 4, ""), "due su undici": (2, 11, ""), "due su dieci": (2, 10, "2 pagine su 10 non portano testo"),
          "tutte e tre": (3, 3, "nessuna pagina porta testo"), "una sola, bianca": (1, 1, "nessuna pagina porta testo")}
detti = {}
for nome, (vuote, tutte, _) in SOGLIA.items():
    TESTI["pagine.pdf"] = [" "] * vuote + ["una pagina con il suo testo"] * (tutte - vuote)
    detti[nome] = go.non_nativo(Path("pagine.pdf"))
esito("una pagina bianca o una tavola non fanno una scansione: si dice da due pagine senza testo che sono almeno una su cinque, o se nessuna ne porta",
      all(SOGLIA[k][2] in x and bool(SOGLIA[k][2]) == bool(x) for k, x in detti.items()), detti)

# ---- i permessi della sessione di Claude Code, scritti per il Python di chi installa
# i percorsi del Python e dei programmi sono finti e senza spazi: la cartella temporanea della prova puo' portarne uno
PY_P = str(Path("/AI") / "mineru" / "python.exe")
VB_P = Path("/AI") / "VerbatiMD"
attese_p = [f"{s_}({PY_P} -I -B {x_}:*)" for s_ in ("PowerShell", "Bash")
            for n_ in ("go.py", "controllo.py", "riscrivi.py", "candidati.py")
            for x_ in ("src/" + n_, str(VB_P / "src" / n_), f'"{VB_P / "src" / n_}"')]
esito("le regole dei permessi: per ogni strumento della shell e per go.py, controllo.py, riscrivi.py e candidati.py, il comando "
      "con il Python dato, senza virgolette, e -I -B, con il percorso del programma dalla cartella di VerbatiMD e "
      "con il percorso intero, con le virgolette e senza",
      go.regole_dei_permessi(PY_P, VB_P, VB_P / "src") == attese_p
      and go.regole_dei_permessi(PY_P, VB_P, Path("/altrove") / "src")
      == [f"{s_}({PY_P} -I -B {x_}:*)" for s_ in ("PowerShell", "Bash")
          for n_ in ("go.py", "controllo.py", "riscrivi.py", "candidati.py")
          for x_ in (str(Path("/altrove") / "src" / n_), f'"{Path("/altrove") / "src" / n_}"')],
      str(go.regole_dei_permessi(PY_P, VB_P, VB_P / "src")))
cart_p = T / "permessi" / "VerbatiMD"
cart_p.mkdir(parents=True)
f_p = cart_p / ".claude" / "settings.local.json"
# le regole con il percorso intero: tutte meno quelle con il percorso dalla cartella. Si riconoscono da «-B src/», e
# non da «src/» soltanto, che dove la barra dei percorsi e' «/» sta anche nel percorso intero
intere_p = [r for r in attese_p if "-B src/" not in r]
# l'ultima e' quella della copia del .md da correggere, nella cartella dei documenti
from pathlib import PurePosixPath, PureWindowsPath  # noqa: E402
intere_p.append(go.regola_della_copia(Path(go.LAVORO).resolve()))
esito("la regola della copia da correggere prende il solo file che riscrivi.py apri scrive, in ogni documento, con il percorso come lo vuole Claude Code",
      go.regola_della_copia(PureWindowsPath("C:/dati/lavoro")) == "Edit(//c/dati/lavoro/**/_raw/in-correzione*.md)"
      and go.regola_della_copia(PurePosixPath("/home/ada/lavoro")) == "Edit(//home/ada/lavoro/**/_raw/in-correzione*.md)", intere_p[-1])
rc_p1, out_p1 = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
scritte_p = json.loads(f_p.read_text(encoding="utf-8")) if f_p.is_file() else {}
rc_p2, out_p2 = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
esito("go.py permessi scrive le regole in .claude/settings.local.json della cartella di VerbatiMD e dice i comandi "
      "che la sessione lancia senza chiedere; rilanciato non ne scrive due volte",
      rc_p1 == 0 and scritte_p == {"permissions": {"allow": intere_p}} and "17 regole scritte" in out_p1
      and f'    {PY_P} -I -B "{VB_P / "src" / "go.py"}"' in out_p1
      and rc_p2 == 0 and "0 regole scritte" in out_p2 and "17 c'erano gia'" in out_p2
      and json.loads(f_p.read_text(encoding="utf-8")) == scritte_p, out_p1 + out_p2 + str(scritte_p))
f_p.write_text(json.dumps({"permissions": {"allow": ["Read(./**)", intere_p[0]], "deny": ["Bash(rm:*)"]},
                           "env": {"X": "1"}}), encoding="utf-8")
rc_p3, out_p3 = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
dopo_p3 = json.loads(f_p.read_text(encoding="utf-8"))
esito("le regole di prima e le altre voci del file dei permessi restano: go.py permessi aggiunge le sole regole che "
      "mancano",
      rc_p3 == 0 and dopo_p3 == {"permissions": {"allow": ["Read(./**)", intere_p[0]] + intere_p[1:],
                                                 "deny": ["Bash(rm:*)"]}, "env": {"X": "1"}}
      and "16 regole scritte" in out_p3 and "1 c'erano gia'" in out_p3, out_p3 + str(dopo_p3))
rotti_p = []
for testo_p in ("{non e' JSON", json.dumps(["una", "lista"]), json.dumps({"permissions": {"allow": "tutto"}}),
                json.dumps({"permissions": ["Read"]})):
    f_p.write_text(testo_p, encoding="utf-8")
    rc_r, out_r = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
    rotti_p.append(rc_r == 1 and "PERMESSI - niente scritto" in out_r and f_p.read_text(encoding="utf-8") == testo_p)
f_p.unlink()
rc_s1, out_s1 = chiama(go.permessi, cart_p, str(Path("/con uno spazio") / "python.exe"), VB_P / "src")
rc_s2, out_s2 = chiama(go.permessi, cart_p, PY_P, Path("/Program Files") / "src")
esito("go.py permessi non scrive niente, e lo dice, se il file dei permessi c'e' e non si legge o non ha la forma di "
      "Claude Code, e se il percorso del Python o dei programmi porta uno spazio",
      all(rotti_p) and rc_s1 == 1 and rc_s2 == 1 and not f_p.exists()
      and "con uno spazio" in out_s1 and "porta uno spazio" in out_s1 and "Program Files" in out_s2,
      str(rotti_p) + out_s1 + out_s2)

# ---- la porta e la consegna di un giro di prova: i rilanci che si stampano le riportano
lavoro_gp = lavoro_nuovo("giro-di-prova")
IN_GP, OUT_GP = T / "giro-di-prova" / "_IN", T / "giro-di-prova" / "_OUT"
IN_GP.mkdir()
(lavoro_gp / "vecchio").mkdir()
(lavoro_gp / "vecchio" / "vecchio.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
giro(lavoro_gp, {"lanci": []}, ingresso=IN_GP, uscita=OUT_GP)
f_gp = lavoro_gp / "_controllo" / go.LANCIO
tenuto_gp = json.loads(f_gp.read_text(encoding="utf-8")) if f_gp.is_file() else None
_, stato_gp = chiama(go.stato, lavoro_gp)
_, stato_gp2 = chiama(go.stato, lavoro_gp, None, T / "giro-di-prova" / "_OUT2")
copia_gp = lavoro_nuovo("giro-di-prova-copia")
(copia_gp / "_controllo").mkdir()
(copia_gp / "_controllo" / go.LANCIO).write_text(f_gp.read_text(encoding="utf-8") if f_gp.is_file() else "{}",
                                                  encoding="utf-8")
della_copia = go.del_lancio(copia_gp)
(copia_gp / "_controllo" / go.LANCIO).write_text("non e' JSON", encoding="utf-8")
del_rotto = go.del_lancio(copia_gp)
visto_g = []
_Giro_vero = go.Giro


class _GiroVisto(_Giro_vero):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        visto_g.append((self.ingresso, self.uscita))


go.Giro = _GiroVisto
try:
    chiama(go.controllato, lavoro_gp, "non-c-e", None, "Prova")
    (lavoro_gp / "vecchio" / "_raw").mkdir()
    (lavoro_gp / "vecchio" / "_raw" / "go.json").write_text(json.dumps({"passi": {"pagina": {"chat": True, "voci": 1}}}),
                                                            encoding="utf-8")
    try:
        chiama(go.controllato, lavoro_gp, "vecchio", None, "Prova")
    except Exception:  # noqa: BLE001 - conta il solo giro che controllato ha aperto, non che cosa ne fa dopo
        pass
finally:
    go.Giro = _Giro_vero
(lavoro_gp / "vecchio" / "_raw" / "go.json").unlink()
esito("un lancio della coda con una porta e una consegna che non sono quelle dei luoghi le tiene in _controllo, con la "
      "cartella dei documenti; stato lanciato senza le riporta nel rilancio che stampa, e una sua opzione vince; "
      "controllato lanciato senza lavora con quelle; il file di un'altra cartella, o rotto, non vale",
      tenuto_gp == {"lavoro": str(lavoro_gp.resolve()), "ingresso": str(IN_GP.resolve()),
                    "uscita": str(OUT_GP.resolve())}
      and f'--ingresso "{IN_GP.resolve()}" --uscita "{OUT_GP.resolve()}" avanti --solo "<cartella>"' in stato_gp
      and f'--ingresso "{IN_GP.resolve()}" --uscita "{(T / "giro-di-prova" / "_OUT2").resolve()}" avanti --solo'
      in stato_gp2
      and della_copia == (None, None) and del_rotto == (None, None)
      and visto_g == [(IN_GP.resolve(), OUT_GP.resolve())],
      f"{tenuto_gp}\n{stato_gp}\n{stato_gp2}\n{della_copia} {del_rotto} {visto_g}")
giro(lavoro_gp, {"lanci": []})
_, stato_gp3 = chiama(go.stato, lavoro_gp)
esito("un lancio della coda con la porta e la consegna dei luoghi toglie cio' che il lancio di prima aveva tenuto: il "
      "rilancio che stato stampa non le porta piu'",
      not f_gp.exists() and "--ingresso" not in stato_gp3 and "--uscita" not in stato_gp3
      and 'avanti --solo "<cartella>"' in stato_gp3, stato_gp3)

# ---- una pagina del controllo scritta da una coda di prima: il documento aspetta la persona, e il controllo che la coda
# chiede e' quello in chat, dallo stesso file del controllo; la fine e' go.py controllato
lavoro = lavoro_nuovo("pagina-di-prima")
pdf_sciolto(lavoro, "vecchia.pdf")
giro(lavoro, {"lanci": []})
doc_v = lavoro / "vecchia"
scrivi_letture(lavoro / "_controllo" / "giudici-vecchia-1")
giro(lavoro, {"lanci": []}, attesa=nessuna_attesa)
dati_v = json.loads((doc_v / "_raw" / "go.json").read_text(encoding="utf-8"))
dati_v["passi"]["pagina"] = {"file": str(lavoro / "_controllo" / "pagine" / "controllo-vecchia-1.html"), "voci": 4,
                             "riga": "vecchia: 4 voci da guardare", "pubblicata": "https://esempio.invalid/vecchia"}
(doc_v / "_raw" / "go.json").write_text(json.dumps(dati_v), encoding="utf-8")
S = {"lanci": []}
out_v = giro(lavoro, S)
_, stato_v = chiama(go.stato, lavoro)
S_v = {"lanci": [], "punti_dopo": 1}
notte.esegui = programmi(S_v)
rc_v, out_v2 = chiama(go.controllato, lavoro, "vecchia", None, "Una Persona")
esito("un documento con la pagina di una coda di prima aspetta la persona: la coda non lo tocca e chiede il controllo "
      "in chat, stato lo dice, e controllato ne porta le risposte nel registro",
      [x.split()[0] for x in S["lanci"]] == ["mattino.py"] and "SERVE controllo - vecchia" in out_v
      and "«vecchia: 4 voci da guardare»" in out_v and "SERVE pagina" not in out_v
      and "vecchia: aspetta la persona: il controllo in chat, 4 voci" in stato_v and "esempio.invalid" not in stato_v
      and rc_v == 0 and posto(S_v["lanci"], "controllo.py leggi") == 0, out_v + stato_v + out_v2)


# ---- i modelli: finche' non sono scelti e non hanno risposto non parte niente
lavoro_m = lavoro_nuovo("modelli")
pdf_sciolto(lavoro_m, "art.pdf")
tenuta = modelli.FILE.read_bytes()
modelli.FILE.unlink()
S = {"lanci": []}
out_1 = giro(lavoro_m, S, rinomina=True)
modelli.scegli(["claude-sonnet-5-6", "high"], None)
out_2 = giro(lavoro_m, S, rinomina=True)
prova_m = modelli.leggi()["prova"]
fermo_prima = (list(S["lanci"]), (lavoro_m / "art.pdf").is_file())
for n in ("giudice", *rilettura.LETTORI):
    modelli._file_della_prova(prova_m, n, "txt").write_text(f"=== MODELLO {modelli.nel_mandato(n)}\n", encoding="utf-8")
out_3 = giro(lavoro_m, S)
modelli.FILE.unlink()
fermo_m = giro(lavoro_m, {"lanci": []}, rinomina=True, confermati=True, riprova=True)
modelli.FILE.write_bytes(tenuta)
modelli.scrivi_mandati(modelli.leggi())
pdf_sciolto(lavoro_m, "nuovo.pdf")
nomi_m = giro(lavoro_m, {"lanci": []}, rinomina=True, riprova=True)
usate_m = giro(lavoro_m, {"lanci": []}, rinomina=True, confermati=True, riprova=True)
esito("un lancio che si ferma prima di aver usato --nomi-confermati e --riprova le lascia al rilancio che stampa, per i modelli e per i nomi; usate, il rilancio non le "
      "ripete", fermo_m.rstrip().endswith(" avanti --rinomina --nomi-confermati --riprova") and "SERVE modelli - " in fermo_m
      and " avanti --rinomina --nomi-confermati --riprova\n" in nomi_m and "SERVE nomi - " in nomi_m
      and usate_m.rstrip().endswith(" avanti --rinomina") and "SERVE giudici - nuovo" in usate_m, fermo_m + nomi_m + usate_m)
# un documento chiuso che la persona ha corretto dopo non ha niente da far leggere
lavoro_c = lavoro_nuovo("chiuso-senza-modelli")
art_c = lavoro_c / "art"
(art_c / "_raw" / "mineru-ocr").mkdir(parents=True)
(art_c / "art.pdf").write_bytes(b"%PDF-1.4\n")
(art_c / "testo.md").write_text("il testo di prima\n", encoding="utf-8")
for nome_ in ("mappa.json", "mineru-ocr/middle_json.json"):
    (art_c / "_raw" / nome_).write_text("{}", encoding="utf-8")
giro(lavoro_c, {"lanci": [], "verificato": True, "punti": 0}, solo="art")
(art_c / "testo.md").write_text("il testo corretto dopo\n", encoding="utf-8")
scelti_c = modelli.FILE.read_bytes()
modelli.FILE.unlink()
senza_modelli = []
for _ in range(2):
    S_c = {"lanci": [], "verificato": True, "punti": 0}
    senza_modelli.append((giro(lavoro_c, S_c), S_c["lanci"]))
modelli.FILE.write_bytes(scelti_c)
modelli.scrivi_mandati(modelli.leggi())
esito("un documento chiuso che la persona corregge dopo rifa' il certificato e la consegna anche se i modelli non sono scelti, una volta sola; e i modelli si chiedono lo stesso",
      [x for _, x in senza_modelli] == [["verifica.py art.pdf", "certificato.py art.pdf"], []] and all("SERVE modelli - " in x and x.rstrip().splitlines()[-1].startswith("POI - ") for x, _ in senza_modelli)
      and (go.USCITA / "art" / "art.md").read_text(encoding="utf-8") == "il testo corretto dopo\n", senza_modelli)
esito("finche' i modelli non sono scelti, e non hanno risposto, non parte niente, e il rilancio porta le opzioni di chi ha lanciato; quando "
      "rispondono il lavoro parte nello stesso lancio, e una riga in testa dice quali sono",
      "SERVE modelli - " in out_1 and "GO - modelli" not in out_1 and "SERVE prova - " in out_2 and all(x.rstrip().endswith("avanti --rinomina") for x in (out_1, out_2))
      and f'"{sys.executable}" -I -B "{QUI / "go.py"}" modelli --giudici ' in out_1 and "SERVE nomi" not in out_1 + out_2
      and fermo_prima == ([], True) and "SERVE giudici - art" in out_3 and S["lanci"][0].startswith("pdf2md.py")
      and out_3.splitlines()[2].startswith("GO - modelli: giudici e primo lettore claude-sonnet-5-6 (effort high), secondo lettore claude-opus-5-6 (effort medium); si cambiano con: "),
      out_1 + out_2 + out_3 + str(S["lanci"]))


# ---- la cartella dei documenti che non c'e': quella predefinita nasce al primo go.py avanti, una dichiarata no
class _Uscita(io.StringIO):
    def reconfigure(self, **_):
        pass


def lancia_main(argomenti, lavoro_dei_luoghi, origine):
    """go.main con i luoghi che la prova vuole: la cartella dei documenti, e chi la dichiara."""
    vecchi = go.LAVORO, go.ORIGINE, sys.argv, sys.stdout
    go.LAVORO, go.ORIGINE, sys.argv = lavoro_dei_luoghi, {"lavoro": origine}, ["go.py", *argomenti]
    sys.stdout = _Uscita()
    try:
        rc = go.main()
        return rc, sys.stdout.getvalue()
    finally:
        go.LAVORO, go.ORIGINE, sys.argv, sys.stdout = vecchi


notte.esegui = programmi({"lanci": []})
go.time = orologio(nessuna_attesa)
RADICE_N = T / "radice-nuova"
RADICE_N.mkdir()
DATA_N = RADICE_N / "data"
rc_st, out_st = lancia_main(["stato"], DATA_N, "predefinito")
dopo_stato = DATA_N.exists()
rc_av, out_av = lancia_main(["--ingresso", str(T / "porta-nuova"), "--uscita", str(T / "consegna-nuova"), "avanti"],
                            DATA_N, "predefinito")
esito("la cartella dei documenti predefinita, che non c'e', non ferma il primo lavoro: stato dice la coda vuota senza "
      "crearla, e il primo go.py avanti la crea e lavora",
      rc_st == 0 and "non c'e' ancora: nasce con il primo go.py avanti" in out_st and not dopo_stato
      and rc_av == 0 and DATA_N.is_dir() and "nasce ora, accanto ai programmi" in out_av and "FINITO PER ORA" in out_av,
      out_st + out_av)
esito("go.py riguarda arriva al suo comando, e un documento che la coda non ha si rifiuta", lancia_main(["riguarda", "non-c-e", "--nome", "01-uno"], DATA_N, "predefinito")
      == (1, "GO - non-c-e non e' un documento della coda\n"))
DICHIARATA = T / "radice-nuova" / "dichiarata"
rc_d1, out_d1 = lancia_main(["avanti"], DICHIARATA, "variabile VERBATIMD_LAVORO")
rc_d2, out_d2 = lancia_main(["--lavoro", str(T / "radice-nuova" / "scritta-male"), "avanti"], DATA_N, "predefinito")
esito("una cartella dei documenti dichiarata, o data con --lavoro, che non c'e' ferma il lancio senza crearla, e dice chi "
      "la dichiara",
      rc_d1 == 1 and not DICHIARATA.exists() and "e' dichiarata da variabile VERBATIMD_LAVORO" in out_d1
      and rc_d2 == 1 and not (T / "radice-nuova" / "scritta-male").exists() and "e' dichiarata da --lavoro" in out_d2,
      out_d1 + out_d2)
rc_mm, out_mm = lancia_main(["modelli"], T / "non-c-e-mai", "predefinito")
rc_mn, out_mn = lancia_main(["modelli", "--secondo", "claude-haiku-5-5", "medium"], T / "non-c-e-mai", "predefinito")
esito("go.py modelli non guarda i documenti: dice i modelli scelti, e rifiuta quello che sta sotto il minimo",
      rc_mm == 0 and out_mm.startswith("MODELLI - giudici e primo lettore claude-sonnet-5-6") and rc_mn == 1 and "sotto il minimo" in out_mn, out_mm + out_mn)
rc_nn, out_nn = lancia_main(["avanti", "--nome", "01-uno"], DATA_N, "predefinito")
esito("--nome senza --solo si rifiuta: la sezione e' di un documento, che --solo nomina",
      rc_nn == 1 and "--nome va con --solo" in out_nn, out_nn)

if "--senza-sentinella" not in sys.argv[1:]:
    import shutil
    import subprocess
    SENTINELLA = T / "sentinella"
    COPIA = T / "copia-con-luoghi" / "src"
    shutil.copytree(QUI, COPIA, ignore=shutil.ignore_patterns("__pycache__", "luoghi.json", "modelli.json"))
    voci = {"radice": SENTINELLA / "radice", "lavoro": SENTINELLA / "lavoro", "ingresso": SENTINELLA / "ingresso",
            "uscita": SENTINELLA / "uscita", "copie": SENTINELLA / "copie",
            "chiave_elsevier": SENTINELLA / "chiavi" / "elsevier.txt",
            "mineru_kit": SENTINELLA / "kit" / "mineru-kit", "mineru_home": SENTINELLA / "mineru-home"}
    for v in ("radice", "lavoro", "ingresso", "uscita", "copie", "mineru_home"):
        voci[v].mkdir(parents=True)
    (voci["ingresso"] / "vero.pdf").write_bytes(("%PDF-1.4" + chr(10) + "vero").encode("ascii"))
    (voci["uscita"] / "vero").mkdir()
    (voci["uscita"] / "vero" / "vero.md").write_text("il testo gia' consegnato" + chr(10), encoding="utf-8")
    (COPIA / "luoghi.json").write_text(json.dumps({k: str(v) for k, v in voci.items()}), encoding="utf-8")

    def sentinelle():
        return {str(p.relative_to(SENTINELLA)): p.read_bytes() if p.is_file() else None
                for p in sorted(SENTINELLA.rglob("*"))}

    prima_s = sentinelle()
    ambiente = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    r_s = subprocess.run([sys.executable, "-I", "-B", str(COPIA / "prova_go.py"), "--senza-sentinella"],
                         cwd=str(T), env=ambiente, capture_output=True, timeout=600)
    dopo_s = sentinelle()
    diversi = sorted(k for k in set(prima_s) | set(dopo_s) if prima_s.get(k, "assente") != dopo_s.get(k, "assente"))
    esito("con un luoghi.json accanto ai programmi la prova lavora solo nelle sue cartelle: nella porta e nella "
          "consegna dichiarate niente entra e niente si riscrive, e le prove passano",
          not diversi and r_s.returncode == 0,
          f"cambiati nelle sentinelle: {diversi}; uscita {r_s.returncode}" + chr(10)
          + r_s.stdout.decode("utf-8", "replace")[-1500:] + r_s.stderr.decode("utf-8", "replace")[-1500:])

print(f"PROVE DI GO: {sum(ESITI)} su {len(ESITI)} passate", flush=True)
TEMP.cleanup()
sys.exit(0 if all(ESITI) else 1)

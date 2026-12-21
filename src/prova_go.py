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
applica, aggiorna il testo e scrive la pagina, senza chiedere i giudici due volte; che una prova unanime
e sbagliata non fa applicare niente; che mentre un documento aspetta i giudici la lettura passa al
documento dopo; che un documento che non e' in coda non si tocca, e che --solo ne prende uno gia'
verificato e lo lascia com'e'; che un errore ferma un documento solo, e --riprova lo ritenta; che con
--rinomina niente parte prima della conferma dei nomi, e un PDF arrivato dopo l'elenco aspetta il suo
turno; che letture a meta' non valgono finche' il giudice non scrive la riga della fine, nemmeno ferme da
un pezzo; che le letture che non arrivano si richiedono, e dopo non bloccano; pubblicata, risposte e stato,
che dice anche i documenti fuori dalla coda; che una copia del lavoro non usa i percorsi dell'originale; che due lanci insieme non lavorano la
stessa cartella; che dalla porta entra una copia e l'originale resta, che lo stesso PDF non entra due
volte, che una porta dentro i documenti non da' niente e che un PDF in una sottocartella si dice; che a
pagina pronta il documento e' consegnato, una volta sola per giro anche se e' un libro, marcato NON
VERIFICATO finche' non lo e', e che una consegna che non si scrive si dice. E le tre funzioni di nomi.py che danno il nome dal solo PDF.
E che con un luoghi.json accanto ai programmi la prova lavora solo nelle sue cartelle temporanee.

Che cosa non prova: i programmi veri che go.py lancia, che hanno le loro prove, e il giro con i
sub-agent e la pubblicazione, che vogliono una sessione di Claude Code.

Uso:  python -I prova_go.py        esce con 1 se una prova non passa
      (--senza-sentinella lo passa la prova alla copia di se' che lancia accanto a un luoghi.json)
"""
import contextlib
import csv
import datetime
import io
import json
import os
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

    def __len__(self):
        return 1

    def __getitem__(self, i):
        return _Pagina(TESTI.get(self.nome, ""))


finto_pdfium = types.ModuleType("pypdfium2")
finto_pdfium.PdfDocument = _Pdf
sys.modules["pypdfium2"] = finto_pdfium
sys.path.insert(0, str(QUI))
import go  # noqa: E402
import nomi  # noqa: E402
import notte  # noqa: E402

OGGI = datetime.date.today().isoformat()
CROSSREF = {"author": [{"given": "Anna", "family": "Rossi"}], "issued": {"date-parts": [[2020]]},
            "title": ["Measurement of turbulence in heated channels"], "container-title": ["Rivista"]}
nomi.crossref = lambda doi: CROSSREF if doi == "10.1000/buono" else None


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + str(dettaglio).replace("\n", "\n      "))


def programmi(S):
    """Al posto dei programmi che go.py lancia: scrive cio' che scriverebbero, e segna il lancio in S["lanci"]."""
    def esegui(script, *a, registro):
        a = list(a)
        S["lanci"].append(" ".join([script] + [Path(x).name if os.sep in x else x for x in a]))
        if script in S.get("cade", ()) and S.get("cade_per", "") in " ".join(a):
            return False, f"{script}: si rompe apposta\n"
        nome = a[a.index("--nome") + 1] if "--nome" in a else None
        suf = f"-{nome}" if nome else ""
        if script == "pdf2md.py":
            pdf = Path(a[0])
            (pdf.parent / "_raw").mkdir(exist_ok=True)
            (pdf.parent / (f"{nome}.md" if nome else "testo.md")).write_text("il testo\n", encoding="utf-8")
            (pdf.parent / "_raw" / f"mappa{suf}.json").write_text("{}", encoding="utf-8")
        elif script == "lettura_c.py":
            d = Path(a[0]).parent / "_raw" / f"mineru-ocr{suf}"
            d.mkdir(parents=True, exist_ok=True)
            (d / "middle_json.json").write_text("{}", encoding="utf-8")
        elif script == "verifica.py":
            pdf = Path(a[0])
            punti = S.get("punti_dopo", 2) if "--aggiorna" in a else S.get("punti", 3)
            riga = "verificato il 2000-01-01 da una persona" if S.get("verificato") else "in corso"
            campione = S.get("campione", {})
            f_c = pdf.parent / "_raw" / f"campione{suf}.csv"
            if S.get("dal_campione") and f_c.is_file():
                # la verifica conta il campione com'e' sul disco: verificato senza punti aperti e senza errori
                with open(f_c, encoding="utf-8-sig", newline="") as h:
                    righe_c = list(csv.DictReader(h, delimiter=";"))
                err = [r["id"] for r in righe_c if r["esito"].strip().lower() not in ("ok", "si")]
                campione = {"estratti": len(righe_c), "rivisti": len(righe_c), "errori": len(err), "errori_id": err}
                riga = "verificato il 2000-01-01 da una persona" if not err and not punti else "in corso"
            (pdf.parent / "_raw" / f"stato-verifica{suf}.json").write_text(json.dumps(
                {"riga": riga, "punti_aperti": punti, "simboli_da_confermare": 1, "campione": campione}), encoding="utf-8")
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
        elif script == "controllo.py" and a[0] == "pagina":
            f = Path(a[1]).parent / "_raw" / f"pagina-controllo{suf}.html"
            f.write_text("<title>pagina</title>", encoding="utf-8")
            return True, f"{f}\nvoci: {S.get('voci', 5)}\ndimensione: 0.01 MB\n"
        elif script == "controllo.py" and a[0] == "rispondi-pagina":
            return True, ("CONTROLLO - registrate: 2 (p:P1, p:P2)\nCONTROLLO - rifiutate: 1\n  p:P9: non c'e'\n"
                          "CONTROLLO - restano 0 voci senza risposta\nCONTROLLO - note della persona: 1\n  p:P1: guarda\n")
        elif script == "formule.py" and a[0] == "raccogli":
            return True, f"FORMULE - nuove richieste: {S.get('formule', 0)}\n"
        elif script == "formule.py" and a[0] == "prepara":
            if S.get("formule"):
                c = Path(a[1])
                c.mkdir(parents=True)
                (c / "richieste.md").write_text("riscrivi\n", encoding="utf-8")
                (c / "elenco.json").write_text(json.dumps({"voci": [{"codice": "F0001", "chiave": "k"}]}), encoding="utf-8")
            return True, f"FORMULE - richieste: {S.get('formule', 0)}\n"
        elif script == "formule.py" and a[0] == "applica":
            return True, "  punto P9: resta alla persona (non si chiude)\nFORMULE - proposte: 1, respinte: 1\n"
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
      "applica, porta le correzioni nel testo e scrive la pagina, in quest'ordine",
      "SERVE giudici" not in out and "ATTESA" not in out
      and [posto(S["lanci"], x) for x in ("giudici.py decidi", "giudici.py applica", "verifica.py www.x-2FAMR-1.pdf --aggiorna",
                                          "controllo.py prepara", "controllo.py pagina")] == [0, 1, 2, 3, 4]
      and len(copie) == 1 and (copie[0] / "testo.md").is_file() and p["applica"]["applicato"] is True,
      out + str(S["lanci"]))
pagina = lavoro / "_controllo" / "pagine" / "controllo-www.x-2FAMR-1-1.html"
esito("la pagina sta in un file con un nome suo, la richiesta di pubblicarla porta la riga per la persona, e a coda "
      "ferma c'e' il riepilogo con le cartelle dei giudici",
      pagina.is_file() and out.count("SERVE pagina") == 1 and str(pagina) in out
      and "2 punti aperti, 1 simboli da confermare; 5 voci da guardare" in out and "FINITO PER ORA" in out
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
esito("un altro lancio non rifa' niente del documento, e richiede la pagina finche' non e' registrata come pubblicata",
      [x.split()[0] for x in S["lanci"]] == ["mattino.py"] and out.count("SERVE pagina") == 1, out + str(S["lanci"]))
rc, detto = chiama(go.pubblicata, lavoro, doc.name, None, "https://esempio.invalid/pagina")
out = giro(lavoro, {"lanci": []})
rc_s, stato = chiama(go.stato, lavoro)
esito("pubblicata registra l'indirizzo, la richiesta non torna, e stato dice dove aspetta la persona",
      rc == 0 and "SERVE pagina" not in out and passi(lavoro, doc.name)["pagina"]["pubblicata"].endswith("/pagina")
      and passi(lavoro, doc.name)["pagina"]["voci"] == 5
      and "www.x-2FAMR-1: aspetta la persona: https://esempio.invalid/pagina" in stato, detto + out + stato)
# una correzione libera confermata mentre la pagina aspetta la persona: avanti non la porta dentro, e stato la nomina
libere = doc / "_raw" / "correzioni-libere.json"
libere.write_text(json.dumps({"correzioni": [{"id": "libera-p", "prima": "x", "dopo": "y", "pagine": [1]}]}),
                  encoding="utf-8")
S = {"lanci": []}
out = giro(lavoro, S)
rc_s, stato = chiama(go.stato, lavoro)
libere.unlink()
esito("con la pagina che aspetta la persona una correzione libera confermata non riapre il documento, e stato la "
      "nomina: entra con le risposte a quella pagina",
      not any("--aggiorna" in x for x in S["lanci"])
      and "www.x-2FAMR-1: aspetta la persona: https://esempio.invalid/pagina; 1 correzioni libere confermate e non "
          "ancora nel testo: entrano con le risposte a questa pagina" in stato, out + stato + str(S["lanci"]))

# ---- le risposte della persona
risposte = T / "risposte.json"
risposte.write_text("[]", encoding="utf-8")
S = {"lanci": [], "punti_dopo": 1, "voci": 2}
notte.esegui = programmi(S)
(doc / "testo.md").write_text("# Dopo le risposte della persona" + chr(10), encoding="utf-8")
rc, out = chiama(go.risposte, lavoro, doc.name, None, risposte, "Una Persona")
esito("le risposte entrano nell'ordine - registrare, leggere, correggere il testo - e se resta qualcosa c'e' una pagina "
      "nuova, con un altro nome; di cio' che il programma dice passano i conti, le rifiutate e le note",
      rc == 0 and [posto(S["lanci"], x) for x in ("controllo.py rispondi-pagina", "controllo.py leggi", "--aggiorna",
                                                  "formule.py raccogli", "formule.py prepara",
                                                  "controllo.py pagina")] == [0, 1, 2, 3, 4, 6]
      and "--chi Una Persona" in S["lanci"][0] and "CONTROLLO - registrate: 2\n" in out and "p:P9: non c'e'" in out
      and "p:P1: guarda" in out and "controllo-www.x-2FAMR-1-2.html" in out and "SERVE pagina" in out
      and "pubblicata" not in passi(lavoro, doc.name)["pagina"], out + str(S["lanci"]))
esito("dopo le risposte il riepilogo si rifa', e la pagina nuova dice dove vanno le sue risposte: un file con il nome "
      "della pagina, diverso per ogni pagina",
      S["lanci"][-1].startswith("mattino.py")
      and str(lavoro / "_controllo" / "risposte" / "controllo-www.x-2FAMR-1-2.json") in out, out + str(S["lanci"]))
esito("dopo un giro di risposte la consegna si riscrive, con il testo che la persona ha corretto; con i punti "
      "aperti la riga che la annuncia dice NON VERIFICATO prima dei conti, e non «consegnato» e basta",
      (fuori_doc / f"{doc.name}.md").read_text(encoding="utf-8").strip() == "# Dopo le risposte della persona"
      and "consegnato NON VERIFICATO in" in out and "consegnato in" not in out
      and (fuori_doc / "NON-VERIFICATO.md").is_file(),
      out + (fuori_doc / f"{doc.name}.md").read_text(encoding="utf-8"))

con_note = T / "controllo-con-note-1.json"
con_note.write_text(json.dumps([
    {"codice": "p:P1", "esito": "sbagliato", "testo": "il testo giusto", "nota": "il ritaglio mostra un'altra frase"},
    {"codice": "c:C1", "esito": "corretto", "testo": "", "nota": "prima riga\nseconda riga"},
    {"codice": "c:C2", "esito": "corretto", "testo": "", "nota": ""}]), encoding="utf-8")
S = {"lanci": [], "punti_dopo": 1}
notte.esegui = programmi(S)
rc, out = chiama(go.risposte, lavoro, doc.name, None, con_note, "Una Persona")
chiama(go.risposte, lavoro, doc.name, None, con_note, "Una Persona")
file_note = lavoro / "_controllo" / "note-della-persona.md"
note = file_note.read_text(encoding="utf-8") if file_note.is_file() else ""
esito("le note della persona restano in un file della cartella del controllo, con la voce, la risposta e il file delle "
      "risposte da cui vengono, una volta sola per file; le risposte senza nota non vi entrano",
      f"le note della persona restano scritte in: {file_note}" in out
      and note.count("## www.x-2FAMR-1 — controllo-con-note-1.json") == 1
      and "- `p:P1` (sbagliato: «il testo giusto») — il ritaglio mostra un'altra frase" in note
      and "- `c:C1` (corretto) — prima riga\n  seconda riga" in note and "c:C2" not in note, out + note)
S = {"lanci": [], "punti_dopo": 1}
notte.esegui = programmi(S)
rc_p, out_p = chiama(go.risposte, lavoro, str(doc), None, risposte, "Una Persona")
rc_f, out_f = chiama(go.risposte, lavoro, str(T / "altrove" / doc.name), None, risposte, "Una Persona")
esito("la cartella si puo' dare con il suo percorso intero nella cartella dei documenti, non con uno di fuori",
      rc_p == 0 and any(x.startswith("controllo.py rispondi-pagina") for x in S["lanci"])
      and rc_f == 1 and "non e' un documento della coda" in out_f, out_p + out_f)
S = {"lanci": [], "punti_dopo": 0, "campione": {"estratti": 30, "rivisti": 30, "errori": 3, "corretti": 1}}
notte.esegui = programmi(S)
rc_c, out_c = chiama(go.risposte, lavoro, doc.name, None, risposte, "Una Persona")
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
rc_l, out_l = chiama(go.risposte, lavoro, doc.name, None, risposte, "Una Persona")
esiste_dopo_risposte = esito_libere.is_file()
esito_libere.write_text("{non si legge", encoding="utf-8")
rc_r, out_r = chiama(go.risposte, lavoro, doc.name, None, risposte, "Una Persona")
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
rc, out = chiama(go.risposte, lavoro, doc.name, None, risposte, "Una Persona")
rc_s, stato = chiama(go.stato, lavoro)
esito("quando la verifica dice «verificato» si scrive il certificato, nessuna pagina nuova, e stato lo dice",
      rc == 0 and any(x.startswith("certificato.py") for x in S["lanci"])
      and not any("controllo.py pagina" in x for x in S["lanci"]) and "verificato; il certificato" in out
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
esito("una correzione libera confermata a documento chiuso che pdf2md non applica riapre il documento: la pagina si "
      "rifa', la consegna dice NON VERIFICATO e la correzione torna alla persona come AVVISO",
      posto(S["lanci"], "--aggiorna") >= 0 and "SERVE pagina" in out and "consegnato NON VERIFICATO in" in out
      and "la correzione libera libera-w non e' entrata nel testo" in out
      and not passi(lavoro, doc.name)["pagina"].get("chiuso"), out + str(S["lanci"]))

esito("l'AVVISO di una correzione libera non applicata dice la via: ritirarla con controllo.py correggi e la conferma "
      "della persona, e registrarne una nuova con piu' contesto",
      "finche' resta, il documento non e' verificato. La via: ritirarla, con controllo.py correggi --codice libera-w "
      "--esito ritira e la conferma della persona, e registrarne una nuova con piu' contesto" in out, out)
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
esito("una correzione libera confermata mentre il documento aspetta i giudici entra nel testo prima della pagina "
      "del controllo, anche se i verdetti non si applicano, e stato lo dice mentre aspetta",
      "lc: aspetta i giudici" in stato_l and "1 correzioni libere confermate e non ancora nel testo: entrano quando "
      "la coda porta il documento alla pagina del controllo" in stato_l
      and not any("giudici.py applica" in x for x in lanci_l)
      and 0 <= posto(lanci_l, "--aggiorna") < posto(lanci_l, "controllo.py pagina"), stato_l + out_l + str(lanci_l))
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
      and "cp: 1 voci del campione cambiate in «ok» (K1)" in stato_c and " avanti" in stato_c
      and 0 <= posto(lanci_c, "--aggiorna") < posto(lanci_c, "certificato.py")
      and passi(lavoro, "cp")["pagina"].get("chiuso") is True
      and "consegnato in" in out_c and "NON VERIFICATO" not in out_c and "cp: verificato" in stato_c2,
      out_e + str(lanci_e) + stato_c + out_c + str(lanci_c) + stato_c2)
esito("stato dice le voci del campione registrate come errore con il comando intero dell'anteprima che ne cambia la "
      "risposta in «ok», con il Python che gira e il percorso di controllo.py",
      f'voci del campione registrate come errore: K1. Se la persona dice che una e\' giusta, l\'anteprima che la cambia '
      f'in «ok»: "{sys.executable}" -I -B "{QUI / "controllo.py"}" correggi "{doc_c / "cp.pdf"}" --chi "<nome della '
      f'persona>" --codice c:<id> --esito corretto --testo "<la ragione della persona>"' in stato_e
      and "registrate come errore" not in stato_c2, stato_e + stato_c2)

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
      and "SERVE pagina" in out, out + str(S["lanci"]))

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
S = {"lanci": [], "verificato": True, "punti": 0}
out = giro(lavoro, S, solo="rossi-2011-vecchio")
esito("--solo prende in coda un documento gia' verificato: la verifica gira, i giudici e la pagina no, all'editore "
      "non parte niente anche se il DOI c'e', il .md resta com'era, e si arriva al riepilogo",
      [x.split()[0] for x in S["lanci"]] == ["verifica.py", "mattino.py"]
      and (vecchio / "testo.md").read_text(encoding="utf-8") == "il testo verificato\n"
      and "verificato: niente da chiedere alla persona" in out and "FINITO PER ORA" in out and "SERVE" not in out,
      out + str(S["lanci"]))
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
      "ERRORE - alfa: lettura: pdf2md.py: si rompe apposta" in out and "SERVE giudici - beta" in out
      and fermo_scritto and not any("alfa" in x for x in S2["lanci"])
      and any(x.startswith("pdf2md.py alfa") for x in S3["lanci"]) and "errore" not in passi(lavoro, "alfa"),
      out + out2 + out3 + str(S2["lanci"]) + str(S3["lanci"]))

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
# un giudice lento resta fermo minuti fra una scrittura e l'altra: un file fermo da molto piu' della quiete
# delle formule non e' ancora finito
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
      and "le letture dei giudici non sono complete: niente applicato" in s3 and "SERVE pagina" in s3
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
      "il nome della sezione, mai l'editore; una pagina pronta si dice subito, prima di leggere la sezione dopo, e "
      "ogni sezione ha i suoi passi, la sua pagina e il suo comando per registrarla",
      l1[:2] == ["pdf2md.py rossi-2017-manuale.pdf --pagine 1-9 --nome 01-uno",
                 "lettura_c.py rossi-2017-manuale.pdf --nome 01-uno"]
      and "verifica.py rossi-2017-manuale.pdf --nome 01-uno" in l1
      and any(x.startswith("giudici.py prepara giudici-rossi-2017-manuale-01-uno-1 rossi-2017-manuale.pdf::01-uno")
              for x in l1)
      and not any(x.startswith("editore.py") or "02-due" in x for x in l1 + [])
      and "SERVE giudici - rossi-2017-manuale / 01-uno" in out1
      and any(x.startswith("controllo.py pagina rossi-2017-manuale.pdf --nome 01-uno") for x in l2)
      and not any("02-due" in x for x in l2)
      and S["lanci"][0] == "pdf2md.py rossi-2017-manuale.pdf --pagine 10-20 --nome 02-due"
      and not any(x.startswith("editore.py") for x in l2 + S["lanci"])
      and "pagina" in p1 and (lavoro / "_controllo" / "pagine" / "controllo-rossi-2017-manuale-01-uno-1.html").is_file()
      and 'pubblicata "rossi-2017-manuale" --nome 01-uno <indirizzo>' in out2
      and "SERVE giudici - rossi-2017-manuale / 02-due" in out3 and out3.count("SERVE pagina") == 1,
      out1 + out2 + out3 + str(l1) + str(l2) + str(S["lanci"]))
rc, detto = chiama(go.pubblicata, lavoro, "rossi-2017-manuale", "01-uno", "https://esempio.invalid/sezione")
rc0, detto0 = chiama(go.pubblicata, lavoro, "rossi-2017-manuale", "09-manca", "https://esempio.invalid/altra")
esito("l'indirizzo della pagina di una sezione si registra con il suo nome, e una sezione che non c'e' si rifiuta",
      rc == 0 and rc0 == 1 and json.loads((libro / "_raw" / "go-01-uno.json").read_text(encoding="utf-8"))
      ["passi"]["pagina"].get("pubblicata", "").endswith("/sezione"), detto + detto0)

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

# ---- la consegna: una volta per giro, e quando non si scrive
class UnitaFinta:
    """Quel poco di un'Unita che la consegna guarda: la cartella del documento e l'etichetta."""

    def __init__(self, cart, etichetta):
        self.cart, self.etichetta = cart, etichetta


libro = T / "consegna-libro" / "lavoro" / "un-libro"
libro.mkdir(parents=True)
(libro / "un-libro.pdf").write_bytes(b"%PDF-1.4")
(libro / "01-uno.md").write_text("# Uno" + chr(10), encoding="utf-8")
(libro / "02-due.md").write_text("# Due" + chr(10), encoding="utf-8")
OUT_LIBRO = T / "consegna-libro" / "_OUT"
g_libro = go.Giro(libro.parent, None, uscita=OUT_LIBRO)
vera = go.consegna.consegna
conta = {"quante": 0}


def consegna_contata(cartella, uscita=None):
    conta["quante"] += 1
    return vera(cartella, uscita)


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
go.consegna.consegna = lambda cartella, uscita=None: (_ for _ in ()).throw(ValueError("il disco dice no"))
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

# ---- le formule: dopo le risposte, cio' che la persona ha scritto dentro una formula va all'agent, e torna come proposta
lavoro_f = lavoro_nuovo("formule")
pdf_sciolto(lavoro_f, "art.pdf")
giro(lavoro_f, {"lanci": []})
giudici_f = lavoro_f / "_controllo" / "giudici-art-1"
scrivi_letture(giudici_f)
giro(lavoro_f, {"lanci": []})
risposte_f = T / "risposte-formule.json"
risposte_f.write_text("[]", encoding="utf-8")
S = {"lanci": [], "punti_dopo": 1, "voci": 2, "formule": 1}
notte.esegui = programmi(S)
rc, out = chiama(go.risposte, lavoro_f, "art", None, risposte_f, "Una Persona")
consegna_f = lavoro_f / "_controllo" / "formule-art-1"
pf = passi(lavoro_f, "art")
esito("dopo le risposte, con una formula da riscrivere la pagina nuova non nasce: go.py chiede l'agent delle formule "
      "con il file della consegna, e dice come rilanciare la coda sul solo documento",
      rc == 0 and "SERVE formule - art" in out and str(consegna_f / "richieste.md") in out
      and "POI - " in out and 'avanti --solo "art"' in out and "SERVE pagina" not in out
      and "pagina" not in pf and pf["formule"]["cartella"] == str(consegna_f) and "applicate" not in pf["formule"]
      and posto(S["lanci"], "verifica.py art.pdf --aggiorna") < posto(S["lanci"], "formule.py raccogli")
      < posto(S["lanci"], "formule.py prepara") and posto(S["lanci"], "controllo.py pagina") == -1, out + str(S["lanci"]))
out_a = giro(lavoro_f, {"lanci": []}, solo="art")
rc_s, stato_f = chiama(go.stato, lavoro_f)
esito("finche' l'agent non ha scritto, la coda aspetta e non scrive la pagina; lo stato lo dice",
      "ATTESA" in out_a and "pagina" not in passi(lavoro_f, "art")
      and "art: aspetta l'agent delle formule" in stato_f, out_a + stato_f)


def arriva_la_formula(_secondi):
    (consegna_f / "risposte.txt").write_text("=== F0001" + chr(10) + "x^{2}" + chr(10), encoding="utf-8")
    go.time = orologio(nessuna_attesa)


S = {"lanci": [], "voci": 2}
out_b = giro(lavoro_f, S, attesa=arriva_la_formula, solo="art")
pf = passi(lavoro_f, "art")
esito("quando la risposta dell'agent c'e', la coda copia, porta le formule fra le proposte e poi scrive la pagina; "
      "cio' che resta alla persona si dice",
      "ATTESA" not in out_b and pf["formule"].get("applicate") is True and pf.get("pagina", {}).get("voci") == 2
      and 0 <= posto(S["lanci"], "formule.py applica") < posto(S["lanci"], "controllo.py prepara")
      < posto(S["lanci"], "controllo.py pagina")
      and "proposte: 1, respinte: 1" in out_b and "formule: punto P9: resta alla persona" in out_b
      and "SERVE pagina" in out_b and bool(list((T / "copie").glob(f"{OGGI}-go-art*"))), out_b + str(S["lanci"]))

# l'agent che non risponde: due solleciti, e alla terza la pagina nasce lo stesso
lavoro_m = lavoro_nuovo("formule-mute")
pdf_sciolto(lavoro_m, "art.pdf")
giro(lavoro_m, {"lanci": []})
scrivi_letture(lavoro_m / "_controllo" / "giudici-art-1")
giro(lavoro_m, {"lanci": []})
notte.esegui = programmi({"lanci": [], "punti_dopo": 1, "voci": 2, "formule": 1})
chiama(go.risposte, lavoro_m, "art", None, risposte_f, "Una Persona")


def scaduto_m():
    S = {"lanci": [], "voci": 2}
    notte.esegui = programmi(S)
    go.time = orologio(nessuna_attesa)
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        go.avanti(lavoro_m, attesa=0, solo="art")
    return uscita.getvalue(), S["lanci"]


m1, _ = scaduto_m()
m2, _ = scaduto_m()
m3, l3m = scaduto_m()
esito("l'agent delle formule che non risponde si richiede due volte; alla terza la coda non resta ferma: le "
      "correzioni restano alla persona, e la pagina nasce",
      all("SERVE formule - art" in x and "SERVE pagina" not in x for x in (m1, m2))
      and "l'agent delle formule non ha risposto" in m3 and "SERVE pagina" in m3
      and posto(l3m, "formule.py applica") >= 0 and "pagina" in passi(lavoro_m, "art"), m1 + m2 + m3)

# senza formule da riscrivere le risposte portano subito alla pagina, come prima
lavoro_n = lavoro_nuovo("formule-nessuna")
pdf_sciolto(lavoro_n, "art.pdf")
giro(lavoro_n, {"lanci": []})
scrivi_letture(lavoro_n / "_controllo" / "giudici-art-1")
giro(lavoro_n, {"lanci": []})
S = {"lanci": [], "punti_dopo": 1, "voci": 2, "formule": 0}
notte.esegui = programmi(S)
rc, out = chiama(go.risposte, lavoro_n, "art", None, risposte_f, "Una Persona")
esito("senza formule da riscrivere le risposte portano subito alla pagina nuova, e nessun agent si chiede",
      rc == 0 and "SERVE formule" not in out and "SERVE pagina" in out and "formule" not in passi(lavoro_n, "art")
      and not (lavoro_n / "_controllo" / "formule-art-1").exists(), out)

# se le formule non si raccolgono, il documento non si ferma: va alla pagina, e si dice
lavoro_c = lavoro_nuovo("formule-cadute")
pdf_sciolto(lavoro_c, "art.pdf")
giro(lavoro_c, {"lanci": []})
scrivi_letture(lavoro_c / "_controllo" / "giudici-art-1")
giro(lavoro_c, {"lanci": []})
S = {"lanci": [], "punti_dopo": 1, "voci": 2, "formule": 1, "cade": ("formule.py",), "cade_per": "raccogli"}
notte.esegui = programmi(S)
rc, out = chiama(go.risposte, lavoro_c, "art", None, risposte_f, "Una Persona")
esito("se le formule non si raccolgono il documento non si ferma: va alla pagina nuova, e un AVVISO dice che le "
      "correzioni dentro le formule restano alla persona",
      rc == 0 and "AVVISO - `art`: le correzioni dentro le formule non si sono raccolte" in out and "SERVE pagina" in out
      and "SERVE formule" not in out and "ERRORE" not in out and posto(S["lanci"], "formule.py prepara") == -1, out)

# la risposta dell'agent a meta': si aspetta finche' il file si muove, e quando e' fermo da un pezzo vale com'e'
consegna_q = T / "formule-quiete"
consegna_q.mkdir()
(consegna_q / "elenco.json").write_text(json.dumps({"voci": [{"codice": "F0001", "chiave": "a"},
                                                             {"codice": "F0002", "chiave": "b"}]}), encoding="utf-8")
senza_file = go.formule_che_mancano(consegna_q)
(consegna_q / "risposte.txt").write_text("=== F0001" + chr(10) + "x" + chr(10), encoding="utf-8")
a_meta = go.formule_che_mancano(consegna_q)
vecchio = time.time() - go.QUIETE - 60
os.utime(consegna_q / "risposte.txt", (vecchio, vecchio))
ferma = go.formule_che_mancano(consegna_q)
(consegna_q / "risposte.txt").write_text("=== F0001" + chr(10) + "x" + chr(10) + "=== F0002" + chr(10) + "y" + chr(10),
                                         encoding="utf-8")
intera = go.formule_che_mancano(consegna_q)
esito("la risposta dell'agent manca finche' il file non c'e', o gli manca una voce e si sta ancora scrivendo; un file "
      "fermo da un pezzo vale com'e', e quello con tutte le voci subito",
      (senza_file, a_meta, ferma, intera) == (True, True, False, False), str((senza_file, a_meta, ferma, intera)))

# se la consegna per l'agent non si scrive, il documento non si ferma: va alla pagina, e si dice
lavoro_p = lavoro_nuovo("formule-senza-consegna")
pdf_sciolto(lavoro_p, "art.pdf")
giro(lavoro_p, {"lanci": []})
scrivi_letture(lavoro_p / "_controllo" / "giudici-art-1")
giro(lavoro_p, {"lanci": []})
S = {"lanci": [], "punti_dopo": 1, "voci": 2, "formule": 1, "cade": ("formule.py",), "cade_per": "prepara"}
notte.esegui = programmi(S)
rc, out = chiama(go.risposte, lavoro_p, "art", None, risposte_f, "Una Persona")
esito("se la consegna per l'agent delle formule non si scrive il documento non si ferma: va alla pagina nuova, e un "
      "AVVISO dice che le correzioni dentro le formule restano alla persona",
      rc == 0 and "AVVISO - `art`: la consegna per l'agent delle formule non si e' scritta" in out and "SERVE pagina" in out
      and "SERVE formule" not in out and "ERRORE" not in out and "formule" not in passi(lavoro_p, "art")
      and posto(S["lanci"], "formule.py raccogli") >= 0, out)

# un file delle risposte in un'altra forma: le voci rientrate o con i cancelletti si contano, e un file che non ne
# porta nessuna, fermo da un pezzo, non fa aspettare l'attesa intera
consegna_r = T / "formule-forme"
consegna_r.mkdir()
(consegna_r / "elenco.json").write_text(json.dumps({"voci": [{"codice": "F0001", "chiave": "a"},
                                                             {"codice": "F0002", "chiave": "b"}]}), encoding="utf-8")
(consegna_r / "risposte.txt").write_text("    === F0001" + chr(10) + "    x" + chr(10) + "## F0002" + chr(10) + "y" + chr(10),
                                         encoding="utf-8")
altre_forme = go.formule_che_mancano(consegna_r)
(consegna_r / "risposte.txt").write_text("Voce F0001: x" + chr(10), encoding="utf-8")
senza_voci_fresco = go.formule_che_mancano(consegna_r)
os.utime(consegna_r / "risposte.txt", (vecchio, vecchio))
senza_voci_fermo = go.formule_che_mancano(consegna_r)
esito("le voci rientrate o con i cancelletti contano come scritte; un file senza nessuna voce leggibile si aspetta "
      "finche' si muove, e fermo da un pezzo non fa aspettare l'attesa intera",
      (altre_forme, senza_voci_fresco, senza_voci_fermo) == (False, True, False),
      str((altre_forme, senza_voci_fresco, senza_voci_fermo)))

import formule  # noqa: E402
esito("go.py riconosce le voci delle risposte con l'espressione di formule.py, la stessa e non una copia",
      go.formule_py.VOCE is formule.VOCE, str(go.formule_py.VOCE.pattern))

# un luoghi.json accanto ai programmi, come lo scrive chi installa: la prova lancia una sua copia con accanto
# un file che dichiara tutti i luoghi in cartelle sentinella, con un PDF nella porta e un documento gia'
# consegnato, e nelle sentinelle niente deve cambiare. La copia lanciata non rifa' questa prova, che la
# rilancerebbe senza fine
# ---- i permessi della sessione di Claude Code, scritti per il Python di chi installa
# i percorsi del Python e dei programmi sono finti e senza spazi: la cartella temporanea della prova puo' portarne uno
PY_P = str(Path("/AI") / "mineru" / "python.exe")
VB_P = Path("/AI") / "VerbatiMD"
attese_p = [f"{s_}({PY_P} -I -B {x_}:*)" for s_ in ("PowerShell", "Bash")
            for n_ in ("go.py", "controllo.py", "candidati.py")
            for x_ in ("src/" + n_, str(VB_P / "src" / n_), f'"{VB_P / "src" / n_}"')]
esito("le regole dei permessi: per ogni strumento della shell e per go.py, controllo.py e candidati.py, il comando "
      "con il Python dato, senza virgolette, e -I -B, con il percorso del programma dalla cartella di VerbatiMD e "
      "con il percorso intero, con le virgolette e senza",
      go.regole_dei_permessi(PY_P, VB_P, VB_P / "src") == attese_p
      and go.regole_dei_permessi(PY_P, VB_P, Path("/altrove") / "src")
      == [f"{s_}({PY_P} -I -B {x_}:*)" for s_ in ("PowerShell", "Bash")
          for n_ in ("go.py", "controllo.py", "candidati.py")
          for x_ in (str(Path("/altrove") / "src" / n_), f'"{Path("/altrove") / "src" / n_}"')],
      str(go.regole_dei_permessi(PY_P, VB_P, VB_P / "src")))
cart_p = T / "permessi" / "VerbatiMD"
cart_p.mkdir(parents=True)
f_p = cart_p / ".claude" / "settings.local.json"
# le regole con il percorso intero: tutte meno quelle con il percorso dalla cartella. Si riconoscono da «-B src/», e
# non da «src/» soltanto, che dove la barra dei percorsi e' «/» sta anche nel percorso intero
intere_p = [r for r in attese_p if "-B src/" not in r]
rc_p1, out_p1 = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
scritte_p = json.loads(f_p.read_text(encoding="utf-8")) if f_p.is_file() else {}
rc_p2, out_p2 = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
esito("go.py permessi scrive le regole in .claude/settings.local.json della cartella di VerbatiMD e dice i comandi "
      "che la sessione lancia senza chiedere; rilanciato non ne scrive due volte",
      rc_p1 == 0 and scritte_p == {"permissions": {"allow": intere_p}} and "12 regole scritte" in out_p1
      and f'    {PY_P} -I -B "{VB_P / "src" / "go.py"}"' in out_p1
      and rc_p2 == 0 and "0 regole scritte" in out_p2 and "12 c'erano gia'" in out_p2
      and json.loads(f_p.read_text(encoding="utf-8")) == scritte_p, out_p1 + out_p2 + str(scritte_p))
f_p.write_text(json.dumps({"permissions": {"allow": ["Read(./**)", intere_p[0]], "deny": ["Bash(rm:*)"]},
                           "env": {"X": "1"}}), encoding="utf-8")
rc_p3, out_p3 = chiama(go.permessi, cart_p, PY_P, VB_P / "src")
dopo_p3 = json.loads(f_p.read_text(encoding="utf-8"))
esito("le regole di prima e le altre voci del file dei permessi restano: go.py permessi aggiunge le sole regole che "
      "mancano",
      rc_p3 == 0 and dopo_p3 == {"permissions": {"allow": ["Read(./**)", intere_p[0]] + intere_p[1:],
                                                 "deny": ["Bash(rm:*)"]}, "env": {"X": "1"}}
      and "11 regole scritte" in out_p3 and "1 c'erano gia'" in out_p3, out_p3 + str(dopo_p3))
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
    chiama(go.risposte, lavoro_gp, "non-c-e", None, T / "nessuno.json", "Prova")
    (lavoro_gp / "vecchio" / "_raw").mkdir()
    (lavoro_gp / "vecchio" / "_raw" / "go.json").write_text(json.dumps({"passi": {}}), encoding="utf-8")
    try:
        chiama(go.risposte, lavoro_gp, "vecchio", None, T / "nessuno.json", "Prova")
    except Exception:  # noqa: BLE001 - conta il solo giro che risposte ha aperto, non che cosa ne fa dopo
        pass
finally:
    go.Giro = _Giro_vero
(lavoro_gp / "vecchio" / "_raw" / "go.json").unlink()
esito("un lancio della coda con una porta e una consegna che non sono quelle dei luoghi le tiene in _controllo, con la "
      "cartella dei documenti; stato lanciato senza le riporta nel rilancio che stampa, e una sua opzione vince; "
      "risposte lanciato senza lavora con quelle; il file di un'altra cartella, o rotto, non vale",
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

if "--senza-sentinella" not in sys.argv[1:]:
    import shutil
    import subprocess
    SENTINELLA = T / "sentinella"
    COPIA = T / "copia-con-luoghi" / "src"
    shutil.copytree(QUI, COPIA, ignore=shutil.ignore_patterns("__pycache__", "luoghi.json"))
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

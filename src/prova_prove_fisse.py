#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di prove_fisse.py: la copia ferma che si riproduce, i tre colori, l'insieme fisso, il confronto appaiato.

Perche' esiste. prove_fisse.py dice se una versione dei programmi puo' uscire: un VERDE dato a torto fa uscire una
versione che perde cio' che una persona ha scritto, e un insieme di errori che cambia da un giro all'altro fa
confrontare misure diverse come se fossero la stessa. Le prove lavorano su un documento finto, in cartelle
temporanee: pdf2md e verifica sono sostituiti da una guida che riscrive il .md e i file di _raw come il caso vuole, e
la verifica della prova con gli errori da una verifica finta che apre un punto su ogni blocco cambiato, salvo quelli
che le si dice di non vedere. Non serve MinerU ne' il corpus.

Che cosa prova: che «fissa» tiene la copia solo se la versione in uso la riproduce, e lancia i programmi su cartelle
temporanee; il VERDE con lo stesso testo, anche con la data cambiata; il ROSSO per una correzione persa di certo, e il
DA LEGGERE per una che non si sa se e' persa, anche su righe vicine e su una riga tornata com'era prima della
correzione, e per quella di una regola che un'altra regola ha superato; il ROSSO per un punto chiuso da una persona
che sparisce, per pdf2md che cade, per una copia ferma
cambiata a mano, anche con un file in piu', per un rapporto della verifica che non si legge e per un riferimento che
non si riproduce con i programmi che l'hanno fissato; il DA LEGGERE per una riga cambiata e per un documento non piu'
verificato, con la riga nel rapporto; «accetta», che rinnova la copia ferma e non accetta un ROSSO, un esito piu'
vecchio della base o un esito la cui copia ferma e' cambiata dopo il giro; l'insieme degli errori, che non dipende dai
punti che la verifica apre e che un secondo «fissa-errori» non riscrive; il confronto appaiato: senza base DA LEGGERE,
una voce migliorata DA LEGGERE, lo stesso esito VERDE, una voce peggiorata ROSSO; l'impronta dei programmi, che non
cambia con le fini riga e cambia con un programma; e che le due funzioni scritte qui per non importare verifica e
pdf2md danno quello che danno le loro.

Uso:  python -I -B prova_prove_fisse.py        esce con 1 se una prova non passa
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []
A = chr(10)

FINTI = r'''
import json, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
'''

# la guida: legge il piano del caso, sostituisce pdf2md e verifica, e lancia il comando
GUIDA = FINTI + r'''
piano = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
import prove_fisse as PF
PF.senza_pypdfium2 = lambda: bool(piano.get("senza_pdfium"))
if piano.get("rompi"):
    PF.prova_documenti = lambda *a: 1 / 0
if piano.get("rigenera_cade"):
    def rigenera(*a):
        raise RuntimeError("la rigenerazione cade apposta")
    PF.rigenera = rigenera
if piano.get("tenuti"):
    # un altro programma tiene aperto cio' che finisce cosi', per tante volte
    import os
    vero, volte = os.replace, dict(piano["tenuti"])
    def replace(da, a):
        for fine in volte:
            if str(da).endswith(fine) and volte[fine]:
                volte[fine] -= 1
                raise PermissionError(13, "aperto in un altro programma")
        return vero(da, a)
    os.replace, PF.persona.ATTESE_SOSTITUZIONE = replace, (0, 0)
    toglie = PF.shutil.rmtree
    def rmtree(che, ignore_errors=False, **k):
        # la copia vecchia ha un file aperto: non si toglie, e chi non se lo aspetta si ferma
        if str(che).endswith(".vecchia"):
            return None if ignore_errors else toglie(str(che) + "-aperta")
        return toglie(che, ignore_errors=ignore_errors, **k)
    PF.shutil.rmtree = rmtree
def lancia(programma, pdf, *a, env=None):
    doc = Path(pdf).parent
    with open(piano["log"], "a", encoding="utf-8") as h:
        h.write(json.dumps({"programma": programma, "args": [str(x) for x in a], "doc": str(doc),
                            "lavoro": env["VERBATIMD_LAVORO"], "luoghi": Path(env["VERBATIMD_LUOGHI"]).read_text(encoding="utf-8")}) + chr(10))
    if programma in piano.get("cade", []):
        return False, "caduto apposta"
    if programma == "pdf2md.py" and "md" in piano:
        testo = piano["md"].replace(chr(10), chr(13) + chr(10)) if piano.get("crlf") else piano["md"]
        if piano.get("cr_solo"):
            testo = testo[:-1] + chr(13)
        (doc / piano.get("file", "testo.md")).write_bytes(testo.encode("utf-8"))
    if programma == "pdf2md.py":
        for nome in piano.get("togli", []):
            (doc / nome).unlink()
        (doc / "index.md").write_text("convertito il 2026-03-03" + chr(10), encoding="utf-8")
    if programma == "verifica.py":
        for nome, testo in piano.get("raw", {}).items():
            (doc / "_raw" / nome).write_text(testo, encoding="utf-8")
    return True, ""
PF.lancia = lancia
import prova_errori as PE
class Finta:
    """Una verifica finta: un punto su ogni blocco diverso dal .md letto, salvo i blocchi di «cieca»; e un punto che
    c'e' sempre sui blocchi di «sempre»."""
    def __init__(self, pdf, nome):
        if piano.get("verifica_cade"):
            raise RuntimeError("la verifica cade apposta")
        self.md = (Path(pdf).parent / "testo.md").read_text(encoding="utf-8").rstrip(chr(10)).split(chr(10) * 2)
        self.letto = list(self.md)
        n = len(self.md)
        self.elementi = [{"tipo": "testo", "fonti": [1]} for _ in range(n)]
        self.gruppi = [{"md": [k], "zone": []} for k in range(n)]
        self.riga = [1 + 2 * k for k in range(n)]
        self.foglie_pg, self.punti = {}, []
    def prepara(self):
        pass
    def correzioni_applicate(self):
        return []
    def esegui(self, solo_blocchi=None):
        for k in sorted(solo_blocchi if solo_blocchi is not None else range(len(self.md))):
            if k in piano.get("sempre", []):
                self.punti.append({"tipo": "c", "pagina": 1, "pdf": "q", "md": "", "nota": "", "blocco_md": k})
            if self.md[k] != self.letto[k] and k not in piano.get("cieca", []):
                if piano.get("regola"):
                    # una correzione della regola su tutto il blocco: giusta rimette il blocco letto, sbagliata no
                    dopo = self.letto[k] + ("" if piano["regola"] == "giusta" else " x")
                    self.punti.append({"tipo": "regola", "pagina": 1, "pdf": "x", "md": self.md[k], "nota": "",
                                       "blocco_md": k, "posto_md": [0, len(self.md[k])],
                                       "proposta": {"prima": self.md[k], "dopo": dopo, "origine": PE.ORIGINE_REGOLA}})
                if not piano.get("regola") or piano.get("aperto"):
                    self.punti.append({"tipo": "testo", "pagina": 1, "pdf": "x", "md": self.md[k], "nota": "",
                                       "blocco_md": k})
PE.verifica.Verifica = Finta
sys.exit(PF.main(sys.argv[3:]))
'''

MD = ("# Il titolo" + A + A
      + "Il valore misurato e' 12,5 kg con un errore di -3 sul totale; poi alto, segue la caduta. Una frase. Due frasi. "
        "Tre frasi." + A + A
      + "La velocita' ν cresce, e α scende: il prodotto a·b vale 7, poi il rate hot-wire resta." + A + A
      + "Il coefficiente $\\alpha^{2}$ e la caduta $\\Delta p = -4$, segue. Poi Δ scende, e cosi' via." + A)
STATO = {"riga": "verificato il 2026-01-01 da Anna Rossi. 3 elementi: 3 confermati dalle letture, 0 aperti.",
         "data": "2026-01-01", "punti_aperti": 0, "elementi": 3}
REGISTRO = ("id;stato;tipo;pagina;riga;pdf;md;seconda_lettura;nota;prima;dopo;origine;esito;chi;quando;commento" + A
            + "p0000001;visto;testo;1;3;a;b;;;;;;ok;Anna Rossi;2026-01-01;" + A
            + "p0000002;visto;testo;1;5;a;b;;;;;regola;correggi;regola fissa: spazio;2026-01-01;" + A)


def crea_documento(lavoro: Path, md: str = MD, nome: str = "doc") -> Path:
    doc = lavoro / nome
    (doc / "_raw").mkdir(parents=True)
    (doc / "doc.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (doc / "testo.md").write_bytes(md.encode("utf-8"))
    (doc / "index.md").write_text("convertito il 2026-01-01" + A, encoding="utf-8")
    raw = doc / "_raw"
    (raw / "mappa.json").write_text(json.dumps({"file": "testo.md", "pagine": [0]}), encoding="utf-8")
    (raw / "stato-verifica.json").write_text(json.dumps(STATO), encoding="utf-8")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "p0000001"}, {"id": "p0000002"}]}), encoding="utf-8")
    (raw / "registro.csv").write_text(REGISTRO, encoding="utf-8")
    # c1 corregge, c2 cancella, c3 ha il dopo che il .md porta anche altrove
    (raw / "correzioni.json").write_text(json.dumps({"correzioni": [
        {"id": "c1", "prima": "12,6 kg", "dopo": "12,5 kg"}, {"id": "c2", "prima": " Tre frasi doppie.", "dopo": ""},
        {"id": "c3", "prima": "segue lo", "dopo": "segue"},
        {"id": "c4", "prima": "scendeX", "dopo": "scende", "intorno": "Poi Δ scendeX"}]}), encoding="utf-8")
    (raw / "correzioni-esito.json").write_text(json.dumps({"applicate": ["c1", "c2", "c3", "c4"], "non_applicate": []}),
                                               encoding="utf-8")
    # l1 e' applicata, l2 ritirata: il .md non la deve portare, e non conta
    (raw / "correzioni-libere.json").write_text(json.dumps({"correzioni": [
        {"id": "l1", "prima": "Due fras", "dopo": "Due frasi"}, {"id": "l2", "prima": "zz", "dopo": "qq"}],
        "ritirate": [{"id": "l2"}]}), encoding="utf-8")
    (raw / "correzioni-libere-esito.json").write_text(json.dumps({"applicate": ["l1", "l2"], "non_applicate": []}),
                                                      encoding="utf-8")
    return doc


class Banco:
    """Le cartelle di un caso: lavoro, prove, il file dei luoghi vuoto; e il lancio della guida con un piano."""

    def __init__(self, t: Path):
        self.t = t
        t.mkdir(parents=True, exist_ok=True)
        self.lavoro, self.prove = t / "lavoro", t / "prove"
        self.vuoti = t / "luoghi-vuoti.json"
        self.vuoti.write_text("{}", encoding="utf-8")
        self.log = t / "lanci.jsonl"

    def lancia(self, *comando, **piano):
        f = self.t / "piano.json"
        f.write_text(json.dumps({"log": str(self.log), **piano}), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
        env.update(VERBATIMD_LUOGHI=str(self.vuoti), VERBATIMD_RADICE=str(self.t / "radice"),
                   VERBATIMD_LAVORO=str(self.lavoro), VERBATIMD_PROVE=str(self.prove),
                   VERBATIMD_COPIE=str(self.t / "copie"), PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), str(f), *comando], capture_output=True,
                           env=env)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    def rapporto(self) -> str:
        f = sorted((self.prove / "esiti").glob("*.md"), key=lambda x: x.stat().st_mtime_ns)
        return f[-1].read_text(encoding="utf-8") if f else ""

    def esito(self) -> str:
        f = sorted((self.prove / "esiti").glob("*.json"), key=lambda x: x.stat().st_mtime_ns)
        return f[-1].stem if f else ""

    def riferimento(self) -> Path:
        return self.prove / "documenti" / "doc" / "_intero" / "riferimento.json"

    def cambia_programmi(self, valore="un'altra versione"):
        """Il riferimento come l'avrebbe fissato un'altra versione dei programmi."""
        rif = json.loads(self.riferimento().read_text(encoding="utf-8"))
        rif["programmi"] = valore
        self.riferimento().write_text(json.dumps(rif), encoding="utf-8")


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio[-1500:])


def ultima(out: str) -> str:
    righe = [r for r in out.strip().splitlines() if r.strip()]
    return righe[-1] if righe else ""


# ---- fissa: la copia si tiene solo se la versione in uso la riproduce
with tempfile.TemporaryDirectory() as t:
    b = Banco(Path(t))
    doc = crea_documento(b.lavoro)
    codice, out = b.lancia("documenti")
    esito("«documenti» senza nessuna copia ferma da' ROSSO, e dice come si fissa",
          codice == 2 and "nessuna copia ferma" in b.rapporto(), out)
    codice, out = b.lancia("fissa", str(doc / "manca.pdf"))
    esito("«fissa» senza il PDF si ferma e lo dice", codice == 3 and "il PDF non c'e'" in out, out)
    mappa = (doc / "_raw" / "mappa.json").read_bytes()
    (doc / "_raw" / "mappa.json").unlink()
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    (doc / "_raw" / "mappa.json").write_bytes(mappa)
    esito("«fissa» senza la mappa si ferma e lo dice", codice == 3 and "mappa.json" in out
          and not (b.prove / "documenti" / "doc").exists(), out)
    stato = (doc / "_raw" / "stato-verifica.json").read_bytes()
    (doc / "_raw" / "stato-verifica.json").write_text(json.dumps(dict(STATO, punti_aperti=1, riga="in corso (2026-01-01)")),
                                                      encoding="utf-8")
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    (doc / "_raw" / "stato-verifica.json").write_bytes(stato)
    esito("«fissa» non tiene un documento che non e' verificato con 0 punti aperti",
          codice == 3 and "non e' verificato" in out and not (b.prove / "documenti" / "doc").exists(), out)
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"), md=MD.replace("Una frase.", "Una frase cambiata."))
    esito("«fissa» non tiene la copia se la versione in uso cambia una riga, e lo dice ROSSO",
          codice == 2 and ultima(out) == "PROVE FISSE - ROSSO" and not (b.prove / "documenti" / "doc" / "_intero").exists()
          and not any((b.prove / "documenti" / "doc").glob(".*")), out)
    (doc / "_raw" / "registro.csv").write_text("a;b" + A + "1;2" + A, encoding="utf-8")
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    (doc / "_raw" / "registro.csv").write_text(REGISTRO, encoding="utf-8")
    esito("«fissa» con un registro fuori forma non tiene la copia, e dice che il registro non si legge",
          codice == 2 and "il registro della copia ferma non si legge" in out
          and not (b.prove / "documenti" / "doc" / "_intero").exists(), out)
    # un altro programma tiene per un istante la cartella appena copiata, e il file appena scritto
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"), tenuti={"-in-corso": 2, ".nuovo": 2})
    rif = json.loads(b.riferimento().read_text(encoding="utf-8")) if b.riferimento().exists() else {}
    copia = b.prove / "documenti" / "doc" / "_intero" / "doc"
    lanci = [json.loads(r) for r in b.log.read_text(encoding="utf-8").splitlines()] if b.log.exists() else []
    esito("«fissa» tiene la copia ferma quando la versione in uso la riproduce, con le impronte del .md e del PDF",
          codice == 0 and ultima(out) == "PROVE FISSE - VERDE" and (copia / "testo.md").read_text(encoding="utf-8") == MD
          and rif.get("md_sha256") == hashlib.sha256(MD.encode("utf-8")).hexdigest()
          and rif.get("pdf_sha256") == hashlib.sha256((doc / "doc.pdf").read_bytes()).hexdigest()
          and "registro.csv" in rif.get("registri", {}) and rif.get("stato") == STATO, out + str(rif))
    esito("i programmi lanciati lavorano in una cartella temporanea, con un file dei luoghi vuoto, e verifica con "
          "--aggiorna dopo pdf2md",
          [x["programma"] for x in lanci[-2:]] == ["pdf2md.py", "verifica.py"] and lanci[-1]["args"] == ["--aggiorna", "--riapri"]
          and all(x["luoghi"] == "{}" and Path(x["lavoro"]) != b.lavoro and not Path(x["lavoro"]).is_relative_to(b.prove)
                  and Path(x["doc"]).is_relative_to(Path(x["lavoro"])) for x in lanci), str(lanci))
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    esito("una copia ferma che c'e' gia' non si rifissa: si rinnova solo con «accetta»",
          codice == 3 and "c'e' gia'" in out, out)

    # ---- la prova sui documenti
    codice, out = b.lancia("documenti", raw={"stato-verifica.json": json.dumps(
        dict(STATO, data="2026-02-02", riga=STATO["riga"].replace("2026-01-01", "2026-02-02")))})
    esito("lo stesso .md e lo stesso stato, con la sola data cambiata, danno VERDE, con il rapporto nelle prove",
          codice == 0 and ultima(out) == "PROVE FISSE - VERDE" and "| doc | VERDE |" in b.rapporto(), out)
    for nome, dati in (("doc.pdf", b"%PDF-1.5"), ("_raw/mappa.json", b"{}")):
        f_copia = copia / nome
        vero = f_copia.read_bytes()
        f_copia.write_bytes(dati)
        codice, out = b.lancia("documenti")
        f_copia.write_bytes(vero)
        esito(f"un file della copia ferma cambiato a mano, {nome}, da' ROSSO e il rapporto lo nomina",
              codice == 2 and "non ha piu' le impronte" in b.rapporto() and nome in b.rapporto(), out)
    in_piu = copia / "_raw" / "correzioni-libere-x.json"
    in_piu.write_text(json.dumps({"correzioni": []}), encoding="utf-8")
    codice, out = b.lancia("documenti")
    in_piu.unlink()
    esito("un file in piu' nella copia ferma, aggiunto a mano, da' ROSSO e il rapporto lo nomina",
          codice == 2 and "non ha piu' le impronte" in b.rapporto() and "_raw/correzioni-libere-x.json" in b.rapporto(),
          out + b.rapporto()[-500:])
    codice, out = b.lancia("documenti", togli=["testo.md"])
    esito("il .md rigenerato che manca da' ROSSO", codice == 2 and "il .md rigenerato, testo.md, non c'e'" in b.rapporto(),
          out)
    codice, out = b.lancia("documenti", raw={"stato-verifica.json": "{"})
    esito("lo stato della verifica rigenerato che non si legge da' ROSSO",
          codice == 2 and "lo stato della verifica rigenerato non si legge" in b.rapporto(), out)
    codice, out = b.lancia("documenti", raw={"verifica.json": "x"})
    esito("il rapporto della verifica rigenerato che non si legge da' ROSSO",
          codice == 2 and "il rapporto della verifica rigenerato non si legge" in b.rapporto(), out)
    vero = b.riferimento().read_bytes()
    b.riferimento().write_text("x", encoding="utf-8")
    codice, out = b.lancia("documenti")
    esito("un riferimento.json che non si legge da' ROSSO", codice == 2 and "riferimento.json non si legge" in b.rapporto(),
          out)
    b.riferimento().unlink()
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    b.riferimento().write_bytes(vero)
    esito("«fissa» su una cartella delle copie ferme senza riferimento.json si ferma, e dice che va tolta",
          codice == 3 and "senza riferimento.json" in out, out)
    codice, out = b.lancia("documenti", md=MD.replace("Poi Δ scende", "Poi Δ scendeX").replace("α scende",
                                                                                          "α scende scende"))
    rapp = b.rapporto()
    esito("una correzione con il tratto intorno, il cui tratto torna com'era prima di lei, si nomina da guardare: "
          "con i programmi del riferimento il ROSSO e' quello che non si riproduce",
          codice == 2 and "non si riproduce" in rapp and "c4 ('scendeX' -> 'scende')" in rapp
          and "torna com'era prima della correzione" in rapp and "c4 non e' piu' al suo posto" not in rapp,
          out + rapp[-500:])
    codice, out = b.lancia("documenti", md=MD.replace("Poi Δ scende", "Poi Δ sale").replace("α scende",
                                                                                        "α scende scende"))
    rapp = b.rapporto()
    esito("un tratto intorno che cambia in un altro modo non e' una perdita certa: la correzione si nomina da "
          "guardare, e con i programmi del riferimento il ROSSO e' quello che non si riproduce",
          codice == 2 and "non si riproduce" in rapp and "il tratto intorno alla correzione cambia" in rapp
          and "c4 non e' piu' al suo posto" not in rapp, out + rapp[-500:])
    registro = copia / "_raw" / "correzioni.json"
    vecchio = registro.read_bytes()
    registro.write_text(json.dumps({"correzioni": []}), encoding="utf-8")
    codice, out = b.lancia("documenti")
    registro.write_bytes(vecchio)
    esito("un registro della copia ferma cambiato a mano da' ROSSO, e il rapporto lo nomina",
          codice == 2 and "non ha piu' le impronte" in b.rapporto() and "_raw/correzioni.json" in b.rapporto(), out)
    codice, out = b.lancia("documenti", md=MD.replace("Tre frasi.", "Tre frasi. Tre frasi doppie."))
    rapp = b.rapporto()
    esito("una correzione che cancellava, il cui prima torna nella riga, si nomina da guardare e non e' persa di "
          "certo: con i programmi del riferimento il ROSSO e' quello che non si riproduce",
          codice == 2 and "non si riproduce" in rapp and "c2 (' Tre frasi doppie.' -> '')" in rapp
          and "torna com'era prima della correzione" in rapp and "c2 non e' piu' al suo posto" not in rapp,
          out + rapp[-600:])
    codice, out = b.lancia("documenti", raw={"correzioni-libere-esito.json": json.dumps({"applicate": ["l2"]})})
    esito("una correzione libera che non e' piu' fra le applicate da' ROSSO",
          codice == 2 and "correzione libera l1" in b.rapporto(), out)
    codice, out = b.lancia("documenti", raw={"correzioni-libere-esito.json": json.dumps({"applicate": ["l1"]})})
    esito("una correzione libera ritirata che non e' piu' fra le applicate non conta: VERDE", codice == 0,
          out + b.rapporto()[-600:])
    (b.prove / "documenti" / "altro" / "_intero").mkdir(parents=True)
    codice, out = b.lancia("documenti")
    shutil.rmtree(b.prove / "documenti" / "altro")
    esito("una cartella delle copie ferme senza riferimento.json si dice nel rapporto, ROSSO",
          codice == 2 and "| altro | ROSSO |" in b.rapporto() and "non ha il suo riferimento.json" in b.rapporto(), out)
    codice, out = b.lancia("documenti", md=MD.replace("12,5 kg", "12,6 kg"))
    esito("una correzione applicata il cui «dopo» sparisce dal .md da' ROSSO, e il rapporto la nomina",
          codice == 2 and ultima(out) == "PROVE FISSE - ROSSO" and "correzione del registro c1" in b.rapporto(), out)
    codice, out = b.lancia("documenti", raw={"correzioni-esito.json": json.dumps({"applicate": [], "non_applicate": []})})
    esito("una correzione che non e' piu' fra le applicate da' ROSSO", codice == 2 and "non e' piu' fra le applicate"
          in b.rapporto(), out)
    codice, out = b.lancia("documenti", raw={"verifica.json": json.dumps({"punti": [{"id": "p0000003"}]})})
    rapp = b.rapporto()
    esito("un punto chiuso da una persona che non c'e' piu' da' ROSSO; uno chiuso da una regola no",
          codice == 2 and "p0000001" in rapp and "p0000002" not in rapp, out + rapp[-800:])
    codice, out = b.lancia("documenti", cade=["pdf2md.py"])
    esito("pdf2md che cade da' ROSSO", codice == 2 and "pdf2md e' caduto" in b.rapporto(), out)
    codice, out = b.lancia("documenti", md=MD.replace("Una frase.", "Una frase cambiata."))
    esito("una riga cambiata con i programmi che hanno fissato il riferimento da' ROSSO: il riferimento non si riproduce",
          codice == 2 and "non si riproduce" in b.rapporto(), out)
    b.cambia_programmi()
    codice, out = b.lancia("documenti", md=MD.replace("Una frase.", "Una frase cambiata."))
    rapp = b.rapporto()
    conservata = b.prove / "esiti" / b.esito() / "documenti" / "doc" / "_intero" / "doc" / "testo.md"
    esito("una riga cambiata con un'altra versione da' DA LEGGERE, e il rapporto porta la riga tolta e quella aggiunta",
          codice == 1 and ultima(out) == "PROVE FISSE - DA LEGGERE" and "Una frase cambiata." in rapp
          and "-Il valore misurato" in rapp and "+Il valore misurato" in rapp and conservata.exists()
          and not any(x in rapp for x in ("('12,6 kg' ->", "('segue lo' ->", "(' Tre frasi doppie.' ->",
                                          "('Due fras' ->")), out + rapp[-600:])
    da_accettare = b.esito()
    # i registri non portano la posizione: un «dopo» che esce da una riga, e resta altrove, puo' essere la correzione
    # persa o un cambio legittimo, e si legge
    codice, out = b.lancia("documenti", md=MD.replace("alto, segue la", "alto, la"))
    rapp = b.rapporto()
    esito("una correzione il cui dopo esce da una riga che cambia, e resta altrove, da' DA LEGGERE e il rapporto "
          "la nomina",
          codice == 1 and "c3 ('segue lo' -> 'segue')" in rapp and "esce da una riga che cambia" in rapp
          and "c3 non e' piu' al suo posto" not in rapp, out + rapp[-600:])
    codice, out = b.lancia("documenti", md=MD.replace("hot-wire resta.", "hot-wire resta, 12,6 kg."))
    rapp = b.rapporto()
    esito("il prima di una correzione che compare in un'altra riga, con il dopo al suo posto, da' DA LEGGERE, "
          "non ROSSO",
          codice == 1 and "c1 ('12,6 kg' -> '12,5 kg')" in rapp and "rientra in una riga che cambia" in rapp
          and "ROSSO" not in ultima(out), out + rapp[-600:])
    codice, out = b.lancia("documenti", md=MD.replace("alto, segue la", "alto, segue lo la"))
    rapp = b.rapporto()
    esito("una correzione il cui prima contiene il dopo, disfatta in una riga, con il dopo che resta altrove, da' "
          "DA LEGGERE: la riga puo' non essere il suo posto",
          codice == 1 and "c3 ('segue lo' -> 'segue')" in rapp and "torna com'era prima della correzione" in rapp,
          out + rapp[-600:])
    codice, out = b.lancia("documenti", md=MD.replace("12,5 kg con", "12,5 g con").replace(
        "hot-wire resta.", "hot-wire resta, 12,6 kg e 12,5 kg."))
    rapp = b.rapporto()
    esito("il dopo che esce da una riga e il prima che compare in un'altra danno DA LEGGERE, non ROSSO",
          codice == 1 and "c1 ('12,6 kg' -> '12,5 kg')" in rapp and "c1 non e' piu' al suo posto" not in rapp,
          out + rapp[-600:])
    codice, out = b.lancia("documenti", md=MD.replace("hot-wire resta.", "hot-wire resta ancora. Tre frasi doppie."))
    rapp = b.rapporto()
    esito("il prima di una correzione che cancellava, in una riga che cambia anche altrove, da' DA LEGGERE",
          codice == 1 and "c2 (' Tre frasi doppie.' -> '')" in rapp and "c2 non e' piu' al suo posto" not in rapp,
          out + rapp[-600:])
    codice, out = b.lancia("documenti", md=MD.replace("12,5 kg con", "12,6 kg con").replace("hot-wire resta.",
                                                                                          "hot-wire resta, 12,5 kg."))
    rapp = b.rapporto()
    esito("una riga che torna com'era prima di una correzione, con il dopo che resta altrove, da' DA LEGGERE e il "
          "rapporto la nomina",
          codice == 1 and "c1 ('12,6 kg' -> '12,5 kg')" in rapp and "torna com'era prima della correzione" in rapp
          and "c1 non e' piu' al suo posto" not in rapp, out + rapp[-600:])
    codice, out = b.lancia("documenti", md=MD, crlf=True)
    esito("le fini riga che cambiano danno DA LEGGERE, anche con le righe uguali",
          codice == 1 and "le fini riga del .md cambiano" in b.rapporto(), out + b.rapporto()[-400:])
    codice, out = b.lancia("documenti", md=MD, cr_solo=True)
    esito("un .md con i soli byte cambiati, un CR da solo al posto di un LF, da' DA LEGGERE",
          codice == 1 and "i byte del .md cambiano" in b.rapporto(), out + b.rapporto()[-400:])
    codice, out = b.lancia("documenti", md=MD, crlf=True)
    toccata = b.esito()
    (b.prove / "esiti" / toccata / "documenti" / "doc" / "_intero" / "doc" / "testo.md").write_text("a mano" + A,
                                                                                                    encoding="utf-8")
    codice, out = b.lancia("accetta", toccata)
    esito("«accetta» non accetta una cartella rigenerata che non e' piu' quella misurata dal giro",
          codice == 3 and "non e' piu' quella che il giro ha misurato" in out
          and (copia / "testo.md").read_bytes() == MD.encode("utf-8"), out)
    codice, out = b.lancia("documenti", md=MD.replace("Due frasi.", "Due frasi cambiate."))
    toccata = b.esito()
    (b.prove / "esiti" / toccata / "documenti" / "doc" / "_intero" / "doc" / "doc.pdf").write_bytes(b"%PDF-1.7")
    codice, out = b.lancia("accetta", toccata)
    esito("«accetta» non accetta una cartella rigenerata con il PDF cambiato, anche con il .md uguale",
          codice == 3 and "non e' piu' quella che il giro ha misurato" in out
          and (copia / "testo.md").read_bytes() == MD.encode("utf-8"), out)
    codice, out = b.lancia("documenti", md=MD.replace("Due frasi.", "Due frasi cambiate."))
    tolta = b.esito()
    shutil.rmtree(b.prove / "esiti" / tolta)
    codice, out = b.lancia("accetta", tolta)
    esito("«accetta» non accetta un esito la cui cartella rigenerata manca",
          codice == 3 and "la cartella rigenerata non c'e' piu'" in out, out)
    codice, out = b.lancia("documenti", raw={"stato-verifica.json": json.dumps(
        dict(STATO, punti_aperti=2, riga="in corso (2026-02-02): 2 punti da guardare"))})
    esito("un documento che non e' piu' verificato da' DA LEGGERE", codice == 1 and "non e' piu' verificato"
          in b.rapporto(), out)
    vecchio_esito = b.esito()
    codice, out = b.lancia("accetta", vecchio_esito)
    esito("«accetta» non accetta una cartella rigenerata che non e' verificata con 0 punti aperti",
          codice == 3 and "non e' verificata con 0 punti aperti" in out
          and (copia / "testo.md").read_bytes() == MD.encode("utf-8"), out)
    codice, out = b.lancia("documenti", rigenera_cade=True)
    esito("un documento che non si lavora, per un errore del programma, da' ROSSO e gli altri vanno avanti",
          codice == 2 and "il documento non si lavora" in b.rapporto(), out)
    for comando, piano, atteso in ((["nulla"], {}, "non si capisce"), (["documenti"], {"senza_pdfium": True}, "pypdfium2"),
                                   (["fissa", str(doc / "doc.pdf")], {"senza_pdfium": True}, "pypdfium2"),
                                   (["documenti"], {"rompi": True}, "un errore del programma"),
                                   (["accetta", "non-esiste"], {}, "non c'e'"),
                                   (["fissa", str(doc / "doc.pdf") + ":.."], {}, "non e' un nome di sezione"),
                                   (["fissa", str(doc / "doc.pdf") + ":_x"], {}, "non e' un nome di sezione")):
        codice, out = b.lancia(*comando, **piano)
        esito(f"una fermata esce con 3 e la riga FERMATO: {' '.join(comando[:1] + comando[1:][-1:])[-40:]} {piano}",
              codice == 3 and "PROVE FISSE - FERMATO" in out and atteso in out, out)
    codice, out = b.lancia("-h")
    esito("-h stampa l'aiuto ed esce con 0", codice == 0 and "fissa-errori" in out, out)

    # ---- accetta
    codice, out = b.lancia("documenti", cade=["verifica.py"])
    rosso = b.esito()
    codice, out = b.lancia("accetta", rosso)
    esito("un esito ROSSO non si accetta, e la ragione e' il ROSSO",
          codice == 3 and "e' ROSSO: un esito ROSSO non si accetta" in out, out)
    # la cartella rigenerata che non si lascia mettere al suo posto: la copia ferma torna, e «accetta» si rilancia
    codice, out = b.lancia("accetta", da_accettare, tenuti={".nuova": 9})
    esito("se la cartella rigenerata non prende il posto della copia ferma, perche' un altro programma la tiene, la copia ferma resta quella di prima",
          codice == 3 and "aperto in un altro programma" in out and (copia / "testo.md").read_text(encoding="utf-8") == MD, out)
    codice, out = b.lancia("accetta", da_accettare, tenuti={".nuova": 2, "doc": 2})
    rif = json.loads(b.riferimento().read_text(encoding="utf-8"))
    nuovo_md = MD.replace("Una frase.", "Una frase cambiata.")
    esito("«accetta» mette la cartella rigenerata al posto della copia ferma, e il riferimento prende l'impronta del .md "
          "e dei programmi dell'esito",
          codice == 0 and (copia / "testo.md").read_text(encoding="utf-8") == nuovo_md
          and rif["md_sha256"] == hashlib.sha256(nuovo_md.encode("utf-8")).hexdigest()
          and rif["programmi"] != "un'altra versione" and rif.get("accettato") == da_accettare
          and [x.name for x in copia.parent.glob("doc.*")] == ["doc.vecchia"], out + str(rif))
    shutil.rmtree(copia.parent / "doc.vecchia")   # e' cio' che fa l'accettazione dopo
    codice, out = b.lancia("accetta", vecchio_esito)
    esito("«accetta» non accetta un esito partito da una copia ferma che un'accettazione dopo ha rinnovato",
          codice == 3 and "non e' piu' quella di oggi" in out
          and (copia / "testo.md").read_text(encoding="utf-8") == nuovo_md, out)
    codice, out = b.lancia("documenti", md=nuovo_md)
    esito("dopo «accetta» la stessa rigenerazione da' VERDE", codice == 0, out + b.rapporto()[-500:])
    # due giri VERDI dalla stessa copia ferma: accettato il secondo, il primo non si accetta piu', per la sola ragione
    # che il riferimento viene da un esito accettato dopo
    primo = b.esito()
    b.lancia("documenti", md=nuovo_md)
    secondo = b.esito()
    codice, out = b.lancia("accetta", secondo)
    rif_prima = b.riferimento().read_bytes()
    codice2, out2 = b.lancia("accetta", primo)
    esito("«accetta» non accetta un esito dei documenti piu' vecchio del riferimento accettato, e la ragione e' "
          "quella",
          primo != secondo and codice == 0 and codice2 == 3 and "viene da un esito accettato piu' recente" in out2
          and "non e' piu' quella di oggi" not in out2 and b.riferimento().read_bytes() == rif_prima, out + out2)
    b.lancia("documenti", md=nuovo_md)
    dopo_il_giro = b.esito()
    mappa = copia / "_raw" / "mappa.json"
    vero = mappa.read_bytes()
    mappa.write_bytes(b"{}")
    codice, out = b.lancia("accetta", dopo_il_giro)
    mappa.write_bytes(vero)
    esito("«accetta» non accetta un esito dei documenti se la copia ferma e' cambiata a mano dopo il giro",
          codice == 3 and "non ha piu' le impronte" in out and "_raw/mappa.json" in out
          and b.riferimento().read_bytes() == rif_prima, out)
    (copia / "testo.md").write_text(nuovo_md + "aggiunta a mano" + A, encoding="utf-8")
    codice, out = b.lancia("documenti", md=nuovo_md)
    esito("una copia ferma cambiata a mano da' ROSSO, e non si lavora",
          codice == 2 and "non ha piu' le impronte" in b.rapporto(), out)

# ---- il rapporto della verifica si legge anche senza punti chiusi da una persona
with tempfile.TemporaryDirectory() as t:
    b = Banco(Path(t))
    doc = crea_documento(b.lavoro)
    (doc / "_raw" / "registro.csv").write_text(REGISTRO.split(A)[0] + A + REGISTRO.split(A)[2] + A, encoding="utf-8")
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    codice2, out2 = b.lancia("documenti", raw={"verifica.json": "x"})
    esito("il rapporto della verifica rigenerato che non si legge da' ROSSO anche senza punti chiusi da una persona",
          codice == 0 and codice2 == 2 and "il rapporto della verifica rigenerato non si legge" in b.rapporto(),
          out + out2 + b.rapporto()[-500:])

# ---- la prova con gli errori inseriti
with tempfile.TemporaryDirectory() as t:
    b = Banco(Path(t))
    doc = crea_documento(b.lavoro)
    codice, out = b.lancia("fissa-errori", "--per-tipo", "2")
    esito("«fissa-errori» senza nessuna copia ferma si ferma, e non scrive niente",
          codice == 3 and "nessuna copia ferma" in out and not (b.prove / "insieme-errori.json").exists(), out)
    b.lancia("fissa", str(doc / "doc.pdf"))
    codice, out = b.lancia("fissa-errori", "--per-tipo", "2")
    f = b.prove / "insieme-errori.json"
    prima = f.read_bytes() if f.exists() else b""
    insieme = json.loads(prima) if prima else {}
    voci = insieme.get("voci", [])
    tipi = {v["tipo"] for v in voci}
    esito("«fissa-errori» genera l'insieme, fino al numero chiesto per tipo, con i tipi nuovi dal campo",
          codice == 0 and len(voci) > 10 and all(sum(1 for v in voci if v["tipo"] == x) <= 2 for x in tipi)
          and {"greca diventata latina", "virgola spostata di una parola", "parole attaccate",
               "punto alto · diventato ⋅"} <= tipi and len({v["id"] for v in voci}) == len(voci), out + str(tipi))
    codice, out = b.lancia("fissa-errori", "--per-tipo", "2")
    esito("un secondo «fissa-errori» non riscrive l'insieme", codice == 0 and f.read_bytes() == prima, out)
    codice, out = b.lancia("fissa-errori", "--per-tipo", "5")
    esito("«fissa-errori» con un --per-tipo piu' alto dice che i tipi presenti non si allungano, e non riscrive",
          codice == 0 and "restano come sono" in out and f.read_bytes() == prima, out)
    for n in ("0", "-3"):
        codice, out = b.lancia("fissa-errori", "--per-tipo", n)
        esito(f"«fissa-errori --per-tipo {n}» si rifiuta, e lo dice", codice == 3 and "almeno 1" in out
              and f.read_bytes() == prima, out)
    # lo stesso documento, in un'altra cartella delle prove, con una verifica che apre punti su ogni blocco: l'insieme e'
    # lo stesso, perche' la scelta degli errori non dipende dai punti
    b2 = Banco(Path(t) / "altro")
    shutil.copytree(b.prove / "documenti", b2.prove / "documenti")
    codice, out = b2.lancia("fissa-errori", "--per-tipo", "2", sempre=[0, 1, 2, 3])
    f2 = b2.prove / "insieme-errori.json"
    esito("l'insieme non cambia quando la verifica apre punti nuovi",
          codice == 0 and f2.exists() and f2.read_bytes() == prima, out)

    # il confronto appaiato
    codice, out = b.lancia("errori", cieca=[1])
    rapp = b.rapporto()
    base = b.esito()
    esito("senza un esito accettato la prova con gli errori e' DA LEGGERE, con i tassi per tipo e l'intervallo",
          codice == 1 and "nessun esito accettato" in rapp and "| **Totale** |" in rapp and "passato per buono" in rapp
          and "(95%)" in rapp, out + rapp[-800:])
    codice, out = b.lancia("accetta", base)
    acc = json.loads((b.prove / "accettato.json").read_text(encoding="utf-8")) if (b.prove / "accettato.json").exists() else {}
    esito("«accetta» fa dell'esito la base della prova con gli errori",
          codice == 0 and acc.get("esito") == base and len(acc.get("errori", {})) == len(voci), out)
    codice, out = b.lancia("errori")
    esito("una voce passata per buona che ora e' presa e' una voce migliorata: DA LEGGERE",
          codice == 1 and "Voci migliorate" in b.rapporto() and "Voci peggiorate" not in b.rapporto(), out)
    b.lancia("accetta", b.esito())
    codice, out = b.lancia("errori")
    esito("lo stesso esito della base e' VERDE", codice == 0 and ultima(out) == "PROVE FISSE - VERDE",
          out + b.rapporto()[-600:])
    piu_vecchio = b.esito()
    b.lancia("errori")
    codice, out = b.lancia("accetta", b.esito())
    codice2, out2 = b.lancia("accetta", piu_vecchio)
    esito("«accetta» non torna a un esito piu' vecchio della base, anche dalle stesse copie e dallo stesso insieme",
          codice == 0 and codice2 == 3 and "accetta non torna indietro" in out2, out + out2)
    codice, out = b.lancia("errori", cieca=[2])
    rapp = b.rapporto()
    esito("una voce presa che passa per buona e' ROSSO, e il rapporto la mette fra le peggiorate",
          codice == 2 and "Voci peggiorate" in rapp and ultima(out) == "PROVE FISSE - ROSSO", out + rapp[-600:])
    codice, out = b.lancia("errori", regola="giusta", aperto=True)
    esito("una correzione giusta della regola in una voce presa non cambia l'esito: VERDE", codice == 0,
          out + b.rapporto()[-600:])
    codice, out = b.lancia("errori", regola="sbagliata", aperto=True)
    rapp = b.rapporto()
    esito("una correzione della regola che diventa sbagliata e' ROSSO, anche con la voce ancora presa",
          codice == 2 and "Correzioni della regola diventate sbagliate" in rapp and "Voci peggiorate" not in rapp,
          out + rapp[-600:])
    codice, out = b.lancia("errori", verifica_cade=True)
    esito("la verifica che cade su un documento nella prova con gli errori e' ROSSO, e il rapporto lo dice",
          codice == 2 and "la verifica cade" in b.rapporto(), out)
    f.write_text("<<<<<<< HEAD" + A, encoding="utf-8")
    codice, out = b.lancia("errori")
    codice2, out2 = b.lancia("fissa-errori", "--per-tipo", "2")
    esito("un insieme che non si legge e' ROSSO, e «fissa-errori» non lo riscrive",
          codice == 2 and "non si legge" in b.rapporto() and codice2 == 3 and f.read_text(encoding="utf-8").startswith("<<<"),
          out + out2)
    corto = dict(insieme, voci=voci[1:])
    f.write_text(json.dumps(corto), encoding="utf-8")
    codice, out = b.lancia("errori")
    rapp = b.rapporto()
    esito("un insieme diverso da quello accettato e' DA LEGGERE, con la ragione e la voce della base che oggi manca",
          codice == 1 and "non e' quello dell'esito accettato" in rapp and "Voci della base che oggi mancano" in rapp
          and voci[0]["id"] in rapp, out + rapp[-600:])
    codice, out = b.lancia("accetta", b.esito())
    f.write_bytes(prima)
    codice, out = b.lancia("accetta", b.esito())
    esito("«accetta» non accetta un esito partito da un insieme degli errori che non e' quello di oggi",
          codice == 3 and "l'insieme degli errori non e' piu' quello" in out, out)
    b.lancia("errori")
    b.lancia("accetta", b.esito())
    codice, out = b.lancia("tutte")
    rapp = b.rapporto()
    esito("«tutte» fa le due prove in un rapporto solo",
          codice == 0 and "## La prova sui documenti" in rapp and "## La prova con gli errori inseriti" in rapp, out)
    copia = b.prove / "documenti" / "doc" / "_intero" / "doc"
    mappa = copia / "_raw" / "mappa.json"
    vero = mappa.read_bytes()
    mappa.write_bytes(b"{}")
    codice, out = b.lancia("errori")
    mappa.write_bytes(vero)
    esito("«errori» da solo guarda la copia ferma sul disco: un file cambiato a mano e' ROSSO",
          codice == 2 and "non ha piu' le impronte" in b.rapporto(), out)
    b.lancia("errori")
    dopo_il_giro = b.esito()
    acc_prima = (b.prove / "accettato.json").read_bytes()
    mappa.write_bytes(b"{}")
    codice, out = b.lancia("accetta", dopo_il_giro)
    mappa.write_bytes(vero)
    esito("«accetta» non accetta una prova con gli errori se la copia ferma e' cambiata a mano dopo il giro",
          codice == 3 and "doc/_intero: " in out and "non ha piu' le impronte" in out
          and (b.prove / "accettato.json").read_bytes() == acc_prima, out)
    acc = b.prove / "accettato.json"
    vero = acc.read_bytes()
    b.lancia("errori")
    buono = b.esito()
    acc.write_text("x", encoding="utf-8")
    codice, out = b.lancia("errori")
    rapp = b.rapporto()
    codice2, out2 = b.lancia("accetta", buono)
    esito("un accettato.json che c'e' e non si legge e' ROSSO, e «accetta» non lo riscrive",
          codice == 2 and "accettato.json c'e' e non si legge" in rapp and codice2 == 3
          and "accettato.json c'e' e non si legge" in out2 and acc.read_text(encoding="utf-8") == "x", out + out2)
    acc.write_bytes(vero)
    voce_ferma = copia.parent
    os.replace(voce_ferma, voce_ferma.with_name("via"))
    codice, out = b.lancia("errori")
    os.replace(voce_ferma.with_name("via"), voce_ferma)
    esito("senza la copia ferma nessuna voce si applica, e la prova con gli errori e' ROSSO",
          codice == 2 and "nessuna voce dell'insieme si applica" in b.rapporto(), out)
    # un blocco nuovo in testa, accettato: le voci si ritrovano per impronta
    b.lancia("errori")
    prima_del_rinnovo = b.esito()
    con_testa = "# Un blocco nuovo" + A + A + MD
    b.cambia_programmi()
    codice, out = b.lancia("documenti", md=con_testa)
    codice2, out2 = b.lancia("accetta", b.esito())
    codice3, out3 = b.lancia("accetta", prima_del_rinnovo)
    esito("«accetta» non accetta una prova con gli errori partita da una copia ferma che un'accettazione ha rinnovato",
          codice == 1 and codice2 == 0 and codice3 == 3 and "partita da una copia ferma" in out3, out + out2 + out3)
    codice, out = b.lancia("errori")
    dati = json.loads((b.prove / "esiti" / (b.esito() + ".json")).read_text(encoding="utf-8"))
    esiti_oggi = dati["errori"]["esiti"].values()
    esito("dopo un blocco nuovo in testa le voci si ritrovano per impronta: nessuna e' non applicabile, e l'esito e' "
          "quello della base",
          codice == 0 and not [e for e in esiti_oggi if e["esito"] == "non applicabile"]
          and any("blocco_oggi" in e for e in esiti_oggi), out + b.rapporto()[-600:])
    cambiato = con_testa.replace("Il valore misurato", "Il valore letto")
    b.cambia_programmi()
    b.lancia("documenti", md=cambiato)
    b.lancia("accetta", b.esito())
    codice, out = b.lancia("errori")
    esito("con meno voci applicabili della base la prova con gli errori e' DA LEGGERE, e dice perche'",
          codice == 1 and "meno voci applicabili della base" in b.rapporto(), out + b.rapporto()[-600:])
    copia_doc = b.prove / "documenti" / "doc" / "_intero" / "doc" / "_raw" / "mappa.json"
    vero = copia_doc.read_bytes()
    copia_doc.write_bytes(b"{}")
    codice, out = b.lancia("fissa-errori", "--per-tipo", "2")
    copia_doc.write_bytes(vero)
    esito("«fissa-errori» su una copia ferma cambiata a mano si ferma con 3, e non genera niente",
          codice == 3 and "non ha piu' le impronte" in out, out)
    secondo = crea_documento(b.t / "altro-lavoro", nome="doc2")
    b.lancia("fissa", str(secondo / "doc.pdf"))
    codice, out = b.lancia("errori")
    esito("una copia ferma fissata dopo l'ultimo «fissa-errori», senza voci nell'insieme, si dice: DA LEGGERE",
          codice == 1 and "doc2: la copia ferma non ha voci nell'insieme" in b.rapporto(), out + b.rapporto()[-600:])

# ---- una correzione che non e' piu' fra le applicate: quella di una regola, il cui testo l'ha cambiato un'altra regola, si legge con la
# riga che cambia; se il suo prima e' tornato nel .md, o se l'hanno decisa una persona, i giudici o la tabella dei simboli, e' persa
with tempfile.TemporaryDirectory() as t:
    b = Banco(Path(t))
    doc = crea_documento(b.lavoro)
    # il nome della correzione, chi la firma, e la frase a cui toglie lo spazio prima del punto
    FIRMATE = {"fissa": ("regola fissa: spazio prima di una virgola o di un punto", "Una frase"), "generale": ("Regola generale: segno dopo una formula", "Tre frasi"),
               "persona": ("Anna Rossi", "hot-wire resta"), "giudici": ("giudici 3/3", "cosi' via"), "simboli": ("tabella dei simboli (Anna Rossi)", "segue la caduta")}
    (doc / "_raw" / "correzioni.json").write_text(json.dumps({"correzioni": [
        {"id": k, "prima": f"{frase} .", "dopo": f"{frase}.", "chi": chi} for k, (chi, frase) in FIRMATE.items()]}), encoding="utf-8")
    (doc / "_raw" / "correzioni-esito.json").write_text(json.dumps({"applicate": [*FIRMATE], "non_applicate": []}), encoding="utf-8")
    codice, out = b.lancia("fissa", str(doc / "doc.pdf"))
    b.cambia_programmi()
    visti = {}
    for k, adesso in (("fissa", "$^{1}$."), ("generale", "$^{1}$."), ("fissa", " ."), ("generale", " ."), ("persona", "$^{1}$."), ("giudici", "$^{1}$."),
                      ("simboli", "$^{1}$.")):
        frase = FIRMATE[k][1]
        esce, out_ = b.lancia("documenti", md=MD.replace(f"{frase}.", frase + adesso),
                              raw={"correzioni-esito.json": json.dumps({"applicate": [x for x in FIRMATE if x != k], "non_applicate": []})})
        visti[k, adesso] = (esce, ultima(out_), f"la correzione del registro {k} non e' piu' fra le applicate" in b.rapporto())
    esito("una correzione di una regola, fissa o generale, che non e' piu' fra le applicate e il cui prima non c'e' piu' nel .md da' DA LEGGERE, e il "
          "rapporto la nomina; con il prima che torna nel .md da' ROSSO, e cosi' una di una persona, dei giudici o della tabella dei simboli",
          codice == 0 and visti == {x: (1, "PROVE FISSE - DA LEGGERE", True) if x in (("fissa", "$^{1}$."), ("generale", "$^{1}$."))
                                    else (2, "PROVE FISSE - ROSSO", True) for x in visti}, out[-300:] + str(visti))

# ---- la sezione di un libro: si rigenera con --pagine e --nome, e i file di _raw portano il nome della sezione
with tempfile.TemporaryDirectory() as t:
    b = Banco(Path(t))
    libro = b.lavoro / "libro"
    (libro / "_raw").mkdir(parents=True)
    (libro / "libro.pdf").write_bytes(b"%PDF-1.4" + bytes([10]))
    (libro / "01-a.md").write_bytes(MD.encode("utf-8"))
    (libro / "_raw" / "mappa-01-a.json").write_text(json.dumps({"file": "01-a.md", "pagine": [4, 5, 6]}), encoding="utf-8")
    (libro / "_raw" / "stato-verifica-01-a.json").write_text(json.dumps(STATO), encoding="utf-8")
    (libro / "_raw" / "verifica-01-a.json").write_text(json.dumps({"punti": []}), encoding="utf-8")
    (libro / "_raw" / "correzioni-01-a.json").write_text(json.dumps({"correzioni": [
        {"id": "s1", "prima": "12,6 kg", "dopo": "12,5 kg"}]}), encoding="utf-8")
    (libro / "_raw" / "correzioni-esito-01-a.json").write_text(json.dumps({"applicate": ["s1"]}), encoding="utf-8")
    codice, out = b.lancia("fissa", str(libro / "libro.pdf") + ":01-a")
    lanci = [json.loads(r) for r in b.log.read_text(encoding="utf-8").splitlines()] if b.log.exists() else []
    rif_libro = b.prove / "documenti" / "libro" / "01-a" / "riferimento.json"
    esito("«fissa» di una sezione: la copia nella cartella della sezione, pdf2md con --pagine e --nome, verifica con "
          "--nome e --aggiorna",
          codice == 0 and rif_libro.exists() and [x["args"] for x in lanci] == [["--pagine", "5-7", "--nome", "01-a"],
                                                                                 ["--nome", "01-a", "--aggiorna", "--riapri"]],
          out + str(lanci))
    rif = json.loads(rif_libro.read_text(encoding="utf-8"))
    rif["programmi"] = "un'altra versione"
    rif_libro.write_text(json.dumps(rif), encoding="utf-8")
    codice, out = b.lancia("documenti", file="01-a.md", md=MD.replace("12,5 kg", "12,6 kg"))
    esito("nella sezione di un libro una correzione persa, nel registro con il nome della sezione, da' ROSSO",
          codice == 2 and "correzione del registro s1" in b.rapporto() and "| libro / 01-a | ROSSO |" in b.rapporto(),
          out + b.rapporto()[-500:])
    codice, out = b.lancia("documenti", file="01-a.md", md=MD.replace("Una frase.", "Una frase cambiata."))
    esito("nella sezione di un libro una riga cambiata da' DA LEGGERE", codice == 1 and "Una frase cambiata."
          in b.rapporto(), out)

# ---- una dichiarazione dei luoghi sbagliata e' una fermata: il comando, lanciato com'e', esce con 3
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "vuoti.json").write_text("{}", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(VERBATIMD_LUOGHI=str(Path(t) / "vuoti.json"), VERBATIMD_RADICE=str(Path(t) / "radice"),
               VERBATIMD_PROVE="prove-relative", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", str(QUI / "prove_fisse.py"), "documenti"], capture_output=True,
                       env=env)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una dichiarazione dei luoghi sbagliata ferma il comando con 3, la riga FERMATO e il messaggio dei luoghi",
          r.returncode == 3 and "PROVE FISSE - FERMATO: LUOGHI - " in out and "Traceback" not in out, out)

# ---- l'impronta dei programmi, e le due funzioni scritte di nuovo qui
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    for nome in ("a", "b"):
        (t / nome).mkdir()
        for f in [*QUI.glob("*.py"), QUI / "pagina_controllo.html"]:
            dati = f.read_bytes()
            (t / nome / f.name).write_bytes(dati.replace(b"\n", b"\r\n") if nome == "b" else dati)
    codice = FINTI + r'''
from pathlib import Path
import prove_fisse as PF, pdf2md, verifica
t = Path(sys.argv[2])
uno = PF.impronta_programmi(t / "a")
(t / "a" / "prova_luoghi.py").write_text("# una prova cambiata", encoding="utf-8")
prova = PF.impronta_programmi(t / "a")
altre = []
for nome in ("prova_errori.py", "pagina_controllo.html"):
    vero = (t / "a" / nome).read_bytes()
    (t / "a" / nome).write_bytes(vero + b"x")
    altre.append(PF.impronta_programmi(t / "a") != uno)
    (t / "a" / nome).write_bytes(vero)
(t / "a" / "banco.py").write_text("# un programma cambiato", encoding="utf-8")
md = t / "x.md"
md.write_bytes("riga ν".encode("utf-8") + bytes([13, 10]))
casi = ["giudici 3/3", "Regola fissa: spazio", "regola generale: x", "tabella dei simboli (Anna)", "Anna Rossi", "", None,
        "giudici", "tabella dei simboli"]
print(json.dumps({"fini": uno == PF.impronta_programmi(t / "b"), "prova": prova == uno,
                  "programma": PF.impronta_programmi(t / "a") != uno, "altre": altre,
                  "md": PF.impronta_md(md) == pdf2md.impronta_md(md),
                  "regola": [PF.chiuso_da_regola(c) for c in casi] == [verifica.chiuso_da_regola(c) for c in casi]}))
'''
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    (t / "vuoti.json").write_text("{}", encoding="utf-8")
    env.update(VERBATIMD_LUOGHI=str(t / "vuoti.json"), VERBATIMD_RADICE=str(t / "radice"))
    r = subprocess.run([sys.executable, "-I", "-B", "-c", codice, str(QUI), str(t)], capture_output=True, env=env)
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    esito("l'impronta dei programmi non cambia con le fini riga ne' con una prova, e cambia con un programma, con "
          "prova_errori.py e con la pagina del controllo",
          bool(visto) and visto["fini"] and visto["prova"] and visto["programma"] and visto["altre"] == [True, True],
          str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])
    esito("l'impronta del .md e il «chiuso da una regola» scritti qui danno quello di pdf2md e di verifica",
          bool(visto) and visto["md"] and visto["regola"], str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])

# ---- correzione_persa sulle righe vicine, che difflib mette nello stesso tratto
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    codice = FINTI + r'''
import prove_fisse as PF
c1 = {"prima": "12,6 kg", "dopo": "12,5 kg"}
resta = chr(10) * 2 + "Ancora 12,5 kg." + chr(10)   # il dopo resta altrove: la perdita non e' certa dal conteggio
passa = PF.correzione_persa(c1, "Il valore e' 12,5 kg." + chr(10) + "Riga due." + resta,
                            "Il valore e' 12,4 kg." + chr(10) + "Riga due, 12,5 kg." + resta)
due = PF.correzione_persa(c1, "Il valore e' 12,5 kg." + chr(10) + "Riga due." + resta,
                          "Il valore e' 12,5 g." + chr(10) + "Riga due, con 12,6 kg citati." + resta)
disfatta = PF.correzione_persa(c1, "Il valore e' 12,5 kg." + chr(10) + "Riga due." + resta,
                               "Il valore e' 12,6 kg." + chr(10) + "Riga due, cambiata." + resta)
spezzata = PF.correzione_persa(c1, "Il valore e' 12,5 kg." + resta,
                               "Il valore" + chr(10) + "e' 12,6 kg." + resta)
c_capo = {"prima": "fine." + chr(10) + "Inizio", "dopo": "fine." + chr(10) * 2 + "Inizio"}
altra = "Altra fine." + chr(10) * 2 + "Inizio." + chr(10)
a_capo = PF.correzione_persa(c_capo, "Prima fine." + chr(10) * 2 + "Inizio dopo." + chr(10) + altra,
                             "Prima fine." + chr(10) + "Inizio dopo." + chr(10) + altra)
a_capo_sparito = PF.correzione_persa(c_capo, "Prima fine." + chr(10) * 2 + "Inizio dopo." + chr(10),
                                     "Prima fine." + chr(10) + "Inizio dopo." + chr(10))
sparito = PF.correzione_persa(c1, "Il valore e' 12,5 kg." + chr(10), "Il valore e' 12,4 kg." + chr(10))
c_int = {"prima": "12,6", "dopo": "12,5", "intorno": "misurato e' 12,6 kg con un erore"}
rif_int = "Il 12,6 sta qui. Il valore misurato e' 12,5 kg con un erore di 3." + chr(10)
intorno_altrove = PF.correzione_persa(c_int, rif_int,
                                      rif_int + chr(10) + "Nota: misurato e' 12,6 kg con un erore." + chr(10))
intorno_altrove_cambiato = PF.correzione_persa(c_int, rif_int + "Il 12,5 resta." + chr(10),
                                               rif_int.replace("erore", "errore") + "Il 12,5 resta." + chr(10)
                                               + "Citazione: misurato e' 12,6 kg con un erore." + chr(10))
resta_int = "Il 12,5 resta." + chr(10)
intorno_disfatto = PF.correzione_persa(c_int, rif_int + resta_int, rif_int.replace("12,5 kg", "12,6 kg") + resta_int)
intorno_accanto = PF.correzione_persa(c_int, rif_int + resta_int, rif_int.replace("erore", "errore")
                                      + "Citazione: misurato e' 12,6 kg con un erore." + chr(10) + resta_int)
print(json.dumps({"due": due, "disfatta": disfatta, "spezzata": spezzata, "a_capo": a_capo,
                  "a_capo_sparito": a_capo_sparito, "sparito": sparito,
                  "intorno_altrove": intorno_altrove, "intorno_disfatto": intorno_disfatto,
                  "intorno_altrove_cambiato": intorno_altrove_cambiato, "intorno_accanto": intorno_accanto,
                  "passa": passa}))
'''
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    (t / "vuoti.json").write_text("{}", encoding="utf-8")
    env.update(VERBATIMD_LUOGHI=str(t / "vuoti.json"), VERBATIMD_RADICE=str(t / "radice"), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", codice, str(QUI)], capture_output=True, env=env)
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    dettaglio = str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:]
    esito("due righe vicine che cambiano insieme: il dopo che esce da una e il prima che compare nell'altra sono DA "
          "LEGGERE, con le due ragioni e non quella della riga tornata com'era",
          bool(visto) and visto["due"][0] is None and "esce da una riga" in (visto["due"][1] or "")
          and "rientra in una riga" in (visto["due"][1] or "") and "torna com'era" not in (visto["due"][1] or ""),
          dettaglio)
    esito("due righe vicine che cambiano insieme: la riga con la correzione disfatta, con il dopo che resta altrove, "
          "e' DA LEGGERE",
          bool(visto) and visto["disfatta"][0] is None
          and "torna com'era prima della correzione" in (visto["disfatta"][1] or ""), dettaglio)
    esito("una riga che diventa due, con la correzione disfatta e il dopo che resta altrove, e' DA LEGGERE",
          bool(visto) and visto["spezzata"][0] is None and bool(visto["spezzata"][1]), dettaglio)
    esito("una correzione che va a capo, persa fra righe che non cambiano, e' DA LEGGERE, con la correzione nominata",
          bool(visto) and visto["a_capo"][0] is None and bool(visto["a_capo"][1]), dettaglio)
    esito("una correzione che va a capo il cui dopo non c'e' piu' in tutto il .md e' ROSSO",
          bool(visto) and visto["a_capo_sparito"][0] == "il «dopo» non c'e' piu' nel .md", dettaglio)
    esito("il tratto intorno non corretto che compare altrove, con quello corretto al suo posto, non e' ROSSO",
          bool(visto) and visto["intorno_altrove"][0] is None
          and "rientra in una riga" in (visto["intorno_altrove"][1] or ""), dettaglio)
    esito("il tratto intorno non corretto che compare altrove, con quello corretto cambiato al suo posto, e' DA "
          "LEGGERE e non ROSSO",
          bool(visto) and visto["intorno_altrove_cambiato"][0] is None
          and "il tratto intorno com'era prima della correzione compare" in (visto["intorno_altrove_cambiato"][1] or "")
          and "torna com'era" not in (visto["intorno_altrove_cambiato"][1] or ""), dettaglio)
    esito("il tratto intorno che torna non corretto non dice il posto: DA LEGGERE, con il testo tornato com'era",
          bool(visto) and visto["intorno_disfatto"][0] is None
          and "torna com'era prima della correzione" in (visto["intorno_disfatto"][1] or "")
          and "compare nel .md" in (visto["intorno_disfatto"][1] or ""), dettaglio)
    esito("il tratto intorno non corretto nella riga accanto a quella cambiata e' DA LEGGERE, non ROSSO",
          bool(visto) and visto["intorno_accanto"][0] is None and bool(visto["intorno_accanto"][1]), dettaglio)
    esito("un dopo che passa da una riga all'altra di righe vicine che cambiano insieme esce dalla sua riga: DA "
          "LEGGERE",
          bool(visto) and visto["passa"][0] is None and "esce da una riga" in (visto["passa"][1] or ""), dettaglio)
    esito("una correzione il cui dopo non c'e' piu' in tutto il .md e' persa di certo: ROSSO",
          bool(visto) and visto["sparito"][0] == "il «dopo» non c'e' piu' nel .md", dettaglio)

print(f"PROVE DI PROVE_FISSE: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if ESITI and all(ESITI) else 1)

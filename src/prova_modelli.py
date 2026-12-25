#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di modelli.py: quali modelli si accettano, come arrivano nei mandati, e chi risponde.

Perche' esiste. Se la scelta non arriva ai mandati, o arriva a un mandato solo, le pagine le legge un modello che nessuno ha
scelto, e niente lo dice; se la prova di chi risponde da' per buono un altro nome, lo stesso; se rifiuta quello giusto, il lavoro
non parte piu'. Le risposte dei sub-agent le scrive la prova, nelle forme che un modello usa per dire il suo nome.

Che cosa prova: i nomi, scritti in ogni modo; che cosa si rifiuta, con la sua ragione, e che cosa si accetta con un avviso; che nel
mandato cambiano le sole righe del modello e dell'effort; che i mandati che escono con i programmi portano gia' la coppia proposta, e
che ognuno prende una delle due scelte; che senza una scelta non parte niente; la prova che riesce, quella che si aspetta, quella a cui
un modello non risponde, quella a cui ne risponde un altro, una volta e due; che si rifa' quando la scelta o i mandati cambiano, anche
mentre si aspetta; l'avviso per un Claude Code che non conosce i modelli scelti.

Che cosa non prova: che una sessione di Claude Code lanci davvero il modello del mandato: lo dice la prova di chi risponde, ogni volta.

Uso:  python -I prova_modelli.py        esce con 1 se una prova non passa
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import time
import types
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import modelli as M  # noqa: E402

ESITI = []
TEMP = tempfile.TemporaryDirectory()
T = Path(TEMP.name).resolve()
VERI, SCELTA_VERA = M.AGENTI, M.FILE
os.environ.pop("AI_AGENT", None)
SONNET, OPUS = M.PROPOSTA["giudici"], M.PROPOSTA["secondo"]


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[-1500:], flush=True)


def rifiuto(funzione, *a):
    try:
        return f"accettato: {funzione(*a)}"
    except ValueError as e:
        return f"NO {e}"


# ---- i nomi
FORME = {"claude-opus-5-6": ("opus", (5, 6)), "Opus 5.6": ("opus", (5, 6)), "Opus 5,6": ("opus", (5, 6)), "opus 5, in fretta": ("opus", (5, 0)), "Haiku 5.5 (claude-haiku-5-5)": ("haiku", (5, 5)),
         "claude-3-5-sonnet-20241022": ("sonnet", (3, 5)), "claude-3-opus-20240229": ("opus", (3, 0)), "claude-opus-6": ("opus", (6, 0)),
         "claude-opus-6-20270101": ("opus", (6, 0)), "claude-haiku-4-5-20251001": ("haiku", (4, 5)), "claude-sonnet-5-6[1m]": ("sonnet", (5, 6)),
         "us.anthropic.claude-sonnet-5-6-v1:0": ("sonnet", (5, 6)), "sonnet": None, "claude-sonnet": None, "un-altro": None, "non lo so": None}
esito("la famiglia e la versione si leggono da un nome comunque scritto, e una data non e' una versione",
      {k: M.famiglia(k) for k in FORME} == FORME, {k: M.famiglia(k) for k in FORME if M.famiglia(k) != FORME[k]})
INTERI = {"Sonnet 5.6": "claude-sonnet-5-6", "Sonnet 5,6": "claude-sonnet-5-6", "sonnet-5-6": "claude-sonnet-5-6", "claude-sonnet-5.6": "claude-sonnet-5-6", " claude-opus-5-6 ": "claude-opus-5-6",
          "Claude Opus 6": "claude-opus-6", "claude-sonnet-5-6[1m]": "claude-sonnet-5-6[1m]", "us.anthropic.claude-sonnet-5-6-v1:0": "us.anthropic.claude-sonnet-5-6-v1:0",
          "un-altro": "un-altro"}
esito("un nome detto a parole diventa quello intero, e uno gia' intero resta com'e'",
      {k: M.nome_intero(k) for k in INTERI} == INTERI, {k: M.nome_intero(k) for k in INTERI if M.nome_intero(k) != INTERI[k]})
esito("due nomi dicono lo stesso modello per la famiglia e la versione, o per come sono scritti dove non le portano",
      M.stesso("claude-opus-5-6", "Opus 5.6") and M.stesso("claude-opus-5-6", "claude-opus-5-6-20261001") and M.stesso("Un-Altro", "un-altro")
      and not M.stesso("claude-opus-5-6", "Opus 5.5") and not M.stesso("claude-opus-5-6", "claude-sonnet-5-6") and not M.stesso("un-altro", "Opus 5.6"))

# ---- che cosa si accetta
NO = {("claude-haiku-5-5", "high"): "NO Haiku 5.5 sta sotto il minimo, che è Sonnet 5.6 a effort medium", ("claude-sonnet-5-5", "max"): "Sonnet 5.5 sta sotto il minimo",
      ("claude-3-5-sonnet-20241022", "high"): "Sonnet 3.5 sta sotto", ("claude-sonnet-5-6", "low"): "l'effort low sta sotto il minimo", ("sonnet", "medium"): "non dice la versione",
      ("claude-opus", "medium"): "non dice la versione", ("inherit", "medium"): "non dice la versione", ("claude-opus-5-6", "tanto"): "non è un effort: sono low, medium",
      ("due parole", "medium"): "non è il nome di un modello", ("x\nname: altro", "medium"): "non è il nome di un modello"}
detti = {k: rifiuto(M.valuta, *k) for k in NO}
esito("cio' che sta sotto il minimo, un nome senza versione, un effort che non c'e' e cio' che non e' un nome si rifiutano, ognuno con la sua ragione; di un modello sotto il "
      "minimo si dice quello, e il minimo", all(detti[k].startswith("NO ") and NO[k] in detti[k] for k in NO) and detti["claude-haiku-5-5", "high"] == NO["claude-haiku-5-5", "high"], detti)
SI = {("Sonnet 5.6", "medio"): (SONNET, 0), ("claude-opus-5-6", "HIGH"): (["claude-opus-5-6", "high"], 0), ("opus 5.5", "massimo"): (["claude-opus-5-5", "max"], 0),
      ("claude-fable-5-2", "medium"): (["claude-fable-5-2", "medium"], 1), ("claude-haiku-6", "medium"): (["claude-haiku-6", "medium"], 1),
      ("claude-sonnet-6-1", "medium"): (["claude-sonnet-6-1", "medium"], 1), ("un-altro", "medium"): (["un-altro", "medium"], 1)}
detti = {k: M.valuta(*k) for k in SI}
esito("i modelli misurati si accettano senza dire niente, anche con l'effort in italiano; uno che non e' stato misurato si accetta con un avviso",
      all((detti[k][0], len(detti[k][1])) == SI[k] for k in SI) and "claude-fable-5-2 non è fra i modelli misurati" in detti["claude-fable-5-2", "medium"][1][0], detti)

# ---- i mandati
MANDATO = "---\nname: {}\ndescription: \"Un lettore: legge, e basta.\"\ntools: Read, Write\n{}---\n\nLeggi.\n\nmodel: questa riga e' del corpo\n---\n"


def cartella_nuova(nome, dentro="model: sonnet\neffort: low\n"):
    """Una postazione: i tre mandati, il file della scelta che ancora non c'e', e la cartella di controllo dei documenti."""
    M.AGENTI, M.FILE = T / nome / "agents", T / nome / "modelli.json"
    M.AGENTI.mkdir(parents=True)
    for a, _ in M._tutti():
        (M.AGENTI / f"{a}.md").write_bytes(MANDATO.format(a, dentro if a != "giudice" else "").encode("utf-8"))
    return T / nome / "_controllo"


cartella_nuova("mandati")
scelta, avvisi = M.scegli(SONNET, ["Opus 5.6", "alto"])
scritti = {a: (M.AGENTI / f"{a}.md").read_bytes().decode("utf-8") for a, _ in M._tutti()}
attesi = {a: MANDATO.format(a, "model: claude-sonnet-5-6\neffort: medium\n" if a != "rilettura-2" else "model: claude-opus-5-6\neffort: high\n") for a in scritti}
esito("la prima scelta va ai giudici e al primo lettore, la seconda al secondo; nel mandato cambiano le sole righe del modello e dell'effort, e dove "
      "mancavano ci sono", scritti == attesi and avvisi == [] and M.leggi()["secondo"] == ["claude-opus-5-6", "high"] and M.nel_mandato("rilettura-2") == "claude-opus-5-6"
      and M.nel_mandato("che-non-c-e") == "" and not list(M.AGENTI.glob("*.tmp")), scritti)
prima = {f.name: f.read_bytes() for f in M.AGENTI.iterdir()} | {"scelta": M.FILE.read_bytes()}
rifiutate = [rifiuto(M.scegli, *x) for x in ((["claude-opus-5-6", "medium"], None), (None, ["claude-sonnet-5-6", "max"]), (["claude-haiku-5-5", "medium"], None))]
esito("due volte lo stesso modello, anche con un altro effort, si rifiuta, e una scelta rifiutata non cambia niente",
      "devono essere diversi" in rifiutate[0] and "devono essere diversi" in rifiutate[1] and "sotto il minimo" in rifiutate[2]
      and prima == {f.name: f.read_bytes() for f in M.AGENTI.iterdir()} | {"scelta": M.FILE.read_bytes()}, rifiutate)
M.scegli(["claude-fable-5-2", "medium"], None)
esito("chi cambia una scelta sola tiene l'altra", M.leggi()["giudici"] == ["claude-fable-5-2", "medium"] and M.leggi()["secondo"] == ["claude-opus-5-6", "high"], M.leggi())
righe_crlf = MANDATO.format("x", "model: sonnet\n").replace("\n", "\r\n")
esito("un mandato con la fine riga di Windows la tiene, e un file senza la testa di un mandato si rifiuta",
      M.con_il_modello(righe_crlf, *OPUS) == MANDATO.format("x", "model: claude-opus-5-6\neffort: medium\n").replace("\n", "\r\n")
      and "testa di un mandato" in rifiuto(M.con_il_modello, "Leggi.\n", *OPUS), M.con_il_modello(righe_crlf, *OPUS))
if VERI.is_dir() and not SCELTA_VERA.exists():
    # dove la persona ha gia' scelto i mandati portano la sua coppia, che puo' essere un'altra: qui si guarda cio' che esce con i programmi
    esito("ogni mandato prende una delle due scelte: uno che nessuna delle due nomina girerebbe con il modello della sessione",
          sorted(f.stem for f in VERI.glob("*.md")) == sorted(a for a, _ in M._tutti()), sorted(f.name for f in VERI.glob("*.md")))
    dei_veri = {a: M.con_il_modello(t, *M.PROPOSTA[r]) == t for a, r in M._tutti() for t in [(VERI / f"{a}.md").read_bytes().decode("utf-8")]}
    esito("i mandati che escono con i programmi portano gia' la coppia proposta: chi la accetta non cambia nessun file", all(dei_veri.values()), dei_veri)
rotte, buona = {}, {"giudici": SONNET, "secondo": OPUS}
for nome, testo in (("non e' JSON", "{"), ("manca una scelta", json.dumps({"giudici": SONNET})), ("sotto il minimo", json.dumps({"giudici": ["claude-haiku-5-5", "medium"], "secondo": OPUS})),
                    ("due uguali", json.dumps({"giudici": OPUS, "secondo": OPUS})), ("una lista", "[1]"), ("la prova a meta'", json.dumps({**buona, "prova": {"giro": 1}})),
                    ("la prova non e' una prova", json.dumps({**buona, "prova": "x"})), ("la prova di un altro tipo", json.dumps({**buona, "prova": {"cartella": 3, "sigla": "a"}})),
                    ("il giro della prova", json.dumps({**buona, "prova": {"cartella": "c", "sigla": "a", "giro": "x"}})), ("quando ha risposto", json.dumps({**buona, "provati": 5}))):
    M.FILE.write_text(testo, encoding="utf-8")
    rotte[nome] = M.leggi()
esito("una scelta che non si legge, tutta o in una sua parte, o scritta a mano sotto il minimo, vale come nessuna: si chiede di nuovo", all(v is None for v in rotte.values()), rotte)
M.FILE.write_text(json.dumps({"giudici": ["Sonnet 5.6", "medio"], "secondo": ["claude-opus-5-6", "ALTO"]}), encoding="utf-8")
a_mano = M.leggi()
M.scrivi_mandati(a_mano)
esito("una scelta scritta a mano arriva ai mandati nella forma che il programma le da': il nome intero e l'effort come Claude Code lo vuole",
      a_mano == {"giudici": SONNET, "secondo": ["claude-opus-5-6", "high"]} and "model: claude-sonnet-5-6\neffort: medium\n" in (M.AGENTI / "giudice.md").read_text(encoding="utf-8")
      and "model: claude-opus-5-6\neffort: high\n" in (M.AGENTI / "rilettura-2.md").read_text(encoding="utf-8"), a_mano)

# ---- la prova di chi risponde
GO, RILANCIO = '"py" -I -B "go.py"', '"py" -I -B "go.py" avanti --rinomina'


def pronti(controllo):
    return M.pronti(controllo, GO, RILANCIO, attesa=0, pausa=0)


def rispondono(**detti):
    """I sub-agent scrivono con quale modello girano, ognuno dove il suo file gli dice."""
    prova = M.leggi()["prova"]
    for a, _ in M._tutti():
        testo = M._file_della_prova(prova, a, "md").read_text(encoding="utf-8")
        f = M._file_della_prova(prova, a, "txt")
        assert f"`{f}`" in testo
        if a.replace("-", "_") in detti:
            f.write_text(detti[a.replace("-", "_")], encoding="utf-8")


controllo = cartella_nuova("prova")
senza, _ = pronti(controllo)
esito("senza una scelta non parte niente: la riga porta la domanda per la persona e il comando con la coppia proposta, e il rilancio resta quello di chi ha lanciato",
      len(senza) == 2 and senza[0].startswith("SERVE modelli - ") and "«Le pagine le leggono due modelli diversi" in senza[0]
      and "sono i due modelli con cui VerbatiMD è stato provato" in senza[0] and "misurato" not in senza[0]
      and f"{GO} modelli --giudici claude-sonnet-5-6 medium --secondo claude-opus-5-6 medium" in senza[0] and senza[1] == f"POI - fatto cio' che SERVE, rilancia in background: {RILANCIO}"
      and M.riga(GO) == "" and not controllo.exists(), senza)
M.scegli(SONNET, OPUS)
chiede, _ = pronti(controllo)
esito("scelti i modelli si chiede ai tre sub-agent con quale girano, ognuno con il suo file, e la riga dei modelli in vigore dice come si cambiano",
      len(chiede) == 2 and chiede[0].startswith("SERVE prova - lancia in background un sub-agent per ognuno di questi 3 file") and all(
          f"\n  {a}: {M._file_della_prova(M.leggi()['prova'], a, 'md')}" in chiede[0] for a, _ in M._tutti()) and chiede[1].endswith(RILANCIO)
      and M.riga(GO) == "GO - modelli: giudici e primo lettore claude-sonnet-5-6 (effort medium), secondo lettore claude-opus-5-6 (effort medium); si cambiano con: "
      f"{GO} modelli --giudici <modello> <effort> --secondo <modello> <effort>", (chiede, M.riga(GO)))
rispondono(giudice="=== MODELLO claude-sonnet-5-6\n", rilettura="\ufeff=== MODELLO: `Sonnet 5.6 (claude-sonnet-5-6)`\n", rilettura_2="Opus 5.6")
vanno, poi = pronti(controllo), pronti(controllo)
esito("quando rispondono i modelli scelti, comunque dicano il loro nome, il lavoro parte, la prova non si ripete e i suoi file se ne vanno",
      vanno == poi == ([], []) and M.leggi()["provati"] and M.leggi()["prova"] is None and list((controllo / "prova-modelli").iterdir()) == [], (vanno, poi, M.leggi()))
M.scegli(SONNET, OPUS)
uguale = pronti(controllo)
(M.AGENTI / "rilettura-2.md").write_bytes(MANDATO.format("rilettura-2", "model: opus\n").encode("utf-8"))
aggiornati, _ = pronti(controllo)
esito("ridire la stessa scelta non rifa' la prova; un aggiornamento che riporta un mandato com'era si', e il mandato riprende la scelta",
      uguale == ([], []) and aggiornati[0].startswith("SERVE prova - ") and M.nel_mandato("rilettura-2") == "claude-opus-5-6", (uguale, aggiornati))

# un altro modello al posto di quello scelto: una volta puo' essere la sessione che non ha ancora i mandati nuovi
rispondono(giudice="=== MODELLO claude-sonnet-5-6", rilettura="=== MODELLO claude-sonnet-5-6", rilettura_2="=== MODELLO Opus 5.5")
prima_sigla = M.leggi()["prova"]["sigla"]
una, _ = pronti(controllo)
seconda_sigla = M.leggi()["prova"]["sigla"]
rispondono(giudice="=== MODELLO claude-sonnet-5-6", rilettura="=== MODELLO claude-sonnet-5-6", rilettura_2="=== MODELLO Opus 5.5")
due, _ = pronti(controllo)
tre, _ = pronti(controllo)
esito("se risponde un altro modello la prova si rifa' una volta da se', con file nuovi; la seconda si dice alla persona di riaprire la sessione, con come si cambia "
      "e come si va avanti lo stesso; e il rilancio la rifa' da capo",
      una[0].startswith("SERVE prova - al posto di claude-opus-5-6 ha risposto Opus 5.5") and prima_sigla != seconda_sigla
      and due[0].startswith("SERVE modelli - al posto di claude-opus-5-6 ha risposto Opus 5.5") and "riaprirla in questa cartella" in due[0]
      and f"{GO} modelli --accetta" in due[0] and tre[0].startswith("SERVE prova - lancia in background"), (una, due, tre))
rispondono(giudice="=== MODELLO claude-sonnet-5-6", rilettura="=== MODELLO claude-sonnet-5-6")
tarda, _ = pronti(controllo)
rispondono(giudice="=== MODELLO claude-sonnet-5-6", rilettura="=== MODELLO claude-sonnet-5-6")
muto, _ = pronti(controllo)
esito("a un modello che non risponde la prova si rifa' una volta, perche' puo' aver tardato; poi si nomina alla persona, con le ragioni possibili e il comando per "
      "cambiarlo, e il lavoro non parte",
      tarda[0].startswith("SERVE prova - claude-opus-5-6 non ha risposto alla prova, e la prova si rifa' una volta; lancia") and muto[0].startswith("SERVE modelli - claude-opus-5-6 non ha risposto alla prova") and "claude-sonnet-5-6 non ha" not in muto[0]
      and "--secondo claude-opus-5-6 medium" in muto[0] and not M.leggi().get("provati"), (tarda, muto))
pronti(controllo)
rispondono(giudice="=== MODELLO claude-sonnet-5-6", rilettura="=== MODELLO claude-sonnet-5-6", rilettura_2="=== MODELLO non lo so")
esito("un sub-agent che risponde e non sa dire con quale modello gira non ferma il lavoro: lo dice un avviso",
      (lambda r: r[0] == [] and len(r[1]) == 1 and r[1][0].startswith("claude-opus-5-6 ha risposto alla prova, ma non ha saputo dire"))(pronti(controllo)) and M.leggi()["provati"], M.leggi())
(M.AGENTI / "giudice.md").unlink()
manca, _ = pronti(controllo)
esito("un mandato che manca ferma il lavoro e si dice, e chiude la riga del rilancio, che aspetta che sia a posto", len(manca) == 2 and manca[0].startswith("ERRORE - i modelli scelti non arrivano ai sub-agent")
      and "giudice.md" in manca[0] and manca[1] == f"POI - quando l'ERRORE e' sistemato, e non prima, rilancia in background: {RILANCIO}", manca)


def mentre_si_aspetta(controllo, che_cosa):
    """pronti() con che_cosa che accade alla prima attesa: l'orologio e' quello del solo modulo modelli."""
    attese = []

    def dormi(_secondi):
        attese.append(1)
        if len(attese) == 1:
            che_cosa()
    M.time = types.SimpleNamespace(sleep=dormi, monotonic=time.monotonic, strftime=time.strftime)
    try:
        return M.pronti(controllo, GO, RILANCIO, attesa=2, pausa=0), len(attese)
    finally:
        M.time = time


controllo = cartella_nuova("attesa")
M.scegli(SONNET, OPUS)
pronti(controllo)
arrivate, attese = mentre_si_aspetta(controllo, lambda: rispondono(giudice="Sonnet 5.6", rilettura="Sonnet 5.6", rilettura_2="Opus 5.6"))
esito("chi non ha ancora risposto si aspetta, e la prova non si rifa'", arrivate == ([], []) and attese >= 1 and M.leggi()["provati"], (arrivate, attese))
M.scegli(SONNET, ["claude-opus-5-5", "high"])
pronti(controllo)
vecchia = M.leggi()["prova"]


def cambia_idea():
    rispondono(giudice="Sonnet 5.6", rilettura="Sonnet 5.6", rilettura_2="Opus 5.5")
    M.scegli(None, OPUS)


cambiata, _ = mentre_si_aspetta(controllo, cambia_idea)
esito("se la persona cambia i modelli mentre si aspetta chi risponde vale la scelta nuova, nel suo file e nei mandati, con una prova sua",
      "".join(cambiata[0]).startswith("SERVE prova - lancia in background") and M.leggi()["secondo"] == OPUS and not M.leggi()["provati"] and M.nel_mandato("rilettura-2") == "claude-opus-5-6"
      and (M.leggi()["prova"] or vecchia)["sigla"] != vecchia["sigla"] and not M._file_della_prova(vecchia, "giudice", "md").exists(), (cambiata, M.leggi()))


# ---- go.py modelli
def comanda(*a):
    uscita = io.StringIO()
    with contextlib.redirect_stdout(uscita):
        rc = M.comanda(*a)
    return rc, uscita.getvalue()


controllo = cartella_nuova("comando")
detti = [comanda(None, None, False), comanda(None, None, True), comanda(["claude-haiku-5-5", "medium"], None, False), comanda(["claude-fable-5-2", "medio"], None, False),
         comanda(None, None, False), comanda(None, None, True), comanda(None, None, False)]
esito("go.py modelli dice la scelta, la scrive con i suoi avvisi, rifiuta con la ragione, e con --accetta la persona fa a meno della prova",
      [x[0] for x in detti] == [0, 1, 1, 0, 0, 0, 0] and "non ancora scelti" in detti[0][1] and "niente da accettare" in detti[1][1] and "MODELLI - niente cambiato: Haiku 5.5" in detti[2][1]
      and "MODELLI - scelti: giudici e primo lettore claude-fable-5-2 (effort medium), secondo lettore claude-opus-5-6 (effort medium)" in detti[3][1] and "AVVISO - claude-fable-5-2 non è fra" in detti[3][1]
      and "la prova di chi risponde" in detti[4][1] and "accettati senza la prova" in detti[5][1] and "la prova" not in detti[6][1] and pronti(controllo) == ([], []), detti)
insieme = [comanda(None, ["claude-fable-5-3", "alto"], True), comanda(["claude-haiku-5-5", "medium"], None, True)]
esito("--accetta con dei modelli nello stesso comando accetta quelli, con i loro avvisi, e non quelli di prima; se uno si rifiuta non cambia niente",
      [x[0] for x in insieme] == [0, 1] and "accettati senza la prova, come la persona ha detto: giudici e primo lettore claude-fable-5-2 (effort medium), secondo lettore claude-fable-5-3 (effort high)" in insieme[0][1]
      and "AVVISO - claude-fable-5-3 non è fra" in insieme[0][1] and "MODELLI - niente cambiato: Haiku 5.5" in insieme[1][1] and M.leggi()["secondo"] == ["claude-fable-5-3", "high"]
      and M.leggi()["provati"] and M.nel_mandato("rilettura-2") == "claude-fable-5-3", insieme)

# ---- un Claude Code che non conosce ancora i modelli
os.environ["AI_AGENT"] = "claude-code_2-1-318_agent"
vecchio, chiesto = M.claude_code_vecchio(M.PROPOSTA), M._domanda(GO)
os.environ["AI_AGENT"] = "claude-code_2-1-357_agent"
nuovo = M.claude_code_vecchio(M.PROPOSTA)
os.environ["AI_AGENT"] = "un-altro-agente"
ignoto = M.claude_code_vecchio(M.PROPOSTA)
del os.environ["AI_AGENT"]
esito("una sessione di un Claude Code che non conosce ancora i modelli scelti si dice, con la versione che serve e come si aggiorna; di una che li conosce, o di cui non si sa, niente",
      "Claude Code 2.1.318, e per Sonnet 5.6 e Opus 5.6 serve la 2.1.354" in vecchio and "claude update" in chiesto and "winget upgrade Anthropic.ClaudeCode" in chiesto and nuovo == ignoto == "" and M.claude_code_vecchio(M.PROPOSTA) == "", vecchio)

print(f"PROVE DEI MODELLI: {sum(ESITI)} su {len(ESITI)} passate", flush=True)
TEMP.cleanup()
sys.exit(0 if all(ESITI) else 1)

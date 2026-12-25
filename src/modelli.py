#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""modelli.py - quali modelli leggono le pagine: chi usa li sceglie una volta, e i mandati dei sub-agent li portano.

Perche' esiste. I ritagli e le pagine li leggono dei sub-agent, e con quale modello girano lo dice il mandato di ognuno, in
.claude/agents/. Un mandato che non lo dice lo prende dalla sessione, e la stessa pagina la leggerebbero modelli diversi secondo
chi lancia; uno che dice solo «sonnet» cambia versione con Claude Code. Qui il modello si sceglie con la sua versione e il suo
effort, e resta quello finche' non si cambia.

Due scelte per tre mandati: la prima e' dei giudici e del primo lettore, la seconda del secondo lettore. Sono due modelli diversi,
perche' due lettori dello stesso modello perdono gli stessi errori. Sotto il minimo, Sonnet 5.6 a effort medium, non si scende; un
modello che non e' fra i MISURATI si accetta, e si dice che quanti errori vede non si sa.

La prova. Prima che il lavoro parta, ogni sub-agent scrive con quale modello gira. Un nome sbagliato, un modello che l'account non
puo' usare, una sessione che tiene i mandati di prima si scoprono cosi' con la persona davanti, e non di notte, quando le letture
non arrivano. La prova si rifa' quando la scelta cambia, e quando un aggiornamento dei programmi riporta i mandati com'erano.

La scelta sta in modelli.json, accanto ai programmi, come i luoghi: e' di una postazione. Se il file manca, o dentro c'e' qualcosa
che non si legge, i modelli si chiedono di nuovo.

Si usa da go.py: go.py avanti chiede la scelta e fa fare la prova, go.py modelli la scrive.
"""
import json
import os
import re
import secrets
import sys
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import persona  # noqa: E402

FILE = QUI / "modelli.json"
AGENTI = QUI.parent / ".claude" / "agents"
# i mandati che portano ognuna delle due scelte
RUOLI = {"giudici": ("giudice", "rilettura"), "secondo": ("rilettura-2",)}
DETTI = {"giudici": "giudici e primo lettore", "secondo": "secondo lettore"}
# cio' che si propone a chi sceglie, ed e' gia' nei mandati che escono con i programmi
PROPOSTA = {"giudici": ["claude-sonnet-5-6", "medium"], "secondo": ["claude-opus-5-6", "medium"]}
MISURATI = (("sonnet", (5, 6)), ("opus", (5, 6)), ("opus", (5, 5)))
# di una famiglia, l'ultima versione che sta sotto il minimo
SOTTO = {"haiku": (5, 5), "sonnet": (5, 5)}
EFFORT = ("low", "medium", "high", "xhigh", "max")
EFFORT_MINIMO = "medium"
A_PAROLE = {"basso": "low", "medio": "medium", "alto": "high", "massimo": "max"}
# i nomi che non dicono una versione
SENZA_VERSIONE = ("inherit", "default", "best")
# da quale Claude Code una versione dei modelli gira con tutto il suo contesto
CLAUDE_CODE = {(5, 6): (2, 1, 354)}
# quanti secondi si aspetta chi dice con quale modello gira, ognuna delle due volte: di solito ne bastano quindici
ATTESA_PROVA = 90.0

PROVA = """# La prova del modello

Prima che il lavoro parta si controlla con quale modello giri. Non ci sono immagini da aprire, né testi da rileggere.

Con lo strumento Write scrivi nel file `{risposta}` questa riga sola, con il nome intero del modello con cui giri al posto delle parole fra «<>». Lo dice il tuo contesto, dove descrive l'ambiente; se non lo dice, scrivi `non lo so`: non indovinarlo.

=== MODELLO <nome intero del modello>

Rispondi solo: «finito».
"""


# ---------------------------------------------------------------- i nomi

def famiglia(detto: str) -> tuple[str, tuple[int, int]] | None:
    """La famiglia e la versione che un nome porta, comunque sia scritto: «claude-opus-5-6», «Opus 5.6», «Opus 5,6»,
    «claude-3-5-sonnet» e la sua data. None se non le porta tutte e due."""
    versione = r"(\d{1,2})(?!\d)(?:[\s.,_-](\d{1,2})(?!\d))?"
    m = re.search(rf"(haiku|sonnet|opus|fable)[\s._-]*{versione}", detto, re.I)
    if m:
        return m[1].lower(), (int(m[2]), int(m[3] or 0))
    m = re.search(rf"(?<!\d){versione}[\s._-]+(haiku|sonnet|opus|fable)", detto, re.I)
    return (m[3].lower(), (int(m[1]), int(m[2] or 0))) if m else None


def a_parole(f: tuple[str, tuple[int, int]]) -> str:
    return f"{f[0].capitalize()} {f[1][0]}" + (f".{f[1][1]}" if f[1][1] else "")


def nome_intero(detto: str) -> str:
    """Il nome da scrivere nel mandato: «Sonnet 5.6» e «sonnet-5-6» sono «claude-sonnet-5-6». Un nome gia' intero resta com'e',
    anche con cio' che un altro fornitore gli mette intorno."""
    detto = detto.strip()
    f = famiglia(detto)
    if f is None or re.fullmatch(r"(?:[\w.:/@-]*[./@])?claude-(?!.*\d\.\d)[\w.:/@\[\]-]+", detto):
        return detto
    return f"claude-{f[0]}-{f[1][0]}" + (f"-{f[1][1]}" if f[1][1] else "")


def stesso(uno: str, altro: str) -> bool:
    """Se due nomi dicono lo stesso modello: la famiglia e la versione, o il nome com'e' scritto dove uno dei due non le porta."""
    f, g = famiglia(uno), famiglia(altro)
    return f == g if f and g else uno.strip().lower() == altro.strip().lower()


def valuta(modello: str, effort: str) -> tuple[list[str], list[str]]:
    """La scelta com'e' da scrivere, il nome e l'effort, e gli avvisi; ValueError, con la ragione, se non si accetta."""
    detto = effort.strip().lower()
    livello = A_PAROLE.get(detto, detto)
    if livello not in EFFORT:
        raise ValueError(f"«{effort}» non è un effort: sono {', '.join(EFFORT)}")
    nome, f = nome_intero(modello), famiglia(modello)
    if f is None and (re.search("haiku|sonnet|opus|fable", nome, re.I) or nome.lower() in SENZA_VERSIONE):
        raise ValueError(f"«{modello}» non dice la versione, che cambierebbe con Claude Code: si scrive per intero, per esempio "
                         f"{PROPOSTA['giudici'][0]}")
    if not re.fullmatch(r"\w[\w.:/@\[\]-]*", nome):
        raise ValueError(f"«{modello}» non è il nome di un modello: si scrive per esempio {PROPOSTA['giudici'][0]}")
    minimo = f"{a_parole(MISURATI[0])} a effort {EFFORT_MINIMO}"
    if f and f[1] <= SOTTO.get(f[0], (0, 0)):
        raise ValueError(f"{a_parole(f)} sta sotto il minimo, che è {minimo}")
    if EFFORT.index(livello) < EFFORT.index(EFFORT_MINIMO):
        raise ValueError(f"l'effort {livello} sta sotto il minimo, che è {minimo}")
    avvisi = [] if f in MISURATI else [f"{nome} non è fra i modelli misurati con VerbatiMD, che sono "
                                       f"{', '.join(a_parole(x) for x in MISURATI)}: quanti errori vede non si sa"]
    return [nome, livello], avvisi


def claude_code_vecchio(scelta: dict) -> str:
    """Che cosa dire se la sessione che lancia e' di un Claude Code che non conosce ancora i modelli scelti; niente se non si sa."""
    m = re.search(r"claude-code_(\d+)-(\d+)-(\d+)", os.environ.get("AI_AGENT", ""))
    if not m:
        return ""
    ora = tuple(int(x) for x in m.groups())
    versioni = [f for f in (famiglia(scelta[r][0]) for r in RUOLI) if f]
    vuole = max((CLAUDE_CODE[f[1]] for f in versioni if f[1] in CLAUDE_CODE), default=ora)
    if ora >= vuole:
        return ""
    quali = " e ".join(a_parole(f) for f in versioni if CLAUDE_CODE.get(f[1], ora) > ora)
    return (f"questa sessione è di Claude Code {'.'.join(map(str, ora))}, e per {quali} serve la {'.'.join(map(str, vuole))} o una "
            f"successiva: con questa un lettore ha meno spazio, e una lettura lunga può non finire. Si aggiorna da un terminale, a "
            f"sessioni chiuse, con «claude update», o con «winget upgrade Anthropic.ClaudeCode» se è installato con winget; poi la sessione si riapre")


# ---------------------------------------------------------------- la scelta e i mandati

def leggi() -> dict | None:
    """La scelta di questa postazione, nella forma che valuta() le da' anche se una persona l'ha scritta a mano; None se non c'e', se
    non si accetterebbe, o se qualcosa dentro non si legge."""
    try:
        d = json.loads(FILE.read_text(encoding="utf-8-sig"))
        for ruolo in RUOLI:
            d[ruolo], _ = valuta(*d[ruolo])
        prova = d.get("prova") or {"cartella": "", "sigla": ""}
        if not isinstance(prova.get("giro", 1), int) or not all(isinstance(x, str) for x in (d.get("provati", ""), prova["cartella"], prova["sigla"])):
            return None
        return None if stesso(d["giudici"][0], d["secondo"][0]) else d
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def _scrivi(f: Path, testo: str) -> None:
    accanto = f.with_name(f.name + ".tmp")
    accanto.write_bytes(testo.encode("utf-8"))
    persona.sostituisci_file(accanto, f)


def _tieni(scelta: dict) -> None:
    _scrivi(FILE, json.dumps(scelta, ensure_ascii=False, indent=1) + "\n")


def con_il_modello(testo: str, modello: str, effort: str) -> str:
    """Un mandato con questo modello e questo effort, in coda alla sua testa; il resto resta com'e'."""
    righe = testo.split("\n")
    fine = next((k for k, r in enumerate(righe) if k and r.strip() == "---"), None)
    if righe[0].strip() != "---" or fine is None:
        raise ValueError("non ha la testa di un mandato")
    a_capo = "\r" if righe[0].endswith("\r") else ""
    testa = [r for r in righe[1:fine] if not re.match("(?:model|effort):", r)]
    return "\n".join([righe[0], *testa, f"model: {modello}{a_capo}", f"effort: {effort}{a_capo}", *righe[fine:]])


def nel_mandato(agente: str) -> str:
    """Il modello che un mandato dichiara; niente se il mandato non c'e' o non ne dichiara uno."""
    try:
        m = re.search(r"^model:\s*(\S+)", (AGENTI / f"{agente}.md").read_text(encoding="utf-8"), re.M)
    except OSError:
        return ""
    return m.group(1) if m else ""


def scrivi_mandati(scelta: dict) -> bool:
    """Porta la scelta nei mandati che non l'hanno; dice se ne ha cambiato uno."""
    nuovi = {}
    for ruolo, agenti in RUOLI.items():
        for a in agenti:
            f = AGENTI / f"{a}.md"
            testo = f.read_bytes().decode("utf-8")
            try:
                nuovo = con_il_modello(testo, *scelta[ruolo])
            except ValueError as e:
                raise ValueError(f"il mandato {f} {e}") from None
            if nuovo != testo:
                nuovi[f] = nuovo
    for f, nuovo in nuovi.items():
        _scrivi(f, nuovo)
    return bool(nuovi)


def dice(scelta: dict) -> str:
    return ", ".join(f"{DETTI[r]} {scelta[r][0]} (effort {scelta[r][1]})" for r in RUOLI)


def scegli(giudici: list[str] | None, secondo: list[str] | None) -> tuple[dict, list[str]]:
    """Scrive la scelta, nel suo file e nei mandati; quella che non si da' resta com'era, o e' quella proposta. Restituisce la scelta
    e gli avvisi; ValueError, con la ragione, se non si accetta, e allora niente cambia."""
    prima, nuova, avvisi = leggi() or {}, {}, []
    for ruolo, data in (("giudici", giudici), ("secondo", secondo)):
        nuova[ruolo], detti = valuta(*(data or prima.get(ruolo) or PROPOSTA[ruolo]))
        avvisi += detti if data else []
    if stesso(nuova["giudici"][0], nuova["secondo"][0]):
        raise ValueError(f"i due modelli devono essere diversi, e sono tutti e due {nuova['giudici'][0]}: due lettori dello stesso "
                         f"modello perdono gli stessi errori")
    cambiati = scrivi_mandati(nuova)
    uguale = not cambiati and all(prima.get(r) == nuova[r] for r in RUOLI)
    nuova.update(provati=prima.get("provati", "") if uguale else "", prova=None)
    _tieni(nuova)
    vecchio = claude_code_vecchio(nuova)
    return nuova, avvisi + ([vecchio] if vecchio else [])


# ---------------------------------------------------------------- la prova: chi risponde

def _tutti() -> list[tuple[str, str]]:
    return [(a, ruolo) for ruolo, agenti in RUOLI.items() for a in agenti]


def _prepara_prova(controllo: Path, giro: int) -> dict:
    """I file della prova, uno per mandato, con un nome che non si ripete: la risposta in ritardo di una prova di prima non vale per
    questa."""
    cartella, sigla = controllo / "prova-modelli", secrets.token_hex(3)
    cartella.mkdir(parents=True, exist_ok=True)
    for a, _ in _tutti():
        (cartella / f"{sigla}-{a}.md").write_text(PROVA.format(risposta=cartella / f"{sigla}-{a}.txt"), encoding="utf-8", newline="\n")
    return {"cartella": str(cartella), "sigla": sigla, "giro": giro}


def _file_della_prova(prova: dict, agente: str, tipo: str) -> Path:
    return Path(prova["cartella"]) / f"{prova['sigla']}-{agente}.{tipo}"


def _togli_prova(prova: dict) -> None:
    for a, _ in _tutti():
        for tipo in ("md", "txt"):
            try:
                _file_della_prova(prova, a, tipo).unlink(missing_ok=True)
            except OSError:
                pass   # un file tenuto da un altro processo resta, e nessuno lo legge


def _risposte(prova: dict) -> dict[str, str]:
    """Che cosa ha scritto ogni sub-agent; niente per chi non ha ancora scritto."""
    out = {}
    for a, _ in _tutti():
        try:
            testo = _file_della_prova(prova, a, "txt").read_text(encoding="utf-8-sig", errors="replace").strip()
        except OSError:
            testo = ""
        m = re.search(r"MODELLO\W+(.+)", testo)
        out[a] = (m.group(1) if m else testo).strip(" `«»<>")
    return out


def _aspetta(prova: dict, attesa: float, pausa: float) -> dict[str, str]:
    fine = time.monotonic() + attesa
    while True:
        dette = _risposte(prova)
        if all(dette.values()) or time.monotonic() >= fine:
            return dette
        time.sleep(pausa)


def _serve_prova(prova: dict, perche: str) -> str:
    return (f"SERVE prova - {perche}lancia in background un sub-agent per ognuno di questi {len(_tutti())} file, quello nominato accanto, "
            f"dandogli il solo percorso: dicono con quale modello girano, prima che il lavoro parta:\n"
            + "\n".join(f"  {a}: {_file_della_prova(prova, a, 'md')}" for a, _ in _tutti()))


def _comando_scelta(comando: str, scelta: dict) -> str:
    return f"{comando} modelli --giudici {' '.join(scelta['giudici'])} --secondo {' '.join(scelta['secondo'])}"


def _domanda(comando: str) -> str:
    vecchio = claude_code_vecchio(PROPOSTA)
    g, s = (famiglia(PROPOSTA[r][0]) for r in ("giudici", "secondo"))
    return ("SERVE modelli - prima che il lavoro parta la persona sceglie i due modelli che leggono le pagine. Dille: «Le pagine le leggono "
            f"due modelli diversi, perché due lettori uguali perdono gli stessi errori: uno fa da giudice e da primo lettore, l'altro da secondo "
            f"lettore. Propongo {a_parole(g)} per il primo e {a_parole(s)} per il secondo, tutti e due a effort {EFFORT_MINIMO}: sono i due modelli con "
            f"cui VerbatiMD è stato provato. Va bene, o ne vuoi altri? Puoi scegliere anche la versione e l'effort; il minimo è "
            f"{a_parole(MISURATI[0])} a effort {EFFORT_MINIMO}.»" + (f" Dille anche che {vecchio}." if vecchio else "")
            + f" Poi lancia, con i modelli che ha scelto:\n  {_comando_scelta(comando, PROPOSTA)}")


def pronti(controllo: Path, comando: str, rilancio: str, attesa: float = ATTESA_PROVA, pausa: float = 1.0) -> tuple[list[str], list[str]]:
    """Le righe da stampare se il lavoro non puo' ancora partire, nessuna se i modelli sono scelti e hanno risposto; e gli avvisi.
    Comando e' go.py com'e' da lanciare, rilancio il lancio che riprende il lavoro."""
    poi = f"POI - fatto cio' che SERVE, rilancia in background: {rilancio}"
    scelta = leggi()
    if scelta is None:
        return [_domanda(comando), poi], []
    try:
        if scrivi_mandati(scelta):
            # un aggiornamento dei programmi ha riportato i mandati com'erano: chi risponde si riguarda
            scelta.update(provati="", prova=None)
            _tieni(scelta)
        if scelta.get("provati"):
            return [], []
        prova = scelta.get("prova")
        if not prova:
            scelta["prova"] = _prepara_prova(controllo, 1)
            _tieni(scelta)
            return [_serve_prova(scelta["prova"], ""), poi], []
        dette = _aspetta(prova, attesa, pausa)
        _togli_prova(prova)
        if leggi() != scelta:
            # la persona ha cambiato i modelli mentre si aspettava: vale la scelta nuova, con la sua prova
            return pronti(controllo, comando, rilancio, attesa, pausa)
        di = {a: scelta[ruolo][0] for a, ruolo in _tutti()}
        muti = list(dict.fromkeys(di[a] for a, r in dette.items() if not r))
        altri = {di[a]: r for a, r in dette.items() if famiglia(r) and not stesso(r, di[a])}
        non_detti = list(dict.fromkeys(di[a] for a, r in dette.items() if r and not famiglia(r) and not stesso(r, di[a])))
        if muti or altri:
            detto = " e ".join([f"al posto di {m} ha risposto {r}" for m, r in altri.items()] + [f"{m} non ha risposto alla prova" for m in muti])
            # una volta la prova si rifa' da se': una sessione aperta prende un mandato cambiato in pochi secondi, e un modello puo'
            # tardare; fermarsi subito, con la persona gia' andata via, costerebbe la notte
            scelta["prova"] = _prepara_prova(controllo, 2) if prova.get("giro", 1) < 2 else None
            _tieni(scelta)
            if scelta["prova"]:
                return [_serve_prova(scelta["prova"], f"{detto}, e la prova si rifa' una volta; "), poi], []
            cambia = f"per cambiare modello, con il nome giusto al posto di quello:\n  {_comando_scelta(comando, scelta)}"
            if altri:
                return [f"SERVE modelli - {detto}: la sessione tiene i mandati di prima. Di' alla persona di chiudere questa sessione, di "
                        f"riaprirla in questa cartella e di rilanciare. Se succede anche in una sessione nuova, quel modello qui non si può usare: "
                        f"{cambia}\n  e se la persona sa che i modelli sono quelli giusti: {comando} modelli --accetta", poi], []
            return [f"SERVE modelli - {detto}. Se al lancio del sub-agent hai visto un errore, dillo alla persona con le sue parole: il nome può "
                    f"essere sbagliato, o l'account non può usare quel modello; oppure il sub-agent non può scrivere in {controllo}. Per rifare la "
                    f"prova basta il rilancio; {cambia}", poi], []
        scelta.update(provati=time.strftime("%Y-%m-%dT%H:%M:%S"), prova=None)
        _tieni(scelta)
        return [], [f"{' e '.join(non_detti)} ha risposto alla prova, ma non ha saputo dire con quale modello gira: che sia quello scelto non "
                    f"si è potuto controllare"] if non_detti else []
    except (OSError, ValueError) as e:
        return [f"ERRORE - i modelli scelti non arrivano ai sub-agent, e il lavoro non parte: {e}",
                f"POI - quando l'ERRORE e' sistemato, e non prima, rilancia in background: {rilancio}"], []


def riga(comando: str) -> str:
    """I modelli in vigore, in una riga, con come si cambiano; niente se non sono scelti: li chiede pronti()."""
    scelta = leggi()
    return "" if scelta is None else (f"GO - modelli: {dice(scelta)}; si cambiano con: {comando} modelli --giudici <modello> <effort> "
                                      f"--secondo <modello> <effort>")


def comanda(giudici: list[str] | None, secondo: list[str] | None, accetta: bool) -> int:
    """go.py modelli: scrive la scelta, o senza niente dice quella che c'e'; con accetta la persona fa a meno della prova, per la scelta
    di questo comando o per quella che c'e' gia'."""
    avvisi: list[str] = []
    if giudici or secondo:
        try:
            scelta, avvisi = scegli(giudici, secondo)
        except (OSError, ValueError) as e:
            print(f"MODELLI - niente cambiato: {e}")
            return 1
    else:
        scelta = leggi()
        if scelta is None:
            print("MODELLI - " + ("niente da accettare: i modelli non sono ancora scelti" if accetta else "non ancora scelti: li chiede go.py avanti"))
            return int(accetta)
    if accetta:
        scelta.update(provati=time.strftime("%Y-%m-%dT%H:%M:%S"), prova=None)
        _tieni(scelta)
        print(f"MODELLI - accettati senza la prova, come la persona ha detto: {dice(scelta)}")
    elif giudici or secondo:
        print(f"MODELLI - scelti: {dice(scelta)}" + ("" if scelta["provati"] else ". Che rispondano loro lo controlla il prossimo go.py avanti, "
                                                                                "con una prova di pochi secondi"))
    else:
        print(f"MODELLI - {dice(scelta)}" + ("" if scelta.get("provati") else "; la prova di chi risponde la fa fare go.py avanti"))
    for a in avvisi:
        print(f"AVVISO - {a}")
    return 0

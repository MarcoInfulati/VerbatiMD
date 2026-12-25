#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""consegna.py - la consegna: da una cartella di lavoro a una cartella in _OUT che si da' a chi legge.

Perche' esiste. La cartella di lavoro di un documento tiene tutto cio' che serve ai programmi: le letture
dei giudici, i registri, i ritagli di ogni punto, le copie. Chi legge il documento non vuole niente di
questo: vuole il testo, il PDF da cui viene, le figure che il testo mostra e il certificato che dice chi
ha deciso ogni punto e su quale prova. La consegna separa le due cose, cosi' che il lavoro possa essere
svuotato senza toccare cio' che e' stato consegnato, e chi riceve non debba scegliere fra i file.

Che cosa esce, per ogni documento, in <uscita>/<nome>/:
    <nome>.md          il testo (per un libro, un file per sezione con il suo nome, e index.md)
    <nome>.pdf         il PDF di partenza, copiato
    <nome>_file/       le sole figure che un .md consegnato mostra
    certificato[-<sezione>].md    il certificato, se la cartella di lavoro ce l'ha
    NON-VERIFICATO.md  solo se un testo consegnato non e' verificato: quali, e a che punto e' la verifica

Che cosa cambia nel testo, e perche'. I collegamenti alle figure passano da `figures/...` a
`<nome>_file/...`, perche' le figure stanno accanto al testo nella cartella dei file. I collegamenti ai
ritagli delle formule e delle tabelle si tolgono: servono a chi verifica, e in una consegna porterebbero a
file che non ci sono. La riga che portava solo un ritaglio resta come riga vuota, invisibile in Markdown,
perche' il testo consegnato abbia le righe del testo di lavoro e il numero di riga che il controllo mostra
valga nelle due copie. In `index.md` il collegamento a `testo.md` diventa quello a `<nome>.md`, che e' il
nome che il testo prende qui. Dentro un recinto di codice non si cambia niente: li' il testo e' citato, e
cambiarlo sarebbe cambiare quello che il documento dice. Il resto del testo non si tocca, carattere per
carattere, fini riga comprese: la consegna non e' un'altra conversione.

Il certificato. Esce com'era, perche' e' la prova di cio' che la verifica ha deciso, salvo i collegamenti a
cio' che resta nel lavoro, che a chi riceve non aprirebbero niente; e sotto prende il
paragrafo «La consegna», che dice il nome e l'impronta del testo consegnato: il certificato che
certificato.py scrive nomina il testo di lavoro, e il testo consegnato ha i collegamenti riscritti, quindi
un'altra impronta. Senza quel paragrafo chi riceve non puo' verificare niente di cio' che ha in mano.
Il certificato esce anche quando restano punti aperti, perche' il certificato stesso dice quali sono.

Un testo non verificato. Si consegna lo stesso, perche' chi riceve possa leggere il lavoro com'e', ma la
consegna lo dice dove chi riceve guarda: accanto al testo esce NON-VERIFICATO.md, con ogni testo che la
verifica non dichiara verificato e la riga del suo stato, e chi lancia la consegna lo legge nella riga che
la annuncia. La riga dello stato vi entra senza il collegamento al rapporto in _raw, che la consegna non
porta: come nel certificato, se ne va il collegamento, fra parentesi tonde con le parentesi, e il resto resta.
Un testo di cui la verifica non ha scritto uno stato non e' verificato: nessuno l'ha detto.
Senza quel file una cartella con il testo e il PDF sembrerebbe pronta, e il certificato che manca non lo
nota nessuno. Il file lo scrive e lo nomina la consegna, e lo toglie lei quando ogni testo e' verificato.

Che cosa non vale piu'. Una figura che nessun .md consegnato mostra piu' si toglie da <nome>_file/, che
la consegna crea e nomina da se', e la cartella si toglie se non resta nessuna figura. Nella cartella del
documento, dove chi riceve tiene le sue cose, non si cancella niente, salvo NON-VERIFICATO.md, che e' della
consegna: un file che questa consegna non scrive - una sezione che il lavoro non porta piu', un file di chi
legge - si dice in un avviso, e togliere cio' che l'avviso nomina e' di chi riceve. Cancellare le note di chi
legge sarebbe peggio del disordine.

Uso:  consegna.py <cartella del documento> [--uscita <cartella>]
      la cartella di uscita, se non si dice, e' quella dei luoghi. Si lancia a mano per far uscire un
      documento che la coda ha finito prima che la consegna ci fosse: la coda consegna da se' ogni
      documento che porta avanti.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import persona  # noqa: E402
import riscrivi  # noqa: E402
from luoghi import USCITA  # noqa: E402

# un collegamento Markdown a un file di una delle cartelle che restano nel lavoro; il gruppo 1 dice se
# e' un'immagine. _raw tiene i rapporti della verifica, che a chi riceve non si danno
RITAGLIO = re.compile(r"(!?)\[([^\]\n]*)\]\((figures|formulas|tables|_raw)/([^)\s]+)\)")
# lo stesso collegamento scritto fra parentesi tonde, come index.md scrive il rapporto della verifica:
# togliendo il solo collegamento resterebbe una coppia di parentesi vuota. Nel certificato se ne va anche
# quello a una figura; nel testo una figura si mostra, e il suo collegamento si riscrive verso la cartella
# delle figure invece di uscire
FRA_PARENTESI = re.compile(r" ?\(\[[^\]\n]*\]\((?:figures|formulas|tables|_raw)/[^)\s]+\)\)")
FRA_PARENTESI_NEL_TESTO = re.compile(r" ?\(\[[^\]\n]*\]\((?:formulas|tables|_raw)/[^)\s]+\)\)")
# un collegamento a un file, non a un indirizzo e non a un pezzo della pagina
LOCALE = re.compile(r"\]\(([^):#\s]+)\)")
# il codice fra apici inversi su una riga: dentro, il testo e' citato, e un collegamento non porta a niente
CODICE_IN_LINEA = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)")
# una voce di elenco, e cio' che dice: una voce che portava solo un collegamento ai ritagli resterebbe
# un'etichetta vuota, che a chi riceve non dice niente
VOCE = re.compile(r"^\s*[-*+]\s+(.*)$")
# un collegamento a _raw, la cartella dei rapporti della verifica, che resta nel lavoro
AL_LAVORO = re.compile(r"(!?)\[([^\]\n]*)\]\(_raw/([^)\s]+)\)")
# nel certificato, un collegamento a un ritaglio o a una figura: il gruppo 2 e' il testo, che resta. Il gruppo 1
# dice il codice fra apici inversi, dove non e' un collegamento e non si tocca
CITATO_O_RITAGLIO = re.compile(CODICE_IN_LINEA.pattern + r"|!?\[([^\]\n]*)\]\((?:figures|formulas|tables)/[^)\s]+\)")
# il collegamento che index.md porta al testo del documento
AL_TESTO = re.compile(r"\]\(testo\.md\)")
# una riga che apre o chiude un recinto di codice: tre o piu' apici inversi, o tre o piu' tilde,
# precedute al piu' da tre spazi
RECINTO = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CERTIFICATO = "certificato"
TESTO = "testo.md"
INDICE = "index.md"
NON_VERIFICATO = "NON-VERIFICATO.md"


def nome_dei_file(nome: str) -> str:
    """La cartella che tiene le figure accanto al testo."""
    return f"{nome}_file"


def nome_consegnato(md: Path, nome: str) -> str:
    """Come si chiama un .md nella consegna: il testo prende il nome del documento, gli altri il loro."""
    return f"{nome}.md" if md.name == TESTO else md.name


def righe_e_recinto(testo: str) -> tuple[list[tuple[str, bool]], str]:
    """Ogni riga del testo, con il segno di dire se e' citata - dentro un recinto di codice, la riga che lo
    apre e quella che lo chiude comprese -, e il segno di un recinto rimasto aperto. Dentro un recinto il
    testo e' citato e non si cambia: la regola di dove comincia e dove finisce un recinto si scrive qui una
    volta sola, perche' chi tocca il testo, il certificato e chi giudica i collegamenti la leggano uguale."""
    coppie, recinto = [], ""
    for riga in testo.split(chr(10)):
        apre = RECINTO.match(riga)
        if recinto:
            # si chiude con una riga dello stesso segno, lunga almeno quanto quella che l'ha aperta
            if apre and apre.group(1)[0] == recinto[0] and len(apre.group(1)) >= len(recinto) \
                    and riga.strip() == apre.group(1):
                recinto = ""
            coppie.append((riga, True))
            continue
        if apre:
            recinto = apre.group(1)
            coppie.append((riga, True))
            continue
        coppie.append((riga, False))
    return coppie, recinto


def senza_i_collegamenti_al_lavoro(riga: str) -> str:
    """La riga del certificato, o dello stato, senza i collegamenti alle cartelle che restano nel lavoro. Escono interi
    quelli fra parentesi tonde, dove togliere il solo collegamento lascerebbe una coppia di parentesi vuota, e
    quelli ai rapporti in _raw; di un ritaglio o di una figura, che stanno dentro il testo di una decisione, esce
    il solo indirizzo, e il testo resta."""
    return CITATO_O_RITAGLIO.sub(lambda m: m.group(0) if m.group(1) else m.group(2),
                                 AL_LAVORO.sub("", FRA_PARENTESI.sub("", riga)))


def etichetta_sola(tolta: str, riga: str) -> bool:
    """Se la riga, tolti i collegamenti che escono, non dice piu' niente: una riga che portava solo un
    collegamento a cio' che resta nel lavoro - un ritaglio nel testo, un rapporto della verifica nel
    certificato -, o una voce di elenco di cui resta la sola etichetta. Si giudica la riga con i soli
    collegamenti tolti, non con quelli riscritti: una figura che si riscrive resta, e la riga con lei. Una
    riga cosi' non esce com'e', perche' un'etichetta senza il suo valore non dice niente a chi legge; che
    cosa resta al suo posto lo decide chi chiama: nel testo una riga vuota, che in Markdown non si vede e
    tiene i numeri di riga del controllo uguali nelle due copie (testo_per_la_consegna), nel certificato
    niente (certificato_per_la_consegna)."""
    if tolta == riga:
        return False
    if tolta.strip() == "" and riga.strip() != "":
        return True
    voce = VOCE.match(tolta)
    if not voce:
        return False
    # l'etichetta e' quella che resta, e i segni del corsivo e del grassetto che la chiudono non sono il
    # suo valore: «- **Rapporto:**» dice quanto «- Rapporto:»
    resta = voce.group(1).rstrip().rstrip("*_`").rstrip()
    return resta == "" or resta.endswith(":")


def testo_per_la_consegna(testo: str, nome: str) -> tuple[str, set[str], str]:
    """Il testo come esce, i nomi dei file di figura che mostra, e il segno di un recinto di codice rimasto
    aperto. Un collegamento a un ritaglio di formula o di tabella esce dal testo; se la riga non porta
    altro, al suo posto resta una riga vuota, che in Markdown non si vede: il testo consegnato ha cosi' le
    righe del testo di lavoro, e il numero di riga che il controllo mostra vale nelle due copie.
    Dentro un recinto di codice non si cambia niente, e un recinto che nessuna riga chiude renderebbe
    citato tutto il resto del documento: per questo si dice."""
    figure: set[str] = set()

    def sostituisci(m: re.Match) -> str:
        immagine, etichetta, sotto, file = m.group(1), m.group(2), m.group(3), m.group(4)
        if sotto == "figures":
            figure.add(file)
            return f"{immagine}[{etichetta}]({nome_dei_file(nome)}/{file})"
        return ""

    righe = []
    coppie, recinto = righe_e_recinto(testo)
    for riga, citata in coppie:
        if citata:
            righe.append(riga)
            continue
        senza = FRA_PARENTESI_NEL_TESTO.sub("", riga)
        tolta = RITAGLIO.sub(lambda m: m.group(0) if m.group(3) == "figures" else "", senza)
        if etichetta_sola(tolta, riga):
            righe.append("")
            continue
        righe.append(AL_TESTO.sub(f"]({nome}.md)", RITAGLIO.sub(sostituisci, senza)))
    return chr(10).join(righe), figure, recinto


def impronta_dei_byte(f: Path) -> str:
    """L'impronta dei byte del file, quella che chi riceve ricava con uno strumento qualunque. Non e'
    l'impronta che il certificato scrive del testo di lavoro, che normalizza le fini riga: per questo il
    paragrafo della consegna dice di quale impronta parla."""
    h = hashlib.sha256()
    with open(f, "rb") as apri:
        for pezzo in iter(lambda: apri.read(1 << 20), b""):
            h.update(pezzo)
    return h.hexdigest()


def fini_riga(testo: str) -> str:
    """Le fini riga del testo: quelle che ha, per scrivergli dietro senza mescolarle."""
    return chr(13) + chr(10) if chr(13) + chr(10) in testo else chr(13) if chr(13) in testo else chr(10)


def certificato_per_la_consegna(testo: str) -> str:
    """Il certificato come esce: senza i collegamenti a cio' che resta nel lavoro, perche' in consegna non
    porterebbero a niente - i rapporti della verifica in _raw, i ritagli e le figure
    (senza_i_collegamenti_al_lavoro) -, e senza la riga, o la voce di elenco, che non portava altro e resterebbe
    vuota. Il resto e' la prova di cio' che la verifica ha deciso, e non si riscrive.
    Dentro un recinto di codice non si cambia niente, come nel testo: la' il contenuto e' citato."""
    righe = []
    for riga, citata in righe_e_recinto(testo)[0]:
        if citata:
            righe.append(riga)
            continue
        nuova = senza_i_collegamenti_al_lavoro(riga)
        if etichetta_sola(nuova, riga):
            continue
        righe.append(nuova)
    return chr(10).join(righe)


def md_della_cartella(cartella: Path) -> list[Path]:
    """I .md del documento: quelli della cartella, non quelli di _raw/ e delle altre cartelle di lavoro."""
    return sorted(f for f in cartella.iterdir() if f.is_file() and f.suffix == ".md")


def e_un_certificato(md: Path) -> bool:
    return md.stem == CERTIFICATO or md.stem.startswith(CERTIFICATO + "-")


def stato_del_testo(cartella: Path, md: Path) -> str | None:
    """La riga dello stato della verifica di un testo, None se il testo e' verificato. Lo stato sta in
    _raw/stato-verifica.json per testo.md e in _raw/stato-verifica-<sezione>.json per una sezione, e la
    verifica scrive «verificato» in testa alla riga del solo testo verificato: e' la stessa prova che la coda
    usa. Uno stato che manca o non si legge non e' un «verificato»."""
    f = cartella / "_raw" / ("stato-verifica.json" if md.name == TESTO else f"stato-verifica-{md.stem}.json")
    try:
        s = json.loads(f.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return "la verifica non ha scritto uno stato"
    except (OSError, ValueError) as e:
        return f"lo stato della verifica non si legge ({type(e).__name__})"
    riga = s.get("riga") if isinstance(s, dict) else None
    if not isinstance(riga, str) or not riga.strip():
        return "lo stato della verifica non dice a che punto e'"
    return None if riga.startswith("verificato") else riga.strip()


def avviso_non_verificato(nome: str, aperti: list[str]) -> str:
    """Il testo di NON-VERIFICATO.md: che cosa non e' pronto, e perche'."""
    n = chr(10)
    return (f"# {nome}: NON VERIFICATO" + n + n
            + "I testi elencati qui sotto non sono verificati. Si possono leggere come sono ora, ma possono portare "
              "errori che nessuno ha ancora corretto, e non sono una copia fedele del PDF su cui contare. Questo "
              "file esce dalla consegna quando ogni testo è verificato." + n + n
            + n.join(aperti) + n)


def il_pdf(cartella: Path) -> Path:
    """Il PDF di partenza: l'unico PDF della cartella, come la coda lo prende in carico. Non si cerca per
    nome, perche' una cartella presa in coda con --solo puo' portare un PDF che si chiama altrimenti."""
    pdf = sorted(f for f in cartella.iterdir() if f.is_file() and f.suffix.lower() == ".pdf")
    if len(pdf) != 1:
        raise ValueError(f"nella cartella {cartella} ci sono {len(pdf)} PDF, e la consegna ne vuole uno solo")
    return pdf[0]


def impronta_del_consegnato(cert: Path, md: Path, nome: str, adesso: str) -> str:
    """L'impronta del testo che la consegna ha scritto, da md. adesso e' quella del file che c'e': se e' cio' che la consegna scrive dal testo di lavoro l'ha scritto lei, anche se il
    certificato che ha accanto parla d'altro. Se no la dice il certificato che sta nella consegna, cert, e se li' non c'e' il testo rifatto."""
    rifatto = hashlib.sha256(testo_per_la_consegna(leggi(md), nome)[0].encode("utf-8")).hexdigest()
    try:
        detta = re.search(r"\*\*Testo consegnato:\*\* `[^`]*`, SHA-256 dei byte del file `([0-9a-f]{64})`", leggi(cert))
    except (OSError, ValueError):
        detta = None
    return rifatto if adesso == rifatto or not detta else detta.group(1)


def leggi(f: Path) -> str:
    """Il testo di un file, senza tradurre le fini riga: ogni riga tiene la sua (Path.read_text non lo sa
    fare prima di Python 3.13, e il Python di MinerU puo' essere piu' vecchio)."""
    with open(f, encoding="utf-8", newline="") as apri:
        return apri.read()


def copia(da: Path, a: Path) -> None:
    """Accanto e poi al suo posto: chi riceve non deve mai trovare un file a meta'. Un file che e' gia' quello non si tocca, perche' chi riceve puo' tenerlo aperto, e il PDF non cambia mai."""
    if a.is_file() and a.stat().st_size == da.stat().st_size and impronta_dei_byte(a) == impronta_dei_byte(da):
        return
    tmp = a.with_name(a.name + ".parziale")
    shutil.copy2(da, tmp)
    persona.sostituisci_file(tmp, a)


def consegna(cartella: Path, uscita: Path | None = None, testo_fermo: bool = False) -> tuple[Path, list[str]]:
    """Scrive la consegna di un documento. Restituisce la cartella scritta e gli avvisi: un collegamento a
    una figura che in figures/ non c'e' e' un avviso, perche' in consegna quel collegamento sarebbe rotto,
    e la verifica lo apre come un punto. La cartella di lavoro non si tocca: si legge e si copia, e si
    rifiuta una consegna che le finirebbe dentro, perche' la consegna cancella cio' che non vale piu' e
    cancellerebbe il lavoro. Con testo_fermo il documento era gia' consegnato e il suo testo e' lo stesso: cio' che chi riceve ha gia' -
    il testo, il PDF, le figure - resta com'e', e si riscrive il resto, che dice a che punto e' la verifica; il certificato porta l'impronta del testo
    consegnato allora, e se il file e' cambiato lo dice. Prima si scrive cio' che puo' fermarsi senza danno, le figure e il PDF; poi il testo e il suo certificato, insieme o
    nessuno: una consegna che si ferma lascia quelli di prima tutti e due, e il certificato non parla mai di un testo che non ha accanto."""
    cartella = Path(cartella).resolve()
    if not cartella.is_dir():
        raise ValueError(f"la cartella del documento {cartella} non c'è")
    nome = cartella.name
    pdf = il_pdf(cartella)
    avvisi: list[str] = []
    fuori = Path(uscita or USCITA).resolve() / nome
    if fuori == cartella or cartella in fuori.parents or fuori in cartella.parents:
        raise ValueError(f"la consegna {fuori} e la cartella del documento {cartella} sono una dentro "
                         f"l'altra: la consegna sta fuori dai documenti, e qui cancellerebbe il lavoro")
    dei_file = fuori / nome_dei_file(nome)
    fuori.mkdir(parents=True, exist_ok=True)
    figure: set[str] = set()
    scritti = {f"{nome}.pdf"}
    detti: set[str] = set()  # i percorsi che un avviso ha gia' nominato: non si dicono due volte
    certificati = []
    aperti = []
    testi: dict[Path, bytes] = {}   # cio' che si scrive alla fine, tutto insieme
    testo_fermo = testo_fermo and all((fuori / nome_consegnato(md, nome)).is_file() for md in md_della_cartella(cartella)
                                      if md.name != INDICE and not e_un_certificato(md))
    for md in md_della_cartella(cartella):
        if e_un_certificato(md):
            certificati.append(md)
            continue
        if md.name != INDICE:
            detto = stato_del_testo(cartella, md)
            if detto is not None:
                # la riga dello stato porta il collegamento al rapporto in _raw, che in consegna non c'e'
                aperti.append(f"- `{nome_consegnato(md, nome)}`: {senza_i_collegamenti_al_lavoro(detto).strip()}")
            if testo_fermo:
                continue
        nuovo, viste, aperto = testo_per_la_consegna(leggi(md), nome)
        figure |= viste
        # un recinto che nessuna riga chiude rende citato tutto il testo che segue: li' i collegamenti ai
        # ritagli restano, e in consegna non portano a niente
        if aperto:
            resta = RITAGLIO.search(nuovo)
            if resta:
                detti.add(f"{resta.group(3)}/{resta.group(4)}")
            avvisi.append(f"in `{nome_consegnato(md, nome)}` un recinto di codice `{aperto}` resta aperto: "
                          f"il testo che lo segue è trattato come citato"
                          + (f", e vi resta il collegamento `{resta.group(3)}/{resta.group(4)}`, che in "
                             f"consegna non porta a niente" if resta else ""))
        testi[fuori / nome_consegnato(md, nome)] = nuovo.encode("utf-8")
        scritti.add(nome_consegnato(md, nome))
    if figure:
        dei_file.mkdir(exist_ok=True)
        for f in sorted(figure):
            da = cartella / "figures" / f
            if da.exists():
                copia(da, dei_file / f)
            else:
                detti.add(f"{nome_dei_file(nome)}/{f}")
                avvisi.append(f"un .md mostra la figura `{f}`, che in figures/ non c'è: in consegna il "
                              f"collegamento non porta a niente")
    if not testo_fermo:
        copia(pdf, fuori / f"{nome}.pdf")
    for cert in certificati:
        testo_cert = certificato_per_la_consegna(leggi(cert))
        md_suo = cartella / (TESTO if cert.stem == CERTIFICATO else cert.stem[len(CERTIFICATO) + 1:] + ".md")
        n = fini_riga(testo_cert)
        # il paragrafo sta in ogni certificato consegnato, anche dove il testo che certifica non c'e' piu':
        # il certificato esce toccato in tutti e due i rami, e chi riceve deve leggere che cosa gli e' uscito
        dette = []
        if md_suo.exists():
            consegnato = fuori / nome_consegnato(md_suo, nome)
            # con il testo fermo il file e' di chi riceve, che puo' averlo cambiato: il certificato risponde del testo che la consegna ha scritto
            adesso = impronta_dei_byte(consegnato) if testo_fermo else hashlib.sha256(testi[consegnato]).hexdigest()
            scritto = impronta_del_consegnato(fuori / cert.name, md_suo, nome, adesso) if testo_fermo else adesso
            dette.append(f"- **Testo consegnato:** `{consegnato.name}`, SHA-256 dei byte del file "
                         f"`{scritto}`")
            if scritto != adesso:
                dette.append(f"- Il file `{consegnato.name}` che sta adesso nella consegna non ha quell'impronta: è cambiato dopo che la consegna l'ha "
                             f"scritto, e questo certificato non lo riguarda.")
            dette.append(f"- Il testo consegnato è quello di `{md_suo.name}` con i collegamenti alle figure in "
                         f"`{nome_dei_file(nome)}/`, senza i collegamenti ai ritagli delle formule e delle "
                         f"tabelle e ai rapporti della verifica in `_raw/`, che stanno nel lavoro; una riga o "
                         f"una voce di elenco che non portava altro che quei collegamenti è diventata una riga "
                         f"vuota, così che il testo consegnato abbia le righe del testo di lavoro e un numero di "
                         f"riga valga nei due; dentro un recinto di codice niente è cambiato. Per questo la sua "
                         f"impronta non è quella scritta sopra, che è del testo di lavoro e con le fini riga "
                         f"normalizzate.")
        else:
            avvisi.append(f"`{cert.name}` esce senza il testo che certifica, che nel lavoro non c'è più: "
                          f"l'impronta che dichiara non si può verificare su niente di consegnato")
        dette.append("- Da questo certificato sono usciti i collegamenti a ciò che resta nel lavoro, che in consegna "
                     "non porterebbero a niente: quelli ai rapporti della verifica in `_raw/`, e quelli ai ritagli e "
                     "alle figure, interi dove stavano fra parentesi tonde; altrove ne è uscito l'indirizzo, e il "
                     "testo resta. Con il collegamento "
                     "è uscita la riga che non portava altro, e la voce di elenco di cui sarebbe restata la sola "
                     "etichetta. "
                     "Tolti quei collegamenti, ogni altra riga è quella del certificato di lavoro, e dentro un "
                     "recinto di codice niente è cambiato.")
        testo_cert += n + n + "## La consegna" + n + n + n.join(dette) + n
        testi[fuori / cert.name] = testo_cert.encode("utf-8")
        scritti.add(cert.name)
    segno = fuori / NON_VERIFICATO
    if aperti:
        testi[segno] = avviso_non_verificato(nome, aperti).encode("utf-8")
        scritti.add(NON_VERIFICATO)
    riscrivi.scrivi_insieme(testi)
    if not aperti and segno.is_file():
        # ogni testo e' verificato: il segno di una consegna di prima direbbe il falso, e l'ha scritto la consegna
        try:
            persona.riprova(segno.unlink)
        except OSError as e:
            avvisi.append(f"`{NON_VERIFICATO}` non vale più e non si toglie dalla consegna ({type(e).__name__}: {e})")
    if not testo_fermo:
        avvisi += sistema_cio_che_non_vale(fuori, dei_file, scritti, figure)
    avvisi += collegamenti_rotti(fuori, detti)
    return fuori, avvisi


def righe_non_citate(testo: str):
    """Le righe fuori dai recinti di codice: dentro un recinto il testo e' citato, e non si giudica."""
    for riga, citata in righe_e_recinto(testo)[0]:
        if not citata:
            yield riga


def collegamenti_rotti(fuori: Path, detti: set[str]) -> list[str]:
    """Ogni collegamento a un file che in consegna non c'e'. E' il controllo che prende cio' che le regole
    di sopra non hanno previsto: una cartella del lavoro che un .md nomina in una forma nuova, un file che
    il lavoro ha e la consegna no. Chi riceve apre questi file, e un collegamento morto lo vede lui. Non
    si ripete cio' che un avviso ha gia' detto, e non si guarda dentro i recinti di codice, ne' dentro il codice
    fra apici inversi di una riga: li' il testo e' citato. Il percorso si legge come lo legge chi apre il file,
    con i caratteri scritti in codice percentuale decodificati: «other%20file.md» e' il file «other file.md»."""
    avvisi = []
    for md in sorted(f for f in fuori.iterdir() if f.is_file() and f.suffix == ".md"):
        for riga in righe_non_citate(leggi(md)):
            for scritto in LOCALE.findall(CODICE_IN_LINEA.sub("", riga)):
                dove = unquote(scritto)
                if dove not in detti and not (fuori / dove).exists():
                    detti.add(dove)
                    avvisi.append(f"in `{md.name}` il collegamento a `{dove}` non porta a niente in consegna")
    return avvisi


def sistema_cio_che_non_vale(fuori: Path, dei_file: Path, scritti: set[str], figure: set[str]) -> list[str]:
    """Cio' che una consegna di prima ha scritto e questa non scrive piu'. La cartella delle figure la fa
    la consegna e porta il nome che le da' lei: li' si toglie, e si toglie anche la cartella se non resta
    nessuna figura. Nella cartella del documento, dove chi riceve tiene le sue cose, questa funzione non
    cancella niente: un file di troppo si dice, perche' cancellare le note di chi legge e' peggio del disordine.
    Il solo file che la consegna toglie da li' e' il suo NON-VERIFICATO.md, e lo toglie chi la chiama."""
    avvisi = []
    for f in sorted(fuori.iterdir()):
        if f.is_file() and f.name not in scritti:
            avvisi.append(f"in consegna `{f.name}` non viene da questo giro: la consegna non lo tocca, e "
                          f"chi legge non sa se vale")
    if dei_file.is_dir():
        for f in sorted(dei_file.iterdir()):
            if f.is_file() and f.name not in figure:
                try:
                    f.unlink()
                except OSError as e:
                    avvisi.append(f"la figura `{f.name}` non vale più e non si toglie dalla consegna "
                                  f"({type(e).__name__}: {e})")
        if not any(dei_file.iterdir()):
            try:
                dei_file.rmdir()
            except OSError:
                pass
    return avvisi


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="La consegna: il testo, il PDF, le figure e il certificato, in _OUT.")
    ap.add_argument("cartella", type=Path, help="la cartella di lavoro del documento")
    ap.add_argument("--uscita", type=Path, default=None, help="la cartella di consegna, se non e' quella dei luoghi")
    args = ap.parse_args()
    try:
        fuori, avvisi = consegna(args.cartella, args.uscita)
    except (OSError, ValueError) as e:
        print(f"CONSEGNA - {e}")
        return 1
    quanti = sum(1 for x in fuori.rglob("*") if x.is_file())
    print(f"CONSEGNA - {fuori}: {quanti} file" + (f"; NON VERIFICATO, lo dice {NON_VERIFICATO}"
                                                  if (fuori / NON_VERIFICATO).is_file() else ""))
    for a in avvisi:
        print(f"CONSEGNA - avviso: {a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

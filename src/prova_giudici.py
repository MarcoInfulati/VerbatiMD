#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di giudici.py: che cosa applica scrive nel registro a nome dei giudici, come si leggono le
letture dei giudici, e che prepara accetta solo tre giudici.

Perche' esiste. applica chiude i punti su cui i giudici concordano e li firma nel registro: il
registro e' cio' che l'obiettivo promette - chi ha deciso e su quale prova -, e la regola e' tre su
tre. La firma deve poggiare sui file dei giudici: un esito.json che dichiara tre giudici dove ce n'e'
uno, verdetti o letture che i file non dicono, una proposta nel registro diversa da quella che i
giudici hanno visto, non devono poter chiudere un punto. Un esito scritto da una persona, o una
chiusura che la persona ha annullato, non si toccano; la correzione composta dalle letture chiude il
punto solo se sta alla lettera, spazi compresi, in tutte e tre le letture, e il registro lo dice;
altrimenti va fra le proposte accanto al registro, con la prova che l'ha confermata, e il punto resta
aperto. Ogni prova prepara in una cartella temporanea un giro di giudici
finto - _segreto/esito.json con un punto vero, i suoi verdetti e le sue letture, e i file delle
letture dei giudici - e un documento con il registro, verifica.json e il .md, lancia applica in un
processo e confronta la riga del registro e il messaggio con l'atteso. Le ultime prove leggono un file
di letture con una testata fuori forma, e lanciano prepara con cinque giudici, che deve fermarsi senza
scrivere niente. In coda, il confronto pieno con cui i giudici decidono: che cosa conta - la punteggiatura,
la separazione fra le parole, il livello, i segni sopra le lettere per famiglia e per carattere coperto - e
che cosa no, e i verdetti che ne vengono. giudici.py importa verifica.py, che vuole pypdfium2: la prova gli
da' un modulo finto, perche' applica non apre il PDF.

Uso:  python -I prova_giudici.py        esce con 1 se una prova non passa
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ESITI = []
CAMPI = ["id", "pagina", "md", "prima", "dopo", "esito", "chi", "quando", "commento"]
A = chr(10)

GUIDA = r"""
import argparse, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import giudici
giudici.applica(argparse.Namespace(cartella=sys.argv[2], lavoro=sys.argv[3], prova=sys.argv[4] == "si"))
"""


def ambiente(**altro):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VERBATIMD_")}
    env.update(altro)
    return env


def lettura(verdetto, md):
    """La lettura di un giudice che da' il verdetto voluto su un punto il cui .md e' md."""
    return {"md ok": {"testo": md}, "md diverso": {"testo": "zzz qqq"}}.get(verdetto, {})


def scrivi_letture(giro, rid, letture):
    """I file dei giudici, uno per giudice, nella forma che le istruzioni chiedono."""
    (giro / "letture").mkdir(exist_ok=True)
    for g, x in enumerate(letture[:3], 1):
        f = giro / "letture" / f"lotto-1-giudice-{g}.txt"
        prima = f.read_text(encoding="utf-8") if f.exists() else ""
        corpo = "".join(f"{k}: {v}" + A for k, v in x.items())
        f.write_text(prima + (f"=== {rid}" + A + corpo if x else ""), encoding="utf-8")


def documento(lavoro, cartella, nome, riga, md, verifica):
    raw = lavoro / cartella / "_raw"
    raw.mkdir(parents=True, exist_ok=True)
    suff = f"-{nome}" if nome else ""
    with open(raw / f"registro{suff}.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=CAMPI, delimiter=";")
        w.writeheader()
        if riga is not None:
            w.writerow(riga)
    (raw / f"verifica{suff}.json").write_text(json.dumps({"punti": [verifica]}), encoding="utf-8")
    (lavoro / cartella / (f"{nome}.md" if nome else "testo.md")).write_text(md + A, encoding="utf-8")
    return raw / f"registro{suff}.csv"


def lancia(giro, lavoro, prova=False):
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA, str(QUI), str(giro), str(lavoro),
                        "si" if prova else "no"], capture_output=True, env=ambiente(VERBATIMD_LAVORO=str(lavoro)))
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def esito(nome, bene, dettaglio):
    ESITI.append(bene)
    print(("ok    " if bene else "FALLITA ") + nome)
    if not bene:
        print("      " + dettaglio[-900:])


def caso(nome, verdetti, atteso, unanime=None, messaggio=None, letture=None, file_letture=None, senza_file=False,
         md="x", elemento=None, riga=None, cartella="doc", prova=False, registro_vuoto=False, verifica=None,
         testo_md=None, proposta=None, proposte_prima=None):
    """Un punto vero, i suoi verdetti e le sue letture (per difetto, quelle che danno i verdetti, uguali in
    esito.json e nei file dei giudici), e i campi attesi della riga del registro dopo applica; messaggio e'
    un pezzo che l'uscita deve portare. proposta, se c'e', sono i campi attesi della riga del punto nel file
    delle proposte accanto al registro; {} vuol dire che il file non deve esserci."""
    with tempfile.TemporaryDirectory() as t:
        T = Path(t)
        giro, lavoro = T / "giro", T / "lavoro"
        (giro / "_segreto").mkdir(parents=True)
        letture = [lettura(v, md) for v in verdetti] if letture is None else letture
        it = {"vero": True, "documento": cartella, "punto": "P1", "lotto": 1, "rid": "R0001", "domanda": "trascrivi",
              "forma": "md", "verdetti": verdetti, "letture": letture, "nota": "", "candidati": {"md": md}}
        if unanime != "nessuno":
            it["unanime"] = verdetti[0] if unanime is None else unanime
        it.update(elemento or {})
        (giro / "_segreto" / "esito.json").write_text(json.dumps([it]), encoding="utf-8")
        if not senza_file:
            scrivi_letture(giro, "R0001", letture if file_letture is None else file_letture)
        # un giro coerente: il testo del PDF e la seconda lettura che esito.json porta sono quelli di verifica.json
        verifica = dict(verifica or {"id": "P1", "nota": ""})
        if "contesto" in (elemento or {}) and "blocco_md" not in verifica:
            verifica["blocco_md"] = 0
        for k in ("pdf", "c"):
            if k in (elemento or {}) and k not in verifica:
                verifica[k] = elemento[k]
        f = documento(lavoro, cartella, None, None if registro_vuoto else dict({"id": "P1", "pagina": "1", "md": md},
                      **{k: v for k, v in (riga or {}).items() if v is not None}), testo_md or md,
                      verifica or {"id": "P1", "nota": ""})
        if riga and None in riga.values():
            # una riga con un campo in piu' dell'intestazione: un «;» senza virgolette nel commento
            f.write_text(f.read_text(encoding="utf-8-sig").rstrip(A) + ";coda del commento" + A, encoding="utf-8-sig")
        prima_di_applica = f.read_text(encoding="utf-8-sig")
        if proposte_prima is not None:
            f.with_name("proposte-giudici.csv").write_text(proposte_prima, encoding="utf-8")
        rc, out = lancia(giro, lavoro, prova)
        testo_reg = f.read_text(encoding="utf-8-sig")
        with open(f, encoding="utf-8-sig", newline="") as h:
            letta = next(csv.DictReader(h, delimiter=";"), {})
        if registro_vuoto:
            bene = rc == 0 and testo_reg.startswith(";".join(CAMPI))
        elif riga and None in riga.values():
            bene = rc == 0 and testo_reg == prima_di_applica
        else:
            # la riga del punto deve restare nel registro, e il messaggio dice dove e' andato il punto
            bene = rc == 0 and letta.get("id") == "P1" and all(atteso[k](letta.get(k, "")) for k in atteso)
        f_prop = f.with_name("proposte-giudici.csv")
        prop = {}
        if f_prop.exists():
            with open(f_prop, encoding="utf-8-sig", newline="") as h:
                prop = next((x for x in csv.DictReader(h, delimiter=";") if x.get("id") == "P1"), {})
        if proposte_prima is not None:
            bene = bene and f_prop.read_text(encoding="utf-8") == proposte_prima
        if proposta is not None:
            bene = bene and ((not f_prop.exists()) if proposta == {} else
                             bool(prop) and all(proposta[k](prop.get(k, "")) for k in proposta))
        esito(nome, bene and (messaggio is None or messaggio in out),
              f"uscita {rc}; riga {letta}; registro {testo_reg!r}; proposta {prop}" + A + "      " + out.strip())


VETO_ATTESO = "veto"
# i verdetti della guida del confronto pieno: la firma delle lettere decide, il confronto pieno toglie
VERDETTI_ATTESI = {"segno perso": "veto", "ordine di apice e pedice": "md diverso", "barra che manca": "veto",
                   "punto sopra l'ultimo simbolo": "veto", "spazio perso dopo un accento": "veto",
                   "proposta del punto, letta con il punto": "entrambe", "proposta del punto, letta senza": "entrambe",
                   "scelta con un segno in piu' nella lettura": "veto", "scelta letta com'e' la proposta": "dopo"}
APERTO = {"esito": lambda v: v == "", "chi": lambda v: v == ""}

caso("un giudice solo: il punto non si chiude, va alla persona", ["md ok"], APERTO,
     messaggio="letto da 1 giudici e non da 3: alla persona")
caso("due giudici concordi: il punto non si chiude, va alla persona", ["md ok"] * 2, APERTO,
     messaggio="letto da 2 giudici e non da 3: alla persona")
caso("tre giudici concordi: il registro dice «giudici 3/3» e «dei 3 giudici»", ["md ok"] * 3,
     {"esito": lambda v: v == "ok", "chi": lambda v: v == "giudici 3/3",
      "commento": lambda v: v.endswith("lettura dei 3 giudici")})
caso("cinque giudici concordi: il punto non si chiude, va alla persona", ["md ok"] * 5, APERTO,
     messaggio="letto da 5 giudici e non da 3: alla persona")

caso("tre giudici discordi, anche con un esito.json che li dice unanimi: il punto va alla persona",
     ["md ok", "md ok", "md diverso"], APERTO, unanime="md ok",
     messaggio="giudici non concordi o domanda senza risposta: alla persona")
caso("due giudici contro uno, l'ultimo per il .md: il punto non si chiude, va alla persona",
     ["md diverso", "md diverso", "md ok"], APERTO,
     messaggio="giudici non concordi o domanda senza risposta: alla persona")
caso("tre giudici che confermano il .md, con un esito.json che dice «dopo»: vale cio' che dicono i giudici",
     ["md ok"] * 3, {"esito": lambda v: v == "ok", "chi": lambda v: v == "giudici 3/3"}, unanime="dopo")
caso("tre giudici che non hanno letto, con un esito.json che li dice unanimi: il punto va alla persona",
     ["manca"] * 3, APERTO, unanime="md ok", messaggio="giudici non concordi o domanda senza risposta: alla persona")
caso("tre «contenuto» su una domanda di natura: il punto va alla persona, e il messaggio dice perche'",
     ["contenuto"] * 3, APERTO, letture=[{"natura": "contenuto"}] * 3, elemento={"domanda": "natura"},
     messaggio="i giudici dicono che e' contenuto del documento: alla persona")

# La firma poggia sui file dei giudici: esito.json da solo non chiude un punto
caso("tre verdetti e una lettura sola: il punto non si chiude, va alla persona", ["md diverso"] * 3, APERTO,
     letture=[{"testo": "the valve was closed quickly"}], md="the valve was c1osed quickly",
     elemento={"pdf": "the valve was closed quickly"},
     messaggio="letto da 1 giudici e non da 3: alla persona")
caso("verdetti che le letture non dicono: il punto non si chiude, va alla persona", ["md ok"] * 3, APERTO,
     letture=[{"testo": "zzz qqq"}] * 3,
     messaggio="i verdetti di esito.json non sono quelli delle letture: alla persona")
caso("letture di esito.json diverse da quelle dei file dei giudici: il punto va alla persona", ["md ok"] * 3, APERTO,
     file_letture=[{"testo": "zzz qqq"}] * 3,
     messaggio="le letture di esito.json non sono quelle dei file dei giudici: alla persona")
caso("senza i file dei giudici il punto non si chiude, va alla persona", ["md ok"] * 3, APERTO, senza_file=True,
     messaggio="nei file del lotto ci sono 0 giudici e non 3: alla persona")

# Le chiusure che applica scrive: il margine, e il .md confermato dai tre
caso("tre giudici dicono margine: il registro dice «ok» e che il testo di margine non va nel .md", ["margine"] * 3,
     {"esito": lambda v: v == "ok", "chi": lambda v: v == "giudici 3/3", "commento": lambda v: v.startswith("testo di margine")},
     letture=[{"natura": "margine"}] * 3, elemento={"domanda": "natura"})
SCELTA_PRIMA = {"forma": "scelta", "candidati": {"md": "the valve was closed quickly", "prima": "closed", "dopo": "shut"},
                "contesto": ["was ", " quickly"]}
caso("tre giudici per il .md contro la proposta: il registro dice «ok», il .md coincide", ["prima"] * 3,
     {"esito": lambda v: v == "ok", "commento": lambda v: v.endswith("lettura dei 3 giudici")},
     letture=[{"testo": "the valve was closed quickly"}] * 3, md="the valve was closed quickly", elemento=SCELTA_PRIMA,
     riga={"prima": "closed", "dopo": "shut"})
# Le due guardie sui caratteri che si confondono: l'immagine non decide fra l e 1, o e 0
SOSIA = {"forma": "scelta", "candidati": {"md": "a value of l00 units", "prima": "l00", "dopo": "100"},
         "contesto": ["of ", " units"]}
caso("tre giudici per il .md, che dalla proposta differisce solo per caratteri che si confondono: alla persona", ["prima"] * 3,
     APERTO, letture=[{"testo": "a value of l00 units"}] * 3, md="a value of l00 units", elemento=SOSIA,
     riga={"prima": "l00", "dopo": "100"}, messaggio="su caratteri che si confondono: alla persona")
caso("tre giudici per il .md, e il testo del PDF dice un carattere che si confonde: alla persona", ["md ok"] * 3, APERTO,
     md="a value of l00 units", letture=[{"testo": "a value of l00 units"}] * 3,
     elemento={"nota": "solo nel PDF: '1' solo nel .md: 'l'"},
     messaggio="caratteri che si confondono): alla persona")

# «md ok» non basta quando i giudici leggono anche cio' che il testo del PDF ha e il .md no
caso("una formula a cui manca l'esponente che i giudici leggono non si chiude «ok»", ["md ok"] * 3, APERTO,
     md="$$E = mc$$", letture=[{"testo": "$$E = mc^{2}$$"}] * 3, elemento={"tipo": "formula", "nota": "solo nel PDF: '2'"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
caso("un testo a cui manca il numero al bordo, che i giudici leggono, non si chiude «ok»", ["md ok"] * 3, APERTO,
     md="Results of the test", letture=[{"testo": "3.2 Results of the test"}] * 3, elemento={"nota": "solo nel PDF: '3.2'"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
# senza contesto il candidato piu' lungo non decide: il giudice puo' averlo visto altrove nel ritaglio
caso("senza contesto, il candidato piu' lungo letto altrove nel ritaglio non chiude il punto", ["entrambe"] * 3, APERTO,
     md="at 100 K the 100 samples", letture=[{"testo": "at 10 K the 100 samples"}] * 3,
     elemento={"forma": "scelta", "candidati": {"md": "at 100 K the 100 samples", "prima": "100", "dopo": "10"},
               "contesto": ["", ""]}, riga={"prima": "100", "dopo": "10"},
     messaggio="i giudici concordano che si vedono tutti e due i candidati: alla persona")

# Un file dei giudici che non e' in UTF-8: i suoi punti alla persona, con il nome del file, e il riepilogo esce
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([{
        "vero": True, "documento": "doc", "punto": "P1", "lotto": 1, "rid": "R0001", "domanda": "trascrivi", "forma": "md",
        "verdetti": ["md ok"] * 3, "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}}]), encoding="utf-8")
    scrivi_letture(giro, "R0001", [{"testo": "x"}] * 3)
    f = giro / "letture" / "lotto-1-giudice-2.txt"
    f.write_bytes(f.read_bytes() + bytes([0xE8]))
    documento(lavoro, "doc", None, {"id": "P1", "pagina": "1", "md": "x"}, "x", {"id": "P1", "nota": ""})
    rc, out = lancia(giro, lavoro)
    esito("un file dei giudici che non e' in UTF-8: il punto va alla persona, il messaggio nomina il file, e non si ferma",
          rc == 0 and "lotto-1-giudice-2.txt non e' in UTF-8" in out and "Traceback" not in out,
          f"uscita {rc}" + A + "      " + out.strip()[-400:])

# la nota dei giri veri viene da verifica.json, non da esito.json: la guardia sui caratteri che si confondono la legge li'
caso("la nota di verifica.json con un carattere che si confonde manda il punto alla persona", ["md ok"] * 3, APERTO,
     md="a value of l00 units", letture=[{"testo": "a value of l00 units"}] * 3,
     verifica={"id": "P1", "nota": "solo nel PDF: '1' solo nel .md: 'l'"},
     messaggio="caratteri che si confondono): alla persona")
# la guardia della formula, senza la nota: la lettura deve coincidere con il blocco
caso("una formula senza nota, che i giudici leggono con un esponente in piu', va alla persona", ["md ok"] * 3, APERTO,
     md="$$E = mc$$", letture=[{"testo": "$$E = mc^{2}$$"}] * 3, elemento={"tipo": "formula"},
     messaggio="formula: la lettura dei giudici ha piu' del .md: alla persona")
# la proposta che toglie soltanto, senza contesto da una parte, non si distingue da un pezzo che manca: i verdetti
# si ricavano qui dalle letture, senza quelli di esito.json, perche' e' verdetto() che deve dire «nessuna»
caso("una proposta che toglie soltanto, con il contesto da una parte sola, va alla persona", ["nessuna"] * 3, APERTO,
     md="$x$ Q air in the duct", letture=[{"testo": "air in the duct"}] * 3,
     elemento={"forma": "scelta", "candidati": {"md": "$x$ Q air in the duct", "prima": "Q air in", "dopo": "air in"},
               "contesto": ["", " the"], "verdetti": None}, unanime="nessuno", riga={"prima": "Q air in", "dopo": "air in"},
     messaggio="(nessuno dei due candidati, o una proposta che toglie soltanto")

# Tre chiusure firmate «giudici 3/3» su cio' che i tre non hanno letto: un carattere dichiarato illeggibile con
# «[?]», un candidato piu' lungo quando la lettura porta ancora di piu' dalla parte senza contesto, e due segni
# che il .md non ha e che la nota porta in un pezzo solo
ILL = "measured at 1[?]0 K in air"
caso("tre letture con «[?]» sul carattere che decide non chiudono la proposta: alla persona", ["illeggibile"] * 3,
     dict(APERTO, dopo=lambda v: v == "10"), md="measured at 100 K in air",
     letture=[{"testo": ILL, "dubbi": "la seconda cifra non si legge"}] * 3, unanime="nessuno",
     elemento={"forma": "scelta", "candidati": {"md": "measured at 100 K in air", "prima": "100", "dopo": "10"},
               "contesto": ["at ", " K"]}, riga={"prima": "100", "dopo": "10"},
     verifica={"id": "P1", "nota": "", "blocco_md": 0},
     messaggio="un giudice dichiara un carattere illeggibile con")
caso("tre letture con «[?]» sul carattere che decide non confermano il .md: alla persona", ["illeggibile"] * 3,
     APERTO, md="measured at 10 K in air", letture=[{"testo": ILL}] * 3, unanime="nessuno",
     elemento={"forma": "scelta", "candidati": {"md": "measured at 10 K in air", "prima": "10", "dopo": "100"},
               "contesto": ["at ", " K"]}, riga={"prima": "10", "dopo": "100"},
     verifica={"id": "P1", "nota": "", "blocco_md": 0},
     messaggio="un giudice dichiara un carattere illeggibile con")
caso("una sola lettura su tre con «[?]» basta a mandare il punto alla persona", ["md ok", "md ok", "illeggibile"],
     APERTO, md="at 100 K", letture=[{"testo": "at 100 K"}, {"testo": "at 100 K"}, {"testo": "at 1[?]0 K"}],
     unanime="nessuno", messaggio="un giudice dichiara un carattere illeggibile con")
H2O = r"the H $\rho$ flow"
caso("il candidato piu' lungo non vince con il contesto da una parte sola: la lettura porta ancora di piu'",
     ["entrambe"] * 3, dict(APERTO, dopo=lambda v: v == "H₂"), md=H2O,
     letture=[{"testo": r"the H₂O $\rho$ flow"}] * 3, unanime="nessuno",
     elemento={"forma": "scelta", "candidati": {"md": H2O, "prima": "H", "dopo": "H₂"}, "contesto": ["the ", ""]},
     riga={"prima": "H", "dopo": "H₂"}, verifica={"id": "P1", "nota": "", "blocco_md": 0},
     messaggio="i giudici concordano che si vedono tutti e due i candidati: alla persona")
caso("due segni che i tre leggono e il .md no, scritti dalla nota in un pezzo solo: alla persona", ["md ok"] * 3, APERTO,
     md="15 C at noon", letture=[{"testo": "the temperature T = −15 C at noon"}] * 3,
     verifica={"id": "P1", "nota": "segni solo nel PDF: '=−'  solo nel .md: ''"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")

# Le guardie della correzione costruita dalle letture: per ogni caso le tre letture concordano e il testo del PDF
# le conferma, e la correzione non si costruisce: i livelli di un apice, la virgola e il punto, un carattere rotto
# tolto; e due casi, i bordi del pezzo e una parola incollata, che ferma anche la guardia degli spazi
GUIDA_COSTRUITA = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
casi = [("10 m2 c1osed", "10 m\u00b2 closed", "a room of 10 m2 c1osed"),
        ("1,5 kg", "1.5 kg", "it weighs 1,5 kg"),
        ("m\ufffd flow", "m flow", "the m\ufffd flow rate"),
        ("$\\alpha$1-", "$\\alpha$$\\alpha-$1-", "zz $\\alpha$1- qq"),
        ("of first", "of a first", "the start of first")]
esiti = []
for md, letta, blocco in casi:
    it = {"candidati": {"md": md}, "letture": [{"testo": letta}] * 3, "pdf": letta, "c": ""}
    esiti.append(giudici.correzione_dai_giudici(it, blocco))
print(json.dumps(esiti))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_COSTRUITA, str(QUI)], capture_output=True, env=ambiente())
try:
    visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = None
esito("cinque correzioni costruite che le guardie fermano non si scrivono", visti == [None] * 5,
      str(visti) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# due errori di MinerU nello stesso tratto, una lettera sbagliata e una legatura persa: «200 mm a er» per «200 μm
# after». I tre giudici leggono un paragrafo intero, con «$\mu$m» in LaTeX, e la seconda lettura conferma: la correzione
# si costruisce e sta alla lettera nelle tre letture. Senza la conferma di una delle due letture delle macchine, no
GUIDA_DUE_ERRORI = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
lettura = ("Images under the lens show that the gel forms wide pores ranging from 50 to 200 $\\mu$m after "
           "curing, which ensures a smooth drying cycle and leaves room for the water.")
w = "forms wide pores ranging from 50 to 200 mm a er curing, which ensures a smooth"
blocco = "Images under the lens show that the gel " + w + " drying cycle and leaves room for the water."
pdf = "forms wide pores ranging from 50 to 200 μma□er□□curing, which ensures a sm"
esiti = []
for c in ("forms wide pores ranging from 50 to 200 μm after curing, which ensures a ",
          "forms wide pores ranging from 50 to 200 mm a er curing, which ensures a "):
    it = {"candidati": {"md": w}, "letture": [{"testo": lettura}] * 3, "pdf": pdf, "c": c}
    esiti.append(giudici.correzione_dai_giudici(it, blocco))
print(json.dumps(esiti))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DUE_ERRORI, str(QUI)], capture_output=True, env=ambiente())
try:
    visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = None
esito("una lettera sbagliata e una legatura persa nello stesso tratto, che i tre leggono e la seconda lettura "
      "conferma, fanno una correzione che entra da sola; senza la conferma, no",
      visti is not None and visti[1] is None and (visti[0] or {}).get("prima") == "mm a er"
      and (visti[0] or {}).get("dopo") == "μm after" and (visti[0] or {}).get("alla_lettera") is True
      and (visti[0] or {}).get("prova") == "la seconda lettura conferma",
      str(visti) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# un segno meno solo nel testo del PDF, che i tre leggono, non si chiude «ok»; un apostrofo nella nota non spegne la
# guardia dei caratteri che si confondono; una formula in linea va alla persona con il suo motivo
caso("un meno che i tre leggono e il .md no: alla persona", ["md ok"] * 3, APERTO,
     md="15 C at noon", testo_md="the temperature was 15 C at noon",
     letture=[{"testo": "the temperature was \u221215 C at noon"}] * 3,
     verifica={"id": "P1", "nota": "solo nel PDF: '\u2212'  solo nel .md: ''"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
caso("un apostrofo nella nota non spegne la guardia dei caratteri che si confondono", ["md ok"] * 3, APERTO,
     md="it's l00 units", letture=[{"testo": "it's l00 units"}] * 3,
     verifica={"id": "P1", "nota": "solo nel PDF: 't's 1'  solo nel .md: 't's l'"},
     messaggio="caratteri che si confondono): alla persona")
caso("una formula in linea va alla persona, con il motivo della formula in linea", ["md ok"] * 3, APERTO,
     md="$x^{2}$", testo_md="the area is $x^{2}$ square metres here",
     letture=[{"testo": "the area is $x^{2}$ square metres here"}] * 3, elemento={"tipo": "formula in linea"},
     messaggio="formula in linea: nella lettura della frase la formula non si isola")

# Altre guardie della correzione costruita: il pezzo che non e' unico nel blocco, in correzione_generale (un segno
# nuovo) e nello scambio di caratteri; gli spazi della lettura; i livelli in correzione_generale
GUIDA_COSTRUITA2 = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
casi = [("T300", "T=300", "T300 and T300"),
        ("the c1osed valve", "the closed valve", "the c1osed valve and the c1osed valve"),
        ("the temperature T 300 K was", "the temperature T = 300 K was", "the temperature T 300 K was"),
        ("A B", "A/B C", "zz A B qq"),
        ("T300 m2", "T=300 m\u00b2", "zz T300 m2 qq"),
        ("c1osedvalve", "closed valve", "the c1osedvalve here")]
esiti = []
for md, letta, blocco in casi:
    it = {"candidati": {"md": md}, "letture": [{"testo": letta}] * 3, "pdf": letta, "c": ""}
    esiti.append(giudici.correzione_dai_giudici(it, blocco))
print(json.dumps(esiti))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_COSTRUITA2, str(QUI)], capture_output=True, env=ambiente())
try:
    visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = None
esito("un pezzo non unico o un livello diverso fermano la correzione composta; uno spazio fuori posto la lascia "
      "composta ma non alla lettera nelle tre letture, cioe' una proposta",
      isinstance(visti, list) and len(visti) == 6 and [visti[k] for k in (0, 1, 4)] == [None] * 3
      and all(isinstance(visti[k], dict) and visti[k].get("alla_lettera") is False for k in (2, 3, 5)),
      str(visti) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:])

# un segno chiave solo nel testo del PDF, che i tre leggono, non si chiude «ok»; una formula a parte non si sceglie
# se la lettura ha piu' del candidato; due risposte per lo stesso nome, un file in conflitto, un campo in grassetto
caso("un ≈ che i tre leggono e il .md no: alla persona", ["md ok"] * 3, APERTO,
     md="300 K was measured", letture=[{"testo": "\u2248300 K was measured"}] * 3,
     verifica={"id": "P1", "nota": "segni solo nel PDF: '\u2248'  solo nel .md: ''"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
# lo stesso per una tilde e per un primo, comunque i giudici li scrivano; se il .md li ha, scritti in un altro modo, il punto si chiude
SENZA_IL_SEGNO = (("~", "300 K was measured", "~300 K was measured"), ("~", "300 K was measured", r"$\sim$300 K was measured"), ("′", "300 K was T", "300 K was T′"), ("′", "300 K was T", r"300 K was T$^{\prime}$"))
for segno, scritto, letto in SENZA_IL_SEGNO:
    caso(f"un «{segno}» che i tre leggono, «{letto}», e il .md no: alla persona", ["md ok"] * 3, APERTO, md=scritto, letture=[{"testo": letto}] * 3,
         verifica={"id": "P1", "nota": f"segni solo nel PDF: '{segno}'  solo nel .md: ''"}, messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
caso("un «~» che il .md ha come i tre lo leggono, scritto in un altro modo, non ferma il punto", ["md ok"] * 3, {"esito": lambda v: v == "ok"}, md="∼300 K was measured",
     letture=[{"testo": "~300 K was measured"}] * 3, verifica={"id": "P1", "nota": "segni solo nel PDF: '~'  solo nel .md: ''"})
caso("una formula a parte con la proposta, che i giudici leggono con un esponente in piu': alla persona", ["dopo"] * 3,
     APERTO, md="$$a = l0$$", letture=[{"testo": "$$a = 10^{2}$$"}] * 3,
     elemento={"tipo": "formula", "forma": "scelta", "candidati": {"md": "$$a = l0$$", "prima": "$$a = l0$$", "dopo": "$$a = 10$$"},
               "contesto": ["", ""]}, riga={"prima": "$$a = l0$$", "dopo": "$$a = 10$$"},
     messaggio="formula: la lettura dei giudici ha piu' del candidato scelto: alla persona")
_guida = GUIDA
for nome_caso, ritocco, atteso, messaggio in (
        ("due risposte per lo stesso nome nel file di un giudice: alla persona",
         "f.write_text(f.read_text(encoding='utf-8') + '=== R0001' + chr(10) + 'testo: y' + chr(10), encoding='utf-8')",
         APERTO, "ha due risposte per R0001: alla persona"),
        ("il file di un giudice con i marcatori di un conflitto: alla persona",
         "f.write_text('<<<<<<< HEAD' + chr(10) + f.read_text(encoding='utf-8') + '=======' + chr(10) + '>>>>>>> altro' + chr(10), encoding='utf-8')",
         APERTO, "porta i marcatori di un conflitto: alla persona"),
        ("un campo «**Dubbi:**» in grassetto non entra nel testo letto",
         "[g.write_text(g.read_text(encoding='utf-8').replace('dubbi:', '**Dubbi:**'), encoding='utf-8') for g in f.parent.glob('*.txt')]",
         {"esito": lambda v: v == "ok"}, None)):
    GUIDA = _guida.replace("import giudici" + chr(10), "import giudici" + chr(10) + "from pathlib import Path" + chr(10)
                           + "f = Path(sys.argv[2]) / 'letture' / 'lotto-1-giudice-1.txt'" + chr(10) + ritocco + chr(10), 1)
    caso(nome_caso, ["md ok"] * 3, atteso, md="the valve was closed",
         letture=[{"testo": "the valve was closed", "dubbi": "forse c1osed"}] * 3, messaggio=messaggio)
GUIDA = _guida

# decidi: le letture concordi danno l'unanime, e un file in conflitto non ferma la misura (le sue letture mancano);
# un separatore lungo non e' un conflitto; un asterisco in testa alla lettura resta
GUIDA_DECIDI = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")  # decidi stampa la sua misura, con le frecce
g = Path(sys.argv[2])
(g / "_segreto").mkdir(parents=True)
(g / "letture").mkdir()
el = [{"vero": False, "verita": "md ok", "errore": "nessuno", "documento": "doc", "punto": "Q1", "lotto": 1, "rid": "R0001",
       "domanda": "trascrivi", "forma": "md", "candidati": {"md": "the valve"}, "tipo": "testo", "pagina": 1, "nota": ""},
      {"vero": True, "documento": "doc", "punto": "P1", "lotto": 1, "rid": "R0002", "domanda": "trascrivi", "forma": "md",
       "candidati": {"md": "x y"}, "tipo": "testo", "pagina": 1, "nota": "", "md": "x y"}]
(g / "_segreto" / "elementi.json").write_text(json.dumps({"giudici": 3, "lotti": 1, "elementi": el}), encoding="utf-8")
esiti = []
for conflitto in (False, True):
    for k in (1, 2, 3):
        corpo = "=== R0001" + chr(10) + "testo: the valve" + chr(10) + "==========" + chr(10) + "=== R0002" + chr(10) + "testo: x y" + chr(10)
        if conflitto and k == 3:
            corpo = "<<<<<<< HEAD" + chr(10) + corpo + "=======" + chr(10) + ">>>>>>> altro" + chr(10)
        (g / "letture" / f"lotto-1-giudice-{k}.txt").write_text(corpo, encoding="utf-8")
    giudici.decidi(argparse.Namespace(cartella=str(g)))
    esiti.append([x.get("unanime") for x in json.loads((g / "_segreto" / "esito.json").read_text(encoding="utf-8"))])
f = g / "asterisco.txt"
f.write_text("=== R0003" + chr(10) + "testo: *p < 0.05 vs control" + chr(10), encoding="utf-8")
esiti.append(giudici.leggi_letture(f)["R0003"]["testo"])
print(json.dumps(esiti))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DECIDI, str(QUI), str(Path(t) / "giro"), "-", "no"],
                       capture_output=True, env=ambiente())
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visti = None
    esito("decidi: le letture concordi danno l'unanime, un file in conflitto non ferma la misura; un asterisco della lettura resta",
          visti == [["md ok", "md ok"], [None, None], "*p < 0.05 vs control"] and "le letture non si leggono" in out, out[-500:])

# la nota di verifica.json vince su quella di esito.json; un secondo «testo:» nella stessa risposta non si legge;
# nel ramo «nessuna» la correzione costruita parte dal pezzo con il suo contesto
caso("una nota in esito.json non sostituisce quella di verifica.json", ["md ok"] * 3, APERTO,
     md="a value of l00 units", letture=[{"testo": "a value of l00 units"}] * 3, elemento={"nota": "nessuna differenza"},
     verifica={"id": "P1", "nota": "solo nel PDF: '1' solo nel .md: 'l'"}, messaggio="caratteri che si confondono): alla persona")
GUIDA_DUE_TESTI = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
from pathlib import Path
f = Path(sys.argv[2]) / "l.txt"
f.write_text("=== R0001" + chr(10) + "testo: prima immagine" + chr(10) + "Immagine R0002" + chr(10) + "testo: seconda immagine" + chr(10), encoding="utf-8")
print(json.dumps(giudici.leggi_letture(f).get("R0001")))
"""
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DUE_TESTI, str(QUI), t, "-", "no"], capture_output=True, env=ambiente())
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        visto = None
    esito("un secondo «testo:» nella stessa risposta: la risposta non si legge, e lo si dice",
          visto == {"__due_risposte__": "si"} and "un secondo campo" in out, out[-300:])
SCELTA_ALTROVE = {"forma": "scelta", "candidati": {"md": "the door closed and the valve was c1osed", "prima": "c1osed", "dopo": "cl0sed"},
                  "contesto": ["was ", ""], "pdf": "the door closed and the valve was clased", "c": "the door closed and the valve was cl0sed"}
caso("nel ramo «nessuna» la correzione non si allinea a un'altra parola del ritaglio", ["nessuna"] * 3,
     {"dopo": lambda v: v != "closed"}, md="the door closed and the valve was c1osed",
     letture=[{"testo": "the door closed and the valve was clased"}] * 3,
     elemento=dict(SCELTA_ALTROVE, verdetti=None), unanime="nessuno", riga={"prima": "c1osed", "dopo": "cl0sed"},
     verifica={"id": "P1", "nota": "", "blocco_md": 0})

# un esito.json ritoccato: il testo del PDF che conferma una correzione e il pezzo confrontato vengono da verifica.json
caso("un testo del PDF ritoccato in esito.json non conferma una correzione costruita", ["md diverso"] * 3, APERTO,
     md="the ratio AB is high", letture=[{"testo": "the ratio A/B is high"}] * 3,
     elemento={"pdf": "the ratio A/B is high", "c": "the ratio A/B is high"},
     verifica={"id": "P1", "nota": "", "blocco_md": 0, "pdf": "the ratio AB is high", "c": "the ratio AB is high"})
caso("un pezzo del .md ritoccato in esito.json, che non porta il testo del punto: alla persona", ["md ok"] * 3, APERTO,
     md="the valve", testo_md="the valve was c1osed quickly", letture=[{"testo": "the valve was closed quickly"}] * 3,
     verifica={"id": "P1", "nota": "", "md": "c1osed"}, messaggio="il pezzo confrontato dai giudici non porta il testo del punto")
# tre letture diverse non costruiscono una correzione; la regola del contesto vale nei due versi; una lettura vuota non decide
GUIDA_VARIE_G = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
it = {"candidati": {"md": "the ratio AB is high"}, "pdf": "the ratio A/B is high", "c": "",
      "letture": [{"testo": "the ratio A/B is high"}, {"testo": "the ratio A|B is high"}, {"testo": "the ratio A|B is high"}]}
diverse = giudici.correzione_dai_giudici(it, "the ratio AB is high")
h = {"domanda": "trascrivi", "forma": "scelta", "candidati": {"prima": "H", "dopo": "H₂"}, "contesto": ["", ""]}
h2 = {"domanda": "trascrivi", "forma": "scelta", "candidati": {"prima": "H₂", "dopo": "H"}, "contesto": ["", ""]}
lettura = {"testo": "the H₂ flow and the H atom"}
vuota = giudici.verdetto({"domanda": "trascrivi", "forma": "md", "candidati": {"md": "x"}}, {"testo": "", "dubbi": "immagine vuota"})
print(json.dumps([diverse, giudici.verdetto(h, lettura), giudici.verdetto(h2, lettura), vuota]))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_VARIE_G, str(QUI), "-", "-", "no"], capture_output=True, env=ambiente())
try:
    visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = None
esito("tre letture diverse non costruiscono una correzione; il contesto vale nei due versi; una lettura vuota non decide",
      visti == [None, "entrambe", "entrambe", "manca"], str(visti) + " " + r.stderr.decode("utf-8", "replace")[-300:])

# una proposta che aggiunge soltanto, con il contesto vuoto dalla parte dell'aggiunta, e una lettura con un'altra
# aggiunta: non si chiude «ok»; un «%» che i tre leggono e il .md no: alla persona; un contesto svuotato in esito.json:
# alla persona; un .md in conflitto: alla persona
caso("una proposta che aggiunge soltanto, e la lettura con un'altra aggiunta: non si chiude «ok»", ["nessuna"] * 3, APERTO,
     md="the value $x$", letture=[{"testo": "the value $x^{2}$"}] * 3,
     elemento={"forma": "scelta", "candidati": {"md": "the value $x$", "prima": "$x$", "dopo": "$x_{1}$"}, "contesto": ["value ", ""],
               "verdetti": None}, unanime="nessuno", riga={"prima": "$x$", "dopo": "$x_{1}$"})
caso("un per cento che i tre leggono e il .md no: alla persona", ["md ok"] * 3, APERTO,
     md="rate of 15", testo_md="the rate of 15 here", letture=[{"testo": "the rate of 15% here"}] * 3,
     verifica={"id": "P1", "nota": "solo nel PDF: '%'  solo nel .md: ''"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
caso("un contesto svuotato in esito.json: alla persona", ["dopo"] * 3, APERTO,
     md="the door closed and the valve was c1osed", letture=[{"testo": "the door closed and the valve was clased"}] * 3,
     elemento={"forma": "scelta", "candidati": {"md": "x", "prima": "c1osed", "dopo": "closed"}, "contesto": ["", ""],
               "verdetti": None}, unanime="nessuno", riga={"prima": "c1osed", "dopo": "closed"},
     verifica={"id": "P1", "nota": "", "blocco_md": 0}, messaggio="il contesto di esito.json non e' quello del .md: alla persona")
caso("un .md con i marcatori di un conflitto: alla persona", ["md ok"] * 3, APERTO,
     md="the valve was closed", testo_md="<<<<<<< HEAD" + A + "the valve was closed" + A + "=======" + A + "the valve was c1osed"
     + A + ">>>>>>> altro", letture=[{"testo": "the valve was closed"}] * 3,
     messaggio="il .md porta i marcatori di un conflitto: alla persona")
# i bordi del pezzo in correzione_generale: una parentesi in testa non si perde
GUIDA_BORDI = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
it = {"candidati": {"md": "(ratio AB is"}, "pdf": "ratio A/B is", "c": "", "letture": [{"testo": "ratio A/B is"}] * 3}
print(json.dumps(giudici.correzione_dai_giudici(it, "zz (ratio AB is qq")))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_BORDI, str(QUI), "-", "-", "no"], capture_output=True, env=ambiente())
esito("una correzione costruita non toglie la parentesi al bordo del pezzo",
      r.stdout.decode("utf-8", "replace").strip().splitlines()[-1:] == ["null"], (r.stdout + r.stderr).decode("utf-8", "replace")[-300:])

# I giudici si contano anche dai file: cinque file, tre letture copiate in esito.json, il punto va alla persona
CINQUE = r'''
import argparse, shutil, sys, types
from pathlib import Path
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import giudici
giro = Path(sys.argv[2])
for g in (4, 5):
    (giro / "letture" / f"lotto-1-giudice-{g}.txt").write_text("=== R0001" + chr(10) + "testo: zzz qqq" + chr(10), encoding="utf-8")
giudici.applica(argparse.Namespace(cartella=sys.argv[2], lavoro=sys.argv[3], prova=False))
'''
_guida = GUIDA
GUIDA = CINQUE
caso("i file di cinque giudici e tre letture in esito.json: il punto va alla persona", ["md ok"] * 3, APERTO,
     messaggio="nei file del lotto ci sono 5 giudici e non 3: alla persona")
GUIDA = _guida

# Il testo che i giudici hanno confrontato come .md deve essere ancora nel .md
caso("un .md cambiato dopo il giro dei giudici: il punto va alla persona", ["md ok"] * 3, APERTO,
     md="the valve was closed", testo_md="the valve was c1osed",
     messaggio="il testo che i giudici hanno confrontato non c'e' piu' nel .md: alla persona")
# Una riga di un punto che la verifica non ha piu' resta come storia
caso("una riga di un punto che la verifica non ha piu' non si chiude", ["md ok"] * 3, APERTO,
     verifica={"id": "P9", "nota": ""}, messaggio="il punto non c'e' piu' nella verifica: alla persona")

# Un registro con righe fuori forma non si riscrive: una riga con un «;» in piu' perderebbe la coda del commento
caso("una riga con piu' campi dell'intestazione: il registro resta com'era, e il punto va alla persona", ["md ok"] * 3,
     {"esito": lambda v: v == ""}, riga={"commento": None},
     messaggio="porta righe con piu' campi dell'intestazione (P1)")

# La proposta che i giudici hanno letto e' quella del registro: un sì a un'altra proposta non e' un sì a questa
SCELTA = {"forma": "scelta", "candidati": {"md": "the valve was c1osed quickly", "prima": "c1osed", "dopo": "closed"},
          "contesto": ["was ", " quickly"]}
caso("tre giudici per la proposta, e nel registro la stessa proposta: il registro dice «correggi»", ["dopo"] * 3,
     {"esito": lambda v: v == "correggi", "dopo": lambda v: v == "closed"},
     letture=[{"testo": "the valve was closed quickly"}] * 3, md="the valve was c1osed quickly", elemento=SCELTA,
     riga={"prima": "c1osed", "dopo": "closed"})
caso("tre giudici per la proposta, e nel registro un'altra proposta: il punto va alla persona", ["dopo"] * 3,
     {"esito": lambda v: v == "", "dopo": lambda v: v == "clozed"},
     letture=[{"testo": "the valve was closed quickly"}] * 3, md="the valve was c1osed quickly", elemento=SCELTA,
     riga={"prima": "c1osed", "dopo": "clozed"},
     messaggio="la proposta nel registro non e' quella che i giudici hanno letto: alla persona")

# Cio' che ha scritto la persona non si tocca: un esito, o una chiusura dei giudici annullata con il suo perche'
caso("un esito scritto da una persona resta com'e', anche se i tre giudici dicono altro", ["md diverso"] * 3,
     {"esito": lambda v: v == "ok", "chi": lambda v: v == "una persona"},
     riga={"esito": "ok", "chi": "una persona"}, messaggio="gia' visto o assente")
caso("una riga annullata dalla persona resta com'e', con il suo commento", ["md ok"] * 3,
     {"esito": lambda v: v == "", "chi": lambda v: v == "",
      "commento": lambda v: v == "annullato: i giudici hanno letto male"},
     riga={"commento": "annullato: i giudici hanno letto male"},
     messaggio="annullato o commentato dalla persona: alla persona")

# La correzione composta dalle letture entra da sola solo se il pezzo corretto sta alla lettera, spazi compresi, in
# tutte e tre le letture: allora chiude il punto, e il commento del registro dice quella prova. Altrimenti va fra le
# proposte accanto al registro, e il punto resta aperto; --prova mostra l'una e l'altra e non scrive
FRASE, LETTA = "the ratio AB is high", "the ratio A/B is high"
ALLA_LETTERA = "il testo che entra sta alla lettera, spazi compresi, nelle letture dei 3 giudici, e "
COSTRUITA = dict(md=FRASE, letture=[{"testo": LETTA}] * 3, unanime="nessuno",
                 elemento={"pdf": FRASE, "c": LETTA}, verifica={"id": "P1", "nota": "", "blocco_md": 0})
caso("correzione composta che sta alla lettera nelle tre letture, confermata dalla seconda lettura: chiude il punto, "
     "il commento dice la prova e non nomina il PDF, e fra le proposte non va",
     ["md diverso"] * 3, {"esito": lambda v: v == "correggi", "chi": lambda v: v == "giudici 3/3",
                          "prima": lambda v: v == "AB", "dopo": lambda v: v == "A/B",
                          "commento": lambda v: v == ALLA_LETTERA + "la seconda lettura conferma"},
     proposta={}, messaggio="alla lettera nelle tre letture: chiude", **COSTRUITA)
caso("correzione composta alla lettera, confermata dal testo del PDF: il commento lo dice",
     ["md diverso"] * 3, {"esito": lambda v: v == "correggi",
                          "commento": lambda v: v == ALLA_LETTERA + "il testo del PDF conferma"},
     md=FRASE, letture=[{"testo": LETTA}] * 3, unanime="nessuno", elemento={"pdf": LETTA, "c": FRASE},
     verifica={"id": "P1", "nota": "", "blocco_md": 0})
caso("con --prova la correzione composta si mostra, e non si scrivono ne' il registro ne' le proposte",
     ["md diverso"] * 3, APERTO, prova=True, messaggio="'AB' -> 'A/B'", proposta={}, **COSTRUITA)
caso("il .md e la proposta diversi da cio' che i tre leggono, e la correzione composta alla lettera: chiude il punto "
     "con il suo prima e il suo dopo, non con quelli della proposta",
     ["nessuna"] * 3, {"esito": lambda v: v == "correggi", "prima": lambda v: v == "AB", "dopo": lambda v: v == "A/B",
                       "commento": lambda v: v == ALLA_LETTERA + "la seconda lettura conferma"},
     md=FRASE, letture=[{"testo": LETTA}] * 3, unanime="nessuno", riga={"prima": "AB", "dopo": "A-B"},
     elemento={"pdf": FRASE, "c": LETTA, "forma": "scelta", "candidati": {"md": FRASE, "prima": "AB", "dopo": "A-B"},
               "contesto": ["ratio ", " is"]},
     verifica={"id": "P1", "nota": "", "blocco_md": 0}, proposta={})
# gli spazi della correzione non sono quelli delle letture: «T= 300» dove i tre leggono «T = 300»
SPAZI, SPAZI_LETTA = "the temperature T 300 K was", "the temperature T = 300 K was"
NON_ALLA_LETTERA = dict(md=SPAZI, letture=[{"testo": SPAZI_LETTA}] * 3, unanime="nessuno",
                        elemento={"pdf": SPAZI_LETTA, "c": ""}, verifica={"id": "P1", "nota": "", "blocco_md": 0})
caso("correzione composta che non sta alla lettera nelle tre letture: il punto resta aperto, e va fra le proposte "
     "con la prova che l'ha confermata",
     ["md diverso"] * 3, dict(APERTO, prima=lambda v: v == "", dopo=lambda v: v == ""),
     proposta={"prima": lambda v: v == "T", "dopo": lambda v: v == "T=",
               "commento": lambda v: v == "il .md e' diverso dalla lettura dei 3 giudici; la correzione e' composta "
                                          "dalle letture, e il testo del PDF conferma"},
     messaggio="proposta alla persona", **NON_ALLA_LETTERA)
caso("un file delle proposte con altre colonne non si riscrive, e il punto resta alla persona",
     ["md diverso"] * 3, APERTO, proposte_prima="id;prima;dopo" + A + "P9;x;y" + A,
     messaggio="il file delle proposte non si legge (le colonne non sono quelle che applica scrive): alla persona",
     **NON_ALLA_LETTERA)

# Tre chiusure che non poggiano su cio' che i tre hanno letto vanno alla persona
caso("un numero che manca al .md e che il .md porta altrove nel pezzo: i tre lo leggono una volta in piu', alla persona",
     ["md ok"] * 3, APERTO, md="Results of test 2", letture=[{"testo": "2 Results of test 2"}] * 3,
     verifica={"id": "P1", "nota": "solo nel PDF: '2'  solo nel .md: ''"},
     messaggio="i giudici leggono anche cio' che il testo del PDF ha e il .md no: alla persona")
caso("un numero solo nel PDF che il .md porta, e che i tre leggono le stesse volte del .md: il punto si chiude «ok»",
     ["md ok"] * 3, {"esito": lambda v: v == "ok"}, md="Results of test 2", letture=[{"testo": "Results of test 2"}] * 3,
     verifica={"id": "P1", "nota": "solo nel PDF: '2'  solo nel .md: ''"})
caso("una correzione costruita che toglie un segno e resta senza il testo nuovo non si scrive: alla persona",
     ["md diverso"] * 3, APERTO, md="the | value is high", letture=[{"testo": "the value is high"}] * 3, unanime="nessuno",
     elemento={"pdf": "the value is high", "c": ""}, verifica={"id": "P1", "nota": "", "blocco_md": 0},
     messaggio="md diverso, correzione da scrivere: alla persona")
caso("la proposta e' gia' la lettura dei tre, e una guardia la manda alla persona: non si costruisce una correzione",
     ["nessuna"] * 3, {"esito": lambda v: v == "", "chi": lambda v: v == "", "dopo": lambda v: v == "AB"},
     md="AB+ ratio is high", letture=[{"testo": "AB ratio is high"}] * 3, unanime="nessuno",
     riga={"prima": "AB+", "dopo": "AB"},
     elemento={"pdf": "AB ratio is high", "c": "", "forma": "scelta", "verdetti": None,
               "candidati": {"md": "AB+ ratio is high", "prima": "AB+", "dopo": "AB"}, "contesto": ["", " ratio"]},
     verifica={"id": "P1", "nota": "", "blocco_md": 0},
     messaggio="(nessuno dei due candidati, o una proposta che toglie soltanto")

# Il documento: una cartella con una parentesi nel nome, nelle due forme di esito.json
caso("una cartella con «(» nel nome: il punto si chiude nel suo registro (esito.json senza cartella e sezione)",
     ["md ok"] * 3, {"esito": lambda v: v == "ok"}, cartella="Rapporto (bozza)")
caso("una cartella con «(» nel nome: il punto si chiude nel suo registro (cartella e sezione a parte)",
     ["md ok"] * 3, {"esito": lambda v: v == "ok"}, cartella="Rapporto (bozza)",
     elemento={"cartella": "Rapporto (bozza)", "sezione": None})

# Due documenti che si mostrano uguali - la cartella «A (b)» e la sezione b della cartella A - hanno due registri
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    elementi = []
    for k, (cart, sez) in enumerate((("A (b)", None), ("A", "b")), 1):
        rid = f"R000{k}"
        elementi.append({"vero": True, "documento": "A (b)", "cartella": cart, "sezione": sez, "punto": f"P{k}",
                         "lotto": 1, "rid": rid, "domanda": "trascrivi", "forma": "md", "verdetti": ["md ok"] * 3,
                         "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}})
        scrivi_letture(giro, rid, [{"testo": "x"}] * 3)
    (giro / "_segreto" / "esito.json").write_text(json.dumps(elementi), encoding="utf-8")
    f1 = documento(lavoro, "A (b)", None, {"id": "P1", "pagina": "1", "md": "x"}, "x", {"id": "P1", "nota": ""})
    f2 = documento(lavoro, "A", "b", {"id": "P2", "pagina": "1", "md": "x"}, "x", {"id": "P2", "nota": ""})
    rc, out = lancia(giro, lavoro)
    chiusi = [next(csv.DictReader(open(f, encoding="utf-8-sig", newline=""), delimiter=";"), {}).get("esito") for f in (f1, f2)]
    esito("la cartella «A (b)» e la sezione b della cartella A: ognuno si chiude nel suo registro",
          rc == 0 and chiusi == ["ok", "ok"], f"uscita {rc}; esiti {chiusi}" + A + "      " + out.strip())

# Un registro con la sola intestazione resta com'era
caso("un registro con la sola intestazione resta con la sua intestazione", ["md ok"] * 3, {}, registro_vuoto=True,
     messaggio="gia' visto o assente")

# Una correzione con un pezzo solo nel testo del PDF e un altro solo nella seconda lettura: nessuna delle due la
# contiene intera, e la correzione non si costruisce
caso("una correzione che il testo del PDF e la seconda lettura confermano solo a pezzi non si costruisce",
     ["md diverso"] * 3, APERTO, md="the ratio AB is CD high", letture=[{"testo": "the ratio A/B is C/D high"}] * 3,
     unanime="nessuno", elemento={"pdf": "the ratio A/B is CD high", "c": "the ratio AB is C/D high"},
     verifica={"id": "P1", "nota": "", "blocco_md": 0}, messaggio="md diverso, correzione da scrivere: alla persona")

# Una correzione i cui pezzi stanno nel testo del PDF in due posti diversi: il testo del PDF non la contiene intera
caso("una correzione che il testo del PDF porta solo a pezzi non si costruisce", ["md diverso"] * 3, APERTO,
     md="the ratio AB and CD is high", letture=[{"testo": "the ratio A/B and C/D is high"}] * 3, unanime="nessuno",
     elemento={"pdf": "the ratio A/B and CD is high, and C/D is", "c": ""},
     verifica={"id": "P1", "nota": "", "blocco_md": 0}, messaggio="md diverso, correzione da scrivere: alla persona")

# Il ramo degli scambi di caratteri: si costruisce quando il testo del PDF porta il pezzo corretto intero, e no
# quando porta ogni carattere nuovo solo in un posto diverso
caso("uno scambio di caratteri che il testo del PDF conferma per intero, alla lettera nelle tre letture, chiude il punto",
     ["md diverso"] * 3, {"esito": lambda v: v == "correggi", "prima": lambda v: v == "c1osed", "dopo": lambda v: v == "closed",
                          "commento": lambda v: v == ALLA_LETTERA + "il testo del PDF conferma"}, proposta={},
     md="the valve was c1osed quickly", letture=[{"testo": "the valve was closed quickly"}] * 3, unanime="nessuno",
     elemento={"pdf": "the valve was closed quickly", "c": ""}, verifica={"id": "P1", "nota": "", "blocco_md": 0})
caso("uno scambio di caratteri che il testo del PDF porta solo a pezzi non si costruisce", ["md diverso"] * 3, APERTO,
     md="the c1osed valve and c0ld air", letture=[{"testo": "the closed valve and cold air"}] * 3, unanime="nessuno",
     elemento={"pdf": "the closed door, and cold water", "c": ""}, verifica={"id": "P1", "nota": "", "blocco_md": 0},
     messaggio="md diverso, correzione da scrivere: alla persona")

# Un registro senza le colonne della firma non si scrive: una chiusura non direbbe chi l'ha decisa
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([{
        "vero": True, "documento": "doc", "punto": "P1", "lotto": 1, "rid": "R0001", "domanda": "trascrivi", "forma": "md",
        "verdetti": ["md ok"] * 3, "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}}]), encoding="utf-8")
    scrivi_letture(giro, "R0001", [{"testo": "x"}] * 3)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "registro.csv").write_text("id;pagina;md;prima;dopo;esito" + A + "P1;1;x;;;" + A, encoding="utf-8-sig")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "nota": ""}]}), encoding="utf-8")
    (lavoro / "doc" / "testo.md").write_text("x" + A, encoding="utf-8")
    prima = (raw / "registro.csv").read_text(encoding="utf-8-sig")
    rc, out = lancia(giro, lavoro)
    esito("un registro senza le colonne della firma resta com'era, e il punto va alla persona",
          rc == 0 and (raw / "registro.csv").read_text(encoding="utf-8-sig") == prima and "registro senza le colonne" in out,
          f"uscita {rc}" + A + "      " + out.strip()[-400:])

# Un registro vuoto, un salvataggio troncato, non si conta come gia' visto: i punti vanno alla persona
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([{
        "vero": True, "documento": "doc", "punto": "P1", "lotto": 1, "rid": "R0001", "domanda": "trascrivi", "forma": "md",
        "verdetti": ["md ok"] * 3, "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}}]), encoding="utf-8")
    scrivi_letture(giro, "R0001", [{"testo": "x"}] * 3)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "registro.csv").write_bytes(b"")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "nota": ""}]}), encoding="utf-8")
    (lavoro / "doc" / "testo.md").write_text("x" + A, encoding="utf-8")
    rc, out = lancia(giro, lavoro)
    esito("un registro vuoto resta com'era, e il punto va alla persona, non fra i gia' visti",
          rc == 0 and (raw / "registro.csv").read_bytes() == b"" and "il registro e' vuoto" in out
          and "gia' visto" not in out, f"uscita {rc}" + A + "      " + out.strip()[-400:])

# Un documento che non si legge non ferma gli altri: il registro del primo si scrive, e il riepilogo esce
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    elementi = []
    for k, cart in enumerate(("a-sano", "b-senza-registro"), 1):
        elementi.append({"vero": True, "documento": cart, "cartella": cart, "sezione": None, "punto": f"P{k}",
                         "lotto": 1, "rid": f"R000{k}", "domanda": "trascrivi", "forma": "md", "verdetti": ["md ok"] * 3,
                         "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}})
        scrivi_letture(giro, f"R000{k}", [{"testo": "x"}] * 3)
    (giro / "_segreto" / "esito.json").write_text(json.dumps(elementi), encoding="utf-8")
    f1 = documento(lavoro, "a-sano", None, {"id": "P1", "pagina": "1", "md": "x"}, "x", {"id": "P1", "nota": ""})
    (lavoro / "b-senza-registro" / "_raw").mkdir(parents=True)
    rc, out = lancia(giro, lavoro)
    chiuso = next(csv.DictReader(open(f1, encoding="utf-8-sig", newline=""), delimiter=";"), {}).get("esito")
    esito("un documento senza registro non ferma gli altri, e il riepilogo dice che cosa e' successo",
          rc == 0 and chiuso == "ok" and "b-senza-registro" in out and "il documento non si legge" in out
          and "Traceback" not in out, f"uscita {rc}; esito {chiuso}" + A + "      " + out.strip()[-600:])

# Una testata fuori forma in un file letto per piu' punti: l'avviso si dice una volta
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    elementi = [{"vero": True, "documento": "doc", "cartella": "doc", "sezione": None, "punto": f"P{k}", "lotto": 1,
                 "rid": f"R000{k}", "domanda": "trascrivi", "forma": "md", "verdetti": ["md ok"] * 3,
                 "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}} for k in (1, 2, 3)]
    (giro / "_segreto" / "esito.json").write_text(json.dumps(elementi), encoding="utf-8")
    for k in (1, 2, 3):
        scrivi_letture(giro, f"R000{k}", [{"testo": "x"}] * 3)
    f = giro / "letture" / "lotto-1-giudice-1.txt"
    f.write_text(f.read_text(encoding="utf-8") + "== R0009" + A, encoding="utf-8")
    documento(lavoro, "doc", None, {"id": "P1", "pagina": "1", "md": "x"}, "x", {"id": "P1", "nota": ""})
    rc, out = lancia(giro, lavoro)
    esito("una testata fuori forma in un file letto per tre punti da' un avviso solo", rc == 0 and out.count("AVVISO") == 1,
          f"uscita {rc}" + A + "      " + out.strip()[-600:])

# Le letture dei giudici: una testata fuori forma non fa prendere alla risposta di prima il testo di quella dopo
GUIDA_LETTURE = GUIDA.split("import giudici")[0] + "import giudici, json" + A + \
    "print(json.dumps(giudici.leggi_letture(giudici.Path(sys.argv[2]))))" + A
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "lotto-1-giudice-1.txt"
    f.write_text("=== R0001" + A + "testo: prima immagine" + A + "dubbi:" + A + "== R0002" + A + "testo: seconda immagine"
                 + A + "dubbi:" + A, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LETTURE, str(QUI), str(f)], capture_output=True,
                       env=ambiente())
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        lette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        lette = None
    esito("una testata fuori forma: la risposta di prima tiene il suo testo, e un avviso lo dice",
          lette == {"R0001": {"testo": "prima immagine", "dubbi": ""}} and "testata fuori forma" in out, out)
# La riga della fine: chiude il file del giudice, non e' una testata fuori forma, e la coda la cerca con le stesse parole
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "lotto-1-giudice-1.txt"
    f.write_text("=== R0001" + A + "testo: prima immagine" + A + "dubbi:" + A + "=== FINE" + A, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LETTURE, str(QUI), str(f)], capture_output=True,
                       env=ambiente())
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    try:
        lette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        lette = None
    esito("la riga della fine in fondo alle letture non toglie niente all'ultima risposta e non da' avvisi",
          lette == {"R0001": {"testo": "prima immagine", "dubbi": ""}} and "AVVISO" not in out, out)
GUIDA_FINE = GUIDA.split("import giudici")[0] + "import giudici, go, json" + A + (
    "print(json.dumps([getattr(giudici, 'FINE', None), go.FINE_LETTURE, giudici.ISTRUZIONI.format("
    "lotto=1, giudice=1, uscita='u.txt', quante=1, elenco='1. R0001', fine=getattr(giudici, 'FINE', ''))]))" + A)
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FINE, str(QUI)], capture_output=True, env=ambiente())
out = (r.stdout + r.stderr).decode("utf-8", "replace")
try:
    fine_g, fine_go, istruzioni = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    fine_g, fine_go, istruzioni = None, "", ""
esito("le istruzioni dei giudici chiedono in fondo al file la riga della fine, con le parole che la coda cerca",
      bool(fine_go) and fine_g == fine_go and f"la riga `{fine_go}`" in istruzioni, out[-900:])
# La riga della fine e le testate si riconoscono in un modo solo: un file di letture a cui manca una risposta, con la
# riga della fine rientrata, con spazi in coda, con due spazi o nessuno dopo «===», giudici lo legge senza avvisi e la
# coda non lo aspetta; uno senza la riga della fine giudici lo legge lo stesso, e la coda lo aspetta
GUIDA_DUE_LETTURE = GUIDA.split("import giudici")[0] + "import giudici, go, json, contextlib, io" + A + r"""
from pathlib import Path
c = Path(sys.argv[2])
f = c / "letture" / "lotto-1-giudice-1.txt"
avvisi = io.StringIO()
with contextlib.redirect_stdout(avvisi):
    lette = giudici.leggi_letture(f)
print(json.dumps({"giudici": lette == {"R0001": {"testo": "prima", "dubbi": ""}} and "AVVISO" not in avvisi.getvalue(),
                  "coda": not go.letture_che_mancano(c)}))
"""
for fine in ("=== FINE", "  === FINE", "=== FINE  ", "===  FINE", "===FINE", None):
    with tempfile.TemporaryDirectory() as t:
        c = Path(t)
        (c / "letture").mkdir()
        (c / "_segreto").mkdir()
        (c / "_segreto" / "elementi.json").write_text(json.dumps({"lotti": 1, "giudici": 1, "elementi": [
            {"rid": "R0001", "lotto": 1}, {"rid": "R0002", "lotto": 1}]}), encoding="utf-8")
        (c / "letture" / "lotto-1-giudice-1.txt").write_text(
            "=== R0001" + A + "testo: prima" + A + "dubbi:" + A + (fine + A if fine is not None else ""),
            encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_DUE_LETTURE, str(QUI), str(c)],
                           capture_output=True, env=ambiente())
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        try:
            lette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
        except (ValueError, IndexError):
            lette = None
        # giudici legge la risposta che c'e', senza avvisi, con la riga della fine o senza; la coda aspetta solo il
        # file senza
        voluto = {"giudici": True, "coda": fine is not None}
        esito((f"la riga della fine {fine!r} giudici.py la legge senza avvisi e la coda la prende per finito"
               if fine is not None else "senza la riga della fine giudici.py legge la risposta che c'e', e la coda "
               "aspetta il file"), lette == voluto, out[-900:])
for nome, testo in (("un campo con la maiuscola", "=== R0001" + A + "testo: prima immagine" + A + "Dubbi: forse c1osed" + A),
                    ("una testata senza «=»", "=== R0001" + A + "testo: prima immagine" + A + "R0002" + A + "testo: seconda" + A),
                    ("una testata in grassetto", "=== R0001" + A + "testo: prima immagine" + A + "**R0002**" + A + "testo: seconda" + A),
                    ("una testata con un trattino", "=== R0001" + A + "testo: prima immagine" + A + "R0002 -" + A + "testo: seconda" + A),
                    ("una testata numerata", "=== R0001" + A + "testo: prima immagine" + A + "2. R0002" + A + "testo: seconda" + A),
                    ("una testata con l'estensione del ritaglio", "=== R0001" + A + "testo: prima immagine" + A + "R0002.png" + A + "testo: seconda" + A),
                    ("una testata in minuscolo", "=== R0001" + A + "testo: prima immagine" + A + "=== r0002" + A + "testo: seconda" + A),
                    ("una testata con cinque cifre", "=== R0001" + A + "testo: prima immagine" + A + "=== R00002" + A + "testo: seconda" + A),
                    ("una testata con la O al posto dello zero", "=== R0001" + A + "testo: prima immagine" + A + "=== RO002" + A + "testo: seconda" + A),
                    ("un file con il segno iniziale", chr(0xFEFF) + "=== R0001" + A + "testo: prima immagine" + A)):
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "lotto-1-giudice-1.txt"
        f.write_text(testo, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LETTURE, str(QUI), str(f)], capture_output=True,
                           env=ambiente())
        try:
            lette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
        except (ValueError, IndexError):
            lette = None
        esito(f"{nome}: la prima risposta tiene il suo testo", (lette or {}).get("R0001", {}).get("testo") == "prima immagine",
              (r.stdout + r.stderr).decode("utf-8", "replace"))
# una riga di seguito con un codice come «R1234yf» resta testo della risposta
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "lotto-1-giudice-1.txt"
    f.write_text("=== R0001" + A + "testo: the refrigerant" + A + "R1234yf is used" + A + "dubbi:" + A, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LETTURE, str(QUI), str(f)], capture_output=True, env=ambiente())
    try:
        lette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        lette = None
    esito("una riga di seguito con un codice come «R1234yf» resta nel testo della risposta",
          (lette or {}).get("R0001", {}).get("testo") == "the refrigerant R1234yf is used",
          (r.stdout + r.stderr).decode("utf-8", "replace"))

# una riga di trascrizione che comincia con «=» resta testo della risposta, non e' una testata
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "lotto-1-giudice-1.txt"
    f.write_text("=== R0001" + A + "testo: a b" + A + "= c d" + A + "dubbi:" + A, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_LETTURE, str(QUI), str(f)], capture_output=True, env=ambiente())
    try:
        lette = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except (ValueError, IndexError):
        lette = None
    esito("una riga di trascrizione che comincia con «=» resta nel testo della risposta",
          (lette or {}).get("R0001", {}).get("testo") == "a b = c d", (r.stdout + r.stderr).decode("utf-8", "replace"))

# prepara accetta solo tre giudici; la prova gira in una cartella temporanea, perche' se il rifiuto mancasse
# prepara scriverebbe le sue cartelle in quella da cui si lancia
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA.split("import giudici")[0] + "import giudici" + A
                        + "sys.argv = ['giudici.py', 'prepara', 'x', 'y.pdf', '--giudici', '5']" + A + "giudici.main()",
                        str(QUI), "x", "x", "no"], capture_output=True, cwd=t, env=ambiente())
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("prepara con --giudici 5 si ferma, e non scrive niente: i giudici sono tre",
          r.returncode == 2 and "--giudici" in out and "invalid choice" in out and not list(Path(t).iterdir()),
          f"uscita {r.returncode}; {out.strip()}")

# Un registro con una riga di meno campi dell'intestazione non si scrive: puo' aver perso un separatore in mezzo
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([{
        "vero": True, "documento": "doc", "punto": "P1", "lotto": 1, "rid": "R0001", "domanda": "trascrivi", "forma": "md",
        "verdetti": ["md ok"] * 3, "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}}]), encoding="utf-8")
    scrivi_letture(giro, "R0001", [{"testo": "x"}] * 3)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "registro.csv").write_text("id;pagina;md;prima;dopo;esito;chi;quando;commento" + A + "P1;1;x;;;;;;" + A + "Z1;2"
                                      + A, encoding="utf-8-sig")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "nota": ""}]}), encoding="utf-8")
    (lavoro / "doc" / "testo.md").write_text("x" + A, encoding="utf-8")
    prima = (raw / "registro.csv").read_bytes()
    rc, out = lancia(giro, lavoro)
    esito("un registro con una riga di meno campi dell'intestazione resta com'era, e il punto va alla persona",
          rc == 0 and (raw / "registro.csv").read_bytes() == prima and "meno campi dell'intestazione (Z1)" in out
          and "alla persona" in out, f"uscita {rc}" + A + "      " + out.strip()[-400:])

# La scrittura del registro che si ferma - il file cambiato sul disco, o che non si lascia sostituire -: il documento va
# alla persona con la ragione, il file delle proposte non si scrive, e il giro finisce senza un errore del programma
GUIDA_FERMA = r'''
import argparse, contextlib, io, json, sys, types
class Finto(types.ModuleType):
    def __getattr__(self, nome):
        return 0
sys.modules["pypdfium2"] = Finto("pypdfium2")
sys.modules["pypdfium2.raw"] = Finto("pypdfium2.raw")
sys.path.insert(0, sys.argv[1])
import giudici, persona
def ferma(self, *a, **k):
    raise persona.FuoriForma("e' cambiato sul disco mentre il programma lavorava: niente scritto, si rilancia")
persona.Registro._scrivi_file = ferma
uscita = io.StringIO()
with contextlib.redirect_stdout(uscita):
    giudici.applica(argparse.Namespace(cartella=sys.argv[2], lavoro=sys.argv[3], prova=False))
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"uscita": uscita.getvalue()}))
'''
with tempfile.TemporaryDirectory() as t:
    T = Path(t)
    giro, lavoro = T / "giro", T / "lavoro"
    (giro / "_segreto").mkdir(parents=True)
    (giro / "_segreto" / "esito.json").write_text(json.dumps([{
        "vero": True, "documento": "doc", "punto": "P1", "lotto": 1, "rid": "R0001", "domanda": "trascrivi", "forma": "md",
        "verdetti": ["md ok"] * 3, "letture": [{"testo": "x"}] * 3, "nota": "", "candidati": {"md": "x"}}]), encoding="utf-8")
    scrivi_letture(giro, "R0001", [{"testo": "x"}] * 3)
    raw = lavoro / "doc" / "_raw"
    raw.mkdir(parents=True)
    (raw / "registro.csv").write_text("id;pagina;md;prima;dopo;esito;chi;quando;commento" + A + "P1;1;x;;;;;;" + A,
                                      encoding="utf-8-sig")
    (raw / "verifica.json").write_text(json.dumps({"punti": [{"id": "P1", "nota": "", "blocco_md": 0}]}), encoding="utf-8")
    (lavoro / "doc" / "testo.md").write_text("x" + A, encoding="utf-8")
    prima = (raw / "registro.csv").read_bytes()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_FERMA, str(QUI), str(giro), str(lavoro)], capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    esito("una scrittura del registro che si ferma manda il documento alla persona con la ragione, e il giro finisce",
          r.returncode == 0 and "il registro e' cambiato sul disco" in out and "alla persona" in out
          and "Traceback" not in out and (raw / "registro.csv").read_bytes() == prima
          and not (raw / "proposte-giudici.csv").exists(), out[-600:])

# I giudici confrontano il numero dell'equazione, non lo tolgono dal .md: la lettura con lo stesso numero, scritto come
# lo vedono o come «\tag», porta il .md; con un altro numero no
GUIDA_NUMERO = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
md = lambda m, t: giudici.verdetto({"domanda": "trascrivi", "forma": "md", "candidati": {"md": m}}, {"testo": t})
F = "$$ q = h (T_{s} - T_{\\infty}) \\tag{1.3a} $$"
print(json.dumps({"stesso numero": md(F, "$$ q = h (T_{s} - T_{\\infty}) $$ (1.3a)"),
                  "come tag": md(F, "$$ q = h (T_{s} - T_{\\infty}) \\tag{1.3a} $$"),
                  "altro numero": md(F, "$$ q = h (T_{s} - T_{\\infty}) $$ (1.3b)"),
                  "firma": giudici.firma(F)[0] == giudici.firma("$q = h (T_{s} - T_{\\infty})$ (1.3a)")[0]}))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_NUMERO, str(QUI)], capture_output=True, env=ambiente())
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
esito("i giudici confrontano il numero dell'equazione invece di toglierlo dal .md: lo stesso numero porta il .md, un "
      "altro no", visto == {"stesso numero": "md ok", "come tag": "md ok", "altro numero": "md diverso", "firma": True},
      str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:])


# Il confronto pieno, che toglie chiusure ai giudici: la punteggiatura, la separazione fra le parole fuori dalle
# formule, il livello, e i segni sopra le lettere per famiglia e per carattere coperto contano; l'ordine di un apice e
# di un pedice della stessa base, uno spazio accanto a un segno, il corsivo del Markdown e una parola dentro o fuori dai
# «$» no. Poi il verdetto: dove la firma delle lettere chiude e il confronto pieno vede una differenza, «veto»
GUIDA_PIENA = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r'''
G = giudici
CASI = [
    ("spazio fra un numero e una parola", "Moderate Pressure 923A.10", "Moderate Pressure 923 A.10", False),
    ("due punti persi", r"353 K) $\rho = 1$", r"353 K): $\rho = 1$", False),
    ("punto perso prima di una parola", r"$\rho = 1$ Table A.6", r"$\rho = 1$. Table A.6", False),
    ("segno che fa da pedice", r"$\phi_{\circ}$", r"$\phi_{\infty}$", False),
    ("lettera diversa", "the ward here", "the word here", False),
    ("apice che non e' piu' apice", r"$T^{4}$", r"$T4$", False),
    ("barra che manca", r"$X_{2}$", r"$\bar{X}_{2}$", False),
    ("barra in piu'", r"$\bar{X}_{2}$", r"$X_{2}$", False),
    ("punto sopra che manca", r"$Nu_w$", r"$\dot{N}u_w$", False),
    ("estensione diversa", r"$\overline{h_b}$", r"$\overline{h}_{b}$", False),
    ("punto su due lettere contro una", r"$\dot{mc}$", r"$\dot{m}c$", False),
    ("punto e due punti", r"$\dot{x}$", r"$\ddot{x}$", False),
    ("accento che manca nel testo", "cafe noir", "café noir", False),
    ("stesso testo", "Moderate Pressure 923 A.10", "Moderate Pressure 923 A.10", True),
    ("apici primi e pedice in un altro ordine", r"$q_{s,1}^{\prime\prime}$", r"$q''_{s,1}$", True),
    ("apice e pedice scambiati", r"$T_{s}^{4}$", r"$T^{4}_{s}$", True),
    ("spazio accanto a una virgola", "kg/s , what", "kg/s, what", True),
    ("parola dentro o fuori dalla formula", r"$353\mathrm{K}$ and", r"$353$ K and", True),
    ("pezzo della lettura", "Pressure 923 A", "Moderate Pressure 923 A.10 and more", True),
    ("corsivo del Markdown", "the *word* here", "the word here", True),
    ("barra e overline", r"$\bar{X}_{2}$", r"$\overline{X}_{2}$", True),
    ("stessa estensione scritta in due modi", r"$\overline{h_{b}}$", r"$\bar{h_b}$", True),
    ("hat e widehat", r"$\hat{u}$", r"$\widehat{u}$", True),
    ("segno in Unicode e in LaTeX", r"$\bar{a}$ here", "ā here", True),
    # il segno sopra l'ultimo carattere del candidato, e l'estensione nei due versi
    ("punto sopra l'ultimo carattere", r"the flow $m$", r"the flow $\dot{m}$ is high", False),
    ("barra sopra l'ultimo carattere", r"mean $X$", r"the mean $\bar{X}$ value", False),
    ("accento sull'ultima lettera", "the cafe", "the café is", False),
    ("estensione diversa, all'altro verso", r"$\overline{h}_{b}$", r"so $\overline{h_{b}}$ is", False),
    ("un segno in piu' sull'ultimo carattere", r"$\dot{x}$", r"so $\dot{\bar{x}}$ is", False),
    # la separazione dopo una lettera con un segno
    ("spazio perso dopo una lettera accentata", "perché non", "e perchénon va", False),
    ("spazio perso dopo un accento", "café noir", "cafénoir", False),
    # il Markdown che non si vede, e cio' che si vede
    ("barra che protegge un segno", r"the \* mark", "the * mark", True),
    ("segno di un titolo", "## 2.1 Heat transfer", "2.1 Heat transfer in pipes", True),
    ("trattino basso protetto", r"a \_ b", "a _ b", True),
    ("collegamento", "see [page here](http://x.y) now", "see page here now", True),
    # un segno scomposto dentro una formula, le virgolette curve, il trattino morbido
    ("segno scomposto in una formula", r"$\bar{a}$", "$ā$", True),
    ("virgolette curve e dritte", "the ‘word’ and “it”", "the 'word' and \"it\"", True),
    ("trattino morbido", "heat­transfer", "heattransfer", True),
    # una sillaba coreana resta intera; un segno che si combina fuori dalle famiglie, o una vocale thai, sull'ultimo
    # carattere della lettura si vede
    ("sillaba coreana senza la consonante finale", "그 하", "그 한 것", False),
    ("cediglia sull'ultimo carattere", "the x", "the x̧ is", False),
    ("vocale thai sopra l'ultima consonante", "ข ก", "ข กิ น", False),
    # un comando con due argomenti in un apice senza graffe
    ("frazione in un apice senza graffe", r"$x^\frac{a}{b}$", r"$x^{\frac{a}{b}}$", True),
    ("radice con indice in un apice senza graffe", r"$e^\sqrt[3]{x}$", r"$e^{\sqrt[3]{x}}$", True),
    # il Markdown che non si vede: il segno di pagina, la citazione in testa; uno spazio di larghezza zero; il quadratino
    ("segno di pagina", "end of <!-- p. 5 --> page", "end of page", True),
    # il «>» in testa resta: dentro un blocco e' il «maggiore», e in una citazione il punto va alla persona
    ("citazione in testa", "> quoted text", "the quoted text here", False),
    ("spazio di larghezza zero", "heat​transfer", "heattransfer", True),
    ("quadratino", "the □ flux", "the flux", True),
    # due codici dello stesso segno; un carattere dell'area privata non e' un segno sopra la lettera
    ("puntino a mezza altezza", "a ⋅ b", r"a $\cdot$ b", True),
    ("carattere dell'area privata dopo una lettera", r"$\bar{x}$", "$x$", False),
    # cio' che si vede e deve restare: il «maggiore» in testa al pezzo, l'asterisco solo di una nota
    ("maggiore in testa al pezzo", "> 5 K and", "T < 5 K and more", False),
    ("asterisco solo", "the word* here", "the word here", False),
    # il meno e il trattino: due segni nel testo; nella formula il trattino e' il meno
    ("trattino al posto del meno", "x - y is", "so x − y is", False),
    ("meno nella formula e nel testo", r"$x - y$", "so x − y is", True),
    # gli asterischi di due note non sono un corsivo; un comando senza argomenti non prende il gruppo che lo segue
    ("asterischi di due note", "by Smith, Jones and", "by Smith*, Jones* and", False),
    ("gruppo dopo un comando senza argomenti", r"so $x^\alpha{b}$ is", r"so $x^{\alpha b}$ is", False),
    # il corsivo di un pezzo con una formula resta visibile: il punto va alla persona, nel verso prudente
    ("corsivo con una formula dentro", "so *the value $x$ is high* now", "so the value x is high now", False),
    # una barra rovescia in fondo a una formula non ferma il confronto
    ("barra rovescia in fondo a una formula", "a + b and", "$$a + b \\$$ and", True),
]
casi = {n: G.contiene_piena(G.firma_piena(c), G.firma_piena(l)) for n, c, l, _ in CASI}
attesi = {n: a for n, _, _, a in CASI}
md = lambda m, t: G.verdetto({"domanda": "trascrivi", "forma": "md", "candidati": {"md": m}}, {"testo": t})
scelta = lambda p, d, sx, dx, t: G.verdetto({"domanda": "trascrivi", "forma": "scelta", "contesto": [sx, dx],
                                             "candidati": {"prima": p, "dopo": d}}, {"testo": t})
verdetti = {
    "segno perso": md(r"353 K) $\rho = 1$", r"at 353 K): $\rho = 1$ and"),
    "ordine di apice e pedice": md(r"$T_{s}^{4}$", r"so $T^{4}_{s}$ is"),
    "barra che manca": md(r"$X_{2}$", r"the $\bar{X}_{2}$ value"),
    "punto sopra l'ultimo simbolo": md(r"the flow $m$", r"the flow $\dot{m}$ is high"),
    "spazio perso dopo un accento": md("perché non", "e perchénon va"),
    "proposta del punto, letta con il punto": scelta("high Then", "high. Then", "is ", " we", "the flux is high. Then we go"),
    "proposta del punto, letta senza": scelta("high Then", "high. Then", "is ", " we", "the flux is high Then we go"),
    # una scelta che la firma delle lettere chiude e il confronto pieno no: la lettura porta la proposta, ma con una
    # virgola che ne' il .md ne' la proposta hanno; e la stessa lettura senza la virgola, che la chiude
    "scelta con un segno in piu' nella lettura": scelta("c1osed", "closed", "was ", " quickly", "the valve was closed, quickly"),
    "scelta letta com'e' la proposta": scelta("c1osed", "closed", "was ", " quickly", "the valve was closed quickly"),
}
print(json.dumps({"casi": casi, "attesi": attesi, "verdetti": verdetti,
                  "trascrivibile": "punteggiatura" in G.TRASCRIVIBILI,
                  "accordo sul veto": G.accordo([G.VETO] * 3),
                  "md ok con il confronto pieno": md("the flux is high", "so the flux is high now")}))
'''
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_PIENA, str(QUI)], capture_output=True, env=ambiente())
try:
    visto = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visto = None
dettaglio = str(visto) + " " + r.stderr.decode("utf-8", "replace")[-600:]
esito("il confronto pieno conta la punteggiatura, la separazione, il livello e i segni sopra le lettere per famiglia e "
      "per carattere coperto; non l'ordine di apice e pedice, lo spazio accanto a un segno, il corsivo, i «$»",
      bool(visto) and visto["casi"] == visto["attesi"],
      str({k: v for k, v in (visto or {}).get("casi", {}).items() if v != (visto or {}).get("attesi", {}).get(k)})
      + " " + dettaglio)
esito("il confronto pieno toglie chiusure e non ne aggiunge: dove la firma delle lettere chiude e lui vede un segno "
      "perso, il verdetto e' «veto», che non e' un accordo; la punteggiatura non va ai giudici",
      bool(visto) and visto["verdetti"] == VERDETTI_ATTESI and visto["accordo sul veto"] is None
      and visto["md ok con il confronto pieno"] == "md ok" and not visto["trascrivibile"], dettaglio)

# Il veto nel giro: tre letture con un segno che il .md perde non chiudono il punto, e l'uscita dice perche'
caso("tre letture con i due punti che il .md perde: la firma delle lettere chiuderebbe, il veto manda alla persona",
     [VETO_ATTESO] * 3, APERTO, md=r"353 K) $\rho = 1$",
     letture=[{"testo": r"at 353 K): $\rho = 1$ and"}] * 3, unanime="nessuno",
     messaggio="il confronto pieno vede nella lettura una differenza")
caso("tre letture uguali al .md anche nei segni: il veto non c'e', e il punto si chiude",
     ["md ok"] * 3, {"esito": lambda v: v == "ok", "chi": lambda v: v == "giudici 3/3"}, md=r"353 K): $\rho = 1$",
     letture=[{"testo": r"at 353 K): $\rho = 1$ and"}] * 3)

# I giudici concordi diventano proposta anche quando lo strato di testo del PDF non porta i caratteri in fila: in una
# formula li porta nell'ordine in cui sono disegnati. Per esempio: tre letture con «\nu» a destra
# dell'uguale, il .md con tre «v», il testo del PDF con due «v» e una «ν» fuori ordine. I conti tornano cambiandone una
# sola, e il posto lo dicono i giudici: e' una proposta, mai una chiusura, e la lettera si scrive «\nu». Le guardie: un
# testo del PDF tronco a 300 caratteri, uno con un carattere che non si legge, uno i cui conti non tornano, e il .md che
# porta una barra in testa che nessuna lettura ha (il bordo del pezzo non si tocca)
GUIDA_CONTI = GUIDA.split("import giudici")[0] + "import giudici, json" + A + r"""
sys.stdout.reconfigure(encoding="utf-8")
MD = "$$" + chr(10) + r"\left. \int_{0}^{\delta} u \frac {\partial u}{\partial x} d y + \left. u v \right|_{0}^{\delta} - \int_{0}^{\delta} u \frac {\partial v}{\partial y} d y = v \frac {\partial u}{\partial y} \right|_{0}^{\delta}" + chr(10) + "$$"
L = [r"$$\int_{0}^{\delta} u\frac{\partial u}{\partial x}dy + uv\bigg|_{0}^{\delta} - \int_{0}^{\delta} u\frac{\partial v}{\partial y}dy = \nu\frac{\partial u}{\partial y}\bigg|_{0}^{\delta}$$"] * 2 + [r"$$\int_{0}^{\delta}u\frac{\partial u}{\partial x}dy+\left.uv\right|_{0}^{\delta}-\int_{0}^{\delta}u\frac{\partial v}{\partial y}dy=\nu\left.\frac{\partial u}{\partial y}\right|_{0}^{\delta}$$"]
FUORI = "uuxdyuuydyu0y000vvνδδδδ"
IN_FILA = "∫0δu∂u∂xdy+uv|0δ-∫0δu∂v∂ydy=ν∂u∂y|0δ"
def corr(md, pdf):
    return giudici.correzione_dai_giudici({"candidati": {"md": md}, "letture": [{"testo": x} for x in L], "pdf": pdf,
                                           "c": ""}, md)
print(json.dumps({"fuori ordine": corr(MD, FUORI), "in fila": corr(MD, IN_FILA), "tronco": corr(MD, FUORI + "x" * 300),
                  "illeggibile": corr(MD, FUORI + "□"), "conti che non tornano": corr(MD, FUORI.replace("ν", "v")),
                  "barra in testa": corr(MD.replace(r"\left.", r"\left|", 1), FUORI),
                  "greca fuori": giudici.greche_come_comandi("the v value $x$", "the ν value $x$"),
                  "greca dentro": giudici.greche_come_comandi("$a v$ and", "$a ν$ and"),
                  "greca in un testo": giudici.greche_come_comandi("$a \\text{v} b$", "$a \\text{ν} b$"),
                  "letture con il carattere": giudici.correzione_dai_giudici(
                      {"candidati": {"md": "we have $a = v$ here"}, "letture": [{"testo": "we have $a = ν$ here"}] * 3,
                       "pdf": "we have a = ν here", "c": ""}, "we have $a = v$ here"),
                  "comando gia' nel pezzo": giudici.correzione_dai_giudici(
                      {"candidati": {"md": "we have $\\nu_1 = v$ here"}, "letture": [{"testo": "we have $\\nu_1 = ν$ here"}] * 3,
                       "pdf": "we have ν1 = ν here", "c": ""}, "we have $\\nu_1 = v$ here"),
                  "greca in un mbox": giudici.greche_come_comandi("$a \\mbox{v} b$", "$a \\mbox{ν} b$")},
                 ensure_ascii=False))
"""
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_CONTI, str(QUI)], capture_output=True, env=ambiente())
try:
    visti = json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
except (ValueError, IndexError):
    visti = None
dettaglio = str(visti) + " " + r.stderr.decode("utf-8", "replace").strip()[-400:]
fo = (visti or {}).get("fuori ordine") or {}
esito("giudici concordi e testo del PDF fuori ordine: i conti confermano, la correzione scrive «\\nu» ed e' una proposta, "
      "con la prova che dice i conti e che il posto lo dicono i giudici",
      fo.get("prima") == r"= v \frac" and fo.get("dopo") == r"= \nu \frac" and fo.get("alla_lettera") is False
      and "non in fila" in fo.get("prova", "") and "«ν» (greek small letter nu) 1 volta, il .md 0" in fo.get("prova", ""),
      dettaglio)
inf = (visti or {}).get("in fila") or {}
esito("con il testo del PDF in fila la correzione e' quella di sempre, e la lettera greca si scrive «\\nu» anche li'",
      inf.get("dopo") == r"= \nu \frac" and inf.get("prova") == "il testo del PDF conferma" and inf.get("alla_lettera") is True,
      dettaglio)
esito("i conti non confermano un testo del PDF tronco, uno con un carattere che non si legge, uno i cui conti non tornano;"
      " e una barra in testa che nessuna lettura porta ferma la correzione",
      bool(visti) and all(visti.get(k) is None for k in ("tronco", "illeggibile", "conti che non tornano", "barra in testa")),
      dettaglio)
esito("una lettera greca nuova fuori da una formula resta il carattere; dentro una formula diventa il comando",
      bool(visti) and visti.get("greca fuori") == "the ν value $x$" and visti.get("greca dentro") == "$a " + chr(92) + "nu$ and"
      and visti.get("greca in un testo") == "$a " + chr(92) + "text{ν} b$"
      and visti.get("greca in un mbox") == "$a " + chr(92) + "mbox{ν} b$"
      # le letture portano il carattere, la correzione il comando: non sta alla lettera, ed e' una proposta
      and (visti.get("letture con il carattere") or {}).get("alla_lettera") is False
      and (visti.get("comando gia' nel pezzo") or {}).get("alla_lettera") is False
      and (visti.get("letture con il carattere") or {}).get("dopo", "").startswith(chr(92) + "nu"),
      dettaglio)

SEGNI_ = {("″", 'a pipe of 5"'): True, ("″", "a pipe of 5”"): True, ("″", "a pipe of 5''"): True, ("″", r"a pipe of $5^{\prime\prime}$"): True, ("″", "a pipe of 5'"): False, ("°", r"a tilt of $5^{\circ}$"): True, ("°", r"a tilt of $5^\circ$"): True, ("°", "a tilt of 5"): False}
GUIDA_SEGNI = GUIDA.split("import giudici")[0] + "import giudici, json" + A + "print(json.dumps([giudici.letto_dai_giudici(*x) for x in json.loads(sys.argv[2])]))"
r = subprocess.run([sys.executable, "-I", "-B", "-c", GUIDA_SEGNI, str(QUI), json.dumps([*SEGNI_])], capture_output=True, env=ambiente())
visti_ = dict(zip(SEGNI_, json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1]))) if r.returncode == 0 else {}
esito("il secondo scritto con le virgolette, e il grado scritto con il suo comando, sono quei segni: se i giudici li leggono e il .md non li ha, il punto non si chiude", visti_ == SEGNI_, str({k: v for k, v in visti_.items() if v != SEGNI_[k]}) + r.stderr.decode("utf-8", "replace")[-400:])

print(f"PROVE DI GIUDICI: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

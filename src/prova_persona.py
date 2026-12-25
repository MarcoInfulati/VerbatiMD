#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prove di persona.py: che cosa ferma il lettore del registro, e che cosa lo scrittore non lascia perdere.

Perche' esiste. Il registro lo leggono e lo scrivono cinque programmi attraverso questo modulo: un
controllo che qui manca, manca a tutti, e una scrittura che qui perde un campo lo perde per tutti. Le
prove scrivono un registro in una cartella temporanea, com'e' quando una persona o un foglio di calcolo
ci hanno messo mano, lo fanno leggere e riscrivere al modulo, e guardano il file che resta. Le prove:
ogni forma che ferma il lettore, con la sua ragione; cio' che si legge lo stesso - un registro che non
c'e', uno vuoto, una riga con meno campi, un a capo dentro un campo -; la scrittura di una decisione,
che cambia i soli campi di una decisione e si ferma su ogni altro cambio; la scrittura della verifica,
che non perde una riga ne' una firma; il registro cambiato sul disco fra la lettura e la scrittura; la
correzione della persona, riconosciuta dal file di confronto e, senza quello, tenuta se e' diversa dalla
proposta, e che cosa di_chi risponde di ogni riga; e le trasformazioni di un foglio di calcolo, sul prima,
sul dopo e sull'identificativo, che si segnalano e non fermano.

Le vie vere dei programmi - verifica.py, giudici.py, revisione.py - le prova prova_famiglia.py.

Uso:  python -I prova_persona.py        esce con 1 se una prova non passa
"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import persona  # noqa: E402

ESITI = []
A = chr(10)
CAMPI = persona.CAMPI_REGISTRO
TESTATA = ";".join(CAMPI)


def esito(nome, bene, dettaglio=""):
    ESITI.append(bool(bene))
    print(("ok    " if bene else "FALLITA ") + nome, flush=True)
    if not bene:
        print("      " + str(dettaglio)[-1200:], flush=True)


def riga(rid, **campi):
    r = {k: "" for k in CAMPI}
    r.update(id=rid, tipo="testo", pagina="1", riga="1", md="il testo")
    r.update(campi)
    return r


def scrivi(f, righe, campi=CAMPI):
    with open(f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(righe)


def leggi(f):
    with open(f, encoding="utf-8-sig", newline="") as h:
        return {r["id"]: r for r in csv.DictReader(h, delimiter=";")}


def fermo(f):
    """La ragione con cui il lettore si ferma, o «si legge»."""
    try:
        persona.Registro(f)
        return "si legge"
    except persona.FuoriForma as e:
        return str(e)


def che_cosa(fa):
    """Il nome dell'errore con cui una scrittura si ferma, e il suo messaggio; o «scritto»."""
    try:
        fa()
        return "scritto"
    except (persona.FuoriForma, persona.Perdita) as e:
        return f"{type(e).__name__}: {e}"


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    f = t / "registro.csv"

    # ---------------------------------------------------------------- il lettore si ferma
    P1 = "P1;aperto;testo;1;1;;il testo;;;;;;;;;"
    for nome, corpo, atteso in (
        ("non e' in UTF-8", (TESTATA + A + P1.replace("il testo", "citt\xe0") + A).encode("cp1252"), "non e' in UTF-8"),
        ("porta i marcatori di un conflitto", TESTATA + A + "<<<<<<< HEAD" + A + P1 + A + "=======" + A + P1 + A
         + ">>>>>>> altro" + A, "porta i marcatori di un conflitto"),
        ("porta i marcatori di un conflitto con le fini riga di Windows", (TESTATA + A + "<<<<<<< HEAD" + A + P1 + A
                                                                        + ">>>>>>> altro" + A).replace(A, "\r\n"),
         "porta i marcatori di un conflitto"),
        ("ha la virgola fra le colonne", TESTATA.replace(";", ",") + A + P1.replace(";", ",") + A,
         "ha la virgola fra le colonne, e non il punto e virgola"),
        ("ha la tabulazione fra le colonne", TESTATA.replace(";", "\t") + A + P1.replace(";", "\t") + A,
         "ha la tabulazione fra le colonne"),
        ("non ha la colonna «id»", TESTATA.replace("id;", "codice;") + A + P1 + A, "non ha la colonna «id»"),
        ("porta una colonna che i programmi non scrivono", TESTATA + ";mia_nota" + A + P1 + ";da rileggere" + A,
         "porta colonne che la verifica non scrive (mia_nota)"),
        ("porta due colonne con lo stesso nome", TESTATA + ";commento" + A + P1 + ";x" + A, "due colonne con lo stesso nome"),
        ("porta una riga con piu' campi dell'intestazione", TESTATA + A + P1 + ";la coda di un commento" + A,
         "porta righe con piu' campi dell'intestazione (P1)"),
        ("porta una riga senza identificativo", TESTATA + A + P1 + A + ";" * (len(CAMPI) - 1) + A,
         "porta una riga senza identificativo (la riga 3 del file)"),
        ("porta due righe con lo stesso identificativo", TESTATA + A + P1 + A + P1.replace("aperto", "visto") + A,
         "porta due righe con l'identificativo P1"),
    ):
        if isinstance(corpo, bytes):
            f.write_bytes(corpo)
        else:
            f.write_text(corpo, encoding="utf-8-sig", newline="")
        prima = f.read_bytes()
        visto = fermo(f)
        esito(f"un registro che {nome} ferma il lettore, con la sua ragione, e resta com'era",
              atteso in visto and f.read_bytes() == prima and not persona.file_confronto(f).exists(), visto)

    # ---------------------------------------------------------------- il lettore legge
    f.unlink()
    R = persona.Registro(f)
    esito("un registro che non c'e' e' un registro senza righe, e non c'e' un primo giro da dire",
          (R.esiste, R.righe, R.primo_giro, R.avvisi) == (False, [], False, []), vars(R))
    f.write_bytes(b"\xef\xbb\xbf")
    R = persona.Registro(f)
    esito("un registro vuoto e' un registro senza righe, e vuoto lo dice", (R.esiste, R.righe, R.vuoto) == (True, [], True),
          vars(R))
    f.write_text(A + "  " + A, encoding="utf-8-sig", newline="")
    vuoto_bianco = persona.Registro(f).vuoto
    f.write_text(TESTATA + A, encoding="utf-8-sig", newline="")
    R = persona.Registro(f)
    esito("un registro di sole righe bianche e' vuoto; uno con la sola intestazione no, ed e' senza righe",
          vuoto_bianco is True and (R.righe, R.vuoto) == ([], False), vars(R))
    f.write_text(TESTATA + A + "P1;aperto;testo" + A + "P2" + A, encoding="utf-8-sig", newline="")
    R = persona.Registro(f)
    esito("una riga con meno campi dell'intestazione si legge con i campi che mancano vuoti, e il modulo la dice",
          R.corte == ["P1", "P2"] and R.riga("P2") == dict({k: "" for k in CAMPI}, id="P2")
          and R.riga("P1")["tipo"] == "testo" and R.riga("P1")["commento"] == "", vars(R))
    R.riga("P1")["esito"] = "ok"
    visto = che_cosa(R.scrivi)
    esito("su un registro con righe di meno campi una decisione non si scrive", "FuoriForma" in visto
          and "meno campi dell'intestazione (P1, P2)" in visto and "P1;aperto;testo" + A in f.read_text(encoding="utf-8-sig"),
          visto)
    # la riga che ha perso un separatore: i campi che seguono sono scivolati, e la verifica non la riscrive intera
    scivolata = "P1;aperto;testo;1;1;pdf;md;;AB;A/B;lettura;correggi;Bea Rossi;2026-01-02;visto"
    f.write_text(TESTATA + A + scivolata + A, encoding="utf-8-sig", newline="")
    prima = f.read_bytes()
    R = persona.Registro(f)
    visto = che_cosa(lambda: R.sostituisci([dict(r) for r in R.righe], {}))
    esito("su un registro con una riga di meno campi la verifica non riscrive il registro intero: si ferma, e il "
          "rimedio e' sistemarla a mano, non rilanciare la verifica",
          "FuoriForma" in visto and "meno campi dell'intestazione (P1)" in visto and "va sistemato a mano" in visto
          and "si rilancia la verifica" not in visto and f.read_bytes() == prima
          and persona.Registro(f).corte == ["P1"], visto)
    SCOMODO = 'visto; con "virgolette", un a capo' + A + "seconda riga e un separatore di riga di Unicode, è à ù"
    scrivi(f, [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento=SCOMODO), riga("P2")])
    f.write_bytes(f.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    R = persona.Registro(f)
    esito("un campo con il punto e virgola, le virgolette, un a capo e un separatore di riga di Unicode e' un campo solo, "
          "anche con le fini riga di Windows", [r["id"] for r in R.righe] == ["P1", "P2"]
          and R.riga("P1")["commento"].replace("\r\n", A) == SCOMODO, R.righe)

    # ---------------------------------------------------------------- scrivere una decisione
    scrivi(f, [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento=SCOMODO), riga("P2"), riga("P3")])
    prima = f.read_bytes()
    R = persona.Registro(f)
    esito("una scrittura senza decisioni non tocca il file", R.scrivi() is False and f.read_bytes() == prima
          and not persona.file_confronto(f).exists())
    R.riga("P2").update(prima="AB", dopo="A/B", esito="correggi", chi="giudici 3/3", quando="2026-01-03", commento="letto")
    scritto = R.scrivi()
    dopo = leggi(f)
    esito("una decisione si scrive nella sua riga, e le altre righe restano campo per campo",
          scritto is True and dopo["P2"] == riga("P2", prima="AB", dopo="A/B", esito="correggi", chi="giudici 3/3",
                                                 quando="2026-01-03", commento="letto")
          and dopo["P1"] == riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento=SCOMODO)
          and dopo["P3"] == riga("P3") and not persona.file_confronto(f).exists(), dopo)
    for nome, cambia, atteso in (
        ("cambia un campo che non e' di una decisione", lambda R: R.riga("P3").update(md="un altro testo"),
         "Perdita: registro.csv, riga P3: una scrittura di decisioni non cambia md"),
        ("aggiunge una riga", lambda R: R.righe.append(riga("P9")), "non aggiunge, non toglie e non sposta righe"),
        ("toglie una riga", lambda R: R.righe.pop(0), "non aggiunge, non toglie e non sposta righe"),
        ("cambia l'identificativo di una riga", lambda R: R.riga("P3").update(id="P4"), "non sposta righe"),
    ):
        prima = f.read_bytes()
        R = persona.Registro(f)
        cambia(R)
        visto = che_cosa(R.scrivi)
        esito(f"una scrittura di decisioni che {nome} si ferma, e il file resta com'era",
              atteso in visto and f.read_bytes() == prima, visto)
    R = persona.Registro(f)
    R.riga("P3")["esito"] = "ok"
    f.write_bytes(f.read_bytes().replace(b"P3;", b"P3;visto a mano", 1))
    cambiato = f.read_bytes()
    visto = che_cosa(R.scrivi)
    esito("un registro cambiato sul disco fra la lettura e la scrittura non si riscrive: la scrittura si ferma e lo dice",
          "FuoriForma" in visto and "cambiato sul disco" in visto and f.read_bytes() == cambiato
          and not list(t.glob("*.nuovo")), visto)
    corti = ["id", "pagina", "md", "prima", "dopo", "esito", "chi", "quando", "commento"]
    scrivi(f, [riga("P1"), riga("P2")], campi=corti)
    R = persona.Registro(f)
    R.riga("P1").update(esito="ok", chi="Ada", quando="2026-01-04", commento="visto")
    R.scrivi()
    esito("una decisione su un registro con meno colonne tiene le colonne del file, nel loro ordine",
          f.read_text(encoding="utf-8-sig").splitlines()[0] == ";".join(corti) and leggi(f)["P1"]["chi"] == "Ada",
          f.read_text(encoding="utf-8-sig"))
    scrivi(f, [riga("P1")], campi=["id", "pagina", "md", "esito"])
    prima = f.read_bytes()
    R = persona.Registro(f)
    R.riga("P1")["esito"] = "ok"
    visto = che_cosa(R.scrivi)
    esito("su un registro senza le colonne della firma una decisione non si scrive",
          R.manca_per_decidere() == ["prima", "dopo", "chi", "quando", "commento"] and "FuoriForma" in visto
          and "non ha le colonne prima, dopo, chi, quando, commento" in visto and f.read_bytes() == prima, visto)

    # ---------------------------------------------------------------- la scrittura della verifica
    scrivi(f, [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento="visto"), riga("Z9", esito="ok")],
           campi=["id", "pagina", "md", "esito", "chi", "quando", "commento"])
    for nome, nuove, atteso in (
        ("perde una riga del file", [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento="visto")],
         "la riga Z9 c'e' nel file e non nel registro ricalcolato"),
        ("cambia il nome di chi ha deciso", [riga("P1", esito="ok", chi="Ada", quando="2026-01-02", commento="visto"),
                                              riga("Z9", esito="ok")], "riga P1: il registro ricalcolato cambia chi"),
        ("svuota un commento", [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02"), riga("Z9", esito="ok")],
         "riga P1: il registro ricalcolato cambia commento"),
        ("mette un commento al posto di un altro", [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento="la prova di adesso"), riga("Z9", esito="ok")],
         "riga P1: il registro ricalcolato cambia commento"),
        ("porta due volte una riga", [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento="visto"),
                                       riga("Z9", esito="ok"), riga("Z9", esito="ok")], "due righe con lo stesso identificativo"),
    ):
        prima = f.read_bytes()
        R = persona.Registro(f)
        visto = che_cosa(lambda: R.sostituisci(nuove, {"P1": False}))
        esito(f"un registro ricalcolato che {nome} non si scrive", "Perdita" in visto and atteso in visto
              and f.read_bytes() == prima and not persona.file_confronto(f).exists(), visto)
    R = persona.Registro(f)
    R.sostituisci([riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento="visto"),
                   riga("Z9", esito="ok", quando="2026-01-05"), riga("P2", prima="AB", dopo="A/B")], {"P1": False, "P2": False})
    esito("il registro ricalcolato si scrive con tutte le colonne, e puo' riempire una firma che il file non aveva",
          f.read_text(encoding="utf-8-sig").splitlines()[0] == TESTATA and leggi(f)["Z9"]["quando"] == "2026-01-05"
          and set(leggi(f)) == {"P1", "Z9", "P2"}, f.read_text(encoding="utf-8-sig"))
    R = persona.Registro(f)
    davanti = che_cosa(lambda: R.sostituisci([riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02", commento="la prova di adesso · visto"),
                                               riga("Z9", esito="ok", quando="2026-01-05"), riga("P2", prima="AB", dopo="A/B")], {"P1": False, "P2": False}))
    esito("davanti a un commento il registro ricalcolato puo' mettere quello di una decisione nuova: quello di prima resta intero",
          "Perdita" not in davanti and leggi(f)["P1"]["commento"] == "la prova di adesso · visto", davanti)

    # ---------------------------------------------------------------- la correzione della persona
    scrivi(f, [riga("P1", prima="AB", dopo="A/B"), riga("P2", prima="AB", dopo="A-B"), riga("P3"),
               riga("P4", prima="AB", dopo="A/B", esito="correggi", chi="Bea Rossi")])
    persona.file_confronto(f).unlink()   # quello della scrittura di prima: qui il registro non ne ha ancora uno
    R = persona.Registro(f)
    esito("al primo giro, senza il file di confronto, si tiene ogni dopo diverso dalla proposta di adesso, e il modulo "
          "dice che e' il primo giro",
          R.primo_giro is True and R.tieni_dopo("P1", "A/B") == (False, False) and R.tieni_dopo("P2", "A/B") == (True, True)
          and R.tieni_dopo("P3", "A/B") == (False, False) and R.tieni_dopo("P9", "A/B") == (False, False),
          [R.tieni_dopo(x, "A/B") for x in ("P1", "P2", "P3", "P9")])
    R.sostituisci([riga("P1", prima="AB", dopo="A/B"), riga("P2", prima="AB", dopo="A-B"), riga("P3", prima="AB", dopo="A/B"),
                   riga("P4", prima="AB", dopo="A/B", esito="correggi", chi="Bea Rossi")],
                  {"P1": False, "P2": True, "P3": False, "P4": False})
    confronto = json.loads(persona.file_confronto(f).read_text(encoding="utf-8"))["righe"]
    esito("la scrittura della verifica lascia accanto al registro il file di confronto, con il prima e il dopo scritti e "
          "di chi e' il dopo", persona.file_confronto(f).name == "confronto-registro.json"
          and confronto["P2"] == {"prima": "AB", "dopo": "A-B", "persona": True}
          and confronto["P3"] == {"prima": "AB", "dopo": "A/B", "persona": False} and set(confronto) == {"P1", "P2", "P3", "P4"},
          confronto)
    R = persona.Registro(f)
    esito("con il file di confronto la proposta scritta dal programma non si tiene, e la correzione della persona si' "
          "anche quando la proposta di adesso e' diventata uguale",
          R.primo_giro is False and R.tieni_dopo("P1", "A:B") == (False, False) and R.tieni_dopo("P3", "A:B") == (False, False)
          and R.tieni_dopo("P2", "A-B") == (True, True), [R.tieni_dopo(x, "A:B") for x in ("P1", "P2", "P3")])
    righe = list(leggi(f).values())
    righe[0]["dopo"] = "A:B"      # P1: una persona scrive la sua correzione al posto della proposta, senza esito
    scrivi(f, righe)
    R = persona.Registro(f)
    visto = che_cosa(lambda: R.sostituisci([riga("P1", prima="AB", dopo="A/B"), riga("P2", prima="AB", dopo="A-B"),
                                            riga("P3", prima="AB", dopo="A/B"),
                                            riga("P4", prima="AB", dopo="A/B", esito="correggi", chi="Bea Rossi")],
                                           {"P1": True, "P2": True, "P3": False, "P4": False}))
    esito("un dopo che il file porta diverso da quello del confronto e' della persona, e il registro ricalcolato che lo "
          "cambia non si scrive", R.tieni_dopo("P1", "A/B") == (True, True) and "Perdita" in visto
          and "riga P1: il registro ricalcolato cambia dopo della correzione che si tiene" in visto
          and leggi(f)["P1"]["dopo"] == "A:B", visto)
    R = persona.Registro(f)
    R.riga("P3").update(prima="AB", dopo="A B", esito="correggi", chi="giudici 3/3", quando="2026-01-06", commento="letto")
    R.scrivi()
    confronto = json.loads(persona.file_confronto(f).read_text(encoding="utf-8"))["righe"]
    R = persona.Registro(f)
    esito("una decisione di un programma aggiorna nel confronto la sola riga di cui ha cambiato la correzione: il suo dopo "
          "non e' della persona, e quello della persona lo resta",
          confronto["P3"] == {"prima": "AB", "dopo": "A B", "persona": False} and confronto["P1"]["dopo"] == "A/B"
          and R.tieni_dopo("P3", "x") == (False, False) and R.tieni_dopo("P1", "x") == (True, True), confronto)
    buono = persona.file_confronto(f).read_text(encoding="utf-8")
    persona.file_confronto(f).write_text("{ non e' un JSON", encoding="utf-8")
    non_json = fermo(f)
    persona.file_confronto(f).write_text("<<<<<<< HEAD" + A + buono + "=======" + A + buono + ">>>>>>> altro" + A,
                                         encoding="utf-8")
    in_conflitto = fermo(f)
    esito("un file di confronto che non e' nella forma del modulo, o che porta i marcatori di un conflitto, ferma il "
          "lettore con la sua ragione, e non vale come assente",
          "che non e' nella forma che i programmi scrivono" in non_json
          and "con i marcatori di un conflitto" in in_conflitto, (non_json, in_conflitto))
    persona.file_confronto(f).unlink()
    R = persona.Registro(f)
    esito("tolto il file di confronto, e' di nuovo il primo giro",
          R.primo_giro is True and R.tieni_dopo("P2", "A-B") == (False, False) and R.tieni_dopo("P2", "A/B") == (True, True))

    # ---------------------------------------------------------------- le trasformazioni di un foglio di calcolo
    CASI = [("0.50", "0.5", True), ("007", "7", True), ("1.0", "1", True), ("1e3", "1000", True), ("0.50", "0,5", True),
            ("12345678901234567", "1.23457E+16", True), ("1-2", "01-feb", True), ("1/2", "1-Jan", True),
            ("3-4", "03/04/2026", True), ("1.5", "01-mag", True), ("=A1", "#NAME?", True), ("+x", "x", True),
            ("true", "VERO", True), ("TRUE", "true", True), ("12e4", "120000", True),
            ("true", "false", False), ("vero", "falso", False), ("3-4", "3-4 in the margin", False),
            ("1/2", "1/2 of the set", False), ("12-15", "pp. 12-15 general", False), ("1.2", "1.2.10", False),
            ("12e45678", "9.9E+99999", False), ("1e400", "7e999", False),
            ("3-4", "03.04.2026", True), ("3-4", "03-04-2026", True), ("12-15", "12 general", False),
            ("1-2", "1 set", False), ("3-4", "4 marks", False),
            ("0.50", "0.51", False), ("0.50", "0.50", False), ("0.50", "", False), ("", "0.5", False),
            ("AB", "A/B", False), ("$v = 3$", "$\\nu = 3$", False), ("1-2", "1–2", False), ("closed", "c1osed", False),
            ("10", "100", False), ("x", "+x", False)]
    visti = [(a, b, persona.trasformato(a, b)) for a, b, _ in CASI]
    esito("le trasformazioni di un foglio di calcolo si riconoscono - lo stesso numero scritto in un altro modo, una data, "
          "una formula, un valore logico - e una correzione vera no",
          [bool(v) for _, _, v in visti] == [atteso for _, _, atteso in CASI], visti)

    def con_il_confronto(righe, della_persona):
        scrivi(f, righe)
        persona.file_confronto(f).unlink(missing_ok=True)
        R = persona.Registro(f)
        R.sostituisci(righe, della_persona)

    con_il_confronto([riga("P1", prima="0.5O", dopo="0.50"), riga("P2", prima="AB", dopo="A/B")], {"P1": False, "P2": False})
    righe = list(leggi(f).values())
    righe[0].update(dopo="0.5", esito="correggi", chi="Bea Rossi")    # il foglio di calcolo riscrive il dopo, la persona approva
    scrivi(f, righe)
    R = persona.Registro(f)
    esito("un dopo tornato come un foglio di calcolo riscrive un numero fa la riga sospetta, e l'avviso dice che cosa c'era "
          "e che cosa c'e'", set(R.sospette) == {"P1"} and len(R.avvisi) == 1 and "«dopo» era «0.50» e ora e' «0.5»" in R.avvisi[0]
          and "riga P1" in R.avvisi[0] and R.tieni_dopo("P1", "0.50") == (True, True), R.avvisi)
    R.sostituisci([riga("P1", prima="0.5O", dopo="0.5", esito="correggi", chi="Bea Rossi"), riga("P2", prima="AB", dopo="A/B")],
                  {"P1": True, "P2": False})
    R = persona.Registro(f)
    esito("la riga sospetta resta sospetta al giro dopo, finche' il file la porta cosi': il confronto tiene cio' che il "
          "modulo aveva scritto, e la firma della persona resta nel file",
          set(R.sospette) == {"P1"} and leggi(f)["P1"]["esito"] == "correggi" and leggi(f)["P1"]["dopo"] == "0.5", R.avvisi)
    righe = list(leggi(f).values())
    righe[0]["dopo"] = "0.50"
    scrivi(f, righe)
    R = persona.Registro(f)
    esito("rimesso il valore scritto, la riga non e' piu' sospetta", R.sospette == {} and R.avvisi == [], R.avvisi)
    righe[0]["dopo"] = "0.7"
    scrivi(f, righe)
    R = persona.Registro(f)
    esito("una correzione che una trasformazione non spiega non e' sospetta: e' della persona",
          R.sospette == {} and R.tieni_dopo("P1", "0.50") == (True, True), R.avvisi)
    con_il_confronto([riga("P1", prima="1-2", dopo="1–2"), riga("P2", prima="AB", dopo="A/B")], {"P1": False, "P2": False})
    righe = list(leggi(f).values())
    righe[0]["prima"] = "01-feb"
    scrivi(f, righe)
    R = persona.Registro(f)
    esito("anche un prima tornato come un foglio di calcolo scrive una data fa la riga sospetta",
          set(R.sospette) == {"P1"} and "«prima» era «1-2» e ora e' «01-feb»" in R.avvisi[0] and R.di_chi("P1") == "sospetta",
          R.avvisi)
    con_il_confronto([riga("12e4", prima="AB", dopo="A/B", esito="correggi", chi="Bea Rossi"), riga("P2"), riga("9e9")],
                     {"12e4": False, "P2": False, "9e9": False})
    righe = list(leggi(f).values())
    righe[0]["id"] = "120000"
    righe[2]["id"] = "7e7"      # un altro identificativo, che non e' lo stesso numero: non e' una trasformazione
    scrivi(f, righe)
    R = persona.Registro(f)
    esito("un identificativo tornato come un foglio di calcolo riscrive un numero si dice: la riga di prima non c'e' piu'; "
          "e un identificativo cambiato in un altro numero no",
          len(R.avvisi) == 1 and "la riga 120000 non c'era, e la riga 12e4 non c'e' piu'" in R.avvisi[0], R.avvisi)

    # ---------------------------------------------------------------- di chi e' il dopo di una riga
    con_il_confronto([riga("P1", prima="AB", dopo="A/B"), riga("P2", prima="AB", dopo="A-B"), riga("P3"),
                      riga("P4", prima="0.5O", dopo="0.50")], {"P1": False, "P2": True, "P3": False, "P4": False})
    righe = list(leggi(f).values())
    righe[3]["dopo"] = "0.5"
    scrivi(f, righe + [riga("P5", prima="AB", dopo="A:B")])   # P5 la scrive una mano: il confronto non la porta
    R = persona.Registro(f)
    esito("di_chi dice di chi e' il dopo di ogni riga: del programma, della persona, sospetto, vuoto, e ignoto per la riga "
          "che il confronto non porta e per ogni riga quando il confronto manca",
          [R.di_chi(x) for x in ("P1", "P2", "P3", "P4", "P5", "P9")] == ["programma", "persona", "vuoto", "sospetta",
                                                                          "ignoto", "vuoto"],
          [R.di_chi(x) for x in ("P1", "P2", "P3", "P4", "P5", "P9")])
    R.riga("P1").update(prima="AB", dopo="A B", esito="correggi", chi="giudici 3/3", quando="2026-01-06", commento="letto")
    R.scrivi()
    R.sostituisci(list(leggi(f).values()) + [riga("P7", prima="AB", dopo="A/B")],
                  {"P1": False, "P2": True, "P3": False, "P4": True, "P5": True, "P7": False})
    esito("dopo una scrittura lo stesso oggetto risponde con il registro di adesso, anche di una riga appena nata",
          R.di_chi("P1") == "programma" and R.di_chi("P7") == "programma" and R.tieni_dopo("P7", "x") == (False, False)
          and R.di_chi("P5") == "persona", [R.di_chi(x) for x in ("P1", "P5", "P7")])
    persona.file_confronto(f).unlink()
    R = persona.Registro(f)
    esito("senza il file di confronto di_chi risponde ignoto per ogni riga che porta un dopo",
          [R.di_chi(x) for x in ("P1", "P2", "P3")] == ["ignoto", "ignoto", "vuoto"], [R.di_chi(x) for x in ("P1", "P2", "P3")])

    # ---------------------------------------------------------------- altre forme che fermano il lettore
    for nome, corpo, atteso in (
        ("apre le virgolette di un campo e non le chiude", TESTATA + A + "P0;aperto;testo;1;1;;il testo;;;;;;;;;" + A
         + 'P1;aperto;testo;1;1;;il testo;;;;;;;;;"da rivedere'
         + A + "P2;aperto;testo;1;1;;il testo;;;;;;correggi;Bea Rossi;;" + A + "P3;aperto;testo;1;1;;il testo;;;;;;ok;;;" + A,
         "non si legge come CSV dal record che comincia alla riga 3 del file"),
        ("porta un campo piu' lungo di quanto il lettore regge", TESTATA + A + "P1;aperto;testo;1;1;;" + "x" * 140000
         + ";;;;;;;;;" + A, "non si legge come CSV dal record che comincia alla riga 2 del file"),
        ("apre le virgolette nel nome di una colonna dell'intestazione e non le chiude",
         TESTATA.replace("commento", '"commento') + A + "P1;aperto;testo;1;1;;il testo;;;;;;;;;" + A,
         "non si legge come CSV dall'intestazione"),
        ("ha una colonna senza nome in coda all'intestazione", TESTATA + ";" + A + "P1;aperto;testo;1;1;;il testo;;;;;;;;;;" + A,
         "una colonna senza nome"),
        ("porta una riga senza identificativo dopo un campo su tre righe", TESTATA + A
         + 'P1;aperto;testo;1;1;;il testo;;;;;;;;;"uno' + A + "due" + A + 'tre"' + A + "P2;aperto;testo;1;1;;il testo;;;;;;;;;" + A
         + ";" * (len(CAMPI) - 1) + A, "una riga senza identificativo (la riga 6 del file)"),
    ):
        f.write_text(corpo, encoding="utf-8-sig", newline="")
        prima = f.read_bytes()
        visto = fermo(f)
        esito(f"un registro che {nome} ferma il lettore, con la sua ragione, e resta com'era",
              atteso in visto and f.read_bytes() == prima, visto[:300])

# ---------------------------------------------------------------- il registro che un altro programma tiene aperto
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    scrivi(f, [riga("P1"), riga("P2")])
    prima = f.read_bytes()
    R = persona.Registro(f)
    R.riga("P1").update(esito="ok", chi="Ada", quando="2026-01-04", commento="visto")
    vero = persona.os.replace

    tentativi = []

    def chiuso(*a, **k):
        tentativi.append(1)
        raise PermissionError(13, "il file e' aperto da un altro programma")

    def per_un_attimo(*a, **k):
        tentativi.append(1)
        if len(tentativi) < 3:
            raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero(*a, **k)
    attese, persona.ATTESE_SOSTITUZIONE = persona.ATTESE_SOSTITUZIONE, (0, 0, 0)
    persona.os.replace = per_un_attimo
    try:
        scritto = che_cosa(R.scrivi)
    finally:
        persona.os.replace = vero
    esito("un registro che un altro processo tiene per un istante si sostituisce al tentativo dopo: la scrittura riesce",
          scritto == "scritto" and len(tentativi) == 3 and leggi(f)["P1"]["chi"] == "Ada"
          and [p.name for p in Path(t).iterdir()] == ["registro.csv"], scritto)
    # chi teneva il registro lo salva, con una decisione sua, e lo lascia mentre il modulo aspetta: non si scrive sopra
    R = persona.Registro(f)
    R.riga("P1")["commento"] = "un'altra decisione del programma"
    del tentativi[:]

    def salva_e_lascia(*a, **k):
        tentativi.append(1)
        if len(tentativi) == 1:
            righe = list(leggi(f).values())
            righe[1].update(esito="originale", chi="Bea Rossi")
            scrivi(f, righe)
            raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero(*a, **k)
    persona.os.replace = salva_e_lascia
    try:
        salvato = che_cosa(R.scrivi)
    finally:
        persona.os.replace = vero
    esito("se chi teneva il registro lo salva mentre il modulo aspetta, il modulo non ci scrive sopra: si ferma e dice che "
          "e' cambiato sul disco, e la decisione salvata resta",
          "FuoriForma" in salvato and "cambiato sul disco" in salvato and len(tentativi) == 1
          and leggi(f)["P2"]["esito"] == "originale" and leggi(f)["P2"]["chi"] == "Bea Rossi"
          and [p.name for p in Path(t).iterdir()] == ["registro.csv"], salvato)
    # un errore del sistema che non e' un rifiuto: non si riprova, e si dice
    R = persona.Registro(f)
    R.riga("P1")["commento"] = "ancora"
    prima = f.read_bytes()
    del tentativi[:]

    def pieno(*a, **k):
        tentativi.append(1)
        raise OSError(28, "non c'e' spazio sul disco")
    persona.os.replace = pieno
    try:
        visto = che_cosa(R.scrivi)
    finally:
        persona.os.replace = vero
    esito("un errore del sistema alla sostituzione, che non e' un rifiuto, ferma al primo tentativo con la ragione, e "
          "accanto non resta niente", "FuoriForma" in visto and "non si lascia sostituire (OSError)" in visto
          and len(tentativi) == 1 and f.read_bytes() == prima and [p.name for p in Path(t).iterdir()] == ["registro.csv"],
          visto)
    prima = f.read_bytes()
    R = persona.Registro(f)
    R.riga("P1").update(commento="visto di nuovo")
    del tentativi[:]
    persona.os.replace = chiuso
    try:
        visto = che_cosa(R.scrivi)
    finally:
        persona.os.replace = vero
        persona.ATTESE_SOSTITUZIONE = attese
    esito("un registro che un altro programma tiene aperto non si sostituisce: la scrittura si ferma con la ragione, il "
          "registro resta com'era e accanto non resta niente",
          "FuoriForma" in visto and "non si lascia sostituire (PermissionError)" in visto and len(tentativi) == 4
          and f.read_bytes() == prima
          and [p.name for p in Path(t).iterdir()] == ["registro.csv"], visto)

# ---------------------------------------------------------------- lo stesso marcatore di conflitto negli altri programmi
m = re.search(r'^MARCATORE_CONFLITTO = r"([^"]+)"', (QUI / "pdf2md.py").read_text(encoding="utf-8"), re.M)
esito("il marcatore di un conflitto e' lo stesso di pdf2md.py, da cui lo prende la verifica",
      m is not None and m.group(1) == persona.MARCATORE_CONFLITTO, m.group(1) if m else "non trovato")

# Il registro e il suo confronto si scrivono in tre tempi - il confronto di passaggio, il registro, il confronto nuovo -:
# un rifiuto che dura, in qualunque tempo, lascia un confronto che dice il vero, e la proposta del programma non diventa
# della persona
def con_rifiuto(fa, quale, dopo_quanti=0):
    """Esegue fa con la sostituzione del file quale (il nome) rifiutata sempre, dopo le prime dopo_quanti riuscite."""
    vero, attese = persona.os.replace, persona.ATTESE_SOSTITUZIONE
    riuscite = []

    def rifiuta(sorgente, destinazione, *a, **k):
        if Path(destinazione).name == quale:
            if len(riuscite) >= dopo_quanti:
                raise PermissionError(13, "il file e' aperto da un altro programma")
            riuscite.append(1)
        return vero(sorgente, destinazione, *a, **k)
    persona.os.replace, persona.ATTESE_SOSTITUZIONE = rifiuta, (0, 0)
    try:
        return che_cosa(fa)
    finally:
        persona.os.replace, persona.ATTESE_SOSTITUZIONE = vero, attese


for nome, quale, dopo_quanti, scritto_atteso, dopo_atteso in (
    ("al primo tempo, il confronto di passaggio", "confronto-registro.json", 0,
     "FuoriForma: ha il file di confronto confronto-registro.json che non si lascia sostituire (PermissionError)", "A/B"),
    ("al secondo tempo, il registro", "registro.csv", 0, "FuoriForma: non si lascia sostituire (PermissionError)", "A/B"),
    ("al terzo tempo, il confronto nuovo", "confronto-registro.json", 1, "scritto", "A÷B"),
):
    for modo in ("scrivi", "sostituisci"):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "registro.csv"
            scrivi(f, [riga("Q7", prima="AB", dopo="A/B"), riga("Q8", prima="CD", dopo="C-D"),
                       riga("Q9", prima="0.5O", dopo="0.5")])
            persona.file_confronto(f).write_text(json.dumps({"righe": {
                "Q7": {"prima": "AB", "dopo": "A/B", "persona": False},
                "Q8": {"prima": "CD", "dopo": "C/D", "persona": False},
                "Q9": {"prima": "0.5O", "dopo": "0.50", "persona": False}}}), encoding="utf-8")
            R = persona.Registro(f)
            if modo == "scrivi":
                R.riga("Q7")["dopo"] = "A÷B"
                fatto = con_rifiuto(R.scrivi, quale, dopo_quanti)
            else:
                nuove = [dict(r) for r in R.righe]
                nuove[0]["dopo"] = "A÷B"
                fatto = con_rifiuto(lambda: R.sostituisci(nuove, {"Q7": False, "Q8": True, "Q9": True}), quale, dopo_quanti)
            L = persona.Registro(f)
            esito(f"{modo}, con un rifiuto che dura {nome}: il registro porta il dopo che deve, e di chi e' ogni dopo "
                  f"resta vero",
                  fatto.startswith(scritto_atteso) and leggi(f)["Q7"]["dopo"] == dopo_atteso
                  and L.di_chi("Q7") == "programma" and L.di_chi("Q8") == "persona" and L.di_chi("Q9") == "sospetta"
                  and not [p.name for p in Path(t).iterdir() if p.name.endswith(".nuovo")],
                  (fatto, leggi(f)["Q7"]["dopo"], L.di_chi("Q7"), L.di_chi("Q8"), L.di_chi("Q9"),
                   persona.file_confronto(f).read_text(encoding="utf-8")))
            if dopo_quanti:
                esito(f"{modo}, con il confronto nuovo rifiutato: il modulo lo dice fra gli avvisi, e la scrittura dopo "
                      f"lo riporta alla forma di sempre",
                      any("resta quello di passaggio" in x for x in R.avvisi)
                      and (L.riga("Q8").update(commento="visto") or True) and che_cosa(L.scrivi) == "scritto"
                      and "anche" not in persona.file_confronto(f).read_text(encoding="utf-8")
                      and persona.Registro(f).di_chi("Q7") == "programma", R.avvisi)

# Le guardie di sostituisci, gli avvisi, gli errori del sistema e il registro che cambia sotto il programma
def confronto_di(f, righe):
    persona.file_confronto(f).write_text(json.dumps({"righe": righe}), encoding="utf-8")


def c(prima, dopo, della=False):
    return {"prima": prima, "dopo": dopo, "persona": della}


with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    # al primo giro un prima diverso con il dopo della proposta non si tiene, e si dice con la coppia di prima
    scrivi(f, [riga("P1", prima="A B", dopo="A/B"), riga("P2", prima="01-feb", dopo="1–2"), riga("P3", prima="", dopo="A/B"),
               riga("P4", prima="A B", dopo="A/B", esito="ok"), riga("P5", prima="AB", dopo="A/B")])
    R = persona.Registro(f)
    detti = {x: R.prima_diverso(x, "AB", "A/B") for x in ("P1", "P3", "P4", "P5")}
    esito("al primo giro un prima diverso con il dopo della proposta non si tiene e ha l'avviso con la coppia del file, "
          "anche vuoto; un prima che un foglio di calcolo ha riscritto, una riga con l'esito e una riga uguale alla "
          "proposta no",
          R.tieni_dopo("P1", "A/B") == (False, False) and "«A B»" in (detti["P1"] or "") and "«AB»" in (detti["P1"] or "")
          and "va rimesso nel registro" in (detti["P1"] or "") and "il file di confronto manca" in (detti["P1"] or "")
          and "il prima «»" in (detti["P3"] or "")
          and R.prima_diverso("P2", "1-2", "1–2") is None and detti["P4"] is None and detti["P5"] is None, detti)
    R.sostituisci([riga("P1", prima="AB", dopo="A/B"), riga("P2", prima="1-2", dopo="1–2"), riga("P3", prima="AB", dopo="A/B"),
                   riga("P4", prima="A B", dopo="A/B", esito="ok"), riga("P5", prima="AB", dopo="A/B")],
                  {x: False for x in ("P1", "P2", "P3", "P4", "P5")})
    R = persona.Registro(f)
    esito("riscritta la riga con la proposta, il confronto la dice del programma, e l'avviso del primo giro tace",
          R.prima_diverso("P1", "AB", "A/B") is None and R.di_chi("P1") == "programma", R.di_chi("P1"))
    righe = list(leggi(f).values()) + [riga("P6", prima="A B", dopo="A/B")]
    scrivi(f, righe)
    R = persona.Registro(f)
    detto = R.prima_diverso("P6", "AB", "A/B") or ""
    esito("con il file di confronto che non porta la riga l'avviso dice questo, e non che il file manca",
          R.primo_giro is False and "il file di confronto non porta la riga" in detto and "manca" not in detto, detto)
    persona.file_confronto(f).unlink()   # le prove che seguono sono del primo giro
    # al primo giro il dopo tenuto non si cambia
    scrivi(f, [riga("P2", prima="AB", dopo="A-B")])
    prima = f.read_bytes()
    R = persona.Registro(f)
    tiene = R.tieni_dopo("P2", "A/B")
    visto = che_cosa(lambda: R.sostituisci([riga("P2", prima="AB", dopo="A/B")], {"P2": True}))
    esito("al primo giro il registro ricalcolato che cambia un dopo che tieni_dopo tiene non si scrive",
          tiene == (True, True) and visto.startswith("Perdita") and "riga P2" in visto and f.read_bytes() == prima
          and not persona.file_confronto(f).exists(), visto)
    # il prima di una correzione della persona, e la correzione di una riga di storia, non si cambiano
    scrivi(f, [riga("P2", prima="A B", dopo="A-B"), riga("Z9", prima="AB", dopo="A-B")])
    confronto_di(f, {"P2": c("AB", "A/B"), "Z9": c("AB", "A/B")})
    prima = f.read_bytes()
    R = persona.Registro(f)
    stati = [R.di_chi("P2"), R.di_chi("Z9")]
    del_prima = che_cosa(lambda: R.sostituisci([riga("P2", prima="AB", dopo="A-B"), riga("Z9", prima="AB", dopo="A-B")],
                                               {"P2": True}))
    R = persona.Registro(f)
    di_storia = che_cosa(lambda: R.sostituisci([riga("P2", prima="A B", dopo="A-B"), riga("Z9", prima="AB", dopo="A:B")],
                                               {"P2": True}))
    esito("il registro ricalcolato che cambia il prima di una correzione della persona, o la correzione di una riga di "
          "storia che e' sua, non si scrive",
          stati == ["persona", "persona"] and del_prima.startswith("Perdita") and "riga P2" in del_prima
          and "cambia prima" in del_prima and di_storia.startswith("Perdita") and "riga Z9" in di_storia
          and f.read_bytes() == prima, (stati, del_prima, di_storia))
    # la guardia sulla firma: anche l'esito e la data
    scrivi(f, [riga("P1", prima="AB", dopo="A/B", esito="correggi", chi="Bea Rossi", quando="2026-01-02")])
    confronto_di(f, {"P1": c("AB", "A/B")})
    R = persona.Registro(f)
    via_esito = che_cosa(lambda: R.sostituisci([riga("P1", prima="AB", dopo="A/B", esito="ok", chi="Bea Rossi",
                                                     quando="2026-01-02")], {}))
    R = persona.Registro(f)
    via_data = che_cosa(lambda: R.sostituisci([riga("P1", prima="AB", dopo="A/B", esito="correggi", chi="Bea Rossi",
                                                    quando="2026-02-03")], {}))
    esito("il registro ricalcolato che cambia l'esito o la data che il file porta non si scrive",
          via_esito.startswith("Perdita") and "cambia esito" in via_esito
          and via_data.startswith("Perdita") and "cambia quando" in via_data, (via_esito, via_data))
    # la riga sospetta: il suo dopo non si cambia, si tiene anche uguale alla proposta, e una riga con un campo
    # trasformato e l'altro cambiato a mano e' della persona
    scrivi(f, [riga("Q1", prima="AB", dopo="0.5"), riga("Q2", prima="0.5", dopo="A-B")])
    confronto_di(f, {"Q1": c("AB", "0.50"), "Q2": c("0.50", "A/B")})
    R = persona.Registro(f)
    stati = [R.di_chi("Q1"), R.di_chi("Q2"), R.tieni_dopo("Q1", "0.5")]
    sospetta = che_cosa(lambda: R.sostituisci([riga("Q1", prima="AB", dopo="0.6"), riga("Q2", prima="0.5", dopo="A-B")],
                                              {"Q1": True, "Q2": True}))
    esito("una riga sospetta: il registro ricalcolato che ne cambia il dopo non si scrive, si tiene anche quando il dopo "
          "e' uguale alla proposta di adesso, e una riga con un solo campo riscritto dal foglio e l'altro cambiato a mano "
          "e' sospetta",
          stati == ["sospetta", "sospetta", (True, True)] and sospetta.startswith("Perdita") and "riga Q1" in sospetta,
          (stati, sospetta))
    # il file di confronto: la riga di storia che la verifica tiene resta nel confronto; un JSON in un'altra forma ferma;
    # una decisione che cambia il solo esito non tocca il confronto
    scrivi(f, [riga("P1", prima="AB", dopo="A-B"), riga("Z8", prima="AB", dopo="A/B", esito="ok", chi="Bea Rossi")])
    confronto_di(f, {"P1": c("AB", "A/B"), "Z8": c("AB", "A/B")})
    R = persona.Registro(f)
    R.sostituisci([riga("P1", prima="AB", dopo="A-B"), riga("Z8", prima="AB", dopo="A/B", esito="ok", chi="Bea Rossi")],
                  {"P1": True})
    dopo_sost = json.loads(persona.file_confronto(f).read_text(encoding="utf-8"))["righe"]
    R = persona.Registro(f)
    R.riga("P1").update(esito="ok", chi="Bea Rossi")
    R.scrivi()
    dopo_esito = json.loads(persona.file_confronto(f).read_text(encoding="utf-8"))["righe"]
    confronto_di(f, {"P1": {"prima": 1}})
    fuori_forma = fermo(f)
    esito("il confronto tiene la riga di storia, cambia solo per le correzioni che cambiano, e in un'altra forma ferma",
          dopo_sost.get("Z8") == c("AB", "A/B") and dopo_sost.get("P1") == c("AB", "A-B", True)
          and dopo_esito == dopo_sost and "non e' nella forma che i programmi scrivono" in fuori_forma,
          (dopo_sost, dopo_esito, fuori_forma))
    persona.file_confronto(f).unlink()

    # l'avviso su un identificativo riscritto torna anche dopo che la verifica ha riscritto il registro
    scrivi(f, [riga("12e4", esito="ok", chi="Bea Rossi", quando="2026-01-02")])
    confronto_di(f, {"12e4": c("", "")})
    righe = list(leggi(f).values())
    righe[0]["id"] = "120000"
    scrivi(f, righe)
    R = persona.Registro(f)
    prima_avviso = any("12e4" in x for x in R.avvisi)
    R.sostituisci([riga("12e4"), dict(R.riga("120000"))], {"12e4": False})   # la verifica nomina ogni punto di adesso
    dopo_avviso = [x for x in persona.Registro(f).avvisi if "12e4" in x and "120000" in x]
    esito("l'avviso su un identificativo riscritto da un foglio di calcolo torna finche' il file porta quel valore, "
          "anche quando il punto e' tornato in una riga nuova", prima_avviso and len(dopo_avviso) == 1
          and "c'e' di nuovo" in dopo_avviso[0], persona.Registro(f).avvisi)
    persona.file_confronto(f).unlink()

    # un errore del sistema alla rilettura, il registro tolto dopo la lettura, o nato dopo la lettura: si ferma, e lo dice
    scrivi(f, [riga("P1")])
    R = persona.Registro(f)
    R.riga("P1")["commento"] = "visto"
    vero = Path.read_bytes

    def rifiutata(self, *a, **k):
        if self.name == "registro.csv":
            raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero(self, *a, **k)
    Path.read_bytes = rifiutata
    try:
        rilettura = che_cosa(R.scrivi)
    finally:
        Path.read_bytes = vero
    f.unlink()
    tolto = che_cosa(R.scrivi)
    R = persona.Registro(f)
    scrivi(f, [riga("P1", esito="ok", chi="Bea Rossi", quando="2026-01-02")])
    nato = che_cosa(lambda: R.sostituisci([riga("P1")], {}))
    esito("una rilettura rifiutata, il registro tolto dopo la lettura, o un registro nato dopo la lettura fermano la "
          "scrittura con la ragione, e la decisione salvata resta",
          rilettura.startswith("FuoriForma") and "non si rilegge" in rilettura and "PermissionError" in rilettura
          and tolto.startswith("FuoriForma") and "cambiato sul disco" in tolto
          and nato.startswith("FuoriForma") and "cambiato sul disco" in nato and leggi(f)["P1"]["chi"] == "Bea Rossi",
          (rilettura, tolto, nato))

    # il record che non si legge: la riga dove comincia, saltando le righe vuote
    f.write_text(TESTATA + A + "P1;aperto;testo" + ";" * (len(CAMPI) - 3) + A + A + A + 'P2;"aperto' + A,
                 encoding="utf-8-sig", newline="")
    esito("il messaggio di un record che non si legge dice la riga dove comincia, saltando le righe vuote",
          "dal record che comincia alla riga 5 del file" in fermo(f), fermo(f))

# Due programmi sullo stesso registro: il secondo che scrive dopo la lettura del primo ferma il primo prima che il
# confronto di passaggio cancelli il suo; la rettifica che revisione.py scrive e' della persona nel confronto
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    scrivi(f, [riga("P1", prima="AB", dopo="A/B")])
    confronto_di(f, {"P1": c("AB", "A/B")})
    A_ = persona.Registro(f)
    B_ = persona.Registro(f)
    B_.sostituisci([riga("P1", prima="AB", dopo="A-B")], {"P1": False})
    di_b = persona.file_confronto(f).read_bytes()
    A_.riga("P1")["dopo"] = "A:B"
    fermo_a = che_cosa(A_.scrivi)
    L = persona.Registro(f)
    esito("un programma che ha letto prima che un altro scrivesse si ferma prima di toccare il confronto: il confronto "
          "resta quello dell'altro, e la proposta resta del programma",
          fermo_a.startswith("FuoriForma") and "cambiato sul disco" in fermo_a
          and persona.file_confronto(f).read_bytes() == di_b and L.di_chi("P1") == "programma"
          and L.tieni_dopo("P1", "A:B") == (False, False), (fermo_a, L.di_chi("P1")))
    R = persona.Registro(f)
    R.riga("P1").update(dopo="A÷B", esito="correggi", chi="Ada", commento="rettifica della persona")
    R.scrivi(della_persona={"P1"})
    sua = json.loads(persona.file_confronto(f).read_text(encoding="utf-8"))["righe"]["P1"]
    righe = list(leggi(f).values())
    righe[0].update(esito="", chi="", quando="", commento="annullata: la rileggo")
    scrivi(f, righe)
    L = persona.Registro(f)
    esito("la correzione che una persona da' con una risposta e' sua nel confronto: annullata la chiusura, la verifica "
          "la tiene", sua == c("AB", "A÷B", True) and L.di_chi("P1") == "persona"
          and L.tieni_dopo("P1", "A-B") == (True, True), (sua, L.di_chi("P1")))
    persona.file_confronto(f).unlink()

    # gli errori del sistema in ogni tempo della scrittura: FuoriForma con la ragione, e accanto non resta niente
    scrivi(f, [riga("P1", prima="AB", dopo="A/B")])
    confronto_di(f, {"P1": c("AB", "A/B")})
    vero_replace, vero_rb = persona.os.replace, Path.read_bytes
    import builtins
    vero_builtin_open = builtins.open

    def apre_male(file, mode="r", *a, **k):
        if str(file).endswith("registro.csv.nuovo") and "w" in mode:
            raise PermissionError(13, "Permission denied")
        return vero_builtin_open(file, mode, *a, **k)
    R = persona.Registro(f)
    R.riga("P1")["dopo"] = "A-B"
    builtins.open = apre_male
    try:
        accanto = che_cosa(R.scrivi)
    finally:
        builtins.open = vero_builtin_open
    vero_wt = Path.write_text

    def pieno(self, *a, **k):
        if self.name == "confronto-registro.json.nuovo" and '"anche"' not in (a[0] if a else ""):   # il confronto nuovo
            raise OSError(28, "disco pieno")
        return vero_wt(self, *a, **k)
    R = persona.Registro(f)
    R.riga("P1")["dopo"] = "A-B"
    Path.write_text = pieno
    try:
        terzo = che_cosa(R.scrivi)
    finally:
        Path.write_text = vero_wt
    rimasto = R.rimasto
    esito("un file accanto che non si scrive ferma con la ragione; al terzo tempo il registro e' scritto, e rimasto e "
          "gli avvisi lo dicono",
          accanto.startswith("FuoriForma") and "non si scrive il file accanto (PermissionError)" in accanto
          and terzo == "scritto" and leggi(f)["P1"]["dopo"] == "A-B" and rimasto and "resta quello di passaggio" in rimasto
          and persona.Registro(f).di_chi("P1") == "programma"
          and not [x.name for x in Path(t).iterdir() if x.name.endswith(".nuovo")], (accanto, terzo, rimasto))
    # una rilettura rifiutata dentro il giro dei tentativi toglie il file accanto
    R = persona.Registro(f)
    R.riga("P1")["commento"] = "visto"
    letture = []

    def rifiuta_una(self, *a, **k):
        if self.name == "registro.csv":
            letture.append(1)
            if len(letture) >= 3:
                raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero_rb(self, *a, **k)

    def una_volta(sorgente, destinazione, *a, **k):
        if Path(destinazione).name == "registro.csv":
            raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero_replace(sorgente, destinazione, *a, **k)
    attese, persona.ATTESE_SOSTITUZIONE = persona.ATTESE_SOSTITUZIONE, (0, 0)
    Path.read_bytes, persona.os.replace = rifiuta_una, una_volta
    try:
        nel_giro = che_cosa(R.scrivi)
    finally:
        Path.read_bytes, persona.os.replace, persona.ATTESE_SOSTITUZIONE = vero_rb, vero_replace, attese
    esito("una rilettura rifiutata dentro il giro dei tentativi ferma con la ragione, e il file accanto si toglie",
          nel_giro.startswith("FuoriForma") and "non si rilegge prima di scrivere" in nel_giro
          and not [x.name for x in Path(t).iterdir() if x.name.endswith(".nuovo")], (nel_giro, letture))
    # il confronto che non si legge, una voce di passaggio fuori forma, la sostituzione del confronto rifiutata da un
    # errore che non e' un rifiuto, il registro scritto e non riletto
    persona.file_confronto(f).write_bytes(b'{"righe": {"P1": "citt\xe0"}}')
    illeggibile = fermo(f)
    confronto_di(f, {"P1": dict(c("AB", "A-B"), anche={"prima": "AB"})})
    anche_storta = fermo(f)
    confronto_di(f, {"P1": c("AB", "A-B")})
    R = persona.Registro(f)
    R.riga("P1")["dopo"] = "A:B"

    def senza_spazio(sorgente, destinazione, *a, **k):
        if Path(destinazione).name == "confronto-registro.json":
            raise OSError(28, "disco pieno")
        return vero_replace(sorgente, destinazione, *a, **k)
    persona.os.replace = senza_spazio
    try:
        primo_tempo = che_cosa(R.scrivi)
    finally:
        persona.os.replace = vero_replace
    R = persona.Registro(f)
    R.riga("P1")["dopo"] = "A:B"
    sostituito = []

    def dopo_la_sostituzione(self, *a, **k):
        if self.name == "registro.csv" and sostituito:
            raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero_rb(self, *a, **k)

    def segna(sorgente, destinazione, *a, **k):
        fatto = vero_replace(sorgente, destinazione, *a, **k)
        if Path(destinazione).name == "registro.csv":
            sostituito.append(1)
        return fatto
    Path.read_bytes, persona.os.replace = dopo_la_sostituzione, segna
    try:
        non_riletto = che_cosa(R.scrivi)
    finally:
        Path.read_bytes, persona.os.replace = vero_rb, vero_replace
    esito("il confronto che non si legge, una voce di passaggio fuori forma, il confronto che non si sostituisce per un "
          "errore del sistema e il registro scritto e non riletto fermano, ognuno con la sua ragione",
          "che non si legge (UnicodeDecodeError)" in illeggibile
          and "non e' nella forma che i programmi scrivono" in anche_storta
          and primo_tempo.startswith("FuoriForma") and "non si lascia sostituire (OSError)" in primo_tempo
          and leggi(f)["P1"]["dopo"] == "A:B" and non_riletto.startswith("FuoriForma") and "non si rilegge" in non_riletto,
          (illeggibile, anche_storta, primo_tempo, non_riletto))

with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    f.mkdir()
    cartella = fermo(f)
    f.rmdir()
    f.write_text(TESTATA + A + "P1;aperto;testo" + ";" * (len(CAMPI) - 3) + A + "P1 ;aperto;testo" + ";" * (len(CAMPI) - 3)
                 + A, encoding="utf-8-sig", newline="")
    doppione = fermo(f)
    f.write_text(TESTATA + A + "P1 ;aperto;testo" + ";" * (len(CAMPI) - 3) + A, encoding="utf-8-sig", newline="")
    spazio = fermo(f)
    scrivi(f, [riga("P1", prima="AB", dopo="A/B")])
    R = persona.Registro(f)
    vero_replace = persona.os.replace

    def senza_confronto(sorgente, destinazione, *a, **k):
        if Path(destinazione).name == "confronto-registro.json":
            raise PermissionError(13, "il file e' aperto da un altro programma")
        return vero_replace(sorgente, destinazione, *a, **k)
    attese, persona.ATTESE_SOSTITUZIONE = persona.ATTESE_SOSTITUZIONE, (0,)
    persona.os.replace = senza_confronto
    try:
        primo = che_cosa(lambda: R.sostituisci([riga("P1", prima="AB", dopo="A-B")], {"P1": False}))
    finally:
        persona.os.replace, persona.ATTESE_SOSTITUZIONE = vero_replace, attese
    esito("un registro che non si legge per un errore del sistema e un identificativo con uno spazio fermano con la loro "
          "ragione; al primo giro un confronto che non si scrive lascia il primo giro, e l'avviso lo dice",
          cartella.startswith("non si legge (") and "con uno spazio prima o dopo" in spazio
          and "due righe con l'identificativo P1" in doppione and primo == "scritto"
          and R.rimasto and "si resta al primo giro" in R.rimasto and "passaggio" not in R.rimasto
          and persona.Registro(f).primo_giro is True, (cartella, spazio, primo, R.rimasto))

# il verso del foglio di calcolo, e solo quello: la correzione della persona nel verso opposto non e' una riscrittura,
# e una riga con un campo riscritto dice il solo campo riscritto
opposti = [persona.trasformato(a, b) for a, b in (("0.5", "0.50"), ("7", "007"), ("1", "1.0"), ("1.000", "1,000"),
                                                   ("- Results", "# Results"), ("@author", "# author"))]
del_foglio = [persona.trasformato(a, b) for a, b in (("0.50", "0.5"), ("007", "7"), ("1.0", "1"), ("1e3", "1000"),
                                                      ("=A1", "#NAME?"), ("=B2", "#N/A"), ("0.50", "0,5"))]
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    scrivi(f, [riga("Q2", prima="0.5", dopo="0.5O", esito="correggi", chi="Ada")])
    confronto_di(f, {"Q2": c("0.50", "0.5l")})
    R = persona.Registro(f)
    avviso = next((x for x in R.avvisi if "riga Q2" in x), "")
esito("il riconoscimento delle riscritture del foglio vale nel solo suo verso, e l'avviso di una riga in parte riscritta "
      "nomina il solo campo riscritto",
      opposti == [None] * 6 and all(del_foglio) and R.di_chi("Q2") == "sospetta" and "«prima» era «0.50»" in avviso
      and "«dopo»" not in avviso, (opposti, del_foglio, avviso))

# Annullare una chiusura: l'esito, il nome e la data si tolgono, il commento dice chi annulla, perche' e che cosa la
# riga portava, e il resto del file resta com'era; una riga che non c'e' o non e' chiusa si rifiuta, senza scrivere
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    sua = riga("P1", prima="AB", dopo="A÷B", esito="correggi", chi="Ada", quando="2026-11-20",
               commento='la scrivo io; con "virgolette"')
    dei_giudici = riga("P2", esito="ok", chi="giudici 3/3", quando="2026-11-21",
                       commento="il .md coincide con la lettura dei 3 giudici")
    aperta = riga("P3", prima="c1osed", dopo="closed")
    scrivi(f, [sua, dei_giudici, aperta])
    confronto_di(f, {"P1": c("AB", "A÷B", True), "P3": c("c1osed", "closed")})
    R = persona.Registro(f)
    era = R.annulla("P1", "Bea Rossi", "l'ho chiusa per sbaglio", "2026-11-27")
    R = persona.Registro(f)
    R.annulla("P2", "Bea Rossi", "i giudici hanno letto male", "2026-11-27")
    L = leggi(f)
    p1, p2 = L["P1"], L["P2"]
    esito("annullata la chiusura di una persona, la riga perde l'esito, il nome e la data, e il commento dice chi "
          "annulla, quando, perche' e che cosa la riga portava, commento compreso; il prima e il dopo restano, e la "
          "correzione resta sua",
          (p1["esito"], p1["chi"], p1["quando"]) == ("", "", "")
          and p1["commento"].startswith("annullato da Bea Rossi il 2026-11-27: l'ho chiusa per sbaglio (")
          and "«correggi» di Ada, 2026-11-20" in p1["commento"]
          and 'il commento era «la scrivo io; con "virgolette"»' in p1["commento"]
          and (p1["prima"], p1["dopo"]) == ("AB", "A÷B") and era["esito"] == "correggi"
          and persona.Registro(f).di_chi("P1") == "persona" and persona.Registro(f).tieni_dopo("P1", "A-B") == (True, True),
          (p1, era))
    esito("annullata la chiusura dei giudici, la riga ha la stessa forma, e le altre righe restano com'erano",
          (p2["esito"], p2["chi"], p2["quando"]) == ("", "", "")
          and p2["commento"].startswith("annullato da Bea Rossi il 2026-11-27: i giudici hanno letto male (era «ok» di "
                                        "giudici 3/3, 2026-11-21")
          and L["P3"] == {k: aperta[k] for k in CAMPI}, (p2, L["P3"]))
    esito("la traccia di un annullamento si riconosce intera, anche dopo un altro commento; le stesse parole dette da una persona non lo sono",
          persona.annullata(p1["commento"]) and persona.annullata("un commento nuovo · " + p2["commento"])
          and not persona.annullata("la pagina dice «annullato da», il testo «annulato da»") and not persona.annullata(None), (p1, p2))
    com_era = (f.read_bytes(), persona.file_confronto(f).read_bytes())
    rifiuti = {}
    for nome, rid, chi, perche in (("una riga che non c'e'", "P9", "Bea", "x"),
                                   ("una riga aperta", "P3", "Bea", "x"),
                                   ("una chiusura gia' annullata", "P1", "Bea", "x"),
                                   ("senza il nome di chi annulla", "P2", "  ", "x"),
                                   ("senza il perche'", "P2", "Bea", " ")):
        try:
            persona.Registro(f).annulla(rid, chi, perche, "2026-11-27")
            rifiuti[nome] = "annullata"
        except persona.NonSiAnnulla as e:
            rifiuti[nome] = str(e)
    esito("non si annulla una riga che non c'e', una aperta o gia' annullata, ne' senza il nome o il perche': il "
          "rifiuto lo dice, e niente si scrive",
          "non porta la riga P9" in rifiuti["una riga che non c'e'"] and "la riga P3 non e' chiusa" in rifiuti["una riga aperta"]
          and "la riga P1 non e' chiusa" in rifiuti["una chiusura gia' annullata"]
          and "manca il nome" in rifiuti["senza il nome di chi annulla"] and "manca il perche'" in rifiuti["senza il perche'"]
          and (f.read_bytes(), persona.file_confronto(f).read_bytes()) == com_era, rifiuti)
    # la persona decide di nuovo sulla riga annullata: il commento nuovo va davanti, e quello dell'annullamento resta;
    # una scrittura che lo perde si ferma
    R = persona.Registro(f)
    annullato = R.riga("P2")["commento"]
    R.riga("P2").update(esito="ok", chi="Ada", quando="2026-11-28")
    R.riga("P2")["commento"] = "il mio perche'"
    perso = che_cosa(R.scrivi)
    R = persona.Registro(f)
    r2 = R.riga("P2")
    r2.update(esito="ok", chi="Ada", quando="2026-11-28", commento=persona.commento_nuovo(r2, "il mio perche'"))
    R.scrivi()
    esito("una decisione nuova su una riga annullata tiene il commento dell'annullamento dopo il suo, con « · »; una "
          "scrittura che lo perde si ferma con Perdita",
          perso.startswith("Perdita") and "annullamento" in perso
          and leggi(f)["P2"]["commento"] == "il mio perche' · " + annullato
          and persona.commento_nuovo(riga("X"), "nuovo") == "nuovo"
          and persona.commento_nuovo(riga("X", esito="ok", commento="vecchio"), "nuovo") == "nuovo", (perso, leggi(f)["P2"]))
    # un annullamento riporta fra virgolette il commento di prima, che puo' finire con una descrizione: le virgolette e la tonda che lo
    # chiudono non sono parole della persona, e quelle sue restano
    detta = persona.commento_descritto("Ada", "2026-01-01", "manca un segno («,»)")
    una = f"annullato da Bea il 2026-01-02: ripensata (era «ok» di Ada, 2026-01-02; il commento era «la prova · {detta}»)"
    due = f"annullato da Bea il 2026-01-03: ripensata (era «ok» di Ada, 2026-01-03; il commento era «la prova di dopo · {una}»)"
    esito("una descrizione si legge con le sole parole della persona anche dentro la storia di uno o piu' annullamenti",
          [persona.descrizioni_del_commento(x) for x in (detta, una, due)] == [[detta]] * 3, [persona.descrizioni_del_commento(x) for x in (una, due)])
    scrivi(f, [dei_giudici, aperta])
    f.write_bytes(f.read_bytes().replace(b"P3;;testo;1;1;;il testo;;;c1osed;closed;;;;;", b"P3;;testo"))
    corto = f.read_bytes()
    corta = che_cosa(lambda: persona.Registro(f).annulla("P2", "Bea", "x", "2026-11-27"))
    esito("un registro con una riga corta non si scrive nemmeno per annullare", corta.startswith("FuoriForma")
          and "meno campi" in corta and f.read_bytes() == corto, corta)

# tre programmi scrivono insieme lo stesso registro, ognuno la riga sua: chi si sente dire che e' cambiato rilegge, e nessuna decisione data per scritta si perde
UNO_ = r"""
import sys, time; sys.path.insert(0, sys.argv[1]); import persona
from pathlib import Path
f, sua, ultima, storti = Path(sys.argv[2]), sys.argv[3], "", []
(f.parent / f"pronto-{sua}").write_text("")
while len(list(f.parent.glob("pronto-*"))) < 3: time.sleep(.002)
for g in range(15):
    while True:
        try:
            R = persona.Registro(f); r = R.riga(sua)
            storti += [f"persa al giro {g}"] * ((r["commento"] or "") != ultima)
            r.update(dopo=f"testo {sua} {g}", commento=f"giro {g}"); R.scrivi({sua}); ultima = f"giro {g}"; break
        except persona.FuoriForma as e:
            if persona.Registro.CAMBIATO not in str(e): storti.append(str(e)); break
print(storti)
"""
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "registro.csv"
    scrivi(f, [riga(f"P{k}", prima="a", dopo="a") for k in range(3)] + [riga(f"x{k}", prima="una frase lunga quanto basta " * 4) for k in range(200)])
    confronto_di(f, {f"P{k}": c("a", "a") for k in range(3)})
    P_ = [subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", "-c", UNO_, str(QUI), str(f), f"P{k}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for k in range(3)]
    insieme_ = [p.communicate(timeout=100)[0].decode("utf-8", "replace").strip() for p in P_]
    R, letto_ = persona.Registro(f), leggi(f)
    alla_fine = {k: (letto_[k]["dopo"], letto_[k]["commento"], R.di_chi(k)) for k in ("P0", "P1", "P2")}
    esito("tre programmi che scrivono insieme lo stesso registro aspettano il loro turno: nessuna decisione data per scritta si perde, nessuno si ferma per un file che non c'e' piu', e il confronto dice di chi e' ognuna",
          insieme_ == ["[]"] * 3 and alla_fine == {k: (f"testo {k} 14", "giro 14", "persona") for k in alla_fine} and len(letto_) == 203 and not list(Path(t).glob("*.nuovo")), (insieme_, alla_fine))
    # il file di passaggio di un programma interrotto si toglie; quello di uno che sta scrivendo no, e il turno che non arriva e' un errore
    di_prima, (persona.IL_TURNO, persona.INTERROTTO) = (persona.IL_TURNO, persona.INTERROTTO), (0.6, 0.1)
    altrui = f.with_name(f.name + ".nuovo")
    altrui.write_text("a meta'", encoding="utf-8")
    preso = persona.accanto(f)
    vuoto = preso == altrui and altrui.read_bytes() == b""
    persona.INTERROTTO = 5
    try:
        persona.accanto(f)
        senza_turno = "preso lo stesso"
    except OSError as e:
        senza_turno = type(e).__name__
    R.riga("P0")["commento"] = "altro"
    fermato = che_cosa(R.scrivi)
    persona.IL_TURNO, persona.INTERROTTO = di_prima
    esito("il file di passaggio di un programma interrotto si toglie, e quello di uno che sta scrivendo resta suo: chi aspetta troppo si ferma, e lo dice", vuoto and senza_turno == "FileExistsError" and altrui.exists()
          and fermato.startswith("FuoriForma") and "niente scritto" in fermato and leggi(f)["P0"]["commento"] == "giro 14", (vuoto, senza_turno, fermato))

# un altro programma scrive il registro, e il suo confronto, in mezzo alle scritture di questo: il confronto buono e' il suo, e dice che la riga l'ha cambiata un programma. Con quello di chi e' arrivato
# prima la riga risulterebbe di una persona. Al primo giro l'altro un confronto non lo scrive: lo scrive questo
with tempfile.TemporaryDirectory() as t:
    f, vere, in_mezzo = Path(t) / "registro.csv", (persona.Registro._scrivi_file, persona.accanto), {}

    def l_altro(quale="P1", **campi):
        persona.Registro._scrivi_file, persona.accanto = vere
        R2 = persona.Registro(f)
        R2.riga(quale).update(campi or {"dopo": "dei giudici"})
        R2.scrivi()

    def dopo_il_registro(self, campi, righe):
        vere[0](self, campi, righe)
        l_altro()

    def prima_del_turno(g, *a, **k):
        l_altro()
        return vere[1](g, *a, **k)
    for quando in ("mentre aspetta il turno del confronto", "dopo il suo registro", "al primo giro"):
        scrivi(f, [riga(f"P{k}", prima="a", dopo="a") for k in range(2)])
        confronto_di(f, {f"P{k}": c("a", "a") for k in range(2)})
        if quando == "al primo giro":
            persona.file_confronto(f).unlink()
        R = persona.Registro(f)
        if quando == "mentre aspetta il turno del confronto":
            persona.accanto = prima_del_turno
        elif quando == "dopo il suo registro":
            persona.Registro._scrivi_file = dopo_il_registro
        else:
            persona.Registro._scrivi_file = lambda self, campi, righe: (vere[0](self, campi, righe), l_altro(esito="ok", chi="Ada", quando="2026-12-25"))
        R.riga("P0").update(dopo="della verifica")
        fatto = che_cosa(lambda: R.scrivi() if quando != "al primo giro" else R.sostituisci([dict(x) for x in R.righe], {"P0": False, "P1": False}))
        persona.Registro._scrivi_file, persona.accanto = vere
        R = persona.Registro(f)
        in_mezzo[quando] = (persona.Registro.CAMBIATO in str(fatto), leggi(f)["P0"]["dopo"], persona.file_confronto(f).exists(), R.di_chi("P0"), R.di_chi("P1"))
    esito("un altro programma scrive in mezzo alle scritture di questo: chi aspettava il turno si ferma, chi ha gia' scritto il registro lascia il confronto dell'altro, e al primo giro, dove l'altro non ne scrive, scrive il suo",
          in_mezzo == {"mentre aspetta il turno del confronto": (True, "a", True, "programma", "programma"), "dopo il suo registro": (False, "della verifica", True, "programma", "programma"),
                       "al primo giro": (False, "della verifica", True, "programma", "programma")}, in_mezzo)
    # chi ha aspettato il turno, e chiede di riguardare, non riscrive cio' che un altro ha scritto intanto; un file accanto vecchio si toglie subito; e chi aspetta tocca i file che tiene
    g, tengo = Path(t) / "conti.json", Path(t) / "altro.json.nuovo"
    g.write_text("di prima", encoding="utf-8")
    tengo.write_text("", encoding="utf-8")
    os.utime(tengo, (1, 1))
    turno, detti = persona.accanto(g), {}

    def aspetta(chi, **k):
        try:
            detti[chi] = persona.accanto(g, **k).name
        except OSError as e:
            detti[chi] = type(e).__name__
    chi_aspetta = threading.Thread(target=aspetta, args=("riguarda",), kwargs={"riguarda": True, "tengo": [tengo]})
    chi_aspetta.start()
    time.sleep(0.3)
    turno.write_text("dell'altro", encoding="utf-8")
    persona.sostituisci_file(turno, g)
    chi_aspetta.join(30)
    libero = not turno.exists()
    persona.accanto(g)
    os.utime(turno, (1, 1))
    da = time.monotonic()
    aspetta("il file accanto e' vecchio")
    esito("chi ha aspettato il turno e trova il file riscritto si ferma, se lo chiede, e lascia libero il turno; un file accanto che nessuno tocca da un pezzo si toglie subito; e chi aspetta tocca quelli che tiene, perche' nessuno li tolga",
          detti == {"riguarda": "Riscritto", "il file accanto e' vecchio": "conti.json.nuovo"} and libero and time.monotonic() - da < 2 and g.read_text(encoding="utf-8") == "dell'altro" and time.time() - tengo.stat().st_mtime < 60, (detti, libero))
    # un file JSON letto mentre un altro lo riscrive: per un istante e' vuoto
    a_meta = Path(t) / "esito.json"
    a_meta.write_text("", encoding="utf-8")
    threading.Timer(0.2, lambda: a_meta.write_text('{"applicate": ["P1"]}', encoding="utf-8")).start()
    intero = persona.leggi_json(a_meta)
    a_meta.write_text("{", encoding="utf-8")
    attese_, persona.ATTESE_SOSTITUZIONE = persona.ATTESE_SOSTITUZIONE, (0.01,)
    try:
        rotto = str(persona.leggi_json(a_meta))
    except ValueError as e:
        rotto = type(e).__name__
    persona.ATTESE_SOSTITUZIONE = attese_
    esito("un file JSON che un altro programma sta riscrivendo si aspetta che sia intero; uno rotto davvero resta un errore", intero == {"applicate": ["P1"]} and "JSONDecodeError" in rotto, (intero, rotto))

print(f"PROVE DI PERSONA: {sum(ESITI)} su {len(ESITI)} passate")
sys.exit(0 if all(ESITI) else 1)

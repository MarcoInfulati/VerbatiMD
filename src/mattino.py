"""mattino.py - il file del mattino: per ogni documento lo stato della verifica e "dove guardare".

    mattino.py [<lavoro>] [--giudici cartella1,cartella2,...]

Scrive <lavoro>/mattino-<data>.md (Markdown puro, che si legge con qualunque lettore Markdown). I punti aperti uguali (stesso tipo e
stessa differenza) stanno in un gruppo: una decisione per gruppo.
"""
import collections
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from luoghi import LAVORO  # noqa: E402
import persona  # noqa: E402


def documenti(lavoro: Path):
    """(cartella, sezione, verifica.json) per le cose verificate, come le lavora la notte: un documento con testo.md e'
    il documento intero, e un verifica-<sezione>.json rimasto non e' una sezione."""
    for cart in sorted(p for p in lavoro.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        raw = cart / "_raw"
        if (cart / "testo.md").exists():
            if (raw / "verifica.json").exists():
                yield cart, None, raw / "verifica.json"
            continue
        sezioni = sezioni_della_notte(cart)
        if sezioni is None:
            continue  # un elenco che non si legge: la notte non lavora la cartella, e il file lo dice fra i file illeggibili
        if not sezioni:
            if (raw / "verifica.json").exists():
                yield cart, None, raw / "verifica.json"
            continue
        # un libro con sezioni si lavora solo per sezioni: un verifica.json del libro intero, o di una sezione che la
        # notte non lavora piu', non si mostra, perche' nessuna verifica lo richiude
        for n in sorted(sezioni):
            if (raw / f"verifica-{n}.json").exists():
                yield cart, n, raw / f"verifica-{n}.json"


def sezioni_della_notte(c: Path) -> set[str] | None:
    """Le sezioni che la notte lavora in un libro: quelle di capitoli.json che hanno il loro .md, e quelle in coda;
    None se un elenco non si legge (lo dice la sezione «Cartelle che la notte non lavora»)."""
    sezioni = set()
    for f in ("capitoli.json", "capitoli-coda.json"):
        if not (c / "_raw" / f).exists():
            continue
        try:
            elenco = json.loads((c / "_raw" / f).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if not isinstance(elenco, dict) or (f == "capitoli.json" and not all(
                isinstance(v, dict) and "pagine" in v for v in elenco.values())):
            return None
        sezioni |= {n for n in elenco if f == "capitoli-coda.json" or (c / f"{n}.md").exists()}
    return sezioni



def leggi_registro(f: Path) -> dict[str, dict]:
    """Le righe del registro, per identificativo, lette dal suo modulo con la serie di controlli di ogni programma: un
    registro che non e' nella forma che i programmi riscrivono non si legge, e il documento va fra gli illeggibili,
    con la ragione."""
    try:
        R = persona.Registro(f)
    except persona.FuoriForma as e:
        raise RegistroFuoriForma(f"{f.name} {e}") from None
    return R.per_id()


class RegistroFuoriForma(ValueError):
    """Il registro di un documento non si legge: il messaggio dice il file e la ragione, per chi deve sistemarlo."""


def esito_valido(r: dict) -> bool:
    """Un esito del registro che verifica.py sa applicare: ok, originale, o correggi con il prima e il dopo. E' la
    regola di verifica.esito_valido: mattino.py non importa verifica.py, che vuole pypdfium2, e prova_mattino.py
    confronta le due regole; un punto con un altro esito resta aperto, come per la verifica."""
    e = (r.get("esito") or "").strip().lower()
    return e in ("ok", "originale") or (e == "correggi" and bool(r.get("prima")) and bool(r.get("dopo")))


def codice(testo: str) -> str:
    """Il testo come codice in linea: i delimitatori sono un apice inverso in piu' della serie piu' lunga che il
    testo porta, cosi' che nessun apice inverso del testo lo chiuda."""
    if not testo:
        return "—"  # due apici vuoti si leggerebbero come due apici, non come un testo che manca
    serie = max((len(x) for x in re.findall(r"`+", testo)), default=0)
    if not serie:
        return f"`{testo}`"
    d = "`" * (serie + 1)
    return f"{d} {testo} {d}"


def taglia(testo: str, n: int) -> str:
    """Il testo su una riga, al piu' n caratteri, con «…» se e' stato tagliato."""
    testo = " ".join(testo.split())
    return testo if len(testo) <= n else testo[:n - 1] + "…"


def misure_giudici(cartelle: list[Path]) -> list[str]:
    """Le prove con errori inseriti di ogni giro dei giudici: quante, e su quante i tre hanno sbagliato
    insieme. Una cartella che manca, o con esito.json assente o rotto, lo dice nella sua riga: una sezione
    vuota non direbbe a chi ha sbagliato il percorso perche', e un file rotto non deve togliere il mattino."""
    out = []
    tot = sbagliate = 0
    for c in cartelle:
        f = c / "_segreto" / "esito.json"
        if not c.is_dir():
            out.append(f"- `{c}`: la cartella non c'e'")
            continue
        if not f.exists():
            out.append(f"- `{c.name}`: non c'e' `_segreto/esito.json`")
            continue
        try:
            righe = json.loads(f.read_text(encoding="utf-8"))
            prove = [r for r in righe if not r["vero"]]
            ko = [r for r in prove if r.get("unanime") and r["unanime"] != r["verita"]]
        except Exception as e:  # noqa: BLE001 - un giro rotto non toglie il file del mattino
            out.append(f"- `{c.name}`: `_segreto/esito.json` illeggibile ({type(e).__name__})")
            continue
        tot += len(prove)
        sbagliate += len(ko)
        out.append(f"- `{c.name}`: {len(prove)} prove, unanimi sbagliate {len(ko)}")
    if tot:
        lim = (1 - 0.05 ** (1 / tot)) if sbagliate == 0 else None
        out.append(f"- In tutto: {tot} prove, unanimi sbagliate {sbagliate}"
                   + (f" (limite superiore al 95%: {lim * 100:.1f}%)" if lim is not None else " — DA GUARDARE"))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser(description="Il file del mattino: com'e' messo ogni documento.")
    ap.add_argument("lavoro", nargs="?", type=Path, default=LAVORO)
    ap.add_argument("--giudici", default="", help="cartelle dei giri dei giudici, separate da virgole")
    a = ap.parse_args()
    lavoro, giudici = a.lavoro, a.giudici
    oggi = datetime.date.today().isoformat()
    out = [f"# Il mattino — {oggi}", "",
           "Per ogni documento: com'è messo e dove serve il tuo sguardo. I punti chiusi dai giudici "
           "(3 su 3) sono nel registro con «giudici 3/3» e si possono annullare, come ogni chiusura, con "
           "`revisione.py annulla <pdf> --id <punto> --chi \"Nome\" --perche \"...\"` (con `--nome` per la sezione "
           "di un libro): toglie `esito`, `chi` e `quando` (la data dei giudici, che altrimenti resterebbe come data "
           "della tua decisione) e scrive nella colonna `commento` chi annulla e perché, e i giudici non la "
           "richiudono. Il registro non si apre a mano per annullare.", ""]
    dove = []
    illeggibili = []   # documenti il cui stato non si legge: i loro punti non compaiono, e il file lo deve dire
    file_illeggibili = []   # elenchi di sezioni che non si leggono: le loro sezioni non sono contate, e il file lo dice
    tab = ["| Documento | Punti aperti | Chiusi dai giudici | Simboli da confermare | Campione rivisto |",
           "|---|---|---|---|---|"]
    for cart, nome, f in documenti(lavoro):
        # un documento con lo stato rotto non deve togliere il file del mattino agli altri documenti; la riga della
        # tabella e la sezione del documento si scrivono a lavoro finito, cosi' un errore a meta' lascia una riga
        # sola, «stato illeggibile», e nessuna sezione a meta'
        try:
            sezione = []
            suff = f"-{nome}" if nome else ""
            dati = json.loads(f.read_text(encoding="utf-8"))
            reg = leggi_registro(cart / "_raw" / f"registro{suff}.csv")
            st = json.loads((cart / "_raw" / f"stato-verifica{suff}.json").read_text(encoding="utf-8")) \
                if (cart / "_raw" / f"stato-verifica{suff}.json").exists() else {}
            aperti = [p for p in dati["punti"] if not esito_valido(reg.get(p["id"], {}))]
            # i punti di oggi chiusi dai giudici, come i punti aperti: le righe di punti che non ci sono piu'
            # restano nel registro come storia, e non si annullano
            # una chiusura dei giudici che la persona ha annullato (esito cancellato) non e' piu' una chiusura
            giudici_chiusi = sum(1 for p in dati["punti"] if reg.get(p["id"], {}).get("chi") == "giudici 3/3"
                                 and esito_valido(reg.get(p["id"], {})))
            etich = cart.name + (f" / {nome}" if nome else "")
            cmp = st.get("campione", {})
            # lo stato come la notte lo vuole (la sua forma_dello_stato): un conteggio scritto come testo o con i decimali
            # e' uno stato rotto, e il documento va fra gli illeggibili invece di mostrare un numero falso
            if not isinstance(st, dict) or not isinstance(st.get("riga", ""), str) or not isinstance(cmp, dict) or not all(
                    isinstance(cmp.get(k, 0), int) and not isinstance(cmp.get(k, 0), bool) and cmp.get(k, 0) >= 0
                    for k in ("rivisti", "errori", "estratti", "corretti", "giudici_rivisti", "giudici_errori",
                              "giudici_estratti", "giudici_corretti")) \
                    or cmp.get("errori", 0) + cmp.get("corretti", 0) > cmp.get("rivisti", 0) \
                    or cmp.get("giudici_errori", 0) + cmp.get("giudici_corretti", 0) > cmp.get("giudici_rivisti", 0):
                raise ValueError("stato della verifica fuori forma")
            # le chiusure dei giudici del campione, quando ci sono, si contano a parte
            riga = (f"| {etich} | {len(aperti)} | {giudici_chiusi} | {st.get('simboli_da_confermare', '—')} | "
                       f"{cmp.get('rivisti', 0)} di {cmp.get('estratti', 0)}"
                       + (f" · giudici {cmp.get('giudici_rivisti', 0)} di {cmp['giudici_estratti']}"
                          if cmp.get("giudici_estratti") else "") + " |")
            # un errore trovato nel campione e non corretto da una regola generale tiene il documento non verificato
            # anche senza punti aperti: e' dove guardare, perche' una regola nuova deve correggerlo
            errati = [*(cmp.get("errori_id") or []), *(cmp.get("giudici_errori_id") or [])]
            # (la verifica conta gli errori corretti a parte: quelli che restano sono tutti aperti)
            da_correggere = cmp.get("errori", 0) + cmp.get("giudici_errori", 0)
            campione_errato = []
            if da_correggere > 0:
                campione_errato = [f"- **campione** — {da_correggere} errori trovati dalla persona e non ancora corretti "
                                   f"nel .md: il documento non si dichiara verificato finché la correzione non entra. "
                                   f"Le voci sono in `{cart.name}/_raw/campione{suff}.csv`"
                                   + (": " + ", ".join(f"`{x}`" for x in errati) if errati else "") + "."]
            if not aperti:
                tab.append(riga)
                if campione_errato:
                    dove += [f"### {etich}", "",
                             f"Rapporto completo: [verifica{suff}.md](<{cart.name}/_raw/verifica{suff}.md>)", "",
                             *campione_errato, ""]
                continue
            gruppi = collections.defaultdict(list)
            for p in aperti:
                # stessa differenza vuol dire la stessa nota: due punti che differiscono nelle cifre sono due differenze
                gruppi[(p["tipo"], p["nota"])].append(p)
            sezione += [f"### {etich}", "",
                     f"Rapporto completo: [verifica{suff}.md](<{cart.name}/_raw/verifica{suff}.md>) · "
                     f"registro: `{cart.name}/_raw/registro{suff}.csv`", ""]
            for (tipo, nota), ps in sorted(gruppi.items(), key=lambda kv: -len(kv[1])):
                # la nota porta le due letture: fuori dal codice una barra rovescia, un «_» o un «*» non si vedrebbero
                testa = f"**{tipo}** — {len(ps)} punt{'i' if len(ps) > 1 else 'o'}: {codice(ps[0]['nota'])}"
                sezione.append(f"- {testa}")
                for p in ps[:12]:
                    # i collegamenti fra parentesi angolari reggono uno spazio o una parentesi nel nome della cartella;
                    # nel codice fra apici inversi una barra rovescia si vedrebbe, e un taglio si segna con «…»
                    rit = f" [ritaglio](<{cart.name}/_raw/{p['ritaglio']}>)" if p.get("ritaglio") else ""
                    md = taglia(p.get("md") or "", 90)
                    # un apice inverso nel testo chiuderebbe il codice: allora i delimitatori sono due
                    md = codice(md)
                    prop = p.get("proposta") or {}
                    pr = f" → proposta: {codice(taglia(prop['dopo'], 60))}" if prop.get("dopo") else ""
                    sezione.append(f"  - `{p['id']}` p. {p['pagina']}: {md}{pr}{rit}")
                if len(ps) > 12:
                    sezione.append(f"  - … e altri {len(ps) - 12} uguali (nel rapporto)")
            sezione += campione_errato
            sezione.append("")
            tab.append(riga)
            dove += sezione
        except Exception as e:  # noqa: BLE001
            # di un registro fuori forma la riga dice il file e la ragione, per chi deve sistemarlo; di ogni altro
            # errore il solo nome (una barra verticale o un a capo nel testo spezzerebbero la riga della tabella)
            perche = (" ".join(f"ValueError: {e}".replace("|", "/").split()) if isinstance(e, RegistroFuoriForma)
                      else type(e).__name__)
            tab.append(f"| {cart.name}{' / ' + nome if nome else ''} | stato illeggibile ({perche}) | | | |")
            illeggibili.append(cart.name + (f" / {nome}" if nome else ""))
    # un documento mai verificato (nessun verifica.json) ha la sua riga: senza, il file direbbe che tutto e' chiuso
    # e cosi' una sezione di un libro, messa in coda o gia' convertita, senza il suo verifica-<sezione>.json
    mai = []
    for c in sorted(p for p in lavoro.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        # le sezioni come le vede la notte: un documento con testo.md si lavora intero, e capitoli e coda non contano;
        # altrimenti quelle di capitoli.json che hanno il loro .md, e quelle in coda. Un elenco che non e' un oggetto
        # JSON per la notte e' un errore, e qui si dice illeggibile
        sezioni = set()
        illeggibile = False
        for f in ("capitoli.json", "capitoli-coda.json") if not (c / "testo.md").exists() else ():
            if not (c / "_raw" / f).exists():
                continue
            try:
                elenco = json.loads((c / "_raw" / f).read_text(encoding="utf-8"))
                if not isinstance(elenco, dict) or (f == "capitoli.json" and not all(
                        isinstance(v, dict) and "pagine" in v for v in elenco.values())):
                    raise ValueError("non e' un elenco di sezioni con le loro pagine")
            except (OSError, ValueError) as e:
                file_illeggibili.append(f"`{c.name}/_raw/{f}` ({type(e).__name__}: {codice(str(e))})")
                illeggibile = True
                continue
            sezioni |= {n for n in elenco if f == "capitoli-coda.json" or (c / f"{n}.md").exists()}
        if illeggibile:
            continue  # la cartella la nomina la parte dei file che non si leggono: non e' «mai verificata»
        if sezioni:
            mai += [f"{c.name} / {n}" for n in sorted(sezioni) if not (c / "_raw" / f"verifica-{n}.json").exists()]
        elif not (c / "_raw" / "verifica.json").exists():
            # un documento senza sezioni si verifica intero, in verifica.json: un verifica-<sezione>.json rimasto non conta
            mai.append(c.name)
    tab += [f"| {c} | mai verificato | — | — | — |" for c in mai]
    out += ["## Stato", ""] + tab + [""]
    if file_illeggibili:
        out += ["## Cartelle che la notte non lavora", "",
                "La notte non lavora queste cartelle finche' l'elenco non si legge, e qui non sono contate:", ""]
        out += [f"- {x}" for x in file_illeggibili] + [""]
    if dove:
        # le risposte le registrano i programmi, e l'annullamento di una chiusura un loro comando: a mano, nel
        # registro, vanno solo i casi che nessuno registra
        out += ["## Dove guardare", "",
                "Le risposte si danno con i programmi che le registrano, come dice il paragrafo «Come si lavora» del "
                "rapporto di ogni documento: `controllo.py prepara` mostra i punti con i ritagli e `controllo.py leggi` "
                "registra le risposte `ok`; le correzioni composte dalle letture dei giudici, e il testo giusto quando "
                "la loro proposta è sbagliata, si danno con `revisione.py`. Nel registro, con un editor di testo e non "
                "con un foglio di calcolo, vanno a mano solo `originale`, se l'errore è nel PDF stesso, una correzione "
                "diversa dalla proposta di un punto che `revisione.py` non mostra, con il tuo nome nella colonna `chi`. "
                "Una chiusura si annulla con `revisione.py annulla`, come dice la testa di questo file.",
                ""] + dove
    else:
        out += ["## Dove guardare", "", "Niente: tutti i punti dei documenti verificati sono chiusi"
                + (f"; {len(mai)} documenti non sono ancora verificati" if mai else "")
                + (f"; {len(illeggibili)} documenti non si leggono, e i loro punti non sono qui" if illeggibili else "")
                + ".", ""]
    note = lavoro / "_controllo" / "note-della-persona.md"
    if note.is_file():
        quante = sum(1 for r in note.read_text(encoding="utf-8").splitlines() if r.startswith("- `"))
        out += ["## Le note della persona", "",
                f"Nel controllo la persona ha lasciato {quante} note: [note-della-persona.md](<_controllo/{note.name}>). "
                "Non sono correzioni: dicono ciò che la pagina ha mostrato male, e le legge chi corregge il programma.",
                ""]
    if giudici:
        out += ["## Le misure dei giudici", ""] + misure_giudici([Path(x.strip()) for x in giudici.split(",") if x.strip()]) + [""]
    f = lavoro / f"mattino-{oggi}.md"
    f.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"scritto {f}")


if __name__ == "__main__":
    main()

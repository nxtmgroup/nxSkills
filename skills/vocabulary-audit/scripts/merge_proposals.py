#!/usr/bin/env python3
"""Sprawdza raporty zbiorów słownictwa i scala tabele propozycji do jednego TSV.

Dzięki temu koordynator nie czyta całych raportów (setki lub tysiące wierszy),
tylko dostaje zwalidowany plik TSV, wyciąg sekcji „Kolizje” oraz listę miejsc,
w których dwa zbiory proponują sprzeczne zmiany.

Użycie:
  python3 merge_proposals.py --check raport-1.md raport-2.md
  python3 merge_proposals.py raport-*.md --out zmiany-zebrane.tsv --collisions-out kolizje-zebrane.md
"""
from __future__ import annotations

import argparse
import collections
import pathlib
import re
import sys

HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
COLLISION_TITLE_RE = re.compile(r"\b(kolizj\w*|collisions?)\b", re.I)
PROPOSAL_TITLE_RE = re.compile(r"\b(propozycj\w*|proposed\s+changes?|zmian\w*\s+tekst\w*)\b", re.I)
LOCATION_RE = re.compile(r"^([A-Z][A-Z0-9_-]{0,11}):([^\s:][^:]*)(?::(\d+))?$")


def split_md_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    # Rozdzielamy po nieescape'owanym `|`
    parts = re.split(r"(?<!\\)\|", s)
    return [p.replace("\\|", "|").strip() for p in parts]


def is_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)


def clean_cell(text: str) -> str:
    s = text.strip()
    if len(s) >= 2 and s.startswith("`") and s.endswith("`") and "`" not in s[1:-1]:
        return s[1:-1].strip()
    return s


def parse_report(path: pathlib.Path, prefix_map: dict[str, str]) -> tuple[list[str], list[dict[str, str]], list[str]]:
    """Zwraca (wiersze_kolizji, rekordy_propozycji, błędy_walidacji)."""
    errors: list[str] = []
    collision_lines: list[str] = []
    proposals: list[dict[str, str]] = []

    text = path.read_text(encoding="utf-8")
    section = ""
    has_collisions = False
    has_proposals = False
    saw_table_header = False

    cluster_id = path.stem

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        m = HEADING_RE.match(raw_line)
        if m:
            title = m.group(1)
            if COLLISION_TITLE_RE.search(title):
                section = "collisions"
                has_collisions = True
            elif PROPOSAL_TITLE_RE.search(title):
                section = "proposals"
                has_proposals = True
                saw_table_header = False
            else:
                section = "other"
            continue

        if section == "collisions":
            collision_lines.append(raw_line)
        elif section == "proposals":
            s = raw_line.strip()
            if not s.startswith("|"):
                continue
            cells = split_md_row(s)
            if is_separator_row(cells):
                continue
            if not saw_table_header:
                saw_table_header = True
                if len(cells) < 4:
                    errors.append(
                        f"{path.name}:{lineno}: nagłówek tabeli propozycji ma {len(cells)} kolumn (wymagane min. 4: lokalizacja | obecnie | proponowane | powód)"
                    )
                continue

            if len(cells) < 4:
                errors.append(f"{path.name}:{lineno}: wiersz tabeli ma za mało kolumn ({len(cells)} < 4)")
                continue

            raw_loc = clean_cell(cells[0])
            current = clean_cell(cells[1])
            proposed = clean_cell(cells[2])
            reason = clean_cell(cells[3])
            certainty = clean_cell(cells[4]) if len(cells) >= 5 else ""

            loc_match = LOCATION_RE.match(raw_loc)
            if not loc_match:
                errors.append(
                    f"{path.name}:{lineno}: niepoprawna lokalizacja '{raw_loc}' (oczekiwano PREFIKS:ścieżka:wiersz lub PREFIKS:ścieżka, jeden wpis na wiersz)"
                )
                continue

            pref, rel_file, line_str = loc_match.group(1), loc_match.group(2), loc_match.group(3) or ""
            pref = prefix_map.get(pref, pref)
            norm_loc = f"{pref}:{rel_file}:{line_str}" if line_str else f"{pref}:{rel_file}"

            if not current and not proposed:
                errors.append(f"{path.name}:{lineno}: puste pola 'obecnie' i 'proponowane'")
                continue

            proposals.append(
                {
                    "cluster": cluster_id,
                    "prefix": pref,
                    "location": norm_loc,
                    "file_key": f"{pref}:{rel_file}",
                    "line": line_str,
                    "current": current,
                    "proposed": proposed,
                    "reason": reason,
                    "certainty": certainty,
                }
            )

    if not has_collisions:
        errors.append(f"{path.name}: brak sekcji '## Kolizje' (lub '## Collisions')")
    if not has_proposals:
        errors.append(f"{path.name}: brak sekcji '## Propozycje zmian' (lub '## Proposed Changes')")

    return collision_lines, proposals, errors


def detect_conflicts(proposals: list[dict[str, str]]) -> list[str]:
    conflicts: list[str] = []

    # 1. To samo miejsce (plik:wiersz) dotknięte przez więcej niż jeden zbiór.
    by_loc: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for p in proposals:
        if p["line"]:
            by_loc[p["location"]].append(p)

    for loc, items in sorted(by_loc.items()):
        clusters = {i["cluster"] for i in items}
        if len(clusters) > 1:
            variants = "; ".join(f"[{i['cluster']}] '{i['current']}' -> '{i['proposed']}'" for i in items)
            conflicts.append(f"MIEJSCE {loc}: {variants}")

    # 2. Ta sama fraza wejściowa zmieniana na różne sposoby w różnych zbiorach.
    by_phrase: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for p in proposals:
        norm_cur = p["current"].strip().lower()
        if len(norm_cur) >= 3:
            by_phrase[norm_cur].append(p)

    for phrase, items in sorted(by_phrase.items()):
        clusters = {i["cluster"] for i in items}
        targets = {i["proposed"].strip().lower() for i in items if i["proposed"].strip()}
        if len(clusters) > 1 and len(targets) > 1:
            variants = "; ".join(
                sorted({f"[{i['cluster']}] -> '{i['proposed']}' ({i['location']})" for i in items})
            )
            conflicts.append(f"FRAZA '{items[0]['current']}': {variants}")

    # 3. Łańcuch zamian: zbiór A proponuje X -> Y, a zbiór B proponuje Y -> Z.
    proposed_by: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for p in proposals:
        norm_prop = p["proposed"].strip().lower()
        if len(norm_prop) >= 3:
            proposed_by[norm_prop].append(p)

    for phrase, from_items in sorted(by_phrase.items()):
        if phrase in proposed_by:
            into_items = proposed_by[phrase]
            if {i["cluster"] for i in from_items} != {i["cluster"] for i in into_items}:
                src = into_items[0]
                dst = from_items[0]
                if src["cluster"] != dst["cluster"]:
                    conflicts.append(
                        f"ŁAŃCUCH: [{src['cluster']}] zmienia '{src['current']}' -> '{src['proposed']}', "
                        f"a [{dst['cluster']}] zmienia '{dst['current']}' -> '{dst['proposed']}'"
                    )

    return conflicts


def main() -> int:
    parser = argparse.ArgumentParser(description="Walidacja i scalanie raportów słownictwa.")
    parser.add_argument("reports", nargs="+", help="Pliki raportów Markdown (np. zbior-*.md).")
    parser.add_argument("--check", action="store_true", help="Tylko sprawdź poprawność formatu raportów.")
    parser.add_argument("--out", help="Ścieżka wyjściowego pliku TSV (np. zmiany-zebrane.tsv).")
    parser.add_argument("--collisions-out", help="Opcjonalny plik .md z wyciągiem samych sekcji 'Kolizje'.")
    parser.add_argument(
        "--map-prefix",
        action="append",
        default=[],
        help="Normalizacja prefiksu STARY=NOWY (powtarzalne, np. --map-prefix fe=UI).",
    )
    args = parser.parse_args()

    prefix_map: dict[str, str] = {}
    for item in args.map_prefix:
        if "=" in item:
            k, v = item.split("=", 1)
            prefix_map[k.strip()] = v.strip()

    all_errors: list[str] = []
    all_proposals: list[dict[str, str]] = []
    collision_blocks: list[str] = []
    per_cluster: collections.Counter[str] = collections.Counter()
    per_prefix: collections.Counter[str] = collections.Counter()

    for rep in args.reports:
        p = pathlib.Path(rep)
        if not p.is_file():
            all_errors.append(f"Brak pliku raportu: {rep}")
            continue
        col_lines, props, errs = parse_report(p, prefix_map)
        all_errors.extend(errs)
        all_proposals.extend(props)
        per_cluster[p.stem] = len(props)
        for item in props:
            per_prefix[item["prefix"]] += 1
        body = "\n".join(col_lines).strip()
        if body:
            collision_blocks.append(f"## {p.stem}\n\n{body}")

    if all_errors:
        for e in all_errors:
            sys.stderr.write(f"BŁĄD: {e}\n")
        if args.check:
            return 1
        sys.stderr.write(f"Ostrzeżenie: wykryto {len(all_errors)} błędów formatu (poprawne wiersze zostaną scalone).\n")

    if args.check:
        print(f"OK: sprawdzono {len(args.reports)} raport(ów), {len(all_proposals)} poprawnych propozycji.")
        return 0

    if args.out:
        out_path = pathlib.Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8") as fh:
            fh.write("zbior\tprefiks\tlokalizacja\tobecnie\tproponowane\tpowod\tpewnosc\n")
            for row in all_proposals:
                cols = [
                    row["cluster"],
                    row["prefix"],
                    row["location"],
                    row["current"].replace("\t", " "),
                    row["proposed"].replace("\t", " "),
                    row["reason"].replace("\t", " "),
                    row["certainty"].replace("\t", " "),
                ]
                fh.write("\t".join(cols) + "\n")
        print(f"Zapisano TSV: {out_path} ({len(all_proposals)} wierszy)")

    if args.collisions_out:
        col_path = pathlib.Path(args.collisions_out)
        col_path.parent.mkdir(parents=True, exist_ok=True)
        col_path.write_text("# Wyciąg kolizji ze zbiorów\n\n" + "\n\n".join(collision_blocks) + "\n", encoding="utf-8")
        print(f"Zapisano wyciąg kolizji: {col_path}")

    print("Propozycje wg zbiorów:", ", ".join(f"{k}: {v}" for k, v in per_cluster.items()) or "brak")
    print("Propozycje wg obszarów:", ", ".join(f"{k}: {v}" for k, v in per_prefix.items()) or "brak")

    conflicts = detect_conflicts(all_proposals)
    if conflicts:
        print(f"\nWykryte sprzeczności między zbiorami ({len(conflicts)}):")
        for c in conflicts:
            print(f"  - {c}")
    else:
        print("\nBrak sprzeczności między zbiorami.")

    return 1 if (all_errors and not args.out) else 0


if __name__ == "__main__":
    sys.exit(main())

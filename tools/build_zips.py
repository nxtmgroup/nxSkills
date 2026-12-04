#!/usr/bin/env python3
"""Buduje paczki .zip do wgrania w Claude i ChatGPT.

Dla każdego katalogu w skills/ powstaje dist/<nazwa>.zip, w którym katalog skilla
jest w korzeniu archiwum (tego wymagają oba narzędzia).

Użycie:  python tools/build_zips.py
"""
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
DIST = ROOT / "dist"


def check(skill: pathlib.Path) -> list[str]:
    errors = []
    md = skill / "SKILL.md"
    if not md.is_file():
        return [f"{skill.name}: brak pliku SKILL.md"]
    text = md.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return [f"{skill.name}: SKILL.md nie zaczyna się nagłówkiem ---"]
    head = m.group(1)
    name = re.search(r"^name:\s*(.+)$", head, re.M)
    desc = re.search(r"^description:\s*(.+)$", head, re.M)
    if not name or name.group(1).strip() != skill.name:
        errors.append(f"{skill.name}: pole name musi być równe nazwie katalogu")
    if not desc:
        errors.append(f"{skill.name}: brak pola description")
    elif len(desc.group(1).strip()) > 200:
        errors.append(f"{skill.name}: description ma {len(desc.group(1).strip())} znaków, limit to 200")
    return errors


def main() -> int:
    DIST.mkdir(exist_ok=True)
    errors, built = [], []
    for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        errors += check(skill)
        target = DIST / f"{skill.name}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(skill.rglob("*")):
                if f.is_file() and f.name != "README.md":
                    z.write(f, f.relative_to(SKILLS).as_posix())
        built.append(target.name)
    for e in errors:
        print("BŁĄD:", e)
    print("Zbudowano:", ", ".join(built) if built else "nic")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Wyciąga widoczne dla człowieka napisy z kodu, plików tłumaczeń i dokumentów.

Buduje jeden wspólny indeks JSONL (bez komentarzy, docstringów, testów i plików
sekretów), pozwala go szybko przeszukiwać wyrażeniami regularnymi oraz wyciąga
kandydatów słownictwa (krótkie etykiety przycisków, stanów i komunikatów).

Użycie:
  python3 extract_strings.py index --root . --source UI=src --source DOCS=docs --out corpus.jsonl
  python3 extract_strings.py query --index corpus.jsonl --pattern "\\banul\\w*" --ignore-case
  python3 extract_strings.py candidates --index corpus.jsonl
"""
from __future__ import annotations

import argparse
import ast
import collections
import fnmatch
import json
import pathlib
import re
import subprocess
import sys
from typing import Iterable, Iterator

# Katalogi i pliki pomijane bezwarunkowo ze względów bezpieczeństwa lub higieny.
SECURITY_DIRS = {
    ".git", ".hg", ".svn", ".ssh", ".aws", ".gnupg",
    "node_modules", ".venv", "venv", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".next", ".nuxt", "dist", "build", "out", "coverage",
    "target", "vendor", ".worktrees", ".tmp", ".idea", ".vscode",
}

SECURITY_FILE_PATTERNS = (
    ".env", ".env.*", "*.env", "*.pem", "*.key", "*.p12", "*.pfx", "*.crt",
    "id_rsa*", "id_ed25519*", "*secret*", "*credential*", "*.sqlite*", "*.db",
)

DEFAULT_TEST_DIRS = {
    "test", "tests", "__tests__", "mocks", "__mocks__",
    "fixtures", "generated", "migrations", "alembic",
}

DEFAULT_TEST_PATTERNS = (
    "*.test.*", "*.spec.*", "test_*", "*_test.py", "*_test.go",
    "*.gen.*", "*.min.*", "*.d.ts", "*.map", "*.lock",
    "routeTree.gen.*", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "Cargo.lock", "poetry.lock", "openapi.json", "swagger.json",
    "tsconfig*.json", "package.json", "composer.json", "manifest.json",
)

DOC_EXTS = {".md", ".mdx", ".txt", ".rst", ".adoc"}
I18N_JSON_EXTS = {".json"}
I18N_PO_EXTS = {".po", ".pot"}
I18N_YAML_EXTS = {".yaml", ".yml"}
C_STYLE_CODE_EXTS = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".vue", ".svelte", ".go", ".rs", ".java", ".kt",
    ".cs", ".swift", ".php",
}
HASH_CODE_EXTS = {".rb"}

SKIP_YAML_NAMES = {
    "compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml",
    ".gitlab-ci.yml", "pnpm-workspace.yaml",
}

URL_OR_PATH_RE = re.compile(r"^(https?://|mailto:|tel:|/|\\|\./|\.\./|[a-zA-Z0-9_-]+/[a-zA-Z0-9_./-]+$)")
MIME_RE = re.compile(r"^[a-z0-9.+-]+/[a-z0-9.+-]+$")
SQL_RE = re.compile(
    r"^\s*(SELECT|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|CREATE\s+TABLE|ALTER\s+TABLE|DROP\s+TABLE)\b",
    re.I,
)
TAILWIND_TOKEN_RE = re.compile(r"^-?[a-z0-9]+(?:[-:/.\[\]()%][a-zA-Z0-9_.\[\]()%-]*)+$")
CSS_PAIR_RE = re.compile(r"^[a-z][a-z0-9-]*(?:\s+[a-z][a-z0-9-]*)+$")
HTTP_HEADER_RE = re.compile(r"^[A-Z][A-Za-z0-9]*(?:-[A-Z][A-Za-z0-9]*)+$")
CAMEL_OR_CONST_RE = re.compile(r"^(?:[A-Z0-9_]+|[a-z]+[A-Z][A-Za-z0-9]*|[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]*)+)$")
NON_TEXT_ATTR_RE = re.compile(
    r"(?:\b(?:className|class|htmlFor|data-testid|testId|id|key|ref|role|type|variant|tone|size|icon|rel|target|method|encType)\s*=\s*\{?\s*|\bfrom\s+|\bimport\s*\(\s*)$"
)
JSON_SCHEMA_PRIMITIVES = {
    "string", "object", "array", "integer", "number", "boolean", "null", "uuid", "date-time", "date", "uri", "email",
}
WORD_RE = re.compile(r"[^\W\d_]{2,}", re.U)


def is_security_excluded(rel_parts: tuple[str, ...], name: str) -> bool:
    if any(part in SECURITY_DIRS for part in rel_parts[:-1]):
        return True
    lower = name.lower()
    return any(fnmatch.fnmatch(lower, pat) for pat in SECURITY_FILE_PATTERNS)


def is_test_or_generated(rel_parts: tuple[str, ...], name: str) -> bool:
    if any(part.lower() in DEFAULT_TEST_DIRS for part in rel_parts[:-1]):
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in DEFAULT_TEST_PATTERNS)


def matches_include(rel_posix: str, includes: list[str]) -> bool:
    if not includes:
        return True
    for pat in includes:
        norm = pat.strip("/")
        if any(ch in norm for ch in "*?["):
            if fnmatch.fnmatch(rel_posix, norm) or fnmatch.fnmatch(rel_posix, f"*{norm}*"):
                return True
        elif norm in rel_posix:
            return True
    return False


def looks_like_utility_classes(text: str) -> bool:
    tokens = text.split()
    if len(tokens) < 2:
        return False
    tech = sum(1 for t in tokens if TAILWIND_TOKEN_RE.match(t))
    return tech >= max(2, int(len(tokens) * 0.7))


def is_human_text(text: str, *, from_code: bool, raw: bool = False) -> bool:
    s = text.strip()
    if not s or len(s) < 2:
        return False
    if raw:
        return True
    words = WORD_RE.findall(s)
    if not words:
        return False
    if URL_OR_PATH_RE.match(s) or MIME_RE.match(s) or SQL_RE.match(s):
        return False
    if not from_code:
        return True
    if HTTP_HEADER_RE.match(s):
        return False
    if looks_like_utility_classes(s):
        return False
    if "-" in s and CSS_PAIR_RE.match(s):
        return False
    # Pojedynczy token w kodzie: dopuszczamy etykiety wielką literą ("Zapisz", "Cancel")
    # albo słowa ze znakami diakrytycznymi/niełacińskimi, odrzucamy identyfikatory techniczne.
    if " " not in s and "\t" not in s:
        if any(ch in s for ch in ("_", "/", "\\", "=", "@", "$", "#")):
            return False
        if CAMEL_OR_CONST_RE.match(s):
            return False
        has_non_ascii = any(ord(ch) > 127 and ch.isalpha() for ch in s)
        starts_capitalized = s[0].isupper() and any(ch.islower() for ch in s[1:])
        if not (has_non_ascii or starts_capitalized):
            return False
    return True


def _docstring_nodes(tree: ast.AST) -> set[int]:
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0], ast.Expr):
                val = node.body[0].value
                if isinstance(val, ast.Constant) and isinstance(val.value, str):
                    ids.add(id(val))
    return ids


def extract_python(content: str, *, raw: bool) -> Iterator[tuple[int, str, str, str]]:
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return
    doc_ids = _docstring_nodes(tree)
    joined_children: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            for part in node.values:
                if isinstance(part, ast.Constant):
                    joined_children.add(id(part))

    results: list[tuple[int, str, str, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            pieces: list[str] = []
            for part in node.values:
                if isinstance(part, ast.Constant) and isinstance(part.value, str):
                    pieces.append(part.value)
                elif isinstance(part, ast.FormattedValue):
                    try:
                        expr = ast.unparse(part.value)
                    except Exception:
                        expr = "..."
                    pieces.append("{" + expr + "}")
            combined = " ".join("".join(pieces).split())
            if is_human_text(combined, from_code=True, raw=raw):
                results.append((getattr(node, "lineno", 1), "py_fstr", "", combined))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) in doc_ids or id(node) in joined_children:
                continue
            cleaned = " ".join(node.value.split())
            if is_human_text(cleaned, from_code=True, raw=raw):
                results.append((getattr(node, "lineno", 1), "py_str", "", cleaned))
    results.sort(key=lambda r: r[0])
    yield from results


def strip_c_comments_and_extract(
    content: str, *, allow_jsx_text: bool, hash_comments: bool, raw: bool
) -> Iterator[tuple[int, str, str, str]]:
    """Wyciąga literały napisów oraz tekst między znacznikami >...< bez komentarzy."""
    n = len(content)
    i = 0
    line = 1
    clean_chars: list[str] = []

    while i < n:
        ch = content[i]
        nxt = content[i + 1] if i + 1 < n else ""

        if not hash_comments and ch == "/" and nxt == "/":
            while i < n and content[i] != "\n":
                i += 1
            continue
        if hash_comments and ch == "#":
            while i < n and content[i] != "\n":
                i += 1
            continue
        if not hash_comments and ch == "/" and nxt == "*":
            i += 2
            while i < n and not (content[i] == "*" and (i + 1 < n and content[i + 1] == "/")):
                if content[i] == "\n":
                    clean_chars.append("\n")
                    line += 1
                i += 1
            i += 2
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            start_line = line
            tail_ctx = "".join(clean_chars[-60:])
            skip_attr = bool(not raw and NON_TEXT_ATTR_RE.search(tail_ctx))
            buf: list[str] = []
            clean_chars.append(quote)
            i += 1
            while i < n:
                c = content[i]
                if c == "\\" and i + 1 < n:
                    esc = content[i + 1]
                    if esc == "\n":
                        line += 1
                        clean_chars.append("\n")
                    else:
                        buf.append(" " if esc in ("n", "t", "r") else esc)
                    i += 2
                    continue
                if c == "\n":
                    line += 1
                    clean_chars.append("\n")
                    if quote != "`":
                        break
                    buf.append(" ")
                    i += 1
                    continue
                if c == quote:
                    clean_chars.append(quote)
                    i += 1
                    break
                buf.append(c)
                i += 1
            if not skip_attr:
                lit = " ".join("".join(buf).split())
                if is_human_text(lit, from_code=True, raw=raw):
                    yield (start_line, "code_str", "", lit)
            continue

        if ch == "\n":
            line += 1
        clean_chars.append(ch)
        i += 1

    if allow_jsx_text:
        cleaned = "".join(clean_chars)
        # Proste wyłuskanie tekstu widocznego między `>` a `<` w JSX/HTML/Vue/Svelte.
        for m in re.finditer(r">([^<>]+)<", cleaned):
            raw_chunk = m.group(1)
            # Pomijamy czyste wyrażenia kodu `{items.map(...)}` bez słów poza klamrami.
            outside_braces = re.sub(r"\{[^{}]*\}", " ", raw_chunk)
            if not WORD_RE.search(outside_braces):
                continue
            # Odrzucamy fragmenty z operatorami typowymi dla kodu TS/JS poza JSX (np. typy generyczne).
            if any(tok in outside_braces for tok in ("=>", "===", "!==", "&&", "||", ";")):
                continue
            txt = " ".join(raw_chunk.split())
            if is_human_text(txt, from_code=True, raw=raw):
                lineno = cleaned.count("\n", 0, m.start()) + 1
                yield (lineno, "jsx_text", "", txt)


def extract_json_i18n(content: str, *, raw: bool) -> Iterator[tuple[int, str, str, str]]:
    try:
        data = json.loads(content)
    except Exception:
        return
    if not isinstance(data, dict):
        return

    lines = content.splitlines()

    def find_line(leaf_key: str, val_preview: str, start_from: int) -> int:
        needle_k = f'"{leaf_key}"'
        for idx in range(start_from, len(lines)):
            if needle_k in lines[idx]:
                return idx + 1
        for idx, l in enumerate(lines):
            if val_preview and val_preview[:20] in l:
                return idx + 1
        return 1

    cursor = 0

    def walk(obj: object, prefix: str) -> Iterator[tuple[int, str, str, str]]:
        nonlocal cursor
        if isinstance(obj, dict):
            for k, v in obj.items():
                if str(k).startswith("$"):
                    continue
                full = f"{prefix}.{k}" if prefix else str(k)
                yield from walk(v, full)
        elif isinstance(obj, str):
            cleaned = " ".join(obj.split())
            leaf = prefix.split(".")[-1]
            if not raw and leaf in {"type", "format", "$schema", "$ref"} and cleaned in JSON_SCHEMA_PRIMITIVES:
                return
            if is_human_text(cleaned, from_code=False, raw=raw):
                ln = find_line(leaf, cleaned, cursor)
                cursor = max(cursor, ln - 1)
                yield (ln, "i18n_json", prefix, cleaned)

    yield from walk(data, "")


def extract_po(content: str, *, raw: bool) -> Iterator[tuple[int, str, str, str]]:
    lines = content.splitlines()
    msgid = ""
    msgstr_parts: list[str] = []
    entry_line = 1
    mode = ""

    def flush() -> Iterator[tuple[int, str, str, str]]:
        val = " ".join("".join(msgstr_parts).split()) or " ".join(msgid.split())
        if msgid and is_human_text(val, from_code=False, raw=raw):
            yield (entry_line, "i18n_po", msgid[:80], val)

    for idx, line in enumerate(lines, start=1):
        s = line.strip()
        if not s or s.startswith("#"):
            if not s and msgid:
                yield from flush()
                msgid, msgstr_parts, mode = "", [], ""
            continue
        if s.startswith("msgid "):
            if msgid:
                yield from flush()
            msgid = s[6:].strip().strip('"')
            msgstr_parts = []
            entry_line = idx
            mode = "id"
        elif s.startswith("msgstr"):
            q = s.find('"')
            msgstr_parts = [s[q:].strip('"')] if q != -1 else []
            mode = "str"
        elif s.startswith('"') and s.endswith('"'):
            chunk = s[1:-1]
            if mode == "id":
                msgid += chunk
            elif mode == "str":
                msgstr_parts.append(chunk)
    if msgid:
        yield from flush()


def extract_yaml_i18n(content: str, *, raw: bool) -> Iterator[tuple[int, str, str, str]]:
    stack: list[tuple[int, str]] = []
    kv_re = re.compile(r"^(\s*)([A-Za-z0-9_.-]+)\s*:\s*(.*)$")
    for idx, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = kv_re.match(line)
        if not m:
            continue
        indent = len(m.group(1))
        key = m.group(2)
        rest = m.group(3).strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if not rest or rest in ("|", ">", "|-", ">-"):
            stack.append((indent, key))
            continue
        if (rest.startswith('"') and rest.endswith('"')) or (rest.startswith("'") and rest.endswith("'")):
            val = rest[1:-1]
        else:
            val = re.sub(r"\s+#.*$", "", rest)
        if val.lower() in ("true", "false", "null", "~") or re.fullmatch(r"[-+]?\d+(\.\d+)?", val):
            continue
        full_key = ".".join([k for _, k in stack] + [key])
        cleaned = " ".join(val.split())
        if is_human_text(cleaned, from_code=False, raw=raw):
            yield (idx, "i18n_yaml", full_key, cleaned)


def extract_doc(content: str, *, include_code_blocks: bool, raw: bool) -> Iterator[tuple[int, str, str, str]]:
    in_fence = False
    in_comment = False
    for idx, line in enumerate(content.splitlines(), start=1):
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence and not include_code_blocks:
            continue
        if "<!--" in s:
            if "-->" not in s:
                in_comment = True
                continue
            s = re.sub(r"<!--.*?-->", "", s).strip()
        if in_comment:
            if "-->" in s:
                in_comment = False
            continue
        if not s or re.fullmatch(r"[\s|:-]+", s):
            continue
        cleaned = " ".join(s.split())
        if is_human_text(cleaned, from_code=False, raw=raw):
            yield (idx, "doc", "", cleaned)


def extract_file(path: pathlib.Path, *, include_code_blocks: bool, raw: bool) -> list[tuple[int, str, str, str]]:
    ext = path.suffix.lower()
    name = path.name
    try:
        content = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []

    if ext == ".py":
        return list(extract_python(content, raw=raw))
    if ext in DOC_EXTS:
        return list(extract_doc(content, include_code_blocks=include_code_blocks, raw=raw))
    if ext in I18N_JSON_EXTS:
        return list(extract_json_i18n(content, raw=raw))
    if ext in I18N_PO_EXTS:
        return list(extract_po(content, raw=raw))
    if ext in I18N_YAML_EXTS:
        if name in SKIP_YAML_NAMES or ".github" in path.parts:
            return []
        return list(extract_yaml_i18n(content, raw=raw))
    if ext in C_STYLE_CODE_EXTS:
        allow_jsx = ext in {".tsx", ".jsx", ".vue", ".svelte"}
        rows = list(
            strip_c_comments_and_extract(
                content, allow_jsx_text=allow_jsx, hash_comments=False, raw=raw
            )
        )
        rows.sort(key=lambda r: r[0])
        return rows
    if ext in HASH_CODE_EXTS:
        return list(
            strip_c_comments_and_extract(
                content, allow_jsx_text=False, hash_comments=True, raw=raw
            )
        )
    return []


def find_git_root(path: pathlib.Path) -> pathlib.Path | None:
    cur = path if path.is_dir() else path.parent
    for candidate in (cur, *cur.parents):
        if (candidate / ".git").exists():
            return candidate
    return None


def git_changed_lines(repo_root: pathlib.Path, base_ref: str) -> dict[pathlib.Path, set[int]]:
    cmd = ["git", "-C", str(repo_root), "diff", "--unified=0", base_ref]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        sys.stderr.write(f"Ostrzeżenie: git diff {base_ref} w {repo_root} zwrócił kod {res.returncode}\n")
        return {}
    changed: dict[pathlib.Path, set[int]] = {}
    current_file: pathlib.Path | None = None
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
    for line in res.stdout.splitlines():
        if line.startswith("+++ b/"):
            current_file = (repo_root / line[6:]).resolve()
            changed.setdefault(current_file, set())
        elif line.startswith("+++ /dev/null"):
            current_file = None
        elif current_file is not None and line.startswith("@@"):
            m = hunk_re.match(line)
            if m:
                start = int(m.group(1))
                count = int(m.group(2)) if m.group(2) is not None else 1
                if count > 0:
                    changed[current_file].update(range(start, start + count))
    return changed


def detect_language_hint(texts: Iterable[str]) -> str:
    sample = " ".join(list(texts)[:400])
    if not sample:
        return "nieznany"
    counts = {
        "pl": len(re.findall(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]", sample)),
        "de": len(re.findall(r"[äöüßÄÖÜ]", sample)),
        "fr": len(re.findall(r"[éèêëàâùûçœÉÈÊÀÇ]", sample)),
        "es": len(re.findall(r"[ñáéíóú¿¡ÑÁÉÍÓÚ]", sample)),
        "cs": len(re.findall(r"[ěščřžýáíéúůďťňĚŠČŘŽ]", sample)),
        "uk": len(re.findall(r"[іїєґІЇЄҐ]", sample)),
    }
    best_lang, best_score = max(counts.items(), key=lambda kv: kv[1])
    if best_score >= 5:
        return best_lang
    if re.search(r"[\u3040-\u30ff]", sample):
        return "ja"
    if re.search(r"[\uac00-\ud7af]", sample):
        return "ko"
    if re.search(r"[\u4e00-\u9fff]", sample):
        return "zh"
    return "en (lub inny bez znaków diakrytycznych)"


def cmd_index(args: argparse.Namespace) -> int:
    root = pathlib.Path(args.root).resolve()
    if not root.exists():
        sys.stderr.write(f"Błąd: katalog {root} nie istnieje.\n")
        return 1

    raw_sources = args.source or ["SRC=."]
    parsed_sources: list[tuple[str, pathlib.Path]] = []
    for item in raw_sources:
        if "=" not in item:
            sys.stderr.write(f"Błąd: --source wymaga formatu PREFIKS=ścieżka (podano: {item})\n")
            return 1
        prefix, rel = item.split("=", 1)
        target = (root / rel).resolve()
        if not target.exists():
            sys.stderr.write(f"Ostrzeżenie: pomijam nieistniejące źródło {prefix}={rel}\n")
            continue
        parsed_sources.append((prefix.strip(), target))

    # Najbardziej szczegółowe ścieżki najpierw, aby plik nie wpadł do dwóch prefiksów.
    parsed_sources.sort(key=lambda pair: len(str(pair[1])), reverse=True)

    diff_filter: dict[pathlib.Path, set[int]] | None = None
    if args.git_diff:
        diff_filter = {}
        seen_repos: set[pathlib.Path] = set()
        for _, src_path in parsed_sources:
            git_root = find_git_root(src_path)
            if git_root and git_root not in seen_repos:
                seen_repos.add(git_root)
                diff_filter.update(git_changed_lines(git_root, args.git_diff))

    seen_files: set[pathlib.Path] = set()
    records: list[dict[str, object]] = []
    by_prefix: collections.Counter[str] = collections.Counter()

    for prefix, src_path in parsed_sources:
        candidates: Iterable[pathlib.Path]
        if src_path.is_file():
            candidates = [src_path]
        else:
            candidates = sorted(p for p in src_path.rglob("*") if p.is_file())

        for file_path in candidates:
            resolved = file_path.resolve()
            if resolved in seen_files:
                continue
            try:
                rel_to_root = resolved.relative_to(root)
            except ValueError:
                rel_to_root = resolved
            rel_parts = rel_to_root.parts
            if is_security_excluded(rel_parts, resolved.name):
                continue
            if not args.include_tests and is_test_or_generated(rel_parts, resolved.name):
                continue
            rel_posix = rel_to_root.as_posix()
            if args.exclude and any(fnmatch.fnmatch(rel_posix, pat) for pat in args.exclude):
                continue
            if not matches_include(rel_posix, args.include or []):
                continue
            if diff_filter is not None and resolved not in diff_filter:
                continue

            seen_files.add(resolved)
            try:
                rel_to_src = resolved.relative_to(src_path).as_posix() if src_path.is_dir() else resolved.name
            except ValueError:
                rel_to_src = rel_posix

            allowed_lines = diff_filter.get(resolved) if diff_filter is not None else None
            for lineno, kind, key, text in extract_file(
                resolved, include_code_blocks=args.include_code_blocks, raw=args.raw
            ):
                if allowed_lines is not None and lineno not in allowed_lines:
                    continue
                rec = {
                    "prefix": prefix,
                    "file": rel_to_src,
                    "path": rel_posix,
                    "line": lineno,
                    "kind": kind,
                    "key": key,
                    "text": text,
                }
                records.append(rec)
                by_prefix[prefix] += 1

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    lang_hint = detect_language_hint(str(r["text"]) for r in records)
    summary = ", ".join(f"{k}: {v}" for k, v in by_prefix.items()) or "brak trafień"
    print(f"Zapisano indeks: {out_path} | wpisów: {len(records)} ({summary}) | wykryty język: {lang_hint}")
    return 0


def load_index(path: pathlib.Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def cmd_query(args: argparse.Namespace) -> int:
    rows = load_index(pathlib.Path(args.index))
    flags = re.U | (re.I if args.ignore_case else 0)
    regex = re.compile(args.pattern, flags)
    allowed_prefixes = {p.strip() for p in args.prefix.split(",") if p.strip()} if args.prefix else None

    hits: list[dict[str, object]] = []
    by_prefix: collections.Counter[str] = collections.Counter()
    for rec in rows:
        pref = str(rec["prefix"])
        if allowed_prefixes and pref not in allowed_prefixes:
            continue
        text = str(rec["text"])
        if regex.search(text):
            hits.append(rec)
            by_prefix[pref] += 1

    breakdown = ", ".join(f"{k}: {v}" for k, v in by_prefix.items()) or "0"
    print(f"Wzorzec: {args.pattern} | trafień: {len(hits)} ({breakdown})")

    if args.save_tsv:
        tsv_path = pathlib.Path(args.save_tsv)
        tsv_path.parent.mkdir(parents=True, exist_ok=True)
        with tsv_path.open("w", encoding="utf-8") as fh:
            fh.write("lokalizacja\tklucz\tnapis\n")
            for h in hits:
                loc = f"{h['prefix']}:{h['file']}:{h['line']}"
                fh.write(f"{loc}\t{h.get('key', '')}\t{h['text']}\n")
        print(f"Pełna lista zapisana w: {tsv_path}")

    limit = args.limit
    for h in hits[:limit]:
        loc = f"{h['prefix']}:{h['file']}:{h['line']}"
        key_info = f" [{h['key']}]" if h.get("key") else ""
        print(f"  {loc}{key_info} | {h['text']}")
    if len(hits) > limit:
        print(f"  ... pominięto {len(hits) - limit} kolejnych (użyj --save-tsv lub zwiększ --limit)")
    return 0


def cmd_candidates(args: argparse.Namespace) -> int:
    rows = load_index(pathlib.Path(args.index))
    allowed_prefixes = {p.strip() for p in args.prefix.split(",") if p.strip()} if args.prefix else None

    short_labels: collections.Counter[str] = collections.Counter()
    lead_words: collections.Counter[str] = collections.Counter()

    for rec in rows:
        pref = str(rec["prefix"])
        if allowed_prefixes and pref not in allowed_prefixes:
            continue
        if rec.get("kind") == "doc" and not allowed_prefixes:
            continue
        txt = str(rec["text"]).strip()
        words = WORD_RE.findall(txt)
        if 1 <= len(words) <= 3 and len(txt) <= 35:
            short_labels[txt] += 1
        if 1 <= len(words) <= 8:
            lead_words[words[0].lower()] += 1

    top = args.top
    print(f"=== Najczęstsze krótkie etykiety (1–3 słowa, top {top}) ===")
    for label, cnt in short_labels.most_common(top):
        print(f"  {cnt:4d}x  {label}")

    print(f"\n=== Najczęstsze słowa otwierające krótkie komunikaty/etykiety (top {top}) ===")
    for word, cnt in lead_words.most_common(top):
        print(f"  {cnt:4d}x  {word}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Indeksowanie i przeszukiwanie napisów widocznych dla użytkownika.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("index", help="Zbuduj wspólny indeks napisów JSONL.")
    p_idx.add_argument("--root", default=".", help="Katalog główny projektu.")
    p_idx.add_argument(
        "--source",
        action="append",
        help="Mapowanie PREFIKS=ścieżka_względna (można podać wiele razy, np. --source UI=src --source DOCS=docs).",
    )
    p_idx.add_argument("--include", action="append", help="Zawęź zakres do ścieżki lub wzorca glob (powtarzalne).")
    p_idx.add_argument("--exclude", action="append", help="Dodatkowy wzorzec glob do wykluczenia (powtarzalne).")
    p_idx.add_argument("--git-diff", help="Indeksuj tylko wiersze zmienione względem podanej rewizji git (np. main).")
    p_idx.add_argument("--include-tests", action="store_true", help="Nie pomijaj testów, mocków i plików generated.")
    p_idx.add_argument("--include-code-blocks", action="store_true", help="Nie pomijaj bloków kodu ``` w plikach .md.")
    p_idx.add_argument("--raw", action="store_true", help="Wyłącz filtr odrzucający techniczne literały w kodzie.")
    p_idx.add_argument("--out", required=True, help="Ścieżka wyjściowego pliku corpus.jsonl.")
    p_idx.set_defaults(func=cmd_index)

    p_q = sub.add_parser("query", help="Przeszukaj zbudowany indeks wyrażeniem regularnym.")
    p_q.add_argument("--index", required=True, help="Ścieżka pliku corpus.jsonl.")
    p_q.add_argument("--pattern", required=True, help="Wyrażenie regularne Pythona.")
    p_q.add_argument("--ignore-case", "-i", action="store_true", help="Ignoruj wielkość liter.")
    p_q.add_argument("--prefix", help="Filtruj po prefiksach rozdzielonych przecinkiem (np. UI,SRV).")
    p_q.add_argument("--save-tsv", help="Zapisz komplet trafień do pliku TSV.")
    p_q.add_argument("--limit", type=int, default=30, help="Maksymalna liczba przykładów na ekranie (domyślnie 30).")
    p_q.set_defaults(func=cmd_query)

    p_c = sub.add_parser("candidates", help="Wypisz najczęstsze krótkie etykiety i słowa otwierające.")
    p_c.add_argument("--index", required=True, help="Ścieżka pliku corpus.jsonl.")
    p_c.add_argument("--prefix", help="Ogranicz do wskazanych prefiksów (np. UI,I18N).")
    p_c.add_argument("--top", type=int, default=40, help="Liczba wypisywanych pozycji (domyślnie 40).")
    p_c.set_defaults(func=cmd_candidates)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check the adjacent tokens.css and authored frontend files. Python 3, no packages."""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN_FILE = ROOT / "tokens.css"
if ROOT.name == "scripts" and (ROOT.parent / "SKILL.md").is_file() and not TOKEN_FILE.exists():
    TOKEN_FILE = ROOT.parent / "assets" / "tokens.css"
APPROVED_SHA256 = "919e11c529a59c336d5cb39d574d690c14bd37dfedd0abe3862ed015d2f6812e"
EXTENSIONS = {".css", ".scss", ".less", ".html", ".htm", ".vue", ".svelte",
              ".js", ".ts", ".jsx", ".tsx", ".mjs", ".astro"}
SKIP = {".git", "node_modules", "dist", "build", ".next", ".venv", "vendor"}
SIZE = r"size-.*|zero"
TRACKS = r"grid-tracks|size-.*|zero"
RULES = {
    r"(?:scroll-)?(?:margin|padding)(?:-[a-z-]+)?|(?:row-|column-)?gap|border-spacing":
        r"space-.*|zero|grid-(?:margin|padding|gutter)",
    r"inset(?:-[a-z-]+)?|top|left|right|bottom": r"space-.*|zero|grid-(?:margin|padding)",
    r"border(?:-[a-z-]+)?-radius": r"radius-.*",
    r"font-size": r"font-(?!family$).+",
    r"font-weight": r"weight-.+",
    r"font-family": r"font-family",
    r"line-height": r"line-.+",
    r"letter-spacing": r"tracking-.+",
    r"(?:min-|max-)?(?:width|height|inline-size|block-size)|flex-basis|column-width": SIZE,
    r"grid-template-(?:rows|columns)|grid-auto-(?:rows|columns)": TRACKS,
}
VARIABLE = re.compile(r"var\(\s*(--[\w-]+)\s*\)")
DECLARATION = re.compile(
    r"""(?<![\w.-])['"]?([a-zA-Z_-][\w-]*)['"]?\s*:\s*|\.style\.(\w+)\s*=\s*""")
VALUE = re.compile(r"""'([^']*)'|"([^"]*)"|([^;{}"'<>]+)""")
ATTRIBUTE = re.compile(r"""(?i)\s(width|height|font-size)\s*=\s*["'{]?\s*([+-]?(?:\d|\.\d)[\w.%+-]*)""")
UTILITY = re.compile(
    r"""(?<![\w-])-?(?:[mp][trblxyse]?|gap(?:-[xy])?|space-[xy]|rounded(?:-[trbl]{1,2})?|"""
    r"""(?:min-|max-)?[wh]|size|text)-(?:\[[^\]]+\]|\d[\w./-]*|(?:xs|sm|base|lg|xl|full|screen)\b)""")
QUERY = re.compile(r"@(?:media|container)\b[^{;]*", re.I)


def validate_value(prop, value, tokens):
    if prop in tokens:
        return "reserved variable override"
    prop = re.sub(r"([a-z])([A-Z])", r"\1-\2", prop).lower()
    if prop == "font":
        return "use separate type properties"
    if prop == "flex":
        # Growth and shrink factors are unitless. Check the basis separately.
        value = re.sub(r"^(?:\s*(?:\d*\.)?\d+\s+){1,2}", "", value.strip())
        if re.fullmatch(r"(?:\d*\.)?\d+", value):
            return None
        prop = "flex-basis"
    family = next((group for pattern, group in RULES.items() if re.fullmatch(pattern, prop)), None)
    if not family:
        return None
    value = re.sub(r"\s*!\s*important\s*$", "", value, flags=re.I).strip()
    if value in {"inherit", "initial", "unset", "revert", "revert-layer"}:
        return None
    if prop == "font-family":
        value = re.sub(r",\s*(?:sans-serif|serif|monospace|system-ui)\s*$", "", value)
    if "radius" in prop:
        value = value.replace("/", " ")
    if prop.startswith("margin") or prop in {"left", "top", "right", "bottom", "inset"}:
        value = re.sub(r"\bauto\b", " ", value)
    if family in {SIZE, TRACKS}:
        value = re.sub(r"\b(?:auto|min-content|max-content|fit-content|none|stretch)\b", " ", value)
    if prop in {"line-height", "letter-spacing", "gap", "column-gap", "row-gap"} and value == "normal":
        return None
    for name in VARIABLE.findall(value):
        if name not in tokens or not re.fullmatch(family, name[2:]):
            return "unknown or wrong token " + name
    if VARIABLE.sub("", value).strip():
        return "expected a token, found " + value.strip()
    return None


def lint(path, tokens, widths):
    source = path.read_text(encoding="utf-8-sig")
    def report(offset, message):
        line = source.count("\n", 0, offset) + 1
        return f"{path}:{line}: {message}"

    source = re.sub(r"/\*.*?\*/|<!--.*?-->", lambda m: "\n" * m[0].count("\n"), source, flags=re.S)
    for query in QUERY.finditer(source):
        for length in re.findall(r"[\d.]+(?:px|rem|em|vw|vh|ch|pt|cm|mm|in)\b", query[0], re.I):
            if length not in widths:
                yield report(query.start(), "unmapped breakpoint " + length)
    source = QUERY.sub(lambda m: "\n" * m[0].count("\n"), source)
    for match in DECLARATION.finditer(source):
        prop = match[1] or match[2]
        literal = VALUE.match(source, match.end())
        if not literal:
            continue
        value = literal[1] or literal[2] or literal[3] or ""
        if literal[3]:
            value = re.split(r""",\s*['"]?[\w-]+['"]?\s*:|,\s*$""", value)[0]
            if path.suffix in {".ts", ".tsx"} and value.strip() in {"number", "string", "number | string", "string | number"}:
                continue
        error = validate_value(prop, value, tokens)
        if error:
            yield report(match.start(), f"{prop} — {error}")
    for match in ATTRIBUTE.finditer(source):
        yield report(match.start(), "literal dimension " + match[0].strip())
    for classes in re.finditer(r"""(?:class(?:Name)?\s*=\s*\{?["']|@apply\s+)([^"';<>]+)""", source):
        for utility in UTILITY.finditer(classes[1]):
            yield report(classes.start(1) + utility.start(), "use token CSS for " + utility[0])


def main():
    if not TOKEN_FILE.is_file() or not TOKEN_FILE.with_name("DESIGN.md").is_file():
        sys.exit("Missing DESIGN.md or tokens.css. Restore the reviewed design pair.")
    css = TOKEN_FILE.read_text(encoding="utf-8-sig")
    if hashlib.sha256(css.encode()).hexdigest() != APPROVED_SHA256:
        sys.exit("tokens.css differs from the reviewed profile. Check DESIGN.md and sources.")
    tokens = set(re.findall(r"(--[\w-]+)\s*:", css))
    widths = set(re.findall(r"--bp-[\w-]+:\s*([\d.]+px)", css))
    files = set()
    for item in map(Path, sys.argv[1:] or [ROOT]):
        if not item.exists() or (item.is_file() and item.suffix.lower() not in EXTENSIONS):
            sys.exit(f"Missing or unsupported input: {item}")
        for file in item.rglob("*") if item.is_dir() else [item]:
            if set(file.relative_to(item).parts) & SKIP:
                continue
            if file.is_file() and file.suffix.lower() in EXTENSIONS and file.resolve() != TOKEN_FILE:
                files.add(file)
    if not files:
        sys.exit("No UI files found. Pass authored frontend files or directories.")
    errors = [issue for file in sorted(files) for issue in lint(file, tokens, widths)]
    if errors:
        sys.exit("\n".join(errors))
    print(f"Passed static checks for {len(files)} files and {len(tokens)} tokens.")


if __name__ == "__main__":
    main()

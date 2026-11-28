#!/usr/bin/env python3
"""
_cli_output.py — Shared CLI output primitives for AIStudio operator commands.

The single source of the STD - AIStudio - CLI Output glyph vocabulary and the
processing-loop format. Imported as a sibling by the ops commands (download, entity/
glossary import, …) so download / enrich / ingest render identically:

    import _cli_output as cli   # when run via `python3 scripts/<cmd>.py`

Glyph vocabulary (foreground glyph on the default background; block only for hard fail):
    ok(...)           ✅              success, full / verified
    partial(...)      yellow ✓        succeeded but degraded — skip, fallback, name-search-
                                      not-LEI, Wikidata-partial (NOT a failure; no block)
    fail(...)         white ✗ / red   failure (block)
    fail_recover(...) yellow ✗        failure, recovery possible — see note (no block)
    info(...)         ·               passive info / auto-resolution bullet (was ℹ)

Structure:
    section("Resolve")              -> "--- Resolve"
    step("Resolving 20 row(s)")     -> "  ▶ Resolving 20 row(s)..."   (working; trailing …)
    done(ok, "Resolved 20/20")      -> "  ✅ Resolved 20/20"          (finished)

v1.1.0 (2026-06-13): partial glyph → yellow ✓, no block (was white-✓-on-yellow-block);
    info() bullet → `·` (was `ℹ`), unifying passive info + auto-resolution. Tracks CLI
    Output STD v2.4.0.

v1.2.0 (2026-06-14): added list_item()/numbered_list()/bullet_list() — aligned sub-item
    rosters per CLI Output STD §9 (right-aligned marker field, stable text column across
    digit-widths, ordered/unordered sibling lists share a column). Tracks STD v2.5.0.

v1.2.1 (2026-06-14): added the VERSION code constant (911c) — the operator tooling's new no-VERSION
    warn (deploy_ops v3.4.0) surfaced that this versionless module printed no [v] on deploy.

v1.3.0 (2026-11-02): added usable_width(), wrap_hanging() and info_wrapped() — a long line is cut between two words at the
    usable width (the terminal width less 10 columns) and the continuation lines hang under the start of the text
    (CLI Output STD §18, [M] 2026-11-02). URC_CLI_COLUMNS overrides the width, also when stdout is not a terminal.

v1.4.0 (2026-11-04): wrap_hanging() hangs a continuation line under the second word of the text when the line has no label (a
    list item: `· Object Recovery Code Holder (…`); a line with a label keeps its hang under the text after the label
    (CLI Output STD §18, [M] 2026-11-04). The bullet is not a word.

v1.5.0 (2026-11-04): wrap_line() and install_line_wrapping() — a long OUTCOME line (`  ✅ …`, `⚠`, `⛔`, `▶`, `ℹ`, …) is cut between two words
    and its continuation hangs under the FIRST word after the glyph; any other long line is cut the same way and hangs under its own
    indent; a table row, a `---` separator, a banner and a column-aligned line are not wrapped (CLI Output STD §18.7, §18.8, [M] 2026-11-04).
    install_line_wrapping() makes the whole of a command's stdout follow the rule, when stdout is a terminal.

v1.7.0 (2026-11-04): row() — a row of aligned columns (a version manifest, a size and a path) is cut between two words and hangs under the second word of its text, like a list item (STD §18.3a); before, such rows were printed raw and the terminal broke them in the middle of a word with no indent ([M]: "not cutting in the middle of a word and then indenting the second and next lines below, the word after the first").
v1.6.1 (2026-11-04): `ℹ` (retired in STD §1) is no longer in the set of glyphs that start a wrapped outcome line.
v1.6.0 (2026-11-04): every primitive (step, info, done and so ok, partial, fail, fail_recover) prints through wrap_line(), so a command that
    uses them follows CLI Output STD §18 without a line of its own; new warn() (⚠), stop() (⛔) and note() (a plain line under an
    indent), the three lines a command printed by hand. other tools are built on them.

NOT a command (underscore-prefixed, no alias) per Naming STD §14.
Version: 1.7.0
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import textwrap
import unicodedata

VERSION = "1.7.0"  # single source of truth for the operator tooling's [v] tag (AIStudio_911c)

# ── ANSI ────────────────────────────────────────────────────────────────────────
# Colour only when stdout is a TTY; otherwise emit plain glyphs so piped/captured
# output (the ais_update_*_ops JSON-capture path) stays clean.
_TTY = sys.stdout.isatty()


def _wrap(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _TTY else text


# Foreground glyph on the default (black) terminal background — no colored blocks except hard fail.
GLYPH_OK = "✅"  # success, full / verified
GLYPH_PARTIAL = _wrap("93", "✓")  # bright-yellow ✓, no block (soft/degraded success)
GLYPH_FAIL = _wrap("97;101", " ✗ ")  # bright-white ✗ on bright-red block (hard failure)
GLYPH_FAIL_RECOVER = _wrap("93", "✗")  # bright-yellow ✗, no block (recoverable)

_TRIANGLE = "▶"


def _emit(line: str, *, flush: bool = False) -> None:
    """Print one logical line, cut between words when stdout is a terminal (STD §18.8). wrap_line() is defined below."""
    for out in wrap_line(line):
        print(out, flush=flush)


def section(name: str) -> None:
    """A top-level activity header: `--- Name`. No leading blank line (loops stay dense)."""
    print(f"--- {name}")


def step(msg: str, *, indent: int = 2) -> None:
    """An activity START — triangle + trailing ellipsis (work in progress)."""
    _emit(f"{' ' * indent}{_TRIANGLE} {msg}...", flush=True)


def info(msg: str, *, indent: int = 2) -> None:
    """A neutral declaration line — a `·` bullet (passive info / auto-resolution), not a
    success or failure. (Was `ℹ`; unified to `·` per CLI Output STD v2.4.0.)"""
    _emit(f"{' ' * indent}\u00b7 {msg}")


def done(glyph: str, msg: str, *, indent: int = 2) -> None:
    """An activity RESULT line, indented under its step."""
    _emit(f"{' ' * indent}{glyph} {msg}")


def warn(msg: str, *, indent: int = 2) -> None:
    """A warning: something the reader should look at, the command went on (STD §1: ⚠)."""
    done("\u26a0", msg, indent=indent)


def stop(msg: str, *, indent: int = 2) -> None:
    """A hard stop or a refusal (STD §1: ⛔)."""
    done("\u26d4", msg, indent=indent)


def note(msg: str, *, indent: int = 2) -> None:
    """A plain line, no glyph, under an indent: an explanation, a continuation, a value. It hangs under its indent."""
    _emit(f"{' ' * indent}{msg}")


def ok(msg: str, *, indent: int = 2) -> None:
    done(GLYPH_OK, msg, indent=indent)


def partial(msg: str, *, indent: int = 2) -> None:
    done(GLYPH_PARTIAL, msg, indent=indent)


def fail(msg: str, *, indent: int = 2) -> None:
    done(GLYPH_FAIL, msg, indent=indent)


def fail_recover(msg: str, *, indent: int = 2) -> None:
    done(GLYPH_FAIL_RECOVER, msg, indent=indent)


# ── Sub-item lists (STD - AIStudio - CLI Output §9) ─────────────────────────────
def list_item(
    text: str, *, index: int | None = None, total: int | None = None, indent: int = 2
) -> None:
    """Render one aligned list line (STD §9). Ordered when `index` is given (renders
    "N."), unordered otherwise (renders "*"). The marker is right-aligned in a field
    sized by `total` (the largest index in the list), so the text column stays put as
    the count grows into multiple digits and ordered/unordered sibling lists share a
    text column. Pass `total` even for bullets so they align with a same-length
    numbered list."""
    width = len(str(total)) if total else 1  # digit-width of the largest index
    marker = f"{index:>{width}}." if index is not None else f"{'*':>{width + 1}}"
    print(f"{' ' * indent}{marker} {text}")


def numbered_list(items: list[str], *, indent: int = 2) -> None:
    """Render an ordered list with right-aligned numbers (STD §9)."""
    total = len(items)
    for i, text in enumerate(items, 1):
        list_item(text, index=i, total=total, indent=indent)


def bullet_list(items: list[str], *, indent: int = 2) -> None:
    """Render an unordered list whose text column aligns with a same-length numbered
    list (STD §9)."""
    total = len(items)
    for text in items:
        list_item(text, total=total, indent=indent)


# ── Long lines (STD - AIStudio - CLI Output §18) ────────────────────────────────
def usable_width(margin: int = 10, minimum: int = 40) -> int | None:
    """Columns usable for one line: the width of the terminal now, less `margin`. None when stdout is not
    a terminal (a pipe, a file, a test): nothing is wrapped there. `URC_CLI_COLUMNS` sets the width instead,
    for a pipe to a pager and for tests."""
    env = os.environ.get("URC_CLI_COLUMNS", "")
    if env.isdigit():
        return max(minimum, int(env) - margin)
    if not _TTY:
        return None
    return max(minimum, shutil.get_terminal_size((100, 24)).columns - margin)


def _hang_column(text: str, prefix: str, labelled: bool) -> int:
    """The column where the continuation lines start. After a label (`· label: `): under the text. In a line without a
    label whose text starts with `something: `: under the text after the colon. In any other line, a list item for
    example: under the second word of the text (CLI Output STD §18, [M] 2026-11-04). The bullet is not a word."""
    base = len(prefix)
    if labelled:
        return base
    m = re.match(r"^(.{1,40}?: )\S", text)
    if m:
        return base + len(m.group(1))
    m = re.match(r"^\S+\s+(?=\S)", text)
    return base + (m.end() if m else 0)


def wrap_hanging(text: str, prefix: str, width: int | None = None, labelled: bool | None = None) -> list[str]:
    """`text` cut between two words so that no line is wider than `width` (default: usable_width()). The first
    line starts with `prefix`; the continuation lines hang as `_hang_column` says. A word longer than the room (a
    path, a urcRef) stays whole on a line of its own. A hang deeper than half the width falls back to the start of
    the text."""
    width = usable_width() if width is None else width
    if not width or len(prefix) + len(text) <= width:
        return [prefix + text]
    if labelled is None:
        labelled = prefix.rstrip().endswith(":")
    col = _hang_column(text, prefix, labelled)
    if col > width // 2:
        col = len(prefix)
    wrapper = textwrap.TextWrapper(width=max(width, col + 20), initial_indent=prefix, subsequent_indent=" " * col,
                                   break_long_words=False, break_on_hyphens=False)
    return wrapper.wrap(text) or [prefix]


def info_wrapped(msg: str, *, label: str = "", indent: int = 2) -> None:
    """A `·` line, `· label: text`, whose continuation lines hang under the text after the label; without a label they
    hang under the second word of the text (see `_hang_column`)."""
    pad = " " * indent
    prefix = pad + "\u00b7 " + (label + ": " if label else "")
    for line in wrap_hanging(msg, prefix, labelled=bool(label)):
        print(line)


def row(text: str, *, indent: int = 2) -> None:
    """One row of aligned columns. It is printed as written when it fits (and always on a pipe); when it is too long it is
    cut between two words and the continuation lines hang under the second word of the text (`_hang_column`). The padding
    of the first column is the caller’s: pass the text without it and the indent that carries it."""
    for line in wrap_hanging(text, " " * indent, labelled=False):
        print(line)


# ── Outcome lines and every other long line (STD §18.7, §18.8, [M] 2026-11-04) ──
_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_OUTCOME_GLYPHS = "\u2705\u274c\u26a0\u26d4\u25b6\u2713\u2717\U0001f7e2\U0001f534\U0001f7e1\u2b50"


def _dwidth(text: str) -> int:
    """Display columns of `text`: escapes and combining marks count 0, wide characters (an emoji) count 2."""
    plain = _ANSI.sub("", text)
    n = 0
    for i, ch in enumerate(plain):
        if unicodedata.combining(ch) or ch in "\ufe0e\ufe0f\u200d":
            continue
        nxt = plain[i + 1] if i + 1 < len(plain) else ""
        n += 2 if (unicodedata.east_asian_width(ch) in ("W", "F") or nxt == "\ufe0f") else 1
    return n


def _raw_index(line: str, plain_pos: int) -> int:
    """Index in `line` (escapes included) of the character at `plain_pos` of the line without its escapes."""
    seen = 0
    i = 0
    while i < len(line):
        m = _ANSI.match(line, i)
        if m:
            i = m.end()
            continue
        if seen == plain_pos:
            return i
        seen += 1
        i += 1
    return len(line)


def _greedy(head: str, hang: int, rest: str, width: int) -> list[str]:
    """Fill lines with the words of `rest`, cut between two words only. A word wider than the room stays whole."""
    out, cur, curw, sep, have = [], head, _dwidth(head), "", False
    for piece in re.split(r"( +)", rest):
        if piece == "":
            continue
        if piece.strip(" ") == "":
            sep = piece
            continue
        w = _dwidth(piece)
        if have and curw + len(sep) + w > width:
            out.append(cur)
            cur, curw = " " * hang + piece, hang + w
        else:
            cur, curw = cur + sep + piece, curw + len(sep) + w
        sep, have = "", True
    out.append(cur)
    return out


def wrap_line(line: str, width: int | None = None) -> list[str]:
    """One printed line as the lines to print (STD §18.8). Nothing changes when the line fits, when stdout is not a
    terminal (`width` None), or for a separator (`---`), a table row (`|`), a banner (`[`), a line with columns
    aligned by runs of three spaces or more, and a line that is rewritten in place (`\\r`). An outcome line (a glyph
    from the §1 vocabulary) hangs under the first word after the glyph, the glyph being two columns wide when it is
    an emoji; a `·` bullet keeps §18.3; any other line hangs under its own indent."""
    width = usable_width() if width is None else width
    if not width or "\r" in line or _dwidth(line) <= width:
        return [line]
    plain = _ANSI.sub("", line)
    body = plain.lstrip()
    if body.startswith(("---", "|", "[")) or re.search(r"\S {3,}\S", body):
        return [line]
    m = re.match(r"^(\s*)(\S+)(\s+)(?=\S)", plain)
    if m and m.group(2)[0] in _OUTCOME_GLYPHS:
        cut = _raw_index(line, m.end())
        head, rest = line[:cut], line[cut:]
        hang = _dwidth(head)
        if hang > width // 2:
            hang = len(m.group(1))
        return _greedy(head, hang, rest, width)
    if m and m.group(2) in ("\u00b7", "\u2022") and not _ANSI.search(line):
        return wrap_hanging(plain[m.end():], plain[:m.end()], width)
    indent = len(plain) - len(body)
    return _greedy(line[:_raw_index(line, indent)], indent, line[_raw_index(line, indent):], width)


class _LineWrapper:
    """A stdout that passes each complete line through wrap_line(). Anything else is delegated to the real stream."""

    def __init__(self, base):
        self._base = base
        self._buf = ""

    def write(self, s):
        self._buf += s
        while "\n" in self._buf:
            line, self._buf = self._buf.split("\n", 1)
            self._base.write("\n".join(wrap_line(line)) + "\n")
        return len(s)

    def flush(self):
        if self._buf:
            self._base.write(self._buf)
            self._buf = ""
        self._base.flush()

    def __getattr__(self, name):
        return getattr(self._base, name)


def install_line_wrapping() -> bool:
    """Make everything the command prints follow wrap_line(). Call it once, first thing in main(). Does nothing, and
    returns False, when stdout is not a terminal (§18.4) or the wrapping is already installed."""
    if usable_width() is None or isinstance(sys.stdout, _LineWrapper):
        return False
    sys.stdout = _LineWrapper(sys.stdout)
    return True

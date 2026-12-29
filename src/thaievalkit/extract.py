"""Answer extraction (§8).

    extract(raw, symbol_set, level) -> ExtractionResult

Levels, in order of the rules they permit:
  strict      symbol_exact only
  thai_aware  symbol_exact -> thai_phrase
  lenient     symbol_exact -> thai_phrase -> option_text

Confidence-safe: exactly ONE distinct option index must be found. Several distinct
symbols matching the same output is unparseable (`index=None`), never a guess.
"""

from __future__ import annotations

import re
import unicodedata

from .config import NUMERIC_SYMBOL_SETS, digits_to_arabic, digits_to_thai, symbols_for
from .schema import ExtractionResult

LEVELS = ("strict", "thai_aware", "lenient")

# Zero-width / format characters and soft hyphen that models emit and that must not
# break symbol matching.
_ZW = {ord(ch): None for ch in "\u200b\u200c\u200d\u200e\u200f\u2060\ufeff\u00ad"}

# Characters stripped off the edge of a candidate symbol token.
_EDGE = " \t\r\n\u00a0.,;:!?()[]{}<>\"'`*_-–—“”‘’«»"

# Thai spelled-out numerals (tolerated by thai_aware when the symbol set is numeric).
_THAI_NUM_WORDS = {1: "หนึ่ง", 2: "สอง", 3: "สาม", 4: "สี่", 5: "ห้า"}

# A symbol token must not be followed by a word character OR any Thai character —
# Python's \w does not cover Thai combining marks (tone marks, vowels), so "ข" would
# otherwise match inside "ข้อ". This boundary is what keeps "ข้อความ" from matching "ข้อ ค".
_BOUNDARY = r"(?![\w\u0e00-\u0e7f])"


def normalize_text(raw: str) -> str:
    """NFC-normalise, recombine nikhahit+sara-aa into sara-am, strip zero-width chars."""
    s = unicodedata.normalize("NFC", raw)
    # NFC does not compose U+0E4D (nikhahit) + U+0E32 (sara aa) into U+0E33 (sara am);
    # models frequently emit that decomposed form, so fold it explicitly.
    s = s.replace("\u0e4d\u0e32", "\u0e33")
    return s.translate(_ZW)


# --- rule 1: symbol_exact -----------------------------------------------------------------


def _line_start_symbols(text: str, symbols: list[str]) -> set[int]:
    """A symbol at the very start of a line, with optional trailing `.` `)` `:`."""
    hits: set[int] = set()
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            continue
        # tolerate markdown decoration: bullets, quotes, emphasis
        s = s.lstrip(">*-•#`_\"'").lstrip()
        s = s.lstrip("*_`\"'")
        for i, sym in enumerate(symbols):
            if not s.startswith(sym):
                continue
            rest = s[len(sym):]
            # A symbol is a token only when nothing word-like follows it. This also
            # protects Thai prose starting with a Thai letter (PREVENT: "ก่อน..." etc.
            # — those are followed by combining marks or letters, not a boundary).
            if rest == "" or rest[0] in " \t\u00a0.)]:,;!-–—}»\"'`*_":
                hits.add(i)
    return hits


def _final_token_symbols(text: str, symbols: list[str]) -> set[int]:
    """A symbol as the final standalone token of the whole output."""
    t = text.rstrip()
    while t and t[-1] in _EDGE:
        t = t[:-1]
    if not t:
        return set()
    m = re.search(r"(?:^|[\s(\[{*`\"'])(\S+)$", t)
    if not m:
        return set()
    tok = m.group(1)
    tok = tok.strip(_EDGE)
    if not tok:
        return set()
    for i, sym in enumerate(symbols):
        if tok == sym:
            return {i}
    return set()


def _symbol_exact(text: str, symbols: list[str]) -> set[int]:
    hits = _line_start_symbols(text, symbols) | _final_token_symbols(text, symbols)
    return hits


# --- rule 2: thai_phrase ------------------------------------------------------------------


def _surface_forms(symbols: list[str], symbol_set: str) -> list[list[str]]:
    """Per-index surface forms: the symbol, its numeral counterpart, Thai digit word."""
    forms: list[list[str]] = []
    numeric = symbol_set in NUMERIC_SYMBOL_SETS
    for i, sym in enumerate(symbols):
        f = [sym]
        if numeric:
            if symbol_set == "thai_digits":
                f.append(digits_to_arabic(sym))
            else:
                f.append(digits_to_thai(sym))
            if i + 1 in _THAI_NUM_WORDS:
                f.append(_THAI_NUM_WORDS[i + 1])
        forms.append(list(dict.fromkeys(f)))  # dedupe, keep order
    return forms


def _alt(forms: list[str]) -> str:
    # longest first so "หนึ่ง" is tried before nothing shorter could shadow it
    return "|".join(re.escape(x) for x in sorted(forms, key=len, reverse=True))


def _thai_phrase(text: str, symbols: list[str], symbol_set: str) -> set[int]:
    """Thai answer phrases, bracketed symbols, numeral counterparts, Thai digit words."""
    hits: set[int] = set()
    forms = _surface_forms(symbols, symbol_set)
    for i, f in enumerate(forms):
        alt = _alt(f)
        # Thai-digit words need a Thai letter boundary; single-char symbols need any
        # non-word boundary so "ข้อความ" never matches "ข้อ ค".
        patterns = [
            # ตอบข้อ X / ข้อ X / คำตอบ X / คำตอบคือ X / คำตอบ: X / ตอบ X / เฉลย X
            rf"(?:คำตอบ|ตอบ|เฉลย|ข้อ)\s*(?:คือ|คือข้อ|ข้อ)?\s*[:：]?\s*(?:{alt}){_BOUNDARY}",
            # symbols in brackets: (X) [X] {X}
            rf"[\(\[\{{]\s*(?:{alt})\s*[\)\]\}}]",
        ]
        found = False
        for pat in patterns:
            if re.search(pat, text):
                found = True
                break
        if found:
            hits.add(i)
    return hits


# --- rule 3: option_text ------------------------------------------------------------------


def _norm_option_text(s: str) -> str:
    """Normalise for option-text matching: casefold, punctuation -> space, collapse ws."""
    s = normalize_text(s).casefold()
    s = re.sub(r"[^\w]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _option_text(text: str, options: list[str] | None) -> set[int]:
    """Options whose normalised text appears in the output; the LAST match wins."""
    if not options:
        return set()
    out_norm = _norm_option_text(text)
    if not out_norm:
        return set()
    best_pos = -1
    best: list[tuple[int, int]] = []  # (index, length) at the last position
    for i, opt in enumerate(options):
        opt_norm = _norm_option_text(opt)
        if not opt_norm:
            continue
        if len(opt_norm) < 2:
            # A 1-char option text ("7", "a") would match anywhere; only accept it
            # when the output IS that text exactly.
            if out_norm != opt_norm:
                continue
            pos = 0
        else:
            pos = out_norm.rfind(opt_norm)
            if pos < 0:
                continue
        if pos > best_pos:
            best_pos = pos
            best = [(i, len(opt_norm))]
        elif pos == best_pos:
            best.append((i, len(opt_norm)))
    if not best:
        return set()
    if len(best) == 1:
        return {best[0][0]}
    # Several options matched at the same last position: the longest text wins;
    # a tie between distinct options is ambiguous.
    longest = max(l for _, l in best)
    winners = {i for i, l in best if l == longest}
    return winners


# --- public API ---------------------------------------------------------------------------


def extract(
    raw: str,
    symbol_set: str,
    level: str,
    n_options: int | None = None,
    options: list[str] | None = None,
) -> ExtractionResult:
    """Extract the chosen option index from a model output.

    Args:
        raw: the raw generated text.
        symbol_set: one of latin_upper / thai_letters / thai_digits / arabic_digits.
        level: strict | thai_aware | lenient.
        n_options: number of options in the item (default 5 = the full 5-symbol set).
        options: option TEXTS in order; required for the lenient rule to be useful.
    """
    if level not in LEVELS:
        raise ValueError(f"unknown extraction level: {level!r}")
    symbols = symbols_for(symbol_set, n_options or 5)
    text = normalize_text(raw or "")
    numeric = symbol_set in NUMERIC_SYMBOL_SETS

    # --- rule 1: symbol_exact ---------------------------------------------------------
    match_text = text
    if level != "strict" and numeric:
        # thai_aware tolerates the other numeral script for the same symbol:
        # normalise the text's digits into the ACTIVE symbol script.
        match_text = digits_to_thai(text) if symbol_set == "thai_digits" else digits_to_arabic(text)
    hits = _symbol_exact(match_text, symbols)
    if len(hits) == 1:
        return ExtractionResult(index=next(iter(hits)), method="symbol_exact", parse_ok=True)
    if len(hits) > 1:
        return ExtractionResult(index=None, method="none", parse_ok=False,
                                reason=f"ambiguous symbol_exact: {sorted(hits)}")

    if level == "strict":
        return ExtractionResult(index=None, method="none", parse_ok=False)

    # --- rule 2: thai_phrase ----------------------------------------------------------
    hits = _thai_phrase(match_text, symbols, symbol_set)
    if len(hits) == 1:
        return ExtractionResult(index=next(iter(hits)), method="thai_phrase", parse_ok=True)
    if len(hits) > 1:
        return ExtractionResult(index=None, method="none", parse_ok=False,
                                reason=f"ambiguous thai_phrase: {sorted(hits)}")

    if level == "thai_aware":
        return ExtractionResult(index=None, method="none", parse_ok=False)

    # --- rule 3: option_text ----------------------------------------------------------
    hits = _option_text(text, options)
    if len(hits) == 1:
        return ExtractionResult(index=next(iter(hits)), method="option_text", parse_ok=True)
    if len(hits) > 1:
        return ExtractionResult(index=None, method="none", parse_ok=False,
                                reason=f"ambiguous option_text: {sorted(hits)}")
    return ExtractionResult(index=None, method="none", parse_ok=False)

"""Allo 1.2's features.fea with Degroshi's glyphs in it (every master and static has the same file).

* calt: our capitals count as capitals (punctuation and signs lift beside them), our letters as letters where
  the lifting rules ask for them, our lowercase keeps + and − down before figures, and ₨ counts as currency;
* the typed arrows (-> => <- ...) move from clig, which is on by default, to dlig, which is opt-in.
Run again on an edited file, it removes what it added before adding it again.
"""
import re

from allo import OURS


def strip_ours(names):
    return [n for n in names if not OURS.match(n)]


def edit_class(fea, name, add):
    m = re.search(r'(@' + re.escape(name) + r' = \[)([^\]]*)(\];)', fea)
    if not m:
        raise ValueError(f'no class @{name}')
    names = strip_ours(m.group(2).split()) + add
    return fea[:m.start()] + m.group(1) + ' '.join(names) + m.group(3) + fea[m.end():]


def update(fea, caps, letters, lower, currency):
    fea = edit_class(fea, 'CAPS', caps)
    fea = edit_class(fea, 'NOT_SPACE', letters + currency)
    fea = edit_class(fea, 'NOT_BRACKET', letters + currency)

    # the lowercase that keeps + and - down before figures, and the currency they lift before
    def lowers(m):
        return ('ignore sub [' + ' '.join(strip_ours(m.group(1).split()) + lower) + "] [plus minus]' [" +
                ' '.join(strip_ours(m.group(2).split()) + currency) + '];')
    fea, n = re.subn(r"ignore sub \[([^\]]*)\] \[plus minus\]' \[([^\]]*)\];", lowers, fea)
    fea, k = re.subn(r"sub \[plus minus\]' \[([^\]]*)\] by \[plus\.case minus\.case\];",
                     lambda m: "sub [plus minus]' [" + ' '.join(strip_ours(m.group(1).split()) + currency) +
                     '] by [plus.case minus.case];', fea)
    if (n, k) != (1, 1):
        raise ValueError(f'the plus/minus rules changed upstream ({n} ignore, {k} sub)')
    return arrows_to_dlig(fea)


def arrows_to_dlig(fea):
    """Degroshi: typed text is never rewritten, so the typed arrows move from clig (on by default) to dlig
    (opt-in), where they stay before calt's lookups, so an arrow made in dlig still lifts beside capitals."""
    fea, n = re.subn(r'feature clig \{(\n  lookup arrows \{.*?\n  \} arrows;\n)\} clig;',
                     r'feature dlig {\1} dlig;', fea, flags=re.S)
    if n != 1 and not re.search(r'feature dlig \{\n  lookup arrows \{', fea):
        raise ValueError('no arrows lookup in clig or dlig')
    if re.search(r'feature clig \{', fea):
        raise ValueError('clig has more than the arrows now: look before moving it')
    return fea

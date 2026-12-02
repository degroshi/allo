"""Kerning for Degroshi's glyphs on Allo 1.2: each kerns as the upstream letter it is built on, side by side.

A glyph joins its sibling's group on each side (Қ's right side kerns as К's, Ң's as Ц's, with its tic), and the
sibling's own pairs (exceptions to its groups) are copied to it. Every master and static does this from its
own groups and values, so the kerning varies as upstream's does.
"""
from allo import OURS

# ours: (right side kerns as, left side kerns as); None leaves that side unkerned
SIBLINGS = {
    'uni0492': ('Ge-cy', 'Dcroat'),        # Ғ: Г, its bar out before the stem as Đ's
    'uni0493': ('ge-cy', 'ge-cy'),         # ғ: г (ħ keeps h's groups too)
    'uni049A': ('Kacyr', 'Kacyr'),         # Қ: К
    'uni049B': ('kacyrillic', 'kacyrillic'),
    'uni04A2': ('afii10040', 'afii10031'),  # Ң: the stem and tic of Ц, the stem of Н
    'uni04A3': ('tsecyrillic', 'encyrillic'),
    'uni04AE': ('Y', 'Y'),                 # Ү Ұ: Y
    'uni04AF': ('v', 'v'),                 # ү ұ: v
    'uni04B0': ('Y', 'Y'),
    'uni04B1': ('v', 'v'),
    'uni04BA': ('afii10031', 'afii10031'),  # Һ: Ч turned, a stem on the left, a leg on the right
    'uni04BB': ('h', 'h'),
    'uni04D8': ('afii10047', 'afii10047'),  # Ә: round on the right, a terminal over a bowl on the left, as Э
    'uni04D9': ('schwa', 'schwa'),
    'uni04E8': ('O', 'O'),
    'uni04E9': ('o', 'o'),
    'Sigma': ('E', None),                  # Σ: its arms end as E's
    'Xi': ('E', None),                     # Ξ: bars of E's lengths
    'rupee': ('s', 'R'),                   # ₨: R then s
}


def like_siblings(font):
    """Our glyphs in their siblings' groups, and their siblings' own pairs; what an earlier run added goes
    first. Returns the number of pairs added."""
    groups, kerning = font.groups, font.kerning
    for g in list(groups):
        if any(OURS.match(n) for n in groups[g]):
            groups[g] = [n for n in groups[g] if not OURS.match(n)]
    for p in [p for p in kerning if any(OURS.match(k) for k in p)]:
        del kerning[p]
    ours = {n: s for n, s in SIBLINGS.items() if n in font}
    for name, (right, left) in ours.items():
        for side, sib in (('public.kern1.', right), ('public.kern2.', left)):
            group = next((g for g, m in groups.items() if g.startswith(side) and sib in m), None) if sib else None
            if group:
                groups[group] = list(groups[group]) + [name]
    as_left = {}  # sibling -> ours that kern as it on their right side (as the left glyph of a pair)
    as_right = {}
    for name, (right, left) in ours.items():
        if right:
            as_left.setdefault(right, []).append(name)
        if left:
            as_right.setdefault(left, []).append(name)
    added = {}
    for (l, r), v in list(kerning.items()):
        for L in [l] + as_left.get(l, []):
            for Rn in [r] + as_right.get(r, []):
                if (L, Rn) != (l, r) and (L, Rn) not in kerning:
                    added[(L, Rn)] = v
    kerning.update(added)
    return len(added)

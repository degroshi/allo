# Degroshi's glyphs on Allo 1.2: how they are made

Allo 1.2 has its own Cyrillic (U+0400–0491 and the BGR/SRB forms) and the currency signs this branch used
to add (₮ ₼ ֏ ₵ ₡ ₲ ₭ ৳ ៛ ₾ ₸). These scripts add what it still lacks, into the UFO masters and statics, so
`build.py` compiles them like any other glyph:

- the Kazakh letters Ғ ғ Қ қ Ң ң Ү ү Ұ ұ Һ һ Ә ә Ө ө;
- Σ (for «ΣНакл»), Ξ and ₨.

`allo.py` lists them (`OURS`), and every script touches only those glyphs.

## Method

Wherever upstream has the parts, a letter is upstream's own letter with upstream's own parts:

| glyphs | how |
|---|---|
| Ң ң | Н н + the tic of Ц ц (`_part.cyrtic`) on their `cyrtic` anchors, as upstream puts it on Ц ц |
| Қ қ | К к + the same tic, going as far into the leg, at the foot's top, as it goes into Н's stem (upstream's anchor on К к leaves the foot beside the leg at Thin and ROND 100); where Black's sharp leg at ROND 0 would poke past it, the tic moves out to cover it |
| Ғ | Г + `crossbar_short.uc`, made as upstream makes Đ of D (Г moved over, the advance widened as much) |
| ғ Ұ | г Y + `crossbar` / `crossbar.uc` on their `cross` anchors, as ħ. Upstream's anchors stay where ROND 0 has them while Y's outline moves with ROND, so the bar follows the stem |
| Ү һ ә | Y h ə as components |
| Һ | Ч turned over, with its rounding |
| Ө ө | O o + a bar glyph (`uni04E8.bar`, ...) from Inter's drawing, rounded here |
| Ә ү Σ Ξ | Inter's outline (below) |
| ₨ | Allo's R and s at Inter's gap |
| ұ | ү + `crossbar` where Inter puts the stroke on ұ |

Upstream narrows the advance of letters with pointed sides (A K V X Y v ...) as ROND rises: the ends
round off, and the advance comes in by as much as half the ink did, the outline moving left by half of
that. Ү Ұ follow Y, Қ қ follow К к (unless the tic sets the advance), and ү ұ follow v.

### Inter's outlines

Allo began from Inter, and its Latin is still Inter's in every master with three systematic changes,
measured here master by master:

1. **Spacing.** Each glyph takes Inter's sidebearings plus the change Allo made to its Latin reference
   letter on that side (Ә: O; ү: v; Σ Ξ: E).
2. **Weight.** The glyph is interpolated from Inter at the weight whose H and n stems match each Allo
   master (opsz 14, wght 400 reads Inter at 395.7).
3. **Roundness.** Corners are rounded in the outlines, the same way in every glyph. `rounding.py`
   reimplements that rounding. It was read off Allo's Latin, and `validate_rounding.py` checks it
   against the Latin.

Allo's descenders are 28 units shorter than Inter's, so ү reaches down as far as p and y.

All the ROND masters of a glyph come from one sharp outline and one corner plan, which is made in
the opsz 14, wght 400 master. So the masters interpolate. opsz 9 is opsz 14 moved 17 units each side
(release.json "smallShift"), as for the Latin, and a glyph whose rounding at a sparse ROND (5 … 40) isn't
the straight mix of ROND 0 and 50 also gets that layer.

## Rounding rules (`rounding.py`)

Read off the Latin in every master. R is the master's radius: how far ROND 50 moves the fillet ends
of H's corners (64.5 at opsz 14, wght 400; about 0.35 × stem).

- Only outer contours are rounded; counters stay sharp.
- Convex corner of interior angle θ: the fillet's ends lie d = R · clamp(1/tan(θ/2), 0.8, 2) from the
  corner. An acute concave corner (θ < 80°) gets min(R/2, R/(4 tan(θ/2))); wider ones stay sharp.
- d scales with ROND: ROND 50 as above, 100 twice that, 10 and 30 a fifth and three fifths.
- Both handles of a fillet have one length: 1.3375 × a circular arc's for the same turn, on the mean
  distance from the fillet's ends to where their tangents meet.
- At ROND 100 a stroke end (an edge between two convex corners, turning more than 110° across it, no
  longer than 2 × stem) is rounded completely: circular arcs that meet.
- Fillets that share a segment and don't fit on it shrink in proportion; both corners of a stroke end
  shrink alike; next to a full stroke end at ROND 100 the other fillet takes what is left.
- Where Inter joins a bowl to a stem with a short flat spur (b, d, p, q), ROND 0 keeps the spur and
  ROND 50 and up replace it with a concave notch at the stem.
- ROND 0 keeps every fillet's points (0.0145 units between two lines, none where a curve meets).
- Where a fillet's tangents meet behind it (an almost straight join, slanted in an oblique: з's
  waist), its handles take a third of the chord instead, so the curve can't fold back.

`validate_rounding.py 14 400` unrounds each Latin glyph's ROND 0 outline, rounds it again, and
compares the result with Allo's ROND 0, 50 and 100 masters. In most letters every point matches to
within half a unit. Where it doesn't, the difference is one of these:

- a zero-size fillet that Allo keeps at a corner it leaves sharp (K, N, R);
- the hooked terminals of J and ȷ;
- some joins at Black, which Allo also corrects with its sparse ROND layers.

## Kerning, features, statics

- **Kerning** (`kerning.py`). Each glyph kerns as the upstream letter it is built on, side by side: it
  joins that letter's groups, and that letter's own pairs are copied to it (Қ's right side as К, Ң's as
  Ц, Ғ's left as Đ, ₨ as R then s). Every master and static does it from its own values.
- **Features** (`features.py`). Edits every features.fea the same way:
  - our capitals in `@CAPS`, so `calt` lifts punctuation beside them;
  - our letters in the classes that ask for letters, our lowercase where + and − stay down, ₨ among the
    currency signs;
  - the typed arrows (`->` `=>` `<-` ...) move from `clig` (on by default) to `dlig` (opt-in): Degroshi
    never rewrites typed text.
- **Anchors.** Every letter has top and bottom anchors for marks: from the letter it is built on, from
  Inter, or over the middle of its outline.
- **Statics** (`statics.py`). Uprights are cut from the opsz 14, ROND 50 masters, as upstream's are.
  Obliques are the sharp upright outline slanted 9° about y 559 and rounded again; where a letter is
  built of upstream glyphs, it is upstream's own obliques of them. A static is one master, so the bar
  letters Ө ө are single merged outlines there (skia-pathops): CoreText draws their CFF overlap white.

## Running

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt glyphsLib skia-pathops
git clone --depth 1 --branch v4.1 --filter=blob:none --sparse https://github.com/rsms/inter ../inter-src
git -C ../inter-src sparse-checkout set --no-cone '/src/*.glyphspackage/'
.venv/bin/python tools/cyrillic/build_cyrillic.py                # every master: our glyphs, kerning, features
.venv/bin/python tools/cyrillic/statics.py                       # the 18 statics, from the masters
.venv/bin/python tools/cyrillic/build_cyrillic.py --masters 14,400,50 --root /tmp/copy   # a trial on a copy
.venv/bin/python tools/cyrillic/validate_rounding.py 14 400
.venv/bin/python tools/cyrillic/specimen.py out.html --font "Regular=fonts/variable/AlloVariable.ttf@'wght' 400"
.venv/bin/python tools/cyrillic/axes.py fonts/variable/AlloVariable.ttf axes.html   # wght × ROND × opsz sheet
.venv/bin/python tools/cyrillic/kernsheet.py fonts/variable/AlloVariable.ttf kern.html
```

`INTER_SRC` points elsewhere if Inter's sources live somewhere else.

Glyph outlines of Ә ү Σ Ξ and the bars of Ө ө adapted from Inter 4.1, © The Inter Project Authors, SIL OFL 1.1.

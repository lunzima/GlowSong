"""Carry the tiling block onto GlowSong's cell and rule weight.

`vector.build` calls `adjust(cp, glyph)` after `Source.convert`, so the input is
already a rounded TrueType glyph on the 256 upem grid. `charset.TILING_SYMBOLS`
(U+2500..U+259F) is the tiling set; every other codepoint is returned as the
same object, because a charset without these glyphs must be a no-op.

Measurements (no tiling constants survive in GlowSong's source, so all of the
following were read from the released `GlowSongBase-Regular.ttf`):

* The released glyphs were loaded with fontTools `TTFont`, one by one, through
  `getBestCmap()` and `glyf[name].coordinates`. The comparison outline was
  `vector.Source.from_opentype(work/SourceHanSerifSC-Regular.otf)` followed by
  `convert(cp, Fit())`, with Source Han Serif SC 2.003R. All 160 codepoints
  had the same contour count, point count and on/off-curve flags.
* x is left on the source position and keeps 0..256. The source draws its
  light rule at x 480..520 and its heavy rule at 440..560 of a 1000 upem; after
  scaling those are 123..133 and 113..143, or offsets 5 and 15 around 128.
  The released outlines have 119..137 (offset 9) and 110..146 (offset 18).
  The double rule has 101..110 and 146..155: its light edges map to 18 and its
  heavy edges to 27. Every other x, including the half-cell blocks at 128 and
  the shades, is unchanged.
* y is stretched from the source's [-120, 880] at 1000 upem to the released
  [-56, 236]. In terms of the already rounded input v, the plain box map is
  round(1.140625*v - 20.96), because 1.140625 = 0.292/0.256. Source y 380
  (the crossing) becomes 97 on input and the target crossing is 90.
* The released horizontal rules measure y 82..99 (light), 72..109 (heavy) and
  61, 74, 108, 119 (double, two contours). Against input v, the light edges
  are 92 and 102, the heavy edges 82 and 113: offsets 5 and 15/16 around 97.
  `_Y_MAPS` records the output of every y coordinate actually present in the
  converted tiling glyphs, grouped by which stroke edges that glyph's y axis
  carries. The pinned source also produces four y values the release table
  lacked (-24, 90, 104, 218); they are listed in Y_NONE with the plain box
  map's output so the table alone is the mapping. A value absent from the
  table raises KeyError instead of drifting silently.
* The release was produced from unrounded coordinates, so seven y values had
  two released outputs one unit apart. The tables take the more frequent
  result. Against the release, 154 of the 160 glyphs then match point for
  point. Four horizontal-rule glyphs (U+2582 and the shades U+2591..U+2593)
  differ by 1 unit on 2, 4, 8 and 20 points respectively. This is a rounding
  residue of the rounded `Glyph` input, not a free parameter. The two diagonal
  bands U+2571 and U+2572 are intentionally widened as described below.
* U+2571 and U+2572 are diagonal bands. After the box stretch their strip is
  10.53 units wide on the converted input; the release measures 17.59 between
  the long sides, against the 18-unit light rule (70 source units, 70/1000*256
  = 17.92). They are therefore widened to 17.92 by moving only the two long
  flanks outward and intersecting with the cell [-56, 236]. U+2573 measures
  as the plain box stretch on every released point and is not widened.
* GlowSong shares GlowHei's line box [-60, 232], so every mapped y coordinate
  is translated by FRAME_SHIFT_Y after the release measurements above.
"""
import math

from build import charset, vector

CELL_X = (0, 256)
CELL_Y = (-60, 232)
FRAME_SHIFT_Y = -4

# The plain box stretch from converted input units to the released y axis.
SCALE_Y = 0.292 / 0.256
SHIFT_Y = -20.96

X_CROSSING = 128
X_LIGHT_HALF = 5
X_HEAVY_HALF = 15
X_ANCHORS = {
    "light": ((0, 0), (5, 9), (128, 128)),
    "heavy": ((0, 0), (15, 18), (128, 128)),
    "both": ((0, 0), (5, 18), (15, 27), (128, 128)),
}

Y_CROSSING = 97
Y_LIGHT_OFFSETS = frozenset({5})
Y_HEAVY_OFFSETS = frozenset({15, 16})
# (input y coordinate, released y coordinate). Measured on the release, except
# -24, 90, 104 and 218: the release table lacked them and they carry the plain
# box map's round(1.140625*v - 20.96) output.
Y_NONE = {
    -31: -56, -24: -48, -23: -47, -18: -41, -16: -39, 1: -20, 14: -5,
    25: 8, 33: 16, 40: 25, 41: 26, 46: 31, 65: 54, 69: 58, 78: 67,
    89: 81, 90: 82, 97: 90, 104: 98, 105: 99, 110: 106, 126: 123,
    129: 126, 142: 142, 153: 154, 154: 155, 161: 163, 169: 172,
    174: 178, 193: 200, 206: 214, 211: 220, 217: 227, 218: 228,
    225: 236,
}
Y_LIGHT = {
    -31: -56, 20: 1, 24: 5, 92: 82, 102: 99, 170: 175, 174: 179, 225: 235,
}
Y_HEAVY = {-31: -56, 82: 72, 113: 109, 225: 235}
Y_BOTH = {-31: -56, 82: 61, 92: 74, 102: 108, 113: 119, 225: 235}
Y_MAPS = {"none": Y_NONE, "light": Y_LIGHT, "heavy": Y_HEAVY, "both": Y_BOTH}

TARGET_BAND_WIDTH = 17.92
BAND_SYMBOLS = frozenset({0x2571, 0x2572})


def _piecewise(anchors, size):
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        if size <= x1:
            return y0 + (size - x0) / (x1 - x0) * (y1 - y0)
    return anchors[-1][1]


def _map_x(value, kind):
    offset = value - X_CROSSING
    sign = -1.0 if offset < 0 else 1.0
    size = abs(offset)
    if size >= X_ANCHORS[kind][-1][0]:
        return value
    mapped = X_CROSSING + sign * _piecewise(X_ANCHORS[kind], size)
    return round(mapped)


def _axis_kind(values, centre, light, heavy):
    offsets = {abs(value - centre) for value in values}
    has_light = bool(offsets & light)
    has_heavy = bool(offsets & heavy)
    if has_light and has_heavy:
        return "both"
    if has_heavy:
        return "heavy"
    if has_light:
        return "light"
    return "none"


def _map_y(value, kind):
    return Y_MAPS[kind][value] + FRAME_SHIFT_Y


def _clip_halfplane(polygon, px, py, nx, ny, distance):
    """Keep the part of a convex polygon with n.(p - origin) <= distance."""
    out = []
    for index, a in enumerate(polygon):
        b = polygon[(index + 1) % len(polygon)]
        fa = nx * (a[0] - px) + ny * (a[1] - py) - distance
        fb = nx * (b[0] - px) + ny * (b[1] - py) - distance
        if fa <= 0:
            out.append(a)
        if (fa <= 0) != (fb <= 0):
            t = fa / (fa - fb)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def _widen_band(contour):
    """Stretch a straight diagonal band's two long flanks out to the rule weight."""
    points = [(float(x), SCALE_Y * y + SHIFT_Y + FRAME_SHIFT_Y)
              for x, y, _ in contour]
    count = len(points)
    twice_area = sum(
        points[i][0] * points[(i + 1) % count][1]
        - points[(i + 1) % count][0] * points[i][1]
        for i in range(count))
    if twice_area == 0:
        return contour
    # Counter-clockwise contours keep their interior on the left.
    orientation = 1.0 if twice_area > 0 else -1.0
    lengths = [math.dist(points[i], points[(i + 1) % count]) for i in range(count)]
    order = sorted(range(count), key=lambda i: -lengths[i])
    longest = order[:2]

    flanks = []
    for i in longest:
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % count]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        flanks.append((x0, y0, orientation * dy / length, -orientation * dx / length))
    x0, y0, nx, ny = flanks[0]
    x1, y1 = points[longest[1]]
    width = abs(nx * (x1 - x0) + ny * (y1 - y0))
    distance = (TARGET_BAND_WIDTH - width) / 2

    polygon = [(float(CELL_X[0]), float(CELL_Y[0])),
               (float(CELL_X[1]), float(CELL_Y[0])),
               (float(CELL_X[1]), float(CELL_Y[1])),
               (float(CELL_X[0]), float(CELL_Y[1]))]
    for x0, y0, nx, ny in flanks:
        polygon = _clip_halfplane(polygon, x0, y0, nx, ny, distance)
    return [(round(x), round(y), True) for x, y in polygon]


def adjust(cp: int, glyph) -> "vector.Glyph":
    """Return the tiling glyph in GlowSong's cell; anything else unchanged."""
    if cp not in charset.TILING_SYMBOLS:
        return glyph
    if getattr(glyph, "numberOfContours", 0) <= 0:
        return glyph

    contours = vector.glyph_to_contours(glyph)
    if cp in BAND_SYMBOLS:
        widened = _widen_band(contours[0])
        return vector.contours_to_glyph([widened] + contours[1:])

    xs = [x for contour in contours for x, _, _ in contour]
    ys = [y for contour in contours for _, y, _ in contour]
    x_kind = _axis_kind(xs, X_CROSSING, {X_LIGHT_HALF}, {X_HEAVY_HALF})
    y_kind = _axis_kind(ys, Y_CROSSING, Y_LIGHT_OFFSETS, Y_HEAVY_OFFSETS)

    mapped = []
    for contour in contours:
        points = []
        for x, y, on_curve in contour:
            new_x = x if x_kind == "none" else _map_x(x, x_kind)
            points.append((new_x, _map_y(y, y_kind), on_curve))
        mapped.append(points)
    return vector.contours_to_glyph(mapped)

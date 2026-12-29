"""Metrics and naming: fill in `name`, `OS/2`, `head`, `post` and `gasp`.

FontBuilder's defaults are not enough for Windows to load the font. It writes
only name IDs 1 and 2, while Windows needs 3 (unique ID), 4 (full name) and 6
(PostScript name) as well. This module fills in every required field and
applies the design metrics and the requirements of legacy GDI applications.
"""
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont, newTable

# Localised family names live in a data file so the source itself stays ASCII.
NAMES_PATH = Path(__file__).resolve().parent / "names.json"


@lru_cache(maxsize=1)
def _names() -> dict:
    return json.loads(NAMES_PATH.read_text(encoding="utf-8"))


VERSION = _names()["version"]
VENDOR_ID = _names()["vendor_id"]

# The line box shared by every GlowHei and GlowSong face, 292 units at upem
# 256. The typographic ascent/descent are 220/-36; the 36-unit remainder lives
# in sTypoLineGap, while hhea follows the Windows 232/60 box with no gap.
ASCENT, DESCENT, LINE_GAP = 220, -36, 0
WIN_ASCENT, WIN_DESCENT = 232, 60
TARGET_LINE_HEIGHT = WIN_ASCENT + WIN_DESCENT
TYPO_LINE_GAP = TARGET_LINE_HEIGHT - (ASCENT - DESCENT)

# OS/2 and post values shared by SimSun, NSimSun and SimHei. Glyph-dependent
# heights and coverage-derived fields remain calculated for each face.
SUBSCRIPT_X_SIZE = SUBSCRIPT_Y_SIZE = 128
SUBSCRIPT_X_OFFSET, SUBSCRIPT_Y_OFFSET = 0, 16
SUPERSCRIPT_X_SIZE = SUPERSCRIPT_Y_SIZE = 128
SUPERSCRIPT_X_OFFSET, SUPERSCRIPT_Y_OFFSET = 0, 128
STRIKEOUT_SIZE, STRIKEOUT_POSITION = 12, 65
UNDERLINE_POSITION, UNDERLINE_THICKNESS = -22, 12
HEAD_FLAGS = 0x000B
MAX_CONTEXT = 1

# PANOSE serif style: the only OS/2 classification that differs between the
# sans and serif projects. Every other PANOSE item is shared.
SERIF_STYLE = 2

# OS/2.xAvgCharWidth, which GDI hands applications as tmAveCharWidth. The half
# width, not the mean over the glyph set: applications size a character cell
# from it, and this font is 99% full-width CJK, so the mean would be 255 and
# every cell computed from it would come out twice too wide. The original
# declares 128 for the same reason.
AVG_CHAR_WIDTH = 128

# gasp strategy, following WenQuanYi upstream:
#   <=8px   DOGRAY          too small for anything but greyscale
#   9-16px  GRIDFIT, no AA  this is what keeps the bitmap strikes sharp
#   17px+   GRIDFIT|DOGRAY  outlines with antialiasing
GASP_RANGES = {8: 0x02, 16: 0x01, 0xFFFF: 0x03}

# There is deliberately no second ladder for hinted builds.
#
# An earlier version had one, written to keep ttfautohint away from the small
# sizes where it filled in counters. Chlorophytum replaced it and
# that reason went with it; measured, hinting neither helps nor harms one-bit
# rendering enough to justify a different ladder. What is left is a style
# decision - a fallback glyph between 9 and 16px renders in one bit so that it
# matches the strikes around it - and that decision is the same whether or not
# the font carries instructions.
#
# Keeping one ladder also makes `--hinting` change exactly one thing. A build
# stripped back with `sbitgraft --strip` then renders like the released font
# rather than merely holding the same outlines.

# No glyph may be drawn below 12 ppem; outlines carry instructions above it.
LOWEST_REC_PPEM = 12

FSSELECTION_REGULAR = 0x40
CODEPAGE_LATIN1 = 1 << 0        # CP1252
CODEPAGE_GBK = 1 << 18          # CP936


@dataclass(frozen=True)
class FontSpec:
    """One face's identity and characteristics."""

    family_en: str
    ps_name: str
    monospace: bool = False
    gbk_codepage: bool = True
    style: str = "Regular"
    serif_style: int = SERIF_STYLE
    # Which set of notices this face carries. The outline and bitmap sides are
    # distributed separately under incompatible licences and never meet in one
    # file, so neither may claim the other's terms.
    legal: str = "outline"

    @property
    def full_en(self) -> str:
        return f"{self.family_en} {self.style}" if self.style != "Regular" else self.family_en

    @property
    def unique_id(self) -> str:
        return f"{VERSION};{VENDOR_ID};{self.ps_name}"

    @property
    def localised(self) -> dict[str, str]:
        """{language tag: family name} from names.json, keyed by PostScript name."""
        return _names()["faces"].get(self.ps_name, {})

    @property
    def notices(self) -> dict[str, str]:
        """Copyright, licence and licence URL, for name IDs 0, 13 and 14."""
        return _names()["legal"][self.legal]


# The five faces. The full build takes the plain name and the slim
# one carries a GB suffix, so both can be installed side by side.
FULL_PROP = FontSpec("GlowSong", "GlowSong-Regular")
FULL_MONO = FontSpec("GlowSong Mono", "GlowSongMono-Regular",
                     monospace=True)
# The slim build holds only GB2312's 6763 characters, so claiming CP936 does
# overstate it. It claims the codepage anyway: GDI skips any font that does not,
# when an application asks for GB2312_CHARSET, and Chinese Windows applications
# ask for it constantly. Measured - without the bit the font is not merely
# passed over, it is silently replaced by another. Being
# unselectable costs more than tofu on the GBK extensions.
SLIM_PROP = FontSpec("GlowSong GB", "GlowSongGB-Regular")
SLIM_MONO = FontSpec("GlowSong GB Mono", "GlowSongGBMono-Regular",
                     monospace=True)
# Ext A is outside CP936 entirely, and is reached as a fallback rather than
# chosen by charset, so the claim would be both false and useless.
EXT_A = FontSpec("GlowSong ExtA", "GlowSongExtA-Regular",
                 gbk_codepage=False)

# The bitmap-only font is a family of its own: it draws nothing outside 12-16px,
# so an application must be able to tell it apart from a font that does. The
# outline-only base is not - grafting strikes onto it does not make it a
# different typeface, and it ships under the ordinary family names above so the
# merged result needs no renaming.
FULL_BITMAP = FontSpec("GlowSong Bitmap", "GlowSongBitmap-Regular",
                       gbk_codepage=True, legal="bitmap")
SLIM_BITMAP = FontSpec("GlowSong GB Bitmap", "GlowSongGBBitmap-Regular",
                       legal="bitmap")

MAX_FACE_NAME = 31              # LOGFONT.lfFaceName limit


def _set_name(font: TTFont, name_id: int, value: str, *, mac: bool = True) -> None:
    """Write a name record. Windows always; Mac only for ASCII values."""
    table = font["name"]
    table.setName(value, name_id, 3, 1, 0x0409)
    if mac and value.isascii():
        table.setName(value, name_id, 1, 0, 0)


def apply_names(font: TTFont, spec: FontSpec) -> None:
    """Write the full set of name records, including the Chinese family name."""
    if len(spec.family_en) > MAX_FACE_NAME:
        raise ValueError(
            f"family name {spec.family_en!r} exceeds {MAX_FACE_NAME} chars; "
            "Windows truncates it in LOGFONT.lfFaceName"
        )
    font["name"].names = []
    notices = spec.notices
    # Both upstream licences require their notice to travel with the font, so
    # IDs 0, 13 and 14 are an obligation rather than decoration.
    _set_name(font, 0, notices["copyright"], mac=False)
    _set_name(font, 1, spec.family_en)
    _set_name(font, 2, spec.style)
    _set_name(font, 3, spec.unique_id)
    _set_name(font, 4, spec.full_en)
    _set_name(font, 5, f"Version {VERSION}")
    _set_name(font, 6, spec.ps_name)
    _set_name(font, 11, _names()["project_url"])
    _set_name(font, 13, notices["licence"], mac=False)
    _set_name(font, 14, notices["licence_url"])
    # Localised family names, on platform 3 with the language tag from the data
    # file. Style is written alongside so the pair is complete in that language.
    for tag, family in spec.localised.items():
        language = int(tag, 16)
        font["name"].setName(family, 1, 3, 1, language)
        font["name"].setName(spec.style, 2, 3, 1, language)
        font["name"].setName(family, 4, 3, 1, language)


def _measure(font: TTFont, char: str, default: int) -> int:
    """Height of one character's glyph, or the default when it is absent.

    OS/2 asks for zero when the font has no such letter, as Ext A has neither
    lowercase x nor uppercase H; a made-up height would misstate the face.
    """
    name = font.getBestCmap().get(ord(char))
    if name is None:
        return default
    g = font["glyf"][name]
    return int(g.yMax) if getattr(g, "numberOfContours", 0) > 0 else default


def ink_extent(font: TTFont) -> tuple[int, int]:
    """(yMax, -yMin) over all ink, the minimum win ascent/descent needed.

    Measured from the drawn curve, not from `glyph.yMax` and `glyph.yMin`:
    control points of a quadratic can sit outside the curve they describe.
    """
    glyph_set = font.getGlyphSet()
    ymax, ymin = 0, 0
    for name in font.getGlyphOrder():
        pen = BoundsPen(glyph_set)
        glyph_set[name].draw(pen)
        if pen.bounds is None:
            continue
        ymax = max(ymax, int(pen.bounds[3]))
        ymin = min(ymin, int(pen.bounds[1]))
    return ymax, -ymin


def win_metrics(font: TTFont) -> tuple[int, int, int]:
    """Return the shared Win ascent, descent and hhea line gap.

    The box is fixed across every GlowHei and GlowSong face. Growth would make
    one product lay out differently, so ink outside it is an outline error.
    """
    need_ascent, need_descent = ink_extent(font)
    if need_ascent > WIN_ASCENT or need_descent > WIN_DESCENT:
        raise ValueError(
            f"ink reaches {need_ascent}/-{need_descent}, outside the "
            f"{WIN_ASCENT}/-{WIN_DESCENT} line box"
        )
    return WIN_ASCENT, WIN_DESCENT, LINE_GAP


def apply_os2(font: TTFont, spec: FontSpec) -> None:
    """OS/2: the design metrics plus what legacy GDI applications need."""
    o2 = font["OS/2"]
    o2.version = 3                       # v3: old renderers misread v4 bit 7
    o2.usWeightClass = 400
    o2.usWidthClass = 5
    o2.xAvgCharWidth = AVG_CHAR_WIDTH
    o2.fsType = 0                        # installable embedding, unrestricted
    o2.fsSelection = FSSELECTION_REGULAR
    o2.sFamilyClass = 0
    o2.achVendID = VENDOR_ID
    o2.sTypoAscender = ASCENT
    o2.sTypoDescender = DESCENT
    o2.sTypoLineGap = TYPO_LINE_GAP
    # These must cover all ink or Windows clips the descenders.
    asc, desc, _ = win_metrics(font)
    o2.usWinAscent = asc
    o2.usWinDescent = desc
    o2.sxHeight = _measure(font, "x", 0)
    o2.sCapHeight = _measure(font, "H", 0)
    o2.usDefaultChar = 0
    o2.usBreakChar = 32
    o2.usMaxContext = MAX_CONTEXT
    o2.ySubscriptXSize = SUBSCRIPT_X_SIZE
    o2.ySubscriptYSize = SUBSCRIPT_Y_SIZE
    o2.ySubscriptXOffset = SUBSCRIPT_X_OFFSET
    o2.ySubscriptYOffset = SUBSCRIPT_Y_OFFSET
    o2.ySuperscriptXSize = SUPERSCRIPT_X_SIZE
    o2.ySuperscriptYSize = SUPERSCRIPT_Y_SIZE
    o2.ySuperscriptXOffset = SUPERSCRIPT_X_OFFSET
    o2.ySuperscriptYOffset = SUPERSCRIPT_Y_OFFSET
    o2.yStrikeoutSize = STRIKEOUT_SIZE
    o2.yStrikeoutPosition = STRIKEOUT_POSITION
    o2.ulCodePageRange1 = CODEPAGE_LATIN1 | (CODEPAGE_GBK if spec.gbk_codepage else 0)
    o2.ulCodePageRange2 = 0
    o2.recalcUnicodeRanges(font, pruneOnly=False)
    cps = sorted(font.getBestCmap())
    o2.usFirstCharIndex = min(cps)
    o2.usLastCharIndex = min(max(cps), 0xFFFF)

    panose = o2.panose
    panose.bFamilyType = 2               # latin text
    panose.bSerifStyle = spec.serif_style
    panose.bWeight = 5
    # 0 (any) proportional, 9 (monospaced) for the mono face, as the reference font does.
    panose.bProportion = 9 if spec.monospace else 0
    for attr in ("bContrast", "bStrokeVariation", "bArmStyle",
                 "bLetterform", "bMidline", "bXHeight"):
        setattr(panose, attr, 0)


def apply_hhea(font: TTFont) -> None:
    """hhea follows the Windows convention and uses the same full line box."""
    asc, desc, gap = win_metrics(font)
    hhea = font["hhea"]
    hhea.ascender = asc
    hhea.descender = -desc
    hhea.lineGap = gap


def apply_head(font: TTFont) -> None:
    head = font["head"]
    head.macStyle = 0                    # regular; must agree with fsSelection
    head.flags = HEAD_FLAGS
    head.lowestRecPPEM = LOWEST_REC_PPEM
    head.fontRevision = float(VERSION)


def apply_post(font: TTFont, spec: FontSpec) -> None:
    post = font["post"]
    post.formatType = 3.0                # drop glyph names, as the reference font does
    post.isFixedPitch = 1 if spec.monospace else 0
    post.italicAngle = 0
    post.underlinePosition = UNDERLINE_POSITION
    post.underlineThickness = UNDERLINE_THICKNESS


def apply_gasp(font: TTFont) -> None:
    """Write the rendering ladder. One ladder; see GASP_RANGES."""
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = dict(GASP_RANGES)
    font["gasp"] = gasp


def apply(font: TTFont, spec: FontSpec) -> None:
    """Fill in every metric and naming table in one go."""
    apply_names(font, spec)
    apply_hhea(font)
    apply_os2(font, spec)
    apply_head(font)
    apply_post(font, spec)
    apply_gasp(font)

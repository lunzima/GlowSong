"""Rebuild both bitmap OTFs from the BDF sources in src/.

The existing OTF contributes only non-bitmap tables and glyph order. Every
strike's EBDT/EBLC tables, the strike line metrics and the hmtx advances are
regenerated from the BDF pixels and metrics.
"""
import copy
import os
from pathlib import Path

from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.BitmapGlyphMetrics import SmallGlyphMetrics
from fontTools.ttLib.tables.E_B_D_T_ import ebdt_bitmap_format_2
from fontTools.ttLib.tables.E_B_L_C_ import Strike, eblc_index_sub_table_1

ROOT = Path(__file__).resolve().parent
STRIKES = range(12, 17)
VERSION = '1.009'


def parse_bdf(path):
    meta = {}
    glyphs = {}
    cur = None
    in_bitmap = False
    for raw in Path(path).read_bytes().splitlines():
        line = raw.decode('ascii').strip()
        if line.startswith('FONT_ASCENT '):
            meta['ascent'] = int(line.split()[1])
        elif line.startswith('FONT_DESCENT '):
            meta['descent'] = int(line.split()[1])
        elif line.startswith('STARTCHAR '):
            cur = {'rows': []}
        elif cur is None:
            continue
        elif line.startswith('ENCODING '):
            cur['cp'] = int(line.split()[1])
        elif line.startswith('DWIDTH '):
            cur['advance'] = int(line.split()[1])
        elif line.startswith('BBX '):
            cur['bbx'] = tuple(int(v) for v in line.split()[1:5])
        elif line == 'BITMAP':
            in_bitmap = True
        elif line == 'ENDCHAR':
            glyphs[cur['cp']] = cur
            cur = None
            in_bitmap = False
        elif in_bitmap:
            cur['rows'].append(int(line, 16))
    return meta, glyphs


def packed_image(glyph):
    w, _, _, _ = glyph['bbx']
    row_bits = (w + 7) // 8 * 8
    bits = []
    for row in glyph['rows']:
        bits.extend((row >> (row_bits - 1 - x)) & 1 for x in range(w))
    bits.extend([0] * (-len(bits) % 8))
    result = bytearray()
    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i + 8]:
            value = value << 1 | bit
        result.append(value)
    return bytes(result)


def stamp_version(font):
    for record in font['name'].names:
        if record.nameID == 5:
            record.string = f'Version {VERSION}'
        elif record.nameID == 3:
            ps_name = record.toUnicode().rsplit(';', 1)[-1]
            record.string = f'{VERSION};GSng;{ps_name}'
    font['head'].fontRevision = float(VERSION)


def rebuild(template_path, bdf_dir, output_path):
    font = TTFont(template_path, recalcTimestamp=False)
    stamp_version(font)
    cmap = font.getBestCmap()
    names = font.getGlyphOrder()
    by_name = {}
    for cp, name in cmap.items():
        by_name.setdefault(name, cp)
    design_px = STRIKES[-1]  # largest strike defines the font-wide advances on the 256-unit grid
    _, design_glyphs = parse_bdf(bdf_dir / f'glowsong-{design_px}px.bdf')
    hmtx = font['hmtx']
    for glyph_id in range(1, len(names)):
        name = names[glyph_id]
        cp = by_name.get(name)
        if cp is None:
            continue
        advance = design_glyphs[cp]['advance'] * font['head'].unitsPerEm // design_px
        hmtx.metrics[name] = (advance, hmtx.metrics[name][1])
    ebdt = newTable('EBDT')
    ebdt.version = 2.0
    ebdt.strikeData = []
    eblc = newTable('EBLC')
    eblc.version = 2.0
    eblc.numSizes = len(STRIKES)
    eblc.strikes = []
    for px in STRIKES:
        meta, glyphs = parse_bdf(bdf_dir / f'glowsong-{px}px.bdf')
        strike = Strike()
        table = copy.deepcopy(font['EBLC'].strikes[px - 12].bitmapSizeTable)
        table.hori.ascender = table.vert.ascender = meta['ascent']
        table.hori.descender = table.vert.descender = -meta['descent']
        table.indexSubTableArrayOffset = 0
        table.indexTablesSize = 0
        table.numberOfIndexSubTables = 1
        table.startGlyphIndex = 1
        table.endGlyphIndex = len(names) - 1
        strike.bitmapSizeTable = table
        subtable = eblc_index_sub_table_1(None, None)
        subtable.indexFormat = 1
        subtable.imageFormat = 2
        subtable.imageDataOffset = 0
        subtable.names = []
        bitmaps = {}
        for glyph_id in range(1, len(names)):
            name = names[glyph_id]
            cp = by_name.get(name)
            if cp is None:
                continue
            source = glyphs[cp]
            w, h, xo, yo = source['bbx']
            bitmap = ebdt_bitmap_format_2(None, None)
            metrics = SmallGlyphMetrics()
            metrics.height = h
            metrics.width = w
            metrics.BearingX = xo
            metrics.BearingY = yo + h
            metrics.Advance = source['advance']
            bitmap.metrics = metrics
            bitmap.imageData = packed_image(source)
            bitmaps[name] = bitmap
            subtable.names.append(name)
        strike.indexSubTables.append(subtable)
        eblc.strikes.append(strike)
        ebdt.strikeData.append(bitmaps)
    font['EBLC'] = eblc
    font['EBDT'] = ebdt
    temp = output_path.with_name(output_path.name + '.tmp')
    font.save(temp)
    os.replace(temp, output_path)


def main():
    src = ROOT / 'src'
    for stem in ('GlowSongBitmap', 'GlowSongGBBitmap'):
        target = ROOT / f'{stem}.otb'
        rebuild(target, src, target)
        print(target.name)


if __name__ == '__main__':
    main()

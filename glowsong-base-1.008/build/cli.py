"""Build GlowSong's outline fonts.

    python -m build.cli                       # slim, full, ext_a
    python -m build.cli slim                  # GB2312 outline only
    python -m build.cli full --fontforge --hinting

Products are written to glowsong-base-1.008/out/. FontForge simplification and
Chlorophytum/ttfautohint hinting are opt-in. A requested step whose tools are
absent stops the build with an error; only an option left off is skipped.
"""
import argparse
import sys
import time
from pathlib import Path

from build import charset, ffsimplify, hint, metrics, mono, vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
WORK = ROOT / "work"

TARGETS = {
    "slim": ("GlowSongGBBase-Regular.ttf", charset.slim, metrics.SLIM_PROP),
    "full": ("GlowSongBase-Regular.ttf", charset.full, metrics.FULL_PROP),
    "ext_a": ("GlowSongExtA-Regular.ttf", charset.ext_a, metrics.EXT_A),
}
ALIASES = {"gb2312": "slim", "gbk": "full", "exta": "ext_a"}
DEFAULT_TARGETS = ("slim", "full", "ext_a")


def build_target(name: str, src: vector.SourceSet, *,
                 use_fontforge: bool = True,
                 use_hinting: bool = True) -> tuple[Path, int]:
    if use_fontforge and not ffsimplify.available():
        raise RuntimeError("--fontforge requested, but FontForge or the rasteriser is unavailable")
    if use_hinting and not hint.available():
        raise RuntimeError("--hinting requested, but Chlorophytum is unavailable")
    filename, codepoints, spec = TARGETS[name]
    workdir = WORK / f"build_{name}"
    font = vector.build(src, codepoints(), family=spec.family_en,
                        style=spec.style, progress=True)

    if use_fontforge:
        replaced = ffsimplify.simplify(font, workdir=workdir)
        print(f"  fontforge simplified {replaced} glyphs", flush=True)
    else:
        ffsimplify.clear_overlap_flags(font)

    mono.fit_ascii(font)
    vector.refit_full_width(font, src)

    if use_hinting:
        font = hint.apply(font, workdir=workdir)
    metrics.apply(font, spec)

    out = OUT / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    font.save(str(out))
    return out, out.stat().st_size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build GlowSong outline fonts")
    parser.add_argument(
        "targets", nargs="*",
        help="products to build: slim (gb2312), full (gbk), ext_a; "
             f"omit for {' '.join(DEFAULT_TARGETS)}")
    parser.add_argument("--fontforge", action="store_true",
                        help="run FontForge simplification (slow)")
    parser.add_argument("--hinting", action="store_true",
                        help="run Chlorophytum/ttfautohint hinting (slow)")
    args = parser.parse_args(argv)

    names = []
    for requested in args.targets or DEFAULT_TARGETS:
        name = ALIASES.get(requested, requested)
        if name not in TARGETS:
            parser.error(f"unknown target {requested!r}; choose from "
                         f"{list(TARGETS)} (aliases: {list(ALIASES)})")
        if name not in names:
            names.append(name)

    started = time.time()
    try:
        src = vector.open_sources()
        print(f"building {len(names)} product(s)", flush=True)
        for name in names:
            target_started = time.time()
            out, size = build_target(
                name, src, use_fontforge=args.fontforge,
                use_hinting=args.hinting)
            print(f"  {out.name:28s} {size / 1048576:5.2f} MB  "
                  f"({time.time() - target_started:.0f}s)", flush=True)
    except FileNotFoundError as exc:
        parser.exit(1, f"error: {exc}\n"
                       "the source archives may be missing; "
                       "run: python -m build.fetch_sources\n")
    except (RuntimeError, ValueError) as exc:
        parser.exit(1, f"error: {exc}\n")
    print(f"total {time.time() - started:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

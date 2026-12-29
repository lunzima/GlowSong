"""Download the source archives that `build.sources` expects.

    python -m build.fetch_sources
    python -m build.fetch_sources wqy liberation

Every URL below was fetched successfully on 2026-12-27 (HTTP 200, complete
body); SHA-256 is checked before an archive takes its final name. Existing
archives are only accepted when their hash matches and are never overwritten.

Source Han Serif is pinned to release 2.003R. WenQuanYi is 1.0.0-RC1, the
current SourceForge release; its archive keeps the module's expected filename
because `build.sources` reads that path. The X.org misc package is not needed
by the outline build, only by the bitmap exploration script that `build.sources`
keeps its constants for.
"""
import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

from build import sources

USER_AGENT = "GlowSong-fetch-sources/1.0"

DOWNLOADS = {
    "wqy": (
        sources.WQY_TAR,
        "https://sourceforge.net/projects/wqy/files/wqy-bitmapfont/"
        "1.0.0-RC1/wqy-bitmapsong-bdf-1.0.0-RC1.tar.gz/download",
        "af655fedfb490aabbb8ce73602a08a6a847fafc78dc363ff3901aa6c3384ca5d",
    ),
    "shs": (
        sources.SHS_ZIP,
        "https://github.com/adobe-fonts/source-han-serif/releases/download/"
        "2.003R/09_SourceHanSerifSC.zip",
        "8f633642eedf9bf23ab3336faa3d03ce1b56c14d654cd25752bc829c05f79f0d",
    ),
    "liberation": (
        sources.LIBERATION_TAR,
        "https://github.com/liberationfonts/liberation-fonts/files/"
        "7261482/liberation-fonts-ttf-2.1.5.tar.gz",
        "7191c669bf38899f73a2094ed00f7b800553364f90e2637010a69c0e268f25d0",
    ),
    "xorg": (
        sources.XORG_PACKAGES["misc"],
        "https://www.x.org/releases/individual/font/"
        "font-misc-misc-1.1.3.tar.xz",
        "79abe361f58bb21ade9f565898e486300ce1cc621d5285bec26e14b6a8618fed",
    ),
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch(name: str) -> Path:
    target, url, expected = DOWNLOADS[name]
    if target.exists():
        actual = _sha256(target)
        if actual != expected:
            raise ValueError(f"{target} has SHA-256 {actual}, expected {expected}")
        print(f"{target.name}: present, SHA-256 ok")
        return target

    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=180) as response, \
                temporary.open("wb") as output:
            while True:
                block = response.read(1 << 20)
                if not block:
                    break
                output.write(block)
        actual = _sha256(temporary)
        if actual != expected:
            raise ValueError(f"{url} gave SHA-256 {actual}, expected {expected}")
        temporary.replace(target)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    print(f"{target.name}: downloaded, {target.stat().st_size} bytes, SHA-256 ok")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download source font archives")
    parser.add_argument("names", nargs="*", choices=list(DOWNLOADS),
                        help=f"archives to fetch; omit for {' '.join(DOWNLOADS)}")
    args = parser.parse_args(argv)
    for name in args.names or DOWNLOADS:
        fetch(name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

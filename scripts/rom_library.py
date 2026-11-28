import os
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


ROOT = Path(__file__).resolve().parent.parent
PLATFORMS = {
    "gb": frozenset({".gb", ".zip"}),
    "gbc": frozenset({".gbc", ".zip"}),
    "gba": frozenset({".gba", ".zip"}),
    "nes": frozenset({".nes", ".unf", ".unif", ".zip"}),
    "snes": frozenset({".sfc", ".smc", ".zip"}),
    "pcengine": frozenset({".pce", ".zip"}),
    "psp": frozenset({".iso", ".cso", ".chd", ".pbp"}),
}
ASSET_DIRS = {"images", "img", "image", "media", "videos", "previews", "ppsspp"}
COVER_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")


@dataclass(frozen=True)
class Metadata:
    title: str = ""
    cover: Optional[Path] = None


def raise_walk_error(error):
    raise error


def games_in(folder, platform):
    paths = []
    for directory, dirs, files in os.walk(folder, onerror=raise_walk_error):
        dirs[:] = [
            name for name in dirs
            if not name.startswith(".") and name.casefold() not in ASSET_DIRS
        ]
        for name in files:
            path = Path(directory) / name
            if (
                not name.startswith(".")
                and path.suffix.lower() in PLATFORMS[platform]
                and not path.is_symlink()
                and path.is_file()
            ):
                paths.append(path.relative_to(folder))
    return sorted(paths, key=lambda path: (path.as_posix().casefold(), path.as_posix()))


def local_file(folder, value):
    if not value:
        return None
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        return None
    candidate = folder / relative
    if candidate.resolve() == candidate and candidate.is_file():
        return relative
    return None


def read_metadata(folder):
    index = folder / "gamelist.xml"
    if index.is_symlink() or not index.is_file():
        return {}
    try:
        listing = ET.parse(index).getroot()
    except ET.ParseError as error:
        print(f"{index}: skipping metadata ({error})", file=sys.stderr)
        return {}
    metadata = {}
    for game in listing.findall("game"):
        relative = local_file(folder, game.findtext("path"))
        if relative is None or relative in metadata:
            continue
        cover = None
        for tag in ("image", "thumbnail"):
            candidate = local_file(folder, game.findtext(tag, "").strip())
            if candidate is not None and candidate.suffix.lower() in COVER_SUFFIXES:
                cover = candidate
                break
        metadata[relative] = Metadata(game.findtext("name", "").strip(), cover)
    return metadata


def cover_for(folder, game, metadata):
    if metadata.cover:
        return metadata.cover
    for base in (
        Path("media/covers") / game,
        Path("images") / game.parent / game.stem,
        Path("img") / game.parent / game.stem,
        Path("image") / game.parent / game.stem,
    ):
        for suffix in COVER_SUFFIXES:
            cover = local_file(folder, str(base) + suffix)
            if cover is not None:
                return cover
    return None


def build_index(folder, platform, metadata):
    listing = ET.Element("gameList")
    for path in games_in(folder, platform):
        info = metadata.get(path, Metadata())
        game = ET.SubElement(listing, "game")
        ET.SubElement(game, "path").text = "./" + path.as_posix()
        title = path.stem
        if platform == "psp" and path.name.casefold() == "eboot.pbp" and path.parent != Path("."):
            title = path.parent.name
        ET.SubElement(game, "name").text = info.title or title
        cover = cover_for(folder, path, info)
        if cover:
            ET.SubElement(game, "image").text = "./" + cover.as_posix()
    ET.indent(listing, space="  ")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=folder, prefix=".gamelist-", delete=False) as output:
            temporary = Path(output.name)
            ET.ElementTree(listing).write(output, encoding="utf-8", xml_declaration=True)
            output.write(b"\n")
        temporary.replace(folder / "gamelist.xml")
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)
    return len(listing)


def library_folder(platform):
    folder = ROOT / "games" / platform
    if folder.resolve() != folder:
        raise ValueError(f"library folder must be inside the repo without symlinks: {folder}")
    return folder

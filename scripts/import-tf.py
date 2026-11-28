import argparse
import shutil
import unicodedata
from pathlib import Path
from sys import exit

from rom_library import (
    PLATFORMS, ROOT, Metadata, build_index, cover_for, games_in, library_folder, read_metadata,
)


ALIASES = {"famicom": "nes", "sfc": "snes", "tg16": "pcengine", "turbografx": "pcengine"}
SOURCE_PLATFORMS = {**{name: name for name in PLATFORMS}, **ALIASES}


def source_folders(mount):
    for root in (mount, mount / "roms"):
        if not root.is_dir() or root.is_symlink():
            continue
        folders = {}
        for folder in sorted(root.iterdir()):
            platform = SOURCE_PLATFORMS.get(folder.name.casefold())
            if platform and folder.is_dir() and not folder.is_symlink():
                folders[folder] = platform
        if folders:
            return folders
    raise ValueError(f"no supported platform folders in {mount} or {mount / 'roms'}")


def copy_new(source, target, dry_run):
    if target.resolve() != target:
        raise ValueError(f"destination contains a symlink: {target}")
    if target.exists():
        return False
    if dry_run:
        return True
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        output = target.open("xb")
    except FileExistsError:
        return False
    try:
        with output, source.open("rb") as data:
            shutil.copyfileobj(data, output)
    except BaseException:
        target.unlink()
        raise
    return True


def import_card(mount, dry_run):
    if mount == ROOT or mount.is_relative_to(ROOT) or ROOT.is_relative_to(mount):
        raise ValueError("select a card or source folder outside the target library")
    imported = {}
    planned = set()
    for source, platform in source_folders(mount).items():
        destination = library_folder(platform)
        source_metadata = read_metadata(source)
        if platform not in imported:
            imported[platform] = read_metadata(destination)
        target_metadata = imported[platform]
        copied = skipped = covers = 0
        for game in games_in(source, platform):
            target = destination / game
            key = (platform, unicodedata.normalize("NFC", game.as_posix()).casefold())
            if key in planned or not copy_new(source / game, target, dry_run):
                print(f"Skip existing game {source.name}/{game} → games/{platform}/{game}")
                skipped += 1
                continue
            planned.add(key)
            copied += 1
            info = source_metadata.get(game, Metadata())
            cover = cover_for(source, game, info)
            target_cover = None
            if cover:
                target_cover = Path("media/covers") / game.parent / (game.name + cover.suffix.lower())
                if copy_new(source / cover, destination / target_cover, dry_run):
                    covers += 1
            target_metadata[game] = Metadata(info.title, target_cover)
        action = "would copy" if dry_run else "copied"
        print(f"{source.name} → {platform}  {action} {copied} games and {covers} covers, skipped {skipped} existing")
    if not dry_run:
        for platform, metadata in imported.items():
            folder = library_folder(platform)
            folder.mkdir(parents=True, exist_ok=True)
            count = build_index(folder, platform, metadata)
            print(f"games/{platform}/gamelist.xml  {count} games")


def main():
    parser = argparse.ArgumentParser(description="Copy games from an ArkOS TF card into the Gizlet library.")
    parser.add_argument("mount", type=Path, help="Path to the mounted game partition.")
    parser.add_argument("--dry-run", action="store_true", help="Preview the import without writing files.")
    args = parser.parse_args()
    try:
        import_card(args.mount.expanduser().resolve(strict=True), args.dry_run)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    exit(main())

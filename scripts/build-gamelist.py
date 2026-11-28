import argparse
from sys import exit

from rom_library import PLATFORMS, build_index, library_folder, read_metadata


def main():
    parser = argparse.ArgumentParser(description="Rebuild Gizlet game lists from files on disk.")
    parser.add_argument("--platform", choices=PLATFORMS, help="Build only this platform.")
    args = parser.parse_args()
    try:
        for platform in [args.platform] if args.platform else PLATFORMS:
            folder = library_folder(platform)
            folder.mkdir(parents=True, exist_ok=True)
            count = build_index(folder, platform, read_metadata(folder))
            print(f"games/{platform}/gamelist.xml  {count} games")
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    exit(main())

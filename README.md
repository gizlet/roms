# Gizlet ROM Library

An empty game-library template for Gizlet Emulation Center.

## Quick start

Use Python 3.9 or newer. If you already have a checkout, run the commands
from its root directory.

```sh
git clone https://github.com/gizlet/roms.git
cd roms
```

### Import a TF card

Replace `/Volumes/EASYROMS` with the path to your mounted game partition.
Preview what the importer will copy.

```sh
python3 scripts/import-tf.py /Volumes/EASYROMS --dry-run
```

Import the files and generate the game lists.

```sh
python3 scripts/import-tf.py /Volumes/EASYROMS
```

### Add games by hand

Copy your ROMs into the matching `games/<platform>/` folders, then generate
or refresh the game lists.

```sh
python3 scripts/build-gamelist.py
```

In Emulation Center, set **Games** to the `games/` directory.

## Directory layout

| Directory | Contents |
| --- | --- |
| `games/gb/` | Game Boy (`.gb`, `.zip`) |
| `games/gbc/` | Game Boy Color (`.gbc`, `.zip`) |
| `games/gba/` | Game Boy Advance (`.gba`, `.zip`) |
| `games/nes/` | NES / Famicom (`.nes`, `.unf`, `.unif`, `.zip`) |
| `games/snes/` | SNES / Super Famicom (`.sfc`, `.smc`, `.zip`) |
| `games/pcengine/` | PC Engine / TurboGrafx-16 cartridges (`.pce`, `.zip`) |
| `games/psp/` | PSP (`.iso`, `.cso`, `.chd`, `.pbp`) |
| `bios/` | Optional local BIOS staging. Copy any required BIOS to the emulator's system directory. |

Game directories can contain subfolders. Use one game per ZIP. Keep PSP
`EBOOT.PBP` files in their game folders so the folder name can serve as the title.
Keep emulator saves in the emulator's save directory.

## Game lists and covers

Each platform gets a `gamelist.xml` built from the game files on disk. The
script matches the extensions in the table, ignores hidden files and
artwork directories, and drops entries for files that are missing. When an
existing list contains an entry for a game, the script keeps its title and
local cover. Otherwise it uses the filename and looks for a matching cover.
To rebuild just one platform, run `python3 scripts/build-gamelist.py --platform psp`.

For `games/gba/Homebrew/Sample.gba`, put its cover in
`games/gba/media/covers/Homebrew/Sample.gba.png`. JPEG and WebP are also
supported. The generated list uses paths relative to the platform directory.

```xml
<gameList>
  <game>
    <path>./Homebrew/Sample.gba</path>
    <name>Sample</name>
    <image>./media/covers/Homebrew/Sample.gba.png</image>
  </game>
</gameList>
```

## TF card import details

The importer accepts the mounted ArkOS `EASYROMS` game partition or a mount
containing a `roms/` directory.

The importer copies games for the platforms above, preserves subfolders, and
uses the card's `gamelist.xml` to carry over titles and matching local covers.
It maps `famicom` to `nes`, `sfc` to `snes`, and `tg16` or `turbografx` to
`pcengine`. It reports and skips existing game paths and duplicate paths in
one import, including duplicates that differ only by case. It rebuilds the
lists for the platforms found on the card. The card is read-only to the
importer. Add BIOS and saves manually if needed.

Git tracks the template, scripts, and `.gitkeep` placeholders. Games, BIOS,
artwork, saves, and generated lists are ignored.

## License

The [MIT License](LICENSE) covers the directory template, documentation and scripts. ROMs, BIOS files and artwork you add retain their own licensing terms.

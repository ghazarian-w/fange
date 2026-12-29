# Fange — Favorites Are Not Good Enough

**Fange** is a lightweight suite of command-line tools for managing multi-level music ratings (`0`–`4`) directly inside audio file metadata (`FANGE_*` tags) and keeping M3U playlists in sync with your library.

> Formerly known as `mylib` / `sortaudacious.sh`.

## Project Layout

```
.
├── bin/               # Executable fange-* commands
├── lib/
│   └── fange_tagio.py # Shared audio tag reading/writing library (mutagen)
├── legacy/            # Archived personal scripts kept for reference
├── install.sh         # Installer (symlinks or copies into PREFIX/bin)
├── Makefile           # Convenience targets (install, uninstall, check)
├── requirements.txt   # Python dependencies (mutagen)
└── LICENSE
```

## Requirements

- Bash 4+
- Python 3.9+
- [`mutagen`](https://mutagen.readthedocs.io/) (`python3 -m pip install -r requirements.txt`)

## Installation

By default, `install.sh` symlinks all `fange-*` commands into `~/.local/bin`:

```bash
./install.sh
```

Or using `make`:

```bash
make install          # symlink into ~/.local/bin
make install-copy     # copy scripts + lib/ into ~/.local
make PREFIX=/usr/local install-copy
make uninstall
```

Ensure `~/.local/bin` (or your chosen `$PREFIX/bin`) is on your `PATH`.

## Commands

| Command | Description |
| --- | --- |
| `fange-tag` | Low-level `get`, `set`, and `unset` for embedded `FANGE_*` metadata tags |
| `fange-rate` | Rate a track (`0`–`4`), stamp `FANGE_EVALUATED_DATE`, and update playlists |
| `fange-unsort` | Remove `FANGE_LEVEL` from every track listed in an `.m3u` playlist |
| `fange-rebuild` | Rebuild M3U playlists from embedded `FANGE_*` metadata in a music directory |
| `fange-identify` | Assign persistent `FANGE_ID` UUIDs to audio files missing one |
| `fange-audit` | Read-only inspection and validation of embedded `FANGE_*` metadata |
| `fange-enrich` | Bulk-apply metadata (e.g. evaluation dates, vocal scores) from CSV/options |
| `fange-migrate` | Migrate playlist-based ratings into embedded `FANGE_LEVEL` tags |
| `fange-migrate-tags` | Fast parallel migration of embedded `MYLIB_*` tags to `FANGE_*` (`--jobs`, `--dry-run`/`--apply`, `--delete-old`) |
| `fange-repair` | Repair and reconcile library metadata issues |
| `fange-sanitize` | Strip `FANGE_*` metadata from disposable copies of music files |
| `fange-quodlibet` | Quod Libet front-end: rate/favourite/delete the playing song and advance (replaces the legacy Audacious script) |

Run any command with `--help` for detailed usage.

## Configuration

Paths are never hardcoded. Set them in `~/.config/fange/config` (see
`config/fange.conf.example`), via the environment, or via CLI arguments.
Environment variables take precedence over the config file. Key variables:
`FANGE_PLAYLIST_DIR`, `FANGE_MUSIC_DIR`, `FANGE_BACKUP_DIR`,
`FANGE_STATE_DIR`, `FANGE_FAVORITES_PLAYLIST`, `FANGE_MIN_PLAY_SECONDS`,
`FANGE_SORTED_CREDIT_SECONDS`, `FANGE_SORTED_TIME_FILE`.

## Player front-ends

- `legacy/Audacious.sh` — the original Audacious hotkey/dialog script,
  archived verbatim (only `mylib-rate` → `fange-rate` and the `MYLIB:`
  notification prefix were renamed). Kept for reference; not installed.
- `fange-quodlibet` — the from-scratch Quod Libet equivalent:
  `fange-quodlibet` opens the Zenity rating dialog, `-0`…`-4` rates via
  `fange-rate` and advances, `-F` favourites (M3U), `-D` trashes,
  `-C` records the current song. Quod Libet has no numbered playlists
  or delete-by-position, so advancing is `--unqueue` + `--next`.

## Metadata Tags

Fange stores personal metadata in standard custom tags prefixed with `FANGE_`:

- `FANGE_ID` — persistent UUID identifying a track
- `FANGE_LEVEL` — integer rating from `0` to `4`
- `FANGE_EVALUATED_DATE` — ISO date (`YYYY-MM-DD`) when the track was last rated
- `FANGE_VOCAL_*` — optional vocal classification metadata used by `fange-enrich`

> If you have existing files tagged with the old `MYLIB_*` prefix, `fange-migrate` can be used as the starting point for migrating ratings into `FANGE_*`.

## License

See [LICENSE](LICENSE).

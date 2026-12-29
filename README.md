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
- Python GTK bindings (GTK 4 preferred, GTK 3 fallback) — only for the `fange-quodlibet` dialog mode: Debian/Ubuntu `python3-gi gir1.2-gtk-3.0`, Arch `python-gobject gtk4`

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
| `fange-dialog` | GTK rating dialog used by `fange-quodlibet` dialog mode (Niveau/Voix/Énergie radio groups; usually not run directly) |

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
- `fange-quodlibet` — the from-scratch Quod Libet equivalent, with the
  two original sorting workflows:
  - *Dialog (song-end) mode* (`fange-quodlibet`, or `--dialog [--target FILE]`
    for a song-ended plugin/hook): the GTK `fange-dialog` window with the
    target file pinned and shown, only one dialog at a time, and **no**
    minimum-played guard — the song has just ended, so it has been heard
    in full. It has independent radio groups — *Niveau* (`—`, `0`–`4`),
    *Voix* (`—`, Oui, Non), *Énergie* (`—`, Basse, Moyenne, Haute) —
    with single-key shortcuts (`0`–`4`, `o`/`n`, `b`/`m`/`h`, Enter to
    save, Esc to ignore) that move the visible radio buttons, plus
    Supprimer / Restaurer dernier / Réécouter buttons. Existing tag
    values are preselected (keyboard focus lands on the first one).
    `—` means
    "leave that metadata untouched". Saving with a level sorts the
    song (Voix/Énergie are written via `fange-tag` to
    `FANGE_VOCAL_BOOL`/`FANGE_ENERGY` first); saving with the level
    left at `—` is tags-only: only Voix/Énergie change, `FANGE_LEVEL`
    is untouched and the song is not sorted (it stays queued).
    *Réécouter* replays the pinned target song, even if Quod Libet
    has already advanced to the next one. If no dialog appears,
    `fange-quodlibet` now shows a critical notification and logs
    `DIALOG ERROR` to the action log — usually missing GTK bindings
    (`python3-gi gir1.2-gtk-3.0`) or a stale `--copy` install made
    before `fange-dialog` existed (re-run `./install.sh`).
  - *Hotkey mode* (`-0`…`-4`, `-F`, `-D`, `-K`, `-C`): applies at any
    moment to the currently playing song, so the guard **does**
    apply — actions are ignored until a song has played
    `FANGE_MIN_PLAY_SECONDS` (default 5), so a shortcut pressed just
    after the track changed cannot rate the next song by accident.
  Sorted songs are unqueued (`--unqueue`), so they cannot come up
  again in the sorting session; level playlists are regenerated
  from tags with `fange-rebuild`. `--restore-last` enqueues the
  last sorted song again so it can be re-heard and re-sorted. Every
  sorted song bumps the counter and credits sorting time
  (`FANGE_SORTED_CREDIT_SECONDS` → `FANGE_SORTED_TIME_FILE`, the
  file the leisure-time counter reads).

## Metadata Tags

Fange stores personal metadata in standard custom tags prefixed with `FANGE_`:

- `FANGE_ID` — persistent UUID identifying a track
- `FANGE_LEVEL` — integer rating from `0` to `4`
- `FANGE_EVALUATED_DATE` — ISO date (`YYYY-MM-DD`) when the track was last rated
- `FANGE_VOCAL_*` — optional vocal classification metadata used by `fange-enrich`
- `FANGE_VOCAL_BOOL` — definitive voice decision (`true`/`false`), set from the dialog's *Voix* group
- `FANGE_ENERGY` — energy classification (`low`/`medium`/`high`), set from the dialog's *Énergie* group

> If you have existing files tagged with the old `MYLIB_*` prefix, `fange-migrate` can be used as the starting point for migrating ratings into `FANGE_*`.

## License

See [LICENSE](LICENSE).

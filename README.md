# Fange — Favorites Are Not Good Enough

**Fange** is a lightweight suite of command-line tools for managing multi-level music ratings (`0`–`4`) directly inside audio file metadata (`FANGE_*` tags) and keeping M3U playlists in sync with your library.

> Formerly `sortaudacious.sh`.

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
- Python GTK bindings (GTK 4 preferred, GTK 3 fallback) — only for the `fange-sort` dialog mode: Debian/Ubuntu `python3-gi gir1.2-gtk-3.0`, Arch `python-gobject gtk4`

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
| `fange-rebuild` | Rebuild M3U playlists from embedded `FANGE_*` metadata in a music directory; optionally imports them all into Audacious or Quod Libet (`--import-to`, or an interactive prompt after the rebuild) |
| `fange-identify` | Assign persistent `FANGE_ID` UUIDs to audio files missing one |
| `fange-audit` | Read-only inspection and validation of embedded `FANGE_*` metadata |
| `fange-enrich` | Bulk-apply metadata (e.g. evaluation dates, vocal scores) from CSV/options |
| `fange-essentia` | Automatic energy/mood/voice measurement with Essentia (optional, CPU-only, self-setting-up): energy from maximum loudness, mood/danceability/voice scores; cache-first by default (`--scan` discovers new files), resumable across sessions |
| `fange-repair` | Repair and reconcile library metadata issues |
| `fange-sanitize` | Strip `FANGE_*` metadata from disposable copies of music files |
| `fange-sort` | Player-independent front-end (Quod Libet + Audacious, one shortcut set): rate/delete the playing song and advance (replaces the legacy Audacious script) |
| `fange-quodlibet` | Compatibility shim forcing the Quod Libet backend of `fange-sort` (keeps existing plugins/xbindkeys entries working) |
| `fange-dialog` | GTK rating dialog used by `fange-sort` dialog mode (Niveau/Voix/Énergie radio groups; usually not run directly) |

Run any command with `--help` for detailed usage.

## Configuration

Paths are never hardcoded. Set them in `~/.config/fange/config` (see
`config/fange.conf.example`), via the environment, or via CLI arguments.
Environment variables take precedence over the config file. Key variables:
`FANGE_PLAYLIST_DIR`, `FANGE_MUSIC_DIR`, `FANGE_BACKUP_DIR`,
`FANGE_STATE_DIR`, `FANGE_MIN_PLAY_SECONDS`,
`FANGE_SORTED_CREDIT_SECONDS`, `FANGE_REBUILD_IMPORT_TO`.

## Documentation

- [Fange Manual](docs/MANUAL.md) — installation, configuration,
  tag/playlist model, per-command reference, workflows and
  troubleshooting.
- [Playlist Recipe Book](docs/RECIPES.md) — the `fange-rebuild`
  query language and extensive copy-paste playlist recipes.

## Player front-ends

- `legacy/` — archived, not installed: `Audacious.sh` (the original
  Audacious hotkey/dialog script, kept verbatim except renamed to call
  Fange), `SharedFunctions`, and the one-time migration tools
  `fange-migrate` / `fange-migrate-tags` (migration completed; kept
  only for reference).
- `fange-sort` — one player-independent script (Quod Libet via its CLI,
  Audacious via `audtool`) with the two original sorting workflows and
  a single shortcut set for both players. The player is chosen by, in
  order: a leading `--from-quodlibet` / `--from-audacious` argument
  (song-end hooks always pass this, so no detection is needed then),
  `FANGE_PLAYER`, or auto-detection (probes both players; if both are
  running, whichever is playing wins). Existing xbindkeys entries can
  simply point at `fange-sort` with the same flags — or keep calling
  `fange-quodlibet`, the compatibility shim that forces Quod Libet.
  - *Dialog (song-end) mode* (`fange-sort`, or `--dialog [--target FILE]`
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
    *Réécouter* replays the pinned target song, even if the player
    has already advanced to the next one. If no dialog appears,
    `fange-sort` shows a critical notification and logs
    `DIALOG ERROR` to the action log — usually missing GTK bindings
    (`python3-gi gir1.2-gtk-3.0`) or a stale `--copy` install made
    before `fange-dialog` existed (re-run `./install.sh`).
    Song-end hook commands:
    - Quod Libet (song-ended plugin): `fange-sort --from-quodlibet --dialog --target <ended-file>`
      (plugins still calling `fange-quodlibet` keep working via the shim)
    - Audacious: enable the *Song Change* plugin (Preferences → Plugins →
      General) and put
      `fange-sort --from-audacious --dialog --song-ended`
      in *Command to run when Audacious starts a new song* (the field
      the legacy script used). At that point Audacious has already
      advanced to the next song, so `--song-ended` first goes back one
      song (`--playlist-reverse`, the legacy trick): the ended song
      becomes current again, loops while the dialog is open, and is
      pinned as the target. **Repeat-one must be OFF in Audacious** —
      with it, Audacious considers the song as never ending and no
      new-song event fires at all. (The *toward the end of a song*
      field also works with `--target "%f"`; no reverse happens then,
      and `file://` URIs returned by Audacious are normalized.)
  - *Hotkey mode* (`-0`…`-4`, `-D`): applies at any
    moment to the currently playing song, so the guard **does**
    apply — actions are ignored until a song has played
    `FANGE_MIN_PLAY_SECONDS` (default 5), so a shortcut pressed just
    after the track changed cannot rate the next song by accident.
  Sorted songs are removed from the evaluation queue/playlist
  (Quod Libet `--unqueue`, Audacious playlist delete), so they
  cannot come up again in the sorting session; level playlists
  are regenerated from tags with `fange-rebuild` (which can also
  import them into either player right away). `--restore-last`
  puts the last sorted song back and plays it, so it can be
  re-heard and re-sorted. Every
  sorted/deleted song credits sorting time via
  `timer add-seconds` (`FANGE_SORTED_CREDIT_SECONDS`, defined
  as 30 seconds per song in the config), which maintains the
  leisure timer.

## Metadata Tags

Fange stores personal metadata in standard custom tags prefixed with `FANGE_`:

- `FANGE_ID` — persistent UUID identifying a track
- `FANGE_LEVEL` — integer rating from `0` to `4`
- `FANGE_EVALUATED_DATE` — ISO date (`YYYY-MM-DD`) when the track was last rated
- `FANGE_VOCAL_*` — optional vocal classification metadata used by `fange-enrich`
- `FANGE_VOCAL_BOOL` — definitive voice decision (`true`/`false`), set from the dialog's *Voix* group
- `FANGE_ENERGY` — energy classification (`low`/`medium`/`high`), set from the dialog's *Énergie* group

## License

See [LICENSE](LICENSE).

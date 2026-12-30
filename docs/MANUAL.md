# Fange Manual

Fange is a set of small utilities for identifying, evaluating,
classifying and maintaining a locally owned music collection.
Personal metadata lives inside the audio files; M3U playlists are
generated from it and can be rebuilt at any time.

For playlist queries and ready-made selections, see the
[Playlist Recipe Book](RECIPES.md). For hook setup and player
details, run `fange-sort --help`.

---

# 1. Core idea

- The embedded `FANGE_*` tags are authoritative. File locations
  are incidental: move files freely, then rebuild the playlists.
- Generated playlists are disposable. Deleting them loses nothing.
- An absent tag means "unknown" — it is different from `0` or
  `false`.
- Automatic analysis (`FANGE_VOCAL_SCORE`, `FANGE_VOCAL_AUTO_CLASS`,
  …) is evidence. The definitive tags (`FANGE_LEVEL`,
  `FANGE_VOCAL_BOOL`, …) are your judgment.
- `FANGE_ID` (a UUID) identifies one library item, even after the
  file moves. Two identical recordings still get separate UUIDs.

Nothing here is automatically kept in sync: playlists already
loaded in a player keep referring to old paths. Rebuild playlists after reorganizing the collection.

# 2. Installation and configuration

## Dependencies

GNU/Linux with Bash, GNU coreutils, findutils, Python 3 and
Mutagen. `ffmpeg`/`ffprobe` are only needed by `fange-repair`;
the GTK dialog (`fange-dialog`) needs Python GObject bindings.
`fange-essentia` optionally uses Essentia (see section 5.8b).

```bash
# Arch Linux
sudo pacman -S bash coreutils findutils util-linux gawk \
    python python-mutagen ffmpeg python-gobject gtk4 \
    libnotify glib2 fortune-mod

# Debian / Ubuntu
sudo apt install bash coreutils findutils util-linux mawk \
    python3 python3-venv python3-mutagen ffmpeg python3-gi \
    gir1.2-gtk-3.0 libnotify-bin libglib2.0-bin fortune-mod
```

What each extra package provides:

- `libnotify` / `libnotify-bin`: `notify-send`, used by `fange-sort`
  for on-screen messages (without it, messages go to stderr).
- `glib2` / `libglib2.0-bin`: `gio`, used by `fange-sort -D` to
  trash the song. Deleting fails without it.
- `fortune-mod`: optional, adds quotes to the dialog.
- `python3-venv` (Debian/Ubuntu only): the managed Essentia
  virtualenv cannot be created without it. Arch's `python` package
  includes `venv`.

One player is needed for sorting: Audacious (`audtool`) and/or
Quod Libet.

## Install

```bash
cd ~/fange                      # your clone of this repository
./install.sh --prefix ~/bin    # default prefix is ~/.local
export PATH="$HOME/bin:$PATH"
```

`--copy` instead of `--link` copies the scripts and library.

## Configuration

Copy the example config and edit it; positional arguments and
environment variables can override it:

```bash
mkdir -p ~/.config/fange
cp config/fange.conf.example ~/.config/fange/config
$EDITOR ~/.config/fange/config
```

The config is a plain file. Fange looks for it, in order, at:

1. `$FANGE_CONFIG` (an explicit path to the file)
2. `~/.config/fange/config`
3. `~/.config/fange/config/fange.conf` (also accepted)
4. `~/.config/fange/fange.conf` (also accepted)

`~/.config/fange/config` is a file despite the extensionless
name; the two `fange.conf` variants are accepted so a config
placed in a `config/` directory is not silently ignored.
Environment variables always take precedence over the file.

Key variables:

| Variable | Used by | Meaning |
|---|---|---|
| `FANGE_PLAYLIST_DIR` | `fange-sort`, `fange-rebuild` | Directory of the generated `.m3u` files. Required for `fange-rebuild`; optional for `fange-sort` (enables in-place playlist updates on rating) |
| `FANGE_MUSIC_DIR` | `fange-audit`, `fange-repair` | Default music library directory |
| `FANGE_BACKUP_DIR` | `fange-repair` | Where replaced originals are kept |
| `FANGE_PLAYER` | `fange-sort` | `quodlibet` or `audacious` (default: auto-detect) |
| `FANGE_REBUILD_IMPORT_TO` | `fange-rebuild` | `audacious`, `quodlibet`, or unset (ask interactively) |
| `FANGE_MIN_PLAY_SECONDS` | `fange-sort` | Hotkey guard: ignore actions until a song has played this long (default: 5) |

## Variables used in the examples

```bash
MUSIC="$HOME/Musique"
LISTS="$HOME/.local/share/fange/playlists"
mkdir -p "$LISTS"
export FANGE_PLAYLIST_DIR="$LISTS"

song="$HOME/Musique/Some Album/track.flac"   # any one audio file
```

# 3. Formats and tags

## Supported formats

Support depends on the actual container, not just the extension:

| Extension | Metadata storage |
|---|---|
| `.mp3` | ID3v2 `TXXX` frames |
| `.flac`, `.ogg`, `.oga`, `.opus` | Vorbis comments |
| `.m4a` | MP4 freeform atoms |

Inventory-only formats (`.wav .aif .aiff .ape .wv .aac .wma`)
appear in `Level_0.m3u` only; they take no part in ratings or
custom queries. `fange-repair` can convert some of them.

Limitations: CUE sheets are not split into tracks automatically;
filenames containing CR/LF cannot be represented in the playlists
and are skipped by `fange-rebuild`; symbolic links are not
followed; hard-linked files are not rewritten by the tag backend.

## Defined fields

All personal fields match `FANGE_[A-Z][A-Z0-9_]*` and hold
nonempty, single-line strings. User-defined fields are allowed.

| Field | Meaning |
|---|---|
| `FANGE_ID` | UUIDv4 identifying this library item |
| `FANGE_LEVEL` | Rating `0`–`4` |
| `FANGE_EVALUATED_DATE` | `YYYY-MM-DD` of the last evaluation |
| `FANGE_VOCAL_BOOL` | Definitive understandable-voice decision (`true`/`false`) |
| `FANGE_VOCAL_SCORE`, `FANGE_VOCAL_P90_SCORE` | Automatic voice scores |
| `FANGE_VOCAL_SOURCE` | `original`, `vggish`, or `essentia` (automatic) |
| `FANGE_VOCAL_AUTO_CLASS` | `vocal`, `instrumental`, or `review` |
| `FANGE_GENDER_SCORE` | Automatic P(female) vocal-gender probability 0–1 (`fange-essentia`; vocal-classified tracks only) |
| `FANGE_GENDER_AUTO_CLASS` | `female`, `male`, or `review` (same band as voice) |
| `FANGE_MOOD` | Personal mood label, set manually (the dialog's Mood group); never written automatically |
| `FANGE_CONTEXT` | Personal listening-context labels — the one multi-valued field (the dialog's Context toggles); never written automatically |
| `FANGE_LANGUAGE` | Lyrics language, set manually (the dialog's Language group); never written automatically |
| `FANGE_ENERGY` | Energy label, e.g. `low` / `medium` / `high` |
| `FANGE_ENERGY_MAX_SCORE` | Measured maximum short-term loudness (LUFS) behind `FANGE_ENERGY` |
| `FANGE_MOOD_<MOOD>_SCORE`, `FANGE_DANCEABILITY_SCORE` | Automatic mood/danceability probabilities 0–1 (`fange-essentia`) |

Validation: `_BOOL` fields must be `true`/`false`, `_SCORE`
fields must be finite numbers, and `FANGE_EVALUATED_DATE` must
be an ISO date. Text comparisons are exact and case-sensitive —
pick one spelling (`melancholic`, not `Melancholic`) and keep it.

Automatic scores stay even when they disagree with your
`FANGE_VOCAL_BOOL`: a wordless choir can score high and still be
"no understandable voice".

# 4. Ratings and playlists

Ratings are cumulative: a Level 3 track is also in `Level_1`
and `Level_2`.

| Rating | In Unsorted | In Level_0 | Also in |
|---|---|---|---|
| absent | yes | yes | — |
| 0 | no | yes | — |
| 1 | no | yes | Level_1 |
| 2 | no | yes | Level_1–2 |
| 3 | no | yes | Level_1–3 |
| 4 | no | yes | Level_1–4 |

Standard playlists: `Level_0` (complete inventory), `Level_1`
to `Level_4` (at least that rating; `Level_4` is exactly 4),
and `Unsorted` (readable, supported, unrated — the evaluation
inbox). Level 0 is a definitive evaluation ("keep, for the
album"), not a backlog state. Unreadable or malformed files are
in `Level_0` but not in `Unsorted`; use `fange-audit` for exact
counts.

---

# 5. Command reference

## 5.1. `fange-sort` — everyday sorting

One front-end for Quod Libet and Audacious, with the same
shortcuts for both. Player choice: `--from-quodlibet` /
`--from-audacious` (song-end hooks always pass one) >
`FANGE_PLAYER` > auto-detection.

```bash
# Hotkeys: rate the currently playing song, remove it, advance
fange-sort -0
fange-sort -4
fange-sort -D                 # trash the file, then advance
fange-sort --restore-last     # put the last sorted song back and play it
fange-sort --replay           # restart the current song

# Song-end dialog (no minimum-played guard; target pinned):
fange-sort --from-quodlibet --dialog --target "$ended_file"
fange-sort --from-audacious --dialog --song-ended
```

- Hotkey mode ignores actions until the song has played
  `FANGE_MIN_PLAY_SECONDS` (default 5 s). Dialog mode has no
  guard — the song just ended. Only one dialog exists at a
  time; any new invocation dismisses a previous one.
- The dialog has five radio groups — *Level* `0`–`4`, *Voice*
  Yes/No (`o`/`n`), *Energy* Low/Medium/High (`b`/`m`/`h`),
  *Mood* (manual mood label: happy, sad, aggressive, relaxed,
  party, battle, goofy, imposing) and *Language* (manual lyrics
  language: en, fr, jp, ko, it, es, pt, de, nl, latin, null
  for purposely made-up words, dog for sung-by-dogs). Mood
  and Language are mouse/arrow keys only, no letter shortcuts.
  Each group has `—` = leave that tag untouched. Below them,
  *Context* toggles set the multi-valued `FANGE_CONTEXT`
  (work, public, exercise, relaxation, appreciation,
  reading, evening — check any combination; unchecking all
  and saving clears the field). Existing values are
  preselected, and keyboard focus always starts on *Level*,
  so the arrows adjust the level first. Saving with a level
  performs the full sort; saving with `—` only updates
  Voice/Energy/Mood/Language/Context. Enter saves, Esc
  ignores. Battle/goofy/imposing are manual-only: no mood,
  language or context label is ever derived from the scores.
- A sorted song is removed from the queue/playlist until
  `--restore-last`.
- Audacious song-end note: repeat-one must be **OFF**, or no
  song-end event ever fires. With `--song-ended` and no
  `--target`, the script goes back one song so the ended song
  loops while the dialog is open.
- Quod Libet song-end prompting comes from the bundled event
  plugin `plugins/quodlibet/fange_sort.py`: copy or symlink it
  into `~/.config/quodlibet/plugins/` and enable "Fange Sort
  (rate on song end)". When a track ends it launches the
  dialog mode above, pinned to that track. (Requires
  `fange-sort` on `PATH`, or set `FANGE_SORT_BIN`.)

## 5.2. `fange-tag` — single-file tag access

```bash
fange-tag get "$song" FANGE_LEVEL
fange-tag set "$song" FANGE_MOOD nostalgic FANGE_ENERGY low
fange-tag set "$song" --ensure-id FANGE_CONTEXT walking
fange-tag unset "$song" FANGE_MOOD
```

Exit statuses: `0` success, `2` validation/metadata error, `3`
field absent (`get`). It never updates playlists, never
re-encodes audio, and refuses to replace or remove an existing
`FANGE_ID`. A successful change may replace the file (new
inode) — that is normal. For ratings, prefer `fange-sort` over
setting `FANGE_LEVEL` directly.

Bulk mode (see also 5.8): files may come from `--playlist
M3U` or `--files-from LIST` (`-` = stdin, one path per line)
instead of positional arguments; `--jobs N`, `--dry-run` and
`--ensure-id` may appear before or after the operation, and
everything after `--` is keys/values. A key containing `*` is
a pattern expanded against the fields present on each file —
never removing `FANGE_ID`. Bulk runs print a one-line summary
on stderr and exit 2 if any file failed.

## 5.3. `fange-tag --ensure-id` — assign UUIDs

Whole-library stamping normally happens by itself:
`fange-repair --apply` and `fange-essentia --scan --apply`
stamp a fresh UUID on files missing a `FANGE_ID` during their
scan (dry runs only count them; existing UUIDs are always
preserved; `fange-audit` stays read-only and reports
duplicates afterwards).

For a one-off batch, stamp UUIDs with `fange-tag --ensure-id`.
It rides along with a real `set` (it is rejected for `get`,
and a `set` needs at least one key/value pair):

```bash
fange-tag --playlist "$LISTS/Unsorted.m3u" --dry-run     set --ensure-id -- FANGE_EVALUATED_DATE "$(date +%F)"
# drop --dry-run to write
```

Copying an identified file copies its UUID — run
`fange-audit` afterwards to catch duplicates.

## 5.4. Rating one track by hand

Prefer `fange-sort` (5.1): its hotkey/dialog modes write
`FANGE_LEVEL`, today's `FANGE_EVALUATED_DATE` and (if missing)
`FANGE_ID` in one protected write. When `FANGE_PLAYLIST_DIR` is
set, the six standard playlists are updated in place too; they
must already exist (run `fange-rebuild` first), and only the
standard playlists are updated — custom playlists need a
rebuild. Without `FANGE_PLAYLIST_DIR`, only the tags are
written and the playlists catch up at the next rebuild.
Silent on success; safe to retry.

Manual equivalent with `fange-tag` — tags only; the playlists
catch up at the next rebuild:

```bash
fange-tag set "$song" --ensure-id \
    FANGE_LEVEL 4 FANGE_EVALUATED_DATE "$(date +%F)"
fange-rebuild "$MUSIC" "$LISTS" --jobs 12
```

## 5.5. `fange-tag` — return tracks to the backlog

```bash
fange-tag --playlist "$LISTS/Reevaluate.m3u" unset FANGE_LEVEL
fange-rebuild "$MUSIC" "$LISTS" --jobs 12
```

Removes only `FANGE_LEVEL` from each listed track. The date,
UUID, voice/energy tags stay. (Returning tracks wholesale —
every Fange field except the protected `FANGE_ID` — is the
pattern form, see 5.10.)

## 5.6. `fange-rebuild` — regenerate playlists

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12

fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --import-to=audacious \
    --list ExcellentNoVoices \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_BOOL=false'
```

Always generates the six standard playlists, plus each
`--list`; unrequested custom playlists are left untouched (and
may go stale). Membership comes from the tags, never from
`FANGE_ID`. `--import-to` adds **all** generated playlists to
Audacious (new named tabs; Audacious must be running) or to
Quod Libet (native `.xspf` playlists; restart QL if it is
already running). Without the flag it asks interactively on a
terminal. See the Recipe Book for the query language.

Warning: the music directory defines the whole inventory of the
standard playlists. Scanning a subdirectory into the main
playlist directory replaces them with that subset — use a
throwaway playlist directory for experiments:

```bash
tmp="$(mktemp -d)"
fange-rebuild "$MUSIC/SomeAlbum" "$tmp" --jobs 12
```

## 5.7. `fange-audit` — read-only health check

```bash
fange-audit
fange-audit "$MUSIC" --jobs 12 2> ~/fange-audit-errors.log | tee ~/fange-audit-report.txt
```

With no directory it uses `FANGE_MUSIC_DIR` from the config.
Reports format distribution, unreadable files, legacy ID3,
hard links, missing/invalid/duplicate UUIDs, rating
distribution, backlog size, date coverage, voice-analysis
coverage and disagreements — for the whole collection, for
Level 3+, and for Level 4. Exit `0` = clean, `1` = findings,
`2` = bad arguments. It reads the files, not the generated
playlists.

## 5.8. `fange-tag` — bulk stamps

Bulk mode processes many files in one program start
(parallel with `--jobs`), taking files from positional
arguments, an `.m3u` playlist (`--playlist`) or a
one-path-per-line list (`--files-from FILE`, `-` = stdin).
Everything after `--` is keys/values; options may also follow
the files. A key containing `*` is a pattern expanded against
the fields present on each file. Bulk runs print a one-line
summary on stderr and exit 2 if any file failed:

```bash
# Baseline EVALUATED_DATE on every rated track (the Level_0..4
# playlists hold exactly the rated tracks):
cat "$LISTS"/Level_*.m3u | fange-tag --files-from - \
    set -- FANGE_EVALUATED_DATE 2026-01-01

# Preview, then apply, a bulk change on one playlist:
fange-tag --playlist "$LISTS/SomeList.m3u" --dry-run \
    set -- FANGE_ENERGY medium
fange-tag --playlist "$LISTS/SomeList.m3u" --jobs 12 \
    set -- FANGE_ENERGY medium
```

Automatic voice/energy scores come from `fange-essentia`
(5.8b), written only when absent, so dialog/`fange-tag`
corrections are never overwritten by it.

## 5.8b. `fange-essentia` — automatic energy/mood/voice classification

Optional; needs Essentia (not in the dependency list above).
Everything runs on the CPU — no GPU is assumed or required.
First run: let the script set itself up. `--setup` creates a
managed virtualenv at `~/.local/share/fange/venv` (override
with `FANGE_ESSENTIA_VENV` or `--venv`), installs
`essentia-tensorflow` + `mutagen` into it, downloads any
missing classifier models, and re-runs itself from there.
Missing models are also auto-downloaded on ordinary runs.

Python version: `essentia-tensorflow` wheels are built for specific
CPython versions. Python 3.12 is known to work. The setup tries
`python3.12`, `python3.11`, `python3.10`, `python3.13` in that order
and then the interpreter running the script, so install one of
those first. On Debian/Ubuntu, `python3.12` is not the default
interpreter on every release, so install it from your
distribution's packages (`python3.12 python3.12-venv`) if `python3`
is a different version. Essentia also needs the ~300 MB TensorFlow
build, so budget the disk space.

To set up manually instead: `pip install essentia-tensorflow`
(energy + mood + voice) or plain `pip install essentia`
(energy only, `--no-mood`), and point `FANGE_ESSENTIA_VENV`
at that virtualenv — or simply run the script with the
venv's python: `~/.local/share/fange/venv/bin/python ~/bin/fange-essentia ...`.

```bash
fange-essentia "$MUSIC" --setup --scan --limit 2000  # one-time setup + first scan/sample
fange-essentia "$MUSIC" --limit 2000   # spread-out sample first (dry run)
fange-essentia "$MUSIC"                # energy + mood + voice (dry run)
fange-essentia "$MUSIC" --apply        # energy + mood + voice
fange-essentia "$MUSIC" --scan --apply # also discover new/changed files
fange-essentia "$MUSIC" --no-voice --apply   # skip voice detection
fange-essentia "$MUSIC" --no-mood --apply    # energy only
```

Energy is the maximum 3-second EBUR128 loudness — "how high does
the maximum go" — mapped to `low`/`medium`/`high` by
`FANGE_ENERGY_LOW_LUFS` / `FANGE_ENERGY_HIGH_LUFS` (defaults
-21/-12 LUFS). The raw value is kept in `FANGE_ENERGY_MAX_SCORE`.
Every run prints the loudness distribution percentiles: analyze
a `--limit` sample first, pick thresholds from the percentiles,
set them in the config, then run the whole library. Re-deriving
energies after a threshold change needs no re-analysis — just
re-run with `--force`.

Mood probabilities from five binary MusiCNN classifiers
(happy, sad, aggressive, relaxed, party) plus danceability are
stored as `FANGE_MOOD_<MOOD>_SCORE` and
`FANGE_DANCEABILITY_SCORE` (0-1). No mood label is derived
from them: `FANGE_MOOD` is a personal vocabulary field, set
only by hand (the dialog's Mood group offers the five
measured moods plus manual-only battle, goofy and imposing)
and never written automatically — the scores are there to
build playlists from meanwhile. They work directly in `fange-rebuild --list`
numeric conditions, e.g. `FANGE_MOOD_PARTY_SCORE>=0.7` or
`FANGE_ENERGY_MAX_SCORE>=-14`.

Voice/instrumental detection uses the `voice_instrumental`
MusiCNN classifier: the mean and 90th-percentile voice
probability over the track go to `FANGE_VOCAL_SCORE` /
`FANGE_VOCAL_P90_SCORE`, with `FANGE_VOCAL_SOURCE=essentia`
and `FANGE_VOCAL_AUTO_CLASS` = `vocal` (mean at least 0.6),
`instrumental` (at most 0.4), else `review`.
`FANGE_VOCAL_BOOL` is initialised from the class only
outside the review band and only when absent — your own
voice decisions are never touched. `--no-voice` skips this;
`--no-mood` skips mood, voice *and* gender (loudness only,
plain `essentia` package suffices).

Vocal gender uses the `gender` MusiCNN classifier (trained
on vocal music): `FANGE_GENDER_SCORE` is the probability of
a female voice, with `FANGE_GENDER_AUTO_CLASS` = `female`
(at least 0.6), `male` (at most 0.4), else `review`. Gender
tags are written only for tracks not classified
instrumental (voice mean above 0.4, or a definitive
`FANGE_VOCAL_BOOL=true`) and with the usual
only-if-absent/`--force` rule. Gender values are computed
into the cache whenever mood analysis runs, but written
only together with voice analysis — `--no-voice` caches
them without tagging; `--no-mood` skips gender entirely.

Existing values are never overwritten unless `--force` (which
also overwrites energy values set in the dialog — use it
deliberately). Raw features are cached in
`$FANGE_STATE_DIR/essentia-features.csv` (keyed by `FANGE_ID`,
else path+size+mtime) and updated even in dry runs, so re-runs
and threshold changes do not re-decode the library; `--refresh`
forces re-analysis. Silent or undecodable files are reported
and left untagged. `FANGE_CONTEXT` is not classified: from
audio alone there is no listening-context signal beyond
party/danceability.

Runs are resumable across short sessions: every finished
track is appended to the cache immediately, so Ctrl-C (or
SIGTERM) is safe at any time — re-run the same command later
and it continues where it stopped. A second instance on the
same cache refuses to start while the first is running.

By default a run does not walk the collection at all: it works
from the feature cache of previous scans (threshold changes
and tag passes against known tracks are nearly free). Pass
`--scan` to discover new or changed files under ROOT and
analyze those; after moving the library, one `--scan`
re-matches everything by `FANGE_ID`. Long phases stay
verbose: a progress line (count, rate, ETA) at least every
10 seconds, so a run is never silently chewing away. With
`--apply`, a `--scan` also stamps a fresh `FANGE_ID` on
discovered files that lack one (dry runs only count them);
cache-mode runs never stamp, and existing UUIDs are always
preserved.

## 5.9. `fange-repair` — fix new acquisitions

```bash
fange-repair ~/TEMP              # inspect (dry run)
fange-repair ~/TEMP --apply
```

Default directory: `FANGE_MUSIC_DIR`. Compatible MP3s are left
alone; legacy ID3 is upgraded to ID3v2.4 without re-encoding;
WAV/M4A/OGG/OGA are converted to FLAC (lossless from the PCM it
receives — it cannot restore what a previous lossy encode
discarded). Invalid UTF-8 filename bytes are reinterpreted as
CP1252. Replaced originals go to `FANGE_BACKUP_DIR`
(default `~/.local/share/fange/backups`, timestamped subdir).
During the scan, files missing a `FANGE_ID` are counted in
the report and stamped with a fresh UUID on `--apply`
(existing UUIDs are preserved); a dry run changes nothing.

## 5.10. `fange-tag` — strip Fange tags from copies

```bash
find ~/MusicToShare -type f \
    \( -iname '*.flac' -o -iname '*.mp3' -o -iname '*.ogg' \
       -o -iname '*.oga' -o -iname '*.opus' -o -iname '*.m4a' \) \
    -print \
  | fange-tag --files-from - --dry-run unset -- 'FANGE_*'
# preview first; drop --dry-run to write, then re-run to verify
# that nothing is left to remove
```

The `FANGE_*` pattern removes every Fange field present on
each file — except `FANGE_ID`, which the tag layer refuses to
remove or replace (a shared copy therefore keeps its UUID;
run `fange-audit` if such copies ever come back into the
library). No backup is made: work on independent copies
(never hard links). Filenames, conventional tags, playlists
and CSVs are not touched.

Personal scripts under `legacy/` are not installed.

---

# 6. Workflows

## 6.1. Everyday sorting

```bash
# Once per session: rebuild and load the inbox into your player
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 --import-to=audacious

# Then sort with the hotkeys/dialog (section 5.1). Sorted songs
# leave the queue; level playlists are regenerated from tags.
```

## 6.2. Adding a new batch

```bash
batch="$HOME/TEMP"

fange-repair "$batch"
fange-repair "$batch" --apply
# ...fix conventional tags (Picard etc.), split CUE albums...

# move the prepared files into "$MUSIC", then:
fange-audit "$MUSIC" --jobs 12
fange-rebuild "$MUSIC" "$LISTS" --jobs 12
```

The `fange-repair --apply` above also stamps missing
`FANGE_ID`s on the batch. Optional automatic voice/energy
analysis (`fange-essentia`, 5.8b) can happen before or after
the move; it is not required to start evaluating.

## 6.3. Reorganizing files

Move/rename freely — the tags travel with the files — then:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12
```

Playlists already loaded in a player still point at the old
paths; re-import (or rebuild with `--import-to`).

## 6.4. Correcting classifications

Prefer the `fange-sort` dialog (Voice/Energy groups). By hand:

```bash
fange-tag set "$song" FANGE_VOCAL_BOOL true
fange-tag set "$song" FANGE_MOOD nostalgic FANGE_ENERGY low FANGE_CONTEXT walking
```

This changes neither the rating nor the evaluation date.
Rebuild afterwards so custom playlists pick the change up.

## 6.5. Preparing an export

```bash
cp -r "$MUSIC/SomeAlbum" ~/MusicToShare
find ~/MusicToShare -type f \
    \( -iname '*.flac' -o -iname '*.mp3' -o -iname '*.ogg' \
       -o -iname '*.oga' -o -iname '*.opus' -o -iname '*.m4a' \) \
    -print | fange-tag --files-from - unset -- 'FANGE_*'
# (keeps FANGE_ID — see 5.10)
```

---

# 7. Troubleshooting

**A song is back in Unsorted.** Its `FANGE_LEVEL` is absent
(status 3):

```bash
fange-tag get "$song" FANGE_LEVEL
echo $?
```

Causes: never rated, level removed by hand
(`fange-tag unset FANGE_LEVEL`), an editor dropped the field,
or an older untagged copy replaced the file.

**In `Level_0` but not in `Unsorted`.** Either it has an
explicit rating (including 0) or it is unreadable/malformed.
Check with `fange-audit`.

**A custom playlist looks stale.** Rating operations only
maintain the six standard playlists. Rebuild with the same
`--list` arguments (see the Recipe Book).

**A song stays in a voice-review playlist.** The recipe needs
both conditions — automatic `review` *and* no definitive
boolean yet:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list VoiceReview \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL'
```

**Duplicate UUID.** `fange-audit` lists every path sharing
that UUID. Decide which copies are real duplicates and remove
the extra files (or fix tags deliberately); the tools refuse
to guess.

**Refusing legacy ID3 conversion / Cannot sync to MPEG frame.**
Run `fange-repair` on the containing directory.

**Partial failure.** Bulk tools report per-file problems on
stderr and keep going; a nonzero exit does not mean nothing
was done. Read the errors, fix the cause, re-run.

# 8. Principles

1. Embedded tags are the collection; playlists are printouts.
2. Unknown ≠ zero ≠ false.
3. Automatic evidence and personal judgment coexist.
4. UUIDs identify library items, not recordings.
5. Prioritize classification work on highly rated music.
6. Back up the files themselves — locks and atomic renames
   reduce accidents, they do not replace backups.
7. When in doubt, rebuild the playlists.

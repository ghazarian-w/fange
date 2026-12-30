"""Quod Libet event plugin: rate each track as it ends (Fange dialog).

Install by copying or symlinking this file into Quod Libet's user
plugin directory, e.g.:

    mkdir -p ~/.config/quodlibet/plugins
    ln -s "$repo/plugins/quodlibet/fange_sort.py" \\
        ~/.config/quodlibet/plugins/

then enable "Fange Sort (rate on song end)" in Quod Libet's plugin
preferences and make sure `fange-sort` is on PATH (or point
FANGE_SORT_BIN at it).

When a track ends (playback finishes or the next track starts),
the plugin launches `fange-sort --from-quodlibet --dialog` pinned
to the finished track, so it can be rated 0-4 (or left with
tags-only, deleted, restored, or replayed) right away. Starting a
new dialog dismisses any previous one, and the hotkey minimum-play
guard does not apply to this prompted rating. Streams and other
non-local tracks are skipped. Playback stopped with the stop
button does not prompt.
"""

import os
import shutil
import subprocess
from urllib.parse import unquote

from quodlibet.plugins.events import EventPlugin


def _song_local_path(song):
    """Local filesystem path for a QL song, or None for streams."""
    try:
        filename = song.get("~filename") or ""
    except Exception:
        return None
    if filename.startswith("file://"):
        rest = filename[len("file://"):]
        if rest.startswith("localhost/"):
            rest = rest[len("localhost"):]
        filename = unquote(rest)
    if not filename.startswith("/") or not os.path.isfile(filename):
        return None
    return filename


def _fange_sort_binary():
    override = os.environ.get("FANGE_SORT_BIN") or ""
    if override:
        if os.path.isfile(override) or shutil.which(override):
            return override
        return None
    return shutil.which("fange-sort")


class FangeSortPlugin(EventPlugin):
    PLUGIN_ID = "fange_sort"
    PLUGIN_NAME = "Fange Sort (rate on song end)"
    PLUGIN_DESC = (
        "Launch the Fange rating dialog (fange-sort) for each "
        "track when it ends."
    )
    PLUGIN_INSTANCE = True

    def plugin_on_song_ended(self, song, stopped):
        # Pressing stop ends the listening session, not the
        # track's evaluation; only prompt after a natural end
        # or a skip to the next track.
        if stopped:
            return
        path = _song_local_path(song)
        if path is None:
            return
        binary = _fange_sort_binary()
        if binary is None:
            return
        try:
            subprocess.Popen(
                [binary, "--from-quodlibet", "--dialog",
                 "--target", path],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
        except Exception:
            pass

import fcntl
import math
import os
import re
import stat
import subprocess
import tempfile
import uuid

from datetime import date
from pathlib import Path

from mutagen import File
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4, MP4FreeForm
from mutagen.id3 import TXXX
from mutagen.flac import FLAC
from mutagen.oggvorbis import OggVorbis
from mutagen.oggopus import OggOpus


EXTENSIONS = {
    ".mp3", ".flac", ".ogg", ".oga", ".opus", ".m4a"
}

LEVELS = {"0", "1", "2", "3", "4"}

KEY = re.compile(r"FANGE_[A-Z][A-Z0-9_]*")

NUMBER = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?"
)


# ------------------------------------------------------------
# Metadata validation
# ------------------------------------------------------------

def validate(key, value):

    if not KEY.fullmatch(key):
        raise ValueError(f"Invalid metadata key: {key}")

    # None represents removal of a field.
    if value is None:
        return

    # A list/tuple value is a multi-valued field (currently
    # only FANGE_CONTEXT uses this): validate every value.
    if isinstance(value, (list, tuple)):
        if not value:
            raise ValueError(f"Empty value list for {key}")
        for item in value:
            validate(key, item)
        return

    if not value or any(c in value for c in "\r\n\0"):
        raise ValueError(f"Invalid empty or multiline value: {key}")

    if key == "FANGE_LEVEL":

        if value not in LEVELS:
            raise ValueError("Level must be between 0 and 4")

    elif key == "FANGE_ID":

        identifier = uuid.UUID(value)

        if identifier.version != 4 or str(identifier) != value:
            raise ValueError("Expected a lowercase UUIDv4")

    elif key.endswith("_BOOL"):

        if value not in ("true", "false"):
            raise ValueError(f"Invalid boolean: {value}")

    elif key.endswith("_SCORE"):

        if not NUMBER.fullmatch(value) or not math.isfinite(float(value)):
            raise ValueError(f"Invalid numerical score: {value}")

    elif key == "FANGE_EVALUATED_DATE":

        if date.fromisoformat(value).isoformat() != value:
            raise ValueError("Expected YYYY-MM-DD")


# ------------------------------------------------------------
# Format-independent access to personal metadata
# ------------------------------------------------------------

class Tags:

    def __init__(self, path):

        path = Path(path)

        if path.suffix.lower() not in EXTENSIONS:
            raise ValueError("Unsupported extension")

        if not path.is_file():
            raise ValueError("Not a regular file")

        self.audio = File(str(path))

        if isinstance(self.audio, MP3):
            self.prefix = "TXXX:"

        elif isinstance(self.audio, MP4):
            self.prefix = "----:com.apple.iTunes:"

        elif isinstance(self.audio, (FLAC, OggVorbis, OggOpus)):
            self.prefix = ""

        else:
            raise ValueError("Unsupported audio container")

    def field(self, key):

        validate(key, None)

        field = self.prefix + key
        tags = self.audio.tags

        # ID3 and MP4 keys are case-sensitive.
        if self.prefix and tags is not None:
            for existing in tags.keys():
                if existing != field and existing.casefold() == field.casefold():
                    raise ValueError(f"Noncanonical field: {existing}")

        return field

    def get(self, key):

        field = self.field(key)
        tags = self.audio.tags

        if tags is None or field not in tags:
            return None

        values = tags[field]

        if isinstance(self.audio, MP3):
            values = values.text

        elif isinstance(self.audio, MP4):
            values = [value.decode("utf-8") for value in values]

        if len(values) != 1:
            raise ValueError(f"Expected a single value for {key}")

        value = values[0]

        if any(c in value for c in "\r\n\0"):
            raise ValueError(f"Invalid multiline field: {key}")

        return value

    def get_all(self, key):

        """All values of a field, as a tuple (() when absent).

        Unlike get(), multi-valued fields are supported --
        each value must still be single-line.
        """

        field = self.field(key)
        tags = self.audio.tags

        if tags is None or field not in tags:
            return ()

        values = tags[field]

        if isinstance(self.audio, MP3):
            values = values.text

        elif isinstance(self.audio, MP4):
            values = [value.decode("utf-8") for value in values]

        result = []

        for value in values:

            if any(c in value for c in "\r\n\0"):
                raise ValueError(f"Invalid multiline field: {key}")

            result.append(value)

        return tuple(result)

    def keys(self):

        """Logical Fange keys currently present on the file."""

        tags = self.audio.tags

        if tags is None:
            return ()

        result = []

        for field in tags.keys():

            key = field
            if self.prefix and field.startswith(self.prefix):
                key = field[len(self.prefix):]

            # Vorbis-family containers report keys in lowercase;
            # logical fields are the uppercased names.
            key = key.upper()

            try:
                validate(key, None)
            except ValueError:
                continue

            result.append(key)

        return tuple(result)

    def save(self, changes):

        audio = self.audio

        if audio.tags is None:
            audio.add_tags()

        tags = audio.tags
        mp3 = isinstance(audio, MP3)

        if mp3 and tags.version[:2] not in ((2, 3), (2, 4)):
            raise ValueError("Refusing legacy ID3 conversion")

        # Modify every requested field in memory first.
        for key, value in changes.items():

            field = self.field(key)

            if value is None:
                del tags[field]

            elif mp3:
                text = list(value) if isinstance(value, (list, tuple)) \
                    else [value]
                tags[field] = TXXX(
                    encoding=1,
                    desc=key,
                    text=text
                )

            elif isinstance(audio, MP4):
                items = value if isinstance(value, (list, tuple)) \
                    else [value]
                tags[field] = [
                    MP4FreeForm(item.encode("utf-8")) for item in items
                ]

            elif isinstance(value, (list, tuple)):
                tags[field] = list(value)

            else:
                tags[field] = [value]

        # Exactly one Mutagen save per modified file.
        if mp3 and tags.version[:2] == (2, 3):
            tags.update_to_v23()
            audio.save(v2_version=3)
        else:
            audio.save()


# ------------------------------------------------------------
# Protected multi-field transaction
# ------------------------------------------------------------

def signature(info):

    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_nlink,
        info.st_mtime_ns,
        info.st_ctime_ns
    )


def update(path, request, dry_run=False):

    path = Path(path).absolute()

    directory_fd = os.open(
        path.parent,
        os.O_RDONLY | os.O_DIRECTORY
    )

    try:

        fcntl.flock(
            directory_fd,
            fcntl.LOCK_EX | fcntl.LOCK_NB
        )

        original = path.lstat()

        if not stat.S_ISREG(original.st_mode):
            raise ValueError("Not a regular, non-symbolic file")

        current = Tags(path)

        # The caller can inspect existing values before deciding
        # which fields should be written.
        wanted = request(current.get)

        # Normalize multi-valued fields: an empty list means
        # removal. Comparisons use get_all so fields holding
        # several values (FANGE_CONTEXT) work throughout.
        normalized = {}

        for key, value in wanted.items():

            if isinstance(value, (list, tuple)) and not value:
                value = None

            validate(key, value)
            normalized[key] = value

        wanted = normalized
        changes = {}

        def matches(previous_all, value):
            if value is None:
                return not previous_all
            if isinstance(value, (list, tuple)):
                return tuple(value) == previous_all
            return previous_all == (value,)

        for key, value in wanted.items():

            previous = current.get_all(key)

            if matches(previous, value):
                continue

            if key == "FANGE_ID" and previous:
                raise ValueError("Refusing to replace or remove UUID")

            changes[key] = value

        # Nothing changed: no copy, no save, no new inode.
        if not changes:
            return set()

        if original.st_nlink != 1:
            raise ValueError("Refusing to modify hard-linked file")

        if original.st_uid != os.geteuid() or not os.access(path, os.W_OK):
            raise PermissionError("File must be writable and owned by you")

        if not os.access(path.parent, os.W_OK | os.X_OK):
            raise PermissionError("Directory is not writable")

        if dry_run:
            return set(changes)

        fd, temporary = tempfile.mkstemp(
            dir=path.parent,
            prefix=".fange-tag.",
            suffix=path.suffix
        )

        os.close(fd)
        temporary = Path(temporary)

        try:

            subprocess.run(
                [
                    "cp",
                    "--reflink=auto",
                    "--preserve=all",
                    "--",
                    str(path),
                    str(temporary)
                ],
                check=True
            )

            Tags(temporary).save(changes)

            # Verify every requested field before replacement.
            verified = Tags(temporary)

            for key, value in wanted.items():
                if not matches(verified.get_all(key), value):
                    raise ValueError(f"Verification failed: {key}")

            if signature(path.lstat()) != signature(original):
                raise RuntimeError("Original file changed during operation")

            os.replace(temporary, path)

        finally:
            temporary.unlink(missing_ok=True)

        return set(changes)

    finally:
        os.close(directory_fd)
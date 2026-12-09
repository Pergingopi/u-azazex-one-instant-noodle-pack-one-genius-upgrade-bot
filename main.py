#!/usr/bin/env python3
"""Write the noodle-bowl upgrade sentence to entry.txt.

The upgrade: a jammy six-minute egg, cracked over steaming instant
noodles, its golden yolk melting into the broth until every strand
turns glossy, rich and silk-smooth. One sentence, one upgrade, no
extras — exactly what the bounty asks for.

Standard library only. No arguments, no network, no deletions: the
script only ever creates entry.txt (plus a short-lived temp file it
renames into place) inside the output directory.
"""

import os
import sys
import tempfile

TEXT = (
    "Crack a jammy six-minute egg over the steaming noodles so its molten "
    "golden yolk melts into the broth, turning every strand glossy, rich, "
    "and silk-smooth."
)

LIMIT = 180
NAME = "entry.txt"
TMP_PREFIX = ".entry-tmp-"
MODE = 0o644


def problems(text):
    """List every way the sentence breaks the bounty gate."""
    found = []
    if not text.strip():
        found.append("blank entry")
    if len(text) > LIMIT:
        found.append("too long: %d chars (max %d)" % (len(text), LIMIT))
    if "\n" in text or "\r" in text:
        found.append("must stay on one line")
    if text.count(".") != 1 or not text.endswith("."):
        found.append("must be exactly one sentence")
    return found


def out_dir():
    """Where the harness wants the file; /output when it says nothing."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return override if override else "/output"


def store(directory, data):
    """Atomically place data as entry.txt inside directory."""
    os.makedirs(directory, exist_ok=True)
    handle, tmp_path = tempfile.mkstemp(prefix=TMP_PREFIX, dir=directory)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(tmp_path, MODE)
        target = os.path.join(directory, NAME)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(target, "rb") as stream:
        if stream.read() != data:
            raise IOError("entry.txt does not match the sentence")
    if os.stat(target).st_mode & 0o777 != MODE:
        raise IOError("entry.txt mode is not 0644")
    return target


def main():
    bad = problems(TEXT)
    if bad:
        print("entry rejected: " + "; ".join(bad), file=sys.stderr)
        return 1
    data = TEXT.encode("utf-8")
    try:
        target = store(out_dir(), data)
    except (OSError, IOError) as exc:
        print("could not write entry: %s" % exc, file=sys.stderr)
        return 1
    words = len(TEXT.split())
    print("%s: %d chars, %d words, %d bytes" % (target, len(TEXT), words, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

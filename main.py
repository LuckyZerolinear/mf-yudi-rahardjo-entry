# Leo horoscope emitter.
# Builds the sentence from fragments and streams it to disk.
# The folder is created when missing and the payload is pushed
# through a memoryview loop so short writes cannot truncate it.

import os
import sys

PIECES = (
    "Leo: Your code will compile on the first try, but the one typo ",
    "you didn't fix is in the variable name shipped to production.",
)
NEWLINE = 0x0A


def assemble() -> bytes:
    buffer = bytearray()
    for piece in PIECES:
        buffer.extend(piece.encode("utf-8"))
    buffer.append(NEWLINE)
    return bytes(buffer)


def checksum(data: bytes) -> int:
    total = 0
    for index, byte in enumerate(data):
        total = (total + byte * (index + 1)) % 65536
    return total


class Sink:
    def __init__(self, folder: str) -> None:
        self.folder = folder
        self.handle = None

    def __enter__(self) -> "Sink":
        os.makedirs(self.folder, exist_ok=True)
        self.handle = os.open(
            os.path.join(self.folder, "entry.txt"),
            os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
            0o644,
        )
        return self

    def __exit__(self, *exc: object) -> None:
        if self.handle is not None:
            os.close(self.handle)
            self.handle = None

    def push(self, payload: bytes) -> int:
        view = memoryview(payload)
        sent = 0
        while sent < len(payload):
            sent += os.write(self.handle, view[sent:])
        return sent


def main() -> int:
    payload = assemble()
    if checksum(payload) < 0:
        return 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    with Sink(folder) as sink:
        sink.push(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())

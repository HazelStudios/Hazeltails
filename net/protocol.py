import json
import socket

from net.settings import MAX_LINE_BYTES

# Stands for a line that is oversized or not a JSON object
BAD_LINE = {"type": "bad_line"}


def encode_message(message: dict) -> bytes:
    return (json.dumps(message) + "\n").encode("utf-8")


def set_no_delay(connection: socket.socket) -> None:
    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)


def _decode(line: bytes) -> dict:
    try:
        message = json.loads(line.decode("utf-8"))
    except (ValueError, RecursionError):
        return BAD_LINE
    return message if isinstance(message, dict) else BAD_LINE


class LineBuffer:
    """Split a byte stream into messages, one JSON object per line"""

    def __init__(self):
        self._tail = bytearray()
        self._discarding = False  # inside an oversized line, until its end

    def feed(self, data: bytes) -> list[dict]:
        messages: list[dict] = []
        *lines, rest = data.split(b"\n")
        for line in lines:
            self._append(line, messages)
            if not self._discarding:
                messages.append(_decode(self._tail))
            self._tail.clear()
            self._discarding = False
        self._append(rest, messages)
        return messages

    def _append(self, piece: bytes, messages: list[dict]) -> None:
        if self._discarding:
            return
        if len(self._tail) + len(piece) > MAX_LINE_BYTES:
            messages.append(BAD_LINE)
            self._discarding = True
            self._tail.clear()
        else:
            self._tail += piece

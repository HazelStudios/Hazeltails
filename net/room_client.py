import socket
import time

from net.protocol import LineBuffer, encode_message, set_no_delay
from net.settings import CONNECT_TIMEOUT, PING_INTERVAL, RECV_BYTES, SILENCE_TIMEOUT


class RoomClient:
    """Non blocking connection to a room, driven by poll() once per frame"""

    def __init__(self):
        self.connected = False
        self._socket: socket.socket | None = None
        self._outgoing = bytearray()
        self._lines = LineBuffer()
        self._heard_at = 0.0
        self._pinged_at = 0.0

    def connect(self, ip: str, port: int) -> None:
        """Block up to CONNECT_TIMEOUT, raise OSError on failure"""
        self.close()
        connection = socket.create_connection((ip, port), timeout=CONNECT_TIMEOUT)
        set_no_delay(connection)
        connection.setblocking(False)
        self._socket = connection
        self._lines = LineBuffer()
        self._heard_at = self._pinged_at = time.monotonic()
        self.connected = True

    def send(self, message: dict) -> None:
        if self.connected:
            self._outgoing += encode_message(message)
            self._flush()

    @property
    def lost(self) -> bool:
        """The connection dropped and was not closed yet"""
        return self._socket is not None and not self.connected

    @property
    def silent_for(self) -> float:
        """Seconds since the last message, 0 when not connected"""
        return time.monotonic() - self._heard_at if self.connected else 0.0

    def poll(self) -> list[dict]:
        self._flush()
        messages: list[dict] = []
        while self._socket is not None:
            try:
                data = self._socket.recv(RECV_BYTES)
            except BlockingIOError:
                break
            except OSError:
                data = b""
            if not data:
                self.connected = False
                break
            messages += self._lines.feed(data)
            self._heard_at = time.monotonic()
        self._check_alive()
        return [message for message in messages if message.get("type") != "pong"]

    def _check_alive(self) -> None:
        """A dead network sends nothing, not even a close, so silence is the only sign"""
        if not self.connected:
            return
        now = time.monotonic()
        if now - self._heard_at > SILENCE_TIMEOUT:
            self.connected = False
        elif now - self._pinged_at >= PING_INTERVAL:
            self._pinged_at = now
            self.send({"type": "ping"})

    def close(self) -> None:
        if self._socket is not None:
            self._flush()
            self._socket.close()
            self._socket = None
        self._outgoing.clear()
        self.connected = False

    def _flush(self) -> None:
        while self._outgoing and self._socket is not None:
            try:
                sent = self._socket.send(self._outgoing)
            except BlockingIOError:
                return
            except OSError:
                self._outgoing.clear()
                self.connected = False
                return
            del self._outgoing[:sent]

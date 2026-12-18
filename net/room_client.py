import socket

from net.protocol import LineBuffer, encode_message, set_no_delay
from net.settings import CONNECT_TIMEOUT, RECV_BYTES


class RoomClient:
    """Non blocking connection to a room, driven by poll() once per frame"""

    def __init__(self):
        self.connected = False
        self._socket: socket.socket | None = None
        self._outgoing = bytearray()
        self._lines = LineBuffer()

    def connect(self, ip: str, port: int) -> None:
        """Block up to CONNECT_TIMEOUT, raise OSError on failure"""
        self.close()
        connection = socket.create_connection((ip, port), timeout=CONNECT_TIMEOUT)
        set_no_delay(connection)
        connection.setblocking(False)
        self._socket = connection
        self._lines = LineBuffer()
        self.connected = True

    def send(self, message: dict) -> None:
        if self.connected:
            self._outgoing += encode_message(message)
            self._flush()

    @property
    def lost(self) -> bool:
        """The connection dropped and was not closed yet"""
        return self._socket is not None and not self.connected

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
        return messages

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

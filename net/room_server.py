import asyncio
import threading
from dataclasses import dataclass

from net.protocol import LineBuffer, encode_message, set_no_delay
from net.settings import (
    GUEST_SLOT,
    HOST_SLOT,
    MAX_CHOICE_INDEX,
    MAX_PLAYERS,
    RECV_BYTES,
    SILENCE_TIMEOUT,
    STOP_TIMEOUT,
)


@dataclass(eq=False)
class _Peer:
    writer: asyncio.StreamWriter
    weapon: int = 0

    def send(self, message: dict) -> None:
        if not self.writer.is_closing():
            self.writer.write(encode_message(message))


def _is_choice(value) -> bool:
    return type(value) is int and 0 <= value <= MAX_CHOICE_INDEX


class RoomServer:
    """TCP server of one room, on its own thread and event loop"""

    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._closing: asyncio.Event | None = None
        self._ready = threading.Event()
        self._error: Exception | None = None
        self._slots: list[_Peer | None] = [None] * MAX_PLAYERS
        self._connections: dict[_Peer, asyncio.Task] = {}
        self._level = 0

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        """Return once listening, raise OSError when it cannot"""
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._ready.wait()
        if self._error is not None:
            self._thread.join()
            raise OSError(f"Can't listen on {self.host}:{self.port}: {self._error}")

    def stop(self) -> None:
        if not self.is_running:
            return
        try:
            self._loop.call_soon_threadsafe(self._closing.set)
        except RuntimeError:
            pass  # the loop closed on its own in the meantime
        self._thread.join()

    def _run(self) -> None:
        try:
            asyncio.run(self._serve())
        except Exception as error:
            self._error = error
        finally:
            self._ready.set()

    async def _serve(self) -> None:
        self._loop = asyncio.get_running_loop()
        self._closing = asyncio.Event()
        server = await asyncio.start_server(self._handle, self.host, self.port)
        self.port = server.sockets[0].getsockname()[1]
        self._ready.set()
        await self._closing.wait()
        server.close()
        await self._close_connections()

    async def _close_connections(self) -> None:
        if not self._connections:
            return
        for peer in self._connections:
            peer.send({"type": "closed", "reason": "host_left"})
            peer.writer.close()
        _, pending = await asyncio.wait(self._connections.values(), timeout=STOP_TIMEOUT)
        if pending:
            for peer in self._connections:
                peer.writer.transport.abort()  # it is not reading, drop what is left
            await asyncio.wait(pending)

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        if self._closing.is_set():
            writer.close()
            return
        peer = _Peer(writer)
        self._connections[peer] = asyncio.current_task()
        lines = LineBuffer()
        try:
            set_no_delay(writer.get_extra_info("socket"))
            while not writer.is_closing():
                try:
                    data = await asyncio.wait_for(reader.read(RECV_BYTES), SILENCE_TIMEOUT)
                except asyncio.TimeoutError:
                    break  # no pings: the player's network is gone
                if not data:
                    break
                for message in lines.feed(data):
                    if writer.is_closing() or self._closing.is_set():
                        break
                    self._dispatch(peer, message)
                await writer.drain()
        except OSError:
            pass
        finally:
            self._remove(peer)
            writer.close()
            if not self._closing.is_set():
                del self._connections[peer]

    def _remove(self, peer: _Peer) -> None:
        if self._closing.is_set() or peer not in self._slots:
            return
        slot = self._slots.index(peer)
        self._slots[slot] = None
        if slot == HOST_SLOT:
            self._closing.set()
        else:
            self._broadcast()

    def _dispatch(self, peer: _Peer, message: dict) -> None:
        kind = message.get("type")
        if kind == "ping":
            peer.send({"type": "pong"})
        elif kind in ("create", "join"):
            self._enter(peer, kind, message.get("weapon"))
        elif kind not in ("set_weapon", "set_level", "start", "input", "snapshot", "ready", "leave"):
            self._reject(peer, "bad_message")
        elif self._slots[HOST_SLOT] is None:
            self._reject(peer, "no_room")
        elif kind == "set_level":
            self._set_level(peer, message.get("index"))
        elif peer not in self._slots:
            self._reject(peer, "bad_message")
        elif kind == "set_weapon":
            self._set_weapon(peer, message.get("index"))
        elif kind == "start":
            self._start(peer, message.get("level"))
        elif kind in ("input", "snapshot", "ready"):
            self._relay(peer, message)
        else:
            self._remove(peer)
            peer.writer.close()

    def _enter(self, peer: _Peer, kind: str, weapon) -> None:
        hosted = self._slots[HOST_SLOT] is not None
        if not _is_choice(weapon) or peer in self._slots:
            self._reject(peer, "bad_message")
        elif kind == "create" and hosted:
            self._reject(peer, "not_host")
        elif kind == "join" and not hosted:
            self._reject(peer, "no_room")
        elif kind == "join" and self._slots[GUEST_SLOT] is not None:
            self._reject(peer, "full")
        else:
            peer.weapon = weapon
            self._slots[HOST_SLOT if kind == "create" else GUEST_SLOT] = peer
            self._broadcast()

    def _set_level(self, peer: _Peer, index) -> None:
        if peer is not self._slots[HOST_SLOT]:
            self._reject(peer, "not_host")
        elif not _is_choice(index):
            self._reject(peer, "bad_message")
        else:
            self._level = index
            self._broadcast()

    def _set_weapon(self, peer: _Peer, index) -> None:
        if not _is_choice(index):
            self._reject(peer, "bad_message")
        else:
            peer.weapon = index
            self._broadcast()

    def _start(self, peer: _Peer, level) -> None:
        """Start the game if the host is ready and both players are present, otherwise reject"""
        if peer is not self._slots[HOST_SLOT]:
            self._reject(peer, "not_host")
        elif None in self._slots:
            self._reject(peer, "no_room")
        elif level is not None and not _is_choice(level):
            self._reject(peer, "bad_message")
        else:
            self._level = self._level if level is None else level
            weapons = [other.weapon for other in self._slots]
            for slot, other in enumerate(self._slots):
                other.send({"type": "start", "you": slot + 1, "level": self._level, "players": weapons})

    def _relay(self, peer: _Peer, message: dict) -> None:
        """Gameplay messages go to the other player as they are, the game checks them"""
        for other in self._slots:
            if other is not None and other is not peer:
                other.send(message)

    def _reject(self, peer: _Peer, reason: str) -> None:
        peer.send({"type": "error", "reason": reason})

    def _broadcast(self) -> None:
        players = [None if peer is None else {"weapon": peer.weapon} for peer in self._slots]
        for slot, peer in enumerate(self._slots):
            if peer is not None:
                peer.send({"type": "room", "you": slot + 1, "level": self._level, "players": players})

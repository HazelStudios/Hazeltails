import os
import socket

from net.settings import (
    HOST_IP_VARIABLE,
    LOOPBACK_ADDRESS,
    ROOM_CODE_ALPHABET,
    ROOM_CODE_GROUP,
    ROOM_CODE_LENGTH,
    ROOM_CODE_SEPARATOR,
    ROUTE_PROBE_ADDRESS,
)

ADDRESS_BYTES = 4
PORT_BYTES = 2


def group_code(code: str) -> str:
    return ROOM_CODE_SEPARATOR.join(
        code[start:start + ROOM_CODE_GROUP] for start in range(0, len(code), ROOM_CODE_GROUP))


def encode(ip: str, port: int) -> str:
    try:
        data = socket.inet_pton(socket.AF_INET, ip) + port.to_bytes(PORT_BYTES, "big")
    except (OSError, OverflowError) as error:
        raise ValueError(f"Not an IPv4 address and port: {ip!r}, {port}") from error
    value = int.from_bytes(data, "big")
    base = len(ROOM_CODE_ALPHABET)
    digits = [ROOM_CODE_ALPHABET[value // base ** power % base] for power in reversed(range(ROOM_CODE_LENGTH))]
    return group_code("".join(digits))


def decode(code: str) -> tuple[str, int]:
    text = code.replace(ROOM_CODE_SEPARATOR, "").replace(" ", "").upper()
    if len(text) != ROOM_CODE_LENGTH:
        raise ValueError(f"A room code has {ROOM_CODE_LENGTH} characters")
    value = 0
    for character in text:
        value = value * len(ROOM_CODE_ALPHABET) + ROOM_CODE_ALPHABET.index(character)  # ValueError if unknown
    try:
        data = value.to_bytes(ADDRESS_BYTES + PORT_BYTES, "big")
    except OverflowError as error:
        raise ValueError("Room code out of range") from error
    return socket.inet_ntop(socket.AF_INET, data[:ADDRESS_BYTES]), int.from_bytes(data[ADDRESS_BYTES:], "big")


def local_address() -> str:
    """Address the other player should connect to"""
    if os.environ.get(HOST_IP_VARIABLE):
        return os.environ[HOST_IP_VARIABLE].strip()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(ROUTE_PROBE_ADDRESS)
            return probe.getsockname()[0]
    except OSError:
        return LOOPBACK_ADDRESS

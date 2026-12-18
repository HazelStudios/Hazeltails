ROOM_PORT = 5555
BIND_HOST = "0.0.0.0"
LOOPBACK_ADDRESS = "127.0.0.1"
CONNECT_TIMEOUT = 3  # seconds
STOP_TIMEOUT = 2  # seconds the server waits for its connections to close
MAX_CHOICE_INDEX = 31  # highest weapon or level index accepted
MAX_LINE_BYTES = 65536  # snapshots of a whole level fit in one line
RECV_BYTES = 65536
SNAPSHOT_INTERVAL = 4  # fixed steps between the snapshots the host sends

# Room code: the host's IPv4 address and port
ROOM_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # base32 without look-alikes
ROOM_CODE_LENGTH = 10
ROOM_CODE_GROUP = 5
ROOM_CODE_SEPARATOR = "-"
HOST_IP_VARIABLE = "HAZELTAILS_HOST_IP"
ROUTE_PROBE_ADDRESS = ("8.8.8.8", 80)  # only picks the outgoing interface, nothing is sent

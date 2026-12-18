ROOM_PORT = 5555
MAX_PLAYERS = 2
HOST_SLOT = 0  # slot of each player in the room, the room messages count from 1
GUEST_SLOT = 1
BIND_HOST = "0.0.0.0"
LOOPBACK_ADDRESS = "127.0.0.1"
CONNECT_TIMEOUT = 3  # seconds
PING_INTERVAL = 1.0  # seconds between the client's pings, the server answers each one
SILENCE_TIMEOUT = 5.0  # seconds without hearing the other side before the connection counts as lost
SILENCE_NOTICE = 2.0  # seconds of silence before the guest is told, longer than a ping and its answer
STOP_TIMEOUT = 2  # seconds the server waits for its connections to close
MAX_CHOICE_INDEX = 31  # highest weapon or level index accepted
MAX_LINE_BYTES = 65536  # snapshots of a whole level fit in one line
RECV_BYTES = 65536
SNAPSHOT_INTERVAL = 2  # fixed steps between the snapshots the host sends
SNAPSHOT_TIME_DECIMALS = 3  # of the animation times in a snapshot

# Room code: the host's IPv4 address and port
ROOM_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # base32 without look-alikes
ROOM_CODE_LENGTH = 10
ROOM_CODE_GROUP = 5
ROOM_CODE_SEPARATOR = "-"
HOST_IP_VARIABLE = "HAZELTAILS_HOST_IP"
ROUTE_PROBE_ADDRESS = ("8.8.8.8", 80)  # only picks the outgoing interface, nothing is sent

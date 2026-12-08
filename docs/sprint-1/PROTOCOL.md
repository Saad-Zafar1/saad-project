# Booking engine protocol

The API and daemon exchange one ASCII line per Unix stream connection. The client sends a newline and receives a single newline-terminated response. The 512-byte request limit comfortably fits the six-resource catalogue.

```text
PING
CHECK wantedMask maxLab maxProjector maxEquipment activeCount [activeMask maxLab maxProjector maxEquipment]...
```

The resource bit at index `id - 1` represents ID `id`. IDs 1–2 are labs, 3–4 projectors and 5–6 equipment. A maximum for each type lies between the candidate’s allocated quantity and 2. Each active mask must be disjoint from the other active masks. Responses are `OK`, `GRANTED`, `BUSY`, `UNSAFE` and `INVALID`.

For `CHECK 4 2 1 0 1 1 1 2 0`, the current booking holds Lab 1 and may need two projectors. The candidate holds Projector 3 and may need two labs. Only one lab and one projector remain. Neither booking can satisfy its declared remaining need, so the result is UNSAFE even though the physical projector was free.

Try a running socket daemon:

```sh
python3 - "$work/booking.sock" <<'PY'
import socket
import sys
with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
    connection.connect(sys.argv[1])
    connection.sendall(b"CHECK 1 1 0 0 0\n")
    print(connection.makefile().readline().strip())
PY
cat "$work/booking.log"
```

Log entries are asynchronous. If needed, stop the daemon and check the log after it drains. The protocol does not authenticate directly. Only the backend can reach the socket through the Compose volume.

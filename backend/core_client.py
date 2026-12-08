import os
import socket


class CoreUnavailable(Exception):
    pass


def send(line: str) -> str:
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(2.5)
            connection.connect(os.getenv("CORE_SOCKET", "/run/campusbook/booking.sock"))
            connection.sendall(line.encode("ascii") + b"\n")
            with connection.makefile("rb") as response:
                reply = response.readline(32)
    except OSError as error:
        raise CoreUnavailable("The booking engine is temporarily unavailable.") from error
    if reply not in {b"OK\n", b"GRANTED\n", b"BUSY\n", b"UNSAFE\n"}:
        raise CoreUnavailable("The booking engine returned an invalid reply.")
    return reply.decode("ascii").strip()


def check(resources: list[int], maximum: list[int], current: list[dict]) -> str:
    def mask(ids: list[int]) -> int:
        return sum(1 << (resource_id - 1) for resource_id in ids)

    fields = ["CHECK", mask(resources), *maximum, len(current)]
    for row in current:
        fields.extend([mask(row["resource_ids"]), *row["maximum"]])
    return send(" ".join(map(str, fields)))

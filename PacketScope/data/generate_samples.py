"""Generate fictional offline captures as local bytes; no network APIs are used."""

import ipaddress
import struct
from pathlib import Path


def frame(index: int) -> bytes:
    """Create minimal educational Ethernet/IP header metadata with harmless payload."""
    src = ipaddress.ip_address("192.0.2.10").packed
    dst = ipaddress.ip_address("198.51.100.20").packed
    mac_src, mac_dst = bytes.fromhex("020000000001"), bytes.fromhex("020000000002")
    ethernet = mac_dst + mac_src
    case = index % 5
    if case == 4:
        arp = struct.pack("!HHBBH", 1, 0x0800, 6, 4, 1)
        return ethernet + b"\x08\x06" + arp + mac_src + src + bytes(6) + dst
    if case == 0:
        protocol = 6
        transport = struct.pack("!HHIIBBHHH", 50000, 443, 0, 0, 80, 16, 512, 0, 0)
    elif case == 1 or case == 3:
        protocol = 17
        body = bytes(12) if case == 3 else b"sample"
        transport = (
            struct.pack("!HHHH", 50001, 53 if case == 3 else 123, 8 + len(body), 0)
            + body
        )
    else:
        protocol = 1
        transport = bytes(8)
    ip = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(transport),
        index,
        0,
        64,
        protocol,
        0,
        src,
        dst,
    )
    return ethernet + b"\x08\x00" + ip + transport


def generate(destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    header = struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1)
    records = []
    for index in range(30):
        packet = frame(index)
        second = index // 10 if index < 15 else index
        fraction = (index % 10) * 100000
        records.append(
            struct.pack(
                "<IIII", 1798621200 + second, fraction, len(packet), len(packet)
            )
            + packet
        )
    capture = header + b"".join(records)
    for name, contents in {
        "campus.pcap": capture,
        "short.pcap": header + b"".join(records[:3]),
        "empty.pcap": header,
        "truncated.pcap": capture[:-3],
    }.items():
        (destination / name).write_bytes(contents)


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent / "samples")

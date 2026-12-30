"""Stream classic Ethernet PCAP records using Scapy's raw offline reader."""

import struct
from collections.abc import Iterator
from ipaddress import ip_address
from pathlib import Path

from scapy.utils import RawPcapReader

from .models import PacketRecord
from .utils import input_file

MAGIC = {
    b"\xd4\xc3\xb2\xa1": "<",
    b"\xa1\xb2\xc3\xd4": ">",
    b"\x4d\x3c\xb2\xa1": "<",
    b"\xa1\xb2\x3c\x4d": ">",
}


def validate_capture(path: Path) -> int:
    """Validate the entire classic capture structure before interpreting records."""
    with path.open("rb") as stream:
        header = stream.read(24)
        if len(header) != 24 or header[:4] not in MAGIC:
            raise ValueError("Only classic PCAP is supported.")
        endian = MAGIC[header[:4]]
        major, minor, _, _, snap, link = struct.unpack(endian + "HHIIII", header[4:])
        if (major, minor) != (2, 4) or link != 1 or not 14 <= snap <= 65535:
            raise ValueError(
                "Expected PCAP 2.4, Ethernet link type, snap length at most 65535."
            )
        count = 0
        while record := stream.read(16):
            if len(record) != 16:
                raise ValueError("Truncated packet record header.")
            _, fraction, captured, original = struct.unpack(endian + "IIII", record)
            maximum = (
                1_000_000_000
                if header[:4] in {b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d"}
                else 1_000_000
            )
            if not 14 <= captured <= min(snap, original) or fraction >= maximum:
                raise ValueError("Malformed packet record length or timestamp.")
            if len(stream.read(captured)) != captured:
                raise ValueError("Truncated packet record data.")
            count += 1
            if count > 100_000:
                raise ValueError("Capture exceeds 100,000 packet educational limit.")
        if not count:
            raise ValueError("Capture contains no packets.")
        return count


def metadata(frame: bytes) -> tuple:
    """Decode only Ethernet, IP and transport headers; never inspect application payload."""

    def mac(data: bytes) -> str:
        return ":".join(f"{b:02x}" for b in data)

    src, dst = mac(frame[6:12]), mac(frame[:6])
    kind = int.from_bytes(frame[12:14], "big")
    payload = frame[14:]
    protocol, sport, dport = "Other", None, None
    if kind == 0x0806 and len(payload) >= 28:
        if payload[:6] == b"\x00\x01\x08\x00\x06\x04":
            return (
                str(ip_address(payload[14:18])),
                str(ip_address(payload[24:28])),
                "ARP",
                None,
                None,
            )
    if kind == 0x0800 and len(payload) >= 20 and payload[0] >> 4 == 4:
        offset = (payload[0] & 15) * 4
        if offset < 20 or offset > len(payload):
            return src, dst, protocol, sport, dport
        src, dst = str(ip_address(payload[12:16])), str(ip_address(payload[16:20]))
        number = payload[9]
        total_length = int.from_bytes(payload[2:4], "big")
        if total_length < offset:
            return src, dst, protocol, sport, dport
        body = payload[offset:total_length]
        fragmented = bool(int.from_bytes(payload[6:8], "big") & 0x1FFF)
    elif kind == 0x86DD and len(payload) >= 40 and payload[0] >> 4 == 6:
        src, dst = str(ip_address(payload[8:24])), str(ip_address(payload[24:40]))
        number = payload[6]
        body = payload[40 : 40 + int.from_bytes(payload[4:6], "big")]
        fragmented = False
    else:
        return src, dst, protocol, sport, dport
    protocol = {6: "TCP", 17: "UDP", 1: "ICMP", 58: "ICMP"}.get(number, "Other")
    if number in (6, 17) and not fragmented and len(body) >= (20 if number == 6 else 8):
        sport, dport = struct.unpack("!HH", body[:4])
        if 53 in (sport, dport):
            protocol = "DNS"
    return src, dst, protocol, sport, dport


class CaptureParser:
    """Extract metadata with RawPcapReader, avoiding interface initialization."""

    def parse(self, path: Path) -> Iterator[PacketRecord]:
        path = input_file(path, {".pcap"})
        count = validate_capture(path)
        observed = 0
        with RawPcapReader(str(path)) as reader:
            for index, (frame, record) in enumerate(reader, 1):
                timestamp = record.sec + record.usec / (1e9 if reader.nano else 1e6)
                src, dst, protocol, sport, dport = metadata(frame)
                observed += 1
                yield PacketRecord(
                    index, timestamp, src, dst, protocol, sport, dport, len(frame)
                )
        if observed != count:
            raise ValueError("Packet count did not match validated records.")

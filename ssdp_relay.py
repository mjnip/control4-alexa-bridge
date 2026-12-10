"""Lightweight Windows-native SSDP responder for Home Assistant emulated_hue.

Docker Desktop on Windows runs containers behind a NAT bridge that does not
receive LAN IPv4 multicast packets (239.255.255.250:1900). Running this small
responder on the Windows host answers Echo SSDP M-SEARCH broadcasts and points
Alexa to Home Assistant's emulated_hue HTTP server on port 80.
"""

import socket
import struct
import sys

HOST_IP = "192.168.2.118"
HTTP_PORT = 80
BRIDGE_ID = "001788FFFE23BFC2"
UUID = "2f402f80-da50-11e1-9b23-001788255acc"
MCAST_GRP = "239.255.255.250"
MCAST_PORT = 1900

RESPONSE_TEMPLATE = (
    "HTTP/1.1 200 OK\r\n"
    "HOST: 239.255.255.250:1900\r\n"
    "EXT:\r\n"
    "CACHE-CONTROL: max-age=100\r\n"
    f"LOCATION: http://{HOST_IP}:{HTTP_PORT}/description.xml\r\n"
    "SERVER: Linux/3.14.0 UPnP/1.0 IpBridge/1.24.0\r\n"
    f"hue-bridgeid: {BRIDGE_ID}\r\n"
    "ST: {st}\r\n"
    f"USN: uuid:{UUID}{{usn_suffix}}\r\n"
    "\r\n"
)


def main() -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", MCAST_PORT))

    mreq = struct.pack("4s4s", socket.inet_aton(MCAST_GRP), socket.inet_aton(HOST_IP))
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)

    print(
        f"SSDP Hue responder listening on {MCAST_GRP}:{MCAST_PORT} "
        f"(advertising http://{HOST_IP}:{HTTP_PORT}/description.xml)",
        flush=True,
    )

    while True:
        data, addr = sock.recvfrom(4096)
        text = data.decode("utf-8", errors="ignore")
        if "M-SEARCH" not in text:
            continue

        # Respond to Hue/UPnP discovery searches
        if any(
            k in text
            for k in (
                "ssdp:all",
                "upnp:rootdevice",
                "urn:schemas-upnp-org:device:basic:1",
                "urn:schemas-upnp-org:device:Basic:1",
            )
        ):
            print(f"Received M-SEARCH from {addr[0]}:{addr[1]}", flush=True)
            targets = [
                ("upnp:rootdevice", "::upnp:rootdevice"),
                (f"uuid:{UUID}", ""),
                ("urn:schemas-upnp-org:device:basic:1", ""),
            ]
            for st, suffix in targets:
                payload = RESPONSE_TEMPLATE.format(st=st, usn_suffix=suffix).encode("utf-8")
                sock.sendto(payload, addr)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)

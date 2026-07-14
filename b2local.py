#!/usr/bin/env python3
"""
b2local.py — Local SOCKS5 forwarder for B2Proxy.

Listens on localhost:10991 (unauthenticated SOCKS5),
forwards to B2Proxy gateway with credentials embedded.
Run BEFORE starting registration. Kill with Ctrl+C.

Usage:
  uv run python b2local.py              # uses config.json b2proxy section
  uv run python b2local.py --port 10991 # custom port
"""

import json, os, socket, struct, sys, threading

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_b2proxy():
    with open(CONFIG_PATH) as f:
        cfg = json.load(f)
    b2 = cfg.get("b2proxy") or {}
    return {
        "host": (b2.get("gateway_host") or "us.rrp.bestgo.work").strip(),
        "port": int(b2.get("gateway_port") or 10000),
        "user": (b2.get("username") or "").strip(),
        "pwd": (b2.get("password") or "").strip(),
    }


def socks5_handshake(client, b2):
    """SOCKS5 handshake: accept no-auth, tell client we need user/pass."""
    ver, nmethods = struct.unpack("!BB", client.recv(2))
    methods = client.recv(nmethods)
    # We advertise no authentication (0x00) but the real auth happens upstream
    client.send(struct.pack("!BB", 5, 0))  # SOCKS5, no auth
    # Read the actual request
    ver, cmd, rsv, atyp = struct.unpack("!BBBB", client.recv(4))
    if cmd != 1:  # CONNECT
        client.send(struct.pack("!BBBBBBBBBB", 5, 7, 0, 1, 0, 0, 0, 0, 0, 0))
        return None, None
    if atyp == 1:  # IPv4
        addr = socket.inet_ntoa(client.recv(4))
    elif atyp == 3:  # Domain name
        length = struct.unpack("!B", client.recv(1))[0]
        addr = client.recv(length).decode()
    elif atyp == 4:  # IPv6
        addr = socket.inet_ntop(socket.AF_INET6, client.recv(16))
    else:
        return None, None
    port = struct.unpack("!H", client.recv(2))[0]
    return addr, port


def forward(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except Exception:
        pass
    finally:
        try: src.close()
        except: pass
        try: dst.close()
        except: pass


def handle_client(client, b2):
    try:
        target_host, target_port = socks5_handshake(client, b2)
        if not target_host:
            return
        # Connect to B2Proxy gateway
        b2_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        b2_sock.settimeout(30)
        b2_sock.connect((b2["host"], b2["port"]))
        # Send HTTP CONNECT with credentials
        auth = f"{b2['user']}:{b2['pwd']}"
        import base64
        auth_b64 = base64.b64encode(auth.encode()).decode()
        connect_req = (
            f"CONNECT {target_host}:{target_port} HTTP/1.1\r\n"
            f"Host: {target_host}:{target_port}\r\n"
            f"Proxy-Authorization: Basic {auth_b64}\r\n"
            f"Proxy-Connection: Keep-Alive\r\n"
            f"\r\n"
        )
        b2_sock.sendall(connect_req.encode())
        # Read response
        resp = b2_sock.recv(4096)
        if b"200" not in resp[:12]:
            print(f"  [b2local] CONNECT failed: {resp[:100]}")
            return
        # Reply to client: SOCKS5 success
        client.send(struct.pack("!BBBBBBBBBB", 5, 0, 0, 1, 0, 0, 0, 0, 0, 0))
        # Bidirectional forwarding
        t1 = threading.Thread(target=forward, args=(client, b2_sock), daemon=True)
        t2 = threading.Thread(target=forward, args=(b2_sock, client), daemon=True)
        t1.start()
        t2.start()
        t1.join()
        t2.join()
    except Exception as e:
        print(f"  [b2local] error: {e}")
    finally:
        try: client.close()
        except: pass


def main():
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 10991
    b2 = load_b2proxy()
    if not b2["user"] or not b2["pwd"]:
        print("[b2local] ERROR: b2proxy username/password not configured in config.json")
        sys.exit(1)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(50)
    print(f"[b2local] Listening SOCKS5 on 127.0.0.1:{port}")
    print(f"[b2local] Forwarding -> {b2['host']}:{b2['port']} (user={b2['user']})")
    print(f"[b2local] Press Ctrl+C to stop")

    try:
        while True:
            client, addr = server.accept()
            t = threading.Thread(target=handle_client, args=(client, b2), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\n[b2local] Stopped")
    finally:
        server.close()


if __name__ == "__main__":
    main()

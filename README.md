# mitm-reverse-tunnel

Starts mitmproxy (mitmweb by default) with proxy authentication and exposes it through a reverse SSH tunnel to your own server. Auto-reconnects. For your own devices and network only.

## Install

    pip install mitmproxy

Needs Python 3.8+ and the OpenSSH client.

## Run

    python3 mitm_reverse_tunnel.py user@your-server --key ~/.ssh/id_ed25519

It prints a random proxy user/password. Without `--expose`, the port only listens on the server's localhost.

To reach it from a phone, add `--expose` and on the server set `GatewayPorts clientspecified` in `/etc/ssh/sshd_config`, restart sshd, and open the port (default 18080) in the firewall.

## Options

- `--mode mitmweb|mitmdump|mitmproxy` (default mitmweb; UI at http://127.0.0.1:8081)
- `--local-port` (8080), `--remote-port` (18080)
- `--user`, `--password` (random if omitted)
- `--expose` bind 0.0.0.0 on the server
- `--no-mitm` tunnel to a mitmproxy you already run
- `--mitm-args "..."` extra mitmproxy args

## iPhone

Wi-Fi > Configure Proxy > Manual: server IP, port 18080, authentication on with the printed credentials. Open http://mitm.it, install the CA, and trust it in Settings > General > About > Certificate Trust Settings.

## Notes

- Proxy credentials travel unencrypted; prefer WireGuard/Tailscale and skip `--expose` when you can.
- Vercel can't host this (HTTP only, no raw TCP).

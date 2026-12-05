# mitm-reverse-tunnel

Reverse SSH tunnel (Python, stdlib only) that keeps a mitmproxy listener reachable through your own SSH server. Auto-reconnects with backoff.

For use on your own devices and network only.

## Usage

1. On your machine:

       mitmweb --listen-port 8080 --proxyauth user:LongPassword

2. On the server, only if using `--expose`, add to `/etc/ssh/sshd_config`:

       GatewayPorts clientspecified

   Then restart sshd and open the remote port in the firewall.

3. Start the tunnel:

       python3 mitm_reverse_tunnel.py user@your-server --key ~/.ssh/id_ed25519 --expose --auth-enabled

Without `--expose` the remote port binds to the server's 127.0.0.1 only (safer; reach it via VPN or SSH).

## Options

- `--local-host` / `--local-port` (default 127.0.0.1:8080)
- `--remote-port` (default 18080)
- `--expose` bind 0.0.0.0 on the server (requires `--auth-enabled`)
- `--auth-enabled` confirms mitmproxy runs with `--proxyauth`

## iPhone

Wi-Fi > Configure Proxy > Manual: server IP, port 18080, authentication on. Then open http://mitm.it, install the CA, and trust it in Settings > General > About > Certificate Trust Settings.

## Notes

- `--proxyauth` sends credentials in clear text; prefer WireGuard/Tailscale when possible.
- Vercel cannot host this: it only passes HTTP, not raw TCP.

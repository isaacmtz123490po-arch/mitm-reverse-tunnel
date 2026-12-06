#!/usr/bin/env bash
# Run on your VPS as root: sudo bash setup_server.sh "ssh-ed25519 AAAA... your-public-key"
# Creates a restricted 'tunnel' user (no shell, only remote port forwarding)
# and enables GatewayPorts so a phone can reach the forwarded port.
set -euo pipefail
PORT="${REMOTE_PORT:-18080}"
PUBKEY="${1:-}"
[ "$(id -u)" -eq 0 ] || { echo "Run as root"; exit 1; }
[ -n "$PUBKEY" ] || { echo "Usage: sudo bash $0 \"<ssh public key>\""; exit 1; }

id tunnel &>/dev/null || useradd -m -s /usr/sbin/nologin tunnel
install -d -m 700 -o tunnel -g tunnel /home/tunnel/.ssh
echo "restrict,port-forwarding,permitlisten=\"0.0.0.0:${PORT}\" ${PUBKEY}" > /home/tunnel/.ssh/authorized_keys
chown tunnel:tunnel /home/tunnel/.ssh/authorized_keys
chmod 600 /home/tunnel/.ssh/authorized_keys

cat > /etc/ssh/sshd_config.d/99-mitm-tunnel.conf <<CONF
Match User tunnel
    GatewayPorts clientspecified
    AllowTcpForwarding remote
    X11Forwarding no
    PermitTTY no
CONF
sshd -t
systemctl restart ssh 2>/dev/null || systemctl restart sshd

if command -v ufw >/dev/null && ufw status | grep -q active; then ufw allow "${PORT}/tcp"; fi
echo "Done. Port ${PORT} is open. From your machine run:"
echo "  python3 mitm_reverse_tunnel.py tunnel@<server-ip> --key <private-key> --expose --remote-port ${PORT}"

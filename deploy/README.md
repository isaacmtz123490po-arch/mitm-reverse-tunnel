# deploy/

- `setup_server.sh`: run once on the VPS (as root). Creates a restricted `tunnel` user that can only open port 18080, enables GatewayPorts for that user, opens the firewall.
- `mitm-tunnel.service`: systemd user service for your home Linux machine / Raspberry Pi so the tunnel starts on boot and restarts on failure.

Steps:
1. `ssh-keygen -t ed25519 -f ~/.ssh/mitm_tunnel -N ""` on your machine.
2. On the VPS: `sudo bash setup_server.sh "$(cat mitm_tunnel.pub)"`
3. On your machine: `pip install mitmproxy`, then run the script (or install the service).
4. iPhone proxy: VPS IP, port 18080, user/password you set.

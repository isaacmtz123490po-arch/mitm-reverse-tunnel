# Free setup with Tailscale (no VPS, no Vercel)

1. Install Tailscale on your computer/Raspberry Pi and on the iPhone; log in with the same account (free plan).
2. On the computer: `pip install mitmproxy`
3. Run: `python3 run_proxy.py --ca /path/to/your/mitmproxy-ca.pem`
   - Listens only on the Tailscale IP (never on all interfaces).
   - Prints proxy user/password; applies header rules from `rules.json`.
4. iPhone: Wi-Fi > Configure Proxy > Manual: server = the printed Tailscale IP, port 8080, authentication on.
   Works at home and away, as long as Tailscale is on.
5. Open http://mitm.it in Safari, install the profile, then trust it in
   Settings > General > About > Certificate Trust Settings.

Keep the CA private key (mitmproxy-ca.pem) out of Git and Vercel.

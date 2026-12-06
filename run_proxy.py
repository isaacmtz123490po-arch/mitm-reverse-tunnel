#!/usr/bin/env python3
"""Run mitmproxy with YOUR existing CA and header rules, listening only on your Tailscale IP.

Needs: pip install mitmproxy ; Tailscale installed and logged in on this machine and on the phone.
Usage:  python3 run_proxy.py --ca /path/to/mitmproxy-ca.pem
The CA private key stays on this machine. Never commit it to a repo.
"""
import argparse, os, secrets, shutil, stat, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent


def tailscale_ip():
    exe = shutil.which("tailscale")
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "ip", "-4"], capture_output=True, text=True, timeout=10).stdout.split()
        return out[0] if out else None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ca", help="your mitmproxy-ca.pem (key + cert). Copied to ~/.mitmproxy if given")
    ap.add_argument("--host", help="listen IP (default: your Tailscale IPv4)")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--mode", choices=["mitmweb", "mitmdump"], default="mitmweb")
    ap.add_argument("--user", default="mitm")
    ap.add_argument("--password", default=None, help="random if omitted")
    ap.add_argument("--rules", default=str(here / "rules.json"))
    a = ap.parse_args()

    host = a.host or tailscale_ip()
    if not host:
        sys.exit("No Tailscale IP found. Install/login to Tailscale or pass --host.")
    if host in ("0.0.0.0", "::"):
        sys.exit("Refusing to listen on all interfaces; use your Tailscale IP.")

    confdir = Path.home() / ".mitmproxy"
    confdir.mkdir(exist_ok=True)
    if a.ca:
        src = Path(a.ca).expanduser()
        if not src.is_file():
            sys.exit(f"CA file not found: {src}")
        dst = confdir / "mitmproxy-ca.pem"
        shutil.copyfile(src, dst)
        os.chmod(dst, stat.S_IRUSR | stat.S_IWUSR)
        print(f"CA installed at {dst}")
    elif not (confdir / "mitmproxy-ca.pem").exists():
        print("No CA found: mitmproxy will generate a new one in ~/.mitmproxy.")

    exe = shutil.which(a.mode)
    if not exe:
        sys.exit(f"{a.mode} not found. Run: pip install mitmproxy")

    pw = a.password or secrets.token_urlsafe(16)
    cmd = [exe, "--listen-host", host, "--listen-port", str(a.port),
           "--proxyauth", f"{a.user}:{pw}", "-s", str(here / "header_rules.py")]
    if a.mode == "mitmweb":
        cmd.append("--no-web-open-browser")
    os.environ["HEADER_RULES"] = str(Path(a.rules).resolve())

    print(f"\nPhone proxy -> server: {host}  port: {a.port}  user: {a.user}  password: {pw}")
    print("Then open http://mitm.it on the phone, install the CA and trust it.\n", flush=True)
    sys.exit(subprocess.call(cmd))


if __name__ == "__main__":
    main()

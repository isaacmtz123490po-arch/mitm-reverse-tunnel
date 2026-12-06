#!/usr/bin/env python3
"""Run mitmproxy (mitmweb/mitmdump) and expose it through a reverse SSH tunnel.

Starts mitmproxy with proxy authentication (random password unless given),
then keeps a reverse SSH tunnel to your own server, reconnecting on failure.
Requires: Python 3.8+, OpenSSH client, and `pip install mitmproxy`.
"""
import argparse, os, secrets, shutil, signal, subprocess, sys, time
from pathlib import Path

stopping = False


def stop(*_):
    global stopping
    stopping = True


def terminate(p):
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ssh_target", help="user@your-server")
    ap.add_argument("--key", required=True, help="SSH private key path")
    ap.add_argument("--mode", choices=["mitmweb", "mitmdump", "mitmproxy"], default="mitmweb")
    ap.add_argument("--local-port", type=int, default=8080, help="mitmproxy listen port")
    ap.add_argument("--remote-port", type=int, default=18080, help="port opened on the server")
    ap.add_argument("--user", default="mitm", help="proxy auth username")
    ap.add_argument("--password", default=None, help="proxy auth password (random if omitted)")
    ap.add_argument("--expose", action="store_true",
                    help="bind 0.0.0.0 on the server (needs GatewayPorts clientspecified); "
                         "otherwise only server localhost")
    ap.add_argument("--no-mitm", action="store_true", help="don't start mitmproxy; tunnel to one already running")
    ap.add_argument("--rules", default=None, help="header rules JSON (default: rules.json next to this script)")
    ap.add_argument("--mitm-args", default="", help="extra args for mitmproxy, quoted")
    a = ap.parse_args()

    key = Path(a.key).expanduser()
    if not key.is_file():
        ap.error(f"SSH key not found: {key}")
    if shutil.which("ssh") is None:
        sys.exit("OpenSSH client 'ssh' not found.")

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    mitm = None
    if not a.no_mitm:
        exe = shutil.which(a.mode)
        if not exe:
            sys.exit(f"{a.mode} not found. Install it: pip install mitmproxy")
        pw = a.password or secrets.token_urlsafe(16)
        cmd = [exe, "--listen-host", "127.0.0.1", "--listen-port", str(a.local_port),
               "--proxyauth", f"{a.user}:{pw}"] + a.mitm_args.split()
        here = Path(__file__).resolve().parent
        rules = Path(a.rules).expanduser().resolve() if a.rules else here / "rules.json"
        if (here / "header_rules.py").is_file():
            cmd += ["-s", str(here / "header_rules.py")]
            os.environ["HEADER_RULES"] = str(rules)
        if a.mode == "mitmweb":
            cmd += ["--no-web-open-browser"]
        mitm = subprocess.Popen(cmd)
        time.sleep(2)
        if mitm.poll() is not None:
            sys.exit("mitmproxy failed to start (is the port in use?).")
        print(f"\nProxy auth -> user: {a.user}  password: {pw}\n", flush=True)

    bind = "0.0.0.0" if a.expose else "127.0.0.1"
    delay = 2
    try:
        while not stopping:
            if mitm and mitm.poll() is not None:
                print("mitmproxy exited.", file=sys.stderr)
                break
            ssh = subprocess.Popen([
                "ssh", "-N", "-T", "-i", str(key),
                "-o", "BatchMode=yes", "-o", "ExitOnForwardFailure=yes",
                "-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=3",
                "-R", f"{bind}:{a.remote_port}:127.0.0.1:{a.local_port}", a.ssh_target])
            print(f"Tunnel up: {a.ssh_target} {bind}:{a.remote_port} -> localhost:{a.local_port}", flush=True)
            started = time.time()
            while ssh.poll() is None and not stopping and not (mitm and mitm.poll() is not None):
                time.sleep(0.5)
            terminate(ssh)
            if stopping or (mitm and mitm.poll() is not None):
                break
            delay = 2 if time.time() - started > 60 else min(delay * 2, 60)
            print(f"Tunnel dropped; retrying in {delay}s.", flush=True)
            time.sleep(delay)
    finally:
        terminate(mitm)


if __name__ == "__main__":
    main()

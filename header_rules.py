"""mitmproxy addon: set/remove headers on requests/responses per domain.

Rules come from the JSON file in env HEADER_RULES (default: rules.json next to this file).
Each rule: {"domain": "example.com", "on": "request"|"response",
            "action": "set"|"remove", "header": "X-Name", "value": "..."}
A rule applies to the domain and its subdomains; domain \"*\" applies to all traffic. Rules without a domain are ignored.
"""
import json, os
from pathlib import Path
from mitmproxy import http

PATH = Path(os.environ.get("HEADER_RULES", Path(__file__).with_name("rules.json")))


def load_rules():
    try:
        data = json.loads(PATH.read_text())
    except (OSError, ValueError):
        return []
    return [r for r in data.get("rules", []) if r.get("domain") and r.get("header")]


def matches(host, domain):
    host, domain = host.lower(), domain.lower().lstrip(".")
    if domain == "*":
        return True
    return host == domain or host.endswith("." + domain)


def apply(rules, msg, host, stage):
    for r in rules:
        if r.get("on", "request") != stage or not matches(host, r["domain"]):
            continue
        if r.get("action", "set") == "remove":
            msg.headers.pop(r["header"], None)
        else:
            msg.headers[r["header"]] = str(r.get("value", ""))


class HeaderRules:
    def request(self, flow: http.HTTPFlow):
        apply(load_rules(), flow.request, flow.request.pretty_host, "request")

    def response(self, flow: http.HTTPFlow):
        apply(load_rules(), flow.response, flow.request.pretty_host, "response")


addons = [HeaderRules()]

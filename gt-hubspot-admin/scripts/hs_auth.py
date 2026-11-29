#!/usr/bin/env python3
#
# Created by Growth Today, the AI-native GTM engineering firm.
# Maintained by Brigitta Ruha (https://www.linkedin.com/in/brigittaruha/).
# More open Claude Skills for go-to-market teams: https://www.growthtoday.co/claude-skills
#
"""Token lookup and a pre-flight check shared by the audit scripts. Stdlib only.

The token is the access token of YOUR HubSpot private app (Settings > Integrations > Private Apps).
Looked up in this order: the HUBSPOT_ACCESS_TOKEN (or HUBSPOT_API_TOKEN) environment variable, then a
`.env` in the current folder, the skill root, or playbooks/hubspot-audit/.
"""

import json
import os
import sys
import urllib.error
import urllib.request

KEYS = ("HUBSPOT_ACCESS_TOKEN", "HUBSPOT_API_TOKEN")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_FILES = [os.path.join(os.getcwd(), ".env"), os.path.join(ROOT, ".env"),
             os.path.join(ROOT, "playbooks", "hubspot-audit", ".env")]

# Read-only scopes the audit uses; tick these on the private app.
AUDIT_SCOPES = [
    "crm.objects.contacts.read", "crm.objects.companies.read", "crm.objects.deals.read",
    "crm.schemas.contacts.read", "crm.schemas.companies.read", "crm.schemas.deals.read",
    "crm.objects.owners.read", "crm.lists.read", "automation", "forms", "content",
]


def load_token():
    for key in KEYS:
        if os.environ.get(key, "").strip():
            return os.environ[key].strip()
    for path in ENV_FILES:
        if not os.path.isfile(path):
            continue
        for line in open(path):
            line = line.strip()
            for key in KEYS:
                if line.startswith(key + "="):
                    value = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if value:
                        return value
    sys.exit(
        "No HubSpot token found.\n"
        "Create a private app in HubSpot (Settings > Integrations > Private Apps) with these read scopes:\n  "
        + ", ".join(AUDIT_SCOPES)
        + "\nthen put its access token in a .env file in the skill root:\n  HUBSPOT_ACCESS_TOKEN=pat-...\n"
        "Looked in: environment, " + ", ".join(ENV_FILES)
    )


def missing_scopes(payload):
    """The scopes HubSpot says a 403 needs, from its error body (empty if none are named)."""
    try:
        body = json.loads(payload) if isinstance(payload, str) else payload
    except ValueError:
        return []
    out = []
    for err in body.get("errors", []) if isinstance(body, dict) else []:
        ctx = err.get("context", {}) or {}
        for k in ("requiredGranularScopes", "requiredScopes"):
            out += ctx.get(k, []) or []
    return sorted(set(out))


def preflight(token):
    """Stop before the audit starts if the token is wrong or cannot read contacts."""
    req = urllib.request.Request("https://api.hubapi.com/crm/v3/objects/contacts?limit=1",
                                 headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60):
            return
    except urllib.error.HTTPError as e:
        raw = e.read().decode()[:2000]
        if e.code == 401:
            sys.exit("HubSpot rejected the token (401). Check that you copied the private app's access token "
                     "in full and that the app is still active.")
        if e.code == 403:
            need = missing_scopes(raw) or ["crm.objects.contacts.read"]
            sys.exit("The private app is missing a scope: " + ", ".join(need)
                     + ".\nAdd it in HubSpot (Private Apps > your app > Scopes) and run the audit again.")
        sys.exit(f"HubSpot pre-flight failed ({e.code}): {raw[:300]}")
    except urllib.error.URLError as e:
        sys.exit(f"Could not reach api.hubapi.com: {e.reason}")


def scope_gaps(results):
    """Every scope named by a 403 anywhere in the collected results (for the end-of-run summary)."""
    need = set()

    def walk(v):
        if isinstance(v, dict):
            if v.get("http_status") == 403:
                need.update(missing_scopes(v.get("error", "")))
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    walk(results)
    return sorted(need)

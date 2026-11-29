#!/usr/bin/env python3
#
# Created by Growth Today, the AI-native GTM engineering firm.
# Maintained by Brigitta Ruha (https://www.linkedin.com/in/brigittaruha/).
# More open Claude Skills for go-to-market teams: https://www.growthtoday.co/claude-skills
#
"""Connect to YOUR Salesforce org. Three ways in, tried in this order:

1. Salesforce CLI session (no password in any file): `sf org login web --alias myorg`, then SF_ORG=myorg.
   With no SF_* settings at all, the CLI's default org is used. SF_ACCESS_TOKEN + SF_INSTANCE_URL also work.
2. Connected app with a private key (JWT): SF_CONSUMER_KEY + SF_PRIVATE_KEY_FILE + SF_USERNAME (+ SF_DOMAIN).
3. Username + password + security token: SF_USERNAME + SF_PASSWORD + SF_SECURITY_TOKEN (+ SF_DOMAIN).

Settings come from the environment or a .env in the current folder, the skill root, or this playbook's folder.
"""

import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYBOOK = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PLAYBOOK))


def load_env():
    try:
        from dotenv import load_dotenv
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt (in the skill root)")
    for path in (os.path.join(os.getcwd(), ".env"), os.path.join(ROOT, ".env"), os.path.join(PLAYBOOK, ".env")):
        if os.path.isfile(path):
            load_dotenv(path, override=False)


def env(name):
    return (os.getenv(name) or "").strip()


def cli_session(org):
    if not shutil.which("sf"):
        return None
    cmd = ["sf", "org", "display", "--json"] + (["--target-org", org] if org else [])
    out = subprocess.run(cmd, capture_output=True, text=True)
    try:
        res = json.loads(out.stdout).get("result", {})
    except ValueError:
        return None
    if res.get("accessToken") and res.get("instanceUrl"):
        return res["instanceUrl"], res["accessToken"]
    if org:
        sys.exit(f"The Salesforce CLI has no usable session for '{org}'. Run: sf org login web --alias {org}")
    return None


def connect():
    load_env()
    try:
        from simple_salesforce import Salesforce
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt (in the skill root)")
    domain = env("SF_DOMAIN") or "login"
    try:
        if env("SF_ACCESS_TOKEN") and env("SF_INSTANCE_URL"):
            return Salesforce(instance_url=env("SF_INSTANCE_URL"), session_id=env("SF_ACCESS_TOKEN"))
        if env("SF_ORG"):
            url, token = cli_session(env("SF_ORG")) or (None, None)
            if not url:
                sys.exit("SF_ORG is set but the Salesforce CLI (sf) is not installed. Install it, or use another sign-in way.")
            return Salesforce(instance_url=url, session_id=token)
        if env("SF_CONSUMER_KEY") and env("SF_PRIVATE_KEY_FILE"):
            if not env("SF_USERNAME"):
                sys.exit("JWT sign-in needs SF_USERNAME (the user the connected app signs in as).")
            return Salesforce(username=env("SF_USERNAME"), consumer_key=env("SF_CONSUMER_KEY"),
                              privatekey_file=env("SF_PRIVATE_KEY_FILE"), domain=domain)
        if env("SF_USERNAME") and env("SF_PASSWORD"):
            return Salesforce(username=env("SF_USERNAME"), password=env("SF_PASSWORD"),
                              security_token=env("SF_SECURITY_TOKEN"), domain=domain)
        session = cli_session(None)
        if session:
            return Salesforce(instance_url=session[0], session_id=session[1])
    except Exception as e:  # noqa: BLE001 - show the reason, not a traceback
        sys.exit(f"Salesforce sign-in failed: {e}")
    sys.exit(
        "No Salesforce sign-in found. Easiest: install the Salesforce CLI, run `sf org login web --alias myorg`,\n"
        "then set SF_ORG=myorg in a .env in the skill root. Other ways: see .env.example."
    )


def preflight(sf):
    """Stop before the audit if the session cannot read through the API."""
    try:
        sf.query("SELECT Id FROM User LIMIT 1")
    except Exception as e:  # noqa: BLE001
        sys.exit("Signed in, but the API read failed: " + str(e)[:300]
                 + "\nThe user needs the 'API Enabled' permission and read access to Lead, Contact, Account, "
                 "Opportunity and User.")

# Changelog

All notable changes to the `gt-hubspot-admin` skill are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versions use
[SemVer](https://semver.org/) (patch = fix, minor = additive, major = breaking
layout/restructure).

## [v2.1.0] - 2026-11-29

Run the audit on your own HubSpot with your own private app token.

### Added
- **README:** "Run the audit on your own HubSpot", five steps from private app to report, with the exact read scopes the audit needs.
- **scripts/hs_auth.py:** one token lookup for the audit scripts (environment variable, then a `.env` in the current folder, the skill root, or `playbooks/hubspot-audit/`) and a pre-flight check.

### Changed
- The audit stops at once on a wrong token or a missing scope and names what to fix; at the end it lists any scope a section still lacked.
- `audit_gaps.py` picks the activity-date properties the portal actually has, so it works on any portal.
- `audit_gaps.py` and `audit_emails.py` say to run `audit_portal.py` first instead of failing.
- Playbook scripts also read the skill-root `.env` (a `.env` in the playbook folder still takes precedence); `.env.example`, `SKILL.md` and the audit playbook now name one place for the token.

---

*Created by [Growth Today](https://www.growthtoday.co), the AI-native GTM engineering firm. Maintained by [Brigitta Ruha](https://www.linkedin.com/in/brigittaruha/). More open Claude Skills for go-to-market teams: https://www.growthtoday.co/claude-skills*

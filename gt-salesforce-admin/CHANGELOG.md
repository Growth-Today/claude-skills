# Changelog

All notable changes to the `gt-salesforce-admin` skill are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versions use
[SemVer](https://semver.org/) (patch = fix, minor = additive, major = breaking
layout/restructure).

## [v2.1.0] - 2026-11-29

Run the audit on your own Salesforce org, with or without a password in a file.

### Added
- **README:** "Run the audit on your own Salesforce", five steps from sign-in to report, with the permissions the audit needs.
- **playbooks/salesforce-audit/scripts/sf_auth.py:** three sign-ins, tried in order: a Salesforce CLI session (`SF_ORG`, or the CLI's default org), a connected app with a private key (JWT), or username + password + security token.

### Changed
- The audit stops at once with a clear message if sign-in fails or the user cannot read through the API.
- `.env.example`, `SKILL.md` and the audit playbook describe the three sign-ins; the audit playbook runs the shipped script instead of writing a new one.

---

*Created by [Growth Today](https://www.growthtoday.co), the AI-native GTM engineering firm. Maintained by [Brigitta Ruha](https://www.linkedin.com/in/brigittaruha/). More open Claude Skills for go-to-market teams: https://www.growthtoday.co/claude-skills*

# GT Salesforce Admin

A comprehensive Salesforce CRM administration skill for Claude, built by [Growth Today](https://www.growthtoday.co). A master router orchestrates **52 playbooks across 8 sub-skills** covering audit, data hygiene, data model, segmentation, opportunities & sales, automation (Flow), reporting, security & access, and governance/integrations.

## Install

```bash
npx skills add Growth-Today/claude-skills gt-salesforce-admin
```

Or copy the `gt-salesforce-admin/` folder into your `.claude/skills/`. Walkthrough: **https://www.growthtoday.co/claude-skills/gt-salesforce-admin**

## Run the audit on your own Salesforce

1. Pick a sign-in (no password in a file needed for the first two):
   - **Salesforce CLI (easiest):** install the [Salesforce CLI](https://developer.salesforce.com/tools/salesforcecli), run `sf org login web --alias myorg`, then put `SF_ORG=myorg` in `.env`.
   - **Connected app with a private key (JWT):** `SF_CONSUMER_KEY`, `SF_PRIVATE_KEY_FILE`, `SF_USERNAME`.
   - **Username + password + security token:** `SF_USERNAME`, `SF_PASSWORD`, `SF_SECURITY_TOKEN` (often blocked where SSO or MFA is enforced).
2. In the skill folder copy `.env.example` to `.env` and fill in your choice.
3. The user needs **API Enabled**, and read access to Lead, Contact, Account, Opportunity and User (counts cover only the records this user can see, so use a user with org-wide read access, e.g. **View All Data**, for a full picture). The audit only reads (`COUNT()` queries).
4. Ask Claude to "run a Salesforce audit", or run it yourself from the skill folder:
   ```bash
   pip install -r requirements.txt && python3 playbooks/salesforce-audit/scripts/audit_org.py
   ```
5. The graded report lands in `reports/salesforce-audit-<date>.md`.

A failed sign-in or a missing permission stops the run with a message that names what to fix.

## Structure

```
gt-salesforce-admin/
├── SKILL.md                 ← master router (auto-loaded)
├── .claude/skills/          ← 8 sub-skills, each a gt-SKILL.md router
│   ├── sf-data-hygiene/ · sf-data-model/ · sf-segmentation/
│   ├── sf-opportunities-sales/ · sf-automation-flow/ · sf-reporting/
│   └── sf-security-access/ · sf-governance-integrations/
├── playbooks/               ← 52 playbooks (shared; sub-skills route to them)
├── requirements.txt · .env.example · README.md · LICENSE
```

## Coverage — 52 playbooks across 8 sub-skills

| Sub-skill | Playbooks |
|---|---|
| sf-data-hygiene | 13 |
| sf-data-model | 6 |
| sf-segmentation | 5 |
| sf-opportunities-sales | 7 |
| sf-automation-flow | 5 |
| sf-reporting | 3 |
| sf-security-access | 3 |
| sf-governance-integrations | 6 |
| Cross-cutting (audit, implementation plan, weekly & quarterly) | 4 |

## Safety

Scripts sign in with what you put in `.env` (a Salesforce CLI session, a connected app key, or username + password + token; see above). No credentials are stored in the skill. Export a backup before destructive operations (Recycle Bin is ~15 days).

## License

MIT — see [LICENSE](LICENSE).

---

Created by [Growth Today](https://www.growthtoday.co) — AI-native GTM engineering firm. Maintained and updated by [Brigitta Ruha](https://www.linkedin.com/in/brigittaruha/). More open Claude Skills for go-to-market teams: https://www.growthtoday.co/claude-skills

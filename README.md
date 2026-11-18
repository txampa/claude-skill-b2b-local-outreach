# b2b-local-outreach

![b2b-local-outreach banner](banner.png)

A [Claude Code](https://claude.ai/code) skill for building end-to-end B2B outreach pipelines targeting local businesses — from raw lead data to legally compliant, culturally calibrated email sequences.

Works for any vertical. Any country. Any language.

---

## What it covers

Most cold email tools help you write emails. This skill covers the full pipeline:

```
Source leads      →  Google Maps, directories, LinkedIn
Discover emails   →  Scrape Impressum, Aviso Legal, Mentions Légales, contact pages
Store & dedup     →  SQLite / Supabase lead DB — upsert by domain, no duplicates
Score with intent →  Weighted formula: revenue proxy + digital maturity + intent signals + ICP fit
Audit business    →  Find observable problems (broken forms, missing SEO, dead social) to reference
Personalize       →  Specific, verifiable opener — not a template
Sequence          →  3-email structure + contact form fallback
Comply            →  Country gate first: where cold email to businesses is illegal, it stops and suggests another channel
Track & classify  →  Log replies, classify intent with Claude, improve next campaign
```

---

## What's new in v2.1

**Country gate before any copy.** v2 said B2B cold email was fine across the EU with an opt-out link. It isn't:
Spain (LSSI art. 21), Germany (UWG §7) and Italy (Codice privacy art. 130) require prior consent for email
marketing, businesses included. The skill now checks the lead's country first. In those countries, and in
any country it has no rule for, it won't write a cold sequence or a contact-form pitch: it explains why and
proposes a channel that isn't email. GDPR legitimate interest covers storing the data, not sending the email.

## What's new in v2

**Lead database** — Store leads in SQLite or Supabase instead of CSV. Dedup by domain. Never scrape the same business twice. Build a proprietary dataset that improves over time.

**Intent-based scoring** — v1 scored by review count (proxy for size). v2 scores by intent: Meta Ads Library (are they spending?), job openings (are they growing?), recent Google Business activity, and digital maturity signals — all observable without paid tools.

**Business audit for personalization** — v1 said "use an observable signal." v2 specifies exactly what to look for: broken contact forms, missing meta descriptions, dead social accounts, hidden pricing, empty Google Business profiles. Reference the specific problem in your opener — that's what converts.

**Contact form channel** — Discover contact form URLs as a fallback when email isn't found. Includes message format and DB logging.

**Reply classification** — Log every reply, classify intent with Claude Haiku (`interested / not_now / no / unsubscribe`), update lead status automatically, and query patterns to improve future campaigns.

---

## Example prompts

```
"Build a lead pipeline for hotels in Lyon — scrape Google Maps, find emails from Mentions Légales pages, score by intent signals"
"Can I cold-email restaurants in Madrid? If not, what channel should I use?"
"Import this CSV of 200 restaurants in Paris into the lead DB and show me Priority A leads"
"Audit the website for restaurant.fr and write a personalized Email 1 referencing a specific problem"
"Write a 3-email cold sequence for auto workshops in Austin, tone for US market"
"Classify these replies and update the DB with the intent labels"
"What's the legal basis for cold email in Canada? Do I need consent?"
"Show me which verticals have the highest reply rate from the DB"
"My Email 2 follow-up isn't getting replies — what angle should I try instead?"
```

---

## Included scripts

| Script | What it does |
|--------|-------------|
| `db/schema.sql` | Lead DB schema — SQLite and Supabase compatible |
| `scripts/import_leads.py` | Import CSV → DB with dedup + v2 scoring |
| `scripts/classify_replies.py` | Classify unprocessed replies with Claude Haiku |

```bash
# Set up DB
sqlite3 leads.db < db/schema.sql

# Import a CSV of leads
python scripts/import_leads.py my_leads.csv --db leads.db --country ES

# Classify replies after a campaign
ANTHROPIC_API_KEY=sk-... python scripts/classify_replies.py --db leads.db
```

---

## Verticals covered

Hotels · Auto workshops · Restaurants & cafés · Hair salons & spas · Gyms & fitness studios · Retail boutiques

The qualification criteria, decision maker profiles, pain points, buying triggers, and objection handling are documented for each vertical.

---

## Languages & markets

Email templates and cultural calibration for: **English** (US / UK) · **German** · **French** · **Spanish** · **Italian**

Cultural tone guide covers: formality level, email length, what to avoid, and register calibration by market.

---

## Legal compliance

Can you cold-email a business without prior consent?

| Country | Law | Answer |
|---------|-----|--------|
| Spain | LSSI-CE art. 21 | ❌ No (exception: existing customers, similar products) |
| Germany | UWG §7(2) Nr. 2 | ❌ No (B2B relaxation applies to phone only) |
| Italy | Codice privacy art. 130 | ❌ Treat as no (regulator requires consent from companies too) |
| France | CPCE L.34-5 | ✅ If the subject relates to their profession, with opt-out |
| UK | PECR | ✅ Companies and LLPs · ❌ sole traders and some partnerships |
| USA | CAN-SPAM | ✅ Address + working opt-out |
| Canada | CASL | ⚠️ Only with implied consent (published address, relevant to their role) |
| Anywhere else | — | ❓ The skill stops until you check that country's law |

Contact-form pitches follow the same rule as email. Not legal advice: check the current law before a real campaign.

---

## Installation

```bash
git clone https://github.com/txampa/claude-skill-b2b-local-outreach \
  ~/.claude/skills/b2b-local-outreach
```

Claude Code discovers skills automatically from `~/.claude/skills/`. The skill activates when you mention cold outreach, B2B prospecting, lead generation, local businesses, Impressum scraping, lead database, reply tracking, or multilingual email.

---

## Requirements

- [Claude Code](https://claude.ai/code)
- Python 3.10+ (for scripts — requires `anthropic` for reply classification)
- SQLite (built into Python) or a Supabase project (for hosted DB)
- Google Maps API key (optional — for Places API lead sourcing)
- An email sending tool (Instantly, Brevo, Mailgun, or similar)

---

## Credits

Created by [@Txampa](https://github.com/txampa) - JeanOnCode.

Built from real outreach campaigns across European and US markets. Covers the practical gaps between "write a cold email" and "run a compliant, improving pipeline at scale."

---

## License

MIT — free to use, modify, and distribute. See [LICENSE.txt](LICENSE.txt).

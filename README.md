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
Qualify leads     →  Score by rating, reviews, vertical signals
Personalize       →  Observable signal technique — never sound like a template
Sequence          →  3-email structure with timing and breakup email
Comply            →  GDPR, CAN-SPAM, CASL rules per country
Automate          →  n8n workflows + Google Sheets tracking
```

---

## Example prompts

```
"Build a lead pipeline for hotels in Berlin — scrape Google Maps, find emails from Impressum pages, score by rating"
"Write a 3-email cold sequence for auto workshops in Austin, tone for US market"
"I have a CSV of 200 restaurants in Paris — generate personalized outreach in French, GDPR-compliant"
"What's the legal basis for cold email in Canada? Do I need consent?"
"Score these leads and tell me which ones to prioritize"
"My Email 2 follow-up isn't getting replies — what angle should I try instead?"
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

Country-specific guidance for:

| Country / Region | Framework | Notes |
|-----------------|-----------|-------|
| EU (all) | GDPR — Legitimate Interest | B2B permitted with opt-out |
| Germany | UWG + GDPR | Stricter — Impressum emails usable |
| France | LCEN + GDPR | Professional capacity required |
| Spain | LSSI-CE | Opt-out mandatory |
| UK | PECR | Sole traders = individuals (consent required) |
| USA | CAN-SPAM | Least restrictive — address + opt-out |
| Canada | CASL | Most restrictive — implied consent required |

---

## Email discovery

The skill includes Python and Node.js code for discovering contact emails from legal pages:

- URL patterns for every country (`/impressum`, `/aviso-legal`, `/mentions-legales`, etc.)
- Email extraction regex with false-positive filtering
- Prioritization logic (owner email > business email > generic)

---

## Installation

```bash
git clone https://github.com/txampa/claude-skill-b2b-local-outreach \
  ~/.claude/skills/b2b-local-outreach
```

Claude Code discovers skills automatically from `~/.claude/skills/`. The skill activates when you mention cold outreach, B2B prospecting, lead generation, local businesses, Impressum scraping, or multilingual email.

---

## Requirements

- [Claude Code](https://claude.ai/code)
- Python 3.8+ or Node.js 18+ (for email discovery scripts)
- Google Maps API key (optional — for Places API lead sourcing)
- An email sending tool (Instantly, Brevo, Mailgun, or similar)

---

## Credits

Created by [@Txampa](https://github.com/txampa) - JeanOnCode.

Built from real outreach campaigns across European and US markets. Covers the practical gaps between "write a cold email" and "run a compliant pipeline at scale."

---

## License

MIT — free to use, modify, and distribute. See [LICENSE.txt](LICENSE.txt).

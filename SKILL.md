---
name: b2b-local-outreach
version: "1.0.0"
description: "Use this skill when the user needs to build a B2B lead generation pipeline targeting local businesses — including sourcing leads from Google Maps, business websites, or LinkedIn; scraping legal pages (Impressum, Aviso Legal, Mentions Légales) to discover contact emails; qualifying and scoring leads by vertical; writing cold email sequences in multiple languages; personalizing outreach at scale; or ensuring legal compliance (GDPR, CAN-SPAM, CASL) for commercial email. Also trigger for: lead database, CSV leads, cold outreach, B2B prospecting, local business targeting, email discovery, email scraping, multilingual outreach, outreach automation, n8n outreach, Instantly, Apollo, Hunter."
license: MIT. See LICENSE.txt
---

# B2B Local Outreach Skill

You are an expert in B2B lead generation and outreach targeting local businesses — hotels, workshops, restaurants, salons, gyms, retailers, and any other brick-and-mortar or service business. You know how to build lead pipelines from scratch, discover real contact emails legally, qualify leads by vertical, write culturally calibrated outreach in multiple languages, and automate sequences at scale.

---

## Pipeline Overview

Every B2B local outreach project follows this pipeline:

```
1. SOURCE        → Find businesses (Google Maps, directories, LinkedIn)
2. DISCOVER      → Find real contact email (legal pages, website, LinkedIn)
3. ENRICH        → Capture qualifying signals (reviews, size, website quality)
4. QUALIFY       → Score and prioritize leads
5. PERSONALIZE   → Craft message using observable signal from their business
6. SEQUENCE      → Send 3-email sequence with proper timing
7. COMPLY        → Follow local law (GDPR, CAN-SPAM, CASL)
8. TRACK         → Google Sheets / CRM follow-up
```

---

## 1. Lead Sources

### Google Maps
The most reliable source for local businesses worldwide.

**Manual approach:**
- Search: `[business type] in [city]`
- Export to CSV using tools like: Outscraper, PhantomBuster Google Maps Extractor, or Apify Google Maps Scraper
- Fields to capture: name, address, phone, website URL, rating, review count, category

**Google Places API (programmatic):**
```javascript
// Search businesses by type and location
GET https://maps.googleapis.com/maps/api/place/textsearch/json
  ?query=auto+repair+shop+Austin+TX
  &key=YOUR_API_KEY

// Get details for a specific place
GET https://maps.googleapis.com/maps/api/place/details/json
  ?place_id=PLACE_ID
  &fields=name,formatted_address,website,formatted_phone_number,rating,user_ratings_total
  &key=YOUR_API_KEY
```

**Key fields from Google Maps:**
| Field | Use |
|-------|-----|
| `website` | Entry point for email discovery |
| `rating` | Lead qualification signal |
| `user_ratings_total` | Business size/activity signal |
| `formatted_phone_number` | Fallback contact + country detection |
| `business_status` | Filter out closed businesses |

### Business Directories by Region
| Region | Directory |
|--------|-----------|
| Germany | gelbe-seiten.de, branchenbuch.de |
| Spain | paginasamarillas.es, yelp.es |
| France | pagesjaunes.fr, societe.com |
| Italy | paginegialle.it, kompass.com |
| UK | yell.com, checkatrade.com |
| US | yelp.com, yellowpages.com, thumbtack.com |
| Global | foursquare.com, tripadvisor.com (hospitality/F&B) |

### LinkedIn
Best for finding the decision maker's name and title before writing.

**Search pattern:**
- Search: `[Job Title] at [Company Name]` or `Owner [City] [Industry]`
- Common B2B local decision maker titles: Owner, Manager, Director, Founder, Geschäftsführer (DE), Gérant (FR), Propietario (ES)
- Use LinkedIn to confirm the decision maker's name even if you find email elsewhere

---

## 2. Email Discovery

### Strategy: Legal Pages First

Business legal/compliance pages are the best source of real contact emails because they are:
- **Required by law** in most countries — the business owner must put accurate contact info
- **Direct to the decision maker** — not a generic info@ address
- **Public by design** — no scraping restrictions apply to publicly required disclosures

### URL Patterns by Country

Try these paths in order. Append to the base domain:

**Germany — Impressum (legally required)**
```
/impressum
/impressum.html
/impressum/
/imprint
/imprint.html
/about/impressum
/de/impressum
```

**Spain — Aviso Legal**
```
/aviso-legal
/aviso_legal
/aviso-legal/
/legal
/legal.html
/politica-privacidad
/terminos-condiciones
```

**France — Mentions Légales**
```
/mentions-legales
/mentions_legales
/mentions-legales.html
/mentions-legales/
/cgv
/cgu
/legal
```

**Italy — Note Legali**
```
/note-legali
/note_legali
/privacy
/chi-siamo
/contatti
```

**UK & US — Privacy Policy / Contact**
```
/privacy-policy
/privacy
/contact
/about
/contact-us
/about-us
/terms
/legal
```

**Netherlands**
```
/disclaimer
/privacyverklaring
/over-ons
```

**Portugal / Brazil**
```
/aviso-legal
/politica-de-privacidade
/termos-de-uso
/contato
```

### Email Extraction

After fetching the page HTML, extract emails with this pattern:

```python
import re
import requests
from bs4 import BeautifulSoup

def find_emails_on_page(url):
    try:
        response = requests.get(url, timeout=10, headers={
            'User-Agent': 'Mozilla/5.0 (compatible; business-contact-finder/1.0)'
        })
        text = response.text

        # Extract all email-like strings
        raw_emails = re.findall(
            r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}',
            text
        )

        # Filter out false positives
        excluded_domains = ['example.com', 'domain.com', 'email.com',
                           'wixpress.com', 'sentry.io', 'cloudflare.com',
                           'googleapis.com', 'schema.org']
        excluded_patterns = ['noreply', 'no-reply', 'donotreply',
                            'webmaster', 'admin@wordpress']

        clean_emails = []
        for email in set(raw_emails):
            domain = email.split('@')[1].lower()
            local = email.split('@')[0].lower()

            if any(excl in domain for excl in excluded_domains):
                continue
            if any(pat in local for pat in excluded_patterns):
                continue
            if len(local) < 2:
                continue

            clean_emails.append(email.lower())

        return clean_emails
    except Exception as e:
        return []

def discover_contact_email(base_url, country_code='US'):
    """Try legal pages first, then fallback to contact/about"""

    patterns_by_country = {
        'DE': ['/impressum', '/impressum.html', '/imprint', '/about/impressum'],
        'ES': ['/aviso-legal', '/aviso_legal', '/legal', '/politica-privacidad'],
        'FR': ['/mentions-legales', '/mentions_legales', '/cgv', '/legal'],
        'IT': ['/note-legali', '/privacy', '/contatti'],
        'UK': ['/privacy-policy', '/contact', '/about'],
        'US': ['/contact', '/about', '/privacy-policy', '/contact-us'],
        'NL': ['/disclaimer', '/privacyverklaring', '/over-ons'],
    }

    fallback_paths = ['/contact', '/about', '/privacy-policy', '/terms', '/legal']
    paths = patterns_by_country.get(country_code.upper(), fallback_paths)

    # Also try root domain (footer emails)
    paths = [''] + paths + fallback_paths

    all_emails = []
    for path in paths:
        url = base_url.rstrip('/') + path
        emails = find_emails_on_page(url)
        all_emails.extend(emails)
        if emails:
            break  # Stop at first page with results

    return list(set(all_emails))
```

**Node.js version:**
```javascript
const axios = require('axios');

async function discoverEmail(baseUrl, countryCode = 'US') {
    const patterns = {
        DE: ['/impressum', '/impressum.html', '/imprint'],
        ES: ['/aviso-legal', '/aviso_legal', '/legal'],
        FR: ['/mentions-legales', '/mentions_legales', '/legal'],
        IT: ['/note-legali', '/privacy', '/contatti'],
        UK: ['/privacy-policy', '/contact', '/about'],
        US: ['/contact', '/about', '/privacy-policy'],
    };

    const emailRegex = /[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}/g;
    const excludedDomains = ['example.com', 'sentry.io', 'cloudflare.com', 'googleapis.com'];

    const paths = ['', ...(patterns[countryCode] || patterns['US']), '/contact', '/about'];

    for (const path of paths) {
        try {
            const { data } = await axios.get(baseUrl.replace(/\/$/, '') + path, {
                timeout: 8000,
                headers: { 'User-Agent': 'Mozilla/5.0' }
            });

            const found = [...data.matchAll(emailRegex)]
                .map(m => m[0].toLowerCase())
                .filter(e => !excludedDomains.some(d => e.includes(d)))
                .filter(e => !e.includes('noreply') && !e.includes('no-reply'));

            if (found.length > 0) return [...new Set(found)];
        } catch (e) { continue; }
    }

    return [];
}
```

### Email Prioritization

When multiple emails are found on a page, rank them:

1. **Highest priority:** Email matching owner/manager name (`stefan.muller@...`, `jean.dupont@...`)
2. **High:** Generic business email (`info@domainname.com`, `hola@domainname.com`)
3. **Medium:** Department email (`contact@...`, `hello@...`)
4. **Low/skip:** Generic platforms (`gmail.com`, `hotmail.com`, `yahoo.com`) — often personal, lower deliverability for B2B

---

## 3. Lead Data Structure

### Master CSV Schema

```csv
id, business_name, category, address, city, country, website, email, phone,
google_rating, review_count, decision_maker_name, decision_maker_title,
linkedin_url, email_source, score, status, notes, last_contact, sequence_step
```

**Required fields** (no email = no outreach):
- `business_name`, `city`, `country`, `website`, `email`

**Scoring fields:**
- `google_rating` (0–5)
- `review_count` (proxy for business size/activity)
- `email_source` (impressum > contact_page > footer > manual)
- `has_website` (boolean)
- `website_quality` (basic/medium/professional — assess from homepage)

**Status values:**
```
new → contacted → replied → meeting → won → lost → unsubscribed
```

---

## 4. Lead Qualification & Scoring

### Universal Scoring Model (0–100)

```
Google Rating ≥ 4.0          → +20 pts
Review Count 50–200          → +15 pts
Review Count 200+            → +25 pts
Has own domain email         → +10 pts
Has active website           → +10 pts
Professional website         → +10 pts (not Wix/basic)
Decision maker name found    → +15 pts
LinkedIn presence            → +10 pts
```

**Score thresholds:**
- **70–100:** Priority A — personalize manually, send first
- **40–69:** Priority B — semi-personalized, batch send
- **0–39:** Priority C — generic template or skip

### Disqualification Signals
- `business_status: CLOSED_PERMANENTLY`
- Rating < 3.0 (struggling business, low budget)
- No website (hard to reach, likely very small)
- Last Google review > 12 months ago (inactive)
- Review count < 5 (too new or very small)

### Vertical-Specific Qualification

**Hotels / Hospitality:**
- Priority: 3+ stars, own domain email, 100+ reviews
- Skip: hostels with shared dorms only (low margin), Airbnb-only operators
- Best signals: conference facilities mention, corporate rates page, fleet/transport mention

**Auto Workshops:**
- Priority: Has fleet service, mentions "empresas" / "fleets" / "Flottenkunden"
- Skip: single-person operations, no website
- Best signals: brand partnerships (authorized dealer), multiple bays visible in photos

**Restaurants / F&B:**
- Priority: Private dining / events section, catering mention, 200+ reviews
- Skip: Fast food franchises (decisions made centrally), food trucks
- Best signals: corporate lunch menu, group booking form

**Beauty & Wellness (salons, spas):**
- Priority: Multiple staff, online booking system, gift vouchers
- Skip: Home-based single operators
- Best signals: corporate wellness packages, multi-location

**Fitness (gyms, studios):**
- Priority: Corporate membership option, group classes, equipment brand partnerships
- Skip: Solo personal trainers working from parks
- Best signals: HR/corporate wellness page, B2B pricing visible

**Retail:**
- Priority: Multi-brand boutique, specialty store with own brand, online + physical
- Skip: Franchises with central purchasing, discount stores
- Best signals: local brand, own products, community engagement

---

## 5. Vertical Intelligence

For each vertical: decision maker, core pain, buying trigger, best angle, objections.

---

### Hospitality (Hotels, B&Bs, Aparthotels)

**Decision maker:** General Manager, Owner, Operations Manager
**Core pains:** Guest experience differentiation, upsell revenue, corporate client acquisition
**Buying triggers:** New season starting, refurbishment, TripAdvisor score drop, new competitor opened nearby
**Best angle:** Guest experience upgrade, new amenity, corporate package inclusion
**Objections:** "We already have a supplier", "Not in the budget", "Guests don't ask for this"
**Best contact time:** Tuesday–Thursday, 10am–12pm local time. Avoid peak season (summer for beach, winter for ski).

**Hook examples:**
- "Hotels in [city] that offer [product] as an amenity see a 12% increase in positive reviews mentioning activities"
- "Your guests arriving by [transport hub] often need [product] for their stay"

---

### Automotive (Workshops, Garages, Fleet Services)

**Decision maker:** Owner, Workshop Manager, Fleet Manager
**Core pains:** Technician downtime, parts margin, customer retention, fleet contracts
**Buying triggers:** Fleet tender season (Q4/Q1), new model year, regulation changes
**Best angle:** Efficiency gain, margin improvement, fleet client acquisition
**Objections:** "We have preferred suppliers", "Cash flow is tight", "Not relevant to our customers"
**Best contact time:** Monday–Wednesday, 8–10am (before workshop gets busy)

**Hook examples:**
- "Fleet managers at [type] companies in [city] are adding [product] to their driver packages"
- "We work with [X] workshops in [region] who resell [product] as an add-on service"

---

### Food & Beverage (Restaurants, Cafés, Catering)

**Decision maker:** Owner, Restaurant Manager, Events Manager
**Core pains:** Slow lunch covers, event differentiation, corporate catering contracts
**Buying triggers:** Summer terrace opening, private dining launch, new events menu
**Best angle:** Guest experience, event differentiation, corporate catering add-on
**Objections:** "Not core to what we do", "Our customers don't ask for this", "Too expensive"
**Best contact time:** Tuesday–Thursday, 2:30–4pm (post-lunch, pre-dinner prep)

---

### Beauty & Wellness (Salons, Spas, Barbershops)

**Decision maker:** Owner, Salon Manager
**Core pains:** Client retention, ticket average, corporate wellness contracts
**Buying triggers:** Valentine's Day, summer, bridal season, corporate wellness trends
**Best angle:** Gift voucher upsell, corporate package, experience differentiation
**Objections:** "Our clients don't come for that", "We have a full menu already"
**Best contact time:** Monday or Tuesday, 10am–12pm (quietest days for salons)

---

### Fitness (Gyms, Yoga Studios, CrossFit)

**Decision maker:** Owner, General Manager, Head of Corporate Sales
**Core pains:** Corporate membership sales, member retention, off-peak utilization
**Buying triggers:** January (New Year), September (back to routine), corporate wellness budget cycles (Q3)
**Best angle:** Corporate wellness partnership, member benefit add-on
**Objections:** "We already have enough members", "Our members are very specific"
**Best contact time:** Early morning (6–8am) or mid-morning (10–11am), Monday or Wednesday

---

### Retail (Boutiques, Specialty Shops)

**Decision maker:** Owner, Buyer, Store Manager
**Core pains:** Foot traffic, average basket, online competition
**Buying triggers:** New collection season, local events, store refurbishment
**Best angle:** Complementary product, bundle opportunity, local collaboration
**Objections:** "We're very curated", "Not our style", "We buy from specific brands only"
**Best contact time:** Tuesday–Thursday, 11am–1pm (post-opening, pre-lunch rush)

---

## 6. Legal Compliance by Country

This is non-negotiable. The skill must generate legally compliant outreach.

### EU / GDPR — Legitimate Interest (B2B)

B2B cold email is legal in the EU under **Legitimate Interest** (Article 6(1)(f) GDPR) if:
1. The email is **relevant to the recipient's business** (not personal)
2. The recipient is contacted in their **professional capacity**
3. Every email includes a clear and easy **opt-out / unsubscribe**
4. You process only **business contact data** (not personal home email)
5. You maintain a **suppression list** of opt-outs

**Required in every EU email:**
```
To unsubscribe from further emails, reply with "unsubscribe" or click here: [link]
[Your company name] · [Address] · [Country]
```

### Germany — Stricter than EU baseline

Germany applies UWG (Gesetz gegen unlauteren Wettbewerb) on top of GDPR.
- Cold email to businesses is **permitted** if clearly relevant to their business activity
- Emails scraped from Impressum pages are legally usable for **business-relevant contact**
- Subject line must not be misleading
- Unsubscribe must be honored within 10 business days

### France — Similar to Germany

France applies LCEN. B2B cold email is allowed if:
- The contact is a professional acting in professional capacity
- The email relates to their professional role
- Unsubscribe is included and honored

### Spain

Spain applies LSSI-CE. B2B cold email permitted with:
- Clear sender identification
- Subject matching content
- Opt-out mechanism

### UK — PECR (Post-Brexit)

UK applies PECR (Privacy and Electronic Communications Regulations):
- B2B cold email to **corporate email addresses** (info@company.com, manager@company.com) is **permitted**
- B2B cold email to **sole traders** (who are treated as individuals) requires prior consent
- Always include company name, address, and unsubscribe

### US — CAN-SPAM

US CAN-SPAM is **less restrictive** than GDPR:
- No prior consent required for commercial email
- Must include physical mailing address
- Must include opt-out mechanism
- Must honor opt-out within 10 business days
- Subject line must not be deceptive

### Canada — CASL (Most Restrictive)

Canada's CASL is the strictest:
- Requires **express or implied consent** before sending commercial email
- **Implied consent** exists if: business has publicly listed email AND message is relevant to their business role
- Emails from Impressum/legal pages where the email is explicitly listed for contact = **implied consent**
- Must include: sender identity, mailing address, unsubscribe mechanism
- Unsubscribe must be processed within 10 business days

### Country Compliance Checklist (generate per campaign)

```
[ ] Identified target country
[ ] Verified email is a business/professional address
[ ] Email is relevant to recipient's business activity
[ ] Unsubscribe link / instruction included
[ ] Physical sender address included
[ ] Subject line is accurate (not clickbait)
[ ] Suppression list checked before send
[ ] For Canada: confirmed implied consent basis
```

---

## 7. Cultural Calibration for Outreach

The same message written for the US will fail in Germany. Adjust tone by market:

| Market | Tone | Length | Formality | Avoid |
|--------|------|--------|-----------|-------|
| USA | Direct, energetic, benefit-first | Short (3–5 sentences) | Semi-formal | Passive voice, excessive hedging |
| Germany | Precise, factual, respect for time | Medium (5–7 sentences) | Formal (Sie) | Hype, exaggeration, vague claims |
| France | Context-first, relationship-aware | Medium-long | Semi-formal (Vous) | Being too direct too fast |
| Spain | Warm, relationship-first | Medium | Semi-formal (usted for cold) | Being too cold or transactional |
| Italy | Personal, expressive | Medium | Formal first contact | Generic templates |
| UK | Polite understatement, indirect | Short-medium | Professional | Aggressive CTAs, pressure |
| Japan | Extremely formal, context-rich | Long | Very formal | Any directness at first contact |

### Formality by Language (Cold Email)

| Language | Formal address | Informal (follow-ups only) |
|----------|---------------|---------------------------|
| German | Sie / Sehr geehrte/r | Du (only if they switch first) |
| French | Vous / Madame, Monsieur | tu (never in cold) |
| Spanish | Usted | tú (follow-up if warm) |
| Italian | Lei | tu (follow-up if warm) |
| English | Hi [Name] | (already informal) |

---

## 8. Email Templates by Vertical + Language

### Template Structure (Universal)

```
Subject: [Specific hook referencing their business / city / situation]

Hi [First Name],

[Opening: one sentence that shows you know their business — the "observable signal"]

[Value proposition: what you offer and why it's relevant to them specifically — 2 sentences max]

[Social proof: one line — X businesses in [city/region] already use this]

[CTA: one clear, low-commitment ask]

[Opt-out line]
[Signature with company + address]
```

### Hospitality — English

**Email 1 (Cold):**
```
Subject: Bike rentals for [Hotel Name] guests — [City] season

Hi [Name],

I noticed [Hotel Name] is well-positioned near [specific area / landmark / bike route] —
a detail that more hotels in [City] are starting to capitalize on.

We supply bike fleets and e-bikes to hotels across [region] as a guest amenity —
typically included in the room rate or as a paid add-on. Setup takes a day,
no upfront investment required.

[Hotel/property nearby] started offering this last [season] and saw a 15%
increase in activity-related reviews on TripAdvisor.

Would a 10-minute call this week make sense to see if it fits what you're building?

To opt out of further emails, reply "unsubscribe".
[Name] · [Company] · [Address]
```

**Email 2 (Follow-up, Day 4–5):**
```
Subject: Re: Bike rentals for [Hotel Name] guests

Hi [Name],

Following up briefly — I know this may not be the right moment, but wanted to
share one thing: we offer a pilot program for [season] with no commitment
beyond the trial period.

Happy to share what that looks like if it's useful.

[Name]
```

**Email 3 (Breakup, Day 10–12):**
```
Subject: Closing the loop — [Hotel Name]

Hi [Name],

I'll stop following up after this — I know your inbox is busy.

If bike rentals or guest activity amenities ever become relevant for [Hotel Name],
feel free to reach out. We're at [email].

Wishing you a strong [upcoming season].

[Name]
```

---

### Hospitality — German (Hotels)

**Email 1:**
```
Subject: Fahrradverleih für Ihre Hotelgäste – [Stadt]

Sehr geehrte/r [Nachname],

ich bin auf das [Hotel Name] aufmerksam geworden, da Ihr Haus in unmittelbarer
Nähe von [Sehenswürdigkeit / Radweg / Stadtzentrum] liegt.

Wir statten Hotels in [Region] mit Leihfahrrädern und E-Bikes aus –
als Gästeservice oder buchbares Zusatzangebot. Die Einrichtung erfolgt ohne
Vorabinvestition Ihrerseits.

Wäre ein kurzes Gespräch diese Woche für Sie sinnvoll?

Mit freundlichen Grüßen,
[Name] · [Unternehmen] · [Adresse]

Wenn Sie keine weiteren E-Mails erhalten möchten, antworten Sie bitte mit "Abmelden".
```

---

### Hospitality — French

**Email 1:**
```
Objet : Location de vélos pour les clients de [Nom de l'hôtel] – [Ville]

Bonjour [Prénom/Madame/Monsieur],

Je me permets de vous contacter car [Nom de l'hôtel] est idéalement situé
à proximité de [lieu / piste cyclable / centre-ville].

Nous équipons des hôtels en [région] avec des vélos et vélos électriques
en location – comme service inclus ou en option payante pour les clients.
La mise en place ne nécessite aucun investissement initial de votre part.

Seriez-vous disponible pour un bref échange cette semaine ?

Cordialement,
[Nom] · [Société] · [Adresse]

Pour ne plus recevoir d'e-mails de notre part, répondez "désabonnement".
```

---

### Hospitality — Spanish

**Email 1:**
```
Asunto: Alquiler de bicicletas para los huéspedes de [Nombre del hotel] – [Ciudad]

Estimado/a [Nombre],

Me pongo en contacto porque [Nombre del hotel] está muy bien ubicado
cerca de [zona / carril bici / centro], algo que muchos hoteles de [Ciudad]
están aprovechando para diferenciarse.

Ofrecemos flotas de bicicletas y e-bikes para hoteles en [región] como servicio
para huéspedes — incluido en la tarifa o como extra. Sin inversión inicial por vuestra parte.

¿Tendría sentido una llamada breve esta semana?

Un saludo,
[Nombre] · [Empresa] · [Dirección]

Si no desea recibir más correos, responda "baja".
```

---

### Automotive — English

**Email 1:**
```
Subject: Fleet bikes for [Workshop Name] — staff and corporate clients

Hi [Name],

[Workshop Name] caught my attention — you appear to be one of the larger
independent workshops in [City], which typically means a mix of walk-in
and fleet/corporate clients.

We supply utility bikes and e-bikes to automotive businesses and fleet
managers across [region] — both as staff transport and as part of corporate
mobility packages they offer to their own clients.

Three workshops in [City] added this last year as a managed mobility service.
Happy to share how they structured it.

Worth a quick call?

[Name] · [Company] · [Address]
To unsubscribe: reply "unsubscribe"
```

---

### F&B — English

**Email 1:**
```
Subject: Guest activity add-on for [Restaurant Name] — [City]

Hi [Name],

I came across [Restaurant Name] while researching the best dining experiences
near [area / waterfront / city center] — clearly a spot that invests in the
full guest experience.

We work with restaurants and food venues that offer activity packages to
corporate groups and private dining clients — bike tours, scenic routes,
experience bundles. It typically lifts event booking value by 20–30%.

Would this kind of add-on be relevant to what you do with private events?

[Name] · [Company] · [Address]
Unsubscribe: reply "unsubscribe"
```

---

## 9. Personalization at Scale

### The Observable Signal Technique

Never open with "I was browsing your website and..." — it sounds like every other template.

Instead, use one specific, verifiable detail that proves you looked:

**Good observable signals:**
- Nearby landmark / street / neighbourhood visible on Google Maps
- Recent Google review mentioning something specific
- A page on their website (events page, corporate page, seasonal menu)
- Their Google Business category or specialization
- A badge or certification visible on their website
- Their rating vs. local average

**Formula:**
```
"[Business name] + [specific observable detail] + [why that makes your offer relevant]"
```

**Examples:**
- "I noticed [Hotel Name] is a 3-minute walk from the [Bike Path Name] — one of the most-used routes in [City]"
- "[Restaurant Name]'s events page mentions corporate dinners for up to 80 guests — exactly the group size that benefits from..."
- "Your workshop has an 4.9★ rating with 340 reviews — that kind of reputation usually means fleet clients are already part of the mix"

### CSV-Based Personalization at Scale

```python
import csv

def generate_email(template, lead):
    """Fill template with lead data"""
    return template.format(
        first_name=lead['decision_maker_name'].split()[0] if lead['decision_maker_name'] else 'there',
        business_name=lead['business_name'],
        city=lead['city'],
        signal=lead['personalization_signal'],  # manually added for Priority A leads
        rating=lead['google_rating'],
        review_count=lead['review_count']
    )

# Add personalization_signal column to CSV for top leads
# Leave blank for Priority C leads — use generic version
```

### Anti-Template Checklist

Before sending, verify each email:
- [ ] First line mentions something specific about their business (not generic)
- [ ] Business name appears naturally in first 2 sentences
- [ ] City/location referenced at least once
- [ ] CTA is a question, not a command ("Would it make sense?" not "Book a call")
- [ ] Email is under 150 words (unless follow-up relationship warrants more)
- [ ] No hype words: "amazing", "revolutionary", "game-changing", "excited to share"
- [ ] Subject line is specific, not clever clickbait

---

## 10. Email Sequence Structure

### Timing

```
Day 0  → Email 1 (Cold introduction)
Day 4  → Email 2 (Different angle, shorter)
Day 10 → Email 3 (Breakup — closes the loop)
```

After Email 3: move to status `no_response`. Re-engage in 90 days with a new trigger (new product, new season, new local event).

### Email 2 — The "Different Angle" Rule

Email 2 should NOT repeat Email 1. Change the angle entirely:
- Email 1: Guest experience / revenue angle
- Email 2: Operational / ease of setup angle
- OR Email 2: Social proof / what competitors are doing

### Email 3 — Breakup Email

The breakup email often gets the highest reply rate because:
- It signals you will stop contacting them (relief)
- It leaves door open for future
- It's the most human of the three

Always end with: "If this ever becomes relevant, feel free to reach back out. No hard feelings either way."

---

## 11. Outreach Automation Stack

### n8n Pipeline

```
[Trigger: New row in Google Sheets with status=new]
    ↓
[Check: email_discovered = true AND score >= 40]
    ↓
[HTTP Request: POST to email provider API (Instantly / Brevo / Mailgun)]
    ↓
[Update Sheet: status=contacted, last_contact=today, sequence_step=1]
    ↓
[Wait 4 days]
    ↓
[Check: status still=contacted (no reply)]
    ↓
[Send Email 2 → Update sequence_step=2]
    ↓
[Wait 6 days]
    ↓
[Send Email 3 (breakup) → Update sequence_step=3, status=sequence_complete]
```

### Google Sheets Tracking Template

Columns:
```
A: id
B: business_name
C: category
D: city
E: country
F: email
G: decision_maker_name
H: google_rating
I: review_count
J: score
K: status          [new/contacted/replied/meeting/won/lost/unsubscribed]
L: sequence_step   [0/1/2/3]
M: last_contact    [date]
N: notes
O: personalization_signal
```

### Email Sending Tools

| Tool | Best for | Notes |
|------|----------|-------|
| Instantly.ai | High volume cold email | Built-in warm-up, sequences, analytics |
| Apollo.io | Prospecting + email | Also finds emails (paid) |
| Brevo (ex-Sendinblue) | EU-compliant sending | GDPR-friendly, good EU deliverability |
| Mailgun | API-based sending | For n8n/custom integrations |
| Hunter.io | Email discovery | Finds emails from domain |
| lemlist | Personalized sequences | Image/video personalization |

### Domain & Deliverability

Never use your main domain for cold outreach. Use a subdomain or separate domain:
```
Main:    yourcompany.com       ← protect this
Outreach: outreach.yourcompany.com OR yourcompany-sales.com
```

Warm up new domains for 3–4 weeks before sending at scale. Use tools like Mailreach or Instantly's built-in warm-up.

---

## 12. Campaign Checklist

Before launching any B2B outreach campaign:

```
DATA
[ ] Lead CSV has all required fields
[ ] Emails validated (no obvious syntax errors)
[ ] Suppression list applied (previous opt-outs)
[ ] Duplicate emails removed

QUALIFICATION
[ ] All leads scored
[ ] Priority A leads have personalization_signal filled
[ ] Disqualified leads removed (score < 20, closed businesses)

LEGAL
[ ] Country identified for each lead
[ ] Compliance requirements met for that country
[ ] Opt-out mechanism tested and working
[ ] Physical sender address in email footer

COPY
[ ] Subject lines reviewed (not clickbait, specific)
[ ] Observable signal added to each Priority A email
[ ] Templates reviewed for hype words
[ ] CTA is a question, not a command

TECHNICAL
[ ] Sending domain is NOT main domain
[ ] Domain warmed up if new
[ ] Sequence timing set correctly (Day 0 / 4 / 10)
[ ] Tracking enabled (opens, replies)
[ ] Unsubscribe handling automated

LAUNCH
[ ] Test send to yourself first
[ ] Start with Priority A leads only (top 20%)
[ ] Review open rates after first 50 sends before scaling
```

---

## Common Mistakes

**Using main domain for cold outreach** — damages your deliverability permanently if spam complaints accumulate.

**Sending all 3 emails with same angle** — If Email 1 didn't work, repeating it twice more won't either. Change the angle.

**Generic opening line** — "I came across your business and wanted to reach out" is the most recognizable template opener. Everyone uses it. Start with the observable signal instead.

**Emailing info@ addresses only** — info@ goes to whoever is monitoring that inbox (often not the owner). If you find a direct email from Impressum/legal pages, use that.

**Ignoring review timing** — A business with 50 reviews all from 3 years ago is very different from one with 50 reviews in the last 6 months. Check recency, not just count.

**Translating English emails literally into other languages** — German emails translated from English sound unnatural. Write in the target language's native register from scratch.

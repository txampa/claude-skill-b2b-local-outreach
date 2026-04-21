-- B2B Local Outreach — Lead Database Schema v2
-- Compatible with SQLite and Supabase (PostgreSQL)
-- For Supabase: replace INTEGER PRIMARY KEY AUTOINCREMENT with BIGSERIAL PRIMARY KEY
--               replace TEXT DEFAULT (datetime('now')) with TIMESTAMPTZ DEFAULT NOW()

CREATE TABLE IF NOT EXISTS companies (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    domain               TEXT UNIQUE NOT NULL,
    name                 TEXT NOT NULL,
    category             TEXT,
    address              TEXT,
    city                 TEXT,
    country              TEXT,
    phone                TEXT,
    google_rating        REAL,
    review_count         INTEGER,
    last_review_date     TEXT,
    has_website          INTEGER DEFAULT 1,
    website_quality      TEXT,        -- basic | medium | professional
    ssl                  INTEGER,     -- 0 | 1
    mobile_friendly      INTEGER,     -- 0 | 1
    meta_ads_active      INTEGER,     -- 0 | 1
    job_openings         INTEGER,     -- 0 | 1
    last_google_activity TEXT,        -- date of last review / business post
    linkedin_url         TEXT,
    created_at           TEXT DEFAULT (datetime('now')),
    updated_at           TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS leads (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id           INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    email                TEXT NOT NULL,
    email_source         TEXT,        -- impressum | contact_page | footer | manual
    decision_maker_name  TEXT,
    decision_maker_title TEXT,
    score                INTEGER DEFAULT 0,
    status               TEXT DEFAULT 'new',
    -- status values: new | contacted | replied | meeting | won | lost | unsubscribed | no_response
    personalization_note TEXT,        -- audit finding used in Email 1 opener
    created_at           TEXT DEFAULT (datetime('now')),
    UNIQUE(company_id, email)
);

CREATE TABLE IF NOT EXISTS outreach_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id       INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    sent_at       TEXT DEFAULT (datetime('now')),
    sequence_step INTEGER NOT NULL,  -- 1 | 2 | 3
    channel       TEXT DEFAULT 'email',  -- email | contact_form
    subject       TEXT,
    body_preview  TEXT              -- first 200 chars for reference
);

CREATE TABLE IF NOT EXISTS replies (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id      INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    received_at  TEXT DEFAULT (datetime('now')),
    intent       TEXT,   -- interested | not_now | no | unsubscribe
    raw_text     TEXT,
    notes        TEXT
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_leads_status    ON leads(status);
CREATE INDEX IF NOT EXISTS idx_leads_score     ON leads(score DESC);
CREATE INDEX IF NOT EXISTS idx_companies_city  ON companies(city);
CREATE INDEX IF NOT EXISTS idx_companies_domain ON companies(domain);
CREATE INDEX IF NOT EXISTS idx_outreach_lead   ON outreach_log(lead_id);
CREATE INDEX IF NOT EXISTS idx_replies_intent  ON replies(intent);

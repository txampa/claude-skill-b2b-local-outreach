"""
import_leads.py — Import and deduplicate leads from CSV into the SQLite lead DB.

Usage:
    python scripts/import_leads.py leads.csv --db leads.db --country ES

CSV must have these columns (extras ignored):
    name, website, city, country, category, rating, reviews, email, email_source,
    decision_maker_name, decision_maker_title, linkedin_url

Optional columns (for intent signals — can be filled manually or via enrichment):
    meta_ads_active, job_openings, last_review_date, last_google_activity,
    ssl, mobile_friendly, website_quality
"""

import argparse
import csv
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlparse


def extract_domain(url: str) -> str | None:
    if not url:
        return None
    try:
        if not url.startswith("http"):
            url = f"https://{url}"
        parsed = urlparse(url)
        return parsed.netloc.replace("www.", "").lower().strip("/") or None
    except Exception:
        return None


def calculate_score(row: dict) -> int:
    reviews = int(row.get("reviews") or 0)
    rating = float(row.get("rating") or 0)

    revenue = (
        100 if reviews >= 200 else
        75  if reviews >= 100 else
        50  if reviews >= 50  else
        25  if reviews >= 20  else 0
    )
    if rating >= 4.5:
        revenue = min(100, revenue + 15)

    maturity = (
        (30 if row.get("email") and "@gmail" not in row.get("email", "") and "@hotmail" not in row.get("email", "") else 0) +
        (20 if _bool(row.get("ssl")) else 0) +
        (20 if _bool(row.get("mobile_friendly")) else 0) +
        (15 if row.get("website_quality") == "professional" else 0) +
        (15 if _bool(row.get("has_booking")) else 0)
    )

    intent = (
        (40 if _bool(row.get("meta_ads_active")) else 0) +
        (25 if _bool(row.get("job_openings")) else 0) +
        (20 if _is_recent(row.get("last_google_activity"), days=30) else 0) +
        (15 if _is_recent(row.get("last_review_date"), days=14) else 0)
    )

    icp = (
        (35 if row.get("decision_maker_name") else 0) +
        (25 if row.get("linkedin_url") else 0) +
        (25 if row.get("category") else 0) +
        (15 if row.get("city") else 0)
    )

    return round(revenue * 0.30 + maturity * 0.20 + intent * 0.30 + icp * 0.20)


def _bool(val) -> bool:
    if val is None or val == "":
        return False
    return str(val).strip().lower() in ("1", "true", "yes")


def _is_recent(date_str: str | None, days: int) -> bool:
    if not date_str:
        return False
    from datetime import datetime, timedelta
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            return dt >= datetime.now() - timedelta(days=days)
        except ValueError:
            continue
    return False


def upsert_company(conn: sqlite3.Connection, row: dict) -> int | None:
    domain = extract_domain(row.get("website", ""))
    if not domain:
        return None

    conn.execute("""
        INSERT INTO companies (
            domain, name, category, city, country,
            google_rating, review_count, last_review_date,
            ssl, mobile_friendly, website_quality,
            meta_ads_active, job_openings, last_google_activity,
            linkedin_url
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(domain) DO UPDATE SET
            name                 = excluded.name,
            google_rating        = COALESCE(excluded.google_rating, google_rating),
            review_count         = COALESCE(excluded.review_count, review_count),
            last_review_date     = COALESCE(excluded.last_review_date, last_review_date),
            ssl                  = COALESCE(excluded.ssl, ssl),
            mobile_friendly      = COALESCE(excluded.mobile_friendly, mobile_friendly),
            website_quality      = COALESCE(excluded.website_quality, website_quality),
            meta_ads_active      = COALESCE(excluded.meta_ads_active, meta_ads_active),
            job_openings         = COALESCE(excluded.job_openings, job_openings),
            last_google_activity = COALESCE(excluded.last_google_activity, last_google_activity),
            linkedin_url         = COALESCE(excluded.linkedin_url, linkedin_url),
            updated_at           = datetime('now')
    """, (
        domain,
        row.get("name", ""),
        row.get("category"),
        row.get("city"),
        row.get("country"),
        row.get("rating") or None,
        row.get("reviews") or None,
        row.get("last_review_date") or None,
        1 if _bool(row.get("ssl")) else None,
        1 if _bool(row.get("mobile_friendly")) else None,
        row.get("website_quality") or None,
        1 if _bool(row.get("meta_ads_active")) else None,
        1 if _bool(row.get("job_openings")) else None,
        row.get("last_google_activity") or None,
        row.get("linkedin_url") or None,
    ))

    company_id = conn.execute(
        "SELECT id FROM companies WHERE domain=?", (domain,)
    ).fetchone()
    return company_id[0] if company_id else None


def upsert_lead(conn: sqlite3.Connection, company_id: int, row: dict, score: int) -> None:
    email = (row.get("email") or "").strip().lower()
    if not email or "@" not in email:
        return

    conn.execute("""
        INSERT INTO leads (
            company_id, email, email_source,
            decision_maker_name, decision_maker_title, score
        ) VALUES (?,?,?,?,?,?)
        ON CONFLICT(company_id, email) DO UPDATE SET
            email_source         = COALESCE(excluded.email_source, email_source),
            decision_maker_name  = COALESCE(excluded.decision_maker_name, decision_maker_name),
            decision_maker_title = COALESCE(excluded.decision_maker_title, decision_maker_title),
            score                = excluded.score
    """, (
        company_id,
        email,
        row.get("email_source") or "manual",
        row.get("decision_maker_name") or None,
        row.get("decision_maker_title") or None,
        score,
    ))


def init_db(conn: sqlite3.Connection) -> None:
    schema_path = Path(__file__).parent.parent / "db" / "schema.sql"
    if schema_path.exists():
        conn.executescript(schema_path.read_text())
    else:
        print("Warning: db/schema.sql not found. Run from repo root.", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import leads CSV into SQLite DB")
    parser.add_argument("csv_file", help="Path to leads CSV")
    parser.add_argument("--db", default="leads.db", help="SQLite DB path (default: leads.db)")
    parser.add_argument("--country", default=None, help="Override country for all rows")
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    init_db(conn)

    imported = skipped = updated = 0

    with open(args.csv_file, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if args.country:
                row["country"] = args.country

            company_id = upsert_company(conn, row)
            if company_id is None:
                skipped += 1
                continue

            score = calculate_score(row)
            email = (row.get("email") or "").strip().lower()

            if email and "@" in email:
                existing = conn.execute(
                    "SELECT id FROM leads WHERE company_id=? AND email=?",
                    (company_id, email)
                ).fetchone()
                upsert_lead(conn, company_id, row, score)
                if existing:
                    updated += 1
                else:
                    imported += 1
            else:
                skipped += 1

    conn.commit()
    conn.close()

    total = imported + updated + skipped
    print(f"Done. {total} rows processed → {imported} new, {updated} updated, {skipped} skipped (no domain or email)")

    # Quick score distribution
    conn2 = sqlite3.connect(args.db)
    rows = conn2.execute("""
        SELECT
            SUM(CASE WHEN score >= 70 THEN 1 ELSE 0 END) as priority_a,
            SUM(CASE WHEN score >= 40 AND score < 70 THEN 1 ELSE 0 END) as priority_b,
            SUM(CASE WHEN score < 40 THEN 1 ELSE 0 END) as priority_c
        FROM leads WHERE status='new'
    """).fetchone()
    conn2.close()
    if rows:
        print(f"Score distribution (new leads): A={rows[0]} B={rows[1]} C={rows[2]}")


if __name__ == "__main__":
    main()

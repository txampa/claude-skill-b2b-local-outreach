"""
classify_replies.py — Classify unprocessed replies in the DB using Claude Haiku.

Usage:
    python scripts/classify_replies.py --db leads.db

Reads replies WHERE intent IS NULL, classifies each one,
updates the DB, and updates the lead status accordingly.

Requires: pip install anthropic
ANTHROPIC_API_KEY must be set in environment.
"""

import argparse
import sqlite3

import anthropic

STATUS_MAP = {
    "interested": "replied",
    "not_now": "replied",
    "no": "lost",
    "unsubscribe": "unsubscribed",
}

VALID_INTENTS = {"interested", "not_now", "no", "unsubscribe"}


def classify_reply(client: anthropic.Anthropic, text: str) -> str:
    result = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=20,
        messages=[{
            "role": "user",
            "content": (
                "Classify this cold email reply into exactly one of: "
                "interested | not_now | no | unsubscribe\n\n"
                f"Reply:\n{text[:1000]}\n\n"
                "Respond with only the classification word, nothing else."
            )
        }]
    )
    intent = result.content[0].text.strip().lower()
    return intent if intent in VALID_INTENTS else "no"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="leads.db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    client = anthropic.Anthropic()

    unclassified = conn.execute(
        "SELECT id, lead_id, raw_text FROM replies WHERE intent IS NULL"
    ).fetchall()

    if not unclassified:
        print("No unclassified replies found.")
        conn.close()
        return

    print(f"Classifying {len(unclassified)} replies...")

    for reply_id, lead_id, raw_text in unclassified:
        if not raw_text:
            continue
        intent = classify_reply(client, raw_text)
        new_status = STATUS_MAP.get(intent, "replied")
        print(f"  Reply {reply_id} (lead {lead_id}): {intent} → lead status: {new_status}")

        if not args.dry_run:
            conn.execute(
                "UPDATE replies SET intent=? WHERE id=?", (intent, reply_id)
            )
            conn.execute(
                "UPDATE leads SET status=? WHERE id=?", (new_status, lead_id)
            )

    if not args.dry_run:
        conn.commit()
        print("Done. DB updated.")
    else:
        print("Dry run — no changes written.")

    conn.close()


if __name__ == "__main__":
    main()

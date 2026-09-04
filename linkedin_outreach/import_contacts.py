"""Bulk-import contacts you exported or typed from LinkedIn's own search UI.

This script never talks to LinkedIn -- it only reads a CSV file you provide.
Required CSV columns: name, profile_url, title, mutual_notes (mutual_notes
may be blank per row).

Usage (run from the repo root):

    python -m linkedin_outreach.import_contacts \
        --job-id fnz_lead_analyst_developer_java \
        --csv contacts.csv \
        --company FNZ
"""

import argparse
import csv
import sys
from pathlib import Path

from . import db
from .cli import _use_utf8_stdio

REQUIRED_COLUMNS = {"name", "profile_url", "title", "mutual_notes"}


def main(argv: list[str] | None = None) -> None:
    _use_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job-id", required=True)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--company", help="Applied to every imported row")
    args = parser.parse_args(argv)

    if not args.csv.exists():
        print(f"error: {args.csv} not found", file=sys.stderr)
        sys.exit(1)

    with args.csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            print(
                f"error: CSV is missing required column(s): {', '.join(sorted(missing))}",
                file=sys.stderr,
            )
            sys.exit(1)

        added, skipped = 0, 0
        for row in reader:
            name = (row.get("name") or "").strip()
            url = (row.get("profile_url") or "").strip()
            if not name or not url:
                print(f"  skip (missing name/url): {row}")
                skipped += 1
                continue
            if not url.startswith("http"):
                url = f"https://{url}"
            if db.contact_exists(args.job_id, url):
                print(f"  skip (already tracked): {name}")
                skipped += 1
                continue
            contact = db.add_contact(
                job_id=args.job_id,
                full_name=name,
                linkedin_profile_url=url,
                title=(row.get("title") or "").strip() or None,
                company=args.company,
                mutual_connections_notes=(row.get("mutual_notes") or "").strip() or None,
            )
            print(f"  added #{contact.id}: {contact.full_name}")
            added += 1

    print(f"\nDone: {added} added, {skipped} skipped.")


if __name__ == "__main__":
    main()

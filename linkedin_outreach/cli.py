"""CLI for the LinkedIn outreach tracker.

Nothing in this tool sends anything to LinkedIn or opens a network
connection to linkedin.com. It tracks contacts you found yourself, drafts
message text via a configured LLM provider, and prints exactly what to
copy into LinkedIn's own UI by hand. Run it from the repo root as:

    python -m linkedin_outreach.cli <command> [options]
"""

import argparse
import sys

from . import cv_parser, db
from . import draft_engine
from .models import ContactStatus, DraftType


def _use_utf8_stdio() -> None:
    # Generated drafts can contain Unicode punctuation (curly quotes, en
    # dashes). Windows consoles default to a legacy codepage (cp1252) that
    # can't encode it, which crashes a plain print(). Reconfigure stdout so
    # printing never crashes regardless of terminal codepage.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def cmd_add_contact(args: argparse.Namespace) -> None:
    url = args.url if args.url.startswith("http") else f"https://{args.url}"
    contact = db.add_contact(
        job_id=args.job_id,
        full_name=args.name,
        linkedin_profile_url=url,
        title=args.title,
        company=args.company,
        mutual_connections_notes=args.notes,
    )
    print(
        f"Added contact #{contact.id}: {contact.full_name} "
        f"({contact.title or 'no title'}) -> job {contact.job_id}, "
        f"status={contact.status.value}"
    )


def _resolve_job_metadata(job_id: str, company_flag: str | None, role_flag: str | None):
    meta = cv_parser.lookup_job_metadata(job_id)
    company = company_flag or (meta or {}).get("company")
    role = role_flag or (meta or {}).get("role")
    if not company:
        print(
            f"error: could not find '{job_id}' in job_search_tracker.csv and no "
            "--company was given. Pass --company (and optionally --role) explicitly.",
            file=sys.stderr,
        )
        sys.exit(1)
    return company, role


def cmd_generate_drafts(args: argparse.Namespace) -> None:
    company, role = _resolve_job_metadata(args.job_id, args.company, args.role)

    docs = cv_parser.find_job_documents(args.job_id)
    if not docs.cv_ready:
        print(f"  [warning] no compiled CV found at cv/main_{args.job_id}.pdf yet.")
    if not docs.cover_letter_ready:
        print(
            "  [warning] no compiled cover letter found at "
            f"cover_letters/cover_{args.job_id}.pdf yet."
        )

    if args.contact_id:
        contact = db.get_contact(args.contact_id)
        if not contact:
            print(f"error: no contact with id {args.contact_id}", file=sys.stderr)
            sys.exit(1)
        contacts = [contact]
    else:
        contacts = db.list_contacts(job_id=args.job_id, status=ContactStatus.DRAFTING.value)
        if not contacts:
            print(f"No contacts with status 'drafting' for job '{args.job_id}'.")
            return

    for contact in contacts:
        print(f"Drafting for #{contact.id} {contact.full_name}...")
        try:
            note = draft_engine.generate_connection_note(contact, company, role)
            db.add_draft(contact.id, DraftType.CONNECTION_NOTE.value, note)
            ask = draft_engine.generate_referral_ask(contact, contact.job_id, company, role)
            db.add_draft(contact.id, DraftType.REFERRAL_ASK.value, ask)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            sys.exit(1)
        db.update_contact_status(contact.id, ContactStatus.READY_TO_SEND.value)
        print(
            f"  connection note ({len(note)} chars), "
            f"referral ask ({len(ask.split())} words) saved."
        )


def cmd_show_queue(args: argparse.Namespace) -> None:
    contacts = db.list_contacts(job_id=args.job_id, status=args.status)
    if not contacts:
        print("No matching contacts.")
        return

    docs_cache: dict[str, cv_parser.JobDocuments] = {}
    for contact in contacts:
        if contact.job_id not in docs_cache:
            docs_cache[contact.job_id] = cv_parser.find_job_documents(contact.job_id)
        docs = docs_cache[contact.job_id]

        print("=" * 72)
        print(
            f"#{contact.id}  {contact.full_name}  --  "
            f"{contact.title or 'unknown title'} @ {contact.company or contact.job_id}"
        )
        print(f"Status:  {contact.status.value}")
        print(f"Profile: {contact.linkedin_profile_url}")
        if contact.mutual_connections_notes:
            print(f"Mutual connections: {contact.mutual_connections_notes}")
        print(f"CV PDF:           {docs.cv_pdf or '(not compiled yet)'}")
        print(f"Cover letter PDF: {docs.cover_letter_pdf or '(not compiled yet)'}")

        drafts = db.get_drafts_for_contact(contact.id)
        if not drafts:
            print("(no drafts yet -- run generate-drafts)")
        for d in drafts:
            print(f"\n--- {d.draft_type.value} ({d.character_count} chars) ---")
            print(d.generated_text)
        print()


def cmd_update_status(args: argparse.Namespace) -> None:
    valid = {s.value for s in ContactStatus}
    if args.status not in valid:
        print(f"error: status must be one of {sorted(valid)}", file=sys.stderr)
        sys.exit(1)
    contact = db.update_contact_status(args.contact_id, args.status)
    if not contact:
        print(f"error: no contact with id {args.contact_id}", file=sys.stderr)
        sys.exit(1)
    print(f"#{contact.id} {contact.full_name} -> status={contact.status.value}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m linkedin_outreach.cli", description=__doc__
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-contact", help="Track a person you found on LinkedIn yourself")
    p.add_argument("--job-id", required=True, help="Slug from cv/main_<job_id>.tex")
    p.add_argument("--name", required=True)
    p.add_argument("--url", required=True, help="LinkedIn profile URL")
    p.add_argument("--title")
    p.add_argument("--company")
    p.add_argument("--notes", help="Mutual connections / context, free text")
    p.set_defaults(func=cmd_add_contact)

    p = sub.add_parser(
        "generate-drafts", help="Generate connection-note and referral-ask drafts"
    )
    p.add_argument("--job-id", required=True)
    p.add_argument("--contact-id", type=int, help="Only draft for this one contact")
    p.add_argument("--company", help="Override/fill in if not in job_search_tracker.csv")
    p.add_argument("--role", help="Override/fill in if not in job_search_tracker.csv")
    p.set_defaults(func=cmd_generate_drafts)

    p = sub.add_parser(
        "show-queue", help="Print contacts, drafts, and CV/CL paths to copy-paste"
    )
    p.add_argument("--job-id")
    p.add_argument("--status", choices=[s.value for s in ContactStatus])
    p.set_defaults(func=cmd_show_queue)

    p = sub.add_parser(
        "update-status", help="Record that you sent/received something, by hand"
    )
    p.add_argument("--contact-id", type=int, required=True)
    p.add_argument("--status", required=True, choices=[s.value for s in ContactStatus])
    p.set_defaults(func=cmd_update_status)

    return parser


def main(argv: list[str] | None = None) -> None:
    _use_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()

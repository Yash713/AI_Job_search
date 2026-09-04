"""Draft short LinkedIn outreach text with the Claude API.

The only network call this module makes is to api.anthropic.com to generate
text. It never contacts linkedin.com and never sends anything — the caller
is responsible for printing the draft so a human can copy it into LinkedIn.
"""

import os
from typing import Optional

import anthropic
from dotenv import load_dotenv

from .models import TargetContact

load_dotenv()

DEFAULT_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5")
CANDIDATE_NAME = os.environ.get("CANDIDATE_NAME", "Yash Sharma")

CONNECTION_NOTE_LIMIT = 280  # LinkedIn's hard character cap on invite notes
REFERRAL_ASK_WORD_LIMIT = 300

# Keep outreach text in the same voice as the CVs/cover letters this project
# generates (see .claude/skills/job-application-assistant/03-writing-style.md).
VOICE_RULES = (
    "Writing voice rules, non-negotiable: no em-dashes (use commas or periods "
    "instead); no cliches or filler ('passionate about', 'great fit', "
    "'leverage my skills', 'hit the ground running'); no unbacked buzzwords; "
    "no apologetic or overly humble phrasing; confident, direct, first person."
)


def _client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy linkedin_outreach/.env.example "
            "to linkedin_outreach/.env and add your key."
        )
    return anthropic.Anthropic(api_key=api_key)


def _ask_claude(system: str, user: str, max_tokens: int) -> str:
    response = _client().messages.create(
        model=DEFAULT_MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(
        block.text for block in response.content if block.type == "text"
    ).strip()


def generate_connection_note(
    contact: TargetContact, job_company: str, job_role: Optional[str]
) -> str:
    system = (
        f"You write LinkedIn connection request notes on behalf of {CANDIDATE_NAME}, "
        "a senior backend/Java engineer. The note MUST be under "
        f"{CONNECTION_NOTE_LIMIT} characters including spaces, since that is "
        "LinkedIn's hard limit on invite notes. No hashtags, no emoji, no links. "
        f"{VOICE_RULES} Return ONLY the note text — no preamble, no quotes around it."
    )
    user = (
        f"Recipient name: {contact.full_name}\n"
        f"Recipient title: {contact.title or 'unknown'}\n"
        f"Recipient company: {job_company}\n"
        f"Role I'm interested in there: {job_role or 'an open role'}\n"
        f"Mutual connection notes (use only if genuinely relevant): "
        f"{contact.mutual_connections_notes or 'none'}\n\n"
        "Write the connection note now."
    )
    text = _ask_claude(system, user, max_tokens=150)
    return _enforce_char_limit(text, CONNECTION_NOTE_LIMIT, system, user)


def generate_referral_ask(
    contact: TargetContact,
    job_id: str,
    job_company: str,
    job_role: Optional[str],
) -> str:
    system = (
        f"You write short LinkedIn follow-up messages on behalf of {CANDIDATE_NAME}, "
        "sent to a connection right after they accept an invite, asking for a "
        f"referral. The message MUST be under {REFERRAL_ASK_WORD_LIMIT} words. It "
        "must: thank them for connecting, name the specific Job ID given below, "
        "ask (without pressure) for a referral or a pointer to the hiring manager, "
        "mention that a CV and cover letter are attached, and explicitly say it's "
        f"fine if they can't help. {VOICE_RULES} Return ONLY the message text."
    )
    user = (
        f"Recipient name: {contact.full_name}\n"
        f"Recipient title: {contact.title or 'unknown'}\n"
        f"Company: {job_company}\n"
        f"Role applied to: {job_role or 'the role'}\n"
        f"Job ID to reference: {job_id}\n\n"
        "Write the referral-ask message now."
    )
    text = _ask_claude(system, user, max_tokens=400)
    return _enforce_word_limit(text, REFERRAL_ASK_WORD_LIMIT, system, user)


def _enforce_char_limit(text: str, limit: int, system: str, user: str) -> str:
    if len(text) <= limit:
        return text
    retry_user = (
        f"{user}\n\nYour previous draft was {len(text)} characters, over the "
        f"{limit} character limit. Shorten it to fit, same tone."
    )
    retry_text = _ask_claude(system, retry_user, max_tokens=150)
    if len(retry_text) > limit:
        print(
            f"  [warning] draft is {len(retry_text)} chars, over the {limit} "
            "limit after one retry -- edit it by hand before sending."
        )
    return retry_text


def _enforce_word_limit(text: str, limit: int, system: str, user: str) -> str:
    word_count = len(text.split())
    if word_count <= limit:
        return text
    retry_user = (
        f"{user}\n\nYour previous draft was {word_count} words, over the "
        f"{limit} word limit. Shorten it to fit, same tone."
    )
    retry_text = _ask_claude(system, retry_user, max_tokens=400)
    if len(retry_text.split()) > limit:
        print(
            f"  [warning] draft is {len(retry_text.split())} words, over the "
            f"{limit} limit after one retry -- edit it by hand before sending."
        )
    return retry_text

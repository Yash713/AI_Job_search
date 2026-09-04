"""Draft short LinkedIn outreach text using a chain of LLM providers.

The only network calls this module makes are to whichever provider API is
configured (Groq / OpenRouter / Gemini) to generate text. It never contacts
linkedin.com and never sends anything -- the caller is responsible for
printing the draft so a human can copy it into LinkedIn.

Providers are tried in a fixed order, falling through to the next
configured credential whenever one fails (rate limited, exhausted quota,
bad key, timeout, ...). Fill in only the provider(s) you have keys for in
linkedin_outreach/.env -- unset keys are skipped.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import httpx
from dotenv import load_dotenv

from .models import TargetContact

load_dotenv(Path(__file__).resolve().parent / ".env")

CANDIDATE_NAME = os.environ.get("CANDIDATE_NAME", "Yash Sharma")

CONNECTION_NOTE_LIMIT = 280  # LinkedIn's hard character cap on invite notes
REFERRAL_ASK_WORD_LIMIT = 300

# Some free-tier models (Groq's gpt-oss, Gemini flash) spend part of the
# token budget on hidden reasoning before the visible answer -- without
# headroom and a capped reasoning effort they can burn the whole budget on
# reasoning and return empty content (finish_reason "length"). See
# _call_openai_compatible's reasoning_effort and _call_gemini's
# thinkingConfig below.
CONNECTION_NOTE_MAX_TOKENS = 600
REFERRAL_ASK_MAX_TOKENS = 1000
GEMINI_THINKING_BUDGET = 250

REQUEST_TIMEOUT = 30.0

# Keep outreach text in the same voice as the CVs/cover letters this project
# generates (see .claude/skills/job-application-assistant/03-writing-style.md).
VOICE_RULES = (
    "Writing voice rules, non-negotiable: no em-dashes (use commas or periods "
    "instead); no cliches or filler ('passionate about', 'great fit', "
    "'leverage my skills', 'hit the ground running'); no unbacked buzzwords; "
    "no apologetic or overly humble phrasing; confident, direct, first person. "
    "Use only plain ASCII punctuation -- straight quotes ' and \", a plain "
    "hyphen -, no curly quotes or Unicode dashes -- so the text pastes "
    "cleanly into LinkedIn."
)


class _ProviderError(Exception):
    """Raised when one provider credential fails; caller tries the next one."""


@dataclass
class _Credential:
    name: str
    kind: str  # "openai_compatible" or "gemini"
    api_key: str
    base_url: str = ""
    model: str = ""


def _load_credentials() -> list[_Credential]:
    groq_model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
    or_model = os.environ.get("OPENROUTER_MODEL", "minimax/minimax-m3:free")
    gemini_model = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")

    creds: list[_Credential] = []
    for i in (1, 2):
        key = os.environ.get(f"GROQ_API_KEY_{i}")
        if key:
            creds.append(
                _Credential(
                    f"groq-{i}",
                    "openai_compatible",
                    key,
                    "https://api.groq.com/openai/v1/chat/completions",
                    groq_model,
                )
            )
    for i in (1, 2):
        key = os.environ.get(f"OPENROUTER_API_KEY_{i}")
        if key:
            creds.append(
                _Credential(
                    f"openrouter-{i}",
                    "openai_compatible",
                    key,
                    "https://openrouter.ai/api/v1/chat/completions",
                    or_model,
                )
            )
    for i in (1, 2):
        key = os.environ.get(f"GEMINI_API_KEY_{i}")
        if key:
            creds.append(_Credential(f"gemini-{i}", "gemini", key, "", gemini_model))
    return creds


def _call_openai_compatible(cred: _Credential, system: str, user: str, max_tokens: int) -> str:
    headers = {"Authorization": f"Bearer {cred.api_key}"}
    payload = {
        "model": cred.model,
        "max_tokens": max_tokens,
        # Reasoning models (e.g. Groq's gpt-oss) can otherwise spend the
        # entire budget on hidden chain-of-thought and return nothing.
        # Providers/models that don't recognize this field ignore it.
        "reasoning_effort": "low",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    try:
        resp = httpx.post(cred.base_url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise _ProviderError(f"{cred.name} failed: {exc}") from exc
    if not content:
        raise _ProviderError(f"{cred.name} returned empty content (likely truncated by reasoning tokens)")
    return content.strip()


def _call_gemini(cred: _Credential, system: str, user: str, max_tokens: int) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{cred.model}:generateContent?key={cred.api_key}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "thinkingConfig": {"thinkingBudget": GEMINI_THINKING_BUDGET},
        },
    }
    try:
        resp = httpx.post(url, json=payload, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise _ProviderError(f"{cred.name} failed: {exc}") from exc
    if not text:
        raise _ProviderError(f"{cred.name} returned empty content (likely truncated by reasoning tokens)")
    return text.strip()


def _ask_llm(system: str, user: str, max_tokens: int) -> str:
    creds = _load_credentials()
    if not creds:
        raise RuntimeError(
            "No provider API keys are set. Fill in at least one "
            "GROQ_API_KEY_*/OPENROUTER_API_KEY_*/GEMINI_API_KEY_* in "
            "linkedin_outreach/.env (see .env.example)."
        )

    errors = []
    for cred in creds:
        try:
            if cred.kind == "openai_compatible":
                return _call_openai_compatible(cred, system, user, max_tokens)
            return _call_gemini(cred, system, user, max_tokens)
        except _ProviderError as exc:
            print(f"  [{cred.name}] unavailable ({exc}) -- trying next provider.")
            errors.append(str(exc))
            continue

    raise RuntimeError(
        "All configured providers failed:\n" + "\n".join(f"  - {e}" for e in errors)
    )


def generate_connection_note(
    contact: TargetContact, job_company: str, job_role: Optional[str]
) -> str:
    system = (
        f"You write LinkedIn connection request notes on behalf of {CANDIDATE_NAME}, "
        "a senior backend/Java engineer. The note MUST be under "
        f"{CONNECTION_NOTE_LIMIT} characters including spaces, since that is "
        "LinkedIn's hard limit on invite notes. No hashtags, no emoji, no links. "
        f"{VOICE_RULES} Return ONLY the note text -- no preamble, no quotes around it."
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
    text = _ask_llm(system, user, max_tokens=CONNECTION_NOTE_MAX_TOKENS)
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
    text = _ask_llm(system, user, max_tokens=REFERRAL_ASK_MAX_TOKENS)
    return _enforce_word_limit(text, REFERRAL_ASK_WORD_LIMIT, system, user)


def _enforce_char_limit(text: str, limit: int, system: str, user: str) -> str:
    if len(text) <= limit:
        return text
    retry_user = (
        f"{user}\n\nYour previous draft was {len(text)} characters, over the "
        f"{limit} character limit. Shorten it to fit, same tone."
    )
    retry_text = _ask_llm(system, retry_user, max_tokens=CONNECTION_NOTE_MAX_TOKENS)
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
    retry_text = _ask_llm(system, retry_user, max_tokens=REFERRAL_ASK_MAX_TOKENS)
    if len(retry_text.split()) > limit:
        print(
            f"  [warning] draft is {len(retry_text.split())} words, over the "
            f"{limit} limit after one retry -- edit it by hand before sending."
        )
    return retry_text

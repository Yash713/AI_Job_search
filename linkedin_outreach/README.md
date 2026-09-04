# LinkedIn Outreach Tracker

A manual-send outreach tracker that plugs into this repo's job search
workflow. It does **not** automate LinkedIn in any way:

- No Playwright, no Selenium, no `linkedin-api`, no browser automation.
- No code here opens a network connection to `linkedin.com`.
- The only outbound network calls are to whichever LLM provider is
  configured (Groq / OpenRouter / Gemini), to draft message text.
- You add contacts yourself (found manually in LinkedIn's UI), you copy the
  generated draft yourself, you click Send yourself, and you log the result
  yourself with `update-status`.

## What it does

1. Tracks people you've identified at a target company in a local SQLite
   database (`linkedin_outreach/data/outreach.db`, gitignored).
2. Looks up the CV/cover-letter PDFs this project already generated for a
   job, so you always know exactly which files to attach.
3. Drafts a connection note (under 280 characters) and a post-connect
   referral ask (under 300 words), in the same voice used for your CVs and
   cover letters (no em-dashes, no cliches, no unbacked claims — see
   `.claude/skills/job-application-assistant/03-writing-style.md`).
4. Prints a copy-paste-ready queue: name, profile URL, draft text, and
   absolute file paths to attach.

## Install

Run from the repo root (`D:\Project\ai-job-search`):

```bash
pip install -r linkedin_outreach/requirements.txt
```

Then set up your API keys:

```bash
cp linkedin_outreach/.env.example linkedin_outreach/.env
```

Edit `linkedin_outreach/.env` and fill in whichever provider key(s) you
have. **A real, already-populated `.env` exists locally for this setup and
is gitignored** (never commit it). See "Provider chain" below for how the
keys are used.

## Provider chain

Draft generation tries providers in a fixed order, falling through to the
next configured credential whenever one is missing, rate-limited, out of
quota, or otherwise fails:

```
Groq key 1 -> Groq key 2 -> OpenRouter key 1 -> OpenRouter key 2 -> Gemini key 1 -> Gemini key 2
```

Each failure is logged to the console (e.g. `[groq-1] unavailable (...) --
trying next provider.`) and the run continues automatically; you only see
an error if every configured credential fails. Env vars:

| Var | Purpose |
|---|---|
| `GROQ_API_KEY_1` / `_2` | Groq (OpenAI-compatible), default model `openai/gpt-oss-120b` |
| `OPENROUTER_API_KEY_1` / `_2` | OpenRouter (OpenAI-compatible), default model `minimax/minimax-m3:free` |
| `GEMINI_API_KEY_1` / `_2` | Google Gemini, default model `gemini-3.6-flash` |
| `GROQ_MODEL` / `OPENROUTER_MODEL` / `GEMINI_MODEL` | Override the model per provider |

Free-tier model lineups change over time. If a provider starts erroring
with "model not found" / "no longer available", check
`console.groq.com/docs/models`, `openrouter.ai/models` (filter by
`:free`), or the error text Gemini returns (it names the current model),
then set the matching `*_MODEL` override in `.env`.

Groq's `gpt-oss` models and Gemini's flash models spend part of their
token budget on hidden reasoning before writing the visible answer. If
given too little headroom they can burn the whole budget on reasoning and
return nothing — the code accounts for this with `reasoning_effort: "low"`
(Groq/OpenRouter), a capped `thinkingBudget` (Gemini), and generous
`max_tokens`, and treats empty output as a provider failure so it falls
through to the next credential rather than returning a blank draft.

## Concept: what's a `job_id`?

This project names generated files `cv/main_<job_id>.tex` and
`cover_letters/cover_<job_id>.tex`. `job_id` is just that slug. For example,
for `cv/main_fnz_lead_analyst_developer_java.tex` the job_id is:

```
fnz_lead_analyst_developer_java
```

Use the same slug when tracking contacts for that job so the tool can find
the right CV/cover letter and (if the row exists) the company/role from
`job_search_tracker.csv`.

## Golden path walkthrough

All commands run as modules from the repo root, not as bare scripts,
because they use package-relative imports.

### 1. Add a contact you found manually on LinkedIn

```bash
python -m linkedin_outreach.cli add-contact \
  --job-id fnz_lead_analyst_developer_java \
  --name "Jane Doe" \
  --url "https://www.linkedin.com/in/janedoe" \
  --title "Engineering Manager" \
  --notes "2nd-degree via Alex Kumar"
```

Output:

```
Added contact #1: Jane Doe (Engineering Manager) -> job fnz_lead_analyst_developer_java, status=drafting
```

### 2. (Optional) Bulk-import from a CSV instead

Export or type a CSV with headers `name,profile_url,title,mutual_notes`:

```csv
name,profile_url,title,mutual_notes
Jane Doe,linkedin.com/in/janedoe,Engineering Manager,2nd-degree via Alex Kumar
John Smith,linkedin.com/in/johnsmith,Senior Recruiter,
```

```bash
python -m linkedin_outreach.import_contacts \
  --job-id fnz_lead_analyst_developer_java \
  --csv contacts.csv \
  --company FNZ
```

### 3. Generate drafts

```bash
python -m linkedin_outreach.cli generate-drafts --job-id fnz_lead_analyst_developer_java
```

This looks up `company`/`role` from `job_search_tracker.csv` (or use
`--company`/`--role` to supply them directly), checks whether the CV/cover
letter PDFs exist yet, drafts both messages (via the provider chain above)
for every contact still in `drafting` status, and flips them to
`ready_to_send`.

### 4. Show the queue and copy-paste

```bash
python -m linkedin_outreach.cli show-queue --job-id fnz_lead_analyst_developer_java --status ready_to_send
```

This prints, per contact, everything you need:

```
========================================================================
#1  Jane Doe  --  Engineering Manager @ FNZ
Status:  ready_to_send
Profile: https://www.linkedin.com/in/janedoe
Mutual connections: 2nd-degree via Alex Kumar
CV PDF:           D:\Project\ai-job-search\cv\main_fnz_lead_analyst_developer_java.pdf
Cover letter PDF: D:\Project\ai-job-search\cover_letters\cover_fnz_lead_analyst_developer_java.pdf

--- connection_note (211 chars) ---
Hi Jane, I noticed you lead engineering at FNZ...

--- referral_ask (142 chars) ---
Hi Jane, thanks for connecting! I recently applied to Job ID fnz_lead_analyst_developer_java at FNZ...
```

### 5. Send it yourself in LinkedIn

1. Open the printed profile URL in your browser.
2. Click **Connect** → **Add a note**, paste the `connection_note` text.
3. After they accept, open the message thread, paste the `referral_ask`
   text, and manually attach the CV/cover letter PDFs from the printed
   paths.
4. Log what happened:

```bash
python -m linkedin_outreach.cli update-status --contact-id 1 --status sent
```

Valid statuses: `drafting`, `ready_to_send`, `sent`, `replied`, `referred`.

## Command reference

| Command | Purpose |
|---|---|
| `add-contact` | Track one person you found manually |
| `generate-drafts` | Draft connection note + referral ask for a job's contacts |
| `show-queue` | Print contacts + drafts + file paths, filterable by `--status` |
| `update-status` | Record what you did by hand (sent/replied/referred) |
| `import_contacts` (separate module) | Bulk-add contacts from a CSV |

## Why no automation

Automating LinkedIn connection requests or messages (via Playwright/
Selenium browser control, or the unofficial `linkedin-api` scraping
library) violates LinkedIn's User Agreement, which prohibits bots and
automated scraping/messaging, and commonly leads to account restriction or
permanent bans regardless of pacing or daily caps. This tool keeps every
LinkedIn-facing action manual; it only saves you the busywork of tracking
contacts and drafting text.

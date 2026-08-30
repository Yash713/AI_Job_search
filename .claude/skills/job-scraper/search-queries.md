# Search Queries for Job Scraper

<!-- SETUP: Customize these queries based on your skills, target roles, and location -->

## Installed portal CLIs (primary for `/scrape`)

`/scrape` discovers every portal skill under `.agents/skills/*/SKILL.md` and runs its CLI first. Shipped country-agnostic CLIs include `linkedin-search` and `freehire-search`; Danish demos and any skill you add with `/add-portal` are included the same way. You do **not** need a matching `site:` line below for those CLIs to run.

The `site:` query templates in this file are the **WebSearch fallback** — for portals without a CLI, company career pages, or when a CLI fails.

**Language scope:** write every query category in every language listed in your CLAUDE.md Languages table (typically 1-2, sometimes more). A posting requiring a language you have *not* declared, as a job condition, is excluded before scoring; a posting requiring a *higher level* than you declared in a language you *do* work in is flagged for your own judgment, not excluded — see `04-job-evaluation.md`'s Language Gate, the single source of truth for this rule. Translate each category's keywords rather than machine-translating word-for-word (e.g. "Frontend Developer" -> "Desarrollador Frontend", not a literal word-for-word translation) if you work in more than one language.

## Search Sites

Primary (your market's job boards - scaffold one with `/add-portal`):
- **naukri.com** - India's largest general job board. No CLI skill ships for it yet; `site:` queries below are the fallback until one is scaffolded with `/add-portal`
- **linkedin.com/jobs** - LinkedIn job listings (filter: India / Bangalore); also covered by `linkedin-search` CLI
- **foundit.in** (formerly Monster India) - secondary general India job board (optional, `site:` fallback only)
- **hirist.tech** - India tech/product-company-focused job board (optional, `site:` fallback only)

Secondary (company career pages via Google):
- Direct Google searches with `site:` filters for known target companies (see Target Companies below)

Danish portal demos (`jobindex-search`, `jobbank-search`, `jobdanmark-search`, `jobnet-search`) ship disabled and stay disabled - not relevant to an India-based search.

## Query Categories

Queries are grouped by priority. Write **each category in every language from your Languages table** (see Language scope above). Combine each query with your location terms (e.g. your city, region, or metro area) where the site supports it.

**Organize by function, not job title.** The same underlying work carries different titles across companies and markets (a "Data Scientist" role at one employer may be posted as "Insights Analyst" or "Data Consultant" at another). Name each priority category after the function it covers, and list several plausible job titles as query variants within that category rather than betting an entire priority tier on one exact title string.

### Priority 1: Senior Java / Backend Engineer

These match your strongest and most desired career direction - core Java backend roles at product companies.

```
site:naukri.com "Senior Java Developer" India
site:naukri.com "Senior Backend Engineer" India
site:naukri.com "Spring Boot" "Apache Kafka" India
site:linkedin.com/jobs "Senior Java Developer" India
site:linkedin.com/jobs "Senior Backend Engineer" India
```

### Priority 2: Lead Software Engineer (Java)

Leadership-track backend roles one step up in scope.

```
site:naukri.com "Lead Software Engineer" Java India
site:naukri.com "Lead Java Developer" Microservices India
site:linkedin.com/jobs "Lead Software Engineer" Java India
```

### Priority 3: Backend Engineering Manager (Technical Lead)

Broader/more managerial tier - still hands-on technical leadership, not a pure people-manager track.

```
site:naukri.com "Backend Engineering Manager" India
site:naukri.com "Technical Lead" Java Spring Boot India
site:linkedin.com/jobs "Engineering Manager" Java Backend India
```

### Priority 4: Broader Java Backend / Cloud-Native

Wider net using core skill keywords across general Java backend roles.

```
site:naukri.com "Java 17" "Spring Boot" developer India
site:naukri.com "Microservices" Java AWS Docker Kubernetes India
site:linkedin.com/jobs "Java" "Kafka" "Microservices" India
```

## Target Companies to Monitor

Product-based companies to watch specifically, via their career pages or `site:` company-specific searches:

- **Global Big Tech:** Google, Microsoft, Amazon, Oracle, Salesforce, Adobe, SAP, Intuit, Atlassian
- **Indian product/fintech:** Paytm, Razorpay, PhonePe, CRED, Groww, Flipkart, Swiggy, Myntra, Uber
- **Quant/financial services:** JP Morgan Chase, Goldman Sachs, DE Shaw, Morgan Stanley, Citadel
- **Global payments/fintech:** PayPal

### Target Company Career Pages (direct site: search)

For each target company above, run a WebSearch with a `site:` filter scoped to that company's own careers/jobs domain, rather than relying only on aggregators - this catches roles aggregators haven't indexed yet and confirms the posting is the employer's own canonical page.

```
site:<company-domain>/careers "Java" backend India
site:<company-domain>/jobs "Java" backend India
```

Since exact career-subdomain conventions vary by company (e.g. `careers.<company>.com`, `jobs.<company>.com`, `<company>.com/careers`) and can change, don't hardcode a fixed domain list here - resolve the correct domain per company at search time (a plain `<company> careers site` search finds it in one query if unsure), then scope the `site:` filter to it.

**After finding a candidate posting, fetch its detail page** (WebFetch, retrying a 403 with browser headers per `.claude/skills/job-application-assistant/09-web-research.md`) to verify the actual tech stack and location match before treating it as a real candidate - a title match on a listing page is not enough, per this file's existing "Store a URL that actually resolves to the posting" guidance in the job-scraper skill.

**Prioritize the most recently posted roles.** When a company's career page or search results support sorting or filtering by posting date, prefer that over an unsorted listing, and when presenting results from this section, order by posting date (newest first) the same way `/rank` Step 3 uses deadline urgency as a tiebreaker - freshness is what keeps a direct company-page sweep worth the extra queries over just trusting aggregators.

## Location Filter

Open to relocating anywhere in India, and open to hybrid, full remote, or onsite - so there is no hard commute constraint. Use this as the working filter instead:
- **Ideal:** Bangalore, Karnataka (current base)
- **Acceptable:** Any major Indian tech hub - Pune, Hyderabad, Mumbai, NCR/Gurgaon, Chennai - given openness to relocate
- **Also acceptable:** Fully remote roles (any location), given openness to full remote
- **Too far:** None specified - no hard geographic exclusion given current constraints

## Language Filter

Your working languages and levels are in CLAUDE.md's Languages table. When filtering scraped results, apply `04-job-evaluation.md`'s Language Gate: a posting requiring a language you haven't declared at all is excluded; a posting requiring a higher level than you declared in a language you do work in is not excluded, flag it clearly instead (see `job-scraper/SKILL.md`'s Step 3 "Quick Fit Assessment" for how the flag surfaces in `/scrape` output). Postings simply *written* in a language you don't work in, that don't require it on the job, are fine.

## Date Filter

Only include jobs posted within the last 14 days, or with an application deadline that has not yet passed. If a posting date cannot be determined, include it but flag as "date unknown".

## Adapting Queries

If the user specifies a focus area, select queries from the matching category and also generate 2-3 custom queries for that focus. For example:
- "/scrape [focus_area]" -> relevant category queries + custom focus-specific queries

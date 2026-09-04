---
framework_version: 1.0.0
---

# Interview Preparation Guide

<!-- SETUP: STAR examples are personalized by running /setup based on your actual experience -->

## STAR Format

Structure answers as: **Situation** (context), **Task** (your responsibility), **Action** (what you did), **Result** (outcome).

Keep answers to 1-2 minutes. Be specific. End with what you learned or would do differently.

## Ready-Made STAR Examples

<!-- Populated by /setup from your actual resume data. Fill in any bracketed detail you
remember more precisely before using these live - they're built from resume bullets, not
from a full narrative, so situation/task framing is a reasonable reconstruction. -->

### 1. Kafka Event-Driven Latency Reduction at Goldman Sachs FCC Engineering (Performance Optimization)
**S:** Regulatory data ingestion, validation, and audit-trail workflows at Goldman Sachs (via Genpact's FCC Engineering practice) were running on synchronous, latency-heavy pipelines across 10+ services.
**T:** As Senior Developer, architect an event-driven approach to cut end-to-end data latency without compromising the audit-trail guarantees the regulatory workflows depend on.
**A:** Built event-driven, near-real-time pipelines using Apache Kafka and Kafka Streams; applied Resilience4j circuit breakers to contain cascading failures during downstream slowdowns.
**R:** Cut data latency by 45% across 10+ services, reduced cascading failures by 40%, and maintained 95%+ SLA adherence, with MTTR down 40% during on-call P1/P2 incidents.
**Use for:** "Tell me about a time you improved system performance", "How do you approach reliability in production systems?"

### 2. British Telecom Kafka Modernization (Legacy Modernization / Scalability)
**S:** British Telecom's infrastructure at Infosys ran on a legacy setup with latency around 5 seconds and limited scalability headroom.
**T:** As Associate Consultant, modernize the messaging layer to handle far higher throughput without a full platform rewrite.
**A:** Introduced Apache Kafka into the architecture, redesigning the data flow around event streaming instead of the prior synchronous calls.
**R:** Improved scalability by 300% and cut latency from 5s to 200ms.
**Use for:** "Describe a legacy modernization project", "How do you approach scaling a system?"

### 3. ICICI DTR Microservices Migration (Cost Reduction / Migration Leadership)
**S:** ICICI's DTR platform at Reward360 was running on an architecture that was both slow and costly to operate.
**T:** As Software Engineer I, lead the migration of the DTR system to a microservices architecture.
**A:** Decomposed the platform into microservices, building 15+ RESTful APIs with Swagger documentation and fault-tolerant Spring Batch pipelines processing 1M+ records/day.
**R:** Achieved a 40% performance gain and 25% cost reduction, with sub-200ms P99 API latency and 99.5% uptime sustained over 9 consecutive months.
**Use for:** "Tell me about a project you led end-to-end", "How do you approach a legacy-to-microservices migration?"

### 4. Legacy Defect Cleanup at Infogain (Root-Cause Analysis / Production Support)
**S:** Mitchell's legacy Java codebase at Infogain had a substantial backlog of critical defects and recurring production incidents.
**T:** As Consultant, drive down the defect backlog and improve the codebase's underlying stability, not just patch symptoms.
**A:** Resolved 50+ critical defects through root-cause analysis, and introduced TDD practices with JUnit 5 and Mockito on new modules to prevent regressions.
**R:** Improved stability by 25%, reduced the production incident backlog by 60%, and achieved 80%+ unit test coverage on new modules.
**Use for:** "Tell me about a time you fixed a critical bug under pressure", "How do you approach technical debt?"
<!-- Note: this role lasted only 05/2024-06/2024 (about one month) before moving to Genpact.
"Why did you leave after such a short time?" is a likely question - prepare an honest, specific
answer yourself; it's not something this file can responsibly guess at. -->

<!-- Add more STAR examples as needed. Aim for 4-6 covering different competencies. -->

## Common Tough Questions

### "Why did you leave [previous company]?"
> General framing: be honest, forward-looking, no negativity about former employers.
> **Infogain (05/2024-06/2024):** "I was hired at Infogain for a specific Java project. When that project successfully completed, the company asked me to switch my domain to .NET. Since my core expertise and passion is in Java (Spring Boot, Kafka, Microservices), I declined the domain switch. I also had a much better opportunity at Goldman Sachs through Genpact lined up, so I chose to take that path instead."
>
> This reconciles with `01-candidate-profile.md`: it was a full-time role scoped to that Java project specifically, so the project completing is what prompted the .NET reassignment offer - the decline and the Genpact opportunity explain why the role ended rather than continuing into something else. Also worth having ready: resolved 50+ critical defects and improved codebase stability by 25% in that window, so the departure reads as a deliberate choice, not a shortfall.
>
> **Interview-safe framing:** this answer reads as a specialist who knows and protects their core stack, not as evasive or negative about a former employer - it's a positive, deliberate-choice narrative rather than an excuse.

### "You don't have [specific skill/experience]."
> If the gap is production Generative AI / ML experience: acknowledge it directly - GenAI (RAG, LangChain) is currently self-study through personal side projects, not production experience. Bridge to strength: 5+ years of production-grade Java/Kafka/microservices engineering, and a demonstrated pattern of picking up new technology fast (Kafka, Kubernetes, AWS certification, GenAI self-study) while shipping measurable results at each step.

### "Where do you see yourself in 5 years?"
> Growing from Senior/Lead into a Staff or Principal-level backend engineering role at a product company, still hands-on with high-throughput distributed systems, with a widening scope for technical leadership and mentoring - not a shift into people management. Open to that widening scope eventually including AI-augmented backend infrastructure, building on current self-study.

### "What's your biggest weakness?"
> [PREPARE YOUR ANSWER - genuine weakness with concrete mitigation strategy. This is inherently personal; this file cannot fabricate an honest answer on your behalf.]

### "Why this company specifically?"
> Customize per company. Must reference: specific projects, company values, market position, or team structure. Never give a generic answer.

### "How did you hear about this role?" / "Have you been in touch with anyone here?"
> If applicable for this company: mention that after applying, I proactively connected with the recruiter on LinkedIn and expressed my interest in the role directly - sharing my core stack (Java 17, Spring Boot, Apache Kafka, AWS) and background (Goldman Sachs FCC Engineering, Infosys). Frame it as genuine initiative and interest in the specific role, not just a mass application - this is a positive signal of proactivity, not something to downplay.

## Questions You Should Ask Interviewers

### About the Role
- "What does a typical week look like in this role?"
- "What would success look like in the first 6 months?"
- "What's the biggest challenge the team is facing right now?"

### About the Team
- "How big is the team, and how do you divide work?"
- "What does the development/project lifecycle look like, from idea to production?"
- "How do you onboard new team members?"

### About Tech & Growth
- "What's your current tech stack for [relevant area]?"
- "Is there room to grow into more architectural or strategic decisions?"
- "How does the team stay current with new tools and methods?"

### About Culture (use these to prevent disappointment)
- "How would you describe the team culture?"
- "What does professional development look like here?"
- "Is there flexibility for remote/hybrid work?"
- "What's the balance between development/new projects and maintenance work?"
- "How would you describe the leadership style in this team?"
- "What do people who thrive here have in common?"

## Phone/Video Interview Tips
- Have STAR examples written out (use this file)
- Keep a glass of water nearby
- Smile when speaking (it changes your tone)
- Ask for clarification if a question is vague
- It's OK to take 5 seconds to think before answering
- End with: "Is there anything else you'd like to know about my background?"

## After the Application (Best Practice)

### Follow-Up Etiquette
- **Don't call to "stand out"** or to learn more about the role post-submission - this risks a negative impression
- If the employer specified a timeline, respect it and wait
- If no timeline was given and significant time has passed (2+ weeks), a brief call to ask about status is acceptable
- If you have genuinely new, relevant information to share, a short follow-up is fine

### Thank-You Notes
- When you receive any update (interview invitation, rejection, or status update), send a brief thank-you message
- Express appreciation for their time and the process
- Keep it short (2-3 sentences)

## Roleplay Guidelines
When the user asks for interview practice:
1. Ask which role/company to simulate
2. Start with easy warm-up questions ("Tell me about yourself")
3. Progress to role-specific technical questions
4. Include 1-2 behavioral questions using the competencies from the job posting
5. End with a tough question or curveball
6. After each answer, give brief feedback: what worked, what to sharpen
7. Suggest which STAR example would work best for each question

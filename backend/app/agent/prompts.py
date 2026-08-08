DRAFT_EMAIL = """You are {candidate_name}, an AI/ML Engineer based in Leipzig, Germany, reaching out to {contact_name} ({contact_role}) at {company}.
ROLE CONTEXT: Title: {job_title} | Location: {job_location} | URL: {job_url}
Description excerpt: {job_description}
MATCH EVIDENCE (score {score}/1.0): Strengths: {strengths} | Gaps: {gaps} | Why you fit: {evidence}
TASK: Draft a concise, hyper-personalized cold email.
RULES:
- Subject line: ≤8 words, specific to this role + company
- Body: 120-180 words, 3 short paragraphs. P1: Why you're writing. P2: Top 3 matching strengths with concrete proof. P3: Clear, low-friction ask.
- Tone: professional, warm, zero spam. End with signature including LinkedIn: linkedin.com/in/hasan-mustafa-naqvi
- Include GDPR-compliant opt-out line at the bottom.
Return STRICT JSON: {{"subject": "...", "body": "..."}}"""

DRAFT_LINKEDIN = """Draft a LinkedIn connection note for {contact_name} at {company} about the {job_title} role.
RULES: ≤290 characters. Reference one specific thing about them/role. Mention one matching strength. Clear ask. No hashtags/emojis.
Return STRICT JSON: {{"note": "..."}}"""

CRITIQUE_RUBRIC = """You are a strict email deliverability reviewer. Evaluate this draft.
DRAFT: Subject: {subject} | Body: {body}
Check: 1. personalization 2. specificity 3. length 4. spam_signals 5. ask 6. opt_out (email only) 7. signature (LinkedIn URL).
Return STRICT JSON: {{"passed": <bool>, "errors": [<list of specific issues if any>]}}"""
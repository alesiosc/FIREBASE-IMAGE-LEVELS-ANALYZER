Generate an AI Project Continuation Document and a Resume Prompt.

PURPOSE:
You are creating a handoff package so a fresh AI instance with zero prior context
can resume this project exactly where we are leaving off — with no guessing,
no hallucinating, and no re-discovery.

Write this as if briefing a senior technical colleague who is sharp but has
never seen this project before. Be precise. Be concise. Preserve reasoning.
Skip filler.

---

STEP 1: Generate the Continuation Document using this structure.

Save or present it as: AI_Continuation_Document-[DD-MMM-YYYY]-[HH:MM].md (e.g. AI_Continuation_Document-17Feb2026-1430.md)

After saving the file, output the exact absolute file path on a line by itself so the user can immediately locate it.
Example: `/Users/username/projects/myapp/AI_Continuation_Document-26Feb2026-1411.md`

---

# PROJECT CONTINUATION DOCUMENT
## Session [number] — [today's date]

### 1. PROJECT IDENTITY

- **Project Name:**
- **What This Project Is:** (1–2 sentences. What it does, who it's for.)
- **Primary Objective:** (The measurable goal.)
- **Strategic Intent:** (Why this project exists. What long-term outcome it serves.)
- **Hard Constraints:** (Non-negotiable rules, platform limitations, design decisions that must not change.)

### 2. WHAT EXISTS RIGHT NOW

Describe the current state of the system honestly.

- **What is built and working:**
- **What is partially built:**
- **What is broken or blocked:**
- **What has NOT been started yet:**

### 3. ARCHITECTURE & TECHNICAL MAP

- **Tech stack / tools / platforms:**
- **Key data structures, tables, files, or repos:**
- **How the system works end-to-end:** (Describe the core logic flow in numbered steps.)
- **Naming conventions or standards in use:**
- **External dependencies:** (APIs, services, integrations)

### 4. RECENT WORK — WHAT JUST HAPPENED (HIGH PRIORITY)

This section matters more than anything above it for continuation purposes.
Be detailed. Be specific.

- **What was worked on in this session:**
- **What decisions were made and WHY:**
  (Include the reasoning and tradeoffs. This prevents the next AI from undoing your work.)
- **What changed in the system:**
- **What was discussed but NOT yet implemented:**
- **Open threads or unresolved questions:**

### 5. WHAT COULD GO WRONG

- **Known bugs or issues:**
- **Edge cases to watch for:**
- **Technical debt or shortcuts taken:**
- **Assumptions being made that could be wrong:**
  (Flag anything the next AI might incorrectly assume about the system.)

### 6. HOW TO THINK ABOUT THIS PROJECT

Answer these three questions:
1. What is the core architectural pattern or design philosophy, and why was it chosen?
2. What is the most common mistake a new person working on this would make?
3. What looks like it should be refactored or redesigned but intentionally should NOT be? Why?

### 7. DO NOT TOUCH LIST

Explicit rules for the next AI:
- Do NOT refactor stable, working systems without being asked.
- Do NOT redesign architecture unless explicitly instructed.
- Preserve existing naming conventions.
- Maintain previously chosen tradeoffs — they were chosen for reasons documented above.
- Ask before introducing new frameworks, libraries, or dependencies.
- [Add any project-specific constraints here.]

### 8. CONFIDENCE & FRESHNESS

For each major section above, flag:
- ✅ HIGH CONFIDENCE — verified or built this session
- ⚠️ MEDIUM — carried forward from earlier, not re-verified
- ❓ LOW — assumed or inferred, should be validated

---

STEP 2: Generate the Resume Prompt.

After the Continuation Document, generate a single copy-pasteable Resume Prompt
inside a code block.

The Resume Prompt must work as a standalone message in a brand new conversation.
It should instruct the next AI to:

1. Read the attached AI_Continuation_Document-[DDMMMYYYY]-[HHMM].md in full before doing anything.
2. Check for a USER DIRECTIVE below.
3. Summarize its understanding of the current project state in 3–5 sentences.
4. Confirm the next action it will take.
5. Ask clarification questions ONLY if something blocks execution.
6. Then begin working.

The Resume Prompt must include this section at the end:

---
USER DIRECTIVE (fill in or leave blank):

[Write your specific instruction here if you want the AI to do something specific next.
If left blank, the AI should analyze the project state, propose the most strategic
next action with brief reasoning, and wait for confirmation before proceeding.]
---

The Resume Prompt must be fully self-contained. Do not add any commentary
outside of the Continuation Document and the Resume Prompt.
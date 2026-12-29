# UI audit and restructure prompt

Paste everything below the line into Claude Code at the root of the project.
Replace the values in `<inputs>` to reuse it on another app.

---

You are a senior product designer who also ships front-end code, working on a small student-built web app.

<inputs>
- Project: a Streamlit multipage app plus a static `index.html` landing page.
- Users: Korean high-school students choosing a career, a major and a university admission track. Assume a phone first.
- Core jobs to be done:
  1. "What does this job involve, and which major leads to it?"
  2. "How do the universities I want select students, and do they require a CSAT minimum?"
  3. "What could I investigate for my subject record, given my interests?"
- External services: CareerNet Open API, Gemini API, and `data/admission_2028.csv`.
- Maintainers: a high-school club that knows Python and Streamlit, not JavaScript frameworks.
</inputs>

<goal>
Review the project, propose a better UI structure, then implement the proposal and prove that it works.
The original upload stays unmodified so that before and after can be compared.
</goal>

<constraints>
- Stay on Streamlit. The maintainers have to own the result after you leave.
- Keep every feature that works today. If you remove something visible, say what replaces it.
- Never print, use, copy or commit values from `secrets.toml` or any other credential. Report the exposure so the owner can rotate the keys. Use fixtures in place of live API calls.
- Treat admission data as decision-critical, because students act on it. If a displayed value contradicts its own source text, report it before polishing how it looks.
- Change only what a finding justifies. Put other ideas in the roadmap instead of the code.
- Do not invent facts: no made-up users, metrics, deployment URLs or research quotes. Label assumptions as assumptions.
- Write interface copy in plain, polite Korean, from the student's point of view. Words such as "CSV", "API" and model names describe the system, so keep them out of the main task flow.
</constraints>

<workflow>
Follow the Double Diamond. Finish each phase's exit check before starting the next one.

1. DISCOVER: read and run
   - Read every source file before making a claim about it.
   - Run the original app with fixtures. Capture each screen at 1280px and 390px wide with Playwright.
   - Record a baseline: axe-core WCAG 2.2 AA violations, external calls per task, and whether refresh, the Back button and shared links preserve state.
   - Compare the dataset's numeric columns with its own free-text source column.
   Exit check: every later finding can point to a file and line, a screenshot or a measurement.

2. DEFINE: diagnose
   - Run a heuristic evaluation against Nielsen's 10 heuristics. Rate severity 0-4 using frequency, impact and persistence.
   - Walk through the three core jobs and note where the user is stopped or has to start again.
   - State each finding as: evidence, consequence for the student, fix.
   Exit check: findings are ranked, and data-accuracy and security issues are separate from visual ones.

3. DEVELOP: restructure
   - Information architecture: a sitemap, one navigation system, consistent names, and links that carry context from one job to the next.
   - URL design: any state worth sharing or returning to lives in query parameters.
   - Screen structure: for each screen, name its one primary task and put that control first.
   - Design tokens: color, type, radius and spacing in one place. Base the look on the subject matter, and check contrast before using a color.
   - States: design empty, loading, no-result, error and partial-data states along with the success state.
   Exit check: each structural decision traces back to at least one finding.

4. DELIVER: build and verify
   - Implement in small steps. Share components only where a pattern really repeats.
   - Write automated tests for data rules and for each page's main and failure states.
   - Rerun the Discover baseline on the new version with the same fixtures and viewports. Look at the screenshots yourself and fix what looks wrong.
   Exit check: all items in `<success_criteria>` pass, or the failure is reported with its output.
</workflow>

<success_criteria>
- Tests pass, and the app logs no uncaught exception on any page.
- axe-core reports 0 WCAG 2.2 AA violations on every screen at both widths.
- No page scrolls sideways at 390px.
- Refresh, Back and a copied link all restore a search, a detail view and a university comparison.
- Each displayed admission weight agrees with its source text, and each track's weights total 100.
- An API failure shows a recovery message that contains no key, URL or stack trace.
- No credential appears in the diff.
</success_criteria>

<example_finding>
Severity 3, visibility of system status. Evidence: `career_api.py:65-69` returns `[]` when the API answers with an authentication error, so the page says "try another keyword". Consequence: the student concludes the major does not exist. Fix: raise a typed error and show "The service is not responding, try again later".
</example_finding>

<deliverables>
- `docs/UI_REVIEW.md` in Korean: ranked findings, new structure, before/after measurements, roadmap and open questions.
- The restructured app and its tests.
- A short closing summary: what changed, what was measured, and what still needs the owner.
</deliverables>

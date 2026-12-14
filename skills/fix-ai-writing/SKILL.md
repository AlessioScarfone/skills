---
name: fix-ai-writing
description: 'Detects and fixes common signs of AI-generated writing in English prose, based on the Wikipedia field guide "Signs of AI writing": inflated significance claims, AI vocabulary, copula avoidance, negative parallelisms, rule-of-three padding, vague attributions, hedging disclaimers, chatbot leftovers, placeholders, Markdown and citation artifacts, and formatting tics. Produces a findings report and, on request, a rewrite that is plain, specific, and faithful to the facts. Use when asked to review, audit, de-slop, humanize, or edit English text that reads as AI-written, or to check a draft for AI tells before publishing. English text only. Do not use for non-English text, for proving authorship or accusing someone of using AI, for evading AI detectors, for code review, or for fiction critique.'
argument-hint: "[audit|fix] <file path or pasted text>"
metadata:
  source: "https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing"
---

# Fix AI Writing

Find the patterns that make English prose read as machine-generated, explain each one, and rewrite the text so it is plain, specific, and accurate.

**English only.** Every word list, grammar pattern, and punctuation rule in this skill describes English. Applied to other languages it produces false positives and wrong fixes. Stop at Step 1 when the text is not English.

**Goal: better writing, not detector evasion.** AI tells are symptoms. The real problems are vague claims, puffery, unsupported statements, and leftover chatbot text. Fix the problem behind each sign. Swapping a flagged word for a synonym fixes nothing and is not allowed.

## Inputs

- `mode` (optional): `audit` (report only) or `fix` (report + rewrite). If absent, infer it: "check", "review", "find", "is this AI" → `audit`; "fix", "rewrite", "clean up", "de-slop", "humanize", "edit" → `fix`.
- `text`: a file path or pasted text.

## Procedure

**Step 1: Confirm the text is English**
1. If the text is pasted, save it to a temporary file in the scratchpad or temp directory.
2. Run `python3 scripts/scan-ai-patterns.py --path <file> --language-only`.
3. If it prints `FAIL [language]` (exit code 2), stop. Tell the user the skill supports English text only and name the language the text appears to be in. Do not translate, scan, or rewrite.
4. If it prints `WARN [language] mixed text`, process only the English prose. Leave the listed non-English paragraphs, quotations, and code untouched, and say so in the report.
5. If it prints `WARN [language]` for short or unclear text, judge the language by reading. Continue only if the prose is English.

**Step 2: Identify the context**
1. Determine the genre: encyclopedic/reference, documentation, business or marketing copy, email or message, PR/commit/changelog text, academic, social post, or other.
2. Determine the medium and its markup: plain text, Markdown, wikitext, HTML, rich text. Markdown is correct in a README and a defect in wikitext or a plain-text email.
3. Note any author constraints from the user (keep length, keep tone, keep headings, house style).

**Step 3: Scan mechanically**
1. Run `python3 scripts/scan-ai-patterns.py --path <file> --medium <markdown|plain|wiki|html>`, choosing the medium from Step 2. With `plain`, `wiki`, or `html`, Markdown syntax is reported as a leak.
2. Read the output: `FAIL [<category>]` lines are definitive artifacts, `WARN [<category>]` lines are pattern matches, `WARN [cluster]` lines mark dense paragraphs, and `SUMMARY` gives counts. Exit code 1 means definitive artifacts were found; that is a result, not a script error.
3. Treat every match as a lead, not a verdict: the script matches surface strings and cannot judge context or literal meaning.
4. Read the text yourself for what the script does not detect: rule of three, synonym cycling, uniform sentence rhythm, vague claims phrased in uncommon words, and fragmented list-heavy structure.
5. Note which categories fire. Each output line names the reference file that covers it; load those files in Step 4.

**Step 4: Load references on demand**

Read only the files that match what the scan or a manual read surfaced:

| Signal | Read |
|--------|------|
| Puffery, legacy/significance claims, "-ing" tails, "associated with", "experts say", "Despite challenges", promotional tone, media-coverage lists | `references/content-patterns.md` |
| AI vocabulary, "serves as"/"boasts", "not just X but Y", "rather than", triplets, synonym cycling, "In summary" | `references/language-patterns.md` |
| Title Case headings, heavy bold, bold-label bullet lists, emoji, em dashes, curly quotes, stray Markdown | `references/style-formatting.md` |
| "I hope this helps", "Certainly!", knowledge-cutoff or "as an AI" lines, disclaimers about missing information, `[Placeholder]` text, truncated endings, process notes in change summaries | `references/chatbot-artifacts.md` |
| `oaicite`, `utm_source=chatgpt.com`, `turn0search`, footnote `↩`, suspicious DOIs/ISBNs/links, references without page numbers | `references/citations-markup.md` |

Always read `references/false-positives.md` before writing the report. It lists what is NOT a sign and prevents over-flagging.

**Step 5: Triage findings**
1. Assign each finding a confidence level:
   - **Definitive**: chatbot leftovers addressed to the user, unfilled placeholders, exposed citation markup (`oaicite`, `turn0search`), AI tracking parameters, Markdown leaked into a non-Markdown medium.
   - **Strong**: a cluster of the same family in one passage (for example several AI-vocabulary words plus a significance claim plus a triplet), or a pattern repeated across the text.
   - **Weak**: an isolated word, one em dash, one "not only… but also". Report weak signals only when they add to a cluster, or list them under "Minor".
2. Judge clusters, never single tokens. One "crucial" is English; "crucial", "pivotal", "vibrant tapestry", and "underscores its enduring legacy" in one paragraph is a pattern.
3. Never state or imply that the text was written by AI. Describe what the text does ("the paragraph asserts significance without evidence"), not who wrote it.

**Step 6: Fix (mode `fix` only)**

Apply these rules to every edit:
1. Fix the cause. Replace a vague claim with the specific fact behind it if the text or its sources contain that fact. Otherwise delete the claim. Never invent facts, numbers, names, dates, or sources to replace vagueness.
2. Preserve meaning, facts, citations, quotations, proper nouns, technical terms, code, and links (except the tracking parameters and markup leaks the references say to strip).
3. Prefer plain words and simple copulas: "is", "has", "was", "used", "wrote".
4. Delete before rewriting. Most puffery, tails, disclaimers, and summaries improve by removal alone.
5. Do not introduce new tells while removing old ones: no synonym swap ("delve" → "dive deep"), no blanket replacement of every em dash with a comma, no "rather than" constructions, no new triplets, no uniform 8–20 word sentences. Vary sentence length naturally.
6. Keep the author's voice, register, structure, and roughly the original length unless the user asked otherwise. Keep formatting conventions that are correct for the medium.
7. Remove chatbot leftovers and placeholders entirely. If a placeholder hides a missing fact, replace it with a visible `[TODO: …]` marker and list it in the report rather than guessing.
8. Mark anything that needs the author's input (unverifiable citations, claims that need a source) with `[TODO: …]` or list it under "Needs verification". Do not silently drop cited material.

**Step 7: Verify**
1. Save the rewrite to a file and re-run `python3 scripts/scan-ai-patterns.py --path <rewrite-file>`.
2. Confirm that definitive findings dropped to zero and strong findings dropped. If a category rose, revise the affected passages.
3. Re-read the rewrite against the original: no fact added, no fact lost, no citation dropped, every quotation unchanged.

**Step 8: Report**
1. Read `assets/report-template.md` and fill it in.
2. In `audit` mode, output the report only. In `fix` mode, output the report followed by the rewritten text (or apply the edit to the file when the user gave a file path and asked to edit it).
3. Keep the report short: group by category, quote the shortest span that shows each issue, and give a one-line fix.

## Error Handling

- **Script missing or Python unavailable:** perform Steps 1 and 3 manually. Judge the language by reading, and search the text for the word lists in `references/language-patterns.md` and the artifact strings in `references/chatbot-artifacts.md` and `references/citations-markup.md`.
- **Language check fails on short or code-heavy text:** the stopword heuristic needs about 40 words of prose. For shorter text, decide by reading. If the text is mostly code, scan only comments and docstrings, or decline if no English prose remains.
- **Text is not English or mostly not English:** stop and say the skill supports English only. Do not attempt a translation-based workaround.
- **Text is long (over ~5,000 words):** scan the whole file, then fix section by section, re-running the scanner per section.
- **User asks whether a person used AI, or wants evidence for an accusation:** explain that style signs are not proof (see `references/false-positives.md`), offer an audit of the text's quality instead, and do not give a verdict on authorship.
- **User asks to make text undetectable by AI detectors:** decline that goal. Offer the quality-focused fix instead.
- **A fix would require facts not present in the text:** do not invent them. Delete the vague claim or insert a `[TODO: …]` marker and list it under "Needs verification".
- **Few or no findings:** report that the text shows no notable AI-writing patterns. Do not manufacture findings to fill the report.

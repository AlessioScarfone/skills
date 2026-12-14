# Language and Grammar Patterns

Word choice and sentence construction. These patterns hold across topics and give AI text a recognizable voice. All of them describe English only.

## Contents

1. High density of AI vocabulary
2. Avoidance of "is", "are", "has"
3. Negative parallelisms ("not X but Y", "Y rather than X")
4. Openings that define a title as if it were a thing
5. Rule of three
6. Elegant variation (synonym cycling)
7. Section summaries ("In summary", "Overall")
8. Uniform sentence rhythm

## 1. High density of AI vocabulary

**Core list:** additionally (especially sentence-initial), align with, boasts (meaning "has"), bolstered, crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner, highlight (verb), interplay, intricate / intricacies, landscape (abstract), meticulous / meticulously, pivotal, robust, showcase, tapestry (abstract), testament, underscore (verb), valuable, vibrant.

**By model era (approximate, not hard cutoffs):**

| Era | Typical words |
|-----|---------------|
| 2023 – mid-2024 | additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate, interplay, key, landscape, meticulously, pivotal, underscore, tapestry, testament, valuable, vibrant |
| mid-2024 – mid-2025 | align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant |
| mid-2025 – mid-2026 | emphasizing, enhance, highlighting, showcasing, plus media-coverage words (see `content-patterns.md` §3) |
| mid-2026 onward (low confidence) | challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally |

Some models have their own favorites (for example "causal", "empirical", "correlate", "underscore").

**Why it hurts:** these words co-occur. Where one appears, others usually follow, and a dense cluster makes prose feel generic and inflated.

**How to judge:** one or two occurrences are coincidence. Many occurrences, repeated, in one passage is a strong sign. Read literally: "underscore" can mean an underline character; "landscape" can be actual terrain; "key" can be a musical key. Overuse of a word does not mean its synonyms are suspect.

**Fix:** rewrite the sentence around its actual content. Usually the flagged word carries a claim of importance that should be removed (see `content-patterns.md` §1), or it replaces a plain verb.

| Instead of | Write |
|------------|-------|
| delve into | examine, discuss, or just state the point |
| boasts | has |
| showcase / highlight (verb) | show, or delete |
| underscore | show, or delete |
| crucial / pivotal / vital | important, or state the concrete effect |
| foster / enhance / bolster | name the actual effect ("increased enrollment by 10%") |
| a rich tapestry of | (delete; describe the parts) |
| landscape (abstract) | field, market, or delete |
| additionally | also, or start the sentence directly |
| leverage | use |

Never mechanically substitute the right column. Rewrite the sentence so it states a fact.

## 2. Avoidance of "is", "are", "has"

**Words to watch:** serves as, stands as, functions as, operates as, marks, represents, holds the distinction of being, boasts / features / maintains / offers (for "has"), ventured into X as, began her career as.

**Why it hurts:** inflates simple statements of identity and possession into marketing verbs. Especially visible when AI "improves" an existing human text.

**Fix:** use the copula.

- Before: "The gallery serves as the exhibition space of the association and features four separate rooms."
- After: "The gallery is the association's exhibition space. It has four rooms."
- Before: "The newspaper holds the distinction of being the first daily in the region."
- After: "It was the first daily newspaper in the region."

"Has been featured in" (present perfect) is not this sign.

## 3. Negative parallelisms

The text corrects a misconception nobody raised, or frames a point as a reveal.

**Forms:**

- "not only … but also …", "not just X, but also Y", "It's not just X, it's Y"
- "It's not X, it's Y", "This is not X. Rather, it is Y", "no X, no Y, just Z"
- "Y rather than X" (common in recent output): "should be treated as legend rather than history", "acts as an interface rather than a replacement"

**Why it hurts:** adds a contrast with an imaginary claim, padding the sentence and sounding like a sales pitch.

**Fix:** state the positive claim alone. Keep a contrast only when the text or a source actually addresses the alternative.

- Before: "The tool is not just a decompiler, but a complete reverse-engineering workbench."
- After: "The tool provides a decompiler, a debugger, and a hex editor." (only if true), or "The tool is a reverse-engineering workbench."
- Before: "The issue isn't sourcing, it's framing."
- After: "The article frames the event as a scandal, which the sources do not support."

Humans write these too (myth-busting articles, rhetoric). Flag repetition, not a single use.

## 4. Openings that define a title as if it were a thing

**Forms:** "[Title] refers to…", "[Title] is the chronological list of…", "The '[Title]' is a curated compilation of…".

**Why it hurts:** for a list or a broad topic, the first sentence treats the page title as a real-world entity.

**Fix:** open with the subject itself.

- Before: "Historic churches of Lamont County refers to the religious buildings…"
- After: "Lamont County has eleven churches built before 1900."

## 5. Rule of three

**Forms:** "adjective, adjective, and adjective"; "phrase, phrase, and phrase"; three parallel bullet points; three-part closing sentences.

**Why it hurts:** triplets make shallow analysis look comprehensive. They stand out most where nobody would add a flourish (emails, change summaries, comments).

**Fix:** keep the items the facts support. If there are two, write two. If there is one, write one. Do not pad to three and do not cut a genuine list of three.

- Before: "The program is innovative, inclusive, and impactful."
- After: "The program enrolled 300 students from 12 countries in its first year."

## 6. Elegant variation (synonym cycling)

**Sign:** the same entity renamed in each sentence to avoid repetition ("the artists", "these non-conformist creators", "their creativity", "the group").

**Why it hurts:** readers wonder whether each name is a different thing. Older models had a repetition penalty that caused this.

**Fix:** pick the clearest name and repeat it, or use a pronoun.

Caveat: some writers avoid repetition deliberately (this is taught in some school systems). Flag only when it causes ambiguity.

## 7. Section summaries

**Words to watch:** "In summary", "In conclusion", "Overall", "To sum up", "Ultimately", sections titled "Conclusion" in non-essay text.

**Why it hurts:** restates what the reader just read.

**Fix:** delete the summary sentence or section. Keep a conclusion only in genres that require one (essays, reports with an executive summary), and make it add a decision, recommendation, or open question.

## 8. Uniform sentence rhythm

**Sign:** nearly every sentence falls in the same length band (roughly 8–20 words), with heavy use of periods and commas and no variation. Reported for recent models; low confidence on its own.

**Fix:** vary length naturally. Combine closely related short sentences; split overloaded ones. Do not force variety for its own sake.

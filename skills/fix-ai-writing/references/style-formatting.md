# Style and Formatting Patterns

Visual and typographic habits. Judge every item against the target medium: what is a defect in wikitext or a plain email may be correct in a Markdown README or a slide.

## Contents

1. Title Case headings
2. Overuse of bold
3. Inline-header lists (bold label + colon)
4. Wrong heading levels
5. Emoji in headings and list items
6. Curly quotes and apostrophes
7. Em dashes (and their over-correction)
8. Markdown leaked into non-Markdown media
9. Fragmentation into lists and headings

## 1. Title Case headings

**Sign:** "Early Life And Career", "Key Features Of The Platform" where the house style is sentence case.

**Fix:** use the medium's convention. Wikipedia, most docs, and most style guides use sentence case: "Early life and career".

## 2. Overuse of bold

**Sign:** several bold phrases per paragraph in running prose; bold used for emphasis rather than for defined terms or UI labels; literal `**asterisks**` where the medium does not render Markdown.

**Fix:** remove bold from prose. Keep it only where the style guide requires it (for example the subject's name in a Wikipedia lead, a term at its definition, UI labels in docs).

## 3. Inline-header lists

**Sign:**

```markdown
- **Scalability:** The system scales to many users.
- **Security:** It uses industry-standard encryption.
- **Flexibility:** It adapts to various workflows.
```

Each bullet is a bold label, a colon, and a generic sentence. Often combined with a rule-of-three structure.

**Fix:** if the content is narrative, convert it to a paragraph with specific facts. If a list is genuinely appropriate (reference material, options), drop the bold labels or keep the labels and replace the generic sentences with concrete details.

- After: "The system handled 40,000 concurrent users in load tests and encrypts data at rest with AES-256."

## 4. Wrong heading levels

**Sign:** a top-level heading repeating the document title at the top of a section of a larger page; several top-level headings in one article; headings on every two-sentence block.

**Fix:** follow the medium's hierarchy. On Wikipedia, sections start at level 2. In Markdown docs, one `#` title per file.

## 5. Emoji in headings and list items

**Sign:** "🚀 Getting Started", "✅ Benefits", "📌 Key Takeaways" in formal or reference text.

**Fix:** remove them, unless the medium and house style use them deliberately (some READMEs, social posts, internal templates). Respect existing project conventions.

## 6. Curly quotes and apostrophes

**Sign:** typographic quotes (“ ” ‘ ’) in a medium that uses straight quotes (wikitext, source code, many docs), or a mix of both in one document.

**Fix:** normalize to the medium's convention. A curly quote alone is a weak sign: word processors and phones produce them.

## 7. Em dashes (and their over-correction)

**Sign:** frequent em dashes (—) where a comma, colon, parentheses, or period would be normal, used to "punch up" clauses or set up reveals ("The answer — surprisingly — was simple."). AI em dashes are often surrounded by spaces. More common in comments and conversational text than in articles.

**Caveats:**
- Professional writers and editors use em dashes legitimately. A single em dash is not a sign; frequency and the "reveal" rhythm are.
- Some recent models were tuned to avoid em dashes entirely, which produced the opposite tell: monotonous commas and periods, no dashes, colons, semicolons, or parentheses at all.

**Fix:** keep at most the dashes that do real work. Replace the rest with the punctuation the sentence needs (comma, colon, parentheses, or a full stop), choosing case by case. Do not replace every dash with a comma; vary punctuation as the grammar dictates.

- Before: "The update — which took months — finally shipped — and users loved it."
- After: "The update took months to build. It shipped in May, and support tickets fell by a third."

## 8. Markdown leaked into non-Markdown media

**Sign (definitive when the medium does not render Markdown):** `**bold**`, `## Heading`, `---` dividers, `[text](url)` links, and above all triple-backtick fences around the whole text (often preceded by a language word such as "wikitext" or "html").

**Fix:** convert to the medium's markup (for example `'''bold'''` and `== Heading ==` in wikitext, `[url text]` for external links) or to plain text. Remove the fences and the language label.

## 9. Fragmentation into lists and headings

**Sign:** a short answer or article broken into many headed sections and bullet lists where connected prose would read better; "Key Takeaways" or "Overview" headings on short text.

**Fix:** merge into paragraphs that explain how the points relate. Keep lists for genuinely list-shaped content (steps, options, specs).

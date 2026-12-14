# False Positives and Limits

Read before writing any report. Style signs are clues, not proof. Over-flagging insults human writers and buries the findings that matter.

## Contents

1. Principles
2. Things that are NOT signs
3. Signs that point to human writing
4. Domain and context exceptions
5. Reporting language

## 1. Principles

- **Clusters, not tokens.** One AI-vocabulary word, one em dash, or one triplet is ordinary English. Many signs from several families in one passage are a pattern.
- **Detectors and intuition are unreliable.** Automated detectors have meaningful error rates and are fooled by paraphrasing. Studies show untrained people distinguish AI from human text at roughly chance level; even experts misclassify some human text.
- **Human and AI writing are converging.** People now pick up AI phrasing in their own writing. A word that is common in AI text is not evidence by itself.
- **Date matters.** Text published before 30 November 2022 (public release of ChatGPT) was not written by a public chatbot. Any AI-like features in it are coincidence.
- **Signs are symptoms.** Do not just remove surface markers; that only hides problems. Fix what the marker points at (vagueness, puffery, unsupported claims) or leave the text alone.
- **No authorship verdicts.** The skill improves text. It never concludes that a person used AI.

## 2. Things that are NOT signs

Do not flag these on their own:

- **Perfect grammar.** Many writers are skilled or edited professionally.
- **Mixed registers** (casual next to formal, clinical next to emotional). Can reflect personality, age, neurodivergence, or several authors.
- **"Bland" or "robotic" prose.** AI text skews positive and verbose rather than robotic.
- **Formal, academic, or "fancy" vocabulary** in general. Only specific words are overused; formality itself is not a sign.
- **Isolated transition words** ("Consequently", "Moreover", "Notably"). Accepted by style guides and common in human essays.
- **Unsourced content.** Most unsourced text predates chatbots, and modern chatbots often cite sources.
- **Sourced content.** Citations do not prove accuracy or human authorship either way.
- **Random-looking markup** (stray `<span>` tags, misplaced formatting). Usually from editors, translators, or browser extensions.
- **Correct complex markup.** Visual editors and previews make it easy.
- **A single em dash, a single curly quote, a single "not only… but also".**
- **Lists and headings in documents where they belong** (READMEs, specs, release notes).

## 3. Signs that point to human writing

Weak evidence, but useful for calibration. AI text tends to avoid:

- Simple "there is", "it has", "was" constructions.
- Plain verbs over stiff ones: "wrote" (not "authored"), "moved" (not "relocated"), "used" (not "utilized"), "tried" (not "attempted"), "died" (not "passed away").
- Definite superlatives: "is the only", "was the first", "one of the best".
- Hedges and intensifiers: "very", "perhaps", "tends to".
- Mildly wordy idioms: "in order to", "as a result of", "the fact that", "all of the".
- Consistent personal style across old (pre-2022) and new writing.
- Typos, idiosyncratic punctuation, and opinions stated with a first-person stake.

Do not "fix" these when they are correct; they are often what the rewrite should aim for.

## 4. Domain and context exceptions

- **Literal uses:** "underscore" (character, film score), "landscape" (terrain, page orientation), "key" (musical, cryptographic), "robust" (statistics term), "tapestry" (textile).
- **Technical prose:** "leverage" in finance, "align" in typography or bioinformatics, "enhance" in imaging.
- **Marketing copy:** some promotional tone is the genre. Flag only empty, generic praise.
- **Essays and reports:** a conclusion section is expected. Flag only conclusions that merely restate.
- **Template boilerplate:** official templates include guidance comments and `example.com`; check before flagging as placeholders.
- **Non-native writers:** may avoid repetition, favor formal phrasing, or use translated idioms. These are not AI signs.
- **Wiki-specific signs** (submission templates, edit summaries, reference syntax) apply only to wiki text. Do not apply them to emails or docs.
- **Fiction:** this skill does not cover fiction-specific clichés.

## 5. Reporting language

Write findings about the text, never about the author:

| Avoid | Write |
|-------|-------|
| "This was written by ChatGPT." | "Paragraph 2 contains leftover chat text ('I hope this helps')." |
| "Obviously AI-generated." | "Dense cluster of inflated-significance phrasing in the lead." |
| "The author used AI to fake sources." | "Two DOIs resolve to unrelated papers; verify before publishing." |

If the user explicitly asks "was this written by AI?", list the observed signs with their confidence levels and state that style analysis cannot establish authorship.

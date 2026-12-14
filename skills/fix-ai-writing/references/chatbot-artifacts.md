# Chatbot Artifacts

Text that was meant for the person chatting with the model, not for the final reader, and was pasted in by mistake. These are the most reliable signs and always need fixing.

## Contents

1. Collaborative communication
2. Prompt refusals and knowledge-cutoff statements
3. Hedging disclaimers about available information
4. Didactic "it's important to note" disclaimers
5. Placeholders and fill-in templates
6. Abrupt cut-offs
7. Process notes in change summaries, commit messages, and comments
8. Customer-service tone in replies

## 1. Collaborative communication

**Words to watch:** "Certainly!", "Of course!", "Absolutely! Here's…", "Great question", "You're absolutely right!", "I hope this helps", "Let me know if…", "Would you like me to…", "Is there anything else", "Here is a more detailed breakdown", "Here's a template for…", "Feel free to adjust", "Check / verify / confirm … before publishing / submitting", "Editor note", "Submission note", "Delete this section before submission", "once confirmed", "after the draft is accepted", "Let's walk through this".

**Where it hides:** the first and last lines, HTML or code comments (`<!-- … -->`), footnote areas, and closing paragraphs ("By leveraging these tips, you can…").

**Fix:** delete it completely, including surrounding framing ("Here is the article:"). If an editor note contains an instruction the author must act on (for example "verify this date"), move it to the report under "Needs verification" instead of keeping it in the text.

## 2. Prompt refusals and knowledge-cutoff statements

Mostly older models, still seen in pasted text.

**Words to watch:** "As an AI language model", "As a large language model", "I cannot provide … but I can…", "I'm sorry, but", "As of my last knowledge update", "Up to my last training update", "I don't have access to real-time information".

**Fix:** delete. If the sentence hid a real gap ("I don't have data on 2024 sales"), replace it with a `[TODO: …]` marker and list it in the report.

## 3. Hedging disclaimers about available information

The model fills a gap by announcing the gap, then often speculates anyway.

**Words to watch:**

- "While specific details are limited / scarce…", "not widely available / documented / disclosed", "based on available information", "in the provided sources / search results", "keeps personal details private", "maintains a low profile", "Below is an overview based on available information".
- Recent form: "[claim] should be treated / presented as … rather than …", "the available information does not establish that…", "… does not by itself establish…", "should not be confused with", "should be distinguished from".

**Why it hurts:** the reader does not care what the model could find. The follow-up speculation ("the area likely supports diverse wildlife") is unsupported, and even the claim that information "is not documented" is unverified.

**Fix:** delete the disclaimer and any "likely" speculation that follows. Keep only what is supported. If a genuine uncertainty matters to the reader, state it once, plainly, with its source ("The birth year is disputed: the census says 1901, his memoir 1903.").

## 4. Didactic "it's important to note" disclaimers

**Words to watch:** "It's important to note that", "It is crucial to differentiate", "It's worth noting", "It's important to remember", "Keep in mind that", safety or controversy advice aimed at an imagined reader.

**Fix:** delete the frame and keep the fact if it is relevant: "It's important to note that these caucuses operate outside the formal structure" → "These caucuses operate outside the formal structure." Delete unsolicited advice entirely.

## 5. Placeholders and fill-in templates

**Definitive when left unfilled:**

- Bracketed slots: `[Your Name]`, `[Company Name]`, `[Year]`, `[Founder Names]`, `[Insert X]`, `[Article Title 1]`, `[link to …]`.
- Parenthetical instructions: "(Add your channel URL here)", "(If available)", "(optional)".
- Fake dates: `2025-XX-XX`, `2026-xx-xx`, especially in citation access dates.
- Fake URLs: `INSERT_SOURCE_URL_1`, `INSERT_WEBSITE_URL_HERE`, `PASTE_…_URL_HERE`, `SOURCE_PUBLISHER`, `example.com/source1`, `example.com/article`, "Example Source Title".
- Comments such as `<!-- Add if available with citation -->`.

**Caveats:** bare `example.com` is a standard placeholder in many templates and docs. Some official templates contain their own guidance comments. Check the template before flagging; flag only slots the author obviously meant to fill.

**Fix:** never guess the missing value. Replace the slot with a visible `[TODO: <what is missing>]` marker, or delete the sentence if it is only filler, and list every TODO in the report.

## 6. Abrupt cut-offs

**Sign:** the text stops mid-sentence or mid-list, typically after a long generation hit an output limit.

**Caveat:** a bad copy-paste causes the same thing.

**Fix:** do not invent the ending. Close the last complete sentence, and flag the truncation in the report so the author can supply the missing part.

## 7. Process notes in change summaries, commit messages, and comments

Short meta-text (wiki edit summaries, commit messages, PR descriptions, ticket comments) shows its own tells. Nobody uses a chatbot for a one-line summary while writing the change by hand, so these signal the whole change was generated.

**Words to watch:**

- Canned compliance assurances: "ensured that … adheres to", "in compliance with guidelines", "improved clarity and flow", "enhanced readability", "refined", "streamlined", "enriched", "neutral / encyclopedic tone", "verifiability".
- Procedural statements about what was not changed: "while preserving the original meaning", "retained existing structure", "avoided introducing", "aimed to".
- Overemphasis on sourcing: "added verified information", "with reliable, independent, peer-reviewed sources".
- Itemized parameter or config names with markup, and "addressed reviewer feedback by improving X, Y, and Z".
- First-person chatbot framing ("I revised the content…") and labels like "Concise edit summary:".

**Fix:** write what changed, concretely and briefly: "Add 2019 revenue figure (source: annual report)", "Fix broken link to spec". Delete assurances and lists of what was preserved.

## 8. Customer-service tone in replies

**Sign (discussion comments, emails, support replies):** "I have carefully reviewed…", "I apologize for any inconvenience this may have caused", "If there are specific issues, please point them out and I will address them", long replies split into titled sections, insisting the text reflects the writer's own thoughts, asking critics to "focus on the content".

**Fix:** answer the actual point directly in a few sentences. Drop the ritual apologies and offers. Remove headings from short replies.

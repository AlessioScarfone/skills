# Citations and Markup Artifacts

Leaks of chatbot internals and fabricated or careless references. Some of these are the most definitive signs; all of them can mislead readers, so fixing them matters more than any style issue.

## Contents

1. Exposed chatbot citation markup
2. AI tracking parameters in URLs
3. Footnote back-link characters
4. Broken or invented links
5. Invalid DOIs and ISBNs
6. DOIs that lead to unrelated works
7. Book citations without pages, or pages that do not support the claim
8. Reference bookkeeping errors
9. Nonexistent templates and categories

## 1. Exposed chatbot citation markup

**Definitive strings:** `contentReference[oaicite:N]`, `:contentReference[oaicite:N]{index=N}`, `oai_citation`, `turn0search0`, `turn0news1`, `【N†source】`, `citeturn0search1`, `[cite_start]`, `[cite: N]`, `grok_card`, and similar bracketed tokens that are not part of the medium's syntax.

**Fix:** delete the token. If it stood where a citation belongs, insert `[TODO: citation]` and list the claim under "Needs verification". Do not fabricate a replacement source.

## 2. AI tracking parameters in URLs

**Strings:** `utm_source=chatgpt.com`, `utm_source=openai`, `utm_source=copilot.com`, `referrer=grok.com`.

**Meaning:** near-proof that a chatbot was used to find the link, not proof that it wrote the text (some writers use chatbots only to find sources).

**Fix:** strip the parameter from the URL (and the leftover `?` or `&`). Then check the link actually supports the claim, or flag it for verification.

- Before: `https://www.example-news.com/story?utm_source=chatgpt.com`
- After: `https://www.example-news.com/story`

## 3. Footnote back-link characters

**Sign:** `↩`, `↩︎`, `↩2` scattered in a reference list, copied from a chat interface's rendered footnotes. A closing chatbot line under the footnotes ("Would you like help formatting this?") is common alongside.

**Fix:** remove the characters and any chatbot line; rebuild the references in the medium's citation format.

## 4. Broken or invented links

**Sign:** several links in a new text return 404 or point to domains that never existed, with no archived copy.

**Caveats:** links can fail only for the reviewer (paywalls, institutional access); scripts can mangle identifiers; copy-paste can truncate URLs. Rot over years is normal; widespread failure in fresh text is not.

**Fix:** do not "repair" a link by guessing. If tools allow, check whether the URL resolves or has an archived copy. Otherwise list each suspicious link under "Needs verification".

## 5. Invalid DOIs and ISBNs

**Sign:** an ISBN whose check digit is wrong, or a DOI that does not resolve.

**Fix:** report it under "Needs verification". The scanner validates ISBN-10 and ISBN-13 check digits; DOIs need a lookup.

## 6. DOIs that lead to unrelated works

**Sign:** a well-formed DOI that resolves to a different paper, a different year, or a different author than the citation claims. Fabricated references often borrow real DOIs.

**Caveat:** some editors and tools insert low-numbered PubMed IDs by mistake; that is a bug, not necessarily fabrication, but still needs fixing.

**Fix:** flag for verification. Never keep a citation that resolves to the wrong work.

## 7. Book citations without pages, or pages that do not support the claim

**Sign:** a book cited for a specific claim with no page number; or a page number that, when the text is searchable, does not contain the claim. Frequently cited general textbooks are typical targets.

**Fix:** flag for verification with the specific claim it supports. Do not add a page number you have not checked.

## 8. Reference bookkeeping errors

**Signs:** references defined in a reference list but never used in the text; references used but never defined; malformed reuse syntax repeated after every sentence; a reference list whose numbering does not match the inline markers.

**Fix:** remove unused definitions, flag undefined ones, and correct the syntax to the medium's format.

## 9. Nonexistent templates and categories

**Sign (wiki and templated systems):** calls to templates, macros, components, or categories that do not exist in the target system; pre-filled status templates (for example a submission template already marked "declined") that the author could not have meant to add.

**Fix:** remove them or replace with existing equivalents, and note each in the report.

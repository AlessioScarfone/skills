#!/usr/bin/env python3
"""
scan-ai-patterns.py: flag common signs of AI-generated writing in ENGLISH text.

Patterns follow the Wikipedia field guide "Signs of AI writing". Matches are
leads for a human or agent reviewer, not verdicts: the script cannot judge
context, literal meanings, or genre.

Usage:
    python3 scripts/scan-ai-patterns.py --path draft.md
    python3 scripts/scan-ai-patterns.py --path draft.txt --medium plain
    python3 scripts/scan-ai-patterns.py --path draft.md --language-only

Output lines:
    SUCCESS [language] ...        text is English
    WARN [language] ...           mixed or too short to judge
    FAIL [language] ...           text is not English: stop
    FAIL [<category>] L<n>: ...   definitive artifact (chatbot leftover, placeholder, ...)
    WARN [<category>] L<n>: ...   pattern match to review in context
    WARN [cluster] L<n>: ...      paragraph with many matches from several families
    SUMMARY ...                   counts per confidence level and category

Exit codes:
    0  scan completed, no definitive artifacts
    1  scan completed, definitive artifacts found
    2  input error, or text is not English
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

# --------------------------------------------------------------------------
# Language detection (stopword ratio)
# --------------------------------------------------------------------------

STOPWORDS = {
    "English": set(
        "the and of to a in is that it for was on with as are be this by at from "
        "or an have not but which were they has been their his her he she we you "
        "i will would can there its these those than then also into about".split()
    ),
    "Italian": set(
        "il la di che e è per un una non del della le gli con sono si da al nel "
        "come anche più ma lo dei delle questo questa nella alla degli".split()
    ),
    "Spanish": set(
        "el la de que y en los las del se por un una con no es para al lo como "
        "más pero sus su este esta son fue muy".split()
    ),
    "French": set(
        "le la les de des et en un une du que qui est pour dans pas sur au avec "
        "ce il elle sont par plus mais nous vous aux cette".split()
    ),
    "German": set(
        "der die das und ist nicht ein eine zu den mit von sich des auf für im "
        "dem es sie auch wird sind oder aber wir ich nach bei".split()
    ),
    "Portuguese": set(
        "o a os as de que e do da em um uma para com não é por mais se dos das "
        "no na mas como ao foi são pelo pela".split()
    ),
    "Dutch": set(
        "de het een en van is dat op te in voor niet met zijn er aan ook als "
        "maar bij door wordt worden dit die".split()
    ),
}

WORD_RE = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.UNICODE)
MIN_WORDS_FOR_LANGUAGE = 40
MIN_WORDS_PER_PARAGRAPH = 25


def language_scores(text: str) -> tuple[int, dict[str, float]]:
    words = [w.lower() for w in WORD_RE.findall(text)]
    total = len(words)
    if total == 0:
        return 0, {lang: 0.0 for lang in STOPWORDS}
    return total, {
        lang: sum(1 for w in words if w in sw) / total for lang, sw in STOPWORDS.items()
    }


def non_latin_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    non_latin = sum(1 for c in letters if "LATIN" not in unicodedata.name(c, ""))
    return non_latin / len(letters)


def classify_language(text: str) -> tuple[str, str]:
    """Return (level, message) where level is SUCCESS, WARN or FAIL."""
    if non_latin_ratio(text) > 0.3:
        return "FAIL", "text is mostly in a non-Latin script, not English"
    total, scores = language_scores(text)
    if total < MIN_WORDS_FOR_LANGUAGE:
        return "WARN", f"text too short ({total} words) for a reliable check; judge by reading"
    top = max(scores, key=scores.get)
    en = scores["English"]
    if top == "English" and en >= 0.2:
        return "SUCCESS", f"English (stopword ratio {en:.2f}, {total} words)"
    if top != "English" and scores[top] >= 0.15:
        return "FAIL", f"text appears to be {top}, not English (ratio {scores[top]:.2f} vs English {en:.2f})"
    if en < 0.12:
        return "FAIL", f"text does not appear to be English (English stopword ratio {en:.2f})"
    return "WARN", f"language unclear (English stopword ratio {en:.2f}); judge by reading"


def paragraphs(lines: list[str]) -> list[tuple[int, str]]:
    """Return (start_line, text) for blank-line separated paragraphs (1-based)."""
    out, buf, start = [], [], None
    for i, line in enumerate(lines, 1):
        if line.strip():
            if start is None:
                start = i
            buf.append(line)
        elif buf:
            out.append((start, " ".join(buf)))
            buf, start = [], None
    if buf:
        out.append((start, " ".join(buf)))
    return out


def non_english_paragraphs(lines: list[str]) -> list[int]:
    flagged = []
    for start, para in paragraphs(lines):
        total, scores = language_scores(para)
        if total < MIN_WORDS_PER_PARAGRAPH:
            continue
        top = max(scores, key=scores.get)
        if top != "English" and scores[top] >= 0.15:
            flagged.append(start)
    return flagged


# --------------------------------------------------------------------------
# Pattern catalogue
# --------------------------------------------------------------------------
# Each category: (confidence, family, reference file, [regex...])
# confidence: "definitive" -> FAIL line, "pattern" -> WARN line.

I = re.IGNORECASE

CATEGORIES: dict[str, tuple[str, str, str, list[str]]] = {
    # ---- chatbot artifacts (definitive) -----------------------------------
    "chatbot-leftover": ("definitive", "artifact", "chatbot-artifacts.md", [
        r"^\s*(certainly|absolutely|of course|sure thing|great question)[!,.]",
        r"\bI hope (this|that) (helps|was helpful)\b",
        r"\bI hope you find\b",
        r"\bwould you like me to\b",
        r"\bis there anything else (I|you)\b",
        r"\bhere(?:'s| is) (a|an|the|your) (revised|updated|rewritten|draft|template|more detailed|detailed|polished|refined)\b",
        r"\byou(?:'re| are) absolutely right\b",
        r"\bI(?:'d| would) be happy to help\b",
        r"\b(editor|submission|reviewer)(?:'s)? notes?\s*[:(]",
        r"\bdelete this (section|note|comment) before\b",
        r"\blet(?:'s| us) walk through\b",
    ]),
    "refusal-or-cutoff": ("definitive", "artifact", "chatbot-artifacts.md", [
        r"\bas an AI\b",
        r"\bas a (large )?language model\b",
        r"\b(as of|up to) my (last|latest|most recent) (knowledge|training) (update|cutoff|cut-off)\b",
        r"\bmy (knowledge|training) (cutoff|cut-off)\b",
        r"\bI (don't|do not|cannot|can't) (have )?(access to )?real-time (information|data)\b",
    ]),
    "placeholder": ("definitive", "artifact", "chatbot-artifacts.md", [
        r"\[(your|insert|add|placeholder|company|organi[sz]ation|founder|entertainer|author|person|article title|link to|year|date|name|email|phone|address|url|title|source)\b[^\]\n]{0,40}\]",
        r"\b20\d\d-(?:xx|XX)-(?:xx|XX)\b",
        r"\bINSERT_[A-Z_]+\d*\b",
        r"\bPASTE_[A-Z_]+\b",
        r"\bSOURCE_PUBLISHER\b",
        r"\bexample\.com/(source|article|reference|link)\w*",
        r"\bExample Source Title\b",
        r"\((add|insert) (your|the) [^)\n]{0,40}\)",
        r"\(if available\)",
        r"<!--\s*(add|insert)\b[^>]*-->",
    ]),
    "citation-markup": ("definitive", "artifact", "citations-markup.md", [
        r"contentReference\[oaicite:\d+\]",
        r"\boaicite\b",
        r"\boai_citation\b",
        r"\bturn\d+(search|news|view|fetch|file)\d+\b",
        r"【\d+†[^】]*】",
        r"\[cite_start\]",
        r"\[cite:\s*\d",
        r"\bciteturn\d",
        r"\bgrok_card\b",
    ]),
    "tracking-parameter": ("definitive", "artifact", "citations-markup.md", [
        r"[?&]utm_source=(chatgpt\.com|openai|copilot\.com)\b",
        r"[?&]referrer=grok\.com\b",
    ]),
    "footnote-backlink": ("definitive", "artifact", "citations-markup.md", [
        r"↩",
    ]),
    # ---- content patterns -------------------------------------------------
    "significance": ("pattern", "content", "content-patterns.md", [
        r"\b(is|was|are|were|stands as|serves as|remains) an? (enduring |lasting |powerful )?(testament|reminder)\b",
        r"\b(crucial|pivotal|vital|significant|key|central|instrumental) (role|moment|turning point|milestone)\b",
        r"\b(underscor|highlight|emphasi[sz])\w* (its|their|the|his|her) (importance|significance|role|commitment)\b",
        r"\breflect\w* (the |a )?broader\b",
        r"\bsymboli[sz]\w* (its|their|the|his|her) (ongoing|enduring|lasting)\b",
        r"\bsetting the stage for\b",
        r"\b(represents?|represented|marks?|marked|signals?|signaled|signalled) a (shift|turning point|milestone|new era|new chapter)\b",
        r"\bevolving landscape\b",
        r"\bfocal point\b",
        r"\bindelible mark\b",
        r"\bdeeply rooted\b",
        r"\bforms? part of the (wider|broader)\b",
        r"\b(enduring|lasting) (legacy|impact|influence|relevance)\b",
        r"\b(shaped|shaping|sparked|generated|fueled|fuelled|prompted) (broader |public |ongoing )?(debates?|discussions?|conversations?|reflection)\b",
        r"\bbroader (debates?|discussions?|conversations?|reflection)\b",
        r"\bdistinction (matters|is important) because\b",
        r"\bcontinued relevance\b",
    ]),
    "superficial-tail": ("pattern", "content", "content-patterns.md", [
        r",\s+(further\s+)?(highlighting|underscoring|emphasi[sz]ing|ensuring|reflecting|symboli[sz]ing|contributing to|cultivating|fostering|encompassing|enhancing|showcasing|solidifying|reinforcing|cementing)\b",
        r"\bvaluable insights?\b",
        r"\bresonat\w+ (deeply )?with\b",
    ]),
    "vague-connection": ("pattern", "content", "content-patterns.md", [
        r"\bin (connection|association) with\b",
        r"\b(particularly|widely|principally|closely|primarily|often) associated with\b",
    ]),
    "vague-attribution": ("pattern", "content", "content-patterns.md", [
        r"\bindustry reports\b",
        r"\bobservers have (noted|cited|said)\b",
        r"\bexperts (argue|say|note|believe|agree)\b",
        r"\bsome (critics|scholars|observers|commentators) (argue|say|note|suggest)\b",
        r"\bcritics have (widely )?(praised|noted|lauded)\b",
        r"\bseveral (sources|publications|outlets)\b",
        r"\bwidely (regarded|considered|recognized|recognised|praised|interpreted|acclaimed)\b",
    ]),
    "media-coverage": ("pattern", "content", "content-patterns.md", [
        r"\bindependent coverage\b",
        r"\b(local|regional|national|international|major) (media|press|news)( outlets| coverage)?\b",
        r"\btrade publications\b",
        r"\b(music|business|tech|technology|industry) outlets\b",
        r"\bextensively documented\b",
        r"\b(has been|have been) (featured|profiled|cited|mentioned) in\b",
    ]),
    "records-identification": ("pattern", "content", "content-patterns.md", [
        r"\b(databases?|records?|listings?|filings?|materials|profiles?|curriculum vitae)\s+(identif|list|describ)\w*\b[^.\n]{0,50}\bas\b",
        r"\bidentified (him|her|them|it)\b[^.\n]{0,30}\bas\b",
        r"\bprofessional profile lists\b",
    ]),
    "online-presence": ("pattern", "content", "content-patterns.md", [
        r"\b(digital|online|social media) presence\b",
    ]),
    "challenges-formula": ("pattern", "content", "content-patterns.md", [
        r"\bdespite (its|their|these|this|the|his|her)\b[^.\n]{0,80}\bfaces?\b[^.\n]{0,30}\bchallenges\b",
        r"\bdespite these challenges\b",
        r"\bfuture (outlook|prospects|directions)\b",
        r"\bchallenges and (legacy|future|opportunities)\b",
    ]),
    "awards-section": ("pattern", "content", "content-patterns.md", [
        r"^\s*(#{1,6}|={2,6})\s*(awards and recognition|recognition|accolades and recognition)\b",
    ]),
    "promotional": ("pattern", "content", "content-patterns.md", [
        r"\bnestled\b",
        r"\bin the heart of\b",
        r"\bgroundbreaking\b",
        r"\brenowned\b",
        r"\bnatural beauty\b",
        r"\bdiverse (array|range) of\b",
        r"\bcommitment to\b",
        r"\bbreathtaking\b",
        r"\bexemplif\w+\b",
        r"\brich (history|heritage|culture|cultural|tradition|legacy)\b",
        r"\bworld-class\b",
        r"\bstate-of-the-art\b",
        r"\bseamless(ly)?\b",
    ]),
    # ---- language patterns ------------------------------------------------
    "ai-vocabulary": ("pattern", "language", "language-patterns.md", [
        r"^\s*additionally\b",
        r"\balign(s|ed|ing)? with\b",
        r"\bboast(s|ed|ing)?\b",
        r"\bbolster(s|ed|ing)?\b",
        r"\bcrucial\b",
        r"\bdeep dive\b",
        r"\bdelv(e|es|ed|ing)\b",
        r"\bemphasi[sz](e|es|ed|ing)\b",
        r"\benduring\b",
        r"\benhanc(e|es|ed|ing)\b",
        r"\bfoster(s|ed|ing)?\b",
        r"\bgarner(s|ed|ing)?\b",
        r"\bhighlight(s|ed|ing)?\b",
        r"\binterplay\b",
        r"\bintricat(e|ely|acy|acies)\b",
        r"\blandscapes?\b",
        r"\bmeticulous(ly)?\b",
        r"\bpivotal\b",
        r"\brobust\b",
        r"\bshowcas(e|es|ed|ing)\b",
        r"\btapestry\b",
        r"\btestament\b",
        r"\bunderscor(e|es|ed|ing)\b",
        r"\bvaluable\b",
        r"\bvibrant\b",
        r"\bmultifaceted\b",
        r"\bleverag(e|es|ed|ing)\b",
    ]),
    "copula-avoidance": ("pattern", "language", "language-patterns.md", [
        r"\b(serves|served|serving|stands|stood|functions|functioned|operates|operated) as (a|an|the)\b",
        r"\bholds the distinction of\b",
        r"\bventured into\b",
        r"^[^.\n]{0,80}\brefers to (the|a|an)\b",
    ]),
    "negative-parallelism": ("pattern", "language", "language-patterns.md", [
        r"\bnot only\b[^.\n]{0,120}\bbut\b",
        r"\bnot just\b[^.\n]{0,80}\b(but|it(?:'s| is))\b",
        r"\b(it|this|that)(?:'s| is| was) not\b[^.\n]{0,60}[,;:—–]\s*(it(?:'s| is)|but)\b",
        r"\b(isn't|wasn't|aren't)\b[^.\n]{0,60}[,;:—–]\s*(it(?:'s| is)|but)\b",
        r"\bno \w+, no \w+, (just|only)\b",
        r"(^|\.\s+)Rather,",
        r"\brather than\b",
    ]),
    "hedging-disclaimer": ("pattern", "artifact", "chatbot-artifacts.md", [
        r"\b(while|although) (specific |detailed )?(details|information|data|records) (are|is|remain|remains) (limited|scarce|sparse)\b",
        r"\bnot (widely|extensively|publicly|readily) (available|documented|disclosed|known)\b",
        r"\bbased on (the )?available (information|data|sources)\b",
        r"\bin the (provided|available) (sources|search results|information|text)\b",
        r"\bshould be (treated|presented|understood|read|regarded|viewed) as\b[^.\n]{0,100}\brather than\b",
        r"\b(the )?available (information|evidence|sources) (does|do) not\b[^.\n]{0,20}\bestablish\b",
        r"\bdoes not by itself establish\b",
        r"\bshould not be confused with\b",
        r"\bshould be distinguished from\b",
        r"\b(maintains|keeps) a low profile\b",
        r"\bkeeps? (personal|private) (details|life|information) private\b",
    ]),
    "didactic-disclaimer": ("pattern", "artifact", "chatbot-artifacts.md", [
        r"\bit(?:'s| is) (important|crucial|essential|worth) (to note|to remember|noting|to differentiate|to understand|to mention)\b",
        r"\bkeep in mind that\b",
    ]),
    "chat-phrasing": ("pattern", "artifact", "chatbot-artifacts.md", [
        r"\blet me know if\b",
        r"\bfeel free to\b",
        r"\bhere(?:'s| is) (a|an) (breakdown|overview|summary)\b",
        r"\bcarefully reviewed\b",
        r"\bapologi[sz]e for any inconvenience\b",
        r"\bplease point (them|it) out\b",
    ]),
    "section-summary": ("pattern", "language", "language-patterns.md", [
        r"^\s*(in summary|in conclusion|to sum up|to summari[sz]e|overall|ultimately|in essence),",
        r"^\s*(#{1,6}|={2,6})\s*(conclusion|key takeaways|final thoughts)\b",
    ]),
    "change-summary": ("pattern", "artifact", "chatbot-artifacts.md", [
        r"\bwhile (preserving|retaining|maintaining|keeping) (the |all )?(original|existing)\b",
        r"\b(improved|enhanced|improving|enhancing) (overall )?(clarity|readability|flow|neutrality|tone)\b",
        r"\bensur\w+ (that )?(it |the \w+ )?(adheres|compliance|complies|consistency)\b",
        r"\bin (compliance|accordance) with\b[^.\n]{0,30}\b(guidelines|standards|policies)\b",
        r"\b(encyclopedic|neutral) tone\b",
        r"\badded (verified|sourced|reliable|independent) (information|content|sources|details)\b",
        r"\baddress(ed|ing) (the )?reviewer(?:'s|s')? feedback\b",
    ]),
}

DEFINITIVE = {k for k, v in CATEGORIES.items() if v[0] == "definitive"}
CLUSTER_FAMILIES = {"content", "language", "artifact"}

MARKDOWN_LEAK = [
    r"\*\*[^*\n]+\*\*",
    r"^#{1,6}\s+\S",
    r"^\s*-{3,}\s*$",
    r"\[[^\]\n]+\]\(https?://[^)\s]+\)",
    r"^\s*```",
]

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U00002B50\U00002705]"
)
HEADING_RE = re.compile(r"^\s*(?:#{1,6}\s+(.+?)\s*#*\s*$|={2,6}\s*(.+?)\s*={2,6}\s*$)")
SMALL_WORDS = {"a", "an", "the", "and", "or", "but", "of", "in", "on", "at", "to", "for",
               "by", "with", "from", "as", "vs", "via", "into", "per", "nor"}
ISBN_RE = re.compile(r"\bISBN(?:-1[03])?:?\s*([0-9Xx][0-9Xx\- ]{8,16}[0-9Xx])")


def compile_all():
    return {
        name: [re.compile(p, I | re.MULTILINE) for p in spec[3]]
        for name, spec in CATEGORIES.items()
    }


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------

def is_title_case(heading: str) -> bool:
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", heading)]
    if len(words) < 3:
        return False
    significant = [w for i, w in enumerate(words) if i == 0 or w.lower() not in SMALL_WORDS]
    if len(significant) < 3:
        return False
    if all(w.isupper() for w in significant):
        return False  # acronyms / ALL CAPS, not title case
    return all(w[0].isupper() for w in significant[1:])


def isbn_valid(raw: str) -> bool:
    digits = re.sub(r"[\s\-]", "", raw).upper()
    if len(digits) == 10 and re.fullmatch(r"\d{9}[\dX]", digits):
        total = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(digits))
        return total % 11 == 0
    if len(digits) == 13 and digits.isdigit():
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(digits))
        return total % 10 == 0
    return False


def code_fence_mask(lines: list[str]) -> list[bool]:
    """True for lines inside fenced code blocks (fence lines included)."""
    mask, inside = [], False
    for line in lines:
        if line.strip().startswith("```"):
            mask.append(True)
            inside = not inside
            continue
        mask.append(inside)
    return mask


def snippet(line: str, start: int, end: int, width: int = 40) -> str:
    left = max(0, start - width // 2)
    right = min(len(line), end + width // 2)
    text = line[left:right].strip()
    return ("…" if left > 0 else "") + text + ("…" if right < len(line) else "")


def scan(text: str, medium: str, max_per_category: int):
    lines = text.splitlines()
    patterns = compile_all()
    skip = code_fence_mask(lines) if medium == "markdown" else [False] * len(lines)

    findings: dict[str, list[tuple[int, str]]] = defaultdict(list)
    line_hits: dict[int, Counter] = defaultdict(Counter)

    for n, line in enumerate(lines, 1):
        if skip[n - 1] or not line.strip():
            continue
        for name, regs in patterns.items():
            spans: list[tuple[int, int]] = []
            for rx in regs:
                for m in rx.finditer(line):
                    # Skip matches overlapping one already reported in this category
                    if any(m.start() < e and s < m.end() for s, e in spans):
                        continue
                    spans.append((m.start(), m.end()))
                    findings[name].append((n, snippet(line, m.start(), m.end())))
                    line_hits[n][CATEGORIES[name][1]] += 1

        # Markdown leaked into a non-Markdown medium
        if medium in {"plain", "wiki", "html"}:
            for p in MARKDOWN_LEAK:
                m = re.search(p, line)
                if m:
                    findings["markdown-leak"].append((n, snippet(line, m.start(), m.end())))
                    break

        # Headings: title case and emoji
        h = HEADING_RE.match(line)
        if h:
            heading = h.group(1) or h.group(2) or ""
            if is_title_case(heading):
                findings["title-case-heading"].append((n, heading.strip()))
            if EMOJI_RE.search(heading):
                findings["emoji"].append((n, heading.strip()))
        elif re.match(r"^\s*([-*•]|\d+[.)])\s+", line) and EMOJI_RE.search(line[:12]):
            findings["emoji"].append((n, line.strip()[:60]))

        # Inline-header list items: "- **Label:** text" / "- **Label**: text"
        if re.match(r"^\s*([-*•]|\d+[.)])\s+(\*\*|''')[^*'\n]{1,40}:?(\*\*|''')\s*:?", line):
            findings["inline-header-list"].append((n, line.strip()[:60]))

        # Bold density in prose lines
        if not h and len(re.findall(r"\*\*[^*\n]+\*\*|'''[^'\n]+'''", line)) >= 3:
            findings["bold-overuse"].append((n, line.strip()[:60]))

        # Spaced em dashes
        for m in re.finditer(r"\s—\s|\w—\w", line):
            findings["em-dash"].append((n, snippet(line, m.start(), m.end())))

        # ISBN checksums
        for m in ISBN_RE.finditer(line):
            if not isbn_valid(m.group(1)):
                findings["invalid-isbn"].append((n, m.group(0)))

    # Curly quotes only when mixed with straight quotes
    curly = len(re.findall(r"[“”‘’]", text))
    straight = len(re.findall(r"[\"']", text))
    if curly and straight:
        first = next(i for i, l in enumerate(lines, 1) if re.search(r"[“”‘’]", l))
        findings["mixed-quotes"].append((first, f"{curly} curly vs {straight} straight quote marks"))

    # Truncation: last non-empty line ends without terminal punctuation
    tail = next((l.rstrip() for l in reversed(lines) if l.strip()), "")
    if tail and len(tail.split()) > 6 and not re.search(r"[.!?:;)\]\"'”’>|*`=]$", tail) \
            and not HEADING_RE.match(tail):
        findings["possible-cutoff"].append((len(lines), tail[-60:]))

    # Clusters: paragraphs with many hits across families
    clusters = []
    for start, para in paragraphs(lines):
        hits, families = 0, set()
        n = start
        while n <= len(lines) and lines[n - 1].strip():
            for fam, c in line_hits.get(n, {}).items():
                if fam in CLUSTER_FAMILIES:
                    hits += c
                    families.add(fam)
            n += 1
        words = len(WORD_RE.findall(para))
        if hits >= 4 and len(families) >= 2:
            clusters.append((start, f"{hits} matches across {', '.join(sorted(families))} in {words} words"))
    return findings, clusters


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------

STYLE_REF = {
    "markdown-leak": ("definitive", "style-formatting.md"),
    "title-case-heading": ("pattern", "style-formatting.md"),
    "emoji": ("pattern", "style-formatting.md"),
    "inline-header-list": ("pattern", "style-formatting.md"),
    "bold-overuse": ("pattern", "style-formatting.md"),
    "em-dash": ("pattern", "style-formatting.md"),
    "mixed-quotes": ("pattern", "style-formatting.md"),
    "invalid-isbn": ("pattern", "citations-markup.md"),
    "possible-cutoff": ("pattern", "chatbot-artifacts.md"),
}


def report(findings, clusters, word_count: int, max_per_category: int) -> int:
    definitive_total, pattern_total = 0, 0
    per_category = {}

    def meta(name):
        if name in CATEGORIES:
            return CATEGORIES[name][0], CATEGORIES[name][2]
        return STYLE_REF[name]

    ordered = sorted(findings, key=lambda k: (meta(k)[0] != "definitive", k))
    for name in ordered:
        items = findings[name]
        level, ref = meta(name)
        # Em dashes: report only when frequent
        if name == "em-dash":
            density = len(items) * 1000 / max(word_count, 1)
            if len(items) < 3 and density < 5:
                continue
        per_category[name] = len(items)
        if level == "definitive":
            definitive_total += len(items)
        else:
            pattern_total += len(items)
        tag = "FAIL" if level == "definitive" else "WARN"
        for line_no, text in items[:max_per_category]:
            print(f"{tag} [{name}] L{line_no}: {text}  (see references/{ref})")
        if len(items) > max_per_category:
            print(f"{tag} [{name}] … {len(items) - max_per_category} more")

    for line_no, msg in clusters:
        print(f"WARN [cluster] L{line_no}: {msg}")

    vocab = per_category.get("ai-vocabulary", 0)
    density = vocab * 1000 / max(word_count, 1)
    cats = ", ".join(f"{k}={v}" for k, v in sorted(per_category.items(), key=lambda kv: -kv[1]))
    print(
        f"SUMMARY words={word_count} definitive={definitive_total} patterns={pattern_total} "
        f"clusters={len(clusters)} ai-vocabulary-per-1000-words={density:.1f}"
        + (f" | {cats}" if cats else "")
    )
    print("NOTE matches are leads, not verdicts; judge clusters in context "
          "(see references/false-positives.md). Rule of three and synonym cycling are not "
          "detected by this script; check them by reading.")
    return 1 if definitive_total else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Flag common signs of AI-generated writing in English text."
    )
    parser.add_argument("--path", required=True, help="Path to the text file to scan.")
    parser.add_argument(
        "--medium",
        choices=["markdown", "plain", "wiki", "html"],
        default="markdown",
        help="Target medium. Markdown syntax is flagged as a leak for plain, wiki and html. "
             "Default: markdown (code fences are skipped).",
    )
    parser.add_argument("--language-only", action="store_true",
                        help="Only check whether the text is English.")
    parser.add_argument("--max-per-category", type=int, default=15,
                        help="Maximum lines printed per category (default 15).")
    args = parser.parse_args()

    path = Path(args.path)
    if not path.is_file():
        print(f"FAIL [input] file not found: {path}", file=sys.stderr)
        return 2
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"FAIL [input] file is not valid UTF-8 text: {path}", file=sys.stderr)
        return 2
    if not text.strip():
        print(f"FAIL [input] file is empty: {path}", file=sys.stderr)
        return 2

    lines = text.splitlines()
    level, msg = classify_language(text)
    if level == "FAIL":
        print(f"FAIL [language] {msg}. This skill supports English text only.")
        return 2
    print(f"{level} [language] {msg}")
    if level == "SUCCESS":
        mixed = non_english_paragraphs(lines)
        if mixed:
            where = ", ".join(f"L{n}" for n in mixed[:10])
            print(f"WARN [language] mixed text: non-English paragraphs at {where}; leave them untouched")
    if args.language_only:
        return 0

    findings, clusters = scan(text, args.medium, args.max_per_category)
    word_count = len(WORD_RE.findall(text))
    return report(findings, clusters, word_count, args.max_per_category)


if __name__ == "__main__":
    sys.exit(main())

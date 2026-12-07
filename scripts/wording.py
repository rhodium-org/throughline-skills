#!/usr/bin/env python3
"""Mechanics of the throughline wording skill: a checker for the wording of
graph items and pages.

The judgement is in skills/wording/SKILL.md. This script only reports. It
writes no item, changes no file it reads, and never signs anything.

The rules here are this project's own. The script ships no word list. Its
vocabulary check runs only against files the user names: a general-word list,
a list of technical words, and a glossary graph.

  wording.py graph DIR | --dump FILE  [lists] [--procedural-types T,..] [--json OUT]
  wording.py page FILE.html           [lists] [--text ste|original|all] [--profile P]
                                      [--skip-quoted] [--json OUT]
  wording.py text FILE|-              [lists] [--profile P] [--json OUT]
  wording.py words DIR | --dump FILE  propose a general-word list from signed text

  lists: [--words FILE]... [--tech FILE]... [--glossary DIR|DUMP]...

Exit codes, as tl's: 0 no findings, 1 findings, 2 usage.
"""
from __future__ import annotations

# tl: implements tl-wording/REQ-0017@926db1b7ebca
import argparse
import collections
import html
import json
import re
import shutil
import statistics
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path


# tl: implements tl-wording/REQ-0004@9bed7b5077cf
LIMITS = {"procedural": 20, "descriptive": 25}
PROCEDURAL_TYPES = ("requirement", "system_requirement", "user_requirement", "nfr")

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’\-]*")
BE = r"(?:am|is|are|was|were|be|been|being)"
HAVE = r"(?:has|have|had|having)"
IRREGULAR = ("made|done|given|taken|shown|written|read|found|kept|sent|built|held|told|known|"
             "seen|set|put|left|run|paid|brought|chosen|caught|meant|said|spent|begun|broken|"
             "drawn|driven|eaten|fallen|forgotten|got|gotten|grown|hidden|hit|hung|laid|led|"
             "lost|met|proven|ridden|risen|shut|sold|sought|spoken|stolen|struck|sworn|taught|"
             "thrown|understood|won|worn|withdrawn")
PARTICIPLE = rf"(?:\w+ed|{IRREGULAR})"
PASSIVE = re.compile(rf"\b{BE}\s+(?:\w+ly\s+|not\s+)?{PARTICIPLE}\b", re.I)
PERFECT = re.compile(rf"\b{HAVE}\s+(?:\w+ly\s+|not\s+)?(?:been\b|{PARTICIPLE}\b)", re.I)
PHRASAL = re.compile(
    r"\b(?:bring|carry|check|come|fill|find|get|give|go|hand|look|make|pick|point|pull|put|"
    r"rule|run|set|shut|sign|sort|take|turn|work|write|figure|break|back|wrap|roll|kick|"
    r"lay|leave|hold|keep|call)(?:s|es|ed|ing|t)?\s+(?:up|out|off|down|over|back|away|on)\b",
    re.I)
OBLIGATION = re.compile(r"\b(?:shall|must)\b", re.I)
ASIDE = re.compile(r"\((?=[^()]*\b[a-z]{2,})[^()]*\)")

# Closed-class English: articles, pronouns, prepositions, conjunctions,
# determiners. Generic grammar, not anyone's dictionary; every other word must
# come from a list the user names.
FUNCTION_WORDS = set("""
a an the and or but nor if then than so as of to in on at by for from with into onto
over under about after before between through during without within across against
along among around behind below beneath beside beyond near off out up down since
until upon via per this that these those it its they them their theirs there here
not no yes is are was were be been being am do does did done has have had i you we
he she him his her hers our ours your yours who whom whose which what when where why
how all each every both either neither any some one other another such own same
""".split())


def lemmas(word: str):
    """The word and the stems a regular ending might hide."""
    yield word
    for suffix, repl in (("ies", "y"), ("es", ""), ("s", ""), ("ied", "y"), ("ed", ""),
                         ("ed", "e"), ("d", ""), ("ing", ""), ("ing", "e"), ("er", ""),
                         ("est", ""), ("ly", ""), ("’s", ""), ("'s", "")):
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            yield word[: -len(suffix)] + repl


def sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"”’)]))\s+(?=[A-Z0-9\"“‘(])", text)
    return [p for p in parts if WORD.search(p)]


# ── word lists ──────────────────────────────────────────────────────────────

# tl: implements tl-wording/REQ-0003@c4bbde69a154, tl-wording/REQ-0007@45bb86a18f62
class Vocabulary:
    """The three layers: glossary terms, the general-word list and declared
    technical words, plus the names to avoid with their replacements. Every
    entry comes from a file the user names; with none, there is no vocabulary
    check at all."""

    def __init__(self) -> None:
        self.accepted: set[str] = set()
        self.avoid: dict[str, str] = {}
        self.active = False

    def add_list(self, path: Path) -> None:
        """One entry a line; `#` starts a comment. `word -> replacement` marks a
        word to avoid."""
        self.active = True
        for line in path.read_text(encoding="utf-8").splitlines():
            entry = line.split("#", 1)[0].strip()
            if not entry:
                continue
            if "->" in entry:
                word, repl = (s.strip() for s in entry.split("->", 1))
                self.avoid[word.lower()] = repl
            else:
                for w in WORD.findall(entry):
                    self.accepted.add(w.lower())

    def add_glossary(self, items: list[dict]) -> None:
        """Each term's preferred name and aliases are technical names; its
        deprecated names are to be avoided, with the preferred name."""
        self.active = True
        for it in items:
            if it.get("type") != "term" or it.get("status") in ("rejected", "deleted"):
                continue
            attrs = it.get("attrs") or {}
            preferred = it.get("title") or ""
            for name in [preferred, *(attrs.get("aliases") or [])]:
                for w in WORD.findall(name):
                    self.accepted.add(w.lower())
            for name in attrs.get("deprecated_names") or []:
                self.avoid[name.lower()] = preferred

    def check(self, sentence: str) -> list[tuple[str, str]]:
        if not self.active:
            return []
        found = []
        low = sentence.lower()
        for name, repl in self.avoid.items():
            if re.search(rf"\b{re.escape(name)}\b", low):
                found.append(("avoid", f"{name} -> {repl}"))
        avoided = {w for name in self.avoid for w in WORD.findall(name)}
        for tok in WORD.findall(sentence):
            w = tok.lower().strip("'’-")
            if not w or w in FUNCTION_WORDS or w in avoided or w[0].isdigit():
                continue
            if tok.isupper() and len(tok) > 1:          # an acronym or a UID part
                continue
            if any(l in self.accepted for l in lemmas(w)):
                continue
            found.append(("unlisted", tok))
        return found


# ── the rules ───────────────────────────────────────────────────────────────

# tl: implements tl-wording/REQ-0004@9bed7b5077cf, tl-wording/REQ-0005@f71440bb0bc1, tl-wording/REQ-0006@c3a765d473ec
def check_sentence(s: str, profile: str, vocab: Vocabulary) -> tuple[int, list[tuple[str, str]]]:
    """Every finding for one sentence: (rule, the words that matched)."""
    found: list[tuple[str, str]] = []
    n = len(WORD.findall(s))
    limit = LIMITS[profile]
    if n > limit:
        found.append(("long-sentence", f"{n} words, {profile} allows {limit}"))
    found += [("passive", m.group(0)) for m in PASSIVE.finditer(s)]
    found += [("perfect-tense", m.group(0)) for m in PERFECT.finditer(s)]
    found += [("phrasal-verb", m.group(0)) for m in PHRASAL.finditer(s)]
    if ";" in s:
        found.append(("semicolon", ";"))
    obligations = OBLIGATION.findall(s)
    if len(obligations) > 1:
        found.append(("several-obligations", ", ".join(o.lower() for o in obligations)))
    found += [("aside", m.group(0)) for m in ASIDE.finditer(s)]
    found += vocab.check(s)
    return n, found


# ── sources of text ─────────────────────────────────────────────────────────

def dump(target: str | None, dump_file: str | None) -> list[dict]:
    if dump_file:
        data = json.loads(Path(dump_file).read_text(encoding="utf-8"))
    else:
        if shutil.which("tl") is None:
            sys.exit("wording: tl is not on PATH: pip install throughline, or pass --dump")
        r = subprocess.run(["tl", "-C", target, "dump", "--local"], capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr, file=sys.stderr)
            sys.exit(2)
        data = json.loads(r.stdout)
    items = data.get("items", data) if isinstance(data, dict) else data
    return list(items.values()) if isinstance(items, dict) else list(items)


LIVE_DEAD = {"rejected", "deleted"}


# tl: implements tl-wording/REQ-0009@8ce2a12fb47f
def graph_blocks(items: list[dict], procedural: set[str]):
    """(UID, field, profile, text): an item's text in its type's profile, its
    rationale as descriptive."""
    for it in sorted(items, key=lambda i: i.get("uid", "")):
        if it.get("status") in LIVE_DEAD:
            continue
        uid = it.get("uid", "?")
        if it.get("text"):
            yield uid, "text", "procedural" if it.get("type") in procedural else "descriptive", it["text"]
        if it.get("rationale"):
            yield uid, "rationale", "descriptive", it["rationale"]


BLOCK_TAGS = {"p", "li", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "dd", "dt",
              "figcaption", "caption", "footer", "summary"}
SKIP_TAGS = {"script", "style", "code", "pre", "kbd", "samp", "q", "blockquote", "svg", "template"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}


# tl: implements tl-wording/REQ-0009@8ce2a12fb47f
class Blocks(HTMLParser):
    """Text blocks of a page, each labelled by its element: `tag#id` where the
    element has an id, else `tag[n]`, the nth block of that tag on the page."""

    def __init__(self, want: str) -> None:
        super().__init__(convert_charrefs=True)
        self.want = want
        self.stack: list[tuple[str, dict]] = []
        self.open: list[list] = []          # [label, parts]
        self.counts: collections.Counter = collections.Counter()
        self.blocks: list[tuple[str, str]] = []

    def visible(self) -> bool:
        for tag, attrs in self.stack:
            if tag in SKIP_TAGS:
                return False
            t = attrs.get("data-text")
            if t and self.want != "all" and t != self.want:
                return False
        return True

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        self.stack.append((tag, a))
        if tag in BLOCK_TAGS:
            self.counts[tag] += 1
            label = f"{tag}#{a['id']}" if a.get("id") else f"{tag}[{self.counts[tag]}]"
            self.open.append([label, [], len(self.stack)])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            t, _ = self.stack.pop()
            if self.open and self.open[-1][2] > len(self.stack):
                label, parts, _ = self.open.pop()
                text = re.sub(r"\s+", " ", "".join(parts)).strip()
                if text:
                    self.blocks.append((label, text))
            if t == tag:
                break

    def handle_data(self, data):
        if self.open and self.visible():
            self.open[-1][1].append(data)


def page_blocks(path: Path, want: str) -> list[tuple[str, str]]:
    p = Blocks(want)
    p.feed(path.read_text(encoding="utf-8"))
    p.close()
    return p.blocks


QUOTED = re.compile(r"“[^”]*”|\"[^\"]*\"")


# ── reporting ───────────────────────────────────────────────────────────────

# tl: implements tl-wording/REQ-0009@8ce2a12fb47f, tl-wording/REQ-0016@89c1b7551dbe
def report(rows, lengths, label: str, out_json: str | None) -> int:
    """Print each finding against its UID or block with its rule, then the
    figures a rewrite records before and after."""
    findings = [f for r in rows for f in r["findings"]]
    by_rule = collections.Counter(f["rule"] for f in findings)
    figures = {
        "target": label,
        "sentences": len(lengths),
        "words": sum(lengths),
        "median_words": statistics.median(lengths) if lengths else 0,
        "longest": max(lengths) if lengths else 0,
        "sentences_with_findings": len(rows),
        "findings": dict(by_rule.most_common()),
    }
    for r in rows:
        for f in r["findings"]:
            print(f"{r['where']}  {f['rule']}  {f['detail']}  | {r['sentence']}")
    print(f"# {label}: {figures['sentences']} sentences, {figures['sentences_with_findings']} with "
          f"findings, longest {figures['longest']} words"
          + ("".join(f"; {k} {v}" for k, v in by_rule.most_common()) if by_rule else ""))
    if out_json:
        Path(out_json).write_text(json.dumps({"figures": figures, "rows": rows}, indent=1) + "\n",
                                  encoding="utf-8")
    return 1 if rows else 0


def run_checks(blocks, vocab: Vocabulary, skip_quoted: bool = False):
    rows, lengths = [], []
    for where, profile, text in blocks:
        if skip_quoted:
            text = QUOTED.sub("", text)
        for s in sentences(text):
            n, found = check_sentence(s, profile, vocab)
            lengths.append(n)
            if found:
                rows.append({"where": where, "profile": profile, "sentence": s,
                             "findings": [{"rule": r, "detail": d} for r, d in found]})
    return rows, lengths


# ── the proposed general-word list ──────────────────────────────────────────

# tl: implements tl-wording/REQ-0008@729985d657a0
def propose_words(items: list[dict]) -> str:
    """The verbs of the obligations in signed items, most used first, each a
    line for a person to give one meaning and one part of speech, then sign."""
    verbs: collections.Counter = collections.Counter()
    for it in items:
        if not it.get("ratifications") or it.get("status") in LIVE_DEAD:
            continue
        for m in re.finditer(r"\b(?:shall|must)\s+(?:not\s+)?(?:also\s+|only\s+|never\s+)?([a-z]+)",
                             it.get("text") or "", re.I):
            verbs[m.group(1).lower()] += 1
    lines = ["# Proposed general-word list: the verbs of the signed obligations.",
             "# Each entry needs one meaning and one part of speech. A person signs",
             "# the list before it counts. Generated from signed items only.", ""]
    lines += [f"{v:<16}# v, used {n} times; meaning: " for v, n in verbs.most_common()]
    return "\n".join(lines) + "\n"


# ── command line ────────────────────────────────────────────────────────────

def vocabulary(a) -> Vocabulary:
    v = Vocabulary()
    for f in (a.words or []) + (a.tech or []):
        v.add_list(Path(f))
    for g in a.glossary or []:
        v.add_glossary(dump(None, g) if Path(g).is_file() else dump(g, None))
    return v


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def lists(p):
        p.add_argument("--words", action="append", help="general-word list (repeatable)")
        p.add_argument("--tech", action="append", help="technical words (repeatable)")
        p.add_argument("--glossary", action="append", help="glossary graph dir or tl dump file")
        p.add_argument("--json", help="write the figures and findings here")

    g = sub.add_parser("graph")
    g.add_argument("dir", nargs="?")
    g.add_argument("--dump")
    g.add_argument("--procedural-types", default=",".join(PROCEDURAL_TYPES))
    lists(g)
    pg = sub.add_parser("page")
    pg.add_argument("file")
    pg.add_argument("--text", choices=("ste", "original", "all"), default="all")
    pg.add_argument("--profile", choices=tuple(LIMITS), default="descriptive")
    pg.add_argument("--skip-quoted", action="store_true")
    lists(pg)
    t = sub.add_parser("text")
    t.add_argument("file")
    t.add_argument("--profile", choices=tuple(LIMITS), default="descriptive")
    lists(t)
    w = sub.add_parser("words")
    w.add_argument("dir", nargs="?")
    w.add_argument("--dump")
    a = ap.parse_args(argv)

    if a.cmd in ("graph", "words") and not (a.dir or a.dump):
        ap.error(f"{a.cmd}: give a graph directory or --dump")
    if a.cmd == "words":
        print(propose_words(dump(a.dir, a.dump)), end="")
        return 0
    vocab = vocabulary(a)
    if a.cmd == "graph":
        procedural = set(filter(None, a.procedural_types.split(",")))
        blocks = [(f"{uid} {field}" if field != "text" else uid, prof, text)
                  for uid, field, prof, text in graph_blocks(dump(a.dir, a.dump), procedural)]
        rows, lengths = run_checks(blocks, vocab)
        return report(rows, lengths, a.dir or a.dump, a.json)
    if a.cmd == "page":
        blocks = [(label, a.profile, text) for label, text in page_blocks(Path(a.file), a.text)]
        rows, lengths = run_checks(blocks, vocab, a.skip_quoted)
        return report(rows, lengths, a.file, a.json)
    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    rows, lengths = run_checks([("text", a.profile, text)], vocab)
    return report(rows, lengths, a.file, a.json)


if __name__ == "__main__":
    sys.exit(main())

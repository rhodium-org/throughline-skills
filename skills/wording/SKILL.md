---
name: wording
description: Control the wording of what a throughline project writes, so that a person or an agent reads it correctly the first time. Use when asked to "check the wording", "write this in controlled English", "make a Simplified Technical English version", "tame the wording of the graph", "give this page a plain rendering beside the original", or before handing new or amended items to a person to sign. A standard-library script reports long sentences, passive voice, perfect tenses, phrasal verbs, semicolons, several obligations in one sentence and asides, and, against word lists the user names, every word that is not a glossary term, a listed general word or a declared technical word. The agent judges meaning; a named person signs. The skill ships no outside standard's text or word list, and claims no compliance with one.
user-invocable: true
---

# Control the wording

A requirement that two readers take two ways is two requirements. A page an
agent misreads is a wrong instruction. This skill sets rules for the wording of
graph items and of the pages generated from them, checks text against those
rules, and drafts rewrites for a person to sign. The rules are this project's
own. Where one follows an outside standard, such as ASD-STE100 Simplified
Technical English, it cites that standard's rule by number and copies none of
its text.

The script does the mechanics. You do the judgement. A named person signs.

## First: tools and the script

```sh
S="${CLAUDE_PLUGIN_ROOT}/scripts/wording.py"
python3 "$S" --help
```

Needs Python 3.10 or later and nothing else. `tl` is needed only to read a
graph by its directory; `--dump` takes a `tl dump` file instead. If the plugin
root variable is unset, the script sits at `scripts/wording.py` beside this
file's plugin.

```sh
python3 "$S" graph idd/service [lists] [--json before.json]   # every live item, by UID
python3 "$S" page site/page.html [lists] [--text ste] [--skip-quoted]   # by block
python3 "$S" text draft.txt --profile procedural [lists]
python3 "$S" words idd/service > general-words.proposed.txt   # see "Word lists"
```

`[lists]` is any of `--words FILE`, `--tech FILE` and `--glossary DIR|DUMP`,
each repeatable. Exit codes are tl's: 0 no findings, 1 findings, 2 usage.

## The rules
<!-- tl: implements tl-wording/REQ-0001@a54db18ea6c8, tl-wording/REQ-0004@9bed7b5077cf, tl-wording/REQ-0005@f71440bb0bc1, tl-wording/REQ-0006@c3a765d473ec -->

Each rule below is written in this project's words. The last column is its
`source_ref`: the ASD-STE100 Issue 9 rule it is informed by, by number only.
This is not a restatement of that specification, and it is not complete
against it; a reader who wants ASD's rules reads ASD's specification.

| Rule | The script reports | `source_ref` |
|---|---|---|
| A sentence of procedural text (requirement text, instructions) has at most 20 words | `long-sentence` | ASD-STE100 5.1 |
| A sentence of descriptive text (rationales, accounts, pages) has at most 25 words | `long-sentence` | ASD-STE100 6.3 |
| Say who does the action: active voice | `passive` | ASD-STE100 3.6 |
| Use simple tenses, no perfect tenses | `perfect-tense` | ASD-STE100 3.2 |
| Use a verb on its own, not a verb with a particle that changes its meaning | `phrasal-verb` | ASD-STE100 9.3 |
| End one statement before you start the next: no semicolons | `semicolon` | ASD-STE100 8.1 |
| One obligation (shall, must) in each sentence | `several-obligations` | ASD-STE100 5.2 |
| No asides in brackets: make them a sentence, or remove them | `aside` | this project's rule |
| Use only words from the three layers below | `unlisted`, `avoid` | ASD-STE100 1.1 to 1.6, 1.11 |
| Each word has one meaning in the whole text | (you judge) | ASD-STE100 1.3 |

Graph items: requirement types are procedural by default
(`--procedural-types` changes the list), every other item's text and every
rationale descriptive. Pages and plain text are descriptive unless you say
`--profile procedural`.

The checker matches patterns. It does not parse grammar, so it reports some
sentences that are correct ("the record is not damaged" reads as a passive,
"no data goes out of the browser" as a phrasal verb). Read each finding;
rewrite where it is right, and leave it where it is not.

## Word lists: three layers, all yours
<!-- tl: implements tl-wording/REQ-0002@50315e1a605a, tl-wording/REQ-0003@c4bbde69a154, tl-wording/REQ-0007@45bb86a18f62, tl-wording/REQ-0008@729985d657a0 -->

The vocabulary check runs only when you name a list. With none, the script
checks structure only. This skill ships no word list.

1. **Technical names: the project's glossary.** `--glossary` takes a glossary
   graph (see `/tl:glossary`). Each term's preferred name and aliases are
   accepted. Each deprecated name is reported as `avoid`, with the preferred
   name to use.
2. **General words.** `--words FILE`: one word a line, `#` starts a comment.
   Give each entry one meaning and one part of speech in its comment. Start
   the list from the project's own signed text:

   ```sh
   python3 "$S" words idd/service > general-words.proposed.txt
   ```

   That proposes the verbs of the signed obligations, most used first. Fill in
   each meaning, cut what the project does not need, and give the list to a
   person to sign before it counts. A line `word -> replacement` marks a word
   to avoid.
3. **Technical words.** `--tech FILE`, the same format: words of the subject
   that are not glossary terms, each with its category in its comment.

**Bring your own copy.** A user who holds a licensed copy of an outside
standard, such as ASD-STE100, may build a private list from it on their own
machine and pass it with `--words`. Keep that list out of every repository,
and never paste it into an item, a page or a commit. Nothing this skill
writes shall show which words an outside standard approves.

## Use 1: new and amended items
<!-- tl: implements tl-wording/REQ-0011@bf712afc1abd, tl-wording/REQ-0015@4b25755ce7be -->

Apply the rules to items you are writing now: new items, and items a person
has asked you to amend. Do not sweep a graph and reword its signed items.
Every rewording needs a new signature, and that cost falls on the person who
signs.

1. Draft the item with `tl new … --origin ai` or `tl amend <UID> --text …`.
2. Run `python3 "$S" graph <graph> [lists]` and read the findings for the
   UIDs you touched.
3. Rewrite with `tl amend` until the findings are gone or each that remains
   is a pattern match you can explain.
4. Judge meaning (below), then hand off. The items stay `origin: ai` and
   `proposed` until a named person signs them. Never ratify, and never sign
   for anyone.

## Use 2: pages
<!-- tl: implements tl-wording/REQ-0012@533f8577616c, tl-wording/REQ-0013@752096e7e22c, tl-wording/REQ-0014@95b271174ddf -->

For a page generated from a graph, do one of two things:

- **Write the page to the rules** from the start, or
- **Draft a rendering beside the original.** Keep the original. Put each
  prose block in twice, `data-text="original"` and `data-text="ste"`, and
  share figures, code and terminal blocks between them. A control switches
  the whole text; a CSS rule hides one set, so the page works with no script.
  iddn.uk's worked examples are the reference implementation (REQ-0069 and
  REQ-0070 there): the rendering is the default, and the reader's choice is
  kept under one name for every page.

Quotations stay as they were written: a person's words, a source, a
document. Mark them as quotations. `--skip-quoted` leaves text in quotation
marks out of the check, and `<q>`, `<blockquote>`, `<code>` and `<pre>` are
always left out.

Every text this skill helps write carries a note. It says that an AI drafted
it, names the rules it follows, and names the person who signed it, or says
"not signed" until someone does. Where the rules follow an outside standard,
the note also says that the standard's owner does not approve or endorse the
text or the tools. For ASD-STE100:

> This version uses the writing rules and the dictionary of ASD-STE100
> Simplified Technical English, Issue 9, with British spelling. An AI (Claude)
> wrote it from the original page. A checker examined its words, its
> sentences, and its verbs. **Signature: not signed.** ASD-STE100 is a
> registered trade mark of ASD. ASD does not approve or endorse this text or
> the tools that made it.

Never call a text compliant with, certified to or approved under an outside
standard. The checker measures this project's rules, and a person signs the
result.

## Judge what the script cannot
<!-- tl: implements tl-wording/REQ-0010@ee3704adbc93 -->

Read every sentence you wrote or rewrote, findings or not, for two things:

- **One meaning for each word.** A word used as a noun in one sentence and a
  verb in the next, or for two things on one page, fails here even when it is
  on a list. Pick one meaning; use another word for the other.
- **The rewrite still says what the original said.** Short sentences invite
  you to drop a condition, to make a guess precise, or to add a fact the
  original did not state. Compare each rewritten block with its original. A
  date, a time of day, a cause or a count that the original left open stays
  open.

When you are not sure the meaning survived, say so in the hand-off and name
the place, so the person who signs reads it first.

## Keep the figures
<!-- tl: implements tl-wording/REQ-0016@89c1b7551dbe -->

When you rewrite a text, run the checker on the original and on the rewrite
with the same lists, and keep both results with the rewrite:

```sh
python3 "$S" page page.html --text original [lists] --json figures-before.json
python3 "$S" page page.html --text ste      [lists] --json figures-after.json
```

Report sentences, sentences with findings, the longest sentence, and the
findings by rule, before and after, in the hand-off and in the pull request.
These figures are the benchmark: they show what the method changed, not what
anyone claims for it.

## What this skill does not do

It does not publish a rule set that follows ASD-STE100 rule by rule until
ASD's written authority is in hand. It does not certify or score a text
against an outside standard. It does not reword signed items in bulk, sign
anything, or change `tl`. It does not parse grammar. It covers English only
and does not translate.

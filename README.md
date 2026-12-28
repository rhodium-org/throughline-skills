# throughline-skills

Claude Code skills for working in [throughline](https://github.com/rhodium-org/throughline)
IDD requirements repositories.

Install once, and it applies in **your own repositories**. Your graph is
committed there, as it must be — throughline is git-native and the items are the
product. It is the *skill* that stays out: no copy of it is vendored into your
repo, and nothing is installed on your laptop.

## What's in it

| Skill | What it's for |
|---|---|
| `/tl:shape` | **Initialising a graph** for a new piece of work by a structured discovery conversation — sources, then domain, then what the work needs from its graph, and only then the registers — instead of the fixed register guess `tl init` makes. The reasoning lands in `idd/<name>-shape/` beside the graph for the work itself in `idd/<name>/`, named during discovery; a repository can hold several, each shaped beside its graph. Everything it writes is AI-origin and `proposed`; a human ratifies. |
| `/tl:multigraph` | Repositories holding **more than one** throughline graph: find them all, wire in-repo siblings by unpinned `path` and external standards by pinned `url`, gate every graph in one loop, ratify each item in the graph that owns it, and resolve a merge's UID collisions in every graph, repointing siblings' links to a renumbered item. How composition itself works is left to `tl context`, which carries it for the installed release. |
| `/tl:challenge` | A **challenge pass** before hand-off: the twelve questions `tl check` cannot ask (link strength, prose mentions without an edge, siblings naming one thing two ways, verification per branch, untestable predicates, a rationale narrower than its family, no failure case, an item pointing at its own replacement, universal force with one mechanism, and for a composed specification: unstamped links, spec items nothing implements, a stamped target that moved), with a script for the deterministic ones. Also re-checks an **implementation graph against a specification it composes** once that specification moved: stamped links, `suspect-link` triage, and spec items nothing implements. |
| `/tl:reconcile` | **Code against its graph**: a citation notation agents write in code as they build (`# tl: implements REQ-0042`, in any language's comments, optionally stamped with the item's fingerprint), and a reconciliation that reads it: citations that resolve to nothing, accepted items no code builds, statuses the code contradicts, tests the graph does not record, stamps written against an earlier wording, callers not reviewed since an item they rely on changed (`# tl: assumes REQ-0042`), and a citation table for generated documents. It reports and asks which side moves; it never makes the code and the graph agree on its own. |
| `/tl:glossary` | A **glossary of a graph** for a person who did not build it: the concepts that recur, each with a one-line definition, why it exists, what decides how it behaves (the answer to *how does it know?*), an example, other names and what not to confuse it with. The glossary is a graph of its own following [throughline-glossary-standard](https://github.com/rhodium-org/throughline-glossary-standard), every entry stamped to the items it came from and signed by a person, rendered to `docs/glossary.md` the same way every time. A later run says which entries a change to the graph touched before changing anything, and reports a definition that would change while its sources did not as a sign the source is ambiguous. |
| `/tl:inspect` | **One item and its surroundings** as a page: what it rests on above it, what rests on it below, joined across every graph in the repository that `path` sources connect, where `tl trace` and `tl blast` each print a list inside one graph. Every box opens a dialog with the item's whole wording, its links with the state of their stamps, and who signed it; a tick box on each keeps count of what has been read. A tick signs nothing: the page prints the `tl ratify` line for a person to run. The page is published beside the chat where the session can publish one, or opened in the browser (`--open`), so there is no wait while it is drawn. |
| `/tl:wording` | **The wording of items and pages**, so a person or an agent reads them correctly the first time. A standard-library script reports long sentences (20 words for procedural text, 25 for descriptive), passive voice, perfect tenses, phrasal verbs, semicolons, several obligations in one sentence and asides, by UID for a graph and by block for a page; with word lists you name — your glossary, your own general words, your technical words — it reports every word on none of them. The agent judges meaning and drafts rewrites, or a plain rendering beside a page's original; a named person signs. Rules are the project's own words, citing ASD-STE100 rule numbers where they follow it; the skill ships no outside standard's text or word list and claims no compliance with one. |
| `/tl:assess` | An **objective assessment** of a piece of work when it reaches done: items and acceptance, sources and citations, commits and editions, items amended after ratification, generated documents, tests, session time, tokens and tool calls from the transcripts, then a narrative beside the numbers and a copy in a collection of cases. |

Each skill activates on its own when Claude notices the situation it covers, or
you can invoke one directly as `/tl:shape`, `/tl:multigraph`, `/tl:challenge`, `/tl:reconcile`, `/tl:inspect`, `/tl:assess`, `/tl:glossary` or `/tl:wording`.

## Install

Two routes — both work in the terminal and at [claude.ai/code](https://claude.ai/code).

**From GitHub:**

```
/plugin marketplace add rhodium-org/throughline-skills
/plugin install tl@throughline-skills
```

**From the hosted catalogue** (same thing, no GitHub account needed to browse):

```
/plugin marketplace add https://skills.iddn.uk/marketplace.json
/plugin install tl@throughline-skills
```

Pick one of the two, not both: they register the same marketplace name, and
adding the second is refused with *"its network source differs from the one
declared for it in settings"*. To switch, remove the first, then add the other:

```
/plugin marketplace remove throughline-skills
```

In the browser you can also do it without typing commands: **Manage plugins →
Marketplaces → Add marketplace**, paste either source above, then install.

## Working on a locked-down laptop

This is designed for it. Everything runs in the Claude sandbox, not on your
machine:

- Each skill installs the CLI it needs itself
  (`pip install 'throughline>=3.11.0'`; from 3.11.0 `tl` composes a graph's
  sources itself). Nothing is installed on your laptop.
- Requires Python ≥ 3.11 in the session, which cloud sessions have, and
  throughline ≥ 3.11.0; the scripts refuse an older `tl`.
- Graphs wired to each other by `path` need no network at all. Graphs that adopt
  an external standard by `url` need the sandbox to reach that host — use
  `https://` URLs, never an SSH host alias, which will not resolve there.

## Updating

Bump-driven, not automatic. To pick up a new version:

```
/plugin marketplace update throughline-skills
```

## Licence

Apache-2.0. © Dr Henry J Grech-Cini.

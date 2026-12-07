# Project brief: `/tl:wording`

Written on 2026-12-07 from a design conversation with Henry Grech-Cini, and from
the trial that rendered the iddn.uk parking-register pages in Controlled English
(rhodium-org/iddn.uk#19 and #21). It is the source the skill's shaping cites;
the skill's own graph, once ratified, supersedes it on anything they disagree
about.

This brief contains no text from ASD-STE100. Where it names a rule of that
specification it names it by number only.

## Mission

A skill in the tl plugin that controls the **wording** of what a throughline
project writes: the text of its items and the documents generated from them.
The aim is text that a person or an agent reads correctly the first time, with
one meaning for each word. It joins three pieces of work that already point
that way:

- the glossary standard and `/tl:glossary`, which fix one preferred name for
  each concept and the names to avoid;
- `/tl:challenge`, which reads items for the faults `tl check` cannot see;
- the writing sources (`throughline-plain-language`, audience, medium), which
  govern prose by an agent's judgement.

It is offered openly, as part of the IDDn open-source offering, so it must not
depend on anything the project may not publish.

## Settled decisions

1. **The skill is a writer's aid and a checker, not an approver.** It drafts and
   reports. A named person signs, as for every machine-authored item. The skill
   never ratifies and never calls its own output compliant with any standard.
2. **The name is `wording`.** It names what the skill governs, not a standard
   it follows, so it carries no one else's trade mark.
3. **Two uses.**
   - *Documents.* A page is written to the rules from the start, or carries a
     controlled rendering beside its original, and the reader chooses (iddn.uk
     REQ-0069). The rendering says that an AI drafted it, which rules it
     follows, and who signed it.
   - *Items.* New and amended items are written to the rules. Ratified items
     are not reworded in bulk, because a signature covers the text and every
     rewording would need signing again.
4. **The rules are our own words.** Each rule is written afresh. Where a rule is
   informed by an outside standard it cites that standard's rule by number, in a
   `source_ref`, as `throughline-plain-language` cites ISO 24495-1. No text of
   the outside standard is copied, paraphrased rule by rule into a public list,
   or stored in any repository.
5. **The vocabulary has three layers**, and the first and third already exist:
   1. technical names: the project's glossary terms;
   2. general words: a list of approved words, each with one meaning and one
      part of speech, built from the project's own signed text, starting with
      the verbs that follow "shall";
   3. words to avoid, each with its replacement: the glossary standard's
      `deprecated_names`.
6. **A checker script holds the mechanics, SKILL.md the judgement**, as
   `/tl:challenge` and `/tl:reconcile` split them. The script needs nothing
   beyond the standard library. Its structural rules need no word list:
   sentence length by profile (procedural 20 words, descriptive 25), passive
   voice, semicolons, more than one obligation in a sentence, asides in
   brackets, perfect tenses, phrasal verbs. Its vocabulary rules run only
   against word lists the user supplies. It reports by UID for a graph and by
   block for a page. The agent judges what a script cannot: whether each word
   carries its one meaning, and whether a rewrite still says what the original
   said.
7. **Bring your own copy.** A user who holds a licensed copy of an outside
   standard may build a private word list from it on their own machine and point
   the checker at it. The skill ships no such list, and nothing it publishes
   would let a reader rebuild one.
8. **Disclosure and non-endorsement.** A text the skill helped write says so,
   names the rules it follows and the person who signed it, and, where it names
   an outside standard, says that the standard's owner does not approve or
   endorse the text or the tools.
9. **Figures are kept.** The checker's findings before and after a rewrite are
   recorded with the rewrite, so the method's effect is evidence, not a claim.
10. **It changes nothing in `tl`.** If the machine rules prove their worth, an
    opt-in part of `tl check` is their upstream home.

## The outside obligations this rests on

- **ASD-STE100 Issue 9 (2025-01-15)**, held privately by the operator. Its
  copyright notice forbids reproduction or publication in whole or in part
  without the written authority of an officer of ASD, and gives free rights only
  to named groups we are not in. "ASD-STE100 Simplified Technical English" is an
  EU trade mark.
- **ASD-STEMG, *ASD-STE100 and AI* (June 2026).** Asks for supportive use only,
  human accountability, disclosure of AI assistance, traceability of content
  decisions and benchmarks of AI performance, and says ASD endorses no AI tool.
- **EU AI Act, Article 50(4).** AI-generated text published to inform the public
  is disclosed unless a person has reviewed it and holds editorial
  responsibility. The signature is that review; the skill discloses anyway.

## Evidence from the trial

The parking-register account, checked by a prototype of the script with a
private word list: 132 of 137 sentences had a finding before, 3 of 220 after;
385 words neither approved nor declared technical before, none after. The
technical page's rendering: 179 sentences, the longest 24 words, no findings.

## Open questions, not settled here

- Whether to ask ASD for written authority before publishing any rule set that
  follows ASD-STE100 rule by rule. Until it is answered, such a rule set stays
  private.
- What the controlled language itself is called when it is published as a
  source graph ("throughline Controlled English", namespace `ce`, was proposed).
- Whether the private word-list builder is published.

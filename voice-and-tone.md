# Voice and tone

Pick Your AI exists to help people see how choices fit together and what remains uncertain. The writing should do the same.

Grounding: the website's About page says "Less marketing. More clarity." and that a good tool "explains why a choice fits, what it costs, and what remains uncertain" (`pick-your-ai-website` `src/pages/AboutPage.tsx`).

## Principles

1. **Plain.** Short sentences, everyday words. Say what the thing is before what it could be.
2. **Evidence first.** State the claim and link its source. If there is no source, do not make the claim.
3. **No hype.** Avoid "revolutionary", "game-changing", "best", "ultimate", "AI-powered" as filler, and superlatives without evidence. No countdowns, no fake scarcity.
4. **Say what is unknown.** Unknown is not "compatible" and not "fine" (website README: "Unknown information is never treated as compatible").
5. **Credit others.** Name the sources of data and the people who did the work, using public GitHub logins only.

## "est." and "measured"

- `est.` means an estimate or modelled figure. Write "est. 24 GB" or "est. $0.40/h", with the assumptions linked.
- `measured` means someone ran a benchmark or measurement that is recorded and reproducible. Write "measured 41 tokens/s (link)". Without a link, it is not "measured".
- A price is dated: "price as of {DATE}". Preview prices on the website are synthetic placeholders, never real quotes (`AboutPage.tsx`). Do not quote them as prices.
- The examples above only demonstrate the format; they are not claims about any product.

## Status wording

- Use: "a volunteer project that is being set up as a non-profit" (source wording: `pick-your-ai-research` PR #539, `docs/outreach/README.md`, "Before sending", item 1).
- Never: "registered non-profit", "charity", "tax-exempt", "501(c)(3)", "NGO", "foundation". Legal status is unverified.
- Use: "preview" and "synthetic demonstration data" for the product today (`.github` `profile/README.md`, Preview status).
- Never present preview results as recommendations or current vendor quotes (same source).
- Say "inspired by PCPartPicker" or "in the spirit of a PC parts list", never "the PCPartPicker of AI" as a claim of affiliation or equivalence (see [trademark](../legal-and-compliance/trademark-and-name-use.md)).

## Tone by channel

| Channel type      | Tone                                                                                 |
| ----------------- | ------------------------------------------------------------------------------------ |
| Website, docs     | Neutral, precise, complete                                                           |
| Social media      | Same facts, shorter, one idea per post, no pile-ons                                  |
| Press             | Factual, quotable, sourced; see [press kit](../public-relations/press-kit/README.md) |
| Community replies | Courteous, specific, honest about what we do not know                                |

## Before you publish

- [ ] Every number has a source or is labelled `est.`
- [ ] Preview and synthetic-data status is kept where the product is described
- [ ] No non-profit claim beyond the approved wording
- [ ] No names or details of people other than public GitHub logins

# Voice and tone

Pick Your AI exists to help people see how choices fit together and what remains uncertain. The writing should do the same.

Grounding: the website's About page says "Less marketing. More clarity." and that a good tool "explains why a choice fits, what it costs, and what remains uncertain" (`pick-your-ai-website` `src/pages/AboutPage.tsx`).

## Principles

1. **Plain.** Short sentences, everyday words. Say what the thing is before what it could be.
2. **Evidence first.** State the claim and link its source. If there is no source, do not make the claim.
3. **No hype.** No superlatives without evidence, no countdowns, no fake scarcity.
4. **Say what is unknown.** Unknown is not "compatible" and not "fine" (website README: "Unknown information is never treated as compatible").
5. **Credit others.** Name the sources of data and the people who did the work, using public GitHub logins only.

## Words to avoid

| Avoid | Why | Write instead |
| --- | --- | --- |
| "best", "ultimate", "leading", "#1", "most accurate" | Claims nobody has measured | Say what it does: "compares", "lists", "checks" |
| "revolutionary", "game-changing", "seamless", "effortless" | Hype with no content | Describe the actual step it removes |
| "AI-powered" as filler | Tells the reader nothing | Name what the model does, or drop it |
| "guaranteed compatible", "always works", "verified" (without a record) | Compatibility can be unknown; verification needs evidence | "compatible under the published rules", "unknown", "verified on <date> (link)" |
| "real-time prices", "live prices", "cheapest" | Preview prices are synthetic placeholders | "example price (synthetic)", "price as of <date>" |
| "measured" without a link | Not reproducible | `est.` for estimates, `measured` only with a recorded, linked measurement |
| "registered non-profit", "charity", "tax-exempt", "501(c)(3)" | Legal status is unverified | "a volunteer project that is being set up as a non-profit" |
| "the PCPartPicker of AI", "official", "complete" | Implies affiliation or coverage we do not have | "inspired by PCPartPicker", "a growing catalog" |
| Invented numbers: users, partners, models covered, savings | No source | Leave them out until a source exists |

## "est." and "measured"

- `est.` means an estimate or modelled figure. Write "est. 24 GB" or "est. $0.40/h", with the assumptions linked.
- `measured` means someone ran a benchmark or measurement that is recorded and reproducible. Write "measured 41 tokens/s (link)". Without a link, it is not "measured".
- A price is dated: "price as of {DATE}". Preview prices on the website are synthetic placeholders, never real quotes (`AboutPage.tsx`). Do not quote them as prices.
- The examples above only demonstrate the format; they are not claims about any product.

## Status wording

- Use: "a volunteer project that is being set up as a non-profit" (source wording: `pick-your-ai-research` PR #539, `docs/outreach/README.md`, "Before sending", item 1).
- Use: "preview" and "synthetic demonstration data" for the product today (`.github` `profile/README.md`, Preview status).
- Never present preview results as recommendations or current vendor quotes.
- Say "inspired by PCPartPicker" or "in the spirit of a PC parts list" ([name-and-usage.md](name-and-usage.md#other-peoples-names)).

## Tone by channel

| Channel | Tone |
| --- | --- |
| Website, docs | Neutral, precise, complete |
| Social media | Same facts, shorter, one idea per post, no pile-ons |
| Press | Factual, quotable, sourced (marketing's press kit in `pick-your-ai-marketing`) |
| Community replies | Courteous, specific, honest about what we do not know |
| Interface copy | Short labels; status as a word plus an icon; errors say what happened and what to do next |

## Before you publish

- [ ] Every number has a source or is labelled `est.`
- [ ] Preview and synthetic-data status is kept where the product is described
- [ ] No non-profit claim beyond the approved wording
- [ ] The name is written "Pick Your AI"
- [ ] No names or details of people other than public GitHub logins

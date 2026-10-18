# Content rules

These rules decide what enters the document. They exist because free YouTube talks usually
mix genuine teaching with commercial promotion, and the document must keep only the
teaching.

## Include

- The technical subject of the video: concepts, architecture, how a tool works, live demos,
  code, commands, comparisons, best practices, performance/security considerations,
  decision criteria, results shown on screen.
- Technical Q&A answers when they teach something relevant to the subject.
- Practical methodology (how to structure work, how to verify results) when it is part of
  what is being taught.
- Free resources referenced for learning: official docs, GitHub repos, free tools,
  standards, RSS/newsletter of technical nature (plain mention, no marketing framing).
- **Technical content outside the video's main topic** — but only inside an EXTRA box
  (see below): e.g. the presenter shares an unrelated but valuable technical tip, news
  about the ecosystem, or a tangent about a different tool that practitioners would want.

## Exclude

Everything commercial or non-technical:

- Pitches for the presenter's (or anyone's) **paid courses, master's degrees, bootcamps,
  cohorts, mentorships, communities with a fee** — including "enrollment closes on X",
  prices, discounts, coupon codes, scholarships, payment plans, bonuses.
- Product **upsells and pricing** of tools, plans, tiers, affiliate offers.
- **Sponsor reads** and ad segments (mid-roll "this video is sponsored by…").
- **Channel self-promotion**: subscribe, like, hit the bell, "join my newsletter to get X",
  merch, social plugs, "follow me on…".
- Motivational/business anecdotes with no technical content, personal news, event promos,
  hiring/job ads.
- The presenter's marketing URLs (course landing pages, discount links). Keep only
  technical URLs (docs, repos, standards).

## Mixed segments

A segment often sandwiches technical substance between two sales sentences. Rule: **keep
the technical substance, drop the commercial framing** — no prices, no deadlines, no
"sign up", no product landing URLs. If the technical bit only makes sense as an ad ("our
course teaches X"), it is an ad: exclude it.

Before building, grep the parts for obvious promo leftovers and remove them:

```bash
grep -niE "matrícula|inscripción|cupón|descuento|precio|enroll|coupon|discount|sale price|sign up|subscribe|masterclass" p*.html
```

(Review hits case by case — a legitimate technical hit can remain.)

## EXTRA boxes

Use `[[EXTRA:title§body]]` (see `markup.md`) — renders as a pale violet box with a 💡
icon and an "EXTRA" chip.

**Do use** for genuinely useful technical information that falls **outside the video's
main topic**: a tangent tip, ecosystem news, a related best practice the presenter
mentions in passing.

**Rules:**

- Technical and self-contained: understandable without the rest of the section.
- Sparse: about one per section at most, fewer is better. Extras must never dilute the
  main content.
- Still non-commercial: if the "extra" is really a pitch, it is excluded, not marked.
- Label it honestly with a short title (e.g. "Extra · Alternativa con Python").

```text
[[EXTRA:Alternativa con Python§Si el proyecto usa Python, la misma idea se aplica con la librería oficial de ejemplo, sin instalar nada más.]]
```

## Fidelity and uncertainty

- Never invent commands, versions, numbers or URLs that were not in the video or in
  verifiable metadata.
- Auto-captions mangle names (e.g. `Cloud Code` for `Claude Code`). Correct when certain;
  when in doubt, keep the term and flag it: `[DUDOSO]` in Spanish output,
  `[UNVERIFIED]` in other languages.
- Timestamps in headings/`ts` spans must come from the transcript.
- Screenshots: caption only what is visible in that frame.
- Translate faithfully; keep commands, code, file names, flags and proper tool names in the
  original language. Technical terms may keep the English form when it is the common usage.
- Attribution on the cover (source URL, title, channel, date) is mandatory.

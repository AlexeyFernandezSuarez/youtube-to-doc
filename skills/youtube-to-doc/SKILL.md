---
name: youtube-to-doc
description: Generate a polished PDF (default) or DOCX study document from one or more YouTube videos or a playlist. Output is in Spanish by default regardless of the video language, always saved to the system Downloads folder, with real page numbers in the table of contents, screenshots, every command explained, commercial promotions removed and off-topic technical tips marked as EXTRA. Use when the user asks for a PDF/notes/doc/notes-from-video from YouTube (e.g. "pdf de este video", "documenta esta playlist", "youtube to pdf").
license: MIT
compatibility: OpenCode V2, Claude Code, and other Agent Skills (SKILL.md) compatible harnesses
---

# YouTube to Doc

Turn YouTube videos / playlists into a single well-structured document: cover page,
auto-generated table of contents with **real page numbers**, numbered sections,
screenshots, command boxes (what each command does + example), tables, and appendix
summaries when useful.

This skill ships `scripts/build.py`, a ready-made builder. **Never hand-write the HTML
skeleton, CSS, cover page or table of contents** — write only the content parts and run
the builder.

## Arguments

Invocation: `youtube-to-doc <source...> [--lang=<code>] [--format=<pdf|docx>] [--help]`

| Argument | Required | Meaning |
| --- | --- | --- |
| `<source>...` | yes | One or more YouTube URLs (video or playlist), or 11-character video IDs. Also any URL supported by `yt-dlp`. Separate with spaces or commas. |
| `--lang=<code>` | no | Output document language (BCP-47-ish, e.g. `en`, `pt`, `fr`). **Default `es` (Spanish)**, even when the video is in another language. |
| `--format=<pdf\|docx>` | no | Output format. **Default `pdf`.** `docx` requires pandoc. |
| `--help`, `-h` | — | Print the full help (`references/help.md`) and stop. Do not run the pipeline. |

Parsing rules:

1. If the arguments are empty or contain `--help`/`-h` → print `references/help.md` and stop.
   With empty arguments, additionally ask which video/playlist to use.
2. Accept both `--lang=en` and `--lang en` forms; unknown flags → warn and show help.
3. Non-flag arguments are sources: full URLs (video or playlist), `youtu.be` short links,
   `list=` playlist parameters, or bare video IDs — tokens that are **exactly 11
   characters** from `[A-Za-z0-9_-]`. Warn about and ignore anything else; if no valid
   source remains → show help and stop.
4. If the user gave a plain video ID, expand it to `https://www.youtube.com/watch?v=<id>`.

## Non-negotiables

- **Output language**: Spanish by default; translate narration and explanations, but keep
  commands, code, file names and proper tool names in their original form.
- **Output location**: always the operating system's default Downloads folder. The builder
  resolves it (Windows known folder, macOS/Linux `~/Downloads`); never ask the user where
  to save. Do not change the destination.
- **Commercial content is excluded**: no paid-course pitches, masterclass/sales segments,
  pricing, enrollment deadlines, sponsors, affiliate links, discount codes, channel
  self-promotion or subscribe CTAs. Only the technical subject of the video belongs in the
  document. Full policy: `references/content-rules.md` (read it before writing content).
- **Off-topic technical content is included, marked**: valuable technical remarks outside
  the video's main topic go in an `[[EXTRA:title§body]]` pale tip box with a light-bulb
  icon. Sparse, self-contained, still never promotional.
- **Faithful and verifiable**: do not invent details. Flag uncertain proper nouns read from
  auto-captions with `[DUDOSO]` (or `[UNVERIFIED]` in non-Spanish output). Screenshots must
  match their captions — verify a sample visually before shipping.
- **Attribution**: the generated cover lists the source URL(s), title, channel and date.
- **Leave no garbage**: the scratch directory (video, audio, frames, transcripts, intermediate
  HTML — often several GB) is deleted with `scripts/build.py cleanup` once the document is in
  Downloads, together with old `ytd_*` leftovers from previous runs. Full policy:
  `references/workflow.md` → Phase 8.

## Files in this skill

| Path | Purpose | Load when |
| --- | --- | --- |
| `references/help.md` | Full `--help` text | User passes `--help` |
| `references/workflow.md` | Step-by-step pipeline with exact commands | Always — first file to read |
| `references/content-rules.md` | Include/exclude policy, EXTRA boxes | Before writing content |
| `references/markup.md` | Compact markup + allowed HTML for parts | Before writing content |
| `scripts/build.py` | Builder: parts + `manifest.json` → HTML → PDF/DOCX | Build phase |

Paths are relative to this skill's base directory (shown when the skill loads).

## Workflow (summary)

1. **Resolve sources** — playlist → enumerate entries; per video → metadata via `yt-dlp -J`.
2. **Transcripts** — download subtitles (`--skip-download --write-subs --write-auto-subs`),
   clean them with `scripts/build.py transcript <file.vtt>`.
3. **Analyze** — outline each video into numbered sections with timestamps; tag ad
   segments to skip, EXTRA candidates and screenshot timestamps. Long transcript? Analyze
   it in chunks (use subagents when available).
4. **Screenshots** — download the video (or only the needed ranges with
   `--download-sections`) and extract 1280×720 frames with ffmpeg; captions must be truthful.
5. **Write parts** — compact HTML fragments with the markup from `markup.md`, one file per
   ~60–80 KB of content; no cover, no TOC (generated for you).
6. **Manifest + build** — write `manifest.json` and run
   `python scripts/build.py build --manifest manifest.json [--format …] [--lang …]`.
7. **Verify** — builder output must show `unresolved []` and no unexpanded markers; then
   report the final path in Downloads.
8. **Cleanup** — delete the scratch directory with `python scripts/build.py cleanup <dir>` and
   sweep old leftovers with `cleanup --stale --days 1`. Never leave GBs of temp files behind.

Detailed commands for every step: `references/workflow.md`.

## Token discipline

- Prefer subtitles over re-watching; never download video frames you will not use.
- Keep working notes as a compact outline; do not re-read raw transcripts after analysis.
- Write parts directly in final form with the compact markup; avoid quoting large
  transcript blocks into the document.
- Let `scripts/build.py` report stats (pages, images, unresolved TOC entries) instead of
  reading the generated HTML/PDF back into context.
- Split large documents into several part files rather than rewriting one huge file.

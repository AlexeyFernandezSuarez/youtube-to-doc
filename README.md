# youtube-to-doc

> Turn YouTube videos and playlists into polished **PDF** (default) or **DOCX** study
> documents — as a reusable **OpenCode** command + skill, and compatible with **Claude Code**
> and any harness that understands the *Agent Skills* (`SKILL.md`) format.

[English](README.md) · [Español](README.es.md) · [License: MIT](LICENSE)

```text
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI https://www.youtube.com/watch?v=Hme1ezxmvUY https://www.youtube.com/watch?v=VtTTsowFovk
/youtube-to-doc https://www.youtube.com/playlist?list=PLPu5qT0kkOU0
/youtube-to-doc <url> --lang=en --format=docx
/youtube-to-doc --help
```

## What you get

- **One document from many sources**: several video URLs, video IDs, or a whole playlist —
  analyzed together and merged into a single coherent document. The videos do **not** need to
  belong to the same playlist (e.g. the three separate classes of one course).
- **Spanish by default**, even when the video is in another language. Optional
  `--lang=<code>` for any other output language.
- **PDF by default**, optional `--format=docx` (via [pandoc]).
- **Table of contents with real page numbers** (two-pass build: the document is rendered,
  pages are measured, then the TOC is filled with the actual numbers).
- **Cover page with attribution**: source URL(s), title, channel, date, duration.
- **Screenshots** from the videos (1280×720, sharpened) with truthful captions.
- **Every command, slash-command and shortcut** explained (“what it is for”) with an example,
  rendered in dedicated boxes (Courier New).
- **Commercial content removed**: pitches for paid courses/tools, pricing, deadlines,
  sponsors, coupons and CTAs never make it into the document — only the technical subject.
- **Off-topic technical tips included and marked**: useful technical remarks outside the
  video's main topic appear in a pale **💡 EXTRA** box.
- **Output always in the system Downloads folder** (Windows known folder / `~/Downloads`),
  resolved automatically — you are never asked where to save.
- **No temp garbage**: the scratch folder (video, audio, frames, transcripts, intermediate
  HTML — easily several GB) is deleted once the document is delivered, and leftovers from
  interrupted runs are swept too.
- **`--help`**: the command answers with full usage and examples, then stops.

## Requirements

| Tool | Needed for | Install |
| --- | --- | --- |
| [yt-dlp] | metadata, subtitles, video download | `pip install -U yt-dlp` · `brew install yt-dlp` |
| [ffmpeg] | screenshot extraction | `winget install Gyan.FFmpeg` · `brew install ffmpeg` · `sudo apt install ffmpeg` |
| Python 3.10+ | builder script | [python.org](https://www.python.org/downloads/) |
| `pypdf` | PDF page/TOC measurement | `pip install pypdf` |
| Chrome / Chromium / Edge | HTML → PDF printing | already installed on most systems (or set `YTD_CHROME`) |
| [pandoc] *(optional)* | **only** for `--format=docx` | `winget install JohnMacFarlane.Pandoc` · `brew install pandoc` |

## Installation

The repository contains a skill (`skills/youtube-to-doc/`) and a slash command
(`commands/opencode.md` for OpenCode, `commands/claude.md` for Claude Code). Install both.

```bash
git clone https://github.com/AlexeyFernandezSuarez/youtube-to-doc.git
```

### OpenCode (V2)

Specs: [Commands](https://opencode.ai/v2/docs/commands) · [Skills](https://opencode.ai/v2/docs/skills)

**1. Skill** — pick one:

```bash
# a) Global (all projects)
cp -r youtube-to-doc/skills/youtube-to-doc ~/.config/opencode/skills/

# b) Project only
cp -r youtube-to-doc/skills/youtube-to-doc .opencode/skills/

# c) Reference the clone from opencode.json — no copying:
```

```jsonc
// opencode.json(c)
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["C:/path/to/youtube-to-doc/skills"]
}
```

```jsonc
// …or load it as an HTTP catalog straight from GitHub (no clone needed):
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["https://raw.githubusercontent.com/AlexeyFernandezSuarez/youtube-to-doc/main/skills/"]
}
```

**2. Command** — copy the command file:

```bash
# Global
cp youtube-to-doc/commands/opencode.md ~/.config/opencode/commands/youtube-to-doc.md
# or project-level
cp youtube-to-doc/commands/opencode.md .opencode/commands/youtube-to-doc.md
```

Both locations are documented in the OpenCode commands spec; project files override global
ones, and OpenCode hot-reloads them (no restart).

### Claude Code

```bash
cp -r youtube-to-doc/skills/youtube-to-doc .claude/skills/     # or ~/.claude/skills/
cp youtube-to-doc/commands/claude.md .claude/commands/youtube-to-doc.md   # or ~/.claude/commands/
```

### Other harnesses (Cursor, Codex, agents CLI…)

Any harness that discovers `SKILL.md` files works: place `skills/youtube-to-doc/` where that
harness looks for skills — commonly `.agents/skills/`, `~/.agents/skills/` or the vendor's
equivalent — and invoke it with the same arguments shown below. OpenCode itself also scans
`.claude/skills` and `.agents/skills`, so those locations work there too.

## Usage

```text
/youtube-to-doc <source...> [--lang=<code>] [--format=<pdf|docx>] [--help]
```

| Argument | Required | Description |
| --- | --- | --- |
| `<source...>` | ✅ | One or more video/playlist URLs or 11-char video IDs, separated by spaces or commas. Any yt-dlp-supported URL works. |
| `--lang=<code>` | ❌ | Output language. **Default `es` (Spanish)** regardless of the video language. |
| `--format=<pdf\|docx>` | ❌ | Output format. **Default `pdf`.** `docx` requires pandoc. |
| `--help`, `-h` | — | Print full help and exit without running anything. |

Examples:

```text
# A single video
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI
# Three separate videos of one course (not in a playlist) — analyzed together
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI https://www.youtube.com/watch?v=Hme1ezxmvUY https://www.youtube.com/watch?v=VtTTsowFovk
# A whole playlist
/youtube-to-doc https://www.youtube.com/playlist?list=PLPu5qT0kkOU0
# Other output language or format (a bare 11-character video ID also works)
/youtube-to-doc JYEOL63z2uI --lang=en
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI --format=docx
/youtube-to-doc --help
```

The final reply is a 3–5 line summary: full path in Downloads, format, language, pages.

### Output

The document is always written to the operating system's default **Downloads** folder:

- Windows: the registered Downloads known folder (also OneDrive-redirected setups)
- macOS / Linux: `~/Downloads` (or `XDG_DOWNLOAD_DIR`)

File name comes from the manifest `output`/`title` field (e.g. `Curso_X_2026_Junio.pdf`).

## Content policy

Free YouTube talks mix teaching with selling. The pipeline keeps the teaching:

- **Excluded**: paid-course/masterclass pitches, prices, enrollment deadlines, discounts and
  coupon codes, sponsor reads, affiliate links, subscribe/like CTAs, non-technical anecdotes.
  A pre-build scan looks for promo leftovers before rendering.
- **Included**: everything technical about the video's subject — concepts, demos, commands,
  comparisons, decisions, results.
- **Included but marked**: valuable technical remarks *outside* the main topic go into
  pale **💡 EXTRA** boxes (`[[EXTRA:title§body]]`), sparse and self-contained — still never
  promotional.

Details: [`skills/youtube-to-doc/references/content-rules.md`](skills/youtube-to-doc/references/content-rules.md).

## How it works

The skill drives an 8-phase pipeline (`references/workflow.md`):

1. **Resolve sources** — playlist entries + per-video metadata via `yt-dlp`.
2. **Transcripts** — subtitles (`--write-subs --write-auto-subs`), cleaned to timestamped
   lines by `build.py transcript`.
3. **Analyze** — outline per video: sections, timestamps, ad segments to skip, EXTRA
   candidates, screenshot timestamps (long transcripts are chunked; subagents optional).
4. **Screenshots** — `ffmpeg` frames at 1280×720, verified visually, captioned truthfully.
5. **Write parts** — compact HTML fragments using a small markup
   (`{{IMG:}}`, `[[C:]]`, `[[S:]]`, `[[K:]]`, `[[EXTRA:]]`).
6. **Build** — `scripts/build.py` renders cover + TOC automatically and prints stats.
7. **Verify** — TOC 100 % resolved, no unexpanded markers, plausible page/image counts.
8. **Cleanup** — the scratch folder is deleted (`build.py cleanup`) and old `ytd_*` leftovers
   from previous runs are swept (`cleanup --stale --days 1`).

`scripts/build.py` is standalone (stdlib + pypdf):

```bash
python scripts/build.py build --manifest manifest.json [--format pdf|docx] [--lang es]
python scripts/build.py transcript captions.vtt          # .vtt/.srt → [MM:SS] text
python scripts/build.py verify document.pdf              # pages · images · size
python scripts/build.py cleanup <scratch-dir>            # delete this run's temp files
python scripts/build.py cleanup --stale --days 1         # sweep old leftovers
python scripts/build.py --help
```

`cleanup` only touches directories inside the OS temp folder and prints the space freed;
`--dry-run` lists without deleting, `--force` overrides the safety checks.

Environment overrides (advanced/testing): `YTD_CHROME` (browser path), `YTD_PANDOC`
(pandoc path), `YTD_OUT_DIR` (output dir — **defaults to Downloads; don't change it in
normal use**).

## Token efficiency

Designed to keep model usage low without losing rigor:

- The skill ships a **pre-built renderer** — the model never writes HTML boilerplate, CSS,
  the cover or the TOC, only compact content parts.
- **Subtitles first**: transcripts are fetched without downloading video; frames are only
  extracted for shots actually used (and `--download-sections` for isolated shots).
- Compact **outline notes** replace re-reading raw transcripts; long transcripts are
  analyzed in chunks (optionally by subagents).
- The builder returns **small stats** (pages, images, unresolved TOC) instead of the model
  reading generated HTML/PDF back into context.
- Skills load lazily: OpenCode only advertises the short description and injects the
  instructions when the skill is invoked.

## Repository layout

```text
youtube-to-doc/
├── README.md                     # this file (English)
├── README.es.md                  # Spanish
├── LICENSE                       # MIT
├── commands/
│   ├── opencode.md               # /youtube-to-doc for OpenCode V2
│   └── claude.md                 # /youtube-to-doc for Claude Code
├── skills/
│   ├── index.json                # HTTP catalog (OpenCode skills URL)
│   └── youtube-to-doc/
│       ├── SKILL.md              # skill entry point (English)
│       ├── references/
│       │   ├── help.md           # --help text
│       │   ├── workflow.md       # step-by-step pipeline
│       │   ├── content-rules.md  # include/exclude policy + EXTRA boxes
│       │   └── markup.md         # compact markup + allowed HTML
│       └── scripts/
│           └── build.py          # parts + manifest → HTML → PDF/DOCX
└── examples/                     # smoke-test document (all syntax exercised)
    ├── manifest.json
    ├── p1.html · p2.html
    ├── captions.vtt
    └── shots/sample.jpg
```

### Try it without YouTube

```bash
python skills/youtube-to-doc/scripts/build.py build --manifest examples/manifest.json
# → <Downloads>/YTD_Example.pdf
```

## Compatibility

| Harness | Command | Skill | Notes |
| --- | --- | --- | --- |
| OpenCode V2 | ✅ `commands/opencode.md` | ✅ path, config array or HTTP catalog | specs: [commands](https://opencode.ai/v2/docs/commands) · [skills](https://opencode.ai/v2/docs/skills) |
| Claude Code | ✅ `commands/claude.md` | ✅ `.claude/skills/` | also read by OpenCode |
| Other `SKILL.md` harnesses | ⚙️ depends on the harness | ✅ same folder | `.agents/skills/` convention |

## Legal & ethics

This tool is meant for **personal study notes** from publicly available videos. The
generated document credits the creator and links the source. Be a good citizen:

- Respect YouTube's Terms of Service and copyright law in your jurisdiction.
- Don't republish generated documents (or their screenshots) as your own product;
  don't use them for commercial training material without permission.
- yt-dlp downloads are subject to the same rules — prefer subtitles, take only the frames
  you need.

## License

[MIT](LICENSE) © 2026 the youtube-to-doc contributors.

[pandoc]: https://pandoc.org
[yt-dlp]: https://github.com/yt-dlp/yt-dlp
[ffmpeg]: https://ffmpeg.org

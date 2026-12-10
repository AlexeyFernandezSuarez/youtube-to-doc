# Workflow

Step-by-step pipeline. All shell examples are POSIX; on Windows use the same commands in
PowerShell (yt-dlp and ffmpeg ship as `.exe`; Python is `python`). Run everything from a
**scratch directory** under the OS temp folder (e.g. `mktemp -d` on macOS/Linux, `$TEMP\ytd_<id>`
on Windows) — never from the user's repo unless they asked for it.

That scratch directory holds transcripts, the downloaded video, frames and the generated HTML:
often **several GB**. It exists only for this run, so it is deleted in **Phase 8** once the
document is delivered. Delete it, don't leave it behind.

## Phase 0 — Dependencies

Check once, silently, and only report what is actually missing:

```bash
yt-dlp --version        # >= 2024.x
ffmpeg -version | head -1
python --version
python -c "import pypdf"       # needed for PDF
pandoc --version               # only for --format docx
```

Install hints (only if missing):

- `yt-dlp`: `pip install -U yt-dlp` or `brew install yt-dlp`
- `ffmpeg`: `winget install Gyan.FFmpeg` / `brew install ffmpeg` / `sudo apt install ffmpeg`
- `pypdf`: `pip install pypdf`
- `pandoc`: `winget install JohnMacFarlane.Pandoc` / `brew install pandoc` / `sudo apt install pandoc`
- Browser: Chrome, Chromium or Edge must exist (the builder auto-detects; override with `YTD_CHROME`).

If yt-dlp or ffmpeg is missing and you cannot install it → tell the user exactly what to
install and stop.

## Phase 1 — Resolve sources and fetch transcripts

**Playlist** (list entries without downloading anything):

```bash
yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(duration)S" "<PLAYLIST_URL>"
```

For a curated list, fetch full metadata of each entry (`-J` → JSON):

```bash
yt-dlp -J "<URL>" > meta_<id>.json     # title, channel, upload_date, duration, view_count
```

Select which videos to include (default: all; for very long playlists confirm with the
user). Keep a compact note per video: id, title, channel, date, duration, views, URL.

**Subtitles** — prefer manual captions, fall back to auto-captions. Request the source
language plus Spanish/English; the document language does not depend on them:

```bash
yt-dlp --skip-download --write-subs --write-auto-subs \
  --sub-langs "es.*,en.*,<srclang>.*" --sub-format vtt \
  -o "subs/%(id)s.%(ext)s" "<URL>"
```

Do not request `--sub-langs ".*"`: it also matches the `live_chat` track (a gigantic JSON
on long streams, often not in VTT) and every machine translation; the download can abort
with errors before writing anything. Ask for real language codes only (`es.*,en.*` is
usually enough; prefer the source-language track). Likewise, translated tracks (`tlang`)
can hit `HTTP 429` — the source-language file downloads first and is all the pipeline
needs.

**Transcript** — clean rolling/cumulative caption cues into one line per text advance:

```bash
python "<SKILL_DIR>/scripts/build.py" transcript subs/<id>.vtt --out transcript_<id>.txt
```

Format: `[MM:SS] text` (or `[H:MM:SS]`). If the transcript comes out with obvious
duplicated fragments, keep going: analyze in small chunks so duplicates do not distort the
outline. If a video truly has no captions in any language, say so and either (a) install
`openai-whisper` and transcribe the extracted audio (`yt-dlp -x --audio-format m4a` +
`whisper`), or (b) ask the user — never fake content.

## Phase 2 — Analyze and outline

Create `outline.md` in the scratch dir. For each video, produce:

1. **Structure**: candidate sections with start timestamps, each with 1–3 bullet notes of
   what is taught (concepts, demos, commands, comparisons, decisions).
2. **[SKIP] markers**: timestamps of promos/ads/off-topic chatter to exclude
   (see `content-rules.md`).
3. **[EXTRA] candidates**: valuable technical digressions outside the main topic.
4. **Screenshot candidates**: timestamps where the screen shows something worth capturing
   (results, diagrams, code, tool UI) — usually 8–40 per hour of video.
5. **Commands/tools list** for the final appendix.

Token discipline: for a long transcript, split into chunks (~400–600 lines) and analyze one
chunk at a time (spawn subagents for chunks when available), appending only the compact
outline — never the raw transcript. Once the outline is complete you should not need to
re-read the full transcript.

Then decide document structure:

- One video → title + sections (TOC level 2). Optionally part opener (`h1.part`) when the
  document is long.
- Several videos → one `Parte I/II/III…` opener per video (TOC level 1) + numbered sections.
- Optional appendices (`Apéndice A. …`) level 1: consolidated commands, tools/URLs, glossary.

## Phase 3 — Screenshots

Only fetch what you will use.

```bash
# Full video (best when you need many frames across the whole runtime)
yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" --merge-output-format mp4 \
  -o "video.mp4" "<URL>"

# Or just one needed range (good for 1-3 isolated shots)
yt-dlp --download-sections "*00:12:30-00:12:45" --force-keyframes-at-cuts \
  -o "clip.mp4" "<URL>"
```

**Troubleshooting — `HTTP Error 403: Forbidden` (or a download that hangs) on the video
data**: YouTube is blocking the player client yt-dlp picked. As of late 2026, `web`,
`web_embedded`, `mweb` and `ios` require a GVS PO token (they list formats but the data
URLs are rejected or stall), `tv`/`tv_embedded` answer «The page needs to be reloaded»,
and the default client selection can silently pick any of them. Force the `android`
client, which needs no token:

```bash
yt-dlp --extractor-args "youtube:player_client=android" -f 18 -o "video.mp4" "<URL>"
```

- It works, but the android client tops out at **640×360 progressive** (format 18, audio
  included — fine for frames; upscaling to 1280×720 with the lanczos filter below keeps
  slides legible). Higher DASH formats are SABR-only and get skipped.
- If true 720p+ matters, install the `bgutil-ytdlp-pot-provider` plugin
  (`pip install bgutil-ytdlp-pot-provider` plus its HTTP server on port 4416 via
  deno/node or Docker) — it mints PO tokens and sometimes unblocks other clients, but it
  may still 403. Give it one attempt, then fall back to `android` and move on.
- Subtitles and thumbnails are NOT affected by this: they download fine with the default
  clients, so a first metadata/subtitle pass can succeed even when the video pass 403s.

Extract frames at 1280×720 with the standard sharpening filter:

```bash
ffmpeg -ss 00:12:35.500 -i video.mp4 -frames:v 1 \
  -vf "scale=1280:720:flags=lanczos,unsharp=5:5:0.8:5:5:0.0" \
  -q:v 2 "shots/v1_001235.jpg"
```

- Naming: `<video#>_<HHMMSS>_<ext>` with `_a/_b/…` suffixes for alternates
  (e.g. `v2_003444.jpg`, `v3_004054_b.jpg`).
- `-ss` before `-i` = fast seek; use milliseconds for precision.
- **Verify visually** a sample of the extracted frames (open them with the image tool);
  adjust timestamps when the frame does not show what the caption will claim.
- Write captions in the output language, describing only what is visible.

## Phase 4 — Write the content parts

Follow `markup.md` exactly. Skeleton of a part file:

```html
<!-- ============================ PART I ============================ -->
<section class="sec" id="p1">
  <h1 class="part"><span class="ts">Parte I · Vídeo 1 · 23/06/2026 · 1 h 20 min</span>Parte I — Title of the first video</h1>
  <p class="lead">One-paragraph summary of the part.</p>
</section>

<section class="sec" id="s1">
  <h1 class="doc"><span class="ts">Sección 1 · 00:00 del Vídeo 1</span>1. Title of the section</h1>
  <p>Explanations…</p>
  {{IMG:v1_000231.jpg|Truthful Spanish caption}}
  [[C:npm run dev§What it is for§Example of use§Optional note]]
</section>
```

Rules:

- `id` anchors must be unique across all parts. The `h1` must be the **first** child of the
  section — the builder reads it to generate the TOC.
- Do **not** write the cover page or the TOC; the builder generates them.
- Section numbering continues across parts (1, 2, 3, …) when the document reads better that
  way; per-part numbering also works.
- One file per ~60–80 KB (`p1.html`, `p2.html`, …). Splitting early avoids re-writes.
- Optional final appendices: all commands, tools/URLs, glossary.

## Phase 5 — Manifest

`manifest.json` next to the parts (all relative paths are resolved from its directory):

```json
{
  "title": "Course name — full title",
  "subtitle": "Short descriptive subtitle shown on the cover",
  "language": "es",
  "output": "Course_Name_2026_June",
  "kicker": "Course notes · Channel · 3 videos",
  "sources": [
    {"title": "Video 1 title", "url": "https://www.youtube.com/watch?v=xxxxxxxxxxx",
     "channel": "Creator", "date": "23/06/2026", "duration": "1:20:10",
     "views": "353.029 visualizaciones", "thumb": "thumbs/v1.jpg"}
  ],
  "extra_meta": [["Author", "Creator name"], ["Contenido", "3 partes + 3 apéndices · 99 capturas"]],
  "cover_image": "cover.jpg",
  "cover_caption": "Optional caption for the cover image",
  "shots_dir": "shots",
  "parts": ["p1.html", "p2.html", "p3.html"]
}
```

Only `title` and `parts` are strictly required. `language`/`format` here are defaults; CLI
flags win.

## Phase 6 — Build

```bash
python "<SKILL_DIR>/scripts/build.py" build --manifest manifest.json           # PDF (default)
python "<SKILL_DIR>/scripts/build.py" build --manifest manifest.json --format docx --lang es
```

Expected output (numbers vary):

```
pass 1: 102 pages
toc: 40 entries, resolved 40, unresolved []
sections: 40 | images: 100 | command boxes: 93 | extra boxes: 5
html: …/Course_Name.html (16001059 bytes)
pdf: C:\Users\…\Downloads\Course_Name.pdf (15534513 bytes, 102 pages, 100 images)
```

Troubleshooting:

| Message | Fix |
| --- | --- |
| `missing image: X` | Captura not extracted or wrong `shots_dir`; add it or correct the reference. |
| `unexpanded markers {…}` | Markup syntax error in a part (wrong brackets or separator). Fix the listed markers. |
| `unresolved [labels]` | A TOC label does not literally match its heading text; usually a `§`/quote mismatch or duplicate heading. |
| `no sections found` | A part lacks `<section class="sec" id=…>` + `<h1 class="part|doc">`. |
| `pypdf is required` | `pip install pypdf`. |
| `pandoc is required` | Install pandoc (docx only). |
| `Chrome/Chromium/Edge not found` | Install a browser or set `YTD_CHROME=/path/to/chrome`. |

## Phase 7 — Verify and deliver

```bash
python "<SKILL_DIR>/scripts/build.py" verify "<Downloads>/Course_Name.pdf"
```

Checklist before reporting to the user:

- [ ] `resolved == total entries` and `unresolved []`.
- [ ] No unexpanded markers (the builder fails hard on them).
- [ ] Page count and image count are plausible (roughly ≥1 image per 1.5 sections).
- [ ] A couple of screenshots visually checked; captions truthful.
- [ ] No promotional content anywhere (search the parts for prices, coupon codes, "enroll",
      "matrícula", "cupón", "descuento" before building — remove matches that slipped in).
- [ ] Final file lives in the OS Downloads folder.
- [ ] Scratch directory removed (Phase 8).

Report: full path, format, language, pages, number of screenshots and sections — 3–5 lines.
Do not paste HTML or large logs into the reply.

## Phase 8 — Cleanup (always)

The scratch directory is garbage once the document is in Downloads: transcripts, the source
video, the frames, the intermediate HTML. Delete it before you reply, unless the build failed
and you still need it, or the user asked to keep the material.

```bash
python "<SKILL_DIR>/scripts/build.py" cleanup "<SCRATCH_DIR>"
```

The command refuses paths outside the OS temp folder, refuses to delete the temp folder
itself, and prints how much space it freed. Add `--force` only if you deliberately put the
scratch dir somewhere else; `--dry-run` lists without deleting.

**Old leftovers**: previous runs that crashed or were interrupted leave `ytd_*` directories
behind (easily 3–7 GB over time, enough to fill a disk and break the next download). Sweep
them once per run, keeping anything from the last day so an in-flight session is not touched:

```bash
python "<SKILL_DIR>/scripts/build.py" cleanup --stale --days 1
```

Rules:

- Clean **after** the document is built, verified and written to Downloads — never before.
- Never delete anything outside the temp folder and never touch the user's files.
- If the run failed or the user wants the material (transcripts, frames, parts), skip the
  cleanup and say so in the reply.
- Mention the cleanup in the final report only if something notable happened (disk space
  recovered, or it was skipped and why).

Troubleshooting:

| Message | Fix |
| --- | --- |
| `cleanup: … is outside the temp folder` | Use `--force` only for a scratch dir you created elsewhere. |
| `cleanup: could not fully remove …` | A file is still open (video player, editor, Chrome). Close it and run again, or `--stale` next time. |
| `cleanup: … does not look like a scratch directory` | Wrong path: the folder has no `manifest.json`/`transcript.txt` and is not named `ytd_*`. |

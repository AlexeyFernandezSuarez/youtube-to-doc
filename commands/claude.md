---
description: Build a PDF/DOCX document (Spanish by default) from one or more YouTube videos or a playlist
argument-hint: <url...> [--lang=<code>] [--format=pdf|docx] [--help]
---

Generate a documentation document from YouTube using the `youtube-to-doc` skill.

Raw arguments: $ARGUMENTS

Apply these rules before anything else:

1. If the arguments are empty or contain `--help` or `-h`: read `references/help.md` from the `youtube-to-doc` skill, print it, and stop — do not run the pipeline. If the arguments were empty, also ask which video or playlist to use.
2. Parse the arguments: `--lang=<code>` (or `--lang <code>`, default `es`) sets the output language; `--format=pdf|docx` (default `pdf`) sets the output format; any other flag is invalid → show the help and stop. Everything else is a source: one or more YouTube URLs (video or playlist) or 11-character video IDs, separated by spaces or commas.
3. Use the `youtube-to-doc` skill and follow its workflow for **every** source (shared analysis, one document).
4. Save the final document to the system Downloads folder — never ask where to save it — and reply with a 3–5 line summary including the full output path, format, language and number of pages.
5. Clean up: delete the scratch folder under the OS temp directory (`python <skill>/scripts/build.py cleanup <dir>`) and sweep leftovers from earlier runs (`cleanup --stale --days 1`). Never leave the downloaded video, audio, frames or transcripts behind. Skip it only if the build failed or the user asked to keep the material.

# /youtube-to-doc — help

```
Usage:
  /youtube-to-doc <url...> [options]
  /youtube-to-doc --help

Generate a documentation document (PDF by default, Spanish by default) from
one or more YouTube videos or an entire playlist.

Arguments:
  <url...>              One or more sources, separated by spaces or commas:
                          - video:      https://www.youtube.com/watch?v=JYEOL63z2uI
                          - many videos: repeat the argument with each URL — they do
                                        NOT need to belong to the same playlist
                          - video ID:   JYEOL63z2uI (any 11-character video ID)
                          - playlist:   https://www.youtube.com/playlist?list=PLPu5qT0kkOU0
                          Any other URL supported by yt-dlp also works.

Options:
  --lang=<code>         Output document language (default: es — Spanish, even
                        when the video is in another language). Examples:
                        --lang=en, --lang=pt-BR, --lang fr
  --format=<fmt>        Output format: pdf (default) or docx (requires pandoc).
  --help, -h            Show this help and exit.

Output:
  The finished document is always saved to the operating system's default
  Downloads folder (Windows known folder / ~/Downloads), with a descriptive
  file name derived from the document title.

Examples:
  # A single video
  /youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI
  # Three separate videos of one course (no playlist) — analyzed together
  /youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI https://www.youtube.com/watch?v=Hme1ezxmvUY https://www.youtube.com/watch?v=VtTTsowFovk
  # A whole playlist
  /youtube-to-doc https://www.youtube.com/playlist?list=PLPu5qT0kkOU0
  # Other output language or format (a bare video ID also works)
  /youtube-to-doc JYEOL63z2uI --lang=en
  /youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI --format=docx

What the document contains:
  - Cover page with source(s): title, channel, date and link (attribution).
  - Table of contents with real page numbers (PDF).
  - Numbered sections with screenshots from the video and explanations.
  - Every command / slash command / shortcut explained with an example.
  - Commercial promotions of paid courses or tools are excluded; unrelated
    technical tips are included in marked EXTRA boxes.

Requirements: yt-dlp, ffmpeg, Python 3.10+ with pypdf, Chrome/Chromium/Edge.
Optional: pandoc (only for --format docx).

Temporary files:
  Transcripts, video, audio, frames and intermediate HTML live in a scratch
  folder inside the OS temp directory and are deleted automatically once the
  document is saved. Leftovers from interrupted runs are swept too. Nothing
  is left behind in the temp folder and nothing is written outside Downloads.

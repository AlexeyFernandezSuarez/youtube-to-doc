# /youtube-to-doc — help

```
Usage:
  /youtube-to-doc <url...> [options]
  /youtube-to-doc --help

Generate a documentation document (PDF by default, Spanish by default) from
one or more YouTube videos or an entire playlist.

Arguments:
  <url...>              One or more sources, separated by spaces or commas:
                          - video:    https://www.youtube.com/watch?v=abc123def45
                          - video ID: abc123def45
                          - playlist: https://www.youtube.com/playlist?list=PL...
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
  /youtube-to-doc https://www.youtube.com/watch?v=abc123def45
  /youtube-to-doc https://youtu.be/abc123def45 https://youtu.be/xyz789uvw01
  /youtube-to-doc https://www.youtube.com/playlist?list=PLxxxxxxxx
  /youtube-to-doc abc123def45 --lang=en
  /youtube-to-doc https://www.youtube.com/watch?v=abc123def45 --format=docx

What the document contains:
  - Cover page with source(s): title, channel, date and link (attribution).
  - Table of contents with real page numbers (PDF).
  - Numbered sections with screenshots from the video and explanations.
  - Every command / slash command / shortcut explained with an example.
  - Commercial promotions of paid courses or tools are excluded; unrelated
    technical tips are included in marked EXTRA boxes.

Requirements: yt-dlp, ffmpeg, Python 3.10+ with pypdf, Chrome/Chromium/Edge.
Optional: pandoc (only for --format docx).

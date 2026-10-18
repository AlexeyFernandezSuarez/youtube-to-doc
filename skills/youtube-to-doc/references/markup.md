# Markup reference

Parts are **HTML fragments** with four compact shortcuts. Write content directly in final
form; the builder expands the shortcuts, embeds images, and generates cover + TOC.

## Shortcuts

### Screenshot

```text
{{IMG:v1_000231.jpg|Caption shown under the image}}
{{IMG:v1_000537.jpg}}                     ← caption optional
```

Resolves against `shots_dir` (manifest), then the manifest directory, then absolute paths.
Missing file → the build fails with `missing image`. Output: bordered figure with italic
caption. Write captions in the document language, describing only what is visible.

### Command box (shell)

```text
[[C:npm run dev§Starts the dev server of the current project§npm run dev → http://localhost:3000§Optional note]]
```

Renders a dark terminal line with a `$` prefix plus "What it does" / "Example" / note.
Fields: `command § purpose § example § note` — **fields are separated by `§`
(U+00A7, the paragraph sign), never by `|`** (pipes belong to shell commands). Trailing
fields are optional. Inside a field, `^` renders a line break.

### Action/slash command box

```text
[[S:/compact§Summarizes the session to reduce context used]]
```

Same fields as `[[C:]]`, without the `$` prefix — for slash commands, prompts, CLI verbs.

### Keyboard shortcut box

```text
[[K:Ctrl + P§Opens the command palette]]
```

Same fields, with a `●` prefix.

### EXTRA box

```text
[[EXTRA:Optional short title§Technical remark outside the video's main topic.]]
```

Pale violet tip box with 💡 icon and an "EXTRA" chip. Policy: `content-rules.md`.

After expansion the builder fails if any `{{IMG:` / `[[C:` / `[[S:` / `[[K:` / `[[EXTRA:`
remains — that means a bracket/separator typo in your markup.

## Document skeleton

```html
<section class="sec" id="p1">
  <h1 class="part"><span class="ts">Parte I · Vídeo 1 · 23/06/2026 · 1 h 20 min</span>Parte I — Title of the video</h1>
  <p class="lead">Summary paragraph for the part opener.</p>
</section>

<section class="sec" id="d1s1">
  <h1 class="doc"><span class="ts">Sección 1 · 00:00 del Vídeo 1</span>1. Title of the section</h1>
  ...
</section>
```

- `id` unique across all parts (anchors for the TOC).
- The `h1` must be the **first element** inside the section: the builder reads its text
  (minus the `ts` span) as the TOC entry. `class="part"` → top-level entry, `class="doc"` →
  indented entry (headings starting with *Apéndice/Appendix* become top-level too).
- Every section starts on a new page (CSS does it automatically).
- **Do not write the cover or the TOC** — generated from `manifest.json` + section headings.

## Available HTML in parts

| Element | Use |
| --- | --- |
| `<p>`, `<strong>`, `<em>`, `<a href>` | Body text |
| `<h2>`, `<h3>`, `<h4>` | Subheadings inside a section |
| `<ul>` / `<ol>` / `<li>` | Lists |
| `<div class="tbl-wrap"><table>…</table></div>` | Comparison tables (`th` header row, optional `<thead>/<tbody>`) |
| `<code>`, `<pre class="code">` | Inline code / multi-line snippets (**Courier New**) |
| `<kbd>` | Key press |
| `<div class="tip">…</div>` | Neutral grey note |
| `<div class="quote"><p>…</p></div>` | Quote / highlight of what was said |
| `<div class="callout blue\|red\|green">…</div>` | Info / warning / success callout (add `<div class="ic">&#128161;</div>` first for an icon) |
| `<p class="chips"><span>…</span></p>` | Tag chips |
| `<hr>`, `<span class="small">` | Separator, fine print |
| `<figure class="shot">` | Only via `{{IMG:}}` |

Do not add `<style>`, `<script>`, `<head>` or `<body>` — parts are fragments. Do not rely
on classes outside this table.

## Writing style

- Section titles numbered like `12. Title of the section` (the number carries into the TOC).
- Headings and body in the **output language** (Spanish by default).
- Short paragraphs; lists and tables over walls of text; every command/action mentioned in
  the video gets its own box with a real explanation.
- Use the same terminology throughout; define an acronym on first use.

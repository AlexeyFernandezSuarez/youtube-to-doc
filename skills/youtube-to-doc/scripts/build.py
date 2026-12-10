#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""youtube-to-doc builder.

Turns "part" HTML fragments written with the compact markup (see
references/markup.md) plus a manifest.json into a polished document:

  * self-contained HTML (images embedded as base64 when targeting PDF),
  * PDF via headless Chrome in two passes (real page numbers in the TOC),
  * DOCX via pandoc (optional dependency).

Usage:
  python build.py build --manifest manifest.json [--format pdf|docx] [--lang es] [--output name]
  python build.py transcript captions.vtt [--out transcript.txt]
  python build.py verify document.pdf|document.docx
  python build.py --help

The finished document is always written to the system Downloads folder
(the YTD_OUT_DIR environment variable overrides it, mainly for tests).

Cover page and table of contents are generated automatically from the
manifest and from every <section class="sec"> heading found in the parts;
do not write them by hand.
"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import html as htmlmod
from pathlib import Path

# ------------------------------------------------------------------ labels ---
# Structural UI strings (part of the generated skeleton, not of the document
# text written by the agent). Default output language is Spanish.
LBL = {
    "es": {
        "purpose": "Para qué sirve",
        "example": "Ejemplo",
        "toc": "Índice",
        "extra": "Extra",
        "kicker": "Documentación generada desde YouTube",
        "video": "Vídeo",
        "source": "Fuente",
    },
    "en": {
        "purpose": "What it does",
        "example": "Example",
        "toc": "Contents",
        "extra": "Extra",
        "kicker": "Documentation generated from YouTube",
        "video": "Video",
        "source": "Source",
    },
}


def labels(lang):
    code = (lang or "es").split("-")[0].lower()
    return LBL.get(code, LBL["en"])


# ------------------------------------------------------------- build state ---
G = {"base": Path("."), "shots": Path("."), "embed": True, "L": LBL["es"]}

MIME = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
        "webp": "image/webp", "gif": "image/gif", "svg": "image/svg+xml"}
_uri_cache = {}


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def find_img(name):
    name = name.strip()
    cands = []
    p = Path(name)
    if p.is_absolute():
        cands.append(p)
    cands += [G["shots"] / name, G["base"] / name]
    for c in cands:
        if c.is_file():
            return c.resolve()
    raise SystemExit("missing image: %s (looked in: %s)"
                     % (name, ", ".join(str(c) for c in cands)))


def data_uri(path):
    key = str(path)
    if key in _uri_cache:
        return _uri_cache[key]
    ext = path.suffix.lower().lstrip(".")
    mime = MIME.get(ext, "application/octet-stream")
    with open(path, "rb") as f:
        uri = "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode("ascii"))
    _uri_cache[key] = uri
    return uri


def fig_html(path, caption):
    if G["embed"]:
        src = data_uri(path)
    else:
        try:
            src = os.path.relpath(str(path), str(G["base"])).replace("\\", "/")
        except ValueError:  # different drives on Windows
            src = path.as_uri()
    cap = ("<figcaption>%s</figcaption>" % caption) if caption else ""
    return ('<figure class="shot"><img src="%s" alt="%s"/>%s</figure>'
            % (src, esc(caption), cap))


def cmdbox(kind, raw):
    """[[C:cmd<sep>what<sep>example<sep>note]] / [[S:...]] / [[K:...]]."""
    raw = raw.replace("&sect;", "\u00a7")
    parts = [p.strip() for p in raw.split("\u00a7")]
    parts += [""] * (4 - len(parts))
    command, what, example, note = parts[:4]
    what = what.replace("^", "<br/>")
    note = note.replace("^", "<br/>")
    L = G["L"]
    prefix = {"C": '<span class="pfx">$</span>', "K": '<span class="pfx">&#9679;</span>'}.get(kind, "")
    cls = {"C": "shell", "S": "slash", "K": "key"}[kind]
    ex = ('<p class="ex"><span class="lbl">%s</span><code>%s</code></p>'
          % (L["example"], esc(example))) if example else ""
    nt = '<p class="note">%s</p>' % note if note else ""
    return ('<div class="cmdbox %s"><div class="cline">%s<code>%s</code></div>'
            '<div class="cmeta"><p class="what"><span class="lbl">%s</span>%s</p>%s%s</div></div>'
            % (cls, prefix, esc(command), L["purpose"], what, ex, nt))


def extrabox(raw):
    """[[EXTRA:optional title<sep>body]] -> pale tip box with a light-bulb icon."""
    raw = raw.replace("&sect;", "\u00a7")
    title, _, body = raw.partition("\u00a7")
    title, body = title.strip(), body.strip().replace("^", "<br/>")
    L = G["L"]
    lbl = '<span class="lbl xl">%s</span>' % L["extra"]
    if title and body:
        inner = "<p>%s <strong>%s</strong></p><p>%s</p>" % (lbl, title, body)
    else:
        inner = "<p>%s %s</p>" % (lbl, title or body)
    return '<div class="callout extra"><div class="ic">&#128161;</div><div>%s</div></div>' % inner


def expand(text):
    text = re.sub(r"\{\{IMG:([^|}]+)(?:\|([^}]*))?\}\}", lambda m: fig_html(find_img(m.group(1)), (m.group(2) or "").strip()), text)
    text = re.sub(r"\[\[EXTRA:(.*?)\]\]", lambda m: extrabox(m.group(1)), text, flags=re.S)
    for k in ("C", "S", "K"):
        text = re.sub(r"\[\[%s:(.*?)\]\]" % k, lambda m, k=k: cmdbox(k, m.group(1)), text, flags=re.S)
    return text


# -------------------------------------------------------------------- CSS ----
CSS = """
@page { size: A4; margin: 15mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
html, body { margin:0; padding:0; }
body {
  font-family: -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 10.3pt; line-height: 1.55; color:#1f2328;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
code, pre, .cline code, kbd { font-family:"Courier New", Courier, "Lucida Console", Monaco, monospace; }

/* ---------- cover ---------- */
.cover { page-break-after: always; }
.cover .band { background:#0d1117; color:#fff; padding:26px 26px 22px; border-radius:8px; }
.cover .kicker { font-size:9pt; letter-spacing:.22em; text-transform:uppercase; color:#8b949e; margin:0 0 10px; }
.cover h1 { font-size:30pt; line-height:1.1; margin:0 0 12px; color:#fff; }
.cover .sub { font-size:13pt; color:#c9d1d9; margin:0; line-height:1.4; }
.cover .meta { margin-top:18px; border:1px solid #d8dee4; border-radius:8px; padding:14px 16px; }
.cover .meta dl { display:grid; grid-template-columns:auto 1fr; gap:5px 14px; margin:0; font-size:9.4pt; }
.cover .meta dt { color:#57606a; font-weight:700; }
.cover .meta dd { margin:0; word-break:break-word; }
.cover figure.shot { margin-top:16px; }

/* ---------- structure ---------- */
.sec { page-break-before: always; }
h1.doc { font-size:22pt; line-height:1.2; margin:0 0 6px; padding-bottom:9px;
  border-bottom:3px solid #111; color:#0d1117; }
h1.doc .ts { display:block; font-size:9pt; letter-spacing:.16em; text-transform:uppercase;
  color:#6a737d; font-weight:600; margin-bottom:7px; }
h1.part { font-size:20pt; line-height:1.25; margin:0 0 8px; color:#0d1117; }
h1.part .ts { display:block; font-size:9pt; letter-spacing:.18em; text-transform:uppercase;
  color:#6a737d; font-weight:600; margin-bottom:7px; }
h2 { font-size:14.5pt; margin:24px 0 9px; padding:7px 12px; background:#f0f3f6;
  border-left:5px solid #111; border-radius:3px; color:#0d1117;
  page-break-after:avoid; page-break-inside:avoid; }
h3 { font-size:12.2pt; margin:17px 0 7px; color:#0d1117; page-break-after:avoid;
  border-bottom:1px solid #d8dee4; padding-bottom:4px; }
h4 { font-size:10.9pt; margin:14px 0 6px; color:#333; page-break-after:avoid; }
p { margin:0 0 9px; }
ul, ol { margin:0 0 10px; padding-left:21px; }
li { margin:0 0 5px; }
strong { font-weight:700; }
a { color:#0b57d0; text-decoration:none; word-break:break-all; }
.lead { font-size:11pt; color:#3d444d; }

/* ---------- table of contents ---------- */
.toc { page-break-after:always; }
.toc h1 { font-size:20pt; margin:0 0 14px; }
.toc ol { list-style:none; padding:0; margin:0; }
.toc li { margin:0; padding:3px 0; border-bottom:1px dotted #d8dee4; }
.toc li.l1 { font-weight:700; margin-top:7px; font-size:10.4pt; }
.toc li.l2 { padding-left:18px; font-size:9.5pt; color:#3d444d; }
.toc a { color:#0d1117; }
.toc a::after { content: target-counter(attr(href), page); float:right; color:#57606a; font-weight:600; }
.toc .pgnum { float:right; color:#57606a; font-weight:600; font-size:9.5pt; }

/* ---------- screenshots ---------- */
figure.shot { margin:0 0 15px; text-align:center; page-break-inside:avoid; }
figure.shot img { max-width:100%; height:auto; border:1px solid #d0d7de; border-radius:6px;
  box-shadow:0 1px 3px rgba(140,149,159,.2); }
figure.shot figcaption { font-size:8.6pt; color:#57606a; margin-top:5px; font-style:italic; }

/* ---------- command boxes ---------- */
.cmdbox { border:1px solid #d0d7de; border-radius:7px; overflow:hidden; margin:0 0 13px;
  page-break-inside:avoid; background:#fff; }
.cmdbox .cline { background:#0d1117; color:#e6edf3; padding:9px 12px; font-size:9.6pt;
  white-space:pre-wrap; word-break:break-word; display:flex; gap:8px; align-items:flex-start; }
.cmdbox .cline code { color:#7ee787; }
.cmdbox .pfx { color:#8b949e; flex:0 0 auto; }
.cmdbox.key .cline code { color:#79c0ff; }
.cmdbox .cmeta { padding:9px 12px 10px; }
.cmdbox .what { margin:0 0 6px; font-size:9.7pt; }
.cmdbox .ex { margin:0; font-size:9.5pt; }
.cmdbox .note { margin:6px 0 0; font-size:9.1pt; color:#57606a; font-style:italic; }
.lbl { display:inline-block; font-size:7.6pt; font-weight:700; letter-spacing:.07em;
  text-transform:uppercase; color:#fff; background:#57606a; border-radius:3px;
  padding:1px 6px; margin-right:7px; vertical-align:1px; }
.cmdbox .ex code, .inline, code.inl { font-size:9.3pt; background:#eff1f3; border:1px solid #d0d7de;
  border-radius:4px; padding:1px 5px; word-break:break-word; }

/* ---------- code block ---------- */
pre.code { background:#0d1117; color:#e6edf3; border-radius:7px; padding:11px 13px; overflow:hidden;
  font-size:9.1pt; line-height:1.5; white-space:pre-wrap; word-break:break-word; margin:0 0 12px;
  page-break-inside:avoid; font-family:"Courier New", Courier, "Lucida Console", Monaco, monospace; }
pre.code .lbl { background:#3d444d; }

/* ---------- callouts ---------- */
.callout { display:flex; gap:10px; background:#fff8e6; border:1px solid #f0dfad; border-radius:7px;
  padding:10px 13px; margin:0 0 13px; page-break-inside:avoid; font-size:9.8pt; }
.callout.blue { background:#eef4ff; border-color:#c3d3f5; }
.callout.red { background:#fff1f0; border-color:#f3c2bd; }
.callout.green { background:#edfbf1; border-color:#b7e3c6; }
.callout.extra { background:#f4f1fe; border-color:#d9cdf5; }
.callout.extra .lbl.xl { background:#6f42c1; }
.callout .ic { flex:0 0 auto; font-size:12pt; line-height:1.3; }
.callout p:last-child { margin-bottom:0; }
.tip { border-left:4px solid #111; background:#f6f8fa; padding:9px 13px; margin:0 0 12px;
  page-break-inside:avoid; font-size:9.8pt; color:#3d444d; }
.quote { border-left:4px solid #b1b8c0; background:#f6f8fa; padding:9px 14px; margin:0 0 12px;
  font-style:italic; color:#3d444d; page-break-inside:avoid; }
.quote p:last-child { margin-bottom:0; }

/* ---------- tables ---------- */
.tbl-wrap { overflow:hidden; margin:0 0 14px; page-break-inside:auto; }
table { border-collapse:collapse; width:100%; font-size:8.9pt; }
th, td { border:1px solid #d0d7de; padding:5px 7px; text-align:left; vertical-align:top; }
th { background:#f0f3f6; font-weight:700; }
tbody tr:nth-child(even) { background:#f8fafc; }
td code { font-size:8.6pt; background:#eff1f3; border:1px solid #d0d7de; border-radius:3px;
  padding:0 3px; word-break:break-word; }

hr { border:none; border-top:1px solid #d8dee4; margin:20px 0; }
.small { font-size:8.9pt; color:#57606a; }
.chips { margin:0 0 12px; }
.chips span { display:inline-block; background:#f0f3f6; border:1px solid #d0d7de; border-radius:20px;
  padding:2px 10px; font-size:8.8pt; margin:0 5px 5px 0; }
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="%s">
<head>
<meta charset="utf-8"/>
<title>%s</title>
<style>%s</style>
</head>
<body>
%s
</body>
</html>
"""

# ------------------------------------------------------------- extraction ----
SEC_RE = re.compile(r"<section\b([^>]*)>\s*(?:<!--.*?-->\s*)?<h1\b([^>]*)>(.*?)</h1>",
                    re.S | re.I)
ID_RE = re.compile(r'\bid\s*=\s*"([^"]+)"')
CLS_RE = re.compile(r'\bclass\s*=\s*"([^"]*)"')
TS_RE = re.compile(r'<span class="ts">.*?</span>', re.S | re.I)
APPENDIX_RE = ("apéndice", "apendice", "appendix", "anexo", "annex")


def strip_tags(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def extract_sections(parts_text):
    """(anchor, 'l1'|'l2', label) for every <section class="sec"> heading."""
    entries, seen = [], set()
    for m in SEC_RE.finditer(parts_text):
        scls = " ".join(CLS_RE.findall(m.group(1))).split()
        if "sec" not in scls:
            continue  # cover / toc are generated automatically
        ids = ID_RE.findall(m.group(1))
        if not ids:
            print('NOTE: section without id ignored for the TOC')
            continue
        if ids[0] in seen:
            raise SystemExit('duplicate section id: "%s" (anchors must be unique)' % ids[0])
        hcls = " ".join(CLS_RE.findall(m.group(2))).split()
        label = strip_tags(TS_RE.sub("", m.group(3)))
        if not label:
            continue
        low = label.lower()
        is_part = "part" in hcls
        level = "l1" if (is_part or low.startswith(APPENDIX_RE)) else "l2"
        seen.add(ids[0])
        entries.append((ids[0], level, label))
    return entries


# ------------------------------------------------------------ cover / TOC ----
def cover_html(mf, lang, title):
    L = G["L"]
    rows = []
    srcs = mf.get("sources") or []
    for i, s in enumerate(srcs, 1):
        dt = L["source"] if len(srcs) == 1 else "%s %d" % (L["video"], i)
        bits = [s.get("title"), s.get("channel") or s.get("author"), s.get("url"),
                s.get("date"), s.get("duration"), s.get("views")]
        dd = " &middot; ".join(htmlmod.escape(str(b)) for b in bits if b)
        rows.append((htmlmod.escape(dt), dd))
    for k, v in (mf.get("extra_meta") or []):
        rows.append((htmlmod.escape(str(k)), htmlmod.escape(str(v))))
    dl = "".join("<dt>%s</dt><dd>%s</dd>" % (k, v) for k, v in rows)
    kicker = htmlmod.escape(mf.get("kicker") or L["kicker"])
    sub = htmlmod.escape(mf.get("subtitle") or "")
    fig = ""
    if mf.get("cover_image"):
        fig = fig_html(find_img(mf["cover_image"]), mf.get("cover_caption") or "")
    return ('<section class="cover">\n  <div class="band">\n    <p class="kicker">%s</p>\n'
            '    <h1>%s</h1>\n    <p class="sub">%s</p>\n  </div>\n'
            '  <div class="meta"><dl>%s</dl></div>\n%s\n</section>'
            % (kicker, htmlmod.escape(title), sub, dl, fig))


def toc_html(entries, page_map, lang):
    L = G["L"]
    lis = []
    for anchor, level, label in entries:
        n = page_map.get(anchor) if page_map else None
        pg = '<span class="pgnum">%d</span>' % n if n else ""
        lis.append('<li class="%s"><a href="#%s">%s%s</a></li>'
                   % (level, anchor, htmlmod.escape(label), pg))
    return '<section class="toc">\n  <h1>%s</h1>\n  <ol>\n%s\n  </ol>\n</section>' % (
        L["toc"], "\n".join(lis))


def build_html(page_map, entries, mf, lang, title, body):
    return TEMPLATE % (lang, esc(title), CSS,
                       cover_html(mf, lang, title) + "\n\n"
                       + toc_html(entries, page_map, lang) + "\n\n" + body)


# ------------------------------------------------------------- PDF plumbing ---
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def need_pypdf():
    try:
        import pypdf
        return pypdf
    except ImportError:
        raise SystemExit("pypdf is required for PDF output:  pip install pypdf")


def page_texts(pdf_fp):
    reader = need_pypdf().PdfReader(str(pdf_fp))
    return [norm(p.extract_text() or "") for p in reader.pages]


def find_chrome():
    env = os.environ.get("YTD_CHROME") or os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for name in ("chrome", "google-chrome", "chromium", "chromium-browser",
                 "msedge", "microsoft-edge"):
        p = shutil.which(name)
        if p:
            return p
    cands = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in cands:
        if Path(c).exists():
            return c
    raise SystemExit("Chrome/Chromium/Edge not found - install one or point "
                     "the YTD_CHROME environment variable at the executable")


def print_pdf(html_fp, pdf_fp):
    chrome = find_chrome()
    if pdf_fp.exists():
        pdf_fp.unlink()
    cmd = [str(chrome), "--headless", "--disable-gpu", "--no-sandbox",
           "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf_fp),
           "--virtual-time-budget=90000", Path(html_fp).resolve().as_uri()]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        raise SystemExit("Chrome timed out while printing the PDF")
    if not pdf_fp.is_file():
        raise SystemExit("Chrome did not produce a PDF: "
                         + (r.stderr or r.stdout or "")[-600:])
    return pdf_fp.stat().st_size


def pdf_stats(pdf_fp):
    reader = need_pypdf().PdfReader(str(pdf_fp))
    images = pdf_fp.read_bytes().count(b"/Subtype /Image")
    return len(reader.pages), images


def resolve_toc(entries, texts):
    """Two-pass page numbering: first page > last TOC page containing the label."""
    toc_last = 0
    for _, _, label in entries:
        nl = norm(label)
        if not nl:
            continue
        pages = [i for i, t in enumerate(texts) if nl in t]
        if pages:
            toc_last = max(toc_last, pages[0])
    page_map, unresolved = {}, []
    for anchor, _, label in entries:
        nl = norm(label)
        hit = [i for i, t in enumerate(texts) if nl in t and i > toc_last] if nl else []
        if hit:
            page_map[anchor] = hit[0] + 1  # 1-based
        else:
            unresolved.append(label)
    return page_map, unresolved, toc_last


# ----------------------------------------------------------- downloads dir ---
def downloads_dir():
    env = os.environ.get("YTD_OUT_DIR")
    if env:
        p = Path(env).expanduser()
        p.mkdir(parents=True, exist_ok=True)
        return p
    cands = []
    if os.name == "nt":
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders")
            val, _ = winreg.QueryValueEx(key, "{374DE290-123F-4565-9164-39C4925E4676}")
            winreg.CloseKey(key)
            cands.append(Path(os.path.expandvars(val)))
        except Exception:
            pass
        up = os.environ.get("USERPROFILE") or str(Path.home())
        cands.append(Path(up) / "Downloads")
        one = os.environ.get("OneDrive") or os.environ.get("OneDriveConsumer")
        if one:
            cands.append(Path(one) / "Downloads")
    elif sys.platform == "darwin":
        cands.append(Path.home() / "Downloads")
    else:
        try:
            r = subprocess.run(["xdg-user-dir", "DOWNLOAD"], capture_output=True,
                               text=True, timeout=5)
            if r.returncode == 0 and r.stdout.strip():
                cands.append(Path(r.stdout.strip()))
        except Exception:
            pass
        cfg = Path.home() / ".config" / "user-dirs.dirs"
        if cfg.is_file():
            for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("XDG_DOWNLOAD_DIR="):
                    v = line.split("=", 1)[1].strip().strip('"')
                    cands.append(Path(v.replace("$HOME", str(Path.home()))))
        cands.append(Path.home() / "Downloads")
    for c in cands:
        if c.is_dir():
            return c
    cands[0].mkdir(parents=True, exist_ok=True)
    return cands[0]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return s or "document"


# ------------------------------------------------------------------- cmd: build
def print_stats(entries, body, html, html_fp):
    print("sections: %d | images: %d | command boxes: %d | extra boxes: %d"
          % (len(entries), body.count('<figure class="shot">'),
             html.count('<div class="cmdbox'), html.count('callout extra')))
    print("html: %s (%d bytes)" % (html_fp, html_fp.stat().st_size))


def cmd_build(args):
    mf_path = Path(args.manifest).expanduser().resolve()
    if not mf_path.is_file():
        raise SystemExit("manifest not found: %s" % mf_path)
    try:
        mf = json.loads(mf_path.read_text(encoding="utf-8"))
    except Exception as e:
        raise SystemExit("invalid manifest JSON: %s" % e)

    lang = (args.lang or mf.get("language") or "es").strip()
    fmt = (args.format or mf.get("format") or "pdf").lower()
    if fmt not in ("pdf", "docx"):
        raise SystemExit("--format must be pdf or docx")
    base = mf_path.parent
    parts = mf.get("parts") or []
    if not parts:
        raise SystemExit('manifest needs a non-empty "parts" list')

    G["base"] = base
    sp = Path(mf.get("shots_dir") or "shots")
    G["shots"] = sp if sp.is_absolute() else (base / sp)
    G["embed"] = fmt == "pdf"
    G["L"] = labels(lang)

    body_src = ""
    for name in parts:
        fp = base / name
        if not fp.is_file():
            raise SystemExit("missing part: %s" % name)
        text = fp.read_text(encoding="utf-8")
        if len(text) > 80000:
            print("NOTE: large part (%d chars), consider splitting: %s"
                  % (len(text), name))
        body_src += text + "\n"

    entries = extract_sections(body_src)
    if not entries:
        raise SystemExit(
            'no sections found: every part must open with '
            '<section class="sec" id="..."> containing <h1 class="part"> or <h1 class="doc">')

    body = expand(body_src)
    leftover = {k: body.count(k) for k in ("{{IMG:", "[[C:", "[[S:", "[[K:", "[[EXTRA:")}
    leftover = {k: v for k, v in leftover.items() if v}
    if leftover:
        raise SystemExit(
            "unexpanded markers %s - check the markup syntax (fields inside [[...]] "
            "are separated with the paragraph sign, see references/markup.md)" % leftover)

    out_name = args.output or mf.get("output") or slug(mf.get("title") or "document")
    out_name = re.sub(r'[<>:"/\\|?*]', "_", str(out_name))
    title = mf.get("title") or out_name
    dest_dir = downloads_dir()

    if fmt == "docx":
        html = build_html(None, entries, mf, lang, title, body)
        html_fp = base / (out_name + ".html")
        html_fp.write_text(html, encoding="utf-8")
        print_stats(entries, body, html, html_fp)
        dest = dest_dir / (out_name + ".docx")
        run_pandoc(html_fp, dest)
        print("toc: %d entries (page numbers are added by Word, if supported)" % len(entries))
        print("docx: %s (%d bytes)" % (dest, dest.stat().st_size))
        return

    # -------- PDF: pass 1 (measure), pass 2 (real page numbers) --------
    pass1_html = base / (out_name + ".pass1.html")
    pass1_pdf = base / (out_name + ".pass1.pdf")
    h1 = build_html(None, entries, mf, lang, title, body)
    pass1_html.write_text(h1, encoding="utf-8")
    print_pdf(pass1_html, pass1_pdf)
    texts = page_texts(pass1_pdf)
    print("pass 1: %d pages" % len(texts))

    page_map, unresolved, _ = resolve_toc(entries, texts)
    print("toc: %d entries, resolved %d, unresolved %s"
          % (len(entries), len(page_map), unresolved))

    html = build_html(page_map, entries, mf, lang, title, body)
    html_fp = base / (out_name + ".html")
    html_fp.write_text(html, encoding="utf-8")
    print_stats(entries, body, html, html_fp)
    dest = dest_dir / (out_name + ".pdf")
    print_pdf(html_fp, dest)
    for tmp in (pass1_html, pass1_pdf):
        try:
            tmp.unlink()
        except OSError:
            pass
    pages, images = pdf_stats(dest)
    print("pdf: %s (%d bytes, %d pages, %d images)" % (dest, dest.stat().st_size, pages, images))


def find_pandoc():
    env = os.environ.get("YTD_PANDOC")
    if env and Path(env).exists():
        return env
    p = shutil.which("pandoc")
    if p:
        return p
    cands = []
    if os.name == "nt":
        la = os.environ.get("LOCALAPPDATA")
        if la:
            cands.append(Path(la) / "Pandoc" / "pandoc.exe")
        cands.append(Path.home() / "AppData" / "Local" / "Pandoc" / "pandoc.exe")
    cands += ["/usr/local/bin/pandoc", "/opt/homebrew/bin/pandoc", "/usr/bin/pandoc"]
    for c in cands:
        if c.exists():
            return str(c)
    return None


def run_pandoc(src_html, out_docx):
    exe = find_pandoc()
    if not exe:
        raise SystemExit(
            "pandoc is required for --format docx:\n"
            "  winget install JohnMacFarlane.Pandoc   (Windows)\n"
            "  brew install pandoc                   (macOS)\n"
            "  sudo apt install pandoc               (Debian/Ubuntu)\n"
            "or point the YTD_PANDOC environment variable at the executable")
    if out_docx.exists():
        out_docx.unlink()
    r = subprocess.run([exe, "-f", "html", "-t", "docx", "--wrap=none",
                        "-o", str(out_docx), str(src_html.name)],
                       cwd=str(src_html.parent), capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not out_docx.is_file():
        raise SystemExit("pandoc failed: " + (r.stderr or r.stdout or "")[-800:])


# ---------------------------------------------------------------- cmd: transcript
CUE_START_RE = re.compile(r"^\s*(\d{1,2}):(\d{2}):(\d{2})[.,]\d{3}\s*-->", re.M)


def parse_subs(text):
    """Best-effort VTT/SRT parser -> [(start_seconds, text), ...]."""
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        if lines[0].startswith("WEBVTT") or lines[0].startswith("NOTE"):
            lines = lines[1:]
            if not lines:
                continue
        start, idx = None, None
        for i, line in enumerate(lines):
            m = CUE_START_RE.match(line)
            if m:
                idx = i
                start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
                break
        if idx is None:
            continue
        txt = " ".join(lines[idx + 1:])
        txt = re.sub(r"<[^>]+>", " ", txt)
        txt = re.sub(r"\s+", " ", txt).strip()
        if txt:
            cues.append((start, txt))
    return cues


def merge_cues(cues):
    """Rolling/cumulative caption cues -> one clean line per text advance."""
    kept = []
    for start, txt in cues:
        if not kept:
            kept.append([start, txt])
            continue
        prev = kept[-1][1]
        if txt == prev or prev.startswith(txt):
            continue
        if txt.startswith(prev):
            kept[-1][1] = txt
            continue
        pw, sw = prev.split(), txt.split()
        ov = 0
        for k in range(min(len(pw), len(sw)), 0, -1):
            if pw[-k:] == sw[:k]:
                ov = k
                break
        rest = " ".join(sw[ov:])
        if not rest:
            continue
        if len(rest.split()) <= 1:
            kept[-1][1] = prev + " " + rest
        else:
            kept.append([start, rest])
    return kept


def ts_fmt(sec):
    h, rem = divmod(int(sec), 3600)
    m, s = divmod(rem, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


def cmd_transcript(args):
    fp = Path(args.vtt)
    if not fp.is_file():
        raise SystemExit("subtitle file not found: %s" % fp)
    cues = parse_subs(fp.read_text(encoding="utf-8", errors="replace"))
    if not cues:
        raise SystemExit("no cues parsed from %s (expected .vtt or .srt)" % fp)
    kept = merge_cues(cues)
    out = "".join("[%s] %s\n" % (ts_fmt(s), t) for s, t in kept)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print("transcript: %d lines -> %s" % (len(kept), args.out))
    else:
        sys.stdout.write(out)


# ------------------------------------------------------------------ cmd: verify
def cmd_verify(args):
    fp = Path(args.file)
    if not fp.is_file():
        raise SystemExit("file not found: %s" % fp)
    if fp.suffix.lower() == ".docx":
        import zipfile
        with zipfile.ZipFile(fp) as z:
            media = [n for n in z.namelist() if n.startswith("word/media/")]
        print("docx: %d bytes | embedded media: %d" % (fp.stat().st_size, len(media)))
        return
    pages, images = pdf_stats(fp)
    print("pdf: %d bytes | pages: %d | images: %d" % (fp.stat().st_size, pages, images))


# ----------------------------------------------------------------- cmd: cleanup
SCRATCH_PREFIXES = ("ytd_", "ytd-")
SCRATCH_MARKERS = ("manifest.json", "transcript.txt", "meta.json")


def scratch_roots():
    """Folders where scratch directories may live (never anywhere else)."""
    roots = []
    extra = os.environ.get("YTD_SCRATCH_ROOT")
    if extra:
        roots.append(Path(extra).expanduser())
    roots.append(Path(tempfile.gettempdir()))
    return roots


def is_inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False


def looks_like_scratch(p):
    if p.is_file():
        return p.name.lower().startswith(SCRATCH_PREFIXES) and p.suffix.lower() in (".json", ".txt", ".log")
    if not p.is_dir():
        return False
    if p.name.lower().startswith(SCRATCH_PREFIXES):
        return True
    return any((p / m).is_file() for m in SCRATCH_MARKERS)


def tree_size(p):
    total = 0
    for root, _dirs, files in os.walk(p, onerror=lambda e: None):
        for f in files:
            try:
                total += (Path(root) / f).stat().st_size
            except OSError:
                pass
    return total


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.0f %s" % (n, unit) if unit == "B" else "%.1f %s" % (n, unit)
        n /= 1024.0


def _rmtree(path):
    def on_error(func, p, exc):
        try:  # Windows keeps read-only files around
            os.chmod(p, 0o700)
            func(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=on_error)


def cmd_cleanup(args):
    """Delete the scratch directory of a finished run (or stale leftovers)."""
    if args.stale:
        cutoff = time.time() - (args.days * 86400)
        removed, freed = [], 0
        for root in scratch_roots():
            if not root.is_dir():
                continue
            for p in sorted(root.iterdir()):
                try:
                    if not looks_like_scratch(p):
                        continue
                    if p.resolve() == root.resolve():
                        continue
                    if p.stat().st_mtime > cutoff:
                        continue
                except OSError:
                    continue
                size = tree_size(p)
                if args.dry_run:
                    removed.append(p)
                    freed += size
                    continue
                if p.is_dir():
                    _rmtree(p)
                else:
                    try:
                        p.unlink()
                    except OSError:
                        continue
                if not p.exists():
                    removed.append(p)
                    freed += size
        verb = "would remove" if args.dry_run else "removed"
        for p in removed:
            print("%s: %s" % (verb, p))
        print("cleanup: %s %d scratch dir(s), %s freed"
              % (verb, len(removed), human_size(freed)))
        return

    if not args.path:
        raise SystemExit("cleanup needs a path (or --stale to sweep old runs)")
    target = Path(args.path).expanduser()
    if not target.exists():
        print("cleanup: nothing to do, %s does not exist" % target)
        return
    if not target.is_dir():
        raise SystemExit("cleanup: %s is not a directory" % target)
    root = next((r for r in scratch_roots() if is_inside(target, r)), None)
    if root is None and not args.force:
        raise SystemExit(
            "cleanup: %s is outside the temp folder (%s). Pass --force if you really "
            "mean it." % (target, ", ".join(str(r) for r in scratch_roots())))
    if target.resolve() in {r.resolve() for r in scratch_roots()}:
        raise SystemExit("cleanup: refusing to delete the whole temp folder")
    if not looks_like_scratch(target) and not args.force:
        raise SystemExit("cleanup: %s does not look like a youtube-to-doc scratch "
                         "directory. Pass --force to delete it anyway." % target)
    size = tree_size(target)
    if args.dry_run:
        print("cleanup: would remove %s (%s)" % (target, human_size(size)))
        return
    _rmtree(target)
    if target.exists():
        raise SystemExit("cleanup: could not fully remove %s (a file may be open)" % target)
    print("cleanup: removed %s (%s freed)" % (target, human_size(size)))


# ----------------------------------------------------------------------- main ---
def main():
    ap = argparse.ArgumentParser(
        prog="build.py",
        description="Build the youtube-to-doc document from parts + manifest.json.")
    sub = ap.add_subparsers(dest="cmd")

    b = sub.add_parser("build", help="build the final PDF (default) or DOCX")
    b.add_argument("--manifest", required=True, help="path to manifest.json")
    b.add_argument("--format", choices=("pdf", "docx"), default=None,
                   help="output format (default: pdf; manifest may set it too)")
    b.add_argument("--lang", default=None,
                   help="document language code, default es (Spanish)")
    b.add_argument("--output", default=None,
                   help="output file name without extension (default: manifest output/title)")

    t = sub.add_parser("transcript", help="convert .vtt/.srt subtitles to timestamped text")
    t.add_argument("vtt", help="subtitle file")
    t.add_argument("--out", default=None, help="write to file instead of stdout")

    v = sub.add_parser("verify", help="report size/pages/images of a generated document")
    v.add_argument("file", help="path to the .pdf or .docx")

    c = sub.add_parser("cleanup", help="delete a scratch directory (or old leftovers)")
    c.add_argument("path", nargs="?", default=None,
                   help="scratch directory to delete (omitted with --stale)")
    c.add_argument("--stale", action="store_true",
                   help="sweep old youtube-to-doc scratch dirs in the temp folder")
    c.add_argument("--days", type=float, default=1.0,
                   help="with --stale: only dirs untouched for N days (default 1)")
    c.add_argument("--dry-run", action="store_true", help="list without deleting")
    c.add_argument("--force", action="store_true",
                   help="delete even outside the temp folder / unmarked dirs")

    args = ap.parse_args()
    if args.cmd == "build":
        cmd_build(args)
    elif args.cmd == "transcript":
        cmd_transcript(args)
    elif args.cmd == "verify":
        cmd_verify(args)
    elif args.cmd == "cleanup":
        cmd_cleanup(args)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()

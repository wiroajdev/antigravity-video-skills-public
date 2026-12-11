---
name: html-doc-toc
description: >-
  Create textbook/course-style HTML documentation with a sticky left-sidebar
  Table of Contents (สารบัญ), auto-highlighted sections on scroll
  (IntersectionObserver), Anuphan & IBM Plex Mono typography, gold-accented
  blockquotes and tables, KaTeX math support, and a floating Dark/Light theme
  toggle button ("โหมดสี"), modeled after C:\HTML Docs\ICT_CandleWick_Specification.html.
  Use this skill whenever the user asks to create an HTML doc, course/textbook HTML,
  technical specification HTML, or an HTML document with a Table of Contents (สารบัญ).
---

# Textbook / Course HTML Document with Table of Contents (`html-doc-toc`)

Generate clean, readable, textbook-style HTML documentation featuring a sticky left-hand Table of Contents (`CONTENTS` / สารบัญ), automatic scroll-spy highlighting, responsive tables, KaTeX math support, and a floating Dark/Light theme switch button (`โหมดสี`), following the exact design of `C:\HTML Docs\ICT_CandleWick_Specification.html`.

---

## When to Use This Skill
Activate this skill whenever the user requests:
- An **HTML doc / HTML documentation** in a textbook, study guide, or technical specification style (แบบเรียน / คู่มือ)
- An **HTML document with a Table of Contents (แบบมีสารบัญ / TOC sidebar)**
- Converting a Markdown (`.md`) specification or lesson into a formatted `.html` document

---

## Reference Gold-Standard File
- **Canonical Reference:** `C:\HTML Docs\ICT_CandleWick_Specification.html`
- **Local Template & Assets:**
  - [template.html](./resources/template.html) — Complete HTML skeleton with CSS, TOC `<nav>`, `<article>`, `#tt` theme button, and scroll-spy `<script>`
  - [build_html_doc.py](./scripts/build_html_doc.py) — Helper script to convert Markdown or structured HTML into a standalone `.html` file with offline KaTeX CSS and auto-generated TOC

---

## Core Design & Structural Specifications

### 1. Typography & Fonts
Include Google Fonts for Thai/English textbook readability and monospace code:
```html
<link href="https://fonts.googleapis.com/css2?family=Anuphan:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
```
- **Body Font:** `'Anuphan', 'Noto Sans Thai', system-ui, sans-serif` (`font-size: 16.5px`, `line-height: 1.8`)
- **Code & TOC Header Font:** `'IBM Plex Mono', monospace`

### 2. Color Palette & Theme Variables (Light & Dark Mode Support)
Use the exact CSS custom properties from the reference document. To satisfy the workspace's Dark Mode default policy while keeping the interactive toggle (`#tt`), set `data-theme="dark"` on `<html>` by default (or allow toggling via `#tt`):
```css
:root{--bg:#f6f6f8;--card:#fff;--ink:#16171b;--muted:#5d6068;--line:#e3e3e8;--gold:#b8923c;--gold-l:#f6edd3;--code:#f0f0f3;--q:#fbf6e6}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f1013;--card:#18191e;--ink:#ececf0;--muted:#9a9ca6;--line:#2b2d35;--gold:#d9b560;--gold-l:#2a2415;--code:#23242b;--q:#221e12}}
:root[data-theme=dark]{--bg:#0f1013;--card:#18191e;--ink:#ececf0;--muted:#9a9ca6;--line:#2b2d35;--gold:#d9b560;--gold-l:#2a2415;--code:#23242b;--q:#221e12}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:'Anuphan','Noto Sans Thai',system-ui,sans-serif;line-height:1.8;font-size:16.5px}
.wrap{max-width:1200px;margin:0 auto;padding:28px 18px 80px;display:grid;grid-template-columns:250px minmax(0,1fr);gap:36px}
nav{position:sticky;top:18px;align-self:start;max-height:calc(100vh - 36px);overflow:auto;font-size:13.5px;line-height:1.45}
nav b{display:block;font-family:'IBM Plex Mono',monospace;font-size:11.5px;letter-spacing:.14em;color:var(--gold);margin-bottom:8px}
nav a{display:block;padding:6px 10px;border-left:2px solid var(--line);color:var(--muted);text-decoration:none}
nav a.l3{padding-left:22px;font-size:12.5px}
nav a:hover,nav a.on{border-color:var(--gold);color:var(--ink);background:var(--gold-l)}
@media(max-width:980px){.wrap{grid-template-columns:1fr}nav{display:none}}
article{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:clamp(20px,4vw,48px);min-width:0}
h1{font-size:clamp(26px,4.2vw,38px);line-height:1.3;margin:0 0 14px;font-weight:700}
h2{font-size:clamp(21px,3vw,27px);margin:2em 0 .5em;padding-top:1em;border-top:1px solid var(--line);font-weight:600;scroll-margin-top:16px}
h3{font-size:19px;margin:1.6em 0 .4em;color:var(--gold);font-weight:600;scroll-margin-top:16px}
h1+blockquote{margin-top:0}
blockquote{margin:1em 0;padding:12px 18px;background:var(--q);border-left:4px solid var(--gold);border-radius:0 12px 12px 0}
blockquote p{margin:.3em 0}
hr{border:0;border-top:1px solid var(--line);margin:1.8em 0}
hr+h2{border-top:0;padding-top:0}
code{font-family:'IBM Plex Mono',monospace;font-size:.88em;background:var(--code);padding:1px 6px;border-radius:6px;word-break:break-word}
pre{background:var(--code);border:1px solid var(--line);border-radius:12px;padding:14px 18px;overflow-x:auto;font-family:'IBM Plex Mono',monospace;font-size:14px;line-height:1.6}
pre code{background:none;padding:0}
ul,ol{padding-left:1.4em}li{margin:.35em 0}
.tw{overflow-x:auto;margin:1.2em 0;border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:15px;min-width:640px}
th,td{border-bottom:1px solid var(--line);border-right:1px solid var(--line);padding:10px 12px;vertical-align:top;text-align:left}
th:last-child,td:last-child{border-right:0}tr:last-child td{border-bottom:0}
th{background:var(--gold-l);font-weight:600}
.katex-display{margin:.9em 0;overflow-x:auto;overflow-y:hidden}
.katex{font-size:1.08em}
#tt{position:fixed;right:16px;bottom:16px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:99px;padding:8px 14px;font:inherit;font-size:13px;cursor:pointer}
@media print{nav,#tt{display:none}.wrap{display:block}article{border:0;padding:0}}
```

### 3. HTML Layout & Table of Contents (`<nav>`) Pattern
- Wrap the entire page in `<div class="wrap">`.
- Place `<nav>` as the first child of `.wrap`:
  - Start with `<b>CONTENTS</b>` (or `<b>CONTENTS • สารบัญ</b>`).
  - Every `<h2>` in `<article>` gets a unique `id="s1"`, `id="s2"`, etc., and a corresponding `<a class="l2" href="#s1">...</a>` inside `<nav>`.
  - Every `<h3>` in `<article>` gets a unique `id="s6"`, etc., and an indented `<a class="l3" href="#s6">...</a>` inside `<nav>`.
- Place `<article>` as the second child of `.wrap`, starting with `<h1>` and a summary `<blockquote>`.

### 4. Interactive Scroll-Spy & Theme Toggle Script
Always include the floating button and script right before `</body>`:
```html
<button id="tt" type="button">โหมดสี</button>
<script>
document.querySelectorAll('article table').forEach(t=>{const d=document.createElement('div');d.className='tw';t.parentNode.insertBefore(d,t);d.appendChild(t)});
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(l=>l.classList.toggle('on',l.getAttribute('href')==='#'+e.target.id))}),{rootMargin:'-20% 0px -70% 0px'});
document.querySelectorAll('article h2,article h3').forEach(h=>io.observe(h));
document.getElementById('tt').onclick=()=>{const r=document.documentElement;const dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=dark?'light':'dark'};
</script>
```

---

## Step-by-Step Workflow

1. **Prepare Content:**
   - Structure the lesson, textbook, or specification into clear `<h1>` (document title), `<blockquote>` (metadata / golden rule callout), `<h2>` (main sections), and `<h3>` (subsections).
   - Use tables (`<table>`) for comparisons/checklists and `<blockquote>` for key takeaways.
2. **Generate via Script or Template:**
   - **Option A (Automated from Markdown):** Run the bundled converter script:
     ```powershell
     python "%USERPROFILE%\.gemini\config\skills\html-doc-toc\scripts\build_html_doc.py" "<input.md>" "<output.html>"
     ```
     This script automatically parses headings (`##`, `###`), builds the `<nav><b>CONTENTS</b>...` sidebar with `.l2` and `.l3` links, embeds the offline KaTeX CSS from `C:\HTML Docs\ICT_CandleWick_Specification.html`, formats tables/blockquotes/math, and outputs a self-contained HTML file.
   - **Option B (Direct HTML Authoring):** Copy the structure from [template.html](./resources/template.html) and populate `<nav>` and `<article>`.
3. **Verify Output:**
   - Confirm that every `<nav a>` `href="#sX"` matches an `<h2 id="sX">` or `<h3 id="sX">` inside `<article>`.
   - Confirm the file opens cleanly in both Dark and Light modes via `#tt`.

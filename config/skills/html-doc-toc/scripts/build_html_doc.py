import html
import os
import re
import sys

REFERENCE_HTML = r"C:\HTML Docs\ICT_CandleWick_Specification.html"

THEME_CSS = """<style>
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
</style>"""

FOOTER_SCRIPT = """<button id="tt" type="button">โหมดสี</button>
<script>
document.querySelectorAll('article table').forEach(t=>{const d=document.createElement('div');d.className='tw';t.parentNode.insertBefore(d,t);d.appendChild(t)});
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(l=>l.classList.toggle('on',l.getAttribute('href')==='#'+e.target.id))}),{rootMargin:'-20% 0px -70% 0px'});
document.querySelectorAll('article h2,article h3').forEach(h=>io.observe(h));
document.getElementById('tt').onclick=()=>{const r=document.documentElement;const dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=dark?'light':'dark'};
</script>"""


def get_katex_style_block():
    if os.path.exists(REFERENCE_HTML):
        try:
            with open(REFERENCE_HTML, "r", encoding="utf-8") as f:
                content = f.read()
            m = re.search(r"(<style>@font-face\{font-display:block;font-family:KaTeX_.*?</style>)", content, re.DOTALL)
            if m:
                return m.group(1)
        except Exception:
            pass
    return '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">'


def format_inline(text):
    # Preserve <br> tags
    text = text.replace("<br>", "___BR___").replace("<br/>", "___BR___").replace("<br />", "___BR___")

    # Extract inline code spans first
    code_Blocks = []
    def repl_code(m):
        code_Blocks.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"___CODE_{len(code_Blocks)-1}___"

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # Display math $$...$$
    def repl_dmath(m):
        expr = m.group(1).strip()
        expr = expr.replace(r"\text", "").replace(r"\times", "×").replace(r"\ge", "≥").replace(r"\le", "≤").replace(r"\rightarrow", "→").replace(r"\pm", "±")
        expr = re.sub(r"\{([^}]*)\}", r"\1", expr)
        return f'<span class="katex-display"><span class="katex">{html.escape(expr)}</span></span>'

    text = re.sub(r"\$\$(.+?)\$\$", repl_dmath, text)

    # Inline math $...$
    def repl_imath(m):
        expr = m.group(1).strip()
        expr = expr.replace(r"\text", "").replace(r"\times", "×").replace(r"\ge", "≥").replace(r"\le", "≤").replace(r"\rightarrow", "→").replace(r"\pm", "±").replace(r"\%", "%")
        expr = re.sub(r"\{([^}]*)\}", r"\1", expr)
        return f'<span class="katex">{html.escape(expr)}</span>'

    text = re.sub(r"\$([^\$]+)\$", repl_imath, text)

    text = html.escape(text, quote=False)
    # Restore katex spans
    text = text.replace("&lt;span class=&quot;katex", '<span class="katex').replace("&quot;&gt;", '">').replace("&lt;/span&gt;", "</span>")

    # Bold & Italic
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)

    # Restore code & <br>
    for idx, c in enumerate(code_Blocks):
        text = text.replace(f"___CODE_{idx}___", c)
    text = text.replace("___BR___", "<br>")
    return text


def convert_markdown_to_html_doc(md_text):
    lines = md_text.splitlines()
    toc_items = []
    article_parts = []
    doc_title = "Technical Specification"
    sec_counter = 0

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal Rule
        if re.match(r"^---+$", stripped):
            article_parts.append("<hr />")
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if m_h:
            level = len(m_h.group(1))
            raw_title = m_h.group(2).strip()
            clean_title = re.sub(r"[`*_]", "", raw_title)
            if level == 1:
                doc_title = clean_title
                article_parts.append(f'<h1 id="s0">{format_inline(raw_title)}</h1>')
            elif level == 2:
                sec_counter += 1
                sid = f"s{sec_counter}"
                toc_items.append((2, sid, html.escape(clean_title)))
                article_parts.append(f'<h2 id="{sid}">{format_inline(raw_title)}</h2>')
            elif level == 3:
                sec_counter += 1
                sid = f"s{sec_counter}"
                toc_items.append((3, sid, html.escape(clean_title)))
                article_parts.append(f'<h3 id="{sid}">{format_inline(raw_title)}</h3>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            bq_html = "<br />\n".join(format_inline(b) for b in bq_lines if b)
            article_parts.append(f"<blockquote>\n<p>{bq_html}</p>\n</blockquote>")
            continue

        # Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:|-]+\|[\s:|-]+$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip header and separator
            rows = []
            while i < n and "|" in lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            tbl = ["<table>", "<thead>", "<tr>"]
            for h in headers:
                tbl.append(f'<th style="text-align:left">{format_inline(h)}</th>')
            tbl.extend(["</tr>", "</thead>", "<tbody>"])
            for r in rows:
                tbl.append("<tr>")
                for c in r:
                    tbl.append(f'<td style="text-align:left">{format_inline(c)}</td>')
                tbl.append("</tr>")
            tbl.extend(["</tbody>", "</table>"])
            article_parts.append("\n".join(tbl))
            continue

        # Fenced Code Block
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            article_parts.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Lists (Unordered / Ordered)
        if re.match(r"^([-*•]|\d+\.)\s+", stripped):
            is_ol = bool(re.match(r"^\d+\.\s+", stripped))
            tag = "ol" if is_ol else "ul"
            list_html = [f"<{tag}>"]
            while i < n and (re.match(r"^\s*([-*•]|\d+\.)\s+", lines[i]) or (lines[i].startswith("  ") and lines[i].strip())):
                cur = lines[i].strip()
                cur_clean = re.sub(r"^([-*•]|\d+\.)\s+", "", cur)
                list_html.append(f"<li>{format_inline(cur_clean)}</li>")
                i += 1
            list_html.append(f"</{tag}>")
            article_parts.append("\n".join(list_html))
            continue

        # Paragraph
        p_lines = []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,3}\s+|---+$|>\s*|\|.*\|$|```|([-*•]|\d+\.)\s+)", lines[i].strip()):
            p_lines.append(lines[i].strip())
            i += 1
        article_parts.append(f"<p>{format_inline(' '.join(p_lines))}</p>")

    nav_links = "".join(f'<a class="l{lvl}" href="#{sid}">{title}</a>' for lvl, sid, title in toc_items)
    katex_block = get_katex_style_block()

    full_html = f"""<!doctype html>
<html lang="th"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(doc_title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Anuphan:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
{katex_block}
{THEME_CSS}</head><body>
<div class="wrap">
<nav><b>CONTENTS</b>{nav_links}</nav>
<article>{chr(10).join(article_parts)}
</article>
</div>
{FOOTER_SCRIPT}</body></html>"""
    return full_html


def main():
    if len(sys.argv) < 3:
        print("Usage: python build_html_doc.py <input.md> <output.html>")
        sys.exit(1)
    in_md = sys.argv[1]
    out_html = sys.argv[2]
    with open(in_md, "r", encoding="utf-8") as f:
        md_content = f.read()
    html_out = convert_markdown_to_html_doc(md_content)
    os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"[OK] Generated HTML Doc with TOC: {out_html} ({len(html_out):,} bytes)")


if __name__ == "__main__":
    main()

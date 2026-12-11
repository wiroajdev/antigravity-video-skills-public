#!/usr/bin/env python3
"""
Thai Google Fonts Catalog & 6 Signature Text Style Presets Renderer
Part of video-pro-toolkit — shared across all video production skills.

Usage:
  python font_catalog.py --list
  python font_catalog.py --search พู่กัน
  python font_catalog.py --category brush_handwriting --preview-out ./brush_fonts.png
  python font_catalog.py --preview-presets --preview-out ./presets_preview.png
  python font_catalog.py --preview-fonts "Sriracha,Mitr,Chakra Petch,Pattaya" --preview-out ./custom_preview.png
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_PATH = SCRIPT_DIR.parent / "data" / "thai_google_fonts.json"


def load_catalog() -> Dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def build_google_fonts_url(specs: List[str]) -> str:
    uniq = list(dict.fromkeys(specs))
    params = "&".join(f"family={s}" for s in uniq)
    return f"https://fonts.googleapis.com/css2?{params}&display=swap"


def render_html_to_png(html: str, out_path: Path, width: int = 1280, height: int = 1600) -> Path:
    from playwright.sync_api import sync_playwright

    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html)
        html_path = Path(tf.name)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height, "device_scale_factor": 1})
            page.goto(html_path.as_uri(), wait_until="networkidle", timeout=30000)
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(450)
            page.screenshot(path=str(out_path), full_page=True)
            browser.close()
    finally:
        html_path.unlink(missing_ok=True)
    return out_path


def render_presets_gallery(catalog: Dict, out_path: Path) -> Path:
    specs = ["IBM+Plex+Mono:wght@600;700", "Kanit:wght@500;700;800"]
    for pr in catalog["presets"]:
        specs.extend(pr.get("google_specs", []))
    gf_url = build_google_fonts_url(specs)

    html = f"""<!doctype html>
<html lang="th">
<head>
  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{gf_url}" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1280px;
      background: #0B0D14;
      color: #F8FAFC;
      font-family: 'Kanit', sans-serif;
      padding: 44px 48px 54px;
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      margin-bottom: 34px;
      border-bottom: 1px solid rgba(255,255,255,0.12);
      padding-bottom: 22px;
    }}
    .header h1 {{
      font-size: 40px;
      font-weight: 800;
      letter-spacing: 0.01em;
    }}
    .header h1 span {{ color: #22D3EE; }}
    .header p {{
      font-size: 20px;
      color: #94A3B8;
      margin-top: 4px;
    }}
    .badge-count {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 18px;
      font-weight: 700;
      color: #22D3EE;
      background: rgba(34, 211, 238, 0.12);
      border: 1.5px solid rgba(34, 211, 238, 0.45);
      padding: 10px 20px;
      border-radius: 999px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 28px;
    }}
    .card {{
      border-radius: 24px;
      overflow: hidden;
      background: #131722;
      border: 1.5px solid rgba(255,255,255,0.10);
      box-shadow: 0 18px 42px rgba(0,0,0,0.45);
      display: flex;
      flex-direction: column;
    }}
    .stage {{
      height: 290px;
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 24px;
      overflow: hidden;
    }}
    .meta {{
      padding: 18px 24px 22px;
      background: #10131C;
      border-top: 1px solid rgba(255,255,255,0.08);
    }}
    .meta-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;
    }}
    .meta-title {{
      font-size: 22px;
      font-weight: 700;
      color: #FFFFFF;
    }}
    .meta-id {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 14px;
      color: #22D3EE;
      background: rgba(34,211,238,0.10);
      padding: 4px 10px;
      border-radius: 8px;
    }}
    .meta-desc {{
      font-size: 16px;
      color: #94A3B8;
      line-height: 1.4;
    }}

    /* === STYLE 1: CLEAN TECH === */
    .st-1 {{
      background: radial-gradient(circle at 50% 35%, #162436, #080B12);
    }}
    .st-1 .l1 {{
      font-family: 'Kanit', sans-serif;
      font-size: 52px;
      font-weight: 800;
      color: #FFFFFF;
      text-shadow: 0 8px 26px rgba(0,0,0,0.65);
    }}
    .st-1 .l1 span {{ color: #22D3EE; }}
    .st-1 .l2 {{
      font-family: 'Kanit', sans-serif;
      font-size: 26px;
      font-weight: 500;
      color: #CBD5E1;
      margin-top: 6px;
    }}

    /* === STYLE 2: CREATOR CONDENSED + WHITE PILL === */
    .st-2 {{
      background: linear-gradient(155deg, #27272A, #18181B);
    }}
    .st-2 .top-row {{
      display: flex;
      align-items: baseline;
      gap: 14px;
    }}
    .st-2 .num {{
      font-family: 'Oswald', sans-serif;
      font-size: 74px;
      font-weight: 700;
      color: #FACC15;
      line-height: 1;
      text-shadow: 0 6px 18px rgba(0,0,0,0.45);
    }}
    .st-2 .title {{
      font-family: 'Oswald', 'Anuphan', sans-serif;
      font-size: 52px;
      font-weight: 700;
      color: #FFFFFF;
      letter-spacing: -0.01em;
    }}
    .st-2 .pill {{
      margin-top: 26px;
      background: #FFFFFF;
      color: #0F172A;
      font-family: 'Anuphan', sans-serif;
      font-size: 30px;
      font-weight: 700;
      padding: 10px 28px;
      border-radius: 16px;
      box-shadow: 0 10px 26px rgba(0,0,0,0.38);
    }}

    /* === STYLE 3: VIRAL NEWS DOUBLE STROKE === */
    .st-3 {{
      background: linear-gradient(160deg, #1F242D, #111318);
    }}
    .stroke-wrap {{
      position: relative;
      display: inline-block;
      font-family: 'Mitr', sans-serif;
      font-weight: 700;
      line-height: 1.28;
      text-align: center;
    }}
    .st-3 .row1 {{ font-size: 46px; }}
    .st-3 .row2 {{ font-size: 46px; margin-top: 4px; }}
    .ds-outer {{
      position: absolute;
      inset: 0;
      -webkit-text-stroke: 20px transparent;
      background: linear-gradient(180deg, #FDE047 0%, #F97316 55%, #DC2626 100%);
      -webkit-background-clip: text;
      color: transparent;
      filter: drop-shadow(0 6px 14px rgba(0,0,0,0.75));
    }}
    .ds-mid {{
      position: absolute;
      inset: 0;
      -webkit-text-stroke: 10px #111111;
      color: #111111;
    }}
    .ds-inner {{
      position: relative;
      color: #FFFFFF;
    }}

    /* === STYLE 4: SPORTS IMPACT NEON GLOW === */
    .st-4 {{
      background: linear-gradient(180deg, #1E2923 0%, #101713 100%);
    }}
    .st-4 .l1 {{
      font-family: 'K2D', 'Chakra Petch', sans-serif;
      font-size: 62px;
      font-weight: 800;
      color: #FFFFFF;
      text-shadow: 0 0 18px rgba(255,255,255,0.55), 0 6px 18px rgba(0,0,0,0.85);
      line-height: 1.1;
    }}
    .st-4 .l2 {{
      font-family: 'Chakra Petch', 'K2D', sans-serif;
      font-size: 54px;
      font-weight: 700;
      color: #FF1E1E;
      text-shadow: 0 0 12px rgba(255, 30, 30, 0.95), 0 0 28px rgba(220, 38, 38, 0.85), 0 4px 12px rgba(0,0,0,0.9);
      margin-top: 8px;
      line-height: 1.15;
    }}

    /* === STYLE 5: VARIETY BOLD + BRUSH DRAMATIC === */
    .st-5 {{
      background: linear-gradient(180deg, #4B2323 0%, #B91C1C 100%);
    }}
    .st-5 .l1 {{
      font-family: 'Mitr', sans-serif;
      font-size: 48px;
      font-weight: 700;
      color: #FFFFFF;
      text-shadow: 0 5px 16px rgba(0,0,0,0.45);
    }}
    .st-5 .l2 {{
      font-family: 'Sriracha', cursive;
      font-size: 56px;
      color: #FFFFFF;
      margin-top: 10px;
      transform: rotate(-3deg);
      text-shadow: 0 6px 18px rgba(0,0,0,0.42);
    }}

    /* === STYLE 6: EDITORIAL DOCUMENTARY SERIF === */
    .st-6 {{
      background: radial-gradient(circle at 50% 40%, #1C1917, #09090B);
    }}
    .st-6 .l1 {{
      font-family: 'Noto Serif Thai', serif;
      font-size: 46px;
      font-weight: 700;
      color: #FAF5EB;
      letter-spacing: 0.02em;
    }}
    .st-6 .rule {{
      width: 110px;
      height: 2px;
      background: #D4AF37;
      margin: 18px 0 14px;
    }}
    .st-6 .l2 {{
      font-family: 'Anuphan', sans-serif;
      font-size: 20px;
      font-weight: 600;
      color: #D4AF37;
      letter-spacing: 0.24em;
    }}
    /* === STYLE 7: BUSINESS TRI-COLOR HOOK === */
    .st-7 {{
      background: #0B0D0F;
    }}
    .st-7 .t-gold {{
      font-family: 'Prompt', sans-serif;
      font-size: 46px;
      font-weight: 700;
      color: #F5D042;
      line-height: 1.2;
    }}
    .st-7 .t-mid {{
      font-family: 'Prompt', sans-serif;
      font-size: 44px;
      font-weight: 600;
      color: #FFFFFF;
      line-height: 1.22;
      margin-top: 4px;
    }}
    .st-7 .t-mid span {{
      color: #EF4444;
      font-weight: 700;
    }}
    .st-7 .t-sub {{
      font-family: 'Prompt', sans-serif;
      font-size: 36px;
      font-weight: 600;
      color: #FFFFFF;
      line-height: 1.25;
      margin-top: 4px;
    }}
    /* === STYLE 8: E-COMMERCE RIBBON STICKER === */
    .st-8 {{
      background: radial-gradient(circle at 50% 40%, #1F2E22, #0F1711);
      gap: 10px;
    }}
    .st-8 .stk-wrap {{
      position: relative;
      display: inline-block;
      font-family: 'Kanit', sans-serif;
      font-size: 54px;
      font-weight: 900;
      font-style: italic;
      line-height: 1.1;
      transform: rotate(-2.5deg);
    }}
    .st-8 .stk-white {{
      position: absolute; inset: 0;
      -webkit-text-stroke: 18px #FFFFFF;
      color: #FFFFFF;
      filter: drop-shadow(0 6px 12px rgba(0,0,0,0.65));
    }}
    .st-8 .stk-dark {{
      position: absolute; inset: 0;
      -webkit-text-stroke: 9px #111827;
      color: #111827;
    }}
    .st-8 .stk-fill {{
      position: relative;
      color: #FDE047;
    }}
    .st-8 .ribbon {{
      display: inline-block;
      background: linear-gradient(90deg, #DC2626, #EF4444);
      color: #FFFFFF;
      font-family: 'Prompt', sans-serif;
      font-size: 28px;
      font-weight: 800;
      font-style: italic;
      padding: 6px 26px;
      border-radius: 12px;
      border: 3px solid #FFFFFF;
      transform: rotate(-2deg);
      box-shadow: 0 8px 18px rgba(0,0,0,0.45);
    }}
    .st-8 .pills {{
      display: flex; gap: 10px; margin-top: 4px;
    }}
    .st-8 .cpill {{
      background: #15803D;
      color: #FFFFFF;
      font-family: 'Prompt', sans-serif;
      font-size: 18px;
      font-weight: 700;
      padding: 5px 14px;
      border-radius: 999px;
      border: 2px solid #FFFFFF;
      box-shadow: 0 4px 10px rgba(0,0,0,0.35);
    }}
    .st-8 .cpill.y {{
      background: #FACC15;
      color: #111827;
    }}
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h1><span>8 สไตล์ข้อความสำเร็จรูป</span> (Font × Effect Presets)</h1>
      <p>เลือกใช้ได้ทุกสกิลวิดีโอ และสลับคู่กับคลังฟอนต์ไทย Google Fonts อีก 32+ ตระกูลได้อิสระ</p>
    </div>
    <div class="badge-count">32+ THAI FONTS × 8 EFFECTS</div>
  </div>

  <div class="grid">
    <div class="card">
      <div class="stage st-1">
        <div class="l1">จอ <span>AMOLED 90Hz</span></div>
        <div class="l2">บางแค่ 8.9mm สเปกจัดเต็ม</div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">1. คลีนเทคพรีเมียม</div><div class="meta-id">clean_tech</div></div>
        <div class="meta-desc">Font: Kanit + IBM Plex Mono • Effect: คลีนคมชัดสไตล์รีวิวแกดเจ็ต</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-2">
        <div class="top-row"><span class="num">#2</span><span class="title">Wispr Shortcut</span></div>
        <div class="pill">ฟีเจอร์ลับที่ต้องรู้!</div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">2. ครีเอเตอร์ตัวสูง + ซับกล่องขาว</div><div class="meta-id">creator_condensed</div></div>
        <div class="meta-desc">Font: Oswald + Anuphan • Effect: ตัวเลขเหลืองใหญ่ + กล่องขาวมุมมน</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-3">
        <div class="stroke-wrap row1">
          <span class="ds-outer">"มือถือ AI ไซส์การ์ด"</span>
          <span class="ds-mid">"มือถือ AI ไซส์การ์ด"</span>
          <span class="ds-inner">"มือถือ AI ไซส์การ์ด"</span>
        </div>
        <div class="stroke-wrap row2">
          <span class="ds-outer">พลิกกล้องได้ 180 องศา!</span>
          <span class="ds-mid">พลิกกล้องได้ 180 องศา!</span>
          <span class="ds-inner">พลิกกล้องได้ 180 องศา!</span>
        </div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">3. ข่าวไวรัลขอบซ้อน 2 ชั้น</div><div class="meta-id">viral_double_stroke</div></div>
        <div class="meta-desc">Font: Mitr Bold • Effect: ขอบดำชั้นใน + ขอบนอกไล่สีเหลือง-ส้ม-แดง</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-4">
        <div class="l1">ฟุตบอลไทย</div>
        <div class="l2">พัฒนาไม่ได้!</div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">4. พาดหัวกระแทกใจ + แสงนีออน</div><div class="meta-id">sports_impact_glow</div></div>
        <div class="meta-desc">Font: K2D + Chakra Petch • Effect: ตัวหนาคม + เรืองแสงนีออนแดงจัด</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-5">
        <div class="l1">ตอนนี้เราเป็นพระเอก</div>
        <div class="l2">ทีวีพูล สเปเชียล</div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">5. วาไรตี้ + ลายมือพู่กันดราม่า</div><div class="meta-id">brush_dramatic</div></div>
        <div class="meta-desc">Font: Mitr + Sriracha • Effect: หัวข้อหนาคู่ลายมือพู่กัน + เงาฟุ้งแดง</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-6">
        <div class="l1">ความลับเบื้องหลังดีไซน์</div>
        <div class="rule"></div>
        <div class="l2">THE CARD-SIZED AI ERA</div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">6. สารคดี / นิตยสารเรียบหรู</div><div class="meta-id">editorial_serif</div></div>
        <div class="meta-desc">Font: Noto Serif Thai + Anuphan • Effect: มีเชิงเรียบหรู + เส้นทอง</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-7">
        <div class="t-gold">วิธีขาย "อะไรก็ได้"</div>
        <div class="t-mid">ให้กับ <span>ใครก็ได้</span></div>
        <div class="t-sub">(คอร์สการขายฉบับเต็ม)</div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">7. พาดหัว 3 สีสไตล์ธุรกิจ/คอร์ส</div><div class="meta-id">business_tricolor_hook</div></div>
        <div class="meta-desc">Font: Prompt / Anuphan • Effect: เหลืองทอง + ขาว + แดงสด บนพื้นดำด้าน สไตล์คลิปสอน/ธุรกิจ</div>
      </div>
    </div>

    <div class="card">
      <div class="stage st-8">
        <div class="stk-wrap">
          <span class="stk-white">ลวดตาข่ายถัก</span>
          <span class="stk-dark">ลวดตาข่ายถัก</span>
          <span class="stk-fill">ลวดตาข่ายถัก</span>
        </div>
        <div class="ribbon">ทำรั้วคอกสัตว์ได้!</div>
        <div class="pills">
          <div class="cpill">• แข็งแรง ทนทาน</div>
          <div class="cpill y">• โทนสีปรับอัตโนมัติ 6 แบบ</div>
        </div>
      </div>
      <div class="meta">
        <div class="meta-top"><div class="meta-title">8. ป้ายขายของริบบิ้นหลากสี</div><div class="meta-id">ecommerce_ribbon_sticker</div></div>
        <div class="meta-desc">Font: Kanit / Prompt Italic • Effect: ขอบสติกเกอร์ + แถบริบบิ้นเอียง (Auto 6 โทนสีตามธีมคลิป)</div>
      </div>
    </div>
  </div>
</body>
</html>"""
    return render_html_to_png(html, out_path, width=1280, height=1400)


def render_fonts_specimen(fonts: List[Dict], title: str, out_path: Path) -> Path:
    specs = ["IBM+Plex+Mono:wght@600", "Kanit:wght@600;700"] + [f["google_spec"] for f in fonts]
    gf_url = build_google_fonts_url(specs)
    rows_html = []
    for f in fonts:
        fname = f["name"]
        cat = f["category"]
        moods = ", ".join(f.get("mood", [])[:4])
        rows_html.append(f"""
        <div class="font-row">
          <div class="font-meta">
            <div class="font-name">{fname}</div>
            <div class="font-tag">{cat} • {moods}</div>
          </div>
          <div class="font-sample" style="font-family: '{fname}', sans-serif;">
            รีวิวมือถือ AI ไซส์การ์ด พลิกกล้องได้ 180° — ฿14,839
          </div>
        </div>""")
    html = f"""<!doctype html>
<html lang="th">
<head>
  <meta charset="UTF-8" />
  <link href="{gf_url}" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ width: 1200px; background: #0B0D14; color: #F8FAFC; font-family: 'Kanit', sans-serif; padding: 38px 44px; }}
    h1 {{ font-size: 34px; margin-bottom: 22px; color: #22D3EE; }}
    .font-row {{ display: flex; flex-direction: column; gap: 6px; padding: 18px 22px; margin-bottom: 14px; border-radius: 16px; background: #141824; border: 1px solid rgba(255,255,255,0.08); }}
    .font-meta {{ display: flex; justify-content: space-between; align-items: center; }}
    .font-name {{ font-family: 'IBM Plex Mono', monospace; font-size: 18px; color: #FACC15; font-weight: 600; }}
    .font-tag {{ font-size: 14px; color: #94A3B8; }}
    .font-sample {{ font-size: 34px; font-weight: 700; color: #FFFFFF; line-height: 1.3; }}
    /* === STYLE 7: BUSINESS TRI-COLOR HOOK === */
    .st-7 {{
      background: #0B0D0F;
    }}
    .st-7 .t-gold {{
      font-family: 'Prompt', sans-serif;
      font-size: 46px;
      font-weight: 700;
      color: #F5D042;
      line-height: 1.2;
    }}
    .st-7 .t-mid {{
      font-family: 'Prompt', sans-serif;
      font-size: 44px;
      font-weight: 600;
      color: #FFFFFF;
      line-height: 1.22;
      margin-top: 4px;
    }}
    .st-7 .t-mid span {{
      color: #EF4444;
      font-weight: 700;
    }}
    .st-7 .t-sub {{
      font-family: 'Prompt', sans-serif;
      font-size: 36px;
      font-weight: 600;
      color: #FFFFFF;
      line-height: 1.25;
      margin-top: 4px;
    }}
    /* === STYLE 8: E-COMMERCE RIBBON STICKER === */
    .st-8 {{
      background: radial-gradient(circle at 50% 40%, #1F2E22, #0F1711);
      gap: 10px;
    }}
    .st-8 .stk-wrap {{
      position: relative;
      display: inline-block;
      font-family: 'Kanit', sans-serif;
      font-size: 54px;
      font-weight: 900;
      font-style: italic;
      line-height: 1.1;
      transform: rotate(-2.5deg);
    }}
    .st-8 .stk-white {{
      position: absolute; inset: 0;
      -webkit-text-stroke: 18px #FFFFFF;
      color: #FFFFFF;
      filter: drop-shadow(0 6px 12px rgba(0,0,0,0.65));
    }}
    .st-8 .stk-dark {{
      position: absolute; inset: 0;
      -webkit-text-stroke: 9px #111827;
      color: #111827;
    }}
    .st-8 .stk-fill {{
      position: relative;
      color: #FDE047;
    }}
    .st-8 .ribbon {{
      display: inline-block;
      background: linear-gradient(90deg, #DC2626, #EF4444);
      color: #FFFFFF;
      font-family: 'Prompt', sans-serif;
      font-size: 28px;
      font-weight: 800;
      font-style: italic;
      padding: 6px 26px;
      border-radius: 12px;
      border: 3px solid #FFFFFF;
      transform: rotate(-2deg);
      box-shadow: 0 8px 18px rgba(0,0,0,0.45);
    }}
    .st-8 .pills {{
      display: flex; gap: 10px; margin-top: 4px;
    }}
    .st-8 .cpill {{
      background: #15803D;
      color: #FFFFFF;
      font-family: 'Prompt', sans-serif;
      font-size: 18px;
      font-weight: 700;
      padding: 5px 14px;
      border-radius: 999px;
      border: 2px solid #FFFFFF;
      box-shadow: 0 4px 10px rgba(0,0,0,0.35);
    }}
    .st-8 .cpill.y {{
      background: #FACC15;
      color: #111827;
    }}
  </style>
</head>
<body>
  <h1>{title} ({len(fonts)} Fonts)</h1>
  {"".join(rows_html)}
</body>
</html>"""
    return render_html_to_png(html, out_path, width=1200, height=max(600, 140 + len(fonts) * 125))


def main():
    ap = argparse.ArgumentParser(description="Thai Google Fonts Catalog & Style Preset Renderer")
    ap.add_argument("--list", action="store_true", help="List all fonts and 6 presets")
    ap.add_argument("--search", help="Search fonts by name, category, or Thai/English mood")
    ap.add_argument("--category", help="Filter fonts by category")
    ap.add_argument("--preview-presets", action="store_true", help="Render the 6 Signature Presets gallery PNG")
    ap.add_argument("--preview-fonts", help="Comma-separated font names to render specimen PNG")
    ap.add_argument("--preview-out", help="Output PNG path for preview")
    args = ap.parse_args()

    cat = load_catalog()
    fonts = cat["fonts"]

    if args.list:
        print(f"=== 6 SIGNATURE PRESETS ===")
        for p in cat["presets"]:
            print(f"  - {p['id']:20s} | {p['label_th']} (Default: {p['default_font']})")
        print(f"\n=== {len(fonts)} THAI GOOGLE FONTS ===")
        for f in fonts:
            print(f"  - {f['name']:26s} [{f['category']:17s}] {', '.join(f['mood'][:4])}")
        return 0

    if args.preview_presets:
        out = Path(args.preview_out) if args.preview_out else (DATA_PATH.parent / "presets_preview.png")
        p = render_presets_gallery(cat, out)
        print(f"PRESETS PREVIEW READY: {p}")
        return 0

    matched = fonts
    title = "Thai Google Fonts Specimen"
    if args.preview_fonts:
        wanted = {x.strip().lower() for x in args.preview_fonts.split(",") if x.strip()}
        matched = [f for f in fonts if f["name"].lower() in wanted]
        title = "Selected Thai Google Fonts"
    elif args.category:
        matched = [f for f in fonts if f["category"].lower() == args.category.lower()]
        title = f"Category: {args.category}"
    elif args.search:
        q = args.search.strip().lower()
        matched = [
            f for f in fonts
            if q in f["name"].lower() or q in f["category"].lower() or any(q in m.lower() for m in f["mood"])
        ]
        title = f"Search: {args.search}"

    if args.preview_out:
        if not matched:
            print("No matching fonts found.", file=sys.stderr)
            return 1
        p = render_fonts_specimen(matched, title, Path(args.preview_out))
        print(f"FONT SPECIMEN READY: {p}")
    else:
        for f in matched:
            print(f"  - {f['name']:26s} [{f['category']:17s}] {', '.join(f['mood'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

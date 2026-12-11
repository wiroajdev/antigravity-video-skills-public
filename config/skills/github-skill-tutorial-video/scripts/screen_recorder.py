"""Automated 16:9 HD (1280x720) Screen Recorder via Playwright + FFmpeg.
Supports 3 automated scene types matched to exact Audio-First scene durations:
  1. github_scroll  : Real GitHub/Web page smooth scroll + stylized cursor + highlight box + click ripple
  2. terminal_demo  : Crisp dark Terminal UI typing commands + progressive colored CLI output
  3. chat_ui_demo   : Clean AI Agent / Antigravity Chat UI showing prompt input, click submit, and response
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from playwright.sync_api import sync_playwright

VIEWPORT_W = 1280
VIEWPORT_H = 720

CURSOR_OVERLAY_JS = """
(accentHex) => {
  if (document.getElementById('__tut_cursor')) return;
  const style = document.createElement('style');
  style.textContent = `
    #__tut_cursor {
      position: fixed; left: 640px; top: 360px; z-index: 999999;
      pointer-events: none; transition: left 0.45s cubic-bezier(0.22,1,0.36,1), top 0.45s cubic-bezier(0.22,1,0.36,1);
      filter: drop-shadow(0 4px 8px rgba(0,0,0,0.45));
    }
    .__tut_ripple {
      position: fixed; width: 44px; height: 44px; margin-left: -22px; margin-top: -22px;
      border-radius: 50%; border: 3px solid ${accentHex}; background: ${accentHex}33;
      z-index: 999998; pointer-events: none;
      animation: __tut_pop 0.65s ease-out forwards;
    }
    @keyframes __tut_pop {
      0% { transform: scale(0.35); opacity: 1; }
      100% { transform: scale(1.65); opacity: 0; }
    }
    .__tut_hl {
      outline: 4px solid ${accentHex} !important;
      outline-offset: 6px !important;
      border-radius: 10px !important;
      background-color: ${accentHex}1A !important;
      transition: all 0.3s ease !important;
    }
  `;
  document.head.appendChild(style);
  const cur = document.createElement('div');
  cur.id = '__tut_cursor';
  cur.innerHTML = `<svg width="34" height="40" viewBox="0 0 34 40" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M3 2L3 33L11.5 25.5L17.5 37L22.5 34.5L16.5 23L27.5 23L3 2Z" fill="white" stroke="#0F172A" stroke-width="2.6" stroke-linejoin="round"/>
  </svg>`;
  document.body.appendChild(cur);

  window.__tutMove = (x, y) => {
    cur.style.left = x + 'px';
    cur.style.top = y + 'px';
  };
  window.__tutClick = (x, y) => {
    window.__tutMove(x, y);
    const r = document.createElement('div');
    r.className = '__tut_ripple';
    r.style.left = x + 'px';
    r.style.top = y + 'px';
    document.body.appendChild(r);
    setTimeout(() => r.remove(), 700);
  };
}
"""


def _webm_to_mp4(webm_path, out_mp4, target_dur):
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", webm_path,
        "-t", f"{target_dur:.3f}",
        "-vf", f"scale={VIEWPORT_W}:{VIEWPORT_H}:force_original_aspect_ratio=decrease,pad={VIEWPORT_W}:{VIEWPORT_H}:(ow-iw)/2:(oh-ih)/2,fps=30",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-an",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)


def record_github_scroll(spec, duration, out_mp4, accent_hex="#38BDF8"):
    url = spec["url"]
    scroll_px = int(spec.get("scroll_px", 1400))
    start_scroll_px = int(spec.get("start_scroll_px", 0))
    highlight_selector = spec.get("highlight_selector")
    highlight_text = spec.get("highlight_text")

    tmp_dir = tempfile.mkdtemp(prefix="pw_gh_")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(
                viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
                record_video_dir=tmp_dir,
                record_video_size={"width": VIEWPORT_W, "height": VIEWPORT_H},
                device_scale_factor=1,
            )
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(1200)
            # Clean GitHub UI slightly (hide cookie/signup banners if present)
            page.evaluate("""() => {
                document.querySelectorAll('.js-notice, .Header-old, [data-testid="signup-prompt"]').forEach(e => e.style.display='none');
            }""")
            if start_scroll_px > 0:
                page.evaluate(f"window.scrollTo(0, {start_scroll_px})")
                page.wait_for_timeout(200)

            page.evaluate(CURSOR_OVERLAY_JS, accent_hex)
            page.evaluate("window.__tutMove(920, 260)")

            # Optional highlight target
            if highlight_selector:
                page.evaluate("""(sel) => {
                    const el = document.querySelector(sel);
                    if (el) {
                        el.classList.add('__tut_hl');
                        const r = el.getBoundingClientRect();
                        window.__tutClick(Math.min(1180, r.left + r.width * 0.7), Math.max(80, Math.min(640, r.top + r.height * 0.5)));
                    }
                }""", highlight_selector)
            elif highlight_text:
                page.evaluate("""(txt) => {
                    const els = Array.from(document.querySelectorAll('h1,h2,h3,p,li,code,pre,article div'));
                    const match = els.find(e => e.innerText && e.innerText.includes(txt) && e.innerText.length < 400);
                    if (match) {
                        match.classList.add('__tut_hl');
                        const r = match.getBoundingClientRect();
                        window.__tutClick(Math.min(1180, r.left + r.width * 0.75), Math.max(80, Math.min(640, r.top + r.height * 0.5)));
                    }
                }""", highlight_text)

            # Smooth scroll over duration
            steps = max(20, int(duration * 15))
            step_ms = int((duration * 1000) / steps)
            for i in range(steps):
                frac = i / float(steps - 1)
                # Ease-in-out scroll
                eased = 0.5 - 0.5 * __import__("math").cos(__import__("math").pi * frac)
                y = int(start_scroll_px + scroll_px * eased)
                cx = int(960 - 140 * __import__("math").sin(frac * 3.14))
                cy = int(280 + 180 * frac)
                page.evaluate(f"window.scrollTo(0, {y}); window.__tutMove({cx}, {cy});")
                page.wait_for_timeout(step_ms)

            page.wait_for_timeout(400)
            video_path = page.video.path()
            ctx.close()
            browser.close()
        _webm_to_mp4(video_path, out_mp4, duration)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def record_terminal_demo(spec, duration, out_mp4, accent_hex="#38BDF8"):
    title = html.escape(spec.get("title", "Terminal — bash"))
    commands = spec.get("commands", [{"cmd": "echo 'Hello'", "output": ["Hello"]}])

    page_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {VIEWPORT_W}px; height: {VIEWPORT_H}px; overflow: hidden;
    background: linear-gradient(135deg, #0B1221 0%, #111C38 100%);
    font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
    display: flex; align-items: center; justify-content: center; padding: 34px;
  }}
  .win {{
    width: 100%; height: 100%; background: #0F172A; border-radius: 16px;
    border: 2px solid {accent_hex}66; box-shadow: 0 24px 60px rgba(0,0,0,0.65);
    display: flex; flex-direction: column; overflow: hidden;
  }}
  .bar {{
    height: 46px; background: #1E293B; display: flex; align-items: center; padding: 0 18px;
    border-bottom: 1px solid #334155; position: relative;
  }}
  .dot {{ width: 14px; height: 14px; border-radius: 50%; margin-right: 9px; }}
  .title {{
    position: absolute; left: 50%; transform: translateX(-50%);
    color: #94A3B8; font-size: 16px; font-weight: 600;
  }}
  .body {{
    flex: 1; padding: 28px 32px; font-size: 24px; line-height: 1.65;
    color: #E2E8F0; overflow: hidden;
  }}
  .prompt {{ color: #34D399; font-weight: 700; }}
  .cmd {{ color: #F8FAFC; font-weight: 700; }}
  .out {{ color: #94A3B8; font-size: 21px; padding-left: 16px; }}
  .out.ok {{ color: #38BDF8; font-weight: 600; }}
  .out.hi {{
    color: #FDE047; font-weight: 700;
    background: {accent_hex}22; border-left: 4px solid {accent_hex};
    padding: 4px 12px; margin: 6px 0; border-radius: 6px;
  }}
  .caret {{
    display: inline-block; width: 12px; height: 24px; background: {accent_hex};
    vertical-align: middle; margin-left: 4px;
  }}
</style></head>
<body>
  <div class="win">
    <div class="bar">
      <div class="dot" style="background:#FF5F56"></div>
      <div class="dot" style="background:#FFBD2E"></div>
      <div class="dot" style="background:#27C93F"></div>
      <div class="title">{title}</div>
    </div>
    <div class="body" id="term"></div>
  </div>
</body></html>"""

    tmp_dir = tempfile.mkdtemp(prefix="pw_term_")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(
                viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
                record_video_dir=tmp_dir,
                record_video_size={"width": VIEWPORT_W, "height": VIEWPORT_H},
            )
            page = ctx.new_page()
            page.set_content(page_html)
            page.evaluate(CURSOR_OVERLAY_JS, accent_hex)
            page.evaluate("window.__tutMove(1080, 560)")

            t0 = time.time()
            total_chars = sum(len(c.get("cmd", "")) for c in commands)
            total_outs = sum(len(c.get("output", [])) for c in commands)
            # Allocate ~55% of duration to typing, ~35% to output reveal, ~10% settle
            char_ms = max(18, min(65, int((duration * 0.50 * 1000) / max(1, total_chars))))
            out_ms = max(140, min(650, int((duration * 0.35 * 1000) / max(1, total_outs))))

            for c in commands:
                cmd_str = c.get("cmd", "")
                prompt_str = c.get("prompt", "$")
                page.evaluate("""(p) => {
                    const term = document.getElementById('term');
                    const old = term.querySelector('.caret');
                    if (old) old.remove();
                    const row = document.createElement('div');
                    row.innerHTML = `<span class="prompt">${p} </span><span class="cmd"></span><span class="caret"></span>`;
                    term.appendChild(row);
                }""", prompt_str)
                for ch in cmd_str:
                    page.evaluate("""(ch) => {
                        const cmds = document.querySelectorAll('.cmd');
                        cmds[cmds.length - 1].textContent += ch;
                    }""", ch)
                    page.wait_for_timeout(char_ms)
                page.wait_for_timeout(180)

                for line in c.get("output", []):
                    cls = "out"
                    text = line
                    if isinstance(line, dict):
                        text = line.get("text", "")
                        cls = "out " + line.get("style", "")
                    elif text.startswith("[OK]") or text.startswith("✓") or "Success" in text or "Ready" in text:
                        cls = "out ok"
                    page.evaluate("""([t, cls]) => {
                        const term = document.getElementById('term');
                        const row = document.createElement('div');
                        row.className = cls;
                        row.textContent = t;
                        term.appendChild(row);
                        term.scrollTop = term.scrollHeight;
                    }""", [text, cls])
                    page.wait_for_timeout(out_ms)

            elapsed = time.time() - t0
            rem = max(0.4, duration - elapsed + 0.3)
            page.wait_for_timeout(int(rem * 1000))
            video_path = page.video.path()
            ctx.close()
            browser.close()
        _webm_to_mp4(video_path, out_mp4, duration)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def record_chat_ui_demo(spec, duration, out_mp4, accent_hex="#38BDF8"):
    app_title = html.escape(spec.get("app_title", "AI Coding Agent"))
    user_prompt = spec.get("user_prompt", "ติดตั้งเครื่องมือนี้ให้หน่อย")
    agent_steps = spec.get("agent_steps", ["กำลังตรวจสอบ Repository...", "ติดตั้งสำเร็จพร้อมใช้งาน!"])
    agent_reply = spec.get("agent_reply", "ติดตั้งเรียบร้อยแล้วครับ พร้อมใช้งานได้ทันที")

    page_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {VIEWPORT_W}px; height: {VIEWPORT_H}px; overflow: hidden;
    background: #F8FAFC; font-family: 'Segoe UI', 'Tahoma', sans-serif;
    display: flex; flex-direction: column;
  }}
  .top {{
    height: 54px; background: #FFFFFF; border-bottom: 1px solid #E2E8F0;
    display: flex; align-items: center; padding: 0 24px; justify-content: space-between;
  }}
  .brand {{ font-size: 20px; font-weight: 700; color: #0F172A; }}
  .badge {{
    background: {accent_hex}22; color: #0369A1; border: 1px solid {accent_hex};
    padding: 4px 14px; border-radius: 999px; font-size: 14px; font-weight: 700;
  }}
  .chat {{ flex: 1; padding: 28px 60px; display: flex; flex-direction: column; gap: 18px; overflow: hidden; }}
  .msg-user {{
    align-self: flex-end; max-width: 82%; background: #1E293B; color: #FFFFFF;
    padding: 16px 22px; border-radius: 18px 18px 4px 18px; font-size: 22px; line-height: 1.5;
    display: none;
  }}
  .msg-agent {{
    align-self: flex-start; width: 88%; background: #FFFFFF; border: 2px solid #E2E8F0;
    padding: 20px 24px; border-radius: 18px; display: none; box-shadow: 0 8px 24px rgba(15,23,42,0.06);
  }}
  .step {{
    font-size: 20px; color: #334155; padding: 6px 0; display: flex; align-items: center; gap: 10px;
  }}
  .dot-ok {{
    width: 14px; height: 14px; border-radius: 50%; background: #10B981; flex-shrink: 0;
  }}
  .reply {{
    margin-top: 14px; padding: 14px 18px; border-radius: 12px;
    background: {accent_hex}18; border-left: 5px solid {accent_hex};
    font-size: 21px; font-weight: 600; color: #0F172A; display: none;
  }}
  .composer {{
    margin: 0 60px 28px 60px; background: #FFFFFF; border: 2.5px solid {accent_hex};
    border-radius: 18px; padding: 14px 18px; display: flex; align-items: center; justify-content: space-between;
    box-shadow: 0 10px 28px rgba(56,189,248,0.16);
  }}
  .input-txt {{ font-size: 22px; color: #0F172A; flex: 1; white-space: nowrap; overflow: hidden; }}
  .send-btn {{
    background: #0F172A; color: #FFFFFF; padding: 10px 22px; border-radius: 12px;
    font-size: 18px; font-weight: 700; margin-left: 16px;
  }}
</style></head>
<body>
  <div class="top">
    <div class="brand">{app_title}</div>
    <div class="badge">Agent Mode</div>
  </div>
  <div class="chat">
    <div class="msg-user" id="u_msg"></div>
    <div class="msg-agent" id="a_msg">
      <div id="a_steps"></div>
      <div class="reply" id="a_reply"></div>
    </div>
  </div>
  <div class="composer">
    <div class="input-txt" id="inp"></div>
    <div class="send-btn" id="send_btn">Send</div>
  </div>
</body></html>"""

    tmp_dir = tempfile.mkdtemp(prefix="pw_chat_")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(
                viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
                record_video_dir=tmp_dir,
                record_video_size={"width": VIEWPORT_W, "height": VIEWPORT_H},
            )
            page = ctx.new_page()
            page.set_content(page_html)
            page.evaluate(CURSOR_OVERLAY_JS, accent_hex)
            page.evaluate("window.__tutMove(360, 640)")

            t0 = time.time()
            char_ms = max(16, min(48, int((duration * 0.35 * 1000) / max(1, len(user_prompt)))))
            for ch in user_prompt:
                page.evaluate("(c) => { document.getElementById('inp').textContent += c; }", ch)
                page.wait_for_timeout(char_ms)

            # Move cursor to Send button & click
            page.evaluate("window.__tutClick(1165, 646)")
            page.wait_for_timeout(350)
            page.evaluate("""(txt) => {
                document.getElementById('inp').textContent = '';
                const u = document.getElementById('u_msg');
                u.textContent = txt; u.style.display = 'block';
                document.getElementById('a_msg').style.display = 'block';
            }""", user_prompt)

            step_ms = max(250, min(900, int((duration * 0.40 * 1000) / max(1, len(agent_steps)))))
            for st in agent_steps:
                page.evaluate("""(s) => {
                    const box = document.getElementById('a_steps');
                    const d = document.createElement('div');
                    d.className = 'step';
                    d.innerHTML = '<span class="dot-ok"></span><span></span>';
                    d.querySelectorAll('span')[1].textContent = s;
                    box.appendChild(d);
                }""", st)
                page.wait_for_timeout(step_ms)

            page.evaluate("""(rep) => {
                const r = document.getElementById('a_reply');
                r.textContent = rep; r.style.display = 'block';
                window.__tutMove(720, 420);
            }""", agent_reply)

            elapsed = time.time() - t0
            rem = max(0.4, duration - elapsed + 0.3)
            page.wait_for_timeout(int(rem * 1000))
            video_path = page.video.path()
            ctx.close()
            browser.close()
        _webm_to_mp4(video_path, out_mp4, duration)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def run_for_storyboard(storyboard_path, audio_manifest_path, out_dir):
    with open(storyboard_path, "r", encoding="utf-8") as f:
        sb = json.load(f)
    with open(audio_manifest_path, "r", encoding="utf-8") as f:
        am = json.load(f)

    os.makedirs(out_dir, exist_ok=True)
    dur_map = {s["id"]: float(s["duration"]) for s in am["scenes"]}
    accent_hex = sb.get("accent_hex", "#38BDF8")

    for idx, sc in enumerate(sb["scenes"]):
        sc_id = sc.get("id", f"scene_{idx+1:02d}")
        rec = sc.get("record")
        if not rec:
            continue
        target_dur = dur_map.get(sc_id, float(sc.get("duration", 6.0))) + 0.25
        out_mp4 = os.path.join(out_dir, f"{sc_id}.mp4")
        rtype = rec.get("type")
        print(f"[REC] {sc_id} ({rtype}) target={target_dur:.2f}s -> {out_mp4}", flush=True)
        if rtype == "github_scroll":
            record_github_scroll(rec, target_dur, out_mp4, accent_hex=accent_hex)
        elif rtype == "terminal_demo":
            record_terminal_demo(rec, target_dur, out_mp4, accent_hex=accent_hex)
        elif rtype == "chat_ui_demo":
            record_chat_ui_demo(rec, target_dur, out_mp4, accent_hex=accent_hex)
        else:
            raise ValueError(f"Unknown record.type: {rtype}")
        print(f"  -> Recorded OK ({os.path.getsize(out_mp4)} bytes)", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--audio-manifest", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    run_for_storyboard(args.storyboard, args.audio_manifest, args.out_dir)

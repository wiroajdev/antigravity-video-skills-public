"""Paul Kimmy — CCTV / Surveillance Reconstruction Insert Engine (1080p @ 30fps)."""
import math
import subprocess
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
import netflix_engine as ne
from netflix_engine import FPS, font, ss

T0, T1 = 0.0, 4.0  # insert duration in seconds
CAM_LABEL = "CAM-04 // NORTH CORRIDOR"


def render_cctv_frame(fi):
    W, H = ne.W, ne.H
    t = fi / FPS
    lt = t - T0
    rng = np.random.default_rng(fi * 31 + 7)

    # Dark surveillance base + subtle vignette
    frame = np.full((H, W, 3), (14, 18, 16), dtype=np.uint8)
    # Simulated silhouette / subject motion
    px = int(W * 0.2 + W * 0.45 * ss(lt / max(0.5, T1 - T0)))
    py = int(H * 0.48)
    cv2.circle(frame, (px, py), 42, (36, 44, 40), -1)
    cv2.rectangle(frame, (px - 52, py + 45), (px + 52, py + 270), (32, 40, 36), -1)

    # Target lock reticle
    cv2.rectangle(frame, (px - 80, py - 60), (px + 80, py + 290), (20, 20, 229), 2)

    # Horizontal scanlines + grain
    frame[::4, :, :] = (frame[::4, :, :].astype(np.int16) * 0.72).clip(0, 255).astype(np.uint8)
    noise = rng.normal(0, 10, (H, W, 1)).astype(np.int16)
    frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")
    d = ImageDraw.Draw(pil)
    # Letterbox bars in 16:9 only
    top_y = 168 if ne.ASPECT == "16:9" else 90
    if ne.ASPECT == "16:9":
        d.rectangle([0, 0, W, 138], fill=(0, 0, 0, 255))
        d.rectangle([0, H - 138, W, H], fill=(0, 0, 0, 255))
    # ● REC indicator (blinks at 1 Hz)
    if int(lt * 2) % 2 == 0:
        d.ellipse([54, top_y + 6, 78, top_y + 30], fill=(229, 9, 20, 255))
    d.text((92, top_y), f"REC  {CAM_LABEL}", font=font("mono_bold", 26 if ne.ASPECT == "9:16" else 30), fill=(230, 238, 234, 240))
    tc = f"00:00:{int(lt):02d}:{fi % FPS:02d}"
    d.text((W - 260, top_y), tc, font=font("mono_bold", 26 if ne.ASPECT == "9:16" else 30), fill=(230, 238, 234, 240))
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    n_frames = int(round((T1 - T0) * FPS))
    if mode == "stills":
        ts = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0.5,2.0,3.5").split(",")]
        for idx, t in enumerate(ts):
            cv2.imwrite(f"cctv_still_{idx}.jpg", render_cctv_frame(int(round(t * FPS))))
        print(f"Wrote {len(ts)} cctv_still_*.jpg")
    elif mode == "full":
        out = sys.argv[2] if len(sys.argv) > 2 else "cctv_insert.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{ne.W}x{ne.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "18", "-pix_fmt", "yuv420p", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fi in range(n_frames):
            p.stdin.write(render_cctv_frame(fi).tobytes())
        p.stdin.close()
        p.wait()
        print(f"Wrote {out} ({n_frames} frames)")


if __name__ == "__main__":
    main()

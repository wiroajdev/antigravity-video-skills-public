#!/usr/bin/env python3
"""
Module 10 of video-pro-toolkit: Zero-Quota 2.5D Parallax Video Renderer.

Renders true 3D-perspective (OpenCV homography) 2.5D parallax MP4 clips from:
  1. --layers-dir   : Folder of RGBA layer PNGs (e.g. from gflow_decompose_image_layers,
                      0 Veo credits, 1 request) — auto-assigns Z-depths & camera.
  2. --single-image : Local zero-quota 2-layer split (uses rembg if installed,
                      else OpenCV GrabCut + Telea inpaint fallback).
  3. --config       : Full custom scene_config.json (per-layer Z, bob/rot/flight,
                      6 cinematic camera presets, 3D particles).

Adapted from the MIT-licensed 3D homography engine in maobao-ai/banana3-25d-parallax,
re-architected for video-pro-toolkit with zero image-gen quota workflows.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

CAMERA_PRESETS = ("figure8_loop", "push_in", "pull_out", "pan_drift", "dolly_zoom", "aerial_roll")
CAMERA_ALIASES = {
    "orbit": "figure8_loop",
    "loop": "figure8_loop",
    "figure8": "figure8_loop",
    "figure8_loop": "figure8_loop",
    "push": "push_in",
    "push_in": "push_in",
    "pull": "pull_out",
    "pull_out": "pull_out",
    "pan": "pan_drift",
    "pan_drift": "pan_drift",
    "dolly_zoom": "dolly_zoom",
    "vertigo": "dolly_zoom",
    "hitchcock": "dolly_zoom",
    "aerial_roll": "aerial_roll",
    "roll": "aerial_roll",
}

INTENSITY_PRESETS = {
    "low": {
        "amp_x": 24.0,
        "amp_y": 8.0,
        "dolly_z": 36.0,
        "yaw_deg": -0.9,
        "pitch_deg": 0.35,
        "base_zoom": 1.10,
        "bg_blur_sigma": 0.6,
    },
    "medium": {
        "amp_x": 44.0,
        "amp_y": 14.0,
        "dolly_z": 68.0,
        "yaw_deg": -1.55,
        "pitch_deg": 0.55,
        "base_zoom": 1.14,
        "bg_blur_sigma": 1.0,
    },
    "high": {
        "amp_x": 68.0,
        "amp_y": 22.0,
        "dolly_z": 105.0,
        "yaw_deg": -2.2,
        "pitch_deg": 0.80,
        "base_zoom": 1.22,
        "bg_blur_sigma": 1.5,
    },
}

ASPECT_DIMENSIONS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "3:4": (1080, 1440),
    "4:3": (1440, 1080),
}

_W_STATE: dict = {}


def normalize_camera_preset(name: str | None) -> str:
    if not name:
        return "figure8_loop"
    key = name.strip().lower().replace("-", "_")
    if key not in CAMERA_ALIASES:
        raise ValueError(f"Unsupported camera preset '{name}'. Supported: {', '.join(CAMERA_PRESETS)}")
    return CAMERA_ALIASES[key]


def _natural_sort_key(path: Path) -> list:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", path.name)]


def ease_smoothstep(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def rotation_matrix_xy(yaw_rad: float, pitch_rad: float) -> np.ndarray:
    cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], dtype=np.float64)
    return Rx @ Ry


def eval_camera_pose(
    t: float,
    cam_cfg: dict,
    z_lock: float,
) -> tuple[tuple[float, float, float], float, float, float, float]:
    preset = cam_cfg["preset"]
    amp_x = cam_cfg["amp_x"]
    amp_y = cam_cfg["amp_y"]
    dolly_z = cam_cfg["dolly_z"]
    yaw_deg = cam_cfg["yaw_deg"]
    pitch_deg = cam_cfg["pitch_deg"]
    roll_deg_cfg = float(cam_cfg.get("roll_deg", 8.5))
    ping_pong = bool(cam_cfg.get("ping_pong", False))

    theta = 2.0 * math.pi * t
    s_raw = 0.5 - 0.5 * math.cos(2.0 * math.pi * t) if ping_pong else 0.5 - 0.5 * math.cos(math.pi * t)
    s = ease_smoothstep(s_raw) if ping_pong else s_raw

    if preset == "figure8_loop":
        cam_x = amp_x * math.sin(theta)
        cam_y = amp_y * math.sin(2.0 * theta)
        cam_z = dolly_z * (1.0 - math.cos(theta))
        yaw = math.radians(yaw_deg * math.sin(theta))
        pitch = math.radians(pitch_deg * math.sin(2.0 * theta))
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    if preset == "aerial_roll":
        roll_deg = roll_deg_cfg * math.sin(theta)
        cam_x = amp_x * 0.72 * math.sin(theta)
        cam_z = dolly_z * 1.15 * (0.5 - 0.5 * math.cos(theta))
        yaw = math.radians(yaw_deg * 0.65 * math.sin(theta))
        return (cam_x, 0.0, cam_z), yaw, 0.0, 1.0, roll_deg

    if preset == "push_in":
        cam_z = dolly_z * 2.8 * s
        cam_x = amp_x * 0.25 * math.sin(math.pi * t)
        cam_y = -amp_y * 0.55 * s
        yaw = math.radians(yaw_deg * 0.35 * math.sin(math.pi * t))
        pitch = math.radians(pitch_deg * 0.45 * s)
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    if preset == "pull_out":
        inv = 1.0 - s
        cam_z = dolly_z * 2.8 * inv
        cam_x = amp_x * 0.28 * math.sin(math.pi * s)
        cam_y = -amp_y * 0.80 * s
        yaw = math.radians(-yaw_deg * 0.35 * math.sin(math.pi * s))
        pitch = math.radians(-abs(pitch_deg) * 1.2 * s)
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    if preset == "pan_drift":
        u = -math.cos(2.0 * math.pi * t) if ping_pong else -math.cos(math.pi * t)
        cam_x = amp_x * 1.65 * u
        cam_y = amp_y * 0.35 * math.sin(math.pi * t)
        cam_z = dolly_z * 0.45 * (0.5 + 0.5 * math.sin(math.pi * t))
        yaw = math.radians(yaw_deg * 1.25 * u)
        pitch = math.radians(pitch_deg * 0.30 * math.sin(math.pi * t))
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    # dolly_zoom (Hitchcock Vertigo)
    dz_max = min(max(dolly_z * 6.5, 280.0), z_lock * 1.15)
    cam_z = -dz_max * s
    zoom_mul = (z_lock - cam_z) / max(z_lock, 10.0)
    cam_x = amp_x * 0.10 * math.sin(math.pi * t)
    cam_y = amp_y * 0.10 * math.sin(math.pi * t)
    yaw = math.radians(yaw_deg * 0.12 * math.sin(math.pi * t))
    return (cam_x, cam_y, cam_z), yaw, 0.0, zoom_mul, 0.0


def project_plane_corners(
    w: int,
    h: int,
    f: float,
    z_plane: float,
    cam_pos: tuple[float, float, float],
    yaw_rad: float,
    pitch_rad: float,
    eff_zoom: float,
    extra_offset: tuple[float, float] = (0.0, 0.0),
    extra_rot_deg: float = 0.0,
    rot_pivot: tuple[float, float] | None = None,
    extra_scale: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    cx, cy = w * 0.5, h * 0.5
    px, py = rot_pivot if rot_pivot is not None else (cx, cy)
    src_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)

    ox, oy = extra_offset
    ang = math.radians(extra_rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    s = z_plane / f
    world_pts = []
    for u, v in src_pts:
        du, dv = (u - px) * extra_scale, (v - py) * extra_scale
        ru = px + (du * ca - dv * sa) + ox
        rv = py + (du * sa + dv * ca) + oy
        world_pts.append([(ru - cx) * s, (rv - cy) * s, z_plane])
    world_pts = np.array(world_pts, dtype=np.float64)

    R = rotation_matrix_xy(yaw_rad, pitch_rad)
    p_cam = (world_pts - np.array(cam_pos, dtype=np.float64)) @ R

    f_eff = f * eff_zoom
    dst_pts = np.array(
        [[cx + f_eff * (Xc / max(Zc, 10.0)), cy + f_eff * (Yc / max(Zc, 10.0))] for Xc, Yc, Zc in p_cam],
        dtype=np.float32,
    )
    return src_pts, dst_pts


def compute_plane_homography(
    w: int,
    h: int,
    f: float,
    z_plane: float,
    cam_pos: tuple[float, float, float],
    yaw_rad: float,
    pitch_rad: float,
    eff_zoom: float,
    extra_offset: tuple[float, float] = (0.0, 0.0),
    extra_rot_deg: float = 0.0,
    rot_pivot: tuple[float, float] | None = None,
    extra_scale: float = 1.0,
) -> np.ndarray:
    src_pts, dst_pts = project_plane_corners(
        w, h, f, z_plane, cam_pos, yaw_rad, pitch_rad, eff_zoom,
        extra_offset=extra_offset, extra_rot_deg=extra_rot_deg,
        rot_pivot=rot_pivot, extra_scale=extra_scale,
    )
    return cv2.getPerspectiveTransform(src_pts, dst_pts)


def eval_layer_flight(
    flight_cfg: dict,
    t: float,
    w: int,
    h: int,
    z0: float,
) -> tuple[tuple[float, float], float, tuple[float, float], float, float]:
    u_s = ease_smoothstep(t)
    accel = u_s ** float(flight_cfg.get("accel_exp", 1.35))

    start_norm = flight_cfg.get("start", [0.50, 0.50])
    target_norm = flight_cfg.get("target", [0.46, 0.18])
    arc_x = float(flight_cfg.get("arc_x", 0.13))
    dip_y = float(flight_cfg.get("dip_y", 0.06))

    x0, y0 = float(start_norm[0]) * w, float(start_norm[1]) * h
    x3, y3 = float(target_norm[0]) * w, float(target_norm[1]) * h
    x1, y1 = x0 + arc_x * w, y0 + dip_y * h
    x2, y2 = x0 + arc_x * 0.72 * w, y3 + (y0 - y3) * 0.20

    om = 1.0 - accel
    cur_x = (om ** 3) * x0 + 3.0 * (om ** 2) * accel * x1 + 3.0 * om * (accel ** 2) * x2 + (accel ** 3) * x3
    cur_y = (om ** 3) * y0 + 3.0 * (om ** 2) * accel * y1 + 3.0 * om * (accel ** 2) * y2 + (accel ** 3) * y3

    depth_mult = max(1.0, float(flight_cfg.get("depth_mult", 3.8)))
    z_cur = z0 * (depth_mult ** accel)
    scale_k = z0 / max(z_cur, 10.0)

    bank_deg = float(flight_cfg.get("bank_deg", 10.0))
    bank_rot = -0.65 * bank_deg * math.sin(math.pi * accel) + bank_deg * (accel ** 1.25)

    haze_fade = float(flight_cfg.get("haze_fade", 0.20))
    alpha_mul = max(0.0, 1.0 - haze_fade * (accel ** 2))
    return (cur_x - x0, cur_y - y0), bank_rot, (x0, y0), scale_k, alpha_mul


def compute_safe_base_zoom(
    w: int,
    h: int,
    f: float,
    z_bg: float,
    cam_cfg: dict,
    z_lock: float,
    requested_zoom: float,
) -> tuple[float, bool]:
    needed = requested_zoom
    cx, cy = w * 0.5, h * 0.5
    aspect_max = max(h / max(w, 1), w / max(h, 1))
    for step in range(33):
        t = step / 32.0
        cam_pos, yaw, pitch, zoom_mul, roll_deg = eval_camera_pose(t, cam_cfg, z_lock)
        if abs(roll_deg) > 0.1:
            ang = math.radians(abs(roll_deg) * 1.15)
            needed = max(needed, (math.cos(ang) + aspect_max * math.sin(ang)) * 1.04)
        else:
            _, dst = project_plane_corners(w, h, f, z_bg, cam_pos, yaw, pitch, 1.0 * zoom_mul)
            left_span = min(cx - float(dst[0, 0]), cx - float(dst[3, 0]))
            right_span = min(float(dst[1, 0]) - cx, float(dst[2, 0]) - cx)
            top_span = min(cy - float(dst[0, 1]), cy - float(dst[1, 1]))
            bot_span = min(float(dst[2, 1]) - cy, float(dst[3, 1]) - cy)
            req_x = cx / max(min(left_span, right_span), 1.0)
            req_y = cy / max(min(top_span, bot_span), 1.0)
            needed = max(needed, max(req_x, req_y) * 1.008)
    adjusted = needed > requested_zoom + 1e-4
    return round(min(needed, 1.75), 4), adjusted


def alpha_blend_over_u8(dst_f32: np.ndarray, src_rgba_u8: np.ndarray, alpha_mul: float = 1.0) -> None:
    a = src_rgba_u8[..., 3:4].astype(np.float32) * (alpha_mul / 255.0)
    if alpha_mul > 1.0:
        np.clip(a, 0.0, 1.0, out=a)
    src_rgb = src_rgba_u8[..., :3].astype(np.float32)
    dst_f32 += (src_rgb - dst_f32) * a


def create_vignette(w: int, h: int, strength: float) -> np.ndarray:
    if strength <= 0:
        return np.ones((h, w, 1), dtype=np.float32)
    y = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r2 = x * x * 0.85 + y * y
    vig = 1.0 - strength * np.clip((r2 - 0.38) / 1.12, 0.0, 1.0) ** 1.5
    return vig[..., None]


def init_particles(fx_type: str, w: int, h: int, count: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    items = []
    if fx_type == "rain":
        for _ in range(count):
            depth = float(rng.uniform(0.45, 1.6))
            items.append({
                "x0": float(rng.uniform(0.0, 1.0) * w),
                "y0": float(rng.uniform(0.0, 1.0) * h),
                "depth": depth,
                "speed_y": float(rng.choice([3, 4, 5, 6]) * h * 0.45),
                "len": float(rng.uniform(22.0, 56.0) * depth),
                "slant": -0.14,
                "bright": float(rng.uniform(0.22, 0.55) * min(depth, 1.15)),
                "thick": 1 if depth < 1.15 else 2,
            })
    elif fx_type in ("embers", "fairy_motes", "stars"):
        for _ in range(count):
            items.append({
                "x0": float(rng.uniform(0.05, 0.95) * w),
                "y0": float(rng.uniform(0.04, 0.94) * h),
                "depth": float(rng.uniform(0.45, 1.55)),
                "speed_y": 0.0 if fx_type == "stars" else float(rng.choice([1, 2]) * h * 0.11),
                "sway_amp": float(rng.uniform(12.0, 32.0)),
                "sway_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "radius": float(rng.uniform(1.8, 4.8)),
                "bright": float(rng.uniform(0.42, 0.95)),
                "tw_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "tw_freq": int(rng.choice([1, 2, 3])),
                "alt": bool(rng.random() > 0.5),
            })
    return items


def apply_fx_fast(
    frame_f32: np.ndarray,
    fx_type: str,
    particles: list[dict],
    t: float,
    theta: float,
    cam_x: float,
    cam_y: float,
) -> np.ndarray:
    if fx_type == "none" or not particles:
        return frame_f32
    h, w, _ = frame_f32.shape

    if fx_type == "rain":
        layer = np.zeros((h, w, 3), dtype=np.float32)
        for p in particles:
            sy = (p["y0"] + p["speed_y"] * t - cam_y * p["depth"]) % h
            sx = (p["x0"] + sy * p["slant"] - cam_x * p["depth"]) % w
            ex = sx + p["len"] * p["slant"]
            ey = sy + p["len"]
            v = p["bright"] * 255.0
            cv2.line(layer, (int(sx), int(sy)), (int(ex), int(ey)), (0.72 * v, 0.84 * v, 0.96 * v), p["thick"], cv2.LINE_AA)
        frame_f32 += layer
        return frame_f32

    qw, qh = max(64, w // 4), max(64, h // 4)
    sx_ratio, sy_ratio = qw / float(w), qh / float(h)
    glow_q = np.zeros((qh, qw, 3), dtype=np.float32)
    core_layer = np.zeros((h, w, 3), dtype=np.float32)

    for p in particles:
        sx = (p["x0"] + p["sway_amp"] * math.sin(theta + p["sway_phase"]) - cam_x * p["depth"]) % w
        sy = (p["y0"] - p["speed_y"] * t - cam_y * p["depth"]) % h
        tw = 0.4 + 0.6 * math.sin(p["tw_freq"] * theta + p["tw_phase"])
        ef = 1.0 if p["speed_y"] == 0 else min(sy / 110.0, (h - sy) / 110.0, 1.0)
        v = p["bright"] * tw * max(ef, 0.0) * 0.72 * 255.0
        if fx_type == "embers":
            col = (1.0 * v, 0.74 * v, 0.34 * v)
        elif fx_type == "fairy_motes":
            col = (0.45 * v, 0.85 * v, 1.0 * v) if p["alt"] else (1.0 * v, 0.92 * v, 0.52 * v)
        else:
            col = (1.0 * v, 0.90 * v, 0.48 * v) if p["alt"] else (0.78 * v, 0.94 * v, 1.0 * v)

        r_full = max(2, int(p["radius"]))
        cv2.circle(core_layer, (int(sx), int(sy)), r_full, col, -1, cv2.LINE_AA)
        cv2.circle(
            glow_q,
            (int(sx * sx_ratio), int(sy * sy_ratio)),
            max(1, int(round(r_full * sx_ratio))),
            col,
            -1,
            cv2.LINE_AA,
        )

    glow_q = cv2.GaussianBlur(glow_q, (0, 0), sigmaX=1.35)
    glow_full = cv2.resize(glow_q, (w, h), interpolation=cv2.INTER_LINEAR)
    frame_f32 += core_layer * 0.42 + glow_full * 0.88
    return frame_f32


def split_single_image_local(image_path: Path, out_layers_dir: Path) -> tuple[list[Path], str]:
    """Zero-quota local 2-layer split (rembg if installed, else OpenCV GrabCut + Telea inpaint)."""
    out_layers_dir.mkdir(parents=True, exist_ok=True)
    im_rgb = Image.open(image_path).convert("RGB")
    rgb_np = np.asarray(im_rgb, dtype=np.uint8)
    h, w = rgb_np.shape[:2]

    method = "opencv_grabcut"
    fg_rgba: np.ndarray | None = None

    try:
        import rembg  # type: ignore
        fg_pil = rembg.remove(im_rgb).convert("RGBA")
        fg_rgba = np.asarray(fg_pil, dtype=np.uint8)
        method = "rembg"
    except Exception:
        bgr = cv2.cvtColor(rgb_np, cv2.COLOR_RGB2BGR)
        mask = np.zeros((h, w), np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        rect = (int(w * 0.12), int(h * 0.08), int(w * 0.76), int(h * 0.84))
        cv2.grabCut(bgr, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        fg_bin = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, kernel)
        alpha = cv2.GaussianBlur(fg_bin, (5, 5), sigmaX=1.2)
        fg_rgba = np.dstack([rgb_np, alpha])

    # Inpaint foreground hole out of background so parallax never reveals ghost edges
    fg_mask = (fg_rgba[..., 3] > 24).astype(np.uint8) * 255
    dilate_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    inpaint_mask = cv2.dilate(fg_mask, dilate_k, iterations=1)
    bgr_inpainted = cv2.inpaint(
        cv2.cvtColor(rgb_np, cv2.COLOR_RGB2BGR), inpaint_mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA
    )
    bg_rgb = cv2.cvtColor(bgr_inpainted, cv2.COLOR_BGR2RGB)

    bg_path = out_layers_dir / "L0_bg.png"
    fg_path = out_layers_dir / "L1_fg.png"
    Image.fromarray(bg_rgb, "RGB").save(bg_path)
    Image.fromarray(fg_rgba, "RGBA").save(fg_path)
    return [bg_path, fg_path], method


def build_auto_config(
    layer_files: list[Path],
    out_mp4: Path,
    intensity: str = "medium",
    camera: str = "figure8_loop",
    fps: int = 30,
    duration: float = 5.0,
    aspect: str = "auto",
    width: int | None = None,
    height: int | None = None,
    fx: str = "none",
    fx_count: int = 30,
    vignette: float = 0.14,
) -> dict:
    if len(layer_files) < 2:
        raise ValueError(f"Need at least 2 layer PNGs, got {len(layer_files)}")

    if width and height:
        W, H = width, height
    elif aspect != "auto" and aspect in ASPECT_DIMENSIONS:
        W, H = ASPECT_DIMENSIONS[aspect]
    else:
        with Image.open(layer_files[0]) as im0:
            iw, ih = im0.size
        # Cap max dimension to 1920 and ensure even dimensions for yuv420p
        scale = min(1.0, 1920.0 / max(iw, ih))
        W = max(2, int(round(iw * scale)) // 2 * 2)
        H = max(2, int(round(ih * scale)) // 2 * 2)

    ip = INTENSITY_PRESETS[intensity]
    n = len(layer_files)
    z_far, z_near = 2200.0, 900.0
    layers_meta = []
    for i, lf in enumerate(layer_files):
        frac = i / max(n - 1, 1)
        z = round(z_far + (z_near - z_far) * frac, 1)
        entry: dict = {"file": str(lf.resolve()), "z": z}
        if i == 0:
            entry["blur_sigma"] = ip["bg_blur_sigma"]
        layers_meta.append(entry)

    return {
        "width": W,
        "height": H,
        "fps": fps,
        "duration": duration,
        "focal_length": 1400.0,
        "base_zoom": ip["base_zoom"],
        "vignette": vignette,
        "output_path": str(out_mp4.resolve()),
        "camera": {
            "preset": normalize_camera_preset(camera),
            "amp_x": ip["amp_x"],
            "amp_y": ip["amp_y"],
            "dolly_z": ip["dolly_z"],
            "yaw_deg": ip["yaw_deg"],
            "pitch_deg": ip["pitch_deg"],
        },
        "fx": {"type": fx, "count": fx_count, "seed": 42},
        "layers": layers_meta,
    }


def _init_worker(init_payload: dict) -> None:
    cv2.setNumThreads(1)
    w, h = init_payload["W"], init_payload["H"]
    layers_dir = Path(init_payload["layers_dir"])

    loaded_layers = []
    for item in init_payload["layers"]:
        p = Path(item["file"])
        if not p.is_absolute():
            p = layers_dir / p
        im = Image.open(p).convert("RGBA").resize((w, h), Image.LANCZOS)
        arr_u8 = np.asarray(im, dtype=np.uint8).copy()
        blur = float(item.get("blur_sigma", 0.0))
        if blur > 0:
            arr_u8[..., :3] = cv2.GaussianBlur(arr_u8[..., :3], (0, 0), sigmaX=blur)
        loaded_layers.append((item, arr_u8))

    _W_STATE.clear()
    _W_STATE.update(init_payload)
    _W_STATE["loaded_layers"] = loaded_layers
    _W_STATE["vignette_arr"] = create_vignette(w, h, float(init_payload["vignette"]))


def _render_at_t(t: float) -> np.ndarray:
    st = _W_STATE
    W, H, F = st["W"], st["H"], st["F"]
    BASE_ZOOM = st["BASE_ZOOM"]
    VIGNETTE = st["vignette_arr"]
    cam_cfg = st["cam_cfg"]
    z_lock = st["z_lock"]
    fx_type = st["fx_type"]
    particles = st["particles"]
    warp_flag = st["warp_flag"]
    n_layers = len(st["loaded_layers"])

    theta = 2.0 * math.pi * t
    cam_pos, yaw, pitch, zoom_mul, roll_deg = eval_camera_pose(t, cam_cfg, z_lock)
    eff_zoom = BASE_ZOOM * zoom_mul
    cam_x, cam_y, _ = cam_pos

    frame: np.ndarray | None = None
    for li, (meta, arr_u8) in enumerate(st["loaded_layers"]):
        z = float(meta["z"])
        m = meta.get("motion", {})
        bx = float(m.get("bob_x", 0.0)) * math.cos(float(m.get("bob_x_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
        by = float(m.get("bob_y", 0.0)) * math.sin(float(m.get("bob_y_freq", 2.0)) * theta + float(m.get("phase", 0.0)))
        rdeg = float(m.get("rot_deg", 0.0)) * math.sin(float(m.get("rot_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
        rp = m.get("rot_pivot", None)
        pivot = (W * float(rp[0]), H * float(rp[1])) if rp else None
        a_pulse = float(m.get("alpha_pulse", 0.0))
        a_mul = (1.0 - a_pulse) + a_pulse * (0.5 + 0.5 * math.sin(float(m.get("pulse_freq", 3.0)) * theta))
        scale_k = 1.0

        if abs(roll_deg) > 1e-3:
            roll_mul = 1.15 if li == 0 else (0.65 if (li == n_layers - 2 and n_layers >= 3) else 1.35)
            rdeg += roll_deg * roll_mul
            pivot = (W * 0.5, H * 0.5)

        flight_cfg = m.get("flight")
        if isinstance(flight_cfg, dict) and flight_cfg.get("enabled", True):
            (fx_off, fy_off), f_rot, f_pivot, f_scale, f_alpha = eval_layer_flight(flight_cfg, t, W, H, z)
            bx += fx_off
            by += fy_off
            rdeg += f_rot
            pivot = f_pivot
            scale_k *= f_scale
            a_mul *= f_alpha

        Hmat = compute_plane_homography(
            W, H, F, z, cam_pos, yaw, pitch, eff_zoom,
            extra_offset=(bx, by), extra_rot_deg=rdeg, rot_pivot=pivot, extra_scale=scale_k,
        )
        if li == 0:
            warped_bg = cv2.warpPerspective(
                arr_u8[..., :3], Hmat, (W, H), flags=warp_flag, borderMode=cv2.BORDER_REPLICATE
            )
            frame = warped_bg.astype(np.float32)
        else:
            warped = cv2.warpPerspective(
                arr_u8, Hmat, (W, H), flags=warp_flag, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)
            )
            alpha_blend_over_u8(frame, warped, alpha_mul=a_mul)

    assert frame is not None
    frame = apply_fx_fast(frame, fx_type, particles, t, theta, cam_x, cam_y)
    frame *= VIGNETTE
    np.clip(frame, 0.0, 255.0, out=frame)
    return frame


def _render_single_frame(idx: int) -> bytes:
    st = _W_STATE
    N_FRAMES = st["N_FRAMES"]
    cam_cfg = st["cam_cfg"]
    preset = cam_cfg["preset"]
    dissolve_tail = float(cam_cfg.get("dissolve_loop_frac", 0.0))

    is_periodic = preset in ("figure8_loop", "aerial_roll") or bool(cam_cfg.get("ping_pong", False))
    if dissolve_tail > 0.0 and not is_periodic:
        t_raw = idx / N_FRAMES
        active_end = max(0.5, 1.0 - dissolve_tail)
        t_eff = min(1.0, t_raw / active_end)
        frame = _render_at_t(t_eff)
        if t_raw > active_end:
            blend = ease_smoothstep((t_raw - active_end) / max(1.0 - active_end, 1e-4))
            frame = frame * (1.0 - blend) + _render_at_t(0.0) * blend
        return frame.astype(np.uint8).tobytes()

    t = (idx / N_FRAMES) if is_periodic else (idx / max(N_FRAMES - 1, 1))
    return _render_at_t(t).astype(np.uint8).tobytes()


def _render_chunk(indices: list[int]) -> list[tuple[int, bytes]]:
    return [(idx, _render_single_frame(idx)) for idx in indices]


def render_scene(
    cfg: dict,
    base_layers_dir: Path,
    out_mp4: Path,
    qa_sheet: Path | None = None,
    workers: int | None = None,
    quality: str = "balanced",
    camera_override: str | None = None,
) -> dict:
    t0 = time.perf_counter()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    if qa_sheet is not None:
        qa_sheet.parent.mkdir(parents=True, exist_ok=True)

    W = int(cfg.get("width", 1080))
    H = int(cfg.get("height", 1920))
    FPS = int(cfg.get("fps", 30))
    DURATION = float(cfg.get("duration", 5.0))
    N_FRAMES = max(2, int(round(FPS * DURATION)))
    F = float(cfg.get("focal_length", 1400.0))
    req_zoom = float(cfg.get("base_zoom", 1.14))
    VIGNETTE_STR = float(cfg.get("vignette", 0.14))

    cam_cfg_raw = cfg.get("camera", {})
    preset_name = normalize_camera_preset(camera_override or cam_cfg_raw.get("preset", "figure8_loop"))
    cam_cfg = {
        "preset": preset_name,
        "amp_x": float(cam_cfg_raw.get("amp_x", 44.0)),
        "amp_y": float(cam_cfg_raw.get("amp_y", 14.0)),
        "dolly_z": float(cam_cfg_raw.get("dolly_z", 68.0)),
        "yaw_deg": float(cam_cfg_raw.get("yaw_deg", -1.55)),
        "pitch_deg": float(cam_cfg_raw.get("pitch_deg", 0.55)),
        "roll_deg": float(cam_cfg_raw.get("roll_deg", 8.5)),
        "ping_pong": bool(cam_cfg_raw.get("ping_pong", False)),
        "dissolve_loop_frac": float(cam_cfg_raw.get("dissolve_loop_frac", 0.0)),
    }

    layers_meta = cfg["layers"]
    z_bg = float(layers_meta[0]["z"])
    default_lock_idx = min(len(layers_meta) - 2, max(1, len(layers_meta) - 2)) if len(layers_meta) >= 3 else min(1, len(layers_meta) - 1)
    z_lock = float(cam_cfg_raw.get("dolly_zoom_lock_z", layers_meta[default_lock_idx]["z"]))

    BASE_ZOOM, zoom_adjusted = compute_safe_base_zoom(W, H, F, z_bg, cam_cfg, z_lock, req_zoom)

    fx_cfg = cfg.get("fx", {})
    fx_type = fx_cfg.get("type", "none")
    particles = init_particles(fx_type, W, H, int(fx_cfg.get("count", 30)), int(fx_cfg.get("seed", 42)))

    crf = str(cfg.get("crf", 18))
    ff_preset = str(cfg.get("preset", "medium"))

    cpu_cnt = os.cpu_count() or 4
    num_workers = workers if workers is not None else max(1, min(cpu_cnt - 1, 8))
    num_workers = max(1, min(num_workers, N_FRAMES))
    warp_flag = cv2.INTER_CUBIC if quality == "cubic" else cv2.INTER_LINEAR

    init_payload = {
        "W": W,
        "H": H,
        "N_FRAMES": N_FRAMES,
        "F": F,
        "BASE_ZOOM": BASE_ZOOM,
        "vignette": VIGNETTE_STR,
        "cam_cfg": cam_cfg,
        "z_lock": z_lock,
        "fx_type": fx_type,
        "particles": particles,
        "layers_dir": str(base_layers_dir),
        "layers": layers_meta,
        "warp_flag": warp_flag,
    }

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", ff_preset, "-crf", crf,
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None and proc.stderr is not None

    is_periodic = preset_name in ("figure8_loop", "aerial_roll") or cam_cfg["ping_pong"]
    sample_fracs = [0.0, 0.25, 0.50, 0.75] if is_periodic else [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0]
    qa_indices = {min(N_FRAMES - 1, int(round((N_FRAMES - 1) * f))): f"{DURATION * f:.1f}s" for f in sample_fracs}
    qa_frames: dict[str, np.ndarray] = {}

    chunk_size = 8
    chunks = [list(range(i, min(i + chunk_size, N_FRAMES))) for i in range(0, N_FRAMES, chunk_size)]

    if num_workers == 1:
        _init_worker(init_payload)
        for ch in chunks:
            for idx, raw_bytes in _render_chunk(ch):
                proc.stdin.write(raw_bytes)
                if qa_sheet is not None and idx in qa_indices:
                    qa_frames[qa_indices[idx]] = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((H, W, 3)).copy()
    else:
        with Pool(processes=num_workers, initializer=_init_worker, initargs=(init_payload,)) as pool:
            for chunk_res in pool.imap(_render_chunk, chunks):
                for idx, raw_bytes in chunk_res:
                    proc.stdin.write(raw_bytes)
                    if qa_sheet is not None and idx in qa_indices:
                        qa_frames[qa_indices[idx]] = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((H, W, 3)).copy()

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {err[-600:]}")

    if qa_sheet is not None and qa_frames:
        ch_h = 540
        cw = max(200, int(round(ch_h * (W / H))))
        pad, hdr = 16, 40
        sheet = Image.new("RGB", (pad + len(qa_frames) * (cw + pad), pad + hdr + ch_h + pad), (12, 15, 24))
        draw = ImageDraw.Draw(sheet)
        for i, (lbl, arr_u8) in enumerate(qa_frames.items()):
            im = Image.fromarray(arr_u8, "RGB").resize((cw, ch_h), Image.LANCZOS)
            x, y = pad + i * (cw + pad), pad + hdr
            sheet.paste(im, (x, y))
            draw.rectangle([x - 2, y - 2, x + cw + 1, y + ch_h + 1], outline=(76, 94, 130), width=2)
            draw.text((x + 4, pad + 12), f"{preset_name} @ {lbl}", fill=(235, 242, 255))
        sheet.save(qa_sheet)

    return {
        "ok": True,
        "output_mp4": str(out_mp4),
        "size_mb": round(out_mp4.stat().st_size / 1024 / 1024, 2),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "duration": DURATION,
        "layers_count": len(layers_meta),
        "camera_preset": preset_name,
        "base_zoom_effective": BASE_ZOOM,
        "auto_zoom_adjusted": zoom_adjusted,
        "render_seconds": round(time.perf_counter() - t0, 2),
        "workers": num_workers,
        "qa_sheet": str(qa_sheet) if qa_sheet else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Zero-Quota 2.5D Parallax Renderer (video-pro-toolkit Module 10)."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--layers-dir", help="Folder of RGBA layer PNGs (e.g. from gflow_decompose_image_layers)")
    src.add_argument("--single-image", help="Single flat image (local 0-quota split via rembg or OpenCV GrabCut)")
    src.add_argument("--config", help="Custom scene_config.json path")

    parser.add_argument("--output", "-o", required=True, help="Output MP4 file path")
    parser.add_argument("--camera", choices=list(CAMERA_PRESETS), default=None, help="Camera motion preset")
    parser.add_argument("--intensity", choices=list(INTENSITY_PRESETS.keys()), default="medium", help="3D depth intensity")
    parser.add_argument("--fps", type=int, default=30, help="Output FPS (default: 30; use 60 for ultra-smooth)")
    parser.add_argument("--duration", type=float, default=5.0, help="Clip duration in seconds (default: 5.0)")
    parser.add_argument("--aspect", choices=["auto", *ASPECT_DIMENSIONS.keys()], default="auto", help="Output aspect ratio")
    parser.add_argument("--width", type=int, default=None, help="Explicit output width")
    parser.add_argument("--height", type=int, default=None, help="Explicit output height")
    parser.add_argument("--fx", choices=["none", "embers", "fairy_motes", "stars", "rain"], default="none", help="3D atmospheric FX")
    parser.add_argument("--fx-count", type=int, default=30, help="Particle count for --fx")
    parser.add_argument("--vignette", type=float, default=0.14, help="Vignette strength (0..0.4)")
    parser.add_argument("--qa-sheet", default=None, help="Optional 4-keyframe QA contact sheet PNG path")
    parser.add_argument("--save-config", default=None, help="Optional path to save auto-generated scene_config.json")
    parser.add_argument("--workers", type=int, default=None, help="Worker processes (default: auto up to 8)")
    parser.add_argument("--quality", choices=["balanced", "cubic"], default="balanced", help="Warp interpolation")
    args = parser.parse_args()

    out_mp4 = Path(args.output).expanduser().resolve()
    qa_sheet = Path(args.qa_sheet).expanduser().resolve() if args.qa_sheet else None
    split_method = None

    if args.config:
        cfg_path = Path(args.config).expanduser().resolve()
        cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        base_layers_dir = cfg_path.parent / "layers"
        if not base_layers_dir.exists():
            base_layers_dir = cfg_path.parent
    elif args.layers_dir:
        base_layers_dir = Path(args.layers_dir).expanduser().resolve()
        layer_files = sorted(
            [p for p in base_layers_dir.glob("*.png") if not p.name.lower().startswith("qa_")],
            key=_natural_sort_key,
        )
        cfg = build_auto_config(
            layer_files, out_mp4,
            intensity=args.intensity, camera=args.camera or "figure8_loop",
            fps=args.fps, duration=args.duration, aspect=args.aspect,
            width=args.width, height=args.height, fx=args.fx,
            fx_count=args.fx_count, vignette=args.vignette,
        )
    else:
        img_path = Path(args.single_image).expanduser().resolve()
        base_layers_dir = out_mp4.parent / f"{out_mp4.stem}_layers"
        layer_files, split_method = split_single_image_local(img_path, base_layers_dir)
        cfg = build_auto_config(
            layer_files, out_mp4,
            intensity=args.intensity, camera=args.camera or "figure8_loop",
            fps=args.fps, duration=args.duration, aspect=args.aspect,
            width=args.width, height=args.height, fx=args.fx,
            fx_count=args.fx_count, vignette=args.vignette,
        )

    if args.save_config:
        cfg_out = Path(args.save_config).expanduser().resolve()
        cfg_out.parent.mkdir(parents=True, exist_ok=True)
        cfg_out.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    res = render_scene(
        cfg=cfg,
        base_layers_dir=base_layers_dir,
        out_mp4=out_mp4,
        qa_sheet=qa_sheet,
        workers=args.workers,
        quality=args.quality,
        camera_override=args.camera,
    )
    if split_method:
        res["local_split_method"] = split_method
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Satellite Route Map Data Fetcher (Zero API Key)
Part of video-pro-toolkit — feeds `templates/satellite_route_map.html`.

Given a lightweight route-story spec JSON (waypoints, camera keyframes,
polaroids, highway shields, summary items), this script:
  1. Fetches real driving road geometry from OSRM (OpenStreetMap).
  2. Fetches real terrain elevation profile from Open-Meteo Elevation API.
  3. Downloads & stitches Esri World Imagery satellite tiles (with shared disk cache)
     into a crisp local JPEG with exact Web Mercator pixel bounds for 1:1 projection.
  4. Optionally fetches major river geometries via Overpass API.
  5. Writes a self-contained compiled props JSON ready for `hf_render.py --template satellite_route_map`.

Usage:
  python satellite_route_fetch.py --spec route_spec.json --out-dir ./build --out-props ./build/props_compiled.json
"""

import argparse
import concurrent.futures
import io
import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

TILE_CACHE_DIR = Path(r"C:\Users\wiroa\.gemini\config\shared\video_assets_cache\sat_tiles")
USER_AGENT = "AntigravityVideoProToolkit/1.0 (https://local.antigravity)"


def latlon_to_world_px(lat: float, lon: float, zoom: int) -> Tuple[float, float]:
    """Convert WGS84 (lat, lon) to Web Mercator global pixel coordinates at zoom level."""
    lat_clamped = max(-85.05112878, min(85.05112878, lat))
    siny = math.sin(math.radians(lat_clamped))
    n = 256.0 * (2 ** zoom)
    x = (lon + 180.0) / 360.0 * n
    y = (0.5 - math.log((1.0 + siny) / (1.0 - siny)) / (4.0 * math.pi)) * n
    return x, y


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2.0) ** 2
    )
    return 2.0 * r * math.asin(math.sqrt(min(1.0, a)))


def http_get_json(url: str, timeout: float = 20.0) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_osrm_route(waypoints: List[List[float]]) -> Tuple[List[List[float]], float]:
    """Fetch real road polyline [[lat, lon], ...] and distance_km from OSRM."""
    if len(waypoints) < 2:
        return waypoints, 0.0
    coords_str = ";".join(f"{lon:.6f},{lat:.6f}" for lat, lon in waypoints)
    url = (
        f"https://router.project-osrm.org/route/v1/driving/{coords_str}"
        "?overview=full&geometries=geojson"
    )
    try:
        data = http_get_json(url, timeout=20.0)
        routes = data.get("routes") or []
        if routes:
            geom = routes[0]["geometry"]["coordinates"]  # [[lon, lat], ...]
            pts = [[round(lat, 6), round(lon, 6)] for lon, lat in geom]
            dist_km = round(float(routes[0].get("distance", 0.0)) / 1000.0, 1)
            # Downsample gently if very dense (> 700 points) while keeping endpoints
            if len(pts) > 700:
                step = len(pts) / 650.0
                sampled = [pts[int(i * step)] for i in range(650)]
                if sampled[-1] != pts[-1]:
                    sampled.append(pts[-1])
                pts = sampled
            return pts, dist_km
    except Exception as exc:
        print(f"[WARN] OSRM fetch failed ({exc}); falling back to straight waypoints.", file=sys.stderr)

    # Fallback: straight-line distance
    total = sum(
        haversine_km(waypoints[i][0], waypoints[i][1], waypoints[i + 1][0], waypoints[i + 1][1])
        for i in range(len(waypoints) - 1)
    )
    return waypoints, round(total, 1)


def fetch_elevation_profile(pts: List[List[float]], samples: int = 24) -> List[Dict[str, float]]:
    """Sample route points and fetch elevation (meters) from Open-Meteo Elevation API."""
    if len(pts) < 2:
        return []
    # Compute cumulative distances
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + haversine_km(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]))
    total_km = cum[-1]
    if total_km <= 0:
        return []

    sample_indices = []
    for s in range(samples):
        target_d = total_km * (s / max(1, samples - 1))
        idx = 0
        while idx < len(cum) - 1 and cum[idx] < target_d:
            idx += 1
        sample_indices.append(idx)

    lats = ",".join(f"{pts[i][0]:.5f}" for i in sample_indices)
    lons = ",".join(f"{pts[i][1]:.5f}" for i in sample_indices)
    url = f"https://api.open-meteo.com/v1/elevation?latitude={lats}&longitude={lons}"
    try:
        data = http_get_json(url, timeout=15.0)
        elevs = data.get("elevation") or []
        if len(elevs) == len(sample_indices):
            return [
                {"km": round(cum[idx], 2), "m": round(float(el), 1)}
                for idx, el in zip(sample_indices, elevs)
            ]
    except Exception as exc:
        print(f"[WARN] Elevation fetch failed ({exc}).", file=sys.stderr)
    return []


def fetch_rivers_overpass(min_lat: float, min_lon: float, max_lat: float, max_lon: float) -> List[List[List[float]]]:
    """Fetch major named rivers inside bbox via Overpass API (best-effort)."""
    query = (
        f"[out:json][timeout:12];"
        f'(way["waterway"="river"]["name"]({min_lat:.4f},{min_lon:.4f},{max_lat:.4f},{max_lon:.4f}););'
        f"out geom;"
    )
    url = "https://overpass-api.de/api/interpreter?data=" + urllib.parse.quote(query)
    try:
        data = http_get_json(url, timeout=15.0)
        rivers: List[List[List[float]]] = []
        for el in data.get("elements", [])[:120]:
            geom = el.get("geometry") or []
            if len(geom) >= 2:
                # Thin every 2nd point for lightweight rendering
                step = 2 if len(geom) > 20 else 1
                line = [[round(p["lat"], 5), round(p["lon"], 5)] for p in geom[::step]]
                if line[-1] != [round(geom[-1]["lat"], 5), round(geom[-1]["lon"], 5)]:
                    line.append([round(geom[-1]["lat"], 5), round(geom[-1]["lon"], 5)])
                rivers.append(line)
        return rivers
    except Exception as exc:
        print(f"[WARN] Overpass river fetch skipped ({exc}).", file=sys.stderr)
        return []


def fetch_single_tile(z: int, x: int, y: int, style: str = "esri_imagery") -> Tuple[int, int, Optional[Image.Image]]:
    cache_path = TILE_CACHE_DIR / style / str(z) / str(x) / f"{y}.jpg"
    if cache_path.exists():
        try:
            return x, y, Image.open(cache_path).convert("RGB")
        except Exception:
            pass

    if style == "esri_imagery":
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    else:
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}"

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15.0) as resp:
            raw = resp.read()
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(cache_path, "JPEG", quality=92)
        return x, y, img
    except Exception as exc:
        print(f"[WARN] Tile {z}/{x}/{y} failed: {exc}", file=sys.stderr)
        return x, y, None


def choose_optimal_zoom(
    min_lat: float, min_lon: float, max_lat: float, max_lon: float, target_px: int = 2400
) -> int:
    for z in range(13, 6, -1):
        x0, y0 = latlon_to_world_px(max_lat, min_lon, z)
        x1, y1 = latlon_to_world_px(min_lat, max_lon, z)
        span = max(abs(x1 - x0), abs(y1 - y0))
        if span <= target_px:
            return max(8, min(13, z))
    return 8


def stitch_satellite_basemap(
    min_lat: float,
    min_lon: float,
    max_lat: float,
    max_lon: float,
    out_img_path: Path,
    zoom: Optional[int] = None,
    tile_style: str = "esri_imagery",
) -> Dict[str, Any]:
    """Download and stitch satellite tiles covering bbox into a single local JPEG."""
    if zoom is None:
        zoom = choose_optimal_zoom(min_lat, min_lon, max_lat, max_lon, target_px=2560)

    wx0, wy0 = latlon_to_world_px(max_lat, min_lon, zoom)
    wx1, wy1 = latlon_to_world_px(min_lat, max_lon, zoom)

    tx0 = int(math.floor(wx0 / 256.0))
    ty0 = int(math.floor(wy0 / 256.0))
    tx1 = int(math.floor(wx1 / 256.0))
    ty1 = int(math.floor(wy1 / 256.0))

    cols = tx1 - tx0 + 1
    rows = ty1 - ty0 + 1
    # Guard against excessive tile counts
    while cols * rows > 160 and zoom > 7:
        zoom -= 1
        wx0, wy0 = latlon_to_world_px(max_lat, min_lon, zoom)
        wx1, wy1 = latlon_to_world_px(min_lat, max_lon, zoom)
        tx0, ty0 = int(math.floor(wx0 / 256.0)), int(math.floor(wy0 / 256.0))
        tx1, ty1 = int(math.floor(wx1 / 256.0)), int(math.floor(wy1 / 256.0))
        cols, rows = tx1 - tx0 + 1, ty1 - ty0 + 1

    print(f"[sat_fetch] Stitching {cols}x{rows} ({cols * rows} tiles) at z={zoom} ({cols * 256}x{rows * 256}px)...")
    canvas = Image.new("RGB", (cols * 256, rows * 256), (24, 32, 22))

    coords = [(x, y) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        futs = [pool.submit(fetch_single_tile, zoom, x, y, tile_style) for x, y in coords]
        for fut in concurrent.futures.as_completed(futs):
            x, y, tile_img = fut.result()
            if tile_img is not None:
                canvas.paste(tile_img, ((x - tx0) * 256, (y - ty0) * 256))

    out_img_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_img_path, "JPEG", quality=90, optimize=True)

    return {
        "image_path": str(out_img_path.resolve()),
        "zoom": zoom,
        "origin_world_x": tx0 * 256,
        "origin_world_y": ty0 * 256,
        "width": cols * 256,
        "height": rows * 256,
        "min_lat": min_lat,
        "min_lon": min_lon,
        "max_lat": max_lat,
        "max_lon": max_lon,
    }


def compile_spec(spec: Dict[str, Any], out_dir: Path, fetch_rivers: bool = False) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    compiled = json.loads(json.dumps(spec))

    all_lats: List[float] = []
    all_lons: List[float] = []

    # 1. Resolve OSRM road polylines for each route
    for rt in compiled.get("routes", []):
        if rt.get("points") and not rt.get("use_osrm", False):
            pts = rt["points"]
        else:
            wps = rt.get("waypoints") or rt.get("points") or []
            if rt.get("use_osrm", True) and len(wps) >= 2:
                pts, dist_km = fetch_osrm_route(wps)
                rt["points"] = pts
                if "distance_km" not in rt:
                    rt["distance_km"] = dist_km
                print(f"[sat_fetch] Route '{rt.get('id', '?')}': {len(pts)} pts, {dist_km} km")
            else:
                rt["points"] = wps
                pts = wps

        for lat, lon in rt.get("points", []):
            all_lats.append(lat)
            all_lons.append(lon)

        # Optional real elevation profile
        if rt.get("fetch_elevation") and len(rt.get("points", [])) >= 2:
            prof = fetch_elevation_profile(rt["points"], samples=26)
            if prof:
                rt["elevation_profile"] = prof
                max_m = max(p["m"] for p in prof)
                total_km = prof[-1]["km"]
                rt["elevation_max_m"] = round(max_m)
                rt["elevation_total_km"] = round(total_km, 1)
                print(f"[sat_fetch] Elevation '{rt.get('id', '?')}': {total_km:.1f} km, peak {max_m:.0f} m")

    # Collect coords from pins, polaroids, shields, camera keyframes
    for key in ("pins", "polaroids", "shields"):
        for item in compiled.get(key, []):
            if "lat" in item and "lon" in item:
                all_lats.append(float(item["lat"]))
                all_lons.append(float(item["lon"]))
    for kf in compiled.get("camera_keyframes", []):
        if "lat" in kf and "lon" in kf:
            all_lats.append(float(kf["lat"]))
            all_lons.append(float(kf["lon"]))

    if not all_lats:
        raise ValueError("No coordinates found in spec (routes/pins/camera_keyframes).")

    lat_span = max(0.25, max(all_lats) - min(all_lats))
    lon_span = max(0.25, max(all_lons) - min(all_lons))
    pad_frac = float(compiled.get("bbox_pad", 0.38))
    min_lat = min(all_lats) - lat_span * pad_frac
    max_lat = max(all_lats) + lat_span * pad_frac
    min_lon = min(all_lons) - lon_span * pad_frac
    max_lon = max(all_lons) + lon_span * pad_frac

    # 2. Stitch satellite basemap
    basemap_path = out_dir / "satellite_basemap.jpg"
    basemap_meta = stitch_satellite_basemap(
        min_lat,
        min_lon,
        max_lat,
        max_lon,
        basemap_path,
        zoom=compiled.get("tile_zoom"),
        tile_style=compiled.get("tile_style", "esri_imagery"),
    )
    compiled["basemap"] = basemap_meta

    # 3. Optional real rivers
    if fetch_rivers or compiled.get("fetch_rivers", False):
        rivers = fetch_rivers_overpass(min_lat, min_lon, max_lat, max_lon)
        if rivers:
            compiled["rivers"] = rivers
            print(f"[sat_fetch] Rivers fetched: {len(rivers)} waterways")

    return compiled


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch satellite basemap + OSRM routes + elevation for satellite_route_map.")
    parser.add_argument("--spec", required=True, help="Path to route spec JSON")
    parser.add_argument("--out-dir", required=True, help="Output directory for basemap JPEG & compiled props")
    parser.add_argument("--out-props", default=None, help="Path to write compiled props JSON (default: <out-dir>/props_compiled.json)")
    parser.add_argument("--fetch-rivers", action="store_true", help="Also fetch named rivers from Overpass API")
    args = parser.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    out_dir = Path(args.out_dir).resolve()
    compiled = compile_spec(spec, out_dir, fetch_rivers=args.fetch_rivers)

    out_props = Path(args.out_props).resolve() if args.out_props else (out_dir / "props_compiled.json")
    out_props.parent.mkdir(parents=True, exist_ok=True)
    out_props.write_text(json.dumps(compiled, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[sat_fetch] Compiled props -> {out_props}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Thai Geo & History Story Map Engine Reference (`thai-geo-story-reel`)

## 1. Thailand boundary data
- Fetch the [geoBoundaries Thailand ADM1 metadata](https://www.geoboundaries.org/api/current/gbOpen/THA/ADM1/) and follow its `simplifiedGeometryGeoJSON` URL. Save it as `thailand_provinces.geojson` in the render project. Use `feature.properties.shapeName` for province labels; verify spellings and any aliases.
- For district or subdistrict stories, verify the place and coordinates against a reliable map or Thai government source. Keep dates and references with the project. Show a marker for an approximate place when verified boundary geometry is unavailable.
- Credit geoBoundaries and OpenStreetMap contributors and follow the dataset license in the metadata when sharing the result.

## 2. Vintage Map Projection & Camera Math
Use equirectangular projection adjusted for Thailand's average latitude (`cos(13.5°) ≈ 0.972`, or local `cos(centerLat * PI / 180)`):
```js
function project(lng, lat, cam) {
  const cosLat = Math.cos(cam.lat * Math.PI / 180);
  const pxPerDeg = cam.zoom; // e.g., 420–1400 px per degree
  const x = W * 0.5 + (lng - cam.lng) * cosLat * pxPerDeg;
  const y = H * 0.44 - (lat - cam.lat) * pxPerDeg;
  return [x, y];
}
```
- **Camera Interpolation:** Smoothstep / cubic-in-out between each act's `{lng, lat, zoom}` keyframes so the map glides effortlessly across regions.
- **Haversine Distance (Real Straight-Line km):**
```js
function haversineKm(lat1, lng1, lat2, lng2) {
  const R = 6371, rad = Math.PI / 180;
  const dLat = (lat2 - lat1) * rad, dLng = (lng2 - lng1) * rad;
  const a = Math.sin(dLat/2)**2 + Math.cos(lat1*rad)*Math.cos(lat2*rad)*Math.sin(dLng/2)**2;
  return Math.round(2 * R * Math.asin(Math.sqrt(a)));
}
```

## 3. Color Palette Tokens
- `OCEAN`: `#89A4B3` (subtle gradient `#7E9AA9` to `#93AEBC`)
- `LAND_BASE`: `#D8CAA8` (neighboring provinces & surrounding landmass)
- `LAND_GOLD`: `#E6BB4D` (highlighted province of interest)
- `LAND_GOLD_ALT`: `#DEC074` (secondary comparison province)
- `LAND_CRIMSON`: `#B84437` (focused district / island / special zone)
- `BORDER_INK`: `#2B2824`
- `TITLE_GOLD`: `#E8C55A`
- `BADGE_CRIMSON`: `#C03E32`
- `SUBTITLE_BG`: `#FFFFFF` with `3px` `#1E1B18` stroke + subtle `4px` offset shadow

## 4. Layout Safe Zones (`1080 × 1920`)
- **Top Safe Margin:** `y: 120–240px` — Top badge (`ระยะเส้นตรงโดยประมาณ` or `บันทึกเล่าว่า...`) on center-left; Inset Thailand Mini-Map (`210×265px`) at top-right (`x: 820, y: 120`).
- **Map & Illustration Stage:** `y: 0–1920px` full-bleed canvas, focal point centered around `y: 800–960px`.
- **Two Chibi Thai Narrators:** Left at `x: 195, y: 1265`, Right at `x: 885, y: 1265` (scale ~1.0, total height ~270px, standing just above the subtitle card so they never block central map pins).
- **Subtitle Box:** Centered at `y: 1475px`, max width `940px`, padding `18px 34px`, rounded `12px`, `44px` bold Thai font (`Sarabun` / `IBM Plex Sans Thai`).
- **Footer / Watermark:** `y: 1815px` subtle `@yourhandle` + tiny caption note (`ตำแหน่งโดยประมาณเพื่อการเล่าเรื่อง`). Zero raw timestamps.

## 5. HyperFrames Deterministic Seeking
Register `window.__timelines['main']` and `window.__hfSeek = (t) => renderFrame(t);` (plus `hf-seek` listener) so every frame at `t` seconds is 100% deterministic with zero `Date.now()` or `Math.random()` drift.

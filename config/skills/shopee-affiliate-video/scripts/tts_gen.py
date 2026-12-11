"""Shopee Affiliate Video — Optional Free Auto-TTS Generator (Microsoft edge-tts).
Supports Thai & English natural neural voices with zero API key required.

Usage:
    python tts_gen.py --text "สวัสดีครับ วันนี้มีของดีมาป้ายยา" --voice th-female --out vo.mp3
    python tts_gen.py --text-file script.txt --voice th-male --rate "+8%" --out vo.mp3
"""
import argparse
import asyncio
import json
import subprocess
import sys

VOICE_PRESETS = {
    "th-female": "th-TH-PremwadeeNeural",
    "th-male": "th-TH-NiwatNeural",
    "en-female": "en-US-JennyNeural",
    "en-male": "en-US-GuyNeural",
}


def probe_duration(path):
    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", path,
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    try:
        return round(float((res.stdout or "").strip()), 2)
    except ValueError:
        return None


async def synthesize(text, voice, rate, pitch, out_path):
    try:
        import edge_tts
    except ImportError:
        print(
            "Error: 'edge-tts' is not installed. Run: pip install edge-tts",
            file=sys.stderr,
        )
        sys.exit(1)

    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(out_path)


def main():
    parser = argparse.ArgumentParser(description="Generate Thai/EN voiceover via edge-tts.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Direct narration text")
    group.add_argument("--text-file", help="Path to UTF-8 script text file")
    parser.add_argument(
        "--voice", default="th-female",
        help="Preset (th-female, th-male, en-female, en-male) or full edge-tts voice ID",
    )
    parser.add_argument("--rate", default="+6%", help="Speaking rate, e.g. '+6%', '+0%', '-5%'")
    parser.add_argument("--pitch", default="+0Hz", help="Pitch offset, e.g. '+0Hz', '+2Hz'")
    parser.add_argument("--out", default="vo.mp3", help="Output MP3 path")
    args = parser.parse_args()

    if args.text_file:
        with open(args.text_file, "r", encoding="utf-8") as f:
            text = " ".join(line.strip() for line in f if line.strip())
    else:
        text = args.text.strip()

    if not text:
        print("Error: narration text is empty.", file=sys.stderr)
        sys.exit(1)

    voice = VOICE_PRESETS.get(args.voice.lower(), args.voice)
    asyncio.run(synthesize(text, voice, args.rate, args.pitch, args.out))
    dur = probe_duration(args.out)
    print(json.dumps({"out": args.out, "voice": voice, "duration": dur}, ensure_ascii=False))


if __name__ == "__main__":
    main()

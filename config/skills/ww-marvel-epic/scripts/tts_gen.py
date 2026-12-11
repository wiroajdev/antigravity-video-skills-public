"""Free local Auto-TTS voiceover generator (Microsoft edge-tts) for Paul Kimmy Netflix-Style Pipeline.

Supports Thai (Niwat / Premwadee) and English documentary narrator voices,
with automatic duration probing via ffprobe.

Usage:
  python tts_gen.py script.txt vo.mp3 --voice th-male --rate -5%
  python tts_gen.py script.txt vo.mp3 --voice en-male --rate -4%
"""
import argparse
import asyncio
import subprocess
import sys

VOICES = {
    "th-male": "th-TH-NiwatNeural",
    "th-female": "th-TH-PremwadeeNeural",
    "en-male": "en-US-AndrewNeural",
    "en-female": "en-US-AriaNeural",
}


async def generate(text, out_path, voice, rate, pitch):
    try:
        import edge_tts
    except ImportError:
        sys.exit("edge-tts is not installed. Run: pip install edge-tts")

    communicate = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(out_path)


def probe_duration(audio_path):
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", audio_path,
            ],
            text=True,
        ).strip()
        return float(out)
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description="Generate free documentary voiceover via edge-tts.")
    parser.add_argument("script_file", help="Path to clean UTF-8 voiceover text file")
    parser.add_argument("out", help="Output audio path (.mp3)")
    parser.add_argument("--voice", default="th-male", help="Preset (th-male, th-female, en-male, en-female) or full edge-tts voice name")
    parser.add_argument("--rate", default="-4%", help="Speaking rate adjustment (default: -4%% for documentary pacing)")
    parser.add_argument("--pitch", default="-2Hz", help="Pitch adjustment (default: -2Hz for deeper narrator tone)")
    args = parser.parse_args()

    voice_name = VOICES.get(args.voice, args.voice)
    with open(args.script_file, "r", encoding="utf-8") as f:
        text = f.read().strip()

    if not text:
        sys.exit("Script file is empty.")

    asyncio.run(generate(text, args.out, voice_name, args.rate, args.pitch))
    dur = probe_duration(args.out)
    if dur is not None:
        print(f"Voiceover saved: {args.out} ({dur:.2f}s, voice={voice_name})")
    else:
        print(f"Voiceover saved: {args.out} (voice={voice_name})")


if __name__ == "__main__":
    main()

"""Shopee Affiliate Video — Cross-Platform Audio Mixer & H.264 Muxer (Windows/macOS/Linux).
Sidechain-ducks SFX bed (and optional custom BGM) under voiceover, normalizes to -14 LUFS,
and encodes shareable 1080p H.264/AAC MP4 with +faststart.

Usage:
    python mix_and_mux.py raw_video.mp4 vo.mp3 bed.wav final_shopee_1080p.mp4
    python mix_and_mux.py raw_video.mp4 vo.mp3 bed.wav final.mp4 --bgm music.mp3 --bgm-db -18
"""
import argparse
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description="Mix voiceover, SFX bed, optional BGM, and mux to MP4.")
    parser.add_argument("video", help="Rendered raw video MP4")
    parser.add_argument("voiceover", help="Voiceover audio MP3/WAV")
    parser.add_argument("bed", help="Synthesized SFX/mood bed WAV")
    parser.add_argument("output", help="Final output MP4")
    parser.add_argument("--bgm", default=None, help="Optional custom background music MP3/WAV")
    parser.add_argument("--bgm-db", type=float, default=-18.0, help="BGM volume in dB before ducking")
    parser.add_argument("--crf", type=int, default=22, help="H.264 CRF quality (lower=higher quality)")
    args = parser.parse_args()

    cmd = ["ffmpeg", "-y", "-i", args.video, "-i", args.voiceover, "-i", args.bed]

    if args.bgm:
        cmd += ["-stream_loop", "-1", "-i", args.bgm]
        fc = (
            "[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,asplit=2[vo][vo_sc];"
            "[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[bed];"
            f"[3:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={args.bgm_db}dB[bgm];"
            "[bed][bgm]amix=inputs=2:duration=first:normalize=0[bg_all];"
            "[bg_all][vo_sc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=220[bg_duck];"
            "[vo][bg_duck]amix=inputs=2:duration=longest:normalize=0,"
            "loudnorm=I=-14:TP=-1.5:LRA=9[aout]"
        )
    else:
        fc = (
            "[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,asplit=2[vo][vo_sc];"
            "[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[bed];"
            "[bed][vo_sc]sidechaincompress=threshold=0.03:ratio=4.5:attack=15:release=220[bed_duck];"
            "[vo][bed_duck]amix=inputs=2:duration=longest:normalize=0,"
            "loudnorm=I=-14:TP=-1.5:LRA=9[aout]"
        )

    cmd += [
        "-filter_complex", fc,
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(args.crf), "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        args.output,
    ]

    res = subprocess.run(cmd)
    if res.returncode != 0:
        sys.exit(res.returncode)
    print(f"Delivered {args.output}")


if __name__ == "__main__":
    main()

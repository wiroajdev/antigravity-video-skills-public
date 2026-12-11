"""Cross-platform Python FFmpeg mixer for Paul Kimmy Netflix-Style Pipeline.

Sidechain-ducks the synthesized sound bed (and optional cinematic BGM) under
the voiceover, normalizes loudness to -14 LUFS (YouTube standard), and outputs
a shareable H.264/AAC 1080p MP4 (CRF 24, +faststart).

Usage:
  python mix_and_mux.py video.mp4 voiceover.mp3 bed.wav final_netflix_1080p.mp4
  python mix_and_mux.py video.mp4 voiceover.wav bed.wav final_netflix_1080p.mp4 --bgm music.mp3
"""
import argparse
import subprocess
import sys


def mix_and_mux(video_path, vo_path, bed_path, out_path, bgm_path=None, bgm_vol=0.14, crf=24):
    if bgm_path:
        fc = (
            f"[1:a]aresample=48000,asplit=3[v1][v2][v3];"
            f"[2:a]aformat=channel_layouts=stereo[b];"
            f"[b][v1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[bd];"
            f"[3:a]aresample=48000,volume={bgm_vol}[m];"
            f"[m][v2]sidechaincompress=threshold=0.04:ratio=8:attack=25:release=350[md];"
            f"[bd][md][v3]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
        )
        cmd = [
            "ffmpeg", "-loglevel", "error", "-y",
            "-i", video_path, "-i", vo_path, "-i", bed_path, "-stream_loop", "-1", "-i", bgm_path,
            "-filter_complex", fc,
            "-map", "0:v", "-map", "[a]",
            "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", out_path,
        ]
    else:
        fc = (
            "[1:a]aresample=48000,asplit=2[v1][v2];"
            "[2:a]aformat=channel_layouts=mono[b];"
            "[b][v1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[bd];"
            "[bd][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
        )
        cmd = [
            "ffmpeg", "-loglevel", "error", "-y",
            "-i", video_path, "-i", vo_path, "-i", bed_path,
            "-filter_complex", fc,
            "-map", "0:v", "-map", "[a]",
            "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", out_path,
        ]

    subprocess.run(cmd, check=True)
    print(f"Final 1080p master (-14 LUFS) written to: {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Sidechain-duck sound bed under voiceover and mux to -14 LUFS MP4.")
    parser.add_argument("video", help="Input rendered video (raw_video.mp4 or hybrid_video.mp4)")
    parser.add_argument("voiceover", help="Voiceover audio (.mp3 or .wav)")
    parser.add_argument("bed", help="Synthesized sound bed (.wav from sound_bed.py)")
    parser.add_argument("out", help="Final output MP4 path")
    parser.add_argument("--bgm", default=None, help="Optional background music track")
    parser.add_argument("--bgm-vol", type=float, default=0.14, help="BGM volume before ducking (default 0.14)")
    parser.add_argument("--crf", type=int, default=24, help="H.264 CRF quality (default 24)")
    args = parser.parse_args()

    mix_and_mux(args.video, args.voiceover, args.bed, args.out, args.bgm, args.bgm_vol, args.crf)


if __name__ == "__main__":
    main()

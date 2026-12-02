#!/usr/bin/env python3
"""Deterministically render original 12 fps SVG poses to a 1080x1920 H.264 MP4.

No manual screen recording, external image files, or stock audio required.
"""

import argparse
import array
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

from build_preview import build_preview
from browser_utils import launch_chromium


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Missing {name}. On macOS: brew install ffmpeg")
    return path


def generate_percussion(target: Path, shot_starts: list[float], seconds: float, sample_rate: int = 22050) -> None:
    """Create quiet percussive taps as deterministic PCM samples, not samples/files."""
    count = int(math.ceil(seconds * sample_rate))
    samples = array.array("h", [0]) * count
    hit_length = int(0.18 * sample_rate)
    for start in shot_starts:
        begin = round(start * sample_rate)
        phase = 0.0
        for step in range(hit_length):
            index = begin + step
            if index >= count:
                break
            pos = step / hit_length
            hz = 105 * ((55 / 105) ** pos)
            phase += 2 * math.pi * hz / sample_rate
            envelope = (1 - pos) ** 3.5
            # Low-pitched soft drum with a tiny deterministic transient.
            transient = math.sin(step * 2.41421356237) * (1 - pos) ** 28 * 0.13
            value = (math.sin(phase) + transient) * 3500 * envelope
            samples[index] = max(-32768, min(32767, samples[index] + int(value)))
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(target), "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(sample_rate)
        sound.writeframes(samples.tobytes())


def export(project: Path, output: Path | None = None, voiceover: Path | None = None, max_seconds: float | None = None) -> Path:
    from playwright.sync_api import sync_playwright

    project = project.resolve()
    preview = build_preview(project, allow_draft=False)
    config = json.loads((project / "project.json").read_text(encoding="utf-8"))
    shots = json.loads((project / "shots.json").read_text(encoding="utf-8"))
    seconds = float(config["duration_seconds"])
    if max_seconds is not None:
        if max_seconds <= 0 or max_seconds > seconds:
            raise ValueError(f"--max-seconds must be greater than zero and at most {seconds}")
        seconds = min(seconds, max_seconds)
    frames_exact = seconds * config["draw_fps"]
    if abs(frames_exact - round(frames_exact)) > 1e-6:
        raise ValueError("Rendering seconds must be an integer number of 12 fps frames")
    total_frames = round(frames_exact)
    output = (output or project / "video.mp4").expanduser().resolve()
    if not output.parent.is_dir():
        output.parent.mkdir(parents=True, exist_ok=True)
    if voiceover is not None:
        voiceover = voiceover.expanduser().resolve()
        if not voiceover.is_file():
            raise FileNotFoundError(f"voiceover not found: {voiceover}")
    ffmpeg = require_binary("ffmpeg")
    starts = []
    cumulative = 0.0
    for shot in shots:
        starts.append(cumulative)
        cumulative += shot["duration"]

    # All intermediate media are isolated and removed after successful muxing.
    with tempfile.TemporaryDirectory(prefix=".svg-cartoon-", dir=project) as temp_name:
        temp = Path(temp_name)
        silent_video = temp / "silent.mp4"
        percussion = temp / "drums.wav"
        generate_percussion(percussion, starts, seconds)
        encoder_args = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "image2pipe", "-framerate", "12", "-vcodec", "png", "-i", "pipe:0",
            "-vf", "fps=30,format=yuv420p", "-c:v", "libx264",
            "-preset", "fast", "-crf", "20", "-movflags", "+faststart", "-an", str(silent_video),
        ]
        print(f"Rendering {total_frames} vector frames: 1080x1920 @ 12 draw fps → 30 fps H.264", flush=True)
        with sync_playwright() as playwright:
            browser = launch_chromium(playwright)
            try:
                page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
                page.set_content(preview.read_text(encoding="utf-8"), wait_until="load")
                page.evaluate("window.setExportMode(1)")
                encoder = subprocess.Popen(encoder_args, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                try:
                    assert encoder.stdin is not None
                    for frame in range(total_frames):
                        page.evaluate("t => window.renderAt(t)", frame / 12)
                        png = page.screenshot(type="png", full_page=False, animations="disabled")
                        encoder.stdin.write(png)
                        if (frame + 1) % 60 == 0 or frame + 1 == total_frames:
                            print(f"  encoded {frame+1} / {total_frames} drawn frames", flush=True)
                    encoder.stdin.close()
                    err = encoder.stderr.read().decode("utf-8", errors="replace") if encoder.stderr else ""
                    rc = encoder.wait()
                except Exception:
                    if encoder.stdin and not encoder.stdin.closed:
                        encoder.stdin.close()
                    encoder.kill()
                    encoder.wait()
                    raise
                if rc != 0:
                    raise RuntimeError(f"FFmpeg video encode failed (code {rc}):\n{err[-3000:]}")
            finally:
                browser.close()

        mux_args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(silent_video), "-i", str(percussion)]
        if voiceover is not None:
            mux_args += ["-i", str(voiceover), "-filter_complex", "[1:a]volume=0.5[drum];[2:a]volume=1.0[voice];[voice][drum]amix=inputs=2:duration=longest:dropout_transition=0[a]", "-map", "0:v:0", "-map", "[a]"]
        else:
            mux_args += ["-map", "0:v:0", "-map", "1:a:0"]
        mux_args += ["-t", f"{seconds:.6f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(output)]
        subprocess.run(mux_args, check=True, capture_output=True, text=True)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("Output video missing or empty")
    probe = shutil.which("ffprobe")
    if probe:
        completed = subprocess.run([probe, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(output)], check=True, capture_output=True, text=True)
        info = json.loads(completed.stdout)
        video = next((x for x in info["streams"] if x.get("codec_type") == "video"), {})
        audio = next((x for x in info["streams"] if x.get("codec_type") == "audio"), {})
        if (video.get("codec_name"), video.get("width"), video.get("height")) != ("h264", 1080, 1920):
            raise RuntimeError(f"Export failed dimension/codec check: {video}")
        if audio.get("codec_name") != "aac":
            raise RuntimeError(f"Export failed AAC audio check: {audio}")
        print(f"Verified {video['width']}x{video['height']} H.264 + AAC, {info['format'].get('duration')}s", flush=True)
    print(f"MP4: {output} ({output.stat().st_size / (1024*1024):.1f} MiB)", flush=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--voiceover", type=Path, default=None, help="Optional user-recorded voiceover, not stock audio")
    parser.add_argument("--max-seconds", type=float, help="Optional short QA sample, must be a multiple of 1/12 sec")
    args = parser.parse_args()
    try:
        export(args.project, args.output, args.voiceover, args.max_seconds)
    except Exception as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()

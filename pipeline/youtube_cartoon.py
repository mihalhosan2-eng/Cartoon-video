from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
import warnings
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

VIDEO_CONFIG = {
    "title": "ইসলামিক শিক্ষণীয় কার্টুন - সৎ কাম ও সুন্দর ব্যবহার",
    "width": 1920,
    "height": 1080,
    "aspect_ratio": "16:9",
    "fps": 30,
    "target_duration_seconds": 165,
    "background_audio": None,
    "external_audio_path": "assets/voiceover.mp3",
    "subtitle_path": "assets/voiceover.srt",
    "art_style_guide": (
        "Flat 2D vector cartoon inspired by South Asian reference art: soft dark outlines, "
        "muted warm tones, clean character proportions, completely new faces and outfits, "
        "no watermarks, no UI overlays."
    ),
}

SCENES = [
    {
        "scene": 1,
        "start_sec": 0,
        "duration_sec": 48,
        "image_file": "scene_01_mahalla_ball.png",
        "motion": "slow_zoom_in",
        "visual_prompt": (
            "16:9 flat 2D vector cartoon, warm late afternoon Bangladeshi mahalla, "
            "boy looking up at ball in mango tree, sister clapping, grandfather walking with stick."
        ),
        "caption": "সবর আর শুকরিয়া — মহল্লার বিকেল",
    },
    {
        "scene": 2,
        "start_sec": 48,
        "duration_sec": 45,
        "image_file": "scene_02_grocery_wallet.png",
        "motion": "slow_pan_right",
        "visual_prompt": (
            "16:9 flat 2D vector cartoon inside a cozy Bangladeshi grocery shop, "
            "two kids returning a brown leather wallet to a grateful shopkeeper."
        ),
        "caption": "আমানত রক্ষা — সততার পুরস্কার",
    },
    {
        "scene": 3,
        "start_sec": 93,
        "duration_sec": 22,
        "image_file": "scene_03_dastarkhwan_evening.png",
        "motion": "gentle_float",
        "visual_prompt": (
            "16:9 flat 2D vector cartoon evening family meal on dastarkhwan, "
            "mother reminding son to say Bismillah and eat with right hand."
        ),
        "caption": "বিসমিল্লাহ ও খাবারের আদব",
    },
    {
        "scene": 4,
        "start_sec": 115,
        "duration_sec": 50,
        "image_file": "scene_04_night_window.png",
        "motion": "slow_zoom_out",
        "visual_prompt": (
            "16:9 flat 2D vector cartoon night bedroom window with stars and crescent moon, "
            "father gently placing a hand on his son's shoulder."
        ),
        "caption": "ভালো কথা, সৎ কাম আর সুন্দর ব্যবহার",
    },
]

_TRANSCRIPTION_AD_PREFIX = (
    "(Ever wonder how people transcribe so fast? Scriptivox.com. It's free.)"
)
_TIMESTAMP_PATTERN = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})$")


@dataclass(frozen=True)
class SubtitleCue:
    start: float
    end: float
    text: str


def validate_scenes(scenes: list[dict[str, Any]] | None = None) -> int:
    items = SCENES if scenes is None else scenes
    if not items:
        raise ValueError("At least one scene is required")

    expected_start = 0
    for item in items:
        if item["start_sec"] != expected_start:
            raise ValueError(
                f"Scene {item['scene']} starts at {item['start_sec']}, expected {expected_start}"
            )
        if item["duration_sec"] <= 0:
            raise ValueError(f"Scene {item['scene']} must have a positive duration")
        expected_start += item["duration_sec"]

    return expected_start


def _parse_timestamp(value: str) -> float:
    match = _TIMESTAMP_PATTERN.match(value.strip())
    if match is None:
        raise ValueError(f"Invalid SRT timestamp: {value}")
    hours, minutes, seconds, milliseconds = (int(part) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000


def parse_srt(path: str | Path) -> list[SubtitleCue]:
    content = Path(path).read_text(encoding="utf-8-sig")
    cues = []

    for block in re.split(r"\n\s*\n", content.strip()):
        lines = block.splitlines()
        if not lines:
            continue
        timing_index = 1 if lines[0].strip().isdigit() else 0
        if len(lines) < timing_index + 2:
            continue

        start_text, end_text = (
            part.strip() for part in lines[timing_index].split("-->", 1)
        )
        start = _parse_timestamp(start_text)
        end = _parse_timestamp(end_text)
        if end <= start:
            raise ValueError(f"Invalid SRT cue duration: {start_text} --> {end_text}")

        text = "\n".join(lines[timing_index + 1 :]).strip()
        if text.startswith(_TRANSCRIPTION_AD_PREFIX):
            text = text[len(_TRANSCRIPTION_AD_PREFIX) :].strip()
        if text:
            cues.append(SubtitleCue(start=start, end=end, text=text))

    if not cues:
        raise ValueError(f"No subtitle cues found in {path}")
    return cues


def _format_srt_timestamp(seconds: float) -> str:
    total_milliseconds = int(round(seconds * 1000))
    hours, remainder = divmod(total_milliseconds, 3600000)
    minutes, remainder = divmod(remainder, 60000)
    secs, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def write_srt(path: str | Path, cues: list[SubtitleCue]) -> None:
    blocks = []
    for index, cue in enumerate(cues, start=1):
        blocks.append(
            f"{index}\n{_format_srt_timestamp(cue.start)} --> "
            f"{_format_srt_timestamp(cue.end)}\n{cue.text}"
        )
    Path(path).write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def _ffmpeg_executable() -> str:
    executable = shutil.which("ffmpeg")
    if executable:
        return executable
    try:
        import imageio_ffmpeg
    except ImportError as exc:
        raise RuntimeError("FFmpeg is required to burn SRT subtitles") from exc
    return imageio_ffmpeg.get_ffmpeg_exe()


def _burn_srt_subtitles(
    base_path: Path, subtitles_path: Path, output_path: Path, duration: int
) -> None:
    cues = parse_srt(subtitles_path)
    with tempfile.TemporaryDirectory() as tmp:
        cleaned_path = Path(tmp) / "subtitles.srt"
        write_srt(cleaned_path, cues)
        fonts_dir = Path(__file__).parent / "assets" / "fonts"
        subtitle_filter = f"subtitles=filename='{cleaned_path}'"
        if fonts_dir.is_dir():
            subtitle_filter += f":fontsdir='{fonts_dir}'"
        style = (
            "FontName=Noto Sans Bengali,FontSize=20,"
            "PrimaryColour=&H00FFFFFF,BackColour=&H80000000,"
            "OutlineColour=&H00000000,BorderStyle=3,Outline=1,Shadow=0,"
            "Alignment=2,MarginV=12"
        )
        subtitle_filter += f":force_style='{style}'"
        command = [
            _ffmpeg_executable(),
            "-y",
            "-i",
            str(base_path),
            "-vf",
            subtitle_filter,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            "-t",
            str(duration),
            str(output_path),
        ]
        subprocess.run(command, check=True)


def _load_moviepy() -> SimpleNamespace:
    try:
        from moviepy import (
            AudioFileClip,
            ColorClip,
            CompositeVideoClip,
            ImageClip,
            TextClip,
            concatenate_videoclips,
        )
    except ImportError:
        try:
            from moviepy.editor import (
                AudioFileClip,
                ColorClip,
                CompositeVideoClip,
                ImageClip,
                TextClip,
                concatenate_videoclips,
            )
        except ImportError as exc:
            raise RuntimeError(
                "MoviePy is required. Install pipeline/requirements.txt first."
            ) from exc

    return SimpleNamespace(
        AudioFileClip=AudioFileClip,
        ColorClip=ColorClip,
        CompositeVideoClip=CompositeVideoClip,
        ImageClip=ImageClip,
        TextClip=TextClip,
        concatenate_videoclips=concatenate_videoclips,
    )


def _set_duration(clip: Any, duration: float) -> Any:
    method = getattr(clip, "with_duration", None) or getattr(clip, "set_duration")
    return method(duration)


def _set_start(clip: Any, start: float) -> Any:
    method = getattr(clip, "with_start", None) or getattr(clip, "set_start")
    return method(start)


def _set_position(clip: Any, position: Any) -> Any:
    method = getattr(clip, "with_position", None) or getattr(clip, "set_position")
    return method(position)


def _set_audio(clip: Any, audio: Any) -> Any:
    method = getattr(clip, "with_audio", None) or getattr(clip, "set_audio")
    return method(audio)


def _resize_to_canvas(clip: Any, width: int, height: int) -> Any:
    method = getattr(clip, "resized", None) or getattr(clip, "resize")
    return method((width, height))


def _make_caption(
    TextClip: Any, text: str, duration: float, start: float = 0
) -> Any:
    options = {
        "color": "white",
        "bg_color": "rgba(0,0,0,0.55)",
        "method": "caption",
        "size": (1600, None),
    }
    try:
        clip = TextClip(text=text, font_size=44, **options)
    except TypeError:
        clip = TextClip(text, fontsize=44, **options)
    clip = _set_duration(_set_position(clip, ("center", 920)), duration)
    return _set_start(clip, start)


def _configured_asset_path(configured_path: str | None) -> Path | None:
    if not configured_path:
        return None
    path = Path(configured_path)
    if path.is_absolute():
        return path
    return Path(__file__).parent / path


def build_youtube_video(
    output_path: str = "youtube_cartoon_1080p_no_bgm.mp4",
    audio_path: str | None = None,
    subtitles_path: str | None = None,
    assets_dir: str | None = None,
    caption_mode: str = "srt",
) -> Path:
    total_duration = validate_scenes()
    if caption_mode not in {"srt", "scenes", "none"}:
        raise ValueError(f"Unknown caption mode: {caption_mode}")

    if audio_path is None:
        audio_file = _configured_asset_path(VIDEO_CONFIG["external_audio_path"])
    else:
        audio_file = Path(audio_path) if audio_path else None
    if audio_file is not None and not audio_file.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_file}")

    subtitle_file = None
    if caption_mode == "srt":
        if subtitles_path is None:
            subtitle_file = _configured_asset_path(VIDEO_CONFIG["subtitle_path"])
        else:
            subtitle_file = Path(subtitles_path) if subtitles_path else None
        if subtitle_file is None:
            raise ValueError("SRT caption mode requires a subtitle file")
        if not subtitle_file.is_file():
            raise FileNotFoundError(f"Subtitle file not found: {subtitle_file}")
        parse_srt(subtitle_file)

    moviepy = _load_moviepy()
    assets_path = Path(assets_dir) if assets_dir else Path(__file__).parent / "assets"
    width = VIDEO_CONFIG["width"]
    height = VIDEO_CONFIG["height"]
    clips = []

    for item in SCENES:
        duration = item["duration_sec"]
        base = moviepy.ColorClip(size=(width, height), color=(28, 32, 38), duration=duration)
        image_path = assets_path / item["image_file"]

        if image_path.is_file():
            image = moviepy.ImageClip(str(image_path))
            image = _resize_to_canvas(image, width, height)
            image = _set_duration(image, duration)
            scene_clip = moviepy.CompositeVideoClip([base, image], size=(width, height))
        else:
            warnings.warn(f"Scene image not found; using a solid background: {image_path}")
            scene_clip = base

        if caption_mode == "scenes":
            try:
                caption = _make_caption(moviepy.TextClip, item["caption"], duration)
            except Exception as exc:
                warnings.warn(f"Caption skipped for scene {item['scene']}: {exc}")
            else:
                scene_clip = moviepy.CompositeVideoClip(
                    [scene_clip, caption], size=(width, height)
                )

        clips.append(scene_clip)

    final_video = moviepy.concatenate_videoclips(clips, method="compose").without_audio()
    has_audio = audio_file is not None
    if audio_file is not None:
        final_video = _set_audio(final_video, moviepy.AudioFileClip(str(audio_file)))

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if caption_mode == "srt":
        with tempfile.TemporaryDirectory() as tmp:
            base_path = Path(tmp) / "base.mp4"
            final_video.write_videofile(
                str(base_path),
                fps=VIDEO_CONFIG["fps"],
                codec="libx264",
                audio_codec="aac" if has_audio else None,
                audio=has_audio,
                ffmpeg_params=["-preset", "veryfast", "-crf", "18"],
            )
            _burn_srt_subtitles(base_path, subtitle_file, output, total_duration)
    else:
        final_video.write_videofile(
            str(output),
            fps=VIDEO_CONFIG["fps"],
            codec="libx264",
            audio_codec="aac" if has_audio else None,
            audio=has_audio,
            ffmpeg_params=["-preset", "veryfast", "-crf", "23"],
        )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the 1080p cartoon video without BGM")
    parser.add_argument("--output", default="youtube_cartoon_1080p_no_bgm.mp4")
    parser.add_argument(
        "--audio", help="External voiceover audio file (defaults to the configured asset)"
    )
    parser.add_argument("--no-audio", action="store_true", help="Render without voiceover")
    parser.add_argument(
        "--subtitles", help="SRT subtitle file (defaults to the configured asset)"
    )
    parser.add_argument(
        "--scene-captions",
        action="store_true",
        help="Use scene captions instead of SRT subtitles",
    )
    parser.add_argument(
        "--no-subtitles", action="store_true", help="Disable all captions"
    )
    parser.add_argument(
        "--assets-dir",
        default=str(Path(__file__).parent / "assets"),
        help="Directory containing the four scene PNG files",
    )
    args = parser.parse_args()

    if args.no_subtitles:
        caption_mode = "none"
    elif args.scene_captions:
        caption_mode = "scenes"
    else:
        caption_mode = "srt"

    build_youtube_video(
        output_path=args.output,
        audio_path="" if args.no_audio else args.audio,
        subtitles_path=args.subtitles,
        assets_dir=args.assets_dir,
        caption_mode=caption_mode,
    )


if __name__ == "__main__":
    main()

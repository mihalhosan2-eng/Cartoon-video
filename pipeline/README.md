# YouTube cartoon pipeline

Builds a 1920x1080, 30 fps video from four scene images. No background music is generated. The included MP3 voiceover and SRT subtitles are attached by default.

## Setup

```bash
python3 -m pip install -r pipeline/requirements.txt
```

FFmpeg must be available. MoviePy 1.x caption rendering also requires ImageMagick and a font with Bengali glyph support.

## Assets

Place these files in `pipeline/assets/`:

- `scene_01_mahalla_ball.png`
- `scene_02_grocery_wallet.png`
- `scene_03_dastarkhwan_evening.png`
- `scene_04_night_window.png`
- `voiceover.mp3` (included)
- `voiceover.srt` (included)

Each scene should be 16:9. Missing images produce a solid-color fallback with a warning. The transcription-service advertisement in the first SRT cue is removed automatically.

## Render

```bash
python3 pipeline/youtube_cartoon.py --output youtube_cartoon_1080p_no_bgm.mp4
```

Use a different voiceover or SRT file:

```bash
python3 pipeline/youtube_cartoon.py --audio /path/to/voiceover.mp3 --subtitles /path/to/voiceover.srt
```

Other caption/audio options:

```bash
python3 pipeline/youtube_cartoon.py --scene-captions
python3 pipeline/youtube_cartoon.py --no-subtitles
python3 pipeline/youtube_cartoon.py --no-audio
```

Use `--assets-dir` if the scene images are stored elsewhere.

## Test

```bash
python3 -m unittest discover -s pipeline -p 'test_*.py'
```

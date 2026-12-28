# media-batch-downloader

Download a whole list of videos or audio tracks in one go. media-batch-downloader is a small command-line wrapper around [yt-dlp](https://github.com/yt-dlp/yt-dlp): put your links in a text file, answer three prompts, and it does the rest.

## Features

- **Three modes:** video with audio (MP4), video without audio (MP4), or audio only (MP3)
- **Quality presets:** high, medium (720p) or low (360p)
- **Parallel downloads:** 6 at a time by default
- **Retries:** each failed link gets up to 3 attempts, and the rest are saved to `failed_links.txt`
- **Ranges:** download only part of your list
- **Extras:** playlists, subtitles, thumbnails, chapters and browser cookies
- Skips duplicate links, and uses aria2 automatically if it is installed

## Requirements

- Python 3.9+
- yt-dlp
- ffmpeg
- aria2 (optional)

On Arch Linux:

```bash
sudo pacman -S python yt-dlp ffmpeg aria2
```

## Quick start

```bash
git clone https://github.com/LeoMessi1812/media-batch-downloader.git
cd media-batch-downloader
```

Create `links.txt` in that folder, one URL per line:

```text
# lines starting with # are ignored
https://www.youtube.com/watch?v=VIDEO_ID
```

Run it:

```bash
python batch_download.py
```

Choose a mode, a quality and a range (press Enter twice for everything). Files are saved in `downloads/` as `date - title [id].ext`.

## Options

| Option | What it does | Default |
| --- | --- | --- |
| `--workers N` | Parallel downloads | 6 |
| `--fragments N` | Concurrent fragments per download | 8 |
| `--speed-limit RATE` | Speed limit per download, e.g. `5M` | none |
| `--archive FILE` | Record downloads and skip them next time | off |
| `--playlist` | Download whole playlists | off |
| `--subs` | Embed English subtitles | off |
| `--thumbnail` | Embed the thumbnail | off |
| `--chapters` | Embed chapter markers | off |
| `--cookies-from-browser NAME` | Use cookies from e.g. `firefox` | off |
| `--update` | Try to update yt-dlp first | off |

Example:

```bash
python batch_download.py --workers 3 --subs --archive downloaded.txt
```

## Troubleshooting

- **A site stops working:** update yt-dlp (`sudo pacman -Syu` on Arch).
- **You get rate limited:** lower `--workers`.
- **A video needs a login:** try `--cookies-from-browser`.

## Disclaimer

Only download content you have the right to download.

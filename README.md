# Youtube_downloader

A batch video/audio downloader built on [yt-dlp](https://github.com/yt-dlp/yt-dlp). It works with YouTube and other sites that yt-dlp supports.

## Features

- Video with audio, video only, or MP3
- High, medium or low quality
- Parallel downloads with retries
- Choose a range of links to download

## Requirements

- Python 3.9+
- yt-dlp
- ffmpeg
- aria2 (optional, used if installed)

On Arch Linux:

```bash
sudo pacman -S python yt-dlp ffmpeg aria2
```

## Usage

Create `links.txt` next to the script with one URL per line (lines starting with `#` are ignored), then run:

```bash
python batch_download.py
```

See all options with `python batch_download.py --help`.

## Note

Only download content you have the right to download.

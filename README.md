<div align="center">

# media-batch-downloader

**Download a whole list of videos or audio tracks with one command.**

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Linux-lightgrey)
![Built on yt-dlp](https://img.shields.io/badge/built%20on-yt--dlp-red)

</div>

---

## Contents

- [Overview](#overview)
- [Features](#features)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Options](#options)
- [Project structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Disclaimer](#disclaimer)

## Overview

Downloading many links one at a time with [yt-dlp](https://github.com/yt-dlp/yt-dlp) means repeating the same flags over and over. This script reads your links from a text file, asks what you want, and downloads them in parallel.

## Features

| Feature | Details |
| --- | --- |
| Three modes | Video with audio (MP4), video without audio (MP4), audio only (MP3) |
| Quality presets | High, medium (720p), low (360p) |
| Parallel downloads | 6 workers by default |
| Retries | Up to 3 attempts per link; failures saved to `failed_links.txt` |
| Ranges | Download only part of your list |
| Extras | Playlists, subtitles, thumbnails, chapters, browser cookies |
| Housekeeping | Skips duplicate links; uses aria2 if installed |

## How it works

```mermaid
flowchart TD
    A[links.txt] --> B[Remove duplicates]
    B --> C[Choose mode, quality and range]
    C --> D[Parallel yt-dlp workers]
    D -->|success| E[downloads/]
    D -->|failure| F{Attempts left?}
    F -->|yes| D
    F -->|no| G[failed_links.txt]
```

## Installation

**Requirements:** Python 3.9+, yt-dlp, ffmpeg, and optionally aria2.

On Arch Linux:

```bash
sudo pacman -S python yt-dlp ffmpeg aria2
```

Then clone the repository:

```bash
git clone https://github.com/LeoMessi1812/media-batch-downloader.git
cd media-batch-downloader
```

## Usage

1. Create `links.txt` in the project folder, one URL per line:

   ```text
   # lines starting with # are ignored
   https://www.youtube.com/watch?v=VIDEO_ID
   ```

2. Run the script:

   ```bash
   python batch_download.py
   ```

3. Choose a mode, a quality and a range (press Enter twice for everything).

Files are saved in `downloads/` as `date - title [id].ext`.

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

```bash
python batch_download.py --workers 3 --subs --archive downloaded.txt
```

## Project structure

```text
media-batch-downloader/
├── batch_download.py   # the downloader
├── links.txt           # your URLs (you create this, not tracked)
└── downloads/          # output (created on first run, not tracked)
```

## Troubleshooting

| Problem | Try |
| --- | --- |
| A site stops working | Update yt-dlp (`sudo pacman -Syu` on Arch) |
| You get rate limited | Lower `--workers` |
| A video needs a login | Use `--cookies-from-browser` |

## Roadmap

Ideas, not yet built:

- [ ] Non-interactive flags for mode, quality and range
- [ ] Tests for input handling
- [ ] Transcribe downloads and make them searchable

## Contributing

Issues and pull requests are welcome. For larger changes, please open an issue first.

## Disclaimer

Only download content you have the right to download.

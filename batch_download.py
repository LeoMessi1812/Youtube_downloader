#!/usr/bin/env python3
import argparse
import os
import shutil
import subprocess
import concurrent.futures
import sys
import time

def check_for_updates(timeout=10):
    print("Checking for yt-dlp updates...")
    try:
        result = subprocess.run(
            ["yt-dlp", "-U"],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        output = (result.stdout or result.stderr).strip()
        if result.returncode != 0:
            print(f"Skipping self-update (yt-dlp is likely managed by your package manager).")
            if output:
                print(output.splitlines()[-1])
        elif output:
            print(output)
    except subprocess.TimeoutExpired:
        print(f"Warning: Update check timed out after {timeout}s. Continuing...")
    except Exception as e:
        print(f"Warning: Could not check for updates: {e}")
    print()

def load_urls(file_path):
    if not os.path.isfile(file_path):
        print(f"Error: URL file not found: {file_path}")
        sys.exit(1)
    with open(file_path, "r", encoding="utf-8") as f:
        raw_urls = [
            line.strip()
            for line in f
            if line.strip() and not line.strip().startswith("#")
        ]
    if not raw_urls:
        print(f"No URLs found in {file_path}. Add one URL per line (lines starting with # are ignored).")
        sys.exit(0)
    urls = list(dict.fromkeys(raw_urls))
    dupes = len(raw_urls) - len(urls)
    if dupes:
        print(f"Skipped {dupes} duplicate URL(s) from {os.path.basename(file_path)}.")
    return urls

def get_mode_from_user():
    print("Select what you want to download:")
    print("1. Video with audio (mp4)")
    print("2. Video without audio (mp4, smaller & faster)")
    print("3. Audio only (mp3)")
    while True:
        choice = input("Enter 1, 2, or 3: ").strip()
        if choice == "1":
            return "video"
        elif choice == "2":
            return "video_no_audio"
        elif choice == "3":
            return "audio"
        else:
            print("Invalid input. Please enter 1, 2, or 3.")

def get_quality_from_user():
    print("\nSelect quality level:")
    print("1. High (best available)")
    print("2. Medium (good quality, 720p video or medium audio)")
    print("3. Low (smaller size, 360p/low bitrate)")
    while True:
        q = input("Enter 1 (high), 2 (medium), or 3 (low): ").strip()
        if q == "1":
            return "high"
        elif q == "2":
            return "medium"
        elif q == "3":
            return "low"
        else:
            print("Invalid input. Please enter 1, 2 or 3.")

def get_range_from_user(url_count):
    print(f"\nEnter start and end index (1-based) to choose which URLs to download out of {url_count}: ")
    print("Press Enter for both to download all.")
    while True:
        start = input("Start index [Default 1]: ").strip()
        end = input(f"End index [Default {url_count}]: ").strip()
        try:
            start_index = int(start) if start else 1
            end_index = int(end) if end else url_count
        except ValueError:
            print("Invalid input. Please enter whole numbers.")
            continue
        if not (1 <= start_index <= end_index <= url_count):
            print(f"Range must satisfy 1 <= start <= end <= {url_count}. Please try again.")
            continue
        return start_index, end_index

def get_format_options(mode, quality):
    if mode == "audio":
        if quality == "high":
            return [ "-x", "--audio-format", "mp3", "--audio-quality", "0" ]
        elif quality == "medium":
            return [ "-x", "--audio-format", "mp3", "--audio-quality", "5" ]
        elif quality == "low":
            return [ "-x", "--audio-format", "mp3", "--audio-quality", "9" ]
    elif mode == "video_no_audio":
        if quality == "high":
            return [ "-f", "bestvideo[ext=mp4]/bestvideo/best", "--merge-output-format", "mp4" ]
        elif quality == "medium":
            return [ "-f", "bv*[height<=720][ext=mp4]/bv*[height<=720]/best[height<=720]", "--merge-output-format", "mp4" ]
        elif quality == "low":
            return [ "-f", "bv*[height<=360][ext=mp4]/bv*[height<=360]/best[height<=360]", "--merge-output-format", "mp4" ]
    else:  # video with audio
        if quality == "high":
            return [ "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best", "--merge-output-format", "mp4" ]
        elif quality == "medium":
            return [ "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/bv*[height<=720]+ba/best[height<=720]/best", "--merge-output-format", "mp4" ]
        elif quality == "low":
            return [ "-f", "bv*[height<=360][ext=mp4]+ba[ext=m4a]/bv*[height<=360]+ba/best[height<=360]/best", "--merge-output-format", "mp4" ]
    return []

def download_url(args):
    (
        url, fmt_opts, output_dir, attempt, speed_limit,
        frag_concurrency, show_progress, use_aria2c, archive_file,
        extra_opts
    ) = args
    base_cmd = ["yt-dlp"]
    base_cmd += fmt_opts
    base_cmd += [
        "--concurrent-fragments", str(frag_concurrency),
        "--retries", "3",
        "--fragment-retries", "3",
        "--socket-timeout", "15",
        "-o", os.path.join(output_dir, "%(upload_date)s - %(title).80B [%(id)s].%(ext)s"),
    ]
    base_cmd += extra_opts
    if use_aria2c:
        base_cmd += [
            "--downloader", "aria2c",
            "--downloader-args", "aria2c:-x 16 -s 16 -k 1M",
        ]
    if archive_file:
        base_cmd += ["--download-archive", archive_file]
    if not show_progress:
        base_cmd.append("--no-progress")
    if speed_limit:
        base_cmd += ["-r", speed_limit]
    base_cmd.append(url)
    print(f"[Attempt {attempt}] Starting: {url}")
    if show_progress:
        result = subprocess.run(base_cmd, text=True)
        err_msg = ""
    else:
        result = subprocess.run(base_cmd, capture_output=True, text=True)
        err_msg = (result.stderr or result.stdout or "").strip()
    if result.returncode == 0:
        return (url, True, attempt, "")
    if show_progress:
        last_line = "see yt-dlp output above"
    else:
        last_line = err_msg.splitlines()[-1] if err_msg else f"exit code {result.returncode}"
    return (url, False, attempt, last_line)

def download_from_file(
    urls,
    output_dir: str = "downloads",
    fmt_opts=None,
    start=1, end=None,
    max_workers=6, max_retries=3,
    speed_limit=None, frag_concurrency=8,
    archive_file=None,
    extra_opts=None,
    failed_log_path=None,
):
    os.makedirs(output_dir, exist_ok=True)
    extra_opts = extra_opts or []
    total = len(urls)
    if end is None or end > total:
        end = total
    urls_to_download = urls[start-1:end]
    total_selected = len(urls_to_download)
    completed_ok = 0
    failed = []
    use_aria2c = shutil.which("aria2c") is not None
    workers = min(max_workers, total_selected) if total_selected else 1
    show_progress = workers == 1
    accel = "aria2c enabled" if use_aria2c else "built-in fragment downloader"
    print(f"\nDownloading URLs {start} to {end} out of {total} | {workers} thread(s), {frag_concurrency} fragments/url | {accel}\n")

    start_time = time.time()

    def submit_downloads(url_list, attempt):
        nonlocal completed_ok
        results = []
        done_in_round = 0
        executor = concurrent.futures.ThreadPoolExecutor(max_workers=workers)
        try:
            futures = [
                executor.submit(
                    download_url,
                    (
                        url, fmt_opts, output_dir, attempt, speed_limit,
                        frag_concurrency, show_progress, use_aria2c, archive_file,
                        extra_opts
                    )
                )
                for url in url_list
            ]
            for future in concurrent.futures.as_completed(futures):
                url, success, _, last_line = future.result()
                done_in_round += 1
                if success:
                    completed_ok += 1
                    print(f"[{completed_ok}/{total_selected}] Finished: {url}")
                else:
                    print(f"[Attempt {attempt} | {done_in_round}/{len(url_list)}] FAILED: {url} ({last_line})")
                    results.append(url)
        except KeyboardInterrupt:
            print("\nDownload interrupted by user. Cancelling pending jobs...\n")
            executor.shutdown(wait=False, cancel_futures=True)
            sys.exit(1)
        else:
            executor.shutdown(wait=True)
        return results

    for attempt in range(1, max_retries + 1):
        fails = submit_downloads(urls_to_download, attempt)
        if not fails:
            break
        elif attempt < max_retries:
            print(f"\nRetrying failed downloads (attempt {attempt + 1})... {len(fails)} remaining.\n")
            urls_to_download = fails
        else:
            failed = fails

    elapsed = time.time() - start_time
    print(f"\nDone: {completed_ok}/{total_selected} completed in {elapsed:.1f}s.")
    if failed:
        print(f"\nThe following downloads FAILED after {max_retries} attempts:\n")
        for url in failed:
            print(url)
        if failed_log_path:
            with open(failed_log_path, "w", encoding="utf-8") as f:
                f.write("\n".join(failed) + "\n")
            print(f"\nSaved failed URL(s) to {failed_log_path}")
    elif failed_log_path and os.path.exists(failed_log_path):
        os.remove(failed_log_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch download videos/audio from links.txt using yt-dlp.")
    parser.add_argument("--update", action="store_true", help="Check for yt-dlp updates before downloading.")
    parser.add_argument("--workers", type=int, default=6, help="Number of parallel downloads (default: 6).")
    parser.add_argument("--fragments", type=int, default=8, help="Concurrent fragments per download (default: 8).")
    parser.add_argument("--speed-limit", default=None, help="Per-thread speed limit, e.g. 5M.")
    parser.add_argument("--archive", default=None, help="Archive file to skip already-downloaded URLs (e.g. downloaded.txt).")
    parser.add_argument("--playlist", action="store_true", help="Download full playlists instead of single videos.")
    parser.add_argument("--subs", action="store_true", help="Embed English subtitles when available.")
    parser.add_argument("--thumbnail", action="store_true", help="Embed video thumbnail.")
    parser.add_argument("--chapters", action="store_true", help="Embed chapters metadata.")
    parser.add_argument("--cookies-from-browser", default=None, help="Browser name to load cookies from (e.g. firefox, chrome, brave).")
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    if args.update:
        check_for_updates()

    file_path = os.path.join(script_dir, "links.txt")
    output_dir = os.path.join(script_dir, "downloads")
    failed_log_path = os.path.join(script_dir, "failed_links.txt")
    urls = load_urls(file_path)

    mode = get_mode_from_user()
    quality = get_quality_from_user()
    start, end = get_range_from_user(len(urls))

    fmt_opts = get_format_options(mode, quality)

    extra_opts = ["--yes-playlist" if args.playlist else "--no-playlist"]
    if args.subs:
        extra_opts += ["--embed-subs", "--sub-langs", "en.*"]
    if args.thumbnail:
        extra_opts.append("--embed-thumbnail")
    if args.chapters:
        extra_opts.append("--embed-chapters")
    if args.cookies_from_browser:
        extra_opts += ["--cookies-from-browser", args.cookies_from_browser]
    if mode == "video_no_audio":
        # Some sites only offer combined formats, so strip any audio afterwards
        extra_opts += [
            "--remux-video", "mp4",
            "--exec", "ffmpeg -y -loglevel error -i {} -map 0 -map -0:a -c copy {}.tmp.mp4 && mv {}.tmp.mp4 {}",
        ]

    download_from_file(
        urls,
        output_dir=output_dir,
        fmt_opts=fmt_opts,
        start=start, end=end,
        max_workers=max(1, args.workers),
        speed_limit=args.speed_limit,
        frag_concurrency=max(1, args.fragments),
        archive_file=args.archive,
        extra_opts=extra_opts,
        failed_log_path=failed_log_path,
    )

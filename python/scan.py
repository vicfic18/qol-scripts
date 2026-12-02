#!/usr/bin/env python3
import sys
from pathlib import Path
from datetime import datetime
from collections import Counter

IMAGE_EXTENSIONS = {
    '.jpg', '.jpeg', '.png', '.gif', '.bmp', 
    '.webp', '.tiff', '.tif', '.heic', '.raw', 
    '.arw', '.cr2', '.nef', '.dng', '.svg'
}

def analyze_recursive(directory):
    target = Path(directory).expanduser().resolve()
    if not target.is_dir():
        print(f"Error: '{directory}' is not a valid directory.")
        sys.exit(1)

    files = []
    # rglob('*') walks through every subfolder recursively
    for item in target.rglob('*'):
        if item.is_file() and item.suffix.lower() in IMAGE_EXTENSIONS:
            try:
                mtime = item.stat().st_mtime
                files.append((mtime, item))
            except OSError as e:
                print(f"Skipping {item} (permission/read error: {e})", file=sys.stderr)

    if not files:
        print("No image files found in this directory or its subfolders.")
        return

    files.sort(key=lambda x: x[0])

    oldest_time, oldest_file = files[0]
    newest_time, newest_file = files[-1]

    print(f"Root Directory : {target}")
    print(f"Total Images   : {len(files)}\n")
    
    print("--- EXTREMES ---")
    print(f"Oldest : {datetime.fromtimestamp(oldest_time).strftime('%Y-%m-%d %H:%M:%S')} -> {oldest_file.relative_to(target)}")
    print(f"Latest : {datetime.fromtimestamp(newest_time).strftime('%Y-%m-%d %H:%M:%S')} -> {newest_file.relative_to(target)}\n")

    # 1. Distribution by Year-Month
    month_counts = Counter(datetime.fromtimestamp(t).strftime('%Y-%m') for t, _ in files)
    max_m_count = max(month_counts.values())
    bar_width = 40

    print("--- TIME DISTRIBUTION (By Month) ---")
    for ym in sorted(month_counts.keys()):
        count = month_counts[ym]
        bar = '█' * max(1, int((count / max_m_count) * bar_width))
        print(f"{ym} | {count:5d} | {bar}")

    # 2. Top 10 Subfolders by image count
    folder_counts = Counter(str(f.parent.relative_to(target)) for _, f in files)
    print("\n--- TOP SUBFOLDERS ---")
    for folder, count in folder_counts.most_common(10):
        display_name = "./ (root)" if folder == "." else folder
        print(f"{count:5d} | {display_name}")

if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    analyze_recursive(folder)

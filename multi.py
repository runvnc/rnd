#!/usr/bin/env python3
import math
import sys
import os
import random
import subprocess
import argparse
import json
from pathlib import Path
from collections import deque

HISTORY_FILE = "/tmp/rnd_history.json"
MAX_HISTORY = 50  # Number of recent files to track

def load_history():
    """Load the history of recently played files."""
    if not os.path.exists(HISTORY_FILE):
        return deque(maxlen=MAX_HISTORY)
    
    try:
        with open(HISTORY_FILE, 'r') as f:
            data = json.load(f)
            return deque(data, maxlen=MAX_HISTORY)
    except:
        return deque(maxlen=MAX_HISTORY)

def save_history(history):
    """Save the history of recently played files."""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(list(history), f)
    except Exception as e:
        print(f"Warning: Could not save history: {e}", file=sys.stderr)

def find_video_files(directories, min_size_mb=0, search_terms=None, exclude_terms=None):
    """Find all .mp4 and .webm files in the given directories."""
    video_files = []
    min_size_bytes = min_size_mb * 1024 * 1024
    
    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            print(f"Warning: Directory '{directory}' does not exist, skipping.", file=sys.stderr)
            continue
        if not dir_path.is_dir():
            print(f"Warning: '{directory}' is not a directory, skipping.", file=sys.stderr)
            continue
        
        # Find all .mp4 and .webm files recursively
        for ext in ["*.mp4", "*.webm"]:
            for video_file in dir_path.rglob(ext):
                if video_file.stat().st_size >= min_size_bytes:
                    # Skip if matches exclude pattern
                    if exclude_terms is not None:
                        if any(exclude in video_file.name for exclude in exclude_terms):
                            continue
                    
                    if search_terms is not None:
                        for search_term in search_terms:
                            if search_term in video_file.name:
                                video_files.append(video_file)
                                break
                    else:
                        video_files.append(video_file)
    
    return video_files

def select_video(video_files, history):
    """Select a random video that hasn't been played recently."""
    history_set = set(history)
    
    # Filter out recently played videos
    available = [v for v in video_files if str(v) not in history_set]
    
    # If all videos have been played recently, reset and use all
    if not available:
        print("All videos have been played recently. Resetting history.", file=sys.stderr)
        available = video_files
        history.clear()
    
    return random.choice(available)

def calculate_grid(num_windows):
    """Calculate rows and columns for tiling num_windows."""
    cols = math.ceil(math.sqrt(num_windows))
    rows = math.ceil(num_windows / cols)
    return rows, cols

def get_screen_resolution():
    """Get screen resolution using xrandr."""
    try:
        result = subprocess.run(
            ["xrandr"],
            capture_output=True,
            text=True,
            check=True
        )
        for line in result.stdout.split('\n'):
            if '*' in line:
                resolution = line.split()[0]
                width, height = map(int, resolution.split('x'))
                return width, height
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError, IndexError):
        pass
    return 1920, 1080  # Fallback

def select_videos(video_files, num_videos, history):
    """Select num_videos distinct videos, cycling if needed."""
    history_set = set(history)
    available = [v for v in video_files if str(v) not in history_set]
    
    if not available:
        print("All videos have been played recently. Resetting history.", file=sys.stderr)
        available = video_files
        history.clear()
    
    random.shuffle(available)
    selected = []
    for i in range(num_videos):
        selected.append(available[i % len(available)])
    
    return selected

def main():
    parser = argparse.ArgumentParser(
        description="Randomly select and play a video file from specified directories."
    )
    parser.add_argument(
        "directories",
        nargs="+",
        help="One or more directories to search for video files"
    )
    parser.add_argument(
        "-m", "--min-size",
        type=float,
        default=0,
        help="Minimum file size in MB (default: 0)"
    )

    parser.add_argument(
        "-s", "--search",
        type=str,
        help="Search terms to filter video files by name (comma separated)"
    )
    parser.add_argument(
        "-e", "--exclude",
        type=str,
        help="Exclude videos matching these patterns (comma separated)"
    )
    parser.add_argument(
        "--mute",
        action="store_true",
        help="Mute all windows"
    )
    parser.add_argument(
        "-n", "--num-windows",
        type=int,
        default=1,
        help="Number of windows to open (default: 1)"
    )
    
    args = parser.parse_args()
    if args.search:
        args.search = [term.strip() for term in args.search.split(",")]
    if args.exclude:
        args.exclude = [term.strip() for term in args.exclude.split(",")]

    # Load history
    history = load_history()
    
    video_files = find_video_files(args.directories, args.min_size, args.search, args.exclude)
    
    if not video_files:
        if args.min_size > 0:
            print(f"No .mp4 or .webm files >= {args.min_size}MB found in the specified directories.", file=sys.stderr)
        else:
            print("No .mp4 or .webm files found in the specified directories.", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(video_files)} video file(s) matching criteria.")
    print(f"Tracking last {len(history)} played video(s).")
    
    # Select videos
    selected_videos = select_videos(video_files, args.num_windows, history)
    
    # Update history
    for video in selected_videos:
        history.append(str(video))
    save_history(history)
    
    # Calculate grid and screen
    rows, cols = calculate_grid(args.num_windows)
    screen_width, screen_height = get_screen_resolution()
    cell_width = screen_width // cols
    cell_height = screen_height // rows
    
    print(f"Opening {args.num_windows} window(s) in {rows}x{cols} grid ({screen_width}x{screen_height})")
    
    # Launch mpv instances
    processes = []
    try:
        for i, video in enumerate(selected_videos):
            row = i // cols
            col = i % cols
            x = col * cell_width
            y = row * cell_height
            geometry = f"{cell_width}x{cell_height}+{x}+{y}"
            size_mb = video.stat().st_size / (1024 * 1024)
            print(f"Window {i+1}: {video.name} ({size_mb:.2f} MB) at {geometry}")
            
            proc = subprocess.Popen([
                "mpv", str(video),
                "--loop",
                "--mute=yes" if args.mute else "--mute=no",
                "--no-border",
                "--keepaspect=no",
                f"--geometry={geometry}"
            ])
            processes.append(proc)
        
        # Wait for all processes
        for proc in processes:
            proc.wait()
            
    except FileNotFoundError:
        print("Error: 'mpv' command not found. Please install mpv.", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted, closing windows...")
        for proc in processes:
            proc.terminate()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        for proc in processes:
            proc.terminate()
        sys.exit(1)

if __name__ == "__main__":
    main()

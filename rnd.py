#!/usr/bin/env python3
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

def find_video_files(directories, min_size_mb=0, search_terms=None):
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
    
    args = parser.parse_args()
    if args.search:
        args.search = [term.strip() for term in args.search.split(",")]

    # Load history
    history = load_history()
    
    video_files = find_video_files(args.directories, args.min_size, args.search)
    
    if not video_files:
        if args.min_size > 0:
            print(f"No .mp4 or .webm files >= {args.min_size}MB found in the specified directories.", file=sys.stderr)
        else:
            print("No .mp4 or .webm files found in the specified directories.", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(video_files)} video file(s) matching criteria.")
    print(f"Tracking last {len(history)} played video(s).")
    
    # Select a random video file that hasn't been played recently
    selected_video = select_video(video_files, history)
    size_mb = selected_video.stat().st_size / (1024 * 1024)
    print(f"Playing: {selected_video} ({size_mb:.2f} MB)")
    
    # Add to history
    history.append(str(selected_video))
    save_history(history)
    
    # Open with mpv
    try:
        subprocess.run(["mpv", str(selected_video), '--loop'])
    except FileNotFoundError:
        print("Error: 'mpv' command not found. Please install mpv.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error playing video: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

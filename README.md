# multi.py - Random Video Player with Multi-Window Tiling

A Python script that randomly selects and plays video files from specified directories, with support for opening multiple tiled windows.

## Features

- **Random video selection** from one or more directories
- **Multi-window tiling** - open X windows automatically tiled across your screen
- **History tracking** - avoids repeating recently played videos
- **Filtering options** - search by name, exclude patterns, minimum file size
- **Auto screen detection** - uses xrandr to detect screen resolution (fallback: 1920x1080)
- **Clean tiling** - borderless windows that fill their grid cells
- **Mute option** - play videos silently

## Requirements

- Python 3.6+
- mpv media player
- xrandr (for screen resolution detection, optional)

### Installing mpv

```bash
# Ubuntu/Debian
sudo apt install mpv

# macOS
brew install mpv

# Arch Linux
sudo pacman -S mpv
```

## Usage

```bash
./multi.py <directories> [options]
```

### Arguments

- `directories` - One or more directories to search for video files (required)

### Options

| Option | Description |
|--------|-------------|
| `-n, --num-windows N` | Number of windows to open (default: 1) |
| `-s, --search PATTERN1,PATTERN2,...` | Search terms to filter video files by name (comma separated) |
| `-e, --exclude PATTERN1,PATTERN2,...` | Exclude videos matching these patterns (comma separated) |
| `-m, --min-size MB` | Minimum file size in MB (default: 0) |
| `--mute` | Mute all windows |

## Examples

### Basic usage - single window
```bash
./multi.py /path/to/videos
```

### Open 4 windows in a 2x2 grid
```bash
./multi.py /path/to/videos -n 4
```

### Open 6 windows in a 2x3 grid
```bash
./multi.py /path/to/videos -n 6
```

### Search for videos containing "cat" or "dog"
```bash
./multi.py /path/to/videos -s cat,dog
```

### Exclude videos containing "sample" or "trailer"
```bash
./multi.py /path/to/videos -e sample,trailer
```

### Combine search and exclude
```bash
./multi.py /path/to/videos -s nature -e 4k,watermark
```

### Only play videos larger than 100MB
```bash
./multi.py /path/to/videos -m 100
```

### Mute all windows
```bash
./multi.py /path/to/videos --mute
```

### Full example - 9 muted windows, search "nature", exclude "4k", min 50MB
```bash
./multi.py /path/to/videos -n 9 -s nature -e 4k -m 50 --mute
```

### Search multiple directories
```bash
./multi.py /path/to/videos1 /path/to/videos2 /path/to/videos3 -n 4
```

## Grid Layout

The script automatically calculates an optimal grid layout based on the number of windows:

| Windows | Grid |
|---------|------|
| 1 | 1x1 |
| 2-4 | 2x2 |
| 5-6 | 2x3 |
| 7-9 | 3x3 |
| 10-12 | 3x4 |
| 13-16 | 4x4 |

## History

The script tracks the last 50 played videos in `/tmp/rnd_history.json` to avoid repetition. When all videos have been played recently, the history is reset.

## Video Formats

Supported formats:
- `.mp4`
- `.webm`

## Controls

- **Ctrl+C** - Close all windows and exit
- Each mpv window has its own controls (see mpv documentation)

## License

MIT

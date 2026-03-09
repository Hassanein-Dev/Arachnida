# Arachnida

Web scraping and metadata analysis tools for images.

## Description

This project contains two programs:
- **Spider**: Automatically extracts images from websites
- **Scorpion**: Analyzes and displays image metadata and EXIF data

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install requests beautifulsoup4 Pillow
```

## Usage

### Spider - Image Web Scraper

Download images from a URL:

```bash
./spider.py URL
```

Options:
- `-r, --recursive`: Recursively download images from linked pages
- `-l LEVEL, --level LEVEL`: Maximum depth level for recursive download (default: 5)
- `-p PATH, --path PATH`: Path to save downloaded images (default: ./data/)

Examples:
```bash
# Simple download
./spider.py https://example.com

# Recursive download with depth 3
./spider.py -r -l 3 https://example.com

# Save to custom directory
./spider.py -r -p ./images/ https://example.com
```

Supported image formats: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`

### Scorpion - Metadata Viewer

Display metadata from image files:

```bash
./scorpion.py FILE1 [FILE2 ...]
```

Examples:
```bash
# View metadata for a single file
./scorpion.py image.jpg

# View metadata for multiple files
./scorpion.py image1.jpg image2.png image3.gif
```

The program displays:
- File metadata (size, creation date, modification date)
- Image properties (format, mode, dimensions)
- EXIF data (camera settings, GPS info, etc.)

## Project Structure

```
arachnida/
├── spider.py          # Image web scraper
├── scorpion.py        # Metadata viewer
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Notes

- The spider program only downloads images from the same domain to avoid external links
- Both programs use custom logic without relying on wget or scrapy
- EXIF data availability depends on the image file and camera that created it

## Requirements

- Python 3.6+
- requests
- beautifulsoup4
- Pillow (PIL)

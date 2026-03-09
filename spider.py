#!/usr/bin/env python3
"""
Spider - Web image scraper
Downloads images from a website recursively
"""

import argparse
import os
import sys
from urllib.parse import urljoin, urlparse
import cloudscraper
from bs4 import BeautifulSoup
from pathlib import Path


class Spider:
    def __init__(self, url, recursive=False, depth=5, save_path="./data/"):
        self.start_url = url
        self.recursive = recursive
        self.max_depth = depth
        self.save_path = save_path
        self.visited_urls = set()
        self.downloaded_images = set()
        self.image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
        
        # Create save directory if it doesn't exist
        Path(self.save_path).mkdir(parents=True, exist_ok=True)
        # Create a cloudscraper session to handle sites protected by anti-bot
        # measures (Cloudflare, etc.). It exposes the same API as requests.
        self.scraper = cloudscraper.create_scraper()
        
    def is_valid_image(self, url):
        """Check if URL points to a valid image extension"""
        parsed = urlparse(url)
        path = parsed.path.lower()
        return any(path.endswith(ext) for ext in self.image_extensions)
    
    def download_image(self, img_url):
        """Download a single image"""
        if img_url in self.downloaded_images:
            return
        
        try:
            response = self.scraper.get(img_url, timeout=10, stream=True)
            response.raise_for_status()
            
            # Extract filename from URL
            parsed = urlparse(img_url)
            filename = os.path.basename(parsed.path)
            
            # If no filename, generate one
            if not filename or '.' not in filename:
                ext = self.image_extensions[0]
                filename = f"image_{len(self.downloaded_images)}{ext}"
            
            filepath = os.path.join(self.save_path, filename)
            
            # Handle duplicate filenames
            base, ext = os.path.splitext(filepath)
            counter = 1
            while os.path.exists(filepath):
                filepath = f"{base}_{counter}{ext}"
                counter += 1
            
            # Save the image
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            self.downloaded_images.add(img_url)
            print(f"Downloaded: {filename}")
            
        except Exception as e:
            print(f"Error downloading {img_url}: {e}", file=sys.stderr)
    
    def extract_images(self, url, current_depth=0):
        """Extract and download images from a URL"""
        if current_depth > self.max_depth:
            return
        
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        
        try:
            response = self.scraper.get(url, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all image tags
            images = soup.find_all('img')
            for img in images:
                img_url = img.get('src') or img.get('data-src')
                if img_url:
                    # Convert relative URLs to absolute
                    img_url = urljoin(url, img_url)
                    if self.is_valid_image(img_url):
                        self.download_image(img_url)
            
            # Find direct image links in <a> tags
            links = soup.find_all('a', href=True)
            for link in links:
                href = link['href']
                full_url = urljoin(url, href)
                
                if self.is_valid_image(full_url):
                    self.download_image(full_url)
            
            # Recursive download
            if self.recursive and current_depth < self.max_depth:
                base_domain = urlparse(self.start_url).netloc
                for link in links:
                    href = link['href']
                    full_url = urljoin(url, href)
                    
                    # Only follow links from the same domain
                    if urlparse(full_url).netloc == base_domain:
                        if full_url not in self.visited_urls and not self.is_valid_image(full_url):
                            self.extract_images(full_url, current_depth + 1)
        
        except Exception as e:
            print(f"Error processing {url}: {e}", file=sys.stderr)
    
    def run(self):
        """Start the spider"""
        print(f"Starting spider on: {self.start_url}")
        print(f"Recursive: {self.recursive}, Max depth: {self.max_depth}")
        print(f"Save path: {self.save_path}")
        print("-" * 50)
        
        self.extract_images(self.start_url, 0)
        
        print("-" * 50)
        print(f"Downloaded {len(self.downloaded_images)} images to {self.save_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Spider - Extract images from a website',
        usage='%(prog)s [-rlp] URL'
    )
    
    parser.add_argument('url', metavar='URL', help='URL to scrape images from')
    parser.add_argument('-r', '--recursive', action='store_true',
                       help='Recursively download images')
    parser.add_argument('-l', '--level', type=int, default=5,
                       help='Maximum depth level for recursive download (default: 5)')
    parser.add_argument('-p', '--path', default='./data/',
                       help='Path to save downloaded images (default: ./data/)')
    
    args = parser.parse_args()
    
    # Validate URL
    if not args.url.startswith(('http://', 'https://')):
        print("Error: URL must start with http:// or https://", file=sys.stderr)
        sys.exit(1)
    
    # Create and run spider
    spider = Spider(
        url=args.url,
        recursive=args.recursive,
        depth=args.level,
        save_path=args.path
    )
    
    try:
        spider.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)


if __name__ == '__main__':
    main()

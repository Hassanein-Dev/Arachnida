#!/usr/bin/env python3
"""
Scorpion - Image metadata viewer
Displays EXIF and other metadata from image files
"""

import argparse
import os
import sys
from datetime import datetime
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


class Scorpion:
    def __init__(self, files):
        self.files = files
        self.supported_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
    
    def is_supported_image(self, filepath):
        """Check if file has a supported extension"""
        ext = os.path.splitext(filepath)[1].lower()
        return ext in self.supported_extensions
    
    def get_file_metadata(self, filepath):
        """Get basic file metadata"""
        try:
            stat = os.stat(filepath)
            return {
                'File Size': f"{stat.st_size} bytes",
                'Created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                'Modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                'Accessed': datetime.fromtimestamp(stat.st_atime).strftime('%Y-%m-%d %H:%M:%S'),
            }
        except Exception as e:
            return {'Error': str(e)}
    
    def get_image_metadata(self, filepath):
        """Get image-specific metadata"""
        try:
            with Image.open(filepath) as img:
                metadata = {
                    'Format': img.format,
                    'Mode': img.mode,
                    'Size': f"{img.width}x{img.height}",
                }
                
                # Get image info
                if hasattr(img, 'info') and img.info:
                    for key, value in img.info.items():
                        if isinstance(value, (str, int, float)):
                            metadata[f"Info_{key}"] = value
                
                return metadata
        except Exception as e:
            return {'Error': str(e)}
    
    def get_exif_data(self, filepath):
        """Extract EXIF data from image"""
        try:
            with Image.open(filepath) as img:
                exif_data = {}
                
                # Get EXIF data
                if hasattr(img, '_getexif') and img._getexif() is not None:
                    exif = img._getexif()
                    
                    for tag_id, value in exif.items():
                        tag = TAGS.get(tag_id, tag_id)
                        
                        # Handle GPS data specially
                        if tag == "GPSInfo":
                            gps_data = {}
                            for gps_tag_id in value:
                                gps_tag = GPSTAGS.get(gps_tag_id, gps_tag_id)
                                gps_data[gps_tag] = value[gps_tag_id]
                            exif_data['GPSInfo'] = gps_data
                        else:
                            # Convert bytes to string if possible
                            if isinstance(value, bytes):
                                try:
                                    value = value.decode('utf-8', errors='ignore')
                                except:
                                    value = str(value)
                            
                            # Limit string length for display
                            if isinstance(value, str) and len(value) > 100:
                                value = value[:100] + "..."
                            
                            exif_data[tag] = value
                
                return exif_data
        except Exception as e:
            return {'Error': str(e)}
    
    def display_metadata(self, filepath):
        """Display all metadata for a file"""
        print("=" * 70)
        print(f"File: {filepath}")
        print("=" * 70)
        
        if not os.path.exists(filepath):
            print(f"Error: File not found")
            return
        
        if not self.is_supported_image(filepath):
            print(f"Warning: File extension not in supported list")
            print(f"Supported: {', '.join(self.supported_extensions)}")
        
        # File metadata
        print("\n--- File Metadata ---")
        file_meta = self.get_file_metadata(filepath)
        for key, value in file_meta.items():
            print(f"{key:20s}: {value}")
        
        # Image metadata
        print("\n--- Image Properties ---")
        image_meta = self.get_image_metadata(filepath)
        for key, value in image_meta.items():
            print(f"{key:20s}: {value}")
        
        # EXIF data
        print("\n--- EXIF Data ---")
        exif_data = self.get_exif_data(filepath)
        if exif_data:
            for key, value in exif_data.items():
                if key == 'GPSInfo' and isinstance(value, dict):
                    print(f"{key}:")
                    for gps_key, gps_value in value.items():
                        print(f"  {gps_key:18s}: {gps_value}")
                else:
                    print(f"{key:20s}: {value}")
        else:
            print("No EXIF data found")
        
        print()
    
    def run(self):
        """Process all files"""
        for filepath in self.files:
            self.display_metadata(filepath)


def main():
    parser = argparse.ArgumentParser(
        description='Scorpion - Display image metadata and EXIF data',
        usage='%(prog)s FILE1 [FILE2 ...]'
    )
    
    parser.add_argument('files', metavar='FILE', nargs='+',
                       help='Image file(s) to analyze')
    
    args = parser.parse_args()
    
    if not args.files:
        parser.print_help()
        sys.exit(1)
    
    scorpion = Scorpion(args.files)
    scorpion.run()


if __name__ == '__main__':
    main()

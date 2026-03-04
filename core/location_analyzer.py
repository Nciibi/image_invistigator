import os
import base64
from PIL import Image
import requests
from openai import OpenAI
from typing import Dict, Optional

# Import the mini-project logic
try:
    from exif.metadata import get_gui_report, get_exif_dict, save_exif_to_image, download_image as mini_download
except ImportError:
    # Handle if path is not set correctly
    import sys
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from exif.metadata import get_gui_report, get_exif_dict, save_exif_to_image, download_image as mini_download

class LocationAnalyzer:
    def __init__(self):
        self.api_key = None
        self.headers = {"User-Agent": "Mozilla/5.0"}

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def download_image(self, url: str) -> Optional[str]:
        """Uses the mini-project download logic."""
        # The mini-project download_image takes (url, filename)
        filename = os.path.basename(url.split('?')[0])
        if not filename or '.' not in filename:
            filename = "downloaded_image.jpg"
        filepath = os.path.join("/tmp", filename)
        
        if mini_download(url, filepath):
            return filepath
        return None

    def get_advanced_report(self, image_path: str) -> str:
        """Returns the rich-formatted string from the mini-project."""
        return get_gui_report(image_path)

    def extract_exif_data(self, image_path: str) -> dict:
        """Simplified extraction for AI and basic info."""
        result = {"gps": None, "datetime": None, "camera": None, "raw": {}, "basic": {}}
        try:
            img = Image.open(image_path)
            result['basic'] = {
                "Format": img.format,
                "Mode": img.mode,
                "Size": f"{img.size[0]} x {img.size[1]} pixels",
                "File Size": f"{os.path.getsize(image_path)} bytes"
            }
            
            exif = get_exif_dict(img)
            if exif:
                result['raw'] = {str(k): str(v) for k, v in exif.items() if k != "GPSInfo"}
                result['datetime'] = str(exif.get('DateTime', ''))
                result['camera'] = f"{exif.get('Make', '')} {exif.get('Model', '')}".strip()
                
                # Check for GPS in local format if needed for AI
                from exif.metadata import get_gps_info
                gps = get_gps_info(exif)
                if gps and gps.get("LatitudeDecimal") is not None:
                    result['gps'] = (gps["LatitudeDecimal"], gps["LongitudeDecimal"])
        except Exception as e:
            print(f"Extraction error: {e}")
        return result

    def save_metadata(self, image_path: str, new_exif: Dict) -> Optional[str]:
        """Uses the mini-project save logic."""
        if save_exif_to_image(image_path, new_exif):
            return os.path.splitext(image_path)[0] + "_modified.jpg"
        return None

    def encode_image(self, image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def analyze_image_openai(self, image_path: str) -> str:
        if not self.api_key:
            return "Error: OpenAI API Key not provided."
        try:
            client = OpenAI(api_key=self.api_key)
            base64_image = self.encode_image(image_path)
            prompt = (
                "You are an expert OSINT geolocator. Analyze this image and determine precisely where it was taken. "
                "Provide a detailed breakdown of clues and final conclusion."
            )
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}]}],
                max_tokens=1000,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {e}"

    def encode_image(self, image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def analyze_image_openai(self, image_path: str) -> str:
        """Remains unchanged, uses OpenAI Vision API."""
        if not self.api_key:
            return "Error: OpenAI API Key not provided."

        try:
            client = OpenAI(api_key=self.api_key)
            base64_image = self.encode_image(image_path)
            prompt = (
                "You are an expert OSINT geolocator. Analyze this image and determine precisely where it was taken. "
                "Provide a detailed breakdown of clues and final conclusion."
            )
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}]}],
                max_tokens=1000,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {e}"

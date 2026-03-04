import os
import exifread
import base64
from openai import OpenAI

class LocationAnalyzer:
    def __init__(self):
        self.api_key = None

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def extract_exif_data(self, image_path: str) -> dict:
        """
        Extracts GPS coordinates and other relevant metadata from the image EXIF.
        """
        result = {"gps": None, "datetime": None, "camera": None, "raw": {}}
        try:
            with open(image_path, 'rb') as f:
                tags = exifread.process_file(f)
                
                # Extract basic info
                result['datetime'] = str(tags.get('Image DateTime', ''))
                result['camera'] = str(tags.get('Image Make', '')) + " " + str(tags.get('Image Model', ''))
                
                # Check for GPS data
                if 'GPS GPSLatitude' in tags and 'GPS GPSLongitude' in tags:
                    lat = tags['GPS GPSLatitude'].values
                    lat_ref = tags.get('GPS GPSLatitudeRef', 'N').values
                    lon = tags['GPS GPSLongitude'].values
                    lon_ref = tags.get('GPS GPSLongitudeRef', 'E').values
                    
                    try:
                        lat_dd = self._convert_to_degrees(lat)
                        lon_dd = self._convert_to_degrees(lon)
                        
                        if lat_ref != 'N': lat_dd = -lat_dd
                        if lon_ref != 'E': lon_dd = -lon_dd
                        
                        result['gps'] = (lat_dd, lon_dd)
                    except Exception as e:
                        print(f"Error parsing GPS data: {e}")
                
                # Save top interesting tags
                for tag in tags.keys():
                    if tag not in ('JPEGThumbnail', 'TIFFThumbnail', 'Filename', 'EXIF MakerNote'):
                        result['raw'][tag] = str(tags[tag])
                        
        except Exception as e:
            print(f"Error reading EXIF from {image_path}: {e}")
            
        return result

    def _convert_to_degrees(self, value):
        d, m, s = value
        return float(d.num) / float(d.den) + (float(m.num) / float(m.den)) / 60.0 + (float(s.num) / float(s.den)) / 3600.0

    def encode_image(self, image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def analyze_image_openai(self, image_path: str) -> str:
        """
        Uses OpenAI Vision API to geolocate the image based on visual details.
        """
        if not self.api_key:
            return "Error: OpenAI API Key not provided. Please enter your key below."

        try:
            client = OpenAI(api_key=self.api_key)
            base64_image = self.encode_image(image_path)

            prompt = (
                "You are an expert OSINT geolocator. Analyze this image and determine precisely where it was taken. "
                "Look for: architectural styles, language on signs, license plates, vegetation, climate, "
                "unique landmarks, road markings, and sun position. "
                "If you know the exact location or monument, name it. "
                "Provide a detailed breakdown of the clues you found and your final conclusion on the most likely geolocation."
            )

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                    "detail": "high"
                                },
                            },
                        ],
                    }
                ],
                max_tokens=1000,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error connecting to OpenAI: {str(e)}"

    def get_location_report(self, image_path: str) -> dict:
        exif = self.extract_exif_data(image_path)
        ai_pred = self.analyze_image_openai(image_path)
        return {"exif": exif, "ai_prediction": ai_pred}

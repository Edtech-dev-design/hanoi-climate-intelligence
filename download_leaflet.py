import os
import urllib.request

def download_file(url, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    print(f"Downloading {url} to {filepath}...")
    try:
        urllib.request.urlretrieve(url, filepath)
        print("Success!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    base_url = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/"
    
    # Files to download
    files = {
        "leaflet.js": "static/leaflet/leaflet.js",
        "leaflet.css": "static/leaflet/leaflet.css",
        "images/marker-icon.png": "static/leaflet/images/marker-icon.png",
        "images/marker-shadow.png": "static/leaflet/images/marker-shadow.png",
        "images/marker-icon-2x.png": "static/leaflet/images/marker-icon-2x.png"
    }
    
    for filename, local_path in files.items():
        download_file(base_url + filename, local_path)

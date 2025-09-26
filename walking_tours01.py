import os
import json
import yt_dlp

# Function to download a single video via yt_dlp
def download_video(url, save_path="./data/walkingTour/Youtube_download/"):
    try:
        os.makedirs(save_path, exist_ok=True)
        
        # Updated format: Try to download the best video stream that is 1080p or higher,
        # along with the best audio stream, and if that fails, fall back to the overall best.
        ydl_opts = {
            "outtmpl": os.path.join(save_path, "%(title)s.%(ext)s"),
            "format": "bestvideo[height>=1080]+bestaudio/best",
            "exists_action": "skip"  # Skip if file already exists
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        return f"Video downloaded (or skipped if already present): {url}"
    except Exception as e:
        return f"Failed to download video: {str(e)}"

def main():
    json_file = "walking_tour_video_info.json"
    
    # Load JSON data
    try:
        with open(json_file, 'r') as file:
            data = json.load(file)
    except Exception as e:
        print(f"Failed to load JSON file '{json_file}': {str(e)}")
        return

    # Download videos from entry #50 to #100 (adjust the slice if needed)
    data_subset = data[60:101]  # items at index 50..100
    
    for idx, video_info in enumerate(data_subset, start=50):
        title = video_info.get('title', '(No Title)')
        link = video_info.get('link')
        
        if not link:
            print(f"[{idx}] Skipping: missing 'link' field for '{title}'")
            continue
        
        print(f"[{idx}] Downloading '{title}' from {link} ...")
        result = download_video(link)
        print(result)

if __name__ == "__main__":
    main()

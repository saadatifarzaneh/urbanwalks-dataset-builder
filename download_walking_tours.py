import os
import json
import yt_dlp

# Function to download a single video via yt_dlp
def download_video(url, save_path="/data/walkingTour/Youtube_download/"):
    try:
        os.makedirs(save_path, exist_ok=True)
        ydl_opts = {
            "outtmpl": os.path.join(save_path, "%(title)s.%(ext)s"),  # Save path and format
            "format": "bestvideo[height<=1080]+bestaudio/best[height<=1080]"
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        return f"Video downloaded successfully: {url}"
    except Exception as e:
        return f"Failed to download video: {str(e)}"

def main():
    json_file = "walking_tour_video_info.json"
    
    # Load JSON data
    try:
        with open(json_file, 'r') as file:
            data = json.load(file)  # data should be a list of dicts with keys like "title" and "link"
    except Exception as e:
        print(f"Failed to load JSON file '{json_file}': {str(e)}")
        return

    # If you only want videos 50 through 100 (example range):
    # Adjust the slice [50:101] as needed.
    data_subset = data[54:101]  # This will grab items from index 50 to 100

    for idx, video_info in enumerate(data_subset, start=50):
        title = video_info.get('title')
        link = video_info.get('link')
        
        if not link:
            print(f"Skipping entry {idx}: missing 'link' field")
            continue
        
        print(f"[{idx}] Downloading '{title}' from {link}...")
        result = download_video(link)
        print(result)

if __name__ == "__main__":
    main()

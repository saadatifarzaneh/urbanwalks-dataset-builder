import os
import json
import gradio as gr
import yt_dlp

# Function to download video using yt_dlp
def download_video(url, save_path="./downloads"):
    try:
        os.makedirs(save_path, exist_ok=True)
        ydl_opts = {
            "outtmpl": os.path.join(save_path, "%(title)s.%(ext)s"),  # Save path and format
            "format": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",  # Download video up to 1080p quality
            "http_headers": {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/90.0.4430.93 Safari/537.36"
                )
            }
            # Optionally, add cookies if needed:
            # "cookies": "cookies.txt",
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        return f"Video downloaded successfully: {url}"
    except Exception as e:
        return f"Failed to download video: {str(e)}"

# Function to load video information from JSON file
def load_video_info(json_file):
    try:
        with open(json_file, 'r') as file:
            data = json.load(file)
        # Create a dictionary with titles as keys and URLs as values
        video_dict = {video['title']: video['link'] for video in data}
        return video_dict
    except Exception as e:
        print(f"Failed to load video information from JSON file: {str(e)}")
        return {}

# Function to process download based on selected title
def process_download(selected_title, video_dict):
    if selected_title in video_dict:
        url = video_dict[selected_title]
        return download_video(url)
    else:
        return "Invalid video selection."

# Main Gradio app interface
def create_app(json_file="walking_tour_video_info.json"):
    video_dict = load_video_info(json_file)
    titles = list(video_dict.keys())

    with gr.Blocks() as app:
        gr.Markdown("# YouTube Video Downloader")
        gr.Markdown("This app allows you to download and store YouTube videos.")

        with gr.Tab("From URL"):
            url_input = gr.Textbox(label="YouTube URL", placeholder="Paste YouTube URL here...")
            download_button_url = gr.Button("Download Video")
            result_url = gr.Textbox(label="Status")
            download_button_url.click(download_video, inputs=url_input, outputs=result_url)

        with gr.Tab("From JSON File"):
            if titles:
                title_dropdown = gr.Dropdown(label="Select a Video Title", choices=titles)
                download_button_dropdown = gr.Button("Download Selected Video")
                result_dropdown = gr.Textbox(label="Status")
                download_button_dropdown.click(
                    process_download, 
                    inputs=[title_dropdown, gr.State(video_dict)], 
                    outputs=result_dropdown
                )
            else:
                gr.Markdown("No video information found in the JSON file. Please provide a valid file.")

    return app

# Run the app
if __name__ == "__main__":
    app = create_app("walking_tour_video_info.json")
    app.launch()

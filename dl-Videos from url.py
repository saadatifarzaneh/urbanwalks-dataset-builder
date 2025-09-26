import os
import json
from pytube import YouTube
import gradio as gr
import yt_dlp

def download_video(url, save_path="./downloads"):
    try:
        os.makedirs(save_path, exist_ok=True)
        ydl_opts = {
            "outtmpl": os.path.join(save_path, "%(title)s.%(ext)s"),  # Save path and format
            "format": "bestvideo+bestaudio/best"  # Download the highest resolution available (4K, 1080p, etc.)
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        return f"Video downloaded successfully: {url}"
    except Exception as e:
        return f"Failed to download video: {str(e)}"


# Function to load URLs from JSON file
def load_urls(json_file):
    with open(json_file, 'r') as file:
        data = json.load(file)
    return data 


# Function to download video based on Gradio input
def process_download(url):
    return download_video(url)

# Main Gradio app interface
def create_app(json_file="walking_tour_urls.json"):
    try:
        # Load URLs from JSON file
        urls = load_urls(json_file)
    except Exception as e:
        urls = []
        print(f"Failed to load URLs from JSON file: {str(e)}")

    # Gradio interface
    with gr.Blocks() as app:
        gr.Markdown("# YouTube Video Downloader")
        gr.Markdown(
            "This app allows you to download and store YouTube videos at the highest resolution available (including 4K)."
        )
        
        with gr.Tab("From URL"):
            url_input = gr.Textbox(label="YouTube URL", placeholder="Paste YouTube URL here...")
            download_button_url = gr.Button("Download Video")
            result_url = gr.Textbox(label="Status")
            download_button_url.click(process_download, inputs=url_input, outputs=result_url)
        
        with gr.Tab("From JSON File"):
            if urls:
                url_dropdown = gr.Dropdown(label="Select a YouTube URL", choices=urls)
                download_button_dropdown = gr.Button("Download Selected Video")
                result_dropdown = gr.Textbox(label="Status")
                download_button_dropdown.click(process_download, inputs=url_dropdown, outputs=result_dropdown)
            else:
                gr.Markdown("No URLs found in the JSON file. Please provide a valid file.")

    return app

# Run the app
if __name__ == "__main__":
    app = create_app("walking_tour_urls.json")
    app.launch()
# http://127.0.0.1:7860

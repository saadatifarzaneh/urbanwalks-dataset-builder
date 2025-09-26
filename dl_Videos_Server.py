import os
import json
import yt_dlp
import paramiko
import gradio as gr

def download_video_to_server(url, remote_path="/data/walkingTour/Youtube_download"):
    remote_ip = "172.22.85.40"
    username = "fs00431"
    password = "@Myugaid@21"

    try:
        # Establish SSH connection
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(remote_ip, username=username, password=password)

        # Open SFTP session
        sftp = ssh.open_sftp()

        # Ensure the remote directory exists
        try:
            sftp.stat(remote_path)
        except FileNotFoundError:
            sftp.mkdir(remote_path)

        # yt_dlp options to stream video data
        ydl_opts = {
            'format': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
            'outtmpl': '-',  # Output to stdout
            'quiet': True,
            'noplaylist': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(url, download=False)
            video_title = info_dict.get('title', 'video').replace('/', '_')
            video_extension = info_dict.get('ext', 'mp4')
            remote_file_path = os.path.join(remote_path, f"{video_title}.{video_extension}")

            # Download and upload in chunks
            with sftp.file(remote_file_path, 'wb') as remote_file:
                def progress_hook(d):
                    if d['status'] == 'downloading':
                        remote_file.write(d['fragment'])

                ydl_opts['progress_hooks'] = [progress_hook]
                ydl.download([url])

        # Close SFTP session and SSH connection
        sftp.close()
        ssh.close()

        return f"Video downloaded and saved to server successfully: {url}"
    except Exception as e:
        return f"Failed to download or save video to server: {str(e)}"

# Function to load URLs from JSON file
def load_urls(json_file):
    with open(json_file, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data

# We'll create a global mapping from title -> link
title_to_link = {}

# Download function that looks up the link from the selected title
def process_download(selected_title):
    if selected_title in title_to_link:
        url = title_to_link[selected_title]
        return download_video_to_server(url)
    else:
        return f"Title not found: {selected_title}"

# New function to download *all* videos from the JSON file
def process_download_all():
    results = []
    for title, link in title_to_link.items():
        result = download_video_to_server(link)
        # Track each result with the corresponding title
        results.append(f"{title} -> {result}")
    return "\n".join(results)

# Main Gradio app interface
def create_app(json_file="walking_tour_urls.json"):
    try:
        # Load the list of objects from the JSON file
        data = load_urls(json_file)

        # Build a dictionary {title: link} for the dropdown
        global title_to_link
        title_to_link = {item['title']: item['link'] for item in data if 'title' in item and 'link' in item}

        # Prepare a list of all titles
        titles = list(title_to_link.keys())
    except Exception as e:
        # If loading fails, set empty data
        print(f"Failed to load URLs from JSON file: {str(e)}")
        titles = []

    # Gradio interface
    with gr.Blocks() as app:
        gr.Markdown("# YouTube Video Downloader")
        gr.Markdown("This app allows you to download and store YouTube videos.")

        # Tab to manually enter a URL
        with gr.Tab("From URL"):
            url_input = gr.Textbox(label="YouTube URL", placeholder="Paste YouTube URL here...")
            download_button_url = gr.Button("Download Video")
            result_url = gr.Textbox(label="Status")
            download_button_url.click(fn=download_video_to_server, inputs=url_input, outputs=result_url)

        # Tab to select from JSON file
        with gr.Tab("From JSON File"):
            if titles:
                url_dropdown = gr.Dropdown(
                    label="Select a YouTube Title",
                    choices=titles,
                    value=titles[0] if titles else None
                )
                download_button_dropdown = gr.Button("Download Selected Video")
                result_dropdown = gr.Textbox(label="Status")

                download_button_dropdown.click(
                    fn=process_download,
                    inputs=url_dropdown,
                    outputs=result_dropdown
                )

                # New "Download All" button
                download_all_button = gr.Button("Download All")
                download_all_button.click(
                    fn=process_download_all,
                    outputs=result_dropdown
                )
            else:
                gr.Markdown("No valid titles found in the JSON file. Please provide a valid file.")

    return app

# Run the app
if __name__ == "__main__":
    app = create_app("walking_tour_video_info.json")
    app.launch()

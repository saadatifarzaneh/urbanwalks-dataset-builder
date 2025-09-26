# YouTube Video Downloader 

This project consists of three Python scripts to automate YouTube video searches, download videos, and retrieve detailed video metadata. Below is a breakdown of each script and its functionality.

---

## 1. `Youtube_url.py`

### Description:
- Automates **YouTube video searches** for specific keywords like `walking tour`, `city walking tour`, etc.
- Filters videos longer than **60 minutes**.
- Saves video URLs incrementally and finally into a **JSON file**.

---

## 2. `dl-Videos.py`

### Description:
This script creates a **YouTube Video Downloader** application using the **Gradio library** with a graphical user interface.

### Features:
- **Reads a JSON file** (`walking_tour_urls.json`) containing a list of YouTube URLs.
- **Gradio App Interface**:  
    The app is built with Gradio's `Blocks` layout and has two tabs:  
    - **"From URL" Tab**:  
      Allows users to paste a YouTube URL into a textbox.  
    - **"From JSON File" Tab**:  
      Loads URLs from a JSON file and displays them in a dropdown for selection.

- **Video Downloading**:  
    - Downloads videos using `yt_dlp` (a fork of `youtube-dl`).  
    - Supports **video quality up to 1080p (full resolution is 1920x1080 pixels)**.  
    - Merges **video and audio streams**.

### How to Run:
- Run the script and access the Gradio app locally at:  
  `http://127.0.0.1:7860`

---

## 3. `Youtube_url_info.py`

### Description:
- Retrieves **detailed metadata** about YouTube videos using:
  - **YouTube Data API v3**
  - **youtubesearchpython** library.

### Features:
- **Fetch Video Details** using YouTube Data API via `googleapiclient`:
    - Title
    - Channel Name and ID
    - Published Date
    - View Count
    - Like Count
    - Description
    - Tags
- **Video Filtering**:  
    - Filters videos longer than **60 minutes**.
- **Camera Info Extraction**:  
    - Extracts camera details from video descriptions (example logic included).
- **Video Link Construction**:  
    - Links are constructed as:  
      `https://www.youtube.com/watch?v=<video_id>`
- **Output**:  
    - Saves all video details in a **JSON file**.

### Additional Resources:
- Set up the YouTube Data API service object in your script:  
  [YouTube Data API Setup](https://www.youtube.com/watch?v=EPeDTRNKAVo)

---

## 4. Installation Instructions

To install all required packages, ensure you have `requirements.txt` and run the following command:

```bash
pip install -r requirements.txt

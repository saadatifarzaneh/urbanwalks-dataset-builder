import json
from googleapiclient.discovery import build
from youtubesearchpython import VideosSearch

# Your YouTube Data API key
API_KEY = "AIzaSyAt6SLlecsrNfQtTBGX18iDa0459VlysLo"
youtube = build('youtube', 'v3', developerKey=API_KEY)

queries = [
    'walking tour',
    'city walking tour',
    'virtual walking tour',
    'nature walking tour',
    'urban walking tour',
    'historic walking tour'
]
total_results = 100
results_per_page = 20
video_details = []
output_file = 'walking_tour_video_info01.json'


# Helper function to parse video duration into minutes
def duration_to_minutes(duration):
    if duration:
        parts = duration.split(':')
        if len(parts) == 2:  # Format: MM:SS
            return int(parts[0]) + int(parts[1]) / 60
        elif len(parts) == 3:  # Format: HH:MM:SS
            return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60
    return 0


# Extract camera info from description by checking against common camera keywords
def extract_camera_info(description):
    # List (or dict) of common cameras/brands you want to detect
    camera_keywords = [
        "gopro hero", "gopro", "dji osmo", "dji pocket", "sony a7",
        "sony alpha", "canon eos", "nikon d", "fujifilm", "panasonic lumix",
        "insta360", "osmo pocket", "iphone", "samsung galaxy"
    ]

    desc_lower = description.lower()
    found_cameras = []

    # Collect all matches found in the description
    for keyword in camera_keywords:
        if keyword in desc_lower:
            found_cameras.append(keyword)

    if found_cameras:
        # Join multiple findings (if any) or just return the first
        return ", ".join(found_cameras)
    else:
        return "N/A"


# Function to fetch detailed information about a video
def fetch_video_details(video_id):
    try:
        response = youtube.videos().list(
            part="snippet,statistics",
            id=video_id
        ).execute()

        if 'items' in response and len(response['items']) > 0:
            item = response['items'][0]
            snippet = item['snippet']
            statistics = item['statistics']

            video_info = {
                'id': video_id,
                'link': f"https://www.youtube.com/watch?v={video_id}",
                'title': snippet['title'],
                'channel_name': snippet['channelTitle'],
                'channel_id': snippet['channelId'],
                'duration_minutes': None,  # We'll update this after fetching from VideosSearch
                'published_at': snippet['publishedAt'],
                'view_count': statistics.get('viewCount', 'N/A'),
                'like_count': statistics.get('likeCount', 'N/A'),
                'description': snippet.get('description', ''),
                'tags': snippet.get('tags', []),
                # Use our newly improved function to detect camera info
                'camera_info': extract_camera_info(snippet.get('description', ''))
            }
            return video_info
    except Exception as e:
        print(f"Error fetching details for video {video_id}: {e}")
    return None


# Main loop for search and details collection
for query in queries:
    print(f"Searching for: {query}")
    videos_search = VideosSearch(query, limit=results_per_page)
    try_count = 0
    max_retries = 3

    while len(video_details) < total_results:
        try:
            results = videos_search.result()['result']

            for video in results:
                video_id = video['id']
                duration_minutes = duration_to_minutes(video.get('duration'))

                # Filter: only store videos with duration > 60 minutes
                if duration_minutes > 60:
                    detailed_info = fetch_video_details(video_id)
                    if detailed_info:
                        detailed_info['duration_minutes'] = duration_minutes
                        video_details.append(detailed_info)

            # Save progress incrementally
            with open(output_file, 'w') as f:
                json.dump(video_details, f, indent=4)

            # If we got fewer than 'results_per_page' videos, no more pages remain
            if len(results) < results_per_page:
                break

            videos_search.next()
            try_count = 0  # Reset retry counter on successful fetch
        except Exception as e:
            try_count += 1
            print(f"Error: {e}. Retrying... ({try_count}/{max_retries})")
            if try_count >= max_retries:
                print("Max retries reached. Moving to the next query.")
                break

# Save final results to a JSON file
with open(output_file, 'w') as f:
    json.dump(video_details, f, indent=4)

print(f"Finished! {len(video_details)} unique video details have been saved to {output_file}.")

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
new_urls_count = 10
results_per_page = 10
output_file = 'walking_tour_video_info.json'

# Load existing data
try:
    with open(output_file, 'r') as f:
        video_details = json.load(f)
except FileNotFoundError:
    video_details = []

# Helper function to parse video duration into minutes
def duration_to_minutes(duration):
    if duration:
        parts = duration.split(':')
        if len(parts) == 2:  # Format: MM:SS
            return int(parts[0]) + int(parts[1]) / 60
        elif len(parts) == 3:  # Format: HH:MM:SS
            return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60
    return 0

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
                'duration_minutes': None,  # We calculate this with VideosSearch below
                'published_at': snippet['publishedAt'],
                'view_count': statistics.get('viewCount', 'N/A'),
                'like_count': statistics.get('likeCount', 'N/A'),
                'description': snippet.get('description', ''),
                'tags': snippet.get('tags', []),
                'camera_info': extract_camera_info(snippet.get('description', ''))
            }
            return video_info
    except Exception as e:
        print(f"Error fetching details for video {video_id}: {e}")
    return None

# Extract camera info from description (dummy function, customize as needed)
def extract_camera_info(description):
    if "camera" in description.lower():
        return "Camera info detected"
    return "N/A"

# Main loop for search and details collection
added_count = 0
for query in queries:
    if added_count >= new_urls_count:
        break

    print(f"Searching for: {query}")
    videos_search = VideosSearch(query, limit=results_per_page)

    try:
        results = videos_search.result()['result']

        for video in results:
            if added_count >= new_urls_count:
                break

            video_id = video['id']
            duration_minutes = duration_to_minutes(video.get('duration'))

            if duration_minutes > 60:  # Filter by duration > 60 minutes
                detailed_info = fetch_video_details(video_id)
                if detailed_info:
                    detailed_info['duration_minutes'] = duration_minutes

                    # Check for duplicate entries
                    if not any(v['id'] == video_id for v in video_details):
                        video_details.append(detailed_info)
                        added_count += 1

                        # Save progress incrementally
                        with open(output_file, 'w') as f:
                            json.dump(video_details, f, indent=4)

    except Exception as e:
        print(f"Error: {e}. Moving to the next query.")

print(f"Finished! {added_count} new video details have been added to {output_file}.")

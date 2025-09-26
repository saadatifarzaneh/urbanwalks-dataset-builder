import json
from youtubesearchpython import VideosSearch


queries = [
    'walking tour', 
    'city walking tour', 
    'virtual walking tour', 
    'nature walking tour', 
    'urban walking tour', 
    'historic walking tour'
]
total_results = 5  
results_per_page = 20  
video_urls = []
output_file = 'walking_tour_urls01.json'  

# Helper function to parse video duration into minutes
def duration_to_minutes(duration):
    if duration:
        parts = duration.split(':')
        if len(parts) == 2:  # Format: MM:SS
            return int(parts[0]) + int(parts[1]) / 60
        elif len(parts) == 3:  # Format: HH:MM:SS
            return int(parts[0]) * 20 + int(parts[1]) + int(parts[2]) / 60
    return 0

# Loop through each query
for query in queries:
    print(f"Searching for: {query}")
    videos_search = VideosSearch(query, limit=results_per_page)
    try_count = 0
    max_retries = 3

    while len(video_urls) < total_results:
        try:
            # Get current results
            results = videos_search.result()['result']
            
            # Filter videos by duration (>60 minutes)
            filtered_results = [
                video['link'] for video in results
                if duration_to_minutes(video.get('duration')) > 60
            ]
            video_urls.extend(filtered_results)
            
            # Save progress incrementally
            with open(output_file, 'w') as f:
                json.dump(list(set(video_urls)), f, indent=4)
            
            # Stop if fewer results are returned than requested
            if len(results) < results_per_page:
                break

            # Fetch the next page of results
            videos_search.next()
            try_count = 0  # Reset retry counter on success
        except Exception as e:
            try_count += 1
            print(f"Error: {e}. Retrying... ({try_count}/{max_retries})")
            if try_count >= max_retries:
                print("Max retries reached. Moving to the next query.")
                break

# Filter duplicates and trim to the desired total results
video_urls = list(set(video_urls))[:total_results]

# Save final results to a JSON file
with open(output_file, 'w') as f:
    json.dump(video_urls, f, indent=4)

print(f"Finished! {len(video_urls)} unique video URLs longer than 50 minutes have been saved to {output_file}.")
# AIzaSyDFY6DkBT_m1WVU7R9_zt2q1mHb9kIymHQ
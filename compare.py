import json

# Load the JSON file and extract titles
with open("walking_tour_video_info002.json", "r") as json_file:
    data = json.load(json_file)
    # Assuming each element in the JSON file is a dictionary with a 'title' key
    titles_in_json = [video.get("title", "") for video in data]

# Load the list.txt file, each line should be a name
with open("list.txt", "r") as list_file:
    names_in_list = {line.strip() for line in list_file if line.strip()}

# Compare and print titles that are not in list.txt
for title in titles_in_json:
    if title not in names_in_list:
        print(title)

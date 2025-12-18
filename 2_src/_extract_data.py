import json
import csv
import os


def get_nested_value(data, keys):
    """Safely get nested value from dictionary using dot notation keys.
    If a key contains an array, returns the first value from it."""
    for key in keys.split('.'):
        if isinstance(data, dict) and key in data:
            data = data[key]
        else:
            return None

        # Check if current data is an array/list
        if isinstance(data, list):
            if data:  # Non-empty array
                data = data[0]  # Take first element
            else:  # Empty array
                return None

    # Final check in case the last value is an array
    if isinstance(data, list):
        if data:
            return data[0]
        else:
            return None

    return data

def check_value(field_name, value):
    """Check if value is null/empty and raise exception if it is"""
    if value is None or value == '':
        raise ValueError(f"Field '{field_name}' is null or empty")
    return value

def extract_file_data(lowlevel_path, highlevel_path, file_num, total_files):
    """Extract data from lowlevel and highlevel JSON files"""
    row = {}

    print(f"Processing file {file_num}/{total_files}: {os.path.basename(lowlevel_path)}")

    try:
        # Read lowlevel JSON
        with open(lowlevel_path, 'r', encoding='utf-8') as f:
            lowlevel_data = json.load(f)

        # Read highlevel JSON
        with open(highlevel_path, 'r', encoding='utf-8') as f:
            highlevel_data = json.load(f)

        # Extract lowlevel fields with validation
        row['artist_name'] = get_nested_value(lowlevel_data, "metadata.tags.artist")
        row['track_name'] = check_value('track_name', get_nested_value(lowlevel_data, "metadata.tags.title"))
        row['music_genre'] = get_nested_value(lowlevel_data, "metadata.tags.genre")

        """
        Returns genre predictions, decided not to use it in the end

        row['genre_dortmund_value'] = check_value('genre_dortmund_value', get_nested_value(highlevel_data, "highlevel.genre_dortmund.value"))
        row['genre_dortmund_probability'] = check_value('genre_dortmund_probability', get_nested_value(highlevel_data, "highlevel.genre_dortmund.probability"))
        row['genre_electronic_value'] = check_value('genre_electronic_value', get_nested_value(highlevel_data, "highlevel.genre_electronic.value"))
        row['genre_electronic_probability'] = check_value('genre_electronic_probability', get_nested_value(highlevel_data, "highlevel.genre_electronic.probability"))
        row['genre_rosamerica_value'] = check_value('genre_rosamerica_value', get_nested_value(highlevel_data, "highlevel.genre_rosamerica.value"))
        row['genre_rosamerica_probability'] = check_value('genre_rosamerica_probability', get_nested_value(highlevel_data, "highlevel.genre_rosamerica.probability"))
        row['genre_tzanetakis_value'] = check_value('genre_tzanetakis_value', get_nested_value(highlevel_data, "highlevel.genre_tzanetakis.value"))
        row['genre_tzanetakis_probability'] = check_value('genre_tzanetakis_probability', get_nested_value(highlevel_data, "highlevel.genre_tzanetakis.probability"))

        row['genre_predicted'] = max([
            (row['genre_dortmund_probability'], row['genre_dortmund_value']),
            (row['genre_electronic_probability'], row['genre_electronic_value']),
            (row['genre_rosamerica_probability'], row['genre_rosamerica_value']),
            (row['genre_tzanetakis_probability'], row['genre_tzanetakis_value'])
        ], key = lambda x: x[0])[1]

        """
        # more Lowlevel fields
        row['duration'] = check_value('duration', get_nested_value(lowlevel_data, "metadata.audio_properties.length"))
        row['key'] = check_value('key', get_nested_value(lowlevel_data, "tonal.key_key"))
        row['mode'] = check_value('mode', get_nested_value(lowlevel_data, "tonal.key_scale"))
        row['tempo'] = check_value('tempo', get_nested_value(lowlevel_data, "rhythm.bpm"))
        row['loudness'] = check_value('loudness', get_nested_value(lowlevel_data, "lowlevel.average_loudness"))

        # Extract highlevel fields
        row['danceability'] = check_value('danceability', get_nested_value(highlevel_data, "highlevel.danceability.all.danceable"))
        row['instrumentalness'] = check_value('instrumentalness', get_nested_value(highlevel_data, "highlevel.voice_instrumental.all.instrumental"))
        row['mood_acoustic'] = check_value('mood_acoustic', get_nested_value(highlevel_data, "highlevel.mood_acoustic.all.acoustic"))
        row['mood_aggressive'] = check_value('mood_aggressive', get_nested_value(highlevel_data, "highlevel.mood_aggressive.all.aggressive"))
        row['mood_electronic'] = check_value('mood_electronic', get_nested_value(highlevel_data, "highlevel.mood_electronic.all.electronic"))
        row['mood_happy'] = check_value('mood_happy', get_nested_value(highlevel_data, "highlevel.mood_happy.all.happy"))
        row['mood_party'] = check_value('mood_party', get_nested_value(highlevel_data, "highlevel.mood_party.all.party"))
        row['mood_relaxed'] = check_value('mood_relaxed', get_nested_value(highlevel_data, "highlevel.mood_relaxed.all.relaxed"))
        row['mood_sad'] = check_value('mood_sad', get_nested_value(highlevel_data, "highlevel.mood_sad.all.sad"))
        #row['timbre'] = check_value('timbre', get_nested_value(highlevel_data, "highlevel.timbre.all.bright"))
        #row['tonal'] = check_value('tonal', get_nested_value(highlevel_data, "highlevel.tonal_atonal.all.atonal"))

        return row
    
    except ValueError as e:
        print(f"ERROR: {e}")
        print(f"File: {lowlevel_path}")
        return None
    
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error processing {lowlevel_path}: {e}")
        return None

def main():
    lowlevel_dir = "./lowlevel" 
    highlevel_dir = "./highlevel"
    output_csv = "../0_data/_raw/extracted_data.csv"

    # Column headers in the order specified
    fieldnames = [
        'artist_name',
        'track_name',
        'music_genre',
        #'genre_dortmund_value',
        #'genre_dortmund_probability',
        #'genre_electronic_value',
        #'genre_electronic_probability',
        #'genre_rosamerica_value',
        #'genre_rosamerica_probability',
        #'genre_tzanetakis_value',
        #'genre_tzanetakis_probability',
        #'genre_predicted',
        'duration',
        'key',
        'mode',
        'tempo',
        'loudness',
        'danceability',
        'instrumentalness',
        'mood_acoustic',
        'mood_aggressive',
        'mood_electronic',
        'mood_happy',
        'mood_party',
        'mood_relaxed',
        'mood_sad'
        #'timbre',
        #'tonal'
    ]

    # Find all JSON files in lowlevel directory
    lowlevel_files = []
    for root, dirs, files in os.walk(lowlevel_dir):
        for file in files:
            if file.endswith('.json'):
                lowlevel_files.append(os.path.join(root, file))

    total_files = len(lowlevel_files)
    print(f"Found {total_files} lowlevel JSON files")
    print("Starting processing...")
    print("-" * 50)

    # Open CSV file for writing
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        processed_count = 0
        successful_count = 0

        # Process files and write one at a time
        for i, lowlevel_path in enumerate(lowlevel_files, 1): # 0?
            # Construct corresponding highlevel path
            rel_path = os.path.relpath(lowlevel_path, lowlevel_dir)
            highlevel_path = os.path.join(highlevel_dir, rel_path)

            if os.path.exists(highlevel_path):
                row_data = extract_file_data(lowlevel_path, highlevel_path, i, total_files)
                processed_count += 1

                if row_data:
                    writer.writerow(row_data)
                    successful_count += 1
            else:
                print(f"Warning: No matching highlevel file for {lowlevel_path}")

    print("-" * 50)
    print(f"\nProcessing complete!")
    print(f"Total files found: {total_files}")
    print(f"Files processed: {processed_count}")
    print(f"Successfully extracted: {successful_count}")
    print(f"Output saved to {output_csv}")

if __name__ == "__main__":
    main()
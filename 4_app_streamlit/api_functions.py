import csv
import requests
import time

import pandas as pd
import streamlit as st

from io import StringIO

def search_musicbrainz(song_name, artist_name=None):
    """Search for a song on MusicBrainz API"""
    try:
        url = "https://musicbrainz.org/ws/2/recording"
        params = {
            "query": f'recording:"{song_name}"',
            "fmt": "json",
            "limit": 10  # Increased limit to have more chances of finding tracks with data
        }
        if artist_name:
            params["query"] = f'recording:"{song_name}" AND artist:"{artist_name}"'

        headers = {
            "User-Agent": "MusicAnalysisTool/1.0 (matildevaleruz@gmail.com)"
        }

        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        recordings = data.get("recordings", [])

        if not recordings:
            st.warning("No se han encontrado resultados. Prueba otra canción.")
            return None

        return recordings

    except requests.exceptions.RequestException as e:
        st.error(f"Error conectándose a MusicBrainz: {e}")
        return None
    except Exception as e:
        st.error(f"Ha ocurrido un error: {e}")
        return None

def check_acousticbrainz_data(mbid):
    """Quick check if AcousticBrainz data exists for a recording"""
    try:
        url = f"https://acousticbrainz.org/api/v1/{mbid}/high-level"
        params = {"n": 0}
        headers = {"Accept": "application/json"}

        response = requests.get(url, params=params, headers=headers, timeout=5)

        # Return True if data exists (200), False if not (404)
        if response.status_code == 200:
            return True
        elif response.status_code == 404:
            return False
        else:
            # For other errors, be conservative and return False
            return False

    except:
        # If any error occurs, assume no data
        return False

def filter_recordings_with_acoustic_data(recordings):
    """Filter MusicBrainz recordings to only those with AcousticBrainz data"""
    if not recordings:
        return []

    # Show a progress bar
    progress_bar = st.progress(0)
    status_text = st.empty()

    filtered_results = []
    total = len(recordings)

    for idx, recording in enumerate(recordings):
        mbid = recording.get("id")
        if not mbid:
            continue

        # Update progress
        progress_percent = (idx + 1) / total
        progress_bar.progress(progress_percent)
        artist = recording.get("artist-credit", [{}])[0].get("artist", {}).get("name", "Unknown Artist")
        title = recording.get("title", "Unknown Title")
        status_text.text(f"Checking: {artist} - {title} ({idx + 1}/{total})")

        # Check if acoustic data exists
        if check_acousticbrainz_data(mbid):
            filtered_results.append(recording)

        # Add small delay to be respectful to the API
        time.sleep(0.2)

    # Clean up progress indicators
    progress_bar.empty()
    status_text.empty()

    return filtered_results

def get_acousticbrainz_highdata(mbid):
    """Get acoustic analysis data from AcousticBrainz"""
    try:
        url = f"https://acousticbrainz.org/api/v1/{mbid}/high-level"
        params = {"n": 0}
        headers = {"Accept": "application/json"}

        response = requests.get(url, params=params, headers=headers, timeout=10)

        if response.status_code == 404:
            st.error("No acoustic analysis data found for this track.")
            return None

        response.raise_for_status()
        data = response.json()
        return data

    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to AcousticBrainz: {e}")
        return None
    except Exception as e:
        st.error(f"An error occurred: {e}")
        return None

def get_acousticbrainz_lowdata(mbid):
    """Get acoustic analysis data from AcousticBrainz"""
    try:
        url = f"https://acousticbrainz.org/api/v1/{mbid}/low-level"
        params = {"n": 0}
        headers = {"Accept": "application/json"}

        response = requests.get(url, params=params, headers=headers, timeout=10)

        if response.status_code == 404:
            st.error("No acoustic analysis data found for this track.")
            return None

        response.raise_for_status()
        data = response.json()
        return data

    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to AcousticBrainz: {e}")
        return None
    except Exception as e:
        st.error(f"An error occurred: {e}")
        return None

def extract_data(acoustic_data, acoustic_lowdata):
    """Extract the required fields from AcousticBrainz response"""
    try:
        result = {}

        def safe_get(data, keys, default="N/A"):
            current = data
            for key in keys:
                if isinstance(current, dict) and key in current:
                    current = current[key]
                else:
                    return default
            return current

        def handle_value(value):
            if isinstance(value, list):
                return value[0] if len(value) > 0 else "N/A"
            elif value is None:
                return "N/A"
            else:
                return value

        # Extract fields
        artist_name = safe_get(acoustic_data, ["metadata", "tags", "artist"])
        result["artist_name"] = handle_value(artist_name)

        track_name = safe_get(acoustic_data, ["metadata", "tags", "title"])
        result["track_name"] = handle_value(track_name)

        music_genre = safe_get(acoustic_data, ["metadata", "tags", "genre"])
        result["music_genre"] = handle_value(music_genre)

        # Basic audio properties
        result["duration"] = safe_get(acoustic_data, ["metadata", "audio_properties", "length"])

        # Tonal features
        result["key"] = safe_get(acoustic_lowdata, ["tonal", "key_key"])
        result["mode"] = safe_get(acoustic_lowdata, ["tonal", "key_scale"])

        # Rhythm features
        result["tempo"] = safe_get(acoustic_lowdata, ["rhythm", "bpm"])
        result["loudness"] = safe_get(acoustic_lowdata, ["lowlevel", "average_loudness"])

        # Mood and style features
        result["danceability"] = safe_get(acoustic_data, ["highlevel", "danceability", "all", "danceable"])
        result["instrumentalness"] = safe_get(acoustic_data, ["highlevel", "voice_instrumental", "all", "instrumental"])

        # Mood features
        result["mood_acoustic"] = safe_get(acoustic_data, ["highlevel", "mood_acoustic", "all", "acoustic"])
        result["mood_aggressive"] = safe_get(acoustic_data, ["highlevel", "mood_aggressive", "all", "aggressive"])
        result["mood_electronic"] = safe_get(acoustic_data, ["highlevel", "mood_electronic", "all", "electronic"])
        result["mood_happy"] = safe_get(acoustic_data, ["highlevel", "mood_happy", "all", "happy"])
        result["mood_party"] = safe_get(acoustic_data, ["highlevel", "mood_party", "all", "party"])
        result["mood_relaxed"] = safe_get(acoustic_data, ["highlevel", "mood_relaxed", "all", "relaxed"])
        result["mood_sad"] = safe_get(acoustic_data, ["highlevel", "mood_sad", "all", "sad"])

        return result

    except Exception as e:
        st.error(f"Error extracting data: {e}")
        return None

def handle_track_select(mbid, track_name):
    """Handle track selection forcing fresh select"""
    if 'acoustic_data' in st.session_state:
        del st.session_state.acoustic_data
    if 'acoustic_lowdata' in st.session_state:
        del st.session_state.acoustic_lowdata
    
    st.session_state.selected_track_id = mbid
    st.session_state.processing_track = track_name
    st.session_state.show_results = True

def safe_string_for_filename(value):
    """Convert a value to a safe string for use in filenames"""
    if value == "N/A" or value is None:
        return "Unknown"
    elif isinstance(value, list):
        value = value[0] if len(value) > 0 else "Unknown"
    return str(value).replace(" ", "_")

def convert_data(json_data):
    # Column headers in the order specified
    fieldnames = [
        'artist_name',
        'track_name',
        'music_genre',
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
    ]

    csv_output = StringIO()
    csv_writer = csv.DictWriter(csv_output, fieldnames=fieldnames)
    csv_writer.writeheader()
    csv_writer.writerow(json_data)

    csv_data = csv_output.getvalue()

    csv_output.close()

    df = pd.read_csv(StringIO(csv_data))

    all_keys = ['A', 'A#', 'B', 'C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#']
    df['key'] = pd.Categorical(df['key'], categories=all_keys)
    df = pd.get_dummies(df, columns=['key'])

    df['mode'] = df['mode'] == 'major'

    return df
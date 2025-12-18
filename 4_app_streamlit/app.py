import time
import numpy as np
import pandas as pd
import pickle
import streamlit as st

from api_functions import *

# Configure page
st.set_page_config(page_title="Predictor de género", page_icon="🎵", layout="wide")

# Title and description
st.title("🎵 Herramienta de análisis musical")


# Initialize session state variables
if 'search_results' not in st.session_state:
    st.session_state.search_results = None
if 'selected_track_id' not in st.session_state:
    st.session_state.selected_track_id = None
if 'acoustic_data' not in st.session_state:
    st.session_state.acoustic_data = None
if 'search_query' not in st.session_state:
    st.session_state.search_query = ""
if 'show_results' not in st.session_state:
    st.session_state.show_results = False
if 'processing_track' not in st.session_state:
    st.session_state.processing_track = None


# Main interface
with st.container():
    col1, col2 = st.columns([2, 1])

    with col1:
        search_query = st.text_input(
            "Título:",
            placeholder="ej., 'Bohemian Rhapsody'",
            key="search_input"
        )

        search_query_artist = st.text_input(
            "Artista:",
            placeholder="ej., 'Queen'",
            key="artist_input"
        )

        search_button = st.button("🔍 Buscar", type="primary", use_container_width=True)

    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

# Handle search
if search_button and search_query:
    with st.spinner("Buscando en MusicBrainz..."):
        results = search_musicbrainz(search_query, search_query_artist)
        if results:
            # Automatically filter for tracks with AcousticBrainz data
            with st.spinner("Comprobando datos..."):
                filtered_results = filter_recordings_with_acoustic_data(results)

                if filtered_results:
                    st.session_state.search_results = filtered_results
                    st.session_state.show_results = True
                    st.session_state.selected_track_id = None
                    st.session_state.acoustic_data = None
                    st.session_state.search_query = search_query

                    if len(filtered_results) < len(results):
                        st.info(f"Se han encontrado {len(results)} pistas, pero solo {len(filtered_results)} tienen análisis acústico.")
                else:
                    st.warning("No hay análisis acústico de esa canción, prueba con otra.")
                    st.session_state.search_results = None
                    st.session_state.show_results = False

            st.rerun()

# Display search results if available
if st.session_state.show_results and st.session_state.search_results:
    st.subheader("Resultados:")

    for idx, recording in enumerate(st.session_state.search_results[:5]):  # Show at most 5 filtered results
        artist = recording.get("artist-credit", [{}])[0].get("artist", {}).get("name", "Unknown Artist")
        title = recording.get("title", "Unknown Title")
        mbid = recording.get("id", "")

        col1, col2 = st.columns([4, 1])
        with col1:
            st.write(f"**{title}** - *{artist}*")
        with col2:
            if st.button(f"Seleccionar", key=f"select_{mbid}_{idx}"):
                handle_track_select(mbid, title)
                st.rerun()
        st.divider()

# Handle track selection and fetch acoustic data
if st.session_state.selected_track_id and not st.session_state.acoustic_data:
    with st.spinner(f"Obteniendo datos de '{st.session_state.processing_track}'..."):
        acoustic_data = get_acousticbrainz_highdata(st.session_state.selected_track_id)
        time.sleep(1)
        acoustic_lowdata = get_acousticbrainz_lowdata(st.session_state.selected_track_id)

        if acoustic_data:
            st.session_state.acoustic_data = acoustic_data
            st.session_state.acoustic_lowdata = acoustic_lowdata
            st.rerun()
        else:
            st.error("No se han conseguido datos, prueba con otra canción.")

# Display acoustic analysis
if st.session_state.acoustic_data:
    st.divider()

    extracted_data = extract_data(st.session_state.acoustic_data, st.session_state.acoustic_lowdata)

    if extracted_data:
        st.subheader("🎶 Información")
        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**Artista:** {extracted_data['artist_name']}")
            st.write(f"**Cancón:** {extracted_data['track_name']}")
            st.write(f"**Género:** {extracted_data['music_genre']}")

        with col2:
            st.write(f"**Clave:** {extracted_data['key']}")
            st.write(f"**Modo:** {extracted_data['mode']}")
            st.write(f"**Tempo:** {extracted_data['tempo']} BPM")

        st.divider()
        st.subheader("💃 Estilo y emoción")

        mood_cols = st.columns(4)
        mood_data = {
            "Instrumental": extracted_data["instrumentalness"],
            "Acoustic": extracted_data["mood_acoustic"],
            "Aggressive": extracted_data["mood_aggressive"],
            "Electronic": extracted_data["mood_electronic"],
            "Happy": extracted_data["mood_happy"],
            "Party": extracted_data["mood_party"],
            "Relaxed": extracted_data["mood_relaxed"],
            "Sad": extracted_data["mood_sad"]
        }

        mood_items = list(mood_data.items())
        for idx, (mood, value) in enumerate(mood_items):
            with mood_cols[idx % 4]:
                st.write(f"**{mood}:** {value}")
                if value != "N/A":
                    try:
                        prob = float(value)
                        st.progress(prob)
                    except (ValueError, TypeError):
                        st.write("No hay datos de probabilidad")

        df = convert_data(extracted_data)

        with st.expander("Ver datos extraídos"):
            st.dataframe(df)

        X = df.drop(columns=['artist_name', 'track_name', 'music_genre'])

        #escalar
        with open("../3_models/scaler.pkl", "rb") as f:
            scaler = pickle.load(f)


        X_scaled = scaler.transform(X)

        #cargar modelo
        with open("../3_models/final_model.pkl", "rb") as f:
            model = pickle.load(f)

        #predecir
#        pred = model.predict(X_scaled)

        # Get prediction probabilities
        probabilities = model.predict_proba(X_scaled)  # Shape: (n_samples, n_classes)

        # Get top 3 classes for each sample
        top3_indices = np.argsort(probabilities, axis=1)[:, -3:]  # Indices of top 3
        top3_probs = np.sort(probabilities, axis=1)[:, -3:]  # Corresponding probabilities

        gen_int = {
            'H-H/Rap': 0,
            'Rock': 1,
            'Classical': 2,
            'Metal': 3,
            'Pop': 4,
            'Folk': 5,
            'Electronic': 6,
            'RnB': 7,
            'Jazz': 8,
            'Reggae': 9
        }

        # Convert indices to class labels
#        top3_classes = model.classes_[top3_indices]

        label_array = np.array(list(gen_int.keys()))
        top3_classes = label_array[top3_indices]

        # Reverse order so highest probability comes first
        top3_classes = top3_classes[:, ::-1]
        top3_probs = top3_probs[:, ::-1]

        # Display for first sample
#        print(f"Top 3 classes: {top3_classes[0]}")
#        print(f"Probabilities: {top3_probs[0]}")

        df_first_sample = pd.DataFrame({
            'Géneros': top3_classes[0],
            'Probabilidad': top3_probs[0]
        })
        
        st.subheader("Top 3 Predicciones")
        st.table(df_first_sample)

# Footer
st.divider()
st.caption("""
**Nota:** Esta herramienta utiliza las APIs de [MusicBrainz](https://musicbrainz.org/) y
[AcousticBrainz](https://acousticbrainz.org/). ¡Gracias a todos los contribuyentes!
""")
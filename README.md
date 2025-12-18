# Predictor de Género Musical

Este proyecto es una herramienta de Machine Learning para clasificar el género de una canción a partir de sus características acústicas. Incluye un pipeline completo para procesar los datos, entrenar y evaluar modelos, así como una aplicación web interactiva construida con Streamlit para realizar predicciones en tiempo real.

## 🎵 Características

- **Búsqueda de Canciones**: Utiliza la API de [MusicBrainz](https://musicbrainz.org/) para encontrar canciones por título y artista.
- **Análisis Acústico**: Obtiene datos acústicos detallados de la API de [AcousticBrainz](https://acousticbrainz.org/).
- **Predicción de Género**: Emplea un modelo de Machine Learning para predecir los 3 géneros más probables de una canción.
- **Visualización de Datos**: Muestra características acústicas clave como el tempo, la tonalidad, el modo y las probabilidades de diferentes "moods" (triste, feliz, agresivo, etc.).
- **Pipeline de ML**: Contiene scripts para automatizar el procesamiento de datos, el entrenamiento del modelo final y su evaluación.

## 📂 Estructura del Proyecto

```
├── 0_data/          # Datos brutos, procesados, de entrenamiento y test.
├── 1_notebooks/     # Jupyter Notebooks para análisis y exploración.
├── 2_src/           # Código fuente del pipeline de Machine Learning.
│   ├── main.py        # Script principal para ejecutar el pipeline completo.
│   ├── data_processing.py
│   ├── training.py
│   └── evaluation.py
├── 3_models/        # Modelos entrenados y serializados (.pkl).
├── 4_app_streamlit/ # Aplicación web con Streamlit.
│   ├── app.py         # Código principal de la aplicación.
│   └── requirements.txt # Dependencias de la aplicación.
└── README.md        # Este archivo.
```

## ⚙️ Instalación

1.  **Clonar el repositorio:**
    ```bash
    git clone <URL-del-repositorio>
    cd <nombre-del-repositorio>
    ```

2.  **Crear un entorno virtual (recomendado):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    ```

3.  **Instalar las dependencias para la aplicación Streamlit:**
    Las librerías principales para la aplicación se encuentran en el archivo `requirements.txt`.
    ```bash
    pip install -r 4_app_streamlit/requirements.txt
    ```
    *Nota: Para ejecutar el pipeline de entrenamiento completo (`2_src`) o los notebooks (`1_notebooks`), podrías necesitar instalar librerías adicionales como `scikit-learn`, `pandas`, `xgboost`, etc. Revisa los `import` en los archivos correspondientes.*

## 🚀 Uso de la Aplicación Web

Para iniciar la interfaz de Streamlit, ejecuta el siguiente comando en tu terminal:

```bash
streamlit run 4_app_streamlit/app.py
```

Esto abrirá una nueva pestaña en tu navegador con la aplicación lista para usar.

## Próximos Pasos y Notas Finales

Este proyecto ha sido un desafío que ha requerido un esfuerzo considerable. Aún así, no ha resultado tan bien como esperaba y me he quedado con muchas ideas y ganas de seguir mejorándolo.

Algunas de las líneas de trabajo futuro que me gustaría explorar son:

- Experimentar con arquitecturas de modelos más complejas (como redes neuronales) para mejorar la precisión.
- Ampliar la cantidad de características extraídas de AcousticBrainz.
- Probar con diferentes maneras de agrupar los géneros.
- Mejorar la interfaz de usuario.
- Optimizar el rendimiento de la obtención de datos en tiempo real.

Aunque por ahora tiene que descansar, mi proyecto y yo tenemos una cita para el futuro. ¡Volveremos con más energía y mejores ideas!
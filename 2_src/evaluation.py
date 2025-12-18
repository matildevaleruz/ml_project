from paths import *

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

from sklearn.metrics import confusion_matrix, classification_report, accuracy_score

import pickle

# para visualizaciones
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

def evaluate_model(df, model):    
    # separar x e y
    X_test = df.drop(columns=['artist_name', 'track_name', 'music_genre', 'genre_key'])
    y_test = df['genre_key']
    
    print(f'Shape: X={X_test.shape}, y={y_test.shape}')
    
    # escalar
    print('Escalando los datos...')
    with open(path_scaler, "rb") as f:
        scaler = pickle.load(f)
   
    X_test_scaled = scaler.transform(X_test)
    
    # predecir
    print('Realizando predicciones...')
    pred = model.predict(X_test_scaled)
    
    # matriz de confusión
    nor_matrix = confusion_matrix(y_test, pred, normalize='true')
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(nor_matrix, annot=True,
                cmap='Greens',
                fmt='.2f',
                vmin=0,
                vmax=1,
                xticklabels=gen_int.keys(),
                yticklabels=gen_int.keys())
    plt.title('Random Forest - Matriz de Confusión Normalizada')
    plt.tight_layout()
    plt.show()
    
    # recall por clase
    print('\n=== Recall por Clase ===')
    acc_class = nor_matrix.diagonal()
    
    for genre, acc in zip(gen_int.keys(), acc_class):
        print(f"{genre:15}: {acc:.2%}")
    
    # accuracy general
    overall_accuracy = accuracy_score(y_test, pred)
    print(f"\n=== Accuracy General ===\n{overall_accuracy:.2%}")
    
    # Classification report
    print('\n=== Classification Report ===')
    print(classification_report(y_test, pred, 
                                target_names=list(gen_int.keys()),
                                digits=3))
    
    


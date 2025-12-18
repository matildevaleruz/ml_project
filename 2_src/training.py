from paths import *

import pandas as pd

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

import pickle
import yaml

def train_model(df):    
    # separar train y test
    print('Separando train y test...')
    df_train, df_test = train_test_split(df, 
                                   test_size=0.2, 
                                   random_state=43,
                                   stratify=df['genre_key']
    )
    
    df_train.to_csv(path_train, index=False)
    df_test.to_csv(path_test, index=False)
    print('Datos train y test guardados.')
    
    # preparar datos
    X_train = df_train.drop(columns=['artist_name', 'track_name', 'music_genre', 'genre_key'])
    y_train = df_train['genre_key']
    X_test = df_test.drop(columns=['artist_name', 'track_name', 'music_genre', 'genre_key'])
    y_test = df_test['genre_key']
    
    print(f'Shapes: \nX_train:{X_train.shape}, \ny_train:{y_train.shape}, '
          f'\nX_test:{X_test.shape}, \ny_test:{y_test.shape}')
    
    # escalar
    print('Escalando datos...')
    scaler = StandardScaler()
    
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    pickle.dump(scaler, open(path_scaler, "wb"))
    print('Scaler guardado.')
    
    # definir modelo
    rf = RandomForestClassifier(
        class_weight='balanced',
        random_state=43
    )
    
    # definir parámetros
    param_grid_rf = {
        'n_estimators': [100, 150],
        'max_depth': [8, 12],
        'min_samples_split': [10, 20],
        'min_samples_leaf': [5, 10]
    }
    
    # hacer grid search
    print('Realizando GridSearch...')
    grid_rf = GridSearchCV(
        rf,
        param_grid_rf,
        cv=5,
        scoring='balanced_accuracy',
        verbose=3,
        n_jobs=-1,
        return_train_score=True
    )
    
    grid_rf.fit(X_train_scaled, y_train)
    
    print('Mejor score:', grid_rf.best_score_)
    print('Mejores parámetros:', grid_rf.best_params_)
    
    # guardar mejor modelo
    with open(path_model, "wb") as f:
        pickle.dump(grid_rf.best_estimator_, f)
    print('Modelo final guardado')
    
    # guardar configuración(parámetros)
    config = grid_rf.best_estimator_.get_params()
    
    with open(path_config, "w") as f:
        yaml.dump(config, f, default_flow_style=False)
    print('Configuración guardada')
    
    # Return model
    return grid_rf.best_estimator_

import pandas as pd

from paths import path_raw, path_processed

def process_data(input_csv=path_raw, 
                 output_csv=path_processed):
    print('Cargando archivo...')
    df = pd.read_csv(input_csv)

    print('Transformando target...')
    df.loc[df['music_genre'].isin(['Hip-Hop', 'Rap']), 'music_genre'] = 'H-H/Rap'

    rnb_co = [
        'R&B',
        'Contemporary R&B',
        "Rhythm'N'Blues",
        'Rnb Swing'
    ]
    df.loc[df['music_genre'].isin(rnb_co), 'music_genre'] = 'RnB'

    reggae_co = [
        'Reggae',
        'Dancehall', 
        'Ska',
        'Roots Reggae',
        'Dub',
        'Reggae/Electro/Dub',
        'Electro Dub'
    ]
    df.loc[df['music_genre'].isin(reggae_co), 'music_genre'] = 'Reggae'

    jazz_co = [ 
        'Jazz',
        'Jazz-In-Paris',
        'Hard Bop',
        'Post-Bop',
        'Bop',
        'Gypsy Jazz',
        'Jazz Vocal',
        'Jazz And Blues'
    ]
    df.loc[df['music_genre'].isin(jazz_co), 'music_genre'] = 'Jazz'

    metal_co = [
        'Metal',
        'Heavy Metal',
        'Progressive Metal',
        'Symphonic Metal',
        'Power Metal',
        'Death Metal',
        'Melodic Death Metal',
        'Stoner Metal',
        'Doom Metal',
        'Progressive Death Metal',
        'Sludge Metal',
        'Death metal',
        'Extreme Power Metal'
    ]
    df.loc[df['music_genre'].isin(metal_co), 'music_genre'] = 'Metal'

    df = df[df['music_genre'].isin(['Rock',
                                    'H-H/Rap',
                                    'Classical',
                                    'Pop',
                                    'Folk',
                                    'Electronic',
                                    'Metal',
                                    'RnB',
                                    'Jazz',
                                    'Reggae'
                                     ])] 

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

    df['genre_key'] = df['music_genre'].map(gen_int)
    print(f"Géneros: {df['music_genre'].unique()}")

    print('Transformando columnas...')
    df = pd.get_dummies(df, columns=['key'])

    df['mode'] = df['mode'] == 'major'
    print('Datos procesados.')

    print(df.shape)

    print('Guardando dataset...')
    df.to_csv(output_csv, index=False)

    return df
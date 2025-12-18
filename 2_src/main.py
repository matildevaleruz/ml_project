from data_processing import process_data
from training import train_model
from evaluation import evaluate_model

# configurar en paths.py

def main():
    print("Procesando datos...")
    df = process_data()
    print("Datos procesados.")

    print("Entrenando modelo...")
    model = train_model(df)
    print("Modelo entrenado.")

    print("Evaluando modelo...")
    evaluate_model(df, model)
    print("Modelo evaluado.")

if __name__ == '__main__':
    main()

from src.tools.data_cleaner import analisar_dataset_ab

input_data = {
    "file_path": "/Users/nicollybrasil/Downloads/dataset_02_parceiroB.csv"
}

resultado = analisar_dataset_ab.invoke(input_data)

print(resultado)
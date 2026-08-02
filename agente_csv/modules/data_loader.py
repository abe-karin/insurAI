import zipfile
import pandas as pd
import io
import os

def processar_upload_zip(arquivo_zip):
    """
    Recebe um arquivo zipado, extrai os CSVs e o dicionário de dados (se houver),
    e retorna um dicionário de DataFrames e o texto do dicionário.
    """
    dataframes = {}
    dicionario_texto = ""
    
    try:
        # Abre o arquivo ZIP apenas uma vez
        with zipfile.ZipFile(arquivo_zip, 'r') as z:
            for nome_arquivo in z.namelist():
                
                # Ignora pastas ou arquivos ocultos do sistema (como os do MacOS)
                if nome_arquivo.startswith('__MACOSX') or nome_arquivo.endswith('/'):
                    continue
                    
                # Lê os arquivos .csv
                if nome_arquivo.endswith('.csv'):
                    with z.open(nome_arquivo) as f:
                        # Assumindo separador por vírgula (ajustar para ';' se necessário)
                        df = pd.read_csv(f)
                        dataframes[nome_arquivo] = df
                
                # Lê o dicionário de dados
                elif "dicionario" in nome_arquivo.lower() and nome_arquivo.endswith(('.txt', '.md')):
                    with z.open(nome_arquivo) as f:
                        dicionario_texto = f.read().decode('utf-8')
                        
        # Retorna ambos de uma só vez no final do processo
        return dataframes, dicionario_texto
        
    except Exception as e:
        raise ValueError(f"Erro ao processar o arquivo ZIP: {str(e)}")
import pandas as pd
import numpy as np
import os

def faxina_geral(arquivo):
    
    print(f"---> Começando a limpeza do: {arquivo}")
    
    # 1. Tenta ler o arquivo (ajuda com o erro comum de encoding no BR)
    try:
        df = pd.read_csv(arquivo, sep=None, engine='python', encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(arquivo, sep=None, engine='python', encoding='latin1')
    except Exception as e:
        df = pd.read_excel(arquivo)

    # Tira espaços, bota tudo minusculo e troca espaço por underscore
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('.', '_')

    # Limpeza das strings (o básico que sempre esquecem)
    cols_texto = df.select_dtypes(include=['object']).columns
    for col in cols_texto:
        # Remove espaços sobrando e converte 'nan' de texto pra nulo de verdade
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace(['nan', 'None', 'NULL', 'null', ''], np.nan)

    # Ajuste de números (O clássico: vírgula no lugar de ponto)
    # Se a coluna for texto mas tiver cara de número (ex: "1.200,50"), a gente limpa
    for col in cols_texto:
        if df[col].str.contains(',', na=False).any():
            try:
                df[col] = df[col].str.replace('.', '', regex=False).str.replace(',', '.', regex=False).astype(float)
            except:
                pass

    for col in df.columns:
        if 'data' in col or 'dt_' in col or 'vencimento' in col:
            df[col] = pd.to_datetime(df[col], errors='coerce')

    # Removendo as duplicates
    antes = len(df)
    df = df.drop_duplicates()
    if len(df) < antes:
        print(f"   [!] Joguei fora {antes - len(df)} linhas repetidas.")

    print(f"---> Faxina concluída! Sobraram {df.shape[0]} linhas limpas.")
    return df

if __name__ == "__main__":
    # mude o nome de nome_doc para o arquivo que você deseja limpar
    nome_doc = "base_vendas_2025.csv"
    
    if os.path.exists(nome_doc):
        df_limpo = faxina_geral(nome_doc)
        df_limpo.to_csv("base_pronta.csv", index=False)
        print("Salvo em: base_pronta.csv")
    else:
        print("Arquivo não achado.")
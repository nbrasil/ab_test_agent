import os
import csv
import gspread
from google.oauth2.service_account import Credentials
from langchain_core.tools import tool
from pydantic import BaseModel, Field

class RegistrarTesteInput(BaseModel):
    nome_teste: str = Field(..., description="Nome formal e limpo do teste (ex: Teste A/B de Cashback - Parceiro B). Não inclua nomes de arquivos.")
    descricao: str = Field(..., description="Apenas uma frase curta contendo o contexto e o objetivo principal do teste.")
    resultado: str = Field(..., description="Resumo executivo direto. Indique a variante vencedora, sua Margem de Lucro e Compradores. Cite o ganho percentual em relação aos perdedores. Use valores abreviados (ex: R$ 286k, R$ 4M).")
    decisao: str = Field(..., description="Ação clara seguida de uma justificativa em uma única frase (ex: 'Escalar Grupo 1 para 100% do tráfego pois dobra a margem mantendo a retenção').")

@tool("registrar_resultado_teste", args_schema=RegistrarTesteInput)
def registrar_resultado_teste(nome_teste: str, descricao: str, resultado: str, decisao: str) -> str:
    """Registra o veredito do teste A/B no Google Sheets (se configurado) ou em CSV local."""
    
    if os.path.exists("credentials.json"):
        try:
            scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
            credentials = Credentials.from_service_account_file("credentials.json", scopes=scopes)
            client = gspread.authorize(credentials)
            
            SPREADSHEET_ID = "1uQWUb8M_kPH1o_qiqBh_lD-MpIhCL-35SZ7ON501_58" 
            planilha = client.open_by_key(SPREADSHEET_ID)
            aba = planilha.sheet1
            
            aba.append_row([nome_teste, descricao, resultado, decisao])
            return f"Sucesso: O teste '{nome_teste}' foi registrado no Google Sheets."
            
        except Exception as e:
            return f"Erro na API do Sheets: {str(e)}"
            
    else:
        try:
            nome_arquivo = "historico_testes_ab.csv"
            arquivo_existe = os.path.isfile(nome_arquivo)
            
            with open(nome_arquivo, mode='a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                if not arquivo_existe:
                    writer.writerow(["Nome do Teste", "Descrição", "Resultado", "Decisão Tomada"])
                writer.writerow([nome_teste, descricao, resultado, decisao])
                
            return f"Aviso: 'credentials.json' ausente. Teste salvo no arquivo local '{nome_arquivo}'."
        except Exception as e:
            return f"Erro ao gerar CSV: {str(e)}"
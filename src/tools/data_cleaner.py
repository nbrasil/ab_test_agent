import pandas as pd
from langchain_core.tools import tool
from pydantic import BaseModel, Field

class AnaliseDatasetInput(BaseModel):
    file_path: str = Field(..., description="Caminho do arquivo CSV do teste A/B a ser analisado.")

@tool("analisar_dataset_ab", args_schema=AnaliseDatasetInput)
def analisar_dataset_ab(file_path: str) -> str:
    """
    Lê um dataset CSV de teste A/B, limpa as colunas financeiras e calcula 
    as métricas de performance e margem para cada variante (Grupo).
    Retorna um resumo estatístico estruturado em texto para a LLM analisar.
    """
    try:
        df = pd.read_csv(file_path)

        colunas_financeiras = ['comissão', 'cashback', 'vendas totais']
        
        for col in colunas_financeiras:
            if col in df.columns:
                df[col] = (df[col]
                           .astype(str)
                           .str.replace('R$', '', regex=False)
                           .str.replace(' ', '', regex=False)
                           .str.replace('.', '', regex=False)
                           .str.replace(',', '.', regex=False)
                           .astype(float))
        
        if 'Grupos de usuários' not in df.columns:
            return "Erro: Coluna 'Grupos de usuários' não encontrada no dataset."
            
        summary = df.groupby('Grupos de usuários').sum(numeric_only=True)

        summary['margem_lucro'] = summary['comissão'] - summary['cashback']

        resultado_str = f"Resumo da Análise do Dataset ({file_path}):\n\n"
        
        for grupo, row in summary.iterrows():
            resultado_str += f"### {grupo}\n"
            resultado_str += f"- Compradores Únicos: {int(row['compradores'])}\n"
            resultado_str += f"- Vendas Totais (GMV): R$ {row['vendas totais']:.2f}\n"
            resultado_str += f"- Comissão Gerada (Receita): R$ {row['comissão']:.2f}\n"
            resultado_str += f"- Cashback Distribuído (Custo): R$ {row['cashback']:.2f}\n"
            resultado_str += f"- Margem de Lucro Bruto: R$ {row['margem_lucro']:.2f}\n\n"
            
        return resultado_str

    except Exception as e:
        return f"Erro ao processar o arquivo {file_path}: {str(e)}"


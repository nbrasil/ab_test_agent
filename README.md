
# 🚀 Agente de Growth AI-Native

O projeto consiste em uma aplicação baseada em Inteligência Artificial que automatiza a análise de resultados de testes A/B de cashback e registra as decisões estratégicas de forma estruturada.

## 🎥 Demonstração do Projeto

Adicionei na raiz do projeto um vídeo de demonstração do agente rodando localmente e adicionando as análises ao Google Sheets: DEMO.mp4. 

## 🎯 Objetivo do Projeto

A solução foi arquitetada para atender a duas capacidades centrais:
1. **Capacidade de construção:** Uma ferramenta construída com LangGraph e Streamlit, reutilizável e parametrizada, capaz de processar diferentes datasets sem alteração de código.
2. **Capacidade analítica:** Uso de LLM orquestrada para calcular a Margem de Lucro Bruto (Comissão gerada - Cashback distribuído) e volume de compradores, recomendando qual variante escalar para 100% do tráfego com justificativas baseadas em dados.

## 🏗️ Arquitetura e Tecnologias

- **Interface:** Streamlit (UI limpa e direta para upload do CSV e visualização do relatório executivo).
- **Orquestração de IA:** LangGraph e LangChain (Padrão de agente estruturado em StateGraph).
- **Processamento de Dados:** Pandas (limpeza de strings financeiras e agrupamento seguro para evitar alucinações matemáticas da LLM).
- **Modelo LLM:** OpenAI API (`gpt-5-nano` via `ChatOpenAI` configurado com `temperature=0` para precisão analítica).
- **Integração:** Google Sheets API (`gspread`) e fallback automático para CSV local.

## ⚙️ Como configurar o ambiente e testar

Siga o passo a passo abaixo para rodar a aplicação localmente:

### 1. Clonar o repositório
```bash
git clone <URL_DO_SEU_REPOSITORIO>
cd <NOME_DA_PASTA_DO_PROJETO>

```

### 2. Criar e ativar o ambiente virtual

Recomenda-se o uso de um ambiente virtual para isolar as dependências:

```bash
python -m venv .venv
source .venv/bin/activate  # No Windows (Command Prompt): .venv\Scripts\activate

```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt

```

### 4. Configurar Variáveis de Ambiente

Crie um arquivo chamado `.env` na raiz do projeto e adicione a sua chave de API da OpenAI:

```env
OPENAI_API_KEY=sk-sua-chave-aqui

```

### 5. Executar a Aplicação

Inicie a interface executando o comando abaixo. O navegador abrirá automaticamente em `http://localhost:8501`.

```bash
streamlit run main.py

```

*Faça o upload de qualquer um dos arquivos CSV (Parceiros A, B ou C), clique em "Analisar Teste A/B" e acompanhe a execução.*

---

## 📊 Planilha de Acompanhamento e Fallback

Para registrar o veredito na nuvem, a ferramenta foi construída com integração direta ao **Google Sheets**.
Acesse a planilha pública de histórico com os relatórios gerados aqui:
🔗 **[Link Público da Planilha de Testes](https://docs.google.com/spreadsheets/d/1uQWUb8M_kPH1o_qiqBh_lD-MpIhCL-35SZ7ON501_58/edit?usp=sharing)**

**⚠️ Nota para testadores:**
Por questões de boas práticas de segurança, o arquivo `credentials.json` da Google Cloud Service Account foi adicionado ao `.gitignore` e não consta neste repositório.
Para que vocês possam testar o código livremente em suas máquinas sem a necessidade de configurar o Google Cloud Console, implementei uma **arquitetura de fallback**. A ferramenta Python identifica automaticamente a ausência das credenciais do Sheets e gera o arquivo `historico_testes_ab.csv` localmente, permitindo até mesmo o download via interface do Streamlit. Caso queira testar a ferramenta completa:
- Crie uma conta de serviço;
- Ative as API's do Google Sheets e Google Drive;
- Em src/tools/report_writer.py altere SPREADSHEET_ID para o ID da sua planilha;
- Dê acesso ao e-mail gerado pela conta de serviço na planilha.

---
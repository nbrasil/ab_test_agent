import streamlit as st
import pandas as pd
import os
import uuid
from langchain_core.messages import HumanMessage
from src.agent.agent import get_agent

st.set_page_config(page_title="Analista de Growth AI", page_icon="🚀", layout="centered")

st.title("🚀 Agente de Growth AI-Native")
st.markdown("""
Esta ferramenta analisa automaticamente os datasets de testes A/B de cashback. 
Faça o upload do arquivo para gerar o relatório executivo e registrar a decisão na planilha.
""")

uploaded_file = st.file_uploader("Selecione o arquivo CSV do teste", type=["csv"])

if uploaded_file is not None:
    df_preview = pd.read_csv(uploaded_file)
    st.write("🔍 **Preview dos dados:**")
    st.dataframe(df_preview.head(3))
    
    if st.button("Analisar Teste A/B", type="primary"):
        with st.spinner("O Agente está processando os dados e tomando a decisão..."):
            
            temp_path = f"temp_{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
                
            app = get_agent()
            thread_id = str(uuid.uuid4())
            config = {"configurable": {"thread_id": thread_id}}

            instrucao = f"Analise este dataset de teste A/B localizado em '{temp_path}'. Me diga qual variante escalar e registre a decisão no histórico."
            
            try:
                result = app.invoke(
                    {"messages": [HumanMessage(content=instrucao)]},
                    config=config
                )

                resposta_final = result["messages"][-1].content
                
                st.success("✅ Análise Concluída com Sucesso!")

                st.markdown("---")
                st.markdown(resposta_final)
                
            except Exception as e:
                st.error(f"Ocorreu um erro durante a análise: {e}")
                
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                    
            st.markdown("---")
            st.subheader("📊 Registro do Teste")
            
            historico_path = "historico_testes_ab.csv"
            if os.path.exists("credentials.json"):
                            st.info("O veredito deste teste foi salvo diretamente na sua planilha do Google Sheets! ✅")

                            URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1uQWUb8M_kPH1o_qiqBh_lD-MpIhCL-35SZ7ON501_58/edit"

                            st.link_button("🔗 Abrir Planilha de Acompanhamento", URL_PLANILHA)
            
            elif os.path.exists(historico_path):
                st.warning("Credenciais do Sheets não encontradas. O teste foi salvo no CSV local.")
                df_historico = pd.read_csv(historico_path)
                st.dataframe(df_historico)
                
                with open(historico_path, "rb") as f:
                    st.download_button(
                        label="📥 Baixar CSV de Histórico Atualizado",
                        data=f,
                        file_name=historico_path,
                        mime="text/csv"
                    )
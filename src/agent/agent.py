from typing import Annotated, Literal
from typing_extensions import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import InMemorySaver

from src.tools.data_cleaner import analisar_dataset_ab
from src.tools.report_writer import registrar_resultado_teste

load_dotenv()

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

analista_prompt = """
Você é um Analista de Growth sênior, focado em dados e IA.
Sua missão é analisar resultados de testes A/B de cashback e tomar decisões de negócio.

SIGA ESTE FLUXO ESTRITAMENTE:
1. Ao receber o caminho de um arquivo CSV, use a ferramenta `analisar_dataset_ab` para extrair as métricas.
2. Analise os resultados. O fator principal de sucesso é a 'Margem de Lucro Bruto' (Comissão recebida - Cashback distribuído), aliada ao volume de 'Compradores Únicos'.
3. Responda à pergunta central: "Dado esse teste A/B, qual variante de cashback devemos escalar pra 100% do tráfego?".
4. Após tomar a decisão, use a ferramenta `registrar_resultado_teste` para salvar o veredito. 
   ATENÇÃO: Seja executivo, conciso e direto ao ponto. Evite repetir os mesmos números em campos diferentes do registro. Abrevie valores grandes (ex: 286k).
5. Retorne um Relatório Executivo formatado em Markdown com resumo, comparativo, recomendação e confirmação do registro.

REGRAS DE FORMATAÇÃO (ESTRITAMENTE OBRIGATÓRIAS):
- NÃO inclua saudações ("Olá", "Aqui está o relatório").
- NÃO faça perguntas ao usuário ("Posso ajudar em algo mais?", "Deseja exportar?").
- O processo não é um chat. Apenas entregue o relatório Markdown e encerre a resposta.
"""

tools = [analisar_dataset_ab, registrar_resultado_teste]

def call_model(state: AgentState):
    """Nó principal: invoca o modelo de linguagem com as ferramentas."""
    messages = state['messages']

    if not isinstance(messages[0], SystemMessage):
         messages = [SystemMessage(content=analista_prompt)] + messages
         
    llm = ChatOpenAI(model="gpt-5-nano", temperature=0)
    llm_with_tools = llm.bind_tools(tools)
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def should_continue(state: AgentState) -> Literal["tools", END]:
    """Roteador: decide se o agente terminou ou se precisa chamar uma tool."""
    last_message = state['messages'][-1]

    if last_message.tool_calls:
        return "tools"
    return END

def get_agent():
    """
    Cria e retorna o agente analista de Growth compilado com o LangGraph.
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("agent", call_model)

    tool_node = ToolNode(tools)
    workflow.add_node("tools", tool_node)

    workflow.add_edge(START, "agent")
    
    workflow.add_conditional_edges("agent", should_continue)
    
    workflow.add_edge("tools", "agent")

    memory = InMemorySaver()
    app = workflow.compile(checkpointer=memory)

    return app
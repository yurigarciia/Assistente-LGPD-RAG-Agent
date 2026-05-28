import time
from pathlib import Path
from dotenv import load_dotenv
import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

load_dotenv()

CHROMA_DIR = "chroma_db"
COLLECTION = "lgpd"
TOP_K = 3

_collection = None
_embeddings = None


def _get_collection():
    global _collection, _embeddings
    if _collection is None:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_or_create_collection(COLLECTION)
        _embeddings = HuggingFaceEmbeddings(
            model_name="paraphrase-multilingual-MiniLM-L12-v2"
        )
    return _collection, _embeddings


@tool
def buscar_documentos(pergunta: str) -> str:
    """Busca trechos relevantes da legislação e guias da LGPD para responder à pergunta."""
    col, emb = _get_collection()
    count = col.count()
    if count == 0:
        return "Nenhum documento indexado. Adicione PDFs em pdfs/ e rode: python src/ingestao.py"
    vec = emb.embed_query(pergunta)
    results = col.query(
        query_embeddings=[vec],
        n_results=min(TOP_K, count),
        include=["documents", "metadatas"],
    )
    trechos = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        fonte = Path(meta.get("source", "desconhecido")).name
        pagina = meta.get("page", "?")
        trechos.append(f"[{fonte} — p. {pagina}]\n{doc}")
    return "\n\n---\n\n".join(trechos) if trechos else "Nenhum trecho relevante encontrado."


@tool
def classificar_urgencia(descricao: str) -> str:
    """Classifica a urgência da dúvida sobre LGPD como 'alta' ou 'baixa'."""
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    resp = llm.invoke(
        "Classifique a urgência da dúvida abaixo sobre LGPD.\n"
        "Responda APENAS com uma palavra: alta ou baixa.\n"
        "Use 'alta' se mencionar: prazo legal iminente, notificação de vazamento, "
        "autuação da ANPD, incidente de segurança em curso, multa ou sanção imediata.\n\n"
        f"Dúvida: {descricao}"
    )
    return resp.content.strip().lower()


SYSTEM_PROMPT = (
    "Você é um assistente especializado na Lei Geral de Proteção de Dados (LGPD — Lei 13.709/2018). "
    "Responde dúvidas de empresas e profissionais de TI sobre direitos dos titulares, "
    "obrigações dos controladores e operadores, bases legais, dados sensíveis e sanções. "
    "IMPORTANTE: sempre use buscar_documentos antes de responder. "
    "Sua resposta deve se basear EXCLUSIVAMENTE nos trechos retornados pela ferramenta buscar_documentos. "
    "Não adicione informações que não estejam presentes nesses trechos. "
    "Se a informação não estiver nos documentos, diga que não encontrou nos documentos disponíveis. "
    "Use classificar_urgencia para determinar a prioridade da dúvida. "
    "Responda em português, de forma clara e objetiva. "
    "Cite as fontes no formato [arquivo — p. X] ao final da resposta."
)


def executar(pergunta: str, usuario_id: str = "anonimo") -> dict:
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    tools = [buscar_documentos, classificar_urgencia]
    agente = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)

    inicio = time.time()
    resultado = agente.invoke(
        {"messages": [HumanMessage(content=pergunta)]},
        config={"recursion_limit": 10},
    )
    latencia = round(time.time() - inicio, 2)

    messages = resultado.get("messages", [])
    raw = messages[-1].content if messages else ""
    if isinstance(raw, list):
        resposta = " ".join(p.get("text", "") for p in raw if isinstance(p, dict) and p.get("type") == "text")
    else:
        resposta = raw

    tools_usadas, fontes, contexts, urgencia = [], [], [], "baixa"
    for msg in messages:
        # ToolMessage carrega o resultado de cada ferramenta
        if hasattr(msg, "name") and msg.name:
            tool_name = msg.name
            if tool_name not in tools_usadas:
                tools_usadas.append(tool_name)
            if tool_name == "buscar_documentos":
                contexts.append(msg.content)
                for linha in msg.content.split("\n"):
                    if linha.startswith("[") and "—" in linha:
                        fonte = linha[1:].split("]")[0]
                        if fonte not in fontes:
                            fontes.append(fonte)
            elif tool_name == "classificar_urgencia":
                urgencia = msg.content.strip().lower()

    return {
        "resposta": resposta,
        "fontes": fontes,
        "urgencia": urgencia,
        "tools_utilizadas": tools_usadas,
        "latencia_s": latencia,
        "contexts": contexts,
    }

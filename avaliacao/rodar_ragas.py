import json
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from datasets import Dataset

GOLDEN_SET = Path(__file__).parent / "golden_set.json"
API_URL = os.getenv("API_URL", "http://localhost:8000")


def calcular_metricas(perguntas: list[dict]) -> dict:
    print(f"Avaliando {len(perguntas)} pergunta(s) via API {API_URL}...")
    rows = []
    for item in perguntas:
        print(f"  → {item['pergunta'][:60]}...")
        resp = requests.post(
            f"{API_URL}/perguntar",
            json={"pergunta": item["pergunta"], "usuario_id": "ragas"},
            timeout=120,
        )
        resp.raise_for_status()
        resultado = resp.json()
        rows.append({
            "question": item["pergunta"],
            "answer": resultado["resposta"],
            "contexts": resultado["contexts"] or ["sem contexto"],
            "ground_truth": item.get("resposta_esperada", ""),
        })

    llm = LangchainLLMWrapper(ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0))
    emb = LangchainEmbeddingsWrapper(
        HuggingFaceEmbeddings(model_name="paraphrase-multilingual-MiniLM-L12-v2")
    )

    dataset = Dataset.from_list(rows)
    scores = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision],
        llm=llm,
        embeddings=emb,
    )
    return scores


def rodar():
    with open(GOLDEN_SET, encoding="utf-8") as f:
        perguntas = json.load(f)

    scores = calcular_metricas(perguntas)
    print("\n=== Resultado RAGAS ===")
    df = scores.to_pandas()
    print(f"faithfulness:      {df['faithfulness'].mean():.4f}  (meta: >0.70)")
    print(f"answer_relevancy:  {df['answer_relevancy'].mean():.4f}  (meta: >0.70)")
    print(f"context_precision: {df['context_precision'].mean():.4f}  (meta: >0.60)")


if __name__ == "__main__":
    rodar()

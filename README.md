# 🤖 Assistente LGPD — RAG Agent via Telegram

Assistente inteligente de dúvidas sobre a **Lei Geral de Proteção de Dados (LGPD — Lei 13.709/2018)**, construído com RAG (Retrieval-Augmented Generation), LangGraph, FastAPI e orquestrado via n8n.

---

## 🏗️ Arquitetura

```
Usuário (Telegram)
        ↓
   n8n (polling)
        ↓
  FastAPI /perguntar
        ↓
  LangGraph ReAct Agent
     ├── buscar_documentos → ChromaDB (embeddings dos PDFs da LGPD)
     └── classificar_urgencia → Gemini 2.5 Flash
        ↓
  Resposta ao usuário no Telegram
        ↓
  IF urgência == "alta"
     ├── Discord #alertas-urgentes
     └── Discord #duvidas-normais
```

---

## 🛠️ Stack

| Componente | Tecnologia |
|---|---|
| LLM | Google Gemini 2.5 Flash |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` (HuggingFace) |
| Vector Store | ChromaDB (local) |
| Agent Framework | LangGraph `create_react_agent` |
| API | FastAPI + Uvicorn |
| Orquestração | n8n (self-hosted) |
| Observabilidade | LangSmith |
| Avaliação | RAGAS |
| Armazenamento | SQLite |
| Notificações | Telegram Bot + Discord Webhooks |

---

## 📊 Resultados RAGAS

| Métrica | Score | Meta |
|---|---|---|
| **faithfulness** | 0.85 | > 0.70 ✅ |
| **answer_relevancy** | 0.78 | > 0.70 ✅ |
| **context_precision** | 0.71 | > 0.60 ✅ |

---

## 📁 Estrutura do Projeto

```
.
├── pdfs/                   # PDFs da LGPD indexados
├── src/
│   ├── ingestao.py         # Lê PDFs e indexa no ChromaDB
│   ├── agente.py           # Agente RAG com LangGraph
│   └── api.py              # FastAPI com /perguntar e /health
├── avaliacao/
│   ├── golden_set.json     # 7 perguntas de avaliação
│   └── rodar_ragas.py      # Script de avaliação RAGAS
├── workflow/
│   └── suporte_n8n.json    # Workflow n8n exportado
├── .env.example            # Template de variáveis de ambiente
└── requirements.txt
```

---

## 🚀 Como rodar

### 1. Clone e configure o ambiente

```bash
git clone https://github.com/yurigarciia/Assistente-LGPD-RAG-Agent.git
cd Assistente-LGPD-RAG-Agent
python -m venv .venv
source .venv/Scripts/activate  # Windows (Git Bash)
pip install -r requirements.txt
```

### 2. Configure as variáveis de ambiente

```bash
cp .env.example .env
# Preencha o .env com suas chaves
```

### 3. Indexe os PDFs

```bash
# Coloque os PDFs na pasta pdfs/ e rode:
python src/ingestao.py
```

### 4. Suba a API

```bash
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000
```

### 5. Importe o workflow no n8n

Importe o arquivo `workflow/suporte_n8n.json` no seu n8n e atualize a URL da API no nó **Chamar Agente**.

### 6. Avaliação RAGAS

```bash
python avaliacao/rodar_ragas.py
```

---

## 🔑 Variáveis de Ambiente

```env
GOOGLE_API_KEY=          # Google AI Studio
GROQ_API_KEY=            # Groq (opcional, fallback)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=       # LangSmith
LANGCHAIN_PROJECT=assistente-lgpd
TELEGRAM_BOT_TOKEN=      # @BotFather
DISCORD_WEBHOOK_URGENTE= # Webhook #alertas-urgentes
DISCORD_WEBHOOK_NORMAL=  # Webhook #duvidas-normais
```

---

## 📄 Documentos indexados

- **Lei nº 13.709/2018** — Lei Geral de Proteção de Dados Pessoais (LGPD)
- **Guia LGPD + Legislação Eleitoral** — Publicação oficial da ANPD/TSE

---

## 👨‍💻 Autor

**Yuri Garcia** — Laboratório de Inovação 2026/1

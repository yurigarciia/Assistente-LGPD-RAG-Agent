# Plano de Implementação — Assistente LGPD via Telegram

**Tema:** Assistente de dúvidas sobre a LGPD (Lei Geral de Proteção de Dados)
**Aluno:** Garcia
**Atividade:** 40% da nota G2

---

## Infraestrutura

| Componente | Detalhe |
|---|---|
| n8n | Self-hosted na rede Tailscale |
| IP desta máquina (onde a API roda) | `100.97.139.78` |
| IP do servidor n8n | `100.125.38.37` |
| URL da API no n8n | `http://100.97.139.78:8000/perguntar` |
| Porta da API | `8000` |

---

## Estrutura de arquivos

```
trabalho-garcia/
├── pdfs/                  ← PDFs da LGPD (já adicionados)
│   ├── lgpd_lei_13709.pdf
│   └── guia_lgpd_anpd.pdf
├── chroma_db/                   ← gerado automaticamente pela ingestão
├── src/
│   ├── __init__.py
│   ├── ingestao.py              ← lê PDFs e indexa no ChromaDB
│   ├── agente.py                ← agente LangChain (RAG + urgência)
│   └── api.py                   ← FastAPI com /perguntar e /health
├── avaliacao/
│   ├── __init__.py
│   ├── golden_set.json          ← 5+ perguntas sobre LGPD
│   └── rodar_ragas.py           ← avaliação de qualidade
├── .env                         ← chaves reais (NÃO commitar)
├── .env.example                 ← template sem chaves
├── .gitignore
├── requirements.txt
└── PLANO.md                     ← este arquivo
```

---

## Contas e tokens necessários

| Serviço | Status | Onde criar |
|---|---|---|
| Groq API Key | ✅ ok | console.groq.com |
| LangSmith API Key | ✅ ok | smith.langchain.com |
| Telegram Bot Token | ✅ ok | @BotFather no Telegram |
| Discord Webhook #alertas-urgentes | ✅ ok | Discord → canal → Integrações |
| Discord Webhook #duvidas-normais | ✅ ok | Discord → canal → Integrações |

---

## Etapas

### FASE 1 — Contas e tokens

- [x] Criar conta Groq → gerar API Key (`gsk_...`)
- [x] Criar conta LangSmith → criar projeto `assistente-lgpd` → gerar API Key (`ls__...`)
- [x] Criar bot no Telegram via @BotFather → guardar token
- [x] Criar servidor Discord com dois canais: `alertas-urgentes` e `duvidas-normais`
- [x] Gerar webhook de cada canal e guardar as duas URLs

---

### FASE 2 — Código e ambiente

- [x] Criar estrutura de pastas e arquivos vazios (`__init__.py`)
- [x] Criar `requirements.txt`
- [x] Criar `.env` preenchido com as chaves reais
- [x] Criar `.env.example` e `.gitignore`
- [x] Criar `src/ingestao.py`
- [x] Criar `src/agente.py` (prompt adaptado para LGPD)
- [x] Criar `src/api.py`
- [x] Criar `avaliacao/golden_set.json` com 7 perguntas sobre LGPD
- [x] Criar `avaliacao/rodar_ragas.py`

---

### FASE 3 — Rodar localmente

- [x] Criar ambiente virtual: `python -m venv .venv`
- [x] Instalar dependências: `pip install -r requirements.txt` ← em andamento
- [x] Indexar os PDFs: `python src/ingestao.py`
- [x] Subir a API: `uvicorn src.api:app --reload --host 0.0.0.0 --port 8000`
- [x] Testar health: `Invoke-RestMethod http://localhost:8000/health`
- [x] Testar /perguntar com uma pergunta sobre LGPD

---

### FASE 4 — Workflow n8n

> O n8n (100.125.38.37) acessa a API pelo IP Tailscale desta máquina: `http://100.97.139.78:8000/perguntar`

Criar workflow com 6 nós nesta ordem:

```
[1] Telegram Trigger
        ↓
[2] HTTP Request → POST http://100.125.38.37:8000/perguntar
        ↓
[3] Telegram → envia resposta ao usuário
        ↓
[4] IF → urgencia == "alta"
       ↓ TRUE                    ↓ FALSE
[5] HTTP Request             [6] HTTP Request
    Discord #alertas-urgentes    Discord #duvidas-normais
```

- [x] Acessar o n8n self-hosted
- [x] Criar novo workflow
- [x] Adicionar e configurar os 6 nós
- [x] Ativar o workflow (toggle Inactive → Active)
- [x] Testar enviando mensagem no Telegram

---

### FASE 5 — Avaliação e observabilidade

- [x] Verificar traces no LangSmith após testes
- [x] Rodar avaliação RAGAS: `python avaliacao/rodar_ragas.py`
- [x] Confirmar scores: faithfulness > 0.7 | answer_relevancy > 0.7 | context_precision > 0.6

---

### FASE 6 — GitHub e entrega

- [x] Criar repositório público no GitHub
- [x] Commitar tudo (verificar que `.env` está no `.gitignore`)
- [x] Push para o repositório

---

### FASE 7 — Evidências para entrega

| # | Entrega | Status |
|---|---|---|
| 1 | Print do workflow n8n (status Active) | ✅ |
| 2 | Print do Telegram com 3+ perguntas (1 urgente) | ✅ |
| 3 | Print Discord #alertas-urgentes | ✅ |
| 4 | Print Discord #duvidas-normais | ✅ |
| 5 | Print LangSmith com 3+ traces | ✅ |
| 6 | Arquivo golden_set.json com 5+ perguntas | ⬜ |
| 7 | Print do terminal com scores RAGAS | ✅ |
| 8 | Link do repositório GitHub | ✅ |
| 9 | Gravação de tela do fluxo completo | ⬜ |

---

## Critérios de avaliação

| Critério | Peso |
|---|---|
| Fluxo n8n ponta a ponta (Telegram → agente → resposta) | 30% |
| RAG respondendo com fontes citadas | 25% |
| Urgência classificada + Discord notificado | 15% |
| LangSmith com traces visíveis | 15% |
| RAGAS com scores acima das metas | 15% |

---

## Observações importantes

- A API deve rodar com `--host 0.0.0.0` para ser acessível pelo n8n via Tailscale
- O `.env` **jamais** deve ser commitado no GitHub
- A primeira instalação do modelo de embeddings baixa ~420 MB — não interromper
- O ChromaDB é local — a pasta `chroma_db/` é gerada na raiz do projeto
- Testar cada webhook do Discord antes de configurar no n8n

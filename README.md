# Desafio Stalse

Este projeto é um MVP de uma plataforma de **BI e Gestão de Tickets**.
A solução integra um pipeline de dados para processamento de métricas de suporte e uma API assíncrona para gerenciamento de tickets com automação de workflows via webhooks.

---
## Como Rodar

### 1. Requisitos
- Python 3.10+
- Dataset do Kaggle:
  https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset

---

### 2. Instalação e Setup

```bash
# Clone o repositório
git clone https://github.com/lucasribeirorsousa/desafio-stalse
cd desafio-stalse

# Instale as dependências
pip install -r requirements.txt
```

---

### 3. Executando o Pipeline de Dados (ETL)

O script de ETL lê o arquivo CSV bruto, realiza a limpeza, gera agregações de métricas
e salva o resultado em formato **Parquet**, garantindo leituras de alta performance pela API.

```bash
# Execute a partir da raiz do projeto
# Certifique-se de que o CSV está em data/raw/
python data/etl.py
```

Local de saída:
```
data/processed/metrics.parquet
```

---

### 4. Executando a API (FastAPI)

A API deve ser iniciada a partir do diretório `backend`.

```bash
cd backend
uvicorn main:app --reload
```

Docs Interativos:
http://127.0.0.1:8000/docs

---

## Decisões de Arquitetura

- Camada DAO (Data Access Object):
  Isola completamente a lógica de persistência (SQLAlchemy) das rotas da API,
  facilitando manutenção, testes e evolução do sistema.

- Métricas de BI:
  - tickets_per_day: Série temporal com suporte a filtros de data (from / to) e agregação (day, month, year).
  - top_categories: Ranking global acumulado, pré-processado no ETL para máxima performance.

- Cache de Métricas:
  O MetricsService utiliza cache em memória com TTL (Time-To-Live) para reduzir
  operações de I/O no arquivo Parquet em cenários de múltiplas requisições simultâneas.

- Webhook Assíncrono:
  Integração com n8n disparada em segundo plano para não impactar o tempo de resposta
  do usuário final.

---

## Integração Webhook (n8n)
O sistema monitora alterações nos tickets e dispara eventos para o n8n em situações críticas:

1. Alta Prioridade:
   Quando um ticket é criado ou atualizado com prioridade High.

2. Fechamento:
   Quando o status de um ticket é alterado para Closed.

Exemplo de payload enviado ao n8n:

```json
{
  "ticket_id": 45,
  "customer_name": "Lucas Souza",
  "subject": "Erro de Login",
  "status": "closed",
  "priority": "high",
  "event_type": "status_transition"
}
```

---
## Testes Automatizados (Pytest)

Para garantir a confiabilidade das regras de negócio e a estabilidade da API, foi implementada uma suite de testes robusta utilizando `pytest` e `httpx`. Os testes utilizam um banco de dados SQLite em memória (`:memory:`), garantindo que a execução seja rápida e não afete os dados locais.

### Como Executar os Testes
Certifique-se de estar com o ambiente virtual ativo e dentro da pasta `backend`:

```bash
cd backend
python3 -m pytest -v
```
----
## Automação com n8n

A solução utiliza o **n8n** para automação de fluxos de trabalho. O backend monitora transições de estado críticas e notifica o n8n de forma assíncrona, garantindo que o usuário não sofra latência na interface.

### Gatilhos de Automação (Triggers)
O Webhook é disparado automaticamente nas seguintes condições:
- **Prioridade Crítica**: Sempre que um ticket é atualizado para a prioridade `high`.
- **Encerramento de Ticket**: Quando um ticket é movido para o status `closed`.

### Como Importar o Workflow
1. Instale o n8n (via Docker ou Desktop).
2. Crie um novo workflow.
3. Vá em **Import from File** e selecione o arquivo `n8n/workflow.json` deste repositório.
4. Altere a URL do Webhook no seu arquivo `.env` do backend para apontar para a URL gerada pelo seu n8n.

### Estrutura do Payload enviado:
```json
{
  "ticket_id": 18,
  "customer_name": "Sérgio Melo",
  "subject": "Produto com defeito",
  "status": "closed",
  "priority": "low",
  "event_type": "status_transition"
}
```
---
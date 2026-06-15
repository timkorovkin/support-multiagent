# Мультиагентная система техподдержки

Курсовой проект по дисциплине «Методы и технологии программирования».  
Вариант 47 — мультиагентная система для автоматизации обработки тикетов техподдержки.

## Архитектура

```
Пользователь → Go Gateway (:8080) → Python Orchestrator (:8000)
                                              ↓
                              [Classifier → Analyzer → ResponseGenerator → Router]
```

**Go Gateway** — принимает HTTP-запросы, валидирует, проксирует в оркестратор.  
**Python Orchestrator** — управляет очередью тикетов и конвейером агентов.

### Агенты

| Агент | Файл | Что делает |
|---|---|---|
| Классификатор | `classifier.py` | Определяет категорию и приоритет тикета |
| Анализатор | `analyzer.py` | Извлекает сущности, ищет в базе знаний |
| Генератор ответов | `response_generator.py` | Формирует ответ пользователю |
| Маршрутизатор | `router.py` | Назначает ответственную команду |

## Быстрый старт

### Вариант 1 — локально (Python)

```bash
cd orchestrator
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

API доступно на `http://localhost:8000/docs`

### Вариант 2 — Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

- Gateway: `http://localhost:8080`
- Orchestrator API: `http://localhost:8000/docs`

## Использование API

### Создать тикет

```bash
curl -X POST http://localhost:8080/api/v1/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Не работает принтер",
    "description": "Принтер подключён по USB, но компьютер его не видит",
    "user_email": "user@company.com"
  }'
```

### Получить статус тикета

```bash
curl http://localhost:8080/api/v1/tickets/{id}
```

### Список всех тикетов

```bash
curl http://localhost:8080/api/v1/tickets
```

## Тесты

```bash
pip install -r orchestrator/requirements.txt
pytest
```

## Включение реального LLM (OpenAI)

1. Получите API-ключ на [platform.openai.com](https://platform.openai.com)
2. В `.env` задайте:
   ```
   USE_LLM=true
   OPENAI_API_KEY=sk-...
   ```
3. В `response_generator.py` раскомментируйте блоки с LangChain

## Технологический стек

- **Python 3.12** — FastAPI, Pydantic V2, LangChain, asyncio
- **Go 1.22** — Gin, горутины, rate limiting
- **Docker / Docker Compose** — контейнеризация
- **pytest** — модульные и интеграционные тесты

## Структура проекта

```
support-multiagent/
├── orchestrator/          # Python-сервис
│   ├── agents/            # Агенты конвейера
│   ├── api/               # FastAPI маршруты
│   ├── models/            # Pydantic-модели и хранилище
│   ├── main.py
│   └── requirements.txt
├── go-gateway/            # Go-шлюз
│   ├── cmd/gateway/       # Точка входа
│   └── internal/          # Хэндлеры, middleware, модели
├── tests/                 # Тесты pytest
├── docker-compose.yml
└── .env.example
```

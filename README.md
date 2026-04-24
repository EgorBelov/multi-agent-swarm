# Multi-Agent Swarm: Researcher + Writer + Editor

Мини-проект на LangGraph + LangChain.

## Агенты

1. Researcher — ищет информацию через DuckDuckGo.
2. Writer — пишет структурированную статью через ChatOpenAI или mock-режим без ключа.
3. Editor — проверяет статью по длине, фактам из research_notes и стилю.

## Граф

START → researcher → writer → editor → END  
Если Editor возвращает rework, граф возвращается к Writer. Максимум 3 ревизии.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Переменные окружения

```bash
cp .env.example .env
```

В `.env` вставь:

```bash
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

## Запуск

```bash
python main.py "Искусственный интеллект"
```

## Вывод статьи в Word

После завершения графа статья автоматически сохраняется в папку `outputs/` в формате `.docx`.

Пример:

```bash
python main.py "Искусственный интеллект"
```

В консоли появится строка вида:

```text
📄 Word-файл сохранён: outputs/Искусственный_интеллект.docx
```

Экспорт сделан без дополнительной библиотеки `python-docx`: используется минимальный Office Open XML через стандартную библиотеку Python. Поэтому список зависимостей в `requirements.txt` не меняется.

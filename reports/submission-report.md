# Отчёт: FastAPI микросервисы (ToDo + сокращение URL)

Итоговое домашнее задание курса «Разработка информационных систем» (Нетология, группа БИЭММЛ-26-ОПР-1).

## Ссылки

- GitHub (код репозитория, публичный): https://github.com/NetologyTestH/fastapi-microservices
- Docker Hub — ToDo-сервис: https://hub.docker.com/r/sekretexpert/todo-service
- Docker Hub — сервис сокращения URL: https://hub.docker.com/r/sekretexpert/shorturl-service

## Состав проекта

```
.
├── README.md
├── todo_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
└── shorturl_app/
    ├── main.py
    ├── requirements.txt
    └── Dockerfile
```

## ТоDo-сервис (`todo_app`)

Эндпоинты:
- `POST /items` — создать задачу (`title`, `description?`, `completed`)
- `GET /items` — список задач
- `GET /items/{item_id}` — задача по ID
- `PUT /items/{item_id}` — обновить задачу
- `DELETE /items/{item_id}` — удалить задачу

- SQLite-база `todos.db` в `/app/data`, таблица создаётся автоматически при первом запуске.
- База переживает перезапуск контейнера благодаря именованному тому `todo_data`.

## Сервис сокращения URL (`shorturl_app`)

Эндпоинты:
- `POST /shorten` — принять `{"url":"..."}`, вернуть короткую ссылку
- `GET /{short_id}` — 301-редирект на оригинальный URL
- `GET /stats/{short_id}` — JSON с информацией о ссылке (включая число переходов)

- SQLite-база `shorturls.db` в `/app/data`, таблица создаётся автоматически при первом запуске.
- База переживает перезапуск контейнера благодаря именованному тому `shorturl_data`.

## Сборка и публикация образов

```bash
docker build -t sekretexpert/todo-service:latest todo_app/
docker build -t sekretexpert/shorturl-service:latest shorturl_app/

docker push sekretexpert/todo-service:latest
docker push sekretexpert/shorturl-service:latest
```

## Запуск контейнеров

```bash
docker volume create todo_data
docker volume create shorturl_data

docker run -d -p 8000:80 -v todo_data:/app/data sekretexpert/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data sekretexpert/shorturl-service:latest
```

## Статус проверки

- [x] Код в GitHub-репозитории (`main`, публичный)
- [x] Оба сервиса собраны в Docker-образы
- [x] Контейнеры запущены, данные сохраняются после перезапуска (проверено)
- [x] CRUD, редирект 301, статистика — проверены локально через `docker run`
- [x] Образы опубликованы на Docker Hub и доступны для `docker pull`
  - `sekretexpert/todo-service:latest` (digest `sha256:7640966bfacf…`)
  - `sekretexpert/shorturl-service:latest` (digest `sha256:13faf7fbdd23…`)

# FastAPI микросервисы: ToDo-сервис и сервис сокращения URL

Итоговое домашнее задание курса «Разработка информационных систем» (Нетология, группа БИЭММЛ-26-ОПР-1).

Проект содержит два независимых микросервиса на **FastAPI** с хранением данных в **SQLite**:

- `todo_app` — ToDo-сервис: управление задачами (CRUD).
- `shorturl_app` — сервис сокращения URL.

Оба сервиса упакованы в **Docker**-образы, данные хранятся в **именованных томах** и переживают перезапуск контейнеров.

---

## Структура репозитория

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

---

## ToDo-сервис (`todo_app`)

### Эндпоинты

| Метод | URL                | Описание                                        |
|-------|--------------------|-------------------------------------------------|
| POST  | `/items`           | Создать задачу (`title`, `description?`, `completed`) |
| GET   | `/items`           | Получить список всех задач                      |
| GET   | `/items/{item_id}` | Получить задачу по ID                           |
| PUT   | `/items/{item_id}` | Обновить задачу по ID                           |
| DELETE| `/items/{item_id}` | Удалить задачу по ID                            |

- Таблица создаётся автоматически при первом запуске.
- База данных: `todos.db` в каталоге `/app/data`.

---

## Сервис сокращения URL (`shorturl_app`)

### Эндпоинты

| Метод | URL                | Описание                                          |
|-------|--------------------|---------------------------------------------------|
| POST  | `/shorten`         | Принять `{"url":"..."}`, вернуть короткую ссылку  |
| GET   | `/{short_id}`      | Перенаправить на полный URL (301), если существует|
| GET   | `/stats/{short_id}`| Вернуть JSON с информацией о ссылке               |

- Таблица создаётся автоматически при первом запуске.
- База данных: `shorturls.db` в каталоге `/app/data`.

---

## Сборка и публикация образов

```bash
docker build -t sekretexpert/todo-service:latest todo_app/
docker build -t sekretexpert/shorturl-service:latest shorturl_app/

docker push sekretexpert/todo-service:latest
docker push sekretexpert/shorturl-service:latest
```

Опубликованные образы:

- ToDo-сервис: https://hub.docker.com/r/sekretexpert/todo-service
- Сервис сокращения URL: https://hub.docker.com/r/sekretexpert/shorturl-service

Запуск опубликованных образов:

```bash
docker run -d -p 8000:80 -v todo_data:/app/data sekretexpert/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data sekretexpert/shorturl-service:latest
```

---

## Запуск локально (без Docker)

### 1. ToDo-сервис

```bash
cd todo_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. Сервис сокращения URL

```bash
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Интерактивная документация (Swagger): `http://localhost:8000/docs` и `http://localhost:8001/docs`.

---

## Тестирование и перезапуск

Тома `todo_data` и `shorturl_data` хранят базы данных вне контейнера, поэтому данные
сохраняются после `docker restart <id>` или полного пересоздания контейнера.

---

## Примеры запросов

### ToDo-сервис

```bash
# Создать задачу
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title":"Купить молоко","description":"2 литра"}'

# Список задач
curl http://localhost:8000/items

# Получить задачу по ID
curl http://localhost:8000/items/1

# Обновить задачу
curl -X PUT http://localhost:8000/items/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Купить молоко","description":"3 литра","completed":true}'

# Удалить задачу
curl -X DELETE http://localhost:8000/items/1
```

### Сервис сокращения URL

```bash
# Создать короткую ссылку
curl -X POST http://localhost:8001/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://netology.ru"}'

# Редирект (в браузере или с --location у curl)
curl -L http://localhost:8001/abc123

# Статистика по ссылке
curl http://localhost:8001/stats/abc123
```
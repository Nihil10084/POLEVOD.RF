# Контейнеризация и доставка приложения («Полевод.РФ» — ПЗ № 9)

В данной директории размещены конфигурации Docker для сборки, тестирования и доставки HTTP-сервиса `projects/src/app.py`.

## Состав директории `docker/`
* `Dockerfile` — рабочий образ приложения на базе `python:3.12-slim`. Запускается от непривилегированного пользователя `appuser` (UID `10001`), открывает порт `8000` и содержит `HEALTHCHECK` для проверки эндпоинта `/health`.
* `Dockerfile.test` — изолированный образ для прогона набора автотестов `pytest` из `tests/automated/`.
* В корне репозитория находится `.dockerignore`, исключающий из контекста сборки документацию, историю Git и временные кэши.

## Локальная сборка и запуск

### 1. Запуск автотестов в контейнере
```bash
docker build -f docker/Dockerfile.test -t polevod-tests:1.0 .
docker run --rm polevod-tests:1.0
```

### 2. Сборка и запуск рабочего контейнера
```bash
docker build -f docker/Dockerfile -t polevod-app:1.0 .
docker run -d --name polevod-app -p 127.0.0.1:8000:8000 polevod-app:1.0
```
Проверка работоспособности сервиса:
```bash
curl -i http://127.0.0
```
Остановка и удаление контейнера:
```bash
docker stop polevod-app && docker rm polevod-app
```

## Непрерывная доставка в GitHub Container Registry (CD)
Конвейер `.github/workflows/docker-delivery.yml` выполняет два этапа:
1. **`verify-image`** (при `pull_request` и `push` в `develop` / `main`) — собирает `docker/Dockerfile.test`, прогоняет все 17 автотестов, собирает рабочий образ `docker/Dockerfile` и проверяет ответ `200 OK` от `/health` внутри запущенного контейнера.
2. **`publish`** (только при `push` в `develop` / `main`) — публикует проверенный образ в реестр `ghcr.io/nihil10084/polevod.rf` с тегом `sha-<коммит>`.

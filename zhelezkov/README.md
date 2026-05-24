# Recipe API with Docker

Простой HTTP-сервис для хранения и поиска рецептов.  
Реализованы эндпоинты:
- `POST /recipes` – добавить рецепт
- `GET /recipes` – список рецептов (фильтр `?has=ингредиент1,ингредиент2`)
- `GET /recipes/random` – случайный рецепт (фильтр `?include=ингредиент`)

## Запуск

```bash
docker-compose up --build
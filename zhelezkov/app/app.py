import os
import json
import random
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import func

app = Flask(__name__)

# Подключение к PostgreSQL через переменные окружения
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'postgresql://user:password@db/recipes'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Recipe(db.Model):
    __tablename__ = 'recipes'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    ingredients = db.Column(JSONB, nullable=False)  # хранится как JSON-массив
    steps = db.Column(db.Text, nullable=False)


# Создание таблиц при старте (если не существуют)
with app.app_context():
    db.create_all()


# -------------------------------------------------------------------
# 1. POST /recipes – создание нового рецепта
# -------------------------------------------------------------------
@app.route('/recipes', methods=['POST'])
def create_recipe():
    data = request.get_json()
    if not data or 'title' not in data or 'ingredients' not in data or 'steps' not in data:
        return jsonify({'error': 'Missing required fields: title, ingredients, steps'}), 400

    title = data['title']
    ingredients = data['ingredients']   # ожидается список строк
    steps = data['steps']

    if not isinstance(ingredients, list):
        return jsonify({'error': 'ingredients must be a list'}), 400

    recipe = Recipe(title=title, ingredients=ingredients, steps=steps)
    db.session.add(recipe)
    db.session.commit()

    return jsonify({
        'id': recipe.id,
        'title': recipe.title,
        'ingredients': recipe.ingredients,
        'steps': recipe.steps
    }), 201


# -------------------------------------------------------------------
# 2. GET /recipes – получение списка рецептов (с фильтром по ингредиентам)
#    Параметр: has=ing1,ing2,... (AND – все ингредиенты должны присутствовать)
# -------------------------------------------------------------------
@app.route('/recipes', methods=['GET'])
def list_recipes():
    has_param = request.args.get('has')
    query = Recipe.query

    if has_param:
        # Преобразуем "egg,milk" -> ['egg', 'milk']
        required_ingredients = [i.strip() for i in has_param.split(',') if i.strip()]
        if required_ingredients:
            # PostgreSQL оператор @> проверяет, содержит ли массив все указанные элементы
            query = query.filter(Recipe.ingredients.op('@>')(json.dumps(required_ingredients)))

    recipes = query.all()
    return jsonify([
        {
            'id': r.id,
            'title': r.title,
            'ingredients': r.ingredients,
            'steps': r.steps
        } for r in recipes
    ])


# -------------------------------------------------------------------
# 3. GET /recipes/random – случайный рецепт
#    Параметр: include=ingredient (опционально)
#    Если указан, выбирается случайный рецепт, содержащий этот ингредиент
# -------------------------------------------------------------------
@app.route('/recipes/random', methods=['GET'])
def random_recipe():
    include = request.args.get('include')
    query = Recipe.query

    if include:
        # оператор ? для jsonb проверяет существование элемента в массиве
        query = query.filter(Recipe.ingredients.op('?')(include))

    # Сортируем случайным образом и берём первый
    recipe = query.order_by(func.random()).first()
    if not recipe:
        return jsonify({'error': 'No recipe found'}), 404

    return jsonify({
        'id': recipe.id,
        'title': recipe.title,
        'ingredients': recipe.ingredients,
        'steps': recipe.steps
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
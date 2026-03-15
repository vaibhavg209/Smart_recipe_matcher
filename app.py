from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import nltk
import requests
import json

app = Flask(__name__)

# Configuration for user authentication and database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SECRET_KEY'] = 'supersecretkey'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Spoonacular API key for purchasing ingredients
SPOONACULAR_API_KEY = 'your_spoonacular_api_key'

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

# Load user
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes for user registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

# Routes for user login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            login_user(user)
            return redirect(url_for('index'))
    return render_template('login.html')

# Routes for user logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# Load the recipe data from a file
def load_recipes():
    with open('recipes.json') as f:
        return json.load(f)

# Route for the homepage
@app.route('/')
@login_required
def index():
    return render_template('index.html', username=current_user.username)

# Route to get recipes based on ingredients
@app.route('/get_recipes', methods=['POST'])
@login_required
def get_recipes():
    ingredients = request.form.get('ingredients').lower().split(', ')
    recipes = load_recipes()
    matched_recipes = {}
    missing_ingredients = {}

    for recipe, details in recipes.items():
        match_count = sum(1 for ingredient in ingredients if ingredient in details['ingredients'])
        if match_count > 0:
            matched_recipes[recipe] = match_count
            missing = [ingredient for ingredient in details['ingredients'] if ingredient not in ingredients]
            missing_ingredients[recipe] = missing

    return jsonify({'matched_recipes': matched_recipes, 'missing_ingredients': missing_ingredients})

# Chatbot route
@app.route('/chatbot', methods=['POST'])
@login_required
def chatbot():
    user_message = request.form.get('message').lower()
    tokens = nltk.word_tokenize(user_message)
    
    # Simple responses based on detected keywords
    if "recipe" in tokens:
        response = "Sure! Tell me what ingredients you have, and I'll find a recipe for you."
    elif "suggest" in tokens:
        response = "I suggest trying a stir-fry! It's quick and customizable with almost any vegetables or protein."
    elif "help" in tokens or "how" in tokens:
        response = "I can help you find recipes based on your ingredients. Just type them in!"
    else:
        response = "I'm not sure how to help with that. Try asking about recipes or cooking tips!"
    
    return jsonify({'response': response})

# Route for purchasing missing ingredients
@app.route('/purchase_ingredients', methods=['POST'])
@login_required
def purchase_ingredients():
    missing_ingredients = request.form.get('missing_ingredients').split(',')
    purchase_links = {}

    for ingredient in missing_ingredients:
        response = requests.get(f'https://api.spoonacular.com/food/ingredients/search?query={ingredient}&apiKey={SPOONACULAR_API_KEY}')
        data = response.json()
        
        if data['results']:
            ingredient_info = data['results'][0]
            purchase_links[ingredient] = f"https://spoonacular.com/food/ingredients/{ingredient_info['id']}"

    return jsonify({'purchase_links': purchase_links})

# Initialize database
if __name__ == '__main__':
    db.create_all()
    app.run(debug=True)

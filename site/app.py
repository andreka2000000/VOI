from flask import Flask, render_template, jsonify
from vk_parser import get_news_from_vk
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/news')
def api_news():
    """Эндпоинт, который вызывается из JS"""
    news = get_news_from_vk()
    return jsonify(news)

if __name__ == '__main__':
    app.run(debug=True, host = '0.0.0.0', port=5000)
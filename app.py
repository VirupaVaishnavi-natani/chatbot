from flask import Flask, render_template, request, jsonify
from chatbot import generate_response
from database import init_db

app = Flask(__name__, template_folder='.')

# Ensure database table exists at startup
init_db()

@app.route('/')
def index():
    # Serves the index.html file
    return render_template('index.html')

@app.route('/get_response', methods=['POST'])
def get_bot_response():
    data = request.get_json()
    user_message = data.get('message', '')
    
    bot_response, source = generate_response(user_message)
    
    return jsonify({
        'response': bot_response,
        'source': source
    })

if __name__ == '__main__':
    # Run the Flask app
    app.run(debug=True, port=5000)
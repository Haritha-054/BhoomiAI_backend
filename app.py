from flask import Flask, request, jsonify
from flask_cors import CORS
from deep_translator import GoogleTranslator
import ollama

app = Flask(__name__)
CORS(app)

# Helper function for free translation
def translate_msg(text, target):
    try:
        return GoogleTranslator(source='auto', target=target).translate(text)
    except:
        return text

@app.route('/get-advice', methods=['POST'])
def get_advice():
    data = request.json
    user_text = data.get('message', '')
    user_lang = data.get('lang', 'en') # 'te', 'hi', or 'en'

    # 1. Translate User Voice -> English for the AI Brain
    english_query = translate_msg(user_text, 'en')
    print(f"Original ({user_lang}): {user_text} -> English: {english_query}")

    # 2. AI Expert Logic
    prompt = f"""
    [ROLE: Indian Agriculture Scientist]
    User Query: {english_query}
    Task: Analyze the soil and crop. Give 2 sentences of specific expert advice.
    """
    
    try:
        response = ollama.generate(model='llama3.2:1b', prompt=prompt)
        english_answer = response['response'].strip()
    except Exception as e:
        print(f"Ollama Error: {e}")
        english_answer = "I am currently unable to access my brain. Please ensure Ollama is running."

    # 3. Translate AI Advice -> User's Original Language
    final_answer = translate_msg(english_answer, user_lang)
    print(f"Final Output ({user_lang}): {final_answer}")

    return jsonify({
        "answer": final_answer,
        "lang_code": f"{user_lang}-IN"
    })

if __name__ == '__main__':
    app.run(port=5000, debug=True)

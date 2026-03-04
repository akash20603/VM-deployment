import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_API_KEY = os.getenv("AZURE_OPENAI_KEY")


def call_azure(user_input):
    payload = {
        "messages": [
            {
                "role": "system",
                "content": "Respond in a professional, concise manner. Plain text only."
            },
            {"role": "user", "content": user_input}
        ],
        "temperature": 0.7,
        "max_tokens": 800
    }

    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_API_KEY
    }

    response = requests.post(
        AZURE_ENDPOINT,
        json=payload,
        headers=headers,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_input = data.get("message", "")

    try:
        result = call_azure(user_input)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return {"status": "AI backend running"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
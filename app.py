from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# Simple chatbot logic
def chatbot(user_input):
    user_input = user_input.lower()

    if "hello" in user_input:
        return "Hi there! 👋"
    elif "how are you" in user_input:
        return "I'm just code, but I'm doing great!"
    elif "your name" in user_input:
        return "I'm your local chatbot 🤖"
    elif "bye" in user_input:
        return "Goodbye! Have a nice day!"
    else:
        return "Sorry, I don't understand that yet."

# Serve frontend
@app.route("/")
def home():
    return render_template("index.html")

# API endpoint
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message")
    reply = chatbot(user_message)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
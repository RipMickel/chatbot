from flask import Flask, request, jsonify, render_template, session
from flask_session import Session

app = Flask(__name__)

# Secret key for sessions
app.config["SECRET_KEY"] = "secret123"
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def chatbot(user_input, history):
    user_input = user_input.lower()

    # Example: use memory
    if "my name is" in user_input:
        name = user_input.split("my name is")[-1].strip()
        session["name"] = name
        return f"Nice to meet you, {name}!"

    if "what is my name" in user_input:
        return f"Your name is {session.get('name', 'unknown')}"

    # Basic responses
    if "hello" in user_input:
        return "Hi again! 👋"
    elif "how are you" in user_input:
        return "Still doing great 😄"
    elif "bye" in user_input:
        return "Goodbye!"
    else:
        return "I remember what you said earlier 😉"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message")

    # Initialize history
    if "history" not in session:
        session["history"] = []

    session["history"].append({"user": user_message})

    reply = chatbot(user_message, session["history"])

    session["history"][-1]["bot"] = reply

    return jsonify({
        "reply": reply,
        "history": session["history"]
    })

if __name__ == "__main__":
    app.run(debug=True)
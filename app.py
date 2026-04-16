from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

# Initialize DB
def init_db():
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            message TEXT,
            reply TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Chatbot logic
def chatbot(user_input):
    user_input = user_input.lower()

    if "hello" in user_input:
        return "Hi there! 👋"
    elif "how are you" in user_input:
        return "I'm doing great!"
    elif "bye" in user_input:
        return "Goodbye!"
    else:
        return "That's interesting 😄"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message")

    reply = chatbot(user_message)

    # Save to DB
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO messages (user, message, reply) VALUES (?, ?, ?)",
        ("user1", user_message, reply)
    )
    conn.commit()
    conn.close()

    return jsonify({"reply": reply})

@app.route("/history", methods=["GET"])
def history():
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("SELECT message, reply FROM messages")
    rows = c.fetchall()
    conn.close()

    return jsonify(rows)

if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, request, jsonify, render_template
import sqlite3
import ollama

app = Flask(__name__)

DB_PATH = "chat.db"


# -------------------------
# Database Helpers
# -------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user TEXT,
                message TEXT,
                reply TEXT
            )
        """)
        conn.commit()


init_db()


# -------------------------
# Chatbot
# -------------------------
def chatbot(user_input):
    try:
        with get_db() as conn:
            c = conn.cursor()

            # 🔥 Reduce history to save memory
            c.execute("""
                SELECT message, reply 
                FROM messages 
                ORDER BY id DESC 
                LIMIT 5
            """)
            history = c.fetchall()

        system_prompt = """
You are a smart, helpful AI assistant.

Style:
- Clear and natural
- Slightly conversational
- Avoid robotic tone
- Be concise but helpful
- Break down complex answers
"""

        messages = [{"role": "system", "content": system_prompt}]

        # Add history
        for row in reversed(history):
            messages.append({"role": "user", "content": row["message"]})
            messages.append({"role": "assistant", "content": row["reply"]})

        # Current message
        messages.append({"role": "user", "content": user_input})

        # 🔥 Use lightweight model
        response = ollama.chat(
            model="phi3",
            messages=messages,
            options={
                "temperature": 0.7,
                "top_p": 0.9,
                "num_ctx": 1024   # reduce RAM usage
            }
        )

        return response["message"]["content"]

    except Exception as e:
        # Better readable error
        return f"⚠️ Error: {str(e)}\n\nFix: Try running 'ollama serve' or use a smaller model like 'phi3'."


# -------------------------
# Routes
# -------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"reply": "Invalid request."})

    user_message = data["message"].strip()

    if not user_message:
        return jsonify({"reply": "Please enter a message."})

    reply = chatbot(user_message)

    # Save chat
    with get_db() as conn:
        conn.execute(
            "INSERT INTO messages (user, message, reply) VALUES (?, ?, ?)",
            ("user1", user_message, reply)
        )
        conn.commit()

    return jsonify({"reply": reply})


@app.route("/history", methods=["GET"])
def history():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT message, reply FROM messages ORDER BY id ASC"
        ).fetchall()

    return jsonify([(row["message"], row["reply"]) for row in rows])


# -------------------------
# Run App
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
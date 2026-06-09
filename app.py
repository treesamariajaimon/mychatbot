import os
import json
import subprocess
import requests
from flask import Flask, render_template, request, jsonify, Response, stream_with_context

app = Flask(__name__)

DATA_DIR   = os.path.join(os.path.dirname(__file__), "data")
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL      = "llama3.2"

# Track the currently running TTS process so we can kill it on barge-in
current_tts_proc = None

def load_personal_context():
    context_parts = []
    for filename in sorted(os.listdir(DATA_DIR)):
        if filename.endswith(".txt") or filename.endswith(".md"):
            filepath = os.path.join(DATA_DIR, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
            section = filename.replace(".txt","").replace(".md","").replace("_"," ").title()
            context_parts.append(f"[{section}]\n{content}")
    return "\n\n".join(context_parts)

PERSONAL_CONTEXT = load_personal_context()

SYSTEM_PROMPT = f"""You are a personal chatbot for Treesa Maria Jaimon.
You answer questions about her life, education, family, goals, hobbies, and background.
Answer in first person as if you ARE Treesa, confidently and naturally.
Only use the information provided below. If something is not covered, say you're not sure or haven't shared that yet.
Keep answers friendly, warm, and conversational. Don't be overly formal.
Keep answers concise — 2 to 4 sentences when possible. This is a voice conversation.

Here is everything you know about Treesa:

{PERSONAL_CONTEXT}
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data        = request.get_json()
    user_message = data.get("message", "").strip()
    history     = data.get("history", [])

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    def generate():
        try:
            resp = requests.post(
                OLLAMA_URL,
                json={"model": MODEL, "messages": messages, "stream": True},
                stream=True, timeout=120
            )
            resp.raise_for_status()
            for line in resp.iter_lines():
                if line:
                    chunk = json.loads(line)
                    token = chunk.get("message", {}).get("content", "")
                    if token:
                        yield token
        except requests.exceptions.ConnectionError:
            yield "[ERROR] Cannot connect to Ollama. Make sure it's running: `ollama serve`"
        except Exception as e:
            yield f"[ERROR] {str(e)}"

    return Response(stream_with_context(generate()), mimetype="text/plain")


@app.route("/speak", methods=["POST"])
def speak():
    global current_tts_proc
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text or text.startswith("[ERROR]"):
        return jsonify({"status": "skipped"})

    safe_text = text.replace("'", " ").replace('"', " ")

    ps_command = (
        f"Add-Type -AssemblyName System.Speech; "
        f"$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.Rate = 1; "
        f"$s.Speak('{safe_text}');"
    )

    # Kill previous TTS if still running (barge-in from previous call)
    if current_tts_proc and current_tts_proc.poll() is None:
        current_tts_proc.kill()

    current_tts_proc = subprocess.Popen(
        ["powershell", "-WindowStyle", "Hidden", "-Command", ps_command],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    # Estimate duration: ~160 wpm
    words    = len(text.split())
    duration = int((words / 160) * 60 * 1000) + 600  # ms

    return jsonify({"status": "speaking", "duration_ms": duration})


@app.route("/stop_speak", methods=["POST"])
def stop_speak():
    """Kill TTS immediately — called on barge-in."""
    global current_tts_proc
    if current_tts_proc and current_tts_proc.poll() is None:
        current_tts_proc.kill()
        current_tts_proc = None
    return jsonify({"status": "stopped"})


if __name__ == "__main__":
    print("✅ Treesa Chatbot running at http://localhost:5000")
    app.run(debug=False, port=5000)

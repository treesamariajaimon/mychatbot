# Treesa Chatbot — Setup Guide (Windows)

## What this is
A personal chatbot that answers questions about you.
Runs 100% locally. No internet needed after setup. No API keys.

---

## STEP 1 — Install Ollama (fresh install)

1. Go to: https://ollama.com/download
2. Download the Windows installer (.exe)
3. Run it and install
4. Open a NEW PowerShell window and verify:

```powershell
ollama --version
```
You should see something like `ollama version 0.x.x`

---

## STEP 2 — Pull a model

In PowerShell:

```powershell
ollama pull llama3.2
```

This downloads the model (~2GB). Wait for it to finish.
Check it worked:

```powershell
ollama list
```
You should see `llama3.2` in the list.

---

## STEP 3 — Start Ollama server

In PowerShell (keep this window open):

```powershell
ollama serve
```

You'll see: `Listening on 127.0.0.1:11434`
**Leave this running. Don't close this window.**

---

## STEP 4 — Set up the chatbot

Open a SECOND PowerShell window. Navigate to this folder:

```powershell
cd path\to\treesa-chatbot
```

Create a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you get a script execution error, run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## STEP 5 — Run the chatbot

```powershell
python app.py
```

You'll see:
```
✅ Treesa Chatbot running at http://localhost:5000
```

Open your browser and go to: **http://localhost:5000**

---

## If Ollama was previously installed and broken

Completely remove it first:

1. Uninstall Ollama from Windows Settings → Apps
2. Delete leftover folders:
   - `C:\Users\<YourName>\.ollama`
   - `C:\Users\<YourName>\AppData\Local\Ollama`
3. Restart your PC
4. Follow STEP 1 again from scratch

---

## File structure

```
treesa-chatbot/
├── app.py              ← Flask server
├── requirements.txt    ← Python packages
├── setup.md            ← This file
├── templates/
│   └── index.html      ← Chat UI
└── data/
    ├── personal_life.txt
    ├── education.txt
    ├── family.txt
    ├── goals.txt
    ├── hobbies.txt
    └── timeline.txt
```

---

## Changing the model

Default model is `llama3.2`. To use a different one:
1. Pull it: `ollama pull mistral` (or any model from ollama.com/library)
2. Open `app.py` and change line: `MODEL = "llama3.2"` → `MODEL = "mistral"`

---

## Updating your info

Just edit any `.txt` file in the `data/` folder.
Restart `python app.py` for changes to take effect.

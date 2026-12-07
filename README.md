# Local Coding AI Assistant (Ollama + Gradio)

A specialized AI coding assistant that runs **entirely locally** using [Ollama](https://ollama.com/) and a custom [Gradio](https://www.gradio.app/) web interface.

## Model

- **Model Name:** `qwen2.5-coder:1.5b`
- **Category:** Coding model (lightweight, fast local inference)

## Project Structure

```text
.
├── app/
│   └── main.py          # Custom Gradio interface connected to Ollama
├── screenshots/
│   ├── ollama_pull.png  # Screenshot of pulling qwen2.5-coder:1.5b via Ollama
│   └── gradio_app.png   # Screenshot of the working application
├── requirements.txt     # Python dependencies
└── README.md
```

## Setup & Usage

### 1. Install Ollama and Pull the Model

Install Ollama from [ollama.com](https://ollama.com/download) (or via `winget install Ollama.Ollama` on Windows), then pull the coding model:

```bash
ollama pull qwen2.5-coder:1.5b
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Run the Application

```bash
python app/main.py
```

Open your browser at `http://127.0.0.1:7860`.

You can optionally override the model or port using environment variables:

```bash
# PowerShell
$env:OLLAMA_MODEL = "qwen2.5-coder:1.5b"
$env:GRADIO_SERVER_PORT = "7860"
python app/main.py
```

## Screenshots

### Pulling the Model with Ollama

![Pulling qwen2.5-coder:1.5b via Ollama](screenshots/ollama_pull.png)

### Working Gradio Local AI Assistant

![Working Gradio Local AI Assistant](screenshots/gradio_app_2.png)

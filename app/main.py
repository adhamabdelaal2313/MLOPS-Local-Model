import os
from typing import Generator

import gradio as gr
import ollama

MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b")

DEFAULT_SYSTEM_PROMPT = (
    "You are a specialized local AI coding assistant powered by Ollama. "
    "Write clean, well-structured, production-ready code with clear docstrings, "
    "type annotations where appropriate, and concise explanations."
)

EXAMPLE_PROMPTS = [
    "Write a Python function `is_valid_email(email: str) -> bool` that validates email addresses using regex, with a docstring and usage examples.",
    "Write a Python function to compute the nth Fibonacci number using memoization, and explain its time and space complexity.",
    "Write a Python function to merge two sorted lists into a single sorted list without using built-in sort().",
    "Explain the difference between a list, a tuple, and a set in Python with short code examples.",
]


def _extract_text(content) -> str:
    """Normalize Gradio message content into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
        return "\n".join(parts)
    return str(content)


def stream_chat(
    user_message: str,
    history: list[dict],
    system_prompt: str,
    temperature: float,
    max_tokens: int,
) -> Generator[tuple[list[dict], str], None, None]:
    """Stream a response from the local Ollama model and update Gradio chat history."""
    if not user_message or not user_message.strip():
        yield history, ""
        return

    history = list(history or [])
    messages = [{"role": "system", "content": system_prompt.strip() or DEFAULT_SYSTEM_PROMPT}]
    for msg in history:
        messages.append({"role": msg["role"], "content": _extract_text(msg["content"])})
    messages.append({"role": "user", "content": user_message})

    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": ""})
    yield history, ""

    try:
        stream = ollama.chat(
            model=MODEL_NAME,
            messages=messages,
            stream=True,
            options={
                "temperature": float(temperature),
                "num_predict": int(max_tokens),
            },
        )
        partial_response = ""
        for chunk in stream:
            token = chunk.get("message", {}).get("content", "")
            if token:
                partial_response += token
                history[-1] = {"role": "assistant", "content": partial_response}
                yield history, ""
    except Exception as exc:
        history[-1] = {
            "role": "assistant",
            "content": (
                f"**Error communicating with Ollama (`{MODEL_NAME}`):**\n\n"
                f"`{exc}`\n\n"
                f"Make sure Ollama is running (`ollama serve`) and the model is pulled (`ollama pull {MODEL_NAME}`)."
            ),
        }
        yield history, ""


def build_interface() -> tuple[gr.Blocks, gr.themes.ThemeClass]:
    """Create and configure the custom Gradio UI."""
    theme = gr.themes.Soft(
        primary_hue="indigo",
        secondary_hue="slate",
        neutral_hue="slate",
    )

    with gr.Blocks(title="Local Coding AI Assistant") as demo:
        gr.Markdown(
            f"""
            # Local Coding AI Assistant
            Running **100% locally** via **Ollama** &nbsp;|&nbsp; Active Model: `{MODEL_NAME}`
            """
        )

        with gr.Row():
            with gr.Column(scale=4):
                chatbot = gr.Chatbot(
                    height=480,
                    label="Assistant",
                    placeholder="Ask me to write a function, debug code, or explain an algorithm.",
                )

                with gr.Row():
                    prompt_box = gr.Textbox(
                        placeholder="Enter a coding prompt (e.g., Write a Python function to...)",
                        show_label=False,
                        lines=2,
                        scale=5,
                        autofocus=True,
                    )
                    send_btn = gr.Button("Generate", variant="primary", scale=1)

                with gr.Row():
                    clear_btn = gr.Button("Clear Chat", variant="secondary")

                gr.Examples(
                    examples=[[p] for p in EXAMPLE_PROMPTS],
                    inputs=[prompt_box],
                    label="Example Prompts",
                )

            with gr.Column(scale=1):
                gr.Markdown("### Model Settings")
                gr.Textbox(
                    value=MODEL_NAME,
                    label="Ollama Model",
                    interactive=False,
                )
                temperature = gr.Slider(
                    minimum=0.0,
                    maximum=1.0,
                    value=0.2,
                    step=0.05,
                    label="Temperature",
                    info="Lower values produce more deterministic code.",
                )
                max_tokens = gr.Slider(
                    minimum=128,
                    maximum=2048,
                    value=1024,
                    step=128,
                    label="Max Tokens",
                )
                system_prompt = gr.Textbox(
                    value=DEFAULT_SYSTEM_PROMPT,
                    label="System Prompt",
                    lines=5,
                )

        send_inputs = [prompt_box, chatbot, system_prompt, temperature, max_tokens]
        send_outputs = [chatbot, prompt_box]

        send_btn.click(fn=stream_chat, inputs=send_inputs, outputs=send_outputs)
        prompt_box.submit(fn=stream_chat, inputs=send_inputs, outputs=send_outputs)
        clear_btn.click(fn=lambda: ([], ""), inputs=None, outputs=[chatbot, prompt_box])

    return demo, theme


if __name__ == "__main__":
    app, theme = build_interface()
    port = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
    app.launch(server_name="127.0.0.1", server_port=port, theme=theme)

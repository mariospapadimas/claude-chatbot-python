# Claude Chatbot

A small desktop chatbot built with Python, CustomTkinter, and the Anthropic API. It streams replies into a chat window and keeps the conversation context until you clear it or close the app.

## Features

- Choose from several response personas.
- Switch between light and dark themes.
- Send a message with the button or Enter; clear the conversation with Clear.

Contributions and friendly, focused commits are welcome.

## Run locally

You need Python 3 and an [Anthropic API key](https://console.anthropic.com/settings/keys).

1. Install the dependencies:

   ```bash
   python -m pip install anthropic customtkinter
   ```

2. Set your API key as `ANTHROPIC_API_KEY`:

   ```powershell
   $env:ANTHROPIC_API_KEY = "your-api-key"
   ```

   On macOS or Linux, use `export ANTHROPIC_API_KEY="your-api-key"`.

3. Start the app:

   ```bash
   python main.py
   ```

The model is configured in `main.py`. The API key is read from the environment; do not put it in the source code.

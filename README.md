# Claude Chatbot

A small desktop chatbot built with Python, CustomTkinter, and the Anthropic API. It streams replies into a chat window and keeps the conversation context until you clear it or close the app.

## Features

- Choose from several response personas.
- Switch between light and dark themes.
- Send a message with the button or Enter; clear the conversation with Clear.

## Screenshots

![Claude Chatbot screenshot](assets/screenshot.png)

## Available Personas

| Persona | Description |
|---|---|
| Friendly | Friendly and concise assistant |
| Joker | Sarcastic humor and irony |
| Pirate | Humorous pirate personality |
| Businessman | Serious, business-oriented responses |
| Philosopher | Philosophical discussions |
| Comedian | Exaggerated humor and emojis |
| Conspiracy Theorist | Conspiracy-themed responses |

## Technologies

- Python 3
- CustomTkinter – Desktop GUI
- Anthropic Python SDK – API communication
- Threading – Non-blocking response streaming

## Known Limitations

- Only one request can be processed at a time.
- Conversation history is stored in memory and is lost when the application closes.
- No persistent conversation storage.
- No message editing or regeneration.

## Run Locally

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

## Contributing

Contributions and friendly, focused commits are welcome.

# Chatbot

A chatbot built with LangGraph and LangChain, with a Streamlit interface. It runs the `openai/gpt-oss-20b` model on Groq, saves conversations in SQLite, and can call tools to answer questions.

## Features

- Replies stream in as they are generated
- Multiple conversations, listed in the sidebar
- Chat history saved in SQLite, so it is still there after a restart
- Tools the model can call:
  - Web search (DuckDuckGo)
  - Stock prices (Alpha Vantage)
  - Currency exchange rates (ExchangeRate-API)
  - Calculator (add, subtract, multiply, divide)

## How it works

```mermaid
flowchart LR
    S([Start]) --> C[chat_node]
    C -->|needs a tool| T[tools]
    T --> C
    C -->|answer ready| E([End])
```

`chat_node` sends the conversation to the model. If the model asks for a tool, the `tools` node runs it and passes the result back. LangGraph's SQLite checkpointer saves each conversation under its own thread ID.

## Getting started

You need Python 3.10 or newer and a [Groq API key](https://console.groq.com/keys).

### 1. Install

```bash
git clone https://github.com/CODE-WITH-MANISH337/Chatbot.git
cd Chatbot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt streamlit requests
```

### 2. Add your API key

Create a file named `.env` in the project folder:

```
GROQ_API_KEY=your_key_here
```

### 3. Run

```bash
streamlit run frontend_tool_integration.py
```

## Things to try

- "What is 245 multiplied by 18?"
- "What is the latest stock price of AAPL?"
- "What is the exchange rate from USD to INR?"
- "Search the web for news about LangGraph"

## Project structure

| File | Purpose |
|---|---|
| `frontend_tool_integration.py` | **Main app:** chat with tools and saved conversations |
| `backend_chatbot_tools.py` | LangGraph graph with tools, used by the main app |
| `back_end.py` | Simpler graph without tools, used by the files below |
| `frontend.py` | Basic chat |
| `frontend_stream.py` | Adds streaming replies |
| `streamlit_frontend_threading.py` | Adds multiple conversations |
| `frontend_sqllite.py` | Adds conversations saved in SQLite |

## Limitations

- There are no user accounts. Everyone using the same running app sees the same conversations.
- **Delete Chats** removes every saved conversation.

## License

MIT License, © 2026 Manish Jaiswar. See [LICENSE](LICENSE).

# LocalOpenBot

Self-hosted local-LLM chat workspace built as an independent starter inspired by AG-UI and CopilotKit OpenBot. No CopilotKit Intelligence service or cloud model is required.

## Architecture
Browser (React/Vite) → FastAPI agent runtime → OpenAI-compatible local model endpoint (Foundry Local, LiteLLM, Ollama, or LM Studio).

## Windows quick start
Requirements: Python 3.11+, Node.js 20+, npm, and an OpenAI-compatible local model server.
1. Copy `.env.example` to `.env` and configure the model URL/name.
2. Run `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1`.
3. Start backend: `cd backend; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --host 127.0.0.1 --port 8000`.
4. In another terminal start UI: `cd frontend; npm run dev`.
5. Open http://127.0.0.1:5173.

Default model endpoint: http://127.0.0.1:52072/v1. Change it to match your local runtime.

## Environment
- `LLM_BASE_URL`: OpenAI-compatible API base URL.
- `LLM_MODEL`: model/deployment identifier.
- `LLM_API_KEY`: key if required by local gateway.
- `LLM_TIMEOUT_SECONDS`: request timeout.
- `VITE_AGENT_URL`: browser-visible backend URL.

## Scope and safety
This first foundation includes streaming chat and a basic health endpoint. Persistent conversation storage, RAG, MCP integrations, multi-agent workflows, browser/computer use, and Windows automation are future modules, not implemented yet. No shell/filesystem/GitHub tools are exposed to the model. API binds to localhost by default. Never commit .env or real credentials.

## Protocol
The backend emits AG-UI-named events over an SSE response. This starter UI consumes the event stream directly; verify SDK interoperability before connecting a production AG-UI client.

## Inspiration
- https://github.com/ag-ui-protocol/ag-ui
- https://github.com/CopilotKit/OpenBot

This is an independent starter, not copied OpenBot source. Respect upstream licenses and notices if adapting their code.

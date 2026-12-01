# my_legal_assitant — Google ADK / Vertex AI Agent Engine

This folder is a **Google ADK** app wrapping the read-only **my_legal_assitant**
Indian women's and children's justice legal-information agent.

- **Not legal advice.** Verify current law at https://www.indiacode.nic.in.
  Free legal aid **NALSA 15100**. Immediate danger **112**; women **181**;
  child **1098**; cyber **1930**. Not an emergency service.
- **Read-only.** No tools, no case storage, no file/shell access, no external
  notifications, no content logging. **No secrets in this folder.**
- Reuses `my_legal_assitant` for the packaged system prompt, safety/emergency
  handling, schemas, and lenient JSON parsing, and emits the same `LegalAnswer`
  JSON shape: `answer, citations, suggested_next_steps, deadlines,
  emergency_guidance, disclaimer, safety_note`.

`agent.py` exposes `root_agent` (`google.adk.agents.Agent`, a `LlmAgent`) and
`app` (`google.adk.apps.App`, name `my_legal_assistant_adk`). An
`after_model_callback` (`apply_legal_answer_policy`) applies my_legal_assitant
safety post-processing to every final model response. Temperature `0.0`.

## Model

Default Gemini model `gemini-3.5-flash` (ADK built-in default). Override with
`ADK_MODEL`. `ADK_MAX_OUTPUT_TOKENS` (default `4096`). No provider key is
hardcoded; no model identity is disclosed to end users.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -e "..[adk]"           # installs my_legal_assitant + google-adk
pip install -r requirements.txt
```

Copy `.env.example` → `.env` **locally**; **never commit keys**.

### Google Cloud / Vertex AI auth (required for model calls + deploy)

```bash
gcloud auth application-default login          # ADC
gcloud config set project YOUR_PROJECT_ID
# or: export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json (never commit)
```

```dotenv
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

Enable the **Vertex AI API** (and Agent Engine + Cloud Build for deploy) in the
project; grant your identity `roles/aiplatform.user`.

## Run locally

```bash
adk run my_legal_assistant_adk      # CLI chat
adk web                             # local Web UI (pick my_legal_assistant_adk)
```

## Deploy to Vertex AI Agent Engine

```bash
adk deploy agent_engine my_legal_assistant_adk \
    --project=YOUR_PROJECT_ID \
    --region=us-central1 \
    --display_name=my_legal_assitant \
    --extra_packages=/path/to/my_legal_assitant   # repo root; installs my_legal_assitant
```

ADK 2.x no longer requires a staging bucket. `--extra_packages` stages the local
`my-legal-assitant` package alongside the app. Optionally `--agent_engine_id`
to update an existing instance. Configure secrets via environment / a service
account in Agent Engine, never committed files. See `.env.example`.

Query the deployed agent with the Vertex AI SDK `agent_engines` / ADK remote
clients; add your own auth, rate limiting, and monitoring before exposing it.

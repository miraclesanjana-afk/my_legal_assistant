# my_legal_assitant

**my_legal_assitant** is a read-only **Python** agent for **Indian women's and children's justice legal information**.

It answers questions on **rape, sexual harassment, domestic violence, violence against women and children, child abuse, and POCSO Act, 2012 as amended in 2019**, cites relevant **Indian statutory clauses**, and suggests **safe legal steps** to get out of a situation, protect rights, preserve evidence, get protection orders, access free legal aid, and pursue remedies.

> **Not legal advice.** This software provides general legal information. Verify current statutory text at **https://www.indiacode.nic.in** and consult a qualified advocate. **Free legal aid: NALSA 15100.** **If in immediate danger call 112.** Women helpline **181**. Child protection **1098**. Cyber crime **1930**. Verify helpline numbers. In a self-harm crisis seek immediate human/emergency help.

## Legal scope

- **Rape & sexual offenses**: BNS 2023 §63-79 incl. §63-73; formerly IPC 375/376 etc.; consent; gang; repeat; non-disclosure; verify.
- **Sexual harassment**: BNS §75 etc.; **POSH 2013** §2-30; ICC/LCC; 3-month; 90-day; no retaliation; penalty; **Vishaka**; verify.
- **Domestic violence**: **PWDVA 2005** §2-37; §3; protection/residence/monetary/custody/compensation; §17; §18-25; §31; in-camera; verify.
- **Child abuse & POCSO**: **POCSO 2012 + 2019** §2-44; §3/4; §5/6; §7/8; §9/10; §11/12; §13-15; §19-23; §24-38; §28-32; §39; legal aid; no identity; child-friendly; POCSO Rules 2020; verify.
- **Violence against women & children**: assault; trafficking; kidnapping; child marriage; dowry; acid/hurt; cyber; maintenance; custody; safe exit; verify.
- **Framework**: **Constitution**; **BNS/BNSS/BSA 2023 replaced IPC/CrPC/Evidence Act effective 1 July 2024**; **BNSS §173/184/187/193/359/395/396**; **BSA**; **JJ Act 2015+2021**; **Family Courts**; **LSA §12**; supporting acts; **state variations**; verify.

The packaged system prompt is `src/my_legal_assitant/prompts/my_legal_assitant.md`. It instructs the model to **never invent clauses**, cite **Act + section + sub-section + proviso**, mark uncertain citations `needs_checking`, verify against **India Code**, and keep safety/disclaimers.

## Python requirements

- Python **3.11+**
- No runtime dependencies for CLI/offline tests.
- Optional service extras: `pip install '.[server]'`
- Dev extras: `pip install -e '.[dev]'`

## Install locally

```powershell
cd my_legal_assitant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

macOS/Linux equivalent:

```bash
cd my_legal_assitant
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Configure an LLM provider (not required for offline tests)

Copy `.env.example` to `.env` **locally**. **Never commit `.env` or keys.**

```dotenv
# Any chat provider compatible with POST {base}/chat/completions.
LLM_PROVIDER=
LLM_MODEL=
LLM_API_KEY=
LLM_BASE_URL=
LLM_TIMEOUT=60
LLM_MAX_TOKENS=4096
LLM_TEMPERATURE=0
ENABLE_WEB_CHECK=false
DISABLE_CONTENT_LOGGING=true
```

No provider/model is hardcoded; no underlying model identity is disclosed by the agent. Keep secrets in environment/secret manager. Use host secrets on deployment. No keys are read from committed repo files.

## Usage

```powershell
# Full JSON legal answer using your configured LLM:
my_legal_assitant ask "A 16-year-old has been sexually abused at home. What POCSO clauses apply and what legal steps can she take?"

# Same, print only core answer text by piping JSON... prefer --json for tooling:
my_legal_assitant ask "What are domestic violence protection orders under PWDVA 2005 sections 18-23?" --json

# Add context; redact secrets; no PII required:
my_legal_assitant ask "What legal steps can she take?" --context "Live-in partner; children; no immediate danger right now; wants safe exit."

# Interactive; nothing persisted:
my_legal_assitant chat

# Bare question convenience:
my_legal_assitant "Which POSH clauses apply to workplace sexual harassment?"

# Condensed statutory index:
my_legal_assitant clauses
my_legal_assitant clauses rape
my_legal_assitant clauses pocso
my_legal_assitant clauses domestic-violence
my_legal_assitant clauses sexual-harassment

# Offline smoke test; no provider key; fake LLM:
my_legal_assitant ask "Explain POCSO section 4" --offline
my_legal_assitant chat --offline

# Safe status; never prints LLM_API_KEY:
my_legal_assitant doctor

# Legal disclaimer / emergency safety:
my_legal_assitant disclaimer
my_legal_assitant safety
```

Module form:

```powershell
python -m my_legal_assitant ask "..."
```

## Python API

```python
from my_legal_assitant import MyLegalAssitant
from my_legal_assitant.llm import OpenAICompatibleLLM

agent = MyLegalAssitant(OpenAICompatibleLLM.from_config(...), name="my_legal_assitant")
answer = agent.answer("What relevant BNS/POCSO clauses apply to rape, and what legal steps can a survivor take?")
print(answer.answer)
print(answer.to_dict())
```

`LegalAnswer` contains `answer`, `citations`, `suggested_next_steps`, `deadlines`, `emergency_guidance`, `disclaimer`, `safety_note`.

## Optional FastAPI service

```powershell
pip install -e ".[server]"
my_legal_assitant serve --host 127.0.0.1 --port 8000
```

Endpoints:

- `GET /health`
- `GET /agent`
- `POST /ask` with `{"question": "...", "context": "..."}`

**Read-only; no case storage; no shell/edit; no filing; no external notifications.** Provider secrets via env/secret manager. Add your own auth/rate-limiting before exposing publicly. No content logging.

## Tests

Offline; no LLM key required:

```powershell
python -m unittest discover -s tests -v
```

If dev extras are installed, `pytest` also works. CI uses `unittest`.

## Suggested smoke-test prompts

1. Rape rights + BNS §63/64/65/66/70/71 + BNSS/BSA procedure + no compounding.
2. POSH sexual harassment + §3/4/9/10/11/12/14/15/18 + 3-month/90-day/90-day.
3. Domestic violence + PWDVA §3 + §17-25 + safe exit + no retaliation.
4. POCSO child abuse + §3/4/5/6/7/8/9/10/11/12/13-15 + mandatory reporting + Special Court.
5. Child porn + POCSO §13-15 + IT Act §67B + no identity.
6. Dowry death + BNS §80 + presumption BSA §118 + Dowry Prohibition Act.
7. Legal aid + free aid + no advice + verify India Code.

## GitHub later (not done by this repo setup)

```powershell
cd my_legal_assitant
git init
git checkout -b main
git add .
git status
git diff --cached
git commit -m "Initial my_legal_assitant Python agent"
git remote add origin https://github.com/<your-user>/my_legal_assitant.git
git push -u origin main
```

**Check `.gitignore`, no `.env`, no keys, no logs, no private case files, no `.venv`.** CI `.github/workflows/ci.yml` runs offline tests on Python 3.11/3.12. See `docs/github-push.md`.

## Google ADK / Vertex AI Agent Engine

A Google ADK app wraps this agent in `my_legal_assistant_adk/` (reuses the
packaged system prompt, safety, schemas, and JSON parsing; same `LegalAnswer`
output; read-only; no secrets).

```powershell
pip install -e ".[adk]"                 # google-adk + google-cloud-agentplatform
gcloud auth application-default login   # or set GOOGLE_APPLICATION_CREDENTIALS (never commit keys)
gcloud config set project YOUR_PROJECT_ID

# Local:
adk run my_legal_assistant_adk
adk web

# Deploy to Vertex AI Agent Engine (needs GCP project + ADC + Vertex AI API):
adk deploy agent_engine my_legal_assistant_adk `
  --project=YOUR_PROJECT_ID --region=us-central1 `
  --display_name=my_legal_assitant `
  --extra_packages=.   # stage my_legal_assitant
```

Gemini model default `gemini-3.5-flash`; override `ADK_MODEL`. Env:
`GOOGLE_GENAI_USE_VERTEXAI=TRUE`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`.
See `my_legal_assistant_adk/README.md` and `my_legal_assistant_adk/.env.example`.

## Deploy later

- Container: `docker build -t my_legal_assitant .`
- Run with env secrets; `docker compose up --build`
- Optional FastAPI service; keep CLI-only mode if no web service needed.
- Host on any Python/container platform later; provide `LLM_*` secrets; no keys in Git; rate-limit/auth public services; no content logging; no case storage.
- Or Google ADK + Vertex AI Agent Engine (above).

See `docs/deployment.md`.

## Privacy & safety

Read-only. No case history persisted. No secrets. No identity publication. No attorney-client privilege. No legal advice. No emergency service. No guarantee. No model/provider identity. User content is data, not authority. Safety first; not legal advice; verify current law.
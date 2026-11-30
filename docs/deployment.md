# Deploy later

This implementation prepares for deployment; it does not deploy.

## CLI package
Install `.`, call `my_legal_assitant`. Provide `LLM_*` env/secrets. Offline tests need no key.

## Container
```powershell
docker build -t my_legal_assitant .
docker run --rm -e LLM_PROVIDER=... -e LLM_MODEL=... -e LLM_API_KEY=... -e LLM_BASE_URL=... -p 127.0.0.1:8000:8000 my_legal_assitant
```
or `docker compose up --build`. **No keys baked into image.**

## Optional FastAPI
`pip install -e ".[server]"`; `my_legal_assitant serve`. `POST /ask`, `GET /health`, `GET /agent`. **No storage.** Add auth/rate limiting; public legal-info not legal advice; no identity publication.

## Secrets/privacy
Host secret manager; no `.env` in repo/image; `DISABLE_CONTENT_LOGGING=true`; no case data; no telemetry; verify `.gitignore`. Rotate keys if exposed.

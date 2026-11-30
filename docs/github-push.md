# Push to GitHub later

Nothing in this implementation pushes to GitHub.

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

## Before pushing

- No `.env`, `*.pem`, `*.key`, keys, tokens, logs, caches, `.venv`, `dist`, `build`, `*.egg-info`.
- `.env.example` has no real secrets.
- No private victim data/case files.
- `.gitignore` present.
- CI does not require `LLM_API_KEY`.
- README legal disclaimer present.

Use `gh auth` or `git credential` outside repo; never embed tokens in remote URL or files.

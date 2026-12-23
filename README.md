# Claude on Microsoft Foundry

Minimal Python and Claude Code setup for calling a Claude deployment through
Microsoft Foundry using Microsoft Entra ID.

## Prerequisites

- Windows with PowerShell
- Azure CLI
- Node.js
- Python 3.10+
- A Microsoft Foundry resource with a deployed Claude model
- The `Cognitive Services User` role on the Foundry resource

## Azure authentication

```powershell
az login
```

## Python test

```powershell
cd C:\Users\marchadjeje\claude-foundry-python
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Set `FOUNDRY_RESOURCE` and `CLAUDE_DEPLOYMENT` in `.env`. Never commit `.env`.

## Claude Code

```powershell
npm install -g @anthropic-ai/claude-code
az login
$env:CLAUDE_CODE_USE_FOUNDRY="1"
$env:ANTHROPIC_FOUNDRY_RESOURCE="fndry-im-retail-demo-3d22"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL="claude-sonnet-4-6"
claude
```

Use the deployment name that exists in your Foundry resource. Do not set both
`ANTHROPIC_FOUNDRY_RESOURCE` and `ANTHROPIC_FOUNDRY_BASE_URL`.

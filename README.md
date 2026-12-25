# Claude on Microsoft Foundry

[![Claude Code](https://img.shields.io/badge/Claude_Code-Integration-D97757?logo=anthropic&logoColor=white)](https://code.claude.com/docs/)

An enterprise-oriented lab showing two ways to work with Anthropic Claude through
Microsoft Foundry: a minimal Python application using the Anthropic SDK, and
Claude Code as a coding assistant working with a Git repository.

> **Status:** This is a starter lab, not a validated production deployment.
> The Python script has been syntax-checked, but an end-to-end Foundry call has
> not been verified. In the initial environment, Claude model deployment was
> blocked by the Azure subscription's Marketplace purchase policy.

## The scenario

A developer wants to explore Claude with a GitHub repository while using an
organization's Microsoft Foundry resource and Microsoft Entra identity. This
lab separates two complementary interactions:

1. **Application integration:** a Python script sends a prompt to a deployed
   Claude model using the Anthropic Messages API.
2. **Developer productivity:** Claude Code works locally in a repository,
   using the Claude deployment in Foundry as its model provider.

The Python example is deliberately small. It does not implement a business
agent, retrieval-augmented generation, an MCP server, an evaluation framework,
or an automated GitHub workflow.

## Architecture

```mermaid
flowchart LR
    GH["GitHub repository<br/>(optional remote)"]
    subgraph LOCAL["Developer workstation"]
        REPO["Local Git repository"]
        CODE["Claude Code CLI"]
        PY["Python application<br/>app.py + Anthropic SDK"]
        AUTH["Azure CLI credentials"]
        REPO <-->|"Manual Git operations"| GH
        CODE <-->|"Read and edit files"| REPO
        CODE -.->|"Uses credentials"| AUTH
        PY -.->|"DefaultAzureCredential"| AUTH
    end
    subgraph AZURE["Microsoft Azure"]
        ENTRA["Microsoft Entra ID"]
        subgraph FOUNDRY["Microsoft Foundry resource"]
            PROJECT["Foundry project<br/>(organizes work)"]
            MODEL["Claude model deployment<br/>Messages API endpoint"]
        end
    end
    AUTH -.->|"Obtain access token"| ENTRA
    CODE -->|"Prompt and response"| MODEL
    PY -->|"Prompt and response"| MODEL
```

The diagram describes the intended setup; the Foundry model deployment has not
yet been validated end to end. [Download the editable Excalidraw source](architecture.excalidraw).

The Foundry resource provides the model endpoint. A Foundry project organizes
work within that resource; selecting a model in the catalog alone does not
deploy it. Both clients require the **deployment name**, which can differ from
the model's catalog name.

### Request flow

1. The developer signs in with Azure CLI.
2. The client obtains a Microsoft Entra ID token for the Foundry service.
3. The prompt and model deployment name are sent to the Claude Messages API.
4. Foundry routes the request to the deployed model.
5. The client displays the response. In Claude Code, file and command actions
   are additionally subject to the tool's permissions and configuration.

Claude Code runs locally; the model inference request is sent to Foundry.
Review the selected model's hosting, region, data handling, and pricing before
using sensitive content. A GitHub repository is optional for calling the
Python script and is not connected automatically to Foundry.

## Repository contents

| File | Purpose |
| --- | --- |
| `app.py` | Sends one prompt to a Claude deployment and prints its first content block. |
| `requirements.txt` | Lists the Python SDK and authentication dependencies. |
| `.env.example` | Shows the two application settings to supply locally. |
| `.gitignore` | Excludes local environment files, credentials in `.env`, caches, and the virtual environment. |
| `README.md` | Explains setup, demonstration, and limitations. |

### Python dependencies

- **`anthropic`** provides the `AnthropicFoundry` client.
- **`azure-identity`** provides `DefaultAzureCredential` and the token provider.
- **`python-dotenv`** loads settings from a local `.env` file.

The script uses `DefaultAzureCredential`; this is a credential chain, not an
API key embedded in the code. Azure CLI credentials are one supported local
option. The resulting bearer token is scoped to `https://ai.azure.com/.default`.

## Prerequisites

- Python 3.10+ and Azure CLI.
- Git to work with the repository; Claude Code for the coding-assistant path.
- On Windows, Git Bash or WSL for Claude Code as described in the
  [Microsoft setup guide](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/configure-claude-code).
- A Microsoft Foundry resource and project in a supported location.
- An Azure subscription and billing account eligible for the selected Claude
  offering, including the required Azure Marketplace permissions and terms.
- Permission to deploy the model, plus a suitable data-plane role to invoke
  it, such as **Cognitive Services User** on the Foundry resource.
- A Claude model deployed successfully in that resource.

Model calls are billable through Azure. Deployment options, model availability,
quota, pricing, and data-processing locations vary; check them before use.

## Step 1: Deploy Claude in Foundry

1. Open [Microsoft Foundry](https://ai.azure.com/) and select your project.
2. In the model catalog, choose an available Claude model.
3. Review hosting, deployment region or scope, pricing, and Marketplace terms.
4. Deploy the model and wait for the deployment status to show **Succeeded**.
5. Record the **parent Foundry resource name** and the **deployment name**.

The resource name is the short name, not the project URL or a URL ending in
`/anthropic`. Follow the current
[Microsoft deployment guide](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude)
for availability and prerequisites.

## Step 2: Run the Python example

The following commands use PowerShell from the repository root:

```powershell
az login
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` with the resource and deployment created above:

```dotenv
FOUNDRY_RESOURCE=your-foundry-resource
CLAUDE_DEPLOYMENT=your-claude-deployment
```

Then send a test prompt:

```powershell
.\.venv\Scripts\python.exe app.py "In one sentence, explain what an AI agent is."
```

**Expected behavior:** the application prints a model-generated text response.
The exact wording varies. Without a deployed model, appropriate permissions, or
a compatible Azure subscription, this call will not succeed.

With no prompt argument, `app.py` sends a short default connectivity prompt.
The script sets `max_tokens` to 1024. It is intentionally minimal: it does not
implement retries, structured logging, streaming, conversation history, or
production-grade error handling.

## Step 3: Use Claude Code with the repository

Install Claude Code using its
[official installation instructions](https://code.claude.com/docs/en/setup),
then confirm `claude --version` works. In PowerShell, configure the current
session with your actual Foundry resource and **deployed** model name:

```powershell
az login
$env:CLAUDE_CODE_USE_FOUNDRY = "1"
$env:ANTHROPIC_FOUNDRY_RESOURCE = "your-foundry-resource"
$env:ANTHROPIC_MODEL = "your-claude-deployment"
claude --model $env:ANTHROPIC_MODEL
```

These variables apply to the current terminal session. In Claude Code, use
`/status` to inspect the provider and model settings. Follow the
[Claude Code on Foundry guide](https://code.claude.com/docs/en/microsoft-foundry)
for authentication, supported model mappings, and troubleshooting.

Avoid setting `ANTHROPIC_FOUNDRY_RESOURCE` and
`ANTHROPIC_FOUNDRY_BASE_URL` simultaneously. Do not copy API keys or bearer
tokens into the repository. Azure CLI sign-in and the `.env` file used by
`app.py` are separate from Claude Code's environment variables.

## Suggested demonstration

This is a walkthrough to perform **after** a Claude deployment is available; it
is not a record of an already successful run.

1. **Explain the architecture.** Show the two clients, Foundry, the deployed
   model, and the role of Entra ID.
2. **Run the Python prompt.** Execute the command above and discuss the
   response, token limit, and absence of an API key in source control.
3. **Open Claude Code in this repository.** Verify `/status`, then ask:
   `Explain app.py and identify what would be needed for production use.`
4. **Try a bounded coding task.** On a separate Git branch, ask Claude Code to
   propose a small improvement. Review requested permissions and the resulting
   diff before accepting changes.
5. **Discuss trade-offs.** Cover model choice, cost, data handling, prompt
   quality, access control, and how to measure output quality.

Example evaluation prompts for a future, human-reviewed test set:

| Test | Prompt or condition | What to check |
| --- | --- | --- |
| Connectivity | Ask for a one-sentence definition of an AI agent. | A relevant text response is returned. |
| Language | Ask the same question in French. | The response is in French and addresses the question. |
| Ambiguity | Ask an underspecified question. | The response identifies assumptions or asks for context. |
| Missing deployment | Set an invalid deployment name. | The failure is visible; no success is claimed. |
| Access control | Invoke without the required role. | Access is denied and the permission issue can be investigated. |

These are **proposed manual checks**, not automated tests or measured results.
Use synthetic or approved content when demonstrating, and review all generated
code and commands before running or committing them.

## Troubleshooting

| Symptom | Checks |
| --- | --- |
| Claude cannot be deployed | Check subscription eligibility, Marketplace policy, permissions, model availability, and quota. A catalog entry is not a deployment. |
| Authentication fails | Run `az login`, verify the active account and tenant, and check the Foundry resource's data-plane role assignments. |
| Model or deployment not found | Verify the resource name, deployment name, and deployment status in Foundry. |
| Claude Code uses the wrong provider | Check environment variables in the terminal launching Claude Code and inspect `/status`. |
| Rate limit or quota error | Review model quotas and capacity in Foundry before retrying. |

Errors can have multiple causes; use the actual Azure error message and the
official troubleshooting guides rather than assuming a specific cause.

## Security and cost

- Never commit `.env`, access tokens, API keys, or customer data.
- Review changes and terminal commands before allowing an agent to execute
  them. Use a separate branch for experiments.
- Model requests and related Azure services can incur charges. A token limit
  or quota is not a spending cap.
- Check the provider's current data handling, regional processing, retention,
  and organizational policies before sending sensitive information.

## Further reading

- [Deploy and use Claude models in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude)
- [Configure Claude Code for Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/configure-claude-code)
- [Claude Code on Microsoft Foundry](https://code.claude.com/docs/en/microsoft-foundry)
- [Azure Identity: DefaultAzureCredential](https://learn.microsoft.com/en-us/python/api/azure-identity/azure.identity.defaultazurecredential)

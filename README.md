# Foundry computer-use agent

A local, interactive browser agent powered by a computer-use-capable model in
Microsoft Foundry. It sends screenshots to the model and executes proposed
browser actions only after you approve each batch.

## Setup

Requires Python 3.10+, a graphical desktop, an Azure Foundry project, and a
deployed model that supports the GA `computer` tool. See
[Microsoft's computer-use guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/computer-use)
for model availability, project permissions, and regional support.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
az login
export FOUNDRY_PROJECT_ENDPOINT="https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT"
export FOUNDRY_MODEL_NAME="YOUR-DEPLOYMENT-NAME"
python agent.py "https://example.com" "Describe this page"
```

The endpoint is the **project** endpoint from Foundry, and the model name is
the deployment name, not necessarily the model's base name. Authentication uses
`DefaultAzureCredential`; alternatives to `az login` are supported by Azure.

Review the visible browser and proposed actions in the terminal, then enter
`y` to approve a batch. Anything else stops the run, including batches with
Foundry safety warnings. The agent stops after 20 computer-use rounds. This
example controls one browser tab, not the host desktop.

## Safety

Run in a disposable, isolated VM or container with a graphical display and
restricted network access. The temporary browser profile is not a security
boundary: pages can contain prompt injection or access network resources.
Never use sensitive accounts or data, and review actions before approval,
especially submissions, purchases, and destructive operations. Screenshots,
page content, and the task are sent to Foundry; do not expose secrets. Downloads
are disabled, and the browser profile is discarded when the process exits.
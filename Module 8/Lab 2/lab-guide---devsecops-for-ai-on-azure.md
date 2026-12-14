# Lab Guide: DevSecOps for AI on Azure

**(Secrets, Versioning, Audit Trails)**

A concise, hands-on operational guide to securing LLM delivery pipelines using native Azure infrastructure and Git-driven versioning.

---

## 1. Lab Overview & Zero-License Architecture

This lab connects three pre-provisioned Azure resources residing within an assigned Resource Group. No additional resource groups, standalone workspaces, or enterprise seat licenses (such as Microsoft Purview, Microsoft Fabric, or Microsoft Copilot Studio) are required.

The architecture implements a secure runtime lifecycle: runtime credentials are dynamically resolved via Azure Entra-ID and Key Vault, version-controlled prompts drive pinned LLM inference in Azure AI Foundry, and unified telemetry streams to a centralized Log Analytics Workspace.

```text
[Git: prompt_v1.json] --> [app.py] (1. Fetches Secret) --> [Existing Key Vault]
                             |                                      |
                             | (2. Pinned Model Call)        (AuditEvent Logs)
                             v                                      |
                    [Existing AI Foundry] --- (RequestResponse) ---> [Existing Log Analytics]
```

---

## 2. Prerequisites & Included Artifacts

### Required Environment & Tooling

* **Pre-Provisioned Azure Resource Group:** Includes Azure Key Vault, Azure AI Foundry (with a model deployment such as `gpt-5.4-mini`), and a Log Analytics Workspace.
* **Local Workstation Tools:** Python 3.10+, Azure CLI (`az login`), and Git.

### Artifact Bundle (`devsecops_ai_azure_artifacts.zip`)

| Artifact File | Description | Purpose in Pipeline |
| :--- | :--- | :--- |
| `prompt_v1.json` | JSON prompt template (v1.0.0) | Tracks initial system/user instructions with pinned version metadata. |
| `prompt_v2.json` | Updated prompt template (v2.0.0) | Used in rollout verification to validate parameter and prompt audit trails. |
| `app.py` | Minimal Python pipeline | Authenticates to Key Vault, loads prompts, and calls AI Foundry securely. |
| `requirements.txt` | Package dependencies | Pinning `azure-identity`, `azure-keyvault-secrets`, and `openai`. |
| `audit_queries.kql` | Azure Monitor KQL queries | Correlates Key Vault `SecretGet` events with model execution traces. |
| `README.md` | Deployment runbook | Setup notes and local environment parameters. |

---

## 3. Step-by-Step Connected Lab Procedure

### Step 1: Verify Your Existing Connected Resources

1. Sign in to the Azure Portal and open your pre-assigned Resource Group.
2. Confirm the presence of three active resources:
   * Azure Key Vault (Access control configured for Azure RBAC).
   * Azure AI Foundry / OpenAI Service (with a deployed model, e.g., `gpt-5.4-mini`).
   * Log Analytics Workspace.

> **Why we perform this step:** Avoids subscription permission blocks, saves provisioning time, and keeps all three services inside the same subscription and region boundary for seamless log routing.

---

### Step 2: Store AI Credentials in Existing Key Vault (Secrets Handling)

1. In the Azure Portal, open the Key Vault and navigate to **Access Control (IAM)**.
2. Verify that your identity (or service identity) possesses the **Key Vault Secrets User** or **Key Vault Secrets Officer** role.
3. Under **Objects**, select **Secrets** and click **Generate/Import**.
4. Create the following two secrets using values from your AI Foundry deployment:
   * **Name:** `aoai-endpoint` | **Value:** Your AI Foundry resource target URL (`https://azurefabricacademyfoundry.services.ai.azure.com/`).
   * **Name:** `aoai-api-key` | **Value:** Your AI Foundry authentication key (`5cn18SsNzalZ4cfnCHZALWMQyWxpOOlJj70ThLuXtskQ5lKaE5yoJQQJ99CLACYeBjFXJ3w3AAAAACOG4gM4`).

> **Why we perform this step:** Eliminates plaintext secrets in `.env` files and Git commits while enforcing Entra ID RBAC every time your code reads a key.

---

### Step 3: Lock Model Version and Use Versioned Prompt Artifacts (Versioning)

1. Open Azure AI Foundry and go to **Deployments**.
2. Select your deployed model (e.g., `gpt-5.4-mini`) and click **Edit**.
3. Under **Model version**, select an explicit release version rather than Auto-update to default. Save the deployment (**Opt out of automatic model version upgrades** in the dropdown).
4. Open the artifact repository locally and review `prompt_v1.json`.
5. Ensure `prompt_v1.json` is committed to your local Git branch.

Open Command Prompt/Terminal in Virtual Machine:

```cmd
cd devsecops_ai_azure_artifacts
if exist README.md move README.md README.local.bak
git init
git status
```

```bash
git config user.name "Your GitHub Username"
git config user.email "your-email@example.com"
git add prompt_v1.json
git commit -m "Pin prompt_v1.json (v1.0.0) for DevSecOps lab"
git branch -M main
git remote add origin <Github Repository URL>
git pull origin main --allow-unrelated-histories --no-edit
git push -u origin main
```

> **Why we perform this step:** Prevents silent model weight updates or unreviewed prompt edits from altering production outputs unexpectedly.

---

### Step 4: Wire Key Vault and AI Foundry into the Existing Log Analytics Workspace (Audit Trails)

1. Open the Key Vault resource in the Azure Portal:
   * Navigate to **Monitoring > Diagnostic settings > Add diagnostic setting**.
   * Under **Logs**, check **Audit**.
   * Under **Destination details**, select **Send to Log Analytics workspace** and target your pre-provisioned workspace.
   * Give Diagnostic setting name: `ds-academy`. Save the setting.
2. Open the Azure AI Foundry (Azure OpenAI) resource:
   * Navigate to **Monitoring > Diagnostic settings > Add diagnostic setting**.
   * Under **Logs**, check **Audit** and **RequestResponse**.
   * Under **Destination details**, select the exact same Log Analytics Workspace.
   * Give Diagnostic setting name: `ds-foundry-academy`. Save the setting.

> **Why we perform this step:** Connects secret retrieval (`SecretGet`) directly to model inference (`ChatCompletions_Create`) in a single chronological audit sink.

---

### Step 5: Run the Connected Python Pipeline

1. Open your terminal in the extracted artifact directory.
2. Authenticate using the Azure CLI:

   ```bash
   az login
   ```
3. Install dependencies and set the Key Vault environment variable:

   ```bash
   pip install -r requirements.txt
   export KEY_VAULT_NAME="<your-existing-key-vault-name>"
   ```
4. Review and execute `app.py` from artefacts: Run the script:

   ```bash
   python app.py
   ```

> **Why we perform this step:** Proves end-to-end connectivity across all components—Entra ID authenticates to Key Vault, Key Vault supplies Foundry credentials in memory, and Foundry executes the pinned prompt/model pair with version metadata.

---

### Step 6: Verify the Unified Audit Trail & Test Version Rollout

1. Wait approximately 3 minutes for ingestion latency to clear.
2. Navigate to your **Log Analytics Workspace > Logs > Switch to KQL mode** in the Azure Portal.
3. Run the correlation query from `audit_queries.kql` file from artefacts.
4. Confirm that the `SecretGet` entries directly precede the model invocation events.
5. In `app.py`, update line 12 from the file, the config loader to read `prompt_v2.json` and execute the pipeline again. Run the KQL query to verify that the subsequent calls correlate with the updated prompt iteration.

> **Why we perform this step:** Confirms that secret access, prompt/model versioning, and audit logging are fully connected, traceable, and auditable.
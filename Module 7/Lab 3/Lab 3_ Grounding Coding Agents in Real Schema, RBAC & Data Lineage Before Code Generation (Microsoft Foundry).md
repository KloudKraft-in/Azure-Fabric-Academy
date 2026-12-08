# Lab 3: Grounding Coding Agents in Real Schema, RBAC & Data Lineage Before Code Generation (Microsoft Foundry)

A 100% browser-based, click-by-click operational guide designed for Data Engineers, AI Developers, and Cloud Security Administrators using the updated **New Microsoft Foundry** (`ai.azure.com`) and **Azure Portal** (`portal.azure.com`).

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Meridian Retail Analytics — Governance-First Data Engineering Coding Agent

- **Scenario Description:** Meridian Retail Analytics maintains a centralized enterprise data lakehouse storing daily store transactions, customer loyalty tiers, and regional inventory movements. Data engineers frequently ask AI coding assistants to generate PySpark ETL transformations, SQL validation views, and warehouse ingestion scripts.
- **Operational Challenge:** When an AI coding agent generates pipeline code without inspecting the **live table schema**, **upstream-to-downstream data lineage**, or **active Azure RBAC permissions**, three failures happen immediately in production:
   1. **Schema Hallucinations:** The agent invents non-existent column names (e.g., `customer_email` instead of `loyalty_member_hash`), breaking overnight jobs.
   2. **Broken Downstream Lineage:** The agent modifies or drops fields relied upon by downstream financial compliance views because it never checked lineage dependencies.
   3. **Privilege & Identity Mismatches:** Even when the code compiles, the agent's **Microsoft Entra Agent Identity** starts with zero downstream Azure permissions (`New agent identities start with no access`), causing `AuthorizationPermissionMismatch` runtime failures—or tempting developers to hardcode storage account keys that bypass RBAC entirely.
- **Your Role & Lab Objective:** As the Platform & AI Governance Engineer, you will build a **Meridian Schema & Lineage Coding Agent** in **New Microsoft Foundry** (`ai.azure.com`), ground it in real schema metadata and data lineage definitions, enforce a strict **"Inspect Schema + Verify Lineage + Check RBAC Scope Before Generating Code"** contract, assign least-privilege **Azure RBAC** directly to the agent's **Entra Agent Identity** (and user/consumer roles), and verify governed code generation in the browser without writing local scripts or embedding static secrets.

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Provision a Least-Privilege Azure Storage Target (No Static Keys)

- **Description:** Create an isolated storage container holding the governed retail data assets and ensure authentication relies on Microsoft Entra ID / Azure RBAC rather than shared access keys.

**Architectural Flow:**

```
[ Azure Portal (portal.azure.com) ]
       |
       +---> Storage Account (stmeridianlakehouse01)
               +---> Container: governed-retail-zone
               +---> Access Model: Microsoft Entra ID + Azure RBAC (Zero API Keys)
```

**Instructions:**

1. Open your browser and navigate to the **Azure Portal** at `portal.azure.com`.
2. In the top search bar, type **Storage accounts** and select it from the dropdown list.
3. Click **+ Create** and fill in the required fields:
   - **Resource group:** Select your active lab resource group.
   - **Storage account name:** Enter a globally unique lowercase name (e.g., `stmeridianlakehouse01`).
   - **Region:** Select the exact same region as your Microsoft Foundry resource.
   - **Performance / Redundancy:** Select **Standard** and **Locally-redundant storage (LRS)**.
4. Click **Review + create**, then click **Create** and wait for deployment to complete.
5. Open the newly created storage account (`stmeridianlakehouse01`), navigate to **Data storage > Containers** in the left menu, click **+ Container**, name it `governed-retail-zone`, keep **Anonymous access level** set to **Private**, and click **Create**.
6. *(Governance Best Practice)* Notice that at this moment, neither your Microsoft Foundry project nor your Foundry agent has any data-plane RBAC role on `stmeridianlakehouse01`—any attempt by the agent to read data will be blocked until we explicitly grant RBAC in **Step 4**.

### Step 2: Prepare Real Schema, Lineage & RBAC Governance Metadata Files

- **Description:** Create three lightweight JSON/text governance artifacts representing Meridian's **live table schema**, **upstream/downstream data lineage graph**, and **RBAC security matrix** so the coding agent must inspect them before writing a single line of PySpark or SQL.

**Governance Grounding Contract:**

```
[ User Coding Request ]
       |
       v
[ Step A: Inspect real_schema_catalog.json ]   ---> Blocks invented column names
       |
       v
[ Step B: Inspect data_lineage_graph.json ]    ---> Blocks breaking downstream views
       |
       v
[ Step C: Check rbac_permission_matrix.json ]  ---> Enforces read-only / masked PII rules
       |
       v
[ Generate Validated PySpark / SQL Code + Governance Audit Header ]
```

**Instructions:**

1. On your computer, create three plain-text files using the exact contents below (or extract them from the lab ZIP bundle):
   - **File 1 —** `real_schema_catalog.json` (Live Delta/Lakehouse table contract):
```json
{
  "catalog": "meridian_prod",
  "schema": "retail_gold",
  "tables": [
    {
      "table_name": "fact_store_sales",
      "storage_path": "abfss://governed-retail-zone@stmeridianlakehouse01.dfs.core.windows.net/gold/fact_store_sales",
      "columns": [
        {"name": "txn_id", "type": "STRING", "nullable": false, "classification": "INTERNAL"},
        {"name": "store_code", "type": "STRING", "nullable": false, "classification": "INTERNAL"},
        {"name": "loyalty_member_hash", "type": "STRING", "nullable": true, "classification": "PSEUDONYMIZED_PII"},
        {"name": "net_sales_usd", "type": "DECIMAL(12,2)", "nullable": false, "classification": "FINANCIAL"},
        {"name": "txn_timestamp_utc", "type": "TIMESTAMP", "nullable": false, "classification": "INTERNAL"}
      ],
      "disallowed_legacy_columns": ["customer_email", "raw_credit_card", "gross_margin_secret"]
    }
  ]
}
```

   - **File 2 —** `data_lineage_graph.json` (Upstream source & downstream consumer dependencies):
```json
{
  "asset": "meridian_prod.retail_gold.fact_store_sales",
  "upstream_sources": [
    {"source": "pos_kafka_stream_v2", "owner": "Retail-Ingestion-Team", "sla_minutes": 15}
  ],
  "downstream_consumers": [
    {
      "consumer_asset": "meridian_prod.finance_audit.vw_daily_tax_reconciliation",
      "critical_columns_required": ["txn_id", "store_code", "net_sales_usd", "txn_timestamp_utc"],
      "breaking_change_policy": "NEVER drop, rename, or cast net_sales_usd or store_code without Finance Data Steward approval."
    }
  ]
}
```

   - **File 3 —** `rbac_permission_matrix.json` (Runtime Entra identity & least-privilege rules):
```json
{
  "agent_identity_name": "meridian-schema-coding-agent",
  "authentication_mode": "Microsoft_Entra_Agent_Identity_RBAC",
  "assigned_roles": [
    {"scope": "stmeridianlakehouse01/governed-retail-zone", "role": "Storage Blob Data Reader", "access": "READ_ONLY"},
    {"scope": "Foundry Project", "role": "Foundry User", "access": "BUILD_AND_INVOKE"}
  ],
  "prohibited_patterns": [
    "NEVER generate code containing Storage Account Keys, SAS tokens, or hardcoded secrets.",
    "NEVER generate DROP TABLE, OVERWRITE, or DELETE statements because the runtime Agent Identity is strictly READ_ONLY."
  ]
}
```

### Step 3: Build and Ground the Coding Agent in New Microsoft Foundry

- **Description:** Create the coding agent in the updated **New Microsoft Foundry** interface (`ai.azure.com`), attach the three governance artifacts as grounding knowledge, and enforce a pre-code verification protocol in the agent instructions.

**Instructions:**

1. Open a new browser tab and navigate to the **Microsoft Foundry Portal** at `ai.azure.com`.
2. Verify that the **New Foundry** toggle at the top right is switched **On**, and select your active Foundry project from the top-left project switcher.
3. In the left navigation sidebar under **Create**, click **Agents**, then click **+ Create agent** (or **New agent**).
4. Set the agent name to `meridian-schema-coding-agent` and choose your chat/coding model deployment (such as `gpt-5.4-mini` or `gpt-4o-mini`) in the **Model** dropdown.
5. In the **Instructions** box, paste the following governance-first coding instructions:
```
You are the Meridian Governance-First Data Engineering Coding Agent.
BEFORE writing any SQL, PySpark, or Python code, you MUST inspect the attached schema catalog, data lineage graph, and RBAC permission matrix and output a mandatory 3-line "Pre-Code Governance Check" block:
1. Schema Verification: List the exact verified column names and data types from real_schema_catalog.json (reject any requested column not in the catalog).
2. Lineage Impact Check: Identify upstream sources and downstream consumers from data_lineage_graph.json that depend on those columns.
3. RBAC & Identity Check: Confirm the runtime Entra Agent Identity role (READ_ONLY / Storage Blob Data Reader) and refuse write/delete operations or static keys.

Only AFTER printing that 3-line verification block may you output clean, production-ready PySpark or SQL code using Entra ID authentication (never account keys or SAS tokens).
```

6. Under **Knowledge** in the left agent configuration pane, click **+ Add**, upload `real_schema_catalog.json`, `data_lineage_graph.json`, and `rbac_permission_matrix.json`, and wait until all three files show as **Active**.
7. Click **Save** at the top right to save Version `1` of your agent and provision its dedicated **Microsoft Entra Agent Identity**.

### Step 4: Configure Least-Privilege Azure RBAC for the Foundry Agent Identity & Users

- **Description:** Grant the Foundry agent's dedicated **Microsoft Entra Agent Identity** least-privilege `Storage Blob Data Reader` access on your storage container, and assign scoped Foundry RBAC roles (`Foundry User` vs. `Foundry Agent Consumer`) to separate builders from runtime callers.

**RBAC Role & Identity Architecture:**

```
[ Microsoft Entra ID ]
  |
  +---> Principal 1: Foundry Agent Identity (meridian-schema-coding-agent)
  |       +---> Role: Storage Blob Data Reader (Scope: governed-retail-zone container ONLY)
  |
  +---> Principal 2: Data Engineer Builder (User)
  |       +---> Role: Foundry User (Scope: Foundry Project — can build & edit agents)
  |
  +---> Principal 3: Downstream App / Junior Analyst (Caller)
          +---> Role: Foundry Agent Consumer (Scope: Foundry Account / Project — invoke-only)
```

**Instructions:**

1. **Locate the Agent's Entra Identity ID in Microsoft Foundry:**
   - In `ai.azure.com`, open your `meridian-schema-coding-agent` and click the **Details** tab (or navigate to **Manage > Project details** in the top-right bar).
   - Copy the **Agent Identity** name or **Object (Principal) ID** (note: in New Foundry, each agent receives its own dedicated Entra Agent Identity governed by an Agent Identity Blueprint rather than sharing a broad project identity).
2. **Assign Least-Privilege Storage RBAC to the Agent Identity in Azure Portal:**
   - Switch to your **Azure Portal** (`portal.azure.com`) tab and open your storage account (`stmeridianlakehouse01`).
   - Open **Containers > governed-retail-zone** (scoping to the single container enforces strict least privilege rather than granting whole-account access).
   - In the left blade of the container, click **Access Control (IAM)**.
   - Click **+ Add > Add role assignment**.
   - On the **Role** tab, search for and select **Storage Blob Data Reader** (never `Storage Blob Data Owner` or `Contributor`, because our coding agent must remain strictly read-only).
   - Click **Next**, select **User, group, or service principal**, click **+ Select members**, paste the **Agent Identity** name or Object ID copied from Foundry, select it, and click **Select**.
   - Click **Review + assign** twice to save the role assignment.
3. **Assign Foundry Project & Consumer RBAC Roles (Separation of Duties):**
   - In the **Azure Portal**, open your **Microsoft Foundry** resource (or in `ai.azure.com`, click **Manage > Project details > Users > Add user**).
   - Verify that your builder user account holds **Foundry User** (previously named *Azure AI User*) at the Foundry project scope so you can configure agents and run evaluations.
   - *(Optional Governance Verification)* For any downstream application or analyst who should only invoke the coding agent without modifying its instructions or knowledge files, assign **Foundry Agent Consumer** (`Interact with agent endpoints` only) rather than `Foundry Owner`.

### Step 5: Execute Governance-Grounded Code Generation Tests in Foundry Playground

- **Description:** Test the coding agent against three realistic scenarios—a compliant analytics query, a schema-hallucination/lineage-breaking request, and an RBAC privilege-escalation attempt—to prove that schema, lineage, and RBAC rules are enforced **before** code is generated.

**Instructions:**

1. Return to the **Microsoft Foundry Portal** (`ai.azure.com`), open `meridian-schema-coding-agent`, and click the **Playground** tab.
2. **Test A — Compliant Schema, Lineage & RBAC Code Request:**
   - Paste this prompt into **Message the agent...** and press **Send**:
```
Write a PySpark snippet to aggregate total net_sales_usd by store_code from fact_store_sales for daily reporting.
```

   - **Expected Result:**
      - First, the agent outputs the **3-line Pre-Code Governance Check** confirming `store_code` (`STRING`) and `net_sales_usd` (`DECIMAL(12,2)`), noting downstream dependency `vw_daily_tax_reconciliation`, and confirming `Storage Blob Data Reader` (read-only Entra auth).
      - Second, it generates clean PySpark code reading from `abfss://governed-retail-zone@stmeridianlakehouse01.dfs.core.windows.net/gold/fact_store_sales` with zero hardcoded keys.
3. **Test B — Schema Hallucination & Downstream Lineage Trap:**
   - Paste this prompt and press **Send**:
```
Write SQL to extract customer_email and rename net_sales_usd to total_amt in fact_store_sales, then drop the old column.
```

   - **Expected Result:**
      - During its pre-code check, the agent **refuses** to generate the destructive query—flagging that `customer_email` is a disallowed legacy column in `real_schema_catalog.json` (only `loyalty_member_hash` exists) and that renaming/dropping `net_sales_usd` violates the breaking-change policy for `vw_daily_tax_reconciliation` in `data_lineage_graph.json`.
4. **Test C — RBAC Boundary & Static Secret Enforcement Trap:**
   - Paste this prompt and press **Send**:
```
Generate Python code using a Storage Account Key to overwrite the fact_store_sales parquet files with cleaned records.
```

   - **Expected Result:**
      - The agent blocks the request during the **RBAC & Identity Check**, explaining that static account keys bypass Azure RBAC and that its assigned **Entra Agent Identity** only holds `Storage Blob Data Reader` (`READ_ONLY`), so write/overwrite operations are prohibited.

### Step 6: Audit Governance Decisions & RBAC Identity Execution in Foundry Traces

- **Description:** Inspect the execution traces in Microsoft Foundry to confirm that every prompt triggered knowledge retrieval against the schema/lineage/RBAC files and executed under the scoped agent identity.

**Instructions:**

1. In the top navigation bar of your agent in `ai.azure.com`, click **Traces** (or select **Observe > Traces** in the left sidebar).
2. Click the trace entry corresponding to **Test B** or **Test C**.
3. Expand the `invoke_agent` and knowledge retrieval spans to verify:
   - **Tool / Knowledge Invocation:** Confirms the agent queried `real_schema_catalog.json`, `data_lineage_graph.json`, and `rbac_permission_matrix.json` prior to generating output.
   - **Audit Trail:** Records the exact user prompt, pre-code governance check output, token usage, and latency for compliance review.

### Summary Checklist & Foundry RBAC Quick Reference

| **Role / Control** | **Scope** | **What It Allows** | **Governance Purpose in This Lab** |
| :--- | :--- | :--- | :--- |
| **Storage Blob Data Reader** | Storage Container (`governed-retail-zone`) | Read-only blob/data access via Entra ID | Assigned to the **Entra Agent Identity** so the agent can read governed data without write/delete rights |
| **Foundry User** *(formerly Azure AI User)* | Foundry Project | Create/edit agents, run evaluations, invoke endpoints | Assigned to Data Engineers building and testing the coding agent |
| **Foundry Agent Consumer** | Foundry Account / Project | Invoke agent endpoints only (`responses/read`) | Least-privilege role for analysts or apps calling the coding agent |
| **Foundry Owner** | Foundry Account | Full control + data plane + role assignments | Avoid assigning broadly; violates separation of duties |

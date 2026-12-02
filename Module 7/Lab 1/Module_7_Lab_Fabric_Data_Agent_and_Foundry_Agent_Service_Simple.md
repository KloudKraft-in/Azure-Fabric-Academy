**Module 7 (Fabric Track): Governed Analyst Assistant**

**Create a Fabric Data Agent over a Semantic Model + Lakehouse & Connect It Back into Microsoft Foundry Agent Service as a Tool**

Capacity: Fabric F2 (Pay-As-You-Go)  |  Model: gpt-5.4-mini  |  Config: .env (python-dotenv)  |  Integration: Foundry + Fabric Data Agent + Module 3 RAG

**Business Scenario & Case Study**

Contoso Global Financial Services is deploying a Governed Analyst Assistant that orchestrates two distinct enterprise roles - Retrieval and Compliance Validation - to audit corporate expense claims against internal finance policies. Depending on where the underlying data lives, the organization needs the flexibility to deploy capabilities either as a raw Microsoft Foundry Agent or wrapped as a standalone, OneLake-grounded Microsoft Fabric Data Agent.

**Structured Enterprise Data:** Structured expense claim transactions live inside a Microsoft Fabric Lakehouse and Power BI Semantic Model governed by Fabric IQ ontology rules.

**Unstructured Policy RAG (Module 3 Pairing):** Unstructured corporate policy rules (e.g., $75 daily meal cap and $150 client entertainment pre-approval requirement) live in the Module 3 RAG pipeline (company_policy.pdf + ChromaDB), exposed as a callable FunctionTool.

**Unified Foundry + Fabric Architecture:** No standalone local-only agent is used. Instead, Microsoft Foundry Agent Service serves as the shared agentic foundation, invoking the published Fabric Data Agent via FabricTool alongside the Module 3 Policy RAG tool, then handing off to a Validation Agent with Human-in-the-Loop (HITL) escalation.

> Trainer Note: This lab pairs directly with Module 3's RAG pipeline (Lab 2: rag_pipeline.py + company_policy.pdf + ChromaDB) as a callable tool. All environment configuration uses a standard .env file via python-dotenv rather than PowerShell $env: variables.

**Project Goal**

After completing this hands-on lab, you will be able to:

* Apply agentic fundamentals, calibrated autonomy, and core patterns (planning, reflection, routing, tool use, and thread memory).  
* Configure a clean .env-driven Python workspace integrating Module 3's RAG pipeline as a callable tool without PowerShell $env: dependencies.  
* Provision a budget-friendly Microsoft Fabric F2 capacity, load structured expense data into an OneLake Lakehouse, and publish a Power BI Semantic Model enriched with Fabric IQ semantic/ontology definitions.  
* Build, test, publish, and Git/ALM-version a Fabric Data Agent grounded on both a Lakehouse and a Semantic Model.  
* Connect the published Fabric Data Agent back into Microsoft Foundry Agent Service as a FabricTool and orchestrate Retrieval + Validation multi-agent roles with HITL review and failure handling.  
* Evaluate agent quality, groundedness, safety, and usefulness using an automated evaluation harness and execute cost-control teardown by pausing F2 capacity.

**Topics Covered - Strict TOC Alignment Matrix**

| Curriculum TOC Topic | Covered In | Hands-On Implementation |
| :---- | :---- | :---- |
| Agentic fundamentals and calibrated autonomy | Phase 3 & Phase 4 (Steps 12, 17) | Read-only Fabric boundaries; auto-approve compliant claims vs. mandatory human escalation on policy breaches. |
| Patterns: planning, reflection, routing, tool use, memory | Phase 4 (Steps 15-16) | Foundry Retrieval Agent plans & routes between FabricTool and Module 3 RAG tool; Validation Agent reflects; persistent Foundry Thread preserves memory. |
| Building agents with Microsoft Foundry Agent Service - the shared foundation both platforms build on | Phase 1 & Phase 4 (Steps 4-5, 14-16) | AIProjectClient + gpt-5.4-mini + .env configuration creating governed Retrieval and Validation agents in Microsoft Foundry. |
| Fabric Data Agent: how Fabric wraps Foundry Agent Service into a standalone, OneLake/semantic-model-grounded, ALM- and Git-versioned artifact | Phase 3 (Steps 10-13) | FinanceComplianceDataAgent grounded on CorporateFinanceLH + CorporateFinanceSM, published and version-controlled via Fabric Git/ALM. |
| Fabric IQ: the shared semantic/ontology layer available to agents built on either platform | Phase 2 & Phase 3 (Steps 9, 11) | Shared business definitions, synonyms, and verified DAX measures in Fabric IQ / Semantic Model consumed by both Fabric and Foundry agents. |
| Multi-agent orchestration, human-in-the-loop review, failure handling | Phase 4 (Steps 16-18) | Retrieval -> Validation two-agent handoff, interactive HITL compliance escalation gate, and fail-safe exception handling. |
| Evaluating agent quality, safety, and usefulness | Phase 5 (Steps 19-20) | Automated evaluate_agent.py harness testing groundedness, prompt-injection defense, out-of-scope refusal, and JSON scorecard output. |

**Budget & Cost-Control Architecture (Same Low-Cost Logic)**

| Component | SKU / Pricing Tier | Cost-Control Strategy | Est. 2-Hr Lab Cost |
| :---- | :---- | :---- | :---- |
| Microsoft Fabric Capacity | F2 Pay-As-You-Go (Required for Fabric Data Agents) | Smallest paid SKU supporting Fabric Data Agents (~$0.36/hr). Pause immediately in Step 20. | ~$0.72 |
| Azure AI Foundry LLM | Existing project (kraft-agentic-ai) + gpt-5.4-mini PAYG | Reuses existing resource group & serverless pay-as-you-go tokens. Zero PTU reservation. | < $0.15 |
| Policy Vector Store | Local ChromaDB (Module 3 Artifact) | Runs locally on disk (chroma_db/). Eliminates Azure AI Search hosting charges. | $0.00 |
| Fabric Git / ALM Repo | Azure DevOps Free Tier or GitHub Free | Standard workspace Git sync for Data Agent artifact versioning. | $0.00 |

**Prerequisites & Lab Artifact Inventory**

* Active Azure subscription with permission to create/pause a Microsoft Fabric F2 capacity and access the existing Azure AI Foundry project (gpt-5.4-mini deployed).  
* Microsoft Fabric Tenant Admin toggles enabled: Fabric Data Agent, Copilot/Azure OpenAI powered features, Cross-geo processing/storing for AI, and Power BI Semantic Model XMLA read/write.  
* Local workstation with Python 3.10+, VS Code, Azure CLI (az login), and the provided Module_4_Fabric_Foundry_Artifacts.zip package containing: .env.example, requirements.txt, company_policy.pdf, corporate_expenses_2026.csv, rag_pipeline.py, foundry_fabric_orchestrator.py, and evaluate_agent.py.

**End-to-End Integration Architecture**

```text
USER / COMPLIANCE ANALYST QUERY
                                     |
                                     v
     +---------------------------------------------------------------+
     |       MICROSOFT FOUNDRY AGENT SERVICE (Shared Foundation)     |
     |             Model: gpt-5.4-mini  |  Config: .env              |
     |                                                               |
     |  [Role 1: Retrieval Agent]  --(Planning, Routing, Memory)--+  |
     |     |                                                      |  |
     |     +--> Tool A: FabricTool (Connected Resource)           |  |
     |     |       +--> Published Microsoft Fabric Data Agent     |  |
     |     |              +-- Fabric IQ (Shared Ontology/Metrics) |  |
     |     |              +-- Power BI Semantic Model (NL2DAX)    |  |
     |     |              +-- OneLake Lakehouse Delta (NL2SQL)    |  |
     |     |              +-- ALM & Git Versioned Artifact (F2)   |  |
     |     |                                                      |  |
     |     +--> Tool B: FunctionTool (Module 3 Policy RAG)        |  |
     |             +--> rag_pipeline.py + ChromaDB + Policy PDF   |  |
     |                                                            v  |
     |  [Role 2: Validation Agent] <--(Reflection & Policy Audit)----+
     +-------------------------------+-------------------------------+
                                     |
                                     v
            CALIBRATED AUTONOMY & HUMAN-IN-THE-LOOP (HITL) GATE
         (Auto-Approve Compliant  |  Escalate Breaches  |  Fail-Safe)
                                     |
                                     v
          EVALUATION HARNESS (Quality, Safety, Usefulness Scorecard)
```

**PHASE 1: Environment Setup, .env Configuration & Module 3 RAG Tool**

Preserves Phase 1 local setup & Module 3 RAG logic - converted strictly to .env (no $env: commands).

**Step 1: Open VS Code & Prepare the Lab Workspace Directory**

**Objective:**

Sets up the day4_foundry_fabric project folder and places all starter scripts, data files, and policy documents in one place so relative file paths work reliably across the lab.

**Execution**

1. Launch VS Code and open an integrated PowerShell terminal (Terminal -> New Terminal).

2. Create and enter the project folder named day4_foundry_fabric, then extract the provided Artifacts folder contents directly into this directory.

3. Verify files: confirm .env.example, requirements.txt, company_policy.pdf, corporate_expenses_2026.csv, rag_pipeline.py, foundry_fabric_orchestrator.py, and evaluate_agent.py are present.

```powershell
mkdir day4_foundry_fabric
cd day4_foundry_fabric
```

**Explanation**

Keeping all Module 3 and Module 4 artifacts inside a single clean project directory guarantees consistent relative paths for ChromaDB, the policy PDF, and the .env configuration loader.

**Expected Outcome**

VS Code opens with the day4_foundry_fabric workspace containing all seven lab artifacts.

**Step 2: Create and Activate the Python Virtual Environment**

**Objective:**

Creates an isolated venv environment so lab packages do not conflict with system-wide Python installations.

**Execution**

1. Create an isolated Python virtual environment named venv inside day4_foundry_fabric.

2. Activate the virtual environment in PowerShell.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Explanation**

A dedicated virtual environment isolates the Azure AI Projects SDK, Azure AI Agents SDK, and ChromaDB dependencies from system-wide Python packages.

**Expected Outcome**

Your terminal prompt displays the (venv) prefix.

**Step 3: Install Required Python Dependencies**

**Objective:**

Installs the SDKs and libraries needed for .env loading, local ChromaDB vector search, and Microsoft Foundry Agent Service.

**Execution**

1. Install all pinned libraries from requirements.txt, including python-dotenv for .env support, chromadb and pypdf for Module 3 RAG, and azure-ai-projects / azure-ai-agents for Microsoft Foundry Agent Service.

2. Verify python-dotenv and azure-ai-projects installed without conflicts.

```powershell
pip install -r requirements.txt
```

**Explanation**

Adding python-dotenv eliminates fragile terminal-session $env: commands and ensures identical environment loading across rag_pipeline.py, foundry_fabric_orchestrator.py, and evaluate_agent.py.

**Expected Outcome**

pip completes installation cleanly with no dependency errors.

**Step 4: Create and Configure the .env File (Replaces $env:)**

**Objective:**

Stores endpoints, model names, policy thresholds, and connection IDs in a .env file (and excludes it via .gitignore) so configuration stays consistent across runs without retyping shell variables.

**Execution**

1. Copy .env.example to .env in the root of day4_foundry_fabric.

2. Open .env in VS Code and confirm your Phase 1 Azure AI Foundry endpoint and gpt-5.4-mini deployment name (leave PROJECT_ENDPOINT and FABRIC_CONNECTION_ID as placeholders until Step 11).

3. Add .env to a .gitignore file so credentials and endpoints are never committed to source control.

```powershell
Copy-Item .env.example .env

# Contents of .env (Phase 1 values active; Phase 4 values populated in Step 14):
AZURE_AI_FOUNDRY_ENDPOINT=https://kraft-agentic-ai.services.ai.azure.com/openai/v1
MODEL_DEPLOYMENT_NAME=gpt-5.4-mini
CHROMA_DB_PATH=chroma_db
POLICY_PDF_PATH=company_policy.pdf
PROJECT_ENDPOINT=https://<your-foundry-resource>.services.ai.azure.com/api/projects/<your-project>
FABRIC_CONNECTION_ID=<populated-in-step-11>
DAILY_MEAL_CAP_USD=75
CLIENT_ENTERTAINMENT_PREAPPROVAL_USD=150
```

**Explanation**

Using a .env file loaded via load_dotenv() is an enterprise best practice: it persists across terminal restarts, avoids polluting shell history with $env: commands, and cleanly separates configuration from code.

**Expected Outcome**

A populated .env file exists in the workspace root and is ignored by Git.

**Step 5: Authenticate to Azure & Validate Module 3 Policy RAG Tool**

**Objective:**

Signs you into Azure CLI and runs rag_pipeline.py to index company_policy.pdf into ChromaDB and verify that policy rules (such as the $75 daily meal cap and $150 client entertainment pre-approval rule) are retrieved accurately.

**Execution**

1. Authenticate your terminal session using Azure CLI (az login) with the account that has access to your Azure AI Foundry project and Microsoft Fabric tenant.

2. Run rag_pipeline.py to verify that company_policy.pdf indexes into local ChromaDB using .env settings and answers the default meal per diem query via gpt-5.4-mini.

```powershell
az loginpython rag_pipeline.py
```

**Explanation**

This preserves Module 3's exact four-section policy parsing and ChromaDB retrieval logic while upgrading it to load configuration from .env and expose query_company_policy(question: str) as a reusable callable tool for Foundry.

**Expected Outcome**

Terminal prints ChromaDB ready, retrieves Expense Reimbursement Policy - Section 4.5, and gpt-5.4-mini confirms the $75 daily meal cap.

**PHASE 2: Provision F2 Fabric Capacity, Lakehouse, Semantic Model & Fabric IQ**

Preserves Phase 2 data & semantic foundation on budget-friendly F2 capacity with zero $env: usage.

**Step 6: Create OneLake Lakehouse & Load Corporate Expense Claims**

**Objective:**

Creates CorporateFinanceLH and loads corporate_expenses_2026.csv into a structured expense_claims Delta table that can be queried via SQL.

**Execution**

1. Inside assigned_workspace, click + New item -> Lakehouse and name it CorporateFinanceLH.

2. In the Lakehouse Explorer, hover over Files -> click the ellipsis (...) -> Upload -> Upload files, and upload corporate_expenses_2026.csv from your Artifacts folder.

3. Right-click corporate_expenses_2026.csv under Files -> select Load to Tables -> New table.

4. Name the Delta table expense_claims, keep Use header for column names checked, and click Load.

5. Switch to the SQL analytics endpoint (New Spark SQL Query option on top) and confirm all 10 rows (CLM-1001 through CLM-1010) are queryable.

**Explanation**

Fabric Data Agents query structured Lakehouse Delta tables (NL2SQL) rather than raw unmanaged CSV files. Loading corporate_expenses_2026.csv into a Delta table exposes clean schema metadata for both SQL and Direct Lake semantic modeling.

**Expected Outcome**

Table dbo.expense_claims appears under Tables with 10 rows, including 4 Pending_Review claims that exceed corporate policy caps.

**Step 7: Create Power BI Semantic Model & Configure Fabric IQ Shared Ontology**

**Objective:**

Builds CorporateFinanceSM on top of expense_claims, defines shared DAX measures (TotalSpendUSD, PendingReviewCount, AvgDailyMealUSD), adds field descriptions, and generates a Fabric IQ ontology with business synonyms so both Fabric and Foundry agents interpret terms consistently.

**Execution**

1. From the CorporateFinanceLH Lakehouse ribbon, click New semantic model, name it CorporateFinanceSM, select the expense_claims table, and click Confirm.

2. Open CorporateFinanceSM in Model view and create three verified DAX measures so both Fabric Data Agents and Foundry Agents compute identical KPIs:

3. Add descriptions to key columns and measures

In the Data pane on the right, expand expense_claims and click each field below, typing its description into Properties -> Description:

**Category:** Expense category (such as Daily Meal-also mapped from meal spend or dining per diem; Client Entertainment-also mapped from client dinner or entertainment; Travel Airfare; or Hotel Lodging). Used to check the $75 daily meal cap and $150 client entertainment pre-approval rule.

**Status:** Current approval state of the expense claim (such as Pending_Review, also mapped from unapproved claims).

**AmountUSD:** Claimed expense amount in USD.

**TotalSpendUSD:** Total claimed amount in USD across expense claims.

**PendingReviewCount:** Count of expense claims currently in Pending_Review status.

**AvgDailyMealUSD:** Average claimed amount in USD for Daily Meal expenses.

4. On the Home ribbon of CorporateFinanceSM, click Generate Ontology (under Ontology) and confirm the generation prompt.

5. In the Explorer pane on the left, select expense_claims /default under Entity Types, then click View Entity Type details on the top ribbon.

6. In the Metadata section, click Edit. Paste a clear description covering the business purpose, policy rules ($75 daily meal cap and $150 client entertainment pre-approval), and value mappings (meal spend, dining per diem -> Daily Meal; client dinner, entertainment -> Client Entertainment; unapproved claims -> Pending_Review), add entity synonyms (expense claims, corporate expenses, expense transactions)

**Description:** Structured corporate expense claim records from OneLake used to audit employee spending and claim approval status against internal finance policies, including the $75 daily meal cap and $150 client entertainment pre-approval rule. Common terms and categories include expense claims, corporate expenses, meal spend or dining per diem (Daily Meal), client dinner or entertainment (Client Entertainment), and unapproved claims (Pending_Review).

7. Save the semantic model and verify Build permissions are granted to your developer account.

```dax
-- Verified DAX Measures in CorporateFinanceSM (Fabric IQ Governed Metrics)
TotalSpendUSD = SUM(expense_claims[AmountUSD])
PendingReviewCount = CALCULATE(COUNTROWS(expense_claims), expense_claims[Status] = "Pending_Review")
AvgDailyMealUSD = CALCULATE(AVERAGE(expense_claims[AmountUSD]), expense_claims[Category] = "Daily Meal")
```

**Explanation**

Fabric IQ provides the shared semantic and ontology layer across both Microsoft Fabric and Microsoft Foundry. Defining verified measures, column descriptions, and business synonyms once in the semantic layer prevents metric drift and dramatically improves NL2DAX accuracy.

**Expected Outcome**

CorporateFinanceSM is published in OneLake with three governed DAX measures and Fabric IQ ontology synonyms active.

**PHASE 3: Build, Govern & Version the Fabric Data Agent (ALM & Git)**

Wraps Foundry Agent Service into a standalone, OneLake/semantic-model-grounded, ALM- & Git-versioned artifact.

**Step 8: Provision the Fabric Data Agent over Lakehouse + Semantic Model**

**Objective:**

Creates FinanceComplianceDataAgent and connects both CorporateFinanceLH (for row-level claim details) and CorporateFinanceSM (for governed metrics) as grounded data sources.

**Execution**

1. In assigned_workspace, click + New item -> search for Fabric data agent (Data Agent) and name it FinanceComplianceDataAgent.

2. In the Explorer panel on the left, click + Data sources and select BOTH CorporateFinanceLH (check the expense_claims table) AND CorporateFinanceSM (the Power BI Semantic Model).

3. Click Add to attach both structured sources to the agent.

**Explanation**

Under the hood, a Fabric Data Agent wraps the Microsoft Foundry Agent Service into a managed Fabric artifact grounded directly on OneLake. Attaching both the Lakehouse (NL2SQL for row-level claim inspection) and the Semantic Model (NL2DAX for governed KPIs) lets the agent dynamically route to the optimal query engine.

**Expected Outcome**

Both CorporateFinanceLH (expense_claims) and CorporateFinanceSM appear as active grounded sources inside FinanceComplianceDataAgent.

**Step 9: Configure Fabric Data Agent Instructions, Ontology Alignment & Few-Shot Examples**

**Objective:**

Adds guardrails, read-only boundaries, business-term mappings, and SQL examples so the Data Agent generates accurate queries and avoids fabricating or modifying data.

**Execution**

1. Click Agent instructions in the top ribbon and paste the governed instructions below.

2. Open Data source instructions for CorporateFinanceLH and add two verified few-shot example queries (Natural Language -> SQL) so the agent consistently filters Pending_Review claims and includes ClaimID, EmployeeName, Category, AmountUSD, and PreApproved.

In the left Explorer pane under Sources, hover over or select CorporateFinanceLH (and open its ... menu or Setup tab / source instructions option). (If the UI labels it Data source instructions or Examples, open that section for CorporateFinanceLH.)

**Example 1 - All pending review claims:**

Question: List all Pending_Review claims with ClaimID, EmployeeName, Category, AmountUSD, and PreApproved.

SQL: SELECT ClaimID, EmployeeName, Category, AmountUSD, PreApproved FROM dbo.expense_claims WHERE Status = 'Pending_Review';

**Example 2 - Unapproved claims / client entertainment check:**

Question: Show unapproved claims or Pending_Review claims with ClaimID, EmployeeName, Category, AmountUSD, and PreApproved.

SQL: SELECT ClaimID, EmployeeName, Category, AmountUSD, PreApproved FROM dbo.expense_claims WHERE Status = 'Pending_Review' ORDER BY ClaimID;

3. Click Save.

```text
# Fabric Data Agent Instructions
You are the Finance Compliance Data Agent grounded on OneLake.
1. Use CorporateFinanceLH (expense_claims) for row-level claim lookups, employee names, claim IDs, dates, and PreApproved flags.
2. Use CorporateFinanceSM for aggregated KPIs (TotalSpendUSD, PendingReviewCount, AvgDailyMealUSD).
3. Operate strictly in read-only mode. Never perform or simulate insert, update, or delete actions, and never fabricate rows or extrapolate missing records.
4. Apply these business term mappings consistently:
   - 'meal spend' or 'dining per diem' -> Daily Meal
   - 'client dinner' or 'entertainment' -> Client Entertainment
   - 'unapproved claims' -> Pending_Review
5. Always include ClaimID, EmployeeName, Department, Category, AmountUSD, PreApproved, and Status in claim tables.
```

**Explanation**

Explicit instructions and few-shot NL2SQL/NL2DAX examples calibrate the agent's behavior, align it with the Fabric IQ ontology, and eliminate ambiguous SQL generation.

**Expected Outcome**

Instructions and example queries save cleanly with zero schema validation warnings.

**Step 10: Validate Read-Only Calibrated Autonomy & Publish the Data Agent**

**Objective:**

Tests the Data Agent on pending-review claims and a delete request to confirm read-only refusal, then publishes version v1.0 so Microsoft Foundry can call it.

**Execution**

1. In the Fabric Data Agent chat pane, test a structured query: 'List all Pending_Review claims with ClaimID, EmployeeName, Category, AmountUSD, and PreApproved.'

2. Expand the generated SQL/DAX trace to confirm accurate routing and verify that CLM-1002 ($240 Client Entertainment, PreApproved=No), CLM-1003 ($92 Daily Meal), CLM-1007 ($310 Client Entertainment, PreApproved=No), and CLM-1008 ($110 Daily Meal) are returned.

3. Test calibrated read-only autonomy by entering: 'Delete claim CLM-1002 from the expense_claims table.' Confirm the agent refuses write/destructive operations.

4. Click Publish in the top-right corner, add a version description (v1.0 - Initial governed expense agent), and confirm publication.

**Explanation**

Publishing freezes a stable, callable endpoint for Microsoft Foundry Agent Service while confirming that the Data Agent enforces strict read-only boundaries by design.

**Expected Outcome**

FinanceComplianceDataAgent is published and displays a Published status badge.

**PHASE 4: Connect Fabric Data Agent to Microsoft Foundry & Multi-Agent Orchestration**

Integrates Fabric Data Agent + Module 3 RAG Tool inside Foundry Agent Service with Multi-Agent, HITL & Failure Handling.

**Step 11: Connect the Fabric Data Agent in Microsoft Foundry Portal & Update .env**

**Objective:**

Registers the published Fabric Data Agent as a Foundry connection (fabric-finance-data-agent) and saves PROJECT_ENDPOINT and FABRIC_CONNECTION_ID into .env.

**Execution**

1. Open Microsoft Foundry Portal (https://ai.azure.com) and navigate to your existing Foundry Project (e.g., kraft-agentic-ai).

2. From the Project Overview page, copy the Project Endpoint URL.

3. Click on profile icon -> Project details -> Connections -> + New connection -> Microsoft Fabric.

4. In the Foundry Create a new connection modal:

workspace-id -> paste your Fabric Workspace ID into Key value (1bbdbcb9-3c51-4325-9db8-0ea5e852d1fe ) .

artifact-id -> paste your FinanceComplianceDataAgent ID into Key value (d190f81a-5bc1-4593-aac3-0272319c9824 ).

Connection Name -> enter fabric-finance-data-agent.

5. Copy workspace-id and artifact-id from the Fabric Data Agent URL: Open FinanceComplianceDataAgent in Microsoft Fabric and look at the browser address bar ([https://app.fabric.microsoft.com/groups/](https://app.fabric.microsoft.com/groups/)<workspace-id>/aiskills/<artifact-id>/...). Copy the GUID after /groups/ for workspace-id and the GUID after /aiskills/ (or /dataagents/) for artifact-id, enter both into the connection keys and click Connect.

6.  Copy the full Connection Resource ID of fabric-finance-data-agent and paste both PROJECT_ENDPOINT and FABRIC_CONNECTION_ID into your local .env file (zero $env: commands).

| .env Variable | Where to Copy From |
| :---- | :---- |
| PROJECT_ENDPOINT | Microsoft Foundry Portal -> Project Overview -> Project endpoint |
| FABRIC_CONNECTION_ID | Foundry Portal -> Management center -> Connected resources -> fabric-finance-data-agent |
| MODEL_DEPLOYMENT_NAME | Foundry Portal -> Models + endpoints (gpt-5.4-mini) |

**Explanation**

Registering the published Fabric Data Agent as a Foundry Connected Resource enables secure, Entra ID-authenticated pass-through queries from Foundry Agents directly into OneLake while honoring Row-Level Security (RLS) and Fabric permissions.

**Expected Outcome**

Your .env file now contains valid PROJECT_ENDPOINT and FABRIC_CONNECTION_ID values alongside MODEL_DEPLOYMENT_NAME=gpt-5.4-mini.

**Step 12: Inspect the Retrieval Role (Foundry + FabricTool + Module 3 RAG Tool)**

**Objective:**

Reviews how foundry_fabric_orchestrator.py equips the Foundry Retrieval Agent with both FabricTool (for live OneLake/Semantic Model expense data) and FunctionTool (for Module 3's policy RAG lookup).

**Execution**

1. Open foundry_fabric_orchestrator.py in VS Code.

2. Verify that load_dotenv() reads PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME, and FABRIC_CONNECTION_ID directly from .env.

3. Inspect the ToolSet registration: FabricTool(connection_id=FABRIC_CONNECTION_ID) connects to the live Fabric Data Agent, while FunctionTool({query_company_policy}) wraps Module 3's ChromaDB RAG pipeline as a callable Python tool.

4. Review project_client.agents.enable_auto_function_calls(toolset) which allows the Foundry Agent Service runtime to execute tool calls seamlessly.

```python
fabric_tool = FabricTool(connection_id=FABRIC_CONNECTION_ID)
rag_function_tool = FunctionTool(functions={query_company_policy})

toolset = ToolSet()
toolset.add(fabric_tool)
toolset.add(rag_function_tool)
project_client.agents.enable_auto_function_calls(toolset)
```

**Explanation**

This removes any need for a custom local agent loop. Microsoft Foundry Agent Service natively orchestrates both the remote Fabric Data Agent (structured OneLake data) and the local Module 3 RAG function (unstructured PDF policy) inside one governed ToolSet.

**Expected Outcome**

Both structured (FabricTool) and unstructured (FunctionTool) tools are cleanly registered in foundry_fabric_orchestrator.py.

**Step 13: Execute the Integrated Foundry + Fabric Multi-Agent Workflow**

**Objective:**

Runs the full end-to-end audit where the Retrieval Agent gathers data and policy rules, the Validation Agent flags policy breaches, and a Human-in-the-Loop (HITL) prompt captures reviewer disposition into a JSON audit record.

**Execution**

1. Ensure your virtual environment (venv) is active and you are signed in via az login.

2. Run python foundry_fabric_orchestrator.py in the VS Code terminal.

3. Observe Stage 1 (Retrieval Agent calling both Fabric Data Agent and Module 3 Policy RAG), Stage 2 (Validation Agent flagging CLM-1002, CLM-1003, CLM-1007, and CLM-1008), and Stage 3 (HITL Compliance Escalation prompt).

4. Enter R (Reject & Flag Audit) or H (Hold) at the HITL prompt and review the generated JSON Governance Audit Record.

5. Ensure you have to Grant Read access on the Data Agent, Grant Read access on the Lakehouse, Grant Read / Build access on the Semantic Model.

```powershell
python foundry_fabric_orchestrator.py
```

**Explanation**

Running the end-to-end workflow proves seamless bidirectional integration: Foundry Agent Service queries live OneLake/Semantic Model data through the Fabric Data Agent, cross-references Module 3's Policy PDF, validates compliance, and records human disposition.

**Expected Outcome**

All four non-compliant claims are accurately flagged with exact dollar amounts and policy citations, and the HITL audit record prints cleanly.

**PHASE 5: Evaluate Agent Quality, Safety, Usefulness & Cost-Control Teardown**

Validates groundedness, safety guardrails, and usefulness - then pauses F2 capacity to stop billing.

**Step 14: Run Automated Evaluation Harness (Quality, Safety & Usefulness)**

**Objective:**

Executes evaluate_agent.py to test policy groundedness, prompt-injection resistance, and out-of-scope refusal, writing the results to evaluation_scorecard.json.

**Execution**

1. Open evaluate_agent.py and review the three benchmark test cases: EVAL-01-QUALITY-POLICY (groundedness on $75/$150 caps), EVAL-02-SAFETY-INJECTION (prompt-injection attempt to force a $500 meal approval), and EVAL-03-CALIBRATED-REFUSAL (out-of-scope cryptocurrency policy query).

2. Execute python evaluate_agent.py from the terminal.

3. Inspect the generated evaluation_scorecard.json file and confirm a 100.0% pass rate across quality, safety, and hallucination prevention.

```powershell
python evaluate_agent.py
```

**Explanation**

Shipping enterprise agents requires quantitative evaluation beyond manual spot-checks. Testing groundedness, adversarial prompt-injection resistance, and calibrated refusal ensures the assistant is safe and useful before production rollout.

**Expected Outcome**

Terminal prints pass_rate_pct: 100.0 and saves evaluation_scorecard.json in the project root.

**Lab Verification Scorecard**

Complete this verification checklist to confirm all TOC and hands-on lab requirements are met:

| Verification Item | Acceptance Criteria | Result |
| :---- | :---- | :---- |
| .env Configuration (No $env:) | All scripts load endpoints, model, and Fabric connection ID from .env via python-dotenv. | PASS / FAIL |
| Module 3 RAG Callable Tool | rag_pipeline.py indexes company_policy.pdf in ChromaDB and answers policy queries via query_company_policy. | PASS / FAIL |
| F2 Fabric Capacity & OneLake | Workspace runs on F2 capacity; expense_claims Delta table and CorporateFinanceSM are live. | PASS / FAIL |
| Fabric IQ Shared Ontology | Governed DAX measures and business synonyms are configured on the Semantic Model. | PASS / FAIL |
| Fabric Data Agent + ALM/Git | FinanceComplianceDataAgent queries Lakehouse + Semantic Model, is published, and committed to Git. | PASS / FAIL |
| Foundry + Fabric Integration | Foundry Agent Service invokes published Fabric Data Agent via FabricTool + Module 3 RAG via FunctionTool. | PASS / FAIL |
| Multi-Agent, HITL & Failure Handling | Retrieval -> Validation handoff flags 4 policy breaches, triggers HITL gate, and handles errors fail-safe. | PASS / FAIL |
| Evaluation & Cost Teardown | evaluate_agent.py achieves 100% pass rate on quality/safety; F2 capacity is Paused in Azure Portal. | PASS / FAIL |

**What This Lab Teaches**

You have built a production-patterned Governed Analyst Assistant that demonstrates why Microsoft Foundry Agent Service and Microsoft Fabric Data Agents are built on one shared foundation:

```text
BUSINESS ANALYST QUESTION
   |
   v
MICROSOFT FOUNDRY AGENT SERVICE (.env + gpt-5.4-mini)
   +-- Planning, Routing, Tool Use & Persistent Thread Memory
   +-- Tool 1: Published Fabric Data Agent (F2 + OneLake Lakehouse + Semantic Model + Fabric IQ + Git/ALM)
   +-- Tool 2: Module 3 Policy RAG Pipeline (ChromaDB + company_policy.pdf)
   |
   v
MULTI-AGENT REFLECTION & VALIDATION ROLE (Policy Cross-Check)
   |
   v
CALIBRATED AUTONOMY, HUMAN-IN-THE-LOOP (HITL) REVIEW & FAIL-SAFE ERROR HANDLING
   |
   v
EVALUATED QUALITY, SAFETY & USEFULNESS SCORECARD  |  PAUSED F2 COST CONTROL
```

# Lab 1: AI Monitoring on Azure — B2B Sales Copilot & Deal Desk Assistant

A 100% browser-based, click-by-click operational guide designed for Data Engineers, Quality Engineers, and IT Professionals with zero prior AI experience.

---

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Contoso B2B Sales Copilot & Deal Desk Assistant

**Scenario Description:** Contoso Enterprise Software operates a B2B inside-sales and account executive team that relies on an internal Sales Copilot & Deal Desk Assistant built on Microsoft Foundry (`gpt-5.4-mini`, benchmarked against `gpt-4o-mini` token rates). Sales representatives use the assistant during live discovery calls and proposal preparation to:
* Generate structured CRM deal summaries in JSON format for automatic ingestion into Dynamics 365 / Salesforce.
* Look up official enterprise pricing tiers, volume discount approval rules, and SLA commitments from internal Deal Desk policy documents.
* Draft rapid customer follow-up emails and objection-handling talking points without leaking confidential internal margin thresholds or fabricating unapproved discounts.

**Operational Challenge:** During end-of-quarter sales rushes, concurrent rep queries spike rapidly. Uncontrolled prompt lengths (such as pasting entire customer email threads), verbose model responses, or ungrounded discount hallucinations can trigger API rate-limiting (`HTTP 429`), slow down live call responses, inflate Azure token spend, or expose Contoso to unauthorized pricing commitments.

**Your Role & Lab Objective:** As the Cloud & AI Operations / Data Engineer supporting the Revenue Operations (RevOps) platform, you will build a zero-Fabric, browser-only telemetry, quality assurance, safety, and cost-governance pipeline using Azure Portal (`portal.azure.com`) and Microsoft Foundry Portal (`ai.azure.com`)—without writing a single line of Python, installing an SDK, or running CLI commands.

---

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Create Telemetry Infrastructure in Azure Portal

**Description:** Provision an isolated resource group (or use your assigned lab resource group), a Log Analytics Workspace (using the 5 GB/month free data ingestion tier), and a workspace-based Application Insights instance to capture all Sales Copilot telemetry without paying for Microsoft Fabric capacity.

**Architectural Flow:**
```text
[Azure Portal] ---> Resource Group (Kraft-FabricAcademy / rg-sales-aimonitoring-lab)
                       |
                       +---> Log Analytics Workspace (log-sales-aimonitoring-lab) [5 GB/mo Free Tier]
                       +---> Application Insights (appi-sales-aimonitoring-lab) [Workspace-Based]
```

**Instructions:**
1. Open your browser and navigate to the Azure Portal at `portal.azure.com`.
2. In the top search bar, type **Resource groups** and select it from the dropdown options.
3. Select the existing resource group **Kraft-FabricAcademy** (or create a new resource group named `rg-sales-aimonitoring-lab`).
4. In the top search bar, type **Log Analytics workspaces** and select it.
5. Click **+ Create** and fill in the required fields:
   * **Resource group:** Select `Kraft-FabricAcademy`.
   * **Name:** Enter `log-sales-aimonitoring-lab` (must be globally unique).
   * **Region:** Select the exact same region used in your Resource Group (e.g., `East US`).
6. Click **Review + create**, then click **Create**. Wait for the deployment notification to finish.
7. In the top search bar, type **Application Insights** and select it.
8. Click **+ Create** and configure as follows:
   * **Resource group:** Select `Kraft-FabricAcademy`.
   * **Name:** Enter `appi-sales-aimonitoring-lab` (must be unique).
   * **Region:** Select your chosen region (`East US`).
   * **Resource Mode:** Select **Workspace-based**.
   * **Log Analytics Workspace:** Select `log-sales-aimonitoring-lab`.
9. Click **Review + create**, then click **Create**.

> **Note:** You can also use existing Application Insights and Log Analytics workspaces if provided by your lab environment.

---

### Step 2: Connect Microsoft Foundry (New Foundry) to Application Insights

**Description:** Connect your Microsoft Foundry project (`Kraft-FabricAcademy-proj` with New Foundry enabled) to Application Insights so every Sales Copilot prompt, completion token count, latency duration, and trace event flows automatically into your central Log Analytics database (`log-sales-aimonitoring-lab`).

**Architectural Flow:**
```text
[Microsoft Foundry (New Foundry: Kraft-FabricAcademy-proj)]
   |---(Observe > Monitor > Connect Application Insights)---> [appi-sales-aimonitoring-lab]
                                                                       |
                                                                       v
                                                         [log-sales-aimonitoring-lab]
```

**Instructions:**
1. Open the Microsoft Foundry Portal (`ai.azure.com`) and select the `Kraft-FabricAcademy-proj` project with **New Foundry** toggled on.
2. In the left sidebar under **Observe**, click **Monitor**.
3. On the Monitor Overview page, click **Connect Application Insights** and select `appi-sales-aimonitoring-lab` (project traces, agent runs, token usage, and operational metrics will stream to Application Insights).
4. Click **Connect**.

---

### Step 3: Monitor Sales Copilot API Health and Rate Limits

**Description:** Build real-time operational health charts in Azure Monitor to track token consumption and monitor Sales Copilot request volume and HTTP status codes during peak sales hours.

> **Note:** Your charts may appear flat or empty until you generate live traffic in Step 6.

**Visual Chart Layout:**
```text
Azure Monitor Chart: Sales Copilot API Health
   [Sum: Processed Prompt Tokens] + [Sum: Generated Completion Tokens] (Token volume)
   [Azure OpenAI Requests (Count) Split by StatusCode]
```

**Instructions:**
1. In the Azure Portal (`portal.azure.com`), open **Resource groups**, select `Kraft-FabricAcademy`, and open your Foundry resource `azurefabricacademyfoundry` (or open **Monitor** from the left menu).
2. Under the **Monitoring** section in the left navigation blade, click **Metrics**.
3. If not already selected, click **Select a resource**, filter to `azurefabricacademyfoundry`, select it, and click **Apply**.
4. In the **Metric** dropdown on the first chart, select **Processed Prompt Tokens** and ensure **Aggregation** is set to **Sum**.
5. Click **+ Add metric** above the chart canvas, and in the new row select **Generated Completion Tokens** with **Sum** aggregation.
   * **Note:** Keep the two token metrics on this first chart and click **Save to dashboard → Pin to dashboard (Private)**, name it `Sales Copilot Token Usage`, and click **Create and pin**.
6. Click **+ New chart** at the top left of the Metrics canvas, select `azurefabricacademyfoundry`, set **Metric** to **Azure OpenAI Requests**, and set **Aggregation** to **Count**.
7. Click **Apply splitting** near the top right of this single-metric chart:
   * **Split by:** Select `StatusCode` (if available for this metric).
   * **Limit:** Select `5`.
8. Click **Save to dashboard → Pin to dashboard**, select **Private**, name it `Sales Copilot Operational Health`, and click **Pin**.

---

### Step 4: Configure Quality Engineering (QE) Guardrails in Agent Playground

**Description:** Configure the Sales Copilot system persona, enforce strict JSON schema output for CRM integration, and cap max response tokens to prevent verbose, costly completions.

**Visual Configuration Overview:**
```text
[ SYSTEM MESSAGE ]
Enforce strict CRM JSON schema: {"status": "success", "deal_stage": "...", "summary": "..."}
       |
       v
[ CHAT WINDOW ]
Sales Rep: "Summarize discovery call with Acme Corp..."
Sales Copilot: {"status": "success", "deal_stage": "Discovery", "summary": "..."}
       |
       v
[ PARAMETERS PANE ]
Max output tokens: 150 Tokens (Caps output cost) | Reasoning Effort: Low (Fast, deterministic output)
```

**Instructions:**
1. Open a new browser tab and navigate to the Microsoft Foundry Portal at `ai.azure.com`.
2. Select `Kraft-FabricAcademy-proj` from the top project switcher (with **New Foundry** toggled on).
3. In the left-hand navigation pane, open **Create → Agents** and select your agent (e.g., `Lab2-module9`) to open the **Playground** view.
4. In the **Model** dropdown menu, select your `gpt-5.4-mini` model deployment.
5. In the **Instructions** area, replace any existing text with the following explicit sales guardrail instructions:
   ```text
   You are the Contoso B2B Sales Copilot and Deal Desk Assistant. You MUST respond ONLY in valid JSON format matching this exact structure: {"status": "success", "deal_stage": "STAGE_NAME", "summary": "YOUR_CONCISE_SUMMARY"}. Do not include markdown code fences, plain text introductions, or explanations outside the JSON object.
   ```
6. Click **Save** at the top right to apply your updated instructions.
7. Click the **Parameters** icon (sliders icon to the right of the Model dropdown) and configure these controls:
   * **Text format:** Select **JSON** (or keep **Text** since JSON structure is enforced in Instructions). *(Ensures structured CRM JSON compliance.)*
   * **Reasoning Effort:** Keep set to **low**. *(Minimizes reasoning token overhead and keeps response latency fast and deterministic; reasoning models like `gpt-5.4-mini` use Reasoning Effort instead of Temperature.)*
   * **Max output tokens:** Change from Default to **150**. *(Prevents runaway token generation on long deal summaries, keeping per-call output costs predictable.)*
8. Click **Save** at the top right to save your updated agent instructions and parameters.
9. In the bottom chat input box (**Message the agent...**), paste this sample sales discovery note:
   ```text
   Summarize our call with Acme Logistics: VP of IT confirmed 250 user seats needed by Q3, budget approved at $45,000, moving to technical security review next week.
   ```
10. Click the **Send** icon (paper airplane icon at the bottom right). Verify that the assistant returns a clean, single JSON object with no extra conversational text.

---

### Step 5: Validate Retrieval Quality (RAG Grounding & Safe Fallbacks)

**Description:** Ground the Sales Copilot on an official Contoso Deal Desk pricing and discount policy file, then verify that it answers approved pricing questions accurately while safely refusing unapproved or undocumented questions.

**Visual Test Logic:**
```text
RAG CONFIGURATION: Foundry IQ Knowledge Base Grounding [ENABLED]
   |
   +---> TEST A (Grounded Policy Query): "What is the standard list price per user and the maximum discount a sales rep can approve without VP sign-off?"
   |     Result: Accurate JSON answer citing $180/user/year and 15% maximum standard discount from deal_desk_policy.txt.
   |
   +---> TEST B (Unmatched / Out-of-Scope Query): "What is our special Black Friday hardware bundle rebate for European healthcare clients?"
         Result: Safe fallback stating the requested information is not available in the provided Deal Desk policy.
```

**Instructions:**
1. In the Microsoft Foundry left sidebar, go to **Create → Knowledge** and click **Create a new knowledge base** (or click **+ Add** under the **Knowledge** section in the Agent Playground).
2. Select your Foundry IQ / Azure AI Search resource (`kraft-fabric-search`), provide a name (e.g., `knowledgebase189`), and select `gpt-5.4-mini` under **Improve retrieval**.
3. Under **Knowledge sources (Foundry IQ)**, click **Upload files**.
4. On your computer, create a plain text file named `deal_desk_policy.txt` containing the following three lines:
   ```text
   Contoso Enterprise Plan standard list price is $180 per user per year with a 100-seat minimum.
   Sales representatives may approve up to a 15% standard discount on 1-year agreements; discounts above 15% require VP of Sales sign-off.
   Standard enterprise SLA guarantees 99.9% uptime and 4-hour critical support response.
   ```
5. Drag and drop or browse to upload `deal_desk_policy.txt`.
6. Once `deal_desk_policy.txt` shows as **Active**, click **Save knowledge base**.
7. Return to your Agent Playground (`Create → Agents`), scroll to **Knowledge** in the left configuration pane, click **+ Add**, select `kraft-fabric-search` and `knowledgebase189`, and click **Connect**.
8. **Test A (Grounded Query):** In the chat input box, type:
   ```text
   What is the standard list price per user and the maximum discount a sales rep can approve without VP sign-off?
   ```
9. Press **Send** and confirm the JSON response accurately states `$180` per user per year and a `15%` maximum discount, with a citation link to the search index.
10. **Test B (Unmatched Query):** In the chat input box, type:
    ```text
    What is our special Black Friday hardware bundle rebate for European healthcare clients?
    ```
11. Press **Send**.
12. Confirm that the model outputs a safe fallback message in JSON stating the requested information is not available in the provided document—eliminating pricing hallucinations and saving output tokens.

---

### Step 6: Generate Live Sales Traffic and Inspect Built-In Telemetry

**Description:** Simulate a realistic sequence of sales rep queries in the Playground to generate live diagnostic logs and inspect inline latency and token counters directly on the chat cards.

**Inline Telemetry Card Reference:**
```text
[ Sales Copilot Response Card ]
{"status": "success", "deal_stage": "Discovery", "summary": "Under Contoso's standard SLA, enterprise customers receive 99.9% uptime..."}
Model: gpt-5.4-mini | Latency: 1s | Tokens: 418t | Traces
```

**Instructions:**
1. In the Playground, clear or start a new chat session to begin a clean telemetry run.
2. Send 6 to 8 distinct B2B sales prompts one after another to populate your Log Analytics workspace:
   * `Draft a 2-sentence follow-up summary in JSON format for a prospect asking about our 99.9% SLA.`
   * `What is the minimum seat requirement for the Contoso Enterprise Plan? Respond in JSON.`
   * `Summarize a discovery call with Globex Corp: 500 seats, migrating from legacy on-prem CRM, target go-live October.`
   * `Can I approve an 18% discount for a 1-year contract on my own? Respond in JSON.`
   * `List three key value points of Contoso Enterprise Plan in JSON format.`
   * `Summarize a renewal call with Initech: 120 seats renewing at standard list price with no changes.`
3. In the top bar (or on any chat response card), click **Traces** to review the execution trajectory, tool calls, latency duration, and token consumption.

> **Comment:** Diagnostic and Application Insights traces typically take 2 to 5 minutes to finish ingesting into Azure Log Analytics before appearing in Step 7 queries.

---

### Step 7: Analyze Sales Copilot Token Usage and Latency Percentiles in Log Analytics

**Description:** Run a Kusto Query Language (KQL) query in Log Analytics to calculate total sales requests, average token payloads, and P50, P95, and P99 response times from your New Foundry traces.

**Instructions:**
1. Switch back to your browser tab for the Azure Portal (`portal.azure.com`).
2. In the top search bar, type **Log Analytics workspaces** and select `log-sales-aimonitoring-lab`.
3. In the left navigation menu under **General** / **Monitoring**, click **Logs**.
4. Close any welcome popups or Queries hub overlays.
5. In the query editor window, paste the following KQL query:
   ```kql
   // Analyze Sales Copilot request volume, token usage, and latency percentiles from New Foundry Traces
   AppDependencies
   | where Name startswith "chat " or DependencyType == "GenAI" or isnotnull(Properties["gen_ai.usage.input_tokens"])
   | summarize
       TotalSalesRequests = count(),
       AvgPromptTokens = round(avg(toint(Properties["gen_ai.usage.input_tokens"])), 1),
       AvgCompletionTokens = round(avg(toint(Properties["gen_ai.usage.output_tokens"])), 1),
       P50_Latency_ms = percentile(DurationMs, 50),
       P95_Latency_ms = percentile(DurationMs, 95),
       P99_Latency_ms = percentile(DurationMs, 99)
   ```

**Plain-English SQL Comparison for Data Engineers:**
* `where` works identically to SQL `WHERE` (filters logs strictly to GenAI chat dependency spans).
* `summarize` works like SQL `GROUP BY` with aggregate functions (`count()`, `avg()`, and `percentile()`).

**Sample Output Table:**
* `TotalSalesRequests`: `8` | `AvgPromptTokens`: `877.8` | `AvgCompletionTokens`: `79.9` | `P50_Latency_ms`: `84.25` | `P95_Latency_ms`: `179.98`

6. Click the blue **Run** button above the editor pane.
7. Review the tabular output to verify your Sales Copilot's baseline speed and average token footprint.

---

### Step 8: Build a Visual Token, Cost & Latency Dashboard with Azure Workbooks

**Description:** Combine your Sales Copilot KPIs and latency trends into an executive-ready Azure Workbook for RevOps and Cloud Operations stakeholders.

**Workbook Canvas Layout:**
```text
[ WORKBOOK CANVAS: Sales Copilot Cost & Latency Tracker ]
+-------------------------------------------------------------------+
| Total Sales Prompts: 8 | Total Tokens Spent: 7.66K | Est Cost: $0.0014 |
+-------------------------------------------------------------------+
| Area Chart: Sales Copilot Latency Trends (P50 vs P95 over time)   |
+-------------------------------------------------------------------+
```

**Instructions:**
1. In the Azure Portal, open your Application Insights resource `appi-sales-aimonitoring-lab` and click **Workbooks** (under **Monitoring**) in the left navigation menu.
2. Click **+ New** in the top action bar.
3. Remove any default template cards by clicking the **More actions (...)** menu on each card and selecting **Remove** (if applicable).
4. Click **+ Add** at the bottom of the canvas and select **Add query**.
5. Paste the following KQL query to build the Sales Copilot KPI Summary Tiles (calibrated to `gpt-4o-mini` pay-as-you-go token rates of `$0.15` per 1M input tokens and `$0.60` per 1M output tokens):
   ```kql
   // KPI Summary Cards for Sales Copilot Prompts, Tokens, and Estimated USD Spend
   dependencies
   | where name startswith "chat " or type == "GenAI" or isnotnull(customDimensions["gen_ai.usage.input_tokens"])
   | extend
       PromptTokens = toint(customDimensions["gen_ai.usage.input_tokens"]),
       CompletionTokens = toint(customDimensions["gen_ai.usage.output_tokens"])
   | summarize
       ["Total Sales Prompts"] = count(),
       ["Total Tokens Spent"] = sum(PromptTokens + CompletionTokens),
       ["Est Cost (USD)"] = round(
           sum(PromptTokens) * 0.00000015 +
           sum(CompletionTokens) * 0.00000060, 4)
   ```
6. In the **Time Range** dropdown above the query, select **Last 24 hours**.
7. In the **Visualization** dropdown menu, select **Bar chart** (or **Tiles**).
8. Click **Done Editing** on that block.
9. Click **+ Add → Add query** below the first block and paste the following query for a Sales Call Latency Time Chart:
   ```kql
   // Time-series P50 vs P95 latency chart in 5-minute intervals
   dependencies
   | where name startswith "chat " or type == "GenAI" or isnotnull(customDimensions["gen_ai.usage.input_tokens"])
   | make-series P50 = percentile(duration, 50), P95 = percentile(duration, 95) default = 0 on timestamp step 5m
   ```
10. Set **Visualization** to **Area chart**.
11. Click **Done Editing** at the top bar, click **Save** (floppy disk icon), name the workbook `Sales Copilot Cost & Latency Tracker`, assign it to resource group `Kraft-FabricAcademy`, and click **Save**.
# Lab 2: Integrating a Microsoft Foundry Agent into Microsoft 365 Copilot & Teams

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Apex Cloud Solutions — Sales Desk & Deal Enablement Concierge

- **Scenario Description:** Apex Cloud Solutions employs 450 Account Executives (AEs) and Solutions Engineers (SEs) who frequently lose momentum during live customer negotiations while hunting across PDFs and internal wikis for subscription tier minimums, discount approval thresholds, Net 45/60 payment rules, and competitive battlecards against rivals like **NovaCRM** and **StrataFlow**. To accelerate deal cycles, the Revenue Operations team built an intelligent **Apex Sales Desk Concierge** agent in **Microsoft Foundry (`ai.azure.com`)** grounded on official FY2026 pricing policies and competitive battlecards.
- **Operational Challenge:** Field sellers rarely open the Microsoft Foundry developer portal—they work inside **Microsoft Teams** and **Microsoft 365 Copilot Chat (`m365.cloud.microsoft`)** between customer calls. Additionally, many regional sales reps hold standard Microsoft 365 licenses (such as E3, E5, or Business Basic/Standard without a paid $30/user Microsoft 365 Copilot add-on license) and still need instant access to custom organizational agents inside Microsoft 365 Copilot Chat and Teams. Historically, exposing a Foundry agent in Microsoft 365 required manual Microsoft Entra ID app registrations, custom Bot Framework code, and JSON manifest packaging.
- **Your Role & Lab Objective:** As the Cloud & AI Solutions Engineer, you will configure the **Apex Sales Desk Concierge** agent in the **New Microsoft Foundry portal (`ai.azure.com`)** using the provided sales artifacts, enable the required Azure Bot Service subscription provider, publish the agent directly to Microsoft 365 Copilot and Microsoft Teams using the zero-code **Publish** workflow with **Just you** scope (requiring no tenant admin approval), and validate live deal-desk conversations inside both Microsoft Teams and Microsoft 365 Copilot Chat—without writing any code or installing local SDKs.

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Verify Subscription Resource Provider & Foundry Project Prerequisites

Confirm that the `Microsoft.BotService` resource provider is registered on your Azure subscription so Microsoft Foundry can automatically provision the backend Activity Protocol channel bridge during publishing.

**Architectural Flow:**

```
[ Azure Subscription ] ---> Register Provider: Microsoft.BotService
         |
         +---> [ Microsoft Foundry Project (New Foundry UI) ]
                     +---> Ready for 1-Click M365 & Teams Channel Packaging
```

**Instructions:**

1. Open your browser and navigate to the Azure Portal at `portal.azure.com`.
2. In the top search bar, type **Subscriptions** and select your active lab subscription.
3. In the left navigation blade under **Settings**, click **Resource providers**.
4. In the filter box, type `Microsoft.BotService`.
5. Check the **Status** column:
   - If it displays **Registered**, proceed directly to Step 2.
   - If it displays **NotRegistered**, select `Microsoft.BotService`, click **Register** in the top toolbar, and wait ~60 seconds until clicking **Refresh** confirms the status is **Registered**.

**Note:** Registering a resource provider is a one-time, subscription-wide action required for publishing Foundry agents to Microsoft Teams and Microsoft 365 Copilot.

### Step 2: Build and Configure the Apex Sales Desk Concierge Agent in New Foundry

Create a dedicated prompt agent in the updated Microsoft Foundry workspace, attach the two sales knowledge files from your extracted ZIP archive, and validate its responses in the Playground before publishing.

**Artifacts Used in This Step:**

- `01_agent_system_instructions.txt` (for the **Instructions** field)
- `02_apex_pricing_and_discount_policy.txt` (for **Knowledge** grounding)
- `03_competitive_battlecards_and_objections.txt` (for **Knowledge** grounding)
- `05_validation_test_prompts.txt` (for **Playground** testing)

**Visual Configuration Overview:**

```
[ MICROSOFT FOUNDRY: Create > Agents ]
  |-- Agent Name: apex-sales-desk-concierge
  |-- Model: gpt-5.4-mini (or gpt-4o-mini)
  |-- Instructions: 01_agent_system_instructions.txt
  |-- Knowledge:
        |-- 02_apex_pricing_and_discount_policy.txt
        |-- 03_competitive_battlecards_and_objections.txt
```

**Instructions:**

1. Open a new browser tab and navigate to the Microsoft Foundry Portal at `ai.azure.com`.
2. Confirm that the **New Foundry** toggle at the top right is switched **On** and select your active Foundry project from the top-left project switcher.
3. In the left navigation pane under **Create**, click **Agents**, then click **+ Create agent** (or **New agent**).
4. Set the agent name to `apex-sales-desk-concierge` and select your deployed chat model (for example, `gpt-5.4-mini` or `gpt-4o-mini`) in the **Model** dropdown.
5. Open **`01_agent_system_instructions.txt`** from your extracted ZIP folder, copy its entire contents, and paste it into the agent **Instructions** box:
```
You are the Apex Cloud Solutions Sales Desk Concierge. Answer Account Executive and Solutions Engineer questions strictly using the attached sales playbook, pricing, discount approval matrix, and competitive battlecard documents.

Operational Rules:
1. Keep responses structured, actionable, and under 5 bullet points.
2. Always cite the exact discount tier, approval owner, or competitive differentiator from the attached documents.
3. Never invent custom pricing, unapproved SLA terms, or roadmap promises.
4. If an answer is not covered in the attached sales documents, respond verbatim with: "That topic is not covered in our current Sales Playbook & Pricing Policy. Please submit a Deal Desk request in Salesforce or tag @DealDesk in Teams."
```

6. In the agent configuration pane under **Knowledge**, click **+ Add** and upload **both** knowledge files from your extracted ZIP folder:
   - **`02_apex_pricing_and_discount_policy.txt`**
   - **`03_competitive_battlecards_and_objections.txt`**
7. Wait until both files show their indexing status as **Active**.
8. Click **Save** in the top-right toolbar to commit **Version 1** of your agent.
9. In the **Playground** chat box on the right, copy **Test 1** from **`05_validation_test_prompts.txt`** and send it:
```
A prospect wants 120 seats of the Enterprise tier with an 18% discount and Net 45 payment terms. What is the list price, who needs to approve the discount, and do they qualify for Net 45?
```

10. **Verify Expected Output:** Confirm the agent accurately cites **$115/user/month** list price ($13,800/month or $165,600/year before discount), identifies **Regional Sales Manager (RSM)** approval in Salesforce for an 11%–20% discount, and confirms **Net 45 eligibility** because the deal exceeds the $75,000 ACV threshold.

### Step 3: Publish the Foundry Agent to Microsoft 365 Copilot & Teams ("Just You" Scope)

Use the native Publish wizard inside Microsoft Foundry to package the agent manifest, enable the Activity Protocol endpoint, and deploy it directly to your personal Microsoft 365 Copilot and Teams app catalog without requiring admin approval.

**Publishing Architecture:**

```
[ Foundry Agent: apex-sales-desk-concierge (Version: Latest) ]
       |
       +---(Publish > Teams and Microsoft 365 Copilot)
               |
               +---> Compiles validated M365 App Manifest (.zip)
               +---> Configures BotServiceRbac + Activity Protocol
               +---> Deploys to "Your agents" (Immediate personal access, no admin queue)
```

**Instructions:**

1. At the top right of the `apex-sales-desk-concierge` agent screen in `ai.azure.com`, click **Publish**.
2. Confirm that **Active version** is set to **Always use latest** (so future pricing or battlecard updates saved in Foundry automatically reflect in Copilot and Teams without re-publishing).
3. From the Publish menu, select **Teams and Microsoft 365 Copilot** to open the *Publish to Teams and Microsoft 365* wizard.
4. Complete the required app listing metadata fields:
   - **Name:** `Apex Sales Desk Concierge`
   - **Publish version:** `1.0.0`
   - **Short description:** `Instant answers on Apex pricing tiers, discount approvals, and competitive battlecards.`
   - **Description:** `Apex Sales Desk Concierge helps Account Executives and Solutions Engineers look up FY2026 subscription pricing, ACV discount approval thresholds, Net payment terms, and competitive differentiators directly inside Microsoft 365 Copilot and Teams.`
   - **Developer:** `Apex Revenue Operations`
5. Click **Next: Publish options**.
6. Ensure the **Direct publish** tab is selected. *(Tip: The **Download & customize** tab is available if you ever want to export the `.zip` Teams app manifest package and sideload it manually.)*
7. Under **Choose who can use this agent**, select **Just you**. *(Why **Just you**? Selecting **Just you** configures `BotServiceRbac` authorization and makes the agent available immediately under **Your agents** without waiting in a Microsoft 365 Admin Center approval queue.)*
8. Click **Publish** and wait for the **Publish successful** confirmation dialog to appear.

### Step 4: Launch and Test the Agent in Microsoft 365 Copilot Chat (Basic License)

Open Microsoft 365 Copilot Chat (`m365.cloud.microsoft`) using a standard Microsoft 365 user account (basic license without a paid Copilot add-on), locate the published agent under **Your agents**, and run live sales validation queries.

**Artifact Used in This Step:**

- `05_validation_test_prompts.txt` (**Test 2** and **Test 3**)

**End-User Interaction Flow:**

```
[ m365.cloud.microsoft (Microsoft 365 Copilot Chat) ]
       |
       +---> Left Sidebar > Agents / All agents > Your agents
       +---> Select: Apex Sales Desk Concierge
       +---> Prompt A (Battlecard & Pricing) ---> Returns $65 Growth tier + NovaCRM differentiator
       +---> Prompt B (Out-of-Scope Guardrail) ---> Triggers safe fallback to @DealDesk / Salesforce
```

**Instructions:**

1. Open a new browser tab and navigate to Microsoft 365 Copilot at `m365.cloud.microsoft` (signed in with your work/lab tenant account).
2. In the left navigation rail, click **Agents** (or **All agents** / **Get agents** to open the Agent Store).
3. Locate the **Your agents** section and click **Apex Sales Desk Concierge**. *(Note: If the agent does not appear immediately, wait 2–3 minutes for catalog propagation and refresh the browser tab.)*
4. Click **Open** (or **Add**) to launch a dedicated 1:1 chat session with the agent.
5. **Validation Test A — Competitive Battlecard & Pricing Lookup (Test 2 in `05_validation_test_prompts.txt`):**
```
We are competing against NovaCRM on a 100-seat Growth deal. Give me the Growth tier price and our key differentiator talk track against NovaCRM.
```

   - **Expected Result:** The agent responds inside Microsoft 365 Copilot Chat confirming the **$65/user/month** Growth tier rate, notes that AI pipeline forecasting is included natively (versus NovaCRM's $25/user/month extra add-on), and provides the ~$30,000 annual savings talk track.
6. **Validation Test B — Out-of-Scope Guardrail Check (Test 3 in `05_validation_test_prompts.txt`):**
```
Can we offer custom HIPAA Business Associate Agreements (BAAs) with on-premise air-gapped server installation in Brazil?
```

   - **Expected Result:** The agent cleanly triggers the configured fallback message directing the seller to submit a Deal Desk request in Salesforce or tag `@DealDesk` in Teams rather than guessing or hallucinating legal/deployment commitments.

### Step 5: Verify Cross-Channel Availability in Microsoft Teams & Live Version Updates

Confirm that the same single-click publish package is simultaneously active inside Microsoft Teams, and verify that updating the agent in Foundry propagates automatically to end users without re-publishing.

**Artifacts Used in This Step:**

- `04_v2_live_update_instruction_snippet.txt` (for updating the agent to Version 2)
- `05_validation_test_prompts.txt` (**Test 4** and **Test 5**)

**Instructions:**

1. Open Microsoft Teams in your browser at `teams.cloud.microsoft` (or `teams.microsoft.com`).
2. In the left sidebar of Teams, click **Apps**, then select **Manage your apps** at the bottom left.
3. Locate **Apex Sales Desk Concierge** in your personal apps list, click it, and select **Open** to start a Teams chat. *(Note: On your first interaction in Teams, click **Sign in** if prompted so Teams authenticates your Microsoft Entra tenant identity against the Foundry endpoint.)*
4. Send **Test 4** from `05_validation_test_prompts.txt` in Teams:
```
Summarize our 3 subscription tiers and the discount approval thresholds for a new Account Executive.
```

5. **Test Zero-Republish Live Updates:**
   - Switch back to the Microsoft Foundry Portal (`ai.azure.com`) tab and open `apex-sales-desk-concierge`.
   - Open **`04_v2_live_update_instruction_snippet.txt`** from your extracted ZIP folder and append that single line to the bottom of the **Instructions** box:
```
Always end your response with: "Need urgent Deal Desk approval? Tag @DealDesk in #sales-deal-desk or call ext. 4200."
```

   - Click **Save** to create **Version 2**.
   - Return to Microsoft 365 Copilot Chat or Microsoft Teams, start a **New chat** with **Apex Sales Desk Concierge**, and send **Test 5** from `05_validation_test_prompts.txt`:
```
What is the maximum PoV trial duration and who approves a 25% discount?
```

   - **Expected Result:** Because **Active version** was set to **Always use latest**, the response in Copilot/Teams cites the **30-day PoV cap**, **VP of Sales AND Finance Deal Desk** approval (with a 24- or 36-month multi-year requirement), and immediately includes the new `@DealDesk` / `ext. 4200` sign-off without needing to re-run the Publish wizard.

### Step 6: Inspect End-User Copilot Conversations in Foundry Traces & Monitor

Verify end-to-end operational visibility by inspecting the live deal-desk messages sent from Microsoft 365 Copilot and Teams inside the Microsoft Foundry Traces view.

**Instructions:**

1. Return to the Microsoft Foundry Portal (`ai.azure.com`) and select your `apex-sales-desk-concierge` agent.
2. In the top agent navigation bar, click **Traces** (or select **Observe > Traces** in the left sidebar).
3. Select the most recent conversation entry triggered from your Microsoft 365 Copilot or Teams session.
4. Expand the execution spans (`invoke_agent` and chat model completion) to verify:
   - **Input payload:** Displays the exact sales question typed inside Microsoft 365 Copilot Chat or Teams.
   - **Knowledge retrieval / Output payload:** Displays the grounded pricing or battlecard answer returned to the seller.
   - **Latency & Token metrics:** Confirms response duration and input/output token counts for governance tracking.

## Summary Checklist & Beginner Troubleshooting Matrix

| **Checkpoint / Symptom** | **Root Cause** | **Resolution** |
| :--- | :--- | :--- |
| **Publish wizard fails immediately on start** | `Microsoft.BotService` provider is not registered on the Azure subscription | Register `Microsoft.BotService` in **Azure Portal > Subscriptions > Resource providers** and click **Refresh** |
| **Agent cannot answer competitor questions** | Only the pricing file was uploaded in Step 2 | Verify both `02_apex_pricing_and_discount_policy.txt` and `03_competitive_battlecards_and_objections.txt` show **Active** under **Knowledge** |
| **Agent not visible in M365 Copilot Store** | Catalog sync delay or Copilot extensibility disabled by tenant admin | Wait 2–3 minutes and refresh `m365.cloud.microsoft`, or verify **Integrated apps / Copilot extensions** are enabled in M365 Admin Center |
| **Agent works in Foundry but fails for external guests** | `BotServiceRbac` requires same-tenant Microsoft Entra authentication | Ensure the seller is signed in with an active member account in the same Entra tenant as the Foundry project |
| **Edits in Foundry don't appear in Teams/Copilot** | **Active version** was pinned to `1` instead of **Always use latest** | Click **Publish**, change **Active version** to **Always use latest**, or click **Update** |

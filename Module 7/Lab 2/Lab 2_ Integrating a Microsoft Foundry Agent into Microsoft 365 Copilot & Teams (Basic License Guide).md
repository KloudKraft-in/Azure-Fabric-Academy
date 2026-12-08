# Lab 2: Integrating a Microsoft Foundry Agent into Microsoft 365 Copilot & Teams (Basic License Guide)

A 100% browser-based, click-by-click operational guide designed for Cloud Engineers, App Builders, and IT Administrators with zero prior agent-publishing experience.

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Northwind Logistics Internal IT & Workplace Concierge

- **Scenario Description:** Northwind Logistics operates a distributed workforce of 1,200 employees who regularly lose productive hours searching across internal portals for VPN setup steps, laptop refresh schedules, software access rules, and expense submission deadlines. To streamline daily requests, the IT Service Desk team built an intelligent **Northwind Workplace Concierge** agent in **Microsoft Foundry** (`ai.azure.com`) grounded on official company IT and HR policy documents.
- **Operational Challenge:** Employees rarely open the Microsoft Foundry developer portal—they collaborate daily inside **Microsoft Teams** and **Microsoft 365 Copilot Chat** (`m365.cloud.microsoft`). Furthermore, many staff members hold standard Microsoft 365 licenses (such as E3, E5, or Business Basic/Standard without a paid $30/user Microsoft 365 Copilot add-on license) and must still be able to discover and chat with custom organizational agents via Microsoft 365 Copilot Chat and Teams. Historically, connecting a Foundry agent to Microsoft 365 required manual Entra ID app registrations, custom Bot Framework code, and JSON manifest packaging.
- **Your Role & Lab Objective:** As the Cloud & AI Solutions Engineer, you will take a newly built agent in the **New Microsoft Foundry** portal (`ai.azure.com`), enable the required Azure Bot Service subscription provider, publish the agent directly to **Microsoft 365 Copilot and Microsoft Teams** using the zero-code **Publish** workflow with **Just you** scope (requiring no tenant admin approval), and validate live end-user conversations inside both Microsoft Teams and Microsoft 365 Copilot Chat—without writing any code or installing local SDKs.

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Verify Subscription Resource Provider & Foundry Project Prerequisites

- **Description:** Confirm that the `Microsoft.BotService` resource provider is registered on your Azure subscription so Microsoft Foundry can automatically provision the backend Activity Protocol channel bridge during publishing.

**Architectural Flow:**

```
[ Azure Subscription ] ---> Register Provider: Microsoft.BotService
         |
         +---> [ Microsoft Foundry Project (New Foundry UI) ]
                     +---> Ready for 1-Click M365 & Teams Channel Packaging
```

**Instructions:**

1. Open your browser and navigate to the **Azure Portal** at `portal.azure.com`.
2. In the top search bar, type **Subscriptions** and select your active lab subscription.
3. In the left navigation blade under **Settings**, click **Resource providers**.
4. In the filter box, type `Microsoft.BotService`.
5. Check the **Status** column:
   - If it displays **Registered**, proceed directly to Step 2.
   - If it displays **NotRegistered**, select **Microsoft.BotService**, click **Register** in the top toolbar, and wait ~60 seconds until clicking **Refresh** confirms the status is **Registered**.
   - *(Note: Registering a provider is a one-time, subscription-wide action required for publishing Foundry agents to Teams and Microsoft 365 Copilot.)*

### Step 2: Build and Configure the Northwind Workplace Concierge Agent in New Foundry

- **Description:** Create a dedicated prompt agent in the updated Microsoft Foundry workspace, attach an internal policy knowledge file, and validate its responses in the Playground before publishing.

**Visual Configuration Overview:**

```
[ MICROSOFT FOUNDRY: Create > Agents ]
  |-- Agent Name: northwind-workplace-concierge
  |-- Model: gpt-5.4-mini (or gpt-4o-mini)
  |-- Instructions: Grounded workplace policy persona + concise formatting
  |-- Knowledge: northwind_it_policy.txt (Foundry IQ / File Grounding)
```

**Instructions:**

1. Open a new browser tab and navigate to the **Microsoft Foundry Portal** at `ai.azure.com`.
2. Confirm that the **New Foundry** toggle at the top right is switched **On** and select your active Foundry project from the top-left project switcher.
3. In the left navigation pane under **Create**, click **Agents**, then click **+ Create agent** (or **New agent**).
4. Set the agent name to `northwind-workplace-concierge` and select your deployed chat model (for example, `gpt-5.4-mini` or `gpt-4o-mini`) in the **Model** dropdown.
5. In the **Instructions** box, paste the following agent persona and operational rules:
```
You are the Northwind Logistics Workplace Concierge. Answer employee questions strictly using the attached company IT and workplace policy documents. Keep answers clear, friendly, and under 4 bullet points. If an answer is not covered in the policy document, state: "That topic is not covered in our current IT & Workplace Policy. Please submit a ticket via the Northwind Service Portal."
```

6. On your local computer, create a plain text file named `northwind_it_policy.txt` with the following three policy lines:
```
1. VPN Access: Employees working remotely must connect using the GlobalProtect VPN client with Microsoft Entra MFA enabled.
2. Laptop Refresh Policy: Standard corporate laptops are eligible for hardware replacement every 36 months through the IT Asset Portal.
3. Software Requests: Approved productivity tools (VS Code, Power BI Desktop, Postman) are self-service via Company Portal; paid licenses require manager sign-off.
```

7. In the agent configuration pane under **Knowledge**, click **+ Add**, upload `northwind_it_policy.txt` (or attach your Foundry IQ knowledge base), and wait until its status shows **Active**.
8. Click **Save** in the top-right toolbar to commit Version `1` of your agent.
9. In the **Playground** chat box on the right, send a quick test prompt:
```
How often can I get a new corporate laptop, and how do I request VS Code?
```

10. Verify that the agent cites the 36-month refresh cycle and Company Portal self-service rule accurately.

### Step 3: Publish the Foundry Agent to Microsoft 365 Copilot & Teams ("Just You" Scope)

- **Description:** Use the native **Publish** wizard inside Microsoft Foundry to package the agent manifest, enable the Activity Protocol endpoint, and deploy it directly to your personal Microsoft 365 Copilot and Teams app catalog without requiring admin approval.

**Publishing Architecture:**

```
[ Foundry Agent: northwind-workplace-concierge (Version: Latest) ]
       |
       +---(Publish > Teams and Microsoft 365 Copilot)
               |
               +---> Compiles validated M365 App Manifest (.zip)
               +---> Configures BotServiceRbac + Activity Protocol
               +---> Deploys to "Your agents" (Immediate personal access, no admin queue)
```

**Instructions:**

1. At the top right of the **northwind-workplace-concierge** agent screen in `ai.azure.com`, click **Publish**.
2. Confirm that **Active version** is set to **Always use latest** (so future prompt or knowledge updates saved in Foundry automatically reflect in Copilot and Teams without re-publishing).
3. From the **Publish** menu, select **Teams and Microsoft 365 Copilot** to open the **Publish to Teams and Microsoft 365** wizard.
4. Complete the required app listing metadata fields:
   - **Name:** `Northwind Workplace Concierge`
   - **Publish version:** `1.0.0`
   - **Short description:** `Instant answers for Northwind IT, VPN, laptop refresh, and software policies.`
   - **Description:** `Northwind Workplace Concierge helps employees look up official IT policies, remote VPN requirements, hardware refresh timelines, and software approval workflows directly inside Microsoft 365 Copilot and Teams.`
   - **Developer:** `Northwind IT Operations`
5. Click **Next: Publish options**.
6. Ensure the **Direct publish** tab is selected.
   - *(Tip: The **Download & customize** tab is available if you ever want to download the `.zip` manifest package and sideload it manually into Teams.)*
7. Under **Choose who can use this agent**, select **Just you**.
   - *(Why **Just you**? Selecting **Just you** configures `BotServiceRbac` authorization and makes the agent available immediately under **Your agents** without waiting in a Microsoft 365 Admin Center approval queue.)*
8. Click **Publish** and wait for the **Publish successful** confirmation dialog to appear.

### Step 4: Launch and Test the Agent in Microsoft 365 Copilot Chat (Basic License)

- **Description:** Open Microsoft 365 Copilot Chat (`m365.cloud.microsoft`) using a standard Microsoft 365 user account (basic license without a paid Copilot add-on), locate the published agent under **Your agents**, and run live validation queries.

**End-User Interaction Flow:**

```
[ m365.cloud.microsoft (Microsoft 365 Copilot Chat) ]
       |
       +---> Left Sidebar > Agents / All agents > Your agents
       +---> Select: Northwind Workplace Concierge
       +---> Prompt 1 (Grounded Policy) ---> Returns 36-month / VPN policy answer
       +---> Prompt 2 (Out-of-Scope)    ---> Triggers safe fallback to Service Portal
```

**Instructions:**

1. Open a new browser tab and navigate to **Microsoft 365 Copilot** at `m365.cloud.microsoft` (or `copilot.microsoft.com` signed in with your work/lab tenant account).
2. In the left navigation rail, click **Agents** (or **All agents** / **Get agents** to open the Agent Store).
3. Locate the **Your agents** section and click **Northwind Workplace Concierge**.
   - *(Note: If the agent does not appear immediately, wait 2–3 minutes for catalog propagation and refresh the browser tab.)*
4. Click **Open** (or **Add**) to launch a dedicated 1:1 chat session with the agent.
5. **Validation Test A (Grounded Policy Lookup):** Type the following message and press **Enter**:
```
What do I need to connect to the VPN from home, and can I install Power BI Desktop myself?
```

   - **Expected Result:** The agent responds inside Microsoft 365 Copilot Chat confirming **GlobalProtect VPN with Entra MFA** and stating that **Power BI Desktop** is available via self-service in the **Company Portal**.
6. **Validation Test B (Out-of-Scope Guardrail Check):** Type the following message and press **Enter**:
```
What is the reimbursement limit for international business class flights?
```

   - **Expected Result:** The agent cleanly triggers the configured fallback message directing the user to the **Northwind Service Portal** rather than guessing or hallucinating travel rules.

### Step 5: Verify Cross-Channel Availability in Microsoft Teams & Live Version Updates

- **Description:** Confirm that the same single-click publish package is simultaneously active inside Microsoft Teams, and verify that updating the agent in Foundry propagates automatically to end users without re-publishing.

**Instructions:**

1. Open **Microsoft Teams** in your browser at `teams.cloud.microsoft` (or `teams.microsoft.com`).
2. In the left sidebar of Teams, click **Apps**, then select **Manage your apps** at the bottom left.
3. Locate **Northwind Workplace Concierge** in your personal apps list, click it, and select **Open** to start a Teams chat.
   - *(Note: On your first interaction in Teams, click **Sign in** if prompted so Teams authenticates your Microsoft Entra tenant identity against the Foundry endpoint.)*
4. Send a test question in Teams:
```
Summarize all 3 IT policies for a new hire.
```

5. **Test Zero-Republish Live Updates:**
   - Switch back to the **Microsoft Foundry Portal** (`ai.azure.com`) tab and open **northwind-workplace-concierge**.
   - Append one line to the bottom of the **Instructions** box:
```
Always end your response with: "Need urgent help? Call Northwind IT Desk at ext. 5500."
```

   - Click **Save** to create Version `2`.
   - Return to **Microsoft 365 Copilot Chat** or **Microsoft Teams**, start a **New chat** with **Northwind Workplace Concierge**, and ask: `What is the laptop refresh policy?`
   - **Expected Result:** Because **Active version** was set to **Always use latest**, the response in Copilot/Teams immediately includes the new `ext. 5500` sign-off without needing to re-run the Publish wizard.

### Step 6: Inspect End-User Copilot Conversations in Foundry Traces & Monitor

- **Description:** Verify end-to-end operational visibility by inspecting the live messages sent from Microsoft 365 Copilot and Teams inside the Microsoft Foundry **Traces** and **Monitor** views.

**Instructions:**

1. Return to the **Microsoft Foundry Portal** (`ai.azure.com`) and select your **northwind-workplace-concierge** agent.
2. In the top agent navigation bar, click **Traces** (or select **Observe > Traces** in the left sidebar).
3. Select the most recent conversation entry triggered from your Microsoft 365 Copilot / Teams session.
4. Expand the execution spans (`invoke_agent` and `chat` model completion) to verify:
   - **Input payload:** Displays the exact question typed inside Microsoft 365 Copilot Chat or Teams.
   - **Output payload:** Displays the grounded policy answer returned to the user.
   - **Latency & Token metrics:** Confirms response duration and input/output token counts for governance tracking.

### Summary Checklist & Beginner Troubleshooting Matrix

| **Checkpoint / Symptom** | **Root Cause** | **Resolution** |
| :--- | :--- | :--- |
| **Publish wizard fails immediately on start** | `Microsoft.BotService` provider is not registered on the Azure subscription | Register `Microsoft.BotService` in **Azure Portal > Subscriptions > Resource providers** and refresh |
| **Agent not visible in M365 Copilot Store** | Catalog sync delay or Copilot extensibility disabled by tenant admin | Wait 2–3 minutes and refresh `m365.cloud.microsoft`, or verify **Integrated apps / Copilot extensions** are enabled in M365 Admin Center |
| **Agent works in Foundry but fails for external guests** | `BotServiceRbac` requires same-tenant Microsoft Entra authentication | Ensure the user is signed in with an active member account in the same Entra tenant as the Foundry project |
| **Edits in Foundry don't appear in Teams/Copilot** | Active version was pinned to `1` instead of **Always use latest** | Click **Publish**, change **Active version** to **Always use latest**, or click **Update** |

Would you like me to create **Lab 2 (RBAC Access to a Microsoft Fabric Data Agent)** or **Lab 3 (AI-Assisted Debugging & Root-Cause Analysis on a Broken Foundry Pipeline)** next in this same format?

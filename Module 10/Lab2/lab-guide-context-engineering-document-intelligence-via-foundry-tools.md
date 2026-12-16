# Lab Guide: Context Engineering & Document Intelligence via Foundry Tools (UI-Only, Zero-Cost)

A compact, UI-only end-to-end lab with zero manual copy-paste breaks: Azure Document Intelligence (Free F0) connects directly into Microsoft Foundry (`ai.azure.com`) as a live Foundry Tool, parsing an attached PDF on the fly under a Context-Engineered System Prompt.

## 1. Lab Overview & Unbroken Architecture

**Core Concept:** Instead of manually copying text between portals, Microsoft Foundry connects directly to your Azure Document Intelligence (Free F0) resource as an active tool. When you attach a raw PDF in the Foundry Playground, the context-engineered system prompt instructs the model to invoke the Document Intelligence tool first—converting tables and key-value fields into structured layout context before answering.

**Constraints Met:**

* **Zero Fabric Capacity:** No Microsoft Fabric capacity used.
* **Zero New Resource Groups:** Reuses an existing Azure Resource Group.
* **Free / Basic Tier Resources:** Uses Azure Document Intelligence Free (F0) pricing tier (up to 500 pages/month free) and an existing Microsoft Foundry project (`gpt-5.4-mini` Max response tokens = 800).
* **Unbroken UI Flow:** Every step—resource provisioning, studio verification, Foundry tool binding, direct PDF upload, and audit verification—runs natively through web UIs with no manual text copy-paste between tools.

**Unbroken Pipeline:**

| Stage | Portal / UI | Connection Mechanism | Outcome |
| :--- | :--- | :--- | :--- |
| **1. Provision & Verify Parser** | Azure Portal + Document Intelligence Studio | Free F0 resource (`docintel-foundry-lab`) in existing RG | Live endpoint & verified sample invoice PDF ready |
| **2. Bind Live Foundry Tool** | Microsoft Foundry (`ai.azure.com`) -> Tools | Direct connection to `docintel-foundry-lab` (Endpoint + Key) | Foundry runtime can invoke Document Intelligence directly |
| **3. Context-Engineered Execution** | Foundry Chat / Agent Playground | System Prompt + Direct PDF Attachment | Tool parses PDF layout live -> model outputs cited, verified answers |

## 2. Part 1: Provision & Verify Document Intelligence (Free F0, Existing RG)

### Step 2.1: Create Free-Tier (F0) Document Intelligence in Existing Resource Group

**Action:**

1. Open Azure Portal (`portal.azure.com`), search for **Document intelligence**, and click **Create**.
2. Under **Resource Group**, select your existing Resource Group (do not click Create new).
3. Set **Region** to match your Foundry project region (e.g., East US), set **Name** to `docintel-foundry-lab`, and select **Pricing tier: Free F0 (500 Pages per month)**.
4. Click **Review + create** -> **Create**. Once deployed, open `docintel-foundry-lab` -> **Keys and Endpoint**, and note the **Endpoint** and **Key 1**.

**Why we did this step:** Reuses existing Resource Group permissions without creating new resource groups and provisions Azure Document Intelligence at zero cost on the Free F0 tier.

### Step 2.2: Verify Layout Parsing & Download Sample PDF in Document Intelligence Studio

**Action:**

1. On the resource Overview page, click **Go to Document Intelligence Studio**, sign in, Click on **Open it here** and Click on **Layout**.
2. Select your subscription, existing Resource Group, and `docintel-foundry-lab`
3. Then click **Run analysis** on the built-in Sample document to confirm the F0 resource processes pages cleanly.
4. Find the sample invoice PDF in Artefacts (`Sample Invoice_M10L2.pdf`), so you can attach the raw file directly inside Foundry in Part 2.

**Why we did this step:** Confirms the Free F0 resource is active and gives you the exact source PDF to feed directly into your connected Foundry pipeline—without manually copying extracted text across portals.

## 3. Part 2: Connect Tool, Engineer Context & Run Live in Microsoft Foundry (UI-Only)

### Step 3.1: Connect `docintel-foundry-lab` Directly as a Foundry Tool

**Action:**

1. Open Microsoft Foundry Portal (`ai.azure.com`), open your existing Foundry project, and **Create an Agent**, Name it `docintel-audit-agent` .
2. Select `gpt-5.4-mini` under **Model**.
3. In the setup panel, click **+ Add** under **Tools** -> Click on **Custom** -> select **OpenAPI tool** -> Click on **Create**.
   * **Name:** `document_intelligence_invoice`
   * **Description:** `Analyzes invoice documents using Azure Document Intelligence prebuilt-invoice model to extract line items, totals, and fields.`
   * **Authentication method:** Change from Anonymous to **API key**
   * **Connection:** Click **Create a new connection**, name it `docintel-foundry-conn` ,
   * **Connection name:** `docintel-foundry-conn` (already entered)
   * **Authentication type:** API key (already selected)
   * **Target URL:** Your `docintel-foundry-lab` Endpoint from Azure Portal (for example, `https://docintel-foundry-lab.cognitiveservices.azure.com` — without a trailing slash)
   * **Key name 1:** `Ocp-Apim-Subscription-Key`
   * **Key value 1:** Paste **Key 1** from `docintel-foundry-lab` → Keys and Endpoint in Azure Portal
4. Click on **Create Connection**.
5. **OpenAPI 3.0+ schema:** Paste the JSON schema below (replacing `<YOUR-ENDPOINT-HOST>` with your exact `docintel-foundry-lab` host, e.g., `docintel-foundry-lab.cognitiveservices.azure.com`), then click **Create tool**

```json
{
  "openapi": "3.0.1",
  "info": {
    "title": "Azure Document Intelligence",
    "version": "2024-11-30"
  },
  "servers": [
    {
      "url": "https://<YOUR-ENDPOINT-HOST>"
    }
  ],
  "paths": {
    "/documentintelligence/documentModels/prebuilt-invoice:analyze": {
      "post": {
        "operationId": "analyzeInvoice",
        "summary": "Analyze an invoice document from a URL using Azure Document Intelligence prebuilt-invoice model",
        "parameters": [
          {
            "name": "api-version",
            "in": "query",
            "required": true,
            "schema": {
              "type": "string",
              "default": "2024-11-30"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "urlSource": {
                    "type": "string",
                    "description": "Publicly accessible URL of the invoice PDF or image"
                  }
                },
                "required": ["urlSource"]
              }
            }
          }
        },
        "responses": {
          "202": {
            "description": "Analyze operation accepted"
          }
        }
      }
    }
  },
  "components": {
    "securitySchemes": {
      "apiKeyHeader": {
        "type": "apiKey",
        "name": "Ocp-Apim-Subscription-Key",
        "in": "header"
      }
    }
  },
  "security": [
    {
      "apiKeyHeader": []
    }
  ]
}
```

6. Once created, click **Save** on `docintel-audit-agent` in the top-right bar so the OpenAPI tool binding persists before testing (Remove Web Search Tool).

**Why we did this step:** Creates a direct, live integration between Microsoft Foundry and your F0 Document Intelligence resource so the model parses attached files automatically instead of relying on manual copy-paste.

### Step 3.2: Configure Context-Engineered System Instructions (Tool-Routing + Grounding)

**Action:**

1. In the **Instructions (System prompt)** box, paste the structured context-engineering template below (no static document text needed) and click **Save**:

```markdown
# ROLE
You are an Enterprise Document Audit Assistant.
# CONTEXT & TOOL ROUTING PROTOCOL
1. Whenever the user attaches a PDF, scan, or image, ALWAYS invoke the connected Azure Document Intelligence tool first to extract layout-preserved Markdown, tables, and key-value fields before answering.
2. Treat the structured output returned by the Document Intelligence tool as your sole authoritative # CONTEXT.
# GROUNDING & OUTPUT CONSTRAINTS
1. Answer strictly using the extracted fields, line items, dates, and totals returned by the tool.
2. If a requested field is missing from the tool output, respond: "Not found in the provided document."
3. Never estimate or extrapolate numbers. Present multi-row line items in a clean Markdown table.
```

**Why we did this step:** Uses Context Engineering to control how context enters the window—forcing tool-first structured extraction over raw text guessing, and bounding model responses strictly to tool-verified facts.

### Step 3.3: Attach Raw PDF Directly in Chat & Run Live Audit Queries

**Action:**

1. In the Foundry Chat input box, click the **Attach file (paperclip)** icon and upload the sample invoice PDF from Step 2.2 directly into the conversation.
2. Send these two prompts sequentially and observe the tool invocation indicator in the chat trace:
   * **Live Tool Extraction & Math Verification:** `"Parse this attached invoice using Document Intelligence, extract the vendor name, invoice date, and all line items into a Markdown table, and verify if the line items sum to the stated total."`
   * **Hallucination Guardrail Verification:** `"What is the vendor's SWIFT/IBAN bank routing code and late-payment penalty percentage?"`

**Why we did this step:** Proves a completely unbroken end-to-end pipeline—Foundry invokes the connected `docintel-foundry-lab` tool on the raw PDF in real time, accurately extracts multi-row tables via layout context, and refuses to hallucinate missing fields.
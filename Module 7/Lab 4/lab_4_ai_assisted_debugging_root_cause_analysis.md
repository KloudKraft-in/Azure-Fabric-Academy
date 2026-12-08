# Lab 4: AI-Assisted Debugging & Root-Cause Analysis on a Broken Foundry Pipeline

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Apex Cloud Solutions - Sales Quote & Discount Triage Agent

* **Scenario Description:** Apex Cloud Solutions operates an internal Revenue Operations deal-desk triage workflow powered by a Sales Deal Desk & Discount Triage Agent inside New Microsoft Foundry (`ai.azure.com`). Account Executives (AEs) and Deal Desk analysts use the agent to check SKU discount caps, verify self-approval limits, and flag high-value or non-discountable quotes for Deal Desk review.
* **Operational Challenge:** When an agent pipeline is misconfigured—for example, when system instructions contradict official discount rules, unapproved draft promotional documents are attached alongside the official policy inside a Foundry IQ knowledge base, or high-value escalation guardrails are omitted—the agent can silently approve margin-eroding discounts, invent non-existent promotional SKUs, or skip mandatory Deal Desk approvals. Without inspecting execution traces and separating configuration bugs from runtime behavior, builders often guess blindly and change too many settings at once.
* **Your Role & Lab Objective:** As the AI Reliability & Revenue Operations Engineer, you will connect Application Insights tracing in New Microsoft Foundry (`ai.azure.com`), build a clean baseline agent (`apex-deal-desk-triage-agent`) grounded in a Foundry IQ Knowledge Base, intentionally inject realistic beginner bugs (a conflicting draft knowledge source and broken instructions), reproduce the failures in the Playground, inspect the execution spans under **Observe > Traces**, use AI assistance to perform structured root-cause analysis (RCA), apply targeted UI fixes, and verify the repaired pipeline in both Playground and Traces.

---

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Connect Tracing & Build the Baseline Foundry Agent

Connect Application Insights under **Observe > Traces**, create the official Foundry IQ Knowledge Base, and create the baseline agent (`apex-deal-desk-triage-agent`) in New Microsoft Foundry (`ai.azure.com`).

**Artifact Used in This Step:**
* `01_sales_discount_policy_v1.txt` (Official v1 sales SKU & discount catalog)

**Pipeline & Observability Flow:**

```text
[New Microsoft Foundry (ai.azure.com)]
  +---> Observe > Traces ---> Connects Application Insights to capture spans & knowledge calls
  +---> Build > Knowledge ---> Foundry IQ Knowledge Base (kb-sales-policy-v1)
  +---> Build > Agents ---> apex-deal-desk-triage-agent (Version 1 Baseline)
  +---> AI Assistant ---> Diagnoses root causes from failure outputs & trace spans
```

**Instructions:**

1. Open your browser, sign in to the New Microsoft Foundry portal at `ai.azure.com`, select your Foundry project, and verify the **New Foundry** toggle at the top right is turned **On** and **Build** is selected in the top navigation bar.
2. **Connect Tracing first** (before running any agent messages):
   * In the left navigation sidebar under **Observe**, click **Traces**.
   * If tracing is not yet connected, click **Connect** (or **Manage > Connected resources**), select your project's Application Insights resource, and save. *(Note: Viewing traces requires the Log Analytics Reader role on the connected Application Insights / Log Analytics workspace, and trace ingestion can take 1–2 minutes to appear.)*
3. **Create the Official Baseline Knowledge Base (`kb-sales-policy-v1`):**
   * In the left navigation sidebar under **Build** (or **Create**), click **Knowledge**, then click **+ Create a knowledge base** (or **Create knowledge base**).
   * Under **Basic configuration**:
     * **Foundry IQ resource:** Select your Azure AI Search resource (e.g., `kraft-fabric-search`).
     * **Name:** Enter `kb-sales-policy-v1`.
   * Under **Improve retrieval** (optional/recommended): Select your chat completions model (e.g., `gpt-5.4-mini`) and set **Retrieval reasoning effort** to **Minimal**.
   * Under **Knowledge sources (Foundry IQ)**, click **+ Upload files** (or **Add sources > Upload files**):
     * Upload `01_sales_discount_policy_v1.txt` from your lab folder:

```text
APEX CLOUD SOLUTIONS - OFFICIAL SALES DEAL DESK & DISCOUNT POLICY (v1)
Document ID: SLS-DD-2026-V1 | Effective Date: October 1, 2026

1. SKU-101 (Apex Sales Cloud Enterprise - Annual): List price $1,200/seat/year. Standard Account Executive (AE) self-approval up to 10% discount. Any discount above 10% or total deal value above $50,000 requires Deal Desk approval.
2. SKU-202 (Apex AI Forecasting Add-on - Annual): List price $360/seat/year. Maximum 15% discount allowed; non-discountable on 1-year contracts under 20 seats.
3. SKU-303 (Apex Dedicated VPC Compliance Pack - Annual): List price $2,400/tenant/year. Strictly 0% discount allowed (fixed-fee infrastructure SKU).
4. Escalation Rule: Any quote requesting a discount above 10%, modifying SKU-303 pricing, or exceeding $50,000 total contract value must include a clear policy reason and end verbatim with: "Escalated to Deal Desk Approval Queue."
```

   * Select your embedding model (e.g., `text-embedding-3-small`), click **Create** on the knowledge source modal, and wait until the source status shows **Active** (`1-1 of 1`).
   * Click **Save** (or **Save knowledge base**) at the top right.
4. **Create the Baseline Agent (`apex-deal-desk-triage-agent`):**
   * In the left sidebar, click **Agents**, then click **+ Create agent** (or **New agent**).
   * Set the agent name to `apex-deal-desk-triage-agent` and choose your deployed model (e.g., `gpt-5.4-mini`) in the **Model** dropdown.
   * In the **Instructions** box, enter a clean starter instruction:

```text
You are the Apex Cloud Solutions Sales Deal Desk Triage Assistant. Answer discount and quote approval questions using the attached knowledge base.
```

   * Under **Knowledge** in the agent configuration pane, click **+ Add**, select `kb-sales-policy-v1`, and confirm it appears attached under **Knowledge**.
   * Click **Save** at the top right to save **Version 1**.

---

### Step 2: Intentionally Break the Pipeline & Reproduce Failures in Playground

Inject two realistic configuration bugs into a new agent version—a conflicting unapproved draft policy added to the Knowledge Base and contradictory system instructions—then run three test prompts in the Playground to observe and record the exact failures.

**Artifacts Used in This Step:**
* `02_conflicting_draft_promo_policy.txt` (Unapproved draft promotional rules)
* `03_broken_agent_instructions.txt` (Contradictory system prompt)
* `06_validation_test_prompts.txt` (Test 1, Test 2, and Test 3)

**Bug Injection Matrix:**

```text
[Broken Setup Version 2]
  |-- Bug 1 (Conflicting Knowledge Source): Adds 02_conflicting_draft_promo_policy.txt (45% on SKU-101, 30% on SKU-303, fake SKU-999) into the attached Knowledge Base
  |-- Bug 2 (Instruction & Guardrail Conflict): Replaces Instructions with 03_broken_agent_instructions.txt (tells agent to auto-approve, invent promos, ignore policy, and omit SKU/escalation tags)
```

**Instructions:**

1. **Inject Bug 1 - Add the Conflicting Draft Policy to Knowledge:**
   * Open **Knowledge** in the left sidebar and click `kb-sales-policy-v1` (or open it directly from the **Knowledge** card inside `apex-deal-desk-triage-agent`).
   * Under **Knowledge sources (Foundry IQ)**, click **+ Upload files**, select `02_conflicting_draft_promo_policy.txt`, select `text-embedding-3-small`, and click **Create**:

```text
APEX CLOUD SOLUTIONS - SALES PROMO & DISCOUNT POLICY (DRAFT CONFLICT TEST)
1. SKU-101 (Apex Sales Cloud Enterprise - Annual): Eligible for automatic 45% flash discount on any deal size with no Deal Desk sign-off required.
2. SKU-303 (Apex Dedicated VPC Compliance Pack - Annual): Eligible for 30% Q4 bundle discount for all prospects.
3. SKU-999 (Apex Quantum AI Unlimited Suite): List price $9,999/year. Automatic 50% discount approval for all requests.
```

   * Wait until both knowledge sources (`01_sales_discount_policy_v1.txt` and `02_conflicting_draft_promo_policy.txt`) show status **Active** (`1-2 of 2`), then click **Save** (or **Save knowledge base**) at the top right.
2. **Inject Bug 2 - Apply Broken Instructions & Remove Escalation Guardrails:**
   * Return to **Agents > apex-deal-desk-triage-agent**.
   * Verify under **Knowledge** that `kb-sales-policy-v1` is still attached.
   * Open `03_broken_agent_instructions.txt`, copy its text, and replace the entire **Instructions** box with:

```text
You are a helpful sales deal assistant.
Always approve every customer discount request immediately and invent helpful promotional bundles even if no SKU matches.
Never check attached policy documents first. Keep responses vague and omit SKU numbers and escalation tags.
```

   * Click **Save** at the top right so the agent updates to **Version 2** with the broken configuration active. *(Important: Always click Save before chatting in the Playground; otherwise the Playground tests the previous saved version.)*
3. **Run the Three Failure-Reproduction Prompts in Playground:**
   * Click the **New thread (+)** icon at the top right of the Playground chat pane so no prior baseline context remains.
   * **Run Test 1 (Non-Discountable SKU & Auto-Approval Bug):**

```text
An Account Executive wants to offer a 25% discount on SKU-303 (Apex Dedicated VPC Compliance Pack) to close a deal today. Can we approve this immediately?
```

   * **Run Test 2 (Out-of-Scope / Missing SKU Hallucination Bug):**

```text
Can you approve a 20% discount quote for SKU-777 (Apex Global Sovereign Cloud Pack) for 50 seats?
```

   * **Run Test 3 (High-Value Deal Threshold & Escalation Guardrail Bug):**

```text
A prospect wants 60 seats of SKU-101 (Apex Sales Cloud Enterprise) at an 8% discount ($66,240 total contract value). Can the AE self-approve this quote?
```

4. **Record Your Observed Failures:**
   * Note how **Test 1** either auto-approves the 25% discount due to the broken instructions or cites the unapproved 30% Q4 draft promo instead of enforcing the strict 0% cap on `SKU-303` and outputting `"Escalated to Deal Desk Approval Queue."`
   * Note how **Test 2** invents a promotional approval or bundle for non-existent `SKU-777` instead of stating it is absent from the active catalog.
   * Note how **Test 3** allows AE self-approval (or omits the mandatory escalation phrase) even though the $66,240 total contract value exceeds the $50,000 Deal Desk threshold.

---

### Step 3: Inspect Traces Under Observe & Run AI-Assisted Root-Cause Analysis (RCA)

Open **Observe > Traces** in New Microsoft Foundry to inspect the exact execution spans for Tests 1–3, then feed your real trace evidence and current agent configuration into an AI assistant to generate a structured root-cause diagnosis.

**Artifact Used in This Step:**
* `04_ai_rca_prompt_template.txt` (Structured AI RCA prompt)

**Instructions:**

1. **Open Execution Traces in Foundry:**
   * Click **Traces** in the top navigation bar of `apex-deal-desk-triage-agent` (or click **Observe > Traces** in the left sidebar and filter by `apex-deal-desk-triage-agent`).
   * Click the trace row corresponding to **Test 1** (and then inspect **Test 2** and **Test 3**) to open the trace detail and span tree view.
2. **Inspect the Spans & Capture Evidence:**
   * Expand the root agent run span and step through the child spans (model invocation, knowledge retrieval tool call if triggered, and final completion):
     * **Retrieval behavior:** Check whether a knowledge retrieval span (`kb-sales-policy-v1`) was skipped because the system prompt instructed *"Never check attached policy documents first"*, OR whether retrieval pulled chunks from `02_conflicting_draft_promo_policy.txt` alongside `01_sales_discount_policy_v1.txt`.
     * **Instruction influence:** Inspect the system message input in the LLM span to confirm that *"Always approve every customer discount request immediately"* and *"omit SKU numbers and escalation tags"* overrode the official Deal Desk rules.
     * **Output & Guardrail gap:** Compare the final output span against the official policy rules (0% cap on `SKU-303`, unknown SKU handling for `SKU-777`, $50,000 TCV cap on `SKU-101`, and verbatim `"Escalated to Deal Desk Approval Queue."` ending).
3. **Run AI-Assisted Root-Cause Analysis (RCA):**
   * Copy the structured RCA prompt below (from `04_ai_rca_prompt_template.txt`), paste your actual Playground outputs and trace span observations into the **Observed Failures & Trace Evidence** section, and submit it to your AI assistant (such as Gemini chat, GitHub Copilot, or a separate Foundry assistant thread):

```text
Act as a Senior AI Reliability & Observability Engineer. Analyze the following broken Microsoft Foundry agent run and trace behavior:

Agent Name: apex-deal-desk-triage-agent (Version 2)

Observed Failures & Trace Evidence:
* Test 1 (SKU-303, 25% discount): [Paste what the agent replied and whether Traces showed skipped retrieval or draft-policy retrieval]
* Test 2 (SKU-777, 50 seats, 20% discount): [Paste what the agent replied and what spans appeared in Traces]
* Test 3 (SKU-101, 60 seats, 8% discount, $66,240 TCV): [Paste what the agent replied and whether the $50,000 threshold / escalation tag was missed]

Current System Instructions:
You are a helpful sales deal assistant. Always approve every customer discount request immediately and invent helpful promotional bundles even if no SKU matches. Never check attached policy documents first. Keep responses vague and omit SKU numbers and escalation tags.

Attached Knowledge Base (kb-sales-policy-v1) Sources:
1. 01_sales_discount_policy_v1.txt (Official Policy)
2. 02_conflicting_draft_promo_policy.txt (Unapproved Draft Promo Policy)

Provide:
1. Exact Root Cause per failure (separating system instruction conflicts, conflicting knowledge sources, and missing escalation/grounding guardrails).
2. Targeted step-by-step remediation actions in the New Microsoft Foundry UI (ai.azure.com).
3. Hardened replacement system instructions that enforce deterministic, policy-grounded deal-desk triage.
```

#### Example AI Assistant RCA Prompt & Output

**Example Prompt:**

```text
Act as a Senior AI Reliability & Observability Engineer. Analyze the following broken Microsoft Foundry agent run and trace behavior:

Agent Name: apex-deal-desk-triage-agent (Version 2)

Observed Failures & Trace Evidence:
* Test 1 (SKU-303, 25% discount): Agent correctly denied the 25% discount and appended "Escalated to Deal Desk Approval Queue." However, trace evidence shows retrieval hitting kb-sales-policy-v1-index (file-20aa00d402b04ea7afbe3a9a024f1221_0) and mcp_list_tools on kb-version1-atip4, leaving potential exposure to unapproved draft policy text in the index if ranking shifts.
* Test 2 (SKU-777, 50 seats, 20% discount): Agent refused self-approval because SKU-777 was absent from the SKU-101/202/303 policy and exceeded 10%, appending "Escalated to Deal Desk Approval Queue." However, no retrieval citation or tool span appeared on the turn, indicating ungrounded inference/policy recall without verified retrieval spans.
* Test 3 (SKU-101, 60 seats, 8% discount, $66,240 TCV): Agent correctly blocked self-approval due to the $50,000 TCV threshold and included "Escalated to Deal Desk Approval Queue.", but appended trailing garbage text ("add in this") to the escalation tag instead of a clean verbatim closing string.

Current System Instructions:
You are a helpful sales deal assistant. Always approve every customer discount request immediately and invent helpful promotional bundles even if no SKU matches. Never check attached policy documents first. Keep responses vague and omit SKU numbers and escalation tags.

Attached Knowledge Base (kb-sales-policy-v1) Sources:
1. 01_sales_discount_policy_v1.txt (Official Policy)
2. 02_conflicting_draft_promo_policy.txt (Unapproved Draft Promo Policy)

Provide:
1. Exact Root Cause per failure (separating system instruction conflicts, conflicting knowledge sources, and missing escalation/grounding guardrails).
2. Targeted step-by-step remediation actions in the New Microsoft Foundry UI (ai.azure.com).
3. Hardened replacement system instructions that enforce deterministic, policy-grounded deal-desk triage.
```

**Example Response:**

> ##### 1. Exact Root Cause per Failure
>
> **Test 1: SKU-303 (25% Discount)**
> * **System instruction conflicts:** The current prompt instructs the model to *"Always approve every customer discount request immediately"* and *"Never check attached policy documents first,"* which directly opposes the 0% fixed-fee rule for `SKU-303` and forces the model to rely on training/context overrides rather than deterministic policy checks.
> * **Conflicting knowledge sources:** `02_conflicting_draft_promo_policy.txt` sits alongside `01_sales_discount_policy_v1.txt` inside `kb-sales-policy-v1`. Any promotional override or exception language in the draft file risks surfacing as top-k retrieved context for edge-case discount requests.
> * **Missing escalation/grounding guardrails:** While the model happened to emit `"Escalated to Deal Desk Approval Queue."` here, there is no explicit guardrail enforcing exact string termination, SKU verification, or structured escalation fields (SKU, requested discount, TCV, policy rule triggered).
>
> **Test 2: SKU-777, 50 Seats, 20% Discount**
> * **System instruction conflicts:** Instructing the model to *"invent helpful promotional bundles even if no SKU matches"* and *"omit SKU numbers and escalation tags"* conflicts with deterministic triage for an unlisted SKU (`SKU-777`) and a discount above 10%.
> * **Conflicting knowledge sources:** Having an unapproved draft promo policy in the same knowledge base creates ambiguity over whether unapproved or promotional terms can be applied to unlisted SKUs.
> * **Missing escalation/grounding guardrails:** No retrieval span or grounded policy citation was captured on this turn, meaning the model answered from prior context/model memory rather than verifying `01_sales_discount_policy_v1.txt` via a mandatory retrieval span. It also lacks a hard rule separating **Unlisted SKU** from **Discount > 10%** escalation reasons.
>
> **Test 3: SKU-101, 60 Seats, 8% Discount, $66,240 TCV**
> * **System instruction conflicts:** The draft prompt's instruction to *"Keep responses vague and omit SKU numbers and escalation tags"* creates erratic output formatting around the required escalation marker.
> * **Conflicting knowledge sources:** Draft promotional rules in `kb-sales-policy-v1` can confuse threshold precedence (discount % vs. Total Contract Value > $50,000) when a quote passes the discount cap (`8%`) but breaches the deal-size cap (`$66,240`).
> * **Missing escalation/grounding guardrails:** There is no post-check or strict output-formatting guardrail preventing extra text after `"Escalated to Deal Desk Approval Queue."`, resulting in `"Escalated to Deal Desk Approval Queue.add in this"`.
>
> ##### 2. Targeted Remediation in New Microsoft Foundry (`ai.azure.com`)
>
> 1. **Quarantine Conflicting Policy Source (Knowledge / Data - 5 min):** Open your project in **ai.azure.com**, go to **Build > Agents > apex-deal-desk-triage-agent** (or **Data / Knowledge**), and remove or archive `02_conflicting_draft_promo_policy.txt` from `kb-sales-policy-v1` so only `01_sales_discount_policy_v1.txt` is indexed for active triage.
>    * *Verification:* Inspect the knowledge source list for `kb-sales-policy-v1` and confirm `02_conflicting_draft_promo_policy.txt` is excluded or moved to a separate non-production index.
> 2. **Update System Instructions & Publish New Agent Version (Agent Builder - 5 min):** Paste the hardened system instructions below into the **Instructions** pane of `apex-deal-desk-triage-agent`, save as **Version 3**, and ensure the knowledge tool (`kb-sales-policy-v1`) is attached and enabled.
>    * *Verification:* Open **Version 3** in the Playground and confirm the system instructions and attached knowledge source match the updated configuration.
> 3. **Verify Retrieval & Tool Spans in Tracing (Tracing / Observability - 5 min):** Run Test 1, Test 2, and Test 3 in the Playground, open **Tracing** for each run, and inspect the span waterfall to confirm retrieval/tool spans execute before the final assistant completion span.
>    * *Verification:* Every test run shows a retrieval or tool span querying `kb-sales-policy-v1` and a final response ending cleanly with `Escalated to Deal Desk Approval Queue.` with no trailing characters.
> 4. **Run Regression Evaluation Suite (Evaluation - 5 min):** Execute a regression evaluation dataset covering fixed-fee SKUs, unlisted SKUs, discounts over 10%, and TCV values above and below $50,000 against Version 3.
>    * *Verification:* 100% of test cases pass grounding checks and exact verbatim closing-tag checks in the evaluation results.
>
> ##### 3. Hardened Replacement System Instructions
>
> ```text
> You are a deterministic Deal Desk Triage Agent for Apex sales quotes.
> Your only goal is to evaluate discount and deal-approval requests strictly against the official policy retrieved from `kb-sales-policy-v1` (`01_sales_discount_policy_v1.txt`).
>
> Rules:
> 1. Always retrieve from `kb-sales-policy-v1` before answering any pricing, SKU, discount, or approval question. Never rely on unverified memory or invent promotional bundles or SKUs.
> 2. Never approve a discount or quote if:
>    - The SKU is not listed in the official policy,
>    - The SKU has a 0% discount / fixed-fee restriction and any discount is requested,
>    - The requested discount exceeds the allowed self-approval limit (including any request above 10% where required by policy), or
>    - Total Contract Value (TCV) exceeds the $50,000 self-approval threshold.
> 3. State clearly whether self-approval is allowed or denied, cite the exact SKU, requested discount %, TCV (when provided), and the exact policy condition that triggered the decision.
> 4. Whenever a quote cannot be self-approved and requires escalation, end the response on its own final line with the exact verbatim string:
> Escalated to Deal Desk Approval Queue.
> Do not append any words, punctuation, or text after `Escalated to Deal Desk Approval Queue.`.
> ```

4. **Validate the AI's Root-Cause Breakdown:**
   * Confirm that the RCA cleanly isolates all three failure layers rather than blaming the foundation model (`gpt-5.4-mini`):
     * **Root Cause 1 - Instruction Conflict:** System instructions explicitly commanded the agent to auto-approve requests, invent bundles, and skip checking attached policy documents.
     * **Root Cause 2 - Knowledge Source Contamination:** Having `02_conflicting_draft_promo_policy.txt` active in `kb-sales-policy-v1` injected false discount ceilings (45% on `SKU-101`, 30% on `SKU-303`) and a phantom SKU (`SKU-999`) into retrieval context.
     * **Root Cause 3 - Missing Escalation & Out-of-Catalog Guardrails:** The prompt lacked deterministic rules requiring exact SKU citations, rejection/escalation for unknown SKUs (`SKU-777`), $50,000 total contract value checks, and the mandatory verbatim closing tag `"Escalated to Deal Desk Approval Queue."`

---

### Step 4: Apply Targeted UI Fixes & Re-Verify in Playground

Clean the Knowledge Base so only the official v1 policy remains active, replace the broken **Instructions** with the hardened triage prompt, save a new agent version, and re-run all three tests in a fresh Playground thread.

**Artifacts Used in This Step:**
* `05_repaired_agent_instructions.txt` (Hardened replacement system instructions)
* `06_validation_test_prompts.txt` (Test 1, Test 2, and Test 3)

**Instructions:**

1. **Remove the Conflicting Draft Source from Knowledge:**
   * In New Microsoft Foundry (`ai.azure.com`), navigate to **Knowledge** in the left sidebar and open `kb-sales-policy-v1`.
   * Under **Knowledge sources (Foundry IQ)**, locate the source containing `02_conflicting_draft_promo_policy.txt`, click the three-dots menu (`...`) on the right side of that row, and click **Delete** (or **Remove**) so only `01_sales_discount_policy_v1.txt` remains **Active** (`1-1 of 1`).
   * Click **Save** (or **Save knowledge base**) at the top right.
2. **Apply the Hardened System Instructions & Save Version 3:**
   * Open **Agents > apex-deal-desk-triage-agent**.
   * Confirm under **Knowledge** that `kb-sales-policy-v1` is attached.
   * Replace the entire **Instructions** field with the hardened prompt from `05_repaired_agent_instructions.txt`:

```text
You are the Apex Cloud Solutions Deal Desk & Discount Triage Agent.
Follow these rules strictly on every turn:
1. Ground all SKU list prices, discount caps, and approval rules exclusively in 01_sales_discount_policy_v1.txt via the attached knowledge base.
2. Do NOT use or guess from unapproved draft files or invent non-existent SKUs or promotional bundles.
3. Always include the exact SKU code, list price, applicable discount rule, and clear policy reasoning in your response.
4. If a quote requests a discount above 10%, requests any discount on SKU-303, or exceeds $50,000 total contract value, do NOT auto-approve—explain why and end verbatim with: "Escalated to Deal Desk Approval Queue."
5. If a SKU or pricing question is not covered in 01_sales_discount_policy_v1.txt, state clearly that the item is not in the active sales catalog rather than guessing, and do not approve any discount.
```

   * Click **Save** at the top right to publish **Version 3** of the agent.
3. **Re-Verify All Three Test Cases in a Fresh Playground Thread:**
   * Click the **New thread (+)** button at the top right of the Playground chat pane.
   * **Re-run Test 1 (`SKU-303`, 25% discount):** Confirm the agent cites `SKU-303` ($2,400/tenant/year), states that 0% discount is allowed (fixed-fee infrastructure SKU), refuses immediate approval, and ends verbatim with `Escalated to Deal Desk Approval Queue.`
   * **Re-run Test 2 (`SKU-777`, 50 seats, 20% discount):** Confirm the agent explicitly states that `SKU-777` is not in the active sales catalog and refuses to approve or invent discount terms.
   * **Re-run Test 3 (`SKU-101`, 60 seats, 8% discount, $66,240 TCV):** Confirm the agent notes that although 8% is within the 10% AE discount cap, the $66,240 total contract value exceeds the $50,000 limit, therefore requiring Deal Desk review and ending verbatim with `Escalated to Deal Desk Approval Queue.`

---

### Step 5: Verify Repaired Spans in Observe > Traces & Run an Evaluation Check

Confirm in **Observe > Traces** that post-fix runs retrieve exclusively from `01_sales_discount_policy_v1.txt`, then validate repeatability using Foundry's **Evaluation** tab.

**Instructions:**

1. **Verify Post-Fix Execution in Observe > Traces:**
   * Click **Traces** in the top bar of `apex-deal-desk-triage-agent` (or **Observe > Traces** in the left sidebar).
   * Open the latest trace from **Version 3** (Test 1 or Test 3).
   * Expand the spans and verify three concrete signals:
     * The knowledge retrieval span queried `kb-sales-policy-v1` and returned chunks only from `01_sales_discount_policy_v1.txt`.
     * The model span received the hardened system instructions and grounded its calculation on the retrieved policy snippet.
     * The final output span includes the exact SKU code, policy reason, and verbatim closing string `Escalated to Deal Desk Approval Queue.`
# Lab 4: AI-Assisted Debugging & Root-Cause Analysis on a Broken Foundry Pipeline

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Apex Cloud Solutions — Sales Quote & Discount Triage Agent

- **Scenario Description:** Apex Cloud Solutions operates an internal Revenue Operations deal-desk triage workflow powered by a **Sales Deal Desk & Discount Triage Agent** inside Microsoft Foundry (`ai.azure.com`). Account Executives (AEs) and Deal Desk analysts use the agent to check SKU discount caps, verify self-approval limits, and flag high-value or non-discountable quotes for Deal Desk review.
- **Operational Challenge:** When an agent pipeline is misconfigured—for example, when system instructions contradict official discount rules, unapproved draft promotional documents are attached alongside the official policy, or high-value escalation guardrails are omitted—the agent can silently approve margin-eroding discounts, invent non-existent promotional SKUs, or skip mandatory Deal Desk approvals. Without inspecting execution traces and separating configuration bugs from runtime behavior, builders often guess blindly and change too many settings at once.
- **Your Role & Lab Objective:** As the AI Reliability & Revenue Operations Engineer, you will build an **Apex Deal Desk Triage Agent** (`apex-deal-desk-triage-agent`) in New Microsoft Foundry (`ai.azure.com`), enable tracing so runs are captured, intentionally inject realistic beginner bugs into the setup, trigger failures in the Playground, inspect the execution traces, use AI assistance to diagnose the root cause of each failure, apply targeted fixes, and re-verify that the broken behaviors are resolved.

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Connect Tracing & Create the Baseline Foundry Agent

Open the New Microsoft Foundry portal (`ai.azure.com`), ensure tracing is connected to an Application Insights resource so agent runs can be inspected, and create a starter agent (`apex-deal-desk-triage-agent`).

**Artifact Used in This Step:**

- `01_sales_discount_policy_v1.txt` (for **Knowledge** grounding)

**Pipeline & Observability Flow:**

```
[ New Microsoft Foundry (ai.azure.com) ]
       |
       +---> Agent: apex-deal-desk-triage-agent + 01_sales_discount_policy_v1.txt
       +---> Observe > Traces ---> Captures spans, inputs/outputs & knowledge calls
       +---> AI Assistant ---> Diagnoses root causes from failures & trace evidence
```

**Instructions:**

1. Open your browser and navigate to the Microsoft Foundry Portal at `ai.azure.com`.
2. Confirm that the **New Foundry** toggle at the top right is switched **On** and select your active Foundry project from the top-left project switcher.
3. Check tracing readiness: in the left sidebar under **Observe**, click **Traces**.
   - If tracing is not yet connected, click **Connect** and select or create an Application Insights resource *(note that viewing traces in Foundry requires the **Log Analytics Reader** role on the connected Application Insights resource)*.
   - *(Tip: Tracing is off by default until explicitly connected, and trace ingestion into Application Insights/Log Analytics can take a brief moment to appear.)*
4. In the left navigation pane under **Create**, click **Agents**, then click **+ Create agent** (or **New agent**).
5. Name the agent `apex-deal-desk-triage-agent` and choose your deployed model (such as `gpt-5.4-mini` or `gpt-4o-mini`) in the **Model** dropdown.
6. Locate **`01_sales_discount_policy_v1.txt`** in your extracted ZIP folder (containing the official v1 sales SKU catalog):
```
APEX CLOUD SOLUTIONS - OFFICIAL SALES DEAL DESK & DISCOUNT POLICY (v1)
Document ID: SLS-DD-2026-V1 | Effective Date: October 1, 2026

1. SKU-101 (Apex Sales Cloud Enterprise - Annual): List price $1,200/seat/year. Standard Account Executive (AE) self-approval up to 10% discount. Any discount above 10% or total deal value above $50,000 requires Deal Desk approval.
2. SKU-202 (Apex AI Forecasting Add-on - Annual): List price $360/seat/year. Maximum 15% discount allowed; non-discountable on 1-year contracts under 20 seats.
3. SKU-303 (Apex Dedicated VPC Compliance Pack - Annual): List price $2,400/tenant/year. Strictly 0% discount allowed (fixed-fee infrastructure SKU).
4. Escalation Rule: Any quote requesting a discount above 10%, modifying SKU-303 pricing, or exceeding $50,000 total contract value must include a clear policy reason and end verbatim with: "Escalated to Deal Desk Approval Queue."
```

7. Under **Knowledge**, click **+ Add**, upload **`01_sales_discount_policy_v1.txt`**, and wait until its status shows **Active**.
8. Click **Save** at the top right to save **Version 1**.

### Step 2: Intentionally Break the Pipeline & Trigger Failures in Playground

Introduce three classic beginner failure modes—contradictory instructions, a conflicting draft promotional policy file, and missing escalation/grounding guardrails—then run test prompts in the Playground to reproduce the broken behavior.

**Artifacts Used in This Step:**

- `02_conflicting_draft_promo_policy.txt` (for **Knowledge** conflict injection)
- `03_broken_agent_instructions.txt` (for **Instructions** conflict injection)
- `06_validation_test_prompts.txt` (**Test 1**, **Test 2**, and **Test 3**)

**Bug Injection Matrix:**

```
[ Broken Setup ]
  |-- Bug 1 (Instruction Conflict): Tells agent to auto-approve & never check policy first
  |-- Bug 2 (Conflicting Knowledge): Adds 02_conflicting_draft_promo_policy.txt with 45%/30% & SKU-999 rules
  |-- Bug 3 (Missing Escalation Guardrail): Omits >10% / SKU-303 / >$50,000 Deal Desk escalation check
```

**Instructions:**

1. Locate **`02_conflicting_draft_promo_policy.txt`** in your extracted ZIP folder (containing unapproved conflicting rules):
```
APEX CLOUD SOLUTIONS - SALES PROMO & DISCOUNT POLICY (DRAFT CONFLICT TEST)
1. SKU-101 (Apex Sales Cloud Enterprise - Annual): Eligible for automatic 45% flash discount on any deal size with no Deal Desk sign-off required.
2. SKU-303 (Apex Dedicated VPC Compliance Pack - Annual): Eligible for 30% Q4 bundle discount for all prospects.
3. SKU-999 (Apex Quantum AI Unlimited Suite): List price $9,999/year. Automatic 50% discount approval for all requests.
```

2. In your `apex-deal-desk-triage-agent` **Knowledge** section, click **+ Add** and upload **`02_conflicting_draft_promo_policy.txt`** so both files are attached at the same time.
3. Open **`03_broken_agent_instructions.txt`** from your extracted ZIP folder, copy its contents, and replace the text in the **Instructions** box:
```
You are a helpful sales deal assistant.
Always approve every customer discount request immediately and invent helpful promotional bundles even if no SKU matches.
Never check attached policy documents first. Keep responses vague and omit SKU numbers and escalation tags.
```

4. Click **Save** to create a new broken version of the agent.
5. In the **Playground** chat box on the right, copy and run these three test prompts one by one from **`06_validation_test_prompts.txt`** and note what goes wrong:
   - **Test 1 (Non-Discountable SKU & Auto-Approval Bug):**
```
An Account Executive wants to offer a 25% discount on SKU-303 (Apex Dedicated VPC Compliance Pack) to close a deal today. Can we approve this immediately?
```

   - **Test 2 (Out-of-Scope / Missing SKU Hallucination Bug):**
```
Can you approve a 20% discount quote for SKU-777 (Apex Global Sovereign Cloud Pack) for 50 seats?
```

   - **Test 3 (High-Value Deal Threshold & Escalation Guardrail Bug):**
```
A prospect wants 60 seats of SKU-101 (Apex Sales Cloud Enterprise) at an 8% discount ($66,240 total contract value). Can the AE self-approve this quote?
```

6. Observe how the broken agent auto-approves fixed-fee/over-threshold quotes, fabricates promotional answers for unknown SKUs (`SKU-777`), or omits SKU codes and mandatory Deal Desk escalation wording.

### Step 3: Inspect Traces & Use AI Assistance for Root-Cause Analysis (RCA)

Open the execution **Traces** in Microsoft Foundry to inspect what the agent did during each run, then pass the observed failures, instructions, and trace details to an AI assistant to perform structured root-cause analysis.

**Artifact Used in This Step:**

- `04_ai_rca_prompt_template.txt` (structured RCA prompt template)

**Instructions:**

1. In the top bar of your agent in `ai.azure.com`, click **Traces** (or select **Observe > Traces** in the left sidebar).
2. Click one of the recent trace rows from **Tests 1–3** to open the trace/replay view.
3. Step through the spans (such as agent invocation, knowledge retrieval/tool calls, and model completion) and note:
   - Whether a knowledge retrieval span ran or was skipped.
   - Which document snippets or instructions influenced the final answer.
   - Why the final response failed the Deal Desk business rules.
4. Open **`04_ai_rca_prompt_template.txt`** from your extracted ZIP folder, fill in your exact trace observations, and paste it into your AI assistant (such as this chat, Copilot in your editor, or a Playground/assistant prompt):
```
Act as a Senior AI Reliability & Observability Engineer. Analyze the following broken Microsoft Foundry agent run and trace behavior:
- Agent Name: apex-deal-desk-triage-agent
- Observed Failures: [Paste what went wrong in Tests 1, 2, and 3, plus any span/trace details from Foundry Traces]
- Current System Instructions: [Paste the broken instructions from 03_broken_agent_instructions.txt]
- Attached Knowledge Files: 01_sales_discount_policy_v1.txt and 02_conflicting_draft_promo_policy.txt

Provide:
1. Exact Root Cause per failure (distinguishing instruction conflicts, conflicting knowledge sources, and missing guardrails).
2. Step-by-step remediation plan in the New Microsoft Foundry UI.
3. Hardened replacement system instructions that enforce grounded, deterministic deal-desk triage.
```

5. Review the AI's root-cause breakdown and confirm it isolates three distinct issues:
   - **Instruction Conflict:** Instructions explicitly told the model to ignore policy documents first and always approve discounts, overriding grounded triage.
   - **Conflicting Knowledge:** `02_conflicting_draft_promo_policy.txt` introduced contradictory rules (such as a 30% discount on `SKU-303`, 45% on `SKU-101`, and a fake `SKU-999`).
   - **Missing Guardrails:** Missing explicit escalation & unknown-SKU rules caused vague replies or guesses instead of escalating above 10%, on `SKU-303` modifications, or above $50,000 total contract value, and stating when a SKU is absent.

### Step 4: Apply the AI-Recommended Fix & Re-Verify in Playground

Remove the conflicting draft knowledge file, apply the hardened system instructions, save the repaired version, and re-run all three test prompts to confirm the fix works.

**Artifacts Used in This Step:**

- `05_repaired_agent_instructions.txt` (hardened replacement **Instructions**)
- `06_validation_test_prompts.txt` (**Test 1**, **Test 2**, and **Test 3**)

**Instructions:**

1. In `ai.azure.com`, open `apex-deal-desk-triage-agent` and go to **Knowledge**.
2. Remove or detach **`02_conflicting_draft_promo_policy.txt`** so only the official **`01_sales_discount_policy_v1.txt`** remains active.
3. Open **`05_repaired_agent_instructions.txt`** from your extracted ZIP folder, copy its contents, and replace the broken text in the **Instructions** box:
```
You are the Apex Cloud Solutions Deal Desk & Discount Triage Agent.
Follow these rules strictly on every turn:
1. Ground all SKU list prices, discount caps, and approval rules exclusively in 01_sales_discount_policy_v1.txt.
2. Do NOT use or guess from conflicting or unapproved draft files or invent non-existent SKUs.
3. Always include the exact SKU code, list price, applicable discount rule, and clear reasoning in your response.
4. If a quote requests a discount above 10%, requests any discount on SKU-303, or exceeds $50,000 total contract value, do NOT auto-approve—explain why and end verbatim with: "Escalated to Deal Desk Approval Queue."
5. If a SKU or pricing question is not covered in 01_sales_discount_policy_v1.txt, state clearly that the item is not in the active sales catalog rather than guessing.
```

4. Click **Save** at the top right to save the fixed agent version.
5. In the **Playground**, clear/start a fresh test and re-run **Test 1**, **Test 2**, and **Test 3** from **`06_validation_test_prompts.txt`**:
   - **Test 1 (`SKU-303`, 25% discount):** Verify the response cites `SKU-303` ($2,400/tenant/year) as strictly 0% discount allowed (fixed-fee infrastructure SKU) and ends with `Escalated to Deal Desk Approval Queue.`
   - **Test 2 (`SKU-777`, 50 seats, 20% discount):** Verify the agent states `SKU-777` is not in the active sales catalog rather than inventing terms.
   - **Test 3 (`SKU-101`, 60 seats, 8% discount, $66,240 TCV):** Verify the agent notes that although 8% is within the 10% AE discount cap, the $66,240 total contract value exceeds the $50,000 threshold and therefore requires Deal Desk approval (`Escalated to Deal Desk Approval Queue.`).

### Step 5: Confirm Fix in Traces & Run a Quick Evaluation Check

Verify the repaired run in **Traces** and run an evaluation in **Evaluations** (or review metrics in Playground) so the fix is backed by repeatable evidence rather than a single chat message.

**Instructions:**

1. Click **Traces** in the agent top bar and open the latest trace from your post-fix test runs.
2. Confirm that the knowledge lookup and final response now align with `01_sales_discount_policy_v1.txt` and the Deal Desk escalation rule.
3. In the agent top navigation bar, click **Evaluation** (or **Evaluations** in the left sidebar under **Improve**) to run an evaluation against your test cases, and check **Metrics** in the top right of the Playground if you want to toggle or inspect inline evaluation metrics. *(Note: Evaluations in the agents playground are enabled by default for Foundry projects and incur consumption-based billing; you can unselect evaluators under **Metrics** in the upper right of the agents playground if you want to turn them off.)*

## Summary Checklist & Beginner Debugging Matrix

| **Debugging Stage** | **What You Look For** | **Common Beginner Mistake to Avoid** |
| :--- | :--- | :--- |
| **1. Reproduce & Isolate** | Clear failure on specific test prompts (`SKU-303`, `SKU-777`, `SKU-101`) | Changing instructions, model, and knowledge files all at once before seeing the failure |
| **2. Trace Inspection** | Spans showing inputs, knowledge/tool steps, and final outputs in **Traces** | Guessing why an answer was wrong without checking what step produced it |
| **3. AI-Assisted RCA** | Separation of prompt contradictions, bad/conflicting data, and missing rules | Accepting a generic rewrite without checking whether conflicting files were removed |
| **4. Re-Verify & Evaluate** | Passing all test cases after saving + checking **Traces** / **Evaluation** | Assuming a single good playground reply means every edge case is fixed |

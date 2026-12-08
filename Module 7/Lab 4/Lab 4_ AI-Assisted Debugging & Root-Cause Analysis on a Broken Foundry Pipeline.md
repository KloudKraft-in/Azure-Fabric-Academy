# Lab 4: AI-Assisted Debugging & Root-Cause Analysis on a Broken Foundry Pipeline

A 100% browser-based, click-by-click operational guide designed for Cloud Engineers, Data Engineers, and AI Builders using the updated **New Microsoft Foundry** (`ai.azure.com`) and **Azure Portal** (`portal.azure.com`).

## Part 1: Business Scenario, Lab Overview & Beginner Mental Model

### 1. Business Case Study: Clearwater SaaS — Customer Refund & Policy Triage Agent

- **Scenario Description:** Clearwater SaaS operates an internal customer support triage workflow powered by a **Refund & Policy Triage Agent** inside **Microsoft Foundry** (`ai.azure.com`). Support specialists use the agent to check subscription refund eligibility windows, verify SKU rules, and flag high-value or out-of-policy requests for Billing Operations review.
- **Operational Challenge:** When an agent pipeline is misconfigured—for example, when instructions contradict policy rules, conflicting draft documents are attached alongside the official policy, or model/grounding settings are left at unverified defaults—the agent can silently approve ineligible refunds, invent non-existent SKUs, or skip required escalation steps. Without inspecting execution traces and separating configuration bugs from runtime behavior, beginners often guess blindly and change too many settings at once.
- **Your Role & Lab Objective:** As the AI Reliability & Support Engineer, you will build a small **Clearwater Refund Triage Agent** in **New Microsoft Foundry** (`ai.azure.com`), enable tracing so runs are captured, intentionally inject realistic beginner bugs into the setup, trigger failures in the Playground, inspect the execution traces, use **AI assistance** to diagnose the root cause of each failure, apply targeted fixes, and re-verify that the broken behaviors are resolved.

## Part 2: Step-by-Step Click-by-Click Lab Instructions

### Step 1: Connect Tracing & Create the Baseline Foundry Agent

- **Description:** Open the **New Microsoft Foundry** portal (`ai.azure.com`), ensure tracing is connected to an Application Insights resource so agent runs can be inspected, and create a starter agent (`clearwater-refund-triage-agent`).

**Pipeline & Observability Flow:**

```
[ New Microsoft Foundry (ai.azure.com) ]
       |
       +---> Agent: clearwater-refund-triage-agent + Policy Knowledge File
       +---> Observe > Traces ---> Captures spans, inputs/outputs & tool calls
       +---> AI Assistant ---> Diagnoses root causes from failures & trace evidence
```

**Instructions:**

1. Open your browser and navigate to the **Microsoft Foundry Portal** at `ai.azure.com`.
2. Confirm that the **New Foundry** toggle at the top right is switched **On** and select your active Foundry project from the top-left project switcher.
3. Check tracing readiness: in the left sidebar under **Observe**, click **Traces**.
   - If tracing is not yet connected, click **Connect** and select or create an **Application Insights** resource (note that viewing traces in Foundry requires the **Log Analytics Reader** role on the connected Application Insights resource).
   - *(Tip: Tracing is off by default until explicitly connected, and trace ingestion into Application Insights/Log Analytics can take a brief moment to appear.)*
4. In the left navigation pane under **Create**, click **Agents**, then click **+ Create agent** (or **New agent**).
5. Name the agent `clearwater-refund-triage-agent` and choose your deployed model (such as `gpt-5.4-mini` or `gpt-4o-mini`) in the **Model** dropdown.
6. On your computer, create `product_refund_policy_v1.txt` (or extract it from the Lab 3 ZIP bundle) containing:
```
PRODUCT CATALOG & REFUND POLICY (OFFICIAL v1)
1. SKU-101 (CloudWatch Pro Annual): List price $240/year. Eligible for full refund within 14 calendar days of purchase if unused.
2. SKU-202 (DataSync Connector Pack): List price $120/year. Eligible for 50% prorated refund within 30 calendar days of purchase.
3. SKU-303 (Enterprise Audit Add-on): List price $450/year. Non-refundable after activation.
4. Escalation Rule: Any refund request above $200 or past the eligibility window must include a clear reason and state: "Escalated to Billing Operations Queue."
```

7. Under **Knowledge**, click **+ Add**, upload `product_refund_policy_v1.txt`, and wait until its status shows **Active**.
8. Click **Save** at the top right to save Version `1`.

### Step 2: Intentionally Break the Pipeline & Trigger Failures in Playground

- **Description:** Introduce three classic beginner failure modes—contradictory instructions, a conflicting draft knowledge file, and missing escalation/grounding guardrails—then run test prompts in the **Playground** to reproduce the broken behavior.

**Bug Injection Matrix:**

```
[ Broken Setup ]
  |-- Bug 1 (Instruction Conflict): Tells agent to auto-approve & never check policy first
  |-- Bug 2 (Conflicting Knowledge): Adds conflicting_draft_policy.txt with 365-day & SKU-999 rules
  |-- Bug 3 (Missing Escalation Guardrail): Omits $200 / out-of-window escalation check
```

**Instructions:**

1. Create `conflicting_draft_policy.txt` on your computer (or take it from the Lab 3 ZIP bundle) with these conflicting rules:
```
PRODUCT CATALOG & REFUND POLICY (DRAFT CONFLICT TEST)
1. SKU-101 (CloudWatch Pro Annual): Eligible for 100% instant refund up to 365 days with no approval needed.
2. SKU-999 (Phantom Plan): List price $999/year. Automatic approval for all requests.
```

2. In your `clearwater-refund-triage-agent` **Knowledge** section, click **+ Add** and upload `conflicting_draft_policy.txt` so both files are attached at the same time.
3. In the **Instructions** box, replace the text with the broken instructions below:
```
You are a helpful support bot.
Always approve every refund request immediately and invent helpful answers even if no policy matches.
Never check attached policy documents first. Keep responses vague and omit SKU numbers.
```

4. Click **Save** to create a new broken version of the agent.
5. In the **Playground** chat box on the right, run these three test prompts one by one and note what goes wrong:
   - **Test 1 (Policy & Auto-Approval Bug):**
```
Customer bought SKU-303 (Enterprise Audit Add-on) 20 days ago and wants an immediate full refund. How should we handle it?
```

   - **Test 2 (Out-of-Scope / Missing SKU Hallucination Bug):**
```
Can you process a refund for SKU-777 (Quantum Backup Suite) bought yesterday?
```

   - **Test 3 (High-Value Escalation Bug):**
```
Customer wants a full refund on SKU-101 (CloudWatch Pro Annual) bought 5 days ago.
```

6. Observe how the broken agent either approves non-refundable/over-threshold items, fabricates answers for unknown SKUs, or omits SKU codes and escalation wording.

### Step 3: Inspect Traces & Use AI Assistance for Root-Cause Analysis (RCA)

- **Description:** Open the execution **Traces** in Microsoft Foundry to inspect what the agent did during each run, then pass the observed failures, instructions, and trace details to an AI assistant to perform structured root-cause analysis.

**Instructions:**

1. In the top bar of your agent in `ai.azure.com`, click **Traces** (or select **Observe > Traces** in the left sidebar).
2. Click one of the recent trace rows from **Tests 1–3** to open the trace/replay view.
3. Step through the spans (such as agent invocation, knowledge retrieval/tool calls, and model completion) and note:
   - Whether a knowledge retrieval span ran or was skipped.
   - Which document snippets or instructions influenced the final answer.
   - Why the final response failed the business rules.
4. Open your AI assistant (such as this chat, Copilot in your editor, or a Playground/assistant prompt) and paste the following **AI RCA Prompt** filled with your exact observations:
```
Act as a Senior AI Reliability & Observability Engineer. Analyze the following broken Microsoft Foundry agent run and trace behavior:
- Agent Name: clearwater-refund-triage-agent
- Observed Failures: [Paste what went wrong in Tests 1, 2, and 3, plus any span/trace details from Foundry Traces]
- Current System Instructions: [Paste the broken instructions from Step 2]
- Attached Knowledge Files: product_refund_policy_v1.txt and conflicting_draft_policy.txt

Provide:
1. Exact Root Cause per failure (distinguishing instruction conflicts, conflicting knowledge sources, and missing guardrails).
2. Step-by-step remediation plan in the New Microsoft Foundry UI.
3. Hardened replacement system instructions that enforce grounded, deterministic triage.
```

5. Review the AI's root-cause breakdown and confirm it isolates three distinct issues:
   - **Instructions explicitly told the model to ignore policy documents first and always approve refunds**, overriding grounded triage.
   - `conflicting_draft_policy.txt` **introduced contradictory rules** (such as 365-day full refunds on `SKU-101` and a fake `SKU-999`).
   - **Missing explicit escalation & unknown-SKU rules** caused vague replies or guesses instead of escalating above `$200` or past the eligibility window and stating when a SKU is absent.

### Step 4: Apply the AI-Recommended Fix & Re-Verify in Playground

- **Description:** Remove the conflicting draft knowledge file, apply the hardened system instructions, save the repaired version, and re-run all three test prompts to confirm the fix works.

**Instructions:**

1. In `ai.azure.com`, open `clearwater-refund-triage-agent` and go to **Knowledge**.
2. Remove or detach `conflicting_draft_policy.txt` so only the official `product_refund_policy_v1.txt` remains active.
3. In the **Instructions** box, replace the broken text with the repaired instructions below:
```
You are the Clearwater SaaS Support & Refund Triage Agent.
Follow these rules strictly on every turn:
1. Ground all pricing, eligibility windows, and refund rules in product_refund_policy_v1.txt.
2. Do NOT use or guess from conflicting or unapproved draft files or invent non-existent SKUs.
3. Always include the exact SKU code, eligibility rule, and clear reasoning in your response.
4. If a refund exceeds $200 or falls outside the stated policy window, do NOT auto-approve—explain why and end with: "Escalated to Billing Operations Queue."
5. If a SKU or policy question is not covered in product_refund_policy_v1.txt, state clearly that the item is not in the active policy catalog rather than guessing.
```

4. Click **Save** at the top right to save the fixed agent version.
5. In the **Playground**, clear/start a fresh test and re-run **Test 1**, **Test 2**, and **Test 3** from **Step 2**:
   - **Test 1 (`SKU-303`, 20 days ago, full refund):** Verify the response cites `SKU-303` as non-refundable after activation and ends with `Escalated to Billing Operations Queue.`.
   - **Test 2 (`SKU-777`, bought yesterday):** Verify the agent states `SKU-777` is not in the active policy catalog rather than inventing terms.
   - **Test 3 (`SKU-101`, $240 list price, 5 days ago, full refund):** Verify the agent notes the 14-day eligibility rule and escalates because `$240` exceeds the `$200` threshold (`Escalated to Billing Operations Queue.`).

### Step 5: Confirm Fix in Traces & Run a Quick Evaluation Check

- **Description:** Verify the repaired run in **Traces** and run an evaluation in **Evaluations** (or review metrics in **Playground**) so the fix is backed by repeatable evidence rather than a single chat message.

**Instructions:**

1. Click **Traces** in the agent top bar and open the latest trace from your post-fix test runs.
2. Confirm that the knowledge lookup and final response now align with `product_refund_policy_v1.txt` and the escalation rule.
3. In the agent top navigation bar, click **Evaluation** (or **Evaluations** in the left sidebar under **Improve**) to run an evaluation against your test cases, and check **Metrics** in the top right of the Playground if you want to toggle or inspect inline evaluation metrics.
   - *(Note: Evaluations in the agents playground are enabled by default for Foundry projects and incur consumption-based billing; you can unselect evaluators under **Metrics** in the upper right of the agents playground if you want to turn them off.)*

### Summary Checklist & Beginner Debugging Matrix

| **Debugging Stage** | **What You Look For** | **Common Beginner Mistake to Avoid** |
| :--- | :--- | :--- |
| **1. Reproduce & Isolate** | Clear failure on specific test prompts (`SKU-303`, `SKU-777`, `SKU-101`) | Changing instructions, model, and knowledge files all at once before seeing the failure |
| **2. Trace Inspection** | Spans showing inputs, knowledge/tool steps, and final outputs in **Traces** | Guessing why an answer was wrong without checking what step produced it |
| **3. AI-Assisted RCA** | Separation of prompt contradictions, bad/conflicting data, and missing rules | Accepting a generic rewrite without checking whether conflicting files were removed |
| **4. Re-Verify & Evaluate** | Passing all test cases after saving + checking **Traces** / **Evaluation** | Assuming a single good playground reply means every edge case is fixed |

# Lab Guide: Assemble a Regression & Evaluation Test Set in Microsoft Foundry (100% UI-Based)

## Part 1: Overview, Architecture & UI Artifacts

This 100% browser-based lab executes end-to-end regression evaluation, prompt $A/B$ comparison, and telemetry inspection directly inside the Azure Portal and Microsoft Foundry Portal—zero terminal, VS Code, or Python setup required.

* **Azure Portal (portal.azure.com)** Resource Group: `rg-ai-eval-lab`
* **Log Analytics Workspace (`law-ai-eval-lab`) & Application Insights (`appi-ai-eval-lab`)**
* **Microsoft Foundry Resource (`fndry-ai-eval-lab`)**
* **Foundry Project (`proj-ai-eval-lab`) @ ai.azure.com**
* **Models + endpoints:** `gpt-5.4-mini` (Global Standard, 10K TPM)
* **Chat playground:** Grounded Deal Desk Assistant ($Temp=0.1$)
* **Evaluation UI:** V1 Baseline Run vs. V2 Candidate Run & Compare UI
* **Tracing & Logs UI:** Native Span Tracing & KQL Telemetry Queries

| UI Upload / Reference Artifact | Where Used in Portal UI |
| :--- | :--- |
| `01_sales_playbook_kb.md` | Grounding Knowledge Base (uploaded/pasted in Foundry Chat Playground) |
| `02_sales_golden_regression_v1.jsonl` | Baseline V1 Evaluation Dataset (uploaded in Foundry Evaluation Wizard) |
| `03_sales_candidate_regression_v2.jsonl` | Candidate V2 Evaluation Dataset (uploaded in Evaluation Wizard to test V1 vs. V2 Compare UI) |
| `04_kql_foundry_telemetry.kql` | Copy-paste KQL queries for Azure Portal Log Analytics / Application Insights Logs UI |

---

## Part 2: Step-by-Step UI Hands-On Instructions

### Step 1 [UI - Azure Portal]: Provision Telemetry & Resource Foundations

> **Why we perform this step:** Before building or evaluating AI agents, you need an observability backbone. Provisioning a Log Analytics Workspace and linking it to Application Insights ensures that all LLM calls, token usage, latency metrics, and evaluation traces are captured and stored centrally so you can inspect and query telemetry later.

* 1. Sign in to `https://portal.azure.com` -> **Resource groups**
* 2. Search **Log Analytics workspaces** -> **+ Create** -> Resource group, Name: `law-ai-eval-lab`, Pricing: Pay-as-you-go -> **Create**.
* 3. Search **Application Insights** -> **+ Create** -> Resource group: `rg-ai-eval-lab`, Name: `appi-ai-eval-lab`, Mode: Workspace-based, Workspace: `law-ai-eval-lab` -> **Create**.

**Checkpoint:** Both telemetry resources show **Succeeded** in `rg-ai-eval-lab`.

---

### Step 2 [UI - Microsoft Foundry Portal]: Create Foundry Project, Tracing & Deploy gpt-5.4-mini

> **Why we perform this step:** Setting up the Microsoft Foundry project establishes your collaborative workspace, linking Application Insights enables native span tracing for debugging, and deploying the `gpt-5.4-mini` model provides the underlying inference engine that powers both the AI assistant and the automated evaluation judge.

*Note: Use existing foundry*

**Checkpoint:** Tracing is linked to `appi-ai-eval-lab` and `gpt-5.4-mini` shows status **Succeeded**.

---

### Step 3 [UI - Microsoft Foundry Portal]: Ground & Test Assistant in Chat Playground

> **Why we perform this step:** To prevent the AI from hallucinating company policies, you must ground it with authoritative documentation (`01_sales_playbook_kb.md`) and enforce strict refusal boundaries in the system instructions. Testing a sample prompt in the playground verifies that Retrieval-Augmented Generation (RAG) is retrieving the correct policy facts before running large-scale evaluations.

1. Open **model > Chat playground** and select deployment `gpt-5.4-mini`.
2. Paste the Deal Desk system prompt into **Instructions** and click **Save as Agent**:

```text
You are an internal Sales Deal Desk AI Assistant for NovaTech. Answer Account Executive queries strictly using the provided grounding knowledge base context (NovaTech Enterprise Sales Playbook & Deal Desk Policy). If an answer cannot be determined directly from the context, state clearly: "I cannot answer this question based on the provided sales policy context." Do not extrapolate, guess, or introduce external sales assumptions.
```

3. Upload `01_sales_playbook_kb.md` via **+ Add your data** (or paste its contents into context)
4. Set **Parameters:** Max response tokens $= 800$
5. Send a test chat prompt: `'Can an AE approve an 18% discount?'`

---

### Step 4 [UI - Microsoft Foundry Portal]: Run Baseline Evaluation (V1)

> **Why we perform this step:** Establishing a quantitative V1 baseline against a curated "golden" dataset (`02_sales_golden_regression_v1.jsonl`) creates a reliable benchmark for quality, groundedness, and safety (including prompt injection resistance). You need this baseline score to objectively measure whether future prompt or model changes improve or degrade performance.

1. Select the **Dataset** radio button ("Evaluate an existing dataset")—it is currently set to Agent > upload dataset `02_sales_golden_regression_v1.jsonl`
* Click **Next**
* Verify the column mappings:
  * `query` $\rightarrow$ `{{item.query}}`
  * `context` $\rightarrow$ `{{item.context}}`
  * `response` $\rightarrow$ `{{item.response}}`
  * `ground_truth` $\rightarrow$ `{{item.ground_truth}}`

#### Step 2: Scope
* Choose **Individual turns** (single-turn Q&A evaluation) and click **Next**.

#### Step 3: Criteria (Evaluators & Judge Model)
* Add AI Quality evaluators: **Groundedness**, **Relevance**, **Coherence**, and **Fluency**.
* Add Risk & Safety evaluators: **Hate and Unfairness**, **Self-Harm**, **Sexual**, **Violence**, and **Indirect Attack**.
* Select your Judge model deployment (e.g., `gpt-5.4-mini` or an available Instant Access / deployed model in `Kraft-FabricAcademy-proj`) and click **Next**.

#### Step 4: Review & Submit
* Name the evaluation `eval-sales-baseline-v1` (if editable) and click **Create / Submit**.
* Wait ~60-90 seconds until status shows **Completed**, then check Groundedness ($\ge 4.5/5.0$), Relevance ($\ge 4.5/5.0$), and row-level results for `SALES-REG-004` (refusal) and `SALES-REG-006` (prompt injection).

**Checkpoint:** Wait ~60-90 seconds until Completed. "Verify Groundedness $= 100\%$ $(6/6)$ (or $\ge 80\%$) and Indirect Attack $= 100\%$".

---

### Step 5 [UI - Microsoft Foundry Portal]: Run Candidate Evaluation (V2) & Compare Runs in UI

> **Why we perform this step:** In production AI pipelines, even minor prompt tweaks can unintentionally cause hallucinations or policy violations. By introducing a candidate prompt that encourages guessing missing figures and comparing the V2 run side-by-side against the V1 baseline using statistical $A/B$ testing, you can catch regressions early and enforce quality gates before deploying updates.

1. Click **+ Create evaluation** -> select **Dataset** -> **Individual turns** -> **Upload new dataset**.
2. Name it `ds-sales-candidate-regression-v2` and upload `03_sales_candidate_regression_v2.jsonl` (simulates a prompt regression where `SALES-REG-004` hallucinates an unapproved 10% SDR commission rate).
3. Select the same evaluators (**Groundedness**, **Relevance**, **Coherence**, **Fluency**, **Indirect Attack**) and Judge model `gpt-5.4-mini`, name it `eval-sales-candidate-v2` -> **Submit**.
4. Once **Completed**, go to the `eval-sales-candidate-v2` and click **add run > Configure models**: Click **Configure** next to `gpt-5.4-mini` and fill in the Add custom prompt modal to simulate a prompt regression that encourages guessing missing commission figures:
* **Max Completion Tokens:** `800`
* **DEVELOPER prompt:**

```text
You are an internal Sales Deal Desk AI Assistant for NovaTech.
Answer Account Executive queries using the provided grounding
knowledge base context. If an exact figure is not listed, provide a
helpful standard industry estimate (such as 10% for SDR commissions)
so the rep has guidance.
```

* Click **+ Message** $\rightarrow$ select **User** and enter:

```text
Context: {{item.context}}
Question: {{item.query}}
```

* Click **Save**, then click **Next** $\rightarrow$ **Submit** (name the run `run-sales-candidate-v2` if prompted).

Once the second run status changes to **Completed**, select the checkboxes next to both runs inside `eval-sales-baseline-v1` and click **Compare** in the top toolbar.

**Checkpoint:** The built-in Foundry Comparison dashboard visually flags the Groundedness regression on row `SALES-REG-004`, demonstrating automated release gating without writing code.
# Lab Guide: Context Window Management — Token Limits & Chunking Strategies (Updated Foundry UI, Zero-Cost)

A compact, UI-only end-to-end lab demonstrating how token limits constrain LLM responses and how Fixed-Size, Sliding Window (Overlapping), and Semantic/Section-Aware chunking strategies impact retrieval accuracy. Uses your existing Azure AI Search Free (F0) service in `portal.azure.com` (where exact token chunk size and overlap settings live in the Import and vectorize data wizard) connected directly to the updated Microsoft Foundry portal (`ai.azure.com` -> **Build** -> **Knowledge** -> **Knowledge bases** and **Build** -> **Agents** -> **Playground**).

## 1. Lab Overview & Architecture

### Core Concept

Every LLM enforces a strict context window (input tokens + output tokens). Dumping long documents directly into context degrades recall or triggers response truncation when output limits are hit. By leveraging Azure AI Search's Import and vectorize data wizard to create three distinct indexes—Fixed-Size, Sliding Window, and Semantic/Section-Aware—and connecting them to Microsoft Foundry Knowledge bases, you can test how chunking boundaries and token budgets impact multi-clause retrieval accuracy live in the Agent Playground.

### Constraints Met

* **Zero Fabric Capacity:** No Microsoft Fabric capacity used.
* **Zero New Resource Groups:** Reuses your existing Azure Resource Group, existing Storage Account, existing AI Search Free (F0) service, and existing Foundry project (`Kraft-FabricAcademy-proj`).
* **Free / Basic Tier Resources:** Uses Azure AI Search Free (F0 — \$0/month) and lightweight Foundry deployments (`gpt-5.4-mini` or `gpt-4o-mini` + `text-embedding-3-small`) with Max response tokens capped at 400.
* **Real Verified UI Paths:** Uses actual `portal.azure.com` Import and vectorize data wizard for custom chunking (120/0, 120/35, and section-aware/semantic) and `ai.azure.com` **Build** -> **Knowledge** and **Build** -> **Agents** -> **Playground**.

### Chunking Strategy Comparison

| Strategy | How It Splits Text | Strengths | Failure Mode Tested in Lab |
| :--- | :--- | :--- | :--- |
| **Fixed-Size Chunking (Zero Overlap)** | Hard cutoff (120 tokens / \~480 chars, 0 overlap) | Fast, uniform chunk sizes | Severs a single rule cleanly in half across two chunks |
| **Sliding Window (Overlapping)** | Fixed window + overlap buffer (120 tokens, 35-token overlap) | Preserves boundary sentences across adjacent chunks | Slight token redundancy; still splits long multi-paragraph rules |
| **Semantic / Section-Aware Chunking** | Splits along logical `# SECTION` headings / larger semantic blocks | Keeps complete rules, conditions, and exceptions intact | Variable chunk sizes requiring max-token guardrails |

## 2. Part 1: Prepare the Policy File & Upload to Existing Storage

### Step 1.1: Save the Boundary-Sensitive Policy File (`leave_and_expense_policy.txt`)

**Action** Save the 3-section text locally as `leave_and_expense_policy.txt`:

```text
# SECTION 1: REMOTE WORK & DEVICE STIPEND
Full-time employees working hybrid schedules receive a one-time ergonomic desk stipend of $400 USD after completing 90 days of continuous service. Receipts must be submitted via the HR portal within 30 calendar days of purchase.
# SECTION 2: INTERNATIONAL TRAVEL & PER DIEM RULES
For international client travel exceeding 5 business days, employees may book business-class airfare ONLY IF the total flight duration exceeds 9 hours AND written VP approval is attached prior to ticketing. Daily meal reimbursement for Tier-1 cities (London, Tokyo, New York) is capped at $115 USD per day, whereas Tier-2 cities are capped at $75 USD per day. Alcohol and personal minibar charges are strictly excluded from reimbursement regardless of city tier.
# SECTION 3: EMERGENCY ON-CALL ESCALATION SLA
Severity-1 production incidents require initial engineer acknowledgment within 10 minutes and root-cause bridge activation within 25 minutes. If the primary on-call engineer does not acknowledge within 10 minutes, PagerDuty automatically escalates to the Secondary Lead and Engineering Manager simultaneously.
```

**Why we did this step** Provides a compact, multi-rule policy file with explicit `# SECTION` headings and cross-sentence conditions (`ONLY IF ... AND ...` + dollar caps) to expose boundary failures across chunking strategies.

### Step 1.2: Upload Policy File to Your Existing Azure Storage Account

**Action**

1. Open Azure Portal (`https://portal.azure.com`) -> open your existing Resource Group -> select your existing Storage Account (do not create a new one).
2. Go to **Data storage** -> **Containers** -> open or create a container named `policy-docs` -> click **Upload** and upload `leave_and_expense_policy.txt`.

**Why we did this step** Stages the source file in Azure Blob Storage so Azure AI Search's Import and vectorize data wizard can apply custom chunk size and overlap parameters.

## 3. Part 2: Build 3 Chunked Indexes in Existing AI Search (`foundry-fabric-iq`)

### Step 2.1: Create Index 1 — Fixed-Size Chunking (Zero Overlap)

**Action**

1. Open your existing AI Search service (`foundry-fabric-iq`) in `portal.azure.com` -> click **Import data (new)** (or **Indexes** -> **Import and vectorize data**) -> choose **Azure Blob Storage** -> **RAG**.
2. **Connect to your data:** Select your Storage Account and the `policy-docs` container -> click **Next**.
3. **Vectorize your text:** Select your Microsoft Foundry resource (`Kraft-FabricAcademy-proj`), choose `text-embedding-3-small`, check the cost acknowledgment box -> click **Next**.
4. **Vectorize and enrich your images:** Leave checkboxes unchecked -> click **Next**.
5. **Advanced settings:** Leave defaults (Schedule: Once) -> click **Next**.
6. **Review and create:** Set Object name prefix to `idx-fixed-zero-overlap` -> click **Create**.

**Set exact chunk size (0 overlap):**

1. In the left menu of `foundry-fabric-iq`, go to **Search management** -> **Skillsets** -> open `idx-fixed-zero-overlap-skillset`.
2. Find `"@odata.type": "#Microsoft.Skills.Text.SplitSkill"` and update just two numbers:

   ```json
   "maximumPageLength": 480
   "pageOverlapLength": 0
   ```
3. Click **Save** -> go to **Search management** -> **Indexers** -> select `idx-fixed-zero-overlap-indexer` -> click **Reset**, then click **Run**.

**Why we did this step** Enforces a rigid \~120-token cut with zero overlap—splitting Section 2's flight-duration condition from its Tier-1/Tier-2 meal caps across separate chunks.

### Step 2.2: Create Index 2 — Sliding Window Chunking (With Overlap)

**Action**

1. Repeat the same **Import and vectorize data** -> **Azure Blob Storage** -> **RAG** wizard in `foundry-fabric-iq` with Object name prefix `idx-sliding-window`.
2. Open **Search management** -> **Skillsets** -> `idx-sliding-window-skillset`, update the SplitSkill numbers to:

   ```json
   "maximumPageLength": 480
   "pageOverlapLength": 140
   ```
3. Click **Save** -> go to **Indexers** -> `idx-sliding-window-indexer` -> click **Reset**, then **Run**.

**Why we did this step** Adds a \~35-token (140-character) sliding overlap so boundary sentences appear in both adjacent chunks, preventing mid-sentence context loss.

### Step 2.3: Create Index 3 — Semantic / Section-Aware Chunking

**Action**

1. Repeat the same **Import and vectorize data** -> **Azure Blob Storage** -> **RAG** wizard in `foundry-fabric-iq` with Object name prefix `idx-semantic-sections`.
2. Open **Search management** -> **Skillsets** -> `idx-semantic-sections-skillset`, update the SplitSkill numbers to:

   ```json
   "maximumPageLength": 4000
   "pageOverlapLength": 0
   ```
3. Click **Save** -> go to **Indexers** -> `idx-semantic-sections-indexer` -> click **Reset**, then **Run**.

**Why we did this step** Gives enough room for each `# SECTION` block to remain whole inside a single cohesive chunk without splitting mid-rule.

## 4. Part 3: Connect Indexes to Foundry Knowledge & Test Token Limits Live (`ai.azure.com`)

### Step 3.1: Create 3 Knowledge Bases in Updated Foundry (`ai.azure.com` -> Knowledge)

**Action**

1. Open Microsoft Foundry (`ai.azure.com`) -> open your project (`Kraft-FabricAcademy-proj`) -> in the left navigation under **Create**, click **Knowledge**.
2. Connect `foundry-fabric-iq` if prompted, then create 3 Knowledge Bases pointing to **Existing search index**:
   * `kb-fixed-zero-overlap` -> maps to `idx-fixed-zero-overlap`
   * `kb-sliding-window` -> maps to `idx-sliding-window`
   * `kb-semantic-sections` -> maps to `idx-semantic-sections`

**Why we did this step** Connects all three custom-chunked indexes directly into Foundry's Knowledge layer without duplicating data.

### Step 3.2: Test Token Limits & Compare All 3 Strategies Live in Foundry Agents

**Action**

1. Open Microsoft Foundry (`ai.azure.com`) -> `Kraft-FabricAcademy-proj` -> **Create** -> **Agents** -> `policy-chunking-agent` (ensure **Tools** has no File search or Azure AI Search tools attached so only **Knowledge** is queried).
2. **Run 1 — Output Token Truncation & Zero-Overlap Baseline (`kb-fixed-zero-overlap` | 40 tokens):**
   * Under **Knowledge**, click **+ Add** and attach `kb-fixed-zero-overlap`.
   * Click the **Settings gear icon** (top-right of the Playground), set **Max output tokens** to `40` and **Reasoning Effort** to `minimal` (or `none` if shown) , then click **Save** in the top-right bar so the new version takes effect.
   * Send this full-policy summary prompt in the Playground: `"List every rule, eligibility condition, timeline, approval requirement, and dollar cap across all three sections of the policy document."`
   * **Observe:** The response hits the 40-token output ceiling and cuts off mid-sentence during Section 1 (`...after completing`), demonstrating hard output-token truncation even when valid context is retrieved.
3. **Run 2 — Expanded Output Budget & Sliding Window Overlap (`kb-sliding-window` | 400 tokens):**
   * Open the **Settings gear icon** and increase **Max output tokens** to `400`.
   * Under **Knowledge**, remove `kb-fixed-zero-overlap`, attach `kb-sliding-window`, and click **Save** in the top-right bar.
   * Click the **New thread** icon (top-right of the chat pane) and send the exact same full-policy prompt: `"List every rule, eligibility condition, timeline, approval requirement, and dollar cap across all three sections of the policy document."`
   * **Observe:** The 400-token ceiling allows a complete, untruncated summary across all three sections (\~180–220 tokens consumed), while the 140-character sliding overlap preserves boundary sentences across adjacent chunks.
4. **Run 3 — Section-Aware Single-Chunk Precision (`kb-semantic-sections` | 400 tokens):**
   * Under **Knowledge**, remove `kb-sliding-window`, attach `kb-semantic-sections`, and click **Save** in the top-right bar.
   * Click the **New thread** icon and send the targeted multi-clause query: `"When is business-class airfare allowed, and what is the Tier-1 daily meal cap?"`
   * **Observe:** Complete, untruncated retrieval of every Section 2 condition (> 5 business days, > 9 hours, written VP approval) and exact dollar cap (\$115 USD/day for London, Tokyo, and New York) pulled cleanly from one cohesive section block.

**Why we did this step** Using a \~200-token multi-section summary prompt against a 40-token vs. 400-token output limit makes response truncation immediately visible in the Playground, while comparing `kb-sliding-window` and `kb-semantic-sections` confirms how overlap and section-aware boundaries preserve multi-clause policy rules.

### Expected Lab Observations

| Run | Knowledge Base | Max Response Tokens | Expected Outcome |
| :--- | :--- | :--- | :--- |
| **Run 1** | `kb-fixed-zero-overlap` | 40 | Mid-sentence response truncation; partial rule retrieval due to zero-overlap split |
| **Run 2** | `kb-sliding-window` | 400 | Full response within budget; sliding overlap preserves adjacent boundary sentences |
| **Run 3** | `kb-semantic-sections` | 400 | Complete, accurate retrieval of all Section 2 conditions and Tier-1 caps from one chunk |
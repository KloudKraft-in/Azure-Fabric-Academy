**Hands-On Lab: Hybrid Graph RAG Pipeline (Vector + Knowledge Graph)**

**Build a Multi-Hop Enterprise Risk & Compliance Graph RAG System with Azure Cosmos DB for Gremlin, OneLake Graph Patterns & Microsoft Foundry**

Models: gpt-5.4-mini + text-embedding-3-small  |  Graph DB: Cosmos DB Gremlin (Serverless)  |  Vector DB: Local ChromaDB  |  Config: .env

**Lab Objective & Business Scenario**

Contoso Financial Group needs to audit fourth-party (sub-tier) ICT concentration risks under DORA and MAS regulations. Traditional vector-only RAG retrieves isolated incident chunks by semantic similarity, failing when an answer requires traversing 3-to-4 relationship hops across systems, primary vendors, sub-tier cloud providers, and regulatory frameworks. In this 12-step hands-on lab, you will build a low-cost Hybrid Graph RAG pipeline combining local ChromaDB vector search (using your deployed text-embedding-3-small model), an ontology-driven Property Graph in Azure Cosmos DB for Apache Gremlin (Serverless tier) alongside OneLake-compatible Vertex/Edge Parquet tables, and grounded reasoning via gpt-5.4-mini in Microsoft Foundry.

**Learning Outcomes**

* Understand Vector DB indexing and embedding retrieval fundamentals alongside the structural limits of chunk-only RAG on multi-hop queries.  
* Design a domain ontology (System, Vendor, SubTierSupplier, Regulation) and model equivalent Vertex/Edge tables for OneLake (Fabric Graph GQL pattern) and Azure Cosmos DB for Gremlin.  
* Provision a low-cost Azure Cosmos DB for Apache Gremlin Serverless account (< $0.05 for the entire lab) using Azure CLI.  
* Implement a Hybrid Graph RAG orchestrator that performs LLM entity linking, multi-hop Gremlin graph traversal, ChromaDB vector retrieval, and grounded synthesis with gpt-5.4-mini.  
* Quantitatively benchmark Vector-Only RAG vs. Hybrid Graph RAG recall using an automated JSON evaluation harness and execute clean resource teardown.

**Topics Covered - Curriculum Alignment & Low-Cost Architecture Matrix**

| Curriculum Topic | Lab Steps | Low-Cost Implementation & Design Choice |
| :---- | :---- | :---- |
| Vector DB fundamentals & enterprise retrieval | Steps 1-4 | Local persistent ChromaDB + Azure Foundry text-embedding-3-small ($0.00 hosting cost). |
| Knowledge graphs, ontologies, Cosmos DB Gremlin & OneLake patterns | Steps 5-8 | Domain ontology exported as OneLake Vertex/Edge Parquet tables + Azure Cosmos DB Gremlin Serverless (~$0.02/hr). |
| Graph RAG vs. Traditional RAG: trade-offs & multi-hop reasoning | Steps 4 & 10 | Side-by-side failure analysis of 2-chunk vector search vs. 3-hop Gremlin traversal across suppliers & regulations. |
| Hybrid architectures combining vector + graph retrieval | Steps 9-12 | Entity linking -> Gremlin multi-hop paths + ChromaDB unstructured context -> gpt-5.4-mini synthesis & evaluation. |

**End-to-End Hybrid Graph RAG Architecture**

```text
USER MULTI-HOP RISK QUERY ("Which critical systems & regulations are exposed to CloudScale Hosting Ltd?")
                                            |
                                            v
    +-------------------------------------------------------------------------------+
    |         MICROSOFT FOUNDRY DEPLOYMENT (gpt-5.4-mini + text-embedding-3-small)  |
    |                                                                               |
    |  [Stage 1: Entity Linking] --> Maps query terms to Ontology Seed Vertices     |
    |         |                                                                     |
    |         +--> [Stage 2: Graph Retrieval] --> Azure Cosmos DB for Gremlin       |
    |         |       +-- Multi-hop Traversals: System -> Vendor -> SubTierSupplier |
    |         |       +-- OneLake Pattern: vertices.parquet & edges.parquet         |
    |         |                                                                     |
    |         +--> [Stage 3: Vector Retrieval] --> Local ChromaDB + Embeddings      |
    |                 +-- Top-K Unstructured Incident & Regulatory Excerpts         |
    |                                                                               |
    |  [Stage 4: Hybrid Context Fusion] --> Grounded Multi-Hop Synthesis & Audit    |
    +-------------------------------------------------------------------------------+
```

**PHASE 1: Workspace Setup, .env Configuration & Vector DB Baseline (Steps 1-4)**

Set up the Python workspace, configure Foundry endpoints, and observe why traditional Vector-Only RAG misses multi-hop relationships.

**Step 1: Initialize Lab Directory & Python Virtual Environment**

**Why We Are Doing This Step:** Isolating dependencies inside a dedicated virtual environment prevents version conflicts between gremlinpython, chromadb, and the OpenAI/Azure Identity SDKs.

**Execution**

1. Open VS Code and launch an integrated PowerShell terminal.

2. Create a folder named graph_rag_lab, extract all files from Graph_RAG_Lab_Artifacts.zip into it, and activate a virtual environment.

```powershell
mkdir graph_rag_lab
cd graph_rag_lab
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Expected Output:** Terminal prompt displays the (venv) prefix inside the graph_rag_lab directory containing all 7 artifact files.

**Step 2: Install Python Dependencies**

**Why We Are Doing This Step:** Installs the required libraries for local vector storage (chromadb), Apache TinkerPop Gremlin graph queries (gremlinpython), OneLake Parquet export (pandas, pyarrow), and Foundry inference (openai, azure-identity).

**Execution**

1. Run pip install -r requirements.txt inside your activated virtual environment.

```powershell
pip install -r requirements.txt
```

**Expected Output:** All packages install cleanly with exit code 0 and zero dependency conflicts.

**Step 3: Configure .env with Existing Microsoft Foundry Endpoints & Sign In**

**Why We Are Doing This Step:** Storing endpoints and deployment names in .env via python-dotenv avoids hardcoding secrets and ensures all scripts share identical configuration.

**Execution**

1. Copy .env.example to .env and populate AZURE_AI_FOUNDRY_ENDPOINT, CHAT_MODEL_DEPLOYMENT=gpt-5.4-mini, and EMBEDDING_MODEL_DEPLOYMENT=text-embedding-3-small (leave Cosmos DB fields blank until Step 6).

2. Authenticate your Azure CLI session using az login.

```powershell
Copy-Item .env.example .env
az login

# Verify these lines in .env:
# AZURE_AI_FOUNDRY_ENDPOINT=https://<your-foundry-resource>.services.ai.azure.com/openai/v1
# CHAT_MODEL_DEPLOYMENT=gpt-5.4-mini
# EMBEDDING_MODEL_DEPLOYMENT=text-embedding-3-small
```

**Expected Output:** az login completes successfully and .env contains your active Microsoft Foundry endpoint and model deployment names.

**Step 4: Build Vector DB Index & Test Traditional Vector-Only RAG**

**Why We Are Doing This Step:** Demonstrates Vector DB fundamentals (chunk embedding + cosine similarity) and exposes the core limitation of traditional RAG: top-k semantic search misses indirect 3-hop links (such as TreasuryFX-Portal -> PayCore-Engine -> FinBridge -> CloudScale Hosting).

**Execution**

1. Inspect build_vector_index.py to see how enterprise_incident_reports.json is embedded with text-embedding-3-small and stored in ChromaDB.

2. Run python build_vector_index.py and inspect the retrieved document IDs and LLM answer.

```powershell
python build_vector_index.py
```

**Expected Output:** ChromaDB indexes 4 documents, retrieves only top-2 chunks (DOC-103 and DOC-102), and gpt-5.4-mini explicitly notes that the connection to TreasuryFX-Portal and MAS-TRM-9 cannot be determined from those chunks alone.

**PHASE 2: Ontology Modeling, OneLake Graph Tables & Cosmos DB Gremlin (Steps 5-8)**

Model an enterprise domain ontology, generate OneLake-compatible Parquet tables, and deploy a low-cost Serverless Cosmos DB Gremlin graph.

**Step 5: Retrieve Gremlin Endpoint & Key and Update .env**

**Why We Are Doing This Step:** Connects your local Python graph loader and Hybrid RAG pipeline to your newly provisioned Cosmos DB Gremlin endpoint.

**Execution**

1. Fetch your Gremlin endpoint hostname and primary key via Azure CLI (or copy from Azure Portal -> Keys).

2. Paste COSMOS_GREMLIN_ENDPOINT and COSMOS_GREMLIN_KEY into your .env file.

```powershell
$ACCT = "<your-cosmos-account-name>"
$RG = "<your-resource-group-name>"

echo "COSMOS_GREMLIN_ENDPOINT=$ACCT.gremlin.cosmos.azure.com"
az cosmosdb keys list --name $ACCT --resource-group $RG --query primaryMasterKey -o tsv
```

**Expected Output:** .env now contains valid values for COSMOS_GREMLIN_ENDPOINT and COSMOS_GREMLIN_KEY.

**Step 6: Generate OneLake-Pattern Graph Tables & Populate Cosmos DB Gremlin**

**Why We Are Doing This Step:** Demonstrates dual graph modeling: exporting canonical Vertex and Edge Parquet tables (the exact zero-ETL storage pattern used by OneLake / Fabric Graph GQL models) and loading the property graph into Azure Cosmos DB for Gremlin.

**Execution**

1. Open build_knowledge_graph.py to review the ontology schema: Vertices (System, Vendor, SubTierSupplier, Regulation) and Directed Edges (SUPPLIED_BY, HOSTED_ON, GOVERNED_BY, SETTLES_VIA).

2. Execute python build_knowledge_graph.py.

```powershell
python build_knowledge_graph.py
```

**Expected Output:** Creates onelake_graph_tables/vertices.parquet (10 vertices) and edges.parquet (9 edges), and loads all 10 vertices and 9 edges into Azure Cosmos DB VendorRiskGraph.

**Step 7: Verify Multi-Hop Graph Topology in Azure Portal Data Explorer**

**Why We Are Doing This Step:** Visually inspecting the property graph confirms that directed edges properly link TreasuryFX-Portal -> PayCore-Engine -> FinBridge Systems -> CloudScale Hosting Ltd.

**Execution**

1. In the Azure Portal, open your Cosmos DB account -> Data Explorer -> EnterpriseGraphDB -> VendorRiskGraph.

2. Run the Gremlin query g.V() in the Gremlin console and click the Graph visualization tab.

```text
g.V().has('id', 'CloudScale Hosting Ltd').inE().outV().inE().outV().path().by('id').by(label)
```

**Expected Output:** Data Explorer displays the interactive node-and-edge graph and returns the 2-hop paths from PayCore-Engine and VaultKMS-Service to CloudScale Hosting Ltd.

**PHASE 3: Hybrid Graph RAG Pipeline, Evaluation & Cost Teardown (Steps 9-12)**

Fuse Gremlin multi-hop paths with ChromaDB vector chunks in gpt-5.4-mini, benchmark recall gains, and clean up cloud resources.

**Step 8: Inspect Hybrid Graph RAG Architecture in hybrid_graph_rag.py**

**Why We Are Doing This Step:** Understanding the 4-stage pipeline (Entity Linking -> Multi-Hop Gremlin Traversal -> Vector Semantic Search -> Hybrid Context Fusion) clarifies how structured graph topology complements unstructured document context.

**Execution**

1. Open hybrid_graph_rag.py in VS Code and examine extract_seed_entities(), query_cosmos_gremlin_multihop(), and run_hybrid_graph_rag().

```powershell
# Key Multi-Hop Gremlin Traversal inside hybrid_graph_rag.py:q_2hop = (    f"g.V('{entity}').inE().as('e1').outV().as('v1')"    f".inE().as('e2').outV().as('v2')"    f".select('v2', 'e2', 'v1', 'e1').by('id').by(label).by('id').by(label)")
```

**Expected Output:** Code review confirms that entity linking maps natural-language names to canonical ontology IDs before executing Gremlin traversals.

**Step 9: Execute the End-to-End Hybrid Graph RAG Pipeline**

**Why We Are Doing This Step:** Proves how combining Cosmos DB Gremlin traversals with ChromaDB excerpts enables gpt-5.4-mini to uncover the full 3-hop blast radius-including TreasuryFX-Portal via SETTLES_VIA -> PayCore-Engine.

**Execution**

1. Run python hybrid_graph_rag.py in your terminal and compare the output against Step 4's Vector-Only RAG result.

```powershell
python hybrid_graph_rag.py
```

**Expected Output:** Outputs seed node ['CloudScale Hosting Ltd'], multi-hop graph paths linking PayCore-Engine, VaultKMS-Service, TreasuryFX-Portal, DORA-Art-28, and GDPR-Art-32, and a complete synthesized risk analysis.

**Step 10: Run Automated Comparative Evaluation (Vector RAG vs. Hybrid Graph RAG)**

**Why We Are Doing This Step:** Quantitatively measuring entity recall across multi-hop queries provides objective evidence of Graph RAG's accuracy lift over traditional vector retrieval.

**Execution**

1. Run python evaluate_graph_rag.py to benchmark Vector-Only RAG vs. Hybrid Graph RAG on 5 required multi-hop entities and generate graph_rag_scorecard.json.

```powershell
python evaluate_graph_rag.py
```

**Expected Output:** Vector-Only RAG scores partial recall (40%-60%), whereas Hybrid Graph RAG achieves 100.0% recall (PASS) and saves graph_rag_scorecard.json.

**Lab Verification Scorecard**

| Verification Item | Acceptance Criteria | Result |
| :---- | :---- | :---- |
| Vector DB Baseline | ChromaDB indexes 4 reports via text-embedding-3-small and demonstrates multi-hop recall limits. | PASS / FAIL |
| OneLake Graph Modeling | vertices.parquet (10 rows) and edges.parquet (9 rows) exported cleanly to onelake_graph_tables/. | PASS / FAIL |
| Cosmos DB Gremlin Serverless | VendorRiskGraph populated with 10 vertices and 9 directed edges under Serverless capacity mode. | PASS / FAIL |
| Hybrid Graph RAG Pipeline | hybrid_graph_rag.py fuses Gremlin multi-hop paths + ChromaDB chunks into gpt-5.4-mini synthesis. | PASS / FAIL |
| Evaluation & Teardown | evaluate_graph_rag.py achieves 100.0% recall; rg-graphrag-lab deleted cleanly. | PASS / FAIL |

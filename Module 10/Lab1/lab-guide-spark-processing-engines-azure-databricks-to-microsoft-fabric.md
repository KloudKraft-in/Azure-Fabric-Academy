# Lab Guide: Spark Processing Engines — Azure Databricks to Microsoft Fabric via OneLake Shortcut (UI-Only, Zero-Cost)

**Core Concept:** Azure Databricks writes a Delta table (`bronze_orders`) to existing Azure Data Lake Storage Gen2 (ADLS Gen2) using Serverless Compute governed via a Unity Catalog External Location. Microsoft Fabric mounts that exact Delta path via a zero-copy OneLake Shortcut and runs the identical PySpark aggregation on a serverless Starter Pool.

**Constraints Met:**

* **Zero Fabric F-SKU Capacity:** Operates entirely within the Microsoft Fabric Free Trial (Trial workspace license mode) without provisioning standalone paid capacities.
* **Zero New Resource Groups:** Reuses `Kraft-FabricAcademy` and the existing ADLS Gen2 storage account (`kraftfabricstore`).
* **Zero VM Cluster Management in Databricks:** Uses Databricks Serverless compute for notebooks—eliminating cluster creation, VM sizing, and idle auto-termination setup.
* **100% UI-Driven:** Credential setup, external location registration, notebook execution, storage shortcut creation, and verification occur entirely via web browser interfaces.

## Comparison Table

| Dimension | Azure Databricks | Microsoft Fabric |
| :--- | :--- | :--- |
| **Spark Engine** | Apache Spark 3.x (Databricks Serverless Runtime) | Apache Spark 3.x (Fabric Spark Runtime) |
| **Storage Layer** | Delta Lake on ADLS Gen2 (via Unity Catalog External Location) | Delta Lake via OneLake Shortcut (zero-copy) |
| **Compute Packaging** | Serverless Compute (no VM cluster provisioning) | Serverless Spark Starter Pool (\~5–10s start) |
| **Billing / Tier** | Serverless DBU consumption (zero VM orchestration) | Free Trial Workspace (zero F-SKU capacity) |

## 2. Part 1: Write & Aggregate Delta Data in Azure Databricks (Serverless, UI-Only)

### Step 1.1: Open Existing Databricks Workspace in Kraft-FabricAcademy

**Action:**

1. Open the Azure Portal (`portal.azure.com`).
2. In the top search bar, search for **Resource groups** and select **Kraft-FabricAcademy**.
3. Locate and click the existing Azure Databricks workspace resource (`kraft-fabric-brick`), then click **Launch Workspace**.

**Why we did this step:** Reuses the pre-provisioned Azure Databricks workspace and existing permissions in `Kraft-FabricAcademy` without creating extra resources.

### Step 1.2: Authorize ADLS Gen2 for Serverless via Unity Catalog External Location

**Action:**

1. Ensure an Azure Access Connector for Azure Databricks (or Service Principal) has the **Storage Blob Data Contributor** role assigned on storage account `kraftfabricstore` in Azure Portal. (Click on `kraftfabricstore` -> Click on **Access Control (AWS)** from left panel -> Click on **Add + Add Role Assignments** -> In Search bar, type `Storage Blob Data Contributor` -> After Next, Click on **Select Members** & type access connector name -> Click on **Review + assign**)
2. Open your existing ADLS Gen2 storage account -> **Access keys**, and note the storage account name, container name, and access key.
   * storage account name - `kraftfabricstore`
   * container name - `fabriccontainer`
   * access key - Use Access Key 1
3. In the Databricks workspace left sidebar, click **Catalog** → **+** → **Create an external location**.
4. Name it `ext_kraftfabricstore`, storage type **Azure Data Lake Storage**, set the URL to `abfss://<container_name>@<storage_account_name>.dfs.core.windows.net/`, **Create new storage credential**, Enter Access Connector ID and click **Create**.

**Why we did this step:** Databricks Serverless compute enforces Unity Catalog governance and prohibits setting `fs.azure.account.key.*` in notebook code; registering an External Location grants Serverless notebooks secure, credential-free access to `fabriccontainer`.

### Step 1.3: Write `bronze_orders` Delta Table Using Serverless Compute

**Action:**

1. In Databricks, click **Workspace** → **Users** → your user folder → **Create** → **Notebook (Python)**, and name it `dbx_bronze_orders_delta_bridge`.
2. In the top-right compute selector of the notebook, ensure **Serverless** is selected.
3. Paste the code below into Cell 1 and click **Run cell**:

```python
from pyspark.sql import functions as F
storage_account = "<YOUR_EXISTING_STORAGE_ACCOUNT>"
container = "<YOUR_EXISTING_CONTAINER>"
data = [
    (101, "Asha", 250.00, "West"),
    (102, "Rohan", 480.50, "South"),
    (103, "Meera", 120.00, "West"),
    (104, "Vikram", 910.00, "North"),
    (105, "Neha", 340.00, "South")
]
bronze_path = f"abfss://{container}@{storage_account}.dfs.core.windows.net/dbx_migration/bronze_orders"
spark.createDataFrame(data, ["order_id", "customer", "amount", "region"]).write.format("delta").mode("overwrite").save(bronze_path)
```

**Why we did this step:** Executes the Delta Lake write on Databricks Serverless compute and persists `_delta_log` + Parquet files directly to external ADLS Gen2 storage without hardcoding storage keys in the notebook.

### Step 1.4: Navigate Azure Portal UI to Verify Table Creation

**Action:**

1. Open Azure Portal (`portal.azure.com`) → **Kraft-FabricAcademy** → storage account `kraftfabricstore`.
2. Under **Data storage**, click **Containers** → `fabriccontainer` → `dbx_migration` → `bronze_orders`.
3. Confirm that the `_delta_log` folder and `.parquet` data file(s) are present.

**Why we did this step:** Confirms from the underlying ADLS Gen2 directory that the `bronze_orders` Delta table was written by Serverless compute before running aggregations and creating the Fabric shortcut.

### Step 1.5: Run the 5-Line PySpark Aggregation on Databricks Serverless

**Action:**

1. Add a second cell in `dbx_bronze_orders_delta_bridge`, paste the aggregation below, and click **Run cell**:

```python
gold_df = (
    spark.read.format("delta").load(bronze_path)
         .groupBy("region")
         .agg(F.count("order_id").alias("total_orders"), F.sum("amount").alias("total_revenue"))
)
display(gold_df)
```

2. Verify the output table matches: South (2, 820.5), West (2, 370), North (1, 910).

**Why we did this step:** Establishes the baseline Spark execution output on Databricks Serverless compute to compare directly against Microsoft Fabric's Serverless Starter Pool in Part 2.

## 3. Part 2: Mount via OneLake Shortcut & Run in Microsoft Fabric

### Step 2.1: Find a Zero-Capacity Trial Workspace & Create Lakehouse

**Action:**

1. Go to **Workspaces**, find assigned workspace (eg. `academy-data`), click on **Workspace settings** -> **Workspace type** -> **Edit** -> Click on **Fabric Trial** -> Click on **Select**.
2. Click **+ New item** -> **Lakehouse**, name it `lh_dbx_bridge`, and click **Create**.

**Why we did this step:** Activates Fabric's SaaS Lakehouse and serverless Spark runtime with zero F-SKU capacity allocation.

### Step 2.2: Prepare Shortcut Target Under Files in Lakehouse

**Action:**

1. In the `lh_dbx_bridge` Lakehouse Explorer pane, locate the **Files** folder.
2. Hover over or click the `...` menu next to **Files** and select **New shortcut** -> **Azure Data Lake Storage Gen2**
3. Keep **New connection** selected, enter `https://kraftfabricstore.dfs.core.windows.net`, choose **Account key** under Authentication kind, paste the `kraftfabricstore` storage access key, select only `bronze_orders` (`fabriccontainer/dbx_migration/bronze_orders`) and click **Next**

**Why we did this step:** Creating the ADLS Gen2 shortcut under **Files** prevents Fabric from showing the Unidentified table warning while still giving zero-copy OneLake access to the `_delta_log` and `.parquet` files written by Azure Databricks.

### Step 2.3: Run the Exact Same 5-Line PySpark Aggregation on Fabric's Starter Pool

**Action:**

1. Click the `academy-data` workspace icon in the far-left navigation bar
2. Click **+ New item** in the top-left of the workspace
3. Search for or select **Notebook**, Name the notebook `nb_fabric_bronze_orders_bridge` , then in the notebook's left Explorer pane click **Add data items** -> **From OneLake catalog** -> select `lh_dbx_bridge` (notice no cluster creation—Fabric attaches a serverless Starter Pool in \~5–10 seconds).
4. Paste the exact same 5-line PySpark aggregation below (reading the shortcutted `bronze_orders` table) and click **Run cell**:

```python
from pyspark.sql import functions as F
gold_df = (
    spark.read.format("delta")
    .load("Files/bronze_orders")
    .groupBy("region")
    .agg(
        F.count("order_id").alias("total_orders"),
        F.sum("amount").alias("total_revenue"),
    )
)
display(gold_df)
```

**Why we did this step:** Proves "same Spark engine, different packaging"—the identical PySpark logic executes on Fabric's instant serverless Starter Pool over the live shortcutted Delta table and returns the exact same results as Databricks.
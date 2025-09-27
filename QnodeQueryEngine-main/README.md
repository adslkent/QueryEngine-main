# QNode Query Services Instructions
This document provides instructions for setting up and using Query Services API and Qbrain Services API. The system requires proper configuration through environment variables and the `query_engine_config.cfg` file and `qbrain_engine_config.cfg`

> Quick Note: Query Services and Qbrain Services share several components and are therefore housed in the same project directory to avoid code duplication.

---
### 1. Project Structure Guide

```
Qnode/
├── databases/
│   ├── helpers/
│   ├── vector_db/
├── doc/
├── prompt_templates/
├── query_engine/
│   ├── auth/
│   ├── config/
│   │   ├── query_engine_config.cfg
│   │   └── qbrain_engine_config.cfg
│   │   └── ...
│   ├── data_modeling/
│   ├── fusion/
│   │   ├── reranker.py
│   ├── helper/
│   ├── logging/
│   ├── rag_tasks/
│   ├── search/
│   ├── service_modules/
│   │   ├── qbrain_query.py
│   │   ├── qnode_query.py
│   │   ├── ...
│   ├── services/
│   │   ├── qbrain_service.py
│   │   ├── qnode_service.py
│   ├── qbrain_app.py
│   ├── qnode_app.py
```

**Key Directories:**

- `databases/vector_db`: provide connection for PostgreSQL datapool and query functions.
- `prompt_templates/`: prompt templates for language models.
- `query_engine/`: the main directory of qnode and qbrain services
- `query_engine/qnode_app.py`: Qnode API application (main entry)
- `query_engine/qbrain_app.py`: Qbrain API application (main entry)
- `query_engine/services`: Function components for qbrain and qnode services
---

## 2. Development Guide

### Prerequisites

- **Python**: 3.11.x (see `pyproject.toml`)
- **Poetry**: for dependency management (`pip install poetry==1.8.3`)
- **Docker** (optional, for containerized development)
- **PostgreSQL**, **Redis**, and **DynamoDB**: running instances (local or cloud)

### Setup

1. **Clone the repository:**
   ```sh
   git clone <repo-url>
   cd Qnode
   ```

2. **Install dependencies:**
   ```sh
   poetry install
   ```

3. **Activate Virtual Environment**
   ```sh
   poetry shell
   ```

4. **Set up environment variables:**
   - Configure PostgreSQL, Redis, and
    ```
    # Environment
    ENV=dev

    # For the Jina reranker service
    JINA_API_KEY=your_jina_api_key

    # Database credentials
    # Qnode
    QNODE_POSTGRESQL_HOST=qiri-qnode.cdiuo8kqiyxu.ap-southeast-2.rds.amazonaws.com
    QNODE_POSTGRESQL_DB=postgres
    QNODE_POSTGRESQL_USER=Qiri_Postgres
    QNODE_POSTGRESQL_PASSWORD=...

    # Qbrain
    QBRAIN_POSTGRESQL_HOST=qiri-qbrain-x.cdiuo8kqiyxu.ap-southeast-2.rds.amazonaws.com
    QBRAIN_POSTGRESQL_DB=postgres
    QBRAIN_POSTGRESQL_USER=postgres
    QBRAIN_POSTGRESQL_PASSWORD=...

    # For OpenAI services (embeddings and completion)
    # Depends on whether you are using OpenAI or Azure OpenAI
    OPENAI_API_KEY=your_openai_api_key

    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT=https://qiri-azure-openai.openai.azure.com/
    AZURE_OPENAI_API_KEY=...
    AZURE_AISERVICE_ENDPOINT=https://freya-m9nylw9w-eastus2.cognitiveservices.azure.com/
    AZURE_AISERVICE_API_KEY=...

    # Azure OpenAI Embedding
    AZURE_EMBEDDING_ENDPOINT=https://qiri-azure-openai.openai.azure.com/
    AZURE_EMBEDDING_API_KEY=...
    ```
    The secrets can be found in the [AWS Secret Manager](https://ap-southeast-2.console.aws.amazon.com/secretsmanager/secret?name=dev%2Fqnode&region=ap-southeast-2)


5. **Run the local development server:**
   Remember to activate your virtural environment before running `uvicorn`.

   Start the qnode server:
   ```sh
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

   Start the qbrain server:
   ```sh
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8005
   ```

5. **Access your local Swagger API Doc:**

    Qnode: http://127.0.0.1:8001/docs

    Qbrain: http://127.0.0.1:8005/docs


## 3. Configuration Guide
The Qnode and Qbrain services are configuration-driven. It allows you to adjust parameters for tasks such as hybrid search and reranking, 

The query_engine_config.cfg file controls all aspects of the query service's behavior. You can find it in the `query_engine/config` directory.
```
|-- qnode
|   |-- query_engine
|       |-- config
|           |-- qbrain_engine_config.cfg
|           |-- qnode_engine_config.cfg
```

Here's how to configure key sections:

### Model Configuration
```
[qnode_task]

[qnode_task.draft_answer]
model_name = "gpt-4.1-mini"
azure_api_version = "2025-01-01-preview"
temperature = 0.1
max_tokens = 640

[qnode_task.verify_answer]
model_name = "gpt-4.1-nano"
azure_api_version = "2025-01-01-preview"
temperature = 0.3
max_tokens = 100

[qnode_task.embedding]
model_name = "text-embedding-3-small"
azure_api_version = "2023-05-15"
```

### Search Configuration
```
[search]
description = A search engine that retrieves the most relevant documents from the knowledge base.

[search.semantic]
# The fields to display in the search results
# DO NOT CHANGE THE FIELDS
display_fields = ["object_id", "chunk_id", "chunk_text"]
top_n = 50
index_name = chunk_hnsw_consine_index
similarity_threshold = 0.3

[search.fulltext]
# The fields from PostgreSQL to display in the search results
# DO NOT CHANGE THE ORDER OF THE FIELDS
display_fields = ["object_id", "chunk_id", "chunk_text"]
target_fields = ["chunk_text"]
top_n = 50

[search.hybrid]
# The fields from PostgreSQL to display in the search results
# DO NOT CHANGE THE FIELDS
display_fields = ["object_id", "chunk_id", "chunk_text"]

[search.hybrid.parallel]
max_workers = 32
```

### RAG Drafter Configuration
```
[rag-drafter]
group_num = 10         # Number of context groups to create
doc_num = 2            # Chunks per group
max_overlap = 4        # Maximum overlap between groups
```

### Fusion Configuration
```
[search.fusion]
query_top_n = 50  # Retrieve top n results from each search (semantic search + full-text search)
fused_top_n = 10  # Return top n from the fused results

[search.fusion.rrf]
k = 60
```
* k is a constant added to the rank of each document when computing its reciprocal score.

### Reranker Configuration
```
[reranker]
target = jina

[reranker.jina]
base_url = https://api.jina.ai/v1/rerank
model_name = jina-reranker-v2-base-multilingual
```

## 4. Deployment Guide

### Docker Deployment

The project includes a multi-stage `Dockerfile` for efficient builds and production-ready deployment. It is currently host on AWS EC2 instances.

> Dont't forget to update the version for the app server before deployment.
```
app = FastAPI(
    title="Qnode API",
    description="API for Qiri.ai query engine",
    version="1.0.6",
    lifespan=lifespan
)
```

**Build the Docker image:**

Qnode Image:
```sh
docker build --platform linux/amd64 -t qnode/query-engine:{LATEST-VERSION} -f Dockerfile.qnode .
```

Qbrain Image:
```sh
docker build --platform linux/amd64 -t qiri/qbrain:{LATEST-VERSION} -f Dockerfile.qbrain .
```

**Push the Docker image to AWS ECR** 

Navigate to 
* [AWS ECR - Qnode](https://ap-southeast-2.console.aws.amazon.com/ecr/repositories/private/354918396658/qiri/qnode?region=ap-southeast-2)
* [AWS ECR - Qbrain](https://ap-southeast-2.console.aws.amazon.com/ecr/repositories/private/354918396658/qiri/qbrain?region=ap-southeast-2)

and click the `Vire Push Command` button.

Follow the instructions in the pop-up to push the docker image to ECR.

**Deploy the App Server via AWS ECS** 
Navigate to [AWS ECS](https://ap-southeast-2.console.aws.amazon.com/ecs/v2/getStarted?region=ap-southeast-2)

1. Navigate to **Task definition** -> **RunQnodeV1-0-3** -> **Create new version**
    * For Qbrain, Navigate to **Task definition** -> **RunQbrain-V-1-0-0** -> **Create new version**
2. In the **Create new task definition revision**, go to **Container - 1** and update the `Image URI` to your latest image version
3. (Optional) if you have any secrets updated, go to (AWS Secrets Manager)[https://ap-southeast-2.console.aws.amazon.com/secretsmanager/secret?name=dev%2Fqnode&region=ap-southeast-2] to update your secrets.
4. If you have secrets updated, accordingly you need to update **Environment variables** in the **Create new task definition revision** to link your Secrets Manager.
5. Make any other required updates in the **Create new task definition revision**.
6. Click the **Create** button.
7. Navigate to **Cluster** -> **qiri-qnode-dev**
    * For Qbrain, Navigate to **Cluster** -> **qiri-qbrain-dev**
8. Under **qiri-qnode-dev**, select a service name you want to deploy to, then click the **Update** button.
9. In the **Update RunQbrain...**, 
    * Click `Force new deployment`
    * Select your latest **Task definition revision**
    * Click **Update**

**Note:**
Since we have limited resources on AWS EC2, after creating a new update, you may want to go to Tasks and stop the last task, to get the new provisoning task running.

---

## 6. License

Qiri.ai. Copyright (c) 2024. All rights reserved.

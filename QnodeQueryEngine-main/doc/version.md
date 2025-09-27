### QNode version: 1.0.0 (Author: Freya Mao)
- Build the PostgreSQL vector database service.
- Build dense search, fulltext search, and hybrid search.
- Add a new API endpoint for querying the QNode.

### QNode version: 1.0.1 (Author: Freya Mao)
- Add a new API endpoint for generating API keys.
- Enable the API key authentication.
- Add the logger (dev for console output, prod for json output on AWS CloudWatch)
- Add "Qnode name" in the log.
- Using AWS Secrets Manager to store the API keys and secrets.v
= Using AWS ECS Task Definition to manage environment variables

### QNode version: 1.0.2 (Author: Freya Mao)
- RAG verifier
- Safely close database with context manager
- query qnode using api key
- Add qnode api key in the output "sources"
- Use litellm for model inference
- Guide rag drafter response with more details

### QNode version: 1.0.3 (Author: Freya Mao)
- Calculate total token usage
- Exception handling: qnode not exist (404)
- Exception handling: qnode exist but empty (404)

### QNode version: 1.0.4 (Author: Freya Mao)
- HNSW index check

### QNode version: 1.0.5 (Author: Freya Mao)
- Enhance JSON format LLM output

### QNode version: 1.0.6 (Author: Freya Mao)
- Refine full text search with multiple keywords

[1.0.6 - qnode]
- Consider answer draft answer for subquery rather than user prompt [TODO]
- solve invalid json format LLM output [TODO]


### QBrain version: 1.0.0 (Author: Freya Mao)
- Adapt to QBrain
- Make fallbacks for failed inferences
- Full text search across multiple fields

### QBrain version: 1.0.1 (Author: Freya Mao)
- Fixed the "string is too long for tsvector" issue
- Adapted to search for chunks in qbrain
- Added fallback solutions while either vector search or full-text search fails

### QBrain version: 1.0.2 (Author: Freya Mao)
- Enhance JSON format LLM output

### QBrain version: 1.0.3 (Author: Freya Mao)
- Refine full text search with multiple keywords

### QBrain version: 1.0.4 (Author: Freya Mao)
- Fixed missing retrieved qbrain results

[1.0.3 - qbrain]
- Authorization with user access token [TODO]
[Unreleased]
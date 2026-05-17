# Azure Configuration Guide for Smart Real Estate Assistant

This guide explains how to configure the Azure resources required by the project:

- Azure OpenAI
- Azure AI Search
- Azure Blob Storage

It is written for the current project structure in this repository and maps each Azure resource directly to the environment variables used by the backend.

## 1. Architecture You Are Configuring

This application uses Azure in the following way:

1. Property documents are stored in Blob Storage.
2. The backend reads and chunks those documents.
3. Azure OpenAI generates embeddings for each chunk.
4. Azure AI Search stores those chunks and vectors.
5. At question time, Azure AI Search retrieves relevant chunks.
6. Azure OpenAI generates the grounded answer using only retrieved context.

## 2. Azure Resources You Need

Create these three resources in the same Azure subscription:

1. An Azure OpenAI resource
2. An Azure AI Search service
3. A Storage Account with Blob Storage enabled

Recommended for a clean MVP:

- Use the same Azure region whenever possible, but check model availability for Azure OpenAI first.
- Use a dedicated resource group, for example: `rg-smart-real-estate-assistant`
- Use naming that is easy to recognize:
  - `aoai-smartrealestate-dev`
  - `srch-smartrealestate-dev`
  - `stsmartrealestate01`

## 3. Create the Resource Group

In the Azure portal:

1. Go to `Resource groups`
2. Select `Create`
3. Choose your subscription
4. Enter a name such as `rg-smart-real-estate-assistant`
5. Choose the region you want to use
6. Create the resource group

## 4. Create Azure OpenAI

This project needs two model deployments:

- One chat model deployment
- One embedding model deployment

### 4.1 Create the Azure OpenAI resource

In the Azure portal or Azure AI Foundry:

1. Create an `Azure OpenAI` resource
2. Put it in `rg-smart-real-estate-assistant`
3. Choose a supported region
4. After creation, open the resource

### 4.2 Deploy a chat model

Create a deployment for chat completions. Good MVP choices are:

- `gpt-4o-mini`
- `gpt-4o`

Use a deployment name you will reference in code, for example:

- `chat-real-estate`

Important:

- The project uses the deployment name, not just the base model name.
- The deployment name is what goes into `AZURE_OPENAI_DEPLOYMENT`.

### 4.3 Deploy an embedding model

Create a second deployment for embeddings. A common MVP choice is:

- `text-embedding-3-small`

Use a deployment name such as:

- `embedding-real-estate`

This deployment name goes into `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`.

### 4.4 Collect the values for `.env`

From the Azure OpenAI resource, collect:

- Endpoint
- API key
- Chat deployment name
- Embedding deployment name

Map them to:

```env
AZURE_OPENAI_ENDPOINT=https://<your-openai-resource>.openai.azure.com/
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_DEPLOYMENT=chat-real-estate
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=embedding-real-estate
AZURE_OPENAI_API_VERSION=2024-10-21
```

## 5. Create Azure AI Search

This project uses Azure AI Search for:

- document storage in the search index
- vector search
- semantic search
- metadata filtering

### 5.1 Create the search service

In the Azure portal:

1. Search for `Azure AI Search`
2. Create a new search service
3. Put it in the same resource group
4. Choose a billable tier suitable for vector and semantic scenarios

Recommended:

- `Basic` or higher for realistic MVP usage

### 5.2 Enable semantic ranking

Because the backend issues semantic queries, make sure semantic ranker is available/enabled on the search service. This project also uses vector fields in the index, so the service must support vector search.

### 5.3 Collect the values for `.env`

From the Azure AI Search resource, collect:

- Search endpoint
- Admin API key
- Index name you want the app to use

Recommended index name:

- `real-estate-rag-index`

Map them to:

```env
AZURE_SEARCH_ENDPOINT=https://<your-search-service>.search.windows.net
AZURE_SEARCH_API_KEY=<your-search-admin-key>
AZURE_SEARCH_INDEX_NAME=real-estate-rag-index
```

## 6. Create Azure Storage

This project uses Blob Storage to hold uploaded or source documents.

### 6.1 Create the storage account

In the Azure portal:

1. Search for `Storage accounts`
2. Create a new account
3. Put it in the same resource group
4. Use standard general-purpose v2 storage

Recommended naming example:

- `stsmartrealestate01`

### 6.2 Create the blob container

After the account is created:

1. Open the storage account
2. Go to `Data storage` > `Containers`
3. Create a container named:

`documents`

That name maps directly to:

```env
AZURE_STORAGE_CONTAINER_NAME=documents
```

### 6.3 Collect the connection string

From the storage account:

1. Go to `Security + networking` > `Access keys`
2. Copy one of the connection strings

Map it to:

```env
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=...;AccountKey=...;EndpointSuffix=core.windows.net
AZURE_STORAGE_CONTAINER_NAME=documents
```

## 7. Update the Project Environment File

Edit:

`backend/.env`

Set these values:

```env
AZURE_OPENAI_ENDPOINT=https://<your-openai-resource>.openai.azure.com/
AZURE_OPENAI_API_KEY=<your-openai-key>
AZURE_OPENAI_DEPLOYMENT=chat-real-estate
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=embedding-real-estate
AZURE_OPENAI_API_VERSION=2024-10-21

AZURE_SEARCH_ENDPOINT=https://<your-search-service>.search.windows.net
AZURE_SEARCH_API_KEY=<your-search-admin-key>
AZURE_SEARCH_INDEX_NAME=real-estate-rag-index

AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=...;AccountKey=...;EndpointSuffix=core.windows.net
AZURE_STORAGE_CONTAINER_NAME=documents

BACKEND_CORS_ORIGINS=http://localhost:5173
USE_MOCK_SERVICES=false
```

Important:

- Set `USE_MOCK_SERVICES=false` only after all Azure resources are ready.
- If it remains `true`, the app will use the local mock pipeline instead of Azure.

## 8. Recommended Validation Order

Validate the setup in this order:

1. Confirm Azure OpenAI endpoint and key are correct.
2. Confirm both Azure OpenAI deployments exist.
3. Confirm Azure AI Search endpoint and admin key are correct.
4. Confirm the storage connection string works.
5. Start the backend.
6. Run ingestion.
7. Test chat queries.

## 9. First End-to-End Validation

After updating `backend/.env`:

1. Start the backend
2. Call:

`POST /api/ingest`

3. Then call:

`GET /api/properties`

4. Then call:

`POST /api/chat`

Example question:

`Which apartments in Curitiba have a balcony and allow pets?`

Expected outcome:

- the index is created
- documents are embedded
- chunks are uploaded to Azure AI Search
- the chatbot returns a grounded answer with citations

## 10. Common Mistakes

### Azure OpenAI

- Using the model name instead of the deployment name
- Creating only the chat deployment and forgetting the embedding deployment
- Choosing a region where the desired model is unavailable

### Azure AI Search

- Using the query key instead of the admin key for index creation
- Creating the service but not enabling semantic capabilities needed for your tier/configuration
- Pointing the app to the wrong index name

### Blob Storage

- Forgetting to create the `documents` container
- Copying the wrong connection string
- Blocking access through organization policies without updating the app auth approach

## 11. Security Notes

For this MVP, API keys and storage connection strings are acceptable for local development.

For a production version, you should move toward:

- Microsoft Entra ID where possible
- Managed Identity for backend-to-Azure access
- Azure Key Vault for secrets
- Private networking if required by client security policy

## 12. Useful Azure Portal Checklist

Before switching off mock mode, verify all of these are true:

- Azure OpenAI resource exists
- Chat deployment exists
- Embedding deployment exists
- Azure AI Search service exists
- Azure Storage account exists
- Blob container `documents` exists
- All values are copied into `backend/.env`
- `USE_MOCK_SERVICES=false`

## 13. Official References

This guide aligns with the following Microsoft Learn documentation:

- Azure OpenAI resource creation and model deployment:
  https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/create-resource?tabs=portal
- Azure OpenAI chat quickstart:
  https://learn.microsoft.com/en-us/azure/ai-services/openai/chatgpt-quickstart?pivots=rest-api
- Azure AI Search vector quickstart:
  https://learn.microsoft.com/en-us/azure/search/search-get-started-vector
- Azure AI Search index design:
  https://learn.microsoft.com/en-us/azure/search/search-how-to-create-search-index
- Azure AI Search vector index guidance:
  https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-create-index
- Azure Storage connection strings:
  https://learn.microsoft.com/en-us/azure/storage/common/storage-configure-connection-string


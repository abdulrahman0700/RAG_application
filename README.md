# mini_RAG

A minimal **Retrieval-Augmented Generation (RAG)** backend built with **FastAPI**, **LangChain**, and **MongoDB**.

The project is in an early stage (version `0.1`, beta). It currently implements the **file-ingestion and document-chunking pipeline**: you can upload documents to a project, validate and store them on disk, split them into overlapping text chunks with LangChain, and persist both project records and chunks in MongoDB. Vector embeddings, semantic retrieval, and LLM answer generation are planned next.

---

## Features

- ⚡ **FastAPI** backend with versioned routes (`/api/v1`)
- 🩺 **Health-check** endpoint reporting the app name and version
- 📤 **Project-based file upload** (`POST /api/v1/data/upload/{project_id}`):
  - auto-creates or fetches the project record in MongoDB (`project_id` must be alphanumeric)
  - content-type validation (plain text and PDF by default)
  - maximum file-size check (configurable, in MB)
  - asynchronous, chunked writes to disk using `aiofiles`
  - safe, unique file names (12-character random prefix + sanitized original name)
- ✂️ **Document processing & chunking** (`POST /api/v1/data/process/{project_id}`):
  - loads `.txt` (UTF-8 via `TextLoader`) and `.pdf` (via `PyPDFLoader`) files with `langchain-community`
  - splits text with `RecursiveCharacterTextSplitter` using configurable `chunk_size` and `overlap`
  - optional `do_reset` flag to delete existing chunks for a project before re-indexing
  - batched asynchronous writes to MongoDB (`bulk_write` in batches of 100)
- 🗄️ **Async MongoDB integration** via `motor` (`AsyncIOMotorClient`), with a **Docker Compose** setup included
- ⚙️ **Environment-based configuration** using `pydantic-settings` and a `.env` file
- 🧩 Clear separation into **routes**, **controllers**, **models** (`db_schemas`, `enums`), and **helpers**

## Roadmap

- [x] Project-based file upload and validation
- [x] Docker Compose setup for MongoDB and async database integration (`motor`)
- [x] Document loading (`.txt`, `.pdf`) and recursive text chunking (`chunk_size`, `overlap`)
- [x] Persist projects and text chunks in MongoDB (with optional project reset)
- [ ] Support additional file types (`.docx`, `.csv` — enum values already defined in `ProcessingEnums.py`)
- [ ] Generate embeddings and index them in a vector database
- [ ] Semantic search over a project's documents
- [ ] Answer questions with an LLM using the retrieved context

---

## Project Structure

```
mini_RAG/
├── LICENSE
├── README.md
├── docker/
│   └── docker-compose.yml         # Local MongoDB service configuration
└── src/
    ├── main.py                    # FastAPI app entry point; manages DB lifecycle & registers routers
    ├── requirements.txt           # Python dependencies
    ├── .env.examle                # Example environment configuration
    ├── assets/
    │   └── files/                 # Uploaded files, one folder per project (git-ignored)
    ├── controllers/
    │   ├── baseController.py      # Shared settings, paths, and random ID helper
    │   ├── ProjectController.py   # Creates and resolves project directories
    │   ├── DataValidator.py       # File validation and unique file-path generation
    │   └── ProcessController.py   # Document loading (.txt/.pdf) and recursive text chunking
    ├── helper/
    │   └── config.py              # Settings class (`Sittings`) loaded from .env
    ├── models/
    │   ├── BaseDataModel.py       # Shared database client and app settings base class
    │   ├── ProjectModel.py        # MongoDB CRUD operations for the `projects` collection
    │   ├── ChunkModel.py          # MongoDB CRUD & batched bulk insert for the `chunks` collection
    │   ├── db_schemas/
    │   │   ├── project.py         # Pydantic schema (`db_schema`) for project documents
    │   │   └── data_chunks.py     # Pydantic schema (`DataChunk`) for chunk documents
    │   └── enums/
    │       ├── DataBaseEnum.py    # MongoDB collection names (`projects`, `chunks`)
    │       ├── ProcessingEnums.py # Supported/planned file extensions
    │       └── ResponseEnums.py   # API response signal messages
    └── routes/
        ├── base.py                # Health-check route (`/api/v1/`)
        ├── data.py                # File-upload and document-processing routes (`/api/v1/data/...`)
        └── schemes/
            └── data.py            # Pydantic request schema (`ProcessRequest`)
```

---

## Getting Started

### Prerequisites

- Python 3.10 or newer
- `pip` (a virtual environment or Conda is recommended)
- **Docker** and **Docker Compose** (for running MongoDB locally), or an existing MongoDB instance

### 1. Clone the repository

```bash
git clone https://github.com/abdulrahman0700/mini_RAG.git
cd mini_RAG
```

### 2. Start MongoDB with Docker Compose

```bash
cd docker
docker compose up -d
cd ..
```

This starts a `mongo:latest` container (`mangodb_sevice`) exposed on `localhost:27017` with persistent data stored under `docker/mangodb`.

### 3. Create and activate a virtual environment

```bash
cd src
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

Or with Conda:

```bash
conda create -n mini-rag python=3.11
conda activate mini-rag
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the environment

Copy the example file to `.env` inside `src/` and adjust the values as needed:

```bash
cp .env.examle .env
```

> Make sure to set `MANGO_URL` to your MongoDB connection string (for example, `mongodb://localhost:27017` when using the included Docker Compose setup).

| Variable                  | Description                                        | Default                            |
| ------------------------- | -------------------------------------------------- | ---------------------------------- |
| `APP_NAME`                | Application name shown by the health check         | `"mini_RAG"`                       |
| `APP_VERSION`             | Application version (`0.x` means beta)             | `"0.1"`                            |
| `FILE_ALLOWED_TYPES`      | Accepted MIME types for uploads (JSON list)        | `["text/plain","application/pdf"]` |
| `FILE_MAX_SIZE`           | Maximum upload size in **MB**                      | `50`                               |
| `FILE_DEFAULT_CHUNK_SIZE` | Bytes read per chunk when saving uploads           | `512000` (≈ 500 KB)                |
| `MANGO_URL`               | MongoDB connection URI (required)                  | `""`                               |
| `MANGO_DATABASE`          | MongoDB database name                              | `"mini-rag"`                       |

### 6. Run the server

Run this from inside the `src/` directory so `.env` and local imports are resolved properly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

The API is available at `http://localhost:5000`, and interactive docs are at:

- Swagger UI: `http://localhost:5000/docs`
- ReDoc: `http://localhost:5000/redoc`

---

## API Reference

### Health check

```http
GET /api/v1/
```

**Response** — `200 OK`

```json
{
  "message": "App mini_RAG Works Fine with version 0.1 "
}
```

---

### Upload a file

```http
POST /api/v1/data/upload/{project_id}
Content-Type: multipart/form-data
```

| Parameter    | In        | Type   | Description                                                                 |
| ------------ | --------- | ------ | --------------------------------------------------------------------------- |
| `project_id` | path      | string | Alphanumeric project ID (auto-created in MongoDB and on disk if missing)    |
| `file`       | form-data | file   | The `.txt` or `.pdf` file to upload                                         |

**Example**

```bash
curl -X POST "http://localhost:5000/api/v1/data/upload/project1" \
     -F "file=@./my_document.pdf"
```

**Success response** — `200 OK`

```json
{
  "signal": "File Uploaded Successfully",
  "Unique_id": "a1b2c3d4e5f6_my_document.pdf"
}
```

The file is saved at `src/assets/files/{project_id}/{Unique_id}`.

**Error responses** — `400 Bad Request`

| `signal`                         | Cause                                        |
| -------------------------------- | -------------------------------------------- |
| `File Has Unsupported Type`      | The MIME type is not in `FILE_ALLOWED_TYPES` |
| `The File Size Has Exceeded`     | The file is larger than `FILE_MAX_SIZE` MB   |
| `Faliure in Uploading The File ` | An error occurred while writing the file     |

---

### Process a file into chunks

Loads a previously uploaded `.txt` or `.pdf` file, splits it into overlapping chunks, and saves the chunks to the `chunks` collection in MongoDB linked to the project's `_id`.

```http
POST /api/v1/data/process/{project_id}
Content-Type: application/json
```

| Parameter    | In   | Type   | Description                               |
| ------------ | ---- | ------ | ----------------------------------------- |
| `project_id` | path | string | Alphanumeric project ID                   |

**Request body** (`ProcessRequest`)

| Field        | Type   | Required | Default | Description                                                     |
| ------------ | ------ | -------- | ------- | --------------------------------------------------------------- |
| `file_id`    | string | Yes      | —       | The `Unique_id` returned by the upload endpoint                 |
| `chunk_size` | int    | No       | `100`   | Maximum number of characters per chunk                          |
| `overlap`    | int    | No       | `10`    | Character overlap between consecutive chunks                    |
| `do_reset`   | int    | No       | `0`     | Set to `1` to delete existing chunks for the project first      |

**Example**

```bash
curl -X POST "http://localhost:5000/api/v1/data/process/project1" \
     -H "Content-Type: application/json" \
     -d '{
           "file_id": "a1b2c3d4e5f6_my_document.pdf",
           "chunk_size": 500,
           "overlap": 50,
           "do_reset": 1
         }'
```

**Success response** — `200 OK`

```json
{
  "signal": "File Uploaded Successfully",
  "inserted_chunks": 42
}
```

**Error response** — `400 Bad Request`

Returned when processing produces no chunks (signal: `Processing Failed`).

---

## MongoDB Collections

| Collection | Schema      | Fields                                                                             |
| ---------- | ----------- | ---------------------------------------------------------------------------------- |
| `projects` | `db_schema` | `_id` (`ObjectId`), `project_id` (alphanumeric `str`)                              |
| `chunks`   | `DataChunk` | `_id` (`ObjectId`), `chunk_text` (`str`), `chunk_metadata` (`dict`), `chunk_order` (`int` > 0), `chunk_project_id` (`ObjectId`) |

---

## Tech Stack

| Package / Tool        | Version  | Purpose                                       |
| --------------------- | -------- | --------------------------------------------- |
| `fastapi`             | `0.165.0` | Web framework                                |
| `uvicorn[standard]`   | `0.55.0` | ASGI server                                   |
| `python-multipart`    | `0.0.34` | Handling `multipart/form-data` uploads        |
| `pydantic-settings`   | `2.16.4` | Typed settings from environment / `.env`      |
| `python-dotenv`       | `1.2.4`  | Loading `.env` files                          |
| `aiofiles`            | `25.1.0` | Asynchronous file I/O                         |
| `langchain`           | `1.7.0`  | Text splitting & RAG pipeline utilities       |
| `langchain-community` | `0.4.2`  | Document loaders (`TextLoader`, `PyPDFLoader`) |
| `pymupdf`             | `2.3`    | PDF processing dependency                     |
| `motor`               | `3.7.1`  | Async MongoDB driver                          |
| MongoDB               | `latest` | Document & chunk persistence (Docker Compose) |

---

## Contributing

Contributions, issues and feature requests are welcome.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push the branch: `git push origin feature/my-feature`
5. Open a Pull Request

## License

This project is licensed under the **Apache License 2.0**. See the [LICENSE](LICENSE) file for details.

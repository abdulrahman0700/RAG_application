# mini_RAG

A minimal **Retrieval-Augmented Generation (RAG)** application built with **FastAPI**.

The project is in an early stage (version `0.1`, beta). It currently provides the file-ingestion layer of a RAG pipeline: you upload documents to a project, and the API validates them and stores them on disk. Processing (chunking), embedding, retrieval and answer generation are planned next.

---

## Features

- ⚡ **FastAPI** backend with versioned routes (`/api/v1`)
- 🩺 **Health-check** endpoint that reports the app name and version
- 📤 **File upload** per project, with:
  - content-type validation (plain text and PDF by default)
  - maximum file-size check (configurable, in MB)
  - asynchronous, chunked writes to disk using `aiofiles`
  - safe, unique file names (random prefix plus a sanitized original name)
- ⚙️ **Environment-based configuration** using `pydantic-settings` and a `.env` file
- 🧩 Clear separation into **routes**, **controllers**, **models** and **helpers**

## Roadmap

- [x] Project-based file upload and validation
- [ ] File processing: split documents into chunks (`chunk_size`, `overlap`) — request schema already defined in `routes/schemes/data.py`
- [ ] Store chunks and metadata in a database
- [ ] Generate embeddings and index them in a vector database
- [ ] Semantic search over a project's documents
- [ ] Answer questions with an LLM using the retrieved context

---

## Project Structure

```
mini_RAG_application/
├── LICENSE
├── README.md
└── src/
    ├── main.py                    # FastAPI app entry point; registers the routers
    ├── requirements.txt           # Python dependencies
    ├── .env.examle                # Example environment configuration
    ├── assets/
    │   └── files/                 # Uploaded files, one folder per project (git-ignored)
    ├── controllers/
    │   ├── baseController.py      # Shared settings, paths and helpers
    │   ├── ProjectController.py   # Creates and resolves project directories
    │   └── DataValidator.py       # File validation and unique file-path generation
    ├── helper/
    │   └── config.py              # Settings class loaded from .env
    ├── models/
    │   └── enums/
    │       └── ResponseEnums.py   # Response signal messages
    └── routes/
        ├── base.py                # Health-check route
        ├── data.py                # File-upload route
        └── schemes/
            └── data.py            # Pydantic request schemas (ProcessRequest)
```

---

## Getting Started

### Prerequisites

- Python 3.10 or newer
- `pip` (a virtual environment or Conda is recommended)

### 1. Clone the repository

```bash
git clone https://github.com/abdulrahman0700/mini_RAG_application.git
cd mini_RAG_application/src
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

Or with Conda:

```bash
conda create -n mini-rag python=3.11
conda activate mini-rag
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the environment

Copy the example file to `.env` and adjust the values if needed:

```bash
cp .env.examle .env
```

| Variable                  | Description                                   | Default                               |
| ------------------------- | --------------------------------------------- | ------------------------------------- |
| `APP_NAME`                | Application name shown by the health check    | `"mini_RAG"`                          |
| `APP_VERSION`             | Application version (`0.x` means beta)        | `"0.1"`                               |
| `FILE_ALLOWED_TYPES`      | Accepted MIME types for uploads (JSON list)   | `["text/plain","application/pdf"]`    |
| `FILE_MAX_SIZE`           | Maximum upload size in **MB**                 | `50`                                  |
| `FILE_DEFAULT_CHUNK_SIZE` | Bytes read per chunk when saving uploads      | `512000` (≈ 500 KB)                   |

### 5. Run the server

Run this from inside the `src/` directory, so the `.env` file and the local imports are found:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

The API is now available at `http://localhost:5000`, and the interactive docs are at:

- Swagger UI: `http://localhost:5000/docs`
- ReDoc: `http://localhost:5000/redoc`

---

## API Reference

### Health check

```http
GET /api/v1/
```

**Response**

```json
{
  "message": "App mini_RAG Works Fine with version 0.1 "
}
```

### Upload a file

```http
POST /api/v1/data/upload/{project_id}
Content-Type: multipart/form-data
```

| Parameter    | In        | Type   | Description                                       |
| ------------ | --------- | ------ | ------------------------------------------------- |
| `project_id` | path      | string | Project the file belongs to (folder is auto-created) |
| `file`       | form-data | file   | The `.txt` or `.pdf` file to upload               |

**Example**

```bash
curl -X POST "http://localhost:5000/api/v1/data/upload/1" \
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

| `signal`                         | Cause                                         |
| -------------------------------- | --------------------------------------------- |
| `File Has Unsupported Type`      | The MIME type is not in `FILE_ALLOWED_TYPES`  |
| `The File Size Has Exceeded`     | The file is larger than `FILE_MAX_SIZE` MB    |
| `Faliure in Uploading The File ` | An error occurred while writing the file      |

---

## Tech Stack

| Package             | Purpose                                 |
| ------------------- | --------------------------------------- |
| `fastapi`           | Web framework                           |
| `uvicorn[standard]` | ASGI server                             |
| `python-multipart`  | Handling `multipart/form-data` uploads  |
| `pydantic-settings` | Typed settings from environment / `.env`|
| `python-dotenv`     | Loading `.env` files                    |
| `aiofiles`          | Asynchronous file I/O                   |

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

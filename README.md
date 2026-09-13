# 🚗 AI-Powered Vehicle Service Centre Knowledge and Booking Assistant

An AI-powered vehicle service management and knowledge assistant designed to help vehicle service centres manage customers, vehicles, service information, documents, and AI-based maintenance queries.

The system combines **FastAPI, PostgreSQL, JWT authentication, RAG (Retrieval-Augmented Generation), vector search, Groq AI, WebSocket communication, and Docker** to provide a practical vehicle-service assistance platform.

---

## 📌 Project Overview

The **Vehicle Service AI Assistant** provides a centralized platform where vehicle-related service information can be managed and customers can receive AI-assisted answers based on an approved knowledge base.

The AI assistant uses a **Retrieval-Augmented Generation (RAG)** pipeline so that answers can be grounded in uploaded vehicle maintenance documents rather than relying only on general AI knowledge.

The system also includes a **Vehicle Safety Guard** for potentially dangerous issues such as brake, steering, tyre, fuel-leak, and electrical-fire related problems.

---

## 🎯 Objectives

* Manage customer and vehicle information.
* Provide secure user authentication using JWT.
* Manage vehicle service information and service records.
* Provide document-based AI assistance using RAG.
* Store and search vehicle knowledge using vector embeddings.
* Generate AI responses using Groq.
* Provide relevant document sources with AI answers.
* Detect potentially dangerous vehicle-related questions.
* Prevent unsafe step-by-step repair instructions for critical problems.
* Provide browser-based chat functionality.
* Support real-time communication using WebSocket.
* Provide Docker-based deployment support.

---

## ✨ Key Features

### 🔐 Authentication

* User registration
* User login
* JWT-based authentication
* Password hashing
* Protected API endpoints
* User role support
* Current-user authentication endpoint

### 👤 Customer Management

* Create customers
* View customer information
* Manage customer-related data

### 🚗 Vehicle Management

* Add vehicles
* View vehicles
* Associate vehicles with customers
* Store vehicle number, type, and model

### 🔧 Service Management

* Create and manage service records
* Store service type and description
* Track service status
* Maintain vehicle service history

### 📚 Document-Based Knowledge System

The system supports uploading approved knowledge documents such as:

* Vehicle maintenance guides
* Warranty policies
* Service manuals
* Vehicle-related PDF/DOCX documents

Uploaded documents are processed through the RAG pipeline before being used by the AI assistant.

### 🤖 RAG-Based AI Assistant

The AI assistant follows this pipeline:

```text
Document
   ↓
Text Extraction
   ↓
Text Chunking
   ↓
Embeddings
   ↓
Vector Store
   ↓
Similarity Search
   ↓
Relevant Context
   ↓
Groq AI
   ↓
Grounded Answer + Sources
```

This allows the system to provide answers based on the approved knowledge documents.

### 🛡️ Vehicle Safety Guard

The system detects potentially dangerous questions involving:

* Brake problems
* Steering problems
* Tyre problems
* Fuel leaks
* Electrical fires

For critical situations, the system avoids providing dangerous repair instructions and recommends stopping the vehicle and contacting a qualified technician.

### 💬 Browser Chat

A browser-based chat interface is available for interacting with the Vehicle Service AI Assistant.

### 🔌 WebSocket Support

The project includes WebSocket communication for real-time chat functionality.

### 🐳 Docker Support

The application can be built and executed using Docker for a consistent deployment environment.

---

## 🛠️ Technology Stack

| Technology            | Purpose                 |
| --------------------- | ----------------------- |
| Python                | Backend programming     |
| FastAPI               | REST API framework      |
| PostgreSQL            | Database                |
| SQLAlchemy            | ORM                     |
| Alembic               | Database migrations     |
| Pydantic              | Data validation         |
| JWT                   | Authentication          |
| Passlib               | Password hashing        |
| RAG                   | Knowledge-grounded AI   |
| Sentence Transformers | Text embeddings         |
| NumPy                 | Vector processing       |
| Groq AI               | AI response generation  |
| WebSocket             | Real-time communication |
| HTML/CSS/JavaScript   | Browser interface       |
| Pytest                | Testing                 |
| Docker                | Containerization        |
| Git/GitHub            | Version control         |

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │       User          │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │      FastAPI        │
                    │       Backend       │
                    └──────────┬──────────┘
                               │
             ┌─────────────────┼─────────────────┐
             │                 │                 │
             ▼                 ▼                 ▼
      ┌────────────┐    ┌────────────┐    ┌─────────────┐
      │   Auth     │    │ PostgreSQL │    │ AI / RAG    │
      │   JWT      │    │  Database  │    │   Service   │
      └────────────┘    └────────────┘    └──────┬──────┘
                                                  │
                                                  ▼
                                         ┌────────────────┐
                                         │ Vector Search  │
                                         └───────┬────────┘
                                                 │
                                                 ▼
                                         ┌────────────────┐
                                         │   Groq AI      │
                                         └───────┬────────┘
                                                 │
                                                 ▼
                                         ┌────────────────┐
                                         │ Answer +       │
                                         │ Sources        │
                                         └────────────────┘
```

---

## 📁 Project Structure

```text
nipa_vehicle_service_ai/
│
├── app/
│   ├── api/
│   │   ├── auth.py
│   │   ├── deps.py
│   │   └── vehicles.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── crud/
│   │
│   ├── db/
│   │   ├── base.py
│   │   └── models/
│   │       └── user.py
│   │
│   ├── llm/
│   │
│   ├── schemas/
│   │   └── auth.py
│   │
│   ├── services/
│   │   ├── chunking.py
│   │   ├── document_loader.py
│   │   ├── embedding.py
│   │   ├── rag_service.py
│   │   ├── vector_store.py
│   │   └── vehicle_safety_guard.py
│   │
│   ├── websocket/
│   │
│   └── main.py
│
├── data/
│   └── vector_index/
│
├── scripts/
│
├── static/
│   └── chat.html
│
├── tests/
│   ├── test_safety.py
│   ├── integration/
│   └── unit/
│
├── alembic/
├── database.py
├── models.py
├── schemas.py
├── requirements.txt
├── Dockerfile
├── alembic.ini
├── .env.example
├── .gitignore
└── README.md
```

---

## 🗄️ Database

The project uses **PostgreSQL** as its primary database.

The application stores information related to:

* Users
* Customers
* Vehicles
* Service records
* Vehicle service information

Database migrations are managed using **Alembic**.

---

## 🔑 Environment Variables

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/vehicle_service_db

SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model
```

> ⚠️ Never commit the real `.env` file or API keys to GitHub.

Use `.env.example` for sharing environment variable names without exposing secrets.

---

## 🚀 Local Installation

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd nipa_vehicle_service_ai
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure PostgreSQL

Create a PostgreSQL database:

```text
vehicle_service_db
```

Then configure the database URL inside `.env`.

### 6. Run Database Migration

```bash
alembic upgrade head
```

### 7. Start FastAPI

```bash
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://localhost:8000
```

---

## 📖 Swagger API Documentation

FastAPI automatically provides interactive API documentation.

Open:

```text
http://localhost:8000/docs
```

Swagger can be used to test:

* Authentication
* Customers
* Vehicles
* Service records
* AI/RAG endpoints
* Document upload
* Other available API endpoints

---

## 🔐 Authentication Flow

The authentication process is:

```text
Register
   ↓
Login
   ↓
JWT Token
   ↓
Authorize
   ↓
Access Protected APIs
```

After login, the JWT token can be used to access protected endpoints.

---

## 🧠 RAG Pipeline

The project's RAG system processes approved knowledge documents.

### Step 1 — Document Upload

PDF/DOCX documents are uploaded through the API.

### Step 2 — Text Extraction

Text is extracted from the uploaded document.

### Step 3 — Chunking

The extracted text is divided into smaller chunks.

### Step 4 — Embeddings

Sentence Transformer embeddings are generated for each chunk.

### Step 5 — Vector Storage

The embeddings are stored in the project's vector index.

### Step 6 — Similarity Search

When the user asks a question, the system searches for the most relevant document chunks.

### Step 7 — AI Generation

Relevant context is sent to the Groq AI model.

### Step 8 — Grounded Response

The assistant returns an answer together with relevant document sources.

---

## 🤖 Groq AI

The project uses **Groq AI** to generate responses from the retrieved knowledge context.

Example question:

```text
How often should the engine oil be changed?
```

Example response structure:

```text
Engine oil and the oil filter should be replaced according
to the manufacturer's recommended service interval.

Sources:
- vehicle_test.pdf
- sample_maintenance_guide.docx
```

---

## 🛡️ Safety Guard

The Vehicle Safety Guard is designed to handle potentially dangerous vehicle prob
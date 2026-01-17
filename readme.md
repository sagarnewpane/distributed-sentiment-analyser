# News Sentiment Analyser

A distributed asynchronous processing system designed to decouple heavy NLP inference from the standard request-response cycle. This project serves as a technical exploration of handling high-latency computational tasks in modern web architectures.

![Screenshot](screenshot.png)

## Project Intent
The primary objective of this project is to solve the "Blocked API" problem. In a typical synchronous environment, performing AI inference during an HTTP request would lead to timeouts and a degraded user experience. 

This system implements a **Producer-Consumer pattern** to:
* Offload heavy Transformers-based sentiment analysis to dedicated background workers.
* Ensure the FastAPI gateway remains non-blocking and highly available.
* Provide real-time task status tracking via a distributed result backend.

## Technical Architecture

The application is composed of four decoupled layers:

1.  **API Gateway (FastAPI):** A high-performance interface that receives URLs, generates unique Task IDs, and manages the hand-off to the message broker.
2.  **Message Broker (Redis):** Acts as the transport layer, holding tasks in memory until a worker becomes available.
3.  **Task Workers (Celery + PyTorch):** The "Heavy Lifters." These workers perform the multi-stage pipeline:
    * **Extraction:** Fetching and cleaning HTML using `trafilatura`.
    * **Inference:** Processing text through the `distilbert-base-uncased-finetuned-sst-2-english` model pipeline.
    * **Persistence:** Committing the final payload to a permanent store.
4.  **Audit Store (MongoDB):** A document-based database used for persistent logging and historical trend analysis.



## Stack & Dependency Rationale

* **Language:** Python 3.14
* **NLP Model:** `distilbert-base-uncased-finetuned-sst-2-english` (HuggingFace)
* **Concurrency:** Celery (Task Queue)
* **State Management:** Redis (Broker/Result Backend)
* **Persistence:** MongoDB (Audit Trail)
* **Interface:** Streamlit (Analytical Dashboard)

## Engineering Challenges Addressed

### Distributed Load Management
By using Celery, we effectively isolate the CPU-intensive AI inference from the I/O-intensive web server. This allows us to scale the number of workers independently of the API gateway based on the volume of incoming data.

### MacOS ARM Architecture Stability
To resolve memory segmentation faults (`SIGSEGV`) common when forking processes that load heavy C-extensions (like PyTorch) on Apple Silicon, this project utilizes the **Solo Pool** and **Spawn** start methods to ensure process isolation.

### Robust Content Extraction
News organizations often employ sophisticated bot-detection. This system uses `httpx` with randomized header rotation to simulate authentic browser signatures, ensuring high success rates for the extraction pipeline.

## Installation & Setup

### 1. Infrastructure
Spin up the required services using Docker:
```bash
docker-compose up -d
```
### 2. Environment Setup

```bash
python -m venv env
source env/bin/activate
pip install -r requirements.txt
```
### 3. Execution

Launch the components in the following order:

- Backend: uvicorn app.main:app

- Workers: celery -A worker.celery_app worker --loglevel=info -P solo

- UI: streamlit run app/frontend.py

## Evaluation
The "Audit Trail" within the dashboard provides a quantitative look at sentiment trends, allowing for a high-level overview of how different news sources are positioning global events.

Note: This project was developed as an exercise in building distributed Python applications.
# AI Reel Factory: Final System Architecture

This document outlines the definitive architecture for the AI Reel Factory. This design is the synthesis of all previous analysis (`machine_report.md`, `recommended_stack.md`, etc.) and represents the optimal path to creating a performant, scalable, and intelligent content generation engine on the specified host machine.

## 1. System Architecture: The AI Creative Director

The system is architected as a **Hybrid Local-Cloud Orchestrator**, which functions as an "AI Creative Director." The core application runs locally on the host machine, managing the end-to-end creative workflow. It leverages the local machine's strengths for orchestration and lightweight tasks while strategically delegating all computationally intensive AI and video processing tasks to specialized cloud services.

This design moves beyond a simple assembly line to an intelligent system that makes creative decisions about video sourcing and editing.

**Why this is superior:**
*   **Feasibility:** It is the *only* architecture that can achieve the desired performance goals on the constrained host hardware. A purely local system would fail.
*   **Quality:** It unlocks access to state-of-the-art AI models for video analysis, transcription, and voice generation, ensuring a premium final product.
*   **Scalability:** The model is inherently scalable. The local orchestrator can manage a high volume of jobs, with the actual workload being handled by elastic cloud services. This provides a clear path to 100+ reels/day and future SaaS deployment.

## 2. Component Diagram

The following diagram illustrates the complete workflow, including the intelligent video sourcing loop.

```mermaid
graph TD
    subgraph "Local Machine (Orchestrator)"
        A[User/Input Script] --> B{1. Analyze Script (LLM)};
        B --> C{2. Search Video Library};
        C --> D{3. Download Video};
        D --> E{4. Trigger Cloud AI Analysis};
        
        B --> F{5. Generate Voiceover (TTS)};
        
        G{6. Receive AI Analysis Data};
        F -- Audio Data --> H;
        G -- Video Metadata --> H{7. Make Editing Decisions};
        
        H --> I{8. Assemble Reel (FFmpeg)};
        I --> J[9. Final .mp4 Reel];

        K[SQLite DB / Job Queue]
        B <--> K;
        H <--> K;
    end

    subgraph "Cloud Services (APIs)"
        B -- API Call --> LLM[LLM Provider];
        C -- API Call --> Pexels[Pexels API];
        E -- API Call --> VideoAI[Video Intelligence AI];
        VideoAI -- Returns Metadata --> G;
        F -- API Call --> TTS[TTS Provider (Cloud or Edge)];
    end

    style "Local Machine (Orchestrator)" fill:#dae8fc,stroke:#333,stroke-width:2px
    style "Cloud Services (APIs)" fill:#d5e8d4,stroke:#333,stroke-width:2px
```

## 3. Folder Structure

This structure is designed for clarity, separation of concerns, and future scalability.

```
/home/nilesh/Desktop/reel_project/
|
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── architecture.md         # This file
|
├── config/
│   ├── settings.py         # Application settings, feature flags
│   └── api_keys.py         # (.gitignore) For storing API keys
|
├── orchestrator/
│   ├── __init__.py
│   ├── job_manager.py      # Logic for SQLite job queue
│   ├── workflow_steps.py   # Defines each stage of the reel creation
│   └── editor.py           # The "AI Editor" logic for scene selection & cuts
|
├── providers/
│   ├── __init__.py
│   ├── base_provider.py         # Abstract base classes
│   ├── llm_provider.py          # Interface for OpenAI, Gemini, etc.
│   ├── tts_provider.py          # Manages both Cloud and Edge TTS
│   ├── caption_provider.py      # Interface for Whisper API
│   ├── video_sourcing_provider.py # Interface for Pexels API
│   └── video_analysis_provider.py # Interface for Google Video AI, etc.
|
├── storage/
│   ├── hot/                  # Mounted SSD for active projects
│   └── cold/                 # HDD for archives
|
├── templates/                # For Jinja2 HTML dashboard
│   └── index.html
|
└── logs/
    └── app.log               # Structured application logs
```

## 4. Deployment Strategy

*   **Local Deployment:** The application will run directly on the host machine as a **FastAPI** application, launched via a simple `uvicorn` command. A `systemd` service can be created for background operation. This approach maximizes performance by avoiding the overhead of virtualization (like Docker) on the resource-constrained machine.
*   **Future SaaS Deployment:** The architecture is cloud-ready. The FastAPI application can be containerized, the SQLite database can be swapped for a managed service like AWS RDS, and the queue can be replaced by SQS or Pub/Sub. The provider-based design means each component can be scaled or replaced independently.

## 5. Storage Strategy

*   **Hot Storage (SSD):** The unused SSD (`/dev/sda`) **must** be formatted and mounted at `storage/hot/`. All I/O-intensive operations—video downloads, temporary files, and final renders—will occur here to mitigate the HDD bottleneck.
*   **Cold Storage (HDD):** The main HDD (`/dev/sdb`) will be used for long-term archival of completed reels and source assets.
*   **Cloud Backup:** Final reels will be automatically backed up to a durable cloud storage service for data integrity.

## 6. Queue Strategy

*   **Technology:** A highly-efficient, custom job queue will be built using a **SQLite** database. A `jobs` table will track the state of each reel (`pending`, `processing`, `complete`, `failed`, `current_step`).
*   **Process:** The orchestrator will poll this database for new jobs, ensuring transactional integrity and state persistence. If the application restarts, it can resume work from where it left off.
*   **Why this is superior:** This method introduces **zero** resource overhead. It avoids running a separate broker service like Redis or RabbitMQ, which is not feasible on the host machine, while still providing the necessary durability and state management.

## 7. Monitoring Strategy

*   **Technology:** Structured logging to a local file (`logs/app.log`) and a simple, real-time dashboard served directly by FastAPI using **Jinja2 templates**.
*   **Dashboard Features:** The dashboard will provide an at-a-glance view of the job queue, system status, and an easy way to view the latest logs.
*   **Why this is superior:** It provides essential visibility with minimal resource consumption, perfectly aligning with the "local first" constraint. It avoids the heavy footprint of a full monitoring stack like Prometheus/Grafana.

## 8. Failure Recovery Strategy

*   **Stateful, Idempotent Jobs:** The state of every job is tracked in the SQLite database. Workflow steps are designed to be idempotent where possible (e.g., re-running a "download" step will see the file exists and skip).
*   **Automatic Retries:** All API calls made through the provider modules will have built-in retry logic with exponential backoff to handle transient network errors.
*   **Manual Intervention:** The dashboard will allow a user to manually re-queue a failed job after addressing the root cause (e.g., an invalid API key or a problematic script).

**Why this is superior:** This strategy is pragmatic and robust for the current scale. It provides resilience against the most common failure modes without the complexity of a fully automated, self-healing system, which would be an unnecessary burden on the host machine.

## 2. Component Diagram

The following diagram illustrates the workflow and interaction between components.

```mermaid
graph TD
    subgraph Local Machine
        A[User/Input] --> B{Reel Orchestrator};
        B --> C[SQLite Queue & Job DB];
        B --> D[File System];
        D -- Hot Storage --> E[SSD Drive];
        D -- Cold Storage --> F[HDD Drive];
        C --> G[Local FFmpeg];
    end

    subgraph Cloud Services
        B -- API Calls --> H{AI Services};
        H --> H1[Speech-to-Text (Whisper API)];
        H --> H2[Text-to-Speech (ElevenLabs, OpenAI TTS)];
        H --> H3[LLM (OpenAI, Groq, etc.)];
        
        G -- Video Operations --> D;
        B -- Offload (Future) --> I[Cloud Rendering/Storage];
        I --> I1[Cloud Storage (S3, GCS)];
        I --> I2[Cloud Render Farm];
    end

    style Local Machine fill:#dae8fc,stroke:#333,stroke-width:2px
    style Cloud Services fill:#d5e8d4,stroke:#333,stroke-width:2px
```

## 3. Folder Structure

This structure organizes the application logic, assets, and temporary files efficiently.

```
/home/nilesh/Desktop/reel_project/
|
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── architecture.md         # This file
├── machine_report.md
├── recommendations.md
|
├── config/
│   ├── settings.py         # Application settings
│   └── api_keys.py         # For storing external API keys (add to .gitignore)
|
├── orchestrator/
│   ├── __init__.py
│   ├── queue_manager.py    # Logic for SQLite job queue
│   ├── workflow_manager.py # Defines the steps of reel creation
│   └── task_runner.py      # Executes individual tasks (e.g., API calls)
|
├── providers/
│   ├── __init__.py
│   ├── base_provider.py    # Abstract base class for AI providers
│   ├── whisper_provider.py # Interface for Whisper API
│   ├── tts_provider.py     # Interface for TTS APIs
│   └── llm_provider.py     # Interface for LLM APIs
|
├── storage/                # Mount point for SSD and storage management
│   ├── hot_storage/        # Mounted SSD for active projects
│   └── cold_storage/       # HDD for archives
|
└── logs/
    └── app.log             # Application logs
```

## 4. Deployment Strategy

*   **Local Deployment:** The application will run directly on the host machine as a Python process. A simple `systemd` service can be created to ensure it runs continuously in the background. It is critical to **install `ffmpeg`**, as it will be used for lightweight video/audio assembly that doesn't require a GPU.
*   **Future SaaS Deployment:** This architecture is primed for the cloud. The Orchestrator can be containerized with Docker and deployed on a cloud VM or a container service (like AWS ECS or Google Cloud Run). The SQLite database would be replaced with a managed database (like RDS or Firestore), and the queue with a managed service (like SQS or Pub/Sub).

**Why this is superior:**
*   It avoids the overhead of Docker on a resource-constrained machine for the initial setup. Running a Python process directly is the most efficient use of available resources.
*   The clear separation of concerns in the code (`orchestrator`, `providers`) makes migrating each piece to a cloud-native service straightforward.

## 5. Storage Strategy

*   **Hot Storage (Active Projects):** The unused SSD (`/dev/sda`) **must** be formatted and mounted (e.g., at `storage/hot_storage/`). All active video files, temporary renders, and assets for reels currently in production should reside here.
*   **Cold Storage (Archives):** The larger HDD (`/dev/sdb`) should be used for long-term storage of completed reels and raw assets.
*   **Cloud Backup:** For durability, final reel versions should be automatically backed up to a free-tier cloud storage provider like Google Drive, Dropbox, or AWS S3.

**Why this is superior:**
*   This strategy directly mitigates the primary hardware bottleneck—the slow HDD. By using the SSD for I/O-intensive work, the application's performance will be orders of magnitude better than if it were using the OS drive.

## 6. Queue Strategy

*   **Technology:** A simple, transactional job queue will be implemented using a local **SQLite** database. A table will store jobs with statuses (e.g., `pending`, `in_progress`, `completed`, `failed`). The Orchestrator will poll this table for new jobs.
*   **Process:** New reel requests are inserted as rows into the database. A worker process in the Orchestrator fetches and locks a pending job, executes the required steps, and updates the job's status upon completion or failure.

**Why this is superior:**
*   **Zero Overhead:** SQLite is a file-based database that requires no separate server process, consuming minimal RAM and CPU. On this machine, installing and running a dedicated queue server like RabbitMQ or Redis is not viable.
*   **Durability:** Unlike an in-memory queue, SQLite is persistent. If the application crashes, the queue state is preserved, and work can be resumed.

## 7. Monitoring Strategy

*   **Technology:** Structured logging to a local file (`logs/app.log`). The application will log key events: job creation, task status, API calls, errors, and performance metrics (e.g., time taken for each step).
*   **Dashboard:** A simple web-based dashboard (using Flask or FastAPI, served by the Orchestrator) can be built to display the current queue status, show the last N lines of the log file, and provide statistics on completed jobs.

**Why this is superior:**
*   **Lightweight:** It provides essential visibility without the resource drain of a full-fledged monitoring stack (like Prometheus/Grafana), which would overwhelm the machine. It is simple to implement and provides exactly the information needed for this scale.

## 8. Failure Recovery Strategy

*   **Stateful Jobs:** The SQLite database is the source of truth. Every step of the workflow updates the job's state. If the application or a job fails, the state is preserved.
*   **Retries with Exponential Backoff:** For transient network errors when calling cloud APIs, the provider clients will implement an automatic retry mechanism.
*   **Manual Intervention:** The monitoring dashboard will feature a "Retry" button for failed jobs, allowing the user to re-queue a job after addressing the root cause (e.g., a missing asset or incorrect API key).
*   **Idempotency:** Workflows will be designed to be idempotent where possible. For example, if a "transcription" step is re-run, it should detect that the output file already exists and skip the API call.

**Why this is superior:**
*   This is a pragmatic and robust strategy for the current scale. It provides resilience against common failures without the complexity of a fully automated, self-healing system, which is unnecessary and would be too resource-intensive for the host machine.

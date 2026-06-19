# AI Reel Factory - Migration & Refactoring Plan

**Document Date:** 2026-06-19
**Author:** Principal Software Architect

## 1. Introduction

This document outlines the strategic plan to evolve the AI Reel Factory from its current state into a robust, scalable, and resilient production-ready application. The recommendations are based on the findings of the `audit_report.md` and are prioritized to address the most critical issues first.

The migration is divided into three phases:
1.  **Phase 1: Foundational Stability & Correctness**
2.  **Phase 2: Architectural Robustness**
3.  **Phase 3: Enhanced User Experience & Observability**

---

## 2. Phase 1: Foundational Stability & Correctness

**Goal:** Ensure the application can run end-to-end without failing due to environmental issues or incomplete code.

### **Task 1.1: Resolve System-Level Dependencies (Highest Priority)**
- **Problem:** The application is missing `ffmpeg`, a critical dependency for its core functionality.
- **Recommendation:**
    - **Action:** Install `ffmpeg` on the host machine using the system's package manager.
    - **Command:** `sudo apt-get update && sudo apt-get install -y ffmpeg`
    - **Verification:** Run `ffmpeg -version` in the terminal to confirm the installation.

### **Task 1.2: Implement API Call Resiliency**
- **Problem:** API calls to external providers lack retry logic and are brittle.
- **Recommendation:**
    - **Files to Modify:**
        - `providers/llm_provider.py`
        - `providers/video_sourcing_provider.py`
    - **Action:** Apply the `@retry` decorator from the `tenacity` library to all methods that make external API calls (e.g., `generate_script_and_keywords`, `download_clips_for_keywords`).
    - **Configuration:** Use `wait=wait_exponential(multiplier=1, min=4, max=10)` and `stop=stop_after_attempt(3)` as a sensible default for retries.

### **Task 1.3: Code Pruning and Cleanup**
- **Problem:** The repository contains dead code from a previous design.
- **Recommendation:**
    - **Files to Delete:**
        - `orchestrator/editor.py`
        - `orchestrator/job_manager.py`
        - `orchestrator/workflow_steps.py`
    - **Action:** Safely delete these unused files to simplify the codebase and reduce cognitive overhead for future development.

---

## 3. Phase 2: Architectural Robustness

**Goal:** Address the critical architectural gap of missing persistence and improve scalability.

### **Task 2.1: Implement a Durable SQLite Job Queue (CRITICAL)**
- **Problem:** The current use of `BackgroundTasks` is not resilient to application restarts, leading to data loss.
- **Recommendation:**
    1.  **Create a Job Store Abstraction:**
        - **File to Create:** `orchestrator/job_store.py`
        - **Action:** Define an abstract `BaseJobStore` class. Create a concrete `SQLiteJobStore` class that uses `sqlalchemy` and `pydantic` models to manage a `jobs` table in a local `jobs.db` file. The table should track `job_id`, `status` (`pending`, `processing`, `completed`, `failed`), `topic`, `error_message`, and `output_path`.
    2.  **Create a Worker Process:**
        - **File to Create:** `worker.py` (in the root directory).
        - **Action:** Create a standalone Python script that runs an infinite loop. In each loop, it should query the `SQLiteJobStore` for a `pending` job, update its status to `processing`, and then execute the `ReelPipeline.create_reel` method with the job's parameters. It should update the job status to `completed` or `failed` upon completion.
    3.  **Refactor the API Endpoint:**
        - **File to Modify:** `main.py`
        - **Action:** Change the `/create_reel/` endpoint. Instead of using `BackgroundTasks`, it should now simply insert a new job with a `pending` status into the `SQLiteJobStore`.
    4.  **Update the DI Container:**
        - **File to Modify:** `orchestrator/container.py`
        - **Action:** Add a singleton provider for the `SQLiteJobStore`.

### **Task 2.2: Abstract Asset Management Logic**
- **Problem:** The `ReelPipeline` contains hardcoded logic for path and file name management.
- **Recommendation:**
    1.  **Create an Asset Manager:**
        - **File to Create:** `orchestrator/asset_manager.py`
        - **Action:** Create an `AssetManager` class that takes the `storage_path` as a dependency. It should have methods like `create_reel_directory(topic)` and `get_path_for(reel_id, asset_name)`.
    2.  **Refactor the Pipeline:**
        - **File to Modify:** `orchestrator/pipeline.py`
        - **Action:** Inject the `AssetManager` into the `ReelPipeline`. Replace all manual path manipulation (`Path / "voiceover.mp3"`) with calls to the `AssetManager`. This decouples the orchestration logic from the physical storage layout.

---

## 4. Phase 3: Enhanced User Experience & Observability

**Goal:** Improve the UI's feedback loop and add better monitoring capabilities.

### **Task 3.1: Enhance UI with Real-time Job Status**
- **Problem:** The UI provides no feedback on the status of ongoing or failed jobs.
- **Recommendation:**
    1.  **Create a Status API Endpoint:**
        - **File to Modify:** `main.py`
        - **Action:** Create a new `GET /jobs/` endpoint that queries the `SQLiteJobStore` and returns a list of all recent jobs and their statuses.
    2.  **Update the UI:**
        - **File to Modify:** `ui/app.py`
        - **Action:** Modify the `update_gallery` timer to also call the `/jobs/` endpoint. Instead of just displaying videos, render a list or table of all jobs (pending, processing, failed, complete). This provides users with full visibility into the system's state. Display error messages for failed jobs.

### **Task 3.2: Implement Structured Logging**
- **Problem:** Logs are not tied to specific requests, making debugging difficult.
- **Recommendation:**
    - **Action:** Integrate a library like `loguru` or use a custom middleware to inject a unique `request_id` or `job_id` into all log messages generated during the processing of a single reel. This allows for easy filtering and tracing of a job's entire lifecycle through the logs.

### **Task 3.3: System-Level Performance Optimization**
- **Problem:** The application is running on a slow HDD, which is a major performance bottleneck.
- **Recommendation:**
    - **Action:** This is a system administration task, not a code change. Provide the user with clear, step-by-step instructions on how to format the unused SSD (`/dev/sda`) and mount it to the `storage/hot` directory defined in `config/settings.py`. This is critical for achieving acceptable performance.

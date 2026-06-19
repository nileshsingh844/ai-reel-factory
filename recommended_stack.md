# Recommended Technology Stack for AI Reel Factory

This document provides the recommended technology stack for the project, based on the architectural goals and hardware realities outlined in `architecture.md` and `machine_report.md`. Each choice is evaluated against alternatives and given scores for key metrics relevant to this project.

**Scoring Legend (out of 10):**
*   **Performance:** Efficiency and speed on the target low-spec hardware.
*   **Complexity:** Ease of setup, learning, and maintenance. (Higher score = less complex).
*   **Cost:** Financial cost to use. (Higher score = cheaper/free).
*   **Scalability:** Ease of migrating to a larger, cloud-based infrastructure.

---

## 1. Backend

| Technology | Comparison                                                                                                                                                                                                                                                              |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **FastAPI**| **(Recommended)** Modern, high-performance, asynchronous framework. Perfect for an API-driven orchestrator. Built-in data validation with Pydantic simplifies development. Its performance is ideal for a resource-constrained environment.                           |
| Flask      | A solid, lightweight micro-framework. It's a viable alternative, but it lacks the built-in async support and data validation that FastAPI provides out-of-the-box, which are highly beneficial for this I/O-bound (API calls) application.                           |
| Django     | A powerful, "batteries-included" framework. It is complete overkill for this project. Its resource consumption (RAM/CPU) is too high for the host machine, and its complexity is unnecessary for a simple orchestrator and dashboard. |

#### Recommended Choice: **FastAPI**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|      9      |      8     |  10  |     10      |

---

## 2. Frontend (Dashboard)

| Technology | Comparison                                                                                                                                                                                                                                                        |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Jinja2 (via FastAPI)**| **(Recommended for "Local First")** Server-side rendered HTML. This is the most lightweight option, consuming near-zero additional resources. Perfect for a simple, functional dashboard to monitor the queue and logs without the overhead of a JavaScript framework. |
| Vue        | **(Recommended for "Scalable Later")** A progressive and approachable JavaScript framework. If a more interactive, Single-Page Application (SPA) dashboard is desired in the future, Vue offers a great balance of performance and developer-friendliness.         |
| React / Next.js | Powerful but more complex. The learning curve and setup overhead are higher than necessary for the simple dashboard required by this project.                                                                                                            |

#### Recommended Choice: **Jinja2 via FastAPI**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|     10      |      9     |  10  |      7      |

---

## 3. Database

| Technology | Comparison                                                                                                                                                                                                                                                              |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **SQLite** | **(Recommended)** As detailed in `architecture.md`, this is the only logical choice. It is a serverless, file-based database that requires zero setup and consumes no background resources. It is perfect for managing the job queue and application state locally. |
| PostgreSQL | A powerful, production-grade, client-server database. It is entirely inappropriate for the "local first" stage on this machine. It would consume a significant portion of the available RAM and add unnecessary operational complexity.                                |

#### Recommended Choice: **SQLite**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|      9      |     10     |  10  |      8      |
*Note: Scalability score reflects ease of migrating *from* SQLite to PostgreSQL, which is a standard process.*

---

## 4. Queue

| Technology | Comparison                                                                                                                                                                                                                                                        |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **SQLite-based Queue** | **(Recommended)** A custom queue implemented by polling a `jobs` table in the SQLite database. This approach has zero external dependencies, uses no extra resources, and is perfectly integrated with the chosen database. It is simple, robust, and ideal for this use case. |
| Redis Queue / Celery | These are powerful, dedicated queuing systems. However, they require a separate message broker (like Redis or RabbitMQ) to be running as a background service. This is not feasible on the resource-constrained host machine.                                       |
| Dramatiq   | A simpler alternative to Celery, but it still requires a broker. The fundamental problem of running a separate background service remains.                                                                                                                            |

#### Recommended Choice: **SQLite-based Custom Queue**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|      8      |      9     |  10  |      9      |

---

## 5. Video Processing

| Technology | Comparison                                                                                                                                                                                                                                                          |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **FFmpeg (CLI)** | **(Recommended)** The industry-standard, swiss-army knife for video and audio manipulation. Calling it directly from Python (`subprocess`) provides maximum performance and control without any abstraction layers. It's the most resource-efficient choice. |
| MoviePy    | A helpful Python library that provides a high-level API over FFmpeg. While it simplifies simple editing tasks, this abstraction adds overhead, which can impact performance. For a system where performance is critical, using FFmpeg directly is superior.      |

#### Recommended Choice: **FFmpeg**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|     10      |      7     |  10  |     10      |

---

## 6. Captions (Speech-to-Text)

| Technology | Comparison                                                                                                                                                                                                                                                             |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Cloud APIs (Whisper)** | **(Recommended)** Using an API for transcription offloads the most intensive AI task from the local machine. This is the core principle of the hybrid architecture. It guarantees the highest quality and reliability without consuming local resources. |
| Faster-Whisper | **(For local experiments only)** A highly optimized implementation of Whisper designed for CPU. If local transcription is ever attempted, this is the best tool for the job. However, it will still be slow and resource-intensive on the host machine.     |

#### Recommended Choice: **Cloud APIs**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|     10      |      9     |  7   |     10      |

---

## 7. Text-to-Speech (TTS)

| Technology | Comparison                                                                                                                                                                                                                                                                                                                      |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Piper**  | **(Recommended for Edge)** The best choice for local TTS. It is extremely lightweight, fast, and produces high-quality voices. It perfectly fits the "free first, local first" principle.                                                                                                                                          |
| Coqui TTS  | A more powerful and feature-rich framework, but it is too resource-intensive for the host machine. It would likely lead to system instability due to high RAM usage.                                                                                                                                                                |
| **Cloud APIs** | **(Recommended for Quality)** Services like ElevenLabs or OpenAI provide state-of-the-art voice quality and advanced features like voice cloning. This is the recommended path for producing the most premium-sounding reels. The architecture should support both Piper and Cloud APIs. |

#### Recommended Choice: **Hybrid (Piper for Local, Cloud API for Premium)**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|      9      |      7     |  9   |     10      |
*Scores reflect the hybrid approach.*

---

## 8. AI / Language Models (LLM)

| Technology | Comparison                                                                                                                                                                                                                                                              |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **OpenAI** | **(Recommended)** The most mature and well-documented platform with a powerful and reliable API. It's the industry standard and a safe, high-quality choice to build the initial system upon.                                                                         |
| Gemini     | Google's powerful alternative. A very strong contender, and the system's provider-agnostic design should make it easy to switch to or A/B test against OpenAI.                                                                                                           |
| DeepSeek   | An excellent open-source model. However, running this locally is not feasible on the host machine. It would require a powerful, dedicated GPU and significant RAM, making it a cloud-only option for self-hosting in the future.                                          |

#### Recommended Choice: **OpenAI (with a Provider-Agnostic Design)**

| Performance | Complexity | Cost | Scalability |
| :---------: | :--------: | :--: | :---------: |
|     10      |      9     |  6   |     10      |
*Performance score reflects API speed and reliability, not local execution.*

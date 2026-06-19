# Intelligent Video Sourcing & Editing

This document outlines the architecture and workflow for automatically sourcing, analyzing, and editing background videos to create premium, context-aware reels. This transforms the system from a simple content assembler into a sophisticated AI video editor.

## 1. Updated System Workflow

The core change is the addition of a "Video Intelligence" loop that occurs after the script is finalized and before the final video is rendered.

```mermaid
graph TD
    A[Start: Input Script] --> B{1. Analyze Script for Keywords};
    B --> C{2. Search Pexels API};
    C --> D{3. Download Video Candidates};
    D --> E{4. Analyze Video with Cloud AI};
    subgraph "Cloud AI Video Analysis"
        E -- "API Call" --> F[Scene Detection];
        E -- "API Call" --> G[Object Recognition];
    end
    
    subgraph "Local Orchestrator"
      H[5. Generate Voiceover];
      I[6. Make Editing Decisions];
      J[7. Assemble Final Reel with FFmpeg];
    end
    
    F --> I;
    G --> I;
    A --> H;
    H --> I;

    K[End: Final .mp4 Reel]
    J --> K
```

## 2. Architectural Changes & New Components

To support this, we will extend the `providers` module as follows:

```
├── providers/
│   ├── __init__.py
│   ├── base_provider.py
│   ├── llm_provider.py         # Handles script analysis
│   ├── tts_provider.py
│   ├── whisper_provider.py
│   ├── video_sourcing_provider.py # << NEW: For Pexels API
│   └── video_analysis_provider.py # << NEW: For Cloud Video AI
```

### New Provider: `video_sourcing_provider.py`

*   **Technology:** Python client for the **Pexels API**.
*   **Function:** This module will be responsible for taking keywords from the LLM, querying the Pexels API for relevant videos, filtering by criteria (e.g., vertical orientation, high resolution), and downloading the best candidates to the local `hot_storage` (the SSD).
*   **Why this is superior:** Using an API is lightweight and fits our hybrid model perfectly. Pexels offers a high-quality, free-to-use library, aligning with our "open source first, free first" principles.

### New Provider: `video_analysis_provider.py`

*   **Technology:** API client for a cloud-based Video AI service.
*   **Recommended Options:**
    *   **Google Cloud Video Intelligence AI:** A very powerful and mature service that provides shot detection, object tracking, and content moderation.
    *   **Amazon Rekognition Video:** AWS's equivalent, offering similar high-level analysis capabilities.
*   **Function:** This module will upload the downloaded video file to the cloud service and receive structured data (JSON) in return, detailing the contents and structure of the video (e.g., `{ "scene_01": { "start": 0.0, "end": 4.5, "objects": ["keyboard", "desk"] } }`).
*   **Why this is superior:** This task is **impossible** to run locally on the host machine. Offloading it to a specialized cloud provider is the only feasible solution. It turns a computationally impossible problem into a simple API call.

## 3. The "AI Editor": The Orchestrator's New Role

The `orchestrator/workflow_manager.py` will be upgraded to perform the role of an AI editor. After receiving the voiceover file (with its duration) and the video analysis data, it will execute a new set of logic:

1.  **Match Speech to Scenes:** It will align the script's narration with the scenes identified in the video. For example, if the voiceover says "we need to work faster," it will prioritize the shot of the "keyboard."
2.  **Pacing and Cuts:** It will calculate the optimal moments to cut from one scene to another, ensuring the visual pacing matches the audio's tempo.
3.  **Generate FFmpeg Commands:** Based on these decisions, it will generate a complex sequence of `ffmpeg` commands to clip the scenes, concatenate them in the correct order, overlay the audio, and burn in the captions.

## 4. Trade-offs & Considerations

This advanced functionality introduces new complexities and costs that must be acknowledged.

| Aspect                | Impact                                                                                                                                                                                            |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Cost**              | **Medium.** While Pexels is free, Video AI APIs are not. They are typically billed per minute of video analyzed. This will be the most significant new operational cost.                            |
| **Complexity**        | **High.** The orchestrator's logic becomes much more sophisticated. It's no longer a simple assembly line; it's a decision-making engine.                                                          |
| **Performance/Speed** | **Slower.** The overall time to generate a reel will increase due to the added steps of video search, download, upload, and analysis.                                                              |
| **Output Quality**    | **Dramatically Higher.** This is the payoff. The final reels will be more dynamic, contextually relevant, and visually engaging, leading to a much more "premium" final product. |

## 5. Final Recommendation

**This is the right strategic direction.**

While it adds complexity and cost, this approach directly addresses your goal of creating **premium** reels. The proposed architecture is perfectly suited to handle these new requirements.

**Recommended Implementation Plan:**
1.  **Phase 1 (MVP):** Build the core factory as originally planned, using a single, manually-placed background video. This ensures a functional baseline.
2.  **Phase 2 (Enhancement):** Implement the `video_sourcing_provider` to automatically download a video from Pexels based on a simple keyword.
3.  **Phase 3 (Intelligence):** Integrate the `video_analysis_provider` and build out the "AI Editor" logic in the orchestrator to achieve the full vision.

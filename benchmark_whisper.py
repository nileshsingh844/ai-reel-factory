import time
import logging
import os
import httpx
from tqdm import tqdm

# Configure logging for the benchmark
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def download_sample_audio(url: str, dest_path: str):
    """Downloads a sample audio file if it doesn't exist."""
    if os.path.exists(dest_path):
        logging.info(f"Sample audio file found at {dest_path}.")
        return
    logging.info(f"Downloading sample audio from {url}...")
    try:
        with httpx.stream("GET", url, follow_redirects=True, timeout=30) as response:
            response.raise_for_status()
            total_size = int(response.headers.get("content-length", 0))
            with open(dest_path, "wb") as f, tqdm(
                total=total_size, unit='iB', unit_scale=True, desc="Downloading sample"
            ) as bar:
                for chunk in response.iter_bytes():
                    f.write(chunk)
                    bar.update(len(chunk))
        logging.info("Download complete.")
    except httpx.RequestError as e:
        logging.error(f"Failed to download sample audio: {e}")
        raise

def run_benchmark():
    """
    Runs a benchmark on the FasterWhisperProvider to test performance
    on the current hardware.
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        logging.error("Please install faster-whisper first: poetry install")
        return

    logging.info("Starting Faster Whisper Benchmark...")

    # --- Configuration ---
    SAMPLE_URL = "https://github.com/nileshsingh844/sample_data/raw/main/audio.mp3"
    AUDIO_FILE = "benchmark_audio.mp3"
    
    MODELS_TO_TEST = ["tiny", "base", "small"]
    COMPUTE_TYPES = ["int8", "float32"]
    
    # --- Download Sample ---
    try:
        download_sample_audio(SAMPLE_URL, AUDIO_FILE)
    except Exception:
        return

    # --- Run Benchmarks ---
    results = []
    for model_size in MODELS_TO_TEST:
        for compute_type in COMPUTE_TYPES:
            try:
                logging.info(f"--- Testing Model: {model_size} | Compute: {compute_type} ---")
                
                # 1. Model loading time
                start_load = time.perf_counter()
                model = WhisperModel(model_size, device="cpu", compute_type=compute_type)
                end_load = time.perf_counter()
                load_time = end_load - start_load
                logging.info(f"Model loaded in {load_time:.2f} seconds.")

                # 2. Transcription time
                start_transcribe = time.perf_counter()
                segments, info = model.transcribe(AUDIO_FILE, beam_size=5)
                # We must consume the generator to get the full transcription time
                for _ in segments:
                    pass
                end_transcribe = time.perf_counter()
                transcribe_time = end_transcribe - start_transcribe
                logging.info(f"Transcription finished in {transcribe_time:.2f} seconds.")
                
                results.append({
                    "model": model_size,
                    "compute": compute_type,
                    "load_time": load_time,
                    "transcribe_time": transcribe_time,
                    "language": info.language,
                    "duration": info.duration
                })
                del model # Free up memory
            except Exception as e:
                logging.error(f"Failed to test {model_size} with {compute_type}: {e}")

    # --- Print Results ---
    if not results:
        logging.warning("No benchmarks were successfully completed.")
        return
        
    print("\n--- Benchmark Results ---")
    print(f"{'Model':<10} | {'Compute':<10} | {'Load Time (s)':<15} | {'Transcribe Time (s)':<20} | {'Speed Ratio':<15}")
    print("-" * 80)
    base_time = next((r['transcribe_time'] for r in results if r['transcribe_time'] > 0), 1)
    
    for res in results:
        speed_ratio = res['duration'] / res['transcribe_time'] if res['transcribe_time'] > 0 else float('inf')
        print(f"{res['model']:<10} | {res['compute']:<10} | {res['load_time']:<15.2f} | {res['transcribe_time']:<20.2f} | {speed_ratio:<15.2f}x Realtime")
    
    print("\n--- Conclusion ---")
    print("Lower is better for time metrics. Higher is better for Speed Ratio.")
    print("'int8' should be significantly faster on CPU with minimal accuracy loss.")
    print("Choose the largest model that meets your performance needs.")

if __name__ == "__main__":
    run_benchmark()

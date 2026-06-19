# Open Source LLM Setup Guide

This guide covers setting up Groq and Ollama for script generation in AI Reel Factory.

## Option 1: Groq (Cloud-based, Free Tier Available)

### Benefits
- **Fast inference** - Groq is optimized for speed
- **Free tier** - Generous free tier limits
- **Cloud-based** - No local setup required
- **Multiple models** - Access to Mixtral, Llama 2, Gemma, and more

### Setup Steps

1. **Get API Key**
   - Visit https://console.groq.com
   - Sign up for free account
   - Navigate to API Keys section
   - Copy your API key

2. **Configure Environment**
   ```bash
   export API_GROQ_API_KEY="your_api_key_here"
   export APP_LLM_PROVIDER="groq"
   ```

3. **Available Models**
   - `mixtral-8x7b-32768` (Recommended - fast and capable)
   - `llama2-70b-4096` (Larger model, more powerful)
   - `gemma-7b-it` (Compact, instruction-tuned)

4. **Usage**
   - Select "groq" as provider in UI
   - Choose desired model
   - Generate scripts

### Pricing
- **Free tier**: 30 requests per minute, 14,400 per day
- **Paid**: As-you-go pricing starting at $0.15 per 1M tokens

---

## Option 2: Ollama (Local, Open Source)

### Benefits
- **Private** - All data stays local
- **Free** - No API costs
- **Offline** - Works without internet
- **Flexible** - Any open-source model
- **No rate limits** - Generate unlimited scripts

### Setup Steps

1. **Install Ollama**
   - Visit https://ollama.ai
   - Download installer for your OS (Mac, Linux, Windows)
   - Follow installation instructions

2. **Pull a Model**
   ```bash
   # Recommended for speed and quality:
   ollama pull mistral
   
   # Or other models:
   ollama pull llama2
   ollama pull neural-chat
   ollama pull openchat
   ollama pull orca-mini
   ```

3. **Start Ollama Server**
   ```bash
   # Ollama runs as a service, typically on port 11434
   # On Linux/Mac: runs in background automatically
   # On Windows: runs as a service
   
   # Verify it's running:
   curl http://localhost:11434/api/tags
   ```

4. **Configure Environment**
   ```bash
   export API_OLLAMA_API_URL="http://localhost:11434"
   export APP_LLM_PROVIDER="ollama"
   ```

5. **Usage**
   - Select "ollama" as provider in UI
   - Choose desired model (must be pulled first)
   - Generate scripts
   - First generation takes longer (model loads to memory)
   - Subsequent generations are cached

### Recommended Models

| Model | Size | Speed | Quality | RAM | Best For |
|-------|------|-------|---------|-----|----------|
| mistral | 7B | Very Fast | Good | 4GB | Balanced, recommended |
| neural-chat | 7B | Very Fast | Very Good | 4GB | Conversational |
| openchat | 7B | Very Fast | Good | 4GB | Code + text |
| llama2 | 7B | Fast | Good | 3GB | General purpose |
| orca-mini | 3B | Fastest | Fair | 2GB | Low resource |

### Model Parameters
- **7B models** - Good quality, fast on modern hardware
- **13B models** - Better quality, requires 8GB+ RAM
- **70B models** - Best quality, requires 40GB+ VRAM

---

## Comparing Groq vs Ollama

| Feature | Groq | Ollama |
|---------|------|--------|
| Setup | 5 minutes | 15-30 minutes |
| Cost | Free tier available | Free |
| Speed | Extremely fast (< 1s) | Variable (1-5s) |
| Privacy | Cloud-based | Local/Private |
| Models | Limited selection | 100+ models |
| Internet | Required | Optional |
| Rate Limits | Yes | No |
| Customization | Limited | Full control |

---

## Troubleshooting

### Groq Issues

**"GROQ_API_KEY not set"**
- Ensure API key is in environment: `echo $API_GROQ_API_KEY`
- Set it with: `export API_GROQ_API_KEY="your_key"`

**"Rate limit exceeded"**
- Groq free tier has 30 requests/minute
- Upgrade to paid or use Ollama

**"Model not found"**
- Check available models in Groq console
- Use correct model name (case-sensitive)

### Ollama Issues

**"Could not connect to Ollama"**
- Verify Ollama is running: `curl http://localhost:11434/api/tags`
- Check port is accessible: `lsof -i :11434`
- Ensure `API_OLLAMA_API_URL` is correct

**"Model not found"**
- Pull the model first: `ollama pull mistral`
- Verify with: `ollama list`

**"Out of memory"**
- Use smaller model: `ollama pull mistral` (7B instead of 13B)
- Close other applications
- Increase available RAM

**"Slow responses"**
- First generation loads model - expected slowness
- Use GPU if available (CUDA/Metal acceleration)
- Try faster model like neural-chat

---

## Advanced Configuration

### Using Ollama with GPU Acceleration

**NVIDIA CUDA:**
```bash
# Install NVIDIA Container Toolkit
# Run Ollama with GPU
CUDA_VISIBLE_DEVICES=0 ollama serve
```

**Apple Metal (M1/M2/M3):**
- Automatic with native Ollama build
- All models use GPU by default

### Custom Ollama Model
```bash
# Create custom model with specific parameters
ollama create my-custom-model -f Modelfile
```

### Load Balancing (Advanced)
Run multiple Ollama instances on different ports:
```bash
OLLAMA_HOST=localhost:11434 ollama serve
OLLAMA_HOST=localhost:11435 ollama serve
```

---

## Performance Tips

1. **Groq**: Best for production - consistent fast performance
2. **Ollama**: Best for development - zero cost, works offline
3. **Hybrid**: Use Groq for batch processing, Ollama for testing
4. **Caching**: First request loads model, subsequent are cached

---

## References

- Groq API Docs: https://console.groq.com/docs
- Ollama GitHub: https://github.com/ollama/ollama
- Ollama Models: https://ollama.ai/library
- Open Source Models: https://huggingface.co/models

---

## Next Steps

1. Choose your provider (Groq recommended for quick start)
2. Follow setup steps above
3. Test with: `python -m pytest tests/test_script_generation.py`
4. Start generating scripts in the UI!

# Quick Start: Open Source LLM Integration

## 5-Minute Setup

### Option A: Groq (Recommended - Fastest Setup)

```bash
# 1. Get free API key from https://console.groq.com

# 2. Set environment variable
export API_GROQ_API_KEY="your_key_here"
export APP_LLM_PROVIDER="groq"

# 3. Start the app
python main.py

# 4. In UI: Select "groq" provider → Select model → Generate!
```

**Available Groq Models:**
- `mixtral-8x7b-32768` ⭐ (Recommended - fastest)
- `llama2-70b-4096` (Powerful)
- `gemma-7b-it` (Compact)

---

### Option B: Ollama (Local - Works Offline)

```bash
# 1. Install from https://ollama.ai
# 2. Pull a model
ollama pull mistral

# 3. Set environment
export API_OLLAMA_API_URL="http://localhost:11434"
export APP_LLM_PROVIDER="ollama"

# 4. Start the app
python main.py

# 5. In UI: Select "ollama" provider → Select model → Generate!
```

**Recommended Ollama Models:**
- `mistral` ⭐ (7B - fastest & balanced)
- `neural-chat` (7B - conversational)
- `llama2` (7B - general purpose)
- `orca-mini` (3B - minimal resources)

---

## Using in the App

### Script Generation Flow

1. **Create Project**
   - Projects page → "Create Project"
   - Fill in: Name, Topic, Style, Duration, Voice

2. **Generate Script**
   - Click "Generate Script" button
   - **Provider**: Choose groq or ollama
   - **Model**: Select from dropdown
   - **Style**: Choose script style
   - Click "Generate Script"

3. **Review & Edit**
   - View generated script
   - See metadata (provider, model, time, tokens)
   - Edit text if needed
   - Save changes

4. **Continue Workflow**
   - Click "Continue" → Keywords page

---

## Comparison

```
╔══════════╦═══════════╦═══════════╦══════════╦═══════════╗
║ Feature  ║ Groq      ║ Ollama    ║ Quality  ║ Cost      ║
╠══════════╬═══════════╬═══════════╬══════════╬═══════════╣
║ Speed    ║ ⚡⚡⚡   ║ ⚡⚡     ║ Good     ║ Free      ║
║ Setup    ║ 5 min     ║ 15 min    ║ Very Good║ Free      ║
║ Privacy  ║ Cloud     ║ Local     ║ Best     ║ Free      ║
║ Offline  ║ ❌        ║ ✅       ║ -        ║ -         ║
║ Models   ║ 3         ║ 100+      ║ -        ║ -         ║
╚══════════╩═══════════╩═══════════╩══════════╩═══════════╝
```

---

## Troubleshooting

### "GROQ_API_KEY not set"
```bash
export API_GROQ_API_KEY="your_key"
# Verify: echo $API_GROQ_API_KEY
```

### "Could not connect to Ollama"
```bash
# Check if running:
curl http://localhost:11434/api/tags

# Pull model:
ollama pull mistral

# List models:
ollama list
```

### Slow Generation
- Groq: Check rate limits (30/min free tier)
- Ollama: First request slower (loads model), rest are fast

---

## Environment File (.env)

Create `.env` file in project root:

```ini
# Groq
API_GROQ_API_KEY=your_key_here
APP_LLM_PROVIDER=groq

# Or Ollama
API_OLLAMA_API_URL=http://localhost:11434
APP_LLM_PROVIDER=ollama
```

---

## Docker Setup (Optional)

### Ollama in Docker
```bash
docker run -d -v ollama:/root/.ollama -p 11434:11434 ollama/ollama
docker exec -it <container> ollama pull mistral
```

### Full Stack
```bash
docker-compose up
```

---

## Performance Tips

1. **Groq**: Ideal for production, consistent performance
2. **Ollama**: Better for development, testing, custom workflows
3. **Hybrid**: Use both - Groq for speed, Ollama for offline work

---

## Next Steps

1. ✅ Set environment variable with your API key
2. ✅ Start application: `python main.py`
3. ✅ Go to http://localhost:8000
4. ✅ Create project and generate script
5. ✅ Review metadata and script quality

**Questions?** See [LLM_SETUP.md](LLM_SETUP.md) for detailed guide.

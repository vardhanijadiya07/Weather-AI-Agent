# Open-Source AI Agent 🤖💯

A **completely FREE** AI Agent using **local open-source LLMs** (no paid APIs!) with structured workflow: **START → PLAN → ACTION → OBSERVATION → OUTPUT**

## 💯 100% Free & Open Source

- **Local AI**: Uses Ollama (runs Llama, Mistral, etc. on your computer)
- **No Cloud Costs**: Everything runs locally
- **Privacy First**: Your data never leaves your machine
- **Free Weather API**: OpenWeatherMap free tier (1M calls/month)

## Quick Start

### 1. Install Ollama (Free Local AI)

### 1. Install Ollama (Free Local AI)

**Windows:**
```bash
# Download and install from: https://ollama.com
# Or use winget:
winget install Ollama.Ollama
```

**Linux/Mac:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Download AI Model (Free)

```bash
# Download Llama 3.2 (3B parameters - fast & lightweight)
ollama pull llama3.2:3b

# Or try other free models:
# ollama pull llama3.2:1b    # Even smaller/faster
# ollama pull mistral        # Alternative model
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Weather API Key (Free)

1. Sign up at [OpenWeatherMap](https://openweathermap.org/api)
2. Get your free API key (60 calls/min, 1M calls/month)
3. Update `.env` file with your key

### 5. Run the Agent

```bash
python index.py
```

## Example Usage

### Query:
```
What is the sum of weather of Burhanpur and Indore?
```

### Agent Workflow Output:
```json
{"type": "START", "START": {"user": "What is the sum of...", "timestamp": "..."}}

{"type": "PLAN", "PLAN": {
  "plan": "I will fetch weather for both cities and sum their temperatures",
  "actions": [
    {"action_type": "get_weather", "params": {"location": "Burhanpur"}},
    {"action_type": "get_weather", "params": {"location": "Indore"}}
  ]
}}

{"type": "ACTION", "ACTION": {"step": 1, "action_type": "get_weather", ...}}
{"type": "OBSERVATION", "OBSERVATION": {"step": 1, "result": {"temperature": 28.5, ...}}}

{"type": "ACTION", "ACTION": {"step": 2, "action_type": "get_weather", ...}}
{"type": "OBSERVATION", "OBSERVATION": {"step": 2, "result": {"temperature": 30.2, ...}}}

{"type": "OUTPUT", "OUTPUT": {"ai_response": "The sum is 58.7°C...", ...}}
```

🤖 **AI Response**: The sum of temperatures is 58.7°C...

## More Example Queries

- "Get weather for Mumbai and Delhi, compare temperatures"
- "What's the average temperature of Paris, London, and Berlin?"
- "Is it hotter in Tokyo or Singapore?"
- "What's the weather difference between New York and Los Angeles?"

## Features

- 🔄 **Explicit State Tracking** - See every step of the agent's reasoning
- 🌍 **Real-time Weather Data** - Fetch weather for any location
- 🧮 **Multi-step Processing** - Handle complex queries with calculations
- 📊 **Structured Output** - JSON-formatted state transitions
- 🤖 **Autonomous Planning** - AI decides which tools to use
- 💯 **100% Free** - No API costs, runs completely offline

## Why Open Source?

✅ **No Cost**: Zero API fees, run as much as you want  
✅ **Privacy**: Your data stays on your machine  
✅ **Offline**: Works without internet (after setup)  
✅ **Customizable**: Modify and extend freely  
✅ **Learning**: Great for understanding AI agents  

## System Requirements

- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 2-4GB for AI models
- **OS**: Windows, Linux, or macOS
- **Internet**: Only for weather API calls

## Available Models

| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| llama3.2:1b | 1.3GB | ⚡⚡⚡ | Good |
| llama3.2:3b | 2.0GB | ⚡⚡ | Better |
| llama3.1:8b | 4.7GB | ⚡ | Best |
| mistral | 4.1GB | ⚡ | Excellent |

## Troubleshooting

### "Cannot connect to Ollama"
```bash
# Make sure Ollama is running:
ollama serve
```

### "Model not found"
```bash
# Download the model:
ollama pull llama3.2:3b
```

### Weather API not working
- Check your API key in `.env`
- Verify internet connection
- Ensure you're within free tier limits

## Extending the Agent

Add new tools by updating `AVAILABLE_TOOLS` and `execute_action()` in [index.py](index.py).

Example - Add a calculation tool:
```python
AVAILABLE_TOOLS = {
    "get_weather": "Fetches real-time weather data",
    "calculate": "Performs mathematical calculations"  # New tool
}
```

## Support & Community

- **Ollama**: https://ollama.com
- **OpenWeatherMap**: https://openweathermap.org
- **Issues**: Create an issue if you find bugs

## License

Open source and free to use!

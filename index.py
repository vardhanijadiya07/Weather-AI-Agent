import os
import json
import requests
from dotenv import load_dotenv
import ollama
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# Configuration
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

# Available tools for the agent
AVAILABLE_TOOLS = {
    "get_weather": "Fetches real-time weather data for a specific location"
}

def get_weather(location):
    """Fetch real-time weather data for a given location"""
    try:
        base_url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": location,
            "appid": WEATHER_API_KEY,
            "units": "metric"
        }
        
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        return {
            "success": True,
            "location": data["name"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def execute_action(action_type, action_params):
    """Execute a specific action and return observation"""
    if action_type == "get_weather":
        location = action_params.get("location")
        return get_weather(location)
    else:
        return {"success": False, "error": f"Unknown action: {action_type}"}

def print_state(state_type, content):
    """Print state in formatted JSON"""
    print(json.dumps({"type": state_type, state_type: content}, indent=2))
    print()

def call_ollama(prompt, json_mode=False):
    """Call Ollama API with the given prompt"""
    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            format="json" if json_mode else None
        )
        return response['message']['content']
    except Exception as e:
        raise Exception(f"Ollama error: {e}. Make sure Ollama is running!")

def run_agent_workflow(user_prompt):
    """Run the AI Agent with START, PLAN, ACTION, OBSERVATION, OUTPUT workflow"""
    
    # STATE 1: START
    print("\n" + "="*60)
    print_state("START", {"user": user_prompt, "timestamp": datetime.now().isoformat()})
    
    # STATE 2: PLAN
    planning_prompt = f"""You are an AI Assistant that follows a structured workflow: START → PLAN → ACTION → OBSERVATION → OUTPUT.

Available tools:
{json.dumps(AVAILABLE_TOOLS, indent=2)}

User request: {user_prompt}

Create a detailed plan to handle this request. Your plan should:
1. Identify what actions are needed============================================================

🤖 AI Response: Hi there! 😊 Based on the latest weather data for Mumbai, 
the current temperature is around 32.99°C (91°F) with a feels-like 
temperature of 39.99°C (104°F). The humidity is currently at 66%, and 
there's a light haze in the air. The wind speed is around 5.66 km/h (3.5 mph).

To calculate the average temperature, I took the average of the current 
temperature and the previous temperature, which was 31.99°C (89°F). So, 
the average temperature for today in Mumbai is around 30.5°C (87°F).

I hope you find this information helpful! Let me know if you have any other questions.


👤 Your query: 
2. Specify which tools to use
3. Determine the sequence of operations
4. Consider any calculations or processing needed

Respond with ONLY a JSON object (no markdown, no explanations) containing:
- "plan": A clear description of your plan
- "actions": A list of actions to execute, each with "action_type" and "params"

Example format:
{{
  "plan": "I will fetch weather for both cities and then sum their temperatures",
  "actions": [
    {{"action_type": "get_weather", "params": {{"location": "CityA"}}}},
    {{"action_type": "get_weather", "params": {{"location": "CityB"}}}}
  ]
}}

Respond with ONLY the JSON, nothing else:"""
    
    try:
        plan_response = call_ollama(planning_prompt, json_mode=True)
        plan_data = json.loads(plan_response)
        print_state("PLAN", plan_data)
        
        # STATE 3 & 4: ACTION → OBSERVATION (for each action)
        observations = []
        for i, action in enumerate(plan_data.get("actions", []), 1):
            action_type = action.get("action_type")
            action_params = action.get("params", {})
            
            print_state("ACTION", {
                "step": i,
                "action_type": action_type,
                "params": action_params
            })
            
            # Execute action and get observation
            observation = execute_action(action_type, action_params)
            observations.append({
                "action": action,
                "result": observation
            })
            
            print_state("OBSERVATION", {
                "step": i,
                "result": observation
            })
        
        # STATE 5: OUTPUT
        output_prompt = f"""Based on the following workflow execution, provide a natural, helpful response to the user.

Original user request: {user_prompt}

Plan executed: {plan_data.get("plan")}

Observations from actions:
{json.dumps(observations, indent=2)}

Provide a clear, conversational response that:
1. Answers the user's question completely
2. Includes relevant data from observations
3. Performs any necessary calculations
4. Is friendly and informative

Respond in plain text (not JSON). Be concise and helpful:"""
        
        ai_response = call_ollama(output_prompt, json_mode=False)
        
        print_state("OUTPUT", {
            "ai_response": ai_response.strip(),
            "observations_summary": observations
        })
        
        print("="*60)
        print(f"\n🤖 AI Response: {ai_response.strip()}\n")
        
    except Exception as e:
        print_state("ERROR", {"error": str(e)})
        print(f"\n❌ Error: {e}\n")

def check_ollama_connection():
    """Check if Ollama is running and model is available"""
    try:
        # Try to list models
        models_response = ollama.list()
        available_models = []
        
        for m in models_response.get('models', []):
            if hasattr(m, 'model'):
                available_models.append(m.model)
            elif isinstance(m, dict) and 'name' in m:
                available_models.append(m['name'])
        
        if not available_models:
            print(f"\n⚠️  No models found!")
            print(f"\nTo download a model, run:")
            print(f"  ollama pull llama2")
            return False
            
        # Check if model exists (with or without :tag)
        model_found = False
        for model in available_models:
            if OLLAMA_MODEL == model or model.startswith(OLLAMA_MODEL + ":") or OLLAMA_MODEL.startswith(model.split(':')[0]):
                model_found = True
                break
        
        if not model_found:
            print(f"\n⚠️  Model '{OLLAMA_MODEL}' not found!")
            print(f"\nAvailable models: {', '.join(available_models)}")
            print(f"\nTo download the model, run:")
            print(f"  ollama pull {OLLAMA_MODEL}")
            return False
            
        return True
    except Exception as e:
        print(f"\n❌ Cannot connect to Ollama: {e}")
        print("\nMake sure Ollama is installed and running:")
        print("  1. Install from: https://ollama.com")
        print("  2. Ollama should auto-start, or run: ollama serve")
        return False

def main():
    """Main function for the AI Agent with START-PLAN-ACTION-OBSERVATION-OUTPUT workflow"""
    print("\n" + "="*60)
    print("🤖  OPEN-SOURCE AI AGENT - State-Based Workflow System")
    print("="*60)
    print("💯 100% Free & Open Source!")
    print("="*60)
    
    # Check Ollama connection
    if not check_ollama_connection():
        print("\n" + "="*60)
        return
    
    print(f"✓ Ollama: Connected (Model: {OLLAMA_MODEL})")
    print(f"Weather API: {'✓ Connected' if WEATHER_API_KEY and WEATHER_API_KEY != 'your_openweathermap_api_key_here' else '✗ Not configured'}")
    print("="*60)
    
    if not WEATHER_API_KEY or WEATHER_API_KEY == "your_openweathermap_api_key_here":
        print("\n⚠️  Weather API key not configured!")
        print("\nTo get real-time weather data (FREE):")
        print("1. Sign up at: https://openweathermap.org/api")
        print("2. Get your free API key (60 calls/min)")
        print("3. Update WEATHER_API_KEY in your .env file\n")
    
    print("\n📋 Workflow States:")
    print("  START → PLAN → ACTION → OBSERVATION → OUTPUT")
    print("\n💡 Example queries:")
    print("  - What is the sum of weather of CityA and CityB?")
    print("  - Get weather for Mumbai and Delhi, compare temperatures")
    print("  - What's the average temperature of Paris, London, and Berlin?")
    print("\nType 'quit' or 'exit' to end.\n")
    print("="*60)
    
    # Interactive loop
    while True:
        user_input = input("\n👤 Your query: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
            print("\n👋 Agent shutting down. Goodbye!\n")
            break
        
        if not user_input:
            continue
        
        try:
            run_agent_workflow(user_input)
        except Exception as e:
            print(f"\n❌ Fatal Error: {e}\n")

if __name__ == "__main__":
    main()



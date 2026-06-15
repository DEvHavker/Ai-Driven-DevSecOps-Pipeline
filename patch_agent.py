import os
import requests
import json
import base64

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# Load environment variables from .env if python-dotenv is installed
if load_dotenv:
    load_dotenv()

# --- CONFIGURATION ---
GITEA_API = os.getenv(
    "GITEA_API",
    "http://localhost:3000/api/v1/repos/dvmth/patching-pipeline/contents/package.json"
)
GITEA_TOKEN = os.getenv("GITEA_TOKEN")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

if not GITEA_TOKEN:
    raise ValueError(
        "Missing GITEA_TOKEN. Add it to a .env file or set the environment variable."
    )

def get_ai_patch(vulnerable_content, log_errors):
    """Sends the React dependency data to local Llama 3 for a fix."""
    prompt = f"""
    You are an Autonomous Security Patching Agent specializing in React and NPM.
    
    Current File Content (package.json):
    {vulnerable_content}

    Security Scan Findings (Trivy):
    {log_errors}

    Task: Provide only the corrected JSON content for package.json. 
    Ensure the HIGH vulnerability in 'axios' (0.18.0) is remediated by upgrading to version 1.6.0.
    Return ONLY the raw JSON file content. Do not include explanations, code blocks, or markdown.
    """
    
    payload = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        return response.json()['response'].strip()
    except Exception as e:
        print(f"❌ Error consulting Ollama: {e}")
        return None

def push_to_gitea(new_content):
    """Updates the package.json in Gitea to trigger a new build."""
    headers = {
        "Authorization": f"token {GITEA_TOKEN}",
        "Content-Type": "application/json"
    }

    print("🔍 Fetching current package.json metadata from Gitea...")
    get_res = requests.get(GITEA_API, headers=headers)
    if get_res.status_code != 200:
        print(f"❌ Could not find package.json in Gitea. Status: {get_res.status_code}")
        return

    file_data = get_res.json()
    sha = file_data['sha']

    # Clean the LLM output in case it adds markdown formatting
    clean_content = new_content.replace('```json', '').replace('```', '').strip()
    
    # Encode to Base64
    encoded_content = base64.b64encode(clean_content.encode()).decode()
    
    payload = {
        "branch": "main",
        "content": encoded_content,
        "message": "🤖 AI-Generated Security Patch: Remediating NPM vulnerabilities",
        "sha": sha
    }

    print("🚀 Pushing autonomous React patch to Gitea...")
    put_res = requests.put(GITEA_API, headers=headers, json=payload)
    
    if put_res.status_code == 200:
        print("✅ SUCCESS: React Patch applied! Jenkins should trigger a new build momentarily.")
    else:
        print(f"❌ FAILED: Gitea returned {put_res.status_code}")
        print(put_res.text)

def run_agent():
    print("🤖 Starting Autonomous React Patching Agent...")
    
    # Simulating the exact context of your vulnerable React app
    vulnerable_content = """{
      "name": "corporate-admin-portal",
      "version": "1.0.0",
      "dependencies": {
        "axios": "0.18.0",
        "react": "^18.2.0",
        "react-dom": "^18.2.0",
        "react-router-dom": "^6.10.0",
        "react-scripts": "2.1.3"
      }
    }"""
    
    log_summary = "axios 0.18.0 has HIGH severity vulnerabilities (SSRF). Fix suggested: Upgrade to 0.21.1 or higher."
    
    print("🧠 Analyzing React vulnerabilities with local Llama 3...")
    patch_content = get_ai_patch(vulnerable_content, log_summary)
    
    if patch_content:
        print(f"🛠️ Proposed JSON Patch:\n{patch_content}")
        push_to_gitea(patch_content)
    else:
        print("❌ Agent could not generate a patch.")

if __name__ == "__main__":
    run_agent()
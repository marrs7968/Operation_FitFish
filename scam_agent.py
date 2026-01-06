import json
from llama_cpp import Llama
import whois # pip install python-whois
import socket

# --- THE TOOL ---
def investigate_domain(domain):
    """The 'Hand': Performs a WHOIS lookup and gets an IP."""
    try:
        w = whois.whois(domain)
        ip = socket.gethostbyname(domain)
        return {
            "registrar": w.registrar,
            "creation_date": str(w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date),
            "ip": ip,
            "status": "Success"
        }
    except Exception as e:
        return {"error": str(e), "status": "Failed"}

# --- THE AGENT (Building on your agent_test.py) ---
class SecurityAgent:
    def __init__(self, model_path):
        self.llm = Llama(model_path=model_path, n_gpu_layers=-1, n_ctx=2048, verbose=False)
        self.system_prompt = """
        You are a Security Threat Analyst. Your job is to extract URLs from scam messages and decide if you need to use the 'investigate_domain' tool.
        If you find a URL, return a JSON object with the tool name and the domain.
        """

    def analyze_message(self, scam_text):
        # Using your JSON schema logic from llama_test.py
        output = self.llm.create_chat_completion(
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"Analyze this message: {scam_text}"}
            ],
            response_format={
                "type": "json_object",
                "schema": {
                    "type": "object",
                    "properties": {
                        "has_url": {"type": "boolean"},
                        "domain": {"type": "string"},
                        "reasoning": {"type": "string"}
                    },
                    "required": ["has_url", "domain", "reasoning"]
                }
            }
        )
        
        # 1. Parse the AI's "Thought"
        analysis = json.loads(output['choices'][0]['message']['content'])
        
        if analysis['has_url']:
            print(f"[*] Agent found a threat: {analysis['domain']}")
            # 2. Execute the "Tool" (The Hand)
            tool_result = investigate_domain(analysis['domain'])
            return {
                "ai_analysis": analysis,
                "technical_data": tool_result
            }
        return {"error": "No URL found"}

# --- RUNNING THE TEST ---
MODEL_PATH = "D:/mystuff/personal/coding/Llama-3.2-3B-Instruct-F16.gguf"
analyst = SecurityAgent(MODEL_PATH)

scam_msg = "Hey! You look great but could be better. Check out my elite coaching at fast-shred-now.xyz for a 90% discount!"
report = analyst.analyze_message(scam_msg)

print(json.dumps(report, indent=4))
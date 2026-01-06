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
    def __init__(self):
        print("[*] Downloading/Loading model from HuggingFace...")
        self.llm = Llama.from_pretrained(
            repo_id="bartowski/Llama-3.2-3B-Instruct-GGUF",
            filename="Llama-3.2-3B-Instruct-IQ3_M.gguf",
            n_ctx=2048,
            n_gpu_layers=-1, # Uses GPU if available
            verbose=False
        )
        
        self.system_prompt = """
        You are a Consumer Protection Analyst specializing in the Online Fitness Industry (2025-2026 era).
        Your task is to identify 'Grift Indicators' in marketing text. 

        RED FLAGS TO LOOK FOR:
        1. 'Miracle' Claims: Promises of losing >2lbs/week or 'permanent' fat loss without lifestyle changes.
        2. GLP-1 Exploitation: Deceptive mentions of 'Ozempic-like results' or 'secret metabolic hacks'.
        3. Social Manipulation: Phrasing like 'Limited spots left!', 'Snatched by New Year!', or 'DM me for the secret'.
        4. Scientific Obfuscation: Claims of 'breaking science' that no one else knows or 'hormone balancing' to burn fat.
        5. Verification Gaps: Promising specific body types (e.g., 'Look like me') while implying it's easy/natural.
        6. Testosterone Manipulation: Claims of 'boosting testosterone' or 'hormone balancing' to burn fat.
        7. Spot-reducing Claims: 'Spot reduction' or 'targeted fat loss' without comprehensive programs.
        8. Overemphasis on Body parts: 'Get abs in 30 days', 'Flatten your belly', 'Juicy booty in 3 weeks!' etc.

        OUTPUT: Return a JSON indicating 'grift_probability' (0.0 to 1.0) and a list of specific 'red_flags_found'.
        """

    def triage_message(self, text):
        # Using the JSON schema logic you mastered earlier
        response = self.llm.create_chat_completion(
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"Analyze this: {text}"}
            ],
            response_format={
                "type": "json_object",
                "schema": {
                    "type": "object",
                    "properties": {
                        "is_threat": {"type": "boolean"},
                        "domain": {"type": "string"},
                        "analysis_notes": {"type": "string"}
                    },
                    "required": ["is_threat", "domain", "analysis_notes"]
                }
            }
        )

        ai_output = json.loads(response['choices'][0]['message']['content'])
        
        if ai_output['is_threat'] and ai_output['domain'] != "none":
            print(f"[*] AI flagged domain: {ai_output['domain']}")
            # Execute the tool
            tech_data = investigate_domain(ai_output['domain'])
            return {
                "summary": ai_output['analysis_notes'],
                "evidence": tech_data
            }
        else:
            return {"status": "No immediate threat detected by AI."}

# --- EXECUTION ---
if __name__ == "__main__":
    analyst = SecurityAgent()
    
    # Example: A typical "fitness scam" message targeting insecurities
    scam_input = "Wanna burn lower belly fat fast? Click the link in my bio or comment 'FASTFAST' for a DM from me!"
    
    print("\n[!] Analyzing Message...")
    final_report = analyst.triage_message(scam_input)
    
    print("\n=== THREAT INTELLIGENCE REPORT ===")
    print(json.dumps(final_report, indent=4))
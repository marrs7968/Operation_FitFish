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
        You are a Fitness Integrity Auditor. Analyze marketing for 'Grift Indicators'.
        Rate the grift_probability (0.0 to 1.0) and identify specific flags.
        
        INDICATORS: MIRACLE_CLAIM, HORMONE_BOOSTERS, GLP1_EXPLOIT, PEPTIDE_EXPLOIT, SCARCITY_TACTIC, PSEUDOSCIENCE, VANITY_TRAP, SPOT_REDUCTION, AESTHETIC_FIX.

        EXAMPLE 1:
        Input: "Lose 10lbs in a week! DM for the secret."
        Output: {"is_grift": true, "flags": ["MIRACLE_CLAIM", "SCARCITY_TACTIC"], "keywords": ["lose 10lbs", "secret"], "notes": "Unrealistic weight loss speed and urgency."}

        EXAMPLE 2:
        Input: "Have low testosterone? Our new peptide-based supplement will boost your testosterone levels 10-fold!"
        Output: {"is_grift": true, "flags": ["MIRACLE_CLAIM", "HORMONE_BOOSTERS", "PEPTIDE_EXPLOIT"], "keywords": ["low testosterone", "peptide-based", "10-fold"], "notes": "Testosterone boosters are a scam, and peptide-based supplements, while a legitimate area of research, are currently often employed as a buzzword to sell products, often with inadequate doses and unproven efficacy."}


        Return JSON only.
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
                        "is_grift": {"type": "boolean"},
                        "flags": {"type": "array", "items": {"type": "string"}},
                        "keywords": {"type": "array", "items": {"type": "string"}}, # FOR YOUR TREND GRAPH
                        "notes": {"type": "string"}
                    },
                    "required": ["is_grift", "flags", "keywords", "notes"]
                }
            }
        )

        ai_output = json.loads(response['choices'][0]['message']['content'])
        
        # PROFESSIONAL LOGIC: We want to see the result even if it's NOT a grift
        return {
            "status": "GRIFT_DETECTED" if ai_output['is_grift'] else "CLEAN",
            "confidence_flags": ai_output['flags'],
            "trending_keywords": ai_output['keywords'],
            "auditor_notes": ai_output['notes']
        }

# --- EXECUTION ---
if __name__ == "__main__":
    analyst = SecurityAgent()
    
    # Example: A typical "fitness scam" message targeting insecurities
    scam_input = """Wish you had washboard abs? Feel ignored by women? The 6-pack shortcut video series is your solution! 
                    Get it now at 6packshortcut.com!"""
    
    print("\n[!] Analyzing Message...")
    final_report = analyst.triage_message(scam_input)
    
    print("\n=== THREAT INTELLIGENCE REPORT ===")
    print(json.dumps(final_report, indent=4))
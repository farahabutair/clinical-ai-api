import os

GUIDELINES_FOLDER = "guidelines_data"

def load_all_guidelines() -> str:
    """Load all extracted guideline text files into one string."""
    all_text = ""
    if not os.path.exists(GUIDELINES_FOLDER):
        return "No guidelines loaded."
    
    for filename in os.listdir(GUIDELINES_FOLDER):
        if filename.endswith(".txt"):
            filepath = os.path.join(GUIDELINES_FOLDER, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
                all_text += f"\n\n--- SOURCE: {filename.replace('.txt', '')} ---\n{content[:20000]}"
    
    return all_text if all_text else "No guidelines loaded."

def get_guidelines_summary() -> list:
    """Return list of loaded guideline names."""
    if not os.path.exists(GUIDELINES_FOLDER):
        return []
    return [f.replace(".txt", "") for f in os.listdir(GUIDELINES_FOLDER) if f.endswith(".txt")]
# utils/exporter.py
import os

def append_disposition(account_id: str, disposition: dict, filepath: str = "DISPOSITIONS.md"):
    # Create header if file doesn't exist yet
    if not os.path.exists(filepath):
        with open(filepath, "w") as f:
            f.write("| account_id | verdict | confidence | reasoning |\n")
            f.write("| --- | --- | --- | --- |\n")
            
    verdict = disposition.get("verdict", "")
    confidence = disposition.get("confidence", "")
    # Clean reasoning by replacing line breaks so the Markdown table formatting doesn't break
    reasoning = disposition.get("reasoning", "").replace("\n", " ").strip()

    row = f"| {account_id} | {verdict} | {confidence} | {reasoning} |\n"
    
    with open(filepath, "a") as f:
        f.write(row)
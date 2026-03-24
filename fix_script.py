import os
import requests
import json
import subprocess

api_key = os.environ.get("OPENAI_API_KEY", "anything")
headers = {
  "Content-Type": "application/json",
  "Authorization": f"Bearer {api_key}"
}

# 1. Read all TS/JS files in src/
files_content = ""
for root, _, files in os.walk("src"):
    for file in files:
        if file.endswith((".ts", ".js", ".py", ".java")):
            path = os.path.join(root, file)
            with open(path, "r") as f:
                files_content += f"--- {path} ---\n{f.read()}\n\n"

prompt = f"""You are an expert engineer.
Issue: https://github.com/Jmtdw57/openclaw-test-bounty/issues/1
Description:
## Bounty: $75

### Bug 1: Off-by-one in `consume()`
When remaining tokens exactly equal the requested cost, `consume()` incorrectly returns `false`. This causes ~5-10% of legitimate requests to receive spurious 429 responses under load.

### Bug 2: Unbounded token accumulation in `refill()`
The `refill()` method doesn't cap at `maxTokens`, allowing unlimited burst capacity after idle periods.

### Acceptance Criteria
1. `consume(cost)` returns `true` when `tokens >= cost`
2. `refill()` caps tokens at `maxTokens`
3. All tests pass (2 currently fail)
4. No new dependencies

### How to reproduce
```bash
npm install && npm test
```

See `BOUNTY.md` for full details.

Files:
{files_content}

Your job is to provide ONLY a valid bash script that patches the files using tools like sed, awk, or echoing entire rewritten files.
Do NOT use markdown code blocks, just raw bash commands so I can pipe it directly to bash.
"""

payload = {
  "model": "gemini-3.1-pro-preview",
  "messages": [{"role": "user", "content": prompt}],
  "max_tokens": 4096
}

resp = requests.post("http://172.25.176.1:4000/v1/chat/completions", headers=headers, json=payload)
data = resp.json()
bash_code = data["choices"][0]["message"]["content"].strip()
if bash_code.startswith("```bash"):
    bash_code = bash_code[7:-3]
elif bash_code.startswith("```"):
    bash_code = bash_code[3:-3]

with open("apply_fix.sh", "w") as f:
    f.write(bash_code)

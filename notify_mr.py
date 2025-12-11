import os
import json
import requests
import sys

# Configurações
PROJECT_ID = os.getenv('CI_PROJECT_ID')
MR_IID = os.getenv('CI_MERGE_REQUEST_IID')
GITLAB_TOKEN = os.getenv('GITLAB_TOKEN')
OPA_FILE = 'opa-decision.json'

def generate_markdown(data):
    # O OPA retorna uma estrutura tipo: {"result": [{"expressions": [{"value": {SEU_OBJETO}}]}]}
    # Vamos tentar extrair o valor correto
    try:
        if 'result' in data:
            decision = data['result'][0]['expressions'][0]['value']
        else:
            decision = data # Caso já esteja limpo
            
        if decision.get('allow'):
            return "**Policy Check Passed**: No critical violations found."
        
        md = f"**Policy Check Failed**\n\n"
        md += f"**Violations found:** {decision.get('count', 0)}\n\n"
        
        md += "| Severity | Tool | ID | Description |\n"
        md += "|----------|------|----|-------------|\n"
        
        for v in decision.get('violations', []):
            desc = v.get('description', 'N/A')[:100].replace('\n', ' ') + "..."
            md += f"| **{v.get('severity')}** | {v.get('tool')} | {v.get('vulnerability_id', 'Rule')} | {desc} |\n"
        
        md += "\nCheck the Job Artifacts for full details."
        return md
    except Exception as e:
        return f"Error parsing OPA data: {str(e)}"

def post_comment(message):
    if not MR_IID:
        print("Not a Merge Request context (CI_MERGE_REQUEST_IID missing). Skipping comment.")
        return

    url = f"https://gitlab.com/api/v4/projects/{PROJECT_ID}/merge_requests/{MR_IID}/notes"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    payload = {"body": message}
    
    print(f"Posting to MR !{MR_IID}...")
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 201:
        print("Comment posted successfully!")
    else:
        print(f"Failed to post comment: {response.status_code} - {response.text}")

if __name__ == "__main__":
    if os.path.exists(OPA_FILE):
        try:
            with open(OPA_FILE, 'r') as f:
                data = json.load(f)
                message = generate_markdown(data)
                post_comment(message)
        except json.JSONDecodeError:
            print(f"Error: {OPA_FILE} contains invalid JSON. Check OPA output format.")
    else:
        print(f"File {OPA_FILE} not found.")
import os
import json
import requests
import sys

# --- Configurações ---
# Usa a URL da API do ambiente ou default para gitlab.com
GITLAB_API_URL = os.getenv('CI_API_V4_URL', 'https://gitlab.com/api/v4') 
PROJECT_ID = os.getenv('CI_PROJECT_ID')
MR_IID = os.getenv('CI_MERGE_REQUEST_IID')
GITLAB_TOKEN = os.getenv('GITLAB_TOKEN')
OPA_FILE = 'opa-decision.json'

def generate_markdown(data):
    """Gera o corpo do comentário em Markdown baseando-se no JSON do OPA."""
    
    if data.get('allow'):
        return "**Policy Check Passed**: No critical violations found."
    
    count = data.get('count', 0)
    md = f"**Policy Check Failed**\n\n"
    md += f"**Violations found:** {count}\n\n"
    
    md += "| Severity | Tool | ID | Description |\n"
    md += "|----------|------|----|-------------|\n"
    
    for v in data.get('violations', []):
        desc = v.get('description', 'N/A').replace('\n', ' ')
        if len(desc) > 100:
            desc = desc[:97] + "..."
            
        severity = v.get('severity', 'UNKNOWN')
        tool = v.get('tool', 'OPA')
        vuln_id = v.get('vulnerability_id', 'Rule')
        
        md += f"| **{severity}** | {tool} | {vuln_id} | {desc} |\n"
    
    md += "\n🔍 *Check the Job Artifacts for full details.*"
    return md

def post_comment(message):
    """Envia o comentário para o Merge Request via API."""
    
    print(f"DEBUG: Project ID: {PROJECT_ID}")
    print(f"DEBUG: MR IID: {MR_IID}")

    if not MR_IID:
        print("AVISO: A variável CI_MERGE_REQUEST_IID está vazia.")
        print("Isto acontece quando a pipeline corre num 'Branch' e não num 'Merge Request'.")
        print("O script vai terminar sem erro, mas sem comentar.")
        return

    if not GITLAB_TOKEN:
        print("ERRO: A variável GITLAB_TOKEN não foi encontrada.")
        sys.exit(1)

    url = f"{GITLAB_API_URL}/projects/{PROJECT_ID}/merge_requests/{MR_IID}/notes"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    payload = {"body": message}
    
    print(f"DEBUG: A tentar enviar POST para: {url}")
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 201:
            print("Comentário publicado com sucesso!")
        else:
            print(f"Falha ao publicar comentário. Status Code: {response.status_code}")
            print(f"Resposta do Servidor: {response.text}")
            sys.exit(1)
            
    except Exception as e:
        print(f"Exceção ao conectar à API: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if os.path.exists(OPA_FILE):
        print(f"Lendo ficheiro: {OPA_FILE}")
        try:
            with open(OPA_FILE, 'r') as f:
                data = json.load(f)
                message = generate_markdown(data)
                post_comment(message)
        except json.JSONDecodeError:
            print(f"Erro: O ficheiro {OPA_FILE} não é um JSON válido.")
            sys.exit(1)
    else:
        print(f"Erro: Ficheiro {OPA_FILE} não encontrado na diretoria.")
        print(f"Ficheiros na pasta atual: {os.listdir('.')}")
        sys.exit(1)
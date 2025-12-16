# Vulnerability Study

After concluding the pipeline, we built some case scenarios to test and evaluate the performance of our pipeline. The code for the different cases is provided at the end of the document.

### Case 1

The analysis of the vulnerabilities provided by Semgrep and Trivy is listed in the following table.

| Tool | File | Line | Alert / CVE | Analysis and Context | Classification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **semgrep** | `demo/api.py` | 8 | `insecure-cors` | The line `#CORS(app, origins="*")` is commented out. The tool flagged inactive code. | **False Positive (FP)** |
| **semgrep** | `demo/api.py` | 27 | `hardcoded-config_SECRET_KEY` | The tool flagged a potential hardcoded secret, but the variable does not exist in the provided snippet. | **False Positive (FP)** |
| **semgrep** | `demo/api.py` | 129 | `gitlab.bandit.B201` | The tool detected `debug=True`, but the code explicitly sets `debug=False` inside the `if __name__ == "__main__":` block. | **False Positive (FP)** |
| **semgrep** | `demo/api.py` | 129 | `debug-enabled` | Same as above. Deployment configuration issue flagged on code that is properly handled for production. | **False Positive (FP)** |
| **semgrep** | `demo/populate.py` | 24 | `unspecified-open-encoding` | Missing `encoding='utf-8'` in `open()`. This relies on system locale and can corrupt data. | **True Positive (TP)** |
| **semgrep** | `demo/populate.py` | 28 | `unspecified-open-encoding` | Missing `encoding='utf-8'` in `open()`. This relies on system locale and can corrupt data. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-49766** | **Werkzeug:** Path traversal issue on Windows via `safe_join`. Fixed in 3.0.6. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-49767** | **Werkzeug:** DoS vulnerability via resource exhaustion in multipart parsing. Fixed in 3.0.6. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2025-66221** | **Werkzeug:** Infinite hang when reading special Windows device names. Fixed in 3.1.4. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-34064** | **Jinja2:** XSS vulnerability via `xmlattr` filter accepting non-attribute keys. Fixed in 3.1.4. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-56201** | **Jinja2:** Code execution via compilation bug involving template filenames. Fixed in 3.1.5. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-56326** | **Jinja2:** Sandbox escape via `str.format`. Fixed in 3.1.5. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2025-27516** | **Jinja2:** Sandbox escape via `|attr` filter. Fixed in 3.1.6. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-5629** | **PyMongo:** Out-of-bounds read in `bson` module. Affects <= 4.6.2. | **True Positive (TP)** |
| **trivy** | `demo/requirements.txt` | - | **CVE-2024-47081** | **Requests:** Leaks `.netrc` credentials to third parties. Fixed in 2.32.4. | **True Positive (TP)** |

There were some vulnerabilities that weren't found by the tools automatically, meaning they are False Negatives.

| Tool | File | Line / Scope | Alert / Issue | Analysis and Context |
| :--- | :--- | :--- | :--- | :--- |
| **Manual Review** | `demo/api.py` | `create_user` | **Plaintext Password Storage** | The code stores passwords directly: `new_user = { "password": data["password"] }`. If the DB leaks, passwords are readable. Should use hashing (e.g., bcrypt). |
| **Manual Review** | `demo/api.py` | All Endpoints | **Missing Authentication** | Critical endpoints (`DELETE /users/<id>`, `GET /users`) are public. No token verification or login logic is implemented. |
| **Manual Review** | `demo/api.py` | Global Dict | **Hardcoded Credentials** | The code contains explicit credentials: `"users": { "username": "admin", "password": "admin" }`. Semgrep missed this real secret while flagging a fake one. |
| **Manual Review** | `demo/api.py` | Database Logic | **Broken Logic / DoS Risk** | The `client` variable is defined as a Python dictionary, but the code calls PyMongo methods (`.find()`, `.insert_one()`) on it. This causes a runtime crash (Denial of Service). |

After all this evaluation, we obtained:
    
- **True Positives (TP)**: 11
- **False Positives (FP)**: 4
- **False Negatives (FN)**: 4 (counting the missing authentication only as one vulnerability)

This result means that we obtained for this case:

- **Precision**: 73.3%
- **Recall**: 73.3%

We can conclude that of the problems that actually exist in the code, the tools detected 73% of them. If we considered all the missing authentications separately, the recall would be lower.
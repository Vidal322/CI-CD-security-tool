import os
import subprocess
import pickle

def cmd_injection(user_input: str):
    # Semgrep should flag shell=True with untrusted input (command injection)
    subprocess.run(user_input, shell=True)

def unsafe_deserialization(blob: bytes):
    return pickle.loads(blob)

def weak_crypto():
    # Semgrep often flags MD5 as weak
    return subprocess.check_output(["python", "-c", "import hashlib; print(hashlib.md5(b'test').hexdigest())"])

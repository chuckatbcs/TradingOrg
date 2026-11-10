import subprocess, re, sys

PYTHON = r"C:\Users\cblac\TradingOrg\.venv\Scripts\python.exe"
CWD = r"C:\Users\cblac\TradingOrg"

out = subprocess.run(
    [PYTHON, "-m", "pytest", "--collect-only"],
    capture_output=True, text=True, cwd=CWD
)
print("=== STDOUT (first 3000) ===")
print(out.stdout[:3000])
print("=== STDERR (first 3000) ===")
print(out.stderr[:3000])

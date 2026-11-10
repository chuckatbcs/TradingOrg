import subprocess, re, os

PYTHON = r"C:\Users\cblac\TradingOrg\.venv\Scripts\python.exe"
CWD = r"C:\Users\cblac\TradingOrg"

out = subprocess.run(
    [PYTHON, "-m", "pytest", "--collect-only"],
    capture_output=True, text=True, cwd=CWD
)
lines = out.stdout.splitlines()
errors = []
for i, line in enumerate(lines):
    if "ERROR collecting" in line:
        fname = line.replace("ERROR collecting", "").strip()
        # find the module line with "in <module>"
        for j in range(i+1, min(i+10, len(lines))):
            if "in <module>" in lines[j]:
                mod_line = lines[j]
                break
        errors.append((fname, mod_line))

for fname, mod_line in errors:
    print(f"### {fname}")
    print(f"--- {mod_line}")

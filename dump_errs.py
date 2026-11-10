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
        mod_line = None
        for j in range(i+1, min(i+10, len(lines))):
            if "in <module>" in lines[j]:
                mod_line = lines[j]
                break
        if mod_line is not None:
            errors.append((fname, mod_line))

with open(r"C:\Users\cblac\TradingOrg\.import_errors.txt", "w") as f:
    for fname, mod_line in errors:
        f.write(f"### {fname}\n--- {mod_line}\n\n")

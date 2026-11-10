import subprocess, re, os

PYTHON = r"C:\Users\cblac\TradingOrg\.venv\Scripts\python.exe"
CWD = r"C:\Users\cblac\TradingOrg"

out = subprocess.run(
    [PYTHON, "-m", "pytest", "--collect-only"],
    capture_output=True, text=True, cwd=CWD
)
# Parse errors from stdout
errors = []
lines = out.stdout.splitlines()
i = 0
while i < len(lines):
    line = lines[i]
    if "ERROR collecting" in line:
        fname = line.replace("ERROR collecting ", "").strip()
        # Find traceback
        j = i + 1
        while j < len(lines) and "ERROR collecting" not in lines[j]:
            j += 1
        # The next line after traceback header is the module line
        module_line = None
        for k in range(i+1, j):
            if "in <module>" in lines[k]:
                module_line = lines[k]
                break
        errors.append((fname, module_line))
        i = j
    else:
        i += 1

for fname, modline in errors:
    print(f"=== {fname} ===")
    print(f"  {modline}")

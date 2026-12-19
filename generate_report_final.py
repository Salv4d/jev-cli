import subprocess
import json
import os

with open(os.path.expanduser('~/jev-tokens.test'), 'r') as f:
    lines = f.read().splitlines()
    typesafe_token = lines[0].strip()
    openrouter_token = lines[1].strip()

cli_path = "target/release/jev-cli"

# Build YAML multi
yaml_content = """
q1:
  type: noul
  instructions: Is this about programming?
q2:
  type: score
  instructions: Rate the complexity
  criteria: ["Low", "Medium", "High", "Extreme"]
q3:
  type: choice
  instructions: What language is mentioned?
  criteria:
    A: Python
    B: Rust
    C: JavaScript
"""
with open('test_questions.yml', 'w') as f:
    f.write(yaml_content)

json_str = '{"q1": {"type": "noul", "instructions": "Is this a positive statement?"}, "q2": {"type": "score", "instructions": "Rate it", "criteria": ["Bad", "Good"]}}'

tests = [
    # TYPESAFE
    {
        "name": "Single Noul - Typesafe",
        "provider": "typesafe.ai",
        "token": typesafe_token,
        "args": ["The sky is blue.", "Is this statement factually true?"]
    },
    {
        "name": "Single Choice - Typesafe",
        "provider": "typesafe.ai",
        "token": typesafe_token,
        "args": ["Apples are typically red or green.", "What fruit is being described?", "Apple", "Banana"]
    },
    {
        "name": "Single Score - Typesafe",
        "provider": "typesafe.ai",
        "token": typesafe_token,
        "args": ["I absolutely hated the movie.", "Score the sentiment", "--scale", "Very Negative", "Negative", "Neutral", "Positive", "Very Positive"]
    },
    {
        "name": "Multi-Question (YAML File) - Typesafe",
        "provider": "typesafe.ai",
        "token": typesafe_token,
        "args": ["--state", "I love writing memory-safe systems in Rust.", "--questions", "test_questions.yml"]
    },
    {
        "name": "Multi-Question (JSON String) - Typesafe",
        "provider": "typesafe.ai",
        "token": typesafe_token,
        "args": ["--state", "This is amazing!", "--questions", json_str]
    },

    # OPENROUTER
    {
        "name": "Single Noul - OpenRouter",
        "provider": "openrouter",
        "token": openrouter_token,
        "args": ["The sky is blue.", "Is this statement factually true?"]
    },
    {
        "name": "Single Choice - OpenRouter",
        "provider": "openrouter",
        "token": openrouter_token,
        "args": ["Apples are typically red or green.", "What fruit is being described?", "Apple", "Banana"]
    },
    {
        "name": "Single Score - OpenRouter",
        "provider": "openrouter",
        "token": openrouter_token,
        "args": ["I absolutely hated the movie.", "Score the sentiment", "--scale", "Very Negative", "Negative", "Neutral", "Positive", "Very Positive"]
    },
    {
        "name": "Multi-Question (YAML File) - OpenRouter",
        "provider": "openrouter",
        "token": openrouter_token,
        "args": ["--state", "I love writing memory-safe systems in Rust.", "--questions", "test_questions.yml"]
    },
    {
        "name": "Multi-Question (JSON String) - OpenRouter",
        "provider": "openrouter",
        "token": openrouter_token,
        "args": ["--state", "This is amazing!", "--questions", json_str]
    }
]

html_content = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Relatório Final de Testes - Jev CLI</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #121212; color: #e0e0e0; padding: 20px; }
        h1 { color: #64ffda; border-bottom: 1px solid #333; padding-bottom: 10px; }
        .test-card { background-color: #1e1e1e; border: 1px solid #333; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .test-title { font-size: 1.2em; font-weight: bold; margin-bottom: 10px; display: flex; align-items: center; }
        .status-success { color: #4caf50; margin-left: auto; font-size: 0.9em; border: 1px solid #4caf50; padding: 3px 8px; border-radius: 4px; }
        .status-error { color: #f44336; margin-left: auto; font-size: 0.9em; border: 1px solid #f44336; padding: 3px 8px; border-radius: 4px; }
        .cmd { background-color: #000; padding: 10px; border-radius: 5px; color: #ffb74d; font-family: monospace; font-size: 0.9em; margin-bottom: 15px; }
        .output { background-color: #000; padding: 15px; border-radius: 5px; color: #a5d6ff; font-family: monospace; font-size: 0.9em; white-space: pre-wrap; overflow-x: auto; }
    </style>
</head>
<body>
    <h1>Relatório Final (API Real - Bateria Completa)</h1>
    <p>Testando chamadas únicas e múltiplas simultaneamente nos dois provedores usando o modelo corrigido no OpenRouter.</p>
"""

for test in tests:
    cmd = [cli_path, "--token", test['token'], "--provider", test['provider']] + test['args']
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    status_class = "status-success" if result.returncode == 0 else "status-error"
    status_text = "SUCESSO" if result.returncode == 0 else f"ERRO (Code {result.returncode})"
    
    safe_cmd_str = f"jev --token ****** --provider {test['provider']} " + " ".join([f"'{a}'" if ' ' in a or '{' in a else a for a in test['args']])
    
    output = result.stdout if result.returncode == 0 else result.stderr
    if not output:
        output = result.stdout + result.stderr

    html_content += f"""
    <div class="test-card">
        <div class="test-title">{test['name']} <span class="{status_class}">{status_text}</span></div>
        <div class="cmd">$ {safe_cmd_str}</div>
        <div class="output">{output.strip()}</div>
    </div>
    """

html_content += """
</body>
</html>
"""

with open('report_final.html', 'w') as f:
    f.write(html_content)

print("Relatório gerado com sucesso!")

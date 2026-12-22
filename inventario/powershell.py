"""Roda scripts do PowerShell sem abrir janela e lê a resposta em JSON."""

import json
import subprocess

# Os scripts usam só aspas simples e devolvem JSON em ASCII (acentos viram \uXXXX),
# assim o resultado não depende do idioma nem da codificação do console.
SAIDA_JSON = r"""
$j = ConvertTo-Json -InputObject $r -Depth 4 -Compress
[regex]::Replace($j, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value })
"""


def executar(script, limite_segundos, ambiente=None):
    processo = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-STA", "-Command", script],
        capture_output=True, stdin=subprocess.DEVNULL, timeout=limite_segundos, env=ambiente,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if processo.returncode != 0:
        erro = processo.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(erro.splitlines()[0] if erro else "o PowerShell falhou")
    return processo.stdout.decode("ascii", "replace")


def rodar(script, limite_segundos):
    """Devolve a lista 'itens' do JSON escrito pelo script."""
    itens = json.loads(executar(script, limite_segundos))["itens"]
    return [i for i in itens or [] if i]

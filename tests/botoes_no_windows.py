"""Teste de ponta a ponta no Windows do GitHub (não roda com o pytest).

1. Abre o .exe desta versão e usa os botões: página, print e cópia do print.
2. Gera um .exe marcado como 0.0.1 e atualiza até a última versão publicada de verdade.
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from inventario import atualizar, enviar  # noqa: E402


def abrir(exe):
    p = subprocess.Popen([str(exe), "--so-servidor"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for linha in p.stdout:
        achou = re.search(rb"ENDERECO (\S+)", linha)
        if achou:
            return p, achou.group(1).decode()
    raise SystemExit("o programa fechou sem abrir o servidor")


def post(url, dados=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(dados or {}).encode()), timeout=90))


exe = RAIZ / "dist/InventarioDeMaquinas.exe"
p, url = abrir(exe)
pagina = urllib.request.urlopen(url).read().decode()
assert "b-atualizar" in pagina and "b-relatorio" in pagina
print("versao:", post(url + "versao"))
post(url + "print", {"vista": "drivers"})
png = urllib.request.urlopen(url + "print.png").read()
assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) > 20000, len(png)
print("print:", len(png), "bytes")
copia = RAIZ / "print-teste.png"
copia.write_bytes(png)
enviar.copiar_imagem(copia)
tem = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command",
                      "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::ContainsImage()"],
                     capture_output=True, text=True).stdout.strip()
print("print na área de transferência:".encode("ascii", "ignore").decode(), tem)
assert tem == "True"
p.communicate(b"\n", timeout=20)
assert p.returncode == 0

init = RAIZ / "inventario/__init__.py"
original = init.read_text(encoding="utf-8")
pasta = RAIZ / "teste atualização"
pasta.mkdir(exist_ok=True)
try:
    init.write_text(re.sub(r'__version__ = "[^"]+"', '__version__ = "0.0.1"', original), encoding="utf-8")
    subprocess.run(["pyinstaller", "--onefile", "--name", "Velho", "--distpath", str(RAIZ / "velho"),
                    str(RAIZ / "executavel.py")], check=True, capture_output=True, cwd=RAIZ)
finally:
    init.write_text(original, encoding="utf-8")
alvo = pasta / "InventarioDeMaquinas.exe"
shutil.copy(RAIZ / "velho/Velho.exe", alvo)
ultima = atualizar.procurar()
p, url = abrir(alvo)
post(url + "atualizar")
for _ in range(200):
    estado = post(url + "progresso")
    if estado["fase"] != "baixando":
        break
    time.sleep(0.3)
print("atualizacao:", estado)
assert estado["fase"] == "pronto" and estado["mensagem"] == ultima["versao"]
assert hashlib.sha256(alvo.read_bytes()).hexdigest() == ultima["sha256"]
p.wait(timeout=30)
for _ in range(60):  # a versão nova precisa abrir sozinha
    time.sleep(1)
    lista = subprocess.run(["tasklist", "/fi", "imagename eq InventarioDeMaquinas.exe"], capture_output=True, text=True).stdout
    if "InventarioDeMaquinas.exe" in lista:
        break
else:
    raise SystemExit("a versão nova não abriu")
print("versao nova aberta sozinha")
subprocess.run(["taskkill", "/f", "/im", "InventarioDeMaquinas.exe"], capture_output=True)

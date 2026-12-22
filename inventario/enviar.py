"""Relatório de problema: tira um print da tela do inventário e prepara o envio pelo GitHub.

O GitHub do projeto é público. Por isso o print e o texto saem sem o nome da
máquina, o usuário e os IPs, e nada é enviado sem a pessoa confirmar na página do GitHub.
"""

import copy
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

from . import __version__
from .atualizar import REPOSITORIO
from .drivers import contar

VISTAS = ("painel", "drivers", "discos")  # a lista de programas fica de fora: diz muito sobre a pessoa
LIMITE_URL = 7000


def sem_dados_pessoais(inv):
    """Cópia do inventário sem nada que identifique a pessoa ou a rede."""
    limpo = copy.deepcopy(inv)
    limpo["sistema"].update(maquina="Computador", usuario="oculto")
    limpo["rede"] = [{"placa": "placa", "ip": "oculto"} for _ in inv["rede"]]
    limpo["programas"] = []
    return limpo


def achar_edge():
    if sys.platform != "win32":
        return None
    for variavel in ("ProgramFiles(x86)", "ProgramFiles"):
        caminho = Path(os.environ.get(variavel, "")) / "Microsoft/Edge/Application/msedge.exe"
        if caminho.is_file():
            return caminho
    return None


def tirar_print(inv, vista, destino):
    """Desenha a aba pedida no Edge, sem abrir janela, e salva em PNG. Não fotografa a área de trabalho."""
    from .relatorio import gerar_html
    edge = achar_edge()
    if not edge:
        raise RuntimeError("o Microsoft Edge não foi encontrado")
    vista = vista if vista in VISTAS else "drivers"
    destino = Path(destino)
    destino.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
        pagina = Path(pasta) / "relatorio.html"
        pagina.write_text(gerar_html(sem_dados_pessoais(inv)), encoding="utf-8")
        altura = 2000 if vista == "drivers" else 1000
        subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
                        f"--user-data-dir={pasta}/perfil", f"--window-size=1320,{altura}",
                        f"--screenshot={destino}", f"{pagina.as_uri()}#{vista}"],
                       capture_output=True, timeout=60)
    if not destino.is_file():
        raise RuntimeError("o Edge não gerou a imagem")


def copiar_imagem(caminho):
    """Deixa o print na área de transferência, pronto para o Ctrl+V."""
    script = ("$ErrorActionPreference = 'Stop'; Add-Type -AssemblyName System.Windows.Forms, System.Drawing; "
              "$i = [System.Drawing.Image]::FromFile($env:INVENTARIO_PRINT); "
              "[System.Windows.Forms.Clipboard]::SetDataObject($i, $true, 10, 200); $i.Dispose()")
    resultado = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-STA", "-Command", script],
                               env=dict(os.environ, INVENTARIO_PRINT=str(caminho)), capture_output=True, timeout=30,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if resultado.returncode != 0:
        raise RuntimeError("não foi possível copiar o print")


def texto(inv, descricao):
    """Texto do relatório: o que a pessoa escreveu e os dados técnicos."""
    drivers, total = inv["drivers"], contar(inv["drivers"])
    linhas = ["### O que aconteceu", descricao.strip() or "(não descrito)", "", "### Print",
              "<!-- Clique aqui embaixo e aperte Ctrl+V para colar o print -->", "", "", "### Dados técnicos",
              f"- Programa: {__version__}",
              f"- Sistema: {inv['sistema']['sistema']} {inv['sistema']['versao']} ({inv['sistema']['build']}), {platform.machine()}",
              f"- Placa-mãe: {drivers.get('placa') or 'não identificada'}",
              f"- Consulta de drivers: {drivers['verificacao']} {drivers['mensagem']}".rstrip(),
              "- Contagem: " + ", ".join(f"{k} {v}" for k, v in total.items()), ""]
    for d in drivers["lista"]:
        if d["situacao"] != "ok":
            linhas.append(f"- [{d['situacao']}] {d['dispositivo']} | {d.get('codigo_hardware', '')} | "
                          f"{d['versao'] or '-'} {d['data']} > {d['versao_nova'] or '-'} {d['data_nova']} {d['detalhe'][:60]}".rstrip())
    ofertas = drivers.get("ofertas") or []
    if ofertas:
        linhas += ["", "Ofertas do Windows Update:"]
        linhas += [f"- {o['titulo']} | {o['modelo']} | {o['id']} | {o['data']}" for o in ofertas]
    return "\n".join(linhas)


def endereco_github(inv, descricao):
    """Página de novo relatório no GitHub, já preenchida. Corta as últimas linhas se ficar longa demais."""
    resumo = " ".join(descricao.split())[:60] or "problema no inventário"
    base = (f"https://github.com/{REPOSITORIO}/issues/new?labels=bug&title="
            + quote(f"[{__version__}] {resumo}") + "&body=")
    linhas = texto(inv, descricao[:1500]).split("\n")
    corpo = quote("\n".join(linhas))
    while len(base) + len(corpo) > LIMITE_URL and len(linhas) > 1:
        linhas.pop()
        corpo = quote("\n".join(linhas + ["(lista cortada)"]))
    return base + corpo

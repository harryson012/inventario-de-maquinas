"""Instala drivers pelo Windows Update, de dentro do programa.

O Windows só deixa um administrador instalar drivers. Então o programa abre uma segunda
cópia de si mesmo com permissão de administrador (o Windows pergunta antes), que faz a
instalação e vai anotando o andamento num arquivo para a tela acompanhar.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from .config import gravar_json, ler_json, pasta_dados

ARGUMENTO = "--instalar-drivers"
ARQUIVO = "drivers-estado.json"
CODIGO = re.compile(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.I)
CRITERIO = "IsInstalled=0 and IsHidden=0 and Type='Driver'"

SCRIPT = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
function Diz($o) {
  $j = ConvertTo-Json -InputObject $o -Compress
  [Console]::Out.WriteLine([regex]::Replace($j, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value }))
  [Console]::Out.Flush()
}
Diz @{ fase = 'ponto' }
$ponto = $false
try {
  Checkpoint-Computer -Description 'Antes de atualizar drivers (Inventario de Maquinas)' -RestorePointType DEVICE_DRIVER_INSTALL -WarningAction Stop
  $ponto = $true
} catch {}
Diz @{ fase = 'procurando'; ponto = $ponto }
$pedidos = $env:INV_IDS.Split(',')
$sessao = New-Object -ComObject Microsoft.Update.Session
$sessao.ClientApplicationID = 'Inventario de Maquinas'
$res = $sessao.CreateUpdateSearcher().Search($env:INV_CRITERIO)
$achados = @($res.Updates | Where-Object { $pedidos -contains $_.Identity.UpdateID })
$n = 0; $reiniciar = $false
foreach ($u in $achados) {
  $n++
  $base = @{ n = $n; total = $achados.Count; titulo = [string]$u.Title }
  try {
    Diz ($base + @{ fase = 'baixando' })
    if (-not $u.EulaAccepted) { $u.AcceptEula() }
    $lote = New-Object -ComObject Microsoft.Update.UpdateColl
    [void]$lote.Add($u)
    if (-not $u.IsDownloaded) {
      $d = $sessao.CreateUpdateDownloader(); $d.Updates = $lote
      $b = $d.Download()
      if ($b.ResultCode -ne 2) { throw ('o download falhou (0x{0:X8})' -f $b.GetUpdateResult(0).HResult) }
    }
    Diz ($base + @{ fase = 'instalando' })
    $i = $sessao.CreateUpdateInstaller(); $i.Updates = $lote
    $r = $i.Install()
    if ($r.RebootRequired) { $reiniciar = $true }
    if ($r.ResultCode -ne 2) { throw ('o Windows recusou a instalacao (0x{0:X8})' -f $r.GetUpdateResult(0).HResult) }
    Diz ($base + @{ fase = 'feito' })
  } catch { Diz ($base + @{ fase = 'falhou'; erro = [string]$_.Exception.Message }) }
}
Diz @{ fase = 'fim'; reiniciar = $reiniciar; achados = $achados.Count }
"""


def executar(codigos, anotar, criterio=CRITERIO):
    """Parte que roda como administrador. 'anotar' recebe o estado a cada passo."""
    codigos = [c for c in codigos if CODIGO.fullmatch(c)]
    if not codigos:
        raise ValueError("nenhum driver escolhido")
    estado = {"fase": "ponto", "ponto": None, "instalados": [], "falhas": [], "reiniciar": False, "erro": ""}
    anotar(estado)
    processo = subprocess.Popen(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", SCRIPT],
        env=dict(os.environ, INV_IDS=",".join(codigos), INV_CRITERIO=criterio),
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    ultima = ""
    for linha in processo.stdout:
        texto = linha.decode("utf-8", "replace").strip()
        try:
            passo = json.loads(texto)
        except ValueError:
            ultima = texto or ultima
            continue
        interpretar(estado, passo)
        anotar(estado)
    processo.wait()
    if estado["fase"] != "fim":
        estado.update(fase="fim", erro=ultima or "o Windows Update parou no meio")
        anotar(estado)
    return estado


def interpretar(estado, passo):
    """Soma um passo do script ao estado mostrado na tela."""
    fase = passo.get("fase")
    if "ponto" in passo:
        estado["ponto"] = passo["ponto"]
    if fase == "feito":
        estado["instalados"].append(passo["titulo"])
    elif fase == "falhou":
        estado["falhas"].append({"titulo": passo["titulo"], "erro": passo["erro"]})
    elif fase == "fim":
        estado["reiniciar"] = passo["reiniciar"]
        if not passo["achados"]:
            estado["erro"] = "O Windows Update não oferece mais esses drivers. Clique em Verificar de novo."
        estado["fase"] = "fim"
    else:
        estado.update(fase=fase, n=passo.get("n"), total=passo.get("total"), titulo=passo.get("titulo", ""))


def rodar_como_administrador(argumentos):
    """Chamado na cópia com permissão: --instalar-drivers <arquivo de estado> <códigos>."""
    arquivo, codigos = Path(argumentos[1]), argumentos[2].split(",")
    if arquivo.name != ARQUIVO or not arquivo.parent.is_dir():
        raise ValueError("arquivo de estado inválido")
    try:
        executar(codigos, lambda estado: gravar_json(arquivo, estado))
    except Exception as erro:
        gravar_json(arquivo, {"fase": "fim", "instalados": [], "falhas": [], "reiniciar": False, "erro": str(erro)})


def arquivo_estado():
    return pasta_dados() / ARQUIVO


def ler_estado():
    return ler_json(arquivo_estado())


def pedir(codigos):
    """Pede a permissão ao Windows, espera a instalação terminar e devolve o estado final."""
    if not (sys.platform == "win32" and getattr(sys, "frozen", False)):
        raise RuntimeError("a instalação de drivers só funciona no .exe do Windows")
    import ctypes
    from ctypes import wintypes

    class Pedido(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("fMask", wintypes.ULONG), ("hwnd", wintypes.HWND),
                    ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR), ("lpParameters", wintypes.LPCWSTR),
                    ("lpDirectory", wintypes.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE),
                    ("lpIDList", ctypes.c_void_p), ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY),
                    ("dwHotKey", wintypes.DWORD), ("hIcon", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]

    gravar_json(arquivo_estado(), {"fase": "permissao"})
    pedido = Pedido(cbSize=ctypes.sizeof(Pedido), fMask=0x40, lpVerb="runas", lpFile=sys.executable, nShow=0,
                    lpParameters=f'{ARGUMENTO} "{arquivo_estado()}" {",".join(codigos)}')
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    antes = os.environ.pop("_PYI_APPLICATION_HOME_DIR", None)
    os.environ["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    try:
        aceito = shell.ShellExecuteExW(ctypes.byref(pedido))
        erro = ctypes.get_last_error()
    finally:
        os.environ.pop("PYINSTALLER_RESET_ENVIRONMENT", None)
        if antes is not None:
            os.environ["_PYI_APPLICATION_HOME_DIR"] = antes
    if not aceito:
        raise RuntimeError("a permissão de administrador não foi dada" if erro == 1223
                           else f"o Windows não abriu o instalador (erro {erro})")
    nucleo = ctypes.WinDLL("kernel32")
    nucleo.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    nucleo.CloseHandle.argtypes = [wintypes.HANDLE]
    nucleo.WaitForSingleObject(pedido.hProcess, 0xFFFFFFFF)
    nucleo.CloseHandle(pedido.hProcess)
    estado = ler_estado()
    if estado.get("fase") != "fim":
        raise RuntimeError("a instalação foi interrompida")
    return estado

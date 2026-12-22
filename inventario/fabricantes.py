"""De onde vêm os drivers mais novos de cada fabricante.

Os fabricantes não têm uma forma comum de informar a última versão. O caminho confiável é a
ferramenta oficial de cada um, que examina o computador e instala o driver certo. Quando ela
está no catálogo da Microsoft (winget), o programa instala com um clique: o winget baixa do site
do fabricante e confere o arquivo. Quando não está, fica o link da página oficial.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote

# pacote: código no winget. atalho: palavras do atalho no Menu Iniciar, para abrir depois de instalar.
FERRAMENTAS = {
    "intel": {"nome": "Intel Driver & Support Assistant", "pacote": "Intel.IntelDriverAndSupportAssistant",
              "atalho": ("driver", "support assistant"), "site": "https://www.intel.com/content/www/us/en/support/detect.html"},
    "dell": {"nome": "Dell Command Update", "pacote": "Dell.CommandUpdate", "atalho": ("dell", "command", "update"),
             "site": "https://www.dell.com/support/drivers"},
    "lenovo": {"nome": "Lenovo System Update", "pacote": "Lenovo.SystemUpdate", "atalho": ("system update",),
               "site": "https://pcsupport.lenovo.com/"},
    "hp": {"nome": "HP Support Assistant", "pacote": "HP.SupportAssistant", "atalho": ("hp support assistant",),
           "site": "https://support.hp.com/br-pt/drivers"},
    "asus": {"nome": "ASUS Armoury Crate", "pacote": "Asus.ArmouryCrate", "atalho": ("armoury crate",),
             "site": "https://www.asus.com/br/support/download-center/"},
    "msi": {"nome": "MSI Center", "pacote": "MSI.MSICenter", "atalho": ("msi center",),
            "site": "https://www.msi.com/support/download"},
    "nvidia": {"nome": "Drivers NVIDIA", "site": "https://www.nvidia.com/drivers"},
    "amd": {"nome": "Drivers AMD", "site": "https://www.amd.com/en/support/download/drivers.html"},
    "realtek": {"nome": "Drivers de rede Realtek", "site": "https://www.realtek.com/Download/List?cate_id=584"},
    "gigabyte": {"nome": "Suporte Gigabyte", "site": "https://www.gigabyte.com/Support"},
    "asrock": {"nome": "Suporte ASRock", "site": "https://www.asrock.com/support/index.asp"},
    "acer": {"nome": "Drivers Acer", "site": "https://www.acer.com/br-pt/support/drivers-and-manuals"},
    "samsung": {"nome": "Suporte Samsung", "site": "https://www.samsung.com/br/support/"},
}
CODIGOS_PCI = {"8086": "intel", "10DE": "nvidia", "1002": "amd", "1022": "amd", "10EC": "realtek"}


def do_aparelho(driver):
    """Fabricante do componente, pelo código do hardware ou pelo nome do fornecedor do driver."""
    quem = _pelo_codigo(driver)
    # O link da Realtek é só de rede: o som vem do fabricante da placa-mãe.
    return "" if quem == "realtek" and driver["classe"].upper() != "NET" else quem


def _pelo_codigo(driver):
    codigo = driver.get("codigo_hardware", "").upper()
    achou = re.search(r"VEN_([0-9A-F]{4})", codigo)
    if achou and achou.group(1) in CODIGOS_PCI:
        return CODIGOS_PCI[achou.group(1)]
    if "VEN_INTC" in codigo:
        return "intel"
    nome = driver["fabricante"].lower()
    if nome.startswith("advanced micro devices"):
        return "amd"
    return next((f for f in FERRAMENTAS if nome.startswith(f)), "")


def sugerir(maquina, drivers):
    """Ferramentas que servem para este computador: a do fabricante dele e as dos componentes."""
    if maquina["tipo"] == "Máquina virtual":
        return []
    motivos = {}
    marca = (maquina["placa"] if maquina["fabricante"] == "Montado" else maquina["fabricante"]).lower()
    computador = next((f for f in FERRAMENTAS if marca.startswith(f)), "")
    if computador:
        motivos[computador] = [maquina["placa"] if maquina["fabricante"] == "Montado" else f"{maquina['fabricante']} {maquina['modelo']}"]
    for d in drivers["lista"]:
        quem = do_aparelho(d)
        if quem and quem != computador and (d["situacao"] != "ok" or d["classe"].upper() in ("DISPLAY", "NET", "BLUETOOTH")):
            aparelhos = motivos.setdefault(quem, [])
            if d["dispositivo"] not in aparelhos:
                aparelhos.append(d["dispositivo"])
    return [dict(FERRAMENTAS[f], id=f, aparelhos=a) for f, a in motivos.items()]


def catalogo_microsoft(codigo):
    """Busca do aparelho no Catálogo do Microsoft Update, pelo código do hardware."""
    curto = re.match(r"[^\\]+\\VEN_[^&\\]+&DEV_[^&\\]+|[^\\]+\\VID_[^&\\]+&PID_[^&\\]+", codigo, re.I)
    return "https://www.catalog.update.microsoft.com/Search.aspx?q=" + quote(curto.group(0) if curto else codigo)


# ---------- instalar pelo winget ----------

RESULTADOS = {
    0: "",
    0x8A15002B: "",  # já está na última versão
    0x8A150061: "",  # já está instalado
    0x8A150109: "Reinicie o computador para terminar.",
}
ERROS = {
    0x8A15010C: "a instalação foi cancelada",
    0x8A150014: "o pacote não foi encontrado no catálogo da Microsoft",
    0x8A15010B: "outra instalação está em andamento. Tente de novo em alguns minutos",
}


def achar_winget():
    padrao = Path(os.environ.get("LOCALAPPDATA", ""), "Microsoft/WindowsApps/winget.exe")
    return shutil.which("winget") or (str(padrao) if os.path.lexists(padrao) else None)


def instalar_ferramenta(qual):
    """Baixa do site do fabricante, confere e instala. Devolve um aviso, ou '' se está tudo pronto."""
    pacote = FERRAMENTAS.get(qual, {}).get("pacote")
    if not pacote:
        raise RuntimeError("esta ferramenta só pode ser baixada pelo site do fabricante")
    winget = achar_winget()
    if not winget:
        raise RuntimeError("este Windows não tem o winget (Instalador de Aplicativo). Use o botão do site do fabricante")
    processo = subprocess.run(
        [winget, "install", "--id", pacote, "--exact", "--source", "winget", "--silent", "--disable-interactivity",
         "--accept-package-agreements", "--accept-source-agreements"],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=1800,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    codigo = processo.returncode & 0xFFFFFFFF
    if codigo not in RESULTADOS:
        raise RuntimeError(ERROS.get(codigo, f"o instalador respondeu com o erro 0x{codigo:08X}"))
    return RESULTADOS[codigo]


def abrir_ferramenta(qual):
    """Abre pelo atalho do Menu Iniciar. Devolve False se não achou."""
    palavras = FERRAMENTAS.get(qual, {}).get("atalho")
    if not palavras or not hasattr(os, "startfile"):
        return False
    for raiz in (os.environ.get("ProgramData", ""), os.environ.get("APPDATA", "")):
        for atalho in Path(raiz, "Microsoft/Windows/Start Menu/Programs").rglob("*.lnk"):
            if all(p in atalho.stem.lower() for p in palavras):
                try:
                    os.startfile(atalho)
                    return True
                except OSError:
                    return False  # está instalado; a tela pede para abrir pelo Menu Iniciar
    return False

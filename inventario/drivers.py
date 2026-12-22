"""Verifica os drivers da máquina (só no Windows).

De onde vem cada resposta:
- desatualizado: o Windows Update tem um driver mais novo para o aparelho;
- problema: o Gerenciador de Dispositivos mostra erro (ou falta o driver);
- conferir: atualização de BIOS, ou oferta que não casou com nenhum aparelho ligado;
- antigo: driver de vídeo, rede, som etc. com mais de 3 anos. Não é erro, só
  vale conferir no site do fabricante, porque nem todos publicam no Windows Update.

O programa só avisa: ele não instala nem altera nenhum driver.
"""

import json
import platform
import re
import subprocess
from datetime import date

ANOS_DRIVER_ANTIGO = 3
# Só faz sentido cobrar idade destas classes. Chipset, por exemplo, usa datas antigas de propósito.
CLASSES_COM_IDADE = {"DISPLAY", "NET", "MEDIA", "BLUETOOTH", "HDC", "SCSIADAPTER"}

ORDEM = {"problema": 0, "desatualizado": 1, "conferir": 2, "antigo": 3, "ok": 4}

# Códigos de erro do Gerenciador de Dispositivos. 22 (desativado pelo usuário)
# e 45 (desconectado) não são defeito, por isso ficam de fora.
IGNORAR_CODIGOS = {0, 22, 45}
PROBLEMAS = {
    1: "Aparelho não configurado corretamente",
    3: "Driver corrompido ou falta de memória",
    10: "O aparelho não conseguiu iniciar",
    14: "Precisa reiniciar o computador",
    18: "Precisa reinstalar o driver",
    19: "Configuração do aparelho danificada no Registro",
    24: "Aparelho ausente, com defeito ou sem todos os drivers",
    28: "Sem driver instalado",
    31: "O Windows não conseguiu carregar o driver",
    37: "O driver falhou ao iniciar",
    39: "Driver corrompido ou ausente",
    43: "O aparelho informou defeito e foi parado pelo Windows",
    52: "Driver sem assinatura digital válida",
}

# Os scripts usam só aspas simples e devolvem JSON em ASCII (acentos viram \uXXXX),
# assim o resultado não depende do idioma nem da codificação do console.
_SAIDA_JSON = r"""
$j = ConvertTo-Json -InputObject $r -Depth 4 -Compress
[regex]::Replace($j, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value })
"""

SCRIPT_INSTALADOS = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$drv = @{}
foreach ($d in Get-CimInstance Win32_PnPSignedDriver) { if ($d.DeviceID) { $drv[$d.DeviceID] = $d } }
$lista = foreach ($e in Get-CimInstance Win32_PnPEntity) {
  $d = $drv[[string]$e.DeviceID]
  $data = ''
  if ($d -and $d.DriverDate) { $data = $d.DriverDate.ToUniversalTime().ToString('yyyy-MM-dd') }
  $nome = [string]$e.Name
  if (-not $nome -and $d) { $nome = [string]$d.DeviceName }
  @{
    nome = $nome
    classe = [string]$e.PNPClass
    fabricante = [string]$d.DriverProviderName
    versao = [string]$d.DriverVersion
    data = $data
    codigo = [int]$e.ConfigManagerErrorCode
    ids = ((@($e.HardwareID) + @($e.CompatibleID)) -join '|')
  }
}
$r = @{ itens = @($lista) }
""" + _SAIDA_JSON

SCRIPT_PLACA = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$b = Get-CimInstance Win32_BIOS; $p = Get-CimInstance Win32_BaseBoard | Select-Object -First 1
$c = Get-CimInstance Win32_ComputerSystem
$data = ''
if ($b.ReleaseDate) { $data = $b.ReleaseDate.ToUniversalTime().ToString('yyyy-MM-dd') }
$r = @{ itens = @(@{
  versao = [string]$b.SMBIOSBIOSVersion; data = $data; fabricante = [string]$b.Manufacturer
  placa = ([string]$p.Manufacturer + ' ' + [string]$p.Product).Trim()
  modelo = ([string]$c.Manufacturer + ' ' + [string]$c.Model).Trim()
}) }
""" + _SAIDA_JSON

SCRIPT_WINDOWS_UPDATE = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$busca = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher()
$res = $busca.Search('IsInstalled=0 and IsHidden=0 and Type=''Driver''')
if ($res.ResultCode -ne 2 -and $res.ResultCode -ne 3) { throw ('Windows Update respondeu ' + $res.ResultCode) }
$lista = foreach ($u in $res.Updates) {
  $data = ''
  if ($u.DriverVerDate) { $data = $u.DriverVerDate.ToString('yyyy-MM-dd') }
  @{
    titulo = [string]$u.Title
    modelo = [string]$u.DriverModel
    fabricante = [string]$u.DriverProvider
    classe = [string]$u.DriverClass
    data = $data
    id = [string]$u.DriverHardwareID
  }
}
$r = @{ itens = @($lista) }
""" + _SAIDA_JSON


def _powershell(script, limite_segundos):
    """Roda um script no PowerShell e devolve a lista 'itens' do JSON."""
    processo = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True, stdin=subprocess.DEVNULL, timeout=limite_segundos,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if processo.returncode != 0:
        erro = processo.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(erro.splitlines()[0] if erro else "o PowerShell falhou")
    itens = json.loads(processo.stdout.decode("ascii", "replace"))["itens"]
    return [i for i in itens or [] if i]


def versao_do_titulo(titulo):
    """'Intel - Display - 31.0.101.2111' vira '31.0.101.2111' (ou '' se não tiver)."""
    achados = re.findall(r"\d+(?:\.\d+){2,3}", titulo)
    return achados[-1] if achados else ""


def _data(texto):
    try:
        return date.fromisoformat(texto)
    except (TypeError, ValueError):
        return None


def _e_antigo(item, hoje):
    data = _data(item["data"])
    return (data is not None and data.year >= 2000
            and item["classe"].upper() in CLASSES_COM_IDADE
            and "microsoft" not in item["fabricante"].lower()
            and (hoje - data).days > ANOS_DRIVER_ANTIGO * 365)


def _sem_nome(item):
    """Aparelho sem nome: mostra o código do hardware, que serve para procurar o driver."""
    codigo = _texto_id(item)
    return f"Aparelho desconhecido ({codigo})" if codigo else "Aparelho desconhecido"


def _texto_id(item):
    return item["ids"].split("|")[0]


def _e_bios(item):
    """'Firmware do Sistema' no Gerenciador de Dispositivos, em qualquer idioma."""
    return "uefi\\cc_00010001" in item["ids"].lower().split("|")


def _registro(item, situacao, oferta=None, detalhe=""):
    return {
        "dispositivo": item["nome"] or _sem_nome(item),
        "codigo_hardware": _texto_id(item),
        "classe": item["classe"], "fabricante": item["fabricante"],
        "versao": item["versao"], "data": item["data"], "situacao": situacao,
        "versao_nova": versao_do_titulo(oferta["titulo"]) if oferta else "",
        "data_nova": oferta["data"] if oferta else "",
        "tem_atualizacao": bool(oferta) and situacao != "conferir",
        "detalhe": detalhe,
    }


def _ja_instalada(item, oferta):
    """A máquina já tem essa versão, ou uma mais nova que a oferecida?"""
    instalada, nova = _data(item["data"]), _data(oferta["data"])
    if instalada and nova and nova < instalada:
        return True
    return bool(item["versao"]) and item["versao"] == versao_do_titulo(oferta["titulo"])


def classificar(instalados, ofertas, hoje=None, bios=None):
    """Cruza os drivers instalados com as ofertas do Windows Update.

    Um aparelho tem vários códigos (do mais específico ao mais genérico) e pode
    receber uma oferta para cada um. Por isso todas são comparadas, não só a primeira.
    """
    hoje = hoje or date.today()
    lista, usadas = [], set()
    for item in instalados:
        if _e_bios(item) and bios and bios.get("versao"):
            # O driver do Windows aqui é genérico; o que interessa é a versão da BIOS.
            item = dict(item, versao=bios["versao"], data=bios["data"], fabricante=bios["fabricante"])
        ids = {i for i in item["ids"].lower().split("|") if i}
        nome = item["nome"].strip().lower()
        servem = [n for n, o in enumerate(ofertas)
                  if o["id"].lower() in ids or (nome and o["modelo"].strip().lower() == nome)]
        usadas.update(servem)
        novas = [ofertas[n] for n in servem if not _ja_instalada(item, ofertas[n])]
        oferta = max(novas, key=lambda o: o["data"], default=None)

        codigo = item["codigo"]
        if codigo not in IGNORAR_CODIGOS:
            detalhe = PROBLEMAS.get(codigo, f"Erro {codigo} no Gerenciador de Dispositivos")
            lista.append(_registro(item, "problema", oferta, detalhe))
        elif oferta and _e_bios(item):
            lista.append(_registro(item, "conferir", oferta, "Atualização de BIOS. Confirme a versão no site do "
                                   "fabricante da placa-mãe antes de instalar e não desligue o computador durante o processo."))
        elif oferta:
            lista.append(_registro(item, "desatualizado", oferta))
        elif item["versao"]:
            lista.append(_registro(item, "antigo" if _e_antigo(item, hoje) else "ok"))
        # Sem versão, sem oferta e sem erro: item interno do Windows, sem driver próprio.

    # Oferta sem aparelho correspondente: pode ser de algo desconectado. Não dá para
    # afirmar que está desatualizado, então fica só para conferir.
    for n, o in enumerate(ofertas):
        if n not in usadas:
            item = {"nome": o["modelo"] or o["titulo"], "classe": o["classe"], "fabricante": o["fabricante"],
                    "versao": "", "data": "", "ids": o["id"]}
            lista.append(_registro(item, "conferir", o, "O Windows Update oferece este driver, mas o programa "
                                   "não achou nesta máquina um aparelho ligado que corresponda a ele."))
    return sorted(lista, key=lambda d: (ORDEM[d["situacao"]], d["dispositivo"].lower()))


def coletar_drivers(consultar_internet=True):
    """Devolve {'verificacao', 'mensagem', 'lista'}.

    'verificacao' diz se deu para consultar o Windows Update: ok, falhou, pulada
    ou indisponivel. Sem isso, o relatório poderia dizer "tudo em dia" sem ter olhado.
    """
    if platform.system() != "Windows":
        return {"verificacao": "indisponivel", "lista": [],
                "mensagem": "A verificação de drivers só funciona no Windows."}
    try:
        instalados = _powershell(SCRIPT_INSTALADOS, 120)
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as erro:
        return {"verificacao": "falhou", "lista": [],
                "mensagem": f"Não foi possível ler os drivers instalados: {_motivo(erro)}"}

    try:
        bios = _powershell(SCRIPT_PLACA, 60)[0]
    except (OSError, RuntimeError, ValueError, LookupError, subprocess.TimeoutExpired):
        bios = {}  # só deixa de mostrar o modelo da placa-mãe

    ofertas, verificacao, mensagem = [], "ok", ""
    if not consultar_internet:
        verificacao, mensagem = "pulada", "O Windows Update não foi consultado (opção --sem-internet)."
    else:
        try:
            ofertas = _powershell(SCRIPT_WINDOWS_UPDATE, 300)
        except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as erro:
            verificacao = "falhou"
            mensagem = f"Não foi possível consultar o Windows Update: {_motivo(erro)}"
    return {"verificacao": verificacao, "mensagem": mensagem,
            "placa": bios.get("placa", ""), "modelo": bios.get("modelo", ""),
            "ofertas": ofertas, "lista": classificar(instalados, ofertas, bios=bios)}


def _motivo(erro):
    if isinstance(erro, subprocess.TimeoutExpired):
        return "demorou demais para responder"
    return str(erro)


def contar(drivers):
    """Quantos drivers há em cada situação."""
    total = dict.fromkeys(ORDEM, 0)
    for d in drivers["lista"]:
        total[d["situacao"]] += 1
    # Um aparelho com erro também pode ter atualização esperando.
    total["com_atualizacao"] = sum(d["tem_atualizacao"] for d in drivers["lista"])
    return total

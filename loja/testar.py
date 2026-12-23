"""Instala o pacote da loja num Windows de teste, usa de verdade e remove. Roda no GitHub Actions."""

import json
import os
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.environ.pop("PSModulePath", None)  # herdado do PowerShell 7, atrapalha o PowerShell do Windows
MSIX = RAIZ / "saida/InventarioDeMaquinas.msix"
SDK = Path((RAIZ / "build/sdk.txt").read_text(encoding="utf-8-sig").strip())
IDENTIDADE = json.loads((RAIZ / "loja/identidade.json").read_text(encoding="utf-8"))


def ps(comando):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "$ErrorActionPreference='Stop'; " + comando], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FALHOU: {comando[:90]}\n{r.stdout}\n{r.stderr}")
    return r.stdout.strip()


def ok(texto):
    print("OK", texto, flush=True)


def esperar(teste, segundos, oque):
    fim = time.monotonic() + segundos
    while time.monotonic() < fim:
        try:
            valor = teste()
            if valor:
                return valor
        except (OSError, ValueError, KeyError):
            pass
        time.sleep(0.5)
    erro = dados / "erro.log"
    raise SystemExit(f"FALHOU: {oque}\n{erro.read_text(encoding='utf-8') if erro.exists() else ''}")


def post(url, corpo=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(corpo or {}).encode()), timeout=90))


def rodando(nome="InventarioDeMaquinas.exe"):
    return nome in subprocess.run(["tasklist", "/fi", f"imagename eq {nome}"], capture_output=True, text=True).stdout


# Assinatura só para este teste; a de verdade é da loja
copia = RAIZ / "build/teste.msix"
copia.write_bytes(MSIX.read_bytes())
ps(f"$c = New-SelfSignedCertificate -Type Custom -Subject '{IDENTIDADE['editor']}' -KeyUsage DigitalSignature -CertStoreLocation Cert:\\CurrentUser\\My "
   "-TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}'); "
   f"Export-Certificate -Cert $c -FilePath '{RAIZ}\\build\\t.cer' | Out-Null; Import-Certificate -FilePath '{RAIZ}\\build\\t.cer' -CertStoreLocation Cert:\\LocalMachine\\TrustedPeople | Out-Null; "
   f"& '{SDK}\\signtool.exe' sign /fd SHA256 /sha1 $c.Thumbprint '{copia}'; if ($LASTEXITCODE) {{ exit 1 }}")
ps(f"Add-AppxPackage '{copia}'")
familia = ps(f"(Get-AppxPackage -Name '{IDENTIDADE['nome']}').PackageFamilyName")
dados = Path(os.environ["LOCALAPPDATA"], "Packages", familia, "LocalState")
ok("pacote instalado: " + familia)

try:
    subprocess.run(["explorer.exe", f"shell:AppsFolder\\{familia}!App"])
    url = esperar(lambda: json.loads((dados / "sessao.json").read_text(encoding="utf-8"))["endereco"], 60, "o programa não abriu")
    esperar(lambda: post(url + "coleta")["fase"] == "pronto", 330, "a coleta não terminou")
    html = urllib.request.urlopen(url).read().decode()
    assert "Crie a sua conta" in html and "id='v-ativos'" not in html  # nada aparece antes do login
    post(url + "criar", {"nome": "Harry", "usuario": "harry", "email": "harry@empresa.com.br", "senha": "teste-da-loja", "repetir": "teste-da-loja"})
    post(url + "entrar", {"usuario": "harry", "senha": "teste-da-loja", "lembrar": True})  # a janela fecha no meio do teste
    html = urllib.request.urlopen(url).read().decode()
    assert "id='v-ativos'" in html and "class='btn mini ferramenta'" not in html and 'id="b-atualizar" hidden' in html
    assert "ms-settings:startupapps" in html and "instalado pela Microsoft Store" in html and "id='distribuir'" not in html
    for acao in ("atualizar", "distribuir", "drivers-instalar", "ferramenta", "inicio", "instalar"):
        try:
            post(url + acao, {"codigos": ["x"], "id": "intel", "quando": "fundo"})
            raise SystemExit(f"FALHOU: {acao} deveria ser recusada")
        except urllib.error.HTTPError as erro:
            assert "Microsoft Store" in json.load(erro)["erro"], acao
    ok("abre, coleta e recusa o que a loja nao permite")

    inv = json.loads(next((dados / "relatorios").glob("*.json")).read_text(encoding="utf-8"))
    print({"verificacao": inv["drivers"]["verificacao"], "drivers": len(inv["drivers"]["lista"]), "programas": len(inv["programas"]), "modelo": inv["maquina"]["modelo"]})
    assert inv["drivers"]["verificacao"] == "ok" and inv["programas"]
    post(url + "print", {"vista": "drivers"})
    assert len(urllib.request.urlopen(url + "print.png").read()) > 20000
    equipe = RAIZ / "build/equipe"
    equipe.mkdir(exist_ok=True)
    post(url + "pasta", {"caminho": str(equipe)})
    gravados = list((equipe / "ativos").glob("pc-*.json"))
    assert len(gravados) == 1 and urllib.request.urlopen(url + "ativos.xlsx").read(2) == b"PK"
    ok("drivers, programas, print, pasta da equipe e planilha")

    subprocess.run(["taskkill", "/f", "/im", "msedge.exe"], capture_output=True)
    time.sleep(15)
    post(url + "config", {"relogio": "nao"})  # continuava aberto, ao lado do relógio
    esperar(lambda: not rodando(), 40, "continuou aberto com o relógio desligado")
    ok("fica ao lado do relogio, e fecha com a opcao desligada")

    antes = gravados[0].read_text(encoding="utf-8")
    time.sleep(1)
    ps(f"Invoke-CommandInDesktopPackage -PackageFamilyName '{familia}' -AppId App -Command (Join-Path (Get-AppxPackage -Name '{IDENTIDADE['nome']}').InstallLocation 'InventarioSegundoPlano.exe')")
    esperar(lambda: gravados[0].read_text(encoding="utf-8") != antes, 90, "o segundo plano não atualizou o ativo")
    assert json.loads((dados / "para-chamados.json").read_text(encoding="utf-8"))["maquinas"]
    ok("segundo plano")
finally:
    subprocess.run(["taskkill", "/f", "/im", "InventarioDeMaquinas.exe"], capture_output=True)
    ps(f"Get-AppxPackage -Name '{IDENTIDADE['nome']}' | Remove-AppxPackage")
assert gravados[0].is_file()
ok("removido, com a pasta da equipe intacta")

# Kit de certificação: os mesmos testes técnicos que a Microsoft roda
kit = Path(os.environ["ProgramFiles(x86)"], "Windows Kits/10/App Certification Kit/appcert.exe")
if kit.exists():
    relatorio = RAIZ / "build/certificacao.xml"
    relatorio.unlink(missing_ok=True)
    subprocess.run([str(kit), "reset"], capture_output=True)
    try:
        r = subprocess.run([str(kit), "test", "-appxpackagepath", str(copia), "-reportoutputpath", str(relatorio)], capture_output=True, text=True, timeout=1200)
        if relatorio.exists():
            import xml.etree.ElementTree as ET
            arvore = ET.parse(relatorio).getroot()
            print("CERTIFICACAO", arvore.get("OVERALL_RESULT"))
            for t in arvore.iter("TEST"):
                resultado = (t.findtext("RESULT") or "").strip()
                if resultado != "PASS":
                    print("CERT", resultado, t.get("NAME"), "| opcional:", t.get("OPTIONAL"), "|",
                          " / ".join(m.get("TEXT", "")[:200] for m in list(t.iter("MESSAGE"))[:4]).encode("ascii", "replace").decode())
        else:
            print("CERTIFICACAO sem relatorio", r.returncode, (r.stdout + r.stderr)[-400:])
    except subprocess.TimeoutExpired:
        print("CERTIFICACAO demorou demais")
else:
    print("CERTIFICACAO kit nao encontrado")

# Monta o pacote da Microsoft Store em saida/InventarioDeMaquinas.msix (Windows com o SDK instalado).
# A loja assina o pacote; não precisa de certificado.
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot
Set-Location $raiz
$pacote = Join-Path $raiz 'build/pacote'
Remove-Item $pacote, 'saida' -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force 'saida' | Out-Null

function Rodar { & $args[0] $args[1..($args.Count - 1)]; if ($LASTEXITCODE -ne 0) { throw "$($args[0]) falhou ($LASTEXITCODE)" } }

Rodar python ferramentas/dados_do_exe.py
Rodar pyinstaller --noconfirm --onedir --noconsole --icon docs/icone.ico --version-file dados_do_exe.txt --name InventarioDeMaquinas --distpath build/loja executavel.py
Copy-Item 'build/loja/InventarioDeMaquinas' $pacote -Recurse
Copy-Item (Join-Path $pacote 'InventarioDeMaquinas.exe') (Join-Path $pacote 'InventarioSegundoPlano.exe')
Copy-Item 'loja/imagens' (Join-Path $pacote 'imagens') -Recurse

$versao = [regex]::Match((Get-Content 'inventario/__init__.py' -Raw -Encoding utf8), '__version__ = "([\d.]+)"').Groups[1].Value
$manifesto = Get-Content 'loja/AppxManifest.modelo.xml' -Raw -Encoding utf8
(Get-Content 'loja/identidade.json' -Raw -Encoding utf8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object {
  $manifesto = $manifesto.Replace('{' + $_.Name + '}', [Security.SecurityElement]::Escape($_.Value))
}
$destino = Join-Path $pacote 'AppxManifest.xml'
[IO.File]::WriteAllText($destino, $manifesto.Replace('{versao}', $versao))

$sdk = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\10.*\x64\makeappx.exe" | Sort-Object { [version]$_.Directory.Parent.Name } | Select-Object -Last 1 | ForEach-Object DirectoryName
Rodar "$sdk\makepri.exe" createconfig /cf build/priconfig.xml /dq pt-BR /o | Out-Null
Rodar "$sdk\makepri.exe" new /pr $pacote /cf build/priconfig.xml /mn $destino /of "$pacote\resources.pri" /o | Out-Null
Rodar "$sdk\makeappx.exe" pack /d $pacote /p saida/InventarioDeMaquinas.msix /o | Out-Null
"PACOTE saida/InventarioDeMaquinas.msix, versao $versao.0, $([math]::Round((Get-Item saida/InventarioDeMaquinas.msix).Length / 1MB, 1)) MB"
$sdk | Set-Content build/sdk.txt

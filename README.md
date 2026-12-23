# Inventário de Máquinas

Script em Python que coleta as informações de um computador e gera relatórios em **JSON**, **CSV** e **HTML**, com alertas de driver desatualizado, disco cheio e pouca memória.

Nasceu da rotina de suporte de TI: antes de atender um chamado ou planejar uma troca de equipamento, o técnico precisa saber o que tem em cada máquina.

![Testes](https://github.com/harryson012/inventario-de-maquinas/actions/workflows/testes.yml/badge.svg)

![Esta máquina](docs/relatorio.png)

![Aba de drivers](docs/drivers.png)

![Aba de ativos](docs/ativos.png)

![Pedir ajuda](docs/ajuda.png)

![Painel das máquinas](docs/painel.png)

## O que ele coleta

| Parte | Informações |
|---|---|
| Sistema | nome da máquina, usuário, Windows/Linux, versão, desde quando está ligada |
| Hardware | processador, núcleos, memória RAM total e em uso |
| Discos | cada unidade, tamanho, espaço livre e % de uso |
| Saúde do disco | situação que o disco informa ao Windows: saudável, com desgaste ou com sinal de falha |
| Segurança | antivírus ligado ou desligado e data da última atualização do Windows |
| Histórico | memória, discos e programas que mudaram, e em quantos dias o disco enche |
| Rede | endereço IP de cada placa |
| Programas | programas instalados, versão e fabricante (lidos do Registro do Windows) |
| Drivers | versão instalada, versão nova no Windows Update, aparelhos com erro ou sem driver |

## Como a verificação de drivers funciona

| Situação | O que significa |
|---|---|
| Com problema | o Gerenciador de Dispositivos mostra erro no aparelho, ou falta o driver |
| Desatualizado | o Windows Update tem um driver mais novo para o aparelho |
| Conferir | atualização de BIOS, ou driver oferecido para um aparelho que não foi encontrado ligado |
| Antigo | driver de vídeo, som, rede ou armazenamento com mais de 3 anos, sem versão nova no Windows Update |
| Em dia | nenhum dos casos acima |

Dá para resolver por três caminhos, todos na aba Drivers:

- **Windows Update:** o botão **Baixar e instalar** instala dali mesmo. O Windows pede permissão de administrador, e o programa tenta criar um ponto de restauração antes. Atualizações de BIOS nunca entram nessa instalação.
- **Direto do fabricante:** instala com um clique, pelo [winget](https://learn.microsoft.com/windows/package-manager/winget/), a ferramenta oficial de Intel, Dell, Lenovo, HP, ASUS ou MSI, que acha o driver mais novo do computador. Para NVIDIA, AMD, Realtek, Gigabyte, ASRock e outros, abre a página oficial.
- **Catálogo da Microsoft:** para aparelhos sem driver, busca pelo código do hardware.

A consulta precisa de internet e pode levar alguns minutos. Se a consulta falhar, o relatório avisa em vez de dizer que está tudo em dia.

## Pedir ajuda

A pessoa escreve o que está acontecendo, cola um print com Ctrl+V e clica em **Enviar pedido**. O pedido vai para a pasta da equipe com o nome e os problemas do computador, e o [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) 1.6.0 ou mais novo transforma em chamado. A resposta aparece em **Seus pedidos** e num aviso ao lado do relógio.

Para funcionar entre computadores, todos precisam usar a mesma pasta em **Ajustes > Pasta da equipe**, inclusive o que tem o Sistema de Chamados. Quem acessa a pasta consegue ler os pedidos.

## Botões do programa

- **Atualizar:** procura a versão nova no GitHub, baixa, confere o arquivo, instala, fecha a janela antiga e reabre o programa. Instalado, ele também se atualiza sozinho quando a janela está fechada (dá para desligar em Ajustes).
- **Enviar relatório:** tira um print do inventário (não da área de trabalho), copia e abre uma [issue](https://github.com/harryson012/inventario-de-maquinas/issues) já preenchida. É só colar o print com Ctrl+V e criar. O texto e o print saem sem nome do computador, usuário e IP, porque as issues são públicas.

Num relatório salvo, os botões só explicam o que fazer.

## Contagem de ativos

A aba **Ativos** conta computadores, tablets e celulares por modelo e gera um relatório em Excel.

- **Computadores:** em **Ajustes > Pasta da equipe**, escolha uma pasta que todos acessem. Cada computador com o programa grava ali o seu modelo, número de série e hostname. O botão **Preparar para os outros computadores** deixa o instalador nessa pasta, já configurado.
- **Celulares e tablets:** o programa não roda neles. Cadastre à mão, importe uma planilha (.xlsx ou .csv com a coluna Modelo) ou ligue o aparelho por USB para ele aparecer na lista.
- **Garantia:** informe a data da compra e o prazo em meses. O que vence nos próximos 60 dias aparece em vermelho, e a máquina avisa na própria tela.
- **Entrega e devolução:** o botão **Entregas** registra quem recebeu o aparelho, quando e com quais acessórios, guarda o histórico e gera o termo em PDF para assinar. Confira o texto do termo com a sua empresa antes de usar.
- O número de série ou IMEI evita contar o mesmo aparelho duas vezes, mesmo que o computador mude de nome.

## Painel das máquinas

Junta todos os computadores numa página só, com modelo, sistema, memória, disco, drivers, segurança, alertas e último contato. Quem precisa de atenção aparece primeiro.

- **No programa:** aba **Ativos > Painel das máquinas**, com os computadores da pasta da equipe.
- **Pelo CSV:** `python -m inventario --painel relatorios/inventario.csv` cria o `painel.html` ao lado do arquivo. Vale a última linha de cada máquina.

## Sistema de chamados

O [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) 1.3.0 ou mais novo, no mesmo computador, lê sozinho a lista de máquinas com os problemas de cada uma: disco cheio ou falhando, pouca memória, drivers, antivírus desligado, Windows sem atualizar e tempo sem contato. Lá, um clique abre o chamado já preenchido.

Em **Ajustes > Sistema de chamados**, o botão **Enviar máquinas** manda os aparelhos da aba Ativos para o [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) (versão 1.2.0 ou mais nova), que passa a mostrar a máquina, os alertas e o número de série em cada chamado. O sistema de chamados não tem login e só atende o próprio computador, então os dois precisam estar no mesmo PC. A pasta da equipe garante que todas as máquinas vão juntas.

## Relatórios gerados

- `NOME-DA-MAQUINA.json`: tudo o que foi coletado, para usar em outros programas.
- `inventario.csv`: uma linha por máquina. Rode em várias máquinas apontando para a mesma pasta e abra no Excel para comparar.
- `NOME-DA-MAQUINA.html`: relatório com abas (Esta máquina, Drivers, Discos e Programas), alertas, busca, filtros e modo claro ou escuro. Veja um [exemplo](exemplos/relatorio-exemplo.html).

## Instalar (Windows)

Baixe o **InventarioDeMaquinas.exe** na [última versão](https://github.com/harryson012/inventario-de-maquinas/releases/latest), abra e clique em **Instalar**. Ele fica no Menu Iniciar, não precisa de administrador nem do Python, e pode ser removido em Configurações > Aplicativos. Também dá para só abrir, sem instalar.

Ao fechar a janela, o programa continua ao lado do relógio e mantém os dados do computador em dia. Um aviso do Windows lembra disso toda vez. Clique no ícone para abrir de novo. Para sair de vez, clique com o botão direito no ícone e em **Sair**. Em Ajustes dá para desligar.

Se o Windows mostrar "O Windows protegeu o computador", clique em **Mais informações** > **Executar assim mesmo** (acontece com programas novos sem assinatura digital paga).

Cada versão é publicada pelo GitHub Actions: na aba **Actions**, o fluxo **Publicar versão** roda os testes, gera o .exe com PyInstaller e cria a versão com o .exe anexado (veja `.github/workflows/release.yml`).

## Code signing policy

Free code signing provided by [SignPath.io](https://signpath.io), certificate by [SignPath Foundation](https://signpath.org).

Assinatura de código gratuita da SignPath.io, com certificado da SignPath Foundation. Ainda não está ativa: até a SignPath aprovar o projeto, o `InventarioDeMaquinas.exe` sai sem assinatura. Só o .exe gerado pelo GitHub Actions a partir deste repositório será assinado.

- **Committers and reviewers:** [harryson012](https://github.com/harryson012)
- **Approvers:** [harryson012](https://github.com/harryson012)

**Privacy:** this program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. It contacts Windows Update to compare drivers and GitHub to check for new versions of itself.

Detalhes em [CODE_SIGNING.md](CODE_SIGNING.md) e na [política de privacidade](PRIVACIDADE.md).

## Como usar pelo código

Precisa do Python 3.10 ou mais novo.

```bash
git clone https://github.com/harryson012/inventario-de-maquinas.git
cd inventario-de-maquinas
python -m venv .venv
.venv\Scripts\activate        # no Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m inventario
```

Opções:

```bash
python -m inventario --saida \\servidor\inventario    # salva numa pasta da rede
python -m inventario --formatos csv,html              # só alguns formatos
python -m inventario --abrir                          # abre o relatório no final
python -m inventario --sem-internet                   # não consulta o Windows Update (mais rápido)
```

## Testes

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

Os testes rodam sozinhos no GitHub Actions a cada envio, no Windows e no Linux.

## Como o código está organizado

```
inventario/
  coleta.py      lê as informações da máquina (psutil, platform, winreg)
  drivers.py     lê os drivers e consulta o Windows Update (PowerShell)
  instalar_drivers.py  instala drivers pelo Windows Update
  fabricantes.py       ferramentas e links oficiais dos fabricantes
  relatorio.py   transforma o inventário em JSON, CSV e HTML e calcula os alertas
  maquina.py     identifica fabricante, modelo, série e tipo do computador
  ativos.py      lista de ativos, contagem por modelo e planilhas
  painel.py      painel com todas as máquinas juntas
  chamados.py    envio para o Sistema de Chamados
  pedidos.py     pedidos de ajuda pela pasta da equipe
  termo.py       termo de entrega e de devolução em PDF
  saude.py       saúde do disco, antivírus e atualizações do Windows
  historico.py   o que mudou na máquina e o ritmo do disco
  telas.py       abertura, instalação, Ativos, Pedir ajuda e Ajustes
  instalar.py    instalação, atalhos, início com o Windows e remoção
  janelas.py     fecha a janela da versão anterior depois de atualizar
  config.py      preferências
  atualizar.py   procura e instala a versão nova do .exe
  enviar.py      print e relatório de problema
  servidor.py    liga os botões da página ao programa (só neste computador)
  visual.py      aparência do programa e do relatório (CSS, ícones e scripts)
  fonte.py       letra Public Sans
  __main__.py    linha de comando (python -m inventario)
executavel.py    ponto de entrada do .exe (PyInstaller)
tests/           testes com pytest
```

## Próximos passos

- [x] Coletar número de série e modelo (WMI no Windows)
- [x] Gerar um painel HTML juntando todas as máquinas do CSV
- [x] Enviar o inventário para a API do [sistema de chamados](https://github.com/harryson012/sistema-de-chamados)
- [ ] Publicar na Microsoft Store

## Tecnologias

Python · psutil · pytest · PyInstaller · GitHub Actions

## Licença

MIT. Política de assinatura de código: [CODE_SIGNING.md](CODE_SIGNING.md).

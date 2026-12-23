# Inventário de Máquinas

Script em Python que coleta as informações de um computador e gera relatórios em **JSON**, **CSV** e **HTML**, com alertas de driver desatualizado, disco cheio e pouca memória.

Nasceu da rotina de suporte de TI: antes de atender um chamado ou planejar uma troca de equipamento, o técnico precisa saber o que tem em cada máquina.

![Testes](https://github.com/harryson012/inventario-de-maquinas/actions/workflows/testes.yml/badge.svg)

![Tela de entrada](docs/entrar.png)

![Painel do relatório](docs/relatorio.png)

![Aba de drivers](docs/drivers.png)

![Aba de ativos](docs/ativos.png)

![Estoque](docs/estoque.png)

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
| Bateria | quanto o notebook ainda guarda da capacidade original e quantas cargas já teve |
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

A pessoa escreve o que está acontecendo, cola um print com Ctrl+V e clica em **Enviar pedido**, na aba **Pedir ajuda**, ou na tela da própria conta de cliente. O pedido vai para a pasta da equipe com o nome e os problemas do computador, e o [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) 1.6.0 ou mais novo transforma em chamado. A resposta aparece na mesma tela e num aviso ao lado do relógio.

Para funcionar entre computadores, todos precisam usar a mesma pasta em **Ajustes > Pasta da equipe**, inclusive o que tem o Sistema de Chamados. Quem acessa a pasta consegue ler os pedidos.

Depois de resolvido, a pessoa dá uma nota de 1 a 5 ou diz que não resolveu. Nesse caso o chamado reabre sozinho (Sistema de Chamados 1.9.0 ou mais novo).

## Login

O programa pede login antes de mostrar qualquer tela, a cada vez que a janela abre. Quem marca **Continuar conectado por 30 dias** entra direto naquele computador. A leitura da máquina, o ícone ao lado do relógio e a lista da equipe funcionam mesmo sem ninguém conectado.

| Conta | O que faz |
| --- | --- |
| **Cliente** | abre chamados, vê só os que abriu e reabre os dele. Cria a própria conta na tela de entrada |
| **Técnico** | vê todos os chamados, fecha, edita e reabre, e cuida das máquinas, do estoque e das licenças |
| **Administrador** | tudo, mais as contas, o e-mail dos códigos e a pasta da equipe |

A primeira conta criada é a do administrador, e quem cria conta depois é sempre cliente. O administrador muda o papel, desativa ou **exclui** uma conta em **Ajustes > Contas**. As contas ficam na pasta da equipe e valem em todos os computadores que usam a mesma pasta: crie a sua antes de distribuir o programa.

![A aba Chamados, com todos os chamados da equipe](docs/chamados.png)

![A tela de quem tem conta de cliente](docs/cliente.png)

A aba **Chamados** precisa do [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) 2.3.0 ou mais novo na mesma pasta da equipe. É ele que guarda e muda os chamados: se estiver fechado, o pedido espera na pasta até ele abrir.

### Código de senha por e-mail

A senha muda com um código de seis números, que chega no e-mail da conta e vale por 15 minutos. O administrador configura o envio em **Ajustes > E-mail dos códigos**, uma vez, num computador que fica ligado:

- **Gmail:** use uma [senha de app](https://myaccount.google.com/apppasswords), que exige a verificação em duas etapas. A senha normal da conta não funciona.
- **Microsoft 365:** a caixa precisa permitir SMTP autenticado, que a Microsoft está aposentando.
- **Outro:** o servidor de e-mail da empresa.

A senha desse e-mail é protegida pelo Windows e não sai daquele computador. Os outros deixam o pedido na pasta `recados`, e ele envia. Por isso ele precisa estar ligado, com o Inventário aberto ou ao lado do relógio. Enquanto não há e-mail configurado, a pessoa troca a senha digitando a atual, e um administrador pode definir uma senha provisória para quem esqueceu.

O login fecha as telas do programa, não a pasta. Quem consegue gravar na pasta da equipe pelo Windows ainda alcança os arquivos dela, inclusive o das contas (com as senhas embaralhadas) e o dos chamados. O cliente só vê os chamados dele dentro do programa, não na pasta. Dê acesso à pasta só a quem precisa.

## Programas da equipe

Em **Programas > Programas da equipe** aparecem todos os programas dos computadores, em quantos estão, as versões e quem tem cada um. Marque com **Não permitir** o que não deveria estar instalado: a tela e o Painel das máquinas passam a avisar. O programa só avisa, não desinstala.

## Estoque, manutenção e licenças

- **Estoque:** cadastre as peças com a quantidade da prateleira, o mínimo para avisar e o custo. Registre o que chegou, o que saiu e em qual máquina, ou acerte a contagem. A peça usada em um chamado sai sozinha (Sistema de Chamados 2.1.0 ou mais novo, com a mesma pasta da equipe).
- **Manutenção:** em **Ativos**, o botão **Manutenção** guarda o que foi feito em cada máquina e quanto custou.
- **Licenças:** quantas foram compradas, quantas estão em uso e quando vencem. O uso é contado pelos programas instalados nos computadores, ou à mão. Não escreva a chave do produto: quem acessa a pasta da equipe consegue ler.

O relatório em Excel leva as três listas.

## O que ocupa espaço

Em **Discos**, **Medir agora** mostra o tamanho das pastas da pessoa, dos programas e do Windows, e os maiores arquivos. **Apagar temporários** remove só arquivos da pasta temporária dessa pessoa parados há mais de uma semana. A lixeira tem botão próprio, com confirmação.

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
- **Quando trocar:** soma idade, memória, disco, bateria, chamados e gasto com conserto em 12 meses, e mostra os motivos. O gasto só pesa se o **Valor pago** estiver preenchido em Editar: conta 1 ponto a partir de 30% e 2 a partir de 50%. A idade vem da data da compra, então vale preencher. É uma sugestão: os pontos estão em `inventario/troca.py`.
- **Etiquetas com QR Code:** PDF em folha A4, 24 por folha, ou uma só pelo botão **Etiqueta** em Editar. O código tem nome, modelo, série e patrimônio em texto, sem o nome da pessoa.
- O número de série ou IMEI evita contar o mesmo aparelho duas vezes, mesmo que o computador mude de nome.

## Painel das máquinas

Junta todos os computadores numa página só, com modelo, sistema, memória, disco, drivers, segurança, alertas e último contato. Quem precisa de atenção aparece primeiro.

- **No programa:** aba **Ativos > Painel das máquinas**, com os computadores da pasta da equipe.
- **Pelo CSV:** `python -m inventario --painel relatorios/inventario.csv` cria o `painel.html` ao lado do arquivo. Vale a última linha de cada máquina.

## Sistema de chamados

O [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) 1.3.0 ou mais novo, no mesmo computador, lê sozinho a lista de máquinas com os problemas de cada uma: disco cheio ou falhando, pouca memória, drivers, antivírus desligado, Windows sem atualizar e tempo sem contato. Lá, um clique abre o chamado já preenchido.

Em **Ajustes > Sistema de chamados**, o botão **Enviar máquinas** manda os aparelhos da aba Ativos para o [Sistema de Chamados](https://github.com/harryson012/sistema-de-chamados) (versão 1.2.0 ou mais nova), que passa a mostrar a máquina, os alertas e o número de série em cada chamado. O envio direto só funciona com os dois no mesmo PC. A pasta da equipe garante que todas as máquinas vão juntas.

## Relatórios gerados

- `NOME-DA-MAQUINA.json`: tudo o que foi coletado, para usar em outros programas.
- `inventario.csv`: uma linha por máquina. Rode em várias máquinas apontando para a mesma pasta e abra no Excel para comparar.
- `NOME-DA-MAQUINA.html`: relatório com abas (Painel, Drivers, Discos e Programas), alertas, busca, filtros e modo claro ou escuro. Veja um [exemplo](exemplos/relatorio-exemplo.html).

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
  fila.py        todos os chamados, para o técnico
  recados.py     um computador pede e o outro faz, pela pasta da equipe
  correio.py     envio de e-mail
  senhas.py      código de senha por e-mail
  termo.py       termo de entrega e de devolução em PDF
  saude.py       saúde do disco, antivírus e atualizações do Windows
  historico.py   o que mudou na máquina e o ritmo do disco
  contas.py      login: senhas, sessões e papéis
  programas.py   programas de todos os computadores
  bateria.py     capacidade da bateria
  troca.py       quando trocar cada computador
  estoque.py     peças, movimentos e gasto por máquina
  licencas.py    licenças: compradas, em uso e vencimento
  telas_entrar.py  telas de entrada e do cliente
  telas_chamados.py  tela Chamados
  telas_estoque.py  telas de Estoque e Licenças
  etiqueta.py    etiquetas com QR Code
  espaco.py      o que ocupa o disco e a limpeza dos temporários
  telas.py       abertura, instalação, Ativos, Pedir ajuda e Ajustes
  instalar.py    instalação, atalhos, início com o Windows e remoção
  janelas.py     fecha a janela da versão anterior depois de atualizar
  config.py      preferências
  atualizar.py   procura e instala a versão nova do .exe
  enviar.py      print e relatório de problema
  servidor.py    liga os botões da página ao programa (só neste computador)
  visual.py      ícones e scripts da página
  estilo.py      sistema visual (guia em docs/DESIGN.md)
  fonte.py       letra dos títulos, embutida para o relatório salvo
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

Python · psutil · segno · pytest · PyInstaller · GitHub Actions

## Licença

MIT. A letra Bricolage Grotesque, que vai junto com o programa, usa a licença SIL Open Font License (`docs/LICENCA-Bricolage-Grotesque.txt`). Política de assinatura de código: [CODE_SIGNING.md](CODE_SIGNING.md).

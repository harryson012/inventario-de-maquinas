# Inventário de Máquinas

Script em Python que coleta as informações de um computador e gera relatórios em **JSON**, **CSV** e **HTML**, com alertas de disco cheio e pouca memória.

Nasceu da rotina de suporte de TI: antes de atender um chamado ou planejar uma troca de equipamento, o técnico precisa saber o que tem em cada máquina.

![Testes](https://github.com/harryson012/inventario-de-maquinas/actions/workflows/testes.yml/badge.svg)

![Relatório gerado pelo programa](docs/relatorio.png)

## O que ele coleta

| Parte | Informações |
|---|---|
| Sistema | nome da máquina, usuário, Windows/Linux, versão, desde quando está ligada |
| Hardware | processador, núcleos, memória RAM total e em uso |
| Discos | cada unidade, tamanho, espaço livre e % de uso |
| Rede | endereço IP de cada placa |
| Programas | programas instalados, versão e fabricante (lidos do Registro do Windows) |

## Relatórios gerados

- `NOME-DA-MAQUINA.json`: tudo o que foi coletado, para usar em outros programas.
- `inventario.csv`: uma linha por máquina. Rode em várias máquinas apontando para a mesma pasta e abra no Excel para comparar.
- `NOME-DA-MAQUINA.html`: relatório para abrir no navegador, com alertas no topo, cartões de resumo, barras de uso dos discos (verde, laranja e vermelho), busca na lista de programas e tema escuro automático. Veja um [exemplo](exemplos/relatorio-exemplo.html).

## Baixar o programa (Windows)

Baixe o **InventarioDeMaquinas.exe** na [última versão](https://github.com/harryson012/inventario-de-maquinas/releases/latest) e dê dois cliques. Ele cria a pasta `relatorios` ao lado do programa e abre o relatório no navegador. Não precisa instalar o Python.

Se o Windows mostrar "O Windows protegeu o computador", clique em **Mais informações** > **Executar assim mesmo** (acontece com programas novos sem assinatura digital paga).

Cada versão é publicada pelo GitHub Actions: na aba **Actions**, o fluxo **Publicar versão** roda os testes, gera o .exe com PyInstaller e cria a versão com o .exe anexado (veja `.github/workflows/release.yml`).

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
python -m inventario --abrir                          # abre o relatório no navegador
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
  relatorio.py   transforma o inventário em JSON, CSV e HTML e calcula os alertas
  __main__.py    linha de comando (python -m inventario)
executavel.py    ponto de entrada do .exe (PyInstaller)
tests/           testes com pytest
```

## Próximos passos

- [ ] Coletar número de série e modelo (WMI no Windows)
- [ ] Gerar um painel HTML juntando todas as máquinas do CSV
- [ ] Enviar o inventário para a API do [sistema de chamados](https://github.com/harryson012/sistema-de-chamados)

## Tecnologias

Python · psutil · pytest · PyInstaller · GitHub Actions

## Licença

MIT

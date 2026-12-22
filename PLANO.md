# Plano: Inventário de Máquinas

Pensado para os seus blocos de 1h30 (15h15 às 16h45). Cada etapa termina com um commit.
O código inicial já cobre as etapas 1 a 4; nelas o trabalho é ler, entender, rodar e subir.

| # | Etapa | O que fazer | Commit sugerido |
|---|---|---|---|
| 1 | Preparar | Instalar Python e Git, criar o repositório no GitHub, clonar e copiar os arquivos | `Primeira versão do inventário` |
| 2 | Entender a coleta | Ler `coleta.py` função por função e rodar `python -m inventario` no seu PC | `Ajusta textos da coleta` |
| 3 | Entender os relatórios | Abrir o HTML e o CSV gerados; ler `relatorio.py` | `Ajusta relatório HTML` |
| 4 | Testes | Rodar `pytest`, quebrar um teste de propósito e consertar; ver o Actions ficar verde | `Confere testes no Actions` |
| 5 | Número de série | Adicionar modelo e número de série com `wmic` ou o pacote `wmi` | `Coleta modelo e número de série` |
| 6 | Painel geral | Script que lê o `inventario.csv` e gera um HTML com todas as máquinas | `Painel com todas as máquinas` |
| 7 | Capricho final | Tirar print do relatório para o README e fixar o repositório no perfil | `Print do relatório no README` |

Dica para entrevista: depois da etapa 4, tente explicar em voz alta o que cada função faz. É isso que o recrutador vai perguntar.

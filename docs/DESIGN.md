# Sistema visual: a máquina montada

O Inventário olha **para dentro de um aparelho**. A marca é uma peça de montar, e a tela leva isso a sério.

## Ideias que não mudam

- **A pilha.** O computador aparece montado, uma peça por componente. Amarela está bem, laranja pede atenção, vermelha tem problema, cinza não foi lida. Os números são os da leitura.
- **Aviso com solução ao lado.** Cada ponto de atenção traz o botão que resolve aquilo.
- **A placa.** O menu é uma placa amarela solta, com pinos. O que é desta máquina vem separado do que é da equipe de TI.
- **Sem cartão para tudo.** Lista é linha, ficha é folha única dividida por fios, número é número grande.

## Uma peça para cada pergunta

| Tela | O que a peça mostra |
|---|---|
| Painel | um componente do computador |
| Discos | 1% do espaço, em paredes de 100 |
| Ativos | um aparelho, e a forma diz o tipo. Na torre, um ponto para trocar |
| Estoque | uma peça da prateleira. As vazias são as que faltam para o mínimo |
| Licenças | uma licença: cheia em uso, vazia livre, vermelha a que falta comprar |
| Pedir ajuda | um passo do pedido: enviado, recebido, em atendimento, resolvido |
| Painel das máquinas | um computador da equipe, vermelho se tem alerta |

Ajustes não usa peça: são duas folhas, a do computador e a da equipe.

## A porta

O formulário fica à esquerda, liso. À direita, um monitor se monta peça por peça, de baixo para cima. O vidro saiu do login: nada do inventário é enviado para a tela antes de a pessoa entrar.

## Sinais (`inventario/estilo.py`, bloco SINAIS)

| Grupo | Valores |
|---|---|
| Marca | `--cor` (vermelho), `--barra` (amarelo). As outras seis cores trocam só estas duas |
| Superfícies | `--fundo`, `--superficie`, `--superficie-2`, `--linha` |
| Situação | `--barra` bem, `--laranja` atenção, `--vermelho` problema, `--neutro` não lido, `--verde` em listas e barras |
| Letra | Bricolage Grotesque nos títulos e números, Segoe UI no texto |
| Espaço | `--e1` 4, `--e2` 8, `--e3` 12, `--e4` 18, `--e5` 28, `--e6` 44 |

## Vidro

Aparece quando a placa compacta se abre por cima do conteúdo, e no celular.

## Movimento

As coisas **caem e encaixam**, na vertical, com um pequeno tranco. Botão é peça que afunda.

| Onde | Tempo |
|---|---|
| Toque em botão | 90 ms |
| Menu | 220 ms |
| Peça vermelha da aba | 360 ms: solta, anda por fora, encaixa |
| Troca de aba | 280 ms |
| Peças da pilha | 360 ms, 40 ms entre uma e outra, de baixo para cima |
| Parede do disco | 360 ms cada peça, por fileira, de baixo para cima |
| Curva do disco | 800 ms |
| Janelas | 260 ms |

`prefers-reduced-motion` desliga tudo.

## Larguras

Até 1180 o menu começa compacto. Até 1000 a pilha e os avisos ficam um embaixo do outro. Até 760 a placa vai para baixo.

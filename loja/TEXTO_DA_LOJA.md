# Textos para a página da Microsoft Store

**Nome:** Inventário de Máquinas

**Categoria:** Utilitários e ferramentas

**Preço:** gratuito

**Política de privacidade:** https://github.com/harryson012/inventario-de-maquinas/blob/main/PRIVACIDADE.md

**Site:** https://github.com/harryson012/inventario-de-maquinas

**Contato de suporte:** https://github.com/harryson012/inventario-de-maquinas/issues

## Descrição

O Inventário de Máquinas usa o Microsoft Edge, que já vem no Windows, para mostrar a janela do programa.

Saiba o que tem em cada computador da equipe e quantos aparelhos de cada modelo existem.

O programa lê o computador onde está instalado e mostra modelo, número de série, processador, memória, discos, rede, programas e drivers. Na aba Drivers, ele avisa quais aparelhos estão com erro, quais estão sem driver e quais têm versão mais nova no Windows Update, com o caminho para atualizar. Também mostra a saúde do disco, se o antivírus está ligado, há quanto tempo o Windows não atualiza e o que mudou na máquina.

Com o botão Pedir ajuda, a pessoa descreve o problema e cola um print. O pedido fica na pasta da equipe, para quem atende com o Sistema de Chamados.

Na aba Ativos, ele conta computadores, tablets e celulares por modelo. Escolha uma pasta que todos acessem, na rede ou no OneDrive, e cada computador com o programa entra na lista sozinho. Celulares e tablets entram por cadastro, por planilha ou ligados pelo cabo USB. O número de série evita contar o mesmo aparelho duas vezes.

O programa não instala drivers: ele mostra o que falta e abre a página certa do Windows ou do fabricante. Os dados ficam no seu computador e, se você escolher, na pasta da sua equipe.

## Recursos

- Ficha do computador: modelo, número de série, processador, memória e discos
- Verificação de drivers desatualizados, com erro ou ausentes
- Saúde do disco, antivírus e atualizações do Windows
- Garantia de cada aparelho, com aviso antes de vencer
- Pedido de ajuda para a equipe, com print
- Login antes de abrir, com pedido de ajuda para quem não tem conta
- Programas de todos os computadores, com aviso dos não permitidos
- O que ocupa espaço no disco e limpeza dos temporários
- Saúde da bateria e sugestão de quando trocar cada computador
- Etiquetas com QR Code
- Contagem de computadores, tablets e celulares por modelo
- Lista única da equipe numa pasta compartilhada
- Importação de planilha e relatório em Excel
- Sete cores e modo claro ou escuro

## Termos de busca

inventário, ativos, patrimônio, TI, drivers, computadores, suporte

## Justificativa do runFullTrust (Opções de envio)

This is a packaged desktop (Win32) app written in Python. It needs full trust to read hardware information through WMI, the list of installed drivers and programs, and available driver updates through the Windows Update Agent API (search only). It never requests elevation, does not install drivers or other software, and does not change system settings.

## Observações para a certificação

No online account or special hardware is needed. The Ativos and Ajustes tabs ask to create a local administrator account on first use (any name and password with 8 or more characters); it is stored only on the device. The app opens a local page (127.0.0.1) in a Microsoft Edge app window and stays in the notification area when that window is closed (right-click the icon > Sair to exit). The driver check needs internet access and may take a few minutes; the other tabs work meanwhile. The team folder in Ajustes (Settings) is optional: any existing local folder can be used to test it.

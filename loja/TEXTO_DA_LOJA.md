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

O programa lê o computador onde está instalado e mostra modelo, número de série, processador, memória, discos, rede, programas e drivers. Na aba Drivers, ele avisa quais aparelhos estão com erro, quais estão sem driver e quais têm versão mais nova no Windows Update, com o caminho para atualizar.

Na aba Ativos, ele conta computadores, tablets e celulares por modelo. Escolha uma pasta que todos acessem, na rede ou no OneDrive, e cada computador com o programa entra na lista sozinho. Celulares e tablets entram por cadastro, por planilha ou ligados pelo cabo USB. O número de série evita contar o mesmo aparelho duas vezes.

O programa não instala drivers: ele mostra o que falta e abre a página certa do Windows ou do fabricante. Os dados ficam no seu computador e, se você escolher, na pasta da sua equipe.

## Recursos

- Ficha do computador: modelo, número de série, processador, memória e discos
- Verificação de drivers desatualizados, com erro ou ausentes
- Contagem de computadores, tablets e celulares por modelo
- Lista única da equipe numa pasta compartilhada
- Importação de planilha e relatório em Excel
- Sete cores e modo claro ou escuro

## Termos de busca

inventário, ativos, patrimônio, TI, drivers, computadores, suporte

## Justificativa do runFullTrust (Opções de envio)

This is a packaged desktop (Win32) app written in Python. It needs full trust to read hardware information through WMI, the list of installed drivers and programs, and available driver updates through the Windows Update Agent API (search only). It never requests elevation, does not install drivers or other software, and does not change system settings.

## Observações para a certificação

No account or special hardware is needed. The app opens a local page (127.0.0.1) in a Microsoft Edge app window and exits when that window is closed. The driver check needs internet access and may take a few minutes; the other tabs work meanwhile. The team folder in Ajustes (Settings) is optional: any existing local folder can be used to test it.

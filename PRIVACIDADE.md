# Política de privacidade do Inventário de Máquinas

Última atualização: 22 de dezembro de 2026.

O Inventário de Máquinas não envia dados para o autor nem para servidores do projeto. Não há anúncio nem coleta de estatísticas. O login usa contas criadas pela própria equipe, que ficam só na pasta dela.

## O que o programa lê

Nome do computador (hostname), usuário do Windows, versão do Windows, fabricante, modelo e número de série, processador, memória, discos, endereços IP, drivers, lista de programas instalados, situação dos discos, nome e situação do antivírus, data da última atualização do Windows e capacidade da bateria. Quando a pessoa clica em Medir agora, na aba Discos, lê o nome e o tamanho dos arquivos dela para mostrar os maiores; isso fica só na tela. Guarda, só neste computador, o que mudou entre uma leitura e outra: memória, discos e programas. Também guarda o que a pessoa cadastra na lista de ativos, como responsável, setor, histórico de entregas, patrimônio e número de série ou IMEI de celulares e tablets.

## Onde os dados ficam

- **Neste computador**, na pasta de dados do programa.
- **Na pasta da equipe**, só se a pessoa escolher uma em Ajustes. Vão para ela a lista de ativos e, de cada computador, o nome, o usuário, o tipo, o modelo, o número de série, a versão do Windows, o processador, a memória, o espaço em disco, a capacidade da bateria, a lista de programas instalados com a versão, a contagem de drivers com problema ou para atualizar, e se há disco falhando, antivírus desligado ou Windows sem atualizar. Quem tem acesso à pasta vê esses dados. O dono da pasta decide quem acessa e por quanto tempo guarda.
- **Contas de login**, na pasta da equipe, com uma cópia em cada computador para entrar quando a rede cai: nome, e-mail, setor, usuário e papel. Senhas e códigos são guardados embaralhados e não dá para ler de volta.
- **Estoque, manutenção e licenças**, só o que a equipe de TI escrever: peças, valores, serviços, datas e o nome de quem registrou. Ficam na pasta da equipe, ou neste computador se nenhuma foi escolhida. Não escreva chaves de produto.
- **Num pedido de ajuda**, só quando a pessoa clica em Enviar pedido ou Abrir chamado. Vão para a pasta da equipe o nome, o setor, o texto e o print que ela escolheu, com o nome do computador. Quem tem acesso à pasta vê o pedido. A nota e o comentário sobre o atendimento vão para o mesmo lugar. Sem pasta da equipe, ele fica neste computador.
- **Lista de chamados**, deixada na pasta da equipe pelo Sistema de Chamados 2.3.0 ou mais novo. O programa só mostra todos ao técnico e ao administrador, mas quem abre a pasta pelo Windows consegue ler.
- **E-mail que envia os códigos**, só no computador onde o administrador configurou. A senha dele é protegida pelo Windows.
- **No Sistema de Chamados**, só se a pessoa clicar em Enviar máquinas ou ligar o envio automático em Ajustes. Vão os aparelhos da lista de ativos, com os mesmos dados da pasta da equipe, para o endereço que a pessoa informou.

## Quando o programa usa a internet

- **Windows Update:** para saber se há driver mais novo. Vale a política de privacidade da Microsoft.
- **GitHub:** para procurar versão nova do programa. A versão da Microsoft Store não faz essa consulta.
- **Servidor de e-mail:** só se o administrador configurar um. Para trocar a senha, o programa envia por ele o nome da pessoa e o código para o e-mail da conta. Vale a política de privacidade do serviço escolhido.
- **Sites dos fabricantes:** só quando a pessoa clica num link ou num botão de instalar.
- **Relatório de problema:** só quando a pessoa clica em Enviar relatório e confirma na página do GitHub. O relatório é público. Ele leva a descrição escrita pela pessoa, a versão do Windows, a placa-mãe e os drivers pendentes. O nome do computador, o usuário, o IP e o número de série não vão.

## Como apagar

O administrador exclui uma conta em **Ajustes > Contas**. Apague um ativo da pasta da equipe removendo o arquivo dele na pasta `ativos`. Os dados deste computador ficam na pasta aberta por **Ajustes > Abrir a pasta dos relatórios** e na pasta acima dela. Na versão da Microsoft Store, desinstalar o programa apaga os dados deste computador.

## Contato

[github.com/harryson012/inventario-de-maquinas/issues](https://github.com/harryson012/inventario-de-maquinas/issues)

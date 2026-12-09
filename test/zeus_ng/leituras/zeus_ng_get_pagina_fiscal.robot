*** Settings ***
Resource    ../../../resources/app.resource
Resource    ../../../resources/dispositivos.resource
Resource    ../../../resources/comandos.resource

Test Setup       Iniciar Olimpo NG
Test Teardown    Encerrar Olimpo NG

*** Test Cases ***
Deve Ler Pagina Fiscal No Zeus NG
    Selecionar Dispositivo    ${DEVICE_ZEUS_NG}
    Selecionar Aba            Leituras
    Selecionar Comando        Página Fiscal
    Clicar Executar
    Validar Leitura Concluida
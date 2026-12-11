*** Settings ***
Resource    ../../../resources/app.resource
Resource    ../../../resources/dispositivos.resource
Resource    ../../../resources/comandos.resource

Test Setup       Iniciar Olimpo NG
Test Teardown    Encerrar Olimpo NG

*** Test Cases ***
Deve Ler Parâmetros Atuais No Zeus THS
    Selecionar Dispositivo    ${DEVICE_ZEUS_THS}
    Selecionar Aba            Leituras
    Selecionar Comando        Parâmetros Atuais
    Clicar Executar
    Validar Leitura Concluida
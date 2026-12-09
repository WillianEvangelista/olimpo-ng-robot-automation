*** Settings ***
Resource    ../../../resources/app.resource
Resource    ../../../resources/dispositivos.resource
Resource    ../../../resources/comandos.resource

Test Setup       Iniciar Olimpo NG
Test Teardown    Encerrar Olimpo NG

*** Test Cases ***
Deve Ler Memória de massa No Zeus NG
    Selecionar Dispositivo    ${DEVICE_ZEUS_NG}
    Selecionar Aba            Leituras
    Selecionar Comando        Parâmetros Gerais
    Clicar Executar
    Validar Leitura Concluida
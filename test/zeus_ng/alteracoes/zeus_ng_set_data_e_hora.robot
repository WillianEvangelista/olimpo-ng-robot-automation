*** Settings ***
Resource    ../../../resources/app.resource
Resource    ../../../resources/dispositivos.resource
Resource    ../../../resources/comandos.resource

Test Setup       Iniciar Olimpo NG
Test Teardown    Encerrar Olimpo NG

*** Test Cases ***
Deve Escrever Data e Hora no Zeus NG
    Selecionar Dispositivo    ${DEVICE_ZEUS_NG}
    Selecionar Aba            Alterações
    Selecionar Comando        Data e Hora
    Expandir Painel           Data e Hora
    Clicar Executar
    Sleep    time_=10s
    Validar Leitura Concluida
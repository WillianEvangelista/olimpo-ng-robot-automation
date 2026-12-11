*** Settings ***
Resource    ../../../resources/app.resource
Resource    ../../../resources/dispositivos.resource
Resource    ../../../resources/comandos.resource

Test Setup       Iniciar Olimpo NG
Test Teardown    Encerrar Olimpo NG

*** Test Cases ***
Deve Ler Memória de massa Atual No Zeus THS
    Selecionar Dispositivo    ${DEVICE_ZEUS_THS}
    Selecionar Aba            Leituras
    Selecionar Comando        Memória de Massa Atual 
    Clicar Executar
    Sleep                     60s
    Capturar Evidencia        leitura_em_andamento_60s
    # Validar Leitura Concluida
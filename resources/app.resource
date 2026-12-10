*** Settings ***
Library    OlimpoCDP.py
Library    Process
Resource   ../config/bancada.resource

*** Keywords ***
Garantir Olimpo NG Aberto
    ${conectado}=    Run Keyword And Return Status    Verificar Conexao CDP
    IF    not ${conectado}
        Iniciar Olimpo NG
    END

Iniciar Olimpo NG
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    OlimpoNG.exe    shell=True
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    EletraGRPC.exe    shell=True
    Start Process    ${APP_PATH}    --remote-debugging-port\=9222
    Conectar Olimpo CDP    porta=9222    timeout=25
    Aguardar Texto    Selecione um dispositivo    timeout=20

Finalizar Teste Olimpo NG
    Run Keyword If Test Failed    Capturar Evidencia    ${TEST NAME}_FAIL
    IF    '${TEST STATUS}' == 'FAIL'
        Encerrar Olimpo NG
    END

Encerrar Olimpo NG
    Fechar Olimpo CDP
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    OlimpoNG.exe    shell=True
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    EletraGRPC.exe    shell=True
*** Settings ***
Library    OlimpoCDP.py
Library    Process
Resource   ../config/bancada.resource

*** Keywords ***
Iniciar Olimpo NG
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    OlimpoNG.exe    shell=True
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    EletraGRPC.exe    shell=True
    Start Process    ${APP_PATH}    --remote-debugging-port\=9222
    Conectar Olimpo CDP    porta=9222    timeout=25
    Aguardar Texto    Selecione um dispositivo    timeout=20

Encerrar Olimpo NG
    Run Keyword And Ignore Error    Capturar Evidencia    ${TEST NAME}_${TEST STATUS}
    Fechar Olimpo CDP
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    OlimpoNG.exe    shell=True
    Run Keyword And Ignore Error    Run Process    taskkill    /F    /IM    EletraGRPC.exe    shell=True
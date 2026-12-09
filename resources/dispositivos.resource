*** Settings ***
Library    OlimpoCDP.py
Resource   ../config/bancada.resource

*** Keywords ***
Selecionar Dispositivo
    [Arguments]    ${nome_dispositivo}
    Clicar Texto    Selecione um dispositivo
    Clicar Texto    ${nome_dispositivo}    exato=${True}
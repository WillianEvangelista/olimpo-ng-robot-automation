*** Settings ***
Library    OlimpoCDP.py
Resource   ../config/bancada.resource

*** Keywords ***
Selecionar Aba
    [Arguments]    ${nome_aba}
    Clicar Texto    ${nome_aba}    exato=${True}

Selecionar Comando
    [Arguments]    ${nome_comando}
    Clicar Texto    ${nome_comando}    exato=${True}

Clicar Executar
    Clicar Texto    Executar    exato=${True}

Validar Leitura Concluida
    OlimpoCDP.Aguardar Leitura Concluida

Expandir Painel
    [Arguments]    ${nome_painel}
    OlimpoCDP.Expandir Painel Comando    ${nome_painel}
*** Settings ***
Library    OlimpoCDP.py

*** Keywords ***
Selecionar Aba
    [Arguments]    ${nome_aba}
    Clicar Texto    ${nome_aba}    exato=${True}

Selecionar Comando
    [Arguments]    ${nome_comando}
    Clicar Texto    ${nome_comando}    exato=${True}

Expandir Painel
    [Arguments]    ${nome_painel}=${None}
    Expandir Painel Comando    ${nome_painel}

Clicar Executar
    Clicar Texto    Executar    exato=${True}

Validar Leitura Concluida
    [Arguments]    ${nome_evidencia}=${TEST NAME}_CONCLUIDO
    Aguardar Botao Habilitado    Executar
    Capturar Evidencia           ${nome_evidencia}
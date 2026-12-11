*** Settings ***
Library    ../OlimpoCDP.py

*** Keywords ***
Configurar Data Manual
    [Arguments]    ${data}
    Definir Checkbox      Data Atual    marcar=${False}    painel=Data e Hora
    Preencher Data Hora   data=${data}  painel=Data e Hora

Configurar Hora Manual
    [Arguments]    ${hora}
    Definir Checkbox      Hora Atual    marcar=${False}    painel=Data e Hora
    Preencher Data Hora   hora=${hora}  painel=Data e Hora

Configurar Data E Hora Manual
    [Arguments]    ${data}    ${hora}
    Definir Checkbox      Data Atual    marcar=${False}    painel=Data e Hora
    Definir Checkbox      Hora Atual    marcar=${False}    painel=Data e Hora
    Preencher Data Hora   data=${data}  hora=${hora}       painel=Data e Hora

Configurar Fuso Horario
    [Arguments]    ${fuso}
    Definir Switch        Fuso horário GMT:    ativar=${True}    painel=Data e Hora
    Preencher Campo       Fuso horário GMT:    ${fuso}           painel=Data e Hora

Configurar Data
    [Arguments]    ${data}
    Definir Checkbox    Data Atual    marcar=${false}    painel=Data
    Preencher Data    data=${data}       painel=Data

Configurar Hora
    [Arguments]    ${hora}
    Definir Checkbox      Hora Atual    marcar=${False}    painel=Hora
    Preencher Hora   hora=${hora}  painel=Hora
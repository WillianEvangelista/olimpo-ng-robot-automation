*** Settings ***
Library    ../../OlimpoCDP.py

*** Keywords ***
Configurar Geral Mostrador
    [Arguments]    ${tipo_obis}    ${tempo_rolagem}    ${tempo_deslig_mostrador}    ${unidade_tempo}    ${tempo_deslig_backlight}
    Selecionar Opcao    Tipo de OBIS                         ${tipo_obis}
    Preencher Campo     Tempo de Rolagem                     ${tempo_rolagem}
    Definir Checkbox    nunca                                marcar=${False}
    Preencher Campo     Tempo de Desligamento do Mostrador   ${tempo_deslig_mostrador}
    Selecionar Radio    ${unidade_tempo}
    Preencher Campo     Tempo de Desligamento do Backlight   ${tempo_deslig_backlight}

Configurar Bloco Energia
    [Arguments]    ${unidade}    ${zeros_esquerda}    ${decimais}    ${inteiros}
    Selecionar Opcao    Unidade do Mostrador                 ${unidade}           secao=Energia
    Selecionar Opcao    Apresentação de Zeros à Esquerda     ${zeros_esquerda}    secao=Energia
    Preencher Campo     Dígitos Decimais                     ${decimais}          secao=Energia
    Preencher Campo     Dígitos Inteiros                     ${inteiros}          secao=Energia

Configurar Digitos Grandeza
    [Arguments]    ${grandeza}    ${decimais}    ${inteiros}
    Preencher Campo     Dígitos Decimais    ${decimais}    secao=${grandeza}
    Preencher Campo     Dígitos Inteiros    ${inteiros}    secao=${grandeza}
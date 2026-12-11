*** Settings ***
Library    ../../OlimpoCDP.py

*** Keywords ***
Marcar Codigos Do Mostrador
    [Arguments]    @{codigos}
    FOR    ${codigo}    IN    @{codigos}
        Definir Checkbox    ${codigo}    marcar=${True}    painel=Códigos do Mostrador
    END

Desmarcar Codigos Do Mostrador
    [Arguments]    @{codigos}
    FOR    ${codigo}    IN    @{codigos}
        Definir Checkbox    ${codigo}    marcar=${False}    painel=Códigos do Mostrador
    END
*** Settings ***
Resource          ../../../resources/app.resource
Resource          ../../../resources/dispositivos.resource
Resource          ../../../resources/comandos.resource
Resource          ../../../resources/universal/data_e_hora.resource
Test Setup        Garantir Olimpo NG Aberto
Test Teardown     Finalizar Teste Olimpo NG

*** Test Cases ***
Deve Escrever Data E Hora Manual No Zeus THS
    Selecionar Dispositivo         ${DEVICE_ZEUS_THS}
    Selecionar Aba                 Alterações
    Selecionar Comando             Data
    Selecionar Comando             Hora
    Expandir Painel                Data
    Expandir Painel                Hora
    Configurar Data                15/12/2026
    Configurar Hora                14:30:00
    Capturar Evidencia             parametros_data_hora_preenchidos
    Clicar Executar
    Validar Leitura Concluida
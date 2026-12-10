*** Settings ***
Resource          ../../../resources/app.resource
Resource          ../../../resources/dispositivos.resource
Resource          ../../../resources/comandos.resource
Resource          ../../../resources/zeus_ng/alteracoes/data_e_hora.resource
Test Setup        Garantir Olimpo NG Aberto
Test Teardown     Finalizar Teste Olimpo NG

*** Test Cases ***
Deve Escrever Data E Hora Manual Com Fuso Horario No Zeus NG
    Selecionar Dispositivo         ${DEVICE_ZEUS_NG}
    Selecionar Aba                 Alterações
    Selecionar Comando             Data e Hora
    Expandir Painel                Data e Hora
    Configurar Data E Hora Manual  15/12/2026    14:30:00
    Configurar Fuso Horario        -12
    Capturar Evidencia             parametros_data_hora_preenchidos
    Clicar Executar
    Validar Leitura Concluida
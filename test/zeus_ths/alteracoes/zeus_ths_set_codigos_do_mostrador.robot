*** Settings ***
Resource          ../../../resources/app.resource
Resource          ../../../resources/dispositivos.resource
Resource          ../../../resources/comandos.resource
Resource          ../../../resources/zeus_ths/alteracoes/codigos_do_mostrador.resource
Test Setup        Garantir Olimpo NG Aberto
Test Teardown     Finalizar Teste Olimpo NG

*** Test Cases ***
Deve Configurar Codigos Do Mostrador No Zeus THS
    Selecionar Dispositivo       ${DEVICE_ZEUS_THS}
    Selecionar Aba               Alterações
    Selecionar Comando           Códigos do Mostrador
    Expandir Painel              Códigos do Mostrador
    Marcar Codigos Do Mostrador
    ...    01 - Data
    ...    02 - Hora
    ...    03 - Energia ativa direta total
    ...    04 - Energia ativa direta, horário da ponta
    ...    PU - Contador pulsos do Led ativo
    Capturar Evidencia           codigos_mostrador_selecionados
    Clicar Executar
    Validar Leitura Concluida
    Capturar Evidencia           codigos_mostrador_concluido
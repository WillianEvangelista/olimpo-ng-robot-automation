*** Settings ***
Resource          ../../../resources/app.resource
Resource          ../../../resources/dispositivos.resource
Resource          ../../../resources/comandos.resource
Resource          ../../../resources/zeus_ng/alteracoes/parametros_do_mostrador.resource
Test Setup        Garantir Olimpo NG Aberto
Test Teardown     Finalizar Teste Olimpo NG

*** Test Cases ***
Deve Configurar Parametros Do Mostrador No Zeus NG
    Selecionar Dispositivo       ${DEVICE_ZEUS_NG}
    Selecionar Aba               Alterações
    Selecionar Comando           Parâmetros do Mostrador
    Expandir Painel              Parâmetros do Mostrador
    Configurar Geral Mostrador   DLMS    2    60    segundos    60
    Configurar Bloco Energia     kWh     Não  3     5
    Configurar Digitos Grandeza  Demanda             0    8
    Configurar Digitos Grandeza  Tensão              1    7
    Configurar Digitos Grandeza  Demanda Acumulada   0    8
    Configurar Digitos Grandeza  Corrente            1    7
    Configurar Digitos Grandeza  Potência            1    7
    Capturar Evidencia           parametros_mostrador_preenchidos
    Clicar Executar
    Validar Leitura Concluida
    Capturar Evidencia           parametros_mostrador_concluido
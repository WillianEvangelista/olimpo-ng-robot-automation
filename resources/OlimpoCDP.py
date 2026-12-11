import base64
import json
import os
import time
import urllib.request
import websocket
from robot.api.deco import keyword, library
from robot.libraries.BuiltIn import BuiltIn


@library(scope="GLOBAL")
class OlimpoCDP:
    def __init__(self):
        self.ws = None
        self.msg_id = 0

    def _eval(self, method, params=None):
        if not self.ws:
            raise RuntimeError("WebSocket CDP não está conectado.")
        self.msg_id += 1
        atual_id = self.msg_id
        payload = {"id": atual_id, "method": method, "params": params or {}}
        self.ws.send(json.dumps(payload))

        while True:
            resposta = json.loads(self.ws.recv())
            if resposta.get("id") == atual_id:
                if "error" in resposta:
                    raise RuntimeError(f"Erro CDP ({method}): {resposta['error']}")
                return resposta

    def _js(self, expressao):
        res = self._eval("Runtime.evaluate", {"expression": expressao, "returnByValue": True})
        return res.get("result", {}).get("result", {}).get("value")

    @staticmethod
    def _js_obter_escopo(painel_nome, secao_nome=None):
        return f"""
        const painelNome = {json.dumps(painel_nome)};
        const secaoNome = {json.dumps(secao_nome)};
        let escopo = document;

        if (painelNome) {{
            const item = Array.from(document.querySelectorAll('.ant-collapse-item')).find(
                el => (el.querySelector('.ant-collapse-header')?.innerText || '').includes(painelNome)
            );
            if (item) {{
                escopo = item.querySelector('.ant-collapse-content') || item;
            }}
        }}

        if (secaoNome) {{
            const cards = Array.from(escopo.querySelectorAll('.ant-card, [class*="card"], fieldset, div')).filter(el => {{
                const r = el.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) return false;
                const head = el.querySelector('.ant-card-head-title, h1, h2, h3, h4, strong, b, div');
                return head && (head.innerText || '').trim() === secaoNome && el.querySelector('input, .ant-select');
            }});
            if (!cards.length) return 'SECAO_NAO_ENCONTRADA';
            escopo = cards[cards.length - 1];
        }}
        """

    def _clicar_fora_cdp(self):
        pos = self._js("""
        (() => {
            const topBar = document.querySelector('.ant-layout-header');
            if (!topBar) return { x: 500, y: 20 };
            const r = topBar.getBoundingClientRect();
            return { x: Math.round(r.left + r.width * 0.6), y: Math.round(r.top + r.height / 2) };
        })()
        """) or {"x": 500, "y": 20}
        x, y = pos["x"], pos["y"]
        self._eval("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
        self._eval("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})

    @keyword("Conectar Olimpo CDP")
    def conectar_olimpo_cdp(self, porta=9222, timeout=20):
        inicio = time.time()
        ws_url = None

        while time.time() - inicio < float(timeout):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{porta}/json", timeout=2) as resp:
                    paginas = json.loads(resp.read().decode("utf-8"))
                    for p in paginas:
                        if p.get("type") == "page" and "main.html" in p.get("url", ""):
                            ws_url = p.get("webSocketDebuggerUrl")
                            break
                if ws_url:
                    break
            except Exception:
                pass
            time.sleep(0.5)

        if not ws_url:
            raise RuntimeError("Não foi possível encontrar a janela principal (main.html) na porta CDP.")

        self.ws = websocket.create_connection(ws_url, timeout=10)
        self._eval("Runtime.enable")
        self._eval("Page.enable")

    @keyword("Verificar Conexao CDP")
    def verificar_conexao_cdp(self):
        if not self.ws:
            raise RuntimeError("WebSocket CDP não está conectado.")
        if self._js("document.readyState") != "complete":
            raise RuntimeError("Página do Olimpo NG não está pronta.")
        return True

    @keyword("Fechar Olimpo CDP")
    def fechar_olimpo_cdp(self):
        if self.ws:
            try:
                self.ws.close()
            except Exception:
                pass
            self.ws = None

    @keyword("Aguardar Texto")
    def aguardar_texto(self, texto, timeout=20):
        inicio = time.time()
        js = f"""
        (() => {{
            const alvo = {json.dumps(texto)};
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT);
            let node;
            while (node = walker.nextNode()) {{
                const rect = node.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0 && node.innerText && node.innerText.includes(alvo)) {{
                    return true;
                }}
            }}
            return false;
        }})()
        """
        while time.time() - inicio < float(timeout):
            if self._js(js):
                return True
            time.sleep(0.25)
        raise AssertionError(f"Texto '{texto}' não ficou visível após {timeout}s.")

    @keyword("Clicar Texto")
    def clicar_texto(self, texto, exato=False, timeout=15):
        self.aguardar_texto(texto, timeout=timeout)
        exato_bool = str(exato).lower() in ("true", "1", "sim", "yes")
        js = f"""
        (() => {{
            const alvo = {json.dumps(texto)};
            const exato = {json.dumps(exato_bool)};
            const candidatos = Array.from(document.querySelectorAll('*')).filter(el => {{
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 || rect.height === 0) return false;
                const t = (el.innerText || el.textContent || '').trim();
                return exato ? t === alvo : t.includes(alvo);
            }});
            if (!candidatos.length) return false;
            const el = candidatos[candidatos.length - 1];
            el.scrollIntoView({{ block: 'center' }});
            el.click();
            return true;
        }})()
        """
        if not self._js(js):
            raise AssertionError(f"Não foi possível clicar no elemento com texto '{texto}'.")

    @keyword("Aguardar Botao Habilitado")
    def aguardar_botao_habilitado(self, texto_botao="Executar", intervalo=0.5):
        js = f"""
        (() => {{
            const alvo = {json.dumps(texto_botao)};
            const btn = Array.from(document.querySelectorAll('button')).find(el => {{
                const s = window.getComputedStyle(el);
                const r = el.getBoundingClientRect();
                return s.display !== 'none' && s.visibility !== 'hidden'
                    && r.width > 0 && r.height > 0
                    && (el.innerText || '').trim() === alvo;
            }});
            if (!btn) return false;
            return !btn.disabled && !btn.classList.contains('ant-btn-loading') && btn.getAttribute('aria-disabled') !== 'true';
        }})()
        """
        while True:
            if self._js(js) is True:
                return True
            time.sleep(float(intervalo))

    @keyword("Aguardar Leitura Concluida")
    def aguardar_leitura_concluida(self):
        time.sleep(1.5)
        return self.aguardar_botao_habilitado("Executar", intervalo=1.0)

    @keyword("Expandir Painel Comando")
    def expandir_painel_comando(self, nome_painel=None, timeout=10):
        inicio = time.time()
        js = f"""
        (() => {{
            const alvo = {json.dumps(nome_painel)};
            const headers = Array.from(document.querySelectorAll('.ant-collapse-header')).filter(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0;
            }});

            if (!headers.length) return 'AGUARDANDO';

            const header = alvo
                ? headers.find(h => (h.innerText || '').trim().includes(alvo))
                : headers[0];

            if (!header) return 'AGUARDANDO';
            if (header.getAttribute('aria-expanded') === 'true') return 'JA_ABERTO';

            header.click();
            return 'EXPANDIDO';
        }})()
        """
        while time.time() - inicio < float(timeout):
            status = self._js(js)
            if status in ("JA_ABERTO", "EXPANDIDO"):
                time.sleep(0.25)
                return status
            time.sleep(0.25)

        raise AssertionError(f"Painel '.ant-collapse-header' ('{nome_painel}') não encontrado após {timeout}s.")

    @keyword("Definir Checkbox")
    def definir_checkbox(self, label_texto, marcar=True, painel=None):
        desejado = str(marcar).lower() in ("true", "1", "sim", "yes")
        js = f"""
        (() => {{
            {self._js_obter_escopo(painel)}
            const alvo = {json.dumps(label_texto)};
            const desejado = {json.dumps(desejado)};

            const wrapper = Array.from(escopo.querySelectorAll('.ant-checkbox-wrapper')).find(
                el => (el.innerText || '').trim().includes(alvo)
            );
            if (!wrapper) return 'CHECKBOX_NAO_ENCONTRADO';

            const input = wrapper.querySelector('input[type="checkbox"]');
            const marcadoAtual = input ? input.checked : wrapper.classList.contains('ant-checkbox-wrapper-checked');

            if (marcadoAtual !== desejado) {{
                wrapper.click();
            }}
            return 'OK';
        }})()
        """
        res = self._js(js)
        if res != "OK":
            raise AssertionError(f"Erro ao configurar checkbox '{label_texto}': {res}")

    @keyword("Definir Switch")
    def definir_switch(self, label_texto, ativar=True, painel=None):
        desejado = str(ativar).lower() in ("true", "1", "sim", "yes")
        js = f"""
        (() => {{
            {self._js_obter_escopo(painel)}
            const alvo = {json.dumps(label_texto)};
            const desejado = {json.dumps(desejado)};

            const labelEl = Array.from(escopo.querySelectorAll('*')).find(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && (el.innerText || '').trim().includes(alvo) && el.children.length === 0;
            }});
            if (!labelEl) return 'LABEL_NAO_ENCONTRADO';

            let container = labelEl.parentElement;
            let sw = null;
            for (let i = 0; i < 4 && container; i++) {{
                sw = container.querySelector('.ant-switch');
                if (sw) break;
                container = container.parentElement;
            }}
            if (!sw) return 'SWITCH_NAO_ENCONTRADO';

            const ativoAtual = sw.getAttribute('aria-checked') === 'true' || sw.classList.contains('ant-switch-checked');
            if (ativoAtual !== desejado) {{
                sw.click();
            }}
            return 'OK';
        }})()
        """
        res = self._js(js)
        if res != "OK":
            raise AssertionError(f"Erro ao configurar switch '{label_texto}': {res}")

    @keyword("Preencher Campo")
    def preencher_campo(self, label_texto, valor, painel=None, secao=None):
        js = f"""
        (() => {{
            {self._js_obter_escopo(painel, secao)}
            const alvo = {json.dumps(label_texto)};
            const valor = {json.dumps(str(valor))};

            const labelEl = Array.from(escopo.querySelectorAll('*')).find(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && (el.innerText || '').trim().includes(alvo) && el.children.length === 0;
            }});
            if (!labelEl) return 'LABEL_NAO_ENCONTRADO';

            let container = labelEl.parentElement;
            let input = null;
            for (let i = 0; i < 4 && container; i++) {{
                input = container.querySelector('input:not([type="checkbox"]):not([type="radio"])');
                if (input) break;
                container = container.parentElement;
            }}
            if (!input) return 'INPUT_NAO_ENCONTRADO';
            if (input.disabled) return 'INPUT_DESABILITADO';

            const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
            nativeSetter.call(input, valor);
            input.dispatchEvent(new Event('input', {{ bubbles: true }}));
            input.dispatchEvent(new Event('change', {{ bubbles: true }}));
            return 'OK';
        }})()
        """
        res = self._js(js)
        if res != "OK":
            raise AssertionError(f"Erro ao preencher campo '{label_texto}' (seção '{secao}'): {res}")

    def _preencher_picker(self, indice_input, valor, seletor_popup, painel):
        res_abrir = self._js(f"""
        (() => {{
            {self._js_obter_escopo(painel)}
            const idx = {int(indice_input)};
            const inputs = Array.from(escopo.querySelectorAll('input:not([type="checkbox"]):not([type="radio"])')).filter(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0;
            }});

            if (inputs.length <= idx) return 'INPUT_PICKER_NAO_ENCONTRADO';
            if (inputs[idx].disabled) return 'INPUT_PICKER_DESABILITADO';

            inputs[idx].scrollIntoView({{ block: 'center' }});
            inputs[idx].click();
            return 'OK';
        }})()
        """)
        if res_abrir != "OK":
            raise AssertionError(f"Falha ao abrir picker (índice {indice_input}) no painel '{painel}': {res_abrir}")

        # Aguarda o popup renderizar no DOM antes de preencher
        inicio = time.time()
        popup_pronto = False
        while time.time() - inicio < 3.0:
            if self._js(f"Boolean(document.querySelector({json.dumps(seletor_popup)}))"):
                popup_pronto = True
                break
            time.sleep(0.1)

        if not popup_pronto:
            raise AssertionError(f"Popup '{seletor_popup}' não abriu no painel '{painel}'.")

        res_preencher = self._js(f"""
        (() => {{
            const novoValor = {json.dumps(str(valor))};
            const popupInput = document.querySelector({json.dumps(seletor_popup)});
            if (!popupInput) return 'POPUP_INPUT_NAO_ENCONTRADO';

            popupInput.focus();
            const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
            nativeSetter.call(popupInput, novoValor);
            popupInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
            popupInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
            popupInput.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }}));
            return 'OK';
        }})()
        """)
        if res_preencher != "OK":
            raise AssertionError(f"Falha ao preencher popup '{seletor_popup}': {res_preencher}")

        time.sleep(0.15)
        self._clicar_fora_cdp()
        time.sleep(0.2)

    @keyword("Preencher Data Hora")
    def preencher_data_hora(self, data=None, hora=None, painel="Data e Hora"):
        if data:
            self._preencher_picker(0, data, ".ant-calendar-input", painel)
        if hora:
            self._preencher_picker(1, hora, ".ant-time-picker-panel-input", painel)

    @keyword("Preencher Data")
    def preencher_data(self, data=None, painel="Data"):
        if data:
            self._preencher_picker(0, data, ".ant-calendar-input", painel)

    @keyword("Preencher Hora")
    def preencher_hora(self, hora=None, painel="Hora"):
        if hora:
            self._preencher_picker(0, hora, ".ant-time-picker-panel-input", painel)

    @keyword("Capturar Evidencia")
    def capturar_evidencia(self, nome_arquivo="evidencia", atraso=0.5):
        if float(atraso) > 0:
            time.sleep(float(atraso))

        bi = BuiltIn()
        output_dir = bi.get_variable_value("${OUTPUT DIR}") or "results"
        suite_name = (bi.get_variable_value("${SUITE NAME}") or "suite").replace(" ", "_").lower()
        pasta_evidencias = os.path.join(output_dir, "evidencias", suite_name)
        os.makedirs(pasta_evidencias, exist_ok=True)

        nome_limpo = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in str(nome_arquivo))
        caminho_arquivo = os.path.join(pasta_evidencias, f"{nome_limpo}.png")

        res = self._eval("Page.captureScreenshot", {"format": "png"})
        img_data = base64.b64decode(res["result"]["data"])
        with open(caminho_arquivo, "wb") as f:
            f.write(img_data)

        caminho_relativo = os.path.relpath(caminho_arquivo, output_dir).replace("\\", "/")
        bi.log(f'<img src="{caminho_relativo}" width="900px">', html=True)
        return caminho_arquivo

    @keyword("Selecionar Opcao")
    def selecionar_opcao(self, label_texto, opcao, painel=None, secao=None):
        # 1. Abre o dropdown .ant-select correspondente ao label
        res_abrir = self._js(f"""
        (() => {{
            {self._js_obter_escopo(painel, secao)}
            const alvo = {json.dumps(label_texto)};

            const labelEl = Array.from(escopo.querySelectorAll('*')).find(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && (el.innerText || '').trim().includes(alvo) && el.children.length === 0;
            }});
            if (!labelEl) return 'LABEL_NAO_ENCONTRADO';

            let container = labelEl.parentElement;
            let select = null;
            for (let i = 0; i < 4 && container; i++) {{
                select = container.querySelector('.ant-select');
                if (select) break;
                container = container.parentElement;
            }}
            if (!select) return 'SELECT_NAO_ENCONTRADO';
            if (select.classList.contains('ant-select-disabled')) return 'SELECT_DESABILITADO';

            const trigger = select.querySelector('.ant-select-selection, .ant-select-selector') || select;
            trigger.click();
            return 'OK';
        }})()
        """)
        if res_abrir != "OK":
            raise AssertionError(f"Erro ao abrir dropdown '{label_texto}': {res_abrir}")

        time.sleep(0.25)

        # 2. Clica na opção dentro do menu flutuante do Ant Design (v1 ou v3)
        res_opcao = self._js(f"""
        (() => {{
            const alvoOpcao = {json.dumps(str(opcao))};
            const itens = Array.from(document.querySelectorAll('.ant-select-dropdown-menu-item, .ant-select-item-option')).filter(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && (el.innerText || '').trim() === alvoOpcao;
            }});
            if (!itens.length) return 'OPCAO_NAO_ENCONTRADA';
            itens[itens.length - 1].click();
            return 'OK';
        }})()
        """)
        if res_opcao != "OK":
            raise AssertionError(f"Opção '{opcao}' não encontrada no dropdown '{label_texto}': {res_opcao}")
        time.sleep(0.2)

    @keyword("Selecionar Radio")
    def selecionar_radio(self, opcao_texto, painel=None, secao=None):
        js = f"""
        (() => {{
            {self._js_obter_escopo(painel, secao)}
            const alvo = {json.dumps(opcao_texto)};

            const wrapper = Array.from(escopo.querySelectorAll('.ant-radio-wrapper')).find(el => {{
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && (el.innerText || '').trim() === alvo;
            }});
            if (!wrapper) return 'RADIO_NAO_ENCONTRADO';

            wrapper.click();
            return 'OK';
        }})()
        """
        res = self._js(js)
        if res != "OK":
            raise AssertionError(f"Erro ao selecionar radio '{opcao_texto}': {res}")
    
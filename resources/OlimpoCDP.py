import base64
import json
import os
import time
import urllib.request
from datetime import datetime
import websocket
from robot.api import logger
from robot.api.deco import keyword, library
from robot.libraries.BuiltIn import BuiltIn


@library(scope="GLOBAL")
class OlimpoCDP:
    def __init__(self):
        self.ws = None
        self.msg_id = 0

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

    def _eval(self, method, params=None):
        self.msg_id += 1
        atual_id = self.msg_id
        payload = {"id": atual_id, "method": method, "params": params or {}}
        self.ws.send(json.dumps(payload))

        while True:
            resposta = json.loads(self.ws.recv())
            if resposta.get("id") == atual_id:
                return resposta

    def _js(self, expressao):
        res = self._eval("Runtime.evaluate", {"expression": expressao, "returnByValue": True})
        return res.get("result", {}).get("result", {}).get("value")

    @keyword("Aguardar Texto")
    def aguardar_texto(self, texto, timeout=20):
        inicio = time.time()
        js = f"""
        (() => {{
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT);
            let node;
            while (node = walker.nextNode()) {{
                const rect = node.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0 && node.innerText && node.innerText.includes({json.dumps(texto)})) {{
                    return true;
                }}
            }}
            return false;
        }})()
        """
        while time.time() - inicio < float(timeout):
            if self._js(js):
                return True
            time.sleep(0.3)
        raise AssertionError(f"Texto '{texto}' não ficou visível após {timeout}s.")

    @keyword("Clicar Texto")
    def clicar_texto(self, texto, exato=False, timeout=15):
        self.aguardar_texto(texto, timeout=timeout)
        js = f"""
        (() => {{
            const alvo = {json.dumps(texto)};
            const exato = {json.dumps(bool(exato))};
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

    @keyword("Aguardar Leitura Concluida")
    def aguardar_leitura_concluida(self):
        time.sleep(1.5)

        js = """
        (() => {
            const visivel = (el) => {
                if (!el) return false;
                const s = window.getComputedStyle(el);
                const r = el.getBoundingClientRect();
                return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0;
            };

            const btnExecutar = Array.from(document.querySelectorAll('button')).find(
                b => visivel(b) && (b.innerText || '').trim() === 'Executar' && !b.disabled
            );
            return Boolean(btnExecutar);
        })()
        """

        while True:
            if self._js(js):
                return True
            time.sleep(1.0)

    @keyword("Fechar Olimpo CDP")
    def fechar_olimpo_cdp(self):
        if self.ws:
            try:
                self.ws.close()
            except Exception:
                pass
            self.ws = None
            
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

            if (header.getAttribute('aria-expanded') === 'true') {{
                return 'JA_ABERTO';
            }}

            header.click();
            return 'EXPANDIDO';
        }})()
        """

        while time.time() - inicio < float(timeout):
            status = self._js(js)
            if status in ("JA_ABERTO", "EXPANDIDO"):
                time.sleep(0.3)
                return status
            time.sleep(0.3)

        raise AssertionError(f"Painel '.ant-collapse-header' ('{nome_painel}') não encontrado após {timeout}s.")
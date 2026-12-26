import os
import re
import subprocess
import sys

# Caminho relativo para o App.js dentro de frontend-mobile
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_APP_JS = os.path.join(BASE_DIR, "frontend-mobile", "App.js")

def atualizar_app_js(nova_url: str) -> bool:
    """Localiza e substitui a constante API_URL dentro do frontend-mobile/App.js."""
    if not os.path.exists(CAMINHO_APP_JS):
        print(f"[AVISO] Arquivo não encontrado em: {CAMINHO_APP_JS}")
        return False

    try:
        with open(CAMINHO_APP_JS, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()

        # Substitui qualquer valor entre aspas na linha const API_URL = '...';
        padrao_api = r"(const\s+API_URL\s*=\s*['\"])([^'\"]+)(['\"])"
        novo_conteudo, substituicoes = re.subn(
            padrao_api,
            rf"\g<1>{nova_url}\g<3>",
            conteudo,
            count=1
        )

        if substituicoes == 0:
            print("[AVISO] Não foi possível localizar 'const API_URL = ...' no App.js.")
            return False

        with open(CAMINHO_APP_JS, "w", encoding="utf-8") as arquivo:
            arquivo.write(novo_conteudo)

        return True
    except Exception as erro:
        print(f"[ERRO] Falha ao atualizar o App.js: {erro}")
        return False

def iniciar_tunel():
    comando = ["npx", "cloudflared", "tunnel", "--url", "http://localhost:8000"]
    padrao_url = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")

    print("Iniciando túnel Cloudflare em segundo plano... Aguarde o link...")

    processo = subprocess.Popen(
        comando,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        shell=(sys.platform == "win32"),
        bufsize=1
    )

    url_encontrada = False

    try:
        for linha in processo.stdout:
            if not url_encontrada:
                match = padrao_url.search(linha)
                if match:
                    url = match.group(0)
                    url_encontrada = True
                    print("\n" + "=" * 62)
                    print(f"TÚNEL ATIVO: {url}")

                    if atualizar_app_js(url):
                        print("SUCESSO: frontend-mobile/App.js atualizado automaticamente!")
                    else:
                        print("Copie a URL acima manualmente para o seu App.js.")

                    print("=" * 62)
                    print("Mantenha este terminal aberto. Pressione Ctrl + C para encerrar.\n")
    except KeyboardInterrupt:
        print("\nEncerrando o túnel Cloudflare...")
        processo.terminate()
        processo.wait()
        print("Túnel encerrado com segurança.")

if __name__ == "__main__":
    iniciar_tunel()

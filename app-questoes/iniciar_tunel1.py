import re
import subprocess
import sys

def iniciar_tunel():
    print("Iniciando túnel Cloudflare (aguarde alguns segundos)...")
    
    # Executa o comando no Windows (shell=True necessário para encontrar o npx)
    processo = subprocess.Popen(
        "npx cloudflared tunnel --url http://localhost:8000",
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    padrao_url = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
    url_encontrada = False

    try:
        for linha in processo.stdout:
            if not url_encontrada:
                match = padrao_url.search(linha)
                if match:
                    url = match.group(0)
                    print("\n" + "=" * 55)
                    print(f"ENDEREÇO DO TÚNEL: {url}")
                    print("=" * 55)
                    print("Mantenha este terminal aberto enquanto usar o app.")
                    print("Pressione Ctrl + C para encerrar o túnel.\n")
                    url_encontrada = True
    except KeyboardInterrupt:
        print("\nEncerrando túnel Cloudflare...")
        processo.terminate()
        sys.exit(0)

if __name__ == "__main__":
    iniciar_tunel()

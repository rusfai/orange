#!/usr/bin/env python3
# Простой локальный сервер для лендинга «Апельсин».
# Запускает HTTP-сервер, делает публичную ссылку через ngrok,
# печатает все ссылки и сохраняет QR-код в qr.png.

import socket
import http.server
import socketserver
import webbrowser
import os
import sys

# Переходим в папку со скриптом, чтобы сервер раздавал index.html
os.chdir(os.path.dirname(os.path.abspath(__file__)))

PORT = 8000


def get_local_ip() -> str:
    """Возвращает локальный IP компьютера в Wi-Fi-сети."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def make_qr(url: str) -> bool:
    """Сохраняет qr.png с переданным URL. Возвращает True при успехе."""
    try:
        import qrcode  # type: ignore
        img = qrcode.make(url)
        img.save("qr.png")
        return True
    except Exception:
        return False


def open_public_tunnel() -> str | None:
    """
    Поднимает публичный туннель через ngrok.
    Возвращает публичный URL или None, если что-то пошло не так.
    """
    try:
        from pyngrok import ngrok, conf
    except ImportError:
        print("  ⚠️  pyngrok не установлен (pip3 install pyngrok)")
        return None

    # Если есть токен в переменной окружения — применим его
    token = os.environ.get("NGROK_AUTHTOKEN", "").strip()
    if token:
        try:
            conf.get_default().auth_token = token
        except Exception:
            pass

    try:
        tunnel = ngrok.connect(PORT, "http")
        # У объекта NgrokTunnel есть атрибут public_url
        url = getattr(tunnel, "public_url", None) or str(tunnel)
        # Принудительно https
        if isinstance(url, str) and url.startswith("http://"):
            url = "https://" + url[len("http://"):]
        return url
    except Exception as e:
        msg = str(e)
        print()
        print("  ⚠️  Не удалось открыть публичный туннель ngrok:")
        print(f"     {msg.splitlines()[0] if msg else 'unknown error'}")
        if "authtoken" in msg.lower() or "ERR_NGROK" in msg:
            print()
            print("  Чтобы исправить (один раз, бесплатно):")
            print("    1. Зарегистрируйся на https://dashboard.ngrok.com/signup")
            print("    2. Скопируй authtoken со страницы")
            print("       https://dashboard.ngrok.com/get-started/your-authtoken")
            print("    3. Выполни в терминале:")
            print("       ngrok config add-authtoken ВАШ_ТОКЕН")
            print("       (или) export NGROK_AUTHTOKEN=ВАШ_ТОКЕН  и перезапусти")
        return None


def main() -> None:
    ip = get_local_ip()
    local_url = f"http://localhost:{PORT}"
    lan_url = f"http://{ip}:{PORT}"

    print()
    print("🍊  Лендинг «Апельсин» запущен")
    print("─" * 56)
    print(f"  На этом компьютере : {local_url}")
    print(f"  В этой Wi-Fi сети  : {lan_url}")

    public_url = open_public_tunnel()
    if public_url:
        print(f"  🌍 Публичная ссылка: {public_url}")

    qr_target = public_url or lan_url
    if make_qr(qr_target):
        kind = "интернет" if public_url else "Wi-Fi"
        print(f"  QR-код ({kind})    : ./qr.png  →  {qr_target}")
    else:
        print("  QR-код             : pip3 install 'qrcode[pil]' и перезапусти")

    print("─" * 56)
    print()
    print("  Ctrl+C чтобы остановить")
    print()

    try:
        webbrowser.open(local_url)
    except Exception:
        pass

    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("0.0.0.0", PORT), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер остановлен.")
            sys.exit(0)


if __name__ == "__main__":
    main()

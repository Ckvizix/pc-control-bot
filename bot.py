from http.server import BaseHTTPRequestHandler
import requests
import json

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            update = json.loads(post_data)
            self.handle_update(update)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
            
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def handle_update(self, update):
        """Обработка сообщений от Telegram"""
        if 'message' in update:
            message = update['message']
            chat_id = message['chat']['id']
            text = message.get('text', '')
            
            # Проверяем доступ
            if chat_id != 7492552840:
                self.send_telegram_message(chat_id, "❌ Нет доступа")
                return
            
            if text == '/start':
                self.send_telegram_message(chat_id,
                    "🤖 <b>Бот управления компьютером</b>\n\n"
                    "Команды:\n"
                    "/wake - включить компьютер\n"
                    "/info - информация"
                )
            elif text == '/wake':
                self.send_telegram_message(chat_id, "🔌 Включаю компьютер...")
                self.wake_computer()
            elif text == '/info':
                self.send_telegram_message(chat_id,
                    "📋 <b>Информация</b>\n"
                    "💻 IP: 192.168.31.53\n"
                    "🔗 MAC: F4-4D-30-4F-70-BC\n"
                    "🌐 Хостинг: Vercel"
                )

    def wake_computer(self):
        """Включение компьютера"""
        try:
            import socket
            mac_clean = "F4-4D-30-4F-70-BC".replace('-', '')
            magic_packet = b'\xFF' * 6 + bytes.fromhex(mac_clean) * 16
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.sendto(magic_packet, ("192.168.31.255", 9))
            sock.close()
            
            self.send_telegram_message(7492552840, "✅ Компьютер включается!")
        except Exception as e:
            self.send_telegram_message(7492552840, f"❌ Ошибка: {e}")

    def send_telegram_message(self, chat_id, text):
        """Отправка сообщения в Telegram"""
        try:
            BOT_TOKEN = "7921851099:AAERZ-i89negrKQjNuv3gLusIY0-cY2m7Ho"
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            data = {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML"
            }
            requests.post(url, data=data, timeout=10)
        except:
            pass
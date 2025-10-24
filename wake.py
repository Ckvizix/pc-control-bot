from http.server import BaseHTTPRequestHandler
import requests
import json

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
        response = {
            "status": "success", 
            "message": "Bot is running! Use POST to wake PC"
        }
        self.wfile.write(json.dumps(response).encode())

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data)
            command = data.get('command', '')
            
            if command == 'wake':
                result = self.wake_computer()
                response = {"status": "success", "message": result}
            else:
                response = {"status": "error", "message": "Unknown command"}
                
        except Exception as e:
            response = {"status": "error", "message": str(e)}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

    def wake_computer(self):
        """Включение компьютера через Wake-on-LAN"""
        try:
            import socket
            MAC_ADDRESS = "F4-4D-30-4F-70-BC"
            BROADCAST_IP = "192.168.31.255"
            
            mac_clean = MAC_ADDRESS.replace('-', '')
            magic_packet = b'\xFF' * 6 + bytes.fromhex(mac_clean) * 16
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.sendto(magic_packet, (BROADCAST_IP, 9))
            sock.close()
            
            # Отправляем уведомление в Telegram
            self.send_telegram_message("✅ Компьютер включается через Wake-on-LAN!")
            
            return "Компьютер включается..."
        except Exception as e:
            self.send_telegram_message(f"❌ Ошибка включения: {e}")
            return f"Error: {e}"

    def send_telegram_message(self, text):
        """Отправка сообщения в Telegram"""
        try:
            BOT_TOKEN = "7921851099:AAERZ-i89negrKQjNuv3gLusIY0-cY2m7Ho"
            CHAT_ID = 7492552840
            
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            data = {
                "chat_id": CHAT_ID,
                "text": text,
                "parse_mode": "HTML"
            }
            requests.post(url, data=data, timeout=10)
        except Exception as e:
            print(f"Telegram error: {e}")
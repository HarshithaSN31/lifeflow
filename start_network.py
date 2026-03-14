import socket
import qrcode
from app import app, db

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

if __name__ == '__main__':
    ip = get_local_ip()
    url = f"http://{ip}:5000"
    
    print("=" * 50)
    print(f"🌍 LifeFlow is running at: {url}")
    print("📱 Scan the QR code below to open on your phone:")
    print("=" * 50)
    
    qr = qrcode.QRCode()
    qr.add_data(url)
    qr.make(fit=True)
    qr.print_ascii()
    
    print("=" * 50)
    print("Starting Flask server...")
    
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000)

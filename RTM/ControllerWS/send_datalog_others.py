import re
import time
import socket

# Ubuntu PC の IP アドレスとポート
HOST = "192.168.50.128"  # Ubuntu の IP
PORT = 5000               # datain.py で listen しているポート

# ログファイルのパス
LOG_FILE = "/mnt/c/temp/unity_log.txt"


# Pos/Rot/AngVel を抽出する正規表現
pattern = re.compile(r'Right Pos:\((.*?)\),\s*Rot:\((.*?)\),\s*HandTrigger:\s*(.*)')

# TCP 接続
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    print("[*] Trying to connect to server...")
    client.connect((HOST, PORT))
    print("[*] Connected to server")
except Exception as e:
    print("Connection failed:", e)
    exit()

# ファイル末尾から読む
with open(LOG_FILE, 'r', encoding='utf-8') as f:
    f.seek(0, 2)  # ファイル末尾に移動

    try:
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.01)
                continue

            match = pattern.search(line)
            if match:
                pos, rot, handtrigger = match.groups()
                data = (
                    [float(x) for x in pos.split(',')] +
                    [float(x) for x in rot.split(',')] +
                    [float(x) for x in handtrigger.split(',')]
                )
                # 文字列化して送信
                text = str(data)
                client.sendall(text.encode())
                print("Sent:", text)
    except KeyboardInterrupt:
        print("終了します")
        client.close()

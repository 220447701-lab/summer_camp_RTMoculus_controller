import re
import time
import websocket

# WebSocket サーバーのアドレス
WS_URL = "ws://localhost:9090"  # 適宜変更

# ログファイルのパス
LOG_FILE = r"C:\temp\controller_log.txt"

# Pos/Rot/AngVel を抽出する正規表現
#pattern = re.compile(r'Right Pos:\((.*?)\), Rot:\((.*?)\), HandTrigger:\((.*?)\)')
pattern = re.compile(r'Right Pos:\((.*?)\),\s*Rot:\((.*?)\),\s*HandTrigger:\s*(.*)')


# WebSocket 接続
ws = websocket.WebSocket()
ws.connect(WS_URL)
print("WebSocket 接続完了")

# ファイル末尾から読む
with open(LOG_FILE, 'r', encoding='utf-8') as f:
    # ファイル末尾に移動
    f.seek(0, 2)

    try:
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.01)  # 新しい行が出るのを待つ
                continue

            match = pattern.search(line)
            if match:
                pos, rot, handtrigger = match.groups()
                # 右手だけの7個の数値にまとめる
                data = (
                    [float(x) for x in pos.split(',')] +      # x, y, z
                    [float(x) for x in rot.split(',')] +      # rx, ry, rz
                    [float(x) for x in handtrigger.split(',' )]    # gripper/IndexTrigger
                )

                # JSON 文字列として送信
                ws.send(str(data))
                print(data)
    except KeyboardInterrupt:
        print("終了します")
        ws.close()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
# -*- Python -*-

"""
 @file datain.py
 @brief TCP受信して表示しつつ、OutPortで出力するOpenRTMコンポーネント（float配列対応）
 @date 2025-09-22
"""

import sys
import threading
import socket
import ast
import time
sys.path.append(".")

# Import RTM module
import RTC
import OpenRTM_aist

# This module's specification
datain_spec = ["implementation_id", "datain", 
               "type_name", "datain", 
               "description", "TCP Receive Display Component (float list)", 
               "version", "1.0.0", 
               "vendor", "VenderName", 
               "category", "Test", 
               "activity_type", "STATIC", 
               "max_instance", "1", 
               "language", "Python", 
               "lang_type", "SCRIPT",
               ""]


class datain(OpenRTM_aist.DataFlowComponentBase):
    def __init__(self, manager):
        OpenRTM_aist.DataFlowComponentBase.__init__(self, manager)

        # --- OutPort 用変数定義（float配列用） ---
        self._d_out = RTC.TimedDoubleSeq(RTC.Time(0,0), [])
        self._outOut = OpenRTM_aist.OutPort("out", self._d_out)

        # TCP受信用のフラグ
        self._tcp_running = False

    def onInitialize(self):
        # ポートを登録
        self.addOutPort("out", self._outOut)

        # TCP受信スレッド起動
        self._tcp_running = True
        threading.Thread(target=self.tcp_server_thread, daemon=True).start()
        return RTC.RTC_OK

    def tcp_server_thread(self):
        HOST = "0.0.0.0"
        PORT = 5000
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((HOST, PORT))
            except OSError as e:
                print("Socket bind error:", e)
                return
            s.listen(1)
            print("TCP server listening on port", PORT)
            conn, addr = s.accept()
            with conn:
                print("Connected by", addr)
                while self._tcp_running:
                    try:
                        data = conn.recv(1024)
                    except ConnectionResetError:
                        print("Client disconnected")
                        break
                    if not data:
                        print("Client disconnected")
                        break

                    # 受信したデータを文字列として取得
                    text = data.decode()

                    # 文字列 → floatリストに変換
                    try:
                        float_list = ast.literal_eval(text)
                        if not isinstance(float_list, list):
                            raise ValueError("Received data is not a list")
                        # OutPortに書き込む
                        now = time.time()
                        sec = int(now)
                        nsec = int((now - sec) * 1e9)
                        self._d_out.tm = RTC.Time(sec, nsec)
                        self._d_out.data = float_list
                        self._outOut.write()

                        # コンソールにも表示
                        print(f"Time: {sec}.{nsec}  Received floats: {float_list[0]}")

                    except Exception as e:
                        print("Failed to convert to float list:", e)

                    # クライアントに送り返す（エコーバック）
                    conn.sendall(data)

    def onFinalize(self):
        self._tcp_running = False
        return RTC.RTC_OK


# コンポーネント登録
def datainInit(manager):
    profile = OpenRTM_aist.Properties(defaults_str=datain_spec)
    manager.registerFactory(profile,
                            datain,
                            OpenRTM_aist.Delete)

def MyModuleInit(manager):
    datainInit(manager)
    instance_name = [i for i in sys.argv if "--instance_name=" in i]
    args = instance_name[0].replace("--", "?") if instance_name else ""
    manager.createComponent("datain" + args)

def main():
    argv = [i for i in sys.argv if not "--instance_name=" in i]
    mgr = OpenRTM_aist.Manager.init(argv)
    mgr.setModuleInitProc(MyModuleInit)
    mgr.activateManager()
    mgr.runManager()

if __name__ == "__main__":
    main()

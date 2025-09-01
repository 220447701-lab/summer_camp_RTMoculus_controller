import asyncio
import websockets
import threading
import sys
import RTC
import OpenRTM_aist
import json
import time

# RTC spec
datain_spec = ["implementation_id", "DataIn",
               "type_name", "DataIn",
               "description", "WebSocket RTC",
               "version", "1.0.0",
               "vendor", "rsdlab",
               "category", "Test",
               "activity_type", "STATIC",
               "max_instance", "1",
               "language", "Python",
               "lang_type", "SCRIPT",
               ""]

class DataIn(OpenRTM_aist.DataFlowComponentBase):
    def __init__(self, manager):
        OpenRTM_aist.DataFlowComponentBase.__init__(self, manager)

        # --- 出力ポートは 1つだけ ---
        self._d_data = OpenRTM_aist.instantiateDataType(RTC.TimedDoubleSeq)
        self._dataOut = OpenRTM_aist.OutPort("data", self._d_data)

        # WebSocketスレッド
        self._ws_thread = threading.Thread(target=self._start_ws_loop, daemon=True)

    def onInitialize(self):
        print("DataIn RTC Initialized")
        # 出力ポート登録
        self.addOutPort("data", self._dataOut)

        # WebSocket開始
        self._ws_thread.start()
        return RTC.RTC_OK

    def _start_ws_loop(self):
        asyncio.run(self._websocket_main())

    async def _websocket_handler(self, websocket):
        print(f"Client connected: {websocket.remote_address}")
        try:
            async for message in websocket:
                print(f"[WebSocket Received]: {message}")
                #time.sleep(1)
                try:
                    j = json.loads(message.replace("'", '"'))
                    # pos, rot, angvel を1つの配列にまとめる
                    merged = (
                    [float(x) for x in j] +
                    [float(x) for x in j]
                    )

                    # RTC OutPort に書き込み
                    self._d_data.data = merged
                    self._dataOut.write()

                    print(f"{merged}")

                except (ValueError, KeyError, json.JSONDecodeError) as e:
                    print(f"Error parsing message: {e}")
        except websockets.exceptions.ConnectionClosed:
            print(f"Client disconnected: {websocket.remote_address}")

    async def _websocket_main(self):
        server = await websockets.serve(self._websocket_handler, "localhost", 9090)
        print("WebSocket server started at ws://0.0.0.0:9090")
        await server.wait_closed()

def DataInInit(manager):
    profile = OpenRTM_aist.Properties(defaults_str=datain_spec)
    manager.registerFactory(profile, DataIn, OpenRTM_aist.Delete)

def MyModuleInit(manager):
    DataInInit(manager)
    instance_name = [i for i in sys.argv if "--instance_name=" in i]
    args = instance_name[0].replace("--", "?") if instance_name else ""
    manager.createComponent("DataIn" + args)

def main():
    argv = [i for i in sys.argv if not "--instance_name=" in i]
    mgr = OpenRTM_aist.Manager.init(argv)
    mgr.setModuleInitProc(MyModuleInit)
    mgr.activateManager()
    mgr.runManager()

if __name__ == "__main__":
    main()

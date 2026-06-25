# -*- coding: utf-8 -*-
"""把一组 wav 文件逐条发成微信语音（点开始 -> 放音 -> 点发送）。
用法：
  python send_files.py emo_base.wav emo_chat.wav ...
  python send_files.py            # 不带参数=发送当前目录所有 emo_*.wav
发送前请：把微信切到目标聊天(建议“文件传输助手”)，麦克风设为 CABLE Output。
"""
import sys
import glob
import time
import configparser

import pyautogui

from send_voice import resolve_output_device, play_to_device, focus_wechat

pyautogui.FAILSAFE = True


def main():
    cfg = configparser.ConfigParser()
    cfg.read("config.ini", encoding="utf-8")
    dev = resolve_output_device(cfg["audio"]["output_device"])
    w = cfg["wechat"]
    start = (int(w["voice_btn_x"]), int(w["voice_btn_y"]))
    sx, sy = w.get("send_btn_x", "").strip(), w.get("send_btn_y", "").strip()
    send = (int(sx), int(sy)) if sx and sy else start

    files = sys.argv[1:] or sorted(glob.glob("emo_*.wav"))
    if not files:
        print("没有要发的文件。")
        return

    print("将发送 {} 条：{}".format(len(files), ", ".join(files)))
    print("3 秒后开始，期间别动鼠标键盘……")
    time.sleep(3)

    focus_wechat(w.get("window_title", "微信"))
    for i, f in enumerate(files, 1):
        print("[{}/{}] {}".format(i, len(files), f))
        pyautogui.click(start)
        time.sleep(0.7)
        play_to_device(f, dev)
        time.sleep(0.3)
        pyautogui.click(send)
        time.sleep(1.5)          # 两条之间留点间隔
    print("全部发送完成 ✅")


if __name__ == "__main__":
    main()

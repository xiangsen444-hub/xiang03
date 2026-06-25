# -*- coding: utf-8 -*-
"""记录鼠标位置。把鼠标移到目标按钮上别动，倒计时结束自动打印坐标。
用法：
  python grab_pos.py            # 5秒倒计时
  python grab_pos.py 3          # 自定义秒数
然后把打印的 x, y 填进 config.ini 的 [wechat]。
"""
import sys
import time
import pyautogui

secs = int(sys.argv[1]) if len(sys.argv) > 1 else 5
print("把鼠标移到目标按钮上，保持不动……")
for i in range(secs, 0, -1):
    x, y = pyautogui.position()
    print("\r  {} 秒后记录   当前: ({}, {})   ".format(i, x, y), end="")
    time.sleep(1)
x, y = pyautogui.position()
print("\n\n>>> 坐标: x = {} , y = {}".format(x, y))
print("把它填进 config.ini：voice_btn_x / voice_btn_y（或 send_btn_x/y）")

# -*- coding: utf-8 -*-
"""一键：剪贴板文字 -> 豆包TTS -> 经虚拟声卡喂给微信麦克风 -> 点一下开始录音/再点一下发送，发出语音气泡。

用法：
    python send_voice.py            # 常驻，按热键触发（默认 ctrl+alt+v）
    python send_voice.py --once     # 立即执行一次（用当前剪贴板）
"""
import sys
import time
import tempfile
import configparser

import numpy as np
import sounddevice as sd
import soundfile as sf
import pyperclip
import pyautogui

import tts

pyautogui.FAILSAFE = True   # 鼠标甩到屏幕左上角可紧急中断


def load_cfg():
    cfg = configparser.ConfigParser()
    if not cfg.read("config.ini", encoding="utf-8"):
        sys.exit("找不到 config.ini，请先复制 config.example.ini 并填写。")
    return cfg


def resolve_output_device(name_substr):
    """根据名字子串找到输出设备的索引。"""
    for i, d in enumerate(sd.query_devices()):
        if d["max_output_channels"] > 0 and name_substr.lower() in d["name"].lower():
            return i
    raise RuntimeError("没找到包含 '{}' 的输出设备，先装好 VB-CABLE 或检查名字。".format(name_substr))


def play_to_device(wav_path, device_index):
    """把 wav 阻塞播放到指定设备（虚拟声卡输入），播完才返回。"""
    data, fs = sf.read(wav_path, dtype="float32")
    sd.play(data, fs, device=device_index)
    sd.wait()
    return len(data) / float(fs)   # 时长（秒）


def focus_wechat(title):
    try:
        import pygetwindow as gw
        wins = [w for w in gw.getWindowsWithTitle(title) if w.title]
        if wins:
            w = wins[0]
            if w.isMinimized:
                w.restore()
            w.activate()
            time.sleep(0.4)
            return True
    except Exception as e:
        print("切换微信窗口失败（手动点一下微信也行）:", e)
    return False


def run_once(cfg):
    text = (pyperclip.paste() or "").strip()
    if not text:
        print("剪贴板是空的，先复制要发的文字。")
        return
    print("文字:", text[:40] + ("..." if len(text) > 40 else ""))

    v = cfg["volcano"]
    wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    print("生成语音中...")
    tts.synthesize(text, v["appid"], v["access_token"], v["resource_id"],
                   v["speaker"], v.get("speech_rate", "0"),
                   v.get("sample_rate", "24000"), out_path=wav,
                   emotion=v.get("emotion", ""))

    dev = resolve_output_device(cfg["audio"]["output_device"])

    w = cfg["wechat"]
    start = (int(w["voice_btn_x"]), int(w["voice_btn_y"]))
    sx = w.get("send_btn_x", "").strip()
    sy = w.get("send_btn_y", "").strip()
    send = (int(sx), int(sy)) if sx and sy else start   # 留空=和开始按钮同一处

    focus_wechat(w.get("window_title", "微信"))

    # 点击式录音：点一下开始 -> 放音(微信录进去) -> 再点一下发送
    pyautogui.click(start)
    time.sleep(0.7)                  # 等微信真正进入录音
    dur = play_to_device(wav, dev)
    print("音频时长 {:.1f}s".format(dur))
    time.sleep(0.3)                  # 收尾，别把结尾切掉
    pyautogui.click(send)
    print("已发送 ✅")


def main():
    cfg = load_cfg()
    if "--once" in sys.argv:
        run_once(cfg)
        return

    import keyboard
    combo = cfg["hotkey"]["combo"]
    print("就绪。复制好文字后按 [{}] 发送语音；Ctrl+C 退出。".format(combo))
    keyboard.add_hotkey(combo, lambda: run_once(cfg))
    keyboard.wait()  # 常驻


if __name__ == "__main__":
    main()

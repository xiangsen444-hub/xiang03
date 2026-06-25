# -*- coding: utf-8 -*-
"""火山引擎「大模型语音合成」v3（单向流式 SSE）：文字 -> wav 文件。

鉴权走请求头 X-Api-*，资源用 resource_id（不再用 v1 的 cluster）。
返回的是流式 base64 PCM，本模块拼成 16bit 单声道 wav。
"""
import base64
import json
import uuid
import wave
import requests

API_URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional/sse"


def synthesize(text, appid, access_token, resource_id, speaker,
               speech_rate=0, sample_rate=24000, out_path="out.wav", emotion=""):
    headers = {
        "X-Api-App-Id": appid,
        "X-Api-Access-Key": access_token,
        "X-Api-Resource-Id": resource_id,
        "X-Api-Request-Id": str(uuid.uuid4()),
        "Content-Type": "application/json",
    }
    req_params = {
        "text": text,
        "speaker": speaker,
        "audio_params": {
            "format": "pcm",                     # 原始PCM，自己封wav，省去mp3解码依赖
            "sample_rate": int(sample_rate),
            "speech_rate": int(speech_rate),
        },
    }
    if emotion:                                  # 情感/语气，让声音更拟人
        req_params["emotion"] = emotion
        req_params["enable_emotion"] = True
    payload = {"user": {"uid": "doubao-wechat-voice"}, "req_params": req_params}

    pcm = bytearray()
    last_err = None
    with requests.post(API_URL, json=payload, headers=headers,
                       stream=True, timeout=60) as r:
        # 鉴权/权限类错误通常直接非200
        if r.status_code != 200:
            raise RuntimeError("HTTP {}: {}".format(r.status_code, r.text[:600]))
        for raw in r.iter_lines():
            if not raw:
                continue
            line = raw.decode("utf-8", "ignore").strip()
            if not line.startswith("data:"):
                continue
            body = line[5:].strip()
            if not body:
                continue
            try:
                obj = json.loads(body)
            except Exception:
                continue
            data = obj.get("data")
            if data:
                pcm += base64.b64decode(data)
            code = obj.get("code")
            # 20000000=正常结束；其它非0且无音频的多半是错误
            if code not in (None, 0, 20000000) and not data:
                last_err = "code={} msg={}".format(code, obj.get("message"))

    if not pcm:
        raise RuntimeError("没收到音频数据" + ("，{}".format(last_err) if last_err else ""))

    with wave.open(out_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)                        # 16-bit
        w.setframerate(int(sample_rate))
        w.writeframes(bytes(pcm))
    return out_path


if __name__ == "__main__":
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read("config.ini", encoding="utf-8")
    v = cfg["volcano"]
    p = synthesize(
        "你好，这是一条来自豆包大模型音色的测试语音。",
        v["appid"], v["access_token"], v["resource_id"], v["speaker"],
        v.get("speech_rate", "0"), v.get("sample_rate", "24000"),
        out_path="test.wav", emotion=v.get("emotion", ""),
    )
    print("已生成:", p)

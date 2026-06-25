# 微信「配文字 → 豆包读 → 一键发语音气泡」

把剪贴板里的文字用火山引擎（豆包）TTS 合成语音，经虚拟声卡喂给微信麦克风，
脚本自动按住「按住说话」录完松手，发出**真正的语音气泡**。

## 原理
```
剪贴板文字 → 火山TTS生成wav → 播放到 VB-CABLE(虚拟麦克风)
          → 微信麦克风=CABLE Output 录到这段声音
          → 脚本按住"按住说话"，放完松手 → 语音气泡发出
```

## 一次性安装（4 步）

### 1. 装 Python 依赖
```powershell
cd C:\Users\xiang\doubao-wechat-voice
pip install -r requirements.txt
```

### 2. 装虚拟声卡 VB-CABLE
- 本机已检测到 VB-CABLE（`CABLE Input` 已存在），可跳过。
- 如换机器：下载 https://vb-audio.com/Cable/ ，右键 `VBCABLE_Setup_x64.exe`「以管理员身份运行」→ Install → 重启。
- 装好后会有 `CABLE Input`（播放）和 `CABLE Output`（录音）两个设备。

### 3. 把微信麦克风设成虚拟声卡
- 微信 → 设置 → 语音视频/通用 里没有麦克风选项时，改在 **Windows 设置 → 系统 → 声音 → 输入**，
  把默认输入设备临时设为 **CABLE Output**（这样微信录的就是我们播放的声音）。
- ⚠️ 这会影响其他软件的麦克风。建议发完语音后切回正常麦克风，或只在用本工具时切换。

### 4. 填配置 + 校准坐标
```powershell
copy config.example.ini config.ini
```
- 打开 `config.ini`，填火山引擎的 `appid / access_token / resource_id / speaker`
  （大模型语音合成 v3；resource_id 要和音色匹配，如 Seed TTS 2.0 音色用 `seed-tts-2.0`）。
- 截按钮图（图像识别模式，默认）：把微信聊天窗口摆好，运行
  ```powershell
  python calibrate.py
  ```
  用 **F7/F8** 框「语音切换图标」的左上/右下角 → 自动存 `voice_toggle.png`；
  先点一下语音图标让「按住 说话」出现，再用 **F9/F10** 框它 → 存 `hold_button.png`。
  这两张图放在本目录即可，`config.ini` 默认 `locate_mode=image` 直接用，窗口挪动也能找到。
  （想用老的固定坐标：把 `locate_mode` 改成 `coords` 并填 x/y。）

## 使用
```powershell
python send_voice.py
```
- 常驻后：**先复制要发的文字 → 切到目标微信聊天 → 按 `Ctrl+Alt+V`** → 自动发出语音。
- 想先单测一次：`python send_voice.py --once`
- 想单测 TTS：`python tts.py`（生成 test.wav）

## 排错
- **没声音/微信录到空白**：确认 Windows 输入设备=CABLE Output，且 config 的 output_device=CABLE Input。
- **按钮点不准**：窗口移动过就要重新 `calibrate.py`；保持微信窗口位置固定。
- **语音被截断**：调大 send_voice.py 里 mouseDown 后的 0.35s 或结尾 0.25s。
- **紧急停止**：把鼠标快速甩到屏幕左上角（pyautogui 急停）。
- **TTS 报错 code**：多半是 voice_type 没开通或 cluster 不对，按控制台改。

[English](README.md)

# PianoCoach

钢琴练习网页：显示五线谱和下落的音符，听你在电钢琴上弹的键，告诉你弹对没有。电脑和同一网络里的 iPad 都能看。

## 使用（Windows）

1. 需要 Python 和 Chrome 或 Edge。
2. 第一次先运行 `build-link.cmd`，生成 `piano-link.exe`（负责连接琴）。
3. 在 Windows 蓝牙设置里和电钢琴配对。
4. 双击 `start.cmd`。练琴时留着最小化的 Piano 窗口，网页可以关。
5. 用 iPad：在电脑网页上点“用 iPad 看谱”，会显示要打开的地址。

## 文件

- `index.html`：整个网页，中英文在“设置”里切换
- `serve.py`：在电脑上提供网页，把琴键传给 iPad
- `piano-link.cs`：通过 Windows 接收琴键，也能让琴出声
- `mic-draft.js`：麦克风功能的草稿，暂停中

谱子、录音和 iPad 地址里的密码不在这个仓库里，只存在电脑上。没有这些文件也能用，网页自带五首示例曲。

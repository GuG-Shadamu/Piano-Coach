[English](README.md)

# PianoCoach

我在学钢琴，想要一个弹错了会停下来等我的东西，就随手 vibe 了一个。音符往下掉，告诉你按哪个键、用哪根手指，按对了才继续。

很多地方是参考 [Ivory](https://ivory-app.com/) 做的，比如琴键的样子，还有表示轻重的小山。真想好好练琴的话，还是去用 Ivory 吧。我这个只是做着玩的，和他们没有关系。

![弹几小节卡农](docs/demo.gif)

弹熟了可以不让它等，直接跟着节奏走。也可以只练一只手、循环几个小节，或者放慢。蓝色是左手，橙色是右手。老弹错的小节会变红，回头练哪里一看就知道。

![练习页面，下面是踏板提示](docs/practice.jpg)

小山还在测试，默认是关的，要去“设置”里打开。山越高说明按得越重，虚线是大概该用多大力气。

![按键轻重，左手比建议的轻了一点](docs/touch.jpg)

自带五首示例曲，也能导入自己的谱子，支持 MusicXML、MXL 和 MIDI。手上只有照片或 PDF 的话，导入页面里有一段说明，连图一起发给 AI，再把它的回答粘贴回来。AI 会看错音，导入后最好对一遍。

![选歌页面](docs/songs.jpg)

## 怎么用

目前只支持 Windows。需要 Python、Chrome 或 Edge，还有一台带蓝牙的电钢琴。我只在自己的 Roland NUVOLA-GX 上试过。

1. 从 [Releases](https://github.com/GuG-Shadamu/Piano-Coach/releases) 下载 zip，解压。
2. 在 Windows 的蓝牙设置里连上琴。
3. 双击 `start.cmd`。会有一个最小化的 Piano 窗口，练琴的时候别关它。

如果是直接下载的源代码，要先运行一次 `build-link.cmd`，生成连琴用的 `piano-link.exe`。

想在 iPad 上看谱，就在电脑网页上点“用 iPad 看谱”（琴连上以后，这里显示的是“琴已连上”），然后在 iPad 上打开它给的地址。Windows 问防火墙的时候要允许专用网络，不然 iPad 连不上。

导入的谱子和练习记录只存在当前这个浏览器里，在 iPad 上练就在 iPad 上导入。不用注册账号。乐谱符号的字体是从 Google Fonts 加载的，你的谱子不会传出去。

## 代码

整个网页就是 `index.html`。`serve.py` 负责打开网页、把按键传给 iPad，`piano-link.cs` 负责从琴那边接收按键。`mic-draft.js` 是用麦克风听琴的半成品，先放着了。

[MIT 许可证](LICENSE)

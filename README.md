# Prism 63 · 万相

一朵火云从海面升起。镜头一直在走，画面先变成字符雨，又散作纸鹤、油彩、光丝和熔岩。到第 22.5 秒，连续 24 帧，每帧换一种画法。

**One continuous shot, 63 visual styles.** Python and GLSL drive a shared scene, an animated room and a synthesized stereo score. [English quick start](#english-quick-start) · [63 种画法总览](docs/atlas.jpg) · [Codex Skill](.agents/skills/prism63/SKILL.md)

![第 510 帧的六种画法，体积火云、水墨、光丝、木版画、纸鹤和日蚀](docs/looks.jpg)

上图固定在第 510 帧，只切换画法。复用同一个时钟、相机和云体，可以让下一种画法接着上一帧生长。

## 先试一帧

需要 Python 3.11 或更高版本、支持 OpenGL 4.3 的显卡及驱动。导出完整视频还需要带有 libx264 和 AAC 编码器的 FFmpeg。建议在虚拟环境里运行。

```sh
git clone https://github.com/MrH0v0/prism63.git
cd prism63
python -m pip install .
python -m prism63 --list
python -m prism63 510 --override silk --width 960
```

打开 `output/510-silk.png`。换成 `ink`、`cranes`、`woodcut` 或 `eclipse`，就能比较同一时刻的不同画法。也可以按名称抽取每种画法第一次出现时的中间帧。

```sh
python -m prism63 ink stars oil mercury lanterns
```

## 用 Codex 编排镜头

仓库里有一份 [`$prism63` Skill](.agents/skills/prism63/)。在仓库根目录执行过 `python -m pip install .` 后，用 Codex 打开这个项目，试试这句话。

> 用 $prism63 把第 510 帧分别画成水墨、光丝和纸鹤，放在同一张图里。再从第 240 帧开始，用水墨 1 秒、光丝半秒、纸鹤 1 秒半做一条有原声的短片。镜头一直往前走。

想在其他项目中使用，可以把 [.agents/skills/prism63](.agents/skills/prism63/) 整个目录复制到个人技能目录下的 `prism63/`，或在 Codex 中输入以下安装请求。Skill 单独安装后仍需要在渲染用的 Python 环境中安装引擎。

> 用 $skill-installer 安装 https://github.com/MrH0v0/prism63/tree/main/.agents/skills/prism63

也可以直接运行配套脚本。第二条命令按帧数切换画法，共 72 帧。加上 `--score` 会截取原配乐中对应的 3 秒，省略它则导出无声视频。

```sh
python .agents/skills/prism63/scripts/compose.py compare ink silk cranes --frame 510 -o looks.png
python .agents/skills/prism63/scripts/compose.py clip ink:24 silk:12 cranes:36 --start 240 --score -o cut.mp4
```

## 导出影片

**闪光提示**　影片包含明亮的闪光和快速切换的画面，尤其是 22.5 至 23.5 秒之间。可以先看[静态索引](docs/atlas.jpg)。

```sh
python -m prism63 --movie --width 768
python -m prism63.check
```

完整示例为 **29.5 秒、24 fps、708 帧**，宽高比 2∶1，包含程序生成的 48 kHz 立体声音乐和音效。上面两条命令会渲染、混音，再解码检查画面、时间戳、音轨和最后 24 张单帧切换。结果都写入当前目录下的 `output/`，重复运行会覆盖同名输出。

| 文件 | 内容 |
| --- | --- |
| `prism63.mp4` | 带声音的影片 |
| `picture.mp4` · `score.wav` | 独立画面与音轨 |
| `frames.json` | 每帧的画法、时间和相机参数 |
| `atlas.jpg` | 检查脚本生成的 63 种画法索引，右侧标记首次出现的帧号 |

宽度须为 4 的倍数，最小 128。体积渲染的步长由 `--quality` 控制，数值越小采样越密。默认值为 0.79。高分辨率示例用 `python -m prism63 --movie --width 2560 --quality 0.55`。仅渲染画面用 `--picture`，单独合成声音用 `python -m prism63.sound`。

## 在自己的项目里用

```python
import cv2
from prism63.render import Prism

renderer = Prism(w=960, q=0.79)
for style in ["light", "ink", "silk", "woodcut", "cranes", "eclipse"]:
    frame = renderer.frame(510, override=style)
    cv2.imwrite(f"510-{style}.png", frame)
```

`frame()` 接受从 0 到 707 的帧号，返回从上到下排列的 BGR 字节数组。连续渲染时复用同一个 `Prism` 实例，着色器程序和纹理也会复用。水墨会读取上一帧的颜料状态，从中间某帧直接开始会得到不同的晕染效果。

| 想改什么 | 从这里开始 |
| --- | --- |
| 切换顺序、节奏、返场 | [cues.py](prism63/cues.py) 中的 `GROUPS` 和 `REPRISE` |
| 镜头运动、云体形状 | [timeline.py](prism63/timeline.py)、[fire.glsl](prism63/shaders/fire.glsl) |
| 字符、笔触和不同材质 | [art.frag](prism63/shaders/art.frag)、[express.frag](prism63/shaders/express.frag)、[shaders/](prism63/shaders/) |
| 点云、纸鹤、光丝等几何绘制 | [base.py](prism63/base.py)、[render.py](prism63/render.py) |
| 房间、人物、椅子 | [studio.py](prism63/studio.py) |
| 配乐和音效 | [sound.py](prism63/sound.py) |

63 个名字对应 63 种视觉处理。它们共享体积渲染产生的颜色、覆盖度、亮度、深度和尘雾数据。部分几何效果还会直接采样云体函数。要换成新的主体，优先替换这些数据和几何采样，保留后续材质、时间线和编码流程。改剪辑顺序时保持 `PASSES` 的编号稳定，着色器用这些编号分派画法。

## 环境说明

- 在 Windows、Python 3.11 和 NVIDIA GeForce RTX 4060 Laptop 上验证。无显示器的 Linux 环境可尝试设置 `PRISM_GL_BACKEND=egl`，需要支持 OpenGL 4.3 的 EGL 驱动。
- 字体从本机加载。可将环境变量 `PRISM_CJK_FONT` 设为中文字体的完整路径。缺少可用中文字体时，活字、印章和屏幕文字会回退到拉丁字符。
- 全部场景、动画和配乐在本地生成。无需模型服务、API 密钥、录屏、音效采样包或预渲染视频。公开示例在室内镜头结束，屏幕使用 Prism 63 星芒图案。

## English quick start

The [Prism 63 Codex skill](.agents/skills/prism63/SKILL.md) includes a comparison sheet generator and a clip editor. Try asking `$prism63` to compare ink, silk and paper cranes at frame 510, then render a three-second scored clip starting at frame 240. The camera keeps moving through each cut.

Use Python 3.11+, OpenGL 4.3 and FFmpeg with libx264 and AAC. From the repository root, install with `python -m pip install .`. Run `python -m prism63 --list` to see style names, then `python -m prism63 510 --override silk` for one still. Render the film with `python -m prism63 --movie --width 768` and verify it with `python -m prism63.check`. Files are written under `output/`.

**Flashing lights and rapid cuts** occur in the movie, including 24 different looks in one second. The [static atlas](docs/atlas.jpg) shows every style without animation.

[MIT License](LICENSE) · MrH0v0

# Prism 63 · 万相

一颗恒星收缩成亮点，爆发后，星壳化成光丝、水墨、字符雨和纸鹤。画法越换越快，直到每帧都不同。最后五秒，镜头拉远，露出星云的外环。

**Two films, 63 visual styles, one continuous shot per film.** [English quick start](#english-quick-start) · [超新星图鉴](docs/supernova-atlas.jpg) · [火云图鉴](docs/atlas.jpg) · [Codex Skill](.agents/skills/prism63/SKILL.md)

![超新星的恒星、激波和余辉，取自第 33、96、650 帧](docs/supernova.jpg)

Prism 63 用 Python 和 GLSL 在本地生成画面与立体声。选择 `supernova` 可以渲染《超新星 · 余辉》，留空则沿用海上火云 `fire`。两个场景共用 63 种画法，各有自己的镜头、切点和乐曲。无需外部视频、音乐采样或 API 密钥。

## 先试一帧

需要 Python 3.11+、支持 OpenGL 4.3 的驱动和显卡。导出影片还需带 libx264 和 AAC 的 FFmpeg。建议在虚拟环境中安装。

```sh
git clone https://github.com/MrH0v0/prism63.git
cd prism63
python -m pip install .
python -m prism63 --scene supernova --list
python -m prism63 --scene supernova 33 96 650 --width 1280
```

打开 `output/supernova/` 查看三张图。想把同一帧画成水墨，可用 `python -m prism63 --scene supernova 470 --override ink`。想看每种画法第一次出场时的中间帧，可用 `python -m prism63 --scene supernova ink stars oil`。

原来的命令仍然可用。下图固定在火云第 510 帧，只换画法。

![火云的体积渲染、水墨、光丝、木版画、纸鹤和日蚀](docs/looks.jpg)

```sh
python -m prism63 510 --override silk --width 960
```

## 导出影片

**闪光提示**　两部影片都有强闪光和快速切换。可先看[超新星静态图鉴](docs/supernova-atlas.jpg)和[火云静态图鉴](docs/atlas.jpg)。

每部影片时长 29.5 秒，共 708 帧，24 fps，宽高比 2∶1。渲染和校验时选同一场景。两个输出目录相互独立，重复渲染同一场景会覆盖该场景的同名文件。

| 场景 | 画面节点 | 逐帧切换 | 带原声的影片 |
| --- | --- | --- | --- |
| `supernova` | 第 72 帧爆发，120 帧切入光丝，588 帧回到星云 | 23.5–24.5 秒 | `output/supernova/supernova.mp4` |
| `fire`（默认） | 第 18 帧点亮，240 帧云柱成形，564 帧后退入室 | 22.5–23.5 秒 | `output/prism63.mp4` |

### 超新星 · 余辉

```sh
python -m prism63 --scene supernova --movie --width 768
python -m prism63.check --scene supernova
```

### 海上火云

```sh
python -m prism63 --movie --width 768
python -m prism63.check
```

将宽度换成 `2560` 可渲染 2560 × 1280 的正片。宽度至少 128 且为 4 的倍数。`--quality` 控制体积采样步长，值越小采样越密，超新星默认 0.55，火云默认 0.79。

每个目录内还有 `picture.mp4`（无声画面）、`score.wav`（48 kHz 立体声）及 `frames.json`（逐帧画法和相机参数）。校验器解码影片，检查时间戳和音轨，再重绘逐帧切换的 24 帧比对，生成 `atlas.jpg`。图鉴右下角的帧号表示首次出场时间。

只渲染画面用 `--picture` 代替 `--movie`。单独合成超新星原声用 `python -m prism63.sound --scene supernova`，火云原声用 `python -m prism63.sound`。

## 用 Codex 编排镜头

安装引擎后，用 Codex 打开仓库即可使用 [`$prism63` Skill](.agents/skills/prism63/)。也可以把 [.agents/skills/prism63](.agents/skills/prism63/) 整个目录复制到个人技能目录下的 `prism63/`，或请求 Codex 安装它。

> 用 $skill-installer 安装 https://github.com/MrH0v0/prism63/tree/main/.agents/skills/prism63

> 用 $prism63 把超新星第 470 帧分别画成体积星云、水墨和光丝，放在同一张图里。再从第 60 帧开始，用体积星云 1 秒、光丝半秒、纸鹤 1 秒半，做一条有原声的连续短片。

配套脚本接受英文 ID 或中文名。`compare` 固定时刻，`clip` 保持时间推进。每段按帧数计长。`--score` 截取当前场景对应时段的原声并淡入淡出，原有重音随源时间保留。

```sh
python .agents/skills/prism63/scripts/compose.py compare light ink silk --scene supernova --frame 470 -o looks.png
python .agents/skills/prism63/scripts/compose.py clip light:24 silk:12 cranes:36 --scene supernova --start 60 --score -o nova.mp4
python .agents/skills/prism63/scripts/compose.py clip ink:24 silk:12 cranes:36 --start 240 --score -o fire.mp4
```

## 在自己的项目里用

```python
import cv2
from prism63.render import Prism

renderer = Prism(w=960, scene="supernova")
for style in ["light", "ink", "silk", "woodcut", "cranes", "eclipse"]:
    frame = renderer.frame(470, override=style)
    cv2.imwrite(f"470-{style}.png", frame)
```

`frame()` 接受 0 到 707 的帧号，返回从上到下排列的 BGR 字节数组。每个场景复用一个 `Prism` 实例即可共享纹理和着色器。水墨会读取前一帧的颜料，单张水墨与连续晕染的结果可能略有不同。

| 想改什么 | 从这里开始 |
| --- | --- |
| 火云和超新星各自的节奏 | [cues.py](prism63/cues.py)、[supernova.py](prism63/supernova.py) |
| 恒星、激波、气体和暗尘 | [nova.frag](prism63/shaders/supernova/nova.frag)、[matter.glsl](prism63/shaders/supernova/matter.glsl) |
| 日珥与亮丝、星空和光晕 | [超新星着色器](prism63/shaders/supernova/) |
| 火云形状、室内镜头 | [timeline.py](prism63/timeline.py)、[fire.glsl](prism63/shaders/fire.glsl)、[studio.py](prism63/studio.py) |
| 画法与几何采样 | [render.py](prism63/render.py)、[base.py](prism63/base.py)、[shaders/](prism63/shaders/) |
| 合成器与两首乐曲 | [instruments.py](prism63/instruments.py)、[fire_score.py](prism63/fire_score.py)、[supernova_score.py](prism63/supernova_score.py) |

材质读取体积渲染生成的颜色、覆盖度、亮度和尘雾数据，部分画法还会采样几何表面。两个场景在着色器编译时选择不同的场与几何函数。修改剪辑顺序时保留 `PASSES` 编号，着色器用它们分派画法。运行 `python -m unittest discover -s tests -v` 可在无显卡环境下核对场景选择、时间线和样式列表。

## 环境说明

- 在 Windows、Python 3.11 和 NVIDIA GeForce RTX 4060 Laptop 上验证。无显示器的 Linux 环境可尝试设置 `PRISM_GL_BACKEND=egl`，需要支持 OpenGL 4.3 的 EGL 驱动。
- 字体从本机加载。可将环境变量 `PRISM_CJK_FONT` 设为中文字体的完整路径。缺少可用中文字体时，活字、印章和屏幕文字会回退到拉丁字符。

## English quick start

Install Python 3.11+, an OpenGL 4.3 driver and FFmpeg with libx264 and AAC. Run `python -m pip install .` from the repository root. Both films contain **bright flashes and rapid cuts**. See the static galleries for [Supernova](docs/supernova-atlas.jpg) and [Fire](docs/atlas.jpg).

Use `python -m prism63 --scene supernova --list` to see the 63 looks and their first frames. Render with `python -m prism63 --scene supernova --movie --width 768`, then run `python -m prism63.check --scene supernova`. The scored film is written to `output/supernova/supernova.mp4`. Omit `--scene supernova` from both commands to render and verify the original fire cloud film in `output/`.

The [Codex skill](.agents/skills/prism63/SKILL.md) includes a comparison sheet generator and a clip editor. Both accept `--scene supernova`. With `--score`, the editor synthesizes the selected scene's music and takes the exact excerpt that corresponds to your source frames.

[MIT License](LICENSE) · MrH0v0

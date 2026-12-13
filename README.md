# Prism 63 · 万相

蓝白色的恒星被拉出一条长尾。它绕过黑洞，碎成水墨、字符和纸鹤。最后一圈，24 种画法在一秒内闪过。第 25 秒，星核没入光环，音乐也跟着收住。

**Three films, 63 visual styles, one continuous shot per film.** [English quick start](#english-quick-start) · [黑洞图鉴](docs/blackhole-atlas.jpg) · [超新星图鉴](docs/supernova-atlas.jpg) · [火云图鉴](docs/atlas.jpg) · [Codex Skill](.agents/skills/prism63/SKILL.md)

![《最后一圈》中的恒星拖尾、绕行与吸积盘余晖，取自第 64、338、641 帧](docs/blackhole.jpg)

Prism 63 用 Python 和 GLSL 在本地合成画面和立体声。三个场景共用 63 种画法，各有自己的镜头、切点和乐曲。无需外部视频、音乐采样或 API 密钥。

## 先试一帧

需要 Python 3.11+、支持 OpenGL 4.3 的驱动和显卡。导出影片还需带 libx264 和 AAC 的 FFmpeg。建议在虚拟环境中安装。

```sh
git clone https://github.com/MrH0v0/prism63.git
cd prism63
python -m pip install .
python -m prism63 --scene blackhole --list
python -m prism63 --scene blackhole 338 --width 1280
```

打开 `output/blackhole/338.png` 看恒星绕过吸积盘。用 `python -m prism63 --scene blackhole 338 --override ink` 看同一帧的水墨版。若改用画法名，例如 `python -m prism63 --scene blackhole ink stars oil`，每种画法会各取首次出场段的中间帧。

## 导出影片

**闪光提示**　三部影片都有强闪光和快速切换。可以先看上方的静态图鉴。

每部影片时长 29.5 秒，共 708 帧，24 fps，宽高比 2∶1。渲染和校验时选同一场景。三个场景分开输出，重复渲染会覆盖该场景的同名文件。

| 场景 | 画面节点 | 逐帧切换 | 带原声的影片 |
| --- | --- | --- | --- |
| `blackhole` | 第 64 帧拖尾，338 帧绕盘，564 帧进入最后一圈，600 帧吞没 | 22.5–23.5 秒 | `output/blackhole/blackhole.mp4` |
| `supernova` | 第 72 帧爆发，120 帧切入光丝，588 帧回到星云 | 23.5–24.5 秒 | `output/supernova/supernova.mp4` |
| `fire`（默认） | 第 18 帧点亮，240 帧云柱成形，564 帧后退入室 | 22.5–23.5 秒 | `output/prism63.mp4` |

### 黑洞吞噬恒星 · 最后一圈

```sh
python -m prism63 --scene blackhole --movie --width 768
python -m prism63.check --scene blackhole
```

引力透镜使用预先积分的光线路径表。恒星、碎片流和配乐共用轨道曲线，星核绕行时会带动音高和左右声像。瓦解时间、形变与亮度经过艺术处理。

### 超新星 · 余辉

![超新星的恒星、激波和余辉，取自第 33、96、650 帧](docs/supernova.jpg)

```sh
python -m prism63 --scene supernova --movie --width 768
python -m prism63.check --scene supernova
```

### 海上火云

![火云第 510 帧的体积渲染、水墨、光丝、木版画、纸鹤和日蚀](docs/looks.jpg)

```sh
python -m prism63 --movie --width 768
python -m prism63.check
```

### 画质与输出文件

将宽度换成 `2560` 可渲染 2560 × 1280 的正片。宽度至少 128 且为 4 的倍数。`--quality` 控制采样步长，值越小采样越密。黑洞和超新星默认为 0.55，火云为 0.79。黑洞场景调整的是光线路径表的角度步长，最多采样 2560 行。

每个目录内还有 `picture.mp4`（无声画面）、`score.wav`（48 kHz 立体声）及 `frames.json`（逐帧画法和相机参数）。校验器解码影片，检查时间戳和音轨，再重绘逐帧切换的 24 帧比对，生成 `atlas.jpg`。图鉴右下角的帧号表示首次出场时间。

只渲染画面用 `--picture` 代替 `--movie`。单独合成配乐用 `python -m prism63.sound --scene blackhole`，也可将场景换成 `supernova` 或 `fire`。

## 用 Codex 编排镜头

安装引擎后，用 Codex 打开仓库即可使用 [`$prism63` Skill](.agents/skills/prism63/)。也可以把 [.agents/skills/prism63](.agents/skills/prism63/) 整个目录复制到个人技能目录下的 `prism63/`，或请求 Codex 安装它。

> 用 $skill-installer 安装 https://github.com/MrH0v0/prism63/tree/main/.agents/skills/prism63

> 用 $prism63 把黑洞吞噬恒星的第 338 帧分别画成引力透镜、水墨和光丝，放在同一张图里。再从第 540 帧开始，光丝和纸鹤各半秒，接三秒引力透镜，保留原声。

配套脚本接受英文 ID 或中文名。`compare` 固定时刻，`clip` 保持时间推进。每段按帧数计长。`--score` 截取当前场景对应时段的原声并淡入淡出，原有重音随源时间保留。

```sh
python .agents/skills/prism63/scripts/compose.py compare light ink silk --scene blackhole --frame 338 -o looks.png
python .agents/skills/prism63/scripts/compose.py clip silk:12 cranes:12 light:72 --scene blackhole --start 540 --score -o orbit.mp4
python .agents/skills/prism63/scripts/compose.py clip light:24 silk:12 cranes:36 --scene supernova --start 60 --score -o nova.mp4
python .agents/skills/prism63/scripts/compose.py clip ink:24 silk:12 cranes:36 --start 240 --score -o fire.mp4
```

## 在自己的项目里用

```python
import cv2
from prism63.render import Prism

renderer = Prism(w=960, scene="blackhole")
for style in ["light", "ink", "silk", "woodcut", "cranes", "eclipse"]:
    frame = renderer.frame(338, override=style)
    cv2.imwrite(f"338-{style}.png", frame)
```

`frame()` 接受 0 到 707 的帧号，返回从上到下排列的 BGR 字节数组。每个场景复用一个 `Prism` 实例即可共享纹理和着色器。水墨会读取前一帧的颜料，单张水墨与连续晕染的结果可能略有不同。

| 想改什么 | 从这里开始 |
| --- | --- |
| 黑洞镜头、切点和恒星轨道 | [blackhole.py](prism63/blackhole.py) |
| 引力透镜、吸积盘、碎片流 | [rays.py](prism63/rays.py)、[黑洞着色器](prism63/shaders/blackhole/) |
| 火云和超新星各自的节奏 | [cues.py](prism63/cues.py)、[supernova.py](prism63/supernova.py) |
| 恒星、激波、气体和暗尘 | [nova.frag](prism63/shaders/supernova/nova.frag)、[matter.glsl](prism63/shaders/supernova/matter.glsl) |
| 日珥与亮丝、星空和光晕 | [超新星着色器](prism63/shaders/supernova/) |
| 火云形状、室内镜头 | [timeline.py](prism63/timeline.py)、[fire.glsl](prism63/shaders/fire.glsl)、[studio.py](prism63/studio.py) |
| 画法与几何采样 | [render.py](prism63/render.py)、[base.py](prism63/base.py)、[shaders/](prism63/shaders/) |
| 合成器与三首乐曲 | [instruments.py](prism63/instruments.py)、[blackhole_score.py](prism63/blackhole_score.py)、[fire_score.py](prism63/fire_score.py)、[supernova_score.py](prism63/supernova_score.py) |

材质读取各场景生成的颜色、覆盖度、亮度和尘雾数据，部分画法还会采样几何表面。三个场景在着色器编译时选择不同的场与几何函数。修改剪辑顺序时保留 `PASSES` 编号，着色器用它们分派画法。运行 `python -m unittest discover -s tests -v` 可在无显卡环境下核对场景选择、时间线和样式列表。

## 环境说明

- 在 Windows、Python 3.11 和 NVIDIA GeForce RTX 4060 Laptop 上验证。无显示器的 Linux 环境可尝试设置 `PRISM_GL_BACKEND=egl`，需要支持 OpenGL 4.3 的 EGL 驱动。
- 字体从本机加载。可将环境变量 `PRISM_CJK_FONT` 设为中文字体的完整路径。缺少可用中文字体时，活字、印章和屏幕文字会回退到拉丁字符。

## English quick start

Install Python 3.11+, an OpenGL 4.3 driver and FFmpeg with libx264 and AAC. Run `python -m pip install .` from the repository root. All three films contain **bright flashes and rapid cuts**. Browse the static galleries for [Last Orbit](docs/blackhole-atlas.jpg), [Supernova](docs/supernova-atlas.jpg) and [Fire](docs/atlas.jpg).

Run `python -m prism63 --scene blackhole --list` to see all 63 looks and their first frames. Render Last Orbit with `python -m prism63 --scene blackhole --movie --width 768`, then run `python -m prism63.check --scene blackhole`. Find the scored film at `output/blackhole/blackhole.mp4`. Change `blackhole` to `supernova` for Afterlight or omit the scene option for Fire.

The [Codex skill](.agents/skills/prism63/SKILL.md) includes a comparison sheet generator and a clip editor. Both accept `--scene blackhole`, `--scene supernova` and `--scene fire`. With `--score`, the editor synthesizes the selected scene's music and takes the exact excerpt that corresponds to your source frames.

[MIT License](LICENSE) · MrH0v0

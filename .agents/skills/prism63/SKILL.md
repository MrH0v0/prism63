---
name: prism63
description: 用 Prism 63（万相）渲染黑洞吞噬恒星、超新星爆发或火云。适合让同一个镜头接续多种画法、比较同帧风格、剪带原声的片段，或复现和校验 29.5 秒的 63 种画法影片。Use for Prism 63 black hole tidal disruption, supernova and fire cloud animations, matched stills and scored clips.
---

# Prism 63 · 万相

先选场景，再区分同帧比较和连续剪辑。黑洞吞噬恒星、潮汐瓦解、吸积盘或《最后一圈》用 `--scene blackhole`。恒星坍缩后爆发、星云余辉用 `--scene supernova`。海上火云用默认的 `fire`。选定场景后，列画法、渲染、剪辑、配乐和校验都传入相同的场景参数。

## 运行位置

用将要渲染的 Python 执行 `python -m prism63 --scene blackhole --list`。输出包含英文 ID、中文名和该场景的首次出场帧。找不到模块或不识别场景参数时，在 [Prism 63](https://github.com/MrH0v0/prism63) 0.3.0 或更新版本的仓库根目录用同一解释器运行 `python -m pip install .`。单独复制 Skill 仍需安装引擎。

下文的 `<script>` 指本 Skill 目录中的 [scripts/compose.py](scripts/compose.py)，运行前解析为实际路径。仓库内可用 `.agents/skills/prism63/scripts/compose.py`。需要 Python 3.11+、OpenGL 4.3，视频还需带 libx264 的 FFmpeg，配乐视频还需 AAC。

## 选帧

三部片都为 24 fps，源帧范围 0–707。相同画法在各片中的出场时间不同。水墨沿用上一帧的颜料，单帧和连续晕染可能略有差异。

| 场景 | 推荐时刻 | 逐帧切换 | 收尾 |
| --- | --- | --- | --- |
| `blackhole` | 64 蓝星拖尾，338 星核绕盘，570 最后一圈，600 吞没闪光 | 540–563 | 564 起回到引力透镜，641 可见余晖 |
| `fire` | 18 点亮，240 云柱，510 完整火云 | 540–563 | 564 起镜头后退入室 |
| `supernova` | 33 恒星，70 收缩，72 爆发，96 激波，300 星壳，470 多画法对比 | 564–587 | 588 起余辉，650 可见完整外环 |

用户指定了画法就沿用其顺序。纸墨可选 `ink pencil woodcut`，发光线条可选 `mesh silk neon`，实体材质可选 `mercury porcelain lava`，物件聚散可选 `blossom cranes lanterns`。`light` 在黑洞、超新星和火云中依次对应「引力透镜」「体积星云」「体积火云」。

## 渲染和剪辑

```sh
python -m prism63 --scene blackhole 64 338 641 --width 1280
python "<script>" compare 引力透镜 水墨 光丝 --scene blackhole --frame 338 -o orbit.png
python "<script>" clip 光丝:12 纸鹤:12 引力透镜:72 --scene blackhole --start 540 --score -o orbit.mp4
python -m prism63 510 --override silk --width 960
python -m prism63 --scene supernova 33 96 650 --width 1280
python "<script>" compare light ink silk --scene supernova --frame 470 -o nova.png
python "<script>" clip 体积星云:24 光丝:12 纸鹤:36 --scene supernova --start 60 --score -o nova.mp4
python "<script>" clip 水墨:24 光丝:12 纸鹤:36 --start 240 --score -o fire.mp4
```

同帧比较用 `compare`，所有格子共用一个帧号。按名称调用 `python -m prism63 ink silk` 则各取首次出场段的中间帧。只换画法时用 `--override`。两图并排时确认格子上的帧号一致。

连续镜头用 `clip`。用 `画法:帧数` 或 `--hold 12` 指定停留时间，逐帧换画法用 `--hold 1`。按累计切点取整，开始帧加总帧数不超过 708。`--score` 合成所选场景的原声，截取对应时间并淡入淡出。它保留原片重音。用户要求按新切点重新配乐时，另编重音或重写场景配乐。用户提供音乐时先出无声版，再按要求混音。

宽高比为 2∶1，`--width` 至少 128 且为 4 的倍数。脚本拒绝覆盖同名输出。自定义片段用 ffprobe 或解码器核对画幅、帧数、时长和音轨，抽查切点两侧的画面。

## 导出整片

在独立工作目录运行。超新星把两处 `blackhole` 换成 `supernova`，火云省略两处 `--scene blackhole`。

```sh
python -m prism63 --scene blackhole --movie --width 768
python -m prism63.check --scene blackhole
```

黑洞输出 `output/blackhole/blackhole.mp4`，超新星输出 `output/supernova/supernova.mp4`，火云输出 `output/prism63.mp4`。校验后可在各自目录取 `atlas.jpg`。原生命令会覆盖该场景的同名文件。展示含强闪光或快速切换的影片前先提示用户。

调整完整时间线时，黑洞编辑 `prism63/blackhole.py`（轨道同时驱动配乐的声像和音高），火云编辑 `prism63/cues.py`，超新星编辑 `prism63/supernova.py`。保留 `PASSES` 的画法编号。换成新主体时，注意材质同时依赖体积场和几何采样。

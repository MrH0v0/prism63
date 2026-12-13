---
name: prism63
description: 用 Prism 63（万相）渲染程序化火云动画。适用于比较同一帧的多种画法、按节拍接续 63 种风格、导出带原声的短片，或复现并校验 29.5 秒示例。Use for Prism 63 stills, style comparisons and continuous animation cuts.
---

# Prism 63 · 万相

先判断用户要比较同一时刻，还是要让同一个镜头往前走。固定时刻用 `compare`，连续切换用 `clip`，复现整片用引擎原生命令。普通渲染无需改动引擎或重写着色器。

## 运行位置

下文的 `<script>` 指本 Skill 目录中的 [scripts/compose.py](scripts/compose.py)。执行前解析成实际路径。若 Skill 与仓库一起使用，可直接从仓库根目录运行 `python .agents/skills/prism63/scripts/compose.py`。

用将要渲染的 Python 执行 `python -m prism63 --list`，获取当前版本的英文 ID、中文名和首次出场帧。若找不到模块，在 [Prism 63 仓库](https://github.com/MrH0v0/prism63) 根目录用该解释器运行 `python -m pip install .`。独立安装 Skill 时也需要引擎。使用 Python 3.11+、OpenGL 4.3，视频还需 FFmpeg 和 libx264，配乐需要 AAC。

## 选画法与时刻

- 清楚表达具体画法时沿用用户顺序。描述偏氛围时，纸墨留白可选 `ink pencil woodcut`，冷色发光可选 `mesh silk neon`，实体材质可选 `mercury porcelain lava`，物件聚散可选 `blossom cranes lanterns`。
- 帧号从 0 到 707。第 18 帧点亮，约第 240 帧云柱已经清晰，第 510 帧适合看完整轮廓。第 540–563 帧是原片的逐帧切换，564 帧后回到写实镜头并后退入室。
- 同帧对比必须共用源帧号。引擎命令 `python -m prism63 ink silk` 会分别取两个画法各自的中间帧，适合看原片选帧。水墨会沿用前一帧的颜料，单张水墨和连续晕染可能略有差异。

## 出图与剪辑

```sh
python -m prism63 510 --override silk --width 960
python "<script>" compare ink silk cranes --frame 510 -o looks.png
python "<script>" clip 水墨:24 光丝:12 纸鹤:36 --start 240 --score -o cut.mp4
```

脚本接受英文 ID 和 `--list` 列出的中文名。宽高比为 2∶1，`--width` 是单帧宽度，至少 128 且须为 4 的倍数。脚本拒绝覆盖同名文件，重复试验换一个输出名。

短片按 24 fps 计算。每段用 `画法:帧数`，或用 `--hold 12` 为未标时长的画法指定半秒，默认每段 24 帧。需要逐帧接力时用 `--hold 1`。按累计切点取整，保证总帧数等于目标秒数乘 24 后的四舍五入值。起始帧加总帧数不能超过 708。切换时只换画法，保留连续的源帧和镜头。上例从 240 到 311 帧，共 3 秒。

`--score` 在临时目录合成原片音轨，按源时间截取并淡入淡出。音乐仍按原片编排，不会自动为新的切点重写重音。省略该参数得到无声短片。用户指定自己的配乐时先出无声版，再按要求混音。

## 复现和验收

需要完整原片时，在独立工作目录用已安装的引擎执行下列命令。原生命令会覆盖 `output/` 中同名文件。

```sh
python -m prism63 --movie --width 768
python -m prism63.check
```

交付 `output/prism63.mp4` 和按需生成的 `output/atlas.jpg`。检查脚本只适用于完整原片。自定义短片用 `ffprobe` 或解码器核对分辨率、总帧数、时长和是否有预期音轨，抽看切点前后各一帧。对比图检查每格是否标着同一个帧号。展示有强闪光或快速切换的片段时提前说明。

如果要替换整个主体，先说明内置画法依赖云体数据与几何采样。引擎里的 `--override` 只用于单帧换画法。修改原片切换顺序时编辑 `prism63/cues.py` 的 `GROUPS` 和 `REPRISE`，保留 `PASSES` 的编号映射。

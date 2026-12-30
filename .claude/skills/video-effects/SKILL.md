---
name: video-effects
description: 给 Minecraft 视频做剪辑特效、转场、变速、卡点、音效和节奏，并直接渲染出成片。只要提到特效、转场、剪辑、甩镜、推进、方块转场、翻页、抽出照片、淡出、碎屏、劈开、蓝图、变速、快进、卡点、踩点、配乐、音效、节奏太慢、太无聊、一直在走廊、画面闪、运动模糊，或者要做新一集、重做 B 段、出样片，都先用这个 skill，即使用户没有说“特效”两个字。Use for editing effects, transitions, whip pan, zoom, block wave, blueprint reveal, speed ramps, beat sync, sound design, pacing and flicker checks for any video in this repo.
---

# 剪辑特效

把渲染好的镜头和实录剪成有节奏、有转场、有音效的成片。写一张分镜表，`scripts/timeline.py` 一次合成画面和声音，`scripts/check_video.py` 负责挑毛病。

- 想知道某个特效的参数、坑、验证情况：读 `references/effects.md`
- 要定节奏、卡点、调声音：读 `references/rhythm-sound.md`
- 想核对某条结论的出处：读 `references/sources.md`
- 怎么在游戏里拍镜头（运镜、开灯、搭建、剖面）：用 `build-showcase` skill
- 怎么剪实录（哪些保留、哪些倍速）：用 `gameplay-recording-edit` skill
- 每个特效长什么样：看 `assets/effects_strip.jpg`（一行一个特效，连续 9 帧）或 `assets/effects_sampler_720p.mp4`（31 秒，带音效）

## 四条原则

1. **特效要有理由。** 转场用来说明“换地方了”“时间过去了”“这两样东西在对比”。电影里约 99% 的剪辑点是直接切，所以段落内部直接切，重转场只留给换段落的地方。每个剪辑点都放特效，观众很快就麻木了。
2. **每一幕都要看清，但不赖着不走。** 时长照下面的表定。用户的要求是：不要在一个地方停太久，闪回也不要太短。
3. **走廊不是内容。** 用变速冲过去，或者直接切掉。用户嫌过连续走廊浪费时间。
4. **画面和声音一起设计。** 转场的观感有一半来自声音，最响的一下要落在剪辑点上。

## 每一镜停多久

| 镜头 | 秒 |
|---|---|
| 开场全景 | 4–6 |
| 房间主镜头 | 3–5 |
| 细节特写 | 1.5–2.5 |
| 闪回、对比插入 | 不短于 1.5，最好 2 |
| 走廊、过路 | 1–2，用变速 |
| 超过 6 秒 | 只在画面里一直有新变化时，例如搭建、开灯、角色在做事 |

这些数字是从视觉研究推出来的经验值，不是行业标准，推导过程在 `references/rhythm-sound.md`。

## 流程

所有命令都在仓库根目录运行。先装依赖：`pip install opencv-python-headless numpy librosa pillow`，另外需要 ffmpeg。

1. **看素材。** 把每段素材铺成一张图，记下每个镜头最好看的 3–5 秒，以及画面往哪个方向动。
   ```bash
   python3 .claude/skills/video-effects/scripts/check_video.py 视频.mp4 --sheet sheet.jpg      # 视频：每秒一格
   python3 toolkit/tools/sheet.py sheet.jpg 6 320 $(ls 帧目录/*.png | awk 'NR%30==1')          # 帧文件夹：每 30 帧一格
   ```
2. **找拍点。** 有配乐时运行：
   ```bash
   python3 .claude/skills/video-effects/scripts/beats.py 配乐.ogg 100 60 -o beats.tsv
   ```
   把它打印的 `music_in` 原样写进分镜表。
3. **写分镜表。** 格式见下一节。`assets/example_board.tsv` 用的是仓库里现成的片段，拿来就能跑。还没拍的镜头可以先写一张定点图，或者随便写个名字，会显示成灰卡。
4. **先看时间线，不渲染。** 加 `--plan`，它会列出每镜的开始、时长和扣掉转场后真正看得清的时间，并提醒太短、太长、重转场太多、素材余量不够。写了 `place` 列，还会算每处停多久、通道占几成。节奏在这一步改最便宜。
5. **出小样。** 加 `--size 640x360`，几十秒就能看到效果。改一镜只会重新渲染那一镜。
6. **质检。**
   ```bash
   python3 .claude/skills/video-effects/scripts/check_video.py 小样.mp4 --cuts 分镜.tsv --strip strip.jpg --sheet sheet.jpg
   ```
   数字通过之后，还要打开 `strip.jpg` 逐行看：有没有接缝、重影、前后方向打架。数字查不出“难看”。
7. **出正片**，再质检一遍。脚本会同时输出不带配乐的 `_no_music` 版本，放进仓库的是这一版。

声音只能靠测量来检查（响度、真峰值、最响处的位置），好不好听测不出来。交付时请用户戴耳机听一遍，不要说“听起来很好”。

## 分镜表

制表符分隔，一行一个镜头：

```
#! fps=30 size=1920x1080 src_fps=30 music=song.ogg music_in=102.953 beats=beats.tsv lead=1 lufs=-15
src	in	dur	speed	gamma	fx	trans	sfx	vol	jl	label	place	note
shots/hall	0.8	5b	1	1.25		whip:dir=left/12				大厅	大厅	吊灯
shots/corridor	0.0	1.4	1>10@0.5	1.4		cut					通道	冲过去
shots/living	2.0	4.0	1	1.15	blueprint@0.25-1.7	zoom:a=.09 .46/14				客厅	客厅	推向左边舷窗
```

- `dur` 写秒数，或者写 `5b` 表示 5 拍。写拍数时剪辑点会落在真实拍点上，并提前 `lead` 帧。
- `trans` 写在前一镜上，表示从这一镜到下一镜。`/12` 是转场总帧数。
- `dissolve`、`luma`、`blocks`、`wipe`、`slider` 要同时用到前后两镜，两段素材在剪辑点外侧都要留出转场一半的长度。
- `page`、`pull`、`fade`、`shatter`、`chop` 不用留余量：前一镜停在最后一帧，后一镜从剪辑点开始走。
- `sfx` 留空就按转场自动配音效；写 `-` 不要；写 `impact@0.6` 手动指定，时间对的是最响的那一刻。下一镜自己写了音效时，自动的那个会让位。
- `label` 会显示在画面上，`place` 写地点或正在做的事，只用来统计；过路镜头的 `place` 写“通道”。
- 每一列的完整说明在 `timeline.py` 开头。

## 选哪个特效

| 特效 | 什么时候用 | 写法 |
|---|---|---|
| 直接切 cut | 默认，同一段落内 | 留空 |
| 匹配剪辑 match cut | 前后两镜有同类东西，例如我的床和朋友的床 | 留空，用 `project.py` 把两样东西对到画面同一位置 |
| 甩镜 whip pan | 同一层的两个地方，节奏要快 | `whip:dir=left/12` |
| 推进穿过 push through | 画面里有窗、门、洞口、灯 | `zoom:a=.62 .41/14`，a 是冲向的点 |
| 柱子擦除 pillar wipe | 横移时有墙边或柱子扫过画面 | `wipe:edge=e.tsv,side=right/18` |
| 方块波 block wave | 大转折，例如 ME → FRIEND，全片一次 | `blocks/22` |
| 灯灭灯亮 blink | 时间过去，或进入昏暗的地方 | `blink/16` |
| 亮处先透 luma | 从灯火、窗户过到下一处 | `luma/20` |
| 叠化 dissolve | 安静的段落、时间流逝 | `dissolve/20` |
| 翻页 page | 跳过时间，换到下一件事 | `page:dir=left/18` |
| 抽出照片 pull | 跳过时间，离开这个画面 | `pull:dir=left/16` |
| 淡出再淡入 fade | 过了很久、天黑了 | `fade/18` |
| 碎屏 shatter | 挖穿、进到更深处，最重的一种 | `shatter/20` |
| 劈开 chop | 砍、挖这类重复动作往后跳 | `chop:deg=78/12` |
| 对比滑条 slider | 同类东西并排比 | `slider/40` |
| 蓝图扫成实景 blueprint | 介绍一个房间的结构 | fx 列 `blueprint@0.25-1.7` |
| 重拍顿一下 punch | 揭晓、高潮，落在重拍上 | fx 列 `punch@0.0` |
| 震动 shake | 东西砸下来、落地 | fx 列 `shake@0.6` |
| 变速 speed ramp | 过路，或者接到转场上 | speed 列 `1>10@0.5` |
| 快进 | 实录里重复的劳动 | speed 列 `12` |
| 定格 freeze | 笑点、吐槽 | speed 列 `0` |

开灯、搭建、剖面、拉焦、滑动变焦是在游戏里拍出来的，见 `build-showcase`。

组合时记住：

- 一条 45–60 秒的片子，重转场用 4–6 个就够，同一种最多两次。几分钟的实况也一样：第一集第三版用了 40 个，用户说“很多都是无意义的专场”，第四版只留 5 个，见 `gameplay-recording-edit` 的 `references/first-person-commentary.md`。
- 想要“剪得丰富”，先换画面的种类（地图、卡片、定格、换个机位），再考虑转场。
- 同一件事里最多一个特效转场。`place` 写成正在做的事，例如“挖煤”，`--plan` 会数出来提醒。
- 前一镜往哪边动，后一镜就往哪边动。方向相反会让人觉得撞墙。
- 变速接变速时快对快、慢对慢：前一镜结尾加速，后一镜就从快的速度开始减下来。
- 剪辑前观众正看着画面哪里，剪辑后重点就放在哪里，观众不用重新找。
- 不用旋转转场。镜头滚转最容易让人头晕。

## 必须通过的检查

- 任意一秒闪烁不超过 3 次。这关系到光敏性癫痫的安全，不能放宽。
- 真峰值低于 −1 dBTP，响度在 −14 到 −16 LUFS 之间。
- 除了特意安排的闪黑，没有黑帧和冻住的画面。
- 没有短于 1.5 秒的静态镜头；超过 6 秒的镜头说得出理由。
- 转场条图里看不到接缝、重影和方向冲突。

## 本系列的约定

- 主题是“山顶洞人”：我建得很简陋还嘴硬，朋友的洞穴非常漂亮。特效要服务这个反差。
- 沿用第一集：画面里的标签用英文，例如 ME、FRIEND；字幕和地点名用中文。
- B 段只标地点名，不写解说字幕。
- 停留的镜头运动要慢、要缓入缓出；快的部分只放在过路和转场。
- 帧率统一用 30 fps。第一集的实录是 30 fps，渲染镜头是 24 fps，混在一起运动会有顿挫，新镜头按 30 fps 拍。
- 配乐用 C418 的 Haggstrom，只加在交付给用户的版本里。音乐文件和带配乐的成片都不放进这个公开仓库。

## 常见问题

| 现象 | 原因和处理 |
|---|---|
| 快进时忽明忽暗 | 均匀抽帧正好抽到左右张望的画面。实录快进 3 倍以上默认启用智能选帧，别关掉 |
| 快进有一串重影 | 用了叠帧。改用沿运动方向的模糊，`timeline.py` 默认就是 |
| 甩镜看得出切点 | 前后方向不一致，或者太慢。总长控制在 10–14 帧 |
| 推进转场边上有镜像 | 下一镜开头缩得太多，调小 `settle` |
| 提醒“素材余量不够” | 重叠类转场两侧要多录半个转场的长度，录制时头尾各多留 1 秒 |
| 成片比目标轻 | 限幅压掉了一部分，脚本会补一次；还差很多说明原声里有个别特别响的地方，单独压低那一镜的 `vol` |

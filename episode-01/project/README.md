# 剪辑工程：片头和实况版

两条片子的全部工程文件：台词、剪辑点、特效、字幕、配乐、机位、人物动作，以及合成用的画面素材。换一台机器，跑一次准备脚本就能接着改。

| 片子 | 文件夹 | 长度 |
|---|---|---|
| 实况版「我 vs 朋友」，左右下角有两个人物说话 | `commentary/` | 97.5 秒 |
| 实况版英文长版（第四版）：原画面、原速，默认直接切，加插入镜头 | `commentary_v2/`、`inserts/` | 3 分 48 秒 |
| 片头「Where would you build your base?」 | `opening/` | 英文 36.4 秒，中文 37.7 秒 |
| 片头英文第二版（试剪）：新台词，少转场，带赌注和悬念 | `opening/open3.py`、`snd3.py` | 34.1 秒 |

成片不在仓库里，用下面的命令可以重新生成。

## 准备

需要 `git-lfs`、`ffmpeg`、Python 3，以及 `numpy`、`opencv-python`、`Pillow`。约占 3–4 GB 硬盘。

```bash
python3 episode-01/project/setup.py
```

它会做三件事：从 Mojang 官网下载原版字体、贴图和音效（这些不能放进仓库）；用 Git LFS 取回录像原片；把 `media/` 里的素材拆成一张张图。可以重复运行，做完的步骤会跳过。

## 改台词

**实况版**：改 `commentary/script.py` 开头的 `LINES`，每句一行：谁说（`me` 或 `fr`）、开始秒、结束秒、英文、中文。`[ ]` 里的词会变色，开头加 `*` 是大喊。11.5 秒以后的时间要比实际播放时间多写 1 秒（文件里有说明）。

```bash
episode-01/project/commentary/make.sh base    # 第一次，或者改了画面以后
episode-01/project/commentary/make.sh zh      # 只改了字，跑这一条就够
episode-01/project/commentary/make.sh en
```

**片头**：前 5 句在 `opening/lines.py`，后面 9 句在 `opening/open2.py` 的 `T2`。`[ ]` 是变色的词，`§§` 是被消音的词。

```bash
episode-01/project/opening/make.sh en
BLANK=1 episode-01/project/opening/make.sh zh    # 不带台词的版本
episode-01/project/opening/make3.sh              # 英文第二版，约 2 分钟
```

第二版的镜头长短在 `opening/open3.py` 的 `SEG`，台词在 `T3`。声音跟着 `SEG` 自动走，改了长短不用再改声音。先看图再渲染：`python3 opening/open3.py sheet 图.jpg 帧号 帧号 …`。为什么这样剪见 [`opening-hook.md`](../../.claude/skills/gameplay-recording-edit/references/opening-hook.md)。

成片在 `episode-01/project/res/`。4 核电脑上，实况版的 `base` 约 4 分钟，每种语言再加 3 分钟。

### 英文长版（`commentary_v2/`）

现在是第四版（3 分 48 秒）；第三版在 git 历史里。剪法和理由见 [`first-person-commentary.md`](../../.claude/skills/gameplay-recording-edit/references/first-person-commentary.md)。

全部写在 `script.py`：

- `CL` 是片段，一行一个：`(原片第几秒, 多长)` 照原速放，`('hold', …)` 定格，`('slow', …)` 慢动作，`('ins', 影片, 第几帧开始, 多长)` 是插入镜头。时长用 0.25 秒的倍数。
- `L_` 是台词，挂在片段上（片段开始后几秒，或者 `'@原片秒数'`），加长、缩短某一段不用挪别的台词。最后一个词是人物动作（`point`、`ask`、`proud`……，全部在 `perf.py` 的 `G`）。
- `SHARE` 是分屏占比，`FR` 是朋友那边放哪段，`DONE` 是左上角的清单，`ALONE` 是哪些镜头里不放角落人物。

其他文件：

- 画面就是录像本身：物品栏、血量、准星、手、小地图都在，不缩放、不防抖、不加任何晃动。只裁掉最上面一条天空（16:10 变 16:9），小地图和聊天栏由 `hud.py` 处理：地图往下挪一点，聊天里的名字换成 Caveman 和 Friend。
- `cards.py` 画地图、黑暗里的眼睛、假加载画面、时钟卡、照片、弹窗。`python3 commentary_v2/cards.py 样张.jpg` 一次看全。
- 用游戏拍的插入镜头在 `inserts/`：`owner.py` 是屋主村民三场戏，要用一个有平原村庄的世界 `TV`；`me.py` 是绿幕、三个 NO、沙发上的屋主和浴室照片，用朋友的世界 `NW`。
- 特效转场只有五个，在 `comp.py` 的 `CUT` 和 `WHOLE`。
- `calm.py` 压住徒手挖掘时手臂的闪烁，换了那几段要重跑；`flick.py 片段名` 在渲染前量闪烁。
- 菜单打开的帧列在 `data/menu.json`，片段不要碰到。

- `names.py` 列出其他文件里还在提、但 `CL` 里已经没有的片段；那些地方会被当作“不发生”。
- 新机器上先跑一次 `python3 toolkit/tools/rec_prepare.py recordings/minecraft-2026-12-28-22-22-05.mp4 episode-01/project`，它补上 `calm.py` 要用的小样；已经有的文件不会动。

改了片段的顺序或长短，按这个顺序重来。第三条拍角落人物，约 13 分钟；其他插入镜头不用重拍：

```bash
cd episode-01/project && python3 commentary_v2/calm.py && python3 commentary_v2/perf.py
```

```bash
rm -r episode-01/project/commentary_v2/out
```

```bash
episode-01/project/film.sh 960 720 _w2 NW
```

第一次做，或者改了插入镜头，还要拍这两组，然后转成 jpg：

```bash
cd episode-01/project && python3 inserts/owner.py && python3 inserts/me.py && ./film.sh 1920 1080 _o TV && ./film.sh 1920 1080 _i NW
```

```bash
cd episode-01/project && python3 commentary_v2/films_jpg.py O1 O2 O3 N1 C1 G1 F_R2 F_H2
```

最后合成。只改台词的字，跑这一条就够（先删掉 `out/` 里对应的小段，每段 120 帧）：

```bash
episode-01/project/commentary_v2/make.sh
```

## 改剪辑

都在 `commentary/script.py`，改完先跑 `make.sh base`：

| 名字 | 内容 |
|---|---|
| `ME` | 我这边的每一段：成片第几秒到第几秒，对应原片哪几秒。两点之间的比例就是倍速 |
| `SHARE` | 分屏的线：什么时候、我占多少画面（1 = 全屏）、几帧移到位 |
| `FR` | 朋友那边什么时候放哪一段 |

120 拍/分，一拍正好 15 帧，剪辑点都落在拍子上。机位、推近、震动、调色在 `commentary/comp.py`。

不渲染先看效果，下面这条把第 1400 到 1500 帧每 10 帧铺成一张图，存成 `commentary/look.jpg`：

```bash
python3 episode-01/project/commentary/strip.py look 1400:1500:10
```

## 文件

| 文件 | 作用 |
|---|---|
| `commentary/comp.py`、`caps.py`、`snd.py` | 画面合成、字幕、声音（配乐是自己编的，用原版音符盒音色） |
| `commentary/perf.py` | 左右下角两个人物的动作，按台词的时间走 |
| `commentary/films.py` | 朋友那边三段画面的机位 |
| `opening/open1.py`、`open2.py` | 片头的前半（提问、山洞、丛林、村庄）和后半（沙发、比较、标题） |
| `opening/subs.py`、`snd1.py`、`snd2.py` | 片头前半的字幕，前后两半的声音 |
| `opening/open3.py`、`snd3.py`、`make3.sh` | 片头英文第二版：画面和台词、声音、一条命令出片 |
| `opening/host.py`、`sofa_shots.py`、`title_shots.py`、`title2_shots.py`、`clip3_shots.py`、`j5.py` | 生成片头各镜头的机位和人物动作 |
| `opening/data/greeting.json` | 沙发上打招呼时两个人的走位和动作 |
| `shots/` | 每个镜头的机位 `.key`、人物动作 `.pup`、拍摄命令 `cmd_*.txt` |
| `replay/` | 读 Flashback 回放：动作、方块、把场景还原成能进的存档 |
| `media/` | 在游戏里拍好的画面，Git LFS 保存 |

## 重新拍游戏画面

只改剪辑和台词用不到。要改机位或人物动作时，先按 [`engine.md`](../../.claude/skills/build-showcase/references/engine.md) 准备好游戏，链接到 `episode-01/project/mc`，再运行对应的脚本和 `film.sh`：

```bash
python3 episode-01/project/commentary/perf.py
episode-01/project/film.sh 960 720 _w NW
```

- 存档不在仓库里。`NW` 是朋友的基地；`VC`、`VJ`、`VV` 由 `replay/mkclip.py` 从山洞、丛林、村庄的回放还原；`TR` 是片头开场用的普通世界。
- 人物动作脚本会改写 `shots/` 里的拍摄命令，原来的命令用 git 找回。
- 角落人物那一批用了 `pack off`，会一直关着光影；其他几批的第一条命令会重新打开。

## 发布前

录像里会出现玩家的游戏 ID。合成时会换成 FRIEND，死亡画面也会重画；换了素材或剪辑点以后要再查一遍。把 ID 写进 `commentary/data/word.txt`（git 会忽略这个文件），然后：

```bash
python3 episode-01/project/commentary/check_name.py 成片.mp4 0 2925
```

它把最像 ID 的 20 处存成 `work/name.jpg`，用眼睛确认。

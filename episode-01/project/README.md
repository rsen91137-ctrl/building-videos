# 剪辑工程：片头和实况版

两条片子的全部工程文件：台词、剪辑点、特效、字幕、配乐、机位、人物动作，以及合成用的画面素材。换一台机器，跑一次准备脚本就能接着改。

| 片子 | 文件夹 | 长度 |
|---|---|---|
| 实况版「我 vs 朋友」，左右下角有两个人物说话 | `commentary/` | 97.5 秒 |
| 实况版英文长版：原画面、原速，省时间的地方用转场跳过 | `commentary_v2/` | 4 分 11 秒 |
| 片头「Where would you build your base?」 | `opening/` | 英文 36.4 秒，中文 37.7 秒 |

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
```

成片在 `episode-01/project/res/`。4 核电脑上，实况版的 `base` 约 4 分钟，每种语言再加 3 分钟。

### 英文长版（`commentary_v2/`）

剪辑点写成「原片第几秒到第几秒、几倍速」，都在 `script.py` 的 `CL`；台词在 `L_`，挂在片段上（片段开始后几秒，或者 `'@原片秒数'`），所以加长、缩短某一段不用挪别的台词。每句最后一个词是人物动作（`point`、`ask`、`proud`……，全部在 `perf.py` 的 `G`）。

- 画面就是录像本身：物品栏、血量、准星、手、小地图都在，不缩放、不防抖、不加任何晃动。只裁掉最上面一条天空（16:10 变 16:9），小地图和聊天栏由 `hud.py` 处理：地图往下挪一点，聊天里的名字换成 Caveman 和 Friend。
- 全部原速，一帧接一帧。`CL` 里写的倍速只表示这一段原来有多长；`pace.py` 决定放哪几段、跳过哪几段，写进 `data/pick.npy` 和 `data/jump.json`。只有被长矛刺中的那一下是慢动作。
- 跳过时间的地方用 `trans.py` 的转场：翻页、抽出照片、淡出、碎屏、斧头劈开、方块盖满。哪个剪辑点用哪种写在 `comp.py` 的 `CUT`，音效在 `snd.py` 跟着自动放。
- 下一版要改的地方（挖煤切屏太多等）和改法，写在 [`first-person-commentary.md`](../../.claude/skills/gameplay-recording-edit/references/first-person-commentary.md) 第 8 节。
- 菜单打开的帧列在 `data/menu.json`，片段的头尾不要落在里面。
- 字幕是游戏聊天那么大的字，两个人物约占画面高度的六分之一，都放在物品栏两边。
- 朋友的皮肤前后是反的，正面看到的是头发：他转向镜头时，后脑勺朝着观众。
- 朋友那边的画面拍完后跑一次 `films_jpg.py`：转成 jpg，顺便去掉客厅镜头里贴着镜头扫过的一根灯链。
- 改了 `CL`：先跑 `motion.py`（只管脚步声）、`pace.py`，再跑 `perf.py` 并重拍两个人物，最后 `make.sh`。
- 只改台词的字：删掉 `out/` 里对应的小段（每段 120 帧）再跑 `make.sh`。

```bash
cd episode-01/project && python3 commentary_v2/motion.py && python3 commentary_v2/pace.py
```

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
| `opening/host.py`、`sofa_shots.py`、`title_shots.py`、`clip3_shots.py`、`j5.py` | 生成片头各镜头的机位和人物动作 |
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

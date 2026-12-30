# 开一集新的实况：从录像到成片

第四版的代码可以接着用，但里面有不少地方写着第一集的片段名。这一页说清楚哪些照搬、哪些重写、按什么顺序跑。

剪法看 [`first-person-commentary.md`](first-person-commentary.md)，笑点看 [`comedy-recipes.md`](comedy-recipes.md)。第一集每个文件的说明在 [`episode-01/project/README.md`](../../../../episode-01/project/README.md)。

## 1. 建工程

```bash
toolkit/tools/new_episode.sh 02
```

它建好 `episode-02/project/`，把第一集的代码复制过去；字体、贴图、音效、配乐函数和游戏用链接共用第一集的，不重复占地方。文件夹已经存在时它什么都不动。

**复制过来就能跑。** 其他文件里提到的第一集片段，在新剧本里找不到时一律当作“永远不发生”，不会报错；`names.py` 会把这些地方列出来，一处一处换成这一集的。

（用一份只有四个片段的小剧本试过：从复制到出成片都能跑，不改其他文件。）

## 2. 准备录像

```bash
python3 toolkit/tools/rec_prepare.py 录像.mp4 episode-02/project
```

它做出：录像的链接、小样 `rec/proxy.mp4`、声音 `raw.wav`、每一帧的真实时间 `pts.npy`、菜单打开的帧 `menu.json`。11 分钟的 2304×1440 录像，4 核电脑上约 3 分钟。

看一眼 `work/menu.jpg`：灰色的墙有时会被当成菜单，那几段从 `menu.json` 里手动删掉。用第一集的录像试过：32 段里 31 段正确，1 段是墙。

然后看录像、写时间线：

```bash
python3 toolkit/tools/rec_scan.py 录像.mp4 输出目录
```

## 3. 哪些照搬，哪些重写

| 文件 | 新的一集怎么办 |
|---|---|
| `tm.py`、`src.py`、`trans.py`、`render.py`、`films_jpg.py`、`flick.py`、`check_name.py`、`names.py`、`motion.py`、`make.sh` | 照搬。`make.sh` 里只改成片名字 |
| `script.py` | **重写。** 片段 `CL`、台词 `L_`、分屏 `SHARE`、朋友的画面 `FR`、清单 `LIST` 和 `DONE`、`ALONE`。`build()` 和后面的函数不动 |
| `comp.py` | 改片段名：白天黑夜的亮度 `NIGHT_`、`CAVE_`、`HOME_`，特效转场 `CUT`、`WHOLE`，闪白 `WHITE_`，重生马赛克 `PIX`，`HEARD`，朋友画面的 `FOC`、`FG`、`LAST`，`people()` 里“倒地、飞起来、摔扁”的时间 |
| `caps.py` | 字幕部分照搬。改 `WT`（一字一顿的句子）和角色卡 `bossc` 里的字 |
| `cards.py` | 当素材库用：`toast`、`photo`、`heard`、`flipped`、`badge` 换字就能用；`map_`、`eyes`、`load`、`late` 已经出现过，要换新点子 |
| `snd.py` | 乐器和音效函数照搬；从 `scene by scene` 往下是按片段写的，重写 |
| `perf.py` | 动作表 `G` 照搬；手里的东西 `IT`、挥手的时间 `SW` 重写 |
| `hud.py` | 分辨率 2304×1440、界面大小不变就照搬；`CHAT` 里出现名字的聊天行重写 |
| `calm.py` | 改 `PUNCH`：哪些片段是空手挖东西 |
| `inserts/` | 当例子看，每一集重新写。村民、睡觉、塌房子、红圈的写法都能抄 |
| `data/tag.json` | 从空的 `{}` 开始，查出露了 ID 的帧再加 |

改完 `CL` 就跑一次，它会列出其他文件里还在说旧片段的每一行（全新的剧本大约 300 处，大半在 `snd.py` 按场景写的那一段，整段重写就清掉了）：

```bash
python3 episode-02/project/commentary_v2/names.py
```

## 4. 顺序

每一步都先看图再往下走，后面的步骤越来越慢。

1. **时间线。** 标出笑点、劳动、没有事情发生。
2. **故事和贯穿笑话**，各一句话。
3. **`script.py`。** 跑 `python3 script.py`：它会报台词重叠、念得太快、停顿超过 2.5 秒的地方。
4. **`names.py`** 清到 0 处。
5. **空镜检查。** 插入镜头还没拍时，先看录像部分：`NOPEOPLE=1 python3 caps.py 样张.jpg 帧号 帧号 …`（不画角落人物）。`comp.py` 要先有 `work/calm.npz`，所以先跑一次 `calm.py`，没有空手挖东西的片段就写 `PUNCH=()`。每句台词看一帧，画面和话要对得上。
6. **卡片**：`python3 cards.py 样张.jpg`。
7. **拍插入镜头**，每个镜头先拍一帧定点图，看构图再拍整段。
8. **`calm.py`、`perf.py`**，再拍角落人物。4 分钟的片子约 13 分钟。
9. **频闪**：`python3 flick.py 片段名 …`，超过 2.5 的先处理。
10. **`make.sh pieces`** 渲染小段。边渲染边看已经出来的，不要等全部做完。
11. **`make.sh`** 合成，然后跑 `check_video.py` 和 `check_name.py`。

命令和第一集一样，见工程说明的“英文长版”一节。

## 5. 第一集踩过的坑

- **先在成片上量，再说合格。** 渲染前量的频闪不含字幕和角落人物，成片会高 0.5 左右。
- **只露一帧的名字也算露。** 第四版 6830 帧里有 1 帧朋友头顶的 ID 没盖住，是逐帧搜出来的。
- **拍完数一下张数。** 游戏退出时可能还有图没写完，少一张就会在合成时报错。`film.sh` 结束时会打印 `recorded`。
- **分屏跳变和剪辑点差一帧，看起来就像闪了一下。** 用 `A('片段名')` 写时间，不要手写秒数。
- **样张看不到字幕，先确认用的是哪个函数。** `comp.py` 出的图没有字幕，`caps.py` 的才有。
- **台词挂在片段上，不写绝对时间。** 剪短一段时，后面的不用跟着挪。

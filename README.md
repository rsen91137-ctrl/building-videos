# building-videos

Minecraft「山顶洞人」系列：看谁更会在洞穴里建家。

## 怎么拍、怎么剪

调研和经验都写成了 skill，放在 `.claude/skills/`。用 Claude Code 打开这个仓库时会自动用上，人也可以直接读。

| skill | 什么时候用 |
|---|---|
| [`build-showcase`](.claude/skills/build-showcase/SKILL.md) | 展示建筑：选景、机位、构图、光、运镜、分镜。[怎么拍得好看](.claude/skills/build-showcase/references/beauty.md)、[第一集 B 的诊断和重做方案](.claude/skills/build-showcase/references/episode-01-b.md)、[依据](.claude/skills/build-showcase/references/evidence.md) |
| [`video-effects`](.claude/skills/video-effects/SKILL.md) | 特效、转场、变速、卡点、音效、合成和质检。[特效一览图](.claude/skills/video-effects/assets/effects_strip.jpg)、[31 秒样片](.claude/skills/video-effects/assets/effects_sampler_720p.mp4) |
| [`gameplay-recording-edit`](.claude/skills/gameplay-recording-edit/SKILL.md) | 剪自己录的游戏过程：哪些原速、哪些倍速、怎么不闪。[第一人称实况的节奏、插入镜头和台词](.claude/skills/gameplay-recording-edit/references/first-person-commentary.md)、[十三招搞笑剪法逐帧配方](.claude/skills/gameplay-recording-edit/references/comedy-recipes.md)、[开一集新的](.claude/skills/gameplay-recording-edit/references/new-episode.md)、[十三招过程图](.claude/skills/gameplay-recording-edit/assets/comedy_inserts.jpg)、[转场一览图](.claude/skills/gameplay-recording-edit/assets/skip_transitions.jpg) |

## episode-01

| 幕 | 进度 |
|---|---|
| 第三幕 · 他洞里的一个晚上 | **定稿**，3 分 05 秒，43 镜，1920×1080，30 fps。[怎么做的](.claude/skills/build-showcase/references/episode-01-act3.md)，代码在 `project/showcase/` |
| 第四幕 · 实况参观 | [英文配音台词第八稿](episode-01/tour-script.md)写好，第一人称原片齐了，带提词的粗剪做好，等两个人配音（[怎么剪的](episode-01/project/tour/README.md)） |
| 以后的建筑教程 | [题目清单](tutorials.md)：避雷针吊灯、活塞头栏杆、石墙台面等，第四幕里先埋下 |

| 文件 | 内容 |
|---|---|
| `ME_cave_hut_1080p_no_music.mp4` | **我的简陋小洞穴**，2 分 21 秒，实录剪辑，1920×1080，30 fps，不带字幕，只有游戏原声 |
| `A_build_split_1080p.mp4` | **A 建造速览**，25 秒左右分屏，1920×1080，24 fps，无声。左半屏是实录倍速，右半屏是朋友 |
| `B_interior_tour_1080p_no_music.mp4` | **B 室内展示**，81 秒，1920×1080，24 fps，只标地点名，无声。餐厅开场，之后从大厅到附魔室一镜到底 |
| `me/cuts.tsv` | 实录的剪辑点：入点、出点、倍速、亮度、说明 |
| `me/lines.tsv` | 备用台词：原片时间、秒数、台词（目前没有放进视频） |
| `friend_half_960x1080.mp4` | 右半屏的建造速览，25 秒，960×1080 |
| `ep1_sample_720p.mp4` | 第一版样片（55.5 秒），已被 A 和 B 取代 |
| `clips/` | 6 个室内镜头，每个 5 秒，不带标题和字幕，1280×720 |
| `overlays/` | 分屏标签、房间标题、字幕的透明 PNG |
| `room-stills/` | 10 张选景用的定点截图，960×1080。文件名是当时猜的，真正的用途见重做方案第 4 节 |
| `b-next/` | B 重做用的分镜表、拍点和镜头路径。**还没有开拍** |
| [`project/`](episode-01/project/README.md) | **片头和实况版的剪辑工程**：台词、剪辑点、特效、字幕、配乐、机位、人物动作和画面素材，一条命令重新出片 |

- 右半屏的建造过程是根据成品存档**还原的动画**，不是真实的建造录像。
- 仓库里的 ME 和 B 不含配乐，为了不超过单文件上限压得小一些。
- 实录原片在 `recordings/`，用 Git LFS 保存。

## toolkit

渲染和选景用的脚本，在 Minecraft Java 26.3 + Fabric + Sodium + Iris 上运行。

- `mod/`：shotcam，逐帧录制、镜头路径、建造回放、角色动画，按文件表演的人物（`.pup`）
- `shots/*.key`：镜头路径，每行 `时间 x y z yaw pitch [视角] [对焦距离]`
- `shots/fx/`：逐盏开灯、走廊冲刺、拉焦、滑动变焦、剖面的路径和命令
- `tools/build_mod.sh`：改过 `mod/src` 之后重新编译安装
- `tools/pathcheck.py`：渲染前检查镜头会不会穿墙、转得太快、离地太高
- `tools/plan2d.py`：某一层的平面图
- `tools/edit_me.py 录像 cuts.tsv lines.tsv 输出.mp4 宽 高 [配乐]`：剪实录；默认不加字幕，`SUBS=1` 时把台词和倍速标记放进画面
- `tools/left_half.py 录像 输出.mp4`：A 的左半屏
- `tools/edit_a.sh [左半屏视频]`：合成 A；不带参数时左半屏用占位图
- `tools/edit_b.py`：合成 B，地点名在 `subs_b.tsv`
- `tools/rec_scan.py`、`rec_frames.py`、`atlines.py`、`film.py`：把录像铺成缩略图来检查
- `tools/`：读取存档、找机位、检查镜头碰撞、剪辑
- `skin/`：两个人物的皮肤，`me.png` 是我，`friend.png` 是朋友

脚本默认以 `toolkit/` 为工作目录，可用环境变量 `CAVE_HOME` 指定别处。换一个存档时，用 `CAVE_WORLD` 指定存档文件夹名，用 `dense.py` 指定建筑所在的范围，步骤见 [`engine.md`](.claude/skills/build-showcase/references/engine.md)。游戏本体、模组、光影和存档不在仓库里，需要自行准备。

光影：Complementary Unbound r5.10.1（`COLORED_LIGHTING=128`，`CAVE_LIGHTING=200`）。

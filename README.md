# 镜序做剧 · Jingxu Drama

给用 Codex 做 AI 短剧和漫剧的人。

做一场两个人的对话，最容易漏掉的镜头，往往是**没说话的那个人**。

比如妹妹问哥哥，学校的信到了没有。哥哥说“你先吃”，顺手把碗往前推了推。镜头一直对着哥哥，观众只听见一句劝饭。切到妹妹，她没接碗，眼睛盯着碗底露出的一角白纸。到这儿，观众就知道哥哥藏了事，妹妹也看出来了。

镜序做剧把这类判断写进分镜和审片流程。开拍前想清楚观众该看见什么，回片后检查动作和声音有没有拍到，剪完再看观众能不能看懂。

## 先试一场戏

安装后，把下面这段发给 Codex。第一次试用只做分镜，不需要视频生成账号。

> 用 $jingxu-drama 拆这场晚饭戏。哥哥坐左边，妹妹坐右边，信压在哥哥手边。妹妹问“学校来信了吗？”哥哥说“你先吃”。妹妹抽出那封信。给我一份能拍的分镜，写清视线、手的动作和每次为什么切。先别生成视频。

| 什么时候切 | 画面里要有谁 | 这时观众看见什么 |
| --- | --- | --- |
| 妹妹开口前 | 桌侧双人中景 | 哥哥身后是窗，桌上露着纸角。先让观众记住信在哪儿。 |
| 听到“学校” | 从妹妹肩后看哥哥 | 勺子停了一下。他抢着说“你先吃”，把碗推到信上。 |
| “吃”字刚落 | 从哥哥肩后看妹妹 | 她看了一眼纸角，手没去接碗。等哥哥低头，她把信抽走。 |

如果生成结果只有哥哥一张脸，哪怕剪出三个景别，妹妹发现信的那一刻还是缺了。返修时先找她的反应镜头，原片没有再安排补拍。

[查看这场戏的逐场记录](skills/jingxu-drama/assets/晚饭戏.json) · [查看逐场导演方法](skills/jingxu-drama/references/scene-direction.md)

## 做到哪一步，就从哪一步接手

| 手头的事 | 可以直接这样说 |
| --- | --- |
| 剧本看不懂 | “先只按片中看得见、听得见的内容复述一遍。观众从哪一处开始跟不上？” |
| 台词太机械 | “把角色名遮掉，看看谁都能说的台词有哪些。给哥哥一个想躲开的问题，给妹妹一个非问不可的理由。” |
| 同场换座、道具跳位 | “先看第一条两人都清楚入画的镜头，记下座位、视线和杯子的位置，再接后面的反打。” |
| 回忆有字幕没声音 | “查最早那版同期声和分轨。列出漏掉的原句、说话人和时码，找不到的先标出来。” |
| 续拍与交片 | “接上集最后十秒，核对本集第一场。按集号整理新旧版本，给我一份待修清单。” |

### 随包资料

- [故事与分场](skills/jingxu-drama/references/story.md) · [开拍与续接](skills/jingxu-drama/references/production.md) · [单集工作单](skills/jingxu-drama/assets/单集接续.md)
- [对白、心声与弹幕](skills/jingxu-drama/references/scene-sound-review.md) · [逐句工作单](skills/jingxu-drama/assets/逐句工作单.csv) · [剪辑与验收](skills/jingxu-drama/references/post.md)
- [批次与授权记录](skills/jingxu-drama/references/orders.md) · [送审与制作证据](skills/jingxu-drama/references/submission.md)

## 安装

可以把这句话发给已启用 Skill Installer 的 Codex。

> 请用 $skill-installer 从 https://github.com/nanajiangshi-bit/jingxu-drama 安装 skills/jingxu-drama。

也可以下载仓库 ZIP，解压后只复制 [skills/jingxu-drama](skills/jingxu-drama) 这个文件夹到个人技能目录。默认目录为 `~/.codex/skills/`，Windows 用户可在资源管理器输入 `%USERPROFILE%\.codex\skills`。如果已有同名定制版，请先备份。重新打开 Codex，输入 `$jingxu-drama` 调用。

## 在本地跑一次检查

脚本使用 Python 3.9 及以上版本的标准库。从仓库根目录运行，系统使用 `python3` 时替换命令中的 `python`。

```sh
python skills/jingxu-drama/scripts/check_scene.py skills/jingxu-drama/assets/晚饭戏.json 分镜
```

示例应通过。把最后的“分镜”改成“成片”再跑一次，程序会提示缺少成片记录。这场戏只有分镜，还没有拍。

| 脚本 | 根据你提供的记录检查 |
| --- | --- |
| `check_scene.py` | 是否漏场，持续对话有没有听者反应和机位变化 |
| `check_lines.py` | 应说、实听、字幕是否一致，声样和角色是否对应 |
| `check_batch.py` | 任务是否超出授权，报价是否超出上限，同场续镜是否已验位 |

检查脚本只读本地表格，不会接入账号、提交生成或扣费。它们看不到视频，也听不到声音。实际看片、生成、配音、剪辑和导出取决于你接入的工具与素材。详见[工具接入](skills/jingxu-drama/references/local.md)。

仓库只包含流程、模板、虚构示例和检查脚本。剧本、人物素材、声音和音乐由创作者自行准备。

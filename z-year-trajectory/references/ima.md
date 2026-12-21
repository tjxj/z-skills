# 用 ima 连接器读库、回存

WorkBuddy 里授权 ima 后（专家·技能·连接器 → 连接器 → ima，或资料库 → ima），Agent 就能直接调用下面这些工具。工具名以 WorkBuddy 里显示的为准，前缀可能带 `ima` 字样。

## 读：从私域库列出事实

| 顺序 | 工具 | 用来做什么 |
|---|---|---|
| 1 | `get_knowledge_base_list` | 列出所有知识库，按名字找到私域库（自己的资料）和公域库（订阅的行业库）的 id |
| 2 | `get_knowledge_list` | 传私域库 id，列出文件和文件夹；有文件夹时再传文件夹 id 往下列 |
| 3 | `search_knowledge_chunk_pro` | 按问题检索正文片段，返回命中的文件名和原文。每条事实的 `source` 就从这里来 |
| 4 | `fetch_media_content` | 需要整篇原文（年度计划、整张数据表）时按 media id 读取 |

检索建议，一次问一类事：

- 「年初立了哪些 Flag / 目标」→ 年度计划
- 「X 月发了什么、做了什么项目」→ 文章和项目说明；日期以数据表里的发布日期为准
- 「哪句话最能代表我这一年」→ 文章原文，只摘原句
- 公域库里搜你关注的产品名，或者「发布」「开源」「上线」，拿到行业事件和日期；往年的旧闻、查不到日期的都不要

`search_knowledge_chunk_pro` 返回的 `rerank_score`、`doc_id` 不用展示给用户。

## 数据表

`monthly_stats.py` 需要本地文件。两种拿法：

1. `fetch_media_content` 读出表格内容，存成 csv
2. 用户本地本来就有原表，直接用

算完之后抽查两三个月，和原表对一遍。

## 写：成果存回 ima

| 顺序 | 工具 | 用来做什么 |
|---|---|---|
| 1 | `get_addable_knowledge_base_list` | 列出可写入的库，确认私域库 id |
| 2 | `create_knowledge_base_folder` | 在私域库里建「年度复盘」文件夹。**会真的建出来，先问用户** |
| 3 | `create_media` | 为长图申请一个上传位，传文件名和 `file_size`。ima 目前不收视频格式，mp4 留在本地 |
| 4 | HTTP PUT 上传 | 按返回的 `upload_mode`：1 是预签名直传，原样带上 `auth_headers`，`Content-Length` 必须等于申请时的 `file_size`；2 是临时凭证，按 COS SDK 上传到 `cos_key` |
| 5 | `add_knowledge` | 把上传好的文件加进私域库的「年度复盘」文件夹 |
| 6 | `create_note` | 写一篇 Markdown 年度复盘笔记：按屏列出每条事实和出处（笔记只支持纯文本） |
| 7 | `add_note_to_knowledge_base` | 把笔记放进同一个文件夹 |

注意：

- 同一篇笔记要分几次写时用 `append_note`，一次只发一个请求，不要并行
- 返回码 100008 是版本冲突：重新拉全文再提交，最多重试一次
- `move_knowledge`、`rename_knowledge` 都不可撤销，用户没要求就不动库里已有的文件

## 没有授权时

如果 WorkBuddy 里调不到这些工具，请用户先去连接器里授权 ima；或者让用户把资料导出到本地文件夹，Skill 一样能跑，只是第 5 步改成手动把成果拖回 ima。

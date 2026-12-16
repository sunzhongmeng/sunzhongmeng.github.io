# 我的学习笔记

Markdown 是唯一内容源，每篇笔记的正文、图片、附件和代码保存在同一个独立文件夹中，网站只是内容的展示与发布入口。当前已整理 Altium 示例，并提供可以直接运行的本地静态网站。

## 文章目录与版本记录

点击顶部或侧栏的 **文章目录** 查看全部文章。目录按首次发布时间从新到旧排列，点击标题或日期可阅读全文。侧栏的 **版本记录** 可查看各版本新增功能、缺陷修复和架构变化。两个页面的站点相对地址分别为 `archive.html` 和 `versions.html`，均可离线打开。

在顶部“界面”选择 **黑客绿 · 终端**，即可切换到黑底绿字的等宽列表。方括号内显示发布日期，点击整行打开文章。按 ◐ 可切换到浅色终端，浏览器会单独保存这套皮肤的明暗偏好。切回其他界面时会恢复原来的明暗设置。

左上角 `☰` 可展开或收起导航，按 Esc 也能收起。左侧导航与文章右侧章节目录采用系统黑体，主链接为 16px，关键词为 14px。正文和文章目录的中文保留楷体，英文及数字优先使用等宽字体。

宽屏阅读文章时，右侧可跳转章节、下载 Markdown 或加入待复习。手机上这些操作移到正文下方。中等宽度的窗口展开左栏时，章节目录也会移到正文下方，收起左栏可腾出阅读空间。首页、文章目录和版本记录页不显示文章专用右栏。

手写笔记时在文首 JSON 中填写 `"published": "2026-12-16"`，需要区分同日先后时可填 `"2026-12-16T13:25:22"`，按北京时间记录。导入器会保留已有发布日期，缺省时记录首次导入时间。修订时只改 `updated`。未填发布日期的旧稿会用维护日期兜底，两者均无则排在末尾。历史笔记以首次提交日期或本地创建时间补录，可能与实际上线时间不同。

系统维护者每次改功能、修复缺陷或调整架构，都要在 `website/CHANGELOG.md` 顶部对应版本下新增一条以 `- ` 开头的说明，版本标题示例为 `## 1.1.1 · 2026-12-16`。功能升级递增次版本，修复递增补丁版本。历史版本号按项目里程碑补编。一键推送和 Pages 推送工作流会检查本批系统代码变更是否附有新增记录，纯笔记修改无需更新版本。

## 快速开始（Windows）

双击根目录 **`生成并预览.cmd`**：自动重新生成网站，启动仅本机可访问的 HTTP 服务，并打开浏览器。默认端口 8000，被占用时自动选择可用端口；请保留命令窗口，按 Ctrl+C 停止服务。修改 Markdown 后重新运行脚本即可。需要先按下文安装 Python 环境与依赖。原有 `启动笔记.cmd` 仍提供无需服务器的离线预览。

顶部导航始终固定在页面上方。“界面”下拉框可选择森林（卡片）、纸笺（阅读）、海蓝（工作台）、极简（列表）、黑客绿（终端）五套 UI，旁边的 ◐ 可切换明暗模式。风格选择保存在当前浏览器。

**快速搜索**：先点击网页正文空白处，再按键盘上的 `/`（通常与 `?` 共用一键，无需 Shift），首页和文章页都会弹出全站搜索。不要在浏览器地址栏或输入框中按；也可直接点击顶部“搜索”按钮。中文输入法下若未触发，可切换英文输入后重试。按 Esc 关闭搜索。

在此项目目录打开 PowerShell：

```powershell
# 已安装环境时可直接启动；首次安装或升级请先更新依赖
.\.venv\Scripts\python.exe deploy/local/open.py
```

自动构建并直接打开 `build/site/index.html`（`file://` 离线预览），也可双击根目录 `启动笔记.cmd`。不启动服务器、不占用端口，不需要关闭 VPN。搜索索引已嵌入首页，不依赖网络请求。启动窗口退出后页面仍可使用。

需要测试 HTTP 部署时，运行 `.\.venv\Scripts\python.exe deploy/local/serve.py`，访问 `http://127.0.0.1:8000/`，按 Ctrl+C 停止。端口被占用时加 `--port 8001`；不打开浏览器加 `--no-open`。VPN 的代理模式可能影响 HTTP 入口，日常阅读优先使用离线入口。

修改 Markdown 后重新启动，或者另开终端执行 `.\.venv\Scripts\python.exe website/build.py`，刷新网页。搜索、主题和待复习功能可离线运行，不依赖 CDN；首次搭建其他机器需要下载 Python 构建依赖。

新电脑首次安装（Python 3.10+）：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r website/requirements.txt
.\.venv\Scripts\python.exe deploy/local/open.py
```

Linux／树莓派使用 `.venv/bin/python` 替代 `.venv/Scripts/python.exe`。可只部署构建产物，服务器无需 Python。

## 目录设计

```text
Notes/
├── content/notes/<分类>/<note-id>/  每篇笔记的完整文件夹
│   ├── index.md                   唯一文章入口
│   ├── images/                    图片（可选）
│   ├── attachments/               PDF、日志、设计文件等（可选）
│   └── code/                      源码与配置（可选）
├── todo/                          待整理原稿，不参与构建或 Git 推送
├── tools/                         导入、todo 迁移与旧架构迁移工具
├── templates/                     新笔记模板
├── skills/                        项目内 AI 归档规范
├── website/                       统一构建、模板、样式、搜索
├── deploy/                        local/server/raspberry-pi/github-pages/cnblogs
├── build/site/                    自动生成的网站
├── build/backups/                 旧架构迁移前的 ZIP 备份
├── exports/cnblogs/               博客园导出
├── 迁移笔记.cmd                   输入笔记名称、分类关键词并导入
├── 生成并预览.cmd                 一键 HTTP 预览
├── 启动笔记.cmd                   一键离线预览
└── 一键推送.cmd                   检查、提交并推送 GitHub
```

`content/`、`website/`、`deploy/`、`tools/`、`templates/` 与 `skills/` 应进入版本控制。`build/`、`exports/`、`.venv/` 已忽略。GitHub 工作流启用时必须复制到 `.github/workflows/`，这是 GitHub 的识别规则。其他平台无需复制网站源码，只使用同一份构建产物。

## 日常操作入口

| 操作 | Windows 入口 | 结果 |
| --- | --- | --- |
| 从待整理原稿归档 | `迁移笔记.cmd` | 输入名称和分类关键词，复制到正式笔记并检查；保留 todo 原稿 |
| 本地 HTTP 预览 | `生成并预览.cmd` | 构建并打开本机服务，Ctrl+C 停止 |
| 离线预览 | `启动笔记.cmd` | 构建并直接打开 HTML，无后台服务 |
| 发布 GitHub | `一键推送.cmd` | 检查、展示全部未忽略变更，再提交推送；部署状态看 Actions |

已有环境更新代码后，也要更新依赖：

```powershell
.\.venv\Scripts\python.exe -m pip install -r website/requirements.txt
```

若提示 `No module named pip`，先执行 `.\.venv\Scripts\python.exe -m ensurepip --upgrade`；若提示 `No module named pymdownx`，重新执行上面的依赖安装命令。修改公式或资源后重新构建，再刷新浏览器；线上仍是旧内容时先确认最新 Actions 已成功，再用 Ctrl+F5 刷新。

## 写笔记

使用 AI 整理分析、排查或实践记录时，可使用 [notes-record skill](skills/notes-record/SKILL.md)。该 skill 固定本机 Notes 路径为 `E:\codex_prj\Notes`，包含完整记录模板、Markdown 与资源存放规则、构建检查和预览命令。其他 AI 工具也可直接读取此文件并按规则归档；配套文章模板在 [troubleshooting-note.md](skills/notes-record/assets/troubleshooting-note.md)。

1. 创建 `content/notes/<分类>/<note-id>/`，将 [模板](templates/note.md) 复制为其中的 `index.md`。分类可多级，笔记名保持稳定。
2. 图片、附件、代码放在该笔记文件夹内，通常使用 `images/`、`attachments/`、`code/`。无资源时不必创建空目录。
3. 使用相对链接，如 `![截图](images/01-overview.png)`、`[脚本](code/example.py)`。移动整篇笔记时携带完整文件夹。
4. 标签、关键词和维护日期使用文首 JSON 注释，见模板；分类来自笔记文件夹的父目录，笔记名不计入分类。
5. 重新构建后自动加入网站和搜索。每个笔记文件夹只将顶层 `index.md` 作为文章，资源中的其他 Markdown 作为下载文件，不单独建立文章。文章互链指向另一篇的 `index.md`。

不要求某个专用编辑器。支持标准 Markdown、表格、代码块、目录和常用扩展；已支持 LaTeX 数学公式；未配置 Mermaid 或专门的任务列表插件。原始示例中的任务清单保留为 Markdown 文本。本站不在浏览器直接编辑文件。

相对资源链接必须落在 `content/` 内，构建会检查解析到的 Markdown 链接和图片是否存在。不要使用 `C:\...` 等本地绝对路径。推荐资源名称不含空格；特殊字符需进行 URL 编码。引用式图片和链接可在网站中解析；导入器也会处理下文列出的 HTML 媒体属性。

## LaTeX 数学公式

支持 `$...$`、`\(...\)` 行内公式，以及 `$$...$$`、`\[...\]` 块公式；也可使用 `\begin{align}...\end{align}` 等数学环境。使用单个反斜杠，不要把公式包在代码块中：

```latex
理想感抗为 $X_L = 2\pi f L$。

$$
X_L = 2\pi f L \qquad \left[\Omega,\ f\ \text{in Hz},\ L\ \text{in H}\right]
$$
```

公式在 Markdown 转换前由 Arithmatex 保护，浏览器使用本地 KaTeX 排版；代码块、行内代码和转义的 `\$` 不会被当作公式。块公式前后留空行，多行推导可放入 `aligned`/`align` 环境。普通美元金额建议写为 `\$10` 以避免歧义。

支持分数、上下标、根式、积分、矩阵、对齐等 KaTeX 支持的数学语法；不处理完整 LaTeX 文档、任意宏包或 `\documentclass`。具体命令见 [KaTeX 支持列表](https://katex.org/docs/supported)。错误公式会显示原始内容或错误标记，不阻断其他公式。

脚本、样式和字体随站点发布，离线预览和 GitHub Pages 子路径均无需 CDN。首次安装或更新环境后执行 `.\.venv\Scripts\python.exe -m pip install -r website/requirements.txt`（Linux 使用 `.venv/bin/python -m pip`），确保依赖安装到构建使用的虚拟环境。KaTeX 固定版本及来源记录在 `website/static/vendor/katex/version.json`，许可证同目录保留；更新本地资源时运行 `python tools/vendor_katex.py`（需要联网，日常构建不需要）。

## 从 todo 一键迁移笔记

推荐每篇待整理笔记使用独立文件夹，保留原有资源相对位置：

```text
todo/笔记名称/
├── 笔记名称.md       也可用 index.md
├── images/图.png
└── code/example.py
```

双击 **`迁移笔记.cmd`**，输入“笔记名称”和“分类关键词”（例如 `射频,电感`），即可复制成 `content/notes/electronics/rf/笔记名称/index.md` 及配套资源，并自动构建检查。原稿保留在 todo 中，重复导入相同内容会跳过。也支持 `todo/笔记名称.md` 平铺输入；此时会复制 todo 中的非 Markdown 资源，因此有多篇带附件笔记时应使用独立文件夹，避免混入无关附件。

分类采用 [tools/import_categories.json](tools/import_categories.json) 中的关键词规则：按精确匹配数选目录，同分使用配置顺序；未命中时使用第一个关键词作为分类。全部输入关键词写入文章元数据 `keywords`。可直接修改规则，或用 `--category` 指定目录；网站“知识主题”仍由 `website/settings.json` 单独决定。

```powershell
# 只预览，不写入
.\.venv\Scripts\python.exe tools/migrate_notes.py --name "射频放大器偏置馈电电感选型与计算原理" --keywords "射频,电感" --dry-run

# 实际迁移并构建检查
.\.venv\Scripts\python.exe tools/migrate_notes.py --name "射频放大器偏置馈电电感选型与计算原理" --keywords "射频,电感"
```

`todo/` 的原稿默认被 Git 忽略，不出现在网站；正式导入的 content 会按原流程发布。迁移不会提交或推送 Git。

## 导入其他来源的笔记

UTF-8 Markdown 和全部资源放在一个文件夹中；根目录使用 `index.md` 或唯一的 `.md` 正文。其他 Markdown 可以作为资源保留，存在多篇正文时请拆成多个文件夹分别导入。不负责将 Word/PDF 转换为 Markdown。

```powershell
# 预览；也可以直接指定单个 .md 文件
.\.venv\Scripts\python.exe tools/import_notes.py "D:\待整理\FPGA笔记" --category electronics/fpga --name fpga-import

# 执行复制；原始文件不变
.\.venv\Scripts\python.exe tools/import_notes.py "D:\待整理\FPGA笔记" --category electronics/fpga --name fpga-import --apply
.\.venv\Scripts\python.exe website/check.py
```

结果全部位于 `content/notes/electronics/fpga/fpga-import/`：正文改名为 `index.md`，其他文件保留源目录层级与内容，避免破坏配套代码的资源依赖。工具更新 Markdown 内联链接、图片、引用式链接和正文文件改名后的自链接，支持中文、URL 编码、括号、标题、查询参数和锚点；代码块和行内代码保持原样，不下载网络资源。

缺失资源、目录外本地链接、目标内容冲突会在写入前报错；相同内容跳过，不覆盖已有文件。写入失败会移除本次新建文件；构建检查失败会保留已导入文件并显示错误，修正后重新检查。更新笔记请直接编辑正式文件，或换一个目录名导入后比较。

Wiki/Obsidian 双括号链接仍需先转为标准 Markdown。不支持符号链接/目录联接。导入源不能包含 `content` 或位于其内部。笔记文件夹中的 `index.html` 会与生成页面冲突，请先重命名。


## 导入带本地视频和封面的笔记

把正文、视频和封面放在同一篇笔记目录内，保留原来的子目录。以 `todo/Piezo-GPIO/` 为例，正文旁的 `assets/` 放入 `demo.mp4` 和 `still.jpg`。下面这行可以直接写在 Markdown 正文中，前后各留一个空行。

```html
<video controls preload="none" width="640" poster="assets/still.jpg" src="assets/demo.mp4"></video>
```

双击 **迁移笔记.cmd**，输入 `Piezo-GPIO` 和 `压电效应`。按默认分类规则，正文生成在 `content/notes/压电效应/Piezo-GPIO/index.md`，视频和封面仍在旁边的 `assets/`。播放器控件、宽度和预加载设置都会保留。只想查看清单时可运行以下命令。

```powershell
.\.venv\Scripts\python.exe tools/migrate_notes.py --name Piezo-GPIO --keywords 压电效应 --dry-run
```

两种导入工具都支持 `video` 的 `src` 和 `poster`、`audio` 与 `track` 的 `src`、`img` 与 `source` 的 `src` 和 `srcset`，以及 `a` 的 `href`。外部网址保持原样，不会下载。导入时检查本地文件并重写路径，`website/check.py` 会再次检查生成页面中的资源。代码示例里的标签无需准备附件。

如果提示资源缺失，按报错中的路径核对文件名、大小写和所在目录。没有封面时可删掉 `poster` 属性。请勿填写盘符路径或 `file://` 地址。导入会保留原始 HTML，只导入可信来源的内容。发布后本地视频也会随站点公开。

## 旧架构迁移

现有文章已迁移到独立文件夹，原始 content 自动备份在 `build/backups/layout-*.zip`。需要恢复时先将当前 content 另行备份，再从 ZIP 恢复完整旧 content，并配合旧版构建代码使用；不要直接覆盖合并两种布局。

`tools/restructure_notes.py` 用于尚未转换的旧布局：默认预览，`--apply` 先生成 ZIP、校验新文件，再删除旧文件。无法确定归属的资源会报错；共享资源会复制到各自笔记中。新布局检测到 `index.md` 后会拒绝重复迁移。新文章请使用上面的 todo 导入入口。

文章 URL 现在以 `<笔记名>/index.html` 结尾，旧外部书签需更新；本次内部文章链接已重写。原有浏览器待复习标记按旧 URL 保存，迁移后需要重新添加。

## 查询与回顾

- 首页全文搜索覆盖标题、正文、目录分类与标签，支持多个空格分隔的关键词；在正文区域按 `/` 打开全站搜索弹窗。
- 分类筛选与关键词可以组合使用，搜索条件保存在地址中，可收藏查询链接。
- 文章页右侧提供章节目录、Markdown 下载和“加入待复习”；首页勾选“待复习”即可集中回顾。
- 主题与复习列表保存在当前浏览器 localStorage，不跨设备同步；切换域名、端口或浏览器时不会共享，清除浏览器数据会重置。`file://` 下存储行为因浏览器而异，可能按单个文件隔离或禁止存储，因此离线阅读时不保证复习标记跨页面共享或持久保存。需要稳定使用复习筛选时使用 HTTP 入口。重要学习状态请写回笔记。
- 浏览器打印可保存文章 PDF。

## 迁移与部署

Windows 推送 GitHub 可双击根目录 `一键推送.cmd`，它会构建检查、展示变更清单、提交并推送 `main`。首次准备、日常操作与失败处理见 [笔记使用说明](content/notes/getting-started/index.md#一键推送-github-与-pages-预览)。

| 目的地 | 入口 | 部署内容 |
| --- | --- | --- |
| 本地电脑 | `deploy/local/open.py` | 直接打开 HTML；可选 serve.py 测试 HTTP |
| 服务器 | [说明](deploy/server/README.md) | Docker 或复制 `build/site/` |
| 树莓派／内网穿透 | [说明](deploy/raspberry-pi/README.md) | 相同静态产物，端口 8080 |
| GitHub Pages | [说明](deploy/github-pages/README.md) | 复制并启用 Actions 模板 |
| 博客园 | [说明](deploy/cnblogs/README.md) | 导出单篇 Markdown 与资源清单 |

生成或预览不会自动发布；需要执行推送并等待部署完成。站点将公开 `content/` 的全部内容与源文件，没有登录、权限或私密内容过滤。公开发布前将不准备公开的材料移出公共内容目录；STEP、PCB 和厂商资料较大时可以保留在独立私有资料库，并使用适合读者访问的链接，勿提交无权分发的原始资料。

备份时以源文件为准，不只备份网站产物。建议使用 Git 记录文本变更，附件过大时单独备份或使用 Git LFS；首次迁移到 Git 托管前确认服务的文件与容量限制。

## 同步 AI skill

项目中的 `skills/notes-record/` 是本站维护的归档规范，包含 `SKILL.md`、`agents/openai.yaml` 和 `assets/troubleshooting-note.md`。本机安装目录为 `C:\Users\Lenovo\.codex\skills\notes-record\`；两份文件独立，修改项目规则后应同步这三个文件，其他 AI 工具可直接读取项目副本。

规则现已覆盖独立笔记文件夹、todo 迁移、分类关键词、LaTeX 数学公式和本地验证。`skills/` 不参与网站构建，站内“笔记使用说明”提供面向读者的操作指南；更新说明源文件后重新构建，执行一键推送才会更新线上版本。

## 验证与扩展

```powershell
.\.venv\Scripts\python.exe website/check.py
node website/check-ui.cjs
.\.venv\Scripts\python.exe -m unittest discover -s website -p test_math.py
.\.venv\Scripts\python.exe website/check-math.py
.\.venv\Scripts\python.exe -m unittest discover -s tools -p test_import_notes.py
.\.venv\Scripts\python.exe website/check-preview.py
```

`website/check.py` 检查构建后内部 URL、文章目录与 Markdown 下载，并验证子目录部署下的资源路径。`test_math.py` 验证公式源码保护；`check-math.py` 使用本地 KaTeX 检查已构建页面中的公式和离线字体，需 Node.js；日常构建不需要 Node.js。导入测试覆盖归档、重复导入、冲突和失败回滚，预览测试结束后会关闭临时服务。网站源码与资源都在本项目，无需数据库；之后可替换为 MkDocs、Hugo 等生成器，公共 Markdown 和资源仍可继续使用。当前搜索索引一次加载全部正文，适合个人知识库；笔记规模明显增加后再引入分片或专门的搜索服务。

## 笔记与知识库架构

Markdown 文件仍然是内容源，不需要为分类移动或复制文章。网站提供两种入口：**全部笔记**用于全文检索、目录筛选和复习；**知识库**展示自动聚合的主题，同一篇文章可以同时属于多个主题。

左上角 `☰` 可隐藏／显示菜单，`Esc` 可收起菜单。菜单状态保存在当前浏览器；小屏幕默认收起。侧栏提供主题与关键词索引，文章顶部的主题和关键词也可以点击，文章末尾根据共同关键词和主题推荐相关笔记。

分类分为三层：

- **目录**：来自笔记文件夹的父目录，用于文件整理；例如 `electronics/rf/my-note/index.md` 的分类为 `electronics/rf`，不含 `my-note`。
- **关键词**：合并文章元数据中的 `tags`、`keywords` 与规则命中的词，用于精确聚合。
- **知识主题**：由 `website/settings.json` 的 `topics` 规则匹配标题、正文或手动关键词；未命中的文章进入“待整理”。

例如可在文章顶部写入：

```markdown
<!-- note {"tags": ["硬件"], "keywords": ["PCB", "STEP"], "updated": "2026-11-03"} -->
# 我的封装实践
```

`topics` 的每项包含主题名称 `name` 和关键词列表 `keywords`，任意一个关键词命中即归入该主题。英文忽略大小写并匹配完整词，中文按短语匹配；属于可解释的规则分类，没有调用外部 AI 服务。需要新增领域时添加主题规则，重新构建即可。手动关键词即使未匹配任何主题，也会出现在关键词索引中。

主题、关键词、目录、全文搜索和待复习条件可组合使用，筛选区支持逐项或全部清除。查询条件保存在 URL 中，可收藏。全部页面内嵌索引，离线打开文章也能使用关键词导航。仍使用文本编辑器写 Markdown，网页负责阅读、组织与检索。

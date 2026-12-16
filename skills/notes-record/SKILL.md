---
name: notes-record
description: 将分析排查、实验实践或外部 Markdown 原稿归档到本地 Notes 知识库，按单篇文件夹保存正文和真实资源，保留 LaTeX 数学公式并构建验证。用于“整理为笔记”“记录这次排查”“将 todo 原稿归档”“按 Notes 规范整理”等请求。
---

# Notes 问题分析与实践记录

## 固定位置与约定

Notes 根目录为 `E:\codex_prj\Notes`。先确认目录存在，读取根目录 `README.md`、`templates/note.md` 和适用的 `AGENTS.md`；本 skill 是归档工作流，项目当前说明决定构建细节。根目录不存在时询问实际位置，不在别处静默新建知识库。外部原稿使用下文 todo 导入流程；已有正式笔记优先补充原文件。

本 skill 可被其他 AI 工具直接作为 Markdown 指令读取。默认用中文编写正文，保留命令、错误信息、标识符的原文。

| 内容 | 绝对位置 | 存放规则 |
| --- | --- | --- |
| 文章 | `E:\codex_prj\Notes\content\notes\<主题>\<note-id>\index.md` | 按现有知识主题归类，可多级目录 |
| 图片 | `E:\codex_prj\Notes\content\notes\<主题>\<note-id>\images\` | 截图、示意图；如 `01-symptom.png`、`02-result.svg` |
| 代码 | `E:\codex_prj\Notes\content\notes\<主题>\<note-id>\code\` | 完整脚本、源码、示例配置；保留实际扩展名 |
| 附件 | `E:\codex_prj\Notes\content\notes\<主题>\<note-id>\attachments\` | 日志、PDF、数据、设计文件、压缩包等 |
| 站点产物 | `E:\codex_prj\Notes\build\site\` | 自动生成，不直接编辑 |
| 发布导出 | `E:\codex_prj\Notes\exports\` | 自动导出，不作为正文源 |

`note-id` 是分类下唯一且稳定的笔记文件夹标识，优先使用有含义的小写英文、数字、连字符，如 `ft2232h-jtag-idcode-debug`；已有中文或含空格的名称可沿用并正确编码链接。先搜索既有文章和资源目录：同一问题通常补充原文；不同问题冲突时增加有意义的后缀。每篇笔记使用独立文件夹，正文固定为 `index.md`；不得在 content 下另建公共资源目录。分类来自笔记文件夹的父目录，不含 note-id；资源中的其他 Markdown（含嵌套 index.md）不作为独立文章。标题修改不要求改文件名或资源目录。只创建实际用到的资源目录。

## 从 todo 导入外部原稿

用户提供现成 Markdown 时，将原稿及资源放在 `todo/<笔记名>/`，保留原有相对目录关系；正文用 `index.md` 或根目录唯一 `.md`。单个 `todo/<笔记名>.md` 也能导入，但会复制 todo 中的非 Markdown 资源，多篇带附件原稿应拆成独立文件夹。

在 Notes 根目录使用项目虚拟环境先预览，再执行导入：

```powershell
.\.venv\Scripts\python.exe tools/migrate_notes.py --name "笔记名" --keywords "射频,电感" --dry-run
.\.venv\Scripts\python.exe tools/migrate_notes.py --name "笔记名" --keywords "射频,电感"
```

名称填写 todo 的文件夹名或 Markdown 文件名，不是正文标题或完整路径。`tools/import_categories.json` 按精确匹配数选分类，同分使用配置顺序，未命中用首个关键词；全部输入词写入元数据 `keywords`。需固定目录时使用 `--category electronics/rf`，不为一次归档改全站分类规则。该映射与网站 `settings.json` 的知识主题规则分别维护。

工具保留 todo 原稿，自动改写本地链接并执行 `website/check.py`；同目标同内容跳过，不同内容报错，不覆盖旧文章。缺失资源、目录外链接、Wiki 双括号需先整理；根目录 `index.html` 与生成页面冲突，先重命名。导入后继续整理正式 `index.md`，不要为了重跑而删除已有笔记。构建失败会保留已导入文件，修正后重新检查。

不在 todo 的原稿可使用 `tools/import_notes.py <源文件或文件夹> --category <分类> --name <note-id>` 预览，加 `--apply` 复制后再构建检查。只导入准备进入网站的资料；todo 默认被 Git 忽略，不参与站点构建，正式 content 会公开。

## 从排查到可复用记录

1. 从当前对话、实际修改、工具输出、用户提供的截图和文件提取事实。记录目标、现象、版本与环境、复现条件、关键证据、各方案结果和最终状态。缺失但不阻碍归档的信息标明“未记录”或“待验证”，不要编造日志、截图、测试、根因或成功结论。
2. 区分“观察到的事实”“推测原因”“已验证结论”。按能帮助下次排查的逻辑整理，保留有价值的失败尝试及排除依据，避免粘贴整段聊天。尚未解决也可完整归档，明确阻塞点与下一步。
3. 按 [assets/troubleshooting-note.md](assets/troubleshooting-note.md) 组织文章。它补充项目通用模板，非故障类实践可调整章节；有信息的章节必须写具体内容，不留空表或占位提示。
4. 将实际存在且需要保留的资源复制到对应目录，再在正文引用。不要移动或删除原始工作文件，不擅自修改运行中的工程。保持代码可复用：写明解释器或工具版本、依赖、执行目录、参数、输入输出和成功判据；说明哪些步骤已实测，哪些仅供参考。只记录验证过的结果，不为写笔记重新执行会改变设备或系统状态的操作。
5. 构建并检查链接；提交给用户文章绝对路径、资源位置、验证结果和预览入口。若因缺少依赖或既有文章错误而无法完成，准确报告原因，不将失败说成通过。

## Markdown、代码与资源引用

- 使用 UTF-8。文首使用合法 JSON 的 HTML 注释：`<!-- note {"tags": ["硬件", "排查"], "keywords": ["FT2232H", "JTAG"], "updated": "YYYY-MM-DD"} -->`，随后空行和唯一的一级标题。日期填实际维护日期，使用用户时区；二、三级标题组织正文。分类来自目录，标签与关键词用于聚合，不为新文章擅改网站主题规则。
- 列表、表格、代码块前后保留空行；代码块指定语言，如 `powershell`、`bash`、`python`、`json`、`text`。命令和输出分开，关键输出可以节选并注明省略。短片段可内嵌；完整可运行代码写入 `content/notes/<主题>/<note-id>/code/` 并链接，避免正文与文件维护两套完整源码。
- 正文中的本地链接一律按 **Markdown 文件所在目录** 计算，使用 `/` 分隔；目标必须存在且位于 `content/` 中。不要把绝对 Windows 路径、`file://`、`build/site` 或聊天临时附件地址写成文章资源链接。绝对路径仅用于操作说明、命令和最终交付。
- 例如文章位于 `content/notes/electronics/jtag/ft2232h-jtag-idcode-debug/index.md`，引用为：

  ```markdown
  ![实际接线与测试点](images/01-wiring.png)
  [完整诊断脚本](code/diagnose.py)
  [脱敏测试日志](attachments/diagnostic-log.txt)
  ```

  这些链接均相对当前笔记文件夹；跨文章链接指向另一篇的 index.md。给图片写有意义的替代文字，在相邻正文解释观察点。给附件写用途，必要时说明版本和来源。
- 新资源名称尽量不含空格；旧资源含空格或特殊字符时对 URL 路径正确编码，保留目录分隔符；不要为链接方便改动原始证据。文章互链也使用指向源 `.md` 的相对路径，构建器会转换为 HTML。
- 优先使用标准 Markdown 图片和链接。导入时保留可信的 HTML 播放器，支持 video 的 src、poster，audio、track 的 src，img、source 的 src、srcset 和 a 的 href。保留同篇资源目录，检查生成页中的媒体和封面，不必手动改成 Markdown 下载链接。当前支持表格、围栏代码和目录等扩展；已支持 LaTeX 数学公式（`$...$`、`$$...$$`、`\(...\)`、`\[...\]`）；未配置 Mermaid 或专门任务列表渲染。需要图示时使用实际图片或 SVG 文件，避免只有源码而没有可见图示。
- 截图保留足够上下文；分析示意图需标明是示意图，不能充当实测证据。未获得的图片或附件在正文说明缺失，不生成失效链接。日志与配置脱敏后保存，保留理解问题必要的字段；不要将密钥、令牌和私人数据归档到公共内容目录。网站会复制 `content/` 的内容与源文件供访问，因此只纳入适合该知识库的材料；私有大文件可记录外部资料位置，不复制进入公共目录。

## 数学公式

在正文使用 `$...$` 或 `\(...\)` 行内公式、`$$...$$` 或 `\[...\]` 块公式。块公式前后留空行；LaTeX 命令保留单个反斜杠，多行推导可使用 `aligned`/`align`。例如：

```latex
理想感抗 $X_L = 2\pi f L$。

$$
L_{\min} = \frac{X_{L,\mathrm{target}}}{2\pi f_{\min}}
$$
```

定义变量、单位、条件与证据，保留原计算含义；不要为了渲染擅改数值或计算结论。要显示公式时不要使用代码块；代码块和行内代码用于展示源码，金额用 `\$` 避免误识别。支持范围为 KaTeX 数学语法，不是完整 LaTeX 文档或任意宏包。

本站已使用 Arithmatex 保护源码、随站发布的 KaTeX 与本地字体排版，归档时无需添加 CDN、重复注入脚本或将正常公式改成图片。源码仍显示时，核对虚拟环境依赖、是否重新构建和浏览器缓存；单个公式失败时检查命令、括号与环境配对。

## 构建与本地预览

在 PowerShell 中使用明确的根目录和本机虚拟环境，无需依赖当前终端所在位置：

```powershell
Set-Location -LiteralPath 'E:\codex_prj\Notes'
& 'E:\codex_prj\Notes\.venv\Scripts\python.exe' 'E:\codex_prj\Notes\website\check.py'
```

`website/check.py` 会重新构建并验证根路径与子路径部署的内部链接、文章目录和源文件下载；构建器还会检查 Markdown 本地资源是否存在且位于 `content/`。若仅需构建，可使用同目录的 `website\build.py`。缺少依赖时使用项目虚拟环境安装 `website/requirements.txt`；提示缺少 pip 时可用该解释器的 `-m ensurepip --upgrade`，不修改全局环境。含新增或修改公式时，构建后可运行 `website/check-math.py` 验证实际公式和字体（需要 Node.js），并查看文章排版；无法执行则如实报告。纯内容新增不必运行无关的 UI 测试。

预览方式：

- 默认交付 `E:\codex_prj\Notes\build\site\index.html` 和对应文章 HTML 的绝对路径，便于直接离线打开。
- 文章页为 `build/site/notes/<分类>/<note-id>/index.html`；站内使用说明为 `build/site/notes/getting-started/index.html`，不使用旧的 `getting-started.html`。不要直接修改生成产物，修改源笔记后重新构建。
- 用户要求打开预览时运行 `& 'E:\codex_prj\Notes\.venv\Scripts\python.exe' 'E:\codex_prj\Notes\deploy\local\open.py'`，或双击 `E:\codex_prj\Notes\启动笔记.cmd`；会构建并打开离线站点。
- 需要 HTTP 预览时双击 `E:\codex_prj\Notes\生成并预览.cmd`，它会构建、选择可用端口并打开浏览器。也可运行 `deploy\local\serve.py --auto-port`。记录实际地址和停止方式（Ctrl+C），由用户明确需要时才留下持续运行的服务。

交付前检查：元数据 JSON 有效；问题与结论有证据；代码与附件的实际文件齐全；相对链接无误；未将临时文件、编辑器缓存或虚拟环境放入内容源。构建失败若来自无关旧文，只报告定位，不擅自批量修复。归档不包含外网发布、Git 提交或推送。

# GitHub Pages

1. 把整个项目（不含 `.gitignore` 忽略的产物）提交到 GitHub 仓库。
2. 根目录已提供 `.github/workflows/pages.yml`；缺少时将本目录 `pages.yml` 复制到该位置。GitHub 只识别该固定位置，源模板保留在本目录。若默认分支不是 `main`，同时调整工作流与推送脚本的分支配置。
3. 仓库 Settings → Pages → Source 选择 GitHub Actions。提交后查看 Actions 结果。

输出全部采用相对路径，支持 `https://用户名.github.io/仓库名/`，也支持独立域名，无需修改笔记链接。不要只上传 `website/`：构建需要 `content/`。

日常使用根目录 `一键推送.cmd`：脚本先构建检查，展示全部未忽略的变更，然后按提示提交和推送 `main`；Git 推送成功后还要等待 Actions 部署成功。`todo/` 的原稿默认忽略，导入正式 content 后才进入站点；已经被 Git 跟踪的文件仍需单独处理。

正文源统一为 `content/notes/<分类>/<笔记名>/index.md`，资源保存在同一文件夹。线上文章路径对应 `notes/<分类>/<笔记名>/index.html`，使用说明路径为 `notes/getting-started/index.html`；旧的 `notes/getting-started.html` 书签需更新。

Actions 会安装 `website/requirements.txt` 并运行 `website/check.py`，再发布完整 `build/site/`。LaTeX 公式使用随站点提供的 KaTeX 脚本、样式与字体，不依赖 CDN；不要从部署产物中删掉 `static/vendor/katex/`。已部署的老版本更新后，先确认 Actions 完成，再用 Ctrl+F5 刷新。

所有 `content/` 都会进入站点；本站不提供登录或私密笔记筛选。确认准备公开的范围后再启用工作流。查看 [主说明](../../README.md) 和 [笔记使用说明](../../content/notes/getting-started/index.md) 获取 todo 导入、公式与 skill 使用方法。

官方说明：https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages

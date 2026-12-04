# 服务器静态部署

在项目根目录执行：

```sh
docker compose -f deploy/server/compose.yaml up -d --build
```

访问 `http://127.0.0.1:8080/`。默认只绑定本机，适合反向代理或内网穿透将请求转发到此端口。若需要局域网访问，改端口映射为 `8080:80`。公网域名、HTTPS 和访问控制在外层代理配置。

每次更新笔记后重新执行同一命令，将构建新的静态站点。Docker 最终镜像只包含 Nginx 与构建文件；网站运行不依赖数据库或 Python。

已有 Nginx／Apache：使用项目虚拟环境安装 `website/requirements.txt` 后执行 `python website/check.py`，把 `build/site/` 内全部文件复制到你的静态网站目录。Windows 使用 `.venv/Scripts/python.exe`，Linux 使用 `.venv/bin/python`。相对 URL 支持子目录部署；站点根目录应指向输出目录，不能指向整个仓库。

正文源为 `content/notes/<分类>/<笔记名>/index.md`，图片、附件与代码保存在同一笔记文件夹内。新原稿先放 `todo/`，通过根目录 `迁移笔记.cmd` 或 `tools/migrate_notes.py` 导入；todo 不参与构建。部署后文章地址为 `notes/<分类>/<笔记名>/index.html`，使用说明为 `notes/getting-started/index.html`。

LaTeX 公式由构建扩展保护，再由浏览器使用本地 KaTeX 渲染。发布时必须包含 `static/math.js`、`static/vendor/katex/` 中的样式、脚本和全部字体；直接复制完整 `build/site/` 即可，不需要 CDN 或运行时网络。更新旧部署时同步移除已删除的旧产物，避免旧文章地址仍暴露过期内容。

日常归档、公式写法和 skill 使用方法见 [主说明](../../README.md) 与 [笔记使用说明](../../content/notes/getting-started/index.md)。

本次提供了配置，未在真实服务器或 Docker 环境中部署。

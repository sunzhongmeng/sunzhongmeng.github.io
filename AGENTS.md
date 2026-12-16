# Notes 维护约定

每次修复缺陷、增加功能或调整架构时，在同一次变更中更新 `website/CHANGELOG.md`。最新版本放在最上面，标题格式为 `## 1.2.0 · YYYY-MM-DD`，用独立的 `- ` 列表项说明用户可见的变化或架构影响。纯笔记内容修改无需更新系统版本。发布前运行 `website/check.py` 和 `tools/check_versions.py`。

新增文章时写入首次发表的 `published`，修订时保留该值，只修改 `updated`。

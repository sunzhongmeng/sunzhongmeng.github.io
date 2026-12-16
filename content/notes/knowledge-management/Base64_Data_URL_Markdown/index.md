<!-- note {"published": "2026-12-16T12:58:23", "keywords": ["Base64", "markdown", "DataURL"]} -->

# 用 Base64 和 Data URL 把图片嵌入 Markdown

把 PNG 图片放进一个能离线阅读的 Markdown 文件，需要完成三件事。**Base64** 把文件字节转换成文本，**Data URL** 给这段文本标明文件类型和编码方式，**Markdown 图片语法**告诉阅读器在哪里显示图片。浏览器还可以直接打开完整的 Data URL，跳过 Markdown 渲染这一步。

## 1. 先试一张能离线显示的图片

下面是一张 160 × 48 像素的数字方波图。它的全部 PNG 数据都保存在本文末尾的 `[wave]` 定义中。

![深蓝底、青绿色数字方波，三个高电平脉冲][wave]

**在浏览器中验证**　复制下方代码块中的完整一行，从 `data:` 开始一直到最后一个字符，粘贴到新标签页的地址栏并按回车。预期看到与上方相同的三段高电平脉冲。复制时保留末尾可能出现的等号。

```text
data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKAAAAAwCAMAAAChd4FcAAAABlBMVEUQJDtT6MtBMb8FAAAAQklEQVR42u3XoQ0AQAgEQb7/pqkA8SSAmZUXxFgiJEka7dWN3gNuAk92QEBAQEBAQEBAQEBAwB/g1XsJuAaUJKlVAmymAyhjCnBBAAAAAElFTkSuQmCC
```

这条 URL 已包含图片数据。可以断网再试一次。若浏览器将内容当成搜索词，请确认地址栏里保留了开头的 `data:`，也没有一起复制代码块的反引号。

## 2. 从 PNG 字节到 Base64 字符

PNG 文件从固定的 8 字节签名开始。用十六进制表示，依次为 `89 50 4E 47 0D 0A 1A 0A`。编码时读取整个 PNG 文件，包括签名、尺寸、调色板或颜色信息、压缩图像数据和校验字段。以开头三个字节为例，可以逐位看出 `iVBO` 的来历。[1][2]

| 步骤 | 结果 |
|---|---|
| 读取 3 个字节 | `89 50 4E` |
| 将每个字节写成 8 位二进制 | `10001001 01010000 01001110` |
| 保持位序，重新按 6 位分组 | `100010 010101 000001 001110` |
| 把每组当成无符号整数 | `34 21 1 14` |
| 用整数作为索引，查标准 Base64 字符表 | `i V B O` |

6 位有 64 种组合，索引从 0 开始。标准表依次使用 `A–Z`（0～25）、`a–z`（26～51）、`0–9`（52～61）、`+`（62）和 `/`（63）。因此，只要输入是标准 PNG，编码开头就会相同，后面的字符则随文件内容变化。

每 3 字节产生 4 个字符。最后一组若只剩 1 字节，在末尾补两个 `=`，剩 2 字节则补一个 `=`。编码器在最后一组不足 6 位时先在右侧补零，解码器根据填充恢复有效字节数。[1]

| 原始字节（十六进制） | Base64 | 有效字节数 |
|---|---|---:|
| `89` | `iQ==` | 1 |
| `89 50` | `iVA=` | 2 |
| `89 50 4E` | `iVBO` | 3 |

原文件为 N 字节时，带填充的编码长度为 `4 × ceil(N / 3)` 个字符，ceil 表示向上取整。本文方波图共 **141 字节**，编码后为 **188 个字符**，再加上 22 个字符的 PNG 前缀，整条 URL 长 **210 个字符**。大文件的文本体积约增加三分之一。

**Base64 不提供保密性。** 任何拿到完整字符串的人都能解码，不需要密钥。正确解码会逐字节还原 PNG 文件，图片的分辨率、颜色和已有的压缩方式都保留。[1]

## 3. 浏览器为什么能把一串字符显示成图片

以 `data:image/png;base64,` 为例，浏览器按 Data URL 语法解释第一个逗号前后的内容。[3][4]

| 字段 | 浏览器如何使用 |
|---|---|
| `data:` | 选择直接从 URL 中读取资源内容 |
| `image/png` | 指定媒体类型为 PNG 图像 |
| `;base64` | 指示浏览器用 Base64 还原后面的数据 |
| `,` | 分隔类型说明和实际数据 |
| `iVBORw0KGgo…` | PNG 文件的编码文本，省略号只用于说明 |

浏览器先把逗号后的文本解码成原始字节，再由 PNG 解码器读取图像尺寸、解压图像数据并重建像素，最后绘制到屏幕上。这里发生了**两次不同的解码**。第一次得到 PNG 文件，第二次得到可显示的像素。[2–4]

可以做一个对照实验。复制 `data:text/plain;base64,SGVsbG8gRXJpYw==` 到地址栏，会得到文本 `Hello Eric`。如果只保留 `SGVsbG8gRXJpYw==`，浏览器就缺少按 Data URL 处理它的指令。仅把媒体类型改成 `image/png` 也无法把文字变成有效的 PNG 文件。

## 4. 在 Markdown 中嵌入图片

### 直接写在正文里

把下面完整的一行复制到新的 Markdown 文件中，使用支持 Data URL 的预览器打开，即可显示方波图。

```markdown
![数字方波](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKAAAAAwCAMAAAChd4FcAAAABlBMVEUQJDtT6MtBMb8FAAAAQklEQVR42u3XoQ0AQAgEQb7/pqkA8SSAmZUXxFgiJEka7dWN3gNuAk92QEBAQEBAQEBAQEBAwB/g1XsJuAaUJKlVAmymAyhjCnBBAAAAAElFTkSuQmCC)
```

### 在文末集中保存图片数据

长文档可采用引用式写法。本文第一节就使用了这种方法。正文只需写一行短引用，相同标识符可以反复使用。[5]

```markdown
![数字方波][wave]
```

在文末空一行，再写入下面的定义。实际使用时，定义要放在代码块外面。

```markdown
[wave]: data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKAAAAAwCAMAAAChd4FcAAAABlBMVEUQJDtT6MtBMb8FAAAAQklEQVR42u3XoQ0AQAgEQb7/pqkA8SSAmZUXxFgiJEka7dWN3gNuAk92QEBAQEBAQEBAQEBAwB/g1XsJuAaUJKlVAmymAyhjCnBBAAAAAElFTkSuQmCC
```

阅读器解析 Markdown 时，会用定义中的 URL 填入图片的来源地址。在采用 HTML 渲染的阅读器中，对应的结构是 `<img alt="数字方波" src="data:image/png;base64,…">`。浏览器接下来按第 3 节的流程显示图片。

本文为方便分别复制实验，把同一张小图的数据写入了多个代码示例。日常使用时，每张图在文末定义一次即可。标准 Markdown 定义了图片语法，具体阅读器还可以限制允许加载的 URL 类型。浏览器直接打开 .md 文件时，也可能只显示源码。[4][5]

## 5. 用 Windows PowerShell 封装自己的 PNG

下面的脚本适用于 Windows PowerShell 5.1 和 PowerShell 7。将自己的 PNG 命名为 `test.png`，在该图片所在文件夹打开 PowerShell。脚本会在同一目录生成 `image-demo.md`，并在验证时从磁盘重新读取该文档。若同名文档已存在，脚本会停止，避免覆盖。

```powershell
$source = (Resolve-Path -LiteralPath '.\test.png' -ErrorAction Stop).Path
$output = Join-Path (Split-Path -Parent $source) 'image-demo.md'
if (Test-Path -LiteralPath $output) {
    throw 'image-demo.md already exists. Choose another output name.'
}

$bytes = [System.IO.File]::ReadAllBytes($source)
if ($bytes.Length -lt 8 -or
    [System.BitConverter]::ToString($bytes, 0, 8) -ne '89-50-4E-47-0D-0A-1A-0A') {
    throw 'The input file does not have a PNG signature.'
}

$base64 = [System.Convert]::ToBase64String($bytes)
$url = 'data:image/png;base64,' + $base64
$markdown = "# PNG preview`r`n`r`n![PNG][demo]`r`n`r`n[demo]: $url`r`n"
[System.IO.File]::WriteAllText($output, $markdown, [System.Text.Encoding]::UTF8)

$saved = [System.IO.File]::ReadAllText($output)
$pattern = '(?m)^\[demo\]: data:image/png;base64,([A-Za-z0-9+/]+=*)\r?$'
$found = [regex]::Match($saved, $pattern)
if (-not $found.Success) {
    throw 'PNG data not found in the saved Markdown.'
}
$restored = [System.Convert]::FromBase64String($found.Groups[1].Value)
$sha = [System.Security.Cryptography.SHA256]::Create()
try {
    $originalHash = [System.BitConverter]::ToString($sha.ComputeHash($bytes))
    $restoredHash = [System.BitConverter]::ToString($sha.ComputeHash($restored))
} finally {
    $sha.Dispose()
}
if ($originalHash -ne $restoredHash) {
    throw 'SHA-256 mismatch.'
}
Write-Output "Verified $output"
Write-Output "SHA-256 $restoredHash"
```

出现 `Verified` 表示从文档解码得到的文件与输入 PNG 的 SHA-256 一致。需要在地址栏单独预览时，可以在同一 PowerShell 窗口执行 `Set-Clipboard -Value $url`，再粘贴到浏览器。较大的图片优先用文档预览，地址栏可能限制粘贴长度。

## 6. 图片没有显示时怎样排查

| 现象 | 检查方法 |
|---|---|
| 浏览器显示图片，Markdown 预览中只有替代文字 | 先用第 4 节的小图测试阅读器对 Data URL 的支持。若平台过滤此类地址，改用相对路径引用 PNG |
| 能看到 `![数字方波][wave]` 这行源码 | 确认已切换到 Markdown 预览，图片标记和文末定义都放在代码块外，引用名拼写一致 |
| 浏览器显示损坏图片 | 检查是否遗漏逗号、复制了省略号或截断了数据。用第 5 节的哈希校验区分数据损坏和显示问题 |
| 直接粘贴有效，点击网页中的链接却打不开 | 现代浏览器出于安全考虑会限制网页主动发起的顶层 Data URL 导航。可在新标签页手动粘贴完整地址验证 [4] |

## 参考资料

1. [RFC 4648，§4 与 §12](https://www.rfc-editor.org/rfc/rfc4648.html#section-4)　Base64 字符表、填充与安全性。
2. [W3C，PNG 文件结构与签名](https://www.w3.org/TR/png-3/#5PNG-file-signature)　PNG 字节签名、图像数据及解码。
3. [RFC 2397，Data URL 语法](https://www.rfc-editor.org/rfc/rfc2397.html)　媒体类型、Base64 标记与数据的分隔方法。
4. [MDN 中文，data: URL](https://developer.mozilla.org/zh-CN/docs/Web/URI/Reference/Schemes/data)　浏览器解析、示例和使用限制。
5. [CommonMark，图片语法](https://spec.commonmark.org/0.31.2/#images)　行内图片与引用式图片。

[wave]: data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKAAAAAwCAMAAAChd4FcAAAABlBMVEUQJDtT6MtBMb8FAAAAQklEQVR42u3XoQ0AQAgEQb7/pqkA8SSAmZUXxFgiJEka7dWN3gNuAk92QEBAQEBAQEBAQEBAwB/g1XsJuAaUJKlVAmymAyhjCnBBAAAAAElFTkSuQmCC

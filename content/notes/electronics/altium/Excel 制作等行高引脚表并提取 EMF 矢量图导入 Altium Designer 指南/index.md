<!-- note {"published": "2026-12-16", "keywords": ["Altium", "Pinout", "矢量图"]} -->

# Excel 制作等行高引脚表并提取 EMF 矢量图导入 Altium Designer 指南

在绘制高密度 B2B 连接器（如 Samtec LPAM 系列）或核心板引脚定义图时，通过 **Excel 制表 + 矢量图元（`.emf`）导入 Altium Designer**，既能像原生态字体一样**无限放大不模糊**，又能通过精确的物理高度控制实现与连接器引脚 `100mil` 间距的严丝合缝对齐。

---

## 一、在 Excel 中制作等行高引脚对照表

1. **整理纯数据区域（不含标题行）**
   * 新建或打开引脚定义表，仅保留**引脚功能名称**与**引脚编号**两列（例如 `50 行 × 2 列`）。
   * **注意**：不要将顶部标题文字（如 `J4-1 (A01-A50)`）包含在导出的表格区域内，标题应在 Altium Designer 中使用原生文本（`Place` > `Text String`）单独放置，以确保后续总高度按 $N \times 100\text{mil}$ 精确计算。
2. **统一设置行高与样式**
   * 框选所有引脚数据行，右键点击行号选择 **行高（Row Height）**，输入统一数值（如 `20`），确保每一行的垂直像素高度严格相等。
   * **推荐配色方案**：
     * **GND（接地）**：天蓝色填充（`RGB: 0, 176, 240` / `#00B0F0`）
     * **普通信号**：浅灰蓝色填充（`RGB: 217, 225, 242` / `#D9E1F2`）
     * **电源引脚（如 VCC12V0）**：橙黄色填充（`RGB: 255, 192, 0` / `#FFC000`）
     * **NC（空脚）**：浅灰色填充（`RGB: 242, 242, 242` / `#F2F2F2`）
   * 为选中区域添加**所有框线**（细黑实线）。

---

## 二、从 Excel 导出纯矢量 `.emf` 文件的三种方法

### 方法 1：直接解压 `.xlsx` 提取原始 `.emf`（最推荐，零白边、无需第三方软件）

直接从 Excel 内部提取原生剪贴板矢量图元，可完全避免 PowerPoint 另存为图片时自动添加外围透明白边的问题：

1. 在 Excel 中框选目标引脚单元格区域（如 `A3:B52`）。
2. 点击顶部菜单栏 **开始（Home）** > **复制（Copy）** 右侧的小下拉箭头 > 选择 **复制为图片...（Copy as Picture...）**。
3. 在弹出的对话框中：
   * **外观（Appearance）**：选择 **如打印效果（As shown when printed）**（*关键：此选项生成纯矢量图元，而非屏幕低分位图*）。
   * **格式（Format）**：选择 **图片（Picture）**，点击 **确定**。
4. 在当前 Excel 空白处按 `Ctrl + V` 将其粘贴为一个图片对象，随后按 `Ctrl + S` 保存文件（例如 `pinout.xlsx`）并关闭 Excel。
5. 将 `pinout.xlsx` 的文件后缀名重命名为 **`pinout.zip`** 并解压。
6. 打开解压后文件夹中的 **`xl\media\`** 目录，即可直接获取名为 **`image1.emf`** 的无白边纯矢量文件。

---

### 方法 2：使用 Excel VBA 宏一键批量导出多个子表为 `.emf`

当需要批量处理多个连接器子符号（如 `J4-1` 至 `J4-8`、`J5-1` 至 `J5-8`）时，可使用 VBA 宏自动将选中区域导出为独立 `.emf` 文件：

1. 在 Excel 中按 `Alt + F11` 打开 VBA 编辑器，点击 **插入** > **模块**，粘贴以下代码：
   ```vba
   Sub ExportSelectionToEMF()
       Dim rng As Range
       Dim chtObj As ChartObject
       Dim savePath As String
       
       If TypeName(Selection) <> "Range" Then
           MsgBox "请先框选需要导出的单元格区域！", vbExclamation
           Exit Sub
       End If
       
       Set rng = Selection
       savePath = ThisWorkbook.Path & "\" & ActiveSheet.Name & ".emf"
       
       ' 以矢量打印机图元格式复制选区
       rng.CopyPicture Appearance:=xlPrinter, Format:=xlPicture
       
       ' 创建无边框临时图表容器并导出 EMF
       Set chtObj = ActiveSheet.ChartObjects.Add(0, 0, rng.Width, rng.Height)
       chtObj.Chart.ChartArea.Border.LineStyle = xlNone
       chtObj.Activate
       chtObj.Chart.Paste
       chtObj.Chart.Export Filename:=savePath, FilterName:="EMF"
       
       chtObj.Delete
       MsgBox "已成功导出矢量图：" & vbCrLf & savePath, vbInformation
   End Sub
   ```
2. 回到 Excel 表格，框选需要导出的 50 行引脚区域，按 `Alt + F8` 运行 `ExportSelectionToEMF`，即可在当前工作簿同级目录下生成对应工作表名称的 `.emf` 文件。

---

### 方法 3：PowerPoint 中转另存（及白边消除技巧）

1. 在 Excel 中执行 **复制为图片（如打印效果 -> 图片）**，打开空白 PowerPoint 幻灯片，右键选择 **选择性粘贴** > **图片（增强型图元文件）**。
2. 右键点击粘贴后的表格图片 > **另存为图片...** > 保存类型选择 **`增强型 Windows 元文件 (*.emf)`**。
3. **白边处理提示**：PowerPoint 导出的 `.emf` 默认会在四周附加约 `20~30mil` 的透明留白区。如需彻底裁去白边，可用免费矢量软件 **Inkscape** 打开该 `.emf`，按 `Ctrl + A` 全选后按 `Ctrl + Shift + R`（调整页面大小以适应所选内容），再另存为 `.emf` 即可（或在 Altium Designer 中通过微调 `Height` 补偿白边高度）。

---

## 三、导入 Altium Designer 24.10.1 的精确对齐设置

Altium Designer 原理图连接器相邻引脚的标准间距为 **`100mil`**。假设当前子符号共有 $N$ 个引脚（如 50 个引脚），按以下步骤配置即可实现 100% 精确对齐：

1. **放置矢量图形**
   * 打开原理图编辑界面，点击顶部菜单 **Place** > **Graphic**。
   * 在 B2B 连接器符号左侧任意拉出一个矩形框，在弹出的文件对话框中选择准备好的 `.emf` 文件。
2. **配置 Properties（属性）面板核心参数**
   * 单击选中刚放入的表格图形，打开右侧 **Properties** 面板，依次完成以下 4 项设置：
     * **勾选 `Embedded`（内嵌）**：将 `.emf` 矢量数据直接打包存入 `.SchDoc` 原理图文件内部。即使将工程发送给他人或移动路径，图片也不会丢失。
     * **取消勾选 `Border`（边框）**：去掉 Altium Designer 默认附加的外围矩形框线，避免与表格自带黑框重叠。
     * **取消勾选锁链图标（`Keep Aspect Ratio`）**：解除宽高比锁定，允许单独设定精确高度。
     * **设置精确高度 `Height`**：输入 **`5000mil`**（计算公式：$\text{行数 } N \times 100\text{mil}$；例如 50 Pin 填 `5000mil`，40 Pin 填 `4000mil`）。**Width** 可根据文字美观度自由设为 `800mil ~ 1200mil`。
3. **计算 `50mil` 半格偏移实现精准对齐**
   * 在 Altium Designer 中，Image 对象的 `Location (X/Y)` 坐标锚点位于**图片的左上角**。
   * 查看右侧 B2B 连接器**第 1 个引脚**水平连线的 Y 坐标（假设为 $Y_{\text{pin1}}$，例如 `3650mil`）。
   * 将图片的 **Y 坐标**直接设置为：
     $$Y_{\text{image}} = Y_{\text{pin1}} + 50\text{mil}$$
     （即填入 `3700mil`）。由于第 1 脚位于第 1 行单元格的垂直正中心（距上框线 `50mil`），设置此坐标后，第 1 行至第 50 行的每一个单元格中心线都会与对应引脚连线精确重合。
4. **添加顶部标题文字**
   * 使用原理图原生文本工具（**Place** > **Text String**）在表格上方 `50mil ~ 100mil` 处放置位号与分组标识（如 `J4-1 (A01-A50)`），保持工程字体统一且支持 `Ctrl + F` 全局文本搜索。
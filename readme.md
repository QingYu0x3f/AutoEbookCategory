# AutoEbookCategory

这是一个使用Python的ebooklib库实现电子书自动管理的项目，目前已实现epub文件的读取和文本提取功能。

## 功能特性

- 通过绝对路径或相对路径访问epub文件
- 使用ebooklib库读取epub文件内容
- 提取epub文件中的所有文本内容
- 将提取的文本保存为txt文件

## 安装依赖

```bash
pip install ebooklib
```

## 使用方法

### 基本用法

```python
from test import AutoEbookCategory

# 创建实例
ebook_manager = AutoEbookCategory()

# 打开epub文件（支持相对路径或绝对路径）
ebook_manager.open_epub("example.epub")  # 相对路径
# ebook_manager.open_epub("C:\\Users\\User\\Documents\\example.epub")  # 绝对路径

# 提取文本
text_content = ebook_manager.extract_text()

# 保存为txt文件（默认与epub文件同目录下的同名txt文件）
ebook_manager.save_as_txt()
# 或指定输出路径
# ebook_manager.save_as_txt("output.txt")
```

### 一站式处理

```python
# 一站式处理：打开、提取文本、保存为txt
ebook_manager.process_epub("example.epub", "output.txt")
```

### 命令行交互

直接运行脚本可以进行命令行交互：

```bash
python test.py
```

然后按照提示输入epub文件路径即可。

## 项目结构

```
AutoEbookCategory/
├── test.py          # 主程序文件，包含AutoEbookCategory类
└── readme.md        # 项目说明文档
```

## 开发计划

- [x] epub文件读取功能
- [x] 文本内容提取功能
- [x] 文本保存为txt文件功能
- [ ] 电子书分类功能
- [ ] 批量处理功能
- [ ] GUI界面

## 注意事项

- 请确保安装了ebooklib库
- 支持的文件格式：.epub
- 文本提取会自动去除HTML标签
- 默认编码：UTF-8

## 许可证

MIT
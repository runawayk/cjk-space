# 空格娘 · cjk-space

[![tests](https://github.com/runawayk/cjk-space/actions/workflows/tests.yml/badge.svg)](https://github.com/runawayk/cjk-space/actions/workflows/tests.yml)

给中文和英文、数字之间补上空格的小工具。中文排版里，中英文之间留一点空隙会好读很多，但手动敲空格太累——交给空格娘吧。

**处理前**

```
我在ChatGPT里问它Python怎么写，它说用`print`就行。
```

**处理后**

```
我在 ChatGPT 里问它 Python 怎么写，它说用`print`就行。
```

纯 Python 标准库实现，零依赖，支持 Python 3.8+。

## 特性

- 只在中文（含日文假名）与 ASCII 字母、数字相邻处补一个空格
- 不删已有空格，不改标点，跑多少次结果都一样
- 自动跳过行内代码、围栏代码块、URL、HTML 标签和注释
- 支持文件、目录、管道输入，带 `--check` 和 `--diff`，可以放进 CI

## 安装

```bash
git clone https://github.com/runawayk/cjk-space.git
cd cjk-space
pip install -e .
```

不想安装也可以直接跑：

```bash
python3 -m cjk_space README.md
```

## 用法

```bash
# 处理单个文件，输出到终端（不改原文件）
cjk-space README.md

# 原地修改
cjk-space -i README.md

# 递归处理目录（默认只处理 .md / .markdown / .txt）
cjk-space -i docs/

# 只看差异
cjk-space --diff README.md

# CI 检查：有文件需要处理时返回退出码 1
cjk-space --check docs/

# 管道
cat draft.md | cjk-space
```

### 作为库使用

```python
from cjk_space import format_text

print(format_text("使用Python写入"))
# 使用 Python 写入
```

## 会处理什么、不会处理什么

会处理：

- `中文abc` → `中文 abc`
- `abc中文` → `abc 中文`
- `第3章` → `第 3 章`

不会处理：

- 行内代码：`git push`、`中文abc`
- 围栏代码块：` ``` ` 或 `~~~` 包起来的内容（未闭合时，后面全部原样保留）
- URL：`https://example.com/中文abc`
- HTML 标签及属性、HTML 注释：`<span title="中文abc">`
- 标点：`中文,English` 保持原样，不会变成 `中文 ,English`
- 缩进式代码块（4 个空格开头）没有做识别，需要的话请改用围栏代码块

## 开发

```bash
python3 -m unittest discover -v
```

GitHub Actions 会在 3.9 / 3.12 / 3.13 上跑同一套测试。

## License

[MIT](LICENSE)

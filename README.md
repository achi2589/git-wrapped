# git-wrapped

**1 秒把任意本地 Git 仓库生成高颜值「年度代码报告（Year in Code）」HTML 页面。零依赖，100% 本地离线。**

[English](./README_EN.md) | [简体中文](./README.md)

![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![Offline](https://img.shields.io/badge/privacy-100%25%20offline-purple)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

<!-- 想放预览图：把截图保存为 assets/preview.png，然后取消下面这行的注释 -->
<!-- ![git-wrapped 年度报告预览](./assets/preview.png) -->

## 这是什么

一个零依赖、纯标准库的 Python 脚本，直接读取本地 `git log`，离线分析后生成一个适合截图分享的年度编程总结页。不联网、不需要 GitHub OAuth，公司内网或私有仓库也能跑。

## 功能特性

- **中英双语**：报告默认输出**中文**，`--lang en` 一键切英文，界面文案、月份、星期、提示全部本地化。
- **全新视觉**：终端 × 编辑部风格，等宽字体主视觉 + 衬线人设文案 + 酸橙主色调，带错峰入场动画与数字滚动，自适应移动端，也可直接 `打印为 PDF`。
- **全年提交热力图**：仿 GitHub 的 52 周 × 7 天贡献网格，颜色深浅对应每天提交量。
- **开发者人格**：按提交时段自动判定编码节律 —— 夜猫子架构师 / 周末战士 / 早鸟工匠 / 稳健交付者。
- **核心指标**：提交总数、净增行数、新增/删除行数、活跃天数、日均提交、最长连续提交、最忙月份、周五 17 点后提交。
- **可视化图表**：每月节奏、时段（0–23 时）分布、主要文件类型、改动最多的文件、主要贡献者排行。

## 快速开始

在本仓库根目录，直接分析任意本地 Git 仓库：

```bash
# 生成中文报告（默认）
python git_wrapped.py /path/to/repo --year 2026 -o report.html

# 生成英文报告
python git_wrapped.py /path/to/repo --year 2026 --lang en -o report-en.html

# 在某个仓库里就地运行（默认当前目录）
cd /path/to/repo && python /path/to/git-wrapped/git_wrapped.py

# 只看自己的提交
python git_wrapped.py /path/to/repo --author "你的名字"
```

用浏览器打开生成的 HTML 即可查看、截图或 `Ctrl/Cmd + P` 导出 PDF。

## 命令行参数

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| `repo` | 本地 Git 仓库路径（位置参数，可省略） | 当前目录 |
| `--year` | 目标年份 | 当前年份 |
| `--lang` | 报告语言：`zh`（中文）或 `en`（英文） | `zh` |
| `--author` | 按作者名 / 邮箱筛选提交 | 不限 |
| `-o, --output` | 输出 HTML 文件路径 | `git-wrapped-<年份>.html` |

## 报告内容与统计口径

所有数据都来自目标仓库指定年份（及可选 `--author` 过滤）的 `git log`，无外部来源：

- **提交总数**：符合条件的 commit 条数。
- **新增 / 删除行数**：逐条 commit 累加 `git log --numstat` 的 added / deleted。二进制或无法统计的文件计为 0。
- **净增行数**：新增 − 删除。
- **活跃天数**：有提交的日历日去重计数。
- **日均提交**：提交总数 ÷ 活跃天数（保留 1 位小数）。
- **最长连续**：连续每天都有提交的最长天数。
- **最忙月份 / 每月节奏**：按提交发生月份统计。
- **时段分布 / 热力图**：按每条 commit 记录的**作者提交时间（含其时区）** 的小时 / 星期统计；跨时区协作时，展示的是提交发生时的当地时间，而非你的浏览时区。
- **主要文件类型 / 改动最多的文件 / 主要贡献者**：分别按后缀、文件、作者的“改动次数”排序，取前若干名。

## 运行测试

```bash
python test_git_wrapped.py
```

标准库测试覆盖 Git 历史解析、年份筛选、连续提交、人格分类、中英双语渲染、热力图、HTML 转义、空报告与 CLI 参数。

## 隐私

脚本只在本地执行 `git log`，全程离线，不发起任何网络请求，也不上传任何代码或提交信息。

## 来源与致谢

本项目基于 [chanceline-max/git-wrapped](https://github.com/chanceline-max/git-wrapped)（MIT 协议）二次开发。主要改动：中英文双语（默认中文）、全新视觉设计、新增全年提交热力图与若干年度指标。原始代码版权归其贡献者所有，`LICENSE` 中已同时保留上游与本仓库的版权声明。

## 开源协议

本仓库以 [MIT](./LICENSE) 协议发布，并保留上游项目的版权声明与许可文本（MIT 要求在再分发的副本中保留原始版权与许可声明）。

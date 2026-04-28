markdown
# Karpathy 风格长上下文知识库

**作者**：22041332 殷浩哲  
**项目**：基于阿里云百炼（通义千问）的长上下文知识库问答系统  
**设计理念**：无需向量检索，让 LLM 直接"读完"全部文档后回答问题（Karpathy 风格）

---

## 🧠 项目简介

本项目实现了一个 **Karpathy 风格的长上下文知识库**，核心思想是：

> 不依赖 RAG（Retrieval-Augmented Generation），而是将知识库中的所有文档一次性放入 LLM 的上下文中，让模型直接阅读全部内容后进行回答。

它特别适合：
- 小到中型知识库（几十到上百个 Markdown 文件）
- 需要高准确率、可追溯来源的问答场景
- 与 Obsidian 等笔记工具联动

---

## 📁 项目目录结构
.
├── raw/ # 原始资料目录（待编译）
├── wiki/ # 知识库目录（最终可问答的 Markdown 文件）
│ ├── README.md
│ ├── concepts/ # 示例概念子目录
│ └── people/ # 示例人物子目录
├── outputs/ # 问答记录输出目录
│ └── sessions/ # 交互式会话记录
├── knowledge_base.py # 主程序
└── README.md # 项目说明

text

程序会自动创建上述目录结构。

---

## 🔧 环境要求

- Python 3.8+
- 阿里云百炼 API Key（通义千问模型）

---

## 📦 安装与配置

### 1. 克隆或下载项目

```bash
git clone <your-repo-url>
cd karpathy-kb
2. 安装依赖
bash
pip install requests
3. 配置 API Key
打开 knowledge_base.py，修改：

python
DEEPSEEK_API_KEY = "你的阿里云百炼 API Key"
支持通义千问兼容模式接口（dashscope 兼容模式）

🚀 使用方法
方式一：单次提问
bash
python knowledge_base.py
选择 1，输入问题，程序会加载整个 wiki/ 目录并返回答案。

方式二：交互式问答
bash
python knowledge_base.py
选择 2，进入交互模式：

输入问题

load → 重新加载知识库

compile → 编译（预留功能）

exit → 退出

方式三：查看目录结构
bash
python knowledge_base.py
选择 3，仅显示当前项目文件结构。

📚 知识库内容管理
✅ 支持的文件格式（raw 目录）
.md / .txt

.pdf（仅标记，需自行扩展解析）

.html / .htm

✅ 支持的知识库格式（wiki 目录）
任意深度的 .md 文件

Obsidian 风格的 [[双向链接]]（不做特殊处理，直接作为文本）

示例启动
首次运行时，如果 wiki/ 目录为空，程序会自动创建示例文件：

text
wiki/
  README.md
  concepts/示例概念.md
  people/示例人物.md
你可以用 Obsidian 打开 wiki/ 目录进行编辑和维护。

🧪 示例问答
知识库内容（概念文件）：

markdown
# 示例概念

## 定义
这是一个示例概念页面，用于展示 wiki 的结构。
提问：

text
什么是示例概念？
回答示例：

text
根据【concepts/示例概念.md】，示例概念是一个用于展示 wiki 结构的示例内容。
💾 问答记录
所有问答会自动保存在 outputs/ 目录下：

qa_20260330_143022.json → 结构化 JSON

qa_20260330_143022.md → 可读 Markdown

包含：

问题 / 答案

时间戳

Token 消耗统计

⚙️ 高级说明
为什么叫 Karpathy 风格？
Andrej Karpathy 曾多次提到：对于中小规模知识库，直接让 LLM 读完所有文档的效果往往优于 RAG。

模型配置
API：https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions

模型：qwen3.5-plus-2026-04-20

Temperature：0.3（低随机性，高确定性）

Max Tokens：2000

📌 注意事项
API Key 请勿提交到公开仓库

每次提问都会重新加载全部文档（适合几十个文件的小型知识库）

PDF / HTML 需要额外解析器（当前仅占位）

🛠️ 后续扩展建议
实现 compile 命令：将 raw/ 中的 PDF/网页自动编译为 Markdown

增加文档缓存机制，避免重复读取

支持多轮对话记忆

支持命令行参数（如 --question "xxx"）

📄 许可证
MIT License

🙋 问题反馈
如有问题，欢迎提 Issue 或联系作者。
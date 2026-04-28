import os
import json
import requests
from pathlib import Path
from datetime import datetime

# ==================== 配置区域 ====================
# 阿里云百炼 API Key
DEEPSEEK_API_KEY = "sk-85afcae7201e496bb0867b86869fe4ae"   # ⚠️ 记得保护你的Key

# 项目根目录（自动检测，也可手动指定）
BASE_DIR = Path(__file__).parent

# 目录结构配置
RAW_DIR = BASE_DIR / "raw"           # Stage 1: 原始资料
WIKI_DIR = BASE_DIR / "wiki"         # Stage 2: 编译后的知识库
OUTPUTS_DIR = BASE_DIR / "outputs"   # Stage 5: 问答输出归档
SESSIONS_DIR = OUTPUTS_DIR / "sessions"

# 阿里云百炼兼容模式 API 地址
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

# 模型名称
MODEL_NAME = "qwen3.5-plus-2026-04-20"

# 自动创建必要的目录
for dir_path in [RAW_DIR, WIKI_DIR, OUTPUTS_DIR, SESSIONS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)
# =================================================


class KarpathyKB:
    """Karpathy风格长上下文知识库：LLM直接阅读全部文档"""
    
    def __init__(self, wiki_dir=WIKI_DIR, api_key=DEEPSEEK_API_KEY):
        self.wiki_dir = Path(wiki_dir)
        self.api_key = api_key
        self.current_session = None
        
    def load_all_docs(self, include_subdirs=True):
        """加载整个wiki目录下的所有markdown文件（支持子目录）"""
        all_content = []
        
        if not self.wiki_dir.exists():
            print(f"❌ 目录不存在: {self.wiki_dir}")
            return ""
        
        # 递归查找所有 .md 文件
        if include_subdirs:
            md_files = list(self.wiki_dir.rglob("*.md"))
        else:
            md_files = list(self.wiki_dir.glob("*.md"))
        
        if not md_files:
            print(f"❌ 没有找到任何 .md 文件: {self.wiki_dir}")
            return ""
        
        print(f"📚 正在加载 {len(md_files)} 个知识库文件...")
        
        # 按路径深度排序，让根目录的README.md先加载
        md_files.sort(key=lambda p: (p.name != "README.md", len(p.parents)))
        
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            # 显示相对路径，便于识别文件位置
            rel_path = md_file.relative_to(self.wiki_dir)
            all_content.append(f"# [{rel_path}]\n{content}")
            print(f"   ✓ 已加载: {rel_path}")
        
        full_text = "\n\n---\n\n".join(all_content)
        print(f"✅ 加载完成，共 {len(full_text)} 字符")
        return full_text
    
    def load_raw_docs(self):
        """加载 raw 目录下的原始资料（用于编译阶段）"""
        all_content = []
        
        if not RAW_DIR.exists():
            print(f"❌ raw 目录不存在: {RAW_DIR}")
            return ""
        
        # 支持的文件扩展名
        extensions = ["*.md", "*.txt", "*.pdf", "*.html", "*.htm"]
        all_files = []
        for ext in extensions:
            all_files.extend(RAW_DIR.rglob(ext))
        
        if not all_files:
            print(f"❌ raw 目录下没有找到任何文档")
            return ""
        
        print(f"📄 正在加载 {len(all_files)} 个原始文档...")
        
        for file_path in all_files:
            rel_path = file_path.relative_to(RAW_DIR)
            
            # 尝试读取文本内容（PDF需要额外处理，这里只做简单提示）
            if file_path.suffix.lower() == '.pdf':
                content = f"[PDF文件: {file_path.name}] 请使用专门的PDF解析器读取"
                print(f"   ⚠️  PDF文件跳过解析: {rel_path}")
            else:
                try:
                    content = file_path.read_text(encoding="utf-8")
                    print(f"   ✓ 已加载: {rel_path}")
                except Exception as e:
                    content = f"[读取失败: {e}]"
                    print(f"   ❌ 读取失败: {rel_path}")
            
            all_content.append(f"# [{rel_path}]\n{content}")
        
        full_text = "\n\n---\n\n".join(all_content)
        print(f"✅ 原始资料加载完成，共 {len(full_text)} 字符")
        return full_text
    
    def ask(self, question, save_to_outputs=True):
        """向知识库提问，让Qwen阅读全部文档后回答"""
        
        context = self.load_all_docs()
        if not context:
            return "错误：无法加载知识库，请检查 wiki 目录是否存在且包含 .md 文件"
        
        print(f"\n🤔 正在提问：{question}")
        
        messages = [
            {
                "role": "system",
                "content": """你是一个专业的知识库助手。用户的提问基于下面的知识库内容。
请严格遵守以下规则：
1. 只根据提供的知识库内容回答，不引入外部知识
2. 回答要准确、简洁、有条理
3. 引用信息来源时，用【文件路径】标注来自哪个文档
4. 如果知识库中没有相关信息，明确告知"知识库中暂无相关内容"
5. 如果问题需要综合多个文档的信息，请进行跨文档整合"""
            },
            {
                "role": "user",
                "content": f"【知识库内容】\n{context}\n\n【用户问题】\n{question}\n\n请根据以上知识库内容回答问题。"
            }
        ]
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": MODEL_NAME,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 2000
        }
        
        try:
            print("📡 正在调用阿里云百炼 API...")
            response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            
            usage = result.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", "未知")
            completion_tokens = usage.get("completion_tokens", "未知")
            
            print(f"✅ 回答完成 | 输入token: {prompt_tokens} | 输出token: {completion_tokens}")
            
            # 保存问答记录
            if save_to_outputs:
                self._save_qa_record(question, answer, prompt_tokens, completion_tokens)
            
            return answer
            
        except requests.exceptions.RequestException as e:
            return f"❌ API调用失败：{e}"
        except Exception as e:
            return f"❌ 发生错误：{e}"
    
    def _save_qa_record(self, question, answer, prompt_tokens, completion_tokens):
        """保存问答记录到 outputs 目录"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        record = {
            "timestamp": timestamp,
            "question": question,
            "answer": answer,
            "token_usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens if isinstance(prompt_tokens, int) else "未知"
            }
        }
        
        # 保存为 json
        json_path = OUTPUTS_DIR / f"qa_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)
        
        # 同时保存为 markdown（便于阅读）
        md_path = OUTPUTS_DIR / f"qa_{timestamp}.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# 问答记录\n\n")
            f.write(f"**时间**: {timestamp}\n\n")
            f.write(f"**Token消耗**: 输入={prompt_tokens}, 输出={completion_tokens}\n\n")
            f.write(f"## 问题\n\n{question}\n\n")
            f.write(f"## 答案\n\n{answer}\n\n")
        
        print(f"💾 问答记录已保存: {json_path.name}")
    
    def ask_interactive(self):
        """交互式问答模式"""
        print("\n" + "="*50)
        print("🤖 Karpathy 知识库问答系统 (通义千问版)")
        print("="*50)
        print("指令：")
        print("  输入问题 → 开始问答")
        print("  'exit'   → 退出")
        print("  'load'   → 重新加载知识库")
        print("  'compile' → 编译 raw 目录到 wiki（需要实现）")
        print("-"*50)
        
        self._cached_context = self.load_all_docs()
        if not self._cached_context:
            print("❌ 知识库加载失败，请检查 wiki 目录")
            return
        
        while True:
            question = input("\n💬 你的问题：").strip()
            
            if question.lower() == 'exit':
                print("👋 再见！")
                break
            elif question.lower() == 'load':
                self._cached_context = self.load_all_docs()
                continue
            elif question.lower() == 'compile':
                print("⚠️  编译功能暂未实现，请使用 compiler.py")
                continue
            elif not question:
                continue
            
            messages = [
                {"role": "system", "content": "你是专业的知识库助手。只根据知识库内容回答，标注信息来源【文件路径】。"},
                {"role": "user", "content": f"【知识库】\n{self._cached_context}\n\n【问题】\n{question}"}
            ]
            
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            payload = {"model": MODEL_NAME, "messages": messages, "temperature": 0.3}
            
            try:
                print("   ⏳ 思考中...")
                response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
                answer = response.json()["choices"][0]["message"]["content"]
                print(f"\n📖 答案：\n{answer}")
                
                # 保存交互问答记录
                self._save_qa_record(question, answer, "未知", "未知")
            except Exception as e:
                print(f"❌ 错误：{e}")
    
    def show_structure(self):
        """显示当前目录结构"""
        print("\n📁 当前项目结构：")
        print(f"   根目录: {BASE_DIR}")
        print(f"   ├── raw/          (原始资料) → {len(list(RAW_DIR.rglob('*'))) if RAW_DIR.exists() else 0} 个文件")
        print(f"   ├── wiki/         (知识库) → {len(list(WIKI_DIR.rglob('*.md')))} 个 .md 文件")
        print(f"   ├── outputs/      (问答记录) → {len(list(OUTPUTS_DIR.glob('*.json')))} 个记录")
        print(f"   └── knowledge_base.py (当前程序)")


def create_sample_wiki():
    """创建示例 wiki 目录结构（如果没有的话）"""
    
    # 创建子目录
    concepts_dir = WIKI_DIR / "concepts"
    people_dir = WIKI_DIR / "people"
    concepts_dir.mkdir(parents=True, exist_ok=True)
    people_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建 README.md
    readme_path = WIKI_DIR / "README.md"
    if not readme_path.exists():
        readme_path.write_text("""# 知识库索引

欢迎来到你的个人知识库！

## 目录结构
- `concepts/` - 核心概念页面
- `people/` - 人物介绍页面

## 使用说明
1. 在 Obsidian 中打开此目录
2. 使用 `[[双向链接]]` 关联相关概念
3. 运行 `knowledge_base.py` 进行问答
""", encoding="utf-8")
        print(f"✅ 已创建: {readme_path}")
    
    # 创建示例概念文件
    example_concept = concepts_dir / "示例概念.md"
    if not example_concept.exists():
        example_concept.write_text("""# 示例概念

## 定义
这是一个示例概念页面，用于展示 wiki 的结构。

## 相关内容
- [[另一个示例概念]]
- [[相关人物]]

## 备注
你可以删除或修改这个文件，放入你自己的内容。
""", encoding="utf-8")
        print(f"✅ 已创建: {example_concept}")
    
    # 创建示例人物文件
    example_people = people_dir / "示例人物.md"
    if not example_people.exists():
        example_people.write_text("""# 示例人物

## 简介
这是一个示例人物页面。

## 贡献
- 与 [[示例概念]] 相关
""", encoding="utf-8")
        print(f"✅ 已创建: {example_people}")


if __name__ == "__main__":
    import time
    
    # 显示作者信息
    print("=" * 50)
    print("作者：22041332 殷浩哲")
    print("项目：Karpathy风格长上下文知识库")
    print("=" * 50)
    
    # 创建示例 wiki 结构（如果需要）
    if not list(WIKI_DIR.glob("*.md")) and not list(WIKI_DIR.rglob("*.md")):
        print("\n⚠️  wiki 目录为空，正在创建示例结构...")
        create_sample_wiki()
    
    kb = KarpathyKB()
    
    # 显示目录结构
    kb.show_structure()
    
    print("\n请选择运行模式：")
    print("1. 单次提问")
    print("2. 交互式问答")
    print("3. 查看目录结构")
    
    mode = input("请输入数字（1/2/3）：").strip()
    
    if mode == "1":
        question = input("\n请输入问题：")
        answer = kb.ask(question)
        print(f"\n📖 答案：\n{answer}")
    elif mode == "2":
        kb.ask_interactive()
    elif mode == "3":
        kb.show_structure()
    else:
        print("无效输入")
    
    # 退出前暂停
    print("\n" + "=" * 50)
    print("程序执行完毕，5秒后自动退出...")
    for i in range(5, 0, -1):
        print(f"   {i} 秒后退出...", end="\r")
        time.sleep(1)
    print("   👋 退出！              ")
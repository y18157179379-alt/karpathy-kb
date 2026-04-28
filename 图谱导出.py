import json
import re
import os
from pathlib import Path

try:
    WIKI_FOLDER = r"C:\Users\UserX\Desktop\karpathy-kb\wiki"
    OUTPUT_PATH = r"C:\Users\UserX\Desktop\knowledge_graph.json"
    
    print(f"正在读取：{WIKI_FOLDER}")
    
    # 检查文件夹是否存在
    if not os.path.exists(WIKI_FOLDER):
        print(f"❌ 错误：文件夹不存在！")
        input("按回车退出...")
        exit()
    
    md_files = list(Path(WIKI_FOLDER).glob("*.md"))
    print(f"找到 {len(md_files)} 个 .md 文件")
    
    # 简单导出
    graph_data = {"nodes": [], "links": []}
    
    for file_path in md_files:
        graph_data["nodes"].append({"id": file_path.stem})
    
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(graph_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 导出成功！文件在：{OUTPUT_PATH}")
    
except Exception as e:
    print(f"❌ 出错：{e}")

input("按回车键退出...")
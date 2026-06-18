# -*- coding: utf-8 -*-
"""验证 Dashboard 数据"""
import json
import os

data_file = r"d:\桌面\虾\.collab\dashboard-data.js"
html_file = r"d:\桌面\虾\.collab\dashboard.html"

with open(data_file, 'r', encoding='utf-8') as f:
    content = f.read()

start = content.index('{')
end = content.rindex('}') + 1
data = json.loads(content[start:end])

print("=" * 50)
print("  Dashboard 数据验证")
print("=" * 50)
print(f"生成时间: {data['generated']}")
print(f"生成者: {data['generated_by']}")
print()
print(f"项目: {data['project']['name']}")
print(f"路径: {data['project']['path']}")
print()
print("--- Git 状态 ---")
print(f"分支: {data['git']['branch']}")
print(f"提交数: {data['git']['total_commits']}")
print(f"最近提交: {data['git']['last_commit_msg']}")
print(f"变更文件: {len(data['git']['pending_changes'])}")
print(f"未跟踪: {len(data['git']['untracked_files'])}")
print()
print("--- 项目统计 ---")
print(f"文件数: {data['project_stats']['total_files']}")
print(f"代码行数: {data['project_stats']['total_lines']}")
print(f"文件类型: {list(data['project_stats']['file_types'].keys())[:5]}")
print()
print(f"任务总数: {len(data['tasks'])}")
print(f"成员数: {len(data['members'])}")
print(f"活动记录: {len(data['recent_activity'])}")
print()
print(f"Dashboard HTML: {'[OK]' if os.path.exists(html_file) else '[ERROR]'}")
print(f"数据文件大小: {os.path.getsize(data_file)} bytes")
print()
print("[OK] 验证完成 - 数据结构完整!")
print()
print("打开 .collab/dashboard.html 查看可视化界面")

# 多Agent协作系统 (Multi-Agent Collaboration System)

> 一个基于文件系统的多AI助手协作框架，支持任务流转、Dashboard可视化、团队协调

## 项目简介

这是一个创新的多智能体（Multi-Agent）协作系统，旨在让多个AI助手能够像真实团队一样协同工作。项目采用**零依赖设计**，使用文件系统作为消息总线，通过JSON任务文件实现异步协作。

### 核心特性

- **多团队协作**：支持4个AI团队（Claude、Trae、Trae Work、WorkBuddy），共18+个角色
- **任务流水线**：完整的状态流转管理（pending → preassigned → assigned → in_progress → done → confirmed）
- **实时Dashboard**：纯HTML/CSS/JS实现的可视化看板，无需任何前端框架
- **技能系统**：每个AI角色都有可扩展的技能定义文件
- **日志追踪**：完整记录所有操作，便于审计和问题排查
- **定时任务**：自动化的任务分发、状态更新、知识同步

## 目录结构

```
.
├── .collab/                      # 协作系统核心目录
│   ├── tasks/                    # 任务文件目录
│   │   ├── pending/              # 待处理任务
│   │   ├── preassigned/         # 预分配任务
│   │   ├── assigned/             # 已分配任务
│   │   ├── in_progress/         # 进行中任务
│   │   ├── done/                # 已完成任务
│   │   └── rejected/            # 已驳回任务
│   ├── skills/                   # 技能定义
│   │   ├── claude/              # Claude团队技能
│   │   ├── trae/                # Trae团队技能
│   │   ├── trae-work/           # Trae Work团队技能
│   │   └── workbuddy/           # WorkBuddy团队技能
│   ├── logs/                     # 日志目录
│   ├── reports/                  # 报告输出
│   ├── docs/                     # 文档
│   ├── dashboard.html            # 可视化Dashboard
│   ├── dashboard-data.js         # Dashboard数据源
│   ├── teams.json                # 团队配置
│   ├── mcp-registry.json         # MCP工具注册表
│   └── skills/registry.json       # 技能索引
├── docs/superpowers/             # 设计文档
│   ├── specs/                    # 规格说明
│   └── plans/                    # 实现计划
├── setup_collab.py              # 协作系统初始化脚本
├── monitor_and_update.py         # 定时监测与更新脚本
├── scheduler.py                  # 任务调度器
└── verify_dashboard.py          # Dashboard验证脚本
```

## 技术栈

- **Python 3.8+**：核心脚本和自动化
- **纯HTML/CSS/JS**：Dashboard界面，零依赖
- **PlantUML**：状态图可视化
- **JSON**：配置文件和数据存储
- **Markdown**：文档和技能定义
- **Git**：版本控制（可选）

## 快速开始

### 1. 初始化协作系统

```bash
python setup_collab.py
```

这将创建完整的`.collab/`目录结构和所有必要的配置文件。

### 2. 启动定时监测

```bash
# 单次执行
python monitor_and_update.py

# 守护模式（每5分钟执行一次）
python monitor_and_update.py --daemon

# 自定义间隔（每3分钟执行一次）
python monitor_and_update.py --daemon --interval 3
```

### 3. 打开Dashboard

直接在浏览器中打开`.collab/dashboard.html`文件即可查看任务看板。

### 4. 创建第一个任务

在`.collab/tasks/pending/`目录下创建JSON文件：

```json
{
  "id": "20260618-001-sample",
  "title": "示例任务",
  "description": "这是一个示例任务",
  "status": "pending",
  "priority": 2,
  "author": { "team": "claude", "member": "architect" },
  "assignee": null,
  "reviewer": null,
  "created": "2026-06-18T10:00:00+08:00",
  "deadline": "2026-06-19T18:00:00+08:00",
  "tags": ["frontend", "ui"],
  "context": {},
  "history": []
}
```

## 团队角色

### Claude 团队
- **architect**：架构设计 + 任务调度
- **backend-dev**：后端/业务逻辑开发
- **reviewer**：任务审核
- **scheduler**：Skill 分发
- **dashboard-builder**：Dashboard 大改

### Trae 团队
- **ui-dev**：前端/小程序 UI 开发
- **git-mgr**：Git 分支/提交管理
- **web-searcher**：联网搜索
- **previewer**：浏览器预览+终端

### Trae Work 团队
- **task-triager**：任务初分配
- **cron-runner**：定时任务执行
- **dashboard-updater**：Dashboard 增量刷新
- **monitor**：用户操作监测+汇报
- **obsidian-keeper**：Obsidian 知识库同步

### WorkBuddy 团队
- **qq-reporter**：QQ 消息推送
- **wechat-reporter**：微信消息推送
- **feishu-reporter**：飞书消息推送
- **summarizer**：总结报告生成

## 任务状态流转

```
┌──────────┐     ┌─────────────┐     ┌──────────┐     ┌─────────────┐     ┌──────┐     ┌───────────┐
│ pending  │ ──► │ preassigned │ ──► │ assigned │ ──► │ in_progress │ ──► │ done │ ──► │ confirmed │
└──────────┘     └─────────────┘     └──────────┘     └─────────────┘     └──────┘     └───────────┘
     ▲                                                                           │
     │                                                                           ▼
     │                                                                        ┌────────┐
     └──────────────────────────────────────── (驳回后重新进入)                  │rejected│
                                                                                └────────┘
```

## Dashboard 功能

- **任务看板**：拖拽任务卡片进行改派
- **确认/驳回**：在done列可以直接确认或驳回任务
- **成员负载**：实时显示各团队成员的工作负载
- **活动日志**：记录所有操作和任务流转
- **PlantUML状态图**：可视化的状态机图示
- **Git状态**：显示当前分支、提交、变更文件

## 扩展技能系统

每个技能定义都是一个Markdown文件，位于`.collab/skills/{team}/`目录下。

### 技能文件格式

```markdown
# skill: skill-name

**team:** team-name
**member:** member-id
**trigger:** cron:5min | event:assigned/* | user-request
**description:** 技能描述

## Preconditions
- 前置条件列表

## Instructions
### 1. 步骤1
### 2. 步骤2

## Postconditions
- 后置条件列表
```

## 配置文件说明

### teams.json
定义团队成员和角色：

```json
{
  "team-name": {
    "description": "团队描述",
    "members": [
      { "id": "member-id", "role": "角色描述" }
    ]
  }
}
```

### mcp-registry.json
MCP工具注册表，定义各团队可用的工具：

```json
{
  "global": { /* 全局工具 */ },
  "private": {
    "team-name": {
      "tool-name": {
        "description": "工具描述",
        "added": "2026-06-18"
      }
    }
  }
}
```

### skills/registry.json
技能索引，映射技能名称到文件路径：

```json
{
  "team-name": {
    "skill-name": "team-name/skill-name.md"
  }
}
```

## 使用场景

1. **软件开发团队**：协调前端、后端、测试等多个AI助手
2. **文档协作**：多个AI助手分工撰写和维护文档
3. **数据分析**：不同AI助手负责数据收集、处理、可视化
4. **自动化工作流**：定时任务自动执行复杂工作流程

## 开发指南

### 添加新的团队

1. 在`teams.json`中添加团队配置
2. 在`mcp-registry.json`中添加团队的MCP工具
3. 在`skills/registry.json`中添加团队技能索引
4. 创建技能定义文件

### 添加新的技能

在`.collab/skills/{team}/`目录下创建Markdown文件，然后更新`skills/registry.json`。

### 自定义Dashboard

直接编辑`.collab/dashboard.html`，所有CSS和JS都内联在单文件中。

## 注意事项

- `.collab/`目录默认已加入`.gitignore`，不会提交到版本控制
- 任务文件使用原子写入（先写临时文件再改名）确保数据一致性
- Dashboard数据由`monitor_and_update.py`自动生成，请勿手动编辑`dashboard-data.js`

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 贡献指南

欢迎提交Issue和Pull Request！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解更多信息。

## 联系方式

- 项目主页：https://github.com/your-username/collab-system
- 问题反馈：https://github.com/your-username/collab-system/issues

---

**Made with ❤️ by 多Agent协作团队**

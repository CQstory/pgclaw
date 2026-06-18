# Task File Format

## 命名约定
`{YYYYMMDD}-{NNN}-{short-slug}.json`

例如: `20260618-001-ui-login.json`

## 状态流转
pending → preassigned → assigned → in_progress → done → confirmed
                                          ↓
                                       rejected → pending

## 优先级
1 = 紧急, 2 = 高, 3 = 普通, 4 = 低

## 文件位置
| 状态 | 目录 |
|------|------|
| pending | tasks/pending/ |
| preassigned | tasks/preassigned/ |
| assigned | tasks/assigned/ |
| in_progress | tasks/in_progress/ |
| done | tasks/done/ |
| rejected | tasks/rejected/ |

## 协议
1. 先写入临时文件，再改名（原子操作，避免文件被读到一半）
2. 改变状态前，先在 history 数组中追加记录
3. author/assignee/reviewer 使用 `{team:member}` 格式

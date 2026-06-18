# skill: office-distribute

**team:** workbuddy
**member:** qq-reporter | wechat-reporter | feishu-reporter
**trigger:** on-report-ready
**description:** 将生成的报告通过 QQ/微信/飞书分发到指定群组或联系人

## Preconditions
- Report file exists in `.collab/reports/`
- MCP tools for QQ/微信/飞书 are available

## Instructions

### 1. Check report availability
Scan `.collab/reports/` for new reports since last distribution.
Read distribution preferences from `.collab/mcp-registry.json`:
```json
"workbuddy": {
  "distribution": {
    "qq": { "target": "group:开发群" },
    "wechat": { "target": "group:项目群" },
    "feishu": { "target": "chat:协作频道" }
  }
}
```

### 2. Format for each platform
- **QQ/微信**: Short text summary + key stats (character limits apply)
- **飞书**: Rich message card with structured data

### 3. Distribute
Use each platform's MCP tool to send the report:
- QQ: send message to target group
- 微信: send message to target group
- 飞书: send rich card to target chat

### 4. Handle failures
If a platform fails:
- Retry once
- Log failure: `[ISO8601] [DISTRIBUTE_FAIL] platform={platform} reason={error}`
- Continue with other platforms

### 5. Log distribution
Write to `.collab/logs/workbuddy-{member}.log`:
```
[ISO8601] [DISTRIBUTE] platform=qq target=开发群 report=YYYY-MM-DD-daily-report.md status=success
```

## Postconditions
- Report distributed to configured platforms
- Distribution logged per platform

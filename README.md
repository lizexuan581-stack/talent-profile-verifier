# Talent Profile Verifier

面向人才库、学者库和技术专家库的数据核验 Skill。它把人物检索变成一套可审计的流程：身份消歧、多源取证、现职时效检查、教育时间非推算处理、固定字段保护，以及严格的 34/35 列 TSV 输出。

## 适合解决的问题

- 按“中文名 + 英文名 + 现工作单位”核验学者履历
- 从截图或名单逐人补充人才库字段
- 核查本科、硕士、博士的真实时间，不反推入学年份
- 识别同名人物、过期现职、奖项时单位与当前单位的差异
- 输出可直接粘贴到 Excel/钉钉表格的固定列 TSV
- 让 Codex、ChatGPT、Claude、Gemini 或其他联网模型复用同一流程

## 快速开始

### Codex

将本仓库复制到 Codex skills 目录，目录名保持 `talent-profile-verifier`，然后使用：

```bash
git clone https://github.com/lizexuan581-stack/talent-profile-verifier.git ~/.codex/skills/talent-profile-verifier
```

```text
Use $talent-profile-verifier to verify this person and return a source-backed 34-column TSV row:
中文名-English Name-Current Institution
```

### 其他大模型

把 [UNIVERSAL_PROMPT.md](UNIVERSAL_PROMPT.md) 设为系统提示词或项目指令，再提供原始行、截图或姓名—单位关键词组。模型必须具备联网并打开网页的能力。

### 校验输出

```bash
python scripts/validate_tsv.py output.tsv --columns 34
python scripts/validate_tsv.py output.tsv --baseline baseline.tsv --columns 34
python scripts/validate_evidence.py evidence.json
```

若已确认现单位确实变更：

```bash
python scripts/validate_tsv.py output.tsv --baseline baseline.tsv --allow-institution-change
```

## 目录

```text
SKILL.md                         Codex Skill 入口
UNIVERSAL_PROMPT.md              跨模型完整提示词
agents/openai.yaml               Codex UI 元数据
references/schema.md             34/35 列顺序与保护字段
references/research-protocol.md  检索、消歧、时效和冲突流程
references/source-policy.md      来源等级及字段证据要求
schemas/                         结构化字段与证据账本 Schema
scripts/                         TSV 与证据账本校验器
adapters/                        通用聊天与 API 的最短启动指令
docs/                            GitHub Pages 说明站
```

## 最重要的规则

1. 先锁定人物，再查字段；姓名相同不代表是同一个人。
2. 必须打开来源页，不依赖搜索摘要。
3. 当前单位、当前职务和主页必须按执行当天核验。
4. 学位年份不能反推出入学年份；只有结束年时写 `—YYYY`。
5. 无证据的字段保持空白，不写“未知”。
6. 英文名、人才来源分类、人才来源、年份、子奖项、学科领域等保护字段逐字保留。
7. 奖项时单位不等于当前单位；发现单位变更时必须提供当前官方证据并同步现单位开始时间。
8. 每条结果必须通过列数校验，并保留“事实—来源”证据账本。

## 安全与隐私

仓库不包含浏览器 Cookie、API Key、GitHub Token、本机路径或任务缓存。请通过环境变量管理任何搜索 API 凭据，不要把密钥写入提示词、代码、日志或提交记录。

## License

MIT

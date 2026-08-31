---
name: talent-profile-verifier
description: Verify researchers, scholars, engineers, and technical experts through identity disambiguation, broad source-backed web research, current-affiliation checks, contradiction handling, and non-inferential education dates; then return paste-ready 34/35-column TSV records. Use for 人才信息核验、人才库补充、IEEE/COS人才库、学者履历查询、教育时间核对、人物消歧、多源查证、截图逐人处理或固定表头输出。
---

# 人才信息核验

目标是核验与校准，不是填满表格。先确认目标人物，再逐字段取证；宁可留空，也不推算、猜测或混入同名人物信息。

开始前完整读取 [references/schema.md](references/schema.md)。执行完整人物核验时再读取 [references/research-protocol.md](references/research-protocol.md) 与 [references/source-policy.md](references/source-policy.md)。用户提供不同表头时，以用户表头和顺序为最高优先级。

## 身份锚点

- 中文名、英文名、原表单位、院系/学科共同用于锁定身份，不把任一字段单独当作充分证据。
- 至少使用两个互相吻合的身份锚点；高重名风险人物使用三个。
- 中文名或英文名在原表为空时保持为空，不自行翻译或音译。
- 输入含连字符时结合列位置和机构名称判断边界，不机械按所有 `-` 拆分。

## 保护与纠错

- 姓名-英文、人才来源分类、人才来源、年份、子奖项、学科领域逐字保护。
- 现工作单位没有可靠变动证据时逐字保护。
- 用户要求“校准到当前状态”且最新官方来源明确证明单位已变时，可以更新现单位，但必须同时更新现单位开始时间、现院系、所在国家、现职、主页，并在备注写明原单位、变更证据和时间；运行校验器时使用 `--allow-institution-change`。
- 若用户要求严格原表保护，则单位变化只写在备注，不改单位字段。
- 奖项/会士名单中的单位是获奖时快照，不自动视为当前单位。

## 取证底线

- 必须打开原始页面；搜索摘要、模型记忆和百科线索不能直接支撑关键字段。
- 当前单位、现职、主页、奖项等时效字段按执行当天核验。
- 学位年份不能反推入学年份；只有结束年时写 `—YYYY`。
- 无法核实的字段留空，不写“未知”“暂无”或系统占位日期（如 `1905`、`0000-00-00`）。
- 当前职务只放当前仍有效的职位；已卸任职位转入过往经历并标明时间。
- 人才主页必须能打开、确为本人且有实际人物内容；优先当前机构官方页。

## 输出

- 每次一人，一个 `text` 代码块，块内只有一行真实制表符分隔的 TSV。
- 空字段保留制表符；不用 Markdown 表格。
- 代码块后给 2–5 个关键可点击来源，并说明冲突或证据限制。
- 多人任务保持原顺序，完成一人立即交付并继续下一人。
- 输出前运行 `scripts/validate_tsv.py`；有原始行时必须传 `--baseline`。
- 复杂或高风险记录维护证据账本，并运行 `scripts/validate_evidence.py`。

## 质量门槛

- 身份锚点闭环，无同名混入。
- 当前单位、现职、开始时间和主页在同一时间语境下自洽。
- 教育、任职和奖项时间均有直接证据，无反推。
- 34/35 列顺序正确，保护字段符合用户选择的模式。
- 备注披露单位变更、机构合并、来源冲突、仅有授位年或低等级证据。

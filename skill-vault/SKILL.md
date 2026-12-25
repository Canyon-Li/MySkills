---
name: skill-vault
version: 0.1
description: 把用户指定的技能收藏到 MySkills 仓库（本地 D:\Desktop\MySkills，远端 github.com/Canyon-Li/MySkills）。仅在用户显式、主动地要求把某个技能加进/收藏到 MySkills、且明确说出了完整技能名时使用；不要因为对话涉及技能、备份、同步等话题而自动触发。
---

# 收藏技能到 MySkills

把一个技能的完整目录存入 MySkills 仓库并推送 GitHub。这是用户主动收藏技能的入口——用户没有点名技能、没有提到 MySkills 或"收藏/入库"时，不要动。

- 本地仓库：`D:\Desktop\MySkills`
- 远端：`git@github.com:Canyon-Li/MySkills.git`（即 github.com/Canyon-Li/MySkills，origin 已配置并验证过推送）

## 步骤

1. **拿到完整技能名。** 用户必须说出要收藏的技能的完整名字（如"把 quiz-multiselect 加进 MySkills"）。如果用户只是含糊地说"把刚才那个技能存了"而没给名字，先问，不要根据上下文猜一个。
2. **定位技能目录。** 依次在这些位置找与技能名对应的目录：
   - `~/.agents/skills/<名字>/`
   - `~/.zcode/skills/<名字>/`
   - 当前项目的 `.zcode/skills/` 与 `.agents/skills/`
   - 插件缓存 `~/.zcode/cli/plugins/cache/**`（按目录名或 SKILL.md 里的 name 匹配，如用户说 `docx` 对应 `.../documents/*/skills/docx/`）

   找不到就停下并告诉用户，不要猜。收藏的是**整个目录**（SKILL.md、references/、scripts/、assets/ 一个都不能少），不是单个文件。

3. **完整性校验（入库硬门槛）。** 读该技能的 SKILL.md，逐项检查以下 7 条；**任何一条不过就拒绝入库**，输出问题清单，到此为止——不复制、不提交：

   | # | 检查项 | 判定 |
   |---|--------|------|
   | 1 | SKILL.md 存在 | 技能目录里有 SKILL.md |
   | 2 | frontmatter 合法 | 文件以 `---` 开头、有配对的闭合 `---`、中间是可解析的 YAML |
   | 3 | 有版本号 | frontmatter 里有非空的 `version` 字段（如 `0.1`） |
   | 4 | 有主体 | frontmatter 之后是非空正文，不是空壳 |
   | 5 | `name` 合规 | 存在、小写 kebab-case、1–64 字符、与目录名一致 |
   | 6 | `description` 合规 | 存在且非空 |
   | 7 | 附属文件齐全 | 正文明确引用的目录内文件（references/、scripts/、assets/ 下的具体路径）都真实存在 |

   校验只报告、不修复——不要顺手改技能文件，修好是用户的事。报告格式：

   ```
   ✗ <技能名> 校验未通过，未入库：
     1. frontmatter 缺少 version 字段
     2. 正文引用的 references/style-guide.md 不存在
   ```

4. **确定目标子文件夹。** 用户指定了分类子文件夹（如"放到写作类下面"）就放进 `MySkills/<分类>/<技能名>/`——分类名里把 Windows 非法字符 `\/:*?"<>|` 换成 `-`，新分类直接创建；没指定就放顶层 `MySkills/<技能名>/`。
5. **覆盖式复制。** 目标位置已有同名技能时，用当前版本整体覆盖（先删旧目录再复制），不要询问——版本历史由 Git 保留。不修改技能文件本身的内容。
6. **提交并推送。**

   ```
   git -C "D:/Desktop/MySkills" add -A
   git -C "D:/Desktop/MySkills" commit -m "skill: <技能名> v<版本号>"
   git -C "D:/Desktop/MySkills" push
   ```

   推送失败（如网络、凭证问题）时如实报告，不要静默跳过。
7. **汇报。** 告诉用户校验结果（通过）、最终完整路径和推送结果。

## 注意

- 每次添加都要推送到 GitHub，不留"待推送"状态。
- 校验失败 = 拒绝入库 + 问题清单；不存在"带病入库"，也不做"缺 version 自动补默认值"——校验只认现状。
- 本地仓库路径和远端地址是这里的真实来源；仓库搬家时同步更新本文件。

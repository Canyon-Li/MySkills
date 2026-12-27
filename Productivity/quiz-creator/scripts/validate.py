#!/usr/bin/env python3
"""quiz-creator 机械校验脚本。

用法：python -I validate.py <测验页.html>

校验内容（只做机械可判的检查，不判断题干语义——语义自检见 SKILL.md“交付前自检”）：
  1. 页面中所有 data-quiz JSON 块可解析
  2. 每题字段合法：q / options / answers / explain（单选题另有 type="single"）
  3. answers 下标在选项范围内、不重复、非空
  4. type="single" 与“恰好 1 个答案”一致；多选题正确项在 2~4 个
  5. 单选题题干含【单选】标注（警告级）
  6. 题干完全重复（警告级）
  7. 输出每组的正确项个数分布，便于人工核对难度混排

退出码：0 = 全部通过；1 = 存在失败项（警告不计入）。
"""
import argparse
import json
import sys
from html.parser import HTMLParser

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ALLOWED_FIELDS = {"q", "type", "options", "answers", "explain"}


class QuizBlockParser(HTMLParser):
    """按浏览器规则提取 <script type="application/json" data-quiz> 的内容。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_quiz = False
        self.buf = []
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            a = dict(attrs)
            if a.get("type") == "application/json" and "data-quiz" in a:
                self.in_quiz = True
                self.buf = []

    def handle_endtag(self, tag):
        if tag == "script" and self.in_quiz:
            self.blocks.append("".join(self.buf))
            self.in_quiz = False

    def handle_data(self, data):
        if self.in_quiz:
            self.buf.append(data)


def main():
    ap = argparse.ArgumentParser(description="quiz-creator 测验页机械校验")
    ap.add_argument("page", help="测验页 HTML 路径")
    args = ap.parse_args()

    with open(args.page, encoding="utf-8") as f:
        html = f.read()

    parser = QuizBlockParser()
    parser.feed(html)

    errors = []
    warns = []
    if not parser.blocks:
        errors.append("页面中未找到任何 data-quiz 题目块")

    total = 0
    stems_seen = {}

    for gi, block in enumerate(parser.blocks, 1):
        try:
            questions = json.loads(block)
        except json.JSONDecodeError as e:
            errors.append("第 %d 组 JSON 解析失败：%s" % (gi, e))
            continue

        dist = {}
        for qi, q in enumerate(questions, 1):
            tag = "组%d 题%d" % (gi, qi)

            unknown = set(q) - ALLOWED_FIELDS
            if unknown:
                errors.append("%s 含未知字段：%s" % (tag, sorted(unknown)))
            for k in ("q", "options", "answers", "explain"):
                if k not in q:
                    errors.append("%s 缺字段 %s" % (tag, k))
            if not all(isinstance(q.get(k), str) and q.get(k).strip()
                       for k in ("q", "explain")):
                errors.append("%s 题干或解析为空" % tag)
            if "q" not in q:
                continue

            total += 1
            stem = q["q"]
            if stem in stems_seen:
                warns.append("%s 题干与 组%d 题%d 完全重复" %
                             (tag, stems_seen[stem][0], stems_seen[stem][1]))
            else:
                stems_seen[stem] = (gi, qi)

            opts = q.get("options", [])
            ans = q.get("answers", [])
            if not isinstance(opts, list) or not (2 <= len(opts) <= 8):
                errors.append("%s 选项数 %s 不在 2~8" % (tag, len(opts)))
            if not ans:
                errors.append("%s answers 为空" % tag)
            if len(set(ans)) != len(ans):
                errors.append("%s answers 有重复下标" % tag)
            if any(not (0 <= a < len(opts)) for a in ans):
                errors.append("%s answers 下标越界" % tag)

            is_single = q.get("type") == "single"
            if "type" in q and not is_single:
                errors.append('%s type 字段只允许取 "single"' % tag)
            if is_single:
                if len(ans) != 1:
                    errors.append("%s type=single 但有 %d 个答案" % (tag, len(ans)))
                if "【单选】" not in stem:
                    warns.append("%s 单选题题干未标注【单选】" % tag)
            else:
                if not (2 <= len(ans) <= 4):
                    errors.append("%s 多选题正确项 %d 个，不在 2~4" % (tag, len(ans)))
            dist[len(ans)] = dist.get(len(ans), 0) + 1

        print("组 %d：%d 题，正确项个数分布 %s" %
              (gi, len(questions), dict(sorted(dist.items()))))

    print("合计 %d 题；失败 %d 项，警告 %d 项" % (total, len(errors), len(warns)))
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("FAIL ", e)
    if not errors:
        print("校验通过")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

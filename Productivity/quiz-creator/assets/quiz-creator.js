/* quiz-creator 组件（权威版本）
 * 用法：页面中放置 <script type="application/json" data-quiz>…<\/script>，
 * 内容为题目数组：{ "q": "题干", "type": "single"（可选，单选题）, "options": [...], "answers": [下标数组], "explain": "解析" }
 * 判分规则：选中集合与 answers 完全相等才算答对。
 * 注：本文件会被整体内联进 HTML，注释中的闭合 script 标签必须写成 <\/script>，勿改回字面闭合标签。
 */
(function () {
  "use strict";
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  var LETTERS = "ABCDEFGH";
  function render(mount, questions) {
    var state = { correct: 0, done: 0 };
    var score = el("div", "quiz-score", "");
    mount.appendChild(score);
    function update() {
      score.textContent = "已完成 " + state.done + " / " + questions.length +
        " 题，全对 " + state.correct + " 题";
    }
    questions.forEach(function (item, qi) {
      var box = el("div", "q");
      box.appendChild(el("div", "qno", "第 " + (qi + 1) + " 题 / 共 " + questions.length + " 题 · " + (item.type === "single" ? "单选" : "多选")));
      box.appendChild(el("div", "qtext", item.q));
      var answers = item.answers;
      var selected = [];
      var submitted = false;
      var opts = item.options.map(function (text, oi) {
        var b = el("button", "opt", LETTERS[oi] + " . " + text);
        b.addEventListener("click", function () {
          if (submitted) return;
          var idx = selected.indexOf(oi);
          if (idx >= 0) { selected.splice(idx, 1); b.classList.remove("selected"); }
          else { selected.push(oi); b.classList.add("selected"); }
          submitBtn.disabled = selected.length === 0;
        });
        box.appendChild(b);
        return b;
      });
      var submitBtn = el("button", "submit-btn", "提交本题");
      submitBtn.disabled = true;
      box.appendChild(submitBtn);
      var ex = el("div", "explain");
      box.appendChild(ex);
      mount.appendChild(box);
      submitBtn.addEventListener("click", function () {
        if (submitted) return;
        submitted = true;
        var ok = selected.length === answers.length &&
          selected.every(function (v) { return answers.indexOf(v) >= 0; });
        if (ok) state.correct += 1;
        state.done += 1;
        opts.forEach(function (b, i) {
          b.disabled = true;
          b.classList.remove("selected");
          if (answers.indexOf(i) >= 0)
            b.classList.add(selected.indexOf(i) >= 0 ? "correct" : "missed");
          else if (selected.indexOf(i) >= 0) b.classList.add("wrong");
          else b.classList.add("plain");
        });
        var letters = answers.map(function (i) { return LETTERS[i]; }).join("、");
        ex.textContent = (ok ? "回答正确。" : "未完全答对。") +
          "正确答案：" + letters + "。" + item.explain;
        box.classList.add("answered");
        update();
        if (state.done === questions.length) {
          score.textContent = "完成：全对 " + state.correct + " / " + questions.length + "。";
        }
      });
    });
    var reset = el("button", "linkish", "重做本组测验");
    reset.addEventListener("click", function () {
      mount.innerHTML = "";
      render(mount, questions);
    });
    mount.appendChild(reset);
    update();
  }
  document.querySelectorAll('script[type="application/json"][data-quiz]').forEach(function (s) {
    var mount = el("div", "quiz");
    s.parentNode.insertBefore(mount, s.nextSibling);
    try { render(mount, JSON.parse(s.textContent)); }
    catch (e) { mount.textContent = "测验数据解析失败"; }
  });
})();

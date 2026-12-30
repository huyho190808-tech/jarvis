// Run: node tests/test_reader.js
const assert = require("assert");
const {pick, kindOf, run} = require("../chat_extension/reader.js");
const row = (text, id) => ({innerText: text, getAttribute: () => id});
assert.equal(kindOf(row("Nhà Mẹ\nLan: tối về nhé", "g123"), "zalo"), "group");
assert.equal(kindOf(row("Mẹ\nLưu ý: mua sữa", "456"), "zalo"), "person");
assert.equal(kindOf(row("Nhà Mẹ\nLan: tối về nhé"), "messenger"), "group");
assert.equal(kindOf(row("Mẹ\nBạn: dạ"), "messenger"), "unknown");
const c = (name, kind) => ({name, kind});
const names = r => r.hits.map(h => h.name);
const rows = [c("Nhà Mẹ", "group"), c("Mẹ Yêu", "unknown")];
assert.deepEqual(names(pick(rows, "mẹ")), ["Mẹ Yêu"]);
assert.deepEqual(names(pick(rows, "nhóm mẹ")), ["Nhà Mẹ"]);
assert.deepEqual(pick([rows[0]], "mẹ").groups, ["Nhà Mẹ"]);                    // never a group by accident
assert.deepEqual(pick([c("Mẹ", "group"), c("Mẹ Lan", "unknown")], "mẹ").groups, ["Mẹ"]);
assert.deepEqual(names(pick([c("Nhóm 5", "group")], "nhóm 5")), ["Nhóm 5"]);
assert.deepEqual(names(pick(rows, "nhà mẹ", true)), ["Nhà Mẹ"]);                // from a new-message alert
assert.deepEqual(names(pick([c("Mẹ", "person")], "nhóm mẹ")), []);
(async () => {
  const box = {innerText: "hi"};
  const doc = {querySelector: () => null, querySelectorAll: () => [], hasFocus: () => true};
  assert.equal((await run(doc, "chat.zalo.me", {kind: "sent", text: "hi"}, 0)).ok, false);  // no box: not "sent"
  console.log("READER TESTS PASSED");
})();

"""Offline prompt/identity/guard tests; no claim about live models or reader comprehension."""
from copy import deepcopy
import hashlib
import json
import unittest
from test_contract import tool, report_request, response_object, approve
import reassess_report
import test_source_retention as retention_tests

FROZEN = {
    "1.0.0": "565dff5a46d035aaeb801d94dcc59f635fb6566cd3840a698554e9f66a1a671f",
    "1.1.0": "cca19a13b36e693c10f9a55014bdd7ad88afb1eacda47644d0b0aeb23ac6be08",
    "1.2.0": "d8693e68e4d98e5da64da3c13d2d711ffdf2db012e9e318e5e8ef2b6a13c370c",
    "1.3.0": "a2238042177389aa997fbbf699ac0b14a377f28ba716364b3176d00957ebb5e6",
    "1.4.0": "ae367daca2ec110f86d40eb5a017349d17af593543ab20a6f0aeb5eec16dd6ca",
}


class ReaderUnderstandingTests(unittest.TestCase):
    def test_released_prompt_bytes_are_exact_and_new_default_is_distinct(self):
        for version, digest in FROZEN.items():
            self.assertEqual(hashlib.sha256(tool.report.EDITORS[version].encode()).hexdigest(), digest)
        self.assertEqual(tool.report.EDITOR_VERSION, "1.5.0")
        self.assertEqual(tool.report.EDITORS["1.5.0"], tool.report.EDITOR)
        self.assertNotEqual(tool.report.EDITORS["1.4.0"], tool.report.EDITOR)

    def test_same_complete_slots_with_new_explicit_reader_instruction_only(self):
        request = report_request()
        old = tool.report_payload("game-research", request, editor_version="1.4.0")
        new = tool.report_payload("game-research", request)
        self.assertEqual(old["contents"], new["contents"])
        prompt = new["systemInstruction"]["parts"][0]["text"]
        for term in ["最低认知", "同一前态", "深拆", "专题", "系统研究", "取证时间码", "游戏内时钟",
                     "倒计时", "结算用时", "教学设定", "不强制增加章节", "每个编号仍恰好一次"]:
            self.assertIn(term, prompt)
        self.assertNotIn("最低认知", old["systemInstruction"]["parts"][0]["text"])

    def test_historical_receipt_remains_its_own_version_and_wrong_policy_is_rejected(self):
        request = report_request()
        items = tool.prepare_edit_request(request, "game-research")[2]
        body = {"items": [], "retained_ids": [str(i) for i in range(1, len(items) + 1)]}
        old = tool.candidate_receipt("game-research", request, lambda _: response_object(body), "fixture", editor_version="1.4.0")
        replay = reassess_report.classify(tool, "game-research", request, old, {"visible_text": json.dumps(body)})
        self.assertEqual(replay["document"], old["document"])
        self.assertEqual(replay["report_response_policy"], "1.4.0")
        bad = deepcopy(old)
        bad["report_response_policy"] = "1.5.0"
        reviews = [approve(r) for r in old["items"]] + [approve({"id": "/report-review", "review_key": old["report_review_key"]})]
        with self.assertRaisesRegex(tool.Failed, "report_response_policy_identity_mismatch"):
            tool.adoption_check("game-research", request, bad, reviews)
        with self.assertRaisesRegex(tool.Failed, "report_response_policy_identity_mismatch"):
            reassess_report.classify(tool, "game-research", request, bad, {"visible_text": json.dumps(body)})

    def test_reading_view_mask_does_not_authorize_deleting_literal_clocks_or_locators(self):
        request = report_request()
        request["document"]["source"]["sections"][0]["blocks"][0]["text"] = "录像定位02:14：投递成功后游戏倒计时回到1:59。"
        request["document"]["protect"]["/sections/0/blocks/0/text"] = ["02:14", "1:59"]
        items = tool.prepare_edit_request(request, "game-research")[2]
        index, row = next((i, r) for i, r in enumerate(items, 1) if "02:14" in r["text"])
        for removed in ["02:14", "1:59"]:
            body = {"items": [{"id": str(index), "text": row["text"].replace(removed, ""), "reason": "Synthetic forbidden deletion"}],
                    "retained_ids": [str(i) for i in range(1, len(items) + 1) if i != index]}
            candidate = tool.candidate_receipt("game-research", request, lambda _: response_object(body), "fixture")
            self.assertNotEqual(candidate["status"], "pass")
            self.assertTrue(any(r.get("status") == "protection_failed" for r in candidate["items"]))

    def test_exact_source_gap_note_stays_retained_not_new_facts(self):
        request = report_request()
        items = tool.prepare_edit_request(request, "game-research")[2]
        body = {"items": [{"id": str(i), "text": r["text"], "reason": "Synthetic missing process evidence; preserve exact source."}
                          for i, r in enumerate(items, 1)], "retained_ids": []}
        candidate = tool.candidate_receipt("game-research", request, lambda _: response_object(body), "fixture")
        self.assertEqual(candidate["status"], "pass")
        self.assertEqual(candidate["report_response_policy"], "1.5.0")
        original = {r["id"]: r["text"] for r in items}
        self.assertTrue(all(original[r["id"]] == r["text"] and r["disposition"] == "retained" for r in candidate["items"]))
        replay = reassess_report.classify(tool, "game-research", request, candidate, {"visible_text": json.dumps(body)})
        self.assertEqual(replay["items"], candidate["items"])

    def test_new_version_source_retention_uses_same_strict_partial_and_explicit_decisions(self):
        case = retention_tests.SourceRetentionTests()
        case.setUp()
        try:
            diagnostic = deepcopy(case.diagnostic)
            body = json.loads(diagnostic["visible_text"])
            number = body["retained_ids"].pop()
            body["items"].append({"id": number, "text": case.items[int(number) - 1]["text"], "reason": "exact source"})
            diagnostic["visible_text"] = json.dumps(body, ensure_ascii=False)
            seed = deepcopy(case.original)
            seed["document"] = tool.prepare_edit_request(case.request, case.workflow, editor_version="1.5.0")[3]
            seed["report_response_policy"] = "1.5.0"
            original = reassess_report.classify(case.api, case.workflow, case.request, seed, diagnostic)
            self.assertEqual(original["status"], "partial")
            case.save("original_receipt", original)
            case.save("diagnostic", diagnostic)
            case.save("host", {"document": original["document"]})
            case.save("payload", tool.report_payload(case.workflow, case.request, editor_version="1.5.0"))
            plan = deepcopy(case.plan)
            plan["decisions"][0]["source_key"] = next(r["source_key"] for r in original["items"] if r["id"] == case.target)
            plan.update(original_receipt_sha256=case.digest("original_receipt"), diagnostic_sha256=case.digest("diagnostic"))
            case.save("author_decisions", plan)
            result = case.build()
            self.assertEqual(result["status"], "pass")
            self.assertEqual(result["source_retention"]["actual_identity_editor_version"], "1.5.0")
            self.assertEqual(result["source_retention"]["effective_source_ids"], [case.target])
        finally:
            case.doCleanups()


if __name__ == "__main__":
    unittest.main()

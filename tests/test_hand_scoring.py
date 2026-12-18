"""Tests for evaluation/hand_scoring.py and the Hand scoring page, with fake files (no real calls)."""

import json
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from evaluation import hand_scoring

MAIN = str(Path(__file__).parent.parent / "main.py")
CRITERIA_MD = """# Evaluation Criteria

## 1. Language match
LANGUAGE TEXT

## 2. Difficulty match
DIFFICULTY TEXT

## 3. No duplicates
DUPLICATES TEXT

## 4. Interview usefulness
USEFULNESS TEXT

## Code check (no LLM judge needed)
CODE CHECK TEXT
"""


# A fake evaluation folder with the results and judge scores of the round 1 cases.
# The judge gives 4 for every criterion of every case.
def fake_eval_dir(tmp_path: Path) -> Path:
    (tmp_path / "00-criteria").mkdir()
    (tmp_path / "00-criteria" / "criteria.md").write_text(CRITERIA_MD)
    (tmp_path / "03-test-results").mkdir()
    (tmp_path / "05-judge-results").mkdir()
    for prompt_version in ["prompt_v1", "prompt_v2"]:
        case_ids = [case_id for case_id, version in hand_scoring.ROUND1_CASES if version == prompt_version]
        results = [{"id": case_id, "language": "PHP", "difficulty": "Hard", "questions": ["A?", "B?", "C?", "D?", "E?"]}
                   for case_id in case_ids]
        scores = [{"id": case_id, "scores": {criterion: {"reason": "R", "score": 4}
                                             for criterion in hand_scoring.CRITERIA}} for case_id in case_ids]
        (tmp_path / "03-test-results" / f"result_{prompt_version}.json").write_text(json.dumps(results))
        (tmp_path / "05-judge-results" / f"score_{prompt_version}_judge_prompt_v1.json").write_text(json.dumps(scores))
    return tmp_path


def test_scores_are_saved_one_by_one_and_back_removes_the_last(tmp_path):
    eval_dir = fake_eval_dir(tmp_path)

    form = hand_scoring.load_form(eval_dir)
    assert hand_scoring.progress(form) == (0, 20)
    assert hand_scoring.next_item(form) == (0, "language_match")

    hand_scoring.save_score(0, "language_match", 5, eval_dir)
    hand_scoring.save_score(0, "difficulty_match", 3, eval_dir)
    form = hand_scoring.load_form(eval_dir)  # read back from the saved file
    assert hand_scoring.progress(form) == (2, 20)
    assert hand_scoring.next_item(form) == (0, "no_duplicates")

    hand_scoring.undo_last_score(eval_dir)
    form = hand_scoring.load_form(eval_dir)
    assert form[0]["my_scores"]["difficulty_match"] is None
    assert hand_scoring.next_item(form) == (0, "difficulty_match")


def test_criterion_texts_come_from_criteria_md_without_the_code_check(tmp_path):
    texts = hand_scoring.criterion_texts(fake_eval_dir(tmp_path))

    assert "LANGUAGE TEXT" in texts["language_match"]
    assert "USEFULNESS TEXT" in texts["interview_usefulness"]
    assert not any("CODE CHECK" in text for text in texts.values())


def test_compare_with_judge_marks_same_1_apart_and_2_plus_apart(tmp_path):
    eval_dir = fake_eval_dir(tmp_path)
    form = hand_scoring.load_form(eval_dir)
    form[0]["my_scores"] = {"language_match": 4, "difficulty_match": 5, "no_duplicates": 2, "interview_usefulness": 4}

    rows = hand_scoring.compare_with_judge(form[:1], eval_dir)  # the judge gave 4 everywhere

    assert [row["difference"] for row in rows] == ["same", "1 apart", "2+ apart", "same"]
    assert rows[0]["judge_reason"] == "R"
    summary = hand_scoring.agreement_summary(rows)
    assert summary[2] == {"criterion": "no_duplicates", "same": 0, "1 apart": 0, "2+ apart": 1}


# The page reads the real results, criteria and judge scores; only the form is saved in tmp_path
def test_page_shows_the_next_item_after_each_press_and_the_comparison_at_the_end(tmp_path):
    with patch.object(hand_scoring, "form_path", lambda eval_dir: tmp_path / "form.json"):
        app = AppTest.from_file(MAIN, default_timeout=10).run()  # 10 s, see open_page() in test_pages.py
        app.switch_page("app_pages/hand_scoring_fe.py").run()
        assert "0 of 20" in app.get("progress")[0].proto.text

        for _ in range(20):
            next(button for button in app.button if button.label == "4").click().run()

        assert "20 of 20" in app.get("progress")[0].proto.text
        assert len(app.table) == 1  # the agreement summary: you vs the judge

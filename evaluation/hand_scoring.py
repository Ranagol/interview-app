"""Evaluation: the logic of the Hand scoring page (app_pages/hand_scoring_fe.py).

You score question sets yourself, blind (the judge's scores are never shown while scoring),
then your scores are compared with the judge's.

Reads:     evaluation/03-test-results/result_<prompt>.json  (the questions of each case)
           evaluation/00-criteria/criteria.md                (the criteria shown on the page)
           evaluation/05-judge-results/score_<prompt>_judge_prompt_v1.json  (only after all is scored)
Writes:    evaluation/08-hand-scores/hand_score_round1.json  (saved after every score)
"""

import json
from pathlib import Path

EVAL_DIR = Path(__file__).parent

ROUND = "round1"
JUDGE_PROMPT_VERSION = "judge_prompt_v1"

# Round 1: 5 cases picked on purpose (id, prompt version)
ROUND1_CASES = [
    ("php-hard", "prompt_v1"),  # the reason names 3 generic questions, but the score is 3
    ("typescript-hard", "prompt_v2"),  # the biggest drop: Language 4 -> 2
    ("python-easy", "prompt_v1"),  # the lowest score: Usefulness 2
    ("javascript-medium", "prompt_v1"),  # all 5s: is the judge too lenient?
    ("ruby-medium", "prompt_v2"),  # all 5s too
]

# The 4 criteria, in the order of criteria.md and in the order they are scored
CRITERIA = ["language_match", "difficulty_match", "no_duplicates", "interview_usefulness"]


def form_path(eval_dir: Path = EVAL_DIR) -> Path:
    return eval_dir / "08-hand-scores" / f"hand_score_{ROUND}.json"


# The form with the questions of each case and your scores. Created on first use, with no scores yet.
def load_form(eval_dir: Path = EVAL_DIR) -> list[dict]:
    path = form_path(eval_dir)
    if path.exists():
        return json.loads(path.read_text())

    form = []
    for case_id, prompt_version in ROUND1_CASES:
        results = json.loads((eval_dir / "03-test-results" / f"result_{prompt_version}.json").read_text())
        result = next(result for result in results if result["id"] == case_id)
        form.append({
            "id": case_id,
            "prompt_version": prompt_version,
            "language": result["language"],
            "difficulty": result["difficulty"],
            "questions": result["questions"],
            "my_scores": {criterion: None for criterion in CRITERIA},
        })
    save_form(form, eval_dir)
    return form


def save_form(form: list[dict], eval_dir: Path = EVAL_DIR) -> None:
    path = form_path(eval_dir)
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(form, indent=2))


# Every (case number, criterion) pair in scoring order: all 4 criteria of case 1, then case 2, ...
def all_items(form: list[dict]) -> list[tuple[int, str]]:
    return [(case_number, criterion) for case_number in range(len(form)) for criterion in CRITERIA]


# The next item without a score, or None when everything is scored
def next_item(form: list[dict]) -> tuple[int, str] | None:
    for case_number, criterion in all_items(form):
        if form[case_number]["my_scores"][criterion] is None:
            return case_number, criterion
    return None


# How many items are scored, and how many there are in total
def progress(form: list[dict]) -> tuple[int, int]:
    items = all_items(form)
    scored = len([1 for case_number, criterion in items if form[case_number]["my_scores"][criterion] is not None])
    return scored, len(items)


# Saves one score and the whole form right away, so nothing is lost if the browser is closed
def save_score(case_number: int, criterion: str, score: int, eval_dir: Path = EVAL_DIR) -> None:
    form = load_form(eval_dir)
    form[case_number]["my_scores"][criterion] = score
    save_form(form, eval_dir)


# The Back button: removes the last score, so that item is shown again
def undo_last_score(eval_dir: Path = EVAL_DIR) -> None:
    form = load_form(eval_dir)
    scored = [item for item in all_items(form) if form[item[0]]["my_scores"][item[1]] is not None]
    if scored:
        case_number, criterion = scored[-1]
        form[case_number]["my_scores"][criterion] = None
        save_form(form, eval_dir)


# The text of each criterion from criteria.md: the "## 1. ..." to "## 4. ..." sections
def criterion_texts(eval_dir: Path = EVAL_DIR) -> dict[str, str]:
    criteria_md = (eval_dir / "00-criteria" / "criteria.md").read_text()
    sections = criteria_md.split("\n## ")[1:5]  # [0] is the title, [5] is the "Code check" section
    return {criterion: f"#### {section.strip()}" for criterion, section in zip(CRITERIA, sections)}


# One row per case and criterion: your score next to the judge's, and the judge's reason
def compare_with_judge(form: list[dict], eval_dir: Path = EVAL_DIR) -> list[dict]:
    rows = []
    for case in form:
        score_file = eval_dir / "05-judge-results" / f"score_{case['prompt_version']}_{JUDGE_PROMPT_VERSION}.json"
        judge_case = next(score for score in json.loads(score_file.read_text()) if score["id"] == case["id"])
        for criterion in CRITERIA:
            mine = case["my_scores"][criterion]
            judge = judge_case["scores"][criterion]["score"]
            rows.append({
                "case": f"{case['id']} ({case['prompt_version']})",
                "criterion": criterion,
                "you": mine,
                "judge": judge,
                "difference": difference(mine, judge),
                "judge_reason": judge_case["scores"][criterion]["reason"],
            })
    return rows


# For each criterion: how many cases are "same", "1 apart" and "2+ apart"
def agreement_summary(rows: list[dict]) -> list[dict]:
    summary = []
    for criterion in CRITERIA:
        differences = [row["difference"] for row in rows if row["criterion"] == criterion]
        summary.append({
            "criterion": criterion,
            "same": differences.count("same"),
            "1 apart": differences.count("1 apart"),
            "2+ apart": differences.count("2+ apart"),
        })
    return summary


def difference(mine: int, judge: int) -> str:
    if mine == judge:
        return "same"
    if abs(mine - judge) == 1:
        return "1 apart"
    return "2+ apart"

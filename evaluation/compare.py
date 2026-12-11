"""Evaluation: compares the judge scores of two prompt versions and decides, with the rule in
06-comparison-rule/comparison_rule.md, whether the new prompt is better.

Run with:  uv run python evaluation/compare.py prompt_v1 prompt_v2 judge_prompt_v1
Reads:     evaluation/03-test-results/result_prompt_v1.json and result_prompt_v2.json
           evaluation/05-judge-results/score_prompt_v1_judge_prompt_v1.json and score_prompt_v2_judge_prompt_v1.json
Writes:    evaluation/07-comparison-results/comparison_prompt_v1_prompt_v2_judge_prompt_v1.txt
"""

import json
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).parent

# The 4 criteria from criteria.md, as they are named in the score files, with a short column title
CRITERIA = {
    "language_match": "Language",
    "difficulty_match": "Difficulty",
    "no_duplicates": "Duplicates",
    "interview_usefulness": "Usefulness",
}


# Compares the old and the new prompt, prints the comparison and saves it in one text file.
def compare(old_prompt: str, new_prompt: str, judge_prompt_version: str, eval_dir: Path = EVAL_DIR) -> Path:
    file_name = f"comparison_{old_prompt}_{new_prompt}_{judge_prompt_version}.txt"
    comparison_file_path = eval_dir / "07-comparison-results" / file_name

    # Saved comparisons must never be overwritten, same rule as in run_cases.py and judge.py
    if comparison_file_path.exists():
        sys.exit(f"{comparison_file_path} already exists. Delete it to rerun the comparison.")

    old_results = read_json(eval_dir / "03-test-results" / f"result_{old_prompt}.json")
    new_results = read_json(eval_dir / "03-test-results" / f"result_{new_prompt}.json")
    old_scores = read_json(eval_dir / "05-judge-results" / f"score_{old_prompt}_{judge_prompt_version}.json")
    new_scores = read_json(eval_dir / "05-judge-results" / f"score_{new_prompt}_{judge_prompt_version}.json")

    lines = [f"Comparison: {old_prompt} → {new_prompt}, both scored by {judge_prompt_version}", ""]
    lines += case_table(old_scores, new_scores)
    lines += average_table("Average per criterion", old_scores, new_scores)
    lines += average_table("Average per language", old_scores, new_scores, "language")
    lines += average_table("Average per difficulty", old_scores, new_scores, "difficulty")
    lines += [f"Requests succeeded: {count_succeeded(old_results)} → {count_succeeded(new_results)}", ""]
    lines += verdict(new_results, old_scores, new_scores)

    comparison = "\n".join(lines)
    print(comparison)
    comparison_file_path.parent.mkdir(exist_ok=True)
    comparison_file_path.write_text(comparison + "\n")
    return comparison_file_path


def read_json(path: Path) -> list[dict]:
    return json.loads(path.read_text())


# One line for every case: the old and the new score of each criterion, e.g. "3 → 4 ▲".
def case_table(old_scores: list[dict], new_scores: list[dict]) -> list[str]:
    new_by_id = {case["id"]: case for case in new_scores}
    lines = ["Case by case", row("", list(CRITERIA.values()))]
    for old_case in old_scores:
        new_case = new_by_id[old_case["id"]]
        cells = [change(case_score(old_case, criterion), case_score(new_case, criterion)) for criterion in CRITERIA]
        lines.append(row(old_case["id"], cells))
    return lines + [""]


# The average of each criterion, old → new. Without a key: one line for all cases.
# With a key ("language" or "difficulty"): one line for each language or difficulty.
def average_table(title: str, old_scores: list[dict], new_scores: list[dict], key: str | None = None) -> list[str]:
    lines = [title, row("", list(CRITERIA.values()))]
    # dict.fromkeys keeps the order of the dataset (PHP, JavaScript, ...) and drops repeats
    groups = ["All cases"] if key is None else list(dict.fromkeys(case[key] for case in old_scores))
    for group in groups:
        old_group = [case for case in old_scores if key is None or case[key] == group]
        new_group = [case for case in new_scores if key is None or case[key] == group]
        cells = [change(average(old_group, criterion), average(new_group, criterion)) for criterion in CRITERIA]
        lines.append(row(group, cells))
    return lines + [""]


# Decides with the rule in comparison_rule.md and lists the reasons for the decision.
def verdict(new_results: list[dict], old_scores: list[dict], new_scores: list[dict]) -> list[str]:
    reasons_against = []
    went_up = []

    # Rule 1: every request of the new prompt succeeds
    failed = len([result for result in new_results if not result["succeeded"]])
    if failed:
        reasons_against.append(f"Requests that failed: {failed}")

    # Rule 2: no criterion average drops. Rule 3: at least one goes up.
    for criterion, title in CRITERIA.items():
        old_average = average(old_scores, criterion)
        new_average = average(new_scores, criterion)
        if new_average < old_average:
            reasons_against.append(f"{title} average dropped: {old_average:.2f} → {new_average:.2f}")
        if new_average > old_average:
            went_up.append(f"{title} average went up: {old_average:.2f} → {new_average:.2f}")

    if not went_up:
        reasons_against.append("No criterion average went up")

    if reasons_against:
        return ["Verdict: NOT BETTER"] + [f"- {reason}" for reason in reasons_against]
    return ["Verdict: BETTER"] + [f"- {reason}" for reason in went_up]


# The score of one criterion in one case, or None if the case was not judged
def case_score(case: dict, criterion: str) -> int | None:
    return case["scores"][criterion]["score"] if case["judged"] else None


# The average score of one criterion over the judged cases
def average(cases: list[dict], criterion: str) -> float:
    scores = [case["scores"][criterion]["score"] for case in cases if case["judged"]]
    return sum(scores) / len(scores)


# Shows old → new with an arrow when the score changed, e.g. "3 → 4 ▲" or "4.40 → 4.13 ▼"
def change(old: float | None, new: float | None) -> str:
    arrow = ""
    if old is not None and new is not None and new > old:
        arrow = " ▲"
    if old is not None and new is not None and new < old:
        arrow = " ▼"
    return f"{show(old)} → {show(new)}{arrow}"


# A case score is shown as it is ("4"), an average with 2 decimals ("4.13"), a missing score as "-"
def show(value: float | None) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


# "15/15" = 15 of the 15 requests succeeded
def count_succeeded(results: list[dict]) -> str:
    succeeded = len([result for result in results if result["succeeded"]])
    return f"{succeeded}/{len(results)}"


# One table line: the label in the first column, then one column per criterion
def row(label: str, cells: list[str]) -> str:
    return (label.ljust(20) + "".join(cell.ljust(18) for cell in cells)).rstrip()


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(
            "Usage: uv run python evaluation/compare.py <old_prompt> <new_prompt> <judge_prompt_version>"
            "   (e.g. prompt_v1 prompt_v2 judge_prompt_v1)"
        )

    print(f"Saved: {compare(sys.argv[1], sys.argv[2], sys.argv[3])}")

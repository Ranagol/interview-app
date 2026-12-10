"""Tests for evaluation/generate.py, with a fake AI and fake prices (no real calls)."""

import importlib.util
import json
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest

from interview_app.models import LLMResponse, ModelPricing, QuestionSet

# evaluation/ is a folder of scripts, not a package, so the script is loaded from its path
SCRIPT = Path(__file__).parent.parent / "evaluation" / "generate.py"
spec = importlib.util.spec_from_file_location("generate", SCRIPT)
assert spec and spec.loader
generate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate)

FAKE_PRICING = ModelPricing(prompt=Decimal("0.0000001"), completion=Decimal("0.0000005"))
FAKE_RESULT = LLMResponse(
    question_set=QuestionSet(questions=["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"]),
    model="test-model",
    input_tokens=400,
    output_tokens=200,
    response_time=1.5,
)


# The fake AI answers PHP, but fails for Ruby like a badly formatted answer would
def fake_send_request_to_llm(language, difficulty, system_prompt):
    if language == "Ruby":
        raise RuntimeError("The AI's answer did not have the expected format.")
    return FAKE_RESULT


def test_generate_saves_outputs_and_records_failures(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODEL", "test-model")
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / "v1.txt").write_text("Write 5 questions.")
    cases = [
        {"id": "php-easy", "language": "PHP", "difficulty": "Easy"},
        {"id": "ruby-hard", "language": "Ruby", "difficulty": "Hard"},
    ]
    (tmp_path / "dataset.json").write_text(json.dumps(cases))

    with (
        patch.object(generate, "send_request_to_llm", side_effect=fake_send_request_to_llm),
        patch.object(generate, "fetch_model_pricing", return_value=FAKE_PRICING),
    ):
        output_file = generate.generate("v1", tmp_path)

    php, ruby = json.loads(output_file.read_text())
    assert output_file == tmp_path / "results" / "v1_outputs.json"

    assert php["succeeded"] is True
    assert php["prompt_version"] == "v1"
    assert php["questions"] == ["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"]
    assert php["cost"] == "0.0001400"  # 400 * 0.0000001 + 200 * 0.0000005

    # The failed case is saved with its error, and the run did not stop
    assert ruby["succeeded"] is False
    assert "expected format" in ruby["error"]
    assert ruby["questions"] is None

    # A second run of the same version must not overwrite the saved outputs
    with pytest.raises(SystemExit):
        generate.generate("v1", tmp_path)

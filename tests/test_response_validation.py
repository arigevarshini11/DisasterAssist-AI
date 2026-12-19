from response_validation import parse_grounded_response


def test_accepts_valid_supported_answer():
    assert parse_grounded_response(
        '{"decision":"SUPPORTED","answer":"Use the listed measures."}'
    ) == "Use the listed measures."


def test_rejects_not_supported_answer():
    assert parse_grounded_response(
        '{"decision":"NOT_SUPPORTED","answer":""}'
    ) is None


def test_rejects_invalid_json_and_non_object_json():
    assert parse_grounded_response("not json") is None
    assert parse_grounded_response('["SUPPORTED", "answer"]') is None
    assert parse_grounded_response('"SUPPORTED"') is None


def test_rejects_missing_fields_invalid_decision_and_non_string_answer():
    assert parse_grounded_response('{"decision":"SUPPORTED"}') is None
    assert parse_grounded_response(
        '{"decision":"MAYBE","answer":"Answer"}'
    ) is None
    assert parse_grounded_response(
        '{"decision":"SUPPORTED","answer":42}'
    ) is None
    assert parse_grounded_response(
        '{"decision":"SUPPORTED","answer":"   "}'
    ) is None

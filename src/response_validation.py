import json


def parse_grounded_response(response_text):
    """Return an answer only for a valid SUPPORTED JSON object.

    Invalid JSON, non-object JSON, missing fields, unknown decisions, and
    empty or non-string answers fail closed by returning None.
    """
    if not isinstance(response_text, str) or not response_text.strip():
        return None

    try:
        payload = json.loads(response_text)
    except (json.JSONDecodeError, TypeError):
        return None

    if not isinstance(payload, dict):
        return None

    decision = payload.get("decision")
    answer = payload.get("answer")

    if not isinstance(decision, str) or decision.strip().upper() != "SUPPORTED":
        return None

    if not isinstance(answer, str) or not answer.strip():
        return None

    return answer.strip()

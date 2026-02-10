from app.llm.response_parser import parse_structured_response


def test_parse_structured_response_valid():
    raw = '{"intent": "buy_airtime", "slots": {"amount": 100}}'
    data = parse_structured_response(raw)
    assert data["intent"] == "buy_airtime"
    assert data["slots"]["amount"] == 100


def test_parse_structured_response_invalid_json():
    raw = "not-json"
    try:
        parse_structured_response(raw)
    except ValueError:
        return
    assert False, "Expected ValueError for invalid JSON"


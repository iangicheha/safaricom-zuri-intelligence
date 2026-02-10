from app.core.intents.registry import INTENT_REGISTRY


def test_intent_catalog_loaded():
    intents = INTENT_REGISTRY.all()
    assert intents, "Expected at least one intent definition"

    names = {i.name for i in intents}
    assert "buy_airtime" in names


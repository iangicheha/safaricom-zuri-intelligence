from app.responses.menu_fallback import render_main_menu
from app.safety.fallback import SafetyFallback


def test_main_menu_contains_buy_airtime():
    menu = render_main_menu(locale="en-KE")
    assert "Buy airtime" in menu


def test_safety_fallback_uses_menu():
    fb = SafetyFallback()
    reply = fb.build_fallback_reply(text="nonsense", locale="en-KE")
    assert "I can help you with" in reply


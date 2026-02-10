from __future__ import annotations


def render_main_menu(locale: str = "en-KE") -> str:
    """
    Deterministic main menu used as a safe fallback.

    This should mirror Zuri's production menu closely but can be tuned
    independently of the USSD / IVR flows.
    """

    if locale.startswith("sw"):
        return (
            "Ninaweza kukusaidia na:\n"
            "1. Kununua muda wa maongezi\n"
            "2. Kununua bando ya data\n"
            "3. Salio la akaunti\n"
            "4. Huduma za M-PESA\n"
            "Tafadhali andika nambari ya huduma unayohitaji."
        )

    return (
        "I can help you with:\n"
        "1. Buy airtime\n"
        "2. Buy data bundles\n"
        "3. Check account balance\n"
        "4. M-PESA services\n"
        "Please type the number of what you need."
    )


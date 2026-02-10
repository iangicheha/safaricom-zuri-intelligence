from __future__ import annotations

from app.responses.menu_fallback import render_main_menu


class SafetyFallback:
    """
    Central place to construct safe fallbacks.

    All low-confidence / ambiguous flows should end up here instead of
    returning raw model errors or traces to the user.
    """

    def build_fallback_reply(self, *, text: str, locale: str = "en-KE") -> str:
        # Today we just surface the main menu. In the future this can be
        # extended with:
        # - per-intent help
        # - language detection
        # - escalation rules
        return render_main_menu(locale=locale)


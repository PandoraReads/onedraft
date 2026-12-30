"""Compatibility exports for external scripts using the engine's original module name."""
if __package__:
    from .native_titles import BUBBLES, FAVORITE_FONTS, FAVORITE_TITLES, H, PRESETS, title_segment
else:
    from native_titles import BUBBLES, FAVORITE_FONTS, FAVORITE_TITLES, H, PRESETS, title_segment

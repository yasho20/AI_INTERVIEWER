from core.landing_page import build_landing_html


def test_landing_page_has_video_only_ctas_and_preview_disclaimers():
    markup = build_landing_html()

    assert 'href="/login?theme=dark"' in markup
    assert 'href="/?demo=true&theme=dark"' in markup
    assert "Start Your Interview" in markup
    assert "Try Demo" in markup
    assert "LIVE INTERVIEW" in markup
    assert "VISUAL PREVIEW ONLY" in markup
    assert "Tell me about yourself." in markup
    assert "text interview" not in markup.casefold()


def test_landing_page_contains_required_product_sections():
    markup = build_landing_html()

    for section in (
        'id="features"',
        'id="how-it-works"',
        'id="about"',
        "AI Resume Analysis",
        "Personalised Learning Roadmap",
        "Technical correctness",
        "Mistakes and Corrected Answers",
    ):
        assert section in markup


def test_landing_graphics_use_html_and_css_instead_of_inline_svg():
    markup = build_landing_html()

    assert "<svg" not in markup
    assert "glyph-icon glyph-sparkles" in markup
    assert "portrait-face" in markup


def test_landing_page_marks_selected_theme():
    assert 'data-theme="dark"' in build_landing_html()
    light_markup = build_landing_html("light")
    assert 'data-theme="light"' in light_markup
    assert 'href="/login?theme=light"' in light_markup
    assert 'href="/?demo=true&theme=light"' in light_markup

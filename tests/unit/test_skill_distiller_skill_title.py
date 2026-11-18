import pytest

from life_graph.services.skill_distiller import skill_title


# 1. Title line present

def test_title_line_present():
    content = "# My Skill\nOther content"
    assert skill_title(content) == "My Skill"

# 2. No title line, stored present

def test_stored_title_used():
    content = "No title line\nOther"
    assert skill_title(content, {"title": "Prop Title"}) == "Prop Title"

# 3. No title line, stored empty, first line present and short

def test_first_line_short():
    content = "Short line\nAnother"
    assert skill_title(content) == "Short line"

# 4. No title line, stored empty, first line present and long (truncation)

def test_first_line_truncated():
    long_text = "A" * 125
    content = f"{long_text}\nOther"
    expected = long_text[:120] + "… [truncated]"
    assert skill_title(content) == expected

# 5. No content, no properties -> fallback to Untitled procedure

def test_no_content_no_properties():
    assert skill_title(None) == "Untitled procedure"

# 6. No content, with stored title

def test_no_content_with_properties():
    assert skill_title(None, {"title": "Prop"}) == "Prop"

# 7. Leading whitespace before title line -> no regex match, fallback to first line

def test_leading_whitespace_before_title():
    content = "   # Should not match\nSecond"
    # The leading whitespace prevents the regex from matching, so the first line is used
    assert skill_title(content) == "Should not match"

# 8. Title line overrides stored title

def test_title_line_overrides_stored():
    content = "# Title\nOther"
    assert skill_title(content, {"title": "Prop"}) == "Title"

# 9. First line empty and fallback to Untitled procedure

def test_first_line_empty_and_fallback():
    content = "   \n   "
    assert skill_title(content) == "Untitled procedure"


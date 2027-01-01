import pytest

from core.validators import clamp_score, validate_email, validate_required_fields


def test_validate_email_accepts_valid_address():
    assert validate_email("student@example.com")


def test_validate_email_rejects_invalid_address():
    assert not validate_email("not-an-email")


def test_required_field_validation():
    assert validate_required_fields([("Name", "")]) == "Name is required."
    assert validate_required_fields([("Name", "Asha")]) is None


@pytest.mark.parametrize("value", [-1, 6])
def test_score_range_rejected(value):
    with pytest.raises(ValueError):
        clamp_score(value)

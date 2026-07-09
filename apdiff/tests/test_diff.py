from apdiff.diff import diff_against_defaults, diff_two_files, format_number


def test_diff_against_defaults_only_reports_changed():
    current = {"A": 1.0, "B": 2.0, "C": 3.0}
    defaults = {"A": 1.0, "B": 5.0, "C": 3.0}
    entries = diff_against_defaults(current, defaults)
    assert [e.name for e in entries] == ["B"]
    assert entries[0].current == 2.0
    assert entries[0].default == 5.0


def test_diff_against_defaults_skips_unknown_params():
    current = {"CUSTOM_PARAM": 1.0}
    defaults = {}
    assert diff_against_defaults(current, defaults) == []


def test_diff_against_defaults_uses_epsilon_for_float_noise():
    current = {"A": 1.0000001}
    defaults = {"A": 1.0}
    assert diff_against_defaults(current, defaults) == []


def test_diff_two_files_only_common_params():
    a = {"A": 1.0, "B": 2.0, "ONLY_A": 9.0}
    b = {"A": 1.0, "B": 3.0, "ONLY_B": 9.0}
    entries = diff_two_files(a, b)
    assert [e.name for e in entries] == ["B"]


def test_format_number_strips_trailing_zeros():
    assert format_number(3.0) == "3"
    assert format_number(3.5) == "3.5"
    assert format_number(0.0) == "0"

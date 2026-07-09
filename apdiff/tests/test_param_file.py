from apdiff.param_file import parse_param_file


def test_mission_planner_csv_format(tmp_path):
    p = tmp_path / "sample.param"
    p.write_text("# comment\nFORMAT_VERSION,120\nATC_ANGLE_MAX,3000\n\n")
    result = parse_param_file(str(p))
    assert result.values == {"FORMAT_VERSION": 120.0, "ATC_ANGLE_MAX": 3000.0}


def test_mavproxy_whitespace_format(tmp_path):
    p = tmp_path / "sample.parm"
    p.write_text("FORMAT_VERSION     120\nATC_ANGLE_MAX      3000\n")
    result = parse_param_file(str(p))
    assert result.values == {"FORMAT_VERSION": 120.0, "ATC_ANGLE_MAX": 3000.0}


def test_vehicle_prefixed_names(tmp_path):
    p = tmp_path / "sample.param"
    p.write_text("ArduCopter:FORMAT_VERSION,120\n")
    result = parse_param_file(str(p))
    assert result.values == {"FORMAT_VERSION": 120.0}
    assert result.vehicle_hint == "Copter"


def test_ignores_non_numeric_and_short_lines(tmp_path):
    p = tmp_path / "sample.param"
    p.write_text("BAD_LINE\nGOOD_PARAM,42\nNOT_A_NUMBER,abc\n")
    result = parse_param_file(str(p))
    assert result.values == {"GOOD_PARAM": 42.0}

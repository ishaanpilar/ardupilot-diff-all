from pathlib import Path

import pytest

from apdiff.bin_log import parse_bin_log

SAMPLE = Path(__file__).parent / "fixtures" / "copter_sample.bin"


@pytest.mark.skipif(not SAMPLE.exists(), reason="sample .bin fixture not present")
def test_parse_bin_log_extracts_defaults_and_version():
    result = parse_bin_log(str(SAMPLE))
    assert result.vehicle == "Copter"
    assert result.version.startswith("4.")
    assert len(result.defaults) > 100
    assert len(result.values) > 100
    # every value should have a matching default entry for well-formed params
    assert "COMPASS_EXTERNAL" in result.defaults

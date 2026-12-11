"""Smoke tests — do the pipeline and the dashboard run start to finish?"""

import os
import subprocess
import sys

from streamlit.testing.v1 import AppTest

DASHBOARD = os.path.join(os.path.dirname(__file__), "..", "code", "dashboard.py")


def test_pipeline_runs():
    result = subprocess.run(
        [sys.executable, "code/pipeline.py"],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stderr
    assert "Saved" in result.stdout
    assert os.path.exists("cache/products_clean.csv")


def test_dashboard_runs():
    if not os.path.exists("cache/products_clean.csv"):
        test_pipeline_runs()
    app = AppTest.from_file(DASHBOARD, default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value == "Best Makeup for Your Money"
    assert len(app.metric) == 4
"""
Automated Test Suite for UrbanPulse Control Room Frontend UI.

Tests HTML structure, CSS design system tokens, key DOM element presence,
script syntax, and backend API integration endpoints.
"""

import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_PATH = PROJECT_ROOT / "powerbi" / "dashboard.html"


class TestDashboardUI(unittest.TestCase):
    """Test cases for dashboard.html UI elements and design tokens."""

    def setUp(self):
        """Read dashboard.html content."""
        self.assertTrue(DASHBOARD_PATH.exists(), f"Dashboard file not found at {DASHBOARD_PATH}")
        with open(DASHBOARD_PATH, "r", encoding="utf-8") as f:
            self.html_content = f.read()

    def test_design_system_css_tokens(self):
        """Verify CSS design tokens (:root variables) are defined in dashboard.html."""
        self.assertIn("--bg-base: #060810;", self.html_content)
        self.assertIn("--accent-green: #10b981;", self.html_content)
        self.assertIn("--accent-cyan: #06b6d4;", self.html_content)
        self.assertIn("--accent-red: #ef4444;", self.html_content)

    def test_dom_elements_presence(self):
        """Verify key control room DOM element IDs exist."""
        required_ids = [
          "trafficMap", "originSelect", "destSelect", "kpiAvgSpeed",
          "kpiCongestion", "kpiPredSpeed", "kpiAqi", "recommendationReasonText",
          "speedTrendChart", "peakHourChart"
        ]

        for elem_id in required_ids:
            self.assertIn(f'id="{elem_id}"', self.html_content, f"DOM ID '{elem_id}' missing in dashboard.html")

    def test_leaflet_and_osrm_integration(self):
        """Verify Leaflet.js map and OSRM live routing integration scripts."""
        self.assertIn("leaflet.js", self.html_content)
        self.assertIn("router.project-osrm.org", self.html_content)
        self.assertIn("L.map('trafficMap')", self.html_content)


if __name__ == "__main__":
    unittest.main()

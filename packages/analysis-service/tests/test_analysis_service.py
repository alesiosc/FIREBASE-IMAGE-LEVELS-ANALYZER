import unittest
import sys
import os

# Add the services directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.analysis_service import analyze_levels

class TestAnalysisService(unittest.TestCase):
    
    def test_analyze_levels_with_exclusions(self):
        """Test analysis with exclusions."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "Group1", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "ES", "group": "Group1", "value": 22274.1},
            {"id": 3, "name": "Level_3", "ticker": "SPY", "group": "Group2", "value": 450.0},
        ]
        
        exclusions = [2]  # Exclude the second level
        
        result = analyze_levels(levels, exclusions)
        
        # Should have analyzed 2 levels instead of 3
        self.assertEqual(result["total_levels"], 2)
        # Should have statistics for the remaining levels
        self.assertIn("statistics", result)
        self.assertIn("by_group", result["statistics"])
        self.assertIn("overall", result["statistics"])
    
    def test_analyze_levels_without_exclusions(self):
        """Test analysis without exclusions."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "Group1", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "ES", "group": "Group1", "value": 22274.1},
            {"id": 3, "name": "Level_3", "ticker": "SPY", "group": "Group2", "value": 450.0},
        ]
        
        result = analyze_levels(levels)  # No exclusions
        
        # Should have analyzed all 3 levels
        self.assertEqual(result["total_levels"], 3)
        # Should have statistics
        self.assertIn("statistics", result)
        self.assertIn("by_group", result["statistics"])
        self.assertIn("overall", result["statistics"])
        
    def test_analyze_levels_empty_list(self):
        """Test analysis with an empty list."""
        levels = []
        
        result = analyze_levels(levels)
        
        # Should handle empty case gracefully
        self.assertEqual(result["total_levels"], 0)
        self.assertEqual(result["summary"], "No levels to analyze.")
        self.assertEqual(len(result["levels_by_group"]), 0)
    
    def test_analyze_levels_single_group(self):
        """Test analysis with levels in a single group."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "TestGroup", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "NQ", "group": "TestGroup", "value": 22275.0},
            {"id": 3, "name": "Level_3", "ticker": "NQ", "group": "TestGroup", "value": 22273.0},
        ]
        
        result = analyze_levels(levels)
        
        # Should have analyzed all 3 levels
        self.assertEqual(result["total_levels"], 3)
        # Should have statistics for the single group
        self.assertEqual(result["statistics"]["overall"]["unique_groups"], 1)
        self.assertIn("TestGroup", result["statistics"]["by_group"])
        
        # Check that statistical calculations are reasonable
        group_stats = result["statistics"]["by_group"]["TestGroup"]
        self.assertGreaterEqual(group_stats["count"], 1)
        self.assertGreaterEqual(group_stats["mean"], 22000.0)  # Should be around 22000s
        
    def test_analyze_levels_multiple_groups(self):
        """Test analysis with levels in multiple groups."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "GroupA", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "ES", "group": "GroupA", "value": 22275.0},
            {"id": 3, "name": "Level_3", "ticker": "SPY", "group": "GroupB", "value": 450.0},
            {"id": 4, "name": "Level_4", "ticker": "SPY", "group": "GroupB", "value": 451.0},
        ]
        
        result = analyze_levels(levels)
        
        # Should have analyzed all 4 levels
        self.assertEqual(result["total_levels"], 4)
        # Should have statistics for both groups
        self.assertEqual(result["statistics"]["overall"]["unique_groups"], 2)
        self.assertIn("GroupA", result["statistics"]["by_group"])
        self.assertIn("GroupB", result["statistics"]["by_group"])
        
    def test_insights_generation(self):
        """Test that insights are generated."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "LargeGroup", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "ES", "group": "LargeGroup", "value": 22275.0},
            {"id": 3, "name": "Level_3", "ticker": "SPY", "group": "SmallGroup", "value": 450.0},
        ]
        
        result = analyze_levels(levels)
        
        # Should have insights
        self.assertIn("insights", result)
        self.assertIsInstance(result["insights"], list)
        
        # Should have significant levels detection
        self.assertIn("significant_levels", result)
        self.assertIsInstance(result["significant_levels"], list)


if __name__ == '__main__':
    unittest.main()
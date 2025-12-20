import unittest
import sys
import os

# Add the services directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.grouping_service import group_levels

class TestGroupingService(unittest.TestCase):
    
    def test_group_levels_with_similar_values(self):
        """Test grouping levels that have similar values."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "NQ", "group": "", "value": 22274.1},  # Very close to first
            {"id": 3, "name": "Level_3", "ticker": "ES", "group": "", "value": 4123.5},
            {"id": 4, "name": "Level_4", "ticker": "ES", "group": "", "value": 4123.7},  # Close to third
        ]
        
        grouped_levels = group_levels(levels)
        
        # Should have 2 groups: one for NQ values and one for ES values that are close
        group_names = set(level["group"] for level in grouped_levels)
        self.assertGreaterEqual(len(group_names), 1)  # At least one group
        
        # Check that similar values are grouped together
        nq_levels = [level for level in grouped_levels if level["value"] in [22274.0, 22274.1]]
        es_levels = [level for level in grouped_levels if level["value"] in [4123.5, 4123.7]]
        
        # Similar values should have the same group
        if len(nq_levels) >= 2:
            self.assertEqual(nq_levels[0]["group"], nq_levels[1]["group"])
        if len(es_levels) >= 2:
            self.assertEqual(es_levels[0]["group"], es_levels[1]["group"])
    
    def test_group_levels_with_different_values(self):
        """Test grouping levels that have very different values."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "", "value": 22274.0},
            {"id": 2, "name": "Level_2", "ticker": "ES", "group": "", "value": 4123.5},
            {"id": 3, "name": "Level_3", "ticker": "SPY", "group": "", "value": 450.0},
        ]
        
        grouped_levels = group_levels(levels)
        
        # Since these values are very different, they may or may not be grouped
        # depending on the grouping algorithm, but function should not crash
        self.assertEqual(len(grouped_levels), 3)
        # IDs should remain unchanged
        self.assertEqual(grouped_levels[0]["id"], 1)
        self.assertEqual(grouped_levels[1]["id"], 2)
        self.assertEqual(grouped_levels[2]["id"], 3)
    
    def test_group_levels_empty_list(self):
        """Test grouping with an empty list."""
        levels = []
        
        grouped_levels = group_levels(levels)
        
        # Should return empty list
        self.assertEqual(len(grouped_levels), 0)
        self.assertEqual(grouped_levels, [])
    
    def test_group_levels_single_item(self):
        """Test grouping with a single level."""
        levels = [
            {"id": 1, "name": "Level_1", "ticker": "NQ", "group": "", "value": 22274.0}
        ]
        
        grouped_levels = group_levels(levels)
        
        # Should return the same level with a group assigned
        self.assertEqual(len(grouped_levels), 1)
        self.assertEqual(grouped_levels[0]["id"], 1)
        # The group should be assigned (not empty)
        self.assertTrue(len(grouped_levels[0]["group"]) > 0)


if __name__ == '__main__':
    unittest.main()
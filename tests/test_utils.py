import sys
import os
import unittest

# Add the parent directory to sys.path to import utils
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils import normalize_text, normalize_items, standardize_skill, fuzzy_match_skills

class TestUtils(unittest.TestCase):
    def test_normalize_text(self):
        # Test basic normalization
        self.assertEqual(normalize_text('Python'), 'python')
        self.assertEqual(normalize_text('  JavaScript  '), 'javascript')
        
        # Test special character removal
        self.assertEqual(normalize_text('C++'), 'c')
        self.assertEqual(normalize_text('Node.js'), 'nodejs')
        
        # Test empty and None inputs
        self.assertEqual(normalize_text(''), '')
        self.assertEqual(normalize_text(None), '')
    
    def test_normalize_items(self):
        # Test basic item normalization
        self.assertEqual(normalize_items('Python, JavaScript'), ['python', 'javascript'])
        
        # Test with extra spaces and empty items
        self.assertEqual(normalize_items('Python,  JavaScript, , CSS'), ['python', 'javascript', 'css'])
        
        # Test empty and None inputs
        self.assertEqual(normalize_items(''), [])
        self.assertEqual(normalize_items(None), [])
    
    def test_standardize_skill(self):
        # Test direct matches
        self.assertEqual(standardize_skill('js'), 'javascript')
        self.assertEqual(standardize_skill('python'), 'python')  # Already standard
        
        # Test case insensitivity
        self.assertEqual(standardize_skill('JS'), 'javascript')
        
        # Test with spaces
        self.assertEqual(standardize_skill('  machine learning  '), 'machine learning')
        
        # Test plurals
        self.assertEqual(standardize_skill('stats'), 'statistics')
        
        # Test unknown skills
        self.assertEqual(standardize_skill('unknown_skill'), 'unknown_skill')  # Returns as is
    
    def test_fuzzy_match_skills(self):
        # Test exact matches
        matched, missing = fuzzy_match_skills(['python', 'javascript'], ['python', 'javascript', 'html'])
        self.assertEqual(matched, ['python', 'javascript'])
        self.assertEqual(missing, ['html'])
        
        # Test fuzzy matches
        matched, missing = fuzzy_match_skills(['pythonic', 'javascripting'], ['python', 'javascript'], threshold=80)
        self.assertEqual(matched, ['python', 'javascript'])
        self.assertEqual(missing, [])
        
        # Test no matches
        matched, missing = fuzzy_match_skills(['ruby', 'php'], ['python', 'javascript'])
        self.assertEqual(matched, [])
        self.assertEqual(missing, ['python', 'javascript'])
        
        # Test empty inputs
        matched, missing = fuzzy_match_skills([], ['python', 'javascript'])
        self.assertEqual(matched, [])
        self.assertEqual(missing, ['python', 'javascript'])
        
        matched, missing = fuzzy_match_skills(['python', 'javascript'], [])
        self.assertEqual(matched, [])
        self.assertEqual(missing, [])

if __name__ == '__main__':
    unittest.main()
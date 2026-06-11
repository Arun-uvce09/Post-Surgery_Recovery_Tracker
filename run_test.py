#!/usr/bin/env python
"""Wrapper to silence NumPy warnings and run tests"""

import warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)

# Now run the actual test
exec(open('test_web_workflow.py').read())

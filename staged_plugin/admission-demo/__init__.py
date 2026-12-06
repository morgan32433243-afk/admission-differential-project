"""Staged loader for a restricted synthetic-only admission demonstration."""
import sys

PROJECT = '/Users/morgan/admission-differential-project'
if PROJECT not in sys.path:
    sys.path.insert(0, PROJECT)
from clinical_gateway_plugin import register

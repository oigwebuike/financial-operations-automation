"""
Streamlit Dashboard Components Package

This package contains modular components for the financial operations dashboard:
- integrations: Stripe and Chargebee API integrations
- data_analyzer: CSV data analysis and processing
- visualizations: Advanced chart and visualization functions
"""

__version__ = "1.0.0"
__author__ = "Financial Operations Team"

# Import main components for easy access
from .integrations import StripeIntegration, ChargebeeIntegration

__all__ = [
    "StripeIntegration",
    "ChargebeeIntegration",
]
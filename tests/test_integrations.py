"""
Test suite for financial operations integrations
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import pandas as pd

# Import components to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from streamlit_dashboard.components.integrations import StripeIntegration, ChargebeeIntegration

class TestStripeIntegration:
    """Test Stripe integration functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.stripe_client = StripeIntegration("demo_mode")
    
    def test_initialization_demo_mode(self):
        """Test Stripe client initialization in demo mode"""
        assert self.stripe_client.enabled == False
    
    def test_initialization_with_key(self):
        """Test Stripe client initialization with real key"""
        client = StripeIntegration("sk_test_real_key")
        assert client.enabled == True
    
    def test_get_payment_intents_demo_mode(self):
        """Test payment intents retrieval in demo mode"""
        payments = self.stripe_client.get_payment_intents(days=7)
        
        assert isinstance(payments, list)
        assert len(payments) > 0
        
        # Check payment structure
        payment = payments[0]
        required_fields = ['id', 'amount', 'currency', 'status', 'created', 'customer_id']
        for field in required_fields:
            assert field in payment
    
    def test_get_failed_payments_demo_mode(self):
        """Test failed payments retrieval in demo mode"""
        failed_payments = self.stripe_client.get_failed_payments()
        
        assert isinstance(failed_payments, list)
        for payment in failed_payments:
            assert payment['status'] == 'requires_payment_method'
    
    @patch('stripe.PaymentIntent.list')
    def test_get_payment_intents_with_api(self, mock_stripe_list):
        """Test payment intents with mocked Stripe API"""
        # Setup mock
        mock_intent = Mock()
        mock_intent.id = 'pi_test_123'
        mock_intent.amount = 5000  # $50.00 in cents
        mock_intent.currency = 'usd'
        mock_intent.status = 'succeeded'
        mock_intent.created = int(datetime.now().timestamp())
        mock_intent.customer = 'cus_test_123'
        mock_intent.description = 'Test payment'
        mock_intent.charges.data = []
        
        mock_stripe_list.return_value.data = [mock_intent]
        
        # Test with real API key
        client = StripeIntegration("sk_test_real_key")
        payments = client.get_payment_intents(days=30)
        
        assert len(payments) == 1
        assert payments[0]['id'] == 'pi_test_123'
        assert payments[0]['amount'] == 50.0  # Converted from cents

class TestChargebeeIntegration:
    """Test Chargebee integration functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.chargebee_client = ChargebeeIntegration("demo_mode", "demo")
    
    def test_initialization_demo_mode(self):
        """Test Chargebee client initialization in demo mode"""
        assert self.chargebee_client.enabled == False
    
    def test_initialization_with_key(self):
        """Test Chargebee client initialization with real key"""
        client = ChargebeeIntegration("cb_test_key", "test_site")
        assert client.enabled == True
        assert "test_site.chargebee.com" in client.base_url
    
    def test_get_subscriptions_demo_mode(self):
        """Test subscriptions retrieval in demo mode"""
        subscriptions = self.chargebee_client.get_subscriptions()
        
        assert isinstance(subscriptions, list)
        assert len(subscriptions) > 0
        
        # Check subscription structure
        subscription = subscriptions[0]
        required_fields = ['id', 'customer_id', 'plan_id', 'status', 'mrr', 'created_at']
        for field in required_fields:
            assert field in subscription
    
    def test_get_subscriptions_with_status_filter(self):
        """Test subscriptions with status filter"""
        active_subs = self.chargebee_client.get_subscriptions(status='active')
        
        for sub in active_subs:
            assert sub['status'] == 'active'
    
    def test_get_invoices_demo_mode(self):
        """Test invoices retrieval in demo mode"""
        invoices = self.chargebee_client.get_invoices()
        
        assert isinstance(invoices, list)
        assert len(invoices) > 0
        
        # Check invoice structure
        invoice = invoices[0]
        required_fields = ['id', 'customer_id', 'status', 'amount']
        for field in required_fields:
            assert field in invoice
    
    @patch('requests.get')
    def test_get_subscriptions_with_api(self, mock_get):
        """Test subscriptions with mocked API"""
        # Setup mock response
        mock_response = Mock()
        mock_response.json.return_value = {
            'list': [{
                'subscription': {
                    'id': 'sub_test_123',
                    'customer_id': 'cus_test_123',
                    'plan_id': 'plan_pro',
                    'status': 'active',
                    'mrr': 9900,  # $99.00 in cents
                    'created_at': int(datetime.now().timestamp())
                }
            }]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Test with real API key
        client = ChargebeeIntegration("cb_test_key", "test_site")
        subscriptions = client.get_subscriptions()
        
        assert len(subscriptions) == 1
        assert subscriptions[0]['id'] == 'sub_test_123'
        assert subscriptions[0]['mrr'] == 99.0  # Converted from cents

class TestWorkflowEngine:
    """Test workflow engine functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        from streamlit_dashboard.app import WorkflowEngine
        
        self.stripe_client = StripeIntegration("demo_mode")
        self.chargebee_client = ChargebeeIntegration("demo_mode", "demo")
        self.workflow = WorkflowEngine(self.stripe_client, self.chargebee_client)
    
    def test_calculate_metrics(self):
        """Test metrics calculation"""
        metrics = asyncio.run(self.workflow.calculate_metrics())
        
        # Check that metrics are calculated
        assert hasattr(metrics, 'mrr')
        assert hasattr(metrics, 'arr')
        assert hasattr(metrics, 'churn_rate')
        assert hasattr(metrics, 'failed_payments')
        
        # Check reasonable values
        assert metrics.mrr >= 0
        assert metrics.arr >= 0
        assert 0 <= metrics.churn_rate <= 100
    
    def test_detect_churn_risk(self):
        """Test churn risk detection"""
        risk_customers = asyncio.run(self.workflow.detect_churn_risk())
        
        assert isinstance(risk_customers, list)
        
        # If there are risk customers, check structure
        if risk_customers:
            customer = risk_customers[0]
            required_fields = ['customer_id', 'risk_score', 'risk_factors']
            for field in required_fields:
                assert field in customer
    
    def test_reconcile_payments(self):
        """Test payment reconciliation"""
        result = asyncio.run(self.workflow.reconcile_payments())
        
        assert isinstance(result, dict)
        assert 'total_discrepancies' in result
        assert 'discrepancies' in result
        assert 'last_reconciled' in result
        
        assert isinstance(result['total_discrepancies'], int)
        assert isinstance(result['discrepancies'], list)

class TestDataAnalyzer:
    """Test CSV data analysis functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        from streamlit_dashboard.app import DataAnalyzer
        
        self.analyzer = DataAnalyzer()
        
        # Create sample CSV data
        self.sample_data = pd.DataFrame({
            'customer_id': ['cus_001', 'cus_002', 'cus_003', 'cus_001', 'cus_002'],
            'created': ['2024-01-01', '2024-01-15', '2024-02-01', '2024-02-01', '2024-02-15'],
            'amount': [99.0, 49.0, 199.0, 99.0, 49.0],
            'status': ['succeeded', 'succeeded', 'succeeded', 'succeeded', 'failed']
        })
    
    def test_analyze_revenue_patterns(self):
        """Test revenue pattern analysis"""
        result = self.analyzer.analyze_revenue_patterns(
            self.sample_data, 'created', 'amount'
        )
        
        assert isinstance(result, dict)
        assert 'total_revenue' in result
        assert 'avg_transaction' in result
        assert 'monthly_revenue' in result
        
        # Check calculations
        expected_total = self.sample_data['amount'].sum()
        assert result['total_revenue'] == expected_total
    
    def test_customer_segmentation(self):
        """Test customer segmentation analysis"""
        result = self.analyzer.customer_segmentation(
            self.sample_data, 'customer_id', 'amount'
        )
        
        assert isinstance(result, dict)
        assert 'customer_metrics' in result
        assert 'segment_summary' in result
        
        # Check customer metrics structure
        metrics = result['customer_metrics']
        assert 'total_spent' in metrics.columns
        assert 'transaction_count' in metrics.columns
    
    def test_churn_prediction_analysis(self):
        """Test churn prediction analysis"""
        result = self.analyzer.churn_prediction_analysis(self.sample_data)
        
        # Should return error if no proper date column
        if 'error' not in result:
            assert 'churn_risk' in result
            assert 'risk_summary' in result

class TestIntegration:
    """Integration tests for the complete system"""
    
    def test_full_workflow_demo_mode(self):
        """Test complete workflow in demo mode"""
        from streamlit_dashboard.app import WorkflowEngine
        
        stripe_client = StripeIntegration("demo_mode")
        chargebee_client = ChargebeeIntegration("demo_mode", "demo")
        workflow = WorkflowEngine(stripe_client, chargebee_client)
        
        # Test that all components work together
        metrics = asyncio.run(workflow.calculate_metrics())
        churn_risk = asyncio.run(workflow.detect_churn_risk())
        reconciliation = asyncio.run(workflow.reconcile_payments())
        
        # Basic sanity checks
        assert metrics.mrr >= 0
        assert isinstance(churn_risk, list)
        assert isinstance(reconciliation, dict)

# Pytest configuration
@pytest.fixture
def sample_csv_data():
    """Fixture providing sample CSV data"""
    return pd.DataFrame({
        'customer_id': ['cus_001', 'cus_002', 'cus_003'] * 10,
        'created': pd.date_range('2024-01-01', periods=30, freq='D'),
        'amount': np.random.uniform(20, 200, 30),
        'status': np.random.choice(['succeeded', 'failed'], 30, p=[0.9, 0.1])
    })

# Performance tests
class TestPerformance:
    """Performance tests for large datasets"""
    
    def test_large_dataset_processing(self, sample_csv_data):
        """Test processing of large datasets"""
        from streamlit_dashboard.app import DataAnalyzer
        
        # Create larger dataset
        large_data = pd.concat([sample_csv_data] * 100, ignore_index=True)
        
        analyzer = DataAnalyzer()
        
        # Time revenue analysis
        import time
        start_time = time.time()
        result = analyzer.analyze_revenue_patterns(large_data, 'created', 'amount')
        end_time = time.time()
        
        # Should complete within reasonable time (5 seconds)
        assert (end_time - start_time) < 5.0
        assert result is not None

if __name__ == '__main__':
    pytest.main([__file__, '-v'])